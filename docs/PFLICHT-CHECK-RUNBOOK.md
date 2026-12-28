# Runbook: Pflicht-Check `Integritäts-Siegel` (PR-Schutz für `main`)

> **Korrektur 27.12.2026 – Aktivierung ausgesetzt:** Der unten historisch beschriebene
> Bypass „GitHub Actions (App 15368) → Always allow“ wird im Ruleset-Dialog
> dieses Repositories **nicht angeboten**. App 15368 ist als *Quelle eines
> Statuschecks* auswählbar, aber damit nicht als *Bypass-Akteur* installiert.
> Die damalige Klickanleitung ist deshalb für die Aktivierung **nicht
> ausführbar**. Ruleset #23710849 bleibt vorerst bei Lösch-/Force-Push-Schutz;
> `required_status_checks` und `pull_request` dort **nicht** ohne einen
> nachgewiesen schreibfähigen, separat installierten App-Bypass einschalten.
> Das wurde am 27.12. im Browser versucht und per Live-API nach Rücknahme
> bestätigt. Details und Freigabekriterien: `docs/SKILLSPECTOR-BRANCHSCHUTZ-2026-12-27.md`.

**Stand:** 20.11.2026 (Nachprüfung – Befund weiterhin offen, Belege aktualisiert, Frist-Wache
ergänzt; Aktivierung bleibt separater Admin-Schritt) · vorherige Nachprüfung 20.09.2026
(Befund unverändert offen, als Dauerzustand abgelegt – siehe Abschnitt „Dauerzustand –
dokumentiert statt Dauer-Alarm“) · **Vertrag:** Governance-Regel **C18**
(`scripts/governance_contract.py`) · **Wache:** `scripts/pflichtcheck_guard.py`
· **Anlass:** [Integritäts-Vorfall](INCIDENT-2026-09-19-integritaets-lock.md),
PR #317 und Deploy-Ausfall #320 / PR #321.

## Nachprüfung 20.11.2026 (Highend-Nachzug, read-only, ohne Admin-Eingriff)

Geprüft am **20.11.2026** gegen die Live-API (nur GET, keine Schreibrechte, keine
Ruleset-Änderung ausgeführt). **Der Befund ist unverändert**: `main` verlangt den
Check `Integritäts-Siegel` nicht. Was sich seit 20.09.2026 geändert hat, ist die
Evidenz drumherum – sie ist hiermit auf den lebendigen Zustand nachgezogen.

| Frage | Antwort (API-Beleg, 20.11.2026) |
|---|---|
| Verlangt `main` den Check `Integritäts-Siegel`? | **Nein.** `GET /rules/branches/main` liefert **7 Einträge**: je `deletion` + `non_fast_forward` aus #23710849, zusätzlich `deletion` + `non_fast_forward` + `required_linear_history` aus **#24247857** („Premium-Schutz für main“, aktiv seit 30.09.2026, ohne Bypass-Akteure) sowie `deletion` + `non_fast_forward` aus #23705980. Kein `required_status_checks`, keine `pull_request`-Regel. |
| Aktive Rulesets (target `branch`) | **#23710849** „Integritäts-Lock (PR-Gate)“ (`active`, `~DEFAULT_BRANCH`, deletion + non_fast_forward, bypass `[]`) · **#24247857** „Premium-Schutz für main“ (`active`, + `required_linear_history`, bypass `[]`) · **#23705980** „main – Unveränderlichkeit (ohne Bypass)“ (`active`, deletion + non_fast_forward, bypass `[]`). Kein Ruleset trägt eine Status-Check-Pflicht. |
| Hat ein aktiver Bypass die Automation offen gehalten? | **Es gibt keinen Bypass-Akteur** in einem der drei Rulesets (`bypass_actors: []`) – die Lage bleibt wie am 20.09.: keine Rule blockiert direkte Pushes über PR-/Status-Pflichten (es gibt keine PR-/Status-Pflicht), `required_linear_history` betrifft nur Merge-Kompatibilität. Der 19.09.-Stillstand (PR-Pflicht ohne Actions-Bypass) existiert weiterhin nicht. |
| Wie sieht der für Repository-Analysen genutzte Probing-Kontext aus? | `GET /repos/frank-hartung/franksfinanzcheck-blog` meldet für diesen Kontext `permissions: {"admin": true, "maintain": true, …}` – die technisch fehlerfreie Reparatur wäre also ausführbar. Sie bleibt **ausdrücklich ein separater Admin-Schritt (C15)** und wurde **nicht** ausgeführt; ebenso wenig wurde `pruefung_bis` verlängert. |
| PR-Gate jetzt | `python3 scripts/pflichtcheck_guard.py --branch main` → **BEKANNT** (Exit 0, 🛑 + `::warning::`); `--strict` → Exit 1. `integrity_guard.py --gate` → grün (55 Kerndateien == signierter Stand, HEAD `d047978`). Governance-Vertrag: 47 Regeln grün. |
| Was neu ist (Dauerhaftigkeit) | **Frist-Wache**: `pflichtcheck_guard.py --frist-report` + Schritt „Pflicht-Check-Frist-Wache (Dauerzustand)“ im wöchentlichen `premium-governance.yml` (step `pflichtcheck` im Governance-Gate). > 35 Tage Vorlauf → INFO · ≤ 35 Tage → AMBER (handlungsbedürftig, Menschen-Entscheidung) · abgelaufen → RED · Erklärung zurückgebaut → INFO `dauerzustand_weg`. Offline, read-only, kein Token. |
| Frist | **31.12.2026** (41 Tage ab 20.11.2026). Verlängern = `pruefung_bis` im Vertrag neu datieren – Menschen-Entscheidung, kein Lauf tut das. Ab 01.01.2027 meldet die Wache wieder hart (Exit 1, `::error::`). |

