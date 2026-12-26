import test from 'node:test';
import assert from 'node:assert/strict';
import { tick, monitoredTick, Takt, previousCronOccurrence } from '../worker.mjs';

const NOW_ISO = '2026-12-09T09:00:00Z';
const NOW = Date.parse(NOW_ISO);
const FILES = [
  'slot-wache.yml', 'bot-watchdog.yml', 'blog-health-daily.yml',
  'faktenfrische.yml', 'bestand-regression-wache.yml',
];
// Realistische run-name-Marker der Workflows (siehe .github/workflows).
const NAME_VOLL = 'Bot-Watchdog · takt=voll · cron=manuell';
const NAME_TRIAGE = 'Bot-Watchdog · takt=triage · cron=manuell';
const NAME_AUTO_VOLL_CRON = 'Bot-Watchdog · takt=auto · cron=30 8 * * *';
const NAME_AUTO_TRIAGE_CRON = 'Bot-Watchdog · takt=auto · cron=5 * * * *';
const NAME_AUTO_MANUELL = 'Bot-Watchdog · takt=auto · cron=manuell';
const NAME_DIAGNOSE = 'Faktenfrische · diagnose=true';
const NAME_KEIN_DIAGNOSE = 'Faktenfrische · diagnose=false';
const silent = { log() {} };
function storage() {
  const values = new Map();
  return { get: async key => values.get(key), put: async (key, value) => values.set(key, value), values };
}
function at(iso, status = 'completed', branch = 'main', name = undefined) {
  const run = { head_branch: branch, status, created_at: iso };
  if (name !== undefined) run.name = name;
  return run;
}
function entry(age, status = 'completed', branch = 'main', name = undefined) {
  return at(new Date(NOW - age).toISOString(), status, branch, name);
}
// Bot-Watchdog-Läufe tragen realistischerweise den Voll-Marker (deckt beide
// Takte des Workflows); ohne Marker wären sie „unbekannt" und würden den
// Voll-Slot nicht decken – dafür gibt es eigene Tests.
function allFresh(nowIso = NOW_ISO) {
  const m = {};
  for (const f of FILES) {
    m[f] = [at(nowIso, 'completed', 'main', f === 'bot-watchdog.yml' ? NAME_VOLL : undefined)];
  }
  return m;
}
function allFreshExcept(file, runs, nowIso = NOW_ISO) {
  const m = {};
  for (const f of FILES) {
    m[f] = f === file ? runs
      : [at(nowIso, 'completed', 'main', f === 'bot-watchdog.yml' ? NAME_VOLL : undefined)];
  }
  return m;
}
// runsByFile: karte Datei -> Läufe. Ohne Eintrag gilt `runs` (gemeinsam).
function harness({ runs = [], runsByFile = null, meta = 'active', failGet = false, failPost = false, totalCount = null } = {}) {
  const calls = [];
  const fetchFn = async (url, options) => {
    calls.push({ url, options });
    if (options.method === 'POST') return new Response(null, { status: failPost ? 503 : 204 });
    if (failGet) return new Response(null, { status: 503 });
    if (url.includes('/runs?')) {
      const file = (url.match(/\/workflows\/([^/]+)\/runs/) || [])[1];
      const set = runsByFile && file ? (runsByFile[file] || []) : runs;
      return Response.json({ total_count: totalCount ?? set.length, workflow_runs: set });
    }
    return Response.json({ state: meta });
  };
  return { calls, fetchFn };
}
async function run(h, store = storage(), now = NOW, token = 'test-secret') {
  return tick({ storage: store, fetchFn: h.fetchFn, token, now, log: silent, dispatchEnabled: true });
}
const posts = h => h.calls.filter(c => c.options.method === 'POST');
const bodyOf = (h, file) => JSON.parse(
  h.calls.find(c => c.url.includes(`/workflows/${file}/dispatches`) && c.options.method === 'POST').options.body);

