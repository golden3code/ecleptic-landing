"""Pages publiques d'Ecleptic Coach, générées avec le Journal."""
from datetime import date
from pathlib import Path
from urllib.parse import quote
from zlib import crc32

HOME = "/coachs/"
PRICING = "/coachs/tarifs/"
COMPARATIF = "/coachs/comparatifs/"
GUIDES = "/coachs/guides/"
LOGIN = "https://coach.ecleptic.health/connexion"
TRIAL = LOGIN + "?inscription=1"
DEMO = HOME + "demo/"
CHANGER = HOME + "changer-de-console/"
CALENDRIER = "https://calendar.app.google/8Qans2NdSGmFuLDa8"
LOGO = "/assets/coachs/logo-ecleptic-transparent.png"
ASSISTANTS = ("Claude", "ChatGPT", "Gemini")
END = date(2027, 1, 31)
# Nom, plafond, prix fondateur et prix public mensuels en centimes.
PLANS = (("Starter", 10, 2499, 2999), ("Solo", 20, 3299, 3999),
         ("Pro", 40, 3999, 4799), ("Studio", None, 4499, 5399))
# Prix à l’année des mêmes paliers, en centimes, facturés une fois par an : 12 fois le prix fondateur,
# le même pour tous les coachs, pendant et après l’offre Fondateurs (décision du 28/12/2026).
ANNUELS = (29988, 39588, 47988, 53988)
FEATURES = (
    ("programmes", "Programmes", "Construis une semaine de séances et adapte-la à chaque élève.", "M7 7v10M4 10v4M17 7v10M20 10v4M7 12h10"),
    ("nutrition", "Nutrition", "Prépare un plan alimentaire à partir de tes recettes.", "M7.5 3.5v17M5 3.5v4a2.5 2.5 0 0 0 5 0v-4M17.5 20.5v-7H15q0-7 2.5-10z"),
    ("suivi", "Suivi des élèves", "Consulte les données que ton élève choisit de partager.", "M3 12.5h4L9.5 6l4.5 12 2.5-5.5H21"),
    ("agenda", "Agenda et réservation", "Ouvre des créneaux et choisis les demandes à valider.", "M4 5h16v15H4zM4 10h16M8 3v4M16 3v4"),
    ("messagerie", "Messagerie", "Une messagerie pro, à part de ton WhatsApp perso.", "M4 5h16v11H10l-5 4v-4H4z"),
    ("paiements", "Paiements et factures", "Encaisse un pack de séances et retrouve sa facture.", "M3 6h18v12H3zM3 10h18M7 15h4"),
    ("bilans", "Bilans et questionnaires", "Le bilan de la semaine, rempli par ton élève.", "M5 5h14v16H5zM9 5V3h6v2M9 13l2 2 4-5"),
    ("page-publique", "Page publique", "Ta page, tes formules, ta prise de rendez-vous.", "M3 12h18M12 3a9 9 0 1 1 0 18 9 9 0 0 1 0-18M12 3q7 9 0 18-7-9 0-18"),
)
FEATURES_BY_NAME = {s: desc for s, _, desc, _ in FEATURES}
TRIAL_FAQ = ("Comment fonctionne l’essai gratuit ?",
             "Tu as 15 jours sans carte bancaire dès l’envoi de ton dossier. Tu peux suivre 5 élèves avant le contrôle de ta carte professionnelle, puis 10.")
FEES_FAQ = ("Quels frais s’ajoutent à l’abonnement ?",
            "Sur chaque paiement encaissé via Ecleptic, tu paies 1 % de frais de service en plus des frais Stripe. Cela concerne les séances, packs, abonnements, cours et factures réglées en ligne.")
TEAM_FAQ = ("Puis-je partager un abonnement Studio ?",
            "Studio couvre un seul coach, sans plafond d’élèves dans les limites d’un usage raisonnable. Pour travailler à plusieurs, chaque coach a son abonnement ou un siège de l’offre Équipe.")
APP_FAQ = ("Mes élèves doivent-ils payer ?",
           "Non. L’appli est gratuite pour eux. Ils choisissent les informations qu’ils partagent avec toi et peuvent retirer leur accord à tout moment.")
CANCEL_FAQ = ("Y a-t-il un engagement ?",
              "Au mois, aucun : tu résilies quand tu veux et ton abonnement prend fin à la fin du mois payé. À l’année, tu paies 12 mois d’avance ; si tu résilies, il prend fin à la fin de l’année payée.")
# Les montants suivent ANNUELS (Starter) ; les catalogues des autres langues reprennent cette phrase.
ANNUAL_FAQ = ("Puis-je payer à l’année ?",
              "Oui. Tu paies 12 mois en une fois : 299,88 € pour Starter, soit 24,99 € par mois. "
              "Ton prix reste bloqué tant que tu gardes le même palier.")
FAQ_PRICING = (TRIAL_FAQ, ANNUAL_FAQ, CANCEL_FAQ, APP_FAQ, TEAM_FAQ, FEES_FAQ)
FAQ_HOME = (
    (TRIAL_FAQ[0], "Dès l’envoi de ton dossier, tu as 15 jours pour tester Ecleptic sans carte bancaire. Tu peux suivre jusqu’à 5 élèves, puis 10 après validation de ta carte professionnelle."),
    (APP_FAQ[0], "Non. Tes élèves reçoivent tes séances et remplissent leurs bilans gratuitement dans l’appli Ecleptic. Chacun choisit ce qu’il partage avec toi et peut retirer son accord à tout moment."),
    ("Faut-il déjà avoir un compte chez un assistant IA ?", "Non. Tu peux préparer tes séances sans IA. Si tu veux relier ton compte Claude, ChatGPT ou Gemini, le connecteur est inclus dès l’essai. L’accès dépend de ton forfait et de ton pays."),
    ("Que puis-je reprendre de mon ancien logiciel ?", "Tes contacts. Avant même de t’inscrire, tu peux repérer les doublons dans ton fichier CSV. Importe ensuite tes contacts comme prospects et choisis qui inviter. Les programmes, paiements et historiques ne sont pas transférés."),
    (TEAM_FAQ[0], "Studio couvre un seul coach, sans plafond d’élèves dans les limites d’un usage raisonnable. Pour travailler à plusieurs, chaque coach peut garder son abonnement ou bénéficier d’un siège de l’offre Équipe."),
    (FEES_FAQ[0], "Sur chaque paiement encaissé via Ecleptic, tu paies 1 % de frais de service en plus des frais Stripe. Si tu rembourses un élève, Ecleptic te restitue la part correspondante de ses frais de service."),
    CANCEL_FAQ,
)


def redirect(lang, target, site, csp):
    label = "Découvrir Ecleptic Coach" if lang == "fr" else "Explore Ecleptic Coach"
    return f"""<!doctype html>
<html lang="{lang}"><head>
<meta charset="utf-8">
{csp}
<title>Ecleptic Coach</title>
<link rel="canonical" href="{site}{target}">
<script>location.replace("{target}" + location.search + location.hash)</script>
<noscript><meta http-equiv="refresh" content="0;url={target}"></noscript>
</head><body><a href="{target}">{label}</a></body></html>
"""


def money(cents, lang="fr"):
    value = f"{cents // 100}.{cents % 100:02d}"
    return value.replace(".", ",") if lang == "fr" else value


def euros(cents, lang="fr"):
    """Un montant dans une phrase, écrit comme dans le reste de chaque langue du site."""
    if lang == "en":
        return "€" + money(cents, "en")
    if lang in ("nl", "pt"):
        return "€ " + money(cents)
    return money(cents) + ("&nbsp;€" if lang == "fr" else " €")


