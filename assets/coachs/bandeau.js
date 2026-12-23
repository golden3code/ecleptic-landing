/* Le menu reste utilisable au clavier et au toucher, même sans survol. */
(() => {
  const header = document.querySelector(".bandeau");
  if (!header) return;
  document.documentElement.classList.add("js");
  const toggle = header.querySelector(".toggle");
  const menus = [...header.querySelectorAll("details")];
  const desktop = matchMedia("(min-width:1001px) and (hover:hover)");
  const mobile = matchMedia("(max-width:1000px)");
  const langues = header.querySelector(".languages");
  const guides = langues.nextElementSibling;
  // Le même sélecteur reste accessible sans déplier le menu sur petit écran.
  function placerLangues() {
    langues.open = false;
    if (mobile.matches) toggle.before(langues);
    else guides.before(langues);
  }
  placerLangues();
  mobile.addEventListener("change", placerLangues);
  langues.addEventListener("toggle", () => {
    if (mobile.matches && langues.open) toggle.setAttribute("aria-expanded", "false");
  });
  let timer;

  // Le navigateur peut signaler une nouvelle entrée sous la souris restée en place.
  const cleRubrique = "ecleptic.coachs.rubriqueCliquee";
  let destination;
  try {
    destination = sessionStorage.getItem(cleRubrique);
    if (destination) sessionStorage.removeItem(cleRubrique);
  } catch {
    // Sans stockage, ne retenir que la rubrique active après une navigation interne.
    if (document.referrer.startsWith(location.origin + "/")) destination = location.pathname;
  }
  let attenteSortie = desktop.matches && destination === location.pathname
    ? header.querySelector('.rubrique > a[aria-current="page"]')?.parentElement : null;
  if (attenteSortie) {
    // La souris peut aussi avoir quitté le bouton pendant le chargement.
    document.addEventListener("pointermove", event => {
      if (!attenteSortie?.contains(event.target)) attenteSortie = null;
    }, {once:true});
    window.addEventListener("pagehide", () => { attenteSortie = null; }, {once:true});
  }

  // Mesurer le contenu entier, indépendamment de la hauteur animée du panneau.
  function ajusterPanneau() {
    header.classList.toggle("deroulant", desktop.matches);
    const contenu = desktop.matches && header.querySelector(".rubrique details[open] .wrap");
    header.classList.toggle("deplie", !!contenu);
    header.style.setProperty("--hauteur-panneau", (contenu ? contenu.offsetHeight : 0) + "px");
  }
  const tailles = window.ResizeObserver && new ResizeObserver(ajusterPanneau);
  if (!tailles) window.addEventListener("resize", ajusterPanneau);
  ajusterPanneau();

  function closeOthers(target) {
    clearTimeout(timer);
    for (const menu of menus) {
      if (!menu.contains(target)) menu.open = false;
    }
  }
  function close() {
    closeOthers(null);
    toggle.setAttribute("aria-expanded", "false");
  }
  toggle.addEventListener("click", () => {
    if (toggle.getAttribute("aria-expanded") === "true") close();
    else toggle.setAttribute("aria-expanded", "true");
  });
  desktop.addEventListener("change", () => {
    attenteSortie = null;
    close();
    ajusterPanneau();
  });

  for (const item of header.querySelectorAll(".rubrique")) {
    const menu = item.querySelector("details");
    const panel = menu.querySelector(".panel");
    tailles?.observe(panel.querySelector(".wrap"));
    menu.addEventListener("toggle", ajusterPanneau);
    function open() {
      closeOthers(menu);
      menu.open = true;
      ajusterPanneau();
    }
    item.addEventListener("pointerenter", event => {
      if (!desktop.matches || event.pointerType !== "mouse" || item === attenteSortie) return;
      clearTimeout(timer);
      timer = setTimeout(open, header.classList.contains("deplie") ? 0 : 90);
    });
    item.addEventListener("pointerleave", () => {
      if (item === attenteSortie) attenteSortie = null;
      clearTimeout(timer);
      if (desktop.matches) timer = setTimeout(() => {
        if (!menu.matches(":focus-within")) menu.open = false;
      }, 180);
    });
    // Laisser le temps de rejoindre les colonnes du panneau en diagonale.
    panel.addEventListener("pointerenter", () => clearTimeout(timer));
    item.addEventListener("keydown", event => {
      if (event.key !== "ArrowDown" || panel.contains(event.target)) return;
      event.preventDefault();
      open();
      panel.querySelector("a").focus({preventScroll:true});
    });
  }
  document.addEventListener("click", event => {
    const lien = event.target.closest(".bandeau .rubrique > a");
    if (lien && desktop.matches && event.detail > 0 && (!event.pointerType || event.pointerType === "mouse")
        && !event.defaultPrevented && !event.ctrlKey && !event.metaKey && !event.shiftKey && !event.altKey) {
      // Uniquement le chemin, sans les paramètres d’invitation.
      try { sessionStorage.setItem(cleRubrique, lien.pathname); } catch { /* Stockage désactivé. */ }
    }
    if (!header.contains(event.target) || event.target.closest("a")) close();
    else closeOthers(event.target);
  });
  document.addEventListener("focusin", event => {
    if (!header.contains(event.target)) close();
    // Au toucher, attendre le clic pour que le panneau précédent ne déplace pas la cible.
    else if (event.target.matches(":focus-visible")) closeOthers(event.target);
  });
  document.addEventListener("keydown", event => {
    if (event.key !== "Escape") return;
    const current = menus.find(menu => menu.open);
    if (current) {
      closeOthers(null);
      current.querySelector("summary").focus();
    } else if (toggle.getAttribute("aria-expanded") === "true") {
      close();
      toggle.focus();
    }
  });

  // Les anciennes ancres Tarifs de l’accueil restent accessibles sur téléphone.
  const tarifs = header.querySelector("#tarifs");
  if (tarifs) {
    const montrerTarifs = () => {
      if (location.hash !== "#tarifs") return;
      if (toggle.offsetWidth) toggle.setAttribute("aria-expanded", "true");
      tarifs.focus();
    };
    montrerTarifs();
    window.addEventListener("hashchange", montrerTarifs);
  }
  // Conserver l’invitation entre guides, pages Coach et inscription.
  const invite = new URLSearchParams(location.search).get("invite");
  if (invite && /^[A-Za-z0-9_-]{1,128}$/.test(invite)) {
    const trial = header.querySelector("[data-essai]")?.href;
    for (const link of document.querySelectorAll("a[href]")) {
      const url = new URL(link.href);
      const local = url.origin === location.origin &&
        /^\/(coachs|en\/coaches|(?:es|de|it|nl|pt)\/(?:ecleptic-coach|entrenadores|personal-trainer))\//.test(url.pathname);
      if (!local && !(url.protocol === "https:" && url.href === trial)) continue;
      if (link.getAttribute("href").startsWith("#")) continue;
      url.searchParams.set("invite", invite);
      link.href = url.href;
    }
  }
})();
