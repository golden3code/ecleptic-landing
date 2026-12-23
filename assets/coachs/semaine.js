// Semaine fictive, du mardi à 19 h au mardi à 18 h. Les durées et les points
// servent uniquement à l’animation et ne reproduisent pas le calcul de l’application.
const entrainements = [
  {h:0, zones:{delts:72, pecs:84, biceps:54}, effort:17},
  {h:23, emoji:'🎾', sport:'tennis', zones:{avantbras:36, delts:48, quad:42}, effort:13},
  {h:41, emoji:'🚴', sport:'velo', zones:{quad:48, mollets:36, hanches:42}, effort:15},
  {h:88, emoji:'🏃', sport:'course', zones:{mollets:42, quad:48, abdos:30}, effort:14},
  {h:116, emoji:'🏊', sport:'natation', zones:{delts:54, pecs:48, biceps:36}, effort:12},
  {h:162, emoji:'🏋️', sport:'musculation', zones:{pecs:84, delts:72, biceps:54, triceps:48}, effort:17}
];
const sommeil = [400, 420, 470, 450, 365, 390, 430];
const repasSemaine = Array.from({length:21}, (_, i) => ({
  h:24 * Math.floor(i / 3) + [1, 13, 18][i % 3], note:![3, 5, 16].includes(i)
}));

function instantSemaine(h) {
  const nuits = Math.floor((h + 12) / 24);
  const moyenne = nuits ? sommeil.slice(0, nuits).reduce((a,b) => a + b, 0) / nuits : 0;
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
  return {h, nuits, moyenne, seances, fatigue, score, jauges};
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
  // Étaler les nuits déjà observées sur la largeur du tracé sans déformer le point.
  const echelle = 204 / Math.max(34, finX - 7);
  svg.style.setProperty('--echelle', echelle);
  point.setAttribute('cx', 7 + (finX - 7) * echelle);
  point.setAttribute('cy', finY);
  point.setAttribute('opacity', Math.min(1, progression));
}

// Deux demi-tours de part et d’autre de la pause de face.
function tourDuCorps(ecart, portee, pause) {
  const trajet = Math.max(0, Math.abs(ecart) - pause);
  return Math.sign(ecart) * .5 * Math.min(1, trajet / (portee - pause));
}

