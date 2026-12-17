#!/usr/bin/env python3
"""Vertrag: Das Publish-Gate veröffentlicht nichts ohne Quellenbasis.

Ticket-Klasse der Nachlauf-Wache (#1146, #1150, #1155, #1156, #1158, #1178,
#1186, #1190, #1200, #1202, #1204): Elf Tickets in fünf Tagen meldeten
„[metadaten] M4: Keine Quelle im Frontmatter (quellen)“ – jedes Mal an einem
Artikel, der bereits LIVE war. Die Metadaten-Wache erkennt den Mangel, blockt
aber nicht (C34); das Publish-Gate hatte für dieses Feld keine Regel. Der
Melder hat also korrekt gemeldet, und niemand hat vorher entschieden.

Ab sofort gilt: jeder Kandidat mit `draft: false` braucht einen nicht-leeren
`quellen:`-Block. Fehlt er, wird der Kandidat zurückgestellt – der Text bleibt
erhalten, die Redaktion ergänzt die Belege. Kein Heiler erfindet Quellen.
"""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import publish_gate as pg  # noqa: E402


class QuellenGateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.posts = self.root / "content" / "posts"
        self.original_posts_dir = pg.POSTS_DIR
        pg.POSTS_DIR = str(self.posts)

    def tearDown(self):
        pg.POSTS_DIR = self.original_posts_dir
        self.tmp.cleanup()

    def write_post(self, slug, quellen_block=None, draft=False):
        path = self.posts / slug / "index.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        zeilen = ["---", "title: Test", f"draft: {str(draft).lower()}"]
        if quellen_block is not None:
            zeilen.append(quellen_block.rstrip("\n"))
        zeilen += ["---", "", "Ein Satz Fliesstext zum Füllen des Artikels."]
        path.write_text("\n".join(zeilen) + "\n", encoding="utf-8")

    def test_ohne_quellen_ist_gate_fund(self):
        self.write_post("2026-11-13-ohne-quellen")
        fehlend, werkzeugfehler = pg.quellen_failures(["2026-11-13-ohne-quellen"])
        self.assertIsNone(werkzeugfehler)
        self.assertIn("2026-11-13-ohne-quellen", fehlend)
        gruende = fehlend["2026-11-13-ohne-quellen"]
        self.assertTrue(any("Quellenbasis fehlt" in g for g in gruende), gruende)

    def test_leere_liste_ist_fehlend(self):
        self.write_post("2026-11-13-leer", quellen_block="quellen: []")
        fehlend, _ = pg.quellen_failures(["2026-11-13-leer"])
        self.assertIn("2026-11-13-leer", fehlend)

    def test_nackter_schluessel_ohne_inhalt_ist_fehlend(self):
        # Ein `quellen:` ohne Listeneinträge sieht im Diff gefüllt aus, ist
        # aber kein Beleg – genau dieser Fall darf nicht durchrutschen.
        self.write_post("2026-11-13-nackt", quellen_block="quellen:\nkeywords:\n  - a")
        fehlend, _ = pg.quellen_failures(["2026-11-13-nackt"])
        self.assertIn("2026-11-13-nackt", fehlend)

    def test_mit_quellenliste_geht_durch(self):
        self.write_post(
            "2026-11-13-mit",
            quellen_block=(
                "quellen:\n"
                '  - titel: "Verbraucherzentrale: Tagesgeld"\n'
                '    url: "https://www.verbraucherzentrale.de/"\n'
            ),
        )
        fehlend, _ = pg.quellen_failures(["2026-11-13-mit"])
        self.assertEqual({}, fehlend)

    def test_inline_liste_zaehlt_als_beleg(self):
        self.write_post(
            "2026-11-13-inline",
            quellen_block='quellen: ["https://www.bundesbank.de/"]',
        )
        fehlend, _ = pg.quellen_failures(["2026-11-13-inline"])
        self.assertEqual({}, fehlend)

    def test_entwurf_ist_nicht_zustaendig(self):
        # Entwürfe filtert bereits `todays_live_candidates()`; die Regel ist
        # trotzdem explizit auf `draft: false` begrenzt (kein Fehlalarm, wenn
        # die Funktion einmal direkt aufgerufen wird).
        self.write_post("2026-11-13-entwurf", draft=True)
        fehlend, _ = pg.quellen_failures(["2026-11-13-entwurf"])
        self.assertEqual({}, fehlend)

    def test_leere_kandidatenliste_und_fehlende_datei(self):
        fehlend, _ = pg.quellen_failures([])
        self.assertEqual({}, fehlend)
        fehlend, _ = pg.quellen_failures(["2026-11-13-gibt-es-nicht"])
        self.assertEqual({}, fehlend)

    def test_quellenheiler_schreibt_nur_aus_dem_dossier(self):
        """Die Regel ist gedeckt – aber der Heiler darf nichts erfinden (C15).

        REPARATUR 14.12.2026 (Arena #1536): Die Regel galt bis dahin als
        redaktionelle Ausnahme, obwohl `faktenfrische.py` (`fm_setze_quellen`)
        in der Reserve-Kette läuft. Zwei Wahrheiten über dieselbe Regel sind
        die Fehlerklasse, die der Deckungs-Vertrag verhindern will. Seitdem
        steht sie in `REGEL_HEILER` – und der C15-Schutz liegt in der Art des
        Heilers: Er schreibt ausschließlich aus dem Recherche-Dossier
        (Allowlist, belegfähiger Treffer). Ohne Treffer bleibt der Kandidat
        unverändert, und die Klasse `reserve_blocker_klassen` führt den Fund
        als heilbaren Hold – nie als „unheilbar“ ausgemustert.
        """
        import reserve_finisher as fin
        import reserve_healer_coverage as rhc

        bericht = rhc.deckung()
        self.assertEqual([], bericht["luecken"], "Gate-Regel ohne Heiler")
        self.assertEqual([], bericht["tote_ausnahmen"], "Eintrag deckt nichts mehr")
        self.assertIn("quellen_failures", rhc.REGEL_HEILER)
        self.assertIn("faktenfrische.py", rhc.REGEL_HEILER["quellen_failures"])
        # Der Heiler muss in der Kette UND mit grünem Wirkungsnachweis stehen –
        # sonst verweigert `reserve_custody.rueckholbar()` den Fund (C25).
        kette = {e[0] for e in fin.HEALER_CHAIN}
        self.assertIn("faktenfrische.py", kette)
        self.assertIn("faktenfrische.py", rhc.WIRKUNGS_PROBEN)
        # C25: Erst mit dem Nachweis greift die Rückholung – ein heilbarer
        # Fund ohne grünen Beweis darf den Vorrat nicht zurückholen.
        import reserve_custody as cu

        grund = ("Quellen-Gate nicht bestanden: Quellenbasis fehlt – "
                 "veröffentlichte Ratgeber brauchen einen nicht-leeren "
                 "`quellen:`-Block im Frontmatter (M4, #1146–#1204)")
        zurueck, info = cu.rueckholbar(grund)
        self.assertTrue(zurueck, info)
        self.assertIn("faktenfrische.py", info["beweis"])

    def test_unbenannte_sequence_zaehlt_als_beleg(self):
        """YAML-Sequenz auf Schlüssel-Ebene ist eine Belegkette (#1536).

        Der Live-Artikel `2026-08-26-kfz-versicherung-…` trägt drei Quellen in
        genau dieser Form. Das Tor sagte „Quellenbasis fehlt“ – ein
        falsch-negatives Tor blockiert einen korrekt belegten Artikel.
        """
        roh = (
            "---\n"
            "title: Kfz-Versicherung vergleichen\n"
            "draft: false\n"
            "quellen:\n"
            "- id: Q1\n"
            "  titel: Kfz-Versicherung überprüfen\n"
            "  url: https://www.verbraucherzentrale.de/\n"
            "- id: Q3\n"
            "  titel: § 40 VVG\n"
            "  url: https://www.gesetze-im-internet.de/vvg_2008/__40.html\n"
            "faktencheck: '2026-11-19'\n"
            "---\n"
        )
        self.assertTrue(pg.quellenbasis_vorhanden(roh))

    def test_frontmatter_trennzeichen_ist_kein_listeneintrag(self):
        """`---` darf nicht als Quellenzeile zählen (elfter Fall derselben Reparatur)."""
        roh = "---\ntitle: X\nquellen:\n---\n"
        self.assertFalse(pg.quellenbasis_vorhanden(roh))

    def test_liste_mit_absatz_vor_dem_naechsten_schluessel(self):
        roh = "---\nquellen:\n  - id: Q1\n\ntitle: X\n---\n"
        self.assertTrue(pg.quellenbasis_vorhanden(roh))

    def test_regel_ist_im_gate_verdrahtet(self):
        # Ein Detektor ohne Verdrahtung wäre ein Bericht, keine Sperre.
        quelle = (ROOT / "scripts" / "publish_gate.py").read_text(encoding="utf-8")
        self.assertIn("quellen_fail, quellen_tool_error = quellen_failures(candidates)",
                      quelle)
        self.assertIn("if slug in quellen_fail:", quelle)


if __name__ == "__main__":
    unittest.main()
