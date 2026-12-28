#!/usr/bin/env python3
"""
Generiert für jeden Blog-Artikel ein Branding-Cover (Smaragdgrün/Gelb –
Stil des Pinterest-Masterplans) und trägt es ins Frontmatter ein.

- Bilder: static/images/covers/<slug>.jpg (1000x1500, 2:3 – Pinterest-Format)
- Frontmatter: cover.image, cover.alt, cover.caption (nur falls noch keins existiert)
- Das Theme rendert das Cover im Artikel und als og:image

PREMIUM-DESIGN (Upgrade 25.08.2026, DESIGN_VERSION 3):
- Pillar-Badge: „STROM & GAS SPAREN", „INTERNET & DSL" etc. statt generisch
  (Quelle: Frontmatter `pillar:`, Fallback: Keyword-Scan von Slug/Titel)
- Gold-Zahlen im Titel („5 Tricks", „800 €", „50-30-20-Regel")
- Goldene Spar-Pille unter dem Titel – aus description/title auto-erkannt
  („bis zu 800 € …" nur MIT Spar-Kontext) ODER wörtlich via Frontmatter:
  `savings: "bis zu 300 € im Jahr sparen"` (max. ~30 Zeichen empfohlen)
- Trust-Line über dem Brand-Band, dezente Premium-Vignette im Verlauf
- Design-Drift: Ändern sich Badge/Pille/Version, rendert der nächste Lauf
  das Cover automatisch neu (Fingerprint in data/covers_manifest.json)

Nutzung:
    python3 scripts/generate_covers.py                  # neue + gedriftete Cover
    python3 scripts/generate_covers.py --force          # ALLE neu rendern
    python3 scripts/generate_covers.py --slug <slug>    # einzelnes Cover neu
"""

# ImageMath-Härtung am 28.12.2026 zurückgebaut (#1749): Der Pin trägt den
# Upstream-Fix selbst – die Eichprobe läuft auf dem Zielrunner ohne Härtung
# sauber (data/pillow_schutz_vertrag.json → `haertung_aktiv: false`). Der
# Hinweis bleibt stehen, weil die Entscheidung an den Pin gebunden ist: Wer
# unter die Fix-Fassung zurückgeht, muss die Härtung wieder einschalten –
# `scripts/pillow_wache.py` (P2/P4) meldet es sonst als Befund.

import glob
import os
from pathlib import Path
import re
import sys

BLOG_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
POSTS_DIR = os.path.join(BLOG_DIR, "content", "posts")
from post_utils import list_post_paths, slug_of, join_article  # Naht-SSOT
OUT_DIR = os.path.join(BLOG_DIR, "static", "images", "covers")
MANIFEST_PATH = os.path.join(BLOG_DIR, "data", "covers_manifest.json")

# --- Cover-Manifest (Stale-Erkennung) --------------------------------------
# data/covers_manifest.json: { "<slug>": {"title": "<Titel bei Generierung>",
#                                          "ts": "<ISO-Zeitstempel>"} }
# check_covers.py vergleicht den aktuellen Frontmatter-Titel mit dem
# Manifest-Eintrag. Weicht er ab, wurde der Titel geändert, ohne das Cover
# neu zu rendern → Cover zeigt veralteten Text (Selbstheilung: --fix).
import json
import datetime as _dt


# ----------------------------------------------------------------------
#  PROBELAUF-GRENZE (Befund 15.11.2026)
#  Ein `--dry-run`, der nur die Hälfte abschaltet, ist schlimmer als keiner:
#  Man liest „Probelauf" und bekommt trotzdem geänderte Manifeste. Deshalb
#  hängt JEDER Schreibzugriff dieses Skripts an dieser einen Prüfung – Bild,
#  Frontmatter und Manifest gleichermaßen.
# ----------------------------------------------------------------------
TROCKEN = False
UNTERDRUECKT = 0


def schreiben_erlaubt(ziel: str) -> bool:
    """Darf diese Datei geschrieben werden? (Nein im Probelauf.)"""
    global UNTERDRUECKT
    if not TROCKEN:
        return True
    UNTERDRUECKT += 1
    print(f"   [probelauf] würde schreiben: {os.path.relpath(ziel, BLOG_DIR)}")
    return False


def load_manifest():
    try:
        return json.load(open(MANIFEST_PATH, encoding="utf-8"))
    except Exception:
        return {}


