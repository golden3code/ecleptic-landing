// À appeler depuis ImportClients quand le coach coche « Ce sont mes clients ».
// Ne jamais déduire cet accord de l'inscription ou de l'acceptation de l'engagement.
// La réception prépare une seconde lecture. Toute écriture et toute invitation restent des actions séparées.
export function attendreApercu({ compteValide, engagementValide, clientsConfirmes, preparer, indisponible }) {
  const origineSite = 'https://ecleptic.health';
  if (compteValide !== true || engagementValide !== true || clientsConfirmes !== true ||
      window.location.origin !== 'https://coach.ecleptic.health' ||
      !window.opener || window.opener.closed || window.top !== window) return null;
  const {port1,port2} = new MessageChannel();
  const expiration = Date.now() + 300000;
  const fermer = () => {
    clearTimeout(delai);
    port1.close();
    window.removeEventListener('pagehide', fermer);
  };
  const delai = setTimeout(() => { fermer(); indisponible(); }, 300000);
  window.addEventListener('pagehide',fermer);
  port1.onmessage = ({data}) => {
    fermer();
    if (Date.now() >= expiration || data?.type !== 'ecleptic:apercu:v2' || !Array.isArray(data.contacts) ||
        !data.contacts.length || data.contacts.length>500 || !data.contacts.every(contactValide)) {
      indisponible();
      return;
    }
    // Ne jamais persister cet aperçu. Repasser par les vérifications de la console et du serveur.
    preparer(data.contacts.map(({first_name,last_name,email,phone}) => [first_name,last_name ?? '',email ?? '',phone ?? '']));
  };
  window.opener.postMessage({type:'ecleptic:clients-confirmes:v2'},origineSite,[port2]);
  return fermer;
}

function contactValide(c) {
  const nom = v => typeof v === 'string' && v.trim().length && v.length <= 60 && !/^[=+@-]|[<>\r\n]/.test(v.normalize('NFKC').trim());
  return c && typeof c === 'object' && Object.keys(c).length === 4 && nom(c.first_name) &&
    (c.last_name === null || nom(c.last_name)) && (c.email || c.phone) &&
    (c.email === null || (typeof c.email === 'string' && c.email.length <= 200 &&
      !/^[=+@-]/.test(c.email.normalize('NFKC')) && /^[^@\s<>]+@[^@\s<>]+\.[^@\s<>]+$/.test(c.email))) &&
    (c.phone === null || (typeof c.phone === 'string' && /^\+?[0-9 ().-]{6,30}$/.test(c.phone) && c.phone.replace(/\D/g,'').length >= 6));
}
