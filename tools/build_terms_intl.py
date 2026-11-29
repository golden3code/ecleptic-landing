# -*- coding: utf-8 -*-
"""Pages des coachs établis hors de France (vague 1 : UE, Royaume-Uni, Suisse), en 8 langues.

Sources : ~/Desktop/Auros/legal/international/cgv-coachs/<langue>.md et engagement-coach/<langue>.md
(le français fait foi ; les autres langues sont des traductions, chaque texte le dit). Version 2026-12-15,
publiée le 29/11/2026 pour le préavis de 15 jours (règlement (UE) 2019/1150, art. 3).

On retire tout ce qui suit la dernière ligne « --- » (notes pour la session qui code) et on remplace
{{ecleptic_vat_number}} par le numéro de TVA d'Ecleptic. Échoue s'il reste une variable {{…}}.

Écrit, pour chaque document : <base>.html (français) et <base>-<code>.html pour les 7 autres langues,
avec un sélecteur de langue en tête de page.

Usage : python3 tools/build_terms_intl.py
"""
import html
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_terms as bt  # noqa: E402

VAT = "FR31132170234"
INTL_DIR = os.path.join(bt.LEGAL_DIR, "international")

LANGS = [  # (fichier source, code de page, attribut lang, libellé)
    ("fr", "", "fr", "Français"),
    ("en", "en", "en-GB", "English (UK)"),
    ("en-US", "en-us", "en-US", "English (US)"),
    ("es", "es", "es", "Español"),
    ("de", "de", "de", "Deutsch"),
    ("it", "it", "it", "Italiano"),
    ("nl", "nl", "nl", "Nederlands"),
    ("pt", "pt", "pt-PT", "Português"),
]

DOCS = [
    {"dir": "cgv-coachs", "base": "cgv-coachs-international",
     "description": "Conditions générales de vente d'Ecleptic aux coachs établis hors de France (Union européenne, Royaume-Uni, Suisse), en huit langues."},
    {"dir": "engagement-coach", "base": "engagement-coach-international",
     "description": "Engagement accepté à l'inscription par les coachs établis hors de France, en huit langues."},
]


def page_file(base, code):
    return "%s.html" % base if not code else "%s-%s.html" % (base, code)


def strip_notes(md):
    lines = md.split("\n")
    idx = [i for i, l in enumerate(lines) if l.strip() == "---"]
    return "\n".join(lines[: idx[-1]]) if idx else md


def nav(base, current):
    links = []
    for _, code, lang, label in LANGS:
        if code == current:
            links.append("<strong>%s</strong>" % label)
        else:
            links.append('<a href="/%s" hreflang="%s" lang="%s">%s</a>' % (page_file(base, code), lang, lang, label))
    return '  <p class="lead">%s</p>' % " · ".join(links)


def alternates(base):
    out = ['<link rel="alternate" hreflang="%s" href="https://ecleptic.health/%s">' % (lang, page_file(base, code))
           for _, code, lang, _ in LANGS]
    out.append('<link rel="alternate" hreflang="x-default" href="https://ecleptic.health/%s">' % page_file(base, ""))
    return "\n".join(out) + "\n"


def main():
    for doc in DOCS:
        for src, code, lang, _ in LANGS:
            raw = open(os.path.join(INTL_DIR, doc["dir"], src + ".md"), encoding="utf-8").read()
            md = bt.clean(strip_notes(raw)).replace("{{ecleptic_vat_number}}", VAT)
            if "{{" in md:
                sys.exit("Variable non remplacée dans %s/%s.md" % (doc["dir"], src))
            title, _, body = bt.to_html(md)
            fname = page_file(doc["base"], code)
            meta = {"fr": {"file": fname, "title": title + " — Ecleptic", "description": doc["description"]}}
            h = bt.head("fr", meta).replace('<html lang="fr">', '<html lang="%s">' % lang)
            h = re.sub(r'<link rel="canonical" href="[^"]*">\n?',
                       '<link rel="canonical" href="https://ecleptic.health/%s">\n%s' % (fname, alternates(doc["base"])), h)
            other = "cgv-coachs" if doc["dir"] == "engagement-coach" else "engagement-coach"
            other_title = open(os.path.join(INTL_DIR, other, src + ".md"), encoding="utf-8").readline()[2:].split(" — ")[0].strip()
            foot = bt.FOOT_FR if src == "fr" else bt.FOOT_EN
            footer = foot % ('<a href="/%s">%s</a>' % (page_file(other + "-international" if other == "engagement-coach" else "cgv-coachs-international", code),
                                                      html.escape(other_title, quote=False)))
            out = (h + bt.STYLE + "\n</head>\n<body>\n<div class=\"wrap\">\n"
                   "  <h1>%s</h1>\n%s\n%s\n  <footer>\n    %s\n  </footer>\n</div>\n</body>\n</html>\n"
                   % (bt.inline(title), nav(doc["base"], code), body, footer))
            open(os.path.join(bt.ROOT, fname), "w", encoding="utf-8").write(out)
            print("%s écrit" % fname)


if __name__ == "__main__":
    main()
