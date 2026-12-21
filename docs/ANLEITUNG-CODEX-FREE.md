# Anleitung: Codex-Free-Fix (kostenloser Codex-Ersatz für dieses Repo)

> Stand: 21.12.2026 · Eigenbau, **kein OpenAI-Code** und keine Kopie von Codex,
> sondern ein schlankes Agenten-Muster nachgebaut: Fehler-Log lesen →
> Patch vorschlagen → gegen die Repo-Gates prüfen → PR eröffnen.
> Gemergt wird ausschließlich von Hand.

## Was das ist – und was nicht

| | OpenAI Codex (kostenpflichtig) | Codex-Free-Fix (diese Anleitung) |
|---|---|---|
| Kosten | Abo (Plus/Pro) | **0 €** (Free-Tarife von Gemini oder Groq) |
| Modell | GPT-Modelle von OpenAI | `gemini-2.5-flash` bzw. `llama-3.3-70b-versatile` (einstellbar) |
| Ablauf | Cloud-Agent mit eigener Sandbox | GitHub Action: Log holen → Patch → Gates → PR |
| Ergebnis | Code-Änderungen, oft direkt lauffähig | Kleiner Patch-Vorschlag als PR, Mensch merged |
| Stärken | Große Refactorings, viele Dateien, lange Läufe | Einzelne, klar abgegrenzte Fehler (Build, Gate, Skript) |
| Schwäche | Kostet | Sieht nur die im Log genannten Dateien, keine Vollrepo-Analyse |

## Diese Dateien kommen ins Repo

| Datei | Zweck |
|---|---|
| `AGENTS.md` (Wurzel) | Wegweiser für Codex & Co. – verweist auf `CLAUDE.md` und diese Anleitung |
| `scripts/codex_free_fix.py` | Der Agent selbst (nur Python-Standardbibliothek, keine Abhängigkeiten) |
| `scripts/tests/test_codex_free_fix.py` | Offline-Tests (22 Stück) |
| `.github/workflows/codex-free-fix.yml` | Action: startet bei roten Kern-Gates, eröffnet den PR |
| `docs/ANLEITUNG-CODEX-FREE.md` | Diese Anleitung |

Die Ordnerstruktur des Pakets entspricht der Repo-Wurzel: einfach den
Inhalt ins Wurzelverzeichnis des Blogs übernehmen (vorhandene Dateien
werden nicht überschrieben – es kommen nur neue hinzu).

## Einrichtung (einmalig, ca. 10 Minuten)

### 1. Kostenlosen API-Schlüssel holen

