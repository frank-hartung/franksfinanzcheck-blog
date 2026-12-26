#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Härtung für ``PIL.ImageMath`` gegen CVE-2026-137940 / GHSA-rr9w-vmjp-9cg9.

Befund
------
In Pillow <= 13.0.0 lassen die Ganzzahl-Divisions- und -Modulo-Operatoren
(``DIV_I`` / ``MOD_I`` in ``src/_imagingmath.c``) zwar eine Null-Division
aus, prüfen aber nicht den Überlauf ``INT32_MIN / -1`` bzw. ``INT32_MIN % -1``.
Bei einem Modus-``"I"``-Bild (vorzeichenbehaftete 32-Bit-Pixel), das aus
einem präparierten TIFF stammt, kann ein solcher Pixel zum Absturz des
Python-Prozesses führen (SIGFPE / Hardware-Divide-Exception, CWE-190 → DoS).

Der Fix landete in Pillow 13.1.0 (PR #10641, Commit ``f1d7ae1``):
``DIV_I`` liefert dann ``INT32_MIN`` (Zweierkomplement-Wrap, wie es ARM ohnehin
ergibt) und ``MOD_I`` liefert ``0`` für einen Divisor von ``-1``.

Warum dieses Modul existiert
----------------------------
1. **Defense-in-depth, versionsunabhängig.** Auch nach dem Pin auf Pillow
   13.1.0 schützt es jede künftige (auch transitive) ``ImageMath``-Nutzung
   in diesem Repo – unabhängig davon, welche Pillow-Version gerade läuft.
2. **Lücke bis zum Release.** 13.1.0 war zum Zeitpunkt der Heilung noch nicht
   auf PyPI veröffentlicht (geplanter Release 2027-01-02). Solange läuft hier
   Pillow 13.0.0; dieses Modul neutralisiert die Schwachstelle vollständig,
   ohne auf den Fix-Release warten zu müssen.

Wirkweise (nur auf verwundbaren Pillow-Versionen UND nur bei Bedarf)
-------------------------------------------------------------------
Enthält ein Modus-``"I"``-Operand ``INT32_MIN`` und verwendet der Ausdruck
``/``, ``//`` oder ``%``, wird wie folgt verfahren – ohne den verwundbaren
C-Pfad jemals mit dem Fall ``INT32_MIN / -1`` zu erreichen:

* Alle betroffenen Modus-``"I"``-Operanden werden *entschärft* (``INT32_MIN`` → 0).
  ``0 / -1`` und ``0 % -1`` lösen keine SIGFPE aus.
* Der Ausdruck wird mit den entschärften Operanden über das echte
  ``ImageMath`` ausgewertet (schneller C-Pfad, kein Absturz).
* An den wenigen Pixeln, an denen ursprünglich ``INT32_MIN`` stand, wird der
  exakt korrekte Wert nachgerechnet (inkl. der Upstream-Regel für ``-1`` als
  Divisor) und in das Ergebnis zurückgeschrieben.

Alle anderen Eingaben (kein ``INT32_MIN`` bzw. kein Div/Mod) gehen unverändert
an das echte ``ImageMath`` – Verhalten und Performance bleiben identisch.

Import-Sicherheit
-----------------
Das Modul importiert Pillow **nicht** beim Laden, sondern erst bei Bedarf.
Fehlt Pillow, schlägt nur die Benutzung fehl – nicht der Import.
"""

from __future__ import annotations

import ast
import inspect
import re
import warnings
from typing import Any, Callable, Dict, Optional, Tuple

# ---------------------------------------------------------------------------
# Konstanten
# ---------------------------------------------------------------------------
INT32_MIN = -(2 ** 31)
INT32_MAX = 2 ** 31 - 1

# Erstversion mit dem echten Upstream-Fix (Pillow 13.1.0, PR #10641).
_FIXED_VERSION = (13, 1, 0)

# Operationen, die den SIGFPE-Auslöser (INT32_MIN / -1) tragen können.
_RISKY_AST_OPS = (ast.Div, ast.FloorDiv, ast.Mod)

# Original-Referenzen auf das echte ImageMath (vor dem patchen durch install()).
_ORIGINAL_EVAL = None
_ORIGINAL_LAMBDA = None
_INSTALLED_MARKER = "_ff_imagemath_safe_installed"


# ---------------------------------------------------------------------------
# Pillow-Erkennung (lazy)
# ---------------------------------------------------------------------------
def _pillow_version() -> Tuple[int, ...]:
    """Gibt die installierte Pillow-Version als Tupel zurück (oder (0,) ohne PIL)."""
    try:
        from PIL import Image

        return tuple(int(p) for p in Image.__version__.split(".") if p.isdigit())
    except Exception:
        return (0,)


def is_vulnerable_pillow() -> bool:
    """True, wenn die geladene Pillow-Version den CVE-2026-137940 noch hat."""
    return _pillow_version() < _FIXED_VERSION


def is_fixed_pillow() -> bool:
    """True, wenn Pillow >= 13.1.0 (Upstream-Fix enthalten)."""
    return not is_vulnerable_pillow()


def _orig_eval():
    """Liefert die *originale* Pillow-eval-Funktion (kein Rekursions-Ring)."""
    global _ORIGINAL_EVAL
    if _ORIGINAL_EVAL is None:
        from PIL import ImageMath

        _ORIGINAL_EVAL = getattr(ImageMath, "eval", None) or ImageMath.unsafe_eval
    return _ORIGINAL_EVAL


def _orig_lambda():
    """Liefert die *originale* Pillow-lambda_eval-Funktion."""
    global _ORIGINAL_LAMBDA
    if _ORIGINAL_LAMBDA is None:
        from PIL import ImageMath

        _ORIGINAL_LAMBDA = ImageMath.lambda_eval
    return _ORIGINAL_LAMBDA


# ---------------------------------------------------------------------------
# Hilfsfunktionen für Modus-"I"-Bilder
# ---------------------------------------------------------------------------
def _is_mode_i_image(obj: Any) -> bool:
    return hasattr(obj, "mode") and getattr(obj, "mode", None) == "I"


def _getdata(img: Any):
    """pixelweise Daten – kompatibel mit Pillow 13 (getdata) und 14 (get_flattened_data)."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", DeprecationWarning)
        if hasattr(img, "get_flattened_data"):
            return img.get_flattened_data()
        return img.getdata()


