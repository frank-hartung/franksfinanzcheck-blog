#!/usr/bin/env python3
"""Regressionstests für WF-54C4/#583.

Ein best-effort-Recherchelauf darf einen neuen `draft: false`-Artikel nicht
bis zur Release-Scorecard durchreichen. Publish-Gate und Scorecard nutzen den
selben, reinen Collector; ein fehlender Nachweis ist ein Befund, ein defekter
Beweisweg ein Werkzeugfehler.
"""
from __future__ import annotations

import datetime as dt
import sys
import types
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import publish_gate  # noqa: E402
import faktenfrische  # noqa: E402


class FaktenfrischeCollectorTests(unittest.TestCase):
    def fake_module(self, articles):
        module = types.SimpleNamespace()
        module.lade_config = lambda: {"intervalle": {"standard_tage": 90}}
        module.alle_artikel = lambda scope: articles

        def faelligkeit(article, cfg, stichtag=None):
            if article.get("faktencheck") is None:
                return {"faellig": True, "grund": "Erstrecherche – noch nie faktengeprüft"}
            if article["faktencheck"] <= dt.date(2026, 7, 1):
                return {"faellig": True, "grund": "95 Tage seit letzter Prüfung"}
            return {"faellig": False, "grund": "frisch geprüft"}

        module.faelligkeit = faelligkeit
        return module

    def test_fehlender_faktencheck_blockiert_kandidaten(self):
        fake = self.fake_module([{
            "slug": "2026-10-05-neu", "faktencheck": None,
        }])
        with patch.dict(sys.modules, {"faktenfrische": fake}):
            failures, warning, tool_error = publish_gate.faktenfrische_failures(
                ["2026-10-05-neu"], stichtag=dt.date(2026, 10, 5))

        self.assertFalse(tool_error)
        self.assertIsNone(warning)
        self.assertIn("2026-10-05-neu", failures)
        self.assertIn("Erstrecherche", failures["2026-10-05-neu"][0])

    def test_ueberfaelliger_faktencheck_blockiert_kandidaten(self):
        fake = self.fake_module([{
            "slug": "alter-kandidat", "faktencheck": dt.date(2026, 6, 1),
        }])
        with patch.dict(sys.modules, {"faktenfrische": fake}):
            failures, warning, tool_error = publish_gate.faktenfrische_failures(
                ["alter-kandidat"], stichtag=dt.date(2026, 10, 5))

        self.assertFalse(tool_error)
        self.assertIsNone(warning)
        self.assertIn("alter-kandidat", failures)

    def test_unbekannter_kandidat_ist_fail_closed(self):
        fake = self.fake_module([])
        with patch.dict(sys.modules, {"faktenfrische": fake}):
            failures, warning, tool_error = publish_gate.faktenfrische_failures(
                ["nicht-lesbar"], stichtag=dt.date(2026, 10, 5))

        self.assertEqual(failures, {})
        self.assertTrue(tool_error)
        self.assertIn("nicht-lesbar", warning)

    def test_frischer_faktencheck_passiert(self):
        fake = self.fake_module([{
            "slug": "frisch", "faktencheck": dt.date(2026, 9, 30),
        }])
        with patch.dict(sys.modules, {"faktenfrische": fake}):
            failures, warning, tool_error = publish_gate.faktenfrische_failures(
                ["frisch"], stichtag=dt.date(2026, 10, 5))

        self.assertEqual(failures, {})
        self.assertIsNone(warning)
        self.assertFalse(tool_error)

    def test_versiegelte_ymyl_folgt_review_termin(self):
        """Prüfqueue #826: Bei Versiegelung ist die Wiedervorlage der Takt.

        Der `faktencheck`-Stempel kann sich bei versiegelter YMYL-Freigabe
        nicht mehr bewegen (die Faktenfrische schreibt sie nicht). Das
        Intervall dürfte deshalb nie wieder grün werden – hier entscheidet
        die `wiedervorlage` des Freigabeblocks: in der Zukunft grün, danach
        rot mit Review-Grund.
        """
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            pfad = Path(tmp) / "kfz" / "index.md"
            pfad.parent.mkdir()
            pfad.write_text(
                "---\n"
                "title: Kfz-Versicherung Vergleich\n"
                "description: Tarife vergleichen\n"
                "draft: false\n"
                "redaktionelle_pruefung:\n"
                "  status: freigegeben\n"
                f"  inhalt_sha256: {'a1' * 32}\n"
                "  wiedervorlage: '2027-01-05'\n"
                "---\nText.\n",
                encoding="utf-8",
            )
            # Im Fake-Module ist faktencheck 01.06.2026 stets fällig.
            fake = self.fake_module([{
                "slug": "kfz", "pfad": str(pfad),
                "faktencheck": dt.date(2026, 6, 1),
            }])

            with patch.dict(sys.modules, {"faktenfrische": fake}):
                failures, warning, tool_error = publish_gate.faktenfrische_failures(
                    ["kfz"], stichtag=dt.date(2026, 12, 19))
            self.assertFalse(tool_error)
            self.assertIsNone(warning)
            self.assertEqual(failures, {},
                             "Wiedervorlage 2027-01-05 ist noch nicht erreicht")

            with patch.dict(sys.modules, {"faktenfrische": fake}):
                failures, warning, tool_error = publish_gate.faktenfrische_failures(
                    ["kfz"], stichtag=dt.date(2027, 1, 6))
            self.assertFalse(tool_error)
            self.assertIn("kfz", failures)
            self.assertIn("Wiedervorlage", failures["kfz"][0])

    def test_versiegelt_ohne_wiedervorlage_bleibt_intervall_fail_closed(self):
        """Ohne Review-Termin gilt fail-closed weiter das rohe Intervall."""
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            pfad = Path(tmp) / "kfz" / "index.md"
            pfad.parent.mkdir()
            pfad.write_text(
                "---\n"
                "title: Kfz-Versicherung Vergleich\n"
                "description: Tarife vergleichen\n"
                "draft: false\n"
                "redaktionelle_pruefung:\n"
                "  status: freigegeben\n"
                f"  inhalt_sha256: {'b2' * 32}\n"
                "---\nText.\n",
                encoding="utf-8",
            )
            fake = self.fake_module([{
                "slug": "kfz", "pfad": str(pfad),
                "faktencheck": dt.date(2026, 6, 1),
            }])
            with patch.dict(sys.modules, {"faktenfrische": fake}):
                failures, warning, tool_error = publish_gate.faktenfrische_failures(
                    ["kfz"], stichtag=dt.date(2026, 12, 19))
            self.assertFalse(tool_error)
            self.assertIn("kfz", failures)

    def _hold_datei(self, tmp: str, *, mit_quellen: bool = True) -> Path:
        path = Path(tmp) / "hold" / "index.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        quellen = (
            "quellen:\n"
            '  - id: "Q1"\n'
            '    titel: "Testquelle"\n'
            '    url: "https://example.org/quelle"\n'
            if mit_quellen else ""
        )
        path.write_text(
            "---\n"
            "title: Hold\n"
            "draft: true\n"
            "cadence_demoted: 2026-10-05T12:00:00Z\n"
            'cadence_grund: "faktenfrische: Erstrecherche"\n'
            + quellen +
            "---\nText.\n",
            encoding="utf-8",
        )
        return path

    def test_erfolgreiche_recherche_rearmt_nur_fakten_hold(self):
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            path = self._hold_datei(tmp)
            art = {"pfad": str(path), "slug": "hold",
                   "cadence_grund": "faktenfrische: Erstrecherche"}

            self.assertTrue(faktenfrische.rearm_faktenfrische_hold(
                art, "faktencheck: 2026-10-05"))
            text = path.read_text(encoding="utf-8")
            self.assertIn("cadence_wait: true", text)
            self.assertIn("faktenfrische aufgehoben", text)

    def test_rearm_ohne_quellenbasis_bleibt_im_hold(self):
        """#1279: Frischer Stempel ohne belegte Quellen (M4) ist kein Rearm.

        Genau dieser Fall stellte am 21.12.2026 Kandidaten live, die das
        Gate am selben Tag zurückstufte – der Tages-Slot war verbrannt.
        """
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            path = self._hold_datei(tmp, mit_quellen=False)
            before = path.read_bytes()
            art = {"pfad": str(path), "slug": "hold",
                   "cadence_grund": "faktenfrische: Erstrecherche"}
            self.assertFalse(faktenfrische.rearm_faktenfrische_hold(
                art, "faktencheck: 2026-10-05"))
            self.assertEqual(path.read_bytes(), before)

    def test_rearm_mit_offenen_befunden_bleibt_im_hold(self):
        """#1279: Offene Fachbefunde (F4) blockieren den Rearm auch mit Quellen."""
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            path = self._hold_datei(tmp)
            before = path.read_bytes()
            art = {"pfad": str(path), "slug": "hold",
                   "cadence_grund": "faktenfrische: Erstrecherche"}
            with patch.object(faktenfrische.ledger, "offene_befunde",
                              return_value=[{"slug": "hold",
                                             "befund": "Zahl unbelegt"}]):
                self.assertFalse(faktenfrische.rearm_faktenfrische_hold(
                    art, "faktencheck: 2026-10-05"))
            self.assertEqual(path.read_bytes(), before)


if __name__ == "__main__":
    unittest.main(verbosity=2)
