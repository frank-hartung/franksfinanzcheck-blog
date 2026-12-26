#!/usr/bin/env python3
"""stempel_heiler.py – entfernt die zwei Textstempel der eigenen Automatik.

BEFUND (#1691, 26.12.2026)
==========================
Zwei Stempel der Kette stehen weiter im Bestand, obwohl ihre Quelle längst
repariert ist:

  A) „{Keyword} im Check: {Absatz}"
     Der Keyword-Optimizer setzte das Haupt-Keyword vor einen fertigen
     Absatz. Seit 24.12.2026 tut er das nicht mehr (Vorfall „Mietwagen
     buchen im Check: Der Flug ist gelandet …"), die Spuren aber stehen
     in 29 Artikeln. Der Stempel ist doppelt falsch: grammatisch (das
     Keyword steht als Apposition ohne Bezug) und handwerklich (er sagt
     nichts).

  B) „Darum geht es hier konkret: {Keyword}." / „Genau das ist der Hebel:
     {Keyword}."
     Die beiden Dichte-Schablonen (`keyword_optimizer.DICHTE_SCHABLONEN`).
     Sie tragen kein Inhalt, nur das Keyword; die Veröffentlichungs-Wache
     verbietet sie für neue Artikel (`test_publish_gate_uniqueness`).

WARUM NICHT EINFACH LÖSCHEN
===========================
Gemessen am 26.12.2026: In 9 von 11 Artikeln fällt die Keyword-Dichte unter
`keyword_optimizer.DENSITY_MIN` (0,3 %), wenn der Füllsatz ersatzlos
verschwindet. Der Optimizer würde beim nächsten Lauf wieder einen Stempel
setzen – Symptom gegen Symptom. Deshalb bekommt jeder betroffene Artikel
EINEN echten Satz aus `data/stempel_heilung.yaml`, der das Haupt-Keyword
wortgleich trägt und zum Thema gehört.

WAS DER HEILER TUT (deterministisch, offline, fail-closed)
==========================================================
  1. Stempel A: Zeilenanfang bis „ im Check: " wird entfernt, der Rest des
     Absatzes bleibt unverändert (er ist der eigentliche Text).
  2. Stempel B: die Füllsatz-Zeile wird durch den Katalog-Satz ersetzt;
     weitere Füllsätze desselben Artikels fallen weg (einer genügt).
  3. Bei Stempel A wird der Katalog-Satz als eigener Absatz direkt hinter
     den geheilten Absatz gesetzt, damit die Dichte nicht sinkt.
  4. Danach wird GEMESSEN: kein Stempel mehr im Text, Dichte je Artikel
     ≥ DENSITY_MIN, keine zwei Leerzeilen hintereinander. Schlägt eine
     Probe fehl, endet der Lauf mit Befund (kein stilles Grün).

Aufruf:
    python3 scripts/stempel_heiler.py --pruefen   # zeigt nur, was anliegt
    python3 scripts/stempel_heiler.py --heilen    # schreibt (idempotent)
    python3 scripts/stempel_heiler.py --selftest  # Sabotageproben
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
# EINE Messform, nicht zwei: Die Dichte wird mit derselben `norm` gemessen,
# mit der der Optimizer sie misst (Umlaute → ae/oe/ue, alles Nicht-
# Alphanumerische → Leerzeichen). Sonst prüfte der Heiler gegen eine eigene
# Formel und meldete Grün, während der Optimizer weiter Stempel setzt.
from keyword_optimizer import DENSITY_MIN, norm as _opt_norm  # noqa: E402

HIER = Path(__file__).resolve().parent
ROOT = HIER.parent
POSTS = ROOT / "content" / "posts"
KATALOG = ROOT / "data" / "stempel_heilung.yaml"

# Die Form von Stempel A: alles bis „ im Check: " am Zeilenanfang, dahinter
# ein Satzanfang. Die Obergrenze (200 Zeichen) ist eine Sicherung gegen
# Prosa: Steht „ im Check: " erst später, ist es Text und kein Stempel.
# 26.12.2026: Mit 80 Zeichen fiel ein Stempel durch, dessen Kopf einen
# Markdown-Link enthielt („Sieben Gewohnheiten für [finanzielle
# Freiheit](../../posts/…) im Check: …") – der Heiler meldete „sauber",
# obwohl der Stempel stehen blieb. Deshalb: großzügiger Kopf, dafür ein
# harter Satzanfang hinter dem Doppelpunkt.
STEMPEL_A = re.compile(
    r"^(?P<kopf>[^|\n]{1,200}?) im Check: (?P<rest>[A-ZÄÖÜ0-9„\[*].*)$")
# Stempel B: die beiden Schablonen, wortgleich am Zeilenanfang.
STEMPEL_B = ("Darum geht es hier konkret:", "Genau das ist der Hebel:")


def katalog_oben(pfad: Path = KATALOG) -> set[str]:
    """Slugs, deren Katalogsatz VOR den geheilten Absatz gehört (F3)."""
    daten = yaml.safe_load(pfad.read_text(encoding="utf-8")) or {}
    return {str(s) for s in (daten.get("oben") or [])}


def katalog_lesen(pfad: Path = KATALOG) -> dict[str, str]:
    """slug → Ersatzsatz. Fehlt die Datei, ist das ein Werkzeugfehler."""
    if not pfad.exists():
        raise SystemExit(f"❌ Katalog {pfad.relative_to(ROOT)} fehlt.")
    daten = yaml.safe_load(pfad.read_text(encoding="utf-8")) or {}
    eintraege = daten.get("eintraege") or {}
    if not isinstance(eintraege, dict) or not eintraege:
        raise SystemExit("❌ Katalog enthält keine Einträge.")
    return {str(k): " ".join(str(v).split()) for k, v in eintraege.items()}


def frontmatter(text: str) -> tuple[str, str]:
    """(Frontmatter, Body) – ohne YAML zu parsen, nur die Trennlinien."""
    if not text.startswith("---\n"):
        return "", text
    ende = text.find("\n---\n", 3)
    if ende < 0:
        return "", text
    return text[4:ende], text[ende + 5:]


def haupt_keyword(fm: str) -> str:
    """Erstes Keyword aus dem Frontmatter (`keywords:` oder `keyword:`)."""
    treffer = re.search(r"^keywords?:\s*(.+)$", fm, re.M)
    if not treffer:
        return ""
    roh = treffer.group(1).strip().strip("[]")
    erstes = roh.split(",")[0]
    return erstes.strip().strip("\"'").strip()


def _norm(text: str) -> str:
    """Vergleichsform – wortgleich die des Optimizers (eine Messform)."""
    return _opt_norm(text)


def dichte(body: str, keyword: str) -> float:
    """Keyword-Dichte wie im Optimizer (Vorkommen / Wörter)."""
    woerter = re.findall(r"\w+", body)
    if not woerter or not keyword:
        return 0.0
    nk = _norm(keyword)
    kern = next((t for t in nk.split() if len(t) >= 3), nk)
    nb = _norm(body)
    return (nb.count(nk) + nb.count(kern)) / len(woerter)


def stempel_finden(text: str) -> list[str]:
    """Alle Stempelzeilen eines Artikels (für --pruefen und den Abschluss)."""
    funde = []
    for zeile in text.splitlines():
        if STEMPEL_A.match(zeile):
            funde.append(zeile.strip())
        elif any(zeile.strip().startswith(p) for p in STEMPEL_B):
            funde.append(zeile.strip())
    return funde


def heilen(text: str, satz: str, position: str = "danach") -> tuple[str, list[str]]:
    """Heilt einen Artikel. Rückgabe: (neuer Text, Maßnahmen)."""
    fm, body = frontmatter(text)
    zeilen = body.split("\n")
    neu: list[str] = []
    massnahmen: list[str] = []
    satz_gesetzt = False

    for zeile in zeilen:
        treffer = STEMPEL_A.match(zeile)
        if treffer:
            rest = treffer.group("rest")
            massnahmen.append(f"Stempel A entfernt ({treffer.group('kopf').strip()[:40]!r})")
            if not satz_gesetzt:
                # Der echte Satz hält das Keyword im Text. Normalerweise als
                # eigener Absatz HINTER dem geheilten (der Stempel stand am
                # Absatzanfang, der Absatz bleibt der Einstieg). Steht der
                # Stempel aber in einem Artikel, dessen erster Absatz das
                # Primär-Keyword tragen MUSS (F3 der SEO-Parität), kommt der
                # Satz DAVOR – sonst fällt das Keyword aus dem Einstieg.
                if position == "davor":
                    neu.extend([satz, "", rest])
                else:
                    neu.extend([rest, "", satz])
                satz_gesetzt = True
                continue
            neu.append(rest)
            continue
        if any(zeile.strip().startswith(p) for p in STEMPEL_B):
            if not satz_gesetzt:
                neu.append(satz)
                satz_gesetzt = True
                massnahmen.append("Stempel B durch Katalogsatz ersetzt")
            else:
                massnahmen.append("weiterer Stempel B entfernt (Satz steht schon)")
            continue
        neu.append(zeile)

    if not massnahmen:
        return text, []
    body_neu = "\n".join(neu)
    # Aufräumen: nur die Leerzeilen, die durch das Entfernen entstanden sind.
    # Der Rand bleibt unangetastet – die Leerzeile nach dem Frontmatter und
    # der Zeilenumbruch am Dateiende gehören zum Bestand (26.12.2026: Ein
    # `strip("\n")` hatte beides entfernt und damit 34 Dateien unnötig
    # umformatiert).
    body_neu = re.sub(r"\n{3,}", "\n\n", body_neu)
    return f"---\n{fm}\n---\n{body_neu}", massnahmen


def pruefen(root: Path = ROOT, stempel_als_befund: bool = True) -> list[str]:
    """Befunde ohne Schreiben – die Grundlage von --pruefen und --heilen.

    `stempel_als_befund=True` ist der CI-Modus: Jeder Stempel im Bestand ist
    ein Befund (er soll ja verschwinden). Beim Heilen selbst wird er nicht
    als Hindernis gezählt – dort ist er die Arbeit.
    """
    katalog = katalog_lesen()
    befunde: list[str] = []
    for pfad in sorted((root / "content" / "posts").glob("*/index.md")):
        text = pfad.read_text(encoding="utf-8")
        stempel = stempel_finden(text)
        if not stempel:
            continue
        slug = pfad.parent.name
        if stempel_als_befund:
            befunde.append(f"{slug}: Stempel steht noch im Text "
                           f"({len(stempel)}×: „{stempel[0][:50]}…“)")
        if slug not in katalog:
            befunde.append(f"{slug}: Stempel vorhanden, aber kein Katalogsatz "
                           f"in data/stempel_heilung.yaml")
            continue
        fm, body = frontmatter(text)
        kw = haupt_keyword(fm)
        if kw:
            nk = _norm(kw)
            kern = next((t for t in nk.split() if len(t) >= 3), nk)
            satz_norm = _norm(katalog[slug])
            if nk not in satz_norm and kern not in satz_norm:
                befunde.append(f"{slug}: Katalogsatz trägt weder Haupt-Keyword "
                               f"{kw!r} noch dessen Kernwort {kern!r}")
        neu, _ = heilen(text, katalog[slug],
                        "davor" if slug in katalog_oben() else "danach")
        fm_neu, body_neu = frontmatter(neu)
        if stempel_finden(neu):
            befunde.append(f"{slug}: nach der Heilung steht noch ein Stempel")
        if kw:
            d = dichte(body_neu, kw)
            if d < DENSITY_MIN:
                befunde.append(f"{slug}: Dichte nach Heilung {d*100:.2f} % "
                               f"< {DENSITY_MIN*100:.1f} % – Katalogsatz zu dünn")
        if "\n\n\n" in neu:
            befunde.append(f"{slug}: drei Leerzeilen nach der Heilung")
    return befunde


def heilen_alle(root: Path = ROOT, schreiben: bool = True) -> int:
    katalog = katalog_lesen()
    geaendert = 0
    for pfad in sorted((root / "content" / "posts").glob("*/index.md")):
        text = pfad.read_text(encoding="utf-8")
        if not stempel_finden(text):
            continue
        slug = pfad.parent.name
        if slug not in katalog:
            print(f"⏭  {slug}: kein Katalogsatz – übersprungen (Befund oben)")
            continue
        neu, massnahmen = heilen(text, katalog[slug],
                                 "davor" if slug in katalog_oben() else "danach")
        if neu == text:
            continue
        if schreiben:
            pfad.write_text(neu, encoding="utf-8")
        geaendert += 1
        print(f"✓ {slug}: {'; '.join(massnahmen)}")
    return geaendert


def _selftest() -> int:
    """Sabotageproben: Der Heiler muss jeden Fehler sehen, den er heilen soll."""
    fehler: list[str] = []
    basis = """---
