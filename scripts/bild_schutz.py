#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# ============================================================
#  BILD-SCHUTZ · Schließweg für GHSA-rr9w-vmjp-9cg9 (Alert #89)
#  ------------------------------------------------------------
#  WARUM DIESES MODUL EXISTIERT (25.12.2026)
#
#  GitHub Advisory GHSA-rr9w-vmjp-9cg9 (CVE-2026-137940, Duplikat
#  GHSA-fmhg-jj2c-g77v) führt Pillow <= 13.0.0 als verwundbar: Die
#  Ganzzahl-Operatoren DIV_I und MOD_I in `src/_imagingmath.c` prüfen
#  nur `v2 != 0`, nicht den Signed-Overflow-Fall `INT32_MIN / -1` und
#  `INT32_MIN % -1`. Beide überlaufen und lösen eine Hardware-Divisions-
#  ausnahme aus – der Prozess stirbt mit SIGFPE (Unix) bzw.
#  STATUS_INTEGER_OVERFLOW (Windows). Ein Modus-I-Bild (signed 32 bit)
#  ist über eine präparierte TIFF erreichbar.
#
#  Der ausgelieferte Bestand pinnt genau diese Fassung:
#  `requirements-ci.in` und `requirements-ci.txt` halten `pillow==13.0.0`.
#  Damit standen Advisory-Audit (`npm run deps:audit`) und die
#  Abhängigkeits-Selbstheilung (`npm run deps:heal:pruefen`) ab dem
#  22.12.2026 dauerhaft auf Rot (Exit 1, Klasse `OFFEN`) – ohne
#  Schließpfad, denn es gab nichts, worauf man hätte pinnen können: Die
#  als geheilt geführte Version 13.1.0 war am 25.12.2026 nicht auf PyPI
#  (gemessen: `pypi.org/pypi/pillow/json` → neueste Veröffentlichung
#  13.0.0 vom 2026-10-16). Der Upstream-Fix ist lediglich in `main`
#  gemergt (python-pillow/Pillow#10641).
#
#  EIN ROT, DAS NIEMAND HEILEN KANN, IST KEIN SCHUTZ
#  --------------------------------------------------
#  Dauerrot macht alle übrigen Befunde taub (Alarm-Müdigkeit) und
#  blockiert Merges (D11). Ein stiller Dismiss wäre schlimmer: die
#  Alarmtabelle grün, der Bestand unverändert. Die Antwort ist deshalb
#  beides zugleich –
#
#    1. DIE OPERATION VOM HOF NEHMEN (hier + `bildmathematik_sperre.py`)
#       Die verwundbare C-Instruktion ist in Pillow nur über
#       `PIL.ImageMath` erreichbar. `aktivieren()` fängt `eval` und
#       `lambda_eval` auf PYTHON-Ebene ab, bevor die C-Bibliothek gerufen
#       wird: aus einer Hardwareausnahme wird eine lesbare
#       `BildSperreError`. Ein Prozess mit Schild kann an diesem CVE nicht
#       mehr sterben – unabhängig davon, ob Upstream schon liefert.
#
#    2. DEN BESTAND LAUT UND BEFRISTET RECHNEN (`advisory_heilpfad.py`)
#       Die Ausnahme ist ein Register mit Wiedervorlage, kein Dauerzustand.
#       Spätestens am 2027-01-08 – Pillow veröffentlicht quartalsweise am
#       2. Januar – meldet die Wache wieder Rot, dann heilbar.
#
#  SELBSTRÜCKBAU
#  -------------
#  `aktivieren()` prüft die installierte Fassung: ist sie >= HEIL_VERSION,
#  wird nichts mehr gesperrt. Der Schild ist eine Brücke über eine Lücke,
#  kein Dauer-Ausschluss einer Funktion.
#
#  WAS HIER NICHT GESCHIEHT
#  ------------------------
#  Kein Git-Pin auf den unreleasten Upstream-Commit: ein ungebautes,
#  unversioniertes C-Extension-Artefakt in die Produktionskette zu holen
#  wäre für einen reinen Availability-Fehler (CVSS 5.7, keine
#  Codeausführung) ein größeres Risiko als die Lücke selbst. Ebenso kein
#  Vendor-Patch, kein `--no-deps`-Trick, kein Dismiss des Alerts.
#
#  AUFRUF
#  ------
#    python3 scripts/bild_schutz.py --selftest    # Sabotage- und Gegenproben
#    python3 scripts/bild_schutz.py --zustand     # Schutz nötig? Schild aktiv?
#    python3 scripts/bild_schutz.py --aktivieren  # Schild anlegen
#    python3 scripts/bild_schutz.py --nachweis    # echter PoC: SIGFPE ja/nein
#    python3 scripts/bild_schutz.py --json
#
#  Exit: 0 = Schild trägt / nicht nötig · 1 = Schild wirkt nicht ·
#        2 = Selbsttest defekt oder Messung nicht möglich.
# ============================================================
# FF-BILDSCHUTZ-AUSNAHME – diese Datei nennt `ImageMath` absichtlich:
# sie ist Schild bzw. Sperre gegen GHSA-rr9w-vmjp-9cg9 (Alert #89) und muss
# den Namen der Funktion kennen, um sie zu erkennen oder zu blockieren.
"""Bild-Schutz: macht die ImageMath-Divisionsausnahme unerreichbar."""

