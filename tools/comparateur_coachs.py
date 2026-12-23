"""Comparatifs français, produits en HTML pour chaque console."""
import json
from datetime import date
from html import escape
from pathlib import Path
from urllib.parse import urlsplit

import site_coachs as C

MARQUES = ("ekklo", "trainerize", "everfit", "ptdistinction", "gymkee", "hexfit",
           "fitdistance", "azeoo", "kahunas", "hubfit", "virtuagym", "mypthub", "truecoach", "fitlog")
EFFECTIFS = (10, 20, 40)
EFFECTIFS_RELEVES = (5, *EFFECTIFS)
DOSSIER = Path(__file__).with_name("comparatifs_coachs")
IA = "/assistant-ia-coachs.html"
SUIVI = C.HOME + "#entre-deux"
CATALOGUE = C.HOME + "#fonctions"

# Une seule grille pour toutes les sélections. Catalogue embarqué du 22 décembre,
# hors références masquées et catégories de sports.
ASSISTANTS = "Claude, ChatGPT et Gemini."
CATALOGUE_APPLI = "Comptage dans le catalogue de l’appli."
PRECISIONS = {
    "forme": "Sur la fiche de l’élève, avec son accord.",
    "sommeil": "Nuits sur la fiche élève. Saisie sans bracelet, phases avec une montre compatible.",
    "photo": "Une analyse par jour dans l’appli gratuite. L’élève choisit de partager ses photos avec toi.",
    "exercices": "Bibliothèque et création de tes exercices.",
    "recettes": CATALOGUE_APPLI,
    "complements": CATALOGUE_APPLI,
    "assistants": "Le connecteur est inclus dès l’essai. Tu utilises ton propre compte chez le fournisseur. Les accès dépendent de son offre et de ton pays.",
    "outils": "Séances, nutrition, bilans et agenda. Tu choisis les droits.",
    "plafond": "60 appels par minute et 5 000 par jour, dont 200 écritures au maximum. Limites communes aux assistants.",
    "annuaire": "Sport Map, sur inscription avec carte professionnelle vérifiée.",
    "essai": "15 jours sans carte bancaire. 5 élèves, puis 10 après vérification de la carte professionnelle.",
    "effectifs": "10, 20, 40 ou sans plafond pour un coach, sous réserve d’un usage raisonnable.",
    "prix": "Sur les paiements en ligne, ajoute 1 % de frais de service et les frais Stripe. Pour 2 000 € encaissés, cela représente 20 € en plus de l’abonnement, avant Stripe.",
}
GROUPES = (
    ("suivi", 'Entre deux<span class="precision-suivi"> séances</span>', (
        ("forme", "Score de forme", "Calculé par Ecleptic, même sans montre.", "/methode/readiness-score.html"),
        ("age", "Âge biologique", "Estimation dans l’appli de l’élève.", "/methode/age-biologique.html"),
        ("recuperation", "Récupération en 3D", "Muscle par muscle, sur 22 zones.", C.HOME + "#appli"),
        ("sommeil", "Sommeil", "Saisie manuelle ou synchronisation.", C.HOME + "fonctionnalites/appli/"),
        ("photo", "Repas en photo", "Analyse de la photo par IA.", "/confidentialite.html"),
        ("croisements", "Données rapprochées", "Sommeil, alimentation et séances sur une même fiche.", SUIVI))),
    ("programmes", "Programmes", (
        ("exercices", "Exercices", "810 variantes et tes propres exercices.", CATALOGUE),
        ("machines", "Machines", "6 196 machines référencées.", CATALOGUE),
        ("sports", "Sports", "59 sports suivis.", CATALOGUE))),
    ("nutrition", "Nutrition", (
        ("recettes", "Recettes", "1 000 recettes.", C.HOME + "fonctionnalites/nutrition/"),
        ("complements", "Compléments", "182 compléments référencés.", None))),
    ("ia", "Ton IA", (
        ("assistants", "Assistants reliés", ASSISTANTS, C.HOME + "ia/"),
        ("outils", "Outils accessibles", "Séances, nutrition, bilans et agenda.", IA),
        ("plafond", "Limites d’usage", "5 000 appels par jour, dont 200 écritures.", IA))),
    ("gestion", "Ton activité", (
        ("agenda", "Agenda relié", "Google Agenda et Outlook.", IA),
        ("paiements", "Paiements et factures", "Paiements et factures. 1 % + frais Stripe.", C.PRICING),
        ("profil", "Page publique", "Tes offres et demandes de rendez-vous.", C.HOME + "fonctionnalites/page-publique/"),
        ("annuaire", "Annuaire", "Sport Map. Recherche par proximité.", C.HOME + "fonctionnalites/sport-map/"))),
    ("offre", "L’offre", (
        ("essai", "Essai", "15 jours sans carte bancaire.", C.PRICING),
        ("fonctions", "Fonctions par palier", "Toutes dès Starter. Vidéos et stockage selon le palier.", C.PRICING),
        ("appli", "Appli de l’élève", "Gratuite sur iOS et Android.", C.PRICING),
        ("effectifs", "Élèves par palier", "10, 20, 40 ou sans plafond pour un coach.", C.PRICING))),
)


