#!/usr/bin/env python3
# ============================================================
#  COVER-NACHZEICHNUNG – nur die messbar Abweichenden, mit Beweis
#  ------------------------------------------------------------
#  WARUM ES DIESES WERKZEUG GIBT (27.12.2026)
#    Der Blog liefert seit #1726 ein selbstgebautes Pillow aus, das gegen die
#    System-Bibliotheken linkt (libfreetype, libjpeg, libraqm). Ein anderer
#    Freetype-Build rastert Glyphen minimal anders, ein anderer libjpeg-Build
#    schreibt andere Bytes bei gleichen Pixeln. Damit weichen gespeicherte
#    Cover von dem ab, was der ausgelieferte Renderer heute zeichnet – der
#    Determinismus-Vertrag meldet das zu Recht.
#
#    Der naheliegende Reflex ist `generate_covers.py --force`. Er ist falsch:
#    Lauf 52134350879 zeichnete 2.961 Dateien (2.775 Bilder) neu, obwohl nur
#    ZEHN Cover messbar abwichen – 97 MB Geschichte ohne Erkenntnisgewinn.
#    Ein Bild zu ersetzen, das die Messung bereits besteht, ist kein Nachweis,
#    sondern Rauschen im Diff.
#
#  DESHALB: MESSEN → GEZIELT ZEICHNEN → BELEGEN → BEWEISEN
#    1. `ki_cover_herkunft.py --pruefen` ist die harte Messung (dieselbe, die
#       die Wache blockiert). Sie nennt die abweichenden Slugs.
#    2. Genau diese Slugs werden einzeln gezeichnet (`--slug … --force`).
#       Lässt sich ein Slug nicht einzeln zeichnen (Ratgeber-Parität), wird
#       die Sechser-Gruppe als Ganzes nachgezogen – sichtbar als Warnung.
#    3. `check_covers.py --fix` zieht die Varianten (WebP-Größen) nach.
#    4. `ki_cover_herkunft.py --heilen` schreibt den Beleg – aber nur für
#       Cover, die die Messung im selben Lauf BESTANDEN haben.
#    5. `ki_cover_herkunft.py --pruefen` beweist den Endzustand.
#
#  NICHT MESSBAR IST NICHT GRÜN (C2)
#    Liefert die Messung kein lesbares JSON, wird NICHTS gezeichnet und das
#    Werkzeug endet mit Exit 2. „Wir zeichnen mal alle nach" ist keine
#    Antwort auf eine kaputte Messung.
#
#  Aufruf:
#    python3 scripts/cover_nachzeichnen.py            # messen, zeichnen, belegen, beweisen
#    python3 scripts/cover_nachzeichnen.py --trocken   # nur messen und zeigen
#    python3 scripts/cover_nachzeichnen.py --json
#    python3 scripts/cover_nachzeichnen.py --selftest
#
#  Exit: 0 = Bestand ist reproduzierbar · 1 = Befund bleibt · 2 = Störung
# ============================================================
"""Zeichnet genau die Cover nach, die die Reproduktionsmessung als abweichend meldet."""

from __future__ import annotations

import json
import os
import subprocess
import sys

BLOG_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRUEFEN = os.path.join("scripts", "ki_cover_herkunft.py")


def slug_aus_befunden(daten: dict) -> list[str]:
    """Slugs aus dem Messbericht – sortiert, ohne Dubletten.

    Der Bericht liefert Klartextzeilen der Form „<slug>: Bild weicht vom
    Renderer ab …". Geschnitten wird am ERSTEN Doppelpunkt, weil Slugs keine
    Doppelpunkte enthalten dürfen, der Text dahinter aber welche haben kann.
    """
    slugs = set()
    for befund in daten.get("befunde", []) or []:
        slug = str(befund).split(":", 1)[0].strip()
        if slug:
            slugs.add(slug)
    return sorted(slugs)


def json_teil(text: str) -> dict | None:
    """Schneidet das JSON aus einer Ausgabe, die auch Klartext enthält.

    `ki_cover_herkunft.py --pruefen --json` schreibt Fortschrittszeilen
    („✓ Cover: …") VOR den Bericht. Ein naives `json.loads(stdout)` scheitert
    daran – und ein Werkzeug, das deswegen „nicht messbar" meldet, wäre ein
    Fehlalarm auf dem Schließpfad der Wache. Geschnitten wird ab der ersten
    öffnenden Klammer, gelesen mit `raw_decode` (ignoriert Text dahinter).
    """
    start = text.find("{")
    if start < 0:
        return None
    try:
        daten, _ = json.JSONDecoder().raw_decode(text[start:])
    except json.JSONDecodeError:
        return None
    return daten if isinstance(daten, dict) else None


def _lauf(*argumente: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, *argumente], cwd=BLOG_DIR,
                          capture_output=True, text=True)


def messen() -> tuple[list[str], dict, str]:
    """Harte Messung. Gibt (Slugs, Bericht, Fehlertext) zurück."""
    lauf = _lauf(PRUEFEN, "--pruefen", "--json")
    if not lauf.stdout.strip():
        return [], {}, f"Messung lieferte keine Ausgabe (Exit {lauf.returncode}): {lauf.stderr[-400:]}"
    daten = json_teil(lauf.stdout)
    if daten is None:
        return [], {}, f"Messbericht ist kein JSON: {lauf.stdout[-300:]}"
    if lauf.returncode not in (0, 1):
        return [], daten, f"Messung gestört (Exit {lauf.returncode}): {lauf.stderr[-400:]}"
    return slug_aus_befunden(daten), daten, ""


