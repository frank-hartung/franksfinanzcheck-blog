"""Nur der adresslose E-Mail-Teilen-Link wird vom Cloudflare-Schutz ausgenommen.

Der Live-Edge und dessen Decoder werden damit nicht nachgewiesen; dieser Test
sichert den von Hugo an den Edge gelieferten, minifizierten HTML-Vertrag.
"""
import os
import shutil
import subprocess
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

ROOT = Path(__file__).resolve().parents[2]


class EmailMarkerParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.inside = False
        self.opens = 0
        self.closes = 0
        self.nested = False
        self.unmatched = False
        self.protected_links = []
        self.outside_links = []
        self.protected_text = []

    def handle_comment(self, comment):
        if comment == 'email_off':
            self.nested |= self.inside
            self.inside = True
            self.opens += 1
        elif comment == '/email_off':
            self.unmatched |= not self.inside
            self.inside = False
            self.closes += 1

    def handle_starttag(self, tag, attrs):
        if tag == 'a':
            (self.protected_links if self.inside else self.outside_links).append(dict(attrs))

    def handle_data(self, text):
        if self.inside:
            self.protected_text.append(text)


class ParserTest(unittest.TestCase):
    def test_only_exact_cloudflare_markers_are_recognized(self):
        parser = EmailMarkerParser()
        parser.feed('<!--email_off--><a href="mailto:?body=x">Teilen</a><!--/email_off-->'
                    '<a href="mailto:kontakt@example.com">Kontakt</a>')
        self.assertEqual((parser.opens, parser.closes), (1, 1))
        self.assertFalse(parser.inside or parser.nested or parser.unmatched)
        self.assertEqual(len(parser.protected_links), 1)
        self.assertEqual(len(parser.outside_links), 1)


@unittest.skipUnless(shutil.which('hugo'), 'Hugo fehlt: Produktions-Build-Test nicht ausgeführt')
class ProductionBuildTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        env = os.environ.copy()
        for key in list(env):
            if key.upper() == 'HUGO_MINIFY_TDEWOLFF_HTML_KEEPCOMMENTS':
                del env[key]
        built = subprocess.run(['hugo', '--minify', '--destination', cls.temp.name],
                               cwd=ROOT, env=env, text=True, capture_output=True, timeout=120)
        if built.returncode:
            cls.temp.cleanup()
            raise AssertionError(built.stdout + built.stderr)

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def test_marker_scope_in_minified_home_article_and_legal_pages(self):
        paths = [Path('index.html'), Path('impressum/index.html'), Path('datenschutz/index.html'),
                 Path('posts/2026-08-10-dsl-wechselbonus-sichern/index.html')]
        for path in paths:
            with self.subTest(page=str(path)):
                parser = EmailMarkerParser()
                parser.feed((Path(self.temp.name) / path).read_text(encoding='utf-8'))
                self.assertEqual((parser.opens, parser.closes), (1, 1))
                self.assertFalse(parser.inside or parser.nested or parser.unmatched)
                self.assertEqual(len(parser.protected_links), 1)
                link = parser.protected_links[0]
                self.assertEqual(link.get('data-klick-netzwerk'), 'email')
                url = urlsplit(link['href'])
                self.assertEqual((url.scheme, url.path), ('mailto', ''))
                fields = parse_qs(url.query)
                self.assertTrue(fields.get('subject'))
                self.assertTrue(fields.get('body'))
                self.assertNotIn('@', ''.join(parser.protected_text))
                self.assertNotIn('@', link['href'])
                if path == Path('impressum/index.html'):
                    self.assertTrue(any(a.get('href', '').startswith('mailto:kontakt@')
                                        for a in parser.outside_links),
                                    'Kontaktadresse muss außerhalb der Ausnahme bleiben')


if __name__ == '__main__':
    unittest.main()
