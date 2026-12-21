"""Regression: Nur arbeitsbare Seiten belegen Budget (21.12.2026, WF-AFEB/#1350).

BEFUND (Issue #1350, Release-Scorecard seit 26.10.2026 dauerrot): Der
Faktenfrische-Lauf wählt nach Frist (EDF) und vergab sein Tagesbudget an
Seiten, die er anschließend gar nicht schreiben darf – bytegebundene
Reserve-Entwürfe (#900) und versiegelte YMYL-Freigaben (#826). Am 21.12.2026
waren das 15 von 22 Plätzen; die vier Seiten, die die Release-Scorecard als
``F1-faktenfrische`` blockierten, standen am Ende der Fristenordnung und kamen
nie dran. Die Scorecard konnte deshalb strukturell nie grün werden.

Diese Tests halten die Regel in beide Richtungen fest:

  * Eine Seite, die der Lauf beweisbar nicht schreiben wird, bekommt kein
    Budget – bleibt aber in ``kandidaten`` (Report/Deckung sehen sie weiter).
  * Ohne positiven Beweis (unlesbare Datei, kein Siegel) wird NICHTS
    übersprungen: kein Freibrief, kein stiller Ausfall einer Prüfung.
"""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import faktenfrische  # noqa: E402


def _artikel(pfad: Path, *, titel: str = "Testseite") -> dict:
    roh = pfad.read_text(encoding="utf-8")
    return {
        "pfad": str(pfad),
        "slug": pfad.parent.name,
        "titel": titel,
        "roh": roh,
        "fm": roh.split("---")[1] if roh.startswith("---") else "",
    }


class NichtArbeitsbarTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.wurzel = Path(self.tmp.name)

    def _schreibe(self, inhalt: str, name: str = "seite") -> Path:
        ordner = self.wurzel / name
        ordner.mkdir(parents=True, exist_ok=True)
        pfad = ordner / "index.md"
        pfad.write_text(inhalt, encoding="utf-8")
        return pfad

    def test_bytegebundener_reserve_entwurf_belegt_kein_budget(self):
        pfad = self._schreibe(
            "---\ntitle: Reserve\nslug: x\ndraft: true\nreserve: true\n"
            "zertifikat_sha256: abc\n---\n\nText\n")
        grund = faktenfrische.nicht_arbeitsbar(_artikel(pfad))
        self.assertIsNotNone(grund)
        self.assertIn("Reserve-Entwurf", grund)

    def test_mit_erlaubter_reserve_wird_nicht_uebersprungen(self):
        """ Die Reserve-Kette selbst (--file --erlaube-reserve) darf arbeiten. """
        pfad = self._schreibe(
            "---\ntitle: Reserve\nslug: x\ndraft: true\nreserve: true\n---\n\nText\n")
        self.assertIsNone(
            faktenfrische.nicht_arbeitsbar(_artikel(pfad), erlaube_reserve=True))

    def test_normale_seite_belegt_budget(self):
        pfad = self._schreibe(
            "---\ntitle: Normale Seite\nslug: normal\ndraft: false\n"
            "faktencheck: 2026-11-06\n---\n\nText\n")
        self.assertIsNone(faktenfrische.nicht_arbeitsbar(_artikel(pfad)))

    def test_unlesbare_datei_wird_nicht_uebersprungen(self):
        """Fail-closed: kein Beweis → keine Ausnahme vom Budget. """
        art = {"pfad": str(self.wurzel / "gibt-es-nicht" / "index.md"),
               "slug": "gibt-es-nicht", "titel": "Fehlt", "roh": None, "fm": ""}
        self.assertIsNone(faktenfrische.nicht_arbeitsbar(art))

    def test_fehler_im_siegel_takt_gibt_nicht_frei(self):
        """Wenn der Takt nicht beweisbar ist, wird die Seite gearbeitet."""
        self.assertIsNone(faktenfrische._versiegelter_takt(
            {"pfad": ""}, None))

    def test_die_auswahl_ist_nicht_leer_und_enthaelt_arbeitsbare_seiten(self):
        """ Die Regel darf den Lauf nicht aushungern. """
        bestand = faktenfrische.alle_artikel("posts")
        frei = [a for a in bestand if faktenfrische.nicht_arbeitsbar(a) is None]
        self.assertGreater(len(frei), 0)
        # Jede gesperrte Seite trägt einen benennbaren Grund (kein stilles Wegfallen).
        for art in bestand:
            grund = faktenfrische.nicht_arbeitsbar(art)
            if grund is not None:
                self.assertTrue(grund.strip(), f"leerer Grund bei {art.get('slug')}")


if __name__ == "__main__":
    unittest.main()
