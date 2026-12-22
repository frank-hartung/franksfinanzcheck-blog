# Externer Wiederanlauf der Blog-Wachen

**Status: vorbereitet, nicht deployt und nicht produktiv nachgewiesen.** Dieser
separate Cloudflare Worker ergänzt GitHub-Cron, ersetzt ihn nicht. Alle 20
Minuten prüft er anhand des GitHub-Laufbuchs sechs Ziele und holt verpasste
Soll-Termine per `workflow_dispatch` auf `main` nach – und nur mit
`DISPATCH_ENABLED = "true"`. Standard ist der Beobachtungsmodus: Er
protokolliert `dispatch-kandidat`, verbraucht keinen Cooldown und löst keinen
GitHub-Workflow aus.

## Warum: GitHub-Cron ist unzuverlässig (Befund PR #1514)

GitHub liefert Scheduled-Runs bei ~30+ Cron-Workflows im Repo mit
Stundenverzögerung oder gar nicht (bot-watchdog verlor ~85 % der Auslösungen;
blog-health-daily, faktenfrische und bestand-regression-wache kamen bis +12 h
verspätet oder gar nicht). Ursache ist plattformseitig und nicht durch
Repo-Code behebbar. Dieser Worker holt die Soll-Termine nach, statt GitHub-Cron
zu ersetzen: Er löst einen `workflow_dispatch` aus, **sobald der Soll-Termin
(Cron) verstrichen ist, die Gnadenfrist abgelaufen ist und GitHub den Slot
nicht selbst belegt hat**. Ein später GitHub-Lauf wird erkannt und nicht
dupliziert.

## Ziele und Soll-Termine (UTC)

| Ziel | Workflow | Soll (Cron) | Gnadenfrist | Totalschutz |
|---|---|---|---|---|
| Slot-Wache | `slot-wache.yml` | `*/20 * * * *` | 15 min | 60 min |
| Bot-Watchdog (Triage) | `bot-watchdog.yml` | `5 * * * *` | 50 min | 120 min |
| Bot-Watchdog (Voll) | `bot-watchdog.yml` | `30 8 * * *` | 3 h | 30 h |
| Blog-Health (täglich) | `blog-health-daily.yml` | `45 5 * * *` | 3 h | 30 h |
| Faktenfrische | `faktenfrische.yml` | `40 4 * * *` | 3 h | 30 h |
| Bestands-Regression | `bestand-regression-wache.yml` | `17 5 * * *` | 3 h | 30 h |

**Modell je Tick und Ziel:**

1. **Laufend/queued/wartend** → kein Eingriff (keine parallele Heilung auf
   Verdacht, auch bei hängenden Läufen).
2. **GitHub hat den Slot bedient** (abgeschlossener Lauf mit
   `created_at` ≥ Soll-Termin, auch verspätet) → `frisch`, kein Eingriff.
3. **Innerhalb der Gnadenfrist** nach dem Soll-Termin und kein
   Totalausfall → `wartet` (GitHub darf den Slot noch verspätet bedienen).
4. **Soll-Termin verpasst** (Gnadenfrist abgelaufen) **oder** Totalausfall
   (kein Lauf seit Totalschutz) → Dispatch-Kandidat; im Schreibmodus
   `workflow_dispatch` mit den Inputs des Ziels (bot-watchdog: `takt=triage`
   bzw. `takt=voll`).

Die Slot-Wache entscheidet selbst anhand ihrer bestehenden Quote,
Gnadenfristen und Qualitätsgates, ob ein Content-Workflow nachzuholen ist. Es
werden keine Artikel direkt veröffentlicht und kein historischer Tag
rückdatiert.

## Schutz und Grenzen

