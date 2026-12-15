// ============================================================
//  TESTS: LIGHTHOUSE-KONFIGURATION GEGEN DEN ECHTEN AUDIT-KATALOG
//  ------------------------------------------------------------
//  WARUM DIESER TEST EXISTIERT (15.12.2026, Nachtrag zum 13.7.0-Bump)
//
//  Lighthouse filtert unbekannte Audit-IDs in `skipAudits` und
//  `onlyAudits` STILL heraus (core/config/filters.js). Eine ID, die es
//  nicht mehr gibt, macht einen Lauf nicht rot – sie tut einfach nichts.
//  Genau so stand `uses-http2` jahrelang in lighthouserc.cjs: Das Audit
//  wurde in Lighthouse 13.0 entfernt und durch das Insight
//  `modern-http-insight` ersetzt. Eine Konfiguration, deren Absicht
//  stillschweigend verpufft, ist ein Wartungsfehler mit Verzögerung –
//  er fällt erst auf, wenn irgendein Lauf irgendwann anders ausfällt, und
//  nie an der Zeile, die ihn verursacht hat.
//
//  Dieser Test prüft die vier Stellen, an denen der Repo Lighthouse-IDs
//  nennt, gegen den Katalog, der mit dem installierten Paket ausgeliefert
//  wird:
//
//    · `lighthouserc.cjs`                     → skipAudits
//    · `lighthouse/assertions.json`           → Schwellen je Audit/Kategorie
//    · `e2e/variant-metrics.mjs`              → onlyCategories + AUDIT_ALIAS
//    · `scripts/lighthouse_live.mjs`          → AUDIT_ALIAS
//
//  Er läuft erst NACH `npm ci` (Workflow web-vitals-woche, Schritt
//  "Audit-IDs der Lighthouse-Konfiguration"). Ohne node_modules überspringt
//  er sich mit Begründung, statt rot zu werden: die Offline-Selbsttests vor
//  `npm ci` dürfen nie vom Paketbestand abhängen (dasselbe Prinzip wie bei
//  scripts/lighthouse_live.mjs, Vorgang #1026).
// ============================================================

import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import path from 'node:path';
import { test } from 'node:test';
import { fileURLToPath, pathToFileURL } from 'node:url';

const WURZEL = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..');
const ANFORDERUNG = createRequire(import.meta.url);

// Audit-ID → heutiger Name. Ein Eintrag ist erlaubt, nur solange der alte
// Name im Katalog fehlt – sonst wäre der Alias überflüssig.
const AUDIT_ALIAS = { 'dom-size': 'dom-size-insight' };

// In Lighthouse 13.0 entfernt und durch Insights bzw. andere Audits ersetzt.
// Sie dürfen in keiner Konfiguration des Repos als ID auftauchen.
const ENTFERNT_13_0 = [
  'uses-http2',
  'first-meaningful-paint',
  'font-size',
  'no-document-write',
  'offscreen-images',
  'preload-fonts',
  'third-party-facades',
  'uses-passive-event-listeners',
  'uses-rel-preload',
];

const DATEIEN = [
  'lighthouserc.cjs',
  'lighthouse/assertions.json',
  'e2e/variant-metrics.mjs',
  'scripts/lighthouse_live.mjs',
];

/**
 * Lädt den Audit-Katalog des installierten Lighthouse.
 * Gibt null zurück, wenn node_modules fehlt – dann überspringt der Aufrufer.
 */
async function lighthouseKatalog() {
  try {
    const paket = ANFORDERUNG.resolve('lighthouse/package.json');
    const konfig = path.join(path.dirname(paket), 'core', 'config', 'default-config.js');
    if (!existsSync(konfig)) return null;
    const manifest = JSON.parse(readFileSync(paket, 'utf8'));
    const modul = await import(pathToFileURL(konfig).href);
    const cfg = modul.default ?? modul;
    const ids = new Set();
    for (const eintrag of Object.values(cfg.categories ?? {})) {
      for (const ref of eintrag.auditRefs ?? []) ids.add(ref.id);
    }
    for (const eintrag of Object.values(cfg.groups ?? {})) {
      for (const ref of eintrag.auditRefs ?? []) ids.add(ref.id);
    }
    return { ids, cfg, version: manifest.version };
  } catch {
    return null;
  }
}

