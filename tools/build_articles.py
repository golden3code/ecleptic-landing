#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Génère les pages articles + l'index /articles/ + sitemap.xml.

Pour ajouter un article : ajouter une entrée dans ARTICLES puis lancer
    python3 tools/build_articles.py
depuis la racine du repo landing, et commiter les fichiers générés.
"""
import os, html, re, sys
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import site_coachs as C
import parcours_coachs as parcours
import fonctions_coachs
import anglais_coachs as anglais
import comparateur_coachs as comparateur
import i18n as I  # noqa: E402  (site bilingue : textes, chemins, routage)

SITE = "https://ecleptic.health"
TF_LINK = "https://testflight.apple.com/join/H5CQgDa7"
POSTHOG_KEY = "phc_wzjqudiS3KH7MeMii8h6HmUR2onfQR5iasjhAs53AL2B"

# slug, title (H1 + <title>), description (meta), date ISO, body HTML
# Les articles vivent dans tools/satellites/*.py (liste ENTRIES, même format),
# y compris les 13 premiers (batch_0_piliers.py). Format d'une entrée :
#   slug, cat (un des DOMAINS), title, description (140-160 c.), date ISO,
#   body (HTML), faq [{q, a}] ×3, sources [{t, u}] ×3-6, updated (optionnel).
ARTICLES = []

# Satellites longue traîne : chargés depuis tools/satellites/*.py (chaque fichier
# expose une liste ENTRIES au meme format que ARTICLES). Garde ce fichier lisible
# et permet d'ajouter des lots sans toucher au coeur du generateur.
def _load_satellites():
    import glob as _glob, importlib.util as _ilu
    d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "satellites")
    out = []
    for f in sorted(_glob.glob(os.path.join(d, "*.py"))):
        if os.path.basename(f).startswith("_"):
            continue
        spec = _ilu.spec_from_file_location(os.path.basename(f)[:-3], f)
        mod = _ilu.module_from_spec(spec)
        spec.loader.exec_module(mod)
        out.extend(getattr(mod, "ENTRIES", []))
    return out


ARTICLES = ARTICLES + _load_satellites()


# --- Publication programmée (drip) -----------------------------------------
# tools/schedule.py expose SCHEDULE = {slug: "AAAA-MM-JJ"} : la date à laquelle
# l'article devient public. Un article dont la date est dans le futur n'est PAS
# généré (ni page, ni index, ni sitemap) et les liens internes vers lui sont
# neutralisés — aucun lien mort possible. Le cron GitHub Actions rebuild chaque
# jour : l'article apparaît tout seul le jour venu. Les articles absents de
# SCHEDULE gardent leur propre "date" (publication immédiate — piliers, etc.).
def _load_schedule():
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "schedule.py")
    if not os.path.exists(p):
        return {}
    import importlib.util as _ilu
    spec = _ilu.spec_from_file_location("_ecleptic_schedule", p)
    mod = _ilu.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return dict(getattr(mod, "SCHEDULE", {}))


SCHEDULE = _load_schedule()
for _a in ARTICLES:
    if _a["slug"] in SCHEDULE:
        _a["date"] = SCHEDULE[_a["slug"]]  # la date programmée fait foi (byline + gating)

# Date de build : aujourd'hui, ou override ECLEPTIC_BUILD_DATE (tests / rejeu).
_bd = os.environ.get("ECLEPTIC_BUILD_DATE")
TODAY = date.fromisoformat(_bd) if _bd else date.today()

ARTICLES_ALL = ARTICLES  # corpus complet (y compris articles à venir)
ARTICLES = [a for a in ARTICLES_ALL if date.fromisoformat(a["date"]) <= TODAY]
LIVE_SLUGS = {a["slug"] for a in ARTICLES}
ARTICLE_IDX = {a["slug"]: a for a in ARTICLES_ALL}


# --- Guides pour les coachs (/coachs/, /en/coaches/) --------------------------
# Rubrique à part du Journal : mêmes gabarit et photos, mais son calendrier, sa page
# d'accueil et son bloc de fin. tools/coachs/batch_*.py expose ENTRIES, dates dans
# COACH_SCHEDULE (tools/schedule.py). Tant que le premier guide n'est pas sorti, rien
# n'existe sur le site : ni page, ni lien du bandeau, ni entrée du sitemap.
# Guides en espagnol, allemand, italien, néerlandais, portugais (lot L10) : le bouton
# « Se connecter » n'y apparaît qu'à l'ouverture de l'espace coach dans les pays de la
# langue (vague 1 prévue le 15/12/2026, PLAN-COACH-INTERNATIONAL.md). Jusque-là, « Me
# prévenir » (e-mail prérempli), même si le site français est ouvert. Le portugais vise le Portugal
# (vague 1) et le Brésil (vague 3) : à n'ouvrir qu'en connaissance de cause.
COACH_INTL_LIVE = {"es": False, "de": False, "it": False, "nl": False, "pt": False}
INTL_BUILT = I.INTL_LIVE and I.EN_LIVE  # les 5 langues renvoient vers le site anglais


def coach_open(lang):
    """Espace coach ouvert aux lecteurs de cette langue : « Se connecter » au lieu de « Me prévenir »."""
    return lang in ("fr", "en") or COACH_INTL_LIVE.get(lang, False)


def _load_coachs():
    import glob as _glob, importlib.util as _ilu
    here = os.path.dirname(os.path.abspath(__file__))
    spec = _ilu.spec_from_file_location("_ecleptic_schedule_c", os.path.join(here, "schedule.py"))
    mod = _ilu.module_from_spec(spec)
    spec.loader.exec_module(mod)
    sched = dict(getattr(mod, "COACH_SCHEDULE", {}))
    out = []
    for f in sorted(_glob.glob(os.path.join(here, "coachs", "*.py"))):
        if os.path.basename(f).startswith("_"):
            continue
        spec = _ilu.spec_from_file_location("coachs_" + os.path.basename(f)[:-3], f)
        m = _ilu.module_from_spec(spec)
        spec.loader.exec_module(m)
        out.extend(getattr(m, "ENTRIES", []))
    for a in out:
        if a["slug"] not in sched:
            raise ValueError("guide coach absent du calendrier : %s" % a["slug"])
        a["silo"], a["date"] = "coachs", sched[a["slug"]]
    return out


COACH_ALL = _load_coachs()
COACHS = sorted((a for a in COACH_ALL if date.fromisoformat(a["date"]) <= TODAY),
                key=lambda a: a["date"], reverse=True)
COACH_MORE_SOON = any(date.fromisoformat(a["date"]) > TODAY for a in COACH_ALL)
LIVE_SLUGS |= {a["slug"] for a in COACHS}
ARTICLE_IDX.update({a["slug"]: a for a in COACH_ALL})
COACH_TOPICS = ["Statut et droit", "Métier", "Clients", "Tarifs et revenus", "En ligne", "Logiciels", "Formation"]
COACH_TOPICS_EN = {"Statut et droit": "Legal status", "Métier": "The job", "Clients": "Clients",
                   "Tarifs et revenus": "Pricing", "En ligne": "Online", "Logiciels": "Software",
                   "Formation": "Training"}
COACH_TOPICS_INTL = {
    "es": {"Statut et droit": "Estatus legal", "Métier": "El oficio", "Clients": "Clientes",
           "Tarifs et revenus": "Tarifas", "En ligne": "Online", "Logiciels": "Software", "Formation": "Formación"},
    "de": {"Statut et droit": "Rechtliches", "Métier": "Der Beruf", "Clients": "Kunden",
           "Tarifs et revenus": "Preise", "En ligne": "Online", "Logiciels": "Software", "Formation": "Ausbildung"},
    "it": {"Statut et droit": "Aspetti legali", "Métier": "Il mestiere", "Clients": "Clienti",
           "Tarifs et revenus": "Tariffe", "En ligne": "Online", "Logiciels": "Software", "Formation": "Formazione"},
    "nl": {"Statut et droit": "Juridisch", "Métier": "Het vak", "Clients": "Klanten",
           "Tarifs et revenus": "Tarieven", "En ligne": "Online", "Logiciels": "Software", "Formation": "Opleiding"},
    "pt": {"Statut et droit": "Aspectos legais", "Métier": "A profissão", "Clients": "Alunos",
           "Tarifs et revenus": "Preços", "En ligne": "Online", "Logiciels": "Software", "Formation": "Formação"},
}


def _intl_coach_dates():
    """{langue: {slug français: date de sortie}} pour les guides des 5 langues : la date du
    français, ou le calendrier décalé de tools/schedule.py (jamais avant le français)."""
    import importlib.util as _ilu
    from datetime import timedelta
    here = os.path.dirname(os.path.abspath(__file__))
    spec = _ilu.spec_from_file_location("_ecleptic_schedule_i", os.path.join(here, "schedule.py"))
    mod = _ilu.module_from_spec(spec)
    spec.loader.exec_module(mod)
    order = list(getattr(mod, "COACH_ORDER", []))
    start_all = getattr(mod, "INTL_COACH_START", None)
    per_day = max(1, int(getattr(mod, "INTL_COACH_PER_DAY", 2)))
    starts = dict(getattr(mod, "INTL_COACH_LANG_START", {}) or {})
    fr_date = {a["slug"]: a["date"] for a in COACH_ALL}
    out = {}
    for lang in I.INTL_LANGS:
        slugs = [s for s in order if s in I.INTL_ARTICLES[lang]]
        start = starts.get(lang, start_all)
        out[lang] = {}
        for i, s in enumerate(slugs):
            d = fr_date[s]
            if start:
                d = max(d, (start + timedelta(days=i // per_day)).isoformat())
            out[lang][s] = d
    return out


INTL_COACH_DATE = _intl_coach_dates()


# --- La méthode (Science-Based) : pages moteurs et fiches ---------------------
# tools/methode/*.py exposent chacun PAGE (ou PAGES) : slug, kind ("moteur" |
# "fiche"), order, label (nom court), title (h1), seo_title, description,
# lead, body (HTML), refs (liste de textes), related (slugs méthode),
# journal (slugs d'articles, n'apparaissent qu'une fois publiés), faq, date.
# Publiées immédiatement (pas de drip) sous /methode/<slug>.html.
def _load_methode():
    import glob as _glob, importlib.util as _ilu
    d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "methode")
    out = []
    for f in sorted(_glob.glob(os.path.join(d, "*.py"))):
        if os.path.basename(f).startswith("_"):
            continue
        spec = _ilu.spec_from_file_location("methode_" + os.path.basename(f)[:-3], f)
        mod = _ilu.module_from_spec(spec)
        spec.loader.exec_module(mod)
        out.extend(getattr(mod, "PAGES", []) or ([mod.PAGE] if hasattr(mod, "PAGE") else []))
    out.sort(key=lambda p: (0 if p["kind"] == "moteur" else 1, p.get("order", 99), p["slug"]))
    return out


METHODE = _load_methode()
METHODE_IDX = {p["slug"]: p for p in METHODE}


def neutralize_links(body):
    """Retire les hyperliens vers des articles pas encore publiés (garde le texte)."""
    def repl(m):
        return m.group(2) if m.group(1) not in LIVE_SLUGS else m.group(0)
    return re.sub(r'<a href="/(?:articles|coachs)/([a-z0-9-]+)\.html">(.*?)</a>', repl, body, flags=re.S)


DOMAINS = ["Sommeil", "Readiness", "Sport", "Récupération", "Alimentation",
           "Charge", "Régularité", "Humeur", "Contexte", "Énergie"]

# Pages thème du Journal (/articles/<slug>/) : une page indexable par domaine,
# avec une introduction propre, la liste des articles publiés du thème et les
# pages de la méthode liées. Une page qui n'a pas encore 2 articles en ligne
# sort en noindex et hors sitemap (elle bascule seule avec le drip).
THEMES = {
    "Sommeil": {
        "slug": "sommeil",
        "seo": "Sommeil : nos articles pour mieux dormir — Ecleptic",
        "desc": "Durée idéale, sommeil profond, café, écrans, réveils nocturnes : des articles courts et sourcés pour comprendre ton sommeil et mieux dormir dès ce soir.",
        "intro": "Le sommeil conditionne tout le reste : ta récupération, ton appétit, ton humeur, ta progression à l'entraînement. Ici, on répond aux vraies questions (combien d'heures il te faut, comment gagner du sommeil profond, à quelle heure couper le café, que faire quand tu te réveilles à 3 h du matin) avec des réponses directes, des chiffres issus de la recherche, et ce que tu peux changer dès ce soir.",
        "methode": ["besoin-de-sommeil", "readiness-score"],
    },
    "Readiness": {
        "slug": "readiness",
        "seo": "Readiness score, HRV et cœur au repos : nos articles — Ecleptic",
        "desc": "Score de préparation, fréquence cardiaque au repos, HRV basse, jours de repos : comment lire les signaux de ton corps chaque matin et décider si tu pousses.",
        "intro": "Chaque matin, ton corps envoie des signaux mesurables : ta variabilité cardiaque, ta fréquence cardiaque au repos, la qualité de ta nuit. Lus sur ta propre ligne de base, ils disent si tu peux pousser ou s'il vaut mieux lever le pied. Ces articles t'apprennent à les lire sans te tromper : ce qui est normal, ce qui doit alerter, et comment faire remonter ces chiffres durablement.",
        "methode": ["readiness-score", "variabilite-cardiaque", "frequence-cardiaque-repos", "ligne-de-base"],
    },
    "Sport": {
        "slug": "sport",
        "seo": "Sport et entraînement : progresser, nos articles — Ecleptic",
        "desc": "Séances par semaine, zone 2, VO₂max, répétitions, cardio ou musculation : des articles clairs et sourcés pour t'entraîner mieux, progresser et durer.",
        "intro": "Progresser ne demande pas de t'entraîner plus, mais mieux : la bonne fréquence, la bonne intensité, et assez de variété pour que ton corps s'adapte. Zone 2, VO₂max, nombre de séances, répétitions, cardio ou musculation : chaque article part d'une question concrète et y répond franchement, avec ce que dit la recherche et la façon de l'appliquer à ta semaine.",
        "methode": ["vo2max", "depense-energetique"],
    },
    "Récupération": {
        "slug": "recuperation",
        "seo": "Récupération sportive : nos articles — Ecleptic",
        "desc": "Courbatures, HRV, bain froid, sauna, étirements, massage : ce qui accélère vraiment la récupération après le sport, ce qui ne sert à rien, et pourquoi.",
        "intro": "Tu ne progresses pas pendant la séance, mais pendant la récupération qui la suit. Courbatures, bain froid, sauna, étirements, massage : autour de la récupération circulent beaucoup de promesses. On trie : ce qui accélère vraiment le retour à la forme, ce qui soulage sans changer grand-chose, et ce que ta variabilité cardiaque dit de l'état de ton corps.",
        "methode": ["variabilite-cardiaque", "vitaux"],
    },
    "Alimentation": {
        "slug": "alimentation",
        "seo": "Alimentation et nutrition sportive : nos articles — Ecleptic",
        "desc": "Calories, protéines, déficit calorique, créatine, hydratation, repas autour du sport : des repères chiffrés et sourcés pour bien manger selon ton objectif.",
        "intro": "Bien manger pour ton objectif tient en quelques repères solides : combien de calories, combien de protéines, quoi manger avant et après l'effort, combien boire. Ces articles te donnent les chiffres, tirés des bases officielles et de la recherche en nutrition, et la façon de les adapter à toi, sans régime miracle ni aliment interdit.",
        "methode": ["nutrition", "cibles", "depense-energetique"],
    },
    "Charge": {
        "slug": "charge",
        "seo": "Charge d'entraînement : doser tes séances — Ecleptic",
        "desc": "Surentraînement, surcharge progressive, repos entre les séries, RPE, semaine de décharge : doser ta charge d'entraînement pour progresser sans te blesser.",
        "intro": "La charge d'entraînement, c'est ce que tes séances demandent à ton corps, semaine après semaine. Trop peu, tu stagnes ; trop, tu t'épuises ou tu te blesses. Surcharge progressive, surentraînement, temps de repos, échelle d'effort perçu : ces articles t'aident à doser, à reconnaître les signaux d'alerte et à construire une progression qui dure.",
        "methode": ["readiness-score"],
    },
    "Régularité": {
        "slug": "regularite",
        "seo": "Régularité et habitudes : nos articles — Ecleptic",
        "desc": "Horaires de coucher, routine du soir, décalage horaire, habitudes qui durent : pourquoi la régularité compte autant que la durée, et comment la construire.",
        "intro": "Ton corps fonctionne sur une horloge. Te coucher, te lever, manger et t'entraîner à des heures régulières la garde bien réglée, et tout le reste en profite : sommeil, énergie, appétit. Ces articles expliquent pourquoi la régularité compte parfois plus que la durée, et comment la tenir malgré un décalage horaire, des horaires de nuit ou des semaines chargées.",
        "methode": ["besoin-de-sommeil", "ligne-de-base"],
    },
    "Humeur": {
        "slug": "humeur",
        "seo": "Stress, humeur et récupération : nos articles — Ecleptic",
        "desc": "Stress, anxiété, cortisol, cohérence cardiaque, irritabilité : ce que le mental fait à ta récupération, et les leviers simples qui aident vraiment au quotidien.",
        "intro": "Ton système nerveux ne fait pas la différence entre une semaine de rush au travail et une semaine de gros entraînement : le stress mental se paie aussi en récupération. Ces articles parlent de stress, d'anxiété, de cortisol et d'humeur, et des leviers simples qui aident, du sport à la respiration. Ils ne remplacent pas un professionnel : si tu traverses une période difficile, parles-en à ton médecin ; en cas de détresse, le 3114 répond jour et nuit.",
        "methode": ["variabilite-cardiaque"],
    },
    "Contexte": {
        "slug": "contexte",
        "seo": "Alcool, âge, cycle, chaleur : le contexte compte — Ecleptic",
        "desc": "Alcool, maladie, cycle menstruel, âge, tabac, chaleur, altitude : les facteurs qui changent ta récupération et tes performances, et comment t'y adapter.",
        "intro": "Les mêmes séances et les mêmes nuits ne donnent pas les mêmes résultats selon ton contexte : un verre la veille, une maladie qui couve, ton cycle, ton âge, la chaleur, l'altitude. Ces articles expliquent comment chacun de ces facteurs pèse sur ton corps, et comment ajuster ton entraînement et ta récupération au lieu de lutter contre.",
        "methode": ["temperature-poignet", "ligne-de-base"],
    },
    "Énergie": {
        "slug": "energie",
        "seo": "Fatigue et énergie : nos articles — Ecleptic",
        "desc": "Fatigue constante, coup de barre après manger, sieste, carence en fer, glycémie : comprendre d'où vient ta fatigue et retrouver une énergie stable toute la journée.",
        "intro": "Une fatigue qui dure a presque toujours une cause identifiable : des nuits trop courtes, des horaires irréguliers, des repas mal calés, un manque de fer, trop de charge. Ces articles t'aident à remonter la piste, du coup de barre de 14 h à la fatigue qui s'installe, et à retrouver une énergie stable. Si la fatigue persiste malgré tout, un bilan chez ton médecin s'impose.",
        "methode": ["besoin-de-sommeil", "depense-energetique"],
    },
}
THEME_MIN_INDEX = 2  # articles en ligne requis pour qu'une page thème soit indexable
THEME_BY_SLUG = {t["slug"]: d for d, t in THEMES.items()}


def theme_url(d):
    return "/articles/%s/" % THEMES[d]["slug"]


# Auteur (E-E-A-T) : signature des articles et des pages de la méthode, page /a-propos.html.
AUTHOR = {
    "name": "Auguste Phily-Priou",
    "role": "fondateur d'Ecleptic",
    "url": SITE + "/a-propos.html",
    "instagram": "https://www.instagram.com/_optimisateur/",
    # Comptes du fondateur (Person.sameAs) ; Instagram reste en tête (liens visibles de /a-propos).
    "profiles": [
        "https://www.instagram.com/_optimisateur/",
        "https://www.tiktok.com/@_optimisateur",
        "https://www.youtube.com/@optimisateur_yt",
        "https://www.threads.com/@_optimisateur",
    ],
}
AUTHOR_LD = {"@type": "Person", "@id": SITE + "/a-propos.html#auguste", "name": AUTHOR["name"],
             "jobTitle": "Fondateur d'Ecleptic", "url": AUTHOR["url"], "sameAs": AUTHOR["profiles"]}
PUBLISHER_LD = {"@type": "Organization", "@id": SITE + "/#organization", "name": "Ecleptic", "url": SITE + "/",
                "alternateName": ["Ecleptic app", "Ecleptic Health", "ecleptic.health"],
                "logo": {"@type": "ImageObject", "url": SITE + "/assets/icons/icon-512.png", "width": 512, "height": 512}}
ABOUT_UPDATED = "2026-09-30"   # date affichée et lastmod de /a-propos.html
LEGAL_UPDATED = "2026-11-21"   # date affichée de /mentions-legales.html et /en/legal-notice.html (SIREN, TVA intracommunautaire, CM2C)

# Titres Google (<title>) : Google coupe vers 60 caractères. Le suffixe « — Ecleptic »
# n'est ajouté que s'il tient ; au-delà de 60 sans suffixe, un titre court dédié.
SEO_TITLES = {
    "lumiere-bleue-ecrans-avant-de-dormir": "Écrans avant de dormir : la lumière bleue, vrai problème ?",
    "frequence-cardiaque-repos-elevee": "Fréquence cardiaque au repos élevée : les causes fréquentes",
    "manque-de-sommeil-irritabilite": "Manque de sommeil et irritabilité : pourquoi tu t'énerves",
    "sommeil-et-recuperation-musculaire": "Sommeil et récupération musculaire : tout se joue la nuit",
    "magnesium-sport-fatigue": "Magnésium : son rôle pour le sport, le sommeil et la fatigue",
    "rpe-echelle-effort-percu": "RPE : l'échelle d'effort perçu pour doser tes séances",
    "glucides-et-sport-combien": "Glucides et sport : combien en manger selon ta séance ?",
    "cafe-et-sommeil-combien-de-temps-avant": "Café : combien de temps avant de dormir faut-il l'arrêter ?",
    "sommeil-paradoxal-role": "Sommeil paradoxal : à quoi sert-il, comment en avoir plus ?",
    "cycle-menstruel-et-sport": "Cycle menstruel et sport : faut-il adapter l'entraînement ?",
}


def title_tag(t):
    """<title> : « t — Ecleptic » si ça tient dans 60 caractères, sinon t seul."""
    suffix = " — Ecleptic"
    if t.endswith(suffix):
        t = t[:-len(suffix)]
    return t + suffix if len(t) + len(suffix) <= 60 else t

# Classement « Les plus lus » (/articles/?sort=populaires).
# Actualisation automatique : `python3 tools/update_popular.py` interroge
# PostHog (article_view, 90 j) et écrit tools/popular.json, prioritaire sur
# la liste par défaut ci-dessous ; les slugs absents du json (articles trop
# récents) sont ajoutés à la suite, dans l'ordre par défaut.
POPULAR_DEFAULT = [
    "combien-heures-sommeil-par-nuit",
    "toujours-fatigue-causes",
    "proteines-par-jour-prise-de-muscle",
    "readiness-score-comment-ca-marche",
    "hrv-variabilite-frequence-cardiaque",
    "alcool-sommeil-effets",
    "combien-seances-sport-par-semaine",
    "surentrainement-signes",
    "se-coucher-meme-heure-regularite",
    "stress-recuperation-sport",
]


def load_popular():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "popular.json")
    order = []
    if os.path.exists(path):
        try:
            import json
            order = [s for s in json.load(open(path)) if isinstance(s, str)]
        except Exception:
            order = []
    known = {a["slug"] for a in ARTICLES}
    order = [s for s in order if s in known]
    return order + [s for s in POPULAR_DEFAULT if s not in order]


POPULAR = load_popular()

# ---------------------------------------------------------------------------

CSS = """:root{--gold:#D9A441;--gold-soft:#B07A2A;--ink:#F2EBDD;--muted:#9A8E77;--bg:#0B0A08;--card:#12100C;--line:rgba(242,235,221,.14);color-scheme:dark}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;background:var(--bg);color:var(--ink);line-height:1.75;font-weight:400;-webkit-font-smoothing:antialiased}
a{color:inherit}
.wrap{max-width:640px;margin:0 auto;padding:0 24px}
.wrap-wide{max-width:1080px;margin:0 auto;padding:0 24px}
.label{font-size:11px;letter-spacing:.35em;text-transform:uppercase;color:var(--muted);font-weight:400}
.label .gold{color:var(--gold)}
nav.site{display:flex;align-items:center;justify-content:space-between;max-width:1080px;margin:0 auto;padding:28px 24px}
nav.site .logo{font-size:16px;letter-spacing:.45em;text-transform:uppercase;color:var(--ink);font-weight:300;text-decoration:none}
nav.site .links{display:flex;gap:26px;font-size:11px;letter-spacing:.22em;text-transform:uppercase}
nav.site .links a{color:var(--muted);text-decoration:none;font-weight:400}
nav.site .links a.on{color:var(--ink)}
nav.site .links a:hover{color:var(--gold)}
nav.site .langsw{display:inline-flex;gap:10px;padding-left:18px;border-left:1px solid var(--line)}
nav.site .langsw a{color:var(--muted);padding:8px 5px;margin:-8px -5px}
nav.site .langsw a.on{color:var(--gold)}
@media(max-width:560px){nav.site .langsw{padding-left:12px}nav.site{flex-direction:column;align-items:flex-start;gap:16px;padding:22px 24px}nav.site .links{gap:14px;font-size:10px;letter-spacing:.16em;flex-wrap:wrap}nav.site .logo{font-size:13px;letter-spacing:.35em}}
/* Mega-menu du bandeau (facon apple.com), construit par /assets/nav.js :
   panneau pleine largeur sous le bandeau, hauteur animee selon le contenu,
   page floutee derriere. Mobile (<=760px) : feuille plein ecran. */
nav.site{position:relative;z-index:80}
.mega{position:absolute;left:0;right:0;height:0;overflow:hidden;z-index:75;background:var(--bg);
      border-bottom:1px solid var(--line);visibility:hidden;
      transition:height .38s cubic-bezier(.4,0,.2,1),visibility 0s linear .38s}
.mega.open{visibility:visible;transition:height .38s cubic-bezier(.4,0,.2,1),visibility 0s}
.mega-in{max-width:1080px;margin:0 auto;padding:30px 24px 46px;display:grid;gap:56px;
         opacity:0;transform:translateY(-6px);transition:opacity .28s ease,transform .28s ease}
.mega-in.is-journal{grid-template-columns:210px minmax(0,1fr) 380px}
.mega-in.is-cols{grid-template-columns:minmax(0,1.25fr) minmax(0,1fr) minmax(0,1fr)}
.mega.open .mega-in{opacity:1;transform:none;transition-delay:.08s}
.mega.open .mega-in.swap-out{opacity:0;transform:none;transition:opacity .12s ease;transition-delay:0s}
.mega-label{display:block;font-size:10.5px;letter-spacing:.3em;text-transform:uppercase;color:var(--muted);margin-bottom:14px}
.mega ul,.mega ol{list-style:none}
.mega-cats a{display:flex;justify-content:space-between;align-items:baseline;gap:12px;padding:4px 0;
             font-size:17px;font-weight:300;color:var(--ink);text-decoration:none}
.mega-cats .k{font-size:10.5px;letter-spacing:.2em;color:var(--muted)}
.mega-cats li.on a,.mega-cats a:hover{color:var(--gold)}
.mega-all,.mega-more{display:inline-block;margin-top:18px;font-size:10.5px;letter-spacing:.24em;
                     text-transform:uppercase;color:var(--gold);text-decoration:none}
.mega-list li a,.mega-pop li a{display:block;padding:6px 0;font-size:13.5px;line-height:1.45;
                               color:var(--ink);text-decoration:none;opacity:.86}
.mega-list li a:hover,.mega-pop li a:hover{color:var(--gold);opacity:1}
.mega-list .soon{font-size:13.5px;color:var(--muted);padding:6px 0}
.mega-list.swap{animation:megaswap .28s ease}
@keyframes megaswap{from{opacity:0;transform:translateX(-4px)}to{opacity:1;transform:none}}
.mega-pop li a{display:grid;grid-template-columns:28px 1fr;padding:4px 0;font-size:13px}
.mega-pop .n{font-size:10.5px;letter-spacing:.15em;color:var(--gold);padding-top:2px}
.mega-shade{position:fixed;inset:0;z-index:70;background:rgba(11,10,8,.5);
            -webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px);
            opacity:0;visibility:hidden;transition:opacity .3s,visibility 0s linear .3s}
.mega-on .mega-shade{opacity:1;visibility:visible;transition:opacity .3s,visibility 0s}
.msheet{position:fixed;inset:0;z-index:90;background:var(--bg);overflow-y:auto;-webkit-overflow-scrolling:touch;
        transform:translateY(-100%);visibility:hidden;
        transition:transform .38s cubic-bezier(.4,0,.2,1),visibility 0s linear .38s}
.msheet.open{transform:none;visibility:visible;transition:transform .38s cubic-bezier(.4,0,.2,1),visibility 0s}
.msheet-on,.msheet-on body{overflow:hidden}
.msheet-top{position:sticky;top:0;display:flex;justify-content:space-between;align-items:center;
            padding:18px 24px;background:var(--bg);border-bottom:1px solid var(--line)}
.msheet-brand{font-size:12px;letter-spacing:.35em;text-transform:uppercase;font-weight:300}
.msheet-x{background:none;border:0;color:var(--ink);font-size:30px;line-height:1;cursor:pointer;padding:0 4px}
.msheet-body{padding:8px 24px 64px}
.msheet-all{display:block;padding:18px 0;font-size:11px;letter-spacing:.25em;text-transform:uppercase;
            color:var(--gold);text-decoration:none;border-bottom:1px solid var(--line)}
.msheet-label{margin:30px 0 4px}
.msheet details{border-bottom:1px solid var(--line)}
.msheet summary{list-style:none;display:flex;justify-content:space-between;align-items:baseline;
                padding:16px 0;font-size:18px;font-weight:300;cursor:pointer}
.msheet summary::-webkit-details-marker{display:none}
.msheet summary .k{font-size:11px;letter-spacing:.2em;color:var(--muted)}
.msheet details[open] summary{color:var(--gold)}
.msheet ul,.msheet ol{list-style:none;padding:0 0 14px}
.msheet li a{display:block;padding:8px 0;font-size:14.5px;line-height:1.45;color:var(--ink);text-decoration:none;opacity:.88}
.msheet li.more a{color:var(--gold);font-size:11px;letter-spacing:.22em;text-transform:uppercase}
.msheet ol{counter-reset:p}
.msheet ol li{counter-increment:p;display:grid;grid-template-columns:30px 1fr}
.msheet ol li::before{content:counter(p,decimal-leading-zero);font-size:10.5px;color:var(--gold);padding-top:11px;letter-spacing:.12em}
/* panneaux en colonnes (L'app, Science-Based, La beta) : grands liens + liens courts */
.mega-big li{margin:0 0 16px}
.mega-big a,.mega-big .txt{display:block;text-decoration:none}
.mega-big .t{display:block;font-size:19px;font-weight:300;line-height:1.3;color:var(--ink);transition:color .2s}
.mega-big .d{display:block;margin-top:4px;font-size:12.5px;line-height:1.5;color:var(--muted)}
.mega-big a:hover .t,.mega-big a.gold .t{color:var(--gold)}
.mega-small li a,.mega-small li .txt{display:block;padding:6px 0;font-size:13.5px;line-height:1.45;color:var(--ink);text-decoration:none;opacity:.86}
.mega-small li .txt{opacity:.72}
.mega-small li a:hover{color:var(--gold);opacity:1}
.mega-small li a.gold{color:var(--gold);opacity:1}
.mega-small .d{display:block;font-size:12px;color:var(--muted)}
.mega-spots{display:inline-block;margin-top:2px;padding:7px 12px;border:1px solid var(--gold);color:var(--gold);
            font-size:10.5px;letter-spacing:.2em;text-transform:uppercase}
