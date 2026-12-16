"""Offline contract tests for the shared provider transports."""
from __future__ import annotations

import contextlib
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import llm_client as lc  # noqa: E402


class _Response:
    def __init__(self, body: bytes, status: int = 200,
                 headers: dict | None = None):
        self._body = body
        self.status = status
        self.headers = dict(headers or {})

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False

    def read(self, amount: int = -1):
        if amount == 1:
            return self._body[:1]
        return self._body


class SharedTransportTests(unittest.TestCase):
    def setUp(self):
        # Kontingent-Zähler in die Temporär-Attrappe: Offline-Tests sind
        # hermetisch und verbrauchen nie das echte Tagesbudget.
        self.kontingent_tmp = tempfile.mkdtemp(prefix="ki_kontingent_test_")
        self.addCleanup(shutil.rmtree, self.kontingent_tmp,
                        ignore_errors=True)
        self.env = mock.patch.dict(os.environ, {
            "GROQ_API_KEY": "groq-test-key",
            "GEMINI_API_KEY": "gemini-test-key",
            "KI_KONTINGENT_DATEI": os.path.join(self.kontingent_tmp,
                                                "groq.json"),
            "GROQ_TAGESBUDGET": "",
            "GROQ_MODEL": "",
        })
        self.env.start()
        self.addCleanup(self.env.stop)
        # Offline-Tests schreiben nie in das echte Belegprotokoll: Der
        # Protokollpfad folgt derselben Konvention wie KI_KONTINGENT_DATEI.
        # Ein Testlauf im Baum erzeugte sonst Einträge, die wie ein echter
        # Anbieterlauf aussehen (und als doppelte Zeile auffielen).
        protokoll = os.path.join(self.kontingent_tmp, "angebotsprotokoll.jsonl")
        env = mock.patch.dict(os.environ, {"KI_ANGEBOTSPROTOKOLL": protokoll})
        env.start()
        self.addCleanup(env.stop)

    def test_groq_chat_uses_the_central_endpoint_and_reasoning_flag(self):
        calls = []

        def fake_post(url, headers, payload, timeout):
            calls.append((url, headers, payload, timeout))
            return {"choices": [{"message": {"content": "Antwort"}}]}

        with mock.patch.object(lc, "_post_json", side_effect=fake_post):
            answer = lc.chat("groq", prompt="Test", attempts=1)

        self.assertEqual(answer, "Antwort")
        self.assertEqual(len(calls), 1)
        url, headers, payload, _timeout = calls[0]
        self.assertEqual(url, lc.GROQ_CHAT_URL)
        self.assertEqual(headers["Authorization"], "Bearer groq-test-key")
        self.assertFalse(payload["include_reasoning"])

    def test_gemini_key_is_never_put_in_the_url(self):
        calls = []

        def fake_post(url, headers, payload, timeout):
            calls.append((url, headers, payload, timeout))
            return {"candidates": [{"content": {"parts": [{"text": "Antwort"}]}}]}

        with mock.patch.object(lc, "_post_json", side_effect=fake_post):
            answer = lc.chat("gemini", prompt="Test", attempts=1)

        self.assertEqual(answer, "Antwort")
        url, headers, _payload, _timeout = calls[0]
        self.assertNotIn("gemini-test-key", url)
        self.assertNotIn("?key=", url)
        self.assertEqual(headers["x-goog-api-key"], "gemini-test-key")

    def test_complete_gemini_filters_thoughts_and_requires_stop(self):
        payload = {"candidates": [{"finishReason": "STOP", "content": {"parts": [
            {"text": "interne Gedanken", "thought": True}, {"text": "Fertige Antwort"},
        ]}}]}
        with mock.patch.object(lc, "_post_json", return_value=payload):
            answer = lc.chat("gemini", prompt="Test", attempts=1, require_complete=True)
        self.assertEqual(answer, "Fertige Antwort")

    def test_gemini_incomplete_filtered_or_missing_finish_is_never_returned(self):
        for reason in ("MAX_TOKENS", "SAFETY", None):
            payload = {"candidates": [{"finishReason": reason, "content": {"parts": [
                {"text": "Geheimer Teiltext, der nicht ausgegeben werden darf"},
            ]}}]}
            with self.subTest(reason=reason), mock.patch.object(lc, "_post_json", return_value=payload):
                with self.assertRaises(lc.IncompleteResponseError) as caught:
                    lc.chat("gemini", prompt="Test", attempts=1, require_complete=True,
                            raise_on_error=True, log_errors=False)
                self.assertEqual(caught.exception.reason, reason or "FEHLT")
                self.assertNotIn("Geheimer Teiltext", str(caught.exception))

    def test_openai_compatible_finish_reason_is_checked_only_on_opt_in(self):
        for reason in ("length", "content_filter", None):
            payload = {"choices": [{"finish_reason": reason, "message": {"content": "Teilantwort"}}]}
            with self.subTest(reason=reason), mock.patch.object(lc, "_post_json", return_value=payload):
                self.assertIsNone(lc.chat("groq", prompt="Test", attempts=1,
                                          require_complete=True, log_errors=False))
                self.assertEqual(lc.chat("groq", prompt="Test", attempts=1), "Teilantwort")
        payload = {"choices": [{"finish_reason": "stop", "message": {"content": "Komplett"}}]}
        with mock.patch.object(lc, "_post_json", return_value=payload):
            self.assertEqual(lc.chat("groq", prompt="Test", attempts=1,
                                     require_complete=True), "Komplett")

    def test_optional_error_logging_can_be_safely_suppressed(self):
        secret = "private-provider-detail"
        error = urllib.error.HTTPError(f"https://example.invalid/{secret}", 401, secret, None, None)
        log = io.StringIO()
        with mock.patch.object(lc, "_post_json", side_effect=error), contextlib.redirect_stderr(log):
            with self.assertRaises(urllib.error.HTTPError):
                lc.chat("gemini", prompt="Test", attempts=1, raise_on_error=True, log_errors=False)
        self.assertEqual(log.getvalue(), "")
        self.assertEqual(lc.IncompleteResponseError(secret + "\nunsafe").reason, "UNBEKANNT")
        self.assertEqual(lc.IncompleteResponseError("secret-token-no-spaces").reason, "UNBEKANNT")

    def test_gemini_key_probe_uses_header_and_returns_only_status(self):
        calls = []

        def fake_urlopen(request, timeout):
            calls.append((request, timeout))
            return _Response(b"{}", 200)

        with mock.patch.object(lc.urllib.request, "urlopen", side_effect=fake_urlopen):
            result = lc.probe_key("gemini", "gemini-probe-key", timeout=7)

        self.assertEqual(result, (200, None))
        request, timeout = calls[0]
        self.assertEqual(request.full_url, lc.GEMINI_MODELS_URL)
        self.assertNotIn("gemini-probe-key", request.full_url)
        self.assertEqual(request.get_header("X-goog-api-key"), "gemini-probe-key")
        self.assertEqual(timeout, 7)

    def test_audio_transcription_uses_central_multipart_transport(self):
        calls = []

        def fake_urlopen(request, timeout):
            calls.append((request, timeout))
            return _Response(json.dumps({"text": "Gesprochene Worte"}).encode())

        with mock.patch.object(lc.urllib.request, "urlopen", side_effect=fake_urlopen):
            answer = lc.transcribe_audio(
                b"audio-bytes", filename="../episode\r\nInjected.mp3", attempts=1)

        self.assertEqual(answer, "Gesprochene Worte")
        request, timeout = calls[0]
        self.assertEqual(request.full_url, lc.GROQ_AUDIO_TRANSCRIPTIONS_URL)
        self.assertEqual(request.get_header("Authorization"), "Bearer groq-test-key")
        body = request.data.decode("utf-8", errors="replace")
        self.assertIn('name="model"', body)
        self.assertIn("whisper-large-v3-turbo", body)
        self.assertIn('filename="episode__Injected.mp3"', body)
        self.assertNotIn("\r\nInjected.mp3", body)
        self.assertIn("audio-bytes", body)
        self.assertTrue(request.get_header("Content-type").startswith("multipart/form-data; boundary="))
        self.assertEqual(timeout, 300)


