#!/usr/bin/env python3
"""layout_audit.py – LAYOUT-AUTOMATISIERUNG (statischer Teil)

Prüft die gebaute Website (public/) auf Layout-Integrität:
  1) INTERNE LINKS:  alle relativen hrefs (ohne http, ohne Anker) müssen
     auf eine existierende Datei zeigen (404-Finder). Bei Hugo-Pretty-URLs
     wird "…/slug/" → "…/slug/index.html" aufgelöst.
  2) COVER-INTEGRITÄT: Frontmatter cover.image existiert + alle modernen
     Varianten (webp/avif/620/720) sind vorhanden.
  3) ALT-TEXTE:      JEDES Bild im Artikel-Inhalt des GEBAUTEN Stands hat
     einen Alt-Text (leer nur, wenn es ausdrücklich dekorativ ist). Zusätzlich
     als Warnung: veröffentlichte Beiträge mit Cover, aber ohne `cover.alt`.
  4) SCHEMA-JSON-LD: Article/WebSite/Person-Markup auf Artikel-Seiten.
  5) OG-IMAGE:       og:image + og:title auf jeder Artikel-Seite.
  6) HTML-GRUNDGERÜST: <title>, meta description, H1 vorhanden.
  7) DOM-BUDGET:     jede gebaute Seite wird browser-treu vermessen
     (scripts/dom_audit.py: Kinder je Element, Head-Kinder, Tiefe, Elemente).
     Vorher maß nur der Browser-Audit – und nur die Startseite + 3 Artikel.
  8) CHUNKER-VERTRAG: H2/H3 mit id im Artikel-Inhalt müssen direkte Blöcke
     des Inhalts sein (sonst hängt die Text-Teilung in
     sectioned_content.html Container auseinander).

Ausgabe: LAYOUT-REPORT.md (Repo) + Maschinenlesbare Zahlen in
`.cache/layout/dom-audit.json` (der Browser-Audit vergleicht dagegen ab).
Exit-Code 1 nur bei KRITISCHEN Problemen (kaputte interne Links, fehlende
Covers, gerissenes Lighthouse-DOM-Limit) – weiche Punkte sind Warnungen,
damit ein einzelner Hinweis nicht den ganzen Lauf kippt.

Aufruf:  python3 scripts/layout_audit.py            (prüft public/)
         LAYOUT_BASE_DIR=/pfad python3 scripts/layout_audit.py
         LAYOUT_DOM_JSON=/pfad.json (Default .cache/layout/dom-audit.json)
"""
import glob
import html
import json
import os
import re
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dom_audit  # noqa: E402  (Browser-treue DOM-Vermessung, gleiche Wahrheit)
from frontmatter_wache import (  # noqa: E402
    DoppelterSchluessel, frontmatter_bereich, strenger_loader,
)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.environ.get("LAYOUT_BASE_DIR", os.path.join(ROOT, "public"))
REPORT = os.path.join(ROOT, "LAYOUT-REPORT.md")
DOM_JSON = os.environ.get("LAYOUT_DOM_JSON",
                          os.path.join(ROOT, ".cache", "layout", "dom-audit.json"))

CRITICAL, WARN, OK = [], [], []

# Mindestumfang eines messbaren Baus (Meldung #900, 30.10.2026).
#
# WARUM: Am 26.10.2026 stand ein Lauf rot, in dessen `public/` nur ein paar
# Bruchstücke lagen – und ein Audit über 0 Seiten meldete „alle Checks OK".
# Eine Prüfung, die nichts gemessen hat, darf nicht grün sein; sie ist der
# gefährlichste Zustand, weil sie wie ein Freibrief aussieht. Die Schwelle ist
# bewusst niedrig (der echte Bau hat ~380 Seiten): Sie fängt den leeren,
# abgebrochenen und den falschen Pfad – nicht eine redaktionell kleinere Seite.
MIN_SEITEN = 20
MIN_ARTIKEL = 1

# Schemata, die KEIN internes Dateiziel im Build haben – sie zu prüfen wäre
# sinnlos. Bewusst eine einzige Quelle: die Liste stand bis 29.09.2026 zweimal
# wortgleich im Modul (in resolve() und in check_internal_links()), und genau
# solche Kopien driften auseinander.
NICHT_PRUEFBARE_SCHEMATA = (
    "http://", "https://", "mailto:", "tel:", "#", "data:", "javascript:",
)

# `webcal://` ist KEIN kaputter Link, sondern das reguläre Abo-Schema für
# ICS-Kalender (RFC-nah, von Apple/Google/Outlook unterstützt): der Client
# ersetzt es durch https:// und abonniert die Datei, statt sie herunterzuladen.
# /kalender/ verlinkt damit 11 .ics-Dateien; der Audit hielt alle 11 für tote
# interne Links (Fund 29.09.2026).
# Statt sie bloß zu überspringen, prüfen wir sie WEITER – nur eben auf dem
# richtigen Pfad: eigene Domain → Datei im Build. So bleibt die Abdeckung
# erhalten und ein wirklich fehlendes .ics fällt weiterhin auf.
WEBCAL_PREFIX = "webcal://"
EIGENE_DOMAIN = "franksfinanzcheck.de"


def webcal_als_pfad(href):
    """`webcal://franksfinanzcheck.de/kalender/x.ics` → `/kalender/x.ics`.

    Gibt None zurück, wenn das Ziel auf einer FREMDEN Domain liegt – die ist
    extern und im Build nicht prüfbar.
    """
    if not href.lower().startswith(WEBCAL_PREFIX):
        return None
    rest = href[len(WEBCAL_PREFIX):]
    host, _, pfad = rest.partition("/")
    if host.lower() not in (EIGENE_DOMAIN, "www." + EIGENE_DOMAIN):
        return None
    return "/" + pfad


