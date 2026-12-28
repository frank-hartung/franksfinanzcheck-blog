#!/usr/bin/env python3
"""PINTEREST- + GOOGLE-SEO-HEALER (Profi-Agentur, Selbstheilung)

Zentrale Orchestrierung für Titel, Cover-Texte, Meta-Daten, Keywords,
Cover-Bilder und Pinterest-Pin-Texte – auf dem Stand 2026.

Was geheilt wird (deterministisch, idempotent):
  H1  Titel-Gate          Doppelpunkt-Konvention, Komposita, Ellipsis-Reste
  H2  Meta-Description    120–160 Zeichen, Keyword vorn, klickstark
  H3  Keywords            min. 3, kuratiert + Titelkopf; EINE Bereinigung
                          (`bereinige_keywords`): keine Verbformen, Fragmente,
                          Duplikate, Füllwörter oder unbelegte Auto-Injektionen
  H4  Cover-Alt           natürlicher Titel statt „Spar-Tipp: 2026 …"
  H5  Cover-Bilder        1000×1500 (2:3), Brand-Band, Stale-Titel → neu
  H6  Pin-SEO-Felder      pin_title (≤100, optimal 40–60), pin_description
                          (≤500, Keyword + CTA + Hashtags nach
                          scripts/pinterest_hashtags.py: max. 3, [a-z0-9],
                          Block am Ende). Gültig heißt ab 13.10.2026 (#729)
                          auch *hashtag-konform* – vorher galt ein Text mit
                          fünf Tags als „Premium" und wurde nie geheilt,
                          während der Report ihn täglich meldete.
  H7  Tags                aus dem kuratierten Register (Pinterest-/Related-Matching)

Aufruf:
  python3 scripts/pinterest_seo_healer.py              # Audit
  python3 scripts/pinterest_seo_healer.py --fix        # Selbstheilung
  python3 scripts/pinterest_seo_healer.py --fix --force-covers
  python3 scripts/pinterest_seo_healer.py --json

Exit: 0 = ok · 1 = offene Probleme · 2 = Selbsttest/Sabotage
"""
from __future__ import annotations

import datetime as _dt
import json
import os
import re
import subprocess
import sys

BLOG_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BLOG_DIR, "scripts"))

import pinterest_hashtags as ph  # noqa: E402 – Hashtag-SSOT (#729)
from post_utils import list_post_paths, slug_of, join_article  # noqa: E402
import reserve_schreibschutz as schutz  # noqa: E402  – #900
import serp_limits  # noqa: E402  (SSOT: Snippet-Fenster – keine zweite Zahl)

REPORT = os.path.join(BLOG_DIR, "PINTEREST-SEO-HEALER-REPORT.md")
DO_FIX = "--fix" in sys.argv
FORCE_COVERS = "--force-covers" in sys.argv
AS_JSON = "--json" in sys.argv

# Google SERP + Pinterest 2026
TITLE_MIN, TITLE_MAX = 30, 60
TITLE_OPT_MIN, TITLE_OPT_MAX = 50, 60
# WF-984 (01.11.2026): Hier standen DESC_MIN, DESC_MAX = 70, 160 und
# DESC_OPT_MIN, DESC_OPT_MAX = 120, 160. Das war ein ZWEITER Maßstab neben
# `serp_limits` (100–155 Zeichen UND ≤ 985 px). Das Ergebnis stand am
# 01.11.2026 in `content/posts/2026-11-01-flugverspaetung-…`: 156 Zeichen,
# 1009 px – innerhalb des Limits dieses Schreibers, außerhalb des Marktes.
# `meta_optimizer.py` hatte dieselbe Lektion am 29.10.2026 schon gelernt;
# dieser Schreiber nicht. Seit heute liest er das Fenster aus der SSOT.
DESC_MIN, DESC_MAX = serp_limits.DESC_MIN_ZEICHEN, serp_limits.DESC_MAX_ZEICHEN
DESC_OPT_MIN = serp_limits.DESC_OPT_MIN_ZEICHEN
DESC_OPT_MAX = serp_limits.DESC_MAX_ZEICHEN
PIN_TITLE_MAX = 100
PIN_TITLE_OPT = 60
PIN_DESC_MIN = 220
PIN_DESC_MAX = 500
KEYWORDS_MIN = 3
# Eine Wahrheit: die Zahl kommt aus der Hashtag-SSOT (scripts/pinterest_hashtags.py),
# nicht aus einer zweiten Konstante in dieser Datei (#729).
HASHTAG_MAX = ph.HASHTAG_MAX

STOP = {
    "der", "die", "das", "den", "dem", "des", "ein", "eine", "einer", "eines",
    "und", "oder", "mit", "ohne", "für", "fuer", "von", "vom", "zum", "zur",
    "im", "in", "am", "an", "auf", "aus", "bei", "so", "du", "dich", "dir",
    "dein", "deine", "wie", "was", "wer", "warum", "welche", "welcher",
    "ist", "sind", "wird", "werden", "kann", "kannst", "findest", "sichern",
    "tipps", "tipp", "ratgeber", "guide", "2024", "2025", "2026", "2027",
}


# ---------------------------------------------------------------------------
# Sabotage-Schutz
# ---------------------------------------------------------------------------

