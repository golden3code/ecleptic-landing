/* Les liens vers les fiches restent utilisables sans le rendu de la lentille. */
(() => {
  const ciel = document.querySelector('.fonctions .ciel');
  if (!ciel) return;
  const liens = [...ciel.querySelectorAll('li a')];
  const loupe = ciel.querySelector('.loupe');
  const surfaces = [...loupe.querySelectorAll('canvas')];
  const fond = loupe.querySelector('.fond');
  let courant = liens.findIndex(lien => lien.classList.contains('choisie'));
  let demande = 0, plan = 0;

  // Mesurer le texte du bas sans déplacer le cercle quand une icône grossit au survol.
  if (window.ResizeObserver) {
    const cadre = ciel.closest('main');
    const libelleBas = ciel.querySelector('[data-fonction="bilans"] .nom');
    new ResizeObserver(([entree]) => {
      cadre.style.setProperty('--hauteur-libelle', entree.contentRect.height + 'px');
    }).observe(libelleBas);
  }

  // Quelques reflets changent d'étoile à chaque cycle, pendant le temps sombre.
  const etoiles = [...ciel.querySelectorAll('.constellation circle, .dispersion circle')].filter(point =>
    point.r.baseVal.value >= 1 && Number(point.getAttribute('opacity')) >= .13 &&
    Math.hypot(point.cx.baseVal.value - 500, point.cy.baseVal.value - 500) > 315);
  const scintillements = ciel.querySelector('.scintillements');
  for (let i = 0; i < 16; i++) {
    const eclat = document.createElementNS(scintillements.namespaceURI, 'circle');
    const periode = 3.1 + Math.random() * 2.9;
    eclat.style.setProperty('--periode', periode + 's');
    eclat.style.setProperty('--decalage', -Math.random() * periode + 's');
    function placer() {
      const point = etoiles[Math.floor(Math.random() * etoiles.length)];
      eclat.setAttribute('cx', point.getAttribute('cx'));
      eclat.setAttribute('cy', point.getAttribute('cy'));
      eclat.setAttribute('r', 7 + point.r.baseVal.value * 2.7);
      eclat.style.setProperty('--eclat', Math.min(1, .52 + Number(point.getAttribute('opacity'))));
    }
    placer();
    eclat.addEventListener('animationiteration', placer);
    scintillements.append(eclat);
  }

  // Centre du détail et largeur de la vue, en proportion de la capture d'origine.
  const cadrages={
   'programmes':[.406,.306,.56], 'nutrition':[.413,.48,.59], 'suivi':[.376,.428,.568],
   'agenda':[.47,.38,.558], 'messagerie':[.857,.387,.585], 'paiements':[.857,.453,.534],
   'bilans':[.296,.44,.49], 'page-publique':[.321,.395,.592], 'sport-map':[.317,.446,.483],
   'appli':[.5,.57,.45], 'equipe':[.336,.402,.498], 'integrations':[.313,.397,.502]
  };

  // La réfraction s'accentue vers le bord. Les niveaux de résolution simulent
  // la profondeur de champ sans modifier les images des fiches.
  function cristal(img, surface, [cx,cy,largeur]) {
    // La capture s'ouvre sur les côtés sans étirer le texte au centre.
    const d=Math.min(840,Math.max(380,Math.round(loupe.clientHeight*Math.max(devicePixelRatio,1.65))));
    const colonnes=Math.round(d*loupe.clientWidth/loupe.clientHeight);
    const rapport=colonnes/d;
    const resolution=d<490?1024:2048;
    const echantillons=[];
    let source=img;
    for(let n=0;n<6;n++){
      const couche=document.createElement('canvas');
      const w=couche.width=resolution/2**n;
      const h=couche.height=w*.625;
      const c=couche.getContext('2d',{willReadFrequently:true});
      c.imageSmoothingQuality='high';
      c.drawImage(source,0,0,w,h);
      echantillons.push({w,h,valeurs:c.getImageData(0,0,w,h).data});
      source=couche;
    }
    surface.width=colonnes;
    surface.height=d;
    const pinceau=surface.getContext('2d');
    const sortie=pinceau.createImageData(colonnes,d);
    const pixels=sortie.data;
    function lire(n,x,y){
      const {w,h,valeurs}=echantillons[n];
      const px=Math.min(w-1.001,Math.max(0,x*w-.5)),py=Math.min(h-1.001,Math.max(0,y*h-.5));
      const a=px|0,b=py|0,t=px-a,f=py-b;
      const j=(b*w+a)*4,k=j+w*4;
      for(let i=0;i<3;i++){
        const haut=valeurs[j+i]*(1-t)+valeurs[j+i+4]*t;
        const bas=valeurs[k+i]*(1-t)+valeurs[k+i+4]*t;
        teinte[i]=(1-f)*haut+f*bas;
      }
    }
    const teinte=[0,0,0];
    const base=Math.max(0,Math.log2(resolution*largeur*.62/d)-.16);
    for(let v=0;v<d;v++){
      const y=(v+.5)*2/d-1;
      for(let u=0;u<colonnes;u++){
        const x=(u+.5)*2/colonnes-1;
        const r=x*x+y*y;
        if(r>1)continue;
        const r2=r*r,r4=r2*r2;
        const angle=.035*r2+.755*r4*r;
        const co=Math.cos(angle),si=Math.sin(angle);
        const zoom=largeur*.5*(.62+.12*r+.45*r4+.29*r4*r4);
        const horizontal=x*rapport;
        let X=cx+(horizontal*co-y*si)*zoom, Y=cy+(y*co+horizontal*si)*zoom*1.6;
        X=1-Math.abs(1-Math.abs(X));Y=1-Math.abs(1-Math.abs(Y));
        const flou=Math.min(5,base+.23*r+7.25*r4);
        const niveau=Math.floor(flou);
        const part=flou-niveau;
        lire(niveau,X,Y);
        const rouge=teinte[0],vert=teinte[1],bleu=teinte[2];
        if(part>0)lire(niveau+1,X,Y);
        const j=4*(u+v*colonnes);
        const intensite=1.27+.38*r2;
        pixels[j]=(rouge+(teinte[0]-rouge)*part)*intensite;
        pixels[j+1]=(vert+(teinte[1]-vert)*part)*intensite;
        pixels[j+2]=(bleu+(teinte[2]-bleu)*part)*intensite;
        pixels[j+3]=255;
      }
    }
    pinceau.putImageData(sortie,0,0);
    if (ouverture && !loupe.classList.contains('prete')) {
      ouverture.deformer = preparerDistorsion(pinceau, sortie);
    }
  }

  // La trajectoire continue même si la photo tarde à charger ou change au survol.
  let ouverture;
  function animerOuverture() {
    const liste = ciel.querySelector('ul');
    const animations = liste.getAnimations?.({subtree:true}) || [];
    const sortie = animations.find(a => a.animationName === 'deployer');
    const noms = animations.filter(a => a.animationName === 'reveler');
    if (!sortie || !noms.length) return;
    const {delay: debutSortie, endTime: arrivee} = sortie.effect.getComputedTiming();
    const horaires = noms.map(a => a.effect.getComputedTiming());
    const fin = Math.max(...horaires.map(h => h.endTime));
    const dernier = noms[horaires.findIndex(h => h.endTime === fin)];
    function progression(temps, debut, terme) {
      const t = Math.max(0, Math.min(1, (temps - debut) / (terme - debut)));
      return t * t * (3 - 2 * t);
    }
    // Le déplacement tangentiel r(1-r²)² est maximal à r² = 1/5.
    // Le verre lit les pixels à rebours du déplacement visible.
    function angleVisible(force, rotation) {
      const torsion = force * (1 - 1/5) ** 2;
      return Math.atan2(-rotation * torsion, 1 + .6 * torsion) * 180 / Math.PI;
    }
    const amplitude = .94, forceInverse = .7, depassement = 4;
    const sommet = angleVisible(forceInverse, -amplitude);
    // Chaque nom relâche une part de la torsion jusqu'au freinage final.
    function torsionRestante(temps) {
      let retour = 0;
      for (const {delay, endTime, duration} of horaires) {
        retour += progression(temps, Math.max(arrivee, delay - duration / 2), Math.min(fin, endTime + duration / 2));
      }
      return 1 - retour / horaires.length;
    }
    // Raccorder la courbe à la vitesse mesurée sur 2 ms. Le facteur cubique
    // annule la vitesse et l'accélération à la fin, sans prolonger l'ouverture.
    const dureeFreinage = 400, freinage = fin - dureeFreinage;
    const reste = torsionRestante(freinage);
    const vitesse = (torsionRestante(freinage - 1) - torsionRestante(freinage + 1)) / 2;
    const pente = 3 - vitesse * dureeFreinage / reste;
    ouverture = {};
    function dessiner() {
      const temps = dernier.currentTime;
      if (temps == null || temps >= fin) {
        liste.style.removeProperty('--orbite');
        ouverture.deformer?.(0, 0);
        ouverture = null;
        return;
      }
      // Garder l'aspiration au centre pendant que la rotation change de sens.
      const inversion = progression(temps, debutSortie, arrivee);
      const rotation = amplitude * (1 - 2 * inversion);
      const t = (temps - freinage) / dureeFreinage;
      const tension = t <= 0 ? torsionRestante(temps) : reste * (1 - t) ** 3 * Math.exp(pente * t);
      const intensite = 1 - (1 - forceInverse) * inversion;
      const force = progression(temps, 0, debutSortie) * intensite * tension;
      if (temps >= debutSortie) {
        const angle = angleVisible(force, rotation);
        const orbite = temps < arrivee ? angle - sommet + depassement : depassement * angle / sommet;
        liste.style.setProperty('--orbite', orbite + 'deg');
      }
      ouverture.deformer?.(force, rotation, progression(temps, freinage, freinage + dureeFreinage / 2));
      requestAnimationFrame(dessiner);
    }
    requestAnimationFrame(dessiner);
  }

  function preparerDistorsion(pinceau, image) {
    const {width, height} = image;
    const entree = image.data;
    const originale = new Uint32Array(entree.buffer);
    const vue = pinceau.createImageData(width, height);
    const sortie = vue.data;
    const pixels = new Uint32Array(sortie.buffer);
    pixels.set(originale);
    // Le verre et ses reflets restent fixes. Ne recalculer que la partie centrale.
    const rx = width * .41, ry = height * .41;
    const gauche = Math.floor(width / 2 - rx), haut = Math.floor(height / 2 - ry);
    return (force, rotation, lissage) => {
      const actif = pinceau.canvas.classList.contains('actif');
      if (!actif || force === 0) {
        pinceau.putImageData(image, 0, 0);
        if (!actif) ouverture.deformer = null;
        return;
      }
      for (let v = haut; v < height - haut; v++) {
        const y = (v + .5 - height / 2) / ry;
        const debut = v * width;
        for (let u = gauche; u < width - gauche; u++) {
          const x = (u + .5 - width / 2) / rx;
          const bord = 1 - x*x - y*y;
          if (bord <= 0) continue;
          const torsion = force * bord * bord;
          const sx = u + torsion * (.6*x - rotation*y) * rx;
          const sy = v + torsion * (.6*y + rotation*x) * ry;
          const px = (sx + .5) | 0, py = (sy + .5) | 0;
          if (!lissage) {
            pixels[debut + u] = originale[py * width + px];
            continue;
          }
          // Passer progressivement du pixel le plus proche à la position exacte.
          // Toute la zone centrale est opaque, seules les trois couleurs varient.
          const ax = px + (sx - px) * lissage, ay = py + (sy - py) * lissage;
          const tx = ax - (ax | 0), ty = ay - (ay | 0);
          const i = ((ay | 0) * width + (ax | 0)) * 4;
          const k = i + 4 * width, j = 4 * (debut + u);
          for (let c = 0; c < 3; c++) {
            const premier = entree[i+c] * (1-tx) + entree[i+4+c] * tx;
            const second = entree[k+c] * (1-tx) + entree[k+4+c] * tx;
            sortie[j+c] = premier * (1-ty) + second * ty;
          }
        }
      }
      pinceau.putImageData(vue, 0, 0, gauche, haut, width - 2*gauche, height - 2*haut);
    };
  }

  // Ne charger que la capture consultée. Son nom reste le même dans les deux langues.
  function montrer(i) {
    const n = ++demande;
    courant = i;
    const lien = liens[i];
    const slug = lien.dataset.fonction;
    const [cx, cy] = cadrages[slug];
    const cle = slug + '-' + loupe.clientWidth + 'x' + loupe.clientHeight;
    liens.forEach((element, k) => element.classList.toggle('choisie', k === i));
    loupe.href = lien.href;
    loupe.setAttribute('aria-label', loupe.dataset.ouvrir + ' ' + lien.getAttribute('aria-label'));
    if (surfaces[plan].dataset.cle === cle && loupe.classList.contains('prete')) return;

    const img = new Image();
    const afficherFond = () => {
      fond.style.backgroundImage = 'url("' + img.src + '")';
      fond.style.backgroundPosition = (cx * 100) + '% ' + (cy * 100) + '%';
    };
    img.onload = () => requestAnimationFrame(() => {
      if (n !== demande) return;
      const suivant = 1 - plan;
      try {
        if (surfaces[suivant].dataset.cle !== cle) {
          cristal(img, surfaces[suivant], cadrages[slug]);
          surfaces[suivant].dataset.cle = cle;
        }
        surfaces[suivant].classList.add('actif');
        surfaces[plan].classList.remove('actif');
        plan = suivant;
        loupe.classList.add('prete');
      } catch {
        afficherFond();
        loupe.classList.remove('prete');
        surfaces.forEach(s => s.classList.remove('actif'));
      }
    });
    img.onerror = () => {
      if (n !== demande) return;
      loupe.classList.remove('prete');
      surfaces.forEach(s => s.classList.remove('actif'));
      fond.style.backgroundImage = 'none';
    };
    img.src = '/assets/coachs/captures/' + slug + '.webp';
    if (!loupe.classList.contains('prete')) afficherFond();
  }

  function parcourir(pas) {
    montrer((courant + pas + liens.length) % liens.length);
  }
  for (const [i, lien] of liens.entries()) {
    lien.addEventListener('pointerenter', ev => {
      if (ev.pointerType === 'mouse') montrer(i);
    });
    lien.addEventListener('focus', () => montrer(i));
    lien.addEventListener('keydown', ev => {
      const sens = {ArrowLeft:-1, ArrowRight:1, ArrowUp:-1, ArrowDown:1}[ev.key];
      if (!sens) return;
      ev.preventDefault();
      liens[(i + sens + liens.length) % liens.length].focus();
    });
  }
  loupe.addEventListener('keydown', ev => {
    if (ev.key === 'ArrowRight' || ev.key === 'ArrowLeft') {
      ev.preventDefault();
      parcourir(ev.key === 'ArrowRight' ? 1 : -1);
    }
  });

  // Distinguer une consultation par balayage de l'ouverture de la fiche.
  let depart, balaye = false;
  loupe.addEventListener('pointerdown', ev => {
    balaye = false;
    if (ev.pointerType === 'mouse') return;
    depart = [ev.clientX, ev.clientY];
    loupe.setPointerCapture(ev.pointerId);
  });
  loupe.addEventListener('pointercancel', () => { depart = null; });
  loupe.addEventListener('pointerup', ev => {
    if (!depart) return;
    const dx = ev.clientX - depart[0], dy = ev.clientY - depart[1];
    if (Math.abs(dx) > Math.max(22, Math.abs(dy) * 1.3)) {
      balaye = true;
      parcourir(dx < 0 ? 1 : -1);
    }
    depart = null;
  });
  loupe.addEventListener('click', ev => {
    if (balaye && ev.detail) {
      ev.preventDefault();
      balaye = false;
    }
  });
  let relecture;
  window.addEventListener('resize', () => {
    clearTimeout(relecture);
    relecture = setTimeout(() => montrer(courant), 120);
  });
  animerOuverture();
  montrer(courant);
})();