def lire(slug):
    fiche = json.loads((DOSSIER / (slug + ".json")).read_text(encoding="utf-8"))
    date.fromisoformat(fiche["date"])
    attendus = {cle for _, _, lignes in GROUPES for cle, *_ in lignes}
    if set(fiche["criteres"]) != attendus or set(fiche["tarif"]["exemples"]) != set(map(str, EFFECTIFS_RELEVES)):
        raise ValueError(f"{slug} — critères ou paliers incomplets")
    for cle, valeur in {**fiche["criteres"], "tarif": fiche["tarif"]}.items():
        date.fromisoformat(valeur["date"])
        if not valeur["pays"] or not valeur["palier"]:
            raise ValueError(f"{slug} — périmètre absent pour {cle}")
        if not valeur["sources"] or not valeur["texte"] or len(set(valeur["sources"])) != len(valeur["sources"]):
            raise ValueError(f"{slug} — donnée sans source ou texte vide pour {cle}")
        for numero in valeur["sources"]:
            url = urlsplit(fiche["sources"][str(numero)])
            if url.scheme != "https" or not url.hostname:
                raise ValueError(f"{slug} — adresse de source invalide pour {cle}")
    return fiche


FICHES = {slug: lire(slug) for slug in MARQUES}


def chemin(slug):
    return C.COMPARATIF + (slug + "/" if slug else "")


def logo(slug):
    source = f"/assets/coachs/marques/{slug}.png" if slug else C.LOGO
    return f'<img src="{source}" width="48" height="48" alt="">'


def selection(slug, position):
    nom = escape(FICHES[slug]["nom"])
    liens = []
    for autre, fiche in FICHES.items():
        actif = ' aria-current="true"' if autre == slug else ''
        liens.append(f'<li><a href="{chemin(autre)}" data-marque="{autre}"{actif}>{logo(autre)}{escape(fiche["nom"])}</a></li>')
    return f"""<details class="choix-marque">
<summary><span class="hors-ecran">Colonne {position}, changer de logiciel, </span>{logo(slug)}<span>{nom}</span></summary>
<ul aria-label="Choisir le logiciel à comparer">{''.join(liens)}</ul></details>"""


def details(jour, precision, contenu, *, gemini=False):
    note = f'<span>{escape(precision)}</span>' if precision else ""
    if gemini:
        note += ('<span>Gemini réserve l’ajout d’applications personnalisées aux États-Unis. '
                 '<a href="https://support.google.com/gemini/answer/17209137" rel="noreferrer">Conditions de Google ↗</a></span>')
    return (f'<details class="releve"><summary>Détails</summary>{note}'
            f'<span>Sources · {jour}</span>{contenu}</details>')