test('jeder abgedeckte Soll-Termin unterdrückt Dispatch (alle Ziele frisch)', async () => {
  const h = harness({ runsByFile: allFresh() });
  const results = await run(h);
  assert.equal(results.length, 6);
  assert.ok(results.every(r => r.state === 'frisch'));
  assert.equal(posts(h).length, 0);
});

test('laufende/queued Läufe unterdrücken Dispatch (unabhängig vom Ergebnis)', async () => {
  for (const runs of [[entry(10_000)], [entry(5 * 3600_000, 'queued')], [entry(5 * 3600_000, 'in_progress')]]) {
    const h = harness({ runs }); // gemeinsam für alle Ziele
    await run(h);
    assert.equal(posts(h).length, 0);
  }
});

test('ranForSlot: verspäteter GitHub-Lauf deckt den Slot (kein Doppel-Dispatch)', async () => {
  // blog-health-daily Soll 05:45; GitHub lief erst um 08:30 (verspätet) -> gedeckt
  const h = harness({ runsByFile: allFreshExcept('blog-health-daily.yml', [at('2026-12-09T08:30:00Z')]) });
  const results = await run(h);
  const bh = results.find(r => r.workflow === 'blog-health-daily');
  assert.equal(bh.state, 'frisch');
  assert.equal(posts(h).length, 0);
});

test('verpasster Soll-Termin löst genau dieses Ziel aus (aktiv)', async () => {
  // blog-health-daily: Lauf VOR 05:45 (05:44) -> Slot nicht gedeckt; 09:00 -> Gnadenfrist (3h) abgelaufen
  const h = harness({ runsByFile: allFreshExcept('blog-health-daily.yml', [at('2026-12-09T05:44:00Z')]) });
  const results = await run(h);
  const bh = results.find(r => r.workflow === 'blog-health-daily');
  assert.equal(bh.state, 'dispatch-angenommen');
  assert.deepEqual(bodyOf(h, 'blog-health-daily.yml'), { ref: 'main', inputs: {} });
  assert.equal(posts(h).length, 1);
  for (const r of results) if (r.workflow !== 'blog-health-daily') assert.equal(r.state, 'frisch');
});

test('innerhalb der Gnadenfrist: wartet, kein Dispatch', async () => {
  const NOW2 = '2026-12-09T06:00:00Z';
  // blog-health-daily Lauf 05:00 < 05:45 Slot; jetzt 06:00 -> 15 min < 3h Gnadenfrist
  const h = harness({ runsByFile: allFreshExcept('blog-health-daily.yml', [at('2026-12-09T05:00:00Z')], NOW2) });
  const results = await tick({ storage: storage(), fetchFn: h.fetchFn, token: 'test', now: Date.parse(NOW2), log: silent, dispatchEnabled: true });
  const bh = results.find(r => r.workflow === 'blog-health-daily');
  assert.equal(bh.state, 'wartet');
  assert.equal(posts(h).length, 0);
});

test('stündlicher Takt: verpasste :05 wird nach Gnadenfrist nachgeholt', async () => {
  // bot-watchdog Soll :05; letzter Lauf gestern :05 -> heute 07:00 = 1h55m
  // nach Slot, < 2h stale, aber > 50min grace. Der gestrige Voll-Slot ist
  // durch einen als voll aufgelösten Lauf gedeckt und bleibt in Ruhe.
  const runs = [
    at('2026-12-08T05:05:00Z'),
    at('2026-12-08T08:35:00Z', 'completed', 'main', NAME_AUTO_VOLL_CRON),
  ];
  const h = harness({ runsByFile: allFreshExcept('bot-watchdog.yml', runs, '2026-12-09T07:00:00Z') });
  const results = await tick({ storage: storage(), fetchFn: h.fetchFn, token: 'test', now: Date.parse('2026-12-09T07:00:00Z'), log: silent, dispatchEnabled: true });
  const triage = results.find(r => r.workflow === 'bot-watchdog-triage');
  const voll = results.find(r => r.workflow === 'bot-watchdog-voll');
  assert.equal(triage.state, 'dispatch-angenommen');
  assert.equal(voll.state, 'frisch');
  assert.deepEqual(bodyOf(h, 'bot-watchdog.yml'), { ref: 'main', inputs: { takt: 'triage' } });
  assert.equal(posts(h).length, 1);
});