/** Alle einfachen String-Literale aus einem Array-Ausdruck lesen. */
function stringListe(ausdruck) {
  return [...ausdruck.matchAll(/['"]([^'"]+)['"]/g)].map((treffer) => treffer[1]);
}

/** `{ 'alt': 'neu' }` → { alt: 'neu' }. */
function paarMap(ausdruck) {
  const ergebnis = {};
  for (const treffer of ausdruck.matchAll(/['"]([^'"]+)['"]\s*:\s*['"]([^'"]+)['"]/g)) {
    ergebnis[treffer[1]] = treffer[2];
  }
  return ergebnis;
}

function les(relativ) {
  return readFileSync(path.join(WURZEL, relativ), 'utf8');
}

// ---------------------------------------------------------------- skipAudits

test('lighthouserc.cjs: jede skipAudits-ID existiert im installierten Katalog', async (t) => {
  const katalog = await lighthouseKatalog();
  if (!katalog) return t.skip('lighthouse nicht installiert – der Test läuft nach npm ci');
  const text = les('lighthouserc.cjs');
  const ausdruecke = [...text.matchAll(/skipAudits:\s*\[([^\]]*)\]/g)];
  assert.ok(ausdruecke.length > 0, 'in lighthouserc.cjs wurde kein skipAudits-Block gefunden');
  for (const treffer of ausdruecke) {
    for (const id of stringListe(treffer[1])) {
      assert.ok(
        katalog.ids.has(id),
        `lighthouserc.cjs: skipAudits-„${id}“ existiert in Lighthouse ${katalog.version} nicht. ` +
          'Unbekannte IDs werden still herausgefiltert – der Eintrag tut nichts und verschweigt das.',
      );
    }
  }
});

// ------------------------------------------------------------- assertions.json

test('lighthouse/assertions.json: jede Schwelle löst auf', async (t) => {
  const katalog = await lighthouseKatalog();
  if (!katalog) return t.skip('lighthouse nicht installiert – der Test läuft nach npm ci');
  const { assertions } = JSON.parse(les('lighthouse/assertions.json'));
  const schluessel = Object.keys(assertions);
  assert.ok(schluessel.length > 0, 'lighthouse/assertions.json enthält keine assertions');
  for (const schluesselWert of schluessel) {
    if (schluesselWert.startsWith('categories:')) {
      const name = schluesselWert.slice('categories:'.length);
      assert.ok(
        katalog.cfg.categories?.[name],
        `lighthouse/assertions.json: Kategorie „${name}“ existiert in Lighthouse ${katalog.version} nicht.`,
      );
      continue;
    }
    const id = AUDIT_ALIAS[schluesselWert] ?? schluesselWert;
    assert.ok(
      katalog.ids.has(id),
      `lighthouse/assertions.json: Audit „${schluesselWert}“ (${id}) existiert in Lighthouse ${katalog.version} nicht. ` +
        'Eine Schwelle auf ein unbekanntes Audit prüft nichts.',
    );
  }
});

// --------------------------------------------------------- Messwerkzeuge

test('e2e/variant-metrics.mjs: Kategorien und Alias bleiben gültig', async (t) => {
  const katalog = await lighthouseKatalog();
  if (!katalog) return t.skip('lighthouse nicht installiert – der Test läuft nach npm ci');
  const text = les('e2e/variant-metrics.mjs');
  const kategorien = [...text.matchAll(/onlyCategories:\s*\[([^\]]*)\]/g)].flatMap((treffer) =>
    stringListe(treffer[1]));
  assert.ok(kategorien.length > 0, 'in e2e/variant-metrics.mjs wurde keine onlyCategories-Liste gefunden');
  for (const name of kategorien) {
    assert.ok(
      katalog.cfg.categories?.[name],
      `e2e/variant-metrics.mjs: Kategorie „${name}“ existiert in Lighthouse ${katalog.version} nicht.`,
    );
  }
});

