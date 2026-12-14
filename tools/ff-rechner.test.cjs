const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const vm = require('node:vm');

// Rechenkern-Tests der eingebetteten Ratgeber-Rechner (H6).
//
// CI: `npm run test:rechner` – seit 13.12.2026 Teil von `npm run test:werkzeuge`
// und der E2E-Prüfung (.github/workflows/e2e.yml). Vorher stand diese Datei
// im Repo, lief aber in KEINEM Workflow (Befund P3).
//
// Abgedeckt sind ALLE fünf Shortcode-Typen (notgroschen, budget-503020,
// strom-abschlag, gas-abschlag, dsl-effektiv) samt der Zahlen-Notation:
// deutsche Tausenderpunkte, Komma-Dezimalen, englische Punkt-Dezimalen und
// absichtlich mehrdeutige Eingaben (Befund P2: „36.8“ wurde als 368 gelesen).

const WURZEL = path.resolve(__dirname, '..');

function loadLogic() {
  const context = { console };
  context.globalThis = context;
  vm.createContext(context);
  vm.runInContext(
    fs.readFileSync(path.join(WURZEL, 'static/premium/ff-rechner.js'), 'utf8'),
    context,
    { filename: 'ff-rechner.js' },
  );
  return context.FFRechnerLogik;
}

const logic = loadLogic();

// ---------------------------------------------------------------- Notgroschen
test('Notgroschen-Rechner rechnet mit notwendigen Monatsausgaben, nicht Einkommen', () => {
  const result = logic.notgroschen({ ausgaben: '1.800', erspartes: '4.000', reserve: '3' });

  assert.equal(result.ziel, 5400);
  assert.equal(result.luecke, 1400);
  assert.equal(result.rate12, 1400 / 12);
  assert.equal(result.rate24, 1400 / 24);
  assert.equal(result.fertig, false);
});

test('Notgroschen-Rechner akzeptiert eine bereits gefüllte Reserve', () => {
  const result = logic.notgroschen({ ausgaben: '1500', erspartes: '9000', reserve: '6' });

  assert.equal(result.ziel, 9000);
  assert.equal(result.luecke, 0);
  assert.equal(result.fertig, true);
});

test('Notgroschen-Rechner weist unvollständige oder unbrauchbare Eingaben zurück', () => {
  assert.equal(logic.notgroschen({ ausgaben: '', reserve: '3' }), null);
  assert.equal(logic.notgroschen({ ausgaben: '1800', reserve: '0' }), null);
  assert.equal(logic.notgroschen({ ausgaben: 'achtzehnhundert', reserve: '3' }), null);
});

// ------------------------------------------------------------- 50-30-20-Budget
test('50-30-20-Budget-Rechner teilt Nettoeinkommen korrekt auf und berechnet Fixkostenquote', () => {
  const res = logic['budget-503020']({ netto: '3.000', fixkosten: '1.800' });

  assert.equal(res.fixSoll, 1500);
  assert.equal(res.wunschSoll, 900);
  assert.equal(res.sparSoll, 600);
  assert.equal(res.fixQuote, 60);
  assert.equal(res.fixDifferenz, 300);
  assert.equal(res.ampel, 'nachzahlung');
});

test('50-30-20-Budget-Rechner: ohne Fixkosten bleibt die Quote leer (kein erfundener Wert)', () => {
  const res = logic['budget-503020']({ netto: '2.800', fixkosten: '' });

  assert.equal(res.fixSoll, 1400);
  assert.equal(res.fixQuote, null);
  assert.equal(res.fixDifferenz, null);
  assert.equal(res.ampel, 'passend');
  assert.equal(res.hinweis, '');
});

test('50-30-20-Budget-Rechner: sparsame Quote gilt als gut', () => {
  const res = logic['budget-503020']({ netto: '2.000', fixkosten: '800' });
  assert.equal(res.fixQuote, 40);
  assert.equal(res.ampel, 'gut');
});

// ------------------------------------------------------------------- Strom/Gas
test('Strom-Abschlag: offizieller Referenzwert der Anleitung (37,0 ct, 4.000 kWh)', () => {
  // docs/ANLEITUNG-RECHNER.md: Jahreskosten 1.624 €, fair 135,33 €
  const res = logic['strom-abschlag']({
    verbrauch: '4.000', preis: '37,0', grundpreis: '12', aktuell: '100',
  });

  assert.equal(res.jahreskosten, 1624);
  assert.equal(Math.round(res.fair * 100) / 100, 135.33);
  assert.equal(res.ampel, 'nachzahlung');
});

test('Strom-Abschlag: Dezimalpunkt wird NICHT als Tausenderpunkt gelesen (Befund P2)', () => {
  // Vorher: „36.8“ → 368 ct/kWh → fair 1.238,67 € statt 134,67 €.
  const mitPunkt = logic['strom-abschlag']({
    verbrauch: '4.000', preis: '36.8', grundpreis: '12', aktuell: '',
  });
  const mitKomma = logic['strom-abschlag']({
    verbrauch: '4.000', preis: '36,8', grundpreis: '12', aktuell: '',
  });

  assert.equal(Math.round(mitPunkt.fair * 100) / 100, 134.67);
  assert.equal(Math.round(mitKomma.fair * 100) / 100, 134.67);
  assert.equal(Math.round(mitPunkt.jahreskosten), Math.round(mitKomma.jahreskosten));
});

test('Strom-Abschlag: passender und zu hoher Abschlag ergeben die richtige Ampel', () => {
  const passend = logic['strom-abschlag']({
    verbrauch: '3.500', preis: '36,8', grundpreis: '12', aktuell: '119',
  });
  assert.equal(passend.ampel, 'passend');
  const zuHoch = logic['strom-abschlag']({
    verbrauch: '3.500', preis: '36,8', grundpreis: '12', aktuell: '200',
  });
  assert.equal(zuHoch.ampel, 'zu-hoch');
});