title: Test
keywords: "Sparen im Herbst, Herbst"
---

Ein Absatz mit Inhalt.

Sparen im Herbst im Check: Wenn die Heizperiode beginnt, ändern sich Ausgaben.

Genau das ist der Hebel: Sparen im Herbst.

## Häufige Fragen
"""
    neu, massnahmen = heilen(basis, "Sparen im Herbst heißt, Zahlungsrhythmen zu prüfen, bevor die Heizperiode beginnt.")
    if stempel_finden(neu):
        fehler.append("Probe 1: Stempel blieb stehen")
    if "Sparen im Herbst im Check:" in neu:
        fehler.append("Probe 2: Stempel A nicht entfernt")
    if "Genau das ist der Hebel:" in neu:
        fehler.append("Probe 3: Stempel B nicht entfernt")
    if neu.count("Sparen im Herbst heißt") != 1:
        fehler.append("Probe 4: Katalogsatz nicht genau einmal eingesetzt")
    if neu.startswith("---\n---\n") or "title: Test" not in neu:
        fehler.append("Probe 5: Frontmatter beschädigt")
    if "Wenn die Heizperiode beginnt" not in neu:
        fehler.append("Probe 6: Absatztext verloren")
    # Gegenprobe: Prosa, die „ im Check: " nur enthält, bleibt unangetastet.
    prose = ("---\ntitle: X\n---\n\nDer Tarif im Vergleich: 20 Euro. "
             "Ein Satz danach.\n")
    if heilen(prose, "Satz.")[0] != prose:
        fehler.append("Probe 7: Prosa ohne Stempel wurde verändert")
    # Gegenprobe: Idempotenz.
    zweimal, _ = heilen(neu, "Sparen im Herbst heißt, Zahlungsrhythmen zu prüfen, bevor die Heizperiode beginnt.")
    if zweimal != neu:
        fehler.append("Probe 8: zweiter Lauf verändert den Text erneut")
    if fehler:
        print("❌ STEMPEL-HEILER-SELBSTTEST fehlgeschlagen:")
        for f in fehler:
            print(f"   - {f}")
        return 1
    print("✅ STEMPEL-HEILER-SELBSTTEST bestanden (8 Proben, 2 Gegenproben).")
    return 0


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(description="Textstempel der Automatik heilen.")
    p.add_argument("--pruefen", action="store_true")
    p.add_argument("--heilen", action="store_true")
    p.add_argument("--selftest", action="store_true")
    args = p.parse_args(argv)

    if args.selftest:
        return _selftest()

    sys.path.insert(0, str(HIER))
    if args.heilen:
        befunde = pruefen(stempel_als_befund=False)
        if befunde:
            print("❌ Vor der Heilung offene Befunde:")
            for b in befunde:
                print(f"   - {b}")
            # Kataloglücken verhindern die Heilung nicht – sie werden gemeldet
            # und die betroffenen Artikel bleiben unangetastet (fail-closed).
        n = heilen_alle()
        rest = pruefen()
        if rest:
            print(f"❌ Nach der Heilung {len(rest)} Befund(e):")
            for b in rest:
                print(f"   - {b}")
            return 1
        print(f"✅ Stempel-Heilung: {n} Artikel geheilt, keine Stempel mehr im Bestand.")
        return 0

    befunde = pruefen()
    if befunde:
        print(f"❌ Stempel-Befund: {len(befunde)} offene Punkte")
        for b in befunde:
            print(f"   - {b}")
        return 1
    print("✅ Keine Textstempel der Automatik im Bestand.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
