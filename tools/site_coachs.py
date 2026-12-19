"""Pages publiques d'Ecleptic Coach, générées avec le Journal."""
from datetime import date

HOME = "/coachs/"
PRICING = "/coachs/tarifs/"
GUIDES = "/coachs/guides/"
LOGIN = "https://coach.ecleptic.health/connexion"
TRIAL = LOGIN + "?inscription=1"
DEMO = "https://calendar.app.google/8Qans2NdSGmFuLDa8"
LOGO = "/assets/coachs/logo-ecleptic-transparent.png"
ASSISTANTS = ("Claude", "ChatGPT", "Gemini")
END = date(2027, 1, 31)
# Nom, plafond, prix fondateur et prix public mensuels en centimes.
PLANS = (("Starter", 10, 2499, 2999), ("Solo", 20, 3299, 3999),
         ("Pro", 40, 3999, 4799), ("Studio", None, 4499, 5399))
FEATURES = (
    ("programmes", "Programmes", "Trois semaines de programme, prêtes en cinq minutes.", "M7 7v10M4 10v4M17 7v10M20 10v4M7 12h10"),
    ("nutrition", "Nutrition", "Plans alimentaires, et 1 000 recettes prêtes à proposer.", "M7.5 3.5v17M5 3.5v4a2.5 2.5 0 0 0 5 0v-4M17.5 20.5v-7H15q0-7 2.5-10z"),
    ("suivi", "Suivi des élèves", "Tu sais comment va ton élève avant qu'il passe la porte.", "M3 12.5h4L9.5 6l4.5 12 2.5-5.5H21"),
    ("agenda", "Agenda et réservation", "Tes élèves réservent. Tu valides. Les rappels partent seuls.", "M4 5h16v15H4zM4 10h16M8 3v4M16 3v4"),
    ("messagerie", "Messagerie", "Une messagerie pro, à part de ton WhatsApp perso.", "M4 5h16v11H10l-5 4v-4H4z"),
    ("paiements", "Paiements et factures", "Tes séances vendues, tes factures faites.", "M3 6h18v12H3zM3 10h18M7 15h4"),
    ("bilans", "Bilans et questionnaires", "Le bilan de la semaine, rempli par ton élève.", "M5 5h14v16H5zM9 5V3h6v2M9 13l2 2 4-5"),
    ("page-publique", "Page publique", "Ta page, tes formules, ta prise de rendez-vous.", "M3 12h18M12 3a9 9 0 1 1 0 18 9 9 0 0 1 0-18M12 3q7 9 0 18-7-9 0-18"),
)
FAQ_HOME = (
    ("C'est quoi, Ecleptic Coach ?", "Une console web pour les coachs sportifs : programmes, nutrition, agenda, messagerie, paiements. Et une appli gratuite pour tes élèves."),
    ("L'essai est-il vraiment gratuit ?", "Oui. 15 jours, sans carte bancaire, jusqu'à 10 élèves."),
    ("Mes élèves doivent-ils payer ?", "Non. L'appli est gratuite pour eux, et fonctionne sans bracelet."),
    ("Comment mon IA se relie-t-elle à ma console ?", "Par un connecteur. Claude, ChatGPT ou Gemini lit et écrit dans ta console. Rien ne part vers un élève sans ton accord."),
    ("Mon élève sait-il ce que je vois ?", "Oui. Il choisit ce qu'il partage avec toi, et peut revenir dessus quand il veut."),
    ("Y a-t-il un engagement ?", "Non. Tu arrêtes quand tu veux."),
)
FAQ_PRICING = (
    ("L'essai demande-t-il une carte bancaire ?", "Non. Tu as 15 jours sans carte bancaire, avec 5 élèves avant le contrôle de ta carte professionnelle et 10 ensuite."),
    FAQ_HOME[-1],
    ("Mes élèves paient-ils l'appli ?", "Non. Elle est gratuite pour eux."),
    ("Y a-t-il des frais sur les séances que je vends ?", "1 % sur les séances vendues par Ecleptic, en plus des frais de Stripe."),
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


def schema(site, path, title, faq, founders):
    crumbs = [("Ecleptic", "/"), ("Ecleptic Coach", HOME)]
    if path != HOME:
        crumbs.append((title, path))
    items = [{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i, "name": label, "item": site + url}
        for i, (label, url) in enumerate(crumbs, 1)]}]
    if faq:
        items.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in faq]})
        offers = []
        for name, _, promo, public in PLANS:
            offer = {"@type": "Offer", "name": name, "url": site + PRICING,
                     "priceCurrency": "EUR", "price": money(promo if founders else public, "en")}
            if founders:
                offer.update(priceValidUntil=END.isoformat(), eligibleRegion="FR", name=name + " Fondateur")
            offers.append(offer)
        items.append({"@context": "https://schema.org", "@type": "SoftwareApplication",
                      "name": "Ecleptic Coach", "applicationCategory": "BusinessApplication",
                      "operatingSystem": "Web", "url": site + HOME, "offers": offers})
    return items