.mega-apercu{position:fixed;left:16px;bottom:16px;z-index:95;padding:8px 12px;border:1px solid var(--gold);
             background:var(--bg);color:var(--gold);font-size:10.5px;letter-spacing:.2em;text-transform:uppercase;text-decoration:none}
@media(max-width:760px){.mega,.mega-shade{display:none}}
@media (prefers-reduced-motion:reduce){.mega,.mega-in,.msheet,.mega-shade{transition:none}.mega-list.swap{animation:none}}
.display{font-weight:200;text-transform:uppercase;letter-spacing:-.01em;line-height:1.02}
.display .gold{color:var(--gold)}
.display .dim{color:var(--muted)}
.btn{display:inline-block;border:1px solid var(--line);color:var(--ink);text-decoration:none;
     padding:17px 36px;font-size:11.5px;font-weight:400;letter-spacing:.25em;text-transform:uppercase;
     transition:border-color .25s,color .25s;background:none;cursor:pointer}
.btn:hover{border-color:var(--gold);color:var(--gold)}
.btn.gold{border-color:var(--gold);color:var(--gold)}
.btn.gold:hover{background:var(--gold);color:#1C1710}
.hr{border:0;border-top:1px solid var(--line)}
/* ARTICLE */
article header{padding:64px 0 28px}
article header .label{display:block;margin-bottom:22px}
article h1{font-size:clamp(28px,5.4vw,44px);font-weight:200;text-transform:uppercase;letter-spacing:-.01em;line-height:1.08}
article .standfirst{color:var(--muted);font-size:16px;margin-top:20px;line-height:1.7}
article h2{font-size:13px;letter-spacing:.22em;text-transform:uppercase;font-weight:500;color:var(--gold);margin:52px 0 16px;padding-top:26px;position:relative}
article h2::before{content:"";position:absolute;top:0;left:6%;right:6%;border-top:1px solid var(--line)}
article p{margin:0 0 18px;font-size:16.5px;color:var(--ink);line-height:1.8}
article ul{margin:0 0 18px 22px}
article li{margin-bottom:11px;font-size:16.5px;line-height:1.75}
article li::marker{color:var(--gold)}
article strong{font-weight:600}
article em{color:var(--gold);font-style:normal}
article h1 .w{display:inline-block;white-space:nowrap}
article h1 .ch{display:inline-block;opacity:0;transform:translateY(.05em);transition:opacity .5s ease-out,transform .5s ease-out}
article h1 .ch.in{opacity:1;transform:none}
@media (prefers-reduced-motion:reduce){article h1 .ch{opacity:1;transform:none;transition:none}}
article .hero{margin:40px 0 10px}
article .hero img{width:100%;height:auto;display:block;border:1px solid var(--line);filter:saturate(.85) brightness(.92)}
/* FAQ : questions frequentes (balisees FAQPage en JSON-LD) */
article .faq h3{font-size:16.5px;font-weight:600;color:var(--ink);margin:26px 0 8px;line-height:1.4}
article .faq p{color:var(--muted);font-size:15.5px;margin-bottom:0}
/* fin d'article : l'app comme recompense */
.reward{margin:64px 0 8px;padding:52px 0;text-align:center;position:relative}
.reward::before{content:"";position:absolute;top:0;left:6%;right:6%;border-top:1px solid var(--line)}
.reward::after{content:"";position:absolute;bottom:0;left:6%;right:6%;border-top:1px solid var(--line)}
.reward.noafter::after{content:none}
.reward .label{display:block;margin-bottom:20px}
.reward h2{font-size:clamp(20px,3.6vw,28px);font-weight:200;text-transform:uppercase;letter-spacing:0;color:var(--ink);margin:0 0 14px;line-height:1.2}
.reward p{color:var(--muted);font-size:15px;max-width:420px;margin:0 auto 28px}
/* telechargement : App Store et Google Play, inactifs tant que assets/stores.js n'a pas de lien */
.stores{display:flex;flex-wrap:wrap;justify-content:center;gap:14px;position:relative;z-index:1}
.storebtn{display:inline-flex;flex-direction:column;align-items:center;justify-content:center;min-width:260px;padding:13px 24px 14px;border:1px solid var(--line);color:var(--muted);text-decoration:none;cursor:default;transition:background .25s,color .25s,border-color .25s}
.storebtn small{font-size:10px;letter-spacing:.2em;text-transform:uppercase}
.storebtn b{margin-top:4px;font-size:14px;font-weight:400;letter-spacing:.2em;text-transform:uppercase;color:var(--ink)}
.storebtn[href]{border-color:var(--gold);color:var(--gold);cursor:pointer}
.storebtn[href] b{color:var(--gold)}
.storebtn[href]:hover{background:var(--gold);color:#1C1710}
.storebtn[href]:hover b{color:#1C1710}
/* badges officiels App Store / Google Play (artwork non modifie). Survol ou toucher : filet blanc
   colle au bord (memes coins arrondis), halo blanc, zoom 5 %. Rayons : Apple 0,17 x hauteur, Google 0,105. */
.badges{--bh:50px;display:flex;flex-wrap:wrap;justify-content:center;align-items:center;gap:14px;position:relative;z-index:1}
.badge{--r:calc(var(--bh)*.17);position:relative;display:block;line-height:0;border-radius:var(--r);text-decoration:none;-webkit-tap-highlight-color:transparent;transition:transform .3s cubic-bezier(.2,.7,.3,1)}
.badge.gp{--r:calc(var(--bh)*.105)}
.badge img{position:relative;display:block;height:var(--bh);width:auto;max-width:none}
.badge::before{content:"";position:absolute;inset:-1.5px;border-radius:calc(var(--r) + 1.5px);border:1.5px solid #fff;opacity:0;box-shadow:0 0 0 0 rgba(255,255,255,0);transition:opacity .3s ease,box-shadow .45s ease;pointer-events:none}
.badge:hover,.badge:active{transform:scale(1.05)}
.badge:hover::before,.badge:active::before{opacity:1;box-shadow:0 0 24px 3px rgba(255,255,255,.3)}
.badge:focus-visible{outline:1px solid var(--gold);outline-offset:4px}
@media(prefers-reduced-motion:reduce){.badge,.badge::before{transition:none}}
@media(max-width:560px){.badges{--bh:min(44px,calc((100vw - 60px)/6.6));gap:12px;flex-wrap:nowrap}}
.next{padding:40px 0 8px}
.next .label{display:block;margin-bottom:18px}
.next a{display:block;text-decoration:none;padding:16px 0;font-weight:300;position:relative;
        font-size:16px;text-transform:uppercase;letter-spacing:.02em;color:var(--ink)}
.next a::after{content:"";position:absolute;bottom:0;left:6%;right:6%;border-top:1px solid var(--line)}
.next a:first-of-type::before{content:"";position:absolute;top:0;left:6%;right:6%;border-top:1px solid var(--line)}
.next a:hover{color:var(--gold)}
/* INDEX ARTICLES : liste editoriale */
.pagehead{padding:72px 0 24px}
.transp{color:var(--muted);font-size:14px}
.chero{padding:96px 0 104px;max-width:760px}
.chero h1{font-size:clamp(38px,7vw,68px);margin-top:24px;text-wrap:balance}
.chero p{color:var(--muted);font-size:17px;max-width:520px;margin-top:28px}
.crow{display:flex;flex-wrap:wrap;gap:16px 24px;align-items:center;margin-top:36px}
.chint{color:var(--muted);font-size:13px}
.crule{height:1px;background:var(--line);margin:0 6%}
.csec{padding:80px 0}
.cgrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(270px,1fr));gap:44px 56px;margin-top:40px}
.cgrid div{min-width:0}
.cgrid h2{font-size:20px;font-weight:300}
.cgrid p{color:var(--muted);font-size:15px;margin-top:10px}
.cconsent{color:var(--muted);font-size:15px;margin-top:56px;padding-top:28px;border-top:1px solid var(--line);max-width:620px}
.cconsent .gold{color:var(--gold)}
.cguides{padding-bottom:24px}
.cguides h2.display{font-size:clamp(26px,4.4vw,40px);line-height:1.08;margin-top:20px;text-wrap:balance}
.clead{color:var(--muted);font-size:16px;max-width:520px;margin-top:18px}
.chips{display:flex;flex-wrap:wrap;gap:10px 26px;margin-top:30px;font-size:11px;letter-spacing:.22em;text-transform:uppercase}
.chips a{color:var(--muted);text-decoration:none}
.chips a.on{color:var(--gold)}
.cguides .journal{margin-top:36px;max-width:860px}
.pagehead h1{font-size:clamp(34px,7vw,60px)}
.pagehead p{color:var(--muted);margin-top:22px;font-size:16px;max-width:480px}
.journal{margin:92px 0 0}
/* filets a 88 % de la largeur, centres (comme le cadre Derniers repas de l'app) */
.journal a.entry{display:flex;gap:32px;align-items:center;justify-content:space-between;text-decoration:none;padding:60px 0;position:relative}
.journal a.entry::before{content:"";position:absolute;top:0;left:6%;right:6%;border-top:1px solid var(--line)}
.journal a.entry:last-child::after{content:"";position:absolute;bottom:0;left:6%;right:6%;border-top:1px solid var(--line)}
.entry .etext{flex:1;min-width:0}
.entry .ethumb{flex:0 0 210px}
.entry .ethumb img{width:100%;height:auto;aspect-ratio:1.9;object-fit:cover;display:block;border:1px solid var(--line);filter:saturate(.85) brightness(.9);transition:filter .25s}
.journal a.entry:hover .ethumb img{filter:saturate(1) brightness(1)}
@media(max-width:640px){.journal a.entry{flex-direction:column-reverse;align-items:stretch;gap:18px}.entry .ethumb{flex:none}}
.journal .label{display:block;margin-bottom:12px}
.journal h2{font-size:clamp(19px,3.4vw,25px);font-weight:250;text-transform:uppercase;letter-spacing:.01em;color:var(--ink);line-height:1.25;transition:color .2s}
.journal a.entry:hover h2{color:var(--gold)}
.journal p.desc{color:var(--muted);font-size:14.5px;margin-top:10px;max-width:540px}
footer.site{border-top:1px solid var(--line);margin-top:96px;padding:40px 0 64px;text-align:center}
footer.site .flinks{font-size:11px;letter-spacing:.22em;text-transform:uppercase}
footer.site a{color:var(--muted);text-decoration:none}
footer.site a:hover{color:var(--gold)}
.disclaimer{max-width:520px;margin:22px auto 0;color:var(--muted);font-size:12.5px;line-height:1.7}
/* JOURNAL : compteurs, themes, citation */
.stats{display:flex;gap:56px;margin:44px 0 10px}
.stats .n{font-size:clamp(30px,5vw,44px);font-weight:200;line-height:1}
.stats .l{display:block;margin-top:10px}
.themes{margin:40px 0 8px}
.themes .label{display:block;margin-bottom:16px}
.themescroll{max-height:264px;overflow-y:auto;overscroll-behavior:contain;
             scrollbar-width:thin;scrollbar-color:rgba(154,142,119,.4) transparent}
.themescroll::-webkit-scrollbar{width:4px}
.themescroll::-webkit-scrollbar-thumb{background:rgba(154,142,119,.4)}
.theme{display:flex;justify-content:space-between;align-items:center;width:100%;text-align:left;
       background:none;border:0;border-left:2px solid rgba(154,142,119,.45);color:var(--muted);
       height:52px;padding:0 18px;font-size:11.5px;letter-spacing:.25em;text-transform:uppercase;
       cursor:pointer;transition:color .2s,border-color .2s;font-family:inherit}
.theme{position:relative}
.theme+.theme::after{content:"";position:absolute;top:0;left:6%;right:6%;border-top:1px solid var(--line)}
.theme .count{font-size:13px;letter-spacing:0;font-weight:300}
.theme:hover{color:var(--ink)}
.theme.on{color:var(--ink);border-left-color:var(--gold)}
.quote{margin:54px 0 10px;text-align:left}
.quote p{font-size:clamp(17px,2.8vw,21px);font-weight:300;font-style:italic;color:var(--ink)}
.quote .label{display:block;margin-top:14px}
.entry .meta{display:block;margin-bottom:12px}
.entry .readmore{display:inline-block;margin-top:14px;font-size:10.5px;letter-spacing:.28em;text-transform:uppercase;color:var(--gold)}
.empty{border-top:1px solid var(--line);border-bottom:1px solid var(--line);padding:56px 0;text-align:center;color:var(--muted);font-size:15px}
/* METHODE (Science-Based) : pages moteurs et fiches */
.crumbs{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin-bottom:26px;font-size:10.5px;letter-spacing:.25em;text-transform:uppercase;color:var(--muted)}
.crumbs a{color:var(--muted);text-decoration:none}
.crumbs a:hover{color:var(--gold)}
.methode p a,.methode li a{color:var(--ink);text-decoration:underline;text-decoration-color:rgba(217,164,65,.55);text-underline-offset:3px}
.methode p a:hover,.methode li a:hover{color:var(--gold)}
.methode .figs{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:26px 22px;margin:34px 0 30px;padding:28px 0;position:relative}
.methode .figs::before,.methode .figs::after{content:"";position:absolute;left:6%;right:6%;border-top:1px solid var(--line)}
.methode .figs::before{top:0}
.methode .figs::after{bottom:0}
.methode .figs .v{display:block;font-size:clamp(34px,6vw,46px);font-weight:200;line-height:1;color:var(--gold);letter-spacing:-.02em}
.methode .figs .u{display:block;margin-top:10px;font-size:10.5px;letter-spacing:.22em;text-transform:uppercase;color:var(--muted);line-height:1.5}
.methode .refs ul{list-style:none;margin:0}
.methode .refs li{font-size:14px;color:var(--muted);margin-bottom:10px;line-height:1.6}
/* Signature (auteur), liens de catégorie, pages thème, À propos et mentions légales */
article .byline{margin-top:18px;font-size:13px;color:var(--muted);line-height:1.6}
article .byline a,.prose p a,.prose li a{color:var(--ink);text-decoration:underline;text-decoration-color:rgba(217,164,65,.55);text-underline-offset:3px}
article .byline a:hover,.prose p a:hover,.prose li a:hover{color:var(--gold)}
.label a{color:inherit;text-decoration:none}
article header .label a.gold{text-decoration:underline;text-decoration-color:rgba(217,164,65,.45);text-underline-offset:4px;text-decoration-thickness:1px}
.label a:hover{color:var(--gold)}
a.theme{text-decoration:none}
.pagehead .crumbs{margin-bottom:26px}
.prose h2{margin-top:44px}
.prose .updated{margin-top:44px;font-size:13px;color:var(--muted)}
/* Sources des articles + tableaux de données */
article .refs ol{margin:0 0 0 22px}
article .refs li{font-size:14px;color:var(--muted);margin-bottom:10px;line-height:1.6}
article .refs li::marker{color:var(--muted)}
article .refs a{color:var(--muted);text-decoration:underline;text-decoration-color:rgba(217,164,65,.45);text-underline-offset:3px;word-break:break-all}
article .refs a:hover{color:var(--gold)}
.tablewrap{overflow-x:auto;margin:6px 0 24px;-webkit-overflow-scrolling:touch}
article table{width:100%;border-collapse:collapse;font-size:15px;line-height:1.5}
article caption{caption-side:bottom;text-align:left;font-size:12.5px;color:var(--muted);padding-top:10px}
article th{font-size:10.5px;letter-spacing:.2em;text-transform:uppercase;font-weight:500;color:var(--gold);text-align:left;padding:10px 12px 10px 0;border-bottom:1px solid var(--line);white-space:nowrap}
article td{padding:11px 12px 11px 0;border-bottom:1px solid var(--line);vertical-align:top}
article td.n,article th.n{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
.compare .tablewrap th:first-child,.compare .tablewrap td:first-child{position:sticky;left:0;background:var(--bg);z-index:1;padding-left:2px}
@media(max-width:640px){article .grp{display:none}article.data th,article.data td{font-size:14px}article.data th{white-space:normal;letter-spacing:.12em}}/* OUTILS (calculateurs /outils/, /en/tools/) : formulaire à filets, résultat en or */
.calc{margin:36px 0 44px;padding:32px 0 34px;position:relative}
.calc::before{content:"";position:absolute;top:0;left:6%;right:6%;border-top:1px solid var(--line)}
.calc [hidden]{display:none!important}
.calc .fields{display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:24px 22px;margin:0}
.calc .fx{display:contents}
.calc label{display:flex;flex-direction:column;justify-content:flex-end;gap:8px;font-size:10.5px;letter-spacing:.2em;text-transform:uppercase;color:var(--muted);line-height:1.5}
.calc label.wide{grid-column:1/-1}
.calc label.chk{flex-direction:row;align-items:center;justify-content:flex-start;gap:12px;grid-column:1/-1;letter-spacing:.04em;text-transform:none;font-size:14.5px;color:var(--ink);cursor:pointer}
.calc input,.calc select{font:inherit;font-size:17px;font-weight:300;letter-spacing:0;text-transform:none;color:var(--ink);background:transparent;border:0;border-bottom:1px solid rgba(242,235,221,.3);border-radius:0;padding:8px 0;width:100%;min-width:0;-webkit-appearance:none;appearance:none}
.calc select{padding-right:22px;cursor:pointer;background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='10' height='6'%3E%3Cpath d='M0 0l5 6 5-6' fill='none' stroke='%23D9A441'/%3E%3C/svg%3E");background-repeat:no-repeat;background-position:right 2px center;background-size:10px 6px}
.calc option{background:#12100C;color:var(--ink)}
.calc input[type=checkbox]{width:18px;height:18px;flex:none;border:1px solid rgba(242,235,221,.45);padding:0;cursor:pointer}
.calc input[type=checkbox]:checked{background:var(--gold);border-color:var(--gold)}
.calc input:focus,.calc select:focus{outline:none;border-bottom-color:var(--gold)}
.calc input[type=checkbox]:focus-visible{outline:1px solid var(--gold);outline-offset:3px}
.calc input::placeholder{color:rgba(154,142,119,.6)}
.calc input[type=time]{color-scheme:dark}
.calc .two{display:flex;gap:14px}
.calc-out{margin-top:36px}
.calc-out .res{margin-bottom:24px}
.calc-out .big{font-size:clamp(44px,9vw,64px);font-weight:200;line-height:1;color:var(--gold);letter-spacing:-.02em}
.calc-out .bigu{display:inline-block;margin-left:12px;font-size:10.5px;letter-spacing:.22em;text-transform:uppercase;color:var(--muted)}
article .calc-out p.cap{margin:14px 0 0;color:var(--muted);font-size:14.5px;line-height:1.6}
article .calc-out p.note{font-size:14px;color:var(--muted);margin:12px 0 0;line-height:1.6}
article .calc-out p.warn{font-size:15px;color:var(--ink);border-left:1px solid var(--gold);padding-left:14px;margin:12px 0 0;line-height:1.6}
article .calc-out p.wait{font-size:14px;color:var(--muted);margin:0}
.calc-out tr.on td{color:var(--gold)}
.calc-out .tag{font-size:9.5px;letter-spacing:.2em;text-transform:uppercase;color:var(--gold);border:1px solid rgba(217,164,65,.5);padding:2px 6px;white-space:nowrap}
/* Page d'outil épurée (règle du user, 06/12) : l'outil au centre, un seul lien, le détail replié */
.tool .toolhead{margin-bottom:6px}
.tool .toolhead h1{font-size:clamp(28px,5.4vw,40px)}
.tool .toolhead .standfirst{margin-bottom:0}
.tool .calc{margin:30px 0 26px;padding:30px 0 6px}
.calc-out .rl,.lines .k,.ticks .k{font-size:10.5px;letter-spacing:.2em;text-transform:uppercase;color:var(--muted);line-height:1.5}
.calc-out .rl{display:block;margin-bottom:10px}
.calc-out .rv{display:flex;align-items:baseline;flex-wrap:wrap;gap:4px 12px}
.calc-out .bigu{margin-left:0}
.lines{margin:22px 0 4px}
.lines .ln{display:flex;justify-content:space-between;align-items:baseline;gap:18px;padding:13px 0;border-bottom:1px solid var(--line)}
.lines .ln:first-child{border-top:1px solid var(--line)}
.lines .v{font-size:17px;font-weight:300;color:var(--ink);white-space:nowrap;font-variant-numeric:tabular-nums}
.lines .ln.on .k,.lines .ln.on .v{color:var(--gold)}
.lines .lsub{font-size:13px;color:var(--muted);padding:0 0 12px;margin-top:-6px;border-bottom:1px solid var(--line)}
.lines .ln:has(+ .lsub){border-bottom:0}
.ticks{display:flex;flex-wrap:wrap;align-items:center;gap:10px 16px;margin:22px 0 4px}
.ticks .k{flex:none}
.ticks .tk{display:flex;gap:5px;flex:1;max-width:180px}
.ticks .tk i{display:block;flex:1;height:16px;border-left:1px solid rgba(242,235,221,.22)}
.ticks .tk i.on{border-left-color:var(--gold)}
.ticks .v{font-size:15px;font-weight:300;color:var(--ink);white-space:nowrap}
.tooldl{margin:30px 0 6px;font-size:16px;line-height:1.6;color:var(--muted)}
.tooldl .pitch{margin:0 0 18px;color:var(--ink)}
.tooldl .stores{justify-content:flex-start}
.getapp{margin:34px 0 30px;padding:52px 0 54px;text-align:center;position:relative}
.getapp::before,.getapp::after{content:"";position:absolute;left:6%;right:6%;border-top:1px solid var(--line)}
.getapp::before{top:0}.getapp::after{bottom:0}
.getapp .label{display:block;margin-bottom:22px}
.getapp h2{font-size:clamp(25px,5.2vw,38px);font-weight:200;text-transform:uppercase;letter-spacing:-.01em;line-height:1.08;margin:0 0 18px;color:var(--ink);text-wrap:balance}
.getapp h2 .gold{color:var(--gold)}
.getapp h2::before,.getapp h2::after{content:none}
.getapp h2{padding:0;border:0}
.getapp p{color:var(--muted);font-size:15.5px;max-width:400px;margin:0 auto 30px}
@media(max-width:560px){.getapp{padding:44px 0 46px}}
.tooldl a.dl{color:var(--gold);text-decoration:none;white-space:nowrap}
.tooldl a.dl:hover{text-decoration:underline;text-underline-offset:4px;text-decoration-thickness:1px}
.tooldl .dl.soon{color:var(--ink);white-space:normal}
.toolnote{font-size:12.5px;letter-spacing:.04em;color:var(--muted);margin:0 0 40px}
details.toolmore{border-top:1px solid var(--line);border-bottom:1px solid var(--line);margin:0 0 34px}
details.toolmore summary{cursor:pointer;list-style:none;padding:18px 0;font-size:10.5px;letter-spacing:.22em;text-transform:uppercase;color:var(--muted)}
details.toolmore summary::-webkit-details-marker{display:none}
details.toolmore summary::after{content:"+";float:right;color:var(--gold);font-size:15px;letter-spacing:0;line-height:1}
details.toolmore[open] summary::after{content:"−"}
details.toolmore summary:hover{color:var(--ink)}
details.toolmore[open]{padding-bottom:18px}
.toolothers{font-size:13.5px;line-height:2;color:var(--muted);margin:0 0 20px}
.toolothers .label{display:inline-block;margin-bottom:4px}
.methode .toolothers a,.toolothers a{color:var(--muted);text-decoration:none}
.methode .toolothers a:hover,.toolothers a:hover{color:var(--gold)}
.toolcall{margin:40px 0 8px;padding:22px 0;position:relative;display:flex;flex-wrap:wrap;align-items:baseline;gap:10px 18px}
.toolcall::before,.toolcall::after{content:"";position:absolute;left:6%;right:6%;border-top:1px solid var(--line)}
.toolcall::before{top:0}
.toolcall::after{bottom:0}
.toolcall a{color:var(--gold);text-decoration:none;font-size:17px;font-weight:300}
.toolcall a:hover{text-decoration:underline;text-underline-offset:4px;text-decoration-thickness:1px}
"""

# Visites venant d'un assistant IA (ChatGPT, Perplexity, Claude, Gemini, Copilot…) :
# événement PostHog « ai_referral » + propriété « first_ai_source » gardée sur la
# personne (attribue une inscription bêta à l'IA qui a amené le visiteur).
# Même bloc, recopié tel quel, dans index/science/beta/guide (pages écrites à la main).
AI_REFERRAL_JS = r"""  (function(){try{var r=(document.referrer||'').toLowerCase(),m=location.search.match(/[?&]utm_source=([^&#]+)/),u=m?decodeURIComponent(m[1]).toLowerCase():'',s=r+' '+u,src=/chatgpt|openai/.test(s)?'chatgpt':/perplexity/.test(s)?'perplexity':/claude\.ai|anthropic/.test(s)?'claude':/gemini\.google|bard\.google/.test(s)?'gemini':/copilot|bing\.com\/chat/.test(s)?'copilot':/chat\.mistral|mistral\.ai/.test(s)?'mistral':/you\.com/.test(s)?'you':/deepseek/.test(s)?'deepseek':/meta\.ai/.test(s)?'meta':'';if(src){if(window.posthog&&posthog.register_once)posthog.register_once({first_ai_source:src});track('ai_referral',{source:src,page:location.pathname});}}catch(e){}})();"""

POSTHOG = """<script>
  var POSTHOG_KEY="%s";
  if(POSTHOG_KEY){!function(t,e){var o,n,p,r;e.__SV||(window.posthog=e,e._i=[],e.init=function(i,s,a){function g(t,e){var o=e.split(".");2==o.length&&(t=t[o[0]],e=o[1]),t[e]=function(){t.push([e].concat(Array.prototype.slice.call(arguments,0)))}}(p=t.createElement("script")).type="text/javascript",p.async=!0,p.src=s.api_host+"/static/array.js",(r=t.getElementsByTagName("script")[0]).parentNode.insertBefore(p,r);var u=e;for(void 0!==a?u=e[a]=[]:a="posthog",u.people=u.people||[],u.toString=function(t){var e="posthog";return"posthog"!==a&&(e+="."+a),t||(e+=" (stub)"),e},u.people.toString=function(){return u.toString(1)+".people (stub)"},o="capture identify alias people.set people.set_once set_config register register_once unregister opt_out_capturing has_opted_out_capturing opt_in_capturing reset".split(" "),n=0;n<o.length;n++)g(u,o[n]);e._i.push([i,s,a])},e.__SV=1)}(document,window.posthog||[]);posthog.init(POSTHOG_KEY,{api_host:"https://eu.i.posthog.com",disable_surveys:true,persistence:"memory"});}
  function track(ev,props){if(window.posthog&&POSTHOG_KEY)posthog.capture(ev,props||{});}
%s
</script>""" % (POSTHOG_KEY, AI_REFERRAL_JS)

# Pages indexables : extraits longs et grandes images autorisés (Google, AI Overviews, Bing).
META_ROBOTS = '<meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large, max-video-preview:-1">'

# Icônes (favicon Google, onglet, écran d'accueil iOS) : dans le <head> de chaque page.
HEAD_ICONS = """<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/assets/icons/icon-192.png" type="image/png" sizes="192x192">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">"""

CSP = """<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self' 'unsafe-inline' https://eu.i.posthog.com https://eu-assets.i.posthog.com; connect-src 'self' https://eu.i.posthog.com https://eu-assets.i.posthog.com https://avbmycfngmxhkjesdiyq.supabase.co; img-src 'self' data:; style-src 'self' 'unsafe-inline'; font-src 'self'; worker-src 'self' blob:; object-src 'none'; base-uri 'self'; form-action 'self'; upgrade-insecure-requests">"""


def og_image_tags(path):
    """og:image + carte Twitter/X grand format pour une image du site (chemin absolu /…)."""
    return ('<meta property="og:image" content="%s%s">\n'
            '<meta name="twitter:card" content="summary_large_image">\n'
            '<meta name="twitter:image" content="%s%s">' % (SITE, path, SITE, path))


def ld(obj):
    import json as _json
    return '<script type="application/ld+json">%s</script>' % _json.dumps(obj, ensure_ascii=False)



def modified(a):
    """Date de dernière modification : « updated » seulement s'il est postérieur à la
    publication (un article programmé relu avant sa sortie garde sa date de sortie)."""
    u = a.get("updated")
    return u if u and u > a["date"] else a["date"]



def source_label(u):
    """Libellé court du lien d'une source : doi:…, PubMed …, ou le domaine."""
    m = re.match(r"https?://(?:dx\.)?doi\.org/(.+)", u)
    if m:
        return "doi:" + m.group(1)
    m = re.match(r"https?://pubmed\.ncbi\.nlm\.nih\.gov/(\d+)", u)
    if m:
        return "PubMed " + m.group(1)
    return re.sub(r"^https?://(www\.)?", "", u).split("/")[0]


def citation_ld(srcs):
    return [{"@type": "CreativeWork", "name": html.unescape(re.sub(r"<[^>]+>", "", s["t"])), "url": s["u"]}
            for s in (srcs or [])]

# ============================================================================
# Site bilingue (tools/i18n.py) : chemins, vues par langue, bandeau, pied de page
# ============================================================================

def U(lang, key):
    return I.UI[lang][key]


def theme_name(d, lang):
    if lang in I.INTL_LANGS:
        return COACH_TOPICS_INTL[lang].get(d, d)
    return d if lang == "fr" else (COACH_TOPICS_EN[d] if d in COACH_TOPICS_EN else I.THEMES_EN[d]["name"])


def theme_path(d, lang="fr"):
    return ("/articles/%s/" % THEMES[d]["slug"]) if lang == "fr" else ("/en/journal/%s/" % I.THEMES_EN[d]["slug"])


def en_entry(a):
    return I.EN_ARTICLES.get(a["slug"])


def intl_entry(a, lang):
    """Guide coach adapté dans une des 5 langues (tools/<langue>/coachs), ou None."""
    return I.INTL_ARTICLES.get(lang, {}).get(a["slug"]) if a and a.get("silo") == "coachs" else None


def intl_live(a, lang):
    """Publié dans cette langue : version française en ligne et date passée."""
    return (INTL_BUILT and intl_entry(a, lang) is not None and a["slug"] in LIVE_SLUGS
            and INTL_COACH_DATE[lang].get(a["slug"], "9999-12-31") <= TODAY.isoformat())


def article_path(a, lang):
    coach = a.get("silo") == "coachs"
    if lang in I.INTL_LANGS:
        e = intl_entry(a, lang)
        return ("/%s/%s/%s.html" % (lang, I.INTL_HUB[lang], e["slug"])) if e and intl_live(a, lang) else None
    if lang == "fr":
        return ("/coachs/%s.html" if coach else "/articles/%s.html") % a["slug"]
    e = en_entry(a)
    return (("/en/coaches/%s.html" if coach else "/en/journal/%s.html") % e["slug"]) if e else None


def coach_hub_path(lang):
    if lang in I.INTL_LANGS:
        return "/%s/%s/" % (lang, I.INTL_HUB[lang])
    return C.GUIDES if lang == "fr" else anglais.chemin(C.GUIDES)


def coach_live(lang):
    if lang in I.INTL_LANGS:
        return [a for a in COACHS if intl_live(a, lang)]
    return COACHS if lang == "fr" else [a for a in COACHS if en_entry(a)]


def article_alts(a):
    """{langue: chemin} des versions publiées d'un article (hreflang, sélecteur de langue)."""
    alts = {"fr": article_path(a, "fr")}
    if "en" in LANGS_BUILT():
        alts["en"] = article_path(a, "en")
    for l in I.INTL_LANGS:
        alts[l] = article_path(a, l)
    return {k: v for k, v in alts.items() if v}


def html_lang(lang):
    return I.HTML_LANG.get(lang, lang)


def methode_path(p, lang):
    if lang == "fr":
        return "/methode/%s.html" % p["slug"]
    e = I.EN_METHODE.get(p["slug"])
    return ("/en/method/%s.html" % e["slug"]) if e else None


def live_articles(lang):
    return ARTICLES if lang == "fr" else [a for a in ARTICLES if en_entry(a)]


def journal_path(lang):
    return "/articles/" if lang == "fr" else "/en/journal/"


def home_path(lang):
    return "/" if lang == "fr" else "/en/"


def localize_href(href, lang):
    """Lien interne écrit en chemin français → chemin de la langue demandée.
    Renvoie None si la cible n'existe pas (pas encore publiée ou pas traduite)."""
    if lang in I.INTL_LANGS:  # 5 langues : seuls les guides coachs y existent
        m = re.match(r"^/(?:articles|coachs)/([a-z0-9-]+)\.html(#.*)?$", href)
        if m:
            p = article_path(ARTICLE_IDX.get(m.group(1)), lang) if ARTICLE_IDX.get(m.group(1)) else None
            return (p + (m.group(2) or "")) if p else None
        if re.match(r"^/(?:articles|methode|donnees|comparatifs|outils)/", href):
            return None
        base, _, frag = href.partition("#")
        return (I.STATIC[base] + ("#" + frag if frag else "")) if base in I.STATIC else href
    m = re.match(r"^/(?:articles|coachs)/([a-z0-9-]+)\.html(#.*)?$", href)
    if m:
        a = ARTICLE_IDX.get(m.group(1))
        if not a or a["slug"] not in LIVE_SLUGS:
            return None
        p = article_path(a, lang)
        return (p + (m.group(2) or "")) if p else None
    m = re.match(r"^/methode/([a-z0-9-]+)\.html(#.*)?$", href)
    if m:
        p = METHODE_IDX.get(m.group(1))
        q = methode_path(p, lang) if p else None
        return (q + (m.group(2) or "")) if q else None
    m = re.match(r"^/articles/([a-z0-9-]+)/$", href)
    if m:
        d = THEME_BY_SLUG.get(m.group(1))
        return theme_path(d, lang) if d else None
    m = re.match(r"^/comparatifs/([a-z0-9-]+)\.html$", href)
    if m:
        c = next((c for c in COMPARE if c["slug_fr"] == m.group(1)), None)
        return compare_path(c, lang) if c else None
    m = re.match(r"^/outils/([a-z0-9-]+)\.html(#.*)?$", href)
    if m:
        t = TOOL_BY_SLUG.get(m.group(1))
        return (tool_path(t, lang) + (m.group(2) or "")) if t else None
    m = re.match(r"^/donnees/([a-z0-9-]+)\.html$", href)
    if m:
        return data_path(m.group(1)[len("aliments-riches-en-"):], lang) if m.group(1).startswith("aliments-riches-en-") else None
    base, _, frag = href.partition("#")
    if lang == "en" and base in I.STATIC:
        return I.STATIC[base] + ("#" + frag if frag else "")
    return href


def localize_links(body, lang):
    """Réécrit les liens internes du corps (chemins français) ; retire le lien et garde
    le texte quand la cible n'existe pas dans cette langue."""
    def repl(m):
        target = localize_href(m.group(1), lang)
        return '<a href="%s"%s>%s</a>' % (target, m.group(2), m.group(3)) if target else m.group(3)
    return re.sub(r'<a href="(/[^"]*)"([^>]*)>(.*?)</a>', repl, body, flags=re.S)


def article_view(a, lang):
    """Article prêt à rendre dans une langue (le slug français reste la clé des photos)."""
    if lang in I.INTL_LANGS:
        e = intl_entry(a, lang)
        v = dict(a)
        v.update({"title": e["title"], "description": e["description"], "faq": e.get("faq") or [],
                  "sources": e.get("sources") or [], "seo": e.get("seo_title") or e["title"],
                  "path": article_path(a, lang), "cat_name": theme_name(cat(a), lang), "lang": lang,
                  "body": localize_links(e["body"].strip(), lang), "updated": e.get("updated"),
                  "date": INTL_COACH_DATE[lang].get(a["slug"], a["date"])})
        return v
    if lang == "fr":
        return dict(a, path=article_path(a, "fr"), cat_name=cat(a), lang="fr",
                    seo=SEO_TITLES.get(a["slug"], a.get("seo_title") or a["title"]), body=localize_links(a["body"].strip(), "fr"))
    e = en_entry(a)
    v = dict(a)
    v.update({"title": e["title"], "description": e["description"], "faq": e.get("faq") or [],
              "sources": e.get("sources") or a.get("sources"), "seo": e.get("seo_title") or e["title"],
              "path": article_path(a, "en"), "cat_name": theme_name(cat(a), "en"), "lang": "en",
              "body": localize_links(e["body"].strip(), "en"),
              "updated": e.get("updated") or a.get("updated")})
    return v


def methode_view(p, lang):
    if lang == "fr":
        return dict(p, path=methode_path(p, "fr"), lang="fr")
    e = I.EN_METHODE[p["slug"]]
    v = dict(p)
    for k in ("title", "seo_title", "description", "lead", "body", "refs", "faq", "label", "updated"):
        if k in e:
            v[k] = e[k]
    v.update({"path": methode_path(p, "en"), "lang": "en"})
    return v


def head_i18n(fr_path, en_path):
    """hreflang + routage par pays, à placer en fin de <head>. Rien n'est annoncé
    tant que la version anglaise n'est pas générée (jamais de hreflang vers une 404)."""
    if "en" not in LANGS_BUILT():
        en_path = None
    alt = I.alt_links(fr_path, en_path, SITE)
    return (alt + "\n" + I.ROUTER_JS) if alt else I.ROUTER_JS


def head_i18n_alts(alts, auto=True):
    """Comme head_i18n, pour une page qui peut exister dans plus de deux langues : tant
    qu'aucune des 5 langues n'est publiée, la sortie est celle de head_i18n à l'octet près."""
    if not any(alts.get(l) for l in I.INTL_LANGS):
        return head_i18n(alts.get("fr"), alts.get("en"))
    router = I.ROUTER_JS_MULTI if auto else I.ROUTER_JS_MULTI_MANUAL
    return I.alt_links_multi(alts, SITE) + "\n" + router


def nav_scripts(lang="fr"):
    if lang in I.INTL_LANGS:  # pas de méga-menu : les panneaux n'existent qu'en français et en anglais
        return ""
    return """<script src="/assets/stores.js" defer></script>
<script src="/assets/%s" defer></script>
<script src="/assets/nav.js" defer></script>""" % ("nav-data.js" if lang == "fr" else "nav-data-en.js")


NAV_SCRIPTS = nav_scripts("fr")


def nav(section, lang="fr", fr_path=None, en_path=None, alts=None):
    alts = alts or {}
    multi = any(alts.get(l) for l in I.INTL_LANGS)
    if lang in I.INTL_LANGS:
        # Bandeau des 5 langues : le reste du site est en anglais, libellés dans la langue de la page.
        return """<nav class="site">
  <a class="logo" href="/en/">Ecleptic</a>
  <div class="links">
    <a href="/en/">%(l_home)s</a>
    <a href="/en/journal/">%(l_journal)s</a>
    <a href="/en/science.html">Science-Based</a>
    <a href="%(hub)s"%(on)s>%(l_coachs)s</a>
    %(switch)s
  </div>
</nav>""" % {"l_home": U(lang, "nav_home"), "l_journal": U(lang, "nav_journal"),
             "hub": coach_hub_path(lang), "on": ' class="on"' if section == "coachs" else "",
             "l_coachs": COACH_UI[lang]["nav"], "switch": I.switcher_multi(lang, alts)}
    return """<nav class="site">
  <a class="logo" href="%(home)s">Ecleptic</a>
  <div class="links">
    <a href="%(home)s" data-mega="app" %(on_home)s>%(l_home)s</a>
    <span class="navjournal">
    <a href="%(journal)s" data-mega="journal" %(on_articles)s>%(l_journal)s</a>
    </span>
    <a href="%(science)s" data-mega="science" %(on_science)s>Science-Based</a>
    %(formules)s%(coachs)s%(switch)s
  </div>
</nav>""" % {
        "home": home_path(lang), "journal": journal_path(lang),
        "science": "/science.html" if lang == "fr" else "/en/science.html",
        "on_home": 'class="on"' if section == "home" else "",
        "on_articles": 'class="on"' if section == "articles" else "",
        "on_science": 'class="on"' if section == "science" else "",
        "formules": formules_nav_link(lang, section),
        "coachs": coach_nav_link(lang, section, fr_path == ALT_LEGAL[0]),
        "l_home": U(lang, "nav_home"), "l_journal": U(lang, "nav_journal"),
        "switch": (I.switcher_multi(lang, alts) if multi else I.switcher(lang, fr_path, en_path)) if "en" in LANGS_BUILT() else "",
    }


# Le bandeau commun garde les anciennes adresses comme repli sans JS.
# nav.js les remplace par les destinations canoniques des menus générés.
COACH_REDIRECTS = {"fr": "/coachs.html", "en": "/en/coaches.html"}
COACH_HOME = {"fr": C.HOME, "en": "/en/coaches/"}


# Onglet « Formules » (11/12/2026) : entre Science-Based et Coachs, mène au hub des
# calculateurs (/outils/, /en/tools/) et ouvre un panneau qui les liste tous.
FORMULES_NAV = {"fr": "Formules", "en": "Formulas"}


def formules_nav_link(lang, section):
    if not globals().get("TOOLS") or lang not in FORMULES_NAV:
        return ""
    on = ' class="on"' if section == "tools" else ""
    return '<a href="%s" data-mega="formules"%s>%s</a>\n    ' % (tools_hub_path(lang), on, FORMULES_NAV[lang])


def formules_panel(lang):
    """Panneau du méga-menu « Formules » : les calculateurs en deux colonnes."""
    if not globals().get("TOOLS") or lang not in FORMULES_NAV:
        return {}
    en = lang == "en"
    groups = [("Nutrition", "Nutrition", ("calories", "deficit", "proteines", "eau")),
              ("Forme et sommeil", "Fitness and sleep", None)]
    by_key = {t["key"]: t for t in TOOLS}
    first = [by_key[k] for k in groups[0][2] if k in by_key]
    rest = [t for t in TOOLS if t not in first]
    def item(t):
        v = t[lang]
        return {"t": v["name"], "d": v["intro"], "u": tool_path(t, lang)}
    cols = []
    for (fr_l, en_l, _), lst in zip(groups, (first, rest)):
        if lst:
            cols.append({"label": en_l if en else fr_l, "big": False, "items": [item(t) for t in lst]})
    if cols:
        cols[0]["more"] = {"t": "All the formulas →" if en else "Toutes les formules →", "u": tools_hub_path(lang)}
    return {"formules": {"t": FORMULES_NAV[lang], "u": tools_hub_path(lang), "cols": cols}}


def coach_nav_link(lang, section, legal=False):
    on = ' class="on"' if section == "coachs" else ""
    if lang in COACH_HOME:
        links = COACH_REDIRECTS if legal else COACH_HOME
        return '<a href="%s"%s>%s</a>\n    ' % (links[lang], on, COACH_UI[lang]["nav"])
    if coach_live(lang):
        return '<a href="%s"%s>%s</a>\n    ' % (coach_hub_path(lang), on, COACH_UI[lang]["nav"])
    return ""


APP_STORE_URL = "https://apps.apple.com/app/id6791049105"
PLAY_STORE_URL = "https://play.google.com/store/apps/details?id=com.ecleptic.app"


def store_badges_html(lang, onclick=None):
    """Badges officiels App Store et Google Play (artwork non modifie : Apple interdit son logo
    seul, Google impose son badge tel quel). Francais sur les pages FR, anglais ailleurs.
    onclick(store) rend l'attribut onclick du lien (suivi), ou None."""
    fr = lang == "fr"
    items = [("ios", "ap", APP_STORE_URL, "/assets/stores/app-store-%s.svg" % ("fr" if fr else "en"),
              "Télécharger dans l'App Store" if fr else "Download on the App Store", 127 if fr else 120, 40),
             ("android", "gp", PLAY_STORE_URL, "/assets/stores/google-play-%s.png" % ("fr" if fr else "en"),
              "Disponible sur Google Play" if fr else "Get it on Google Play", 646 if fr else 564, 192 if fr else 168)]
    out = []
    for store, cls, url, src, alt, w, h in items:
        oc = (' onclick="%s"' % onclick(store)) if onclick else ""
        out.append('<a class="badge %s" data-store="%s" href="%s" rel="noopener"%s>'
                   '<img src="%s" alt="%s" width="%d" height="%d"></a>'
                   % (cls, store, url, oc, src, html.escape(alt, quote=True), w, h))
    return '<div class="badges">%s\n    %s</div>' % (out[0], out[1])


def store_buttons(lang, event, props):
    """Les deux badges de telechargement (App Store, Google Play), partout sur le site."""
    return store_badges_html(lang, lambda store: "track('%s',{%s,store:'%s'})" % (event, props, store))


def footer(lang="fr"):
    p = {"fr": ("/a-propos.html", "/mentions-legales.html", "/confidentialite.html")}.get(
        lang, ("/en/about.html", "/en/legal-notice.html", "/en/privacy.html"))
    tools = ('<a href="%s">%s</a> &nbsp;&middot;&nbsp; ' % (tools_hub_path(lang), TOOLS_HUB[lang]["label"])
             if globals().get("TOOLS") and lang in ("fr", "en") else "")
    return """<footer class="site">
  <div class="wrap">
    <p class="flinks">""" + tools + """<a href="%s">%s</a> &nbsp;&middot;&nbsp; <a href="%s">%s</a> &nbsp;&middot;&nbsp; <a href="%s">%s</a> &nbsp;&middot;&nbsp; <a href="mailto:contact@ecleptic.app">%s</a></p>
    <p class="disclaimer">%s</p>
  </div>
</footer>""" % (p[0], U(lang, "f_about"), p[1], U(lang, "f_legal"), p[2], U(lang, "f_privacy"),
                 U(lang, "f_contact"), U(lang, "disclaimer"))


FOOTER = footer("fr")


def nav_data(lang="fr"):
    """Données du méga-menu : articles publiés par thème (5 plus récents, le compteur
    garde le total), 5 plus lus, panneaux L'app / Science / Bêta. Déterministe."""
    import json as _json
    arts = live_articles(lang)
    by_cat = {d: [] for d in DOMAINS}
    for a in sorted(arts, key=lambda a: a["date"], reverse=True):
        v = article_view(a, lang)
        by_cat.setdefault(cat(a), []).append({"t": v["title"], "u": v["path"]})
    cats = [{"n": theme_name(d, lang), "u": theme_path(d, lang), "c": len(by_cat[d]), "a": by_cat[d][:5]}
            for d in DOMAINS]
    idx = {a["slug"]: a for a in arts}
    pop = [{"t": article_view(idx[s], lang)["title"], "u": article_path(idx[s], lang)} for s in POPULAR if s in idx][:5]
    data = {"journal": {"cats": cats, "popular": pop, "total": len(arts)}}
    data.update(nav_panels(idx, lang))
    data.update(formules_panel(lang))
    if lang in COACH_HOME:
        data["coachs"] = {"t": COACH_UI[lang]["nav"], "u": COACH_HOME[lang]}
    elif coach_live(lang):
        data["coachs"] = {"t": COACH_UI[lang]["nav"], "u": coach_hub_path(lang)}
    return ("/* Genere par tools/build_articles.py (nav_data) - ne pas editer a la main. */\n"
            "window.ECLEPTIC_NAV=%s;\n" % _json.dumps(data, ensure_ascii=False, separators=(",", ":")))


def nav_panels(idx, lang="fr"):
    """Panneaux du bandeau hors Journal (L'app, Science-Based, La bêta) : trois
    colonnes chacun, la première en grands liens. Pages de la méthode seulement si
    elles existent dans la langue (repli sur l'ancre de la page Science)."""
    en = lang == "en"
    science = "/en/science.html" if en else "/science.html"

    def mp(slug, anchor):
        p = METHODE_IDX.get(slug)
        q = methode_path(p, lang) if p else None
        return q or (science + "#" + anchor)
    home = home_path(lang)
    contact = {"t": "Write to us" if en else "Nous écrire", "u": "mailto:contact@ecleptic.app"}
    fiches = [{"t": methode_view(p, lang)["label"], "u": methode_path(p, lang)} for p in METHODE
              if p["kind"] == "fiche" and methode_path(p, lang)]
    T = (lambda f, e: e if en else f)
    science_cols = [
        {"label": T("La méthode, moteur par moteur", "The method, engine by engine"), "big": True,
         "more": {"t": T("Toute la méthode →", "The whole method →"), "u": science}, "items": [
            {"t": "Le Readiness Score" if not en else "The Readiness Score",
             "d": T("Quatre piliers croisés chaque matin.", "Four pillars combined every morning."), "u": mp("readiness-score", "readiness")},
            {"t": T("L'âge biologique", "Biological age"), "d": T("Ancré sur ta VO₂max et la cohorte HUNT.", "Anchored on your VO₂max and the HUNT cohort."), "u": mp("age-biologique", "age-biologique")},
            {"t": T("La nutrition", "Nutrition"), "d": T("438 000 références issues des bases officielles.", "438,000 entries from official databases."), "u": mp("nutrition", "nutrition")},
            {"t": T("Les vitaux", "Vitals"), "d": T("Ta ligne de base, pas celle d'un autre.", "Your baseline, not someone else's."), "u": mp("vitaux", "vitaux")},
            {"t": T("Les cibles", "Targets"), "d": T("Un métabolisme mesuré, pas estimé.", "A metabolism measured, not guessed."), "u": mp("cibles", "cibles")}]}]
    if fiches:
        science_cols.append({"label": T("Les mesures, expliquées", "The measures, explained"), "items": fiches})
    science_cols.append({"label": T("Nos sources", "Our sources"), "items": [
        {"t": T("ANSES · table Ciqual", "ANSES · Ciqual table"), "u": data_hub_path(lang) if DATA_PAGES else mp("nutrition", "nutrition")},
        {"t": "USDA · FoodData Central", "u": mp("nutrition", "nutrition")},
        {"t": "Open Food Facts", "u": mp("nutrition", "nutrition")},
        {"t": T("Cohorte HUNT (Norvège)", "HUNT cohort (Norway)"), "u": mp("age-biologique", "age-biologique")},
        {"t": T("Tables VDOT de Jack Daniels", "Jack Daniels' VDOT tables"), "u": mp("age-biologique", "age-biologique")},
        {"t": "National Sleep Foundation", "u": mp("besoin-de-sommeil", "readiness")}]})
    if COMPARE:
        science_cols[-1]["items"].append({"t": T("Comparatifs : Whoop, Oura, Garmin…", "Comparisons: Whoop, Oura, Garmin…"),
                                          "u": compare_hub_path(lang), "gold": True})
    return {
        "app": {"cols": [
            {"label": T("L'app en trois temps", "The app in three steps"), "big": True, "items": [
                {"t": T("Mesurer", "Measure"), "d": T("Ta nuit, tes vitaux, ta charge. Sans saisie.", "Your night, your vitals, your load. No typing."), "u": home + "#" + T("mesurer", "measure")},
                {"t": T("Comprendre", "Understand"), "d": T("Sommeil, repas et séances, enfin croisés.", "Sleep, meals and sessions, finally connected."), "u": home + "#" + T("comprendre", "understand")},
                {"t": T("Agir", "Act"), "d": T("Un chiffre, une direction, chaque matin.", "One number, one direction, every morning."), "u": home + "#" + T("agir", "act")}]},
            {"label": T("Ce qu'elle calcule pour toi", "What it works out for you"), "items": [
                {"t": T("Ton Readiness Score, chaque matin", "Your Readiness Score, every morning"), "u": mp("readiness-score", "readiness")},
                {"t": T("Ton âge biologique, dès le premier jour", "Your biological age, from day one"), "u": mp("age-biologique", "age-biologique")},
                {"t": T("Tes repas, analysés en une photo", "Your meals, analysed from one photo"), "u": mp("nutrition", "nutrition")},
                {"t": T("Tes vitaux, lus sur ta ligne de base", "Your vitals, read against your baseline"), "u": mp("vitaux", "vitaux")},
                {"t": T("Tes cibles, recalibrées en continu", "Your targets, recalibrated continuously"), "u": mp("cibles", "cibles")}]},
            {"label": T("Commencer", "Get started"), "items": [
                {"t": T("Lire le Journal", "Read the Journal"), "u": journal_path(lang)},
                {"t": T("La méthode scientifique", "The scientific method"), "u": science}]
                + ([{"t": T("Outils gratuits : calories, sommeil, VO₂max…", "Free tools: calories, sleep, VO₂max…"),
                     "u": tools_hub_path(lang), "gold": True}] if TOOLS else [])
                + [contact]}]},
        "science": {"cols": science_cols},
    }


def cat(a):
    return a.get("cat", "Journal")


MONTHS_FR = I.MONTHS["fr"]


def fr_date(iso):
    return I.date_label(iso, "fr")


def img_path(a):
    """Chemin web de l'image de l'article, ou None si elle n'existe pas.
    Convention : assets/articles/<slug>.jpg (1600x840)."""
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    rel = "assets/articles/%s.jpg" % a["slug"]
    return "/" + rel if os.path.exists(os.path.join(root, rel)) else None


def img_srcset(a):
    """srcset de la photo : variantes 640/1200 (tools/image_variants.py) si elles
    existent, puis l'original 1600. Chaîne vide si l'article n'a pas de photo."""
    img = img_path(a)
    if not img:
        return ""
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    parts = ["/assets/articles/%d/%s.jpg %dw" % (w, a["slug"], w) for w in (640, 1200)
             if os.path.exists(os.path.join(root, "assets", "articles", str(w), a["slug"] + ".jpg"))]
    return ", ".join(parts + ["%s 1600w" % img])


def thumb_img(a):
    """Vignette du Journal : 640 px par défaut (affichée en 210 px), 1200 px en
    pleine largeur sur mobile."""
    img = img_path(a)
    if not img:
        return ""
    return ('\n  <span class="ethumb"><img src="%s" srcset="%s" sizes="(max-width: 640px) calc(100vw - 48px), 210px" '
            'width="1600" height="840" alt="" loading="lazy" decoding="async"></span>'
            % (img, img_srcset(a)))


def read_min(a):
    words = len(re.sub(r"<[^>]+>", " ", a["body"]).split())
    return max(2, round(words / 220))


REVEAL_JS = """
<script>
(function(){
  var h = document.querySelector('article h1');
  if (!h) return;
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var BASE = 100, SPREAD = 1000, P = 2;
  var text = h.textContent.replace(/ ([?!:;\\u00bb])/g, '\\u00a0$1');
  var cut = text.indexOf(':') + 1;
  if (cut <= 0) return;
  var anim = Array.from(text.slice(cut));
  var denom = Math.max(1, anim.length - 1);
  h.setAttribute('aria-label', text);
  h.textContent = '';
  h.appendChild(document.createTextNode(text.slice(0, cut)));
  var spans = [], w = null, idx = 0;
  anim.forEach(function(c){
    if (c === ' '){ h.appendChild(document.createTextNode(' ')); w = null; idx++; return; }
    if (!w){ w = document.createElement('span'); w.className = 'w'; w.setAttribute('aria-hidden','true'); h.appendChild(w); }
    var s = document.createElement('span');
    s.className = 'ch';
    s.textContent = c;
    if (!reduce) s.style.transitionDelay = (BASE + SPREAD*Math.pow(idx/denom, P)).toFixed(0)+'ms';
    idx++; w.appendChild(s); spans.push(s);
  });
  if (reduce){ spans.forEach(function(s){ s.classList.add('in'); }); return; }
  requestAnimationFrame(function(){ requestAnimationFrame(function(){
    spans.forEach(function(s){ s.classList.add('in'); });
  });});
})();
</script>"""


def faq_parts(faq, lang):
    """Section FAQ visible + JSON-LD FAQPage (Google exige que le balisé soit affiché)."""
    import json as _json
    if not faq:
        return "", ""
    block = ('\n  <section class="faq">\n    <h2>%s</h2>\n' % U(lang, "faq")
             + "\n".join("    <h3>%s</h3>\n    <p>%s</p>" % (html.escape(q["q"]), html.escape(q["a"])) for q in faq)
             + "\n  </section>")
    js = '\n<script type="application/ld+json">' + _json.dumps({
        "@context": "https://schema.org", "@type": "FAQPage",
        "mainEntity": [{"@type": "Question", "name": q["q"], "acceptedAnswer": {"@type": "Answer", "text": q["a"]}}
                       for q in faq]}, ensure_ascii=False) + "</script>"
    return block, js


def author_line(lang, date_iso=None, updated_iso=None):
    upd = ""
    if updated_iso and (not date_iso or updated_iso > date_iso):
        upd = " &nbsp;&middot;&nbsp; %s %s" % (U(lang, "updated"), I.date_label(updated_iso, lang))
    about = "/a-propos.html" if lang == "fr" else "/en/about.html"  # pas d'À propos dans les 5 langues : l'anglais
    return ('<p class="byline">%s <a href="%s" rel="author">%s</a>, %s%s</p>'
            % (U(lang, "by"), about, AUTHOR["name"], U(lang, "role"), upd))


def byline(date_iso=None, updated_iso=None):
    return author_line("fr", date_iso, updated_iso)


def sources_block(srcs, lang="fr"):
    """Section « Sources » : références vérifiées (tools/check_sources.py), liens sortants."""
    if not srcs:
        return ""
    items = "\n".join('      <li>%s <a href="%s" rel="noopener" target="_blank">%s</a></li>'
                      % (s["t"], html.escape(s["u"], quote=True), html.escape(source_label(s["u"])))
                      for s in srcs)
    return '\n  <section class="refs">\n    <h2>%s</h2>\n    <ol>\n%s\n    </ol>\n  </section>' % (U(lang, "sources"), items)


def article_page(a, others, lang="fr"):
    v = article_view(a, lang)
    alts = article_alts(a)
    alt_fr, alt_en = alts.get("fr"), alts.get("en")
    url = SITE + v["path"]
    data_links = ['<a href="%s">%s</a>' % (data_path(k, lang), html.escape(DATA_TEXTES[k][lang]["title"].split(":")[0].strip()))
                  for k in DATA_PAGES if a["slug"] in DATA_TEXTES[k].get("articles", [])][:1]
    more = "\n".join(data_links + ['<a href="%s">%s</a>' % (article_path(o, lang), html.escape(article_view(o, lang)["title"]))
                                   for o in others[:3 - len(data_links)]])
    img = img_path(a)
    og_image = ("\n" + og_image_tags(img)) if img else ""
    # Photo = élément LCP sur mobile : chargée en priorité, version adaptée à l'écran.
    hero = ('\n  <figure class="hero"><img src="%s" srcset="%s" sizes="(max-width: 640px) calc(100vw - 48px), 592px" '
            'alt="%s" width="1600" height="840" fetchpriority="high" decoding="async"></figure>'
            % (img, img_srcset(a), html.escape(v["title"], quote=True))) if img else ""
    # Titres « Préfixe : suite » : la suite est animée caractère par caractère (même
    # animation que « s'aligne. » sur l'accueil) ; les titres-questions simples non.
    sep = " : " if lang == "fr" else ": "
    reveal = REVEAL_JS if sep in v["title"] else ""
    faqblock, faqjsonld = faq_parts(v.get("faq") or [], lang)
    art = {"@context": "https://schema.org", "@type": "Article", "headline": v["title"],
           "description": v["description"]}
    if img:
        art["image"] = SITE + img
    art.update({"datePublished": v["date"], "dateModified": modified(v),
                "inLanguage": html_lang(lang), "author": AUTHOR_LD, "publisher": PUBLISHER_LD,
                "mainEntityOfPage": url})
    if v.get("sources"):
        art["citation"] = citation_ld(v["sources"])
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Journal", "item": SITE + journal_path(lang)},
        {"@type": "ListItem", "position": 2, "name": v["cat_name"], "item": SITE + theme_path(cat(a), lang)},
        {"@type": "ListItem", "position": 3, "name": v["title"], "item": url}]} if cat(a) in THEMES else None
    coach = a.get("silo") == "coachs"
    if coach:
        crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": COACH_UI[lang]["nav"], "item": SITE + coach_hub_path(lang)},
            {"@type": "ListItem", "position": 2, "name": v["title"], "item": url}]}
    jsonld = __import__("json").dumps([x for x in (art, crumbs) if x], ensure_ascii=False)
    catlink = ('<a class="gold" href="%s">%s</a>' % (theme_path(cat(a), lang), html.escape(v["cat_name"]))
               if cat(a) in THEMES else '<span class="gold">%s</span>' % html.escape(v["cat_name"]))
    if coach:
        catlink = '<a class="gold" href="%s">%s</a>' % (coach_hub_path(lang), html.escape(v["cat_name"]))
    CU = COACH_UI[lang]
    heading = CU["reward_h2"] if coach else U(lang, "reward_h2")
    pitch = (CU["reward_p_live"] if coach_open(lang) else CU["reward_p_wait"]) if coach else U(lang, "reward_p")
    guide = coach and lang in ("fr", "en")
    if guide:
        task, fr, en = parcours.famille(a["slug"])
        heading = en if lang == "en" else fr
        links = [(task, "Voir le parcours", "Explore the workflow"),
                 (parcours.F + "appli/", "Partage côté élève", "Client sharing settings"),
                 (C.PRICING + "#estimation", "Estimer les frais", "Estimate fees")]
        pitch = " · ".join(f'<a class="gold" href="{anglais.chemin(url) if lang == "en" else url}">{en if lang == "en" else fr}</a>'
                           for url, fr, en in links)
    return """<!doctype html>
<html lang="%(htmllang)s">
<head>
<meta charset="utf-8">
%(csp)s
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="viewport" content="width=device-width, initial-scale=1">
%(icons)s
%(metarobots)s
<title>%(seo)s</title>
<meta name="description" content="%(desc)s">
<link rel="canonical" href="%(url)s">
<meta property="og:title" content="%(title)s">
<meta property="og:description" content="%(desc)s">
<meta property="og:type" content="article">
<meta property="og:url" content="%(url)s">%(og_image)s
<script type="application/ld+json">%(jsonld)s</script>%(faqjsonld)s
%(i18n)s
<link rel="stylesheet" href="/assets/site.css">%(bandeau)s
</head>
<body>
%(nav)s
<main class="wrap"%(contenu)s>
<article>
  <header>
    <span class="label">%(catlink)s &nbsp;&middot;&nbsp; %(date)s &nbsp;&middot;&nbsp; %(mins)s %(min)s</span>
    <h1>%(title)s</h1>
    <p class="standfirst">%(desc)s</p>
    %(byline)s
  </header>%(reveal)s%(hero)s
  %(body)s%(faqblock)s%(sources)s
  <div class="reward">
    <span class="label">%(u_rl)s</span>
    <h2>%(u_rh)s</h2>
    <p>%(u_rp)s</p>
    %(r_cta)s
  </div>
  <div class="next">
    <span class="label">%(u_next)s</span>
%(more)s
  </div>
</article>
</main>
%(footer)s
%(posthog)s
<script>track('article_view',{article:'%(slug)s',lang:'%(lang)s'});</script>
%(navscripts)s
</body>
</html>
""" % {
        "lang": lang, "htmllang": html_lang(lang), "csp": CSP, "title": html.escape(v["title"]),
        "desc": html.escape(v["description"], quote=True),
        "seo": html.escape(title_tag(v["seo"])),
        "icons": HEAD_ICONS, "metarobots": META_ROBOTS, "catlink": catlink,
        "byline": author_line(lang, v["date"], modified(v)), "sources": sources_block(v.get("sources"), lang),
        "url": url, "jsonld": jsonld, "faqjsonld": faqjsonld, "faqblock": faqblock,
        "og_image": og_image, "hero": hero, "reveal": reveal, "i18n": head_i18n_alts(alts),
        "bandeau": coach_nav_assets() if guide else "",
        "contenu": ' id="contenu"' if guide else "",
        "nav": coach_nav(C.GUIDES, lang, alts, guide=True) if guide else nav("coachs" if coach else "articles", lang, alt_fr, alt_en, alts),
        "date": I.date_label(v["date"], lang),
        "mins": read_min(v), "min": U(lang, "min"),
        "body": coach_notice(a, lang) + v["body"] + tool_callout(a["slug"], lang), "slug": a["slug"], "more": more,
        "u_rl": CU["reward_label"] if coach else U(lang, "reward_label"),
        "u_rh": heading,
        "u_rp": pitch,
        "u_cta": coach_cta_text(lang, "article") if coach else U(lang, "cta"), "u_next": U(lang, "next"),
        "r_cta": ('<a class="btn gold" href="%s" onclick="track(\'article_cta_click\',{article:\'%s\',lang:\'%s\'})">%s</a>'
                  % (coach_cta_href(lang, "article"), a["slug"], lang, coach_cta_text(lang, "article"))) if coach
                 else store_buttons(lang, "article_cta_click", "article:'%s',lang:'%s'" % (a["slug"], lang)),
        "footer": footer(lang), "posthog": coach_posthog() if guide else POSTHOG,
        "navscripts": '<script src="/assets/stores.js" defer></script>' if guide else nav_scripts(lang),
    }


def methode_page(p, lang="fr"):
    """Page de la méthode (moteur ou fiche) : même typographie que les articles, fil
    d'Ariane vers Science-Based, références, FAQ balisée, liens méthode et Journal."""
    import json as _json
    v = methode_view(p, lang)
    alt_fr, alt_en = methode_path(p, "fr"), methode_path(p, "en")
    url = SITE + v["path"]
    science = "/science.html" if lang == "fr" else "/en/science.html"
    # Un lien vers une page de la méthode inexistante casse le build (jamais de 404).
    for target in re.findall(r'href="/methode/([a-z0-9-]+)\.html"', p["body"] + p.get("lead", "")):
        if target not in METHODE_IDX:
            raise ValueError("lien méthode inconnu dans %s : %s" % (p["slug"], target))
    body = localize_links(v["body"].strip(), lang) + tool_callout(p["slug"], lang)
    lead = localize_links(v["lead"].strip(), lang)
    kicker = (U(lang, "m_kicker_engine") % p["num"]) if p["kind"] == "moteur" else U(lang, "m_kicker_fiche")
    refs = v.get("refs") or []
    refsblock = ('\n  <section class="refs">\n    <h2>%s</h2>\n    <ul>\n%s\n    </ul>\n  </section>'
                 % (U(lang, "refs"), "\n".join("      <li>%s</li>" % r for r in refs))) if refs else ""
    faqblock, faqjsonld = faq_parts(v.get("faq") or [], lang)
    links = []
    for s in p.get("related", []):
        if s in METHODE_IDX and s != p["slug"]:
            q = METHODE_IDX[s]
            path = methode_path(q, lang)
            if path:
                links.append('<a href="%s">%s</a>' % (path, html.escape(methode_view(q, lang)["label"])))
    idx = {a["slug"]: a for a in live_articles(lang)}
    for s in p.get("journal", []):
        if s in idx:
            links.append('<a href="%s">%s</a>' % (article_path(idx[s], lang), html.escape(article_view(idx[s], lang)["title"])))
    more = ('\n  <div class="next">\n    <span class="label">%s</span>\n%s\n  </div>'
            % (U(lang, "m_more"), "\n".join(links[:6]))) if links else ""
    jsonld = _json.dumps([
        {"@context": "https://schema.org", "@type": "TechArticle", "headline": v["title"],
         "description": v["description"], "datePublished": p["date"],
         "dateModified": v.get("updated", p["date"]), "inLanguage": lang,
         "image": SITE + "/assets/science/file-d-etoiles-og.jpg",
         "author": AUTHOR_LD, "publisher": PUBLISHER_LD,
         "mainEntityOfPage": url},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": U(lang, "nav_home"), "item": SITE + home_path(lang)},
            {"@type": "ListItem", "position": 2, "name": "Science-Based", "item": SITE + science},
            {"@type": "ListItem", "position": 3, "name": v["label"], "item": url}]},
    ], ensure_ascii=False)
    return """<!doctype html>
<html lang="%(lang)s">
<head>
<meta charset="utf-8">
%(csp)s
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="viewport" content="width=device-width, initial-scale=1">
%(icons)s
%(metarobots)s
<title>%(seo)s</title>
<meta name="description" content="%(desc)s">
<link rel="canonical" href="%(url)s">
<meta property="og:title" content="%(title)s">
<meta property="og:description" content="%(desc)s">
<meta property="og:type" content="article">
<meta property="og:url" content="%(url)s">
%(ogimg)s
<script type="application/ld+json">%(jsonld)s</script>%(faqjsonld)s
%(i18n)s
<link rel="stylesheet" href="/assets/site.css">
</head>
<body>
%(nav)s
<main class="wrap">
<article class="methode">
  <header>
    <nav class="crumbs" aria-label="%(crumbs_aria)s"><a href="%(science)s">Science-Based</a><span aria-hidden="true">/</span><span>%(label)s</span></nav>
    <span class="label"><span class="gold">%(kicker)s</span></span>
    <h1>%(title)s</h1>
    <p class="standfirst">%(lead)s</p>
    %(byline)s
  </header>
  %(body)s%(refsblock)s%(faqblock)s
  <div class="reward">
    <span class="label">%(u_rl)s</span>
    <h2>%(u_rh)s</h2>
    <p>%(u_rp)s</p>
    %(stores)s
  </div>%(more)s
</article>
</main>
%(footer)s
%(posthog)s
<script>track('methode_view',{page:'%(slug)s',lang:'%(lang)s'});</script>
%(navscripts)s
</body>
</html>
""" % {
        "lang": lang, "csp": CSP, "seo": html.escape(title_tag(v.get("seo_title") or v["title"])),
        "icons": HEAD_ICONS, "metarobots": META_ROBOTS, "ogimg": og_image_tags("/assets/science/file-d-etoiles-og.jpg"),
        "byline": author_line(lang, p["date"], v.get("updated")), "i18n": head_i18n(alt_fr, alt_en),
        "title": html.escape(v["title"]), "desc": html.escape(v["description"], quote=True),
        "url": url, "jsonld": jsonld, "faqjsonld": faqjsonld, "crumbs_aria": U(lang, "crumbs_aria"),
        "science": science, "nav": nav("science", lang, alt_fr, alt_en), "label": html.escape(v["label"]), "kicker": kicker,
        "lead": lead, "body": body, "refsblock": refsblock, "faqblock": faqblock,
        "u_rl": U(lang, "m_reward_label"), "u_rh": U(lang, "m_reward_h2"), "u_rp": U(lang, "reward_p"), "u_cta": U(lang, "cta"),
        "stores": store_buttons(lang, "methode_cta_click", "page:'%s',lang:'%s'" % (p["slug"], lang)),
        "slug": p["slug"], "more": more, "footer": footer(lang), "posthog": POSTHOG, "navscripts": nav_scripts(lang),
    }


def entry_card(a, lang="fr"):
    """Carte d'article du Journal (index et pages thème)."""
    v = article_view(a, lang)
    return """<a class="entry" href="%s" data-slug="%s" data-cat="%s">
  <span class="etext">
  <span class="label meta"><span class="gold">%s</span> &nbsp;&middot;&nbsp; %s &nbsp;&middot;&nbsp; %s %s</span>
  <h2>%s</h2>
  <p class="desc">%s</p>
  <span class="readmore">%s</span>
  </span>%s
</a>""" % (v["path"], a["slug"], html.escape(v["cat_name"]), html.escape(v["cat_name"]), I.date_label(v["date"], lang),
           read_min(v), U(lang, "min"), html.escape(v["title"]), html.escape(v["description"]), U(lang, "j_read"), thumb_img(a))


def index_page(lang="fr"):
    arts = live_articles(lang)
    cards = "\n".join(entry_card(a, lang) for a in sorted(arts, key=lambda x: x["date"], reverse=True))
    counts = {d: sum(1 for a in arts if cat(a) == d) for d in DOMAINS}
    # Liens réels vers les pages thème (explorables par Google) ; au clic, le
    # Journal filtre sur place (JS plus bas). data-filter = nom affiché du thème.
    themes = "\n".join(
        """<a class="theme" href="%s" data-filter="%s"><span>%s</span><span class="count">%d</span></a>"""
        % (theme_path(d, lang), html.escape(theme_name(d, lang)), html.escape(theme_name(d, lang)), counts[d])
        for d in DOMAINS
    )
    empty = "" if arts else """<div class="empty">%s</div>""" % U(lang, "j_empty")
    quote = ("""
  <div class="quote">
    <p>%s</p>
    <span class="label">%s</span>
  </div>""" % (U(lang, "j_quote"), U(lang, "j_quote_by"))) if U(lang, "j_quote") else ""
    pop = [s for s in POPULAR if s in {a["slug"] for a in arts}]
    return """<!doctype html>
<html lang="%(lang)s">
<head>
<meta charset="utf-8">
%(csp)s
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="viewport" content="width=device-width, initial-scale=1">
%(icons)s
%(metarobots)s
<title>%(j_title)s</title>
<meta name="description" content="%(j_desc)s">
<link rel="canonical" href="%(site)s%(jpath)s">
<meta property="og:title" content="%(j_title)s">
<meta property="og:description" content="%(j_ogdesc)s">
<meta property="og:type" content="website">
<meta property="og:url" content="%(site)s%(jpath)s">
%(ogimg)s
%(jsonld)s
%(i18n)s
<link rel="stylesheet" href="/assets/site.css">
</head>
<body>
%(nav)s
<main class="wrap">
  <div class="pagehead">
    <span class="label">%(j_label)s</span>
    <h1 class="display" style="margin-top:22px">%(j_h1)s</h1>
    <p>%(j_p)s</p>
    <div class="stats">
      <div><span class="n">%(narticles)d</span><span class="l label">%(j_articles)s</span></div>
      <div><span class="n">%(nthemes)d</span><span class="l label">%(j_themes)s</span></div>
    </div>
  </div>
  <div class="themes">
    <span class="label">%(j_themes_label)s</span>
    <div class="themescroll">
    <a class="theme on" href="%(jpath)s" data-filter="*"><span>%(j_all)s</span><span class="count">%(narticles)d</span></a>
%(themes)s
    </div>
  </div>%(quote)s
  <div class="journal" id="entries">
%(cards)s
  </div>
%(empty)s
  <div class="reward noafter">
    <span class="label">%(j_rl)s</span>
    <h2>%(j_rh)s</h2>
    <p>%(j_rp)s</p>
    %(stores)s
  </div>
</main>
%(footer)s
%(posthog)s
<script>
track('articles_index_view',{lang:'%(lang)s'});
(function(){
  var btns = document.querySelectorAll('.theme');
  var entries = document.querySelectorAll('#entries .entry');
  function applyFilter(f){
    btns.forEach(function(x){ x.classList.toggle('on', x.getAttribute('data-filter') === f); });
    entries.forEach(function(e){
      e.style.display = (f === '*' || e.getAttribute('data-cat') === f) ? '' : 'none';
    });
  }
  btns.forEach(function(b){
    b.addEventListener('click', function(e){
      e.preventDefault();
      applyFilter(b.getAttribute('data-filter'));
      track('journal_theme_click', {theme: b.getAttribute('data-filter')});
    });
  });
  // Parametres d'URL (menu Journal de la nav) :
  //   ?theme=Sommeil    -> filtre active
  //   ?sort=populaires  -> reordonne selon POPULAR (sinon : plus recent -> plus ancien)
  var POPULAR = %(popular)s;
  try {
    var q = new URLSearchParams(location.search);
    var theme = q.get('theme');
    if (theme) applyFilter(theme);
    if (q.get('sort') === 'populaires' || q.get('sort') === 'popular'){
      var list = document.getElementById('entries');
      Array.from(entries)
        .sort(function(a, b){
          return POPULAR.indexOf(a.getAttribute('data-slug')) - POPULAR.indexOf(b.getAttribute('data-slug'));
        })
        .forEach(function(e){ list.appendChild(e); });
      track('journal_sort_popular');
    }
  } catch(_) {}
})();
</script>
%(navscripts)s
</body>
</html>
""" % {"lang": lang, "csp": CSP, "site": SITE, "jpath": journal_path(lang), "nav": nav("articles", lang, "/articles/", "/en/journal/"),
       "cards": cards, "themes": themes, "quote": quote,
       "icons": HEAD_ICONS, "metarobots": META_ROBOTS, "ogimg": og_image_tags("/assets/og/journal.jpg"),
       "i18n": head_i18n("/articles/", "/en/journal/"),
       "jsonld": ld({"@context": "https://schema.org", "@type": "CollectionPage",
                     "name": U(lang, "j_collection"), "url": SITE + journal_path(lang), "inLanguage": lang,
                     "description": ("Sommeil, nutrition, entraînement, récupération : des articles courts, scientifiques et actionnables."
                                     if lang == "fr" else "Sleep, nutrition, training, recovery: short, science-based, actionable articles."),
                     "publisher": PUBLISHER_LD}),
       "empty": empty, "narticles": len(arts), "nthemes": len(DOMAINS),
       "popular": __import__("json").dumps(pop), "cta": U(lang, "cta"),
       "stores": store_buttons(lang, "article_cta_click", "article:'index',lang:'%s'" % lang),
       "j_title": U(lang, "j_title"), "j_desc": U(lang, "j_desc"), "j_ogdesc": U(lang, "j_ogdesc"),
       "j_label": U(lang, "j_label"), "j_h1": U(lang, "j_h1"), "j_p": U(lang, "j_p"),
       "j_articles": U(lang, "j_articles"), "j_themes": U(lang, "j_themes"), "j_themes_label": U(lang, "j_themes_label"),
       "j_all": U(lang, "j_all"), "j_rl": U(lang, "j_reward_label"), "j_rh": U(lang, "j_reward_h2"), "j_rp": U(lang, "j_reward_p"),
       "footer": footer(lang), "posthog": POSTHOG, "navscripts": nav_scripts(lang)}


def theme_articles(d, lang="fr"):
    return sorted([a for a in live_articles(lang) if cat(a) == d], key=lambda x: x["date"], reverse=True)


def theme_meta(d, lang):
    return THEMES[d] if lang == "fr" else I.THEMES_EN[d]


COACH_UI = {
    "fr": {
        "nav": "Coachs", "label": "Pour les coachs sportifs",
        "cta_article": "Commencer mon essai",
        "g_label": "Les guides", "g_h2": "Pour développer ton quotidien de coach",
        "g_p": "Statut, clients, tarifs, suivi : des réponses directes, avec leurs sources officielles.",
        "g_more": " De nouveaux guides chaque jour.", "all": "Tout",
        "seo": "Coach sportif indépendant : guides et outils",
        "desc": "Statut, clients, tarifs, suivi : des guides sourcés pour les coachs sportifs indépendants, et un espace pour suivre tes élèves entre deux séances.",
        "reward_label": "Pour les coachs", "reward_h2": "Suis tes élèves<br>entre deux séances.",
        "reward_p_live": "Programmes, nutrition, agenda, paiements. Essaie Ecleptic Coach pendant 15 jours, sans carte bancaire.",
        "notice_live": "À savoir : ce guide est publié par Ecleptic, qui propose aussi un espace pour les coachs. Il n'est pas évalué ici.",
    },
    "en": {
        "nav": "Coaches", "label": "For fitness coaches",
        "h1": "Your clients,<br><span class=\"gold\">between sessions</span>.",
        "lead": "You see them one hour a week. The rest happens without you: sleep, fatigue, the skipped session. Ecleptic's coach space gives you that view, with their consent.",
        "soon": " It opens soon.", "cta_wait": "Tell me when it opens", "cta_live": "Sign in",
        "cta_article": "Start my trial",
        "hint": "An email ready to go, you just hit send.",
        "f_label": "What you'll find",
        "features": [("Programs", "Build a session and send it as a message. Your client starts it in the app, with your sets and rest times."),
                     ("Client file", "Goals, injuries, preferences, equipment and notes in one place."),
                     ("Connected calendar", "Your Google, Apple or Outlook calendar in the console. A Google appointment can be changed without leaving Ecleptic."),
                     ("Smart calendar", "At each update, the console recognizes your clients in your calendar titles and offers to send them their session. Nothing goes out without your click."),
                     ("Messages", "Your conversations with each client in one place, without WhatsApp on the side."),
                     ("Progress", "What got done, what got skipped and what is moving, client by client."),
                     ("Health questionnaire", "Your forms, filled in and signed before the first session."),
                     ("Your week, every Monday", "Sessions planned and done, clients to follow up, check-ins received: a summary by email every Monday morning."),
                     ("Selling sessions", "Sessions, packs, subscriptions and classes paid by card, in the app or on your public page."),
                     ("Team", "For a gym or a studio: invite your coaches and assistants. Each coach keeps their clients; the team only reads those who agreed."),
                     ("API and webhooks", "Connect your space to a spreadsheet, your accounting or Zapier. No health data ever leaves."),
                     ("Web console", "Prepare your programs on a big screen and find them on your phone.")],
        "consent_b": "Your client stays in control.", "consent": "They choose what they share with you and can revoke your access at any time.",
        "api": "Connecting your own tools?", "api_link": "Read the API documentation.", "api_href": "/en/coach-api.html",
        "o_label": "Plans",
        "offers": [("Starter · €24.99", "Up to 10 clients."),
                   ("Solo · €32.99", "Up to 20 clients."),
                   ("Pro · €39.99", "Up to 40 clients."),
                   ("Studio · €44.99", "No cap on clients, within reasonable use by a single coach."),
                   ("Team · €44.99 + €14.99 per coach", "The manager's Studio, plus €14.99 for each coach covered by the team. Assistants are free, 2 per coach.")],
        "o_note": "Per month, with no extra charge per client. Prices in euros, before tax: the price that applies to you is shown before you pay. Free trial, no card needed. In France, the trial lasts 15 days. On payments you receive from your clients, a 1% service fee, on top of Stripe's fees.",
        "o_terms": "International coach terms of sale", "o_href": "/cgv-coachs-international-en.html",
        "g_label": "Guides", "g_h2": "Build your day-to-day coaching practice",
        "g_p": "Clients, pricing, follow-up: direct answers with their sources.",
        "g_more": " A new guide every few days.", "all": "All",
        "e_label": "Opening", "e_h2": "Hear about it the day it opens.",
        "e_p": "We'll write to you once, when the coach space opens.",
        "e_label_live": "Coach space", "e_h2_live": "Follow your clients between sessions.",
        "e_p_live": "Programs, client files, calendar and messages in one place.",
        "seo": "Independent fitness coach: guides and tools",
        "desc": "Clients, pricing, follow-up: sourced guides for independent fitness coaches, and a space to follow your clients between sessions.",
        "reward_label": "For coaches", "reward_h2": "Follow your clients<br>between sessions.",
        "reward_p_wait": "Programs, client files, calendar and messages in one place. Ecleptic's coach space opens soon.",
        "reward_p_live": "Programs, client files, calendar and messages in one place. Try Ecleptic Coach for free, with no card.",
        "notice_wait": "Good to know: this guide is published by Ecleptic, which is also building a space for coaches. It is not assessed here.",
        "notice_live": "Good to know: this guide is published by Ecleptic, which also offers a space for coaches. It is not assessed here.",
        "mail_s": "Coach space: tell me when it opens",
        "mail_b": "Hello,\n\nI'm a coach and I'd like to hear when the coach space opens.\n\nThanks",
    },
    # Lot L10 : mêmes textes que l'anglais, dans les 5 langues (noms de l'espace coach et de la
    # console repris des fichiers de traduction de l'app). L'objet de l'e-mail commence par la
    # langue, pour trier les demandes reçues sur contact@ecleptic.app.
    "es": {
        "nav": "Entrenadores", "label": "Para entrenadores personales",
        "h1": "Tus clientes,<br><span class=\"gold\">entre sesión y sesión</span>.",
        "lead": "Los ves una hora a la semana. El resto pasa sin ti: el sueño, el cansancio, la sesión que se salta. El espacio coach de Ecleptic te da esa visión, con su consentimiento.",
        "soon": " Abre pronto.", "cta_wait": "Avísame cuando abra", "cta_live": "Iniciar sesión",
        "cta_article": "Probar el espacio coach",
        "hint": "Un correo ya redactado: solo tienes que enviarlo.",
        "f_label": "Lo que encontrarás",
        "features": [("Programas", "Crea una sesión y envíala por mensaje. Tu cliente la inicia en la app, con tus series y tus descansos."),
                     ("Ficha de cliente", "Objetivos, lesiones, preferencias, material y notas en un solo lugar."),
                     ("Agenda conectada", "Tu agenda de Google, Apple u Outlook en la consola. Una cita de Google se modifica sin salir de Ecleptic."),
                     ("Agenda inteligente", "En cada actualización, la consola reconoce a tus clientes en los títulos de tu agenda y te propone enviarles su sesión. Nada sale sin tu clic."),
                     ("Mensajes", "Tus conversaciones con cada cliente en un solo lugar, sin WhatsApp al lado."),
                     ("Progreso", "Lo que se ha hecho, lo que se ha saltado y lo que avanza, cliente por cliente."),
                     ("Cuestionario de salud", "Tus formularios, rellenados y firmados antes de la primera sesión."),
                     ("Tu semana, cada lunes", "Sesiones previstas y hechas, clientes a los que escribir, revisiones recibidas: un resumen por correo cada lunes por la mañana."),
                     ("Venta de sesiones", "Sesiones, packs, suscripciones y clases pagadas con tarjeta, en la app o en tu página pública."),
                     ("Equipo", "Para un gimnasio o un estudio: invita a tus entrenadores y a asistentes. Cada entrenador conserva a sus clientes; el equipo solo ve a quienes lo han aceptado."),
                     ("API y webhooks", "Conecta tu espacio a una hoja de cálculo, a tu contabilidad o a Zapier. Ningún dato de salud sale."),
                     ("Consola web", "Prepara tus programas en una pantalla grande y encuéntralos en tu móvil.")],
        "consent_b": "Tu cliente tiene el control.", "consent": "Elige lo que comparte contigo y puede retirarte el acceso en cualquier momento.",
        "api": "¿Conectas tus propias herramientas?", "api_link": "Lee la documentación de la API (en inglés).", "api_href": "/en/coach-api.html",
        "o_label": "Las ofertas",
        "offers": [("Starter · 24,99 €", "Hasta 10 clientes."),
                   ("Solo · 32,99 €", "Hasta 20 clientes."),
                   ("Pro · 39,99 €", "Hasta 40 clientes."),
                   ("Studio · 44,99 €", "Clientes sin límite, con un uso razonable por un solo entrenador."),
                   ("Equipo · 44,99 € + 14,99 € por entrenador", "El Studio del responsable, más 14,99 € por cada entrenador cubierto por el equipo. Asistentes gratis, 2 por entrenador.")],
        "o_note": "Precios al mes, sin suplemento por cliente. En euros, sin impuestos: el precio que te corresponde se muestra antes de pagar. Prueba de 14 días sin tarjeta. Sobre los pagos que recibes de tus clientes, una comisión de servicio del 1 %, además de las comisiones de Stripe.",
        "o_terms": "Condiciones de venta (en francés)", "o_href": "/cgv-coachs.html",
        "g_label": "Guías", "g_h2": "Lo que un entrenador independiente<br>debe saber<span class=\"gold\">.</span>",
        "g_p": "Clientes, tarifas, seguimiento: respuestas directas, con sus fuentes.",
        "g_more": " Nuevas guías cada semana.", "all": "Todo",
        "e_label": "Apertura", "e_h2": "Entérate el día que abra.",
        "e_p": "Te escribiremos una sola vez, cuando abra el espacio coach.",
        "e_label_live": "Espacio coach", "e_h2_live": "Sigue a tus clientes entre sesión y sesión.",
        "e_p_live": "Programas, fichas de cliente, agenda y mensajes en un solo lugar.",
        "seo": "Entrenador personal autónomo: guías y herramientas",
        "desc": "Clientes, tarifas, seguimiento: guías con fuentes para entrenadores personales independientes, y un espacio para seguir a tus clientes entre sesiones.",
        "reward_label": "Para entrenadores", "reward_h2": "Sigue a tus clientes<br>entre sesión y sesión.",
        "reward_p_wait": "Programas, fichas de cliente, agenda y mensajes en un solo lugar. El espacio coach de Ecleptic abre pronto.",
        "reward_p_live": "Programas, fichas de cliente, agenda y mensajes en un solo lugar, en el espacio coach de Ecleptic.",
        "notice_wait": "Para que lo sepas: esta guía la publica Ecleptic, que también está creando un espacio para entrenadores. Ese espacio no se evalúa aquí.",
        "notice_live": "Para que lo sepas: esta guía la publica Ecleptic, que también ofrece un espacio para entrenadores. Ese espacio no se evalúa aquí.",
        "mail_s": "[ES] Espacio coach: avísame cuando abra",
        "mail_b": "Hola:\n\nMe dedico al entrenamiento personal y me gustaría saber cuándo abre el espacio coach.\n\nGracias",
    },
    "de": {
        "nav": "Coaches", "label": "Für Personal Trainer",
        "h1": "Deine Kunden,<br><span class=\"gold\">zwischen zwei Einheiten</span>.",
        "lead": "Du siehst sie eine Stunde pro Woche. Der Rest passiert ohne dich: der Schlaf, die Müdigkeit, das ausgelassene Training. Der Coach-Bereich von Ecleptic gibt dir diesen Blick, mit ihrer Zustimmung.",
        "soon": " Er öffnet bald.", "cta_wait": "Sag mir Bescheid, wenn er öffnet", "cta_live": "Anmelden",
        "cta_article": "Coach-Bereich testen",
        "hint": "Eine fertige E-Mail, du musst sie nur noch senden.",
        "f_label": "Was dich erwartet",
        "features": [("Programme", "Stell eine Einheit zusammen und schick sie als Nachricht. Dein Kunde startet sie in der App, mit deinen Sätzen und Pausen."),
                     ("Kundenakte", "Ziele, Verletzungen, Vorlieben, Ausrüstung und Notizen an einem Ort."),
                     ("Verbundener Kalender", "Dein Google-, Apple- oder Outlook-Kalender in der Konsole. Einen Google-Termin änderst du, ohne Ecleptic zu verlassen."),
                     ("Intelligenter Kalender", "Bei jeder Aktualisierung erkennt die Konsole deine Kunden in den Titeln deines Kalenders und schlägt dir vor, ihnen ihre Einheit zu schicken. Nichts geht ohne deinen Klick raus."),
                     ("Nachrichten", "Deine Gespräche mit jedem Kunden an einem Ort, ohne WhatsApp nebenher."),
                     ("Fortschritt", "Was erledigt wurde, was ausgefallen ist und was vorangeht, Kunde für Kunde."),
                     ("Gesundheitsfragebogen", "Deine Formulare, ausgefüllt und unterschrieben vor der ersten Einheit."),
                     ("Deine Woche, jeden Montag", "Geplante und erledigte Einheiten, Kunden zum Nachfassen, erhaltene Check-ins: eine Zusammenfassung per E-Mail, jeden Montagmorgen."),
                     ("Einheiten verkaufen", "Einheiten, Pakete, Abos und Kurse, per Karte bezahlt, in der App oder auf deiner öffentlichen Seite."),
                     ("Team", "Für ein Studio oder einen Gym: Lade deine Coaches und Assistenten ein. Jeder Coach behält seine Kunden; das Team liest nur die, die zugestimmt haben."),
                     ("API und Webhooks", "Verbinde deinen Bereich mit einer Tabelle, deiner Buchhaltung oder Zapier. Keine Gesundheitsdaten verlassen Ecleptic."),
                     ("Web-Konsole", "Bereite deine Programme am großen Bildschirm vor und finde sie auf deinem Handy wieder.")],
        "consent_b": "Deine Kunden behalten die Kontrolle.", "consent": "Sie entscheiden, was sie mit dir teilen, und können dir den Zugriff jederzeit entziehen.",
        "api": "Du verbindest eigene Tools?", "api_link": "Lies die API-Dokumentation (auf Englisch).", "api_href": "/en/coach-api.html",
        "o_label": "Die Angebote",
        "offers": [("Starter · 24,99 €", "Bis zu 10 Kunden."),
                   ("Solo · 32,99 €", "Bis zu 20 Kunden."),
                   ("Pro · 39,99 €", "Bis zu 40 Kunden."),
                   ("Studio · 44,99 €", "Kunden ohne Obergrenze, bei vernünftiger Nutzung durch einen einzigen Coach."),
                   ("Team · 44,99 € + 14,99 € pro Coach", "Das Studio des Leiters, plus 14,99 € für jeden Coach, den das Team abdeckt. Assistenten kostenlos, 2 pro Coach.")],
        "o_note": "Preise pro Monat, ohne Aufpreis pro Kunde. In Euro, ohne Steuern: Dein Preis wird vor der Zahlung angezeigt. 14 Tage testen, ohne Karte. Auf Zahlungen, die du von deinen Kunden erhältst, eine Servicegebühr von 1 %, zusätzlich zu den Gebühren von Stripe.",
        "o_terms": "Verkaufsbedingungen (auf Französisch)", "o_href": "/cgv-coachs.html",
        "g_label": "Leitfäden", "g_h2": "Was ein selbstständiger Coach<br>wissen muss<span class=\"gold\">.</span>",
        "g_p": "Kunden, Preise, Betreuung: direkte Antworten mit ihren Quellen.",
        "g_more": " Jede Woche neue Leitfäden.", "all": "Alle",
        "e_label": "Eröffnung", "e_h2": "Erfahre es am Tag der Eröffnung.",
        "e_p": "Wir schreiben dir ein einziges Mal, wenn der Coach-Bereich öffnet.",
        "e_label_live": "Coach-Bereich", "e_h2_live": "Begleite deine Kunden zwischen zwei Einheiten.",
        "e_p_live": "Programme, Kundenakten, Kalender und Nachrichten an einem Ort.",
        "seo": "Selbstständiger Personal Trainer: Leitfäden und Tools",
        "desc": "Kunden, Preise, Betreuung: Leitfäden mit Quellen für selbstständige Personal Trainer, und ein Bereich, um deine Kunden zwischen den Einheiten zu begleiten.",
        "reward_label": "Für Coaches", "reward_h2": "Begleite deine Kunden<br>zwischen zwei Einheiten.",
        "reward_p_wait": "Programme, Kundenakten, Kalender und Nachrichten an einem Ort. Der Coach-Bereich von Ecleptic öffnet bald.",
        "reward_p_live": "Programme, Kundenakten, Kalender und Nachrichten an einem Ort, im Coach-Bereich von Ecleptic.",
        "notice_wait": "Gut zu wissen: Dieser Leitfaden wird von Ecleptic veröffentlicht, das auch einen Bereich für Coaches entwickelt. Dieser Bereich wird hier nicht bewertet.",
        "notice_live": "Gut zu wissen: Dieser Leitfaden wird von Ecleptic veröffentlicht, das auch einen Bereich für Coaches anbietet. Dieser Bereich wird hier nicht bewertet.",
        "mail_s": "[DE] Coach-Bereich: Bitte Bescheid geben, wenn er öffnet",
        "mail_b": "Hallo,\n\nich bin Coach und möchte erfahren, wann der Coach-Bereich öffnet.\n\nDanke",
    },
    "it": {
        "nav": "Coach", "label": "Per i personal trainer",
        "h1": "I tuoi clienti,<br><span class=\"gold\">tra una seduta e l'altra</span>.",
        "lead": "Li vedi un'ora a settimana. Il resto succede senza di te: il sonno, la stanchezza, l'allenamento saltato. L'area coach di Ecleptic ti dà questa visione, con il loro consenso.",
        "soon": " Apre a breve.", "cta_wait": "Avvisami all'apertura", "cta_live": "Accedi",
        "cta_article": "Prova l'area coach",
        "hint": "Un'email già pronta: devi solo inviarla.",
        "f_label": "Cosa troverai",
        "features": [("Programmi", "Crea una seduta e inviala con un messaggio. Il tuo cliente la avvia nell'app, con le tue serie e i tuoi recuperi."),
                     ("Scheda cliente", "Obiettivi, infortuni, preferenze, attrezzatura e note in un unico posto."),
                     ("Agenda collegata", "La tua agenda Google, Apple o Outlook nella console. Un appuntamento Google si modifica senza uscire da Ecleptic."),
                     ("Agenda intelligente", "A ogni aggiornamento, la console riconosce i tuoi clienti nei titoli della tua agenda e ti propone di inviare loro la seduta. Non parte nulla senza il tuo clic."),
                     ("Messaggi", "Le tue conversazioni con ogni cliente nello stesso posto, senza WhatsApp a parte."),
                     ("Progressi", "Cosa è stato fatto, cosa è saltato e cosa avanza, cliente per cliente."),
                     ("Questionario sulla salute", "I tuoi moduli, compilati e firmati prima della prima seduta."),
                     ("La tua settimana, ogni lunedì", "Sedute previste e fatte, clienti da ricontattare, check-in ricevuti: un riepilogo via e-mail, ogni lunedì mattina."),
                     ("Vendita delle sedute", "Sedute, pacchetti, abbonamenti e corsi pagati con carta, nell'app o sulla tua pagina pubblica."),
                     ("Team", "Per una palestra o uno studio: invita i tuoi coach e degli assistenti. Ogni coach tiene i suoi clienti; il team legge solo quelli che hanno accettato."),
                     ("API e webhook", "Collega il tuo spazio a un foglio di calcolo, alla tua contabilità o a Zapier. Nessun dato sulla salute esce."),
                     ("Console web", "Prepara i tuoi programmi su grande schermo e ritrovali sul telefono.")],
        "consent_b": "Il tuo cliente ha il controllo.", "consent": "Sceglie cosa condividere con te e può revocarti l'accesso in qualsiasi momento.",
        "api": "Colleghi i tuoi strumenti?", "api_link": "Leggi la documentazione dell'API (in inglese).", "api_href": "/en/coach-api.html",
        "o_label": "Le offerte",
        "offers": [("Starter · 24,99 €", "Fino a 10 clienti."),
                   ("Solo · 32,99 €", "Fino a 20 clienti."),
                   ("Pro · 39,99 €", "Fino a 40 clienti."),
                   ("Studio · 44,99 €", "Clienti senza limite, con un uso ragionevole da parte di un solo coach."),
                   ("Team · 44,99 € + 14,99 € per coach", "Lo Studio del responsabile, più 14,99 € per ogni coach coperto dal team. Assistenti gratuiti, 2 per coach.")],
        "o_note": "Prezzi al mese, senza supplemento per cliente. In euro, tasse escluse: il prezzo che ti riguarda è mostrato prima del pagamento. Prova di 14 giorni senza carta. Sui pagamenti che ricevi dai tuoi clienti, una commissione di servizio dell'1 %, oltre alle commissioni di Stripe.",
        "o_terms": "Condizioni di vendita (in francese)", "o_href": "/cgv-coachs.html",
        "g_label": "Le guide", "g_h2": "Cosa deve sapere<br>un coach indipendente<span class=\"gold\">.</span>",
        "g_p": "Clienti, tariffe, monitoraggio: risposte dirette, con le loro fonti.",
        "g_more": " Nuove guide ogni settimana.", "all": "Tutte",
        "e_label": "Apertura", "e_h2": "Sappilo il giorno in cui apre.",
        "e_p": "Ti scriviamo una sola volta, all'apertura dell'area coach.",
        "e_label_live": "Area coach", "e_h2_live": "Segui i tuoi clienti tra una seduta e l'altra.",
        "e_p_live": "Programmi, schede cliente, agenda e messaggi in un unico posto.",
        "seo": "Personal trainer indipendente: guide e strumenti",
        "desc": "Clienti, tariffe, monitoraggio: guide con fonti per personal trainer indipendenti, e uno spazio per seguire i tuoi clienti tra una seduta e l'altra.",
        "reward_label": "Per i coach", "reward_h2": "Segui i tuoi clienti<br>tra una seduta e l'altra.",
        "reward_p_wait": "Programmi, schede cliente, agenda e messaggi in un unico posto. L'area coach di Ecleptic apre a breve.",
        "reward_p_live": "Programmi, schede cliente, agenda e messaggi in un unico posto, nell'area coach di Ecleptic.",
        "notice_wait": "Da sapere: questa guida è pubblicata da Ecleptic, che sta sviluppando anche un'area per i coach. Quell'area non è valutata qui.",
        "notice_live": "Da sapere: questa guida è pubblicata da Ecleptic, che offre anche un'area per i coach. Quell'area non è valutata qui.",
        "mail_s": "[IT] Area coach: avvisami all'apertura",
        "mail_b": "Buongiorno,\n\nlavoro come coach e vorrei sapere quando apre l'area coach.\n\nGrazie",
    },
    "nl": {
        "nav": "Coaches", "label": "Voor personal trainers",
        "h1": "Je klanten,<br><span class=\"gold\">tussen twee sessies</span>.",
        "lead": "Je ziet ze een uur per week. De rest gebeurt zonder jou: de slaap, de vermoeidheid, de overgeslagen training. De coachruimte van Ecleptic geeft je dat zicht, met hun toestemming.",
        "soon": " De opening volgt binnenkort.", "cta_wait": "Laat het me weten bij de opening", "cta_live": "Inloggen",
        "cta_article": "Probeer de coachruimte",
        "hint": "Een e-mail die al klaarstaat: je hoeft hem alleen te versturen.",
        "f_label": "Wat je er vindt",
        "features": [("Programma's", "Stel een sessie samen en stuur die als bericht. Je klant start hem in de app, met jouw sets en rusttijden."),
                     ("Klantdossier", "Doelen, blessures, voorkeuren, materiaal en notities op één plek."),
                     ("Gekoppelde agenda", "Je Google-, Apple- of Outlook-agenda in de console. Een Google-afspraak pas je aan zonder Ecleptic te verlaten."),
                     ("Slimme agenda", "Bij elke update herkent de console je klanten in de titels van je agenda en stelt voor om hun sessie te sturen. Er gaat niets weg zonder jouw klik."),
                     ("Berichten", "Je gesprekken met elke klant op één plek, zonder WhatsApp ernaast."),
                     ("Voortgang", "Wat gedaan is, wat is overgeslagen en wat vooruitgaat, klant per klant."),
                     ("Gezondheidsvragenlijst", "Je formulieren, ingevuld en ondertekend vóór de eerste sessie."),
                     ("Je week, elke maandag", "Geplande en gedane sessies, klanten om op te volgen, ontvangen check-ins: een overzicht per e-mail, elke maandagochtend."),
                     ("Sessies verkopen", "Sessies, pakketten, abonnementen en lessen, met de kaart betaald, in de app of op je openbare pagina."),
                     ("Team", "Voor een sportschool of studio: nodig je coaches en assistenten uit. Elke coach houdt zijn klanten; het team leest alleen wie heeft ingestemd."),
                     ("API en webhooks", "Koppel je ruimte aan een spreadsheet, je boekhouding of Zapier. Er gaan geen gezondheidsgegevens naar buiten."),
                     ("Webconsole", "Bereid je programma's voor op een groot scherm en vind ze terug op je telefoon.")],
        "consent_b": "Je klant houdt de regie.", "consent": "Je klant kiest wat er met jou gedeeld wordt en kan je toegang op elk moment intrekken.",
        "api": "Koppel je je eigen tools?", "api_link": "Lees de API-documentatie (in het Engels).", "api_href": "/en/coach-api.html",
        "o_label": "Het aanbod",
        "offers": [("Starter · € 24,99", "Tot 10 klanten."),
                   ("Solo · € 32,99", "Tot 20 klanten."),
                   ("Pro · € 39,99", "Tot 40 klanten."),
                   ("Studio · € 44,99", "Klanten zonder limiet, bij redelijk gebruik door één coach."),
                   ("Team · € 44,99 + € 14,99 per coach", "De Studio van de beheerder, plus € 14,99 voor elke coach die het team dekt. Assistenten gratis, 2 per coach.")],
        "o_note": "Prijzen per maand, zonder toeslag per klant. In euro, zonder belasting: jouw prijs zie je vóór de betaling. 14 dagen proberen, zonder kaart. Op betalingen die je van je klanten ontvangt, servicekosten van 1 %, bovenop de kosten van Stripe.",
        "o_terms": "Verkoopvoorwaarden (in het Frans)", "o_href": "/cgv-coachs.html",
        "g_label": "Gidsen", "g_h2": "Wat een zelfstandige coach<br>moet weten<span class=\"gold\">.</span>",
        "g_p": "Klanten, tarieven, begeleiding: directe antwoorden, met hun bronnen.",
        "g_more": " Elke week nieuwe gidsen.", "all": "Alles",
        "e_label": "Opening", "e_h2": "Hoor het op de dag van de opening.",
        "e_p": "We schrijven je één keer, bij de opening van de coachruimte.",
        "e_label_live": "Coachruimte", "e_h2_live": "Begeleid je klanten tussen twee sessies.",
        "e_p_live": "Programma's, klantdossiers, agenda en berichten op één plek.",
        "seo": "Zelfstandig personal trainer: gidsen en tools",
        "desc": "Klanten, tarieven, begeleiding: gidsen met bronnen voor zelfstandige personal trainers, en een ruimte om je klanten tussen twee sessies te begeleiden.",
        "reward_label": "Voor coaches", "reward_h2": "Begeleid je klanten<br>tussen twee sessies.",
        "reward_p_wait": "Programma's, klantdossiers, agenda en berichten op één plek. De coachruimte van Ecleptic opent binnenkort.",
        "reward_p_live": "Programma's, klantdossiers, agenda en berichten op één plek, in de coachruimte van Ecleptic.",
        "notice_wait": "Goed om te weten: deze gids wordt gepubliceerd door Ecleptic, dat ook een ruimte voor coaches ontwikkelt. Die ruimte wordt hier niet beoordeeld.",
        "notice_live": "Goed om te weten: deze gids wordt gepubliceerd door Ecleptic, dat ook een ruimte voor coaches aanbiedt. Die ruimte wordt hier niet beoordeeld.",
        "mail_s": "[NL] Coachruimte: laat het me weten bij de opening",
        "mail_b": "Hallo,\n\nIk ben coach en wil graag weten wanneer de coachruimte opent.\n\nBedankt",
    },
    "pt": {
        "nav": "Coaches", "label": "Para personal trainers",
        "h1": "Seus alunos,<br><span class=\"gold\">entre um treino e outro</span>.",
        "lead": "Você os vê uma hora por semana. O resto acontece sem você: o sono, o cansaço, o treino que ficou para trás. O espaço coach do Ecleptic dá a você essa visão, com o consentimento deles.",
        "soon": " Abre em breve.", "cta_wait": "Me avise na abertura", "cta_live": "Entrar",
        "cta_article": "Experimente o espaço coach",
        "hint": "Um e-mail pronto: é só enviar.",
        "f_label": "O que você vai encontrar",
        "features": [("Programas", "Monte um treino e envie por mensagem. Seu aluno inicia no app, com suas séries e seus descansos."),
                     ("Ficha do aluno", "Objetivos, lesões, preferências, equipamentos e anotações em um só lugar."),
                     ("Agenda conectada", "Sua agenda do Google, da Apple ou do Outlook no console. Um compromisso do Google se edita sem sair do Ecleptic."),
                     ("Agenda inteligente", "A cada atualização, o console reconhece seus alunos nos títulos da sua agenda e propõe enviar o treino deles. Nada sai sem o seu clique."),
                     ("Mensagens", "Suas conversas com cada aluno em um só lugar, sem WhatsApp ao lado."),
                     ("Progresso", "O que foi feito, o que ficou para trás e o que está avançando, aluno por aluno."),
                     ("Questionário de saúde", "Seus formulários, preenchidos e assinados antes do primeiro treino."),
                     ("Sua semana, toda segunda", "Treinos previstos e feitos, alunos para retomar contato, check-ins recebidos: um resumo por e-mail toda segunda de manhã."),
                     ("Venda de treinos", "Treinos, pacotes, assinaturas e aulas pagos com cartão, no app ou na sua página pública."),
                     ("Equipe", "Para uma academia ou um estúdio: convide seus coaches e assistentes. Cada coach fica com seus alunos; a equipe só vê quem aceitou."),
                     ("API e webhooks", "Conecte seu espaço a uma planilha, à sua contabilidade ou ao Zapier. Nenhum dado de saúde sai."),
                     ("Console web", "Prepare seus programas na tela grande e encontre tudo no celular.")],
        "consent_b": "Seu aluno continua no controle.", "consent": "Ele escolhe o que compartilha com você e pode retirar seu acesso a qualquer momento.",
        "api": "Você conecta suas próprias ferramentas?", "api_link": "Leia a documentação da API (em inglês).", "api_href": "/en/coach-api.html",
        "o_label": "As ofertas",
        "offers": [("Starter · 24,99 €", "Até 10 alunos."),
                   ("Solo · 32,99 €", "Até 20 alunos."),
                   ("Pro · 39,99 €", "Até 40 alunos."),
                   ("Studio · 44,99 €", "Alunos sem limite, com uso razoável por um único coach."),
                   ("Equipe · 44,99 € + 14,99 € por coach", "O Studio do gestor, mais 14,99 € por cada coach coberto pela equipe. Assistentes grátis, 2 por coach.")],
        "o_note": "Preços por mês, sem adicional por aluno. Em euros, sem impostos: o preço que vale para você aparece antes do pagamento. Teste de 14 dias sem cartão. Sobre os pagamentos que você recebe dos seus alunos, uma taxa de serviço de 1 %, além das taxas da Stripe.",
        "o_terms": "Condições de venda (em francês)", "o_href": "/cgv-coachs.html",
        "g_label": "Guias", "g_h2": "O que um coach independente<br>precisa saber<span class=\"gold\">.</span>",
        "g_p": "Alunos, preços, acompanhamento: respostas diretas, com suas fontes.",
        "g_more": " Novos guias toda semana.", "all": "Todos",
        "e_label": "Abertura", "e_h2": "Saiba no dia em que abrir.",
        "e_p": "Vamos escrever para você uma única vez, na abertura do espaço coach.",
        "e_label_live": "Espaço coach", "e_h2_live": "Acompanhe seus alunos entre um treino e outro.",
        "e_p_live": "Programas, fichas de alunos, agenda e mensagens em um só lugar.",
        "seo": "Personal trainer autônomo: guias e ferramentas",
        "desc": "Alunos, preços, acompanhamento: guias com fontes para personal trainers autônomos, e um espaço para acompanhar seus alunos entre um treino e outro.",
        "reward_label": "Para coaches", "reward_h2": "Acompanhe seus alunos<br>entre um treino e outro.",
        "reward_p_wait": "Programas, fichas de alunos, agenda e mensagens em um só lugar. O espaço coach do Ecleptic abre em breve.",
        "reward_p_live": "Programas, fichas de alunos, agenda e mensagens em um só lugar, no espaço coach do Ecleptic.",
        "notice_wait": "Bom saber: este guia é publicado pelo Ecleptic, que também está criando um espaço para coaches. Esse espaço não é avaliado aqui.",
        "notice_live": "Bom saber: este guia é publicado pelo Ecleptic, que também oferece um espaço para coaches. Esse espaço não é avaliado aqui.",
        "mail_s": "[PT] Espaço coach: me avise na abertura",
        "mail_b": "Olá,\n\nSou coach e quero saber quando o espaço coach abrir.\n\nAgradeço",
    },
}


def coach_notice(a, lang):
    """Guides sur les logiciels : le lecteur doit savoir que l'éditeur du site a son propre outil."""
    if a.get("silo") != "coachs" or cat(a) != "Logiciels":
        return ""
    return '<p class="transp">%s</p>\n' % COACH_UI[lang]["notice_live" if coach_open(lang) else "notice_wait"]


def coach_cta_text(lang, place="hub"):
    """Inscription depuis un guide, connexion depuis un index international ouvert."""
    if not coach_open(lang):
        return COACH_UI[lang]["cta_wait"]
    return COACH_UI[lang]["cta_article" if place == "article" else "cta_live"]


def coach_cta_href(lang, place="hub"):
    if coach_open(lang):
        return C.TRIAL if place == "article" else C.LOGIN
    from urllib.parse import quote
    u = COACH_UI[lang]
    return "mailto:contact@ecleptic.app?subject=%s&amp;body=%s" % (quote(u["mail_s"]), quote(u["mail_b"]))


def coach_posthog():
    # L'aperçu du site ne doit envoyer aucun événement de visite.
    return POSTHOG.replace("<script>", """<script>
if (location.hostname === "127.0.0.1" || location.hostname === "localhost") {
  window.track = function () {};
} else {""", 1).replace("</script>", "}\n</script>")


def coach_nav_assets():
    return f"""
<link rel="stylesheet" href="{C.asset(C.HOME, "bandeau.css")}">
<script src="{C.asset(C.HOME, "bandeau.js")}" defer></script>"""


def coach_nav(path, lang, alts=None, guide=False):
    header = C.nav(path)
    if lang == "en":
        header = anglais.traduire(header)
    chemins = {"fr": path, "en": anglais.chemin(path)}
    if guide:
        # Conserver les destinations du Journal quand un guide n'a pas encore de traduction.
        chemins = {"fr": "/", "en": "/en/"}
    chemins.update(alts or {})
    return header.replace("<!--langues-->", C.langues(lang, chemins, guide))


def coach_page(path, title, description, body, faq=(), extra=(), alts=None, lang="fr"):
    en = lang == "en"
    url = SITE + (anglais.chemin(path) if en else path)
    header = coach_nav(path, lang, alts)
    footer = C.footer()
    demo_css = f'<link rel="stylesheet" href="{C.asset(path, "demo.css")}">' if path == C.HOME else ""
    demo_js = f'<script src="{C.asset(path, "demo.js")}" defer></script>' if path == C.HOME else ""
    fonctions_assets = ""
    comparatif_css = comparatif_js = ""
    if path.startswith(C.COMPARATIF):
        comparatif_css = f'<link rel="stylesheet" href="{C.asset(path, "comparatif.css")}">'
        comparatif_js = f'<script src="{C.asset(path, "comparatif.js")}" defer></script>'
    if en:
        footer = anglais.traduire(footer).replace('/en/coaches/?lang=en" lang="en"', path + '?lang=fr" lang="fr"')
        if path != C.GUIDES:
            body = anglais.traduire(body)
            title, description = anglais.meta(path, title, description, body)
            faq = [(anglais.texte(q), anglais.texte(a)) for q, a in faq]
        if path == C.COMPARATIF:
            extra = (comparateur.collection(SITE, title, description, PUBLISHER_LD),)
    else:
        footer = footer.replace('/en/coaches/?lang=en', anglais.chemin(path) + '?lang=en')
    if path == C.HOME:
        body += C.whatsapp(lang)
    if path == parcours.F:
        body = fonctions_coachs.index(lang)
        fonctions_assets = f"""
<link rel="stylesheet" href="{C.asset(C.HOME, 'fonctions.css')}">
<script src="{C.asset(C.HOME, 'fonctions.js')}" defer></script>"""
    seo = html.escape(title if path.startswith(C.COMPARATIF) else title + " — Ecleptic Coach")
    graph = C.schema(SITE, path, title, faq, TODAY <= C.END) + list(extra)
    if en:
        anglais.structure(graph, SITE)
    if path != C.GUIDES:
        related = [a for a in coach_live(lang) if parcours.famille(a["slug"])[0] == path]
        if related:
            heading = "Related guides" if en else "Guides associés"
            items = "".join(f'<li><a href="{article_path(a, lang)}">{html.escape(article_view(a, lang)["title"])} →</a></li>' for a in related)
            body += f'<section class="wrap section"><h2 class="label">{heading}</h2><ul class="lines">{items}</ul></section>'
    languages = head_i18n_alts(alts, auto=False) if alts else I.alt_links_multi(
        {"fr": path, "en": anglais.chemin(path)} if "en" in LANGS_BUILT() else {"fr": path}, SITE)
    return f"""<!doctype html>
<html lang="{lang}"><head>
<meta charset="utf-8">
{CSP}
<meta name="referrer" content="{'no-referrer' if path == C.CHANGER else 'strict-origin-when-cross-origin'}">
<meta name="viewport" content="width=device-width, initial-scale=1">
{HEAD_ICONS}
{META_ROBOTS}
<title>{seo}</title>
<meta name="description" content="{html.escape(description)}">
<link rel="canonical" href="{url}">
<meta property="og:title" content="{seo}">
<meta property="og:description" content="{html.escape(description)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{url}">
{og_image_tags("/assets/coachs/console-accueil-1812.webp")}
{ld(graph)}
{languages}
<link rel="stylesheet" href="{C.asset(path, 'site.css')}">{demo_css}{coach_nav_assets()}{fonctions_assets}
{'<link rel="stylesheet" href="/assets/coachs/import.css"><script defer src="/assets/coachs/import.js"></script>' if path == C.CHANGER else ''}
{comparatif_css}
<script src="{C.asset(path, 'site.js')}" defer></script>{demo_js}
{comparatif_js}
</head>
<body class="{'home' if path == C.HOME else 'interior'}">
{header}
<main id="contenu">{body}</main>
{footer}
{'' if path == C.CHANGER else coach_posthog()}
</body></html>
"""


def coach_hub(lang="fr"):
    """Page d'accueil de la rubrique coachs : présentation de l'espace coach, puis guides
    publiés, du plus récent au plus ancien, filtrables par sujet."""
    u = COACH_UI[lang]
    path = coach_hub_path(lang)
    url = SITE + path
    arts = coach_live(lang)
    alts = {"fr": coach_hub_path("fr")}
    if "en" in LANGS_BUILT() and coach_live("en"):
        alts["en"] = coach_hub_path("en")
    for l in I.INTL_LANGS:
        if coach_live(l):
            alts[l] = coach_hub_path(l)
    alt_fr, alt_en = alts.get("fr"), alts.get("en")
    open_ = coach_open(lang)
    more_soon = (COACH_MORE_SOON if lang in ("fr", "en")
                 else any(s not in {a["slug"] for a in arts} for s in INTL_COACH_DATE[lang]))
    topics = [d for d in COACH_TOPICS if any(cat(a) == d for a in arts)]
    cards = "\n".join(entry_card(a, lang).replace('data-cat="%s"' % html.escape(article_view(a, lang)["cat_name"]),
                                                  'data-cat="%s"' % html.escape(cat(a), quote=True)) for a in arts)
    jsonld = [
        {"@context": "https://schema.org", "@type": "CollectionPage", "name": u["seo"], "description": u["desc"],
         "url": url, "inLanguage": html_lang(lang), "publisher": PUBLISHER_LD,
         "mainEntity": {"@type": "ItemList", "itemListElement": [
             {"@type": "ListItem", "position": i + 1, "url": SITE + article_path(a, lang)} for i, a in enumerate(arts)]}},
    ]
    if lang in ("fr", "en"):
        intro = u["g_p"] + (u["g_more"] if more_soon else "")
        filters = [("", u["all"])] + [(d, theme_name(d, lang)) for d in topics]
        buttons = "\n".join(
            f'<button type="button" data-topic="{html.escape(topic)}" aria-pressed="{str(not topic).lower()}">{html.escape(label)}</button>'
            for topic, label in filters)
        filter_label = "Filtrer par sujet" if lang == "fr" else "Filter by topic"
        closing = "Suis tes élèves entre deux séances." if lang == "fr" else "Follow clients between sessions."
        cta = C.cta("bas") if lang == "fr" else anglais.traduire(C.cta("bas"))
        body = f"""<section class="wrap intro">
<p class="label">{u['g_label']}</p><h1>{u['g_h2']}</h1>
<p class="lead">{intro}</p>{I.switcher_multi(lang, alts)}
<div class="chips" role="group" aria-label="{filter_label}">{buttons}</div>
<div class="journal">{cards}</div></section>
<section class="wrap section center"><h2>{closing}</h2>{cta}</section>"""
        return coach_page(C.GUIDES, u["seo"], u["desc"], body, extra=jsonld, alts=alts, lang=lang)
    chips = "\n".join(['<a class="on" href="#" data-topic="">%s</a>' % u["all"]] +
                      ['<a href="#" data-topic="%s">%s</a>' % (html.escape(d, quote=True), html.escape(theme_name(d, lang)))
                       for d in topics])
    trial = f'<a class="btn" data-essai="haut" href="{C.TRIAL}">Start my trial</a>' if lang == "en" else ""
    scripts = '<script src="/assets/coachs/site.js" defer></script>' if lang == "en" else ""
    # Les invitations anglaises doivent rester sur la page qui propose l'inscription.
    languages = head_i18n_alts(alts, auto=lang != "en")
    features = "\n".join('    <div><h2>%s</h2><p>%s</p></div>' % (html.escape(t), html.escape(d)) for t, d in u["features"])
    offers = "\n".join('    <div><h2>%s</h2><p>%s</p></div>' % (html.escape(t), html.escape(d)) for t, d in u["offers"])
    return """<!doctype html>
<html lang="%(htmllang)s">
<head>
<meta charset="utf-8">
%(csp)s
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="viewport" content="width=device-width, initial-scale=1">
%(icons)s
%(metarobots)s
<title>%(seo)s</title>
<meta name="description" content="%(desc)s">
<link rel="canonical" href="%(url)s">
<meta property="og:title" content="%(seo)s">
<meta property="og:description" content="%(desc)s">
<meta property="og:type" content="website">
<meta property="og:url" content="%(url)s">
%(ogimg)s
%(jsonld)s
%(i18n)s
<link rel="stylesheet" href="/assets/site.css">
</head>
<body>
%(nav)s
<main class="wrap-wide">
  <section class="chero">
    <span class="label">%(label)s</span>
    <h1 class="display">%(h1)s</h1>
    <p>%(lead)s</p>
    <div class="crow">
      <a class="btn gold" href="%(href)s" onclick="track('coach_cta_click',{place:'hero',lang:'%(lang)s'})">%(cta)s</a>%(trial)s%(hint)s
    </div>
  </section>
  <div class="crule"></div>
  <section class="csec">
    <span class="label">%(f_label)s</span>
    <div class="cgrid">
%(features)s
    </div>
    <p class="clead">%(api)s <a href="%(api_href)s">%(api_link)s</a></p>
    <p class="cconsent"><span class="gold">%(consent_b)s</span> %(consent)s</p>
  </section>
  <div class="crule"></div>
  <section class="csec">
    <span class="label">%(o_label)s</span>
    <div class="cgrid">
%(offers)s
    </div>
    <p class="cconsent">%(o_note)s <a href="%(o_href)s">%(o_terms)s</a></p>
  </section>
  <div class="crule"></div>
  <section class="csec cguides">
    <span class="label">%(g_label)s</span>
    <h2 class="display">%(g_h2)s</h2>
    <p class="clead">%(g_p)s</p>
    <div class="chips">
%(chips)s
    </div>
    <div class="journal">
%(cards)s
    </div>
  </section>
  <div class="reward noafter">
    <span class="label">%(e_label)s</span>
    <h2>%(e_h2)s</h2>
    <p>%(e_p)s</p>
    <a class="btn gold" href="%(href)s" onclick="track('coach_cta_click',{place:'end',lang:'%(lang)s'})">%(cta)s</a>
  </div>
</main>
%(footer)s
%(posthog)s
<script>track('coach_hub_view',{lang:'%(lang)s'});
document.querySelectorAll('.chips a').forEach(function(c){c.addEventListener('click',function(e){
  e.preventDefault();var t=c.getAttribute('data-topic');
  document.querySelectorAll('.chips a').forEach(function(x){x.classList.toggle('on',x===c)});
  document.querySelectorAll('.cguides .entry').forEach(function(x){x.hidden=!!t&&x.getAttribute('data-cat')!==t});
})});</script>
%(navscripts)s
</body>
</html>
""" % {"lang": lang, "htmllang": html_lang(lang), "csp": CSP, "metarobots": META_ROBOTS, "icons": HEAD_ICONS,
       "seo": html.escape(title_tag(u["seo"])),
       "desc": html.escape(u["desc"], quote=True), "url": url, "ogimg": og_image_tags("/assets/og/journal.jpg"),
       "jsonld": ld(jsonld), "i18n": languages, "nav": nav("coachs", lang, alt_fr, alt_en, alts),
       "label": u["label"], "h1": u["h1"], "lead": html.escape(u["lead"] + ("" if open_ else u["soon"])),
       "href": coach_cta_href(lang), "cta": coach_cta_text(lang),
       "hint": "" if open_ else '\n      <span class="chint">%s</span>' % html.escape(u["hint"]),
       "f_label": u["f_label"], "features": features, "consent_b": html.escape(u["consent_b"]), "consent": html.escape(u["consent"]),
       "api": html.escape(u["api"]), "api_link": html.escape(u["api_link"]), "api_href": u["api_href"],
       "o_label": u["o_label"], "offers": offers, "o_note": html.escape(u["o_note"]),
       "o_terms": html.escape(u["o_terms"]), "o_href": u["o_href"],
       "g_label": u["g_label"], "g_h2": u["g_h2"], "g_p": html.escape(u["g_p"] + (u["g_more"] if more_soon else "")),
       "chips": chips, "cards": cards,
       "e_label": u["e_label_live" if open_ else "e_label"], "e_h2": html.escape(u["e_h2_live" if open_ else "e_h2"]),
       "e_p": html.escape(u["e_p_live" if open_ else "e_p"]),
       "footer": footer(lang), "posthog": coach_posthog() if lang == "en" else POSTHOG, "trial": trial, "navscripts": nav_scripts(lang) + scripts}


def theme_page(d, lang="fr"):
    """Page thème : introduction, articles publiés du thème, pages de la méthode
    liées, autres thèmes. noindex tant que < THEME_MIN_INDEX articles en ligne."""
    t = theme_meta(d, lang)
    path = theme_path(d, lang)
    url = SITE + path
    arts = theme_articles(d, lang)
    robots = META_ROBOTS if len(arts) >= THEME_MIN_INDEX else '<meta name="robots" content="noindex, follow">'
    cards = "\n".join(entry_card(a, lang) for a in arts)
    empty = "" if arts else '<div class="empty">%s</div>' % U(lang, "t_empty")
    og = (img_path(arts[0]) if arts else None) or "/assets/og/journal.jpg"
    methode = [METHODE_IDX[s] for s in THEMES[d]["methode"] if s in METHODE_IDX and methode_path(METHODE_IDX[s], lang)]
    mblock = ('\n  <div class="next">\n    <span class="label">%s</span>\n%s\n  </div>'
              % (U(lang, "t_methode"), "\n".join('<a href="%s">%s</a>' % (methode_path(p, lang), html.escape(methode_view(p, lang)["label"]))
                                                   for p in methode))) if methode else ""
    others = "\n".join('<a href="%s">%s</a>' % (theme_path(o, lang), html.escape(theme_name(o, lang))) for o in DOMAINS if o != d)
    name = theme_name(d, lang)
    jsonld = [
        {"@context": "https://schema.org", "@type": "CollectionPage", "name": "%s — %s" % (name, U(lang, "j_collection")),
         "description": t["desc"], "url": url, "inLanguage": lang, "publisher": PUBLISHER_LD,
         "mainEntity": {"@type": "ItemList", "itemListElement": [
             {"@type": "ListItem", "position": i + 1, "url": SITE + article_path(a, lang)}
             for i, a in enumerate(arts)]}},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Journal", "item": SITE + journal_path(lang)},
            {"@type": "ListItem", "position": 2, "name": name, "item": url}]},
    ]
    n = len(arts)
    return """<!doctype html>
<html lang="%(lang)s">
<head>
<meta charset="utf-8">
%(csp)s
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="viewport" content="width=device-width, initial-scale=1">
%(icons)s
%(metarobots)s
<title>%(seo)s</title>
<meta name="description" content="%(desc)s">
<link rel="canonical" href="%(url)s">
<meta property="og:title" content="%(seo)s">
<meta property="og:description" content="%(desc)s">
<meta property="og:type" content="website">
<meta property="og:url" content="%(url)s">
%(ogimg)s
%(jsonld)s
%(i18n)s
<link rel="stylesheet" href="/assets/site.css">
</head>
<body>
%(nav)s
<main class="wrap">
  <div class="pagehead">
    <nav class="crumbs" aria-label="%(crumbs_aria)s"><a href="%(jpath)s">Journal</a><span aria-hidden="true">/</span><span>%(name)s</span></nav>
    <span class="label">%(t_label)s</span>
    <h1 class="display" style="margin-top:22px">%(name)s<span class="gold">.</span></h1>
    <p>%(intro)s</p>
    <div class="stats">
      <div><span class="n">%(n)d</span><span class="l label">%(nlabel)s</span></div>
    </div>
  </div>
  <div class="journal">
%(cards)s
  </div>
%(empty)s%(mblock)s
  <div class="next">
    <span class="label">%(t_others)s</span>
%(others)s
  </div>
  <div class="reward noafter">
    <span class="label">%(j_rl)s</span>
    <h2>%(j_rh)s</h2>
    <p>%(j_rp)s</p>
    %(stores)s
  </div>
</main>
%(footer)s
%(posthog)s
<script>track('journal_theme_view',{theme:'%(slug)s',lang:'%(lang)s'});</script>
%(navscripts)s
</body>
</html>
""" % {"lang": lang, "csp": CSP, "metarobots": robots, "icons": HEAD_ICONS, "seo": html.escape(title_tag(t["seo"])),
       "desc": html.escape(t["desc"], quote=True), "url": url, "ogimg": og_image_tags(og),
       "jsonld": ld(jsonld), "i18n": head_i18n(theme_path(d, "fr"), theme_path(d, "en")),
       "nav": nav("articles", lang, theme_path(d, "fr"), theme_path(d, "en")),
       "crumbs_aria": U(lang, "crumbs_aria"), "jpath": journal_path(lang),
       "name": html.escape(name), "intro": html.escape(t["intro"]), "t_label": U(lang, "t_label"),
       "n": n, "nlabel": U(lang, "t_article") if n == 1 else U(lang, "t_articles"), "cards": cards, "empty": empty,
       "mblock": mblock, "others": others, "t_others": U(lang, "t_others"), "slug": THEMES[d]["slug"],
       "j_rl": U(lang, "j_reward_label"), "j_rh": U(lang, "j_reward_h2"), "j_rp": U(lang, "j_reward_p"), "cta": U(lang, "cta"),
       "stores": store_buttons(lang, "article_cta_click", "article:'theme-%s',lang:'%s'" % (THEMES[d]["slug"], lang)),
       "footer": footer(lang), "posthog": POSTHOG, "navscripts": nav_scripts(lang)}


def prose_page(path, seo, desc, label, h1, body, jsonld, og, track_event, lang="fr", alt=(None, None), updated=None):
    """Page de texte simple (À propos, mentions légales) : même typographie que les articles."""
    url = SITE + "/" + path
    return """<!doctype html>
<html lang="%(lang)s">
<head>
<meta charset="utf-8">
%(csp)s
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="viewport" content="width=device-width, initial-scale=1">
%(icons)s
%(metarobots)s
<title>%(seo)s</title>
<meta name="description" content="%(desc)s">
<link rel="canonical" href="%(url)s">
<meta property="og:title" content="%(seo)s">
<meta property="og:description" content="%(desc)s">
<meta property="og:type" content="website">
<meta property="og:url" content="%(url)s">
%(ogimg)s
%(jsonld)s
%(i18n)s
<link rel="stylesheet" href="/assets/site.css">
</head>
<body>
%(nav)s
<main class="wrap">
<article class="prose">
  <header>
    <span class="label">%(label)s</span>
    <h1>%(h1)s</h1>
  </header>
%(body)s
  <p class="updated">%(updated)s</p>
</article>
</main>
%(footer)s
%(posthog)s
<script>track('%(track)s',{lang:'%(lang)s'});</script>
%(navscripts)s
</body>
</html>
""" % {"lang": lang, "csp": CSP, "icons": HEAD_ICONS, "metarobots": META_ROBOTS, "seo": html.escape(seo),
       "desc": html.escape(desc, quote=True), "url": url, "ogimg": og_image_tags(og), "jsonld": ld(jsonld),
       "i18n": head_i18n(*alt), "nav": nav("", lang, *alt), "label": label,
       "h1": h1, "body": body.strip(), "updated": U(lang, "last_updated") % I.date_label(updated or ABOUT_UPDATED, lang),
       "footer": footer(lang), "posthog": POSTHOG, "track": track_event, "navscripts": nav_scripts(lang)}


ALT_ABOUT = ("/a-propos.html", "/en/about.html")
ALT_LEGAL = ("/mentions-legales.html", "/en/legal-notice.html")


def about_page(lang="fr"):
    if lang == "en":
        body = """
  <h2>Auguste Phily-Priou, founder</h2>
  <p>I'm Auguste, I'm 27, and I'm building Ecleptic almost single-handedly. I'm not a doctor: I'm someone who took his health back into his own hands and wanted to understand what actually works.</p>
  <p>I smoked for eleven years, from 14 to 25, and quit at the end of 2024. In 2025 I went back to regular exercise, without chasing intensity, learned to eat better, and started optimising pretty much every part of my life. That's where my Instagram handle comes from: <a href="%(ig)s" rel="me noopener" target="_blank">@_optimisateur</a>.</p>
  <p>Ecleptic grew out of that: connecting what is usually tracked separately, sleep, food and training, to understand how each one affects the others, and to know every morning what really matters.</p>

  <h2>How the articles are written</h2>
  <ul>
  <li><strong>A real question, a straight answer.</strong> Every article starts from a question people actually ask, and answers it in the first sentence.</li>
  <li><strong>Sourced numbers.</strong> Benchmarks come from published sources: learned societies (National Sleep Foundation, American Academy of Sleep Medicine…), studies and meta-analyses, official databases such as the ANSES Ciqual table or USDA FoodData Central. Every article lists its sources, and the <a href="/en/science.html">method</a> pages list their references.</li>
  <li><strong>Health guardrails.</strong> No diagnosis, no dosing. As soon as a topic becomes medical (heart, deficiencies, mental health, pregnancy), the article points you to a health professional.</li>
  <li><strong>Dated updates.</strong> When an article changes in substance, its update date appears under the title.</li>
  </ul>
  <p>Spotted an error, a more recent study, something to clarify? Write to me at <a href="mailto:contact@ecleptic.app">contact@ecleptic.app</a>: I check, I correct, and the correction is dated.</p>

  <h2>Ecleptic in brief</h2>
  <p>Ecleptic is %(app_kind)s. It brings your sleep, nutrition and training together into one score, every morning. It does not replace medical advice and is not a medical device. The publisher and host of this website are listed in the <a href="/en/legal-notice.html">legal notice</a>.</p>
""" % {"ig": AUTHOR["instagram"], "app_kind": I.APP_KIND["en"]}
        person = dict(AUTHOR_LD, worksFor={"@id": PUBLISHER_LD["@id"]})
        jsonld = {"@context": "https://schema.org", "@type": "AboutPage", "url": SITE + "/en/about.html",
                  "name": "About Ecleptic", "inLanguage": "en", "mainEntity": person, "publisher": PUBLISHER_LD}
        return prose_page("en/about.html", "About: who writes for Ecleptic — Ecleptic",
                          "Auguste Phily-Priou, founder of Ecleptic: his story, why he is building the app, and how the Journal articles are written, sourced and updated.",
                          "About", "Who writes<br><span class=\"gold\">here</span>.", body, jsonld,
                          "/assets/og/accueil.jpg", "about_view", "en", ALT_ABOUT)
    body = """
  <h2>Auguste Phily-Priou, fondateur</h2>
  <p>Je m'appelle Auguste, j'ai 27 ans, et je construis Ecleptic quasiment seul. Je ne suis pas médecin : je suis quelqu'un qui a repris sa santé en main, et qui a voulu comprendre ce qui marche vraiment.</p>
  <p>J'ai fumé pendant onze ans, de 14 à 25 ans, et j'ai arrêté fin 2024. En 2025, j'ai repris le sport de façon régulière, sans chercher l'intensité, j'ai appris à mieux manger, et j'ai commencé à optimiser à peu près tous les aspects de ma vie. C'est de là que vient mon pseudo sur Instagram, <a href="%(ig)s" rel="me noopener" target="_blank">@_optimisateur</a>.</p>
  <p>Ecleptic est né de cette démarche : relier ce qui est d'habitude suivi séparément, le sommeil, l'alimentation et l'entraînement, pour comprendre comment chacun agit sur les autres, et savoir chaque matin ce qui compte vraiment.</p>

  <h2>Comment les articles sont écrits</h2>
  <ul>
  <li><strong>Une vraie question, une réponse directe.</strong> Chaque article part d'une question que les gens se posent vraiment, et y répond dès la première phrase.</li>
  <li><strong>Des chiffres sourcés.</strong> Les repères viennent de sources publiées : sociétés savantes (National Sleep Foundation, American Academy of Sleep Medicine…), études et méta-analyses, bases officielles comme la table Ciqual de l'ANSES ou FoodData Central de l'USDA. Chaque article liste ses sources, et les pages de <a href="/science.html">la méthode</a> leurs références.</li>
  <li><strong>Des garde-fous santé.</strong> Aucun diagnostic, aucune posologie. Dès qu'un sujet devient médical (cœur, carences, santé mentale, grossesse), l'article renvoie vers un professionnel de santé.</li>
  <li><strong>Des mises à jour datées.</strong> Quand un article change sur le fond, sa date de mise à jour s'affiche sous le titre.</li>
  </ul>
  <p>Une erreur, une étude plus récente, un point à préciser ? Écris-moi à <a href="mailto:contact@ecleptic.app">contact@ecleptic.app</a> : je vérifie, je corrige, et la correction est datée.</p>

  <h2>Ecleptic en bref</h2>
  <p>Ecleptic est %(app_kind)s. Elle croise ton sommeil, ton alimentation et ton entraînement en un seul score, chaque matin. Elle ne remplace pas un avis médical et n'est pas un dispositif médical. L'éditeur et l'hébergeur du site sont indiqués dans les <a href="/mentions-legales.html">mentions légales</a>.</p>
""" % {"ig": AUTHOR["instagram"], "app_kind": I.APP_KIND["fr"]}
    person = dict(AUTHOR_LD, worksFor={"@id": PUBLISHER_LD["@id"]})
    jsonld = {"@context": "https://schema.org", "@type": "AboutPage", "url": SITE + "/a-propos.html",
              "name": "À propos d'Ecleptic", "inLanguage": "fr", "mainEntity": person,
              "publisher": PUBLISHER_LD}
    return prose_page("a-propos.html", "À propos : qui écrit sur Ecleptic — Ecleptic",
                      "Auguste Phily-Priou, fondateur d'Ecleptic : son parcours, pourquoi il construit l'app, et comment les articles du Journal sont écrits, sourcés et mis à jour.",
                      "À propos", "Qui écrit<br><span class=\"gold\">ici</span>.", body, jsonld,
                      "/assets/og/accueil.jpg", "about_view", "fr", ALT_ABOUT)


def legal_page(lang="fr"):
    if lang == "en":
        body = """
  <h2>Website publisher</h2>
  <p>The website ecleptic.health is published by <strong>Auguste Phily-Priou</strong>, sole trader (entrepreneur individuel, EI, under French law).<br>
  Address: 10 Rue du Commerce, 86400 Civray, France<br>
  Email: <a href="mailto:contact@ecleptic.app">contact@ecleptic.app</a><br>
  Phone: +33 7 66 44 90 99<br>
  SIREN (French business registration number): 132 170 234 R.C.S. Poitiers (Poitiers Trade and Companies Register; SIRET of the head office: 132 170 234 00018)<br>
  EU VAT number: FR 31 132170234<br>
  VAT not applicable, article 293 B of the French General Tax Code</p>

  <h2>Publication director</h2>
  <p>Auguste Phily-Priou.</p>

  <h2>Hosting</h2>
  <p>GitHub, Inc. (GitHub Pages service), 88 Colin P. Kelly Jr. Street, San Francisco, CA 94107, United States — <a href="https://github.com" rel="noopener" target="_blank">github.com</a>.</p>

  <h2>Intellectual property</h2>
  <p>“Ecleptic” is the subject of a European Union trade mark application filed with the EUIPO (application no. 019418299, filed on 4 September 2026). The texts on this website are the property of the publisher: any reproduction without permission is prohibited. Illustrative photographs come mostly from <a href="https://unsplash.com" rel="noopener" target="_blank">Unsplash</a>, under the Unsplash licence.</p>

  <h2>Personal data</h2>
  <p>This website measures its audience with PostHog, on servers located in the European Union. How the app processes data is described in the <a href="/en/privacy.html">privacy policy</a>.</p>

  <h2>Health disclaimer</h2>
  <p>The content of this website is for information only. It does not replace medical advice, diagnosis or treatment. Ecleptic is a wellness app, not a medical device.</p>

  <h2>Consumer mediation</h2>
  <p>In accordance with the French Consumer Code on the mediation of consumer disputes, after contacting us and if our answer does not satisfy you, you may refer the matter free of charge to a consumer mediation procedure with: <strong>CM2C</strong>, 49 rue de Ponthieu, 75008 Paris, France — telephone: +33 1 89 47 00 14 — <a href="https://www.cm2c.net/declarer-un-litige.php" rel="noopener" target="_blank">www.cm2c.net/declarer-un-litige.php</a> — <a href="mailto:litiges@cm2c.net">litiges@cm2c.net</a>.</p>

  <h2>Contact</h2>
  <p><a href="mailto:contact@ecleptic.app">contact@ecleptic.app</a></p>

  <p>This notice is a translation; the <a href="/mentions-legales.html">French version</a> prevails.</p>
"""
        jsonld = {"@context": "https://schema.org", "@type": "WebPage", "url": SITE + "/en/legal-notice.html",
                  "name": "Legal notice", "inLanguage": "en", "publisher": PUBLISHER_LD}
        return prose_page("en/legal-notice.html", "Legal notice — Ecleptic",
                          "Legal notice for ecleptic.health: publisher, publication director, host, intellectual property and contact details.",
                          "Legal information", "Legal notice", body, jsonld,
                          "/assets/og/accueil.jpg", "legal_view", "en", ALT_LEGAL, updated=LEGAL_UPDATED)
    body = """
  <h2>Éditeur du site</h2>
  <p>Le site ecleptic.health est édité par <strong>Auguste Phily-Priou</strong>, entrepreneur individuel (EI).<br>
  Adresse : 10 Rue du Commerce, 86400 Civray, France<br>
  E-mail : <a href="mailto:contact@ecleptic.app">contact@ecleptic.app</a><br>
  Téléphone : +33 7 66 44 90 99<br>
  SIREN : 132 170 234 R.C.S. Poitiers (SIRET du siège : 132 170 234 00018)<br>
  Numéro de TVA intracommunautaire : FR 31 132170234<br>
  TVA non applicable, art. 293 B du CGI</p>

  <h2>Directeur de la publication</h2>
  <p>Auguste Phily-Priou.</p>

  <h2>Hébergement</h2>
  <p>GitHub, Inc. (service GitHub Pages), 88 Colin P. Kelly Jr. Street, San Francisco, CA 94107, États-Unis — <a href="https://github.com" rel="noopener" target="_blank">github.com</a>.</p>

  <h2>Propriété intellectuelle</h2>
  <p>« Ecleptic » fait l'objet d'un dépôt de marque de l'Union européenne auprès de l'EUIPO (demande nº 019418299, déposée le 4 septembre 2026). Les textes du site sont la propriété de l'éditeur : toute reproduction sans autorisation est interdite. Les photographies d'illustration proviennent pour la plupart d'<a href="https://unsplash.com" rel="noopener" target="_blank">Unsplash</a>, sous licence Unsplash.</p>

  <h2>Données personnelles</h2>
  <p>Le site mesure son audience avec PostHog, sur des serveurs situés dans l'Union européenne. Le traitement des données de l'application est décrit dans la <a href="/confidentialite.html">politique de confidentialité</a>.</p>

  <h2>Avertissement santé</h2>
  <p>Les contenus du site sont informatifs. Ils ne remplacent pas un avis médical, un diagnostic ou un traitement. Ecleptic est une application de bien-être, pas un dispositif médical.</p>

  <h2>Médiation de la consommation</h2>
  <p>Conformément aux dispositions du Code de la consommation concernant le processus de médiation des litiges de la consommation, après nous avoir sollicités et à défaut de réponse vous satisfaisant, vous avez la possibilité de recourir gratuitement à une procédure de médiation de la consommation auprès de : <strong>CM2C</strong>, 49 rue de Ponthieu, 75008 Paris — téléphone : 01 89 47 00 14 — <a href="https://www.cm2c.net/declarer-un-litige.php" rel="noopener" target="_blank">www.cm2c.net/declarer-un-litige.php</a> — <a href="mailto:litiges@cm2c.net">litiges@cm2c.net</a>.</p>

  <h2>Contact</h2>
  <p><a href="mailto:contact@ecleptic.app">contact@ecleptic.app</a></p>
"""
    jsonld = {"@context": "https://schema.org", "@type": "WebPage", "url": SITE + "/mentions-legales.html",
              "name": "Mentions légales", "inLanguage": "fr", "publisher": PUBLISHER_LD}
    return prose_page("mentions-legales.html", "Mentions légales — Ecleptic",
                      "Mentions légales du site ecleptic.health : éditeur, directeur de la publication, hébergeur, propriété intellectuelle et contact.",
                      "Informations légales", "Mentions légales", body, jsonld,
                      "/assets/og/accueil.jpg", "legal_view", "fr", ALT_LEGAL, updated=LEGAL_UPDATED)


# ============================================================================
# Données nutritionnelles (table Ciqual 2025 de l'ANSES) : /donnees/ et /en/data/
# Classements : tools/donnees/ciqual.json (build_ciqual_data.py) ; textes :
# tools/donnees/textes.py (TEXTES[clé][fr|en], sources, articles, methode).
# ============================================================================

def _load_data():
    import json as _json, importlib.util as _ilu
    d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "donnees")
    data = _json.load(open(os.path.join(d, "ciqual.json"), encoding="utf-8")) if os.path.exists(os.path.join(d, "ciqual.json")) else None
    textes = {}
    if os.path.exists(os.path.join(d, "textes.py")):
        spec = _ilu.spec_from_file_location("donnees_textes", os.path.join(d, "textes.py"))
        mod = _ilu.module_from_spec(spec)
        spec.loader.exec_module(mod)
        textes = mod.TEXTES
    return data, textes


CIQUAL, DATA_TEXTES = _load_data()
DATA_ORDER = ["proteines", "fer", "magnesium", "calcium", "fibres", "omega-3", "vitamine-d",
              "vitamine-c", "vitamine-b12", "potassium", "zinc"]
DATA_EN_SLUG = {"proteines": "protein", "fer": "iron", "magnesium": "magnesium", "calcium": "calcium",
                "fibres": "fiber", "vitamine-c": "vitamin-c", "vitamine-d": "vitamin-d", "potassium": "potassium",
                "zinc": "zinc", "vitamine-b12": "vitamin-b12", "omega-3": "omega-3"}
DATA_PAGES = [k for k in DATA_ORDER if CIQUAL and k in CIQUAL["nutrients"] and k in DATA_TEXTES]
DATA_DATE = "2026-09-30"


def data_path(key, lang="fr"):
    if key not in DATA_PAGES:
        return None
    return ("/donnees/aliments-riches-en-%s.html" % key) if lang == "fr" else ("/en/data/foods-high-in-%s.html" % DATA_EN_SLUG[key])


def data_hub_path(lang="fr"):
    return "/donnees/" if lang == "fr" else "/en/data/"


def fmt_num(x, lang):
    """1260 → « 1 260 » / « 1,260 » ; 22.8 → « 22,8 » / « 22.8 » ; 0.35 → « 0,35 »."""
    if x >= 100:
        s = "{:,.0f}".format(x)
    elif x >= 10:
        s = ("%.1f" % x).rstrip("0").rstrip(".")
    else:
        s = ("%.2f" % x).rstrip("0").rstrip(".")
    if lang == "fr":
        s = s.replace(",", " ").replace(".", ",")
    return s


def food_name(f, lang):
    return f["fr"] if lang == "fr" else f["en"]


def short_food(f, lang):
    """Nom officiel complet (couper à la virgule fausserait le sens : « Oeuf, blanc, en
    poudre » n'est pas un œuf), entre guillemets pour signaler la dénomination Ciqual."""
    n = food_name(f, lang).strip()
    return ("« %s »" % n) if lang == "fr" else ("“%s”" % n)


DATA_UI = {
    "fr": {"label": "Données nutritionnelles &nbsp;&middot;&nbsp; Table Ciqual 2025", "crumb": "Données",
           "role": "Son rôle", "needs": "Tes besoins", "tips": "Nos conseils",
           "rank_h": "Le classement : les %d aliments du quotidien les plus riches en %s",
           "fam_h": "Les meilleures sources, famille par famille",
           "dens_h": "Les plus riches en protéines pour 100 kcal",
           "dens_p": "Utile en sèche ou à calories comptées : grammes de protéines apportés pour 100 kcal de l'aliment (aliments d'au moins 40 kcal/100 g).",
           "epa_h": "EPA + DHA : les poissons et produits de la mer les plus riches",
           "ala_h": "ALA : les sources végétales les plus riches",
           "c_rank": "Rang", "c_food": "Aliment", "c_grp": "Groupe", "c_val": "Pour 100 g", "c_nrv": "% VNR",
           "c_fam": "Famille", "c_dens": "g / 100 kcal",
           "record": "Hors classement, les records absolus de la table sont des aliments consommés en très petites quantités : %s.",
           "method_h": "Comment ce classement est construit",
           "method": ("Valeurs pour 100 g d'aliment tel que décrit (cru, cuit, égoutté…), telles que publiées par l'ANSES dans la table Ciqual 2025 (%d aliments ; teneur en %s connue pour %d d'entre eux). "
                      "Le classement « au quotidien » écarte les épices, herbes, algues et condiments, les compléments et aliments destinés à une alimentation particulière, les aliments infantiles, l'alcool et les viandes ou poissons crus (leur version cuite est gardée). "
                      "Pour varier les exemples, un seul aliment est gardé par nom principal (le plus riche). "
                      "Les valeurs « traces » comptent pour zéro ; les valeurs inférieures au seuil de quantification ne sont pas classées.%s"),
           "nrv_note": " Le %% VNR rapporte la teneur pour 100 g à la valeur nutritionnelle de référence européenne (%s %s par jour, règlement UE nº 1169/2011), celle des étiquettes : c'est un repère, pas ton besoin personnel.",
           "atyp": " Une valeur manifestement atypique a été écartée : %s.",
           "attribution": "Source des données : Anses. 2025. Table de composition nutritionnelle des aliments Ciqual (version du 3 novembre 2025), licence CC BY 4.0. Classement et mise en forme : Ecleptic.",
           "faq_q": "Quel aliment contient le plus de %s ?",
           "faq_a": "En tête des aliments du quotidien de la table Ciqual 2025 de l'ANSES : %s, avec %s %s pour 100 g, devant %s (%s %s) et %s (%s %s).",
           "lead": "Selon la table Ciqual 2025 de l'ANSES, le trio de tête des aliments du quotidien les plus riches en %s : %s (%s %s pour 100 g), %s (%s %s) et %s (%s %s).",
           "reward_h2": "Ce que ce tableau recense,<br>l'app le compte pour toi.",
           "reward_p": "Scanne ton repas : Ecleptic retrouve chaque aliment dans les bases officielles et suit tes apports en micronutriments, jour après jour.",
           "more": "Pour aller plus loin", "others": "Les autres classements",
           "hub_title": "Données nutritionnelles : les aliments les plus riches en… — Ecleptic",
           "hub_seo": "Aliments les plus riches en protéines, fer… : données Ciqual",
           "hub_desc": "Protéines, fer, magnésium, calcium, fibres, oméga-3, vitamines : les aliments les plus riches, classés à partir de la table officielle Ciqual 2025 de l'ANSES.",
           "hub_label": "Données nutritionnelles", "hub_h1": "Les chiffres<br><span class=\"gold\">officiels</span>.",
           "hub_p": "Onze classements tirés de la table Ciqual 2025 de l'ANSES, la référence française de la composition des aliments : pour chaque nutriment, les aliments du quotidien qui en apportent le plus, pour 100 g, avec la méthode et la source.",
           "hub_top": "En tête : %s (%s %s pour 100 g)", "hub_n": "Classements", "hub_foods": "Aliments dans la table"},
    "en": {"label": "Nutrition data &nbsp;&middot;&nbsp; Ciqual table 2025", "crumb": "Data",
           "role": "What it does", "needs": "How much you need", "tips": "Practical tips",
           "rank_h": "The ranking: the %d everyday foods highest in %s",
           "fam_h": "Best sources, food group by food group",
           "dens_h": "Highest in protein per 100 kcal",
           "dens_p": "Useful when you are cutting or counting calories: grams of protein per 100 kcal of the food (foods with at least 40 kcal per 100 g).",
           "epa_h": "EPA + DHA: the richest fish and seafood",
           "ala_h": "ALA: the richest plant sources",
           "c_rank": "Rank", "c_food": "Food", "c_grp": "Group", "c_val": "Per 100 g", "c_nrv": "% NRV",
           "c_fam": "Food group", "c_dens": "g / 100 kcal",
           "record": "Outside the ranking, the absolute record-holders in the table are foods eaten in very small amounts: %s.",
           "method_h": "How this ranking is built",
           "method": ("Values per 100 g of the food as described (raw, cooked, drained…), as published by ANSES, France's food safety agency, in the 2025 Ciqual table (%d foods; %s content known for %d of them). "
                      "The everyday ranking leaves out spices, herbs, seaweed and condiments, supplements and foods for special medical purposes, baby foods, alcohol, and raw meat or fish (the cooked version is kept). "
                      "To keep the examples varied, only one food per main name is kept (the richest). "
                      "Values listed as “traces” count as zero; values below the quantification limit are not ranked.%s"),
           "nrv_note": " %% NRV compares the content per 100 g with the EU nutrient reference value (%s %s per day, Regulation (EU) No 1169/2011), the one used on food labels: a benchmark, not your personal requirement.",
           "atyp": " One clearly atypical value was set aside: %s.",
           "attribution": "Data source: Anses. 2025. Ciqual French food composition table (version of 3 November 2025), CC BY 4.0 licence. Ranking and layout: Ecleptic.",
           "faq_q": "Which food has the most %s?",
           "faq_a": "Top of the everyday foods in the 2025 Ciqual table from ANSES: %s, with %s %s per 100 g, ahead of %s (%s %s) and %s (%s %s).",
           "lead": "According to the 2025 Ciqual table from ANSES, France's food safety agency, the top three everyday foods highest in %s: %s (%s %s per 100 g), %s (%s %s) and %s (%s %s).",
           "reward_h2": "What this table lists,<br>the app counts for you.",
           "reward_p": "Scan your meal: Ecleptic matches every food against official databases and tracks your micronutrient intake, day after day.",
           "more": "Go further", "others": "Other rankings",
           "hub_title": "Nutrition data: foods highest in protein, iron and more — Ecleptic",
           "hub_seo": "Foods highest in protein, iron and more: Ciqual data",
           "hub_desc": "Protein, iron, magnesium, calcium, fiber, omega-3, vitamins: the richest foods, ranked from the official 2025 Ciqual food composition table by ANSES.",
           "hub_label": "Nutrition data", "hub_h1": "The official<br><span class=\"gold\">numbers</span>.",
           "hub_p": "Eleven rankings drawn from the 2025 Ciqual table by ANSES, the French reference for food composition: for each nutrient, the everyday foods that provide the most per 100 g, with the method and the source.",
           "hub_top": "Top: %s (%s %s per 100 g)", "hub_n": "Rankings", "hub_foods": "Foods in the table"},
}


def DU(lang, k):
    return DATA_UI[lang][k]


def data_table(rows, lang, unit, nrv=None, value_label=None, show_group=True, numbered=True, caption=None):
    head = ((("<th class=\"n\">%s</th>" % DU(lang, "c_rank")) if numbered else "")
            + "<th>%s</th>" % DU(lang, "c_food")
            + (("<th class=\"grp\">%s</th>" % DU(lang, "c_grp")) if show_group else "")
            + "<th class=\"n\">%s</th>" % (value_label or ("%s / 100 g" % unit))
            + (("<th class=\"n\">%s</th>" % DU(lang, "c_nrv")) if nrv else ""))
    body = []
    for i, f in enumerate(rows):
        body.append("<tr>" + (("<td class=\"n\">%d</td>" % (i + 1)) if numbered else "")
                    + "<td>%s</td>" % html.escape(food_name(f, lang))
                    + (("<td class=\"grp\">%s</td>" % html.escape(f["grp_" + lang].capitalize())) if show_group else "")
                    + "<td class=\"n\">%s</td>" % fmt_num(f["v"], lang)
                    + (("<td class=\"n\">%d %%</td>" % round(f["v"] / nrv * 100)) if nrv else "") + "</tr>")
    cap = "\n<caption>%s</caption>" % caption if caption else ""
    return ('<div class="tablewrap"><table>%s\n<thead><tr>%s</tr></thead>\n<tbody>\n%s\n</tbody>\n</table></div>'
            % (cap, head, "\n".join(body)))


def data_page(key, lang="fr"):
    import json as _json
    n = CIQUAL["nutrients"][key]
    t = DATA_TEXTES[key][lang]
    unit, nrv, top = n["unit"], n.get("nrv"), n["top"]
    path, alt_fr, alt_en = data_path(key, lang), data_path(key, "fr"), data_path(key, "en")
    url = SITE + path
    nom = t["nom"]
    u = unit
    lead = DU(lang, "lead") % (nom, short_food(top[0], lang), fmt_num(top[0]["v"], lang), u,
                               short_food(top[1], lang), fmt_num(top[1]["v"], lang), u,
                               short_food(top[2], lang), fmt_num(top[2]["v"], lang), u)
    faq = [{"q": DU(lang, "faq_q") % nom,
            "a": DU(lang, "faq_a") % (short_food(top[0], lang), fmt_num(top[0]["v"], lang), u,
                                      short_food(top[1], lang), fmt_num(top[1]["v"], lang), u,
                                      short_food(top[2], lang), fmt_num(top[2]["v"], lang), u)}] + list(t.get("faq", []))
    faqblock, faqjsonld = faq_parts(faq, lang)
    cap = DU(lang, "attribution")
    tables = []
    if key == "omega-3":
        tables.append("<h2>%s</h2>\n%s" % (DU(lang, "epa_h"), data_table(top, lang, "g", caption=cap)))
        tables.append("<h2>%s</h2>\n%s" % (DU(lang, "ala_h"), data_table(n["ala"], lang, "g", caption=cap)))
    else:
        tables.append("<h2>%s</h2>\n%s" % (DU(lang, "rank_h") % (len(top), nom), data_table(top, lang, unit, nrv, caption=cap)))
        fam_rows = []
        for fam in n.get("families", []):
            for i, f in enumerate(fam["items"]):
                fam_rows.append("<tr><td>%s</td><td>%s</td><td class=\"n\">%s</td></tr>" % (
                    html.escape(fam[lang]) if i == 0 else "", html.escape(food_name(f, lang)), fmt_num(f["v"], lang)))
        if fam_rows:
            tables.append('<h2>%s</h2>\n<div class="tablewrap"><table>\n<caption>%s</caption>\n<thead><tr><th>%s</th><th>%s</th><th class="n">%s / 100 g</th></tr></thead>\n<tbody>\n%s\n</tbody>\n</table></div>'
                          % (DU(lang, "fam_h"), cap, DU(lang, "c_fam"), DU(lang, "c_food"), unit, "\n".join(fam_rows)))
        if key == "proteines" and n.get("density"):
            tables.append("<h2>%s</h2>\n<p>%s</p>\n%s" % (DU(lang, "dens_h"), DU(lang, "dens_p"),
                                                          data_table(n["density"], lang, unit, value_label=DU(lang, "c_dens"), caption=cap)))
    record = ""
    cond = n.get("condiments") or []
    if cond and top and cond[0]["v"] > top[0]["v"]:
        record = "<p>%s</p>" % (DU(lang, "record") % ", ".join(
            "%s (%s %s/100 g)" % (html.escape(short_food(c, lang)), fmt_num(c["v"], lang), unit) for c in cond[:3]))
    atyp = [why for k, why in CIQUAL.get("atypical", {}).items() if k.startswith(key + ":")]
    method = DU(lang, "method") % (CIQUAL["n_foods"], nom, n["n_known"],
                                   ((DU(lang, "nrv_note") % (fmt_num(nrv, lang), unit)) if nrv else "")
                                   + ((DU(lang, "atyp") % html.escape(atyp[0])) if atyp else ""))
    body = "\n".join([
        "<h2>%s</h2>\n%s" % (DU(lang, "role"), t["role"]),
        tables[0],
        record,
        "<h2>%s</h2>\n%s" % (DU(lang, "needs"), t["besoins"]),
    ] + tables[1:] + [
        "<h2>%s</h2>\n%s" % (DU(lang, "tips"), t["conseils"]),
        "<h2>%s</h2>\n<p>%s</p>" % (DU(lang, "method_h"), method),
    ])
    # Liens : articles liés, pages méthode liées, autres classements
    links = []
    idx = {a["slug"]: a for a in live_articles(lang)}
    for s in DATA_TEXTES[key].get("articles", []):
        if s in idx:
            links.append('<a href="%s">%s</a>' % (article_path(idx[s], lang), html.escape(article_view(idx[s], lang)["title"])))
    for s in DATA_TEXTES[key].get("methode", []):
        p = METHODE_IDX.get(s)
        if p and methode_path(p, lang):
            links.append('<a href="%s">%s</a>' % (methode_path(p, lang), html.escape(methode_view(p, lang)["label"])))
    more = ('\n  <div class="next">\n    <span class="label">%s</span>\n%s\n  </div>' % (DU(lang, "more"), "\n".join(links))) if links else ""
    others = "\n".join('<a href="%s">%s</a>' % (data_path(k, lang), html.escape(DATA_TEXTES[k][lang]["title"].split(":")[0].strip()))
                       for k in DATA_PAGES if k != key)
    og = None
    for s in DATA_TEXTES[key].get("articles", []):
        if s in ARTICLE_IDX and img_path(ARTICLE_IDX[s]):
            og = img_path(ARTICLE_IDX[s])
            break
    og = og or "/assets/og/journal.jpg"
    srcs = DATA_TEXTES[key].get("sources", [])
    jsonld = _json.dumps([
        {"@context": "https://schema.org", "@type": "Article", "headline": t["title"], "description": t["description"],
         "image": SITE + og, "datePublished": DATA_DATE, "dateModified": DATA_DATE, "inLanguage": lang,
         "author": AUTHOR_LD, "publisher": PUBLISHER_LD, "mainEntityOfPage": url,
         "isBasedOn": {"@type": "Dataset", "name": "Ciqual French food composition table 2025", "url": CIQUAL["doi"],
                       "creator": {"@type": "Organization", "name": "Anses"},
                       "license": "https://creativecommons.org/licenses/by/4.0/"},
         "citation": citation_ld(srcs)},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": DU(lang, "crumb"), "item": SITE + data_hub_path(lang)},
            {"@type": "ListItem", "position": 2, "name": t["title"].split(":")[0].strip(), "item": url}]},
    ], ensure_ascii=False)
    return """<!doctype html>
<html lang="%(lang)s">
<head>
<meta charset="utf-8">
%(csp)s
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="viewport" content="width=device-width, initial-scale=1">
%(icons)s
%(metarobots)s
<title>%(seo)s</title>
<meta name="description" content="%(desc)s">
<link rel="canonical" href="%(url)s">
<meta property="og:title" content="%(title)s">
<meta property="og:description" content="%(desc)s">
<meta property="og:type" content="article">
<meta property="og:url" content="%(url)s">
%(ogimg)s
<script type="application/ld+json">%(jsonld)s</script>%(faqjsonld)s
%(i18n)s
<link rel="stylesheet" href="/assets/site.css">
</head>
<body>
%(nav)s
<main class="wrap">
<article class="methode data">
  <header>
    <nav class="crumbs" aria-label="%(crumbs_aria)s"><a href="%(hub)s">%(crumb)s</a><span aria-hidden="true">/</span><span>%(short)s</span></nav>
    <span class="label"><span class="gold">%(label)s</span></span>
    <h1>%(title)s</h1>
    <p class="standfirst">%(lead)s</p>
    %(byline)s
  </header>
%(body)s%(faqblock)s%(sources)s
  <div class="reward">
    <span class="label">%(u_rl)s</span>
    <h2>%(u_rh)s</h2>
    <p>%(u_rp)s</p>
    %(stores)s
  </div>%(more)s
  <div class="next">
    <span class="label">%(u_others)s</span>
%(others)s
  </div>
</article>
</main>
%(footer)s
%(posthog)s
<script>track('data_view',{page:'%(key)s',lang:'%(lang)s'});</script>
%(navscripts)s
</body>
</html>
""" % {"lang": lang, "csp": CSP, "icons": HEAD_ICONS, "metarobots": META_ROBOTS,
       "seo": html.escape(title_tag(t["seo_title"])), "desc": html.escape(t["description"], quote=True),
       "url": url, "title": html.escape(t["title"]), "ogimg": og_image_tags(og), "jsonld": jsonld,
       "faqjsonld": faqjsonld, "i18n": head_i18n(alt_fr, alt_en), "nav": nav("science", lang, alt_fr, alt_en),
       "crumbs_aria": U(lang, "crumbs_aria"), "hub": data_hub_path(lang), "crumb": DU(lang, "crumb"),
       "short": html.escape(t["title"].split(":")[0].strip()), "label": DU(lang, "label"), "lead": html.escape(lead),
       "byline": author_line(lang, DATA_DATE, None), "body": body, "faqblock": faqblock,
       "sources": sources_block(srcs, lang), "u_rl": U(lang, "reward_label"), "u_rh": DU(lang, "reward_h2"),
       "u_rp": DU(lang, "reward_p"), "u_cta": U(lang, "cta"), "key": key, "more": more,
       "stores": store_buttons(lang, "data_cta_click", "page:'%s',lang:'%s'" % (key, lang)),
       "u_others": DU(lang, "others"), "others": others,
       "footer": footer(lang), "posthog": POSTHOG, "navscripts": nav_scripts(lang)}


