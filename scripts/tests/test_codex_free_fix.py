#!/usr/bin/env python3
"""Offline-Tests für scripts/codex_free_fix.py (nur Standardbibliothek).

Start (aus der Repository-Wurzel):
    python3 scripts/tests/test_codex_free_fix.py
"""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import codex_free_fix as cf  # noqa: E402


class TestRedaction(unittest.TestCase):
    def test_secrets_werden_entfernt(self):
        text = "token ghp_1234567890abcdefghij und key=AIzaSy1234567890abcdef"
        out = cf.redact_secrets(text)
        self.assertNotIn("ghp_", out)
        self.assertNotIn("AIza", out)
        self.assertIn(cf.REDACTED, out)

    def test_tail_behaelt_ende(self):
        text = "\n".join(f"Zeile {i}" for i in range(500))
        tail = cf.tail_text(text, 200)
        self.assertTrue(tail.endswith("Zeile 499"))
        self.assertLessEqual(len(tail), 200)


class TestExtractJson(unittest.TestCase):
    def test_pures_json(self):
        self.assertEqual(cf.extract_json('{"a": 1}'), {"a": 1})

    def test_gefenced(self):
        self.assertEqual(cf.extract_json('```json\n{"a": 2}\n```'), {"a": 2})

    def test_prosa_drumherum(self):
        self.assertEqual(cf.extract_json('Hier ist er:\n{"a": 3}\nfertig'), {"a": 3})

    def test_ungueltig(self):
        with self.assertRaises(ValueError):
            cf.extract_json("kein json hier")


class TestValidatePath(unittest.TestCase):
    def test_erlaubt(self):
        self.assertIsNone(cf.validate_patch_path("scripts/foo.py"))
        self.assertIsNone(cf.validate_patch_path("content/posts/2026-12-01-test.md"))

    def test_abgelehnt(self):
        for path in [
            "../etc/passwd",
            "/absolut.py",
            "scripts/../hugo.toml",
            ".github/workflows/codex-free-fix.yml",
            "cloudflare/worker.js",
            "hugo.toml",
            "CLAUDE.md",
            "README.md",
            "scripts/codex_free_fix.py",
            "static/bild.jpg",
        ]:
            self.assertIsNotNone(cf.validate_patch_path(path), path)


class TestValidateResponse(unittest.TestCase):
    def _ok(self):
        return {
            "summary": "Fix tutet.",
            "root_cause": "Variable falsch geschrieben.",
            "patches": [ {**{"path": "scripts/foo.py", "old_text": "x = 1", "new_text": "x = 2", "create": False}} ],
        }

    def test_ok(self):
        self.assertEqual(cf.validate_response(self._ok()), [])

    def test_leeres_old_text_ohne_create(self):
        data = self._ok()
        data["patches"][0]["old_text"] = ""
        errors = cf.validate_response(data)
        self.assertTrue(any("create" in e for e in errors), errors)

    def test_secret_im_new_text(self):
        data = self._ok()
        data["patches"][0]["new_text"] = "KEY = 'gsk_1234567890abcdefghij'"
        errors = cf.validate_response(data)
        self.assertTrue(any("secret" in e.lower() for e in errors), errors)

    def test_zu_viele_patches(self):
        data = self._ok()
        data["patches"] = data["patches"] * (cf.MAX_PATCHES + 1)
        self.assertTrue(cf.validate_response(data))


