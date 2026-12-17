#!/usr/bin/env python3
"""Vertrag: Das Quarantäne-Gedächtnis trägt keine abgelaufene Fund-Klasse.

Befund 14.12.2026 (Arena #1536/#1279): `reserve_quarantine.record()` legt bei
jedem Fund das Feld `klasse` ab – mit der Klassen-SSOT, die der Code DAMALS
kannt hatte. Zwei Läufe später stand dieselbe Quelle dann unter der älteren
Fassung als `unheilbar` da, obwohl die SSOT den Fund längst als `heilbar`
führt. Die Quarantäne baute ihre Entscheidung auf diesem Feld auf, während
`reserve_custody` und `reserve_gate` den Grund frisch einordnen: die
Heilung war am bestehenden Bestand unwirksam, bis der Zähler von allein
zurücksprang.

Die Regel, die dieser Test einfriert: Der FUND entscheidet, nicht der
Zeitpunkt seiner Erstmessung. Die Verantwortung lag bis dahin darin, die
Klassen-Tabelle beim Einlesen zu korrigieren.

Die Tests schreiben nur in ein temporäres Verzeichnis.
"""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import reserve_blocker_klassen as bk  # noqa: E402
import reserve_quarantine as rq  # noqa: E402

QUELLEN_GRUND = (
    "Quellen-Gate nicht bestanden: Quellenbasis fehlt – veröffentlichte "
    "Ratgeber brauchen einen nicht-leeren `quellen:`-Block im Frontmatter "
    "(M4, #1146–#1204)"
)


class ReklassifizierungTests(unittest.TestCase):
    def test_quellenfund_ist_nach_der_ssot_heilbar(self):
        self.assertEqual(bk.gate_befund_klasse(QUELLEN_GRUND)["klasse"],
                         bk.HEILBAR)

    def test_abgelaufenes_feld_wird_geheilt_und_geschrieben(self):
        state = {
            "2026-12-14-x": {
                "grund": QUELLEN_GRUND, "klasse": bk.UNHEILBAR,
                "hits": 2, "lauf": "alt",
            }
        }
        with tempfile.TemporaryDirectory() as tmp:
            pfad = Path(tmp) / "quarantine.json"
            rq.save_state(state, pfad)
            geaendert = rq.reklassifiziere(path=pfad)
            self.assertEqual(["2026-12-14-x"], geaendert)
            gelesen = rq.load_state(pfad)
            self.assertEqual(bk.HEILBAR, gelesen["2026-12-14-x"]["klasse"])
            korrektur = gelesen["2026-12-14-x"]["klassen_korrigiert"]
            self.assertEqual(bk.UNHEILBAR, korrektur["war"])
            self.assertIn("seit", korrektur)
            self.assertTrue(korrektur["grund"])

    def test_reklassifizierung_ist_idempotent(self):
        state = {"2026-12-14-x": {"grund": QUELLEN_GRUND,
                                   "klasse": bk.UNHEILBAR}}
        with tempfile.TemporaryDirectory() as tmp:
            pfad = Path(tmp) / "q.json"
            rq.save_state(state, pfad)
            self.assertEqual(["2026-12-14-x"], rq.reklassifiziere(path=pfad))
            self.assertEqual([], rq.reklassifiziere(path=pfad))

    def test_unheilbar_bleibt_unheilbar(self):
        grund = "Einzigartigkeits-Gate U1–U2 nicht bestanden (gleiche Passage/Titel-Zwilling, #714)"
        state = {"2026-12-14-dublette": {"grund": grund,
                                         "klasse": bk.MENSCHLICH}}
        with tempfile.TemporaryDirectory() as tmp:
            pfad = Path(tmp) / "q.json"
            rq.save_state(state, pfad)
            self.assertEqual([], rq.reklassifiziere(path=pfad))

    def test_fund_ohne_klasse_wird_die_ssot_gezogen(self):
        """Ein reiner Fund genügt – das Feld ist keinen Ersatz für die Regel."""
        state = {"2026-12-14-y": {"grund": QUELLEN_GRUND}}
        with tempfile.TemporaryDirectory() as tmp:
            pfad = Path(tmp) / "q.json"
            rq.save_state(state, pfad)
            self.assertEqual(["2026-12-14-y"], rq.reklassifiziere(path=pfad))
            self.assertEqual(bk.HEILBAR, rq.load_state(pfad)["2026-12-14-y"]["klasse"])

    def test_sammlung_in_record_korrigiert_vor_entscheidung(self):
        """`record()` darf das Feld nicht einmal schreiben, ohne die Regel zu fragen."""
        quelle = (ROOT / "scripts" / "reserve_quarantine.py").read_text(
            encoding="utf-8")
        self.assertIn("reklassifiziere(state, state_path)", quelle)


if __name__ == "__main__":
    unittest.main()
