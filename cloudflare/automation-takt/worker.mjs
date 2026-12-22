// Unabhängiger Taktgeber: startet die kritischen Wachen nach längerer
// Funkstille oder – präziser – dann, wenn ihr SOLL-Termin (Cron) verstrichen
// ist und GitHub ihn nicht selbst bedient hat. Kein direkter Artikel-Dispatch,
// kein beliebiges Repo/URL-Input.
//
// Hintergrund (Befund „Blogautomatik dauerhaft beheben", PR #1514): GitHubs
// eigener Scheduler liefert bei ~30+ Cron-Workflows im Repo nur unzuverlässig
// (Queue-Überlauf). Gemessen am 08.12.2026 entfielen ~85 % der bot-watchdog-
// Auslösungen, blog-health-daily / faktenfrische / bestand-regression-wache
// kamen bis +12 h verspätet oder gar nicht. Dieser Worker ersetzt GitHub-Cron
// nicht vollständig, entlastet ihn aber: Er ruft `workflow_dispatch` zum
// Soll-Termin auf, sobald GitHub den Slot nicht selbst belegt hat.
//
// Modell je Ziel (TARGETS):
//   · sched      = jüngster Soll-Termin (Cron) ≤ jetzt (UTC)
//   · ranForSlot = ein abgeschlossener Lauf auf main begann ≥ sched
//                 → GitHub hat den Slot bedient (auch verspätet) → „frisch"
//   · sonst, wenn (jetzt − sched) < graceMs → „wartet" (GitHub darf den Slot
//     noch verspätet bedienen; wir drängen nicht)
//   · sonst → Dispatch-Kandidat (Soll-Termin verpasst). Im Schreibmodus wird
//     nach Cooldown geprüft und ein `workflow_dispatch` abgesetzt.
//   · Sicherheitsnetz: fehlt jeder Lauf oder ist (jetzt − letzter Lauf) ≥
//     staleMs, wird ebenfalls ausgelöst (Totalausfall / falscher Cron).
// Ein GitHub-Lauf, der VOR dem Dispatch eintrifft, wird nicht dupliziert. Kommt
// er erst danach (GitHub war bis +12 h spät), läuft der Workflow zweimal – das
// endet erst, wenn sein `schedule:`-Block entfällt (README, Umschaltung).
// Grenze: Trifft ein Soll-Termin auf das 20-Minuten-Raster (slot-wache */20),
// beginnt die Gnadenfrist bei jedem Termin neu; dort greift erst staleMs.

const API = 'https://api.github.com/repos/frank-hartung/franksfinanzcheck-blog';
// Schreibzugriff für genau dieses Repository (fein-granulares PAT, Actions:
// write). In Beobachtung reicht Actions: read.
const TARGETS = Object.freeze([
  // Content-Linie: zieht verpasste Engine-/Kadenz-Slots nach (Netz Nr. 4).
  // Alle 20 min; bei Funkstille spätestens nach ~60 min wieder anwerfen.
  { id: 'slot-wache', file: 'slot-wache.yml', inputs: {},
    schedule: '*/20 * * * *', graceMs: 15 * 60_000, staleMs: 60 * 60_000, cover: 'jeder' },
  // Stündlicher Ausfall-Takt des Bot-Watchdogs (read-only, triage). Trägt
  // u. a. #1503 (auto-close nach grünem Deploy) – darf nicht verstummen.
  { id: 'bot-watchdog-triage', file: 'bot-watchdog.yml', inputs: { takt: 'triage' },
    schedule: '5 * * * *', graceMs: 50 * 60_000, staleMs: 120 * 60_000, cover: 'jeder' },
  // Täglicher Voll-Lauf des Bot-Watchdogs (Reserve/Health-Commits). Nur als
  // voll aufgelöste Läufe decken diesen Slot – der stündliche triage-Lauf
  // darf ihn nicht verdecken (siehe botWatchdogModus).
  { id: 'bot-watchdog-voll', file: 'bot-watchdog.yml', inputs: { takt: 'voll' },
    schedule: '30 8 * * *', graceMs: 3 * 3600_000, staleMs: 30 * 3600_000, cover: 'voll' },
  // Tägliche Blog-Gesundheit (07:45 MESZ). Soll 05:45 UTC.
  { id: 'blog-health-daily', file: 'blog-health-daily.yml', inputs: {},
    schedule: '45 5 * * *', graceMs: 3 * 3600_000, staleMs: 30 * 3600_000, cover: 'jeder' },
  // Faktenfrische Bestand (06:40 MESZ). Soll 04:40 UTC. Reine
  // Transportdiagnose-Läufe decken den Slot nicht (cover: 'ohne-diagnose').
  { id: 'faktenfrische', file: 'faktenfrische.yml', inputs: {},
    schedule: '40 4 * * *', graceMs: 3 * 3600_000, staleMs: 30 * 3600_000, cover: 'ohne-diagnose' },
  // Bestands-Regressionswache (07:17 MESZ). Soll 05:17 UTC.
  { id: 'bestand-regression-wache', file: 'bestand-regression-wache.yml', inputs: {},
    schedule: '17 5 * * *', graceMs: 3 * 3600_000, staleMs: 30 * 3600_000, cover: 'jeder' },
]);
const COOLDOWN_MS = 40 * 60_000;
// Pro Anfrage Timeout; im Worst Case 19 Anfragen (6× Meta + 6× Laufbuch +
// bis zu 6 Dispatches + Heartbeat) → bleibt weit unter der 30-Sekunden-Grenze
// des blockierenden Durable-Object-Ticks.
const TIMEOUT_MS = 1_500;

