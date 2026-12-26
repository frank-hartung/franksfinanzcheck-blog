#!/usr/bin/env python3
"""Regressionstests für das Sofortschließen nach grünem Deploy (#1503, Option B).

Vertrag (vier Seiten, alle hier eingefroren):

  1. BEWEIS   – Geschlossen wird nur mit dem vollständigen Siegel-Beweis
                DIESES Laufs (Siegel, Deploy-Job, Artefakt, Pages, Lauf-ID).
                Ein verdrängter Lauf (#218, Pages `skipped`) oder ein rotes
                Siegel schließt nie (fail-closed, Lehre aus #809).
  2. KORREKTUR– Die Historien-Korrektur sitzt in der MESSUNG
                (`bot_watchdog.run_all(triage=True, seit_lauf_id=…)`):
                Der blockierte Vorgänger eines gerade siegelnden Heil-
                Deploys darf kein `deploy-blockade` erzeugen; ein
                tatsächlich jüngerer Fehlschlag MUSS es weiterhin erzeugen.
                `live-site` ist eine frische HTTP-Messung und bleibt stehen.
  3. MELDER   – Ein API-/Messfehler ist sichtbar (`::error::`), schließt
                nichts und macht den bereits grün ausgelieferten Deploy
                nicht nachträglich rot (kein Phantom-Vorfall).
  4. NETZ     – Der stündliche Ausfall-Takt bleibt bestehen (Option A als
                Sicherheitsnetz); der neue Job steht in deploy.yml NACH
                `release-seal`, läuft nur bei grünem Siegel und teilt sich
                die Concurrency-Gruppe `bot-watchdog`.

Läuft deterministisch ohne Netz und ohne echte GitHub-Aufrufe.

Ausführung:  python3 -m unittest scripts.tests.test_watchdog_deploy_close -v
"""
from __future__ import annotations

import contextlib
import datetime
import io
import json
import os
import sys
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts"))  # noqa: E402

import alert_router as ar  # noqa: E402
import bot_watchdog as bw  # noqa: E402
import watchdog_deploy_close as wdc  # noqa: E402

DEPLOY_YML = os.path.join(ROOT, ".github", "workflows", "deploy.yml")
WATCHDOG_YML = os.path.join(ROOT, ".github", "workflows", "bot-watchdog.yml")
JOB = "watchdog-auto-close"

VOLL = {
    "RELEASE_SEAL_RESULT": "success",
    "DEPLOY_RESULT": "success",
    "ARTEFAKT_OK": "true",
    "PAGES_RESULT": "success",
    "LAUF_ID": "51586696921",
}
JETZT = datetime.datetime(2026, 12, 24, 12, 0, tzinfo=datetime.timezone.utc)

try:
    import yaml  # type: ignore
except ImportError:  # pragma: no cover – CI installiert PyYAML aus requirements-ci.txt
    yaml = None


def _f(fid: str, owner: str = "auto") -> ar.Finding:
    return ar.Finding(id=fid, title=fid, owner=owner, akut=True)


def _job_block() -> str:
    with open(DEPLOY_YML, encoding="utf-8") as f:
        text = f.read()
    start = text.find(f"\n  {JOB}:\n")
    if start < 0:
        raise AssertionError(f"Job {JOB} in deploy.yml nicht gefunden")
    return text[start:]


def _yaml(path: str):
    with open(path, encoding="utf-8") as f:
        # PyYAML löst `on:` zu True auf (YAML 1.1) – für jobs/permissions irrelevant.
        return yaml.safe_load(f)