def phrase(texte, lang="fr", **montants):
    """Phrase qui contient des prix : traduite d’abord par le catalogue de la langue, montants ensuite."""
    if lang == "fr":
        texte = texte.replace(" :", "&nbsp;:")
    else:
        import anglais_coachs
        texte = anglais_coachs.libelle(texte, lang)
    return texte.format(**{nom: euros(cents, lang) for nom, cents in montants.items()})


def schema(site, path, title, faq, founders):
    crumbs = [("Ecleptic", "/"), ("Ecleptic Coach", HOME)]
    if path.startswith(COMPARATIF) and path != COMPARATIF:
        crumbs.append(("Comparatif", COMPARATIF))
    for folder, label in (("fonctionnalites", "Fonctions"), ("ia", "Ton IA"), ("pour", "Métiers"), ("outils", "Outils")):
        parent = HOME + folder + "/"
        if path.startswith(parent) and path != parent:
            crumbs.append((label, parent))
    if path != HOME:
        crumbs.append((title, path))
    items = [{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i, "name": label, "item": site + url}
        for i, (label, url) in enumerate(crumbs, 1)]}]
    if faq:
        items.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in faq]})
        def periode(cents, unite):
            # Prix d’un abonnement : pour un mois (MON) ou pour une année (ANN), codes UN/CEFACT.
            return {"@type": "UnitPriceSpecification", "price": money(cents, "en"), "priceCurrency": "EUR",
                    "referenceQuantity": {"@type": "QuantitativeValue", "value": 1, "unitCode": unite}}
        # L’année d’abord, comme sur la page des tarifs ; même prix pour tous, pendant et après l’offre Fondateurs.
        offers = [{"@type": "Offer", "name": name + " · À l’année", "url": site + PRICING, "priceCurrency": "EUR",
                   "price": money(total, "en"), "priceSpecification": periode(total, "ANN")}
                  for (name, *_), total in zip(PLANS, ANNUELS)]
        for name, _, promo, public in PLANS:
            prix = promo if founders else public
            offer = {"@type": "Offer", "name": name + " · Au mois", "url": site + PRICING,
                     "priceCurrency": "EUR", "price": money(prix, "en"), "priceSpecification": periode(prix, "MON")}
            if founders:
                offer.update(priceValidUntil=END.isoformat(), eligibleRegion="FR", name=name + " Fondateur · Au mois")
            offers.append(offer)
        items.append({"@context": "https://schema.org", "@type": "SoftwareApplication",
                      "name": "Ecleptic Coach", "applicationCategory": "BusinessApplication",
                      "operatingSystem": "Web", "url": site + HOME, "offers": offers})
    return items


def asset(page, filename):
    """Éviter de mélanger l’ancien suivi et le nouveau HTML sur les pages remaniées."""
    url = "/assets/coachs/" + filename
    if (page not in (HOME, PRICING) and not page.startswith(COMPARATIF)
            and filename not in ("site.css", "site.js", "bandeau.css", "bandeau.js", "calcul.js", "import.js", "import.css")):
        return url
    source = Path(__file__).resolve().parent.parent / url.lstrip("/")
    return f"{url}?v={crc32(source.read_bytes()):08x}"


def brand():
    return f'<a class="brand" href="{HOME}"><img src="{LOGO}" alt="">Ecleptic <b>Coach</b></a>'


def langues(lang, chemins, guide=False, replis=()):
    def drapeau(code):
        return f'<span class="flag flag-{code}" aria-hidden="true"></span>'

    action = {"fr": "changer de langue", "en": "change language", "es": "cambiar de idioma",
              "de": "Sprache ändern", "it": "cambia lingua", "nl": "taal wijzigen", "pt": "mudar idioma"}
    label = f"{lang.upper()}, {action[lang]}"
    liens = []
    noms = {"fr": "Français", "en": "English", "es": "Español", "de": "Deutsch",
            "it": "Italiano", "nl": "Nederlands", "pt": "Português"}
    for code, nom in noms.items():
        if not chemins.get(code):
            continue
        url = chemins[code] if guide else f"{chemins[code]}?lang={code}"
        langue = "pt-BR" if code == "pt" else code
        actif = ' aria-current="page"' if lang == code else ""
        if code in replis:
            nom += " · " + replis[code]
        liens.append(f'<a lang="{langue}" hreflang="{code}" data-setlang="{code}" href="{url}"{actif}>{drapeau(code)}{nom}</a>')
    icone = drapeau(lang)
    return f"""<details class="languages">
<summary aria-label="{label}">{icone}{lang.upper()}</summary>
<div>{"".join(liens)}</div></details>"""


def libelle_fonction(slug, label):
    # L’accueil et la navigation s’adressent directement au coach.
    return "Ton site web" if slug == "page-publique" else label


def nav(path, *, guide=False, lang="fr"):
    # Réutiliser les dessins et les couleurs des pages de destination.
    import comparateur_coachs
    import fonctions_coachs
    tons = {slug: ton for slug, ton, *_ in fonctions_coachs.ORBITES}
    pictos = {**comparateur_coachs.PICTOS, **PICTOS, **fonctions_coachs.PICTOS,
              "calcul": "M5 2h14v20H5zM8 6h8M9 11h.2M12 11h.2M15 11h.2M9 15h.2M12 15h.2M15 15v4M9 19h.2M12 19h.2"}

    def link(url, label):
        current = ' aria-current="page"' if path == url and not guide else (
            ' aria-current="location"' if path.startswith(url) else '')
        if path == HOME and url == PRICING:
            current += ' id="tarifs"'
        return f'<a href="{url}"{current}>{label}</a>'

    def entree(url, titre, aide, dessin, ton):
        return (f'<a class="entree-menu" href="{url}">'
                f'<svg class="picto-menu {ton}" aria-hidden="true" viewBox="0 0 24 24"><path d="{pictos[dessin]}"/></svg>'
                f'<span>{titre}<small>{aide}</small></span></a>')

    libelles = {slug: libelle_fonction(slug, nom) for slug, nom, *_ in FEATURES}
    libelles.update({"sport-map": "Sport Map", "appli": "L'appli de l'élève",
                     "equipe": "Équipe et studios", "integrations": "Intégrations"})

    def group(title, sections, suite=""):
        liens = "".join(entree(f"{HOME}fonctionnalites/{slug}/", libelles[slug], aide, slug, tons[slug])
                        for slug, aide in sections)
        return f'<div><p class="label">{title}</p>{liens}{suite}</div>'

    trial = f'<a class="btn" data-essai="barre" href="{TRIAL}">Essai gratuit</a>'
    def rubrique(url, nom, titre, liens):
        return f"""<div class="rubrique">{link(url, nom)}
<details><summary aria-label="{titre}"></summary>
<div class="panel"><div class="wrap">{liens}</div></div></details></div>"""

    def raccourcis(url, nom, titre, entrees, local=False):
        cible = "" if local else url
        liens = "".join(entree(cible + ancre, texte, aide, dessin, ton)
                        for ancre, texte, aide, dessin, ton in entrees)
        return rubrique(url, nom, titre, liens)

    fonctions = rubrique(HOME + "fonctionnalites/", "Fonctions", "Ouvrir le menu Fonctions",
        group("Entraîner et suivre", (
            ("programmes", "Séances sur mesure"),
            ("nutrition", "Recettes et plans alimentaires"),
            ("suivi", "Sommeil et récupération"),
            ("bilans", "Retours de la semaine"))) +
        group("Gérer ton activité", (
            ("agenda", "Créneaux et demandes"),
            ("messagerie", "Échanges avec tes élèves"),
            ("paiements", "Encaissements en ligne"),
            ("page-publique", "Ta vitrine et tes offres"))) +
        group("Autour de la console", (
            ("sport-map", "Ta visibilité sur la carte"),
            ("appli", "Séances sur mobile"),
            ("equipe", "Accès de chaque coach"),
            ("integrations", "Agendas, Zapier et API")),
            f'<a class="link" href="{HOME}fonctionnalites/">Toutes les fonctions →</a>'))
    # Sur un comparatif, une ancre locale garde les logiciels et l’effectif choisis.
    comparatif = raccourcis(COMPARATIF, "Comparatif", "Ouvrir le menu Comparatif", (
        ("#prix", "Prix par effectif", "10, 20 ou 40 élèves", "effectifs", "honey"),
        ("#suivi", "Suivi", "Sommeil et récupération", "suivi", tons["suivi"]),
        ("#programmes", "Programmes", "Exercices, machines et sports", "programmes", tons["programmes"]),
        ("#nutrition", "Nutrition", "Recettes et compléments", "nutrition", tons["nutrition"]),
        ("#ia", "IA", "Assistants et limites", "assistants", "amber"),
        ("#gestion", "Gestion", "Réservations et paiements", "paiements", tons["paiements"]),
        ("#offre", "Offre", "Essai et fonctions incluses", "chrono", "ivory")),
        local=path.startswith(COMPARATIF))
    offre_fr = path == PRICING and lang == "fr"
    pictos["questions"] = "M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18M9.5 9.5a2.5 2.5 0 1 1 4 2L12 13v.75M12 17h.01"
    prix = raccourcis(PRICING, "Offre", "Ouvrir le menu Offre", (
        ("#offre" if offre_fr else "", "Voir les formules", "De Starter à Studio", "fonctions", "honey"),
        ("#questions", "Questions fréquentes", "Essai, frais et engagement", "questions", "copper") if offre_fr else
        ("#estimation", "Estimer mon budget", "Ton coût mensuel", "calcul", "copper"),
        ("#inclus", "Ce qui est inclus", "Fonctions et limites", "ok", "ivory")), local=offre_fr)
    return f"""<a class="skip" href="#contenu">Aller au contenu</a>
<header class="bandeau"><div class="top">{brand()}
<button type="button" class="toggle" aria-expanded="false" aria-controls="menu">Menu <span aria-hidden="true">☰</span></button>
<nav id="menu" aria-label="Site coachs">
{fonctions}
{comparatif}{prix}{link(CHANGER, "Import")}<!--langues-->{link(GUIDES, "Guides")}
<a class="login" href="{LOGIN}">Se connecter</a>
</nav>{trial}</div></header>"""


