#!/usr/bin/env python3
"""Contract tests for Piper's CLI rename in piper-tts 1.9+.

The package now exposes ``piper-tts`` as its canonical executable and keeps
``piper`` as a compatibility alias. Backend selection must survive both
installation generations without making Piper look unavailable.
"""
from __future__ import annotations

import unittest
from types import SimpleNamespace
from unittest import mock

from scripts import ff_voice_backends as backends


class PiperCliCompatibilityTest(unittest.TestCase):
    def test_prefers_canonical_executable(self):
        with mock.patch.object(backends.shutil, "which", side_effect={
            "piper-tts": "/venv/bin/piper-tts",
            "piper": "/venv/bin/piper",
        }.get):
            self.assertEqual(backends._piper_executable(), "/venv/bin/piper-tts")
            self.assertTrue(backends.piper_available())

    def test_falls_back_to_legacy_executable(self):
        with mock.patch.object(backends.shutil, "which", side_effect={
            "piper-tts": None,
            "piper": "/venv/bin/piper",
        }.get):
            self.assertEqual(backends._piper_executable(), "/venv/bin/piper")
            self.assertTrue(backends.piper_available())

    def test_synthesis_invokes_canonical_cli_and_preserves_timeout(self):
        with (
            mock.patch.object(backends, "piper_available", return_value=True),
            mock.patch.object(backends, "_piper_executable", return_value="/venv/bin/piper-tts"),
            mock.patch.object(backends.os, "makedirs"),
            mock.patch.object(backends.subprocess, "run", return_value=SimpleNamespace(returncode=0)) as run,
            mock.patch.object(backends.os.path, "exists", return_value=True),
            mock.patch.object(backends.os.path, "getsize", return_value=1024),
        ):
            self.assertTrue(backends.synth_piper("Hallo", "de.onnx", "/tmp/output.wav", timeout=8.5))

        args, kwargs = run.call_args
        self.assertEqual(args[0], [
            "/venv/bin/piper-tts", "--model", "de.onnx",
            "--output_file", "/tmp/output.wav",
        ])
        self.assertEqual(kwargs["input"], "Hallo".encode("utf-8"))
        self.assertEqual(kwargs["timeout"], 8.5)
        self.assertTrue(kwargs["capture_output"])


if __name__ == "__main__":
    unittest.main()