def _selftest() -> list[str]:
    err = []
    # WF-984 (01.11.2026): Der Schreiber hing an einem eigenen Limit (160),
    # der Markt prüft 155/985 px. Der Vorfall ist eingefroren: eine Description
    # mit 156 Zeichen darf hier nicht mehr unverändert herauskommen.
    if DESC_MAX != serp_limits.DESC_MAX_ZEICHEN:
        err.append(f"DESC_MAX {DESC_MAX} ≠ SSOT {serp_limits.DESC_MAX_ZEICHEN}")
    if DESC_OPT_MAX != serp_limits.DESC_MAX_ZEICHEN:
        err.append(f"DESC_OPT_MAX {DESC_OPT_MAX} ≠ SSOT {serp_limits.DESC_MAX_ZEICHEN}")
    vorfall = ("Flugverspätung Entschädigung sichern: Lerne deine Fluggastrechte kennen. "
               "Wir zeigen dir, wie du einfach eine Entschädigung beantragen kannst. Tipps vom Pro.")
    geheilt = extend_description(vorfall, ["Flugverspätung Entschädigung"],
                                 "Flugverspätung Entschädigung: So holst du dein Geld zurück")
    if serp_limits.befunde(geheilt, min_zeichen=0):
        err.append("extend_description liefert weiter eine Description außerhalb des Snippet-Fensters: "
                   + ", ".join(a for a, _ in serp_limits.befunde(geheilt, min_zeichen=0)))
    # Gegenprobe: ein Text, der schon im Optimum (≥ DESC_OPT_MIN) und im
    # Fenster liegt, wird NICHT angefasst. Ein kürzerer wird absichtlich
    # verlängert – das ist die Aufgabe der Funktion, kein Fehler.
    gut = ("Stromkosten senken: Tarife vergleichen, Wechselbonus sichern, Abschläge prüfen. "
           "So bleibt dein Budget planbar statt zufällig.")
    if extend_description(gut, [], "Stromkosten senken") != gut:
        err.append("extend_description verändert eine passende Description")
    if PIN_DESC_MAX != 500:
        err.append("PIN_DESC_MAX ≠ 500")
    if PIN_TITLE_MAX != 100:
        err.append("PIN_TITLE_MAX ≠ 100")
    if HASHTAG_MAX != 3:
        err.append("HASHTAG_MAX ≠ 3")
    # Doppelpunkt-Konvention
    sample = ensure_colon_title("Mehr Freiheit durch Verzicht Clevere Frugalismus Tipps")
    if ":" not in sample:
        err.append("ensure_colon_title erzeugt keinen Doppelpunkt")
    # Hashtags ASCII-only
    tags = pin_hashtags(["Frugalismus", "Geld sparen", "DSL-Tarif", "extra"])
    if any(re.search(r"[äöüßÄÖÜ]", t) for t in tags):
        err.append("Hashtags mit Umlaut")
    if len(tags) > HASHTAG_MAX:
        err.append("zu viele Hashtags")
    # Ellipsis-Strip
    if "…" in strip_ellipsis("Foo bar…"):
        err.append("strip_ellipsis defekt")
    # --- Keyword-Qualität (#1691): die drei historischen Wege sind zu ----
    # 1) Verbform aus dem Titel-Schwanz ("entscheidest" war Keyword).
    wp = keywords_from_title(
        "Wärmepumpe vs. Gasheizung 2026: So entscheidest du richtig", [])
    if "entscheidest" in [_kw_norm(k) for k in wp]:
        err.append("keywords_from_title: Verbform 'entscheidest' als Keyword erzeugt")
    # 2) Keine themenfremde Auto-Injektion mehr (Gas-Titel -> Gaspreisgarantie).
    for inj in ("Gaspreisgarantie", "Gastarif wechseln", "DSL-Vergleich",
                "Internetvertrag wechseln", "minimalistisch leben"):
        if inj in wp:
            err.append(f"keywords_from_title: Auto-Injektion '{inj}' erzeugt")
    # 3) Bestand wird bereinigt: Dublette (Bindestrich-Variante), Fragment,
    #    Füllwort mit Nummer und Verbform fallen; Textbeleg hält Generika.
    bereinigt = bereinige_keywords(
        ["DSL-Wechselbonus sichern", "DSL Wechselbonus sichern",
         "Gas Anbieter wechseln", "Gas-Anbieter wechseln jetzt",
         "Gas-Anbieter", "Geld sparen 3",
         "vergleichen", "Finanzielle Freiheit", "Finanzielle"],
        text="DSL-Wechselbonus sichern und Geld sparen mit Vergleich.")
    norms_b = [_kw_norm(k) for k in bereinigt]
    if norms_b.count("dsl wechselbonus sichern") != 1:
        err.append("bereinige_keywords: Bindestrich-Dublette nicht auf 1 gezogen")
    for muster in ("gas anbieter", "geld sparen 3", "vergleichen", "finanzielle"):
        if muster in norms_b:
            err.append(f"bereinige_keywords: '{muster}' nicht entfernt")
    waerme = bereinige_keywords(
        ["Wärmepumpe vs. Gasheizung 2026", "Wärmepumpe", "Heizkosten senken",
         "entscheidest", "Gaspreisgarantie"],
        text="Wärmepumpe oder Gasheizung? Heizkosten senken im Vergleich.")
    if "Gaspreisgarantie" in waerme or "entscheidest" in waerme:
        err.append("bereinige_keywords: Wärmepumpen-Fälle (#1691) nicht bereinigt")
    if "Heizkosten senken" not in waerme or "Wärmepumpe" not in waerme:
        err.append("bereinige_keywords: belegte Keywords wurden entfernt")
    # Erzeugung bleibt idempotent und nummernfrei.
    if bereinige_keywords(wp) != wp:
        err.append("keywords_from_title: Ergebnis nicht bereinigt-stabil")
    if any(_FILLER_RE.match(_kw_norm(k)) for k in wp):
        err.append("keywords_from_title: Füllwort mit Nummer erzeugt")
    return err


# ---------------------------------------------------------------------------
# Frontmatter-Helfer
# ---------------------------------------------------------------------------

def split_fm(content: str):
    if not content.startswith("---"):
        return "", content, content
    parts = content.split("---", 2)
    if len(parts) < 3:
        return "", content, content
    return parts[1], parts[2], content


def fm_get(fm: str, key: str) -> str:
    m = re.search(rf"^{re.escape(key)}:\s*[\"']?(.*?)[\"']?\s*$", fm, re.M)
    return (m.group(1).strip() if m else "")


def fm_get_list(fm: str, key: str) -> list[str]:
    m = re.search(rf"^{re.escape(key)}:\s*\[(.*?)\]", fm, re.M)
    if m:
        return [k.strip().strip("\"'") for k in m.group(1).split(",") if k.strip()]
    raw = fm_get(fm, key)
    if not raw:
        return []
    return [k.strip().strip("\"'") for k in raw.split(",") if k.strip()]


def fm_set(content: str, key: str, value: str, quote: bool = True) -> str:
    """Setzt/ersetzt eine Frontmatter-Zeile (einfacher Skalar)."""
    fm, body, _ = split_fm(content)
    if not fm and not content.startswith("---"):
        return content
    line = f'{key}: "{value}"' if quote else f"{key}: {value}"
    if re.search(rf"^{re.escape(key)}:", fm, re.M):
        fm2 = re.sub(rf"^{re.escape(key)}:.*$", line, fm, count=1, flags=re.M)
    else:
        fm2 = fm.rstrip("\n") + "\n" + line + "\n"
    return join_article(fm2, body)


def fm_set_list(content: str, key: str, items: list[str]) -> str:
    items = [i for i in items if i][:8]
    rendered = "[" + ", ".join(f'"{i}"' for i in items) + "]"
    fm, body, _ = split_fm(content)
    line = f"{key}: {rendered}"
    if re.search(rf"^{re.escape(key)}:", fm, re.M):
        fm2 = re.sub(rf"^{re.escape(key)}:.*$", line, fm, count=1, flags=re.M)
    else:
        fm2 = fm.rstrip("\n") + "\n" + line + "\n"
    return join_article(fm2, body)


def fm_set_cover_alt(content: str, alt: str) -> str:
    m = re.search(
        r"(^cover:\s*\n\s*image:.*?\n)(\s*alt:.*?)(\n\s*caption:)",
        content, re.M | re.S,
    )
    if not m:
        # Alt nach image-Zeile einfügen
        m2 = re.search(r"(^cover:\s*\n\s*image:.*?\n)", content, re.M)
        if not m2:
            return content
        return content[:m2.end()] + f'  alt: "{alt}"\n' + content[m2.end():]
    return content[:m.start(2)] + f'  alt: "{alt}"' + content[m.end(2):]


# ---------------------------------------------------------------------------
# Titel / Keywords / Pin-Text
# ---------------------------------------------------------------------------

def strip_ellipsis(title: str) -> str:
    t = title.strip()
    t = re.sub(r"[…\.…]{1,}$", "", t).rstrip()
    t = re.sub(r"\s+[…\.…]+\s*$", "", t).rstrip()
    # abgeschnittene Wortreste am Ende (z. B. "im Url")
    if re.search(r"\s(im|in|am|an|zu|zur|zum|der|die|das|den|dem|für|mit|ohne|und|oder)\s+\w{1,4}$", t, re.I):
        t = re.sub(r"\s+\S+$", "", t).rstrip(" –-:")
    return t.strip()


def _clean_colon_artifacts(t: str) -> str:
    """Bereinigt Doppel-Interpunktion rund um den Doppelpunkt (,: / : –)."""
    t = re.sub(r"[,;]+\s*:", ":", t)
    t = re.sub(r":\s*[–—-]+\s*", ": ", t)
    t = re.sub(r"\s+:", ":", t)
    t = re.sub(r":\s{2,}", ": ", t)
    # Erstes Wort nach ': ' großschreiben
    t = re.sub(r":\s+([a-zäöüß])", lambda m: ": " + m.group(1).upper(), t, count=1)
    return t.strip()


# Kleingeschriebene Adjektiv-/Funktionswort-Endungen, nach denen NIEMALS ein
# Doppelpunkt stehen darf (verhindert z. B. „geringeren: Monatskosten").
_NO_COLON_AFTER_LOWER = {
    "der", "die", "das", "den", "dem", "des", "ein", "eine", "einen", "einem",
    "einer", "eines", "kein", "keine", "keinen", "dein", "deine", "deinen",
    "deinem", "deiner", "ihr", "ihre", "ihren", "unser", "unsere", "für", "mit",
    "ohne", "und", "oder", "im", "in", "am", "an", "auf", "aus", "bei", "von",
    "vom", "zum", "zur", "bis", "als", "wie", "vor", "nach", "über", "unter",
    "durch", "gegen", "ums", "ans", "ins", "so", "zu",
}


