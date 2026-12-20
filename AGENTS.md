# AGENTS.md – Kurzleitfaden für KI-Agenten (Codex & Co.)

**FranksFinanzcheck** ist das unabhängige Fixkosten-Cockpit für deutsche
Haushalte: Hugo-Blog mit Ratgebern, acht Offline-Rechnern und lokalem
Fixkosten-Cockpit – ausgeliefert über Cloudflare. Mehr im
[README](README.md).

## Pflichtlektüre

[`CLAUDE.md`](CLAUDE.md) ist die **verbindliche Regelsammlung** für alle
KI-Agenten in diesem Repository – Sicherheitsregeln (Abschnitt „Sicherheits­
regeln für Agenten"), UI-/Design-Vorgaben, Fremdmessungsverbot, harte
Dauervorgaben und Konventionen gelten auch für Codex. Vor jeder Arbeit lesen.

## Wichtigste Kommandos

| Zweck | Befehl |
|---|---|
| Blog bauen (inkl. Suchindex) | `npm run build` |
| Gates: Root-/Report-Hygiene | `npm run hygiene:check` |
| Gates: Tags & Indexierung | `npm run tags:check` · `npm run index:hygiene` |
| Gates: Weiterleitungen/URLs | `npm run weiterleitungen:check` |
| Codex-OSS-Setup prüfen (lokal) | `python3 scripts/codex_oss_gate.py` |
| Recherche-Gate prüfen | `python3 scripts/agent_reach_gate.py` |
| Unit-Tests | `python3 -m unittest scripts.tests.<modul>` |

Hugo lokal bauen: [`docs/ANLEITUNG-HUGO-BUILD.md`](docs/ANLEITUNG-HUGO-BUILD.md).

## Recherche: Agent Reach (0 €)

Internet-Recherche läuft ausschließlich über Agent Reach (read-only) –
Skill: [`claude/skills/agent-reach/SKILL.md`](.claude/skills/agent-reach/SKILL.md),
Anleitung: [`docs/ANLEITUNG-AGENT-REACH.md`](docs/ANLEITUNG-AGENT-REACH.md).

> ⚠️ **Supply-Chain-Regel:** Niemals `pip install agent-reach` aus PyPI – das
> ist ein namensgleiches Fremdprojekt. Installation nur über die gepinnte
> GitHub-URL in `requirements-agent-reach.txt`.

## Redaktions-Regeln (KI-Redaktions-Statut)

- Recherche-Briefs (`data/research/`) sind **Signale, keine Fakten** –
  keine Übernahme in Artikel ohne menschliche Prüfung.
- YMYL: Geld-Themen brauchen Quellenangaben und Modellkennzeichnung
  (`docs/ANLEITUNG-REDAKTIONELLE-YMYL-PRUEFUNG.md`).
- Keine Fremdmessung (keine externen Tracker/Schriften) – siehe CLAUDE.md.

## Lokales Codex-Setup (kostenlos, ohne Limit)

Für die Arbeit am Repo ohne OpenAI-Konto: OSS-Modus mit lokalem Modell –
Anleitung [`docs/ANLEITUNG-CODEX-OSS.md`](docs/ANLEITUNG-CODEX-OSS.md),
Bereitschaftsprüfung `python3 scripts/codex_oss_gate.py`.

## Doku-Konventionen

- Betriebsanleitungen: `docs/ANLEITUNG-*.md` · historische Berichte:
  `docs/archiv/` · **keine** neuen `*-REPORT.md`/`*-STATUS.md` oder datierten
  Berichte im Repo-Root ablegen (dafür gibt es `report_hygiene.py` und
  `root_hygiene_wache.py`).
- Markdown-Links auf `.md`-Dateien müssen existieren (W4 der Root-Hygiene).
