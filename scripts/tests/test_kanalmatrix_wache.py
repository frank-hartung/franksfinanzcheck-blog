#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Vertragstests der Kanalmatrix-Wache.

WARUM DIESE TESTS EXISTIEREN (14.12.2026)
----------------------------------------
Die Kanalmatrix ist die Quelle der Bestands-Recherche. Ein umgezogener
Feed antwortet mit 404 und senkt still die Fundstellen-Zahl – die
anderen Kanäle tragen den Lauf weiter, niemand merkt den Verlust. Am
14.12.2026 waren zwei von neun Kanälen erledigt (Destatis, Bundesbank).
Diese Tests halten fest, dass die Wache `tot` von `gestört` unterscheidet
und dass die Konfiguration keine Feed-URL ohne Adresse zulässt.
"""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import yaml

from scripts import kanalmatrix_wache as wache

ROOT = Path(__file__).resolve().parents[2]


class KlassifizierungTest(unittest.TestCase):
    def test_erledigter_feed_ist_tot(self) -> None:
        for code in (404, 410):
            with self.subTest(code=code):
                self.assertEqual(wache.klassifiziere(code, b"")[0], "tot")

    def test_lebendiger_feed_ist_ok(self) -> None:
        self.assertEqual(wache.klassifiziere(200, b"<rss/>")[0], "ok")

    def test_transiente_fehler_sind_gestoert_nicht_tot(self) -> None:
        # Ein kurzer Netzfehler darf den Wochenlauf nicht als „Feed erledigt"
        # abstempeln – aber er darf auch nicht grün sein.
        for code in (500, 502, 503, 403, None):
            with self.subTest(code=code):
                self.assertEqual(wache.klassifiziere(code, b"")[0], "stoerung")

    def test_leere_antwort_ist_gestoert(self) -> None:
        self.assertEqual(wache.klassifiziere(200, b"   ")[0], "stoerung")


class KonfigurationTest(unittest.TestCase):
    def schreibe(self, daten: dict) -> Path:
        self._tmp = tempfile.TemporaryDirectory()
        pfad = Path(self._tmp.name) / "faktenfrische.yaml"
        pfad.write_text(yaml.safe_dump(daten, allow_unicode=True), encoding="utf-8")
        return pfad

    def tearDown(self) -> None:
        if hasattr(self, "_tmp"):
            self._tmp.cleanup()

    def test_echte_kanalmatrix_ist_lesbar_und_duplikatfrei(self) -> None:
        kanaele = wache.lese_konfiguration()
        self.assertGreaterEqual(len(kanaele), 9)
        urls = [k.url for k in kanaele]
        self.assertEqual(len(urls), len(set(urls)), "doppelte Feed-URL in der Matrix")

    def test_feed_ohne_url_ist_stoerung(self) -> None:
        pfad = self.schreibe({"themenwelten": {"x": {"rss": [{"name": "ohne"}]}}})
        with self.assertRaises(wache.Stoerung):
            wache.lese_konfiguration(pfad)

    def test_matrix_ohne_kanale_ist_stoerung(self) -> None:
        pfad = self.schreibe({"themenwelten": {}})
        with self.assertRaises(wache.Stoerung):
            wache.lese_konfiguration(pfad)

    def test_standard_kanaele_werden_mitgelesen(self) -> None:
        pfad = self.schreibe({
            "themenwelten": {"a": {"rss": [{"name": "A", "url": "https://a.example/feed"}]}},
            "standard": {"rss": [{"name": "S", "url": "https://s.example/feed"}]},
        })
        kanaele = wache.lese_konfiguration(pfad)
        self.assertEqual([(k.welt, k.name) for k in kanaele],
                         [("a", "A"), ("standard", "S")])


class HauptprogrammTest(unittest.TestCase):
    def test_selftest_gruen(self) -> None:
        self.assertEqual(wache.main(["--selftest"]), 0)


if __name__ == "__main__":  # pragma: no cover
    unittest.main(verbosity=2)
