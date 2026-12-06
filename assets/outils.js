/* Calculateurs gratuits d'ecleptic.health (/outils/, /en/tools/).
   Écrit à la main (pas généré). Tout se calcule dans le navigateur : aucune valeur
   saisie n'est envoyée ni gardée. PostHog ne reçoit que « tool_use » (outil, langue).
   Mêmes règles que l'app, publiées sur /methode/ :
   - métabolisme de repos Mifflin-St Jeor (+5 H, −161 F, −78 non précisé), facteurs 1,3 / 1,4 / 1,55 / 1,7 ;
   - écarts d'objectif −18 % / +12 % / +7 % / 0 ; protéines 2,2 ou 1,6 g/kg ; lipides 30 % (≥ 0,8 g/kg) ;
   - déficit plafonné à 1 % du poids par semaine, plancher max(repos, 1 200 F / 1 500 H ou non précisé),
     aucun déficit sous 18 ans ni sous un IMC de 18,5, −15 % au plus en dette de sommeil ;
   - eau : 35 ml/kg, × 0,95 dès 55 ans, +2,5 %/°C au-delà de 24 °C ressentis (+5 % si humide), +30 % au plus,
     bornes 1 à 4 L, arrondi au quart de litre (lib/waterGoal.ts) ;
   - FC max : connue, sinon Tanaka 208 − 0,7 × âge ; zones de 50 à 100 % (lib/coach/toolsRules.ts) ;
   - sommeil : besoin 9 h (14-17 ans), 8 h (18-64), 7 h 30 (65+), nombre de cycles entiers le plus proche. */
