#!/usr/bin/env python3
"""Vertrag zwischen Anleitung und Code (Befund P3, 13.12.2026).

Die Anleitung nannte Secrets, die kein Workflow liest (`SMTP_HOST` statt
`NEWSLETTER_SMTP_HOST`) – wer der Anleitung folgte, hatte SMTP still nicht
konfiguriert. Zusätzlich war die Secret-Tabelle durch einen Absatz
mittendrin zerbrochen (die Zeilen für Hash-Key und SMTP wurden als Text
gerendert, nicht als Tabellenzeilen).

Dieser Test hält beides fest:
  1. Jede Variable, die die Anleitung als Secret/Variable im
     Newsletter-Setup nennt, wird von mindestens einem Workflow gelesen
     (oder ist ausdrücklich als extern belegt markiert).
  2. Die Tabelle in Schritt 4 bleibt eine Tabelle: zwischen Kopfzeile und
     letzter Zeile steht keine Leerzeile und kein Absatz.
  3. Die Rechner-Anleitung nennt alle Typen, die der Shortcode kennt.
"""
from __future__ import annotations

import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ANLEITUNG = ROOT / "docs" / "ANLEITUNG-NEWSLETTER-EIGENBETRIEB.md"
RECHNER_ANLEITUNG = ROOT / "docs" / "ANLEITUNG-RECHNER.md"
WORKFLOWS = ROOT / ".github" / "workflows"
SHORTCODE = ROOT / "layouts" / "shortcodes" / "rechner.html"

# Namen, die bewusst NICHT in einem Workflow stehen: Secrets des Workers
# (Cloudflare-seitig) oder reine Dokumentations-/Betriebsgrößen.
AUSNAHMEN = {
    "EXPORT_KEY",
    "EXPORT_KEY_WRITE",
    "TURNSTILE_SECRET",
    "TURNSTILE_SITEKEY",
    "KV_NAMESPACE_ID_ABO",
    "CF_WORKERS_DEPLOY_TOKEN",
    "CLOUDFLARE_ACCOUNT_ID",
    "NEWSLETTER_WORKER_EXPORT_KEY",  # = EXPORT_KEY, steht als Secret im Workflow
    "NEWSLETTER_WORKER_WRITE_KEY",
}


def _workflow_texte() -> str:
    return "\n".join(p.read_text(encoding="utf-8") for p in sorted(WORKFLOWS.glob("*.yml")))


class NewsletterAnleitungVertrag(unittest.TestCase):
    def setUp(self):
        self.text = ANLEITUNG.read_text(encoding="utf-8")
        self.workflows = _workflow_texte()

    def test_schritt4_tabelle_ist_nicht_zerrissen(self):
        start = self.text.index("### Schritt 4")
        ende = self.text.index("### Schritt 5")
        block = self.text[start:ende]
        zeilen = [z for z in block.splitlines() if z.startswith("|")]
        self.assertGreaterEqual(len(zeilen), 8, "die Secret-Tabelle fehlt oder ist zu kurz")
        # Zwischen erster und letzter Tabellenzeile darf keine Nicht-Tabelle stehen.
        erste = next(i for i, z in enumerate(block.splitlines()) if z.startswith("|"))
        letzte = max(i for i, z in enumerate(block.splitlines()) if z.startswith("|"))
        dazwischen = [
            z for z in block.splitlines()[erste:letzte + 1]
            if z.strip() and not z.startswith("|")
        ]
        self.assertEqual([], dazwischen,
                         f"Absatz/Trennzeile mitten in der Tabelle: {dazwischen[:2]}")

    def test_keine_veralteten_smtp_namen(self):
        """SMTP-Namen ohne NEWSLETTER_-Präfix liest kein Workflow (Befund P3)."""
        treffer = [
            m.group(0) for m in re.finditer(r"SMTP_(HOST|PORT|USER|PASS)", self.text)
            if not self.text[max(0, m.start() - 11):m.start()].endswith("NEWSLETTER_")
        ]
        self.assertEqual([], treffer,
                         "SMTP-Namen ohne NEWSLETTER_-Präfix werden von keinem "
                         "Workflow gelesen – richtig ist NEWSLETTER_SMTP_*")

    def test_jede_genannte_variable_existiert_im_workflow(self):
        genannt = set(re.findall(r"`(NEWSLETTER_[A-Z0-9_]+)`", self.text))
        genannt |= set(re.findall(r"`(RESEND_API_KEY)`", self.text))
        fehlend = sorted(
            name for name in genannt
            if name not in AUSNAHMEN and name not in self.workflows
        )
        self.assertEqual([], fehlend,
                         "Die Anleitung nennt Variablen, die kein Workflow liest: "
                         f"{fehlend}")

    def test_hash_schluessel_pflicht_ist_dokumentiert(self):
        self.assertIn("NEWSLETTER_HASH_KEY", self.text)
        self.assertRegex(self.text, r"ohne stabilen Schl|ohne .*Hash-Schlüssel|Hash-Schlüssel ist Pflicht")

    def test_nachgang_takt_ist_dokumentiert(self):
        lifecycle = (WORKFLOWS / "newsletter-lifecycle.yml").read_text(encoding="utf-8")
        self.assertIn('cron: "37 * * * *"', lifecycle,
                      "GitHub-Cron muss versetzt zum Worker-Takt (:37) laufen")
        self.assertNotIn("17 * * * *", lifecycle)


class RechnerAnleitungVertrag(unittest.TestCase):
    def test_anleitung_nennt_alle_shortcode_typen(self):
        shortcode = SHORTCODE.read_text(encoding="utf-8")
        typen = set(re.findall(r'eq \$typ "([a-z0-9-]+)"', shortcode))
        self.assertGreaterEqual(len(typen), 5)
        anleitung = RECHNER_ANLEITUNG.read_text(encoding="utf-8")
        fehlend = sorted(t for t in typen if f"`{t}`" not in anleitung)
        self.assertEqual([], fehlend, f"Rechner-Anleitung nennt nicht: {fehlend}")

    def test_rechner_suite_ist_in_der_ci_verdrahtet(self):
        e2e = (WORKFLOWS / "e2e.yml").read_text(encoding="utf-8")
        self.assertIn("npm run test:rechner", e2e,
                      "tools/ff-rechner.test.cjs muss in der CI laufen (Befund P3)")
        paket = (ROOT / "package.json").read_text(encoding="utf-8")
        self.assertIn('"test:rechner"', paket)


if __name__ == "__main__":
    unittest.main()
