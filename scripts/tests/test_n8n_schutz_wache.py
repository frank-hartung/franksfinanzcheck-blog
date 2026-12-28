#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Vertragstests der n8n-Schutz-Wache – Schwerpunkt Versions-Drift.

WARUM DIESE TESTS EXISTIEREN (28.12.2026)
-----------------------------------------
Beim Bump n8nio/n8n 3.6.2 → 3.7.4 (PR #1786) zeigte sich: `UPGRADE.md` und
`tools/n8n/abschalten.sh` nannten noch einen hartcodierten Altstand —
einen Soll-Stand, den `docker-compose.yml` längst verlassen hatte. Keine Wache
hatte die drei Versions-Quellen gegeneinander geprüft, also konnte die
Doku still veralten. Die Wache prüft jetzt:

1. `docker-compose.yml` pinnt einen festen `n8nio/n8n:<x.y.z>`-Tag.
2. `UPGRADE.md` trägt den Maschinenmarker `n8n-upgrade-marker: von=… nach=…`
   und dessen Ziel entspricht exakt dem Compose-Tag.
3. `abschalten.sh` nennt keine hartcodierte Image-Version und leitet
   `IMAGE_VERSION` zur Laufzeit aus der Compose-Datei ab.
4. Die Host-Abnahme ist ausführbar (`abschalten.sh --abnahme`), nicht nur
   eine Checkliste im Runbook.
5. Historische Doku (Konsolidierung 26.10.2026) kennzeichnet ihren
   n8n-Altstand als abgelöst und verweist auf `UPGRADE.md`.

Diese Tests halten fest: Der echte Bestand ist synchron, jede Sabotage
feuert genau die zuständige Regel, und die Wache läuft in der
Sicherheits-Wache (CI), sonst wäre sie eine Aussage ohne Wächter.
"""

from __future__ import annotations

import unittest
from pathlib import Path

from scripts import n8n_schutz_wache as wache

ROOT = Path(__file__).resolve().parents[2]
N8N_ORDNER = ROOT / "tools" / "n8n"


def lies(name: str) -> str:
    return (N8N_ORDNER / name).read_text(encoding="utf-8")


class VersionsDriftTest(unittest.TestCase):
    def setUp(self) -> None:
        self.compose = lies("docker-compose.yml")
        self.upgrade = lies("UPGRADE.md")
        self.abschalten = lies("abschalten.sh")

    def test_echter_bestand_ist_versionssynchron(self) -> None:
        fehler, ok = wache.versions_drift_pruefen(
            self.compose, self.upgrade, self.abschalten
        )
        self.assertEqual(fehler, [])
        # Die drei Schutzpunkte sind als OK-Nachweis sichtbar.
        self.assertTrue(any("Compose:" in zeile for zeile in ok))
        self.assertTrue(any("UPGRADE.md:" in zeile for zeile in ok))
        self.assertTrue(any("abschalten.sh:" in zeile for zeile in ok))

    def test_marker_ziel_entspricht_compose_tag(self) -> None:
        tag = wache.RE_N8N_IMAGE_TAG.search(self.compose)
        marker = wache.RE_UPGRADE_MARKER.search(self.upgrade)
        self.assertIsNotNone(tag)
        self.assertIsNotNone(marker)
        assert tag is not None and marker is not None
        self.assertEqual(marker.group(2), tag.group(1))
        # Von-Version verschieden vom Ziel (kein Selbst-Upgrade ohne Sprung).
        self.assertNotEqual(marker.group(1), marker.group(2))

    def test_abweichendes_marker_ziel_feuert(self) -> None:
        marker = wache.RE_UPGRADE_MARKER.search(self.upgrade)
        assert marker is not None
        sabotiert = self.upgrade.replace(f"nach={marker.group(2)}", "nach=0.0.0", 1)
        fehler, _ = wache.versions_drift_pruefen(self.compose, sabotiert, self.abschalten)
        self.assertTrue(any("UPGRADE.md" in f for f in fehler), fehler)

    def test_fehlender_marker_feuert(self) -> None:
        sabotiert = wache.RE_UPGRADE_MARKER.sub("kein-marker", self.upgrade, count=1)
        # Die Prosa in Abschnitt 7 nennt den Marker-Namen weiterhin (mit „…“) –
        # entscheidend ist: kein gültiges von=/nach=-Paar mehr vorhanden.
        self.assertIsNone(wache.RE_UPGRADE_MARKER.search(sabotiert))
        fehler, _ = wache.versions_drift_pruefen(self.compose, sabotiert, self.abschalten)
        self.assertTrue(any("Maschinenmarker" in f for f in fehler), fehler)

    def test_hartcodierte_version_in_abschalten_feuert(self) -> None:
        sabotiert = self.abschalten + '\ngruen "   ✔ Image 9.9.9"\n'
        fehler, _ = wache.versions_drift_pruefen(self.compose, self.upgrade, sabotiert)
        self.assertTrue(any("hartcodiert" in f for f in fehler), fehler)

    def test_hartcodiertes_image_ref_feuert(self) -> None:
        sabotiert = self.abschalten + "\n# image: n8nio/n8n:9.9.9\n"
        fehler, _ = wache.versions_drift_pruefen(self.compose, self.upgrade, sabotiert)
        self.assertTrue(any("hartcodiert" in f for f in fehler), fehler)

    def test_fehlende_ableitung_feuert(self) -> None:
        sabotiert = self.abschalten.replace("IMAGE_VERSION=", "VERSION=", 1)
        self.assertNotEqual(sabotiert, self.abschalten)
        fehler, _ = wache.versions_drift_pruefen(self.compose, self.upgrade, sabotiert)
        self.assertTrue(any("IMAGE_VERSION" in f for f in fehler), fehler)

    def test_beweglicher_compose_tag_feuert(self) -> None:
        sabotiert = wache.RE_N8N_IMAGE_TAG.sub(
            "image: n8nio/n8n:latest", self.compose, count=1
        )
        fehler, _ = wache.versions_drift_pruefen(sabotiert, self.upgrade, self.abschalten)
        self.assertTrue(any("docker-compose.yml" in f for f in fehler), fehler)

    def test_fehlender_abnahme_modus_feuert(self) -> None:
        sabotiert = self.abschalten.replace("--abnahme", "--abn")
        self.assertNotIn("--abnahme", sabotiert)
        fehler, _ = wache.versions_drift_pruefen(self.compose, self.upgrade, sabotiert)
        self.assertTrue(any("--abnahme" in f for f in fehler), fehler)

    def test_abnahme_modus_ist_im_skript_vorhanden(self) -> None:
        self.assertIn('"--abnahme"', self.abschalten)
        self.assertIn("--abnahme", lies("UPGRADE.md"))

    def test_abschalten_sh_nennt_keine_feste_version(self) -> None:
        """Regressionsschutz für den Befund: keine hartcodierte Zweitangabe."""
        self.assertIsNone(wache.RE_HARTCODIERTES_IMAGE.search(self.abschalten))
        self.assertIn("IMAGE_VERSION=", self.abschalten)
        self.assertIn("docker-compose.yml", self.abschalten)

    def test_kein_veralteter_soll_stand_in_der_doku(self) -> None:
        """Die vor dem 28.12.2026 veralteten Angaben dürfen nicht zurückkehren."""
        self.assertNotIn("Image 2.44.3", self.abschalten)
        self.assertTrue(
            self.upgrade.startswith("# n8n-Host-Upgrade:"),
            "Die UPGRADE.md muss ihren Upgrade-Sprung als Titel ausweisen",
        )
        self.assertNotIn("# n8n-Host-Upgrade: 2.43.5", self.upgrade)
        self.assertNotIn("n8n@2.44.3` ist eine Bugfix-Version", self.upgrade)


class HistorieTest(unittest.TestCase):
    def setUp(self) -> None:
        self.text = (ROOT / "docs" / "PR-KONSOLIDIERUNG-2026-10-26.md").read_text(
            encoding="utf-8"
        )

    def test_historie_nennt_altstand_als_abgeloest(self) -> None:
        # Der Altstand bleibt als Geschichte stehen – aber gekennzeichnet.
        self.assertIsNotNone(wache.RE_HISTORISCHER_N8N_TAG.search(self.text))
        self.assertIn("abgelöst", self.text)
        self.assertIn("tools/n8n/UPGRADE.md", self.text)
        fehler, _ok = wache.historie_pruefen(self.text)
        self.assertEqual(fehler, [])

    def test_unmarkierte_historie_feuert(self) -> None:
        sabotiert = self.text.replace("abgelöst", "ersetzt")
        self.assertNotEqual(sabotiert, self.text)
        fehler, _ = wache.historie_pruefen(sabotiert)
        self.assertTrue(any("abgelöst" in f for f in fehler), fehler)

    def test_historie_ohne_altstand_ist_sauber(self) -> None:
        fehler, _ = wache.historie_pruefen("# Konsolidierung\n\nKein n8n-Bezug.\n")
        self.assertEqual(fehler, [])


class GesamtbestandTest(unittest.TestCase):
    def test_bestand_pruefen_ist_gruen(self) -> None:
        code, fehler, _warnungen, _ok = wache.bestand_pruefen()
        self.assertEqual(code, 0, "\n".join(fehler))

    def test_upgrade_doku_pruefen_ist_gruen(self) -> None:
        fehler, _ok = wache.upgrade_doku_pruefen()
        self.assertEqual(fehler, [])


class WorkflowVerdrahtungTest(unittest.TestCase):
    """Die Wache ist nur eine Wache, wenn sie läuft (Muster wie beim Poppy-Gate)."""

    def test_sicherheits_wache_ruft_die_wache_auf(self) -> None:
        text = (ROOT / ".github/workflows/sicherheits-wache.yml").read_text(encoding="utf-8")
        self.assertIn("python3 scripts/n8n_schutz_wache.py --selftest", text)
        self.assertIn("python3 scripts/n8n_schutz_wache.py\n", text)
        self.assertIn("scripts.tests.test_n8n_schutz_wache", text)

    def test_testdatei_steht_in_beiden_pfadlisten(self) -> None:
        text = (ROOT / ".github/workflows/sicherheits-wache.yml").read_text(encoding="utf-8")
        self.assertEqual(
            text.count('      - "scripts/tests/test_n8n_schutz_wache.py"'), 2, "push und pull_request"
        )
        self.assertEqual(
            text.count('      - "scripts/n8n_schutz_wache.py"'), 2, "push und pull_request"
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
