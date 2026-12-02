#!/usr/bin/env python3
"""automationen_wache.py – das Regelwerk der Blog-Automatik bleibt ehrlich.

WARUM DIESE WACHE EXISTIERT (02.12.2026)
`data/automationen.yaml` ist die *Single Source of Truth* der Blog-Automatik:
jede Regel („Zap") ist dort als `trigger → filter → aktionen` deklariert, die
Engine `scripts/schaltwerk.py` führt sie aus. Zwei Dinge konnten bisher
unbemerkt kaputtgehen, und beide treffen den Betrieb, nicht die Darstellung:

  A1  FORM       – eine Regel ohne `id`, `trigger`, `aktionen`, mit doppelter
                   `id` oder ein `enabled: true`, das keine Aktion hat. Die
                   Engine überspringt so etwas still – der Kanal ist dann
                   faktisch aus, ohne dass es irgendwo rot wird.
  A2  VERWEIS    – die Regel nennt einen Prüfpfad / eine Dauerheilung als
                   Dateipfad (`docs/…md`, `scripts/…py`), und die Datei gibt es
                   nicht. Genau das passiert beim Aufräumen: 236 Berichte sind
                   am 02.12.2026 nach `docs/archiv/` gewandert. Eine Anleitung,
                   die ins Leere zeigt, ist schlimmer als keine – der Mensch
                   folgt ihr im Störfall.

Beide Prüfungen sind rein lesend, offline und in Sekunden fertig.

Nutzung:
    python3 scripts/automationen_wache.py            # Bericht + Exit-Code
    python3 scripts/automationen_wache.py --check    # CI-Modus
    python3 scripts/automationen_wache.py --md       # Markdown für Step-Summary
    python3 scripts/automationen_wache.py --selftest

Exit: 0 = sauber · 1 = Funde · 2 = Ausführungsfehler
"""
from __future__ import annotations

import argparse
import os
import re
import sys

BLOG_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QUELLE = os.path.join("data", "automationen.yaml")

# Ein Dateipfad in Fließtext: `docs/x.md`, `scripts/y.py` – rückwärts gesucht,
# damit auch `../docs/x.md` trifft. Bewusst nur diese beiden Wurzelordner: ein
# beliebiger Pfad wäre zu fehleranfällig (Platzhalter, URLs, Globs).
PFAD_RE = re.compile(r"(?:^|[\s`\"'(])((?:\.\./)*(?:docs|scripts|data|cloudflare)/[A-Za-z0-9_./-]+\.(?:md|py|yaml|yml|json))")


def lade(quelle: str) -> dict:
    import yaml

    with open(quelle, encoding="utf-8") as fh:
        return yaml.safe_load(fh) or {}


def pruefe_form(daten: dict) -> list[str]:
    befunde: list[str] = []
    regeln = daten.get("regeln") or []
    if not isinstance(regeln, list):
        return ["A1 `regeln` ist keine Liste – die Engine kann nichts lesen"]
    gesehen: set[str] = set()
    for i, regel in enumerate(regeln, 1):
        if not isinstance(regel, dict):
            befunde.append(f"A1 Regel #{i} ist kein Objekt")
            continue
        rid = str(regel.get("id") or "").strip()
        if not rid:
            befunde.append(f"A1 Regel #{i} hat keine `id` – nicht ansprechbar")
        elif rid in gesehen:
            befunde.append(f"A1 doppelte `id` „{rid}\" – Regeln überschreiben sich")
        else:
            gesehen.add(rid)
        if not regel.get("trigger"):
            befunde.append(f"A1 „{rid or '#'+str(i)}\": kein `trigger` – feuert nie")
        aktionen = regel.get("aktionen")
        if not isinstance(aktionen, list) or not aktionen:
            befunde.append(f"A1 „{rid or '#'+str(i)}\": keine `aktionen` – tut nichts")
        elif regel.get("enabled") is True:
            for j, a in enumerate(aktionen, 1):
                if not isinstance(a, dict) or not a.get("typ"):
                    befunde.append(
                        f"A1 „{rid}\": Aktion #{j} ohne `typ` – die Engine bricht "
                        "diese Aktion ab, die Regel bleibt grün")
    return befunde