from __future__ import annotations

import argparse
import ast
import dis
import json
import subprocess
import sys
import types
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

ROOT = Path(__file__).resolve().parents[1]

# --- Der Fall, um den es geht -------------------------------------------------
GHSA = "GHSA-rr9w-vmjp-9cg9"
GHSA_DUPLIKATE: Tuple[str, ...] = ("GHSA-fmhg-jj2c-g77v",)
CVE = "CVE-2026-137940"
UPSTREAM_FIX = "python-pillow/Pillow#10641"
PAKET = "pillow"
OEKOSYSTEM = "pip"
VERWUNDBAR_BIS = "13.0.0"
HEIL_VERSION = "13.1.0"

# Der eine Pixelwert, der zusammen mit -1 die Hardwareausnahme auslöst.
INT32_MIN = -(2 ** 31)
# Upstream-arbeitsumgehung: INT32_MIN auf den nächsten darstellbaren Wert heben.
INT32_MIN_SICHER = INT32_MIN + 1

# --- Was gesperrt wird -------------------------------------------------------
# `dis` liefert für BINARY_OP die Klartext-Darstellung (`argrepr`); die
# Opcode-Namen prä-3.11-Laufzeiten bleiben mitgeprüft, damit der Schild auch
# dort dichtet.
GEFAHRLICHE_ARGREPRS = frozenset({"/", "//", "%", "/=", "//=", "%="})
GEFAHRLICHE_OPCODES = frozenset({
    "BINARY_TRUE_DIVIDE", "BINARY_FLOOR_DIVIDE", "BINARY_MODULO",
    "INPLACE_TRUE_DIVIDE", "INPLACE_FLOOR_DIVIDE", "INPLACE_MODULO",
})
GEFAHRLICHE_NAMEN = frozenset({
    "truediv", "floordiv", "mod", "imod", "divmod",
    "__truediv__", "__floordiv__", "__mod__", "__imod__",
    "__rtruediv__", "__rfloordiv__", "__rmod__",
})
SCHILD_MARKE = "__ff_bildschild__"

_BLOCKIERUNGEN = 0


class BildSperreError(RuntimeError):
    """Eine ImageMath-Operation würde die Hardwareausnahme riskieren."""


def kurzfassung() -> str:
    return (f"{GHSA} / {CVE}: ImageMath DIV_I/MOD_I überläuft bei INT32_MIN "
            f"mit -1 (SIGFPE). Gehoben in Pillow >= {HEIL_VERSION}, "
            f"Upstream-Fix {UPSTREAM_FIX}.")


