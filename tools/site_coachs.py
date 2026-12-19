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
    ("programmes", "Programmes", "Construis une semaine de séances et adapte-la à chaque élève.", "M7 7v10M4 10v4M17 7v10M20 10v4M7 12h10"),
    ("nutrition", "Nutrition", "Prépare un plan alimentaire à partir de tes recettes.", "M7.5 3.5v17M5 3.5v4a2.5 2.5 0 0 0 5 0v-4M17.5 20.5v-7H15q0-7 2.5-10z"),
    ("suivi", "Suivi des élèves", "Consulte les données que ton élève choisit de partager.", "M3 12.5h4L9.5 6l4.5 12 2.5-5.5H21"),
    ("agenda", "Agenda et réservation", "Ouvre des créneaux et choisis les demandes à valider.", "M4 5h16v15H4zM4 10h16M8 3v4M16 3v4"),
    ("messagerie", "Messagerie", "Une messagerie pro, à part de ton WhatsApp perso.", "M4 5h16v11H10l-5 4v-4H4z"),
    ("paiements", "Paiements et factures", "Encaisse un pack de séances et retrouve sa facture.", "M3 6h18v12H3zM3 10h18M7 15h4"),
    ("bilans", "Bilans et questionnaires", "Le bilan de la semaine, rempli par ton élève.", "M5 5h14v16H5zM9 5V3h6v2M9 13l2 2 4-5"),
    ("page-publique", "Page publique", "Ta page, tes formules, ta prise de rendez-vous.", "M3 12h18M12 3a9 9 0 1 1 0 18 9 9 0 0 1 0-18M12 3q7 9 0 18-7-9 0-18"),
)
TRIAL_FAQ = ("Comment fonctionne l’essai gratuit ?",
             "Tu as 15 jours sans carte bancaire dès l’envoi de ton dossier. Tu peux suivre 5 élèves avant le contrôle de ta carte professionnelle, puis 10.")
FEES_FAQ = ("Quels frais s’ajoutent à l’abonnement ?",
            "Sur chaque paiement encaissé via Ecleptic, tu paies 1 % de frais de service en plus des frais Stripe. Cela concerne les séances, packs, abonnements, cours et factures réglées en ligne.")
TEAM_FAQ = ("Puis-je partager un abonnement Studio ?",
            "Studio couvre un seul coach, sans plafond d’élèves dans les limites d’un usage raisonnable. Pour travailler à plusieurs, chaque coach a son abonnement ou un siège de l’offre Équipe.")
FAQ_HOME = (
    TRIAL_FAQ,
    ("Mes élèves doivent-ils payer ?", "Non. L’appli est gratuite pour eux. Ils choisissent les informations qu’ils partagent avec toi et peuvent retirer leur accord à tout moment."),
    ("Faut-il déjà avoir un compte chez un assistant IA ?", "Tu peux utiliser Ecleptic sans IA. Pour relier un assistant, utilise ton propre compte Claude, ChatGPT ou Gemini. Le connecteur est inclus dès l’essai."),
    ("Que puis-je reprendre de mon ancien logiciel ?", "Commence par vérifier si tu peux exporter tes contacts au format CSV. Garde une copie de tes programmes et de tes historiques. Leur transfert automatique n’est pas garanti."),
    TEAM_FAQ,
    FEES_FAQ,
    ("Y a-t-il un engagement ?", "Non. Si tu résilies, ton abonnement prend fin à la fin de la période payée."),
)
FAQ_PRICING = (TRIAL_FAQ, FAQ_HOME[-1], FAQ_HOME[1], TEAM_FAQ, FEES_FAQ)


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
    note = "<small>15 jours sans carte bancaire <span>·</span> Démo de 25 min</small>" if hint else ""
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
        limit = f"{cap} élèves" if cap else '<span role="img" aria-label="Élèves sans plafond">∞</span>'
        previous = f'<s>{money(public)} €</s>' if founders else ""
        cards.append(f"""<li><h3 class="label">{name}</h3>{previous}
<strong>{money(promo if founders else public)}<sup>€</sup></strong>
<small>TTC par mois</small><div>{limit}</div></li>""")
    return '<ul class="plans">' + "".join(cards) + '</ul>'


