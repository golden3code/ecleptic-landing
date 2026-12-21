// Semaine fictive, du mardi à 19 h au mardi à 18 h. Les durées et les points
// servent uniquement à l’animation et ne reproduisent pas le calcul de l’application.
const entrainements = [
  {h:0, zones:{delts:72, pecs:84, biceps:54}, effort:17},
  {h:23, emoji:'🎾', fr:'Tennis', en:'Tennis', zones:{avantbras:36, delts:48, quad:42}, effort:13},
  {h:41, emoji:'🚴', fr:'Vélo', en:'Cycling', zones:{quad:48, mollets:36, hanches:42}, effort:15},
  {h:88, emoji:'🏃', fr:'Course à pied', en:'Run', zones:{mollets:42, quad:48, abdos:30}, effort:14},
  {h:116, emoji:'🏊', fr:'Natation', en:'Swim', zones:{delts:54, pecs:48, biceps:36}, effort:12},
  {h:162, emoji:'🏋️', fr:'Musculation', en:'Strength training', zones:{pecs:84, delts:72, biceps:54, triceps:48}, effort:17}
];
const sommeil = [400, 420, 470, 450, 365, 390, 430];
const repasSemaine = Array.from({length:21}, (_, i) => ({
  h:24 * Math.floor(i / 3) + [1, 13, 18][i % 3], note:![3, 5, 16].includes(i)
}));

function instantSemaine(h) {
  const nuits = Math.floor((h + 12) / 24);
  const moyenne = nuits ? sommeil.slice(0, nuits).reduce((a,b) => a + b, 0) / nuits : 0;
  const repas = repasSemaine.map(r => h < r.h ? 0 : r.note ? 1 : -1);
  const seances = entrainements.filter(s => s.h <= h);
  const fatigue = {};
  let charge = 0;
  for (const seance of seances) {
    // Une séance ne réinitialise que les muscles sollicités. Les autres continuent de récupérer.
    const zones = Object.entries(seance.zones);
    for (const [zone, duree] of zones) {
      const reste = Math.max(0, 1 - (h - seance.h) / duree);
      fatigue[zone] = Math.max(fatigue[zone] || 0, reste);
      charge += reste * seance.effort / zones.length;
    }
  }
  // Seuls les repas renseignés modifient l’exemple. Une absence de saisie reste neutre.
  const recents = repasSemaine.filter(r => r.note && r.h <= h && h - r.h < 24).length;
  const repos = nuits ? (sommeil[nuits - 1] - 420) / 6 + (moyenne - 420) / 12 : 0;
  const score = Math.round(84 + repos + recents - charge);
  const jauges = Object.keys(seances[seances.length - 1].zones).slice(0, 3);
  return {h, nuits, moyenne, repas, seances, fatigue, score, jauges};
}

// Les jours à venir restent vides. Les écarts ne comparent que deux observations.
function tracerSemaine(svg, valeurs, min, max, progression) {
  const trait = svg.querySelector('.trait');
  const surface = svg.querySelector('.surface');
  const point = svg.querySelector('circle');
  svg.style.visibility = progression ? 'visible' : 'hidden';
  if (!progression) return;
  const x = i => 7 + i * 34;
  const y = v => 59 - 50 * (v - min) / (max - min);
  let finX = 7, finY = y(valeurs[0]);
  let d = 'M7 ' + finY;
  for (let i = 1; i < progression; i++) {
    // Révéler uniquement la portion parcourue de la courbe entre deux relevés.
    const t = Math.min(1, progression - i);
    const milieu = x(i) - 17;
    const depart = x(i-1), haut = y(valeurs[i-1]), bas = y(valeurs[i]);
    const ax = depart + 17 * t;
    const bx = ax + (milieu - ax) * t;
    const by = haut + (bas - haut) * t * t;
    finX = bx + (milieu + 17 * t * t - bx) * t;
    finY = haut + (bas - haut) * t * t * (3 - 2 * t);
    d += ' C' + ax + ' ' + haut + ' ' + bx + ' ' + by + ' ' + finX + ' ' + finY;
  }
  trait.setAttribute('d', d);
  surface.setAttribute('d', d + ' V70 H7 Z');
  point.setAttribute('cx', finX);
  point.setAttribute('cy', finY);
  point.setAttribute('opacity', Math.min(1, progression));
}

