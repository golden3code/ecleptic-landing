/* Montants en euros, arrondis au centime à l’affichage. */
function calculCoach(type, values, plans, founder) {
  const [a, b, c, expenses, rate] = values;
  if (type === "abonnement") {
    const [name, , promo, normal] = plans.find(([, limit]) => !limit || a <= limit);
    const price = founder ? promo : normal;
    const fee = Math.round(Math.round(b * 100) / 100);
    return [name, (price + fee) / 100, price / 100, fee / 100];
  }
  if (type === "seuils-tva-urssaf") {
    return [b * c / 100, a > 37500 ? 3 : b > 41250 ? 2 : b > 37500 ? 1 : 0, 83600 - b];
  }
  const hours = b * c;
  const monthly = type === "revenus" ? a * hours / 12 : (a + expenses) / (1 - rate / 100);
  return [type === "revenus" ? monthly * (1 - rate / 100) - expenses : Math.ceil(monthly * 1200 / hours - 1e-8) / 100,
    monthly, monthly * rate / 100, hours];
}

if (typeof document !== "undefined") document.querySelectorAll("[data-calcul]").forEach(box => {
  const en = document.documentElement.lang === "en";
  const type = box.dataset.calcul;
  const plans = JSON.parse(box.dataset.plans || "[]");
  const fields = [...box.querySelectorAll("input[type=number]")];
  const output = box.querySelector("output");
  const euros = number => number.toLocaleString(en ? "en-GB" : "fr-FR", {style:"currency",currency:"EUR"});
  function update() {
    if (fields.some(input => !input.validity.valid)) {
      output.textContent = en ? "Check the amounts, rate, weeks and hours." : "Vérifie les montants, le taux ou le nombre de semaines et d’heures.";
      return;
    }
    const founder = !!box.querySelector("input[type=checkbox]:checked");
    const [a,b,c,d] = calculCoach(type, fields.map(f => f.valueAsNumber), plans, founder);
    if (en) {
      const vat = ["At or below the VAT thresholds.", "Review VAT exemption on 1 January 2027.", "VAT exemption ends on the day revenue exceeds €41,250.", "2025 threshold exceeded. Check VAT from the start of 2026."];
      if (type === "abonnement") {
        output.textContent = a + (founder ? " · Founder" : " · Standard") + "\n" + euros(b) + " per month\n" + euros(c) + " subscription + " + euros(d) + " service fees";
      } else if (type === "seuils-tva-urssaf") {
        output.textContent = euros(a) + " estimated contributions\n" + vat[b] + "\n" + euros(Math.abs(c)) + (c >= 0 ? " below the micro-business ceiling." : " over the micro-business ceiling.");
      } else {
        output.textContent = euros(a) + (type === "revenus" ? " per month before income tax" : " per hour before tax") +
          "\n" + euros(b) + " monthly revenue\n" + euros(c) + " monthly contributions\n" + d + " hours billed per year";
      }
      return;
    }
    if (type === "abonnement") {
      output.textContent = a + (founder ? " · Fondateur" : " · Public") + "\n" + euros(b) + " par mois\n" + euros(c) + " d’abonnement + " + euros(d) + " de frais de service";
    } else if (type === "seuils-tva-urssaf") {
      const tva = ["Sous les seuils de franchise de TVA ou à leur limite.", "Franchise à revoir au 1er janvier 2027.", "Franchise perdue le jour du dépassement des 41 250 €.", "Seuil 2025 dépassé. Vérifie la TVA dès le début de 2026."];
      output.textContent = euros(a) + " de cotisations estimées\n" + tva[b] + "\n" + euros(Math.abs(c)) + (c >= 0 ? " avant le plafond micro." : " au-dessus du plafond micro.");
    } else {
      output.textContent = euros(a) + (type === "revenus" ? " par mois avant impôt" : " par heure HT") +
        "\n" + euros(b) + " de recettes mensuelles\n" + euros(c) + " de cotisations par mois\n" + d + " h facturées par an";
    }
  }
  box.addEventListener("input", update);
  update();
});
if (typeof module !== "undefined") module.exports = calculCoach;
