#!/usr/bin/env python3
"""json_einfassung_wache.py – kein Commit mit zusammengelegten JSON-Fassungen.

WARUM DIESE WACHE EXISTIERT (04.12.2026)
========================================
Am 02.12.2026 war `main` im Job „Abhängigkeits-Schutz · Selbstheilung" rot,
und zwar an drei Stellen desselben Musters:

    cloudflare/klick-zaehler/package.json
        "ws": ">=8.23.0"        <- Fassung A (Selbstheilung)
        "ws": "8.23.1"          <- Fassung B (ohne Komma)  -> kein gültiges JSON

    data/abhaengigkeits_schutz_vertrag.json
        "seit": "2026-12-01",
        "seit": "2026-12-02",   <- zwei Fassungen, GÜLTIGES JSON

    data/abhaengigkeits_schutz_belege.jsonl
        seq: 4 ... seq: 4 ...   <- zwei Läufe lasen denselben Kopf

Die ersten zwei sind „Chimären": Zeilenweise übereinandergelegte Fassungen
derselben Datei. Das ist derselbe Mechanismus, den
`integrity_guard._doppelte_schluessel` seit #1039 beschreibt (damals: das
Siegel). Die dritte ist ein Wettlauf (`open("a")` ohne Sperre) und wird seit
04.12. vom Erzeuger verhindert.
Siegel). Die dritte ist ein Wettlauf (`open("a")` ohne Sperre). Die lokale
Schreibsperre schützt Prozesse auf demselben Dateisystem; getrennte Runner
teilen diese Sperre nicht.

DIE LÜCKE, DIE DIESE WACHE SCHLIESST
------------------------------------
`_doppelte_schluessel` lief bisher NUR im Gate – also NACH dem Merge, nach
dem Push, nach dem Bot-Commit. Genau dort, wo die Chimäre entsteht (ein
`git add -A` über einen automatisch zusammengeführten Arbeitsbaum), hat sie
niemand geprüft. Diese Wache steht im Commit-Pfad: `scripts/git_sync.sh`
ruft sie als Notbremse vor jedem Commit auf, in beiden Modi.

WAS GEPRÜFT WIRD
----------------
  J1  Gültiges JSON         – jede `*.json` im Repo, die nicht in einer
                              dokumentierten Ausnahme liegt (Build-Ausgabe,
                              `node_modules`, `public/`, `themes/`)
  J2  Doppelte Schlüssel    – je Objekt; zwei Fassungen derselben Eigenschaft
  J3  JSONL-Zeilen          – jede nicht-leere Zeile einer `*.jsonl` ist ein
                              JSON-Objekt (halb angehängte Zeile = Befund)
  J4  Belegkette            – `data/abhaengigkeits_schutz_belege.jsonl` ist
                              lückenlos verkettet (`seq`, `prev_sha256`,
                              `sha256`) – der Wettlauf-Befund vom 02.12.

Fail-closed: Ein Prüffehler ist Exit 2, keine stille Freigabe.

Nutzung:
    python3 scripts/json_einfassung_wache.py                 # Bericht
    python3 scripts/json_einfassung_wache.py --check         # CI: nur Befunde
    python3 scripts/json_einfassung_wache.py --staged        # nur Index (git_sync)
    python3 scripts/json_einfassung_wache.py --geaendert HEAD~1   # nur Diff
    python3 scripts/json_einfassung_wache.py --selftest

Exit: 0 = sauber · 1 = Befund · 2 = Ausführungsfehler
"""
from __future__ import annotations

import argparse
import json
import importlib
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Iterable, List, Sequence, Tuple

BLOG_DIR = Path(__file__).resolve().parents[1]

# KEINE __pycache__ IM GEMESSENEN BAUM (04.12.2026)
# ------------------------------------------------
# Diese Wache läuft VOR dem Commit, in genau dem Arbeitsbaum, den `git_sync.sh`
# gleich rebased. Ein Import von `integrity_guard` legt dort
# `scripts/__pycache__/…pyc` an – untracked, aber im Weg: `git rebase` bricht
# mit „untracked working tree files would be overwritten" ab (17 Tests von
# `test_git_sync` wurden so rot, ohne dass ein Befund vorlag). Ein Gate darf
# den Baum, den es messen soll, nicht verändern.
sys.dont_write_bytecode = True
if str(BLOG_DIR / "scripts") not in sys.path:
    sys.path.insert(0, str(BLOG_DIR / "scripts"))

