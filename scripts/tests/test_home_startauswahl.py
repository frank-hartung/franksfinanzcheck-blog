"""Die Freigabe eines einzelnen Ratgebers darf nicht den Deploy bestimmen."""
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path


@unittest.skipUnless(shutil.which('hugo'), 'Hugo benötigt')
class StartauswahlTest(unittest.TestCase):
    def test_rueckhalt_freigabe_und_fehlende_quelle(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'hugo.toml').write_text('baseURL = "https://example.org/"')
            partial = Path('layouts/_partials/home_startauswahl.html')
            (root / partial.parent).mkdir(parents=True)
            shutil.copy(Path(__file__).resolve().parents[2] / partial, root / partial)
            (root / 'layouts/home.html').write_text(
                'Start{{ partial "home_startauswahl.html" . }}')
            for slug in ('a', 'b'):
                (root / 'content/posts' / slug).mkdir(parents=True)
            (root / 'content/_index.md').write_text(
                '---\nstartauswahl:\n- page: /posts/a\n  teaser: Tipp-A\n'
                '- page: /posts/b\n  teaser: Tipp-B\n---\n')

            def post(slug, draft):
                (root / f'content/posts/{slug}/index.md').write_text(
                    f'---\ntitle: Artikel-{slug}\ndraft: {str(draft).lower()}\n---\n')

            def build():
                subprocess.run(['hugo'], cwd=root, check=True)
                return (root / 'public/index.html').read_text()

            post('a', True)
            post('b', True)
            self.assertNotIn('ff-startauswahl', build())
            post('b', False)
            html = build()
            self.assertIn('Tipp-B', html)
            self.assertNotIn('Tipp-A', html)
            self.assertNotIn('/posts/a/', html)
            post('a', False)
            self.assertIn('/posts/a/', build())
            (root / 'content/posts/a/index.md').unlink()
            result = subprocess.run(['hugo'], cwd=root, capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('Ratgeber /posts/a fehlt', result.stdout + result.stderr)
