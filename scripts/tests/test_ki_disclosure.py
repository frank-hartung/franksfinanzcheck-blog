"""`ai_disclosure` – autorenseitige KI-Deklaration im Frontmatter.

Geprüft wird die Brücke zu den bestehenden Wahrheiten, nicht eine zweite:
`ai_disclosure.cover_ai` / `.text_ai_assisted` müssen in denselben
Modalitäten (image/text), Ankern und Gates landen wie `cover.ai_generated`
/ `ai_generated`, und `ai_disclosure.editorial_review` darf ohne
freigegebene `redaktionelle_pruefung` weder als Nachweis durchgehen noch
ein Prüfsiegel auslösen.
"""
from __future__ import annotations

import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from scripts import ki_cover_provenienz as cover_gate
from scripts import ki_kennzeichnung_gate as kennzeichnung
from scripts import ki_provenienz as kp

ROOT = Path(__file__).resolve().parents[2]
HUGO = os.environ.get("HUGO_BIN", "hugo")

LEERES_REGISTER = {"maschinell": set(), "menschlich": set()}


def schreibe_posts(wurzel: Path, proben: dict[str, str]) -> Path:
    posts = wurzel / "posts"
    for slug, kopf in proben.items():
        (posts / slug).mkdir(parents=True)
        (posts / slug / "index.md").write_text(
            f"---\ntitle: {slug}\n{kopf}\n---\nText\n", encoding="utf-8")
    return posts


class KennzeichnungDisclosureTest(unittest.TestCase):
    def funde(self, proben):
        with tempfile.TemporaryDirectory() as tmp:
            posts = schreibe_posts(Path(tmp), proben)
            return {kennzeichnung.slug_von(p): g
                    for p, g in kennzeichnung.pruefen(posts, LEERES_REGISTER)}

    def test_vorlage_korrekt_ist_ohne_befund(self):
        # Exakt der Block aus der Vorlage, mit passendem Cover-Nachweispfad
        # und freigegebener redaktioneller Prüfung.
        kopf = (
            "ai_generated: true\n"
            "redaktionelle_pruefung:\n  status: freigegeben\n  pruefer:\n    name: X\n"
            "cover:\n  image: images/covers/x.jpg\n  ai_generated: true\n"
            "ai_disclosure:\n  cover_ai: true\n"
            "  cover_label: \"Symbolbild (KI-generiert)\"\n"
            "  text_ai_assisted: false\n  editorial_review: true")
        self.assertEqual(self.funde({"probe": kopf}), {})

    def test_widerspruch_cover_ai_gegen_cover_flag(self):
        kopf = ("ai_generated: true\ncover:\n  image: images/covers/x.jpg\n"
                "  ai_generated: false\nai_disclosure:\n  cover_ai: true")
        funde = self.funde({"probe": kopf})
        self.assertTrue(funde["probe"].startswith("K4 "), funde)

    def test_editorial_review_ohne_siegel_ist_befund(self):
        kopf = "ai_generated: true\nai_disclosure:\n  editorial_review: true"
        funde = self.funde({"probe": kopf})
        self.assertTrue(funde["probe"].startswith("K5 "), funde)

    def test_cover_label_ohne_ki_cover_ist_befund(self):
        kopf = ("ai_generated: true\ncover:\n  image: images/covers/x.jpg\n"
                "ai_disclosure:\n  cover_ai: false\n"
                "  cover_label: \"Symbolbild (KI-generiert)\"")
        funde = self.funde({"probe": kopf})
        self.assertTrue(funde["probe"].startswith("K6 "), funde)

    def test_text_assistiert_erfuellt_k2(self):
        kopf = "ai_generated: false\nai_disclosure:\n  text_ai_assisted: true"
        self.assertEqual(self.funde({"probe": kopf}), {})

    def test_ohne_disclosure_bleibt_k2(self):
        self.assertTrue(
            self.funde({"probe": "ai_generated: false"})["probe"].startswith("K2 "))


