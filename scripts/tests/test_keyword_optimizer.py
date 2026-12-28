#!/usr/bin/env python3
"""Regressionstests des Description-Schreibers (scripts/keyword_optimizer.py).

WF-7B6B / #925 (29.10.2026): Dieser Schreiber legte am 27.10.2026
„DSL Hacks: " vor eine passende Description – 153 Zeichen, 1011 px. Sein
eigenes Limit (160 Zeichen) ließ das durch, das Snippet-Gate des Marktes
(155 Zeichen / 985 px) nicht. Der nächtliche E2E-Lauf fand es 15 Stunden
später. Diese Tests halten fest, was seitdem gilt:

  · die Grenzen kommen aus der SSOT (serp_limits), nicht aus dem Schreiber,
  · der #925-Fall wird geheilt statt reproduziert,
  · die Heilung ist idempotent,
  · was nicht ins Fenster passt, wird nicht geschrieben.

24.12.2026: Der Heiler setzte „{Keyword} im Check: " vor vier frisch redigierte
Einstiege. Seitdem gilt zusätzlich: Der erste Absatz wird geprüft und gemeldet,
aber nie umgeschrieben. Und das Kernwort zählt auch am Ende eines Kompositums
(„Gaspreisgarantie" trägt „Preisgarantie").

28.12.2026 (#1691): Die Entscheidung aus #1691 ist umgesetzt – `heal_density`
setzt keine Dichte-Schablonen mehr ein (nur Audit-Befund), entfernt aber
vorhandene Schablonen und plaintextige „im Check:"-Stempel. Der Einstieg
bleibt bis auf den entfernten Stempel wörtlich stehen.

Aufruf: python3 -m unittest scripts.tests.test_keyword_optimizer
"""
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import keyword_optimizer as ko  # noqa: E402
import serp_limits as sl  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

VORFALL_925 = ("WLAN-Verstärker oder Mesh-WLAN? So findest du 2026 heraus, "
               "was dein Zuhause wirklich braucht – mit klaren Kosten und "
               "einer Entscheidungshilfe.")


class SsotBindung(unittest.TestCase):
    def test_grenzen_kommen_aus_der_ssot(self):
        self.assertIs(ko.serp_limits, sl)
        self.assertEqual((ko.DESC_MIN, ko.DESC_MAX),
                         (sl.DESC_MIN_ZEICHEN, sl.DESC_MAX_ZEICHEN))
        self.assertEqual(ko.DESC_OPT_MAX, sl.DESC_MAX_ZEICHEN)

    def test_keine_zweite_grenze_im_code(self):
        with open(os.path.join(REPO, "scripts", "keyword_optimizer.py"),
                  encoding="utf-8") as fh:
            quelle = fh.read()
        self.assertNotRegex(quelle, r"(?m)^DESC_(MIN|MAX)\s*=\s*\(?\s*\d")


class Vorfall925(unittest.TestCase):
    def test_praefix_wird_ins_fenster_gebracht(self):
        geheilt = ko.heal_description(VORFALL_925, "DSL Hacks")
        self.assertIn("dsl hacks", ko.norm(geheilt))          # Keyword steht vorn
        self.assertEqual(sl.befunde(geheilt), [])              # und passt ins Snippet
        self.assertTrue(geheilt.endswith("…"))                 # Schnitt ist markiert

    def test_heilung_ist_idempotent(self):
        einmal = ko.heal_description(VORFALL_925, "DSL Hacks")
        self.assertEqual(ko.heal_description(einmal, "DSL Hacks"), einmal)

    def test_passende_description_mit_keyword_bleibt_liegen(self):
        self.assertEqual(ko.heal_description(VORFALL_925, "Mesh-WLAN"), VORFALL_925)

    def test_breite_description_wird_geheilt(self):
        breit = ("Wohngebäude und Wärmewende: Warum Wärmeverlust, Wärmepumpe und "
                 "Wartung zusammengehören. Wer Wohnraum warm hält, spart mit "
                 "Wärmedämmung.")
        geheilt = ko.heal_description(breit, "Wärmewende")
        self.assertEqual(sl.befunde(geheilt), [])

    def test_kurze_description_wird_verlaengert(self):
        geheilt = ko.heal_description("Mesh-WLAN ist oft die bessere Wahl.", "Mesh-WLAN")
        self.assertEqual(sl.befunde(geheilt), [])
        self.assertGreaterEqual(len(geheilt), ko.DESC_OPT_MIN)

    def test_leere_description_wird_aus_dem_body_gebaut(self):
        geheilt = ko.heal_description("", "Strom sparen",
                                      "Einleitung über den Stromverbrauch im "
                                      "Haushalt und was wirklich hilft.")
        self.assertEqual(sl.befunde(geheilt), [])
        self.assertIn("strom sparen", ko.norm(geheilt))

    def test_unheilbarer_text_bleibt_unberuehrt(self):
        # Ein einziges riesiges Wort: Kein Schnitt passt – der Schreiber
        # erfindet keine Verletzung und keine halbe Zeile.
        self.assertEqual(ko.heal_description("W" * 300, "Strom"), "W" * 300)

    def test_satzende_wird_ergaenzt_ohne_die_ssot_zu_verletzen(self):
        ohne_punkt = VORFALL_925[:-1]
        geheilt = ko.heal_description(ohne_punkt, "Mesh-WLAN")
        self.assertTrue(geheilt.endswith("."))
        self.assertEqual(sl.befunde(geheilt), [])


