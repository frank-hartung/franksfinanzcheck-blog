// Unabhängiger Taktgeber (D1-Freigabe 28.12.2026): zwei Aufgaben, keine
// weiteren. (1) Recovery-Takt: die bestehenden Wachen nach längerer
// Funkstille starten. (2) Exakte Slots: die zeitkritischen Workflows zu
// ihrem Plan-Slot dispatchen – mit Idempotenz-Schlüssel pro Slot, damit
// ein doppelter Cloudflare-Tick oder GitHubs verspäteter Cron keinen
// zweiten Lauf erzeugt. Kein beliebiges Repo/URL-Input, keine Artikel-
// Logik im Worker: Er startet nur Läufe, die Gates entscheiden im Repo.
const API = 'https://api.github.com/repos/frank-hartung/franksfinanzcheck-blog';
const TARGETS = Object.freeze([
  { file: 'slot-wache.yml', staleMs: 60 * 60_000, inputs: {} },
  { file: 'bot-watchdog.yml', staleMs: 2 * 60 * 60_000, inputs: { takt: 'triage' } },
]);
// Exakte Plan-Slots (UTC, identisch zu den GitHub-Crons der Workflows).
// Während der Shadow-Phase laufen beide Scheduler; der Worker erkennt
// einen schon vorhandenen Lauf am Slot und dispatcht dann nicht erneut.
// Erst nach 14 Tagen Shadow-Beleg werden die GitHub-Crons dieser
// Workflows abgeschaltet (siehe README „Dauerbetrieb“).
const PLANNED_TARGETS = Object.freeze([
  { file: 'content-engine-v2.yml', cron: '10 6 * * 1,3,5', inputs: {} },
  { file: 'content-engine-v2.yml', cron: '10 14 * * 1,3,5', inputs: {} },
  { file: 'content-engine-v2.yml', cron: '40 17 * * 1,3,5', inputs: {} },
  { file: 'kadenz-endkontrolle.yml', cron: '35 10,16,19,21 * * 1,3,5', inputs: {} },
  { file: 'blog-health-daily.yml', cron: '45 5 * * *', inputs: {} },
  { file: 'premium-governance.yml', cron: '15 5 * * 1', inputs: {} },
]);
const COOLDOWN_MS = 40 * 60_000;
const TIMEOUT_MS = 3_000; // 7 HTTP calls max (including heartbeat): below Durable Object 30s block limit.

export function plannedTargetsForCron(cron) {
  if (typeof cron !== 'string' || !cron) return [];
  return PLANNED_TARGETS.filter(target => target.cron === cron)
    .map(target => ({ ...target, inputs: { ...target.inputs } }));
}

// Idempotenz-Schlüssel eines Slots: SHA-256 über Workflow+Cron+Slotminute.
// Deterministisch (gleicher Slot -> gleicher Schlüssel, auch nach einem
// Worker-Neustart), kurz genug fürs Laufbuch und nicht rückrechenbar
// auf mehr als den Slot selbst – er ist kein Secret.
export async function slotKeyFor(file, cron, slotTime) {
  const slotMinute = Math.floor(slotTime / 60_000) * 60_000;
  const roh = `${file}|${cron}|${new Date(slotMinute).toISOString()}`;
  const digest = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(roh));
  const hex = [...new Uint8Array(digest)].map(b => b.toString(16).padStart(2, '0')).join('');
  return `slot-${hex.slice(0, 32)}`;
}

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