test('Strom-Abschlag: fehlende Pflichtfelder liefern keine Auskunft', () => {
  assert.equal(logic['strom-abschlag']({ verbrauch: '', preis: '36,8', grundpreis: '12' }), null);
  assert.equal(logic['strom-abschlag']({ verbrauch: '4000', preis: '0', grundpreis: '12' }), null);
  assert.equal(logic['strom-abschlag']({ verbrauch: '4000', preis: '36,8', grundpreis: '-1' }), null);
});

test('Gas-Abschlag-Rechner ermittelt korrekten Abschlag und Jahreskosten', () => {
  // 18.000 kWh * 10,0 ct/kWh = 1.800 € + 12 * 10 € Grundpreis = 1.920 € -> 160 € / Monat
  const res = logic['gas-abschlag']({
    verbrauch: '18.000', preis: '10,0', grundpreis: '10', aktuell: '160',
  });

  assert.equal(res.jahreskosten, 1920);
  assert.equal(res.fair, 160);
  assert.equal(res.ampel, 'passend');
});

test('Gas-Abschlag: Dezimalpunkt und englische Notation sind gleichwertig', () => {
  const a = logic['gas-abschlag']({ verbrauch: '18.000', preis: '10.2', grundpreis: '12' });
  const b = logic['gas-abschlag']({ verbrauch: '18000', preis: '10,2', grundpreis: '12' });
  assert.equal(a.jahreskosten, b.jahreskosten);
  assert.equal(Math.round(a.fair * 100) / 100, Math.round(b.fair * 100) / 100);
});

test('Gas-Abschlag: zu niedriger Abschlag warnt vor Nachzahlung', () => {
  const res = logic['gas-abschlag']({
    verbrauch: '18.000', preis: '10,2', grundpreis: '12', aktuell: '110',
  });
  assert.equal(res.ampel, 'nachzahlung');
});

// --------------------------------------------------------------------- DSL
test('DSL-Effektivpreis: Referenzwert der Anleitung (40 €, 24 Mon., 150 € Bonus, 40 € Kosten)', () => {
  // docs/ANLEITUNG-RECHNER.md: Gesamt 850 €, Effektiv 35,42 €/Monat
  const res = logic['dsl-effektiv']({
    grundgebuehr: '40', laufzeit: '24', bonus: '150', kosten: '40', aktuell: '',
  });

  assert.equal(res.summe, 850);
  assert.equal(Math.round(res.effektiv * 100) / 100, 35.42);
  assert.equal(res.ersparnis, null, 'ohne aktuellen Preis keine erfundene Ersparnis');
  assert.equal(res.gut, true);
});

test('DSL-Effektivpreis: Ersparnis nur mit aktuellem Preis, Bonusfalle wird erkannt', () => {
  const mitVergleich = logic['dsl-effektiv']({
    grundgebuehr: '40', laufzeit: '24', bonus: '150', kosten: '40', aktuell: '45',
  });
  assert.equal(mitVergleich.ersparnis, (45 - 850 / 24) * 24);

  const falle = logic['dsl-effektiv']({
    grundgebuehr: '20', laufzeit: '24', bonus: '900', kosten: '0', aktuell: '',
  });
  assert.equal(falle.gut, false, 'Bonus über 50 % der Laufzeitkosten ist eine Rabattfalle');
});

test('DSL-Effektivpreis: unbrauchbare Laufzeit liefert keine Auskunft', () => {
  assert.equal(logic['dsl-effektiv']({ grundgebuehr: '40', laufzeit: '0' }), null);
  assert.equal(logic['dsl-effektiv']({ grundgebuehr: '', laufzeit: '24' }), null);
});

// --------------------------------------------------------- Zahlen-Notation
test('Zahlen-Notation: deutsche und englische Formen sind eindeutig', () => {
  // Verankert über den Notgroschen-Rechner (Ziel = Ausgaben × Reserve).
  const ziel = (ausgaben) => {
    const r = logic.notgroschen({ ausgaben, erspartes: '0', reserve: '3' });
    return r ? r.ziel : null;
  };

  assert.equal(ziel('1.800'), 5400, 'deutscher Tausenderpunkt');
  assert.equal(ziel('1800'), 5400, 'ohne Trenner');
  assert.equal(ziel('1.500'), 4500);
  assert.equal(ziel('1.500,50'), 4501.5, 'Punkt + Komma');
  assert.equal(ziel('1500.50'), 4501.5, 'englischer Dezimalpunkt');
  assert.equal(ziel('1,500.50'), 4501.5, 'englisch mit Tausendertrenner');
  assert.equal(ziel('1800 €'), 5400, 'Euro-Zeichen am Ende');
});

test('Zahlen-Notation: mehrdeutige Eingaben werden abgelehnt statt geraten (Befund P2)', () => {
  const ziel = (ausgaben) => {
    const r = logic.notgroschen({ ausgaben, erspartes: '0', reserve: '3' });
    return r ? r.ziel : null;
  };

  assert.equal(ziel('1.500.25'), null, 'zwei Punkte ohne 3er-Gruppen');
  assert.equal(ziel('1.5.0'), null, 'kaputte Punktfolge');
  assert.equal(ziel('1 500'), null, 'Leerzeichen als Trenner ist mehrdeutig');
  assert.equal(ziel('8,5.2'), null, 'Punkt und Komma in unklarer Reihenfolge');
  assert.equal(ziel('abc'), null);
  assert.equal(ziel('12,34,56'), null, 'mehrere Kommas');
  assert.equal(ziel('-1.800'), null, 'negative Ausgaben sind unbrauchbar');
});
