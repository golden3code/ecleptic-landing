// site.js a déjà retiré les prix Fondateurs si la page en cache a expiré,
// et il montre le choix « À l'année / Au mois », l'année cochée à chaque arrivée.
(() => {
  const offre = document.querySelector("#offre");
  if (!offre) return;
  const choix = document.querySelector("#formule");
  const grille = offre.querySelector(".grille-tarifs");
  const paliers = offre.querySelectorAll(".palier input");
  // La grille à l'année est celle des visiteurs sans script ; celle au mois est la grille d'avant.
  const annuels = grille.querySelectorAll('[data-periode="annee"] li');
  const tarifs = Array.from(grille.querySelectorAll('[data-periode="mois"] li'), (ligne, i) => ({
    effectif: ligne.querySelector("[aria-label]")?.getAttribute("aria-label") || "Jusqu’à " + ligne.querySelector("div").textContent,
    nom: ligne.querySelector("h3").textContent,
    prix: ligne.querySelector("strong").firstChild.nodeValue,
    ancien: ligne.querySelector("s")?.textContent.split(" ")[0],
    annuel: annuels[i].querySelector("strong").firstChild.nodeValue,
    prixPublic: annuels[i].querySelector("s").textContent.split(" ")[0],
    total: annuels[i].dataset.parAn
  }));
  const ancien = offre.querySelector("[data-ancien]");
  const trait = offre.querySelector(".trait");

  function choisir(i) {
    const tarif = tarifs[i];
    const prix = offre.querySelector(".periode input:checked")?.value === "mois" ? tarif.prix : tarif.annuel;
    offre.querySelector("[data-nom]").textContent = tarif.nom;
    offre.querySelector("[data-prix]").textContent = prix;
    offre.querySelector("[data-public]").textContent = tarif.prixPublic;
    document.querySelectorAll("[data-total]").forEach(total => { total.textContent = tarif.total; });
    if (ancien) {
      ancien.querySelector("[data-barre]").textContent = tarif.ancien;
      ancien.setAttribute("aria-label", "au lieu de " + tarif.ancien + " €");
    }
    trait.style.transform = "translateX(" + i * 100 + "%)";
    choix.querySelector("[data-formule]").textContent = tarif.nom;
    choix.querySelector("[data-montant]").textContent = prix;
    choix.querySelector("[data-effectif]").textContent = tarif.effectif;
  }

  const palierChoisi = () => Number(offre.querySelector(".palier input:checked").value);
  function initialiser() {
    const fragment = location.hash.match(/^#palier=([1-4])$/);
    if (fragment) paliers[Number(fragment[1]) - 1].checked = true;
    choisir(palierChoisi());
  }

  paliers.forEach((radio, i) => radio.addEventListener("change", () => choisir(i)));
  offre.querySelectorAll(".periode input").forEach(radio => radio.addEventListener("change", () => choisir(palierChoisi())));
  initialiser();
  grille.hidden = true;
  offre.querySelector(".selecteur").hidden = false;
  window.addEventListener("hashchange", initialiser);
  window.addEventListener("pageshow", initialiser);
  choix.querySelector(".visuel-formule").hidden = false;
  choix.querySelector(".prix-final").hidden = false;

  const cadre = document.querySelector("#inclus .duo-offre");
  const boutons = cadre.querySelectorAll("[data-vue]");
  const textes = cadre.querySelectorAll(".explication p");
  const message = cadre.querySelector(".confirmation-offre span");
  cadre.querySelector(".points-de-vue").hidden = false;
  function montrerVue(cote) {
    if (cadre.dataset.cote === cote) return;
    cadre.dataset.cote = cote;
    boutons.forEach(element => element.setAttribute("aria-pressed", String(element.dataset.vue === cote)));
    textes[0].hidden = cote === "eleve";
    textes[1].hidden = cote === "coach";
    message.textContent = cote === "eleve" ? "Séance reçue" : "Séance envoyée";
  }
  boutons.forEach(bouton => {
    bouton.hidden = false;
    bouton.addEventListener("click", () => montrerVue(bouton.dataset.vue));
  });

  // L’anse se referme à chaque entrée et reste verrouillée tant que le logo est visible.
  const cadenas = document.querySelector(".fondateurs .lock .slab");
  if (cadenas && "IntersectionObserver" in window) {
    cadenas.classList.add("en-attente");
    const apparition = new IntersectionObserver(entrees => {
      for (const entree of entrees) {
        if (!entree.isIntersecting) cadenas.classList.replace("ferme", "en-attente");
        else if (entree.intersectionRatio >= .6) cadenas.classList.replace("en-attente", "ferme");
      }
    }, { threshold:[0,.6] });
    apparition.observe(cadenas);
  }

  // La carte pivote une seule fois, quand sa gravure est visible.
  const visuel = choix.querySelector(".visuel-formule");
  if ("IntersectionObserver" in window && matchMedia("(prefers-reduced-motion:no-preference)").matches) {
    visuel.classList.add("en-attente");
    const presentation = new IntersectionObserver(entrees => {
      if (!entrees.some(entree => entree.intersectionRatio >= .35)) return;
      presentation.disconnect();
      visuel.classList.replace("en-attente", "revelee");
    }, { threshold:.35 });
    presentation.observe(visuel);
  }

  document.querySelector(".modifier").addEventListener("click", () => {
    offre.querySelector(".palier input:checked")?.focus({preventScroll:true});
  });

  // Gravure de la carte, dessinée à partir des sommets de la marque.
  const relief = choix.querySelector(".relief");
  for (let i=0; i<36; i++) {
    const ligne = document.createElementNS("http://www.w3.org/2000/svg","path");
    const y = 52 + i * 7.6;
    ligne.setAttribute("d",
      "M 152 " + (408+i*2) + " C 284 " + (340+i*5) + " 300 " + (166+i*9) +
      " 374 " + (145+i*7) + " S 432 " + (y-7) + " 488 " + y +
      " S 548 " + (y+125) + " 653 " + (y+96));
    ligne.setAttribute("fill","none");
    ligne.setAttribute("stroke","url(#metal)");
    ligne.setAttribute("stroke-width", i%6 === 0 ? 2 : 1.15);
    ligne.setAttribute("opacity", .9 - i*.012);
    relief.append(ligne);
  }
})();
