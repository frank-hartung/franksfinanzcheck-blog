# HIGHEND-SANIERUNG – BASELINE (Phase 0, 28.12.2026)

**Basis:** `main` @ `cb7874cd` · **Plan:** `docs/HIGHEND-SANIERUNG-DUERHAFT-2026-12-28.md` ·
**Zweck:** Alle 20 Issues + 4 offenen PRs auf dem Stand vom 28.12.2026 nachgemessen,
damit niemand gegen Geister kämpft. Was hier „grün“ ist, wurde mit dem genannten
Kommando auf aktuellem `main`-Stand gefahren – nicht aus alten Run-Texten übernommen.

---

## 1. Nachgemessener Ist-Zustand (28.12.2026, lokal)

| Prüfung | Kommando | Ergebnis | Issue |
|---|---|---|---|
| Befund-Akte | `python3 scripts/faktenfrische_befund_akte.py --check` | ✅ grün (679 offene Befunde, Stichtag 28.12.2026) | #1806 vermutlich bereits durch `cb7874c` geheilt – Schließung erst nach grünem Workflow-Lauf als Evidenz |
| Kadenz | `python3 scripts/cadence_guard.py --check` | 🛑 rot: 25.12.2026 nur 0 Posts (Min. 2) im Prüffenster | #1389 echt; Tag vergangen, **nicht nachholbar** (keine Rückdatierung), Fenster rückt vor |
| Kapazität | `python3 scripts/engine_capacity.py` | 25 frei disponierbare AUTO-Themen; FACHFREIGABE **geschlossen (8 wartend / Limit 3)** | #1690/#1699: Themen sind da, die Bahn ist verklemmt |
| Slots | `python3 scripts/slot_wache.py --pruefen --ohne-dispatch` | Quote offen (0/2 LIVE); verpasste Slots: Engine + Kadenz-Endkontrolle | Nachhol-Mechanik existiert, Auslöser unzuverlässig → Phase 3 |
| n8n-Abnahme | `python3 scripts/n8n_schutz_wache.py --abnahme` | 🛑 keine Host-Abnahme-Evidenz für Pin `3.7.4` in `data/n8n_abnahmen/` | #1809 = Operator-Evidenz, kein Codefehler (Selbsttest der Wache grün) |
| Premium-Audit | `python3 scripts/automation_premium_audit.py --strict` | 🛑 Exit 1: genau **1 Job ohne Timeout** (`pillow-patchwerk-freigabe.yml`, Job `freigabe`) | Teil von #1693 |
| Regressionen (5 Tests) | `python3 -m unittest …` (Details §2) | 🛑 **4 Fehler** lokal reproduziert | #1693 ist Code-Drift, kein CI-Flackern |
| Pillow-Upstream | PyPI `Pillow/json` | Neueste Fassung weiter **13.0.0** – der ImageMath-Fix ist nicht released | Patchwerk bleibt nötig; kein fremdes Wheel zum Pinnen |
| Pillow-Wheel selbst | Download + `readelf -d` | ⚠️ aus der Sandbox **nicht prüfbar** (Release-Asset-Host antwortet EOF) | NEEDED-Inspektion bleibt CI-Eichprobe; kein Blinder-Ersatz |

Run-Annotationen der rot zitierten Läufe (gelesen, nicht geraten):

- **#1698 (WF-A535):** `TAGESDEFIZIT – Endabnahme meldet LIVE unter dem Minimum` – Klassifizierer klickt korrekt, Engine liefert zu wenig.
- **#1803 (Premium-Governance):** „The job has exceeded the maximum execution time of 30m0s“ – Timeout, kein Concurrency-Abbruch.
- **#1519 (Sicherheits-Wache):** gleiches Bild mit 15m-Limit beim „Quellseite“-Job.
- **#1650 (Content-Reserve):** `pillow_wache --selftest` Exit 2 (G6) + `alerting_heartbeat --selftest` Exit 2 (D9) **im CI-Lauf**, lokal auf `cb7874c` beide grün → zustandsabhängige Selbsttests sind selbst der Defekt.
- **#1350 (Release-Scorecard):** Propagator – meldet Upstream-Rot als eigenes Rot.
- **#1809 (n8n):** Schritt „Host-Abnahme-Evidenz prüfen“ rot, Eigenprüfung grün → Wache gesund, Evidenz fehlt.

## 2. Die vier reproduzierten Code-Defekte (#1693) – Befund je Test