def resolve(base_dir, page_file, href):
    """Löst eine href gegen die public/-Struktur auf.
    Relative Links sind seitenrelativ; absolute (/...) gehen gegen BASE."""
    if not href:
        return None
    # webcal:// der eigenen Domain wie einen internen Pfad behandeln.
    umgeschrieben = webcal_als_pfad(href)
    if umgeschrieben is not None:
        href = umgeschrieben
    elif href.startswith(NICHT_PRUEFBARE_SCHEMATA) or href.lower().startswith(WEBCAL_PREFIX):
        return None
    href = href.split("#")[0].split("?")[0]
    href = urllib.parse.unquote(href)
    if href.startswith("/"):
        path = os.path.normpath(os.path.join(base_dir, href.lstrip("/")))
    else:
        page_dir = os.path.dirname(page_file)
        path = os.path.normpath(os.path.join(page_dir, href))
    if os.path.isdir(path):
        cand = os.path.join(path, "index.html")
        return cand if os.path.exists(cand) else None
    if os.path.exists(path):
        return path
    # Hugo Pretty-URLs: ohne trailing slash → mit index.html probieren
    if os.path.exists(path + "/index.html"):
        return path + "/index.html"
    return None


def check_internal_links():
    pages = glob.glob(os.path.join(BASE, "**", "*.html"), recursive=True)
    checked = 0
    broken = []
    # QUOTE-TOLERANT (02.09.2026): `hugo --minify` gibt einfache Attributwerte
    # OHNE Quotes aus (`href=/go/gas/`). Das alte Muster `href="([^"]+)"` sah
    # dadurch in einem minifizierten Build nur 108 statt 1101 Links – ein
    # FALSE-GREEN: genau die unquotierten Links (u. a. alle /go/-Affiliate-
    # Links) wären ungeprüft geblieben. Gleiche Fehlerklasse wie der
    # Render-Beweis der Affiliate-Integritäts-Wache, deshalb hier dieselbe
    # Härtung: Attribut-Wert mit oder ohne Quotes erkennen.
    href_pat = re.compile(r"""href\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s"'=<>`]+))""", re.I)
    # PHANTOM-BREMSE (11.09.2026): das quote-tolerante Muster sieht `href=`
    # überall – auch in <script> (`link.href = wf;` in der Pinterest-OAuth-
    # Landeseite) und in HTML-Kommentaren. Drei Phantom-„kaputte Links" waren
    # die Folge; eine Wache, die Phantome meldet, wird abgeschaltet. Also:
    # Skript-/Style-/Kommentar-Blöge vor dem Scannen entfernen. Echte Links
    # stehen nie in einem Skript-String, den der Browser nicht selbst setzt.
    # Härtung 2026-10 (py/bad-tag-filter, 2. Runde): End-Tags mit BELIEBIGEM
    # Inhalt vor „>“ („</script >“, „</script\t\n bar>“) müssen erfasst
    # werden, sonst rutscht Skript-Inhalt als href-Quelle in die Prüfung.
    # CODE-BLÖCKE (27.10.2026): Seit dem Einbett-Block steht auf /presse/ und
    # in der Q4-Studie ein HTML-Snippet im `<pre>`. Hugo escaped die spitzen
    # Klammern, die Anführungszeichen bleiben aber literal – der Scanner sah
    # darin vier „kaputte interne Links“ (`…/studien/…">`). Ein Code-Beispiel
    # ist Text, kein Markup: derselbe Grund wie bei <script>, deshalb
    # dieselbe Behandlung. Echte Links stehen nie in einem <pre>.
    NOISE_RE = re.compile(
        r"<!--.*?-->|<script\b.*?</script[^>]*>|<style\b.*?</style[^>]*>"
        r"|<pre\b.*?</pre\s*>",
        re.S | re.I)
    for page in pages:
        with open(page, encoding="utf-8", errors="ignore") as fh:
            text = fh.read()
        text = NOISE_RE.sub(" ", text)
        for m in href_pat.finditer(text):
            raw = m.group(1) if m.group(1) is not None else (
                m.group(2) if m.group(2) is not None else (m.group(3) or ""))
            href = html.unescape(raw)
            if href.startswith(NICHT_PRUEFBARE_SCHEMATA):
                continue
            # webcal:// fremder Domains ist extern; eigenes fällt durch und
            # wird unten wie ein interner Link gegen den Build geprüft.
            if href.lower().startswith(WEBCAL_PREFIX) and webcal_als_pfad(href) is None:
                continue
            checked += 1
            if resolve(BASE, page, href) is None:
                # Zukunfts-Link? (posts/-Link auf noch nicht existierenden Slug
                # mit Fuzzy-Match-Potenzial = geplant) → Warnung statt kritisch
                m = re.search(r"/posts/([a-z0-9\-]+?)/?$", href)
                if m and href.startswith(("../", "/")):
                    import difflib
                    real = _post_slugs()
                    if not difflib.get_close_matches(m.group(1), real, n=1, cutoff=0.6):
                        WARN.append(f"Zukunfts-Link (geplant): {os.path.relpath(page, BASE)} → {href}")
                        continue
                broken.append((os.path.relpath(page, BASE), href))
    if broken:
        CRITICAL.append(f"**{len(broken)} kaputte interne Links** (von {checked} geprüft):")
        for page, href in broken[:15]:
            CRITICAL.append(f"  - `{page}` → `{href}`")
    else:
        OK.append(f"Interne Links: {checked} geprüft, 0 kaputt.")


