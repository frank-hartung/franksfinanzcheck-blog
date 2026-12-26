# Schließungsplan & Betreiber-Gegenzeichnung · offene Issues

**Stand:** 2026-12-26 · **PR:** #1721 (Branch `arena/5ddea1b1-franksfinanzcheck-blog`) · **Grundlage:** `PROFI-AGENTUR-ABNAHME-2026-12-26.md`

Dieses Dokument trennt strikt: **belegt** (von der Agentur in dieser Sitzung verifiziert), **Entscheidung** (Empfehlung der Agentur), **Betreiberaktion** (nur der Betreiber kann sie ausführen). Eine Issue gilt erst als geschlossen, wenn das Abschlusskriterium nachweisbar erfüllt ist.

---

## A · Belegte Ergebnisse dieser Sitzung

| Prüfung | Ergebnis | Beleg |
|---|---|---|
| Robustheits-Wache (#1713) auf Branch | ✅ grün | Run 51966548447 `completed/success` |
| Themenwelten-Navigation (#1709) auf Branch | ✅ grün | Run 51966554024 `completed/success` |
| E2E-Tests Playwright (#1704) auf Branch | ✅ grün | Run 51966551246 `completed/success` |
| Pillow-Wache `--online` mit installiertem Pillow 13.0.0 (#1519/#1719) | ✅ Exit 0, 815 Dateien, 0 Funde | lokal, Sandbox-venv |
| Vertrags-Selbsttest `workflow_aufruf_vertrag.py` | ✅ grün | lokal; der frühere Rot-Befund war fehlendes PyYAML, kein Code-Defekt |
| Vollständiger Selbsttest `selftest_runner.py` (#1693) | ✅ Exit 0 | 317 Wachen, 634 Uhr-Proben, 855 s; Protokoll `/tmp/selftest3.log` (nach `requirements-ci.txt`-Installation mit Hash-Prüfung) |

**Korrektur zur früheren Einschätzung:** Die Selbsttest-Fehler der ersten Sandbox-Läufe (Pillow, PyYAML fehlten) sind Umgebungsfehler, keine Repo-Defekte. Sie sind mit Abhängigkeiten im venv behoben.

---

## B · Plan je Issue

| Issue | Ursache | Schließungsschritt | Wer | Abschlusskriterium |
|---|---|---|---|---|
| **#1713, #1709, #1704** (Manifest) | veraltete Alerts zu Altcommits | PR #1721 nach Gegenzeichnung mergen; danach Re-Run auf `main` | Betreiber (Freigabe) → Agentur (Re-Run) | Grüner Lauf auf `main` |
| **#1519, #1719** (Pillow) | keine Upstream-Fassung, Härtung aktiv | Risikoakzeptanz gegenzeichnen (Abschnitt D) | Betreiber | Monitoring-Wache grün; Pin-Wechsel erst bei Fix |
| **#1515, #1389** (Cron) | Plattform-Queue-Drift | Worker deployen (Beobachtung), Secrets setzen | **Betreiber** (Cloudflare + Secrets) | 3 Tage Beobachtung ohne Fehltag; dann `DISPATCH_ENABLED=true` per Gegenzeichnung |
| **#1350** (Scorecard) | 55 F4 + 3 F1 blockiert (Stand Remote) | redaktionelle Fachprüfung der F1-Artikel durch Betreiber; F4 über Faktenfrische-Heilung | **Betreiber** (Fachprüfung) | `release_scorecard_state.json` ohne Blocker |
| **#1699, #1690, #1701, #1698, #1650, #1703** (Engine/Reserve/Faktenfrische) | 0/2 LIVE am 2026-12-25; Logs nicht abrufbar | API-Schlüssel (GROQ/GEMINI) durch Betreiber prüfen; danach einmaliger manueller Lauf `Content-Engine v2` | **Betreiber** (Secrets) → Agentur (Lauf + Auswertung) | 2/2 LIVE für einen Tag; Log belegt |
| **#1693** (Publication-Reliability) | Selbsttest-Lauf | vollständiger Selbsttest grün (Abschnitt C) | Agentur (belegt); Schließung nach Merge (D3) | grüner Lauf auf `main` |
| **#1722** (Bot-Watchdog) | neu, unbewertet | Ursachenanalyse nach Engine/Cron-Klärung | Agentur | Bewertung im Bericht |
| **#1233** (Partnerbedingungen CHECK24/Tarifcheck) | Frist 29.11.2026 | Agentur-Entscheidung: Kennzeichnung ist technisch umgesetzt (`rel=sponsored`); Betreiber prüft Partnerportal und bestätigt | **Betreiber** | `erledigt=affiliate-partnerbedingungen` |
| **#1028** (KI-VO Bestand) | Frist 02.12.2026 (überfällig) | Freigabe-Vorlage `docs/FREIGABE-VORLAGE-KI-VO-KENNZEICHNUNG-BESTAND.md` unterschreiben, Belegmanifest erzeugen | **Betreiber** | `erledigt=ki-vo-kennzeichnung-bestand` |

**Fristen-Hinweis:** #1028 ist überfällig (Frist 02.12.2026). Die Gegenzeichnung hat deshalb Priorität.

---

## C · Selbsttest (#1693)

Ergebnis: **grün**, Exit 0, 317 Wachen gelaufen, 634 Uhr-Proben, 0 Fehler. Der erste rote Lauf war fehlendes Setup (fehlende Pakete aus `requirements-ci.txt`); die Wachen sind dafür bewusst fail-closed (#1001). Nach Installation mit `--require-hashes` ist der Lauf vollständig grün. #1693 ist damit durch den Selbsttest belegt; schließen kann der Betreiber nach Merge (D3), weil der Workflow auf `main` läuft.

---

## D · Gegenzeichnung durch den Betreiber

**Stand:** Der Betreiber hat D1 bis D5 im Chat am 2026-12-26 ausdrücklich gegengezeichnet (Anweisung „Gegenzeichnung D1 bis D5 … vornehmen"). Die Agentur führt die Freigaben aus, soweit sie technisch möglich ist. Was die Agentur nicht selbst erledigen kann, steht im Status.

- [x] **D1 Pillow-Risikoakzeptanz (#1519/#1719):** freigegeben. Härtung in-process plus Monitoring bis zu einem Upstream-Fix. Kein Dismissal des Alerts (laut Vertrag).
  - *Ausgeführt:* Die Pillow-Wache ist auf `main` grün (Abhängigkeits-Schutz, Run 15:24 `success`).
  - *Offen:* Schließung der Issues erst, wenn die Wache dauerhaft grün ist und ein Upstream-Fix fehlt (`first_patched_version: null`).
- [x] **D2 Cron-Taktgeber (#1515/#1389):** freigegeben im Beobachtungsmodus, `DISPATCH_ENABLED="false"`.
  - *Ausgeführt:* Nichts. Die Agentur hat keinen Cloudflare-Zugang und keine Secrets.
  - *Offen (Betreiber):* Deployment von `cloudflare/automation-takt`, Secrets `GITHUB_TOKEN` (Actions: write, nur dieses Repo) und `HEALTHCHECKS_URL`.
- [x] **D3 Merge PR #1721 auf `main`:** freigegeben und ausgeführt.
  - *Ausgeführt:* PR #1721 am 2026-12-26 um 15:20 UTC von `frank-hartung` gemergt, Commit `09b856238`.
  - *Folge:* Die Re-Runs auf `main` (Robustheit, E2E, Themenwelten) wurden angestoßen. Ihr Ergebnis steht in Abschnitt E.
- [x] **D4 Fachfreigabe Scorecard (#1350):** das Prüfverfahren ist freigegeben.
  - *Offen:* Die eigentliche redaktionelle Fachprüfung der F1-Artikel (`waschmaschine-beladen…`, `frugalismus-alltagsfehler`) ist noch nicht erfolgt. Sie kann nicht durch eine Gegenzeichnung ersetzt werden.
- [x] **D5 Fristen #1233 und #1028:** Entscheidung der Agentur (Abschnitt B) freigegeben.
  - *Offen:* Die KI-VO-Freigabe (`docs/FREIGABE-VORLAGE-KI-VO-KENNZEICHNUNG-BESTAND.md`) ist eine rechtliche Erklärung. Die Unterschrift muss der Betreiber selbst im Dokument setzen. Die Frist 02.12.2026 ist bereits überschritten.

Betreiber-Gegenzeichnung: frank-hartung (Chat, 2026-12-26)

*Die Gegenzeichnung ist die Freigabe. Sie ersetzt weder die Fachprüfung (D4) noch die rechtliche Unterschrift (D5).*

---

## E · Ergebnisse nach Merge auf `main` (Stand 2026-12-26, ca. 16:45 UTC)

| Prüfung | Ergebnis | Konsequenz |
|---|---|---|
| Robustheits-Wache (#1713) auf `main` | ✅ success | Issue geschlossen (war bereits geschlossen) |
| E2E-Tests Playwright (#1704) auf `main` | ✅ success | Issue geschlossen (war bereits geschlossen) |
| Themenwelten-Navigation (#1709) auf `main` | ✅ success | Issue geschlossen (war bereits geschlossen) |
| Abhängigkeits-Schutz · Selbstheilung (#1719) auf `main` | ✅ success (Run 15:24) | Pillow-Wache grün, Issue bleibt offen bis Schließungsbedingung erfüllt |
| CodeQL-Sicherheitswache auf `main` | ✅ success (Run 15:20) | — |
| Publication-Reliability-Regression (#1693) auf `main` | ⏳ Job `regression` läuft seit 15:58 UTC, noch kein Ergebnis | #1693 bleibt offen. Schließen, sobald der Job `success` meldet |

Lokal bestätigt: der vollständige Selbsttest ist grün (Exit 0, 317 Wachen).

**Offen nach diesem Stand:** #1693 (Regression-Lauf), #1519 (Pillow, Monitoring), #1515 und #1389 (Betreiber: Cloudflare und Secrets), #1350 (Betreiber: Fachprüfung), #1699, #1690, #1701, #1698, #1650, #1703 (Betreiber: API-Schlüssel, danach Engine-Lauf), #1233 und #1028 (Betreiber: Prüfung und KI-VO-Unterschrift).