def _heile(inhalt, slug="2026-01-01-probe", laeufe=1):
    """Heilung über den echten Dateiweg, in einer Kopie außerhalb des Repos."""
    with tempfile.TemporaryDirectory() as tmp:
        datei = Path(tmp) / slug / "index.md"
        datei.parent.mkdir()
        datei.write_text(inhalt, encoding="utf-8")
        for _ in range(laeufe):
            ko.heal_article_file(str(datei), include_drafts=True)
        return datei.read_text(encoding="utf-8")


def _erster_absatz(inhalt):
    absaetze = ko.split_fm(inhalt)[1].lstrip("\n").split("\n\n")
    index = ko.erster_para_index(absaetze)
    return absaetze[index].strip() if index >= 0 else ""


class EinstiegGehoertDerRedaktion(unittest.TestCase):
    """24.12.2026: „Mietwagen buchen im Check: Der Flug ist gelandet …"."""

    EINSTIEG = ("Der Flug ist gelandet, der Wagen bezahlt, und am Schalter heißt "
                "es: „Ihre Karte geht leider nicht.“")
    # Reale Kopfstruktur eines Reserve-Entwurfs (#614): Der erste Fließabsatz
    # beginnt hinter dem 350-Zeichen-Fenster der Prüfung.
    KOPF_614 = ("---\n\n"
                "💡 **Schnell-Tipp von FranksFinanzcheck:** Die besten Tarife "
                "findest du über unseren Partner-Vergleich: [**Jetzt Stromtarife vergleichen**]"
                "(/go/strom/)\n_(Dieser Artikel enthält Affiliate-Links (Werbung). "
                "Beim Abschluss über einen Link erhalten wir eine Provision – für "
                "dich entstehen keine Mehrkosten.)_\n\n"
                "## Einleitung – der Moment, der alles ändert\n\n")

    def _artikel(self, kopf=""):
        return ('---\ntitle: "Kaution am Schalter: Was wirklich zählt"\n'
                'description: "So bereitest du die Abholung am Flughafen vor."\n'
                'keywords: ["Mietwagen buchen"]\ndraft: false\n---\n\n'
                f"{kopf}{self.EINSTIEG}\n\n## Fazit\n\nEnde.\n")

    def test_einstieg_bleibt_woertlich_stehen(self):
        for name, kopf in (("direkt", ""), ("hinter dem Fenster", self.KOPF_614)):
            with self.subTest(lage=name):
                geheilt = _heile(self._artikel(kopf), laeufe=3)
                self.assertNotEqual(geheilt, self._artikel(kopf), "Probe wirkungslos")
                self.assertEqual(_erster_absatz(geheilt), self.EINSTIEG)
                self.assertNotIn("im Check:", geheilt)

    def test_fehlendes_keyword_wird_weiter_gemeldet(self):
        self.assertGreater(len(self.KOPF_614), 350)
        artikel = {"file": "x.md", "path": None, "slug": "mietwagen-buchen",
                   "title": "Mietwagen buchen", "description": "Mietwagen buchen",
                   "keywords": ["Mietwagen buchen"]}
        meldung = "Keyword nicht in: Erster Absatz"
        ohne = dict(artikel, body=self.KOPF_614 + self.EINSTIEG)
        self.assertIn(meldung, ko.check_article(ohne)["issues"])
        # Gegenprobe #614: Steht es im ersten Fließabsatz, sieht die Prüfung es
        # auch hinter dem Zeichenfenster.
        mit = dict(artikel, body=self.KOPF_614
                   + self.EINSTIEG.replace("Wagen", "Mietwagen"))
        self.assertNotIn(meldung, ko.check_article(mit)["issues"])

    def test_bestand_behaelt_seine_einstiege(self):
        """Klassen-Wächter: gilt für jeden Artikel, nicht nur für die Probe.

        #1691-Ausnahme: Ein plaintextiger „… im Check:"-Maschinenstempel am
        Absatzanfang wird entfernt – der Einstieg danach muss wörtlich
        stehen bleiben. Alles andere am Einstieg bleibt unangetastet.
        """
        geprueft = 0
        for artikel in ko.load_articles(include_drafts=True):
            if not artikel["keywords"]:
                continue
            geprueft += 1
            vorher = Path(artikel["path"]).read_text(encoding="utf-8")
            nachher = _heile(vorher, slug=artikel["slug"])
            erwartet = ko.entferne_check_praefix(_erster_absatz(vorher))
            self.assertEqual(_erster_absatz(nachher), erwartet,
                             f"Einstieg umgeschrieben: {artikel['file']}")
        self.assertGreater(geprueft, 0, "kein Artikel gefunden – Test blind?")


