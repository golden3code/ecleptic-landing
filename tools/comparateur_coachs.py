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
        ("assistants", "Assistants reliés", "Claude, ChatGPT et Gemini avec ton propre compte.", IA),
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
        if not valeur["sources"] or valeur["texte"] == "" or len(set(valeur["sources"])) != len(valeur["sources"]):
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


def selection(slug, nom):
    liens = []
    for autre, fiche in FICHES.items():
        actif = ' aria-current="true"' if autre == slug else ''
        liens.append(f'<li><a href="{chemin(autre)}"{actif}>{logo(autre)}{escape(fiche["nom"])}</a></li>')
    return f"""<details class="choix-marque">
<summary aria-label="Comparer avec {nom}, changer de logiciel">{logo(slug)}<span>{nom}</span></summary>
<ul aria-label="Choisir le logiciel à comparer">{''.join(liens)}</ul></details>"""


def references(fiche, valeur, libelle):
    liens = []
    for numero in valeur["sources"]:
        url = fiche["sources"][str(numero)]
        hote = urlsplit(url).hostname
        label = f"{libelle}, source {numero} sur {hote}"
        liens.append(f'<a href="{escape(url)}" rel="noreferrer" aria-label="{label}" title="{label}">{numero}</a>')
    return '<sup class="refs">' + "".join(liens) + '</sup>'


def assistants(texte):
    for nom in C.ASSISTANTS:
        image = f'<img src="/assets/coachs/{nom.lower()}.svg" alt="" width="17" height="17">'
        texte = texte.replace(nom, f'<span class="assistant">{image}{nom}</span>')
    return texte


def prix(fiche, fondateurs):
    tarif = fiche["tarif"]
    lignes = []
    for nombre in EFFECTIFS:
        plan, _, promo, normal = next(p for p in C.PLANS if p[1] is None or nombre <= p[1])
        public = C.money(normal) + " €"
        montant = (f'<span data-founder>{C.money(promo)} €</span><span class="tarif-normal">{public}</span>'
                   if fondateurs else public)
        lignes.append(f"""<tr><th scope="row">{nombre} élèves</th><td>{plan} · {montant}</td>
<td>{escape(tarif["exemples"][str(nombre)])}</td></tr>""")
    offre = (f'<p class="note" data-founder>Tarif Fondateur. 15 jours d’essai puis 30 jours offerts sous conditions.</p>{C.CONDITIONS}'
             if fondateurs else "")
    mention = '<span data-founder> · Fondateur</span>' if fondateurs else ''
    return f"""<section class="section" id="prix">
<h2>L’esprit de <em>compétition</em>,<br>jusque dans le prix.</h2>
<p class="lead">Quel abonnement couvre ton nombre d’élèves&nbsp;?</p>
<p class="note">Montants par mois avant options et frais d’encaissement. Les fonctions incluses, les devises, les taxes et les durées d’engagement peuvent différer.</p>
<table class="couts"><caption>Exemples pour un coach</caption><thead><tr>
<th scope="col">Effectif</th><th scope="col">Ecleptic<small>France · Mensuel TTC{mention}</small></th>
<th scope="col">{escape(fiche["nom"])}<small>{escape(tarif["marche"])} · {escape(tarif["base"])}</small></th>
</tr></thead><tbody>{''.join(lignes)}</tbody></table>
<div class="conditions-prix"><div><h3>Ecleptic</h3>{offre}
<p class="note">Sur les paiements en ligne, ajoute 1 % de frais de service et les frais Stripe. Pour 2 000 € encaissés, cela représente 20 € en plus de l’abonnement, avant Stripe.</p>
<a class="link" href="{C.PRICING}">Nos tarifs et conditions →</a></div>
<div><h3>{escape(fiche["nom"])}</h3><p class="note">{escape(tarif["texte"])}{references(fiche, tarif, "Tarifs")}</p></div></div></section>"""


def tableau(slug, fiche):
    nom = escape(fiche["nom"])
    corps = []
    for ancre, titre, lignes in GROUPES:
        corps.append(f'<tbody id="{ancre}"><tr><th scope="rowgroup" colspan="3" class="groupe">{titre}</th></tr>')
        for cle, question, nous, source in lignes:
            valeur = fiche["criteres"][cle]
            autre = (escape(valeur["texte"]) if valeur["texte"] else
                     '<span class="inconnu">Non indiqué sur son site</span>')
            liens = references(fiche, valeur, question)
            if cle == "assistants":
                nous, autre = assistants(nous), assistants(autre)
            corps.append(f"""<tr class="critere"><th scope="row">{question}</th>
<td>{nous}<a class="preuve" href="{source}" aria-label="{question}, source Ecleptic">↗</a></td>
<td>{autre}{liens}</td></tr>""")
        corps.append('</tbody>')
    return f"""<table class="duel" id="tableau">
<caption>Comparatif des fonctions Ecleptic et {nom}</caption>
<thead><tr><th scope="col"><span class="label">Tu compares</span><span>Choisis le logiciel de droite.</span></th>
<th scope="col">{logo('')}Ecleptic</th>
<th scope="col">{selection(slug, nom)}</th></tr></thead>
{''.join(corps)}</table>"""


def page(slug, fondateurs):
    selectionnee = slug or MARQUES[0]
    fiche = FICHES[selectionnee]
    nom = escape(fiche["nom"])
    titre = "Ecleptic face à " + fiche["nom"] if slug else "Comparatif de logiciels pour coachs sportifs"
    intro = (fiche["introduction"] if slug else
             "Choisis ta console et compare le suivi de tes élèves, les programmes et le coût de ton abonnement.")
    date_releve = date.fromisoformat(fiche["date"]).strftime("%d/%m/%Y")
    lettres = "".join(f'<i style="--i:{i}">{escape(c)}</i>' for i, c in enumerate(fiche["nom"]))
    raccourcis = "".join(f'<a href="#{ancre}">{label}</a>' for ancre, label in
                         (("prix", "Prix par effectif"), ("suivi", "Suivi"), ("programmes", "Programmes"),
                          ("nutrition", "Nutrition"), ("ia", "IA"), ("gestion", "Gestion"), ("offre", "Offre")))
    corps = f"""<div class="comparatif wrap">
<section class="intro center">
<p class="label">Comparatif · 14 logiciels</p>
<h1 aria-label="Ecleptic face à {nom}">Ecleptic face à <em aria-hidden="true">{lettres}</em></h1>
<p class="lead">{escape(intro)}</p>
<div class="raccourcis">{raccourcis}</div>
<p class="note lecture">22 critères · Sources du {date_releve} · Une donnée manquante ne signifie pas que la fonction est absente.</p>
</section>
{tableau(selectionnee, fiche)}
<p class="note methode">Relevé du {date_releve} sur les sites des éditeurs. Les numéros ouvrent les sources de {nom}, les flèches celles d’Ecleptic. « Non indiqué sur son site » signifie que nous n’avons pas trouvé l’information dans les pages consultées. La fonction peut exister. <a href="mailto:contact@ecleptic.app">Signaler une correction</a></p>
{prix(fiche, fondateurs)}
<section class="center section"><h2>Le mieux, c’est d’essayer.</h2>{C.cta("bas")}</section>
</div>"""
    return titre, intro, corps