from integrity_guard import _doppelte_schluessel  # noqa: E402
if str(BLOG_DIR / "scripts") not in sys.path:
    sys.path.insert(0, str(BLOG_DIR / "scripts"))

_bytecode_vorher = sys.dont_write_bytecode
sys.dont_write_bytecode = True
try:
    from integrity_guard import _doppelte_schluessel  # noqa: E402
finally:
    sys.dont_write_bytecode = _bytecode_vorher

def _lade_heiler():
    # Auch der späte J4-Import darf keinen Git-Arbeitsbaum verschmutzen.
    vorher = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        return importlib.import_module("abhaengigkeits_selbstheilung")
    finally:
        sys.dont_write_bytecode = vorher


# Nicht prüfen: erzeugte Ausgabe, Fremdcode, Caches. Bewusst eng – was hier
# fehlt, wird geprüft (lieber ein Fehlalarm als eine übersehene Chimäre).
AUSNAHMEN = (
    "node_modules/",
    "public/",
    "themes/",
    "resources/",
    ".cache/",
    "dist/",
    "build/",
    "coverage/",
    "tools/wrangler/.wrangler/",
    ".git/",
    "scripts/archiv/",
)

BELEGKETTE = "data/abhaengigkeits_schutz_belege.jsonl"


def _rel(pfad: Path, root: Path) -> str:
    try:
        return pfad.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return pfad.as_posix()


def ist_ausgenommen(rel: str) -> bool:
    return any(rel.startswith(a) for a in AUSNAHMEN)


def _git(root: Path, *args: str) -> str:
    erg = subprocess.run(
        ["git", "-C", str(root), *args],
        capture_output=True, text=True, check=False, timeout=180,
    )
    if erg.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)}: {erg.stderr.strip()[:200]}")
    return erg.stdout


def json_dateien(root: Path, *, staged: bool = False,
                 gegen: str | None = None) -> List[Path]:
    """Alle zu prüfenden `*.json`/`*.jsonl` – Index, Diff oder Bestand."""
    if staged:
        namen = _git(root, "diff", "--cached", "--name-only", "--diff-filter=ACMR").splitlines()
        basis = [root / n for n in namen]
    elif gegen:
        namen = _git(root, "diff", "--name-only", "--diff-filter=ACMR", gegen).splitlines()
        basis = [root / n for n in namen]
    else:
        namen = _git(root, "ls-files").splitlines()
        basis = [root / n for n in namen]
    treffer = []
    for pfad in basis:
        rel = _rel(pfad, root)
                 gegen: str | None = None, head: bool = False) -> List[Path]:
    """Alle zu prüfenden `*.json`/`*.jsonl` – Index, Diff oder Bestand."""
    if staged:
        if _git(root, "diff", "--cached", "--name-only", "--diff-filter=U", "-z"):
            raise RuntimeError("ungelöste Konflikte im Index")
        namen = _git(root, "diff", "--cached", "--name-only", "--diff-filter=ACMRT", "-z").split("\0")
        basis = [root / n for n in namen]
    elif gegen:
        namen = _git(root, "diff", "--name-only", "--diff-filter=ACMRT", "-z", gegen, "HEAD").split("\0")
        basis = [root / n for n in namen]
    elif head:
        namen = _git(root, "ls-tree", "-r", "--name-only", "-z", "HEAD").split("\0")
        basis = [root / n for n in namen]
    else:
        namen = _git(root, "ls-files", "-z").split("\0")
        basis = [root / n for n in namen]
    treffer = []
    for pfad in basis:
        rel = pfad.relative_to(root).as_posix()
        if ist_ausgenommen(rel):
            continue
        if not (rel.endswith(".json") or rel.endswith(".jsonl")):
            continue
        if not pfad.is_file():
            continue  # gelöscht (ACMR filtert, aber Sicherheitsnetz)
        if not (staged or gegen or head) and not pfad.is_file() and not pfad.is_symlink():
            continue
        treffer.append(pfad)
    return sorted(treffer)


_SCHLUESSEL_ZEILE = re.compile(r'^(\s*)"([^"]+)"\s*:')