def references(fiche, valeur, libelle, *, gemini=False):
    liens = []
    for numero in valeur["sources"]:
        url = fiche["sources"][str(numero)]
        hote = urlsplit(url).hostname
        label = f"{libelle}, source {numero} sur {hote}"
        liens.append(f'<a href="{escape(url)}" rel="noreferrer" aria-label="{label}" title="{label}">{numero}</a>')
    jour = date.fromisoformat(valeur["date"]).strftime("%d/%m/%Y")
    pays, palier = (escape(valeur[k]) for k in ("pays", "palier"))
    perimetre = f'<span>Pays de l’offre · {pays}<br>Palier · {palier}</span>'
    return details(jour, valeur.get("detail"), perimetre + f'<span class="refs">{"".join(liens)}</span>', gemini=gemini)


def sources_ecleptic(cle, question, source):
    lien = (f'<span><a href="{source}" aria-label="{question}, source Ecleptic">{question}</a> ↗</span>'
            if source else "")
    return details("22/12/2026", PRECISIONS.get(cle), lien, gemini=cle == "assistants" and "Gemini" in ASSISTANTS)


def assistants(texte):
    for nom in C.ASSISTANTS:
        image = f'<img src="/assets/coachs/{nom.lower()}.svg" alt="" width="17" height="17">'
        texte = texte.replace(nom, f'<span class="assistant">{image}{nom}</span>')
    return texte


def montant_ecleptic(nombre, fondateurs):
    plan, _, promo, normal = next(p for p in C.PLANS if p[1] is None or nombre <= p[1])
    public = C.money(normal) + " €"
    montant = (f'<span data-founder>{C.money(promo)} €</span><span class="tarif-normal">{public}</span>'
               if fondateurs else public)
    return f"{plan} · {montant}"


def effectifs(groupe):
    compact = groupe == "effectif"
    legende = "Nombre d’élèves" if compact else "Nombre d’élèves suivis"
    boutons = "".join(
        f'<label><input type="radio" name="{groupe}" value="{n}"{" checked" if n == EFFECTIFS[0] else ""}>'
        f'<span>{n}{"" if compact else " élèves"}</span></label>' for n in EFFECTIFS)
    return f'<fieldset><legend>{legende}</legend>{boutons}</fieldset>'


def montants(fiche, fondateurs):
    return "".join(
        f'<span class="effectif-{n}"><span class="seuil">{n} élèves · </span>'
        f'{escape(fiche["tarif"]["exemples"][str(n)]) if fiche else montant_ecleptic(n, fondateurs)}</span>'
        for n in EFFECTIFS)


def apercu_prix(marques, fondateurs):
    mention = '<span data-founder> · Fondateur</span>' if fondateurs else ''
    refs = sources_ecleptic("prix", "Tarifs", C.PRICING)
    cellules = [f'<td>{montants(None, fondateurs)}<small>Mensuel TTC{mention} · France</small>{refs}</td>']
    for slug in marques:
        fiche = FICHES[slug]
        tarif = fiche["tarif"]
        refs = references(fiche, tarif, "Prix " + escape(fiche["nom"]))
        cellules.append(f'<td>{montants(fiche, fondateurs)}<small>{escape(tarif["base"])}</small>{refs}</td>')
    return f"""<tbody class="extrait">
<tr data-critere="prix"><th scope="row" class="hors-ecran">Prix par effectif</th>{''.join(cellules)}</tr>
<tr><td colspan="4" class="note">Par mois, hors options et frais de paiement. <a href="#prix">Détail des tarifs et conditions →</a></td></tr>
</tbody>"""


