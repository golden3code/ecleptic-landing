"""Traduction des pages Coach à partir du gabarit français. Les données restent intactes."""
import html
import json
import re
from urllib.parse import quote
from pathlib import Path
import site_coachs as C
import intl_coachs as intl
import i18n as I

TEXTES = json.loads((Path(__file__).parent / "en/coachs_site.json").read_text())
RACINE = "/en/coaches/"
CHEMINS = {
    "fonctionnalites": "features", "programmes": "programs", "suivi": "client-tracking",
    "paiements": "payments", "agenda": "bookings", "messagerie": "messages",
    "bilans": "check-ins", "page-publique": "public-page", "appli": "client-app",
    "equipe": "teams", "ia": "ai", "tarifs": "pricing", "comparatifs": "compare",
    "pour": "for", "independants": "independent-trainers", "en-ligne": "online-coaches",
    "salles-et-studios": "gyms-and-studios", "preparation-physique": "strength-and-conditioning",
    "ecoles": "schools", "nouveautes": "whats-new", "outils": "tools", "revenus": "income",
    "tarif-horaire": "hourly-rate", "seuils-tva-urssaf": "french-vat-and-contributions",
    "changer-de-console": "switch-platforms",
}
EXTERNES = {
    "/": "/en/", "/a-propos.html": "/en/about.html", "/mentions-legales.html": "/en/legal-notice.html",
    "/confidentialite.html": "/en/privacy.html", "/cgv-coachs.html": "/cgv-coachs-international-en.html",
    "/assistant-ia-coachs.html": "/en/coach-ai-assistant.html", "/api-coachs.html": "/en/coach-api.html",
    "/methode/age-biologique.html": "/en/method/biological-age.html",
    "/methode/readiness-score.html": "/en/method/readiness-score.html",
}
TITRES = {
    C.CHANGER: "Switch coaching platforms with a CSV file",
    C.HOME: "Personal training software", C.PRICING: "Personal training software pricing",
    C.COMPARATIF: "Compare 14 personal training platforms", C.HOME+"ia/": "AI assistants for personal trainers",
    C.HOME+"pour/": "Coaching software by profession", C.HOME+"fonctionnalites/": "Personal training features",
    C.HOME+"outils/": "Free calculators for personal trainers", C.DEMO: "Book a 25-minute demo",
    C.HOME+"nouveautes/": "What’s new in Ecleptic Coach",
}
DESCRIPTIONS = {
    C.CHANGER: "Check contacts for duplicates before importing them, and prepare training program and coach profile notes from your CSV files.",
    C.HOME: "Adjust your next session using the data your client shares. Connect your own AI, plan training and manage bookings and payments.",
    C.PRICING: "Compare Starter, Solo, Pro and Studio, estimate monthly fees in France and check international trial terms.",
    C.COMPARATIF: "Compare programs, tracking and prices for 10, 20 or 40 clients across 14 coaching platforms and Ecleptic.",
}


def chemin(path, lang="en", guides=None):
    if lang == "fr":
        return path
    if not path.startswith(C.HOME):
        return EXTERNES.get(path, path)
    if path.endswith(".html"):
        return (guides or {}).get(path, chemin(C.GUIDES, lang))
    if lang != "en":
        return intl.chemin(path, lang)
    return RACINE + "/".join(CHEMINS.get(part, part) for part in path[len(C.HOME):].split("/"))


def libelle(value, lang):
    if lang == "fr":
        return value
    return (TEXTES if lang == "en" else intl.textes(lang)).get(value, value)


def texte(value, lang="en"):
    key = " ".join(html.unescape(value).split())
    if not key:
        return value
    if lang == "fr":
        return value
    if ", source " in key:
        label, ref = key.split(", source ", 1)
        mots = label.split()
        catalogue = TEXTES if lang == "en" else intl.textes(lang)
        for i in range(len(mots), 0, -1):
            name = " ".join(mots[:i])
            if name in catalogue:
                label = catalogue[name] + label[len(name):]
                break
        if lang == "en":
            return label.replace("Prix ", "Price ") + ", source " + ref.replace(" sur ", " on ")
        return label + ", " + catalogue["source"] + " " + ref.replace(" sur ", " " + catalogue["sur"] + " ")
    suffixe = " · Données fictives · Agrandir"
    if key.endswith(suffixe):
        return texte(key[:-len(suffixe)], lang) + " · " + libelle(suffixe[3:], lang)
    trad = libelle(key, lang)
    if lang == "en" and trad == key:
        trad = re.sub(r"(\d),(\d{2})(?= €|$)", r"\1.\2", key)
    return (" " if value[0].isspace() else "") + html.escape(trad, quote=False) + (" " if value[-1].isspace() else "")


