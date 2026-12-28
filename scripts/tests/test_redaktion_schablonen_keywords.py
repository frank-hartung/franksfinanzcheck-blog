#!/usr/bin/env python3
"""Regressionstests zu #1691 – Prefix, Schablonen, Wortwahl, Pinterest.

Was #1691 offen gelassen hatte (PR-Beschreibung „Nicht in diesem PR"):

* `keyword_optimizer.heal_density` setzte die Schablonensätze
  „Darum geht es hier konkret: …“ / „Genau das ist der Hebel: …“ weiterhin
  ein, wann immer die Dichte niedrig war. Jetzt setzt sie nie einen Satz
  ein und entfernt Alt-Schablonen (#1688-Regel für den Einstieg, auf die
  Dichte übertragen).
* `pinterest_seo_healer.keywords_from_title` übernahm Titelwörter
  ungefiltert („entscheidest“), erzeugte Bindestrich-Dubletten und
  injizierte themenfremde LSI-Blöcke („Gaspreisgarantie“ zu jedem
  Gas-Titel). Jetzt gibt es EINE Bereinigung (`bereinige_keywords`) für
  Erzeugung und Heilung.
* Guide 1 (DSL-Wechselbonus) blieb ungeändert, weil unklar war, welches
  Keyword der Pinterest-Lauf ergänzt hatte. Nachweis jetzt: Die
  Leerzeichen-Variante „DSL Wechselbonus sichern“ ist die Dublette des
  Kopf-Keywords – erzeugt von der Bindestrich-Varianten-Zeile, die es
  nicht mehr gibt. Die Generika „Internetvertrag wechseln“ /
  „günstiges Internet“ desselben Laufs fallen über die Textbeleg-Regel.

Der Bestandstest unten ist der Dauerwächter: Er läuft über alle Posts
und Pillars und toleriert nur, was sachlich nicht antastbar ist –
bytegebundene Reserve-Entwürfe (`reserve_schreibschutz`) und
versiegelte YMYL-Fassungen (`editorial_review_gate`). Alles andere
muss bereinigt sein; ein Rückfall wird im CI rot, nicht im Live-Blog.

Aufruf: python3 -m unittest scripts.tests.test_redaktion_schablonen_keywords
"""
import glob
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import editorial_review_gate as gate  # noqa: E402
import keyword_optimizer as ko  # noqa: E402
import pinterest_seo_healer as ph  # noqa: E402
import reserve_schreibschutz as schutz  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _bestand():
    """Alle Posts+Pillars, jeweils (pfad, roh, fm, body) – ohne Reserve/versiegelt."""
    out = []
    for path in sorted(glob.glob(os.path.join(ROOT, "content", "posts", "*", "index.md"))
                       + glob.glob(os.path.join(ROOT, "content", "pillar", "*", "index.md"))):
        raw = open(path, encoding="utf-8").read()
        if schutz.ist_bytegebunden(raw):
            continue
        if gate.automatic_write_protected(path):
            continue
        fm, body, _ = ph.split_fm(raw)
        out.append((path, raw, fm, body))
    return out


class BestandIstBereinigt(unittest.TestCase):
    def test_keine_schablonen_keine_check_stempel(self):
        geprueft = 0
        for path, _raw, _fm, body in _bestand():
            geprueft += 1
            self.assertEqual(ko.entferne_schablonen(body), body,
                             f"Schablone im Bestand: {path}")
            self.assertEqual(ko.entferne_check_praefix(body), body,
                             f"Check-Stempel im Bestand: {path}")
        self.assertGreater(geprueft, 100, "Klassen-Wächter blind: kein Bestand geprüft")

    def test_keywords_sind_bereinigt(self):
        geprueft = 0
        for path, _raw, fm, body in _bestand():
            kws = ph.fm_get_list(fm, "keywords")
            if not kws:
                continue
            geprueft += 1
            title = ph.fm_get(fm, "title")
            desc = ph.fm_get(fm, "description")
            self.assertEqual(ph.bereinige_keywords(kws, text=title + " " + desc + " " + body),
                             kws, f"Keyword-Befund im Bestand: {path}")
        self.assertGreater(geprueft, 100, "Klassen-Wächter blind: keine Keywords geprüft")

    def test_wortwahl_aus_1691(self):
        datenschutz = open(os.path.join(ROOT, "content", "datenschutz", "index.md"),
                           encoding="utf-8").read()
        self.assertNotIn("kurz hintereinander zu Antworten.", datenschutz)
        self.assertIn("kurz hintereinander zu antworten.", datenschutz)
        reisekasse = open(os.path.join(
            ROOT, "content", "posts",
            "2026-10-25-strategisch-sparen-so-kannst-du-deine-reisekasse-fuellen",
            "index.md"), encoding="utf-8").read()
        self.assertNotIn("Kleiner zu Reisen", reisekasse)
        self.assertIn("Kleiner reisen ist planbarer", reisekasse)


