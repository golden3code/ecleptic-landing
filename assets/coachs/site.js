/* Ecleptic Coach. Le contenu et les liens restent disponibles sans JavaScript. */
(() => {
  const page = document.body;
  const toggle = document.querySelector("header .toggle");
  if (toggle) {
    document.documentElement.classList.add("js");
    const header = toggle.closest("header");
    const functions = header.querySelector("details");
    const close = () => {
      functions.open = false;
      toggle.setAttribute("aria-expanded", "false");
    };
    toggle.addEventListener("click", () => {
      if (toggle.getAttribute("aria-expanded") === "true") close();
      else toggle.setAttribute("aria-expanded", "true");
    });
    document.addEventListener("click", event => {
      if (!header.contains(event.target) || event.target.closest("a")) close();
    });
    document.addEventListener("focusin", event => {
      if (!header.contains(event.target)) close();
      else if (!functions.contains(event.target)) functions.open = false;
    });
    document.addEventListener("keydown", event => {
      if (event.key !== "Escape") return;
      if (functions.open) {
        functions.open = false;
        functions.querySelector("summary").focus();
      } else if (toggle.getAttribute("aria-expanded") === "true") {
        close();
        toggle.focus();
      }
    });
    const onScroll = () => page.classList.toggle("scrolled", window.scrollY > 150);
    onScroll();
    window.addEventListener("scroll", onScroll, {passive:true});
    const filters = document.querySelectorAll("[data-topic]");
    filters.forEach(filter => filter.addEventListener("click", event => {
      event.preventDefault();
      const topic = filter.dataset.topic;
      filters.forEach(item => {
        item.setAttribute("aria-pressed", String(item === filter));
      });
      document.querySelectorAll(".entry").forEach(item => {
        item.hidden = !!topic && item.dataset.cat !== topic;
      });
    }));
  }

  const chooser = document.querySelector(".choix-marque");
  if (chooser) {
    chooser.addEventListener("toggle", () => {
      if (!chooser.open) return;
      const bottom = chooser.querySelector("ul").getBoundingClientRect().bottom;
      if (bottom > window.innerHeight) window.scrollBy(0, bottom - window.innerHeight + 12);
    });
    const dismiss = event => {
      if (!chooser.contains(event.target)) chooser.open = false;
    };
    document.addEventListener("click", dismiss);
    document.addEventListener("focusin", dismiss);
    document.addEventListener("keydown", event => {
      if (event.key === "Escape" && chooser.open) {
        chooser.open = false;
        chooser.querySelector("summary").focus();
      }
    });
  }

  const hero = document.querySelector(".home .hero");
  if (hero && "IntersectionObserver" in window) {
    const reduced = window.matchMedia("(prefers-reduced-motion: reduce)");
    const control = document.querySelector(".motion-switch");
    const eclipse = hero.querySelector(".eclipse");
    const logos = eclipse.querySelectorAll(".disc span");
    const names = eclipse.querySelectorAll(".names span");
    const takes = document.querySelector(".takes");
    const examples = takes.querySelectorAll(".take");
    const switcher = document.querySelector(".switcher");
    const buttons = switcher.querySelectorAll("button");
    let manual = false;

    function showName(index) {
      eclipse.classList.toggle("changing", !reduced.matches);
      logos.forEach((logo, i) => {
        logo.classList.toggle("current", index === i);
        names[i].classList.toggle("current", index === i);
      });
    }
    function showExample(index) {
      examples.forEach((item, i) => {
        item.hidden = index !== i;
        buttons[i].setAttribute("aria-pressed", String(index === i));
      });
    }

    // Conserver le temps restant de chaque scène en quittant l'écran.
    function rotation(element, count, duration, show) {
      let timer, start, index = 0, remaining = duration;
      function update() {
        const run = !document.hidden && !reduced.matches && !page.classList.contains("still")
          && element.classList.contains("active") && !element.classList.contains("paused")
          && !(element === takes && manual);
        if (!run && timer) {
          clearTimeout(timer);
          timer = null;
          remaining = Math.max(0, remaining - (performance.now() - start));
        } else if (run && !timer) {
          start = performance.now();
          timer = setTimeout(() => {
            timer = null;
            remaining = duration;
            index = (index + 1) % count;
            show(index);
            update();
          }, remaining);
        }
      }
      return update;
    }
    const rotateName = rotation(hero, names.length, 2400, showName);
    const rotateExample = rotation(takes, examples.length, 6800, showExample);
    function refresh() {
      control.hidden = reduced.matches;
      if (reduced.matches) showName(0);
      rotateName();
      rotateExample();
    }
    control.addEventListener("click", () => {
      const paused = page.classList.toggle("still");
      if (!paused) manual = false;
      control.title = paused ? "Reprendre les animations" : "Suspendre les animations";
      control.setAttribute("aria-label", control.title);
      refresh();
    });
    switcher.hidden = false;
    buttons.forEach((button, i) => button.addEventListener("click", () => {
      manual = true;
      showExample(i);
      refresh();
    }));
    document.addEventListener("visibilitychange", refresh);
    reduced.addEventListener("change", refresh);
    refresh();

    // Les chiffres restent du texte dans le HTML et pour les lecteurs d'écran.
    document.querySelectorAll(".stats li").forEach(item => {
      const value = item.firstChild;
      const number = document.createElement("span");
      number.className = "wheels";
      number.setAttribute("role", "img");
      number.setAttribute("aria-label", value.textContent);
      for (const char of value.textContent) {
        if (char === " ") number.append(" ");
        else {
          const column = document.createElement("span");
          column.className = "reel";
          column.setAttribute("aria-hidden", "true");
          for (let i = 0; i < 4; i++) {
            const digit = document.createElement("span");
            digit.textContent = (Number(char) + i) % 10;
            column.append(digit);
          }
          number.append(column);
        }
      }
      value.replaceWith(number);
    });

    document.querySelector(".summary .plans").classList.add("motion");
    const observer = new IntersectionObserver(entries => {
      for (const entry of entries) {
        if (entry.isIntersecting) entry.target.classList.add("active");
        entry.target.classList.toggle("paused", !entry.isIntersecting);
      }
      refresh();
    });
    document.querySelectorAll(".motion").forEach(element => observer.observe(element));
  }

  // Démonstration locale, sans écriture ni envoi.
  const simulation = document.querySelector(".simulation");
  if (simulation) {
    const choices = simulation.querySelector("fieldset");
    const result = simulation.querySelector("[role=status]");
    const button = simulation.querySelector("button");
    simulation.hidden = false;
    button.addEventListener("click", () => {
      if (choices.hidden) {
        choices.hidden = false;
        result.textContent = "";
        button.textContent = "Simuler l’envoi";
        choices.querySelector("input:checked").focus();
      } else {
        const minutes = choices.querySelector("input:checked").value;
        choices.hidden = true;
        result.textContent = `Dans l’appli de Léa · Course à pied ce soir, ${minutes} min. Séance reçue après ta confirmation.`;
        button.textContent = "Recommencer";
      }
    });
  }

  // Conserver l'invitation dans le parcours coach, sans la joindre au rendez-vous.
  const value = new URLSearchParams(location.search).get("invite");
  const invite = value && /^[A-Za-z0-9_-]{1,128}$/.test(value) ? value : null;
  if (invite) {
    document.querySelectorAll("a[data-essai],a[href^='/coachs/'],a[href^='/en/coaches/']").forEach(link => {
      const url = new URL(link.href);
      url.searchParams.set("invite", invite);
      link.href = url.href;
    });
  }

  const en = document.documentElement.lang === "en";
  // Entre minuit à Paris et la génération quotidienne, ne plus proposer l'offre expirée.
  const preview = location.hostname === "127.0.0.1" && new URLSearchParams(location.search).get("jour");
  const now = preview && /^\d{4}-\d{2}-\d{2}$/.test(preview) ? Date.parse(preview+"T12:00:00Z") : Date.now();
  const months = now >= Date.UTC(2027,0,31,23) ? 0 : now >= Date.UTC(2026,11,31,23) ? 1 : 2;
  if (!months && document.querySelector("[data-founder]")) {
    document.querySelectorAll("[data-founder]").forEach(node => node.remove());
    const prices = [];
    document.querySelectorAll(".plans li").forEach(plan => {
      const old = plan.querySelector("s");
      const price = old.textContent.split(" ")[0];
      prices.push(price.replace(",", "."));
      plan.querySelector("strong").firstChild.nodeValue = price;
      old.remove();
    });
    const schema = document.querySelector('script[type="application/ld+json"]');
    const graph = schema ? JSON.parse(schema.textContent) : [];
    const app = graph.find(item => item["@type"] === "SoftwareApplication");
    if (app) app.offers.forEach((offer, i) => {
      offer.price = prices[i];
      offer.name = offer.name.replace(" Fondateur", "");
      delete offer.eligibleRegion;
      delete offer.priceValidUntil;
    });
    if (schema) schema.textContent = JSON.stringify(graph);
  }
  const props = {founders:!!months, invite:!!invite};
  if (en) props.lang = "en";
  if (typeof window.track !== "function") return;
  if (page.classList.contains("home") || en) {
    window.track("coach_offer_view", {...props, months_left:months});
  }
  const guides = !en && document.querySelector(".journal");
  if (guides) window.track("coach_hub_view", {lang:"fr"});
  document.querySelectorAll("[data-essai]").forEach(link => {
    link.addEventListener("click", () => {
      if (guides) window.track("coach_cta_click", {place:link.dataset.essai === "bas" ? "end" : "hero", lang:"fr"});
      else window.track("coach_trial_click", {...props, place:link.dataset.essai});
    });
  });
})();