def traduire(body, lang="en", guides=None):
    if lang == "fr":
        return body

    # Ne pas promettre un article précis quand le lien mène à l'index dans cette langue.
    if guides is not None:
        body = re.sub(r'href="(/coachs/[-a-z0-9]+\.html)">Lire le guide(?: associé)? →</a>',
                      lambda m: m[0] if m[1] in guides else f'href="{C.GUIDES}">Guides</a>',
                      body)

    def lien(m):
        url = html.unescape(m[1])
        if url.endswith("?q=" + quote(C.QUESTION_IA)):
            url = url.replace(quote(C.QUESTION_IA), quote(libelle(C.QUESTION_IA, lang)))
        base, sep, ancre = url.partition("#")
        if base == "/cgv-coachs.html" and sep:
            return m[0]
        return 'href="' + html.escape(chemin(base, lang, guides) + sep + ancre) + '"'

    def balise(tag):
        tag = re.sub(r'href="([^"]+)"', lien, tag)
        return re.sub(r'(aria-label|alt|title)="([^"]+)"',
                      lambda m: m[1] + '="' + texte(m[2], lang).replace('"', '&quot;') + '"', tag)
    return "".join(balise(part) if part.startswith("<") else texte(part, lang)
                   for part in re.split("(<[^>]+>)", body))


def meta(path, titre, description, body, lang="en"):
    title = TITRES.get(path) if lang == "en" else intl.titre(path, titre, lang)
    if not title:
        if path.startswith(C.COMPARATIF):
            title = titre.replace("prix et fonctionnalités", "pricing and features")
        elif path.startswith(C.HOME + "ia/"):
            title = "Connect " + titre.split()[1] + " to Ecleptic Coach"
        elif " · " in titre:
            title = "Coaching software for " + texte(titre.split(" · ")[-1])
        else:
            title = texte(titre.removesuffix(" pour coach sportif")) + " for personal trainers"
    lead = re.search(r'<p class="lead">(.*?)</p>', body, re.S)
    desc = (DESCRIPTIONS.get(path) if lang == "en" else intl.description(path, lang))
    desc = desc or (re.sub("<[^>]+>", " ", lead[1]) if lead else texte(description, lang))
    if path.startswith(C.HOME + "fonctionnalites/") and path not in TITRES:
        desc = re.search("<em>(.*?)</em>", body)[1] + " " + desc
    return title, html.unescape(desc)


def structure(graph, site, lang="en"):
    for obj in graph:
        if obj["@type"] == "BreadcrumbList":
            for crumb in obj["itemListElement"]:
                crumb["item"] = site + chemin(crumb["item"][len(site):], lang)
                crumb["name"] = libelle(crumb["name"], lang)
        if obj["@type"] == "SoftwareApplication":
            obj["url"] = site + chemin(C.HOME, lang)
            for offer in obj["offers"]:
                offer["name"] = offer["name"].replace("Fondateur", "Founder" if lang == "en" else libelle("Fondateur", lang))
                for periode in ("À l’année", "Au mois"):
                    offer["name"] = offer["name"].replace(periode, libelle(periode, lang))
                offer["url"] = site + chemin(C.PRICING, lang)
                offer["eligibleRegion"] = "FR"
        if obj["@type"] == "CollectionPage" and obj["url"] == site + C.COMPARATIF:
            obj.update(url=site + chemin(C.COMPARATIF, lang), inLanguage=I.HTML_LANG.get(lang, lang))
            for item in obj["mainEntity"]["itemListElement"]:
                item["url"] = site + chemin(item["url"][len(site):], lang)
