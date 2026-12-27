# Grill Me – Aufnahme in den Blog (Highend, 27.12.2026)

**Auftrag (wörtlich):** „Sorge dafür das der Grill Me - Skill von GitHub
dauerhaft in meinen Blog auf Highend-Level einer Profi-Agentur installiert
wird."

**Ergebnis in einem Satz:** Der Ursprungs-Skill `grill-me` (mattpocock/skills,
MIT) liegt mit seiner Methode `grilling` als Fremd-Anlage im Baum, ist im Kern
geroutet, lizenziert, im Lizenz-Register und im Themen-Portfolio entschieden,
unter dem Siegel gezeichnet – und durch die Hausregeln so eingefasst, dass ein
Interview keinen Beschluss ersetzen kann.

---

## 1. Die Entscheidung: welche Anlage „Grill Me" ist

Der Auslöser „grill me" ist auf GitHub mehrfach belegt. Die Auswahl ist keine
Geschmacksfrage, sondern eine Lizenzfrage – K6 lässt fremden Code nur mit MIT
oder Apache-2.0 ins Repo (oder mit Ausnahme samt Grund, Entscheidung und
Frist). Nachgemessen am 27.12.2026 über die GitHub-API:

| Anlage | Sterne | Lizenz | Inhalt | Urteil |
|---|---|---|---|---|
| `mattpocock/skills` (Ordner `skills/productivity/`) | Ursprungsanlage, aktiv gepflegt (letzter Push 27.12.2026) | **MIT**, Copyright (c) 2026 Matt Pocock | zwei Skills: `grill-me` (Einstieg) + `grilling` (Methode) | **aufgenommen** |
| `RobMitt/grill-me-skill` | ≈ 2.700 | **keine** (API: `license: null`) | eine Datei, ein Zeiger-Text auf die Methode | abgelehnt |
| `KAIXUAN-zhang-bot/grillme-skill` | 49 | MIT (Angabe) | chinesische Fassung, drei Skills | abgelehnt: Übersetzung einer Kopie, kein Ursprung |
| `Jekudy/grillme-skill`, `joshuawheelock/grill-me`, `max4c/skills` | 101 / 16 / 12 | gemischt | Varianten | abgelehnt: Zweitverwertung ohne eigenen Beleg |

Die verbreitetste Einzeldatei scheidet aus demselben Grund aus, aus dem
`web-design-guidelines` am 01.11.2026 entfernt wurde: **keine Lizenz, keine
Permission Notice, kein Vendor-Recht.** Der Sternezähler ersetzt keine
Erlaubnis. Dazu kommt der zweite Grund, der für die Ursprungsanlage spricht:
`grill-me` und `grilling` sind **ein** Werkzeug. Der Upstream-Text von
`grill-me` besteht aus einem Satz – „Call the Skill tool with \"grilling\"." –
und die Substanz (Design-Baum, Runden, Frontier) liegt in `grilling`. Nur
`grill-me` zu installieren wäre ein Zeiger ins Leere, nur `grilling` zu
installieren würde den Auslöser verlieren, den der Inhaber genannt hat.

## 2. Was installiert wurde

Der Skills-CLI ist die einzige Schreibe für `skills-lock.json` (ein von Hand
gesetzter `computedHash` sieht gültig aus und ist es nie). Befehl, wie er lief:

```bash
npx -y skills@1.7.4 add mattpocock/skills --skill grill-me --skill grilling -a claude-code -y
```

