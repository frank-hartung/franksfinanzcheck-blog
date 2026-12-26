#!/usr/bin/env python3
"""Verträge des Stempel-Heilers (#1691, 26.12.2026).

Der Heiler entfernt zwei Textstempel der eigenen Automatik aus dem Bestand
und setzt dafür je Artikel einen echten Satz aus `data/stempel_heilung.yaml`
ein. Diese Tests halten die vier Eigenschaften fest, die ihn von einem
Löschwerkzeug unterscheiden:

  1. Er heilt BEIDE Stempelformen (A: „{Keyword} im Check: …", B: die
     Dichte-Schablonen) und lässt den eigentlichen Absatztext stehen.
  2. Er ist idempotent und rührt Prosa ohne Stempel nicht an.
  3. Er ist fail-closed: Fehlt ein Katalogsatz, wird der Artikel NICHT
     angefasst und der Lauf meldet einen Befund.
  4. Der Bestand ist sauber: kein Stempel, jeder betroffene Artikel hat
     einen Katalogsatz, und die Keyword-Dichte bleibt über der Mindestgrenze
     des Optimizers.
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import stempel_heiler as heiler  # noqa: E402
from keyword_optimizer import DENSITY_MIN  # noqa: E402

BEISPIEL = """---
title: Beispiel
keywords: "Sparen im Herbst, Herbst"
---

Ein Absatz mit Inhalt.

Sparen im Herbst im Check: Wenn die Heizperiode beginnt, ändern sich Ausgaben.

Genau das ist der Hebel: Sparen im Herbst.

