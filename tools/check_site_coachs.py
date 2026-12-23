"""Vérifie les pages Coach générées, à la même ECLEPTIC_BUILD_DATE que la construction."""
import json
import re
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree

import build_articles as site
import intl_coachs


ROOT = Path(__file__).resolve().parents[1]


def charger(chemin):
    return (ROOT / chemin.lstrip("/") / "index.html" if chemin.endswith("/")
            else ROOT / chemin.lstrip("/")).read_text(encoding="utf-8")


def verifier():
    langues = site.langues_coachs()
    groupes = [site.variantes_coachs(path) for path, _, _ in site.parcours.ressources()]
    groupes.extend(site.variantes_coachs(site.comparateur.chemin(nom)) for nom in site.comparateur.MARQUES)
    guides = [site.article_alts(a) for a in site.COACHS]
    urls = {adresse: langue for groupe in groupes + guides for langue, adresse in groupe.items()}
    assert len(urls) == sum(map(len, groupes + guides)), "Adresses Coach en double"
    ancres = {}
    destinations = set()
    ressources = set()
    sitemap = [loc.text for loc in ElementTree.parse(ROOT / "sitemap.xml").iterfind(".//{*}loc")]
    for code in site.I.INTL_LANGS:
        catalogue = intl_coachs.textes(code)
        absents = [nom for nom in site.anglais.TEXTES if not catalogue.get(nom, "").strip()]
        assert not absents, (code, "traductions absentes", absents)
    for groupe in groupes + guides:
        for lang, url in groupe.items():
            page = charger(url)
            langue = site.html_lang(lang)
            assert f'<html lang="{langue}"' in page, url
            titre = re.search(r'<title>([^<]+)</title>', page)
            assert titre and titre[1].count("Ecleptic Coach") <= 1, (url, "titre absent ou marque répétée")
            assert len(re.findall(r'<h1\b', page)) == 1, (url, "titre principal")
            ids = re.findall(r'\sid="([^"]+)"', page)
            ancres[url] = set(ids)
            assert len(ids) == len(ancres[url]), (url, "identifiant en double")
            ressources.update(re.findall(r'\s(?:src|href|data-modele|data-rotation)="(/assets/coachs/[^"]+)"', page))
            assert re.search(r'<meta name="description" content="[^"]+">', page), url
            assert f'<link rel="canonical" href="{site.SITE}{url}">' in page, url
            assert sitemap.count(site.SITE + url) == 1, (url, "plan du site")
            balises = re.findall(r'<link rel="alternate" hreflang="([^"]+)" href="([^"]+)">', page)
            attendu = {k: site.SITE + v for k, v in groupe.items()}
            attendu["x-default"] = attendu.get("en", attendu["fr"])
            assert dict(balises) == attendu and len(balises) == len(attendu), (url, "traductions SEO")
            assert "location.replace(" not in page, (url, "redirection automatique")
            assert page.count('class="languages"') == 1 and 'class="langsw"' not in page, url
            menu = page.split('class="languages"', 1)[1].split("</details>", 1)[0]
            liens = re.findall(r'data-setlang="(\w+)" href="([^"]+)"', menu)
            assert [k for k, _ in liens] == list(langues), (url, "menu des langues")
            for code, href in liens:
                cible = urlsplit(href).path
                assert cible == groupe.get(code, site.coach_hub_path(code)), (url, code, cible)
                assert urls[cible] == code, (url, code)
            corps = page.split("<body", 1)[1].replace(menu, "")
            for lien in re.findall(r'href="([/#][^"]*)"', corps):
                adresse = urlsplit(lien)
                cible = adresse.path or url
                if cible in urls or re.match(r"^/(?:coachs/|en/coaches/|\w+/(?:ecleptic-coach|personal-trainer|entrenadores)/)", cible):
                    assert urls.get(cible) == lang, (url, "lien interne", cible)
                    if adresse.fragment:
                        destinations.add((cible, adresse.fragment))
            for ld in re.findall(r'<script type="application/ld\+json">(.*?)</script>', page, re.S):
                json.loads(ld)
            if not site.coach_open(lang):
                assert site.C.LOGIN not in corps, (url, "inscriptions fermées")
            if url == site.coach_hub_path(lang):
                assert re.search(r'</h1>\s*<div class="chips"', page), url
                assert page.count('class="entry"') == len(site.coach_live(lang)), url
            if groupe["fr"].startswith(site.C.COMPARATIF):
                assert page.count('class="choix-marque"') == 2, url
                assert page.count('class="critere"') == 22, url
                assert set(re.findall(r'data-marque="([^"]+)"', page)) == set(site.comparateur.MARQUES), url
    for cible, fragment in destinations:
        assert fragment in ancres[cible], ("ancre introuvable", cible, fragment)
    for adresse in ressources:
        chemin = urlsplit(adresse).path
        assert (ROOT / chemin.lstrip("/")).is_file(), ("ressource absente", chemin)
        if "?" in adresse:
            attendu = site.C.asset(site.C.HOME, chemin.removeprefix("/assets/coachs/"))
            assert adresse == attendu, ("ressource à régénérer", adresse, attendu)
    print(f"OK — {len(groupes)} pages × {len(langues)} langues, "
          f"{sum(map(len, guides))} versions de guides, {len(urls)} adresses.")


if __name__ == "__main__":
    verifier()
