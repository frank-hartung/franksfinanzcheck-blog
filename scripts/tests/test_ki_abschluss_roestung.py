#!/usr/bin/env python3
"""Regressionstests: Reifegrad-Bericht für den Abschluss (#1028, §5.2).

Das Werkzeug behauptet nichts. Getestet wird daher nur die ehrliche
Unterscheidung: „erledigt" nur, wenn das Artefakt tatsächlich vorliegt, und
„offen" mit Nennung des fehlenden Systems.
"""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import ki_abschluss_roestung as kr  # noqa: E402


def _register(tmp: Path, *, anbieterauskunft: str, produkt: str = "P") -> None:
    (tmp / "data").mkdir(parents=True, exist_ok=True)
    (tmp / "data" / "ki_systeme.yaml").write_text(
        "systeme:\n  - id: x\n    anbieter: A\n    produkt: " + produkt + "\n"
        "    zweck: text\n    rolle: anbieter\n    einsatz: ja\n"
        f"    anbieterauskunft: {anbieterauskunft}\n"
        "    in_verkehr_gebracht_am: unbekannt\n",
        encoding="utf-8")


class RoestungTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.basis = Path(self.tmp.name)

    def test_leerer_zustand_ist_nicht_freigegeben(self):
        zeilen = kr.bericht(self.basis)
        self.assertEqual(len(zeilen), 6)
        self.assertFalse(any(z.erledigt for z in zeilen))
        self.assertEqual(kr.main(["--basis", str(self.basis)]), 1)

    def test_live_dokument_wird_erkannt(self):
        (self.basis / "docs" / "ki-vo-abschluss").mkdir(parents=True)
        (self.basis / "docs" / "ki-vo-abschluss" / "live.md").write_text("live", encoding="utf-8")
        zeilen = kr.bericht(self.basis)
        live = [z for z in zeilen if z.voraussetzung.startswith("Live")][0]
        self.assertTrue(live.erledigt)

    def test_offene_auskunft_wird_benannt(self):
        _register(self.basis, anbieterauskunft="offen")
        zeilen = kr.bericht(self.basis)
        zeile = [z for z in zeilen if z.voraussetzung.startswith("Schriftliche")][0]
        self.assertFalse(zeile.erledigt)
        self.assertIn("x", zeile.befund)

    def test_belegte_auskunft_ist_erfuellt(self):
        _register(self.basis, anbieterauskunft="bestaetigt")
        zeilen = kr.bericht(self.basis)
        self.assertTrue([z for z in zeilen if z.voraussetzung.startswith("Schriftliche")][0].erledigt)

    def test_ohne_anbieterfrage_bleibt_das_system_außer_umstellung(self):
        _register(self.basis, anbieterauskunft="offen", produkt="Piper TTS lokal")
        zeilen = kr.bericht(self.basis)
        zeile = [z for z in zeilen if z.voraussetzung.startswith("Schriftliche")][0]
        self.assertTrue(zeile.erledigt)

    def test_fehlendes_manifest_wird_als_oeffnbar_gemeldet(self):
        ok, txt, daten = kr._manifest(self.basis)
        self.assertFalse(ok)
        self.assertIsNone(daten)
        self.assertIn("fehlt", txt)

    def test_fehlende_freigabe_wird_als_oeffnbar_gemeldet(self):
        ok, txt = kr._freigabe(self.basis, None)
        self.assertFalse(ok)
        self.assertIn("fehlt", txt)


if __name__ == "__main__":
    unittest.main()