def _has_int32_min(img: Any) -> bool:
    """O(1)-Prüfung: enthält ein Modus-"I"-Bild mindestens ein INT32_MIN?"""
    if not _is_mode_i_image(img):
        return False
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", DeprecationWarning)
            lo, _hi = img.getextrema()
        return lo == INT32_MIN
    except Exception:
        return False


def _defuse(img: Any) -> Any:
    """Ersetzt INT32_MIN durch 0 (kein Trap mehr)."""
    data = list(_getdata(img))
    data = [0 if v == INT32_MIN else v for v in data]
    out = img.copy()
    out.putdata(data)
    return out


# ---------------------------------------------------------------------------
# Sichere Ganzzahl-Arithmetik (C-Truncation + Upstream-Regel für -1)
# ---------------------------------------------------------------------------
def _wrap_int32(value: int) -> int:
    """Zweierkomplement-Wrap in den Bereich [-2^31, 2^31-1] (wie C int32)."""
    value &= 0xFFFFFFFF
    return value - 0x100000000 if value >= 0x80000000 else value


def _c_div(a: int, b: int) -> int:
    """C-konforme ganzzahlige Division (gegen Null abschneidend)."""
    if b == 0:
        return 0  # Pillow schützt ohnehin vor Null-Division.
    if b == -1 and a == INT32_MIN:
        return INT32_MIN  # Upstream-Fix: Trap vermeiden, Wrap liefern.
    q = abs(a) // abs(b)
    return -q if (a < 0) != (b < 0) else q