def data_hub(lang="fr"):
    items = []
    for k in DATA_PAGES:
        n, t = CIQUAL["nutrients"][k], DATA_TEXTES[k][lang]
        f = n["top"][0]
        items.append('<a class="entry" href="%s"><span class="etext"><span class="label meta"><span class="gold">%s</span></span>'
                     '<h2>%s</h2><p class="desc">%s</p><span class="readmore">%s</span></span></a>' % (
                         data_path(k, lang), DU(lang, "hub_label"), html.escape(t["title"]),
                         html.escape(DU(lang, "hub_top") % (food_name(f, lang), fmt_num(f["v"], lang), n["unit"])),
                         "Voir le classement →" if lang == "fr" else "See the ranking →"))
    path = data_hub_path(lang)
    jsonld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": DU(lang, "hub_label"),
              "url": SITE + path, "inLanguage": lang, "description": DU(lang, "hub_desc"), "publisher": PUBLISHER_LD,
              "isBasedOn": {"@type": "Dataset", "name": "Ciqual French food composition table 2025", "url": CIQUAL["doi"],
                            "license": "https://creativecommons.org/licenses/by/4.0/"},
              "mainEntity": {"@type": "ItemList", "itemListElement": [
                  {"@type": "ListItem", "position": i + 1, "url": SITE + data_path(k, lang)} for i, k in enumerate(DATA_PAGES)]}}
    return """<!doctype html>
<html lang="%(lang)s">
<head>
<meta charset="utf-8">
%(csp)s
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="viewport" content="width=device-width, initial-scale=1">
%(icons)s
%(metarobots)s
<title>%(seo)s</title>
<meta name="description" content="%(desc)s">
<link rel="canonical" href="%(url)s">
<meta property="og:title" content="%(seo)s">
<meta property="og:description" content="%(desc)s">
<meta property="og:type" content="website">
<meta property="og:url" content="%(url)s">
%(ogimg)s
%(jsonld)s
%(i18n)s
<link rel="stylesheet" href="/assets/site.css">
</head>
<body>
%(nav)s
<main class="wrap">
  <div class="pagehead">
    <span class="label">%(label)s</span>
    <h1 class="display" style="margin-top:22px">%(h1)s</h1>
    <p>%(p)s</p>
    <div class="stats">
      <div><span class="n">%(n)d</span><span class="l label">%(n_l)s</span></div>
      <div><span class="n">%(foods)s</span><span class="l label">%(foods_l)s</span></div>
    </div>
  </div>
  <div class="journal">
%(items)s
  </div>
  <p class="disclaimer" style="text-align:left;margin:40px 0 0;max-width:none">%(attr)s</p>
</main>
%(footer)s
%(posthog)s
<script>track('data_hub_view',{lang:'%(lang)s'});</script>
%(navscripts)s
</body>
</html>
""" % {"lang": lang, "csp": CSP, "icons": HEAD_ICONS, "metarobots": META_ROBOTS,
       "seo": html.escape(title_tag(DU(lang, "hub_seo"))), "desc": html.escape(DU(lang, "hub_desc"), quote=True),
       "url": SITE + path, "ogimg": og_image_tags("/assets/og/journal.jpg"), "jsonld": ld(jsonld),
       "i18n": head_i18n(data_hub_path("fr"), data_hub_path("en")),
       "nav": nav("science", lang, data_hub_path("fr"), data_hub_path("en")),
       "label": DU(lang, "hub_label"), "h1": DU(lang, "hub_h1"), "p": DU(lang, "hub_p"),
       "n": len(DATA_PAGES), "n_l": DU(lang, "hub_n"), "foods": fmt_num(CIQUAL["n_foods"], lang), "foods_l": DU(lang, "hub_foods"),
       "items": "\n".join(items), "attr": DU(lang, "attribution"),
       "footer": footer(lang), "posthog": POSTHOG, "navscripts": nav_scripts(lang)}


