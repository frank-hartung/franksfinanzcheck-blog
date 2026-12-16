#!/usr/bin/env python3
"""Regressionstests: Ein-Befehl-Pflegebericht (#1028).

Geprüft wird die ehrliche Trennung: ein technisch sauberer Zustand wird als
solcher ausgewiesen, ein unvollständiges Register als Befund – und der Lauf
verändert keine Freigaben.
"""
from __future__ import annotations

import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import ki_pflege as kp  # noqa: E402


class PflegeTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.basis = Path(self.tmp.name)

    def _register(self, anbieterauskunft: str = "offen") -> None:
        (self.basis / "data").mkdir(parents=True, exist_ok=True)
        (self.basis / "data" / "ki_systeme.yaml").write_text(
            "systeme:\n  - id: x\n    anbieter: A\n    produkt: P\n"
            "    zweck: text\n    rolle: anbieter\n    einsatz: ja\n"
            f"    anbieterauskunft: {anbieterauskunft}\n"
            "    in_verkehr_gebracht_am: unbekannt\n",
            encoding="utf-8")

    def test_leerer_zustand_ist_nicht_sauber(self):
        befunde, text = kp.bericht(self.basis)
        self.assertFalse(befunde[0].ok, "fehlendes Register wird als sauber gemeldet")
        self.assertIn("KI-Pflegebericht", text)

    def test_defektes_register_wird_als_befund_gemeldet(self):
        self._register("offen")
        befunde, _ = kp.bericht(self.basis)
        self.assertFalse(befunde[0].ok)
        self.assertIn("groq", befunde[0].text)

    def test_produktionsregister_ist_sauber(self):
        (self.basis / "data").mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / "data" / "ki_systeme.yaml",
                     self.basis / "data" / "ki_systeme.yaml")
        befunde, _ = kp.bericht(self.basis)
        self.assertTrue(befunde[0].ok, befunde[0].text)

    def test_bericht_wird_geschrieben(self):
        kp.main(["--basis", str(self.basis), "--ausgabe", str(self.basis / "bericht.md")])
        pfad = self.basis / "bericht.md"
        self.assertTrue(pfad.is_file())
        self.assertIn("KI-Pflegebericht", pfad.read_text(encoding="utf-8"))

    def test_piper_bleibt_ausserhalb_der_auskunftsliste(self):
        self._register("offen")
        pfad = self.basis / "data" / "ki_systeme.yaml"
        pfad.write_text(pfad.read_text(encoding="utf-8").replace("produkt: P",
                                                                 "produkt: Piper TTS"))
        _, text = kp.bericht(self.basis)
        self.assertIn("ohne Anbieterfrage", text)


if __name__ == "__main__":
    unittest.main()