| Test | Lokal heute | Ursache |
|---|---|---|
| `test_keine_github_expression_in_run_bloecken` | 🛑 `pillow-patchwerk-freigabe.yml` Steps 6, 7, 8, 10 | `${{ … }}` direkt in `run:` (Template-Injection-Risiko) + fehlendes `timeout-minutes` |
| `test_notnagel_errorf_bleibt` / `test_ersatz_statt_baubruch` | 🛑 Strings fehlen in `home_info.html` | Logik ins Partial `home_startauswahl.html` umgezogen, Fallback dabei verloren |
| `test_kein_roher_git_push_am_sync_kern_vorbei` | 🛑 `cover-neu-rendern.yml:163` | Handgerolltes `git fetch/rebase/push` am Sync-Kern vorbei |
| `test_deklariertes_ki_cover_und_ausnahme_sperren` (Uhr-Probe) | 🛑 unter −97-Tage-Uhr | Feste Daten (2026-12-28…2027-03-31) im Test – der Test wurde selbst zum Datumsbefund |
| `test_sieben_tage_ausfall_…` | 🛑 Sockel 23 → 9 zusätzliche Fristlücken | Bestand wuchs über die Kalibrierung; Test misst die tragende Zahl selbst (26 ab Tag 3) |

## 3. Offene PRs – Stand heute (nicht gemerged, nicht bewertet „grün“)

| PR | Mergeable | Checks (28.12.) | Urteil für die Sanierung |
|---|---|---|---|
| #1812 Pillow-Werkbank (#1794) | MERGEABLE/UNSTABLE | Alle grün **außer** `gate`/`regression` pending | Solide Phase-1-Vorarbeit (Werkbank-Deklaration linux/x86_64/3.12, Schreibstellen geriegelt). **Kein** Multi-Plattform-Wheel, keine PEP-508-Marker – der Kern von #1794/#1753 bleibt Phase 1. Nach grünen Gate-Läufen separat mergebar. |
| #1811 PR-Bestand-Wache + Sockel | MERGEABLE/UNSTABLE | `gate` **FAIL**, `regression` pending, sonst grün | **Nicht wie besehen mergen:** (1) Die Pillow-Freigabe-Datei enthält verklebte Zeilen (`echo "…" else`, `"$WHEEL" fi`) – der Shell-Block ist syntaktisch/logisch kaputt, obwohl die Checks das nicht sehen (kein Lauf führt den Block aus). (2) `home_startauswahl`- und Cover-Schutz-Hunks sind inhaltlich brauchbar, werden durch diesen Branch sauber ersetzt. Die neue `pr-bestand-wache.yml` ist eigenständig wertvoll – nach Rebase ohne die defekten Hunks erneut prüfen. |
| #1810 n8n-Host-Abnahme | MERGEABLE/UNSTABLE | `gate` grün, `regression` pending | Phase 7: Merge erst, wenn der Evidenzpfad Host → JSON → Wache grün an einem echten Lauf bewiesen ist. |
| #1802 PR-Bestand schließen | CONFLICTING/DIRTY | keine Checks | Nicht als Ganzes retten – in Scheiben zerlegen (Plan §5). |

## 4. Writer-Inventur (Phase-2-Messgrundlage)

Erzeugt am 28.12.2026 mit `scripts/writer_inventur.py` → `docs/WRITER-INVENTUR.md`
(`--check` hält die Datei driftfrei):

- **109** Workflows, **78** zeitgesteuert (Cron)
- **83** mit irgendeinem Schreibrecht, davon **65** mit `contents: write`
  (Grep-Oberfläche zeigt 67 – zwei Treffer sind Text-Erwähnungen, keine Deklarationen)
- **0** ohne Job-Timeout (nach Phase-4-Fix in diesem Branch; vorher genau 1)
- **1** ohne Concurrency-Vertrag: `auto-assign-pr.yml`
- Push-Wege: **60** über `git_sync.sh`, **4** PR-fähig, **0** rohe `git push` (nach diesem Branch), **19** „Schreibweg unklar“ (überwiegend Issue-/API-Rechte statt Repo-Pushes)

## 5. In diesem Branch bereits umgesetzt (Phase 0 + Phase 4 konkret, Phase 1 Vorbereitung)

1. **Pillow-Freigabe gehärtet** (`pillow-patchwerk-freigabe.yml`): `timeout-minutes: 45`,
   `runs-on: ubuntu-24.04` statt `ubuntu-latest`, alle `${{ … }}` aus `run:`-Blöcken
   in `env:` überführt (korrekt, mit eigenen Zeilen für `else`/`fi`). Damit:
   Tiefencheck-Test grün, `automation_premium_audit --strict` Exit 0 (vorher Exit 1).