def post_frontmatter():
    """Liest nur das echte Frontmatter, unabhängig vom YAML-Zitatstil (#1514).

    Dieselben Grenzen und derselbe strenge SafeLoader wie vor dem Hugo-Bau:
    Ein `image` im Body oder unter `quellen` ist KEIN `cover.image`.
    Defekte Metadaten bleiben kritisch, statt als fehlendes Cover zu gelten.
    PyYAML ist bereits im hashgesperrten CI-Lock enthalten; fehlt es, darf
    der Audit nicht auf eine unzuverlässige Regex-Prüfung zurückfallen.
    """
    import yaml
    import tomllib

    for path in sorted(glob.glob(os.path.join(ROOT, "content", "posts", "*", "index.md"))):
        slug = os.path.basename(os.path.dirname(path))
        with open(path, encoding="utf-8") as fh:
            art, fm, start, fehler, _ = frontmatter_bereich(fh.read())
        try:
            if fehler or not art:
                raise ValueError(fehler or "Frontmatter fehlt")
            if art == "yaml":
                data = yaml.load(fm, Loader=strenger_loader(yaml, start))
            elif art == "toml":
                data = tomllib.loads(fm)
            else:
                data = json.loads(fm)
            if not isinstance(data, dict):
                raise ValueError("Frontmatter muss ein Objekt sein")
            cover = data.get("cover")
            if cover is None:
                cover = {}
            if not isinstance(cover, dict):
                raise ValueError("cover muss ein Objekt sein")
            for key in ("image", "alt"):
                if cover.get(key) is not None and not isinstance(cover[key], str):
                    raise ValueError(f"cover.{key} muss Text sein")
        except (ValueError, yaml.YAMLError, DoppelterSchluessel) as exc:
            # Beide Cover-Prüfungen verwenden diese Quelle; Fehler nur einmal.
            reason = (f"doppelter Schlüssel {exc.key!r}, Zeile {exc.zeile}"
                      if isinstance(exc, DoppelterSchluessel) else str(exc))
            problem = f"Frontmatter nicht prüfbar ({slug}): {reason}"
            if problem not in CRITICAL:
                CRITICAL.append(problem)
            continue
        yield slug, data, cover


def check_covers():
    missing = []
    for slug, _fm, cover in post_frontmatter():
        rel = (cover.get("image") or "").strip()
        if not rel.startswith("images/covers/"):
            continue
        full = os.path.join(ROOT, "static", rel)
        if not os.path.exists(full):
            missing.append((slug, rel + " (Original fehlt)"))
            continue
        base = rel.rsplit(".", 1)[0]
        stem = os.path.basename(base)
        variants = [f"webp/{stem}.webp", f"avif/{stem}.avif"]
        for w in ("360", "480", "620", "720"):
            variants.extend([f"webp/{w}/{stem}.webp", f"avif/{w}/{stem}.avif"])
        for variant in variants:
            if not os.path.exists(os.path.join(ROOT, "static", "images", "covers", variant)):
                missing.append((slug, f"images/covers/{variant} fehlt"))
    if missing:
        CRITICAL.append(f"**{len(missing)} Cover-Probleme:**")
        for slug, what in missing[:15]:
            CRITICAL.append(f"  - {slug}: {what}")
    elif not any(p.startswith("Frontmatter nicht prüfbar") for p in CRITICAL):
        OK.append("Covers: alle Originale + WebP/AVIF-Varianten vorhanden.")


def is_generic_alt(value: str, tag: str) -> bool:
    """Alt-Text, der das Bild nicht beschreibt (Dateiname/Kürzel/Slug)."""
    low = value.lower()
    if len(value) < 3:
        return True
    if re.search(r"\.(jpe?g|png|webp|avif|gif|svg)|images?/|covers?/", low):
        return True
    src = re.search(r"""\bsrc\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s'\"]+))""",
                    tag, re.I)
    src_value = next((g for g in src.groups() if g is not None), "") if src else ""
    stem = os.path.splitext(os.path.basename(src_value))[0].lower()
    # Dateistamm, optional mit Größen-Suffix („hero-1200", „cover_480wb")
    low_stem = re.sub(r"[-_]\d{2,4}(wb)?$", "", low)
    if stem and (low_stem == stem or low in ("bild", "image", "img", "cover",
                                             "logo", "foto", "photo", "grafik")):
        return True
    return False


# Attribute eines Tags lesen – HTML-treu statt Sonderfall-Regex.
#
# WARUM (Meldung #900, 30.10.2026): Der Hugo-Minifier schreibt `alt=""` als
# bloßes `alt` – das ist gültiges HTML mit LEEREM Wert (so parst es auch jeder
# Browser). Die alte Prüfung suchte nur `alt=` und hielt 77 dekorative
# Kartenbilder (`alt aria-hidden=true`, gerendert in
# `_partials/extend_post_content.html`) für „Bild ohne alt-Attribut". Ein
# Fehlalarm, der jede Woche erneut im Report stand und die echten Befunde
# verwässerte. Ein Attribut-Scanner unterscheidet die drei Fälle, die
# tatsächlich verschieden sind:
#   Name fehlt        → kein Alt-Text (WCAG-Verstoß, Befund)
#   Name ohne Wert    → leerer Alt-Text (nur dekorativ erlaubt)
#   Name mit Wert     → Alt-Text wird inhaltlich geprüft
_ATTRIBUT = re.compile(
    r"""\s([^\s=/>]+)(?:\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s"'=<>`]+)))?""")


def tag_attributes(tag: str) -> dict:
    """Attribute eines HTML-Starttags als {name: wert|None}.

    `None` bedeutet: Attribut steht da, hat aber keinen Wert (`alt`, `hidden`).
    Nicht vorhandene Attribute fehlen im Dict – das ist der Unterschied, auf
    den sich die Alt-Prüfung stützt.
    """
    innen = re.sub(r"^<\s*[a-zA-Z][^\s/>]*", "", tag).rstrip(">")
    attrs = {}
    for m in _ATTRIBUT.finditer(" " + innen):
        name = m.group(1).lower()
        if name in attrs:                     # HTML: das erste Vorkommen gilt
            continue
        wert = next((g for g in m.groups()[1:] if g is not None), None)
        attrs[name] = wert
    return attrs


def frontmatter_scalar(frontmatter, key, section=None):
    """Read a simple YAML frontmatter scalar with or without quotes.

    Hugo accepts both forms. The layout audit must not treat quoting style as
    proof that a cover is missing (WF-9FD5 / #1511). When ``section`` is
    supplied, only inspect direct fields of that mapping, not similarly named
    fields elsewhere in the document or in a nested child mapping.
    """
    indent = None
    if section:
        header = re.search(
            rf"^{re.escape(section)}:\s*(?:#.*)?(?:\n|$)", frontmatter, re.M)
        if not header:
            return None
        lines = []
        for line in frontmatter[header.end():].splitlines():
            if line.strip() and not line[0].isspace() and not line.lstrip().startswith("#"):
                break
            lines.append(line)
        frontmatter = "\n".join(lines)
        first_child = next((line for line in lines if line.strip() and
                            not line.lstrip().startswith("#")), None)
        if first_child is None:
            return None
        indent = re.match(r"^[ \t]+", first_child).group(0)
    prefix = re.escape(indent) if indent is not None else r"\s*"
    match = re.search(
        rf"^{prefix}{re.escape(key)}:\s*(.*?)\s*$", frontmatter, re.M)
    if not match:
        return None
    value = match.group(1).strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '\"'):
        value = value[1:-1]
        if match.group(1).strip().startswith("'"):
            value = value.replace("''", "'")
    else:
        value = re.split(r"\s+#", value, maxsplit=1)[0].rstrip()
    return value


