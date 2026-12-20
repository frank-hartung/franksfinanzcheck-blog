"""Tests für scripts/codex_oss_gate.py (reine Logik, offline)."""

from __future__ import annotations

import unittest

from scripts.codex_oss_gate import (
    kontext_aus_show,
    kontext_befunde,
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


class TestKontextAusShow(unittest.TestCase):
    def test_model_info_context_length(self):
        self.assertEqual(
            kontext_aus_show({"model_info": {"qwen3.context_length": 4096}}), 4096)

    def test_num_ctx_fallback(self):
        self.assertEqual(kontext_aus_show({"parameters": "num_ctx 65536"}), 65536)

    def test_keine_daten_kein_wert(self):
        self.assertIsNone(kontext_aus_show({}))
        self.assertIsNone(kontext_aus_show(None))

    def test_groesstes_feld_gewinnt(self):
        self.assertEqual(kontext_aus_show({"model_info": {
            "a.context_length": 2048, "b.context_length": 65536}}), 65536)


class TestKontextBefunde(unittest.TestCase):
    def test_drei_stufen(self):
        fehler, hinweise = kontext_befunde({"ollama": {"erreichbar": True,
            "kontext": {"klein": 4096, "mittel": 32768, "gut": 65536,
                        "unbekannt": None}}})
        self.assertTrue(any("klein" in f for f in fehler))
        self.assertFalse(any("mittel" in f for f in fehler))
        self.assertFalse(any("gut" in f for f in fehler))
        self.assertTrue(any("mittel" in h for h in hinweise))
        self.assertTrue(any("unbekannt" in h for h in hinweise))
        self.assertFalse(any("unbekannt" in f for f in fehler))

    def test_unerreichbarer_server_keine_befunde(self):
        fehler, hinweise = kontext_befunde(
            {"ollama": {"erreichbar": False, "kontext": {"x": 4096}}})
        self.assertEqual((fehler, hinweise), ([], []))


if __name__ == "__main__":
    unittest.main()
