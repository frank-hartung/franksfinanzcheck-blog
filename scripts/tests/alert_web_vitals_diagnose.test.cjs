'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const { parseWebVitalsAnnotation } = require('../alert_web_vitals_diagnose.cjs');

const annotation = (message) => [{ annotation_level: 'failure', message }];

test('KEINE_FELDDATEN stays distinct from an API/network failure', () => {
  const parsed = parseWebVitalsAnnotation(annotation(
    'Feldmessung: KEINE_FELDDATEN – CrUX hat keine Felddaten. Nächster Schritt: Reichweite prüfen; kein Performance-Tuning.'
  ));
  assert.deepEqual(parsed, {
    klasse: 'KEINE_FELDDATEN',
    text: 'CrUX hat keine Felddaten.',
    naechsterSchritt: 'Reichweite prüfen; kein Performance-Tuning.',
  });
});

test('all diagnosed measurement-path classes are recognized', () => {
  for (const klasse of ['DROSSELUNG', 'NETZ', 'API', 'TEILWEISE', 'KEINE_FELDDATEN', 'TEILWEISE_FELDDATEN']) {
    const parsed = parseWebVitalsAnnotation(annotation(
      `Feldmessung: ${klasse} – belegte Ursache. Nächster Schritt: konkrete Handlung.`
    ));
    assert.equal(parsed.klasse, klasse);
    assert.equal(parsed.text, 'belegte Ursache.');
    assert.equal(parsed.naechsterSchritt, 'konkrete Handlung.');
  }
});

test('a measured CrUX failure is classified as a field finding, not a measurement outage', () => {
  const parsed = parseWebVitalsAnnotation(annotation(
    'Felddaten schlecht (CrUX) – echte Besucher erleben Werte außerhalb der Google-Schwelle.'
  ));
  assert.equal(parsed.klasse, 'FELDBEFUND');
  assert.match(parsed.naechsterSchritt, /betroffene Seite/);
});

test('unknown annotation formats fail open without inventing a diagnosis', () => {
  assert.equal(parseWebVitalsAnnotation(annotation('Some unrelated error')), null);
  assert.equal(parseWebVitalsAnnotation([]), null);
});

test('annotation copy is flattened and Markdown/mention injection is neutralized', () => {
  const parsed = parseWebVitalsAnnotation(annotation(
    'Feldmessung: NETZ – [attack](https://evil.example) @all\nNächster Schritt: `run`'
  ));
  assert.equal(parsed.klasse, 'NETZ');
  assert.doesNotMatch(parsed.text, /[<>`\[\]*_|]|@all|\n/);
  assert.doesNotMatch(parsed.naechsterSchritt, /[<>`\[\]*_|]|\n/);
});
