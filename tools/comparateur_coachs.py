"""Comparatifs français, produits en HTML pour chaque console."""
import json
from datetime import date
from html import escape
from pathlib import Path
from urllib.parse import urlsplit

import site_coachs as C

MARQUES = ("ekklo", "trainerize", "everfit", "ptdistinction", "gymkee", "hexfit",
           "fitdistance", "azeoo", "kahunas", "hubfit", "virtuagym", "mypthub", "truecoach", "fitlog")
EFFECTIFS = (5, 10, 20, 40)
DOSSIER = Path(__file__).with_name("comparatifs_coachs")
IA = "/assistant-ia-coachs.html"
SUIVI = C.HOME + "#entre-deux"
CATALOGUE = C.HOME + "#fonctions"

# Une ligne par question. Les nombres proviennent du relevé du 18 décembre.
GROUPES = (
    ("suivi", "Entre deux séances", (
        ("forme", "Score de forme", "Sur la fiche de l’élève, avec son accord.", SUIVI),
        ("age", "Âge biologique", "Estimation dans l’appli de l’élève.", "/methode/age-biologique.html"),
        ("recuperation", "Récupération en 3D", "Muscle par muscle sur le corps en 3D.", C.HOME + "#appli"),
        ("sommeil", "Sommeil", "Nuits sur la fiche élève. Saisie sans bracelet, phases avec une montre compatible.", SUIVI),
        ("photo", "Repas en photo", "L’élève ajoute la photo dans son appli.", C.HOME + "#appli"),
        ("croisements", "Données rapprochées", "Sommeil, alimentation et séances sur une même fiche.", SUIVI))),
    ("programmes", "Programmes", (
        ("exercices", "Exercices", "Bibliothèque et création de tes exercices.", IA),
        ("machines", "Machines", "6 238 machines référencées.", CATALOGUE),
        ("sports", "Sports", "65 sports suivis.", CATALOGUE))),
    ("nutrition", "Nutrition", (
        ("recettes", "Recettes", "1 000 recettes.", CATALOGUE),
        ("complements", "Compléments", "182 compléments référencés.", CATALOGUE))),
    ("ia", "Ton IA", (
        ("assistants", "Assistants reliés", "Claude, ChatGPT et Gemini selon le compte et le pays.", C.HOME + "ia/"),
        ("outils", "Outils accessibles", "Séances, nutrition, bilans et agenda. Tu choisis les droits.", IA),
        ("plafond", "Limites d’usage", "60 appels par minute et 5 000 par jour, dont 200 écritures au maximum. Limites communes aux assistants.", IA))),
    ("gestion", "Ton activité", (
        ("agenda", "Agenda relié", "Google Agenda et Outlook.", IA),
        ("paiements", "Paiements et factures", "Factures et paiements en ligne. 1 % de frais de service en plus des frais Stripe.", C.PRICING),
        ("profil", "Page publique", "Tes offres et demandes de rendez-vous.", C.HOME + "#sport-map"),
        ("annuaire", "Annuaire", "Sport Map, sur inscription avec carte professionnelle vérifiée.", "/cgv-coachs.html"))),
    ("offre", "L’offre", (
        ("essai", "Essai", "15 jours sans carte bancaire. 5 élèves, puis 10 après vérification de la carte professionnelle.", C.PRICING),
        ("fonctions", "Fonctions par palier", "Toutes les fonctions dans chaque palier individuel. Limites de stockage selon l’offre.", C.PRICING),
        ("appli", "Appli de l’élève", "Gratuite sur iPhone et Android.", C.HOME + "#appli"),
        ("effectifs", "Élèves par palier", "10, 20, 40 ou sans plafond pour un coach, sous réserve d’un usage raisonnable.", C.PRICING))),
)


def lire(slug):
    fiche = json.loads((DOSSIER / (slug + ".json")).read_text(encoding="utf-8"))
    date.fromisoformat(fiche["date"])
    attendus = {cle for _, _, lignes in GROUPES for cle, *_ in lignes}
    if set(fiche["criteres"]) != attendus or set(fiche["tarif"]["exemples"]) != set(map(str, EFFECTIFS)):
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


def references(fiche, valeur, libelle):
    liens = []
    for numero in valeur["sources"]:
        url = fiche["sources"][str(numero)]
        hote = urlsplit(url).hostname
        label = f"{libelle}, source {numero} sur {hote}"
        liens.append(f'<a href="{escape(url)}" rel="noreferrer" aria-label="{label}" title="{label}">{numero}</a>')
    jour = date.fromisoformat(valeur["date"]).strftime("%d/%m/%Y")
    pays, palier = (escape(valeur[k]) for k in ("pays", "palier"))
    return (f'<details class="releve"><summary>Sources · {jour}</summary>'
            f'<span>Pays de l’offre · {pays}<br>Palier · {palier}</span>'
            f'<span class="refs">{"".join(liens)}</span></details>')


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
    boutons = "".join(
        f'<label><input type="radio" name="{groupe}" value="{n}"{" checked" if n == 20 else ""}>'
        f'<span>{n} élèves</span></label>' for n in EFFECTIFS)
    return f'<fieldset><legend>Nombre d’élèves suivis</legend>{boutons}</fieldset>'


