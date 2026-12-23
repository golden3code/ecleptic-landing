/* Parcours fictif, entièrement local. Le dernier écran exige une confirmation. */
(() => {
  const libelles = {
    fr: ["Ce soir", "Demain"],
    en: ["Tonight", "Tomorrow"],
    es: ["Esta tarde", "Mañana"],
    de: ["Heute Abend", "Morgen"],
    it: ["Stasera", "Domani"],
    nl: ["Vanavond", "Morgen"],
    pt: ["Hoje à noite", "Amanhã"]
  };
  const [ceSoir, demain] = libelles[document.documentElement.lang.slice(0, 2)] || libelles.fr;
  const demo = document.querySelector("#demo");
  const scenes = [...demo.querySelectorAll(".scene")];
  const steps = demo.querySelector(".chapters");
  const chapters = [...steps.querySelectorAll("button")];
  const arrows = demo.querySelector(".walk-nav");
  const previous = arrows.querySelector(".previous");
  const next = arrows.querySelector(".next");
  const starts = scenes.map(scene => Number(scene.dataset.start)).concat(30);
  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)");
  const defaultDuration = demo.querySelector('[data-duration="30"]');
  const announcement = demo.querySelector("[role=status]");
  const validation = scenes.length - 2;
  let index = 0;
  let elapsed = 0;
  let visible = false;
  let selectedDuration = defaultDuration;
  let lastTick;
  let timer;

  function setDuration(button) {
    selectedDuration = button;
    const minutes = Number(button.dataset.duration);
    demo.querySelectorAll("[data-minutes]").forEach(node => { node.textContent = minutes; });
    demo.querySelectorAll("[data-course]").forEach(node => { node.textContent = minutes - 10; });
    demo.querySelectorAll("[data-jour]").forEach(node => {
      node.textContent = minutes === 45 ? demain : ceSoir;
    });
    demo.style.setProperty("--minutes", minutes);
  }

  function paintProgress() {
    const fraction = (elapsed - starts[index]) / (starts[index + 1] - starts[index]);
    chapters[index].style.setProperty("--progress", (100 * fraction) + "%");
  }

  function show(step, focus) {
    const direction = arrows.contains(document.activeElement) ? document.activeElement : null;
    index = step;
    elapsed = starts[index];
    lastTick = performance.now();
    scenes.forEach((scene, i) => {
      scene.hidden = i !== index;
      chapters[i].setAttribute("aria-current", i === index ? "step" : "false");
      chapters[i].style.setProperty("--progress", i < index ? "100%" : "0%");
    });
    chapters[validation + 1].disabled = index <= validation;
    // Garder une seule paire de flèches sous l’action principale de l’étape visible.
    scenes[index].querySelector(".scene-actions").append(arrows);
    previous.disabled = index === 0;
    next.disabled = index >= validation;
    const heading = scenes[index].querySelector("h2");
    if (direction?.disabled || (focus && !direction)) heading.focus({preventScroll:true});
    else {
      if (direction) direction.focus({preventScroll:true});
      if (visible) announcement.textContent = heading.innerText;
    }
    paintProgress();
  }

  function refresh() {
    clearInterval(timer);
    timer = null;
    const manual = reduced.matches || !("IntersectionObserver" in window);
    const choosing = scenes[index].querySelector("[data-duration]:is(:focus,:hover)");
    const waiting = index === validation && elapsed >= starts[validation + 1];
    const finished = elapsed === 30;
    const inView = visible && !document.hidden;
    if (inView) demo.classList.add("active");
    demo.classList.toggle("paused", !inView);
    demo.classList.toggle("frozen", manual || waiting || finished);
    if (!inView || manual || choosing || waiting || finished) return;
    lastTick = performance.now();
    timer = setInterval(() => {
      const now = performance.now();
      elapsed = Math.min(starts[index + 1], elapsed + (now - lastTick) / 1000);
      lastTick = now;
      paintProgress();
      if (elapsed < starts[index + 1]) return;
      if (index < validation) show(index + 1, scenes[index].contains(document.activeElement));
      else refresh();
    }, 100);
  }

  function restart(focus) {
    setDuration(defaultDuration);
    show(0, focus);
    refresh();
  }

  // Seul le bouton de confirmation de la séance ouvre la dernière étape.
  function navigate(step) {
    if (step < 0 || step >= scenes.length || chapters[step].disabled) return;
    show(step, false);
    refresh();
  }
  chapters.forEach((button, i) => button.addEventListener("click", () => navigate(i)));
  previous.addEventListener("click", () => navigate(index - 1));
  next.addEventListener("click", () => navigate(index + 1));
  scenes.forEach((scene, i) => {
    for (const action of scene.querySelectorAll("[data-next]")) {
      action.addEventListener("click", () => {
        if (i !== index) return;
        if (action.dataset.duration) setDuration(action);
        show(i + 1, true);
        refresh();
      });
    }
  });
  // Suspendre la démo pendant le choix et la reprendre si on quitte les trois boutons.
  demo.querySelectorAll("[data-duration]").forEach(button => {
    for (const event of ["focus", "blur", "pointerenter", "pointerleave"]) {
      button.addEventListener(event, refresh);
    }
  });
  demo.querySelector(".revise").addEventListener("click", () => {
    show(2, false);
    selectedDuration.focus({preventScroll:true});
  });
  demo.querySelector(".replay").addEventListener("click", () => restart(true));
  document.querySelector('.hero a[href="#demo"]').addEventListener("click", event => {
    if (!event.metaKey && !event.ctrlKey && !event.shiftKey && !event.altKey) restart(false);
  });
  demo.classList.add("ready");
  steps.hidden = false;
  arrows.hidden = false;
  demo.querySelectorAll(".scene-actions").forEach(node => { node.hidden = false; });
  restart(false);

  // Chaque rangée attend d’entrer dans l’écran. Un défilement rapide garde l’ordre de lecture.
  const fonctions = document.querySelector("#fonctions .features");
  if (fonctions && !reduced.matches && "IntersectionObserver" in window) {
    const elements = [...fonctions.children];
    let prochaine = 0;
    let depart = 0;
    const apparitions = new IntersectionObserver(entrees => {
      // Inclure aussi les rangées déjà dépassées lors d’un saut vers une ancre.
      const derniere = Math.max(...entrees
        .filter(entree => entree.isIntersecting || entree.boundingClientRect.top < 0)
        .map(entree => elements.indexOf(entree.target)));
      const maintenant = performance.now();
      depart = Math.max(depart, maintenant);
      while (prochaine <= derniere) {
        const element = elements[prochaine++];
        const attente = (depart - maintenant) + "ms";
        element.style.setProperty("--attente-icone", attente);
        element.classList.add("apparue");
        apparitions.unobserve(element);
        if (prochaine === elements.length) {
          fonctions.style.setProperty("--derniere-icone", attente);
          fonctions.classList.add("legendes");
        }
        depart += 100;
      }
    }, {rootMargin:"0px 0px -40px 0px"});
    fonctions.classList.add("cascade");
    elements.forEach(element => apparitions.observe(element));

    function afficherTout() {
      apparitions.disconnect();
      fonctions.classList.replace("cascade", "immediate");
    }
    fonctions.addEventListener("focusin", afficherTout, {once:true});
    reduced.addEventListener("change", afficherTout, {once:true});
  }

  // Retirer une demi-unité à l’espace entre l’offre et les icônes, de chaque côté du cuivre.
  const offre = document.querySelector(".hero .cta");
  const nutrition = document.querySelector("#nutrition a");
  const bande = demo.closest("#entre-deux");
  const assistant = document.querySelector("#ia");
  const studio = assistant.querySelector(".studio");
  function espacerSections() {
    const icone = nutrition.getBoundingClientRect().top + parseFloat(getComputedStyle(nutrition).paddingTop);
    const espace = icone - offre.getBoundingClientRect().bottom;
    const retraitMicro = parseFloat(getComputedStyle(studio).paddingTop);
    const marge = retrait => `calc(${espace - retrait}px - var(--unite) / 2)`;
    bande.style.marginTop = marge(0);
    assistant.style.marginTop = marge(retraitMicro);
  }
  espacerSections();
  if ("ResizeObserver" in window) {
    const tailles = new ResizeObserver(espacerSections);
    tailles.observe(document.querySelector(".hero"));
    tailles.observe(document.querySelector(".hero-foot"));
    tailles.observe(nutrition);
  }
  window.addEventListener("resize", espacerSections);

  document.addEventListener("visibilitychange", refresh);
  reduced.addEventListener("change", refresh);
  if ("IntersectionObserver" in window) {
    const observer = new IntersectionObserver(([entry]) => {
      visible = entry.intersectionRatio >= .55;
      refresh();
    }, {threshold:[.55]});
    observer.observe(demo);
  } else {
    visible = true;
    refresh();
  }
})();