# ============================================================================
# Comparatifs (tools/comparatifs/pages.py) : /comparatifs/ et /en/compare/
# Faits sur les concurrents tirés de leurs pages officielles (sources liées) ;
# publicité comparative : comparaison objective, vérifiable, sans dénigrement.
# ============================================================================

def _load_compare():
    import importlib.util as _ilu
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "comparatifs", "pages.py")
    if not os.path.exists(p):
        return []
    spec = _ilu.spec_from_file_location("comparatifs_pages", p)
    mod = _ilu.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return [c for c in getattr(mod, "PAGES", []) if c.get("fr") and c.get("en")]


# Publication des comparatifs : False tant que les pages ne sont pas relues (publicité
# comparative). ECLEPTIC_COMPARE=1 / 0 force la valeur (tests dans une copie).
COMPARE_LIVE = True
if os.environ.get("ECLEPTIC_COMPARE") in ("0", "1"):
    COMPARE_LIVE = os.environ["ECLEPTIC_COMPARE"] == "1"
COMPARE = _load_compare() if COMPARE_LIVE else []
COMPARE_UI = {
    "fr": {"crumb": "Comparatifs", "label": "Comparatif &nbsp;&middot;&nbsp; Informations publiques vérifiées",
           "hub_seo": "Comparatifs : Whoop, Oura, Garmin, Apple Watch et Ecleptic",
           "hub_desc": "Scores de récupération, âge biologique, apps qui relient sommeil, alimentation et sport : des comparatifs factuels, sourcés sur les pages officielles de chaque marque.",
           "hub_label": "Comparatifs", "hub_h1": "Comparer,<br><span class=\"gold\">sources à l'appui</span>.",
           "hub_p": "Ce que chaque application mesure et calcule, d'après ses propres pages officielles, liées en source. Ecleptic est notre application : nous nous en tenons aux faits publics.",
           "read": "Lire le comparatif →", "others": "Les autres comparatifs"},
    "en": {"crumb": "Compare", "label": "Comparison &nbsp;&middot;&nbsp; Verified public information",
           "hub_seo": "Comparisons: Whoop, Oura, Garmin, Apple Watch and Ecleptic",
           "hub_desc": "Recovery scores, biological age, apps that connect sleep, nutrition and training: factual comparisons, sourced from each brand's official pages.",
           "hub_label": "Comparisons", "hub_h1": "Compare,<br><span class=\"gold\">with sources</span>.",
           "hub_p": "What each app measures and calculates, according to its own official pages, linked as sources. Ecleptic is our app: we stick to public facts.",
           "read": "Read the comparison →", "others": "Other comparisons"},
}