function libellesSemaine(lang) {
  const textes = {
    fr: {
      jours:'Mardi Mercredi Jeudi Vendredi Samedi Dimanche Lundi Mardi',
      sports:{tennis:'Tennis', velo:'Vélo', course:'Course à pied', natation:'Natation', musculation:'Musculation'},
      muscles:{delts:'Deltoïdes', pecs:'Pectoraux', biceps:'Biceps', triceps:'Triceps', quad:'Quadriceps',
        mollets:'Mollets', abdos:'Abdominaux', hanches:'Fléchisseurs', avantbras:'Avant-bras'},
      moyenne:'Moyenne'
    },
    en: {
      jours:'Tuesday Wednesday Thursday Friday Saturday Sunday Monday Tuesday',
      sports:{tennis:'Tennis', velo:'Cycling', course:'Run', natation:'Swim', musculation:'Strength training'},
      muscles:{delts:'Deltoids', pecs:'Pectorals', biceps:'Biceps', triceps:'Triceps', quad:'Quadriceps',
        mollets:'Calves', abdos:'Abs', hanches:'Hip flexors', avantbras:'Forearms'},
      moyenne:'Average'
    },
    es: {
      jours:'Martes Miércoles Jueves Viernes Sábado Domingo Lunes Martes',
      sports:{tennis:'Tenis', velo:'Ciclismo', course:'Carrera', natation:'Natación', musculation:'Musculación'},
      muscles:{delts:'Deltoides', pecs:'Pectorales', biceps:'Bíceps', triceps:'Tríceps', quad:'Cuádriceps',
        mollets:'Gemelos', abdos:'Abdominales', hanches:'Flexores', avantbras:'Antebrazos'},
      moyenne:'Media'
    },
    de: {
      jours:'Dienstag Mittwoch Donnerstag Freitag Samstag Sonntag Montag Dienstag',
      sports:{tennis:'Tennis', velo:'Radfahren', course:'Laufen', natation:'Schwimmen', musculation:'Krafttraining'},
      muscles:{delts:'Deltamuskeln', pecs:'Brust', biceps:'Bizeps', triceps:'Trizeps', quad:'Quadrizeps',
        mollets:'Waden', abdos:'Bauch', hanches:'Hüftbeuger', avantbras:'Unterarme'},
      moyenne:'Schnitt'
    },
    it: {
      jours:'Martedì Mercoledì Giovedì Venerdì Sabato Domenica Lunedì Martedì',
      sports:{tennis:'Tennis', velo:'Ciclismo', course:'Corsa', natation:'Nuoto', musculation:'Allenamento con i pesi'},
      muscles:{delts:'Deltoidi', pecs:'Pettorali', biceps:'Bicipiti', triceps:'Tricipiti', quad:'Quadricipiti',
        mollets:'Polpacci', abdos:'Addominali', hanches:'Flessori', avantbras:'Avambracci'},
      moyenne:'Media'
    },
    nl: {
      jours:'Dinsdag Woensdag Donderdag Vrijdag Zaterdag Zondag Maandag Dinsdag',
      sports:{tennis:'Tennis', velo:'Fietsen', course:'Hardlopen', natation:'Zwemmen', musculation:'Krachttraining'},
      muscles:{delts:'Schouders', pecs:'Borst', biceps:'Biceps', triceps:'Triceps', quad:'Quadriceps',
        mollets:'Kuiten', abdos:'Buikspieren', hanches:'Heupbuigers', avantbras:'Onderarmen'},
      moyenne:'Gemiddeld'
    },
    pt: {
      jours:'Terça-feira Quarta-feira Quinta-feira Sexta-feira Sábado Domingo Segunda-feira Terça-feira',
      sports:{tennis:'Tênis', velo:'Ciclismo', course:'Corrida', natation:'Natação', musculation:'Musculação'},
      muscles:{delts:'Deltoides', pecs:'Peitorais', biceps:'Bíceps', triceps:'Tríceps', quad:'Quadríceps',
        mollets:'Panturrilhas', abdos:'Abdominais', hanches:'Flexores', avantbras:'Antebraços'},
      moyenne:'Média'
    }
  };
  return textes[lang] || textes.fr;
}

