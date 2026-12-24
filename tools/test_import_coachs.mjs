// Essais locaux, sans connexion, sans invitation et uniquement sur des contacts fictifs.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { attendreApercu } from './reprise-console.mjs';
import csv from '../assets/coachs/import.js';
const {lireTableau, deviner, verifierContacts, canalDeReprise} = csv;
const lecture=csv=>{let tab=lireTableau(csv);return verifierContacts(tab,deviner(tab[0]),true)};
let r=lecture(readFileSync(new URL("../assets/coachs/exemple-contacts.csv",import.meta.url),"utf8"));
assert.equal(r.acceptes.length,42);
assert.equal(r.ecarts.length,0);
for (const [nom,mail,tel] of [['Prénom','Courriel','Tél'],['First name','Email','Phone'],['Nombre','Correo electrónico','Móvil'],['Vorname','E-Mail','Telefon'],['Nome','Indirizzo email','Cellulare'],['Voornaam','E-mailadres','Telefoon'],['First name','Email address','Cell'],['Primeiro nome','E-mail','Telefone']]) {
 for (const sep of [';',',','\t']){
 const header=[nom,mail,tel,'superflu'].join(sep);
 const cells=['Zoé','demo@example.test','','"test,\n""exemple"""'].join(sep);
 const a=lecture('\uFEFF'+header+'\r\n'+cells+'\n'+cells);
 assert.equal(a.acceptes.length,1,nom);
 assert.deepEqual(a.ecarts,[[3,'double']]);
 assert.equal(Object.keys(a.acceptes[0]).length,4);
 assert.equal(deviner(header.split(sep)).phone,2,tel);
 }
}
r=lecture('Nom complet,Email,Téléphone\n"Démo Test",,+12025550123\nB,,+1 202 555 0123\nC,non,\n,exemple@example.test,\nD,,\nE,autre@example.test,abc\nF,ok@example.test');
assert.deepEqual(r.ecarts.map(e=>e[1]),['sansMail','double','mail','nom','vide','tel','colonnes']);
assert.equal(r.acceptes[0].last_name,'Test');
assert.throws(()=>lireTableau('Nom;Email\n"pas fermé;email'),/format/);
assert.throws(()=>lecture('Prénom;E-mail\n'+'Essai;fictif@example.test\n'.repeat(501)),/taille/);
assert.equal(lecture('Prénom;E-mail\n'+'Essai;fictif@example.test\n'.repeat(500)).ecarts.length,499);
assert.equal(lecture('Prénom;E-mail\n<marque>;essai@example.test').acceptes.length,0);
console.log("Lecture, séparateurs, dédoublonnage, erreurs, seuil et exemple OK")

// Relire le CSV préparé après correction des colonnes. Les autres champs restent sur place.
const entree = 'E-mail;Prénom;Supplément;Téléphone\n' +
  'essai@example.test;"Démo ""A""; B";à ignorer;\n' +
  'essai@example.test;Doublon;à ignorer;\n' +
  ';Exemple;;+1 202 555 0144\n=erreur@example.test;Test;;';
const retenus = lecture(entree);
assert.deepEqual(retenus.ecarts, [[3,'double'],[4,'sansMail'],[5,'mail']]);
const corrige = csv.csvContacts(retenus.acceptes);
assert(!corrige.includes('ignorer') && !corrige.includes('Doublon'));
assert.deepEqual(lecture(corrige).acceptes, retenus.acceptes);
await assert.rejects(csv.lireFichier(new File(['test'], 'essai.pdf')), /format/);
await assert.rejects(csv.lireFichier({size:2*1024*1024+1}), /taille/);
assert.equal(await csv.lireFichier(new File([Uint8Array.of(0xe9)], 'exemple.CSV')), 'é');

const programme = {programme:'Programme', semaine:'Semaine', seance:'Séance', exercice:'Exercice', series:'Séries', repetitions:'Répétitions'};
const profil = {affichage:'Nom affiché', bio:'Bio', ville:'Ville', site:'Site web'};
function fiche(source, libelles, corrections={}) {
  const table = lireTableau(source);
  const choix = {...csv.associerFiche(table[0], libelles), ...corrections};
  return csv.preparerFiche(table, libelles, choix, libelles === profil);
}
const plan = 'Program,Week,Workout,Exercise,Sets,Reps,Extra\n' +
  'Démo,1,A,Squat,3,8,exclu\nDémo,1,A,Presse,2,12,\n,2,,,5,6,\nDémo,2';
