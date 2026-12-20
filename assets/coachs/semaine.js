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

function afficherSemaine(fiche) {
  const en = document.documentElement.lang === 'en';
  const jours = en ? 'Tuesday Wednesday Thursday Friday Saturday Sunday Monday Tuesday' :
    'Mardi Mercredi Jeudi Vendredi Samedi Dimanche Lundi Mardi';
  const trouver = s => fiche.querySelector(s);
  const curseur = trouver('input');
  const boutons = fiche.querySelectorAll('button');
  const corps = fiche.querySelectorAll('.silhouette');
  const lignes = fiche.querySelectorAll('.bilan');
  let second = false;
  function dessiner() {
    const {h, nuits, sommeil, forme, repas, muscles} = instantSemaine(curseur.valueAsNumber, second);
    const heure = (19 + h) % 24;
    const jour = jours.split(' ')[Math.floor((19 + h) / 24)];
    const date = jour + ' · ' + (en ? heure + ':00' : heure + ' h') + ' · +' + h + ' h';
    trouver('strong').textContent = date;
    curseur.setAttribute('aria-valuetext', date);
    const n = sommeil[nuits - 1];
    const valeurs = [nuits ? Math.floor(n / 60) + ' h ' + String(n % 60).padStart(2, '0') : '—',
      !h ? '—' : repas.filter(v => v === 1).length + ' / ' + repas.filter(Boolean).length,
      nuits ? forme[nuits - 1] + ' / 100' : '—'];
    const ecart = forme[nuits - 1] - forme[nuits - 2];
    let lecture = en ? 'The first night will appear at 07:00.' : 'La première nuit apparaîtra à 7 h.';
    if (nuits === 1) lecture = en ? 'First morning. This score is your starting point.' : 'Premier réveil. Ce score te servira de point de comparaison.';
    if (nuits > 1) {
      lecture = (en ? 'Readiness since yesterday' : 'Forme depuis hier') + ' · ' + (ecart > 0 ? '+' : '−') + Math.abs(ecart) + ' pts. ';
      if (ecart < 0) lecture += en ? 'Ask how your client feels before adapting the session.' : 'Demande à ton élève comment il se sent avant d’adapter la séance.';
    }
    trouver('.lecture-semaine').textContent = lecture;
    const series = [sommeil, repas, forme];
    lignes.forEach((ligne, i) => {
      ligne.querySelector('b').textContent = valeurs[i];
      ligne.querySelectorAll('i').forEach((barre, j) => {
        const v = series[i][j];
        barre.className = v > 0 ? 'rempli' : v < 0 ? 'absent' : '';
        barre.style.height = v > 0 ? (v * [100 / 540, 100, 1][i]) + '%' : '';
      });
    });
    fiche.querySelectorAll('progress').forEach((barre, i) => {
      barre.value = muscles[i];
      barre.nextElementSibling.textContent = Math.floor(muscles[i] * 100) + ' %';
      fiche.style.setProperty('--muscle' + i, 1 - muscles[i]);
    });
  }
  boutons.forEach((b, i) => b.addEventListener('click', () => {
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