class SiegelBeweisTest(unittest.TestCase):
    def test_vollstaendiger_beweis(self):
        ok, grund = wdc.siegel_belege(VOLL)
        self.assertTrue(ok, grund)
        self.assertEqual(wdc.lauf_id_aus_env(VOLL), 51586696921)

    def test_jeder_fehlende_beleg_bricht_den_beweis(self):
        for key, wert in (
            ("RELEASE_SEAL_RESULT", "failure"),
            ("RELEASE_SEAL_RESULT", "skipped"),
            ("DEPLOY_RESULT", "failure"),
            ("DEPLOY_RESULT", "cancelled"),
            ("ARTEFAKT_OK", "false"),
            ("ARTEFAKT_OK", ""),
            ("PAGES_RESULT", "skipped"),   # verdrängter Lauf (#218)
            ("PAGES_RESULT", "failure"),
            ("LAUF_ID", "abc"),
            ("LAUF_ID", "0"),
            ("LAUF_ID", "-7"),
        ):
            with self.subTest(key=key, wert=wert):
                self.assertFalse(wdc.siegel_belege({**VOLL, key: wert})[0])
        for key in VOLL:
            with self.subTest(fehlend=key):
                env = {k: v for k, v in VOLL.items() if k != key}
                self.assertFalse(wdc.siegel_belege(env)[0])
        self.assertFalse(wdc.siegel_belege({})[0])


class EntscheidungTest(unittest.TestCase):
    def test_nur_historienbefund_mit_siegel_schliesst_nicht_ueber_den_filter(self):
        """Der alte pauschale Wegfilter ist weg: Jeder auto-Befund hält offen."""
        ticket = wdc._FakeTicket()
        for fid in ("deploy-blockade", "live-site", "skript-syntax",
                    "produktions-wache"):
            with self.subTest(fid=fid):
                self.assertFalse(wdc.entscheiden(
                    [_f(fid)], siegel_ok=True, ticket=ticket)[0])

    def test_ohne_siegel_schliesst_nichts(self):
        ticket = wdc._FakeTicket()
        for findings in ([], [_f("deploy-blockade")]):
            with self.subTest(findings=[f.id for f in findings]):
                self.assertFalse(wdc.entscheiden(
                    findings, siegel_ok=False, ticket=ticket)[0])

    def test_kein_ticket_kein_schliessen(self):
        self.assertFalse(wdc.entscheiden([], siegel_ok=True, ticket=None)[0])

    def test_menschlicher_befund_haelt_ticket_nicht_offen(self):
        """Parität zum Router (#272): human blockiert das Auto-Ticket nie."""
        self.assertTrue(wdc.entscheiden(
            [_f("pinterest-token", owner="human")],
            siegel_ok=True, ticket=wdc._FakeTicket())[0])

    def test_kommentar_ist_ehrlich_ueber_den_umfang(self):
        text = wdc.schliess_kommentar(JETZT, "https://example.test/runs/51586696921")
        self.assertIn("Triage-Nachmessung", text)
        self.assertIn("Voll-Checks", text)
        self.assertIn("51586696921", text)
        self.assertIn(ar.MARKER.format(channel=ar.GENERIC_CHANNEL), text)
        self.assertNotIn("alle Kanäle im grünen Bereich", text)