test('scripts/lighthouse_live.mjs: Alias-Ziel existiert', async (t) => {
  const katalog = await lighthouseKatalog();
  if (!katalog) return t.skip('lighthouse nicht installiert – der Test läuft nach npm ci');
  const text = les('scripts/lighthouse_live.mjs');
  const alias = /const AUDIT_ALIAS\s*=\s*\{([^}]*)\}/.exec(text);
  assert.ok(alias, 'in scripts/lighthouse_live.mjs wurde kein AUDIT_ALIAS gefunden');
  for (const [alt, neu] of Object.entries(paarMap(alias[1]))) {
    assert.ok(
      katalog.ids.has(neu),
      `scripts/lighthouse_live.mjs: Alias „${alt}“ → „${neu}“ zeigt auf ein Audit, das in Lighthouse ` +
        `${katalog.version} nicht existiert.`,
    );
  }
});

// ------------------------------------------------------- entfernte Audits

test('in 13.0 entfernte Audits sind nirgends als ID hinterlegt', async (t) => {
  const katalog = await lighthouseKatalog();
  if (!katalog) return t.skip('lighthouse nicht installiert – der Test läuft nach npm ci');
  for (const id of ENTFERNT_13_0) {
    assert.ok(
      !katalog.ids.has(id),
      `„${id}“ ist in Lighthouse ${katalog.version} wieder vorhanden – die Liste ENTFERNT_13_0 ist zu veralten.`,
    );
  }
  for (const datei of DATEIEN) {
    const text = les(datei);
    for (const id of ENTFERNT_13_0) {
      assert.ok(
        !text.includes(`'${id}'`) && !text.includes(`"${id}"`),
        `${datei}: „${id}“ ist als Audit-ID hinterlegt, existiert aber seit Lighthouse 13.0 nicht mehr.`,
      );
    }
  }
});

// ---------------------------------------------------------------- Umbenennung

test('der Katalog trägt die Umbenennung, auf der der dom-size-Alias beruht', async (t) => {
  const katalog = await lighthouseKatalog();
  if (!katalog) return t.skip('lighthouse nicht installiert – der Test läuft nach npm ci');
  assert.ok(
    !katalog.ids.has('dom-size'),
    `„dom-size“ ist in Lighthouse ${katalog.version} wieder ein eigenes Audit – der Alias in ` +
      'design_variant_gate.py und lighthouse_live.mjs muss auf ihn zurückgebogen werden.',
  );
  assert.ok(
    katalog.ids.has('dom-size-insight'),
    `„dom-size-insight“ fehlt in Lighthouse ${katalog.version} – der Alias würde ins Leere zeigen.`,
  );
  assert.ok(
    !katalog.ids.has('uses-http2'),
    `„uses-http2“ ist in Lighthouse ${katalog.version} wieder vorhanden – die Entfernungshistorie in ` +
      'lighthouserc.cjs ist zu veralten.',
  );
  assert.ok(
    katalog.ids.has('modern-http-insight'),
    `„modern-http-insight“ fehlt in Lighthouse ${katalog.version} – der Ersatz für das entfernte ` +
      'uses-http2-Audit ist nicht mehr ausgeliefert.',
  );
});

// ------------------------------------------------------------- Versionsstand

test('der installierte Katalog gehört zur gepinnten Version', async (t) => {
  const katalog = await lighthouseKatalog();
  if (!katalog) return t.skip('lighthouse nicht installiert – der Test läuft nach npm ci');
  const manifest = JSON.parse(les('package.json'));
  const pin = manifest.devDependencies?.lighthouse;
  assert.ok(pin, 'lighthouse fehlt in package.json#devDependencies');
  const numerisch = String(pin).replace(/^[^\d]*/, '');
  assert.ok(
    katalog.version === numerisch || katalog.version.startsWith(`${numerisch}.`),
    `package.json pinnt lighthouse „${pin}“, installiert ist ${katalog.version}. ` +
      'Konfiguration und Messung würden gegen verschiedene Versionen laufen.',
  );
});
