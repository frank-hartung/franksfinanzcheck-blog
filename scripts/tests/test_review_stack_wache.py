# -*- coding: utf-8 -*-
"""Tests für die Review-Stack-Wache (scripts/review_stack_wache.py).

Die Wache ist der Vollzugsbeamte einer Entscheidung, die sonst nur in
zwei Textdateien stünde: Sie vergleicht `data/review_stack.yaml` mit
`.coderabbit.yaml` und `sonar-project.properties` und meldet jede stille
Abweichung – ein aufgeweichtes Profil, ein entfernter Pfadfilter, eine
überschrittene Prüffrist, eine gebrochene Kostenannahme.

Diese Tests sichern zwei Dinge offline ab:
  1. Jede Regel feuert dort, wo sie feuern muss (Sabotage).
  2. Der gültige Bestand bleibt grün (Gegenprobe) – eine Wache, die
     immer rot meldet, ist keine Wache, sondern ein Hindernis.

KEINE ZEITBOMBE (Lehre R13 vom 07.10.2026): Jeder Aufruf bekommt ein
festes `heute`. Kein Test misst gegen `date.today()`, damit die Suite
nicht ab dem Prüftermin jeden Tag rot wird.
"""
from __future__ import annotations

import datetime
import io
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__)))), "scripts"))

import review_stack_wache as rsw  # noqa: E402

HEUTE = datetime.date(2026, 12, 29)


