import test from 'node:test';
import assert from 'node:assert/strict';
import { tick, monitoredTick, Takt, plannedTargetsForCron, slotKeyFor } from '../worker.mjs';

const NOW = Date.parse('2026-12-09T12:00:00Z');
const silent = { log() {} };
function storage() {
  const values = new Map();
  return { get: async key => values.get(key), put: async (key, value) => values.set(key, value), values };
}
function harness({ runs = [], meta = 'active', failGet = false, failPost = false, totalCount = runs.length } = {}) {
  const calls = [];
  const fetchFn = async (url, options) => {
    calls.push({ url, options });
    if (options.method === 'POST') return new Response(null, { status: failPost ? 503 : 204 });
    if (failGet) return new Response(null, { status: 503 });
    return Response.json(url.includes('/runs?') ? { total_count: totalCount, workflow_runs: runs } : { state: meta });
  };
  return { calls, fetchFn };
}
async function run(h, store = storage(), now = NOW, token = 'test-secret') {
  return tick({ storage: store, fetchFn: h.fetchFn, token, now, log: silent, dispatchEnabled: true });
}
function entry(age, status = 'completed', branch = 'main') {
  return { head_branch: branch, status, created_at: new Date(NOW - age).toISOString() };
}

test('frische und laufende Läufe unterdrücken Dispatch unabhängig vom Ergebnis', async () => {
  for (const runs of [[entry(10_000)], [entry(5 * 3600_000, 'queued')], [entry(5 * 3600_000, 'in_progress')]]) {
    const h = harness({ runs });
    await run(h);
    assert.equal(h.calls.filter(c => c.options.method === 'POST').length, 0);
  }
});
test('nur feste Wachen auf main mit triage und persistentem Cooldown', async () => {
  const h = harness({ runs: [entry(5 * 3600_000)] });
  const store = storage();
  assert.deepEqual((await run(h, store)).map(x => x.state), ['dispatch-angenommen', 'dispatch-angenommen']);
  const posts = h.calls.filter(c => c.options.method === 'POST');
  assert.equal(posts.length, 2);
  assert.deepEqual(JSON.parse(posts[0].options.body), { ref: 'main', inputs: {} });
  assert.deepEqual(JSON.parse(posts[1].options.body), { ref: 'main', inputs: { takt: 'triage' } });
  await run(h, store, NOW + 20 * 60_000);
  assert.equal(h.calls.filter(c => c.options.method === 'POST').length, 2);
});
test('jede Wache hat ihre eigene Altersgrenze', async () => {
  const h = harness({ runs: [entry(90 * 60_000)] });
  const result = await run(h);
  assert.deepEqual(result.map(x => x.state), ['dispatch-angenommen', 'frisch']);
  assert.equal(h.calls.filter(c => c.options.method === 'POST').length, 1);
});
test('fehlgeschlagener oder zeitlich unklarer POST wird nicht sofort wiederholt', async () => {
  const h = harness({ failPost: true });
  const store = storage();
  await assert.rejects(run(h, store));
  assert.equal(h.calls.filter(c => c.options.method === 'POST').length, 2);
  assert.deepEqual((await run(h, store, NOW + 20 * 60_000)).map(x => x.state), ['wartezeit', 'wartezeit']);
  assert.equal(h.calls.filter(c => c.options.method === 'POST').length, 2);
});
test('kein blindes Dispatch bei unlesbarem Laufbuch, falschem Branch oder deaktiviertem Workflow', async () => {
  for (const opts of [ { failGet: true }, { totalCount: 9 }, { meta: 'disabled_manually' }, { runs: [entry(1000, 'completed', 'arena/test')] },
    { runs: [{ head_branch: 'main', status: 'completed', created_at: 'invalid' }] } ]) {
    const h = harness(opts);
    await assert.rejects(run(h));
    assert.equal(h.calls.filter(c => c.options.method === 'POST').length, 0);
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
  assert.equal(output.results.length, 2);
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
  for (const secret of ['private\nvalue', 'private value', 'private\u0000value', 'privateävalue']) {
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
      calls.push({url, options});
      return new Response(null, {status: 302, headers: {Location: 'https://evil.test/'}});
    }, log: silent,
  }));
  assert.equal(calls.length, 2);
  assert.ok(calls.every(c => c.options.redirect === 'manual' && c.url.startsWith('https://api.github.com/')));
});
test('Dispatch-Weiterleitung bleibt Fehler und der Cooldown bleibt bestehen', async () => {
  const store = storage(); const calls = [];
  const fetchFn = async (url, options) => {
    calls.push({url, options});
    if (options.method === 'POST') return new Response(null, {status: 307, headers: {Location: 'https://evil.test/'}});
    return Response.json(url.includes('/runs?') ? {total_count: 0, workflow_runs: []} : {state: 'active'});
  };
  await assert.rejects(tick({storage: store, fetchFn, token: 'test-secret', now: NOW, log: silent, dispatchEnabled: true}));
  assert.equal(calls.filter(c => c.options.method === 'POST').length, 2);
  assert.ok(calls.every(c => c.options.redirect === 'manual' && c.url.startsWith('https://api.github.com/')));
  const second = await tick({storage: store, fetchFn, token: 'test-secret', now: NOW+60_000, log: silent, dispatchEnabled: true});
  assert.deepEqual(second.map(x => x.state), ['wartezeit', 'wartezeit']);
  assert.equal(calls.filter(c => c.options.method === 'POST').length, 2);
});
test('Weiterleitung beim Monitoring ist ein Fehler und wird nicht verfolgt', async () => {
  const h = harness({runs: [entry(1000)]}); const calls = [];
  await assert.rejects(monitoredTick({storage:storage(), token:'test-secret', heartbeatUrl:HEARTBEAT, now:NOW, log:silent,
    fetchFn: async (url, options) => {
      calls.push({url, options});
      return url === HEARTBEAT ? new Response(null, {status:302, headers:{Location:'https://evil.test/'}}) : h.fetchFn(url, options);
    },
  }), /Monitoring-Signal fehlgeschlagen/);
  assert.equal(calls.filter(c => c.url === HEARTBEAT).length, 1);
  assert.ok(calls.every(c => c.options.redirect === 'manual'));
  assert.ok(calls.every(c => c.url !== 'https://evil.test/'));
});


