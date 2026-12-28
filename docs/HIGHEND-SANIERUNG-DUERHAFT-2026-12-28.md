# HIGHEND-SANIERUNG DAUERHAFT – Sanierungsplan für alle 20 offenen Issues

**Stand:** 28.12.2026 · **Basis:** `main` @ `cb7874cd` (Arbeitsbranch `arena/f526d16c-franksfinanzcheck-blog`, identisch mit `origin/main`) · **Status:** Umsetzung läuft (Phase 0 + Phase 4 konkret + Phase-1-Vorbereitung im selben Branch; **D1/D2 freigegeben 28.12.2026** – Phase-3-Slots im externen Takt-Worker und Phase-2-Pilot der Writer-App-Migration umgesetzt, Deploy bzw. App-Anlage bleiben dokumentierte Operator-Schritte mit fail-closed-Defaults); Baseline: `docs/HIGHEND-SANIERUNG-BASELINE-2026-12-28.md`) · **Auftrag:** „Bitte dauerhaft vollständig auf Highend-Level einer Profi-Agentur beheben“ – keine Einzel-Patches, keine Brücken, die einen Defekt nur erklären.

---

## 0. Executive Summary – die eigentliche Diagnose

Die 20 offenen Issues sind **keine 20 unabhängigen Fehler**. Sie sind Symptome von sechs fehlenden Plattform-Garantien in einem System mit **109 GitHub-Workflows, 78 davon zeitgesteuert (Cron), ~440 Skripten und 67 Workflows mit Schreibrecht (`contents: write`)**:

