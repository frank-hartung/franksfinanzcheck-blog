# Externer Wiederanlauf der Blog-Wachen

**Status: vorbereitet, nicht deployt und nicht produktiv nachgewiesen.** Dieser
separate Cloudflare Worker ergänzt GitHub-Cron, ersetzt ihn nicht. Alle 20
Minuten prüft er anhand des GitHub-Laufbuchs die Slot-Wache und den stündlichen
Bot-Watchdog. Er startet nur bei mindestens 60 bzw. 120 Minuten ohne Lauf einen
`workflow_dispatch` auf `main`. Der Watchdog bekommt `takt=triage`; die
Slot-Wache entscheidet selbst anhand ihrer bestehenden Quote, Gnadenfristen und
Qualitätsgates, ob ein Content-Workflow nachzuholen ist. Es werden keine Artikel
direkt veröffentlicht und kein historischer Tag rückdatiert.

## Schutz und Grenzen

- Feste Repository-/Workflow-Allowlist, kein HTTP-Endpunkt und kein vom Aufrufer
  wählbares Ziel. Separater Worker: bestehende produktive Worker unverändert.
- Aktiver Workflow und lesbares Laufbuch auf `main` sind Voraussetzung; Fehler,
  deaktivierte Workflows oder ungültige Antworten führen nicht zu Dispatches.
  Laufende/queued/wartende Läufe unterdrücken eine Auslösung, auch wenn sie
  hängen. Ein abgeschlossener roter Lauf zählt als Lauf, nicht als Erfolg.
- Ein einzelnes Durable Object serialisiert Ticks. Ein vor dem POST dauerhaft
  gespeicherter 40-Minuten-Cooldown begrenzt Duplikate selbst bei unklarem
  POST-Ergebnis. GitHub-Cron kann trotzdem gleichzeitig oder verspätet starten;
  die vorhandenen GitHub-Concurrency-Gruppen und Gates bleiben erforderlich.
- Ausfall des Cloudflare-Takts oder des GitHub-API-Zugangs kann nicht durch
  diesen Worker selbst zuverlässig alarmiert werden. Ein **unabhängiges**
  Monitoring der Worker-Fehler und des Alters der GitHub-Läufe ist Pflicht.
  Logs belegen höchstens eine angenommene Auslösung, nicht den Erfolg des Runs.
  Cloudflare Cron, GitHub-Queue und Workflow-Fehler bleiben externe Risiken.
- Dieser Takt ersetzt weder die täglichen Faktenfrische-/Health-Läufe noch
  menschliche Quellen- und Rechtsprüfung. Die Slot-Wache ist an Ruhetagen
  absichtlich ohne Nachhol-Dispatch. Rote/gesperrte Kandidaten bleiben gesperrt.
- Durable Objects/Workers und Cron können Kontingente oder Kosten verursachen;
  vor Aktivierung im eigenen Cloudflare-Konto Tarif und Limits prüfen.

## Freigabe und Inbetriebnahme

1. Änderungen reviewen, Tests und PR prüfen, auf `main` integrieren. GitHub
   Actions müssen für beide genannten Workflow-Dateien aktiviert und dispatchbar
   sein. Kein Secret in Git, Chat, Shell-History oder Log schreiben.
2. Betreiberseitig einen eng begrenzten GitHub-Zugang für **dieses eine Repo**
   einrichten: Fine-grained Token mit Repository-Berechtigung **Actions: Read
   and write** (Laufbuch lesen und Workflow dispatchen). Ablauf und Rotation
   überwachen; ein ungeeigneter Token darf nicht als funktionsfähig gelten.
3. Betreiberseitig mit autorisiertem Cloudflare-Konto und installiertem
   Wrangler vorbereiten; Secret ausschließlich interaktiv setzen:

   ```sh
   cd cloudflare/automation-takt
   npx wrangler deploy --dry-run
   npx wrangler secret put GITHUB_TOKEN
   npx wrangler deploy
   ```

   Die letzten beiden Befehle verändern Cloudflare und aktivieren den Cron;
   nur mit Betriebsfreigabe ausführen. Wrangler- und Konto-Version/DO-Tarif
   im eigenen Umfeld prüfen. Kein Tokenwert als Argument übergeben.
4. Worker-Logs und GitHub-Laufbücher unabhängig kontrollieren. Zunächst einen
   manuellen `workflow_dispatch` der beiden Wachen verifizieren; danach einen
   echten Scheduler-Ausfall unter kontrollierten Bedingungen nachstellen und
   prüfen: ein Dispatch, `main`, korrekter Input, erfolgreicher Abschluss,
   kein Doppel-Dispatch und keine Änderungen außerhalb bestehender Gates.
   Cloudflare-Cron-Änderungen können verzögert wirksam werden. Ohne diese
   Live-Abnahme bleibt die Lösung nicht nachgewiesen.
5. Unabhängige Alarmierung für ausbleibende Ticks, GitHub-Runs und Fehler
   konfigurieren; Zuständigkeit, Grenzwerte und Tokenrotation dokumentieren.

## Rückbau / Störung

Cron in der Worker-Konfiguration entfernen und erneut deployen oder den Worker
über das Cloudflare-Dashboard deaktivieren; zusätzlich den GitHub-Token
widerrufen. GitHub-eigene Schedules bleiben bestehen. Bei 401/403 Token/Rechte,
bei 404 Repository/Workflow, bei 422 Dispatch-Fähigkeit und bei 429/5xx den
API-/Plattformzustand prüfen. Keine unkontrollierten Wiederholungen starten.
Ein seit langem wartender GitHub-Lauf muss zuerst untersucht werden – die
Wache erzeugt absichtlich keine zusätzlichen Runs solange er aktiv ist.

Lokal ohne Zugang: `node --test cloudflare/automation-takt/test/worker.test.mjs`
und `python3 -m unittest scripts.tests.test_slot_wache`.
