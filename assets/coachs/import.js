// Seuls les champs de contact associés sont admissibles au passage vers la console.
const colonnesContact = {
  first_name: 'prenom|first name|given name|firstname|voornaam|vorname|nombre|nome|primeiro nome|client first name',
  last_name: 'nom|last name|surname|lastname|family name|nom de famille|achternaam|nachname|apellido|apellidos|cognome|sobrenome',
  full: 'nom complet|prenom nom|prenom et nom|full name|name|client|client name|naam|volledige naam|vollstandiger name|nombre completo|nome completo|cliente',
  email: 'email|mail|e mail|adresse e mail|adresse mail|courriel|email address|e mail address|emailadres|e mailadres|correio eletronico|correo|correo electronico|e mail adresse|indirizzo email|client email',
  phone: 'tel|telephone|portable|numero de telephone|phone|phone number|mobile|cell|telefoon|telefoonnummer|telefon|handy|movil|telefono|telefone|telemovel|cellulare|celular|client phone'
};
function normaliser(mot) {
  return mot.normalize('NFD').toLowerCase().replace(/[\u0300-\u036f]/g,'').replace(/[^a-z0-9]+/g,' ').trim();
}
function deviner(ligne, doutes = new Set()) {
  const mots = ligne.map(normaliser);
  const choix = {};
  for (const [nom, alias] of Object.entries(colonnesContact)) {
    const correspondances = mots.map((v,i) => alias.split('|').includes(v) ? i : -1).filter(i => i !== -1);
    if (correspondances.length > 1) doutes.add(nom);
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
function verifierContacts(lignes, choix, entete, adresses = new Set(), numeros = new Set()) {
  const acceptes = [], ecarts = [];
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
      e.data?.type !== 'ecleptic:clients-confirmes:v2' || e.ports?.length !== 1) return null;
  return e.ports[0];
}

// Un compte valide seul ne déclenche jamais le passage. La console demande les
// contacts après l’accord du coach, dans la fenêtre ouverte pour ce dépôt.
function attendreAccord(fenetre, contacts, transmis, indisponible) {
  const expiration = Date.now() + 300000;
  const delai = setTimeout(expirer, 300000);
  function annuler() {
    clearTimeout(delai);
    window.removeEventListener('message', recevoir);
    window.removeEventListener('pagehide', annuler);
    fenetre = null;
  }
  function expirer() {
    annuler();
    indisponible();
  }
  function recevoir(e) {
    const port = canalDeReprise(e, fenetre);
    if (!port) return;
    if (Date.now() >= expiration || !contacts.length || contacts.length > 500) {
      port.close();
      expirer();
      return;
    }
    annuler();
    try {
      port.postMessage({type:'ecleptic:apercu:v2', contacts});
    } catch {
      indisponible();
      return;
    } finally {
      port.close();
    }
    transmis();
  }
  window.addEventListener('message', recevoir);
  window.addEventListener('pagehide', annuler);
  return annuler;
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
  affichage:colonnesContact.full+'|display name|nom affiche|nom public|coach name|business name|nom commercial',
  titre:'title|headline|job title|profession|titre|titre professionnel',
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

function associerFiche(entetes, libelles, doutes = new Set()) {
  const titres = entetes.map(normaliser);
  const choix = {};
  const prises = new Set();
  for (const [cle, nom] of Object.entries(libelles)) {
    const mots = [cle, normaliser(nom), ...(aliasFiches[cle] || '').split('|')];
    const index = titres.findIndex(mot => mots.includes(mot));
    if (index < 0) continue;
    if (prises.has(index) || titres.some((mot,i) => i !== index && mots.includes(mot))) {
      doutes.add(cle);
    } else {
      choix[cle] = index;
      prises.add(index);
    }
  }
  return choix;
}

// Le nom seul est commun aux clients et au profil. Ni le nom du fichier
// ni le contenu des cellules ne servent à décider à la place du coach.
function reconnaitre(entetes, libelles) {
  const doutes = new Set();
  const contacts = deviner(entetes, doutes);
  const programme = associerFiche(entetes, libelles.programmes, doutes);
  const profil = associerFiche(entetes, libelles.profil, doutes);
  const types = [];
  if (['email','phone'].some(cle => contacts[cle] >= 0 || doutes.has(cle))) types.push('contacts');
  if (['programme','seance','exercice'].some(cle => cle in programme || doutes.has(cle))) types.push('programmes');
  if (Object.keys(libelles.profil).some(cle => !['prenom','nom','affichage','ville','code'].includes(cle) &&
      (cle in profil || doutes.has(cle))) ||
      (profil.affichage >= 0 && contacts.full < 0)) types.push('profil');
  return types.length === 1 ? types[0] : null;
}

function preparerFiche(table, libelles, choix, profil) {
  if (table.length < 2) throw Error('aucune');
  if (profil && table.length !== 2) throw Error('profil');
  const champs = Object.keys(libelles).filter(cle => choix[cle] >= 0);
  const fiches = [], ecarts = [], programmes = new Set();
  let tousNommes = true;
  for (let i=1; i<table.length; i++) {
    const ligne = table[i];
    const remplis = champs.filter(cle => ligne[choix[cle]]);
    const titre = profil || remplis.some(cle => ['programme','seance','exercice'].includes(cle));
    if (!titre || !remplis.length || ligne.length !== table[0].length) {
      ecarts.push(i+1);
      continue;
    }
    if (ligne[choix.programme]) programmes.add(ligne[choix.programme]);
    else tousNommes = false;
    fiches.push(remplis.map(cle => libelles[cle]+' · '+ligne[choix[cle]]).join('\n'));
  }
  return {texte:fiches.join('\n\n'), nombre:fiches.length, ecarts,
    programmes: tousNommes ? programmes.size : null};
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
    exporter: 'Enregistrer les contacts (.csv)',
    entetes: 'La première ligne contient les noms des colonnes',
    colonnes: 'Vérifier les colonnes',
    profilUnique: 'Garde uniquement les en-têtes et la ligne de ton profil.',
    reconnu: 'Reconnu dans ton fichier',
    reconnus: 'Reconnu dans tes # fichiers',
    court: 'Reconnu · ',
    fichier: 'fichier',
    fichiers: 'fichiers',
    type: 'Que contient ce fichier ?',
    contact: 'contact',
    contacts: 'contacts',
    programme: 'programme',
    programmes: 'programmes',
    profil: 'Ton profil',
    fiche: 'fiche à reprendre',
    enregistrer: 'Enregistrer la fiche',
    verifier: 'ligne à vérifier',
    verifierPlus: 'lignes à vérifier',
    avecContacts: 'Créer ma console avec mes contacts ↗',
    ligne: 'Ligne',
    ignorer: 'Ignorer',
    autoriser: 'Autorise l’ouverture de la console ou dépose le fichier dans la console.',
    reception: 'Vérifie la réception dans la console avant de valider l’import.'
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
    exporter: 'Save contacts (.csv)',
    entetes: 'The first row contains column headings',
    colonnes: 'Check columns',
    profilUnique: 'Keep only the header row and your own profile row.',
    reconnu: 'Recognized in your file',
    reconnus: 'Recognized in your # files',
    court: 'Recognized · ',
    fichier: 'file',
    fichiers: 'files',
    type: 'What’s in this file?',
    contact: 'contact',
    contacts: 'contacts',
    programme: 'program',
    programmes: 'programs',
    profil: 'Your profile',
    fiche: 'copy from notes',
    enregistrer: 'Save notes',
    verifier: 'row to review',
    verifierPlus: 'rows to review',
    avecContacts: 'Create my account with my contacts ↗',
    ligne: 'Row',
    ignorer: 'Skip',
    autoriser: 'Allow the console window or select the file in the console.',
    reception: 'Check receipt in the console before approving the import.'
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
    exporter: 'Guardar contactos (.csv)',
    entetes: 'La primera fila contiene los nombres de las columnas',
    colonnes: 'Revisar las columnas',
    profilUnique: 'Conserva solo los encabezados y la fila de tu perfil.',
    reconnu: 'Reconocido en tu archivo',
    reconnus: 'Reconocido en tus # archivos',
    court: 'Reconocido · ',
    fichier: 'archivo',
    fichiers: 'archivos',
    type: '¿Qué contiene este archivo?',
    contact: 'contacto',
    contacts: 'contactos',
    programme: 'programa',
    programmes: 'programas',
    profil: 'Tu perfil',
    fiche: 'ficha para copiar',
    enregistrer: 'Guardar ficha',
    verifier: 'fila por revisar',
    verifierPlus: 'filas por revisar',
    avecContacts: 'Crear mi cuenta con mis contactos ↗',
    ligne: 'Fila',
    ignorer: 'Ignorar',
    autoriser: 'Permite que se abra el panel o elige el archivo en el panel.',
    reception: 'Verifica la recepción en el panel antes de confirmar la importación.'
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
    exporter: 'Kontakte speichern (.csv)',
    entetes: 'Die erste Zeile enthält die Spaltennamen',
    colonnes: 'Spalten prüfen',
    profilUnique: 'Behalte nur die Kopfzeile und die Zeile mit deinem Profil.',
    reconnu: 'In deiner Datei erkannt',
    reconnus: 'In deinen # Dateien erkannt',
    court: 'Erkannt · ',
    fichier: 'Datei',
    fichiers: 'Dateien',
    type: 'Was enthält diese Datei?',
    contact: 'Kontakt',
    contacts: 'Kontakte',
    programme: 'Programm',
    programmes: 'Programme',
    profil: 'Dein Profil',
    fiche: 'manuell zu übertragen',
    enregistrer: 'Notizen speichern',
    verifier: 'Zeile prüfen',
    verifierPlus: 'Zeilen prüfen',
    avecContacts: 'Konto mit meinen Kontakten erstellen ↗',
    ligne: 'Zeile',
    ignorer: 'Überspringen',
    autoriser: 'Erlaube das Öffnen des Dashboards oder wähle die Datei dort aus.',
    reception: 'Prüfe vor der Importfreigabe im Dashboard, ob die Kontakte angekommen sind.'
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
    exporter: 'Salva contatti (.csv)',
    entetes: 'La prima riga contiene i nomi delle colonne',
    colonnes: 'Controlla le colonne',
    profilUnique: 'Conserva solo le intestazioni e la riga del tuo profilo.',
    reconnu: 'Rilevato nel tuo file',
    reconnus: 'Rilevato nei tuoi # file',
    court: 'Rilevato · ',
    fichier: 'file',
    fichiers: 'file',
    type: 'Cosa contiene il file?',
    contact: 'contatto',
    contacts: 'contatti',
    programme: 'programma',
    programmes: 'programmi',
    profil: 'Il tuo profilo',
    fiche: 'scheda da ricopiare',
    enregistrer: 'Salva la scheda',
    verifier: 'riga da verificare',
    verifierPlus: 'righe da verificare',
    avecContacts: 'Crea il mio account con i miei contatti ↗',
    ligne: 'Riga',
    ignorer: 'Ignora',
    autoriser: 'Consenti l’apertura della console o seleziona il file nella console.',
    reception: 'Controlla nella console che i contatti siano arrivati prima di confermare l’importazione.'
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
    exporter: 'Contacten opslaan (.csv)',
    entetes: 'De eerste rij bevat de kolomnamen',
    colonnes: 'Kolommen controleren',
    profilUnique: 'Bewaar alleen de kopregel en je eigen profielrij.',
    reconnu: 'Herkend in je bestand',
    reconnus: 'Herkend in je # bestanden',
    court: 'Herkend · ',
    fichier: 'bestand',
    fichiers: 'bestanden',
    type: 'Wat staat er in dit bestand?',
    contact: 'contact',
    contacts: 'contacten',
    programme: 'programma',
    programmes: 'programma’s',
    profil: 'Je profiel',
    fiche: 'handmatig overnemen',
    enregistrer: 'Notities opslaan',
    verifier: 'rij te controleren',
    verifierPlus: 'rijen te controleren',
    avecContacts: 'Account maken met mijn contacten ↗',
    ligne: 'Rij',
    ignorer: 'Overslaan',
    autoriser: 'Sta toe dat het dashboard wordt geopend of kies het bestand in het dashboard.',
    reception: 'Controleer in het dashboard of de contacten zijn ontvangen voordat je de import goedkeurt.'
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
    exporter: 'Salvar contatos (.csv)',
    entetes: 'A primeira linha contém os nomes das colunas',
    colonnes: 'Conferir colunas',
    profilUnique: 'Mantenha apenas os cabeçalhos e a linha do seu perfil.',
    reconnu: 'Reconhecido no seu arquivo',
    reconnus: 'Reconhecido nos seus # arquivos',
    court: 'Reconhecido · ',
    fichier: 'arquivo',
    fichiers: 'arquivos',
    type: 'O que há neste arquivo?',
    contact: 'contato',
    contacts: 'contatos',
    programme: 'programa',
    programmes: 'programas',
    profil: 'Seu perfil',
    fiche: 'ficha para copiar',
    enregistrer: 'Salvar ficha',
    verifier: 'linha para revisar',
    verifierPlus: 'linhas para revisar',
    avecContacts: 'Criar minha conta com meus contatos ↗',
    ligne: 'Linha',
    ignorer: 'Ignorar',
    autoriser: 'Permita a abertura do painel ou selecione o arquivo no painel.',
    reception: 'Confira se os contatos chegaram ao painel antes de confirmar a importação.'
  }
};

function associer(f, libelles) {
  f.doutes = new Set();
  f.choix = f.type === 'contacts'
    ? deviner(f.entete ? f.table[0] : [], f.doutes)
    : associerFiche(f.table[0], libelles[f.type], f.doutes);
}

async function analyserFichier(fichier, libelles) {
  const nom = fichier.name;
  try {
    const table = lireTableau(await lireFichier(fichier));
    const type = reconnaitre(table[0], libelles);
    const f = {nom, table, type, indecis: !type, entete: true};
    if (type) associer(f, libelles);
    return f;
  } catch (e) {
    return {nom, erreur: e.message === 'taille' ? 'taille' : 'format'};
  }
}

// Refaire le dédoublonnage dans l’ordre du dépôt après chaque correction.
// Une erreur dans une fiche ne doit pas bloquer les autres fichiers.
function calculerBilans(fichiers, libelles) {
  const adresses = new Set(), numeros = new Set();
  return fichiers.map(f => {
    if (!f.type) return {erreur: f.erreur};
    if (f.table.length === Number(f.entete)) return {erreur:'aucune'};
    if (f.type === 'profil' && f.table.length !== 2) return {erreur:'profil'};
    if (f.type !== 'contacts') {
      return preparerFiche(f.table, libelles[f.type], f.choix, f.type === 'profil');
    }
    if (f.table.length - Number(f.entete) > 500) return {erreur:'taille'};
    return verifierContacts(f.table, f.choix, f.entete, adresses, numeros);
  });
}

function element(balise, classe, texte) {
  const noeud = document.createElement(balise);
  if (classe) noeud.className = classe;
  if (texte !== undefined) noeud.textContent = texte;
  return noeud;
}

function corrections(f, libelles, t, actualiser) {
  const bloc = element('div','correction');
  const colonnes = element('div','colonnes-csv');
  function remplir() {
    colonnes.replaceChildren();
    const largeur = Math.max(...f.table.map(l => l.length));
    const champs = {};
    for (const [cle, texte] of Object.entries(libelles[f.type])) {
      const label = element('label','',texte);
      const select = element('select');
      champs[cle] = select;
      select.add(new Option(t.ignorer, '-1'));
      for (let i=0; i<largeur; i++) {
        const titre = (f.table[0][i] || '').slice(0,45);
        select.add(new Option((i+1)+' · '+titre, String(i)));
      }
      select.value = String(f.choix[cle] ?? -1);
      select.onchange = () => {
        const col = Number(select.value);
        for (const autre of Object.keys(champs)) {
          if (col >= 0 && autre !== cle && (f.choix[autre] === col ||
            (cle === 'full' && ['first_name','last_name'].includes(autre)) ||
            (autre === 'full' && ['first_name','last_name'].includes(cle)))) {
            f.choix[autre] = -1;
            champs[autre].value = '-1';
          }
        }
        f.choix[cle] = col;
        f.doutes.delete(cle);
        actualiser();
      };
      label.append(select);
      colonnes.append(label);
    }
  }
  if (f.type === 'contacts') {
    const label = element('label');
    const caseEntete = element('input');
    caseEntete.type = 'checkbox';
    caseEntete.checked = f.entete;
    caseEntete.onchange = () => {
      f.entete = caseEntete.checked;
      associer(f, libelles);
      remplir();
      actualiser();
    };
    label.append(caseEntete, ' '+t.entetes);
    bloc.append(label);
  }
  remplir();
  bloc.append(colonnes, element('ul'));
  return bloc;
}

function animerDepot(zone) {
  const lueur = zone.querySelector('.lueur-csv i');
  const reduire = matchMedia('(prefers-reduced-motion: reduce)');
  let image = 0, x, y;
  function placer() {
    image = 0;
    const cadre = zone.getBoundingClientRect();
    lueur.style.transform = 'translate(-50%,-50%) translate('+(x-cadre.left)+'px,'+(y-cadre.top)+'px)';
  }
  function suivre(e) {
    if (e.pointerType === 'touch') return;
    zone.classList.add('pointee');
    if (reduire.matches) return;
    x = e.clientX;
    y = e.clientY;
    if (!image) image = requestAnimationFrame(placer);
  }
  function effacer() {
    cancelAnimationFrame(image);
    image = 0;
    zone.classList.remove('pointee');
  }
  zone.addEventListener('pointerenter', suivre);
  zone.addEventListener('pointermove', suivre);
  zone.addEventListener('pointerleave', effacer);
  zone.addEventListener('pointercancel', effacer);
  zone.addEventListener('dragover', e => { e.preventDefault(); suivre(e); });
  zone.addEventListener('dragleave', e => { if (!zone.contains(e.relatedTarget)) effacer(); });
  zone.addEventListener('drop', effacer);
  window.addEventListener('blur', effacer);
  window.addEventListener('scroll', effacer, {passive:true});
  return effacer;
}

function animerMarques(liste) {
  const reduire = matchMedia('(prefers-reduced-motion: reduce)');
  const logos = Array.from(liste.children);
  const affichees = [];
  let parite = Math.floor(Math.random()*2), reserve = [];
  function afficherSuivante() {
    // Tirer sans remise dans les colonnes paires puis impaires, ou l’inverse.
    // Au changement de série, éviter les voisines des trois logos encore visibles.
    if (!reserve.length) {
      reserve = logos.map((_, i) => i).filter(i => i % 2 === parite);
      parite = 1 - parite;
    }
    const libres = reserve.filter(i => affichees.every(j => Math.abs(i-j) > 1));
    const choix = libres.length ? libres : reserve;
    const prochaine = choix[Math.floor(Math.random()*choix.length)];
    reserve.splice(reserve.indexOf(prochaine), 1);
    affichees.push(prochaine);
    logos[prochaine].classList.add('affichee');
    return logos[prochaine];
  }
  for (let i = 0; i < 4; i++) afficherSuivante();
  if (!liste.animate) return;
  let visible = true, minuterie, fondu;
  function programmer() {
    clearTimeout(minuterie);
    fondu?.cancel();
    if (visible && !document.hidden && !reduire.matches) {
      minuterie = setTimeout(remplacer, fondu ? 130 : 620);
    }
  }
  function remplacer() {
    const actuelle = logos[affichees[0]];
    fondu = actuelle.animate({opacity:[1,0]}, {duration:240, easing:'ease-in', fill:'forwards'});
    fondu.onfinish = () => {
      actuelle.classList.remove('affichee');
      affichees.shift();
      fondu.cancel();
      const suivante = afficherSuivante();
      fondu = suivante.animate({opacity:[0,1]}, {duration:320, easing:'ease-out'});
      fondu.onfinish = programmer;
    };
  }
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(([entree]) => {
      visible = entree.isIntersecting;
      programmer();
    }).observe(liste);
  }
  document.addEventListener('visibilitychange', programmer);
  reduire.addEventListener('change', programmer);
  programmer();
}

