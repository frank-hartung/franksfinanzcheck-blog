#!/usr/bin/env python3
"""Tests für das Sofortschließen nach grünem Deploy (#1503, Option B).

Vertrag (drei Seiten, alle hier eingefroren):

  1. BEWEIS   – Geschlossen wird nur mit dem vollständigen Siegel-Beweis
                DIESES Laufs (Siegel success + Artefakt + Pages success).
                Ein verdrängter Lauf (Pages skipped, Klasse #218) oder ein
                rotes Siegel schließt nie (fail-closed, Lehre aus #809).
  2. KORREKTUR– Der Historien-Befund `deploy-blockade` (letzter
                ABGESCHLOSSENER Lauf) wird nur bei grünem Siegel verworfen,
                weil der heilende Lauf bei der Messung noch läuft. Die
                frische HTTP-Messung `live-site` und alle übrigen Triage-
                Befunde bleiben stehen.
  3. NETZ     – Der stündliche Ausfall-Takt des Bot-Watchdogs bleibt
                bestehen (Option A als Sicherheitsnetz); der neue Job
                steht in deploy.yml NACH `release-seal` und läuft nur bei
                grünem Siegel.

Läuft deterministisch ohne Netz: Entscheidung/Bereinigung sind rein
funktional, die Workflow-Prüfung liest nur die YAML-Texte (wie
test_deploy_gate_paths.py – kein PyYAML nötig).

Ausführung:  python3 -m unittest scripts.tests.test_watchdog_deploy_close -v
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import alert_router as ar  # noqa: E402
import watchdog_deploy_close as wdc  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DEPLOY_YML = os.path.join(ROOT, ".github", "workflows", "deploy.yml")
WATCHDOG_YML = os.path.join(ROOT, ".github", "workflows", "bot-watchdog.yml")
JOB = "watchdog-auto-close"


def _f(fid: str, owner: str = "auto") -> ar.Finding:
    return ar.Finding(id=fid, title=fid, owner=owner, akut=True)


def _job_block() -> str:
    with open(DEPLOY_YML, encoding="utf-8") as f:
        text = f.read()
    marker = f"\n  {JOB}:\n"
    start = text.find(marker)
    if start < 0:
        raise AssertionError(f"Job {JOB} in deploy.yml nicht gefunden")
    return text[start:]


class SiegelBeweis(unittest.TestCase):
    def test_vollstaendiger_beweis(self):
        env = {"RELEASE_SEAL_RESULT": "success", "ARTEFAKT_OK": "true",
               "PAGES_RESULT": "success"}
        self.assertTrue(wdc.siegel_aus_env(env))

    def test_jeder_fehlenede_beleg_bricht_den_beweis(self):
        voll = {"RELEASE_SEAL_RESULT": "success", "ARTEFAKT_OK": "true",
                "PAGES_RESULT": "success"}
        for key, wert in (
            ("RELEASE_SEAL_RESULT", "failure"),
            ("RELEASE_SEAL_RESULT", "skipped"),
            ("ARTEFAKT_OK", "false"),
            ("ARTEFAKT_OK", ""),
            ("PAGES_RESULT", "skipped"),   # verdrängter Lauf (#218)
            ("PAGES_RESULT", "failure"),
            ("PAGES_RESULT", ""),
        ):
            with self.subTest(key=key, wert=wert):
                self.assertFalse(wdc.siegel_aus_env({**voll, key: wert}))
        for key in voll:
            with self.subTest(fehlend=key):
                env = {k: v for k, v in voll.items() if k != key}
                self.assertFalse(wdc.siegel_aus_env(env))


class Entscheidung(unittest.TestCase):
    def test_nur_historienbefund_mit_siegel_schliesst(self):
        schliessen, _grund = wdc.entscheiden(
            [_f("deploy-blockade")], siegel_ok=True, ticket_offen=True)
        self.assertTrue(schliessen)

    def test_ohne_siegel_schliesst_nichts(self):
        for findings in ([], [_f("deploy-blockade")]):
            with self.subTest(findings=[f.id for f in findings]):
                self.assertFalse(wdc.entscheiden(
                    findings, siegel_ok=False, ticket_offen=True)[0])

    def test_live_site_bleibt_stehen(self):
        """Die 404 ist eine frische Messung – kein Historien-Urteil."""
        self.assertFalse(wdc.entscheiden(
            [_f("deploy-blockade"), _f("live-site")],
            siegel_ok=True, ticket_offen=True)[0])

    def test_uebrige_triage_befunde_bleiben_stehen(self):
        for fid in ("skript-syntax", "produktions-wache"):
            with self.subTest(fid=fid):
                self.assertFalse(wdc.entscheiden(
                    [_f(fid)], siegel_ok=True, ticket_offen=True)[0])

    def test_kein_ticket_kein_schliessen(self):
        self.assertFalse(wdc.entscheiden(
            [], siegel_ok=True, ticket_offen=False)[0])

    def test_menschlicher_befund_haelt_ticket_nicht_offen(self):
        """Parität zum Router (#272): human blockiert das Auto-Ticket nie."""
        self.assertTrue(wdc.entscheiden(
            [_f("pinterest-token", owner="human")],
            siegel_ok=True, ticket_offen=True)[0])

    def test_bereinigung_verwirft_nur_den_historienbefund(self):
        befunde = [_f("deploy-blockade"), _f("live-site")]
        self.assertEqual(
            [f.id for f in wdc.triage_bereinigen(befunde, True)], ["live-site"])
        self.assertEqual(
            [f.id for f in wdc.triage_bereinigen(befunde, False)],
            ["deploy-blockade", "live-site"])


class WorkflowVertrag(unittest.TestCase):
    """Der Job steht nach dem Siegel, nur bei grünem Siegel, mit dem Skript."""

    def test_job_steht_nach_release_seal(self):
        with open(DEPLOY_YML, encoding="utf-8") as f:
            text = f.read()
        self.assertLess(text.index("\n  release-seal:\n"),
                        text.index(f"\n  {JOB}:\n"))

    def test_job_laeuft_nur_bei_gruenem_siegel_und_pages(self):
        block = _job_block()
        self.assertIn("needs: [deploy-gate, deploy, pages-deployment, release-seal]",
                      block)
        self.assertIn("needs.release-seal.result == 'success'", block)
        self.assertIn("needs.pages-deployment.result == 'success'", block)
        # Nie always(): Ein Schließen ohne Beweis ist genau der #809-Fehler.
        self.assertNotIn("always()", block.split("steps:")[0])

    def test_job_rechte_und_skript(self):
        block = _job_block()
        self.assertIn("issues: write", block)     # Ticket schließen
        self.assertIn("actions: read", block)     # Run-Historie der Triage
        self.assertIn("contents: read", block)    # Checkout (nur lesend)
        self.assertIn("scripts/watchdog_deploy_close.py --close", block)
        self.assertIn("scripts/watchdog_deploy_close.py --selftest", block)
        # Beweis-Übergabe an das Skript (fail-closed-Kette, #809-Lehre):
        for env_key in ("RELEASE_SEAL_RESULT", "ARTEFAKT_OK", "PAGES_RESULT"):
            self.assertIn(env_key, block)

    def test_stuendlicher_watchdog_bleibt_sicherheitsnetz(self):
        """Option A wird nicht abgebaut: :05-Ausfalltakt + Voll-Lauf bleiben."""
        with open(WATCHDOG_YML, encoding="utf-8") as f:
            text = f.read()
        self.assertIn('cron: "5 * * * *"', text)
        self.assertIn('cron: "30 8 * * *"', text)


if __name__ == "__main__":
    unittest.main()