def save_manifest(manifest):
    if not schreiben_erlaubt(MANIFEST_PATH):
        return
    os.makedirs(os.path.dirname(MANIFEST_PATH), exist_ok=True)
    tmp = MANIFEST_PATH + ".tmp"
    json.dump(manifest, open(tmp, "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    os.replace(tmp, MANIFEST_PATH)


def manifest_set(slug, title, design=None):
    m = load_manifest()
    entry = {"title": title,
             "ts": _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds")}
    if design is not None:
        # Design-Fingerprint (Premium 25.08.): Badge/Spar-Pille/Version.
        # Abweichung = Design-Drift → Cover wird neu gerendert.
        entry["design"] = design
    m[slug] = entry
    save_manifest(m)


# --- Farben aus dem Masterplan ---
EMERALD = (14, 90, 67)        # Smaragdgrün
EMERALD_DARK = (8, 58, 43)    # dunkleres Grün für Verlauf
GOLD = (255, 179, 0)          # Signalgelb
WHITE = (255, 255, 255)
CREAM = (240, 245, 242)

# --- Premium-Upgrade 25.08.2026 (Pinterest-Agentur-Paket) ----------------
# DESIGN_VERSION hochzählen, wenn sich das Design ändert: Der nächste Lauf
# (auch OHNE --force) rendert betroffene Cover automatisch neu (Design-Drift
# wird über data/covers_manifest.json erkannt).
DESIGN_VERSION = 3
INK = (7, 46, 34)             # tiefes Emerald (Brand-Band, Text auf Gold-Pille)
VIGNETTE = 0.14               # Premium-Tiefe: dezente Randabdunklung (0=aus)

# Pillar-Badges: Das Badge spricht die Sprache des Silos statt generisch
# „GELD SPAREN" (Fix des Befunds: DSL-Cover trug „FRUGALISMUS"-Badge).
# Quelle 1: Frontmatter-Feld `pillar:` (Single Source of Truth).
# Quelle 2 (Fallback): Keyword-Scan aus Slug+Titel, Reihenfolge = Priorität.
PILLAR_BADGES = {
    "strom-sparen": "STROM & GAS SPAREN",
    "internet-dsl": "INTERNET & DSL",
    "versicherungen": "VERSICHERUNGEN",
    "mietwagen": "GÜNSTIG REISEN",
    "konto-karten": "KONTO & FINANZEN",
    "frugalismus": "GELD SPAREN & FRUGALISMUS",
}
FALLBACK_BADGE = "GELD SPAREN & FRUGALISMUS"
BADGE_KEYWORDS = [
    (("strom", "gas", "energie", "heiz", "kwh"), "STROM & GAS SPAREN"),
    (("dsl", "internet", "wlan", "wi-fi", "fritzbox", "dns", "handy", "glasfaser"), "INTERNET & DSL"),
    (("versicherung", "kfz", "haftpflicht", "gebaeude", "gebäude", "police"), "VERSICHERUNGEN"),
    (("mietwagen", "reise", "urlaub", "flug", "hotel"), "GÜNSTIG REISEN"),
    (("girokonto", "konto", "kreditkarte", "tagesgeld", "kredit", "zins"), "KONTO & FINANZEN"),
    (("frugal", "sparen", "budget", "haushaltsbuch", "notgroschen", "50-30-20", "gehalt"), "GELD SPAREN & FRUGALISMUS"),
]

# Spar-Kontext: Nur mit einem dieser Signale darf eine Gold-Pille gerendert
# werden – Guard gegen falsche Versprechen (siehe extract_savings).
_SPAR_CTX = re.compile(
    r"spar|ersparn|bonus|prämie|praemie|cashback|rabatt|günstig|guenstig|"
    r"gratis|kostenlos|senk|reduzier|weniger|wechselbonus", re.I)

try:
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
except ImportError:
    sys.exit("FEHLER: pillow nicht installiert –  pip install pillow")

try:
    import pillow_avif  # noqa: F401 – registriert AVIF in älteren Pillow-Versionen
except ImportError:
    pass
Image.init()
AVIF_OK = "AVIF" in Image.SAVE
if not AVIF_OK:
    print("HINWEIS: kein AVIF-Encoder verfügbar – AVIF-Varianten werden "
          "übersprungen (Pillow mit AVIF-Unterstützung installieren)")


def save_modern_variants(img, out_path, force=False):
    """Erzeugt responsive JPEG/WebP/AVIF-Varianten über das zentrale
    Profi-Tool scripts/image_optimizer.py.

    Damit haben Cover-Generierung, CI-Checks und Theme-Templates exakt dieselbe
    Breiten-/Qualitätslogik für Mobile und Desktop.
    """
    try:
        from image_optimizer import optimize_cover_image
    except Exception as exc:
        print(f"WARNUNG: image_optimizer konnte nicht geladen werden: {exc}")
        return []
    return optimize_cover_image(out_path, image=img, force=force)


def load_font(size):
    """Die versionierte Schrift und das feste Layout der bestehenden Cover.

    Pillow wählt ohne ``layout_engine`` automatisch RAQM, sobald die
    Systembibliothek FriBidi vorhanden ist; sonst BASIC. Beide Renderpfade
    liefern unterschiedliche Pixel, obwohl Schrift und Pillow-Version gleich
    sind. Die bestehenden Cover wurden mit BASIC erstellt. Die explizite Wahl
    macht Generator und Herkunftsprüfung unabhängig vom Runner (Issue #1211).
    Ein System-Fallback wäre eine zweite, nicht versionierte Schriftquelle.
    """
    path = os.path.join(BLOG_DIR, "static", "fonts", "Inter-Bold.ttf")
    try:
        # Pillow sucht bei einem Dateinamen nach OSError selbständig in
        # System-Fontordnern – selbst bei einem absoluten Pfad. Ein offener
        # Stream unterbindet diesen versteckten Fallback vollständig.
        with open(path, "rb") as schrift:
            return ImageFont.truetype(schrift, size, layout_engine=ImageFont.Layout.BASIC)
    except OSError as exc:
        print(f"🛑 FONT-PACT VERLETZT: versionierte Schrift {path} nicht lesbar: {exc}")
        print("   Kein Cover wird mit einer Systemschrift gerendert. "
              "`python3 scripts/bake_fonts.py --file Inter-Bold.ttf` zuerst.")
        raise SystemExit(2) from exc


def wrap_text(text, font, max_width, draw):
    """Bricht Text in Zeilen um (max_width Pixel)."""
    words = text.split()
    lines = []
    cur = ""
    for w in words:
        test = (cur + " " + w).strip()
        if draw.textlength(test, font=font) <= max_width:
            cur = test
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


# Präpositionen/Konjunktionen, die NIE am Zeilenende stehen dürfen
# (hängende Zeilen wirken unprofessionell auf den Cover-Bildern).
NO_LINE_END = {
    "ab", "als", "am", "an", "auch", "auf", "aufs", "aus", "bei", "beim", "bis", "das", "den", "der", "die", "durch", "ein", "eine", "einer", "für", "gegen", "im", "in", "ins", "mit", "nach", "oder", "ohne", "seit", "sich", "um", "und", "unter", "vom", "von", "vor", "wegen", "zum", "zur", "zwischen", "über",
}


def wrap_text_no_hang(text, font, max_width, draw):
    """Wie wrap_text, aber ohne hängende Präpositionen am Zeilenende."""
    words = text.split()
    lines = []
    cur = ""
    for w in words:
        test = (cur + " " + w).strip()
        if draw.textlength(test, font=font) <= max_width:
            cur = test
        else:
            if cur:
                # Letztes Wort der Zeile ist eine Präposition → in nächste
                # Zeile verschieben (außer die Zeile bestünde dann nur aus
                # diesem einen Wort).
                parts = cur.split()
                if len(parts) > 1 and parts[-1].strip(":;,.!?") in NO_LINE_END:
                    lines.append(" ".join(parts[:-1]))
                    cur = parts[-1] + " " + w
                else:
                    lines.append(cur)
                    cur = w
            else:
                cur = w
    if cur:
        lines.append(cur)
    return lines


def smart_wrap(title, font, max_width, draw):
    """Semantischer Titel-Umbruch für Cover (dauerhafte Regel):

    1) BEVORZUGT nach dem ersten Doppelpunkt brechen – alle Blog-Titel
       folgen dem Muster "Hauptkeyword: Untertitel" (z. B. "Flug buchen:
       9 Tricks für günstige Flugtickets"). Der Teil vor dem Doppelpunkt
       (inkl. ":") wird zur ersten Zeile, der Rest danach umgebrochen.
    2) Fallback: Wort-Umbruch ohne hängende Präpositionen.
    """
    if ":" in title:
        head, tail = title.split(":", 1)
        head = head.strip() + ":"
        tail = tail.strip()
        # Kopf (inkl. Doppelpunkt) muss in eine Zeile passen
        if draw.textlength(head, font=font) <= max_width:
            tail_lines = wrap_text_no_hang(tail, font, max_width, draw)
            # Balance: Kopf + max. 4 Folgezeilen ist ok (Cover-Design)
            if len(tail_lines) <= 4:
                return [head] + tail_lines
    return wrap_text_no_hang(title, font, max_width, draw)


def detect_badge(pillar, slug, title):
    """Pillar-Badge bestimmen (Premium 25.08.). Quelle 1: Frontmatter
    `pillar:`. Quelle 2: Keyword-Scan aus Slug+Titel."""
    p = (pillar or "").strip().lower()
    if p in PILLAR_BADGES:
        return PILLAR_BADGES[p]
    hay = f"{slug} {title}".lower()
    for keys, label in BADGE_KEYWORDS:
        if any(k in hay for k in keys):
            return label
    return FALLBACK_BADGE


def _pill_period(text):
    """Zeitraum für die Pille erkennen (Premium-Genauigkeit: nie „im Jahr"
    behaupten, wenn „im Monat" gemeint ist). Wortgrenzen beachten – ein
    nacktes „pa" (z. B. in „sparen") ist KEIN „p. a."!"""
    if re.search(r"pro\s+jahr|im\s+jahr|j[aä]hrlich|\bp\.\s?a\.", text, re.I):
        return " im Jahr"
    if re.search(r"pro\s+monat|im\s+monat|monatlich", text, re.I):
        return " im Monat"
    return ""


def _amount_in_title(candidate, title):
    """True, wenn die im Pillen-Text genannte Zahl+Einheit bereits (fast
    wörtlich) im Titel steht – dann entfällt die Pille, denn der Titel
    hebt den Betrag ohnehin GOLD hervor (Doppelung = unprofessionell)."""
    m = re.search(r"(\d[\d\.\,]*)\s*(€|%)", candidate or "")
    if not (m and title):
        return False
    return bool(re.search(re.escape(m.group(1)) + r"\s*" + re.escape(m.group(2)), title))


def extract_savings(title, description, explicit=None):
    """Konkrete Spar-Zahl für die Gold-Pille (Premium-Hebel Nr. 1).

    Priorität:
      1) Frontmatter `savings:` – wird WÖRTLICH übernommen (volle Kontrolle,
         z. B. `savings: "bis zu 300 € im Jahr sparen"`).
      2) Auto-Erkennung in description/title: „bis zu 800 €" bzw.
         „bis zu 40 Prozent" NUR mit Spar-/Wert-Kontext (Guard gegen falsche
         Versprechen – aus „Tarif ab 9,99 €" wird nie ein Spar-Claim).
         Zins-Kontext wird als Rendite-Pille („… Zinsen") gerendert.
         Zeitraum („im Jahr"/„im Monat") wird präzise übernommen.
    Dedupe-Regel: Steht der Betrag bereits im Titel, gibt es KEINE Pille.
    Rückgabe: kurzer Pillen-Text (max. ~32 Zeichen) oder None."""
    if explicit and explicit.strip():
        pill = explicit.strip()
        return None if _amount_in_title(pill, title) else pill
    for text in (description or "", title or ""):
        if not text:
            continue
        pill = None
        m = re.search(r"bis\s+zu\s+(\d[\d\.\,]*)\s*€", text, re.I)
        if m:
            if re.search(r"zins", text, re.I) and not _SPAR_CTX.search(text):
                pill = f"bis zu {m.group(1)} € Zinsen"
            elif _SPAR_CTX.search(text):
                pill = f"bis zu {m.group(1)} €{_pill_period(text)} sparen"
        else:
            m = re.search(r"bis\s+zu\s+(\d[\d\.\,]*)\s*(?:%|prozent)", text, re.I)
            if m and re.search(r"zins", text, re.I):
                pill = f"bis zu {m.group(1)} % Zinsen"
            elif m and _SPAR_CTX.search(text):
                pill = f"bis zu {m.group(1)} % sparen"
        if pill:
            if _amount_in_title(pill, title):
                continue   # Betrag steht schon gold im Titel → keine Pille
            return pill
    return None


# Wörter, vor denen eine Zahl auf dem Cover GOLD gesetzt wird
# („5 Tricks", „7 Gewohnheiten" – die Listen-Zahl ist der Blickfang).
EMPH_FOLLOW = {
    "tricks", "tipps", "schritte", "gewohnheiten", "fehler", "wege", "regel",
    "regeln", "fragen", "fakten", "gründe", "gruende", "methoden", "ideen",
    "hacks", "fallen", "geheimnisse", "signale", "checkliste", "punkte",
    "gründen", "energiediebe", "kostenfallen", "schritte",
}
_NUM_TOKEN = re.compile(r"\d+(?:[\.,:/\-–]\d+)*(?:\s*[€%])?")


def title_tokens(line):
    """Zerlegt eine Titelzeile in (wort, ist_gold)-Tokens (Premium 25.08.).

    Gold werden: „300 €" / „40 %" (Zahl + Einheit), Listen-Zahlen vor
    Schlüsselwörtern („5 Tricks") und Bindestrich-Serien wie „50-30-20-Regel".
    """
    words = line.split(" ")
    cores = [w.strip(":;,.!?()“„”\"'") for w in words]
    gold = [False] * len(words)
    for i, core in enumerate(cores):
        nxt = cores[i + 1].lower() if i + 1 < len(words) else ""
        if _NUM_TOKEN.fullmatch(core):
            if core.endswith(("€", "%")):
                gold[i] = True
            elif nxt in ("€", "%", "prozent", "euro"):
                gold[i] = True
            elif nxt in EMPH_FOLLOW:
                gold[i] = True
        elif core == "€" and i > 0 and _NUM_TOKEN.fullmatch(cores[i - 1]):
            gold[i] = True
        elif re.fullmatch(r"\d+(?:-\d+)+-[A-Za-zÄÖÜäöüß]+", core):
            gold[i] = True   # „50-30-20-Regel" komplett golden
    return list(zip(words, gold))


def _herkunft_markieren(out_path):
    """Schreibt `DigitalSourceType=algorithmicMedia` in die fertige JPG.

    Bewusst fehlertolerant: Eine fehlende Schrift oder ein voller Datenträger
    darf die Cover-Produktion nicht anhalten (C34 – erst liefern). Der Beleg
    wird ohnehin nachgelagert geprüft (`scripts/ki_cover_herkunft.py
    --pruefen` meldet ein Cover ohne Markierung als Befund).
    """
    try:
        from ki_bild_markierung import paket_bauen, schreiben
        schreiben(Path(out_path), paket_bauen(
            "algorithmicMedia",
            werkzeug="generate_covers.py (Pillow, deterministisch)",
            hinweis="Cover von FranksFinanzcheck – deterministisch "
                    "gezeichnet, kein KI-Bildmodell"))
    except Exception as exc:  # pragma: no cover – Umgebung, nicht Inhalt
        print(f"  ⚠ Herkunftsmarkierung nicht geschrieben ({type(exc).__name__}: {exc})")


def make_cover(title, slug, out_path, force=False, badge=None, savings=None):
    W, H = 1000, 1500
    # Vertikaler Verlauf Smaragdgrün → dunkel + dezente Premium-Vignette
    # (Randabdunklung für Tiefe). WICHTIG: Farben werden VORMISCHEND
    # berechnet – kein Alpha (siehe Punktmuster-Lektion unten)!
    img = Image.new("RGB", (W, H))
    px = img.load()
    for y in range(H):
        t = y / H
        r = EMERALD[0] + (EMERALD_DARK[0] - EMERALD[0]) * t
        g = EMERALD[1] + (EMERALD_DARK[1] - EMERALD[1]) * t
        b = EMERALD[2] + (EMERALD_DARK[2] - EMERALD[2]) * t
        dy = 2.0 * y / H - 1.0
        for x in range(W):
            dx = 2.0 * x / W - 1.0
            f = 1.0 - VIGNETTE * (dx * dx + dy * dy) / 2.0
            px[x, y] = (int(r * f), int(g * f), int(b * f))

    d = ImageDraw.Draw(img)

    # KEIN Punktmuster mehr (Frank 12.08., Runde 2: Punkte stoeren → raus).
    # Lektion: alpha=(255,255,255,18) wurde im RGB-Modus still verworfen und
    # renderte die Dots KNALLWEISS statt dezent. Konsequent FLAECHENFREI.
    #
    # Profi-Hierarchie (Pinterest-Look): Pillar-Badge oben (semantisch
    # statt dekorativ) → Titel Mitte (mit Gold-Zahlen) → Spar-Pille →
    # Trust-Line → Marke unten im Signet-Band.
    badge_txt = badge or FALLBACK_BADGE
    badge_font = load_font(26)
    btw = d.textlength(badge_txt, font=badge_font)
    for bsize in (26, 24, 22, 20):
        badge_font = load_font(bsize)
        btw = d.textlength(badge_txt, font=badge_font)
        if btw + 2 * 30 <= W - 160:
            break
    bth = badge_font.size
    pad_x, pad_y = 30, 13
    bw_box, bh_box = btw + 2 * pad_x, bth + 2 * pad_y
    bx0 = (W - bw_box) / 2
    badge_y = 150
    d.rounded_rectangle([bx0, badge_y, bx0 + bw_box, badge_y + bh_box],
                        radius=bh_box / 2, outline=GOLD, width=3)
    d.text((bx0 + pad_x, badge_y + pad_y - 4), badge_txt, font=badge_font, fill=GOLD)

    # Brand-Zone unten: tiefes, fast schwarzes Emerald-Band + klare
    # Wortmarke mit goldenem Haeckchen-Signet (FinanzCHECK!).
    # ACHTUNG Brand-Gate (check_covers.py C2/C2b): Positionen von Band,
    # Gold-Linie, Haeckchen und „check" hier NICHT veraendern!
    band_y0 = H - 300
    d.rectangle([0, band_y0, W, H], fill=INK)                     # sehr tiefes Gruen
    d.line([(0, band_y0), (W, band_y0)], fill=GOLD, width=6)     # kraeftige Gold-Fuehrung

    brand_font = load_font(68)
    part1, part2 = "FranksFinanz", "check"
    w1 = d.textlength(part1, font=brand_font)
    w2 = d.textlength(part2, font=brand_font)
    sign = 56                       # Hoehe des Haeckchen-Signets
    gap = 28
    total_w = sign + gap + w1 + w2
    x0 = (W - total_w) / 2
    cy = band_y0 + (H - band_y0) // 2 + 8
    # Goldenes Haeckchen mit rundem Gelenk (joint="curve") als Logo-Zeichen
    hx, hy = x0, cy - sign // 2
    d.line([(hx + 4, hy + sign * 0.54),
            (hx + sign * 0.42, hy + sign - 5),
            (hx + sign, hy + 2)],
           fill=GOLD, width=12, joint="curve")
    # Wortmarke, vertikal auf das Haeckchen zentriert
    ty = cy - brand_font.size * 0.66
    d.text((x0 + sign + gap, ty), part1, font=brand_font, fill=WHITE)
    d.text((x0 + sign + gap + w1, ty), part2, font=brand_font, fill=GOLD)

    # Titel (zentriert, automatischer Umbruch, Skalierung)
    title_font = load_font(78)
    margin = 90
    max_w = W - 2 * margin

    # Skaliere Schriftgröße: ZIEL max. 3 Zeilen (gute Balance, kompakte
    # Covers) UND keine Zeile breiter als max_w (lange Wörter wie
    # „Reisekrankenversicherung:“ dürfen NICHT über den Rand laufen).
    # smart_wrap bricht semantisch um (bevorzugt nach dem Doppelpunkt).
    # Fallback: nie mehr als 6 Zeilen (sehr lange Titel).
    for size in (78, 68, 58, 50, 44, 38, 32):
        title_font = load_font(size)
        lines = smart_wrap(title, title_font, max_w, d)
        # Abbruch nur, wenn ALLE Zeilen in die Breite passen
        if len(lines) <= 3 and all(d.textlength(l, font=title_font) <= max_w for l in lines):
            break
    if len(lines) > 6 or any(d.textlength(l, font=title_font) > max_w for l in lines):
        # Letzte Rettung: kleinste Schrift, längste Wörter ggf. hart trennen
        title_font = load_font(32)
        lines = smart_wrap(title, title_font, max_w, d)
        if any(d.textlength(l, font=title_font) > max_w for l in lines):
            # Wort-Hyphenation als allerletzte Option (nur bei Übergrößen)
            lines = wrap_text_no_hang(title, title_font, max_w, d)

    # ABSOLUTE-CLIP-PROOF (26.08.2026): Der Cover-Text darf NIEMALS aus
    # dem Bild laufen. Selbst wenn Wort-Umbruch scheitert (ein einziges
    # Wort > max_w), wird die Zeile zeichenweise getrennt. Dies ist die
    # allerletzte Notstufe – bei den üblichen Titeln (≤ 60 Zeichen,
    # safe_title_cut) wird sie nie erreicht.
    for i, l in enumerate(lines):
        if d.textlength(l, font=title_font) > max_w:
            parts, cur = [], ""
            for ch in l:
                if cur and d.textlength(cur + ch, font=title_font) > max_w:
                    parts.append(cur)
                    cur = ch
                else:
                    cur += ch
            if cur:
                parts.append(cur)
            lines[i:i + 1] = parts

    line_h = int(title_font.size * 1.25)
    total_h = len(lines) * line_h

    # Trust-Line (Premium 25.08.): E-E-A-T direkt über dem Brand-Band.
    # Wird nur gezeichnet, wenn Titel+Pille genug Abstand lassen.
    trust_font = load_font(26)
    trust_txt = "UNABHÄNGIG · VERSTÄNDLICH · MIT ECHTEN ZAHLEN"
    trust_sign = 26
    trust_gap = 16
    ttw = d.textlength(trust_txt, font=trust_font)
    trust_total = trust_sign + trust_gap + ttw
    trust_y = band_y0 - 70

    # Spar-Pille vorbereiten (Premium-Hebel Nr. 1: die konkrete Euro-Zahl)
    pill_text = (savings or "").strip()
    pill_font = None
    if pill_text:
        for psize in (58, 52, 46, 40, 34):
            pf = load_font(psize)
            if d.textlength(pill_text, font=pf) + 2 * 46 <= W - 160:
                pill_font = pf
                break
    pill_gap = 58 if pill_font else 0
    pill_box_h = (pill_font.size + 2 * 22) if pill_font else 0

    # Gesamtblock (Titel + Pille) optisch zentriert in der Zone zwischen
    # Badge und Trust-Line:
    zone_top = badge_y + bh_box + 26        # Badge (endet ~y=202) + Luft
    zone_bottom = trust_y - 30              # oberhalb der Trust-Line
    block_h = total_h + pill_gap + pill_box_h
    # CLAMP (26.08.2026): Bei pathologisch hohen Blöcken (sehr viele
    # Zeilen + Pille) darf der Block die Zone nicht nach OBEN verlassen –
    # sonst würde der obere Titeltext unter das Badge laufen/abgeschnitten.
    y_start = max((zone_top + zone_bottom) // 2 - block_h // 2, zone_top + 4)

    # Titel zeichnen – mit GOLD-Akzenten auf Zahlen („5 Tricks", „800 €"),
    # Premium-Blickfang im Feed. Wortweise, damit die Zentrierung exakt bleibt.
    sp = d.textlength(" ", font=title_font)
    y_text = y_start
    for line in lines:
        toks = title_tokens(line)
        widths = [d.textlength(wd, font=title_font) for wd, _ in toks]
        line_w = sum(widths) + sp * (len(toks) - 1)
        x = (W - line_w) / 2
        for (wd, gld), wpx in zip(toks, widths):
            d.text((x, y_text), wd, font=title_font,
                   fill=GOLD if gld else WHITE)
            x += wpx + sp
        y_text += line_h

    content_bottom = y_text - 24

    # Goldene Spar-Pille unter dem Titel (mit Solid-Schatten, KEIN Alpha!)
    if pill_font:
        pt_w = d.textlength(pill_text, font=pill_font)
        px_pad, py_pad = 46, 20
        pw, ph = pt_w + 2 * px_pad, pill_font.size + 2 * py_pad
        cx0 = (W - pw) / 2
        py0 = y_text + pill_gap - 24
        d.rounded_rectangle([cx0, py0 + 7, cx0 + pw, py0 + ph + 7],
                            radius=ph / 2, fill=(5, 36, 27))
        d.rounded_rectangle([cx0, py0, cx0 + pw, py0 + ph],
                            radius=ph / 2, fill=GOLD)
        d.text((cx0 + px_pad, py0 + py_pad - 3), pill_text,
               font=pill_font, fill=INK)
        content_bottom = py0 + ph + 7

    # Trust-Line zeichnen (nur wenn kein Overlap mit Titel/Pille)
    if trust_y > content_bottom + 26:
        tx0 = (W - trust_total) / 2
        cyy = trust_y
        d.line([(tx0 + 3, cyy + trust_sign * 0.52),
                (tx0 + trust_sign * 0.42, cyy + trust_sign - 4),
                (tx0 + trust_sign, cyy + 1)],
               fill=GOLD, width=6, joint="curve")
        d.text((tx0 + trust_sign + trust_gap, trust_y - 3), trust_txt,
               font=trust_font, fill=CREAM)

    if not schreiben_erlaubt(out_path):
        return 0
    img.save(out_path, "JPEG", quality=88)
    # HERKUNFT IN DIE DATEI (#1028, 13.11.2026)
    # Das Cover ist deterministisch gezeichnet – kein Bildmodell, kein
    # Training. Diese Herkunft gehört in die Datei selbst und nicht nur ins
    # Frontmatter: Sie ist die einzige Angabe, die ein Herunterladen,
    # Weiterreichen oder Spiegeln überlebt. Der Aufruf ist rein additiv
    # (APP1-XMP vor den Bilddaten, kein Neukodieren) – die Pixel bleiben
    # unverändert, und weil er HIER steht, gilt er für jeden Erzeugungspfad
    # (Artikel, Pillar, Marke) und kann nicht vergessen werden.
    _herkunft_markieren(out_path)
    extra = f" [Pille: {pill_text}]" if (pill_font and pill_text) else ""
    print(f"  ✓ Cover: {os.path.basename(out_path)}{extra}")

    # Responsive Varianten + moderne Formate über das zentrale Profi-Tool.
    # Mobile: 360/480, Desktop: 620/720, Full-Fallback: 1000 WebP/AVIF.
    modern = save_modern_variants(img, out_path, force=force)
    print(f"  ✓ Responsive/Modern: {len(modern)} Varianten für {os.path.basename(out_path)}")
    # Rückgabe, damit der Aufrufer weiß, ob Varianten entstanden sind.
    # Vorher gab die Funktion `None` zurück – ein `if gemacht:` hätte immer
    # falsch geantwortet (Befund 13.11.2026 beim Umbau auf einen Schreibpfad).
    return modern


def _title_from_content(content):
    m = re.search(r'^title:\s*["\']?(.+?)["\']?\s*$', content, re.M)
    if not m:
        return None
    return re.sub(r"<[^>]+>", "", m.group(1)).strip()


# Opt-out-Zeile für Ratgeber-Covers: og:image ja, kein <link rel=preload>
PRELOAD_OPTOUT_LINE = "  preload: false   # Bild liefert og:image, nicht den LCP\n"


def ensure_cover_in_frontmatter(md_path, slug, title=None, caption=None,
                                 extra_cover_lines=""):
    """Legt Cover-Frontmatter an ODER heilt generische Alt-Texte.

    Alt-Text = Artikel-Titel (keywordreich, natürlich) – nie „Spar-Tipp: 2026…".
    `caption` optional: Pillar-Ratgeber tragen eine eigene Bildunterschrift.
    """
    with open(md_path, encoding="utf-8") as f:
        content = f.read()
    plain_title = title or _title_from_content(content) or slug.replace("-", " ")
    plain_title = re.sub(r"<[^>]+>", "", plain_title).strip()
    image_path = f"images/covers/{slug}.jpg"   # OHNE Slash: Hugo absURL + Subdir-BaseURL

    if re.search(r"^cover:", content, re.M):
        # Self-Healing #1028: cover.image auf den kanonischen Pfad normalisieren.
        # Ein Artikel, dessen Datum/Slug sich geändert hat, referenziert ggf.
        # noch ein altes Cover-JPG (anderes Datum im Dateinamen). Das korrekte
        # images/covers/<slug>.jpg wurde im selben Lauf bereits gerendert
        # (mit Herkunftsmarkierung). Der Verweis wird hierauf gebogen, damit
        # Frontmatter und Datei dauerhaft übereinstimmen – auch bei künftigen
        # Datum-/Slug-Änderungen, ohne manuellen Eingriff.
        m_img = re.search(r'^(\s*image:\s*)["\']?(.+?)["\']?\s*$', content, re.M)
        if m_img:
            alt_img = m_img.group(2).strip().strip('"').strip("'")
            if alt_img != image_path:
                content = (content[:m_img.start()]
                           + f'{m_img.group(1)}"{image_path}"'
                           + content[m_img.end():])
                if not schreiben_erlaubt(md_path):
                    return False
                with open(md_path, "w", encoding="utf-8") as f:
                    f.write(content)
                return True
        # Premium-Parität (11.09.2026): Pillar-Cover liefern og:image und das
        # Article-Bild, werden auf der Ratgeber-Seite selbst aber bewusst NICHT
        # über dem Falt gerendert – dort steht die Sparestabelle, sie ist der
        # Grund für den Klick. Ohne Opt-out hätte head.html das Cover dennoch
        # per <link rel=preload> geladen (un-genutzter Preload = Lighthouse-
        # Abzug + Bytes auf der wichtigsten Seitenklasse). Normalisierung:
        # `preload: false` in den Cover-Block, self-healing für alle Pillars.
        m_blk = re.search(r"(?m)^(cover:\n(?:[ \t]+\S.*\n?)+)", content)
        if extra_cover_lines and m_blk and "preload:" not in m_blk.group(1):
                content = (content[:m_blk.end()]
                       + extra_cover_lines
                       + content[m_blk.end():])
                if not schreiben_erlaubt(md_path):
                    return False
                with open(md_path, "w", encoding="utf-8") as f:
                    f.write(content)
                return True
        # Alt heilen wenn generisch/slug-basiert
        m_alt = re.search(r'^(\s*alt:\s*)["\']?(.+?)["\']?\s*$', content, re.M)
        if m_alt:
            old_alt = m_alt.group(2).strip()
            # Nur generische/slug-basierte Alts heilen – bewusst keywordreiche
            # Alt-Texte (z. B. szenische Beschreibungen) bleiben erhalten.
            bad = (
                old_alt.startswith("Spar-Tipp:")
                or old_alt == "Tipp von FranksFinanzcheck"
                or re.search(r"\b20\d{2}\s+0\d\s+\d{2}\b", old_alt)
                or (plain_title and len(old_alt) < 12)
            )
            if bad and plain_title:
                content = (
                    content[: m_alt.start()]
                    + f'{m_alt.group(1)}"{plain_title}"'
                    + content[m_alt.end():]
                )
                if not schreiben_erlaubt(md_path):
                    return False
                with open(md_path, "w", encoding="utf-8") as f:
                    f.write(content)
                return True
        return False
    block = (
        f"cover:\n"
        f'  image: "{image_path}"\n'
        f'  alt: "{plain_title}"\n'
        f'  caption: "{caption or "Tipp von FranksFinanzcheck"}"\n'
        + (extra_cover_lines or "")
    )
    # Nach dem Frontmatter-Ende (---) einfügen, vor der ersten Inhaltszeile
    if content.startswith("---"):
        parts = content.split("---", 2)
        if len(parts) == 3:
            content = join_article(parts[1] + block, parts[2], parts[0])
    if not schreiben_erlaubt(md_path):
        return False
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(content)
    return True


def ensure_responsive_variants(out_path, force=False):
    """Erzeugt Mobile-/Desktop-JPEGs und WebP/AVIF-Varianten für ein bestehendes
    Cover. Ohne force nur falls fehlend (Nachzieh-Funktion); mit force werden
    ALLE Varianten neu aus der (ggf. neu generierten) JPG erzeugt – wichtig,
    wenn sich die Cover-Generierung (z. B. Titel-Umbruch) geändert hat."""
    if not os.path.exists(out_path):
        return False
    img = Image.open(out_path).convert("RGB")
    modern = save_modern_variants(img, out_path, force=force)
    return bool(modern)


def pillar_paths():
    """Die 6 Pillar-Ratgeber (content/pillar/<silos>/index.md).

    Premium-Paritäts-Regel (Audit 11.09.2026): Pillar-Seiten sind die
    wertvollsten URLs der Site (Cluster-Köpfe, Affiliate-Sammler). Sie
    bekamen aber NIE ein Cover – die Cover-Pipeline kannte nur posts/.
    Folge: ohne `cover.image` kein `og:image`, kein `twitter:image`, kein
    ImageObject im Article-Schema und damit kein Bild beim Teilen auf
    Pinterest/Facebook/LinkedIn/Slack – die 6 wichtigsten Seiten der Site
    teilten sich bildlos.
    """
    out = []
    base = os.path.join(BLOG_DIR, "content", "pillar")
    if not os.path.isdir(base):
        return out
    for silo in sorted(os.listdir(base)):
        p = os.path.join(base, silo, "index.md")
        if os.path.isfile(p):
            out.append((silo, p))
    return out


def ensure_pillar_covers(force=False, only=None, protected=None):
    """Erzeugt für jeden Pillar ein 2:3-Branding-Cover + alle Varianten und
    trägt das Cover-Frontmatter ein. Returns (covers, frontmatter, variants)."""
    os.makedirs(OUT_DIR, exist_ok=True)
    covers = frontmatter = variants = 0
    for silo, path in pillar_paths():
        slug = f"pillar-{silo}"
        if only and slug != only:
            continue
        with open(path, encoding="utf-8") as f:
            content = f.read()
        title = (_title_from_content(content) or silo.replace("-", " ")).strip()
        title = re.sub(r"<[^>]+>", " ", title)
        title = (title.replace("&nbsp;", " ").replace("\u00a0", " ")
                 .replace("&amp;", "&"))
        title = re.sub(r"\s+", " ", title).strip()
        desc_m = re.search(r'^description:\s*["\']?(.+?)["\']?\s*$', content, re.M)
        savings_m = re.search(r'^savings:\s*["\']?(.+?)["\']?\s*$', content, re.M)
        # Badge = Silo-Beschriftung der Artikel-Cover → durchgängige Marke
        badge = PILLAR_BADGES.get(silo) or detect_badge(silo, slug, title)
        savings = extract_savings(title, desc_m.group(1) if desc_m else "",
                                  savings_m.group(1) if savings_m else None)
        design = {"v": DESIGN_VERSION, "badge": badge, "savings": savings or ""}
        manifest = load_manifest()
        # Drift = Design-Fingerprint ODER Titel: Ein geänderter Titel muss das
        # Cover neu rendern – sonst zeigt das JPG den alten Text (Bugfix 14.10.2026).
        drift = (manifest.get(slug, {}).get("design") != design
                 or manifest.get(slug, {}).get("title") != title)
        out_path = os.path.join(OUT_DIR, f"{slug}.jpg")
        if protected and os.path.realpath(out_path) in protected:
            print(f"  ⚠ KI-Original geschützt, Pillar-Cover nicht neu gerendert: {out_path}")
            continue
        # Gleiche Regel wie im Artikel-Pfad: genau ein Erzeugungs- und
        # Schreibzugriff. `make_cover` schreibt die Varianten selbst.
        if force or not os.path.exists(out_path) or drift:
            if make_cover(title, slug, out_path, force=force or drift,
                          badge=badge, savings=savings):
                variants += 1
            covers += 1
        elif ensure_responsive_variants(out_path, force=False):
            variants += 1
        if ensure_cover_in_frontmatter(
                path, slug, title=title,
                caption="Kompletter Ratgeber von FranksFinanzcheck",
                extra_cover_lines=PRELOAD_OPTOUT_LINE):
            frontmatter += 1
        if force or manifest.get(slug, {}).get("title") != title or drift:
            manifest_set(slug, title, design=design)
    return covers, frontmatter, variants


BRAND_COVER_SLUG = "brand-franksfinanzcheck"
BRAND_COVER_TITLE = "FranksFinanzcheck \u2013 Geld sparen leicht gemacht"
BRAND_COVER_BADGE = "FRUGALISMUS \u00b7 TARIFE \u00b7 VERSICHERUNGEN"


def ensure_brand_cover(force=False, protected=None):
    """Startseiten-Cover = og:image der Home-URL (Premium-Audit 11.09.2026).

    Die Startseite war die meistgeteilte URL der Site (Pinterest-Profil,
    Bio-Links, RSS-Channel) \u2013 und hatte als einzige Seite kein og:image.
    Ohne Bild zeigt Pinterest/Facebook/LinkedIn nur einen Text-K\u00e4stchen-
    Snippet; die Klickrate geteilter Links halbiert sich damit praktisch.
    Gleiche Marke, gleiches 2:3-Format wie die Artikelfcover.
    """
    out_path = os.path.join(OUT_DIR, f"{BRAND_COVER_SLUG}.jpg")
    made = 0
    if protected and os.path.realpath(out_path) in protected:
        print(f"  ⚠ KI-Original geschützt: {out_path}")
        return 0, 0
    variants = 0
    if force or not os.path.exists(out_path):
        variants = 1 if make_cover(BRAND_COVER_TITLE, BRAND_COVER_SLUG, out_path,
                                   force=force or not os.path.exists(out_path),
                                   badge=BRAND_COVER_BADGE, savings=None) else 0
        made = 1
    elif ensure_responsive_variants(out_path, force=force):
        variants = 1
    manifest = load_manifest()
    if force or manifest.get(BRAND_COVER_SLUG, {}).get("title") != BRAND_COVER_TITLE:
        manifest_set(BRAND_COVER_SLUG, BRAND_COVER_TITLE,
                     design={"v": DESIGN_VERSION, "badge": BRAND_COVER_BADGE,
                             "savings": ""})
    return made, variants


def _werkbank_ist_referenz() -> bool:
    """Darf dieser Lauf Belege schreiben? (Referenz-Werkbank, #1794.)

    Belege entstehen NUR auf der Werkbank, die den Bestand erzeugt. Lokal wird
    gerendert, was der Rechner hergibt – aber nicht behauptet, es sei der
    Bestand. Ein Fehler in der Abfrage gilt als „nein": Kein Beleg ist besser
    als ein Beleg von einer Werkbank, die niemand geprüft hat.
    """
    try:
        import pillow_werkbank as werkbank  # noqa: PLC0415 – Pfad steht oben
        bericht = werkbank.pruefe()
    except Exception as exc:  # noqa: BLE001 – Zweifel schreibt nicht
        print(f"   ⚠️  Werkbank nicht prüfbar ({exc.__class__.__name__}) – "
              f"keine Belege in diesem Lauf.")
        return False
    if bericht["ist_referenz"]:
        return True
    print(f"   ⚠️  Keine Belegpflege: {werkbank.kurz(bericht)} "
          f"({'; '.join(bericht.get('gruende') or [])}). Pixelmessung und "
          f"Belege gehören auf die Referenz-Werkbank "
          f"(`python3 scripts/pillow_werkbank.py --pruefen`).")
    return False


def cli_parser():
    """Echte CLI statt `"--flag" in sys.argv` (Befund 15.11.2026).

    WARUM DAS EIN BEFUND IST UND KEINE KOSMETIK:
    Bis hierher wurden die Schalter per `in sys.argv` gelesen. Ein `--help`
    fiel damit durch, galt als „kein Schalter gesetzt" und startete den
    VOLLLAUF – der nicht nur Cover rendert, sondern `data/lcp_images.json`
    und `data/fcp_images.json` neu schreibt. Ein Aufruf, der nichts tun
    sollte, veränderte also den Bestand. Dasselbe galt für jeden Tippfehler
    (`--frce`, `--slgu`): stillschweigend Volllauf statt Fehlermeldung.

    Diese CLI ist deshalb fail-closed: unbekannte Schalter sind ein Fehler
    (Exit 2), `--help` gibt Hilfe aus (Exit 0), und `--dry-run` zeigt die
    Wirkung, ohne eine einzige Datei anzufassen.
    """
    import argparse
    p = argparse.ArgumentParser(
        prog="generate_covers.py",
        description="Cover rendern, Frontmatter ergänzen, Bild-Manifeste schreiben.",
        epilog="Ohne Schalter: nur neue und gedriftete Cover. "
               "`--dry-run` ändert nie etwas.")
    p.add_argument("--force", action="store_true",
                   help="alle Cover neu rendern (ignoriert den Design-Fingerprint)")
    p.add_argument("--pillars", action="store_true",
                   help="nur die sechs Ratgeber-Cover (Premium-Parität)")
    p.add_argument("--posts-only", action="store_true",
                   help="nur Artikel, keine Ratgeber (altes Verhalten)")
    p.add_argument("--slug", metavar="SLUG", default=None,
                   help="genau ein Artikel/Cover nach Slug")
    p.add_argument("--dry-run", action="store_true",
                   help="nur zeigen, was geschähe – schreibt nichts")
    return p


def main(argv=None):
    from ki_cover_provenienz import protected_paths
    args = cli_parser().parse_args(argv)
    protected = {str(p) for p in protected_paths()}
    force = args.force
    nur_pillars = args.pillars
    nur_posts = args.posts_only
    only_slug = (args.slug or "").strip() or None
    global TROCKEN
    TROCKEN = bool(args.dry_run)
    if TROCKEN:
        print("=== PROBELAUF (--dry-run): es wird nichts geschrieben ===")
    os.makedirs(OUT_DIR, exist_ok=True)
    files = [] if nur_pillars else list_post_paths()
    covers = 0
    frontmatter = 0
    variants = 0
    for path in files:
        slug = slug_of(path)
        if only_slug and slug != only_slug:
            continue
        with open(path, encoding="utf-8") as f:
            content = f.read()
        m = re.search(r'^title:\s*["\']?(.+?)["\']?\s*$', content, re.M)
        title = (m.group(1) if m else slug).strip()
        # Vorschau darf <br>/&nbsp; für Premium-Umbruch tragen –
        # Cover-Text bleibt reiner Klartext (smart_wrap nach Doppelpunkt).
        title = re.sub(r"<[^>]+>", " ", title)
        title = (title.replace("&nbsp;", " ").replace("\u00a0", " ")
                 .replace("&amp;", "&"))
        title = re.sub(r"\s+", " ", title).strip()
        # Premium 25.08.: Pillar-Badge + Spar-Pille automatisch ableiten.
        # Frontmatter-Override: `pillar: "strom-sparen"` (Badge) und
        # `savings: "bis zu 300 € im Jahr sparen"` (Pille, wörtlich).
        desc_m = re.search(r'^description:\s*["\']?(.+?)["\']?\s*$', content, re.M)
        pillar_m = re.search(r'^pillar:\s*["\']?([\w\-]+)["\']?\s*$', content, re.M)
        savings_m = re.search(r'^savings:\s*["\']?(.+?)["\']?\s*$', content, re.M)
        badge = detect_badge(pillar_m.group(1) if pillar_m else None, slug, title)
        savings = extract_savings(title,
                                  desc_m.group(1) if desc_m else "",
                                  savings_m.group(1) if savings_m else None)
        design = {"v": DESIGN_VERSION, "badge": badge, "savings": savings or ""}
        # Drift = Design-Fingerprint ODER Titel (Titeländerung rendert neu).
        _entry = load_manifest().get(slug, {})
        design_drift = (_entry.get("design") != design
                        or _entry.get("title") != title)
        out_path = os.path.join(OUT_DIR, f"{slug}.jpg")
        if os.path.realpath(out_path) in protected:
            print(f"  ⚠ KI-Original geschützt, Cover nicht neu gerendert: {out_path}")
            continue
        # EIN SCHREIBZUGRIFF STATT ZWEI (#1028, Befund 13.11.2026)
        # `make_cover` erzeugt seit jeher die Varianten selbst
        # (`save_modern_variants` innerhalb der Funktion). Der zusätzliche
        # `ensure_responsive_variants`-Aufruf danach las die Datei erneut ein
        # und schrieb sie über `optimize_cover_image` NOCHMALS – mit anderem
        # Encoder-Pfad (Pillow öffnet und speichert neu), also byteweise
        # anderem Ergebnis bei gleichen Pixeln. Sichtbar wurde das erst, als
        # ein Herkunftsbeleg die Datei per sha256 binden sollte: Der Beleg
        # war nach dem zweiten Schreiben falsch, obwohl niemand das Bild
        # geändert hatte. Jetzt: genau ein Erzeugungspfad.
        neu_gerendert = (force or only_slug or not os.path.exists(out_path)
                         or design_drift)
        if neu_gerendert:
            varianten = make_cover(title, slug, out_path,
                                   force=force or bool(only_slug) or design_drift,
                                   badge=badge, savings=savings)
            covers += 1
            if varianten:
                variants += 1
        elif ensure_responsive_variants(out_path, force=False):
            # Nur wenn etwas FEHLT: Varianten nachziehen, Bild unangetastet.
            variants += 1
        if ensure_cover_in_frontmatter(path, slug, title=title):
            frontmatter += 1
        if only_slug or force or slug not in load_manifest():
            # Einzel-Lauf/Force: Manifest immer aktualisieren; Gesamtlauf:
            # fehlende Einträge nachtragen (Stale-Erkennung lückenlos).
            manifest_set(slug, title, design=design)
        else:
            # Auch bei bestehendem Cover: Manifest-Titel + Design-Fingerprint
            # syncen (Stale- bzw. Drift-Erkennung braucht aktuelle Werte)
            m = load_manifest()
            if m.get(slug, {}).get("title") != title or design_drift:
                manifest_set(slug, title, design=design)
    bc = bv = 0
    # Ein gezielter Artikel-Lauf darf nicht nebenbei das globale Brand-Cover
    # neu rendern. Das machte `check_covers --fix` unnötig nicht-idempotent.
    if not nur_pillars and (not only_slug or only_slug == BRAND_COVER_SLUG):
        bc, bv = ensure_brand_cover(force=force, protected=protected)
        covers += bc
        variants += bv
    pc = pf = pv = 0
    if not nur_posts:
        pc, pf, pv = ensure_pillar_covers(force=force or bool(only_slug), only=only_slug, protected=protected)
        covers += pc
        frontmatter += pf
        variants += pv
    try:
        from lcp_image_optimizer import build_manifest as build_lcp_manifest, write_manifest as write_lcp_manifest
        if schreiben_erlaubt(os.path.join(BLOG_DIR, "data", "lcp_images.json")):
            write_lcp_manifest(build_lcp_manifest())
            print("  ✓ LCP-Manifest aktualisiert (data/lcp_images.json)")
    except Exception as exc:
        print(f"WARNUNG: LCP-Manifest konnte nicht aktualisiert werden: {exc}")
    try:
        from fcp_image_optimizer import build_manifest as build_fcp_manifest, write_manifest as write_fcp_manifest
        if schreiben_erlaubt(os.path.join(BLOG_DIR, "data", "fcp_images.json")):
            write_fcp_manifest(build_fcp_manifest())
            print("  ✓ FCP-Manifest aktualisiert (data/fcp_images.json)")
    except Exception as exc:
        print(f"WARNUNG: FCP-Manifest konnte nicht aktualisiert werden: {exc}")

    if TROCKEN:
        # Ein Probelauf, der „133 Cover erstellt" meldet, obwohl nichts
        # geschrieben wurde, ist eine Falschaussage im Log. Deshalb eigene,
        # unmissverstaendliche Zeile.
        print(f"\nPROBELAUF beendet: {covers} Cover WÄREN nötig, "
              f"{frontmatter} Frontmatter-Ergänzungen und {variants} Varianten "
              f"wären nötig, {UNTERDRUECKT} Schreibzugriffe unterdrückt "
              f"({len(files)} Artikel geprüft). Es wurde NICHTS geändert.")
    else:
        print(f"\nFertig: {covers} Cover erstellt, {frontmatter} Frontmatter ergänzt, "
              f"{variants} responsive Varianten nachgezogen "
              f"(von {len(files)} Artikeln).")
        # WER RENDERT, BELEGT (24.11.2026) – der Vorgang ist zweiteilig, und
        # das war die Falle: `ki_cover_herkunft --pruefen` ist fail-closed und
        # vergleicht den Frontmatter-Beleg (cover.provenienz.sha256) mit den
        # Bytes der Datei. Dieses Skript schrieb die neuen Bytes, den Beleg
        # aber nie – vier Deploy-Läufe am 24.11. (03:31, 04:14, 04:51, 10:24)
        # starben in Schritt 36 „Cover-Herkunft", Pages `skipped`, die
        # Live-Site stand ab 03:31. Der Docstring von `heilen()` beschreibt
        # genau diesen Fehler schon vom 17.11. – er wiederholte sich, weil die
        # Belegpflege ein zweiter Befehl war, an den man denken musste.
        # Deshalb: Der Beleg wird hier nachgezogen, nicht in einem Runbook.
        # `heilen()` fasst nur an, was die Pixelmessung dieses Laufs trägt;
        # ein echtes Bild/Beleg-Auseinanderfallen bleibt hart und meldet sich.
        if covers and _werkbank_ist_referenz():
            try:
                import ki_cover_herkunft as _herkunft
                lauf = _herkunft.heilen(Path(BLOG_DIR))
                print(f"   Herkunftsbelege: {lauf['geschrieben']} nachgezogen "
                      f"({lauf['erneuert']} erneuert, {lauf['geprueft']} Cover gemessen)")
                if lauf["hart"] or lauf["fehler"]:
                    print(f"   ⚠️  Herkunft bleibt offen: {len(lauf['hart'])} harte "
                          f"Befunde, {len(lauf['fehler'])} Fehler – "
                          f"`python3 scripts/ki_cover_herkunft.py --pruefen`")
            except Exception as exc:      # pragma: no cover – Werkzeugkante
                # Kein stiller Durchmarsch: Wer nicht belegen kann, sagt es.
                print(f"   ⚠️  Herkunftsbelege NICHT nachgezogen: {exc} "
                      f"– `python3 scripts/ki_cover_herkunft.py --heilen`")


if __name__ == "__main__":
    main()