test('Voll-Slot wird nicht durch stündliche triage-Läufe verdeckt', async () => {
  // Befund-Szenario: GitHub liefert den :05-Takt pünktlich, den 08:30er
  // Voll-Lauf aber gar nicht. Ohne Zuordnung über den run-name-Marker würde
  // jeder triage-Lauf den Voll-Slot als erledigt erscheinen lassen – der
  // tägliche Voll-Lauf (Reserve, Health) käme nie nach.
  const NOW2 = Date.parse('2026-12-09T12:00:00Z');
  const runs = [
    at('2026-12-09T08:05:00Z', 'completed', 'main', NAME_AUTO_TRIAGE_CRON),
    at('2026-12-09T09:05:00Z', 'completed', 'main', NAME_AUTO_TRIAGE_CRON),
    at('2026-12-09T10:05:00Z', 'completed', 'main', NAME_AUTO_TRIAGE_CRON),
    at('2026-12-09T11:05:00Z', 'completed', 'main', NAME_AUTO_TRIAGE_CRON),
  ];
  const h = harness({ runsByFile: allFreshExcept('bot-watchdog.yml', runs, '2026-12-09T12:00:00Z') });
  const results = await tick({ storage: storage(), fetchFn: h.fetchFn, token: 'test', now: NOW2, log: silent, dispatchEnabled: true });
  const triage = results.find(r => r.workflow === 'bot-watchdog-triage');
  const voll = results.find(r => r.workflow === 'bot-watchdog-voll');
  assert.equal(triage.state, 'frisch');
  assert.equal(voll.state, 'dispatch-angenommen');
  assert.equal(posts(h).length, 1);
  assert.deepEqual(bodyOf(h, 'bot-watchdog.yml'), { ref: 'main', inputs: { takt: 'voll' } });
});

test('Als voll aufgelöste Läufe decken den Voll-Slot (Cron, Dispatch, auto+manuell)', async () => {
  // Die Auflösung bildet die Takt-Logik des Workflows ab: takt=auto mit
  // beliebiger Cron außer 5 * * * * (auch manuell) läuft als voll.
  for (const name of [NAME_AUTO_VOLL_CRON, NAME_VOLL, NAME_AUTO_MANUELL]) {
    const runs = [at('2026-12-09T08:45:00Z', 'completed', 'main', name)];
    const h = harness({ runsByFile: allFreshExcept('bot-watchdog.yml', runs) });
    const results = await run(h);
    const voll = results.find(r => r.workflow === 'bot-watchdog-voll');
    assert.equal(voll.state, 'frisch', name);
    assert.equal(posts(h).length, 0, name);
  }
});

test('Unbekannte Run-Namen decken den Voll-Slot nicht (fail-safe)', async () => {
  // Altbestand ohne Marker gilt als unbekannt: der triage-Slot ist gedeckt
  // (jeder Lauf enthält die Ausfall-Klasse), der Voll-Slot nicht – lieber ein
  // überflüssiger Voll-Lauf als ein fehlender.
  const runs = [at('2026-12-09T08:45:00Z'), at('2026-12-09T11:05:00Z')];
  const h = harness({ runsByFile: allFreshExcept('bot-watchdog.yml', runs, '2026-12-09T12:00:00Z') });
  const results = await tick({ storage: storage(), fetchFn: h.fetchFn, token: 'test', now: Date.parse('2026-12-09T12:00:00Z'), log: silent, dispatchEnabled: true });
  const triage = results.find(r => r.workflow === 'bot-watchdog-triage');
  const voll = results.find(r => r.workflow === 'bot-watchdog-voll');
  assert.equal(triage.state, 'frisch');
  assert.equal(voll.state, 'dispatch-angenommen');
  assert.deepEqual(bodyOf(h, 'bot-watchdog.yml'), { ref: 'main', inputs: { takt: 'voll' } });
});

