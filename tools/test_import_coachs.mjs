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

// Fenêtres simulées pour tester le contrôle de l’origine et le canal à usage unique.
let port = null, donnees = [], refus = 0;
const site='https://ecleptic.health', consoleCoach='https://coach.ecleptic.health';
global.window={location:{origin:consoleCoach},addEventListener(){}, removeEventListener(){},opener:{postMessage(data,dest,ports){
  assert.equal(dest,site);
  const event={data,ports,source:window,origin:consoleCoach};
  for(const erreur of [{source:{}},{origin:'null'},{origin:site},{ports:[]},{data:{type:'autre'}}]){
    assert.equal(canalDeReprise({...event,...erreur},window),null);
  }
  port=canalDeReprise(event,window);
}}};
window.top=window;
let fin;
const config = {compteValide:true,engagementValide:true,preparer:rows=>{donnees=rows;fin()},indisponible:()=>{refus++;fin()}};
for(const erreur of [{compteValide:false},{engagementValide:false}])assert.equal(attendreApercu({...config,...erreur}),null);
assert.equal(port,null);
const contact={first_name:'Essai',last_name:null,email:'essai@example.test',phone:null};
for(const c of [{...contact,autre:42},{...contact,email:null},contact]){
 const termine = new Promise(resolve => {fin = resolve});
 attendreApercu(config);
 assert(port);
 assert.equal(donnees.length,0);
 port.postMessage({type:'ecleptic:apercu:v1',contacts:[c]});
 await termine;
 port.close();
}
assert.equal(refus,2);assert.deepEqual(donnees,[['Essai','','essai@example.test','']]);
console.log("Origines et comptes simulés, canal MessageChannel réel, refus et réception des 4 champs OK");