class AblaufTest(unittest.TestCase):
    """Der gesamte Ablauf mit Attrappen: kein Netz, keine Issue-Schreibzugriffe."""

    def setUp(self):
        self.ticket = wdc._FakeTicket()
        self.refs: list[int] = []
        self.befunde: list[ar.Finding] = []

    def _triage(self, ref):
        self.refs.append(ref)
        return {}, list(self.befunde), "slug"

    def _ausfuehren(self, env=None, client=None, **kwargs):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = wdc.close_after_deploy(
                env=env if env is not None else dict(VOLL),
                client=client if client is not None else wdc._FakeClient(self.ticket),
                triage=self._triage, now=JETZT, **kwargs)
        return rc, buf.getvalue()

    def test_gruener_deploy_mit_leerer_triage_schliesst_mit_beleg(self):
        client = wdc._FakeClient(self.ticket)
        rc, _out = self._ausfuehren(client=client)
        self.assertEqual(rc, 0)
        self.assertEqual(client.schluesse, [1503])
        self.assertEqual(len(client.kommentare), 1)
        self.assertEqual(self.refs, [51586696921])
        self.assertIn("2026-12-24 12:00", client.kommentare[0][1])

    def test_live_site_bleibt_offen(self):
        self.befunde = [_f("live-site")]
        client = wdc._FakeClient(self.ticket)
        rc, _out = self._ausfuehren(client=client)
        self.assertEqual(rc, 0)
        self.assertEqual(client.schluesse, [])
        self.assertEqual(client.kommentare, [])

    def test_ohne_beweis_keine_messung_kein_schliessen(self):
        client = wdc._FakeClient(self.ticket)
        rc, _out = self._ausfuehren(env={}, client=client)
        self.assertEqual(rc, 0)
        self.assertEqual(self.refs, [])
        self.assertEqual(client.schluesse, [])

    def test_kein_ticket_kein_schliessen(self):
        client = wdc._FakeClient(None)
        rc, _out = self._ausfuehren(client=client)
        self.assertEqual(rc, 0)
        self.assertEqual(client.schluesse, [])

    def test_kommentarfehler_ist_sichtbar_und_schliesst_nicht(self):
        client = wdc._FakeClient(self.ticket, kommentar_ok=False)
        rc, out = self._ausfuehren(client=client)
        self.assertEqual(rc, 0)
        self.assertEqual(client.schluesse, [])
        self.assertIn("::error::", out)

    def test_closefehler_ist_sichtbar(self):
        client = wdc._FakeClient(self.ticket, close_ok=False)
        rc, out = self._ausfuehren(client=client)
        self.assertEqual(rc, 0)
        self.assertEqual(client.schluesse, [])
        self.assertIn("::error::", out)

    def test_messfehler_schliesst_nicht_und_ist_sichtbar(self):
        def crash(_ref):
            raise RuntimeError("gh nicht erreichbar")

        client = wdc._FakeClient(self.ticket)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = wdc.close_after_deploy(env=dict(VOLL), client=client, triage=crash)
        self.assertEqual(rc, 0)
        self.assertEqual(client.schluesse, [])
        self.assertIn("::error::", buf.getvalue())

    def test_trockenlauf_schreibt_nichts(self):
        client = wdc._FakeClient(self.ticket)
        rc, _out = self._ausfuehren(client=client, dry_run=True)
        self.assertEqual(rc, 0)
        self.assertEqual(client.schluesse, [])
        self.assertEqual(client.kommentare, [])

    def test_cli_selftest_und_guard(self):
        self.assertEqual(wdc.main(["--selftest"]), 0)
        # Ohne Beweis tut --close nichts, ohne dass der Selbsttest den Pfad blocks:
        with mock.patch.dict(os.environ, {}, clear=True):
            self.assertEqual(wdc.main(["--close"]), 0)


