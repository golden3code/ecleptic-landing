/* Parcours fictif, entièrement local. Le dernier écran exige une confirmation. */
(() => {
  const en = document.documentElement.lang === "en";
  const demo = document.querySelector("#demo");
  const scenes = [...demo.querySelectorAll(".scene")];
  const chapters = [...demo.querySelectorAll(".chapters button")];
  const starts = scenes.map(scene => Number(scene.dataset.start)).concat(30);
  const play = demo.querySelector(".play");
  const time = demo.querySelector(".elapsed span");
  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)");
  const choices = demo.querySelector("fieldset");
  const announcement = demo.querySelector("[role=status]");
  const validation = scenes.length - 2;
  let index = 0;
  let elapsed = 0;
  let visible = false;
  let paused = false;
  let editing = false;
  let lastTick;
  let timer;

  function setDuration(value) {
    const minutes = Number(value);
    demo.querySelector("[data-auteur]").textContent = minutes === 30 ? (en ? "Your AI suggests" : "Ton IA propose") : (en ? "You choose" : "Tu choisis");
    demo.querySelectorAll("[data-minutes]").forEach(node => { node.textContent = minutes; });
    demo.querySelectorAll("[data-course]").forEach(node => { node.textContent = minutes - 10; });
    demo.querySelectorAll("[data-jour]").forEach(node => {
      node.textContent = minutes === 45 ? (en ? "Tomorrow" : "Demain") : (en ? "Tonight" : "Ce soir");
    });
    demo.style.setProperty("--minutes", minutes);
  }

  function paintTime() {
    time.textContent = "0:" + String(Math.floor(elapsed)).padStart(2, "0");
    const fraction = (elapsed - starts[index]) / (starts[index + 1] - starts[index]);
    chapters[index].style.setProperty("--progress", (100 * fraction) + "%");
  }

  function show(step, focus) {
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
    const heading = scenes[index].querySelector("h2");
    if (focus) heading.focus({preventScroll:true});
    else if (visible) announcement.textContent = heading.innerText;
    paintTime();
  }

  function refresh() {
    clearInterval(timer);
    timer = null;
    const manual = reduced.matches || document.body.classList.contains("still");
    const waiting = index === validation && elapsed >= starts[validation + 1];
    const finished = elapsed === 30;
    play.disabled = waiting || (manual && !finished);
    play.classList.toggle("running", !paused && !editing && !finished && !play.disabled);
    play.setAttribute("aria-label", en ? (finished ? "Replay demo" : waiting ? "Waiting for your confirmation"
      : manual ? "Manual demo" : paused || editing ? "Resume demo" : "Pause demo") : finished ? "Rejouer la démo" : waiting ? "En attente de ta confirmation"
      : manual ? "Démo en mode manuel" : paused || editing ? "Reprendre la démo" : "Suspendre la démo");
    demo.classList.toggle("frozen", manual || paused || waiting || finished);
    if (!visible || document.hidden || manual || paused || editing || waiting || finished) return;
    lastTick = performance.now();
    timer = setInterval(() => {
      const now = performance.now();
      elapsed = Math.min(starts[index + 1], elapsed + (now - lastTick) / 1000);
      lastTick = now;
      paintTime();
      if (elapsed < starts[index + 1]) return;
      if (index < validation) show(index + 1, scenes[index].contains(document.activeElement));
      else refresh();
    }, 100);
  }

  function restart(focus) {
    paused = false;
    choices.querySelector('[value="30"]').checked = true;
    setDuration(30);
    show(0, focus);
    refresh();
  }

  chapters.forEach((button, i) => button.addEventListener("click", () => {
    if (i > validation && index <= validation) return;
    show(i, false);
    refresh();
  }));
  scenes.forEach((scene, i) => {
    const next = scene.querySelector("[data-next]");
    if (next) next.addEventListener("click", () => {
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
  play.addEventListener("click", () => {
    if (elapsed === 30) return restart(true);
    paused = !(paused || editing);
    editing = false;
    refresh();
  });

  demo.classList.add("ready");
  demo.querySelector(".transport").hidden = false;
  demo.querySelectorAll(".scene-actions").forEach(node => { node.hidden = false; });
  choices.hidden = false;
  restart(false);
  document.addEventListener("visibilitychange", refresh);
  document.querySelector(".motion-switch").addEventListener("click", refresh);
  reduced.addEventListener("change", refresh);
  if ("IntersectionObserver" in window) {
    const observer = new IntersectionObserver(([entry]) => {
      visible = entry.intersectionRatio >= .55;
      refresh();
    }, {threshold:[.55]});
    observer.observe(demo);
  } else {
    visible = true;
    paused = true;
    refresh();
  }
})();