def footer():
    features = "".join(f'<li><a href="{HOME}fonctionnalites/{s}/">{n}</a></li>' for s, n, _, _ in FEATURES[:6])
    ai = "".join(f'<li><a href="{HOME}ia/{n.lower()}/">{n}</a></li>' for n in ASSISTANTS)
    return f"""<footer><div class="wrap">
<div class="cols"><div>{brand()}<p>La console des coachs sportifs.<br>L'appli de leurs élèves.</p></div>
<div><h2 class="label">Fonctions</h2><ul>{features}</ul></div>
<div><h2 class="label">Ton IA</h2><ul>{ai}</ul></div>
<div><h2 class="label">Ressources</h2><ul>
<li><a href="{COMPARATIF}">Comparatif</a></li>
<li><a href="{CHANGER}">Changer de console</a></li>
<li><a href="{PRICING}">Offre</a></li><li><a href="{GUIDES}">Guides</a></li>
<li><a href="{HOME}outils/">Outils</a></li><li><a href="{HOME}pour/">Métiers</a></li><li><a href="{HOME}nouveautes/">Nouveautés</a></li>
<li><a href="{DEMO}">Démo</a></li><li><a href="/api-coachs.html">API</a></li>
<li><a href="/">L'appli Ecleptic</a></li></ul></div></div>
<div class="fine"><div><a href="/a-propos.html">À propos</a> · <a href="/mentions-legales.html">Mentions légales</a> ·
<a href="/cgv-coachs.html">CGV coachs</a> · <a href="/confidentialite.html">Confidentialité</a> ·
<a href="mailto:contact@ecleptic.app">Contact</a></div>
<p>Ecleptic est une application de bien-être. Ses contenus ne remplacent pas un avis médical et ne constituent pas un dispositif médical.</p></div>
</div></footer>"""


def cta(place, hint=True, accueil=False, founders=False):
    if accueil:
        if place in ("bas", "fonction"):
            _, _, promo, public = PLANS[0]
            def mention(prix, offre=False):
                attribut = " data-founder" if offre else ""
                return (f'<small{attribut}>À partir de <strong>{money(prix)}&nbsp;€</strong> '
                        'par mois, 15 jours gratuits sans carte</small>')

            note = (mention(promo, True) if founders else "") + mention(public)
            demo = f'<a href="{DEMO}">Je veux une démo&nbsp;!</a>' if place == "fonction" else ""
            return f"""<div class="cta actions-accueil demarrage"><div>
<a data-essai="{place}" href="{TRIAL}">Démarrer gratuitement</a>{demo}
</div>{note}</div>"""
        note = "<small>15 jours sans carte</small>"
        if founders:
            note = (f'<small data-founder><a href="{PRICING}" title="Offre Fondateurs en France, voir les conditions">'
                    '45 jours offerts, seulement en ce moment&nbsp;!</a></small>' + note)
        return f"""<div class="cta actions-accueil"><div>
<a data-essai="{place}" href="{TRIAL}">Commencer mon essai</a>
<a href="#demo">Je veux une démo&nbsp;!</a>
</div>{note}</div>"""
    note = "<small>15 jours sans carte bancaire <span>·</span> Démo de 25 min</small>" if hint else ""
    pictogramme = '<rect x="2" y="6" width="13.5" height="12" rx="3"/><path d="m15.5 10 6-3v10l-6-3"/>'
    return f"""<div class="cta"><div>
<a class="btn filled" data-essai="{place}" href="{TRIAL}">Commencer mon essai<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12h16M13 5l7 7-7 7"/></svg></a>
<a class="btn" href="{DEMO}"><svg viewBox="0 0 24 24" aria-hidden="true">{pictogramme}</svg>Je veux une démo&nbsp;!</a>
</div>{note}</div>"""


def questions(faq):
    rows = "".join(f"<li><h3>{q}</h3><p>{a}</p></li>" for q, a in faq)
    return f'<section class="wrap section"><h2 class="label">Questions fréquentes</h2><ul class="rows">{rows}</ul></section>'


def prices(founders):
    cards = []
    for name, cap, promo, public in PLANS:
        limit = f"{cap} élèves" if cap else '<span role="img" aria-label="Élèves sans plafond">∞</span>'
        previous = f'<s>{money(public)} €</s>' if founders else ""
        cards.append(f"""<li><h3 class="label">{name}</h3>{previous}
<strong>{money(promo if founders else public)}<sup>€</sup></strong>
<small>TTC par mois</small><div>{limit}</div></li>""")
    return '<ul class="plans">' + "".join(cards) + '</ul>'


