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
  // Les seuils restent ceux du régime français, quelle que soit la langue du site.
  const libelles = {
    fr: {
      locale: "fr-FR", erreur: "Vérifie les montants, le taux ou le nombre de semaines et d’heures.",
      fondateur: "Fondateur", normal: "Public", mois: "par mois", abonnement: "d’abonnement", frais: "de frais de service",
      revenu: "par mois avant impôt", taux: "par heure HT", recettes: "de recettes mensuelles",
      cotisations: "de cotisations par mois", heures: "h facturées par an", estimation: "de cotisations estimées",
      marge: "avant le plafond micro.", depassement: "au-dessus du plafond micro.",
      tva: ["Sous les seuils de franchise de TVA ou à leur limite.", "Franchise à revoir au 1er janvier 2027.",
        "Franchise perdue le jour du dépassement des 41 250 €.", "Seuil 2025 dépassé. Vérifie la TVA dès le début de 2026."]
    },
    en: {
      locale: "en-GB", erreur: "Check the amounts, rate, weeks and hours.",
      fondateur: "Founder", normal: "Standard", mois: "per month", abonnement: "subscription", frais: "service fees",
      revenu: "per month before income tax", taux: "per hour before tax", recettes: "monthly revenue",
      cotisations: "monthly contributions", heures: "hours billed per year", estimation: "estimated contributions",
      marge: "below the micro-business ceiling.", depassement: "over the micro-business ceiling.",
      tva: ["At or below the VAT thresholds.", "Review VAT exemption on 1 January 2027.",
        "VAT exemption ends on the day revenue exceeds €41,250.", "2025 threshold exceeded. Check VAT from the start of 2026."]
    },
    es: {
      locale: "es-ES", erreur: "Revisa los importes, el porcentaje, las semanas y las horas.",
      fondateur: "Fundadores", normal: "Estándar", mois: "al mes", abonnement: "de suscripción", frais: "de gastos de servicio",
      revenu: "al mes antes de impuestos", taux: "por hora sin impuestos", recettes: "de ingresos mensuales",
      cotisations: "de cotizaciones al mes", heures: "horas facturadas al año", estimation: "de cotizaciones estimadas",
      marge: "hasta el límite del régimen de microempresa.", depassement: "por encima del límite del régimen de microempresa.",
      tva: ["No se superan los umbrales de exención del IVA.", "Revisa la exención del IVA el 1 de enero de 2027.",
        "La exención del IVA termina el día en que superas los 41.250 €.", "Has superado el umbral de 2025. Revisa el IVA desde principios de 2026."]
    },
    de: {
      locale: "de-DE", erreur: "Prüfe die Beträge, den Beitragssatz, die Wochen und die Stunden.",
      fondateur: "Gründertarif", normal: "Standardtarif", mois: "pro Monat", abonnement: "Abogebühr", frais: "Servicegebühr",
      revenu: "pro Monat vor Steuern", taux: "pro Stunde netto", recettes: "Monatsumsatz",
      cotisations: "Sozialabgaben pro Monat", heures: "abgerechnete Stunden pro Jahr", estimation: "geschätzte Sozialabgaben",
      marge: "bis zur Obergrenze für Kleinstunternehmen.", depassement: "über der Obergrenze für Kleinstunternehmen.",
      tva: ["Die Umsatzsteuergrenzen sind nicht überschritten.", "Prüfe die Umsatzsteuerbefreiung zum 1. Januar 2027.",
        "Die Befreiung endet am Tag, an dem du 41.250 € überschreitest.", "Grenze für 2025 überschritten. Prüfe die Umsatzsteuer ab Anfang 2026."]
    },
    it: {
      locale: "it-IT", erreur: "Controlla gli importi, l’aliquota, le settimane e le ore.",
      fondateur: "Fondatori", normal: "Standard", mois: "al mese", abonnement: "di abbonamento", frais: "di commissioni di servizio",
      revenu: "al mese prima delle imposte", taux: "all’ora al netto delle imposte", recettes: "di ricavi mensili",
      cotisations: "di contributi al mese", heures: "ore fatturate all’anno", estimation: "di contributi stimati",
      marge: "prima della soglia del regime micro.", depassement: "oltre la soglia del regime micro.",
      tva: ["Le soglie di esenzione IVA non sono superate.", "Verifica l’esenzione IVA al 1° gennaio 2027.",
        "L’esenzione IVA termina il giorno in cui superi 41.250 €.", "Soglia 2025 superata. Verifica l’IVA dall’inizio del 2026."]
    },
    nl: {
      locale: "nl-NL", erreur: "Controleer de bedragen, het percentage en het aantal weken en uren.",
      fondateur: "Oprichterstarief", normal: "Standaardtarief", mois: "per maand", abonnement: "abonnementskosten", frais: "servicekosten",
      revenu: "per maand vóór belasting", taux: "per uur excl. btw", recettes: "omzet per maand",
      cotisations: "sociale bijdragen per maand", heures: "gefactureerde uren per jaar", estimation: "geschatte sociale bijdragen",
      marge: "tot de omzetgrens voor micro-ondernemingen.", depassement: "boven de omzetgrens voor micro-ondernemingen.",
      tva: ["De btw-grenzen zijn niet overschreden.", "Controleer de btw-vrijstelling op 1 januari 2027.",
        "De btw-vrijstelling vervalt op de dag dat je meer dan € 41.250 omzet hebt.", "Grens voor 2025 overschreden. Controleer de btw vanaf begin 2026."]
    },
    pt: {
      locale: "pt-BR", erreur: "Confira os valores, a alíquota e o número de semanas e horas.",
      fondateur: "Fundadores", normal: "Padrão", mois: "por mês", abonnement: "de assinatura", frais: "de taxa de serviço",
      revenu: "por mês antes dos impostos", taux: "por hora sem impostos", recettes: "de receita mensal",
      cotisations: "de contribuições por mês", heures: "horas faturadas por ano", estimation: "de contribuições estimadas",
      marge: "até o limite do regime de microempresa.", depassement: "acima do limite do regime de microempresa.",
      tva: ["Os limites de isenção de IVA não foram ultrapassados.", "Confira a isenção de IVA em 1º de janeiro de 2027.",
        "A isenção de IVA termina no dia em que a receita ultrapassa 41.250 €.", "Limite de 2025 ultrapassado. Confira o IVA desde o início de 2026."]
    }
  };
  const t = libelles[document.documentElement.lang.slice(0, 2)] || libelles.fr;
  const type = box.dataset.calcul;
  const plans = JSON.parse(box.dataset.plans || "[]");
  const fields = [...box.querySelectorAll("input[type=number]")];
  const output = box.querySelector("output");
  const euros = new Intl.NumberFormat(t.locale, {style:"currency",currency:"EUR"}).format;
  function update() {
    if (fields.some(input => !input.validity.valid)) {
      output.textContent = t.erreur;
      return;
    }
    const founder = !!box.querySelector("input[type=checkbox]:checked");
    const [a,b,c,d] = calculCoach(type, fields.map(f => f.valueAsNumber), plans, founder);
    if (type === "abonnement") {
      output.textContent = a + " · " + (founder ? t.fondateur : t.normal) + "\n" + euros(b) + " " + t.mois +
        "\n" + euros(c) + " " + t.abonnement + " + " + euros(d) + " " + t.frais;
    } else if (type === "seuils-tva-urssaf") {
      output.textContent = euros(a) + " " + t.estimation + "\n" + t.tva[b] + "\n" +
        euros(Math.abs(c)) + " " + (c >= 0 ? t.marge : t.depassement);
    } else {
      output.textContent = euros(a) + " " + (type === "revenus" ? t.revenu : t.taux) +
        "\n" + euros(b) + " " + t.recettes + "\n" + euros(c) + " " + t.cotisations + "\n" + d + " " + t.heures;
    }
  }
  box.addEventListener("input", update);
  update();
});
if (typeof module !== "undefined") module.exports = calculCoach;