GUARANTEES = """<ul class="guarantees"><li>15 jours d'essai, sans carte bancaire</li>
<li>Sans engagement</li><li>Toutes les fonctions dans chaque palier</li></ul>"""
CONDITIONS = """<p class="note" data-founder>Offre réservée aux coachs établis en France. Envoie ton dossier au plus tard le 31 janvier 2027
et abonne-toi sur le site avant la fin de ton essai. <a href="/cgv-coachs.html#4-bis-offre-fondateurs">CGV coachs, article 4 bis</a>.</p>"""


def pricing(founders):
    note = """<span data-founder>Prix fondateur jusqu’au 31 janvier 2027. Le prix public est barré.<br></span>""" if founders else ""
    perks = facts((("Prix bloqué", "À vie"), ("Offerts au départ", "45 jours"), ("Un parrainage", "1 mois offert en plus")))
    offer = f"""<section class="wrap section" data-founder><p class="label">Le réseau des Fondateurs · jusqu'au 31 janvier 2027</p>
<h2>Bénéficie maintenant des avantages,<br><em>deviens un fondateur</em>.</h2>{perks}
{CONDITIONS}<p class="note">45 jours offerts pour les fondateurs (temps limité). Les 15 jours d'essai sont suivis de 30 jours offerts.
Le prix reste bloqué tant que tu gardes ton abonnement sur le même palier.
La remise de parrainage s'applique au premier paiement du filleul, selon
<a href="/cgv-coachs.html#9-quater-parrainage-et-remise-zenith">l'article 9 quater</a>.</p></section>""" if founders else ""
    included = [n for _, n, _, _ in FEATURES] + ["Connecteur Claude, ChatGPT ou Gemini", "Sport Map",
                "Agendas Google et Outlook, Zapier", "L'appli de tes élèves, gratuite"]
    return f"""<section class="wrap intro center"><p class="label">Tarifs</p>
<h1>Un choix qui s'adapte<br>à ton nombre d'élèves.</h1>
<p class="lead">Toutes les fonctions dans chaque palier.<br>Choisis selon le nombre d'élèves que tu suis.</p>
{prices(founders)}<p class="note">{note} Prix TTC. TVA non applicable, art. 293 B du CGI.</p>
{CONDITIONS if founders else ""}{cta("haut", hint=False)}{GUARANTEES}</section>
<section id="inclus" class="wrap section"><p class="label">Dans chaque palier</p>
<div class="split"><h2>Tu ne choisis pas<br>tes fonctions. <em>Tu&nbsp;les&nbsp;as.</em></h2>
<p>Le connecteur est inclus dès l’essai. Tu utilises ton propre compte Claude, ChatGPT ou Gemini.</p></div>
<ul class="lines included">{"".join(f"<li>{n}</li>" for n in included)}</ul>
<a class="link" href="{HOME}#fonctions">Voir les fonctions →</a>
<p class="note">Les plafonds de <a href="/cgv-coachs.html#9-septies-bibliotheque-videos-d-exercice-et-stockage">vidéos et de stockage</a> varient selon le palier.
Studio couvre un seul coach. Pour plusieurs coachs, consulte <a href="/cgv-coachs.html#3-ter-equipe-et-offre-equipe">l’offre Équipe</a>.</p></section>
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


def console_image(file, width, height, alt, label):
    path = f"/assets/coachs/console-{file}-1812.webp"
    return f"""<figure class="screen {file}">
