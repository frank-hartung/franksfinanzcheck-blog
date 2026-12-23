import datetime as dt
import hashlib
import io
import os
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import bot_status
import check_uniqueness as twin
import grammar_check
import profi_polish
import park_state
import publication_check as pc
import publication_release as pr
import publish as manual_publish
import publish_day_check as watchdog
import publish_gate as pg
import requeue_quality_holds as rqh
import reserve_pool as rp
import r5_absatz_splitter as r5
import spellcheck


class Monday(dt.date):
    @classmethod
    def today(cls):
        return cls(2026, 9, 7)


class DeliveryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.posts = Path(self.tmp.name)

    def post(self, slug, draft=True, reserve=False):
        p = self.posts / slug / 'index.md'
        p.parent.mkdir()
        p.write_text(f'---\ntitle: Test\ndate: 2026-09-07T06:00:00Z\ndraft: {str(draft).lower()}\nreserve: {str(reserve).lower()}\n---\nBody')
        return p

    def test_weekend_expected_day(self):
        for day in (5, 6, 7):
            self.assertEqual(pc.expected_day(dt.date(2026, 9, day)), dt.date(2026, 9, 4) if day < 7 else dt.date(2026, 9, 7))

    def test_drafts_never_satisfy_quota(self):
        self.post('a', draft=False)
        self.post('b')
        self.assertFalse(pc.check(dt.date(2026, 9, 7), posts_dir=self.posts)['ok'])

    def test_two_live_satisfy_source_only(self):
        self.post('a', draft=False)
        self.post('b', draft=False)
        self.assertTrue(pc.check(dt.date(2026, 9, 7), posts_dir=self.posts)['ok'])

    @patch('reserve_pool.now_utc_iso', lambda: '2026-09-07T12:00:00Z')
    @patch('reserve_pool.datetime.date', Monday)
    def test_rejected_reserve_restored_next_candidate_fills(self):
        rejected = self.post('a', reserve=True)
        before = rejected.read_bytes()
        self.post('b', reserve=True)
        self.post('c', reserve=True)
        manual = self.post('manual')
        published = rp.publish_to_min(posts_dir=self.posts, validator=lambda p: p.parent.name != 'a')
        self.assertEqual(published, ['b', 'c'])
        self.assertEqual(rejected.read_bytes(), before)
        self.assertIn('draft: true', manual.read_text())
        self.assertEqual(rp.publish_to_min(posts_dir=self.posts, validator=lambda p: True), [])

    @patch('reserve_pool.now_utc_iso', lambda: '2026-09-07T12:00:00Z')
    @patch('reserve_pool.datetime.date', Monday)
    def test_redirect_source_is_never_promoted(self):
        """Ein Alias bleibt Hold, auch wenn das Reife-Zertifikat grün wäre."""
        slug = '2026-10-24-heizoel-preise-2026-so-findest-du-den-optimalen-kaufzeitpu'
        post = self.post(slug, reserve=True)
        before = post.read_bytes()
        data = self.posts / 'data'
        data.mkdir()
        (data / 'weiterleitungen.yaml').write_text(
            'eintraege:\n'
            f'  - von: "/posts/{slug}/"\n'
            '    nach: "/pillar/strom-sparen/"\n'
            '    regel: "C"\n'
            '    grund: "bewusst geparkt"\n',
            encoding='utf-8')
        (data / 'url_entfallen.yaml').write_text('eintraege: []\n', encoding='utf-8')

        with redirect_stdout(io.StringIO()) as output:
            published = rp.publish_to_min(
                posts_dir=self.posts,
                validator=lambda p: True,
            )
        self.assertEqual(published, [])
        self.assertEqual(post.read_bytes(), before)
        self.assertIn('Weiterleitungsquelle', output.getvalue())

    @patch('reserve_pool.now_utc_iso', lambda: '2026-09-07T12:00:00Z')
    @patch('reserve_pool.datetime.date', Monday)
    def test_reserve_hold_outweighs_a_conflicting_pool_flag(self):
        blocked = self.post('a-blocked', reserve=True)
        retired = self.post('b-retired', reserve=True)
        held = self.post('c-park-hold', reserve=True)
        available = self.post('d-available', reserve=True)
        for post, marker in (
            (blocked, 'reserve_blocked: "Redaktionelle Prüfung ausstehend"'),
            (retired, 'reserve_retired: true'),
            (held, 'cadence_grund: "fachliche Prüfung ausstehend"'),
        ):
            post.write_text(post.read_text().replace('reserve: true\n---',
                                                     'reserve: true\n' + marker + '\n---'))
        before = {post: post.read_bytes() for post in (blocked, retired, held)}
        self.assertEqual(rp.reserve_drafts(self.posts), [available])
        validated = []
        with redirect_stdout(io.StringIO()):
            published = rp.publish_to_min(
                posts_dir=self.posts,
                validator=lambda post: validated.append(post.parent.name) or True)
        self.assertEqual(published, ['d-available'])
        self.assertEqual(validated, ['d-available'])
        for post, original in before.items():
            self.assertEqual(post.read_bytes(), original)

    @patch('reserve_pool.now_utc_iso', lambda: '2026-09-07T12:00:00Z')
    @patch('reserve_pool.datetime.date', Monday)
    def test_reserve_rechecks_hold_before_writing(self):
        post = self.post('a-held', reserve=True)
        post.write_text(post.read_text().replace('reserve: true\n---',
                        'reserve: true\nreserve_blocked: "Redaktionelle Prüfung"\n---'))
        before = post.read_bytes()
        validated = []
        # Simuliert einen veralteten Kandidaten-Snapshot nach einer Sperre.
        with patch.object(rp, 'reserve_drafts', return_value=[post]), \
             redirect_stdout(io.StringIO()):
            published = rp.publish_to_min(
                posts_dir=self.posts,
                validator=lambda p: validated.append(p) or True)
        self.assertEqual(published, [])
        self.assertEqual(validated, [])
        self.assertEqual(post.read_bytes(), before)

    def test_manual_publish_does_not_remove_explicit_reserve_holds(self):
        for marker in ('reserve_blocked: "Redaktionelle Prüfung"',
                       'reserve_retired: true', 'reserve_retired: false'):
            with self.subTest(marker=marker):
                post = self.post('held-' + str(len(list(self.posts.iterdir()))), draft=True)
                post.write_text(post.read_text().replace('reserve: false\n---',
                                                        marker + '\n---'))
                before = post.read_bytes()
                with patch.object(manual_publish, 'POSTS_DIR', str(self.posts)), \
                     redirect_stdout(io.StringIO()) as output:
                    count = manual_publish.publish(str(post))
                self.assertEqual(count, 0)
                self.assertEqual(post.read_bytes(), before)
                self.assertIn('Reserve-Sperre', output.getvalue())

    def test_park_release_does_not_clear_an_explicit_reserve_hold(self):
        post = self.post('held-queue', draft=True)
        post.write_text(post.read_text().replace(
            'draft: true\n', 'draft: true\ncadence_wait: true\n'
            'reserve_blocked: "Redaktionelle Prüfung"\n'))
        before = post.read_bytes()
        self.assertFalse(park_state.release(post))
        self.assertEqual(post.read_bytes(), before)

    def test_manual_publish_cannot_bypass_redirect_source_guard(self):
        slug = 'alias-source'
        post = self.post(slug, draft=True)
        before = post.read_bytes()
        data = self.posts / 'data'
        data.mkdir()
        (data / 'weiterleitungen.yaml').write_text(
            'eintraege:\n  - von: "/posts/alias-source/"\n'
            '    nach: "/posts/anderes-ziel/"\n'
            '    regel: "C"\n    grund: "test"\n',
            encoding='utf-8')
        (data / 'url_entfallen.yaml').write_text('eintraege: []\n', encoding='utf-8')
        with patch.object(manual_publish, 'POSTS_DIR', str(self.posts)), \
             redirect_stdout(io.StringIO()) as output:
            count = manual_publish.publish(str(post))
        self.assertEqual(count, 0)
        self.assertEqual(post.read_bytes(), before)
        self.assertIn('Weiterleitungsquelle', output.getvalue())

    @patch('reserve_pool.now_utc_iso', lambda: '2026-09-07T12:00:00Z')
    @patch('reserve_pool.datetime.date', Monday)
    def test_validator_error_restores_and_fails_closed(self):
        p = self.post('a', reserve=True)
        before = p.read_bytes()
        with self.assertRaises(RuntimeError):
            rp.publish_to_min(posts_dir=self.posts, validator=lambda p: (_ for _ in ()).throw(RuntimeError('gate unavailable')))
        self.assertEqual(p.read_bytes(), before)

    def test_offday_does_not_publish(self):
        class Tuesday(Monday):
            @classmethod
            def today(cls):
                return cls(2026, 9, 8)
        p = self.post('a', reserve=True)
        before = p.read_bytes()
        with patch('reserve_pool.datetime.date', Tuesday):
            self.assertEqual(rp.publish_to_min(posts_dir=self.posts, validator=lambda p: True), [])
        self.assertEqual(p.read_bytes(), before)

    def test_over_capacity_fails(self):
        for slug in ('a', 'b', 'c', 'd'):
            self.post(slug, draft=False)
        self.assertFalse(pc.check(dt.date(2026, 9, 7), posts_dir=self.posts)['ok'])

    @patch('reserve_pool.now_utc_iso', lambda: '2026-09-07T12:00:00Z')
    @patch('reserve_pool.datetime.date', Monday)
    def test_empty_reserve_cannot_fake_success(self):
        self.assertEqual(rp.publish_to_min(posts_dir=self.posts, validator=lambda p: True), [])
        self.assertFalse(pc.check(dt.date(2026, 9, 7), posts_dir=self.posts)['ok'])

    @patch('reserve_pool.now_utc_iso', lambda: '2026-09-08T00:00:00Z')
    @patch('reserve_pool.datetime.date', Monday)
    def test_midnight_rollover_keeps_draft(self):
        p = self.post('a', reserve=True)
        before = p.read_bytes()
        self.assertEqual(rp.publish_to_min(posts_dir=self.posts, validator=lambda p: True), [])
        self.assertEqual(p.read_bytes(), before)

    def test_requeue_fallback_restores_rejected_and_fills_min(self):
        class FixedDateTime(dt.datetime):
            @classmethod
            def now(cls, tz=None):
                return cls(2026, 9, 7, 12, 0, tzinfo=dt.timezone.utc)

        live = self.post('live', draft=False)
        rejected = self.post('old-a', draft=True)
        accepted = self.post('old-b', draft=True)
        for p in (rejected, accepted):
            text = p.read_text()
            text = text.replace('draft: true\n', 'draft: true\ncadence_wait: true\ncadence_demoted: 2026-09-06T12:00:00Z\ncadence_grund: "test"\n')
            p.write_text(text)
        before_rejected = rejected.read_bytes()

        with patch.object(pr.dt, 'datetime', FixedDateTime), \
             patch('cadence_guard.now_utc_iso', lambda: '2026-09-07T12:00:00Z'):
            published = pr.promote_requeue_to_min(
                posts_dir=self.posts,
                validator=lambda p: p.parent.name == 'old-b')

        self.assertEqual(published, ['old-b'])
        self.assertEqual(rejected.read_bytes(), before_rejected)
        self.assertIn('draft: false', accepted.read_text())
        self.assertNotIn('cadence_wait:', accepted.read_text())
        self.assertIn('draft: false', live.read_text())

    def test_requeue_fallback_does_not_promote_a_reserve_hold(self):
        class FixedDateTime(dt.datetime):
            @classmethod
            def now(cls, tz=None):
                return cls(2026, 9, 7, 12, 0, tzinfo=dt.timezone.utc)

        self.post('live', draft=False)
        held = self.post('a-held')
        available = self.post('b-available')
        for post in (held, available):
            post.write_text(post.read_text().replace(
                'draft: true\n', 'draft: true\ncadence_wait: true\n'))
        held.write_text(held.read_text().replace(
            'cadence_wait: true\n',
            'cadence_wait: true\nreserve_blocked: "Redaktionelle Prüfung"\n'))
        before = held.read_bytes()
        validated = []
        with patch.object(pr.dt, 'datetime', FixedDateTime), \
             patch('cadence_guard.now_utc_iso', lambda: '2026-09-07T12:00:00Z'), \
             redirect_stdout(io.StringIO()):
            published = pr.promote_requeue_to_min(
                posts_dir=self.posts,
                validator=lambda post: validated.append(post.parent.name) or True)
        self.assertEqual(published, ['b-available'])
        self.assertEqual(validated, ['b-available'])
        self.assertEqual(held.read_bytes(), before)

    def test_requeue_fallback_skips_open_f4_befunde(self):
        """WF-3CAD (21.12.2026): Ein F4-blockierter Wartender wird namentlich
        übersprungen – ohne Validator-Aufruf (kein Hugo-Build, kein STRICT-
        Gate) und bytegenau unverändert. Der nächste freie Kandidat füllt
        das Minimum. Ledger mockbar über cadence_guard.offene_befund_slugs
        (dieselbe SSOT wie die blinde Kadenz-Förderung seit #1279)."""
        class FixedDateTime(dt.datetime):
            @classmethod
            def now(cls, tz=None):
                return cls(2026, 9, 7, 12, 0, tzinfo=dt.timezone.utc)

        self.post('live', draft=False)
        blocked = self.post('a-blocked')
        available = self.post('b-available')
        for post in (blocked, available):
            post.write_text(post.read_text().replace(
                'draft: true\n', 'draft: true\ncadence_wait: true\n'))
        before = blocked.read_bytes()
        validated = []
        with patch.object(pr.dt, 'datetime', FixedDateTime), \
             patch('cadence_guard.now_utc_iso', lambda: '2026-09-07T12:00:00Z'), \
             patch('cadence_guard.offene_befund_slugs',
                   lambda: {'a-blocked'}), \
             redirect_stdout(io.StringIO()):
            published = pr.promote_requeue_to_min(
                posts_dir=self.posts,
                validator=lambda post: validated.append(post.parent.name) or True)
        self.assertEqual(published, ['b-available'])
        self.assertEqual(validated, ['b-available'])
        self.assertEqual(blocked.read_bytes(), before)

    def test_cadence_does_not_promote_a_reserve_hold(self):
        import cadence_guard as cg
        held = self.post('a-held')
        available = self.post('b-available')
        for post in (held, available):
            post.write_text(post.read_text().replace(
                'draft: true\n', 'draft: true\ncadence_wait: true\n'))
        held.write_text(held.read_text().replace(
            'cadence_wait: true\n',
            'cadence_wait: true\nreserve_retired: true\n'))
        before = held.read_bytes()
        posts = cg.load_posts(self.posts)
        with patch('cadence_guard.datetime.date', Monday), \
             redirect_stdout(io.StringIO()):
            promoted = cg.requeue_to_capacity(
                posts, max_d=1, now_fn=lambda: '2026-09-07T12:00:00Z')
        self.assertEqual([p['slug'] for p in promoted], ['b-available'])
        self.assertEqual(held.read_bytes(), before)

    def test_cadence_rechecks_a_stale_candidate_snapshot(self):
        import cadence_guard as cg
        held = self.post('held')
        held.write_text(held.read_text().replace(
            'draft: true\n', 'draft: true\ncadence_wait: true\n'))
        posts = cg.load_posts(self.posts)
        held.write_text(held.read_text().replace(
            'cadence_wait: true\n',
            'cadence_wait: true\nreserve_blocked: "Redaktionelle Prüfung"\n'))
        before = held.read_bytes()
        with patch('cadence_guard.datetime.date', Monday), \
             redirect_stdout(io.StringIO()):
            promoted = cg.requeue_to_capacity(
                posts, max_d=1, now_fn=lambda: '2026-09-07T12:00:00Z')
        self.assertEqual(promoted, [])
        self.assertEqual(held.read_bytes(), before)

    def test_requeue_alias_source_is_never_promoted(self):
        """Auch der Fallback überspringt eine Quelle aus der Redirect-SSOT."""
        class FixedDateTime(dt.datetime):
            @classmethod
            def now(cls, tz=None):
                return cls(2026, 9, 7, 12, 0, tzinfo=dt.timezone.utc)

        live = self.post('live', draft=False)
        source = self.post('alias-source', draft=True)
        source_text = source.read_text()
        source.write_text(source_text.replace(
            'draft: true\n',
            'draft: true\ncadence_wait: true\n'
            'cadence_demoted: 2026-09-06T12:00:00Z\n'
            'cadence_grund: "test"\n'))
        accepted = self.post('fallback-ok', draft=True)
        accepted.write_text(accepted.read_text().replace(
            'draft: true\n',
            'draft: true\ncadence_wait: true\n'
            'cadence_demoted: 2026-09-06T12:00:00Z\n'
            'cadence_grund: "test"\n'))
        before = source.read_bytes()
        data = self.posts / 'data'
        data.mkdir()
        (data / 'weiterleitungen.yaml').write_text(
            'eintraege:\n  - von: "/posts/alias-source/"\n'
            '    nach: "/posts/fallback-ok/"\n'
            '    regel: "C"\n    grund: "test"\n',
            encoding='utf-8')
        (data / 'url_entfallen.yaml').write_text('eintraege: []\n', encoding='utf-8')

        with patch.object(pr.dt, 'datetime', FixedDateTime):
            published = pr.promote_requeue_to_min(
                posts_dir=self.posts, validator=lambda p: True)

        self.assertEqual(published, ['fallback-ok'])
        self.assertEqual(source.read_bytes(), before)
        self.assertIn('draft: false', accepted.read_text())
        self.assertIn('draft: false', live.read_text())

    def test_cadence_alias_source_is_never_promoted(self):
        """Die Primär-Wache blockiert Quellen vor dem Release-Schreiben."""
        import cadence_guard as cg
        slug = 'alias-source'
        source = self.post(slug, draft=True)
        original = source.read_bytes()
        text = source.read_text().replace(
            'draft: true\n',
            'draft: true\ncadence_wait: true\n'
            'cadence_demoted: 2026-09-06T12:00:00Z\n'
            'cadence_grund: "test"\n')
        source.write_text(text)
        data = self.posts / 'data'
        data.mkdir()
        (data / 'weiterleitungen.yaml').write_text(
            'eintraege:\n  - von: "/posts/alias-source/"\n'
            '    nach: "/posts/anderes-ziel/"\n'
            '    regel: "C"\n    grund: "test"\n',
            encoding='utf-8')
        (data / 'url_entfallen.yaml').write_text('eintraege: []\n', encoding='utf-8')
        posts = cg.load_posts(self.posts)
        with patch('cadence_guard.datetime.date', Monday):
            promoted = cg.requeue_to_capacity(
                posts, max_d=2, now_fn=lambda: '2026-09-07T12:00:00Z')
        self.assertEqual(promoted, [])
        self.assertEqual(source.read_bytes(), original.replace(
            b'draft: true\n',
            b'draft: true\ncadence_wait: true\n'
            b'cadence_demoted: 2026-09-06T12:00:00Z\n'
            b'cadence_grund: "test"\n'))

    def test_real_html_class_list_and_soft_404(self):
        class Response:
            status = 200
            url = pc.BASE + '/posts/a/'
            def __enter__(self): return self
            def __exit__(self, *args): pass
            def read(self): return b'<div class="post-content md-content">Article</div>'
        self.assertTrue(pc.public_article('a', opener=lambda *a, **k: Response()))
        Response.url = pc.BASE + '/'
        self.assertFalse(pc.public_article('a', opener=lambda *a, **k: Response()))

    def test_network_errors_fail_closed(self):
        self.post('a', draft=False)
        self.post('b', draft=False)
        with patch('urllib.request.urlopen', side_effect=OSError('offline')):
            result = pc.check(dt.date(2026, 9, 7), True, self.posts)
        self.assertFalse(result['ok'])
        self.assertTrue(result['errors'])

    def test_watchdog_following_day_one_live_is_failure(self):
        class Tuesday(Monday):
            @classmethod
            def today(cls): return cls(2026, 9, 8)
        with patch.object(watchdog.datetime, 'date', Tuesday), patch.object(watchdog, 'articles_on', return_value=(['a'], ['b'])), redirect_stdout(io.StringIO()):
            self.assertEqual(watchdog.main(), 1)


class DraftScopedHealerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.post = Path(self.tmp.name) / 'draft-post' / 'index.md'
        self.post.parent.mkdir(parents=True)
        self.post.write_text(
            '---\n'
            'title: "Test"\n'
            'description: "Testbeschreibung."\n'
            'date: 2026-09-09T06:00:00Z\n'
            'draft: true\n'
            'ai_generated: true\n'
            '---\n\n'
            'Das ist ein Testtext.\n',
            encoding='utf-8',
        )

    def test_spellcheck_scoped_include_drafts(self):
        self.assertEqual(spellcheck.load_articles([str(self.post)]), [])
        arts = spellcheck.load_articles([str(self.post)], include_drafts=True)
        self.assertEqual(len(arts), 1)
        self.assertEqual(arts[0]['path'], str(self.post))

    def test_grammar_scoped_include_drafts(self):
        self.assertEqual(grammar_check.load_articles([str(self.post)]), [])
        arts = grammar_check.load_articles([str(self.post)], include_drafts=True)
        self.assertEqual(len(arts), 1)
        self.assertEqual(arts[0]['path'], str(self.post))

    def test_profi_polish_include_drafts(self):
        self.assertIsNone(profi_polish.load_article(str(self.post)))
        article = profi_polish.load_article(str(self.post), include_drafts=True)
        self.assertIsNotNone(article)
        self.assertEqual(article['path'], str(self.post))

    def test_engine_snapshot_uses_final_source_truth(self):
        posts = [
            {'slug': 'a', 'date': dt.date(2026, 9, 9), 'draft': True, 'state': 'hold'},
            {'slug': 'b', 'date': dt.date(2026, 9, 9), 'draft': True, 'state': 'manual'},
        ]
        level, note = bot_status.engine_snapshot(posts, dt.date(2026, 9, 9), 2, 3)
        self.assertEqual(level, 'WARN')
        self.assertIn('0 Artikel live heute', note)
        self.assertIn('2 Entwurf', note)
        self.assertIn('unter LIVE-Mindestziel', note)