## Häufige Fragen
"""

ERSATZ = ("Sparen im Herbst heißt, Zahlungsrhythmen zu prüfen, bevor die "
          "Heizperiode die Abschläge erhöht.")


class HeilungTest(unittest.TestCase):
    def test_beide_stempelformen_verschwinden(self):
        neu, massnahmen = heiler.heilen(BEISPIEL, ERSATZ)
        self.assertNotIn(" im Check: ", neu)
        self.assertNotIn("Genau das ist der Hebel:", neu)
        self.assertNotIn("Darum geht es hier konkret:", neu)
        self.assertTrue(massnahmen)

    def test_absatztext_bleibt_erhalten(self):
        neu, _ = heiler.heilen(BEISPIEL, ERSATZ)
        self.assertIn("Wenn die Heizperiode beginnt, ändern sich Ausgaben.", neu)
        self.assertIn("## Häufige Fragen", neu)
        self.assertIn("title: Beispiel", neu)

    def test_katalogsatz_genau_einmal(self):
        neu, _ = heiler.heilen(BEISPIEL, ERSATZ)
        self.assertEqual(neu.count("Sparen im Herbst heißt"), 1)

    def test_position_davor_haelt_das_keyword_im_einstieg(self):
        """F3 der SEO-Parität: In drei Artikeln trug der Stempel das
        Primär-Keyword im ersten Absatz. Fällt er weg, ohne dass der Ersatz
        davor steht, sperrt die Parität den Merge (26.12.2026 gemessen)."""
        neu, _ = heiler.heilen(BEISPIEL, ERSATZ, position="davor")
        absaetze = [z for z in neu.split("\n\n") if z.strip()]
        i_satz = next(i for i, z in enumerate(absaetze)
                      if z.startswith("Sparen im Herbst heißt"))
        i_text = next(i for i, z in enumerate(absaetze)
                      if z.startswith("Wenn die Heizperiode beginnt"))
        self.assertEqual(i_text - 1, i_satz)

    def test_position_danach_ist_der_standard(self):
        neu, _ = heiler.heilen(BEISPIEL, ERSATZ)
        absaetze = [z for z in neu.split("\n\n") if z.strip()]
        i_satz = next(i for i, z in enumerate(absaetze)
                      if z.startswith("Sparen im Herbst heißt"))
        i_text = next(i for i, z in enumerate(absaetze)
                      if z.startswith("Wenn die Heizperiode beginnt"))
        self.assertEqual(i_text + 1, i_satz)

    def test_idempotent(self):
        einmal, _ = heiler.heilen(BEISPIEL, ERSATZ)
        zweimal, massnahmen = heiler.heilen(einmal, ERSATZ)
        self.assertEqual(einmal, zweimal)
        self.assertEqual([], massnahmen)

    def test_prosa_ohne_stempel_bleibt_wortgleich(self):
        prose = ("---\ntitle: X\n---\n\nDer Tarif im Vergleich: 20 Euro. "
                 "Ein Satz danach.\n")
        neu, massnahmen = heiler.heilen(prose, "Ein Ersatzsatz mit Keyword.")
        self.assertEqual(prose, neu)
        self.assertEqual([], massnahmen)

    def test_keine_drei_leerzeilen(self):
        neu, _ = heiler.heilen(BEISPIEL, ERSATZ)
        self.assertNotIn("\n\n\n", neu)


class BestandTest(unittest.TestCase):
    """Der echte Bestand – der Grund, warum es den Heiler gibt."""

    def test_kein_stempel_mehr_im_bestand(self):
        befunde = [b for b in heiler.pruefen() if "Stempel steht noch" in b]
        self.assertEqual([], befunde,
                         "Stempel im Bestand – `python3 scripts/stempel_heiler.py "
                         "--heilen` ausführen.")

    def test_jeder_betroffene_artikel_hat_einen_katalogsatz(self):
        katalog = heiler.katalog_lesen()
        fehlend = []
        for pfad in sorted(heiler.POSTS.glob("*/index.md")):
            text = pfad.read_text(encoding="utf-8")
            slug = pfad.parent.name
            if not heiler.stempel_finden(text):
                continue
            if slug not in katalog:
                fehlend.append(slug)
        self.assertEqual([], fehlend)

    def test_katalogsatz_traegt_das_keyword(self):
        katalog = heiler.katalog_lesen()
        for pfad in sorted(heiler.POSTS.glob("*/index.md")):
            slug = pfad.parent.name
            if slug not in katalog:
                continue
            fm, _ = heiler.frontmatter(pfad.read_text(encoding="utf-8"))
            kw = heiler.haupt_keyword(fm)
            if not kw:
                continue
            nk = heiler._norm(kw)
            kern = next((t for t in nk.split() if len(t) >= 3), nk)
            satz = heiler._norm(katalog[slug])
            self.assertTrue(nk in satz or kern in satz,
                            f"{slug}: Katalogsatz trägt {kw!r} nicht")

    def test_dichte_bleibt_ueber_der_mindestgrenze(self):
        """Nur die geheilten Artikel: Der Bestand insgesamt hat Altfälle
        unter der Mindestdichte (am 26.12.2026 gemessen: 18 Artikel, die
        keine Stempel trugen). Die heilt der Optimizer über seine eigene
        Dichte-Regel; hier geht es allein um die Frage, ob der Ersatzsatz
        den Wegfall des Stempels trägt."""
        katalog = heiler.katalog_lesen()
        for pfad in sorted(heiler.POSTS.glob("*/index.md")):
            slug = pfad.parent.name
            if slug not in katalog:
                continue
            text = pfad.read_text(encoding="utf-8")
            fm, body = heiler.frontmatter(text)
            kw = heiler.haupt_keyword(fm)
            if not kw:
                continue
            # Gemessen wird der Text, wie er JETZT im Bestand steht: Der
            # Heiler ist eine einmalige Migration, danach ist der Artikel
            # die Wahrheit und nicht der Katalog.
            self.assertGreaterEqual(
                heiler.dichte(body, kw), DENSITY_MIN,
                f"{slug}: Dichte unter {DENSITY_MIN*100:.1f} % nach der Heilung")

    def test_katalog_ist_kein_friedhof(self):
        """Jeder Eintrag gehört zu einem Artikel, der ihn noch braucht."""
        katalog = heiler.katalog_lesen()
        verwaist = [slug for slug in katalog if not (heiler.POSTS / slug).is_dir()]
        self.assertEqual([], verwaist,
                         "Katalogeintrag ohne Artikel – Eintrag entfernen.")


if __name__ == "__main__":
    unittest.main()
