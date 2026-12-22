"""Index interactif des fonctions, commun aux deux langues du site Coach."""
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


def icone(slug, ton):
    if slug not in PICTOS:
        return C.cube(slug, ton)
    return (f'<span aria-hidden="true" class="cube lift {ton}">'
            f'<svg class="glyph" viewBox="0 0 24 24"><path d="{PICTOS[slug]}"/></svg></span>')


def positions(i):
    """Coordonnées finales et trois points de passage de la spirale d'entrée."""
    style = []
    for numero, fraction in (("", 1), (1, .22), (2, .48), (3, .74)):
        angle = math.tau * i / len(ORBITES) - math.pi / 2 - 1.5 * math.pi * (1 - fraction)
        x = 50 + 40.4 * fraction * math.cos(angle)
        y = 50 + 40.4 * fraction * math.sin(angle)
        style.append(f"--x{numero}:{x:.4f}%;--y{numero}:{y:.4f}%;")
    return "".join(style)


def index(lang):
    en = lang == "en"
    titre = ("Our", "features") if en else ("Nos", "fonctions")
    mobile = ("Ecleptic", "features") if en else ("Fonctions", "Ecleptic")
    groupe = "The twelve features" if en else "Les douze fonctions"
    ouvrir = "Open feature page for" if en else "Ouvrir la fiche"
    ciel = (Path(__file__).parent / "coachs/etoiles.svg").read_text(encoding="utf-8")
    liens = []
    for i, (slug, ton, court_fr, court_en) in enumerate(ORBITES):
        chemin = parcours.F + slug + "/"
        nom = parcours.FONCTIONS[slug][0]
        if en:
            chemin = anglais.chemin(chemin)
            nom = anglais.TEXTES.get(nom, nom)
        if slug == "page-publique":
            nom = "Your website" if en else "Ton site web"
        nom = html.escape(nom)
        court = court_en if en else court_fr
        selection = ""
        if slug == "suivi":
            selection = ' class="choisie"'
            depart, libelle = chemin, nom
        liens.append(f'<li style="{positions(i)}"><a{selection} data-fonction="{slug}" '
                     f'aria-label="{nom}" href="{chemin}">{icone(slug, ton)}'
                     f'<span class="nom"><span class="long">{nom}</span>'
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