- Feste Repository-/Workflow-Allowlist, kein HTTP-Endpunkt und kein vom Aufrufer
  wählbares Ziel. Separater Worker: bestehende produktive Worker unverändert.
  Dieser Worker ist **bewusst nicht** in `worker-deploy.yml` enthalten (deren
  Zugangskette ist auf KV/D1-Worker auditiert). Sein eigener Deploy-Weg
  `automation-takt-deploy.yml` ist dispatch-only, freigabepflichtig
  (`cloudflare-produktion`) und über den Registry-Eintrag `nur_manuell`
  gegen automatische Deploys gesperrt.
- Ausgehende Anfragen folgen keinen Weiterleitungen: `redirect: manual` wird
  von Workers unterstützt; jede 3xx-Antwort gilt als Fehler. Das schützt auch
  GitHub-Token und Healthchecks-URL vor Weitergabe an ein Redirect-Ziel.
  Neben Node-Tests prüft CI die Request-Erzeugung im echten workerd.
- Aktiver Workflow und lesbares Laufbuch auf `main` sind Voraussetzung; Fehler,
  deaktivierte Workflows oder ungültige Antworten führen nicht zu Dispatches.
  Der Worker prüft die erste Seite (bis zu 50 Läufe); ein Widerspruch zur
  gemeldeten Gesamtzahl macht die Seite unbrauchbar. Laufende/queued/wartende
  Läufe auf dieser Seite unterdrücken eine Auslösung, auch wenn sie hängen.
  Die interne Slot-Wache prüft das vollständige Laufbuch des UTC-Tags; bei
  mehr als 100 Runs oder fremden Branches bleibt die betroffene Linie blind.
  Ein abgeschlossener roter Lauf zählt als Lauf, nicht als Erfolg.
- Ein einzelnes Durable Object serialisiert Ticks. Ein vor dem POST dauerhaft
  gespeicherter 40-Minuten-Cooldown begrenzt Duplikate selbst bei unklarem
  POST-Ergebnis. GitHub-Cron kann trotzdem gleichzeitig oder verspätet starten;
  die vorhandenen GitHub-Concurrency-Gruppen und Gates bleiben erforderlich.
- Der Worker sendet nach einem vollständig geprüften Tick ein Signal an einen
  unabhängigen Healthchecks.io-Check. Die geheime URL muss als
  `HEALTHCHECKS_URL` gesetzt sein; bei fehlender/ungültiger URL startet er
  keine GitHub-Auslösung. Der Check alarmiert auch, wenn Cloudflare ausfällt.
  Das Signal beweist weder erfolgreichen Abschluss noch inhaltlichen Erfolg
  der GitHub-Läufe. Deren Alter und Ergebnis bleiben getrennt zu überwachen.
  Cloudflare Cron, GitHub-Queue und Workflow-Fehler bleiben externe Risiken.
- Dieser Takt ersetzt weder menschliche Quellen- und Rechtsprüfung noch die
  Publikationsgates der Workflows. Rote/gesperrte Kandidaten bleiben gesperrt.
- Durable Objects/Workers und Cron können Kontingente oder Kosten verursachen;
  vor Aktivierung im eigenen Cloudflare-Konto Tarif und Limits prüfen.

## Freigabe und Inbetriebnahme

1. **Vorabprüfung:** Änderungen reviewen und auf `main` integrieren. Alle
   sechs Ziele müssen aktiv sein und `workflow_dispatch` unterstützen. Bei
   Healthchecks.io vorab einen dedizierten Check mit 20 Minuten Intervall,
   z. B. 40 Minuten Toleranz und verifiziertem Alarmempfänger anlegen.
