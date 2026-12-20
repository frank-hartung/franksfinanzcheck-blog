"""Tests für scripts/codex_oss_gate.py (reine Logik, offline)."""

from __future__ import annotations

import unittest

from scripts.codex_oss_gate import (
    oss_provider_aus_config,
    parse_version,
    provider_auswertung,
)


class TestParseVersion(unittest.TestCase):
    def test_findet_semver(self):
        self.assertEqual(parse_version("codex-cli 0.179.0"), "0.179.0")

    def test_unbekannt_ohne_treffer(self):
        self.assertEqual(parse_version("gar keine Version"), "unbekannt")

    def test_leer_string(self):
        self.assertEqual(parse_version(""), "unbekannt")


class TestOssProviderAusConfig(unittest.TestCase):
    def test_liest_doppelte_anfuehrungszeichen(self):
        cfg = 'model = "gpt-oss:20b"\noss_provider = "ollama"\n'
        self.assertEqual(oss_provider_aus_config(cfg), "ollama")

    def test_liest_einfache_anfuehrungszeichen(self):
        self.assertEqual(oss_provider_aus_config("oss_provider = 'lmstudio'\n"),
                         "lmstudio")

    def test_ohne_schluessel_kein_wert(self):
        self.assertIsNone(oss_provider_aus_config('model = "x"\n'))

    def test_kommentar_wird_nicht_gelesen(self):
        self.assertIsNone(oss_provider_aus_config("# oss_provider = ollama\n"))


class TestProviderAuswertung(unittest.TestCase):
    def test_ollama_mit_modell_gewinnt(self):
        name, hinweise = provider_auswertung(
            {"ollama": {"erreichbar": True, "modelle": ["gpt-oss:20b"]}})
        self.assertEqual(name, "ollama")
        self.assertEqual(hinweise, [])

    def test_ohne_modell_nicht_bereit(self):
        name, hinweise = provider_auswertung(
            {"ollama": {"erreichbar": True, "modelle": []}})
        self.assertIsNone(name)
        self.assertTrue(hinweise)

    def test_lmstudio_als_zweite_wahl(self):
        name, _ = provider_auswertung({
            "ollama": {"erreichbar": False},
            "lmstudio": {"erreichbar": True, "modelle": ["openai/gpt-oss-20b"]}})
        self.assertEqual(name, "lmstudio")

    def test_nichts_erreichbar(self):
        name, _ = provider_auswertung({"ollama": {"erreichbar": False}})
        self.assertIsNone(name)


if __name__ == "__main__":
    unittest.main()
