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
   - sommeil : besoin 9 h (14-17 ans), 8 h (18-64), 7 h 30 (65+), nombre de cycles entiers le plus proche.
   Âge biologique : modèle PUBLIC (âge de forme = âge dont la médiane FRIEND égale ta VO2max),
   jamais les références ni les facteurs de l'app (règle « chiffres publics »).
   Style des résultats (règle du user, 06/12) : chiffre fin, libellés en capitales, lignes fines,
   jauge de dix traits, aucun cadre ; un seul lien sous l'outil, vers le téléchargement. */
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

  /* ---------- Mise en forme (lignes fines, jauge de traits) ---------- */
  function fmt(n, d) {
    d = d || 0;
    return Number(n).toLocaleString(LOCALE, { minimumFractionDigits: d, maximumFractionDigits: d });
  }
  function fmt1(n) { return fmt(n, 1).replace(/[,.]0$/, ""); }
  function r10(n) { return Math.round(n / 10) * 10; }
  function res(label, value, unit, sub) {
    return '<div class="res"><span class="rl">' + label + '</span><div class="rv"><span class="big">' + value + "</span>" +
      (unit ? '<span class="bigu">' + unit + "</span>" : "") + "</div>" + (sub ? '<p class="cap">' + sub + "</p>" : "") + "</div>";
  }
  function lines(rows) {
    return '<div class="lines">' + rows.map(function (r) {
      return '<div class="ln' + (r.on ? " on" : "") + '"><span class="k">' + r.k + '</span><span class="v">' + r.v + "</span></div>" +
        (r.sub ? '<div class="lsub">' + r.sub + "</div>" : "");
    }).join("") + "</div>";
  }
  function ticks(label, filled, value) {
    var t = "";
    for (var i = 0; i < 10; i++) t += '<i class="' + (i < filled ? "on" : "") + '"></i>';
    return '<div class="ticks"><span class="k">' + label + '</span><span class="tk" aria-hidden="true">' + t + '</span><span class="v">' + value + "</span></div>";
  }
  function note(t) { return '<p class="note">' + t + "</p>"; }
  function warn(t) { return '<p class="warn">' + t + "</p>"; }
  function empty(t) { return '<p class="wait">' + t + "</p>"; }
  function g(n) { return fmt(n) + "&nbsp;g"; }
  function kc(n) { return fmt(r10(n)) + "&nbsp;kcal"; }
  function missingMsg() { return empty(T("Remplis les champs : le résultat s'affiche ici.", "Fill in the fields: your result appears here.")); }
  function invalidMsg() { return warn(T("Vérifie tes valeurs : âge de 15 à 100 ans, poids de 30 à 300 kg, taille de 120 à 230 cm.", "Check your values: age 15 to 100, weight 66 to 660 lb (30 to 300 kg), height 4 ft to 7 ft 6 in (120 to 230 cm).")); }
  function uniq(a) { return a.filter(function (x, i) { return a.indexOf(x) === i; }); }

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
  function macroLine(m) {
    return g(m.prot) + T(" protéines", " protein") + " &nbsp;·&nbsp; " + g(m.fat) + T(" lipides", " fat") + " &nbsp;·&nbsp; " + g(m.carbs) + T(" glucides", " carbs");
  }

  /* ---------- 1. Calories par jour ---------- */
  function calories() {
    var p = profile();
    if (p.missing) return missingMsg();
    if (p.invalid) return invalidMsg();
    var goals = [
      { n: T("Perte de poids", "Weight loss"), pct: -0.18, kg: 2.2 },
      { n: T("Maintien, cardio, endurance", "Maintenance, cardio, endurance"), pct: 0, kg: 1.6 },
      { n: T("Force", "Strength"), pct: 0.07, kg: 2.2 },
      { n: T("Prise de masse", "Muscle gain"), pct: 0.12, kg: 2.2 }
    ];
    var notes = [];
    var rows = goals.map(function (go) {
      var t = target(p, go.pct, false); notes = notes.concat(t.notes);
      return { k: go.n, v: kc(t.kcal), sub: macroLine(macros(t.kcal, p.w, go.kg)) };
    });
    var html = res(T("Dépense par jour", "Daily expenditure"), "≈&nbsp;" + fmt(r10(p.tdee)), "kcal",
      T("Métabolisme de repos : ", "Resting metabolism: ") + kc(p.rest) + ".");
    html += lines(rows);
    uniq(notes).forEach(function (n) { html += note(n); });
    html += note(T("Une formule donne un ordre de grandeur : vérifie-le en suivant ton poids deux à trois semaines.", "A formula gives a ballpark: check it by tracking your weight for two to three weeks."));
    return html;
  }

  /* ---------- 2. Déficit calorique ---------- */
  function deficit() {
    var p = profile();
    if (p.missing) return missingMsg();
    if (p.invalid) return invalidMsg();
    var t = target(p, -0.18, checked("sleep"));
    if (t.blocked) {
      var hb = res(T("Cible", "Target"), fmt(r10(p.tdee)), T("kcal par jour", "kcal a day"), T("Ta dépense estimée : ici, la cible reste au maintien.", "Your estimated expenditure: here, the target stays at maintenance."));
      t.notes.forEach(function (n) { hb += warn(n); });
      return hb;
    }
    var perWeek = t.deficit * 7 / 7700, m = macros(t.kcal, p.w, 2.2);
    var lossTxt = EN && imperial() ? fmt(perWeek / 0.45359237, 1) + "&nbsp;lb" : fmt(perWeek, 2) + "&nbsp;kg";
    var html = res(T("Cible pour maigrir", "Weight-loss target"), fmt(r10(t.kcal)), T("kcal par jour", "kcal a day"),
      T("Soit ", "That's ") + kc(t.deficit) + T(" sous ta dépense estimée de ", " below your estimated expenditure of ") + kc(p.tdee) + ".");
    var rows = [
      { k: T("Perte estimée par semaine", "Estimated loss per week"), v: lossTxt + " &nbsp;·&nbsp; " + fmt(perWeek / p.w * 100, 1) + "&nbsp;%" },
      { k: T("Protéines, 2,2 g/kg", "Protein, 2.2 g/kg"), v: g(m.prot) },
      { k: T("Lipides, 30 %", "Fat, 30%"), v: g(m.fat) },
      { k: T("Glucides, le reste", "Carbs, the rest"), v: g(m.carbs) }
    ];
    var goalW = EN && imperial() ? (num("goal_lb") !== null ? num("goal_lb") * 0.45359237 : null) : num("goal");
    if (goalW !== null && goalW > 0 && goalW < p.w && perWeek > 0) {
      rows.push({ k: T("Objectif atteint, au mieux", "Goal reached, at best"), v: T("≈&nbsp;", "≈&nbsp;") + fmt(Math.ceil((p.w - goalW) / perWeek)) + T("&nbsp;semaines", "&nbsp;weeks") });
      if (goalW / Math.pow(p.h / 100, 2) < 18.5) t.notes.push(T("Ton objectif te placerait sous un IMC de 18,5 : parles-en à un médecin.", "Your goal would put you under a BMI of 18.5: talk to a doctor."));
    }
    html += lines(rows);
    t.notes.forEach(function (n) { html += note(n); });
    html += note(T("La perte ralentit avec le temps, ta dépense baissant avec ton poids : recalcule toutes les quatre semaines.", "Loss slows over time as your expenditure drops with your weight: recalculate every four weeks."));
    return html;
  }

  /* ---------- 3. Protéines ---------- */
  function proteines() {
    var w = weightKg(), perKg = parseFloat(val("goal") || "1.6"), meals = parseInt(val("meals") || "3", 10);
    if (w === null) return missingMsg();
    if (w < 30 || w > 300) return warn(T("Vérifie ton poids : de 30 à 300 kg.", "Check your weight: 66 to 660 lb (30 to 300 kg)."));
    var day = perKg * w;
    var html = res(T("Protéines par jour", "Protein a day"), fmt(Math.round(day)), "g",
      T("Soit environ ", "About ") + g(Math.round(day / meals)) + T(" à chacun de tes ", " at each of your ") + meals + T(" repas.", " meals."));
    html += lines([
      { k: T("Ton objectif, ", "Your goal, ") + fmt1(perKg) + "&nbsp;g/kg", v: g(Math.round(day)), on: true },
      { k: T("Sportifs (ISSN), ", "Active people (ISSN), ") + T("1,4 à 2,0", "1.4 to 2.0") + "&nbsp;g/kg", v: fmt(Math.round(1.4 * w)) + "–" + g(Math.round(2.0 * w)) },
      { k: T("Repère de la population (EFSA), ", "Population reference (EFSA), ") + T("0,83", "0.83") + "&nbsp;g/kg", v: g(Math.round(0.83 * w)) }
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
    function at(c) { return mode === "wake" ? ref - c * cyc - lat : ref + lat + c * cyc; }
    var html = res(mode === "wake" ? T("Couche-toi à", "Go to bed at") : T("Réveille-toi à", "Wake up at"), clock(at(best)), "",
      best + T(" cycles complets, ", " full cycles, ") + dur(best * cyc) + T(" de sommeil, endormissement de ", " of sleep, including ") + lat + T(" min compris.", " min to fall asleep."));
    html += lines(counts.map(function (c) {
      return { k: c + " " + T("cycles", "cycles") + " &nbsp;·&nbsp; " + dur(c * cyc) + (c === best ? ' &nbsp;<span class="tag">' + T("ton besoin", "your need") + "</span>" : ""), v: clock(at(c)), on: c === best };
    }));
    html += note(T("Besoin de référence : milieu de la fourchette de la National Sleep Foundation pour ton âge, soit ", "Reference need: middle of the National Sleep Foundation range for your age, so ") + dur(need) + ".");
    return html;
  }

  /* ---------- 5. Zones cardio ---------- */
  function zones() {
    var age = num("age"), known = num("hrmax");
    if (known !== null && (known < 120 || known > 230)) return warn(T("FC max connue : entre 120 et 230 bpm.", "Known max heart rate: between 120 and 230 bpm."));
    if (known === null && age === null) return missingMsg();
    if (known === null && (age < 10 || age > 100)) return warn(T("Âge : de 10 à 100 ans.", "Age: 10 to 100."));
    var max = known !== null ? Math.round(known) : Math.round(208 - 0.7 * age);
    var names = EN ? ["Active recovery", "Endurance, zone 2", "Tempo", "Threshold", "VO₂max"]
      : ["Récupération active", "Endurance, zone 2", "Tempo", "Seuil", "VO₂max"];
    var html = res(T("FC max", "Max heart rate"), fmt(max), "bpm",
      known !== null ? T("La valeur que tu as mesurée.", "The value you measured.")
        : T("Estimée par la formule de Tanaka : 208 − 0,7 × ", "Estimated with the Tanaka formula: 208 − 0.7 × ") + fmt(age) + T(" ans.", "."));
    html += lines([50, 60, 70, 80, 90].map(function (pc, i) {
      return { k: "Z" + (i + 1) + " &nbsp;·&nbsp; " + names[i] + " &nbsp;·&nbsp; " + pc + "–" + (pc + 10) + "&nbsp;%", v: Math.round(pc / 100 * max) + "–" + Math.round((pc + 10) / 100 * max) + "&nbsp;bpm", on: i === 1 };
    }));
    if (known === null) html += note(T("Une formule peut se tromper de 10 battements ou plus : si ta montre a relevé ta FC max sur un effort à fond, saisis-la.", "A formula can be off by 10 beats or more: if your watch has recorded your max during an all-out effort, enter it."));
    return html;
  }

  /* ---------- VO2max : saisie commune (VO2max et âge biologique) ---------- */
  function readVo2(age) {
    var method = val("method") || "cooper";
    if (method === "known") {
      var k = num("vo2");
      if (k === null) return { missing: true };
      return { v: k, how: T("La valeur que tu as saisie.", "The value you entered.") };
    }
    if (method === "cooper") {
      var d = imperial() ? (num("distance_mi") !== null ? num("distance_mi") * 1609.344 : null) : num("distance");
      if (d === null) return { missing: true };
      if (d < 800 || d > 5000) return { err: T("Distance en 12 minutes : entre 800 et 5 000 m.", "12-minute distance: between 0.5 and 3.1 miles (800 to 5,000 m).") };
      return { v: (d - 504.9) / 44.73, how: T("Test de Cooper : (distance − 504,9) ÷ 44,73.", "Cooper test: (distance in m − 504.9) ÷ 44.73.") };
    }
    var rest = num("hrrest"), mx = num("hrmax");
    if (rest === null || (mx === null && age === null)) return { missing: true };
    if (rest < 30 || rest > 110) return { err: T("FC au repos : entre 30 et 110 bpm.", "Resting heart rate: between 30 and 110 bpm.") };
    if (mx === null) mx = Math.round(208 - 0.7 * age);
    if (mx < 120 || mx > 230) return { err: T("FC max : entre 120 et 230 bpm.", "Max heart rate: between 120 and 230 bpm.") };
    return { v: 15.3 * mx / rest, how: T("Rapport des fréquences (Uth) : 15,3 × ", "Heart rate ratio (Uth): 15.3 × ") + mx + " ÷ " + rest + "." };
  }

  /* ---------- 6. VO2max ---------- */
  // Registre FRIEND, tapis (Kaminsky et al., Mayo Clin Proc 2015) : centiles 10, 25, 50, 75, 90.
  var FRIEND = {
    male: [[32.1, 40.1, 48.0, 55.2, 61.8], [30.2, 35.9, 42.4, 49.2, 56.5], [26.8, 31.9, 37.8, 45.0, 52.1], [22.8, 27.1, 32.6, 39.7, 45.6], [19.8, 23.7, 28.2, 34.5, 40.3], [17.1, 20.4, 24.4, 30.4, 36.6]],
    female: [[23.9, 30.5, 37.6, 44.7, 51.3], [20.9, 25.3, 30.2, 36.1, 41.4], [18.8, 22.1, 26.7, 32.4, 38.4], [17.3, 19.9, 23.4, 27.6, 32.0], [14.6, 17.2, 20.0, 23.8, 27.0], [13.6, 15.6, 18.3, 20.8, 23.1]]
  };
  function centile(v, p) { // interpolation entre les centiles publiés (10, 25, 50, 75, 90)
    var c = [10, 25, 50, 75, 90];
    if (v < p[0]) return null; if (v >= p[4]) return 100;
    for (var i = 0; i < 4; i++) if (v < p[i + 1]) return c[i] + (v - p[i]) / (p[i + 1] - p[i]) * (c[i + 1] - c[i]);
    return 90;
  }
  function vo2max() {
    var age = num("age"), sex = val("sex") || "unspecified";
    var r = readVo2(age);
    if (r.missing) return missingMsg();
    if (r.err) return warn(r.err);
    var v = Math.round(r.v * 10) / 10; // la comparaison porte sur la valeur affichée
    if (v < 10 || v > 90) return warn(T("Résultat hors des valeurs plausibles : vérifie ta saisie.", "Result outside plausible values: check your inputs."));
    var html = res("VO₂max", fmt(v, 1), "ml/kg/min", r.how);
    if (age !== null && age >= 20 && age < 80 && FRIEND[sex]) {
      var i = Math.floor((age - 20) / 10), p = FRIEND[sex][i], lo = 20 + i * 10, c = centile(v, p);
      var label = c === null ? "&lt;&nbsp;10" + T("e", "th") : c >= 100 ? "&gt;&nbsp;90" + T("e", "th") : "≈&nbsp;" + Math.round(c / 5) * 5 + T("e", "th");
      var who = (sex === "male" ? T("hommes", "men") : T("femmes", "women")) + T(" de ", " aged ") + lo + T(" à ", "–") + (lo + 9) + T(" ans", "");
      html += ticks(T("Centile pour ton âge", "Percentile for your age"), c === null ? 0 : Math.max(1, Math.min(10, Math.round(c / 10))), label);
      html += lines([
        { k: T("Médiane, ", "Median, ") + who, v: fmt(p[2], 1) },
        { k: T("25e et 75e centiles", "25th and 75th percentiles"), v: fmt(p[1], 1) + "–" + fmt(p[3], 1) }
      ]);
      html += note(T("Registre FRIEND (États-Unis), VO₂max mesurée sur tapis. Une estimation de terrain peut s'écarter de plusieurs ml/kg/min d'une mesure en laboratoire.", "FRIEND registry (US), VO₂max measured on a treadmill. A field estimate can differ from a lab measurement by several ml/kg/min."));
    } else {
      html += note(T("Indique ton sexe et ton âge (20 à 79 ans) pour te situer face aux gens de ton âge.", "Enter your sex and age (20 to 79) to compare with people your age."));
    }
    return html;
  }

  /* ---------- 7. Âge biologique (âge de forme, modèle public) ---------- */
  // Médianes du registre FRIEND (même tableau que plus haut, centile 50) par tranche d'âge,
  // placées au milieu de chaque tranche (25 … 75). HUNT (Loe 2013) a été écarté le 06/12 :
  // trop exigeant (+13 ans pour un homme de 38 ans au-dessus de la médiane américaine).
  var HUNT_AGES = [25, 35, 45, 55, 65, 75];
  var HUNT = { male: FRIEND.male.map(function (p) { return p[2]; }), female: FRIEND.female.map(function (p) { return p[2]; }) };
  function huntMeanAt(sex, a) {
    var m = HUNT[sex], A = HUNT_AGES;
    if (a <= A[0]) return m[0] + (a - A[0]) * (m[1] - m[0]) / 10;
    if (a >= A[5]) return m[5] + (a - A[5]) * (m[5] - m[4]) / 10;
    for (var i = 0; i < 5; i++) if (a <= A[i + 1]) return m[i] + (a - A[i]) * (m[i + 1] - m[i]) / 10;
    return m[5];
  }
  function fitnessAge(sex, v) { // âge auquel la moyenne HUNT égale v (prolongée en ligne droite aux bouts)
    var m = HUNT[sex], A = HUNT_AGES;
    if (v >= m[0]) return A[0] - (v - m[0]) / ((m[0] - m[1]) / 10);
    if (v <= m[5]) return A[5] + (m[5] - v) / ((m[4] - m[5]) / 10);
    for (var i = 0; i < 5; i++) if (v >= m[i + 1]) return A[i] + (m[i] - v) / (m[i] - m[i + 1]) * 10;
    return A[5];
  }
  function age() {
    var a = num("age"), sex = val("sex") || "unspecified";
    var r = readVo2(a);
    if (r.missing) return missingMsg();
    if (r.err) return warn(r.err);
    var v = Math.round(r.v * 10) / 10;
    if (v < 10 || v > 90) return warn(T("VO₂max hors des valeurs plausibles : vérifie ta saisie.", "VO₂max outside plausible values: check your inputs."));
    if (!HUNT[sex]) return warn(T("Indique ton sexe : les valeurs de référence diffèrent entre hommes et femmes.", "Enter your sex: reference values differ between men and women."));
    var fa = fitnessAge(sex, v), shown;
    if (fa < 20) shown = T("moins de 20", "under 20");
    else if (fa > 90) shown = T("plus de 90", "over 90");
    else shown = fmt(Math.round(fa));
    var sub = "VO₂max " + fmt(v, 1) + " ml/kg/min. " + r.how;
    if (a !== null && a >= 20 && a <= 90 && fa >= 20 && fa <= 90) {
      var gap = Math.round(fa) - Math.round(a);
      sub = (gap === 0 ? T("Exactement ton âge réel.", "Exactly your real age.")
        : Math.abs(gap) + (Math.abs(gap) > 1 ? T(" ans de ", " years ") : T(" an de ", " year ")) + (gap < 0 ? T("moins que ton âge réel.", "younger than your real age.") : T("plus que ton âge réel.", "older than your real age."))) + " " + sub;
    }
    var html = res(T("Âge de forme", "Fitness age"), shown, fa >= 20 && fa <= 90 ? T("ans", "years") : "", sub);
    if (a !== null && a >= 20 && a <= 90) {
      html += lines([
        { k: T("Ta VO₂max", "Your VO₂max"), v: fmt(v, 1) + "&nbsp;ml/kg/min", on: true },
        { k: T("Médiane à ", "Median at ") + fmt(Math.round(a)) + T(" ans", ""), v: fmt(huntMeanAt(sex, a), 1) + "&nbsp;ml/kg/min" }
      ]);
    }
    html += note(T("Références : médianes du registre FRIEND, 7 783 adultes en bonne santé testés sur tapis. Dans l'app, tes habitudes ajustent ensuite cet âge.", "References: medians from the FRIEND registry, 7,783 healthy adults tested on a treadmill. In the app, your habits then adjust this age."));
    return html;
  }

  /* ---------- 8. Eau ---------- */
  function eau() {
    var w = weightKg(), a = num("age"), temp = imperial() ? (num("temp_f") !== null ? (num("temp_f") - 32) * 5 / 9 : null) : num("temp"), hours = num("sport");
    if (w === null) return missingMsg();
    if (w < 30 || w > 300) return warn(T("Vérifie ton poids : de 30 à 300 kg.", "Check your weight: 66 to 660 lb (30 to 300 kg)."));
    var ml = w * 35, rows = [{ k: T("Base, 35 ml par kilo", "Base, 35 ml per kilo"), v: fmt(w * 35 / 1000, 2) + "&nbsp;L" }];
    if (a !== null && a >= 55) { ml *= 0.95; rows.push({ k: T("Dès 55 ans", "From age 55"), v: "−5&nbsp;%" }); }
    if (temp !== null) {
      var heat = Math.max(0, (temp - 24) * 0.025);
      if (checked("humid")) heat += 0.05;
      heat = Math.min(0.3, heat);
      if (heat > 0) { ml *= 1 + heat; rows.push({ k: T("Chaleur", "Heat"), v: "+" + fmt(heat * 100) + "&nbsp;%" }); }
    }
    var L = Math.round(Math.min(4, Math.max(1, ml / 1000)) / 0.25) * 0.25;
    if (hours !== null && hours > 0) rows.push({ k: T("En plus pour ", "On top for ") + fmt1(hours) + T("&nbsp;h de sport", "&nbsp;h of exercise"), v: "+" + fmt(0.4 * hours, 1) + T(" à ", " to ") + fmt(0.8 * hours, 1) + "&nbsp;L" });
    var html = res(T("À boire par jour", "To drink a day"), fmt(L, 2).replace(/[,.]00$/, "").replace(/([,.]\d)0$/, "$1"), "L",
      EN && imperial() ? "≈ " + fmt(L * 33.814) + " fl oz." : "");
    html += lines(rows);
    html += note(T("Ta soif et la couleur de tes urines restent les meilleurs repères. En cas d'insuffisance cardiaque ou rénale, suis l'avis de ton médecin.", "Thirst and urine colour remain the best guides. With heart or kidney failure, follow your doctor's advice."));
    return html;
  }

  var TOOLS = { calories: calories, deficit: deficit, proteines: proteines, sommeil: sommeil, zones: zones, vo2max: vo2max, age: age, eau: eau };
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

  /* Lien unique vers le téléchargement : la fiche du store de l'appareil (assets/stores.js) ;
     tant qu'aucune fiche n'existe, une ligne « bientôt » à la place du lien. */
  function setupDownload() {
    var a = document.querySelector("a[data-dl]");
    if (!a) return;
    var S = window.EclepticStores || {}, ua = navigator.userAgent || "";
    var ios = /iPhone|iPad|iPod/.test(ua), android = /Android/i.test(ua);
    var url = ios ? S.APP_STORE_URL : android ? S.PLAY_STORE_URL : (S.APP_STORE_URL || S.PLAY_STORE_URL);
    if (url) { a.href = url; a.rel = "noopener"; return; }
    var span = document.createElement("span");
    span.className = "dl soon";
    span.textContent = android && S.APP_STORE_URL ? T("Bientôt sur Google Play", "Coming soon to Google Play")
      : ios && S.PLAY_STORE_URL ? T("Bientôt sur l'App Store", "Coming soon to the App Store") : a.getAttribute("data-soon");
    a.parentNode.replaceChild(span, a);
  }
  // Scripts « defer » : DOMContentLoaded arrive après stores.js, quel que soit l'ordre des balises.
  if (document.readyState === "complete") setupDownload();
  else document.addEventListener("DOMContentLoaded", setupDownload);
})();
