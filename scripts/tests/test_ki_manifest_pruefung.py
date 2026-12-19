#!/usr/bin/env python3
"""Regressionstests: Gegenprobe zum Belegmanifest (§5.2).

Geprüft werden die mechanischen Bindungen – nie die inhaltliche Wahrheit der
Nachweise. Jede Invariante bekommt einen eigenen Test, damit ein Rückfall
(„Hash wird nicht mehr verglichen") auffällt.
"""
from __future__ import annotations

import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import ki_manifest_pruefung as mp  # noqa: E402
from ki_frist_freigabe import buendel_sha256  # noqa: E402


def _manifest(bundle_hash: str = "", live: str = "2026-12-15T12:00:00Z",
              freigabe: str = "2026-12-15T13:00:00Z") -> dict:
    return {
        "frist_id": "ki-vo-kennzeichnung-bestand",
        "systeme": [{
            "name": "Groq API", "version": "unbekannt", "anbieter": "Groq Cloud",
            "rolle": "anbieter", "inverkehrgebracht_am": "unbekannt",
            "nachweis": {"datei": "anbieter.md", "sha256": "0" * 64},
        }],
        "bildinventar": {"datei": "bilder.md", "sha256": "0" * 64},
        "registerpruefung": {"datei": "register.md", "sha256": "0" * 64},
        "deploy": {"run_id": 1, "deployment_id": 1, "head_sha": "a" * 40},
        "live_abnahme": {
            "zeitpunkt": live, "pruefer": "Name",
            "url": "https://franksfinanzcheck.de/",
            "kanaele": ["seite", "feed", "tonspur", "bild", "pinterest"],
            "nachweis": {"datei": "live.md", "sha256": "0" * 64},
        },
        "betreiberfreigabe": {
            "zeitpunkt": freigabe, "name": "Name",
            "github_login": "frank-hartung", "buendel_sha256": bundle_hash,
            "nachweis": {"datei": "freigabe.md", "sha256": "0" * 64},
        },
    }


class _Fixture:
    def __init__(self, basis: Path):
        self.basis = basis
        for name in ("anbieter.md", "bilder.md", "register.md",
                     "live.md", "freigabe.md"):
            (self.basis / name).write_text(name, encoding="utf-8")
        self.pfad = self.basis / "abschluss.json"

    def schreiben(self, daten: dict) -> Path:
        self.pfad.write_text(json.dumps(daten, ensure_ascii=False), encoding="utf-8")
        return self.pfad


class ManifestTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.fix = _Fixture(Path(self.tmp.name))

    def _konsistent(self, daten: dict) -> list:
        for nachweis in (daten["systeme"][0]["nachweis"],
                         daten["bildinventar"], daten["registerpruefung"],
                         daten["live_abnahme"]["nachweis"],
                         daten["betreiberfreigabe"]["nachweis"]):
            nachweis["sha256"] = hashlib.sha256(
                (self.fix.basis / nachweis["datei"]).read_bytes()).hexdigest()
        daten["betreiberfreigabe"]["buendel_sha256"] = buendel_sha256(daten)
        return mp.pruefen(self.fix.schreiben(daten), self.fix.basis)[0]

    def test_konsistentes_manifest_ist_gruen(self):
        self.assertEqual([z for z in self._konsistent(_manifest()) if not z.ok], [])

    def test_falscher_hash_wird_erkannt(self):
        daten = _manifest()
        daten["systeme"][0]["nachweis"]["sha256"] = "f" * 64
        daten["betreiberfreigabe"]["buendel_sha256"] = buendel_sha256(daten)
        zeilen = mp.pruefen(self.fix.schreiben(daten), self.fix.basis)[0]
        self.assertTrue(any(z.code == "systeme" and not z.ok for z in zeilen))

    def test_fehlende_datei_wird_erkannt(self):
        daten = _manifest()
        (self.fix.basis / "bilder.md").unlink()
        zeilen = mp.pruefen(self.fix.schreiben(daten), self.fix.basis)[0]
        self.assertTrue(any(z.code == "bildinventar" and not z.ok for z in zeilen))

    def test_groessengrenze_wird_prueft(self):
        daten = _manifest()
        (self.fix.basis / "bilder.md").write_bytes(b"x" * (mp.MAX_BELEG_BYTES + 1))
        daten["bildinventar"]["sha256"] = hashlib.sha256(
            (self.fix.basis / "bilder.md").read_bytes()).hexdigest()
        zeilen = mp.pruefen(self.fix.schreiben(daten), self.fix.basis)[0]
        self.assertTrue(any(z.code == "bildinventar" and not z.ok for z in zeilen))

    def test_zeitstempel_muss_utc_sein(self):
        daten = _manifest()
        daten["live_abnahme"]["zeitpunkt"] = "2026-12-15 12:00:00"
        daten["betreiberfreigabe"]["buendel_sha256"] = buendel_sha256(daten)
        zeilen = mp.pruefen(self.fix.schreiben(daten), self.fix.basis)[0]
        self.assertTrue(any(z.code == "live" and not z.ok for z in zeilen))

    def test_reihenfolge_wird_erkannt(self):
        daten = _manifest(live="2026-12-15T14:00:00Z",
                          freigabe="2026-12-15T13:00:00Z")
        zeilen = self._konsistent(daten)
        self.assertTrue(any(z.code == "reihenfolge" and not z.ok for z in zeilen))

    def test_fremder_github_login_wird_erkannt(self):
        daten = _manifest()
        daten["betreiberfreigabe"]["github_login"] = "fremd"
        zeilen = self._konsistent(daten)
        self.assertTrue(any(z.code == "freigabe" and not z.ok for z in zeilen))

    def test_fehlende_freigabe_wird_erkannt(self):
        daten = _manifest()
        daten["betreiberfreigabe"] = None
        zeilen = mp.pruefen(self.fix.schreiben(daten), self.fix.basis)[0]
        self.assertTrue(any(z.code == "freigabe" and not z.ok for z in zeilen))

    def test_fehlerhafte_rolle_wird_erkannt(self):
        daten = _manifest()
        daten["systeme"][0]["rolle"] = "nutzer"
        zeilen = mp.pruefen(self.fix.schreiben(daten), self.fix.basis)[0]
        self.assertTrue(any(z.code == "systeme" and not z.ok for z in zeilen))

    def test_fehlendes_manifest_ist_werkzeugfehler(self):
        zeilen, daten = mp.pruefen(self.fix.basis / "gibt_es_nicht.json",
                                   self.fix.basis)
        self.assertIsNone(daten)
        self.assertFalse(zeilen[0].ok)


if __name__ == "__main__":
    unittest.main()