1. **Artefakt-Reproduzierbarkeit fehlt:** Das gepinnte Pillow-Wheel ist ein `cp312-linux_x86_64`-Einzelartefakt mit dynamischer `libraqm.so.0`-Abhängigkeit. Es läuft nur auf exakt einer Plattform/Python-Version und bricht überall sonst (`pip install --require-hashes`, lokale Messungen, macOS/Windows) – ehrlich rot in CI, falsch-grün oder Crash lokal. → Cluster C1 (#1753, #1794, #1744, Anteil an #1650/#1519)
2. **Der Content-Fluss ist verklemmt, nicht die Themen knapp:** 25 freie AUTO-Themen wären Deckung, aber die FACHFREIGABE-Bahn ist geschlossen (8 wartend / Limit 3), 12 Beiträge sind seit bis zu 14 Tagen gate-gehalten (RS2/RS3), kein Tagesziel (0/2 LIVE). Es fehlen Alterns-Eskalation, Dead-Letter-Verfahren und eine Reserve, die nachläuft. → Cluster C2 (#1690, #1699, #1701, #1698, #1389, #1650)
3. **Der Scheduler ist kein verlässlicher Auslöser:** GitHub-Cron kommt Stunden zu spät oder gar nicht (Bot-Watchdog ~85 % verpasst laut #1515; Stichprobe heute: Läufe um 07:58, 00:56, 20:35 … statt im Takt). Zeitkritische Läufe dürfen nicht auf diesem Scheduler allein stehen. → Cluster C3 (#1515, Beiträge zu #1699/#1389/#1690)
4. **Laufzeit-Budgets und Test-Wahrheit driften:** Premium-Governance sprengt ihr 30-Minuten-Limit, die Sicherheits-Wache ihr 15-Minuten-Limit (beide „cancelled“ = Timeout, nicht Concurrency), ein Job ganz ohne Timeout, `${{ }}`-Interpolation direkt in `run:`-Blöcken, ein roher `git push` am Sync-Kern vorbei, und eine Startseiten-Vorlage, deren Notnagel-Fallback beim Refactoring verloren ging, während die Tests noch die alten Strings erwarten. → Cluster C4 (#1693, #1803, #1519, #1350, #1744)
5. **Schreibende Automation umgeht den Branch-Schutz:** 67 Workflows schreiben direkt auf `main`. Solange das so ist, ist jeder Required-Check Dekoration, und die Migration aller Schreiber auf Branch+PR (mit echtem Nachweis per Rot-Probe) ist der Hebel, der die anderen Reparaturen erst dauerhaft macht. → Cluster C5 (#1748)
6. **Belege und Meldung altern getrennt vom Bestand:** Befund-Akte hinter der Quelle zurück (#1806), ein kritischer Duplikat-Befund am Pinterest-Pin (#1804), fehlende Host-Abnahme-Evidenz für den n8n-Pin (#1809), zwei überfällige Rechtsfristen (#1233, #1028). Jeder dieser Fälle schließt nur mit **Evidenz**, nie mit Behauptung. → Cluster C6/C7

**Dauerhafte Heilung heißt deshalb:** erst die Plattform-Garantien bauen (Artefakte, Writer, Scheduler, Budgets), dann den Content-Fluss entklemmen, dann jeden Befund mit seiner eigenen Abnahme-Evidenz schließen. Reihenfolge ist nicht beliebig – die Phasen unten sind abhängigkeitsgeordnet.

---

## 1. Verifizierte Ausgangslage (28.12.2026, lokal reproduziert)

Alle folgenden Aussagen wurden auf `cb7874cd` mit den genannten Kommandos nachgemessen (Details Anhang B):

| Prüfung | Ergebnis | Bedeutung |
|---|---|---|
| `python3 scripts/faktenfrische_befund_akte.py --check` | ✅ grün (679 offene Befunde, Stichtag 28.12.2026) | #1806 ist durch `cb7874c` selbst vermutlich geheilt – Schließung erst nach grünem Workflow-Lauf auf `main` |
| `python3 scripts/cadence_guard.py --check` | 🛑 rot: 25.12.2026 nur 0 Posts (Min. 2) im Prüffenster | #1389 ist echt; der Tag ist vergangen und **nicht nachholbar** (keine Rückdatierung) – Fenster rückt vor |
| `python3 scripts/engine_capacity.py` | 25 frei disponierbare AUTO-Themen, FACHFREIGABE **geschlossen (8/3)** | Themenmangel ist nicht die Ursache; Bahndurchsatz ist es |
| `python3 scripts/slot_wache.py --pruefen --ohne-dispatch` | Quote offen (0/2 LIVE), verpasste Slots: `content-engine-v2.yml`, `kadenz-endkontrolle.yml` | Nachhol-Mechanik existiert, muss verlässlich ausgelöst werden (Phase 3) |
| `python3 scripts/n8n_schutz_wache.py --abnahme` | 🛑 keine Host-Abnahme-Evidenz für Pin `3.7.4` in `data/n8n_abnahmen/` | #1809 ist ein **Operator-Evidenz**-Fall, kein Codefehler – lokaler Selbsttest der Wache ist grün |
| `python3 scripts/automation_premium_audit.py --strict` | Exit 1: **1 Job ohne Timeout** = `pillow-patchwerk-freigabe.yml` (Job `freigabe`) | Teil von #1693, exakt lokalisiert |
| `python3 -m unittest …` (5 Tests aus #1693) | **4 Fehler:** (1) `${{ }}`-Interpolation in `pillow-patchwerk-freigabe.yml` Steps 6,7,8,10; (2)+(3) Startauswahl-Fallback-Strings fehlen in `layouts/_partials/home_info.html`; (4) roher `git push` in `cover-neu-rendern.yml:163` | #1693 ist kein CI-Flackern, sondern Code-/Template-Drift seit 25.12. |
| Run-Annotationen #1698 | `TAGESDEFIZIT – Endabnahme meldet LIVE unter dem Minimum` | WF-A535-Klassifizierer klickt korrekt auf TAGESDEFIZIT (kein FRÜHABBRUCH/RELEASE-CRASH/SYNCHRONVERLUST) |
| Run-Annotationen #1803 / #1519 | „The job has exceeded the maximum execution time“ (30 m bzw. 15 m) | Beide „cancelled“-Issues sind **Timeouts**, keine Concurrency-Abbrecher (`cancel-in-progress: false`) |
| Run-Annotationen #1650 | `pillow_wache.py --selftest` Exit 2 (G6: Rückbau überfällig) + `alerting_heartbeat.py --selftest` Exit 2 (D9: 1 Workflow nicht auf Wacht-Liste) | Lokalisierbar grün auf aktuellem Stand → **zustandsabhängige Selbsttests** sind selbst der Defekt (Phase 4) |
| Python-Versionen | `sprach-qualitaet-pipeline.yml` nutzt **3.11**, alle anderen 3.12; Pillow-Wheel ist `cp312` | #1744 (`pip install --require-hashes` rot) ist mit #1794 **derselbe** Artefakt-Defekt |
| `grep contents: write .github/workflows/*.yml` | **67 Workflows** | Umfang der Writer-Migration in #1748 |
| Bot-Watchdog-Läufe (Schedule) | Stark unregelmäßige Startzeiten über 26.–28.12. | #1515 hardwarenah bestätigt, nicht nur historisch |

Nicht reproduziert/verifiziert (bewusst ehrlich): lokale Pillow-Installation (Sandbox-Python 3.11 vs `cp312`-Wheel – selbst ein Beleg für C1), vollständiger `selftest_runner.py`-Lauf (Zeitlimit; Einzel-Selbsttests oben stattdessen gezielt gefahren), Live-Prüfung der #1028-Kennzeichnung (Phase 7).

---

## 2. Issue-Landkarte: 20 Issues + 4 PRs → 7 Cluster

| Cluster | Issues | Kernsatz der dauerhaften Heilung |
|---|---|---|
| **C1 Artefakt-Plattform** | #1753 libraqm, #1794 linux-only Pin, #1744 pip-install | Pro Plattform/Python ein repariertes, gehashtes Wheel mit PEP-508-Markern; Eichprobe im sauberen Container ohne System-libs |
| **C2 Content-Fluss** | #1690 Tagesdefizit, #1699 Engine liefert nicht, #1701 P1 0/2 öffentlich, #1698 WF-A535, #1389 Fehltag, #1650 Reserve | Bahndurchsatz + Alterns-Eskalation + Reserve-Policy; 7 Tage ≥2 LIVE/Tag als Abnahme |
| **C3 Scheduler** | #1515 Cron-Lieferung | Externer Trigger mit Idempotenz-Schlüssel + GitHub-Schedule nur noch Fallback; Fehlslots werden intraday nachgeholt, nie rückdatiert |
| **C4 Laufzeit & Test-Wahrheit** | #1693 Regressionen, #1803 Governance-Timeout, #1519 Sicherheits-Wache, #1350 Scorecard | Timeout-Budgets pro Job, hermetische/uhrfeste Selbsttests, konkrete Code-Reparaturen (Abschnitt Phase 4) |
| **C5 Writer-Governance** | #1748 Branch-Schutz | Alle 67 Schreiber auf Branch+PR über eine Writer-App mit kurzlebigen Tokens; Rot-Probe beweist den Schutz |
| **C6 Audit & Einzigartigkeit** | #1806 Befund-Akte, #1804 Duplikat-Pin/Audit | Akte heilt-im-Lauf statt hinterher; Duplikat-Gate vor Veröffentlichung statt Bericht danach; erlaubte Boilerplate als Register |
| **C7 Evidenz & Recht** | #1809 n8n-Host-Abnahme, #1233 Partnerbedingungen, #1028 KI-VO | Operator-Evidenz erzeugen, dann schließen – #1028 ausdrücklich **nicht** vorzeitig schließen |

**Offene PRs:** #1812 Pillow-Werkbank (#1794, MERGEABLE/UNSTABLE, Checks offen) → Phase-1-PR1. #1811 PR-Bestand-Wache (MERGEABLE/UNSTABLE) → unabhängig, nach Check-Klärung. #1810 n8n-Host-Abnahme (MERGEABLE/UNSTABLE) → Phase 7, Evidenz-Pfad mitprüfen. #1802 „PR-Bestand schließen“ (CONFLICTING/DIRTY, Mega-PR) → **nicht** im Ganzen rebasen/mergen; thematisch zerlegen (Takt-Verfassung, Dependabot, Faktenfrische, GSC, 36 Stempel, Audit-Schließpfad), jede Scheibe einzeln gegen aktuelles `main` reviewen, #1802 danach schließen.

---

## 3. Prinzipien (Profi-Agentur-Niveau, nicht verhandelbar)

1. **Kein Grün ohne Messung.** Jeder Abschluss braucht die Evidenz, die im jeweiligen Issue/Runbook als Schließpfad steht (Workflow-Lauf, Eichprobe, `--check`-Ausgabe) – verlinkt im Issue, nicht behauptet.
2. **Reproduzierbarkeit überall gleich:** CI, lokal (macOS/Linux/Windows), sauberer Container – dieselben Hashes, dieselben Marker, dieselbe Python-Version (3.12 als einziger Standard).
3. **Fail-closed, aber aussagekräftig:** Rot muss importierbar sagen *warum* (TAGESDEFIZIT vs. FRÜHABBRUCH vs. RELEASE-CRASH existieren schon – dieses Muster auf alle Wachen ausrollen).
4. **Keine Direkt-Pushes.** Schreibende Automation landet über Branch+PR; der Branch-Schutz hat keine Blankett-Ausnahme. Break-Glass ist ein dokumentiertes Verfahren mit Pflicht-NachPR, kein Dauer-Bypass.
5. **Scheduling ist ein Verteilungsproblem:** Idempotenz pro Zeit-Slot, Nachholung am selben Tag vorwärts, ehrliches Melden von Fehltagen, keine Rückdatierung.
6. **Selbsttests sind hermetisch:** kein Selbsttest hängt an Live-Bestand, Kalenderdatum oder Netz, außer er heißt ausdrücklich „Live-Probe“ und hat eine eigene Issue-Identität.
7. **WIP-Limits für Risiko bleiben:** FACHFREIGABE (YMYL/Hochrisiko) wird nie automatisch freigegeben – erhöht wird der *Durchsatz der Prüfung*, nicht die Schwelle.
8. **Kleine PRs, eine Sache je PR**, gegen aktuelles `main`, mit den Required-Checks, die in Phase 2 als Schutz etabliert sind.

---

## 4. Phasenplan (abhängigkeitsgeordnet, parallele Spuren markiert)

### Phase 0 – Baseline einfrieren (T+0 bis T+2) · *sofort, blockiert nichts, schützt alles*

- Alle 9 rot zitierten Runs auf aktuellem `main`-HEAD **frisch nachfahren** (teils sind sie auf älteren SHAs gelaufen; #1806 und die zwei Reserve-Selbsttests wirken auf `cb7874c` bereits anders). Ergebnis: Baseline-Tabelle (Issue → aktueller Zustand rot/grün/heilt-sich) ins Repo (`docs/HIGHEND-SANIERUNG-BASELINE-2026-12-28.md`), damit niemand mehr gegen Geister kämpft.
- **Merge-Freeze für #1810/#1811/#1812**, bis ihre Checks je einzeln verstanden sind (offene/leere CodeQL-python-Checks in #1812 sind kein Grün). Ausnahme: diese Plan-Dokumentation selbst.
- Writer-Inventur starten (Phase 2, lange Vorlaufzeit): Tabelle aller 67 `contents: write`-Workflows + PATs/App-Rechte: Akteur, Zielpfade, Frequenz, Seiteneffekte, Risikoklasse. Ablage `docs/WRITER-INVENTUR.md`.
- Metriken-Snapshot: Schedule-Lag je zeitkritischem Workflow (letzte 14 Tage), Job-Dauern p95, Queue-Alter je Lane. Das ist die Messlatte für Phasen 3–5.
- Pro Cluster ein Owner (Operator/Frank vs. Agent) und die sechs Operator-Entscheidungen (§6) als Rückfragen formulieren.

### Phase 1 – Artefakt-Plattform Pillow (#1753, #1794, #1744) · *Spur A, Start sofort*

Ursache: Das 13.0.1-Patchwerk-Wheel (`requirements-ci.txt:566`, sha256 `1b5096c9…`) wurde auf einem Rechner **mit `libraqm-dev`** gebaut und linkt dynamisch gegen `libraqm.so.0`; die Runner-Basisfamilie liefert das nicht mehr → Deploy seit 26.12. rot. Die 27.12.-Kommentare in `deploy.yml`/`link-check.yml`/`pillow-patchwerk-freigabe.yml` („kein `libraqm-dev` mehr“) sind die richtige Richtung, aber ohne repariertes Artefakt bleibt es eine Behauptung.

1. **Python-Standard 3.12 überall festschreiben.** `sprach-qualitaet-pipeline.yml` von 3.11 auf 3.12 (heilt #1744 an der Wurzel zusammen mit Schritt 3). Eine zentrale Versionsdeklaration, gegen die ein Wachen-Check die Workflows prüft (Anti-Drift).
2. **Wheels pro Plattform bauen und reparieren:** Build im gepinnten `manylinux_2_28_x86_64`-Container (Digest-gepinnt), danach `auditwheel repair` (Linux), `delocate` (macOS), `delvewheel` (Windows) – Ziel: alle nativen Abhängigkeiten (`libraqm`, `fribidi`, `freetype`, `harfbuzz` …) **im Wheel vendored**, keine Systembibliothek als Annahme. Zuerst prüfen, ob Upstream-Pillow 13.0.1 die ImageMath-FPE bereits trägt (Vertrag `data/pillow_schutz_vertrag.json` sagt: Fix ab 13.0.1) – trägt er sie, ist das **offizielle** Wheel vorzuziehen und das Patchwerk entfällt komplett (weniger hauseigene Oberfläche). Sonst bleibt das Patchwerk, aber repariert.
3. **Pin über den Generator, nicht von Hand:** `scripts/pillow_patchwerk.py --pin-version` erzeugt die Einträge mit **PEP-508-Markern** (`; sys_platform == … and platform_machine == … and python_version == "3.12"`), je Wheel ein Hash. `manifest_guard.py` wird um eine Marker-Vollständigkeitsprüfung erweitert und läuft als Required-Check im PR (statt erst im Schedule-Lauf von #1744 zu scheitern).
4. **Eichprobe (Clean-Container-Beweis):** frischer Container **ohne** `libraqm0`/Systempakete → `pip install --require-hashes -r requirements-ci.txt` → Import, RAQM-Text-Rendering, ImageMath-FPE-Sabotageprobe (Gegenprobe mit verwundbarer Fassung muss mit SIG8 sterben). Dieselbe Probe lokal (fail-closed in `pillow_lauffaehigkeit.py`: meldet Plattform, Python, Wheel-Datei, Hash, fehlende Lib per Namen – nie wieder falsch-grün auf macOS/Windows).
5. **Brücke restlos abbauen:** verbleibende `libraqm0`-Installationen/Kommentar-Leichen in `deploy.yml` und `link-check.yml` entfernen; `DEPLOY-BLOCKADE-…` (in `docs/archiv/`) als abgeschlossen markieren.
6. **PR-Sequenz:** #1812 (Werkbank-Deklaration, läuft) → Wheel-Neubau-PR → Pin-PR. Alter Release-Asset bleibt unveränderlich bestehen (Rollback = Pin-Revert auf alte Hashmenge).

**Abnahme:** Clean-Container-Eichprobe grün auf Linux + einer Fremdplattform; `deploy.yml` und `link-check.yml` grün **ohne** `libraqm0`; Sprach-Qualitäts-Pipeline grün im Schedule-Lauf; `pillow_wache.py --selftest` (G6) grün in CI; #1753 + #1794 + #1744 mit Evidenzlinks schließbar.

### Phase 2 – Writer-Governance & Branch-Schutz (#1748) · *Spur B, längster Vorlauf – jetzt inventarisieren, dann migrieren*

1. **Inventur (aus Phase 0)** in drei Klassen schneiden: (a) schreibt Code/Inhalt, (b) schreibt generierte Reports/Daten, (c) externe Seiteneffekte (Social, GSC …). Klasse (b) wird **tagesgebündelt** (ein Sammel-PR pro Workflow und Tag statt PR-Flut) – das ist der Unterschied zwischen „agenturwürdig“ und „67 Workflows produzieren 400 PRs/Tag“.
2. **Gemeinsame Submit-Bibliothek** (`scripts/writer_submit.*`): Branch `automation/<workflow>-<run_id>` anlegen → Änderungen → PR mit Standard-Body (was, warum, Run-Link) → Required-Checks → Auto-Merge nur für die als Niedrigrisiko klassifizierte Klasse (b) ohne CODEOWNERS-Pfade. Ersetzt Handroll-`git push`-Stellen wie in `cover-neu-rendern.yml:163` (gleichzeitig #1693-Fix). Enthält Retry/Rebase gegen `main` (Reflex auf den realen Verlust in Lauf 52202760721), Konflikt = harter Fehler mit Issue, nie Force-Push.
3. **Identität & Token:** separate GitHub-App („FFC Writer“, least privilege: `contents: pull-requests/write` + `contents: read` auf Branch, **kein** Direct-Merge-Recht auf `main`), kurzlebige Installationstokens (< 1 h, `actions/create-github-app-token`), stehende PATs danach widerrufen/rotiert. Entscheidung D2 (§6) durch Operator.
4. **Ruleset härten:** `main` mit Required-Checks (u. a. Publication-Reliability, Integritäts-Siegel, manifest_guard), keine Blankett-Bypass-Akteure. Break-Glass: benannter Operator-Akteur, schriftliches Verfahren, **Pflicht**-Folge-PR, die den Notfall im Nachhinein dokumentiert und reviewt.
5. **Beweis-Probe (Pflicht aus dem Issue):** (i) ein echter Writer-Commit landet nachweislich nur über PR auf `main`; (ii) ein absichtlich rot gemachter Check blockiert einen PR-Merge; (iii) ein Direkt-Push-Versuch des Writer-Tokens auf `main` wird abgelehnt. Protokoll → `docs/WRITER-ABNAHME.md`. PR #1747 wird **nicht** allein wegen grüner Checks gemerged.
6. **Migration in Wellen:** Pilot = 3 Workflows (je eine Klasse), dann Klasse (b) gebündelt, dann (a), dann (c); pro Welle Rollback-Schalter (alter Pfad hinter Flag, eine Welle lang).

**Abnahme:** Ruleset aktiv ohne Blankett-Bypass; drei Beweis-Proben protokolliert; Audit der letzten 7 Tage zeigt keinen Direkt-Push eines Bot-Akteurs auf `main`; #1748 mit Evidenz schließbar.

### Phase 3 – Scheduler-Verlässlichkeit (#1515) · *Spur C, braucht Entscheidung D1*

1. **Option A (empfohlen) für zeitkritische Workflows** (Content-Engine, Kadenz-Endkontrolle, Slot-Wache, Blog-Health, Governance): externer Cron (Cloudflare Cron Trigger auf Operator-Ebene) ruft `POST /repos/{owner}/{repo}/actions/workflows/{id}/dispatches` mit `inputs.scheduled_for` + **Idempotenz-Schlüssel** `workflow+slot`. Das Token lebt nur als Cloudflare-Secret, Rechte: `actions: write` auf genau dieses Repo, nichts sonst. GitHub-seitig dedupliziert ein Guard (läuft für diesen Slot schon ein Lauf → neutral beenden mit Marker-Annotation).
2. **GitHub-Schedule wird Fallback, nicht Konkurrent:** Nach bewährter Shadow-Phase (14 Tage Parallelbetrieb mit Dedupe-Protokoll) werden die GitHub-Crons der zeitkritischen Workflows abgeschaltet; nicht-zeitkritische behalten sie (Option B: Fenster verbreitern, Stundenkritik entfernen).
3. **Intraday-Nachholung:** Slot-Wache als Muster generalisieren – verpasster Slot (Engine 08:10, Kadenz-Endkontrolle) wird um 14:00/20:00 Berlin **am selben Tag vorwärts** erneut dispatcht (nie rückdatiert; der Fehltag 25.12. bleibt im Cadence-Report ehrlich sichtbar und rollt aus dem Fenster).
4. **Lag-Messung als SLO:** `alerting_heartbeat` um Schedule-Lag erweitern: geplant vs. tatsächlich je Workflow, Alarm bei p95 > 15 Min. (zeitkritisch) über 3 Tage; wöchentlicher Lag-Report ins Cockpit.

**Abnahme:** 14 Tage Shadow ohne Doppel-Läufe (Dedupe-Log), danach p95-Lag < 15 Min. für zeitkritische Workflows, **null verpasste Tagesslots in 14 Tagen**; #1515 mit Lag-Statistik schließbar. *Ohne D1 (Token/freigeben) bleibt nur Option B – dann ist #1515 ehrlich als „Restrisiko akzeptiert“ zu dokumentieren statt als geheilt.*

### Phase 4 – Laufzeit-Budgets & Test-Wahrheit (#1693, #1803, #1519, #1350, #1650-Anteil) · *Spur D, konkrete Reparaturen*

**Timeouts als Budget führen, nicht als Bauchgefühl:** Für jeden Job `timeout-minutes` = p95-Dauer × 1,5 (Minimums), aus `gh run`-Historie gemessen, im Workflow kommentiert („Budget 2026-12-28: p95 18 m → 30 m“). Step-Timeouts für Install/Network/AI-Schritte. `automation_premium_audit.py --strict` bleibt das Gate (aktuell Exit 1 wegen genau eines Jobs).

| # | Defekt (lokal reproduziert) | Dauerhafte Reparatur |
|---|---|---|
| 1 | `pillow-patchwerk-freigabe.yml`: Job `freigabe` ohne Timeout; `${{ }}` direkt in `run:` (Steps 6,7,8,10) | `timeout-minutes` setzen; alle Interpolationen über `env:`-Mapping (Template-Injection schließen) – CI-Test `test_keine_github_expression_in_run_bloecken` wird grün, ohne den Test zu schwächen |
| 2 | Startseiten-Templates: Tests erwarten `warnf`-Fallback („ist nicht öffentlich im Build“, `site.RegularPages.ByDate.Reverse`) und Notnagel-`errorf` („nur %d von %d Karten … befüllbar“) in `home_info.html`; real liegen sie in `home_startauswahl.html` (24 Zeilen) mit anderem Text und **ohne** Notnagel | **Verhalten wiederherstellen statt Testtext anpassen:** Zwei-Ebenen-Muster in `home_startauswahl.html` vervollständigen (nicht-öffentlich → `warnf` + Karte auslassen; Ersatzpool aus Live-Bestand; Notnagel-`errorf` nur, wenn der Pool die Karten nicht füllt), Entscheidung D6 zum Wortlaut. Tests auf das richtige Partial zeigen **und** um eine Verhaltens-Probe ergänzen: Hugo-Build mit sabotiertem (leerem) Pool muss `warnf` statt Bau-Bruch liefern |
| 3 | `cover-neu-rendern.yml:163` roher `git push` (Fetch/Rebase handgerollt) | Über die Submit-Bibliothek aus Phase 2 routen (oder, bis Phase 2 pilotiert ist, mit `# push-wache: ausnahme – …`-Begründung **und** `git_sync.sh`-Semantik lokal nachbauen; hartes Ziel bleibt Bibliothek) |
| 4 | Uhr-Probe: `test_faktenfrische_kapazitaet` (7-Tage-Ausfall) + `test_cover_neu_rendern_schutz` datumsabhängig | Uhr injizierbar machen (Clock-Abstraktion/Fake-Date-Env im Test), Suite **hermetisch uhrfest**: grün unter 7 simulierten Kalenderdaten (CI-Schritt mit Datumssimulation) – kein „funktioniert heute zufällig“ |
| 5 | Selbsttests zustandsabhängig (#1650: `pillow_wache` G6, `alerting_heartbeat` D9 nur in CI rot) | Trennung **hermetischer Selbsttest** (Fixtures, schreibfrei, uhrfest – das verspricht der Reserve-Schritt längst im Namen) vs. **Live-Probe** (eigener benannter Schritt, eigene Issue-Identität, `alert_issue_identity.py`). `selftest_runner.py`: Pro-Skript-Timeout + Isolation (Tmpdir/Env), berichtet das erste rote Skript mit Log-Artefakt, nicht eine undurchsichtige Summe. Coverage-Lücken wie D9 („1 Workflow nicht auf Wacht-Liste“) sind dann echte Live-Befunde, keine Selbsttest-Rotz |
| 6 | Premium-Governance #1803: 30-m-Limit gerissen | Job **sharden** (Build/CWV, Secrets, Lesbarkeit, Funnel parallel statt seriell) **und** Schritt-interne Deadlines mit inkrementellem Summary-Artifact, damit ein Timeout Teilervidenz hinterlässt statt leerem Cancel. Limit nur mit Messbegründung erhöhen |
| 7 | Sicherheits-Wache #1519: 15-m-Job gerissen (Checkout als sichtbarer Schritt) | `fetch-depth: 1` wo volle Historie unnötig ist, Pip/Hugo-Cache, Job in „Quellseite offline“ + „Live-Messung“ sauber trennen mit eigenen Budgets; langsame Schritte benennen statt Gesamtlimit zu strecken |
| 8 | Sprach-Pipeline #1744 | Python 3.12 (Phase 1) + `manifest_guard` als PR-Check, damit Hash-/Marker-Drift nie wieder erst im Schedule-Lauf auffliegt |

**Release-Scorecard (#1350)** ist ein Propagator: Heilung = Upstream-Grün (Phasen 1/4/5) **plus** ehrliche Unterscheidung im Output („Upstream X rot, siehe Issue …“ vs. „eigene Messung defekt“), damit sie nicht als eigenes Phantom-Issue weiterläuft.

**Abnahme:** `publication-reliability-tests`, `content-reserve`, `sprach-qualitaet-pipeline`, `premium-governance`, `sicherheits-wache` je **3× grün in Folge, davon ≥1× als Schedule-Lauf** (reine `workflow_dispatch`-Grüns zählen nicht als Abschluss); `automation_premium_audit --strict` Exit 0; Suite grün unter 7 simulierten Daten.

### Phase 5 – Content-Fluss entklemmen (#1690, #1699, #1701, #1698, #1389, #1650-Reserve) · *Spur E, nach Phase 4 (Reserve-Blocker), parallel zu Phase 3*

Ausgangslage, gemessen: Tagesziel 2, IST 0 (25.12. öffentlich 0/2, #1701; 28.12. Engine TAGESDEFIZIT, #1698/#1690), Ursachenbündel: FACHFREIGABE geschlossen (8/3), 12 gate-gehaltene Themen (älteste 14 Tage, RS2/RS3), Reserve-Selbsttest rot → Schreibstufen gesperrt. **Reihenfolge der Heilung:**

1. **Fluss sichtbar machen (1 Tag Arbeit, höchste Hebelwirkung):** `engine_capacity.py` um Lane-Durchsatz zu erweitern – je Lane: Bestand, Zufluss, Abfluss, Alter (Median/p90), blockierte Ursache (als strukturiertes JSON, das die Issue-Klassifizierer konsumieren). Ohne diese Zahlen ist jede „Policy“ Rätselraten.
2. **Alterns-Policy für Gate-Holds:** Alter > 7 Tage → Eskalationsbericht an Operator; > 14 Tage → **Dead-Letter-Review** mit drei Ausgängen (freigeben / überarbeiten / verwerfen) – keine stille Endlos-Haltung, aber auch **keine Auto-Freigabe** bei RS2/RS3/YMYL. Ziel: null Positionen > 14 Tage ohne Entscheidung.
3. **FACHFREIGABE-Durchsatz statt Limit-Erhöhung:** Das Limit 3 ist Schutz, nicht Fehler. Kapazität der Fachprüfung an den Zufluss koppeln (gebündelte Prüftermine, Operator-Entscheidung D3); Themen, deren Risikoklasse die AUTO-Bahn erlaubt, werden per versionierter Routing-Tabelle dorthin geleitet – Hochrisiko nie.
4. **Reserve als Policy mit Ersatz-Trigger:** Mindestvorrat (Vorschlag: ≥ 6 AUTO-Themen = 3 Tage Puffer) zu Tagesbeginn; Unterschreitung + grüne Selbsttests (Phase 4) → Reserve füllt automatisch; Klassifizierer meldet den **benannten Blockern** (Selbsttest X / Themen Y / Gates Z) statt generischem „nicht bestätigt“.
5. **Tagesquote intraday absichern:** Phase-3-Checkpoints (08:00/14:00/20:00) mit Live-Gegenprobe (Sitemap/öffentliche Auslieferung wie #1701 sie misst – 25.12. war öffentlich 0/2 bei intakter Sitemap, also muss die **Engine-Auslieferung** selbst gemessen werden, nicht nur der Bau). Fehltag bleibt Fehltag (Cadence-Fenster rollt vor) – Recovery ist immer vorwärts.
6. **Einzigartigkeits-Gate vor Veröffentlichung** (Phase 6 liefert die Prüfer): kritischer Duplikat-Befund blockiert Publish, nicht erst den Wochenbericht.

**Abnahme:** **7 aufeinanderfolgende Publikationstage mit ≥ 2 LIVE-Veröffentlichungen/Tag** (Live-Probe, nicht Repo-Zählung), Cadence-Fenster ohne Fehltag, Reserve ≥ Policy an 7 Tagesstarts, null Gate-Holds > 14 Tage ohne Operator-Entscheidung, #1690/#1699/#1701/#1698/#1389/#1650 mit Evaluationslinks schließbar.

### Phase 6 – Audit-Daten & Einzigartigkeit (#1806, #1804) · *klein, aber mit System*

- **#1806 Befund-Akte:** Auf `cb7874c` ist `--check` bereits grün (679). Heilung dauerhaft: im Faktenfrische-Workflow **schreiben-then-prüfen in demselben Lauf** (bzw. die Nachzieh-Automatik als Writer-PR nach Phase 2), plus Alters-SLI der Akte im Cockpit. Schließung #1806: ein grüner Workflow-Lauf auf `main` als Evidenzlink.
- **#1804 Einzigartigkeit (kritisch):** Pinterest-Pin zum Artikel `2026-12-28-heizung-fit-fuer-den-winter-sparen-beginnt-im-spaetsommer` enthält 3 identische Phrasen im Bestand. Reparatur: (i) den konkreten Pin korrigieren/neu generieren; (ii) Pin-Generator (Pinterest-Skripte) um Satzbaustein-Rotation (Seed = Slug+Datum) und eine **Vorab-Prüfung gegen Artikel + letzte N Pins** (`bestand_einzigartigkeit_gate.py`/`check_uniqueness.py`) erweitern – ≥ Schwelle identischer Phrasen blockiert; (iii) für die Klasse „unkritisch“ (Standardformulierungen im Bestand): **erlaubte Boilerplate als versioniertes Register** führen (was als Formel gelten darf), der Audit misst nur Nicht-Register-Treffer, und die 10 häufigsten echten Formeln werden in den Templates variiert – redaktionelle Arbeit, keine Einmal-Korrektur.
**Abnahme:** Uniqueness-Audit 0 kritisch, Register im Repo, der Heizungs-Pin in korrigierter Fassung live/verifiziert; #1804 + #1806 schließbar.

### Phase 7 – Operator-Evidenz & Recht (#1809, #1233, #1028) · *Code kann hier nur vorbereiten, schließen tut Evidenz*

- **#1809 n8n:** Operator führt auf dem Host aus: `bash tools/n8n/abschalten.sh --abnahme` (Pin 3.7.4), commitet die JSON-Evidenz ohne Secrets nach `data/n8n_abnahmen/` (nach Phase 2 per PR, bis dahin Operator-PR). Danach muss `n8n-abnahme-wache` grün sein (existiert die Datei nicht/ist sie veraltet, bleibt sie zu Recht rot – kein Abschalten der Wache). PR #1810 (Host-Abnahme-Automatisierung) in dieser Phase reviewen: Erleichterung ja, Evidenzmaßstab (Inhalt wird gemessen, nicht bloß Existenz) darf nicht fallen. Eskalationskadenz der Alarmierung gegen Alarmmüdigkeit staffeln (täglich → wöchentliche Sammelwarnung), niemals Auto-Grün.
- **#1233 Partnerbedingungen CHECK24/Tarifcheck (fällig 29.11.2026, überfällig):** Evidenzpaket (AGB-/Partnerbedingungen-Stand mit Datum/Quelle je Partner) vorbereiten, rechtliche Bestätigung durch Operator. Schließung **ausschließlich** über den Actions-Lauf „Fristen-Check (Recht)“ mit `erledigt=affiliate-partnerbedingungen` (so steht es im Issue) – kein manuelles Issue-Schließen.
- **#1028 KI-VO-Maschinenlesbarkeit (fällig 02.12.2026, überfällig):** Verfahren exakt nach `docs/KI-TRANSPARENZ-ABNAHME.md` §5: Protection-Review, Nachweis, Live-Abnahme, Operator-Freigabe. Arbeitsprodukt des Plans: Abnahme-Checkliste je §5-Punkt mit Live-Probe (Kennzeichnung auf der ausgelieferten Seite maschinenlesbar nachweisen). **Ausdrücklich nicht vorzeitig schließen** – das Issue bleibt offen, bis alle §5-Schritte belegt sind.

---

## 5. Offene PRs – konkrete Behandlung

| PR | Titel | Behandlung |
|---|---|---|
| #1812 | Pillow-Werkbank deklariert und geriegelt (#1794) | Phase-1-PR1. Vor Merge: offene Checks einzeln klären (leeres CodeQL-python ist **kein** Pass), gegen `cb7874c` rebasen falls nötig. Danach erst Wheel-Neubau + Pin als Folge-PRs |
| #1811 | PR-Bestand-Wache aktiviert + Sockel 27 | Unabhängig mergebar, sobald Checks grün und „Sockel 27“ reproduzierbar nachgemessen (Kommando + Output im PR). Keine Datei-Überschneidung mit #1812 erwarten – verifizieren |
| #1810 | n8n Host-Abnahme ohne Handlauf | Phase 7. Merge erst, wenn der Evidenzpfad (Host → JSON → Wache grün) an einem echten Lauf bewiesen ist; Selbst-Erklärende-Alarme gut, Maßstab bleibt |
| #1802 | PR-Bestand schließen (Mega-PR, CONFLICTING) | **Nicht** als Ganzes retten. In Scheiben zerlegen (Takt-Verfassung / Dependabot / Faktenfrische / GSC / 36 Stempel / Audit-Schließpfad), je Scheibe eigenen PR gegen aktuelles `main` mit eigener Begründung/Evidenz; #1802 mit Verweis auf die Folge-PRs schließen. Regel ab sofort: kein PR > ~25 Dateien ohne Zerlegungsplan |

---

## 6. Entscheidungen des Operators (blockierend markiert)

| ID | Entscheidung | Betrifft | Ohne sie gilt |
|---|---|---|---|
| **D1** | Externer Cron-Trigger (Cloudflare) + enges Dispatch-Token erlaubt? | #1515, Phasen 3/5 | **FREIGEGEBEN 28.12.2026** – Worker-Slots umgesetzt (fail-closed, `DISPATCH_ENABLED=false`); Deploy + 14 Tage Shadow = Operator-Schritt (Runbook `cloudflare/automation-takt/README.md`) |
| **D2** | GitHub-App „FFC Writer“ anlegen (least privilege, kurzlebige Tokens)? | #1748, Phase 2 | **FREIGEGEBEN 28.12.2026** – Submit-Kern + Pilot umgesetzt (fail-closed); App-Anlage + Secrets = Operator-Schritt (Runbook `docs/WRITER-APP-BETRIEB.md`) |
| **D3** | Fachprüfungs-Kapazität/Kadenz für FACHFREIGABE (8 wartend) | #1690/#1699, Phase 5 | Lane bleibt geschlossen; Tagesziel hängt an AUTO allein |
| **D4** | Zeitpunkt der n8n-Host-Abnahme (Pin 3.7.4) | #1809 | Wache bleibt zu Recht rot (Alarm, kein Fehler) |
| **D5** | Rechtliche Bestätigungen #1233 + §5-Abnahme #1028 | Fristen | Beide Issues bleiben offen/überfällig |
| **D6** | Wortlaut des Startseiten-Fallbacks (Notnagel/`warnf`) wiederherstellen? | #1693 | Tests bleiben rot oder werden gegen Produktentscheidung angepasst – bewusste Wahl nötig |

---

## 7. Risiken & Rollback

| Risiko | Gegenmaßnahme |
|---|---|
| Writer-Migration bricht laufende Bots (67 Schreiber) | Pilot mit 3 Workflows, Shadow-Betrieb (PR erstellen, aber noch nicht mergen), Flag-Rückfall je Klasse für eine Welle |
| Externer Scheduler dispatcht doppelt | Idempotenz-Schlüssel + Dedupe-Guard, 14 Tage Shadow mit Log-Beweis vor Abschaltung der GitHub-Crons |
| Neues Pillow-Wheel defekt | Altes Release-Asset bleibt immutable; Rollback = Pin-Revert-PR; Eichprobe ist Merge-Gate, nicht Nachlauf |
| Content-Policy öffnet YMYL-Lücke | Risiko-Routing nur abwärts in erlaubte Klassen, FACHFREIGABE-Limit bleibt, Dead-Letter nur per Operator |
| Mega-PR #1802 Scheiben widersprechen sich | Jede Scheibe gegen `main` einzeln grün; Reihenfolge: Faktenfrische → Dependabot → GSC → Rest |

---

## 8. Globale Abnahme („dauerhaft geheilt“)

Alle Punkte gleichzeitig, über **7 aufeinanderfolgende Tage** gemessen (Schedule-Läufe, keine Handläufe):

- [ ] Deploy + Link-Check grün **ohne** `libraqm0`-Brücke, Eichprobe im Clean-Container grün
- [ ] Content-Engine: ≥ 2 LIVE/Tag (Live-Probe), Cadence ohne Fehltag, Reserve ≥ Policy, null Gate-Holds > 14 Tage ohne Entscheidung
- [ ] Publication-Reliability, Reserve, Sprach-Qualität, Premium-Governance, Sicherheits-Wache, Scorecard, Blog-Health, n8n-Abnahme: je rot-frei im Schedule-Lauf
- [ ] Schedule-Lag zeitkritischer Workflows p95 < 15 Min., null verpasste Tagesslots
- [ ] Writer-Audit: kein Direkt-Push eines Bot-Akteurs auf `main`; Rot-Probe dokumentiert
- [ ] Uniqueness-Audit: 0 kritisch · Befund-Akte aktuell (`--check` grün, Alter < 1 Tag)
- [ ] #1233 über Fristen-Workflow geschlossen; #1028 nur mit §5-Evidenz geschlossen oder begründet weiter offen
- [ ] Jedes der 20 Issues mit Evidenzlink + Abnahmekriterium geschlossen (Anhang A) – **kein** „fixed via“-Schließen ohne Laufnachweis

**Aufwand (Größenordnung, Agenten-Arbeit exkl. Operator-Zeit):** Phase 0: 0,5–1 PT · Phase 1: 2–3 PT · Phase 2: 5–8 PT (Migrationswellen) · Phase 3: 2 PT + 14 Tage Shadow · Phase 4: 3–4 PT · Phase 5: 2–3 PT · Phase 6: 1–2 PT · Phase 7: 1 PT Vorbereitung (Evidenz selbst: Operator). Kalendarisch ~3–4 Wochen mit Shadow-Fenstern.

---

## Anhang A – Schließkriterien je Issue (alle 20)

| Issue | Schließt, wenn (Evidenz im Issue verlinkt) |
|---|---|
| #1028 KI-VO | `docs/KI-TRANSPARENZ-ABNAHME.md` §5 vollständig belegt (Protection-Review, Nachweis, Live-Abnahme, Operator-Freigabe) |
| #1233 Partnerbedingungen | Fristen-Check-Lauf mit `erledigt=affiliate-partnerbedingungen` + Evidenzpaket im Repo |
| #1350 Scorecard | 3 Schedule-Läufe grün nach Upstream-Heilung; Output unterscheidet Upstream- vs. Eigenfehler |
| #1389 Fehltag-Wache | Cadence-Fenster ohne Fehltag (25.12. fällt heraus) + 7 Tage Zielerreichung (Phase 5) |
| #1515 Cron | Phase-3-Abnahme (Lag-p95 + Shadow-Protokoll) oder dokumentierte Restrisiko-Akzeptanz bei Ablehnung von D1 |
| #1519 Sicherheits-Wache | Job-Budgets eingehalten; ≥3 Schedule-Läufe grün inkl. Live-Messung |
| #1650 Content-Reserve | Hermetische Selbsttests grün; Reserve ≥ Policy an 7 Tagesstarts; BlockClassifier nennt Ursachen |
| #1690 Tagesdefizit | 7 Tage ≥2 LIVE/Tag; FACHFREIGABE-Durchsatz hergestellt (D3 gelebt) |
| #1693 Reliability-Tests | Alle 6 benannten Fehler repariert (Phase-4-Tabelle), Suite grün unter 7 simulierten Daten, `automation_premium_audit --strict` Exit 0 |
| #1698 WF-A535 | Engine liefert Planmenge; TAGESDEFIZIT tritt nicht mehr auf (7-Tage-Nachweis #1690) |
| #1699 Produktions-Wache | Wie #1690; Gate-Holds ohne 14-Tage-Leichen (Dead-Letter-Protokoll) |
| #1701 P1 öffentlich | Live-Probe öffentlich ≥2/Tag über 7 Tage (Sitemap allein genügt nicht) |
| #1744 Sprach-Pipeline | Python 3.12 + reparierte Marker-Hashes; Schedule-Lauf grün; `manifest_guard` als PR-Check aktiv |
| #1748 Branch-Schutz | Phase-2-Abnahme inkl. Rot-Probe + 7-Tage-Writer-Audit ohne Direkt-Push; #1747 nicht ohne Beweis-Hintergrund gemerged |
| #1753 libraqm | Wheel vendored/repariert, Clean-Container-Eichprobe ohne System-`libraqm0` grün, Brücke in deploy/link-check entfernt |
| #1794 Pillow-Pin plattformfest | PEP-508-Marker je Plattform (`requirements-ci.txt`, generiert), Fremdplattform-Install + `pillow_lauffaehigkeit.py` fail-closed grün gemeldet; PR #1812 gemerged |
| #1803 Premium-Governance | Sharding/Budgets umgesetzt; ≥3 Schedule-Läufe innerhalb des Limits grün, Teilergebnisse bei Timeout sichtbar |
| #1804 Einzigartigkeit | Audit 0 kritisch; Heizungs-Pin korrigiert; Boilerplate-Register aktiv; Generator-Gate blockiert Wiederholung |
| #1806 Befund-Akte | Faktenfrische-Lauf auf `main` grün mit `--check` danach; Schreiben-vor-Prüfen im Workflow verankert |
| #1809 n8n-Abnahme | Host-Abnahme-JSON für Pin aktiv im Repo, `n8n-abnahme-wache` Schedule-Lauf grün |

## Anhang B – Reproduktions-Kommandos (Baseline 28.12.2026)

```bash
python3 scripts/faktenfrische_befund_akte.py --check            # ✅ 679 (cb7874c)
python3 scripts/cadence_guard.py --check                         # 🛑 25.12. 0 Posts
python3 scripts/engine_capacity.py                               # AUTO 25 frei, FACHFREIGABE 8/3 zu
python3 scripts/slot_wache.py --pruefen --ohne-dispatch          # 0/2, Slots engine+kadenz verpasst
python3 scripts/n8n_schutz_wache.py --abnahme                    # 🛑 keine Evidenz Pin 3.7.4
python3 scripts/automation_premium_audit.py --strict             # Exit 1, 1 Job ohne Timeout (pillow-patchwerk-freigabe)
python3 -m unittest scripts.tests.test_unabhaengiger_tiefencheck.WorkflowUndContainerHaertungTests.test_keine_github_expression_in_run_bloecken \
  scripts.tests.test_startauswahl.StartauswahlRenderingTests.test_notnagel_errorf_bleibt \
  scripts.tests.test_startauswahl.StartauswahlRenderingTests.test_ersatz_statt_baubruch \
  scripts.tests.test_push_wache.PushWache.test_kein_roher_git_push_am_sync_kern_vorbei   # 4 FAIL wie in #1693
python3 scripts/pillow_wache.py --selftest                       # lokal ✅ (CI im Reserve-Lauf war Exit 2 → zustandsabhängig)
python3 scripts/alerting_heartbeat.py --selftest                 # lokal ✅ (s. o.)
grep -n "pillow @" requirements-ci.txt                           # :566 cp312-linux_x86_64, sha256:1b5096c9…
grep -l "contents: *write" .github/workflows/*.yml | wc -l       # 67
gh api repos/frank-hartung/franksfinanzcheck-blog/check-suites/<suite-id>/check-runs/<id>/annotations  # TAGESDEFIZIT / Timeouts / D9 / G6
```

## Anhang C – Betroffene Dateien je Phase (Auswahl)

- **Phase 1:** `requirements-ci.txt/.in`, `scripts/pillow_patchwerk.py`, `scripts/pillow_lauffaehigkeit.py`, `scripts/manifest_guard.py`, `.github/workflows/pillow-patchwerk-freigabe.yml`, `deploy.yml`, `link-check.yml`, `sprach-qualitaet-pipeline.yml`, `data/pillow_schutz_vertrag.json`
- **Phase 2:** alle 67 Writer-Workflows (per Inventur), `scripts/git_sync.sh`/neue Submit-Bibliothek, Ruleset-Einstellungen (GitHub-UI/API), `docs/WRITER-*.md`
- **Phase 3:** `content-engine-v2.yml`, `kadenz-endkontrolle.yml`, `slot-wache.yml`, `blog-health-daily.yml`, `premium-governance.yml` (Cron-Trigger), `alerting_heartbeat.py`
- **Phase 4:** `premium-governance.yml`, `sicherheits-wache.yml`, `pillow-patchwerk-freigabe.yml`, `cover-neu-rendern.yml`, `layouts/_partials/home_startauswahl.html` (+`home_info.html`), `scripts/tests/test_startauswahl*.py`, `test_unabhaengiger_tiefencheck.py`, `test_push_wache.py`, `test_faktenfrische_kapazitaet.py`, `test_cover_neu_rendern_schutz.py`, `scripts/selftest_runner.py`, `scripts/pillow_wache.py`, `scripts/alerting_heartbeat.py`, `release-scorecard.yml`
- **Phase 5:** `scripts/engine_capacity.py`, `content-engine-v2.yml`, `content-reserve.yml`, `kadenz-endkontrolle.yml`, Lane-/Policy-Daten, `scripts/cadence_guard.py` (nur Anzeige)
- **Phase 6:** `faktenfrische.yml`, `scripts/faktenfrische_befund_akte.py`, `scripts/bestand_einzigartigkeit_gate.py`, `scripts/check_uniqueness.py`, Pinterest-Pin-Generator-Skripte, Boilerplate-Register (neu)
- **Phase 7:** `data/n8n_abnahmen/` (Operator-JSON), `scripts/n8n_schutz_wache.py` (nur falls PR #1810 Maßstab ändert), `docs/KI-TRANSPARENZ-ABNAHME.md` (Abnahme-Checkliste), Fristen-Evidenzablage

---

## Umsetzungsstand (28.12.2026, erster Schnitt im Branch `arena/f526d16c-franksfinanzcheck-blog`)

- [x] **Phase 0:** Baseline mit frischen Messungen (`docs/HIGHEND-SANIERUNG-BASELINE-2026-12-28.md`), PR-Bestand bewertet (#1811 enthält einen defekten Pillow-Hunk – verklebte `else`/`fi`-Zeilen; nicht wie besehen mergen), Writer-Inventur erzeugt (`scripts/writer_inventur.py`, `docs/WRITER-INVENTUR.md`)
- [x] **Phase 4 (konkret):** Pillow-Freigabe mit Timeout + `env:` statt `${{ }}` in `run:` (Premium-Audit `--strict` wieder Exit 0), Startseiten-Fallback im realen Partial wiederhergestellt (D6-Entscheidung umgesetzt), Cover-Push über `git_sync.sh --push-only`, Cover-Schutztest uhrfest, Faktenfrische-Sockel 23 → 27 nachgemessen
- [x] **Phase 1 (Vorbereitung):** Python-3.12-Standard in allen Workflows + Drift-Test (#1744-Ursache beseitigt), Pillow-Lauffähigkeit benennt Plattform/Python fail-closed in jeder Kennung (#1794)
- [ ] **Phase 1 (Wheel-Neubau):** CI-Bau des reparierten Wheels + Pin mit PEP-508-Markern nach Merge der Freigabe-Härtung (lokal weder 3.12 noch Asset-Download verfügbar)
- [x] **Phase 3 (Code, D1 freigegeben):** Exakte Slots im bestehenden Takt-Worker (Content-Engine 06:10/14:10/17:40, Kadenz-Endkontrolle 10:35/16:35/19:35/21:35 Mo/Mi/Fr, Blog-Health 05:45, Governance Mo 05:15 UTC) mit SHA-256-Idempotenzschlüssel `slot-<…>` (vor POST im DO gespeichert), Shadow-Dedupe gegen GitHub-Cron, strikte Laufbuch-Lesung, 27 Worker-Tests grün; die vier Ziel-Workflows akzeptieren `scheduled_for`/`idempotency_key`/`dispatch_source` als Dispatch-Inputs. Offen (Operator): Deploy (Beobachtung → Aktiv), 14 Tage Shadow, dann GitHub-Crons der vier Workflows abschalten, Lag-p95-Ausweis
- [x] **Phase 2 (Pilot, D2 freigegeben):** Submit-Kern `scripts/writer_submit.py` (Branch `automation/<workflow>-<run-id>` + PR, genau ein Rebase-Versuch, Konflikt = harter Fehler, **niemals** Force-Push, fail-closed ohne Token; hermetischer Selbsttest mit Bare-Remote + `gh`-Stub: PR-Weg/No-op/Never-Force), Inventur erkennt `writer_submit` als PR-Schreibweg (85 Schreiber), erster Pilot `kennzahlen-radar.yml` migriert (App-Token SHA-gepinnt, Checkout nur mit App-Token, `GITHUB_TOKEN` nur `read`, Submit statt Direkt-Push). Live-Befund: Die drei aktiven Rulesets auf `main` enthalten **keine** `pull_request`-Regel – PR-Pflicht wird erst nach vollständiger Migration scharf geschaltet. Offen (Operator): App „FFC Writer“ + Secrets (Runbook `docs/WRITER-APP-BETRIEB.md`), Pilot-Abnahme, Wellen-Rollout, Ruleset + `docs/WRITER-ABNAHME.md`
- [ ] **Phase 5/6/7:** wie geplant; Phase 5 braucht D3 (Fachprüfungskapazität), Phase 6/7 Operator-Evidenz (D4/D5); Phase-4-Schedule-Grün bleibt Vorbedingung für die globale Abnahme

*Planung erstellt 28.12.2026 auf Basis der Issue-/Run-/PR-Evidenz und lokaler Reproduktion. Umsetzung startet mit Phase 0 + Phase 1; Phase 2 (Writer) und Entscheidung D1 (Scheduler) sind die kritischen Pfade für „dauerhaft“.*