class TestPlanApply(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_exakter_patch(self):
        (self.root / "a.py").write_text("x = 1\ny = 2\n", encoding="utf-8")
        patches = [{"path": "a.py", "old_text": "x = 1", "new_text": "x = 2"}]
        planned, errors = cf.plan_patches(self.root, patches)
        self.assertEqual(errors, [])
        cf.apply_planned(planned, dry_run=False)
        self.assertEqual((self.root / "a.py").read_text(encoding="utf-8"), "x = 2\ny = 2\n")

    def test_mehrdeutiger_patch_wird_abgelehnt(self):
        (self.root / "a.py").write_text("x = 1\nx = 1\n", encoding="utf-8")
        patches = [{"path": "a.py", "old_text": "x = 1", "new_text": "x = 2"}]
        _, errors = cf.plan_patches(self.root, patches)
        self.assertTrue(any("mehrdeutig" in e for e in errors), errors)

    def test_fehlende_stelle_wird_abgelehnt(self):
        (self.root / "a.py").write_text("x = 1\n", encoding="utf-8")
        patches = [{"path": "a.py", "old_text": "nicht da", "new_text": "x"}]
        _, errors = cf.plan_patches(self.root, patches)
        self.assertTrue(errors)

    def test_dry_run_schreibt_nicht(self):
        (self.root / "a.py").write_text("x = 1\n", encoding="utf-8")
        patches = [{"path": "a.py", "old_text": "x = 1", "new_text": "x = 9"}]
        planned, errors = cf.plan_patches(self.root, patches)
        self.assertEqual(errors, [])
        cf.apply_planned(planned, dry_run=True)
        self.assertEqual((self.root / "a.py").read_text(encoding="utf-8"), "x = 1\n")

    def test_neue_datei_nur_mit_create(self):
        ok = {"summary": "neu", "root_cause": "?" ,
              "patches": [{"path": "neu.py", "old_text": "", "new_text": "x = 1\n", "create": True}]}
        self.assertEqual(cf.validate_response(ok), [])
        planned, errors = cf.plan_patches(self.root, ok["patches"])
        self.assertEqual(errors, [])
        cf.apply_planned(planned, dry_run=False)
        self.assertEqual((self.root / "neu.py").read_text(encoding="utf-8"), "x = 1\n")


class TestContextAndVerify(unittest.TestCase):
    def test_kandidaten_und_fenster(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "scripts").mkdir()
            lines = "\n".join(f"Zeile {i}" for i in range(1, 201))
            (root / "scripts" / "demo.py").write_text(lines, encoding="utf-8")
            log = "Traceback: File \"scripts/demo.py\", line 120, in kaputt"
            found = cf.find_candidate_files(log, root, [])
            self.assertEqual(found, ["scripts/demo.py"])
            context = cf.build_file_context(root, "scripts/demo.py", log)
            self.assertIn("120:", context)
            self.assertNotIn("\n10: Zeile", context)

    def test_verify_py_compile(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "a.py").write_text("x = 1\n", encoding="utf-8")
            results = cf.run_verify(root, ["a.py"], ["py_compile"])
            self.assertEqual(results[0]["status"], "OK")

    def test_verify_unbekannter_schritt_wird_skip(self):
        with tempfile.TemporaryDirectory() as tmp:
            results = cf.run_verify(Path(tmp), [], ["rm -rf /"])
            self.assertEqual(results[0]["status"], "SKIP")


class TestProviders(unittest.TestCase):
    def test_gemini_payload_antwort(self):
        def fake_transport(url, headers, body, timeout):
            self.assertIn("x-goog-api-key", headers)
            import json
            data = json.loads(body.decode("utf-8"))
            self.assertIn("contents", data)
            return json.dumps({"candidates": [{"content": {"parts": [{"text": '{"ok": 1}'}]}}]}).encode()

        out = cf.call_llm("gemini", "KEY", "gemini-2.5-flash", "prompt", transport=fake_transport)
        self.assertEqual(out, '{"ok": 1}')

    def test_groq_payload_antwort(self):
        def fake_transport(url, headers, body, timeout):
            import json
            data = json.loads(body.decode("utf-8"))
            self.assertEqual(data["response_format"], {"type": "json_object"})
            return json.dumps({"choices": [{"message": {"content": '{"ok": 2}'}}]}).encode()

        out = cf.call_llm("groq", "KEY", "llama-3.3-70b-versatile", "prompt", transport=fake_transport)
        self.assertEqual(out, '{"ok": 2}')


if __name__ == "__main__":
    unittest.main(verbosity=2)