test('Diagnose-Läufe decken den Faktenfrische-Slot nicht', async () => {
  // diagnose=true ist reine Live-Transportdiagnose ohne Schreibarbeit und
  // darf den Soll-Slot nicht als erledigt erscheinen lassen.
  const NOW2 = Date.parse('2026-12-09T12:00:00Z');
  const runs = [
    at('2026-12-09T04:50:00Z', 'completed', 'main', NAME_DIAGNOSE),
    at('2026-12-09T11:00:00Z', 'completed', 'main', NAME_DIAGNOSE),
  ];
  const h = harness({ runsByFile: allFreshExcept('faktenfrische.yml', runs, '2026-12-09T12:00:00Z') });
  const results = await tick({ storage: storage(), fetchFn: h.fetchFn, token: 'test', now: NOW2, log: silent, dispatchEnabled: true });
  const f = results.find(r => r.workflow === 'faktenfrische');
  assert.equal(f.state, 'dispatch-angenommen');
  assert.deepEqual(bodyOf(h, 'faktenfrische.yml'), { ref: 'main', inputs: {} });
  assert.equal(posts(h).length, 1);
});

test('Echte Faktenfrische-Läufe decken den Slot (auch ohne Marker)', async () => {
  const NOW2 = Date.parse('2026-12-09T12:00:00Z');
  for (const name of [NAME_KEIN_DIAGNOSE, undefined]) {
    const runs = [at('2026-12-09T04:50:00Z', 'completed', 'main', name)];
    const h = harness({ runsByFile: allFreshExcept('faktenfrische.yml', runs, '2026-12-09T12:00:00Z') });
    const results = await tick({ storage: storage(), fetchFn: h.fetchFn, token: 'test', now: NOW2, log: silent, dispatchEnabled: true });
    const f = results.find(r => r.workflow === 'faktenfrische');
    assert.equal(f.state, 'frisch', String(name));
    assert.equal(posts(h).length, 0, String(name));
  }
});

test('Beobachtung ist Standard: keine GitHub-POSTs, kein Cooldown-Verbrauch', async () => {
  const h = harness({ runsByFile: {} }); // alle verpasst, aber Beobachtung
  const store = storage();
  const results = await tick({ storage: store, fetchFn: h.fetchFn, token: 'test', now: NOW, log: silent });
  assert.equal(results.length, 6);
  assert.ok(results.every(r => r.state === 'dispatch-kandidat'));
  assert.ok(posts(h).every(c => !c.options.method));
  assert.equal(store.values.size, 0);
});

test('aktiver Dispatch: alle verpassten Ziele mit korrekten Inputs, Cooldown je Ziel', async () => {
  const h = harness({ runsByFile: {} });
  const store = storage();
  const results = await run(h, store);
  assert.equal(results.filter(r => r.state === 'dispatch-angenommen').length, 6);
  const bodies = posts(h).map(c => JSON.parse(c.options.body));
  const expected = [
    { ref: 'main', inputs: {} }, { ref: 'main', inputs: { takt: 'triage' } },
    { ref: 'main', inputs: { takt: 'voll' } }, { ref: 'main', inputs: {} },
    { ref: 'main', inputs: {} }, { ref: 'main', inputs: {} },
  ];
  assert.equal(bodies.length, 6);
  assert.ok(bodies.every(b => expected.some(e => JSON.stringify(e) === JSON.stringify(b))));
  assert.equal(store.values.size, 6); // ein Cooldown-Eintrag je Ziel-id
});

test('Cooldown verhindert sofortigen Wieder-Dispatch', async () => {
  const h = harness({ runsByFile: {} });
  const store = storage();
  await run(h, store);
  const results = await run(h, store, NOW + 20 * 60_000);
  assert.equal(results.filter(r => r.state === 'wartezeit').length, 6);
  assert.equal(posts(h).length, 6); // unverändert
});

test('fehlgeschlagener POST schreibt Cooldown, kein Retry-Sturm', async () => {
  const h = harness({ runsByFile: {}, failPost: true });
  const store = storage();
  await assert.rejects(run(h, store));
  assert.equal(posts(h).length, 6); // jeder Ziel versucht genau einmal
  const results2 = await tick({ storage: store, fetchFn: h.fetchFn, token: 'test', now: NOW + 20 * 60_000, log: silent, dispatchEnabled: true });
  assert.equal(results2.filter(r => r.state === 'wartezeit').length, 6);
  assert.equal(posts(h).length, 6);
});