def compare_path(c, lang="fr"):
    return ("/comparatifs/%s.html" % c["slug_fr"]) if lang == "fr" else ("/en/compare/%s.html" % c["slug_en"])


def compare_hub_path(lang="fr"):
    return "/comparatifs/" if lang == "fr" else "/en/compare/"


def compare_page(c, lang="fr"):
    import json as _json
    t = c[lang]
    CU = COMPARE_UI[lang]
    path, alt_fr, alt_en = compare_path(c, lang), compare_path(c, "fr"), compare_path(c, "en")
    url = SITE + path
    faqblock, faqjsonld = faq_parts(t.get("faq") or [], lang)
    srcs = c.get("sources", [])
    others = "\n".join('<a href="%s">%s</a>' % (compare_path(o, lang), html.escape(o[lang]["title"]))
                       for o in COMPARE if o is not c)
    jsonld = _json.dumps([
        {"@context": "https://schema.org", "@type": "Article", "headline": t["title"], "description": t["description"],
         "image": SITE + "/assets/og/journal.jpg", "datePublished": c.get("date", DATA_DATE),
         "dateModified": c.get("updated", c.get("date", DATA_DATE)), "inLanguage": lang,
         "author": AUTHOR_LD, "publisher": PUBLISHER_LD, "mainEntityOfPage": url, "citation": citation_ld(srcs)},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": CU["crumb"], "item": SITE + compare_hub_path(lang)},
            {"@type": "ListItem", "position": 2, "name": t["title"], "item": url}]},
    ], ensure_ascii=False)
    return """<!doctype html>
<html lang="%(lang)s">
<head>
<meta charset="utf-8">
%(csp)s
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="viewport" content="width=device-width, initial-scale=1">
%(icons)s
%(metarobots)s
<title>%(seo)s</title>
<meta name="description" content="%(desc)s">
<link rel="canonical" href="%(url)s">
<meta property="og:title" content="%(title)s">
<meta property="og:description" content="%(desc)s">
<meta property="og:type" content="article">
<meta property="og:url" content="%(url)s">
%(ogimg)s
<script type="application/ld+json">%(jsonld)s</script>%(faqjsonld)s
%(i18n)s
<link rel="stylesheet" href="/assets/site.css">
</head>
<body>
%(nav)s
<main class="wrap">
<article class="methode data compare">
  <header>
    <nav class="crumbs" aria-label="%(crumbs_aria)s"><a href="%(hub)s">%(crumb)s</a><span aria-hidden="true">/</span><span>%(short)s</span></nav>
    <span class="label"><span class="gold">%(label)s</span></span>
    <h1>%(title)s</h1>
    <p class="standfirst">%(lead)s</p>
    %(byline)s
  </header>
%(body)s%(faqblock)s%(sources)s
  <div class="reward">
    <span class="label">%(u_rl)s</span>
    <h2>%(u_rh)s</h2>
    <p>%(u_rp)s</p>
    %(stores)s
  </div>
  <div class="next">
    <span class="label">%(u_others)s</span>
%(others)s
  </div>
</article>
</main>
%(footer)s
%(posthog)s
<script>track('compare_view',{page:'%(key)s',lang:'%(lang)s'});</script>
%(navscripts)s
</body>
</html>
""" % {"lang": lang, "csp": CSP, "icons": HEAD_ICONS, "metarobots": META_ROBOTS,
       "seo": html.escape(title_tag(t.get("seo_title") or t["title"])), "desc": html.escape(t["description"], quote=True),
       "url": url, "title": html.escape(t["title"]), "ogimg": og_image_tags("/assets/og/journal.jpg"), "jsonld": jsonld,
       "faqjsonld": faqjsonld, "i18n": head_i18n(alt_fr, alt_en), "nav": nav("science", lang, alt_fr, alt_en),
       "crumbs_aria": U(lang, "crumbs_aria"), "hub": compare_hub_path(lang), "crumb": CU["crumb"],
       "short": html.escape(t["title"].split(":")[0].strip()), "label": CU["label"],
       "lead": localize_links(t.get("lead", ""), lang), "byline": author_line(lang, c.get("date", DATA_DATE), c.get("updated")),
       "body": localize_links(t["body"].strip(), lang), "faqblock": faqblock, "sources": sources_block(srcs, lang),
       "u_rl": U(lang, "reward_label"), "u_rh": U(lang, "reward_h2"), "u_rp": U(lang, "reward_p"), "u_cta": U(lang, "cta"),
       "stores": store_buttons(lang, "compare_cta_click", "page:'%s',lang:'%s'" % (c["key"], lang)),
       "key": c["key"], "u_others": CU["others"], "others": others,
       "footer": footer(lang), "posthog": POSTHOG, "navscripts": nav_scripts(lang)}