def check_alts():
    """Alt-Texte – am GEBAUTEN Stand gemessen, nicht am Frontmatter.

    WARUM UMGEBAUT (Issue #338, 21.09.2026):
    Die alte Fassung sah nur `alt:` im Frontmatter und meldete damit einen
    ENTWURF ohne Cover als „kein alt-Text" – ein Fehlalarm, der jede Woche
    erneut ins Issue lief (ein Bild ohne Bild kann keinen Alt-Text haben,
    und Entwürfe sind nicht Teil der ausgelieferten Website).
    Jetzt gilt: geprüft wird, was Leser UND Screenreader bekommen – jedes
    `<img>` im gerenderten Inhalt. Ein leeres `alt` ist nur erlaubt, wenn das
    Bild ausdrücklich dekorativ ist (`aria-hidden="true"`/`role="presentation"`
    oder im Logo-Lockup, das seinen Namen am Link trägt).

    NACHTRAG #900 (30.10.2026): Gemessen wird am MINIFIZIERTEN Bau – deshalb
    werden Attribute gescannt (`tag_attributes`), nicht per Regex geraten.
    `alt=""` kommt dort als `alt` an und bleibt ein leerer Alt-Text, kein
    fehlender.
    """
    pages = [f for f in glob.glob(os.path.join(BASE, "**", "*.html"),
                                  recursive=True)
             if "/page/" not in f]
    missing = []
    images_checked = 0
    for page in pages:
        with open(page, encoding="utf-8", errors="ignore") as fh:
            text = fh.read()
        # nur der Inhaltsblock: Header-Logo/Footer-Deko haben eigene Verträge
        m = re.search(r"<article\b.*?</article>", text, re.S | re.I)
        body = m.group(0) if m else ""
        for img in re.finditer(r"<img\b[^>]*>", body, re.I):
            images_checked += 1
            tag = img.group(0)
            attrs = tag_attributes(tag)
            value = attrs.get("alt")
            decorative = ((attrs.get("aria-hidden") or "").strip().lower() == "true"
                          or (attrs.get("role") or "").strip().lower() == "presentation")
            if "alt" not in attrs:
                missing.append((os.path.relpath(page, BASE),
                                "Bild ohne alt-Attribut: " + tag[:80]))
                continue
            value = (value or "").strip()
            if not value and not decorative:
                missing.append((os.path.relpath(page, BASE),
                                "leeres alt ohne role/aria-hidden: " + tag[:80]))
            elif value and is_generic_alt(value, tag):
                # „Generisch" ist messbar: ein Dateiname, ein Kürzel oder ein
                # Slug-ähnliches Fragment beschreibt das Bild nicht – es ist
                # derselbe Fehler wie kein Alt-Text, nur schwerer zu sehen.
                missing.append((os.path.relpath(page, BASE),
                                f'generischer Alt-Text "{value[:40]}": ' + tag[:60]))
    if missing:
        WARN.append(f"Alt-Texte: {len(missing)} Bild(er) im Inhalt ohne "
                    "sinnvollen Alt-Text:")
        for page, what in missing[:10]:
            WARN.append(f"  - {page}: {what}")
    else:
        OK.append(f"Alt-Texte: {images_checked} Bilder im Artikel-Inhalt "
                  f"geprüft ({len(pages)} Seiten), 0 ohne Alt-Text.")

    # Frontmatter-Seite: nur VERÖFFENTLICHTE Beiträge mit Cover, aber ohne alt
    #
    # EINE QUELLE (Reparatur 20.12.2026, #1630): Hier liefen ZWEI Schleifen
    # übereinander – eine tote Rechenschleife (Regex-Parser) und darunter die
    # eigentliche Auswertung über `post_frontmatter()`. Deren `elif` las dabei
    # `cover_alt` aus der toten Schleiche: der letzte Post des Glob-Reihenfolge
    # entschied für ALLE Beiträge, ob „Cover ohne cover.alt" oder die falsche
    # Meldung „kein cover.image im Frontmatter" kam – neun SubTests der
    # Regressionssuite fielen dadurch an jedem Kalendertag (Uhr-Probe #1630).
    # Jetzt zählt nur noch, was dieselbe Schleife auch gelesen hat.
    problems, drafts_without_cover = [], []
    for slug, fm, cover in post_frontmatter():
        draft = fm.get("draft") is True
        has_cover = (cover.get("image") or "").strip().startswith("images/covers/")
        alt = (cover.get("alt") or "").strip()
        if not has_cover:
            if draft:
                drafts_without_cover.append(slug)
            elif "cover" not in fm:
                # Kein cover-Block im Frontmatter: og:image entsteht erst im
                # Build – das ist der Normalfall ohne Share-Bild (Test #1514).
                problems.append((slug, "kein cover.image im Frontmatter "
                                       "(og:image separat im Build geprüft)"))
            else:
                # cover-Block da, aber ohne brauchbares image: das Share-Bild
                # fehlt tatsächlich (Top-Level-Bildfelder kaschieren das nicht).
                problems.append((slug, "kein Cover (og:image/Share-Bild fehlt)"))
        elif not alt:
            problems.append((slug, "Cover ohne cover.alt"))
    if problems:
        WARN.append(f"Cover-Metadaten (Frontmatter): {len(problems)} Beitrag/"
                    "Beiträge mit fehlendem Cover oder Alt-Text:")
        for slug, what in problems[:10]:
            WARN.append(f"  - {slug}: {what}")
    elif not any(p.startswith("Frontmatter nicht prüfbar") for p in CRITICAL):
        OK.append(f"Cover-Alt-Texte: alle veröffentlichten Beiträge mit "
                  f"`cover.alt`; {len(drafts_without_cover)} Entwurf/Entwürfe "
                  "noch ohne Cover (Cover entsteht beim Publizieren).")


