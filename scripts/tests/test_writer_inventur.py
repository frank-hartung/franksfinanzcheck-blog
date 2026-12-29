#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Writer-Inventur muss dem Bestand folgen (28.12.2026, #1748).

Die Inventur ist die Messgrundlage der Writer-Migration. Driftet sie,
plant Phase 2 gegen einen Bestand, den es nicht gibt. Diese Tests
halten drei Dinge fest:
  * der Selbsttest des Werkzeugs ist grün (Klassifikation in beide
    Richtungen geprüft),
  * `docs/WRITER-INVENTUR.md` ist exakt der erzeugte Stand (`--check`),
  * der Bestand bleibt plausibel vollständig (109 Workflows, ein
    relevanter Teil davon Schreiber) – eine leere Menge misst nichts.
"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from scripts import writer_inventur as wi  # noqa: E402


class WriterInventurTests(unittest.TestCase):
    def test_selftest_gruen(self):
        self.assertEqual(0, wi.selbsttest())

    def test_bestand_ist_aktuell(self):
        self.assertEqual(0, wi.main(["--check"]))

    def test_bestand_ist_vollstaendig(self):
        daten = wi.inventur()
        self.assertGreaterEqual(len(daten), 100,
                                "Inventur misst zu wenig – Bestand oder Scan defekt")
        schreiber = [d for d in daten if d["schreibt"]]
        self.assertGreaterEqual(len(schreiber), 60,
                                "Zu wenige Schreiber erkannt – Rechte-Scan defekt?")
        contents = [d for d in schreiber if "contents" in d["rechte"]]
        self.assertGreaterEqual(
            len(contents), 60,
            f"nur {len(contents)} contents:write-Schreiber – "
            "der #1748-Umfang wäre falsch gemessen")

    def test_jeder_bestandssatz_hat_eine_klasse(self):
        for d in wi.inventur():
            with self.subTest(datei=d["datei"]):
                self.assertTrue(d["klasse"])


if __name__ == "__main__":
    unittest.main()
