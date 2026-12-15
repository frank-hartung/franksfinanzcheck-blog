// Unabhängiger Taktgeber: nur die bestehenden Wachen nach längerer Funkstille
// starten. Kein direkter Artikel-Dispatch, kein beliebiges Repo/URL-Input.
const API = 'https://api.github.com/repos/frank-hartung/franksfinanzcheck-blog';
const TARGETS = Object.freeze([
  { file: 'slot-wache.yml', staleMs: 60 * 60_000, inputs: {} },
  { file: 'bot-watchdog.yml', staleMs: 2 * 60 * 60_000, inputs: { takt: 'triage' } },
]);
const COOLDOWN_MS = 40 * 60_000;
const TIMEOUT_MS = 3_000; // 7 HTTP calls max (including heartbeat): below Durable Object 30s block limit.

// Only fixed stage labels are logged; never retain or expose a cause or token.
class RequestDiagnostic extends Error {
  constructor(stage, type = 'other') {
    super('GitHub-Anfrage fehlgeschlagen');
    this.stage = stage;
    this.diagnosticType = type;
  }
}
const errorType = error => {
  const name = error && typeof error.name === 'string' ? error.name : '';
  return ['TypeError', 'SyntaxError', 'TimeoutError', 'AbortError'].includes(name) ? name : 'other';
};

async function request(fetchFn, token, path, options = {}) {
  // GitHub bearer tokens must not contain whitespace, control or non-ASCII
  // characters. Do not trim: silently changing a credential hides the cause.
  if (!/^[\x21-\x7e]+$/.test(token)) throw new RequestDiagnostic('token-format');
  let requestOptions;
  try {
    requestOptions = {
      ...options,
      headers: {
        'Accept': 'application/vnd.github+json',
        'Authorization': `Bearer ${token}`,
        'User-Agent': 'blog-automation-takt',
        'X-GitHub-Api-Version': '2022-11-28',
        ...(options.headers || {}),
      },
      signal: AbortSignal.timeout(TIMEOUT_MS),
      redirect: 'manual',
    };
    // Validate request creation before network I/O; discard the object and
    // never log its headers. fetch still receives the existing testable API.
    new Request(API + path, requestOptions);
  } catch (error) {
    throw new RequestDiagnostic('anfrage-vorbereitung', errorType(error));
  }
  let response;
  try {
    response = await fetchFn(API + path, requestOptions);
  } catch (error) {
    throw new RequestDiagnostic('fetch-aufruf', errorType(error));
  }
  // Manual redirects are never followed; 3xx remains a failure.
  if (!response.ok) throw new Error(`GitHub HTTP ${response.status}`);
  return response;
}