// Strikte Laufbuch-Lesung für die exakten Slots: derselbe Maßstab wie
// im Recovery-Takt (aktiver Workflow, nur main-Läufe, widerspruchsfreie
// erste Seite), aber als eigener Baustein, damit der bewährte Recovery-
// Pfad unverändert bleibt. Fehler tragen ihre Phase für die Diagnose.
async function liesLaufbuch(fetchFn, token, file, now) {
  let phase = 'workflow-abruf';
  try {
    const metaResponse = await request(fetchFn, token, `/actions/workflows/${file}`);
    phase = 'workflow-json';
    const meta = await metaResponse.json();
    if (meta.state !== 'active') throw new Error('Workflow nicht aktiv');
    phase = 'laufbuch-abruf';
    const runsResponse = await request(fetchFn, token,
      `/actions/workflows/${file}/runs?branch=main&per_page=50`);
    phase = 'laufbuch-json';
    const data = await runsResponse.json();
    if (!Array.isArray(data?.workflow_runs) || !Number.isSafeInteger(data.total_count) ||
        data.total_count < 0 || data.workflow_runs.length !== Math.min(50, data.total_count)) {
      throw new Error('Laufbuch unlesbar');
    }
    const runs = data.workflow_runs;
    for (const run of runs) {
      if (!run || run.head_branch !== 'main' || !run.status ||
          !Number.isFinite(Date.parse(run.created_at)) || Date.parse(run.created_at) > now + 60_000) {
        throw new Error('Laufbuch enthält ungültige oder fremde Läufe');
      }
    }
    return runs;
  } catch (error) {
    error.phase = phase;
    throw error;
  }
}

// Injectable I/O for deterministic tests. Last attempt is persisted BEFORE
// POST: even a timeout after GitHub accepted a request cannot cause a retry
// storm. An absent or failed reading never authorizes a dispatch.
export async function tick({ storage, fetchFn, token, now = Date.now(), log = console, dispatchEnabled = false, plannedCron = null, slotTime = null }) {
  if (typeof token !== 'string' || !token.trim()) throw new Error('GITHUB_TOKEN fehlt');
  if (!Number.isFinite(now)) throw new Error('Uhrzeit ungültig');
  const planned = plannedTargetsForCron(plannedCron);
  if (planned.length && !Number.isFinite(slotTime)) {
    throw new Error('Slot-Zeit ungültig – exakter Tick ohne Zeit dispatcht nie');
  }
  const results = [];
  if (planned.length) {
    // Exakter Slot-Tick: eigener Pfad, eigener Idempotenz-Raum
    // (`slot:<schluessel>`), keine Recovery-Ziele in diesem Tick.
    const slot = Math.floor(slotTime / 60_000) * 60_000;
    const slotIso = new Date(slot).toISOString();
    for (const target of planned) {
      let key = null;
      let phase = 'slot-schluessel';
      try {
        key = await slotKeyFor(target.file, target.cron, slot);
        const storageKey = `slot:${key}`;
        if (await storage.get(storageKey) !== undefined) {
          results.push({ workflow: target.file, state: 'slot-bereits-dispatcht', slot: slotIso, idempotency_key: key });
          continue;
        }
        phase = 'laufbuch-abruf';
        const runs = await liesLaufbuch(fetchFn, token, target.file, now);
        // Laufender Lauf oder schon vorhandener Lauf am Slot (GitHub-Cron
        // in der Shadow-Phase): nicht noch einmal dispatchen, aber den
        // Slot als belegt merken, damit ein späterer Tick desselben
        // Cron-Ereignisses nicht kippt.
        if (runs.some(run => run.status !== 'completed')) {
          await storage.put(storageKey, now);
          results.push({ workflow: target.file, state: 'slot-laufend', slot: slotIso, idempotency_key: key });
          continue;
        }
        if (runs.some(run => Date.parse(run.created_at) >= slot - 2 * 60_000)) {
          await storage.put(storageKey, now);
          results.push({ workflow: target.file, state: 'slot-schon-vorhanden', slot: slotIso, idempotency_key: key });
          continue;
        }
        if (!dispatchEnabled) {
          results.push({ workflow: target.file, state: 'slot-kandidat', slot: slotIso, idempotency_key: key });
          continue;
        }
        // Versuch vor dem POST dauerhaft speichern: Ein Timeout nach der
        // GitHub-Annahme darf keinen zweiten Dispatch desselben Slots
        // erzeugen (dieselbe Regel wie der Recovery-Cooldown).
        phase = 'slot-speichern';
        await storage.put(storageKey, now);
        phase = 'dispatch';
        await request(fetchFn, token, `/actions/workflows/${target.file}/dispatches`, {
          method: 'POST', headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            ref: 'main',
            inputs: {
              ...target.inputs,
              scheduled_for: slotIso,
              idempotency_key: key,
              dispatch_source: 'cloudflare-automation-takt',
            },
          }),
        });
        results.push({ workflow: target.file, state: 'slot-dispatch-angenommen', slot: slotIso, idempotency_key: key });
      } catch (error) {
        const message = error instanceof Error && /^(GitHub HTTP \d+|Workflow nicht aktiv|Laufbuch unlesbar|Laufbuch enthält ungültige oder fremde Läufe)$/.test(error.message)
          ? error.message : 'Transport- oder Speicherfehler';
        const type = error instanceof RequestDiagnostic ? error.diagnosticType : errorType(error);
        const detail = error instanceof RequestDiagnostic ? { detail: error.stage } : {};
        results.push({
          workflow: target.file, state: 'fehler', message,
          phase: error.phase || phase, type, ...detail,
          ...(key ? { slot: slotIso, idempotency_key: key } : {}),
        });
      }
    }
  } else {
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
  }
  log.log(JSON.stringify({ component: 'blog-automation-takt', mode: dispatchEnabled ? 'aktiv' : 'beobachtung', results }));
  if (results.some(result => result.state === 'fehler')) throw new Error('Taktgeber: mindestens ein Workflow nicht geprüft oder ausgelöst');
  return results;
}