class PinterestErzeugungIstSauber(unittest.TestCase):
    def test_waermepumpen_fall_aus_1691(self):
        # Benannte Fälle: Verbform + themenfremde Auto-Injektion.
        neu = ph.keywords_from_title(
            "Wärmepumpe vs. Gasheizung 2026: So entscheidest du richtig", [])
        norms = [ph._kw_norm(k) for k in neu]
        self.assertNotIn("entscheidest", norms)
        self.assertNotIn("gaspreisgarantie", norms)

    def test_gas_anbieter_fragmente_entstehen_nicht(self):
        # Titelkopf-Bestandteile dürfen nicht als Einzel-Fragmente enden.
        neu = ph.keywords_from_title(
            "Gas-Anbieter wechseln: Strategien gegen hohe Heizkosten", [])
        self.assertNotIn("Gas-Anbieter", neu)
        norms = [ph._kw_norm(k) for k in neu]
        self.assertEqual(norms.count("gas anbieter wechseln"), 1)

    def test_dsl_dublette_und_generika(self):
        # Guide-1-Nachweis: Bindestrich-Variante + Generika ohne Textbeleg.
        bereinigt = ph.bereinige_keywords(
            ["DSL-Wechselbonus sichern", "DSL-Wechselbonus",
             "Internetvertrag wechseln", "DSL-Vergleich",
             "Cashback DSL", "günstiges Internet", "DSL Wechselbonus sichern"],
            text="DSL-Wechselbonus sichern: So sparst du beim Internetvertrag. "
                 "DSL-Vergleich mit Cashback DSL im Text.")
        norms = [ph._kw_norm(k) for k in bereinigt]
        self.assertEqual(norms.count("dsl wechselbonus sichern"), 1)
        self.assertNotIn("internetvertrag wechseln", norms)
        self.assertNotIn("guenstiges internet", norms)
        self.assertIn("dsl vergleich", norms)

    def test_keine_nummerierten_fueller(self):
        for titel in ("Büroausstattung: Diese Kosten kannst du absetzen",
                      "Strom sparen: 10 Tipps für den Alltag",
                      "Girokonto: Ein Konto ohne Gebühren finden"):
            neu = ph.keywords_from_title(titel, [])
            for k in neu:
                self.assertIsNone(ph._FILLER_RE.match(ph._kw_norm(k)),
                                  f"Füllwort '{k}' erzeugt aus: {titel}")

    def test_generische_bloecke_werden_nicht_injiziert(self):
        faelle = {
            "Gasrechnung senken: Fehler vermeiden": "Gaspreisgarantie",
            "DSL-Tarif finden: Schnell und günstig": "Internetvertrag wechseln",
            "Frugalismus Tipps: Freiheit durch Verzicht": "minimalistisch leben",
            "Girokonto finden: Ohne Gebühren": "Konto ohne Gebühren",
            "Mietwagen buchen: Ohne Kaution": "Mietwagen Kaution",
            "Haushaltsbuch führen: App oder Papier": "Ausgaben tracken",
        }
        for titel, injektion in faelle.items():
            neu = ph.keywords_from_title(titel, [])
            self.assertNotIn(injektion, neu,
                             f"Auto-Injektion '{injektion}' aus Titel: {titel}")


class HealDensitySetztNieEin(unittest.TestCase):
    def test_niedrige_dichte_ohne_eingriff(self):
        body = "## Anfang\n\nText ohne das Keyword und ohne Stempel.\n\n## Ende\n"
        self.assertEqual(ko.heal_density(body, "Gasrechnung senken"), body)

    def test_verlinkter_vorspann_bleibt_fail_closed(self):
        body = ("Weihnachten [Budget planen](../../posts/x/) im Check: "
                "Jedes Jahr läuft es gleich.\n")
        self.assertEqual(ko.entferne_check_praefix(body), body)


if __name__ == "__main__":
    unittest.main()