def brand():
    return f'<a class="brand" href="{HOME}"><img src="{LOGO}" alt="">Ecleptic <b>Coach</b></a>'


def nav(path):
    def link(url, label):
        current = ' aria-current="page"' if path == url else ''
        return f'<a href="{url}"{current}>{label}</a>'

    def group(title, indices):
        links = "".join(f'<a href="{HOME}#{slug}">{label}<small>{desc}</small></a>'
                        for slug, label, desc, _ in (FEATURES[i] for i in indices))
        return f'<div><p class="label">{title}</p>{links}</div>'

    return f"""<a class="skip" href="#contenu">Aller au contenu</a>
<header><div class="wrap top">{brand()}
<button type="button" class="toggle" aria-expanded="false" aria-controls="menu">Menu <span aria-hidden="true">☰</span></button>
<nav id="menu" aria-label="Site coachs">
<details><summary>Fonctions</summary>
<div class="panel"><div class="wrap">
{group("Entraîner et suivre", (0, 1, 2, 6))}
{group("Gérer ton activité", (3, 4, 5, 7))}
<div><p class="label">Autour de la console</p>
<a href="{HOME}#sport-map">Sport Map</a><a href="{HOME}#appli">L'appli de l'élève</a>
<a href="{PRICING}#inclus">Équipe et studios</a><a href="/api-coachs.html">Intégrations</a>
<a class="link" href="{HOME}#fonctions">Toutes les fonctions →</a></div>
</div></div></details>
<a href="{HOME}#ia">IA</a>{link(PRICING, "Tarifs")}{link(GUIDES, "Guides")}
<a class="login" href="{LOGIN}">Se connecter</a>
<a class="btn" data-essai="barre" href="{TRIAL}">Essai gratuit</a>
</nav></div></header>"""


def footer():
    features = "".join(f'<li><a href="{HOME}#{s}">{n}</a></li>' for s, n, _, _ in FEATURES[:6])
    ai = "".join(f'<li><a href="/assistant-ia-coachs.html#{n.lower()}">{n}</a></li>' for n in ASSISTANTS)
    return f"""<footer><div class="wrap">
<div class="cols"><div>{brand()}<p>La console des coachs sportifs.<br>L'appli de leurs élèves.</p></div>
<div><h2 class="label">Fonctions</h2><ul>{features}</ul></div>
<div><h2 class="label">Ton IA</h2><ul>{ai}</ul></div>
<div><h2 class="label">Ressources</h2><ul>
<li><a href="{PRICING}">Tarifs</a></li><li><a href="{GUIDES}">Guides</a></li>
<li><a href="{DEMO}">Démo</a></li><li><a href="/api-coachs.html">API</a></li>
<li><a href="/">L'appli Ecleptic</a></li></ul></div></div>
<div class="fine"><div><a href="/a-propos.html">À propos</a> · <a href="/mentions-legales.html">Mentions légales</a> ·
<a href="/cgv-coachs.html">CGV coachs</a> · <a href="/confidentialite.html">Confidentialité</a> ·
<a href="mailto:contact@ecleptic.app">Contact</a> · <a href="/en/coaches/?lang=en" lang="en">English</a></div>
<p>Ecleptic est une application de bien-être. Ses contenus ne remplacent pas un avis médical et ne constituent pas un dispositif médical.</p></div>
</div></footer>"""


def cta(place, hint=True):
    note = "<small>15 jours, sans carte bancaire</small>" if hint else ""
    return f"""<div class="cta"><div>
<a class="btn filled" data-essai="{place}" href="{TRIAL}">Commencer mon essai</a>
<a class="btn" href="{DEMO}">Je veux une démo&nbsp;!</a>
</div>{note}</div>"""


def questions(faq):
    rows = "".join(f"<li><h3>{q}</h3><p>{a}</p></li>" for q, a in faq)
    return f'<section class="wrap section"><h2 class="label">Questions fréquentes</h2><ul class="rows">{rows}</ul></section>'


