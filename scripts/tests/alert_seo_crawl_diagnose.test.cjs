'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const { parseSeoCrawlAnnotation, sichereUrl, sichererText } = require('../alert_seo_crawl_diagnose.cjs');

const annotation = (...messages) => messages.map((message) => ({ annotation_level: 'failure', message }));

test('a failing URL becomes a measured finding, with its linking pages', () => {
  const parsed = parseSeoCrawlAnnotation(annotation(
    'Live-Crawl 404: https://franksfinanzcheck.de/impressum/ (verlinkt von 3 Seiten im Crawl)',
    'und 2 weitere fehlerhafte URLs – siehe Artefakt-Bericht'
  ));
  assert.equal(parsed.klasse, 'BEFUND');
  assert.match(parsed.text, /3 fehlerhafte URL/);
  assert.match(parsed.naechsterSchritt, /seo-spider\.json/);
  assert.deepEqual(parsed.urls, [
    { status: '404', url: 'https://franksfinanzcheck.de/impressum/', quellen: 3 },
  ]);
});

test('a bot challenge is a broken measurement path, not an SEO finding', () => {
  const parsed = parseSeoCrawlAnnotation(annotation(
    'Bot-Prüfung erkannt (cloudflare-challenge) auf 154 Antworten – kein Inhalt gemessen; Freigabe des Spider-User-Agents im CDN prüfen'
  ));
  assert.equal(parsed.klasse, 'BLOCKIERT');
  assert.match(parsed.text, /154 Antworten/);
  assert.match(parsed.naechsterSchritt, /cloudflare-challenge/);
  assert.match(parsed.naechsterSchritt, /User-Agent/);
});

test('a crawler crash outranks every finding, because nothing was measured', () => {
  const parsed = parseSeoCrawlAnnotation(annotation(
    'Live-Crawl 500: https://franksfinanzcheck.de/x/ (verlinkt von 1 Seiten im Crawl)',
    'Spider-Werkzeugfehler (KeyError): \'issues\''
  ));
  assert.equal(parsed.klasse, 'WERKZEUG');
  assert.match(parsed.text, /KeyError/);
  assert.match(parsed.naechsterSchritt, /--selftest/);
});

test('blocking beats a partial finding', () => {
  const parsed = parseSeoCrawlAnnotation(annotation(
    'Live-Crawl 404: https://franksfinanzcheck.de/weg/ (verlinkt von 4 Seiten im Crawl)',
    'Bot-Prüfung erkannt (cloudflare-waf-block) auf 9 Antworten – kein Inhalt gemessen'
  ));
  assert.equal(parsed.klasse, 'BLOCKIERT');
});

test('an unrelated or empty annotation set yields no diagnosis, never a guess', () => {
  assert.equal(parseSeoCrawlAnnotation(annotation('Process completed with exit code 1.')), null);
  assert.equal(parseSeoCrawlAnnotation([]), null);
  assert.equal(parseSeoCrawlAnnotation(undefined), null);
});

test('annotation copy is flattened before it reaches a public issue', () => {
  const parsed = parseSeoCrawlAnnotation(annotation(
    'Live-Crawl 404: https://franksfinanzcheck.de/[attack](x) (verlinkt von 2 Seiten im Crawl)',
    'Spider-Werkzeugfehler (RuntimeError): @all `rm -rf` **dick**'
  ));
  assert.equal(parsed.klasse, 'WERKZEUG');
  assert.doesNotMatch(parsed.text, /[<>`\[\]*_|]|\n/);
  assert.doesNotMatch(parsed.text, /@all(?!\u2060)/);
});

test('only URL-safe characters survive into the report', () => {
  assert.equal(sichereUrl('https://a.de/b?c=1&d=2#x <script>'), 'https://a.de/b?c=1&d=2#xscript');
  assert.equal(sichereUrl(null), '');
  assert.equal(sichererText('  viel \n leer  ').length, 9);
});
