#!/usr/bin/env python3
"""F4-Autopilot – offene Fachbefunde ohne menschliche Freigabe schließen.

WARUM ES DIESES SKRIPT GIBT (06.12.2026)
========================================
Bis heute konnte nur ein Mensch einen Fachbefund (F4) schließen:
`faktenfrische_befund_ledger.py --entscheiden … --von "<Name>"`. Am
06.12.2026 lagen 426 Befunde offen, 235 davon auf Live-Artikeln. Für eine
Ein-Personen-Redaktion ist das nicht zu schaffen. Der Inhaber Frank Hartung
hat deshalb am 06.12.2026 entschieden, den Blog mit 100 % KI-Automatik zu
betreiben (SSOT: `data/betriebsmodell.yaml`).

Dieses Skript übernimmt die Entscheidung nach festen, prüfbaren Regeln:

  1. DETERMINISTISCH (ohne KI): Steht die beanstandete Stelle samt ihren
     Zahlen nicht mehr im Text, ist der Befund erledigt.
  2. KI-URTEIL: Ein Gratis-Modell aus der Kette `faktenpruefung` prüft den
     Befund gegen den HEUTIGEN Text und antwortet streng als JSON:
     `erledigt`, `korrigieren` (mit wörtlichen Ersetzungen) oder `unklar`.
  3. KORREKTUR nur als Minimal-Eingriff: streichen, abschwächen oder als
     Beispiel kennzeichnen („; das ist ein Modellwert.“). Neue Zahlen, Links,
     Quellen oder Überschriften lehnt die Prüfung hart ab – die KI darf nichts
     hinzuerfinden (Anti-Halluzinations-Vertrag wie in `faktenfrische.py`).
  4. PLAUSIBILITÄT: Ein „erledigt“ wird nur angenommen, wenn eine noch
     wörtlich vorhandene, beanstandete Zahlenstelle im selben Absatz
     ausdrücklich als Modell- oder Beispielwert gekennzeichnet ist.
  5. IM ZWEIFEL STREICHEN: Bleibt ein Befund an derselben Fassung zweimal
     unklar, wird der beanstandete Satz entfernt (nur wenn er eindeutig
     auffindbar ist). Eine reine Ergänzungsidee ohne Zahl wird dann
     dokumentiert nicht übernommen.
  6. SCHREIBSCHUTZ: Versiegelte oder freigegebene Artikel
     (`editorial_review_gate.automatic_write_protected`) werden nie
     verändert – dort sind nur Entscheidungen ohne Textänderung erlaubt.
  7. TRANSPORTAUSFALL IST KEIN FACHBEFUND (27.12.2026): Antwortet der
     KI-Kanal nicht (HTTP 429, „keine verwertbare Antwort“), wird der
     Befund mit `ki_fehler`/`ki_zuletzt` verbucht und
     `ausfall_wiederholung_nach_tagen` gesperrt. Das zählt NIE auf
     `versuche` – ein Ausfall darf nicht zur Streichung führen. Liefert
     der Kanal `transport_ausfall_grenze`-mal in Folge nichts, stellt der
     Lauf die KI-Stufe ein, statt das Tagesbudget gegen eine tote Leitung
     zu verbrennen.

Jede Entscheidung landet append-only im Ledger mit dem Namen
„KI-Autopilot“ – nie mit einem Menschennamen. Pro Artikel werden zuerst ALLE
Korrekturen geschrieben, danach alle Entscheidungen an die Endfassung
gebunden. So öffnet keine spätere Korrektur eine frühere Entscheidung.

Nutzung:
    python3 scripts/f4_autopilot.py                 # Trockenlauf (zeigt nur)
    python3 scripts/f4_autopilot.py --apply         # schreiben
    python3 scripts/f4_autopilot.py --apply --max 40 --nur-deterministisch
    python3 scripts/f4_autopilot.py --selftest

Exit: 0 = Lauf fertig (auch wenn Befunde offen bleiben) · 2 = Werkzeugfehler.
Ein offener Befund ist kein Fehler: Er wird beim nächsten Lauf neu geprüft.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
from collections import Counter
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import betriebsmodell as bm  # noqa: E402

STATE = ROOT / "data" / "f4_autopilot_state.json"
POSTS = ROOT / "content" / "posts"

URTEILE = ("erledigt", "korrigieren", "unklar")
# Kennzeichnungen, die eine Zahl ausdrücklich als Rechen- oder Beispielwert
# ausweisen (Hausstil: sprachkern.py / pflicht_marker_reparatur.py).
MARKER = re.compile(
    r"modellwert|modellannahme|modellrechnung|beispielwert|beispielrechnung|"
    r"rechenbeispiel|fiktiv|beispielhaft|zum beispiel angenommen|annahme|"
    r"keine marktpreise|keine messgarantie|kein marktpreis|vereinfachtes beispiel|"
    r"beispielszenario|nur ein beispiel|als beispiel", re.IGNORECASE)
KENNZEICHNUNG = "; das ist ein Modellwert."
FM_FELDER_EDITIERBAR = ("description:", "kurzantwort:", "pin_description:")
MAX_KORREKTUR_ALT = 400
MIN_KORREKTUR_ALT = 12

# FOKUS-KERNE DER FOKUS-REGRESSION (#763): Ein NEUER Befund auf diesen zwei
# Artikeln macht die Regression sofort rot – die alterste-zuerst-Reihenfolge
# sortiert ihn jedoch hinter das gesamte Backlog (Messung 08.12.2026:
# Reisekasse Position 56/101, 174 Findings Vorlauf, KI-Budget 30/lauf →
# tagelang unerreichbar, während der Test durchgehend rot steht). Der
# Autopilot entscheidet diese Gruppen deshalb IMMER zuerst. Die Gruppen
# bleiben klein, weil sie sofort entschieden werden – das Restbudget geht
# unverändert an das Backlog.
FOKUS_KERNE = frozenset({
    "heizperiode-vorbereiten-im-spaetsommer",                       # HEIZ (#763)
    "strategisch-sparen-so-kannst-du-deine-reisekasse-fuellen",     # REISE (#763)
})


def kern_von(slug: str) -> str:
    """Slug ohne Datumspräfix – die Kadenz datiert Entwürfe um."""
    return re.sub(r"^\d{4}-\d{2}-\d{2}-", "", slug or "")


def ist_faktenfrische_hold_text(roh: str) -> bool:
    """Trägt der Text einen Cadence-Hold mit eindeutigem Faktenfrische-Grund?

    Dasselbe Präfix, das auch `publish_gate`/`park_state` verwenden – ein
    zweites, leises Erkennungsmerkmal wäre genau die Doppelwahrheit, die
    #1536 kostete.
    """
    return bool(re.search(r"(?m)^cadence_grund:\s*[\"']?faktenfrische:", roh or ""))


def reihenfolge_gruppen(gruppen: dict, ist_live, ist_hold=None) -> list[str]:
    """Entscheidungsreihenfolge der Artikelgruppen.

    Fokus-Kerne (#763) zuerst, dann – sofern im Betriebsmodell aktiv –
    Cadence-Holds (sie blockieren die Publikation), dann live, dann älteste
    Gruppe zuerst, sonst slug.
    """
    return sorted(gruppen, key=lambda s: (
        0 if kern_von(s) in FOKUS_KERNE else 1,
        0 if (ist_hold(s) if ist_hold else False) else 1,
        0 if ist_live(s) else 1,
        -max((b.get("alter_tage") or 0) for b in gruppen[s]),
        s))
MAX_TEXT_FUER_KI = 14000


def _fm_laengen() -> dict[str, tuple[int, int]]:
    """Längengrenzen der editierbaren Felder – aus den Haus-SSOTs, nie doppelt."""
    grenzen = {"kurzantwort": (40, 600)}
    try:
        import serp_limits  # noqa: PLC0415
        grenzen["description"] = (serp_limits.DESC_MIN_ZEICHEN, serp_limits.DESC_MAX_ZEICHEN)
    except Exception:  # noqa: BLE001 – konservativer Rückfall
        grenzen["description"] = (100, 155)
    try:
        import length_policy  # noqa: PLC0415
        grenzen["pin_description"] = (length_policy.PIN_DESC_MIN, length_policy.PIN_DESC_MAX)
    except Exception:  # noqa: BLE001
        grenzen["pin_description"] = (220, 500)
    return grenzen


FM_LAENGEN = _fm_laengen()

ZAHLWOERTER = {
    "1": ("ein", "eins", "eine", "einen"), "2": ("zwei",), "3": ("drei",),
    "4": ("vier",), "5": ("fünf",), "6": ("sechs",), "7": ("sieben",),
    "8": ("acht",), "9": ("neun",), "10": ("zehn",), "11": ("elf",),
    "12": ("zwölf",), "13": ("dreizehn",), "14": ("vierzehn",),
    "15": ("fünfzehn",), "16": ("sechzehn",), "18": ("achtzehn",),
    "20": ("zwanzig",), "24": ("vierundzwanzig",), "30": ("dreißig",),
    "50": ("fünfzig",), "100": ("hundert", "einhundert"),
    "1000": ("tausend", "eintausend"),
}

SYSTEM_PROMPT = """Du bist die automatische Schlussredaktion des deutschen Verbraucher-Finanzblogs franksfinanzcheck.de.
Du prüfst GENAU EINEN Fachbefund gegen den HEUTIGEN Artikeltext und entscheidest nach festen Regeln.
Antworte ausschließlich mit einem einzigen JSON-Objekt, ohne Markdown, ohne Erklärtext davor oder danach.

Schema:
{"urteil": "erledigt" | "korrigieren" | "unklar",
 "begruendung": "1 bis 3 sachliche Sätze auf Deutsch: was im heutigen Text steht und warum das Urteil folgt",
 "korrekturen": [{"alt": "wörtlicher Ausschnitt aus ARTIKELTEXT", "neu": "Ersatztext"}]}

Regeln:
1. "erledigt", wenn (a) die beanstandete Aussage nicht mehr im Text steht, oder (b) die Zahl im selben Absatz ausdrücklich als Modellwert, Beispielwert, Modellannahme oder Rechenbeispiel gekennzeichnet ist und nicht als Marktfakt auftritt, oder (c) der Befund nur eine Ergänzung vorschlägt und keine vorhandene Aussage dadurch falsch oder irreführend wird.
2. "korrigieren", wenn die beanstandete Aussage noch als Tatsache im Text steht. Liefere dann höchstens 3 minimale Ersetzungen:
   - "alt" ist eine zusammenhängende Zeichenfolge, Zeichen für Zeichen aus ARTIKELTEXT kopiert (12 bis 400 Zeichen, keine Überschrift, kein Link).
   - "neu" streicht die Aussage, schwächt sie ab (Zahl oder absolute Wörter entfernen) oder kennzeichnet sie als Beispiel, etwa mit "; das ist ein Modellwert." am Satzende.
   - VERBOTEN in "neu": neue Zahlen, Prozentwerte, Euro-Beträge, Daten, Namen, Quellen, URLs, Markdown-Links oder Überschriften, die nicht schon in "alt" stehen.
3. "unklar", wenn du es nicht sicher entscheiden kannst. Rate nie.
Erfinde keine Fakten. Ändere nichts, was der Befund nicht betrifft."""


class AutopilotFehler(RuntimeError):
    """Werkzeugfehler – nie stilles Grün."""


# ----------------------------------------------------------------------
# Textwerkzeuge (rein, ohne Seiteneffekte – testbar)
# ----------------------------------------------------------------------
def norm(text: str) -> str:
    """Vergleichsform: Linkziele weg, Typografie vereinheitlicht, klein."""
    t = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", str(text or ""))
    for alt, neu in (("\u00a0", " "), ("\u202f", " "), ("\u2011", "-"),
                     ("\u2013", "-"), ("\u2014", "-"), ("\u2212", "-"),
                     ("&nbsp;", " "), ("&ndash;", "-"), ("&amp;", "&")):
        t = t.replace(alt, neu)
    t = re.sub(r"[„“”\"‚‘’`*_]", "", t)
    return re.sub(r"\s+", " ", t).strip().casefold()


def zahlen(text: str) -> set[str]:
    """Zahlen in Vergleichsform: 18.000 → 18000, 14,9 → 14.9."""
    werte = set()
    for roh in re.findall(r"\d+(?:[.,]\d+)*", str(text or "")):
        if re.fullmatch(r"\d{1,3}(?:\.\d{3})+", roh):
            roh = roh.replace(".", "")
        roh = roh.replace(",", ".")
        if "." in roh:
            roh = roh.rstrip("0").rstrip(".") if re.fullmatch(r"\d+\.\d+", roh) else roh
        if re.fullmatch(r"0+", roh) and len(roh) > 1:
            continue  # „000“ aus „1 000“ ist kein eigener Wert
        werte.add(roh)
    return werte


EINHEIT = (r"(?:€|euro\b|eur\b|cent\b|ct\b|%|prozent\b|kwh\b|mwh\b|kw\b|mbit/s|mbit\b|"
           r"gbit\b|gb\b|km\b|monate?n?\b|jahre?n?\b|wochen?\b|tage?n?\b|stunden?\b|"
           r"liter\b|m²|qm\b|grad\b|°c)")
MENGE = re.compile(r"(\d+(?:[.,]\d+)*)(?:\s*(?:–|-|bis)\s*(\d+(?:[.,]\d+)*))?\s*" + EINHEIT,
                   re.IGNORECASE)


def mengen(text: str) -> set[str]:
    """Nur Zahlen MIT Einheit (145 €, 12,7 %, 10 bis 25 €) – keine Regelnummern."""
    werte: set[str] = set()
    for m in MENGE.finditer(str(text or "").replace("\u00a0", " ").replace("\u202f", " ")):
        for teil in m.groups():
            if teil:
                werte |= zahlen(teil)
    return werte


def zahl_steht_im_text(zahl: str, text_norm: str, text_zahlen: set[str]) -> bool:
    if zahl in text_zahlen:
        return True
    for wort in ZAHLWOERTER.get(zahl, ()):
        if len(wort) > 4 and re.search(rf"\b{re.escape(wort)}\b", text_norm):
            return True
    return False


def split_roh(roh: str) -> tuple[int, int]:
    """(Ende der Frontmatter-Zeilen, Beginn des Bodys) als Zeichenoffsets."""
    if not roh.startswith("---\n"):
        raise AutopilotFehler("Datei beginnt nicht mit einer Frontmatter-Fence")
    m = re.search(r"^---[ \t]*$", roh[4:], re.MULTILINE)
    if not m:
        raise AutopilotFehler("schließende Frontmatter-Fence fehlt")
    fm_ende = 4 + m.start()
    body_start = 4 + m.end()
    if body_start < len(roh) and roh[body_start] == "\n":
        body_start += 1
    return fm_ende, body_start


def frontmatter(roh: str) -> dict:
    import yaml  # noqa: PLC0415
    fm_ende, _ = split_roh(roh)
    daten = yaml.safe_load(roh[4:fm_ende]) or {}
    if not isinstance(daten, dict):
        raise AutopilotFehler("Frontmatter ist kein Mapping")
    return daten


def vergleichstext(roh: str) -> str:
    """Aussageflächen in Vergleichsform: Titel, Beschreibung, Kurzantwort, Body."""
    fm = frontmatter(roh)
    _, body_start = split_roh(roh)
    teile = [str(fm.get(k) or "") for k in ("title", "description", "kurzantwort",
                                             "pin_title", "pin_description")]
    teile.append(roh[body_start:])
    return norm("\n".join(teile))


def absatz_um(roh: str, stelle: str) -> str:
    """Der Absatz (Leerzeilen-getrennt) in Vergleichsform, der `stelle` trägt."""
    ziel = norm(stelle)
    for absatz in re.split(r"\n\s*\n", roh):
        if ziel and ziel in norm(absatz):
            return norm(absatz)
    return ""


def stelle_vorhanden(befund: dict, roh: str) -> bool:
    stelle = str(befund.get("stelle") or "").strip()
    return bool(stelle) and norm(stelle) in vergleichstext(roh)


def erledigt_plausibel(befund: dict, roh: str) -> tuple[bool, str]:
    """Darf ein „erledigt“ am heutigen Text stehen bleiben?

    Steht die beanstandete Stelle noch wörtlich da und trägt sie eine Zahl
    (oder ist der Befund eine Präzisions-/Aktualitätsrüge), muss der Absatz
    die Zahl ausdrücklich als Modell- oder Beispielwert kennzeichnen.
    """
    if not stelle_vorhanden(befund, roh):
        return True, "Stelle nicht mehr wörtlich im Text"
    stelle = str(befund.get("stelle") or "")
    streng = bool(zahlen(stelle)) or befund.get("typ") in ("praezision", "veraltet")
    if not streng:
        return True, "Stelle ohne Zahl und keine Präzisionsrüge"
    if MARKER.search(absatz_um(roh, stelle)):
        return True, "Zahl im Absatz als Modell-/Beispielwert gekennzeichnet"
    return False, "beanstandete Zahlenstelle steht unverändert und ungekennzeichnet im Text"


def deterministisch(befund: dict, roh: str) -> tuple[str | None, str]:
    """Regel 1 ohne KI: (\"erledigt\", Begründung) oder (None, Grund)."""
    text_norm = vergleichstext(roh)
    text_z = zahlen(text_norm)
    stelle = str(befund.get("stelle") or "").strip()
    if stelle:
        if norm(stelle) in text_norm:
            return None, "Stelle steht noch im Text"
        z = zahlen(stelle)
        if not z:
            return None, "Stelle umformuliert, enthält aber keine prüfbare Zahl"
        rest = sorted(x for x in z if zahl_steht_im_text(x, text_norm, text_z))
        if rest:
            return None, f"Werte noch im Text: {', '.join(rest)}"
        return "erledigt", (
            "Die beanstandete Stelle steht nicht mehr im heutigen Text, und keiner "
            f"ihrer Werte ({', '.join(sorted(z))}) kommt im Artikel noch vor. "
            "Deterministisch geprüft vom KI-Autopiloten.")
    # Ohne Stelle schließt die Regel nur Lücken-Befunde, deren Mengenangaben
    # (Zahl MIT Einheit) im Artikel nicht vorkommen. Präzisions- und
    # Aktualitätsrügen ohne Stelle brauchen immer das KI-Urteil: Dort kann
    # die genannte Zahl der Beleg sein, während die unscharfe Aussage bleibt.
    if befund.get("typ") != "luecke":
        return None, "Präzisions-/Aktualitätsrüge ohne Stelle – braucht KI-Urteil"
    z = mengen(befund.get("text") or "")
    if not z:
        return None, "Befund ohne Stelle und ohne Mengenangabe – braucht KI-Urteil"
    rest = sorted(x for x in z if zahl_steht_im_text(x, text_norm, text_z))
    if rest:
        return None, f"Werte noch im Text: {', '.join(rest)}"
    return "erledigt", (
        f"Keiner der im Befund genannten Werte ({', '.join(sorted(z))}) steht im "
        "heutigen Artikeltext: Eine beanstandete Zahl wird nicht mehr behauptet, "
        "eine vorgeschlagene wird ohne gesicherten Beleg nicht ergänzt (D15). "
        "Deterministisch geprüft vom KI-Autopiloten.")


def _zeile_um(roh: str, idx: int) -> tuple[int, int]:
    start = roh.rfind("\n", 0, idx) + 1
    ende = roh.find("\n", idx)
    return start, (len(roh) if ende < 0 else ende)


def korrektur_anwenden(roh: str, alt: str, neu: str) -> tuple[str | None, str]:
    """Eine Ersetzung prüfen und anwenden: (neuer Text | None, Grund)."""
    if not isinstance(alt, str) or not isinstance(neu, str):
        return None, "alt/neu fehlen"
    if alt == neu:
        return None, "keine Änderung"
    if not (MIN_KORREKTUR_ALT <= len(alt.strip()) <= MAX_KORREKTUR_ALT):
        return None, "alt zu kurz oder zu lang"
    if roh.count(alt) != 1:
        return None, f"alt kommt {roh.count(alt)}× vor (verlangt: genau 1×)"
    if any(t in alt for t in ("](", "{{", "<", ">")):
        return None, "alt enthält Link, Shortcode oder HTML"
    if neu.count("\n") > alt.count("\n"):
        return None, "neu fügt Zeilen hinzu"
    if neu.count("|") != alt.count("|"):
        return None, "neu verändert die Tabellenstruktur"
    neu_low, alt_low = neu.casefold(), alt.casefold()
    for verboten in ("http", "www.", "](", "{{", "<", ">", "\n#"):
        if verboten in neu_low and verboten not in alt_low:
            return None, f"neu bringt `{verboten}` hinein"
    if zahlen(neu) - zahlen(alt):
        return None, "neu enthält neue Zahlen"
    for zeichen in ("€", "%", "prozent", "euro", "cent"):
        if zeichen in neu_low and zeichen not in alt_low:
            return None, f"neu bringt `{zeichen}` hinein"
    if len(neu) > len(alt) + len(KENNZEICHNUNG) + 40:
        return None, "neu ist deutlich länger als alt"
    idx = roh.index(alt)
    fm_ende, body_start = split_roh(roh)
    if idx < body_start:
        if idx + len(alt) > fm_ende or "\n" in alt:
            return None, "Ersetzung überschreitet ein Frontmatter-Feld"
        z_start, _ = _zeile_um(roh, idx)
        zeile = roh[z_start:idx]
        if not zeile.lstrip().startswith(FM_FELDER_EDITIERBAR) or zeile != zeile.lstrip():
            return None, "nur description, kurzantwort und pin_description sind editierbar"
        if '"' in neu or "'" in neu or ":" in neu and ":" not in alt:
            return None, "neu würde das YAML-Feld beschädigen"
    else:
        z_start, z_ende = _zeile_um(roh, idx)
        if roh[z_start:z_ende].lstrip().startswith("#"):
            return None, "Überschriften werden nicht verändert"
    kandidat = roh[:idx] + neu + roh[idx + len(alt):]
    kandidat = _zeile_glaetten(kandidat, idx)
    try:
        vorher, nachher = frontmatter(roh), frontmatter(kandidat)
    except Exception as exc:  # noqa: BLE001
        return None, f"Frontmatter danach ungültig ({exc.__class__.__name__})"
    if _linkziele(kandidat) != _linkziele(roh):
        return None, "Linkziele würden verändert – Korrektur verworfen"
    geaendert = {k for k in set(vorher) | set(nachher) if vorher.get(k) != nachher.get(k)}
    if geaendert - {"description", "kurzantwort", "pin_description"}:
        return None, f"Frontmatter-Felder verändert: {sorted(geaendert)}"
    for feld in geaendert:
        lo, hi = FM_LAENGEN.get(feld, (1, 10_000))
        alt_len, neu_len = len(str(vorher.get(feld) or "")), len(str(nachher.get(feld) or ""))
        if not lo <= neu_len <= hi and lo <= alt_len <= hi:
            return None, f"`{feld}` verließe die Längengrenze {lo}–{hi} Zeichen ({neu_len})"
    return kandidat, "ok"


# Link-Ziele, Inline-Code, Autolinks und nackte URLs sind kein Fließtext.
# REPARATUR 07.12.2026: Das Glätten machte aus `](../../posts/…)` ein
# `](././posts/…)` (Regel „doppelte Satzzeichen“) – ein toter interner Link,
# Qualitäts-Gate rot. Diese Spannen werden vor dem Glätten maskiert.
_GESCHUETZTE_SPANNE = re.compile(r"\]\([^)\s]*\)|`[^`\n]*`|<[^>\n]*>|https?://\S+")
_LINKZIEL = re.compile(r"\]\(([^)\s]*)\)")


def _linkziele(text: str) -> Counter:
    """Alle Markdown-Linkziele als Multimenge (Schutznetz gegen Link-Drift)."""
    return Counter(_LINKZIEL.findall(text or ""))


def _ohne_spannen(text: str, glaetten) -> str:
    teile: list[str] = []

    def maske(m: re.Match) -> str:
        teile.append(m.group(0))
        return f"\x00{len(teile) - 1}\x00"

    maskiert = glaetten(_GESCHUETZTE_SPANNE.sub(maske, text))
    return re.sub(r"\x00(\d+)\x00", lambda m: teile[int(m.group(1))], maskiert)


def _zeile_glaetten(text: str, idx: int) -> str:
    """Doppelte Leerzeichen/verwaiste Satzzeichen in der geänderten Zeile."""
    start, ende = _zeile_um(text, min(idx, max(len(text) - 1, 0)))
    zeile = text[start:ende]
    einzug = re.match(r"^\s*(?:[-*+]\s+|\d+\.\s+)?", zeile).group(0)

    def glaetten(rest: str) -> str:
        rest = re.sub(r" {2,}", " ", rest)
        rest = re.sub(r"\s+([.,;:!?])", r"\1", rest)
        rest = re.sub(r"([.;:,])\1+", r"\1", rest)
        return re.sub(r"^[;,.:]\s*", "", rest).strip()

    rest = _ohne_spannen(zeile[len(einzug):], glaetten)
    if not rest:
        # Leere Zeile oder verwaister Listenpunkt: ganze Zeile entfernen.
        weg_ende = ende + 1 if ende < len(text) else ende
        return text[:start] + text[weg_ende:]
    if rest and rest[0].islower() and not einzug.strip():
        vor = text[:start].rstrip()
        if not vor or vor.endswith((".", "!", "?")) or text[start - 2:start] == "\n\n":
            rest = rest[0].upper() + rest[1:]
    return text[:start] + einzug + rest + text[ende:]


def satz_streichen(roh: str, stelle: str) -> tuple[str | None, str]:
    """Regel 5: den Satz mit der beanstandeten Stelle entfernen (eindeutig)."""
    stelle = (stelle or "").strip()
    if len(stelle) < MIN_KORREKTUR_ALT or roh.count(stelle) != 1:
        return None, "Stelle nicht eindeutig im Rohtext"
    idx = roh.index(stelle)
    _, body_start = split_roh(roh)
    if idx < body_start:
        return None, "Stelle liegt im Frontmatter"
    z_start, z_ende = _zeile_um(roh, idx)
    zeile = roh[z_start:z_ende]
    if zeile.lstrip().startswith(("#", "|", ">", "{{", "<")):
        return None, "Überschrift, Tabelle, Zitat oder Shortcode"
    rel = idx - z_start
    satz_start = 0
    for m in re.finditer(r"[.!?]\s+", zeile[:rel]):
        satz_start = m.end()
    m = re.search(r"[.!?](?=\s|$)", zeile[rel + len(stelle) - 1:])
    satz_ende = len(zeile) if not m else rel + len(stelle) - 1 + m.end()
    einzug = re.match(r"^\s*(?:[-*+]\s+|\d+\.\s+)?", zeile).group(0)
    satz_start = max(satz_start, len(einzug))
    neu_zeile = (zeile[:satz_start] + zeile[satz_ende:]).rstrip()
    if any(z in zahlen(neu_zeile) for z in zahlen(stelle) if len(z) > 1):
        # Die beanstandete Zahl steht noch in derselben Zeile – der Satz ist
        # nicht sauber trennbar. Lieber offen lassen als halb streichen.
        return None, "Zahl der Stelle bleibt in der Zeile stehen"
    kandidat = roh[:z_start] + neu_zeile + roh[z_ende:]
    kandidat = _zeile_glaetten(kandidat, z_start)
    if _linkziele(kandidat) - _linkziele(roh):
        return None, "Linkziel würde verändert – nicht gestrichen"
    return kandidat, "ok"


def antwort_parsen(text: str) -> dict | None:
    """Strenges Antwortschema; alles andere ist kein Urteil."""
    if not isinstance(text, str):
        return None
    t = text.strip()
    t = re.sub(r"^```(?:json)?\s*|\s*```$", "", t)
    start, ende = t.find("{"), t.rfind("}")
    if start < 0 or ende <= start:
        return None
    try:
        daten = json.loads(t[start:ende + 1])
    except ValueError:
        return None
    if not isinstance(daten, dict) or daten.get("urteil") not in URTEILE:
        return None
    begr = re.sub(r"\s+", " ", str(daten.get("begruendung") or "")).strip()
    begr = re.sub(r"[<>`]", "", begr)[:600]
    korrekturen = daten.get("korrekturen") or []
    if not isinstance(korrekturen, list):
        return None
    sauber = []
    for k in korrekturen[:5]:
        if isinstance(k, dict) and isinstance(k.get("alt"), str) and isinstance(k.get("neu"), str):
            sauber.append({"alt": k["alt"], "neu": k["neu"]})
    return {"urteil": daten["urteil"], "begruendung": begr, "korrekturen": sauber}


def prompt_bauen(befund: dict, roh: str) -> str:
    fm = frontmatter(roh)
    _, body_start = split_roh(roh)
    body = roh[body_start:]
    if len(body) > MAX_TEXT_FUER_KI:
        anker = [str(befund.get("stelle") or "")] + sorted(zahlen(befund.get("text") or ""))
        absaetze = re.split(r"\n\s*\n", body)
        treffer = [i for i, a in enumerate(absaetze)
                   if any(x and x in a for x in anker)]
        auswahl = sorted({j for i in treffer for j in (i - 1, i, i + 1)
                          if 0 <= j < len(absaetze)})
        auszug = "\n\n".join(absaetze[j] for j in auswahl)[:MAX_TEXT_FUER_KI]
        body = (auszug or body[:MAX_TEXT_FUER_KI]) + "\n\n[… Auszug; übrige Abschnitte ohne Bezug zum Befund …]"
    return (
        f"BEFUND-TYP: {befund.get('typ') or '–'}\n"
        f"BEANSTANDUNG: {befund.get('text') or '–'}\n"
        f"BEANSTANDETE STELLE (damals wörtlich): {befund.get('stelle') or '– (keine festgehalten)'}\n"
        f"BELEG DES BEFUNDS: {befund.get('beleg') or '–'}\n\n"
        f"TITEL: {fm.get('title') or '–'}\n"
        f"BESCHREIBUNG: {fm.get('description') or '–'}\n"
        f"KURZANTWORT: {fm.get('kurzantwort') or '–'}\n\n"
        f"ARTIKELTEXT:\n{body}\n\n"
        "Entscheide nach den Regeln und antworte nur mit dem JSON-Objekt.")


# ----------------------------------------------------------------------
# Schutzliste: Artikel, deren Wortlaut ein Register oder Test festhält
# ----------------------------------------------------------------------
def schutz_slugs(root: Path = ROOT) -> dict[str, str]:
    """slug → Grund. Diese Artikel bekommen KEINE automatische Textänderung.

    Ein Rückfallschutz-Register (`data/faktenfrische_befunde_*.yaml`) oder ein
    Regressionstest hält dort Sätze fest. Am 05.12.2026 hat genau so eine
    Textänderung den Deploy vier Tage lang blockiert (#996/#1072). Der
    Autopilot darf dort entscheiden, aber nicht umformulieren.
    """
    import yaml  # noqa: PLC0415
    schutz: dict[str, str] = {}
    for reg in sorted((root / "data").glob("faktenfrische_befunde_*.yaml")):
        try:
            daten = yaml.safe_load(reg.read_text(encoding="utf-8")) or {}
        except Exception as exc:  # noqa: BLE001 – fail-closed: alles schützen
            raise AutopilotFehler(f"{reg.name} nicht lesbar ({exc.__class__.__name__})") from exc
        for eintrag in daten.get("befunde") or []:
            slug = str((eintrag or {}).get("artikel") or "")
            if slug:
                schutz.setdefault(slug, f"Rückfallschutz-Register {reg.name}")
    posts = root / "content" / "posts"
    slugs = [d.name for d in posts.iterdir() if d.is_dir()] if posts.is_dir() else []
    for test in sorted((root / "scripts" / "tests").glob("*.py")):
        text = test.read_text(encoding="utf-8", errors="replace")
        for slug in slugs:
            if slug not in schutz and slug in text:
                schutz[slug] = f"Regressionstest {test.name}"
    return schutz


def register_befund_ids(root: Path = ROOT) -> set[str]:
    """Alle Befund-IDs der Rückfallschutz-Register (fail-closed wie schutz_slugs)."""
    import yaml  # noqa: PLC0415
    ids: set[str] = set()
    for reg in sorted((root / "data").glob("faktenfrische_befunde_*.yaml")):
        try:
            daten = yaml.safe_load(reg.read_text(encoding="utf-8")) or {}
        except Exception as exc:  # noqa: BLE001
            raise AutopilotFehler(f"{reg.name} nicht lesbar ({exc.__class__.__name__})") from exc
        ids |= {str(e["id"]) for e in daten.get("befunde") or [] if isinstance(e, dict) and e.get("id")}
    return ids


# ----------------------------------------------------------------------
# Regel 0 – Fortgeltung: nur Typografie geändert → Entscheidung gilt fort
# ----------------------------------------------------------------------
def _hash_varianten(art: dict) -> set[str]:
    """Alle Lesarten, an die eine dokumentierte Entscheidung gebunden sein kann.

    Spiegel von `ledger.bestand_identitaeten()` (dieselben Projektionen).
    """
    import faktenfrische_befund_ledger as ledger  # noqa: PLC0415
    rechner = (
        lambda a: ledger.text_hash(a), lambda a: ledger.pruef_hash(a),
        lambda a: ledger._text_hash_roh(a, "roh"), lambda a: ledger._text_hash_roh(a, "nackt"),
        lambda a: ledger._text_hash_roh(a, "ein"),
        lambda a: ledger._text_hash_roh(a, "roh", blind=True),
        lambda a: ledger._text_hash_roh(a, "nackt", blind=True),
        lambda a: ledger._text_hash_nackt(a, "betrieb-v1"),
        lambda a: ledger._text_hash_nackt(a, "betrieb-v1-rand"),
        lambda a: ledger._text_hash_nackt(a, "betrieb-v2"),
        lambda a: ledger._text_hash_nackt(a, "betrieb-v2-rand"),
        lambda a: ledger._text_hash_nackt(a, "betrieb-v3"),
        lambda a: ledger._text_hash_nackt(a, "betrieb-v3-rand"),
    )
    werte: set[str] = set()
    for f in rechner:
        try:
            werte.add(f(art))
        except Exception:  # noqa: BLE001 – eine kaputte Lesart ist kein Treffer
            continue
    return werte


def aussage_vergleich(roh: str) -> str:
    """Aussagefläche in Vergleichsform – Betriebsflächen und Typografie neutral."""
    import faktenfrische_befund_ledger as ledger  # noqa: PLC0415
    fm = frontmatter(roh)
    _, body_start = split_roh(roh)
    try:
        body = ledger.aussage_body(roh[body_start:])
    except Exception:  # noqa: BLE001
        body = roh[body_start:]
    return norm("\n".join([str(fm.get("title") or ""), str(fm.get("description") or ""),
                           str(fm.get("kurzantwort") or ""), body]))


class Historie:
    """Frühere Fassungen eines Artikels aus git (Cache je Slug)."""

    def __init__(self, root: Path = ROOT, max_versionen: int = 200):
        self.root, self.max, self._cache = root, max_versionen, {}

    def fassungen(self, slug: str) -> list[tuple[str, str, set[str]]]:
        if slug in self._cache:
            return self._cache[slug]
        import subprocess  # noqa: PLC0415
        import faktenfrische as ff  # noqa: PLC0415
        pfad = f"content/posts/{slug}/index.md"
        try:
            shas = subprocess.run(["git", "log", "-n", str(self.max), "--format=%H", "--", pfad],
                                  cwd=self.root, capture_output=True, text=True,
                                  timeout=60).stdout.split()
        except Exception:  # noqa: BLE001 – ohne Historie keine Fortgeltung
            shas = []
        out = []
        with tempfile.TemporaryDirectory() as tmp:
            ziel = Path(tmp) / slug / "index.md"
            ziel.parent.mkdir(parents=True)
            for sha in shas:
                try:
                    blob = subprocess.run(["git", "show", f"{sha}:{pfad}"], cwd=self.root,
                                          capture_output=True, text=True, timeout=30).stdout
                except Exception:  # noqa: BLE001
                    continue
                if not blob:
                    continue
                ziel.write_text(blob, encoding="utf-8")
                try:
                    art = ff.lade_artikel(str(ziel))
                    if art:
                        out.append((sha, blob, _hash_varianten(art)))
                except Exception:  # noqa: BLE001 – unlesbare Altfassung überspringen
                    continue
        self._cache[slug] = out
        return out

    def fassung_mit_hash(self, slug: str, ziel_hash: str) -> str | None:
        for _, blob, varianten in self.fassungen(slug):
            if ziel_hash in varianten:
                return blob
        return None


def fortgeltung(befund: dict, roh: str, alte_entscheidung: dict | None,
                historie: "Historie | None") -> str | None:
    """Begründung, wenn eine frühere Entscheidung inhaltlich unverändert fortgilt."""
    if not alte_entscheidung or historie is None:
        return None
    ziel = str(alte_entscheidung.get("geprueft_fassung") or "")
    if not ziel:
        return None
    alt_roh = historie.fassung_mit_hash(befund["slug"], ziel)
    if not alt_roh:
        return None
    try:
        gleich = aussage_vergleich(alt_roh) == aussage_vergleich(roh)
    except Exception:  # noqa: BLE001
        return None
    if not gleich:
        return None
    von = str(alte_entscheidung.get("entschieden_von") or "unbekannt")[:80]
    am = str(alte_entscheidung.get("entschieden_am") or "?")
    return (f"Fortgeltung: Seit der Entscheidung vom {am} ({von}) wurde der Text nur "
            "typografisch oder betrieblich geändert (Groß-/Kleinschreibung, Leerzeichen, "
            "Links, Betriebsflächen); der Wortlaut der Aussagen ist identisch. Die "
            "Entscheidung gilt fort. Deterministisch geprüft vom KI-Autopiloten.")


# ----------------------------------------------------------------------
# Zustand (welche Befunde sind an welcher Fassung schon „unklar“ gewesen?)
# ----------------------------------------------------------------------
def state_laden(pfad: Path = STATE) -> dict:
    try:
        daten = json.loads(Path(pfad).read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {"schema": 1, "befunde": {}}
    except ValueError as exc:
        raise AutopilotFehler(f"{pfad}: kein gültiges JSON ({exc})") from exc
    if not isinstance(daten, dict) or not isinstance(daten.get("befunde"), dict):
        raise AutopilotFehler(f"{pfad}: Schema ungültig")
    return daten


def state_schreiben(daten: dict, pfad: Path = STATE) -> None:
    text = json.dumps(daten, ensure_ascii=False, indent=1, sort_keys=True) + "\n"
    fd, tmp = tempfile.mkstemp(dir=str(Path(pfad).parent), suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        fh.write(text)
    os.replace(tmp, pfad)


# ----------------------------------------------------------------------
# KI-Aufruf über den gemeinsamen Transportweg (T6)
# ----------------------------------------------------------------------
def ki_anbieter() -> list[str]:
    try:
        import faktenfrische as ff  # noqa: PLC0415
        return ff.verfuegbare_anbieter()
    except Exception:  # noqa: BLE001 – ohne KI läuft der deterministische Teil
        return []


def _fehler_kurz(exc: Exception) -> str:
    """Fehlerklasse plus HTTP-Status – und NIE Text aus der Antwort.

    Bis zum 27.12.2026 landete nur der Klassenname im Zustand („RuntimeError“),
    obwohl die Historie den eigentlichen Grund kannte (HTTP 429). Genau diese
    Angabe entscheidet, ob ein Ausfall an der Quote oder am Modell liegt.
    Antworttexte werden bewusst nicht zitiert – sie können Zugangsdaten
    enthalten.
    """
    code = getattr(exc, "code", None)
    if not code:
        code = getattr(getattr(exc, "response", None), "status_code", None)
    return f"{exc.__class__.__name__} {code}" if code else exc.__class__.__name__


def ki_urteil(befund: dict, roh: str, anbieter: list[str], *,
              chat=None, max_versuche: int = 2) -> tuple[dict | None, str]:
    """(Urteil | None, Anbieter/Fehler). `chat` ist für Tests injizierbar."""
    if chat is None:
        import llm_client  # noqa: PLC0415
        def chat(provider, prompt):  # noqa: E306
            return llm_client.chat(provider, prompt=prompt, system=SYSTEM_PROMPT,
                                   temperature=0.1, max_tokens=2048, timeout=60,
                                   attempts=2, require_complete=True,
                                   raise_on_error=True, log_errors=False)
    prompt = prompt_bauen(befund, roh)
    fehler = []
    versuche = 0
    for provider in anbieter:
        if versuche >= max_versuche:
            break
        try:
            antwort = chat(provider, prompt)
        except Exception as exc:  # noqa: BLE001 – nächster Hoster
            fehler.append(f"{provider}: {_fehler_kurz(exc)}")
            continue
        daten = antwort_parsen(antwort)
        if daten is None:
            fehler.append(f"{provider}: ungültiges Antwortformat")
            versuche += 1
            continue
        if len(daten["begruendung"]) < 20:
            fehler.append(f"{provider}: Begründung zu kurz")
            versuche += 1
            continue
        daten["anbieter"] = provider
        if daten["urteil"] == "unklar":
            fehler.append(f"{provider}: unklar")
            versuche += 1
            letzte_unklar = daten
            continue
        return daten, provider
    if "letzte_unklar" in locals():
        return letzte_unklar, "; ".join(fehler)
    return None, "; ".join(fehler) or "kein KI-Anbieter verfügbar"


# ----------------------------------------------------------------------
# Der Lauf
# ----------------------------------------------------------------------
def _datum(text: str) -> dt.date | None:
    try:
        return dt.date.fromisoformat(str(text)[:10])
    except ValueError:
        return None


def befund_bearbeiten(befund: dict, roh: str, *, geschuetzt: bool,
                      anbieter: list[str], state: dict, heute: dt.date,
                      fassung: str, einstellungen: dict, chat=None,
                      nur_deterministisch: bool = False,
                      zaehler: dict | None = None,
                      ki_budget: int | None = None,
                      alte_entscheidung: dict | None = None,
                      historie: "Historie | None" = None,
                      register_befund: bool = False) -> tuple[str, str, str]:
    """(ergebnis, begründung, neuer Rohtext). ergebnis ∈ erledigt|korrigiert|unklar|offen.

    Deterministische Schlüsse kosten nichts und laufen immer; nur KI-Aufrufe
    zählen gegen `ki_budget` (Gratis-Kontingent der Hoster).
    """
    zaehler = zaehler if zaehler is not None else {"ki": 0}
    fort = fortgeltung(befund, roh, alte_entscheidung, historie)
    if fort:
        return "erledigt", fort, roh
    if register_befund:
        # REPARATUR 07.12.2026: Die Rückfallschutz-Register (#911/#996/#1072)
        # verlangen, dass ein Register-Befund mit verschwundenem Anker als
        # „überholt“ offen bleibt, bis ein Mensch die neue Fassung prüft
        # (test_faktenfrische_1072). Ein deterministisches „erledigt“ hat am
        # 07.12. den Deploy blockiert. Automatisch ist hier nur die Fortgeltung
        # einer menschlichen Entscheidung bei reiner Typografie-Änderung.
        return "offen", ("Register-Befund (Rückfallschutz): automatisch nur "
                         "Fortgeltung – sonst bleibt er offen"), roh
    urteil, grund = deterministisch(befund, roh)
    if urteil == "erledigt":
        return "erledigt", grund, roh
    eintrag = state.get("befunde", {}).get(befund["id"]) or {}
    gleiche_fassung = eintrag.get("fassung") == fassung
    versuche = int(eintrag.get("versuche") or 0) if gleiche_fassung else 0
    zuletzt = _datum(eintrag.get("zuletzt") or "") if gleiche_fassung else None
    # Transportausfälle haben einen EIGENEN Zähler (27.12.2026): Ein 429 ist
    # kein fachliches „unklar“ und darf `versuche` nicht hochzählen – sonst
    # würde ein Ausfall reihenweise Befunde „im Zweifel streichen“.
    ki_fehler = int(eintrag.get("ki_fehler") or 0) if gleiche_fassung else 0
    ki_zuletzt = _datum(eintrag.get("ki_zuletzt") or "") if gleiche_fassung else None
    warte = int(einstellungen.get("wiederholung_nach_tagen") or 7)
    ausfall_warte = int(einstellungen.get("ausfall_wiederholung_nach_tagen") or 2)
    ausfall_grenze = int(einstellungen.get("transport_ausfall_grenze") or 5)

    # Regel 5: zweimal unklar an derselben Fassung → im Zweifel streichen.
    if versuche >= 2:
        stelle = str(befund.get("stelle") or "")
        if stelle and stelle_vorhanden(befund, roh) and not geschuetzt:
            neu, warum = satz_streichen(roh, stelle)
            if neu is not None and erledigt_plausibel(befund, neu)[0]:
                return "korrigiert", (
                    "Im Zweifel gestrichen: Die beanstandete Stelle ließ sich in "
                    f"{versuche} KI-Prüfungen nicht sicher bewerten und wurde "
                    "deshalb aus dem Artikel entfernt. KI-Autopilot."), neu
        if (not stelle and befund.get("typ") == "luecke"
                and not zahlen(befund.get("text") or "")):
            return "erledigt", (
                "Ergänzungsvorschlag nicht übernommen: In "
                f"{versuche} KI-Prüfungen wurde keine bestehende Aussage als falsch "
                "bestätigt, und der Autopilot ergänzt keine neuen Inhalte ohne "
                "gesicherten Beleg. KI-Autopilot."), roh
    if nur_deterministisch or not anbieter:
        return "offen", grund, roh
    if zuletzt and (heute - zuletzt).days < warte and versuche > 0:
        return "offen", f"an dieser Fassung zuletzt {zuletzt} unklar – Wiedervorlage nach {warte} Tagen", roh
    # Ein Befund, an dem der TRANSPORT erst kürzlich scheiterte, kostet heute
    # kein Budget. Ohne diese Sperre fräße die immer gleiche Kopfzeile der
    # Liste jeden Tag alle Slots, und die Befunde dahinter kämen nie an die
    # Reihe (Befund 27.12.2026: 22 von 30 Aufrufen ohne jede Spur im Zustand).
    if ki_fehler and ki_zuletzt and (heute - ki_zuletzt).days < ausfall_warte:
        return "ki-ausfall", (
            f"KI-Transport fiel bei diesem Befund am {ki_zuletzt} aus "
            f"({ki_fehler}. Mal) – nächster Versuch nach {ausfall_warte} Tagen"), roh
    if ki_budget is not None and zaehler["ki"] >= ki_budget:
        return "offen", "KI-Budget dieses Laufs erschöpft – nächster Lauf", roh
    # Serienausfall: Wenn der TRANSPORT mehrfach hintereinander nicht liefert,
    # ist er defekt, nicht der einzelne Befund. Dann wird das Tagesbudget nicht
    # weiter verbrannt – es hilft niemandem, 30-mal gegen eine tote Leitung zu
    # rufen (27.12.2026: 30 Slots, 0 Urteile, 0 Spuren im Zustand).
    if zaehler.get("ki_fehler_folge", 0) >= ausfall_grenze:
        return "offen", (f"KI-Transport nach {zaehler['ki_fehler_folge']} Fehlschlägen "
                         "in Folge ausgesetzt – dieser Lauf prüft ihn nicht weiter"), roh

    zaehler["ki"] += 1
    daten, herkunft = ki_urteil(befund, roh, anbieter, chat=chat)
    if daten is None:
        # Kein Urteil ist ein TRANSPORT-Befund, kein Fachbefund: eigener
        # Ausgang, damit der Lauf ihn zählen, verbuchen und melden kann.
        return "ki-ausfall", f"kein KI-Urteil ({herkunft})", roh
    # Ein *verwertbares* Urteil – der einzige Beweis, dass der Kanal lebt.
    # Ohne diesen Zähler ließe sich „der Transport antwortet“ nicht von
    # „der Transport antwortet nicht“ unterscheiden (Kanalwache, 27.12.2026).
    zaehler["ki_urteil"] = int(zaehler.get("ki_urteil") or 0) + 1
    quelle = f"KI-Autopilot ({daten.get('anbieter')})"
    if daten["urteil"] == "erledigt":
        ok, warum = erledigt_plausibel(befund, roh)
        if ok:
            return "erledigt", f"{daten['begruendung']} [{quelle}; Plausibilität: {warum}]", roh
        daten = {"urteil": "unklar", "begruendung": warum}
    if daten["urteil"] == "korrigieren":
        if geschuetzt:
            return "offen", "Korrektur nötig, aber Artikel ist schreibgeschützt (Siegel/Freigabe)", roh
        neu = roh
        gruende = []
        maxk = int(einstellungen.get("max_korrekturen_je_befund") or 3)
        for k in daten["korrekturen"][:maxk]:
            kandidat, warum = korrektur_anwenden(neu, k["alt"], k["neu"])
            if kandidat is None:
                gruende.append(warum)
                neu = None
                break
            neu = kandidat
        if neu is not None and neu != roh and erledigt_plausibel(befund, neu)[0]:
            return "korrigiert", f"{daten['begruendung']} [{quelle}; Text minimal korrigiert]", neu
        grund = "Korrektur verworfen: " + ("; ".join(gruende) or "beanstandete Stelle bliebe unverändert")
    else:
        grund = daten.get("begruendung") or herkunft
    return "unklar", grund, roh


def zustand_ausfall(alt: dict, *, slug: str, fassung: str, heute: dt.date,
                    begruendung: str) -> dict:
    """Zustandseintrag nach einem TRANSPORT-Ausfall (27.12.2026).

    Zwei Invarianten, die dieser Helfer garantiert und die Tests einfrieren:

      1. `versuche` wird NICHT angefasst. Ein 429 ist kein fachliches
         „unklar“; würde er mitzählen, striche der Autopilot nach einem
         Ausfallwochenende reihenweise Befunde „im Zweifel“.
      2. `ki_fehler` zählt nur an DERSELBEN Fassung hoch. Nach einer
         Textänderung beginnt die Sperre neu – der Befund wird also wieder
         geprüft, statt still zu verfallen.
    """
    gleich = alt.get("fassung") == fassung
    neu = dict(alt) if gleich else {}
    neu.update({
        "slug": slug, "fassung": fassung,
        "ki_fehler": (int(alt.get("ki_fehler") or 0) + 1) if gleich else 1,
        "ki_zuletzt": heute.isoformat(), "grund": begruendung[:300]})
    return neu


def _alte_entscheidungen(aliases: dict) -> dict:
    """(slug, befund_id) → letzte dokumentierte Entscheidung (jede Person)."""
    try:
        import f4_entscheidungsvorlage as vorlage  # noqa: PLC0415
        roh = vorlage.entscheidungen(aliases)
    except (Exception, SystemExit):  # noqa: BLE001 – ohne Altentscheidungen keine Fortgeltung
        return {}
    out = {}
    for schluessel, wert in (roh or {}).items():
        if isinstance(wert, list) and wert:
            out[schluessel] = wert[-1]
        elif isinstance(wert, dict):
            out[schluessel] = wert
    return out


def kanal_bericht(alt: dict, *, heute: dt.date, anbieter, aufrufe: int,
                  urteile: int, ausfaelle: int, ausgesetzt: bool,
                  nur_deterministisch: bool = False) -> dict:
    """Kanalbericht eines Laufs – die Spur, die „läuft“ von „liefert“ trennt.

    WARUM (Betreiber-Entscheidung 27.12.2026)
    Vom 26.11. bis 26.12.2026 hat der Autopilot jeden Tag bis zu 30-mal den
    Transportweg gerufen und **kein einziges** verwertbares Urteil erhalten.
    Aus dem Zustand war das nicht zu lesen: kein Zähler, keine Spur, nur
    „offen“. Ein Monat Maschinenausfall sah aus wie ein Monat ruhiger Arbeit.

    Der Bericht ist die kleinste Spur, die das unmöglich macht:
      · `urteile` – vom Transport verwertbar beantwortete Befunde (Beweis,
        dass der Kanal lebt),
      · `ausfaelle` / `ausgesetzt` – wie oft und ob die Stufe abgeschaltet
        wurde,
      · `ohne_urteil_tage` – Läufe in Folge ohne ein einziges Urteil. Der
        Zähler steht bewusst **hier** und nicht im Ledger: er beschreibt die
        Maschine, nicht einen Befund.

    `nur_deterministisch` friert den Zähler ein: ein Trockenlauf beweist
    nichts über den Kanal, er darf ihn weder gesunden noch krank machen.
    """
    vortage = int((alt or {}).get("ohne_urteil_tage") or 0)
    if int(urteile) > 0:
        ohne_urteil = 0
    elif nur_deterministisch:
        ohne_urteil = vortage
    else:
        ohne_urteil = vortage + 1
    return {
        "am": heute.isoformat(),
        "anbieter": list(anbieter or []),
        "aufrufe": int(aufrufe),
        "urteile": int(urteile),
        "ausfaelle": int(ausfaelle),
        "ausgesetzt": bool(ausgesetzt),
        "ohne_urteil_tage": ohne_urteil,
    }


def lauf(*, apply: bool, max_befunde: int | None = None, nur_slug: str | None = None,
         nur_deterministisch: bool = False, heute: dt.date | None = None,
         chat=None, ausgabe=print) -> dict:
    import editorial_review_gate as erg  # noqa: PLC0415
    import faktenfrische_befund_ledger as ledger  # noqa: PLC0415
    heute = heute or dt.date.today()
    if not bm.autopilot_aktiv():
        ausgabe("Betriebsmodell ist nicht `ki-autopilot` – der Autopilot bleibt aus.")
        return {"aktiv": False}
    einstellungen = bm.f4_einstellungen()
    max_befunde = int(max_befunde or einstellungen["max_befunde_pro_lauf"])
    entscheider = bm.entscheider()
    fassungen, aliases = ledger.bestand_identitaeten()
    offen = [b for b in ledger.befunde_mit_status(fassungen=fassungen, aliases=aliases)
             if b.get("entscheidbar")]
    if nur_slug:
        offen = [b for b in offen if b["slug"] == nur_slug]
    # Befunde ohne Textanker (Entscheidung 27.12.2026): kein Regelwerk kann sie
    # zu Ende bringen – weder streichbar (die Stelle ist unbekannt) noch
    # belegbar. Sie kosten deshalb KEIN KI-Budget mehr; die 121 Befunde (18 %)
    # blockierten bisher jeden Lauf, in dem die Kopfzeile der Liste ohnehin
    # schon an der Quote hing. Sie bleiben offen und sichtbar (F4b-Warnung,
    # Fachakte) – nichts wird entschieden, nur nicht mehr vergeblich gefragt.
    ohne_anker = [b for b in offen if not b.get("verfolgbar")]
    offen = [b for b in offen if b.get("verfolgbar")]

    def ist_live(slug: str) -> bool:
        pfad = POSTS / slug / "index.md"
        try:
            return frontmatter(pfad.read_text(encoding="utf-8")).get("draft") is not True
        except Exception:  # noqa: BLE001
            return False

    gruppen: dict[str, list[dict]] = {}
    for b in offen:
        if (POSTS / b["slug"] / "index.md").is_file():
            gruppen.setdefault(b["slug"], []).append(b)
    live_zuerst = bool(einstellungen.get("live_zuerst", True))
    halte_zuerst = bool(einstellungen.get("holds_zuerst", False))

    def ist_hold(slug: str) -> bool:
        if not halte_zuerst:
            return False
        try:
            return ist_faktenfrische_hold_text(
                (POSTS / slug / "index.md").read_text(encoding="utf-8"))
        except OSError:
            return False

    reihenfolge = reihenfolge_gruppen(
        gruppen, lambda s: ist_live(s) if live_zuerst else False,
        ist_hold=ist_hold)
    anbieter = [] if nur_deterministisch else ki_anbieter()
    schutz = schutz_slugs()
    register_ids = register_befund_ids()
    alte = _alte_entscheidungen(aliases)
    historie = Historie()
    state = state_laden()
    state.setdefault("befunde", {})
    # `offen_vorher` bleibt die volle Zahl (nichts wird weggerechnet); die
    # ankerlosen Befunde stehen als eigener Posten daneben.
    bilanz = {"aktiv": True, "offen_vorher": len(offen) + len(ohne_anker),
              "ohne_anker": len(ohne_anker), "geprueft": 0, "erledigt": 0,
              "korrigiert": 0, "unklar": 0, "offen": 0, "artikel_geaendert": 0,
              "ki_aufrufe": 0, "ki_ausfall": 0, "ki_ausgesetzt": False,
              "ki_anbieter": anbieter, "fehler": []}
    # `ki_fehler_folge` zählt Transport-Fehlschläge IN FOLGE. Er steuert die
    # Ausfall-Erkennung (siehe befund_bearbeiten) und wird von jedem echten
    # Urteil zurückgesetzt.
    zaehler = {"ki": 0, "ki_fehler_folge": 0}
    for slug in reihenfolge:
        pfad = POSTS / slug / "index.md"
        roh_start = pfad.read_text(encoding="utf-8")
        geschuetzt, schutzgrund = erg.automatic_write_protected_grund(pfad)
        if not geschuetzt and slug in schutz:
            geschuetzt, schutzgrund = True, schutz[slug]
        roh = roh_start
        fassung = fassungen.get(slug, {}).get("text", "")
        ergebnisse: list[tuple[dict, str, str]] = []
        for b in gruppen[slug]:
            bilanz["geprueft"] += 1
            try:
                ergebnis, begruendung, roh = befund_bearbeiten(
                    b, roh, geschuetzt=geschuetzt, anbieter=anbieter, state=state,
                    heute=heute, fassung=fassung, einstellungen=einstellungen,
                    chat=chat, nur_deterministisch=nur_deterministisch,
                    zaehler=zaehler, ki_budget=max_befunde,
                    alte_entscheidung=alte.get((slug, b["id"])), historie=historie,
                    register_befund=b["id"] in register_ids)
            except AutopilotFehler as exc:
                bilanz["fehler"].append(f"{slug} · {b['id']}: {exc}")
                ergebnis, begruendung = "offen", str(exc)
            if ergebnis == "ki-ausfall":
                zaehler["ki_fehler_folge"] += 1
            elif ergebnis in ("erledigt", "korrigiert", "unklar"):
                zaehler["ki_fehler_folge"] = 0
            ergebnisse.append((b, ergebnis, begruendung))
            ausgabe(f"  {ergebnis:<10} {slug} · {b['id']} – {begruendung[:160]}")
        if not apply:
            for b, ergebnis, _ in ergebnisse:
                # „ki-ausfall“ heißt in der Bilanz `ki_ausfall` – im Trockenlauf
                # darf ein Ausfall nicht als „offen“ verschwinden.
                schluessel = "ki_ausfall" if ergebnis == "ki-ausfall" else ergebnis
                bilanz[schluessel if schluessel in bilanz else "offen"] += 1
            continue
        if roh != roh_start:
            pfad.write_text(roh, encoding="utf-8")
            bilanz["artikel_geaendert"] += 1
        schliessen = [(b, e, g) for b, e, g in ergebnisse if e in ("erledigt", "korrigiert")]
        if schliessen:
            fassungen, aliases = ledger.bestand_identitaeten()
        neue_fassung = fassungen.get(slug, {}).get("text", fassung)
        for b, ergebnis, begruendung in ergebnisse:
            if ergebnis in ("erledigt", "korrigiert"):
                try:
                    ledger.entscheidung_anfuegen(
                        b["id"], von=entscheider,
                        begruendung=f"[{ergebnis}] {begruendung}"[:900],
                        fassungen=fassungen, aliases=aliases, heute=heute)
                    bilanz[ergebnis] += 1
                    state["befunde"].pop(b["id"], None)
                except ledger.LedgerFehler as exc:
                    bilanz["fehler"].append(f"{slug} · {b['id']}: {exc}")
                    bilanz["offen"] += 1
            elif ergebnis == "ki-ausfall":
                # Der Transport hat nicht geliefert. Das wird verbucht, damit
                # der Befund nicht am nächsten Tag erneut das Budget belegt –
                # aber ausdrücklich OHNE `versuche` zu berühren: Ein Ausfall
                # ist kein fachliches „unklar“ und darf nie zur Streichung
                # führen. Bestehende Fachzähler bleiben erhalten.
                bilanz["ki_ausfall"] += 1
                state["befunde"][b["id"]] = zustand_ausfall(
                    state["befunde"].get(b["id"]) or {}, slug=slug,
                    fassung=neue_fassung, heute=heute, begruendung=begruendung)
            else:
                bilanz["unklar" if ergebnis == "unklar" else "offen"] += 1
                if ergebnis == "unklar":
                    alt = state["befunde"].get(b["id"]) or {}
                    versuche = (int(alt.get("versuche") or 0) + 1
                                if alt.get("fassung") == neue_fassung else 1)
                    state["befunde"][b["id"]] = {
                        "slug": slug, "fassung": neue_fassung, "versuche": versuche,
                        "zuletzt": heute.isoformat(), "grund": begruendung[:300]}
    bilanz["ki_aufrufe"] = zaehler["ki"]
    bilanz["ki_urteile"] = int(zaehler.get("ki_urteil") or 0)
    bilanz["ki_ausgesetzt"] = (zaehler["ki_fehler_folge"]
                               >= int(einstellungen.get("transport_ausfall_grenze") or 5))
    if apply:
        noch_offen = {b["id"] for b in ledger.befunde_mit_status()}
        state["befunde"] = {k: v for k, v in state["befunde"].items() if k in noch_offen}
        state["letzter_lauf"] = {"am": heute.isoformat(),
                                 **{k: bilanz[k] for k in ("offen_vorher", "geprueft",
                                                           "erledigt", "korrigiert",
                                                           "unklar", "offen",
                                                           "ki_ausfall", "ki_aufrufe",
                                                           "artikel_geaendert")},
                                 "offen_nachher": len(noch_offen)}
        bilanz["offen_nachher"] = len(noch_offen)
        # ---------------- Kanalbericht (Betreiber-Entscheidung 27.12.2026) ----
        # Ein Transport, der läuft und trotzdem kein einziges verwertbares
        # Urteil liefert, ist ein WERKZEUGFEHLER – kein Inhaltsbefund. Bis
        # hierher war das aus dem Siegel nicht zu lesen: 30 Aufrufe, 0 Urteile,
        # 0 Änderungen sahen genauso aus wie „Bestand offen“, einen Monat lang.
        # Der Autopilot führt deshalb einen eigenen Kanalbericht; die
        # Release-Scorecard macht daraus Exit 2 (`F4-fachbefund-kanal`).
        # Der Zähler `ohne_urteil_tage` läuft über Läufe hinweg weiter, damit
        # ein einzelner Ausfalltag keinen Alarm auslöst, ein Ausfall aber auch
        # nicht stillschweigend zum Normalzustand wird.
        state["kanal"] = kanal_bericht(
            state.get("kanal") or {}, heute=heute, anbieter=anbieter,
            aufrufe=bilanz["ki_aufrufe"], urteile=bilanz["ki_urteile"],
            ausfaelle=bilanz["ki_ausfall"], ausgesetzt=bilanz["ki_ausgesetzt"],
            nur_deterministisch=nur_deterministisch)
        state["schema"] = 1
        state_schreiben(state)
    return bilanz


def bericht(bilanz: dict, apply: bool) -> str:
    if not bilanz.get("aktiv"):
        return "F4-Autopilot: aus (Betriebsmodell)."
    zeilen = [
        "## F4-Autopilot – offene Fachbefunde ohne Menschen geschlossen",
        "",
        f"- Modus: {'schreibend' if apply else 'Trockenlauf'} · KI-Anbieter: "
        f"{', '.join(bilanz['ki_anbieter']) or 'keiner (nur deterministisch)'}",
        f"- offen vorher: **{bilanz['offen_vorher']}** · geprüft: {bilanz['geprueft']} "
        f"· KI-Aufrufe: {bilanz.get('ki_aufrufe', 0)} "
        f"· verwertbare KI-Urteile: **{bilanz.get('ki_urteile', 0)}**",
        f"- erledigt: **{bilanz['erledigt']}** · korrigiert: **{bilanz['korrigiert']}** "
        f"· unklar (Wiedervorlage): {bilanz['unklar']} · offen: {bilanz['offen']}",
        f"- Artikel geändert: {bilanz['artikel_geaendert']}",
    ]
    if bilanz.get("ohne_anker"):
        # Sichtbar bleiben, aber nicht mehr vergeblich fragen: Diese Befunde
        # nennt der Prüfer ohne Stelle im Artikel – sie sind weder streichbar
        # noch belegbar (Entscheidung 27.12.2026).
        zeilen.append(f"- **ohne Textanker: {bilanz['ohne_anker']}** – nicht "
                      "abarbeitbar, kein KI-Budget, kein Freispruch; der "
                      "nächste fällige Prüflauf erhebt sie mit Stelle neu "
                      "(Warnung `F4b-befund-ohne-anker`)")
    if bilanz.get("ki_ausfall"):
        # Ein Ausfall darf nicht wie „nichts zu tun“ aussehen. Bis zum
        # 26.12.2026 hinterließ er keine Spur, und derselbe Befund kostete
        # jeden Tag erneut einen Slot.
        zeilen.append(f"- **KI-Transport ohne verwertbare Antwort: "
                      f"{bilanz['ki_ausfall']} Befund(e)** – verbucht, mit "
                      "kurzer Sperre; zählt nicht als fachliches „unklar“ "
                      "und nie als Streichgrund.")
    if bilanz.get("ki_ausgesetzt"):
        zeilen.append("- **KI-Stufe für diesen Lauf ausgesetzt:** Der Transport "
                      "lieferte mehrfach in Folge nichts. Das Tagesbudget wird "
                      "nicht weiter verbrannt; der nächste Lauf prüft ihn neu.")
    if "offen_nachher" in bilanz:
        zeilen.append(f"- offen nachher: **{bilanz['offen_nachher']}**")
    if bilanz["fehler"]:
        zeilen.append(f"- Hinweise ({len(bilanz['fehler'])}): " + " | ".join(bilanz["fehler"][:5]))
    zeilen.append("")
    if bilanz.get("ki_ausgesetzt"):
        # Ein toter Kanal ist keine redaktionelle Frage, sondern eine
        # Zugangs-/Quotenfrage (Betreibergrenze, `docs/KI-AUTOPILOT.md`).
        # Solange er steht, ist „kein Handlungsbedarf“ eine Unwahrheit.
        zeilen.append("_Der KI-Kanal liefert nichts – das ist kein Inhaltsbefund, "
                      "sondern eine Zugangs-/Quotenfrage (Schlüssel, Gratis-Kontingent). "
                      "Bis dahin ruht der Abbau; Entscheider im Ledger bleibt der "
                      "KI-Autopilot._")
    else:
        if bilanz.get("ki_aufrufe") and not bilanz.get("ki_urteile"):
            # Noch nicht ausgesetzt, aber schon ohne jeden Beleg: der Kanal
            # hat gerufen und nichts zurückgebracht. Das ist eine Maschinen-,
            # keine Inhaltsaussage – und gehört deshalb in den Bericht.
            zeilen.append(f"_Der KI-Kanal hat in diesem Lauf **kein verwertbares "
                          f"Urteil** geliefert ({bilanz['ki_aufrufe']} Aufruf(e)) – "
                          "der Abbau lief allein über das Regelwerk. Bleibt das "
                          "über Tage so, meldet die Release-Scorecard einen "
                          "Werkzeugfehler (Exit 2), keinen Inhaltsbefund._")
        else:
            zeilen.append("_Kein menschlicher Handlungsbedarf. Entscheider im "
                          "Ledger: KI-Autopilot._")
    return "\n".join(zeilen)


# ----------------------------------------------------------------------
# Selbsttest (offline, ohne Netz, ohne Repo-Schreiben)
# ----------------------------------------------------------------------
def selftest() -> int:
    fehler = []

    def soll(bedingung, text):
        if not bedingung:
            fehler.append(text)

    roh = ("---\ntitle: \"Test\"\ndescription: \"Beschreibung mit 145 € Ersparnis pro Woche.\"\n"
           "draft: false\n---\n\n## Rechnen\n\nDie Ersparnis liegt bei 145 € pro Woche. "
           "Danach geht es weiter.\n\n- Achte auf den Preis.\n\n"
           "Ein Haus braucht 18.000 kWh im Jahr; das ist ein Modellwert.\n")
    # Zahlen & Normalisierung
    soll(zahlen("18.000 kWh und 14,9 % sowie 0,130 €") >= {"18000", "14.9", "0.13"}, "Zahlen-Normalform")
    # Link-Ziele überleben das Glätten (Reparatur 07.12.2026, toter Link `././posts`)
    lroh = "---\ntitle: x\n---\n\nSatz.. Mehr im [Puffer](../../posts/a/) .\n"
    soll("](../../posts/a/)" in _zeile_glaetten(lroh, lroh.index("Satz")), "Glätten verändert Linkziel")
    soll(korrektur_anwenden("---\ntitle: x\n---\n\nEin langer Satz ohne Link hier. [x](../../a/)\n",
                            "Ein langer Satz ohne Link hier.", "Ein Satz.")[0] is not None,
         "Korrektur neben Link verworfen")
    soll(norm("[Preisgarantie](../x/) und\u00a0Laufzeit") == "preisgarantie und laufzeit", "Link-Normalform")
    # Deterministisch: Stelle weg + Zahl weg → erledigt
    b1 = {"id": "a", "typ": "praezision", "stelle": "Die Ersparnis liegt bei 99 € pro Tag.", "text": "x"}
    soll(deterministisch(b1, roh)[0] == "erledigt", "D1: Stelle+Zahl entfallen")
    b2 = {"id": "b", "typ": "praezision", "stelle": "Die Ersparnis liegt bei 145 € pro Woche.", "text": "x"}
    soll(deterministisch(b2, roh)[0] is None, "D2: Stelle noch da → kein Schluss")
    b3 = {"id": "c", "typ": "luecke", "text": "Es fehlen 10 € bis 25 € Ersparnis pro Monat."}
    soll(deterministisch(b3, roh)[0] == "erledigt", "D3: ohne Stelle, Werte fehlen → erledigt")
    b3b = {"id": "c2", "typ": "luecke", "text": "Pauschale Behauptung ohne Beleg (Regel 9a/9e)."}
    soll(deterministisch(b3b, roh)[0] is None, "D3b: Regelnummer ist keine Menge")
    b3c = {"id": "c3", "typ": "praezision", "text": "Unpräzise; die Quelle belegt +12,7 %."}
    soll(deterministisch(b3c, roh)[0] is None, "D3c: Präzisionsrüge ohne Stelle → KI")
    soll(mengen("von 10 bis 25 € und 0,20 €/km sowie 58 % (Regel 9a)") == {"10", "25", "0.2", "58"},
         "Mengen-Erkennung")
    b4 = {"id": "d", "typ": "luecke", "text": "Die angegebene Ersparnis von 145 € ist nicht gedeckt."}
    soll(deterministisch(b4, roh)[0] is None, "D4: Wert noch im Text → kein Schluss")
    # Plausibilität
    soll(not erledigt_plausibel(b2, roh)[0], "P1: ungekennzeichnete Zahl bleibt → nicht plausibel")
    b5 = {"id": "e", "typ": "praezision", "stelle": "Ein Haus braucht 18.000 kWh im Jahr", "text": "x"}
    soll(erledigt_plausibel(b5, roh)[0], "P2: gekennzeichnete Zahl → plausibel")
    # Korrekturen: erlaubt / verboten
    neu, w = korrektur_anwenden(roh, "Die Ersparnis liegt bei 145 € pro Woche.",
                                "Die Ersparnis hängt vom Angebot ab.")
    soll(neu is not None and "145 € pro Woche. Danach" not in neu, f"K1: Streichung erlaubt ({w})")
    soll(korrektur_anwenden(roh, "Die Ersparnis liegt bei 145 € pro Woche.",
                            "Die Ersparnis liegt bei 200 € pro Woche.")[0] is None, "K2: neue Zahl verboten")
    soll(korrektur_anwenden(roh, "Die Ersparnis liegt bei 145 € pro Woche.",
                            "Siehe [Quelle](https://example.org).")[0] is None, "K3: Link verboten")
    soll(korrektur_anwenden(roh, "Rechnen", "Schätzen")[0] is None, "K4: Überschrift/zu kurz verboten")
    neu, w = korrektur_anwenden(roh, "Beschreibung mit 145 € Ersparnis pro Woche.",
                                "Beschreibung ohne pauschale Ersparnis.")
    soll(neu is not None and frontmatter(neu)["description"] == "Beschreibung ohne pauschale Ersparnis.",
         f"K6: description editierbar ({w})")
    soll(korrektur_anwenden(roh, "title: \"Test\"\ndescription", "title: x")[0] is None, "K7: Titel gesperrt")
    neu, w = korrektur_anwenden(roh, "Die Ersparnis liegt bei 145 € pro Woche.",
                                "Die Ersparnis liegt bei 145 € pro Woche; das ist ein Modellwert.")
    soll(neu is not None and erledigt_plausibel(b2, neu)[0], f"K8: Kennzeichnung erlaubt+plausibel ({w})")
    # Streichen
    neu, w = satz_streichen(roh, "Die Ersparnis liegt bei 145 € pro Woche.")
    soll(neu is not None and "145 € pro Woche" not in neu and "Danach geht es weiter." in neu,
         f"S1: Satz gestrichen ({w})")
    # Antwortformat
    soll(antwort_parsen('```json\n{"urteil":"erledigt","begruendung":"Steht nicht mehr im Text.","korrekturen":[]}\n```')
         is not None, "A1: JSON in Codezaun")
    soll(antwort_parsen('{"urteil":"vielleicht"}') is None, "A2: unbekanntes Urteil")
    soll(antwort_parsen("kein json") is None, "A3: Freitext")
    # Ende-zu-Ende mit Attrappe: korrigieren → korrigiert
    def attrappe(provider, prompt):
        return json.dumps({"urteil": "korrigieren",
                           "begruendung": "Die Zahl 145 € steht als Tatsache ohne Beleg im Text.",
                           "korrekturen": [{"alt": "Die Ersparnis liegt bei 145 € pro Woche.",
                                            "neu": "Die Ersparnis hängt vom Angebot ab."}]})
    e, g, neu = befund_bearbeiten(b2, roh, geschuetzt=False, anbieter=["attrappe"], state={"befunde": {}},
                                  heute=dt.date(2026, 12, 6), fassung="f", einstellungen={},
                                  chat=attrappe)
    soll(e == "korrigiert" and "145 € pro Woche" not in neu.split("---", 2)[2], f"E1: korrigiert ({e}: {g})")
    e, g, _ = befund_bearbeiten(b2, roh, geschuetzt=True, anbieter=["attrappe"], state={"befunde": {}},
                                heute=dt.date(2026, 12, 6), fassung="f", einstellungen={}, chat=attrappe)
    soll(e == "offen", f"E2: Schreibschutz respektiert ({e})")
    def luegner(provider, prompt):
        return json.dumps({"urteil": "erledigt", "begruendung": "Alles bestens, nichts zu tun hier.",
                           "korrekturen": []})
    e, g, _ = befund_bearbeiten(b2, roh, geschuetzt=False, anbieter=["x"], state={"befunde": {}},
                                heute=dt.date(2026, 12, 6), fassung="f", einstellungen={}, chat=luegner)
    soll(e == "unklar", f"E3: falsches „erledigt“ abgefangen ({e})")
    state = {"befunde": {"b": {"fassung": "f", "versuche": 2, "zuletzt": "2026-11-20"}}}
    e, g, neu = befund_bearbeiten(b2, roh, geschuetzt=False, anbieter=[], state=state,
                                  heute=dt.date(2026, 12, 6), fassung="f", einstellungen={})
    soll(e == "korrigiert" and "145 € pro Woche." not in neu.split("---", 2)[2], f"E4: im Zweifel gestrichen ({e})")
    # Transportausfall (27.12.2026): HTTP 429 / „keine verwertbare Antwort“ ist
    # kein fachliches „unklar“ – eigener Ausgang, ein Slot, kurze Sperre.
    class Gesperrt(RuntimeError):
        code = 429

    def kaputt(provider, prompt):
        raise Gesperrt("HTTP 429")
    zaehler = {"ki": 0}
    e, g, _ = befund_bearbeiten(b2, roh, geschuetzt=False, anbieter=["x"],
                                state={"befunde": {}}, heute=dt.date(2026, 12, 27),
                                fassung="f", einstellungen={}, chat=kaputt, zaehler=zaehler)
    soll(e == "ki-ausfall" and "429" in g, f"E5: Transportausfall hat eigenen Ausgang ({e}: {g})")
    soll(zaehler["ki"] == 1, f"E5b: Ausfall verbraucht genau einen Slot ({zaehler})")
    sperre = {"befunde": {"b": {"fassung": "f", "ki_fehler": 1, "ki_zuletzt": "2026-12-26"}}}
    zaehler2 = {"ki": 0}
    e, g, _ = befund_bearbeiten(b2, roh, geschuetzt=False, anbieter=["x"], state=sperre,
                                heute=dt.date(2026, 12, 27), fassung="f",
                                einstellungen={}, chat=kaputt, zaehler=zaehler2)
    soll(e == "ki-ausfall" and zaehler2["ki"] == 0,
         f"E6: Ausfall-Sperre kostet kein Budget ({e}, ki={zaehler2['ki']})")
    zaehler3 = {"ki": 0}
    e, g, _ = befund_bearbeiten(b2, roh, geschuetzt=False, anbieter=["x"], state=sperre,
                                heute=dt.date(2026, 12, 28), fassung="f",
                                einstellungen={}, chat=kaputt, zaehler=zaehler3)
    soll(e == "ki-ausfall" and zaehler3["ki"] == 1,
         f"E7: nach der Sperre wird wieder gefragt (ki={zaehler3['ki']})")
    # Der Ausfall darf `versuche` NIEMALS hochzählen – sonst würde ein
    # Ausfallwochenende reihenweise Befunde „im Zweifel streichen“.
    alt = {"fassung": "f", "versuche": 1, "zuletzt": "2026-12-20"}
    neu_e = zustand_ausfall(alt, slug="s", fassung="f", heute=dt.date(2026, 12, 27), begruendung="429")
    soll(neu_e.get("versuche") == 1 and neu_e["ki_fehler"] == 1,
         f"E8: Ausfall lässt `versuche` unangetastet ({neu_e})")
    neu_e2 = zustand_ausfall(neu_e, slug="s", fassung="f", heute=dt.date(2026, 12, 29), begruendung="429")
    soll(neu_e2["ki_fehler"] == 2 and neu_e2.get("versuche") == 1,
         f"E9: Ausfall zählt an derselben Fassung hoch ({neu_e2})")
    neu_e3 = zustand_ausfall(neu_e2, slug="s", fassung="g", heute=dt.date(2026, 12, 30), begruendung="429")
    soll(neu_e3["ki_fehler"] == 1 and "versuche" not in neu_e3,
         f"E10: neue Fassung beginnt neu, ohne Altlasten ({neu_e3})")
    # Serienausfall: nach `transport_ausfall_grenze` Fehlschlägen in Folge
    # wird die KI-Stufe eingestellt – lieber nichts als 30-mal ins Leere.
    zaehler5 = {"ki": 0, "ki_fehler_folge": 5}
    e, g, _ = befund_bearbeiten(b2, roh, geschuetzt=False, anbieter=["x"],
                                state={"befunde": {}}, heute=dt.date(2026, 12, 27),
                                fassung="f", einstellungen={}, chat=kaputt,
                                zaehler=zaehler5)
    soll(e == "offen" and "ausgesetzt" in g, f"E12: Ausfallgrenze stoppt die KI-Stufe ({e}: {g})")
    soll(zaehler5["ki"] == 0, f"E12b: kein Aufruf gegen die tote Leitung ({zaehler5})")
    # ... und ein echtes Urteil setzt den Folgezähler zurück (Erholung).
    zaehler6 = {"ki": 0, "ki_fehler_folge": 4}
    e, g, _ = befund_bearbeiten(b2, roh, geschuetzt=False, anbieter=["attrappe"],
                                state={"befunde": {}}, heute=dt.date(2026, 12, 27),
                                fassung="f", einstellungen={}, chat=attrappe,
                                zaehler=zaehler6)
    soll(e == "korrigiert" and zaehler6["ki"] == 1, f"E13: unter der Grenze wird gefragt ({e})")
    # Der Ausfall steht in der Bilanz – „0 Entscheidungen“ darf nicht wie
    # „nichts zu tun“ aussehen.
    text = bericht({"aktiv": True, "ki_anbieter": ["x"], "offen_vorher": 663, "geprueft": 637,
                    "erledigt": 0, "korrigiert": 0, "unklar": 0, "offen": 637,
                    "artikel_geaendert": 0, "ki_aufrufe": 30, "ki_ausfall": 30,
                    "fehler": [], "offen_nachher": 663}, apply=False)
    soll("KI-Transport ohne verwertbare Antwort: 30" in text, "E11: Ausfall steht im Bericht")
    try:
        lade = bm.lade()
        soll(lade.get("modus") in bm.MODI, "Betriebsmodell lesbar")
    except bm.BetriebsmodellFehler as exc:
        fehler.append(f"Betriebsmodell: {exc}")
    # R7: Fokus-Kerne (#763) vor dem Backlog – sonst steht der Test rot,
    # während das KI-Budget die neuen Befunde erst in Tagen erreicht.
    gruppen_r7 = {
        "2026-01-01-alter-backlogartikel": [{"alter_tage": 90}],
        "2026-10-25-strategisch-sparen-so-kannst-du-deine-reisekasse-fuellen":
            [{"alter_tage": 0}],
        "2026-10-14-heizperiode-vorbereiten-im-spaetsommer": [{"alter_tage": 0}],
        "2026-06-01-zweiter-backlogartikel": [{"alter_tage": 40}],
    }
    folge_r7 = reihenfolge_gruppen(gruppen_r7, lambda s: True)
    soll(folge_r7[:2] == [
        "2026-10-14-heizperiode-vorbereiten-im-spaetsommer",
        "2026-10-25-strategisch-sparen-so-kannst-du-deine-reisekasse-fuellen",
    ] and folge_r7[2:] == [
        "2026-01-01-alter-backlogartikel",
        "2026-06-01-zweiter-backlogartikel",
    ], f"R7: Fokus-Kerne zuerst, dann älteste zuerst ({folge_r7})")
    # Kanalbericht (27.12.2026): „läuft“ und „liefert“ sind zwei Dinge.
    # Ein Lauf ohne ein einziges verwertbares Urteil MUSS das im Zustand
    # zeigen – sonst ist ein Monat Ausfall von einem Monat Ruhe nicht zu
    # unterscheiden (genau das war der Befund vom 27.12.2026).
    k1 = kanal_bericht({}, heute=dt.date(2026, 12, 27), anbieter=["groq"],
                       aufrufe=5, urteile=0, ausfaelle=5, ausgesetzt=True)
    soll(k1["urteile"] == 0 and k1["ohne_urteil_tage"] == 1,
         f"Kanalbericht: Ausfall zählt als Tag ohne Urteil ({k1})")
    k2 = kanal_bericht(k1, heute=dt.date(2026, 12, 28), anbieter=["groq"],
                       aufrufe=3, urteile=2, ausfaelle=1, ausgesetzt=False)
    soll(k2["ohne_urteil_tage"] == 0,
         "Kanalbericht: ein Urteil setzt den Ausfallzähler zurück")
    k3 = kanal_bericht(k1, heute=dt.date(2026, 12, 28), anbieter=[],
                       aufrufe=0, urteile=0, ausfaelle=0, ausgesetzt=False,
                       nur_deterministisch=True)
    soll(k3["ohne_urteil_tage"] == k1["ohne_urteil_tage"],
         "Kanalbericht: ein Trockenlauf macht den Kanal nicht krank")
    if fehler:
        for f in fehler:
            print(f"✗ {f}")
        return 1
    print("✅ F4-Autopilot-Selbsttest grün (Regeln 1–6, Korrektur-Schranken, "
          "Attrappen-Lauf, Fokus-Reihenfolge, Transportausfall, Kanalbericht).")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--apply", action="store_true", help="Text und Ledger schreiben")
    ap.add_argument("--max", type=int, default=None, help="höchstens so viele Befunde")
    ap.add_argument("--slug", default=None, help="nur diesen Artikel")
    ap.add_argument("--nur-deterministisch", action="store_true",
                    help="ohne KI-Aufruf (nur Regel 1 und 5)")
    ap.add_argument("--summary", default=os.environ.get("GITHUB_STEP_SUMMARY", ""),
                    help="Markdown-Bilanz zusätzlich hierhin schreiben")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args(argv)
    if args.selftest:
        return selftest()
    try:
        bilanz = lauf(apply=args.apply, max_befunde=args.max, nur_slug=args.slug,
                      nur_deterministisch=args.nur_deterministisch)
    except Exception as exc:  # noqa: BLE001 – Werkzeugfehler sichtbar machen
        print(f"🛑 F4-Autopilot: Werkzeugfehler – {exc.__class__.__name__}: {exc}")
        return 2
    text = bericht(bilanz, args.apply)
    print(text)
    if args.summary:
        try:
            with open(args.summary, "a", encoding="utf-8") as fh:
                fh.write(text + "\n")
        except OSError:
            pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
