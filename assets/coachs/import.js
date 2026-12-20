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
    else if (!first_name || [first_name,last_name].some(v => v && (v.length>60 || /^[=+@-]|[\r\n<>]/.test(v)))) erreur('nom');
    else if (!email && !phone) erreur('vide');
    else if (email && (email.length>200 || !/^[^@\s<>]+@[^@\s<>]+\.[^@\s<>]+$/.test(email))) erreur('mail');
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

function initialiserImport() {
  const en = document.documentElement.lang === 'en';
  const t = (fr,anglais) => en ? anglais : fr;
  const q = id => document.getElementById(id+'-csv');
  const noms = {first_name:t('Prénom','First name'),last_name:t('Nom','Last name'),full:t('Nom complet','Full name'),
    email:t('E-mail','Email'),phone:t('Téléphone','Phone')};
  const erreurs = {
    taille:t('Maximum de 500 lignes de contacts et 2 Mo. Scinde ton fichier.','Up to 500 contact rows and 2 MB. Split the file.'),
    format:t('Vérifie le format CSV, les guillemets et les colonnes (2 à 512).','Check the CSV format, quotes and column count (2 to 512).'),
    nom:t('Prénom ou nom à corriger','Check first or last name'),vide:t('Coordonnées manquantes','Missing contact details'),
    mail:t('E-mail à corriger','Check email'),tel:t('Téléphone à corriger','Check phone number'),
    double:t('Doublon écarté','Duplicate excluded'),colonnes:t('Nombre de colonnes différent','Different number of columns'),
    sansMail:t('Retenu sans e-mail','Included without email')
  };
  let lignes = [], choix = {}, exemple = false, version = 0, contacts = [];
  let fenetre = null, port = null, delai;
  const entetes = q('entetes'), zone = q('zone'), colonnes = q('colonnes'), fichier = q('fichier');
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
    q('lecture').hidden = true;
    for (const id of ['etat','bilan','ecarts','apercu','colonnes']) q(id).replaceChildren();
    q('exceptions').querySelector('ul').replaceChildren();
    q('exceptions').open = false;
  }
  function afficher() {
    invalider();
    contacts = [];
    const liste = q('exceptions').querySelector('ul');
    liste.replaceChildren();
    q('apercu').replaceChildren();
    q('exceptions').hidden = true;
    q('ecarts').textContent = '';
    const nombre = lignes.length - Number(entetes.checked);
    if (!nombre || nombre > 500) {
      q('bilan').textContent = nombre ? erreurs.taille : t('Aucune ligne de données.','No data rows.');
      return;
    }
    const {acceptes,ecarts} = verifierContacts(lignes,choix,entetes.checked);
    contacts = acceptes;
    q('bilan').textContent = t('Contacts reconnus','Contacts recognized')+' · '+contacts.length+'\u00a0/\u00a0'+nombre;
    const sansMail = contacts.filter(c => !c.email).length;
    q('ecarts').textContent = t('Écartés','Excluded')+' · '+(nombre-contacts.length)+' — '+t('Retenus sans e-mail','Included without email')+' · '+sansMail;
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
      li.textContent = t('Ligne ','Row ')+n+' · '+erreurs[code];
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
      select.add(new Option(t('Ignorer','Skip'),'-1'));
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
    q('etat').textContent = (fictif ? t('Exemple fictif. ','Fictional example. ') : '')+
      t('Vérifie les colonnes. Aperçu des quatre premiers contacts retenus.','Check the columns. Preview of the first four matching contacts.');
    q('lecture').hidden = false;
    associer();
  }
  async function lire(f) {
    if (!f) return;
    vider();
    const enCours = version;
    try {
      if (f.size > 2*1024*1024) throw Error('taille');
      if (!/\.csv$/i.test(f.name)) throw Error('format');
      const octets = await f.arrayBuffer();
      if (version !== enCours) return;
      let texte;
      try { texte = new TextDecoder('utf-8',{fatal:true}).decode(octets); }
      catch { texte = new TextDecoder('windows-1252').decode(octets); }
      ouvrir(texte,false);
    } catch (e) {
      if (version === enCours) { vider(); q('etat').textContent = erreurs[e.message] || erreurs.format; }
    }
  }
  q('exemple').onclick = () => {
    vider();
    const rows = Array.from({length:42},(_,i) => {
      const n = String(i+1).padStart(2,'0');
      return 'Exemple '+n+';Démo;contact'+n+'@example.test';
    });
    ouvrir(['Prénom;Nom;E-mail',...rows].join('\n'),true);
  };
  q('effacer').onclick = () => { vider(); fichier.focus(); };
  entetes.onchange = associer;
  fichier.onchange = () => lire(fichier.files[0]);
  zone.ondragover = e => { e.preventDefault(); zone.classList.add('survol'); };
  zone.ondragleave = () => zone.classList.remove('survol');
  zone.ondrop = e => {
    e.preventDefault();
    zone.classList.remove('survol');
    if (e.dataTransfer.files.length === 1) lire(e.dataTransfer.files[0]);
    else { vider(); q('etat').textContent = t('Choisis un seul fichier.','Choose one file.'); }
  };

  // Le dépôt manuel dans la console reste disponible avant le raccordement ou si le navigateur isole les onglets.
  const repriseActive = false;
  q('compte').addEventListener('click', e => {
    if (!repriseActive || exemple || !contacts.length || window.self !== window.top) return;
    const cible = new URL(e.currentTarget.href);
    if (cible.origin !== 'https://coach.ecleptic.health' || cible.pathname !== '/connexion') return;
    e.preventDefault();
    invalider();
    fenetre = window.open(cible.href,'_blank');
    q('suivi').textContent = fenetre ? t('Après inscription, reviens ici pour confirmer.','Return here after signing up to confirm.') :
      t('Autorise l’ouverture de la console ou dépose le fichier dans la console.','Allow the console window or select the file in the console.');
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
    q('suivi').textContent = t('Vérifie la réception dans la console avant de valider l’import.','Check receipt in the console before approving the import.');
  };
  window.addEventListener('pagehide',vider);
  q('local').hidden = false;
}
if (typeof document !== 'undefined') initialiserImport();
if (typeof module !== 'undefined') module.exports = {lireTableau, deviner, verifierContacts, canalDeReprise};