class KontingentTests(unittest.TestCase):
    """Free-Tier-Kontingent ab 14.12.2026 (Ankündigung GroqCloud):
    10/Min · 100/Tag je Modell, Whisper 30 Min/Std · 2 Std/Tag Audio –
    Budget, Minutenfenster, 429-Cooldown und automatischer Fallback."""

    MODELL = "openai/gpt-oss-120b"

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="ki_kontingent_test_")
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.env = mock.patch.dict(os.environ, {
            "GROQ_API_KEY": "groq-test-key",
            "GEMINI_API_KEY": "gemini-test-key",
            "NVIDIA_API_KEY": "nvidia-test-key",
            "KI_KONTINGENT_DATEI": os.path.join(self.tmp, "groq.json"),
            "GROQ_TAGESBUDGET": "",
            "GROQ_MODEL": "",
        })
        self.env.start()
        self.addCleanup(self.env.stop)
        protokoll = os.path.join(self.tmp, "angebotsprotokoll.jsonl")
        env = mock.patch.dict(os.environ, {"KI_ANGEBOTSPROTOKOLL": protokoll})
        env.start()
        self.addCleanup(env.stop)
        self.kk = lc.ki_kontingent
        self.assertIsNotNone(self.kk, "Kontingent-SSOT muss geladen sein")

    def test_attrappen_verbrauchen_kein_kontingent(self):
        def fake_post(url, headers, payload, timeout):
            return {"choices": [{"message": {"content": "Antwort"}}]}

        with mock.patch.object(lc, "_post_json", side_effect=fake_post):
            for _ in range(3):
                self.assertEqual(lc.chat("groq", prompt="T", attempts=1),
                                 "Antwort")
        # Gezählt wird unter der Mock-Grenze: Attrappen lassen keine Spur.
        self.assertFalse(os.path.exists(os.path.join(self.tmp, "groq.json")))

    def test_leeres_tagesbudget_fallt_auf_die_kette_ab(self):
        daten = self.kk._leer()
        daten["modelle"][self.MODELL] = {
            "anfragen": self.kk.tagesbudget(), "fenster": []}
        self.kk._speichern(daten)

        aufgefangen = []

        def fake_post(url, headers, payload, timeout):
            aufgefangen.append(url)
            return {"choices": [{"message": {"content": "NVIDIA-Antwort"}}],
                    "candidates": [{"content": {
                        "parts": [{"text": "Gemini-Antwort"}]}}]}

        with mock.patch.object(lc, "_post_json", side_effect=fake_post):
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertIsNone(lc.chat("groq", prompt="T", attempts=1))
                text, anbieter = lc.chat_kette(
                    ["groq", "nvidia", "gemini"], prompt="T")
        self.assertEqual((text, anbieter), ("NVIDIA-Antwort", "nvidia"))
        # Kein HTTP gegen ein leeres Kontingent – die Kette rückt nach.
        self.assertTrue(all(u != lc.GROQ_CHAT_URL for u in aufgefangen))

    def test_429_setzt_cooldown_und_keinen_blind_retry(self):
        aufrufe = []

        def fake_post(url, headers, payload, timeout):
            aufrufe.append(url)
            raise urllib.error.HTTPError(
                url, 429, "Too Many Requests", {"Retry-After": "7"}, None)

        with mock.patch.object(lc, "_post_json", side_effect=fake_post):
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertIsNone(lc.chat("groq", prompt="T", attempts=3))
        # Genau EIN Versuch: 429 wird nicht blind retryt.
        self.assertEqual(aufrufe, [lc.GROQ_CHAT_URL])

        frei, grund = self.kk.chat_erlaubt(self.MODELL)
        self.assertFalse(frei)
        self.assertIn("Cooldown", grund)

        with mock.patch.object(lc, "_post_json",
                               side_effect=fake_post) as post:
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertIsNone(lc.chat("groq", prompt="T", attempts=1))
        post.assert_not_called()  # Cooldown hält den zweiten Anlauf zurück

    def test_minute_warten_prueft_das_fenster_ohne_zu_schlafen(self):
        daten = self.kk._leer()
        daten["modelle"][self.MODELL] = {
            "anfragen": 0,
            "fenster": [lc.time.time() - 5.0
                        for _ in range(self.kk.GROQ_RPM)]}
        self.kk._speichern(daten)
        self.assertFalse(self.kk.minute_warten(self.MODELL, max_sekunden=0))
        # Fenster ist je Modell getrennt (Whisper zählt separat).
        self.assertTrue(
            self.kk.minute_warten("whisper-large-v3-turbo", max_sekunden=0))
        daten["modelle"][self.MODELL]["fenster"] = \
            daten["modelle"][self.MODELL]["fenster"][:-1]
        self.kk._speichern(daten)
        self.assertTrue(self.kk.minute_warten(self.MODELL, max_sekunden=0))

    def test_audio_budget_30_min_pro_stunde(self):
        aufrufe = []

        def fake_urlopen(request, timeout):
            aufrufe.append(request)
            return _Response(json.dumps({"text": "Gesprochen"}).encode())

        with mock.patch.object(lc.urllib.request, "urlopen",
                               side_effect=fake_urlopen):
            text = lc.transcribe_audio(b"audio", attempts=1,
                                       dauer_sekunden=29 * 60)
            self.assertEqual(text, "Gesprochen")
            with contextlib.redirect_stderr(io.StringIO()):
                zweit = lc.transcribe_audio(b"audio", attempts=1,
                                            dauer_sekunden=2 * 60)
        # 29 + 2 > 30 Min/Std → abgelehnt, ohne den Anbieter zu fragen.
        self.assertIsNone(zweit)
        self.assertEqual(len(aufrufe), 1)
        frei, _grund = self.kk.audio_erlaubt(60)
        self.assertTrue(frei)  # 29 Min verbraucht, 1 Min Reststunde

    def test_audio_budget_2_stunden_pro_tag(self):
        daten = self.kk._leer()
        daten["audio"] = {"tag_sekunden": 7200.0, "fenster": []}
        self.kk._speichern(daten)
        with mock.patch.object(lc.urllib.request, "urlopen") as urlopen:
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertIsNone(lc.transcribe_audio(b"audio", attempts=1,
                                                      dauer_sekunden=60))
        urlopen.assert_not_called()

    def test_live_header_als_beobachtung_ohne_erzwang(self):
        self.kk.merke_antwort_header("groq", {
            "X-RateLimit-Limit-Requests": "100",
            "x-ratelimit-remaining-requests": "5",
            "retry-after": "2",
            "set-cookie": "SESSION=heimlich",
        })
        kopf = self.kk._laden()["beobachtet"]["groq"]["header"]
        self.assertEqual(kopf.get("x-ratelimit-limit-requests"), "100")
        self.assertEqual(kopf.get("retry-after"), "2")
        self.assertNotIn("set-cookie", kopf)
        # Beobachtung erzwingt nichts: Budget bleibt offen.
        frei, _grund = self.kk.chat_erlaubt(self.MODELL)
        self.assertTrue(frei)
        hinweise = self.kk.beobachtung_hinweise()
        self.assertTrue(any("übrig" in h for h in hinweise))
        self.assertFalse(any("steht aus" in h for h in hinweise))
        # Drift-Meldung: 1.000/Tag gemeldet, SSOT rechnet mit 100 ab 14.12.
        self.kk.merke_antwort_header(
            "groq", {"x-ratelimit-limit-requests": "1000"})
        self.assertTrue(any("steht aus" in h
                            for h in self.kk.beobachtung_hinweise()))

    def test_whisper_antworten_fließen_in_die_beobachtung(self):
        def fake_urlopen(request, timeout):
            return _Response(json.dumps({"text": "Gesprochen"}).encode(),
                             headers={"x-ratelimit-limit-requests": "100",
                                      "x-ratelimit-remaining-requests": "99"})

        with mock.patch.object(lc.urllib.request, "urlopen",
                               side_effect=fake_urlopen):
            self.assertEqual(
                lc.transcribe_audio(b"audio", attempts=1, dauer_sekunden=30),
                "Gesprochen")
        kopf = self.kk._laden()["beobachtet"]["groq"]["header"]
        self.assertEqual(kopf.get("x-ratelimit-remaining-requests"), "99")

    def test_unbekannte_dauer_wird_konservativ_geschaetzt(self):
        self.assertEqual(self.kk.audio_schaetzen(16_000), 2.0)
        self.assertEqual(self.kk.audio_schaetzen(16_000, 42.0), 42.0)
        # 24 MB ohne Dauerangabe ≈ 50 Min (64 kbit/s) → über der
        # Stundenquote → lieber ablehnen, als das Limit zu sprengen.
        with mock.patch.object(lc.urllib.request, "urlopen") as urlopen:
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertIsNone(lc.transcribe_audio(
                    b"x" * (24 * 1_000_000), attempts=1))
        urlopen.assert_not_called()


if __name__ == "__main__":
    unittest.main()
