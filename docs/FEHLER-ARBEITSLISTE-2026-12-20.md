# FEHLER-ARBEITSLISTE 2026-12-20 – Blog-Gesamtprüfung

> Aufnahme von Build, Gates, Tests und GitHub-Vorgängen am 20.12.2026
> (Branch `arena/5c3a003f`, Basis `main@b74cba0`). Zum Fortschreiben gedacht –
> Erledigtes abhaken, Neue anhängen. Codex-tauglich: jeder Abschnitt nennt
> Befund, Quelle und nächsten Schritt.

## 1. Geprüft und grün (Stand 20.12.2026)

| Prüfung | Ergebnis |
|---|---|
| Build (`npm run build`, Hugo 0.168.0 + Suchindex) | ✅ 429 Seiten · 124 indexierbar · 124 im Index |
| `npm run index:hygiene` (H1/H8/H9 …) | ✅ „Crawl-Fläche sauber" · 124 Sitemap-Einträge |
| `npm run tags:check` · `weiterleitungen:check` · `url_wache` · `automationen` | ✅ alle grün |
| `npm run hygiene:check` (Report- + Root-Hygiene) | ✅ grün |
| Tests: suche_pagefind · affiliate (2) · weiterleitungen+konsolidierung · suchindex-Selbsttest | ✅ OK |

**Heute behoben:**
- `report_hygiene.py`: Dauerheilungs-Defekt (Zielpfad-Duplikate heilten nie) –
  jetzt: identische Doppelkopie bereinigen, abweichenden Inhalt laut melden.
- Verwaister Root-Rest `ENTSCHEIDUNG-ARENA-1536-…-2026-12-14.md` (überholter
  Pre-Merge-Entwurf) entfernt – neuer Stand in `docs/archiv/`.
- Codex-OSS-Setup (kostenlose Lokalnutzung): `docs/ANLEITUNG-CODEX-OSS.md`,
  `scripts/codex_oss_gate.py`, `AGENTS.md`.

**Beobachtet, nicht reproduzierbar:** Einmaliger H1-Fehlalarm „Startseite
fehlt in der Sitemap" gegen einen Build-Zwischenstand. Nach frischem Build
sind beide Einstiege (`npm run index:hygiene`, Gate direkt) grün. Bei
Wiederkehr: zuerst `npm run build && npm run index:hygiene` gegen frisches
`public/` prüfen, dann erst am Template suchen.

## 2. Offene Vorgänge (priorisiert)

### P1 – Produktion & Auslieferung (Content-Engine stockt)

