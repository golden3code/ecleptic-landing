"""Formulaires locaux des coachs, également disponibles depuis la grille."""
import json
from html import escape
import site_coachs as C

OUTILS = C.HOME + "outils/"
TAUX = ("Cotisations estimées en %", 25.6)
FRAIS = ("Frais professionnels par mois en €", 250)
HEURES = ("Heures facturées par semaine", 20)
SEMAINES = ("Semaines facturées par an", 44)
CALCULS = {
    "revenus": ("Simulateur de revenus", "Combien te reste-t-il en moyenne chaque mois après tes frais et cotisations ?",
                (("Tarif horaire hors taxes en €", 55), HEURES, SEMAINES, FRAIS, TAUX),
                "Multiplie ton tarif par tes heures et tes semaines. Divise par douze, retire les cotisations sur les recettes puis tes frais."),
    "tarif-horaire": ("Calcul du tarif horaire", "Quel tarif demander pour atteindre ton objectif mensuel avec tes heures facturables ?",
                (("Objectif avant impôt par mois en €", 2400), HEURES, SEMAINES, FRAIS, TAUX),
                "Additionne objectif et frais mensuels. Multiplie par douze puis divise par la part conservée après cotisations et par les heures facturées dans l’année."),
    "seuils-tva-urssaf": ("Seuils de TVA et cotisations Urssaf", "Où en es-tu des seuils annuels de services en France et des cotisations sur tes recettes ?",
                (("Recettes 2025 hors taxes en €", 30000), ("Recettes 2026 à ce jour hors taxes en €", 36000), TAUX),
                "En franchise en début d’année, dépasser 37 500 € en 2026 affecte 2027. Au-delà de 41 250 €, la franchise cesse le jour du dépassement. Le plafond micro de 83 600 € est distinct et le dépassement sur une seule année ne suffit pas pour sortir du régime."),
}
SOURCES = """<a href="https://entreprendre.service-public.gouv.fr/vosdroits/F36232">Cotisations</a> ·
<a href="https://www.impots.gouv.fr/professionnel/les-regimes-dimposition-la-tva">TVA</a> ·
<a href="https://entreprendre.service-public.gouv.fr/actualites/A18813">Plafond micro</a>"""


def calcul(slug, fields, founders=False):
    inputs = []
    for i, (name, value) in enumerate(fields):
        mini = 1 if (slug == "abonnement" and i == 0) or name in (HEURES[0], SEMAINES[0]) else 0
        maxi = 52 if name == SEMAINES[0] else 99.99 if name == TAUX[0] else 100000000
        step = 1 if name == SEMAINES[0] or (slug == "abonnement" and i == 0) else 0.01
        inputs.append(f'<label>{name}<input type="number" min="{mini}" max="{maxi}" step="{step}" value="{value}" required></label>')
    if founders:
        inputs.append('<label data-founder><input type="checkbox" checked> Tarif Fondateur si je suis éligible</label>')
    plans = escape(json.dumps(C.PLANS)) if slug == "abonnement" else ""
    return f"""<div class="calcul wrap" data-calcul="{slug}" data-plans="{plans}">
<div>{''.join(inputs)}</div><output aria-live="polite"></output><noscript>Active JavaScript pour calculer dans ton navigateur.</noscript></div>
<script src="{C.asset(C.PRICING, 'calcul.js')}" defer></script>"""


def estimation(founders):
    return f"""<section class="section center" id="estimation"><h2>Combien par mois ?</h2>
{calcul("abonnement", (("Nombre d’élèves", 15), ("Encaissements via Ecleptic en € par mois", 2000)), founders)}
<p class="wrap note">Pour un coach. Abonnement TTC et 1 % des encaissements dans la console, avant les frais Stripe. Si tu encaisses ailleurs, indique 0 €.</p>
<a class="link" href="{OUTILS}">Simuler tes revenus →</a></section>"""


def pages(intro, index):
    desc = "Estime le revenu de ton coaching, ton tarif horaire et tes cotisations. Les calculs restent dans ton navigateur."
    yield OUTILS, "Outils gratuits pour coach sportif", desc, intro("Outils", "", "Calcule tes tarifs", desc) + index(
        (OUTILS + slug + "/", data[0], data[1]) for slug, data in CALCULS.items())
    for slug, (title, lead, fields, explanation) in CALCULS.items():
        body = intro("Outils", OUTILS, title, lead) + calcul(slug, fields)
        body += f"""<div class="wrap center"><p class="note">France · 2026 · Simulation hors impôt sur le revenu et contribution à la formation.</p>
<a class="link" href="{C.PRICING}#estimation">Estimer le coût de la console →</a></div>
<details class="wrap hypotheses"><summary>Calcul, hypothèses et sources</summary><p>{explanation}</p>
<p>Exemple en micro-BNC, activité libérale non réglementée, année complète, hors Acre, exonération et option TVA. Le taux social de 25,6 % est modifiable. Adapte les frais, le taux et le temps non facturé à ta situation. Pour un cas particulier, vérifie avec ton service des impôts ou l’Urssaf.</p><p>{SOURCES}</p></details>
{index((OUTILS + k + "/", v[0], v[1]) for k, v in CALCULS.items() if k != slug)}"""
        yield OUTILS + slug + "/", title + " pour coach sportif", lead, body
