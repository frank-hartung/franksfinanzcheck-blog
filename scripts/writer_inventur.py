#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Writer-Inventur: Wer schreibt in diesem Repo – und wie? (Phase 2, #1748)

WARUM (28.12.2026, Sanierung Phase 0/2)
--------------------------------------
Branch-Schutz ist nur so stark wie die Liste der Akteure, die ihn
umgehen dürfen. Aktuell tragen 67 von 109 Workflows ein Schreibrecht
(`contents: write` u. a.) – ohne eine vollständige, maschinelle Liste
ist die Migration auf Branch+PR (Issues #1748) nicht plan- oder
messbar. Diese Inventur erzeugt `docs/WRITER-INVENTUR.md` aus den
Workflow-Dateien selbst: kein Handpflege-Dokument, das morgen lügt.

JE WORKFLOW WIRD GESCHÄTZT
--------------------------
* Trigger: Cron-Zeiten, `workflow_dispatch`, Push/PR
* Schreibrechte (aus allen `permissions:`-Blöcken)
* Push-Weg: `scripts/git_sync.sh` · roher `git push` (mit/ohne begründete
  `push-wache: ausnahme`) · `gh pr create` · `scripts/writer_submit.py`
  (der gemeinsame PR-Submit-Kern der Writer-Migration, Phase 2)
* Betriebsverträge: Job-Timeout vorhanden? Concurrency vorhanden?
* Migrationsklasse (Vorschlag): lesend / PR-fähig / über git_sync /
  Sonderweg prüfen / Schreibweg unklar

AUFRUF
------
    python3 scripts/writer_inventur.py --md          # Bericht auf stdout
    python3 scripts/writer_inventur.py --schreiben   # docs/WRITER-INVENTUR.md
    python3 scripts/writer_inventur.py --check       # Exit 1 bei Drift
    python3 scripts/writer_inventur.py --selftest    # Sabotage-Proben

Exit: 0 = grün · 1 = Befund/Drift · 2 = Werkzeugfehler
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORKFLOWS = ROOT / ".github" / "workflows"
ZIEL = ROOT / "docs" / "WRITER-INVENTUR.md"

# Schreibrechte, die für die Migration zählen: alles außer `contents: read`
# und explizitem `none`. (Name -> Anzeige bleibt die YAML-Zeile selbst.)
SCHREIBRECHT = re.compile(
    r"^\s*(contents|issues|pull-requests|actions|packages|deployments|"
    r"checks|statuses|pages|id-token):\s*write\b", re.MULTILINE)
CRON = re.compile(r"""cron:\s*["']([^"']+)["']""")
NAME = re.compile(r"^name:\s*(.+?)\s*$", re.MULTILINE)
# Zeilen, die mit `git push` beginnen (Kommentarzeilen beginnen mit `#`
# und zählen nicht). Ein trailing Kommentar ändert daran nichts – er ist
# im Gegenteil oft die `push-wache: ausnahme`-Begründung.
ROHER_PUSH = re.compile(r"^\s*git\s+push\b", re.MULTILINE)


class WerkzeugFehler(Exception):
    """Die Inventur selbst kann nicht arbeiten (Exit 2)."""


def parse_text(text: str, datei: str) -> dict:
    """Einen Workflow-Text in einen Inventur-Datensatz lesen (rein)."""
    name_m = NAME.search(text)
    name = (name_m.group(1).strip().strip('"').strip("'")
            if name_m else datei.removesuffix(".yml"))
    rechte = sorted(set(SCHREIBRECHT.findall(text)))
    crons = CRON.findall(text)
    roher = ROHER_PUSH.findall(text)
    ausnahme = "push-wache: ausnahme" in text
    via_sync = "git_sync.sh" in text
    via_pr = ("pr create" in text or "writer_submit" in text)
    # Schreibt auch, wer sein Schreibrecht nicht am GITHUB_TOKEN trägt:
    # PR-Submit (App-Token) und git_sync-Aufrufe sind Schreibwege, selbst
    # wenn die deklarierten GITHUB_TOKEN-Rechte nur "read" sind (Pilot-
    # Muster der Writer-Migration: Tokenminimal am Workflow, App-Token
    # least-privilege für Branch+PR).
    schreibt = bool(rechte) or "write-all" in text or via_pr or via_sync or bool(roher)
    if not schreibt:
        klasse = "lesend"
    elif via_pr:
        klasse = "PR-fähig"
    elif via_sync and not roher:
        klasse = "über git_sync.sh"
    elif roher and ausnahme:
        klasse = "Sonderweg (begründet)"
    elif roher:
        klasse = "Sonderweg prüfen"
    else:
        klasse = "Schreibweg unklar"
    return {
        "datei": datei,
        "name": name,
        "rechte": rechte,
        "crons": crons,
        "dispatch": "workflow_dispatch" in text,
        "push_trigger": bool(re.search(r"^\s*push:\s*$", text, re.MULTILINE)),
        "pr_trigger": bool(re.search(r"^\s*pull_request:\s*$", text, re.MULTILINE)),
        "timeout": "timeout-minutes:" in text,
        "concurrency": bool(re.search(r"^concurrency:", text, re.MULTILINE)),
        "via_sync": via_sync,
        "roher_push": len(roher),
        "ausnahme": ausnahme,
        "via_pr": via_pr,
        "schreibt": schreibt,
        "klasse": klasse,
    }


def inventur(workflows: Path = WORKFLOWS) -> list[dict]:
    """Alle Workflows des Bestands lesen – fail-closed bei leerem Bestand."""
    if not workflows.is_dir():
        raise WerkzeugFehler(f"Workflow-Verzeichnis fehlt: {workflows}")
    daten = [parse_text(p.read_text(encoding="utf-8"), p.name)
             for p in sorted(workflows.glob("*.yml"))]
    # Auch .yaml-Dateien zählen, falls je eine entsteht.
    daten += [parse_text(p.read_text(encoding="utf-8"), p.name)
              for p in sorted(workflows.glob("*.yaml"))]
    if not daten:
        raise WerkzeugFehler(f"Kein Workflow in {workflows} gefunden")
    return daten


def _zusammenfassung(daten: list[dict]) -> list[str]:
    schreiber = [d for d in daten if d["schreibt"]]
    zeilen = [
        f"- Workflows gesamt: **{len(daten)}**",
        f"- mit Schreibrecht: **{len(schreiber)}** "
        f"(davon `contents: write`: "
        f"{sum(1 for d in schreiber if 'contents' in d['rechte'])})",
        f"- davon zeitgesteuert (Cron): **{sum(1 for d in daten if d['crons'])}**",
        f"- ohne Job-Timeout: **{sum(1 for d in daten if not d['timeout'])}**",
        f"- ohne Concurrency-Vertrag: **{sum(1 for d in daten if not d['concurrency'])}**",
        f"- mit rohem `git push`: **{sum(d['roher_push'] for d in daten)}** "
        f"({sum(1 for d in daten if d['roher_push'])} Workflows)",
        "",
        "Migrationsklassen (Vorschlag Phase 2):",
    ]
    for klasse in ("lesend", "PR-fähig", "über git_sync.sh",
                   "Sonderweg (begründet)", "Sonderweg prüfen",
                   "Schreibweg unklar"):
        zeilen.append(
            f"- {klasse}: {sum(1 for d in daten if d['klasse'] == klasse)}")
    return zeilen


def bericht_md(daten: list[dict]) -> str:
    """Bericht im Repo-Stil – erzeugt, nicht von Hand gepflegt."""
    zeilen = [
        "# WRITER-INVENTUR – wer schreibt, wie schreibt er?",
        "",
        "> Erzeugt von `scripts/writer_inventur.py --schreiben` aus den "
        "Workflow-Dateien. Nicht von Hand editieren – bei Drift ist "
        "`writer_inventur.py --check` rot. Grundlage der Writer-Migration "
        "in Issue #1748 (Branch-Schutz ohne Blankett-Bypass).",
        "",
        "## Zusammenfassung",
        "",
    ]
    zeilen += _zusammenfassung(daten)
    zeilen += [
        "",
        "## Bestand",
        "",
        "| Workflow | Datei | Cron | Dispatch | Rechte (write) | "
        "Push-Weg | Timeout | Concurrency | Klasse |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for d in daten:
        weg = []
        if d["via_sync"]:
            weg.append("git_sync.sh")
        if d["roher_push"]:
            weg.append(f"roh ×{d['roher_push']}"
                       + (" (Ausnahme)" if d["ausnahme"] else ""))
        if d["via_pr"]:
            weg.append("gh pr create")
        cron = "<br>".join(f"`{c}`" for c in d["crons"]) or "–"
        zeilen.append(
            f"| {d['name']} | `{d['datei']}` | {cron} | "
            f"{'ja' if d['dispatch'] else '–'} | "
            f"{', '.join(d['rechte']) or '–'} | {', '.join(weg) or '–'} | "
            f"{'ja' if d['timeout'] else 'NEIN'} | "
            f"{'ja' if d['concurrency'] else 'NEIN'} | {d['klasse']} |")
    zeilen += [
        "",
        "## Lesart für die Migration (#1748)",
        "",
        "- **lesend**: Kein Schreibrecht – vom Branch-Schutz unberührt.",
        "- **PR-fähig**: Erstellt bereits PRs – auf die gemeinsame "
        "Submit-Bibliothek umstellen, dann ist er der Pilot.",
        "- **über git_sync.sh**: Schreibt über den Sync-Kern – hier setzt "
        "die Umstellung auf Branch+PR an (Kern-Logik bleibt, Ziel wird PR).",
        "- **Sonderweg (begründet)**: Roher Push mit `push-wache: ausnahme` "
        "– Begründung prüfen, meist in die Submit-Bibliothek überführbar.",
        "- **Sonderweg prüfen**: Roher Push ohne Begründung – zuerst "
        "klären, dann migrieren.",
        "- **Schreibweg unklar**: Schreibrecht ohne erkennbaren Push-Weg "
        "(z. B. nur API-/Issue-Schreibrecht) – einzeln ansehen.",
        "",
    ]
    return "\n".join(zeilen)


def selbsttest() -> int:
    """Sabotage-Proben: Die Erkennung muss in beide Richtungen greifen."""
    fehler: list[str] = []

    schreiber = parse_text(
        "name: Test-Schreiber\n"
        "on:\n  schedule:\n    - cron: \"17 6 * * *\"\n"
        "  workflow_dispatch:\n"
        "permissions:\n  contents: write\n"
        "concurrency:\n  group: x\n"
        "jobs:\n  j:\n    timeout-minutes: 5\n    steps:\n"
        "      - run: bash scripts/git_sync.sh \"x\" f.txt\n",
        "test.yml")
    if schreiber["klasse"] != "über git_sync.sh":
        fehler.append(f"git_sync-Schreiber falsch klassiert: {schreiber['klasse']}")
    if schreiber["crons"] != ["17 6 * * *"]:
        fehler.append(f"Cron nicht erkannt: {schreiber['crons']}")
    if not schreiber["schreibt"] or schreiber["rechte"] != ["contents"]:
        fehler.append(f"Schreibrecht nicht erkannt: {schreiber['rechte']}")

    roh = parse_text(
        "name: Roh\non: workflow_dispatch\npermissions:\n  contents: write\n"
        "jobs:\n  j:\n    steps:\n      - run: |\n          git push\n",
        "roh.yml")
    if roh["klasse"] != "Sonderweg prüfen":
        fehler.append(f"Roher Push falsch klassiert: {roh['klasse']}")

    ausnahme = parse_text(
        "name: Ausnahme\non: workflow_dispatch\n"
        "permissions:\n  contents: write\njobs:\n  j:\n    steps:\n"
        "      - run: |\n"
        "          git push  # push-wache: ausnahme – Grund\n",
        "ausnahme.yml")
    if ausnahme["klasse"] != "Sonderweg (begründet)":
        fehler.append(f"Begründeter Sonderweg falsch klassiert: "
                      f"{ausnahme['klasse']}")

    lesend = parse_text(
        "name: Leser\non:\n  pull_request:\npermissions:\n"
        "  contents: read\njobs:\n  j:\n    steps:\n      - run: echo hi\n",
        "leser.yml")
    if lesend["klasse"] != "lesend" or lesend["schreibt"]:
        fehler.append(f"Lesender Workflow falsch klassiert: {lesend['klasse']}")

    # Writer-Migration: PR-Submit über die gemeinsame Bibliothek zählt als
    # Schreiben, auch wenn der GITHUB_TOKEN nur lesend deklariert ist.
    submit = parse_text(
        "name: Submit\\non: workflow_dispatch\\npermissions:\\n"
        "  contents: read\\njobs:\\n  j:\\n    steps:\\n"
        "      - run: python3 scripts/writer_submit.py --workflow x --title t\\n",
        "submit.yml")
    if submit["klasse"] != "PR-fähig":
        fehler.append(f"Writer-Submit falsch klassiert: {submit['klasse']}")
    if not submit["schreibt"]:
        fehler.append("Writer-Submit ohne Schreibrecht erkannt")

    # Kommentarzeilen mit `git push` dürfen kein Roh-Push sein.
    kommentar = parse_text(
        "name: Kommentar\non: workflow_dispatch\n"
        "permissions:\n  contents: write\njobs:\n  j:\n    steps:\n"
        "      - run: |\n          # kein git push hier – nur Text\n"
          "          bash scripts/git_sync.sh --push-only\n",
        "kommentar.yml")
    if kommentar["roher_push"] != 0:
        fehler.append("Kommentar mit 'git push' als Roh-Push gezählt")

    if fehler:
        for f in fehler:
            print(f"❌ Writer-Inventur-Selbsttest: {f}", file=sys.stderr)
        return 1
    print("✅ Writer-Inventur-Selbsttest: 7 Sabotage-Proben grün "
          "(Klassen in beide Richtungen, Cron, Rechte, Kommentar-Falle, "
          "Writer-Submit)")
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    gruppe = parser.add_mutually_exclusive_group()
    gruppe.add_argument("--md", action="store_true", help="Bericht ausgeben")
    gruppe.add_argument("--schreiben", action="store_true",
                        help=f"nach {ZIEL.relative_to(ROOT)} schreiben")
    gruppe.add_argument("--check", action="store_true",
                        help="Exit 1, wenn die Datei vom Bestand abweicht")
    gruppe.add_argument("--selftest", action="store_true",
                        help="Sabotage-Proben")
    args = parser.parse_args(argv)

    if args.selftest:
        return selbsttest()
    try:
        daten = inventur()
    except WerkzeugFehler as exc:
        print(f"❌ Writer-Inventur: {exc}", file=sys.stderr)
        return 2
    bericht = bericht_md(daten)

    if args.schreiben:
        ZIEL.write_text(bericht, encoding="utf-8")
        print(f"✅ {len(daten)} Workflows inventarisiert -> "
              f"{ZIEL.relative_to(ROOT)}")
        return 0
    if args.check:
        if not ZIEL.is_file():
            print(f"❌ Writer-Inventur: {ZIEL.relative_to(ROOT)} fehlt",
                  file=sys.stderr)
            return 1
        if ZIEL.read_text(encoding="utf-8") != bericht:
            print("❌ Writer-Inventur driftet: Datei neu erzeugen mit "
                  "python3 scripts/writer_inventur.py --schreiben",
                  file=sys.stderr)
            return 1
        print(f"✅ Writer-Inventur aktuell: {len(daten)} Workflows, "
              f"{sum(1 for d in daten if d['schreibt'])} mit Schreibrecht")
        return 0
    print(bericht, end="" if bericht.endswith("\n") else "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
