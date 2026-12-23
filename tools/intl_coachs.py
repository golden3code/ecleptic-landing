"""Adresses et textes des cinq autres versions du site Ecleptic Coach."""
import json
from pathlib import Path
from functools import lru_cache

import i18n as I
import site_coachs as C


# Les listes de guides et les articles gardent leurs adresses historiques.
SEGMENTS = {
    "fonctionnalites": ("funciones", "funktionen", "funzioni", "functies", "funcionalidades"),
    "programmes": ("programas", "trainingsplaene", "programmi", "trainingsschemas", "programas"),
    "nutrition": ("nutricion", "ernaehrung", "nutrizione", "voeding", "nutricao"),
    "suivi": ("seguimiento", "betreuung", "monitoraggio", "voortgang", "acompanhamento"),
    "agenda": ("reservas", "termine", "prenotazioni", "boekingen", "agendamentos"),
    "messagerie": ("mensajes", "nachrichten", "messaggi", "berichten", "mensagens"),
    "paiements": ("pagos", "zahlungen", "pagamenti", "betalingen", "pagamentos"),
    "bilans": ("evaluaciones", "check-ins", "valutazioni", "evaluaties", "avaliacoes"),
    "page-publique": ("pagina-publica", "webseite", "pagina-pubblica", "website", "pagina-publica"),
    "appli": ("app", "kunden-app", "app", "klantenapp", "app"),
    "equipe": ("equipo", "team", "team", "team", "equipe"),
    "integrations": ("integraciones", "integrationen", "integrazioni", "integraties", "integracoes"),
    "ia": ("ia", "ki", "ia", "ai", "ia"),
    "tarifs": ("precios", "preise", "prezzi", "prijzen", "precos"),
    "comparatifs": ("comparativa", "vergleich", "confronto", "vergelijken", "comparativo"),
    "pour": ("para", "fuer", "per", "voor", "para"),
    "independants": ("autonomos", "selbststaendige", "liberi-professionisti", "zelfstandigen", "autonomos"),
    "en-ligne": ("entrenadores-online", "online-coaches", "coach-online", "online-coaches", "personal-online"),
    "salles-et-studios": ("gimnasios", "fitnessstudios", "palestre", "sportscholen", "academias"),
    "preparation-physique": ("preparacion-fisica", "athletiktrainer", "preparazione-atletica", "conditietrainers", "preparacao-fisica"),
    "ecoles": ("escuelas", "schulen", "scuole", "opleidingen", "escolas"),
    "nouveautes": ("novedades", "neuigkeiten", "novita", "nieuws", "novidades"),
    "outils": ("herramientas", "rechner", "strumenti", "rekentools", "ferramentas"),
    "revenus": ("ingresos", "einkommen", "reddito", "inkomen", "renda"),
    "tarif-horaire": ("tarifa-por-hora", "stundensatz", "tariffa-oraria", "uurtarief", "valor-hora"),
    "seuils-tva-urssaf": ("iva-francia", "umsatzsteuer-frankreich", "iva-francia", "btw-frankrijk", "iva-franca"),
    "changer-de-console": ("cambiar-de-plataforma", "anbieterwechsel", "cambiare-piattaforma", "overstappen", "mudar-de-plataforma"),
}


def chemin(path, lang):
    if path == C.GUIDES:
        return f"/{lang}/{I.INTL_HUB[lang]}/"
    index = I.INTL_LANGS.index(lang)
    segments = path[len(C.HOME):].split("/")
    return f"/{lang}/ecleptic-coach/" + "/".join(SEGMENTS[s][index] if s in SEGMENTS else s for s in segments)


@lru_cache(maxsize=None)
def textes(lang):
    return json.loads((Path(__file__).parent / lang / "coachs_site.json").read_text(encoding="utf-8"))


def titre(path, original, lang):
    t = textes(lang)
    if path.startswith(C.COMPARATIF) and path != C.COMPARATIF:
        return original.replace("prix et fonctionnalités", t["prix et fonctionnalités"])
    if path.startswith(C.HOME + "ia/") and path != C.HOME + "ia/":
        return t["Relier {ia} à Ecleptic Coach"].format(ia=original.split()[1])
    if " · " in original:
        return t["Logiciel de coaching"] + " · " + t[original.split(" · ")[-1]]
    if original.endswith(" pour coach sportif") and original not in t:
        nom = original.removesuffix(" pour coach sportif")
        return t["{nom} pour coach sportif"].format(nom=t.get(nom, nom))
    return t[original]


def description(path, lang):
    if path in (C.HOME, C.PRICING, C.COMPARATIF):
        return textes(lang)["description " + path]
    return None
