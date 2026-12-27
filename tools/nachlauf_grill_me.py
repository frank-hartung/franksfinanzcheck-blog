#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""nachlauf_grill_me.py – den Lizenztext der vendorten Grill-Me-Skills
wiederherstellen, den `npx skills update` nicht kennt.

WARUM (27.12.2026)
------------------
Die Skills `grill-me` und `grilling` (mattpocock/skills, MIT) liegen als
Fremd-Ordner unter `.claude/skills/`. Der Upstream führt die Lizenz **nur in
der Repo-Root**, nicht in den Skill-Ordnern. Der Skills-CLI kopiert genau den
Ordner – also liegt nach jedem `npx skills update` kein `LICENSE.txt` mehr
daneben, und K6 in `scripts/skills_vertrag.py` meldet zwei Befunde: „fremder
Code ohne Lizenztext im Repo". Das ist richtig so (MIT verlangt die Permission
Notice), aber es ist Handarbeit, die man vergisst.

Dieses Skript ist dieser Nachlauf. Es nimmt den Text **aus Git** – der
committete, geprüfte Stand ist die Wahrheit, es gibt keine zweite Kopie des
Lizenztexts im Baum – und schreibt ihn zurück, idempotent (ein zweiter Lauf
ändert nichts). `SKILL.md` fasst es nicht an: der gehört dem Upstream.

Aufruf nach jedem `npx skills update`:

    python3 tools/nachlauf_grill_me.py           # wiederherstellen
    python3 tools/nachlauf_grill_me.py --check   # nur melden (Exit 1)
    python3 tools/nachlauf_grill_me.py --selftest  # Logik-Beweis, offline

Fehlt der committete Lizenztext (weil ein Update samt Löschung committet
wurde), endet der Lauf mit Exit 2 und nennt den Upstream-Weg – raten tut er
nicht.