- **Gemini (Standard):** [Google AI Studio](https://aistudio.google.com) →
  „Get API key“ → Schlüssel erstellen.
- **Alternative Groq:** [Groq Console](https://console.groq.com) → API Keys →
  Schlüssel erstellen.

Den Schlüssel **niemals** in Chat, PR, Issue oder Datei schreiben – er kommt
ausschließlich als GitHub-Secret ins Repo (nächster Schritt).

### 2. Secret (und optional Variable) in GitHub hinterlegen

Im Repo: **Settings → Secrets and variables → Actions**

- Unter **Secrets**: `GEMINI_API_KEY` mit dem Schlüssel aus Schritt 1
  (bei Groq stattdessen `GROQ_API_KEY`).
- Unter **Variables** (optional): `CODEX_FREE_PROVIDER=groq` für Groq,
  `CODEX_FREE_MODEL=<modellname>`, falls du ein anderes Modell willst
  (Standard ohne Variable: Gemini `gemini-2.5-flash`, Groq
  `llama-3.3-70b-versatile`).

### 3. Triggerliste prüfen

Die Action startet nur bei Fehlschlägen auf `main` dieser Workflows
(die Namen müssen exakt der `name:`-Zeile entsprechen):

`Deploy auf GitHub Pages`, `SEO-Parität …`, `E2E-Tests (Playwright)`,
`Premium-Governance`, `Beweis-Gate …`, `Entity-Marken-Gate …`,
`Lesehilfen-Gate …`

Weitere Gates nur bewusst ergänzen (Liste in
`.github/workflows/codex-free-fix.yml` unter `workflow_run.workflows`) –
jeder Eintrag kann PRs erzeugen.

### 4. Ersten Testlauf starten

**Actions → Codex-Free-Fix (CI-Fehler → PR-Vorschlag) → Run workflow**

- `run_id` leer lassen: Es wird der letzte fehlgeschlagene Lauf genommen.
- Oder die Run-ID eines konkreten Fehlschlags angeben (steht in der URL
  eines Laufs: `…/actions/runs/<ID>`).
- `files` (optional): Dateien, die der Agent zusätzlich als Kontext lesen soll.

Ergebnis findest du in der Lauf-Zusammenfassung und als Artefakt
`codex-free-<laufnummer>` (Log + Zusammenfassung). War der Patch gut und die
Prüfung grün, steht danach ein PR des Tokens `codex-free/fix-<run-id>` bereit.

### 5. Optional: PRs lösen selbst CI aus (PAT)

Ohne Weiteres erzeugt der PR mit dem eingebauten `GITHUB_TOKEN`. GitHub
startet dafür **keine** Workflows auf dem PR (gleiche Einschränkung wie
beim Deploy-Catchup im Repo dokumentiert). Workaround ohne PAT: Den PR
einmal schließen und neu öffnen – dann laufen die Checks.

Wer es dauerhaft bequem will, hinterlegt ein feingraniges PAT als Secret
`CODEX_FREE_GH_TOKEN` (nur dieses Repo, Rechte: *Contents* und
*Pull requests* schreibend, mit Ablaufdatum). Der Workflow nutzt es, wenn
es vorhanden ist.

## Lokal testen (ohne GitHub, ohne Risiko)

```bash
# Nur Vorschlag anzeigen, nichts schreiben (Dry-Run ist der Standard):
GEMINI_API_KEY=... python3 scripts/codex_free_fix.py --log-file fehler.log

# Patch anwenden und die Standard-Gates fahren:
GEMINI_API_KEY=... python3 scripts/codex_free_fix.py --log-file fehler.log --apply

# Zusätzliche Dateien in den Kontext geben, Hugo/SEO mitprüfen (falls vorhanden):
GEMINI_API_KEY=... python3 scripts/codex_free_fix.py --log-file fehler.log \
  --files scripts/beispiel.py --verify py_compile,skript_syntax_wache,skills_vertrag,hugo_build,seo_check --apply
```

Ganz ohne API-Key geht es mit `--response-file antwort.json`: Fehlertext in
einen beliebigen Chat (auch kostenlos) geben, dessen JSON-Antwort speichern
und vom Skript validieren, anwenden und testen lassen.

Tests des Agenten selbst:

```bash
python3 scripts/tests/test_codex_free_fix.py
```

## Was der Agent niemals tut

- **Kein Push auf `main`, kein Merge** – er endet beim PR-Vorschlag.
- **Geschützte Dateien** werden abgelehnt (Validierung vor jeder Änderung):
  `.github/workflows/**`, `cloudflare/**`, `newsletter-worker/**`,
  `tools/n8n/**`, `hugo.toml`, `CLAUDE.md`, `AGENTS.md`, `README.md`,
  `layouts/_partials/head.html`,
  `layouts/_default/_markup/render-link.html`,
  `layouts/index.sw.js`, `data/integrity_lock.json` und er selbst.
- **Keine eigenen Befehle ausführen:** Geprüft wird nur mit fester Allowlist
  (`py_compile` der geänderten Dateien, `skript_syntax_wache.py`,
  `skills_vertrag.py`, optional Hugo-Build und `npm run seo:check`).
- **Maximal 5 Patches**, jeder als exakt einmal vorkommender Textausschnitt;
  passt eine Stelle nicht zum Dateistand, wird **nichts** geschrieben.
- **Logs werden bereinigt:** Token-artige Muster werden vor dem Versand an
  die API durch `***REDACTED***` ersetzt, das Log auf die letzten
  60.000 Zeichen gekürzt. Trotzdem gilt: Fehlertexte mit echten internen
  Daten nicht ohne Prüfung an einen externen Dienst schicken.

## Kosten & Grenzen der Free-Tarife

- Der Betrieb ist im Free-Tarif kostenlos, aber **rate-limitiert**
  (Anfragen pro Minute/Tag je nach Anbieter und Modell). Wird das Limit
  erreicht, bricht das Skript mit Exit-Code 4 ab und erstellt **keinen** PR.
- Der Kontext ist bewusst klein: nur Dateien, die im Log genannt werden
  (max. 6, Fenster um die Fehlerzeile). Die 900 Dateien unter `.claude/` und
  die Datenbestände unter `data/` werden nicht durchsucht (siehe `AGENTS.md`).
- Neue Dateien nur ausnahmsweise (`"create": true`) – Fehlerbehebung ist
  auf Änderungen an Bestand ausgelegt.
- Bei großen Umbauten (viele Dateien, Architekturänderungen) ist ein
  bezahlter Agent weiterhin die bessere Wahl; Codex-Free-Fix ist für die
  alltäglichen „ein Gate ist rot“-Fälle gedacht.

## Fehlerbehebung

| Symptom | Ursache & Abhilfe |
|---|---|
| Exit 4 „Kein API-Key“ | Secret heißt falsch oder fehlt → Name exakt `GEMINI_API_KEY` bzw. `GROQ_API_KEY` |
| Exit 4 „LLM-Aufruf fehlgeschlagen“ | Free-Limit erreicht oder Modellname falsch → `CODEX_FREE_MODEL` setzen, kurz warten, erneut starten |
| „old_text nicht gefunden“ | Datei hat sich seit dem Fehlschlag geändert → neuen fehlgeschlagenen Lauf als Basis nehmen (manueller Start ohne `run_id`) |
| Prüfung rot nach dem Patch | Details stehen in der Zusammenfassung im PR/Lauf-Artefakt; Agent macht eine Korrekturrunde (`--max-rounds`, Standard 1), danach bleibt es deine Baustelle |
| PR ohne Checks | `GITHUB_TOKEN`-Einschränkung → PR schließen und neu öffnen oder PAT als `CODEX_FREE_GH_TOKEN` hinterlegen |
| Zu viele PRs | Triggerliste in der Workflow-Datei verkleinern oder den Workflow unter **Actions** deaktivieren |

## Deaktivieren

In GitHub: **Actions → Codex-Free-Fix → … → Disable workflow** – fertig.
Entfernen geht per normalem Commit (die fünf Dateien oben löschen). Das
Skript lokal zu behalten ist harmlos.

## Ehrlicher Hinweis zum Schluss

„Kostenlos Codex nachbauen“ heißt hier: gleiches Arbeitsmuster
(Log → Agent → Patch → Prüfung → PR), nicht dieselbe Modellqualität.
Für den Blog-Alltag – ein Hugo-Build-Fehler hier, ein Python-Gate dort,
ein Frontmatter-Befund in der SEO-Parität – ersetzt es einen Großteil der
lästigen Kleinarbeit. Den Rest entscheidet weiterhin der Mensch; genau
dafür ist der PR da.