def check_schema_and_meta():
    alle = glob.glob(os.path.join(BASE, "posts", "*", "index.html"))
    # Weiterleitungsstubs (scripts/weiterleitungen.py, Marker ff-weiterleitung)
    # sind keine Inhaltsseiten: noindex, nur Verweis auf die neue Adresse,
    # ohne Beschreibung, Bild oder Article-Schema. Ihre Vollständigkeit prüft
    # weiterleitungen.py --verify gegen data/weiterleitungen.yaml. Ohne diese
    # Ausnahme meldete die Layout-Wache 114 Stubs als kritische Befunde
    # (19.10.2026, layout-audit im PR #803).
    pages, stubs = [], 0
    for page in alle:
        with open(page, encoding="utf-8", errors="ignore") as fh:
            kopf = fh.read()
        if re.search(r'<meta[^>]+name\s*=\s*["\']?ff-weiterleitung', kopf, re.I):
            stubs += 1
            continue
        pages.append(page)
    no_schema, no_og, no_meta, no_h1 = [], [], [], []
    for page in pages:
        with open(page, encoding="utf-8", errors="ignore") as fh:
            text = fh.read()
        if '"@type":"Article"' not in text and '"@type": "Article"' not in text:
            no_schema.append(os.path.basename(os.path.dirname(page)))
        if 'og:image' not in text:
            no_og.append(os.path.basename(os.path.dirname(page)))
        # QUOTE-TOLERANT (02.09.2026): minifiziert steht dort
        # `<meta name=description content="…">` – der Literal-Vergleich meldete
        # dann fälschlich "Meta-Description fehlt auf N Seiten" (FALSE-CRITICAL).
        if not re.search(r'<meta[^>]+name\s*=\s*["\']?description["\']?', text, re.I):
            no_meta.append(os.path.basename(os.path.dirname(page)))
        if re.search(r"<h1[^>]*>", text) is None:
            no_h1.append(os.path.basename(os.path.dirname(page)))
    if no_schema:
        WARN.append(f"Schema Article fehlt auf {len(no_schema)} Seiten: {', '.join(no_schema[:6])}")
    else:
        OK.append(f"Schema-JSON-LD (Article) auf allen {len(pages)} Artikel-Seiten "
                  f"({stubs} Weiterleitungsstubs ausgenommen).")
    if no_og:
        WARN.append(f"og:image fehlt auf {len(no_og)} Seiten.")
    else:
        OK.append("og:image auf allen Artikel-Seiten.")
    if no_meta:
        CRITICAL.append(f"Meta-Description fehlt auf {len(no_meta)} Seiten.")
    else:
        OK.append("Meta-Description überall vorhanden.")
    if no_h1:
        WARN.append(f"H1 fehlt auf {len(no_h1)} Seiten.")
    else:
        OK.append("H1 überall vorhanden.")


def check_hreflang():
    """hreflang-Hygiene im gebauten <head> (Issue #338, 21.09.2026).

    WARUM: Auf jeder Seite stand `hreflang="de"` DOPPELT – einmal aus dem
    versiegelten head.html (`range .AllTranslations`), einmal aus
    extend_head.html. Auf Paginierungsseiten zeigten die beiden Zeilen sogar
    auf verschiedene URLs (Abschnitts-Wurzel vs. Seiten-URL). Zwei Werte für
    eine Sprache sind ein Widerspruch; Google ignoriert den Satz dann.

    Geprüft wird deshalb:
      - CRITICAL: dieselbe Sprachangabe mehrfach auf einer Seite
        (Regressionswache – darf nie wiederkommen),
      - CRITICAL: eine Selbstreferenz, die auf eine andere URL als das
        Canonical zeigt (auf Normal-Seiten ist das immer ein Fehler),
      - WARNUNG: dasselbe auf Paginierungsseiten. Dort stammt der Wert aus
        head.html, das KRITISCH-versiegelt ist – die Behebung ist eine
        menschliche Entscheidung, gemeldet wird sie trotzdem.
    """
    pages = [f for f in glob.glob(os.path.join(BASE, "**", "*.html"),
                                  recursive=True)]
    link_pat = re.compile(r"<link\b[^>]*>", re.I)
    hreflang_pat = re.compile(r"""hreflang\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s"'=<>`]+))""", re.I)
    href_pat = re.compile(r"""href\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s"'=<>`]+))""", re.I)
    canon_pat = re.compile(r"""<link\b[^>]*rel\s*=\s*["']?canonical["']?[^>]*>""", re.I)

    duplicates, wrong_self_pager, wrong_self_other = [], [], []
    pages_with_selfref = 0
    for page in pages:
        with open(page, encoding="utf-8", errors="ignore") as fh:
            text = fh.read()
        head = re.search(r"<head\b.*?</head>", text, re.S | re.I)
        if not head:
            continue
        head = head.group(0)
        seen = {}
        for tag in link_pat.findall(head):
            lang = hreflang_pat.search(tag)
            if not lang:
                continue
            value = next((g for g in lang.groups() if g is not None), "")
            href = href_pat.search(tag)
            target = html.unescape(next((g for g in href.groups() if g is not None), "")) \
                if href else ""
            seen.setdefault(value.lower(), []).append(target)
        rel = os.path.relpath(page, BASE)
        for value, targets in seen.items():
            if len(targets) > 1:
                duplicates.append((rel, value, targets[:3]))
        canon = canon_pat.search(head)
        if canon:
            href = href_pat.search(canon.group(0))
            canonical = html.unescape(next((g for g in href.groups() if g is not None), "")) \
                if href else ""
            selfref = seen.get("de", [])
            if selfref:
                pages_with_selfref += 1
            if canonical and selfref and selfref[0] and selfref[0] != canonical:
                # Paginierungsseiten: geerbt aus head.html (versiegelt)
                if "/page/" in canonical:
                    wrong_self_pager.append((rel, selfref[0], canonical))
                else:
                    wrong_self_other.append((rel, selfref[0], canonical))

    if duplicates:
        CRITICAL.append(f"hreflang: {len(duplicates)} Seite(n) mit doppelter "
                        "Sprachangabe (Widerspruch, wird von Google ignoriert):")
        for rel, value, targets in duplicates[:8]:
            CRITICAL.append(f"  - `{rel}`: `hreflang={value}` {len(targets)}× "
                            f"→ {', '.join(t or '—' for t in targets)}")
    if wrong_self_other:
        CRITICAL.append(f"hreflang: {len(wrong_self_other)} Seite(n), auf denen "
                        "die Selbstreferenz nicht auf das Canonical zeigt:")
        for rel, target, canonical in wrong_self_other[:8]:
            CRITICAL.append(f"  - `{rel}`: hreflang={target} ≠ canonical={canonical}")
    if wrong_self_pager:
        WARN.append(f"hreflang: auf {len(wrong_self_pager)} Paginierungsseiten "
                    "zeigt das geerbte `hreflang=de` auf die Abschnitts-Wurzel "
                    "statt auf die Seite (Quelle: versiegeltes `head.html`, "
                    "Behebung = menschliche Entscheidung; `x-default` ist korrekt):")
        for rel, target, canonical in wrong_self_pager[:3]:
            WARN.append(f"  - `{rel}`: hreflang={target} ≠ canonical={canonical}")
        if len(wrong_self_pager) > 3:
            WARN.append(f"  - … und {len(wrong_self_pager) - 3} weitere")
    if not duplicates and not wrong_self_other and not wrong_self_pager:
        OK.append(f"hreflang: {len(pages)} Seiten je genau eine Angabe pro "
                  f"Sprache, Selbstreferenz = Canonical ({pages_with_selfref} "
                  "Seiten mit `de`).")
    elif not duplicates and not wrong_self_other:
        OK.append(f"hreflang: keine doppelten Sprachangaben auf {len(pages)} "
                  "Seiten; Paginierungs-Abweichung siehe Warnung.")


