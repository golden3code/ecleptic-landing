// Deux semaines illustratives, du mardi à 19 h au mardi à 18 h.
function instantSemaine(heures, second) {
  const h = Math.min(167, Math.max(0, Math.round(heures)));
  const nuits = Math.floor((h + 12) / 24);
  const sommeil = second ? [400, 420, 470, 450, 365, 390, 430] : [460, 425, 410, 250, 510, 440, 465];
  const forme = second ? [71, 76, 80, 83, 68, 72, 81] : [64, 72, 78, 54, 69, 80, 86];
  const absents = second ? [3, 5, 16] : [9, 10];
  const repas = Array.from({length: 21}, (_, i) => {
    const heure = 24 * Math.floor(i / 3) + [1, 13, 18][i % 3];
    return h < heure ? 0 : absents.includes(i) ? -1 : 1;
  });
  const muscles = (second ? [84, 72, 54] : [96, 78, 60]).map(d => Math.min(1, h / d));
  return {h, nuits, sommeil: sommeil.slice(0, nuits), forme: forme.slice(0, nuits), repas, muscles};
}

// Les jours à venir restent vides. Les écarts ne comparent que deux observations.
function tracerSemaine(svg, valeurs, min, max) {
  const trait = svg.querySelector('.trait');
  const surface = svg.querySelector('.surface');
  const point = svg.querySelector('circle');
  svg.style.visibility = valeurs.length ? 'visible' : 'hidden';
  if (!valeurs.length) return;
  const x = i => 7 + i * 34;
  const y = v => 59 - 50 * (v - min) / (max - min);
  let d = 'M7 ' + y(valeurs[0]);
  for (let i = 1; i < valeurs.length; i++) {
    const milieu = x(i) - 17;
    d += ' C' + milieu + ' ' + y(valeurs[i-1]) + ' ' + milieu + ' ' + y(valeurs[i]) + ' ' + x(i) + ' ' + y(valeurs[i]);
  }
  const fin = valeurs.length - 1;
  trait.setAttribute('d', d);
  surface.setAttribute('d', d + ' V70 H7 Z');
  point.setAttribute('cx', x(fin));
  point.setAttribute('cy', y(valeurs[fin]));
}

function afficherSemaine(fiche) {
  const en = document.documentElement.lang === 'en';
  const jours = (en ? 'Tuesday Wednesday Thursday Friday Saturday Sunday Monday Tuesday' :
    'Mardi Mercredi Jeudi Vendredi Samedi Dimanche Lundi Mardi').split(' ');
  const trouver = s => fiche.querySelector(s);
  const curseur = trouver('input');
  const boutons = fiche.querySelectorAll('.semaine-profil button');
  const corps = fiche.querySelectorAll('.silhouette');
  const mesures = fiche.querySelectorAll('.indicateur');
  const points = fiche.querySelectorAll('.points i');
  const barres = fiche.querySelectorAll('progress');
  const reperes = jours.map((jour, i) => {
    const marque = document.createElement('span');
    marque.textContent = jour.slice(0, 3);
    // Premier repère au départ, puis à midi chaque jour à partir du mercredi.
    marque.style.left = Math.max(0, i * 24 - 7) / 167 * 100 + '%';
    trouver('.jours').append(marque);
    return marque;
  });
  const duree = minutes => Math.floor(minutes / 60) + ' h ' + String(minutes % 60).padStart(2, '0');
  const variation = n => (n > 0 ? '+' : '−') + Math.abs(n);
  let second = false;

  function dessiner() {
    const {h, nuits, sommeil, forme, repas, muscles} = instantSemaine(curseur.valueAsNumber, second);
    const heure = (19 + h) % 24;
    const jour = Math.floor((19 + h) / 24);
    const date = jours[jour] + ' · ' + (en ? heure + ':00' : heure + ' h');
    trouver('.instant').textContent = date;
    trouver('.compteur b').textContent = h + ' h';
    curseur.setAttribute('aria-valuetext', date + ' · +' + h + ' h');
    fiche.style.setProperty('--temps', h / 167 * 100 + '%');
    reperes.forEach((marque, i) => marque.classList.toggle('actuel', i === jour));

    const nombre = repas.filter(v => v === 1).length;
    const attendus = repas.filter(Boolean).length;
    const ecart = forme[nuits - 1] - forme[nuits - 2];
    const moyenne = sommeil.reduce((a,b) => a+b, 0) / nuits;
    const valeurs = [nuits ? duree(sommeil[nuits - 1]) : '—',
      !h ? '—' : nombre + ' / ' + attendus, nuits ? forme[nuits - 1] + ' / 100' : '—'];
    const details = [
      nuits ? (en ? 'Average · ' : 'Moyenne · ') + duree(Math.round(moyenne)) : '',
      en ? 'Since the session' : 'Depuis la séance',
      nuits > 1 ? variation(ecart) + (en ? ' pts since yesterday' : ' pts depuis hier') : ''
    ];
    mesures.forEach((mesure, i) => {
      mesure.querySelector('b').textContent = valeurs[i];
      mesure.querySelector('small').textContent = details[i];
    });
    tracerSemaine(trouver('.nuit svg'), sommeil, 180, 540);
    tracerSemaine(trouver('.forme svg'), forme, 40, 100);
    points.forEach((point,i) => {
      point.className = repas[i] === 1 ? 'note-repas' : repas[i] === -1 ? 'absent' : '';
    });
    // Les couches de couleur et les jauges décrivent les mêmes groupes musculaires.
    const [pectoraux, deltoides, biceps] = muscles;
    [deltoides, pectoraux, biceps].forEach((valeur,i) => {
      barres[i].value = valeur;
      barres[i].previousElementSibling.textContent = Math.floor(valeur * 100) + ' %';
    });
    muscles.forEach((valeur,i) => fiche.style.setProperty('--muscle' + i, 1 - valeur));

    let message = en ? 'The first night will appear at 07:00.' : 'La première nuit apparaîtra à 7 h.';
    if (nuits === 1) message = en ? 'First morning. This score is your starting point.' : 'Premier réveil. Ce score te servira de point de comparaison.';
    if (nuits > 1) {
      const nom = second ? 'Noé' : 'Léa';
      if (ecart < 0) {
        message = en ? `Readiness is down. Ask how ${nom} feels before adjusting the session.` :
          `Score en baisse. Demande à ${nom} comment ${second ? 'il' : 'elle'} se sent avant d’adapter la séance.`;
      } else {
        message = en ? `${nom}’s readiness score is up ${ecart} points since yesterday.` :
          `Le score de ${nom} a progressé de ${ecart} points depuis hier.`;
      }
    }
    const legende = attendus > nombre ? (en ? ' Dotted outlines mark unlogged meals.' : ' Les pointillés indiquent les repas non notés.') : '';
    trouver('.lecture-semaine').textContent = message + legende;
  }
  boutons.forEach((bouton, i) => bouton.addEventListener('click', () => {
    second = Boolean(i);
    boutons.forEach((choix, j) => {
      choix.setAttribute('aria-pressed', String(i === j));
      corps[j].hidden = i !== j;
    });
    dessiner();
  }));
  curseur.addEventListener('input', dessiner);
  dessiner();
  fiche.hidden = false;
}
if (typeof document !== 'undefined') document.querySelectorAll('.semaine').forEach(afficherSemaine);
