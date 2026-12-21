/* Les 15 pages restent utilisables sans script. Pour changer de colonne, on
   relit la fiche HTML locale de la marque, seule source des valeurs affichées. */
(() => {
  const en = document.documentElement.lang === "en";
  const tableau = document.querySelector(".consoles");
  const menus = [...tableau.querySelectorAll(".choix-marque")];
  const accueil = !!document.querySelector(".panorama");
  const statut = document.querySelector(".comparatif [role=status]");
  const lignes = [...tableau.querySelectorAll("[data-critere]")];
  const tarifs = [...document.querySelectorAll(".forfaits tr")];
  const defaut = menus.map(menu => menu.querySelector("[aria-current]").dataset.marque);
  const marques = new Map([...menus[0].querySelectorAll("a")].map(a => [a.dataset.marque, a.pathname]));
  const parametres = ["console", "avec"];
  let choix = defaut;
  let operation = 0;
  const effectifs = [...document.querySelectorAll(".par-effectif input")];
  const seuils = document.querySelectorAll('.comparaison input[name="effectif"]');
  function effectif(nombre) {
    effectifs.forEach(input => { input.checked = input.value === nombre; });
  }
  effectifs.forEach(input => input.addEventListener("change", () => {
    effectif(input.value);
    const url = new URL(location.href);
    url.searchParams.set("eleves", input.value);
    history.replaceState(history.state, "", url);
  }));

  function actualiser() {
    menus.forEach((menu, i) => {
      for (const lien of menu.querySelectorAll("a")) {
        const active = lien.dataset.marque === choix[i];
        if (active) lien.setAttribute("aria-current", "true");
        else lien.removeAttribute("aria-current");
        lien.parentElement.hidden = lien.dataset.marque === choix[1-i];
      }
    });
    for (const tr of document.querySelectorAll("[data-editeur]")) {
      tr.classList.toggle("selection", choix.includes(tr.dataset.editeur));
    }
  }

  async function fiche(slug) {
    const reponse = await fetch(marques.get(slug), {referrerPolicy:"no-referrer"});
    if (!reponse.ok) throw new Error("Fiche indisponible");
    const doc = new DOMParser().parseFromString(await reponse.text(), "text/html");
    const resume = doc.querySelector(".choix-marque summary");
    const cellules = lignes.map(tr => doc.querySelector('[data-critere="' + tr.dataset.critere + '"] td:nth-child(3)'));
    const montants = [...doc.querySelectorAll(".forfaits tr > :nth-child(3)")];
    const conditions = doc.querySelector(".conditions-prix > :nth-child(2)");
    if (!resume || cellules.includes(null) || montants.length !== seuils.length + 1 || !conditions ||
        doc.querySelector(".choix-marque [aria-current]")?.dataset.marque !== slug) {
      throw new Error("Fiche incomplète");
    }
    return {resume, cellules, montants, conditions};
  }

  async function comparer(demande) {
    const id = ++operation;
    try {
      const fiches = await Promise.all(demande.map((slug, i) => slug === choix[i] ? null : fiche(slug)));
      if (id !== operation) return;
      fiches.forEach((source, i) => {
        if (!source) return;
        const resume = menus[i].querySelector("summary");
        resume.replaceChildren(resume.firstElementChild, ...[...source.resume.children].slice(1));
        source.cellules.forEach((td, k) => lignes[k].cells[2+i].replaceWith(td));
        tarifs.forEach((tr, k) => tr.cells[2+i].replaceWith(source.montants[k]));
        if (!accueil) document.querySelector(".conditions-prix").children[1+i].replaceWith(source.conditions);
      });
      choix = demande;
      actualiser();
      statut.classList.add("hors-ecran");
      statut.textContent = "Ecleptic, " + menus.map(m => m.querySelector("[aria-current]").textContent).join(en ? " and " : " et ");
      const url = new URL(location.href);
      parametres.forEach((nom, i) => {
        if (choix[i] === defaut[i]) url.searchParams.delete(nom);
        else url.searchParams.set(nom, choix[i]);
      });
      history.replaceState(history.state, "", url);
    } catch {
      if (id !== operation) return;
      statut.classList.remove("hors-ecran");
      statut.textContent = en ? "Could not load. Check your connection and try again." : "Chargement impossible. Vérifie ta connexion et réessaie.";
    }
  }

  menus.forEach((menu, i) => {
    const resume = menu.querySelector("summary");
    menu.addEventListener("toggle", () => {
      if (!menu.open) return;
      menus[1-i].open = false;
      const bas = menu.querySelector("ul").getBoundingClientRect().bottom;
      if (bas > innerHeight) window.scrollBy(0, bas - innerHeight + 12);
    });
    menu.addEventListener("click", event => {
      const lien = event.target.closest("a");
      if (!lien || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      menu.open = false;
      resume.focus({preventScroll:true});
      const slug = lien.dataset.marque;
      if (choix.includes(slug)) return;
      // Sur la fiche nominative la marque centrale détermine aussi le titre et l’adresse.
      if (!accueil && i === 0) {
        const url = new URL(lien.href);
        url.searchParams.set("avec", choix[1]);
        url.searchParams.set("eleves", document.querySelector('.comparaison input:checked').value);
        url.hash = "tableau";
        location.assign(url);
        return;
      }
      const paire = [...choix];
      paire[i] = slug;
      comparer(paire);
    });
    const fermer = event => {
      if (!menu.contains(event.target)) menu.open = false;
    };
    document.addEventListener("click", fermer);
    document.addEventListener("focusin", fermer);
    document.addEventListener("keydown", event => {
      if (event.key === "Escape" && menu.open) {
        menu.open = false;
        resume.focus();
      }
    });
  });
  actualiser();
  const url = new URL(location.href);
  // Les anciens liens à cinq élèves s’ouvrent au premier seuil encore proposé.
  if (url.searchParams.get("eleves") === "5") {
    url.searchParams.set("eleves", seuils[0].value);
    history.replaceState(history.state, "", url);
  }
  const nombre = url.searchParams.get("eleves");
  if (effectifs.some(input => input.value === nombre)) effectif(nombre);
  const paire = parametres.map((nom, i) => {
    const slug = url.searchParams.get(nom);
    return (accueil || i === 1) && marques.has(slug) ? slug : defaut[i];
  });
  if (paire[0] !== paire[1] && paire.some((slug, i) => slug !== defaut[i])) comparer(paire);
})();