<a href="{path}"><span class="viewport"><img loading="lazy" width="{width}" height="{height}" src="{path}" alt="{alt}"></span>
<span class="expand">Agrandir {label} <span aria-hidden="true">↗</span></span></a></figure>"""


def lesson():
    providers = "".join(f'<span><img src="/assets/coachs/{n.lower()}.svg" alt="">{n}</span>' for n in ASSISTANTS)
    return f"""<section class="wrap section center between" id="entre-deux">
<p class="label">Entre deux séances</p>
<h2>Tu le vois une heure.<br>On te montre les <em>167&nbsp;autres</em>.</h2>
<p class="lead">Sommeil, repas, score de forme et récupération muscle par muscle.
Ton élève choisit ce qu’il partage avec toi.</p>
{console_image("fiche", 2120, 1800, "Fiche de Léa, élève fictive. Ses courbes de sommeil et d’alimentation sur sept jours, ses séances et son ressenti.", "la fiche de Léa")}
</section>

<section class="wrap section" id="ia">
<div class="split example">
<div><p class="label">Exemple avec une élève fictive</p>
<h2>Léa a peu dormi.<br><em>Tu gardes la séance prévue&nbsp;?</em></h2>
<p>Tu lui demandes comment elle se sent. Elle veut courir, mais moins longtemps. Vous décidez ensemble de raccourcir la sortie.</p></div>
<div class="session motion">
<p class="label">Course à pied · Ce soir</p>
<div class="duration"><span>Séance prévue</span><strong>45 min</strong></div>
<div class="duration"><span>Proposition de ton IA</span><strong>30 min</strong></div>
<p class="decision">Tu peux encore ajuster la durée. Léa reçoit la séance dans son appli quand tu confirmes l’envoi.</p>
<div class="simulation" hidden>
<fieldset><legend>Quelle durée enverrais-tu à Léa&nbsp;?</legend>
<div class="choices">{"".join(f'<label><input type="radio" name="duree" value="{m}"{" checked" if m == 30 else ""}><span>{m} min</span></label>' for m in (25, 30, 45))}</div></fieldset>
<p role="status"></p><button class="btn" type="button">Simuler l’envoi</button></div>
</div></div>
<div class="providers"><p>{providers}</p>
<a class="link" href="/assistant-ia-coachs.html#2-relier-ton-assistant">Comment relier ton IA →</a></div>
<ul class="points"><li><b>Ton compte</b>Le connecteur est inclus dès l’essai. Tu utilises ton propre compte chez le fournisseur.</li>
<li><b>Tes accès</b>Tu choisis ce que ton assistant peut consulter dans ta console.</li>
<li><b>Son accord</b>Ton élève majeur décide séparément si ton IA peut lire ses données de santé et ses messages. Il peut revenir sur son choix.</li>
<li><b>Ta confirmation</b>Tu peux enregistrer une séance dans ta bibliothèque. Pour l’envoyer à ton élève, tu dois confirmer.</li></ul></section>"""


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
    for slug, label, desc, icon in FEATURES:
        article, task = examples[slug]
        links.append(f"""<li id="{slug}"><a href="{HOME}{article}.html">
<svg aria-hidden="true" viewBox="0 0 24 24"><path d="{icon}"/></svg>
<h3>{label}</h3><p>{desc}</p><span>Guide · {task} →</span></a></li>""")
    return f"""<section class="wrap section" id="fonctions">
<div class="split"><h2>Ta journée,<br><em>dans ta console.</em></h2>
<p>Retrouve les séances du jour, les messages en attente et les programmes à renouveler. Tu sais par où commencer.</p></div>
{console_image("accueil", 2560, 1604, "Tableau de bord de démonstration avec les séances du jour et les programmes à renouveler.", "le tableau de bord")}
<ul class="features">{"".join(links)}</ul>
<details class="creation"><summary>Voir un exemple de séance créée avec Claude</summary>
<p>« Claude, prépare-moi une séance Hyrox pour Bastien. »</p>
<p class="note">Exemple fictif. Une fois la création acceptée, la séance rejoint ta bibliothèque. Tu peux la relire avant de l’envoyer.</p>
<div class="viewport"><img loading="lazy" src="/assets/coachs/pub-console-hyrox.webp" alt="Séance Hyrox dans la console, avec huit stations et une course entre chaque station"></div></details>
<ul class="stats motion"><li>6 238<small>Machines</small></li><li>1 000<small>Recettes</small></li>
<li>65<small>Sports</small></li><li>182<small>Compléments</small></li></ul></section>"""


def home_prices(founders):
    offer = f"""<div class="offer" data-founder>