def pruefe_verweise(daten: dict, root: str) -> list[str]:
    befunde: list[str] = []
    text = open(os.path.join(root, QUELLE), encoding="utf-8").read()
    for m in sorted(set(PFAD_RE.findall(text))):
        pfad = os.path.normpath(os.path.join(root, m))
        if not os.path.exists(pfad):
            befunde.append(f"A2 Verweis ins Leere: `{m}` – Datei fehlt "
                           "(nach docs/archiv/ verschoben? Pfad nachziehen)")
    return befunde


def pruefen(root: str) -> list[str]:
    daten = lade(os.path.join(root, QUELLE))
    return pruefe_form(daten) + pruefe_verweise(daten, root)


def _selftest() -> int:
    import shutil
    import tempfile

    fehler: list[str] = []
    tmp = tempfile.mkdtemp(prefix="automationen-")
    try:
        os.makedirs(os.path.join(tmp, "data"))
        os.makedirs(os.path.join(tmp, "docs"))
        open(os.path.join(tmp, "docs", "DA.md"), "w").close()
        gut = """regeln:
  - id: a
    enabled: true
    trigger: {typ: x}
    aktionen: [{typ: protokoll}]
    pfad: "docs/DA.md"
"""
        open(os.path.join(tmp, QUELLE), "w", encoding="utf-8").write(gut)
        if pruefen(tmp):
            fehler.append(f"gutes Regelwerk gemeldet: {pruefen(tmp)}")

        schlecht = """regeln:
  - id: a
    enabled: true
    trigger: {typ: x}
    aktionen: [{typ: protokoll}]
  - id: a
    trigger: {typ: x}
    aktionen: [{typ: protokoll}]
  - id: b
    enabled: true
    trigger: {typ: x}
    aktionen: [{}]
    pfad: "docs/FEHLT.md"
"""
        open(os.path.join(tmp, QUELLE), "w", encoding="utf-8").write(schlecht)
        befunde = pruefen(tmp)
        if not any("doppelte" in b for b in befunde):
            fehler.append("doppelte id nicht erkannt")
        if not any("ohne `typ`" in b for b in befunde):
            fehler.append("Aktion ohne typ nicht erkannt")
        if not any("FEHLT.md" in b for b in befunde):
            fehler.append("toter Verweis nicht erkannt")
    except Exception as exc:  # noqa: BLE001
        fehler.append(f"Ausführung: {exc.__class__.__name__}: {exc}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    if fehler:
        print("🛑 automationen-Selbsttest FEHLGESCHLAGEN:")
        for f in fehler:
            print("  -", f)
        return 2
    print("✅ Automations-Selbsttest: 2 Fälle grün (Form, tote Verweise).")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Wache über data/automationen.yaml")
    ap.add_argument("--root", default=BLOG_DIR)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--md", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        return _selftest()
    try:
        befunde = pruefen(os.path.realpath(args.root))
    except Exception as exc:  # noqa: BLE001
        print(f"🛑 nicht prüfbar: {exc.__class__.__name__}: {exc}")
        return 2
    if args.md:
        print("### Automations-Regelwerk\n")
        if not befunde:
            print("✅ Regelwerk vollständig, alle Verweise lebend.")
        for b in befunde:
            print(f"- ❌ {b}")
    elif not befunde:
        print("✅ Automations-Regelwerk sauber (Form + Verweise).")
    else:
        print("\n⚠️ Automations-Regelwerk – Befunde:")
        for b in befunde:
            print(f"  ❌ {b}")
    return 1 if befunde else 0


if __name__ == "__main__":
    sys.exit(main())