def check_dom_budget():
    """DOM-/Layout-Budget für JEDE gebaute Seite (Issue #338).

    Der Browser-Audit maß Kinder/Tiefe/Elemente nur auf vier Seiten. Die
    Tag-Übersicht mit 136 Kindern einer einzigen Liste und zwei Artikel auf
    der 60-Kinder-Grenze waren deshalb unsichtbar. Hier wird der ganze Baum
    vermessen – browser-treu und ohne Chrome (siehe dom_audit.py), damit die
    Zahlen auch in einem Lauf ohne Browser-Download existieren. Die Rohdaten
    gehen als JSON an den Browser-Audit, der seine echten Browser-Messwerte
    damit vergleicht (Parser-Drift wird so sichtbar).
    """
    result = dom_audit.audit_dir(BASE)
    target = os.path.abspath(DOM_JSON)
    os.makedirs(os.path.dirname(target), exist_ok=True)
    with open(target, "w", encoding="utf-8") as fh:
        json.dump(result, fh, ensure_ascii=False, indent=1)

    b, l = dom_audit.BUDGET, dom_audit.LIMIT
    rows = result["rows"]
    head = (f"DOM-Budget: {result['pages']} Seiten browser-treu vermessen "
            f"(ohne Chrome). Grenzen – Lighthouse: {l['children']} Kinder je "
            f"Element, {l['head_children']} im <head>, {l['depth']} Tiefe, "
            f"{l['elements']} Elemente; Frühwarnung: {b['children']} / "
            f"{b['head_children']} / {b['depth']} / {b['elements']}.")

    crit_pages = result["critical"]
    summary = []
    if rows:
        kids = max(rows, key=lambda r: r["maxchildren"])
        headrow = max(rows, key=lambda r: r["headchildren"])
        depth = max(rows, key=lambda r: r["depth"])
        elems = max(rows, key=lambda r: r["elements"])
        summary = [
            f"Kinder/Element: max. {kids['maxchildren']} "
            f"({kids['maxchildren_path']}) auf {kids['rel']}",
            f"Head-DOM: max. {headrow['headchildren']} Kinder "
            f"({headrow['rel']})",
            f"Tiefe: max. {depth['depth']}",
            f"Elemente: max. {elems['elements']} ({elems['rel']})",
        ]
    if crit_pages:
        CRITICAL.append(head)
        CRITICAL.append(f"{len(crit_pages)} Seite(n) über der Lighthouse-Grenze:")
        for row in crit_pages[:8]:
            for item in row["critical"]:
                CRITICAL.append(f"  - {row['rel']}: {item}")
        CRITICAL.extend(f"  · {line}" for line in summary)
    else:
        OK.append(head)
        OK.extend(f"{line} – im Budget." for line in summary)
    if result["warnings"]:
        WARN.append(f"DOM-Frühwarnung auf {len(result['warnings'])} Seite(n) "
                    "(Hinweis, kein Issue):")
        for row in result["warnings"][:8]:
            for item in row["warnings"]:
                WARN.append(f"  - {row['rel']}: {item}")
    return result