<h3>45 jours offerts aux Fondateurs</h3>
<p>15 jours d’essai, puis 30 jours offerts. Ton prix reste bloqué tant que tu gardes ton abonnement sur le même palier.</p>
{CONDITIONS}</div>""" if founders else ""
    return f"""<section id="tarifs" class="wrap section center summary">
<p class="label">Tarifs</p><h2>Combien d’élèves<br><em>accompagnes-tu&nbsp;?</em></h2>
<p class="lead">Toutes les fonctions dans chaque palier. Un abonnement par coach.</p>
{prices(founders)}
{offer}
<p class="note">Sur les paiements encaissés via Ecleptic, compte 1 % de frais de service en plus des frais Stripe.</p>
<a class="link" href="{PRICING}">Voir les quatre tarifs et leurs conditions →</a></section>"""


def home(founders):
    return f"""<section class="hero wrap center motion">
<div class="crest"><div class="tile"><img src="{LOGO}" alt="Ecleptic Coach"></div></div>
<h1>Logiciel n°&nbsp;1<span class="mobile-break"> </span>pour<span class="desktop-break"> </span>ton<span class="mobile-break"> </span>coaching sportif,<br>piloté par {eclipse()}</h1>
<div class="hero-foot"><p class="lead">Suis la récupération de tes élèves.<br> Adapte leur prochaine séance avec ton IA.</p>
{cta("haut")}</div></section>
{lesson()}
<section class="wrap section split" id="appli">
<div class="app"><img loading="lazy" src="/assets/coachs/corps-face.webp" alt="Muscles sollicités sur le corps en 3D">
<img loading="lazy" src="/assets/coachs/app-alimentation-masque.webp" alt="Les repas dans l’appli de l’élève"></div>
<div><p class="label">L’appli de tes élèves</p>
<h2>Sa séance en poche.<br><em>L’appli gratuite.</em></h2>
<p>Ton élève retrouve sa séance, ajoute ses repas en photo et voit les muscles sollicités sur son corps en 3D.</p>
<p>Il veut suivre sa récupération, comme avec Whoop ou Bevel&nbsp;? Il peut saisir sa nuit sans bracelet. Pour voir ses phases de sommeil, il lui faut une montre qui les mesure.</p>
<a class="link" href="/">Découvrir l’appli →</a></div></section>

{management()}
<section class="wrap section split" id="sport-map"><div><p class="label">Sport Map</p>
<h2>Du premier contact<br><em>à la séance d’essai.</em></h2>
<p>Une personne cherche un coach près de chez elle. Elle découvre tes spécialités, consulte ta page et te demande une séance d’essai.</p>
<p>Tu choisis ce qui apparaît sur la carte, de ta ville à ta salle.</p></div>
<img loading="lazy" src="/assets/coachs/carte-france-site.svg" alt="La France avec six villes repérées sur la Sport Map"></section>

<section class="wrap section trial"><h2>Ce que tu as <em>dès l’essai.</em></h2>
{facts((("Sans carte bancaire, dès l’envoi du dossier", "15 jours"),
        ("Avant le contrôle de ta carte professionnelle", "Jusqu’à 5 élèves"),
        ("Après le contrôle", "Jusqu’à 10 élèves")))}</section>
{home_prices(founders)}
{questions(FAQ_HOME)}
<section class="wrap section center closing"><h2>Prépare la prochaine séance<br><em>de ton premier élève.</em></h2>{cta("bas")}</section>"""