test('kein blindes Dispatch bei unlesbarem Laufbuch, falschem Branch, deaktiviertem Workflow', async () => {
  for (const opts of [
    { failGet: true }, { runs: [], totalCount: 9 }, { meta: 'disabled_manually' },
    { runs: [entry(1000, 'completed', 'arena/test')] },
    { runs: [{ head_branch: 'main', status: 'completed', created_at: 'invalid' }] },
  ]) {
    const h = harness(opts);
    await assert.rejects(run(h));
    assert.equal(posts(h).length, 0);
  }
});

test('Token fehlt: fail closed; Fehlerprotokoll gibt keinen Token aus', async () => {
  const h = harness();
  await assert.rejects(run(h, storage(), NOW, ''));
  assert.equal(h.calls.length, 0);
  const logs = [];
  const store = storage();
  await assert.rejects(tick({ storage: store, token: 'sensitive-token', now: NOW,
    fetchFn: async () => { throw new Error('sensitive-token'); }, log: { log: v => logs.push(v) } }));
  assert.ok(!JSON.stringify(logs).includes('sensitive-token'));
});

test('Durable Object serialisiert Messung und Dispatch', async () => {
  let called = false;
  const state = { storage: storage(), blockConcurrencyWhile: async fn => { called = true; return fn(); } };
  const object = new Takt(state, { GITHUB_TOKEN: '' });
  await assert.rejects(object.fetch());
  assert.equal(called, true);
});

const HEARTBEAT = 'https://hc-ping.com/00000000-0000-4000-8000-000000000001';
test('Monitoring nur nach erfolgreichem Tick und ohne GitHub-Token', async () => {
  const h = harness({ runs: [entry(1000)] });
  const calls = [];
  const fetchFn = async (url, options) => {
    if (url === HEARTBEAT) { calls.push(options); return new Response(null, { status: 200 }); }
    return h.fetchFn(url, options);
  };
  await monitoredTick({ storage: storage(), fetchFn, token: 'test-secret', heartbeatUrl: HEARTBEAT, now: NOW, log: silent });
  assert.equal(calls.length, 1);
  assert.equal(calls[0].method, 'POST');
  assert.equal(calls[0].redirect, 'manual');
  assert.ok(!JSON.stringify(calls).includes('test-secret'));
});

test('Monitoring-Fehler und fremde URLs sind fail-closed und geben keine Secrets aus', async () => {
  const h = harness({ runs: [entry(1000)] });
  for (const heartbeatUrl of ['', 'http://hc-ping.com/00000000-0000-4000-8000-000000000001', HEARTBEAT + '?x=1', HEARTBEAT.replace('hc-ping.com', 'evil.test')]) {
    await assert.rejects(monitoredTick({ storage: storage(), fetchFn: h.fetchFn, token: 'test-secret', heartbeatUrl, now: NOW, log: silent }), /Monitoring fehlt/);
    assert.equal(h.calls.length, 0);
  }
  await assert.rejects(monitoredTick({ storage: storage(), token: 'test-secret', heartbeatUrl: HEARTBEAT, now: NOW, log: silent,
    fetchFn: async (url, opts) => url === HEARTBEAT ? Promise.reject(new Error(HEARTBEAT)) : h.fetchFn(url, opts),
  }), e => e.message === 'Monitoring-Signal fehlgeschlagen');
});

test('GitHub-Fehler sendet keinen positiven Heartbeat', async () => {
  let heartbeat = 0;
  await assert.rejects(monitoredTick({ storage: storage(), token: 'test-secret', heartbeatUrl: HEARTBEAT, now: NOW, log: silent,
    fetchFn: async url => { if (url === HEARTBEAT) heartbeat++; return new Response(null, { status: 503 }); },
  }));
  assert.equal(heartbeat, 0);
});

