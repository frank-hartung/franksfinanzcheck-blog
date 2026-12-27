#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Regressionen des Einsteiger-Einstiegs (Vorgang EINSTIEG-DAUERHEILUNG).

DER VORFALL (Layout-AI #1573, 15.12.2026)
-----------------------------------------
Die Kadenz-Automation (ki-autopilot-rueckhalt) hielt den
Privathaftpflicht-Artikel auf `draft: true` zurück. Die Startauswahl der
Startseite (content/_index.md → `startauswahl`) verweist redaktionell auf
solche Artikel – `site.GetPage` fand die Seite nicht mehr, das alte
`errorf` riss den GESAMTEN Hugo-Bau um. Kein Update konnte deployen, der
Einsteiger-Einstieg war tot, obwohl seine Quellen intakt waren.

DIE DAUERHEILUNG HAT ZWEI EBENEN (Muster des Draft-Link-Heilers, #129):
  1) RENDERING (layouts/_partials/home_startauswahl.html): fehlt ein Ziel im
     Build, ersetzt die Startauswahl die Karte aus dem Live-Bestand und
     meldet per `warnf`. Der kuratierte Eintrag bleibt vorgemerkt und
     kehrt automatisch zurück, sobald der Artikel wieder öffentlich ist.
  2) DIESE WAACHE (hier): der Quellstand wird geprüft – jeder
     `startauswahl`-Eintrag muss auf eine öffentlich buildbare Seite
     zeigen. Rot heißt: Redaktion/­Automation muss den Eintrag pflegen;
     die Auslieferung läuft weiter.

