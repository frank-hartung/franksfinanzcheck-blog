# Review-Stack: CodeRabbit + SonarQube Cloud

**Stand:** 2026-12-29 · **Betreiber:** frank-hartung · **Status:** entschieden und in Kraft
**Wahrheitsdatei:** `data/review_stack.yaml` · **Vollzug:** `scripts/review_stack_wache.py`
**Anleitung:** `docs/ENTWICKLER-WERKZEUGE.md` → „Review-Stack"
**Prüftermin:** 2027-06-30 (danach wird der Lauf rot, siehe §9)

Dieses Dokument trifft die dauerhafte Entscheidung über die Prüf-Schicht des
Blogs. Es entscheidet nicht nur *welche* Werkzeuge, sondern *was sie nie
dürfen* — und wie beides durchgesetzt wird, wenn es niemand mehr liest.

---

## 1. Die Entscheidung in einem Satz

> Der Blog bekommt **zwei** Prüfer mit klar getrennten Zuständigkeiten: einen
> semantischen (CodeRabbit) und einen mechanischen (SonarQube Cloud). Beide
> sind für ein öffentliches Repository kostenlos, **keiner** von beiden bekommt
> Merge-Autorität, und die Entscheidung selbst wird von einer Wache bewacht
> statt von Erinnerung.

| Werkzeug | Rolle | Zuständig für | Nicht zuständig für |
|---|---|---|---|
| **CodeRabbit** | PR-Review | Verstöße gegen die *Hausregeln* im Diff: D4/D6 (Selbsttest), D10 (Exit-Codes), N-17.5 (`${{ github.event }}` in `run:`), N-17.6 (ReDoS), D9 (Report ohne Erzeuger) | alles, was ein Gate hart entscheidet |
| **SonarQube Cloud** | Qualitäts-Gate | Mechanisch reproduzierbar: Null-Dereferenzierung, Resource-Leak, toter Code, Duplikat, Security Hotspot auf **neuem** Code | Editorial (D13–D19), Security-Scanning (das macht CodeQL) |

## 2. Warum überhaupt — die Diagnose

Das Repository hat **kein Werkzeug-Loch, sondern ein Kontext-Loch**:

| Vorhanden | Zahl |
|---|---|
| GitHub-Workflows | 109 zum Zeitpunkt der Diagnose (+1: diese Wache) |
| Python-Guards in `scripts/` | 443 zum Zeitpunkt der Diagnose (+1: diese Wache) |
| Geschriebene Hausregeln (`CLAUDE.md`, D1–D25, N-17) | 22 KB |
| Vendored Skills | ~900 Dateien |
| Bestehende Gates | CodeQL (hart), Playwright-E2E (18 Specs), Lighthouse, axe-core, Link-Check, Dependabot mit SHA-Pinning |

Die Regeln, gegen die ein Reviewer prüfen müsste, stehen also längst im Repo —
nur liest sie kein Prüfer. Ein generischer Reviewer würde genau das Gegenteil
bewirken: Kommentare über Stilfragen, während die Dauerregeln unbeachtet
bleiben. Deshalb sind die Pfad-Instruktionen in `.coderabbit.yaml` neun
Verweise auf bestehende Regeln und keine einzige eigene Geschmacksregel.

## 3. Die Arbeitsteilung — warum zwei und nicht einer

Ein LLM-Reviewer urteilt **semantisch** und damit gelegentlich falsch, in beide
Richtungen: Er übersieht einen echten Fehler und erfindet einen, der keiner ist.
Sonar urteilt **mechanisch**: Ein Befund von dort ist immer wahr, die einzige
offene Frage ist, ob er wichtig ist.

Wer nur den semantischen Prüfer nimmt, baut auf eine Meinung. Wer nur den
mechanischen nimmt, findet keinen Verstoß gegen eine Hausregel — Sonar weiß
nichts von D10. Die beiden ersetzen einander nicht; deshalb zwei, und deshalb
in dieser Reihenfolge.

## 4. Die drei Grenzen (der eigentliche Inhalt der Entscheidung)

Ohne diese drei Zeilen wäre der Stack ein Rauschen-Verstärker. Sie stehen in
`data/review_stack.yaml` und werden bei jedem Lauf geprüft (R5, R7, R8/R9).