def benachbarte_doppelte(text: str) -> List[str]:
    """Schlüssel, die in zwei aufeinanderfolgenden Zeilen gleicher Einrückung
    stehen – der Fingerabdruck einer zusammengelegten Fassung.

    `_doppelte_schluessel` kann das NICHT liefern: bei ungültigem JSON bricht
    der Parser ab, bevor er den doppelten Schlüssel sieht. Genau bei der
    Chimäre vom 02.12. (`"ws": ">=8.23.0"` ohne Komma, danach `"ws": "8.23.1"`)
    wäre die Meldung sonst nur „Expecting ',' delimiter" – und der Reparateur
    setzt das Komma nach, statt eine Fassung zu wählen.

    Bewusst eng: NUR direkt aufeinanderfolgende Zeilen mit gleicher
    Einrückung. Gleiche Schlüssel in verschiedenen Objekten (`"name"` in
    jedem Eintrag einer Liste) sind legitim und dürfen nicht anschlagen.
    """
    treffer: List[str] = []
    vorher: Tuple[str, str] | None = None
    for zeile in text.splitlines():
        m = _SCHLUESSEL_ZEILE.match(zeile)
        if not m:
            if zeile.strip() and not zeile.strip().startswith(("}", "]", ",")):
                vorher = None      # Inhalt dazwischen: Nachbarschaft endet
            continue
        einzug, schluessel = m.group(1), m.group(2)
        if vorher == (einzug, schluessel) and schluessel not in treffer:
            treffer.append(schluessel)
        vorher = (einzug, schluessel)
    return treffer


def pruefe_datei(pfad: Path, root: Path) -> List[str]:
    """J1/J2/J3 für eine Datei. Leere Liste = sauber."""
    rel = _rel(pfad, root)
    befunde: List[str] = []
    try:
        text = pfad.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        return [f"J0 {rel}: nicht lesbar ({exc})"]

    return pruefe_text(text, rel)


def pruefe_text(text: str, rel: str) -> List[str]:
    befunde: List[str] = []
    if rel.endswith(".jsonl"):
        for nr, zeile in enumerate(text.splitlines(), start=1):
            if not zeile.strip():
                befunde.append(f"J3 {rel}:{nr}: Leerzeile in einer JSONL-Datei")
                continue
            try:
                json.loads(zeile)          # J3: Gültigkeit steht vor der Einfassung
                obj = json.loads(zeile)    # J3: Gültigkeit steht vor der Einfassung
                if not isinstance(obj, dict):
                    befunde.append(f"J3 {rel}:{nr}: JSONL-Zeile ist kein Objekt")
                    continue
            except json.JSONDecodeError as exc:
                befunde.append(f"J1 {rel}:{nr}: keine gültige JSON-Zeile ({exc.msg}) – "
                               "typisch für ein abgebrochenes Anhängen")
                continue
            try:
                doppelt = _doppelte_schluessel(zeile)
            except json.JSONDecodeError:
                doppelt = []               # Gültigkeit ist oben schon belegt
            if doppelt:
                befunde.append(
                    f"J2 {rel}:{nr}: doppelte Schlüssel ({', '.join(doppelt)}) – "
                    "zwei Fassungen in einer Zeile")
        return befunde

    # .json: erst Gültigkeit, dann EINFASSUNG (auch wenn das JSON nach dem
    # letzten Schlüssel gültig ist, ist eine überlappende Fassung ein Befund).
    try:
        json.loads(text)
    except json.JSONDecodeError as exc:
        befund_txt = (f"J1 {rel}:{exc.lineno}: ungültiges JSON ({exc.msg}) – "
                      "typisch für zwei zeilenweise zusammengelegte Fassungen")
        # Doppelte Schlüssel lassen sich auch in kaputtem JSON finden und sind
        # die eigentliche Ursache – beide nennen, der Fix ist derselbe.
        try:
            doppelt = _doppelte_schluessel(text)
        except json.JSONDecodeError:
            doppelt = []
        for schluessel in benachbarte_doppelte(text):
            if schluessel not in doppelt:
                doppelt.append(schluessel)
        if doppelt:
            befund_txt += (f"; doppelter Schlüssel: {', '.join(doppelt)} "
                           "(kommt zweimal vor – das Komma ist Folge, nicht Ursache)")
        return [befund_txt]

    doppelt = _doppelte_schluessel(text)
    if doppelt:
        befunde.append(
            f"J2 {rel}: doppelte Schlüssel ({', '.join(doppelt)}) – "
            "zwei Fassungen derselben Datei; das JSON ist GÜLTIG, deshalb "
            "fällt es sonst erst im Gate auf")
    return befunde


