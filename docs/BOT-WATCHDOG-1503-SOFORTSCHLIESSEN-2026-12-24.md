# Bot-Watchdog #1503 – Sofortschließen nach grünem Deploy (Option B)

**Datum:** 24.12.2026 · **Anlass:** Issue #1503 / PR #1674 ·
**SSOT:** `scripts/watchdog_deploy_close.py` · **Vertrag:** `governance_contract.py`
C2, C4, C14, C34, C35, C38 · **Tests:** `scripts/tests/test_watchdog_deploy_close.py`

---

## 1. Befund

Am 08.12.2026 war der Deploy-Lauf `48034845387` auf `main` wieder grün und
hatte das Pages-Artefakt hochgeladen; die fachliche Ursache des
Auslieferungs-Stopps war über #1509/#1514 geheilt. Das Automations-Ticket
#1503 schloss sich trotzdem erst um **13:05 UTC** – beim nächsten stündlichen
Ausfall-Takt (:05 UTC). Ein geheilter Ausfall stand damit bis zu einer Stunde
als offener Alarm im Briefkasten. Ein Alarm, dem man nicht mehr traut, ist
teurer als kein Alarm (C4, Alarm-Müdigkeit).

## 2. Entscheidung: Option B ergänzt Option A

Option A (stündlicher Ausfall-Takt + täglicher Voll-Lauf in
`bot-watchdog.yml`) bleibt unverändert das Sicherheitsnetz: Sie erkennt
Ausfälle ohne Deploy, führt die Voll-Checks aus und schließt notfalls selbst.
Option B fügt einen **zweiten, früheren Auslöser für denselben Schließpfad**
hinzu: den Job `watchdog-auto-close` in `deploy.yml`, **nach** `release-seal`.

Bewusst ein Job im selben Deploy-Lauf und **kein** `workflow_run`-Trigger:
`workflow_run`-Ereignisse gehen repo-weit nachweislich verloren
(`alerting-heartbeat.yml`, `vorgangs-abschluss.yml`). Der Job im selben Lauf
kann nicht verloren gehen. Beide Workflows teilen die Concurrency-Gruppe
`bot-watchdog` – zwei Router schreiben nie gleichzeitig am selben Ticket.

## 3. Die vier Verträge

| Vertrag | Umsetzung |
|---|---|
| **Beweis (fail-closed, #809)** | Job `if:` verlangt `release-seal`, `pages-deployment` und `deploy` = `success` plus `deploy-gate.outputs.deploy == 'true'`; nie `always()`. Das Skript prüft fünf Belege DIESES Laufs erneut: `RELEASE_SEAL_RESULT`, `DEPLOY_RESULT`, `ARTEFAKT_OK`, `PAGES_RESULT`, `LAUF_ID`. Ein verdrängter Lauf (#218, Pages `skipped`) schließt nie. |
| **Historien-Korrektur in der Messung** | `deploy_blockade()` und `deploy_ausfall_spur()` lesen die letzte *abgeschlossene* Run-Historie. Während des Heil-Deploys ist dieser noch `in_progress` – die Historie zeigte seinen blockierten Vorgänger. Statt Befunde pauschal wegzufiltern, reicht der Job `seit_lauf_id` an `bot_watchdog.run_all(triage=True, seit_lauf_id=…)`: Nur abgeschlossene Läufe **jünger** als der aktuelle Heil-Deploy zählen. Ein wirklich neuer Fehlschlag bleibt sichtbar; `live-site` (frische HTTP-Messung) und alle übrigen Triage-Befunde werden nie verworfen. |
| **Besitz (#272)** | `alert_router.machine_findings()` ist die einzige Besitzregel. Nur `owner == "auto"` hält das Automations-Ticket offen; menschliche Befunde bleiben in ihrem eigenen Kanal. Der Job **schließt nur** – er eröffnet, aktualisiert und kommentiert kein neues Ticket; Routing bleibt beim Bot-Watchdog. |
| **Melder wird nie selbst zum Vorfall** | Ein fehlgeschlagener Schließkommentar, `gh issue close` oder eine gescheiterte Triage-Messung bleiben als `::error::` im Lauf sichtbar, schließen nichts und lassen den bereits grün ausgelieferten Deploy **grün** (kein Phantom-Vorfall über `alert-on-failure.yml`). Der stündliche Watchdog übernimmt den Abschluss. Ein roter Selbsttest dagegen macht den Job rot – kein Schließen mit blindem Werkzeug (C2/C38). |

## 4. Ehrlichkeit des Schließkommentars (C2)

Die Nachmessung umfasst ausschließlich die Triage-Klasse (Produktions-Wache,
Skript-Syntax, Live-Site, Auslieferungs-Kette). Der Kommentar nennt diesen
Umfang ausdrücklich und weist auf die nicht gemessenen Voll-Checks hin – er
behauptet kein „alles grün“. Der Router-Marker `<!-- alarm-router: bot-watchdog -->`
hält die Kanal-Zugehörigkeit konsistent.

## 5. Prüfstand

* `scripts/watchdog_deploy_close.py --selftest` – 26 Gegenproben (Beweis-Matrix,
  Besitzregel, Kommentar-Umfang, Schließ- und Fehlerpfade mit Attrappen).
* `scripts/tests/test_watchdog_deploy_close.py` – 26 Regressionstests
  (zusätzlich Historien-Korrektur gegen echte `bot_watchdog`-Funktionen und
  Workflow-Vertrag inkl. V7, Rechte, Concurrency, Option-A-Netz).
  Läuft in `publication-reliability-tests.yml` über die Suite-Discovery.
* `bot_watchdog.py --selftest`, `alert_router.py --selftest` und
  `workflow_vertrag_wache.py --gate` grün; beide Workflows YAML-validiert.
* Der Selbsttest des neuen Skripts steht zusätzlich in der
  Selbsttest-Schleife von `bot-watchdog.yml`.

## 6. Grenzen

* Ausfälle **ohne** grünen Deploy (kein Trigger, Inhalts-Gate blockiert,
  verdrängter Lauf) werden ausschließlich von Option A erkannt und gemeldet.
* Der Job berührt `data/alert_router_state.json` nicht: Der GitHub-Issue-Zustand
  ist die Wahrheit für den Automations-Kanal (`find_ticket`); der
  Voll-Lauf des Watchdogs führt den Zustand weiter.
