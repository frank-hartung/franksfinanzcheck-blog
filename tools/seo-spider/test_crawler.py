import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).parent))
from crawler import (PageParser, bot_challenge_reason, cloudflare_email, crawl, csv_text,
                     fetch, infrastructure_path, normalize_url, parse_sitemap, public_host)
from compare import compare_pages


def response(url, body='', status=200, content_type='text/html', final_url=None, headers=None):
    return {'status': status, 'body': body, 'content_type': content_type, 'final_url': final_url or url,
            'bytes': len(body), 'truncated': False, 'elapsed_ms': 3, 'x_robots': '', 'headers': headers or {}}


class CrawlerTests(unittest.TestCase):
    def test_normalize_strips_fragments_trackers_and_rejects_unsafe_urls(self):
        self.assertEqual(normalize_url('HTTPS://Example.com/a?utm_source=x&id=3#x'), 'https://example.com/a?id=3')
        self.assertIsNone(normalize_url('javascript:alert(1)'))
        self.assertIsNone(normalize_url('https://user:pass@example.com/'))
        self.assertIsNone(normalize_url('https://example.com:invalid/'))
        self.assertEqual(normalize_url('https://[2606:4700:4700::1111]/'), 'https://[2606:4700:4700::1111]/')

    def test_local_address_is_not_public(self):
        self.assertFalse(public_host('http://127.0.0.1/'))
        self.assertFalse(public_host('http://[::1]/'))

    def test_parser_extracts_onpage_social_image_heading_and_schema_fields(self):
        parser = PageParser()
        parser.feed('''<!doctype html><html lang="de"><head><title> Hallo   Welt </title>
          <meta name="description" content="Kurz"><meta name="robots" content="noindex">
          <meta name="viewport" content="width=device-width"><meta property="og:title" content="OG">
          <meta property="og:description" content="Social"><meta name="twitter:card" content="summary">
          <link rel="canonical" href="/x"><link rel="alternate" hreflang="de" href="/x"></head>
          <body><h1>Erste <b>Seite</b></h1><h2>Kapitel</h2><h4>Sprung</h4>
          <a href="/intern" rel="nofollow">Weiter</a><img src="/bild.jpg"><img src="/deko.png" alt="">
          <script type="application/ld+json">{"@type":"Article"}</script><p>Guter sichtbarer Seitentext</p></body></html>''')
        data = parser.result()
        self.assertEqual(data['title'], 'Hallo Welt')
        self.assertEqual(data['description'], 'Kurz')
        self.assertEqual(data['h1'], ['Erste Seite'])
        self.assertEqual(data['h2'], ['Kapitel'])
        self.assertEqual(data['canonical'], ['/x'])
        self.assertEqual(data['links'], [{'href':'/intern','rel':'nofollow','anchor':'Weiter'}])
        self.assertEqual(data['images_missing_alt'], 1)
        self.assertEqual(data['images_empty_alt'], 1)
        self.assertEqual(data['schema_types'], ['Article'])
        self.assertEqual(data['lang'], 'de')
        self.assertTrue(data['viewport'] and data['doctype'])
        self.assertEqual(data['hreflang'], [{'lang':'de','href':'/x'}])

    def test_sitemap_only_same_host_urls(self):
        sitemap = '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>https://example.com/a</loc></url><url><loc>https://other.example/b</loc></url></urlset>'
        self.assertEqual(parse_sitemap(sitemap, 'example.com'), ['https://example.com/a'])

    def test_sitemap_excludes_image_locations_and_unrelated_extensions(self):
        sitemap = '''<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"
            xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">
          <url><loc>https://example.com/article/</loc>
            <image:image><image:loc>https://example.com/cover.jpg</image:loc></image:image>
          </url><image:loc>https://example.com/other.jpg</image:loc></urlset>'''
        self.assertEqual(parse_sitemap(sitemap, 'example.com'), ['https://example.com/article/'])
        index = '''<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"
            xmlns:x="https://example.com/extension"><sitemap><loc>https://example.com/part.xml</loc>
            <x:loc>https://example.com/asset.xml</x:loc></sitemap></sitemapindex>'''
        self.assertEqual(parse_sitemap(index, 'example.com'), ['https://example.com/part.xml'])
        self.assertEqual(parse_sitemap('<urlset xmlns="https://example.com/other"><url><loc>https://example.com/x</loc></url></urlset>', 'example.com'), [])

    @patch('crawler.public_host', return_value=True)
    @patch('crawler.time.sleep')
    def test_crawl_discovers_pages_respects_nofollow_and_marks_broken_links(self, _sleep, _public):
        html = '<!doctype html><html lang="de"><head><title>Start</title><meta name="description" content="' + ('guter Text ' * 12) + '"><meta name="viewport" content="width=device-width"><link rel="canonical" href="/"><meta property="og:title" content="Start"><meta property="og:description" content="Beschreibung"><meta name="twitter:card" content="summary"></head><body><h1>Start</h1><a href="/missing">Missing</a><a href="/ok" rel="nofollow">No follow</a></body></html>'
        def fake_fetch(_opener, url, _timeout=12, **_kwargs):
            if url.endswith('/robots.txt'): return response(url, 'User-agent: *\nAllow: /', content_type='text/plain')
            if url.endswith('/missing'): return response(url, '<title>Missing</title>', 404)
            return response(url, html)
        with patch('crawler.fetch', side_effect=fake_fetch):
            result = crawl('https://example.com/', max_pages=10, delay=0.2)
        by_url = {row['url']: row for row in result['pages']}
        self.assertIn('https://example.com/missing', by_url)
        self.assertNotIn('https://example.com/ok', by_url)
        self.assertEqual(by_url['https://example.com/missing']['status'], 404)
        self.assertIn('Broken internal link', by_url['https://example.com/']['issues'])
        self.assertEqual(by_url['https://example.com/']['outlinks'], 2)
        links = {edge['target']: edge for edge in result['links']}
        self.assertEqual(links['https://example.com/missing']['status'], 404)
        self.assertEqual(links['https://example.com/missing']['final_url'], 'https://example.com/missing')
        self.assertEqual(links['https://example.com/ok']['status'], 'NOT_CHECKED')

    @patch('crawler.public_host', return_value=True)
    @patch('crawler.time.sleep')
    def test_internal_link_status_keeps_robots_and_success_separate(self, _sleep, _public):
        def fake_fetch(_opener, url, _timeout=12, **_kwargs):
            if url.endswith('/robots.txt'):
                return response(url, 'User-agent: *\nDisallow: /blocked', content_type='text/plain')
            if url.endswith('/good'):
                return response(url, '<html><body id="ziel">OK</body></html>')
            return response(url, '<html><body><a href="/good#ziel">Gut</a><a href="/blocked">Gesperrt</a></body></html>')
        with patch('crawler.fetch', side_effect=fake_fetch):
            result = crawl('https://example.com/', max_pages=10, delay=0.2)
        links = {edge['target']: edge for edge in result['links']}
        self.assertEqual(links['https://example.com/good']['status'], 200)
        self.assertEqual(links['https://example.com/blocked']['status'], 'ROBOTS')
        self.assertEqual(result['pages'][0]['broken_anchor_links'], 0)
        self.assertEqual(result['pages'][0]['broken_internal_links'], 0)

    @patch('crawler.public_host', return_value=True)
    @patch('crawler.time.sleep')
    def test_sitemap_index_crawl_and_orphan_detection(self, _sleep, _public):
        def fake_fetch(_opener, url, _timeout=12, **_kwargs):
            if url.endswith('/robots.txt'):
                return response(url, 'User-agent: *\nAllow: /\nSitemap: https://example.com/sitemap-index.xml', 200, 'text/plain')
            if url.endswith('/sitemap-index.xml'):
                return response(url, '<sitemapindex><sitemap><loc>https://example.com/part.xml</loc></sitemap></sitemapindex>', content_type='application/xml')
            if url.endswith('/part.xml'):
                return response(url, '<urlset><url><loc>https://example.com/</loc></url><url><loc>https://example.com/orphan/</loc></url></urlset>', content_type='application/xml')
            link = '<a href="/linked/">Link</a>' if url == 'https://example.com/' else ''
            html = '<!doctype html><html lang="de"><head><title>Eine Seite</title><meta name="description" content="' + ('Gute Kurzbeschreibung ' * 6) + '"><meta name="viewport" content="width=device-width"><link rel="canonical" href="' + url + '"><meta property="og:title" content="Title"><meta property="og:description" content="Description"><meta name="twitter:card" content="summary"></head><body><h1>Überschrift</h1>' + link + '</body></html>'
            return response(url, html)
        with patch('crawler.fetch', side_effect=fake_fetch):
            result = crawl('https://example.com/', max_pages=10, delay=0.2)
        self.assertEqual(result['sitemaps_found'], 2)
        orphan = next(p for p in result['pages'] if p['url'].endswith('/orphan/'))
        self.assertTrue(orphan['orphan'])
        self.assertEqual(orphan['depth_origin'], 'Sitemap')
        self.assertIn('Sitemap orphan', orphan['issues'])
        linked = next(p for p in result['pages'] if p['url'].endswith('/linked/'))
        self.assertEqual(linked['depth'], 1)
        self.assertEqual(linked['depth_origin'], 'Start-URL')

    @patch('crawler.public_host', return_value=True)
    @patch('crawler.time.sleep')
    def test_error_target_is_not_misreported_as_missing_fragment(self, _sleep, _public):
        html = ('<html><head><title>Start</title></head><body><h1>Start</h1>'
                '<a href="/missing#abschnitt">Fehler</a>'
                '<a href="/ok#fehlt">Fehlender Anker</a>'
                '<a href="/truncated#unsichtbar">Abgeschnitten</a></body></html>')
        def fake_fetch(_opener, url, _timeout=12, **_kwargs):
            if url.endswith('/robots.txt'):
                return response(url, 'User-agent: *\nAllow: /', content_type='text/plain')
            if url.endswith('/missing'):
                return response(url, '<html><body>Fehler</body></html>', 404)
            if url.endswith('/truncated'):
                item = response(url, '<html><body></body></html>')
                item['truncated'] = True
                return item
            if url.endswith('/ok'):
                return response(url, '<html><body><p id="vorhanden">OK</p></body></html>')
            return response(url, html)
        with patch('crawler.fetch', side_effect=fake_fetch):
            result = crawl('https://example.com/', max_pages=10, delay=0.2)
        pages = {p['url']: p for p in result['pages']}
        start = pages['https://example.com/']
        self.assertEqual(start['broken_internal_links'], 1)
        self.assertEqual(start['broken_anchor_links'], 1)  # only /ok#fehlt is demonstrably absent
        self.assertEqual(pages['https://example.com/missing']['issues'], 'HTTP error')

    @patch('crawler.public_host', return_value=True)
    @patch('crawler.time.sleep')
    def test_sitemap_assets_and_noindex_do_not_create_page_findings(self, _sleep, _public):
        sitemap = ('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
                   'xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">'
                   '<url><loc>https://example.com/</loc><image:image>'
                   '<image:loc>https://example.com/cover.jpg</image:loc>'
                   '</image:image></url></urlset>')
        def html(url, robots='', links=''):
            return ('<html><head><title>Gleicher Titel</title>'
                    '<meta name="description" content="Gleiche Beschreibung">'
                    f'<meta name="robots" content="{robots}"><link rel="canonical" href="{url}">'
                    '</head><body><h1>Hallo</h1>' + links + '</body></html>')
        def fake_fetch(_opener, url, _timeout=12, **_kwargs):
            if url.endswith('/robots.txt'):
                return response(url, 'User-agent: *\nAllow: /\nSitemap: https://example.com/sitemap.xml', content_type='text/plain')
            if url.endswith('/sitemap.xml'):
                return response(url, sitemap, content_type='application/xml')
            if url.endswith('/download.pdf'):
                return response(url, 'PDF', content_type='application/pdf')
            if url.endswith('/archive/'):
                return response(url, html(url, 'noindex'))
            return response(url, html(url, links='<a href="/archive/">Archiv</a><a href="/download.pdf">PDF</a>'))
        with patch('crawler.fetch', side_effect=fake_fetch):
            result = crawl('https://example.com/', max_pages=10, delay=0.2)
        pages = {p['url']: p for p in result['pages']}
        self.assertNotIn('https://example.com/cover.jpg', pages)
        self.assertEqual(result['sitemap_urls'], ['https://example.com/'])
        self.assertNotIn('Duplicate meta description', pages['https://example.com/']['issues'])
        self.assertNotIn('Duplicate meta description', pages['https://example.com/archive/']['issues'])
        self.assertNotIn('Indexable URL missing from sitemap', pages['https://example.com/download.pdf']['issues'])
        self.assertIn('Noindex', pages['https://example.com/archive/']['issues'])

    @patch('crawler.public_host', return_value=True)
    @patch('crawler.time.sleep')
    def test_duplicate_indexable_pages_remain_reported(self, _sleep, _public):
        def fake_fetch(_opener, url, _timeout=12, **_kwargs):
            if url.endswith('/robots.txt'):
                return response(url, 'User-agent: *\nAllow: /', content_type='text/plain')
            links = '<a href="/other/">Andere</a>' if url == 'https://example.com/' else ''
            return response(url, f'<html><head><title>Identisch</title><meta name="description" content="Gleiche Beschreibung"><link rel="canonical" href="{url}"></head><body><h1>Hallo</h1>{links}</body></html>')
        with patch('crawler.fetch', side_effect=fake_fetch):
            result = crawl('https://example.com/', max_pages=10, delay=0.2)
        self.assertEqual(len(result['pages']), 2)
        for page in result['pages']:
            self.assertIn('Duplicate meta description', page['issues'])

    @patch('crawler.public_host', return_value=True)
    @patch('crawler.time.sleep')
    def test_optional_external_head_check_is_reported(self, _sleep, _public):
        html = '<!doctype html><html lang="de"><head><title>Start</title><meta name="description" content="' + ('guter Text ' * 12) + '"><meta name="viewport" content="width=device-width"><link rel="canonical" href="/"><meta property="og:title" content="Start"><meta property="og:description" content="Beschreibung"><meta name="twitter:card" content="summary"></head><body><h1>Start</h1><a href="https://other.example/out">Externer Link</a></body></html>'
        def fake_fetch(_opener, url, _timeout=12, **_kwargs): return response(url, 'User-agent: *\nAllow: /', content_type='text/plain') if url.endswith('/robots.txt') else response(url, html)
        with patch('crawler.fetch', side_effect=fake_fetch), patch('crawler._head_check', return_value={'status':404,'final_url':'https://other.example/out','elapsed_ms':7}) as checker:
            result = crawl('https://example.com/', max_pages=2, delay=0.2, check_external=True)
        self.assertEqual(checker.call_count, 1)
        self.assertEqual(result['external_checked'], 1)
        self.assertIn('Broken external link', result['pages'][0]['issues'])
        self.assertEqual(result['links'][0]['status'], 404)

    def test_report_comparison_identifies_added_removed_and_changed(self):
        baseline = [{'url':'https://example.com/a','title':'Old','status':200,'description':'same'}, {'url':'https://example.com/gone','title':'Gone','status':200}]
        current = [{'url':'https://example.com/a#fragment','title':'New','status':200,'description':'same'}, {'url':'https://example.com/new','title':'Added','status':200}]
        result = compare_pages(current, baseline)
        self.assertEqual(result['summary'], {'added':1,'removed':1,'changed':1,'unchanged':0})
        self.assertEqual(result['changed'][0]['changes'][0]['field'], 'title')
        self.assertEqual(result['added'], ['https://example.com/new'])
        self.assertEqual(result['removed'], ['https://example.com/gone'])

    def test_csv_quotes_and_formula_protection(self):
        text = csv_text([{'url':'https://example.com/','title':'A, B','status':200}])
        self.assertIn('"A, B"', text)
        self.assertTrue(text.startswith('url,status,title'))
        protected = csv_text([{'url':'https://example.com/','title':'=HYPERLINK("https://bad")','status':200}])
        self.assertIn("'=HYPERLINK", protected)


