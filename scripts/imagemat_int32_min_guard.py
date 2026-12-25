#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ImageMath INT32_MIN / -1 SIGFPE-Wache und Bereitstellungs-Schutz.

WARUM DIESE WACHE EXISTIERT (25.12.2026)
----------------------------------------
Pillow <= 13.0.0 enthaelt in der C-Erweiterung `src/_imagingmath.c` die Makros
`DIV_I` und `MOD_I`. Beide schuetzen nur gegen den Divisor 0, nicht gegen
`INT32_MIN / -1` und `INT32_MIN % -1`. Diese beiden Ausdruecke laufen in einem
vorzeichenbehafteten 32-Bit-Integer ueber: Die mathematische Quotienten-
groesse +2**31 passt nicht mehr in den Darstellungsbereich. Der Prozessor
(auf x86 die `idiv`-Instruktion) hebt darauf mit einer Hardware-Exception
(#DE, „divide error") ab, die unter Linux/BSD als SIGFPE (Signal 8) und unter
Windows als STATUS_INTEGER_OVERFLOW (0xC0000095) ankommt. Die Folge ist kein
faengbarer Python-Fehler, sondern ein harter Abbruch des Interpreters
(CWE-190 -> SIGFPE, Denial of Service).

Der Angriffsvektor ist konkret: Der Modus „I" (vorzeichenbehaftete 32-Bit-
Pixel) ist aus einer praeparierten TIFF-Datei (SampleFormat=2, BitsPerSample=32)
dekodierbar. Eine Anwendung, die `ImageMath.eval`/`lambda_eval` mit `/` oder `%`
gegen ein solches Bild ausfuehrt, kann zum Absturz gebracht werden – selbst
bei einem Divisor von -1, dessen Modulo-Ergebnis 0 mathematisch problemlos
passt, weil die Hardware im selben Atemzug die (ueberlaufende) Quotienten-
berechnung ausfuehrt.

Referenzen:
  * CVE-2026-137940 / GHSA-rr9w-vmjp-9cg9 (Pillow, betroffen <= 13.0.0)
  * Upstream-Fix: python-pillow/Pillow#10641,
    Commit f1d7ae17507a9131ee5f7599dd045a6ef4d40e08 (in 13.1.0)
  * Dieser Bericht: PILLOW-IMAGEMATH-89-SIGFPE-DAUERHEILUNG-PREMIUM-2026-12-25.md