test('Transportdiagnose meldet Phase und feste Fehlerklasse, nie den Fehlertext', async () => {
  const logs = [];
  const secret = 'sensitive-credential';
  const fetchFn = async () => { throw new TypeError(secret); };
  await assert.rejects(tick({ storage: storage(), token: secret, now: NOW, fetchFn, log: { log: x => logs.push(x) } }));
  const output = JSON.parse(logs[0]);
  assert.equal(output.results.length, 6);
  for (const result of output.results) {
    assert.equal(result.phase, 'workflow-abruf');
    assert.equal(result.type, 'TypeError');
    assert.equal(result.detail, 'fetch-aufruf');
    assert.equal(result.message, 'Transport- oder Speicherfehler');
  }
  assert.ok(!JSON.stringify(output).includes(secret));
});

test('Unlesbares JSON ist als eigene Phase und Fehlerklasse sichtbar', async () => {
  const logs = [];
  const fetchFn = async () => new Response('{invalid', { status: 200 });
  await assert.rejects(tick({ storage: storage(), token: 'test-secret', now: NOW, fetchFn, log: { log: x => logs.push(x) } }));
  const result = JSON.parse(logs[0]).results[0];
  assert.equal(result.phase, 'workflow-json');
  assert.equal(result.type, 'SyntaxError');
});

test('Fehlerhaftes Tokenformat wird ohne Abruf oder Heartbeat erkannt und geheim gehalten', async () => {
  for (const secret of ['private\nvalue', 'private value', 'private\0value', 'privateävalue']) {
    const logs = [];
    let calls = 0;
    await assert.rejects(monitoredTick({ storage: storage(), token: secret, heartbeatUrl: HEARTBEAT, now: NOW,
      fetchFn: async () => { calls++; throw new Error(secret); }, log: { log: x => logs.push(x) },
    }));
    assert.equal(calls, 0);
    const output = JSON.parse(logs[0]);
    assert.ok(output.results.every(result => result.detail === 'token-format' && result.phase === 'workflow-abruf'));
    assert.ok(!JSON.stringify(output).includes(secret));
    assert.ok(!JSON.stringify(output).includes('private'));
  }
});

test('Anfragevorbereitung und Fetch sind getrennt diagnostizierbar', async () => {
  const original = globalThis.Request;
  const logs = [];
  let calls = 0;
  try {
    globalThis.Request = class { constructor() { throw new TypeError('sensitive-credential'); } };
    await assert.rejects(tick({ storage: storage(), token: 'sensitive-credential', now: NOW,
      fetchFn: async () => { calls++; }, log: { log: x => logs.push(x) },
    }));
  } finally { globalThis.Request = original; }
  assert.equal(calls, 0);
  const output = JSON.parse(logs[0]);
  assert.ok(output.results.every(result => result.detail === 'anfrage-vorbereitung' && result.type === 'TypeError'));
  assert.ok(!JSON.stringify(output).includes('sensitive-credential'));
});

test('GitHub-Weiterleitung wird nicht verfolgt und löst keinen Heartbeat aus', async () => {
  const calls = [];
  await assert.rejects(monitoredTick({ storage: storage(), token: 'test-secret', heartbeatUrl: HEARTBEAT, now: NOW,
    fetchFn: async (url, options) => {
      calls.push({ url, options });
      return new Response(null, { status: 302, headers: { Location: 'https://evil.test/' } });
    }, log: silent,
  }));
  assert.ok(calls.every(c => c.options.redirect === 'manual' && c.url.startsWith('https://api.github.com/')));
  assert.ok(!calls.some(c => {
    try { return new URL(c.url).hostname === 'hc-ping.com'; } catch { return false; }
  }), 'Heartbeat-Host darf in keinem Aufruf stecken');
});

