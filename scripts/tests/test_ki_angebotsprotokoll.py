#!/usr/bin/env python3
"""Regressionstests: KI-Angebotsprotokoll (#1028).

Zwei Ebenen:

  · Struktur: Ein Eintrag muss vollständig, privat (nur Hashes/Längen),
    zulässig in Anbieter und Zweck und eindeutig sein.
  · Verdrahtung: `llm_client.chat()` muss nach einem realen Transport einen
    Eintrag schreiben – und nach einem Test-Mock keinen. Genau diese
    Grenze trennt „Nachweis" von „Protokoll voller Attrappen".

Kein Test trifft das Netz: `urllib.request.urlopen` wird durch eine kleine
Fassade ersetzt, die den echten `_post_json`-Pfad durchläuft. Die Tests
behaupten keinen Anbieterlauf und keinen Ausgang.
"""
from __future__ import annotations

import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import ki_angebotsprotokoll as proto  # noqa: E402
import llm_client  # noqa: E402

groq_key = "test-schluessel-nicht-ausgeben"


class _FakeResponse:
    def __init__(self, payload: dict):
        self._payload = payload
        self.headers: dict = {}

    def read(self) -> bytes:
        return json.dumps(self._payload).encode("utf-8")

    def __enter__(self) -> "_FakeResponse":
        return self

    def __exit__(self, *args) -> bool:
        return False


def _chat_payload(text: str) -> dict:
    return {"choices": [{"message": {"content": text}, "finish_reason": "stop"}]}


class ProtokollStrukturTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.pfad = Path(self.tmp.name) / "protokoll.jsonl"

    def _eintrag(self, **ueber):
        basis = {
            "ts_utc": "2026-12-15T12:00:00Z", "zweck": "text", "aufrufer": "claude_writer",
            "provider": "groq", "modell": "openai/gpt-oss-120b",
            "prompt_sha256": proto._sha("prompt"), "prompt_zeichen": 7,
            "antwort_sha256": proto._sha("antwort"), "antwort_zeichen": 7, "dauer_ms": 1200,
        }
        basis.update(ueber)
        self.pfad.write_text(json.dumps(basis, ensure_ascii=False) + "\n", encoding="utf-8")

    def test_gueltiger_eintrag_meldet_keinen_befund(self):
        self._eintrag()
        funde, kz = proto.pruefe(self.pfad)
        self.assertEqual(funde, [])
        self.assertEqual(kz["eintraege"], 1)
        self.assertEqual(kz["nach_provider"], {"groq": 1})
        self.assertEqual(kz["nach_zweck"], {"text": 1})

    def test_rohtext_wird_beanstandet(self):
        # Der Nachweis darf Inhalte nicht duplizieren – ein Feld „antwort"
        # oder „prompt" ist ein Datenschutz- und Wahrheitsproblem zugleich.
        self._eintrag(antwort="Der vollständige Artikel steht hier.")
        funde, _ = proto.pruefe(self.pfad)
        self.assertTrue(any("unbekannte Felder" in f["text"] for f in funde))

    def test_unbekannter_anbieter_und_zweck(self):
        self._eintrag(provider="openai-web", zweck="kurz")
        funde, _ = proto.pruefe(self.pfad)
        self.assertTrue(any("kein bekannter Anbieter" in f["text"] for f in funde))
        self.assertTrue(any("zweck" in f["text"] for f in funde))

    def test_doppelter_eintrag(self):
        self._eintrag()
        self.pfad.write_text(self.pfad.read_text() + self.pfad.read_text(), encoding="utf-8")
        funde, _ = proto.pruefe(self.pfad)
        self.assertTrue(any("doppelter Eintrag" in f["text"] for f in funde))

    def test_zeitstempel_muss_utc_sein(self):
        self._eintrag(ts_utc="2026-12-15T12:00:00")
        funde, _ = proto.pruefe(self.pfad)
        self.assertTrue(any("nicht als UTC" in f["text"] for f in funde))

    def test_sha_feld_ohne_64_hexzeichen(self):
        self._eintrag(prompt_sha256="abc123")
        funde, _ = proto.pruefe(self.pfad)
        self.assertTrue(any("kein SHA-256" in f["text"] for f in funde))

    def test_fehlende_datei_ist_kein_befund(self):
        # Noch keine Aufzeichnung ist kein Verstoß – aber kein Nachweis.
        funde, kz = proto.pruefe(Path(self.tmp.name) / "gibt_es_nicht.jsonl")
        self.assertEqual(funde, [])
        self.assertFalse(kz["vorhanden"])

    def test_anbieter_muss_im_register_stehen(self):
        # Ein Lauf über einen Anbieter, den das Inventar nicht kennt, ist keine
        # vollständige Inventur – er fällt sonst nirgends auf.
        self._eintrag(provider="piper", modell="de_DE-thorsten-high")
        with mock.patch.object(proto, "_register_provider", lambda: {"groq"}):
            funde, _ = proto.pruefe(self.pfad)
        self.assertTrue(any("steht nicht im Systemregister" in f["text"] for f in funde), funde)

    def test_roundtrip_protokolliere(self):
        ok = proto.protokolliere("text", "groq", "openai/gpt-oss-120b",
                                 "ein prompt", "eine antwort", pfad=self.pfad)
        self.assertTrue(ok)
        eintrag = proto.eintraege(self.pfad)[0]
        self.assertEqual(eintrag["prompt_sha256"], proto._sha("ein prompt"))
        self.assertEqual(eintrag["antwort_sha256"], proto._sha("eine antwort"))
        self.assertNotIn("ein prompt", self.pfad.read_text(encoding="utf-8"))

    def test_umleitung_wirkt_auch_nach_dem_import(self):
        # 24.12.2026: Der Pfad wurde nur beim Import gelesen. Lud ein anderes
        # Testmodul `proto` zuerst, schrieben alle folgenden in den echten Beleg.
        umgelenkt = Path(self.tmp.name) / "umgelenkt.jsonl"
        vorher = proto.PROTOKOLL.read_bytes()
        with mock.patch.dict(os.environ, {"KI_ANGEBOTSPROTOKOLL": str(umgelenkt)}):
            proto.protokolliere(zweck="text", provider="groq", modell="m",
                                prompt="p", antwort="a")
            self.assertEqual(len(proto.eintraege()), 1)
            self.assertEqual(proto.pruefe()[0], [])
        self.assertEqual(len(proto.eintraege(umgelenkt)), 1)
        self.assertEqual(proto.PROTOKOLL.read_bytes(), vorher)

    def test_bytes_eingabe_wird_gehasht(self):
        # Transkription: die Eingabe sind Audiodaten, kein Text.
        ok = proto.protokolliere("transkription", "groq", "whisper-large-v3-turbo",
                                 b"\x00\x01\x02", "transkript", pfad=self.pfad)
        self.assertTrue(ok)
        eintrag = proto.eintraege(self.pfad)[0]
        self.assertEqual(eintrag["prompt_sha256"],
                         proto.hashlib.sha256(b"\x00\x01\x02").hexdigest())
        self.assertEqual(eintrag["prompt_zeichen"], 3)