class ProvenienzLeserTest(unittest.TestCase):
    def test_seiten_lesen_beide_deklarationspfade(self):
        with tempfile.TemporaryDirectory() as tmp:
            wurzel = Path(tmp)
            proben = {
                "beide": ("ai_generated: false\nai_disclosure:\n"
                          "  cover_ai: true\n  text_ai_assisted: true\n"),
                "klassisch": ("ai_generated: true\ncover:\n"
                              "  image: /x.jpg\n  ai_generated: true\n"),
                "nichts": "ai_generated: false\n",
            }
            for slug, kopf in proben.items():
                ordner = wurzel / "content" / "posts" / slug
                ordner.mkdir(parents=True)
                (ordner / "index.md").write_text(
                    f"---\ntitle: {slug}\ndate: 2026-01-01\n{kopf}---\nText\n",
                    encoding="utf-8")
            gelesen = {s.slug: s for s in kp.seiten(wurzel)}
            self.assertTrue(gelesen["beide"].ki_text)
            self.assertTrue(gelesen["beide"].ki_bild)
            self.assertTrue(gelesen["klassisch"].ki_text)
            self.assertTrue(gelesen["klassisch"].ki_bild)
            self.assertFalse(gelesen["nichts"].ki_text)
            self.assertFalse(gelesen["nichts"].ki_bild)

    def test_signale_erkennen_label_und_assistenztext(self):
        bild = kp.signale(
            '<html><body><span data-ff-ki-image-label>Symbolbild (KI-generiert)'
            '</span></body></html>')
        self.assertTrue(bild["anker"]["image"])
        text = kp.signale(
            '<html><body><aside data-ff-ki-label>Dieser Text enthält '
            'KI-generierte oder KI-bearbeitete Inhalte (Art. 50 Abs. 4 KI-VO).'
            '</aside></body></html>')
        self.assertTrue(text["anker"]["text"])
        geprueft = kp.signale(
            '<html><body><aside data-ff-ki-label>Dieser Ratgeber wurde '
            'KI-gestützt vorbereitet, vollständig menschlich geprüft und '
            'redaktionell verantwortet.</aside></body></html>')
        self.assertTrue(geprueft["anker"]["text"])

    def test_signale_beliebige_label_bleiben_unerkannt(self):
        # Fail-closed: Ein beliebiges Cover-Label ersetzt den klaren
        # KI-Hinweis nicht – die Wache (M4) muss hier rot werden.
        sig = kp.signale(
            '<html><body><span data-ff-ki-image-label>Titelbild</span></body></html>')
        self.assertFalse(sig["anker"]["image"])


def _yaml_da() -> bool:
    try:
        import yaml  # noqa: F401
        return True
    except ImportError:
        return False


@unittest.skipUnless(_yaml_da(), "PyYAML nicht installiert")
class SocialDisclosureTest(unittest.TestCase):
    def test_text_assistiert_zaehlt_als_ki_text(self):
        kopf = "title: T\nai_generated: false\nai_disclosure:\n  text_ai_assisted: true\n"
        self.assertEqual(kp.social_erklaerungen(kopf), (True, False))

    def test_cover_ai_ohne_nachweis_wird_nicht_gesendet(self):
        kopf = "title: T\nai_generated: false\nai_disclosure:\n  cover_ai: true\n"
        with self.assertRaises(kp.WerkzeugFehler):
            kp.social_erklaerungen(kopf)


class CoverGateDisclosureTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.image = self.root / "static/images/test.jpg"
        self.image.parent.mkdir(parents=True)
        self.image.write_bytes(b"original")
        self.sha = hashlib.sha256(self.image.read_bytes()).hexdigest()
        self.post = self.root / "content/posts/x/index.md"
        self.post.parent.mkdir(parents=True)

    def put(self, body):
        self.post.write_text("---\ntitle: Test\n" + body + "\n---\nText\n",
                             encoding="utf-8")

    def test_disclosure_cover_ohne_nachweis_ist_fehler(self):
        self.put("cover:\n  image: /images/test.jpg\n"
                 "ai_disclosure:\n  cover_ai: true")
        records, errors = cover_gate.audit(self.root)
        self.assertEqual(records[0]["herkunft"], "ki_deklariert")
        self.assertTrue(errors and "ki_pruefung" in errors[0], errors)

    def test_disclosure_cover_mit_nachweis_ist_gruen(self):
        self.put("cover:\n  image: /images/test.jpg\n  ki_pruefung:\n"
                 f"    sha256: {self.sha}\n    quelle: \"Generator-Auftrag 17\"\n"
                 "    geprueft_am: 2026-01-01\n    deepfake: false\n"
                 "ai_disclosure:\n  cover_ai: true")
        _, errors = cover_gate.audit(self.root)
        self.assertEqual(errors, [])
        self.assertIn(self.image.resolve(), cover_gate.protected_paths(self.root))