def montants(fiche, fondateurs):
    return "".join(
        f'<span class="effectif-{n}"><span class="seuil">{n} élèves · </span>'
        f'{escape(fiche["tarif"]["exemples"][str(n)]) if fiche else montant_ecleptic(n, fondateurs)}</span>'
        for n in EFFECTIFS)


def apercu_prix(marques, fondateurs):
    mention = '<span data-founder> · Fondateur</span>' if fondateurs else ''
    cellules = [f'<td>{montants(None, fondateurs)}<small>Mensuel TTC{mention} · France</small></td>']
    for slug in marques:
        fiche = FICHES[slug]
        tarif = fiche["tarif"]
        refs = references(fiche, tarif, "Prix " + escape(fiche["nom"]))
        cellules.append(f'<td>{montants(fiche, fondateurs)}<small>{escape(tarif["base"])}</small>{refs}</td>')
    return f"""<tbody class="par-effectif extrait">
<tr data-critere="prix"><th scope="row">{effectifs("effectif")}</th>{''.join(cellules)}</tr>
<tr><td colspan="4" class="note">Par mois, hors options et frais de paiement. <a href="#prix">Détail des tarifs et conditions →</a></td></tr>
</tbody>"""


def panorama(fondateurs):
    lignes = []
    for slug, fiche in [("", None), *FICHES.items()]:
        nom = escape(fiche["nom"]) if fiche else "Ecleptic"
        lien = chemin(slug) if fiche else C.PRICING
        base = "France · Mensuel TTC"
        sources = ""
        if fiche:
            tarif = fiche["tarif"]
            base = escape(tarif["marche"] + " · " + tarif["base"])
            sources = references(fiche, tarif, "Prix " + nom)
        elif fondateurs:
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
    liens = references(fiche, valeur, question + " " + escape(fiche["nom"]))
    return f'<td>{assistants(texte) if cle == "assistants" else texte}{liens}</td>'


def tableau(marques, fondateurs):
    corps = []
    for ancre, titre, lignes in GROUPES:
        corps.append(f'<tbody id="{ancre}"><tr><th scope="rowgroup" colspan="4" class="groupe">{titre}</th></tr>')
        for cle, question, nous, source in lignes:
            if cle == "assistants":
                nous = assistants(nous)
            corps.append(f"""<tr class="critere" data-critere="{cle}"><th scope="row">{question}</th>
<td>{nous}<a class="preuve" href="{source}" aria-label="{question}, source Ecleptic">↗</a></td>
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
    intro = (fiche["introduction"] if slug else
             "Choisis deux logiciels pour coach sportif parmi 14. Compare avec Ecleptic le suivi, les programmes et les tarifs pour 5, 10, 20 ou 40 élèves.")
    lettres = "".join(f'<i style="--i:{i}">{escape(c)}</i>' for i, c in enumerate(fiche["nom"]))
    accroche = (f'<h1 aria-label="Ecleptic face à {nom}">Ecleptic face à <em aria-hidden="true">{lettres}</em></h1>'
                if slug else '<h1>Comparateur de <em>consoles coach</em></h1>')
    surtitre = (f'<a href="{C.COMPARATIF}">← Comparateur de consoles coach</a>' if slug else
                "Logiciels de coaching sportif")
    raccourcis = "".join(f'<a href="#{ancre}">{label}</a>' for ancre, label in
                         (("prix", "Prix par effectif"), ("suivi", "Suivi"), ("programmes", "Programmes"),
                          ("nutrition", "Nutrition"), ("ia", "IA"), ("gestion", "Gestion"), ("offre", "Offre")))
    corps = f"""<div class="comparatif wrap">
<section class="intro center">
<p class="label">{surtitre}</p>
{accroche}
<p class="lead">{escape(intro)}</p>
<div class="raccourcis">{raccourcis}</div>
<p class="note lecture">22 critères · Relevés des 19 et 20/12/2026 · Une donnée manquante ne signifie pas que la fonction est absente.</p>
</section>
<p class="hors-ecran" role="status"></p>
{tableau(marques, fondateurs)}
<p class="note methode">Consultations des 19 et 20/12/2026. La langue du site et la devise ne garantissent pas le pays de l’offre. Les numéros ouvrent leurs sources, les flèches celles d’Ecleptic. « Non indiqué sur son site » signifie que nous n’avons pas trouvé l’information dans les pages consultées. La fonction peut exister. <a href="mailto:contact@ecleptic.app">Signaler une correction</a></p>
{prix(marques, fondateurs) if slug else panorama(fondateurs)}
<section class="center section"><h2>Le mieux, c’est d’essayer.</h2>{C.cta("bas")}</section>
</div>"""
    return titre, intro, corps
