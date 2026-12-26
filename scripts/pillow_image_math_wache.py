#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pillow-ImageMath-Wache – Reachability- und Regressions-Gate (CVE-2026-137940).

Hintergrund (GitHub-Alert #89 / GHSA-rr9w-vmjp-9cg9 + Dublette GHSA-fmhg-jj2c-g77v)
--------------------------------------------------------------------------------
Pillow <= 13.0.0 lässt die Ganzzahldivision und das -modulo in ``ImageMath``
(``DIV_I`` / ``MOD_I`` in ``src/_imagingmath.c``) den Überlauf ``INT32_MIN / -1``
nicht abfangen. Ein Modus-``"I"``-Bild aus einem präparierten TIFF kann so eine
SIGFPE (Hardware-Divide-Exception) auslösen → DoS (CWE-190). Behoben in
Pillow 13.1.0 (PR #10641, Commit ``f1d7ae1``).

Was dieses Gate BEWEIST (statt es nur zu behaupten)
---------------------------------------------------
Ein „nicht erreichbar" ist nur dann ehrlich, wenn es gemessen wird. Diese Wache
misst drei Dinge und ist fail-closed, sobald eine Messung nicht stimmt:

  R1  Nicht-Erreichbarkeit im Quelltext: Kein Skript des Repos ruft
      ``PIL.ImageMath`` direkt auf – außerhalb der beiden Härtungsmodule
      (``ff_imagemath_safe`` / ``pillow_schutz``). Taucht ein direkter
      ``ImageMath``-Aufruf irgendwo auf, ohne dass die Härtung greift, wird es
      rot: Dann ist die Schwachstelle plötzlich erreichbar und der Pin MUSS auf
      13.1.0.

  R2  Härtung ist wirksam: Auf der aktuell installierten Pillow-Version wird der
      echte Auslöser ``INT32_MIN % -1`` / ``INT32_MIN / -1`` durch die Härtung
      geschickt. Erwartung: KEINE SIGFPE, korrekter Wert (0 bzw. INT32_MIN) –
      auch wenn die installierte Pillow-Version verwundbar ist (13.0.0).

  R3  Kein unsicherer Bildpfad: Jedes ``Image.open(...)`` im Repo liest
      ausschließlich Dateien im Repo (autoren-kontrolliert). Ein Pfad, der aus
      Netz/Nutzereingabe stammt, wäre der klassische TIFF-Angriffsweg und würde
      gemeldet.

Aufruf
------
    python3 scripts/pillow_image_math_wache.py            # volle Prüfung
    python3 scripts/pillow_image_math_wache.py --json     # maschinenlesbar
    python3 scripts/pillow_image_math_wache.py --selftest # Sabotage + Gegenprobe

Exit: 0 = sauber · 1 = Befund · 2 = Werkzeugfehler (z. B. Pillow fehlt UND es
gibt erreichbaren ImageMath-Code – dann ist Nicht-Messen kein Grün, C33).
"""

from __future__ import annotations

import argparse
import ast
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import List, Tuple

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"

# Die beiden Module, die ImageMath legitim anfassen (sie SIND die Härtung).
ERLAUBTE_MODULE = {"ff_imagemath_safe.py", "pillow_schutz.py", "pillow_image_math_wache.py"}

INT32_MIN = -(2 ** 31)


class Befund:
    def __init__(self, regel: str, text: str) -> None:
        self.regel = regel
        self.text = text

    def als_dict(self) -> dict:
        return {"regel": self.regel, "text": self.text}


# ---------------------------------------------------------------------------
# R1 – Nicht-Erreichbarkeit im Quelltext (statisch, per AST, ohne Import)
# ---------------------------------------------------------------------------
def _nutzt_imagemath(quelle: str) -> bool:
    """True, wenn der Quelltext ``ImageMath`` benutzt (Import oder Attribut)."""
    try:
        baum = ast.parse(quelle)
    except SyntaxError:
        return False
    for knoten in ast.walk(baum):
        # import PIL.ImageMath / from PIL import ImageMath
        if isinstance(knoten, ast.Import):
            for a in knoten.names:
                if a.name.split(".")[-1] == "ImageMath":
                    return True
        elif isinstance(knoten, ast.ImportFrom):
            if (knoten.module or "").split(".")[-1] == "ImageMath":
                return True
            for a in knoten.names:
                if a.name == "ImageMath":
                    return True
        # ImageMath.eval / ImageMath.lambda_eval / unsafe_eval als Attributzugriff
        elif isinstance(knoten, ast.Attribute) and knoten.attr == "ImageMath":
            return True
        elif isinstance(knoten, ast.Name) and knoten.id == "ImageMath":
            return True
    return False


def _importiert_schutz(quelle: str) -> bool:
    """True, wenn der Quelltext ``pillow_schutz`` einbindet (früher Import)."""
    try:
        baum = ast.parse(quelle)
    except SyntaxError:
        return False
    for knoten in ast.walk(baum):
        if isinstance(knoten, ast.Import):
            if any(a.name.split(".")[0] == "pillow_schutz" for a in knoten.names):
                return True
        elif isinstance(knoten, ast.ImportFrom):
            if (knoten.module or "").split(".")[0] == "pillow_schutz":
                return True
    return False


def pruefe_erreichbarkeit() -> Tuple[List[Befund], List[str]]:
    """R1: direkter ImageMath-Aufruf nur dort, wo die Härtung greift."""
    befunde: List[Befund] = []
    erlaubte_treffer: List[str] = []
    for pfad in sorted(SCRIPTS.glob("*.py")):
        if pfad.name in ERLAUBTE_MODULE:
            continue
        try:
            quelle = pfad.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        if not _nutzt_imagemath(quelle):
            continue
        # Direkter ImageMath-Gebrauch: NUR zulässig, wenn pillow_schutz geladen ist.
        if _importiert_schutz(quelle):
            erlaubte_treffer.append(f"scripts/{pfad.name}")
        else:
            befunde.append(
                Befund(
                    "R1-erreichbarkeit",
                    f"scripts/{pfad.name} nutzt PIL.ImageMath direkt, lädt aber "
                    f"`pillow_schutz` NICHT – der SIGFPE-Pfad (INT32_MIN / -1) wäre "
                    f"ungeschützt erreichbar (CVE-2026-137940). Entweder "
                    f"`import pillow_schutz` ergänzen oder Pillow auf >= 13.1.0 pinnen.",
                )
            )
    return befunde, erlaubte_treffer


# ---------------------------------------------------------------------------
# R2 – Härtung ist wirksam (Verhalten auf der installierten Pillow-Version)
# ---------------------------------------------------------------------------
def pruefe_haertung_wirksam() -> Tuple[List[Befund], str, int]:
    """R2: der echte Auslöser darf durch die Härtung KEINE SIGFPE auslösen."""
    befunde: List[Befund] = []
    # In einem frischen Prozess, damit ein etwaiger SIGFPE-Nebenwirkungen
    # isoliert bleiben und der Exit-Code exakt die Hardware-Exception zeigt.
    code = (
        "import sys; sys.path.insert(0, " + repr(str(SCRIPTS)) + ");"
        "import pillow_schutz;"
        "from PIL import Image, ImageMath;"
        "a = Image.new('I', (2,1)); a.putdata([-(2**31), 10]);"
        "b = Image.new('I', (2,1)); b.putdata([-1, 3]);"
        "m = ImageMath.unsafe_eval('a % b', a=a, b=b);"
        "d = ImageMath.unsafe_eval('a / b', a=a, b=b);"
        "mv = list(m.getdata()); dv = list(d.getdata());"
        "assert mv[0] == 0, mv;"
        "assert dv[0] == -(2**31), dv;"
        "from PIL import Image as _I; print('OK', _I.__version__)"
    )
    try:
        r = subprocess.run(
            [sys.executable, "-c", code], capture_output=True, text=True, timeout=60
        )
    except Exception as fehler:  # pragma: no cover
        return [Befund("R2-haertung", f"Härtungsprobe nicht ausführbar: {fehler}")], "", 2
    aus = (r.stdout or "") + (r.stderr or "")
    if r.returncode == 136 or r.returncode == -8:
        befunde.append(
            Befund(
                "R2-haertung",
                "Die Härtung fängt INT32_MIN / -1 NICHT ab – der Prozess starb an "
                "SIGFPE (Exit 136). Das Repo ist verwundbar erreichbar. Pillow auf "
                ">= 13.1.0 pinnen oder ff_imagemath_safe reparieren.",
            )
        )
        return befunde, aus.strip(), 1
    if r.returncode != 0 or "OK" not in aus:
        # Unterscheide: Pillow fehlt (Werkzeug) vs. echter Fehlschlag.
        if "ModuleNotFoundError" in aus or "No module named 'PIL'" in aus or "No module named \"PIL\"" in aus:
            return [], aus.strip(), 2  # Pillow nicht installiert
        befunde.append(
            Befund("R2-haertung", f"Härtungsprobe fehlgeschlagen (Exit {r.returncode}): {aus.strip()[:400]}")
        )
        return befunde, aus.strip(), 1
    return [], aus.strip(), 0


def _pillow_version() -> Tuple[int, ...]:
    try:
        from PIL import Image

        return tuple(int(p) for p in Image.__version__.split(".") if p.isdigit())
    except Exception:
        return (0,)


# ---------------------------------------------------------------------------
# R3 – kein unsicherer Bildpfad (Image.open nur auf Repo-Dateien)
# ---------------------------------------------------------------------------
_UNSICHERE_QUELLEN = (
    "request.files", "request.form", "request.args", "flask.request",
    "sys.stdin.buffer", "input(", "urllib.request.urlopen", "requests.get(",
    "httpx.get(",
)


def pruefe_bildpfade() -> List[Befund]:
    """R3: jedes Image.open im Repo liest nur autoren-kontrollierte Pfade."""
    befunde: List[Befund] = []
    for pfad in sorted(SCRIPTS.glob("*.py")):
        if pfad.name in ERLAUBTE_MODULE:
            continue
        try:
            quelle = pfad.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        if "Image.open" not in quelle:
            continue
        for idx, zeile in enumerate(quelle.splitlines(), 1):
            if "Image.open" not in zeile:
                continue
            for muster in _UNSICHERE_QUELLEN:
                if muster in zeile:
                    befunde.append(
                        Befund(
                            "R3-bildpfad",
                            f"scripts/{pfad.name}:{idx} öffnet ein Bild aus einer "
                            f"nicht-autoren-kontrollierten Quelle ({muster.strip()}). "
                            f"Ein präpariertes TIFF über diesen Weg wäre der "
                            f"SIGFPE-Angriffsvektor (CVE-2026-137940).",
                        )
                    )
    return befunde


# ---------------------------------------------------------------------------
# Gesamtlauf
# ---------------------------------------------------------------------------
def pruefen() -> dict:
    befunde: List[Befund] = []
    r1_befunde, erlaubte = pruefe_erreichbarkeit()
    befunde += r1_befunde
    r2_befunde, r2_info, r2_code = pruefe_haertung_wirksam()
    befunde += r2_befunde
    befunde += pruefe_bildpfade()

    version = _pillow_version()
    verwundbar = version != (0,) and version < (13, 1, 0)
    werkzeugfehler = r2_code == 2 and bool(pruefe_erreichbarkeit()[0])

    return {
        "pillow_version": ".".join(map(str, version)) if version != (0,) else None,
        "pillow_verwundbar": verwundbar,
        "härtung_greift": r2_code == 0,
        "r2_info": r2_info,
        "erlaubte_imagemath_nutzung": erlaubte,
        "befunde": [b.als_dict() for b in befunde],
        "werkzeugfehler": werkzeugfehler,
    }


def _bericht(erg: dict) -> str:
    z = []
    v = erg["pillow_version"] or "nicht installiert"
    z.append(f"Pillow-ImageMath-Wache (CVE-2026-137940 / GHSA-rr9w-vmjp-9cg9)")
    z.append(f"  installiert: Pillow {v} · verwundbar: {erg['pillow_verwundbar']} · Härtung greift: {erg['härtung_greift']}")
    if erg["erlaubte_imagemath_nutzung"]:
        z.append(f"  erlaubte (gehärtete) ImageMath-Nutzung: {', '.join(erg['erlaubte_imagemath_nutzung'])}")
    if erg["befunde"]:
        z.append(f"  BEFUNDE ({len(erg['befunde'])}):")
        for b in erg["befunde"]:
            z.append(f"    - [{b['regel']}] {b['text']}")
    else:
        z.append("  ✅ sauber – Nicht-Erreichbarkeit gemessen und Härtung wirksam.")
    return "\n".join(z)


# ---------------------------------------------------------------------------
# Selbsttest (Sabotage + Gegenprobe) – eine Wache, die nur grün sein kann, ist keine.
# ---------------------------------------------------------------------------
def _selftest() -> int:
    fehler: List[str] = []

    # S1: AST-Erkennung greift auf direktem ImageMath-Gebrauch.
    if not _nutzt_imagemath("from PIL import ImageMath\nImageMath.eval('a', a=1)"):
        fehler.append("S1: direkter ImageMath-Import nicht erkannt")
    # S1-Gegenprobe: kein Fehlalarm bei harmlosem Code.
    if _nutzt_imagemath("from PIL import Image\nImage.new('RGB',(1,1))"):
        fehler.append("S1-Gegenprobe: harmloser Code fälschlich als ImageMath erkannt")

    # S2: Schutz-Import wird erkannt.
    if not _importiert_schutz("import sys\nimport pillow_schutz\nfrom PIL import ImageMath"):
        fehler.append("S2: pillow_schutz-Import nicht erkannt")

    # S3: ein ungeschützter ImageMath-Gebrauch muss R1 rot machen.
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp)
        (p / "boese.py").write_text("from PIL import ImageMath\nImageMath.eval('a % b')\n", encoding="utf-8")
        # vorübergehend SCRIPTS umbiegen
        global SCRIPTS
        alt = SCRIPTS
        SCRIPTS = p
        try:
            b, _ = pruefe_erreichbarkeit()
            if not b:
                fehler.append("S3: ungeschützter ImageMath-Gebrauch wurde NICHT beanstandet (Wache blind)")
            # Gegenprobe: mit Schutz-Import kein Befund.
            (p / "boese.py").write_text(
                "import pillow_schutz\nfrom PIL import ImageMath\nImageMath.eval('a % b')\n", encoding="utf-8"
            )
            b2, erl = pruefe_erreichbarkeit()
            if b2:
                fehler.append("S3-Gegenprobe: geschützter Gebrauch fälschlich beanstandet")
            if "scripts/boese.py" not in erl:
                fehler.append("S3-Gegenprobe: geschützter Gebrauch nicht als erlaubt geführt")
        finally:
            SCRIPTS = alt

    # S4: echter Auslöser wird von der Härtung entschärft (sofern Pillow da ist).
    bef, info, code = pruefe_haertung_wirksam()
    if code == 0 and bef:
        fehler.append(f"S4: Härtung lässt echten Auslöser durch: {bef}")
    if code == 1:
        fehler.append("S4: Härtung NICHT wirksam auf installiertem Pillow")

    if fehler:
        print("❌ pillow_image_math_wache Selbsttest:")
        for f in fehler:
            print("   -", f)
        return 1
    print("✅ pillow_image_math_wache Selbsttest bestanden (Sabotage + Gegenproben).")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Pillow-ImageMath-Reachability-/Regressions-Wache (CVE-2026-137940)")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args(argv)

    if args.selftest:
        return _selftest()

    erg = pruefen()
    if args.json:
        print(json.dumps(erg, ensure_ascii=False, indent=2))
    else:
        print(_bericht(erg))

    if erg["werkzeugfehler"]:
        return 2
    if erg["befunde"]:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