class SnapshotTest(unittest.TestCase):
    """Ein Archiv darf keinen ungeklärten Stand als Beleg sichern."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.pfad = Path(self.tmp.name) / "protokoll.jsonl"
        self.pfad.write_text(
            json.dumps({"ts_utc": "2026-12-15T12:00:00Z", "zweck": "text",
                        "aufrufer": "claude_writer", "provider": "groq",
                        "modell": "openai/gpt-oss-120b",
                        "prompt_sha256": proto._sha("p"), "prompt_zeichen": 1,
                        "antwort_sha256": proto._sha("a"), "antwort_zeichen": 1,
                        "dauer_ms": 10}) + "\n", encoding="utf-8")

    def test_gueltiges_protokoll_wird_kopiert(self):
        ziel = Path(self.tmp.name) / "archiv" / "lauf.jsonl"
        out = io.StringIO()
        with redirect_stdout(out):
            code = proto.snapshot(self.pfad, ziel)
        self.assertEqual(code, 0)
        self.assertEqual(ziel.read_bytes(), self.pfad.read_bytes())
        self.assertIn(proto.hashlib.sha256(self.pfad.read_bytes()).hexdigest(), out.getvalue())

    def test_beleg_wird_nicht_ueberschrieben(self):
        ziel = Path(self.tmp.name) / "archiv.jsonl"
        ziel.write_text("alt", encoding="utf-8")
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            self.assertEqual(proto.snapshot(self.pfad, ziel), 1)
        self.assertEqual(ziel.read_text(encoding="utf-8"), "alt")

    def test_beleg_bei_befund_wird_nicht_erstellt(self):
        eintrag = json.loads(self.pfad.read_text(encoding="utf-8"))
        eintrag["antwort"] = "roher Text statt Hash"
        self.pfad.write_text(json.dumps(eintrag) + "\n", encoding="utf-8")
        ziel = Path(self.tmp.name) / "archiv.jsonl"
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            self.assertEqual(proto.snapshot(self.pfad, ziel), 1)
        self.assertFalse(ziel.exists())

    def test_ohne_protokoll_kein_beleg(self):
        ziel = Path(self.tmp.name) / "archiv.jsonl"
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            self.assertEqual(proto.snapshot(Path(self.tmp.name) / "gibt_es_nicht.jsonl",
                                            ziel), 1)
        self.assertFalse(ziel.exists())


class VerdrahtungTest(unittest.TestCase):
    """End-to-End über den echten Transport, ohne Netz."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.pfad = Path(self.tmp.name) / "protokoll.jsonl"
        self.env = mock.patch.dict(os.environ, {"GROQ_API_KEY": groq_key})
        self.env.start()
        self.addCleanup(self.env.stop)
        # Kein Kontingent-Zustand wird angefasst: der Test fragt keine
        # Tagesbudgets und soll das Repository nicht verändern.
        self.kontingent = mock.patch.object(llm_client, "ki_kontingent", None)
        self.kontingent.start()
        self.addCleanup(self.kontingent.stop)
        self.proto_patch = mock.patch.object(proto, "PROTOKOLL", self.pfad)
        self.proto_patch.start()
        self.addCleanup(self.proto_patch.stop)
        self.urlopen = mock.patch.object(llm_client.urllib.request, "urlopen")
        self.fake_urlopen = self.urlopen.start()
        self.addCleanup(self.urlopen.stop)

    def _antwort(self, text: str = "Eine geprüfte Antwort.") -> None:
        self.fake_urlopen.return_value = _FakeResponse(_chat_payload(text))

    def test_chat_schreibt_eintrag(self):
        self._antwort()
        with redirect_stdout(io.StringIO()):
            text = llm_client.chat("groq", prompt="Wie prüfe ich meinen Stromtarif?")
        self.assertEqual(text, "Eine geprüfte Antwort.")
        eintrag = proto.eintraege(self.pfad)
        self.assertEqual(len(eintrag), 1)
        eintrag = eintrag[0]
        self.assertEqual(eintrag["provider"], "groq")
        self.assertEqual(eintrag["modell"], "openai/gpt-oss-120b")
        self.assertEqual(eintrag["prompt_sha256"],
                         proto._sha("Wie prüfe ich meinen Stromtarif?"))
        self.assertEqual(eintrag["antwort_sha256"], proto._sha("Eine geprüfte Antwort."))
        self.assertEqual(eintrag["zweck"], "text")
        self.assertNotEqual(eintrag["aufrufer"], "unbekannt")
        self.assertNotIn("Wie prüfe ich meinen Stromtarif?", self.pfad.read_text(encoding="utf-8"))

    def test_zweck_wird_uebernommen(self):
        self._antwort("x")
        with redirect_stdout(io.StringIO()):
            llm_client.chat("groq", prompt="x", zweck="assistent")
        self.assertEqual(proto.eintraege(self.pfad)[0]["zweck"], "assistent")

    def test_mock_zaehlt_nicht(self):
        # Attrappe ersetzt _post_json -> kein Anbieter, kein Eintrag.
        self._antwort()
        with mock.patch.object(llm_client, "_post_json", lambda *a, **k: _chat_payload("Mock")):
            with redirect_stdout(io.StringIO()):
                self.assertEqual(llm_client.chat("groq", prompt="x"), "Mock")
        self.assertEqual(proto.eintraege(self.pfad), [])

    def test_transkription_protokolliert_audiodaten(self):
        payload = {"text": "So funktioniert der Winter-Check."}
        self.fake_urlopen.return_value = _FakeResponse(payload)
        with redirect_stdout(io.StringIO()):
            ergebnis = llm_client.transcribe_audio(b"\xff\xfb\x01\x02", filename="a.mp3")
        self.assertEqual(ergebnis, "So funktioniert der Winter-Check.")
        eintrag = proto.eintraege(self.pfad)
        self.assertEqual(len(eintrag), 1)
        self.assertEqual(eintrag[0]["zweck"], "transkription")
        self.assertEqual(eintrag[0]["provider"], "groq")
        self.assertEqual(eintrag[0]["prompt_sha256"],
                         proto.hashlib.sha256(b"\xff\xfb\x01\x02").hexdigest())
        self.assertEqual(eintrag[0]["prompt_zeichen"], 4)