# --------------------------------------------------------------------------- #
#  Analyse: erreicht dieser Ausdruck eine Division oder Restklasse?
# --------------------------------------------------------------------------- #
def sperrt_quelltext(text: str) -> bool:
    """Prüft einen Quelltext (z. B. `ImageMath.eval("a % b")`) auf Div/Mod.

    Bewusst über `ast`, nicht über Regex: Ein `%` in einem String-Literal ist
    keine Restklasse, `operator.mod(a, b)` ist eine. Rückläufige Muster auf
    mehrzeilige Eingaben verbietet `CLAUDE.md` §6. Was nicht lesbar ist, zählt
    als trefferend (fail-closed): Ungedeutetes darf die C-Bibliothek nicht zu
    Gesicht bekommen.
    """
    try:
        baum = ast.parse(text, mode="eval")
    except (SyntaxError, ValueError, TypeError, MemoryError, RecursionError):
        return True
    for knoten in ast.walk(baum):
        if isinstance(knoten, ast.BinOp) and isinstance(
                knoten.op, (ast.Div, ast.FloorDiv, ast.Mod)):
            return True
        if isinstance(knoten, ast.AugAssign) and isinstance(
                knoten.op, (ast.Div, ast.FloorDiv, ast.Mod)):
            return True
        if isinstance(knoten, ast.Call):
            fun = knoten.func
            if isinstance(fun, ast.Attribute) and fun.attr in GEFAHRLICHE_NAMEN:
                return True
            if isinstance(fun, ast.Name) and fun.id in GEFAHRLICHE_NAMEN:
                return True
    return False


def _code_objekte(code: types.CodeType) -> List[types.CodeType]:
    """Der Code selbst und alle verschachtelten Code-Objekte (Lambda in Lambda)."""
    out: List[types.CodeType] = [code]
    for konstante in code.co_consts:
        if isinstance(konstante, types.CodeType):
            out.extend(_code_objekte(konstante))
    return out


def sperrt_bytecode(code: object) -> bool:
    """Prüft ein Code-Objekt (den Körper einer `lambda_eval`-Funktion).

    `lambda_eval` nimmt keine Zeichenkette, sondern eine Funktion – deren
    Arithmetik ist nur im Bytecode zu lesen. Kein Code-Objekt zu sein zählt als
    trefferend: Der Schild dichtet, was er nicht lesen kann.
    """
    if not isinstance(code, types.CodeType):
        return True
    for teil in _code_objekte(code):
        if GEFAHRLICHE_NAMEN.intersection(teil.co_names):
            return True
        for anweisung in dis.get_instructions(teil):
            if anweisung.opname in GEFAHRLICHE_OPCODES:
                return True
            if anweisung.opname in ("BINARY_OP", "INPLACE_OP") and (
                    str(anweisung.argrepr) in GEFAHRLICHE_ARGREPRS):
                return True
    return False


def ausdruck_gesperrt(ausdruck: object) -> bool:
    """Einstieg für beide Formen: Zeichenkette -> ast, Funktion/Code -> dis."""
    if isinstance(ausdruck, str):
        return sperrt_quelltext(ausdruck)
    if isinstance(ausdruck, types.FunctionType):
        return sperrt_bytecode(ausdruck.__code__)
    return sperrt_bytecode(ausdruck)


# --------------------------------------------------------------------------- #
#  Installierte Fassung erkennen
# --------------------------------------------------------------------------- #
def versions_schluessel(version: str) -> Optional[Tuple[int, ...]]:
    """`13.1.0` -> `(13, 1, 0)`. Nicht numerisch -> None (unbekannt)."""
    zahlen: List[int] = []
    for teil in str(version).strip().split("."):
        puffer = ""
        for zeichen in teil:
            if zeichen.isdigit():
                puffer += zeichen
            else:
                break
        if not puffer:
            return None
        zahlen.append(int(puffer))
    return tuple(zahlen) if zahlen else None


def ist_unter(version: str, mindest: str) -> bool:
    schl, ziel = versions_schluessel(version), versions_schluessel(mindest)
    if schl is None or ziel is None:
        return True  # unbekannt zählt als verwundbar (fail-closed)
    breite = max(len(schl), len(ziel))
    return schl + (0,) * (breite - len(schl)) < ziel + (0,) * (breite - len(ziel))


def pillow_fassung() -> Optional[str]:
    """Die installierte Pillow-Version, oder None wenn nicht importierbar."""
    try:
        import PIL  # noqa: PLC0415  (spät: --selftest läuft ohne Pillow)
    except Exception:  # ImportError wie auch defekte Installation
        return None
    return str(getattr(PIL, "__version__", "") or "") or None