const bilan = fiche(plan, programme);
assert.equal(bilan.nombre, 2);
assert.deepEqual(bilan.ecarts, [4,5]);
assert.match(bilan.texte, /Exercice · Squat\nSéries · 3\nRépétitions · 8/);
assert.match(bilan.texte, /Exercice · Presse/);
assert(!bilan.texte.includes('exclu'));
const ambigu = 'Exercice;Exercise;Séries\nSquat;Presse;3';
assert.equal(fiche(ambigu, programme).nombre, 0);
assert.equal(fiche(ambigu, programme, {exercice:1}).texte, 'Exercice · Presse\nSéries · 3');
const coach = 'Display name;Biographie;City;Extra\nStudio;"Ligne 1\nLigne 2";Paris;à ignorer';
assert.equal(fiche(coach, profil).texte, 'Nom affiché · Studio\nBio · Ligne 1\nLigne 2\nVille · Paris');
assert.throws(() => fiche(coach+'\nStudio B;Test;Lyon;', profil), /profil/);
assert.throws(() => fiche('Profile,City', profil), /aucune/);
assert.equal(fiche('Extra;Autre\nTest;Démo', profil).nombre, 0);
assert.equal(fiche('Séance;Exercice\n'+'A;Squat\n'.repeat(500), programme).nombre, 500);
assert.throws(() => fiche('Séance;Exercice\n'+'A;Squat\n'.repeat(501), programme), /taille/);
console.log('CSV des contacts, encodages, programmes, corrections, profil unique et colonnes exclues OK');

// Un seul dépôt, sans se fier aux noms des fichiers.
const libelles = {programmes:programme, profil:{...profil, prenom:'Prénom', nom:'Nom', titre:'Titre professionnel'}};
const analyser = (contenu, nom='test.csv') => csv.analyserFichier(new File([contenu],nom),libelles);
const lot = await Promise.all([
  analyser(entree,'programme.csv'), analyser(plan,'clients.csv'), analyser(coach,'programme.csv'),
  analyser('Prénom;E-mail\nTest;ESSAI@example.test\nAutre;autre@example.test'),
  analyser('nom;prenom\nDémo;Exemple'), analyser('fichier invalide'), analyser(coach+'\nStudio;Test;Lyon;'),
  analyser('Programme;Bio;Email\nA;B;essai@example.test'), analyser('Nom;Email'),
  analyser('Exercice;Séance\nSquat;A\nPresse;A'), analyser(ambigu), analyser('Titre;Ville\nCoach;Test'),
]);
assert.deepEqual(lot.map(f => f.type), ['contacts','programmes','profil','contacts',null,undefined,
  'profil',null,'contacts','programmes','programmes','profil']);
const bilans = csv.calculerBilans(lot,libelles);
assert.deepEqual(bilans[0],retenus);
assert.equal(bilans[1].programmes,1);
assert.equal(bilans[1].nombre,2);
assert.equal(bilans[2].nombre,1);
assert.equal(bilans[3].acceptes.length,1);
assert.deepEqual(bilans[3].ecarts,[[2,'double']]);
assert.equal(bilans[4].acceptes,undefined);
assert.equal(bilans[5].erreur,'format');
assert.equal(bilans[6].erreur,'profil');
assert.equal(bilans[8].erreur,'aucune');
assert.equal(bilans[9].programmes,null);
assert.equal(lot[10].doutes.has('exercice'),true);
assert.equal(bilans[10].nombre,0);
assert.equal((await analyser(entree,'test.txt')).erreur,'format');
assert.equal((await analyser('First name;Email\n'+'X;z@example.test\n'.repeat(501))).erreur,'taille');
for (const titres of ['First name;Email','Nombre;Correo','Vorname;E-Mail','Nome;Telefono','Voornaam;Telefoon','Nome;Telefone']) {
  assert.equal(csv.reconnaitre(titres.split(';'),libelles),'contacts');
}
for (const nom of ['Programme','Workout','Ejercicio','Übung','Esercizio','Oefening','Exercício']) {
  assert.equal(csv.reconnaitre([nom,'Reps'],libelles),'programmes');
}
console.log('Dépôt multiple, détection, ambiguïtés, doublons entre fichiers et erreurs isolées OK');