| Grenze | Regel | Warum |
|---|---|---|
| **Keine Merge-Autorität** | `request_changes_workflow: false` (R5) | Merge-Instanz sind CodeQL und die Deploy-Kette (D10: Exit 2 blockiert nie die Live-Site). Ein Fehlalarm eines LLM darf den Deploy-Pfad nicht anhalten. |
| **Aufmerksamkeitsbudget** | höchstens 2 geprüfte Pushes je PR (R7) | Ein Bot, der jeden Tippfehler-Commit erneut kommentiert, wird nach drei Wochen ignoriert — und ist dann teurer als keiner. Die Kosten dieses Stacks sind nicht Euro, sondern Aufmerksamkeit. |
| **Pflichtfilter** | `content/`, `data/`, `.claude/` ausgeschlossen (R8, R9) | Dort stehen fremde Instanzen: Redaktion (D13–D19), über 1.000 Zustandsdateien, ~900 vendored Fremd-Skills mit eigenem Lizenz-Gate (K1–K10). Ein zweiter Prüfer ohne diesen Kontext erzeugt nur Fehlalarme. |

## 5. Verworfene Alternativen

Damit die Frage nicht jedes Quartal neu gestellt wird, mit Grund und Preis
(Stand 12/2026):

| Alternative | Warum nicht |
|---|---|
| **Greptile** (~$30/Dev/Monat) | Stärke ist der Codebase-Graph großer, mehrsprachiger Anwendungen. 443 isolierte Guards sind kein Framework — der Graph zahlt sich hier nicht aus. |
| **Qodo Merge / PR-Agent** | Open Source und gut, aber Self-Hosting-Betrieb ohne Mehrwert bei einem Betreiber. |
| **Snyk / Socket.dev** | Doppelung: Dependabot (7-Tage-Cooldown, SHA-Pinning) und CodeQL decken Supply-Chain bereits ab. |
| **Chromatic / Percy** | Visuelle Regression ist erst bei Cover-Umbauten relevant. Dann wäre Argos über die bestehende Playwright-Suite der günstigere Weg. |
| **GitHub Copilot Code Review** | Native und billig, liest die Repo-Regeln aber nur über eine eigene Instruktionsdatei. Die Hausregeln stehen in `CLAUDE.md` und den `ff-*`-Skills. Bleibt **Rückfallweg**, nicht Erstwahl. |
| **Kein Werkzeug** | Vertretbar — aber dann bleibt die Lücke: Die Regeln sind geschrieben und werden von keiner Maschine gelesen. Genau das war der Anlass. |

## 6. Kostenmodell — und seine Bruchstelle

Beide Werkzeuge sind **0 €**, und zwar nicht auf Kulanz, sondern weil das
Repository öffentlich ist:

| Werkzeug | Tarif | Bedingung |
|---|---|---|
| CodeRabbit | OSS-Angebot (Team-Funktionen, unbegrenzte öffentliche Repos) | Repository öffentlich; unter 10 Stars teils manuell auszulösen |
| SonarQube Cloud | Free-Plan: öffentliche Projekte unbegrenzt | Repository öffentlich; PR-Analyse nur gegen `main` — hier ausnahmslos der Fall |

**Die Bruchstelle:** Wird das Repository privat, greifen die Bezahltarife ohne
Warnung — CodeRabbit ab **1 USD je Review** (25 Dateien; 3 USD mit Security-Review),
SonarQube Cloud ab **34 USD/Monat**. Diese Annahme wird deshalb nicht geglaubt,
sondern in CI gegen die Plattform geprüft (`gh api repos/:owner/:repo --jq .private`)
und bei Wechsel mit **R12 rot** quittiert. Eine Kostenannahme, die nur in einem
Dokument steht, ist eine Meinung.

## 7. Was diese Entscheidung ausdrücklich NICHT ist

- **Kein Ersatz für die Gates.** CodeQL, `--selftest`, `skript_syntax_wache.py`
  und die Deploy-Kette bleiben die Instanz. Ein grüner Review ist kein
  Merge-Grund, ein roter ist ein Prüfauftrag.
- **Kein Ersatz für menschliche Fachfreigabe.** D13 (YMYL) bleibt unberührt:
  Versicherung, Rente, Kredit und Steuer gehen nie ohne Fachfreigabe live.
- **Keine Coverage-Messung.** Der Free-Plan enthält eine Coverage-Bedingung
  ohne Datenbasis. Das ist entschieden, nicht übersehen: siehe §10 — mit dem
  Auslöser, der die Entscheidung kippt.
- **Keine automatische Heilung.** Kein Werkzeug schreibt selbstständig in
  `main`. Der Bot kommentiert, der Mensch entscheidet.

## 8. Wie die Entscheidung dauerhaft wird

Eine Entscheidung, die nur in einem Dokument steht, verrottet. Vier Träger
halten sie:

1. **SSOT** — `data/review_stack.yaml` ist die Wahrheit über Werkzeuge, Rollen,
   Grenzen, Kostenannahme, verworfene Alternativen und Prüffrist.