class HistorienKorrekturTest(unittest.TestCase):
    """Die Korrektur liegt in der Messung – nicht in einem Wegfilter.

    Ohne `seit_lauf_id` bleibt das Verhalten des stündlichen Watchdogs
    exakt erhalten; mit Grenze verschwindet nur der überholte Vorgänger,
    niemals ein tatsächlich jüngerer Fehlschlag.
    """

    @staticmethod
    def _iso(stunden_zurueck: float = 0) -> str:
        """Uhrfester Zeitstempel – die Uhr-Probe stellt die Uhr um 97 Tage vor."""
        return (datetime.datetime.now(datetime.timezone.utc)
                - datetime.timedelta(hours=stunden_zurueck)).strftime(
                    "%Y-%m-%dT%H:%M:%SZ")

    @classmethod
    def _runs(cls):
        return json.dumps([
            {"databaseId": 201, "status": "in_progress", "conclusion": None,
             "createdAt": cls._iso()},
            {"databaseId": 200, "status": "completed", "conclusion": "failure",
             "createdAt": cls._iso(1)},
        ])

    @staticmethod
    def _jobs():
        return json.dumps({"jobs": [
            {"name": "deploy", "conclusion": "failure", "steps": [
                {"name": "49. Release-Scorecard", "conclusion": "failure"},
                {"name": bw.ARTEFAKT_SCHRITT, "conclusion": "skipped"},
            ]},
            {"name": bw.PAGES_JOB_NAME, "conclusion": "skipped"},
        ]})

    def _patch_runs(self, runs, jobs):
        """Antwortet nach Kommandoform, nicht nach Aufrufzähler."""
        aufrufe = []

        def fake_run_cmd(argv, timeout=30):
            aufrufe.append(list(argv))
            if "run" in argv and "list" in argv:
                return 0, runs, ""
            if "api" in argv or "view" in argv:
                return 0, jobs, ""
            raise AssertionError(f"unerwarteter gh-Aufruf: {argv}")

        return mock.patch.object(bw, "run_cmd", fake_run_cmd), aufrufe

    def test_vorgaenger_wird_mit_grenze_nicht_mehr_gemeldet(self):
        patch, _ = self._patch_runs(self._runs(), self._jobs())
        with patch:
            ohne, _, _ = bw.deploy_blockade()
            mit, _, beleg = bw.deploy_blockade(seit_lauf_id=201)
        self.assertEqual(ohne, "blockiert")
        self.assertEqual(mit, "unbekannt")
        self.assertIn("201", beleg)

    def test_juengerer_fehlschlag_wird_trotz_grenze_gemeldet(self):
        runs = json.dumps([
            {"databaseId": 202, "status": "completed", "conclusion": "failure",
             "createdAt": self._iso(0.1)},
            {"databaseId": 201, "status": "completed", "conclusion": "success",
             "createdAt": self._iso(1)},
        ])
        patch, _ = self._patch_runs(runs, self._jobs())
        with patch:
            lage, schritt, beleg = bw.deploy_blockade(seit_lauf_id=201)
        self.assertEqual(lage, "blockiert")
        self.assertEqual(schritt, "49. Release-Scorecard")
        self.assertIn("202", beleg)

    def test_ausfall_spur_ignoriert_vorgaenger(self):
        runs = json.dumps([
            {"databaseId": 200, "status": "completed", "conclusion": "failure",
             "createdAt": self._iso(1)},
        ])
        jobs = json.dumps({"jobs": [
            {"name": "deploy", "conclusion": "failure", "steps": [
                {"name": "49. Release-Scorecard", "conclusion": "failure"}]}]})
        patch, _ = self._patch_runs(runs, jobs)
        with patch:
            self.assertEqual(bw.deploy_ausfall_spur()["laeufe_fehlend"], 1)
            self.assertIsNone(bw.deploy_ausfall_spur(seit_lauf_id=201))

    def test_run_all_reicht_grenze_an_beide_historienleser_weiter(self):
        runs = self._runs()
        jobs = self._jobs()
        aufrufe = []

        def fake_run_cmd(argv, timeout=30):
            aufrufe.append(list(argv))
            if "run" in argv and "list" in argv:
                return 0, runs, ""
            return 0, jobs, ""

        with mock.patch.object(bw, "run_cmd", fake_run_cmd), \
             mock.patch.object(bw, "check_workflow_liveness", return_value=(3, "")), \
             mock.patch.object(bw, "check_syntax", return_value=(True, "")), \
             mock.patch.object(bw, "newest_slug", return_value=("slug", None)), \
             mock.patch.object(bw, "check_live_site", return_value=(True, "200")):
            env, findings, _slug = bw.run_all(triage=True, seit_lauf_id=201)
        self.assertEqual(findings, [], [f.id for f in findings])
        self.assertTrue(env["CHECK3B"].startswith("UNKNOWN"), env["CHECK3B"])

    def test_unlesbare_lauf_id_gilt_fail_closed(self):
        self.assertFalse(bw._ist_neuer_lauf({"databaseId": 999}, "abc"))
        self.assertFalse(bw._ist_neuer_lauf({}, 201))
        self.assertTrue(bw._ist_neuer_lauf({"databaseId": 202}, 201))