function afficherSemaine(fiche) {
  const en = document.documentElement.lang === 'en';
  const jours = (en ? 'Tuesday Wednesday Thursday Friday Saturday Sunday Monday Tuesday' :
    'Mardi Mercredi Jeudi Vendredi Samedi Dimanche Lundi Mardi').split(' ');
  const noms = en ? {delts:'Deltoids', pecs:'Pectorals', biceps:'Biceps', quad:'Quadriceps',
    mollets:'Calves', abdos:'Abs', hanches:'Hip flexors', avantbras:'Forearms'} :
    {delts:'Deltoïdes', pecs:'Pectoraux', biceps:'Biceps', quad:'Quadriceps',
      mollets:'Mollets', abdos:'Abdominaux', hanches:'Fléchisseurs', avantbras:'Avant-bras'};
  const trouver = s => fiche.querySelector(s);
  const curseur = trouver('input');
  const silhouette = trouver('.silhouette');
  const couches = fiche.querySelectorAll('[data-zone]');
  const graduations = fiche.querySelectorAll('.forme .graduations path');
  const points = fiche.querySelectorAll('.points i');
  const barres = fiche.querySelectorAll('progress');
  const agenda = jours.slice(1).map(jour => {
    const caseJour = document.createElement('li');
    const sport = document.createElement('span');
    caseJour.append(jour.slice(0, 2), sport);
    trouver('.agenda-semaine').append(caseJour);
    return sport;
  });
  const duree = minutes => Math.floor(minutes / 60) + ' h ' + String(minutes % 60).padStart(2, '0');
  const reduire = matchMedia('(prefers-reduced-motion: reduce)');
  const pause = () => reduire.matches || document.body.classList.contains('still');
  const semaine = Array.from({length:168}, (_, h) => instantSemaine(h));
  const fatigue = {};
  let etat, score = semaine[0].score, derniereVariation;
  let position = 0, cible = 0, courbe = 0, image, precedent;
  let rotation, chargement, proche = false;

  function tourner() {
    if (reduire.matches) silhouette.classList.remove('relief');
    else if (rotation) rotation(position / 167, fatigue);
  }

  async function chargerCorps() {
    if (!proche || chargement || reduire.matches) return;
    chargement = true;
    try {
      const {creerRotation} = await import(silhouette.dataset.rotation);
      rotation = await creerRotation(silhouette);
      tourner();
    } catch {
      // Garder le corps de face et ses calques si la 3D est indisponible.
      silhouette.classList.remove('relief');
    }
  }

  function afficherSeances(seances) {
    trouver('.seances b').textContent = seances.length - 1;
    agenda.forEach((sport, i) => {
      const seance = seances.find(s => Math.floor((19 + s.h) / 24) === i + 1);
      const emoji = seance?.emoji || '';
      if (sport.textContent === emoji) return;
      sport.textContent = emoji;
      if (seance) {
        const heure = (19 + seance.h) % 24;
        const detail = jours[i + 1] + ' · ' + (en ? heure + ':00 · ' + seance.en : heure + ' h · ' + seance.fr);
        sport.setAttribute('role', 'img');
        sport.setAttribute('aria-label', detail);
        sport.title = detail;
      } else {
        sport.removeAttribute('role');
        sport.removeAttribute('aria-label');
        sport.removeAttribute('title');
      }
    });
  }

  function afficherHeure({h, nuits, moyenne, repas, seances, jauges}) {
    const heure = (19 + h) % 24;
    const jour = Math.floor((19 + h) / 24);
    const date = jours[jour] + ' · ' + (en ? heure + ':00' : heure + ' h');
    trouver('.compteur b').textContent = h + ' h';
    curseur.setAttribute('aria-valuetext', date + ' · +' + h + ' h');
    if (nuits !== etat?.nuits) {
      trouver('.nuit b').textContent = nuits ? duree(sommeil[nuits - 1]) : '—';
      trouver('.nuit small').textContent = nuits ? (en ? 'Average · ' : 'Moyenne · ') + duree(Math.round(moyenne)) : '';
    }
    const nombre = repas.filter(v => v === 1).length;
    trouver('.repas b').textContent = !h ? '—' : nombre + ' / ' + repas.filter(Boolean).length;
    trouver('.repas small').textContent = en ? 'Since the session' : 'Depuis la séance';
    points.forEach((point,i) => {
      if (repas[i] !== etat?.repas[i]) point.className = repas[i] === 1 ? 'note-repas' : repas[i] === -1 ? 'absent' : '';
    });
    if (seances.length !== etat?.seances.length) {
      afficherSeances(seances);
      barres.forEach((barre,i) => { barre.parentElement.querySelector('span').textContent = noms[jauges[i]]; });
    }
  }

  function afficherScore(valeur) {
    const ecart = etat.h < 24 ? null : valeur - semaine[etat.h - 24].score;
    if (valeur !== score || !trouver('.forme b').textContent) {
      score = valeur;
      trouver('.forme b').textContent = score;
      graduations.forEach((trait, i) => trait.classList.toggle('allume', (i || 50) * 2 <= score));
    }
    const variation = [ecart, etat.nuits, etat.repas.includes(-1)].join('/');
    if (variation === derniereVariation) return;
    derniereVariation = variation;
    const points = Math.abs(ecart) === 1 ? ' point' : ' points';
    const signe = ecart > 0 ? '+' : ecart < 0 ? '−' : '';
    trouver('.forme small').textContent = ecart === null ? '' :
      signe + Math.abs(ecart) + points + (en ? ' since yesterday' : ' depuis hier');
    let message;
    if (!etat.nuits) message = en ? 'The first night will appear at 07:00.' : 'La première nuit apparaîtra à 7 h.';
    else if (ecart === null) message = en ? 'First morning. This score is your starting point.' : 'Premier réveil. Ce score te servira de point de comparaison.';
    else if (ecart < 0) message = en ? 'Readiness is down. Ask your client how they feel before adjusting the session.' :
      'Score en baisse. Demande à ton élève comment il se sent avant d’adapter la séance.';
    else if (ecart > 0) message = en ? `Readiness is up ${ecart}${points} since yesterday.` :
      `Le score de forme a progressé de ${ecart}${points} depuis hier.`;
    else message = en ? 'Readiness is unchanged since yesterday.' : 'Le score de forme est stable depuis hier.';
    if (etat.repas.includes(-1)) message += en ? ' Dotted outlines mark unlogged meals.' : ' Les pointillés indiquent les repas non notés.';
    trouver('.lecture-semaine').textContent = message;
  }

  // Un seul cycle pour le défilement dans les deux sens et les commandes manuelles.
  function dessiner(temps, direct = false) {
    image = null;
    const delta = Math.min(50, Math.max(0, temps - precedent));
    precedent = temps;
    const fraction = direct ? 1 : 1 - Math.exp(-delta / 65);
    let suite = false;
    function avancer(depart, fin, seuil, maximum = Infinity) {
      const pas = (fin - depart) * fraction;
      const valeur = depart + Math.max(-maximum, Math.min(maximum, pas));
      if (direct || Math.abs(fin - valeur) < seuil) return fin;
      suite = true;
      return valeur;
    }
    position = avancer(position, cible, .015, 5);
    const instant = semaine[Math.round(position)];
    if (instant !== etat) {
      afficherHeure(instant);
      etat = instant;
    }
    if (direct || courbe !== etat.nuits) {
      courbe = avancer(courbe, etat.nuits, .001);
      tracerSemaine(trouver('.nuit .courbe'), sommeil, 180, 540, courbe);
    }
    couches.forEach(couche => {
      const zone = couche.dataset.zone;
      const valeur = avancer(fatigue[zone] || 0, etat.fatigue[zone] || 0, .001);
      if (valeur !== fatigue[zone]) couche.style.opacity = valeur;
      fatigue[zone] = valeur;
    });
    tourner();
    barres.forEach((barre,i) => {
      const valeur = 1 - fatigue[etat.jauges[i]];
      if (barre.value !== valeur || !barre.hasAttribute('value')) {
        barre.value = valeur;
        barre.previousElementSibling.textContent = Math.round(valeur * 100) + ' %';
      }
    });
    // Chaque trait représente deux points. Limiter le pas même lors d’un défilement rapide.
    const pas = Math.sign(etat.score - score);
    afficherScore(direct ? etat.score : score + pas);
    if (!direct && (suite || score !== etat.score)) image = requestAnimationFrame(dessiner);
  }

  function regler(heures, manuel = false) {
    cible = heures;
    if (!manuel) curseur.value = Math.round(heures);
    if (manuel && Math.abs(position - cible) <= 1) position = cible;
    if (pause()) {
      if (image) cancelAnimationFrame(image);
      dessiner(performance.now(), true);
    } else if (!image) {
      precedent = performance.now();
      image = requestAnimationFrame(dessiner);
    }
  }

  const parcours = fiche.closest('.parcours-semaine');
  const demo = document.querySelector('#demo');
  const assistant = document.querySelector('#ia');
  let seuil, distance, rampe, rallonge, defilement, progression, dernierDecalage;

  // La page défile librement. La fiche avance de 1 à 0,5 px par pixel
  // défilé, puis reprend sa vitesse initiale avec la même rampe en sortie.
  function ralentir() {
    if (!distance) return 0;
    const total = distance + rallonge;
    const avance = Math.max(0, Math.min(total, seuil - parcours.getBoundingClientRect().top));
    if (!rallonge) return avance / distance;
    const bord = Math.min(avance, total - avance);
    const frein = bord < rampe ? bord * bord / (4 * rampe) : bord / 2 - rampe / 4;
    const decalage = avance <= total / 2 ? frein : rallonge - frein;
    // Garder les mêmes espaces avec les flèches et le micro.
    if (decalage !== dernierDecalage) {
      dernierDecalage = decalage;
      fiche.style.setProperty('--decalage', decalage + 'px');
      demo.style.setProperty('--decalage', decalage + 'px');
      assistant.style.setProperty('--decalage', (decalage - rallonge) + 'px');
    }
    return (avance - decalage) / distance;
  }
  function defiler() {
    defilement = null;
    if (reduire.matches) return;
    const fraction = ralentir();
    if (pause() || fraction === progression) return;
    progression = fraction;
    regler(fraction * 167);
  }
  function mesurer() {
    const hauteur = window.innerHeight;
    const entete = document.querySelector('.bandeau');
    const haut = getComputedStyle(entete).position === 'sticky' ? entete.offsetHeight : 0;
    // Départ à un tiers de l’écran depuis le bas. À 167 h, les deux cadrans
    // sont encore visibles, y compris quand l’agenda passe au-dessus du corps.
    seuil = hauteur * 2 / 3;
    const cadrans = trouver('.forme').getBoundingClientRect().top - fiche.getBoundingClientRect().top;
    distance = seuil + cadrans - haut - 24;
    dernierDecalage = undefined;
    if (reduire.matches || !CSS.supports('translate', '0 1px')) {
      rampe = rallonge = 0;
      parcours.style.removeProperty('padding-bottom');
      parcours.style.removeProperty('--avance');
      demo.style.removeProperty('--avance');
      for (const bloc of [fiche, demo, assistant]) bloc.style.removeProperty('--decalage');
      if (!reduire.matches) defiler();
      return;
    }
    // Sur chaque rampe, la vitesse moyenne vaut 75 % de la vitesse normale.
    rampe = Math.min(160, hauteur * .16, distance / 5);
    rallonge = distance - rampe;
    parcours.style.paddingBottom = rallonge + 'px';
    // Inverser le ralentissement pour retrouver la position des deux ancres.
    // Sur une tablette haute, le suivi apparaît dès l'arrivée sur la démo.
    const marge = parseFloat(getComputedStyle(document.documentElement).scrollPaddingTop);
    function calerAncre(bloc, cible) {
      const trajet = Math.max(0, seuil - marge - cible);
      const avance = trajet < .75 * rampe
        ? rampe * (1 - Math.sqrt(1 - trajet / rampe)) ** 2
        : trajet - rampe / 2;
      bloc.style.setProperty('--avance', avance + 'px');
    }
    const suivi = getComputedStyle(parcours.parentElement);
    calerAncre(parcours, parseFloat(suivi.scrollMarginTop));
    const margeDemo = parseFloat(getComputedStyle(demo).getPropertyValue('--ancre-demo')) || 0;
    calerAncre(demo, margeDemo + demo.offsetHeight + parseFloat(suivi.marginTop));
    defiler();
  }
  function changerAnimation() {
    chargerCorps();
    if (pause()) regler(etat.h);
    progression = undefined;
    mesurer();
  }
  curseur.addEventListener('input', () => {
    // Le défilement provoqué par la prise de focus ne doit pas annuler le réglage manuel.
    if (!pause()) progression = ralentir();
    regler(curseur.valueAsNumber, true);
  });
  window.addEventListener('scroll', () => {
    if (!defilement && !reduire.matches) defilement = requestAnimationFrame(defiler);
  }, {passive:true});
  window.addEventListener('resize', mesurer);
  reduire.addEventListener('change', changerAnimation);
  document.querySelector('.motion-switch').addEventListener('click', changerAnimation);
  fiche.hidden = false;
  if ('IntersectionObserver' in window) {
    const approche = new IntersectionObserver(([entree]) => {
      if (!entree.isIntersecting) return;
      approche.disconnect();
      proche = true;
      chargerCorps();
    }, {rootMargin:'650px 0px'});
    approche.observe(fiche);
  } else {
    proche = true;
    chargerCorps();
  }
  trouver('.age b').textContent = en ? '36 yrs' : '36 ans';
  trouver('.aiguille').setAttribute('transform', 'rotate(-115.2)');
  dessiner(performance.now(), true);
  document.addEventListener('DOMContentLoaded', mesurer, {once:true});
}
if (typeof document !== 'undefined') document.querySelectorAll('.semaine').forEach(afficherSemaine);
