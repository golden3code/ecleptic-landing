// site.js a déjà retiré les prix Fondateurs si la page en cache a expiré.
(() => {
  const offre = document.querySelector("#offre");
  if (!offre) return;
  const grille = offre.querySelector(".grille-tarifs");
  const paliers = offre.querySelectorAll(".palier input");
  const tarifs = Array.from(grille.querySelectorAll("li"), ligne => ({
    nom: ligne.querySelector("h3").textContent,
    prix: ligne.querySelector("strong").firstChild.nodeValue,
    ancien: ligne.querySelector("s")?.textContent.split(" ")[0]
  }));
  const ancien = offre.querySelector("[data-ancien]");
  const montant = offre.querySelector(".prix");
  const trait = offre.querySelector(".trait");
  let animation = 0;

  function choisir(i, animer) {
    const tarif = tarifs[i];
    offre.querySelector("[data-nom]").textContent = tarif.nom;
    offre.querySelector("[data-prix]").textContent = tarif.prix;
    if (ancien) {
      ancien.querySelector("[data-barre]").textContent = tarif.ancien;
      ancien.setAttribute("aria-label", "au lieu de " + tarif.ancien + " €");
    }
    trait.style.transform = "translateX(" + i * 100 + "%)";
    if (animer) montant.style.animationName = ++animation % 2 ? "offreA" : "offreB";
  }

  function initialiser() {
    const fragment = location.hash.match(/^#palier=([1-4])$/);
    if (fragment) paliers[Number(fragment[1]) - 1].checked = true;
    choisir(Number(offre.querySelector(".palier input:checked").value), false);
  }

  paliers.forEach((radio, i) => radio.addEventListener("change", () => choisir(i, true)));
  initialiser();
  grille.hidden = true;
  offre.querySelector(".selecteur").hidden = false;
  window.addEventListener("hashchange", initialiser);
})();