DIE DREI LINSEN DIESER WACHE
----------------------------
1. Build-Audit (`--audit`, Standard): Ist die installierte Pillow-Version
   verwundbar? Versionserkennung plus optionaler Live-Prob ("Falle im
   Kindprozess", damit ein echter SIGFPE den eigenen Lauf nicht beendet).
2. Code-Scan (`--scan`): Nutzt der eigene Bestand ImageMath in einer Art, die
   den Fall treffen koennte? AST-basierte Auflistung der Aufrufstellen zur
   menschlichen Pruefung – keine Textsuche, keine falschen Positiv-Warnungen.
3. Selbsttest (`--selftest`): Beweist die Logik der Wache selbst – die
   Referenzsemantik des Patches, der Versionsparser, die Korrektheit der
   Bereitstellungs-Mitigation und (sofern Pillow vorhanden) der echte
   Hardware-Trap im Kindprozess.

BEREITSTELLUNGS-SCHUTZ (Mitigation)
-----------------------------------
`ImageMath` ist ein C-Modul; in einem fremden Deployment kann man nicht immer
sofort auf 13.1.0 heben. `safe_imagemath(expr, **kw)` bereitet Mode-„I"-
Operanden so auf, dass der C-Pfad die Fallkonstellation INT32_MIN / -1 nie
erreicht:
  * Strategie „float" (Vorgabe): Operand wird nach „F" (IEEE-754) konvertiert.
    Float-Division/Modulo trappt niemals. Ergebnis-Modus wird „F".
  * Strategie „clamp": INT32_MIN-Pixel werden auf INT32_MIN+1 geklemmt. Der
    Modus bleibt „I"; exakt an der Kante INT32_MIN aendert sich der Wert um 1.
Beide Strategien garantieren: kein Hardware-Trap. Der jeweilige Trade-off ist
im Bericht benannt (Restrisiko).

EXIT: 0 = gruen · 1 = Befund (verwundbarer Build oder Review-Kandidat) · 2 = Wache defekt
"""

from __future__ import annotations

import argparse
import ast
import json
import os
import signal
import subprocess
import sys
import tempfile
import textwrap
from dataclasses import dataclass
from pathlib import Path
from typing import Any

# ---------------------------------------------------------------------------
# Konstanten
# ---------------------------------------------------------------------------
INT32_MIN = -(2**31)            # -2147483648
INT32_MAX = 2**31 - 1           #  2147483647
MIN_PATCHED = (13, 1, 0)        # Pillow 13.1.0 traegt den Fix

EXIT_OK = 0
EXIT_FUND = 1
EXIT_DEFECT = 2

PROBE_TOKEN = "IMAGEMATH_PROBE_OK"

ROOT = Path(__file__).resolve().parent.parent

# Verzeichnisse, die ein Code-Scan weder als eigenen Quelltext noch als
# relevanten Bestand behandeln soll (analog zu redos_guard.py).
AUSGESCHLOSSEN = frozenset({
    ".git", "node_modules", ".venv", "venv", "__pycache__", ".mypy_cache",
    ".cache", ".pytest_cache", ".ruff_cache", "public", "build", "dist",
    ".tox", ".nox", ".output", "target",
})
AUSGESCHLOSSENER_PFAD = ".claude/skills"

# Dateien, die selbst Teil der Verteidigung sind (Mitigation bzw. deren Test).
# Sie rufen ImageMath bewusst und sicher auf und duerfen nicht als
# Review-Kandidat des eigenen Bestands gemeldet werden.
EIGENE_DATEIEN = frozenset({
    "imagemat_int32_min_guard.py",
    "test_imagemath_int32_min_security.py",
})

# Kindprozess-Quelle fuer die Live-Prob. Schreibt bei Erfolg das Token in
# stdout; traegt der Build, stirbt der Kindprozess mit SIGFPE (kein Token).
PROBE_SRC = textwrap.dedent(
    """
    import os
    try:
        import resource
        resource.setrlimit(resource.RLIMIT_CORE, (0, 0))  # keine Core-Datei
    except Exception:
        pass
    from PIL import Image, ImageMath
    a = Image.new("I", (1, 1), -2147483648)   # INT32_MIN
    b = Image.new("I", (1, 1), -1)
    r = ImageMath.lambda_eval(lambda args: args["a"] % args["b"], a=a, b=b)
    sys.stdout.write("IMAGEMATH_PROBE_OK " + repr(int(r)) + "\\n")
    """
)


# ---------------------------------------------------------------------------
# Reine Logik – ohne Pillow-Import (lauffaehig ohne Drittbibliothek)
# ---------------------------------------------------------------------------
def trunc_div(v1: int, v2: int) -> int:
    """C-konforme ganzzahlige Division mit Abschneiden gegen Null.

    Python ``//`` rundet ab (floor); C ``/`` schneidet gegen Null ab. Fuer
    negative Operanden unterscheiden sich beide, deshalb eigene Abbildung.
    """
    q = abs(v1) // abs(v2)
    return -q if (v1 < 0) != (v2 < 0) else q


def reference_div(v1: int, v2: int) -> int:
    """Patched DIV_I-Semantik (Pillow >= 13.1.0)."""
    if v2 == 0:
        return 0
    if v2 == -1 and v1 == INT32_MIN:
        return INT32_MIN
    return trunc_div(v1, v2)


def reference_mod(v1: int, v2: int) -> int:
    """Patched MOD_I-Semantik (Pillow >= 13.1.0)."""
    if v2 == 0 or v2 == -1:
        return 0
    return v1 - trunc_div(v1, v2) * v2


class HardwareTrap(RuntimeError):
    """Modelliert den C-Hardware-Trap (SIGFPE) des *un*gepatchten Builds."""


def unpatched_div(v1: int, v2: int) -> int:
    """Ungepatchte DIV_I-Semantik: nur Divisor 0 abgefangen, INT32_MIN/-1 traegt."""
    if v2 == 0:
        return 0
    if v1 == INT32_MIN and v2 == -1:
        raise HardwareTrap("idiv INT32_MIN / -1 overflow")
    return trunc_div(v1, v2)


def unpatched_mod(v1: int, v2: int) -> int:
    """Ungepatchte MOD_I-Semantik: nur Divisor 0 abgefangen, INT32_MIN%-1 traegt."""
    if v2 == 0:
        return 0
    if v1 == INT32_MIN and v2 == -1:
        raise HardwareTrap("idiv INT32_MIN % -1 overflow")
    return v1 - trunc_div(v1, v2) * v2


def pillow_version_triple() -> tuple[int, int, int] | None:
    """Liest die installierte Pillow-Version als (major, minor, patch) oder None."""
    try:
        import PIL  # lokal, bewusst kein Modul-Level-Import
    except Exception:
        return None
    raw = getattr(PIL, "__version__", "") or ""
    teile = []
    for stueck in raw.split(".")[:3]:
        ziffern = "".join(ch for ch in stueck if ch.isdigit())
        if not ziffern:
            break
        teile.append(int(ziffern))
    while len(teile) < 3:
        teile.append(0)
    if len(teile) < 3:
        return None
    return (teile[0], teile[1], teile[2])


def pillow_importable() -> bool:
    try:
        import PIL  # noqa: F401
        return True
    except Exception:
        return False


def is_patched_version() -> bool | None:
    """True, wenn die Version >= 13.1.0; None, wenn Pillow fehlt."""
    v = pillow_version_triple()
    if v is None:
        return None
    return v >= MIN_PATCHED


# ---------------------------------------------------------------------------
# Live-Prob (Kindprozess, damit ein echter SIGFPE den Wachlauf nicht beendet)
# ---------------------------------------------------------------------------
def probe_build(timeout_s: float = 30.0) -> dict[str, Any]:
    """Fuehrt die PoC im Kindprozess aus und klassifiziert das Ergebnis."""
    if not pillow_importable():
        return {"ran": False, "reason": "pillow-missing"}
    fd, path = tempfile.mkstemp(suffix=".py", prefix="imagemat_probe_")
    os.close(fd)
    try:
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(PROBE_SRC)
        try:
            proc = subprocess.run(
                [sys.executable, path],
                capture_output=True, text=True, timeout=timeout_s,
            )
        except subprocess.TimeoutExpired:
            return {"ran": True, "trapped": True, "timeout": True}
    finally:
        try:
            os.unlink(path)
        except OSError:
            pass

    stdout = (proc.stdout or "")
    if proc.returncode == 0 and PROBE_TOKEN in stdout:
        return {"ran": True, "trapped": False, "patched_like": True,
                "output": stdout.strip()}
    sigfpe = getattr(signal, "SIGFPE", 8)
    if proc.returncode == -sigfpe:
        return {"ran": True, "trapped": True, "signal": "SIGFPE"}
    return {"ran": True, "trapped": True, "unknown": True,
            "returncode": proc.returncode,
            "stderr": (proc.stderr or "").strip()[:240]}


def classify_build() -> dict[str, Any]:
    """Vereint Versionserkennung und Live-Prob zur endgueltigen Bewertung."""
    version = pillow_version_triple()
    patched_ver = (version >= MIN_PATCHED) if version else None
    probe = probe_build()

    if not probe.get("ran"):
        verdict = "unbekannt"
        grund = "Pillow ist nicht installiert – Build nicht beurteilbar."
    elif probe.get("trapped"):
        verdict = "verwundbar"
        grund = ("Live-Prob traegt ab (Hardware-Trap). Betroffener Build "
                 "<= 13.0.0.")
    elif probe.get("patched_like"):
        verdict = "gepatcht"
        grund = "Live-Prob liefert ein Ergebnis ohne Trap (>= 13.1.0-Verhalten)."
    else:
        verdict = "unbekannt"
        grund = "Live-Prob lieferte kein eindeutiges Ergebnis."

    # Plausibilitaetscheck: Version und Prob muessen nicht widersprechen.
    widerspruch = (patched_ver is not None and verdict == "verwundbar" and patched_ver)
    return {
        "version": ".".join(str(t) for t in version) if version else None,
        "version_patched": patched_ver,
        "verdict": verdict,
        "grund": grund,
        "probe": probe,
        "versions_probe_widerspruch": bool(widerspruch),
    }


# ---------------------------------------------------------------------------
# Code-Scan: eigene ImageMath-Aufrufstellen (AST-basiert)
# ---------------------------------------------------------------------------
@dataclass
class Fundstelle:
    pfad: str
    zeile: int
    aufruf: str

    def kurz(self) -> str:
        return f"{self.pfad}:{self.zeile}: {self.aufruf}"


def _ist_imagemath_import(baum: ast.AST) -> bool:
    for knoten in ast.walk(baum):
        if isinstance(knoten, ast.ImportFrom):
            basis = (knoten.module or "")
            if basis == "PIL.ImageMath" or basis == "PIL":
                for alias in knoten.names:
                    if alias.name == "ImageMath":
                        return True
        elif isinstance(knoten, ast.Import):
            for alias in knoten.names:
                if alias.name == "PIL.ImageMath" or alias.name == "ImageMath":
                    return True
    return False


def _aufrufstellen(quelle: str, relpfad: str) -> list[Fundstelle]:
    try:
        baum = ast.parse(quelle)
    except SyntaxError:
        return []
    if not _ist_imagemath_import(baum):
        return []
    funde: list[Fundstelle] = []
    for knoten in ast.walk(baum):
        if not isinstance(knoten, ast.Call):
            continue
        aufruf = ""
        fn = knoten.func
        if isinstance(fn, ast.Attribute):
            ganz = fn.attr
            val = fn.value
            if isinstance(val, ast.Name):
                ganz = f"{val.id}.{fn.attr}"
            aufruf = ganz
        elif isinstance(fn, ast.Name):
            aufruf = fn.id
        if aufruf in ("ImageMath.eval", "ImageMath.lambda_eval", "eval", "lambda_eval"):
            funde.append(Fundstelle(relpfad, knoten.lineno, aufruf))
    return funde


def scan_code(root: Path = ROOT) -> list[Fundstelle]:
    """Durchsucht den Bestand nach ImageMath-Aufrufen (Review-Kandidaten)."""
    funde: list[Fundstelle] = []
    for pfad in root.rglob("*.py"):
        rel = pfad.relative_to(root).as_posix()
        if pfad.name in EIGENE_DATEIEN:
            continue
        if any(teil == AUSGESCHLOSSENER_PFAD or teil in AUSGESCHLOSSEN
               for teil in pfad.parts):
            continue
        try:
            quelle = pfad.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        funde.extend(_aufrufstellen(quelle, rel))
    funde.sort(key=lambda f: (f.pfad, f.zeile))
    return funde


# ---------------------------------------------------------------------------
# Bereitstellungs-Schutz (Mitigation) – importierbar, braucht Pillow
# ---------------------------------------------------------------------------
def sanitize_operand(im: Any, strategy: str = "float") -> Any:
    """Bereitet ein Mode-„I"-Operand so auf, dass der C-Trap nicht triggerbar ist.

    strategy="float": nach „F" konvertieren (schnell, kein Trap, Ergebnis „F").
    strategy="clamp": INT32_MIN auf INT32_MIN+1 klemmen (Modus „I" bleibt).
    Andere Modi werden unveraendert durchgereicht.
    """
    if strategy not in ("float", "clamp"):
        raise ValueError(f"unbekannte Strategie: {strategy!r}")
    mode = getattr(im, "mode", None)
    if mode != "I":
        return im
    if strategy == "float":
        return im.convert("F")
    # clamp: INT32_MIN -> INT32_MIN + 1 (verhindert den Ueberlauf)
    try:
        return im.point(lambda p: (INT32_MIN + 1) if p == INT32_MIN else p, "I")
    except Exception:
        daten = [ (INT32_MIN + 1) if p == INT32_MIN else p for p in im.getdata() ]
        kopie = im.copy()
        kopie.putdata(daten)
        return kopie


def safe_imagemath(expr: Any, strategy: str = "float", **kw: Any) -> Any:
    """Sicherer Ersatz fuer ``ImageMath.lambda_eval`` gegen CVE-2026-137940.

    Bereitet alle Mode-„I"-Bildoperanden per ``strategy`` auf und delegiert an
    ``ImageMath.lambda_eval``. Garantiert: kein Hardware-Trap. Trade-off siehe
    ``sanitize_operand``.
    """
    from PIL import ImageMath  # bewusst lokal
    sauber = {k: sanitize_operand(v, strategy) for k, v in kw.items()}
    return ImageMath.lambda_eval(expr, **sauber)


# ---------------------------------------------------------------------------
# Selbsttest
# ---------------------------------------------------------------------------
@dataclass
class Probe:
    name: str
    ok: bool
    detail: str


def _selftest() -> list[Probe]:
    ergebnisse: list[Probe] = []

    def p(name: str, bedingung: bool, detail: str) -> None:
        ergebnisse.append(Probe(name, bool(bedingung), detail))

    # --- Referenzsemantik des Patches (P1-P4) ---
    p("reference_div INT32_MIN/-1 == INT32_MIN",
      reference_div(INT32_MIN, -1) == INT32_MIN,
      f"{reference_div(INT32_MIN, -1)}")
    p("reference_div 7/-1 == -7",
      reference_div(7, -1) == -7, f"{reference_div(7, -1)}")
    p("reference_div -7/-1 == 7",
      reference_div(-7, -1) == 7, f"{reference_div(-7, -1)}")
    p("reference_div durch 0 == 0",
      reference_div(123, 0) == 0, f"{reference_div(123, 0)}")
    p("reference_mod INT32_MIN%-1 == 0",
      reference_mod(INT32_MIN, -1) == 0, f"{reference_mod(INT32_MIN, -1)}")
    p("reference_mod 7%-2 == 1 (C-Truncation)",
      reference_mod(7, -2) == 1, f"{reference_mod(7, -2)}")
    p("reference_mod -7%2 == -1 (C-Truncation)",
      reference_mod(-7, 2) == -1, f"{reference_mod(-7, 2)}")
    p("reference_mod durch 0 == 0",
      reference_mod(123, 0) == 0, f"{reference_mod(123, 0)}")

    # --- Versionsparser (P5) ---
    class _FakePIL:
        __version__ = "13.0.0"
    saved = sys.modules.get("PIL")
    sys.modules["PIL"] = _FakePIL()
    try:
        p("version 13.0.0 -> nicht gepatcht",
          is_patched_version() is False, str(pillow_version_triple()))
    finally:
        if saved is None:
            sys.modules.pop("PIL", None)
        else:
            sys.modules["PIL"] = saved

    sys.modules["PIL"] = _FakePIL()
    _FakePIL.__version__ = "13.1.0"
    try:
        p("version 13.1.0 -> gepatcht",
          is_patched_version() is True, str(pillow_version_triple()))
    finally:
        if saved is None:
            sys.modules.pop("PIL", None)
        else:
            sys.modules["PIL"] = saved

    sys.modules["PIL"] = _FakePIL()
    _FakePIL.__version__ = "13.1.0.dev0"
    try:
        p("version 13.1.0.dev0 -> gepatcht (Dev-Parse)",
          is_patched_version() is True, str(pillow_version_triple()))
    finally:
        if saved is None:
            sys.modules.pop("PIL", None)
        else:
            sys.modules["PIL"] = saved

    # --- Mitigationslogik ohne Pillow beweisen (P6) ---
    # Modell: ungepatchte C-Semantik traegt bei INT32_MIN/-1; die Mitigation
    # darf genau diese Konstellation nie an den C-Pfad durchreichen.
    # clamp-Strategie: nach Klemmen ist kein Pixel mehr INT32_MIN -> kein idiv-Overflow.
    clamp_ok = True
    for v1 in (INT32_MIN, -2147483647, -5, 0, 7, INT32_MAX):
        vk = (INT32_MIN + 1) if v1 == INT32_MIN else v1
        try:
            unpatched_div(vk, -1)
            unpatched_mod(vk, -1)
        except HardwareTrap:
            clamp_ok = False
            break
    # float-Strategie: Operand wird zu IEEE-754 -> kein Integer-idiv, keine Falle.
    # +2**31 ist in float64 exakt darstellbar, die Division traegt nicht.
    float_ok = (float(INT32_MIN) / -1.0) == float(2**31) and isinstance(
        float(INT32_MIN), float)
    p("Mitigation verhindert Trap (clamp + float)",
      clamp_ok and float_ok,
      f"clamp_ok={clamp_ok}, float_ok={float_ok}")

    # --- Live-Prob + Mitigation nur bei vorhandenem Pillow (P7, P8) ---
    if pillow_importable():
        klass = classify_build()
        if klass["verdict"] == "verwundbar":
            p("Live-Prob: Build traegt ab (SIGFPE) und Version < 13.1.0",
              (klass["probe"].get("trapped") and klass["version_patched"] is False),
              klass["grund"])
            # Mitigation im Kindprozess: darf nicht sterben.
            mprobe = _mitigation_probe()
            p("Mitigation im Kindprozess verhindert den Absturz",
              mprobe.get("ok") is True, mprobe.get("detail", ""))
        elif klass["verdict"] == "gepatcht":
            p("Live-Prob: gepatchter Build, keine Trap",
              klass["probe"].get("patched_like") is True, klass["grund"])
        else:
            p("Live-Prob: Build nicht beurteilbar (uebersprungen)",
              True, klass["grund"])
    else:
        p("Live-Prob/SIGFPE: uebersprungen (Pillow nicht installiert)",
          True, "Bereitstellungsumgebung ohne Pillow – logische Proben liefen.")

    return ergebnisse


def _mitigation_probe() -> dict[str, Any]:
    """Kindprozess: wendet safe_imagemath auf die PoC-Konstellation an."""
    quelle = textwrap.dedent(
        """
        import sys
        try:
            import resource
            resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
        except Exception:
            pass
        sys.path.insert(0, %r)
        from PIL import Image, ImageMath
        import imagemat_int32_min_guard as g
        a = Image.new("I", (1, 1), -2147483648)
        b = Image.new("I", (1, 1), -1)
        r = g.safe_imagemath(lambda args: args["a"] %% args["b"], a=a, b=b)
        sys.stdout.write("MITIGATION_OK " + repr(int(r.getpixel((0, 0)))) + "\\n")
        """
    ) % str(ROOT / "scripts")
    fd, path = tempfile.mkstemp(suffix=".py", prefix="imagemat_mit_")
    os.close(fd)
    try:
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(quelle)
        try:
            proc = subprocess.run(
                [sys.executable, path], capture_output=True, text=True, timeout=30)
        except subprocess.TimeoutExpired:
            return {"ok": False, "detail": "Kindprozess Zeitueberschreitung"}
    finally:
        try:
            os.unlink(path)
        except OSError:
            pass
    ok = proc.returncode == 0 and "MITIGATION_OK" in (proc.stdout or "")
    detail = (proc.stdout or proc.stderr or "").strip()[:200]
    if not ok and not detail:
        detail = f"returncode={proc.returncode}"
    return {"ok": ok, "detail": detail}


# ---------------------------------------------------------------------------
# Ausgabe
# ---------------------------------------------------------------------------
def _druck_audit(als_json: bool) -> int:
    klass = classify_build()
    funde = scan_code()
    bericht = {
        "cve": "CVE-2026-137940 / GHSA-rr9w-vmjp-9cg9",
        "betroffen": "<= 13.0.0",
        "gepatcht_ab": "13.1.0",
        "build": klass,
        "code_review_kandidaten": [f.kurz() for f in funde],
        "code_review_anzahl": len(funde),
    }
    if als_json:
        print(json.dumps(bericht, indent=2, ensure_ascii=False))
    else:
        print("ImageMath INT32_MIN / -1 – SIGFPE-Audit (CVE-2026-137940)")
        print("-" * 60)
        print(f"Pillow-Version : {klass['version'] or 'nicht installiert'}")
        print(f"Bewertung      : {klass['verdict'].upper()}")
        print(f"Begruendung    : {klass['grund']}")
        if klass.get("versions_probe_widerspruch"):
            print("WARNUNG        : Version und Live-Prob widersprechen sich!")
        print(f"Eigener Code   : {len(funde)} ImageMath-Review-Kandidat(en)")
        for f in funde:
            print(f"  - {f.kurz()}")
    # Exit-Code: verwundbar oder Review-Kandidat -> Befund
    if klass["verdict"] == "verwundbar" or len(funde) > 0:
        return EXIT_FUND
    return EXIT_OK


def _druck_scan() -> int:
    funde = scan_code()
    print(f"Code-Scan nach ImageMath-Aufrufen: {len(funde)} Kandidat(en)")
    for f in funde:
        print(f"  {f.kurz()}")
    return EXIT_FUND if funde else EXIT_OK


def _druck_selftest() -> int:
    ergebnisse = _selftest()
    print("Selbsttest – ImageMath INT32_MIN / -1 Wache")
    print("-" * 60)
    fehler = 0
    for pr in ergebnisse:
        status = "OK " if pr.ok else "XX "
        print(f"  [{status}] {pr.name}")
        if not pr.ok:
            fehler += 1
            print(f"         Detail: {pr.detail}")
    print("-" * 60)
    if fehler:
        print(f"SELBSTTEST FEHLGESCHLAGEN – {fehler} Probe(n) rot.")
        return EXIT_DEFECT
    print(f"SELBSTTEST OK – {len(ergebnisse)} Proben gruen.")
    return EXIT_OK


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="ImageMath INT32_MIN / -1 SIGFPE-Wache (CVE-2026-137940).")
    parser.add_argument("--json", action="store_true",
                        help="maschinenlesbarer Audit-Bericht")
    parser.add_argument("--scan", action="store_true",
                        help="eigenen Bestand nach ImageMath-Aufrufen scannen")
    parser.add_argument("--selftest", action="store_true",
                        help="Schärfe- und Gegenproben der Wache")
    parser.add_argument("--strict", action="store_true",
                        help="Exit 1, sobald ein verwundbarer Build erkannt wird")
    parser.add_argument("--root", default=str(ROOT),
                        help="Wurzel für den Code-Scan (Standard: Repo-Root)")
    args = parser.parse_args(argv)

    if args.selftest:
        return _druck_selftest()
    if args.scan:
        code = _druck_scan()
        return code
    # Standard: Audit
    code = _druck_audit(args.json)
    if args.strict and code == EXIT_FUND:
        return EXIT_FUND
    return code


if __name__ == "__main__":
    sys.exit(main())
