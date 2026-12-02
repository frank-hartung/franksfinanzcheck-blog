# Archiv – Vorgangsberichte (Endstation)

Hier liegen die abgeschlossenen Projekt- und Vorgangsberichte des Blogs.
Sie sind **Nachschlagewerk, nicht Betriebsmittel**: kein Workflow schreibt
sie, kein Skript liest sie, keine Seite verlinkt sie. Sie sind der Grund,
warum der Root des Repos wieder lesbar ist.

## Was hier liegt und warum

Bis zum 02.12.2026 lagen **273 Berichte** direkt im Wurzelverzeichnis:
`WARTUNG-BACKUP-WF-9E5A-HIGHEND-2026-11-02.md`, `BOT-WATCHDOG-740-…`,
`FAKTENFRISCHE-996-…`, `YMYL-PRUEFQUEUE-826-…` und so weiter – je Vorgangslauf
ein Abschlussbericht mit Datum, häufig in mehreren Fassungen desselben Tages.
Diese Dateien:

- wurden von **nichts** gelesen (kein Skript, kein Workflow, keine Doku),
- verwiesen **aufeinander** und hielten sich so gegenseitig am Leben,
- ließen den Root auf 309 Markdown-Dateien anwachsen – **37 lebende Dokumente**
sind geblieben, 273 Vorgangsberichte liegen jetzt hier.

Die Dateien wurden **verschoben, nicht gelöscht** – der Inhalt (Belege,
Entscheidungsgrundlagen, Vorgangsnummern) bleibt vollständig erhalten und ist
über die Git-Historie und diesen Ordner jederzeit auffindbar.

## Regel: hier wird nichts mehr abgelegt, was lebt

Ein Dokument, das im Betrieb gebraucht wird, gehört **nicht** hierher:

| Was | Wohin |
| --- | --- |
| Anleitung, Runbook, Regelwerk | `docs/ANLEITUNG-*.md`, `docs/*-RUNBOOK.md` |
| Lebendes Dashboard (wird von CI geschrieben) | Root: `RELEASE-SCORECARD.md`, `BEFUND-AKTE.md`, `PRODUKTIONS-STATUS.md`, `COCKPIT.md`, `AUTHORITY-RADAR.md`, `KENNZAHLEN-RADAR.md`, `AFFILIATE-*-REPORT.md`, `PINTEREST-REPORT.md`, `RECHT-UPDATE-REPORT.md`, `RELEASE-BESTAND-HEILUNG.md`, `SUCHRADAR-RADAR.md` |
| Produkt-/Marken-Grundlage | `PRODUCT.md`, `DESIGN.md`, `SECURITY.md`, `CLAUDE.md`, `README.md` |
| Abgeschlossener Vorgangsbericht | **dieses Archiv** |
| Lauf-Protokoll, Build-Log, Messdump | nirgends (CI schreibt nach `/tmp` oder in GitHub-Artefakte) |

## Wie der Root sauber bleibt

Drei Wachen, alle mit Selbsttest, laufen täglich im Lauf
`Blog-Gesundheits-Check` (`blog-health-daily.yml`):

1. `scripts/report_hygiene.py` – `*-REPORT.md`, `*-STATUS.md` und
   **datierte Vorgangsberichte** im Root sind ein Fehler. `--apply` räumt auf.
   Referenzgeber sind nur noch lebende Doku und Code – nicht andere Berichte.
2. `scripts/root_hygiene_wache.py` – fängt Lauf-Artefakte (`*.log`, `*.tmp`, …)
   im Index und `TEST:`-Vermerke in Produktions-Crons.
3. `.gitignore` – deckt Lauf-Artefakte ab, damit sie gar nicht erst entstehen.

Wer einen Vorgangsbericht schreibt, legt ihn **direkt hier** ab. Ein Bericht im
Root ist ab dem Aufräumtag ein Befund, kein Beitrag.

## Offene Betriebsbefunde (Stand 02.12.2026, nicht aus der Aufräumung)

Beim Aufräumen mitgemessen – bewusst hier notiert statt still gelassen:

1. **Zwei Posts vom 02.12.2026 ohne redaktionellen Inlink**
   (`…gas-preisgarantie-lohnt-sich-der-schutz-fuer-2026-jetzt`,
   `…notgroschen-anlegen-so-parkst-du-dein-geld-2026-klug`).
   Folge: `YMYL-Siegelwache` und der ReDoS-Vertrag (`test_gsc_abdeckung`,
   `BestandOhneInseln`) sind rot – schon auf `main`, unabhängig von diesem
   PR. Heilung: `python3 scripts/gsc_abdeckung.py --verlinkung --heilen`
   oder redaktionell entscheiden.
2. **Playwright-Suite:** scheitert an `metadaten_wache.py` →
   `FEHLER: pillow nicht installiert`. Lokal nachweisbar; in der CI ist die
   Ursache noch offen (die Wache lädt Pillow in ihrem eigenen Ablauf nach).
