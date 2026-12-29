# Externer Wiederanlauf der Blog-Wachen

**Status: vorbereitet, nicht deployt und nicht produktiv nachgewiesen.** Dieser
separate Cloudflare Worker ergänzt GitHub-Cron, ersetzt ihn nicht. Alle 20
Minuten prüft er anhand des GitHub-Laufbuchs die Slot-Wache und den stündlichen
Bot-Watchdog. Er startet nur bei mindestens 60 bzw. 120 Minuten ohne Lauf einen
`workflow_dispatch` auf `main` – und nur mit `DISPATCH_ENABLED = "true"`.
Standard ist der Beobachtungsmodus: Er protokolliert `dispatch-kandidat`,
verbraucht keinen Cooldown und löst keinen GitHub-Workflow aus. Der Watchdog bekommt `takt=triage`; die
Slot-Wache entscheidet selbst anhand ihrer bestehenden Quote, Gnadenfristen und
Qualitätsgates, ob ein Content-Workflow nachzuholen ist. Es werden keine Artikel
direkt veröffentlicht und kein historischer Tag rückdatiert.

**Zweite Aufgabe – exakte Slots (D1-Freigabe, 28.12.2026):** Zusätzlich dispatcht der
Worker zu den Plan-Slots von Content-Engine v2 (Mo/Mi/Fr 06:10, 14:10, 17:40 UTC),
Kadenz-Endkontrolle (Mo/Mi/Fr 10:35, 16:35, 19:35, 21:35 UTC), Blog-Health (täglich
05:45 UTC) und Premium-Governance (Mo 05:15 UTC) exakt zum Slot-Zeitpunkt. Jeder
Dispatch trägt `scheduled_for`, `dispatch_source=cloudflare-automation-takt` und
einen Idempotenz-Schlüssel `slot-<sha256[:32]>` über Workflow+Cron+Slotminute, der
vor dem POST im Durable Object gespeichert wird. Ein Tick desselben Slots
dispatcht nie zweimal; läuft bereits ein Lauf auf `main` oder entstand einer
gerade am Slot (GitHub-Cron in der Shadow-Phase), wird der Slot als belegt
vermerkt statt doppelt zu starten. In der 14-tägigen Shadow-Phase laufen
GitHub-Cron und Worker parallel; erst danach werden die GitHub-Crons dieser
vier Workflows in einer eigenen Änderung abgeschaltet. Der Lag (Slot-Zeit zu
Run-Erzeugung) wird aus den `slot-*-Ergebnissen` und dem GitHub-Laufbuch
gemessen; Ziel p95 < 15 Minuten.

## Schutz und Grenzen

- Feste Repository-/Workflow-Allowlist, kein HTTP-Endpunkt und kein vom Aufrufer
  wählbares Ziel. Separater Worker: bestehende produktive Worker unverändert.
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
  mehr als 100 Runs oder fremden Branches bleibt die betroffene Linie blind. Ein abgeschlossener roter Lauf zählt als Lauf, nicht als Erfolg.
- Exakte Slots haben einen eigenen Speicherraum (`slot:<schluessel>`): Der
  Schlüssel wird vor dem POST persistiert, sodass selbst ein Timeout nach der
  GitHub-Annahme keinen zweiten Dispatch erzeugt. Im Beobachtungsmodus liefert
  ein Slot-Tick `slot-kandidat` ohne POST und ohne Speicherung.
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
- Dieser Takt ersetzt weder die täglichen Faktenfrische-/Health-Läufe noch
  menschliche Quellen- und Rechtsprüfung. Die Slot-Wache ist an Ruhetagen
  absichtlich ohne Nachhol-Dispatch. Rote/gesperrte Kandidaten bleiben gesperrt.
- Durable Objects/Workers und Cron können Kontingente oder Kosten verursachen;
  vor Aktivierung im eigenen Cloudflare-Konto Tarif und Limits prüfen.

## Freigabe und Inbetriebnahme

1. **Vorabprüfung:** Änderungen reviewen und auf `main` integrieren. Beide
   Wachen müssen aktiv sein und `workflow_dispatch` unterstützen. Bei
   Healthchecks.io vorab einen dedizierten Check mit 20 Minuten Intervall,
   z. B. 40 Minuten Toleranz und verifiziertem Alarmempfänger anlegen.