def ist_verwundbar(fassung: Optional[str]) -> bool:
    """Ist DIESE Fassung von dem Advisory-Pfad betroffen?

    `None` heißt: Pillow ist nicht vorhanden – dann gibt es in diesem Prozess
    nichts, was die Ausnahme auslösen kann. Eine unlesbare Versionsangabe zählt
    als verwundbar (fail-closed).
    """
    if fassung is None:
        return False
    return ist_unter(fassung, HEIL_VERSION)


# --------------------------------------------------------------------------- #
#  Der Schild
# --------------------------------------------------------------------------- #
def _blockiere(name: str) -> None:
    global _BLOCKIERUNGEN
    _BLOCKIERUNGEN += 1
    raise BildSperreError(
        f"ImageMath.{name} mit Divisions- oder Restklassen-Operator ist "
        f"gesperrt: {GHSA} ({CVE}) löst dabei eine Hardwareausnahme (SIGFPE) "
        f"aus, sobald ein Modus-I-Pixel INT32_MIN durch -1 teilt. Zwei Wege "
        f"nach vorn: Bild mit `bild_schutz.entschaerfen()` entkräften "
        f"(INT32_MIN -> {INT32_MIN_SICHER}) oder Pillow >= {HEIL_VERSION} "
        f"installieren. {kurzfassung()}"
    )


def _eval_um(lenker):  # noqa: ANN001
    def geschuetzt(expr, *args, **kwargs):  # noqa: ANN001, ANN002, ANN003
        if isinstance(expr, str) and sperrt_quelltext(expr):
            _blockiere("eval")
        return lenker(expr, *args, **kwargs)

    setattr(geschuetzt, SCHILD_MARKE, True)
    geschuetzt.__ff_original__ = lenker  # type: ignore[attr-defined]
    return geschuetzt


def _lambda_um(lenker):  # noqa: ANN001
    def geschuetzt(funktion, *args, **kwargs):  # noqa: ANN001, ANN002, ANN003
        if ausdruck_gesperrt(funktion):
            _blockiere("lambda_eval")
        return lenker(funktion, *args, **kwargs)

    setattr(geschuetzt, SCHILD_MARKE, True)
    geschuetzt.__ff_original__ = lenker  # type: ignore[attr-defined]
    return geschuetzt


def _imagemath_modul() -> Optional[object]:
    try:
        from PIL import ImageMath  # noqa: PLC0415
    except Exception:
        return None
    return ImageMath


def aktivieren(imagemath: Optional[object] = None) -> Dict[str, object]:
    """Legt den Schild an. Idempotent; ohne verwundbare Fassung ein No-op.

    `imagemath` erlaubt Prüfung an einem Ersatzmodul: Der Nachweis zählt nicht
    auf der echten Installation, sondern darauf, dass die Hülle den Aufruf
    nicht mehr durchlässt.
    """
    modul = imagemath if imagemath is not None else _imagemath_modul()
    if modul is None:
        return zustand()
    if imagemath is None and not ist_verwundbar(pillow_fassung()):
        return zustand()  # Selbstrückbau: die installierte Fassung ist geheilt
    for name, umbau in (("eval", _eval_um), ("lambda_eval", _lambda_um)):
        uralt = getattr(modul, name, None)
        if uralt is None or getattr(uralt, SCHILD_MARKE, False):
            continue
        setattr(modul, name, umbau(uralt))
    return zustand()


def aufheben(imagemath: Optional[object] = None) -> None:
    """Für Tests: die ursprünglichen Funktionen zurücksetzen."""
    modul = imagemath if imagemath is not None else _imagemath_modul()
    if modul is None:
        return
    for name in ("eval", "lambda_eval"):
        aktuell = getattr(modul, name, None)
        original = getattr(aktuell, "__ff_original__", None)
        if original is not None:
            setattr(modul, name, original)


def blockierungen() -> int:
    return _BLOCKIERUNGEN


