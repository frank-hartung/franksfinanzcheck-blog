#!/usr/bin/env python3
"""Vertragstests für die Rollenpaar-Neubewertung (WF-54C4 / #1542, 14.12.2026).

Der Vorfall: Die Wiedervorlage des Paares Kontrollpfad/Jahresplan lief am
12.12.2026 ab, während der GSC-Import vom 14.11. bis 12.12. auslag. Der
Deploy wurde am 13.12. rot, ohne dass sich an den Seiten etwas geändert
hätte. Die Heilung darf deshalb NICHT „Frist verlängern“ heißen, sondern
muss eine belegte Neubewertung sein – und sie muss dort laufen, wo sie vor
der fail-closed-Wache wirkt.

Diese Datei hält beides fest:
  W1  Der Selbsttest des Werkzeugs ist grün (und kann rot).
  W2  Die Stufe steht in BEIDEN Workflows VOR der Wache, mit Selbsttest
      davor und ohne `|| true` am Schreiber.
  W3  Der Alarm ordnet einen Fehler dieser Stufe der Rollenpaar-Klasse zu.
  W4  Die Wache selbst ist nicht abgeschwächt (unverändert fail-closed).
"""
from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
WORKFLOWS = ROOT / ".github" / "workflows"
sys.path.insert(0, str(ROOT / "scripts"))


def _job(name: str, job_key: str) -> dict:
    daten = yaml.safe_load((WORKFLOWS / name).read_text(encoding="utf-8"))
    return (daten.get("jobs") or {}).get(job_key) or {}


def _namen(job: dict) -> list[str]:
    return [str(s.get("name") or s.get("uses") or s.get("run") or "")
            for s in (job.get("steps") or [])]


def _run(job: dict, name: str) -> str:
    for s in job.get("steps") or []:
        if str(s.get("name") or "") == name:
            return str(s.get("run") or "")
    return ""


class Werkzeug(unittest.TestCase):
    def test_selftest_gruen(self) -> None:
        r = subprocess.run([sys.executable,
                            str(ROOT / "scripts" / "rollenpaar_neubewertung.py"),
                            "--selftest"],
                           cwd=str(ROOT), capture_output=True, text=True, timeout=120)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("SELBSTTEST", r.stdout)

    def test_frische_grenze_ist_die_eine_bestandskonstante(self) -> None:
        """Keine zweite Schwellen-Zahl (C19): Grenze kommt aus der Abdeckung."""
        quelle = (ROOT / "scripts" / "rollenpaar_neubewertung.py").read_text(
            encoding="utf-8")
        self.assertIn("BEOBACHTUNG_FRIST_TAGE", quelle)
        self.assertNotRegex(quelle, r"max_alter\s*=\s*\d+")

    def test_altmodus_entscheidet_nie(self) -> None:
        quelle = (ROOT / "scripts" / "rollenpaar_neubewertung.py").read_text(
            encoding="utf-8")
        self.assertIn("bm.autopilot_aktiv", quelle)
        self.assertIn("bm.entscheider", quelle)


class Verdrahtung(unittest.TestCase):
    def test_beide_workflows_haben_stufe_vor_der_wache(self) -> None:
        for datei, job_key in (("blog-health-daily.yml", "health"),
                               ("deploy.yml", "deploy")):
            with self.subTest(workflow=datei):
                job = _job(datei, job_key)
                namen = _namen(job)
                self.assertIn("Rollenpaare – Selbsttest der Neubewertung "
                              "(muss lauffähig sein)", namen, namen)
                self.assertIn("Rollenpaare – fällige Wiedervorlage belegt neu "
                              "bewerten", namen, namen)
                i_selbst = namen.index("Rollenpaare – Selbsttest der Neubewertung "
                                       "(muss lauffähig sein)")
                i_schreib = namen.index("Rollenpaare – fällige Wiedervorlage "
                                        "belegt neu bewerten")
                i_wache = namen.index("Rollenpaare – Struktur, Wiedervorlage und "
                                      "Rollenlinks (fail-closed)")
                self.assertLess(i_selbst, i_schreib,
                                "Der Selbsttest muss VOR dem Schreiber stehen")
                self.assertLess(i_schreib, i_wache,
                                "Die Neubewertung muss VOR der Wache stehen")

    def test_schreiber_verschluckt_seinen_fehler_nicht(self) -> None:
        job = _job("deploy.yml", "deploy")
        text = _run(job, "Rollenpaare – fällige Wiedervorlage belegt neu bewerten")
        self.assertIn("--anwenden", text)
        self.assertNotIn("|| true", text,
                         "Ein Schreibfehler darf nicht als Erfolg gelten")
        self.assertNotIn("continue-on-error", text)

    def test_wache_bleibt_unveraendert_fail_closed(self) -> None:
        for datei, job_key in (("blog-health-daily.yml", "health"),
                               ("deploy.yml", "deploy")):
            with self.subTest(workflow=datei):
                job = _job(datei, job_key)
                self.assertEqual(
                    _run(job, "Rollenpaare – Struktur, Wiedervorlage und "
                              "Rollenlinks (fail-closed)").strip(),
                    "python3 scripts/konsolidierung.py --rollenpaare")

    def test_alarm_routet_neubewertung_zur_rollenpaar_klasse(self) -> None:
        text = (WORKFLOWS / "alert-on-failure.yml").read_text(encoding="utf-8")
        self.assertIn("Rollenpaare – Selbsttest der Neubewertung "
                      "(muss lauffähig sein)", text)
        self.assertIn("Rollenpaare – fällige Wiedervorlage belegt neu bewerten",
                      text)
        self.assertIn("rollenpaar-wache", text)


if __name__ == "__main__":
    unittest.main()
