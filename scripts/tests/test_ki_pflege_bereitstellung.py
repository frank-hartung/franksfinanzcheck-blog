#!/usr/bin/env python3
"""Der automatisierte KI-Pflegebericht im Deploy hält, was Weg A verspricht (#1028).

WEG A (Empfehlung vom 17.12.2026)
---------------------------------
Der Betreiber will dauerhaft keine menschlichen Handgriffe im Alltag. Der
eine optionale Handgriff – `python3 scripts/ki_pflege.py` nach jedem Deploy –
wird deshalb durch einen rein berichtenden Schritt im `deploy`-Job ersetzt,
der den Bericht in die Lauf-Zusammenfassung schreibt.

GEPRÜFTER VERTRAG
-----------------
1. Der Schritt existiert, ist als `werkzeug` registriert (Blustradius C38)
   und kann die Auslieferung nicht anhalten (`continue-on-error`).
2. Der echte `run`-Block fährt wie GitHub (`bash -e`) und schreibt den
   Bericht nach `$GITHUB_STEP_SUMMARY` – das ist der Ersatz für den
   Handgriff, nicht ein Log, das niemand liest.
3. Ein Pflege-BEFUND (Exit 1) ändert am Lauf nichts: Die harten Gates
   darüber (Systemregister, Angebotsprotokoll) entscheiden selbst; ein
   zweiter Meldeweg ans Siegel würde denselben Fund doppelt zählen.
4. Ein DEFekTES Werkzeug (kein Bericht erzeugbar) hingegen meldet an
   `release-seal` – Ausgefallene Messung ist kein Grün (C33).
5. Nichts davon ist ein Nachweis: Der Block behauptet weder §4-Abnahme
   noch §5.2-Freigabe.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

import blustradius_register as br  # noqa: E402

DEPLOY_YML = ROOT / ".github" / "workflows" / "deploy.yml"
SCHRITT = "KI-Pflegebericht in die Lauf-Zusammenfassung"


def _schritt() -> dict:
    workflow, _text = br.lade_workflow()
    for s in br.schritte_des_jobs(workflow, "deploy"):
        if br.schrittname(s) == SCHRITT:
            return s
    raise AssertionError(f"Schritt „{SCHRITT}“ fehlt in deploy.yml")


class SchrittUndRegisterStimmen(unittest.TestCase):
    """Der Schritt steht im Weg UND erklärt ihn (C38, fail-closed)."""

    def test_schritt_existiert_und_ist_werkzeug(self):
        info = br.klassifiziere(SCHRITT)
        self.assertTrue(info["bekannt"], "Schritt nicht im Blustradius-Register")
        self.assertEqual(info["klasse"], "werkzeug")
        self.assertFalse(info["darf_blockieren"],
                         "Ein Bequemlichkeitsbericht darf die Auslieferung nie anhalten")

    def test_continue_on_error_und_kein_befund(self):
        step = _schritt()
        self.assertIn(step.get("continue-on-error"), (True, "true"),
                      "Ohne continue-on-error wäre der Bericht ein neuer Brecher")
        self.assertEqual(br.harte_stellen(step), [],
                         "Der Block kann den Job hart rot machen (Geiselhaftung #676/#740)")
        befunde = br.pruefe()
        self.assertEqual(befunde, [],
                         "Blustradius-Vertrag verletzt:\n  - " + "\n  - ".join(befunde))

    def test_behauptet_keinen_nachweis(self):
        text = DEPLOY_YML.read_text(encoding="utf-8")
        block = text[text.index(f"- name: {SCHRITT}"):]
        block = block[:block.index("\n      - name:")] if "\n      - name:" in block else block
        self.assertIn("kein Nachweis", block)
        self.assertNotIn("freigabe.md", block.lower())


class BlockBeweistSich(unittest.TestCase):
    """Der echte run-Block gegen Attrappen – wie GitHub ihn ausführt (`bash -e`)."""

    @classmethod
    def setUpClass(cls):
        if not shutil.which("bash"):  # pragma: no cover - CI hat bash
            raise unittest.SkipTest("bash fehlt")
        cls.step = _schritt()

    def _fahre(self, stub_konfig: str) -> dict:
        with tempfile.TemporaryDirectory() as tmp:
            arbeit = Path(tmp)
            (arbeit / "scripts").mkdir()
            # Dieselbe Bühne wie der Blustradius-Test: der Block ruft den
            # gemeinsamen Melder, der braucht seine Dateien mit.
            for datei in ("werkzeugbefund.py", "github_kommando.py"):
                shutil.copy(SCRIPTS / datei, arbeit / "scripts" / datei)
            (arbeit / "scripts" / "ki_pflege.py").write_text(
                "#!/usr/bin/env python3\n" + stub_konfig, encoding="utf-8")
            ausgabe = arbeit / "github_output.txt"
            ausgabe.touch()
            zusammenfassung = arbeit / "summary.md"
            zusammenfassung.touch()
            runner = arbeit / "runner_temp"
            runner.mkdir()
            env = dict(os.environ, GITHUB_OUTPUT=str(ausgabe),
                       GITHUB_STEP_SUMMARY=str(zusammenfassung),
                       RUNNER_TEMP=str(runner), GITHUB_SHA="0" * 40,
                       GITHUB_KOMMANDOS="aus")
            skript = arbeit / "step.sh"
            skript.write_text(self.step["run"], encoding="utf-8")
            lauf = subprocess.run(["bash", "-e", str(skript)], cwd=arbeit,
                                  env=env, capture_output=True, text=True,
                                  timeout=120)
            ablage = runner / "werkzeugbefunde.txt"
            return {
                "exit": lauf.returncode,
                "stdout": lauf.stdout,
                "stderr": lauf.stderr,
                "zusammenfassung": zusammenfassung.read_text(encoding="utf-8"),
                "befunde": (ablage.read_text(encoding="utf-8")
                            if ablage.exists() else ""),
            }

    @staticmethod
    def _stub(exit_code: int, schreibt_bericht: bool) -> str:
        bericht = (
            "ausgabe = sys.argv[sys.argv.index('--ausgabe') + 1]\n"
            "open(ausgabe, 'w').write('# Pflegebericht\\nStub-Befundzeile\\n')\n"
            if schreibt_bericht else ""
        )
        return ("import sys\n" + bericht +
                f"raise SystemExit({exit_code})\n")

    def test_gruener_pflege_liefert_den_bericht_in_die_zusammenfassung(self):
        r = self._fahre(self._stub(0, True))
        self.assertEqual(r["exit"], 0, r["stderr"])
        self.assertIn("KI-Pflegebericht", r["zusammenfassung"])
        self.assertIn("Stub-Befundzeile", r["zusammenfassung"],
                      "Der Berichttext fehlt in der Zusammenfassung – der "
                      "Handgriff wäre nicht ersetzt")
        self.assertIn("kein Nachweis", r["zusammenfassung"])
        self.assertEqual(r["befunde"], "",
                         "Ein grüner Lauf darf keinen Werkzeugbefund erfinden")

    def test_pflege_befund_stoppt_den_lauf_nicht(self):
        """Exit 1 = Befund der harten Gates – deren Fund, nicht des Siegels."""
        r = self._fahre(self._stub(1, True))
        self.assertEqual(r["exit"], 0,
                         "Ein Pflegebefund hält die Auslieferung an – das "
                         "wäre ein zweiter, doppelter Meldeweg (C34)")
        self.assertIn("Stub-Befundzeile", r["zusammenfassung"],
                      "Der Befund muss sichtbar bleiben, auch ohne Blockade")
        self.assertEqual(r["befunde"], "",
                         "Die harten Gates darüber melden selbst; doppelt "
                         "zählt der Siegelbefund doppelt rot")

    def test_defektes_werkzeug_meldet_ans_siegel(self):
        """Kein Bericht erzeugbar = Ausgefallene Messung (C33) – an das Siegel."""
        r = self._fahre(self._stub(2, False))
        self.assertEqual(r["exit"], 0, r["stderr"])
        self.assertIn("ki_pflege", r["befunde"])
        self.assertIn("Werkzeug defekt", r["befunde"])
        self.assertIn("nicht erzeugbar", r["zusammenfassung"])


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