// ---------------------------------------------------------------------------
// Cron-Auswertung (nur die im Repo verwendeten Konstrukte: *, Liste, Bereich,
// Schritt). UTC, da GitHub-Cron und workflow-Runs UTC sind.
// ---------------------------------------------------------------------------
function parseCronField(field, min, max) {
  if (field === '*') return null; // null = „jeder Wert erlaubt"
  const allowed = new Set();
  for (const part of field.split(',')) {
    let step = 1;
    let spec = part;
    if (part.includes('/')) {
      const [base, s] = part.split('/');
      step = Number.parseInt(s, 10);
      if (!Number.isInteger(step) || step < 1) throw new Error('Ungültiger Cron-Schritt');
      spec = base === '*' ? `${min}-${max}` : base;
    }
    if (spec.includes('-')) {
      const [lo, hi] = spec.split('-').map(x => Number.parseInt(x, 10));
      if (!Number.isInteger(lo) || !Number.isInteger(hi) || lo < min || hi > max || lo > hi) {
        throw new Error('Ungültiger Cron-Bereich');
      }
      for (let v = lo; v <= hi; v += step) allowed.add(v);
    } else {
      const v = Number.parseInt(spec, 10);
      if (!Number.isInteger(v) || v < min || v > max) throw new Error('Ungültiger Cron-Wert');
      // Einzelwert MIT Schritt (z. B. „5/15") → 5, 20, 35, 50 …
      if (part.includes('/')) {
        for (let x = v; x <= max; x += step) allowed.add(x);
      } else {
        allowed.add(v);
      }
    }
  }
  return allowed;
}

function cronMatches(date, minute, hour, dom, month, dow) {
  if (minute && !minute.has(date.getUTCMinutes())) return false;
  if (hour && !hour.has(date.getUTCHours())) return false;
  if (month && !month.has(date.getUTCMonth() + 1)) return false;
  // DOM/DOW: Vixie-Semantik – sind BEIDE eingeschränkt, genügt eines von
  // beiden (OR); ist eines '*', gilt nur die andere Bedingung.
  if (dom && dow) {
    if (!(dom.has(date.getUTCDate()) || dow.has(date.getUTCDay()))) return false;
  } else {
    if (dom && !dom.has(date.getUTCDate())) return false;
    if (dow && !dow.has(date.getUTCDay())) return false;
  }
  return true;
}

// Jüngster Zeitpunkt ≤ now, der dem Cron-Ausdruck entspricht – oder null,
// falls innerhalb von 400 Tagen kein Treffer liegt (praktisch nie).
export function previousCronOccurrence(expr, now = Date.now()) {
  const parts = String(expr).trim().split(/\s+/);
  if (parts.length !== 5) throw new Error('Ungültiger Cron-Ausdruck');
  const [minStr, hourStr, domStr, monthStr, dowStr] = parts;
  const minute = parseCronField(minStr, 0, 59);
  const hour = parseCronField(hourStr, 0, 23);
  const dom = parseCronField(domStr, 1, 31);
  const month = parseCronField(monthStr, 1, 12);
  const dow = parseCronField(dowStr, 0, 6);
  const t = new Date(now);
  t.setUTCSeconds(0, 0); // Slots sind minutengenau; Sekunden nur Rauschen.
  const limit = now - 400 * 24 * 60 * 60 * 1000;
  while (t.getTime() >= limit) {
    if (cronMatches(t, minute, hour, dom, month, dow)) return new Date(t);
    t.setTime(t.getTime() - 60 * 1000);
  }
  return null;
}