test('Beobachtung ist Standard: keine GitHub-POSTs, kein Cooldown-Verbrauch', async () => {
  const h = harness();
  const store = storage();
  const results = await tick({ storage: store, fetchFn: h.fetchFn, token: 'test', now: NOW, log: silent });
  assert.deepEqual(results.map(x => x.state), ['dispatch-kandidat', 'dispatch-kandidat']);
  assert.ok(h.calls.every(c => !c.options.method));
  assert.equal(store.values.size, 0);
});

// --- Exakte Slots (D1): Shadow, Idempotenz, Aktivierung -----------------
const SLOT_CRON = '10 6 * * 1,3,5';
const SLOT_FILE = 'content-engine-v2.yml';
const SLOT_TIME = Date.parse('2026-12-28T06:10:00Z'); // Montag

async function runSlot(h, store = storage(), { enabled = true, now = SLOT_TIME + 30_000 } = {}) {
  return tick({
    storage: store, fetchFn: h.fetchFn, token: 'test-secret', now, log: silent,
    dispatchEnabled: enabled, plannedCron: SLOT_CRON, slotTime: SLOT_TIME,
  });
}

test('exakte slots: planliste deckt nur die freigegebenen workflows ab', () => {
  const kadenz = plannedTargetsForCron('35 10,16,19,21 * * 1,3,5');
  assert.deepEqual(kadenz.map(t => t.file), ['kadenz-endkontrolle.yml']);
  assert.deepEqual(plannedTargetsForCron(SLOT_CRON).map(t => t.file), [SLOT_FILE]);
  assert.deepEqual(plannedTargetsForCron('*/20 * * * *'), []);
  assert.deepEqual(plannedTargetsForCron('0 0 * * *'), []);
  assert.deepEqual(plannedTargetsForCron(null), []);
});

