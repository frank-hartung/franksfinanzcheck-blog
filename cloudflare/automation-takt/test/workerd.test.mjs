import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { Miniflare, convertV4MiniflareOptions } from 'miniflare';

// Real workerd Request construction inside a Durable Object. All I/O is a
// deterministic stub: neither GitHub nor Healthchecks is actually contacted.
const probe = `
import { monitoredTick } from './worker.mjs';
export class Probe {
  constructor(state) { this.state = state; }
  async fetch(request) {
    const mode = new URL(request.url).pathname;
    const calls = []; const logs = []; let success = false;
    await this.state.blockConcurrencyWhile(async () => {
      try {
        await monitoredTick({ storage: this.state.storage, token: 'test-token',
          heartbeatUrl: 'https://hc-ping.com/00000000-0000-4000-8000-000000000001',
          now: Date.parse('2026-12-09T12:00:00Z'), log: {log: v => logs.push(v)},
          fetchFn: async (url, options) => {
            // Construct the request in workerd as real fetch would, so an
            // unsupported redirect mode fails, even with mocked transport.
            const actual = new Request(url, options);
            calls.push({ host: new URL(actual.url).hostname, redirect: actual.redirect });
            if (mode === '/github-redirect' && actual.url.includes('api.github.com'))
              return new Response(null, { status: 302, headers: { Location: 'https://evil.test/' } });
            if (actual.url.includes('hc-ping.com'))
              return new Response(null, { status: mode === '/heartbeat-redirect' ? 302 : 200,
                headers: { Location: 'https://evil.test/' } });
            return Response.json(actual.url.includes('/runs?') ? {workflow_runs:[{
              head_branch:'main',status:'completed',created_at:'2026-12-09T11:59:59Z'
            }]} : {state:'active'});
          },
        });
        success = true;
      } catch {}
    });
    return Response.json({ success, calls, logs });
  }
}
export default { async fetch(req,env) {
  return env.PROBE.get(env.PROBE.idFromName('probe')).fetch(req);
}};
`;

test('workerd: echter Request im Durable Object und keine Redirects folgen', async () => {
  const worker = await readFile(new URL('../worker.mjs', import.meta.url), 'utf8');
  const mf = new Miniflare(convertV4MiniflareOptions({
    modules: [
      {type:'ESModule', path:'probe.mjs', contents:probe},
      {type:'ESModule', path:'worker.mjs', contents:worker},
    ],
    // Exercise the production compatibility behavior before redirect:error
    // became available; all network traffic remains stubbed.
    compatibilityDate: '2025-12-10', durableObjects: {PROBE:'Probe'},
  }));
  try {
    for (const [mode, success, expectedCalls] of [
      ['/success', true, 5], ['/github-redirect', false, 2], ['/heartbeat-redirect', false, 5],
    ]) {
      const data = await (await mf.dispatchFetch(`https://probe.test${mode}`)).json();
      assert.equal(data.success, success, mode);
      assert.equal(data.calls.length, expectedCalls, mode);
      assert.ok(data.calls.every(c => c.redirect === 'manual'), mode);
      assert.ok(data.calls.every(c => ['api.github.com', 'hc-ping.com'].includes(c.host)), mode);
      if (mode === '/github-redirect') assert.ok(data.calls.every(c => c.host !== 'hc-ping.com'));
      assert.ok(!JSON.stringify(data.logs).includes('test-token'));
    }
  } finally { await mf.dispose(); }
});