2. **Beobachtung freigeben:** Im autorisierten Cloudflare-Konto Tarif und
   Durable-Object-/Cron-Kontingent prüfen. Für diese Phase reicht ein
   Fine-grained GitHub-Token mit **Actions: Read** für genau dieses Repository.
   **Deploy ausschließlich repo-gouverniert** (M-14): Workflow
   „Automation-Takt deployen" (`automation-takt-deploy.yml`, nur
   `workflow_dispatch` auf `main`) führt Tests, Strukturprüfung und
   `wrangler deploy` mit der gepinnten Wrangler-Version aus und verlangt die
   Freigabe im Environment `cloudflare-produktion`. Lokal kann jederzeit ein
   schreibfreier Trockenlauf gemacht werden:

   ```sh
   python3 scripts/manifest_guard.py
   npm ci --ignore-scripts --no-audit --no-fund --prefix tools/wrangler
   WRANGLER_SEND_METRICS=false tools/wrangler/node_modules/.bin/wrangler deploy \
     --config cloudflare/automation-takt/wrangler.toml --dry-run
   ```

   Der Dry-Run schreibt nichts ins Cloudflare-Konto. Der erste Deploy-Lauf
   erfolgt mit `DISPATCH_ENABLED = "false"` aus `wrangler.toml`. Secrets
   werden bevorzugt repo-gouverniert als Environment-Secrets von
   `cloudflare-produktion` hinterlegt – der Deploy-Lauf setzt sie dann
   selbst (Werte laufen nur durch eine `printf`-Pipe in Wrangler, nie durch
   Logs, Argumente oder Step Summaries):

   - `AUTOMATION_TAKT_GITHUB_TOKEN` – Fine-grained PAT (Phase 2: **Actions:
     Read**), wird als Worker-Secret `GITHUB_TOKEN` gesetzt;
   - `AUTOMATION_TAKT_HEALTHCHECKS_URL` – `https://hc-ping.com/<UUID>`, wird
     als Worker-Secret `HEALTHCHECKS_URL` gesetzt.

   Alternativ (einmalige Anlage von Hand, ebenfalls nach M-14 aus der
   Repository-Wurzel mit der gepinnten Wrangler-Version):

   ```sh
   tools/wrangler/node_modules/.bin/wrangler secret put GITHUB_TOKEN \
     --config cloudflare/automation-takt/wrangler.toml
   tools/wrangler/node_modules/.bin/wrangler secret put HEALTHCHECKS_URL \
     --config cloudflare/automation-takt/wrangler.toml
   ```

   Die Ping-URL und der Token sind Secrets: nie in Git, Chat,
   Kommandoargumenten, Shell-History oder Logs erfassen. Ein Erstdeploy ohne
   Secrets ist fail-closed (fehlerhafte Ticks, aber kein GitHub-Dispatch).
3. **Beobachtung abnehmen:** Mindestens zwei aufeinanderfolgende Cron-Ticks
   anhand von Worker-Version, UTC-Zeit, Logmodus `beobachtung`, GitHub-Laufbuch
   und Healthchecks-Pings abgleichen. Bei natürlicher Funkstille muss
   `dispatch-kandidat` sichtbar sein, ohne Worker-Dispatch. Den Alarm
   kontrolliert testen: nach dem ersten Ping den dedizierten Check ohne
   Pings über Intervall plus Toleranz laufen lassen, Zustellung dokumentieren
   und anschließend die Rückkehr zu erfolgreichen Pings prüfen. Der
   Healthcheck darf nicht alleiniger Nachweis für erfolgreiche GitHub-Runs
   sein; fehlende, hängende und rote Läufe separat überwachen.
4. **Schreibphase gesondert freigeben:** Erst nach der Beobachtungsabnahme den
   lesenden Token durch einen Token mit **Actions: Read and write** für genau
   das Repository ersetzen (Environment-Secret `AUTOMATION_TAKT_GITHUB_TOKEN`
   aktualisieren und erneut deployen, oder `wrangler secret put`). Einen
   zeitlich begrenzten Wiederanlauftest mit Rufbereitschaft vereinbaren.
   `DISPATCH_ENABLED = "true"` nur in dieser Freigabe per geprüftem PR nach
   `wrangler.toml` eintragen und mit einem Deploy-Lauf ausrollen. Natürliche
   Funkstille abwarten oder den Ausfall in einer getrennten Testumgebung
   nachstellen; produktive Wachen nicht eigens deaktivieren.
   `dispatch-angenommen` mit GitHub-Run-ID, `main`, korrektem
   Input und erfolgreichem Abschluss abgleichen. Prüfen, dass im
   Cooldown-Fenster kein weiterer Worker-Dispatch erfolgt und die
   Publikationsgates unverändert greifen.
