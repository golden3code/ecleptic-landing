"""Index interactif des fonctions du site Coach."""
import html
import math
from pathlib import Path

import anglais_coachs as anglais
import parcours_coachs as parcours
import site_coachs as C


# Dans le sens horaire à partir de Programmes. Les noms courts sont ceux du téléphone.
ORBITES = (
    ("programmes", "honey", "Programmes", "Programs"),
    ("nutrition", "copper", "Nutrition", "Nutrition"),
    ("suivi", "ivory", "Suivi", "Tracking"),
    ("agenda", "amber", "Agenda", "Calendar"),
    ("messagerie", "copper", "Messages", "Messages"),
    ("paiements", "ivory", "Paiements", "Payments"),
    ("bilans", "amber", "Bilans", "Check-ins"),
    ("page-publique", "honey", "Ton site", "Your site"),
    ("sport-map", "ivory", "Sport Map", "Sport Map"),
    ("appli", "amber", "Appli", "App"),
    ("equipe", "honey", "Équipe", "Teams"),
    ("integrations", "copper", "Intégrations", "Integrations"),
)

# Les quatre dernières fonctions complètent les pictogrammes de l'accueil.
PICTOS = {
    "appli": "M8 2.5h8q2 0 2 2v15q0 2-2 2H8q-2 0-2-2v-15q0-2 2-2M11 18.5h2M10.5 5h3",
    "equipe": "M2 19v-1a5 5 0 0 1 5-5h3a5 5 0 0 1 5 5v1M12 7a3.5 3.5 0 1 1-7 0 3.5 3.5 0 0 1 7 0M16 4a3.5 3.5 0 0 1 0 6.7M17 13.5A5 5 0 0 1 22 18v1",
    "integrations": "M10 14a5 5 0 0 0 7 0l3-3a5 5 0 0 0-7-7l-2 2M14 10a5 5 0 0 0-7 0l-3 3a5 5 0 0 0 7 7l2-2",
    "sport-map": C.PICTOS["lieu"],
}


def icone(slug):
    dessin = PICTOS[slug] if slug in PICTOS else C.PICTOS[slug]
    return ('<svg aria-hidden="true" class="glyph picto-fonction" viewBox="-5 -5 34 34">'
            f'<path id="dessin-{slug}" d="{dessin}"/><use href="#dessin-{slug}"/></svg>')


def positions(i):
    """Position finale sur le cercle, avant étirement horizontal sur ordinateur."""
    angle = math.tau * i / len(ORBITES) - math.pi / 2
    x = 50 + 40.4 * math.cos(angle)
    y = 50 + 40.4 * math.sin(angle)
    # Les noms partent de Programmes et avancent vers la gauche, à rebours de la liste.
    rang = (-i) % len(ORBITES)
    return f"--x:{x:.4f}%;--y:{y:.4f}%;--rang:{rang};"


TITRES = {
    "fr": ("Nos", "fonctions", "Les douze fonctions", "Ouvrir la fiche"),
    "en": ("Our", "features", "The twelve features", "Open feature page for"),
    "es": ("Nuestras", "funciones", "Las doce funciones", "Ver función"),
    "de": ("Unsere", "Funktionen", "Die zwölf Funktionen", "Funktion öffnen"),
    "it": ("Le nostre", "funzioni", "Le dodici funzioni", "Apri la scheda"),
    "nl": ("Onze", "functies", "De twaalf functies", "Bekijk functie"),
    "pt": ("Nossos", "recursos", "Os doze recursos", "Ver recurso"),
}
COURTS = {
    "es": ("Planes", "Nutrición", "Progreso", "Agenda", "Mensajes", "Pagos", "Revisión", "Tu web", "Sport Map", "App", "Equipo", "Conexiones"),
    "de": ("Pläne", "Ernährung", "Betreuung", "Termine", "Chat", "Zahlungen", "Check-ins", "Website", "Sport Map", "App", "Team", "Dienste"),
    "it": ("Schede", "Nutrizione", "Progressi", "Agenda", "Messaggi", "Pagamenti", "Verifiche", "Sito", "Sport Map", "App", "Team", "Integrazioni"),
    "nl": ("Schema’s", "Voeding", "Volgen", "Agenda", "Berichten", "Betalen", "Evaluatie", "Je site", "Sport Map", "App", "Team", "Koppelingen"),
    "pt": ("Treinos", "Nutrição", "Evolução", "Agenda", "Mensagens", "Cobrança", "Avaliações", "Seu site", "Sport Map", "App", "Equipe", "Integrações"),
}


def index(lang):
    titre = TITRES[lang]
    groupe, ouvrir = titre[2:]
    mobile = ("Ecleptic", "features") if lang == "en" else (titre[1].capitalize(), "Ecleptic")
    ciel = (Path(__file__).parent / "coachs/etoiles.svg").read_text(encoding="utf-8")
    liens = []
    for i, (slug, ton, court_fr, court_en) in enumerate(ORBITES):
        chemin = parcours.F + slug + "/"
        nom = parcours.FONCTIONS[slug][0]
        chemin = anglais.chemin(chemin, lang)
        nom = html.escape(anglais.libelle(C.libelle_fonction(slug, nom), lang))
        court = COURTS[lang][i] if lang in COURTS else (court_en if lang == "en" else court_fr)
        # La troisième position est proche du bord. Le lecteur d'écran garde le nom complet.
        long = court if slug == "suivi" and lang in ("de", "pt") else nom
        selection = ""
        if slug == "suivi":
            selection = ' class="choisie"'
            depart, libelle = chemin, nom
        liens.append(f'<li class="{ton}" style="{positions(i)}"><a{selection} data-fonction="{slug}" '
                     f'aria-label="{nom}" href="{chemin}">{icone(slug)}'
                     f'<span class="nom"><span class="long">{long}</span>'
                     f'<span class="court">{court}</span></span></a></li>')
    points = "\n".join(liens)
    return f"""<div class="fonctions">
<h1><span class="titre-large"><span>{titre[0]}</span> <span>{titre[1]}</span></span>
<span class="titre-mobile"><span>{mobile[0]}</span> <span>{mobile[1]}</span></span></h1>
<div class="espace"><div class="ciel">
{ciel}<div class="astre"><div class="cristal">
<a class="loupe" href="{depart}" aria-label="{ouvrir} {libelle}" data-ouvrir="{ouvrir}">
<span class="fond" style="background-image:url(/assets/coachs/captures/suivi.webp)"></span>
<canvas aria-hidden="true"></canvas><canvas aria-hidden="true"></canvas>
<span class="verre"></span><span class="lueur"></span><span class="reflet"></span>
</a></div></div>
<ul aria-label="{groupe}">
{points}
</ul></div></div></div>"""