// ---------------------------------------------------------------------------
// Slot-Deckung: WELCHER Lauf deckt WELCHEN Soll-Termin?
// ---------------------------------------------------------------------------
// Ein Workflow kann mehrere Takte haben (bot-watchdog: stündliche triage +
// täglicher voll). Beide Ziele lesen dasselbe Laufbuch – ohne Zuordnung würde
// ein stündlicher triage-Lauf den Tages-Voll-Lauf als erledigt erscheinen
// lassen und der verpasste Voll-Slot würde nie nachgeholt. Die betroffenen
// Workflows tragen dazu einen Marker im run-name (siehe .github/workflows/):
//   "Bot-Watchdog · takt=<auto|triage|voll> · cron=<cron|manuell>"
//   "Faktenfrische · diagnose=<true|false>"
// Die Auflösung bildet die Takt-Logik des Workflows („Takt bestimmen") EXAKT
// ab: takt=triage → triage; takt=voll → voll; takt=auto + cron 5 * * * * →
// triage; takt=auto + jede andere cron (auch manuell, case "*") → voll.
// Läufe OHNE Marker (Altbestand vor Einführung) bleiben „unbekannt".
function botWatchdogModus(run) {
  for (const feld of [run?.name, run?.display_title]) {
    if (typeof feld !== 'string' || !feld) continue;
    const takt = /\btakt=(auto|triage|voll)\b/.exec(feld)?.[1];
    if (!takt) continue;
    if (takt === 'triage') return 'triage';
    if (takt === 'voll') return 'voll';
    const cron = /\bcron=(.+?)\s*$/.exec(feld)?.[1]?.trim();
    if (!cron) continue;
    return cron === '5 * * * *' ? 'triage' : 'voll';
  }
  return null;
}

function faktenfrischeIstDiagnose(run) {
  for (const feld of [run?.name, run?.display_title]) {
    if (typeof feld !== 'string' || !feld) continue;
    const m = /\bdiagnose=(true|false)\b/.exec(feld);
    if (m) return m[1] === 'true';
  }
  return false;
}

// Deckungsregeln je Ziel, fail-safe in die richtige Richtung:
//   'jeder'          jeder Lauf deckt (Ziel ohne Teilmodi; unbekannt deckt)
//   'voll'           nur als voll aufgelöste Läufe; unbekannt deckt NICHT –
//                    lieber ein überflüssiger Voll-Lauf als ein fehlender
//   'ohne-diagnose'  jeder Lauf außer diagnose=true; unbekannt deckt
function decktSlot(target, run) {
  if (target.cover === 'voll') return botWatchdogModus(run) === 'voll';
  if (target.cover === 'ohne-diagnose') return !faktenfrischeIstDiagnose(run);
  return true;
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
        results.push({ workflow: target.id, state: 'laufend' });
        continue;
      }
      const sched = previousCronOccurrence(target.schedule, now);
      const schedMs = sched ? sched.getTime() : 0;
      let latest = 0;
      let ranForSlot = false;
      for (const run of runs) {
        const t = Date.parse(run.created_at);
        if (t > latest) latest = t;
        // Nur wer den Slot auch tatsächlich erfüllt hat, deckt ihn: der
        // Tages-Voll-Lauf braucht einen als voll aufgelösten Lauf, die
        // Faktenfrische keinen reinen Diagnose-Lauf (decktSlot).
        if (sched && t >= schedMs && decktSlot(target, run)) ranForSlot = true;
      }
      // GitHub hat den Soll-Termin bedient (auch verspätet) → kein Eingriff.
      if (ranForSlot) {
        results.push({ workflow: target.id, state: 'frisch' });
        continue;
      }
      const sinceSlot = sched ? now - schedMs : Infinity;
      const sinceLatest = latest ? now - latest : Infinity;
      const silenceBreach = !sched || !latest || sinceLatest >= target.staleMs;
      // Noch innerhalb der Gnadenfrist nach dem Soll-Termin und kein
      // Totalausfall → GitHub darf den Slot noch verspätet bedienen.
      if (sinceSlot < target.graceMs && !silenceBreach) {
        results.push({ workflow: target.id, state: 'wartet' });
        continue;
      }
      if (!dispatchEnabled) {
        results.push({ workflow: target.id, state: 'dispatch-kandidat' });
        continue;
      }
      phase = 'cooldown-lesen';
      const lastAttempt = await storage.get(target.id);
      if (lastAttempt !== undefined && (!Number.isFinite(lastAttempt) || now - lastAttempt < COOLDOWN_MS)) {
        results.push({ workflow: target.id, state: 'wartezeit' });
        continue;
      }
      phase = 'cooldown-schreiben';
      await storage.put(target.id, now);
      phase = 'dispatch';
      await request(fetchFn, token, `/actions/workflows/${target.file}/dispatches`, {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ ref: 'main', inputs: target.inputs }),
      });
      results.push({ workflow: target.id, state: 'dispatch-angenommen' });
    } catch (error) {
      // Keine Antworttexte von GitHub oder Token ausgeben.
      const message = error instanceof Error && /^(GitHub HTTP \d+|Workflow nicht aktiv|Laufbuch unlesbar|Laufbuch enthält ungültige oder fremde Läufe)$/.test(error.message)
        ? error.message : 'Transport- oder Speicherfehler';
      // Fixed phase and error-class allowlists make the failed operation
      // diagnosable without exposing request headers, URL, exception text or
      // response bodies. Unknown error names collapse to "other".
      const type = error instanceof RequestDiagnostic ? error.diagnosticType : errorType(error);
      const detail = error instanceof RequestDiagnostic ? { detail: error.stage } : {};
      results.push({ workflow: target.id, state: 'fehler', message, phase, type, ...detail });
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