def check_chunker_contract():
    """Vertrag der Text-Teilung (sectioned_content.html) im gebauten HTML.

    Die Teilung ist eine Text-Operation auf dem gerenderten Markdown: sie
    schiebt vor jede von Goldmark erzeugte H2/H3 mit `id` eine Gruppengrenze
    ein. Wäre eine solche Überschrift in einem Container (Shortcode-Box,
    Listenpunkt, Tabellenzelle), würde die Grenze den Container aufreißen –
    Layout kaputt, ohne dass eine Zählung das merkt. Deshalb prüft der Audit
    die Struktur nach: H2/H3 mit id im Artikel-Inhalt müssen direkt im
    Inhaltsblock oder in einer Gruppe liegen.
    """
    violations = []
    pages = [f for f in glob.glob(os.path.join(BASE, "**", "*.html"),
                                  recursive=True)
             if "/page/" not in f]
    checked = 0
    for page in pages:
        with open(page, encoding="utf-8", errors="ignore") as fh:
            text = fh.read()
        if "ff-content-chunk" not in text:
            continue
        root, _nodes = dom_audit.parse_document(text)
        if root is None:
            continue
        stack = [(root, ())]
        while stack:
            node, chain = stack.pop()
            parent = chain[-1] if chain else None
            if node.tag in ("h2", "h3"):
                in_content = any(
                    "md-content" in a.cls or "post-content" in a.cls
                    for a in chain)
                has_id = bool(node.id)
                if in_content and has_id:
                    checked += 1
                    container_ok = parent is not None and (
                        "ff-content-chunk" in parent.cls
                        or "post-content" in parent.cls
                        or "md-content" in parent.cls)
                    if not container_ok:
                        violations.append((os.path.relpath(page, BASE),
                                           dom_audit.path_of(node)))
            stack.extend((child, chain + (node,)) for child in node.children)
    if violations:
        CRITICAL.append(f"Chunker-Vertrag: {len(violations)} Überschrift(en) "
                        "mit id in einem Container (Text-Teilung würde den "
                        "Container aufreißen):")
        for page, path in violations[:10]:
            CRITICAL.append(f"  - {page}: {path}")
    else:
        OK.append(f"Chunker-Vertrag: {checked} Überschriften im Artikel-"
                  "Inhalt geprüft, alle auf Blockebene (Text-Teilung greift nur "
                  "dort).")


def seiten_und_artikel():
    """(HTML-Seiten, Artikel-Seiten) des Baus – eine Zählweise für alle."""
    seiten = glob.glob(os.path.join(BASE, "**", "*.html"), recursive=True)
    artikel = glob.glob(os.path.join(BASE, "posts", "*", "index.html"))
    return seiten, artikel


def pruefe_baubasis():
    """Ist überhaupt etwas gebaut worden, das man messen kann?

    Rückgabe: (probleme, seiten, artikel). `probleme` ist leer, wenn der Bau
    messbar ist. Alles andere – fehlendes Verzeichnis, fehlende Startseite,
    zu wenige Seiten, keine Artikel – ist ein ROTER Befund und keine leere
    Messung: Der Audit behauptet sonst „alles OK" über eine Seite, die es
    nicht gibt (genau der Zustand aus Meldung #900).
    """
    if not os.path.isdir(BASE):
        return ([f"Bauverzeichnis `{BASE}` existiert nicht – erst `hugo` bauen."],
                0, 0)
    seiten, artikel = seiten_und_artikel()
    probleme = []
    if not os.path.isfile(os.path.join(BASE, "index.html")):
        probleme.append(f"`{os.path.join(BASE, 'index.html')}` fehlt – "
                        "der Bau hat keine Startseite.")
    if len(seiten) < MIN_SEITEN:
        probleme.append(f"nur {len(seiten)} HTML-Seiten gefunden "
                        f"(Mindestumfang für eine Messung: {MIN_SEITEN}).")
    if len(artikel) < MIN_ARTIKEL:
        probleme.append(f"keine Artikel-Seite unter `{BASE}/posts/` gefunden – "
                        "Artikel-Prüfungen (Schema, og:image, Alt-Texte, "
                        "Chunker) wären leer und damit wertlos.")
    return probleme, len(seiten), len(artikel)


def write_report():
    lines = ["# 📐 LAYOUT-REPORT (Layout-Automatisierung)", ""]
    lines.append("**Stand:** " + __import__("datetime").datetime.now().strftime("%Y-%m-%d %H:%M UTC"))
    lines.append("")
    # Zählung ohne Fortsetzungszeilen („  - …"): die Zahl im Kopf soll die
    # Zahl der BEFUNDE sein, nicht die Zahl der Zeilen.
    def findings(items):
        return sum(1 for i in items if not i.startswith("  -"))

    if CRITICAL:
        lines.append(f"## ❌ Kritisch ({findings(CRITICAL)})")
    if WARN:
        lines.append(f"## ⚠️ Warnungen ({findings(WARN)})")
    if OK:
        lines.append(f"## ✅ OK ({findings(OK)})")
    lines.append("")
    for section, items in (("## ❌ Kritisch", CRITICAL),
                           ("## ⚠️ Warnungen", WARN),
                           ("## ✅ OK", OK)):
        if not items:
            continue
        lines.append(section)
        lines.extend(items)
        lines.append("")
    with open(REPORT, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))
    print("\n".join(lines))




def _post_slugs():
    """Echte Post-Ordnernamen (Slugs MIT Datumspräfix, wie sie existieren)."""
    return set(os.path.basename(os.path.dirname(f))
               for f in glob.glob(os.path.join(os.path.dirname(BASE), "content", "posts", "*", "index.md")))


def _match_slugs():
    """Slugs für den Fuzzy-Match: echte Namen + Varianten ohne Datumspräfix."""
    slugs = _post_slugs()
    extra = set()
    for s in slugs:
        m = re.match(r"\d{4}-\d{2}-\d{2}-(.+)", s)
        if m:
            extra.add(m.group(1))
    return slugs | extra