def panorama(fondateurs):
    lignes = []
    for slug, fiche in [("", None), *FICHES.items()]:
        nom = escape(fiche["nom"]) if fiche else "Ecleptic"
        lien = chemin(slug) if fiche else C.PRICING
        base = "France · Mensuel TTC"
        if fiche:
            tarif = fiche["tarif"]
            base = escape(tarif["marche"] + " · " + tarif["base"])
            sources = references(fiche, tarif, "Prix " + nom)
        else:
            sources = sources_ecleptic("prix", "Tarifs", C.PRICING)
            if fondateurs:
                base += '<span data-founder> · Fondateur</span>'
        lignes.append(f"""<tr data-editeur="{slug}"><th scope="row"><a href="{lien}">{logo(slug)}{nom} ↗</a></th>
<td>{montants(fiche, fondateurs)}</td><td>{base}{sources}</td></tr>""")
    return f"""<section class="section panorama par-effectif" id="prix">
<h2>Quel logiciel pour<br><em>combien d’élèves&nbsp;?</em></h2>
<p class="lead">Choisis ton effectif pour voir un forfait adapté chez chaque éditeur. Clique sur son nom pour comparer les fonctions avec Ecleptic.</p>
{effectifs("effectif-liste")}
<p class="note">Montants par mois avant options et frais de paiement. Vérifie la devise, les taxes, la durée d’engagement et les fonctions comprises. Les offres sont présentées sans classement.</p>
<table class="couts ensemble"><caption>Prix des logiciels de coaching sportif selon le nombre de clients</caption>
<thead><tr><th scope="col">Logiciel</th><th scope="col">Abonnement</th><th scope="col">Facturation</th></tr></thead>
<tbody>{''.join(lignes)}</tbody></table>
<p class="note">Chez Ecleptic, ajoute 1 % des sommes encaissées en ligne et les frais Stripe.
Avec 20 élèves et 2 000 € encaissés sur le mois, ajoute 20 € au forfait Solo, puis les frais Stripe.</p>
{C.CONDITIONS if fondateurs else ""}
<a class="link" href="{C.PRICING}">Voir les conditions d’Ecleptic →</a></section>"""


def prix(marques, fondateurs):
    entetes, conditions = [], []
    for slug in marques:
        fiche = FICHES[slug]
        nom, tarif = escape(fiche["nom"]), fiche["tarif"]
        entetes.append(f'<th scope="col">{nom}<small>{escape(tarif["marche"])} · {escape(tarif["base"])}</small></th>')
        conditions.append(f'<div><h3>{nom}</h3><p class="note">{escape(tarif["texte"])}</p>{references(fiche, tarif, "Tarifs " + nom)}</div>')
    lignes = []
    for nombre in EFFECTIFS:
        montants = "".join(f'<td>{escape(FICHES[s]["tarif"]["exemples"][str(nombre)])}</td>' for s in marques)
        lignes.append(f'<tr><th scope="row">{nombre} élèves</th><td>{montant_ecleptic(nombre, fondateurs)}</td>{montants}</tr>')
    offre = (f'<p class="note" data-founder>Tarif Fondateur. 15 jours d’essai puis 30 jours offerts sous conditions.</p>{C.CONDITIONS}'
             if fondateurs else "")
    mention = '<span data-founder> · Fondateur</span>' if fondateurs else ''
    return f"""<section class="section" id="prix">
<h2>Les prix par <em>nombre d’élèves</em></h2>
<p class="lead">Quel abonnement couvre ton nombre d’élèves&nbsp;?</p>
<p class="note">Montants par mois avant options et frais d’encaissement. Les fonctions incluses, les devises, les taxes et les durées d’engagement peuvent différer.</p>
<table class="couts forfaits"><caption>Exemples pour un coach</caption><thead><tr>
<th scope="col">Effectif</th><th scope="col">Ecleptic<small>France · Mensuel TTC{mention}</small></th>
{''.join(entetes)}
</tr></thead><tbody>{''.join(lignes)}</tbody></table>
<div class="conditions-prix"><div><h3>Ecleptic</h3>{offre}
<p class="note">Sur les paiements en ligne, ajoute 1 % de frais de service et les frais Stripe. Pour 2 000 € encaissés, cela représente 20 € en plus de l’abonnement, avant Stripe.</p>
<a class="link" href="{C.COMPARATIF}#prix">Comparer les 14 logiciels →</a></div>
{''.join(conditions)}</div></section>"""