(function () {
  "use strict";
  var root = document.querySelector("[data-tool]");
  if (!root) return;
  var tool = root.getAttribute("data-tool");
  var lang = root.getAttribute("data-lang") === "en" ? "en" : "fr";
  var out = root.querySelector(".calc-out");
  var EN = lang === "en";
  function T(fr, en) { return EN ? en : fr; }
  var LOCALE = EN ? "en-US" : "fr-FR";

  /* ---------- Unités (pages anglaises seulement) ---------- */
  var unitSel = root.querySelector('[name="units"]');
  if (unitSel) {
    var nav = (navigator.language || "").toLowerCase();
    unitSel.value = nav === "en-us" || nav === "en-lr" || nav === "my" ? "imperial" : "metric";
  }
  function imperial() { return !!unitSel && unitSel.value === "imperial"; }
  function syncUnits() {
    var imp = imperial();
    Array.prototype.forEach.call(root.querySelectorAll(".u-metric"), function (el) { el.hidden = imp; });
    Array.prototype.forEach.call(root.querySelectorAll(".u-imperial"), function (el) { el.hidden = !imp; });
  }

  /* ---------- Lecture des champs ---------- */
  function field(name) { return root.querySelector('[name="' + name + '"]'); }
  function num(name) {
    var el = field(name);
    if (!el || el.value === "") return null;
    var v = parseFloat(String(el.value).replace(",", "."));
    return isFinite(v) ? v : null;
  }
  function val(name) { var el = field(name); return el ? el.value : null; }
  function checked(name) { var el = field(name); return !!(el && el.checked); }
  function weightKg() {
    if (imperial()) { var lb = num("weight_lb"); return lb === null ? null : lb * 0.45359237; }
    return num("weight");
  }
  function heightCm() {
    if (imperial()) {
      var ft = num("height_ft"), inch = num("height_in");
      if (ft === null && inch === null) return null;
      return ((ft || 0) * 12 + (inch || 0)) * 2.54;
    }
    return num("height");
  }

  /* ---------- Mise en forme ---------- */
  function fmt(n, d) {
    d = d || 0;
    return Number(n).toLocaleString(LOCALE, { minimumFractionDigits: d, maximumFractionDigits: d });
  }
  function r10(n) { return Math.round(n / 10) * 10; }
  function big(value, unit, caption) {
    return '<div class="res"><span class="big">' + value + '</span><span class="bigu">' + unit + "</span>" +
      (caption ? '<p class="cap">' + caption + "</p>" : "") + "</div>";
  }
  function table(head, rows, caption) {
    return '<div class="tablewrap"><table>' + (caption ? "<caption>" + caption + "</caption>" : "") +
      "<thead><tr>" + head.map(function (h, i) { return "<th" + (i ? ' class="n"' : "") + ">" + h + "</th>"; }).join("") + "</tr></thead><tbody>" +
      rows.map(function (r) {
        return "<tr" + (r.on ? ' class="on"' : "") + ">" + r.cells.map(function (c, i) { return "<td" + (i ? ' class="n"' : "") + ">" + c + "</td>"; }).join("") + "</tr>";
      }).join("") + "</tbody></table></div>";
  }
  function note(t) { return '<p class="note">' + t + "</p>"; }
  function warn(t) { return '<p class="warn">' + t + "</p>"; }
  function empty(t) { return '<p class="wait">' + t + "</p>"; }

  /* ---------- Règles communes (cibles de l'app) ---------- */
  var SEX_OFFSET = { male: 5, female: -161, unspecified: -78 };
  function restKcal(sex, age, w, h) { return 10 * w + 6.25 * h - 5 * age + (SEX_OFFSET[sex] !== undefined ? SEX_OFFSET[sex] : -78); }
  function profile() {
    var sex = val("sex") || "unspecified", age = num("age"), w = weightKg(), h = heightCm(), f = parseFloat(val("level") || "1.4");
    if (age === null || w === null || h === null) return { missing: true };
    if (age < 15 || age > 100 || w < 30 || w > 300 || h < 120 || h > 230) return { invalid: true };
    var rest = restKcal(sex, age, w, h);
    return { sex: sex, age: age, w: w, h: h, factor: f, rest: rest, tdee: rest * f, bmi: w / Math.pow(h / 100, 2) };
  }
  // Cible d'un objectif, avec les garde-fous publiés sur /methode/cibles.
  function target(p, pct, sleepDebt) {
    var kcal = p.tdee * (1 + pct), notes = [];
    if (pct < 0) {
      if (p.age < 18) { notes.push(T("Moins de 18 ans : aucun déficit. Un corps en croissance n'a pas à être mis au régime.", "Under 18: no deficit. A growing body should not be put on a diet.")); return { kcal: p.tdee, deficit: 0, notes: notes, blocked: true }; }
      if (p.bmi < 18.5) { notes.push(T("IMC sous 18,5 : aucun déficit. Maigrir n'a pas de sens quand ta corpulence est déjà sous la zone normale.", "BMI under 18.5: no deficit. Losing weight makes no sense when you are already below the normal range.")); return { kcal: p.tdee, deficit: 0, notes: notes, blocked: true }; }
      if (sleepDebt && pct < -0.15) { pct = -0.15; kcal = p.tdee * (1 + pct); notes.push(T("Manque de sommeil : déficit limité à −15 %.", "Short on sleep: deficit limited to −15%.")); }
      var maxDef = p.w * 0.01 * 7700 / 7; // 1 % du poids par semaine
      if (p.tdee - kcal > maxDef) { kcal = p.tdee - maxDef; notes.push(T("Déficit plafonné à une perte de 1 % de ton poids par semaine.", "Deficit capped at losing 1% of your weight per week.")); }
      var floor = Math.max(p.rest, p.sex === "female" ? 1200 : 1500);
      if (kcal < floor) { kcal = floor; notes.push(T("Plancher atteint : jamais sous ton métabolisme de repos ni sous " + (p.sex === "female" ? "1 200" : "1 500") + " kcal.", "Floor reached: never below your resting metabolism or " + (p.sex === "female" ? "1,200" : "1,500") + " kcal.")); }
    }
    return { kcal: kcal, deficit: Math.max(0, p.tdee - kcal), notes: notes };
  }
  function macros(kcal, w, perKg) {
    var prot = perKg * w, fat = Math.max(0.3 * kcal / 9, 0.8 * w), carbs = Math.max(0, (kcal - prot * 4 - fat * 9) / 4);
    return { prot: Math.round(prot), fat: Math.round(fat), carbs: Math.round(carbs) };
  }
  function g(n) { return fmt(n) + "&nbsp;g"; }
  function kc(n) { return fmt(r10(n)) + "&nbsp;kcal"; }
  function missingMsg() { return empty(T("Remplis les champs pour voir ton résultat.", "Fill in the fields to see your result.")); }
  function invalidMsg() { return warn(T("Vérifie tes valeurs : âge de 15 à 100 ans, poids de 30 à 300 kg, taille de 120 à 230 cm.", "Check your values: age 15 to 100, weight 66 to 660 lb (30 to 300 kg), height 4 ft to 7 ft 6 in (120 to 230 cm).")); }

  /* ---------- 1. Calories par jour ---------- */
  function calories() {
    var p = profile();
    if (p.missing) return missingMsg();
    if (p.invalid) return invalidMsg();
    var goals = [
      { n: T("Perte de poids (−18 %)", "Weight loss (−18%)"), pct: -0.18, kg: 2.2 },
      { n: T("Maintien, cardio, endurance", "Maintenance, cardio, endurance"), pct: 0, kg: 1.6 },
      { n: T("Force (+7 %)", "Strength (+7%)"), pct: 0.07, kg: 2.2 },
      { n: T("Prise de masse (+12 %)", "Muscle gain (+12%)"), pct: 0.12, kg: 2.2 }
    ];
    var notes = [];
    var rows = goals.map(function (go) {
      var t = target(p, go.pct, false); notes = notes.concat(t.notes);
      var m = macros(t.kcal, p.w, go.kg);
      return { cells: [go.n, kc(t.kcal), g(m.prot), g(m.fat), g(m.carbs)] };
    });
    var html = big("≈ " + fmt(r10(p.tdee)), T("kcal par jour", "kcal a day"),
      T("Ta dépense de départ. Métabolisme de repos : ", "Your starting expenditure. Resting metabolism: ") + kc(p.rest) + ".");
    html += table([T("Objectif", "Goal"), T("Calories", "Calories"), T("Protéines", "Protein"), T("Lipides", "Fat"), T("Glucides", "Carbs")], rows,
      T("Cibles calculées avec les règles de l'app Ecleptic, sources en bas de page.", "Targets computed with the Ecleptic app's rules, sources below."));
    notes.filter(function (x, i) { return notes.indexOf(x) === i; }).forEach(function (n) { html += note(n); });
    html += note(T("Une formule donne un ordre de grandeur : chez une personne donnée, l'écart peut dépasser plusieurs centaines de kilocalories. Suis ton poids deux à trois semaines pour le vérifier.", "A formula gives a ballpark: for one person, the error can exceed several hundred calories. Track your weight for two to three weeks to check it."));
    return html;
  }

  /* ---------- 2. Déficit calorique ---------- */
  function deficit() {
    var p = profile();
    if (p.missing) return missingMsg();
    if (p.invalid) return invalidMsg();
    var t = target(p, -0.18, checked("sleep"));
    var html = "";
    if (t.blocked) {
      html += big(fmt(r10(p.tdee)), T("kcal par jour", "kcal a day"), T("Ta dépense estimée : ici, la cible reste au maintien.", "Your estimated expenditure: here, the target stays at maintenance."));
      t.notes.forEach(function (n) { html += warn(n); });
      return html;
    }
    var perWeek = t.deficit * 7 / 7700, m = macros(t.kcal, p.w, 2.2);
    html += big(fmt(r10(t.kcal)), T("kcal par jour", "kcal a day"),
      T("Ta cible pour perdre du poids, soit un déficit de ", "Your weight-loss target, a deficit of ") + kc(t.deficit) + T(" sous ta dépense estimée (", " below your estimated expenditure (") + kc(p.tdee) + ").");
    var lossTxt = EN && imperial() ? fmt(perWeek / 0.45359237, 1) + "&nbsp;lb" : fmt(perWeek, 2) + "&nbsp;kg";
    var rows = [
      { cells: [T("Perte estimée par semaine", "Estimated loss per week"), lossTxt + " (" + fmt(perWeek / p.w * 100, 1) + "&nbsp;%)"] },
      { cells: [T("Protéines (2,2 g/kg)", "Protein (2.2 g/kg)"), g(m.prot)] },
      { cells: [T("Lipides (30 %, au moins 0,8 g/kg)", "Fat (30%, at least 0.8 g/kg)"), g(m.fat)] },
      { cells: [T("Glucides (le reste)", "Carbs (the rest)"), g(m.carbs)] }
    ];
    var goalW = EN && imperial() ? (num("goal_lb") !== null ? num("goal_lb") * 0.45359237 : null) : num("goal");
    if (goalW !== null && goalW > 0 && goalW < p.w && perWeek > 0) {
      var weeks = (p.w - goalW) / perWeek;
      rows.push({ cells: [T("Temps pour atteindre ton objectif, au mieux", "Time to reach your goal, at best"), T("environ ", "about ") + fmt(Math.ceil(weeks)) + T(" semaines", " weeks")] });
      if (goalW / Math.pow(p.h / 100, 2) < 18.5) t.notes.push(T("Ton objectif te placerait sous un IMC de 18,5 : parles-en à un médecin.", "Your goal would put you under a BMI of 18.5: talk to a doctor."));
    }
    html += table([T("Repère", "Item"), T("Valeur", "Value")], rows);
    t.notes.forEach(function (n) { html += note(n); });
    html += note(T("La perte réelle ralentit avec le temps : ta dépense baisse avec ton poids. Recalcule toutes les quatre semaines.", "Real loss slows over time: your expenditure drops with your weight. Recalculate every four weeks."));
    return html;
  }

  /* ---------- 3. Protéines ---------- */
  function proteines() {
    var w = weightKg(), perKg = parseFloat(val("goal") || "1.6"), meals = parseInt(val("meals") || "3", 10);
    if (w === null) return missingMsg();
    if (w < 30 || w > 300) return warn(T("Vérifie ton poids : de 30 à 300 kg.", "Check your weight: 66 to 660 lb (30 to 300 kg)."));
    var day = perKg * w;
    var html = big(fmt(Math.round(day)), T("g de protéines par jour", "g of protein a day"),
      T("Soit environ ", "That's about ") + g(Math.round(day / meals)) + T(" à chacun de tes ", " at each of your ") + meals + T(" repas.", " meals."));
    html += table([T("Repère", "Benchmark"), T("Par kilo", "Per kg"), T("Pour toi", "For you")], [
      { cells: [T("Ton objectif", "Your goal"), fmt(perKg, 1) + "&nbsp;g", g(Math.round(day))], on: true },
      { cells: [T("Fourchette pour les sportifs (ISSN)", "Range for active people (ISSN)"), T("1,4 – 2,0&nbsp;g", "1.4 – 2.0&nbsp;g"),g(Math.round(1.4 * w)) + " – " + g(Math.round(2.0 * w))] },
      { cells: [T("Apport de référence de la population (EFSA)", "Population reference intake (EFSA)"), EN ? "0.83&nbsp;g" : "0,83&nbsp;g", g(Math.round(0.83 * w))] }
    ]);
    html += note(T("Calculé sur ton poids actuel, comme dans l'app. Avec beaucoup de poids à perdre, ou en cas de maladie rénale, demande un avis médical.", "Based on your current weight, as in the app. If you have a lot of weight to lose, or kidney disease, ask a doctor."));
    return html;
  }

  /* ---------- 4. Cycles de sommeil ---------- */
  function hm(mins) { mins = ((mins % 1440) + 1440) % 1440; return [Math.floor(mins / 60), mins % 60]; }
  function clock(mins) {
    var t = hm(mins), h = t[0], m = t[1];
    if (!EN) return h + "&nbsp;h&nbsp;" + (m < 10 ? "0" : "") + m;
    var ap = h < 12 ? "am" : "pm", h12 = h % 12 === 0 ? 12 : h % 12;
    return h12 + ":" + (m < 10 ? "0" : "") + m + "&nbsp;" + ap;
  }
  function dur(mins) {
    var h = Math.floor(mins / 60), m = Math.round(mins % 60);
    return EN ? h + "&nbsp;h" + (m ? "&nbsp;" + m + "&nbsp;min" : "") : h + "&nbsp;h" + (m ? "&nbsp;" + (m < 10 ? "0" : "") + m : "");
  }
  function sommeil() {
    var mode = val("mode") || "wake", cyc = num("cycle") || 90, lat = num("latency");
    if (lat === null) lat = 15;
    if (cyc < 60 || cyc > 120 || lat < 0 || lat > 90) return warn(T("Vérifie tes valeurs : cycle de 60 à 120 min, endormissement de 0 à 90 min.", "Check your values: cycle 60 to 120 min, time to fall asleep 0 to 90 min."));
    var need = { teen: 540, adult: 480, senior: 450 }[val("agegroup") || "adult"];
    var best = Math.max(1, Math.round(need / cyc));
    var ref;
    if (mode === "now") { var d = new Date(); ref = d.getHours() * 60 + d.getMinutes(); }
    else {
      var tv = val("time");
      if (!tv || !/^\d{1,2}:\d{2}/.test(tv)) return missingMsg();
      ref = parseInt(tv.split(":")[0], 10) * 60 + parseInt(tv.split(":")[1], 10);
    }
    var counts = [best + 1, best, best - 1, best - 2].filter(function (c) { return c >= 3; });
    var rows = counts.map(function (c) {
      var sleep = c * cyc, t = mode === "wake" ? ref - sleep - lat : ref + lat + sleep;
      return { cells: [clock(t), c + " " + T("cycles", "cycles"), dur(sleep) + (c === best ? " &nbsp;<span class=\"tag\">" + T("ton besoin", "your need") + "</span>" : "")], on: c === best };
    });
    var bestRow = rows[counts.indexOf(best)];
    var head = mode === "wake" ? T("Couche-toi à", "Go to bed at") : T("Réveille-toi à", "Wake up at");
    var html = big(bestRow.cells[0], "", mode === "wake"
      ? T("Pour te lever à ", "To get up at ") + clock(ref) + T(" après ", " after ") + best + T(" cycles complets, endormissement compris (", " full cycles, including time to fall asleep (") + lat + " min)."
      : T("Pour te lever en fin de cycle après ", "To wake at the end of a cycle after ") + best + T(" cycles, si tu te couches à ", " cycles, if you go to bed at ") + clock(ref) + ".");
    html += table([head, T("Cycles", "Cycles"), T("Sommeil", "Sleep")], rows,
      T("Repère de besoin : National Sleep Foundation, milieu de la fourchette de ton âge (", "Need benchmark: National Sleep Foundation, middle of the range for your age (") + dur(need) + ").");
    return html;
  }

  /* ---------- 5. Zones cardio ---------- */
  function zones() {
    var age = num("age"), known = num("hrmax");
    if (known !== null && (known < 120 || known > 230)) return warn(T("FC max connue : entre 120 et 230 bpm.", "Known max heart rate: between 120 and 230 bpm."));
    if (known === null && age === null) return missingMsg();
    if (known === null && (age < 10 || age > 100)) return warn(T("Âge : de 10 à 100 ans.", "Age: 10 to 100."));
    var max = known !== null ? Math.round(known) : Math.round(208 - 0.7 * age);
    var names = EN ? ["Active recovery", "Endurance (zone 2)", "Tempo", "Threshold", "VO₂max"]
      : ["Récupération active", "Endurance fondamentale (zone 2)", "Tempo", "Seuil", "VO₂max"];
    var rows = [50, 60, 70, 80, 90].map(function (pc, i) {
      return { cells: ["<b>Z" + (i + 1) + "</b> " + names[i], pc + "–" + (pc + 10) + "&nbsp;%", Math.round(pc / 100 * max) + "–" + Math.round((pc + 10) / 100 * max) + "&nbsp;bpm"], on: i === 1 };
    });
    var html = big(fmt(max), T("bpm, ta FC max", "bpm, your max heart rate"),
      known !== null ? T("La valeur que tu as mesurée.", "The value you measured.")
        : T("Estimée par la formule de Tanaka : 208 − 0,7 × ", "Estimated with the Tanaka formula: 208 − 0.7 × ") + fmt(age) + T(" ans.", "."));
    html += table([T("Zone", "Zone"), T("% FC max", "% of max"), T("Fréquence", "Heart rate")], rows);
    if (known === null) html += note(T("Une formule peut se tromper de 10 battements ou plus. Si ta montre a déjà relevé ta FC max sur un effort maximal, saisis-la.", "A formula can be off by 10 beats or more. If your watch has recorded your max during an all-out effort, enter it."));
    return html;
  }

  /* ---------- 6. VO2max ---------- */
  // Registre FRIEND, tapis (Kaminsky et al., Mayo Clin Proc 2015, tableau 2) : centiles 10, 25, 50, 75, 90.
  var FRIEND = {
    male: [[32.1, 40.1, 48.0, 55.2, 61.8], [30.2, 35.9, 42.4, 49.2, 56.5], [26.8, 31.9, 37.8, 45.0, 52.1], [22.8, 27.1, 32.6, 39.7, 45.6], [19.8, 23.7, 28.2, 34.5, 40.3], [17.1, 20.4, 24.4, 30.4, 36.6]],
    female: [[23.9, 30.5, 37.6, 44.7, 51.3], [20.9, 25.3, 30.2, 36.1, 41.4], [18.8, 22.1, 26.7, 32.4, 38.4], [17.3, 19.9, 23.4, 27.6, 32.0], [14.6, 17.2, 20.0, 23.8, 27.0], [13.6, 15.6, 18.3, 20.8, 23.1]]
  };
  function vo2max() {
    var method = val("method") || "cooper", v = null, how = "";
    var age = num("age"), sex = val("sex") || "unspecified";
    if (method === "cooper") {
      var d = imperial() ? (num("distance_mi") !== null ? num("distance_mi") * 1609.344 : null) : num("distance");
      if (d === null) return missingMsg();
      if (d < 800 || d > 5000) return warn(T("Distance en 12 minutes : entre 800 et 5 000 m.", "12-minute distance: between 0.5 and 3.1 miles (800 to 5,000 m)."));
      v = (d - 504.9) / 44.73;
      how = T("Test de Cooper : (distance − 504,9) ÷ 44,73.", "Cooper test: (distance in m − 504.9) ÷ 44.73.");
    } else {
      var rest = num("hrrest"), mx = num("hrmax");
      if (rest === null || (mx === null && age === null)) return missingMsg();
      if (rest < 30 || rest > 110) return warn(T("FC au repos : entre 30 et 110 bpm.", "Resting heart rate: between 30 and 110 bpm."));
      if (mx === null) mx = Math.round(208 - 0.7 * age);
      if (mx < 120 || mx > 230) return warn(T("FC max : entre 120 et 230 bpm.", "Max heart rate: between 120 and 230 bpm."));
      v = 15.3 * mx / rest;
      how = T("Méthode du rapport des fréquences (Uth) : 15,3 × ", "Heart rate ratio method (Uth): 15.3 × ") + mx + " ÷ " + rest + ".";
    }
    if (v < 10 || v > 90) return warn(T("Résultat hors des valeurs plausibles : vérifie ta saisie.", "Result outside plausible values: check your inputs."));
    v = Math.round(v * 10) / 10; // la comparaison porte sur la valeur affichée
    var html = big(fmt(v, 1), "ml/kg/min", how);
    if (age !== null && age >= 20 && age < 80 && FRIEND[sex]) {
      var i = Math.floor((age - 20) / 10), p = FRIEND[sex][i], lo = 20 + i * 10;
      var band = v < p[0] ? T("sous le 10e centile", "below the 10th percentile")
        : v < p[1] ? T("entre le 10e et le 25e centile", "between the 10th and 25th percentiles")
        : v < p[2] ? T("entre le 25e centile et la médiane", "between the 25th percentile and the median")
        : v < p[3] ? T("entre la médiane et le 75e centile", "between the median and the 75th percentile")
        : v < p[4] ? T("entre le 75e et le 90e centile", "between the 75th and 90th percentiles")
        : T("au-dessus du 90e centile", "above the 90th percentile");
      var who = (sex === "male" ? T("hommes", "men") : T("femmes", "women")) + T(" de ", " aged ") + lo + T(" à ", "–") + (lo + 9) + T(" ans", "");
      html += note(T("Face aux ", "Compared with ") + who + T(" du registre FRIEND : ", " in the FRIEND registry: ") + "<b>" + band + "</b>" + T(" (médiane ", " (median ") + fmt(p[2], 1) + ").");
      html += table([T("Centile", "Percentile"), "10", "25", "50", "75", "90"], [{ cells: ["ml/kg/min"].concat(p.map(function (x) { return fmt(x, 1); })) }],
        T("Registre FRIEND (États-Unis), VO₂max mesurée sur tapis, ", "FRIEND registry (US), VO₂max measured on a treadmill, ") + who + ".");
    } else if (sex === "unspecified" || !FRIEND[sex]) {
      html += note(T("Indique ton sexe et ton âge (20 à 79 ans) pour te situer face aux valeurs de référence.", "Enter your sex and age (20 to 79) to compare with reference values."));
    }
    html += note(T("Une estimation de terrain : l'écart avec une mesure en laboratoire peut atteindre plusieurs ml/kg/min.", "A field estimate: the gap with a lab measurement can reach several ml/kg/min."));
    return html;
  }

  /* ---------- 7. Eau ---------- */
  function eau() {
    var w = weightKg(), age = num("age"), temp = imperial() ? (num("temp_f") !== null ? (num("temp_f") - 32) * 5 / 9 : null) : num("temp"), hours = num("sport");
    if (w === null) return missingMsg();
    if (w < 30 || w > 300) return warn(T("Vérifie ton poids : de 30 à 300 kg.", "Check your weight: 66 to 660 lb (30 to 300 kg)."));
    var ml = w * 35, lines = [T("Base : 35 ml par kilo, soit ", "Base: 35 ml per kilo, so ") + fmt(w * 35 / 1000, 2) + "&nbsp;L"];
    if (age !== null && age >= 55) { ml *= 0.95; lines.push(T("Dès 55 ans : −5 %.", "From 55: −5%.")); }
    if (temp !== null) {
      var heat = Math.max(0, (temp - 24) * 0.025);
      if (checked("humid")) heat += 0.05;
      heat = Math.min(0.3, heat);
      if (heat > 0) { ml *= 1 + heat; lines.push(T("Chaleur : +", "Heat: +") + fmt(heat * 100) + "&nbsp;%."); }
    }
    var L = Math.round(Math.min(4, Math.max(1, ml / 1000)) / 0.25) * 0.25;
    var unit = T("L à boire par jour", "L to drink a day");
    var cap = lines.join(" ");
    if (EN && imperial()) cap += " ≈ " + fmt(L * 33.814) + " fl oz.";
    var html = big(fmt(L, 2).replace(/[,.]00$/, "").replace(/([,.]\d)0$/, "$1"), unit, cap);
    if (hours !== null && hours > 0) {
      html += note(T("Pour tes ", "For your ") + fmt(hours, 1).replace(/[,.]0$/, "") + T(" h de sport : ajoute environ ", " h of exercise: add about ") + fmt(0.4 * hours, 1) + T(" à ", " to ") + fmt(0.8 * hours, 1) + T(" L, à boire pendant et après l'effort.", " L, to drink during and after.") );
    }
    html += note(T("Ta soif et la couleur de tes urines restent les meilleurs repères au quotidien. En cas d'insuffisance cardiaque ou rénale, suis l'avis de ton médecin.", "Thirst and urine colour remain the best everyday guides. With heart or kidney failure, follow your doctor's advice."));
    return html;
  }

  var TOOLS = { calories: calories, deficit: deficit, proteines: proteines, sommeil: sommeil, zones: zones, vo2max: vo2max, eau: eau };
  var tracked = false;

  /* Champs qui n'apparaissent que pour un mode (data-show="mode:wake bed", etc.). */
  function syncModes() {
    Array.prototype.forEach.call(root.querySelectorAll("[data-show]"), function (el) {
      var s = el.getAttribute("data-show").split(":"), v = val(s[0]);
      el.hidden = s[1].split(" ").indexOf(v) < 0;
    });
  }
  function update() {
    syncUnits();
    syncModes();
    var f = TOOLS[tool];
    if (!f || !out) return;
    var html = f();
    out.innerHTML = html;
    if (!tracked && html.indexOf('class="res"') >= 0 && typeof window.track === "function") {
      tracked = true;
      window.track("tool_use", { tool: tool, lang: lang });
    }
  }
  root.addEventListener("input", update);
  root.addEventListener("change", update);
  var form = root.querySelector("form");
  if (form) form.addEventListener("submit", function (e) { e.preventDefault(); update(); });
  update();
})();