// Fenêtres simulées pour tester le contrôle de l’origine et le canal à usage unique.
let port = null, donnees = [], refus = 0;
const site='https://ecleptic.health', consoleCoach='https://coach.ecleptic.health';
global.window={location:{origin:consoleCoach},addEventListener(){}, removeEventListener(){},opener:{postMessage(data,dest,ports){
  assert.equal(dest,site);
  const event={data,ports,source:window,origin:consoleCoach};
  assert.equal(data.type,'ecleptic:clients-confirmes:v2');
  for(const erreur of [{source:{}},{origin:'null'},{origin:site},{ports:[]},{ports:[...ports,...ports]},
      {data:{type:'autre'}},{data:{type:'ecleptic:compte-valide:v1'}}]){
    assert.equal(canalDeReprise({...event,...erreur},window),null);
  }
  port=canalDeReprise(event,window);
}}};
window.top=window;
let fin;
const config = {compteValide:true,engagementValide:true,clientsConfirmes:true,preparer:rows=>{donnees=rows;fin()},indisponible:()=>{refus++;fin()}};
for(const erreur of [{compteValide:false},{engagementValide:false},{clientsConfirmes:false},{clientsConfirmes:undefined},
    {clientsConfirmes:'true'}]) assert.equal(attendreApercu({...config,...erreur}),null);
assert.equal(port,null);
const contact={first_name:'Essai',last_name:null,email:'essai@example.test',phone:null};
for(const c of [{...contact,autre:42},{...contact,email:null},contact]){
 const termine = new Promise(resolve => {fin = resolve});
 attendreApercu(config);
 assert(port);
 assert.equal(donnees.length,0);
 port.postMessage({type:'ecleptic:apercu:v2',contacts:[c]});
 await termine;
 port.close();
}
assert.equal(refus,2);assert.deepEqual(donnees,[['Essai','','essai@example.test','']]);
console.log("Origines et comptes simulés, canal MessageChannel réel, refus et réception des 4 champs OK");

// Horloge simulée, y compris si l’onglet du site s’endort avant le rappel du minuteur.
const ecouteurs = new Map(), fenetre = {closed:false};
global.window = {
  addEventListener(type, fn) { ecouteurs.set(type,fn); },
  removeEventListener(type, fn) { if (ecouteurs.get(type) === fn) ecouteurs.delete(type); }
};
const recue = [], horloge = Date.now;
let heure = 0, succes = 0, echecs = 0;
const message = {origin:consoleCoach, source:fenetre, data:{type:'ecleptic:clients-confirmes:v2'},
  ports:[{postMessage(m){recue.push(m)},close(){}}]};
const attendre = () => csv.attendreAccord(fenetre,[contact],()=>succes++,()=>echecs++);
try {
  Date.now = () => heure;
  attendre();
  const recevoir = ecouteurs.get('message');
  recevoir({...message,data:{type:'ecleptic:compte-valide:v1'}});
  recevoir({...message,source:{}});
  fenetre.closed = true;
  recevoir(message);
  fenetre.closed = false;
  assert.equal(recue.length,0);
  heure = 299999;
  recevoir(message);
  recevoir(message);
  assert.equal(succes,1);
  assert.deepEqual(recue,[{type:'ecleptic:apercu:v2',contacts:[contact]}]);
  assert.equal(ecouteurs.size,0);
  attendre();
  heure += 300000;
  ecouteurs.get('message')(message);
  assert.equal(echecs,1);
  attendre();
  ecouteurs.get('pagehide')();
  assert.equal(ecouteurs.size,0);
  attendre()();
  assert.equal(ecouteurs.size,0);
  assert.equal(recue.length,1);
  attendre();
  ecouteurs.get('message')({...message, ports:[{postMessage(){throw Error('canal fermé')},close(){}}]});
  assert.equal(echecs,2);
  assert.equal(ecouteurs.size,0);
} finally {
  Date.now = horloge;
}
console.log('Accord explicite, fenêtre, usage unique, expiration à cinq minutes et annulation OK');

// Brancher les deux extrémités du contrat sans ouvrir de compte ni de fenêtre réelle.
const siteSimule = window;
const consoleSimulee = {
  location:{origin:consoleCoach}, addEventListener(){}, removeEventListener(){},
  opener:{postMessage(data,dest,ports) {
    assert.equal(dest,site);
    global.window = siteSimule;
    ecouteurs.get('message')({source:consoleSimulee,origin:consoleCoach,data,ports});
    global.window = consoleSimulee;
  }}
};
consoleSimulee.top = consoleSimulee;
csv.attendreAccord(consoleSimulee, bilans[0].acceptes, () => succes++, () => assert.fail('refus inattendu'));
global.window = consoleSimulee;
const apercu = await new Promise((resolve,reject) => {
  attendreApercu({...config,preparer:resolve,indisponible:()=>reject(Error('réception impossible'))});
});
assert.equal(succes,2);
assert.equal(ecouteurs.size,0);
assert.deepEqual(apercu, bilans[0].acceptes.map(c => [c.first_name,c.last_name ?? '',c.email ?? '',c.phone ?? '']));
console.log('Passage simulé du site au module de réception, contacts retenus uniquement OK');
