#!/usr/bin/env python3
"""Tests der security.txt-Wache (scripts/security_txt_gate.py).

Hintergrund (01.12.2026): Cloudflares Insight „Konfigurieren Sie das
Security.txt Ihrer Website" stand offen, obwohl die Datei live war – offen
waren der Alt-Pfad `/security.txt` (404), der Lebenszyklus (Expires) und die
Zwei-Wahrheiten-Gefahr des Cloudflare-Managed-Eintrags, der am Edge VOR dem
Origin antwortet. Diese Tests frieren die drei Verträge der Wache ein:

  QUELLE   RFC-9116-Kerne inkl. Ablaufklassen (60/90/400 Tage).
  SPIEGEL  byte-identischer Alt-Pfad + Fristenspiegel im Rechtskalender.
  LIVE     semantischer Vergleich gegen die Repo-Datei; Formatfreiheiten
           (Datumsformat, Reihenfolge, Leerzeichen) sind kein Drift.

Dazu kommen die Bestandsverträge: DIE REALEN DATEIEN MÜSSEN ZUEINANDER
PASSEN (Quelle == Spiegel, faellig_am == Expires, SECURITY.md trägt die
Anker-Zielüberschrift des Acknowledgments-Felds) und die Workflow-Verdrahtung
(Sicherheits-Wache ruft die Wache auf und nennt sie im Trigger-Filter, W1/W3
der Trigger-Wache). Läuft deterministisch ohne Netz, außer den ausdrücklich
als subprocess markierten CLI-Tests.

`python3 -m unittest scripts.tests.test_security_txt_gate`
"""
from __future__ import annotations

import datetime as dt
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import security_txt_gate as gate  # noqa: E402

try:
    import yaml  # noqa: F401
except ImportError:  # pragma: no cover - lokal ohne requirements-ci
    yaml = None

REPO = Path(__file__).resolve().parents[2]
SICHERHEITS_WACHE = REPO / ".github" / "workflows" / "sicherheits-wache.yml"
PUBLICATION = REPO / ".github" / "workflows" / "publication-reliability-tests.yml"
JETZT = dt.datetime(2026, 12, 1, tzinfo=dt.timezone.utc)


def offline(text: str, *, spiegel_text: str | None = None, lader=None, jetzt=JETZT):
    lader = lader or (lambda: [{"id": gate.FRIST_ID, "faellig_am": "2027-10-01"}])
    with tempfile.TemporaryDirectory() as tmp:
        quelle = Path(tmp) / "well-known.txt"
        spiegel = Path(tmp) / "root.txt"
        quelle.write_text(text, encoding="utf-8")
        spiegel.write_text(text if spiegel_text is None else spiegel_text, encoding="utf-8")
        return gate.offline_pruefen(jetzt=jetzt, quelle=quelle, spiegel=spiegel,
                                    lader=lader)


GUT = gate.GUTE_DATEI


class ParserUndNormalisierung(unittest.TestCase):
    def test_parse_kennt_kommentare_und_feldnamen_casefrei(self) -> None:
        felder, fehler = gate.parse("# c\nCONTACT: mailto:a@b.de\n\nexpires: x\n")
        self.assertEqual(fehler, [])
        self.assertEqual(felder["contact"], ["mailto:a@b.de"])
        self.assertEqual(felder["expires"], ["x"])

    def test_parse_meldet_zeile_ohne_trennzeichen(self) -> None:
        _, fehler = gate.parse("Kein Trennzeichen\n")
        self.assertEqual(len(fehler), 1)

    def test_datumsformat_und_reihenfolge_sind_kein_drift(self) -> None:
        a = gate.vergleichsform(gate.parse(GUT)[0])
        gedreht = GUT.replace("2027-10-01T00:00:00.000Z", "2027-10-01T02:00:00+02:00")
        gedreht = gedreht.replace("de, en", "en, de").replace(
            "Contact: mailto:kontakt@franksfinanzcheck.de\n", "")
        gedreht = gedreht.replace(
            "Contact: https://github.com/frank-hartung/franksfinanzcheck-blog/security/advisories/new",
            "Contact: mailto:kontakt@franksfinanzcheck.de\n"
            "Contact: https://github.com/frank-hartung/franksfinanzcheck-blog/security/advisories/new")
        b = gate.vergleichsform(gate.parse(gedreht)[0])
        self.assertEqual(a, b)

    def test_wertanderung_ist_drift(self) -> None:
        a = gate.vergleichsform(gate.parse(GUT)[0])
        b = gate.vergleichsform(gate.parse(
            GUT.replace("mailto:kontakt@franksfinanzcheck.de", "mailto:x@y.de"))[0])
        self.assertNotEqual(a["contact"], b["contact"])

    def test_parse_zeit_verlangt_streng_fuer_die_quelle(self) -> None:
        _, streng = gate.parse_zeit("2027-10-01T00:00:00.000Z")
        self.assertTrue(streng)
        zeit, streng = gate.parse_zeit("2027-10-01")
        self.assertFalse(streng)
        self.assertEqual(zeit, dt.datetime(2027, 10, 1, tzinfo=dt.timezone.utc))
        self.assertEqual(gate.parse_zeit("Quatsch"), (None, False))


