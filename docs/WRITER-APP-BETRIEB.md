# Betrieb: GitHub-App „FFC Writer“ + Writer-Submit (Phase 2, #1748)

**Status (28.12.2026):** Code im Repo, fail-closed. Der Pilot
`kennzahlen-radar.yml` schreibt nur noch über die App (Branch + PR).
**Die App ist vom Operator anzulegen** – ohne sie schlägt der
Pilot-Workflow hart fehl (kein Direkt-Push-Fallback). Dieses Runbook
ist der Operator-Schritt aus Entscheidung D2. Reihenfolge und
Abnahme-Kriterien stehen im Sanierungsplan
(`docs/HIGHEND-SANIERUNG-DUERHAFT-2026-12-28.md`, Phase 2).

## Warum

Bot-Direkt-Pushes auf `main` machen jeden Branch-Schutz wirkungslos.
Künftig schreibt kein Workflow mehr direkt: Erzeugte Dateien gehen auf
einen Branch `automation/<workflow>-<run-id>` und als Pull Request
gegen `main` – eingereicht über `scripts/writer_submit.py` mit einem
kurzlebigen Token der GitHub-App „FFC Writer“ (least privilege,
automatisch widerrufen). Bestandslage: `docs/WRITER-INVENTUR.md`
(85 Schreiber, Klassen lesend / PR-fähig / über git_sync /
Sonderweg / unklar).

## 1. GitHub-App anlegen (einmalig, Operator)

Settings → Developer settings → GitHub Apps → New GitHub App:

- **Name:** `FFC Writer` · **Homepage:** beliebig (kein Webhook nötig –
  Webhooks deaktiviert lassen)
- **Permissions (Repository):** exakt diese drei, nichts sonst:
  - Contents: **Read and write**
  - Pull requests: **Read and write**
  - Issues: **Read and write**
- **Installation:** „Only on this repository“
  (`frank-hartung/franksfinanzcheck-blog`)
- Nach dem Erstellen: **Client ID** notieren und einen **Private key**
  (.pem) erzeugen (wird nur einmal zum Download angeboten)

## 2. Secrets setzen (einmalig, Operator)

Repo → Settings → Secrets and variables → Actions:

| Secret | Wert |
|---|---|
| `FFC_WRITER_CLIENT_ID` | Client ID der App (kein „App ID“-Altformat nötig) |
| `FFC_WRITER_PRIVATE_KEY` | vollständiger PEM-Inhalt der .pem-Datei |

Nie in Git, Chat oder Logs. Rotation: neue App-Version mit neuem
Private Key erzeugen, Secret ersetzen, alten Key in der App widerrufen.

## 3. Pilot abnehmen (Operator, nach Merge des Code-Stands)

1. Actions → „Kennzahlen-Radar“ → Run workflow (manuell).
2. Erwartung: Vor dem Checkout ein grüner Schritt
   „App-Token „FFC Writer“ erzeugen“, am Ende ein PR
   `automation/kennzahlen-radar-<run-id>` mit genau zwei Dateien
   (`KENNZAHLEN-RADAR.md`, `data/kennzahlen_radar.json`) – oder
   „keine Änderungen“ (No-op, ebenfalls korrekt).
3. PR prüfen (nur die zwei Dateien, Titel
   `radar(kennzahlen): Frühwarn-Report aktualisiert`), Gates abwarten,
   mergen. **Jede** Abweichung (Direkt-Push auf `main`, dritte Datei,
   fehlende Gates) = Pilot nicht abgenommen, Befund dokumentieren.
4. PR-URL + Run-URL hier im Abschnitt „Evidenz“ ergänzen.

Ohne die Secrets aus Schritt 2 schlägt Schritt 1 des Workflows sofort
fehl („client-id/private-key fehlt“) – das ist gewollt (fail-closed).

## 4. Rollout-Reihenfolge (nach Pilot-Abnahme)

1. Je Klasse drei Piloten (PR-fähig → über git_sync → unklar), sonst
   Klasse für Klasse (siehe Inventur). Pro Workflow: App-Token-Schritt
   (SHA-gepinnt wie im Pilot), Checkout mit App-Token,
   `writer_submit.py` statt Push, `GITHUB_TOKEN` auf `read` reduzieren.
2. Inventur nach jeder Welle neu erzeugen (`writer_inventur.py
   --schreiben`); `--check` muss grün sein.
3. Erst wenn **kein** Workflow mehr direkt auf `main` schreibt:
   Ruleset um die `pull_request`-Regel auf `main` schärfen (kein
   Blankett-Bypass; die heute aktiven Rulesets verbieten nur
   Löschen/Force-Push, keine PR-Pflicht). Drei Beweis-Proben
   (Direkt-Push scheitert, PR ohne Gates scheitert, App-PR ohne
   Review merged nicht) → `docs/WRITER-ABNAHME.md`.

## 5. Rollback (Pilot)

Den Pilot-Commit per Revert zurücknehmen: Der Workflow schreibt dann
wieder wie zuvor direkt (alter Stand aus der Historie). Die App und
Secrets können bestehen bleiben (ungenutzt) oder werden über die
GitHub-Oberfläche entfernt. Branch und PR des Piloten bleiben als
Evidenz erhalten. Ein Rollback ist ein dokumentierter
Operator-Entscheid – kein stiller Fallback im Code.

## Evidenz

- [ ] App „FFC Writer“ angelegt (Datum/Operator: _offen_)
- [ ] Secrets gesetzt (Datum: _offen_)
- [ ] Pilot-Lauf erfolgreich (Run-URL: _offen_)
- [ ] Pilot-PR gemergt (PR-URL: _offen_)