2. **Startseiten-Fallback wiederhergestellt** (`layouts/_partials/home_startauswahl.html`):
   zurückgehalten → `warnf` + Ersatz aus `site.RegularPages.ByDate.Reverse`;
   Quelle fehlt → harter `errorf`; Notnagel „nur %d von %d Karten … befüllbar“.
   Tests auf das reale Partial und den Zwei-Antworten-Vertrag umgestellt
   (Produktentscheidung D6 aus dem Plan – bitte gegenprüfen).
3. **Cover-Push über den Sync-Kern** (`cover-neu-rendern.yml`): Hand-Fetch/Rebase/`git push`
   ersetzt durch `BRANCH=main bash scripts/git_sync.sh --push-only`
   (Retry-Runden + Klassifikation + harter Konflikt-Stopp).
4. **Uhrfester Cover-Schutztest**: relative Daten + Negativprobe (abgelaufene Ausnahme
   schützt nicht). Grün bei Echtuhr **und** unter −97-Tage-Uhr.
5. **Faktenfrische-Sockel kalibriert**: 23 → **27** mit NACHMESSUNG in
   `data/agent_reach/faktenfrische.yaml`; der Ausfalltoleranz-Test ist damit lokal grün
   (alle Starts 3/10/20). Nächste Rekalibrierung nennt der Test selbst.
6. **Python-3.12-Standard**: fünf Workflows von 3.11 auf 3.12 (u. a. die
   Sprach-Qualitäts-Pipeline aus #1744) + Regressionstest
   `test_python_version_standard.py`, der Drift künftig als Rot-Preis zeigt.
7. **Pillow-Umgebung fail-closed benannt** (`pillow_lauffaehigkeit.py`): jede Kennung
   trägt Plattform/Maschine/Python – auch wenn Pillow gar nicht lädt (#1794);
   Sabotage-Probe im Selbsttest ergänzt.
8. **Writer-Inventur als Werkzeug** (`scripts/writer_inventur.py` + Bestandstest):
   erzeugt `docs/WRITER-INVENTUR.md`, `--check` als Drift-Wache in der Suite.

**Lokal verifiziert (28.12.):** 43 Tests rund um Startauswahl/Push-Wache/neue Tests grün
(Hugo-Integrationstest übersprungen – kein Hugo in der Sandbox; läuft in CI),
Tiefencheck grün, Premium-Audit Exit 0, alle 109 Workflows YAML-parsbar,
`bash -n` über alle `run:`-Blöcke der drei geänderten Workflows sauber,
Pillow-Selbsttests (Patchwerk 42, Wache 33, Lauffähigkeit 6) grün.

## 6. Was dieser Branch bewusst NICHT tut (Folge-Phasen, Plan §4)

- **Phase 1 (Wheel-Neubau):** Das reparierte Multi-Plattform-Wheel entsteht per
  `pillow-patchwerk-freigabe.yml` (CI-Bau) nach Merge dieser Härtung – lokal ist weder
  Python 3.12 noch der Download des alten Wheels verfügbar. Danach Pin mit PEP-508-
  Markern über den Generator; `libraqm0`-Brücke in Deploy/Link-Check ist bereits
  (27.12.) entfernt und bleibt entfernt, bis die Eichprobe das neue Wheel trägt.
- **Phase 2 (Writer-Migration):** Inventur liegt vor; Migration braucht Entscheidung
  **D2** (Writer-App) und erfolgt in Wellen (Pilot → Reports gebündelt → Inhalt).
- **Phase 3 (Scheduler):** Braucht Entscheidung **D1** (externer Cron-Trigger + Token).
  Ohne D1 bleibt #1515 dokumentiertes Restrisiko (Option B).
- **Phase 5 (Content-Fluss):** Erst wenn Phase-4-Läufe im Schedule grün sind;
  Entscheidung **D3** (Fachprüfungs-Kapazität) offen.
- **Phase 7 (Evidenz/Recht):** #1809 Host-Abnahme (Operator, D4), #1233/#1028
  Rechtsbestätigungen (D5) – Code bereitet nur vor.

## 7. Offene Operator-Entscheidungen (Plan §6, unverändert)

D1 externer Cron-Trigger · D2 Writer-App · D3 Fachprüfungs-Kadenz ·
D4 n8n-Host-Abnahme-Zeitpunkt · D5 Rechtsbestätigungen · D6 Startseiten-Vertrag
(in diesem Branch umgesetzt wie in §5.2 beschrieben – Widerspruch bitte jetzt melden).