def pruefe_belegkette(root: Path) -> List[str]:
    """J4: Die Belegkette ist lückenlos – nicht nur gültiges JSON."""
    pfad = root / BELEGKETTE
    if not pfad.is_file():
        return []          # eigene Prüfung; fehlende Datei ist kein Chimären-Befund
    try:
        import abhaengigkeits_selbstheilung as heiler
        heiler = _lade_heiler()
        heiler.pruefe_belegkette(pfad)
    except Exception as exc:  # noqa: BLE001 – KetteKaputt und alles andere
        return [f"J4 {BELEGKETTE}: Belegkette nicht geschlossen ({exc})"]
    return []


def pruefen(root: Path, *, staged: bool = False,
            gegen: str | None = None) -> List[str]:
    befund_funktion: List[str] = []
    for pfad in json_dateien(root, staged=staged, gegen=gegen):
        befund_funktion.extend(pruefe_datei(pfad, root))
    # Belegkette nur prüfen, wenn sie im Prüfumfang liegt oder gar kein Filter
    # gesetzt ist – sonst meldet jede fremde Änderung denselben Befund.
    if not staged and not gegen:
        befund_funktion.extend(pruefe_belegkette(root))
    elif any(_rel(p, root) == BELEGKETTE for p in json_dateien(root, staged=staged, gegen=gegen)):
            gegen: str | None = None, head: bool = False) -> List[str]:
    befund_funktion: List[str] = []
    dateien = json_dateien(root, staged=staged, gegen=gegen, head=head)
    modi = {}
    if staged:
        eintraege = _git(root, "ls-files", "--stage", "-z").split("\0")
        for eintrag in filter(None, eintraege):
            info, name = eintrag.split("\t", 1)
            mode, _, stage = info.split()
            if stage == "0":
                modi[name] = mode
    elif gegen or head:
        eintraege = _git(root, "ls-tree", "-r", "-z", "HEAD").split("\0")
        for eintrag in filter(None, eintraege):
            info, name = eintrag.split("\t", 1)
            modi[name] = info.split()[0]
    for pfad in dateien:
        rel = pfad.relative_to(root).as_posix()
        if staged or gegen or head:
            if modi.get(rel) not in ("100644", "100755"):
                befund_funktion.append(f"J0 {rel}: kein regulärer Git-Blob ({modi.get(rel, 'fehlt')})")
                continue
            # Index bzw. zu pushendes HEAD, niemals ungestagte Bytes.
            text = _git(root, "show", f":{rel}" if staged else f"HEAD:{rel}")
            befund_funktion.extend(pruefe_text(text, rel))
            if rel == BELEGKETTE:
                try:
                    heiler = _lade_heiler()
                    heiler.pruefe_belegkette_text(text, rel)
                except Exception as exc:  # noqa: BLE001
                    befund_funktion.append(f"J4 {rel}: Belegkette nicht geschlossen ({exc})")
        else:
            if pfad.is_symlink():
                befund_funktion.append(f"J0 {rel}: symbolischer Link statt regulärer Datei")
                continue
            befund_funktion.extend(pruefe_datei(pfad, root))
    if not staged and not gegen and not head:
        befund_funktion.extend(pruefe_belegkette(root))
    return befund_funktion