def reponse(slug, cle, question):
    fiche = FICHES[slug]
    valeur = fiche["criteres"][cle]
    texte = (escape(valeur["texte"]) if valeur["texte"] != "Non indiqué sur son site" else
             '<span class="inconnu">Non indiqué sur son site</span>')
    liens = references(fiche, valeur, question + " " + escape(fiche["nom"]),
                       gemini=cle == "assistants" and "Gemini" in valeur["texte"])
    return f'<td>{assistants(texte) if cle == "assistants" else texte}{liens}</td>'


# Dessins au trait sur la même grille de 24 unités que les icônes de l’accueil.
PICTOS = {
    "forme": C.PICTOS["coeur"] + "M6 11h3l2-3 2.5 6 1.5-3h3",
    "age": "M6 2c0 10 12 10 12 20M18 2c0 10-12 10-12 20M7 5h10M9 8h6M9 16h6M7 19h10",
    "recuperation": "M12 2 21 7v10l-9 5-9-5V7zM3 7l9 5 9-5M12 12v10",
    "sommeil": C.PICTOS["nuit"] + "M17 3v5M14.5 5.5h5M20 9v2M19 10h2",
    "photo": "M4 7h3l2-3h6l2 3h3a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V9a2 2 0 0 1 2-2zM8 13a4 4 0 1 0 8 0 4 4 0 1 0-8 0",
    "croisements": "M2 12a6.5 6.5 0 1 0 13 0 6.5 6.5 0 1 0-13 0M9 12a6.5 6.5 0 1 0 13 0 6.5 6.5 0 1 0-13 0",
    "exercices": C.PICTOS["programmes"],
    "machines": "M3 21h18M5 21V4h14v17M12 4v5M8 9h8M9 21v-7h6v7M9 17h6",
    "sports": "M14 4a2 2 0 1 0 4 0 2 2 0 1 0-4 0M5 10l3-3 5 1-3 6 5 2 1 5M13 8l3 4h4M10 14l-3 5H3",
    "recettes": C.PICTOS["nutrition"],
    "complements": "M4 12 12 4a5.65 5.65 0 0 1 8 8l-8 8a5.65 5.65 0 0 1-8-8zM8 8l8 8",
    "assistants": "M10 4q1 8 8 9-7 1-8 9-1-8-8-9 7-1 8-9zM19 2v6M16 5h6",
    "outils": "M3 6h3m4 0h11M3 12h11m4 0h3M3 18h5m4 0h9M6 6a2 2 0 1 0 4 0 2 2 0 1 0-4 0M14 12a2 2 0 1 0 4 0 2 2 0 1 0-4 0M8 18a2 2 0 1 0 4 0 2 2 0 1 0-4 0",
    "plafond": "M3 18a10 10 0 1 1 18 0H3zM12 15l5-6M5 12h1M12 5v2",
    "agenda": C.PICTOS["agenda"],
    "paiements": C.PICTOS["paiements"],
    "profil": C.PICTOS["page-publique"],
    "annuaire": C.PICTOS["lieu"],
    "essai": C.PICTOS["chrono"],
    "fonctions": "M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z",
    "appli": "M7 2h10a2 2 0 0 1 2 2v16a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2zM10 5h4M11 19h2",
    "effectifs": "M5 8a4 4 0 1 0 8 0 4 4 0 1 0-8 0M2 21a7 6 0 0 1 14 0M16 4a4 4 0 0 1 0 8M18 15q4 1 4 6",
}


