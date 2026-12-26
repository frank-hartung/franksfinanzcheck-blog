#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Aktiviert die ``PIL.ImageMath``-Härtung (CVE-2026-137940) automatisch.

Dieses Modul ist der zentrale, einmalige Aktivierungspunkt für den Schutz
aus :mod:`ff_imagemath_safe`. Es hängt einen leichten Import-Hook in
``sys.meta_path``, der beim *ersten* Laden von ``PIL`` automatisch
:func:`ff_imagemath_safe.install` ausführt – und damit ``ImageMath.eval`` /
``unsafe_eval`` / ``lambda_eval`` global auf die absturzsicheren Varianten
patcht.

Warum ein Import-Hook statt zwölf Einzelaufrufe?
-------------------------------------------------
* **Vollständige Abdeckung.** Jedes Skript, das ``from PIL import ...``
  benutzt – auch künftige und auch transitive Bibliotheken – ist automatisch
  geschützt, ohne dass irgendwo ein weiterer Aufruf vergessen werden kann.
* **Ein einziges Naht-Stück.** Die Bild-Skripte des Repos müssen nur einmal
  (ganz früh, im Idealfall als allererster Import) ``import pillow_schutz``
  ausführen. Der Hook ist idempotent und ohne Seiteneffekt, wenn Pillow gar
  nicht installiert ist.
* **Fail-safe.** Fehlt Pillow, passiert schlicht nichts (der Hook greift erst
  beim tatsächlichen ``PIL``-Import). Schlägt das Patchen fehl, läuft der
  Prozess normal weiter – der Schutz ist eine zusätzliche Härtung, keine neue
  Fehlerquelle.

Verwendung (in jedem Skript, das Pillow nutzt, möglichst als früher Import)::

    import pillow_schutz  # noqa: F401  – aktiviert ImageMath-Härtung (CVE-2026-137940)