def zeichnen(slugs: list[str]) -> tuple[list[str], list[str]]:
    """Zeichnet die Slugs einzeln. Gibt (gezeichnet, gescheitert) zurück."""
    gezeichnet, gescheitert = [], []
    for slug in slugs:
        lauf = _lauf("scripts/generate_covers.py", "--slug", slug, "--force")
        if lauf.returncode == 0:
            gezeichnet.append(slug)
        else:
            gescheitert.append(slug)
            print(f"::warning title=Cover-Nachzeichnung::{slug} ließ sich nicht "
                  f"einzeln zeichnen – Ratgeber-Parität wird als Gruppe gezogen.")
    if gescheitert:
        lauf = _lauf("scripts/generate_covers.py", "--pillars", "--force")
        if lauf.returncode == 0:
            gezeichnet.extend(f"pillar:{s}" for s in gescheitert)
    return gezeichnet, gescheitert


def varianten() -> bool:
    lauf = _lauf("scripts/check_covers.py", "--fix")
    return lauf.returncode == 0


def belege() -> bool:
    lauf = _lauf(PRUEFEN, "--heilen")
    return lauf.returncode == 0


def selftest() -> int:
    """Beweis ohne Netz und ohne Renderer."""
    faelle = [
        ("doppelte Slugs werden zusammengefasst",
         slug_aus_befunden({"befunde": ["a: Bild weicht", "a: Bild weicht"]}), ["a"]),
        ("Sortierung ist stabil",
         slug_aus_befunden({"befunde": ["z: x", "b: y", "m: z"]}), ["b", "m", "z"]),
        ("Schnitt am ersten Doppelpunkt",
         slug_aus_befunden({"befunde": ["2026-01-01-titel: Bild weicht: Grund"]}),
         ["2026-01-01-titel"]),
        ("leerer Bericht ergibt keine Slugs", slug_aus_befunden({"befunde": []}), []),
        ("fehlendes Feld ergibt keine Slugs", slug_aus_befunden({}), []),
        ("Leerzeichen werden entfernt",
         slug_aus_befunden({"befunde": ["  slug-mit-rand : Text"]}), ["slug-mit-rand"]),
    ]
    # Der JSON-Schnitt ist der Punkt, an dem der Lauf 52136243095 starb:
    # Fortschrittszeilen vor dem Bericht dürfen nicht als „nicht messbar"
    # gelten. Geprüft wird der echte Ausgabemix.
    gemischt = ("  ✓ Cover: frugalismus.jpg\n  ✓ Responsive/Modern: 0 Varianten\n"
                '{\n "geprueft": 184,\n "ausserhalb": 9,\n "befunde": ["a.jpg: x"]\n}\n')
    geschnitten = json_teil(gemischt)
    faelle.append(("JSON hinter Klartext wird gefunden",
                   geschnitten.get("geprueft") if geschnitten else None, 184))
    faelle.append(("Müll ohne JSON bleibt None", json_teil("kein json hier"), None))
    fehler = 0
    for name, ist, soll in faelle:
        if ist == soll:
            print(f"   ✅ {name}")
        else:
            print(f"   ✗ {name}: {ist!r} != {soll!r}")
            fehler += 1
    if fehler:
        print(f"🛑 COVER-NACHZEICHNUNG SELBSTTEST: {fehler} von {len(faelle)} Fällen rot")
        return 2
    print(f"✅ COVER-NACHZEICHNUNG SELBSTTEST: {len(faelle)} Fälle grün")
    return 0


def main(argv: list[str] | None = None) -> int:
    import argparse  # noqa: PLC0415

    parser = argparse.ArgumentParser(
        prog="cover_nachzeichnen.py",
        description="Cover, die der ausgelieferte Renderer nicht mehr reproduziert, "
                    "gezielt nachzeichnen und den Endzustand beweisen.")
    parser.add_argument("--trocken", action="store_true", help="nur messen, nichts schreiben")
    parser.add_argument("--json", action="store_true", help="Ergebnis als JSON")
    parser.add_argument("--selftest", action="store_true", help="Beweis ohne Netz und Renderer")
    args = parser.parse_args(argv)

    if args.selftest:
        return selftest()

    slugs, daten, fehler = messen()
    if fehler:
        print(f"🛑 Cover-Nachzeichnung nicht messbar – es wird nichts gezeichnet. {fehler}")
        return 2

    bericht = {"vorher_abweichend": len(slugs), "slugs": slugs,
               "gezeichnet": [], "gescheitert": [], "varianten": None,
               "belege": None, "nachher_abweichend": None}
    print(f"Messung: {daten.get('geprueft', '?')} Cover reproduziert, "
          f"{len(slugs)} weichen ab.")
    if not slugs:
        print("✅ Kein Cover weicht ab – der Bestand ist mit dem ausgelieferten "
              "Renderer reproduzierbar.")
        if args.json:
            print(json.dumps(bericht, ensure_ascii=False, indent=2))
        return 0
    print("Zeichne gezielt nach: " + ", ".join(slugs))
    if args.trocken:
        print("Trockenlauf: es wird nichts geschrieben.")
        if args.json:
            print(json.dumps(bericht, ensure_ascii=False, indent=2))
        return 0

    bericht["gezeichnet"], bericht["gescheitert"] = zeichnen(slugs)
    bericht["varianten"] = varianten()
    bericht["belege"] = belege()

    rest, _, fehler = messen()
    bericht["nachher_abweichend"] = len(rest)
    if args.json:
        print(json.dumps(bericht, ensure_ascii=False, indent=2))
    if fehler:
        print(f"🛑 Beweismessung nach der Nachzeichnung nicht möglich: {fehler}")
        return 2
    if rest:
        print(f"🛑 {len(rest)} Cover weichen weiterhin ab: " + ", ".join(rest))
        return 1
    print(f"✅ Nachzeichnung vollständig: {len(slugs)} Cover neu, "
          f"Belege nachgezogen, Messung grün.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