class InlineShortcodeTest(unittest.TestCase):
    def test_shortcode_datei_traegt_standard_und_badge(self):
        quelle = (ROOT / "layouts/shortcodes/ai-disclosure.html").read_text(
            encoding="utf-8")
        self.assertIn('.Get "text"', quelle)
        self.assertIn('Symbolbild (KI-generiert)', quelle)
        self.assertIn("ai-disclosure--inline", quelle)
        self.assertIn("ai-disclosure__badge", quelle)

    def test_css_traegt_betreiber_design(self):
        css = (ROOT / "assets/css/extended/z-premium-blog.css").read_text(
            encoding="utf-8")
        self.assertIn(".ai-disclosure {", css)
        self.assertIn("border-left: 3px solid var(--ff-green-2)", css)
        self.assertIn(".ai-disclosure--article", css)
        self.assertIn("margin: 1rem 0 1.5rem", css)
        self.assertIn(".ai-disclosure__badge", css)
        self.assertIn("white-space: nowrap", css)


@unittest.skipUnless(shutil.which(HUGO), "Hugo nicht installiert")
class DisclosureRenderTest(unittest.TestCase):
    """Render-Vertrag mit den echten Vorlagen (läuft mit Hugo in CI)."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        root = Path(cls.tmp.name)

        def write(rel, inhalt):
            datei = root / rel
            datei.parent.mkdir(parents=True, exist_ok=True)
            datei.write_text(inhalt, encoding="utf-8")

        write("hugo.toml", 'baseURL = "https://example.org/"\ntitle = "Test"\n')
        for vorlage in ("cover.html", "ff_pruefzeile.html", "article_dates.html",
                        "ki_provenienz.html", "ai-disclosure.html",
                        "_funcs/ki_modalitaeten.html"):
            write("layouts/_partials/" + vorlage,
                  (ROOT / "layouts/_partials" / vorlage).read_text(encoding="utf-8"))
        write("layouts/shortcodes/ai-disclosure.html",
              (ROOT / "layouts/shortcodes/ai-disclosure.html").read_text(encoding="utf-8"))
        write("layouts/_partials/asset_url.html", "{{ return . }}")
        write("layouts/_default/baseof.html",
              '<!doctype html><html><head>{{ block "kopf" . }}{{ end }}</head>'
              '<body>{{ block "main" . }}{{ end }}</body></html>')
        write("layouts/_default/single.html",
              '{{ define "kopf" }}{{ partial "ki_provenienz.html" . }}{{ end }}'
              '{{ define "main" }}{{ partial "ff_pruefzeile.html" . }}'
              '{{ partial "ai-disclosure.html" (dict "context" . "scope" "article") }}'
              '{{ partial "cover.html" (dict "cxt" . "IsSingle" true "isHidden" false) }}'
              '{{ .Content }}'
              '{{ end }}')
        write("content/posts/_index.md", "---\ntitle: Posts\n---\n")

        proben = {
            # Der Vorlage-Block 1:1 – KI-Cover mit Symbolbild-Label,
            # Text nicht KI, redaktionelle Prüfung freigegeben.
            "snippet": (
                "ai_generated: false\nhideReaderToolbar: true\n"
                "redaktionelle_pruefung:\n  status: freigegeben\n"
                "  pruefer:\n    name: Frank Hartung\n    rolle: Redaktion\n"
                "  pruefdatum: 2026-01-01\n  naechste_pruefung: 2027-01-01\n"
                "  aenderungsgrund: Test\n"
                "cover:\n  image: /test.jpg\n  caption: Testbild\n"
                "ai_disclosure:\n  cover_ai: true\n"
                "  cover_label: \"Symbolbild (KI-generiert)\"\n"
                "  text_ai_assisted: false\n  editorial_review: true\n"),
            # Nur Text-Unterstützung: schwächerer Hinweis, Modalität text.
            "assistiert": (
                "ai_generated: false\nhideReaderToolbar: true\n"
                "ai_disclosure:\n  text_ai_assisted: true\n"),
            # Text-Unterstützung + editorial_review + echtes Siegel:
            # nur dann darf der Hinweis „vollständig geprüft" erscheinen.
            "assistiert-geprueft": (
                "ai_generated: false\nhideReaderToolbar: true\n"
                "redaktionelle_pruefung:\n  status: freigegeben\n"
                "  pruefer:\n    name: Frank Hartung\n    rolle: Redaktion\n"
                "  pruefdatum: 2026-01-01\n  naechste_pruefung: 2027-01-01\n"
                "  aenderungsgrund: Test\n"
                "ai_disclosure:\n  text_ai_assisted: true\n"
                "  editorial_review: true\n"),
            # editorial_review ohne Siegel: generischer Hinweis, KEINE
            # Prüfungsbehauptung (Bool allein belegt keine Prüfung).
            "assistiert-ohne-siegel": (
                "ai_generated: false\nhideReaderToolbar: true\n"
                "ai_disclosure:\n  text_ai_assisted: true\n"
                "  editorial_review: true\n"),
            "plain": "ai_generated: false\nhideReaderToolbar: true\n",
            # Inline-Shortcode im Fließtext (Standard- + Eigen-Text).
            "inline": "ai_generated: false\nhideReaderToolbar: true\n",
        }
        for slug, feld in proben.items():
            koerper = ("{{< ai-disclosure >}}\n\n"
                       "{{< ai-disclosure text=\"KI-Symbolbild (Beispiel)\" >}}\n"
                       if slug == "inline" else "Text\n")
            write(f"content/posts/{slug}/index.md",
                  f"---\ntitle: {slug}\ndate: 2026-01-01\n{feld}---\n{koerper}")
        subprocess.run([HUGO, "--quiet"], cwd=root, check=True,
                       capture_output=True, text=True)
        cls.root = root

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def html(self, slug):
        return (self.root / "public/posts" / slug / "index.html").read_text(
            encoding="utf-8")

    def scope(self, slug):
        import re
        m = re.search(r'<meta name="ai-generated-scope" content="([^"]*)"',
                      self.html(slug))
        return m.group(1) if m else None

    def test_snippet_cover_label_und_modalitaet_image(self):
        html = self.html("snippet")
        self.assertIn("Symbolbild (KI-generiert)", html)
        self.assertIn("ai-disclosure ai-disclosure--cover", html)
        self.assertIn("ai-disclosure__badge", html)
        self.assertEqual(html.count("data-ff-ki-image-label"), 1)
        self.assertEqual(html.count("data-ff-ki-label"), 0,
                         "editorial_review allein darf keinen Text-Hinweis faken")
        self.assertEqual(self.scope("snippet"), "image")
        self.assertIn('data-ai-generated="true"', html)
        self.assertNotIn("<source", html)
        self.assertNotIn("srcset=", html)
        self.assertIn("Testbild", html)

    def test_text_assistiert_zeigt_hinweis_und_modalitaet_text(self):
        html = self.html("assistiert")
        self.assertEqual(html.count("data-ff-ki-label"), 1)
        self.assertIn("ai-disclosure ai-disclosure--article", html)
        self.assertIn("Dieser Text enthält KI-generierte oder "
                      "KI-bearbeitete Inhalte (Art. 50 Abs. 4 KI-VO).", html)
        self.assertIn('<meta name="ai-generated" content="true">', html)
        self.assertEqual(self.scope("assistiert"), "text")

    def test_editorial_satz_nur_mit_siegel(self):
        geprueft = self.html("assistiert-geprueft")
        self.assertIn("Dieser Ratgeber wurde KI-gestützt vorbereitet, "
                      "vollständig menschlich geprüft und redaktionell "
                      "verantwortet.", geprueft)
        self.assertEqual(geprueft.count("data-ff-ki-label"), 1)
        ohne = self.html("assistiert-ohne-siegel")
        self.assertNotIn("vollständig menschlich geprüft", ohne)
        self.assertIn("Dieser Text enthält KI-generierte oder "
                      "KI-bearbeitete Inhalte (Art. 50 Abs. 4 KI-VO).", ohne)

    def test_inline_shortcode_rendert_hinweis(self):
        html = self.html("inline")
        self.assertIn("ai-disclosure ai-disclosure--inline", html)
        self.assertIn('aria-label="KI-Kennzeichnung"', html)
        self.assertIn("Symbolbild (KI-generiert)", html)
        self.assertIn("KI-Symbolbild (Beispiel)", html)
        # Der Shortcode ist eine redaktionelle Inline-Notiz, keine
        # Deklaration: Ohne Frontmatter bleibt diese Seite ohne Signal.
        self.assertIsNone(self.scope("inline"))

    def test_plain_ohne_signale(self):
        html = self.html("plain")
        self.assertNotIn("data-ff-ki-label", html)
        self.assertNotIn("data-ff-ki-image-label", html)
        self.assertIsNone(self.scope("plain"))


if __name__ == "__main__":
    unittest.main()
