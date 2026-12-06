# Betriebs- und Wartungsleitfaden

**Stand: 02.12.2026.** Diese Seite beschreibt, wie der Blog betrieben wird,
damit möglichst wenig Handarbeit nötig ist und Ausfälle selten bleiben. Sie
ersetzt keine der Fachanleitungen (`docs/ANLEITUNG-*`), sondern sagt, **wo
man anfängt** und **welche Regel gilt, wenn etwas rot ist**.

> Kurzfassung: Der Blog repariert sich selbst. Handarbeit ist die Ausnahme
> und hat immer einen Befehl, nie nur ein Gefühl.

---

## 1. Die drei Grundregeln

1. **Eine Ableitung folgt ihrer Quelle – im selben Commit.**
   Alles, was aus dem Bestand erzeugt wird (Register, Akten, Manifeste),
   wird von `scripts/abgeleitete_register.py` verwaltet und von
   `scripts/git_sync.sh` vor jedem Push nachgezogen. Ein neues abgeleitetes
   Artefakt braucht **einen Eintrag**, keinen neuen Workflow-Schritt.
   → Details: [`README.md`](README.md#ableitungen-folgen-ihrer-quelle--im-selben-commit)

2. **Jeder Bot-Commit geht durch `git_sync.sh`.**
   Der Trichter macht Fetch-Retry, Rebase, Konfliktheilung und vier
   Notbremsen (Syntax, Trigger-Vertrag, Merge-Marker, JSON-Einfassung). Ein roher
   `git push` in einem Workflow ist ein Befund der `automationen_wache.py`.

3. **`.gitignore` und Index dürfen sich nicht widersprechen.**
   Steht eine Datei in `.gitignore` **und** im Index, sagt die eine Quelle
   „nicht ins Repo“, die andere „doch“. Jeder `git add -A` holt sie zurück,
   und sobald ein Zweig sie löscht, entsteht auf **jedem** Merge ein
   `modify/delete`-Konflikt. Genau das war `hugo-build.log` (drei Konflikte
   an einem Tag). `root_hygiene_wache` meldet das als **W5**; heilen heißt
   `git rm --cached` **oder** die Regel entfernen – nie beides stehen lassen.

4. **Ein Heiler blockiert nie die Auslieferung; ein Gate schon.**
   Heiler dürfen scheitern (Exit 0 + Warnung + Meldung an
   `werkzeugbefund.py`), Gates nicht. Wer eine Prüfung einbaut, entscheidet
   bewusst, welche der beiden Rollen sie hat.

---

## 2. Wenn ein Lauf rot ist – Reihenfolge

| Schritt | Befehl | Was er beantwortet |
| --- | --- | --- |
| 1 | `gh pr checks <nr>` | Ist es mein PR oder der Bestand auf `main`? |
| 2 | `gh api .../check-runs/<id>/annotations` | **Welcher Test** ist rot (Annotationen statt Logs) |
| 3 | `python3 scripts/abgeleitete_register.py --check` | Ist es nur eine **veraltete Kopie**? |
| 4 | `python3 scripts/abgeleitete_register.py --fix` | Kopie nachziehen (heilt die häufigste Klasse) |
| 5 | `npm run hygiene:check && npm run automationen:check` | Ballast, tote Pfade, kaputte Regeln |
| 6 | `python3 -m unittest scripts.tests.test_<modul>` | Den Einzeltest isoliert nachstellen |

**Warum Schritt 3 so weit oben steht:** Die häufigste Ursache roter Läufe im
Haus ist keine kaputte Funktion, sondern eine **veraltete Kopie**. Das war am
09.11. (`fachpruefung_register.yaml`), 21.11. (`BEFUND-AKTE.md`) und
01./02.12. (`data/lcp_images.json`, `F4-ENTSCHEIDUNGSVORLAGE.md`) derselbe
Fehler. Der Bestand war jedes Mal korrekt.

**Wichtig:** CI-Logs sind aus der Sandbox nicht abrufbar (`EOF`). Deshalb
hängt `scripts/ci_tests.py` jeden roten Test als **Annotation** an den Lauf –
lesbar über die Check-Runs-API, unabhängig von der Aufbewahrungsfrist.

---

## 3. Die Wachen – wer prüft was, wann

| Wache | Fängt | Läuft in |
| --- | --- | --- |
| `abgeleitete_register.py` | Ableitung hinter ihrer Quelle | `git_sync.sh` (jeder Push) + Deploy |
| `report_hygiene.py` | Report-Ballast und datierte Vorgangsberichte im Root | `blog-health-daily` |
| `root_hygiene_wache.py` | W1 Lauf-Artefakte im Index · W2 `TEST:`-Crons · W3 fehlende `.gitignore`-Deckung · W4 tote Doku-Links · **W5 ignoriert *und* versioniert** | `blog-health-daily` |
| `automationen_wache.py` | kaputte Regeln/tote Pfade in `data/automationen.yaml` | `blog-health-daily` |
| `trigger_wache.py` | Workflow ruft, was sein `paths`-Filter nicht auslöst | Push-Notbremse + `gate` |
| `workflow_aufruf_vertrag.py` | Schalter, die es im Skript nicht gibt | `gate` |
| `integrity_guard.py` | Drift an versiegelten Dateien | `Integritäts-Siegel` |
| `konfliktmarker_wache.py` | Merge-Marker in **jedem** Dateityp | Push-Notbremse |
| `json_einfassung_wache.py` | **zwei Fassungen in einer Datei** (Chimäre): doppelte Schlüssel, halbe JSONL-Zeile, zerrissene Belegkette | Push-Notbremse + `integrity-lock` |

### JSON-Einfassung und Belegkette (#1470)

Die Notbremse liest für `--staged` die **Index-Bytes** und für
`--geaendert origin/<branch>` die zu pushenden **HEAD-Bytes**. Nach jedem
Rebase wird vor dem Push erneut geprüft. Bei fehlendem Remote-Ref prüft
`--head` den gesamten HEAD. Fehler oder fehlendes Python blockieren.

Die Ledger-Sperre schützt konkurrierende Prozesse auf **demselben**
Dateisystem; getrennte Runner/Arbeitsbäume teilen keine `flock`-Sperre.
Git-Konflikte an Abhängigkeits- und Produktions-Belegketten stoppt der
Sync-Trichter ausdrücklich; die Kette muss vor einem erneuten Lauf geprüft
werden. Ein zeilenweises Mergen von JSONL ist kein Nachweis.
Atomarer Ersatz schützt vor Teilzeilen bei Prozessabbruch, ist aber keine
Garantie gegen alle Dateisystem-/Stromausfälle. Fehlende Sperrunterstützung
stoppt das Schreiben. Bei Befund: Bytes und vollständige Kette prüfen, keine
Belege erfinden und nicht durch Kommaergänzung zwei Fassungen legitimieren.

Lokal prüfen, ohne CI:

```bash
npm run hygiene:check        # report_hygiene + root_hygiene_wache
npm run automationen:check   # automationen_wache
npm run test:hygiene         # Selbsttests der beiden Hygiene-Wachen
npm run test:automationen    # Selbsttest der Automations-Wache
python3 scripts/abgeleitete_register.py --selftest
```

**Selbsttest-Konvention (gilt für alle Wachen):** `--selftest` Exit 0 =
grün, 1 = Befund, 2 = Werkzeugfehler. Ein `--selftest`, der die Wanduhr
liest, ist keine Prüfung – er ist eine Verabredung mit dem Kalender. Die
Uhr-Probe im Regressions-Job prüft genau das.

---

## 4. Das Integritäts-Siegel – was man **nicht** von Hand macht

Versiegelte Dateien (u. a. `data/skill_portfolio.yaml`) dürfen nicht per
Editor geändert werden. Wenn eine **notwendige** Änderung ansteht:

```bash
python3 scripts/integrity_guard.py                 # Befund ansehen
python3 scripts/integrity_guard.py --heal --dry-run # was würde passieren
python3 scripts/integrity_guard.py --heal           # siegeln
```

Geheilt wird nur versionierter, byte-identischer FEST-Drift; die Herkunft
steht danach in `data/integrity_history.jsonl` und im `audit`-Feld des
Locks. Ein Siegel, das man „schnell mal“ neu setzt, ist kein Siegel.

---

## 5. Abhängigkeiten und Sicherheit

- Vier Lockfiles: Root, `cloudflare/ki-assistent`, `cloudflare/klick-zaehler`,
  `tools/wrangler`. **Jede** Sicherheitslücke muss in **allen** geschlossen
  sein – `scripts/abhaengigkeits_wache.py --audit` prüft alle zusammen.
- `npm audit` statt Dependabot-API (die API ist aus der Sandbox 403).
- `overrides` in `package.json` brauchen ein **volles** `npm install`;
  `--package-lock-only` wendet sie nicht an.
- Kein Fix ohne Beleg: `abhaengigkeits_wache.py --check` muss danach
  „0 Fehler“ melden, `manifest_guard` grün bleiben.

---

## 6. Push-Kadenz und Rauschen

- Bot-Pushes mit `GITHUB_TOKEN` lösen **keine** Folgeläufe aus. Deshalb gibt
  es für zeitkritische Wachen Zeitläufe (`deploy-catchup`,
  `befund-akte-nachziehen`) – nicht als Redundanz, sondern als Kompensation
  dieser GitHub-Eigenschaft.
- Reports (`*-REPORT.md`, `*-STATUS.md`, `EDITORIAL-SCORECARD.md`) werden
  **nicht** versioniert. Sie stehen im Lauf-Log; das spart Push-Rennen und
  hält den Root sortenrein.
- Ein Nachzug-Commit ist billig, ein Push-Rennen ist teuer. Regel: lieber
  ein kleiner `chore(register)`-Commit als ein Rebase-Konflikt.

---

## 7. Bekannte offene Betriebsbefunde

Diese Punkte sind **bekannt, dokumentiert und bewusst nicht** in diesem
Schritt angefasst (Details in [`archiv/README.md`](archiv/README.md)):

- **`web-vitals-woche.yml`** – der Wochen-Cron (`0 5 * * 1`) läuft, aber
  `data/cwv/` enthält nur `feld_ziele.json`; die Messung braucht externe
  Daten (CrUX/GSC). Ergebnis: der Lauf ist rot, ohne dass der Blog schlecht
  wäre. Der Befund gehört zu einem Mess-Thema, nicht zur Wartung – er ist
  hier festgehalten, damit er nicht als „kaputte Automatik“ gelesen wird.
- **`reserve-nachweis-614.yml`** – manueller Nachweis-Lauf; wird von keinem
  anderen Workflow aufgerufen. Kandidat zum Stilllegen.
- **`auto-assign-pr.yml`** – hat kein `concurrency:`, zwei schnelle PRs
  können sich überholen.
- **Insel-Artikel** (wenige Inlinks) – Inhaltsthema, kein Automatikdefekt.
- **Ein Skript im Skript-Archiv** (`scripts/archiv/llm_proxy_server.py`):
  kein Aufrufer, `LLM_PROXY_*` im Worker bewusst leer, und es wäre ein
  zweiter Transportweg gegen Regel T6. Herkunft und Rückholweg stehen in
  [`scripts/archiv/README.md`](../scripts/archiv/README.md).
  **Der Gegenfall ist dort genauso dokumentiert:** `publish_day_check.py`
  wurde zweimal archiviert und zweimal zurückgeholt – es hat keinen
  *Betriebs*-Aufrufer, wird aber von
  `scripts/tests/test_publication_reliability.py` importiert. „Kein Aufrufer
  im Betrieb“ ist nicht „tot“; wer stilllegt, sucht vorher nach `import`.
  Und nach einem Merge prüft man den **Ist-Stand**
  (`git ls-tree HEAD <pfad>`): Der Squash-Merge hat die erste Rückholung
  stillschweigend verworfen, weil sie gegenüber dem Merge-Base nichts
  änderte.
- **Ein roter Test im Regressions-Job, der Inhalt ist**
  (`test_faktenfrische_763.test_faktenfrische_queue_haelt_befunde_geschlossen`):
  Die beiden Seiten `2026-10-14-heizperiode-…` und
  `2026-10-25-strategisch-sparen-…` tragen F4-Befunde, die am 11.11.
  entschieden wurden. Ihr Text wurde danach geändert (25.11. Scorecard-Siegel,
  02.12. Qualitäts-Fixes) – damit sind die Entscheidungen
  **fassungsgebunden erloschen** und der Befund gilt wieder als offen (so
  gebaut: *„Ändert sich ein Satz, öffnet der Befund erneut“*). Der Test
  erwartet dagegen, dass eine „frisch geprüfte“ Seite **keine** Arbeit ist –
  er kennt die Wiedereröffnung nach Fassungswechsel nicht.
  **Das ist keine kaputte Automatik, sondern eine offene Redaktionsfrage:**
  Gehört ein wiedereröffneter F4-Befund in `offen` (Arbeit, so rechnet die
  Queue heute) oder in `vorlauf` (Termin)? Bis das entschieden ist, bleibt
  genau dieser Test rot – und zwar auf `main` genauso. Wer ihn heilt, heilt
  die Politik, nicht den Test: entweder die fünf Befunde am neuen Text
  entscheiden (`faktenfrische_befund_ledger.py --entscheiden <id>`) oder
  `faktenfrische.py`/den Test auf die Wiedereröffnung umstellen.

---

## 8. Was bewusst **nicht** angefasst wird

Damit niemand dasselbe diskutiert:

- **`continue-on-error` (155 Stellen):** Das ist die Heiler/Gate-Trennung
  aus Regel 3, kein Ballast. Wer sie entfernt, friert die Auslieferung ein.
- **77 Cron-Workflows:** Sie sind die Automatisierung selbst, nicht ihr
  Ballast. Ballast sind **tote** Ziele – und die fängt Regel 1.
- **`git add -A` in Bot-Workflows:** Im `git_sync.sh`-Trichter durch
  `reserve_stage_guard.py` und die Konfliktheilung abgesichert. Ein Umbau
  auf Pfadlisten wäre eine eigene, riskante Kampagne.
- **`*.md` in `docs/archiv/`:** Historie. Sie wird nicht gelesen, nicht
  geprüft, nicht gelöscht – sie kostet nur Platz und ist billiger als
  Beweisverlust.
- **Optionale Reports auf Zeitbasis ohne Daten** (z. B. `web-vitals-woche`,
  `update-quarterly`): Ein Quartalslauf, der am 1.1. das nächste Mal fällig
  ist, ist kein Defekt – er ist ein Termin. Erst wenn er **ohne Datenquelle**
  dauerhaft rot ist, wird er zum Befund (siehe Abschnitt 7).

---

## 9. Ein neues Register anmelden (die einzige echte Handarbeit)

```python
# scripts/abgeleitete_register.py → REGISTER
Register(
    pfad="data/mein_register.json",      # wird committet
    skript="scripts/mein_schreiber.py",  # der EINZIGE Schreiber
    modul="mein_schreiber",              # Importname (für den Selbsttest)
    zweck="wofür die Ableitung gebraucht wird",
    check="--check",                     # Urteil
    fix="",                              # Nachzug (leer = ohne Argument)
    probe=("stabiler Anker", "sabotiert"),  # Drift-Erkennung beweisen
)
```

Danach: `--selftest` (Sabotage-Probe muss greifen), `--check`, fertig. Der
Nachzug läuft ab dem ersten Push automatisch – kein Workflow-Eingriff.

---

**Verwandte Seiten:** [`README.md`](README.md) · [`archiv/README.md`](archiv/README.md)
· [`PFLICHT-CHECK-RUNBOOK.md`](PFLICHT-CHECK-RUNBOOK.md)
· [`GITHUB-PREMIUM-BETRIEB.md`](GITHUB-PREMIUM-BETRIEB.md)