Danach ist ``PIL.ImageMath`` prozessweit abgesichert.
"""

from __future__ import annotations

import sys
from typing import Optional

_GUARD_INSTALLED = False


class _PillowSchutzFinder:
    """Meta-Path-Finder, der beim Laden von ``PIL`` die Härtung installiert.

    Der Finder delegiert das eigentliche Laden unverändert an das nächste
    ``find_spec`` und hängt *zusätzlich* einen Nach-Load-Hook ein, der nach
    dem erfolgreichen Import von ``PIL`` (bzw. ``PIL.ImageMath``) die
    Absicherung aktiviert.
    """

    def find_spec(self, fullname, path=None, target=None):  # noqa: ANN001
        if fullname != "PIL" and not fullname.startswith("PIL."):
            return None
        # Nächsten Finder fragen; dessen Spec benutzen, aber Loader umwickeln.
        spec = None
        for finder in sys.meta_path:
            if finder is self:
                continue
            find = getattr(finder, "find_spec", None)
            if find is None:
                continue
            try:
                spec = find(fullname, path, target)
            except Exception:
                spec = None
            if spec is not None:
                break
        if spec is None or spec.loader is None:
            return spec
        _wrap_loader(spec.loader)
        return spec


def _wrap_loader(loader) -> None:
    """Wickelt ``exec_module`` des Loader so, dass nach dem Laden gepatcht wird."""
    exec_module = getattr(loader, "exec_module", None)
    if exec_module is None or getattr(exec_module, "_ff_schutz_wrapped", False):
        return

    def _wrapped(module):  # noqa: ANN001
        result = exec_module(module)
        try:
            if module.__name__ in ("PIL", "PIL.ImageMath", "PIL._imagingmath"):
                _activate()
        except Exception:
            pass
        return result

    _wrapped._ff_schutz_wrapped = True  # type: ignore[attr-defined]
    try:
        loader.exec_module = _wrapped  # type: ignore[method-assign]
    except Exception:
        pass


def _lade_haertung():
    """Lädt das Geschwistermodul ``ff_imagemath_safe`` – robust gegen beide
    Import-Arten: direkter Skriptlauf (``import ff_imagemath_safe``, ``scripts/``
    auf ``sys.path``) UND Paket-Import aus dem Repo-Wurzelverzeichnis
    (``from scripts import pillow_schutz`` → ``scripts.ff_imagemath_safe``).

    Ohne diese Doppelstrategie liefe der Schutz im Paket-Import-Kontext still
    ins Leere – genau das wäre ein Scheingrün (Lektion #521, C19).
    """
    try:
        import ff_imagemath_safe  # direkter Skriptlauf / scripts/ auf sys.path

        return ff_imagemath_safe
    except ImportError:
        pass
    try:
        from scripts import ff_imagemath_safe  # Paket-Import ab Repo-Wurzel

        return ff_imagemath_safe
    except ImportError:
        pass
    # Letzter Versuch: Verzeichnis DIESER Datei in sys.path aufnehmen.
    hier = str(__file__).rsplit("/", 1)[0]
    if hier not in sys.path:
        sys.path.insert(0, hier)
    try:
        import ff_imagemath_safe

        return ff_imagemath_safe
    except ImportError:
        return None


def _activate() -> bool:
    """Installiert die ImageMath-Härtung (idempotent, fehlertolerant)."""
    global _GUARD_INSTALLED
    if _GUARD_INSTALLED:
        return True
    modul = _lade_haertung()
    if modul is None:
        return False
    try:
        ok = modul.install()
        _GUARD_INSTALLED = bool(ok) or _GUARD_INSTALLED
        return bool(ok)
    except Exception:
        return False


def aktivieren() -> bool:
    """Aktiviert den Schutz *sofort*, auch wenn PIL bereits importiert wurde.

    Rückgabe: True, wenn die Härtung aktiv ist (oder gerade aktiviert wurde).
    """
    # Sicherstellen, dass der Hook registriert ist (für künftige PIL-Imports).
    _ensure_finder()
    # Und falls PIL schon geladen ist, direkt patchen.
    if "PIL.ImageMath" in sys.modules or "PIL" in sys.modules:
        return _activate()
    return True


def _ensure_finder() -> None:
    if not any(isinstance(f, _PillowSchutzFinder) for f in sys.meta_path):
        sys.meta_path.insert(0, _PillowSchutzFinder())


def ist_aktiv() -> bool:
    """True, wenn der ImageMath-Schutz in diesem Prozess aktiv installiert ist."""
    try:
        modul = _lade_haertung()
        if modul is None:
            return False
        from PIL import ImageMath

        return bool(getattr(ImageMath, getattr(modul, "_INSTALLED_MARKER", ""), False))
    except Exception:
        return False


# Beim bloßen Import dieses Moduls: Hook registrieren und – falls PIL schon
# geladen ist – sofort absichern.
_ensure_finder()
if "PIL" in sys.modules:
    _activate()


# ---------------------------------------------------------------------------
# Selbsttest: python3 scripts/pillow_schutz.py --selftest
# ---------------------------------------------------------------------------
def _selftest() -> int:
    # In einem frischen Unterprozess testen, damit PIL hier noch nicht geladen ist.
    import subprocess

    # Verzeichnis DIESER Datei – nicht sys.path[0], das beim Paket-Import
    # (from scripts import ...) auf die Repo-Wurzel zeigt und den Unterprozess
    # das Modul dann nicht finden ließe.
    import os as _os

    script_dir = _os.path.dirname(_os.path.abspath(__file__))
    code = (
        "import sys; sys.path.insert(0, " + repr(script_dir) + ");"
        "import pillow_schutz;"          # registriert Hook (PIL noch nicht geladen)
        "from PIL import Image, ImageMath;"   # löst Hook aus -> patcht ImageMath
        "a = Image.new('I', (1,1)); a.putpixel((0,0), -(2**31));"
        "b = Image.new('I', (1,1)); b.putpixel((0,0), -1);"
        "out = ImageMath.unsafe_eval('a % b', a=a, b=b);"
        "print('RESULT', out.getpixel((0,0)));"
        "print('ACTIVE', pillow_schutz.ist_aktiv())"
    )
    r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
    out = (r.stdout or "") + (r.stderr or "")
    if r.returncode == 0 and "RESULT 0" in out and "ACTIVE True" in out:
        print("✅ pillow_schutz Selbsttest bestanden: automatische Härtung aktiv, "
              "keine SIGFPE bei INT32_MIN % -1.")
        return 0
    print(f"❌ pillow_schutz Selbsttest fehlgeschlagen (exit {r.returncode}):\n{out}")
    return 1


if __name__ == "__main__":
    import sys as _sys

    if "--selftest" in _sys.argv:
        _sys.exit(_selftest())
    print("pillow_schutz: aktivieren() / ist_aktiv(); --selftest für Probe.")