def prices_annuels(founders, lang="fr"):
    """À l’année : le douzième en grand, le prix public au mois barré pour tous, le total de l’année dessous.
    La ligne « Au mois » sert sans script ; site.js la masque quand le choix apparaît."""
    cards = []
    for (name, cap, promo, public), total in zip(PLANS, ANNUELS):
        mois, reste = divmod(total, 12)
        assert not reste, (name, "prix annuel non divisible par 12")
        limit = f"{cap} élèves" if cap else '<span role="img" aria-label="Élèves sans plafond">∞</span>'
        au_mois = phrase("Au mois : {prix}", lang, prix=public)
        if founders:
            # Comme sur les comparatifs : site.js retire la première, la seconde reparaît.
            offre = phrase("Au mois : {prix}, ou {fondateur} avec l’offre Fondateurs", lang, prix=public, fondateur=promo)
            au_mois = f"<span data-founder>{offre}</span><span>{au_mois}</span>"
        cards.append(f"""<li data-par-an="{money(total)}"><h3 class="label">{name}</h3><s>{money(public)} €</s>
<strong>{money(mois)}<sup>€</sup></strong>
<small>TTC par mois</small><p class="facture">{phrase("Facturé {total} une fois par an", lang, total=total)}</p>
<p class="au-mois" data-sans-script>{au_mois}</p><div>{limit}</div></li>""")
    return '<ul class="plans">' + "".join(cards) + '</ul>'


def periodes():
    """Le choix du rythme de paiement, à traits fins. site.js le montre et recoche l’année à chaque arrivée."""
    choix = "".join(f"""<label class="periode">
<input type="radio" name="periode" value="{valeur}"{' checked' if valeur == 'annee' else ''}>
<span>{nom}</span></label>""" for valeur, nom in (("annee", "À l’année"), ("mois", "Au mois")))
    return f"""<div class="periodes" role="radiogroup" aria-label="Facturation" hidden>
{choix}<div class="curseur" aria-hidden="true"></div></div>"""


GUARANTEES = """<ul class="guarantees"><li>15 jours d'essai, sans carte bancaire</li>
<li>Sans engagement</li><li>Toutes les fonctions dans chaque palier</li></ul>"""
CONDITIONS = """<p class="note" data-founder>Offre réservée aux coachs établis en France. Envoie ton dossier au plus tard le 31 janvier 2027
et abonne-toi sur le site avant la fin de ton essai. <a href="/cgv-coachs.html#4-bis-offre-fondateurs">CGV coachs, article 4 bis</a>.</p>"""


def debut_offre(founders):
    """Sans script, la grille montre l’année. Le choix « À l’année / Au mois » part de l’année à chaque
    arrivée ; « Au mois » garde l’offre telle qu’avant, Fondateurs compris, et suit la bascule de site.js."""
    tranches = ("1 à 10", "10 à 20", "20 à 40", "40 et +")
    radios = "".join(f"""<label class="palier">
<input type="radio" name="paliers" value="{i}" aria-label="{tranche} élèves"{' checked' if i == 0 else ''}>
<span>{tranche}</span></label>""" for i, tranche in enumerate(tranches))
    titre = '<span data-founder><span class="ligne-offre">45&nbsp;jours</span><br><em class="ligne-offre">offerts.</em></span>' if founders else ""
    avant = '<s data-ancien data-founder><span data-barre></span>&nbsp;€</s>' if founders else ""
    blocage = '<p class="duree" data-periode="mois" data-founder hidden>Prix bloqué tant que tu restes abonné.</p>' if founders else ""
    mention = """<span data-founder>Barré&nbsp;: le prix public. Offre réservée aux coachs établis en France, jusqu'au 31&nbsp;janvier&nbsp;2027. <a href="/cgv-coachs.html#4-bis-offre-fondateurs">CGV coachs, article 4 bis</a>. </span>""" if founders else ""
    return f"""<section id="offre">
<img src="{asset(PRICING, 'offre/photo-barre.webp')}" alt="Gros plan sur les mains d’un athlète qui saisit une barre de soulevé de terre" fetchpriority="high">
<div class="accroche"><p>En ce moment</p>
<h1>{titre}<span><span class="ligne-offre">15&nbsp;jours</span><br><em class="ligne-offre">d’essai.</em></span></h1></div>
<section class="formule" aria-labelledby="question">
{periodes()}
<h2 id="question">Combien d’élèves&nbsp;?</h2>
<div class="grille-tarifs"><div data-periode="annee">{prices_annuels(founders)}</div>
<div data-periode="mois" hidden>{prices(founders)}</div></div>
<div class="selecteur" hidden>
<div role="radiogroup" aria-labelledby="question"><div class="paliers">
{radios}<div class="trait" aria-hidden="true"></div></div></div>
<div aria-live="polite" aria-atomic="true">
<p class="nom"><span data-nom></span></p>
<div class="prix"><strong><span data-prix></span><span class="euro">€</span></strong>
<div class="mensuel" data-periode="annee"><s><span class="lecteur">au lieu de </span><span data-public></span>&nbsp;€</s><span>TTC / mois</span><span class="facture"><span class="point" aria-hidden="true">&nbsp;·&nbsp;</span>facturé <span data-total></span>&nbsp;€ une fois par an</span></div>
<div class="mensuel" data-periode="mois" hidden>{avant}<span>TTC / mois</span></div></div>
</div></div>
<div class="actions-accueil demarrage"><div>
<a data-essai="haut" href="{TRIAL}">Démarrer gratuitement</a>
<a href="{DEMO}">Je veux une démo&nbsp;!</a>
</div></div>
<p class="duree" data-periode="annee">Prix bloqué tant que tu gardes ce palier.</p>
{blocage}
<p class="mentions" data-periode="annee">À l’année&nbsp;: un seul paiement pour 12&nbsp;mois, renouvelé chaque année, résiliable pour la fin de la période payée. TVA non applicable, art.&nbsp;293&nbsp;B du CGI.</p>
<p class="mentions" data-periode="mois" hidden>{mention}TVA non applicable, art.&nbsp;293&nbsp;B du CGI.</p>
</section></section>"""


def debut_tarifs_international(founders, lang="en"):
    """Même choix que la page française, sur deux grilles écrites : l’année d’abord, le mois tel qu’avant."""
    note = """<span data-founder>Prix fondateur jusqu’au 31 janvier 2027. Le prix public est barré.<br></span>""" if founders else ""
    return f"""<section class="wrap intro center"><p class="label">Offre</p>
<h1>Un choix qui s'adapte<br>à ton nombre d'élèves.</h1>
<p class="lead">Toutes les fonctions dans chaque palier.<br>Choisis selon le nombre d'élèves que tu suis.</p>
{periodes()}
<div data-periode="annee">{prices_annuels(founders, lang)}<p class="note">Prix bloqué tant que tu gardes ce palier.<br>
À l’année : un seul paiement pour 12 mois, renouvelé chaque année, résiliable pour la fin de la période payée.<br>
Prix TTC. TVA non applicable, art. 293 B du CGI.</p></div>
<div data-periode="mois" hidden>{prices(founders)}<p class="note">{note} Prix TTC. TVA non applicable, art. 293 B du CGI.</p>
{CONDITIONS if founders else ""}</div>{cta("haut", hint=False)}{GUARANTEES}</section>"""


