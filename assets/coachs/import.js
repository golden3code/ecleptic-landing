// Seuls les champs de contact associés sont admissibles au passage vers la console.
const colonnesContact = {
  first_name: 'prenom|first name|given name|firstname|voornaam|vorname|nombre|nome|primeiro nome|client first name',
  last_name: 'nom|last name|surname|lastname|family name|nom de famille|achternaam|nachname|apellido|apellidos|cognome|sobrenome',
  full: 'nom complet|prenom nom|prenom et nom|full name|name|client|client name|naam|volledige naam|vollstandiger name|nombre completo|nome completo|cliente',
  email: 'email|mail|e mail|adresse e mail|adresse mail|courriel|email address|e mail address|emailadres|e mailadres|correio eletronico|correo|correo electronico|e mail adresse|indirizzo email|client email',
  phone: 'tel|telephone|portable|numero de telephone|phone|phone number|mobile|cell|telefoon|telefoonnummer|telefon|handy|movil|telefono|telefone|telemovel|cellulare|celular|client phone'
};
function deviner(ligne) {
  const mots = ligne.map(c => c.normalize('NFD').toLowerCase().replace(/[\u0300-\u036f]/g,'').replace(/[^a-z0-9]+/g,' ').trim());
  const choix = {};
  for (const [nom, alias] of Object.entries(colonnesContact)) {
    const correspondances = mots.map((v,i) => alias.split('|').includes(v) ? i : -1).filter(i => i !== -1);
    choix[nom] = correspondances.length === 1 ? correspondances[0] : -1;
  }
  if (choix.first_name !== -1 || choix.last_name !== -1) choix.full = -1;
  return choix;
}
function lireTableau(source) {
  const texte = source.replace(/^\uFEFF/,'').replace(/\r\n?/g,'\n');
  if (texte.includes('\0')) throw Error('format');
  const premiere = texte.split('\n',1)[0].replace(/"(?:[^"]|"")*"/g,'');
  const compte = s => premiere.split(s).length;
  const separateur = [';',',','\t'].sort((a,b) => compte(b)-compte(a))[0];
  const lignes = [];
  let ligne = [], champ = '', ouvert = false, ferme = false;
  for (let i=0; i<=texte.length; i++) {
    const c = texte[i] ?? '\n';
    if (ouvert) {
      if (c !== '"') champ += c;
      else if (texte[i+1] === '"') { champ += '"'; i++; }
      else { ouvert = false; ferme = true; }
    } else if (c === separateur || c === '\n') {
      ligne.push(champ.trim());
      champ = '';
      ferme = false;
      if (ligne.length > 512) throw Error('format');
      if (c === '\n') {
        if (ligne.some(Boolean)) lignes.push(ligne);
        if (lignes.length > 501) throw Error('taille');
        ligne = [];
      }
    } else if (c === '"' && !champ.trim() && !ferme) ouvert = true;
    else if (c === '"' || (ferme && c.trim())) throw Error('format');
    else champ += c;
  }
  if (ouvert || !lignes.length || lignes.every(l => l.length < 2)) throw Error('format');
  return lignes;
}
function verifierContacts(lignes, choix, entete) {
  const acceptes = [], ecarts = [], adresses = new Set(), numeros = new Set();
  const debut = Number(entete);
  if (lignes.length - debut > 500) throw Error('taille');
  for (let i=debut; i<lignes.length; i++) {
    const cellule = cle => lignes[i][choix[cle]] || '';
    const [prenom, ...reste] = cellule('full').split(/\s+/);
    const first_name = cellule('first_name') || prenom;
    const last_name = cellule('last_name') || reste.join(' ') || null;
    const email = cellule('email').toLowerCase() || null;
    const phone = cellule('phone') || null;
    const chiffres = phone?.replace(/\D/g,'');
    const erreur = code => ecarts.push([i+1,code]);
    if (entete && lignes[i].length !== lignes[0].length) erreur('colonnes');
    else if (!first_name || [first_name,last_name].some(v => v && (v.length>60 || /^[=+@-]|[\r\n<>]/.test(v.normalize('NFKC'))))) erreur('nom');
    else if (!email && !phone) erreur('vide');
    else if (email && (email.length>200 || /^[=+@-]/.test(email.normalize('NFKC')) || !/^[^@\s<>]+@[^@\s<>]+\.[^@\s<>]+$/.test(email))) erreur('mail');
    else if (phone && (!/^\+?[0-9 ().-]{6,30}$/.test(phone) || chiffres.length<6)) erreur('tel');
    else if (adresses.has(email) || numeros.has(chiffres)) erreur('double');
    else {
      if (email) adresses.add(email);
      if (phone) numeros.add(chiffres);
      if (!email) erreur('sansMail');
      acceptes.push({first_name,last_name,email,phone});
    }
  }
  return {acceptes,ecarts};
}