def tableau(marques, fondateurs):
    corps = []
    for ancre, titre, lignes in GROUPES:
        corps.append(f'<tbody id="{ancre}"><tr><th scope="rowgroup" colspan="4" class="groupe">{titre}</th></tr>')
        for cle, question, nous, source in lignes:
            if cle == "assistants":
                nous = assistants(nous)
            corps.append(f"""<tr class="critere" data-critere="{cle}"><th scope="row">
<svg class="glyph" viewBox="0 0 24 24" aria-hidden="true"><path d="{PICTOS[cle]}"/></svg>{question}</th>
<td>{nous}{sources_ecleptic(cle, question, source)}</td>
{''.join(reponse(slug, cle, question) for slug in marques)}</tr>""")
        corps.append('</tbody>')
    return f"""<table class="consoles" id="tableau">
<caption>Comparatif des logiciels pour coach sportif par fonctionnalité</caption>
<thead><tr><th scope="col" class="hors-ecran">Critère</th>
<th scope="col">{logo('')}Ecleptic</th>
{''.join(f'<th scope="col">{selection(s, i)}</th>' for i, s in enumerate(marques, 2))}</tr></thead>
{apercu_prix(marques, fondateurs)}
{''.join(corps)}</table>"""


def collection(site, titre, description, editeur):
    elements = [{"@type": "ListItem", "position": i, "url": site + chemin(slug), "name": fiche["nom"]}
                for i, (slug, fiche) in enumerate(FICHES.items(), start=1)]
    return {"@context": "https://schema.org", "@type": "CollectionPage", "name": titre,
            "description": description, "url": site + C.COMPARATIF, "inLanguage": "fr",
            "publisher": editeur, "mainEntity": {"@type": "ItemList", "numberOfItems": len(elements),
            "itemListOrder": "https://schema.org/ItemListUnordered", "itemListElement": elements}}


def page(slug, fondateurs):
    selectionnee = slug or MARQUES[0]
    marques = (selectionnee, next(s for s in MARQUES if s != selectionnee))
    fiche = FICHES[selectionnee]
    nom = escape(fiche["nom"])
    titre = (f'Ecleptic vs {fiche["nom"]} – prix et fonctionnalités' if slug else
             "Comparateur de consoles coach – 14 logiciels de coaching sportif")
    intro = (f"Que proposent Ecleptic et {fiche['nom']} pour 10, 20 ou 40 élèves ?" if slug else
             "Choisis deux consoles à comparer avec Ecleptic sur 22 critères.")
    description = (intro if slug else
                   "Compare avec Ecleptic le suivi, les programmes et les tarifs de 14 logiciels de coaching sportif pour 10, 20 ou 40 élèves.")
    lettres = "".join(f'<i style="--i:{i}">{escape(c)}</i>' for i, c in enumerate(fiche["nom"]))
    accroche = (f'<h1 aria-label="Ecleptic face à {nom}">Ecleptic face à <em aria-hidden="true">{lettres}</em></h1>'
                if slug else '<h1>Comparateur de <em>consoles</em></h1>')
    surtitre = (f'<a href="{C.COMPARATIF}">← Comparateur de consoles</a>' if slug else
                "Logiciels de coaching sportif")
    corps = f"""<div class="comparatif wrap">
<div class="par-effectif comparaison">
<section class="intro center">
<p class="label">{surtitre}</p>
{accroche}
<p class="lead">{escape(intro)}</p>
{effectifs("effectif")}
</section>
<p class="hors-ecran" role="status"></p>
{tableau(marques, fondateurs)}
</div>
<p class="note methode">Ouvre « Détails » pour voir les conditions et les sources datées. « Non indiqué sur son site » signifie que les pages consultées ne précisent pas ce point. La fonction peut exister. <a href="mailto:contact@ecleptic.app">Signaler une correction</a></p>
{prix(marques, fondateurs) if slug else panorama(fondateurs)}
<section class="center section"><h2>Le mieux, c’est d’essayer.</h2>{C.cta("bas")}</section>
</div>"""
    return titre, description, corps