function initialiserImport() {
  const t = textesImport[document.documentElement.lang.split('-')[0]] || textesImport.fr;
  const q = id => document.getElementById(id+'-csv');
  const libelles = {contacts:t.noms};
  for (const type of ['programmes','profil']) {
    const champs = q(type).content.querySelectorAll('[data-champ]');
    libelles[type] = Object.fromEntries([...champs].map(c => [c.dataset.champ, c.textContent]));
  }
  const accueil = q('accueil'), zone = q('zone'), fichier = q('fichier'), lecture = q('lecture');
  const effacerSurvol = animerDepot(zone);
  animerMarques(accueil.querySelector('.marques-csv div'));
  const compte = q('compte'), inscription = compte.textContent, suivi = q('suivi');
  const liste = q('fichiers'), titre = q('titre');
  const erreurs = {...t.erreurs, taille:t.limite, profil:t.profilUnique, aucune:t.aucune};
  let version = 0, fichiers = [], contacts = [], annuler = null, manuel = false;

  // Reste éteint jusqu’au raccordement de la console. Le lien du générateur
  // reste « Me prévenir » dans les langues où l’inscription n’est pas ouverte.
  const repriseActive = false;
  function passagePossible() {
    return repriseActive && !manuel && window.self === window.top && location.origin === 'https://ecleptic.health' &&
      compte.href === 'https://coach.ecleptic.health/connexion?inscription=1' &&
      contacts.length > 0 && contacts.length <= 500;
  }
  function invalider() {
    annuler?.();
    annuler = null;
    suivi.textContent = '';
  }
  function vider() {
    version++;
    invalider();
    fichiers = [];
    contacts = [];
    manuel = false;
    fichier.value = '';
    liste.replaceChildren();
    titre.replaceChildren();
    compte.textContent = inscription;
    lecture.hidden = true;
    accueil.hidden = false;
  }

  function creerLigne(f, index) {
    const ligne = element('li','fichier-csv');
    const nature = element('div','nature'), etat = element('div','etat'), sortie = element('div','sortie');
    const nom = element('small','',f.nom);
    const enregistrer = element('button');
    enregistrer.type = 'button';
    sortie.append(nom, enregistrer);
    ligne.append(nature, etat, sortie);
    liste.append(ligne);
    if (f.indecis || f.erreur) {
      ligne.classList.add('indecis');
      nature.textContent = f.nom;
      nom.hidden = true;
    }
    if (f.indecis) {
      const select = element('select');
      select.setAttribute('aria-label', t.type+' '+f.nom);
      select.add(new Option(t.type,''));
      for (const type of Object.keys(libelles)) select.add(new Option(t[type],type));
      select.onchange = () => {
        f.type = select.value;
        f.entete = f.type !== 'contacts' || f.table.length > 1;
        if (f.type) associer(f, libelles);
        f.vue.bloc?.remove();
        f.vue.bloc = null;
        verifier.removeAttribute('aria-controls');
        actualiser();
      };
      nature.append(select);
    }
    const verifier = element('button','verifier');
    verifier.type = 'button';
    verifier.setAttribute('aria-expanded','false');
    verifier.onclick = () => {
      const vue = f.vue;
      if (!vue.bloc) {
        vue.bloc = corrections(f, libelles, t, actualiser);
        vue.bloc.id = 'corrections-csv-'+index;
        verifier.setAttribute('aria-controls',vue.bloc.id);
        ligne.append(vue.bloc);
      } else {
        vue.bloc.hidden = !vue.bloc.hidden;
      }
      afficherLigne(f, vue.bilan, passagePossible());
      if (verifier.isConnected) verifier.focus({preventScroll:true});
      else titre.focus({preventScroll:true});
    };
    f.vue = {ligne, nature, etat, sortie, enregistrer, verifier};
  }

  function afficherLigne(f, bilan, passage) {
    f.vue.bilan = bilan;
    const {nature, etat, enregistrer, verifier, bloc, ligne} = f.vue;
    const ouvert = bloc && !bloc.hidden;
    enregistrer.hidden = true;
    enregistrer.onclick = null;
    etat.replaceChildren();
    if (!f.type || bilan.erreur) {
      if (!f.indecis && f.type) nature.textContent = t[f.type];
      if (bilan.erreur) etat.textContent = erreurs[bilan.erreur];
      if (bloc) {
        bloc.querySelector('ul').replaceChildren();
        verifier.textContent = t.colonnes;
        verifier.setAttribute('aria-label', t.colonnes+' · '+f.nom);
        verifier.setAttribute('aria-expanded', String(ouvert));
        etat.append(' · ',verifier);
      }
      return;
    }
    const estContact = f.type === 'contacts';
    const nombre = estContact ? bilan.acceptes.length : bilan.programmes;
    const type = nombre === 1 ? (estContact ? 'contact' : 'programme') : f.type;
    const libelle = t[type];
    if (!f.indecis) {
      nature.replaceChildren();
      if (nombre != null) nature.append(element('strong','',nombre),' ');
      nature.append(libelle);
    } else if (nombre != null) {
      etat.append(nombre+' '+libelle);
    }
    if (estContact && nombre && !passage) {
      enregistrer.textContent = t.exporter;
      enregistrer.hidden = false;
      enregistrer.onclick = () => enregistrerFichier('ecleptic-contacts.csv', csvContacts(bilan.acceptes));
    }
    if (!estContact && bilan.texte) {
      if (etat.childNodes.length) etat.append(' · ');
      etat.append(t.fiche);
      enregistrer.textContent = t.enregistrer;
      enregistrer.hidden = false;
      enregistrer.onclick = () => enregistrerFichier('ecleptic-'+f.type+'.txt', bilan.texte);
    }
    if (!enregistrer.hidden) enregistrer.setAttribute('aria-label', enregistrer.textContent+' · '+f.nom);
    const aVerifier = f.doutes.size ? f.table.length - Number(f.entete) : bilan.ecarts.length;
    if (aVerifier || ouvert) {
      if (etat.childNodes.length) etat.append(' · ');
      verifier.textContent = aVerifier ? aVerifier+'\u00a0'+(aVerifier===1 ? t.verifier : t.verifierPlus) : t.colonnes;
      verifier.setAttribute('aria-label', verifier.textContent+' · '+f.nom);
      verifier.setAttribute('aria-expanded', String(!!ouvert));
      etat.append(verifier);
    }
    if (ouvert) {
      const listeErreurs = bloc.querySelector('ul');
      listeErreurs.replaceChildren();
      for (const ecart of bilan.ecarts) {
        const [n, code] = estContact ? ecart : [ecart];
        listeErreurs.append(element('li','',t.ligne+' '+n+(code ? ' · '+erreurs[code] : '')));
      }
    }
  }

  function actualiser() {
    invalider();
    const bilans = calculerBilans(fichiers, libelles);
    contacts = bilans.flatMap(bilan => bilan.acceptes || []);
    const passage = passagePossible();
    compte.textContent = passage ? t.avecContacts : inscription;
    q('manuel').hidden = passage || !contacts.length;
    const n = fichiers.length;
    const total = n+' '+(n === 1 ? t.fichier : t.fichiers);
    const reconnus = fichiers.every((f,i) => f.type && !bilans[i].erreur);
    titre.replaceChildren(
      element('span','ordinateur',reconnus ? (n === 1 ? t.reconnu : t.reconnus.replace('#',n)) : total),
      element('span','telephone',(reconnus ? t.court : '')+total)
    );
    const occurrences = new Map();
    for (const f of fichiers) occurrences.set(f.type, (occurrences.get(f.type) || 0) + 1);
    fichiers.forEach((f,i) => {
      f.vue.ligne.classList.toggle('multiple', occurrences.get(f.type) > 1 || !!bilans[i].erreur);
      afficherLigne(f,bilans[i],passage);
    });
  }

  async function charger(selection) {
    if (!selection.length) return;
    const lot = Array.from(selection);
    vider();
    const enCours = version;
    const analyses = [];
    for (const source of lot) {
      analyses.push(await analyserFichier(source, libelles));
      if (enCours !== version) return;
    }
    fichiers = analyses;
    fichiers.forEach(creerLigne);
    actualiser();
    effacerSurvol();
    accueil.hidden = true;
    lecture.hidden = false;
    titre.focus({preventScroll:true});
  }
  fichier.onchange = () => charger(fichier.files);
  zone.ondrop = e => {
    e.preventDefault();
    charger(e.dataTransfer.files);
  };
  q('changer').onclick = () => { vider(); fichier.focus(); };
  compte.addEventListener('click', e => {
    if (!passagePossible()) return;
    e.preventDefault();
    invalider();
    const fenetre = window.open(compte.href,'_blank');
    const secours = () => {
      manuel = true;
      actualiser();
      suivi.textContent = t.autoriser;
    };
    if (!fenetre || fenetre.closed) return secours();
    annuler = attendreAccord(fenetre, contacts, () => {
      vider();
      suivi.textContent = t.reception;
    }, secours);
  });
  window.addEventListener('pagehide', vider);
  accueil.hidden = false;
}

if (typeof document !== 'undefined') initialiserImport();
if (typeof module !== 'undefined') module.exports = {
  lireTableau, deviner, verifierContacts, canalDeReprise, csvContacts, associerFiche, preparerFiche, lireFichier,
  reconnaitre, attendreAccord, analyserFichier, calculerBilans
};