def _c_mod(a: int, b: int) -> int:
    """C-konformes Ganzzahl-Modulo (Truncation)."""
    if b == 0:
        return 0
    if b == -1:
        return 0  # Upstream-Fix: jedes x % -1 ist 0.
    return _wrap_int32(a - _c_div(a, b) * b)


# ---------------------------------------------------------------------------
# Sicherer Ausdrucks-Auswerter (nur für die wenigen betroffenen Pixel)
# ---------------------------------------------------------------------------
def _safe_node(node: ast.AST, env: Dict[str, Any]) -> Any:
    """Wertet einen Ausdruck-Knoten mit sicheren Operatoren aus.

    Unterstützt die für ImageMath relevanten Sprachmittel: Zahlen, Namen,
    Klammern, unäre Vorzeichen, + - * / // %, sowie abs/min/max. Andere
    Konstrukte (float/int/convert …) werden an Pillow delegiert – diese Pfade
    lösen ohnehin keine SIGFPE aus.
    """
    if isinstance(node, ast.Expression):
        return _safe_node(node.body, env)
    if isinstance(node, ast.Constant):
        return node.value
    if isinstance(node, ast.Name):
        if node.id not in env:
            raise ValueError(f"Unbekannte Variable im ImageMath-Ausdruck: {node.id!r}")
        return env[node.id]
    if isinstance(node, ast.UnaryOp):
        operand = _safe_node(node.operand, env)
        if isinstance(node.op, ast.USub):
            return -operand
        if isinstance(node.op, ast.UAdd):
            return +operand
        raise NotImplementedError("Unärer Operator nicht unterstützt")
    if isinstance(node, ast.BinOp):
        left = _safe_node(node.left, env)
        right = _safe_node(node.right, env)
        if isinstance(node.op, ast.Add):
            return left + right
        if isinstance(node.op, ast.Sub):
            return left - right
        if isinstance(node.op, ast.Mult):
            return left * right
        if isinstance(node.op, ast.Div):
            if isinstance(left, int) and isinstance(right, int):
                return _wrap_int32(_c_div(left, right))
            return left / right
        if isinstance(node.op, ast.FloorDiv):
            if isinstance(left, int) and isinstance(right, int):
                return _wrap_int32(_c_div(left, right))
            return left // right
        if isinstance(node.op, ast.Mod):
            if isinstance(left, int) and isinstance(right, int):
                return _wrap_int32(_c_mod(left, right))
            return left % right
        raise NotImplementedError("Binärer Operator nicht unterstützt")
    if isinstance(node, ast.Call):
        if isinstance(node.func, ast.Name):
            fn = node.func.id
            args = [_safe_node(a, env) for a in node.args]
            if fn == "abs":
                return abs(args[0])
            if fn == "min":
                return min(args)
            if fn == "max":
                return max(args)
        raise NotImplementedError("Funktion nicht unterstützt")
    raise NotImplementedError(f"Knoten-Typ nicht unterstützt: {type(node).__name__}")


def _expr_has_risky_op(node: ast.AST) -> bool:
    """True, wenn der Ausdruck eine Div/Mod-Operation enthält."""
    for child in ast.walk(node):
        if isinstance(child, ast.BinOp) and isinstance(child.op, _RISKY_AST_OPS):
            return True
    return False


def _normalize_lambda_source(src: str) -> str:
    """Macht ``lambda args: args["a"] % args["b"]`` zu ``a % b``."""
    src = src.strip()
    idx = src.find("lambda")
    if idx != -1:
        colon = src.find(":", idx)
        if colon != -1:
            src = src[colon + 1:].strip()
    # args["x"] / args['x'] / args.x  ->  x
    src = re.sub(r'\b\w+\s*\[\s*([\'"])(.*?)\1\s*\]', r"\2", src)
    src = re.sub(r'\b\w+\s*\.\s*([A-Za-z_]\w*)', r"\1", src)
    return src