test('exakte slots: idempotenz-schluessel ist deterministisch pro slotminute', async () => {
  const a = await slotKeyFor(SLOT_FILE, SLOT_CRON, SLOT_TIME);
  const b = await slotKeyFor(SLOT_FILE, SLOT_CRON, SLOT_TIME + 45_000);
  const c = await slotKeyFor(SLOT_FILE, SLOT_CRON, SLOT_TIME + 60_000);
  assert.match(a, /^slot-[0-9a-f]{32}$/);
  assert.equal(a, b);
  assert.notEqual(a, c);
});

test('exakte slots: ohne aktivierung kein dispatch, aber kandidat sichtbar', async () => {
  const h = harness({ runs: [entry(5 * 3600_000, 'completed')] });
  const result = await runSlot(h, storage(), { enabled: false });
  assert.equal(result[0].state, 'slot-kandidat');
  assert.equal(h.calls.filter(c => c.options.method === 'POST').length, 0);
});

test('exakte slots: dispatch traegt slot-schluessel und wird nur einmal gesendet', async () => {
  const h = harness({ runs: [entry(5 * 3600_000, 'completed')] });
  const store = storage();
  const result = await runSlot(h, store);
  assert.equal(result[0].state, 'slot-dispatch-angenommen');
  assert.match(result[0].idempotency_key, /^slot-[0-9a-f]{32}$/);
  const posts = h.calls.filter(c => c.options.method === 'POST');
  assert.equal(posts.length, 1);
  const body = JSON.parse(posts[0].options.body);
  assert.equal(body.ref, 'main');
  assert.equal(body.inputs.scheduled_for, '2026-12-28T06:10:00.000Z');
  assert.equal(body.inputs.idempotency_key, result[0].idempotency_key);
  assert.equal(body.inputs.dispatch_source, 'cloudflare-automation-takt');
  // Zweiter Tick desselben Slots: kein zweiter POST.
  const again = await runSlot(h, store);
  assert.equal(again[0].state, 'slot-bereits-dispatcht');
  assert.equal(h.calls.filter(c => c.options.method === 'POST').length, 1);
});

test('exakte slots: laufender oder gerade erstellter lauf blockiert den dispatch', async () => {
  const laufend = harness({ runs: [entry(60_000, 'queued')] });
  assert.equal((await runSlot(laufend))[0].state, 'slot-laufend');
  const frisch = harness({ runs: [{ head_branch: 'main', status: 'completed', created_at: new Date(SLOT_TIME + 10_000).toISOString() }] });
  assert.equal((await runSlot(frisch))[0].state, 'slot-schon-vorhanden');
});

test('exakte slots: recovery-takt dispatcht nie exakte slots', async () => {
  const h = harness({ runs: [entry(5 * 3600_000)] });
  await run(h);
  const bodies = h.calls.filter(c => c.options.method === 'POST').map(c => c.options.body || '');
  assert.ok(!bodies.some(b => b.includes('idempotency_key')));
});

test('exakte slots: ohne slot-zeit wirft der tick vor jedem http-call', async () => {
  const h = harness({});
  await assert.rejects(tick({
    storage: storage(), fetchFn: h.fetchFn, token: 'test-secret', now: SLOT_TIME,
    log: silent, dispatchEnabled: true, plannedCron: SLOT_CRON, slotTime: null,
  }), /Slot-Zeit ungültig/);
  assert.equal(h.calls.length, 0);
});

test('exakte slots: inaktiver ziel-workflow wird nie gedispatcht', async () => {
  const h = harness({ runs: [entry(5 * 3600_000)], meta: 'disabled_manually' });
  await assert.rejects(runSlot(h), /mindestens ein Workflow/);
  assert.equal(h.calls.filter(c => c.options.method === 'POST').length, 0);
});

test('exakte slots: fremder branch im laufbuch ist ein harter fehler', async () => {
  const h = harness({ runs: [entry(5 * 3600_000, 'completed', 'feature-x')] });
  await assert.rejects(runSlot(h), /mindestens ein Workflow/);
  assert.equal(h.calls.filter(c => c.options.method === 'POST').length, 0);
});