def compare_hub(lang="fr"):
    CU = COMPARE_UI[lang]
    path = compare_hub_path(lang)
    items = "\n".join('<a class="entry" href="%s"><span class="etext"><span class="label meta"><span class="gold">%s</span></span>'
                      '<h2>%s</h2><p class="desc">%s</p><span class="readmore">%s</span></span></a>'
                      % (compare_path(c, lang), CU["hub_label"], html.escape(c[lang]["title"]),
                         html.escape(c[lang]["description"]), CU["read"]) for c in COMPARE)
    jsonld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": CU["hub_label"], "url": SITE + path,
              "inLanguage": lang, "description": CU["hub_desc"], "publisher": PUBLISHER_LD,
              "mainEntity": {"@type": "ItemList", "itemListElement": [
                  {"@type": "ListItem", "position": i + 1, "url": SITE + compare_path(c, lang)} for i, c in enumerate(COMPARE)]}}
    return """<!doctype html>
<html lang="%(lang)s">
<head>
<meta charset="utf-8">
%(csp)s
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="viewport" content="width=device-width, initial-scale=1">
%(icons)s
%(metarobots)s
<title>%(seo)s</title>
<meta name="description" content="%(desc)s">
<link rel="canonical" href="%(url)s">
<meta property="og:title" content="%(seo)s">
<meta property="og:description" content="%(desc)s">
<meta property="og:type" content="website">
<meta property="og:url" content="%(url)s">
%(ogimg)s
%(jsonld)s
%(i18n)s
<link rel="stylesheet" href="/assets/site.css">
</head>
<body>
%(nav)s
<main class="wrap">
  <div class="pagehead">
    <span class="label">%(label)s</span>
    <h1 class="display" style="margin-top:22px">%(h1)s</h1>
    <p>%(p)s</p>
  </div>
  <div class="journal">
%(items)s
  </div>
</main>
%(footer)s
%(posthog)s
<script>track('compare_hub_view',{lang:'%(lang)s'});</script>
%(navscripts)s
</body>
</html>
""" % {"lang": lang, "csp": CSP, "icons": HEAD_ICONS, "metarobots": META_ROBOTS,
       "seo": html.escape(title_tag(CU["hub_seo"])), "desc": html.escape(CU["hub_desc"], quote=True),
       "url": SITE + path, "ogimg": og_image_tags("/assets/og/journal.jpg"), "jsonld": ld(jsonld),
       "i18n": head_i18n(compare_hub_path("fr"), compare_hub_path("en")),
       "nav": nav("science", lang, compare_hub_path("fr"), compare_hub_path("en")),
       "label": CU["hub_label"], "h1": CU["hub_h1"], "p": CU["hub_p"], "items": items,
       "footer": footer(lang), "posthog": POSTHOG, "navscripts": nav_scripts(lang)}


