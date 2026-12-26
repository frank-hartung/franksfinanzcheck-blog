# PR-Hygiene 26.12.2026 — 24 offene Pull Requests abgearbeitet

> Auftrag des Betreibers (26.12.2026): „Sorge dauerhaft dafür, dass bei
> …/pulls sämtliche offenen Punkte vollständig auf Highend-Level einer
> Profi-Agentur geschlossen werden.“
>
> Diese Akte hält fest, **was** mit jedem der 24 PRs geschehen ist, **warum**
> — und welche **Mechanik** verhindert, dass dieselbe Warteschlange wieder
> entsteht. Sie ist die Nachvollziehbarkeitsseite derselben Arbeit, keine
> zweite Wahrheit: Maßgeblich sind die Commits, die PRs selbst und die Läufe.

## 1. Der Befund hinter dem Befund

Die 24 offenen PRs waren nicht 24 unabhängige Aufgaben. Sie zerfielen in
**fünf Ursachen**, von denen drei rein mechanisch waren:

| Ursache | Wirkung | Beleg |
|---|---|---|
| **Eingefrorene Kalibrierung im Regressionstest** („Sockel 22, 180 Artikel“) | `regression` war ab 25.12. auf **main** rot; 13 der 24 PRs waren ausschließlich daran rot | Lauf `51767669200`, Annotation `test_sieben_tage_ausfall_erzeugt_mit_sockel_22_…` |
| **Kaputte Manifeste** (`package.json`/`package-lock.json` mit doppeltem devDependencies-Block ohne Komma) | Abhängigkeits-Wache A3 und Manifest-Wache J1 konnten den Bestand nicht lesen; Dependabot konnte nicht sauber rebasen | Annotationen `package.json ist nicht lesbar … Zeile 397` |
| **GSC-Import öffnete täglich einen neuen PR** | fünf PRs mit demselben kumulativen Inhalt in fünf Altersstufen | `.github/workflows/gsc-import.yml`, Zweig `automation/gsc-tagesdaten-<Datum>` |
| **Pillow-Alert #89 ohne veröffentlichten Fix** | Audit fail-closed rot auf main, drei parallele Anläufe (echte Aufgabe) | `sicherheits-wache` 25.12. 13:25 |
| **Alte Zweige altern unweigerlich** (`gate`/C45 misst den Bestand gegen die Wanduhr) | jeder PR, der ein paar Tage liegt, wird rot, obwohl niemand etwas kaputt gemacht hat | `gate` der Dependabot-PRs |

Die eigentliche Arbeit war deshalb: **Ursachen heilen (dauerhaft), Substanz
retten (nicht wegwerfen), Rest mit Begründung schließen.**

## 2. Was dauerhaft geheilt wurde