class AblaufKlassen(unittest.TestCase):
    def _mit_ablauf(self, wert: str, faellig: str) -> dict:
        return offline(GUT.replace("2027-10-01T00:00:00.000Z", wert),
                       lader=lambda: [{"id": gate.FRIST_ID, "faellig_am": faellig}])

    def test_abgelaufen_ist_befund(self) -> None:
        ergebnis = self._mit_ablauf("2026-11-01T00:00:00.000Z", "2026-11-01")
        self.assertEqual(ergebnis["klasse"], "BEFUND")
        self.assertTrue(any("abgelaufen" in b for b in ergebnis["befunde"]))

    def test_unter_60_tagen_ist_befund(self) -> None:
        ergebnis = self._mit_ablauf("2027-01-15T00:00:00.000Z", "2027-01-15")
        self.assertEqual(ergebnis["klasse"], "BEFUND")
        self.assertTrue(any("läuft in" in b for b in ergebnis["befunde"]))

    def test_60_bis_90_tage_sind_nur_hinweis(self) -> None:
        ergebnis = self._mit_ablauf("2027-02-15T00:00:00.000Z", "2027-02-15")
        self.assertEqual(ergebnis["klasse"], "OK")
        self.assertTrue(any("einplanen" in h for h in ergebnis["hinweise"]))

    def test_ueber_400_tage_sind_hinweis(self) -> None:
        ergebnis = self._mit_ablauf("2028-06-01T00:00:00.000Z", "2028-06-01")
        self.assertTrue(any("so kurz wie möglich" in h for h in ergebnis["hinweise"]))

    def test_ohne_zeitzone_ist_befund(self) -> None:
        ergebnis = self._mit_ablauf("2027-10-01", "2027-10-01")
        self.assertTrue(any("Uhrzeit und Zeitzone" in b for b in ergebnis["befunde"]))

    def test_doppeltes_und_fehlendes_expires(self) -> None:
        doppelt = offline(GUT + "Expires: 2027-10-01T00:00:00.000Z\n")
        self.assertTrue(any("genau einmal" in b for b in doppelt["befunde"]))
        fehlt = offline(GUT.replace("Expires: 2027-10-01T00:00:00.000Z\n", ""))
        self.assertTrue(any("genau einmal" in b for b in fehlt["befunde"]))