def offre_francaise(founders, inclus):
    """Le récapitulatif conserve aussi l’ancienne ancre des liens de budget."""
    seance = (("SkiErg", "500 m"), ("Sled Push", "25 m"), ("Sled Pull", "25 m"),
              ("Burpee Broad Jumps", "40 m"), ("Rameur", "500 m"), ("Farmers Carry", "100 m"))
    exercices = "".join(
        f'<div><i style="--exercice:{i}"></i><span>{nom}</span><small>{distance}</small></div>'
        for i, (nom, distance) in enumerate(seance))
    reponses = "\n".join(f"<details><summary>{q}</summary><p>{a}</p></details>"
                         for q, a in (TRIAL_FAQ, ANNUAL_FAQ, APP_FAQ, FEES_FAQ, CANCEL_FAQ, TEAM_FAQ))
    bonus = '<span data-founder>, puis 30 jours offerts si tu t’abonnes pendant l’essai</span>' if founders else ""
    fondateurs = f"""<section class="wrap section split story fondateurs" data-founder>
<div class="copy"><p class="label">Offre Fondateurs</p>
<h2>Investis dans ton coaching.<br>Garde ton tarif Fondateur.</h2>
<p>15 jours d’essai, puis 30 jours offerts. Ton prix reste bloqué tant que tu gardes ton abonnement sur le même palier.</p>
{CONDITIONS}
<p class="note">Un parrainage donne droit à un mois offert en plus. La remise s’applique au premier paiement du filleul, selon
<a href="/cgv-coachs.html#9-quater-parrainage-et-remise-zenith">l'article 9 quater</a>.</p></div>
<div class="visuel-cadenas" aria-hidden="true"><div class="props lock">
<div class="slab"><div class="shackle"></div><div class="bolt">
  <svg viewBox="0 0 44 48">
    <path d="M40 5.2 36 12Q33 10 29 10Q21 10 19 16H34L32 22H18V26H31L29 32H19Q21 38 29 38Q33 38 37 35L41 42Q36 46 28 46Q13 46 9 32H3V26H8V22H3V16H9Q13 2 28 2Q35 2 40 5.2Z"/>
  </svg>
</div></div>
</div></div></section>""" if founders else ""
    return f"""{debut_offre(founders)}
<section id="inclus" class="ruban-offre" aria-labelledby="titre-inclus">
  <div class="panneau-offre">
    <div class="duo-offre" data-cote="coach">
      <div class="texte-offre">
        <p class="label">Dans chaque formule</p>
        <h2 id="titre-inclus">Toutes tes fonctions.<br><em>Dès le premier élève.</em></h2>
        <div class="points-de-vue" role="group" aria-label="Voir la séance" hidden>
          <button type="button" aria-pressed="true" data-vue="coach">Côté coach</button>
          <button type="button" aria-pressed="false" data-vue="eleve">Côté élève</button>
        </div>
        <div class="explication" aria-live="polite">
          <p>Tu prépares une séance Hyrox dans ta console. Ton élève la reçoit dans son appli gratuite et tu suis ses progrès.</p>
          <p hidden>Dans l’appli, ton élève suit les exercices un par un. Il choisit les données qu’il partage avec toi.</p>
        </div>
      </div>
      <div class="exemple-offre">
        <div class="materiel">
          <div class="console-offre">
            <div class="barre-console" aria-hidden="true"><img src="{LOGO}" alt=""> ECLEPTIC <span>COACH</span><i></i><i></i><i></i></div>
            <div class="programme-offre" aria-hidden="true">
              <strong>Hyrox Sim</strong>
              <small>8 stations · 54 min</small>
              <div class="exercices">{exercices}</div>
            </div>
            <button type="button" data-vue="coach" aria-pressed="true" aria-label="Afficher l’écran du coach au premier plan" hidden></button>
          </div>
          <div class="mobile-offre">
            <div class="ecran-offre" aria-hidden="true">
              <div class="photo-course"><span></span><strong>Hyrox Sim</strong><small>8 stations · 54 min</small></div>
              <div class="exercices">{exercices}</div>
              <span class="lancer">Démarrer la séance</span>
            </div>
            <button type="button" data-vue="eleve" aria-pressed="false" aria-label="Afficher le téléphone de l’élève au premier plan" hidden></button>
          </div>
          <div class="confirmation-offre" aria-hidden="true"><img src="{LOGO}" alt="">
            <div><small>Ecleptic</small><span>Séance envoyée</span></div>
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="m5 12 4.5 4.5L19 7"/></svg>
          </div>
        </div>
      </div>
    </div>
    <div class="tout-inclus">
<ul class="inventaire">{"".join(f"<li>{nom}</li>" for nom in inclus)}</ul>
<a class="link" href="{HOME}fonctionnalites/">Voir les fonctions →</a>
<p class="note">Le connecteur est inclus dès l’essai. Tu utilises ton propre compte. Les accès/ plafonds varient selon le forfait. Google réserve l’ajout personnalisé à Gemini aux États-Unis. <a href="{HOME}ia/">Voir les conditions →</a></p>
    </div>
  </div>
</section>
{fondateurs}
<section class="choix-final" id="formule" aria-labelledby="titre-formule">
  <div class="duo-offre" id="estimation">
    <div class="visuel-formule" hidden>
      <div class="carte-formule">
        <svg class="gravure" aria-hidden="true" viewBox="0 0 600 372" preserveAspectRatio="none">
          <defs>
            <linearGradient id="metal" x1="0%" y1="0%" x2="95%" y2="100%">
              <stop stop-color="#ffe2b7"/><stop offset=".34" stop-color="#e4a06a"/>
              <stop offset=".59" stop-color="#ba693d"/><stop offset=".83" stop-color="#f0b37b"/>
              <stop offset="1" stop-color="#ffce91"/>
            </linearGradient>
            <filter id="grain-cuivre"><feTurbulence type="fractalNoise" baseFrequency=".7" numOctaves="3" stitchTiles="stitch"/></filter>
          </defs>
          <g class="relief" transform="translate(48 0)"></g>
          <rect width="100%" height="100%" filter="url(#grain-cuivre)" opacity=".16" style="mix-blend-mode:soft-light"/>
        </svg>
        <div class="marque-carte"><img src="{LOGO}" alt="">Ecleptic <b>Coach</b></div>
        <div class="denomination"><strong data-formule></strong><span data-effectif></span></div>
      </div>
    </div>
    <div class="texte-final">
      <h2 id="titre-formule">À toi de jouer.</h2>
      <p class="prix-final" hidden><span data-montant></span>&nbsp;€ <span>TTC / mois</span><span class="total-final" data-periode="annee">Facturé <span data-total></span>&nbsp;€ une fois par an</span></p>
      <p class="rappel">15 jours sans carte bancaire{bonus}.</p>
      <div class="actions-accueil demarrage"><div>
<a data-essai="bas" href="{TRIAL}">Démarrer gratuitement</a>
      </div></div>
      <a class="modifier" href="#offre">Modifier ma formule</a>
    </div>
  </div>
</section>
<section class="wrap questions-offre" id="questions" aria-labelledby="titre-questions">
  <div>
    <h2 id="titre-questions">Questions <br>fréquentes</h2>
    <a class="comparaison" href="{COMPARATIF}#prix">Comparer les tarifs <span aria-hidden="true">→</span></a>
  </div>
  <div class="reponses">
{reponses}
  </div>
</section>"""


def pricing(founders, lang="fr"):
    from outils_coachs import estimation
    included = [n for _, n, _, _ in FEATURES] + ["Connecteur Claude, ChatGPT ou Gemini", "Sport Map",
                "Agendas Google et Outlook, Zapier", "L'appli de tes élèves, gratuite"]
    if lang == "fr":
        return offre_francaise(founders, included)
    debut = debut_tarifs_international(founders, lang)
    offer = f"""<section class="wrap section split story fondateurs" data-founder>
<div class="copy"><p class="label">Offre Fondateurs</p>
<h2>Prix bloqué.<br>45 jours offerts.</h2>
<p>15 jours d’essai, puis 30 jours offerts. Ton prix reste bloqué tant que tu gardes ton abonnement sur le même palier.</p>
{CONDITIONS}
<p class="note">Un parrainage donne droit à un mois offert en plus. La remise s’applique au premier paiement du filleul, selon
<a href="/cgv-coachs.html#9-quater-parrainage-et-remise-zenith">l'article 9 quater</a>.</p></div>
{padlock()}</section>""" if founders else ""
    return f"""{debut}
{estimation(founders)}
<section id="inclus" class="wrap section"><p class="label">Dans chaque palier</p>
<div class="split"><h2>Tu ne choisis pas<br>tes fonctions. <em>Tu&nbsp;les&nbsp;as.</em></h2>
<p>Le connecteur est inclus dès l’essai. Tu utilises ton propre compte. Les accès varient selon le forfait. Google réserve l’ajout personnalisé à Gemini aux États-Unis. <a href="{HOME}ia/">Voir les conditions →</a></p></div>
<ul class="lines included">{"".join(f"<li>{n}</li>" for n in included)}</ul>
<a class="link" href="{HOME}fonctionnalites/">Voir les fonctions →</a>
<p class="note">Les plafonds de <a href="/cgv-coachs.html#9-septies-bibliotheque-videos-d-exercice-et-stockage">vidéos et de stockage</a> varient selon le palier.
Studio couvre un seul coach. Pour plusieurs coachs, consulte <a href="/cgv-coachs.html#3-ter-equipe-et-offre-equipe">l’offre Équipe</a>.</p>
<p class="note"><a href="{COMPARATIF}#prix">Comparer les tarifs de 14 logiciels de coaching sportif →</a></p></section>
{offer}{questions(FAQ_PRICING)}
<section class="wrap section center"><h2>Fais passer ton coaching<br>à <em>un autre niveau</em>.</h2>{cta("bas")}</section>"""