def schild_probe() -> bool:
    """Wirkt der Schild? Messung ohne Pillow an einem Ersatzmodul.

    Proof ist nicht „eine Ausnahme fliegt“, sondern: die ursprüngliche
    Funktion wird **nicht mehr aufgerufen** – die C-Instruktion bleibt
    unerreicht.
    """
    ersatz = _ErsatzImageMath()

    def mod_lambda(a, b):  # noqa: ANN001, ANN002
        return a % b

    aktivieren(ersatz)
    try:
        for ruf in (lambda: ersatz.eval("a % b"), lambda: ersatz.lambda_eval(mod_lambda)):
            try:
                ruf()
                return False
            except BildSperreError:
                continue
        return ersatz.durchgereicht == [] and blockierungen() >= 2
    finally:
        aufheben(ersatz)


def zustand() -> Dict[str, object]:
    fassung = pillow_fassung()
    verwundbar = ist_verwundbar(fassung)
    modul = _imagemath_modul()
    aktiv = bool(
        modul is not None
        and getattr(getattr(modul, "lambda_eval", None), SCHILD_MARKE, False)
    )
    if fassung is None:
        begruendung = "Pillow nicht importierbar – in diesem Prozess nichts zu schützen."
    elif not verwundbar:
        begruendung = f"Pillow {fassung} ist >= {HEIL_VERSION}: Schild nicht nötig."
    elif aktiv:
        begruendung = f"Pillow {fassung} ist verwundbar ({GHSA}) – Schild aktiv."
    else:
        begruendung = (f"Pillow {fassung} ist verwundbar ({GHSA}) – Schild NICHT "
                       "aktiv; `bild_schutz.aktivieren()` rufen oder upgraden.")
    return {
        "pillow": fassung,
        "verwundbar": bool(verwundbar and fassung is not None),
        "schild_aktiv": aktiv,
        "schild_noetig": bool(verwundbar and fassung is not None),
        "blockierungen": _BLOCKIERUNGEN,
        "heil_version": HEIL_VERSION,
        "ghsa": GHSA,
        "cve": CVE,
        "begruendung": begruendung,
    }


# --------------------------------------------------------------------------- #
#  Entkräftung (dokumentierte Arbeitsumgehung) für Bild-Arithmetik
# --------------------------------------------------------------------------- #
def _pixel_liste(bild: object) -> List[int]:
    """Pixelwerte als Liste – ohne die in Pillow 14 entfernte `getdata`-Warnung."""
    flach = getattr(bild, "get_flattened_data", None)
    if callable(flach):
        return [int(wert) for wert in flach()]
    return [int(wert) for wert in bild.getdata()]  # type: ignore[attr-defined]


def enthaelt_int32_min(bild: object) -> bool:
    """Trägt dieses Modus-I-Bild den Wert, der die Ausnahme auslöst?"""
    if getattr(bild, "mode", None) != "I":
        return False
    return INT32_MIN in _pixel_liste(bild)


def entschaerfen(bild: object) -> object:
    """Hebt INT32_MIN-Pixel eines Modus-I-Bildes auf INT32_MIN+1.

    Damit bleibt die Arithmetik auch ohne Schild schadlos: Verloren geht
    genau der eine Wert, der die Hardwareausnahme auslöst. Andere Modi
    bleiben unangetastet. Gibt ein NEUES Bild zurück – der Anrufer behält
    sein Original.
    """
    if getattr(bild, "mode", None) != "I":
        return bild
    ausgangs = bild.copy()  # type: ignore[attr-defined]
    pixel = _pixel_liste(ausgangs)
    if INT32_MIN not in pixel:
        return ausgangs
    ausgangs.putdata([  # type: ignore[attr-defined]
        INT32_MIN_SICHER if wert == INT32_MIN else wert for wert in pixel
    ])
    return ausgangs


# --------------------------------------------------------------------------- #
#  Live-Nachweis: der PoC aus dem Advisory, mit und ohne Schild
# --------------------------------------------------------------------------- #
POC_VORLAGE = """
import sys
from PIL import Image, ImageMath
if len(sys.argv) > 2 and sys.argv[1] == "schild":
    sys.path.insert(0, sys.argv[2])
    from bild_schutz import aktivieren
    aktivieren()
a = Image.new("I", (1, 1)); a.putpixel((0, 0), __INT32_MIN__)
b = Image.new("I", (1, 1)); b.putpixel((0, 0), -1)
try:
    r = ImageMath.lambda_eval(lambda args: args["a"] % args["b"], a=a, b=b)
except Exception as fehler:
    print("GEBLOCKT:", type(fehler).__name__)
    raise SystemExit(0)
print("DURCHGELASSEN:", [int(v) for v in (
    r.get_flattened_data() if hasattr(r, "get_flattened_data") else r.getdata())])
raise SystemExit(1)
"""