def cf_email(adresse, key=0x3a):
    """Cloudfares dokumentierte Codierung nachbauen (Schlüssel-Byte, dann XOR)."""
    return f"{key:02x}" + "".join(f"{ord(zeichen) ^ key:02x}" for zeichen in adresse)


class InfrastrukturUndBotschutzTests(unittest.TestCase):
    """WF-6BCB / Issue #1399: CDN-Routen sind keine Seiten, Bot-Schutz ist kein Befund.

    Fünf Wochen war der Live-Crawl auf main rot. Grund war nicht die Website,
    sondern der Spider selbst: Cloudflares Email Obfuscation schreibt im
    ausgelieferten HTML jedes mailto: auf /cdn-cgi/l/email-protection#<hex> um,
    ein direkter GET darauf antwortet mit 404. Der Spider wertete das als HTTP-Fehler
    und meldete zusätzlich auf jeder Seite mit Kontaktadresse „Broken internal
    link“. Die Kontaktadressen bleiben laut Betreiberentscheidung verschleiert –
    geheilt werden musste also die Messung.
    """

    @patch('crawler.public_host', return_value=True)
    @patch('crawler.time.sleep')
    def test_cloudflare_email_route_wird_nicht_als_seite_gecrawlt(self, _sleep, _public):
        html = ('<!doctype html><html lang="de"><head><title>Impressum</title>'
                '<meta name="description" content="' + ('guter Text ' * 12) + '">'
                '<meta name="viewport" content="width=device-width">'
                '<link rel="canonical" href="/impressum/">'
                '<meta property="og:title" content="Impressum">'
                '<meta property="og:description" content="Impressum">'
                '<meta name="twitter:card" content="summary"></head>'
                '<body><h1>Impressum</h1>'
                f'<a href="/cdn-cgi/l/email-protection#{cf_email("kontakt@example.com")}">'
                '[email&#160;protected]</a>'
                '<a href="/datenschutz/">Datenschutz</a></body></html>')
        aufgerufene_urls = []

        def fake_fetch(_opener, url, _timeout=12, **_kwargs):
            aufgerufene_urls.append(url)
            if url.endswith('/robots.txt'):
                return response(url, 'User-agent: *\nAllow: /', content_type='text/plain')
            if url.endswith('/cdn-cgi/l/email-protection'):
                return response(url, '<html><title>Not Found</title></html>', 404)
            return response(url, html)

        with patch('crawler.fetch', side_effect=fake_fetch):
            result = crawl('https://example.com/', max_pages=10, delay=0.2)
        self.assertNotIn('https://example.com/cdn-cgi/l/email-protection', aufgerufene_urls,
                         "der CDN-Endpunkt wurde als Seite angefragt")
        urls = {row['url'] for row in result['pages']}
        self.assertNotIn('https://example.com/cdn-cgi/l/email-protection', urls)
        self.assertEqual([row['url'] for row in result['pages']
                          if row['status'] == 'ERROR' or (isinstance(row['status'], int) and row['status'] >= 400)], [],
                         "der Spider erfindet einen HTTP-Fehler, wo die Site keinen hat")
        for row in result['pages']:
            self.assertNotIn('Broken internal link', row['issues'])
        self.assertEqual(result['infrastructure_urls'], ['https://example.com/cdn-cgi/l/email-protection'])
        self.assertEqual(result['infrastructure_links'], 2, "beide Seiten tragen denselben Schutz-Link")
        self.assertEqual(result['pages'][0]['infrastructure_links'], 1)
        self.assertEqual(result['pages'][0]['obfuscated_emails'], ['kontakt@example.com'])
        self.assertEqual(result['emails_obfuscated'], ['kontakt@example.com'])
        self.assertEqual(result['blocked'], False)
        kante = next(edge for edge in result['links']
                     if edge['target'] == 'https://example.com/cdn-cgi/l/email-protection')
        self.assertEqual((kante['status'], kante['kind']), ('INFRASTRUCTURE', 'infrastructure'))
        self.assertIn('CDN-Route', kante['reason'])

    @patch('crawler.public_host', return_value=True)
    @patch('crawler.time.sleep')
    def test_unlesbare_email_codierung_bleibt_befund(self, _sleep, _public):
        html = ('<!doctype html><html lang="de"><head><title>Ohne Payload</title>'
                '<meta name="description" content="' + ('guter Text ' * 12) + '">'
                '<meta name="viewport" content="width=device-width">'
                '<link rel="canonical" href="/x/"><meta property="og:title" content="X">'
                '<meta property="og:description" content="X"><meta name="twitter:card" content="summary">'
                '</head><body><h1>X</h1><a href="/cdn-cgi/l/email-protection">[email&#160;protected]</a>'
                '</body></html>')

        def fake_fetch(_opener, url, _timeout=12, **_kwargs):
            if url.endswith('/robots.txt'):
                return response(url, 'User-agent: *\nAllow: /', content_type='text/plain')
            return response(url, html)

        with patch('crawler.fetch', side_effect=fake_fetch):
            result = crawl('https://example.com/', max_pages=5, delay=0.2)
        self.assertIn('Email obfuscated without decodable address (1)', result['pages'][0]['issues'],
                      "ohne entschlüsselbare Adresse ist die Verschleierung ein Befund, kein Freifahrtschein")
        self.assertEqual(result['emails_obfuscated'], [])

    @patch('crawler.public_host', return_value=True)
    @patch('crawler.time.sleep')
    def test_ausschlussmuster_crawlt_nicht_underklaert_die_kante(self, _sleep, _public):
        html = ('<!doctype html><html lang="de"><head><title>Start</title>'
                '<meta name="description" content="' + ('guter Text ' * 12) + '">'
                '<meta name="viewport" content="width=device-width">'
                '<link rel="canonical" href="/"><meta property="og:title" content="Start">'
                '<meta property="og:description" content="Start"><meta name="twitter:card" content="summary">'
                '</head><body><h1>Start</h1><a href="/suche/">Suche</a>'
                '<a href="/archiv/2019/">Archiv</a></body></html>')
        aufgerufene_urls = []

        def fake_fetch(_opener, url, _timeout=12, **_kwargs):
            aufgerufene_urls.append(url)
            if url.endswith('/robots.txt'):
                return response(url, 'User-agent: *\nAllow: /', content_type='text/plain')
            return response(url, html)

        with patch('crawler.fetch', side_effect=fake_fetch):
            result = crawl('https://example.com/', max_pages=10, delay=0.2, exclude_patterns=[r'/archiv/'])
        self.assertNotIn('https://example.com/archiv/2019/', aufgerufene_urls)
        self.assertIn('https://example.com/suche/', aufgerufene_urls)
        self.assertEqual(result['excluded_urls'], ['https://example.com/archiv/2019/'])
        self.assertEqual(result['exclude_patterns'], ['/archiv/'])
        kante = next(edge for edge in result['links'] if edge['target'] == 'https://example.com/archiv/2019/')
        self.assertEqual((kante['status'], kante['exclusion']), ('EXCLUDED', '/archiv/'))
        self.assertIn('Ausschluss-Regel', kante['reason'])

    def test_ungueltiges_ausschlussmuster_ist_bedienerfehler(self):
        from crawler import compile_exclusions
        with self.assertRaises(ValueError):
            compile_exclusions(['(/archiv/'])

    @patch('crawler.public_host', return_value=True)
    @patch('crawler.time.sleep')
    def test_bot_herausforderung_ist_stoerung_des_messwegs(self, _sleep, _public):
        def fake_fetch(_opener, url, _timeout=12, **_kwargs):
            if url.endswith('/robots.txt'):
                return response(url, 'User-agent: *\nAllow: /', content_type='text/plain')
            return response(url, '<html><head><title>Just a moment...</title></head></html>', 403,
                            headers={'cf-mitigated': 'challenge', 'server': 'cloudflare'})
        with patch('crawler.fetch', side_effect=fake_fetch):
            result = crawl('https://example.com/', max_pages=5, delay=0.2)
        self.assertIn('Bot-Challenge (Cloudflare)', result['pages'][0]['issues'])
        self.assertEqual(result['pages'][0]['bot_challenge'], 'cloudflare-challenge')
        self.assertEqual(result['bot_challenges'], 1)
        self.assertTrue(result['blocked'], "ohne einzige Inhaltseite ist der Lauf nicht bestanden")
        self.assertEqual(result['block_reason'], 'cloudflare-challenge')

    @patch('crawler.public_host', return_value=True)
    @patch('crawler.time.sleep')
    def test_start_nur_404_ist_blockiert_und_kein_gruener_lauf(self, _sleep, _public):
        """Semantik-Festschreibung (21.12.2026): eine nur mit 404 antwortende
        Start-URL ist ein blockierter Messweg, kein Befund-Gruen. Die Meldung
        sagt deshalb bewusst nur: „keine einzige Antwort unter HTTP 400“ – ob
        CDN-Schutz oder tote Domain, zeigt die Statusliste im Artefakt."""
        def fake_fetch(_opener, url, _timeout=12, **_kwargs):
            return response(url, 'Not Found', status=404)
        with patch('crawler.fetch', side_effect=fake_fetch):
            result = crawl('https://example.com/', max_pages=5, delay=0.2, retries=0)
        self.assertTrue(result['blocked'])
        self.assertEqual(result['block_reason'], 'kein Messergebnis')
        self.assertEqual(result['bot_challenges'], 0)

    @patch('crawler.public_host', return_value=True)
    @patch('crawler.time.sleep')
    def test_ohne_einzige_antwort_ist_der_lauf_blockiert(self, _sleep, _public):
        """Ein Lauf ohne Messung darf nicht grün aussehen (sonst schließt er seinen Alarm selbst)."""
        def fake_fetch(_opener, url, _timeout=12, **_kwargs):
            if url.endswith('/robots.txt'):
                return response(url, 'User-agent: *\nDisallow: /', content_type='text/plain')
            return response(url, 'User-agent: *\nDisallow: /', content_type='text/plain')
        with patch('crawler.fetch', side_effect=fake_fetch):
            result = crawl('https://example.com/', max_pages=5, delay=0.2)
        self.assertEqual([row['status'] for row in result['pages']], ['ROBOTS'])
        self.assertTrue(result['blocked'])
        self.assertEqual(result['block_reason'], 'kein Messergebnis')
        self.assertEqual(result['bot_challenges'], 0)

    def test_cloudflare_challenge_und_adresse_erkannt(self):
        self.assertEqual(bot_challenge_reason(403, {'cf-mitigated': 'challenge'}, ''), 'cloudflare-challenge')
        self.assertEqual(bot_challenge_reason(403, {'server': 'cloudflare'}, '<h1>Just a moment...</h1>'),
                         'cloudflare-challenge')
        self.assertEqual(bot_challenge_reason(200, {'cf-mitigated': 'challenge'}, ''), '')
        self.assertEqual(bot_challenge_reason(500, {}, 'server error'), '')
        self.assertEqual(cloudflare_email(cf_email('kontakt@example.com')), 'kontakt@example.com')
        self.assertEqual(cloudflare_email(''), '')
        self.assertEqual(cloudflare_email('zz'), '')
        self.assertTrue(infrastructure_path('https://example.com/cdn-cgi/l/email-protection'))
        self.assertTrue(infrastructure_path('https://example.com/cdn-cgi/beacon/minimum'))
        self.assertFalse(infrastructure_path('https://example.com/cdn-cgi-xy/'))
        self.assertFalse(infrastructure_path('https://example.com/impressum/'))

    def test_fetch_wiederholt_fluechtige_stoerung_und_laesst_challenge_ruhen(self):
        class FakeHeaders(dict):
            def get_content_type(self):
                return 'text/html'
            def get_content_charset(self):
                return 'utf-8'

        class FakeHttpResponse:
            def __init__(self, status):
                self.status, self.headers = status, FakeHeaders()
            def read(self, *_a):
                return b'<html><body>OK</body></html>'
            def geturl(self):
                return 'https://example.com/'
            def __enter__(self):
                return self
            def __exit__(self, *_a):
                return False

        class FakeOpener:
            def __init__(self, folgen):
                self.folgen, self.aufrufe = list(folgen), 0
            def open(self, request, timeout=None):
                antwort = self.folgen[min(self.aufrufe, len(self.folgen) - 1)]
                self.aufrufe += 1
                if isinstance(antwort, Exception):
                    raise antwort
                return FakeHttpResponse(antwort)

        with patch('crawler.public_host', return_value=True):
            opener = FakeOpener([503, 200])
            selbst = fetch(opener, 'https://example.com/', timeout=1, retries=1, sleeper=lambda _s: None)
            self.assertEqual((selbst['status'], selbst['attempts'], opener.aufrufe), (200, 2, 2))
            ausgereizt = FakeOpener([503, 503])
            self.assertEqual(fetch(ausgereizt, 'https://example.com/', 1, retries=1,
                                   sleeper=lambda _s: None)['status'], 503)
            herausforderung = FakeOpener([403, 200])
            blockiert = fetch(herausforderung, 'https://example.com/', 1, retries=1,
                              sleeper=lambda _s: None)
            self.assertEqual((blockiert['status'], herausforderung.aufrufe), (403, 1),
                             "eine Bot-Prüfung wird nicht erneut abgeholt")
            abbruch = FakeOpener([ConnectionResetError('peer closed'), 200])
            self.assertEqual(fetch(abbruch, 'https://example.com/', 1, retries=1,
                                   sleeper=lambda _s: None)['status'], 200)


if __name__ == '__main__':
    unittest.main()