class SchablonenWerdenEntferntNieGesetzt(unittest.TestCase):
    """#1691-Entscheidung: heal_density setzt nie Sätze ein, entfernt nur."""

    def test_niedrige_dichte_bleibt_unberuehrt(self):
        body = "## Überschrift\n\nEin kurzer Text ohne Keyword.\n\n## Fazit\n\nEnde.\n"
        self.assertEqual(ko.heal_density(body, "Gasrechnung senken"), body)

    def test_schablonen_und_stempel_fallen_idempotent(self):
        inhalt = (
            '---\ntitle: "Handytarif Vergleich"\n'
            'description: "Handytarif 2026 vergleichen leicht gemacht."\n'
            'keywords: ["Handytarif 2026 vergleichen"]\n'
            'draft: false\n---\n\n'
            "Handytarif im Check: Zahlst du für dein Smartphone zu viel?\n\n"
            "## Bedarf\n\n"
            "Darum geht es hier konkret: Handytarif 2026 vergleichen.\n\n"
            "Öffne deine letzten Rechnungen für volle Monate.\n\n"
            "Genau das ist der Hebel: Handytarif 2026 vergleichen.\n\n"
            "## Fazit\n\nEnde.\n"
        )
        einmal = _heile(inhalt, laeufe=1)
        self.assertNotIn("Darum geht es hier konkret:", einmal)
        self.assertNotIn("Genau das ist der Hebel:", einmal)
        self.assertNotIn("im Check:", einmal)
        self.assertIn("Zahlst du für dein Smartphone zu viel?", einmal)
        self.assertIn("Öffne deine letzten Rechnungen", einmal)
        zweimal = _heile(inhalt, laeufe=3)
        self.assertEqual(einmal.split("---", 2)[2], zweimal.split("---", 2)[2])


class KernwortImKompositum(unittest.TestCase):
    DESCRIPTION = ("Gaspreisgarantie: Prüfe, welche Preisbestandteile dein Vertrag "
                   "schützt. So ordnest du Preisänderungen, Fristen und "
                   "Wechseloptionen je nach Tarif ein.")

    def test_gaspreisgarantie_traegt_preisgarantie(self):
        self.assertTrue(ko.hat_keyword(self.DESCRIPTION, "Preisgarantie Gas"))

    def test_description_wird_nicht_verdoppelt(self):
        inhalt = ('---\ntitle: "Preisgarantie Gas: So prüfst du das Schreiben"\n'
                  f'description: "{self.DESCRIPTION}"\n'
                  'keywords: ["Preisgarantie Gas"]\ndraft: false\n---\n\n'
                  "Deine Preisgarantie für Gas läuft bald aus.\n\n"
                  "## Preisgarantie prüfen\n\nLies den Vertrag.\n")
        self.assertIn(f'description: "{self.DESCRIPTION}"', _heile(inhalt))

    def test_kurzes_kernwort_trifft_nicht_zufaellig(self):
        self.assertFalse(ko.hat_keyword("Weite Kreise im Garten.", "Reise buchen"))
        self.assertFalse(ko.hat_keyword("Biogas kommt aus der Anlage nebenan.", "Gas wechseln"))


class SelftTest(unittest.TestCase):
    def test_selbsttest_ist_gruen(self):
        # _selftest läuft über main(); hier direkt die Fehlerliste prüfen.
        self.assertEqual(ko._selftest(), [])


if __name__ == "__main__":
    unittest.main()