class TonMarkierungTest(unittest.TestCase):
    """Die Tonspur tritt ebenfalls in das Protokoll ein – nicht nur der Text."""

    def test_setze_tonmarkierung_protokolliert_ton(self):
        import ff_voice_audio as fa  # noqa: PLC0415
        with tempfile.TemporaryDirectory() as tmp:
            pfad = Path(tmp) / "beitrag.mp3"
            pfad.write_bytes(b"ID3\x04\x00\x00\x00\x00\x00\x00")
            protokoll = Path(tmp) / "protokoll.jsonl"
            with mock.patch.object(proto, "PROTOKOLL", protokoll):
                ergebnis = fa.setze_tonmarkierung(str(pfad), "piper",
                                                  text="Ein Winter-Check-Satz.",
                                                  modell="de_DE-thorsten-high")
            self.assertEqual(ergebnis, "ergaenzt")
            eintrag = proto.eintraege(protokoll)
            self.assertEqual(len(eintrag), 1)
            self.assertEqual(eintrag[0]["zweck"], "ton")
            self.assertEqual(eintrag[0]["provider"], "piper")
            self.assertEqual(eintrag[0]["modell"], "de_DE-thorsten-high")
            self.assertEqual(eintrag[0]["prompt_sha256"], proto._sha("Ein Winter-Check-Satz."))
            # Der Marker wird in die Datei geschrieben: gezählt wird das
            # Ergebnis auf der Platte, nicht der Rohkopf.
            self.assertEqual(eintrag[0]["antwort_zeichen"], pfad.stat().st_size)

    def test_ohne_text_bleibt_es_bei_der_markierung(self):
        import ff_voice_audio as fa  # noqa: PLC0415
        with tempfile.TemporaryDirectory() as tmp:
            pfad = Path(tmp) / "beitrag.mp3"
            pfad.write_bytes(b"ID3\x04\x00\x00\x00\x00\x00\x00")
            protokoll = Path(tmp) / "protokoll.jsonl"
            with mock.patch.object(proto, "PROTOKOLL", protokoll):
                fa.setze_tonmarkierung(str(pfad), "piper")
            self.assertFalse(protokoll.exists())


if __name__ == "__main__":
    unittest.main()