| Pfad | Bytes | Herkunft |
|---|---|---|
| `.claude/skills/grill-me/SKILL.md` | 157 | Upstream, unverändert (`computedHash` `9cdbb4b8…fc7d`) |
| `.claude/skills/grill-me/agents/openai.yaml` | 137 | Upstream (Anzeigename „Grill Me", implizite Auslösung aus) |
| `.claude/skills/grill-me/LICENSE.txt` | 1.068 | MIT-Volltext der Upstream-Root, unverändert |
| `.claude/skills/grilling/SKILL.md` | 1.921 | Upstream, unverändert (`computedHash` `b65708da…9036`) |
| `.claude/skills/grilling/agents/openai.yaml` | 113 | Upstream |
| `.claude/skills/grilling/LICENSE.txt` | 1.068 | derselbe MIT-Volltext (SHA-256 `0e7ac423…dbb5`) |

`skills-lock.json` führt beide Einträge (Stand: 86 Fremd-Skills) mit
`source: mattpocock/skills`, `sourceType: github` und dem `skillPath` des
Upstreams. Der CLI hat den Lock beim Schreiben neu sortiert (`ponytail` rückt an
seinen alphabetischen Platz); die Hashes aller übrigen Einträge sind unverändert
– `git diff skills-lock.json` zeigt genau zwei neue Blöcke und eine
Positionsverschiebung.

## 3. Das Protokoll der Aufnahme (sieben Schritte, alle belegt)

1. **CLI laufen lassen** – Ordner und Lock entstehen zusammen (§2).
2. **Lizenztext prüfen und kopieren** – MIT-Volltext liegt in **beiden** Ordnern;
   Apache-2.0-relevante NOTICE gibt es im Upstream nicht, also ist keine nötig.
3. **Register nachziehen** (`data/skill_lizenzen.json`): `stehen`
   (`mattpocock/skills` → Upstream-LICENSE), `notiz` (warum zwei Skills, warum
   kein ausführbarer Code, welche Hausregel vorgeht) und je ein
   `skills`-Eintrag mit `lizenz: MIT`.
4. **Portfolio entscheiden** (`data/skill_portfolio.yaml`, P1): beide Skills
   unter `ausgeschlossen` mit `grund`, `entscheidung` und `faellig`
   2027-06-30 – **nicht** unter `produktion`.
5. **Router im Kern** (`CLAUDE.md`, Abschnitt „Fremd-Skills mit eigenem
   Router"): wann gegrillt wird, wo die Methode liegt, wer entscheidet.
6. **Runbook ergänzt** (`docs/ANLEITUNG-SKILLS.md`): Aufnahme, Befehl,
   Portfolio-Begründung, was ein `npx skills update` anfasst.
7. **Siegel neu gezeichnet**, weil `data/skill_lizenzen.json` und
   `data/skill_portfolio.yaml` unter `FEST` liegen (K8).

## 4. Portfolio: warum `ausgeschlossen` und nicht `produktion`

Gegrillt wird ein **Plan**, kein Artikel. Das Werkzeug bedient keines der sechs
Inhaltsthemen und keinen der belegten Kanäle (`website`, `newsletter`,
`pinterest`, `mastodon`, `instagram`, `suchmaschine`, `presse`, `blog`) – ein
Entscheidungs-Interview wäre dort eine Behauptung. Es steht deshalb in
derselben Klasse wie `agent-reach` und `skill-creator`: **installiert,
geroutet, aber nicht Teil des Themen-Budgets** (Ausnahme von P3), mit Frist
statt stiller Abschaffung (P5).

Stand nach der Aufnahme:

| Kennzahl | vorher | nachher |
|---|---|---|
| Skills unter `.claude/skills` | 91 | 93 |
| Fremd-Skills im Lock | 84 | 86 |
| Themen / Skills mit Thema | 12 / 49 | 12 / 49 |
| ausgeschlossen | 38 | 40 |
| Beschreibungs-Summe (K9) | 46,1 KB | 46,3 KB (Budget 56 KB) |

Die Frist 2027-06-30 ist **keine Entfernungsdrohung, sondern eine Lese-Prüfung**:
Wenn das Werkzeug bis dahin nicht benutzt wurde, ist die Frage „brauchen wir das
noch?" ehrlicher als ein Eintrag, den niemand mehr ansieht.

## 5. Der Router-Text im Kern (die operative Regel, wörtlich)

> **`grill-me` + `grilling` (mattpocock/skills, MIT) – der Auftrag vor dem Bau:**
> Ist ein Vorhaben noch unscharf („grill mich", „stress-test", „bevor wir das
> bauen", Layout-Umbau, neuer Fremd-Skill, neue Wache, Preis- oder
> Themenentscheidung), wird **zuerst interviewt, dann gebaut**: `grill-me` ist
> der Einstieg, die Methode (Design-Baum, Runden, Frontier) steht in
> `.claude/skills/grilling/SKILL.md`. Fakten zu einer Frage sucht der Agent im
> Repo, statt sie zu stellen – **entschieden wird vom Inhaber**. D1–D25 und die
> YMYL-Freigabe (D13) sind kein Gegenstand des Interviews; gebaut wird erst nach
> seiner Zustimmung, und das Ergebnis ist eine `ENTSCHEIDUNG-…`-Akte nach dem
> Muster der Entscheidungen im Root. Ist der Auftrag entschieden, gilt der
> zuständige `ff-*`-Skill – nicht das Interview.

Diese Zeile steht im Kern und nicht in einem `ff-*`-Skill, weil sie **jeden**
Auftrag betrifft, bevor er beginnt – und weil `npx skills update` den Kern nicht
anfasst. Der Fremd-Ordner bleibt unberührt von Hauswerk (K10): eine eigene Datei
dort wäre eine Löschung auf Zeit, die Lehre aus der `copy-editing`-Ausgabe vom
01.11.2026.

## 6. Was der Skill bewusst nicht tut

* **Er entscheidet nichts.** Er stellt Fragen; die Antworten gehören dem
  Inhaber. Ein Interview, das eine YMYL-Freigabe (D13) „mitentscheidet", wäre
  ein Regelbruch, kein Feature.
* **Er schreibt keine Dateien und geht nicht ins Netz.** Kein ausführbarer
  Code, kein Secret, kein Modellaufruf – die Transportweg-Sperre (T1, D20) ist
  unberührt.
* **Er ersetzt keine Wache.** Was veröffentlicht wird, entscheiden weiter die
  Gates (`npm run test:*`, `.github/workflows/seo-paritaet.yml` etc.).
* **Er grillt keine entschiedenen Aufträge.** Ist etwas beschlossen, gilt der
  zuständige `ff-*`-Skill; Nachfragen ohne Anlass kosten nur Zeit.

## 7. Beweis (die Läufe dieses Vorgangs)

```bash
python3 scripts/skills_vertrag.py                 # 93 Skills, 0 Befunde (K1–K10)
python3 scripts/skills_vertrag.py --selftest      # 21 eingefrorene Fälle grün
python3 scripts/skills_portfolio.py               # 12 Themen, 40 ausgeschlossen, 0 Befunde
python3 scripts/skills_portfolio.py --selftest    # 15 eingefrorene Fälle grün
python3 -m unittest scripts.tests.test_skills_vertrag   # 40 Tests
python3 scripts/trigger_wache.py --check          # 107 Workflows, 0 Befunde
python3 scripts/integrity_guard.py --gate         # Siegel passt zum Baum
python3 scripts/skript_syntax_wache.py            # liegender Stand kompiliert
```

Gemessen am 27.12.2026 in dieser Session (Hugo 0.168.0 extended, lokal aus
`requirements-hugo.txt` in ein Wegwerf-Venv installiert – das Repo selbst bleibt
unberührt):

| Lauf | Ergebnis |
|---|---|
| `python3 scripts/skills_vertrag.py` | 93 Skills, **0 Befunde, 0 Warnungen** (K1–K10) |
| `python3 scripts/skills_vertrag.py --selftest` | 21 eingefrorene Fälle grün |
| `python3 scripts/skills_portfolio.py` | 12 Themen, 49 mit Thema, 40 ausgeschlossen, 86 installiert, **0 Befunde** (P1–P7) |
| `python3 scripts/skills_portfolio.py --selftest` | 15 Fälle grün |
| `python3 -m unittest scripts.tests.test_skills_vertrag` | **40 Tests, OK** (1 übersprungen: der Umzugs-Auszug fehlt planmäßig) |
| `python3 scripts/trigger_wache.py --check` | 107 Workflows, 0 Befunde |
| `python3 scripts/integrity_guard.py --gate` | Grün, 55 Kerndateien, Siegel bei `a2c228a` neu gezeichnet |
| `python3 scripts/skript_syntax_wache.py` | 809 Dateien kompilieren |
| `hugo --destination public` | 138 Seiten, 3.261 statische Dateien, Exit 0 |
| `npm run seo:check` | Linktexte/Alt-Texte grün (433 Seiten, 15.435 Links, 970 Bilder), SEO-Cockpit P1–P3 = 0 |
| `python3 tools/nachlauf_grill_me.py --selftest` | 4 Fälle grün (Quelle, Heilung, Drift, fehlender Ordner) |
| `python3 tools/nachlauf_grill_me.py --check` | grün; nach simuliertem Update-Verlust Exit 1, nach Nachlauf bytegleich wiederhergestellt |

Damit ist die Zusage nicht das Gefühl, dass „die Checks ja grün waren", sondern
ein Lauf, den man wiederholen kann.

## 8. Was aussteht (ehrlich)

* **Erprobt ist die Aufnahme, nicht die Wirkung.** Ob das Interview einen
  Auftrag wirklich schärft, zeigt sich am ersten echten Einsatz – nicht an
  einem grünen Gate. Deshalb die Frist im Portfolio.
* **Das Upstream-Leben ist fremd.** `mattpocock/skills` ist aktiv (Changesets
  für `grilling` liegen im Repo). Ein `npx skills update` kann Text und
  `computedHash` ändern; Register und Portfolio bleiben gültig, die Router-Zeile
  im Kern auch. Zieht der Upstream den Skill um oder ein, meldet K4 den
  Unterschied, statt dass es still passiert.
* **Der eine bekannte Bruch ist geschlossen, nicht beschrieben.** Der Upstream
  führt die Lizenz nur in der Repo-Root; `npx skills update` legt den Ordner
  ohne `LICENSE.txt` ab, K6 wäre rot. Dafür liegt `tools/nachlauf_grill_me.py`:
  er nimmt den Text aus Git (kein zweiter Lizenztext im Baum), ist idempotent
  und meldet mit `--check` (Exit 1) den Zustand nach einem Update. Belegt:
  Löschen simuliert, `--check` meldet, Nachlauf schreibt bytegleich zurück,
  `--check` wieder grün; `--selftest` 4 Fälle offline.
* **`disable-model-invocation: true`** gilt für `grill-me` (der Agent greift
  nicht von selbst zu, der Inhaber ruft). Im Kern-Router ist der Auslöser
  benannt, damit die Grenze nicht zur Unauffindbarkeit wird.

---

**Abschlussvermerk:** Aufgenommen am 27.12.2026 über den gepinnten Skills-CLI
(`skills@1.7.4`), Lizenz MIT mit Volltext in beiden Ordnern, Register- und
Portfolio-Eintrag gesetzt, Router im Kern, Siegel neu gezeichnet, alle Wachen
des Skill-Systems grün – und mit `tools/nachlauf_grill_me.py` ein belegter Weg
zurück für den Fall, dass ein Update die Lizenztexte mitnimmt.