def facts(rows):
    return '<ul class="rows facts">' + "".join(f'<li><span>{a}</span><b>{b}</b></li>' for a, b in rows) + '</ul>'


def prices(founders):
    cards = []
    for name, cap, promo, public in PLANS:
        label = "Pro · recommandé" if name == "Pro" else name
        limit = f"{cap} élèves" if cap else '<span role="img" aria-label="Élèves sans plafond">∞</span>'
        previous = f'<s>{money(public)} €</s>' if founders else ""
        cards.append(f"""<li><h3 class="label">{label}</h3>{previous}
<strong>{money(promo if founders else public)}<sup>€</sup></strong>
<small>TTC par mois</small><div>{limit}</div></li>""")
    return '<ul class="plans">' + "".join(cards) + '</ul>'


GUARANTEES = """<ul class="guarantees"><li>15 jours d'essai, sans carte bancaire</li>
<li>Sans engagement</li><li>Toutes les fonctions dans chaque palier</li></ul>"""
CONDITIONS = """<p class="note" data-founder>Offre réservée aux coachs établis en France qui envoient leur dossier jusqu'au 31 janvier 2027
et s'abonnent sur le site avant la fin de l'essai. <a href="/cgv-coachs.html#4-bis-offre-fondateurs">CGV coachs, article 4 bis</a>.</p>"""


def pricing(founders):
    note = """<span data-founder>Prix fondateur jusqu'au 31 janvier 2027. Au-dessus, barré : le prix public.<br></span>""" if founders else ""
    perks = facts((("Prix bloqué", "À vie"), ("Offerts au départ", "45 jours"), ("Un parrainage", "1 mois offert en plus")))
    offer = f"""<section class="wrap section" data-founder><p class="label">Le réseau des Fondateurs · jusqu'au 31 janvier 2027</p>
<h2>Bénéficie maintenant des avantages,<br><em>deviens un fondateur</em>.</h2>{perks}
{CONDITIONS}<p class="note">45 jours offerts pour les fondateurs (temps limité). Les 15 jours d'essai sont suivis de 30 jours offerts.
Le prix reste bloqué tant que tu gardes ton abonnement sur le même palier.
La remise de parrainage s'applique au premier paiement du filleul, selon
<a href="/cgv-coachs.html#9-quater-parrainage-et-remise-zenith">l'article 9 quater</a>.</p></section>""" if founders else ""
    included = [n for _, n, _, _ in FEATURES] + ["Ton IA : Claude, ChatGPT ou Gemini", "Sport Map",
                "Agendas Google et Outlook, Zapier", "L'appli de tes élèves, gratuite"]
    return f"""<section class="wrap intro center"><p class="label">Tarifs</p>
<h1>Un choix qui s'adapte<br>à ton nombre d'élèves.</h1>
<p class="lead">Toutes les fonctions dans chaque palier.<br>Seul le nombre d'élèves change.</p>
{prices(founders)}<p class="note">{note} Prix TTC. TVA non applicable, art. 293 B du CGI.</p>
{CONDITIONS if founders else ""}{cta("haut", hint=False)}{GUARANTEES}</section>
<section id="inclus" class="wrap section"><p class="label">Dans chaque palier</p>
<div class="split"><h2>Tu ne choisis pas<br>tes fonctions. <em>Tu&nbsp;les&nbsp;as.</em></h2>
<p>Du premier palier au dernier, la console est la même. Ton IA aussi, dès l'essai.</p></div>
<ul class="lines included">{"".join(f"<li>{n}</li>" for n in included)}</ul>
<a class="link" href="{HOME}#fonctions">Voir les fonctions →</a>
<p class="note">Pour ton équipe ou ton studio, consulte les <a href="/cgv-coachs.html">conditions de vente des coachs</a>.</p></section>
{offer}{questions(FAQ_PRICING)}
<section class="wrap section center"><h2>Fais passer ton coaching<br>à <em>un autre niveau</em>.</h2>{cta("bas")}</section>"""