def eclipse():
    logos, names = [], []
    for i, name in enumerate(ASSISTANTS):
        current = ' class="current"' if i == 0 else ''
        logos.append(f'<span{current}><img src="/assets/coachs/{name.lower()}.svg" alt=""></span>')
        letters = "".join(f'<i style="--delay:{.18 + .48 * (j / (len(name) - 1))**2:.2f}s">{c}</i>'
                          for j, c in enumerate(name))
        names.append(f'<span{current}>{letters}</span>')
    return f"""<span class="eclipse" role="img" aria-label="Claude, ChatGPT ou Gemini">
<span class="disc" aria-hidden="true">{"".join(logos)}</span>
<span class="names" aria-hidden="true">{"".join(names)}</span></span>"""


# Pictogrammes communs aux tuiles et aux pastilles en relief.
PICTOS = {slug: path for slug, _, _, path in FEATURES}
PICTOS.update({
    "micro": "M9 6a3 3 0 0 1 6 0v5a3 3 0 0 1-6 0zM5 11a7 7 0 0 0 14 0M12 18v4M9 22h6",
    "chrono": "M5 14a7 7 0 1 0 14 0 7 7 0 1 0-14 0M12 14v-4M10 3h4M12 3v4M17 8l2-2",
    "flamme": "M13 2c1 6 6 7 6 12a7 7 0 1 1-14 0c0-2 1-4 3-6 0 2 1 3 2 4 2-3 3-6 3-10z",
    "nuit": "M20.5 14a9 9 0 1 1-11-11 9 9 0 0 0 11 11z",
    "ok": "M4 12l5 5L20 6",
    "infini": "M12 12C8 5 2 6 2 12s6 7 10 0 10-6 10 0-6 7-10 0z",
    "lieu": "M19 10c0 5-7 12-7 12S5 15 5 10a7 7 0 0 1 14 0zM9.5 10a2.5 2.5 0 1 0 5 0 2.5 2.5 0 1 0-5 0",
    "loupe": "M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0zM15 15l6 6",
    "coeur": "M12 21S2 15 2 8a5.5 5.5 0 0 1 10-3 5.5 5.5 0 0 1 10 3c0 7-10 13-10 13z",
})


def icon(name):
    return f'<svg class="glyph" aria-hidden="true" viewBox="0 0 24 24"><path d="{PICTOS[name]}"/></svg>'


def cube(name, style):
    return f'<span aria-hidden="true" class="cube lift {style}">{icon(name)}</span>'


def badge(name, label, style):
    return f'<span class="badge lift {style}"><span>{icon(name)}</span>{label}</span>'


def voice():
    examples = []
    for assistant, left, right, question, title, screen, logo in (
        ("Claude", "chrono", "programmes", "un programme Hyrox<br>pour Bastien.", "Hyrox · Bastien", "hyrox", "claude"),
        ("ChatGPT", "flamme", "nutrition", "un programme alimentaire<br>protéiné pour Léo.", "Nutrition · Léo", "regime", "chatgpt-noir"),
    ):
        examples.append(f"""<div class="take {screen}"{'' if not examples else ' hidden'}>
<div class="studio" aria-hidden="true">{cube(left, "ivory west")}{cube("micro", "mic")}{cube(right, "copper east")}</div>
<h2>« {assistant}, crée-moi <span>{question} »</span></h2>
<div class="reply"><div class="bubble">C’est tout bon, ton programme est créé dans ta <b>console</b>.</div>
<span class="cube paper lift"><img loading="lazy" src="/assets/coachs/pub-{logo}.svg" alt=""></span>
{badge("ok", title, "honey")}</div>
<a class="capture-ia" href="/assets/coachs/pub-console-{screen}.webp" data-agrandir>
<span class="preview {screen}"><img loading="lazy" width="2000" height="1301" src="/assets/coachs/pub-console-{screen}.webp" alt="Exemple de programme dans la console"></span>
<span class="expand">Agrandir le programme <span aria-hidden="true">↗</span></span></a>
</div>""")
    return f"""<section class="voice wrap section center" id="ia" aria-label="Ton assistant dans la console">
<div class="takes motion">{"".join(examples)}</div>
<div class="switcher" role="group" aria-label="Exemples fictifs de création de programme" hidden>
<button type="button" aria-pressed="true">Hyrox avec Claude</button>
<button type="button" aria-pressed="false">Nutrition avec ChatGPT</button></div>
</section>"""


def student():
    rows = (("nuit", "Sommeil", "4 h 10"), ("nutrition", "Repas", "3 sur 3"), ("programmes", "Course", "45 min"))
    return f"""<div class="props student">
<div class="slab record lift">
<div class="profile"><span>L</span><b>Léo<small>Aujourd’hui</small></b>
<div class="meter"><svg viewBox="0 0 100 100"><circle cx="50" cy="50" r="43" pathLength="100"/>
<circle cx="50" cy="50" r="43" pathLength="100"/></svg><strong>78</strong></div></div>
{"".join(f'<div class="reading">{icon(i)}<span>{label}</span><b>{value}</b></div>' for i, label, value in rows)}</div>
{badge("nutrition", "Repas ajouté", "copper")}
{badge("agenda", "Ce soir à 18 h", "honey")}
</div>"""


def conversation():
    return f"""<div class="props exchange">
<div class="quote question lift"><b>Toi</b>Comment tu te sens pour la course de ce soir&nbsp;?</div>
<div class="quote answer lift"><b>Léo</b>Un peu fatigué. J’ai 30 min ce soir, sinon on peut faire les 45 min demain&nbsp;!</div>
{cube("messagerie", "honey")}{cube("chrono", "ivory")}</div>"""


def clock_face():
    return f"""<div class="props clock-face">
<div class="slab dial lift">
<svg viewBox="0 0 120 120" fill="none" stroke-width="8">
<circle cx="60" cy="60" r="52" stroke="#151310"/>
<circle class="arc" cx="60" cy="60" r="52" pathLength="45" stroke="#ffc65d" stroke-linecap="round"/>
<circle cx="60" cy="60" r="42" stroke="#af9e82" stroke-width="2.5" pathLength="180" stroke-dasharray=".65 3.35"/>
</svg><div><strong data-minutes>30</strong><small>minutes</small></div></div>
{cube("chrono", "honey")}{badge("agenda", '<span data-jour>Ce soir</span>', "ivory")}
</div>"""


