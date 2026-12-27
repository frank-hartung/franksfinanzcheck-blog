#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Vertragstests der Startauswahl-Wache.

WARUM DIESE TESTS EXISTIEREN (15.12.2026)
----------------------------------------
Die Startseite referenziert vier Ratgeber fest in `content/_index.md`.
Der YMYL-Rückhalt setzt einen Live-Artikel auf `draft: true` – und das
`errorf` im Template brach den gesamten Hugo-Build ab: kein Deploy, keine
e2e-, keine Visual-Data-Prüfung. Diese Tests halten fest:
  * eine unauflösbare Karte wird erkannt (draft, Zukunft, fehlende Datei),
  * `--fix` setzt den neuesten LIVE-Artikel derselben Pillar,
  * der Ersatz ist idempotent,
  * die Redaktions-Kommentare im Block überleben die Heilung,
  * ohne Ersatz in der Pillar bleibt die Wache fail-closed.
"""

from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path

from scripts import startauswahl_wache as sw

ROOT = Path(__file__).resolve().parents[2]


def _post(verz: str, slug: str, *, draft: str = "false",
          pillar: str = "versicherungen", datum: str = "2026-01-02",
          description: str = "Ein Beschreibungstext.") -> str:
    pfad = os.path.join(verz, "content", "posts", slug, "index.md")
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    with open(pfad, "w", encoding="utf-8") as fh:
        fh.write(f"---\ntitle: '{slug}'\ndate: '{datum}'\n"
                 f"pillar: \"{pillar}\"\ndraft: {draft}\n"
                 f"description: \"{description}\"\n---\n\nText.\n")
    return pfad


class FundErkennungTest(unittest.TestCase):
    def setUp(self):
        self.verz = tempfile.mkdtemp()
        self.posts = os.path.join(self.verz, "content", "posts")
        self.index = os.path.join(self.verz, "content", "_index.md")
        os.makedirs(os.path.dirname(self.index), exist_ok=True)

    def _schreibe_index(self, eintraege: str) -> None:
        with open(self.index, "w", encoding="utf-8") as fh:
            fh.write("---\ntitle: x\nstartauswahl:\n" + eintraege
                     + "---\n\nBody.\n")

    def test_draft_ziel_ist_ein_fund(self):
        _post(self.verz, "gehalten", draft="true")
        self._schreibe_index("  - page: /posts/gehalten/\n    teaser: \"x\"\n")
        _fm, funde = sw.pruefe(self.index, posts_dir=self.posts)
        self.assertEqual([f["slug"] for f in funde], ["gehalten"])
        self.assertEqual(funde[0]["pillar"], "versicherungen")

    def test_live_ziel_ist_kein_fund(self):
        _post(self.verz, "live")
        self._schreibe_index("  - page: /posts/live/\n    teaser: \"x\"\n")
        _fm, funde = sw.pruefe(self.index, posts_dir=self.posts)
        self.assertEqual(funde, [])

    def test_fehlende_datei_ist_ein_fund(self):
        self._schreibe_index("  - page: /posts/geloescht/\n    teaser: \"x\"\n")
        _fm, funde = sw.pruefe(self.index, posts_dir=self.posts)
        self.assertEqual([f["grund"] for f in funde], ["Datei fehlt"])

    def test_zukunfts_post_ist_ein_fund(self):
        _post(self.verz, "zukunft", datum="2099-01-01")
        self._schreibe_index("  - page: /posts/zukunft/\n    teaser: \"x\"\n")
        _fm, funde = sw.pruefe(self.index, posts_dir=self.posts)
        self.assertIn("Zukunfts-Post", funde[0]["grund"])


class HeilungTest(unittest.TestCase):
    def setUp(self):
        self.verz = tempfile.mkdtemp()
        self.posts = os.path.join(self.verz, "content", "posts")
        self.index = os.path.join(self.verz, "content", "_index.md")
        os.makedirs(os.path.dirname(self.index), exist_ok=True)

    def _schreibe_index(self, eintraege: str, kommentar: bool = False) -> None:
        fuss = ("# Keine Pagination-Aliase: Ein Alias bricht `hugo --minify`.\n"
                if kommentar else "")
        with open(self.index, "w", encoding="utf-8") as fh:
            fh.write("---\ntitle: x\nstartauswahl:\n" + eintraege
                     + fuss + "---\n\nBody.\n")

    def test_ersatz_ist_neuester_live_artikel_derselben_pillar(self):
        _post(self.verz, "gehalten", draft="true")
        _post(self.verz, "alt", datum="2026-01-01")
        _post(self.verz, "neu", datum="2026-06-01")
        self._schreibe_index("  - page: /posts/gehalten/\n    teaser: \"x\"\n")
        proto = sw.heile(self.index, posts_dir=self.posts)
        self.assertIn("neu", proto[0])
        self.assertIn("/posts/neu/", open(self.index, encoding="utf-8").read())

    def test_ersatz_aus_anderer_pillar_wird_nicht_genommen(self):
        _post(self.verz, "gehalten", draft="true")
        _post(self.verz, "fremd", pillar="strom-sparen")
        self._schreibe_index("  - page: /posts/gehalten/\n    teaser: \"x\"\n")
        with self.assertRaises(SystemExit):
            sw.heile(self.index, posts_dir=self.posts)

    def test_heilung_ist_idempotent(self):
        _post(self.verz, "gehalten", draft="true")
        _post(self.verz, "neu", datum="2026-06-01")
        self._schreibe_index("  - page: /posts/gehalten/\n    teaser: \"x\"\n")
        sw.heile(self.index, posts_dir=self.posts)
        self.assertEqual([], sw.heile(self.index, posts_dir=self.posts))

    def test_kommentar_im_block_ueberlebt(self):
        _post(self.verz, "gehalten", draft="true")
        _post(self.verz, "neu", datum="2026-06-01")
        self._schreibe_index("  - page: /posts/gehalten/\n    teaser: \"x\"\n",
                             kommentar=True)
        sw.heile(self.index, posts_dir=self.posts)
        roh = open(self.index, encoding="utf-8").read()
        self.assertIn("# Keine Pagination-Aliase", roh)

    def test_naht_bleibt_kanonisch(self):
        import post_utils as pu
        _post(self.verz, "gehalten", draft="true")
        _post(self.verz, "neu", datum="2026-06-01")
        self._schreibe_index("  - page: /posts/gehalten/\n    teaser: \"x\"\n")
        sw.heile(self.index, posts_dir=self.posts)
        _p, fm, body = pu.split_article(open(self.index, encoding="utf-8").read())
        self.assertIn("startauswahl:", fm)
        self.assertIn("Body.", body)

    def test_ohne_ersatz_nichts_geschrieben(self):
        _post(self.verz, "einsam", draft="true", pillar="einsam")
        self._schreibe_index("  - page: /posts/einsam/\n    teaser: \"x\"\n")
        vorher = open(self.index, encoding="utf-8").read()
        with self.assertRaises(SystemExit):
            sw.heile(self.index, posts_dir=self.posts)
        self.assertEqual(vorher, open(self.index, encoding="utf-8").read())

    def test_ersatz_wird_nicht_zweimal_vergeben(self):
        """Zwei Funde, eine Pillar: derselbe Ratgeber darf nicht doppelt stehen."""
        _post(self.verz, "gehalten-a", draft="true", pillar="doppelt")
        _post(self.verz, "gehalten-b", draft="true", pillar="doppelt")
        _post(self.verz, "doppelt-x", pillar="doppelt", datum="2026-03-04")
        _post(self.verz, "doppelt-y", pillar="doppelt", datum="2026-01-05")
        self._schreibe_index("  - page: /posts/gehalten-a/\n    teaser: \"A\"\n"
                             "  - page: /posts/gehalten-b/\n    teaser: \"B\"\n")
        proto = sw.heile(self.index, posts_dir=self.posts)
        self.assertEqual(len(proto), 2)
        roh = open(self.index, encoding="utf-8").read()
        self.assertEqual(roh.count("/posts/doppelt-x/"), 1)
        self.assertEqual(roh.count("/posts/doppelt-y/"), 1)

    def test_sichtbare_karte_wird_nicht_als_ersatz_wiederverwendet(self):
        """Ein Ersatz, der schon auf der Startseite steht, wäre eine Dublette.

        Die Wache preferiert fail-closed statt einer doppelten Karte – eine
        Startseite, die denselben Ratgeber zweimal zeigt, ist ein Inhalts-
        befund, nicht eine Heilung.
        """
        _post(self.verz, "gehalten", draft="true", pillar="gemischt")
        _post(self.verz, "sicher", pillar="gemischt", datum="2026-02-02")
        self._schreibe_index("  - page: /posts/gehalten/\n    teaser: \"A\"\n"
                             "  - page: /posts/sicher/\n    teaser: \"S\"\n")
        with self.assertRaises(SystemExit):
            sw.heile(self.index, posts_dir=self.posts)


class BestandTest(unittest.TestCase):
    def test_repo_ist_gruen(self):
        rc = sw.main(["--check"])
        self.assertEqual(rc, 0, "Startauswahl des Repos muss auflösbar sein")

    def test_selftest(self):
        self.assertEqual(sw.selftest(), 0)

    def test_template_uenbergt_fehlende_karte_ohne_errorf(self):
        """Der Build darf nie wegen einer Startauswahl-Referenz abbrechen.

        Nach dem Merge mit `main` (PR #1581) ersetzt das Template eine fehlende
        Karte aus dem Live-Bestand (`$karten`) statt sie entfallen zu lassen.
        Der alte harte `errorf` (Bau-Bruch #1573) darf nicht zurückkommen; der
        Notnagel „Live-Bestand kann die Karten nicht füllen“ bleibt – er ist
        die eine echte Fehlerausgabe, die alle Workflows lesen.
        """
        vorlage = (ROOT / "layouts" / "_partials" / "home_startauswahl.html").read_text(
            encoding="utf-8")
        self.assertIn("warnf", vorlage)
        self.assertNotIn('errorf "Startauswahl: Ratgeber %s fehlt"', vorlage)
        self.assertIn('errorf "Startauswahl: nur %d von %d Karten', vorlage)

    def test_rueckhalt_repariert_startauswahl(self):
        from scripts import hochrisiko_rueckhalt as hr
        self.assertEqual([], hr.startauswahl_reparieren())
