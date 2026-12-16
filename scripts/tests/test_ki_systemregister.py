#!/usr/bin/env python3
"""Regressionstests: KI-Systemregister (#1028).

  · Das echte Register muss die Vollständigkeitsprüfung bestehen – sonst
    sagten die Docs etwas anderes als der Code.
  · Ein im Code implementierter Anbieter ohne Registereintrag ist ein Befund.
  · Eine „eingetroffene" Auskunft ohne Datum/Datei/Hash ist kein Nachweis.
  · Der Brief wird aus Registerwerten gefüllt, nicht aus Platzhaltern.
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

import ki_systemregister as register  # noqa: E402


def _system(id: str, anbieter: str, produkt: str, zweck: str, **extra) -> dict:
    basis = {
        "id": id, "anbieter": anbieter, "produkt": produkt, "version": "unbekannt",
        "modell": "unbekannt", "zweck": zweck, "rolle": "anbieter",
        "in_verkehr_gebracht_am": "unbekannt", "einsatz": "ja",
        "anbieterauskunft": "offen",
    }
    basis.update(extra)
    return basis


def _vollstaendig() -> dict:
    return {"version": 1, "erfasst_am": "2026-12-15", "systeme": [
        _system("groq", "Groq Cloud", "Groq API", "text", modell="openai/gpt-oss-120b"),
        _system("nvidia", "NVIDIA", "NVIDIA NIM", "text", modell="openai/gpt-oss-120b"),
        _system("cloudflare", "Cloudflare", "Workers AI", "text", modell="@cf/openai/gpt-oss-120b"),
        _system("gemini", "Google", "Gemini API", "text", modell="gemini-3-flash-preview"),
        _system("eleven", "ElevenLabs", "Multilingual v2", "ton"),
        _system("edge", "Microsoft", "Edge-Neuralstimmen", "ton"),
        _system("piper", "Piper", "lokale ONNX-Stimme", "ton"),
        _system("cover", "eigene Software", "Cover-Renderer", "bild", ki_generativ="nein"),
    ]}


class RegisterTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.pfad = Path(self.tmp.name) / "ki_systeme.yaml"

    def _schreiben(self, daten) -> None:
        import yaml  # noqa: PLC0415
        self.pfad.write_text(yaml.safe_dump(daten, sort_keys=False), encoding="utf-8")

    def test_das_echte_register_bestand(self):
        funde, kz = register.prüfen(register.REGISTER)
        self.assertEqual(funde, [], [f["text"] for f in funde])
        self.assertEqual(kz["systeme"], 9)
        self.assertEqual(kz["text_provider"], ["cloudflare", "gemini", "groq", "nvidia"])
        self.assertEqual(kz["stimmen"], ["edge", "elevenlabs", "piper"])

    def test_fehlender_implementierter_anbieter(self):
        daten = _vollstaendig()
        daten["systeme"] = [s for s in daten["systeme"] if s["id"] != "nvidia"]
        self._schreiben(daten)
        funde, _ = register.prüfen(self.pfad)
        self.assertTrue(any("nvidia" in f["text"] and "fehlt" in f["text"] for f in funde), funde)

    def test_tausch_zu_unkritischem_angebot(self):
        # Ein Eintrag, der einen Anbieter nennt, den der Code nicht mehr kennt,
        # darf nicht als Abdeckung zählen – sonst verdeckt er die Lücke.
        daten = _vollstaendig()
        daten["systeme"][0] = _system("openai", "OpenAI", "GPT-API", "text")
        self._schreiben(daten)
        funde, _ = register.prüfen(self.pfad)
        self.assertTrue(any("groq" in f["text"] for f in funde), funde)

    def test_provider_key_mit_tipfehler(self):
        daten = _vollstaendig()
        daten["systeme"][0]["provider_key"] = "groqo"
        self._schreiben(daten)
        funde, _ = register.prüfen(self.pfad)
        self.assertTrue(any("provider_key" in f["text"] for f in funde), funde)

    def test_provider_key_muss_die_gleiche_liste_teilen(self):
        # Der Schlüssel ist die Brücke zum Protokoll; ein Eintrag, der nur
        # dort auftaucht, ist kein Bestandteil der Inventur.
        daten = _vollstaendig()
        daten["systeme"][0]["provider_key"] = "groq"
        self._schreiben(daten)
        funde, _ = register.prüfen(self.pfad)
        self.assertFalse([f for f in funde if "provider_key" in f["text"]], funde)

    def test_platzhalter_und_falsche_enumeration(self):
        daten = _vollstaendig()
        daten["systeme"][0]["produkt"] = "<Produkt>"
        daten["systeme"][1]["zweck"] = "audio"
        daten["systeme"][1]["anbieterauskunft"] = "fast"
        self._schreiben(daten)
        funde, _ = register.prüfen(self.pfad)
        self.assertTrue(any("Platzhalter" in f["text"] for f in funde), funde)
        self.assertTrue(any("zweck" in f["text"] for f in funde), funde)
        self.assertTrue(any("anbieterauskunft" in f["text"] for f in funde), funde)

    def test_auskunft_ohne_nachweis(self):
        daten = _vollstaendig()
        daten["systeme"][0]["anbieterauskunft"] = "eingetroffen"
        daten["systeme"][0]["mitteilung_am"] = "2026-12-01"
        self._schreiben(daten)
        funde, _ = register.prüfen(self.pfad)
        self.assertTrue(any("ohne nachweis" in f["text"] for f in funde), funde)

    def test_nachweis_muss_hash_und_datei_traegen(self):
        daten = _vollstaendig()
        daten["systeme"][0]["anbieterauskunft"] = "bestaetigt"
        daten["systeme"][0]["mitteilung_am"] = "2026-12-01"
        daten["systeme"][0]["nachweis"] = {"datei": "docs/ki-vo-abschluss/anbieter.md",
                                           "sha256": "0" * 64}
        beleg = Path(self.tmp.name) / "docs" / "ki-vo-abschluss"
        beleg.mkdir(parents=True)
        (beleg / "anbieter.md").write_text("Schriftliche Auskunft", encoding="utf-8")
        self._schreiben(daten)
        funde, _ = register.prüfen(self.pfad)
        self.assertTrue(any("SHA-256" in f["text"] for f in funde), funde)

    def test_nachweis_ausserhalb_des_ordners(self):
        daten = _vollstaendig()
        daten["systeme"][0]["anbieterauskunft"] = "bestaetigt"
        daten["systeme"][0]["mitteilung_am"] = "2026-12-01"
        daten["systeme"][0]["nachweis"] = {"datei": "docs/anbieter.md",
                                           "sha256": "0" * 64}
        self._schreiben(daten)
        funde, _ = register.prüfen(self.pfad)
        self.assertTrue(any("unter docs/ki-vo-abschluss" in f["text"] for f in funde), funde)

    def test_modelldrift_zur_transportweg_ssot(self):
        daten = _vollstaendig()
        daten["systeme"][0]["modell"] = "gemini-2.5-pro"
        self._schreiben(daten)
        funde, _ = register.prüfen(self.pfad)
        self.assertTrue(any("Transportweg" in f["text"] for f in funde), funde)

    def test_brief_ist_aus_registerwerten_gespeist(self):
        daten = _vollstaendig()
        self._schreiben(daten)
        text = register.brief("groq", self.pfad)
        self.assertIn("Groq Cloud", text)
        self.assertIn("openai/gpt-oss-120b", text)
        self.assertIn("Art. 50 Abs. 2", text)
        self.assertNotIn("[Produkt/API", text)

    def test_brief_bei_deterministischem_renderer(self):
        daten = _vollstaendig()
        self._schreiben(daten)
        text = register.brief("cover", self.pfad)
        self.assertIn("deterministisch", text)
        self.assertIn("nicht einschlägig", text)
        self.assertNotIn("Wer ist Anbieter des KI-Systems?", text)

    def test_brief_bei_nicht_aktivem_system(self):
        daten = _vollstaendig()
        daten["systeme"][0]["einsatz"] = "nein"
        self._schreiben(daten)
        text = register.brief("groq", self.pfad)
        self.assertIn("nicht im Einsatz", text)
        self.assertNotIn("Wer ist Anbieter des KI-Systems?", text)

    def test_unbekannte_system_id(self):
        daten = _vollstaendig()
        self._schreiben(daten)
        with self.assertRaises(register.RegisterFehler):
            register.brief("gibt_es_nicht", self.pfad)

    def test_fehlende_datei(self):
        # Ein fehlendes Register ist ein Befund der Prüfung (nicht ein
        # Traceback) – und `brief` bricht laut, weil dort keine Ausgabe entsteht.
        funde, kz = register.prüfen(Path(self.tmp.name) / "gibt_es_nicht.yaml")
        self.assertTrue(funde and kz == {}, funde)
        self.assertIn("SR1", [f["regel"] for f in funde])
        with self.assertRaises(register.RegisterFehler):
            register.brief("groq", Path(self.tmp.name) / "gibt_es_nicht.yaml")


if __name__ == "__main__":
    unittest.main()
