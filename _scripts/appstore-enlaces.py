#!/usr/bin/env python3
"""Etiqueta los enlaces a la App Store de cada página con pt= y ct= (copia adaptada de
freshtrack-web/_scripts/appstore-enlaces.py). Idempotente: se puede relanzar.

    python3 -I _scripts/appstore-enlaces.py

Nombre del ct: web-<idioma>-<portada|soporte|privacidad>-<hueco> (máx. 40 car.).
El hueco es nav, hero, gratis, packs (las dos tarjetas de Precios), cta, pie; lo que no caiga
en ninguno es «cuerpo». Enlace a la tienda del país del idioma (como FreshTrack), con mt=8.
No toca el JSON-LD (sus URL son la ficha limpia) ni el Smart App Banner (ya va en todas).
Una página nueva con enlace a la App Store se añade a PAGES.
"""
import re, pathlib

PT = "126402967"  # Provider Token de la cuenta (ASC > Analytics > Campañas), el mismo que FreshTrack.
APP = "6807736269"
ROOT = pathlib.Path(__file__).resolve().parent.parent
PAIS = {"es": "es", "en": "us", "de": "de", "fr": "fr", "it": "it", "pt": "br"}
CARPETA = {"": "es", "en/": "en", "de/": "de", "fr/": "fr", "it/": "it", "pt-br/": "pt"}
TIPO = {"index.html": "portada", "soporte.html": "soporte", "support.html": "soporte",
        "privacidad.html": "privacidad", "privacy.html": "privacidad"}

PAGES = {}
for carpeta, lang in CARPETA.items():
    for fichero, tipo in TIPO.items():
        if (ROOT / carpeta / fichero).exists():
            PAGES[carpeta + fichero] = (lang, tipo)
# Láminas para imprimir (solo es y en): el ct lleva el nombre de la página, no «portada».
for _r, _l, _t in (("laminas/mandalas-para-colorear.html", "es", "laminas-mandalas"),
                   ("laminas/vitrales-para-colorear.html", "es", "laminas-vitrales"),
                   ("en/printables/mandala-coloring-pages.html", "en", "printables-mandalas"),
                   ("en/printables/stained-glass-coloring-pages.html", "en", "printables-vitrales")):
    PAGES[_r] = (_l, _t)

TOKENS = re.compile(
    r'(?P<nav><header class="nav")|(?P<navend></header>)|(?P<hero><section class="hero")'
    r'|(?P<packs><article class="plan featured")|(?P<gratis><article class="plan")|(?P<planend></article>)'
    r'|(?P<cta><section class="cta")|(?P<pie><footer\b)'
    r'|(?P<a><a\b[^>]*?href="(?P<href>https://apps\.apple\.com/(?:[a-z]{2}/)?app/id' + APP + r'[^"]*)"[^>]*>)')


def process(rel, lang, tipo):
    p = ROOT / rel
    html = p.read_text(encoding="utf-8")
    state = {"slot": None}

    def sub(m):
        for k in ("nav", "hero", "packs", "gratis", "cta", "pie"):
            if m.group(k):
                state["slot"] = k
                return m.group(0)
        if m.group("navend") or m.group("planend"):
            state["slot"] = None
            return m.group(0)
        ct = f"web-{lang}-{tipo}-{state['slot'] or 'cuerpo'}"
        assert len(ct) <= 40, ct
        new = f"https://apps.apple.com/{PAIS[lang]}/app/id{APP}?pt={PT}&amp;ct={ct}&amp;mt=8"
        return m.group("a").replace(m.group("href"), new)

    out = TOKENS.sub(sub, html)
    if out != html:
        p.write_text(out, encoding="utf-8")
        print("actualizado", rel)


if __name__ == "__main__":
    for rel, (lang, tipo) in PAGES.items():
        process(rel, lang, tipo)
