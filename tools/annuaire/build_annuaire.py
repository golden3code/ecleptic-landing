#!/usr/bin/env python3
"""Annuaire des coachs sur ecleptic.health (PLAN-PROFILS-COACHS-SITE.md, lot 3 ; plan validé le 06/12/2026).

Écrit, au moment de publier et JAMAIS dans git (le dépôt est public : une fiche commitée resterait dans
l'historique après son retrait, D3) :
  /trouver-un-coach/<slug>/        une fiche par coach qui a coché « Apparaître sur ecleptic.health » ;
  /coach-sportif/<ville>/          une page par ville, seulement à partir de 3 coachs (sinon trop mince) ;
  /trouver-un-coach/               l'index, noindex tant que l'annuaire compte moins de 3 coachs ;
et ajoute les pages indexables au sitemap.xml de la publication.

Source : list_directory_coaches (Supabase, clé publique déjà servie par assets/nav.js), qui ne rend que
les champs du plan (D2) : nom affiché, ville, disciplines, lieux, bio, carte vérifiée, adresse de la page.
Lancé par .github/workflows/pages.yml avant la construction Jekyll. Aucun coach (ou serveur sans la
migration 20270103360000) : rien n'est écrit, le site reste tel quel.

  python3 tools/annuaire/build_annuaire.py --fetch            # publication
  python3 tools/annuaire/build_annuaire.py --from coachs.json  # essai local
"""

import argparse
import html
import json
import os
import re
import sys
import unicodedata
import urllib.request
from collections import OrderedDict
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.dont_write_bytecode = True

import build_articles as B  # noqa: E402  (gabarit des pages, en-têtes, bandeau, pied de page)

HUB = "trouver-un-coach"
CITY_DIR = "coach-sportif"
CITY_MIN = 3        # une page de ville à partir de 3 coachs
HUB_INDEX_MIN = 3   # l'index est indexable à partir de 3 coachs
COACH_SITE = "https://coach.ecleptic.health/"

# Libellés de l'app (src/i18n/locales/fr.json : coachSpace.onboarding.activity.disciplines, coachSpace.myPage.modes).
DISCIPLINES = {"strength": "Musculation", "running": "Course", "cycling": "Cyclisme", "swimming": "Natation",
               "crossfit": "CrossFit", "yoga": "Yoga", "fitness": "Remise en forme"}
MODES = OrderedDict([("salle", "en salle"), ("domicile", "à domicile"), ("exterieur", "en extérieur"), ("ligne", "en ligne")])

SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9._-]{1,39}$")
PATH_RE = re.compile(r"^(@[a-z0-9][a-z0-9._-]{1,39}|p/[A-Za-z0-9]{4,12})$")
NOINDEX = '<meta name="robots" content="noindex, follow">'


# —— Source ———————————————————————————————————————————————————————————————————————————————

def supabase_keys():
    """Adresse et clé publique (anon) déjà servies par le site, dans assets/nav.js."""
    js = open(os.path.join(ROOT, "assets", "nav.js"), encoding="utf-8").read()
    url = re.search(r'SUPABASE_URL\s*=\s*"(https://[a-z0-9]+\.supabase\.co)"', js)
    key = re.search(r'SUPABASE_ANON_KEY\s*=\s*"([A-Za-z0-9._-]+)"', js)
    if not url or not key:
        raise RuntimeError("clé publique introuvable dans assets/nav.js")
    return url.group(1), key.group(1)