def workout():
    return f"""<div class="props workout">
<div class="slab recap lift">
<small>Course à pied</small><strong><span data-minutes>30</span> min</strong>
<div class="intervals"><i></i><i></i><i></i></div>
<div>Échauffement <b>5 min</b></div>
<div>Course <b><span data-course>20</span> min</b></div>
<div>Retour au calme <b>5 min</b></div></div>
{cube("programmes", "honey")}{badge("chrono", "À confirmer", "copper")}
</div>"""


def reception():
    return f"""<div class="props reception">
<div class="slab device lift">
<div class="island"></div>
<img loading="lazy" src="{LOGO}" alt="">
<small>Bonsoir Léo</small>
<div class="notification"><span>Ta prochaine séance</span><strong>Course à pied</strong>
<b><span data-jour>Ce soir</span> · <span data-minutes>30</span> min</b></div>
<svg viewBox="0 0 200 68" fill="none" stroke="#ffd277" stroke-width="3" stroke-linecap="round">
<path pathLength="1" d="M4 36h23l10-17 13 30 9-12h14l12-29 20 53 16-35 9 10h12l11-19 14 31 9-12h20"/></svg>
</div>{cube("ok", "honey")}{badge("messagerie", "Séance reçue", "ivory")}
</div>"""


def semaine():
    # Une seule planche de 5 × 2 vues de face. La première case est le corps au repos.
    zones = ("pecs", "delts", "biceps", "quad", "mollets", "abdos", "hanches", "avantbras", "triceps")
    couches = "".join(f'<i data-zone="{zone}" style="background-position:{i % 5 * 25}% {i // 5 * 100}%"></i>'
                      for i, zone in enumerate(zones, 1))

    courbe = """<svg class="courbe" aria-hidden="true" viewBox="0 0 220 70">
<defs><linearGradient id="fond-nuit" x2="0" y2="1">
<stop stop-color="currentColor" stop-opacity=".24"/><stop offset="1" stop-color="currentColor" stop-opacity="0"/>
</linearGradient></defs>
<path class="surface" fill="url(#fond-nuit)"/><path class="trait" fill="none" stroke="currentColor" stroke-width="2.5"/>
<circle r="5" fill="currentColor" stroke="#181510" stroke-width="2"/></svg>"""

    def graduations():
        traits = []
        for i in range(50):
            angle = i * 7.2
            fort = i % 10 == 0
            longueur = 14 if fort else 9 if i % 5 == 0 else 5
            traits.append(f'<path transform="rotate({angle:g})" d="M0 -72v{longueur}"/>')
            if fort:
                repere = i * 2 or 100
                traits.append(f'<text transform="rotate({angle:g}) translate(0 -48) rotate({-angle:g})" y="3">{repere}</text>')
        return "".join(traits)

    jauges = "".join(f'<label class="jauge"><span>{nom}</span><b aria-hidden="true"></b><progress max="1"></progress></label>'
                     for nom in ("Deltoïdes", "Pectoraux", "Biceps"))
    return f"""<div class="parcours-semaine" id="appli"><section class="semaine" id="semaine" aria-label="Démonstration du suivi" hidden>
<div class="panneau-semaine">
<div class="temps"><span class="compteur"><b></b> / 167 h
<input aria-label="Heures depuis la séance" type="range" min="0" max="167" step="1" value="0">
</span></div>
<div class="semaine-fiche">
<div class="indicateur seances"><h3>Séances enregistrées</h3><b></b><small>Depuis la séance</small>
<ul class="agenda-semaine"></ul></div>
<div class="anatomie" aria-hidden="true">
<div class="silhouette" style="--corps:url({asset(HOME, 'suivi-homme.webp')})"
 data-rotation="{asset(HOME, 'rotation.js')}" data-modele="{asset(HOME, 'silhouette.bin')}">{couches}</div></div>
<div class="muscles"><h3>Récupération</h3>{jauges}</div>
<div class="indicateur nuit"><h3>Dernière nuit</h3><b></b><small></small>{courbe}</div>
<div class="indicateur forme"><h3>Score de forme</h3>
<div class="cadran"><svg class="graduations" aria-hidden="true" viewBox="-75 -75 150 150">{graduations()}</svg>
<b></b></div></div>
</div>
</div></section></div><script src="{asset(HOME, 'semaine.js')}" defer></script>"""


def lesson():
    # Scénario fictif. La version sans script se lit de haut en bas.
    slides = (
        ("Fiche", 0, "Léo a dormi<br><em>4 h 10.</em>",
         "Léo partage ses nuits avec toi. Tu gardes les 45 minutes de course prévues ce soir&nbsp;?",
         student(), "Demander son ressenti"),
        ("Message", 5, "Il veut s’entraîner.<br><em>Moins longtemps.</em>",
         "Léo a 30 minutes ce soir ou 45 demain. Il autorise ton IA à lire ses messages et peut retirer cet accord à tout moment.",
         conversation(), "Adapter avec mon IA"),
        ("Durée", 12, "45 min prévues.<br><em>30 min dispo.</em>",
         """Léo n’a que 30 minutes ce soir. Ton IA propose de raccourcir la course.
<noscript>Tu peux garder les 30 minutes proposées ou modifier la durée.</noscript>""",
         clock_face(), "Quelle séance choisis-tu&nbsp;?"),
        ("Validation", 20, "C’est toi<br><em>qui confirmes.</em>",
         """<span data-jour>Ce soir</span>, <span data-minutes>30</span> min pour Léo.
<span class="announcement">5 min d’échauffement, <span data-course>20</span> min de course, 5 min de retour au calme.</span>
Ton IA peut préparer la séance. Elle attend ton accord pour l’envoyer.""",
         workout(), "Confirmer l’envoi"),
        ("Appli", 26, "Sa séance,<br><em>dans son appli.</em>",
         """Léo retrouve sa course de <span data-minutes>30</span> min dans son planning. À toi de préparer la séance de ton premier élève.""",
         reception(), "Commencer mon essai"),
    )
    chapters, frames = [], []
    for i, (name, start, title, copy, picture, action) in enumerate(slides):
        chapters.append(f'<button type="button" aria-label="Étape {i+1}, {name}" aria-controls="scene-{i}"></button>')
        group = ""
        if i == 2:
            group = f' role="group" aria-label="{action}"'
            primary = "".join(
                f'<button type="button" data-next data-duration="{n}">{n} min'
                f'<small>{"demain" if n == 45 else "ce soir"}</small></button>'
                for n in (25, 30, 45))
        elif i == 4:
            primary = f'<a data-essai="demo" href="{TRIAL}">{action}</a>'
        else:
            primary = f'<button type="button" data-next>{action}</button>'
        secondary = {3: '<button type="button" class="revise">Modifier</button>',
                     4: '<button type="button" class="replay">Rejouer</button>'}.get(i, '')
        frames.append(f"""<div class="scene" id="scene-{i}" data-start="{start}">
<div class="narration"><h2 tabindex="-1">{title}</h2><div class="scenario">{copy}</div></div>
<div class="art" aria-hidden="true">{picture}</div>
<div class="scene-actions"{group} hidden>{primary}{secondary}</div></div>""")
    return f"""<section id="entre-deux" aria-label="Entre deux séances">
<div class="bande-suivi"><div class="panneau-suivi">
<div class="walk motion" id="demo" role="region" aria-label="Démo interactive de 30 secondes avec Léo, élève fictif">
<div class="chapters" role="group" aria-label="Étapes de la démo" hidden>{''.join(chapters)}</div>
<div class="frames">{''.join(frames)}</div><span class="announcement" role="status"></span>
<div class="walk-nav" hidden>
<button type="button" class="previous" aria-label="Étape précédente">
<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M21 12H3m7-7-7 7 7 7"/></svg></button>
<button type="button" class="next" aria-label="Étape suivante">
<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 12h18m-7-7 7 7-7 7"/></svg></button>
</div>
</div>
<div id="suivi-semaine">{semaine()}</div>
</div></div></section>"""