Exit: 0 = sauber bzw. geschrieben · 1 = --check fand offene Ordner · 2 =
Hausfehler (kein Baum, keine Quelle).
"""
from __future__ import annotations

import argparse
import subprocess
import sys
import tempfile
from pathlib import Path

BLOG_DIR = Path(__file__).resolve().parent.parent
SKILL_ORDNER = Path(".claude/skills")
# Beide Ordner sind ein Werkzeug (`grill-me` verweist auf `grilling`); die
# Lizenz liegt in beiden, weil der Upstream sie nur in der Root führt.
ZIELE = ("grill-me", "grilling")
QUELLE = "grill-me"
UPSTREAM = "https://github.com/mattpocock/skills/blob/main/LICENSE"
GH_BEFEHL = "gh api repos/mattpocock/skills/contents/LICENSE --jq '.content' | base64 -d"
MIT_KOPF = b"MIT License"


def git_show(root: Path, rel: str) -> bytes | None:
    """Der committete Stand einer Datei – ohne Arbeitsbaum anzufassen."""
    lauf = subprocess.run(["git", "show", f"HEAD:{rel}"], cwd=str(root),
                          capture_output=True)
    return lauf.stdout if lauf.returncode == 0 else None


def lizenz_aus_git(root: Path) -> bytes | None:
    """Der geprüfte MIT-Volltext, aus dem ersten Ordner, der ihn trägt."""
    for name in (QUELLE, *ZIELE):
        text = git_show(root, f"{SKILL_ORDNER}/{name}/LICENSE.txt")
        if text and text.startswith(MIT_KOPF):
            return text
    return None


def pruefe(root: Path, text: bytes) -> list[str]:
    """Was der Nachlauf schreiben müsste – leer heißt: nichts zu tun."""
    offen: list[str] = []
    for name in ZIELE:
        ziel = root / SKILL_ORDNER / name / "LICENSE.txt"
        ort = f"{SKILL_ORDNER}/{name}/LICENSE.txt"
        if not ziel.is_file():
            offen.append(f"{ort} fehlt")
        elif ziel.read_bytes() != text:
            offen.append(f"{ort} weicht vom committeten MIT-Volltext ab")
    return offen


def schreibe(root: Path, text: bytes) -> int:
    """Schreibt nur, wo es fehlt oder abweicht. Nicht installierte Ordner
    bleiben unberührt – ein Nachlauf ersetzt kein `npx skills add`."""
    geschrieben = 0
    for name in ZIELE:
        ordner = root / SKILL_ORDNER / name
        if not ordner.is_dir():
            continue
        datei = ordner / "LICENSE.txt"
        if not datei.is_file() or datei.read_bytes() != text:
            datei.write_bytes(text)
            geschrieben += 1
    return geschrieben


def _git(cwd: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=str(cwd), check=True, capture_output=True)


def selftest() -> int:
    """Vier Fälle, offline, in einem Wegwerf-Repo: Quelle, Heilung, Drift,
    fehlender Ordner."""
    fehler: list[str] = []
    with tempfile.TemporaryDirectory() as tmp:
        wurzel = Path(tmp)
        _git(wurzel, "init", "-q")
        quelle = wurzel / SKILL_ORDNER / QUELLE
        quelle.mkdir(parents=True)
        text = MIT_KOPF + b"\n\nTestlauf ohne Adresse\n"
        (quelle / "LICENSE.txt").write_bytes(text)
        _git(wurzel, "add", "-A")
        _git(wurzel, "-c", "user.name=Selbsttest", "-c", "user.email=s@example.invalid",
             "commit", "-q", "-m", "fixture")

        # 1) Quelle: der committete Text wird gefunden.
        if lizenz_aus_git(wurzel) != text:
            fehler.append("Fall 1: committeter MIT-Volltext nicht gefunden")

        # 2) Heilung: zweiter Ordner ohne Lizenz ist offen, `schreibe` heilt.
        zweiter = wurzel / SKILL_ORDNER / ZIELE[1]
        zweiter.mkdir()
        if len(pruefe(wurzel, text)) != 1:
            fehler.append("Fall 2a: fehlender Lizenztext wird nicht gemeldet")
        if schreibe(wurzel, text) != 1 or pruefe(wurzel, text):
            fehler.append("Fall 2b: Nachlauf heilt den fehlenden Text nicht")
        if schreibe(wurzel, text) != 0:
            fehler.append("Fall 2c: zweiter Lauf ist nicht idempotent")

        # 3) Drift: ein veränderter Text ist wieder offen (Update-Spuren).
        (zweiter / "LICENSE.txt").write_bytes(MIT_KOPF + b"\n\nZeiger statt Volltext\n")
        if len(pruefe(wurzel, text)) != 1:
            fehler.append("Fall 3: abweichender Lizenztext wird nicht gemeldet")

        # 4) Nicht installierter Ordner wird nicht erfunden.
        (zweiter / "LICENSE.txt").unlink()
        zweiter.rmdir()
        if schreibe(wurzel, text) != 0:
            fehler.append("Fall 4: Nachlauf legt einen fremden Ordner an")

    if fehler:
        for f in fehler:
            print(f"✗ {f}", file=sys.stderr)
        return 2
    print("✅ nachlauf_grill_me --selftest OK (4 Fälle: Quelle, Heilung, Drift, "
          "fehlender Ordner)")
    return 0


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--check", action="store_true", help="nur melden, nichts schreiben")
    p.add_argument("--selftest", action="store_true", help="Logik-Beweis, offline")
    args = p.parse_args()

    if args.selftest:
        return selftest()
    if not (BLOG_DIR / SKILL_ORDNER).is_dir():
        print(f"✗ {SKILL_ORDNER} fehlt – hier ist kein Skill-Bestand", file=sys.stderr)
        return 2

    text = lizenz_aus_git(BLOG_DIR)
    if text is None:
        print("✗ kein committeter MIT-Volltext gefunden. Erst belegen, dann heilen:\n"
              f"  {GH_BEFEHL} > {SKILL_ORDNER}/{QUELLE}/LICENSE.txt\n"
              f"  Upstream: {UPSTREAM}", file=sys.stderr)
        return 2

    offen = pruefe(BLOG_DIR, text)
    if args.check:
        if offen:
            print("✗ Lizenztext fehlt oder weicht ab – ein `npx skills update` war "
                  "dazwischen:", file=sys.stderr)
            for zeile in offen:
                print(f"  · {zeile}", file=sys.stderr)
            print("  Heilung: python3 tools/nachlauf_grill_me.py", file=sys.stderr)
            return 1
        print(f"✅ Lizenztext liegt in {len(ZIELE)} Ordner(n), unverändert "
              f"({len(text)} Bytes, MIT)")
        return 0

    if not offen:
        print("✅ nichts zu tun – beide Lizenztexte entsprechen dem committeten Stand")
        return 0
    geschrieben = schreibe(BLOG_DIR, text)
    rest = pruefe(BLOG_DIR, text)
    print(f"✅ {geschrieben} Lizenztext(e) wiederhergestellt ({len(text)} Bytes, MIT)")
    if rest:
        for zeile in rest:
            print(f"✗ {zeile}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
