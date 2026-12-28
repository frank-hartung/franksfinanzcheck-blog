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
6. Die Integrität der Host-Abnahme-Evidenz (`data/n8n_abnahmen/`) wird
   hart geprüft (Befund bei ungültiger/unvollständiger/durchgefallener
   Evidenz); bloßes Fehlen oder Veralten warnt hier nur – der harte Alarm
   läuft im eigenen Tageslauf (`--abnahme` in der n8n-Abnahme-Wache,
   Watch-Liste in alert-on-failure), damit die Quell-CI nicht dauerhaft
   für einen externen Betriebszustand rot ist.

Diese Tests halten fest: Der echte Bestand ist synchron, jede Sabotage
feuert genau die zuständige Regel, und die Wache läuft in der
Sicherheits-Wache (CI), sonst wäre sie eine Aussage ohne Wächter.
"""

from __future__ import annotations

import json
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


def _gueltige_evidenz(pin: str) -> dict:
    return {
        "schema": 1,
        "typ": "n8n-host-abnahme",
        "erstellt_am": "2026-12-28T10:00:00Z",
        "image_gepinnt": f"n8nio/n8n:{pin}",
        "checks": {
            "image_entspricht_pin": "bestanden",
            "keine_workflows_aktiv": "bestanden",
            "whisper_health": "bestanden",
            "ports_nicht_oeffentlich": "bestanden",
            "webhook_probe_ohne_secret": "nicht_konfiguriert",
            "webhook_probe_mit_secret": "nicht_konfiguriert",
        },
        "ergebnis": "bestanden",
    }


class AbnahmeGateTest(unittest.TestCase):
    def setUp(self) -> None:
        tag = wache.RE_N8N_IMAGE_TAG.search(lies("docker-compose.yml"))
        assert tag is not None
        self.pin = tag.group(1)

    def test_fehlende_evidenz_warned_nur(self) -> None:
        # Existenz ist kein harter CI-Befund mehr: eine Warnung hier, harter
        # Alarm erst im Tageslauf (--abnahme, naechster Test).
        fehler, warnungen, _ = wache.abnahme_werte_pruefen([], self.pin)
        self.assertEqual(fehler, [])
        self.assertTrue(warnungen)
        self.assertTrue(any("Keine Host-Abnahme-Evidenz" in w for w in warnungen), warnungen)

    def test_gueltige_evidenz_ist_gruen(self) -> None:
        fehler, warnungen, ok = wache.abnahme_werte_pruefen([_gueltige_evidenz(self.pin)], self.pin)
        self.assertEqual(fehler, [])
        self.assertEqual(warnungen, [])
        self.assertTrue(any("Host-Abnahme" in zeile for zeile in ok))

    def test_warnwerte_machen_evidenz_nicht_ungueltig(self) -> None:
        evidenz = _gueltige_evidenz(self.pin)
        evidenz["checks"]["keine_workflows_aktiv"] = "warnung:aktiv"
        evidenz["checks"]["whisper_health"] = "warnung:unbekannt"
        fehler, warnungen, _ = wache.abnahme_werte_pruefen([evidenz], self.pin)
        self.assertEqual(fehler, [])
        self.assertEqual(warnungen, [])

    def test_veraltete_evidenz_warnt_nur(self) -> None:
        evidenz = _gueltige_evidenz(self.pin)
        evidenz["image_gepinnt"] = "n8nio/n8n:0.0.0"
        fehler, warnungen, _ = wache.abnahme_werte_pruefen([evidenz], self.pin)
        self.assertEqual(fehler, [])
        self.assertTrue(any("veraltet" in w for w in warnungen), warnungen)

    def test_durchgefallene_evidenz_feuert(self) -> None:
        evidenz = _gueltige_evidenz(self.pin)
        evidenz["ergebnis"] = "nicht_bestanden"
        evidenz["checks"]["image_entspricht_pin"] = "fehler:bild_abweichung"
        fehler, _, _ = wache.abnahme_werte_pruefen([evidenz], self.pin)
        self.assertTrue(any("nicht bestanden" in f for f in fehler), fehler)

    def test_inkonsistente_evidenz_feuert(self) -> None:
        evidenz = _gueltige_evidenz(self.pin)
        evidenz["checks"]["ports_nicht_oeffentlich"] = "fehler:oeffentlich"
        fehler, _, _ = wache.abnahme_werte_pruefen([evidenz], self.pin)
        self.assertTrue(any("nicht bestanden" in f for f in fehler), fehler)

    def test_unvollstaendige_evidenz_feuert(self) -> None:
        evidenz = _gueltige_evidenz(self.pin)
        del evidenz["checks"]["whisper_health"]
        fehler, _, _ = wache.abnahme_werte_pruefen([evidenz], self.pin)
        self.assertTrue(any("unvollständig" in f for f in fehler), fehler)

    def test_vorlage_ist_keine_evidenz(self) -> None:
        vorlage = json.loads(lies("../../data/n8n_abnahmen/ABNAHME-VORLAGE.json"))
        self.assertTrue(vorlage["vorlage"])
        fehler, warnungen, ok = wache.abnahme_pruefen(self.pin)
        self.assertEqual(fehler, [])
        if ok:
            # Echte Evidenz liegt vor (Operator hat abgenommen) – dann ist
            # das Gate zu Recht grün; die Vorlage zählt trotzdem nicht mit.
            self.assertTrue(any("Host-Abnahme" in zeile for zeile in ok))
        else:
            self.assertTrue(
                any("Keine Host-Abnahme-Evidenz" in w for w in warnungen), warnungen
            )

    def test_neueste_evidenz_zaehlt(self) -> None:
        alt = _gueltige_evidenz(self.pin)
        alt["erstellt_am"] = "2026-12-28T09:00:00Z"
        alt["ergebnis"] = "nicht_bestanden"
        neu = _gueltige_evidenz(self.pin)
        fehler, warnungen, _ = wache.abnahme_werte_pruefen([neu, alt], self.pin)
        self.assertEqual(fehler, [])
        self.assertEqual(warnungen, [])


class AbnahmeTageslaufTest(unittest.TestCase):
    """Der ``--abnahme``-Modus: die Existenz-Pflicht als harter Alarm.

    Er ist der einzige Grund, warum die fehlende Evidenz die Quell-CI
    nicht stoeren darf: Er meldet sich taeglich ueber die
    n8n-Abnahme-Wache und alarmiert ueber alert-on-failure.
    """

    def setUp(self) -> None:
        tag = wache.RE_N8N_IMAGE_TAG.search(lies("docker-compose.yml"))
        assert tag is not None
        self.pin = tag.group(1)

    def test_abnahme_modus_existiert_im_skript(self) -> None:
        text = (ROOT / "scripts/n8n_schutz_wache.py").read_text(encoding="utf-8")
        self.assertIn('"--abnahme"', text)

    def test_abnahme_modus_ist_rot_ohne_evidenz_oder_gruen_damit(self) -> None:
        # Auf dem echten Bestand: Exit 1, solange keine gueltige Evidenz
        # zum Pin vorliegt; Exit 0 nur mit gruener Evidenz (Operator-Lauf).
        code = wache.main(["--abnahme"])
        fehler, warnungen, ok = wache.abnahme_pruefen(self.pin)
        if ok and not fehler and not warnungen:
            self.assertEqual(code, 0)
        else:
            self.assertEqual(code, 1)

    def test_tageslauf_workflow_und_alert_kette_sind_scharf(self) -> None:
        lauf = (ROOT / ".github/workflows/n8n-abnahme-wache.yml").read_text(
            encoding="utf-8")
        self.assertIn("name: n8n-Abnahme-Wache", lauf)
        self.assertIn('cron: "17 6 * * *"', lauf)
        self.assertIn("python3 scripts/n8n_schutz_wache.py --abnahme", lauf)
        self.assertIn("python3 scripts/n8n_schutz_wache.py --selftest", lauf)
        # Die Lauf-Zusammenfassung nennt dem Operator die Heilung wörtlich
        # (sie hängt am Lauf, den die Alert-Meldung verlinkt).
        self.assertIn('"$GITHUB_STEP_SUMMARY"', lauf)
        self.assertIn("bash tools/n8n/abschalten.sh --abnahme", lauf)
        # Ohne Watch-Listen-Eintrag bliebe der rote Tageslauf ungemeldet.
        alert = (ROOT / ".github/workflows/alert-on-failure.yml").read_text(
            encoding="utf-8")
        self.assertIn('- "n8n-Abnahme-Wache"', alert)
        # Eigener Rat statt des allgemeinen: Klasse und Textzweig der
        # Alerting-Kette muessen auf die Wache zeigen, sonst raet die
        # Meldung „API-Key abgelaufen“ an einem Operator-Schritt vorbei.
        self.assertIn("istN8nAbnahme", alert)
        self.assertIn("'n8n-abnahme'", alert)
        self.assertIn("Host-Abnahme", alert)


class HostTimerTest(unittest.TestCase):
    """Der optionale Host-Timer: kuenftige Abnahmen ohne Handlauf.

    Geprueft wird die Verdrahtung, nicht systemd selbst: Units und
    Runner existieren, der Runner misst mit ``--abnahme`` und pusht
    nur bestandene Evidenz und nur auf ausdrueckliche Aktivierung
    (fail-safe ohne Env-Datei und ohne Deploy-Key).
    """

    def _host_datei(self, name: str) -> str:
        return (ROOT / "tools" / "n8n" / "host" / name).read_text(encoding="utf-8")

    def test_units_und_runner_sind_vorhanden(self) -> None:
        host = ROOT / "tools" / "n8n" / "host"
        for name in ("host-abnahme.sh", "n8n-abnahme.service", "n8n-abnahme.timer"):
            self.assertTrue((host / name).is_file(), name)

    def test_runner_misst_und_pusht_nur_bestanden_auf_opt_in(self) -> None:
        text = self._host_datei("host-abnahme.sh")
        self.assertIn("bash tools/n8n/abschalten.sh --abnahme", text)
        self.assertIn("ABNAHME_PUSH", text)
        # Push-Politik: nur bei bestandener Abnahme (Exit-Code 0) ...
        self.assertIn('"$code" = "0"', text)
        # ... und ohne Env-Datei ist der Default aus (fail-safe).
        self.assertIn('"${ABNAHME_PUSH:-0}"', text)

    def test_timer_ist_taeglich_und_persistent(self) -> None:
        timer = self._host_datei("n8n-abnahme.timer")
        self.assertIn("OnCalendar=daily", timer)
        self.assertIn("Persistent=true", timer)
        service = self._host_datei("n8n-abnahme.service")
        self.assertIn("host-abnahme.sh", service)


class GesamtbestandTest(unittest.TestCase):
    def test_bestand_pruefen_ist_gruen(self) -> None:
        code, fehler, _warnungen, _ok = wache.bestand_pruefen()
        # Fehlende/veraltete Evidenz ist nur eine Warnung (Alarm im
        # Tageslauf); die Quell-CI prueft die Integritaet. Code muss 0 sein.
        self.assertEqual(code, 0, "\n".join(fehler))
        self.assertEqual(fehler, [])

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