class SpiegelUndFristenspiegel(unittest.TestCase):
    def test_spiegel_muss_byte_identisch_sein(self) -> None:
        ergebnis = offline(GUT, spiegel_text=GUT.replace("de, en", "de,en"))
        self.assertEqual(ergebnis["klasse"], "BEFUND")
        self.assertTrue(any("byte-identisch" in b for b in ergebnis["befunde"]))

    def test_fehlender_spiegel_ist_befund(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            quelle = Path(tmp) / "q.txt"
            quelle.write_text(GUT, encoding="utf-8")
            ergebnis = gate.offline_pruefen(jetzt=JETZT, quelle=quelle,
                                            spiegel=Path(tmp) / "fehlt.txt",
                                            lader=lambda: [
                                                {"id": gate.FRIST_ID, "faellig_am": "2027-10-01"}])
        self.assertTrue(any("Spiegel fehlt" in b for b in ergebnis["befunde"]))

    def test_fristenspiegel_muss_passen(self) -> None:
        drift = offline(GUT, lader=lambda: [
            {"id": gate.FRIST_ID, "faellig_am": "2027-09-01"}])
        self.assertTrue(any("Fristenspiegel driftet" in b for b in drift["befunde"]))
        ohne = offline(GUT, lader=lambda: [])
        self.assertEqual(ohne["klasse"], "BEFUND")
        # Gleicher Tag, anderes Format: OK
        gut = offline(GUT, lader=lambda: [
            {"id": gate.FRIST_ID, "faellig_am": "2027-10-01"}])
        self.assertEqual(gut["klasse"], "OK")

    def test_fehlendes_yaml_ist_stoerung_kein_befund(self) -> None:
        def kaputt():
            raise RuntimeError("PyYAML fehlt")
        ergebnis = offline(GUT, lader=kaputt)
        self.assertEqual(ergebnis["klasse"], "STOERUNG")
        self.assertFalse(any("byte-identisch" in b for b in ergebnis["befunde"]))


class LiveVergleich(unittest.TestCase):
    def _live(self, holen):
        return gate.live_pruefen(holen=holen, pausen=(), schlaf=lambda _: None)

    def test_identische_auslieferung_ist_ok(self) -> None:
        ergebnis = self._live(lambda url, **k: (200, GUT))
        self.assertEqual(ergebnis["klasse"], "OK")

    def test_formatfreiheiten_bleiben_gruen(self) -> None:
        text = GUT.replace("2027-10-01T00:00:00.000Z", "2027-10-01T00:00:00Z")
        ergebnis = self._live(lambda url, **k: (200, text))
        self.assertEqual(ergebnis["klasse"], "OK", ergebnis["befunde"])

    def test_drift_wird_benannt(self) -> None:
        text = GUT.replace("de, en", "de, fr")
        ergebnis = self._live(lambda url, **k: (200, text))
        self.assertEqual(ergebnis["klasse"], "BEFUND")
        self.assertTrue(any("preferred-languages" in b for b in ergebnis["befunde"]))

    def test_http_404_ist_gemessener_befund(self) -> None:
        ergebnis = self._live(lambda url, **k: (404, "Not Found"))
        self.assertEqual(ergebnis["klasse"], "BEFUND")
        self.assertTrue(any("404" in b for b in ergebnis["befunde"]))

    def test_netzausfall_ist_stoerung_kein_befund(self) -> None:
        def tot(url, **k):
            raise OSError("kein Netz")
        ergebnis = self._live(tot)
        self.assertEqual(ergebnis["klasse"], "STOERUNG")
        self.assertEqual(ergebnis["befunde"], [])

    def test_teilweise_ist_teilweise(self) -> None:
        def halb(url, **k):
            if "www" in url:
                raise OSError("weg")
            return 200, GUT
        self.assertEqual(self._live(halb)["klasse"], "TEILWEISE")

    def test_repo_befund_bleibt_befund(self) -> None:
        repo = offline(GUT.replace("2027-10-01T00:00:00.000Z", "2027-01-15T00:00:00.000Z"),
                       lader=lambda: [{"id": gate.FRIST_ID, "faellig_am": "2027-01-15"}])
        live = self._live(lambda url, **k: (200, GUT))
        self.assertEqual(gate.klasse_bestimmen(repo, live), "BEFUND")


class BestandVertraege(unittest.TestCase):
    """Die realen Dateien des Repos müssen zueinander passen – sonst hätte
    die Wache nur schöne Gegenproben und einen faulen Bestand."""

    def test_quelle_und_spiegel_sind_identisch(self) -> None:
        self.assertTrue(gate.QUELLE.is_file())
        self.assertTrue(gate.SPIEGEL.is_file())
        self.assertEqual(gate.QUELLE.read_bytes(), gate.SPIEGEL.read_bytes())

    def test_bestand_ist_offline_gruen(self) -> None:
        ergebnis = gate.offline_pruefen(jetzt=JETZT)
        self.assertEqual(ergebnis["klasse"], "OK", ergebnis["befunde"])

    def test_canonical_konstante_stimmt_mit_der_datei(self) -> None:
        felder, _ = gate.parse(gate.QUELLE.read_text(encoding="utf-8"))
        self.assertEqual(felder["canonical"], [gate.CANONICAL])

    @unittest.skipIf(yaml is None, "PyYAML nicht installiert (requirements-ci)")
    def test_fristenkalender_spiegelt_expires(self) -> None:
        felder, _ = gate.parse(gate.QUELLE.read_text(encoding="utf-8"))
        zeit, _ = gate.parse_zeit(felder["expires"][0])
        self.assertIsNotNone(zeit)
        daten = yaml.safe_load((REPO / "data" / "recht-fristen.yaml").read_text(encoding="utf-8"))
        eintraege = [f for f in daten["fristen"] if f["id"] == gate.FRIST_ID]
        self.assertEqual(len(eintraege), 1, f"Frist {gate.FRIST_ID} muss genau einmal im "
                                            "Rechtskalender stehen.")
        self.assertEqual(str(eintraege[0]["faellig_am"]), zeit.date().isoformat())

    def test_acknowledgments_ziel_existiert_in_security_md(self) -> None:
        felder, _ = gate.parse(gate.QUELLE.read_text(encoding="utf-8"))
        ziel = felder["acknowledgments"][0]
        self.assertIn("/security/policy", ziel,
                      "Acknowledgments soll auf die Sicherheitsrichtlinie zeigen.")
        self.assertIn("#", ziel, "Acknowledgments braucht einen Anker auf die Dank-Sektion.")
        anker = ziel.split("#", 1)[1]
        ueberschriften = [z.strip().lstrip("#").strip().lower().replace(" ", "-")
                          for z in (REPO / "SECURITY.md").read_text(encoding="utf-8").splitlines()
                          if z.startswith("#")]
        self.assertIn(anker, ueberschriften,
                      f"Acknowledgments-Ziel #{anker} zeigt auf keine SECURITY.md-Überschrift.")


class WorkflowVerdrahtung(unittest.TestCase):
    """W1/W3 der Trigger-Wache: aufgerufene Prüfer müssen im Filter stehen,
    push und pull_request tragen dieselbe Liste."""

    def _listen(self, pfad: Path) -> tuple[list[str], list[str], str]:
        import re
        text = pfad.read_text(encoding="utf-8")

        def block(ereignis: str) -> list[str]:
            muster = re.search(
                rf"^  {ereignis}:\n(?:.*\n)*?    paths:\n((?:      - .*\n|      #.*\n|      #\n)*)",
                text, re.MULTILINE)
            self.assertIsNotNone(muster, f"{pfad.name}: {ereignis}-Pfade nicht gefunden")
            return re.findall(r"^      - ['\"]?(.+?)['\"]?\s*$", muster.group(1), re.MULTILINE)

        return block("push"), block("pull_request"), text

    def test_sicherheits_wache_ruft_die_gate_und_listet_beide_dateien(self) -> None:
        push, pr, text = self._listen(SICHERHEITS_WACHE)
        self.assertIn("scripts/security_txt_gate.py", push)
        self.assertIn("scripts/tests/test_security_txt_gate.py", push)
        self.assertEqual(set(push), set(pr), "push/pull_request-Pfade müssen symmetrisch sein (W3)")
        self.assertIn("python3 scripts/security_txt_gate.py --selftest", text)
        self.assertIn("python3 scripts/security_txt_gate.py --offline", text)
        self.assertIn("python3 -m unittest scripts.tests.test_security_txt_gate", text)
        self.assertIn("security.txt live", text, "der Live-Schritt muss im Workflow stehen")

    def test_publication_suite_laeuft_auch_bei_rechtskalender(self) -> None:
        push, pr, _ = self._listen(PUBLICATION)
        self.assertIn("data/recht-fristen.yaml", push)
        self.assertIn("data/recht-fristen.yaml", pr)
        self.assertEqual(set(push), set(pr), "push/pull_request-Pfade müssen symmetrisch sein (W3)")


class CliUndSelbsttest(unittest.TestCase):
    def test_selbsttest_laeuft_gruen(self) -> None:
        lauf = subprocess.run([sys.executable, gate.__file__, "--selftest"],
                              capture_output=True, text=True, timeout=120)
        self.assertEqual(lauf.returncode, 0, lauf.stdout + lauf.stderr)

    def test_offline_liefert_exit_0_auf_dem_bestand(self) -> None:
        if yaml is None:
            self.skipTest("PyYAML nicht installiert (requirements-ci)")
        lauf = subprocess.run([sys.executable, gate.__file__, "--offline"],
                              capture_output=True, text=True, timeout=120)
        self.assertEqual(lauf.returncode, 0, lauf.stdout + lauf.stderr)

    def test_md_schreibt_den_bericht(self) -> None:
        if yaml is None:
            self.skipTest("PyYAML nicht installiert (requirements-ci)")
        with tempfile.TemporaryDirectory() as tmp:
            ziel = Path(tmp) / "bericht.md"
            lauf = subprocess.run(
                [sys.executable, gate.__file__, "--offline", "--md", str(ziel)],
                capture_output=True, text=True, timeout=120)
            self.assertEqual(lauf.returncode, 0, lauf.stdout + lauf.stderr)
            self.assertIn("security.txt-Wache", ziel.read_text(encoding="utf-8"))

    def test_befund_liefert_exit_1(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            kaputt = Path(tmp) / "q.txt"
            kaputt.write_text("# leer\n", encoding="utf-8")
            ergebnis = gate.offline_pruefen(jetzt=JETZT, quelle=kaputt,
                                            spiegel=kaputt,
                                            lader=lambda: [
                                                {"id": gate.FRIST_ID, "faellig_am": "2027-10-01"}])
        self.assertEqual(gate.KLASSEN[ergebnis["klasse"]], 1)


if __name__ == "__main__":
    unittest.main()
