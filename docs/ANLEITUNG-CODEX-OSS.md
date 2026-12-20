# ANLEITUNG: Codex kostenlos lokal nutzen (OSS-Modus)

> Stand: 20.12.2026 · Verifiziert mit **codex-cli 0.179.0** · Ergänzt die
> Gratis-Strategie aus der Codex-Recherche (Dezember 2026): Sobald das
> Free-Kontingent der Desktop-App erschöpft ist, ist der OSS-Modus der
> **einzige Weg, Codex unbegrenzt und ohne Bezahlung weiterzunutzen**.

**Was diese Einrichtung kann – und was nicht:**

| Kann | Kann nicht |
|---|---|
| Codex-Agent unbegrenzt kostenlos, **ohne OpenAI-Konto**, ohne API-Kosten | Modell-Qualität von GPT-6 Luna/Sol (lokale Modelle sind schwächer) |
| Lokal am Repo arbeiten: Fehler beheben, Tests, Refactorings, Content-Hilfe | Codex Cloud, Plugins, Team-Features |
| Recherche gratis über Agent Reach (siehe [`ANLEITUNG-AGENT-REACH.md`](ANLEITUNG-AGENT-REACH.md)) | Garantierte Ergebnisqualität wie im Abo – Ergebnisse prüfen! |
| Volle Offline-Fähigkeit (bis auf Modell-Download) | Web-Suche im Agent – dafür ist Agent Reach da |

---

## 1. Bausteine (Inventar)

| Bestandteil | Ort | Zweck | Kosten |
|---|---|---|---|
| Codex CLI | `npm install -g @openai/codex` | Der Agent (MIT, Open Source) | 0 € |
| Ollama **oder** LM Studio | eigener Rechner | Liefert das Modell lokal aus | 0 € |
| Modell | z. B. `gpt-oss:20b` | Das „Gehirn" (Standardmodell von Codex-OSS) | 0 € |
| Gate | [`scripts/codex_oss_gate.py`](../scripts/codex_oss_gate.py) | „Ist dieser Rechner bereit?" | – |
| Repo-Regeln | [`AGENTS.md`](../AGENTS.md) + [`CLAUDE.md`](../CLAUDE.md) | Codex kennt sich im Blog aus | – |

## 2. Hardware: welches Modell passt?

Codex setzt bei jedem lokalen Modell **zwei** Dinge voraus: **Tool-Calling**
(sonst kann der Agent keine Befehle ausführen) und ein **Kontextfenster
≥ 64k Token** (sonst verliert es größere Dateien aus dem Blick).

| Arbeitsspeicher | Empfehlung | Anmerkung |
|---|---|---|
| 16 GB | `gpt-oss:20b` (Standard) | Modell ~13 GB: 64k-Kontext **nur** mit KV-Cache `q8_0` + Flash Attention (RAM-Hinweis §3.2), sonst 32k-Notnagel |
| 32 GB und mehr | `gpt-oss:20b` flotter, größere Varianten, `qwen3-coder:30b` | mehr Qualität, spürbar mehr Tempo |
| 8 GB | **keine Empfehlung** | 7–14B-Modelle scheitern an Agentenaufgaben; dann besser das Free-Fenster der Desktop-App nutzen |

## 3. Installation (einmalig, ~10 Minuten)

### 3.1 Codex CLI

```bash
npm install -g @openai/codex     # Node.js ≥ 16 vorausgesetzt
codex --version                  # → codex-cli 0.179.0 (oder neuer)
```

### 3.2 Modell-Server

**Variante A – Ollama** (Empfehlung; einfachste Wartung):

1. Installer von <https://ollama.com> (Windows/macOS) bzw. die Linux-Anleitung
   dort. Codex benötigt Ollama **≥ 0.13.4** (der Befehl `ollama launch codex`
   setzt sogar ≥ 0.15 voraus).
2. Server starten (installiert oft als Dienst schon automatisch):

```bash
ollama serve                      # Terminal 1 – bleibt offen
ollama --version                  # zur Kontrolle
```

3. Standardmodell holen und auf 64k-Kontext stellen:

```bash
ollama pull gpt-oss:20b
```

