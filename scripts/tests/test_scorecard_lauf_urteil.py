#!/usr/bin/env python3
"""Regressionen für das Lauf-Urteil der Release-Scorecard (WF-AFEB, 27.12.2026).

Vom 23.11. bis 26.12.2026 war die tägliche Release-Scorecard an jedem Tag rot.
Die Ursache war kein Defekt, sondern ein Messergebnis: 57 von 96 Artikeln
blockiert (F4/F1), `tool_fehler = {}`, Exit 1 nach Vertrag. Der Durchreicher
zog das verborgene `outcome` des `continue-on-error`-Schritts hoch und weckte
einen Monat lang Menschen mit dem Rat „API-Key abgelaufen“.

Diese Tests frieren ein:

  * Ein blockierter BESTAND ist kein roter LAUF (Klasse `bestand-blockiert`).
  * Ein WERKZEUG-/Ablauffehler bleibt rot – Exit 2, `tool_fehler`, altes
    Siegel, unlesbares Siegel und jeder rote Maschinen-Schritt.
  * Ohne Messung keine Entwarnung (fail-closed).
  * Der Workflow reicht den Exit-Vermerk durch und benutzt dieses Urteil –
    ohne beides gäbe es nur die alte Wahl „alles rot“.

Lauf: python3 -m unittest scripts.tests.test_scorecard_lauf_urteil
"""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import scorecard_lauf_urteil as urteil  # noqa: E402

WORKFLOW = ROOT / ".github" / "workflows" / "release-scorecard.yml"
FRISCH = "2026-12-27T05:07:00Z"
SCHRITTE_OK = dict.fromkeys(urteil.SCHRITT_FELDER, "success")


def siegel(blockiert=1, werkzeugfehler=None, erzeugt="2026-12-27T05:20:00Z"):
    artikel = {}
    for i in range(blockiert):
        artikel[f"a{i}"] = {"urteil": "blockiert",
                            "dimensionen": {"faktenalter": "blockiert"}}
    artikel["gut"] = {"urteil": "freigabe-reif",
                      "dimensionen": {"faktenalter": "bestanden"}}
    return {"generated_at": erzeugt, "tool_fehler": werkzeugfehler or {},
            "artikel": artikel}


class UrteilTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.tmp = Path(self._tmp.name)

    def schreib(self, daten):
        pfad = self.tmp / "state.json"
        pfad.write_text(json.dumps(daten), encoding="utf-8")
        return pfad

    def klasse(self, **kwargs):
        kwargs.setdefault("schritte", SCHRITTE_OK)
        kwargs.setdefault("frisch_ab", FRISCH)
        return urteil.urteil(**kwargs)[0]

    # --- Der Fehlalarm, der den Vorgang ausgelöst hat -------------------
    def test_blockierter_bestand_ist_kein_werkzeugfehler(self):
        """Exit 1 + Siegel mit blockierten Artikeln = Zustand, keine Störung."""
        klasse = self.klasse(state_pfad=self.schreib(siegel(blockiert=57)),
                             scorecard_exit=1)
        self.assertEqual(klasse, urteil.BESTAND)

    def test_begruendung_nennt_zahl_und_entlastung(self):
        _, grund = urteil.urteil(state_pfad=self.schreib(siegel(blockiert=57)),
                                 scorecard_exit=1, schritte=SCHRITTE_OK,
                                 frisch_ab=FRISCH)
        self.assertIn("57 von 58", grund)
        self.assertIn("kein Werkzeugfehler", grund)

    # --- Werkzeugfehler bleiben rot -------------------------------------
    def test_exit_zwei_ist_werkzeugfehler(self):
        self.assertEqual(
            self.klasse(state_pfad=self.schreib(siegel()), scorecard_exit=2),
            urteil.WERKZEUG)

    def test_verzeichneter_werkzeugfehler_schlaegt_inhaltsdeutung(self):
        self.assertEqual(
            self.klasse(state_pfad=self.schreib(siegel(werkzeugfehler={"x": "boom"})),
                        scorecard_exit=1),
            urteil.WERKZEUG)

    def test_jeder_rote_maschinen_schritt_ist_rot(self):
        for name in urteil.SCHRITT_FELDER:
            with self.subTest(schritt=name):
                klasse = self.klasse(state_pfad=self.schreib(siegel()),
                                     scorecard_exit=1,
                                     schritte={**SCHRITTE_OK, name: "failure"})
                self.assertEqual(klasse, urteil.WERKZEUG)

    def test_altes_siegel_beweist_nichts(self):
        """Ein Siegel von gestern sagt nichts über diesen Lauf (#815-Lehre)."""
        klasse = self.klasse(
            state_pfad=self.schreib(siegel(erzeugt="2026-12-26T05:20:00Z")),
            scorecard_exit=1)
        self.assertEqual(klasse, urteil.WERKZEUG)

    def test_unlesbares_oder_fehlendes_siegel_ist_rot(self):
        self.assertEqual(self.klasse(state_pfad=self.tmp / "fehlt.json",
                                     scorecard_exit=1), urteil.WERKZEUG)
        (self.tmp / "kaputt.json").write_text("{", encoding="utf-8")
        self.assertEqual(self.klasse(state_pfad=self.tmp / "kaputt.json",
                                     scorecard_exit=1), urteil.WERKZEUG)

    def test_ohne_messung_keine_entwarnung(self):
        """Ein übersprungener Messschritt darf nie als grün gelten."""
        self.assertEqual(
            self.klasse(state_pfad=self.schreib(siegel()), scorecard_exit=None),
            urteil.WERKZEUG)

    def test_widerspruch_exit_eins_ohne_blockierten_artikel_ist_rot(self):
        self.assertEqual(
            self.klasse(state_pfad=self.schreib(siegel(blockiert=0)),
                        scorecard_exit=1),
            urteil.WERKZEUG)

    def test_gruen_bleibt_gruen(self):
        self.assertEqual(
            self.klasse(state_pfad=self.schreib(siegel(blockiert=0)),
                        scorecard_exit=0),
            urteil.GRUEN)

    def test_warnung_ist_kein_blocker(self):
        daten = siegel(blockiert=0)
        daten["artikel"]["w"] = {"urteil": "warnung",
                                 "dimensionen": {"technik": "warnung"}}
        self.assertEqual(self.klasse(state_pfad=self.schreib(daten),
                                     scorecard_exit=0), urteil.GRUEN)

    def test_erklaerung_nennt_kanal_und_unberuehrten_deploy(self):
        text = urteil.erklaerung(urteil.BESTAND, "57 von 96 Artikeln blockiert.")
        self.assertIn("RELEASE-SCORECARD.md", text)
        self.assertIn("BEFUND-AKTE.md", text)
        self.assertIn("C14", text)
        self.assertIn("deploy.yml", text)


class WorkflowVertragTests(unittest.TestCase):
    """Der Workflow muss das Urteil benutzen – sonst bleibt nur „alles rot“."""

    @classmethod
    def setUpClass(cls):
        cls.wf = WORKFLOW.read_text(encoding="utf-8")

    def test_workflow_benutzt_das_urteil(self):
        self.assertIn("scripts/scorecard_lauf_urteil.py", self.wf)

    def test_exit_vertrag_wird_durchgereicht(self):
        # Ohne den Exit-Vermerk ist „Bestand blockiert“ (1) nicht von
        # „Werkzeug defekt“ (2) zu unterscheiden.
        self.assertEqual(self.wf.count('echo "exit=$CODE" >> "$GITHUB_OUTPUT"'), 2)
        self.assertIn("steps.scorecard.outputs.exit", self.wf)
        self.assertIn("steps.scorecard_rollback.outputs.exit", self.wf)

    def test_durchreicher_bleibt_fail_closed(self):
        ausschnitt = self.wf[self.wf.index("Lauf-Ergebnis durchreichen"):]
        self.assertIn("exit 1", ausschnitt)
        self.assertIn("::warning::", ausschnitt)

    def test_scorecard_schritt_bleibt_continue_on_error(self):
        # Report, Siegel und Ticket müssen auch bei rotem Bestand entstehen.
        self.assertIn("continue-on-error: true", self.wf)


if __name__ == "__main__":
    unittest.main()