_SIGFPE_EXITS = frozenset({-8, -4, 136, 132})


def nicht_ok(ergebnis: Dict[str, object]) -> bool:
    """Der Kindprozess konnte nicht bewertet werden (Netz fehlt hier nicht)."""
    return not ergebnis.get("ok")


def poc_ausfuehren(geschuetzt: bool) -> Dict[str, object]:
    """Führt den Advisory-PoC in einem Kindprozess aus (echte C-Instruktion)."""
    quelle = POC_VORLAGE.replace("__INT32_MIN__", str(INT32_MIN))
    befehl = [sys.executable, "-c", quelle]
    if geschuetzt:
        befehl += ["schild", str(ROOT / "scripts")]
    try:
        lauf = subprocess.run(befehl, capture_output=True, text=True, timeout=180)
    except (OSError, subprocess.SubprocessError) as fehler:
        return {"ok": False, "stoerung": f"{fehler.__class__.__name__}: {fehler}"}
    return {
        "ok": True,
        "exit": lauf.returncode,
        "abgestuerzt": lauf.returncode in _SIGFPE_EXITS,
        "ausgabe": (lauf.stdout or "").strip(),
        "letzte_fehlerzeile": ((lauf.stderr or "").strip().splitlines() or [""])[-1],
    }


# --------------------------------------------------------------------------- #
#  Selbsttest
# --------------------------------------------------------------------------- #
class _ErsatzImageMath:
    """Stellvertreter, damit der Schild ohne Pillow prüfbar ist."""

    def __init__(self) -> None:
        self.durchgereicht: List[str] = []

    def eval(self, expr, *args, **kwargs):  # noqa: ANN001, ANN002, ANN003
        self.durchgereicht.append(str(expr))
        return "eval"

    def lambda_eval(self, funktion, *args, **kwargs):  # noqa: ANN001, ANN002, ANN003
        self.durchgereicht.append(getattr(funktion, "__name__", "?"))
        return "lambda"


def _div_lambda(a, b):  # noqa: ANN001, ANN002
    return a / b


def _mod_lambda(a, b):  # noqa: ANN001, ANN002
    return a % b


def _floordiv_lambda(a, b):  # noqa: ANN001, ANN002
    return a // b


def _add_lambda(a, b):  # noqa: ANN001, ANN002
    return a + b


def _betrag_lambda(a, b):  # noqa: ANN001, ANN002
    return abs(a - b)


def _verschachtelt_lambda(a, b):  # noqa: ANN001, ANN002
    return (lambda x: x % b)(a)


def _inplace_lambda(a, b):  # noqa: ANN001, ANN002
    c = a
    c %= b
    return c


def _operator_lambda(a, b):  # noqa: ANN001, ANN002
    import operator  # noqa: PLC0415
    return operator.mod(a, b)