def auto_fix_links():
    """--fix: Korrigiert kaputte interne /posts/-Links per Fuzzy-Match.
    Läuft gegen die CONTENT-Dateien (nicht public/)."""
    import difflib
    content_dir = os.path.dirname(BASE)  # Projektwurzel
    real_slugs = _post_slugs()      # nur echte Ordnernamen
    fixed_total = 0
    files = (glob.glob(os.path.join(content_dir, "content", "posts", "*", "index.md"))
             + glob.glob(os.path.join(content_dir, "content", "pillar", "*", "index.md")))
    for f in files:
        with open(f, encoding="utf-8") as fh:
            text = fh.read()
        changed = 0
        for m in re.finditer(r"((?:\.\./)+posts/)([a-z0-9\-]+?)(/|\])", text):
            target = m.group(2)
            if target in real_slugs:
                continue  # Ziel existiert wirklich – nichts zu tun
            # Fuzzy: finde ähnlichsten ECHTEN Ordnernamen (mit Datumspräfix).
            # get_close_matches gegen die echten Namen → nie die identische
            # (nicht existierende) Variante ohne Datum wählen.
            best = difflib.get_close_matches(target, real_slugs, n=1, cutoff=0.6)
            if best:
                new = m.group(1) + best[0] + m.group(3)
                text = text[:m.start()] + new + text[m.end():]
                fixed_total += 1
                changed += 1
                print(f"  ✓ {os.path.basename(os.path.dirname(f))}: {target} → {best[0]}")
            else:
                # Kein Match = geplanter/künftiger Artikel – als Warnung merken
                WARN.append(f"Link ohne Ziel (geplant?): {os.path.basename(os.path.dirname(f))} → {target}")
        if changed:
            with open(f, "w", encoding="utf-8") as fh:
                fh.write(text)
    if fixed_total:
        print(f"Auto-Fix: {fixed_total} Links korrigiert.")
    else:
        print("Auto-Fix: keine korrigierbaren Links.")
    return fixed_total


def _selftest() -> int:
    """Prüft das WERKZEUG, nicht die Umgebung (Befund 23.11.2026).

    WARUM ES DIESEN SELBSTTEST GIBT
    -------------------------------
    `layout_audit.py` hatte keinen. Ein Aufruf mit `--selftest` wurde still
    ignoriert und lief in den VOLLMODUS – der ohne `public/` mit „Bau
    fehlt" rot abbricht. Ergebnis: wer das Werkzeug prüfen wollte, prüfte
    das Vorhandensein eines Builds. Ein Selbsttest, der an der Umgebung
    scheitert, sagt nichts über den Code; er ist eine Umgebungsprüfung im
    Gewand einer Wachen-Prüfung.

    Hier wird stattdessen ein synthetischer Bau in ein Temp-Verzeichnis
    geschrieben und die Erkennung daran gemessen – ohne Hugo, ohne Netz.
    """
    import tempfile
    fehler: list[str] = []

    # 1) Fehlendes Bauverzeichnis ist ein Befund, keine leere Messung.
    alter_base = globals()["BASE"]
    try:
        globals()["BASE"] = os.path.join(tempfile.gettempdir(), "gibt-es-nicht-layout")
        probleme, seiten, artikel = pruefe_baubasis()
        if not probleme:
            fehler.append("fehlendes Bauverzeichnis muss ein Befund sein")
        if seiten or artikel:
            fehler.append("ohne Bau dürfen keine Seiten gezählt werden")

        # 2) Ein echter, minimaler Bau wird als messbar erkannt.
        with tempfile.TemporaryDirectory() as td:
            os.makedirs(os.path.join(td, "posts", "beispiel"), exist_ok=True)
            with open(os.path.join(td, "index.html"), "w", encoding="utf-8") as fh:
                fh.write("<html><head><title>Start</title></head><body>"
                         "<a href=\"/posts/beispiel/\">Artikel</a></body></html>")
            with open(os.path.join(td, "posts", "beispiel", "index.html"),
                      "w", encoding="utf-8") as fh:
                fh.write("<html><head><title>Artikel</title></head><body>"
                         "<h1>Ein Artikel</h1><p>Text.</p></body></html>")
            for i in range(MIN_SEITEN):
                pfad = os.path.join(td, f"seite-{i}.html")
                with open(pfad, "w", encoding="utf-8") as fh:
                    fh.write(f"<html><body>Seite {i}</body></html>")
            globals()["BASE"] = td
            probleme, seiten, artikel = pruefe_baubasis()
            if probleme:
                fehler.append(f"messbarer Bau wurde abgelehnt: {probleme}")
            if seiten < MIN_SEITEN:
                fehler.append(f"Seiten wurden nicht gezählt: {seiten}")
            if artikel < MIN_ARTIKEL:
                fehler.append(f"Artikel wurden nicht erkannt: {artikel}")

            # 3) Ein Bau ohne Startseite bleibt rot (nicht „leer, also OK").
            os.remove(os.path.join(td, "index.html"))
            probleme, _, _ = pruefe_baubasis()
            if not any("Startseite" in p for p in probleme):
                fehler.append("fehlende Startseite muss gemeldet werden")
    finally:
        globals()["BASE"] = alter_base

    if fehler:
        print("❌ LAYOUT-AUDIT-SELBSTTEST FEHLGESCHLAGEN:")
        for f in fehler:
            print("   -", f)
        return 2
    print("✅ LAYOUT-AUDIT-SELBSTTEST bestanden (Baubasis fail-closed, "
          "Seiten-/Artikel-Erkennung, Startseiten-Pflicht – ohne Hugo und Netz).")
    return 0


def main():
    if "--selftest" in sys.argv:
        return _selftest()
    if "--fix" in sys.argv:
        n = auto_fix_links()
        return 0 if n == 0 else 2
    # Fail-closed VOR jeder Einzelprüfung (Meldung #900): Ein fehlender,
    # leerer oder abgebrochener Bau ist ein roter Befund. Vorher liefen die
    # Prüfungen über 0 Seiten und meldeten „0 kaputt, alle OK" – ein grünes
    # Ergebnis ohne Messung, der gefährlichste Zustand einer Automatisierung.
    probleme, seiten, artikel = pruefe_baubasis()
    if probleme:
        CRITICAL.append("Messbarkeit: der Bau ist unvollständig – es wurde "
                        "NICHTS belastbar geprüft.")
        for p in probleme:
            CRITICAL.append(f"  - {p}")
        CRITICAL.append(f"  - Gefunden wurden {seiten} HTML-Seiten und "
                        f"{artikel} Artikel. Ein leerer oder abgebrochener Bau "
                        "ist ein roter Befund, kein grünes Ergebnis.")
        write_report()
        return 1
    check_internal_links()
    check_covers()
    check_alts()
    check_schema_and_meta()
    check_hreflang()
    check_dom_budget()
    check_chunker_contract()
    write_report()
    return 1 if CRITICAL else 0


if __name__ == "__main__":
    sys.exit(main())