def fetch():
    url, key = supabase_keys()
    req = urllib.request.Request(url + "/rest/v1/rpc/list_directory_coaches", data=b"{}", method="POST",
                                 headers={"apikey": key, "Authorization": "Bearer " + key,
                                          "Content-Type": "application/json", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=20) as res:
        return json.loads(res.read().decode("utf-8"))


# —— Mise en forme —————————————————————————————————————————————————————————————————————————

def city_slug(city):
    s = unicodedata.normalize("NFKD", city).encode("ascii", "ignore").decode("ascii").lower()
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s[:60] or None


def clean(raw):
    """Une entrée de list_directory_coaches, vérifiée ; None si elle ne tient pas la forme attendue."""
    if not isinstance(raw, dict):
        return None
    slug, path = raw.get("slug"), raw.get("path")
    name = (raw.get("display_name") or "").strip()
    city = (raw.get("city") or "").strip()
    if not (isinstance(slug, str) and SLUG_RE.match(slug) and isinstance(path, str) and PATH_RE.match(path)):
        return None
    if not name or not city or not city_slug(city):
        return None
    disciplines = [DISCIPLINES[d] for d in raw.get("disciplines") or [] if d in DISCIPLINES]
    modes = [MODES[m] for m in MODES if m in (raw.get("modes") or [])]
    updated = str(raw.get("updated_at") or "")[:10]
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", updated):
        updated = date.today().isoformat()
    bio = (raw.get("bio") or "").strip()[:280]
    return {"slug": slug, "path": path, "name": name[:60], "city": city[:60], "city_slug": city_slug(city),
            "disciplines": disciplines, "modes": modes, "bio": bio, "verified": raw.get("verified") is True,
            "updated": updated}


def e(text):
    return html.escape(text, quote=True)


def safe_ld(obj):
    """JSON-LD sans fermeture de balise possible : les textes viennent des coachs."""
    text = json.dumps(obj, ensure_ascii=False).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    return '<script type="application/ld+json">%s</script>' % text


def page(path, seo, desc, label, h1, body, jsonld, track, updated, indexable):
    out = B.prose_page(path, seo, desc, label, h1, body, {}, "/assets/og/accueil.jpg", track, "fr", (None, None), updated)
    out = out.replace(B.ld({}), safe_ld(jsonld), 1)
    if not indexable:
        out = out.replace(B.META_ROBOTS, NOINDEX, 1)
    return out


def where(c):
    modes = ", ".join(c["modes"])
    return c["city"] + (" · " + modes if modes else "")


def fiche(c, city_page):
    url = B.SITE + "/%s/%s/" % (HUB, c["slug"])
    full = COACH_SITE + c["path"]
    lines = ['  <p class="lead">%s</p>' % e(where(c))]
    if c["disciplines"]:
        lines.append("  <p><strong>%s</strong></p>" % e(" · ".join(c["disciplines"])))
    if c["bio"]:
        lines.append("  <p>%s</p>" % e(c["bio"]))
    if c["verified"]:
        lines.append("  <p>✓ Carte professionnelle vérifiée par Ecleptic.</p>")
    lines.append('  <p><a href="%s">Voir sa page complète, réserver ou écrire</a></p>' % e(full))
    lines.append("  <h2>Suivi avec Ecleptic</h2>")
    lines.append("  <p>%s suit ses élèves dans <a href=\"/\">Ecleptic</a> : séances, sommeil, alimentation et progrès réunis au même endroit.</p>" % e(c["name"]))
    links = ['<a href="/%s/">Tous les coachs</a>' % HUB]
    if city_page:
        links.insert(0, '<a href="/%s/%s/">Coachs sportifs à %s</a>' % (CITY_DIR, c["city_slug"], e(c["city"])))
    lines.append("  <p>%s</p>" % " · ".join(links))
    person = {"@type": "Person", "name": c["name"], "jobTitle": "Coach sportif", "url": full,
              "address": {"@type": "PostalAddress", "addressLocality": c["city"]}}
    if c["disciplines"]:
        person["knowsAbout"] = c["disciplines"]
    if c["bio"]:
        person["description"] = c["bio"]
    jsonld = {"@context": "https://schema.org", "@type": "ProfilePage", "url": url, "inLanguage": "fr",
              "dateModified": c["updated"], "mainEntity": person, "publisher": B.PUBLISHER_LD}
    desc = c["bio"][:150] if c["bio"] else "%s, coach sportif à %s : %s." % (c["name"], c["city"], ", ".join(c["disciplines"]) or "page et contact")
    return page("%s/%s/" % (HUB, c["slug"]), B.title_tag("%s, coach sportif à %s" % (c["name"], c["city"])), desc,
                "Coach sportif", e(c["name"]), "\n".join(lines), jsonld, "coach_directory_view", c["updated"], True)


def coach_list(coaches):
    items = []
    for c in coaches:
        detail = " · ".join(x for x in [" · ".join(c["disciplines"]), ", ".join(c["modes"])] if x)
        items.append('  <li><a href="/%s/%s/">%s</a>%s%s</li>' % (HUB, c["slug"], e(c["name"]), " — " + e(detail) if detail else "", " ✓" if c["verified"] else ""))
    return "  <ul>\n%s\n  </ul>" % "\n".join(items)


def city_page(city, coaches):
    url = B.SITE + "/%s/%s/" % (CITY_DIR, coaches[0]["city_slug"])
    updated = max(c["updated"] for c in coaches)
    body = "  <p>Les coachs sportifs de %s qui suivent leurs élèves avec Ecleptic.</p>\n%s\n  <p><a href=\"/%s/\">Tous les coachs</a></p>" % (e(city), coach_list(coaches), HUB)
    jsonld = {"@context": "https://schema.org", "@type": "CollectionPage", "url": url, "inLanguage": "fr", "dateModified": updated,
              "name": "Coachs sportifs à %s" % city, "publisher": B.PUBLISHER_LD,
              "mainEntity": {"@type": "ItemList", "itemListElement": [
                  {"@type": "ListItem", "position": i + 1, "url": B.SITE + "/%s/%s/" % (HUB, c["slug"]), "name": c["name"]} for i, c in enumerate(coaches)]}}
    return page("%s/%s/" % (CITY_DIR, coaches[0]["city_slug"]), B.title_tag("Coach sportif à %s" % city),
                "Trouver un coach sportif à %s : %d coachs, leurs disciplines et où ils encadrent." % (city, len(coaches)),
                "Annuaire", "Coachs sportifs<br><span class=\"gold\">à %s</span>." % e(city), body, jsonld, "coach_directory_city", updated, True)


def hub_page(by_city, total):
    updated = max(c["updated"] for cs in by_city.values() for c in cs)
    parts = ["  <p>Des coachs sportifs qui suivent leurs élèves avec Ecleptic, ville par ville.</p>"]
    for city, coaches in by_city.items():
        title = ('<a href="/%s/%s/">%s</a>' % (CITY_DIR, coaches[0]["city_slug"], e(city))) if len(coaches) >= CITY_MIN else e(city)
        parts.append("  <h2>%s</h2>\n%s" % (title, coach_list(coaches)))
    parts.append('  <p>Coach sportif ? <a href="/coachs.html">Rejoindre Ecleptic</a>.</p>')
    jsonld = {"@context": "https://schema.org", "@type": "CollectionPage", "url": B.SITE + "/%s/" % HUB, "inLanguage": "fr",
              "dateModified": updated, "name": "Trouver un coach sportif", "publisher": B.PUBLISHER_LD}
    return page("%s/" % HUB, B.title_tag("Trouver un coach sportif"), "Annuaire des coachs sportifs qui suivent leurs élèves avec Ecleptic, par ville.",
                "Annuaire", "Trouver<br><span class=\"gold\">un coach</span>.", "\n".join(parts), jsonld, "coach_directory_hub", updated, total >= HUB_INDEX_MIN)


# —— Écriture ——————————————————————————————————————————————————————————————————————————————

def write(rel, content, out):
    path = os.path.join(out, rel, "index.html")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)


