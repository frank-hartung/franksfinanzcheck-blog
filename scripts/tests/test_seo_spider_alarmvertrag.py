#!/usr/bin/env python3
"""Vertrag zwischen Melder und Klassifizierer des Live-SEO-Crawls (WF-6BCB / #1399).

Der central alerts (`.github/workflows/alert-on-failure.yml`) deutet rote Läufe
über `scripts/alert_seo_crawl_diagnose.cjs`. Diese Datei prüft, dass der Spider
und der Deuter dieselbe Sprache reden – über die echte Ausgabe, nicht über
nachgetippte Muster. Zwei getrennte Kopien einer Grammatik sind genau der
Fehler, der fünf Wochen lang „API-Key abgelaufen\" meldete, während im Log
„404 /cdn-cgi/l/email-protection\" stand.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import seo_spider  # noqa: E402


def _annotationen(herkunft, bilanz_werte):
    """::error::- und ::notice::-Zeilen, die der Spider wirklich schreibt."""
    puffer = StringIO()
    with redirect_stdout(puffer):
        seo_spider._ci_meldungen(herkunft, bilanz_werte)
    out = []
    for zeile in puffer.getvalue().splitlines():
        for stufe in ("error", "warning", "notice"):
            prefix = f"::{stufe}::"
            if zeile.startswith(prefix):
                out.append({"annotation_level": stufe, "message": zeile[len(prefix):]})
    return out


def _klasse(annotationen):
    """Die Klassenliste aus dem echten Parser – Node verlässt sich darauf."""
    node = shutil.which("node")
    if not node:
        raise unittest.SkipTest("Node fehlt lokal; der GitHub-Runner führt die Prüfung aus")
    with tempfile.TemporaryDirectory() as ordner:
        datei = Path(ordner, "annotationen.json")
        datei.write_text(json.dumps(annotationen, ensure_ascii=False), encoding="utf-8")
        probe = Path(ordner, "probe.cjs")
        probe.write_text(
            "const fs = require('fs');\n"
            "const { parseSeoCrawlAnnotation } = require(process.argv[2]);\n"
            "const treffer = parseSeoCrawlAnnotation(JSON.parse(fs.readFileSync(process.argv[3], 'utf8')));\n"
            "process.stdout.write(JSON.stringify(treffer || { klasse: 'UNBELEGT' }));\n",
            encoding="utf-8",
        )
        proc = subprocess.run([node, str(probe), str(ROOT / "scripts" / "alert_seo_crawl_diagnose.cjs"), str(datei)],
                              capture_output=True, text=True, timeout=60, cwd=ROOT)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        return json.loads(proc.stdout)


BEFUND_GRUND = {
    "seiten": 154, "befundseiten": 20, "fehler": 1, "verbindungsfehler": 0, "http_fehler": 1,
    "bot_pruefungen": 0, "blockiert": False, "blockgrund": "", "cdn_routen": 108,
    "cdn_endpunkte": 1, "ausgeschlossen": 0, "verschleierte_adressen": 1, "zeiten": 154,
}
BLOCK_GRUND = dict(BEFUND_GRUND, fehler=154, http_fehler=154, bot_pruefungen=154,
                   blockiert=True, blockgrund="cloudflare-challenge", cdn_routen=0, cdn_endpunkte=0,
                   verschleierte_adressen=0)


class MelderGrammatik(unittest.TestCase):
    def test_befund_annotation_wird_als_befund_gelesen(self):
        herkunft = [{"status": "404", "url": "https://franksfinanzcheck.de/cdn-cgi/l/email-protection",
                     "befund": "HTTP error", "quellen": ["https://franksfinanzcheck.de/impressum/"]}]
        diagnose = _klasse(_annotationen(herkunft, BEFUND_GRUND))
        self.assertEqual(diagnose["klasse"], "BEFUND")
        self.assertIn("email-protection", json.dumps(diagnose, ensure_ascii=False))

    def test_blockier_annotation_wird_als_stoerung_des_messwegs_gelesen(self):
        diagnose = _klasse(_annotationen([], BLOCK_GRUND))
        self.assertEqual(diagnose["klasse"], "BLOCKIERT")

    def test_blockiert_ohne_bot_pruefung_ist_kein_gruener_lauf(self):
        werte = dict(BLOCK_GRUND, bot_pruefungen=0, blockgrund="kein Messergebnis")
        diagnose = _klasse(_annotationen([], werte))
        self.assertEqual(diagnose["klasse"], "BLOCKIERT")
        self.assertIn("keine einzige Antwort", diagnose["text"])

    def test_werkzeug_annotation_ueber_allem_steht(self):
        werte = dict(BEFUND_GRUND)
        annotationen = [{"annotation_level": "failure",
                         "message": "Spider-Werkzeugfehler (KeyError): 'issues'"}] + \
                        _annotationen([{"status": "500", "url": "https://franksfinanzcheck.de/x/",
                                        "befund": "HTTP error", "quellen": []}], werte)
        self.assertEqual(_klasse(annotationen)["klasse"], "WERKZEUG")

    def test_cdn_hinweis_allein_erfindet_keine_ursache(self):
        werte = dict(BEFUND_GRUND, fehler=0, http_fehler=0)
        self.assertEqual(_klasse(_annotationen([], werte))["klasse"], "UNBELEGT")


class ExitCodes(unittest.TestCase):
    def test_blockierter_lauf_darf_nicht_gruen_enden(self):
        self.assertEqual(seo_spider.entscheidung({"blocked": True, "bot_challenges": 3, "timed_out": False,
                                                  "pages": []}, False), seo_spider.BLOCKED_EXIT)

    def test_befund_nur_mit_scharfem_gate(self):
        report = {"blocked": False, "bot_challenges": 0, "timed_out": False,
                  "pages": [{"url": "https://x/", "status": 404, "issues": "HTTP error"}]}
        self.assertEqual(seo_spider.entscheidung(report, True), seo_spider.FINDING_EXIT)
        self.assertEqual(seo_spider.entscheidung(report, False), 0)

    def test_zusammenfassung_ueberspringt_cdn_route_nicht_stumm(self):
        report = {"pages": [{"url": "https://x/", "status": 200, "issues": "", "infrastructure_links": 1,
                             "excluded_links": 0, "obfuscated_emails": ["a@b.de"], "elapsed_ms": 4}],
                  "links": [], "infrastructure_urls": ["https://x/cdn-cgi/l/email-protection"],
                  "infrastructure_links": 1, "excluded_urls": [], "exclude_patterns": [],
                  "emails_obfuscated": ["a@b.de"], "bot_challenges": 0, "blocked": False, "block_reason": ""}
        text = seo_spider.zusammenfassung(report, [])
        self.assertIn("CDN-Routen nicht gecrawlt", text)
        self.assertIn("1 verschleierte E-Mail-Adresse", text)
        self.assertNotIn("Fehlerhafte URLs", text)


class WorkflowVertrag(unittest.TestCase):
    def setUp(self):
        self.workflow = (ROOT / ".github" / "workflows" / "seo-spider-weekly.yml").read_text(encoding="utf-8")
        self.parser = (ROOT / "scripts" / "alert_seo_crawl_diagnose.cjs").read_text(encoding="utf-8")
        self.melder = (ROOT / ".github" / "workflows" / "alert-on-failure.yml").read_text(encoding="utf-8")

    def test_wochenlauf_uebergibt_zusammenfassung_und_trennt_exit_3(self):
        self.assertIn("--github-summary", self.workflow)
        self.assertIn("-ne 3", self.workflow)          # nur der blockierte Lauf wird wiederholt
        self.assertIn("Vorbericht der letzten Woche laden", self.workflow)
        self.assertIn("timeout-minutes: 30", self.workflow)

    def test_alarm_kenne_alle_vier_klassen(self):
        for klasse in ("live-crawl-befund", "live-crawl-blockiert", "live-crawl-werkzeug", "live-crawl-unbelegt"):
            self.assertIn(f"runbookKlasse === '{klasse}'", self.melder, f"Rat für {klasse} fehlt")
        self.assertIn("const istSeoCrawl = wfName === 'Wöchentlicher Live-SEO-Crawl';", self.melder)
        self.assertIn("scripts/alert_seo_crawl_diagnose.cjs", self.melder)
        self.assertIn("### Diagnose des Live-Crawls", self.melder)

    def test_kein_schluessel_rat_in_den_vier_klassen(self):
        # Der allgemeine Rat („API-Key abgelaufen\", „GitHub-Ausfall\", „neu
        # starten\") traf diesen Workflow nie – er darf in keinem seiner vier
        # Runbooks zurückkehren. Der Abschnitt wird begrenzt: von der ersten
        # live-crawl-Klasse bis zum web-vitals-Zweig dahinter.
        start = self.melder.index("runbookKlasse === 'live-crawl-befund'")
        ende = self.melder.index("runbookKlasse.startsWith('web-vitals-')", start)
        abschnitt = self.melder[start:ende]
        self.assertGreater(abschnitt.count("runbookKlasse === 'live-crawl-"), 3)
        for verboten in ("API-Key abgelaufen", "githubstatus.com", "GROQ", "Run workflow"):
            self.assertNotIn(verboten, abschnitt, f"veralteter Rat im Live-Crawl-Runbook: {verboten}")

    def test_parser_und_parser_test_existieren(self):
        self.assertTrue((ROOT / "scripts" / "tests" / "alert_seo_crawl_diagnose.test.cjs").is_file())
        self.assertIn("KLASSEN = new Set(['WERKZEUG', 'BLOCKIERT', 'BEFUND'])", self.parser)


if __name__ == "__main__":
    unittest.main()
