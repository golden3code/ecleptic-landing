// Visite autonome. Les actions et les données viennent exclusivement des exemples ci-dessous.
(() => {
  const en = location.hash === '#en';
  const t = (fr, anglais) => en ? anglais : fr;
  const q = selecteur => document.querySelector(selecteur);
  const menu = q('nav'), contenu = q('main'), ouvrir = q('#ouvrir');
  const mention = t('Données fictives · Rien ne s’enregistre', 'Fictional data · Nothing is saved');
  const essai = t('Commencer mon essai', 'Start my trial');
  document.documentElement.lang = t('fr', 'en');
  q('#mode').textContent = t('Démo', 'Demo');
  q('#essai').textContent = essai;
  q('#info').textContent = mention;
  const noms = {
    accueil:t('Tableau de bord','Dashboard'), agenda:t('Agenda','Calendar'),
    eleves:t('Élèves','Clients'), finances:t('Finances','Finances'),
    sport:t('Sport','Training'), nutrition:'Nutrition', defis:t('Défis & expériences','Challenges & experiences'),
    documents:'Documents', messages:'Messages', studio:'Studio', society:'Society',
    connexions:t('Connexions','Connections'), reglages:t('Réglages','Settings'),
    prospects:t('Prospects','Leads'), communaute:'My Society'
  };
  const ferme = {
    finances:t('Retrouve ventes, factures et comptabilité.','Review sales, invoices and accounting.'),
    defis:t('Propose un défi entre deux séances.','Set a challenge between sessions.'),
    documents:t('Partage un questionnaire et retrouve les bilans.','Share a questionnaire and review check-ins.'),
    studio:t('Organise le suivi des élèves de ton équipe.','Coordinate clients across your team.'),
    connexions:t('Relie ton IA et tes agendas.','Connect your AI and calendars.'),
    reglages:t('Gère ton compte et ton abonnement.','Manage your account and plan.'),
    prospects:t('Suis tes demandes d’essai et tes relances.','Manage trial requests and follow-ups.'),
    communaute:t('Retrouve ta communauté et la carte.','Explore your community and map.')
  };
  const eleves = [
    ['Léa','18:00',t('Haut du corps A','Upper body A'),54,78,'4 h 10',2,[40,42,45]],
    ['Noé','10:00',t('Renforcement','Strength'),83,80,'7 h 30',3,[55,57,60]],
    ['Maya','14:30',t('Préparation 10 km','10K training'),79,76,'7 h 50',1,[30,32,35]]
  ];
  const exercices = [t('Tirage horizontal','Seated row'),t('Développé assis','Seated press'),t('Curl haltères','Dumbbell curl'),t('Élévations latérales','Lateral raises')];
  let personne = 0, selection = [0,1,2], duree = 45, envoi = false, reponse = false;
  const action = (id, texte = noms[id], prioritaire = false) =>
    `<button data-action="${id}" class="${prioritaire ? 'principal' : ''}">${texte}${ferme[id] ? ' <small>'+t('Essai','Trial')+'</small>' : ''}</button>`;
  const grille = (...cartes) => '<div class="grille">'+cartes.join('')+'</div>';
  const carte = (titre, texte, suite = '') => `<article><h2>${titre}</h2><p>${texte}</p>${suite}</article>`;
  const valeur = (titre, n, detail) => carte(titre, ' <span class="chiffre">'+n+'</span><br>'+detail);
  const ligne = (texte, suite) => `<div class="ligne"><span>${texte}</span>${suite}</div>`;
  const actions = (...boutons) => '<div class="actions">'+boutons.join('')+'</div>';
  const une = (rubrique, titre, detail, suite) => `<article class="une"><small>${rubrique}</small><h2>${titre}</h2><p>${detail}</p>${suite}</article>`;
  const groupes = [['accueil','agenda','eleves','finances'],['sport','nutrition','defis','documents'],['messages','studio','society'],['connexions','reglages']];
  menu.innerHTML = '<b>ECLEPTIC <span class="sur">COACH</span></b>'+groupes.map(groupe => groupe.map(id => action(id)).join('')).join('<hr>');
  const agenda = () => eleves.map((e,i) => ligne(e[1]+' · '+e[2], action('fiche'+i, e[0]+' →')));
  const seance = () => selection.map(i => ligne(exercices[i], '3 × 10')).join('');
  const voirLea = () => action('fiche0',t('Voir sa fiche','Open profile'),true);
  function accueil() {
    return une('18:00 · Léa', envoi ? t('Séance adaptée','Session updated') : t('Léa a dormi 4 h 10.','Léa slept for 4 h 10.'),
      envoi ? t('La séance apparaît dans ses messages fictifs.','The session appears in her simulated messages.') :
        t('Son score de forme passe de 78 à 54. Demande-lui comment elle se sent avant de modifier sa séance de 45 minutes.',
          'Her readiness fell from 78 to 54. Ask how she feels before changing her 45-minute session.'),
      actions(voirLea(),action('messages'))) +
      grille(carte(t('Aujourd’hui','Today'),t('Samedi · 3 séances','Saturday · 3 sessions'),agenda().slice(1).join('')+agenda()[0]),
        carte(t('Suivi','Follow-up'),envoi ? t('Léa a reçu la séance de ','Léa received the workout · ')+envoi.duree+' min' : t('Léa a écrit au sujet de ce soir.','Léa sent a message about tonight.'),
          action('messages',t('Voir la conversation','View conversation'))+ligne(t('Programme de Noé','Noé’s program'),action('fiche1',t('Voir sa fiche →','Open profile →')))));
  }
  function fiche(progression) {
    const [nom,heure,plan,score,hier,nuit,total,poids] = eleves[personne];
    const onglets = actions(action('eleves',t('← Élèves','← Clients')),action('fiche',t('Vue d’ensemble','Overview')),action('progression',t('Progression','Progress')));
    return onglets + (progression ?
      carte(t('Objectif de la semaine','Weekly goal'), total+t(' séances sur 3',' sessions out of 3'),
        `<progress aria-label="${t('Séances','Sessions')}" max="3" value="${total}"></progress>`) +
      carte(t('Squat · charge maximale estimée','Squat · estimated one-rep max'),t('Trois dernières semaines','Past three weeks'),
        poids.map((v,i) => ligne(t('Semaine ','Week ')+(i+1),v+' kg')).join('')) :
      grille(valeur(t('Dernière nuit','Last night'),nuit,t('Sommeil partagé','Shared sleep')),
        valeur(t('Forme','Readiness'),score+' / 100',t('Hier','Yesterday')+' · '+hier),
        valeur(t('Séances','Sessions'),total+' / 3',t('Cette semaine','This week')))+
      carte(heure+' · '+plan,personne===0 ? t('Léa partage son sommeil et son ressenti. Elle peut retirer cet accord dans son appli.','Léa shares her sleep and feedback. She can withdraw consent in her app.') :
        t('Données partagées avec accord.','Data shared with permission.'),personne===0 ? action('messages',t('Lire son message','Read her message')) : action('progression', t('Voir la progression','See progress'))));
  }
  function entrainement() {
    const catalogue = exercices.map((nom,i) => ligne(nom,action('ex'+i,selection.includes(i)?t('Retirer','Remove'):t('Ajouter','Add')))).join('');
    return grille(carte(t('Exercices','Exercises'),t('Compose la séance.','Build the workout.'),catalogue),
      carte(eleves[0][2], t('Durée prévue','Planned duration')+' · '+duree+' min',actions(...[25,30,45].map(n => action('min'+n,n+' min',duree===n)))+seance()+
        (selection.length ? actions(action('relecture',t('Vérifier pour Léa','Review for Léa'),true)) : '<p>'+t('Ajoute un exercice.','Add an exercise.')+'</p>')));
  }
  const vues = {
    accueil, agenda:() => carte(t('Samedi · Aujourd’hui','Saturday · Today'),t('Choisis un élève pour préparer son rendez-vous.','Pick a client to prepare for their appointment.'),agenda().slice(1).join('')+agenda()[0]),
    eleves:() => actions(action('prospects'))+eleves.map(([nom,,plan,,,,total],i) =>
      carte(nom,plan+' · '+total+t(' séances sur 3',' sessions out of 3'),action('fiche'+i,t('Ouvrir la fiche →','Open profile →')))).join(''),
    fiche:() => fiche(false), progression:() => fiche(true),
    sport:() => actions(action('nouvelle',t('Créer une séance','Create workout'),true))+
      grille(carte(eleves[0][2],t('Modèle · 45 min · 3 exercices','Template · 45 min · 3 exercises'),action('modele',t('Adapter pour Léa','Adapt for Léa'))),
        carte(t('Programme · Renforcement','Program · Strength'), t('Lundi et jeudi, haut du corps. Samedi, bas du corps.','Upper body on Monday and Thursday. Lower body on Saturday.'),action('modele',t('Voir le haut du corps','View upper body')))),
    seance:entrainement,
    relecture:() => carte('Léa · '+duree+' min',t('Seule cette séance change. Le modèle reste intact.','Only this workout changes. The template stays the same.'),seance()+actions(action('seance',t('Modifier','Edit')),action('envoyer',t('Simuler l’envoi','Simulate sending'),true))),
    messages:() => carte('Léa · 08:15',t('Je suis fatiguée. Je peux faire 30 minutes ce soir ?','I’m tired. Could we do 30 minutes tonight?'),
      ligne(t('Programme de la semaine','Weekly program'),action('modele',t('Adapter la séance','Adapt workout')))+
      (reponse ? '<p>'+t('Toi · Comment te sens-tu maintenant ?','You · How are you feeling now?')+'</p>' : actions(action('repondre',t('Simuler une demande de ressenti','Simulate a check-in'))))+
      (envoi ? ligne(t('Reçu dans l’appli · simulation','Received in app · simulation'),envoi.duree+' min · '+envoi.nombre+t(' exercices',' exercises')) : '')),
    nutrition:() => grille(carte(t('Plan · Jour de séance','Plan · Training day'),t('Matin · Porridge aux fruits. Midi · Bol de riz et légumes. Soir · Soupe de lentilles.','Morning · Fruit porridge. Lunch · Rice and vegetables. Dinner · Lentil soup.'),action('recette',t('Voir la recette du bol','View the bowl recipe'))),
      carte(t('Recettes','Recipes'),t('Porridge · 10 min','Porridge · 10 min'),action('porridge',t('Voir les étapes','View steps')))),
    recette:() => carte(t('Bol de riz et légumes','Rice and vegetable bowl'),t('Fais revenir les courgettes. Ajoute le riz cuit et les pois chiches, puis un filet de citron.','Sauté zucchini. Add cooked rice and chickpeas, then squeeze lemon over the bowl.'),action('nutrition')),
    porridge:() => carte(t('Porridge aux fruits','Fruit porridge'),t('Fais cuire les flocons d’avoine dans le lait. Ajoute la poire en dés et la cannelle.','Simmer oats in milk. Top with diced pear and cinnamon.'),action('nutrition')),
    society:() => actions(action('society',t('Ma marque','My brand'),true),action('communaute'))+
      grille(valeur(t('Vues','Views'),48,t('Cette semaine','This week')),valeur(t('Demandes d’essai','Trial requests'),3,t('Cette semaine','This week')))+
      carte(t('Ta page publique','Your public page'),t('Ajoute tes disponibilités pour terminer ta page.','Add your availability to finish your page.'),action('page',t('Voir l’aperçu','Preview'))),
    page:() => une(t('Page fictive','Fictional page'),'Studio Horizon',t('Renforcement individuel · En salle et à distance.','Individual strength coaching · In person and remote.'),action('society',t('← Ma marque','← My brand')))
  };
  const parent = {fiche:'eleves',progression:'eleves',seance:'sport',relecture:'sport',recette:'nutrition',porridge:'nutrition',page:'society'};
  function afficher(id, initial = false) {
    const racine = parent[id] || id;
    const titre = racine === 'eleves' && id !== 'eleves' ? eleves[personne][0] : noms[racine];
    for (const b of menu.querySelectorAll('button')) {
      if (b.dataset.action === racine) b.setAttribute('aria-current','page');
      else b.removeAttribute('aria-current');
    }
    const vue = ferme[id] ? carte(t('Dans l’essai','Available in the trial'),ferme[id],q('#essai').outerHTML.replace('id="essai"','')) : vues[id]();
    contenu.innerHTML = `<small>${t('Samedi · Exemple fictif','Saturday · Fictional example')}</small><h1 tabindex="-1">${titre}</h1>${vue}<footer>${mention}</footer>`;
    basculer(false);
    if (!initial) {
      q('h1').focus({preventScroll:true});
      window.scrollTo(0,0);
    }
  }
  function basculer(actif) {
    menu.classList.toggle('ouvert',actif);
    ouvrir.setAttribute('aria-expanded',String(actif));
  }
  ouvrir.onclick = () => basculer(!menu.classList.contains('ouvert'));
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape' && menu.classList.contains('ouvert')) {
      basculer(false);
      ouvrir.focus();
    }
  });
  document.addEventListener('click', e => {
    const bouton = e.target.closest('[data-action]');
    if (!bouton) return;
    const id = bouton.dataset.action;
    if (/^fiche[0-2]$/.test(id)) {
      personne = Number(id.slice(-1));
      return afficher('fiche');
    }
    if (id === 'nouvelle' || id === 'modele') {
      selection = id === 'nouvelle' ? [] : [0,1,2];
      duree = 45;
      return afficher('seance');
    }
    if (/^ex[0-3]$/.test(id) || id.startsWith('min')) {
      const i = Number(id.slice(2));
      if (id.startsWith('min')) duree = Number(id.slice(3));
      else selection = selection.includes(i) ? selection.filter(v => v !== i) : [...selection,i];
      afficher('seance',true);
      q('[data-action="'+id+'"]').focus();
      return;
    }
    if (id === 'envoyer') {
      envoi = {duree,nombre:selection.length};
      return afficher('messages');
    }
    if (id === 'repondre') { reponse = true; return afficher('messages'); }
    afficher(id);
  });
  afficher('accueil',true);
})();