def _bad_colon_head_word(word: str) -> bool:
    w = word.strip(".,;:!?–—-\"'")
    if not w:
        return True
    wl = w.lower()
    if wl in STOP or wl in _NO_COLON_AFTER_LOWER:
        return True
    # Kleingeschriebenes flektiertes Adjektiv vor Nomen (z. B. „geringeren", „cleveren")
    if w[0].islower() and re.search(r"(?:eren|erem|erer|eres|en|em|er|es|e)$", wl):
        # Infinitive auf -en wie „senken", „sparen", „wechseln" sind gültige Köpfe
        if not wl.endswith(("senken", "sparen", "wechseln", "finden", "prüfen",
                            "vergleichen", "führen", "sichern", "kündigen",
                            "planen", "rechnen", "vermeiden", "nutzen",
                            "optimieren", "reduzieren", "stoppen", "starten")):
            return True
    return False


def ensure_colon_title(title: str) -> str:
    """Erzwingt Blog-Konvention 'Hauptkeyword: Untertitel' für Cover-Umbruch.

    Regeln:
      - Titel mit ':' bleibt (nach Bereinigung von ',:' und ': –')
      - Vorhandener Gedankenstrich (' – ') oder Komma wird sauber zu ': '
      - Titel > 45 ohne ':' → semantisch teilen (nie zwischen Adjektiv & Nomen)
      - Fragezeichen-Titel: Keyword-Teil nach dem ? wird Kopf
    """
    t = strip_ellipsis(title)
    t = re.sub(r"\s{2,}", " ", t).strip()
    if ":" in t:
        return _clean_colon_artifacts(t)
    # 1) Vorhandener Gedankenstrich / Bindestrich mit Leerzeichen ("X – Y")
    m_dash = re.search(r"^(.{10,48}?)\s+[–—-]\s+(.{8,})$", t)
    if m_dash:
        head = m_dash.group(1).rstrip(" ,;–—-")
        tail = m_dash.group(2).lstrip(" ,;–—-")
        if head and tail:
            return _clean_colon_artifacts(f"{head}: {tail}")
    # 2) Vorhandenes Komma nach Keyword-Kopf ("Kleine Energiespar-Tricks, die ...")
    m_comma = re.search(r"^([^,]{10,42}),\s+(.{8,})$", t)
    if m_comma:
        head = m_comma.group(1).rstrip(" ,;–—-")
        tail = m_comma.group(2).lstrip(" ,;–—-")
        # Relativsatz-Einleitung ("die deine Kosten..." -> "Deine Kosten...")
        tail = re.sub(r"^(?:die|der|das|welche)\s+(?=(?:dein|deine|deinen|ihr|ihre|dir|dich)\b)",
                      "", tail, flags=re.I)
        if head and tail:
            return _clean_colon_artifacts(f"{head}: {tail}")
    # "X? Y" → "Y: X?" falls Y Keyword-artig
    if "?" in t:
        head, tail = t.split("?", 1)
        head, tail = head.strip(), tail.strip(" ?.-–")
        if tail and len(tail) >= 8:
            words = tail.split()
            content_w = [w for w in words if w.lower() not in STOP and len(w) > 3]
            if content_w:
                kw = " ".join(words)
                kw = re.sub(r"\b([A-ZÄÖÜ][a-zäöüß]+)\s+(Tipps|Tarif|Tarife|Vergleich|Konto|Versicherung)\b",
                            r"\1-\2", kw)
                new = _clean_colon_artifacts(f"{kw}: {head}?")
                if TITLE_MIN <= len(new) <= TITLE_MAX + 8:
                    return new
        if len(head) >= 12:
            return f"{head}?"
    # Semantische Teilung nach ~40 % der Wörter (Keyword-Kopf)
    words = t.split()
    if len(words) < 4:
        return t
    # Bevorzugt nach 2–5 Wörtern teilen, wenn erstes Segment Keyword-artig
    for cut in (2, 3, 4, 5):
        if cut >= len(words):
            break
        if _bad_colon_head_word(words[cut - 1]):
            continue
        head = " ".join(words[:cut]).rstrip(" ,;–—-")
        tail = " ".join(words[cut:]).lstrip(" ,;–—-")
        if len(head) < 12 or len(tail) < 8:
            continue
        candidate = _clean_colon_artifacts(f"{head}: {tail}")
        if len(candidate) <= TITLE_MAX + 12:
            return candidate
    # Fallback: suche einen grammatisch sauberen Schnitt nahe der Mitte
    mid = max(2, len(words) // 2)
    for idx in (mid, mid - 1, mid + 1, 2, 3):
        if 1 <= idx < len(words) and not _bad_colon_head_word(words[idx - 1]):
            head = " ".join(words[:idx]).rstrip(" ,;–—-")
            tail = " ".join(words[idx:]).lstrip(" ,;–—-")
            if head and tail:
                return _clean_colon_artifacts(f"{head}: {tail}")
    return t


def restore_known_titles(slug: str, title: str) -> str:
    """Bekannte, durch Meta-Ellipsis zerstörte Titel wiederherstellen/kürzen."""
    KNOWN = {
        "2026-08-21-haushaltsbuch-fuehren-app-excel-oder-papier":
            "Haushaltsbuch führen: App, Excel oder Stift im Vergleich",
        "2026-08-21-mietwagen-buchen-ohne-kaution-fallen-urlaub":
            "Mietwagen ohne Kautionsfallen: So sparst du im Urlaub",
        "2026-08-24-mehr-freiheit-durch-verzicht-clevere-frugalismus-tipps":
            "Frugalismus-Tipps: Mehr Freiheit durch klugen Verzicht",
        "2026-08-12-preisgarantie-gas-so-sicherst-du-dir-guenstige-tarife-fuer-2026":
            "Preisgarantie Gas: So sicherst du günstige Tarife",
    }
    if slug in KNOWN:
        return KNOWN[slug]
    if "…" in title or title.rstrip().endswith("..."):
        return ensure_colon_title(strip_ellipsis(title))
    return title


def trim_hanging_prep(title: str) -> str:
    """Entfernt hängende Präpositionen am Titelende (Cover-Look)."""
    t = title.rstrip()
    hang = {
        "für", "fuer", "mit", "ohne", "und", "oder", "im", "in", "am", "an",
        "auf", "aus", "bei", "von", "vom", "zum", "zur", "der", "die", "das",
        "den", "dem", "des", "ein", "eine", "so", "du",
    }
    parts = t.split()
    while parts and parts[-1].lower().strip(".,;:!?–-") in hang:
        parts.pop()
    return " ".join(parts).rstrip(" :–-")


def compound_fix(title: str) -> str:
    try:
        from check_titles import COMPOUND_FIXES, fix_title
        t = fix_title(title)
        for pat, repl in COMPOUND_FIXES:
            t = re.sub(pat, repl, t)
        return t
    except Exception:
        return title


def _kw_norm(s: str) -> str:
    """Normalform für Keyword-Vergleiche: klein, Umlaute gefaltet, nur Wortzeichen."""
    s = (s or "").lower()
    for a, b in (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("ß", "ss")):
        s = s.replace(a, b)
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


# Einzelwort-Keywords, die nie eine Suchanfrage sind: konjugierte Verben
# (2. Person / Imperativ, aus Titelschwänzen extrahiert: "entscheidest",
# "Vermeidest", "Beherrsche"), Infinitive als Einzelwort und nominalisierte
# Infinitive. Phrasen mit Infinitiv ("Heizkosten senken") bleiben erlaubt -
# die Regel greift nur auf Einzelwörter. Normalformen (ä->ae), daher
# case-insensitiv gegenüber der Schreibweise im Titel.
VERBFORM_SINGLE = frozenset({
    "entscheidest", "vermeidest", "beherrsche", "findest", "sparst",
    "kannst", "sicherst", "schuetzt", "bringst", "oeffnest", "zahlst",
    "wechselst", "erfaehrst", "laeuft", "gehst", "erkennst", "startest",
    "senken", "sparen", "wechseln", "finden", "pruefen", "vergleichen",
    "sichern", "schuetzen", "vermeiden", "verbessern", "fuehren",
    "stoppen", "reduzieren", "vorbereiten", "aufbessern", "wegwerfen",
    "nachruesten", "bevorraten", "heizen", "kosten", "oeffnen",
    "verbraucht",
})

# Adjektiv-Fragmente als Einzelwort ("Finanzielle", "Steuerlich"): gefunden,
# weil ein Titelwort allein in die Keywordliste rutschte. Kontextregel in
# `bereinige_keywords` (Fragment eines anderen Keywords derselben Liste).
ADJEKTIV_SINGLE = frozenset({
    "finanzielle", "finanzieller", "finanzielles", "steuerlich",
    "strategisch", "energieeffiziente", "gebrauchte", "clevere",
    "klugen", "guenstige", "guenstigen", "guenstigeren", "schnelleres",
    "schnellere", "geringeren", "realistisch", "wichtige", "wichtig",
    "energiespar", "funkloechern",
    "stabilen", "kostenloses", "guenstigsten",
})

# Die früher hart injizierten LSI-Blöcke (Gas -> "Gaspreisgarantie" etc.).
# Sie werden nicht mehr erzeugt; Bestand dahinter wird nur behalten, wenn
# die Wendung im Artikeltext (Titel/Description/Body) tatsächlich steht.
GENERISCHE_INJEKTION = frozenset({
    "gaspreisgarantie", "gastarif wechseln", "heizkosten senken",
    "dsl vergleich", "internetvertrag wechseln", "guenstiges internet",
    "frugalismus", "geld sparen", "minimalistisch leben",
    "girokonto vergleichen", "konto ohne gebuehren",
    "mietwagen buchen", "mietwagen kaution", "autovermietung tipps",
    "haushaltsbuch fuehren", "budget planen", "ausgaben tracken",
})

_FILLER_RE = re.compile(r"^geld sparen \d+$")


def bereinige_keywords(keywords: list[str], text: str = "") -> list[str]:
    """EINE Qualitätsregel für Keywords - Erzeugung und Heilung gleich.

    Entfernt (in dieser Reihenfolge, Reihenfolge der Liste bleibt):
    Füllwort-Artefakte ("Geld sparen 3"), normalisierte Dubletten
    (Bindestrich-/Leerzeichen-Varianten desselben Begriffs),
    kleingeschriebene Einzelwörter, Verbformen als Einzelwort,
    Adjektiv-Fragmente und Bindestrich-Fragmente, die nur der Anfang
    eines anderen Keywords derselben Liste sind, sowie frühere
    Auto-Injektionen ohne Beleg im übergebenen Text.
    """
    kws = [k.strip().strip("\"'") for k in (keywords or []) if k and k.strip()]
    norms = [_kw_norm(k) for k in kws]
    text_norm = f" {_kw_norm(text)} " if text else ""
    out: list[str] = []
    seen: set[str] = set()
    for k, nk in zip(kws, norms):
        if not nk or len(nk) < 3:
            continue
        if _FILLER_RE.match(nk):
            continue
        if nk in seen:
            continue
        # Einzelwort = ein Token in der Original-Schreibweise. Die
        # Normalform macht aus "Gas-Anbieter" zwei Woerter - als
        # Fragment-Regel darf das nicht zaehlen.
        is_single = " " not in k.strip()
        if is_single:
            # Deutsches Nomen steht gross; Kleinschreibung als Einzelwort
            # ist ein Extraktions-Artefakt (Verb/Adjektiv/Kleinnomen).
            if k[0].islower():
                continue
            if nk in VERBFORM_SINGLE:
                continue
            if len(nk) >= 7 and nk.endswith("est"):
                continue
            if nk in ADJEKTIV_SINGLE:
                continue
            # Bindestrich-Fragment nur bei Doppel-Redundanz: Das
            # Kopfnomen allein ("DSL-Wechselbonus" vor "DSL-Wechselbonus
            # sichern") ist ein legitimer Suchbegriff und bleibt. Erst
            # wenn zwei weitere Keywords mit demselben Anfang stehen,
            # ist das Fragment reine Wiederholung ohne Mehrwert.
            if "-" in k or "–" in k:
                treffer = {other for other in norms
                           if other != nk and other.startswith(nk + " ")}
                if len(treffer) >= 2:
                    continue
            # Bewusst kein generischer Endungs-Filter: Nomina wie
            # "Waermepumpe" enden ebenfalls auf -e. Adjektiv-Fragmente
            # stehen explizit in ADJEKTIV_SINGLE oben.
        if nk in GENERISCHE_INJEKTION and text_norm:
            # Kompakt-Vergleich: "Gas-Preisgarantie" im Text belegt
            # "Gaspreisgarantie" als Keyword (Bindestrich ist kein Themenwechsel).
            if nk.replace(" ", "") not in text_norm.replace(" ", ""):
                continue
        seen.add(nk)
        out.append(k)
    return out


def keywords_from_title(title: str, existing: list[str] | None = None) -> list[str]:
    """Keywords: kuratierte (bereinigt) + Titelkopf als Phrase + Nomen aus dem Schwanz.

    #1691: Die alte Fassung übernahm Titelwörter ungefiltert (Verbformen
    wie "entscheidest" erreichten die Liste, weil lange Wörter ab 8
    Zeichen auch kleingeschrieben durchkamen), erzeugte Bindestrich-
    Varianten als Dublette und injizierte themenfremde LSI-Blöcke
    (jeder Gas-Titel bekam "Gaspreisgarantie"). Alle drei Wege sind zu:
    Bestand läuft durch dieselbe Bereinigung, Einzelwörter kommen nur
    noch großgeschrieben aus dem Titel-Schwanz (nie aus dem Kopf, dessen
    Bestandteile sonst als Fragmente enden), und erfunden wird nichts.
    """
    title = (title or "").strip()
    out: list[str] = []
    seen: set[str] = set()

    def add(k: str):
        k = k.strip().strip("\"'")
        if not k or len(k) < 3:
            return
        nk = _kw_norm(k)
        if not nk or nk in seen:
            return
        seen.add(nk)
        out.append(k)

    # Ohne Textkontext: die Generik-Regel braucht den Body (Titel allein
    # wuerde legitime Sekundaer-Keywords verwerfen) - sie greift in
    # `heal_article` mit Titel+Description+Body. Hier zaehlen nur die
    # wortformbezogenen Regeln (Dublette, Verbform, Fragment, Fueller).
    for k in bereinige_keywords(list(existing or [])):
        add(k)

    head = title.split(":")[0].strip() if ":" in title else title
    head = re.sub(r"[?!.…]+$", "", head).strip()
    if head and _kw_norm(head) not in {_kw_norm(k) for k in out}:
        # Der Titelkopf ist als Phrase ein legitimes Keyword - auch wenn
        # er Verben enthält ("Gasrechnung senken"). Einzelwort-Regeln
        # greifen hier nicht; nur die Dubletten-Regel.
        add(head)

    tail = title.split(":", 1)[1] if ":" in title else ""
    VERBISH = {
        "schützt", "schuetzt", "sicherst", "findest", "sparst", "bringst",
        "kannst", "wichtig", "clevere", "klugen", "senken", "führen", "fuehren",
        "stoppen", "kostet", "vermeiden", "verbessern", "sichern", "schützen",
        "schuetzen", "günstigsten", "guenstigsten", "stabilen", "kostenloses",
        "sicher", "heizen", "entscheidest", "vermeidest", "beherrsche",
    }
    plain = re.sub(r"[^\wÄÖÜäöüß\s-]", " ", tail)
    for w in plain.split():
        wl = w.lower()
        if wl in STOP or wl in VERBISH or _kw_norm(w) in VERBFORM_SINGLE:
            continue
        # Nur echte Nomen-Kandidaten: grossgeschrieben und lang genug.
        # Kleingeschriebene Langwörter sind im Deutschen Verben/Adjektive.
        if not w[0].isupper() or len(w) < 8:
            continue
        add(w)

    # Letzter Ausweg statt erfundener Füllwörter mit Nummer (alter Bug:
    # "Geld sparen 3" stand eine Zeitlang als echtes Keyword im Bestand).
    if len(out) < KEYWORDS_MIN and "Geld sparen" not in out:
        add("Geld sparen")
    return bereinige_keywords(out)[:8]


def ergaenze_keywords(keywords: list[str], title: str, text: str = "",
                      headings: list[str] | None = None) -> list[str]:
    """Bereinigen + auf KEYWORDS_MIN auffuellen – nur mit Textbeleg.

    Reihenfolge der Kandidaten: Titel-Erzeugung (Kopf/Schwanz-Nomen),
    dann grossgeschriebene Nomen aus den Ueber-schriften des Bodys.
    Ein generisches Fuellwort ("Geld sparen") wird NICHT mehr erfunden,
    wenn es im Text nicht steht – lieber bleibt die Liste unter dem
    Minimum und der Audit meldet es, als dass ein unbelegtes Keyword
    im Bestand steht (#1691).
    """
    out = bereinige_keywords(keywords, text=text)
    text_norm_flat = _kw_norm(text).replace(" ", "") if text else ""

    def vorhanden(k: str) -> bool:
        return _kw_norm(k) in {_kw_norm(x) for x in out}

    def text_ok(k: str) -> bool:
        nk = _kw_norm(k)
        if nk not in GENERISCHE_INJEKTION:
            return True
        return bool(text_norm_flat) and nk.replace(" ", "") in text_norm_flat

    if len(out) < KEYWORDS_MIN:
        for cand in keywords_from_title(title, out):
            if len(out) >= KEYWORDS_MIN:
                break
            if not vorhanden(cand) and text_ok(cand):
                out.append(cand)
    if len(out) < KEYWORDS_MIN:
        for h in (headings or []):
            plain = re.sub(r"[^\wÄÖÜäöüß\s-]", " ", h)
            for w in plain.split():
                if len(out) >= KEYWORDS_MIN:
                    break
                if (w[0].isupper() and len(w) >= 8 and w.lower() not in STOP
                        and _kw_norm(w) not in VERBFORM_SINGLE
                        and _kw_norm(w) not in ADJEKTIV_SINGLE
                        and not vorhanden(w)):
                    out.append(w)
            if len(out) >= KEYWORDS_MIN:
                break
    return out[:8]


def pin_hashtags(keywords: list[str], slug: str = "") -> list[str]:
    """Max. 3 ASCII-Hashtags – die Regel liegt in scripts/pinterest_hashtags.py.

    Ein zweiter Wortlaut derselben Regel wäre genau die Bauart, die #729
    erzeugt hat (Check, Heiler und Report zählten drei verschiedene Dinge).
    """
    return ph.tags_bauen(keywords, slug, max_tags=HASHTAG_MAX)


def _ascii(s: str) -> str:
    s = s.lower()
    for a, b in (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("ß", "ss"),
                 ("Ä", "Ae"), ("Ö", "Oe"), ("Ü", "Ue")):
        s = s.replace(a, b)
    return s


def build_pin_title(title: str) -> str:
    """Pinterest-Titel ≤100, optimal ≤60, Keyword vorn."""
    t = re.sub(r"<[^>]+>", "", title).strip()
    if len(t) <= PIN_TITLE_OPT:
        return t
    if len(t) <= PIN_TITLE_MAX:
        return t
    # am Wortende kürzen
    cut = t[: PIN_TITLE_MAX - 1]
    sp = cut.rfind(" ")
    if sp > 40:
        cut = cut[:sp]
    return cut.rstrip(" ,.;:–-") + "…"


def build_pin_description(title: str, description: str, keywords: list[str], slug: str) -> str:
    """Pin-Text: *Werbung | Meta + CTA + max. 3 Hashtags (≤500)."""
    desc = (description or title).strip()
    desc = re.sub(r"\s+", " ", desc)
    # Roh-& vermeiden (Pinterest-Check P4)
    desc = desc.replace("&", "und")
    tags = pin_hashtags(keywords, slug)
    ht = ph.als_text(tags)
    cta = "Mehr Spartipps auf FranksFinanzcheck!"
    text = f"*Werbung | {desc} {cta} {ht}".strip()
    if len(text) > PIN_DESC_MAX:
        # Description kürzen, Hashtags behalten
        budget = PIN_DESC_MAX - len(f"*Werbung |  {cta} {ht}") - 1
        d2 = desc[: max(40, budget)]
        sp = d2.rfind(" ")
        if sp > 30:
            d2 = d2[:sp]
        text = f"*Werbung | {d2}… {cta} {ht}".strip()
    return text[:PIN_DESC_MAX]


def extend_description(desc: str, keywords: list[str], title: str) -> str:
    desc = (desc or "").strip()
    if not desc:
        kw = keywords[0] if keywords else title.split(":")[0]
        desc = f"{kw}: Praxis-Tipps zum Sparen – klar erklärt und sofort umsetzbar."
    # Keyword vorn
    if keywords:
        core = keywords[0]
        if core.lower() not in desc.lower() and len(core) < 40:
            desc = f"{core}: {desc}"
    addons = [
        " So sparst du jeden Monat bares Geld.",
        " Schritt für Schritt erklärt – ohne Fachchinesisch.",
        " Mit praktischen Tipps für den Alltag.",
        " Vergleiche jetzt und profitiere von fairen Konditionen.",
    ]
    for add in addons:
        if len(desc) >= DESC_OPT_MIN:
            break
        if add.strip().lower()[:18] in desc.lower():
            continue
        # Zeichenzahl allein reicht nicht: 150 Zeichen aus breiten Wörtern
        # laufen über 985 px. Geprüft wird deshalb das GANZE Fenster der SSOT,
        # bevor ein Zusatz übernommen wird.
        if not serp_limits.befunde(desc + add, min_zeichen=0):
            desc += add
    if serp_limits.befunde(desc, min_zeichen=0):
        # Kürzen an der Wortgrenze, gegen BEIDE Grenzen – dieselbe Funktion,
        # die auch `meta_optimizer` und die Wache benutzen (#925).
        gekuerzt = serp_limits.auf_snippet_kuerzen(desc, min_zeichen=0)
        if gekuerzt is not None:
            desc = gekuerzt
    return desc


# ---------------------------------------------------------------------------
# Artikel laden / heilen
# ---------------------------------------------------------------------------

def load_articles():
    arts = []
    for path in list_post_paths():
        content = open(path, encoding="utf-8").read()
        fm, body, _ = split_fm(content)
        title = fm_get(fm, "title")
        desc = fm_get(fm, "description")
        kws = fm_get_list(fm, "keywords")
        tags = fm_get_list(fm, "tags")
        pillar = fm_get(fm, "pillar")
        draft = "draft: true" in fm
        alt_m = re.search(r"^\s*alt:\s*[\"']?(.+?)[\"']?\s*$", fm, re.M)
        alt = alt_m.group(1).strip() if alt_m else ""
        cover_m = re.search(r'image:\s*[\"\']?([^\"\'\n]+)', fm)
        cover = cover_m.group(1).strip() if cover_m else ""
        pin_title = fm_get(fm, "pin_title")
        pin_desc = fm_get(fm, "pin_description")
        arts.append({
            "path": path,
            "slug": slug_of(path),
            "title": title,
            "description": desc,
            "keywords": kws,
            "tags": tags,
            "pillar": pillar,
            "draft": draft,
            "alt": alt,
            "cover": cover,
            "pin_title": pin_title,
            "pin_description": pin_desc,
            "content": content,
            "body": body,
            "fm": fm,
            # #900: `draft: true` + `reserve: true` = bytegebundener
            # Reserve-Entwurf. Der Heiler meldet, schreibt aber nicht.
            "reserve": schutz.ist_bytegebunden(content),
        })
    return arts


def audit_article(a: dict) -> list[str]:
    issues = []
    t = a["title"]
    tl = len(re.sub(r"<[^>]+>", "", t))
    dl = len(a["description"])
    if not t:
        issues.append("Titel leer")
    else:
        if tl < TITLE_MIN:
            issues.append(f"Titel zu kurz ({tl})")
        if tl > TITLE_MAX:
            issues.append(f"Titel zu lang ({tl} > {TITLE_MAX})")
        if "…" in t or t.rstrip().endswith("..."):
            issues.append("Titel mit Ellipsis (abgeschnitten)")
        if tl > 45 and ":" not in t:
            issues.append("Titel ohne Doppelpunkt (Cover-Umbruch/Pinterest)")
    if dl < DESC_MIN:
        issues.append(f"Description zu kurz ({dl})")
    elif dl > DESC_MAX:
        issues.append(f"Description zu lang ({dl})")
    if len(a["keywords"]) < KEYWORDS_MIN:
        issues.append(f"Nur {len(a['keywords'])} Keywords (min. {KEYWORDS_MIN})")
    if not a["cover"]:
        issues.append("Cover fehlt")
    else:
        cov_path = os.path.join(BLOG_DIR, "static", a["cover"])
        if not os.path.exists(cov_path):
            issues.append("Cover-Datei fehlt")
    alt = a["alt"]
    if not alt:
        issues.append("Cover-Alt fehlt")
    elif (
        alt.startswith("Spar-Tipp:")
        or alt == "Tipp von FranksFinanzcheck"
        or re.search(r"\b20\d{2}\s+0\d\s+\d{2}\b", alt)
        or "2026 08" in alt
        or len(alt) < 12
    ):
        issues.append("Cover-Alt generisch/slug-basiert")
    if not a["pin_title"]:
        issues.append("pin_title fehlt")
    elif len(a["pin_title"]) > PIN_TITLE_MAX:
        issues.append(f"pin_title zu lang ({len(a['pin_title'])})")
    if not a["pin_description"]:
        issues.append("pin_description fehlt")
    else:
        pd = a["pin_description"]
        if len(pd) > PIN_DESC_MAX:
            issues.append(f"pin_description zu lang ({len(pd)})")
        if "&" in pd:
            issues.append("pin_description enthält rohes &")
        # Hashtag-Hygiene: EINE Regel (scripts/pinterest_hashtags.py, P8).
        # Die alte Zählung `[A-Za-z0-9]+` plus Umlaut-Suche daneben konnte den
        # Umlaut-Fall nie melden (das Muster schließt Umlaute aus) – er stand
        # als #zählerstand live im Bestand (#729).
        issues.extend(ph.befunde(pd, max_tags=HASHTAG_MAX))
    return issues


def heal_article(a: dict) -> tuple[bool, list[str]]:
    """Heilt einen Artikel. Liefert (changed, actions)."""
    if a.get("reserve"):
        return False, [schutz.schutzvermerk(a.get("slug", "?"), "pinterest_seo_healer.py")]
    actions = []
    content = a["content"]
    title = a["title"]
    orig_title = title

    # H1 Titel
    title = restore_known_titles(a["slug"], title)
    title = compound_fix(title)
    title = strip_ellipsis(title)
    if len(title) > 45 and ":" not in title:
        title = ensure_colon_title(title)
    # Länge final
    if len(title) > TITLE_MAX:
        # am Doppelpunkt-Untertitel kürzen
        if ":" in title:
            head, tail = title.split(":", 1)
            budget = TITLE_MAX - len(head) - 2
            tail = tail.strip()
            if budget > 10:
                tcut = tail[:budget]
                sp = tcut.rfind(" ")
                if sp > 8:
                    tcut = tcut[:sp]
                title = f"{head.strip()}: {tcut.strip()}"
            else:
                title = head.strip()[:TITLE_MAX]
        else:
            title = title[: TITLE_MAX - 1].rstrip() + "…"
            title = ensure_colon_title(strip_ellipsis(title))
    title = trim_hanging_prep(title)
    import editorial_review_gate as _ymyl_gate
    ymyl_geschuetzt = _ymyl_gate.automatic_write_protected(a["path"])
    if ymyl_geschuetzt:
        title = orig_title
    elif title != orig_title:
        content = fm_set(content, "title", title)
        actions.append(f"Titel → {title}")

    # H3 Keywords - EINE Regel (`bereinige_keywords`, #1691): Erzeugung und
    # Heilung teilen sich dieselbe SSOT. Die frühere lokale WEAK_SINGLE-
    # Liste war eine zweite Wahrheit: Sie behielt Verbformen ab 10 Zeichen
    # ("entscheidest") und Bindestrich-Fragmente ("Gas-Anbieter"), genau
    # die Fälle aus #1691. Auto-Injektionen fallen hier ohne Textbeleg.
    volltext = title + " " + (a.get("description") or "") + " " + (a.get("body") or "")
    ueberschriften = re.findall(r"^#{2,3}\s+(.+)$", a.get("body") or "", re.M)
    # Nur bereinigen und unter KEYWORDS_MIN auffuellen - keine Expansion
    # darueber hinaus (die fruehere _is_weak-Filterung verhinderte genau
    # die schwachen Titel-Einzelwoerter, die eine Expansion erzeugte).
    kws = ergaenze_keywords(a["keywords"], title, text=volltext,
                            headings=ueberschriften)
    if kws != a["keywords"]:
        content = fm_set_list(content, "keywords", kws[:8])
        actions.append(f"Keywords → {kws[:4]}")

    # Tags aus dem kuratierten Register (Related-Matching), niemals aus
    # Keywords kopieren. Ein nicht zuordenbares Keyword bleibt ein Keyword;
    # der Heiler meldet den redaktionellen Fall statt eine neue URL-Taxonomie
    # zu erfinden.
    tags = a["tags"]
    if len(tags) < 2:
        try:
            from tag_governance import kanonische_tags
            new_tags = kanonische_tags(
                kws, pillar=a.get("pillar") or "", titel=title)
        except (FileNotFoundError, RuntimeError) as exc:
            new_tags = []
            actions.append(f"Tags offen – Register nicht sicher nutzbar ({exc})")
        if new_tags and new_tags != tags:
            content = fm_set_list(content, "tags", new_tags)
            actions.append(f"Tags kanonisiert → {new_tags}")
            tags = new_tags

    # H2 Description
    desc = a["description"]
    if not ymyl_geschuetzt and (len(desc) < DESC_OPT_MIN or len(desc) > DESC_MAX or not desc):
        new_desc = extend_description(desc, kws, title)
        if new_desc != desc:
            content = fm_set(content, "description", new_desc)
            actions.append(f"Description → {len(new_desc)} Z.")
            desc = new_desc

    # H4 Cover-Alt
    good_alt = title
    alt = a["alt"]
    # Generische/slug-basierte Alts heilen; szenische Profi-Alts behalten
    bad_alt = (
        not alt
        or alt.startswith("Spar-Tipp:")
        or alt == "Tipp von FranksFinanzcheck"
        or re.search(r"\b20\d{2}\s+0\d\s+\d{2}\b", alt)
        or "2026 08" in alt
        or len(alt) < 12
    )
    if bad_alt and good_alt:
        content = fm_set_cover_alt(content, good_alt)
        actions.append(f"Cover-Alt → {good_alt[:50]}")

    # H6 Pin-SEO (Premium 25.08.2026): Existierendes, GÜLTIGES Premium-Text-
    # material (aus pinterest_pin_text_sync.py / Masterplan) wird NICHT
    # überschrieben – nur fehlende oder ungültige Felder werden
    # deterministisch nachgeheilt.
    pin_title = build_pin_title(title)
    pin_desc = build_pin_description(title, desc, kws, a["slug"])
    # Titel: & ist erlaubt (nur Button-Beschreibungen müssen &-frei sein)
    pin_title_ok = (bool(a["pin_title"].strip())
                    and len(a["pin_title"]) <= PIN_TITLE_MAX)
    beschreibung = a["pin_description"].strip()
    # „Gültig" heißt seit #729 auch hashtag-konform: Der Text ist sonst
    # Premium-Material, das JEDEN Lauf erneut gemeldet wurde, ohne dass
    # eine Stelle ihn heilen durfte (Audit und Heilung widersprachen sich).
    pin_desc_ok = (bool(beschreibung)
                   and PIN_DESC_MIN <= len(beschreibung) <= PIN_DESC_MAX
                   and "&" not in beschreibung
                   and ph.ist_konform(beschreibung, max_tags=HASHTAG_MAX))
    if not pin_title_ok:
        content = fm_set(content, "pin_title", pin_title)
        actions.append("pin_title gesetzt")
    else:
        pin_title = a["pin_title"].strip()  # Premium-Text behalten
    if not pin_desc_ok:
        # Minimale Heilung zuerst: Lesbarer Premium-Text bleibt stehen, nur
        # der Hashtag-Block wird geordnet (kappen/normalisieren). Erst wenn
        # der Text selbst unbrauchbar ist (Länge, rohes &), wird er neu
        # gebaut – ein Heiler darf nie mehr wegwerfen als den Defekt.
        minimal, aenderungen = ph.heile(beschreibung, max_tags=HASHTAG_MAX)
        if (beschreibung and aenderungen and minimal != beschreibung
                and PIN_DESC_MIN <= len(minimal) <= PIN_DESC_MAX
                and "&" not in minimal and ph.ist_konform(minimal, max_tags=HASHTAG_MAX)):
            pin_desc = minimal
            content = fm_set(content, "pin_description", pin_desc)
            actions.append("pin_description Hashtags geheilt (" + "; ".join(aenderungen) + ")")
        else:
            content = fm_set(content, "pin_description", pin_desc)
            actions.append("pin_description gesetzt")
    else:
        pin_desc = beschreibung  # Premium-Text behalten

    # Cover-Pfad sicherstellen
    if not a["cover"]:
        image_path = f"images/covers/{a['slug']}.jpg"
        # cover-Block anlegen
        fm, body, _ = split_fm(content)
        if "cover:" not in fm:
            block = (
                f"cover:\n"
                f'  image: "{image_path}"\n'
                f'  alt: "{good_alt}"\n'
                f'  caption: "Tipp von FranksFinanzcheck"\n'
            )
            content = join_article(fm.rstrip("\n") + "\n" + block, body)
            actions.append("Cover-Frontmatter angelegt")

    changed = content != a["content"]
    if changed:
        if _ymyl_gate.automatic_change_findings(a["content"], content):
            return False, ["YMYL-Schreibschutz: versiegelte Felder bleiben unberührt"]
        open(a["path"], "w", encoding="utf-8").write(content)
        a["content"] = content
        a["title"] = title
        a["description"] = desc
        a["keywords"] = kws
        a["pin_title"] = pin_title
        a["pin_description"] = pin_desc
        a["alt"] = good_alt if bad_alt else alt
    return changed, actions


def _ensure_unique_pin_texts(articles: list[dict]) -> int:
    """Premium-Duplikat-Guard (P4): Stellt sicher, dass pin_title und
    pin_description über ALLE Artikel hinweg einzigartig sind.

    - Läuft deterministisch, idempotent
    - Behebt Duplikate durch Neugenerierung mit build_pin_title/description
      plus Einzigartigkeits-Suffix
    - Gibt Anzahl der geheilten Artikel zurück
    """
    from collections import defaultdict

    fixed = 0
    # Maps
    desc_map = defaultdict(list)
    title_map = defaultdict(list)
    for a in articles:
        if a.get("pin_description"):
            desc_map[a["pin_description"]].append(a)
        if a.get("pin_title"):
            title_map[a["pin_title"]].append(a)

    # Helper to generate unique
    def gen_unique_desc(base_article, existing_set, attempt=0):
        # Nutzt build_pin_description, aber mit attempt-Suffix für Einzigartigkeit
        title = base_article["title"]
        desc = base_article["description"]
        kws = base_article["keywords"]
        slug = base_article["slug"]
        # Erzeuge Basis
        candidate = build_pin_description(title, desc, kws, slug)
        if attempt > 0:
            # Füge Unterscheidung hinzu
            suffixes = [
                f" Inkl. Checkliste für {attempt+1} Schritte.",
                f" Mit Rechenbeispiel ({100+attempt*20} €).",
                f" Aktualisiert für {2026+attempt}.",
                f" Inkl. 5-Minuten-Check.",
                f" Praxis-Guide Teil {attempt+1}.",
            ]
            extra = suffixes[attempt % len(suffixes)]
            # Kürzen falls nötig
            if len(candidate) + len(extra) <= PIN_DESC_MAX:
                candidate = candidate.rstrip(".") + extra
            else:
                # Basis kürzen
                budget = PIN_DESC_MAX - len(extra) - 10
                base = candidate[:budget]
                sp = base.rfind(" ")
                if sp > 30:
                    base = base[:sp]
                candidate = base + "…" + extra
        candidate = candidate[:PIN_DESC_MAX]
        if candidate in existing_set and attempt < 12:
            return gen_unique_desc(base_article, existing_set, attempt+1)
        return candidate

    def gen_unique_title(base_article, existing_set, attempt=0):
        title = base_article["title"]
        slug = base_article["slug"]
        candidate = build_pin_title(title)
        if attempt > 0:
            suffixes = [
                " – Praxis-Guide",
                " – So sparst du",
                " – Schritt für Schritt",
                " – Jetzt vergleichen",
                " – Tipps für 2026",
                f" – Teil {attempt+1}",
            ]
            suf = suffixes[attempt % len(suffixes)]
            if len(candidate) + len(suf) <= PIN_TITLE_MAX:
                candidate = candidate + suf
            else:
                candidate = candidate[: PIN_TITLE_MAX - len(suf) -1].rstrip() + "…" + suf
        candidate = candidate[:PIN_TITLE_MAX]
        if candidate in existing_set and attempt < 12:
            return gen_unique_title(base_article, existing_set, attempt+1)
        return candidate

    # Fix Description Duplikate
    for desc, group in list(desc_map.items()):
        if len(group) <= 1:
            continue
        existing = set(desc_map.keys())
        # Behalte ersten, fixe rest
        for art in group[1:]:
            if art.get("reserve"):
                print("  ⏸ " + schutz.schutzvermerk(art["slug"], "pinterest_seo_healer.py"))
                continue
            new_desc = gen_unique_desc(art, existing)
            # Schreibe
            new_content = fm_set(art["content"], "pin_description", new_desc)
            if new_content != art["content"]:
                open(art["path"], "w", encoding="utf-8").write(new_content)
                art["content"] = new_content
                art["pin_description"] = new_desc
                fixed += 1
                existing.add(new_desc)
                print(f"  ✓ P4-Duplikat geheilt {art['slug']}: {new_desc[:70]}…")

    # Fix Title Duplikate
    # Neu aufbauen nach Description-Fixes
    title_map = defaultdict(list)
    for a in articles:
        if a.get("pin_title"):
            title_map[a["pin_title"]].append(a)
    for t, group in list(title_map.items()):
        if len(group) <= 1:
            continue
        existing = set(title_map.keys())
        for art in group[1:]:
            if art.get("reserve"):
                print("  ⏸ " + schutz.schutzvermerk(art["slug"], "pinterest_seo_healer.py"))
                continue
            new_title = gen_unique_title(art, existing)
            new_content = fm_set(art["content"], "pin_title", new_title)
            if new_content != art["content"]:
                open(art["path"], "w", encoding="utf-8").write(new_content)
                art["content"] = new_content
                art["pin_title"] = new_title
                fixed += 1
                existing.add(new_title)
                print(f"  ✓ P4b-Titel-Duplikat geheilt {art['slug']}: {new_title}")

    return fixed



def run_subprocess(args: list[str]) -> int:
    print(f"  → {' '.join(args)}")
    r = subprocess.run([sys.executable, *args], cwd=BLOG_DIR)
    return r.returncode


def regenerate_covers(slugs: list[str] | None = None, force_all: bool = False) -> None:
    gen = os.path.join(BLOG_DIR, "scripts", "generate_covers.py")
    if force_all:
        run_subprocess([gen, "--force"])
        return
    if slugs:
        for s in slugs:
            run_subprocess([gen, "--slug", s, "--force"])
    else:
        run_subprocess([gen])


def write_report(results: list[dict], fixed: int, cover_note: str) -> None:
    now = _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    open_issues = sum(len(r["issues"]) for r in results)
    lines = [
        "# 📌 PINTEREST- + GOOGLE-SEO-HEALER",
        "",
        f"**Stand:** {now} · **Modus:** {'FIX' if DO_FIX else 'CHECK'}",
        "",
        f"- Artikel: **{len(results)}**",
        f"- Geheilt: **{fixed}**",
        f"- Offene Issues: **{open_issues}**",
        f"- Covers: {cover_note}",
        "",
        "## Kriterien 2026 (Agentur-Standard)",
        "",
        "| Feld | Google | Pinterest |",
        "|---|---|---|",
        f"| Titel | {TITLE_MIN}–{TITLE_MAX} Z. (opt. {TITLE_OPT_MIN}–{TITLE_OPT_MAX}), "
        f"Keyword vorn, `Hauptkeyword: Untertitel` | Pin-Titel ≤{PIN_TITLE_MAX} "
        f"(Feed sichtbar ~40) |",
        f"| Description | {DESC_OPT_MIN}–{DESC_OPT_MAX} Z., Keyword + CTA | "
        f"Pin-Text ≤{PIN_DESC_MAX}, `*Werbung | …`, max. {HASHTAG_MAX} ASCII-Tags |",
        "| Cover | og:image 1000×1500, Alt = Titel | 2:3, Text-Overlay, Brand-Band |",
        "| Keywords | ≥3, in Titel/Desc/H2/Slug | Hashtags aus Keywords |",
        "",
        "## Artikel",
        "",
        "| Status | Artikel | Issues |",
        "|---|---|---|",
    ]
    for r in results:
        flag = "✅" if not r["issues"] else "⚠️"
        iss = "; ".join(r["issues"][:4]) if r["issues"] else "—"
        draft = " *(draft)*" if r.get("draft") else ""
        lines.append(f"| {flag} | `{r['slug']}`{draft} | {iss} |")
    if fixed and DO_FIX:
        lines += ["", "## Selbstheilung (diese Runde)", ""]
        for r in results:
            for a in r.get("actions", []):
                lines.append(f"- `{r['slug']}`: {a}")
    lines += [
        "",
        "---",
        "*Erzeugt von `scripts/pinterest_seo_healer.py` – Teil der FrankAutoOps-Selbstheilung.*",
        "",
    ]
    open(REPORT, "w", encoding="utf-8").write("\n".join(lines))


def main() -> int:
    st = _selftest()
    if st:
        print("🛑 SELBSTTEST FEHLGESCHLAGEN – keine Änderung.")
        for e in st:
            print(f"   {e}")
        return 2
    print(f"✅ Selbsttest ok · Modus: {'FIX' if DO_FIX else 'CHECK'}")

    arts = load_articles()
    results = []
    fixed = 0
    title_changed_slugs = []

    # Premium: Duplikat-Guard VOR der normalen Heilung – verhindert, dass
    # bestehende Duplikate als "gültig" behalten werden (P4-Spam-Risiko).
    if DO_FIX:
        dup_fixed = _ensure_unique_pin_texts(arts)
        if dup_fixed:
            fixed += dup_fixed
            # Nach Duplikat-Fix neu laden, damit heal_article aktuelle Werte sieht
            arts = load_articles()

    for a in arts:
        before_title = a["title"]
        actions = []
        if DO_FIX:
            ch, actions = heal_article(a)
            if ch:
                fixed += 1
            if a["title"] != before_title:
                title_changed_slugs.append(a["slug"])
        issues = audit_article(a)
        results.append({
            "slug": a["slug"],
            "draft": a["draft"],
            "issues": issues,
            "actions": actions,
            "title": a["title"],
            "tl": len(a["title"]),
            "dl": len(a["description"]),
            "kw": len(a["keywords"]),
            "pin_title": a["pin_title"],
            "pin_description": a["pin_description"],
        })

    # Premium: Duplikat-Erkennung auch im CHECK-Modus (Report)
    from collections import defaultdict
    desc_groups = defaultdict(list)
    title_groups = defaultdict(list)
    for r in results:
        # Lade aus arts für pin-Texte
        pass
    # Baue Maps aus arts (aktueller Stand)
    desc_map = defaultdict(list)
    title_map = defaultdict(list)
    for a in arts:
        if a.get("pin_description"):
            desc_map[a["pin_description"]].append(a["slug"])
        if a.get("pin_title"):
            title_map[a["pin_title"]].append(a["slug"])
    for desc, slugs in desc_map.items():
        if len(slugs) > 1:
            for slug in slugs:
                for r in results:
                    if r["slug"] == slug and "DUPLIKAT pin_description" not in ";".join(r["issues"]):
                        r["issues"].append(f"DUPLIKAT pin_description mit {', '.join(s for s in slugs if s != slug)}")
    for t, slugs in title_map.items():
        if len(slugs) > 1:
            for slug in slugs:
                for r in results:
                    if r["slug"] == slug and "DUPLIKAT pin_title" not in ";".join(r["issues"]):
                        r["issues"].append(f"DUPLIKAT pin_title mit {', '.join(s for s in slugs if s != slug)}")

    cover_note = "nicht angefasst"
    if DO_FIX:
        # Cover-Pipeline
        print("== Cover-Pipeline ==")
        try:
            if FORCE_COVERS:
                regenerate_covers(force_all=True)
                cover_note = "alle neu (--force-covers)"
            elif title_changed_slugs:
                regenerate_covers(slugs=title_changed_slugs)
                # fehlende Covers nachziehen
                regenerate_covers()
                cover_note = f"{len(title_changed_slugs)} Titel-Stale + fehlende nachgezogen"
            else:
                regenerate_covers()
                cover_note = "fehlende nachgezogen"
            run_subprocess([os.path.join(BLOG_DIR, "scripts", "check_covers.py"), "--fix"])
        except Exception as exc:
            cover_note = f"Fehler: {exc}"
            print(f"  ⚠ Cover-Pipeline: {exc}")

        # Nach Cover-Lauf nur generische Alts final syncen
        print("== Cover-Alt Final-Sync ==")
        for a in load_articles():
            if not a["title"]:
                continue
            if a.get("reserve"):
                continue
            bad = (
                not a["alt"]
                or a["alt"].startswith("Spar-Tipp:")
                or a["alt"] == "Tipp von FranksFinanzcheck"
                or "2026 08" in a["alt"]
                or re.search(r"\b20\d{2}\s+0\d\s+\d{2}\b", a["alt"] or "")
                or len(a["alt"] or "") < 12
            )
            if bad:
                c = fm_set_cover_alt(a["content"], a["title"])
                if c != a["content"]:
                    open(a["path"], "w", encoding="utf-8").write(c)
                    print(f"  ✓ Alt-Sync {a['slug']}")

        # Re-Audit nach Fixes
        results = []
        for a in load_articles():
            results.append({
                "slug": a["slug"],
                "draft": a["draft"],
                "issues": audit_article(a),
                "actions": [],
                "title": a["title"],
                "tl": len(a["title"]),
                "dl": len(a["description"]),
                "kw": len(a["keywords"]),
            })

    write_report(results, fixed, cover_note)

    open_n = sum(len(r["issues"]) for r in results)
    print("=" * 60)
    print(f"Pinterest/Google-SEO-Healer: {len(results)} Artikel | "
          f"geheilt: {fixed} | offen: {open_n}")
    for r in results:
        if r["issues"]:
            print(f"  ⚠️ {r['slug']}: {', '.join(r['issues'][:3])}")
        else:
            print(f"  ✅ {r['slug']}  [T:{r['tl']} D:{r['dl']} K:{r['kw']}]")
    print(f"Report: {REPORT}")

    if AS_JSON:
        print(json.dumps({"articles": len(results), "fixed": fixed,
                          "open": open_n, "details": results},
                         ensure_ascii=False, indent=2))
    return 1 if open_n else 0


if __name__ == "__main__":
    sys.exit(main())