class R5HoldRecoveryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.posts = Path(self.tmp.name) / 'content' / 'posts'
        self.posts.mkdir(parents=True)

    def long_post(self, slug='2026-09-07-r5-hold', *, draft=True, hold=True):
        p = self.posts / slug / 'index.md'
        p.parent.mkdir(parents=True)
        extra = ''
        if hold:
            extra = ('cadence_demoted: 2026-09-06T12:00:00Z\n'
                     'cadence_grund: "publish-gate: Textverständnis-Gate nicht bestanden: R5-ABSATZ-HART"\n')
        p.write_text(
            '---\n'
            'title: "R5 Hold: Gasrechnung senken"\n'
            'description: "R5 Hold: Gasrechnung senken – Test für Absatz-Healing mit Keyword im ersten Absatz und H2."\n'
            'date: 2026-09-07T06:00:00Z\n'
            f'draft: {str(draft).lower()}\n'
            'keywords: ["Gasrechnung senken"]\n'
            # #1110/#1170: das harte Gate verlangt eine nicht-leere
            # Kurzantwort; ohne sie prüft dieser Test nicht mehr die
            # R5-Heilung, sondern die neue Frontmatter-Regel.
            'kurzantwort: "Gasrechnung senken: die wichtigsten Hebel im Überblick."\n'
            f'{extra}'
            '---\n\n'
            'Gasrechnung senken im Check: Der erste Satz hat genug Wörter. Der zweite Satz hat genug Wörter. '
            'Der dritte Satz hat genug Wörter. Der vierte Satz hat genug Wörter. '
            'Der fünfte Satz hat genug Wörter. Der sechste Satz hat genug Wörter. '
            'Der siebte Satz hat genug Wörter.\n\n'
            '## Gasrechnung senken – Details\n\n'
            'Weitere Infos zur Gasrechnung senken mit 0.5% Dichte und mehr Text damit die Dichte passt.\n',
            encoding='utf-8',
        )
        return p

    def test_r5_hold_wird_geheilt_und_nur_requeued(self):
        index = self.long_post()
        requeued, kept, errors = rqh.fix(posts_dir=self.posts)
        self.assertEqual([x[0] for x in requeued], ['2026-09-07-r5-hold'])
        self.assertEqual(kept, [])
        self.assertEqual(errors, [])
        text = index.read_text(encoding='utf-8')
        self.assertIn('draft: true', text)          # kein Direktpublish
        self.assertIn('cadence_wait: true', text)  # nächster Slot entscheidet
        self.assertIn('r5-hold aufgehoben', text)
        self.assertFalse(r5.hard_r5_findings(text, 'fixture'))
        self.assertGreaterEqual(text.count('\n\n'), 2)

    def test_publish_gate_heilt_r5_vor_der_harten_pruefung(self):
        # ISOLATION (C27, Nebenbefund zu #610): pg.main() läuft hier mit
        # DRY_RUN=False. Scheitert der Kandidat am Gate, schreibt main() am
        # Ende einen gate-Entscheid ins VERSIONIERTE data/audit/ – und zwar
        # mit diesem Fixture-Slug. Am 03.10.2026 stand genau diese Zeile im
        # Buch: {"module": "publish_gate", "action": "gate",
        # "input": {"candidates": ["2026-09-07-r5-live"]}}. Ein Artikel, den
        # es nie gab, galt damit als real am Gate verworfen.
        # Der Pfad feuert nicht in jedem Lauf (greift die R5-Heilung, bleibt
        # `gated` leer) – er ist deshalb LATENT, nicht harmlos: Die Sandbox
        # macht das Ergebnis unabhängig vom Heil-Zufall.
        from repo_isolation import beweis_ledger_unangetastet
        slug = '2026-09-07-r5-live'
        index = self.long_post(slug, draft=False, hold=False)
        old = (pg.POSTS_DIR, pg.DRY_RUN, pg.STRICT)
        with beweis_ledger_unangetastet('publish_gate'):
            try:
                pg.POSTS_DIR = str(self.posts)
                pg.DRY_RUN = False
                pg.STRICT = True
                with patch.object(pg, 'todays_live_candidates', return_value=[slug]), \
                     patch.object(pg, 'check_length_failures', return_value=(set(), None)), \
                     patch.object(pg, 'seo_audit_failures', return_value=(set(), None)), \
                     patch.object(pg, 'faktenfrische_failures', return_value=({}, None, False)), \
                     patch.object(pg, 'affiliate_profi_failures', return_value=({}, None)), \
                     patch.object(pg, 'affiliate_integrity_failures', return_value=({}, None, False)), \
                     patch.object(pg, 'affiliate_intent_failures', return_value=({}, None, False)), \
                     patch.object(pg, 'offenlegung_failures', return_value=({}, None, False)), \
                     patch.object(pg, 'title_integrity_failures', return_value=set()), \
                     patch.object(pg, 'readability_failures', return_value=({}, None)), \
                     patch.object(pg, 'textverstaendnis_failures', return_value=({}, None)), \
                     patch.object(pg, 'keyword_failures', return_value=({}, None)), \
                     patch.object(pg, 'quellen_failures', return_value=({}, None)), \
                     patch.object(pg, 'keyword_self_heal_candidates', return_value=0):
                    # Das Quellen-Gate (#1222, 14.11.2026) ist wie jedes andere
                    # Gate hier stillgelegt: Dieser Test prüft allein, dass die
                    # R5-Heilung VOR der harten Prüfung greift. Das Quellen-Gate
                    # selbst prüft `test_publish_gate_quellen.py`.
                    self.assertEqual(pg.main(), 0)
            finally:
                pg.POSTS_DIR, pg.DRY_RUN, pg.STRICT = old
        text = index.read_text(encoding='utf-8')
        self.assertIn('draft: false', text)
        self.assertFalse(r5.hard_r5_findings(text, 'fixture'))
        self.assertGreaterEqual(text.count('\n\n'), 2)

    def test_acceptance_preheal_arbeitet_vor_dry_run_gate(self):
        index = self.long_post('2026-09-07-r5-reserve', draft=False, hold=False)
        changes = pr.preheal_candidate(index)
        self.assertEqual(changes, ['R5-ABSATZ-HART: 1 Absatz-Split(s)'])
        self.assertFalse(r5.hard_r5_findings(index.read_text(encoding='utf-8'), 'fixture'))