5. **Dauerbetrieb entscheiden:** Worker-Version, Zeitstempel, Alarmzustellung,
   GitHub-Run-Links, verantwortliche Person und Token-Ablauf dokumentieren.
   Fehlende Evidenz oder ein Fehler im Test bedeutet zurück in Beobachtung,
   kein aktiver Dauerbetrieb. Nach einem Rollback auch den Token auf einen
   lesenden Zugang zurückstufen; Cron- und Konfigurationsänderungen können
   verzögert wirksam werden.

## Umschaltung: GitHub-Cron abschalten (erst nach Stufe 5)

Solange `schedule:` und Takt nebeneinander laufen, kann ein sehr später
GitHub-Lauf einen bereits nachgeholten Slot doppeln. Nach abgenommenem
Dauerbetrieb in **einem** PR:

1. `schedule:`-Block in `bot-watchdog.yml`, `blog-health-daily.yml`,
   `faktenfrische.yml` und `bestand-regression-wache.yml` entfernen
   (`workflow_dispatch` bleibt).
2. Für diese Ziele `graceMs` in `worker.mjs` auf `0` setzen, sonst starten die
   Tagesläufe dauerhaft erst 3 Stunden nach Soll.
3. Abhängigkeiten von der Cron-Zeile mitziehen:
   `scripts/faktenfrische_kapazitaet.py` liest den Takt aus `faktenfrische.yml`;
   `bot-watchdog.yml` wertet `github.event.schedule` aus. Volle Testsuite laufen
   lassen.

Danach gibt es für diese vier Workflows **keinen Rückfall auf GitHub-Cron**:
Fällt Cloudflare oder der Token aus, läuft nichts, bis jemand auf den
Healthchecks-Alarm reagiert. `slot-wache.yml` behält ihren Cron.

## Warum nur ein Cron Trigger

Cloudflare Free erlaubt 5 Cron Trigger je **Konto**; `newsletter-worker` (4) und
`klick-zaehler` (1) belegen laut Konfiguration bereits so viele. Deshalb liegen
die Soll-Zeiten in `TARGETS` (`worker.mjs`) und nicht einzeln in `[triggers]`.

## Rückbau / Störung

Zum Stoppen weiterer GitHub-Auslösungen `DISPATCH_ENABLED = "false"`
deployen (Beobachtung bleibt aktiv). Bei akutem Risiko zusätzlich zuerst
den Schreibtoken widerrufen; ein Deploy stoppt keinen bereits angenommenen
GitHub-Run. Zum vollständigen Rückbau den
Cron in der Worker-Konfiguration entfernen und erneut deployen oder den Worker
über das Cloudflare-Dashboard deaktivieren; zusätzlich den GitHub-Token
widerrufen. GitHub-eigene Schedules bleiben bestehen. Bei 401/403 Token/Rechte,
bei 404 Repository/Workflow, bei 422 Dispatch-Fähigkeit und bei 429/5xx den
API-/Plattformzustand prüfen. Keine unkontrollierten Wiederholungen starten.
Ein seit langem wartender GitHub-Lauf muss zuerst untersucht werden – die
Wache erzeugt absichtlich keine zusätzlichen Runs solange er aktiv ist.

Lokal ohne Zugang: `node --test cloudflare/automation-takt/test/worker.test.mjs`,
nach `npm ci --ignore-scripts` in `cloudflare/automation-takt` zusätzlich
`node --test test/workerd.test.mjs`, sowie
`python3 -m unittest scripts.tests.test_slot_wache scripts.tests.test_worker_deploy_vorbereiten`.