def add_to_sitemap(urls, out):
    path = os.path.join(out, "sitemap.xml")
    xml = open(path, encoding="utf-8").read()
    block = "".join("<url><loc>%s</loc><lastmod>%s</lastmod></url>\n" % (e(u), d) for u, d in urls)
    if "</urlset>" not in xml:
        raise RuntimeError("sitemap.xml sans </urlset>")
    with open(path, "w", encoding="utf-8") as f:
        f.write(xml.replace("</urlset>", block + "</urlset>", 1))


def build(raw, out):
    for d in (HUB, CITY_DIR):
        if os.path.exists(os.path.join(ROOT, d)) and os.path.abspath(out) == ROOT and _tracked(d):
            raise RuntimeError("%s/ est suivi par git : l'annuaire ne doit jamais être commité" % d)
    coaches = [c for c in (clean(r) for r in (raw if isinstance(raw, list) else [])) if c]
    seen, unique = set(), []
    for c in coaches:
        if c["slug"] not in seen:
            seen.add(c["slug"])
            unique.append(c)
    if not unique:
        print("Annuaire : aucun coach, rien n'est écrit.")
        return 0
    by_city = OrderedDict()
    for c in sorted(unique, key=lambda c: (c["city_slug"], c["name"].lower())):
        by_city.setdefault(c["city"], []).append(c)
    urls = []
    city_pages = {city for city, cs in by_city.items() if len(cs) >= CITY_MIN}
    for city, cs in by_city.items():
        for c in cs:
            write("%s/%s" % (HUB, c["slug"]), fiche(c, city in city_pages), out)
            urls.append((B.SITE + "/%s/%s/" % (HUB, c["slug"]), c["updated"]))
        if city in city_pages:
            write("%s/%s" % (CITY_DIR, cs[0]["city_slug"]), city_page(city, cs), out)
            urls.append((B.SITE + "/%s/%s/" % (CITY_DIR, cs[0]["city_slug"]), max(c["updated"] for c in cs)))
    write(HUB, hub_page(by_city, len(unique)), out)
    if len(unique) >= HUB_INDEX_MIN:
        urls.append((B.SITE + "/%s/" % HUB, max(c["updated"] for c in unique)))
    add_to_sitemap(urls, out)
    print("Annuaire : %d fiche(s), %d page(s) de ville, %d adresse(s) ajoutée(s) au sitemap." % (len(unique), len(city_pages), len(urls)))
    return len(unique)


def _tracked(rel):
    import subprocess
    r = subprocess.run(["git", "-C", ROOT, "ls-files", "--error-unmatch", rel], capture_output=True)
    return r.returncode == 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--fetch", action="store_true", help="lit list_directory_coaches (publication)")
    src.add_argument("--from", dest="source", help="fichier JSON (essai local)")
    ap.add_argument("--out", default=ROOT, help="dossier du site à compléter (défaut : la racine du dépôt)")
    args = ap.parse_args()
    if args.fetch:
        try:
            raw = fetch()
        except Exception as exc:  # serveur absent, migration pas envoyée, réseau : le site part sans annuaire
            print("::warning::Annuaire non lu (%s) : publication sans les fiches." % exc)
            raw = []
    else:
        raw = json.load(open(args.source, encoding="utf-8"))
    build(raw, args.out)


if __name__ == "__main__":
    main()