// Injectable I/O for deterministic tests. Last attempt is persisted BEFORE
// POST: even a timeout after GitHub accepted a request cannot cause a retry
// storm. An absent or failed reading never authorizes a dispatch.
export async function tick({ storage, fetchFn, token, now = Date.now(), log = console, dispatchEnabled = false }) {
  if (typeof token !== 'string' || !token.trim()) throw new Error('GITHUB_TOKEN fehlt');
  if (!Number.isFinite(now)) throw new Error('Uhrzeit ungültig');
  const results = [];
  for (const target of TARGETS) {
    let phase = 'workflow-abruf';
    try {
      const metaResponse = await request(fetchFn, token, `/actions/workflows/${target.file}`);
      phase = 'workflow-json';
      const meta = await metaResponse.json();
      if (meta.state !== 'active') throw new Error('Workflow nicht aktiv');
      phase = 'laufbuch-abruf';
      const runsResponse = await request(fetchFn, token,
        `/actions/workflows/${target.file}/runs?branch=main&per_page=50`);
      phase = 'laufbuch-json';
      const data = await runsResponse.json();
      if (!Array.isArray(data?.workflow_runs) || !Number.isSafeInteger(data.total_count) ||
          data.total_count < 0 || data.workflow_runs.length !== Math.min(50, data.total_count)) throw new Error('Laufbuch unlesbar');
      const runs = data.workflow_runs;
      for (const run of runs) {
        if (!run || run.head_branch !== 'main' || !run.status ||
            !Number.isFinite(Date.parse(run.created_at)) || Date.parse(run.created_at) > now + 60_000) {
          throw new Error('Laufbuch enthält ungültige oder fremde Läufe');
        }
      }
      // Queued/in_progress/waiting/pending und unbekannte Status bleiben
      // absichtlich ein Hindernis: keine parallele Heilung auf Verdacht.
      if (runs.some(run => run.status !== 'completed')) {
        results.push({ workflow: target.file, state: 'laufend' });
        continue;
      }
      const latest = Math.max(0, ...runs.map(run => Date.parse(run.created_at)));
      if (latest && now - latest < target.staleMs) {
        results.push({ workflow: target.file, state: 'frisch' });
        continue;
      }
      if (!dispatchEnabled) {
        results.push({ workflow: target.file, state: 'dispatch-kandidat' });
        continue;
      }
      phase = 'cooldown-lesen';
      const lastAttempt = await storage.get(target.file);
      if (lastAttempt !== undefined && (!Number.isFinite(lastAttempt) || now - lastAttempt < COOLDOWN_MS)) {
        results.push({ workflow: target.file, state: 'wartezeit' });
        continue;
      }
      phase = 'cooldown-schreiben';
      await storage.put(target.file, now);
      phase = 'dispatch';
      await request(fetchFn, token, `/actions/workflows/${target.file}/dispatches`, {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ ref: 'main', inputs: target.inputs }),
      });
      results.push({ workflow: target.file, state: 'dispatch-angenommen' });
    } catch (error) {
      // Keine Antworttexte von GitHub oder Token ausgeben.
      const message = error instanceof Error && /^(GitHub HTTP \d+|Workflow nicht aktiv|Laufbuch unlesbar|Laufbuch enthält ungültige oder fremde Läufe)$/.test(error.message)
        ? error.message : 'Transport- oder Speicherfehler';
      // Fixed phase and error-class allowlists make the failed operation
      // diagnosable without exposing request headers, URL, exception text or
      // response bodies. Unknown error names collapse to "other".
      const type = error instanceof RequestDiagnostic ? error.diagnosticType : errorType(error);
      const detail = error instanceof RequestDiagnostic ? { detail: error.stage } : {};
      results.push({ workflow: target.file, state: 'fehler', message, phase, type, ...detail });
    }
  }
  log.log(JSON.stringify({ component: 'blog-automation-takt', mode: dispatchEnabled ? 'aktiv' : 'beobachtung', results }));
  if (results.some(result => result.state === 'fehler')) throw new Error('Taktgeber: mindestens ein Workflow nicht geprüft oder ausgelöst');
  return results;
}

// Healthchecks-URL is a bearer credential. Fixed HTTPS host and UUID path
// prevent sending it to arbitrary hosts or following redirects. The heartbeat
// means only that the tick completed; it is NOT a GitHub workflow success.
export async function monitoredTick({ storage, fetchFn, token, heartbeatUrl, now = Date.now(), log = console, dispatchEnabled = false }) {
  if (typeof heartbeatUrl !== 'string' ||
      !/^https:\/\/hc-ping\.com\/[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i.test(heartbeatUrl)) {
    throw new Error('Monitoring fehlt oder ist ungültig');
  }
  const results = await tick({ storage, fetchFn, token, now, log, dispatchEnabled });
  try {
    const response = await fetchFn(heartbeatUrl, {
      method: 'POST', redirect: 'manual', signal: AbortSignal.timeout(TIMEOUT_MS),
    });
    if (!response.ok) throw new Error('heartbeat failed');
  } catch {
    // Never echo the secret URL, exception text or response body.
    throw new Error('Monitoring-Signal fehlgeschlagen');
  }
  return results;
}

export class Takt {
  constructor(state, env) { this.state = state; this.env = env; }
  async fetch() {
    // Ein einzelnes Objekt + Blockierung über die gesamte Messung und den
    // Dispatch verhindern parallele Ticks; Cooldown überlebt Neustarts.
    await this.state.blockConcurrencyWhile(() => monitoredTick({
      storage: this.state.storage, fetchFn: fetch, token: this.env.GITHUB_TOKEN,
      heartbeatUrl: this.env.HEALTHCHECKS_URL,
      dispatchEnabled: this.env.DISPATCH_ENABLED === 'true',
    }));
    return new Response(null, { status: 204 });
  }
}

export default {
  async scheduled(_event, env, ctx) {
    const id = env.TAKT.idFromName('einziger-takt');
    ctx.waitUntil(env.TAKT.get(id).fetch('https://takt.internal/tick').then(response => {
      if (!response.ok) throw new Error(`Taktgeber intern HTTP ${response.status}`);
    }));
  },
};
