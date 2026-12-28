/* Ecleptic Coach. Le contenu et les liens restent disponibles sans JavaScript. */
(() => {
  const page = document.body;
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

  const hero = document.querySelector(".home .hero");
  const dialogue = document.querySelector(".agrandissement");
  if (hero && "IntersectionObserver" in window) {
    const reduced = window.matchMedia("(prefers-reduced-motion: reduce)");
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
        const run = !document.hidden && !reduced.matches
          && element.classList.contains("active") && !element.classList.contains("paused")
          && !(element === takes && (manual || dialogue?.open));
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
      if (reduced.matches) showName(0);
      rotateName();
      rotateExample();
    }
    switcher.hidden = false;
    buttons.forEach((button, i) => button.addEventListener("click", () => {
      manual = true;
      showExample(i);
      refresh();
    }));
    document.addEventListener("visibilitychange", refresh);
    dialogue?.addEventListener("toggle", refresh);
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

    const observer = new IntersectionObserver(entries => {
      for (const entry of entries) {
        if (entry.isIntersecting) entry.target.classList.add("active");
        entry.target.classList.toggle("paused", !entry.isIntersecting);
      }
      refresh();
    });
    // La démo synchronise ses animations et sa progression dans demo.js.
    document.querySelectorAll(".motion:not(#demo)").forEach(element => observer.observe(element));
  }

  // Le cadenas de la page Tarifs ne se referme qu’une fois, à son entrée dans le champ.
  const serrure = document.querySelector(".fondateurs .art");
  if (serrure && "IntersectionObserver" in window) {
    const apparition = new IntersectionObserver(([entree]) => {
      if (!entree.isIntersecting) return;
      serrure.classList.add("active");
      apparition.disconnect();
    });
    apparition.observe(serrure);
  }

  // Le dialogue reprend exactement les lignes visibles du programme.
  if (dialogue && dialogue.showModal) {
    const cadre = dialogue.querySelector(".detail-ecran");
    for (const lien of document.querySelectorAll("[data-agrandir]")) {
      lien.addEventListener("click", event => {
        if (event.ctrlKey || event.metaKey || event.altKey || event.shiftKey) return;
        event.preventDefault();
        const apercu = lien.querySelector(".preview").cloneNode(true);
        apercu.querySelector("img").loading = "eager";
        cadre.replaceChildren(apercu);
        dialogue.showModal();
        cadre.scrollTo(0, 0);
      });
    }
    dialogue.addEventListener("click", event => {
      if (event.target === dialogue) dialogue.close();
    });
    dialogue.addEventListener("close", () => {
      if (!dialogue.open) cadre.replaceChildren();
    });
  }

  // Tarifs : « À l'année » est coché à chaque arrivée, retour arrière compris.
  // « Au mois » ne se retient pas : ni stockage, ni cookie, ni adresse.
  const periodes = document.querySelector(".periodes");
  if (periodes) {
    const radios = periodes.querySelectorAll("input");
    const montrer = () => {
      const periode = periodes.querySelector("input:checked").value;
      periodes.dataset.choix = periode;
      document.querySelectorAll("[data-periode]").forEach(bloc => {
        bloc.hidden = bloc.dataset.periode !== periode;
      });
    };
    const arriver = () => {
      radios[0].checked = true;
      montrer();
    };
    radios.forEach(radio => radio.addEventListener("change", montrer));
    // Le choix remplace la mention du prix au mois écrite pour la lecture sans script.
    document.querySelectorAll("[data-sans-script]").forEach(ligne => { ligne.hidden = true; });
    periodes.hidden = false;
    arriver();
    window.addEventListener("pageshow", event => {
      if (event.persisted) arriver();
    });
  }

  const lang = document.documentElement.lang.slice(0, 2);
  // Entre minuit à Paris et la génération quotidienne, ne plus proposer l'offre expirée.
  const preview = location.hostname === "127.0.0.1" && new URLSearchParams(location.search).get("jour");
  const now = preview && /^\d{4}-\d{2}-\d{2}$/.test(preview) ? Date.parse(preview+"T12:00:00Z") : Date.now();
  const months = now >= Date.UTC(2027,0,31,23) ? 0 : now >= Date.UTC(2026,11,31,23) ? 1 : 2;
  if (!months && (hero?.dataset.prixPublics || document.querySelector("[data-founder]"))) {
    document.querySelectorAll("[data-founder]").forEach(node => node.remove());
    const prices = hero?.dataset.prixPublics?.split(" ") || [];
    document.querySelectorAll(".plans li").forEach(plan => {
      // À l'année, le prix barré reste le prix public au mois : seule la grille au mois change.
      if (plan.closest('[data-periode="annee"]')) return;
      const old = plan.querySelector("s");
      const price = old.textContent.split(" ")[0];
      prices.push(price.replace(",", "."));
      plan.querySelector("strong").firstChild.nodeValue = price;
      old.remove();
    });
    const schema = document.querySelector('script[type="application/ld+json"]');
    const graph = schema ? JSON.parse(schema.textContent) : [];
    const app = graph.find(item => item["@type"] === "SoftwareApplication");
    if (app && app.offers.length === prices.length) app.offers.forEach((offer, i) => {
      offer.price = prices[i];
      if (offer.priceValidUntil) offer.name = offer.name.split(" ")[0];
      if (lang === "fr") delete offer.eligibleRegion;
      delete offer.priceValidUntil;
    });
    if (schema) schema.textContent = JSON.stringify(graph);
  }
  const essai = document.querySelector("[data-essai]");
  const props = {founders:!!months, invite:!!essai && new URL(essai.href).searchParams.has("invite")};
  if (lang !== "fr") props.lang = lang;
  if (typeof window.track !== "function") return;
  if (page.classList.contains("home")) {
    window.track("coach_offer_view", {...props, months_left:months});
  }
  const guides = lang !== "en" && document.querySelector(".journal");
  if (guides) window.track("coach_hub_view", {lang});
  document.querySelectorAll("[data-essai]").forEach(link => {
    link.addEventListener("click", () => {
      if (guides) window.track("coach_cta_click", {place:link.dataset.essai === "bas" ? "end" : "hero", lang});
      else window.track("coach_trial_click", {...props, place:link.dataset.essai});
    });
  });
})();
