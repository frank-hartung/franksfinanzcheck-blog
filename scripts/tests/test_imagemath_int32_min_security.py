#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Sicherheitsvertrag zu Pillow ImageMath CVE-2026-137940 (SIGFPE bei INT32_MIN / -1).

Fuenf Ebenen, damit die Heilung nicht von einem gruenen Scanner-Screenshot
abhaengt:

1. **Referenzsemantik des Patches** – `reference_div`/`reference_mod` bilden
   exakt die gepatchte C-Semantik (Pillow >= 13.1.0) ab: INT32_MIN / -1 liefert
   INT32_MIN, INT32_MIN % -1 liefert 0, Division/Modulo durch 0 liefert 0.
2. **Modell des ungepatchten Builds** – `unpatched_div`/`unpatched_mod` beweisen,
   dass die Fallkonstellation INT32_MIN / -1 beim alten Makro tatsaechlich
   ueberlaeuft (HardwareTrap), waehrend 0 abgefangen ist.
3. **Versionserkennung** – `pillow_version_triple`/`is_patched_version`
   klassifizieren 13.0.0 als verwundbar, 13.1.0 (auch als .dev0) als gepatcht.
4. **Code-Scan ohne Selbstreferenz** – die eigene Mitigation
   (`imagemat_int32_min_guard.py`) darf nicht als Review-Kandidat des Bestands
   gemeldet werden; der uebrige Bestand ist frei von ImageMath-Aufrufen.
5. **Wachenlauf** – die Wache besteht ihren eigenen `--selftest` (inkl. Live-
   SIGFPE-Prob im Kindprozess, sofern Pillow vorhanden) und liefert einen
   gueltigen Audit-Bericht.