// Une fenêtre ouverte par le coach, une origine fixe et un canal à usage unique.
function canalDeReprise(e, fenetre) {
  if (!fenetre || fenetre.closed || e.source !== fenetre || e.origin !== 'https://coach.ecleptic.health' ||
      e.data?.type !== 'ecleptic:compte-valide:v1' || e.ports?.length !== 1) return null;
  return e.ports[0];
}

// Ce fichier ne contient que les quatre champs reconnus par l’import de la console.
function csvContacts(contacts) {
  const champ = valeur => '"' + (valeur || '').replace(/"/g, '""') + '"';
  return '\uFEFFFirst name;Last name;Email;Phone\r\n' + contacts.map(c =>
    [c.first_name, c.last_name, c.email, c.phone].map(champ).join(';')).join('\r\n') + '\r\n';
}

function enregistrerFichier(nom, contenu) {
  const lien = document.createElement('a');
  const type = nom.endsWith('.csv') ? 'text/csv' : 'text/plain';
  const url = URL.createObjectURL(new Blob([contenu], {type:type+';charset=utf-8'}));
  lien.href = url;
  lien.download = nom;
  lien.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

async function lireFichier(fichier) {
  if (fichier.size > 2*1024*1024) throw Error('taille');
  if (!/\.csv$/i.test(fichier.name)) throw Error('format');
  const octets = await fichier.arrayBuffer();
  try { return new TextDecoder('utf-8',{fatal:true}).decode(octets); }
  catch { return new TextDecoder('windows-1252').decode(octets); }
}

function lierDepot(zone, fichier, lire, refuser) {
  fichier.onchange = () => { if (fichier.files[0]) lire(fichier.files[0]); };
  zone.ondragover = e => { e.preventDefault(); zone.classList.add('survol'); };
  zone.ondragleave = () => zone.classList.remove('survol');
  zone.ondrop = e => {
    e.preventDefault();
    zone.classList.remove('survol');
    if (e.dataTransfer.files.length === 1) lire(e.dataTransfer.files[0]);
    else refuser();
  };
}

// Une fiche de travail reste distincte du fichier des prospects. Les colonnes non
// reconnues ou ambiguës restent de côté tant que le coach ne les a pas associées.
const aliasFiches = {
  programme:'program|program name|programme name|nom du programme|training plan|plan|programma|programa|trainingsplan',
  objectif:'goal|objective|ziel|objetivo|obiettivo|doel',
  semaine:'week|week number|semaine n|semana|woche|settimana',
  jour:'day|day of week|dia|tag|giorno|dag',
  seance:'session|nom de la seance|workout|workout name|session name|training|sesion|allenamento|treino|trainingseinheit',
  sport:'discipline|esporte|deporte|sportart',
  exercice:'exercise|exercise name|nom de l exercice|movimento|movement|ejercicio|ubung|esercizio|oefening|exercicio',
  series:'sets|series|satze|serie',
  repetitions:'reps|repetitions|repeticiones|wiederholungen|ripetizioni|herhalingen|repeticoes',
  charge:'weight|poids|load|weight kg|charge kg|kg|gewicht|carga|carico|peso',
  duree:'duration|duration min|duration seconds|temps|minutes|time|duree min|duracion|dauer|durata|duur|duracao',
  repos:'rest|rest time|rest seconds|rest s|repos s|recuperation|pause|descanso|recupero|rust',
  consignes:'instructions|cues|instrucciones|anweisungen|istruzioni|instructies|instrucoes',
  prenom:colonnesContact.first_name, nom:colonnesContact.last_name,
  affichage:colonnesContact.full+'|display name|nom public|coach name|business name|nom commercial',
  titre:'title|headline|job title|profession|titre',
  bio:'biographie|biography|short bio|biografia|biografie',
  presentation:'about|about me|a propos|a propos de moi|description|introduction',
  methode:'method|approach|coaching method|metodo',
  public:'audience|public|target audience|public cible|target group',
  specialites:'specialties|specialities|expertise|specializations|specialite',
  langues:'languages|language|langue|idiomas|lingue|sprachen|talen',
  ville:'city|town|ciudad|stadt|citta|stad|cidade',
  code:'postcode|postal code|zip|zip code|plz|cep',
  site:'site|website|site internet|website url|webseite',
  instagram:'instagram url', youtube:'youtube url', tiktok:'tiktok url'
};

function associerFiche(entetes, libelles) {
  const normaliser = mot => mot.normalize('NFD').toLowerCase().replace(/[\u0300-\u036f]/g,'').replace(/[^a-z0-9]+/g,' ').trim();
  const titres = entetes.map(normaliser);
  const choix = {};
  const prises = new Set();
  for (const [cle, nom] of Object.entries(libelles)) {
    const mots = [cle, normaliser(nom), ...(aliasFiches[cle] || '').split('|')];
    const index = titres.findIndex(mot => mots.includes(mot));
    if (index >= 0 && !prises.has(index) && !titres.some((mot,i) => i !== index && mots.includes(mot))) {
      choix[cle] = index;
      prises.add(index);
    }
  }
  return choix;
}

function preparerFiche(table, libelles, choix, profil) {
  if (table.length < 2) throw Error('aucune');
  if (profil && table.length !== 2) throw Error('profil');
  const champs = Object.keys(libelles).filter(cle => choix[cle] >= 0);
  const fiches = [], ecarts = [];
  for (let i=1; i<table.length; i++) {
    const ligne = table[i];
    const remplis = champs.filter(cle => ligne[choix[cle]]);
    const titre = profil || remplis.some(cle => ['programme','seance','exercice'].includes(cle));
    if (!titre || !remplis.length || ligne.length !== table[0].length) {
      ecarts.push(i+1);
      continue;
    }
    fiches.push(remplis.map(cle => libelles[cle]+' · '+ligne[choix[cle]]).join('\n'));
  }
  return {texte:fiches.join('\n\n'), nombre:fiches.length, ecarts};
}

function initialiserFiche(bloc, t) {
  const profil = bloc.id === 'profil-csv';
  const element = s => bloc.querySelector(s);
  const fichier = element('input'), etat = element('[role=status]'), lecture = element('.lecture-csv');
  const resultat = element('.resultat'), texte = element('textarea'), details = element('details');
  const champs = [...bloc.querySelectorAll('select[data-champ]')];
  const libelles = Object.fromEntries(champs.map(c => [c.dataset.champ, c.parentElement.firstChild.textContent.trim()]));
  const exemple = profil
    ? {affichage:'Studio '+t.demo, titre:'Coach', ville:'Paris', site:'https://example.test'}
    : {programme:t.demo, semaine:'1', jour:'1', seance:'A', exercice:'Squat', series:'3', repetitions:'8', repos:'90 s'};
  const modele = Object.values(libelles).join(';')+'\n'+Object.keys(libelles).map(cle => exemple[cle] || '').join(';');
  const lien = element('a[download]');
  lien.download = t.exemple+'-'+bloc.id+'.csv';
  lien.href = 'data:text/csv;charset=utf-8,'+encodeURIComponent('\uFEFF'+modele);
  let table = [], version = 0;
  function vider() {
    version++;
    table = [];
    fichier.value = texte.value = etat.textContent = '';
    for (const champ of champs) champ.replaceChildren();
    resultat.hidden = lecture.hidden = true;
    details.open = false;
    element('.erreur-profil')?.setAttribute('hidden','');
  }
  function actualiser() {
    const choix = Object.fromEntries(champs.map(c => [c.dataset.champ, Number(c.value)]));
    const bilan = preparerFiche(table, libelles, choix, profil);
    element('.bilan strong').textContent = bilan.nombre+' / '+(table.length-1);
    element('.ecarts').hidden = !bilan.ecarts.length;
    element('.ecarts span').textContent = bilan.ecarts.join(', ');
    texte.value = bilan.texte;
    resultat.hidden = !bilan.nombre;
    element('.indication').hidden = !!bilan.nombre;
    if (!bilan.nombre) details.open = true;
  }
  async function charger(f) {
    vider();
    const enCours = version;
    try {
      const contenu = f ? await lireFichier(f) : modele;
      if (enCours !== version) return;
      table = lireTableau(contenu);
      const choix = associerFiche(table[0], libelles);
      for (const champ of champs) {
        champ.add(new Option(t.ignorer, '-1'));
        table[0].forEach((nom,i) => champ.add(new Option((i+1)+' · '+nom.slice(0,45), String(i))));
        champ.value = String(choix[champ.dataset.champ] ?? -1);
      }
      actualiser();
      if (!f) etat.textContent = t.fictif;
      lecture.hidden = false;
    } catch (e) {
      if (enCours !== version) return;
      vider();
      if (e.message === 'profil') element('.erreur-profil').hidden = false;
      else if (e.message === 'aucune') etat.textContent = t.aucune;
      else etat.textContent = e.message === 'taille' ? t.limite : t.erreurs.format;
    }
  }
  for (const champ of champs) champ.onchange = () => {
    for (const autre of champs) if (autre !== champ && autre.value === champ.value) autre.value = '-1';
    actualiser();
  };
  element('.essayer').onclick = () => charger(null);
  element('.effacer').onclick = () => { vider(); fichier.focus(); };
  element('.enregistrer').onclick = () => {
    if (texte.value) enregistrerFichier('ecleptic-'+(profil ? 'profil' : 'programmes')+'.txt', texte.value);
  };
  lierDepot(element('.zone-csv'), fichier, charger, () => { vider(); etat.textContent = t.unFichier; });
  window.addEventListener('pagehide', vider);
}

const textesImport = {
  fr: {
    limite: 'Maximum de 500 lignes et 2 Mo.',
    noms: {first_name: 'Prénom', last_name: 'Nom', full: 'Nom complet', email: 'E-mail', phone: 'Téléphone'},
    erreurs: {
      taille: 'Maximum de 500 lignes de contacts et 2 Mo. Scinde ton fichier.',
      format: 'Vérifie le format CSV, les guillemets et les colonnes (2 à 512).',
      nom: 'Prénom ou nom à corriger',
      vide: 'Coordonnées manquantes',
      mail: 'E-mail à corriger',
      tel: 'Téléphone à corriger',
      double: 'Doublon écarté',
      colonnes: 'Nombre de colonnes différent',
      sansMail: 'Retenu sans e-mail'
    },
    aucune: 'Aucune ligne de données.',
    reconnus: 'Contacts reconnus',
    ecartes: 'Écartés',
    sansAdresse: 'Retenus sans e-mail',
    ligne: 'Ligne',
    ignorer: 'Ignorer',
    fictif: 'Exemple fictif.',
    verifier: 'Vérifie les colonnes. Aperçu des quatre premiers contacts retenus.',
    unFichier: 'Choisis un seul fichier.',
    revenir: 'Après inscription, reviens ici pour confirmer.',
    autoriser: 'Autorise l’ouverture de la console ou dépose le fichier dans la console.',
    reception: 'Vérifie la réception dans la console avant de valider l’import.',
    exemple: 'Exemple', demo: 'Démo'
  },
  en: {
    limite: 'Up to 500 rows and 2 MB.',
    noms: {first_name: 'First name', last_name: 'Last name', full: 'Full name', email: 'Email', phone: 'Phone'},
    erreurs: {
      taille: 'Up to 500 contact rows and 2 MB. Split the file.',
      format: 'Check the CSV format, quotes and column count (2 to 512).',
      nom: 'Check first or last name',
      vide: 'Missing contact details',
      mail: 'Check email',
      tel: 'Check phone number',
      double: 'Duplicate excluded',
      colonnes: 'Different number of columns',
      sansMail: 'Included without email'
    },
    aucune: 'No data rows.',
    reconnus: 'Contacts recognized',
    ecartes: 'Excluded',
    sansAdresse: 'Included without email',
    ligne: 'Row',
    ignorer: 'Skip',
    fictif: 'Fictional example.',
    verifier: 'Check the columns. Preview of the first four matching contacts.',
    unFichier: 'Choose one file.',
    revenir: 'Return here after signing up to confirm.',
    autoriser: 'Allow the console window or select the file in the console.',
    reception: 'Check receipt in the console before approving the import.',
    exemple: 'Example', demo: 'Demo'
  },
  es: {
    limite: 'Hasta 500 filas y 2 MB.',
    noms: {first_name: 'Nombre', last_name: 'Apellidos', full: 'Nombre completo', email: 'Correo electrónico', phone: 'Teléfono'},
    erreurs: {
      taille: 'Máximo de 500 filas de contactos y 2 MB. Divide el archivo.',
      format: 'Revisa el formato CSV, las comillas y el número de columnas (de 2 a 512).',
      nom: 'Revisa el nombre o los apellidos',
      vide: 'Faltan datos de contacto',
      mail: 'Revisa el correo electrónico',
      tel: 'Revisa el número de teléfono',
      double: 'Duplicado excluido',
      colonnes: 'Número de columnas distinto',
      sansMail: 'Incluido sin correo electrónico'
    },
    aucune: 'No hay filas de datos.',
    reconnus: 'Contactos reconocidos',
    ecartes: 'Excluidos',
    sansAdresse: 'Incluidos sin correo electrónico',
    ligne: 'Fila',
    ignorer: 'Ignorar',
    fictif: 'Ejemplo ficticio.',
    verifier: 'Revisa las columnas. Vista previa de los cuatro primeros contactos aceptados.',
    unFichier: 'Elige un solo archivo.',
    revenir: 'Vuelve aquí tras registrarte para confirmar.',
    autoriser: 'Permite que se abra el panel o elige el archivo en el panel.',
    reception: 'Verifica la recepción en el panel antes de confirmar la importación.',
    exemple: 'Ejemplo', demo: 'Demo'
  },
  de: {
    limite: 'Maximal 500 Zeilen und 2 MB.',
    noms: {first_name: 'Vorname', last_name: 'Nachname', full: 'Vollständiger Name', email: 'E-Mail', phone: 'Telefon'},
    erreurs: {
      taille: 'Höchstens 500 Kontaktzeilen und 2 MB. Teile die Datei auf.',
      format: 'Prüfe das CSV-Format, die Anführungszeichen und die Spaltenzahl (2 bis 512).',
      nom: 'Vor- oder Nachnamen prüfen',
      vide: 'Kontaktdaten fehlen',
      mail: 'E-Mail-Adresse prüfen',
      tel: 'Telefonnummer prüfen',
      double: 'Duplikat ausgeschlossen',
      colonnes: 'Abweichende Spaltenzahl',
      sansMail: 'Ohne E-Mail-Adresse übernommen'
    },
    aucune: 'Keine Datenzeilen vorhanden.',
    reconnus: 'Erkannte Kontakte',
    ecartes: 'Ausgeschlossen',
    sansAdresse: 'Ohne E-Mail-Adresse übernommen',
    ligne: 'Zeile',
    ignorer: 'Überspringen',
    fictif: 'Fiktives Beispiel.',
    verifier: 'Prüfe die Spalten. Die Vorschau zeigt die ersten vier akzeptierten Kontakte.',
    unFichier: 'Wähle nur eine Datei aus.',
    revenir: 'Kehre nach der Registrierung hierher zurück, um zu bestätigen.',
    autoriser: 'Erlaube das Öffnen des Dashboards oder wähle die Datei dort aus.',
    reception: 'Prüfe vor der Importfreigabe im Dashboard, ob die Kontakte angekommen sind.',
    exemple: 'Beispiel', demo: 'Demo'
  },
  it: {
    limite: 'Massimo 500 righe e 2 MB.',
    noms: {first_name: 'Nome', last_name: 'Cognome', full: 'Nome completo', email: 'Email', phone: 'Telefono'},
    erreurs: {
      taille: 'Massimo 500 righe di contatti e 2 MB. Dividi il file.',
      format: 'Verifica il formato CSV, le virgolette e il numero di colonne (da 2 a 512).',
      nom: 'Verifica il nome o il cognome',
      vide: 'Dati di contatto mancanti',
      mail: 'Verifica l’email',
      tel: 'Verifica il numero di telefono',
      double: 'Duplicato escluso',
      colonnes: 'Numero di colonne diverso',
      sansMail: 'Incluso senza email'
    },
    aucune: 'Nessuna riga di dati.',
    reconnus: 'Contatti riconosciuti',
    ecartes: 'Esclusi',
    sansAdresse: 'Inclusi senza email',
    ligne: 'Riga',
    ignorer: 'Ignora',
    fictif: 'Esempio fittizio.',
    verifier: 'Verifica le colonne. Anteprima dei primi quattro contatti accettati.',
    unFichier: 'Scegli un solo file.',
    revenir: 'Dopo la registrazione, torna qui per confermare.',
    autoriser: 'Consenti l’apertura della console o seleziona il file nella console.',
    reception: 'Controlla nella console che i contatti siano arrivati prima di confermare l’importazione.',
    exemple: 'Esempio', demo: 'Demo'
  },
  nl: {
    limite: 'Maximaal 500 rijen en 2 MB.',
    noms: {first_name: 'Voornaam', last_name: 'Achternaam', full: 'Volledige naam', email: 'E-mailadres', phone: 'Telefoon'},
    erreurs: {
      taille: 'Maximaal 500 contactrijen en 2 MB. Splits het bestand.',
      format: 'Controleer de CSV-indeling, de aanhalingstekens en het aantal kolommen (2 tot 512).',
      nom: 'Controleer de voor- of achternaam',
      vide: 'Contactgegevens ontbreken',
      mail: 'Controleer het e-mailadres',
      tel: 'Controleer het telefoonnummer',
      double: 'Dubbel contact uitgesloten',
      colonnes: 'Afwijkend aantal kolommen',
      sansMail: 'Opgenomen zonder e-mailadres'
    },
    aucune: 'Geen gegevensrijen.',
    reconnus: 'Herkende contacten',
    ecartes: 'Uitgesloten',
    sansAdresse: 'Opgenomen zonder e-mailadres',
    ligne: 'Rij',
    ignorer: 'Overslaan',
    fictif: 'Fictief voorbeeld.',
    verifier: 'Controleer de kolommen. Je ziet de eerste vier geaccepteerde contacten.',
    unFichier: 'Kies één bestand.',
    revenir: 'Kom na je registratie hier terug om te bevestigen.',
    autoriser: 'Sta toe dat het dashboard wordt geopend of kies het bestand in het dashboard.',
    reception: 'Controleer in het dashboard of de contacten zijn ontvangen voordat je de import goedkeurt.',
    exemple: 'Voorbeeld', demo: 'Demo'
  },
  pt: {
    limite: 'Até 500 linhas e 2 MB.',
    noms: {first_name: 'Nome', last_name: 'Sobrenome', full: 'Nome completo', email: 'E-mail', phone: 'Telefone'},
    erreurs: {
      taille: 'Limite de 500 linhas de contatos e 2 MB. Divida o arquivo.',
      format: 'Confira o formato CSV, as aspas e o número de colunas (2 a 512).',
      nom: 'Confira o nome ou o sobrenome',
      vide: 'Faltam dados de contato',
      mail: 'Confira o e-mail',
      tel: 'Confira o telefone',
      double: 'Duplicata excluída',
      colonnes: 'Número de colunas diferente',
      sansMail: 'Incluído sem e-mail'
    },
    aucune: 'Nenhuma linha de dados.',
    reconnus: 'Contatos reconhecidos',
    ecartes: 'Excluídos',
    sansAdresse: 'Incluídos sem e-mail',
    ligne: 'Linha',
    ignorer: 'Ignorar',
    fictif: 'Exemplo fictício.',
    verifier: 'Confira as colunas. Prévia dos quatro primeiros contatos aceitos.',
    unFichier: 'Escolha apenas um arquivo.',
    revenir: 'Depois de se cadastrar, volte aqui para confirmar.',
    autoriser: 'Permita a abertura do painel ou selecione o arquivo no painel.',
    reception: 'Confira se os contatos chegaram ao painel antes de confirmar a importação.',
    exemple: 'Exemplo', demo: 'Demo'
  }
};

function animerMarques() {
  const entete = document.querySelector('.transfert .arrivee');
  if (!entete) return;
  let visible = true;
  function ajuster() {
    entete.classList.toggle('en-mouvement', visible && !document.hidden);
  }
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(([zone]) => {
      visible = zone.isIntersecting;
      ajuster();
    }).observe(entete);
  }
  document.addEventListener('visibilitychange', ajuster);
  ajuster();
}

function initialiserImport() {
  animerMarques();
  const langue = document.documentElement.lang.split('-')[0];
  const t = textesImport[langue] || textesImport.fr;
  const {noms, erreurs} = t;
  const q = id => document.getElementById(id+'-csv');
  let lignes = [], choix = {}, exemple = false, version = 0, contacts = [];
  let fenetre = null, port = null, delai;
  const entetes = q('entetes'), zone = q('zone'), colonnes = q('colonnes'), fichier = q('fichier');
  const onglets = [...q('choix').querySelectorAll('button')];
  for (const bloc of document.querySelectorAll('.fiche-csv')) initialiserFiche(bloc, t);
  for (const onglet of onglets) onglet.onclick = () => {
    invalider();
    for (const bouton of onglets) {
      bouton.setAttribute('aria-pressed', String(bouton === onglet));
      document.getElementById(bouton.getAttribute('aria-controls')).hidden = bouton !== onglet;
    }
  };
  q('choix').hidden = false;
  function invalider() {
    clearTimeout(delai);
    port?.close();
    port = fenetre = null;
    q('accord').checked = false;
    q('transmettre').disabled = true;
    q('reprise').hidden = true;
    q('suivi').textContent = '';
  }
  function vider() {
    version++;
    invalider();
    contacts = [];
    lignes = [];
    choix = {};
    exemple = false;
    fichier.value = '';
    q('sauvegarde').hidden = true;
    q('lecture').hidden = true;
    for (const id of ['etat','bilan','ecarts','apercu','colonnes']) q(id).replaceChildren();
    q('exceptions').querySelector('ul').replaceChildren();
    q('exceptions').open = false;
  }
  function afficher() {
    invalider();
    contacts = [];
    q('sauvegarde').hidden = true;
    const liste = q('exceptions').querySelector('ul');
    liste.replaceChildren();
    q('apercu').replaceChildren();
    q('exceptions').hidden = true;
    q('ecarts').textContent = '';
    const nombre = lignes.length - Number(entetes.checked);
    if (!nombre || nombre > 500) {
      q('bilan').textContent = nombre ? erreurs.taille : t.aucune;
      return;
    }
    const {acceptes,ecarts} = verifierContacts(lignes,choix,entetes.checked);
    contacts = acceptes;
    q('sauvegarde').hidden = exemple || !contacts.length;
    q('bilan').textContent = t.reconnus+' · '+contacts.length+'\u00a0/\u00a0'+nombre;
    const sansMail = contacts.filter(c => !c.email).length;
    q('ecarts').textContent = t.ecartes+' · '+(nombre-contacts.length)+' — '+t.sansAdresse+' · '+sansMail;
    for (const ligne of contacts.slice(0,4)) {
      const bloc = document.createElement('div');
      for (const valeur of [[ligne.first_name,ligne.last_name].join(' '),ligne.email,ligne.phone]) {
        const champ = document.createElement('span');
        champ.textContent = valeur || '';
        bloc.append(champ);
      }
      q('apercu').append(bloc);
    }
    q('exceptions').hidden = !ecarts.length;
    for (const [n,code] of ecarts) {
      const li = document.createElement('li');
      li.textContent = t.ligne+' '+n+' · '+erreurs[code];
      liste.append(li);
    }
  }
  function associer() {
    colonnes.replaceChildren();
    const largeur = Math.max(...lignes.map(l => l.length));
    choix = deviner(entetes.checked ? lignes[0] : []);
    const selects = {};
    for (const [cle,texte] of Object.entries(noms)) {
      const label = document.createElement('label');
      label.textContent = texte;
      const select = document.createElement('select');
      selects[cle] = select;
      select.add(new Option(t.ignorer,'-1'));
      for (let i=0; i<largeur; i++) {
        const cellule = (lignes[0][i] || '').slice(0,45);
        select.add(new Option((i+1)+' · '+cellule, String(i)));
      }
      select.value = String(choix[cle]);
      select.onchange = () => {
        const col = Number(select.value);
        for (const autre of Object.keys(choix)) {
          if (col >= 0 && autre !== cle && (choix[autre] === col ||
            (cle === 'full' && ['first_name','last_name'].includes(autre)) ||
            (autre === 'full' && ['first_name','last_name'].includes(cle)))) {
            choix[autre] = -1;
            selects[autre].value = '-1';
          }
        }
        choix[cle] = col;
        afficher();
      };
      label.append(select);
      colonnes.append(label);
    }
    afficher();
  }
  function ouvrir(texte, fictif) {
    lignes = lireTableau(texte);
    exemple = fictif;
    entetes.checked = Object.values(deviner(lignes[0])).some(i => i>=0);
    q('etat').textContent = (fictif ? t.fictif+' ' : '')+t.verifier;
    q('lecture').hidden = false;
    associer();
  }
  async function lire(f) {
    if (!f) return;
    vider();
    const enCours = version;
    try {
      const texte = await lireFichier(f);
      if (version !== enCours) return;
      ouvrir(texte,false);
    } catch (e) {
      if (version === enCours) { vider(); q('etat').textContent = erreurs[e.message] || erreurs.format; }
    }
  }
  // Le téléchargement et la démo utilisent le même exemple local, sans données du fichier choisi.
  const lignesFictives = Array.from({length:42}, (_,i) => {
    const n = String(i+1).padStart(2,'0');
    return [t.exemple+' '+n, t.demo, 'contact'+n+'@example.test'].join(';');
  });
  const exempleCSV = [[noms.first_name,noms.last_name,noms.email].join(';'), ...lignesFictives].join('\n')+'\n';
  const lienExemple = q('local').querySelector('a[download]');
  if (lienExemple && t !== textesImport.fr) {
    lienExemple.href = 'data:text/csv;charset=utf-8,'+encodeURIComponent('\uFEFF'+exempleCSV);
    lienExemple.download = t.exemple.toLowerCase()+'.csv';
  }
  q('exemple').onclick = () => {
    vider();
    ouvrir(exempleCSV,true);
  };
  q('effacer').onclick = () => { vider(); fichier.focus(); };
  entetes.onchange = associer;
  lierDepot(zone, fichier, lire, () => { vider(); q('etat').textContent = t.unFichier; });
  q('exporter').onclick = () => {
    if (!exemple && contacts.length) enregistrerFichier('ecleptic-contacts.csv', csvContacts(contacts));
  };

  // Le dépôt manuel dans la console reste disponible avant le raccordement ou si le navigateur isole les onglets.
  const repriseActive = false;
  q('compte').addEventListener('click', e => {
    if (!repriseActive || q('contacts').hidden || exemple || !contacts.length || window.self !== window.top) return;
    const cible = new URL(e.currentTarget.href);
    if (cible.origin !== 'https://coach.ecleptic.health' || cible.pathname !== '/connexion') return;
    e.preventDefault();
    invalider();
    fenetre = window.open(cible.href,'_blank');
    q('suivi').textContent = fenetre ? t.revenir : t.autoriser;
  });
  window.addEventListener('message', e => {
    const canal = canalDeReprise(e,fenetre);
    if (!canal || port || !contacts.length || exemple) return;
    port = canal;
    q('reprise').hidden = false;
    delai = setTimeout(invalider, 5*60*1000);
  });
  q('accord').onchange = () => { q('transmettre').disabled = !port || !q('accord').checked; };
  q('transmettre').onclick = () => {
    if (!port || !fenetre || fenetre.closed || !q('accord').checked || exemple || !contacts.length) return;
    port.postMessage({type:'ecleptic:apercu:v1', contacts});
    vider();
    q('suivi').textContent = t.reception;
  };
  window.addEventListener('pagehide',vider);
  q('local').hidden = false;
}
if (typeof document !== 'undefined') initialiserImport();
if (typeof module !== 'undefined') module.exports = {
  lireTableau, deviner, verifierContacts, canalDeReprise, csvContacts, associerFiche, preparerFiche, lireFichier
};