Dazu halten diese Tests die Oberflächen-Verträge fest, die den
Einsteiger-Einstieg ausmachen (Blog-Leiste, Footer, /start/, llms.txt),
damit keine Politur sie stillschweigend wieder entfernt. Die
Browser-Verträge liegen in e2e/home.spec.mjs und e2e/navigation.spec.mjs.
Wahrheitsort des Vorgangs: docs/EINSTIEG-DAUERHEILUNG-2026-12-15.md
"""
from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from post_utils import build_state  # noqa: E402  (Naht-SSOT, Hugo-konform)


# ---------------------------------------------------------------
# Frontmatter-Block „startauswahl" zeilenweise lesen.
# Bewusst OHNE mehrzeilige Regexe (Sicherheitsregel 6 des Repos):
# Klare Zeilengrenzen, kein Rückverfolgen.
# ---------------------------------------------------------------
def startauswahl_eintraege(index_text: str) -> list[dict]:
    eintraege: list[dict] = []
    im_block = False
    aktuell: dict | None = None
    for zeile in index_text.splitlines():
        if not im_block:
            if zeile.startswith("startauswahl:"):
                im_block = True
            continue
        roh = zeile.strip()
        if not roh or roh.startswith("#"):
            continue
        if not zeile.startswith((" ", "\t")):
            break                                    # Block vorbei (--- oder nächstes Feld)
        if roh.startswith("- "):
            aktuell = {"page": "", "teaser": ""}
            eintraege.append(aktuell)
            roh = roh[2:].strip()
        if aktuell is None:
            continue
        if ":" in roh:
            schluessel, _, wert = roh.partition(":")
            schluessel = schluessel.strip()
            if schluessel in ("page", "teaser"):
                aktuell[schluessel] = wert.strip().strip('"').strip("'")
    return eintraege


def ziel_datei(page: str) -> Path | None:
    rel = page.strip().strip("/")
    if not rel:
        return None
    for kandidat in (
        ROOT / "content" / rel / "index.md",
        ROOT / "content" / rel / "_index.md",
        ROOT / "content" / f"{rel}.md",
    ):
        if kandidat.is_file():
            return kandidat
    return None


def index_text() -> str:
    return (ROOT / "content" / "_index.md").read_text(encoding="utf-8")


class StartauswahlQuellstandTests(unittest.TestCase):
    """content/_index.md → jeder Eintrag zeigt auf eine öffentliche Seite."""

    def test_block_liefert_eintraege(self):
        eintraege = startauswahl_eintraege(index_text())
        self.assertGreaterEqual(
            len(eintraege), 1,
            "startauswahl in content/_index.md nicht mehr lesbar – Parser oder Frontmatter prüfen")

    def test_jeder_eintrag_hat_page_und_teaser(self):
        for i, e in enumerate(startauswahl_eintraege(index_text()), 1):
            with self.subTest(eintrag=i, page=e.get("page")):
                self.assertTrue(e["page"], f"Eintrag {i} ohne `page`")
                self.assertTrue(e["teaser"], f"Eintrag {i} ohne `teaser`")

    def test_jeder_eintrag_zeigt_auf_oeffentlich_buildbare_seite(self):
        for e in startauswahl_eintraege(index_text()):
            with self.subTest(page=e["page"]):
                datei = ziel_datei(e["page"])
                self.assertIsNotNone(
                    datei, f"Startauswahl verweist auf {e['page']} – keine Content-Datei gefunden")
                live, grund = build_state(datei.read_text(encoding="utf-8"))
                self.assertTrue(
                    live,
                    f"Startauswahl verweist auf {e['page']}, das Ziel ist aber nicht "
                    f"öffentlich im Build ({grund}). Der Eintrag muss auf eine "
                    f"live Seite zeigen oder die Karte wird ersetzt "
                    f"(Rendering-Fallback in layouts/_partials/home_startauswahl.html).")


class StartauswahlRenderingTests(unittest.TestCase):
    """Der Bau darf an redaktionellen Verweisen nie wieder sterben."""

    TEMPLATE = ROOT / "layouts" / "_partials" / "home_startauswahl.html"

    def test_ersatz_statt_baubruch(self):
        text = self.TEMPLATE.read_text(encoding="utf-8")
        self.assertIn(
            "ist nicht öffentlich im Build", text,
            "Ersatz-Meldung (warnf) aus home_info.html verschwunden")
        self.assertIn(
            "site.RegularPages.ByDate.Reverse", text,
            "Ersatz-Pool aus dem Live-Bestand aus home_info.html verschwunden")

    def test_alter_harter_fehlschlag_ist_weg(self):
        text = self.TEMPLATE.read_text(encoding="utf-8")
        self.assertNotIn(
            'errorf "Startauswahl: Ratgeber %s fehlt"', text,
            "Der alte errorf (Bau-Bruch #1573) ist zurück – bitte das "
            "Zwei-Ebenen-Muster aus dem Docstring dieser Tests benutzen")

    def test_notnagel_errorf_bleibt(self):
        text = self.TEMPLATE.read_text(encoding="utf-8")
        self.assertIn(
            "nur %d von %d Karten aus dem Live-Bestand befüllbar", text,
            "Der echte Notnagel (Live-Bestand kann die Karten nicht füllen) fehlt")


class EinsteigerOberflaechenTests(unittest.TestCase):
    """Die sichtbaren Wege zum einfachen Einstieg bleiben bestehen."""

    def test_blog_kopf_verlinkt_den_einstieg(self):
        text = (ROOT / "layouts" / "_default" / "list.html").read_text(encoding="utf-8")
        self.assertIn("ff-einstieg-hinweis", text, "Blog-Leiste (/posts/) verschwunden")
        self.assertIn('"start/" | relURL', text, "Blog-Leiste verlinkt /start/ nicht mehr")

    def test_footer_verlinkt_den_einstieg(self):
        text = (ROOT / "layouts" / "_partials" / "footer.html").read_text(encoding="utf-8")
        self.assertIn('href="{{ "start/" | absURL }}"', text,
                      "Footer-Link „Einfacher Einstieg“ verschwunden")

    def test_startseite_haelt_ihr_versprechen(self):
        text = (ROOT / "content" / "start" / "index.md").read_text(encoding="utf-8")
        for versprechen in (
            "Neu hier?",
            "In drei kleinen Schritten anfangen",
            "mit KI erstellt oder bearbeitet",
            "keine individuelle Finanz-, Steuer- oder Rechtsberatung",
        ):
            with self.subTest(versprechen=versprechen):
                self.assertIn(versprechen, text)

    def test_llms_txt_fuehrt_den_einstieg(self):
        text = (ROOT / "static" / "llms.txt").read_text(encoding="utf-8")
        self.assertIn("- Einfacher Einstieg", text)
        self.assertIn("https://franksfinanzcheck.de/start/", text)

    def test_llms_generator_ist_driftfrei(self):
        lauf = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "generate_llms_txt.py"), "--check"],
            capture_output=True, text=True, cwd=str(ROOT))
        self.assertEqual(
            lauf.returncode, 0,
            f"static/llms.txt weicht vom Generator ab (drift): {lauf.stdout} {lauf.stderr}")


if __name__ == "__main__":
    unittest.main()
