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
  montrer(courant);
})();