2. **Beobachtung freigeben:** Im autorisierten Cloudflare-Konto Tarif und
   Durable-Object-/Cron-Kontingent prüfen. Für diese Phase reicht ein
   Fine-grained GitHub-Token mit **Actions: Read** für genau dieses Repository.
   Von der Repository-Wurzel aus mit der gepinnten Wrangler-Version arbeiten:

   ```sh
   python3 scripts/manifest_guard.py
   npm ci --ignore-scripts --no-audit --no-fund --prefix tools/wrangler
   WRANGLER_SEND_METRICS=false tools/wrangler/node_modules/.bin/wrangler deploy \
     --config cloudflare/automation-takt/wrangler.toml --dry-run
   ```

   Der Dry-Run schreibt nichts ins Cloudflare-Konto. Danach in der
   freigegebenen Betreiberumgebung das gleiche Kommando ohne `--dry-run`
   ausführen, **mit `DISPATCH_ENABLED = "false"`**. Bei einem Erstdeploy
   sind fehlerhafte Ticks bis zum Setzen beider Secrets möglich; in diesem
   Zustand gibt es keinen GitHub-Dispatch. Secrets interaktiv setzen:

   ```sh
   tools/wrangler/node_modules/.bin/wrangler secret put GITHUB_TOKEN \
     --config cloudflare/automation-takt/wrangler.toml
   tools/wrangler/node_modules/.bin/wrangler secret put HEALTHCHECKS_URL \
     --config cloudflare/automation-takt/wrangler.toml
   ```

   Die Ping-URL `https://hc-ping.com/<UUID>` und der Token sind Secrets:
   nie in Git, Chat, Kommandoargumenten, Shell-History oder Logs erfassen.
3. **Beobachtung abnehmen:** Mindestens zwei aufeinanderfolgende Cron-Ticks
   anhand von Worker-Version, UTC-Zeit, Logmodus `beobachtung`, GitHub-Laufbuch
   und Healthchecks-Pings abgleichen. Bei natürlicher Funkstille muss
   `dispatch-kandidat` sichtbar sein, ohne Worker-Dispatch. Den Alarm
   kontrolliert testen: nach dem ersten Ping den dedizierten Check ohne
   Pings über Intervall plus Toleranz laufen lassen, Zustellung dokumentieren
   und anschließend die Rückkehr zu erfolgreichen Pings prüfen. Der
   Healthcheck darf nicht alleiniger Nachweis für erfolgreiche GitHub-Runs
   sein; fehlende, hängende und rote Läufe separat überwachen.
   Zusätzlich die Slot-Beobachtung abnehmen: Zu jedem fälligen Plan-Slot muss
   ein `slot-kandidat` (kein POST) erscheinen, bei bereits laufendem oder
   gerade erzeugtem GitHub-Lauf `slot-laufend`/`slot-schon-vorhanden`.
4. **Schreibphase gesondert freigeben:** Erst nach der Beobachtungsabnahme den
   lesenden Token durch einen Token mit **Actions: Read and write** für genau
   das Repository ersetzen. Einen zeitlich begrenzten Wiederanlauftest mit
   Rufbereitschaft vereinbaren. `DISPATCH_ENABLED = "true"` nur in dieser
   Freigabe deployen. Natürliche Funkstille abwarten oder den Ausfall in einer
   getrennten Testumgebung nachstellen; produktive Wachen nicht eigens
   deaktivieren. `dispatch-angenommen` mit GitHub-Run-ID, `main`, korrektem
   Input und erfolgreichem Abschluss abgleichen. Prüfen, dass im
   Cooldown-Fenster kein weiterer Worker-Dispatch erfolgt und die
   Publikationsgates unverändert greifen.
5. **Dauerbetrieb entscheiden:** Worker-Version, Zeitstempel, Alarmzustellung,
   GitHub-Run-Links, verantwortliche Person und Token-Ablauf dokumentieren.
   Fehlende Evidenz oder ein Fehler im Test bedeutet zurück in Beobachtung,
   kein aktiver Dauerbetrieb. Nach einem Rollback auch den Token auf einen
   lesenden Zugang zurückstufen; Cron- und Konfigurationsänderungen können
   verzögert wirksam werden.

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

Lokal ohne Zugang: `node --test cloudflare/automation-takt/test/worker.test.mjs`
und `python3 -m unittest scripts.tests.test_slot_wache`.