def eclipse():
    logos, names = [], []
    for i, name in enumerate(ASSISTANTS):
        shift = f'style="--shift:{(i - 3) * 2.4 - 1.5:.1f}s"'
        logos.append(f'<span {shift}><img src="/assets/coachs/{name.lower()}.svg" alt=""></span>')
        letters = "".join(f'<i style="--delay:{.30 + .70 * (j / (len(name) - 1))**2:.2f}s">{c}</i>'
                          for j, c in enumerate(name))
        names.append(f'<span {shift}>{letters}</span>')
    return f"""<span class="eclipse" role="img" aria-label="Claude, ChatGPT ou Gemini">
<span class="disc" aria-hidden="true">{"".join(logos)}</span>
<span class="names" aria-hidden="true">{"".join(names)}</span></span>"""


def conversation():
    panels = []
    for agent, request, title, screen, icon in (
        ("Claude", "un programme Hyrox<br>pour Bastien", "Hyrox · Bastien", "hyrox", "claude"),
        ("ChatGPT", "un programme alimentaire<br>protéiné pour Léa", "Régime · Léa", "regime", "chatgpt-noir")
    ):
        panels.append(f"""<div class="exchange {screen}">
<p>« {agent}, crée-moi {request}. »</p>
<div class="answer"><img loading="lazy" src="/assets/coachs/pub-{icon}.svg" alt="">
C’est tout bon, ton programme est créé dans ta <b>console</b>.</div>
<div class="program"><img loading="lazy" src="/assets/coachs/pub-console-{screen}.webp" alt="Programme dans la console"></div>
<span class="pill">✓ &nbsp; {title}</span></div>""")
    providers = "".join(f'<span><img src="/assets/coachs/{n.lower()}.svg" alt="">{n}</span>' for n in ASSISTANTS)
    return f"""<div class="conversation motion" id="ia">
<div class="mic" aria-hidden="true">
<span><svg viewBox="0 0 24 24"><circle cx="12" cy="14" r="7"/><path d="M12 14v-4M10 3h4M12 3v3"/></svg></span>
<span><svg viewBox="0 0 24 24"><path d="M6 6v12M3 9v6M18 6v12M21 9v6M6 12h12"/></svg></span>
<svg viewBox="0 0 24 24"><rect x="9" y="2" width="6" height="13" rx="3"/>
<path d="M5 11a7 7 0 0 0 14 0M12 18v4M9 22h6"/></svg></div>
{"".join(panels)}</div>
<div class="providers wrap"><p>Se relie à {providers}</p>
<a class="link" href="/assistant-ia-coachs.html#2-relier-ton-assistant">Relier ton IA →</a></div>"""