| Issue | Befund | Nächster Schritt |
|---|---|---|
| [#1537](https://github.com/frank-hartung/franksfinanzcheck-blog/issues/1537) + [#1536](https://github.com/frank-hartung/franksfinanzcheck-blog/issues/1536) | Produktions-Wache P1: 0 von 2 Artikeln je Publikationstag; Engine-Lauf ganz ausgefallen (19.12.); 12 Artikel von Gates gehalten (u. a. faktenfrische: „15 %-Pauschalregel ohne Quellen/Modellkennzeichnung") | Runbook in #1537: Actions → Content-Engine v2 → Phase 1; gehaltene Artikel korrigieren (Quellen + KI-Kennzeichnung nachtragen), Re-Queue füllen |
| [#1279](https://github.com/frank-hartung/franksfinanzcheck-blog/issues/1279) | P1: Öffentliche Auslieferung unter Mindestziel (0/2 LIVE) | Kadenz-Endkontrolle/Re-Queue wie in #1537; danach schließt sich der Vorgang von selbst |
| [#1554](https://github.com/frank-hartung/franksfinanzcheck-blog/issues/1554) | Schaltwerk: Mastodon sendet seit ~59 h nicht; Sofortheilung ohne Beitrag | Schaltwerk-Diagnose ([`ANLEITUNG-SCHALTWERK.md`](ANLEITUNG-SCHALTWERK.md)): letzte Runs + Kanal-Log prüfen, Plattform-Token verifizieren |

### P2 – Recht & Fristen (beide überfällig!)

| Issue | Befund | Nächster Schritt |
|---|---|---|
| [#1233](https://github.com/frank-hartung/franksfinanzcheck-blog/issues/1233) | Frist CHECK24/Tarifcheck-Partnerbedingungen war **29.11.2026** fällig: Werbekennzeichnung (§ 5a UWG, § 18 Abs. 3 MStV) | Programmbedingungen beider Partner sichten; Kennzeichnung auf Impressum, Über-Seite und Artikeln prüfen (Affiliate-Integrity-Wache begleitet) |
| [#1028](https://github.com/frank-hartung/franksfinanzcheck-blog/issues/1028) | Frist KI-VO maschinenlesbare KI-Kennzeichnung war **02.12.2026** fällig; Schutzänderung nur lokal vorbereitet | Achtung: Issue selbst warnt vor „Abschluss ohne Nachweis" – Integration + echte Nachweise + Betreiberfreigabe beschaffen, dann fortführen |

### P3 – Workflow-Betrieb (offene WF-Vorgänge)

Jeder Vorgang ist ein fehlgeschlagener Workflow-Lauf („rot bleibt rot"):
Log des rot markierten Schritts öffnen → Ursache → heilen. Zuordnung über
`python3 scripts/alert_issue_identity.py --tabelle`.

| Issue | Vorgang | Workflow | Bekannter Rat |
|---|---|---|---|
| #1622 | WF-1FBD | KI-Provenienz-Wache | Häufig: API-Key abgelaufen (GROQ/GEMINI) → Secrets prüfen |
| #1519 | WF-E813 | Sicherheits-Wache | Log des fehlgeschlagenen Schritts |
| #1606 | WF-A535 | Content-Engine v2 | eng mit P1 verknüpft |
| #1230 | WF-D4E0 | Content-Reserve (täglicher Vorrat) | Reserve-/Gate-Zustand prüfen |
| #1619 | WF-8F6F | Inhaltsqualität (Allgemein) | Befund im Issue |
| #1397 | WF-1F8C | Inhaltsqualität (Allgemein) | Befund im Issue |
| #1572 | WF-D0C9 | Lesbarkeit & Gestaltung | Befund im Issue |
| #1399 | WF-6BCB | Wöchentlicher Live-SEO-Crawl | s. u. P4 |
| #1389 | WF-3CAD | Technik (Allgemein) | hängt teils an #1515 |
| #1350 | WF-AFEB | Technik (Allgemein) | Befund im Issue |
| #1152 | WF-0032 | Technik (Allgemein) | Befund im Issue |
| #1280 | WF-7C1F | Veröffentlichung | Befund im Issue |

### P4 – Plattformseitig / nicht direkt behebbar

- **[#1515](https://github.com/frank-hartung/franksfinanzcheck-blog/issues/1515) Cron-Lieferung:** GitHub liefert Scheduled-Runs verspätet bis gar nicht
  (~30+ Cron-Workflows, Queue-Überlauf). Repo-Code kann das nicht lösen.
  Mitigation: Cron-Bündelung prüfen, kritische Prüfungen aus Push-/PR-Events
  statt aus Crons ableiten; Nachteil #1389 (Fehltag-Diagnose gegen Zufallstakt).
- **#1399 Live-SEO-Crawl:** Der wöchentliche Crawl der **Live-Site** scheitert
  seit 29.11. wiederkehrend im Schritt „Öffentliche Blog-Site crawlen" –
  Repo-Grundlagen (Build/Gates) sind grün, Verdacht: Live-Site-Blockade,
  Timeout oder echte SEO-Regression der ausgelieferten Site. Das Lauf-Log ist
  nur über die GitHub-Web-Oberfläche zugänglich (Actions → Run → Schritt).

### Nicht dieser Branch (andere Sessions, separat betreut)

- E2E-Tests (Playwright) + Publication-Reliability auf `arena/f32c9747…`
  (PR „Deploy bei zurückgehaltenen Ratgebern ermöglichen").
- „Vorgangs-Abschluss" (startup_failure) auf `arena/17c85e42…`.

## 3. Start mit Codex (Kickoff)

Voraussetzung einmalig: [`ANLEITUNG-CODEX-OSS.md`](ANLEITUNG-CODEX-OSS.md)
(Codex-CLI + Ollama + `gpt-oss:20b`), dann prüfen:

```bash
python3 scripts/codex_oss_gate.py     # muss „EINSATZBEREIT“ zeigen
```

**Session starten** (im Repo-Root):

```bash
ollama serve &          # falls nicht schon als Dienst aktiv
codex --oss -s workspace-write -a on-request
```

**Kickoff-Prompt** (in die Session einfügen – eine Aufgabe pro Session,
das lokale Modell arbeitet bei kleinen, klar geschnittenen Aufgaben am besten):

```text
Lies AGENTS.md und CLAUDE.md und halte dich an alle Regeln (Sicherheit,
Konventionen, Redaktions-Statut, keine Faktenänderungen an Artikeln ohne
meine ausdrückliche Freigabe).

Arbeite anschließend GENAU EINEN Vorgang aus
docs/FEHLER-ARBEITSLISTE-2026-12-20.md ab – als Beispiel: P3, Issue #1519
(WF-E813, Sicherheits-Wache). Nutze `gh run view --log-failed` und
`gh api` für die Lauf-Logs, analysiere die Ursache im Repository und führe
die kleinste heilende Änderung aus.

Danach: `npm run build`, `npm run index:hygiene`, `npm run hygiene:check`
ausführen und Ergebnis + `git diff --stat` zusammenfassen.
```

Ersetze die Beispielzeile durch den Vorgang, den du als Nächstes willst.
Für einzelne Aufgaben ohne interaktive Session geht es auch einmalig:

```bash
codex exec --oss --local-provider ollama "<derselbe Auftrag>"
```

**Aufgabenverteilung:** P3 (Workflow-Vorgänge) und reine Repo-Arbeit passen
ins Gratis-Modell. P1-Korrektur der gehaltenen Artikel ist YMYL-Inhalt
(Fakten, Quellen, Kennzeichnung) – entweder im Free-Fenster der
Desktop-App mit größerem Modell oder mit deiner eigenen redaktionellen
Prüfung. Secrets (GROQ/GEMINI) sind Betreiberarbeit.

## 4. Werkzeugkasten

- **Codex kostenlos lokal (ohne Limit):** [`ANLEITUNG-CODEX-OSS.md`](ANLEITUNG-CODEX-OSS.md) ·
  Bereitschaft: `python3 scripts/codex_oss_gate.py`
- **Recherche (0 €):** [`ANLEITUNG-AGENT-REACH.md`](ANLEITUNG-AGENT-REACH.md)
- **Repo-Regeln für KI-Agenten:** [`../AGENTS.md`](../AGENTS.md) → [`../CLAUDE.md`](../CLAUDE.md)