class QuoteRefillAfterGateLossTests(unittest.TestCase):
    """Issue #287: Gate-Verwurf darf das Tagesmindestziel nicht ungefüllt lassen."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.posts = Path(self.tmp.name) / 'content' / 'posts'
        self.posts.mkdir(parents=True)

    def _post(self, slug, *, draft=True, reserve=False, wait=False,
              day='2026-09-14'):
        p = self.posts / slug / 'index.md'
        p.parent.mkdir(parents=True, exist_ok=True)
        extra = ''
        if reserve:
            extra += 'reserve: true\n'
        if wait:
            extra += ('cadence_wait: true\n'
                      'cadence_demoted: 2026-09-13T12:00:00Z\n'
                      'cadence_grund: "test"\n')
        p.write_text(
            f'---\ntitle: "T"\ndate: {day}T12:00:00Z\n'
            f'draft: {str(draft).lower()}\n{extra}---\nBody\n',
            encoding='utf-8',
        )
        return p

    def test_refill_to_min_fills_after_single_live(self):
        """1 LIVE + Reserve → genau 1 Nachschub bis Minimum 2 (Mo 14.09.)."""
        class Monday(dt.date):
            @classmethod
            def today(cls):
                return cls(2026, 9, 14)

        class MondayDT(dt.datetime):
            @classmethod
            def now(cls, tz=None):
                return cls(2026, 9, 14, 15, 0, tzinfo=dt.timezone.utc)

        self._post('live-only', draft=False)
        self._post('reserve-a', draft=True, reserve=True)
        self._post('reserve-b', draft=True, reserve=True)
        rejected = self._post('reserve-bad', draft=True, reserve=True)
        before_bad = rejected.read_bytes()

        with patch.object(pr.dt, 'date', Monday), \
             patch.object(pr.dt, 'datetime', MondayDT), \
             patch('cadence_guard.now_utc_iso',
                   lambda: '2026-09-14T15:00:00Z'), \
             patch('reserve_pool.now_utc_iso',
                   lambda: '2026-09-14T15:00:00Z'), \
             patch('reserve_pool.datetime.date', Monday):
            published = pr.refill_to_min(
                posts_dir=self.posts,
                validator=lambda p: p.parent.name != 'reserve-bad',
                finalize=False,
            )

        self.assertEqual(len(published), 1)
        self.assertIn(published[0], ('reserve-a', 'reserve-b'))
        self.assertEqual(rejected.read_bytes(), before_bad)
        live = list(self.posts.glob('*/index.md'))
        live_count = sum(
            1 for p in live
            if 'draft: false' in p.read_text(encoding='utf-8')
            and '2026-09-14' in p.read_text(encoding='utf-8')
        )
        self.assertGreaterEqual(live_count, 2)

    def test_refill_offday_is_noop(self):
        class Tuesday(dt.date):
            @classmethod
            def today(cls):
                return cls(2026, 9, 15)

        class TuesdayDT(dt.datetime):
            @classmethod
            def now(cls, tz=None):
                return cls(2026, 9, 15, 12, 0, tzinfo=dt.timezone.utc)

        r = self._post('reserve-x', draft=True, reserve=True, day='2026-09-15')
        before = r.read_bytes()
        with patch.object(pr.dt, 'date', Tuesday), \
             patch.object(pr.dt, 'datetime', TuesdayDT), \
             patch('reserve_pool.datetime.date', Tuesday):
            self.assertEqual(
                pr.refill_to_min(posts_dir=self.posts,
                                validator=lambda p: True,
                                finalize=False),
                [],
            )
        self.assertEqual(r.read_bytes(), before)

    def test_selftest_exit_zero(self):
        self.assertEqual(pr.run_selftest(), 0)

    def test_deploy_workflow_wires_refill_after_publish_gate(self):
        """Deploy muss nach publish_gate die Quote nachfüllen (#287)."""
        root = Path(__file__).resolve().parents[2]
        yml = (root / '.github' / 'workflows' / 'deploy.yml').read_text(
            encoding='utf-8')
        gate_pos = yml.find('python3 scripts/publish_gate.py')
        refill_pos = yml.find('publication_release.py --refill-only')
        self.assertGreater(gate_pos, 0, 'publish_gate-Schritt fehlt im Deploy')
        self.assertGreater(refill_pos, gate_pos,
                           'Quote-Nachfüllung muss NACH publish_gate stehen')


class ReserveCertFreshnessTests(unittest.TestCase):
    """Issue #295: Zertifikat darf keine LIVE-Slugs als ready zählen."""

    def test_evaluate_recounts_ready_from_candidates(self):
        import reserve_gate as rg
        with tempfile.TemporaryDirectory() as tmp, \
                patch.dict(os.environ, {"RESERVE_TARGET": "6"}):
            cert = Path(tmp) / 'reserve-readiness.json'
            posts = Path(tmp) / 'content' / 'posts'
            rows = []
            # A whole, syntactically valid certificate can still be stale:
            # six READY flags, but two sources have already gone LIVE.
            for slug in ('a', 'b', 'c', 'd', 'live-e', 'live-f'):
                index = posts / slug / 'index.md'
                index.parent.mkdir(parents=True)
                draft = 'false' if slug.startswith('live-') else 'true'
                raw = f'---\ndraft: {draft}\nreserve: true\n---\nText.\n'.encode()
                index.write_bytes(raw)
                rows.append({'slug': slug, 'ready': True,
                             'sha256': hashlib.sha256(raw).hexdigest()})
            cert.write_text(json.dumps({
                'target': 6, 'ready': 6, 'candidates': rows,
            }), encoding='utf-8')
            ready, target, candidates = rg.evaluate(cert, posts)
            self.assertEqual((ready, target), (4, 6))
            self.assertEqual(len(candidates), 6)
            self.assertTrue(all(not row['ready'] for row in candidates[-2:]))
            self.assertTrue(all('draft' in row['reason'] for row in candidates[-2:]))

    def test_prune_drops_empty_rows(self):
        import reserve_readiness as rr
        rows = [{'slug': 'a', 'ready': True}, {'slug': '', 'ready': True}, {}]
        cleaned = rr.prune_stale_rows(rows)
        self.assertEqual(cleaned, [{'slug': 'a', 'ready': True}])


class TwinSchutzTests(unittest.TestCase):
    """Same-Day-Twin-Heilung darf nie etablierte/geteilte URLs draften.

    Regressionsschutz für den Premium-Fix vom 25.09.2026 („404 nach
    Twin-Heilung“): heal_twin() setzte jeden jüngeren Zweitling auf
    draft:true – auch Live-Artikel, deren URL längst geteilt war. Jeder
    Auto-Draft eines etablierten Artikels ist ein 404 für echte Leser.
    """

    def test_geburtstag_ungeteilt_darf_heilen(self):
        heute = dt.date.today().isoformat()
        grund = twin.twin_schutz_grund(
            "content/posts/2026-09-25-frisch/index.md",
            heute + "T08:00:00Z", geteilt=set())
        self.assertEqual(grund, "")

    def test_etablierter_zweitling_ist_geschuetzt(self):
        alt = (dt.date.today() - dt.timedelta(days=5)).isoformat()
        grund = twin.twin_schutz_grund(
            "content/posts/2026-09-20-etabliert/index.md",
            alt + "T08:00:00Z", geteilt=set())
        self.assertIn("etabliert", grund)

    def test_geteilter_zweitling_ist_geschuetzt_auch_am_geburtstag(self):
        heute = dt.date.today().isoformat()
        grund = twin.twin_schutz_grund(
            "content/posts/2026-09-25-geteilt/index.md",
            heute + "T08:00:00Z", geteilt={"2026-09-25-geteilt"})
        self.assertIn("geteilt", grund)

    def test_zweitling_ohne_datum_ist_geschuetzt(self):
        grund = twin.twin_schutz_grund(
            "content/posts/2026-09-20-ohne-datum/index.md", "", geteilt=set())
        self.assertNotEqual(grund, "")


if __name__ == '__main__':
    unittest.main()


class NachschubOhneNachweisTests(unittest.TestCase):
    """WF-54C4 #610: „Rückläufer“ braucht einen LIVE-Beweis – sonst Material.

    Der Vorfall: Ein Reserve-Artikel wurde 21:27 als Tageskandidat geführt,
    um 22:20 KI-geheilt, um 22:41 vom späten Gate auf `draft: true`
    zurückgestuft – und in der Nacht vom Janitor als „Rückläufer“ vernichtet,
    obwohl er nie öffentlich war. Der Tag fiel auf 1/2, und der Vorrat verlor
    das Material, das den nächsten Tag hätte tragen können.
    """

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.posts = self.root / 'content' / 'posts'
        self.posts.mkdir(parents=True)
        self.history = self.root / 'data' / 'reserve-history.jsonl'

    def _post(self, slug, *, draft=True, titel=None, day='2026-10-05',
              extra=''):
        p = self.posts / slug / 'index.md'
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(
            f'---\ntitle: "{titel or slug}"\ndate: {day}T12:00:00Z\n'
            f'draft: {str(draft).lower()}\n{extra}---\nBody\n',
            encoding='utf-8')
        return p

    def test_live_zwilling_ueber_slug_rumpf(self):
        self._post('2026-09-10-energie-update', draft=False)
        self._post('2026-10-05-energie-update')
        self.assertEqual(
            rp.live_zwilling('2026-10-05-energie-update', self.posts),
            '2026-09-10-energie-update')

    def test_live_zwilling_ueber_titel(self):
        self._post('2026-09-10-energie-update', draft=False,
                   titel='Energie-Update: Was sich jetzt ändert')
        self._post('2026-10-05-energie-update-nachgeschoben',
                   titel='Energie-Update: Was sich jetzt ändert')
        self.assertEqual(
            rp.live_zwilling('2026-10-05-energie-update-nachgeschoben',
                             self.posts),
            '2026-09-10-energie-update')

    def test_ohne_live_zwilling_kein_nachweis(self):
        self._post('2026-10-05-energie-update', draft=False,
                   titel='Ein ganz anderes Thema')
        self._post('2026-10-05-nachschub')
        self.assertIsNone(rp.live_zwilling('2026-10-05-nachschub', self.posts))

    def test_custody_trennt_verdacht_von_beweis(self):
        import reserve_custody as rc
        self._post('2026-09-21-ruecklaeufer', titel='Rückläufer',
                   extra='reserve_published: 2026-09-21\n')
        self._post('2026-09-20-ruecklaeufer-live', draft=False,
                   titel='Rückläufer')
        ohne = self._post('2026-09-21-ohne-nachweis', titel='Ohne Nachweis',
                          extra='reserve_published: 2026-09-21\n')
        lage = rc.bestandsaufnahme(self.posts, pfad=self.root / 'custody.json')
        self.assertEqual([e['slug'] for e in lage['ruecklaeufer']],
                         ['2026-09-21-ruecklaeufer'])
        self.assertEqual(
            [e['slug'] for e in lage['ruecklaeufer_ohne_nachweis']],
            ['2026-09-21-ohne-nachweis'])
        # Die Sichtung darf den Text nicht angefasst haben.
        self.assertIn('reserve_published', ohne.read_text(encoding='utf-8'))

    def test_zurueck_in_den_pool_macht_material_und_protokolliert(self):
        p = self._post('2026-10-05-nachschub',
                       extra='reserve_published: 2026-10-05\n'
                             'cadence_wait: true\n'
                             'cadence_demoted: 2026-10-05T22:41:00Z\n'
                             'cadence_grund: "publish-gate: Lesbarkeits-Gate"\n')
        with patch('reserve_pool.now_utc_iso',
                   lambda: '2026-10-07T12:00:00Z'):
            ok, meldung = rp.zurueck_in_den_pool(
                p, 'Janitor #610: kein LIVE-Nachweis',
                posts_dir=self.posts, history_path=self.history)
        self.assertTrue(ok, meldung)
        text = p.read_text(encoding='utf-8')
        self.assertNotIn('reserve_published', text)
        self.assertIn('reserve: true', text)
        self.assertIn('draft: true', text)
        self.assertNotIn('cadence_grund', text)
        zeile = json.loads(self.history.read_text(encoding='utf-8').strip())
        self.assertEqual(zeile['slug'], '2026-10-05-nachschub')
        self.assertEqual(zeile['ts'], '2026-10-07T12:00:00Z')
        self.assertIn('kein LIVE-Nachweis', zeile['grund'])

    def test_zurueck_in_den_pool_verweigert_echten_ruecklaeufer(self):
        self._post('2026-09-10-energie-update', draft=False)
        p = self._post('2026-10-05-energie-update',
                       extra='reserve_published: 2026-09-10\n')
        before = p.read_bytes()
        ok, meldung = rp.zurueck_in_den_pool(
            p, 'Test', posts_dir=self.posts, history_path=self.history)
        self.assertFalse(ok)
        self.assertIn('LIVE-Zwilling', meldung)
        self.assertEqual(p.read_bytes(), before)
        self.assertFalse(self.history.exists())

    def test_rescue_in_release_holt_verworfenen_nachschub(self):
        p = self._post('2026-10-05-nachschub',
                       extra='reserve_published: 2026-10-05\n')
        with patch('reserve_pool.now_utc_iso',
                   lambda: '2026-10-07T12:00:00Z'), \
             redirect_stdout(io.StringIO()) as aus:
            gerettet = pr.sichere_verworfene_nachschuebe(
                self.posts, history_path=self.history)
        self.assertEqual(gerettet, ['2026-10-05-nachschub'])
        self.assertIn('♻️', aus.getvalue())
        self.assertIn('reserve: true', p.read_text(encoding='utf-8'))

    def test_rescue_laesst_belegten_ruecklaeufer_liegen(self):
        self._post('2026-09-10-energie-update', draft=False)
        p = self._post('2026-10-05-energie-update',
                       extra='reserve_published: 2026-09-10\n')
        before = p.read_bytes()
        with redirect_stdout(io.StringIO()):
            gerettet = pr.sichere_verworfene_nachschuebe(
                self.posts, history_path=self.history)
        self.assertEqual(gerettet, [])
        self.assertEqual(p.read_bytes(), before)


class KonvergenzTests(unittest.TestCase):
    """WF-54C4 #610: Die Endabnahme endet nie unter dem Mindestziel, solange
    Material da ist – aber immer begrenzt (keine Endlosschleife)."""

    WED = dt.date(2026, 10, 7)    # Mittwoch = Publikationstag
    TUE = dt.date(2026, 10, 6)    # Dienstag = Ruhetag

    def _run(self, refill_folge, rescue_folge, live_folge, tag=None,
             runden=3):
        """live_folge: LIVE-Zahl in Aufruf-Reihenfolge – erst die Vorprüfung,
        dann nach jeder Runde."""
        tag = tag or self.WED
        with patch.object(pr, 'refill_to_min',
                          side_effect=refill_folge) as refill, \
             patch.object(pr, 'sichere_verworfene_nachschuebe',
                          side_effect=rescue_folge) as rescue, \
             patch.object(pr, 'live_count_today',
                          side_effect=[(n, 2, tag) for n in live_folge]) as live, \
             redirect_stdout(io.StringIO()) as aus:
            published = pr.refill_until_min(object(), runden=runden)
        return published, refill, rescue, live, aus.getvalue()

    def test_naechste_runde_greift_den_naechsten_kandidaten(self):
        # Runde 1 schiebt 'a' nach – das späte Gate stuft ihn zurück, der Tag
        # steht weiter bei 1/2. Genau hier hatte die Endabnahme am 05.10.2026
        # keinen zweiten Griff mehr.
        published, refill, _, _, aus = self._run(
            [['a'], ['b']], [[], []], [1, 1, 2])
        self.assertEqual(published, ['a', 'b'])
        self.assertEqual(refill.call_count, 2)
        self.assertIn('↻', aus)

    def test_ohne_fortschritt_wird_das_defizit_ehrlich_gemeldet(self):
        published, refill, _, _, aus = self._run(
            [[]], [[]], [0, 0])
        self.assertEqual(published, [])
        self.assertEqual(refill.call_count, 1)
        self.assertIn('kein Fortschritt', aus)
        self.assertIn('ehrliches Defizit', aus)

    def test_rettung_zaehlt_als_fortschritt(self):
        published, refill, rescue, _, _ = self._run(
            [[], ['c']], [['x'], []], [1, 1, 2])
        self.assertEqual(published, ['c'])
        self.assertEqual(rescue.call_count, 2)

    def test_runden_sind_begrenzt(self):
        published, refill, _, _, _ = self._run(
            [['a'], ['b'], ['c'], ['d']], [[], [], [], []], [1, 1, 1, 1],
            runden=3)
        self.assertEqual(published, ['a', 'b', 'c'])
        self.assertEqual(refill.call_count, 3)

    def test_offday_ist_kein_konvergenzfall(self):
        published, refill, _, _, _ = self._run([['a']], [[]], [1],
                                               tag=self.TUE)
        self.assertEqual(published, [])
        self.assertEqual(refill.call_count, 0)


class BelegJeTagTests(unittest.TestCase):
    """WF-54C4 #610: Ein Beleg gehört seinem Tag – nie still schließen."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.root)

    def test_beleg_schreibt_tagesdatei_und_historie(self):
        import publication_incident as pi
        history = self.root / 'data' / 'historie.jsonl'
        ergebnis = {'day': '2026-10-05', 'mode': 'public', 'minimum': 2,
                    'maximum': 3,
                    'source': ['2026-10-02-preiswert-surfen'],
                    'delivered': ['2026-10-02-preiswert-surfen'],
                    'errors': [], 'ok': False}
        with patch.object(pc, 'HISTORY', history):
            pfad, tagespfad = pc.beleg_schreiben(ergebnis, 'tmp/beleg.json')
        self.assertTrue(pfad.exists() and tagespfad.exists())
        self.assertEqual(tagespfad.name, 'beleg-2026-10-05.json')
        # WF-7C1F #611/C28: Jeder Beleg trägt seine Klasse – auch wenn der
        # Aufrufer sie nicht mitgibt, wird sie nachgerechnet.
        self.assertEqual(json.loads(pfad.read_text(encoding='utf-8')),
                         dict(ergebnis, klasse='quelle_unter'))
        zeile = json.loads(history.read_text(encoding='utf-8').strip())
        self.assertEqual(zeile['day'], '2026-10-05')
        self.assertEqual(zeile['delivered'], 1)
        self.assertEqual(zeile['source'], 1)
        self.assertFalse(zeile['ok'])
        self.assertTrue(pc.HISTORY.name.endswith('.jsonl'))

    def test_fremder_tag_wird_quittiert_nicht_behauptet(self):
        import publication_incident as pi
        urteil, text = pi.abschluss_entscheidung(
            '2026-10-05', {'day': '2026-10-07'}, receipt_ok=True,
            zahlen={'minimum': 2, 'source': 1, 'delivered': 1})
        self.assertEqual(urteil, 'quittung')
        self.assertIn('2026-10-05', text)
        self.assertIn('2026-10-07', text)
        self.assertIn('verbucht, nicht behoben', text)

    def test_altes_issue_610_traegt_seinen_tag(self):
        import publication_incident as pi
        body = (pi.MARKER + '\n- **Source LIVE:** 1/2\n'
                '```json\n{"day": "2026-10-05", "minimum": 2, "source": [],'
                ' "delivered": []}\n```\n')
        self.assertEqual(pi.tag_aus_body(body), '2026-10-05')
        self.assertEqual(pi.zahlen_aus_body(body),
                         {'minimum': 2, 'source': 0, 'delivered': 0})

    def test_ohne_beleg_kein_abschluss(self):
        import publication_incident as pi
        self.assertEqual(
            pi.abschluss_entscheidung('2026-10-05', {}, receipt_ok=True)[0],
            'offen')
        self.assertEqual(
            pi.abschluss_entscheidung('2026-10-05', {'day': '2026-10-07'},
                                      receipt_ok=False)[0],
            'offen')

    def test_incident_selftest_laeuft_unter_fremder_uhr(self):
        import publication_incident as pi
        self.assertEqual(pi.run_selftest(), 0)

    def test_workflow_laedt_den_tagesbeleg_mit_hoch(self):
        yml = (Path(__file__).resolve().parents[2] / '.github' / 'workflows' /
               'publication-delivery.yml').read_text(encoding='utf-8')
        self.assertIn('tmp/publication-receipt*.json', yml,
                      'Der tagesgenaue Beleg muss als Artefakt erhalten bleiben')

    def test_janitor_holt_nachschub_ohne_nachweis_zurueck(self):
        """Der Janitor rettet, statt zu löschen – und protokolliert den Beweis."""
        import reserve_janitor as rj
        posts = self.root / 'content' / 'posts'
        (posts / '2026-09-30-nachschub').mkdir(parents=True)
        index = posts / '2026-09-30-nachschub' / 'index.md'
        index.write_text(
            '---\ntitle: "Nachschub"\ndate: 2026-09-30T12:00:00Z\n'
            'draft: true\nreserve_published: 2026-09-30\n'
            'cadence_grund: "publish-gate: Lesbarkeits-Gate"\n---\n'
            + ('Wort ' * 400), encoding='utf-8')
        heute = dt.date(2026, 10, 7)
        with patch.object(rj, 'post_index',
                          lambda p, s: p / s / 'index.md'):
            erst = rj.purge(self.root, dry_run=False, today=heute,
                            run_key='run:1')
        self.assertNotIn('2026-09-30-nachschub', erst['deleted_slugs'])
        self.assertIn('2026-09-30-nachschub', erst['wiederhergestellt'])
        self.assertIn('reserve: true', index.read_text(encoding='utf-8'))
        self.assertTrue((self.root / 'data' / 'reserve-history.jsonl').exists(),
                        'Die Rettung muss im Gedächtnis stehen')


class KlassenRoutingTests(unittest.TestCase):
    """WF-7C1F #611: Die Klasse geht dem Kanal vor.

    Am 05./06.10.2026 lief der öffentliche Nachweis zweimal rot, weil die
    Quelle den gemessenen Montag nur mit 1/2 LIVE trug – die Auslieferung war
    vollständig (`delivered == source`, keine Fehler). Der rote Lauf nannte
    keine Ursache, also legte das zentrale Fehler-Alerting das generische
    Wartungs-Issue #611 mit API-Key-Runbook an. Diese Klasse trennt die zwei
    Wahrheiten: Bestand (Quelle trägt den Tag) und Auslieferung (öffentlich
    erreichbar).
    """

    # Der eingefrorene Beleg aus dem P1-Issue (#610, Body vom 06.10.2026):
    # Source LIVE 1/2 am Montag – die öffentliche Auslieferung war vollständig.
    FEHLTAG = {
        'day': '2026-10-05', 'mode': 'public', 'minimum': 2, 'maximum': 3,
        'source': ['2026-10-02-preiswert-surfen-so-findest-du-den-optimalen-dsl-anschluss'],
        'delivered': ['2026-10-02-preiswert-surfen-so-findest-du-den-optimalen-dsl-anschluss'],
        'errors': [], 'ok': False}

    def test_bestandsband_entscheidet_den_besitzer(self):
        faelle = (
            (self.FEHLTAG, pc.KLASSE_QUELLE_UNTER),
            ({**self.FEHLTAG, 'source': [], 'delivered': []},
             pc.KLASSE_QUELLE_UNTER),
            ({**self.FEHLTAG, 'source': ['a', 'b', 'c', 'd'],
              'delivered': ['a', 'b', 'c', 'd']}, pc.KLASSE_QUELLE_UEBER),
            ({**self.FEHLTAG, 'source': ['a', 'b'], 'delivered': ['a']},
             pc.KLASSE_AUSLIEFERUNG),
            ({**self.FEHLTAG, 'source': ['a', 'b'], 'delivered': ['a', 'b'],
              'errors': ['sitemap: timeout']}, pc.KLASSE_AUSLIEFERUNG),
            ({**self.FEHLTAG, 'source': ['a', 'b'], 'delivered': ['a', 'b'],
              'ok': True}, pc.KLASSE_OK),
        )
        for ergebnis, erwartet in faelle:
            with self.subTest(erwartet=erwartet, source=len(ergebnis['source'])):
                self.assertEqual(pc.klasse(ergebnis), erwartet)

    def test_kein_unbekannter_beleg_wird_still(self):
        for kaputt in ({}, None, [], {'ok': False},
                       {'ok': False, 'source': ['a'], 'minimum': None,
                        'maximum': 3}):
            with self.subTest(beleg=kaputt):
                self.assertEqual(pc.klasse(kaputt), pc.KLASSE_UNBEKANNT)
        # Fail-closed: Unbekannt ist niemals „ok“ und niemals still.
        self.assertNotEqual(pc.KLASSE_UNBEKANNT, pc.KLASSE_OK)
        self.assertIn('unbekannt', pc.besitzer(pc.KLASSE_UNBEKANNT).lower())

    def test_kein_roter_tag_wird_gruen(self):
        """Die Klasse ist additiv – sie darf `ok` nie ersetzen."""
        self.assertFalse(self.FEHLTAG['ok'])
        self.assertNotEqual(pc.klasse(self.FEHLTAG), pc.KLASSE_OK)
        self.assertEqual(pc.klasse(dict(self.FEHLTAG, ok=True)), pc.KLASSE_OK)

    def test_check_traegt_die_klasse_und_sie_passt_zum_beleg(self):
        with tempfile.TemporaryDirectory() as tmp:
            posts = Path(tmp)
            (posts / 'a').mkdir()
            (posts / 'a' / 'index.md').write_text(
                '---\ntitle: A\ndate: 2026-10-05T06:00:00Z\ndraft: false\n---\n',
                encoding='utf-8')
            ergebnis = pc.check(dt.date(2026, 10, 5), posts_dir=posts)
        self.assertFalse(ergebnis['ok'])
        self.assertEqual(ergebnis['klasse'], pc.KLASSE_QUELLE_UNTER)
        self.assertIn(ergebnis['klasse'], pc.KLASSEN)

    def test_beleg_und_historie_tragen_die_klasse(self):
        self.addCleanup(os.chdir, os.getcwd())
        with tempfile.TemporaryDirectory() as tmp:
            os.chdir(tmp)
            history = Path(tmp) / 'data' / 'historie.jsonl'
            ergebnis = dict(self.FEHLTAG, klasse=pc.KLASSE_QUELLE_UNTER)
            with patch.object(pc, 'HISTORY', history):
                pfad, _ = pc.beleg_schreiben(ergebnis, 'tmp/beleg.json')
            self.assertIn('quelle_unter',
                          json.loads(pfad.read_text(encoding='utf-8'))['klasse'])
            zeile = json.loads(history.read_text(encoding='utf-8').strip())
            self.assertEqual(zeile['klasse'], 'quelle_unter')
            self.assertEqual(zeile['day'], '2026-10-05')
            # Ein alter Aufrufer ohne Klassenfeld fabriziert keine Lücke:
            # beleg_schreiben rechnet die Klasse selbst nach.
            with patch.object(pc, 'HISTORY', history):
                pc.beleg_schreiben(dict(self.FEHLTAG), 'tmp/beleg.json')
            zeile2 = json.loads(
                history.read_text(encoding='utf-8').strip().splitlines()[-1])
            self.assertEqual(zeile2['klasse'], 'quelle_unter')

    def test_cli_klasse_ist_fail_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            fehlt = os.path.join(tmp, 'kein-beleg.json')
            with patch.object(sys, 'argv',
                              ['publication_check.py', '--klasse',
                               '--report', fehlt]):
                aus = io.StringIO()
                with redirect_stdout(aus):
                    rc = pc.main()
            self.assertEqual(rc, 2, 'Ohne Beleg bleibt der Aufruf laut (Exit 2)')
            self.assertEqual(aus.getvalue().strip(), 'unbekannt')

            beleg = os.path.join(tmp, 'beleg.json')
            Path(beleg).write_text(json.dumps(self.FEHLTAG), encoding='utf-8')
            with patch.object(sys, 'argv',
                              ['publication_check.py', '--klasse',
                               '--report', beleg]):
                aus = io.StringIO()
                with redirect_stdout(aus):
                    rc = pc.main()
            self.assertEqual(rc, 0)
            self.assertEqual(aus.getvalue().strip(), 'quelle_unter')


if __name__ == '__main__':
    unittest.main()