def selftest() -> int:
    """Sabotage- und Gegenproben des Schildes; live, wenn Pillow vorhanden ist."""
    fehl: List[str] = []

    def pruefe(name: str, bedingung: bool, detail: str = "") -> None:
        if not bedingung:
            fehl.append(f"{name}: {detail or 'Erwartung nicht erfüllt'}")

    # 1) ast-Tier – was erkannt werden MUSS
    pruefe("ast/mod", sperrt_quelltext("a % b"))
    pruefe("ast/div", sperrt_quelltext("a / b"))
    pruefe("ast/floordiv", sperrt_quelltext("a // b"))
    pruefe("ast/augassign", sperrt_quelltext("a %= b"))
    pruefe("ast/operator-mod", sperrt_quelltext("operator.mod(a, b)"))
    pruefe("ast/verschachtelt", sperrt_quelltext("(a + (b - (c % d)))"))

    # 2) ast-Tier – Gegenproben: das darf NICHT blockieren
    pruefe("ast/gegen-string", not sperrt_quelltext("'prozent % zeichen'"))
    pruefe("ast/gegen-add", not sperrt_quelltext("a + b * 2"))
    pruefe("ast/gegen-vergleich", not sperrt_quelltext("(a > b) & (a != b)"))
    pruefe("ast/syntax-schliesst", sperrt_quelltext("a %"))

    # 3) Bytecode-Tier – der eigentliche `lambda_eval`-Weg
    pruefe("bc/div", sperrt_bytecode(_div_lambda.__code__))
    pruefe("bc/mod", sperrt_bytecode(_mod_lambda.__code__))
    pruefe("bc/floordiv", sperrt_bytecode(_floordiv_lambda.__code__))
    pruefe("bc/verschachtelt", sperrt_bytecode(_verschachtelt_lambda.__code__))
    pruefe("bc/inplace", sperrt_bytecode(_inplace_lambda.__code__))
    pruefe("bc/operator", sperrt_bytecode(_operator_lambda.__code__))
    pruefe("bc/gegen-add", not sperrt_bytecode(_add_lambda.__code__), "a + b blockiert")
    pruefe("bc/gegen-abs", not sperrt_bytecode(_betrag_lambda.__code__),
           "abs(a - b) blockiert")
    pruefe("bc/unbekannt", sperrt_bytecode("kein Code-Objekt"))

    # 4) Der Schild lässt die C-Funktion nicht mehr durch – ohne Pillow messbar
    ersatz = _ErsatzImageMath()
    aktivieren(ersatz)
    for name, ruf in (
        ("eval", lambda: ersatz.eval("a % b")),
        ("lambda", lambda: ersatz.lambda_eval(_mod_lambda, a=1, b=2)),
        ("lambda-div", lambda: ersatz.lambda_eval(_div_lambda, a=1, b=2)),
    ):
        try:
            ruf()
            fehl.append(f"schild/{name}: Aufruf wurde durchgelassen")
        except BildSperreError:
            pass
    if ersatz.eval("a + b") != "eval":
        fehl.append("schild/gegen: harmloser Ausdruck geblockt")
    if ersatz.lambda_eval(_add_lambda, a=1, b=2) != "lambda":
        fehl.append("schild/gegen: harmlose Lambda geblockt")
    pruefe("schild/durchgereicht", ersatz.durchgereicht == ["a + b", "_add_lambda"],
           str(ersatz.durchgereicht))
    pruefe("schild/zaehler", blockierungen() >= 3, f"nur {blockierungen()} Blockierungen")
    # Idempotenz: zweites Anlegen darf die Hülle nicht doppeln
    doppelt = getattr(ersatz.lambda_eval, "__ff_original__", None)
    aktivieren(ersatz)
    pruefe("schild/idempotent", doppelt is getattr(ersatz.lambda_eval, "__ff_original__", None))
    aufheben(ersatz)

    # 5) Versionsentscheid (Selbstrückbau)
    pruefe("version/13.0.0", ist_verwundbar("13.0.0"))
    pruefe("version/13.1.0", not ist_verwundbar("13.1.0"))
    pruefe("version/14.0.0", not ist_verwundbar("14.0.0"))
    pruefe("version/unbekannt", ist_verwundbar(""))
    pruefe("version/keine", not ist_verwundbar(None))
    pruefe("version/schluessel", versions_schluessel("13.1.0") == (13, 1, 0))

    # 6) Entkräftung und Live-PoC – nur mit Pillow messbar
    gemessen = "statisch"
    if pillow_fassung() is not None:
        gemessen = "statisch + live"
        from PIL import Image  # noqa: PLC0415
        traechtig = Image.new("I", (2, 1))
        traechtig.putdata([INT32_MIN, 7])
        pruefe("entschaerfen/erkannt", enthaelt_int32_min(traechtig))
        geheilt = entschaerfen(traechtig)
        pruefe("entschaerfen/geheilt", _pixel_liste(geheilt)[0] == INT32_MIN_SICHER,
               str(_pixel_liste(geheilt)))
        pruefe("entschaerfen/roh-bleibt", _pixel_liste(traechtig)[0] == INT32_MIN)
        harmlos = Image.new("L", (2, 1))
        pruefe("entschaerfen/modus-L", entschaerfen(harmlos) is harmlos)

        nackig = poc_ausfuehren(geschuetzt=False)
        if not nackig.get("ok"):
            fehl.append(f"poc/nackt nicht messbar: {nackig.get('stoerung')}")
        else:
            pruefe("poc/nackt-crash", nackig.get("abgestuerzt") is True,
                   f"PoC überlebte ohne Schild (Exit {nackig.get('exit')}) – "
                   "ist diese Fassung etwa schon geheilt?")
        getragen = poc_ausfuehren(geschuetzt=True)
        if nicht_ok(getragen):
            fehl.append(f"poc/schild nicht messbar: {getragen.get('stoerung')}")
        else:
            pruefe("poc/schild-ueberlebt", getragen.get("abgestuerzt") is False,
                   f"Kindprozess trotz Schild abgestürzt (Exit {getragen.get('exit')})")
            pruefe("poc/schild-blockiert", "GEBLOCKT" in str(getragen.get("ausgabe")),
                   str(getragen.get("ausgabe")))
        if nackig.get("ok") and getragen.get("ok") and nackig.get("abgestuerzt"):
            print("✅ LIVE-NACHWEIS: Pillow "
                  f"{pillow_fassung()} stirbt beim Advisory-PoC (SIGFPE, Exit "
                  f"{nackig.get('exit')}); mit Schild überlebt der Prozess "
                  f"(Exit {getragen.get('exit')}, Blockierung gemeldet).")

    if fehl:
        print(f"❌ BILD-SCHUTZ-Selbsttest: {len(fehl)} Fehler", file=sys.stderr)
        for eintrag in fehl:
            print(f"   · {eintrag}", file=sys.stderr)
        return 2
    print(f"✅ BILD-SCHUTZ-Selbsttest ({gemessen}): {len(GEFAHRLICHE_ARGREPRS)} "
          f"Operatoren gesperrt, 4 Gegenproben, Idempotenz und Durchreich-Verbot "
          f"geprüft ({GHSA}).")
    return 0