**Einordnung bypass_actors:** Das Feld ist in allen drei Rulesets vorhanden und
explizit leer (`[]`) – das ist eine belegte Leere, kein Sichtbarkeitsartefakt
(kein fehlendes Feld). Deshalb warnt die grüne Nachprüfung hier nicht und der
weiche Dauerzustand gilt weiterhin: Es gibt kein neues Ruleset, das direkte
Pushes blockiert oder einen Bypass fehlt, der zu einem 19.09.-artigen Stillstand
führen würde.

**Warum die Belege aktualisiert wurden:** Die Erklärung von 20.09. nennt „vier
Einträge“ aus zwei Rulesets – seit 30.09.2026 steht `required_linear_history`
zusätzlich im Bestand (#24247857). C18 verlangt keine bestimmte Zahl, aber eine
Erklärung, deren Belege still altern, wäre beim nächsten Audit eine zweite
Wahrheit. Aktualisiert wurden nur die Belege; `festgestellt` (2026-09-19),
`dokumentiert` (2026-09-20) und `pruefung_bis` (2026-12-31) bleiben unverändert.

## Aktueller Befund – Nachprüfung 20.09.2026 (read-only, ohne Admin-Recht) · Historie

Geprüft am **20.09.2026** mit dem Arena-Bot-Token. `GET /repos/…` meldet für
diesen Zugang `permissions: {"admin": false, "maintain": false, "pull": false,
"push": false, "triage": false}` – also **kein** `administration:write`.
Rulesets ändern bleibt damit Admin-Aufgabe (Governance-Regel **C15**: Regeln
ändert ein Mensch, die Wache repariert nie selbst). Der Zielzustand unten ist
vorbereitet und **nicht live angewendet**.

> **Historischer Stand.** Diese Tabelle beschreibt den 20.09.2026 und ist als
> Beleg dieser Nachprüfung archiviert; die aktuellen Zahlen stehen in der
> Nachprüfung 20.11.2026 über diesem Abschnitt.

| Frage | Antwort (API-Beleg, 20.09.2026) |
|---|---|
| Verlangt `main` den Check `Integritäts-Siegel`? | **Nein.** `GET /rules/branches/main` liefert **vier** Einträge – je `deletion` + `non_fast_forward` aus #23710849 und #23705980. Kein `required_status_checks`, keine `pull_request`-Regel. |
| Ruleset **#23710849** „Integritäts-Lock (PR-Gate)“ | `enforcement: active`, Ziel `~DEFAULT_BRANCH` (keine Excludes), Regeln **nur** `deletion` + `non_fast_forward`. Angelegt 19.09. 22:19:24 UTC, zuletzt geändert 22:37:36 UTC. |
| Ruleset **#23705980** „main – Unveränderlichkeit (ohne Bypass)“ | `active`, ebenfalls nur Lösch-/Force-Push-Schutz – **unverändert beibehalten** (siehe Bypass-Warnung unten). |
| Ursprünglich beauftragte ID **#23695872** | weiterhin **HTTP 404** auf `GET /rulesets/23695872`. 404 allein beweist keine Löschung (auch fehlende Sichtbarkeit ist möglich). |
| Urteil der Live-Wache | `python3 scripts/pflichtcheck_guard.py --branch main` → **UNGESCHUETZT**, Exit 1: „Kein aktives Ruleset verlangt einen Status-Check auf dem Ziel-Zweig – `Integritäts-Siegel` entscheidet nichts, das Siegel ist Deko.“  
  *(Nachtrag desselben Tages: als Dauerzustand dokumentiert → Exit 0 mit `::warning::`, 🛑 bleibt sichtbar; `--strict` meldet wieder Exit 1 – Abschnitt „Dauerzustand“.)* |
| Harter Stopp selbst | **grün** – Schritt „Integritäts-Siegel prüfen (HARD STOP)“ lief in allen Läufen seit 19.09. 23:09 UTC erfolgreich; lokal: `integrity_guard.py --gate` → „43 Kerndateien entsprechen exakt dem signierten Stand“. |

**Zeitachse – Korrektur der Notiz „Zustand seit 19.09., ~20:42“.** Der
Meta-Schritt ist nicht seit 20:42 rot; um 20:42 starb ein anderer Schritt.
Belegt über die Jobs-API (`/actions/runs/<id>/jobs`, Schritt-Abschlüsse):

| Lauf (UTC) | Roter Schritt | Einordnung |
|---|---|---|
| 19.09. 20:42:36 · `35468218966` | **Schritt 4** `integrity_guard.py --gate` | HARD STOP (belegter Drift), Schritte 5/6 übersprungen – kein Pflicht-Check-Befund |
| 19.09. 20:44:43 · `35468323189` | keiner | **alle sechs Schritte grün** – der Branch-Schutz verlangte den Check zu diesem Zeitpunkt noch |
| 19.09. 23:09:30 · `35475323371` | **Schritt 6** `pflichtcheck_guard.py` | **erster** roter Pflicht-Check-Vertrag |
| 20.09. 14:51:11 · `35517752331` | Schritt 6 | Schritte 4 + 5 grün |
| 20.09. 15:05:20 · `35518477966` | Schritt 6 | Schritte 4 + 5 grün |

Der Pflicht-Check-Vertrag ist also seit dem Lauf **19.09. 23:09:30 UTC** rot –
zeitlich passend zum Ruleset-Wechsel 22:19/22:37 UTC (#23695872 → #23710849).
Einschränkung der Nachprüfung: Die Log-Texte der Läufe waren in der
Prüfumgebung nicht ladbar (`results-receiver.actions.githubusercontent.com`
antwortete mit `EOF`); die Einordnung stützt sich auf die Schritt-Abschlüsse,
nicht auf Log-Zitate.

**Frank muss die ID im angemeldeten Browser bestätigen.** Wenn #23695872 dort
noch existiert, genau diese reparieren; sonst das gleichnamige #23710849.
Nicht blind einen PUT auf eine alte ID senden und nicht still eine weitere
Kopie anlegen. Name allein identifiziert kein Ruleset.

## Dauerzustand – dokumentiert statt Dauer-Alarm (20.09.2026, Option B)

**Entscheidung (Frank, 20.09.2026):** Der Vertrag ist auf diesem Repo nicht erfüllbar,
solange die Ruleset-Änderung ausbleibt – und die bleibt Admin-Aufgabe (**C15**; kein Token
dieses Hauses hat `administration:write`). Der Befund wird deshalb **abgelegt, nicht
weggeschaltet**: Die Wache prüft weiter vollständig, zeigt das rote Kreuz in Log und
Step-Summary, meldet es aber als **BEKANNT** statt als Vorfall (Exit 0, `::warning::`).

Was dafür spricht, dass das kein Schutzverlust ist:

| Frage | Antwort (Beleg, 20.09.2026) |
|---|---|
| Hat das rote Kreuz je einen Merge aufgehalten? | **Nein.** PR #327 wurde am 20.09. um 15:43:18 UTC gemergt, während `Integritäts-Siegel` auf `FAILURE` stand (Run `35520108131`, Merge-Commit `4b91938`). Ohne `required_status_checks` wartet GitHub auf nichts – das Kreuz hat keine Hand. |
| Was schützt weiterhin? | Der harte Stopp: `integrity_guard.py --gate` bleibt Schritt 4 desselben Jobs, fail-closed, und stoppt bei Drift in den 43 Kerndateien die Produktion. Er hält nur keinen Merge auf – das ist die Lücke im Ruleset, nicht das Urteil der Wache. |
| Was bleibt rot? | Alles außer dem einen festgestellten Befund: anderer Urteilstyp (`FEHLT`, `FALSCHE_QUELLE`, `PR_SCOPING_FEHLT`), ein neues aktives Ruleset ohne Actions-Bypass (der Automationsstillstand vom 19.09.), abgelaufene Prüffrist, fehlende oder unbrauchbare Erklärung. |

**Maschinenlesbar** liegt die Erklärung als `PFLICHT_CHECK_DAUERZUSTAND` in
`scripts/governance_contract.py`: Zweig, Check, erwartetes Urteil, Feststellungsdatum,
Belege und `pruefung_bis`. Die Wache vergleicht den **Live**-Befund dagegen – nur die
exakte Übereinstimmung ist weich. **C18** prüft die Erklärung auf Vollständigkeit,
Verdrahtung in `pflichtcheck_guard.py` (inklusive `--strict`) und Rückverweis auf diesen
Abschnitt; eine Erklärung, die ins Leere greift, ist selbst ein Befund.

| Modus | Was der Lauf zeigt | Exit | Annotation |
|---|---|---|---|
| Standard (`python3 scripts/pflichtcheck_guard.py`) | 🛑 im Log + Step-Summary, Text „BEKANNT (dokumentierter Dauerzustand)“ | 0 | `::warning::` |
| `--strict` bzw. `PFLICHTCHECK_STRICT=1` | derselbe Text, „strenge Meldung wegen `--strict`“ | 1 | `::error::` |
| Abweichung vom dokumentierten Stand | 🛑 + Diagnose + Reparatur in Klicks | 1 | `::error::` |

```bash
# Nachprüfung im alten, harten Zähler (Admin-Sitzung, Vorher/Nachher-Vergleich):
python3 scripts/pflichtcheck_guard.py --branch main --strict
python3 scripts/pflichtcheck_guard.py --branch main          # weich: Exit 0, 🛑 bleibt lesbar
```

Kein `continue-on-error`, kein `if:` am Job, kein Überspringen des Schritts – das alles wäre
Scheingrün (C18) und würde genau den Fehler wiederherstellen, gegen den das Gate antritt.
Weich heißt hier ausschließlich: **die Folge ist ein Warnhinweis, nicht die Prüfung.**

**Frist und Rückbau.** Die Freigabe gilt bis einschließlich **31.12.2026**; ab dem
01.01.2027 meldet die Wache denselben Befund wieder als Vorfall. Verlängern heißt,
`pruefung_bis` im Vertrag neu zu datieren – eine menschliche Entscheidung, kein Schalter in
der Pipeline. Repariert ein Admin das Ruleset, meldet der **grüne** Lauf die Erklärung als
überholt; sie ist im selben PR zu löschen. Rückbau in drei Schritten:

1. `python3 scripts/pflichtcheck_guard.py --branch main` → muss `✅ Vertrag erfüllt` melden.
2. `PFLICHT_CHECK_DAUERZUSTAND` in `scripts/governance_contract.py` auf `{}` setzen (oder
   entfernen); diesen Abschnitt als Historie stehen lassen.
3. `python3 scripts/pflichtcheck_guard.py --selftest`,
   `python3 scripts/governance_contract.py --quick` und
   `python3 -m unittest scripts/tests/test_pflichtcheck.py scripts/tests/test_ruleset_restoration.py scripts/tests/test_pflichtcheck_frist.py`
   müssen grün sein, bevor das Ruleset als repariert gilt.

**Frist-Wache (seit 20.11.2026, dauerhaft).** Damit der 01.01.2027 nicht als Überraschung
kommt, meldet der wöchentliche `premium-governance.yml`-Lauf (Schritt „Pflicht-Check-Frist-Wache
(Dauerzustand)“, Step-Kennung `pflichtcheck` im Governance-Gate) den Reststand **bevor** er
abgelaufen ist: Restlaufzeit > 35 Tage → `INFO` (`dauerzustand_frist`, schweigt) · ≤ 35 Tage
→ `AMBER` (handlungsbedürftig: Nachprüfung, Entscheidung Frank) · abgelaufen oder unbrauchbare
Frist → `RED` (der Wochen-Governance-Lauf geht rot, Issue) · Erklärung zurückgebaut → `INFO`
(`dauerzustand_weg`, nichts zu messen). Die Frist-Wache ist offline, read-only, ohne Token und
ändert **nie** ein Urteil des PR-Gates – sie erzeugt den Handlungs-Druck, der vorher fehlte,
statt den Alarm zu drehen. Prüf-Befehl:

```bash
python3 scripts/pflichtcheck_guard.py --frist-report /tmp/pflichtcheck-frist-report.md
cat /tmp/pflichtcheck-frist-report.md   # Ampel + Befundtabelle fürs Governance-Gate
```

## Der Zielvertrag (PR-Scoping, aber Automation bleibt schreibfähig)

| Ort | Eintrag | Prüfung |
|---|---|---|
| `scripts/governance_contract.py` | `PFLICHT_CHECK_NAME = "Integritäts-Siegel"` | Quelle des Namens |
| `.github/workflows/integrity-lock.yml` | `jobs.lock.name: Integritäts-Siegel`, `pull_request` auf `main`, keine Pfadfilter, kein Job-`if`, kein Gate-`continue-on-error`, `contents: read`, letzte Stufe `pflichtcheck_guard.py` | C18, jedes Qualitäts-Gate |
| Integritäts-Ruleset | Active, `~DEFAULT_BRANCH`, `deletion`, `non_fast_forward`, Check `Integritäts-Siegel` / App **15368**, `pull_request` mit **0 Approvals** | Live-Wache prüft Pflicht-Check und PR-Scoping |
| Bypass desselben Rulesets | **nur** `[{"actor_id":15368,"actor_type":"Integration","bypass_mode":"always"}]` | Nachprüfung: fehlender Actions-Bypass wird gewarnt |
| Governance | letzter Bot-Commit auf `main` **>24 h**, obwohl Writer-Crons liefen | ROT-Finding `automation_blocked` |

**PR-Scoping ist kein API-Schalter für „Status-Checks gelten nur in PRs“.**
Pflicht-Checks gelten auch für direkte Pushes. Die `pull_request`-Regel bindet
Menschen an einen PR; **0 Approvals** erlaubt das Ein-Personen-Repository, ohne
den Pflicht-Check abzuschalten. Nur der **Actions-Integration-Bypass `always`**
lässt die State-Commits der 31 direkt schreibenden Workflows durch.
`pull_request` als Bypass-Modus reicht für diese direkten Pushes **nicht**.

Keine `RepositoryRole: Write`-/Admin-Bypässe als Ersatz: Sie erweitern den
menschlichen Zugang und sind kein Nachweis des verlangten Actions-Bypasses.
Die frühere Rollen-Empfehlung aus PR #321 ist hiermit ersetzt.

**Wichtig:** Ein Bypass gilt für das **gesamte** Ruleset, also auch dessen
Lösch-/Force-Push-Regeln und botinitiierte PR-Merges. Ein zusätzliches aktives
Ruleset „main – Unveränderlichkeit (ohne Bypass)“ mit ausschließlich `deletion`
und `non_fast_forward` beibehalten: Dann bleiben auch Bots daran gebunden.
Nicht deaktivieren. Ein weiteres Ruleset mit PR-/Status-Pflichten ohne passenden
Actions-Bypass kann trotz korrektem Integritäts-Ruleset weiterhin blockieren.

## Reparatur für Frank – ohne Terminal

### Unterstützter GitHub-Klickweg

1. [Repository → Settings → Rules → Rulesets](https://github.com/frank-hartung/franksfinanzcheck-blog/settings/rules)
   öffnen, **„Integritäts-Lock (PR-Gate)“** wählen und ID in der URL bestätigen
   (bei der letzten Abfrage: **23710849**, ursprünglicher Auftrag: **23695872**).
2. Target branches: **Include default branch** (`~DEFAULT_BRANCH`), keine Excludes.
3. **Restrict deletions** und **Block force pushes** aktivieren/beibehalten.
4. **Require status checks to pass**: alten Check `lock` entfernen;
   **`Integritäts-Siegel`**, Quelle **GitHub Actions (App 15368)** hinzufügen.
   „Require branches to be up to date before merging“ aus lassen.
5. **Require a pull request before merging** aktivieren, **Required approvals: 0**;
   Code-Owner-/Last-Push-/Thread-Resolution-Zusatzpflichten aus lassen.
6. Bypass list: **GitHub Actions** als **Integration** hinzufügen,
   **Always allow**. Keine Write-/Admin-Rollen. Falls die Integration im Picker
   nicht angeboten wird, **nicht** durch eine Rolle ersetzen: Admin-API-Zugang
   klären und den exakten Request unten verwenden.
7. Enforcement **Active** → **Save changes**. Das separate Unveränderlichkeits-
   Ruleset unverändert aktiv lassen.
8. Im offenen PR **Integritäts-Siegel → Re-run**. Dann einen liegengebliebenen
   Writer-Workflow (z. B. Deploy oder Social-Autopilot) erneut ausführen und
   **dessen State-Commit auf `main`** prüfen. Ein grüner gh-pages-Deploy allein
   beweist den Bypass nach der Publish-Prioritäts-Änderung **nicht mehr**.

### Exakter Admin-API-Request (vollständiger Ersatz, keine Teiländerung)

**Zur angefragten „Browser-API-Konsole“:** `https://github.com/settings/api`
lieferte bei der Prüfung eine 404-Seite. Eine dort verfügbare, authentifizierte
REST-Konsole ist nicht verifiziert. Daher gibt es hier bewusst **keinen als
funktionierend ausgegebenen JavaScript-Einfügebefehl**. Ein `fetch` auf
`api.github.com` wird durch die GitHub-Browser-Anmeldung allein nicht zum
Admin-Request. Keine Tokens in Chat, Repository oder fremde Browser-Konsole kopieren.
Der oben beschriebene GitHub-Klickweg ist der terminallose Reparaturweg.

Für einen tatsächlich verfügbaren, bereits authentifizierten Admin-API-Client:
**Methode PUT**, URL nach ID-Prüfung (aktueller sichtbarer Kandidat):

```text
https://api.github.com/repos/frank-hartung/franksfinanzcheck-blog/rulesets/23710849
```

Falls Frank **#23695872** noch sehen kann, stattdessen:

```text
https://api.github.com/repos/frank-hartung/franksfinanzcheck-blog/rulesets/23695872
```

Header: `Accept: application/vnd.github+json`, `Content-Type: application/json`,
`X-GitHub-Api-Version: 2022-11-28`. Authentifizierung separat durch den Admin-Client
mit **Administration: write**, nie durch den Arena-Token. **Body exakt:**

```json
{
  "name": "Integritäts-Lock (PR-Gate)",
  "target": "branch",
  "enforcement": "active",
  "bypass_actors": [
    { "actor_id": 15368, "actor_type": "Integration", "bypass_mode": "always" }
  ],
  "conditions": {
    "ref_name": { "include": ["~DEFAULT_BRANCH"], "exclude": [] }
  },
  "rules": [
    { "type": "deletion" },
    { "type": "non_fast_forward" },
    {
      "type": "required_status_checks",
      "parameters": {
        "strict_required_status_checks_policy": false,
        "do_not_enforce_on_create": false,
        "required_status_checks": [
          { "context": "Integritäts-Siegel", "integration_id": 15368 }
        ]
      }
    },
    {
      "type": "pull_request",
      "parameters": {
        "required_approving_review_count": 0,
        "dismiss_stale_reviews_on_push": false,
        "require_code_owner_review": false,
        "require_last_push_approval": false,
        "required_review_thread_resolution": false
      }
    }
  ]
}
```

Maschinenlesbar derselbe Body: [integritaets-lock-ruleset.json](integritaets-lock-ruleset.json).
Regressionstests prüfen Identität von Runbook und Datei sowie Regeln, Bypass und PR-Vertrag.

### Optional: derselbe Zielzustand über `gh` (eigener Admin-Zugang)

Wer `gh` mit einem **eigenen** Admin-Token benutzt, sendet exakt die versionierte
Datei – kein handgetipptes JSON, keine zweite Wahrheit. Niemals mit dem
Arena-Bot-Token (kein `administration:write`) und niemals mit einem Token, der
in Chat, Issue oder fremder Konsole stand:

```bash
ID=23710849   # vorher per GET/Browser bestätigen – falls sichtbar: 23695872
R=repos/frank-hartung/franksfinanzcheck-blog/rulesets/$ID

gh api "$R" --jq '{id, name, enforcement, conditions, rules: [.rules[].type], bypass_actors}'
gh api --method PUT "$R" --input docs/integritaets-lock-ruleset.json
gh api "$R" --jq '{id, name, enforcement, conditions, rules: [.rules[].type], bypass_actors}'
python3 scripts/pflichtcheck_guard.py --branch main   # muss VERLANGT melden (Exit 0)
```

`--input` sendet die Datei unverändert; `scripts/tests/test_ruleset_restoration.py`
prüft, dass sie mit dem JSON-Block dieses Runbooks identisch bleibt. 404/403 ist
**kein** Erfolg (falsche ID oder fehlendes Recht) – dann nicht mit POST
„nachbessern“.

**PUT ersetzt den Zielzustand vollständig.** Vorher GET derselben URL, Identität
und vorhandene Regeln prüfen; danach GET und den ganzen Zielzustand vergleichen,
insbesondere `bypass_actors`, `rules` und `conditions`. Bei 404/403 nicht als Erfolg
werten und nicht mit POST eine vermeintliche Reparatur vortäuschen.

`strict_required_status_checks_policy: false` ist bewusst: Ein-Personen-Repo mit
Squash-Merges; nicht vor jedem Merge manuell auf den neuesten `main` bringen.
Der Gate-Lauf prüft den Merge-Stand.

## Direkte Pushes und Automation (Vorfall 19.09.2026)

Ab 10:00:03 verlangte #23695872 das Siegel auf `main`, ohne Bypass. Der Check
entsteht nur bei PRs/manuell, nicht auf direkten Pushes. Vorher elf Bot-Commits
in 90 Minuten, danach Stille. Deploy #998 (Run `35437446077`) scheiterte bei
„Gate-Heilungen committen“, die Veröffentlichung wurde übersprungen; auch
Social-Autopilot `35448944197` scheiterte. Betroffen: 31 Workflows, nicht nur Deploy.
Die damalige Wache meldete gleichzeitig „Vertrag erfüllt“.

Heute sind drei getrennte Schutzmechanismen zuständig:

* **`git_sync.sh`** erkennt Branch-Schutz (`GH006`/`GH013`/`GH014`, PR-/Check-
  Pflicht) als `schutz`, bricht ohne sinnlose Netzwerk-Retries ab und nennt
  dieses Runbook. Außerhalb des Deploy-State-Schritts bleibt sein Fehler hart.
* **Publish-Priorität in `deploy.yml`:** Nur der fehlgeschlagene Push in
  „Gate-Heilungen committen (konvergent)“ wird abgefangen, mit **`::error::`**
  annotiert und ohne falsche Erfolgsmeldung fortgesetzt. Lokaler Commit,
  Rebuild, Integritäts-/Inhalts-Gates und gh-pages-Deploy bleiben harte Schritte.
  Kein `if: always()`/pauschales `continue-on-error`: kaputte Inhalte gehen nicht
  live. Persistenz ist nicht Veröffentlichung; beim nächsten Lauf werden die
  Heilungen erneut konvergent versucht.
* **`pflichtcheck_guard.py`:** PR-Vertrag plus exakte Actions-Bypass-Nachprüfung;
  davon getrennt **`--automation`** als Betriebssignal an das Governance-Gate.
  Regeln-Änderungen bleiben Admin-Aufgabe (C15); die Wache repariert nie selbst.

## Neue Governance-Wache: „Automation durch Branch-Schutz blockiert“

`premium-governance.yml` misst **nach dem Ledger-Reset und vor `--decide`**.
`actions: read` erlaubt die Cron-Abfrage; die Messung benutzt nur GET.

* Branch immer **`main`**, niemals PR-Head oder `gh-pages`.
* Letzter Bot-Commit: API-Bot-Identität (Autor/Committer) oder die expliziten
  `git config user.email`-Identitäten der direkt schreibenden Workflows,
  einschließlich `Content-Bot`/`Social-Autopilot`. **Committer-Zeit** in UTC,
  nicht ein möglicherweise altes Autorendatum; menschliche Commits setzen die
  Uhr nicht zurück. Keine pauschale Suche nach „bot“ im Namen.
* **ROT** bei Alter **strikt >24 h** **und** mindestens einem abgeschlossenen
  `schedule`-Lauf eines direkt schreibenden Workflows auf `main`, gestartet in
  den letzten 24 h und nach dem letzten Bot-Commit. Erfolgreiche wie
  fehlgeschlagene Crons zählen; queued/laufende, manuelle und reine Lese-Läufe
  nicht. Exakt 24 h bleibt grün.
* Code **`automation_blocked`**, Befundtabelle `RED`, Zeit/Alter und Run-ID als
  Evidenz. Governance erstellt/aktualisiert seinen gebündelten Report; mit
  `--fail-on red` wird der Lauf rot. Keine neue separate Issue-Schleife.
* Das ist ein **Blockade-Verdacht**, kein kausaler Beweis: Auch legitime No-op-
  Crons können ohne Commit enden. Push-Log auf `schutz`/GH013 und Rulesets prüfen.
* API-/Berechtigungs-/Formatfehler, fehlender Bot-Nachweis, erschöpfte Pagination
  oder alte Bot-Commits ohne relevante Cron-Evidenz → **INFO** (`probe_skipped`),
  kein falsches Rot/Grün. Pagination: maximal 10 × 100 Commits bzw. Runs;
  ein tatsächlich gefundener passender Cron genügt als positive Evidenz.
* Die Wache läuft mit Premium-Governance **wöchentlich oder manuell**.
  24 h ist die Befundschwelle, **keine Zusage eines täglichen Alarms**.

Der Report wird in `/tmp/automation-report.md` frisch erzeugt und ins Ledger
emittiert; auch bei blockiertem späterem Ledger-State-Push existieren Log,
Job-Summary und Governance-Issue bereits. Kein neuer Root-Report.

## Was die PR-Live-Wache meldet

| Urteil | Bedeutung | Exit |
|---|---|---|
| `VERLANGT` | Check verlangt; im Live-Aufruf zusätzlich PR-Pflicht mit 0 Approvals | 0 |
| `FEHLT` | Andere Checks, etwa die alte Job-ID `lock` | 1 |
| `FALSCHE_QUELLE` | Check an falsche App gebunden | 1 |
| `UNGESCHUETZT` | Kein Status-Check auf dem Ziel | 1 – **0**, wenn exakt dieser Befund als Dauerzustand dokumentiert ist (`PFLICHT_CHECK_DAUERZUSTAND`, bis `pruefung_bis`); `--strict` stellt das Rot wieder her |
| `PR_SCOPING_FEHLT` | Check vorhanden, aber keine `pull_request`-Regel mit 0 Approvals | 1 |
| `NICHT_PRUEFBAR` | API/Antwort unbrauchbar, Warnung statt erfundenem Urteil | 0 |

Der weiche `UNGESCHUETZT`-Fall ist kein Grün: Das 🛑 steht unverändert im Log und in der
Step-Summary, nur die Annotation ist eine Warnung statt eines Fehlers und der Exit 0. Jeder
andere Befund, eine abgelaufene Frist und jede Abweichung von der hinterlegten Erklärung
melden weiter Exit 1. Ist der Check wieder verlangt, meldet der grüne Lauf die Erklärung als
überholt und sie muss aus dem Vertrag.

Die Namensprüfung akzeptiert weiterhin quellenfreie Checks; **der Admin-Zielzustand
ist strenger** und bindet ausdrücklich App 15368. Bei `VERLANGT` prüft die Wache
zusätzlich aktive Rulesets: PR-/Status-Regeln ohne **Actions/15368/always** und
vorhandene Direkt-Pusher → `::warning::` „Schein-Sicherheit“ (Exit bleibt 0).
Fremde Rollen/Apps und `pull_request`-Bypässe unterdrücken diese Warnung nicht.
Fehlt das Feld `bypass_actors` in einer API-Antwort (eingeschränkte Sichtbarkeit),
meldet die Wache „nicht prüfbar“, nicht „kein Bypass“; nur explizites `null`/`[]`
belegt eine leere Liste. API-Ausfälle dieser Zusatzprüfung sind best effort; die Betriebswache ist
separat und wird nicht an den PR-Check gekoppelt.

## Verifikation nach der Aktivierung (Admin-Schritt, verbindlich)

Die Aktivierung selbst (PUT auf das Ruleset / Klickweg oben) ist der separate Admin-Schritt
und **kein Bestandteil dieses Repos**. Wer sie ausführt, verifiziert danach **in dieser
Reihenfolge** – erst dann gilt der Vertrag als erfüllt:

1. **Zielzustand lesen** – `GET /repos/frank-hartung/franksfinanzcheck-blog/rules/branches/main`
   muss unter den Einträgen genau einen `required_status_checks` tragen: Kontext
   `Integritäts-Siegel`, `integration_id: 15368` (GitHub Actions). Kein anderer Kontext
   darf den Namen `lock` oder einen Vorläufer tragen.
2. **Ruleset im Ganzen** – `GET /repos/frank-hartung/franksfinanzcheck-blog/rulesets/23710849`
   (bzw. die im Browser bestätigte ID, sonst #23710849 exakt) muss zeigen:
   `enforcement: active`, `conditions.ref_name.include: ["~DEFAULT_BRANCH"]`,
   `bypass_actors: [{actor_id: 15368, actor_type: Integration, bypass_mode: always}]`,
   Regeln `deletion`, `non_fast_forward`, `required_status_checks`, `pull_request`
   (0 Approvals). Das Unveränderlichkeits-Ruleset #23705980 und #24247857
   (`required_linear_history`) bleiben unverändert aktiv.
3. **Live-Wache** – `python3 scripts/pflichtcheck_guard.py --branch main --strict` →
   `✅ Vertrag erfüllt` (Exit 0). Der `--strict`-Modus ist hier bewusst der Maßstab: Er
   kennt keinen Dauerzustand und meldet denselben Befund, den die Aktivierung beseitigen soll.
4. **Dauerzustand zurückgebaut** – `PFLICHT_CHECK_DAUERZUSTAND` wird im selben PR auf `{}`
   gesetzt (oder entfernt); die Wache meldet den grünen Lauf sonst als „überholt“. Der
   Rückbau-Schritt 3 oben ist verbindlich, bevor der Vorgang als abgeschlossen gilt.
5. **Automation nachweisbar** – ein Writer-Workflow mit echtem State-Commit auf `main`
   (z. B. Deploy oder Social-Autopilot) muss durchlaufen; `--automation` darf keinen
   `automation_blocked` melden. Ein grün deploytes gh-pages allein beweist den Bypass
   seit der Publish-Prioritäts-Änderung nicht mehr.
6. **Frist-Wache** – `--frist-report` meldet danach `INFO` (`dauerzustand_weg`): nichts zu
   messen, weil nichts mehr offen ist. `premium-governance.yml` und das Gate brauchen keine
   weitere Änderung.
7. **Governance-Vertrag** – `python3 scripts/governance_contract.py --quick` bleibt grün
   (47 Regeln); `python3 scripts/pflichtcheck_guard.py --selftest` und sämtliche Pflicht-Check-
   Testmodule laufen grün.

Jeder Schritt mit ✗ heißt: **nicht** als repariert melden. 404/403 ist kein Erfolg
(falsche ID oder fehlendes Recht) – dann nicht nachhelfen, sondern melden.

## Zustand prüfen und Regression (Entwicklung, optionales Terminal)

```bash
# Read-only, nach jeder Admin-Reparatur:
gh api repos/frank-hartung/franksfinanzcheck-blog/rulesets
gh api repos/frank-hartung/franksfinanzcheck-blog/rulesets/23710849
gh api repos/frank-hartung/franksfinanzcheck-blog/rules/branches/main
python3 scripts/pflichtcheck_guard.py --branch main
python3 scripts/pflichtcheck_guard.py --automation
python3 scripts/pflichtcheck_guard.py --frist-report /tmp/frist.md   # Frist-Wache (offline)

# Offline und ohne Schreibzugriff am Bestand:
python3 scripts/pflichtcheck_guard.py --selftest
python3 scripts/governance_gate.py --selftest
python3 scripts/governance_contract.py --selftest
python3 scripts/governance_contract.py --quick
python3 -m unittest scripts/tests/test_pflichtcheck.py scripts/tests/test_ruleset_restoration.py scripts/tests/test_pflichtcheck_frist.py -v
python3 -m unittest discover -s scripts/tests -v
python3 scripts/pflichtcheck_guard.py --rules-file r.json # effektive Branch-Regeln (Liste)
```

Kein manueller Probe-Push auf `main`: **Menschen sollen jetzt gerade einen PR
benutzen**. Automations-Nachweis über einen Writer-Workflow mit wirklichem
State-Commit, nicht über einen leeren Commit unter Franks Identität.

## Umbenennen – nur zusammen mit dem Ruleset

1. Im PR `PFLICHT_CHECK_NAME` und `jobs.lock.name` gemeinsam ändern (C18),
   Runbook, Payload und Tests nachziehen. Keine Pfadfilter/Skip-Schalter einbauen.
2. Ruleset im selben abgestimmten Vorgang umstellen. Ein neuer Workflow-Name
   erfüllt den alten Pflicht-Check nie („Expected“). Entweder bisherigen PR
   noch unter altem Namen mergen und sofort Ruleset umstellen, oder Ruleset
   vorher auf den bereits im PR berichteten neuen Namen wechseln.
3. Effektive Branch-Regeln nachlesen, Gate erneut ausführen. Bypass und PR-Pflicht
   dabei unverändert vollständig erhalten. Keine Schreibrechte für den PR-Job.
