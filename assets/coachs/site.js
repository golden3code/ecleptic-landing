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

  if ("IntersectionObserver" in window) {
    const observer = new IntersectionObserver(entries => {
      entries.forEach(entry => {
        if (entry.isIntersecting) entry.target.classList.add("active");
        entry.target.classList.toggle("paused", !entry.isIntersecting);
      });
    });
    document.querySelectorAll(".motion").forEach(element => observer.observe(element));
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