def nachweis() -> int:
    """Der Live-Beweis für den Bericht: ohne Schild SIGFPE, mit Schild überlebt."""
    if pillow_fassung() is None:
        print("🛑 Kein Pillow installiert – der Live-Nachweis ist nicht messbar. "
              "Ungeprüft ist nicht sauber (Vertrag C34).", file=sys.stderr)
        return 2
    nackig = poc_ausfuehren(geschuetzt=False)
    getragen = poc_ausfuehren(geschuetzt=True)
    print(json.dumps({
        "pillow": pillow_fassung(),
        "ghsa": GHSA,
        "cve": CVE,
        "heilversion": HEIL_VERSION,
        "ohne_schild": nackig,
        "mit_schild": getragen,
    }, ensure_ascii=False, indent=2))
    if nicht_ok(nackig) or nicht_ok(getragen):
        return 2
    return 1 if getragen.get("abgestuerzt") else 0


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description=f"Bild-Schutz gegen {GHSA} ({CVE}): "
                    "ImageMath-Division/-Restklasse absturzsicher machen.")
    parser.add_argument("--selftest", action="store_true",
                        help="Sabotage- und Gegenproben des Schildes")
    parser.add_argument("--zustand", action="store_true",
                        help="Ist die installierte Fassung verwundbar? Steht der Schild?")
    parser.add_argument("--nachweis", action="store_true",
                        help="Echten Advisory-PoC fahren (braucht Pillow)")
    parser.add_argument("--aktivieren", action="store_true",
                        help="Schild anlegen und Zustand melden")
    parser.add_argument("--json", action="store_true", help="Maschinenlesbare Ausgabe")
    args = parser.parse_args(argv)

    if args.selftest:
        return selftest()
    if args.nachweis:
        return nachweis()
    ergebnis = aktivieren() if args.aktivieren else zustand()
    if args.json or not args.zustand:
        print(json.dumps(ergebnis, ensure_ascii=False, indent=2))
    else:
        print(ergebnis["begruendung"])
    if ergebnis["schild_noetig"] and not ergebnis["schild_aktiv"]:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