| Heilung | Datei | Wirkung |
|---|---|---|
| Regressionstest misst seine Kalibrierung **selbst** | `scripts/tests/test_faktenfrische_kapazitaet.py`, `data/agent_reach/faktenfrische.yaml` | Kein Verfallsdatum mehr im Test: Er prüft den *konfigurierten* Sockel und nennt im Befund den gemessenen kleinsten tragenden Sockel samt Reparaturstelle. Der nächste Beitrag kann `main` nicht mehr rot machen. (#1702) |
| Manifeste wieder gültig | `package.json`, `package-lock.json` | Lock und Manifest beschreiben denselben Stand (jsdom ^31.3.0, lighthouse 13.8.0, @playwright/test 1.66.0); `npm install --package-lock-only`: „up to date“; A3 + J1 grün. |
| Pillow #89 ohne Dismiss | `scripts/ff_imagemath_safe.py`, `scripts/pillow_schutz.py`, `scripts/pillow_image_math_wache.py`, `data/abhaengigkeits_audit_ausnahmen.json`, `scripts/abhaengigkeits_wache.py` | Audit grün mit **live geführtem Nachweis**: Ausnahme gilt nur für exakt benannte GHSA, mit Frist 2027-03-31 und Nachweis-Kommando (Exit 0 zur Audit-Zeit). Sie verfällt, sobald 13.1.0 erscheint und gepinnt ist. (#1708) |
| GSC: **ein rollierender PR** statt Tagesserie | `.github/workflows/gsc-import.yml` | Fester Zweig `automation/gsc-tagesdaten`; der Lauf hängt an und aktualisiert Titel/Text, öffnet nur wenn keiner offen ist. Nie mehr als ein GSC-PR. |
| Takt-Verfassung als **eine** Wahrheit | `scripts/automation_takt_wache.py`, `.github/workflows/automation-takt-tests.yml` | Die Ziel-Liste steht nur im Worker; die Wache prüft Eigenschaften (Allowlist, Soll-Termin == Cron der Datei, Gnadenfrist < Totalschutz, Abdeckungsart, nur `takt`-Inputs). 16 Sabotageproben. (#1704) |

## 3. Entscheidung je Pull Request

### 3.1 Übernommen und gemergt

| PR | Inhalt | Weg |
|---|---|---|
| #1695 | GSC-Leistungsdaten 25.12. (kumulativ, enthält 21.–25.12.) | gemergt (Artefakt-Wache vorher grün) |
| #1575 | Startauswahl: Deploy bei zurückgehaltenen Ratgebern | gemergt (Test + Hugo-Build lokal) |
| #1687 | Bot-Watchdog schließt nach grünem Deploy sofort (#1503) | gemergt (26 Tests) |
| #1697 | Pillow #89, fünf Schichten | Inhalt vollständig in #1708 übernommen, dort gemergt |

### 3.2 Inhalt übernommen (Sammel-PRs) und Original geschlossen

| PR | Übernommen in | Anmerkung |
|---|---|---|
| #1666 | „Automation-Takt: Soll-Termin-Nachholung + eine Verfassungswache für sechs Ziele“ | CodeQL-Fund (URL-Substring in `worker.test.mjs`) host-exakt geheilt |
| #1692 | derselbe PR | Die zusätzliche „akzeptierte Risiken (A10)“-Mechanik **nicht** übernommen: für denselben Alert gibt es seit #1708 eine Ausnahme mit Live-Nachweis; zwei Mechanismen wären die Doppelung, die C19 verbietet |
| #1664 | „Wartung: offene Dependabot-Züge, Faktenfrische-Budget und Nachmesser“ | Nur der **Code** (`faktenfrische.py`, `git_sync.sh`, Tests, Docs). Die Zustands-/Dossier-Schnappschüsse des Zweigs sind Laufzeitdaten und wären ein Rückschritt; die Folgewirkung (Sockel 23 → 25) ist nachgemessen und dokumentiert |
| #1636, #1637, #1638, #1639, #1640 | derselbe Wartungs-PR | unverändert übernommen, damit die Dependabot-Alerts wirklich schließen |
| #1633, #1634, #1635 | derselbe Wartungs-PR | die drei npm-Züge stecken bereits im reparierten Manifest/Lock |

### 3.3 Geschlossen (überholt, mit Begründung im PR)

| PR | Grund |
|---|---|
| #1652, #1671, #1676, #1685 | Tages-Momentaufnahmen des GSC-Imports; der kumulative Stand steckt in #1695. Dauerhaft: rollierender PR (Abschnitt 2) |
| #1694, #1696 | Zweiter und dritter Anlauf zu Pillow #89. #1694s Ausnahme ist nicht uhrfest (die +1461-Tage-Uhr-Probe meldet „am 2027-03-31 ABGELAUFEN“); #1696 ließ das Audit rot |
| #1654 | Inhaltlich **bereits auf main**: die Rollen für Carsharing und die 50-30-20-Regel stehen in `data/rollen_katalog.yaml` (Zeilen 235/143) und in der Kannibalisierungs-Map. Der zusätzliche Code (`rollen_katalog.uebernehmen`) wurde nicht übernommen: er parst die Map mit rückverfolgenden Mehrzeilen-Regexen und verstößt damit gegen die Parser-Regel aus `CLAUDE.md` |
| #1631 | Ohne Auftrag und Ziel im Text (leere PR-Vorlage); der `AGENTS.md`-Teil ist durch die neuere Fassung auf main überholt. Ein Nachfolger darf gern eng geschnitten kommen (Codex-OSS-Setup als eigenes Thema) |

### 3.4 Bewusst nicht in diesem Zug (offen dokumentiert)

| PR | Warum nicht jetzt | Nächster Schritt |
|---|---|---|
| #1691 | **erledigt** — siehe Abschnitt 2a | — |

## 2a. #1691 — die zwei Textstempel sind weg (36 Artikel, gemessen)

Der Zweig #1691 war gegen den Bestand vom 25.12. gebaut; main hatte die
betroffenen Dateien seither verändert, und der Bestand war **weiter
gewachsen** (gemessen am 26.12.: 29 Zeilen „… im Check: ", 25 Füllsätze
„Darum geht es hier konkret" / „Genau das ist der Hebel"). Ein Zurückspielen
des alten Diffs hätte die Hälfte verfehlt.

Stattdessen ist die Heilung als Werkzeug gebaut — `scripts/stempel_heiler.py`
plus `data/stempel_heilung.yaml`:

- **Stempel A** („{Keyword} im Check: {Absatz}") wird entfernt, der Absatz
  bleibt — er war immer der eigentliche Text.
- **Stempel B** (die beiden Dichte-Schablonen) wird durch einen echten Satz
  aus dem Katalog ersetzt, der das Haupt-Keyword wortgleich trägt.

**Warum nicht einfach löschen** (die Messung, die den Ausschlag gab): In 9
von 11 Artikeln fällt die Keyword-Dichte unter `DENSITY_MIN` (0,3 %), wenn
der Füllsatz ersatzlos verschwindet — der Optimizer hätte sofort wieder
einen Stempel gesetzt. Deshalb 36 handgeschriebene Sätze, je Artikel einer,
jeweils mit dem Keyword des Artikels.

Ergebnis: **36 Artikel geheilt, 0 Stempel im Bestand** (unabhängig per
`grep` gegengeprüft), Keyword-Dichte in allen geheilten Artikeln ≥ 0,3 %,
Hugo-Build 138 Seiten, `linktext_wache` grün, SEO-Cockpit unverändert
(P1/P2 = 0), `keyword_gate` Ø 99/100, Inhalts-Wache 0 Befunde.

Neu gegen den Rückfall: `stempel_heiler.py --pruefen` läuft als Gate in
`link-check.yml` (Selbsttest + Bestand), und `scripts/tests/test_stempel_heiler.py`
hält elf Verträge fest — beide Stempelformen, Idempotenz, Prosa bleibt
wortgleich, Kataloglücke = Befund, Dichte über der Mindestgrenze.

Offen gemessen und **nicht** in diesem PR: 18 Artikel tragen keine Stempel,
liegen aber schon vorher unter der Mindestdichte (Altfälle). Sie gehören der
Dichte-Regel des Optimizers und nicht diesem Heiler; die Liste steht im
Bericht des Laufs.

## 4. Was jetzt mechanisch verhindert wird

1. **Kein Dauerrot durch Kalibrierung:** Der Regressionstest kennt keinen Bestand mehr aus Zahlen, sondern misst.
2. **Kein Dauerrot durch Alterung der Dependabot-PRs:** Mit gültigem Manifest kann Dependabot wieder rebasen; die npm-Züge sind eingelöst.
3. **Keine PR-Kette beim GSC-Import:** ein rollierender PR.
4. **Kein zweiter Verfassungstext:** die Takt-Ziele stehen nur im Worker, die Wache prüft Eigenschaften.
5. **Kein stiller Dismiss:** jede Ausnahme im Audit braucht Begründung, Frist und ein Nachweis-Kommando, das im Lauf live laufen muss.

## 5. Prüfprotokoll (Auszug, lokal mit `requirements-ci.txt` und Hugo 0.168.0 extended)

```
python3 -m unittest scripts.tests.test_faktenfrische_kapazitaet   → 96 Tests OK
python3 -m unittest scripts.tests.test_git_sync                   → 77 Tests OK
python3 -m unittest scripts.tests.test_watchdog_deploy_close      → 26 Tests OK
python3 -m unittest scripts.tests.test_integrity_guard            → 66 Tests OK
python3 scripts/abhaengigkeits_wache.py --audit                   → 325 Versionen, 2 Treffer, 0 blockierend
python3 scripts/automation_takt_wache.py --pruefe/--selftest      → grün / 16 Proben
node --test cloudflare/automation-takt/test/worker.test.mjs       → 33 Tests OK
python3 scripts/url_substring_guard.py                            → 1497 Dateien grün
python3 scripts/governance_contract.py                            → 47 Regeln erfüllt
python3 scripts/automation_premium_audit.py --strict              → grün
python3 scripts/manifest_guard.py                                 → GRÜN (15 Dateien)
pip install --require-hashes -r requirements-ci.txt (frisches venv) → OK
npm ci --dry-run (4 Verzeichnisse)                                → je OK
hugo --minify (0.168.0 extended)                                  → 138 Seiten
```
