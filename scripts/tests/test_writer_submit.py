#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Writer-Submit (Phase 2, #1748): der PR-Schreibweg muss hermetisch halten.

Drei Ebenen: Slug-/Branch-Vertrag direkt, der hermetische Selbsttest des
Moduls (lokales Bare-Remote + gh-Stub, echter Git-Verlauf ohne Netzwerk)
und die Fail-Closed-Probe (ohne Token kein Submit-Versuch).
"""
import os
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import writer_submit  # noqa: E402


class SubmitVertragsTests(unittest.TestCase):
    def test_slug_und_branchname(self):
        self.assertEqual(writer_submit.sanitize("Kennzahlen Radar!"),
                         "kennzahlen-radar")
        self.assertEqual(writer_submit.sanitize("  --X--  "), "x")
        self.assertEqual(
            writer_submit.branch_name("Content Engine v2", "12345"),
            "automation/content-engine-v2-12345")

    def test_hermetischer_selbsttest(self):
        proc = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "writer_submit.py"),
             "--selftest"],
            capture_output=True, text=True, timeout=300)
        self.assertEqual(proc.returncode, 0, proc.stderr or proc.stdout)
        self.assertIn("8 Proben grün", proc.stdout)

    def test_fail_closed_ohne_token(self):
        env = dict(os.environ)
        env.pop("GH_TOKEN", None)
        env.pop("GITHUB_TOKEN", None)
        proc = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "writer_submit.py"),
             "--workflow", "x", "--title", "t"],
            cwd=ROOT, env=env, capture_output=True, text=True, timeout=60)
        self.assertEqual(proc.returncode, 4)
        self.assertIn("fail-closed", proc.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
