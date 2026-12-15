#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Regression: Kein grünes Ergebnis ohne Messung (Meldung #900).

DER VORFALL (26.10.2026)
------------------------
Der Lauf 40336062251 meldete „Statisches Audit: Exit 1 · Browser-Audit: Exit 1"
und im Browser-Teil:

    404 http://127.0.0.1:8099/ · kein <title> · kein <h1>

Das sah nach kaputtem Layout aus, war aber ein abgebrochener Bau: In
`public/` lagen nur Bruchstücke. Zwei Prüfungen hatten dafür keinen Begriff:

1. `layout_audit.py` lief über 0 Seiten und meldete „0 Links kaputt, alle OK"
   – ein **grünes** Ergebnis ohne Messung (`main()` prüfte nur, ob das
   VERZEICHNIS existiert).
2. `layout_browser_check.js` lud die 404-Seite und zählte „kein <title>,
   kein <h1>" als Layout-Befund – obwohl der Fehler im Bau lag. Ein leerer Bau
   und ein fehlender Browser teilten sich außerdem denselben Exit-Code 2
   („weich übersprungen", im Workflow grün).

Diese Tests halten die Reparatur fest – am Verhalten, nicht an Worten:

* `pruefe_baubasis()` und `main()`: leerer, abgebrochener und fehlender Bau
  sind ROT, mit Klartext-Grund und Zahlen; ein vollständiger Bau ist messbar.
* Der Browser-Audit ist ohne messbaren Bau ein **Werkzeugfehler (Exit 3)**,
  kein Befund (1) und keine weiche Überspringung (2).
* Der Alt-Text-Parser liest den MINIFIZIERTEN Bau: `alt=""` kommt dort als
  bloßes `alt` an. Das ist ein leerer Alt-Text (dekorativ erlaubt), kein
  fehlender – der Fehlalarm über 77 Kartenbilder war genau dieser Unterschied.
"""
from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import layout_audit as la  # noqa: E402

PAGE = ('<!DOCTYPE html><html lang="de"><head><meta charset="utf-8">'
        '<title>Seite</title>'
        '<link rel="canonical" href="https://example.org/x/">'
        '<link rel="alternate" hreflang="de" href="https://example.org/x/">'
        '</head><body><article><h1>Seite</h1><p>ok</p></article></body></html>')


class _Basis(unittest.TestCase):
    """Gemeinsames Gerüst: eigener Bau-Baum, eigener Report-Pfad."""

    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.base = self.tmp / "public"
        self.base.mkdir(parents=True)
        self._alt = (la.BASE, la.ROOT, la.REPORT)
        la.BASE = str(self.base)
        la.ROOT = str(self.tmp)
        la.REPORT = str(self.tmp / "LAYOUT-REPORT.md")
        self.addCleanup(self._restore)
        for bucket in (la.CRITICAL, la.WARN, la.OK):
            bucket.clear()

    def _restore(self) -> None:
        la.BASE, la.ROOT, la.REPORT = self._alt
        # Kein Befund darf in einen anderen Test durchbluten.
        for bucket in (la.CRITICAL, la.WARN, la.OK):
            bucket.clear()

    def seite(self, rel: str, text: str = PAGE) -> None:
        pfad = self.base / rel
        pfad.parent.mkdir(parents=True, exist_ok=True)
        pfad.write_text(text, encoding="utf-8")

    def vollbau(self) -> None:
        """Ein Bau, der die Mindestgrenzen erfüllt (ohne echte Inhalte)."""
        self.seite("index.html")
        for i in range(la.MIN_SEITEN):
            self.seite(f"seite-{i:02d}/index.html")
        self.seite("posts/artikel/index.html")


class BaubasisTests(_Basis):
    def test_selftest_laeuft_nicht_in_den_vollmodus(self) -> None:
        """`--selftest` prüft das WERKZEUG, nicht die Umgebung.

        Befund 23.11.2026: `layout_audit.py` kannte das Flag nicht. Ein
        Aufruf `--selftest` wurde still ignoriert und lief in den
        Vollmodus – der ohne `public/` mit „Bau fehlt" rot abbricht. Wer
        das Werkzeug prüfen wollte, prüfte also, ob ein Build existiert.
        Jetzt: Exit 0 OHNE Build, denn der Selbsttest legt seinen eigenen
        synthetischen Bau in ein Temp-Verzeichnis.
        """
        import os
        import subprocess
        import sys
        from pathlib import Path as P
        repo = P(__file__).resolve().parents[2]
        umgebung = {k: v for k, v in os.environ.items() if k != "LAYOUT_BASE_DIR"}
        lauf = subprocess.run(
            [sys.executable, str(repo / "scripts" / "layout_audit.py"), "--selftest"],
            capture_output=True, text=True, cwd=repo, env=umgebung)
        self.assertEqual(0, lauf.returncode,
                         "der Selbsttest darf nicht an einem fehlenden Build "
                         "scheitern:\n" + lauf.stdout + lauf.stderr)
        self.assertIn("SELBSTTEST bestanden", lauf.stdout)

    def test_leerer_bau_ist_nicht_messbar(self) -> None:
        probleme, seiten, artikel = la.pruefe_baubasis()
        self.assertTrue(probleme, "Ein leerer Bau muss Befunde liefern")
        self.assertEqual((seiten, artikel), (0, 0))
        text = " ".join(probleme)
        self.assertIn("index.html", text)
        self.assertIn(f"Mindestumfang für eine Messung: {la.MIN_SEITEN}", text)

    def test_teilbau_unter_mindestumfang_ist_rot(self) -> None:
        # Der Zustand vom 26.10.: ein paar Seiten, aber kein vollständiger Bau.
        self.seite("index.html")
        for i in range(3):
            self.seite(f"posts/kaputt-{i}/index.html")
        probleme, seiten, artikel = la.pruefe_baubasis()
        self.assertEqual(4, seiten)
        self.assertEqual(3, artikel)
        self.assertTrue(any("HTML-Seiten" in p for p in probleme), probleme)

    def test_vollbau_ist_messbar(self) -> None:
        self.vollbau()
        probleme, seiten, artikel = la.pruefe_baubasis()
        self.assertEqual([], probleme)
        self.assertGreaterEqual(seiten, la.MIN_SEITEN)
        self.assertGreaterEqual(artikel, la.MIN_ARTIKEL)

    def test_leerer_bau_macht_den_lauf_rot_und_schreibt_einen_report(self) -> None:
        # Vor der Reparatur: Exit 0 mit „alles OK" über 0 Seiten.
        self.assertEqual(1, la.main())
        report = Path(la.REPORT).read_text(encoding="utf-8")
        self.assertIn("Messbarkeit", report)
        self.assertIn("NICHTS belastbar geprüft", report)
        self.assertIn("kein grünes Ergebnis", report)
        self.assertFalse(any(line.startswith("Interne Links")
                             for line in la.OK),
                         "Ohne Bau darf keine Einzelprüfung OK melden")

    def test_fehlendes_verzeichnis_ist_rot_und_wird_berichtet(self) -> None:
        shutil.rmtree(self.base)
        self.assertEqual(1, la.main())
        report = Path(la.REPORT).read_text(encoding="utf-8")
        self.assertIn("existiert nicht", report)

    def test_report_nennt_die_gefundenen_zahlen(self) -> None:
        self.seite("index.html")
        la.main()
        report = Path(la.REPORT).read_text(encoding="utf-8")
        self.assertIn("1 HTML-Seiten und 0 Artikel", report)


class MinifizierteAttributeTests(_Basis):
    """Hugo --minify schreibt `alt=""` als `alt` – der Parser muss das lesen."""

    def test_tag_attributes_unterscheidet_leer_von_fehlt(self) -> None:
        attrs = la.tag_attributes(
            '<img loading=lazy src=/x.jpg alt aria-hidden=true>')
        self.assertIn("alt", attrs, "Ein namenloses Attribut ist NICHT fehlend")
        self.assertIsNone(attrs["alt"], "… sondern hat den leeren Wert")
        self.assertEqual("lazy", attrs["loading"])
        self.assertEqual("/x.jpg", attrs["src"])
        self.assertEqual("true", attrs["aria-hidden"])
        self.assertNotIn("data-ff-fcp-image", attrs)

        ohne = la.tag_attributes('<img src=/x.jpg class=deko>')
        self.assertNotIn("alt", ohne)

    def test_minifiziertes_leeres_alt_ist_dekorativ(self) -> None:
        # Exakt der gerenderte Stand aus _partials/extend_post_content.html.
        self.seite("posts/a/index.html", PAGE.replace(
            "<p>ok</p>",
            '<p>ok</p><img loading=lazy decoding=async '
            'data-ff-fcp-image=deferred src=/images/covers/360/x.jpg '
            'alt aria-hidden=true width=360 height=540 class=ff-related-card__img>'))
        la.check_alts()
        self.assertEqual([], la.WARN, f"Fehlalarm aus #900 ist zurück: {la.WARN}")
        self.assertTrue(any("0 ohne Alt-Text" in line for line in la.OK))

    def test_leeres_alt_mit_role_presentation_ist_dekorativ(self) -> None:
        self.seite("posts/a/index.html", PAGE.replace(
            "<p>ok</p>", '<p>ok</p><img src=/x.png alt role=presentation>'))
        la.check_alts()
        self.assertEqual([], la.WARN)

    def test_leeres_alt_ohne_dekorativ_marker_bleibt_befund(self) -> None:
        self.seite("posts/a/index.html", PAGE.replace(
            "<p>ok</p>", '<p>ok</p><img src=/x.png alt>'))
        la.check_alts()
        self.assertTrue(any("leeres alt" in line for line in la.WARN), la.WARN)

    def test_fehlendes_alt_bleibt_harter_hinweis(self) -> None:
        self.seite("posts/a/index.html", PAGE.replace(
            "<p>ok</p>", '<p>ok</p><img src=/x.png>'))
        la.check_alts()
        self.assertTrue(any("ohne alt-Attribut" in line for line in la.WARN), la.WARN)

    def test_generischer_alt_text_wird_weiter_erkannt(self) -> None:
        self.seite("posts/a/index.html", PAGE.replace(
            "<p>ok</p>", '<p>ok</p><img src=/images/covers/hero.jpg alt="hero-1200">'))
        la.check_alts()
        self.assertTrue(any("generischer Alt-Text" in line for line in la.WARN))


@unittest.skipUnless(shutil.which("node"), "node fehlt – Browser-Vertrag nicht prüfbar")
class BrowserVorpruefungTests(_Basis):
    """Der Browser-Audit unterscheidet drei Zustände – ausgeführt, nicht gelesen."""

    SCRIPT = ROOT / "scripts" / "layout_browser_check.js"

    def _lauf(self, base: Path) -> subprocess.CompletedProcess:
        env = {"PATH": "/usr/bin:/bin:/usr/local/bin",
               "LAYOUT_BASE": str(base),
               # Bewusst KEIN CHROME_PATH: ohne messbaren Bau darf der Audit
               # die fehlende Browser-Umgebung gar nicht erst als Ausrede
               # benutzen.
               "HOME": str(self.tmp)}
        return subprocess.run([shutil.which("node"), str(self.SCRIPT)],
                              capture_output=True, text=True, env=env)

    def test_leerer_bau_ist_werkzeugfehler_exit_3(self) -> None:
        lauf = self._lauf(self.base)
        self.assertEqual(3, lauf.returncode,
                         f"leerer Bau darf kein Befund (1) und keine weiche "
                         f"Überspringung (2) sein:\n{lauf.stderr}")
        self.assertIn("NICHTS gemessen", lauf.stderr)
        self.assertIn("fail-closed", lauf.stderr)

    def test_teilbau_ist_werkzeugfehler(self) -> None:
        # Startseite und ein Artikel sind da, aber kein vollständiger Bau –
        # genau der Zustand vom 26.10.2026.
        self.seite("index.html")
        self.seite("posts/artikel/index.html")
        lauf = self._lauf(self.base)
        self.assertEqual(3, lauf.returncode)
        self.assertIn("Mindestumfang", lauf.stderr)

    def test_messbarer_bau_ohne_chrome_ist_weich_uebersprungen(self) -> None:
        self.vollbau()
        lauf = self._lauf(self.base)
        self.assertEqual(2, lauf.returncode, lauf.stderr)
        self.assertIn("übersprungen", lauf.stderr)

    def test_selftest_bleibt_ohne_browser_lauffaehig(self) -> None:
        lauf = subprocess.run([shutil.which("node"), str(self.SCRIPT), "--selftest"],
                              capture_output=True, text=True)
        self.assertEqual(0, lauf.returncode, lauf.stderr)
        self.assertIn('"selftest":"ok"', lauf.stdout)




class CoverFrontmatterTests(_Basis):
    """#1514: Semantik prüfen, nicht die zufällige YAML-Schreibweise."""

    def post(self, fm: str, body: str = "") -> None:
        path = self.tmp / "content/posts/beispiel/index.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"---\n{fm}\n---\n{body}", encoding="utf-8")

    def covers(self, original: bool = True, variants: bool = True) -> None:
        root = self.tmp / "static/images/covers"
        paths = ["beispiel.jpg"] if original else []
        if variants:
            paths += [f"{fmt}/{size}beispiel.{fmt}"
                      for fmt in ("webp", "avif")
                      for size in ("", "360/", "480/", "620/", "720/")]
        for rel in paths:
            path = root / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.touch()

    def reset(self):
        for bucket in (la.CRITICAL, la.WARN, la.OK):
            bucket.clear()

    def test_zitatstile_und_flow_mapping_sind_gleichwertig(self):
        self.covers()
        covers = [
            f"cover:\n  image: {q}images/covers/beispiel.jpg{q}\n"
            f"  alt: {q}Ein Auto auf der Straße{q}"
            for q in ('"', "'", "")
        ] + [
            "cover: {image: images/covers/beispiel.jpg, alt: Ein Auto auf der Straße}",
            "cover:\n  image: images/covers/beispiel.jpg # Kommentar\n"
            "  alt: >-\n    Ein Auto auf\n    der Straße",
            'cover:\n  image: "images/covers/beispiel.jpg"\n'
            r'  alt: "Ein Auto mit \"Kfz\"-Police"',
        ]
        for fm in covers:
            with self.subTest(fm=fm):
                self.reset()
                self.post("draft: false\n" + fm)
                la.check_covers()
                la.check_alts()
                self.assertEqual(la.CRITICAL, [])
                self.assertEqual(la.WARN, [])

    def test_fehlendes_original_wird_in_jedem_zitatstil_erkannt(self):
        for q in ('"', "'", ""):
            with self.subTest(quote=q):
                self.reset()
                self.post(f"cover:\n  image: {q}images/covers/beispiel.jpg{q}")
                la.check_covers()
                self.assertIn("Original fehlt", "\n".join(la.CRITICAL))

    def test_fehlende_varianten_auch_beim_externen_buildpfad(self):
        self.covers(variants=False)
        self.post("cover:\n  image: images/covers/beispiel.jpg")
        # LAYOUT_BASE_DIR darf außerhalb des Source-Repos liegen.
        la.BASE = str(self.tmp / "separater-build/public")
        la.check_covers()
        self.assertNotIn("Original fehlt", "\n".join(la.CRITICAL))
        details = [line for line in la.CRITICAL if "fehlt" in line]
        self.assertEqual(len(details), 10)  # WebP/AVIF, je Original + 4 Größen

    def test_body_und_fremde_felder_sind_keine_cover_metadaten(self):
        self.post('quellen:\n  image: "images/covers/falsch.jpg"\n  alt: "Falsch"',
                  'cover:\n  image: "images/covers/body.jpg"\n  alt: "Body"')
        la.check_covers()
        la.check_alts()
        self.assertEqual(la.CRITICAL, [])
        self.assertIn("kein cover.image im Frontmatter", "\n".join(la.WARN))
        self.assertNotIn("og:image/Share-Bild fehlt", "\n".join(la.WARN))

    def test_alt_muss_unter_cover_stehen_und_nichtleer_sein(self):
        for alt in ('', '  alt: ""', "  alt: '   '", "  alt:"):
            with self.subTest(alt=alt):
                self.reset()
                self.post('alt: "Falsche Ebene"\ncover:\n'
                          '  image: images/covers/beispiel.jpg\n' + alt)
                la.check_alts()
                self.assertIn("Cover ohne cover.alt", "\n".join(la.WARN))

    def test_entwurf_ohne_cover_ist_weiterhin_kein_befund(self):
        self.post("draft: true")
        la.check_alts()
        self.assertEqual(la.WARN, [])
        self.assertIn("1 Entwurf/Entwürfe", "\n".join(la.OK))

    def test_trenner_im_wert_crlf_und_bom(self):
        self.covers()
        self.post('title: "Vorher---Nachher"\ncover:\n'
                  '  image: images/covers/beispiel.jpg\n  alt: Ein Auto')
        path = self.tmp / "content/posts/beispiel/index.md"
        text = path.read_text(encoding="utf-8")
        path.write_bytes(("\ufeff" + text.replace("\n", "\r\n")).encode("utf-8"))
        la.check_covers()
        la.check_alts()
        self.assertEqual(la.CRITICAL, [])
        self.assertEqual(la.WARN, [])

    def test_defektes_frontmatter_bleibt_kritisch_ohne_falsche_ok_zeile(self):
        for fm in ('cover: [', 'cover: []', 'cover:\n  image: 42',
                   'cover:\n  alt: false', '[]',
                   'cover:\n  image: a\n  image: b'):
            with self.subTest(fm=fm):
                self.reset()
                self.post(fm)
                la.check_covers()
                la.check_alts()
                self.assertEqual(len(la.CRITICAL), 1)
                self.assertIn("Frontmatter nicht prüfbar (beispiel)", la.CRITICAL[0])
                self.assertFalse(any(p.startswith(("Covers:", "Cover-Alt-Texte:"))
                                     for p in la.OK))

    def test_fehlendes_oder_offenes_frontmatter_ist_kritisch(self):
        self.post("draft: false")
        path = self.tmp / "content/posts/beispiel/index.md"
        for text in ('Nur Body', '---\ncover:\n  image: images/covers/beispiel.jpg'):
            with self.subTest(text=text):
                self.reset()
                path.write_text(text, encoding="utf-8")
                la.check_covers()
                self.assertEqual(len(la.CRITICAL), 1)

    def test_toml_und_json_frontmatter(self):
        self.covers()
        self.post("")
        path = self.tmp / "content/posts/beispiel/index.md"
        for text in (
            '+++\ndraft = false\n[cover]\nimage = "images/covers/beispiel.jpg"\n'
            'alt = "Ein Auto"\n+++\nBody',
            '{"cover": {"image": "images/covers/beispiel.jpg", "alt": "Ein Auto"}}\nBody',
        ):
            with self.subTest(text=text):
                self.reset()
                path.write_text(text, encoding="utf-8")
                la.check_covers()
                la.check_alts()
                self.assertEqual(la.CRITICAL, [])
                self.assertEqual(la.WARN, [])


if __name__ == "__main__":
    unittest.main()
