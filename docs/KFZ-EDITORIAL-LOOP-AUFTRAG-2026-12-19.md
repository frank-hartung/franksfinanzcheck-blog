# Arbeitsanweisung: KFZ-Editorial-Loop (Betreiberfreigabe19.12.2026)

Stand: 19.12.2026 · Auftraggeber: **Frank Hartung** („Go" im Arena-Dialog am19.12.2026) ·
Status: **Loop freigegeben, Ausführung offen**

Dieser Auftrag dokumentiert die Betreiberentscheidung, den versiegelten KFZ-Artikel in einen
Editorial-Loop zu nehmen, und liefert Messziel, Prüfbefehle und den Neuversiegelungsweg.
Er ist die Voraussetzung für die Korrektur der P0-a-Zeile in
`docs/FREIGABE-EMPFEHLUNG-2026-12-17.md` („wird freigabe-reif gilt nur nach
Frank-Editorial-Loop + Neusiegelung").

## 1. Gegenstand und Siegellage

| Feld | Wert |
|---|---|
| Slug | `2026-08-26-kfz-versicherung-vergleich-bis-zu-800-euro-sparen` |
| Risikoklasse | **hoch** (Versicherungen) – Gate fail-closed |
| Siegel | `inhalt_sha256: 35ed98507a06bda8…` (Frontmatter-Freigabeblock) |
| Fachfreigabe | Vollständige Fassung `8b1594a`, Frank Hartung, **19.11.2026** |
| Prüfdatum / Wiedervorlage | 2026-11-21 / **2027-01-05** (unverändert) |
| Letzte Neuversiegelung | 21.11.2026 (M1-Titelheilung, `aenderungsgrund` im Block) |
| Gate-Ausgangszustand (19.12.) | `1 freigegeben · 0 blockiert` (rc=0) |

**Warnung E17:** Jede Änderung an Text, Kurzantwort, Prüfprotokoll oder Quellen entwertet
das Siegel automatisch – das Gate meldet danach `blockiert` (fail-closed, korrekt).
Erst die Neuversiegelung (Schritt 3) stellt den Zustand wieder her.

## 2. Messstand (read-only, 19.12.2026) und Ziel

| Messung | Ist | Ziel (P0-a) |
|---|---|---|
| Flesch-Reading-Ease | **51,5** ❌ | ≥ 62 (Regelwerk R6) |
| Lesbarkeits-Score | **75** ❌ | ≥ 80 |
| Länge | **6.850 Zeichen / 861 Wörter** ❌ (zu-kurz) | ≥ 10.000 Zeichen (Optimum 12.000–18.000) |

Blocker-Klasse: **T1 (Länge) + T5 (Lesbarkeit)** – kein F4, keine Fachbefunde, die den
Textinhalt betreffen.

## 3. Schritt 2 – Ausführung (Redaktion/Agentur)

**Ziel:** Artikel auf ≥ 10.000 Zeichen erweitern (Optimum 12–18k) und auf Flesch ≥ 62
polieren, ohne die Aussagebasis zu verändern.

**Erlaubt:**
- Sätze kürzen/zerlegen, Absätze strukturieren, Übergänge, Aufzählungen, Tabellen,
  Zwischenüberschriften (R6-konform), verständlichere Formulierungen.
- Neue Absätze ausschließlich mit Inhalten aus dem **bestehenden Quellen- und
  Zahlenprotokoll** des Freigabeblocks (belegte Kfz-Themen: Vertragsende, Kündigungsfrist,
  Versicherungsbeginn, Selbstbeteiligung, Schadenfreiheitsklasse, Vergleich bei gleicher
  Fahrleistung).

**Verboten:**
- Zahlen, Aussagen, Rechenwege oder Quellen ändern oder neue unbelegte Behauptungen
  ergänzen (die Fachfreigabe vom 19.11. deckt nur das unveränderte Zahlenprotokoll).
- Prüfer, Prüfdaten oder Unterschriften erfinden oder eintragen.
- `date`/`lastmod`/`draft`/`reserve_published` anfassen, um etwas zu simulieren.
- Andere Artikel, Ledger-Entscheidungen oder Siegel berühren.
- Veröffentlichen – erst nach Schritt 3 + 4.

**Prüfbefehle (Nachweis nach der Änderung):**
```bash
python3 scripts/readability_check.py          # KFZ-Zeile: Flesch ≥ 62, Score ≥ 80
python3 scripts/check_length.py               # KFZ ≥ 10.000 Zeichen, kein „zu-kurz"
python3 scripts/editorial_review_gate.py \
  --file "content/posts/2026-08-26-kfz-versicherung-vergleich-bis-zu-800-euro-sparen/index.md"
# -> erwartet: „blockiert" (Hash-Bruch = Siegel greift korrekt); vor Schritt 3 NICHT grün zu reden
python3 scripts/check_uniqueness.py           # keine neuen Textüberlappungen
```

## 4. Schritt 3 – Neuversiegelung

Voraussetzung: Schritt 2 vollständig, Prüfbefehle oben grün (bis auf den erwarteten
Hash-Bruch), Zahlenprotokoll unverändert.

```bash
python3 scripts/editorial_review_gate.py --seal \
  --file "content/posts/2026-08-26-kfz-versicherung-vergleich-bis-zu-800-euro-sparen/index.md"
```

- `--seal` setzt **ausschließlich `inhalt_sha256`** im vorhandenen Freigabeblock,
  erfindet weder Prüfer noch Ergebnis und schreibt den Audit-Eintrag nach
  `data/editorial_review_history.jsonl`.
- Im `aenderungsgrund`-Feld den Loop dokumentieren (Datum, Messziel erreicht,
  „Aussagen/Zahlen/Quellen unverändert – Fachfreigabe 19.11. bleibt gültig").
- Prüfdatum 2026-11-21 und Wiedervorlage 2027-01-05 bleiben stehen (M1-Präzedenz:
  Metadaten-/Handwerk ohne neue Fachprüfung).
- Danach: Gate muss wieder `1 freigegeben · 0 blockiert` (rc=0) melden.

## 5. Schritt 4 – Scorecard-Wiederholung und Abschluss

```bash
hugo --destination public --cleanDestinationDir
python3 scripts/release_scorecard.py --live --streng
```

- KFZ muss in der Live-Scorecard als **freigabe-reif** erscheinen.
- P0-a-Zeile der Freigabe-Empfehlung korrigieren („nach Loop + Neusiegelung" → erledigt).
- Danach Standard-Batterie: `faktenfrische_befund_akte.py --check`,
  `faktenfrische_befund_ledger.py --wache` (kein F4 erwartet – Nachweis).
- Scorecard- und Gate-Commits laufen über den normalen Content-Bot-Weg (kein Hand-Commit
  von Live-Ständen).

## 6. Abnahme-Checkliste (Betreiber)

- [ ] Länge ≥ 10.000 Zeichen, Flesch ≥ 62, Score ≥ 80
- [ ] Zahlenprotokoll byte-identisch zum Freigabeblock (keine neuen Zahlen)
- [ ] Gate nach `--seal` wieder `freigegeben` (rc=0), Audit-Eintrag vorhanden
- [ ] Scorecard: KFZ freigabe-reif
- [ ] P0-a-Zeile in der Freigabe-Empfehlung aktualisiert
- [ ] Ledger-Wache und Akte-Check grün

---
*Herkunft der Freigabe: „Go" von Frank Hartung im Arena-Dialog am19.12.2026
(Betreiberentscheidung KFZ-Editorial-Loop, Fortsetzung der Operator-Liste aus
`docs/FREIGABE-EMPFEHLUNG-2026-12-17.md` § Restliste).*