def padlock():
    return f"""<div class="art motion" aria-hidden="true"><div class="props lock">
<div class="slab lift"><div class="shackle"></div><div class="bolt"></div></div>
{badge("infini", "Prix bloqué", "honey")}{badge("agenda", "45 jours offerts", "copper")}
</div></div>"""


def dashboard():
    bars = "".join(f'<i style="height:{height}%;--i:{i}"></i>' for i, height in enumerate((34, 58, 46, 75, 58, 96, 82)))
    return f"""<div class="art motion" aria-hidden="true"><div class="props dash">
<div class="slab lift"><div class="lights"></div><div class="rail"></div>
<div class="metrics"><i></i><i></i><i></i></div><div class="bars">{bars}</div><div class="tasks"></div></div>
{badge("programmes", "Séances", "honey")}{badge("nutrition", "Nutrition", "amber")}
{badge("agenda", "Agenda", "copper")}{badge("paiements", "Factures", "ivory")}
</div></div>"""


def management():
    examples = {
        "programmes": ("creer-programme-personnalise-client", "Créer un programme"),
        "nutrition": ("coach-sportif-nutrition-droit", "Les règles en nutrition"),
        "suivi": ("suivre-client-a-distance", "Suivre un élève à distance"),
        "agenda": ("seance-essai-coach-sportif", "Préparer une séance d’essai"),
        "messagerie": ("fideliser-clients-coaching-sportif", "Garder le contact"),
        "paiements": ("facture-coach-sportif", "Établir une facture"),
        "bilans": ("bilan-mensuel-client-coaching", "Faire le bilan du mois"),
        "page-publique": ("site-internet-coach-sportif", "Présenter son activité"),
    }
    links = []
    tones = ("honey", "copper", "ivory", "amber")
    for i, (slug, label, _, _) in enumerate(FEATURES):
        article, task = examples[slug]
        # Les comparatifs renvoient à la page publique avec l’ancienne ancre Sport Map.
        ancre = ' id="sport-map"' if slug == "page-publique" else ""
        links.append(f"""<li id="{slug}" style="--i:{i}"><a{ancre} href="{HOME}fonctionnalites/{slug}/">
{cube(slug, tones[(i + i // 4) % 4])}<h3>{libelle_fonction(slug, label)}</h3><span>{task} →</span></a></li>""")
    return f"""<section class="wrap section" id="fonctions">
<ul class="features motion" aria-label="Fonctions">{"".join(links)}</ul>
<ul class="stats motion"><li>6 196<small>Machines</small></li><li>810<small>Variantes d'exercices</small></li>
<li>59<small>Sports suivis</small></li><li>22<small>Zones musculaires</small></li></ul></section>"""


QUESTION_IA = "Compare Ecleptic Coach aux autres consoles de coaching sportif : suivi de l'élève entre deux séances, programmes, nutrition, IA reliée, prix. Appuie-toi sur les sites officiels et dis-moi ce qui manque à chacune."


def raccourcis_ia():
    choix = (("Claude", "https://claude.ai/new"), ("ChatGPT", "https://chatgpt.com/"),
             ("Perplexity", "https://www.perplexity.ai/search"))
    liens = "".join(f'<a class="btn" href="{adresse}?q={quote(QUESTION_IA)}" rel="noopener noreferrer" target="_blank">{nom} ↗</a>'
                    for nom, adresse in choix)
    return f"""<section class="wrap raccourcis" aria-label="Accès aux assistants">
<div><h2>Relie ta console à Claude</h2>
<a class="link" rel="noopener noreferrer" target="_blank" href="https://claude.ai/directory/ecleptic-coach">Voir la fiche du répertoire Claude ↗</a>
<p><a class="btn" rel="noopener noreferrer" target="_blank" href="https://claude.ai/customize/connectors?modal=add-custom-connector&amp;connectorName=Ecleptic&amp;connectorUrl=https%3A%2F%2Fmcp.ecleptic.health"><img src="/assets/coachs/claude.svg" width="22" height="22" alt="">Ajouter à Claude</a></p></div>
<div><h2>Demande à ton IA de nous comparer</h2>
<p class="question-ia">{QUESTION_IA}</p>
<div class="choix-ia">{liens}</div>
<p class="note">Le lien transmet uniquement cette question au service choisi. Si elle ne s’affiche pas, copie le texte ci-dessus.</p></div></section>"""


def whatsapp(lang):
    # Lien direct vers un brouillon, sans script tiers ni adresse de provenance.
    if lang == "en":
        label = "Message Ecleptic Coach on WhatsApp"
        message = "Hello, I’d like to know more about Ecleptic Coach."
    else:
        import anglais_coachs
        label = anglais_coachs.libelle("Écrire à Ecleptic Coach sur WhatsApp", lang)
        message = anglais_coachs.libelle("Bonjour, j’aimerais en savoir plus sur Ecleptic Coach.", lang)
    return f"""<a class="contact-whatsapp" href="https://wa.me/33766449099?text={quote(message)}"
 aria-label="{label}" title="{label}" target="_blank" rel="noopener noreferrer">
<span><svg aria-hidden="true" viewBox="0 0 32 32" fill="currentColor">
<path fill="none" stroke="currentColor" stroke-width="2.1" stroke-linejoin="round"
 d="M5.2 22.4A12.6 12.6 0 1 1 10 27L3.2 28.8Z"/>
<path d="M11 9.2c-.9 0-2.3 1.8-2.3 3.6 0 2.2 2 4.9 3.9 6.7 2.1 2 5.2 3.5 7.3 3.5 1.4 0 3.3-1 3.5-2.6.1-.7.1-1-.3-1.2l-3.4-1.6c-.5-.2-.7-.1-1 .3l-1.3 1.6c-.2.2-.5.2-.9 0a11.2 11.2 0 0 1-4.1-3.8c-.2-.4-.1-.6.2-.9l1-1.3c.2-.3.2-.6.1-.9l-1.3-3c-.2-.4-.4-.4-1.4-.4Z"/>
</svg></span></a>"""


def home(founders):
    # La grille vit dans Tarifs. Conserver la bascule des offres structurées sur l’accueil mis en cache.
    publics = " ".join(money(public, "en") for _, _, _, public in PLANS) if founders else ""
    faq = "\n".join(f"<details><summary><h3>{q}</h3></summary><p>{a}</p></details>" for q, a in FAQ_HOME)
    return f"""<section class="hero wrap center motion" data-prix-publics="{publics}">
<h1>Logiciel n°&nbsp;1 <span>pour</span><br>les <span>coachs sportifs,</span><br>piloté par {eclipse()}</h1>
<div class="hero-foot"><p class="lead">«&nbsp;Tu crées son programme. Il voit sa séance en direct dans l'appli Ecleptic.<br> Tu suis ses progrès et retrouve du temps pour toi séance après séance.&nbsp;»</p>
{cta("haut", accueil=True, founders=founders)}</div></section>
{management()}
{lesson()}
{voice()}
<section class="wrap section closing">
<div class="split story">{dashboard()}<div class="copy motion">
<p class="label">À toi de jouer</p><h2>Prépare la prochaine séance de ton premier élève.</h2>
<p>Essaie avec 5 élèves dès l’envoi de ton dossier, puis 10 après le contrôle de ta carte professionnelle.</p>
</div></div><div class="center motion">{cta("bas", accueil=True, founders=founders)}</div></section>
<section class="faq wrap section"><h2>Questions fréquentes</h2>
{faq}</section>
<dialog class="agrandissement" aria-label="Aperçu de la console">
<form method="dialog"><button type="submit" autofocus>Fermer</button></form><div class="detail-ecran"></div></dialog>"""