2. **Wache** — `scripts/review_stack_wache.py` vergleicht SSOT und die beiden
   Konfigurationsdateien (R1–R12) und nennt Regel, Datei und Grund. Mit
   `--selftest`: 1 Gegenprobe, 6 Sabotage-Proben, 2 Kostenproben (D4, D6).
3. **CI** — `.github/workflows/review-stack-wache.yml` läuft bei Änderungen an
   den drei Dateien, bei jedem PR-Weg in diese Datei und nächtlich. Die
   Sichtbarkeit des Repos wird dort **gegen die Plattform** geprüft, nicht
   gegen die eigene Behauptung.
4. **Frist** — `pruefung_faellig: 2027-06-30`. Danach ist der Lauf rot. Das ist
   Absicht: Eine Entscheidung ohne Prüftermin ist keine Entscheidung, sondern
   ein Zustand.

## 9. Prüftermin und Rückabwicklung

**Am 2027-06-30 wird neu entschieden.** Prüffragen, in dieser Reihenfolge:

1. Hat der Reviewer in sechs Monaten **einen** Fehler gefunden, den kein Gate
   gefunden hätte? Wenn nein: abschalten. Der Stack ist dann Zeremonie.
2. Wurden mehr als **die Hälfte** seiner Kommentare als Fehlalarm geschlossen?
   Wenn ja: `profile` senken oder Pfad-Instruktionen schärfen, nicht abschalten.
3. Ist der Prüfaufwand je PR gestiegen oder gefallen?

**Rückabwicklung (unter 10 Minuten, jederzeit):**

1. GitHub-App deinstallieren bzw. Repository in den App-Einstellungen abwählen.
2. `data/review_stack.yaml` → `werkzeuge: []`, `pruefung_faellig` auf ein
   Datum in der Vergangenheit.
3. Die beiden Konfigurationsdateien löschen.
4. Workflow `review-stack-wache.yml` löschen.

Nichts davon berührt `main`, die Gates oder die Live-Site. Ein Prüfer, den man
nicht in zehn Minuten loswird, ist eine Abhängigkeit — und Abhängigkeiten
brauchen diesen Blog nicht.

## 10. Entschiedene Randfragen — mit Auslöser, nicht offen gelassen

Eine dauerhafte Entscheidung, die vier Punkte offenlässt, ist keine. Jede Zeile
hier ist entschieden; die Spalte *Auslöser* sagt, wann die Entscheidung von
selbst kippt — damit sie nicht aus Vergesslichkeit kippt.

| Frage | Entscheidung | Auslöser, der sie neu aufwirft |
|---|---|---|
| **Coverage-Berichte** (`pytest --cov`) | **Jetzt nicht.** Gemessen wird Qualität, nicht Abdeckung. Das Free-Gate läuft ohne Datenbasis; die übrigen Bedingungen greifen trotzdem. | Ein Live-Fehler geht durch eine ungetestete Zeile — oder Sonar meldet das Gate **allein** wegen Coverage rot. Dann: `--cov` einführen, Bericht nach `coverage.xml`, Pfad in `sonar-project.properties` setzen (R10 erzwingt dann einen existierenden Erzeuger). |
| **OSS-Plan bei Sonar beantragen** | **Nein.** Der Free-Plan genügt, weil ausnahmslos alle PRs gegen `main` zielen — genau das ist seine Bedingung. | Ein PR soll gegen einen anderen Zielbranch geprüft werden, oder ein eigenes Quality Gate wird gebraucht. Beides ist heute nicht der Fall. |
| **Manuelles Auslösen unter 10 Stars** | **Hinnehmen.** Keine Maßnahme zur Star-Beschaffung: Das Repo ist Markenfläche (D1), keine Werbefläche für Werkzeuge. | entfällt mit dem Wachstum der Community; keine Aktion nötig. |
| **Visuelle Regression (Argos/Percy)** | **Nein, heute nicht.** Playwright prüft Verhalten, nicht Pixel; für ein Blog ohne tägliche Layout-Änderungen genügt das. | Die erste Layout- oder Cover-Variante nach D22 geht in Messung — dann über Argos auf der bestehenden Playwright-Suite, nicht über einen neuen Anbieter. |

Nicht entscheidbar und deshalb nicht entschieden: ob die Plattformen ihre
OSS-Angebote ändern. Dagegen steht R12 — die Kostenprobe prüft bei jedem Lauf
die Sichtbarkeit des Repositories, nicht die Preisliste. Ändert CodeRabbit
seine Bedingungen, fällt es beim Prüftermin auf, nicht erst auf der Rechnung.

---

**Aktenschluss.** Diese Entscheidung ist mit dem Merge dieses Dokuments in
Kraft. Ihr Vollzug ist maschinell nachweisbar: `npm run review:check`.