// Healthchecks-URL is a bearer credential. Fixed HTTPS host and UUID path
// prevent sending it to arbitrary hosts or following redirects. The heartbeat
// means only that the tick completed; it is NOT a GitHub workflow success.
export async function monitoredTick({ storage, fetchFn, token, heartbeatUrl, now = Date.now(), log = console, dispatchEnabled = false, plannedCron = null, slotTime = null }) {
  if (typeof heartbeatUrl !== 'string' ||
      !/^https:\/\/hc-ping\.com\/[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i.test(heartbeatUrl)) {
    throw new Error('Monitoring fehlt oder ist ungültig');
  }
  const results = await tick({ storage, fetchFn, token, now, log, dispatchEnabled, plannedCron, slotTime });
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
  async fetch(request) {
    // Ein einzelnes Objekt + Blockierung über die gesamte Messung und den
    // Dispatch verhindern parallele Ticks; Cooldown überlebt Neustarts.
    // Cron und Slot-Zeit kommen ausschließlich aus dem Cron-Trigger
    // (interne URL-Parameter dieses Workers, keine externen Eingaben).
    const url = new URL(request?.url || 'https://takt.internal/tick');
    const plannedCron = url.searchParams.get('cron');
    const slotParam = Number(url.searchParams.get('slot'));
    await this.state.blockConcurrencyWhile(() => monitoredTick({
      storage: this.state.storage, fetchFn: fetch, token: this.env.GITHUB_TOKEN,
      heartbeatUrl: this.env.HEALTHCHECKS_URL,
      dispatchEnabled: this.env.DISPATCH_ENABLED === 'true',
      plannedCron,
      slotTime: Number.isFinite(slotParam) && slotParam > 0 ? slotParam : null,
    }));
    return new Response(null, { status: 204 });
  }
}

export default {
  async scheduled(event, env, ctx) {
    const id = env.TAKT.idFromName('einziger-takt');
    const cron = typeof event?.cron === 'string' ? event.cron : '';
    const slotTime = Number.isFinite(event?.scheduledTime) ? event.scheduledTime : null;
    const params = new URLSearchParams();
    if (cron) params.set('cron', cron);
    if (slotTime !== null) params.set('slot', String(slotTime));
    const query = params.toString();
    ctx.waitUntil(env.TAKT.get(id).fetch(`https://takt.internal/tick${query ? `?${query}` : ''}`).then(response => {
      if (!response.ok) throw new Error(`Taktgeber intern HTTP ${response.status}`);
    }));
  },
};
