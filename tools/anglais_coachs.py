"""Miroir anglais des pages de la console, sans traduction des données techniques."""
import html
import json
import re
from urllib.parse import quote
from pathlib import Path
import site_coachs as C

TEXTES = json.loads((Path(__file__).parent / "en/coachs_site.json").read_text())
LIBELLES = sorted(TEXTES, key=len, reverse=True)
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
    C.CHANGER: "Preview a list of contacts in your browser, match columns, identify duplicates and prepare your move to Ecleptic Coach.",
    C.HOME: "Adjust your next session using the data your client shares. Connect your own AI, plan training and manage bookings and payments.",
    C.PRICING: "Compare Starter, Solo, Pro and Studio, estimate monthly fees in France and check international trial terms.",
    C.COMPARATIF: "Compare programs, tracking and prices for 5, 10, 20 or 40 clients across 14 coaching platforms and Ecleptic.",
}


def chemin(path):
    if not path.startswith(C.HOME):
        return EXTERNES.get(path, path)
    if path.endswith(".html"):
        return EXTERNES.get(path, RACINE + "guides/")
    return RACINE + "/".join(CHEMINS.get(part, part) for part in path[len(C.HOME):].split("/"))


def texte(value):
    key = " ".join(html.unescape(value).split())
    if not key:
        return value
    if ", source " in key:
        label, ref = key.split(", source ", 1)
        for name in LIBELLES:
            if label == name or label.startswith(name + " "):
                label = TEXTES[name] + label[len(name):]
                break
        return label.replace("Prix ", "Price ") + ", source " + ref.replace(" sur ", " on ")
    for fr, en in (("Données fictives · Agrandir", "Fictional data · Enlarge"),):
        if key.endswith(" · " + fr):
            return texte(key[:-len(fr)-3]) + " · " + en
    trad = TEXTES.get(key, re.sub(r"(\d),(\d{2})(?= €|$)", r"\1.\2", key))
    return (" " if value[0].isspace() else "") + html.escape(trad, quote=False) + (" " if value[-1].isspace() else "")


def traduire(body):
    def lien(m):
        url = html.unescape(m[1])
        if url.endswith("?q=" + quote(C.QUESTION_IA)):
            url = url.replace(quote(C.QUESTION_IA), quote(TEXTES[C.QUESTION_IA]))
        base, sep, ancre = url.partition("#")
        if base == "/cgv-coachs.html" and sep:
            return m[0]
        return 'href="' + html.escape(chemin(base) + sep + ancre) + '"'

    def balise(tag):
        tag = re.sub(r'href="([^"]+)"', lien, tag)
        return re.sub(r'(aria-label|alt|title)="([^"]+)"',
                      lambda m: m[1] + '="' + texte(m[2]).replace('"', '&quot;') + '"', tag)
    return "".join(balise(part) if part.startswith("<") else texte(part)
                   for part in re.split("(<[^>]+>)", body))


def meta(path, titre, description, body):
    title = TITRES.get(path)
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
    desc = DESCRIPTIONS.get(path) or (re.sub("<[^>]+>", " ", lead[1]) if lead else texte(description))
    if path.startswith(C.HOME + "fonctionnalites/") and path not in TITRES:
        desc = re.search("<em>(.*?)</em>", body)[1] + " " + desc
    return title, html.unescape(desc)


def structure(graph, site):
    for obj in graph:
        if obj["@type"] == "BreadcrumbList":
            for crumb in obj["itemListElement"]:
                crumb["item"] = site + chemin(crumb["item"][len(site):])
                crumb["name"] = TEXTES.get(crumb["name"], crumb["name"])
        if obj["@type"] == "SoftwareApplication":
            obj["url"] = site + RACINE
            for offer in obj["offers"]:
                offer["name"] = offer["name"].replace("Fondateur", "Founder")
                offer["url"] = site + chemin(C.PRICING)
                offer["eligibleRegion"] = "FR"
        if obj["@type"] == "CollectionPage" and obj["url"] == site + C.COMPARATIF:
            obj.update(url=site + chemin(C.COMPARATIF), inLanguage="en")
            for item in obj["mainEntity"]["itemListElement"]:
                item["url"] = site + chemin(item["url"][len(site):])