def home(founders):
    cards = "".join(f"""<li id="{slug}"><svg aria-hidden="true" viewBox="0 0 24 24"><path d="{icon}"/></svg>
<h3>{label}</h3><p>{desc}</p></li>""" for slug, label, desc, icon in FEATURES)
    highlights = facts((("Ce que ton élève vit entre deux séances", "Sur sa fiche"),
                        ("Fonctions réservées aux paliers hauts", "Aucune"),
                        ("Ton IA : Claude, ChatGPT ou Gemini", "Incluse, essai compris")))
    launch = f"""<div class="feature wrap motion offer" data-founder>
<div><p class="label">Pour les coachs sportifs</p><h2>Prix bloqué à vie.<br>45 jours offerts.</h2>
<p>Crée ta console dès maintenant.</p>{CONDITIONS}</div>
<div class="art" aria-hidden="true"><div class="lock"><i></i></div>
<span class="pill">∞ &nbsp; Ton prix bloqué à vie</span><span class="pill">45 jours offerts</span></div></div>""" if founders else ""
    caption = 'Tarifs<span data-founder> · prix fondateur jusqu’au 31 janvier 2027</span>' if founders else "Tarifs"
    return f"""<section class="center hero">
<div class="headline wrap motion"><div class="tile"><img src="{LOGO}" alt="Ecleptic"></div>
<h1>Logiciel n°&nbsp;1<span class="mobile-break"> </span>pour<span class="desktop-break"> </span>ton<span class="mobile-break"> </span>coaching sportif,<br>piloté par {eclipse()}</h1>
<p class="lead">Programmes, nutrition, agenda, paiements.<br> Et ce que ton élève vit entre deux séances.</p></div>
{cta("haut")}{conversation()}
<figure class="screen wrap"><img width="2560" height="1604" loading="lazy" src="/assets/coachs/console-accueil-1812.webp"
 alt="Le tableau de bord de la console avec ventes du mois, séances du jour et élèves à relancer."></figure>
<ul class="wrap stats motion"><li>6 238<small>Machines</small></li><li>1 000<small>Recettes</small></li>
<li>65<small>Sports</small></li><li>182<small>Compléments</small></li></ul></section>

<section class="feature wrap motion">
<div><p class="label">Ecleptic</p><h2>Maintenant tu sais<br>si Léa a fait soirée.</h2>
<p>Sommeil, repas, séances : tout arrive dans ta console.</p></div>
<div class="art"><div class="student">
<div><b>Léa<small>Aujourd’hui</small></b><strong>54</strong></div>
<div>Sommeil <b>4 h 10</b></div><div>Repas <b>3 sur 3</b></div><div>Séance <b>Faite</b></div></div>
<span class="pill">Repas ajouté</span><span class="pill">✓ &nbsp; Séance terminée</span></div></section>

<section class="wrap center between" id="entre-deux"><p class="label">Entre deux séances</p>
<h2>Tu le vois une heure.<br>On te montre les <em>167 autres</em>.</h2>
<p class="lead">Sommeil, repas, score de forme, récupération muscle par muscle : sur la fiche de ton élève, avec son accord.</p>
<p class="label">Dans ta console, la fiche de Léa</p>
<figure class="screen file"><img loading="lazy" width="2120" height="1800" src="/assets/coachs/console-fiche-1812.webp"
 alt="La fiche d'une élève dans la console avec corps et âge, sommeil, alimentation et séances."></figure>
<ul class="points"><li><b>Sommeil</b>Sa nuit, avant qu'il passe la porte.</li>
<li><b>Repas</b>Ce qu'il mange vraiment, jour après jour.</li>
<li><b>Score de forme</b>En forme ou fatigué : tu adaptes la séance.</li>
<li><b>Récupération</b>Muscle par muscle, sur son corps en 3D.</li></ul>
<p class="note">L'élève choisit ce qu'il partage.</p></section>

<section class="wrap section split" id="appli">
<div class="app"><img loading="lazy" src="/assets/coachs/corps-face.webp" alt="Muscles sollicités sur le corps en 3D">
<img loading="lazy" src="/assets/coachs/app-alimentation-masque.webp" alt="Les repas dans l'appli de l'élève"></div>
<div><p class="label">L'appli de tes élèves</p><h2>Le niveau de Whoop et Bevel.<br><em>Sans bracelet. À 0 €.</em></h2>
<ul class="lines"><li>Sommeil, alimentation, entraînement, récupération</li>
<li>Ses repas en photo, son score de forme chaque matin</li><li>Après ta séance, chaque muscle travaillé se colore</li></ul>
<a class="link" href="/">Découvrir l'appli →</a></div></section>

<section class="wrap section" id="fonctions"><div class="split">
<h2>Fonction par fonction</h2><p>Tout est dans chaque palier. Aucune fonction réservée aux paliers hauts.</p></div>
<ul class="features">{cards}</ul><a href="{PRICING}#inclus" class="link">Voir les fonctions incluses →</a></section>

<section class="wrap section split" id="sport-map"><div><p class="label">Sport Map</p>
<h2>Tu intègres la Sport Map.<br><em>Ton client te trouve à deux pas de chez lui.</em></h2>
<ul class="lines"><li>Dans l'appli, ils cherchent un coach autour d'eux, de 1 à 50 km</li>
<li>Ton profil, tes spécialités, un bouton pour une séance d'essai</li>
<li>Tu choisis ce que tu montres : ta salle, ton adresse ou ta ville</li></ul></div>
<img loading="lazy" src="/assets/coachs/carte-france-site.svg" alt="La France avec six villes repérées sur la Sport Map"></section>

{launch}<section class="wrap center summary">
<div><p class="label">{caption}</p><h2>Un choix qui s'adapte<br>à ton nombre d'élèves.</h2>
{prices(founders)}{GUARANTEES}</div><a class="link" href="{PRICING}">Le détail des tarifs →</a></section>

<section class="wrap section"><p class="label">Face aux autres</p>
<h2>Ce qui change,<br>en trois lignes.</h2>{highlights}</section>
{questions(FAQ_HOME)}
<section class="wrap section center"><div class="feature motion">
<div><p class="label">Pour les coachs sportifs</p><h2>On est les meilleurs,<br>tout simplement.</h2></div>
<div class="art dashboard"><img loading="lazy" src="/assets/coachs/console-accueil-1812.webp" alt="Tableau de bord Ecleptic Coach">
<span class="pill">Séances</span><span class="pill">Nutrition</span><span class="pill">Agenda</span><span class="pill">Factures</span></div>
</div>{cta("bas")}</section>"""