function afficherSemaine(fiche) {
  const langue = document.documentElement.lang.slice(0, 2);
  const texte = libellesSemaine(langue);
  const jours = texte.jours.split(' ');
  const heureLocale = heure => heure + (langue === 'fr' ? ' h' : ':00');
  const trouver = s => fiche.querySelector(s);
  const curseur = trouver('input');
  const silhouette = trouver('.silhouette');
  const couches = fiche.querySelectorAll('[data-zone]');
  const graduations = fiche.querySelectorAll('.forme .graduations path');
  const barres = fiche.querySelectorAll('progress');
  const agenda = jours.slice(1).map(jour => {
    const caseJour = document.createElement('li');
    const sport = document.createElement('span');
    // Au Brésil, deux lettres ne distinguent pas lundi et vendredi.
    caseJour.append(jour.slice(0, langue === 'pt' ? 3 : 2), sport);
    trouver('.agenda-semaine').append(caseJour);
    return sport;
  });
  const duree = minutes => Math.floor(minutes / 60) + ' h ' + String(minutes % 60).padStart(2, '0');
  const reduire = matchMedia('(prefers-reduced-motion: reduce)');
  const semaine = Array.from({length:168}, (_, h) => instantSemaine(h));
  const fatigue = {};
  let etat, score = semaine[0].score;
  let position = 0, cible = 0, courbe = 0, image, precedent;
  let rotation, chargement, proche = false;
  let tour = -.5, cibleTour = -.5;

  function tourner() {
    if (reduire.matches) silhouette.classList.remove('relief');
    else if (rotation) rotation(tour, fatigue);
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
        const detail = jours[i + 1] + ' · ' + heureLocale(heure) + ' · ' + texte.sports[seance.sport];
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

  function afficherHeure({h, nuits, moyenne, seances, jauges}) {
    const heure = (19 + h) % 24;
    const jour = Math.floor((19 + h) / 24);
    const date = jours[jour] + ' · ' + heureLocale(heure);
    trouver('.compteur b').textContent = h + ' h';
    curseur.setAttribute('aria-valuetext', date + ' · +' + h + ' h');
    if (nuits !== etat?.nuits) {
      trouver('.nuit b').textContent = nuits ? duree(sommeil[nuits - 1]) : '—';
      trouver('.nuit small').textContent = nuits ? texte.moyenne + ' · ' + duree(Math.round(moyenne)) : '';
    }
    if (seances.length !== etat?.seances.length) {
      afficherSeances(seances);
      barres.forEach((barre,i) => { barre.parentElement.querySelector('span').textContent = texte.muscles[jauges[i]]; });
    }
  }

  function afficherScore(valeur) {
    if (valeur !== score || !trouver('.forme b').textContent) {
      score = valeur;
      trouver('.forme b').textContent = score;
      graduations.forEach((trait, i) => trait.classList.toggle('allume', (i || 50) * 2 <= score));
    }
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
    tour = avancer(tour, cibleTour, .0001, .05);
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
    if (manuel) cibleTour = tourDuCorps(heures / 167 - .5, .5, .15);
    else curseur.value = Math.round(heures);
    if (manuel && Math.abs(position - cible) <= 1) position = cible;
    if (reduire.matches) {
      if (image) cancelAnimationFrame(image);
      dessiner(performance.now(), true);
    } else if (!image) {
      precedent = performance.now();
      image = requestAnimationFrame(dessiner);
    }
  }

  const parcours = fiche.closest('.parcours-semaine');
  const bande = fiche.closest('.bande-suivi');
  const section = bande.parentElement;
  const demo = bande.querySelector('#demo');
  const assistant = document.querySelector('#ia');
  let seuil, distance, rampe, rallonge, defilement, progression, dernierDecalage;
  let milieuCorps, portee, pause;

  // La page défile librement. La fiche avance de 1 à 0,5 px par pixel
  // défilé, puis reprend sa vitesse initiale avec la même rampe en sortie.
  function ralentir() {
    if (!distance) return 0;
    const trajet = seuil - section.getBoundingClientRect().top;
    if (!rallonge) return trajet;
    const total = distance + rallonge;
    const avance = Math.max(0, Math.min(total, trajet));
    const bord = Math.min(avance, total - avance);
    const frein = bord < rampe ? bord * bord / (4 * rampe) : bord / 2 - rampe / 4;
    const decalage = avance <= total / 2 ? frein : rallonge - frein;
    // Garder les mêmes espaces avec les flèches et le micro.
    if (decalage !== dernierDecalage) {
      dernierDecalage = decalage;
      bande.style.setProperty('--decalage', decalage + 'px');
      assistant.style.setProperty('--decalage', (decalage - rallonge) + 'px');
    }
    // Conserver aussi le trajet avant la première heure et après la dernière.
    return trajet - decalage;
  }
  function defiler() {
    defilement = null;
    if (reduire.matches || !distance) return;
    const trajet = ralentir();
    if (trajet === progression) return;
    progression = trajet;
    const fraction = Math.max(0, Math.min(1, trajet / distance));
    const angle = tourDuCorps(trajet - milieuCorps, portee, pause);
    if (angle === cibleTour && fraction * 167 === cible) return;
    cibleTour = angle;
    regler(fraction * 167);
  }
  function mesurer() {
    const hauteur = window.innerHeight;
    const entete = document.querySelector('.bandeau');
    const haut = getComputedStyle(entete).position === 'sticky' ? entete.offsetHeight : 0;
    // Sur un écran haut, garder la marge sous les chiffres jusqu’à la sortie du haut de la bande.
    const avantSuivi = parcours.getBoundingClientRect().top - bande.getBoundingClientRect().top;
    const depart = Math.min(hauteur * 2 / 3, avantSuivi);
    seuil = depart - avantSuivi;
    // À 167 h, le cadran est encore visible.
    const hautFiche = fiche.getBoundingClientRect().top;
    const cadran = trouver('.forme').getBoundingClientRect().top - hautFiche;
    distance = depart + cadran - haut - 24;
    // Sur la silhouette de dos, le crâne et les pieds sont à 4,27 % et 94,42 % du cadre.
    // Commencer dès que la tête apparaît, indépendamment du départ du compteur.
    const corps = silhouette.getBoundingClientRect();
    const entree = depart + corps.top - hautFiche + corps.height * .0427 - hauteur;
    const sortie = depart + corps.top - hautFiche + corps.height * .9442 - haut;
    milieuCorps = (entree + sortie) / 2;
    portee = (sortie - entree) / 2;
    // Repartir avant que la tête ne disparaisse. Garder une courte pause même en paysage.
    const visible = hauteur - haut;
    pause = Math.max(visible * .04, Math.min(visible * .1, (visible - corps.height) / 4));
    progression = undefined;
    dernierDecalage = undefined;
    if (reduire.matches || !CSS.supports('translate', '0 1px')) {
      rampe = rallonge = 0;
      section.style.removeProperty('padding-bottom');
      parcours.style.removeProperty('--avance');
      demo.style.removeProperty('--avance');
      for (const bloc of [bande, assistant]) bloc.style.removeProperty('--decalage');
      if (!reduire.matches) defiler();
      return;
    }
    // Sur chaque rampe, la vitesse moyenne vaut 75 % de la vitesse normale.
    rampe = Math.min(160, hauteur * .16, distance / 5);
    rallonge = distance - rampe;
    section.style.paddingBottom = rallonge + 'px';
    // Inverser le ralentissement pour retrouver la position des deux ancres.
    // Sur une tablette haute, le suivi apparaît dès l'arrivée sur la démo.
    const marge = parseFloat(getComputedStyle(document.documentElement).scrollPaddingTop);
    function calerAncre(bloc, cible) {
      const trajet = Math.max(0, depart - marge - cible);
      const avance = trajet < .75 * rampe
        ? rampe * (1 - Math.sqrt(1 - trajet / rampe)) ** 2
        : trajet - rampe / 2;
      bloc.style.setProperty('--avance', avance + 'px');
    }
    const suivi = getComputedStyle(parcours.parentElement);
    calerAncre(parcours, parseFloat(suivi.scrollMarginTop));
    const margeDemo = parseFloat(getComputedStyle(demo).getPropertyValue('--ancre-demo')) || 0;
    calerAncre(demo, margeDemo + avantSuivi);
    defiler();
  }
  function changerAnimation() {
    chargerCorps();
    if (reduire.matches) regler(etat.h);
    progression = undefined;
    mesurer();
  }
  curseur.addEventListener('input', () => {
    // Le défilement provoqué par la prise de focus ne doit pas annuler le réglage manuel.
    if (!reduire.matches) progression = ralentir();
    regler(curseur.valueAsNumber, true);
  });
  window.addEventListener('scroll', () => {
    if (!defilement && !reduire.matches) defilement = requestAnimationFrame(defiler);
  }, {passive:true});
  window.addEventListener('resize', mesurer);
  reduire.addEventListener('change', changerAnimation);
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
  dessiner(performance.now(), true);
  document.addEventListener('DOMContentLoaded', mesurer, {once:true});
}
if (typeof document !== 'undefined') document.querySelectorAll('.semaine').forEach(afficherSemaine);