> **Kontext-Falle (häufigster Fehler!):** Ollama startet Modelle je nach
> VRAM mit nur **4096 Token** Kontext. Für Codex **müssen ≥ 64k Token**
> freigegeben sein – Codex kann das über das OpenAI-Protokoll nicht selbst
> anheben. Entweder im Modelfile (`num_ctx = 65536`, dann `ollama create`)
> oder serverweit:
>
> - **Linux/macOS (Terminal):** `OLLAMA_CONTEXT_LENGTH=65536 ollama serve`
> - **Windows:** Ollama komplett beenden (Tray-Symbol → Quit) →
>   `setx OLLAMA_CONTEXT_LENGTH 65536` → Ollama neu starten.
>   Alternativ: Slider „Context“ in den Ollama-App-Einstellungen.
> - **Kontrolle:** `ollama run gpt-oss:20b "hi"` und dann `ollama ps` –
>   Spalte CONTEXT muss 65536 zeigen. Auch das Gate meldet zu kleine Fenster.
>
> Ohne diesen Schritt scheitert Codex mit „request exceeds the available
> context size (4096 tokens)" – meist schon beim ersten Auftrag.
>
> **RAM-Hinweis (16-GB-Rechner!):** Der Kontext-Speicher (KV-Cache) wird beim
> Laden des Modells **sofort komplett** reserviert – 64k kosten bei Standard-
> Präzision (`f16`) ~4 GB zusätzlich zu den ~13 GB Modell und sprengen damit
> 16 GB RAM (Fehlerbild: „failed to allocate buffer of size …"). Abhilfe:
> **beide** Varien gemeinsam setzen – Cache-Quantisierung wirkt nur mit
> Flash Attention:
> `setx OLLAMA_KV_CACHE_TYPE q8_0` + `setx OLLAMA_FLASH_ATTENTION 1`
> (halbiert den Cache auf ~2 GB, kaum merklicher Qualitätsverlust).
> Reicht das noch immer: Notnagel `setx OLLAMA_CONTEXT_LENGTH 32768` –
> kleine Aufträge laufen dann, große scheitern; das Gate meldet es als
> Hinweis. Nach jedem `setx`: Ollama komplett beenden (Tray → Quit) und neu
> starten, sonst wirkt die Variable nicht.

**Variante B – LM Studio:** App installieren, Modell laden (z. B.
`openai/gpt-oss-20b`), **lokalen Server auf Port 1234** starten. Auch hier
Kontext auf ≥ 64k stellen (Slider in den Modell-Einstellungen).

### 3.3 Prüfen

```bash
python3 scripts/codex_oss_gate.py
# → „Codex-OSS-Gate: EINSATZBEREIT“
```

## 4. Start & Konfiguration

```bash
# Interaktiv – fragt beim ersten Mal den Provider (ollama/lmstudio):
codex --oss

# Explizit, reproduzierbar:
codex --oss --local-provider ollama -m gpt-oss:20b

# Dauerhaft als Default in ~/.codex/config.toml:
#   oss_provider = "ollama"        # oder: "lmstudio"
# danach genügt:  codex --oss

# Nicht-interaktiv (z. B. in Automatisierung):
codex exec --oss --local-provider ollama "Beschriebenen Fehler in … beheben"
```

Nützliche Flags: `-C <dir>` Arbeitsverzeichnis · `-s workspace-write`
(Sandbox: nur Repo beschreibbar) · `-a on-request` (fragt vor riskanten
Befehlen nach).

## 5. Zusammenarbeit im Blog

1. **Repo-Regeln:** Codex liest [`AGENTS.md`](../AGENTS.md) automatisch –
   dort steht der Kurzleitfaden, [`CLAUDE.md`](../CLAUDE.md) ist die
   verbindliche Regelsammlung (Sicherheit, Design, Konventionen).
2. **Recherche (0 €, kein Kontingent):** Agent Reach bleibt die
   Recherche-Schicht – egal ob Claude Code oder Codex am Werk ist. Siehe
   [`ANLEITUNG-AGENT-REACH.md`](ANLEITUNG-AGENT-REACH.md); Gate-Status mit
   `python3 scripts/agent_reach_gate.py`.
3. **Vorschlag für die Fehlerbehebung:** Die große Fehlerliste (offene
   Wartungs-Vorgänge, Tests, Gates) lokal mit `codex exec --oss` abarbeiten;
   die kniffligen Fälle aufheben für das zeitlich begrenzte Free-Fenster der
   ChatGPT-Desktop-App. Nach jeder Änderung die Repo-Gates laufen lassen
   (`npm run build`, `npm run hygiene:check`, `npm run tags:check`).

## 6. Sicherheit (Pflicht)

- **Supply-Chain:** Niemals `pip install agent-reach` aus PyPI (das ist ein
  namensgleiches Fremdprojekt!) – nur die gepinnte GitHub-URL aus
  `requirements-agent-reach.txt`.
- **Sandbox:** Mit `-s workspace-write` arbeiten, nicht mit
  `--dangerously-bypass-approvals-and-sandbox`.
- **Keine Secrets** ins Repo, keine API-Keys in `config.toml` des Repos.
- **Redaktions-Statut:** Lokale Modelle halluzinieren stärker als
  GPT-6 – jede Fakten-/Zahlenänderung in Artikeln geht durch die menschliche
  Prüfung (YMYL: Geld-Themen!). Recherche-Briefs bleiben Signale.

## 7. Diagnose & Fehlerbehebung

| Meldung / Symptom | Ursache | Behebung |
|---|---|---|
| `Error: OSS setup failed: No running Ollama server detected. Start it with: \`ollama serve\`` *(verifizierte Originalmeldung)* | Ollama-Server läuft nicht | `ollama serve` starten (bzw. Dienst) |
| Gate: „kein lokaler Modell-Server erreichbar" | Port 11434/1234 tot | Server starten; nur localhost nötig |
| Gate: „kein Modell" | Modell nicht gezogen | `ollama pull gpt-oss:20b` |
| Antworten brechen ab / „context" Fehler | Kontextfenster zu klein | `num_ctx`/`OLLAMA_CONTEXT_LENGTH` auf ≥ 65536 stellen |
| Codex will Login/Anmeldung | Modus ohne `--oss` gestartet | `codex --oss` nutzen – für lokal ist **kein** Konto nötig |
| Alles wirkt instabil | zu wenig RAM | kleineres Modell oder Free-Fenster nutzen |

Tiefendiagnose: `codex doctor --json` (prüft Installation, Config, Netz,
Runtime) · Gate mit Details: `python3 scripts/codex_oss_gate.py --json` ·
Offline-Selbsttest der Gate-Logik: `python3 scripts/codex_oss_gate.py --selftest`.

## 8. Grenzen ehrlich

Das lokale Modell ersetzt GPT-6 Luna **nicht** in der Qualität – es ist der
kostenlose Werkstattwagen, kein Sportwagen. Die sinnvolle Arbeitsteilung:
Routine (Tests, Formatierung, kleine Fehler, Kommentare) läuft dauerhaft
gratis über `--oss`; für die heiklen, komplexen Fälle bleibt das Free-Fenster
der Desktop-App (plus evtl. „Codex for Open Source" bewerben, solange das
Blog-Repo als aktives Open-Source-Projekt gepflegt wird).