@unittest.skipIf(yaml is None, "PyYAML nicht installiert")
class WorkflowVertragTest(unittest.TestCase):
    """Der Job steht nach dem Siegel, nur bei grünem Siegel, mit Beweiskette."""

    def test_job_steht_nach_release_seal(self):
        with open(DEPLOY_YML, encoding="utf-8") as f:
            text = f.read()
        self.assertLess(text.index("\n  release-seal:\n"),
                        text.index(f"\n  {JOB}:\n"))
        daten = _yaml(DEPLOY_YML)
        self.assertIn(JOB, daten["jobs"])

    def test_job_laeuft_nur_bei_gruenem_siegel_und_pages(self):
        job = _yaml(DEPLOY_YML)["jobs"][JOB]
        self.assertEqual(set(job["needs"]),
                         {"deploy-gate", "deploy", "pages-deployment", "release-seal"})
        bedingung = job["if"]
        for teil in ("needs.release-seal.result == 'success'",
                     "needs.pages-deployment.result == 'success'",
                     "needs.deploy.result == 'success'",
                     "needs.deploy-gate.outputs.deploy == 'true'"):
            self.assertIn(teil, bedingung)
        self.assertNotIn("always()", bedingung)
        self.assertNotIn("always()", _job_block().split("steps:")[0])

    def test_job_rechte_concurrency_und_skript(self):
        job = _yaml(DEPLOY_YML)["jobs"][JOB]
        self.assertEqual(job["permissions"],
                         {"contents": "read", "issues": "write", "actions": "read"})
        self.assertEqual(job["concurrency"],
                         {"group": "bot-watchdog", "cancel-in-progress": False})
        block = _job_block()
        self.assertIn("scripts/watchdog_deploy_close.py --selftest", block)
        self.assertIn("scripts/watchdog_deploy_close.py --close", block)
        schritt = job["steps"][-1]
        for key in VOLL:
            self.assertIn(key, schritt["env"], f"Beweis {key} fehlt im Job")
        self.assertIn("github.run_id", schritt["env"]["LAUF_ID"])
        # Kein workflow_run-Trigger (nachweislich verlorene Ereignisse):
        on = _yaml(DEPLOY_YML).get("on", _yaml(DEPLOY_YML).get(True))
        self.assertNotIn("workflow_run", on)

    def test_kein_ungetesteter_unittest_aufruf_im_deploy(self):
        """Regel V7 (scripts/workflow_vertrag_wache.py): kein nackter unittest."""
        with open(DEPLOY_YML, encoding="utf-8") as f:
            text = f.read()
        # Logische Zeilen: Ein `python3 -m unittest` in einer Fortsetzungs-
        # zeile gehört zu einem `scripts/ci_tests.py … --`-Aufruf (wie die
        # Regel V7 der Workflow-Vertrags-Wache es prüft).
        logisch = []
        puffer = ""
        for zeile in text.splitlines():
            if zeile.lstrip().startswith("#"):
                continue
            puffer += zeile.rstrip().rstrip("\\") + " "
            if not zeile.rstrip().endswith("\\"):
                logisch.append(puffer)
                puffer = ""
        for zeile in logisch:
            if "python3 -m unittest" in zeile:
                self.assertIn("scripts/ci_tests.py", zeile, zeile)

    def test_stuendlicher_watchdog_bleibt_sicherheitsnetz(self):
        """Option A wird nicht abgebaut: :05-Ausfalltakt + Voll-Lauf bleiben."""
        daten = _yaml(WATCHDOG_YML)
        crons = [e.get("cron") for e in daten[True if True in daten else "on"]["schedule"]]
        self.assertIn("5 * * * *", crons)
        self.assertIn("30 8 * * *", crons)
        self.assertEqual(daten["concurrency"]["group"], "bot-watchdog")
        selftest = "\n".join(str(s.get("run", ""))
                             for s in daten["jobs"]["watchdog"]["steps"])
        self.assertIn("scripts/watchdog_deploy_close.py --selftest", selftest)


if __name__ == "__main__":
    unittest.main()
