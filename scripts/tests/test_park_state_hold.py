#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Vertragstests: dokumentierter Hold vs. „versehentlicher Entwurf".

WARUM DIESE TESTS EXISTIEREN (15.12.2026)
----------------------------------------
Der YMYL-Rückhalt (`hochrisiko_rueckhalt.py`) setzt einen Live-Artikel auf
`draft: true` und schreibt `cadence_grund: ki-autopilot-rueckhalt …`. Das ist
ein BEWUSSTER Zustand mit benanntem Pfad zurück (`editorial_review_gate
--seal`) – kein Entwurf.

Die Register lasen davon: `rollen_katalog` meldete R3 („Entwurf im Katalog"),
`pillar_wiedervorlage` meldete W11 („Entwurf verlinkt") – beide rot auf `main`
und im selben Zug auf jedem PR, das den Bestand berührte. Der Bestand war
dabei korrekt, die Lesart der Register falsch.

Diese Tests frieren die Unterscheidung ein, damit sie nicht wieder
abdriftet:
  * `hold`          → dokumentiert gehalten, Register-Regeln greifen nicht
  * `live`          → normal
  * `queue`         → Re-Queue, keine Automatik-Entscheidung
  * `manual`        → Franks Entwurf, bleibt Befund
  * `lost`          → Bug-Rest, bleibt Befund
  * der YMYL-Marker ist an EINER Stelle definiert und der Schreiber nutzt sie.
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import hochrisiko_rueckhalt as hr  # noqa: E402
import park_state  # noqa: E402


def _post(draft: str = "false", *, warte: str = "", grund: str = "",
          demoted: str = "") -> str:
    zeilen = ["---", f"draft: {draft}"]
    if warte:
        zeilen.append(f"cadence_wait: {warte}")
    if demoted:
        zeilen.append(f"cadence_demoted: {demoted}")
    if grund:
        zeilen.append(f'cadence_grund: "{grund}"')
    zeilen += ["---", "", "Text."]
    return "\n".join(zeilen) + "\n"


class Zustandstest(unittest.TestCase):
    def test_live_ist_kein_hold(self):
        self.assertFalse(park_state.ist_hold(_post()))

    def test_queue_ist_kein_hold(self):
        self.assertFalse(park_state.ist_hold(_post("true", warte="true")))

    def test_manualer_entwurf_ist_kein_hold(self):
        """`draft: true` ohne jedes cadence_*-Feld → Franks Entwurf."""
        self.assertFalse(park_state.ist_hold(_post("true")))

    def test_lost_rest_ist_kein_hold(self):
        self.assertFalse(park_state.ist_hold(
            _post("true", demoted="2026-12-01T10:00:00Z")))

    def test_hold_ist_hold(self):
        self.assertTrue(park_state.ist_hold(
            _post("true", grund="faktenfrische: abc (luecke): x")))


class YMYLHoldTest(unittest.TestCase):
    GRUND = ("ki-autopilot-rueckhalt (2026-12-15): YMYL-Bestand gesperrt "
             "(E09: alt, E10: überfällig) – automatisch zurückgehalten.")

    def test_ymyl_hold_wird_erkannt(self):
        roh = _post("true", grund=self.GRUND)
        self.assertTrue(park_state.ist_hold(roh))
        self.assertTrue(park_state.ist_ymyl_hold(roh))

    def test_faktenfrische_hold_ist_kein_ymyl_hold(self):
        roh = _post("true", grund="faktenfrische: 7e6684 (luecke): x")
        self.assertTrue(park_state.ist_hold(roh))
        self.assertFalse(park_state.ist_ymyl_hold(roh))

    def test_manualer_entwurf_ist_kein_ymyl_hold(self):
        self.assertFalse(park_state.ist_ymyl_hold(_post("true")))

    def test_live_ist_kein_ymyl_hold(self):
        self.assertFalse(park_state.ist_ymyl_hold(_post()))


class SSOTTest(unittest.TestCase):
    """Der Marker ist an EINER Stelle definiert – der Schreiber nutzt sie.

    Ein zweiter, abstempelnde String an einer anderen Stelle hat den
    Vorfall 15.12.2026 verursacht: die Register lasen einen Hold als
    „versehentlichen Entwurf", weil sie den Grunde-Text selbst suchten.
    """

    def test_schreiber_und_leser_teilen_den_marker(self):
        self.assertEqual(hr.GRUND_PREFIX, park_state.YMYL_HOLD_MARKER)

    def test_geschriebener_grund_ist_als_ymyl_hold_lesbar(self):
        """Eine echte `grund_text()`-Zeile muss sich als Hold lesen lassen."""
        befund = {"findings": [{"code": "E09", "detail": "Prüfung zu alt"},
                              {"code": "E10", "detail": "Review überfällig"}]}
        roh = _post("true", grund=hr.grund_text(befund))
        self.assertTrue(park_state.ist_ymyl_hold(roh),
                        "Der echte Rückhalt-Grund wird nicht wiedererkannt")


class TemplateVertragTest(unittest.TestCase):
    """Die Rendering-Ebene muss einen Hold nie als tote Adresse ausgeben.

    `render-link.html` degradiert Links auf nicht-gebaute Seiten zu
    Klartext. Ein Hold ist `draft: true` und damit nicht gebaut – die
    Grabschicht fängt ihn, noch bevor im HTML eine Dead Link stünde. Der
    Test friert das Zusammenspiel ein: das Template behält seine Grabschicht,
    und jeder Hold im Bestand ist zwangsweise `draft: true`, sonst fiele
    er an dieser Stelle durch das Raster.
    """

    TEMPLATE = ROOT / "layouts" / "_default" / "_markup" / "render-link.html"

    def test_grabschicht_ist_intakt(self):
        text = self.TEMPLATE.read_text(encoding="utf-8")
        self.assertIn("PUBLIKATIONS-GUARD", text)
        self.assertIn("$page.Draft", text)

    def test_holds_im_bestand_sind_zwangslaeufig_draft(self):
        """Hätte ein Hold kein `draft: true`, baute Hugo ihn – und der Link
        lebte, während die Register ihn für gesperrt halten. Ein Hold ist
        also notwendig `draft: true`; nur dann greift die Grabschicht."""
        posts = sorted((ROOT / "content" / "posts").glob("*/index.md"))
        holds = [p for p in posts if park_state.ist_hold(p.read_text(encoding="utf-8"))]
        self.assertTrue(holds, "kein Hold im Bestand – die Prüfung bliebe ohne Fall")
        for pfad in holds:
            with self.subTest(hold=pfad.parent.name):
                roh = pfad.read_text(encoding="utf-8")
                self.assertTrue(park_state.read(roh)["draft"],
                                f"{pfad.parent.name}: Hold ohne `draft: true` – "
                                "das Template baute ihn")


if __name__ == "__main__":
    unittest.main()