test('Dispatch-Weiterleitung bleibt Fehler und der Cooldown bleibt bestehen', async () => {
  const store = storage(); const calls = [];
  const fetchFn = async (url, options) => {
    calls.push({ url, options });
    if (options.method === 'POST') return new Response(null, { status: 307, headers: { Location: 'https://evil.test/' } });
    return Response.json(url.includes('/runs?') ? { total_count: 0, workflow_runs: [] } : { state: 'active' });
  };
  await assert.rejects(tick({ storage: store, fetchFn, token: 'test-secret', now: NOW, log: silent, dispatchEnabled: true }));
  assert.equal(calls.filter(c => c.options.method === 'POST').length, 6);
  assert.ok(calls.every(c => c.options.redirect === 'manual' && c.url.startsWith('https://api.github.com/')));
  const second = await tick({ storage: store, fetchFn, token: 'test-secret', now: NOW + 60_000, log: silent, dispatchEnabled: true });
  assert.deepEqual(second.map(x => x.state), new Array(6).fill('wartezeit'));
  assert.equal(calls.filter(c => c.options.method === 'POST').length, 6);
});

test('Weiterleitung beim Monitoring ist ein Fehler und wird nicht verfolgt', async () => {
  const h = harness({ runs: [entry(1000)] }); const calls = [];
  await assert.rejects(monitoredTick({ storage: storage(), token: 'test-secret', heartbeatUrl: HEARTBEAT, now: NOW, log: silent,
    fetchFn: async (url, options) => {
      calls.push({ url, options });
      return url === HEARTBEAT ? new Response(null, { status: 302, headers: { Location: 'https://evil.test/' } }) : h.fetchFn(url, options);
    },
  }), /Monitoring-Signal fehlgeschlagen/);
  assert.equal(calls.filter(c => c.url === HEARTBEAT).length, 1);
  assert.ok(calls.every(c => c.options.redirect === 'manual'));
  assert.ok(calls.every(c => c.url !== 'https://evil.test/'));
});

// ---------------------------------------------------------------------------
// previousCronOccurrence – reine Funktion, deterministisch testbar
// ---------------------------------------------------------------------------
test('previousCronOccurrence: stündlich :05', () => {
  assert.equal(previousCronOccurrence('5 * * * *', Date.parse('2026-12-09T12:00:00Z')).toISOString(), '2026-12-09T11:05:00.000Z');
  assert.equal(previousCronOccurrence('5 * * * *', Date.parse('2026-12-09T11:05:00Z')).toISOString(), '2026-12-09T11:05:00.000Z');
});
test('previousCronOccurrence: alle 20 min (inklusiv)', () => {
  assert.equal(previousCronOccurrence('*/20 * * * *', Date.parse('2026-12-09T12:18:00Z')).toISOString(), '2026-12-09T12:00:00.000Z');
  assert.equal(previousCronOccurrence('*/20 * * * *', Date.parse('2026-12-09T12:20:00Z')).toISOString(), '2026-12-09T12:20:00.000Z');
});
test('previousCronOccurrence: täglich 05:45, inkl. Vortag vor dem Slot', () => {
  assert.equal(previousCronOccurrence('45 5 * * *', Date.parse('2026-12-09T09:00:00Z')).toISOString(), '2026-12-09T05:45:00.000Z');
  assert.equal(previousCronOccurrence('45 5 * * *', Date.parse('2026-12-09T05:00:00Z')).toISOString(), '2026-12-08T05:45:00.000Z');
});
test('previousCronOccurrence: Liste + Wochentag (Mo/Mi/Fr), Sonntag -> Freitag', () => {
  const r = previousCronOccurrence('35 10,16,19,21 * * 1,3,5', Date.parse('2026-12-13T12:00:00Z'));
  assert.equal(r.getUTCDay(), 5); // Freitag
  assert.equal(r.getUTCHours(), 21);
  assert.equal(r.getUTCMinutes(), 35);
  assert.equal(r.toISOString(), '2026-12-11T21:35:00.000Z');
});
test('previousCronOccurrence: ungültige Ausdrücke werfen', () => {
  assert.throws(() => previousCronOccurrence('* * *', Date.now()));
  assert.throws(() => previousCronOccurrence('99 * * * *', Date.now()));
  assert.throws(() => previousCronOccurrence('*/0 * * * *', Date.now()));
});