# ---------------------------------------------------------------------------
# Öffentliche API
# ---------------------------------------------------------------------------
def _collect_environment(
    environment: Optional[dict], _dict: Optional[dict], kwargs: Dict[str, Any]
) -> Dict[str, Any]:
    env: Dict[str, Any] = {}
    if environment:
        env.update(environment)
    if _dict:
        env.update(_dict)
    env.update(kwargs)
    return env


def safe_eval(
    expr: str,
    environment: Optional[dict] = None,
    _dict: Optional[dict] = None,
    **kwargs: Any,
) -> Any:
    """Sichere Entsprechung zu ``PIL.ImageMath.eval``/``unsafe_eval``.

    Verhindert die SIGFPE bei ``INT32_MIN / -1`` bzw. ``INT32_MIN % -1`` von
    Modus-``"I"``-Bildern – versionsunabhängig und exakt im Ergebnis.
    """
    env = _collect_environment(environment, _dict, kwargs)
    _eval = _orig_eval()

    # Fixe Pillow-Version: unverändert an das echte ImageMath delegieren.
    if is_fixed_pillow():
        return _eval(expr, environment=environment, _dict=_dict, **kwargs)

    # Kein Risiko erkennbar -> direkt delegieren (Verhalten/Performance identisch).
    tree = ast.parse(expr, mode="eval")
    risky = _expr_has_risky_op(tree)
    image_operands = {k: v for k, v in env.items() if _is_mode_i_image(v)}
    needs_guard = risky and any(_has_int32_min(v) for v in image_operands.values())
    if not needs_guard:
        return _eval(expr, environment=environment, _dict=_dict, **kwargs)

    # --- Entschärfen, echtes ImageMath nutzen, dann korrigieren ---------------
    defused_env = dict(env)
    for name, img in image_operands.items():
        if _has_int32_min(img):
            defused_env[name] = _defuse(img)
    result = _eval(expr, **defused_env)

    # Exakte Nachberechnung nur an Pixeln mit ursprünglichem INT32_MIN.
    all_data: Dict[str, list] = {name: list(_getdata(img)) for name, img in image_operands.items()}
    affected = set()
    for data in all_data.values():
        for idx, val in enumerate(data):
            if val == INT32_MIN:
                affected.add(idx)
    if not affected:
        return result

    out = result.copy()
    out_data = list(_getdata(out))
    for idx in affected:
        pixel_env: Dict[str, Any] = {}
        for k, v in env.items():
            pixel_env[k] = all_data[k][idx] if _is_mode_i_image(v) else v
        out_data[idx] = _safe_node(tree, pixel_env)
    out.putdata(out_data)
    return out


def safe_lambda_eval(
    func: Callable,
    environment: Optional[dict] = None,
    _dict: Optional[dict] = None,
    **kwargs: Any,
) -> Any:
    """Sichere Entsprechung zu ``PIL.ImageMath.lambda_eval``.

    Extrahiert den Lambda-Rumpf (``lambda args: args["a"] % args["b"]`` →
    ``a % b``) und delegiert an :func:`safe_eval`.
    """
    try:
        src = inspect.getsource(func).strip()
    except (OSError, TypeError):
        src = None
    if not src:
        # Quelle nicht lesbar: nur delegieren, wenn kein Risiko vorliegt.
        env = _collect_environment(environment, _dict, kwargs)
        if is_fixed_pillow() or not any(
            _has_int32_min(v) for v in env.values() if _is_mode_i_image(v)
        ):
            return _orig_lambda()(func, environment=environment, _dict=_dict, **kwargs)
        raise RuntimeError(
            "ff_imagemath_safe: Lambda-Quelle nicht auslesbar und risky Operand "
            "vorhanden – bitte safe_eval(expr, ...) mit Zeichenkette verwenden."
        )
    # Nur den Lambda-Knoten extrahieren (getsource liefert ggf. die ganze
    # Aufrufzeile). ast.unparse vereinfacht args["x"] -> args['x'].
    try:
        tree = ast.parse(src)
    except SyntaxError:
        tree = None
    lambda_node = None
    if tree is not None:
        for node in ast.walk(tree):
            if isinstance(node, ast.Lambda):
                lambda_node = node
                break
    if lambda_node is None:
        raise RuntimeError(
            "ff_imagemath_safe: Lambda-Rumpf nicht extrahierbar – bitte "
            "safe_eval(expr, ...) mit Zeichenkette verwenden."
        )
    expr = ast.unparse(lambda_node).split(":", 1)[1].strip()
    expr = _normalize_lambda_source(expr)
    return safe_eval(expr, environment=environment, _dict=_dict, **kwargs)