def _selftest() -> int:
    import tempfile

    fehler: List[str] = []
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "data").mkdir()
        (root / "gut.json").write_text('{"a": {"x": 1}, "b": 2}\n', encoding="utf-8")
        (root / "chimäre.json").write_text(
            '{\n  "a": {\n    "seit": "2026-12-01",\n    "seit": "2026-12-02"\n  }\n}\n',
            encoding="utf-8")
        (root / "kaputt.json").write_text(
            '{\n  "a": {\n    "seit": "2026-12-01",\n'
            '    "grund": "x"\n    "seit": "2026-12-02"\n  }\n}\n', encoding="utf-8")
        (root / "gut.jsonl").write_text('{"a": 1}\n{"b": 2}\n', encoding="utf-8")
        (root / "halb.jsonl").write_text('{"a": 1}\n{"b": 2', encoding="utf-8")

        if pruefe_datei(root / "gut.json", root):
            fehler.append("J1: saubere Datei als Befund gemeldet")
        if pruefe_datei(root / "gut.jsonl", root):
            fehler.append("J3: saubere JSONL als Befund gemeldet")

        treffer = pruefe_datei(root / "chimäre.json", root)
        if not treffer or "J2" not in treffer[0]:
            fehler.append(f"J2: GÜLTIGES JSON mit zwei Fassungen nicht erkannt: {treffer}")
        treffer = pruefe_datei(root / "kaputt.json", root)
        if not treffer or "J1" not in treffer[0]:
            fehler.append(f"J1: kaputtes JSON (fehlendes Komma) nicht erkannt: {treffer}")
        treffer = pruefe_datei(root / "halb.jsonl", root)
        if not treffer or "J1" not in treffer[0]:
            fehler.append(f"J3: halb angehängte Zeile nicht erkannt: {treffer}")

        # J4: zerrissene Kette (der Befund vom 02.12.)
        try:
            import abhaengigkeits_selbstheilung as heiler
            heiler = _lade_heiler()
            leer = heiler.Messbild(0, [], [], [])
            kette = root / BELEGKETTE
            for _ in range(2):
                heiler.haenge_beleg_an(
                    kette, klasse="GEHEILT", befund_id="t", vorher=leer, nachher=leer,
                    geheilte_ghsa=[], schritte=["p"], install_skript_pakete=[],
                    gruende=["p"], zeit_utc="2026-12-04T00:00:00Z", lauf_id="l")
            if pruefe_belegkette(root):
                fehler.append("J4: geschlossene Kette als Befund gemeldet")
            zeilen = kette.read_text(encoding="utf-8").splitlines()
            doppelt = json.loads(zeilen[-1])
            doppelt["seq"] = 1          # Kopf doppelt – genau der Fehler
            zeilen[-1] = json.dumps(doppelt, sort_keys=True, ensure_ascii=False)
            kette.write_text("\n".join(zeilen) + "\n", encoding="utf-8")
            if not pruefe_belegkette(root):
                fehler.append("J4: zerrissene Kette (doppelter `seq`) nicht erkannt")
        except ImportError:
            fehler.append("J4: abhaengigkeits_selbstheilung nicht importierbar")

    if fehler:
        for f in fehler:
            print(f"✗ {f}")
        return 1
    print("✅ JSON-Einfassung: 4 Fälle grün (gültig, zwei Fassungen, kaputt, "
          "zerrissene Belegkette) + 2 Fehlalarm-Gegenproben")
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="Kein Commit mit zusammengelegten JSON-Fassungen (Chimären).")
    ap.add_argument("--root", default=str(BLOG_DIR))
    ap.add_argument("--check", action="store_true",
                    help="CI-Modus: nur Befunde, Exit 1 bei Fund")
    ap.add_argument("--staged", action="store_true",
                    help="nur den Index prüfen (Aufruf aus scripts/git_sync.sh)")
    ap.add_argument("--geaendert", default=None, metavar="REF",
                    help="nur Dateien, die sich gegen REF geändert haben")
    ap.add_argument("--head", action="store_true", help="alle Dateien aus HEAD prüfen")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args(argv)

    if args.selftest:
        return _selftest()

    root = Path(args.root).resolve()
    try:
        befund_funktion = pruefen(root, staged=args.staged, gegen=args.geaendert)
    except (RuntimeError, OSError) as exc:
    if sum((bool(args.staged), bool(args.geaendert), bool(args.head))) > 1:
        ap.error("--staged, --geaendert und --head schließen sich aus")
    root = Path(args.root).resolve()
    try:
        befund_funktion = pruefen(root, staged=args.staged, gegen=args.geaendert, head=args.head)
    except (RuntimeError, OSError, UnicodeError, subprocess.TimeoutExpired) as exc:
        print(f"::error title=JSON-Einfassung::Prüfung nicht möglich: {exc}")
        return 2

    if befund_funktion:
        for b in befund_funktion[:60]:
            print(f"::error title=JSON-Einfassung::{b}")
        print(f"\n🛑 {len(befund_funktion)} Befund(e): zwei Fassungen in einer Datei. "
              "Heilen heißt EINE Fassung wählen (Inhaltlich stärkere gewinnt), "
              "nicht Kommas nachtragen.")
              "Ursache und Fassungen prüfen; nicht blind Kommas nachtragen.")
        return 1
    print("✅ JSON-Einfassung sauber: keine doppelten Schlüssel, keine halbe Zeile.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
