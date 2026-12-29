# WRITER-INVENTUR – wer schreibt, wie schreibt er?

> Erzeugt von `scripts/writer_inventur.py --schreiben` aus den Workflow-Dateien. Nicht von Hand editieren – bei Drift ist `writer_inventur.py --check` rot. Grundlage der Writer-Migration in Issue #1748 (Branch-Schutz ohne Blankett-Bypass).

## Zusammenfassung

- Workflows gesamt: **110**
- mit Schreibrecht: **85** (davon `contents: write`: 64)
- davon zeitgesteuert (Cron): **79**
- ohne Job-Timeout: **0**
- ohne Concurrency-Vertrag: **1**
- mit rohem `git push`: **1** (1 Workflows)

Migrationsklassen (Vorschlag Phase 2):
- lesend: 25
- PR-fähig: 5
- über git_sync.sh: 60
- Sonderweg (begründet): 1
- Sonderweg prüfen: 0
- Schreibweg unklar: 19

## Bestand

| Workflow | Datei | Cron | Dispatch | Rechte (write) | Push-Weg | Timeout | Concurrency | Klasse |
|---|---|---|---|---|---|---|---|---|
| Abhängigkeits-Schutz · Selbstheilung | `abhaengigkeits-selbstheilung.yml` | `18 6 * * *` | ja | checks, contents, pull-requests | git_sync.sh, gh pr create | ja | ja | PR-fähig |
| Affiliate-Health (Wochenwache) | `affiliate-health.yml` | `30 9 * * 1` | ja | contents, issues | git_sync.sh | ja | ja | über git_sync.sh |
| Affiliate-Integritäts-Wache (täglich) | `affiliate-integrity-daily.yml` | `0 4 * * *` | ja | actions, contents, issues | git_sync.sh | ja | ja | über git_sync.sh |
| AGC-Autopilot (Recherche & Kalender) | `agc-autopilot.yml` | `45 3 * * *` | ja | contents | git_sync.sh | ja | ja | über git_sync.sh |
| Agent-Reach Internet-Recherche | `agent-reach-research.yml` | `15 6 * * 1` | ja | contents, issues | git_sync.sh | ja | ja | über git_sync.sh |
| Fehler-Alerting | `alert-on-failure.yml` | – | ja | issues | git_sync.sh | ja | ja | über git_sync.sh |
| Alerting-Herzschlag (workflow_run-Zustellung) | `alerting-heartbeat.yml` | `47 4 * * *` | ja | issues | – | ja | ja | Schreibweg unklar |
| Alt-Text-Gemini-Probe (manuell) | `alt-text-gemini-probe.yml` | – | ja | – | – | ja | ja | lesend |
| Externe Autorität & Distribution | `authority-radar.yml` | `17 7 5 * *` | ja | contents, issues | git_sync.sh | ja | ja | über git_sync.sh |
| 🤖 Auto-Assign PR zu frank-hartung | `auto-assign-pr.yml` | – | – | pull-requests | – | ja | NEIN | Schreibweg unklar |
| Automation-Takt Vertragstests | `automation-takt-tests.yml` | – | ja | – | – | ja | ja | lesend |
| Backlink-Automation | `backlink-weekly.yml` | `0 9 * * 1` | ja | contents | git_sync.sh | ja | ja | über git_sync.sh |
| Backup-Frischwache (operative RPO-Wache) | `backup-frischwache.yml` | `0 13 * * *` | ja | actions | – | ja | ja | Schreibweg unklar |
| Offsite-Backup | `backup-offsite.yml` | `0 3 * * *` | ja | – | – | ja | ja | lesend |
| Befundakte nachziehen | `befund-akte-nachziehen.yml` | `47 */3 * * *` | ja | contents | git_sync.sh | ja | ja | über git_sync.sh |
| Bestands-Regressionswache | `bestand-regression-wache.yml` | `17 5 * * *` | ja | issues | – | ja | ja | Schreibweg unklar |
| Beweis-Gate (Beweissystem) | `beweis-gate.yml` | – | ja | – | – | ja | ja | lesend |
| Blog-Gesundheits-Check (täglich) | `blog-health-daily.yml` | `45 5 * * *` | ja | contents, issues | git_sync.sh | ja | ja | über git_sync.sh |
| Bot-Watchdog | `bot-watchdog.yml` | `5 * * * *`<br>`30 8 * * *` | ja | actions, contents, issues | git_sync.sh | ja | ja | über git_sync.sh |
| Marken-Oberfläche (öffentliche Sichtbarkeit) | `brand-surface-guard.yml` | `20 4 * * *` | ja | contents, issues | – | ja | ja | Schreibweg unklar |
| Cockpit | `cockpit.yml` | `10 20 * * *` | ja | contents | git_sync.sh | ja | ja | über git_sync.sh |
| Code-Selbstheilung · Heilungs-PR | `code-selbstheilung.yml` | `38 6 * * *` | ja | checks, contents, pull-requests | git_sync.sh, gh pr create | ja | ja | PR-fähig |
| CodeQL-Sicherheitswache | `codeql.yml` | `30 3 * * 1` | ja | pull-requests | – | ja | ja | Schreibweg unklar |
| Content-Engine v2 | `content-engine-v2.yml` | `10 6 * * 1,3,5`<br>`10 14 * * 1,3,5`<br>`40 17 * * 1,3,5` | ja | actions, contents, issues | git_sync.sh | ja | ja | über git_sync.sh |
| Content-Reserve (täglicher Vorrat) | `content-reserve.yml` | `25 3 * * *` | ja | contents, issues | git_sync.sh | ja | ja | über git_sync.sh |
| Cover neu rendern (Renderwechsel ausführen) | `cover-neu-rendern.yml` | – | ja | actions, contents | roh ×1 (Ausnahme) | ja | ja | Sonderweg (begründet) |
| Dependabot Auto-Merge | `dependabot-automerge.yml` | – | – | contents, pull-requests | – | ja | ja | Schreibweg unklar |
| Deploy-Catchup | `deploy-catchup.yml` | `20 * * * *` | ja | actions | – | ja | ja | Schreibweg unklar |
| Deploy auf GitHub Pages | `deploy.yml` | – | ja | contents, id-token, issues, pages | git_sync.sh | ja | ja | über git_sync.sh |
| Design-Varianten | `design-varianten.yml` | `45 6 * * 1` | ja | contents | git_sync.sh | ja | ja | über git_sync.sh |
| E2E-Tests (Playwright) | `e2e.yml` | `0 5 * * *` | ja | – | – | ja | ja | lesend |
| Endredaktion | `endredaktion.yml` | `48 5 * * 1-6` | ja | contents | git_sync.sh | ja | ja | über git_sync.sh |
| Entity-Marken-Gate (Marken-Identität) | `entity-marken-gate.yml` | – | ja | – | – | ja | ja | lesend |
| Faktenfrische (Bestand) | `faktenfrische.yml` | `40 4 * * *` | ja | contents, issues | git_sync.sh | ja | ja | über git_sync.sh |
| FrankAutoOps-Report | `frankautoops-report.yml` | `45 4 * * 1` | ja | contents | git_sync.sh | ja | ja | über git_sync.sh |
| Fristen-Check (Recht) | `fristen-check.yml` | `55 5 * * *` | ja | contents, issues | git_sync.sh | ja | ja | über git_sync.sh |
| GSC-Abdeckung – Wochenbericht | `gsc-abdeckung-woche.yml` | `17 5 * * 1` | ja | – | – | ja | ja | lesend |
| GSC-Tageslauf (Daten + Indexierungs-Anfragen) | `gsc-import.yml` | `17 5 * * *` | ja | contents, pull-requests | git_sync.sh, gh pr create | ja | ja | PR-fähig |
| Hemingway-Lesbarkeitscheck (Mo/Mi/Fr) | `hemingway-check.yml` | `50 4 * * 1,3,5` | ja | contents | git_sync.sh | ja | ja | über git_sync.sh |
| Integritäts-Lock (PR-Gate) | `integrity-lock.yml` | – | ja | – | git_sync.sh | ja | ja | über git_sync.sh |
| Erledigte Fehlermeldungen archivieren | `issue-cleanup.yml` | `0 6 * * 1` | ja | issues | – | ja | ja | Schreibweg unklar |
| Issues aufräumen (Triage) | `issue-triage.yml` | – | ja | issues | – | ja | ja | Schreibweg unklar |
| Kadenz-Endkontrolle (Mo/Mi/Fr – 2–3 LIVE erzwingen) | `kadenz-endkontrolle.yml` | `35 10,16,19,21 * * 1,3,5` | ja | actions, contents, issues | git_sync.sh | ja | ja | über git_sync.sh |
| Kennzahlen-Radar | `kennzahlen-radar.yml` | `24 4 * * 2` | ja | – | gh pr create | ja | ja | PR-fähig |
| KI-Provenienz-Wache | `ki-provenienz-wache.yml` | `22 4 * * *` | ja | contents | git_sync.sh | ja | ja | über git_sync.sh |
| KI-Redaktion | `ki-redaktion.yml` | `53 4 * * 1,3,5`<br>`53 4 * * 2,4` | ja | contents | git_sync.sh | ja | ja | über git_sync.sh |
| Layout-AI | `layout-ai.yml` | `0 7 * * 1` | ja | contents, issues | git_sync.sh | ja | ja | über git_sync.sh |
| Lesbarkeit (Live-Änderungen) | `lesbarkeit-live-diff.yml` | – | – | – | – | ja | ja | lesend |
| Lesehilfen-Gate (Vorlesen + Kurzfassung) | `lesehilfen-gate.yml` | `20 6 * * *` | ja | – | – | ja | ja | lesend |
| Qualitäts-Gate (Build + interne Links) | `link-check.yml` | `15 1 * * *` | ja | issues | – | ja | ja | Schreibweg unklar |
| Mastodon-Manueller-Post | `mastodon-manual-post.yml` | – | ja | contents | git_sync.sh | ja | ja | über git_sync.sh |
| Mastodon-Profil-Sync | `mastodon-profile-sync.yml` | – | ja | – | – | ja | ja | lesend |
| Mastodon-SEO | `mastodon-seo.yml` | `30 7 * * 1,3,5`<br>`0 19 * * 1,3,5` | ja | contents | git_sync.sh | ja | ja | über git_sync.sh |
| n8n-Abnahme-Wache | `n8n-abnahme-wache.yml` | `17 6 * * *` | ja | – | – | ja | ja | lesend |
| n8n & Whisper Bridge | `n8n-schaltwerk-bridge.yml` | `15 */2 * * *` | ja | contents | git_sync.sh | ja | ja | über git_sync.sh |
| Newsletter-Kadenz-Wache | `newsletter-cadence.yml` | `11 8 * * 2,5` | ja | actions | – | ja | ja | Schreibweg unklar |
| Newsletter-Daily (Capture-Wache + Digest) | `newsletter-daily.yml` | `30 4 * * 2,5` | ja | contents | git_sync.sh | ja | ja | über git_sync.sh |
| Newsletter-Lifecycle (Bestätigung + Nachgang) | `newsletter-lifecycle.yml` | `37 * * * *` | ja | contents | git_sync.sh | ja | ja | über git_sync.sh |
| Notfall-Deploy (ohne Redaktions-Gates) | `notfall-deploy.yml` | – | ja | id-token, pages | – | ja | ja | Schreibweg unklar |
| Pillow-Patchwerk · Freigabe | `pillow-patchwerk-freigabe.yml` | – | ja | contents, pull-requests | git_sync.sh, gh pr create | ja | ja | PR-fähig |
| Pinterest-AI | `pinterest-ai.yml` | – | ja | contents | git_sync.sh | ja | ja | über git_sync.sh |
| Pinterest-Restart (geführt) | `pinterest-restart.yml` | – | ja | contents, issues | git_sync.sh | ja | ja | über git_sync.sh |
| Pinterest-Token-Wache | `pinterest-token.yml` | `40 2 * * *` | ja | contents, issues | git_sync.sh | ja | ja | über git_sync.sh |
| Pinterest-Watchdog | `pinterest-watchdog.yml` | `30 4 * * *` | ja | contents, issues | git_sync.sh | ja | ja | über git_sync.sh |
| Poppy-Werkbank | `poppy-werkbank.yml` | `23 3 * * 2,6` | ja | contents | git_sync.sh | ja | ja | über git_sync.sh |
| Premium-Governance | `premium-governance.yml` | `15 5 * * 1` | ja | contents, issues | git_sync.sh | ja | ja | über git_sync.sh |
| Produktions-Schutz · Selbstheilung (WF-829B) | `produktions-schutz-selbstheilung.yml` | `48 5 * * *` | ja | checks | – | ja | ja | Schreibweg unklar |
| Produktions-Wache (Content-Engine) | `produktions-wache.yml` | `0 20 * * *` | ja | contents, issues | git_sync.sh | ja | ja | über git_sync.sh |
| Publication Delivery (öffentlicher Nachweis) | `publication-delivery.yml` | `17 20,22 * * 1,3,5`<br>`17 7 * * 2,4,6` | ja | actions, issues | – | ja | ja | Schreibweg unklar |
| Publication reliability regression tests | `publication-reliability-tests.yml` | – | ja | – | – | ja | ja | lesend |
| Redaktionelle YMYL-Prüfung | `redaktionelle-ymyl-pruefung.yml` | `20 5 * * 1-5` | ja | issues | – | ja | ja | Schreibweg unklar |
| Redaktions-Politur (Sprachglatt + Grammatik, offline) | `redaktions-politur.yml` | – | ja | contents | git_sync.sh | ja | ja | über git_sync.sh |
| Redaktions-Standard Bestand (Capital/WiWo/ZEIT) | `redaktions-standard-bestand.yml` | `30 9 * * 3` | ja | contents | git_sync.sh | ja | ja | über git_sync.sh |
| Redaktions-Standard neu (Capital/WiWo/ZEIT) | `redaktions-standard-neu.yml` | – | ja | contents | git_sync.sh | ja | ja | über git_sync.sh |
| Release-Scorecard (Produktionswahrheit) | `release-scorecard.yml` | `7 5 * * *` | ja | contents, issues | git_sync.sh | ja | ja | über git_sync.sh |
| Wöchentliches Nach-Pinnen | `repin-weekly.yml` | – | ja | contents | git_sync.sh | ja | ja | über git_sync.sh |
| Reserve-Nachweis #614 (Probe auf einem Ref) | `reserve-nachweis-614.yml` | – | ja | contents | git_sync.sh | ja | ja | über git_sync.sh |
| Reserve-Nachweis (Probe auf einem Ref) | `reserve-nachweis.yml` | – | ja | contents | git_sync.sh | ja | ja | über git_sync.sh |
| Revenue-Import | `revenue-import.yml` | `10 4,16 * * *` | ja | contents | git_sync.sh | ja | ja | über git_sync.sh |
| Review-Stack-Wache | `review-stack-wache.yml` | `50 4 * * *` | ja | – | – | ja | ja | lesend |
| Robustheits-Wache (Laufzeit-Fangnetze) | `robustheit.yml` | `35 4 * * *` | ja | – | – | ja | ja | lesend |
| Saisonaler Hero-Refresh (Agent Reach + KI-Feinschliff) | `saisonaler-hero-refresh.yml` | `27 5 * * *` | ja | contents, issues | git_sync.sh | ja | ja | über git_sync.sh |
| Schaltwerk (Automationen) | `schaltwerk.yml` | `5,35 * * * *` | ja | contents, issues | git_sync.sh | ja | ja | über git_sync.sh |
| SEO-Parität (Cornerstones · Fokus-Keywords · Social-Karten) | `seo-paritaet.yml` | `50 4 * * *` | ja | – | – | ja | ja | lesend |
| Wöchentlicher Live-SEO-Crawl | `seo-spider-weekly.yml` | `0 8 * * 0` | ja | – | – | ja | ja | lesend |
| Wöchentliche SEO-Optimierung | `seo-weekly.yml` | `0 8 * * 3` | ja | contents, issues | git_sync.sh | ja | ja | über git_sync.sh |
| Sicherheits-Wache | `sicherheits-wache.yml` | `5 6 * * *` | ja | – | – | ja | ja | lesend |
| Skript-Syntax (liegender Stand) | `skript-syntax.yml` | `23 */4 * * *` | ja | – | git_sync.sh | ja | ja | über git_sync.sh |
| Slot-Wache (Content-Slots nachziehen) | `slot-wache.yml` | `*/20 * * * *` | ja | actions, issues | – | ja | ja | Schreibweg unklar |
| Social-Media-AI | `social-ai.yml` | – | ja | contents | git_sync.sh | ja | ja | über git_sync.sh |
| Social-Autopilot | `social-autopilot.yml` | `20 5,7,9,11,13,15,17,19 * * *` | ja | contents | git_sync.sh | ja | ja | über git_sync.sh |
| Dialog-Autopilot (Kommentare & Antworten) | `social-dialog.yml` | `40 6 * * *`<br>`40 11 * * *`<br>`40 16 * * *` | ja | contents, issues | git_sync.sh | ja | ja | über git_sync.sh |
| Social-Perf-Feedback | `social-perf-feedback.yml` | `10 4 * * *` | ja | contents | git_sync.sh | ja | ja | über git_sync.sh |
| Social-Preflight (Zugangs-Verifikation) | `social-preflight.yml` | `10 4 * * 1` | ja | – | – | ja | ja | lesend |
| Shorts-Schmiede (Video & Reels) | `social-video.yml` | `26 5 * * 2,6` | ja | contents | git_sync.sh | ja | ja | über git_sync.sh |
| Spam-Schutz-Wache | `spam-schutz-wache.yml` | `41 5 * * *` | ja | contents | git_sync.sh | ja | ja | über git_sync.sh |
| Sprach-Qualitäts-Pipeline (Highend, Profi-Agentur) | `sprach-qualitaet-pipeline.yml` | `30 4 * * *` | ja | contents, issues | git_sync.sh | ja | ja | über git_sync.sh |
| Suchradar – Suchergebnis-Erfassung | `suchradar.yml` | `52 5 * * *` | ja | contents, issues | git_sync.sh | ja | ja | über git_sync.sh |
| Themenwelten – Navigation & Darstellung | `themenwelten-gate.yml` | – | ja | – | – | ja | ja | lesend |
| Quartalsweises Artikel-Update | `update-quarterly.yml` | `0 6 1 1,4,7,10 *`<br>`0 7 1 1,4,7,10 *` | ja | contents, issues | git_sync.sh | ja | ja | über git_sync.sh |
| Uptime-Monitor | `uptime-monitor.yml` | `*/30 * * * *` | ja | issues | – | ja | ja | Schreibweg unklar |
| Vergleichs-Gate (Bewertungsraster) | `vergleichsgrundsaetze-gate.yml` | – | ja | – | – | ja | ja | lesend |
| Daten- und Visualisierungs-Gate | `visual-data-gate.yml` | – | ja | – | – | ja | ja | lesend |
| Vorgangs-Abschluss (Abschlussvermerk an die Meldung) | `vorgangs-abschluss.yml` | `40 4 * * *` | ja | issues | – | ja | ja | Schreibweg unklar |
| Web-Vitals-Feldmessung (wöchentlich) | `web-vitals-woche.yml` | `47 5 * * 1` | ja | – | – | ja | ja | lesend |
| Werkbank (Antwortwerk & Werkzeuge) | `werkbank.yml` | `40 5 * * 4` | ja | contents, issues | git_sync.sh | ja | ja | über git_sync.sh |
| Cloudflare-Worker deployen | `worker-deploy.yml` | – | ja | – | – | ja | ja | lesend |
| Deploy-Zugang prüfen | `worker-zugang-pruefen.yml` | – | ja | – | – | ja | ja | lesend |
| YMYL-Siegelwache | `ymyl-siegelwache.yml` | – | ja | – | – | ja | ja | lesend |
| ZEIT-Niveau Rechtschreib-Wache | `zeit-rechtschreibung.yml` | `35 4 * * 1` | ja | contents | git_sync.sh | ja | ja | über git_sync.sh |

## Lesart für die Migration (#1748)

- **lesend**: Kein Schreibrecht – vom Branch-Schutz unberührt.
- **PR-fähig**: Erstellt bereits PRs – auf die gemeinsame Submit-Bibliothek umstellen, dann ist er der Pilot.
- **über git_sync.sh**: Schreibt über den Sync-Kern – hier setzt die Umstellung auf Branch+PR an (Kern-Logik bleibt, Ziel wird PR).
- **Sonderweg (begründet)**: Roher Push mit `push-wache: ausnahme` – Begründung prüfen, meist in die Submit-Bibliothek überführbar.
- **Sonderweg prüfen**: Roher Push ohne Begründung – zuerst klären, dann migrieren.
- **Schreibweg unklar**: Schreibrecht ohne erkennbaren Push-Weg (z. B. nur API-/Issue-Schreibrecht) – einzeln ansehen.
