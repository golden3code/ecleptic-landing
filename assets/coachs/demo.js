/* Parcours fictif, entièrement local. Le dernier écran exige une confirmation. */
(() => {
  const en = document.documentElement.lang === "en";
  const demo = document.querySelector("#demo");
  const scenes = [...demo.querySelectorAll(".scene")];
  const steps = demo.querySelector(".chapters");
  const chapters = [...steps.querySelectorAll("button")];
  const arrows = demo.querySelector(".walk-nav");
  const previous = arrows.querySelector(".previous");
  const next = arrows.querySelector(".next");
  const starts = scenes.map(scene => Number(scene.dataset.start)).concat(30);
  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)");
  const choices = demo.querySelector("fieldset");
  const announcement = demo.querySelector("[role=status]");
  const validation = scenes.length - 2;
  let index = 0;
  let elapsed = 0;
  let visible = false;
  let editing = false;
  let lastTick;
  let timer;

  function setDuration(value) {
    const minutes = Number(value);
    demo.querySelectorAll("[data-minutes]").forEach(node => { node.textContent = minutes; });
    demo.querySelectorAll("[data-course]").forEach(node => { node.textContent = minutes - 10; });
    demo.querySelectorAll("[data-jour]").forEach(node => {
      node.textContent = minutes === 45 ? (en ? "Tomorrow" : "Demain") : (en ? "Tonight" : "Ce soir");
    });
    demo.style.setProperty("--minutes", minutes);
  }

  function paintProgress() {
    const fraction = (elapsed - starts[index]) / (starts[index + 1] - starts[index]);
    chapters[index].style.setProperty("--progress", (100 * fraction) + "%");
  }

  function show(step, focus) {
    const direction = arrows.contains(document.activeElement) ? document.activeElement : null;
    editing = false;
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
    const waiting = index === validation && elapsed >= starts[validation + 1];
    const finished = elapsed === 30;
    const inView = visible && !document.hidden;
    if (inView) demo.classList.add("active");
    demo.classList.toggle("paused", !inView);
    demo.classList.toggle("frozen", manual || waiting || finished);
    if (!inView || manual || editing || waiting || finished) return;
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
    choices.querySelector('[value="30"]').checked = true;
    setDuration(30);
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
    const action = scene.querySelector("[data-next]");
    if (action) action.addEventListener("click", () => {
      if (i !== index) return;
      show(i + 1, true);
      refresh();
    });
  });
  // Laisser tout le temps voulu pour corriger la durée, y compris au clavier.
  choices.addEventListener("focusin", () => {
    editing = true;
    refresh();
  });
  choices.addEventListener("change", event => {
    setDuration(event.target.value);
    editing = true;
    refresh();
  });
  demo.querySelector(".revise").addEventListener("click", () => {
    show(2, false);
    choices.querySelector(":checked").focus({preventScroll:true});
  });
  demo.querySelector(".replay").addEventListener("click", () => restart(true));
  document.querySelector('.hero a[href="#demo"]').addEventListener("click", event => {
    if (!event.metaKey && !event.ctrlKey && !event.shiftKey && !event.altKey) restart(false);
  });
  demo.classList.add("ready");
  steps.hidden = false;
  arrows.hidden = false;
  demo.querySelectorAll(".scene-actions").forEach(node => { node.hidden = false; });
  choices.hidden = false;
  restart(false);
  const offre = document.querySelector(".hero .cta");
  const nutrition = document.querySelector("#nutrition a");
  const chiffres = document.querySelector("#fonctions .stats");
  const suivi = document.querySelector("#suivi-semaine");
  const semaine = suivi.querySelector(".semaine");
  const actions = scenes[0].querySelector(".scene-actions");
  function espacerSections() {
    // Mesurer le haut de la tuile au repos, sans son mouvement de flottement.
    const logo = nutrition.getBoundingClientRect().top + parseFloat(getComputedStyle(nutrition).paddingTop);
    const ecart = logo - offre.getBoundingClientRect().bottom;
    const retrait = parseFloat(getComputedStyle(chiffres).paddingBottom) + steps.offsetHeight / 2;
    demo.parentElement.style.marginTop = Math.max(0, ecart - retrait) + "px";

    // Équilibrer le noir autour de la bande jaune avec le micro immobile de l’exemple masqué.
    const micro = document.querySelector("#ia .take[hidden] .mic");
    if (!micro || !semaine.offsetHeight) return;
    const espace = micro.getBoundingClientRect().top - semaine.getBoundingClientRect().bottom;
    const margeFleche = (arrows.offsetHeight - previous.querySelector("path").getBoundingClientRect().height) / 2;
    const reste = demo.offsetHeight - actions.offsetTop - actions.offsetHeight + margeFleche;
    suivi.style.setProperty("--espace-suivi", (espace - reste) + "px");
  }
  // Mesurer une fois la fiche affichée par semaine.js, avant l'accès par ancre.
  document.addEventListener("DOMContentLoaded", espacerSections, {once:true});
  if ("ResizeObserver" in window) {
    const tailles = new ResizeObserver(espacerSections);
    tailles.observe(document.querySelector(".hero"));
    tailles.observe(offre);
    tailles.observe(demo);
    tailles.observe(suivi.querySelector(".legende-semaine"));
    tailles.observe(document.querySelector("#ia .studio"));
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