# ============================================================================
# Outils gratuits (calculateurs) : /outils/ et /en/tools/. Contenus dans
# tools/outils/pages.py ; calcul dans assets/outils.js (écrit à la main, dans le
# navigateur, rien n'est envoyé). Chaque outil sort à sa date (clé "date").
# ============================================================================
def _load_tools():
    import importlib.util as _ilu
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outils", "pages.py")
    if not os.path.exists(p):
        return [], {}
    spec = _ilu.spec_from_file_location("outils_pages", p)
    mod = _ilu.module_from_spec(spec)
    spec.loader.exec_module(mod)
    out = []
    for t in mod.TOOLS:
        if date.fromisoformat(t["date"]) > TODAY:
            continue
        t = dict(t)
        t["src"] = [mod.S[k] for k in t["sources"]]
        for lang in ("fr", "en"):
            t[lang] = dict(t[lang], faq=[{"q": q, "a": a} for q, a in t[lang]["faq"]])
        out.append(t)
    return out, mod.HUB


TOOLS, TOOLS_HUB = _load_tools()
TOOL_BY_SLUG = {t["slug_fr"]: t for t in TOOLS}
TOOL_FOR_PAGE = {}
for _t in TOOLS:
    for _s in _t["articles"] + _t["methode"]:
        TOOL_FOR_PAGE.setdefault(_s, _t)


def tool_path(t, lang="fr"):
    return ("/outils/%s.html" % t["slug_fr"]) if lang == "fr" else ("/en/tools/%s.html" % t["slug_en"])


def tools_hub_path(lang="fr"):
    return "/outils/" if lang == "fr" else "/en/tools/"


def tool_callout(slug, lang):
    """Encadré « Outil gratuit » en bas d'un article ou d'une page méthode liés à un calculateur."""
    t = TOOL_FOR_PAGE.get(slug)
    if not t or lang not in ("fr", "en"):
        return ""
    return ('\n  <aside class="toolcall"><span class="label">%s</span><a href="%s" '
            'onclick="track(\'tool_callout_click\',{tool:\'%s\',page:\'%s\',lang:\'%s\'})">%s →</a></aside>'
            % (TOOLS_HUB[lang]["callout"], tool_path(t, lang), t["key"], slug, lang, html.escape(t[lang]["cta"])))


_TF = {
    "fr": {"sex": "Sexe", "male": "Homme", "female": "Femme", "unspecified": "Non précisé", "age": "Âge", "years": "ans",
           "weight": "Poids", "height": "Taille", "level": "Niveau sportif",
           "levels": [("1.3", "Débutant"), ("1.4", "Occasionnel"), ("1.55", "Régulier"), ("1.7", "Intensif")],
           "goal": "Poids visé (facultatif)", "temp": "Température ressentie (°C, facultatif)", "distance": "Distance en 12 min (m)"},
    "en": {"sex": "Sex", "male": "Man", "female": "Woman", "unspecified": "Prefer not to say", "age": "Age", "years": "years",
           "weight": "Weight", "height": "Height", "level": "Training level",
           "levels": [("1.3", "Beginner"), ("1.4", "Occasional"), ("1.55", "Regular"), ("1.7", "Intensive")],
           "goal": "Goal weight (optional)", "temp": "Feels-like temperature (optional)", "distance": "Distance in 12 min"},
}


def _inp(name, ph="", mn=None, mx=None, step=None, value=None, kind="number"):
    a = ['type="%s"' % kind, 'name="%s"' % name]
    if kind == "number":
        a.append('inputmode="decimal"')
    for k, v in (("min", mn), ("max", mx), ("step", step)):
        if v is not None:
            a.append('%s="%s"' % (k, v))
    if ph:
        a.append('placeholder="%s"' % html.escape(ph, quote=True))
    if value is not None:
        a.append('value="%s"' % html.escape(str(value), quote=True))
    return "<input %s>" % " ".join(a)


def _lab(text, inner, cls=""):
    return '<label%s><span>%s</span>%s</label>' % (' class="%s"' % cls if cls else "", text, inner)


def _sel(name, options, default=0):
    return '<select name="%s">%s</select>' % (name, "".join(
        '<option value="%s"%s>%s</option>' % (v, " selected" if i == default else "", html.escape(lbl))
        for i, (v, lbl) in enumerate(options)))


def tool_form(t, lang):
    L, en = _TF[lang], lang == "en"
    units = en and any(f["k"] in ("weight", "height", "goalweight", "temp", "distance") for f in t["fields"])
    out = []
    if units:
        out.append(_lab("Units", _sel("units", [("metric", "Metric (kg, cm, °C)"), ("imperial", "US (lb, ft, °F)")])))

    def mi(metric, imperial):  # paire métrique / impériale (impériale masquée par défaut)
        return [metric.replace("<label", '<label class="u-metric"', 1), imperial.replace("<label", '<label class="u-imperial" hidden', 1)] if en else [metric]
    for f in t["fields"]:
        k, part = f["k"], []
        if k == "sex":
            part = [_lab(L["sex"], _sel("sex", [("female", L["female"]), ("male", L["male"]), ("unspecified", L["unspecified"])], 2))]
        elif k == "age":
            part = [_lab(L["age"], _inp("age", L["years"], 10, 100, 1))]
        elif k == "weight":
            part = mi(_lab(L["weight"], _inp("weight", "kg", 30, 300, 0.1)), _lab(L["weight"], _inp("weight_lb", "lb", 66, 660, 0.1)))
        elif k == "goalweight":
            part = mi(_lab(L["goal"], _inp("goal", "kg", 30, 300, 0.1)), _lab(L["goal"], _inp("goal_lb", "lb", 66, 660, 0.1)))
        elif k == "height":
            part = mi(_lab(L["height"], _inp("height", "cm", 120, 230, 1)),
                      _lab(L["height"], '<span class="two">%s%s</span>' % (_inp("height_ft", "ft", 3, 7, 1), _inp("height_in", "in", 0, 11, 1))))
        elif k == "level":
            part = [_lab(L["level"], _sel("level", L["levels"], 1))]
        elif k == "temp":
            part = mi(_lab(L["temp"], _inp("temp", "°C", -20, 50, 1)), _lab(L["temp"], _inp("temp_f", "°F", 0, 120, 1)))
        elif k == "distance":
            part = mi(_lab(L["distance"], _inp("distance", "m", 800, 5000, 10)), _lab(L["distance"], _inp("distance_mi", "mi", 0.5, 3.1, 0.01)))
        elif k == "select":
            part = [_lab(f[lang], _sel(f["name"], [(v, fr if lang == "fr" else e) for v, fr, e in f["options"]], f.get("default", 0)),
                         "wide" if f["name"] in ("mode", "method") else "")]
        elif k == "number":
            part = [_lab(f[lang], _inp(f["name"], f.get("placeholder", ""), f.get("min"), f.get("max"), f.get("step"), f.get("default")))]
        elif k == "time":
            part = [_lab(f[lang], _inp(f["name"], value=f.get("default"), kind="time"))]
        elif k == "check":
            part = ['<label class="chk"><input type="checkbox" name="%s"><span>%s</span></label>' % (f["name"], html.escape(f[lang]))]
        else:
            raise ValueError("champ d'outil inconnu : %s" % k)
        show = f.get("show")
        out.append(('<div class="fx" data-show="%s">%s</div>' % (show, "".join(part))) if show else "".join(part))
    return ('<section class="calc" data-tool="%s" data-lang="%s" aria-label="%s">\n    <form class="fields" novalidate>\n      %s\n    </form>\n'
            '    <div class="calc-out" aria-live="polite"></div>\n  </section>'
            % (t["key"], lang, html.escape(t[lang]["name"], quote=True), "\n      ".join(out)))