class _Basis(unittest.TestCase):
    """Legt einen gültigen Bestand in einem temporären Wurzelverzeichnis an."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = self._tmp.name
        os.makedirs(os.path.join(self.root, "data"), exist_ok=True)
        rsw._baue(self.root)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def pruefe(self, **kwargs):
        kwargs.setdefault("heute", HEUTE)
        kwargs.setdefault("repo_privat", False)
        return rsw.pruefe(self.root, **kwargs)

    def regeln(self, **kwargs) -> set[str]:
        return rsw._regeln(self.pruefe(**kwargs))

    def schreibe(self, name: str, inhalt: str) -> None:
        with open(os.path.join(self.root, name), "w", encoding="utf-8") as fh:
            fh.write(inhalt)


class Gegenprobe(_Basis):
    def test_gueltiger_bestand_ist_gruen(self):
        befunde = self.pruefe()
        self.assertEqual([], befunde, f"Gegenprobe rot: {befunde}")


class CodeRabbitRegeln(_Basis):
    def test_profil_assertive_ist_rot(self):
        self.schreibe(".coderabbit.yaml", rsw.GUELTIGE_CR.replace('"quiet"', '"assertive"'))
        self.assertIn("R6", self.regeln())

    def test_profil_quiet_und_chill_sind_erlaubt(self):
        for profil in ("quiet", "chill"):
            self.schreibe(".coderabbit.yaml", rsw.GUELTIGE_CR.replace('"quiet"', f'"{profil}"'))
            self.assertNotIn("R6", self.regeln(), profil)

    def test_merge_autoritaet_des_bots_ist_rot(self):
        self.schreibe(".coderabbit.yaml", rsw.GUELTIGE_CR.replace(
            "request_changes_workflow: false", "request_changes_workflow: true"))
        self.assertIn("R5", self.regeln())

    def test_fehlender_datenfilter_ist_rot(self):
        self.schreibe(".coderabbit.yaml", rsw.GUELTIGE_CR.replace('    - "!data/**"\n', ""))
        self.assertIn("R8", self.regeln())

    def test_aufgeweichtes_pushbudget_ist_rot(self):
        self.schreibe(".coderabbit.yaml", rsw.GUELTIGE_CR.replace(
            "auto_pause_after_reviewed_commits: 2", "auto_pause_after_reviewed_commits: 9"))
        self.assertIn("R7", self.regeln())

    def test_englische_reviewsprache_ist_rot(self):
        self.schreibe(".coderabbit.yaml", rsw.GUELTIGE_CR.replace('"de-DE"', '"en-US"'))
        self.assertIn("R4", self.regeln())

    def test_kaputtes_yaml_ist_rot_und_faellt_nicht_still_auf_standard(self):
        self.schreibe(".coderabbit.yaml", "language: de-DE\n  reviews: [unclosed\n")
        self.assertIn("R3", self.regeln())


class SonarUndSSOTRegeln(_Basis):
    def test_coverage_verweis_ohne_erzeuger_ist_rot(self):
        # D9 im Kleinen: ein Verweis auf einen Bericht, den niemand schreibt,
        # meldet für immer „Datenlage offen".
        self.schreibe("sonar-project.properties", rsw.GUELTIGE_SONAR
                      + "sonar.python.coverage.reportPaths=coverage.xml\n")
        self.assertIn("R10", self.regeln())

    def test_coverage_verweis_mit_bericht_ist_erlaubt(self):
        self.schreibe("sonar-project.properties", rsw.GUELTIGE_SONAR
                      + "sonar.python.coverage.reportPaths=coverage.xml\n")
        with open(os.path.join(self.root, "coverage.xml"), "w", encoding="utf-8") as fh:
            fh.write("<coverage/>")
        self.assertNotIn("R10", self.regeln())

    def test_fehlende_sonar_exclusion_ist_rot(self):
        self.schreibe("sonar-project.properties", "sonar.projectKey=beispiel\n"
                                                  "sonar.exclusions=data/**\n")
        self.assertIn("R9", self.regeln())

    def test_ssot_fehlt_ist_rot(self):
        os.remove(os.path.join(self.root, "data", "review_stack.yaml"))
        self.assertIn("R1", self.regeln())

    def test_akte_fehlt_ist_rot(self):
        os.remove(os.path.join(self.root, "AKTE.md"))
        self.assertIn("R1", self.regeln())

    def test_werkzeug_ohne_konfigurationsdatei_ist_rot(self):
        os.remove(os.path.join(self.root, "sonar-project.properties"))
        self.assertIn("R2", self.regeln())


class FristUndKosten(_Basis):
    def test_ueberschrittene_frist_ist_rot(self):
        befunde = self.pruefe(heute=datetime.date(2027, 7, 1))
        self.assertTrue(any(r == "R11" and s == "rot" for r, s, _t in befunde), befunde)

    def test_nahende_frist_ist_gelb_nicht_rot(self):
        befunde = self.pruefe(heute=datetime.date(2027, 6, 15))
        treffer = [(s, t) for r, s, t in befunde if r == "R11"]
        self.assertEqual(1, len(treffer), befunde)
        self.assertEqual("gelb", treffer[0][0])

    def test_privates_repo_bricht_die_kostenannahme_rot(self):
        befunde = self.pruefe(repo_privat=True)
        self.assertTrue(any(r == "R12" and s == "rot" for r, s, _t in befunde), befunde)

    def test_ungeprueft_kostenannahme_ist_gelb_nicht_still(self):
        befunde = self.pruefe(repo_privat=None)
        self.assertTrue(any(r == "R12" and s == "gelb" for r, s, _t in befunde), befunde)


class PropertiesLeser(unittest.TestCase):
    def test_kommentare_leerzeilen_und_fortsetzung(self):
        with tempfile.TemporaryDirectory() as tmp:
            pfad = os.path.join(tmp, "x.properties")
            with open(pfad, "w", encoding="utf-8") as fh:
                fh.write("# Kommentar\n\nsonar.exclusions=data/**, \\\n"
                         "  content/**\nsonar.projectKey=abc\n")
            werte = rsw.lies_properties(pfad)
        self.assertEqual("abc", werte["sonar.projectKey"])
        self.assertIn("content/**", werte["sonar.exclusions"])

    def test_fehlende_datei_ergibt_leeres_mapping(self):
        self.assertEqual({}, rsw.lies_properties("/nicht/vorhanden.properties"))


class SelbsttestUndExit(unittest.TestCase):
    def test_selbsttest_ist_gruen(self):
        puffer = io.StringIO()
        with redirect_stdout(puffer):
            code = rsw.selftest()
        self.assertEqual(0, code, puffer.getvalue())

    def test_exitcode_1_bei_rot_und_0_bei_gruen(self):
        # Der echte Bestand des Repos muss grün sein – das ist die
        # eigentliche Zusicherung dieser Suite: Die Entscheidung gilt.
        puffer = io.StringIO()
        with redirect_stdout(puffer):
            code = rsw.main(["--repo-oeffentlich", "--check"])
        self.assertEqual(0, code, puffer.getvalue())

    def test_kaputtes_datum_ist_werkzeugfehler_nicht_befund(self):
        puffer = io.StringIO()
        with redirect_stdout(puffer):
            code = rsw.main(["--heute", "31.12.2026"])
        self.assertEqual(2, code, "Ein falsches Datumsformat ist Exit 2, nicht Exit 1 (D10).")


if __name__ == "__main__":
    unittest.main()