Hintergrund: PILLOW-IMAGEMATH-89-SIGFPE-DAUERHEILUNG-PREMIUM-2026-12-25.md.
"""

from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

import imagemat_int32_min_guard as g  # noqa: E402

WACHE = SCRIPTS / "imagemat_int32_min_guard.py"


def _lauf(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(WACHE), *args],
        capture_output=True, text=True, cwd=str(ROOT), timeout=300, check=False)


class ReferenzSemantik(unittest.TestCase):
    """Die gepatchte C-Semantik ist die Wahrheit, gegen die alles gemessen wird."""

    def test_div_int32min_durch_minus1(self):
        self.assertEqual(g.reference_div(g.INT32_MIN, -1), g.INT32_MIN)

    def test_mod_int32min_mod_minus1(self):
        self.assertEqual(g.reference_mod(g.INT32_MIN, -1), 0)

    def test_div_durch_null(self):
        self.assertEqual(g.reference_div(123, 0), 0)

    def test_mod_durch_null(self):
        self.assertEqual(g.reference_mod(123, 0), 0)

    def test_div_vorzeichen_richtig(self):
        self.assertEqual(g.reference_div(7, -1), -7)
        self.assertEqual(g.reference_div(-7, -1), 7)
        self.assertEqual(g.reference_div(-7, 2), -3)  # C: Abschneiden gegen Null

    def test_mod_c_truncation(self):
        # C-Modulo schneidet im Gegensatz zu Python ab.
        self.assertEqual(g.reference_mod(7, -2), 1)
        self.assertEqual(g.reference_mod(-7, 2), -1)

    def test_trunc_div_unterscheidet_sich_von_python_floor(self):
        self.assertEqual(g.trunc_div(-7, 2), -3)
        self.assertEqual((-7) // 2, -4)  # Beweis: eigene Abbildung ist noetig


class UnpatchedModell(unittest.TestCase):
    """Beweis, dass der alte Build bei INT32_MIN/-1 tatsaechlich ueberlaeuft."""

    def test_unpatched_div_int32min_minus1_traegt(self):
        with self.assertRaises(g.HardwareTrap):
            g.unpatched_div(g.INT32_MIN, -1)

    def test_unpatched_mod_int32min_minus1_traegt(self):
        with self.assertRaises(g.HardwareTrap):
            g.unpatched_mod(g.INT32_MIN, -1)

    def test_unpatched_null_bleibt_abgefangen(self):
        # Der alte Build faengt 0 ab – nur die -1-Kante traegt.
        self.assertEqual(g.unpatched_div(123, 0), 0)
        self.assertEqual(g.unpatched_mod(123, 0), 0)

    def test_mitigation_clamp_verhindert_trap(self):
        for v1 in (g.INT32_MIN, -2147483647, -5, 0, 7, g.INT32_MAX):
            vk = (g.INT32_MIN + 1) if v1 == g.INT32_MIN else v1
            with self.subTest(v1=v1):
                g.unpatched_div(vk, -1)   # darf nicht traegen
                g.unpatched_mod(vk, -1)    # darf nicht traegen


class VersionsErkennung(unittest.TestCase):
    """Die Version ist die erste Verteidigungslinie im Betrieb."""

    def _mit_fake(self, version: str):
        class _FakePIL:
            __version__ = version
        saved = sys.modules.get("PIL")
        sys.modules["PIL"] = _FakePIL()
        try:
            yield
        finally:
            if saved is None:
                sys.modules.pop("PIL", None)
            else:
                sys.modules["PIL"] = saved

    def test_1300_ist_verwundbar(self):
        for z in self._mit_fake("13.0.0"):
            self.assertEqual(g.pillow_version_triple(), (13, 0, 0))
            self.assertIs(g.is_patched_version(), False)

    def test_1310_ist_gepatcht(self):
        for z in self._mit_fake("13.1.0"):
            self.assertEqual(g.pillow_version_triple(), (13, 1, 0))
            self.assertIs(g.is_patched_version(), True)

    def test_dev_version_erkannt(self):
        for z in self._mit_fake("13.1.0.dev0"):
            self.assertEqual(g.pillow_version_triple(), (13, 1, 0))
            self.assertIs(g.is_patched_version(), True)

    def test_1203_ist_verwundbar(self):
        for z in self._mit_fake("12.3.0"):
            self.assertIs(g.is_patched_version(), False)

    def test_fehlendes_pillow_unbekannt(self):
        if g.pillow_importable():
            # Der Zweig 'Pillow nicht vorhanden' ist nur ohne installiertes
            # Pillow ausfuehrbar; mit Pillow auf der Platte findet import PIL
            # das Paket erneut, unabhaengig von sys.modules.
            self.skipTest("Pillow installiert – Zweig 'nicht vorhanden' nicht ausfuehrbar")
        saved = sys.modules.pop("PIL", None)
        try:
            self.assertIsNone(g.pillow_version_triple())
            self.assertIsNone(g.is_patched_version())
        finally:
            if saved is not None:
                sys.modules["PIL"] = saved


class CodeScan(unittest.TestCase):
    """Der eigene Bestand darf keine ungesicherte ImageMath-Stelle enthalten."""

    def test_eigene_mitigation_wird_nicht_gemeldet(self):
        funde = g.scan_code()
        eigen = [f for f in funde if "imagemat_int32_min_guard" in f.pfad]
        self.assertEqual(eigen, [], "Die Wache meldet sich selbst – falsch positiv.")

    def test_keine_review_kandidaten_im_bestand(self):
        # In diesem Repository gibt es ausser der Verteidigung selbst keine
        # ImageMath-Aufrufstelle. Aendert sich das, schlaegt dieser Test rot.
        funde = g.scan_code()
        self.assertEqual(funde, [])


class WachenLauf(unittest.TestCase):
    """Die Wache beweist sich selbst – inkl. Live-SIGFPE, sofern Pillow da ist."""

    def test_selftest_gruen(self):
        ergebnis = _lauf("--selftest")
        self.assertEqual(ergebnis.returncode, 0, ergebnis.stdout + ergebnis.stderr)
        self.assertIn("SELBSTTEST OK", ergebnis.stdout)

    def test_audit_liefert_gueltigen_bericht(self):
        ergebnis = _lauf("--json")
        self.assertIn(ergebnis.returncode, (0, 1))  # 1 = Befund, gueltig
        bericht = __import__("json").loads(ergebnis.stdout)
        self.assertEqual(bericht["cve"], "CVE-2026-137940 / GHSA-rr9w-vmjp-9cg9")
        self.assertIn("build", bericht)
        self.assertIn("code_review_anzahl", bericht)

    def test_scan_exit_gueltig(self):
        ergebnis = _lauf("--scan")
        self.assertIn(ergebnis.returncode, (0, 1))


if __name__ == "__main__":
    unittest.main()
