# PR-Bestand schließen – Schließpfad und Nachweis (28.12.2026)

**Anlass:** Am 28.12.2026 standen 18 PRs offen. Einer davon (#1708) war als
Küchen-Helm-Zug mit 3.600+ Dateien und Cover-Neurenderung praktisch
unmergebar geworden; #1757 extrahierte daraus bereits die Heilungskerne,
die übrigen Themen blieben offen. Dieser Zug (`arena/59c49d3e`) übernimmt
die sechs benannten Themen aus #1708 – **Takt-Verfassung, Dependabot,
Faktenfrische, GSC, 36 Stempel, Audit-Schließpfad** – sauber auf den
heutigen `main`-Stand (66cd12e) neu angewendet und schließt damit den
gesamten Bestand. Kein Inhalt wird per Text-Merge aus Messartefakten
gebastelt (D7): Lockfiles, Queue-Artefakte und Artikel-Heilungen werden
aus der Quelle neu erzeugt, nicht aus alten Zweigen kopiert.

## Disposition je offenem PR (Stand 28.12.2026, vor diesem Zug)

| PR | Titel (Kurz) | Disposition | Nachweis in diesem Zug |
|---|---|---|---|
| #1801 | GSC-Leistungsdaten 2026-12-28 | **übernommen** | Daten-Commit 687e8399e unverändert übernommen (13 Dateien, `meta.json` Status `ok`, 97 Tage) |
| #1746 | GSC-Leistungsdaten 2026-12-27 | **geschlossen, überholt** | Kumulativer Inhalt ist in #1801 enthalten; der rollierende Import-Zweig (fe697b5d0) beendet die Tagesserie dauerhaft |
| #1799 | Redaktion: Prefix, Schablonen, Wortwahl, Pinterest | **übernommen, neu angewendet** | Generator-Reformen (keyword_optimizer, pinterest_seo_healer, Governance C21, Prompts) als Dateien übernommen; Bestand mit denselben Werkzeugen auf heutigem `main` neu geheilt (98 Keyword-Frontmatter, Wortwahl, Gasabschlag-Pintext). Generierte Akten (BEFUND-AKTE, F4-Vorlage, Faktenfrische-State) nicht übernommen (D7) |
| #1797 | n8n: Abnahme-Existenz in Tageswache | **übernommen** | 451c4c98d: Integrität bleibt harter Befund, fehlende Host-Evidenz wird zur täglichen Alarm-Wache |
| #1785 | Dependabot python (composio, yt-dlp) | **übernommen** | f8d0bf0f3 (Ziel 0.37.0 / 2026.12.12, Stand-Abgleich mit `main`-Zwischenstand 0.36.0) |
| #1784 | Dependabot python-optionale-werkbank | **übernommen** | dc4112e2e (lxml_html_clean 0.4.8, piper-tts 1.9.2) |
| #1779 | Dependabot chromium root (158.0.0) | **übernommen** | 6babb0733 |
| #1783 | Dependabot chromium ff-voice-browser | **übernommen** | fd75fd297, mit #1782 zu chromium 158.0.0 + playwright-core 1.66.1 vereinigt (kein einseitiges Lock-Flicken) |
| #1782 | Dependabot npm-werkzeuge (4 Verzeichnisse) | **übernommen** | 2f0fa0f09; Locks je Verzeichnis als Ganzes aus den Dependabot-Ständen bzw. per `npm install --package-lock-only` neu erzeugt |
| #1781 | Dependabot github-actions | **übernommen** | fd40dff62 (codeql-action v4.39.7; `main` stand bereits auf v4.39.6 → Zielversion genommen, Manifest-Wache aus #1716 bleibt) |
| #1780 | Dependabot @playwright/test 1.66.1 | **übernommen** | 4ace9f548; Root-Lock nach der Konsolidierung mit lighthouse 13.9.1 + chromium 158.0.0 als Ganzes neu erzeugt und per Manifest-Wache geprüft |
| #1778 | Dependabot lighthouse 13.9.1 | **übernommen** | 82d76fd65 |
| #1757 | Main-Heilung: P6, libraqm, Startseite, Sockel 26 | **übernommen** | Heilungskerne 8152054e0, 2d7498b47, 4b722d751, 4d0e632a9, 64d2b8c60, ac64facea, 0991920b2, 855d82fa4. P6-Rückbau selbst war bereits via #1800 auf `main`; im `pillow-patchwerk-freigabe.yml` bleibt der neuere inhaltsadressierte Tag aus `main`, die Template-Injection-Härtung (Werte über `env:`) ist eingearbeitet; der Kommentar ohne GitHub-Ausdruck-Zeichenkette (f65d9416f) ist in der Konfliktlösung enthalten |
| #1747 | SkillSpector-Scan für externe Skills | **übernommen** | 13 der 14 Commits; der Siegel-Commit (5591404d8) wurde übersprungen und der Baum am Ende per `integrity_guard.py --heal` neu signiert (nur belegter FEST-Drift `data/skill_lizenzen.json`). Registry-Vereinigung der Lock-/Lizenzdateien semantisch (Union, keine Textzeilen). Concurrency-Vertrag + Runner-Pin nachgetragen (Premium-Audit) |
| #1745 | Scorecard-Fehlalarm + F4-Autopilot | **übernommen** | 5 Commits (17e952574 … 06f9bf5f8). Die Queue war Messartefakt: `data/faktenfrische_queue.json` aus `main` behalten und den Textanker-Nachzug mit dem neuen Werkzeug auf dem heutigen Bestand ausgeführt (128 Anker ergänzt, 0 Einträge verändert) |
| #1717 | Pillow ImageMath Brücke | **geschlossen, überholt** | Der Fix trägt längst der Pin selbst: `pillow @ …13.0.1…` in `requirements-ci.txt`, `haertung_aktiv: false`, Rückbau in `data/pillow_schutz_vertrag.json` belegt (via #1725/#1726/#1800) |
| #1716 | Manifeste: jsdom/lighthouse-Dubletten + ReDoS-Vertrag | **übernommen** | f8912b8ff (Manifest-Teil war bereits auf `main` geheilt; die Härtung – striktes Lesen über `json_strict`, Manifest-Wache als erster Schritt im RedoS-Job – ist übernommen) |
| #1708 | PR-Bestand schließen (Originalzug) | **geschlossen, überholt** | Alle sechs Themen dieses Zugs + die #1757-Kerne stecken in diesem Zug; Cover-Neurenderung war nie Teil des Schließungsauftrags und läuft über `cover-neu-rendern.yml` als eigener beweisgestützter Schritt |

**Bilanz:** 18 offene PRs → 15 übernommen, 3 als überholt geschlossen.
Dieser Zug selbst ist der Merge-Kandidat; die alten Zweige werden erst
mit dem Merge dieses Zugs endgültig wertlos (Schließen mit Verweis).

## Die sechs Themen im Einzelnen

1. **Takt-Verfassung** (1c237c364 + b74010aa2): Soll-Termin-Nachholung im
   Automation-Takt-Worker, `scripts/automation_takt_wache.py` als eine
   Wache für sechs Ziele, `automation-takt-deploy.yml`; Ref-Guard ohne
   `${{ }}` im `run:`-Block.
2. **Dependabot** (64c34612b + alle 8 Züge vom 28.12.): Zwischenbumps vom
   26.12. plus die aktuellen Dependabot-Ziele (siehe Tabelle). Überschneidungen
   (#1782/#1783, Root-Lock aus drei Zügen) sind zu den belegten Zielständen
   vereinigt, Locks als Ganzes neu erzeugt und von der Manifest-Wache
   geprüft – nie textuell gemergt.
3. **Faktenfrische** (64c34612b, Sockel 26 aus #1757, #1745): Budget nur an
   arbeitsbare Seiten, Untergrenze 26 (Nachmessung 27.12.: Sockel 25 erzeugte
   im 7-Tage-Ausfall zwei zusätzliche Fristlücken), Textanker als Ledger-
   Invariante, Scorecard-Urteil trennt „Bestand blockiert“ (Warnung) von
   „Werkzeug defekt“ (Wake-up). Die Kapazitäts-Simulation läuft mit der
   echten Automatik (213 Tests inkl. `test_faktenfrische_kapazitaet`).
4. **GSC** (fe697b5d0 + #1801): ein rollierender Import-Zweig
   `automation/gsc-tagesdaten` statt Tagesserie; Datenstand 28.12.2026
   übernommen. Tote Root-Kopie der Entscheidung 1536 entfernt (Archivfassung
   liegt in `docs/archiv/`).
5. **36 Stempel** (1712bdb41 + ac0f3879d, auf heutigem Bestand neu gemessen):
   `scripts/stempel_heiler.py` + `data/stempel_heilung.yaml` heilen die zwei
   Automatik-Stempel deterministisch; das Gate ruft den Heiler im
   `link-check.yml`. Zusätzlich die Generator-Ursachen aus #1799, damit der
   Rückfall nicht wieder einreist (Bestands-Wächter
   `test_redaktion_schablonen_keywords`, versiegelte/Reserve-Dateien ausgenommen).
6. **Audit-Schließpfad** (bd1604d5c + 753c4a1fa + 703224929 + PEP-508-Test):
   befristete, maschinell bewiesene Ausnahme-Mechanik in der
   Abhängigkeits-Wache – und der Rückbau als belegter Zustand: Die
   Alert-89-Ausnahme griff ins Leere und wurde entfernt (`ausnahmen: []`,
   Chronik belegt), der Werkzeugbedarf wird gemessen (`--nachweis-bedarf`),
   statt pauschal zu installieren. Der PEP-508-Vertragstest sperrt die
   Fehlerklasse `name==version @ url`, die zwölf Workflows lahmlegte.

## Nachweis (lokal gemessen, 28.12.2026)

- `skript_syntax_wache.py` ✅ (823 Dateien) · `skills_vertrag.py` ✅ 0 Befunde
  (95 Skills) · `governance_contract.py --quick` ✅ (47 Regeln)
- `integrity_guard.py --gate` ✅ nach `--heal` (55 Kerndateien; nur belegter
  FEST-Drift `data/skill_lizenzen.json` aus der SkillSpector-Übernahme)
- `stempel_heiler.py --pruefen` ✅ keine Stempel im Bestand · `--selftest` ✅
- `automation_takt_wache.py --selftest` ✅ + Live-Prüfung ✅ · Worker-Tests
  (`node --test …/worker.test.mjs`) 33/33 ✅
- `test_faktenfrische_kapazitaet` + Budget-/Git-Sync-/Ledger-Suites: 213 OK
  (Sockel 26 trägt, Textanker-Nachzug idempotent)
- `test_ki_autopilot` 45 OK · `test_abhaengigkeits_wache` 69 OK (inkl.
  PEP-508-Vertrag) · `abhaengigkeits_wache --check` 0/0 · `manifest_guard` ✅
  · `test_redos_security` 16 OK · `test_unabhaengiger_tiefencheck` 14 OK
- `test_redaktion_schablonen_keywords` + `test_keyword_optimizer`: Bestand
  ohne Schablonen/Check-Stempel, Keywords bereinigt
- `automation_premium_audit.py --strict` ✅ Exit 0 (111 Workflows: SHA-Pins,
  Timeouts, Permissions, Concurrency) · `wachen_vertrag.py` ✅ 0 Funde
- Alle 111 Workflow-YAMLs parsen ✅

## Bewusst offen (kein PR-Bestand, sondern benannte Folgeschritte)

- **Merge dieses Zugs erst nach grünem Abschluss dieses Commits** (D11);
  die `regression` läuft 40–90 min in CI. Lokal ist sie nicht in der
  Sandbox messbar (Python 3.11 ohne cp312-Pillow; Hugo-Release-Assets sind
  aus der Sandbox nicht erreichbar) – CI ist die Messung, nicht die Annahme.
- **n8n-Host-Abnahme:** Die erste echte Evidenz kann nur der Operator-Lauf
  auf dem Host erzeugen (`bash tools/n8n/abschalten.sh --abnahme` + JSON
  committen). Bis dahin alarmiert die Tageswache täglich – sichtbar statt
  jede Quell-CI zu färben (#1797).
- **Branchschutz/Pflichtchecks** (#1748, C18-Dauerzustand): Admin-Schritt
  über Rulesets; die SkillSpector-Aktivierung folgt erst nach einem
  nachweislich grünen Lauf auf `main` (docs/SKILLSPECTOR-BRANCHSCHUTZ-2026-12-27.md).
- **F4-Fachbefunde** (Bestand, keine PRs): Die 12+ fachlich gehaltenen
  Artikel brauchen menschliche Fachfreigaben (D13) bzw. KI-Urteile über den
  geheilten Autopilot-Kanal; das ist Redaktionsarbeit, kein PR-Bestand.