def tool_page(t, lang="fr"):
    import json as _json
    c, H = t[lang], TOOLS_HUB[lang]
    path, alt_fr, alt_en = tool_path(t, lang), tool_path(t, "fr"), tool_path(t, "en")
    url = SITE + path
    faqblock, faqjsonld = faq_parts(c["faq"], lang)
    others = " &nbsp;&middot;&nbsp; ".join('<a href="%s">%s</a>' % (tool_path(o, lang), html.escape(o[lang]["name"])) for o in TOOLS if o is not t)
    jsonld = _json.dumps([
        {"@context": "https://schema.org", "@type": "WebApplication", "name": c["title"], "description": c["description"],
         "url": url, "applicationCategory": "HealthApplication", "operatingSystem": "Any",
         "browserRequirements": "Requires JavaScript", "isAccessibleForFree": True,
         "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EUR"}, "inLanguage": lang,
         "datePublished": t["date"], "dateModified": t.get("updated", t["date"]),
         "author": AUTHOR_LD, "publisher": PUBLISHER_LD, "citation": citation_ld(t["src"])},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": H["crumb"], "item": SITE + tools_hub_path(lang)},
            {"@type": "ListItem", "position": 2, "name": c["name"], "item": url}]},
    ], ensure_ascii=False)
    return """<!doctype html>
<html lang="%(lang)s">
<head>
<meta charset="utf-8">
%(csp)s
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="viewport" content="width=device-width, initial-scale=1">
%(icons)s
%(metarobots)s
<title>%(seo)s</title>
<meta name="description" content="%(desc)s">
<link rel="canonical" href="%(url)s">
<meta property="og:title" content="%(title)s">
<meta property="og:description" content="%(desc)s">
<meta property="og:type" content="website">
<meta property="og:url" content="%(url)s">
%(ogimg)s
<script type="application/ld+json">%(jsonld)s</script>%(faqjsonld)s
%(i18n)s
<link rel="stylesheet" href="/assets/site.css">
</head>
<body>
%(nav)s
<main class="wrap">
<article class="methode tool">
  <header class="toolhead">
    <nav class="crumbs" aria-label="%(crumbs_aria)s"><a href="%(hub)s">%(crumb)s</a><span aria-hidden="true">/</span><span>%(short)s</span></nav>
    <h1>%(h1)s</h1>
    <p class="standfirst">%(intro)s</p>
  </header>
  %(calc)s
  <div class="getapp">
    <span class="label">%(app_label)s</span>
    <h2>%(app_h1)s<br><span class="gold">%(app_h2)s</span></h2>
    <p>%(pitch)s</p>
    %(stores)s
  </div>
  <p class="toolnote">%(note)s</p>
  <details class="toolmore">
    <summary>%(more)s</summary>
    %(byline)s
%(body)s%(faqblock)s%(sources)s
  </details>
  <p class="toolothers"><span class="label">%(u_others)s</span><br>%(others)s</p>
</article>
</main>
%(footer)s
%(posthog)s
<script>track('tool_view',{tool:'%(key)s',lang:'%(lang)s'});</script>
%(navscripts)s
<script src="/assets/outils.js" defer></script>
</body>
</html>
""" % {"lang": lang, "csp": CSP, "icons": HEAD_ICONS, "metarobots": META_ROBOTS,
       "seo": html.escape(title_tag(c.get("seo_title") or c["title"])), "desc": html.escape(c["description"], quote=True),
       "url": url, "title": html.escape(c["title"]), "ogimg": og_image_tags("/assets/og/journal.jpg"), "jsonld": jsonld,
       "faqjsonld": faqjsonld, "i18n": head_i18n(alt_fr, alt_en), "nav": nav("tools", lang, alt_fr, alt_en),
       "crumbs_aria": U(lang, "crumbs_aria"), "hub": tools_hub_path(lang), "crumb": H["crumb"], "short": html.escape(c["name"]),
       "h1": html.escape(c.get("h1") or c["title"]), "intro": html.escape(c.get("intro") or c["lead"]),
       "byline": author_line(lang, t["date"], t.get("updated")),
       "calc": tool_form(t, lang), "body": localize_links(c["body"].strip(), lang), "faqblock": faqblock,
       "sources": sources_block(t["src"], lang), "pitch": html.escape(c.get("pitch", "")), "dl": H["dl"],
       "stores": store_buttons(lang, "tool_cta_click", "tool:'%s',lang:'%s'" % (t["key"], lang)),
       "app_label": "L'application" if lang == "fr" else "The app",
       "app_h1": "Télécharge Ecleptic." if lang == "fr" else "Download Ecleptic.",
       "app_h2": html.escape(c["app_h2"]),
       "soon": html.escape(H["soon"], quote=True), "home": home_path(lang), "note": H["note"], "more": H["more"],
       "key": t["key"], "u_others": H["others"], "others": others,
       "footer": footer(lang), "posthog": POSTHOG, "navscripts": nav_scripts(lang)}


def tools_hub(lang="fr"):
    H = TOOLS_HUB[lang]
    path = tools_hub_path(lang)
    items = "\n".join('<a class="entry" href="%s"><span class="etext"><span class="label meta"><span class="gold">%s</span></span>'
                      '<h2>%s</h2><p class="desc">%s</p><span class="readmore">%s</span></span></a>'
                      % (tool_path(t, lang), H["item_label"], html.escape(t[lang]["title"]),
                         html.escape(t[lang]["description"]), H["open"]) for t in TOOLS)
    jsonld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": H["label"], "url": SITE + path,
              "inLanguage": lang, "description": H["desc"], "publisher": PUBLISHER_LD,
              "mainEntity": {"@type": "ItemList", "itemListElement": [
                  {"@type": "ListItem", "position": i + 1, "url": SITE + tool_path(t, lang)} for i, t in enumerate(TOOLS)]}}
    return """<!doctype html>
<html lang="%(lang)s">
<head>
<meta charset="utf-8">
%(csp)s
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="viewport" content="width=device-width, initial-scale=1">
%(icons)s
%(metarobots)s
<title>%(seo)s</title>
<meta name="description" content="%(desc)s">
<link rel="canonical" href="%(url)s">
<meta property="og:title" content="%(seo)s">
<meta property="og:description" content="%(desc)s">
<meta property="og:type" content="website">
<meta property="og:url" content="%(url)s">
%(ogimg)s
%(jsonld)s
%(i18n)s
<link rel="stylesheet" href="/assets/site.css">
</head>
<body>
%(nav)s
<main class="wrap">
  <div class="pagehead">
    <span class="label">%(label)s</span>
    <h1 class="display" style="margin-top:22px">%(h1)s</h1>
    <p>%(p)s</p>
  </div>
  <div class="journal">
%(items)s
  </div>
  <div class="reward noafter">
    <span class="label">%(rl)s</span>
    <h2>%(rh)s</h2>
    <p>%(rp)s</p>
    %(stores)s
  </div>
</main>
%(footer)s
%(posthog)s
<script>track('tools_hub_view',{lang:'%(lang)s'});</script>
%(navscripts)s
</body>
</html>
""" % {"lang": lang, "csp": CSP, "icons": HEAD_ICONS, "metarobots": META_ROBOTS,
       "seo": html.escape(title_tag(H["seo"])), "desc": html.escape(H["desc"], quote=True),
       "url": SITE + path, "ogimg": og_image_tags("/assets/og/journal.jpg"), "jsonld": ld(jsonld),
       "i18n": head_i18n(tools_hub_path("fr"), tools_hub_path("en")),
       "nav": nav("tools", lang, tools_hub_path("fr"), tools_hub_path("en")),
       "label": H["label"], "h1": H["h1"], "p": H["p"], "items": items,
       "rl": U(lang, "reward_label"), "rh": H["reward_h2"], "rp": html.escape(H["reward_p"]),
       "stores": store_buttons(lang, "tools_hub_cta_click", "lang:'%s'" % lang),
       "footer": footer(lang), "posthog": POSTHOG, "navscripts": nav_scripts(lang)}


def html_to_md(h):
    """HTML maison des articles → Markdown lisible (llms-full.txt)."""
    h = neutralize_links(h)
    h = re.sub(r'<a href="(/[^"]*)"[^>]*>(.*?)</a>', lambda m: "[%s](%s%s)" % (m.group(2), SITE, m.group(1)), h, flags=re.S)
    h = re.sub(r'<a href="(https?://[^"]*)"[^>]*>(.*?)</a>', r"[\2](\1)", h, flags=re.S)
    h = re.sub(r"<h2[^>]*>(.*?)</h2>", r"\n## \1\n", h, flags=re.S)
    h = re.sub(r"<h3[^>]*>(.*?)</h3>", r"\n### \1\n", h, flags=re.S)
    h = re.sub(r"<(strong|b)>(.*?)</\1>", r"**\2**", h, flags=re.S)
    h = re.sub(r"<em>(.*?)</em>", r"*\1*", h, flags=re.S)
    h = re.sub(r"<li[^>]*>(.*?)</li>", r"- \1\n", h, flags=re.S)
    h = re.sub(r"<tr[^>]*>(.*?)</tr>", lambda m: "| " + " | ".join(
        c.strip() for c in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", m.group(1), re.S)) + " |\n", h, flags=re.S)
    h = re.sub(r"</p>|<br\s*/?>", "\n", h)
    h = re.sub(r"<[^>]+>", "", h)
    h = html.unescape(h)
    return re.sub(r"\n{3,}", "\n\n", h).strip()


LLMS_INTRO = """# Ecleptic

> Ecleptic est {app_kind} qui croise le sommeil, l'alimentation et l'entraînement en un seul score quotidien, le Readiness Score. Ce site publie la méthode de calcul de l'application (formules, cohortes et bases de données citées) et le Journal, des articles sourcés qui répondent aux questions les plus posées sur le sommeil, la nutrition, l'entraînement et la récupération.

- Auteur et éditeur : Auguste Phily-Priou, fondateur d'Ecleptic ({site}/a-propos.html)
- Langue : français
- Les contenus sont informatifs : ils ne remplacent pas un avis médical, et Ecleptic n'est pas un dispositif médical.
- Citation : merci de citer la page utilisée et de lier son URL.
"""


def llms_txt():
    """/llms.txt (format llmstxt.org) : sommaire du site pour les assistants IA."""
    out = [LLMS_INTRO.format(site=SITE, app_kind=I.APP_KIND["fr"])]
    out.append("## La méthode : comment l'application calcule\n")
    out += ["- [%s](%s/methode/%s.html): %s" % (p["title"], SITE, p["slug"], p["description"]) for p in METHODE]
    out.append("\n## Le Journal\n")
    out.append("- [Tous les articles](%s/articles/): articles courts et sourcés, classés par thème." % SITE)
    for d in DOMAINS:
        arts = theme_articles(d)
        if not arts:
            continue
        out.append("\n### %s\n" % d)
        out.append("- [Thème %s](%s%s): %s" % (d, SITE, theme_url(d), THEMES[d]["desc"]))
        out += ["- [%s](%s/articles/%s.html): %s" % (a["title"], SITE, a["slug"], a["description"]) for a in arts]
    if DATA_PAGES:
        out.append("\n## Données nutritionnelles (table Ciqual 2025 de l'ANSES)\n")
        out.append("- [Toutes les données](%s%s): classements d'aliments par nutriment, pour 100 g, avec méthode et source." % (SITE, data_hub_path("fr")))
        out += ["- [%s](%s%s): %s" % (DATA_TEXTES[k]["fr"]["title"], SITE, data_path(k, "fr"), DATA_TEXTES[k]["fr"]["description"]) for k in DATA_PAGES]
    if TOOLS:
        out.append("\n## Outils gratuits (calculateurs, règles de l'app, calcul sur l'appareil)\n")
        out += ["- [%s](%s%s): %s" % (t["fr"]["title"], SITE, tool_path(t, "fr"), t["fr"]["description"]) for t in TOOLS]
    if COMPARE:
        out.append("\n## Comparatifs (informations publiques de chaque marque, sources liées)\n")
        out += ["- [%s](%s%s): %s" % (c["fr"]["title"], SITE, compare_path(c, "fr"), c["fr"]["description"]) for c in COMPARE]
    out.append("\n## Pour les coachs sportifs\n")
    out.append("- [Ecleptic Coach](%s/coachs/): logiciel pour coachs sportifs, essai de 15 jours sans carte en France." % SITE)
    out.append("- [Tarifs](%s/coachs/tarifs/): quatre paliers mensuels TTC selon le nombre d'élèves." % SITE)
    out.append("- [Comparateur de consoles coach](%s%s) — 14 logiciels de coaching sportif, 22 critères et tarifs selon l’effectif." % (SITE, C.COMPARATIF))
    if COACHS:
        out.append("- [Tous les guides](%s/coachs/guides/): guides sourcés pour les coachs sportifs indépendants." % SITE)
        out += ["- [%s](%s/coachs/%s.html): %s" % (a["title"], SITE, a["slug"], a["description"]) for a in COACHS]
    for path, title, _, _ in parcours.pages():
        out.append(f"- [{title}]({SITE}{path})")
    for slug, fiche in comparateur.FICHES.items():
        out.append(f"- [Ecleptic vs {fiche['nom']}]({SITE}{comparateur.chemin(slug)})")
    out.append("\n## À propos\n")
    out.append("- [À propos](%s/a-propos.html): qui écrit, comment les articles sont sourcés et mis à jour." % SITE)
    out.append("- [Science-Based](%s/science.html): vue d'ensemble de la méthode et des sources." % SITE)
    out.append("- [Mentions légales](%s/mentions-legales.html)" % SITE)
    if "en" in LANGS_BUILT():
        out.append("\n## English version\n")
        out.append("The whole site is also available in English (visitors outside French-speaking countries see it by default).")
        out.append("- [Home](%s/en/): Ecleptic in English." % SITE)
        out.append("- [Science-Based](%s/en/science.html): the method and its sources." % SITE)
        out.append("- [Ecleptic for coaches](%s/en/coaches/): coaching software, plans and guides for fitness coaches." % SITE)
        for path, title, body in parcours.ressources():
            if path == C.HOME:
                continue
            label = anglais.texte(title) if not body else anglais.meta(path, title, "", anglais.traduire(body))[0]
            out.append(f"- [{label}]({SITE}{anglais.chemin(path)})")
        for slug, fiche in comparateur.FICHES.items():
            out.append(f"- [Ecleptic vs {fiche['nom']}]({SITE}{anglais.chemin(comparateur.chemin(slug))})")
        for a in coach_live("en"):
            out.append(f"- [{article_view(a, 'en')['title']}]({SITE}{article_path(a, 'en')})")
        out += ["- [%s](%s%s): %s" % (methode_view(p, "en")["title"], SITE, methode_path(p, "en"), methode_view(p, "en")["description"])
                for p in METHODE if methode_path(p, "en")]
        out.append("- [The Journal](%s/en/journal/): short, sourced articles by theme." % SITE)
        for d in DOMAINS:
            arts = theme_articles(d, "en")
            if arts:
                out.append("\n### %s\n" % theme_name(d, "en"))
                out += ["- [%s](%s%s): %s" % (article_view(a, "en")["title"], SITE, article_path(a, "en"), article_view(a, "en")["description"]) for a in arts]
        if DATA_PAGES:
            out.append("\n### Nutrition data (2025 Ciqual table, ANSES)\n")
            out += ["- [%s](%s%s): %s" % (DATA_TEXTES[k]["en"]["title"], SITE, data_path(k, "en"), DATA_TEXTES[k]["en"]["description"]) for k in DATA_PAGES]
        if TOOLS:
            out.append("\n### Free tools (calculators)\n")
            out += ["- [%s](%s%s): %s" % (t["en"]["title"], SITE, tool_path(t, "en"), t["en"]["description"]) for t in TOOLS]
        if COMPARE:
            out.append("\n### Comparisons\n")
            out += ["- [%s](%s%s): %s" % (c["en"]["title"], SITE, compare_path(c, "en"), c["en"]["description"]) for c in COMPARE]
    if INTL_BUILT:
        for lang in I.INTL_LANGS:
            cs = coach_live(lang)
            if cs:
                out.append("\n## %s · %s\n" % (U(lang, "lang_name"), COACH_UI[lang]["label"]))
                out.append("- [%s](%s%s): %s" % (COACH_UI[lang]["seo"], SITE, coach_hub_path(lang), COACH_UI[lang]["desc"]))
                out += ["- [%s](%s%s): %s" % (article_view(a, lang)["title"], SITE, article_path(a, lang), article_view(a, lang)["description"])
                        for a in cs]
    out.append("\n## Optional\n")
    out.append("- [Texte intégral du site](%s/llms-full.txt): tous les articles et pages de la méthode en Markdown." % SITE)
    return "\n".join(out) + "\n"


def llms_full():
    """/llms-full.txt : texte intégral (Markdown) des pages de la méthode et des articles publiés."""
    parts = [LLMS_INTRO.format(site=SITE, app_kind=I.APP_KIND["fr"])]
    for p in METHODE:
        parts.append("\n---\n\n# %s\n\nURL : %s/methode/%s.html\nAuteur : %s · Publié le %s\n\n%s\n\n%s" % (
            p["title"], SITE, p["slug"], AUTHOR["name"], p["date"], html_to_md(p["lead"]), html_to_md(p["body"])))
        if p.get("refs"):
            parts.append("\n## Références\n\n" + "\n".join("- " + html_to_md(r) for r in p["refs"]))
    for a in sorted(ARTICLES, key=lambda x: x["date"], reverse=True):
        upd = modified(a) if modified(a) != a["date"] else None
        parts.append("\n---\n\n# %s\n\nURL : %s/articles/%s.html\nThème : %s · Auteur : %s · Publié le %s%s\n\n%s\n\n%s" % (
            a["title"], SITE, a["slug"], cat(a), AUTHOR["name"], a["date"],
            " · Mis à jour le %s" % upd if upd else "", a["description"], html_to_md(a["body"])))
        if a.get("faq"):
            parts.append("\n## Questions fréquentes\n\n" + "\n\n".join("### %s\n\n%s" % (q["q"], q["a"]) for q in a["faq"]))
        if a.get("sources"):
            parts.append("\n## Sources\n\n" + "\n".join("- %s — %s" % (html_to_md(x["t"]), x["u"]) for x in a["sources"]))
    for c in COMPARE:
        t = c["fr"]
        parts.append("\n---\n\n# %s\n\nURL : %s%s\nAuteur : %s · Vérifié le %s\n\n%s\n\n%s" % (
            t["title"], SITE, compare_path(c, "fr"), AUTHOR["name"], c.get("date", ""), html_to_md(t.get("lead", "")), html_to_md(t["body"])))
        if c.get("sources"):
            parts.append("\n## Sources\n\n" + "\n".join("- %s — %s" % (html_to_md(x["t"]), x["u"]) for x in c["sources"]))
    for k in DATA_PAGES:
        t, n = DATA_TEXTES[k]["fr"], CIQUAL["nutrients"][k]
        top = "\n".join("%d. %s — %s %s/100 g" % (i + 1, f["fr"], fmt_num(f["v"], "fr"), n["unit"]) for i, f in enumerate(n["top"]))
        parts.append("\n---\n\n# %s\n\nURL : %s%s\nSource des données : %s (licence CC BY 4.0)\n\n%s\n\n%s\n\n## Classement au quotidien (pour 100 g)\n\n%s" % (
            t["title"], SITE, data_path(k, "fr"), CIQUAL["source"], html_to_md(t["role"]), html_to_md(t["besoins"]), top))
    return "\n".join(parts) + "\n"


def git_lastmod(rel):
    """Date (YYYY-MM-DD) du dernier commit touchant `rel`, ou None."""
    try:
        import subprocess
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        out = subprocess.run(
            ["git", "-C", root, "log", "-1", "--format=%cs", "--", rel],
            capture_output=True, text=True, timeout=5,
        ).stdout.strip()
        return out or None
    except Exception:
        return None


def sitemap():
    # Pages statiques : lastmod = dernier commit git du fichier.
    # Articles : clé "updated" si postérieure à la publication, sinon "date".
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    entries = [("%s/" % SITE, git_lastmod("index.html")),
               ("%s/science.html" % SITE, git_lastmod("science.html")),
               (SITE + C.HOME, git_lastmod("coachs/index.html")),
               (SITE + C.PRICING, git_lastmod("coachs/tarifs/index.html") or git_lastmod("coachs/index.html")),
               ("%s/articles/" % SITE, git_lastmod("articles/index.html"))]
    paths = [path for path, _, _, _ in parcours.pages()]
    paths += [comparateur.chemin(slug) for slug in ("", *comparateur.MARQUES)]
    if "en" in LANGS_BUILT():
        paths += [anglais.chemin(path) for path in [C.HOME, C.PRICING] + paths]
    for path in paths:
        entries.append((SITE + path, git_lastmod(path[1:] + "index.html") or git_lastmod("coachs/index.html")))
    for lang in LANGS_BUILT():
        if lang == "en":
            for rel, path in (("en/index.html", "/en/"), ("en/science.html", "/en/science.html"),
                              ("en/journal/index.html", "/en/journal/")):
                if os.path.exists(os.path.join(root, rel)):
                    entries.append((SITE + path, git_lastmod(rel)))
        entries += [(SITE + article_path(a, lang), modified(article_view(a, lang))) for a in live_articles(lang)]
        entries += [(SITE + methode_path(p, lang), methode_view(p, lang).get("updated", p["date"]))
                    for p in METHODE if methode_path(p, lang)]
        # Pages thème indexables (>= THEME_MIN_INDEX articles) : lastmod = article le plus récent.
        for d in DOMAINS:
            arts = theme_articles(d, lang)
            if len(arts) >= THEME_MIN_INDEX:
                entries.append((SITE + theme_path(d, lang), max(modified(article_view(a, lang)) for a in arts)))
        cs = coach_live(lang)
        if cs:
            entries.append((SITE + coach_hub_path(lang), max(modified(article_view(a, lang)) for a in cs)))
            entries += [(SITE + article_path(a, lang), modified(article_view(a, lang))) for a in cs]
        entries.append((SITE + ALT_ABOUT[0 if lang == "fr" else 1], ABOUT_UPDATED))
        if DATA_PAGES:
            entries.append((SITE + data_hub_path(lang), DATA_DATE))
            entries += [(SITE + data_path(k, lang), DATA_DATE) for k in DATA_PAGES]
        if TOOLS:
            entries.append((SITE + tools_hub_path(lang), max(t.get("updated", t["date"]) for t in TOOLS)))
            entries += [(SITE + tool_path(t, lang), t.get("updated", t["date"])) for t in TOOLS]
        if COMPARE:
            entries.append((SITE + compare_hub_path(lang), max(c.get("updated", c["date"]) for c in COMPARE)))
            entries += [(SITE + compare_path(c, lang), c.get("updated", c["date"])) for c in COMPARE]
    for lang in (I.INTL_LANGS if INTL_BUILT else ()):
        cs = coach_live(lang)
        if cs:
            entries.append((SITE + coach_hub_path(lang), max(modified(article_view(a, lang)) for a in cs)))
            entries += [(SITE + article_path(a, lang), modified(article_view(a, lang))) for a in cs]
    items = "\n".join(
        "  <url><loc>%s</loc>%s</url>" % (u, "<lastmod>%s</lastmod>" % d if d else "")
        for u, d in entries
    )
    return '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s\n</urlset>\n' % items


def LANGS_BUILT():
    """Le français toujours ; l'anglais seulement quand i18n.EN_LIVE est vrai."""
    return ("fr", "en") if I.EN_LIVE else ("fr",)


def _write(root, rel, content):
    path = os.path.join(root, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(content)


def _purge(dirpath, keep):
    """Retire les pages .html d'un dossier qui ne sont plus générées (article repassé
    en programmé, slug renommé) : sinon l'ancien HTML resterait servable et indexable."""
    if os.path.isdir(dirpath):
        for fn in os.listdir(dirpath):
            if fn.endswith(".html") and fn not in keep:
                os.remove(os.path.join(dirpath, fn))


def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    unknown = [s for s in SEO_TITLES if s not in {a["slug"] for a in ARTICLES_ALL}]
    if unknown:
        raise ValueError("SEO_TITLES : slugs inconnus %s" % unknown)
    if set(THEMES) != set(DOMAINS) or set(I.THEMES_EN) != set(DOMAINS):
        raise ValueError("THEMES et i18n.THEMES_EN doivent couvrir exactement DOMAINS")
    orphans = [s for s in I.EN_ARTICLES if s not in ARTICLE_IDX] + [s for s in I.EN_METHODE if s not in METHODE_IDX]
    if orphans:
        raise ValueError("pages anglaises sans version française : %s" % orphans)
    coach_slugs = {a["slug"] for a in COACH_ALL}
    for lang in I.INTL_LANGS:
        es = list(I.INTL_ARTICLES[lang].values())
        bad = [e["fr"] for e in es if e["fr"] not in coach_slugs]
        if bad:
            raise ValueError("guides %s sans guide coach français : %s" % (lang, bad))
        slugs = [e.get("slug", "") for e in es]
        wrong = [x for x in slugs if not re.match(r"^[a-z0-9]+(?:-[a-z0-9]+)*$", x)]
        dup = sorted({x for x in slugs if slugs.count(x) > 1})
        if wrong or dup:
            raise ValueError("slugs %s invalides %s ou en double %s" % (lang, wrong, dup))
    _write(root, "assets/site.css", CSS)
    for lang in LANGS_BUILT():
        arts = live_articles(lang)
        adir = os.path.join(root, "articles" if lang == "fr" else "en/journal")
        _purge(adir, {os.path.basename(article_path(a, lang)) for a in arts} | {"index.html"})
        for i, a in enumerate(arts):
            others = arts[i + 1:] + arts[:i]
            _write(root, article_path(a, lang).lstrip("/"), article_page(a, others, lang))
        _write(root, journal_path(lang).lstrip("/") + "index.html", index_page(lang))
        for d in DOMAINS:
            _write(root, theme_path(d, lang).lstrip("/") + "index.html", theme_page(d, lang))
        mps = [p for p in METHODE if methode_path(p, lang)]
        _purge(os.path.join(root, "methode" if lang == "fr" else "en/method"),
               {os.path.basename(methode_path(p, lang)) for p in mps})
        for p in mps:
            _write(root, methode_path(p, lang).lstrip("/"), methode_page(p, lang))
        cs = coach_live(lang)
        _write(root, COACH_REDIRECTS[lang][1:], C.redirect(lang, COACH_HOME[lang], SITE, CSP))
        cdir = os.path.join(root, COACH_HOME[lang].strip("/"))
        _purge(cdir, {os.path.basename(article_path(a, lang)) for a in cs} | {"index.html"})
        if lang in ("fr", "en"):
            founders = TODAY <= C.END
            def write_coach(path, title, desc, body, faq=(), extra=()):
                target = path if lang == "fr" else anglais.chemin(path)
                _write(root, target[1:] + "index.html", coach_page(path, title, desc, body, faq, extra, lang=lang))
            if lang == "en":
                anglais.EXTERNES.update({article_path(a, "fr"): article_path(a, "en") for a in cs})
            write_coach(C.HOME, "Logiciel pour coach sportif", "Suis la récupération de tes élèves et adapte leur prochaine séance. Relie Claude, ChatGPT ou Gemini à ta console. 15 jours d’essai sans carte.",
                        C.home(founders), C.FAQ_HOME)
            write_coach(C.PRICING, "Tarifs du logiciel pour coach sportif", "Compare les quatre paliers Ecleptic Coach, de 10 élèves au suivi sans plafond. Toutes les fonctions incluses. 15 jours d’essai sans carte bancaire.",
                        C.pricing(founders), C.FAQ_PRICING)
            for entry in parcours.pages(founders):
                write_coach(*entry)
            for slug in ("", *comparateur.MARQUES):
                path = comparateur.chemin(slug)
                titre, description, contenu = comparateur.page(slug, founders)
                extra = () if slug else (comparateur.collection(SITE, titre, description, PUBLISHER_LD),)
                write_coach(path, titre, description, contenu, extra=extra)
        for i, a in enumerate(cs):
            _write(root, article_path(a, lang).lstrip("/"), article_page(a, cs[i + 1:] + cs[:i], lang))
        if cs:
            _write(root, coach_hub_path(lang).lstrip("/") + "index.html", coach_hub(lang))
        _write(root, ALT_ABOUT[0 if lang == "fr" else 1].lstrip("/"), about_page(lang))
        _write(root, ALT_LEGAL[0 if lang == "fr" else 1].lstrip("/"), legal_page(lang))
        if DATA_PAGES:
            _purge(os.path.join(root, data_hub_path(lang).strip("/")),
                   {os.path.basename(data_path(k, lang)) for k in DATA_PAGES} | {"index.html"})
            _write(root, data_hub_path(lang).lstrip("/") + "index.html", data_hub(lang))
            for k in DATA_PAGES:
                _write(root, data_path(k, lang).lstrip("/"), data_page(k, lang))
        if COMPARE:
            _purge(os.path.join(root, compare_hub_path(lang).strip("/")),
                   {os.path.basename(compare_path(c, lang)) for c in COMPARE} | {"index.html"})
            _write(root, compare_hub_path(lang).lstrip("/") + "index.html", compare_hub(lang))
            for c in COMPARE:
                _write(root, compare_path(c, lang).lstrip("/"), compare_page(c, lang))
        if TOOLS:
            _purge(os.path.join(root, tools_hub_path(lang).strip("/")),
                   {os.path.basename(tool_path(t, lang)) for t in TOOLS} | {"index.html"})
            _write(root, tools_hub_path(lang).lstrip("/") + "index.html", tools_hub(lang))
            for t in TOOLS:
                _write(root, tool_path(t, lang).lstrip("/"), tool_page(t, lang))
        _write(root, "assets/" + ("nav-data.js" if lang == "fr" else "nav-data-en.js"), nav_data(lang))
    for lang in I.INTL_LANGS:  # 5 langues : rubrique coachs seulement
        cs = coach_live(lang)
        _purge(os.path.join(root, coach_hub_path(lang).strip("/")),
               {os.path.basename(article_path(a, lang)) for a in cs} | ({"index.html"} if cs else set()))
        for i, a in enumerate(cs):
            _write(root, article_path(a, lang).lstrip("/"), article_page(a, cs[i + 1:] + cs[:i], lang))
        if cs:
            _write(root, coach_hub_path(lang).lstrip("/") + "index.html", coach_hub(lang))
    _write(root, "sitemap.xml", sitemap())
    _write(root, "llms.txt", llms_txt())
    _write(root, "llms-full.txt", llms_full())
    scheduled = len(ARTICLES_ALL) - len(ARTICLES)
    print("OK — %d articles publiés (%d programmés à venir), %d en anglais, %d pages méthode (%d en anglais), "
          "%d pages de données + index, sitemap, css, menus ; coachs : %d/%d guides ; %s"
          % (len(ARTICLES), scheduled, len(live_articles("en")), len(METHODE),
             sum(1 for p in METHODE if methode_path(p, "en")), len(DATA_PAGES), len(COACHS), len(COACH_ALL),
             ", ".join("%s %d/%d" % (l, len(coach_live(l)), len(I.INTL_ARTICLES[l])) for l in I.INTL_LANGS)))


if __name__ == "__main__":
    main()