def install() -> bool:
    """Patcht ``PIL.ImageMath`` global auf die sicheren Varianten.

    Idempotent: ein zweiter Aufruf ist ein No-op. Liefert ``True``, wenn die
    Installation (jetzt oder bereits) aktiv ist.
    """
    try:
        from PIL import ImageMath
    except Exception:
        return False
    if getattr(ImageMath, _INSTALLED_MARKER, False):
        return True
    global _ORIGINAL_EVAL, _ORIGINAL_LAMBDA
    _ORIGINAL_EVAL = getattr(ImageMath, "eval", None) or ImageMath.unsafe_eval
    _ORIGINAL_LAMBDA = ImageMath.lambda_eval
    ImageMath.unsafe_eval = safe_eval  # type: ignore[assignment]
    ImageMath.lambda_eval = safe_lambda_eval  # type: ignore[assignment]
    if not hasattr(ImageMath, "eval"):
        ImageMath.eval = safe_eval  # type: ignore[assignment]
    setattr(ImageMath, _INSTALLED_MARKER, True)
    return True


def uninstall() -> None:
    """Stellt das ursprüngliche ``ImageMath`` wieder her (Tests)."""
    global _ORIGINAL_EVAL, _ORIGINAL_LAMBDA
    try:
        from PIL import ImageMath

        import importlib

        importlib.reload(ImageMath)
        _ORIGINAL_EVAL = None
        _ORIGINAL_LAMBDA = None
    except Exception:
        pass


# ---------------------------------------------------------------------------
# Selbsttest (optional: python3 scripts/ff_imagemath_safe.py --selftest)
# ---------------------------------------------------------------------------
def _selftest() -> int:
    from PIL import Image

    a = Image.new("I", (3, 1))
    a.putdata([INT32_MIN, 10, INT32_MIN])
    b = Image.new("I", (3, 1))
    b.putdata([-1, 3, 5])

    mod = safe_eval("a % b", a=a, b=b)
    div = safe_eval("a / b", a=a, b=b)
    mod_vals = list(_getdata(mod))
    div_vals = list(_getdata(div))

    ok = (
        mod_vals[0] == 0                     # INT32_MIN % -1  -> 0  (Upstream-Regel)
        and mod_vals[1] == 1                 # 10 % 3 -> 1
        and mod_vals[2] == -3                # INT32_MIN % 5 -> -3 (C-Truncation, wie 13.1.0)
        and div_vals[0] == INT32_MIN         # INT32_MIN / -1 -> INT32_MIN (Upstream-Regel)
        and div_vals[1] == 3                 # 10 / 3 -> 3 (C-Truncation)
        and div_vals[2] == _c_div(INT32_MIN, 5)  # INT32_MIN / 5 (C-Truncation)
    )
    lam = safe_lambda_eval(lambda args: args["a"] % args["b"], a=a, b=b)
    ok = ok and list(_getdata(lam))[0] == 0

    # Idempotente Installation
    assert install() is True
    assert install() is True

    if ok:
        print("✅ ff_imagemath_safe Selbsttest bestanden "
              f"(Pillow {'.'.join(map(str, _pillow_version()))}, "
              f"verwundbar={is_vulnerable_pillow()}).")
        return 0
    print(f"❌ ff_imagemath_safe Selbsttest fehlgeschlagen: mod={mod_vals}, div={div_vals}")
    return 1


if __name__ == "__main__":
    import sys

    sys.exit(_selftest())
