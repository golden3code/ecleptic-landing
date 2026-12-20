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
