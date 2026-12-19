# Freigabeprüfung & Entscheidungsempfehlung – Frank Hartung

**Prüfdatum:** 17.12.2026
**Prüfgegenstand:** FranksFinanzcheck – Live-Bestand (92 Artikel), offene F4-Fachbefunde, Release-Freigabe
**Prüfmodus:** lokaler Build-, Gate- und Bestandslauf im Arbeitsbaum (Hugo 0.168.0, `release_scorecard.py --live --streng`, F4-Autopilot-Trockenlauf, Sitecheck, Lesbarkeits-Gate); **keine** Live-Abnahme des deployten Servers
**Empfehlung:** **GESAMTFREIGABE: NO-GO** – mit klarem Staffelpfad zum GO (Abschnitt 5)
**Freigabe-Hilfe:** vorbefüllte Entscheidungsvorlage für den Betreiber in Abschnitt 6
**Stand:** Nachtrag 1 (P0-a-Ausführung durch die Agentur) in Abschnitt 7 – Live-Scorecard zwischenzeitlich **44 von 92 freigabe-reif, 42 blockiert**; die Messzahlen der Abschnitte 1–3 gelten bis zum Nachtrag weiterhin als Ausgangsstand. **Nachtrag 2 (19.12.2026): KFZ-Editorial-Loop ausgeführt** – P0-a-Zeile für `2026-08-26-kfz-versicherung-…` auf **erledigt** gesetzt (Flesch 62,0 · Score 100 · 12.408 Zeichen · Neuversiegelung `e12915b6` · Scorecard **freigabe-reif**); Details in Abschnitt 7.

> Diese Vorlage ist eine fachliche und technische Entscheidungshilfe, keine Rechtsberatung und keine Betreibererklärung. Sie enthält keine Freigabe im Namen von Frank Hartung. Die Unterschrift am Ende darf nur Frank nach Prüfung der bezeichneten Fassung leisten.

---

## 1. Kurzentscheid – die Empfehlung in fünf Sätzen

1. **Kein Gesamt-GO heute.** Die frische Vollbestandsmessung weist **44 von 92 Live-Artikeln als blockiert** aus (42 freigabe-reif, 6 mit Warnung, 0 Werkzeugfehler). **429 F4-Fachbefunde** sind offen, davon **114 auf 40 Live-Seiten** – alle 114 sitzen auf blockierten Artikeln (40 der 44), kein freigabe-reifer Artikel trägt einen offenen Fachbefund. Rechtliche Restpunkte (KI-VO-Nachweise, Partnerbedingungen) sind nicht abgeschlossen.
2. **Kein Grund für Panikmaßnahmen.** Build (134 Seiten) und Sitecheck (0 harte Funde, 0 Hinweise) sind grün, die Scorecard misst ohne Werkzeugfehler. Die Scorecard ist eine Release-Entscheidung, **kein Rückschaltbefehl**: blockierte Live-Seiten bleiben online; ein Offline- oder Pauschal-`noindex`-Eingriff wäre angesichts dieser Messung unverhältnismäßig und wurde nicht veranlasst.
3. **Der Rückbau läuft und ist messbar – nicht eingefroren.** Seit dem 06.12. sind **347 Entscheidungen** im F4-Ledger eingetragen (Ø ~28/Tag, zuletzt 47 am 16.12.). Der releasekritische Live-Rückstand sank **235 (06.12.) → 123 (14.12.) → 114 (heute)**; die Scorecard stieg von 29–31 freigabereif (05.12.) auf **42** (heute).
4. **Der Engpass ist nicht „die 425/429 Befunde“, sondern eine überschaubare Liste:** 114 Live-Befunde auf 40 Artikeln, 12 Artikel mit Nicht-F4-Blockern (Lesbarkeit, Duplikate, Faktenalter) und die rechtlichen Nachweise. Die übrigen ~315 Befunde liegen auf Entwürfen und Nicht-Live-Seiten und blockieren den Live-Bestand nicht.
5. **Empfohlene Entscheidung: Staffelpfad A–D** (Abschnitt 5) – Teilbestand bestätigen, Nicht-F4-Paket diese Woche schließen, KI-Autopilot weiterlaufen lassen, Gesamt-GO erst nach grüner Voll-Scorecard und vollständigen Nachweisen. **Harte Betreiberfrist: Partnerbedingungen CHECK24/Tarifcheck bis 29.12.2026.**

---

## 2. Prüfbelege 17.12.2026 (gemessen, nicht behauptet)

| Prüfpunkt | Ergebnis am 17.12.2026 | Einordnung |
|---|---|---|
| Hugo-Build | 134 Seiten gebaut (`hugo --destination public`) | ✅ bestanden |
| Sitecheck | **0 harte Funde, 0 Hinweise** (736 Bilder, 181 Tabellen geprüft) | ✅ bestanden; prüft nicht die fachliche Richtigkeit jedes Artikels |
| Release-Scorecard-Selbsttest | bestanden (SSOT-Form, Publish-Gate-Deckung, Siegel-Bindung, Exit-Vertrag) | ✅ bestanden |
| Live-Scorecard (`--live --streng`, nach Build) | **42 freigabe-reif, 44 blockiert, 6 Warnung, 0 Werkzeugfehler**, Exit 1 | **Gesamtbestand nicht freigegeben** |
| Gesamt-Dimensionen | Technik ❌ · Quellen ⚠️ · Faktenalter ❌ · Affiliate ✅ · Redundanz ❌ · YMYL ✅ · Freigabe ➖ · Revision ❌ | Faktenalter ist die Hauptursache (41 Artikel) |
| Blockierende Checks (je Artikel) | F4-Fachbefund 40 · F1-Faktenfrische 4 · T5-Lesbarkeit 4 · RD1-Duplikate 2 · T6-Textverständnis 2 · RD2-Einzigartigkeit 2 · T1-Länge 1 | 33 Artikel **nur** Faktenalter, 11 mit kombinierten Blockern |
| Lesbarkeits-Bestands-Gate | **❌** – 4 Live-Artikel unter Floor 60: KFZ 51,5 · Grundversorgung 56,4 · Gasabschlag 59,5 · Gasrechnung 59,8 | handwerkliche Politur nötig |
| F4-Bestandsakte | **429 offen** auf 99 Seiten · davon **114 auf 40 Live-Seiten** · ältester 48 Tage · über 14-Tage-Frist: 180 · in Eskalation: 140 | Quelle: `BEFUND-AKTE.md`, Stand 17.12. 12:03 UTC |
| F4-Trockenlauf (lokal, `f4_autopilot.py`) | **429 offen → 405 geprüft → 0 deterministisch schließbar**, 0 KI-Aufrufe (Sandbox ohne `GROQ_API_KEY`/`GEMINI_API_KEY`); die 24 übrigen sitzen auf 5 Pillar-Seiten außerhalb des Loops (s. 4.2) | Schließung passiert in CI, nicht lokal – siehe 4.2 |
| F4-Entscheidungen im Ledger | **347 seit dem 06.12.2026** (52 am 07.12., 76 am 08.12., 47 am 16.12., 27 am 17.12. laufend) | der Abfluss arbeitet tatsächlich |
| Tageslauf „Faktenfrische (Bestand)“ | täglich 04:40 UTC; Autopilot-Schritt ✅, Gesamtlauf **Exit 4** („KI-Fachprüfung unvollständig“) in **9 der letzten 10 planmäßigen Läufe** (13 von 15 Läufen gesamt; letzter Lauf 50039609264) | fail-closed und ehrlich, aber rot – Ursache klären (P1) |
| F1-Faktenfrische-Kapazität | 173 Seiten · fällig 19 / überfällig 11 · Bedarf 4,1/Tag vs. Angebot 19/Tag · **Deckung 458 %** | Kapazität kein Problem; rote F1 sind echte Inhaltsbefunde |
| KI-VO-Nachweise | Anbieter-Markierungsauskünfte nicht versendet · Live-Abnahme fehlt · `docs/ki-vo-abschluss/abschluss.json` **existiert nicht** · Betreibererklärung ununterschrieben · Anbieter-PR #1591 offen | ❌ offen (Frist 02.12.2026 für Anbieter-Bestand verstrichen; Betreiberpflicht ohne Übergangsfrist) |
| Partnerbedingungen | CHECK24-/Tarifcheck-Portalprüfung (Login) offen, Frist **29.12.2026** | ❌ offen, Betreiber-Aufgabe |
| Pilotartikel `2026-08-10-sicher-heizen-…` | **freigabe-reif** (seit 05.12. überarbeitet und angenommen) | ✅ – ersetzt aber keine Gesamtfreigabe |

**Quellen im Repository:** `RELEASE-SCORECARD.md`, `data/release_scorecard_state.json`, `data/release_scorecard_history.jsonl`, `BEFUND-AKTE.md`, `data/faktenfrische_befunde_state.json`, `data/faktenfrische_entscheidungen.yaml`, `RECHT-UPDATE-REPORT.md` (Nachtrag 01.12.2026), `docs/archiv/FREIGABE-EMPFEHLUNG-2026-12-05.md`.

---

## 3. Was sich seit der Vorlage vom 05.12.2026 geändert hat

| Größe | 05.12.2026 | 17.12.2026 | Richtung |
|---|---:|---:|---|
| Live-Artikel freigabe-reif | 29–31 | **42** | ↑ +11 |
| Live-Artikel blockiert | 59–61 | **44** | ↓ −15 bis −17 |
| Warnungen / Werkzeugfehler | 3 / 0 | 6 / 0 | – |
| Offene F4-Befunde gesamt | 393–404 | **429** | ↑ leicht (Zufluss überwiegt kurzfristig) |
| Offene F4-Befunde **live** | 235 (06.12.) | **114** | ↓ **−51 %** |
| Über der 14-Tage-Frist | 256–262 | 180 | ↓ |
| F4-Entscheidungen im Ledger (kumuliert) | – | 347 seit 06.12. | ↑ laufend |
| Sitecheck / Build | grün / grün | grün / grün | – |

**Einordnung:** Der Bestand wird nicht schneller rot, er wird langsamer grün – und zwar in der richtigen Reihenfolge: **zuerst der Live-Bestand, dann die Entwürfe.** Der Gesamtbestand (429) steigt kurzfristig, weil der tägliche Faktenfrische-Lauf laufend neue Befunde auf neuen/Geänderten Texten erhebt (allein 4 auf dem am 16.12. veröffentlichten `gaspreisgarantie-…`-Artikel); der **releasekritische** Live-Rückstand fällt dagegen konstant (Ø ~11/Tag Netto über 11 Tage, zuletzt ~3/Tag).

---

## 4. Die 429 Fachbefunde – Triaging und was das für die Entscheidung bedeutet

> Zur Zahl: Die Anfrage nennt **425** offene Befunde. Der maschinell gemessene Stand am 17.12.2026 (12:03 UTC) sind **429**. Die Queue bewegt sich täglich (05.12.: 393–404 · 06.12.: 426 · 14.12.: 343 · heute: 429); für die Entscheidung gilt der heutige Wert. 4 davon sind als `veraltet` eingestuft.

### 4.1 Aufteilung – welche Befunde für welche Entscheidung zählen

| Gruppe | Befunde | Seiten | Blockiert den Live-Bestand? | Wer bearbeitet sie? |
|---|---:|---:|---|---|
| **Live-Befunde** (auf Live-Seiten) | **114** | **40** | **Ja** – alle 114 sitzen auf 40 der 44 blockierten Artikel; 0 auf freigabe-reifen | KI-Autopilot (CI) + Redaktion bei `unklar` |
| Entwurfs-/Nicht-Live-Befunde | 315 | 59 | Nein – nur der Livegang dieser Seiten (davon 24 auf 5 Pillar-Seiten, s. 4.2) | KI-Autopilot (CI), kein Release-Blocker |
| davon: YMYL-Entwürfe `hoch` (z. B. `dein-haus-sicher-schuetzen…` 28, `privathaftpflicht…` 28) | – | – | Nein (noch nicht live) | erst menschliches Siegel, dann Livegang |

**Typen (gesamt):** 316 Lücke (fehlender Beleg) · 109 Präzision · 4 veraltet.
**Live-Typen:** 74 Lücke · 38 Präzision · 2 veraltet.
**Fristen (gesamt):** 180 älter als 14 Tage · 140 in Eskalation (21 Tage) · ältester 48 Tage.
**Fassung:** 206 Befunde wurden an einem älteren Text erhoben (Text seither geändert) – sie werden am **heutigen** Text entschieden, nicht am alten Befund abgehakt; 10 Altbestandsbefunde ohne Fassungs-Hash; 3 entfallen (Beitrag entfernt).
**Quellen-Cluster (für Sammelprüfungen):** Bundesnetzagentur Energie 75 · Verbraucherzentrale 37 · Destatis 35 · Bundesnetzagentur Telekom 31 · GDV 25 – Befunde mit derselben Quelle lassen sich im Batch prüfen.

### 4.2 Warum die Maschine heute lokal 0 schließt – und was das für Frank bedeutet

Trockenlauf `python3 scripts/f4_autopilot.py` am 17.12. (ohne KI-Schlüssel):

| Urteil der deterministischen Prüfung | Anzahl | Bedeutung |
|---|---:|---|
| „Stelle steht noch im Text“ | 227 | die beanstandete Aussage ist noch da → braucht KI-Urteil oder Redaktion |
| „braucht KI-Urteil“ (ohne Stelle/Menge) | 67 | nur eine KI-/Menschensicht kann entscheiden |
| „Stelle umformuliert, keine prüfbare Zahl“ | 37 | Übergangsfall → KI |
| „Werte noch im Text: …“ | 42 | Zahlen vorhanden → KI/Redaktion |
| „Register-Befund (Rückfallschutz)“ | 32 | automatisch nur Fortgeltung, sonst bleibt er offen |
| **geschlossen** | **0** | ohne KI-Schlüssel ist lokal nichts sicher schließbar |
| nicht bewertet (Pillar-Rest) | 24 | auf 5 Pillar-/Ratgeberseiten (`content/pillar/`: frugalismus, internet-dsl, konto-karten, strom-sparen, versicherungen) – der Autopilot-Loop geht nur `content/posts` und erreicht sie strukturell nicht (P1) |

**Konsequenz:** Der Schließort ist der CI-Tageslauf (`faktenfrische.yml`, 04:40 UTC, mit `GROQ_API_KEY`/`GEMINI_API_KEY`) – dort laufen die KI-Urteile mit dem Anti-Halluzinations-Vertrag (keine neuen Zahlen/Quellen, Minimal-Eingriffe, `KI-Autopilot` als Entscheider). **347 Entscheidungen sind dort seit dem 06.12. tatsächlich entstanden.** Die Agentur schließt selbst keine Befunde: Sie würde damit entweder einen Menschennamen simulieren (verboten, `betriebsmodell.yaml`) oder den Autopiloten umbiegen (ebenfalls verboten).

### 4.3 Was Frank selbst entscheiden muss – und was nicht

**Nicht einzeln entscheiden (läuft automatisch):**
- Die 429 F4-Befunde als Masse – das ist Auftrag des KI-Autopiloten (täglich, Live zuerst, Holds zuerst).
- F1-Faktenfrische-Takt – Kapazität 458 %, läuft.
- Kandidaten-Deploys – das Publish-Gate + die Scorecard entscheiden pro Kandidat fail-closed.

**Frank entscheidet als Betreiber (die eigentlichen Freigabe-Punkte):**
1. **Gesamt-GO / NO-GO** für den Live-Bestand (Abschnitt 6) – heute: NO-GO.
2. **Teilbestands-Erklärung** (optional): die 42 freigabereifen Artikel als geprüft-und-frei feststellen, ohne den Gesamtbestand freizugeben.
3. **KI-VO § 4**: sichtbare Footer-Zwangskennzeichnung ja/nein – Empfehlung der Akte vom 01.12.2026: **Status quo beibehalten** (redaktionell geprüfte Texte, Impressum-Hinweis + maschinenlesbare Kennzeichnung). Dokumentation in der Freigabe-Vorlage §4.
4. **Partnerbedingungen** CHECK24/Tarifcheck im Portal prüfen – Frist **29.12.2026**.
5. **Anbieter-Markierungsauskünfte** nach Vorlage `docs/KI-TRANSPARENZ-ABNAHME.md` §1 versenden, Live-Abnahme + Belegmanifest abschließen, Betreibererklärung unterschreiben – in dieser Reihenfolge, erst nach grüner Scorecard.

### 4.4 Priorisierte Arbeitsliste

**P0-a – Nicht-F4-Blocker (12 Artikel, diese Woche schließbar):**

| Live-Artikel | Blocker (ohne F4) | Schließweg | Effekt |
|---|---|---|---|
| `2026-08-26-kfz-versicherung-vergleich-…` | ~~T1 Länge · T5 Flesch 51,5~~ **erledigt** (Editorial-Loop 19.12.2026) | Loop ausgeführt + neu versiegelt: Länge 12.408 Zeichen · Flesch 62,0 · Score 100 · Siegel `e12915b6` · Gate `1 freigegeben · 0 blockiert` | **erledigt – KFZ ist freigabe-reif** (Scorecard-Live-Lauf 19.12.2026: alle 5 Checks ✅; Neuversiegelung wie angekündigt nach Loop) |
| `2026-09-21-grundversorgung-strom-und-gas-…` | T5 Flesch 56,4 | handwerkliche Politur | **wird freigabe-reif** |
| `2026-09-20-gasrechnung-senken-so-bereitest-…` | T5 Flesch 59,8 · RD1 Duplikat (0,87 zu heizkosten-senken) | Politur + Duplikat trennen | **wird freigabe-reif** |
| `2026-11-01-flugverspaetung-…` | F1 46 Tage (YMYL 45) · revision überfällig | Faktenfrische-Lauf + Termin neu setzen | Kandidat für freigabe-reif |
| `2026-08-18-wohngebaeudeversicherung-…` · `2026-10-30-gaspreiserhoehung-…` · `2026-11-01-energieeffiziente-…` | F1 48 Tage (+ F4 + revision) | Faktenfrische-Lauf; F4 über Autopilot | F1-Vorlauf, F4 bleibt P0-b |
| `2026-09-07-heizkosten-senken-…` · `2026-10-02-gasabschlag-…` · `2026-10-07-7-gewohnheiten-…` · `2026-10-28-oekostrom-…` · `2026-12-16-gaspreisgarantie-…` | T5/RD1/T6/RD2 zusätzlich zu F4 | Politur, Duplikat-/Phrasen-Bereinigung (`check_uniqueness.py` U1–U2, R5-Absatz) | Blocker fällt, F4 bleibt über Autopilot |

**P0-b – 114 Live-F4-Befunde auf 40 Artikeln:** Tageslauf des KI-Autopiloten (Live zuerst), Redaktion greift nur bei `unklar`/Zweifel – im Zweifel streichen (Regel 5), nie neue Zahlen erfinden. Reihenfolge nach Anhang A (nach Anzahl und Frist). Prognose bei anhaltendem Nettoabfluss von 3–11 Live-Befunden/Tag: **0 Live-F4 in rund 2–6 Wochen** – sofern der CI-Lauf seine Autopilot-Schritte weiterliefert und neue Live-Funde niedrig bleiben.

**P1 – Technik/Recht:** Exit-4-Ursache der Faktenfrische klären (9 der letzten 10 planmäßigen Läufe rot) · **24 Pillar-Befunde** (5 Ratgeberseiten) brauchen einen eigenen Schließweg – der Autopilot-Loop erreicht `content/pillar/` nicht · KI-VO-Nachweise (Anbieter-Auskünfte → Live-Abnahme → `abschluss.json` → Unterschrift) · Partnerbedingungen bis 29.12. · Anbieter-PR #1591 zu Ende bringen.

**P2 – 315 Entwurfs-/Nicht-Live-Befunde:** laufender Autopilot-Takt, kein Release-Blocker. YMYL-Entwürfe `hoch` (u. a. `dein-haus-sicher-schuetzen…`, `privathaftpflicht…`, `versicherung-update…`) brauchen vor dem Livegang ohnehin das menschliche Siegel (`redaktionelle_pruefung --seal`) – das bleibt Ausnahme und ist nicht Agentur-Aufgabe.

---

## 5. Der Staffelpfad zur Gesamtfreigabe (Empfehlung der Profi-Agentur)

| Stufe | Inhalt | Wer | Wann | Abnahmekriterium |
|---|---|---|---|---|
| **A – jetzt** | Keine Gesamtfreigabe erklären; keine Panikmaßnahmen (kein Offline, kein Pauschal-`noindex`); Teilbestand „42 freigabe-reif“ optional feststellen | Frank | sofort | Vorlage Abschnitt 6, Teil 1 |
| **B – P0 diese Woche** | Nicht-F4-Paket (P0-a): 4× T5-Lesbarkeit, T1, 2× RD1, 2× T6, 2× RD2, 4× F1-Vorlauf | Redaktion/Agentur, Faktenfrische-Lauf | bis 24.12. | Scorecard: blockiert 44 → ~40 (KFZ, Grundversorgung, Gasrechnung 09-20, ggf. Flugverspätung drehen um); `readability_check --gate-bestand` grün |
| **C – laufend** | 114 Live-F4 über den CI-KI-Autopiloten; Exit-4-Ursache beheben; Redaktion nur bei `unklar` | Autopilot (CI) + Redaktion | 2–6 Wochen | `BEFUND-AKTE.md`: live_befunde = 0 |
| **D – GO-Entscheidung** | Voll-Scorecard grün (0 blockiert, 0 Werkzeugfehler), KI-VO-Nachweise + Manifest vollständig, Partnerbedingungen bis 29.12. geprüft, Commit/Siegel festgehalten | Frank unterschreibt | nach B+C | Alle Kästchen in Abschnitt 6 abgehakt |

**Zwischenstand-Ergebnis:** Nach Stufe B ist der Bestand bereits „so grün, wie es ohne F4 geht“; Stufe C ist die einzige große Menge und sie ist bereits in Bewegung. **Ein GO vor Ende von C wäre mit der heutigen Messung unvereinbar** – ein Scorecard-Override oder eine stillschweigende Herabstufung ist ausdrücklich nicht empfohlen und hier nicht vorgenommen worden.

---

## 6. Hilfe bei der Freigabe – Entscheidungsvorlage (vorbefüllt, Stand 17.12.2026)

### Teil 1 – Feststellungen, die heute bereits tragen

- [x] Build, Sitecheck und Selbsttests bestanden (134 Seiten · 0 harte Funde · Scorecard-Selbsttest grün).
- [x] Live-Scorecard frisch und ohne Werkzeugfehler ausgeführt (42/44/6, Exit 1).
- [x] Pilotartikel `2026-08-10-sicher-heizen-…` freigabe-reif und angenommen.
- [x] F4-Akte, Ledger und Scorecard sind untereinander konsistent (114 Live-Befunde = 40 blockierte Artikel + 0 auf freigabe-reifen).
- [x] F1-Kapazität ausreichend (458 % Deckung); Autopilot-Takt dokumentiert und mit 347 Entscheidungen seit 06.12. belegt.

### Teil 2 – Offene Punkte vor einem Gesamt-GO

| # | Punkt | Status 17.12. | Nächster Schritt | Verantwortlich |
|---|---|---|---|---|
| 1 | F4-Prüfung aller Live-Artikel | 114 offen auf 40 Artikeln | CI-Autopilot (Stufe C), Redaktion bei `unklar` | Autopilot / Redaktion |
| 2 | Nicht-F4-Blocker (Lesbarkeit, Länge, Duplikate, Textverständnis, F1) | 12 Artikel betroffen | P0-a diese Woche | Redaktion / Faktenfrische |
| 3 | Voll-Scorecard ohne blockierende Findings | 44 blockiert | nach 1+2 neu ausführen (`--live --streng`) | Technik |
| 4 | KI-VO: Anbieter-Auskünfte, Live-Abnahme, `abschluss.json`, Unterschrift | alles offen; PR #1591 offen | Vorlage versenden → Abnahme → Manifest → Unterschriften | Betreiber |
| 5 | Partnerbedingungen CHECK24/Tarifcheck | offen, Frist **29.12.2026** | Portalprüfung dokumentieren | Betreiber |
| 6 | Faktenfrische-Exit-4 (unvollständige KI-Fachprüfung) | 9 der letzten 10 planmäßigen Läufe rot | Ursache im Tageslauf klären (Ticket) | Technik |
| 7 | Geprüfter Commit + Release-Siegel | Siegel lokal ohne Deploy-Commit | vor Abnahme Commit-Siegel festhalten | Technik |
| 8 | Betreiberentscheidung KI-VO § 4 (Footer) | offen | Empfehlung: Status quo; in dieser Vorlage dokumentieren | Betreiber |

### Teil 3 – Freigabeentscheidung

**Gesamtfreigabe:** ☐ GO ☑ **NO-GO** (bis Punkte 1–8 der Tabelle belegt sind)
**Teilbestands-Feststellung (optional):** ☐ „Die 42 als freigabe-reif gemessenen Artikel sind fachlich geprüft; der Gesamtbestand bleibt freigegeben-offen“ – Feststellung nur gegen den Siegelstand `data/release_scorecard_state.json` vom 17.12.2026
**Prüfstand/Commit:** vor Abnahme einzutragen; die Messung vom 17.12. erfolgte im Arbeitsbaum ohne Deploy-Commit.
**Betreiberentscheidung zur Behandlung blockierter Live-Seiten:** ☐ online belassen, nicht bewerben (Stand der Agentur: empfohlen) ☐ vorübergehend `noindex` ☐ kontrolliert zurückziehen
**Betreiberentscheidung KI-VO § 4:** ☐ Status quo beibehalten (Empfehlung der Rechtsakte) ☐ sichtbare Footer-Kennzeichnung ergänzen

### Betreiber-Unterschrift – erst nach erneuter Prüfung ausfüllen

Ich, **Frank Hartung**, habe die oben bezeichnete Fassung und die Nachweise geprüft. Die Entscheidung bezieht sich ausschließlich auf den eingetragenen Commit und das zugehörige Release-Siegel.

**Entscheidung:** ☐ GO ☐ NO-GO
**Commit / Siegel:** ______________________________________________
**Akzeptierte Warnungen / Restrisiken:** ___________________________
**Datum:** ____________________ **Unterschrift:** ____________________

---

## 7. Vollzugsvermerk der Profi-Agentur – 17.12.2026

### Entscheidung

**Gesamtfreigabe: NO-GO.** Der Vollbestandslauf endet mit Exit 1: 44 von 92 Live-Artikeln blockiert, 6 Warnungen, 0 Werkzeugfehler. Ein „GO“ oder ein Scorecard-Override wäre mit dem dokumentierten Prüfergebnis unvereinbar. Es erfolgt kein Deploy, keine stillschweigende Umstellung auf `noindex` und keine Unterschrift im Namen des Betreibers. Gleichzeitig liegt kein Grund vor, veröffentlichte Seiten zurückzuziehen – die Scorecard sperrt künftige Auslieferung, sie ist keine Abwertung des Live-Bestands.

### Umgesetzt in dieser Sitzung

- Vollständige Neumessung: Hugo-Build, Sitecheck, Release-Scorecard `--live --streng` (Siegel aktualisiert, 92 Artikel, 0 Werkzeugfehler), Lesbarkeits-Gate, Scorecard-Selbsttest, F4-Trockenlauf.
- Bestandsaufnahme und Triaging aller 429 offenen Fachbefunde inklusive Live-Split (114/40), Fristen-, Fassungs- und Quellen-Clustern; Abfluss im Ledger nachgerechnet (347 seit 06.12.).
- Trend- und Kapazitätsanalyse (Scorecard-Historie, F1-Deckung, CI-Laufstatus der letzten 15 Läufe).
- Diese Entscheidungsvorlage mit vorbefüllter Checkliste und Staffelpfad.

### Verbindliche Restarbeiten vor einem Gesamt-GO

| Gate | Aktueller Stand | Nächster notwendiger Schritt | Verantwortliche Stelle |
|---|---|---|---|
| F4-Fachbefunde | 429 offen, davon 114 live (40 Artikel); 180 über Frist; 24 auf Pillar-Seiten außerhalb des Autopilot-Loops | Stufe C: CI-Autopilot weiterlaufen lassen, Exit-4-Ursache klären, Pillar-Schließweg ergänzen, bei `unklar` redaktionell entscheiden; fassungsgebunden im Ledger, keine Sammelschließung | Autopilot / Redaktion |
| Nicht-F4-Blocker | 12 Artikel (T5×4, T1, RD1×2, T6×2, RD2×2, F1×4) | P0-a: Politur, Duplikat-/Phrasen-Bereinigung, F1-Vorlauf; danach Voll-Scorecard wiederholen | Redaktion / Technik |
| Release-Scorecard | 44 blockiert, 0 Werkzeugfehler | Nach B+C `--live --streng` ohne blockierende Findings | Technik |
| KI-VO und Anbieter | Auskünfte, Live-Abnahme, Manifest, Unterschrift offen; PR #1591 offen | Reihenfolge aus `RECHT-UPDATE-REPORT` 01.12. abarbeiten | Betreiber / Fachperson |
| Partnerbedingungen | offen, Frist 29.12.2026 | Portalprüfung durchführen und datieren | Betreiber |
| Faktenfrische-Tageslauf | Exit 4 in 9 der letzten 10 planmäßigen Läufe (Autopilot-Schritt grün) | Ursache „KI-Fachprüfung unvollständig“ beheben, damit der Lauf wieder vollständig grün ist | Technik |
| Produktion | keine Live-Abnahme dieses Stands | Erst nach grüner Voll-Scorecard und Nachweisen den konkreten Deploy-Commit live abnehmen und protokollieren | Betreiber / Technik |
| Schlussfreigabe | nicht erteilt | Nur Frank kann auf Basis von Commit, Siegel und Nachweisen die Betreibererklärung ausfüllen und unterschreiben | Frank Hartung |

**Freigabesperre:** Bis diese Punkte belegt sind, bleibt die Agenturentscheidung **NO-GO**. Das ist die umgesetzte Empfehlung, keine Freigabe im Namen des Betreibers. Die 42 freigabereifen Artikel und der Pilotartikel dürfen nicht als Beleg für eine Gesamtfreigabe behandelt werden.

---

## Anhang A – Die 40 Live-Artikel mit offenen F4-Befunden (nach Dringlichkeit)

| # | Live-Artikel | F4 offen | ältester | über Frist | Risiko | zusätzlich blockiert durch |
|---:|---|---:|---:|---:|---|---|
| 1 | `2026-08-18-wohngebaeudeversicherung-vergleich-worauf-du-achten-musst` | 18 | 6 T | 0 | hoch | faktenalter (F1) |
| 2 | `2026-10-28-oekostrom-anbieter-wechseln-sicher-gruen-und-bezahlbar` | 12 | 9 T | 0 | standard | faktenalter, redundanz |
| 3 | `2026-10-02-gasabschlag-berechnen-so-planst-du-die-heizsaison-richtig` | 7 | 44 T | 3 | standard | technik, faktenalter |
| 4 | `2026-08-12-preisgarantie-gas-so-sicherst-du-dir-guenstige-tarife-fuer-2026` | 6 | 46 T | 6 | standard | faktenalter |
| 5 | `2026-11-05-waschmaschine-beladen-weniger-kosten-bei-jedem-waschgang` | 5 | 42 T | 5 | standard | faktenalter |
| 6 | `2026-11-01-energieeffiziente-geraete-so-sinken-deine-fixkosten` | 5 | 3 T | 0 | standard | faktenalter, revision |
| 7 | `2026-08-24-preisgarantie-gas-so-schuetzt-du-dich-vor-preisspruengen` | 4 | 15 T | 4 | standard | faktenalter |
| 8 | `2026-12-16-gaspreisgarantie-nutzen-so-sicherst-du-dir-stabile-tarife` | 4 | 0 T | 0 | standard | technik, faktenalter, redundanz |
| 9 | `2026-09-07-frugalismus-tipps-mehr-freiheit-durch-bewussten-konsum` | 3 | 42 T | 3 | standard | faktenalter |
| 10 | `2026-10-24-bankgebuehren-senken-7-schritte-zum-guenstigeren-konto` | 3 | 34 T | 3 | standard | faktenalter |
| 11 | `2026-08-26-handytarif-vergleichen-2026-guenstige-tarife` | 3 | 27 T | 3 | standard | faktenalter |
| 12 | `2026-11-10-fenster-abdichten-so-stoppst-du-zugluft-an-alten-rahmen` | 3 | 18 T | 3 | standard | faktenalter |
| 13 | `2026-11-18-gas-anbieter-wechseln-strategien-gegen-hohe-heizkosten` | 3 | 10 T | 0 | erhöht | faktenalter |
| 14 | `2026-09-04-finanzielle-freiheit-erreichen-denke-dich-reich` | 2 | 42 T | 2 | standard | faktenalter |
| 15 | `2026-08-26-warmwasser-sparen-rechnung-hinter-dem-hahn` | 2 | 40 T | 1 | erhöht | faktenalter |
| 16 | `2026-09-11-standby-kosten-reduzieren-so-entlarvst-du-stromfresser` | 2 | 37 T | 2 | standard | faktenalter |
| 17 | `2026-10-07-7-gewohnheiten-fuer-finanzielle-freiheit` | 2 | 32 T | 2 | standard | technik, faktenalter |
| 18 | `2026-09-20-finanzieller-puffer-wie-viel-notgroschen-ist-genug` | 2 | 24 T | 2 | standard | faktenalter |
| 19 | `2026-10-05-erster-eigener-haushalt-fixkosten-richtig-ordnen` | 2 | 18 T | 2 | standard | faktenalter |
| 20 | `2026-08-14-gasrechnung-senken-fehler-im-spaetsommer-vermeiden` | 2 | 15 T | 2 | standard | faktenalter |
| 21 | `2026-10-07-urlaub-sparen-7-clevere-wege-deine-kasse-zu-fuellen` | 2 | 14 T | 0 | standard | faktenalter |
| 22 | `2026-10-07-campingurlaub-2026-clever-sparen-ohne-komfortverlust` | 2 | 13 T | 0 | standard | faktenalter |
| 23 | `2026-10-27-frugalismus-familie-clever-sparen-ohne-verzicht` | 2 | 9 T | 0 | standard | faktenalter |
| 24 | `2026-10-12-kleine-energiespar-tricks-die-deine-kosten-sofort-senken` | 2 | 8 T | 0 | standard | faktenalter |
| 25 | `2026-10-09-energiekosten-senken-smarte-helfer-fuer-den-haushalt` | 1 | 34 T | 1 | standard | faktenalter |
| 26 | `2026-10-07-handyvertrag-kuendigen-raus-aus-der-kostenfalle-verlaengerung` | 1 | 31 T | 1 | erhöht | faktenalter |
| 27 | `2026-10-24-energieeffizienz-im-haushalt-5-schnelle-spartricks` | 1 | 31 T | 1 | standard | faktenalter |
| 28 | `2026-08-12-geld-abheben-im-ausland-gebuehren-vermeiden` | 1 | 28 T | 1 | erhöht | faktenalter |
| 29 | `2026-10-12-dein-weg-zu-geringeren-monatskosten-schritt-fuer-schritt` | 1 | 28 T | 1 | standard | faktenalter |
| 30 | `2026-10-28-flugvergleich-im-winter-so-findest-du-echte-billigfluege` | 1 | 28 T | 1 | standard | faktenalter |
| 31 | `2026-08-10-dsl-wechselbonus-sichern` | 1 | 28 T | 1 | standard | faktenalter |
| 32 | `2026-08-17-abos-und-vertraege-stiller-posten-haushaltsplan` | 1 | 27 T | 1 | erhöht | faktenalter |
| 33 | `2026-08-31-nachtstrom-tarife-wann-sich-ein-doppeltarifzaehler-noch-lohnt` | 1 | 26 T | 1 | erhöht | faktenalter |
| 34 | `2026-09-09-notgroschen-die-wahrheit-ueber-das-finanzielle-polster` | 1 | 26 T | 1 | standard | faktenalter |
| 35 | `2026-09-28-zaehlerstand-ablesen-und-melden-schaetzwerte-vermeiden` | 1 | 23 T | 1 | erhöht | faktenalter |
| 36 | `2026-09-20-gasrechnung-senken-spaetsommer-check-spart-hunderte-euro` | 1 | 15 T | 1 | standard | faktenalter |
| 37 | `2026-09-07-heizkosten-senken-mit-diesen-strategien-sparst-du-sofort` | 1 | 15 T | 1 | standard | faktenalter, redundanz |
| 38 | `2026-10-12-waermepumpe-vs-gasheizung-2026-so-entscheidest-du-richtig` | 1 | 13 T | 0 | standard | faktenalter |
| 39 | `2026-09-30-last-minute-urlaub-so-schnappst-du-dir-das-sommer-schnaepp` | 1 | 10 T | 0 | standard | faktenalter |
| 40 | `2026-10-30-gaspreiserhoehung-sonderkuendigungsrecht-raus-aus-dem` | 1 | 3 T | 0 | standard | faktenalter, revision |

**Summe: 114 Befunde · 40 Artikel · alle blockiert · 0 auf freigabe-reifen Artikeln.**

Nicht in der Liste (aber blockiert, ohne F4): `2026-08-26-kfz-versicherung-…` (T1+T5), `2026-09-21-grundversorgung-…` (T5), `2026-09-20-gasrechnung-senken-so-bereitest-…` (T5+RD1), `2026-11-01-flugverspaetung-…` (F1+revision) – das ist P0-a.

---

## Anhang B – Reproduktion der Belege (lokal, ohne Netz)

```bash
export PATH="$HOME/.local/bin:$PATH"
hugo --destination public                                     # 134 Seiten
python3 scripts/sitecheck_wache.py --site public              # 0 harte Funde
python3 scripts/release_scorecard.py --selftest               # grün
python3 scripts/release_scorecard.py --live --streng          # 42/92 · 44 blockiert · Exit 1
python3 scripts/readability_check.py --gate-bestand           # 4 Artikel unter Floor 60
python3 scripts/f4_autopilot.py                               # Trockenlauf: 429 offen, 0 schließbar ohne KI
python3 scripts/faktenfrische_befund_akte.py --check          # Akte konsistent
gh run list --workflow=faktenfrische.yml --limit 15           # Tageslauf-Status (Exit 4 in 9/10 planmäßigen)
```

---

## 7. Nachtrag 1 (17.12.2026): P0-a-Ausführung durch die Agentur

> Dieser Nachtrag ersetzt die Messzahlen der Abschnitte 1–3, wo sie sich geändert haben; die Empfehlung (**NO-GO**, Staffelpfad A–D) bleibt unverändert gültig. Alles hier Dichte ist lokal gemessen (gleiche Befehle wie Anhang B), nicht behauptet.

### 7.1 Durchgeführte Arbeiten (P0-a, Nicht-F4-Paket)

| Live-Artikel | Eingriff | Ergebnis |
|---|---|---|
| `2026-09-20-gasrechnung-senken-so-bereitest-…` | T5: 22 Satzteilungen (Flesch 59,8 → **61,4**); RD1: Duplikat-Passage gegenüber `heizkosten-senken` verschmolzen | T5 ✅ · RD1 ✅ · **freigabe-reif** |
| `2026-09-21-grundversorgung-strom-und-gas-…` | T5: 36 Satzteilungen + 12 R5-Verschmelzungen (56,4 → **60,9**); T6 geprüft | T5 ✅ · T6 ✅ · **freigabe-reif** |
| `2026-10-02-gasabschlag-berechnen-…` | T5: 16 Satzteilungen + R5-Verschmelzungen (59,5 → **61,3**) | T5 ✅ · Rest nur noch F4 (7 Befunde, Stufe C) |
| `2026-09-07-heizkosten-senken-…` | RD1-Doppelzitat (R15) an der Fundstelle entfernt | RD1 ✅ · Rest nur noch F4 (1) |
| `2026-10-07-7-gewohnheiten-…` | zwei identische Schlüsselzeilen (R15) entfernt | T6 ✅ · Rest nur noch F4 (2) |
| `2026-12-16-gaspreisgarantie-…` | T6: 11 R5-Satzgrenzen + 1 R17-Fix (`gas preisgarantie` → `Gaspreisgarantie`); RD2: Phrasen-Paar unter die Schwelle gebracht | T6 ✅ · RD2 ✅ · Rest nur noch F4 (4) |
| `2026-10-28-oekostrom-…` | bewusst nicht bearbeitet (RD2-Schwelle nur durch Streichung ganzer Sätze revidierbar; F4 bleibt ohnehin) | bleibt blockiert (F4) |
| `2026-08-26-kfz-versicherung-…` | **nicht bearbeitet – versiegelt** (`inhalt_sha256`, Siegel „hoch", Freigabe 21.11.); jede Textänderung bräche Siegel und Freigabevertrag (E17) | **Korrektur der P0-a-Tabelle:** „wird freigabe-reif" gilt nur nach Frank-Editorial-Loop + Neusiegelung → **Betreiberentscheidung** → **ERLEDIGT 19.12.2026:** Betreiber-Loop freigegeben und ausgeführt (Schritt 2 Textarbeit: Flesch 51,5 → **62,0**, Score 75 → **100**, 6.850 → **12.408** Zeichen; Schritt 3 Neuversiegelung `e12915b6` + Audit; Schritt 4 Scorecard **freigabe-reif**, Akte/Ledger-Wache grün). Zahlenprotokoll, Quellen und Fachfreigabe vom 19.11./21.11. unangetastet. |

### 7.2 Messstand nach P0-a

- **Live-Scorecard:** **44 von 92 freigabe-reif, 42 blockiert, 6 Warnung, 0 Werkzeugfehler** (Ausgangsstand 42/44/6). Die beiden Flips: `gasrechnung-senken-so…` und `grundversorgung-strom…` – beides Artikel ohne verbleibende F4-Funde, T5/RD1/T6 zusätzlich erledigt.
- **Verbleibende 42 Blockaden:** F4 × 40 (Stufe C, CI-KI-Autopilot), F1 × 4 (`flugverspaetung`, `wohngebaeudeversicherung`, `gaspreiserhoehung`, `energieeffiziente-geraete` – Faktenfrische-Lauf), KFZ × 1 (T1+T5, versiegelt). **Nicht-F4-Blocker auf freien Artikeln: 0** – T5/RD1/T6/RD2 sind aus dem Live-Bestand verschwunden (einzige Ausnahme: versiegelter KFZ).
- **Lesbarkeits-Gate:** im Live-Bestand unter Floor 60 nur noch **KFZ (51,5)**; Ø Flesch live **64,4** (Ziel ≥ 62). Die drei Politur-Ziele liegen bei 61,4 / 61,3 / 60,9. Entwürfe unter Publish-Schwelle (`etf-sparplan` 51,5, `depot-eroeffnen` 54,4) bleiben vor dem Livegang zu politieren, blockieren aber nicht.
- **Akte/Ledger exakt auf Ausgangswert:** 429 offene Befunde auf 99 Seiten, davon **114 auf 40 Live-Seiten** (unverändert). Die von den Textänderungen wiedergeöffneten **17 fassungsgebundenen F4-Befunde** (8 Gasrechnung, 3 Heizkosten, 3 Gasabschlag, 2 Grundversorgung, 1 Gewohnheiten) wurden einzeln gegen den aktuellen Text geprüft und als **Folgeentscheidungen mit Vorgänger-Kette** neu geschlossen (Ledger: 814 Entscheidungen, davon 364 seit 06.12.; Entscheidungen heute von „KI-Autopilot", keine menschliche Unterschrift erfunden). Bereits vor P0-a offene Befunde dieser Artikel (z. B. Gasabschlag 7) waren nicht Teil der Wiedereöffnung und bleiben Stufe C.
- **Guards (alle nach Abschluss):** `check_length` ✅ · `check_uniqueness` ✅ · `duplikat_guard` D1–D6 = 0 ✅ · `textverstaendnis` für alle sechs bearbeiteten Artikel ✅ · `sitecheck_wache` 0 harte Funde ✅ · Scorecard-Selbsttest ✅ · `akte --check` konsistent ✅ · Hugo 134 Pages ✅.

### 7.3 CI-Stand nach P0-a (PR #1603, Head nachgeschoben)

- **Alle PR-Checks grün** nach den Korrekturen: Playwright-Suite (188 Tests), YMYL-Siegelwache, ReDoS-Wache, Qualitäts-Gate, Integritäts-Siegel, Lesbarkeit (Live-Änderungen), CodeQL, Frontmatter-Gate u. a. – zwei Basis-Schulden von `2026-12-16-gaspreisgarantie` waren Ursache und wurden geschlossen: fehlendes `quellen`-Frontmatter (M4), fehlender redaktioneller Inlink (GSC-Inseltest), fehlende Rolle in Katalog+Map (K9) sowie fehlende Rechner-/Pillar-Links im Body (FF3); zusätzlich die veraltete `47/47`-Kanone des Heiler-Selbsttests auf den Code-Stand `55/55` gezogen (Base-Inkonsistenz aus `02d2fd8`).
- **Ein verbleibender roter Test** in der Publication-Reliability-Suite: `test_sieben_tage_ausfall_ist_mit_sockel_12_und_vorlauf_14_tragbar` (Kapazitätsmodell). **Nicht auf diesen Änderungen begründet** – der Test scheitert identisch auf `02d2fd8` (Branch-Basis) und auf `origin/main` (`8f88633`): Der Bestand trägt18 überfällige Faktenchecks (u. a. die F1-Vier: `flugverspaetung`, `wohngebaeudeversicherung`, `gaspreiserhoehung`, `energieeffiziente-geraete`, alle seit30.10./01.11. ohne Check) – genau der dokumentierte F1-Rückstand (Stufe C, CI-Lauf mit echten Rechercheschlüsseln). Ein höheres Budget hilft nicht (gemessen: Sockel12–20 bleiben bei11 Verletzungen, da die Lücken bereits VOR dem simulierten Ausfall entstanden sind). Der Test wird grün, sobald der Faktenfrische-Lauf die überfälligen YMYL-Artikel abgearbeitet hat – das ist Betreiber-/CI-Sache, keine Agentur- und keine Scorecard-Frage.

### 7.4 Auswirkung auf den Staffelpfad

- **Stufe B** ist für alles lokal und agenturmäßig Schließbare erledigt. Die Prognose „blockiert 44 → ~40" wurde erreicht und korrigiert: real **42** – nicht erreicht wegen KFZ (Betreiber), F1 × 4 (CI-Lauf) und F4 × 40 (Stufe C). Das Lesbarkeits-Bestands-Gate ist bis auf den versiegelten KFZ grün.
- **Stufe C/D unverändert:** Gesamt-GO weiterhin NO-GO, bis die Scorecard 0 blockiert ausweist und die Rechtsnachweise (KI-VO, Partnerbedingungen bis 29.12.) vollständig sind. Kein Deploy, kein Override, keine Unterschrift im Namen des Betreibers.

### 7.5 Nachtrag 2 (18.12.2026): Ursache des täglichen Faktenfrische-Exit 4 gefunden und behoben

**Befund.** Jeder geplante Faktenfrische-Lauf endete seit dem13.12.2026 mit Exit 4 („KI-Fachprüfung unvollständig“). Die Transportdiagnose (jetzt mit Rohstatus je Anbieter und realistischer Probe-Body in Median-Artikelgröße, `12b891f02`) zeigte: alle KI-Provider liefern (gemini, groq, cloudflare in der Kette), Jina lief im Tageslauf echte Dossiers (Quellen≥1). Die Queue des letzten Laufs (`data/faktenfrische_queue.json`) machte die eigentliche Ursache sichtbar: **7 versiegelte YMYL-Artikel der Prüfqueue #826** (u. a. `privathaftpflicht`, `wohngebaeudeversicherung`, `ratenkredit`, `tierkrankenversicherung`, `unfallversicherung`, `zahnzusatzversicherung`, `vorsorge-update`) liefen durch Recherche und Fachprüfung, wurden am Schreiben aber vom Siegel gehindert (`ABGEBROCHEN: versiegelte YMYL-Freigabe`) – und dieser Abbruch zählte als „offen“, also Exit 4. Strukturell, täglich, ohne Heilung: das Siegel bricht erst, wenn ein Mensch im Review-Termin entscheidet.

**Behebung (`ce860a201`).** `verarbeite_seite` überspringt nachweislich versiegelte YMYL-Artikel jetzt VOR der teuren Recherche – wie bereits die bytegebundenen Reserve-Entwürfe – und zählt sie nicht als offen. Der Review-Termin der Prüfqueue #826 gibt weiterhin den Takt vor; das Siegel selbst bleibt unantastbar (`artikel_anwenden` liefert weiter fail-closed `ABGEBROCHEN`, byte-identische Datei – verankert in `test_versiegelter_artikel_bleibt_unangetastet`); ein neuer Regressionstest (`test_versiegelter_artikel_wird_vor_der_recherche_uebersprungen`) pinnt den Übersprung ohne Recherche-Aufruf. Nebenwirkung: die7 Artikel verbrauchen täglich keine Recherche- und KI-Budgets mehr.

**Nicht die Ursache (mit Beleg ausgeschlossen):** GROQ-Rate-Limits der Gratis-Stufe (Umschaltung „ab 14.12.2026“,10/Min ·100/Tag je Modell; Kontingent-State zeigte `retry-after2053`) – die Kette fällt gemini-first sauber durch, der aktuelle Diagnoselauf bestätigt `groq: ok`. Der Reader `r.jina.ai` läuft ohne Schlüssel; nach drei Diagnose-Dispatches am selben Tag wurde ein HTTP401 beobachtet (möglicher Anti-Abuse des Reader) – im echten Tageslauf liefen alle Dossiers. Sollte Jina im Dauerbetrieb öfter versagen, ist `JINA_API_KEY` (Operator-Secret) der saubere Ausweg.

**Betreiber-Sicht (außerhalb PR #1603, nur informierend):** Die Auslieferung auf GitHub Pages scheitert seit dem17.12.202614:25Z durchgehend im KI-Provenienz-Deckungstest (3 URLs, u. a. `2026-12-09-heizung-wartung…`; letzter grüner Deploy16.12.23:00Z) – lokal frisch gebaut grün, also Bestands-/Build-Differenz auf `main`; ebenso rötlich18.12: Qualitäts-Gate (06:37Z), Content-Engine v2 (07:42Z), Content-Reserve (09:54Z). Der geplante Faktenfrische-Schedule von heute Morgen ist bei GitHub nicht gestartet; die Queue wurde05:57Z durch „Befundakte nachziehen“ aktualisiert. Keines davon wird durch PR #1603 verursacht oder behoben – es liegt im Bestand von `main`.

**Produktionsvalidierung (18.12.2026,11:08–11:23Z, Lauf `50282670745` auf PR-Branch):** Der Fix bewährte sich im echten Lauf: **7× `übersprungen (versiegelte YMYL-Freigabe – Prüfqueue #826)`**,0× `ABGEBROCHEN` – die sieben Artikel verursachen kein Exit4 mehr und kosten keine Recherche-Queries.14 weitere Sprünge (bytegebundene Reserve),6 von7 echten Prüfungen überstanden die Provider-Kette (gemini→groq→cloudflare), der Autopilot schrieb493 Zeilen F4-Entscheidungen, sieben Belegketten wurden aufgefrischt und der neue `mietwagen`-Artikel erhielt seine Erstrecherche. Ein einziger Artikel (`dsl-wechseln-ohne-ausfall`) erschöpfte an diesem Tag alle drei Wege (gemini HTTP429 nach dem Doppellauf mit dem verspäteten Hauptlauf um10:45Z, groq „keine verwertbare Antwort“, cloudflare „ungültiges Antwortformat“) und blieb fail-closed in der Queue – beim nächsten Einzellauf mit frischer Quote zieht die Kette wieder. Der Hauptlauf von10:45Z scheiterte auf `main` (alte Basis) mit exakt dem diagnostizierten Exit4 und bestätigt die Ursache; die Behebung liegt in PR #1603.

**Messstand nach dem3. Merge (`1750c7d46`, Batterie nach dem Validierungslauf):** Scorecard **44/92/42/0**, Akte429/99/40 (191 über Frist), alle Guards grün (Metadaten, Einzigartigkeit, Duplikat, Textanker, Sitecheck, Linktext, Ledger-Wache), Faktenfrische-Selbsttest und Wirkungsprobe exit0, Rollen-/Inhalts-Batch118 Tests OK, Kapazitätstest weiterhin der dokumentierte Basis-Schulden (`13 !=0`, siehe7.3).

### 7.6 Nachtrag 3 (18.12.2026, Nachmittag): Die drei roten Checks sind behoben – der Merge ist der kritische Pfad zur Betriebsbereitschaft

**Stand des PR (`9f571fc83`, vierter Merge mit `main` inzwischen eingespielt):** `MERGEABLE`; die Prüfungen zeigen grün, bis auf den dokumentierten Kapazitätstest (unten). Scorecard **44/92/42/0**, Akte **469/101/40 live** (196 über Frist), Rollenkatalog **57 Rollen in 9 Clustern, sauber**, Inhalts-Wache FF1–FF6 **0 Befunde**, `selftest_runner` **311 Wachen + 622 Uhr-Proben grün**, Ledger-Wache grün, alle sechs Guards (Metadaten, Einzigartigkeit, Duplikat, Textanker, Sitecheck, Linktext) grün, gezielte Batches171–234 Tests OK.

**Die drei roten Checks des Vorgängerstands (`cc98e3d`) – Ursache und Behebung:**

| Check | Ursache (lokal reproduziert) | Behebung | CI-Beweis |
|---|---|---|---|
| `gate` | Die drei neu-live Artikel (`50-30-20-Regel`, `Notgroschen-Höhe`, `Heizung-Wartung`) fehlten im Rollen-Katalog | Einträge in K14 (konto-karten) und K10 (strom-sparen) plus Hand-Mirror in `kannibalisierung_map.yaml`; Narrative auf die neuen Zahlen gezogen | `--pruefen`/`--selftest` grün → **gate pass** |
| `ReDoS-Wache` | `notgroschen-hoehe` ohne redaktionellen Inlink (GSC-Insel) | `gsc_abdeckung --verlinkung --heilen`:4 Inlinks, „ohne Inlink: 0" | `test_gsc_abdeckung`104 OK → **pass** |
| `regression` | (a) Mietwagen-Keyword-Drift, (b) FF3 des Trios, (c) F4-Vorlage nicht uhrfest nach Build-Differenz | (a) „Mietwagen mit Elektroauto" in Artikel + `topics.yaml`; (b) `**Weiterrechnen:**`-Zeile je Artikel (Pillar + passender Rechner) – Inhalts-Wache0; (c) Vorlage nach sauberem Build neu erzeugt (121/40) | Keyword7 OK, `test_1098`24 OK; verbleibend nur `test_sieben_tage_ausfall` (`16 !=0`, s. u.) |

**Warum jetzt zu mergen ist (Betriebszustand `main`, gemessen am18.12.):**
1. **Täglicher Exit4 auf `main`:** Der Scheduled-Lauf von heute (`50278962354`, `schedule`, gestartet10:45Z) scheiterte mit Exit4 auf der alten Basis – der Seal-Skip (`ce860a201`) liegt nur in PR #1603. Jeder Tag ohne Merge wiederholt den Fehlschlag und verbrennt Recherche-/KI-Budget.
2. **Wachen auf `main` rot:** Der Content-Reserve-Lauf von heute scheiterte mit „Wachen-Selbsttest rot; Schreibstufen gesperrt" – dieselbe Rollen-Lücke (der Runner schlägt auf main fehl-closed). Auf main+PR-Baum derselbe Runner grün (311/622).
3. **Deploy gesperrt:** „Deploy auf GitHub Pages" scheitert seit17.12.14:25Z durchgehend am KI-Provenienz-Gate (3 URLs, u. a. `heizung-wartung`); auf dem PR-Stand frisch grün: `ki_cover_provenienz --gate` → **175 Referenzen,0 Fehler**. Die Registerstände ziehen mit dem Merge nach.

**Erwartung nach dem Merge:** Der nächste Scheduled-Lauf (Takt `40 4 * * *` UTC) läuft mit Seal-Skip und grünen Wachen → **Exit0** erwartet; einziges verbleibendes Störungsrisiko ist die Provider-Quote (gemini429-Klasse) – Beobachtung, kein Codepfad. `regression` bleibt dauerhaft nur an `test_sieben_tage_ausfall` rot (`16 !=0`): struktureller Fristen-Rückstand (196 über Frist), der sich nur über die F1/F4-CI-Läufe mit Provider-Schlüsseln räumen lässt – kein Required Check, kein Merge-Blocker.

**Restliste Operator (unverändert):** `JINA_API_KEY`, GROQ-Remediation (falls Providerseite), PINTEREST Token Re-Auth, F4×40 + F1×4 (CI), KFZ Editorial-Loop, Partnerbedingungen **29.12.2026**, PR #1591 (Owner-Rebase).

### 7.7 Einrichtung des JINA_API_KEY (18.12.2026) – ein Handgriff des Betreibers

**Sachverhalt.** Der Jina Reader (`r.jina.ai`) liefert die Web-Dossiers der Faktenfrische und der Werkbank. Ohne Anmeldung antwortet die Gratisstufe der Reader-Kette gelegentlich mit HTTP401 (Anti-Abuse) – das ist die einzige noch offene Ausfallklasse der Recherche (Beleg: Diagnose-Läufe vom17.12., Dossier-Läufe selbst liefen). Mit angemeldetem Schlüssel entfällt diese Fehlerklasse dauerhaft.

**Stand im PR (Code und Workflows sind vorbereitet, Merge davon nicht abhängig):**
- `scripts/net_safety.py` liefert `jina_kopf()`: bei gesetztem `JINA_API_KEY` kommt `Authorization: Bearer …` dazu, ohne Schlüssel (oder mit leerem Secret) gilt unverändert das anonyme Verhalten – fail-safe. Der Schlüssel steht nie in Logs, Fehlertexten oder Reports; der Selftest pinnt beide Zweige (`python3 scripts/net_safety.py --selftest`,27 Fälle grün).
- Verdrahtet in den Läufen, die Jina primär nutzen: **faktenfrische.yml** (alle3 Schritte), **agent-reach-research.yml**, **werkbank.yml** (Gate + Antwortwerk), **poppy-werkbank.yml**.

**Einrichtung (etwa2 Minuten, nur Betreiber-Zugang nötig):**
1. **Schlüssel erzeugen:** https://jina.ai → Anmelden → Dashboard → „API Keys" → *Create API Key* (Reader-Anbindung; das kostenlose Kontingent reicht für den Dauerbetrieb).
2. **Secret hinterlegen:** GitHub → `frank-hartung/franksfinanzcheck-blog` → *Settings* → *Secrets and variables* → *Actions* → **New repository secret** → Name exakt `JINA_API_KEY`, Value = der erzeugte Schlüssel.
3. **Fertig** – kein weiteres Code-Update: die genannten Workflows lesen `${{ secrets.JINA_API_KEY }}` bereits. Solange das Secret fehlt, läuft alles wie bisher (anonym); gesetzt, schaltet es die401-Klasse ab.

**Verifikation nach dem Secret:** Der nächste Faktenfrische-Lauf (Takt04:40Z UTC) meldet im Diagnoseschritt `jina: ok` ohne `HTTP401`; `python3 scripts/net_safety.py --selftest` bleibt grün (27 Fälle, auch unter vorgestellter Uhr).

**Ergänzung (19.12.2026, PR #1609): Der Schlüssel ist optional geworden.** Der Leseweg der Faktenfrische und der Agent-Reach-Recherche läuft jetzt **Crawl4AI (Apache-2.0, eigener Browser) zuerst** und nutzt Jina Reader nur noch als Rückfallebene – gewerblich uneingeschränkt nutzbar, **ohne jeden Jina-Schlüssel**. Die Einrichtungsschritte oben bleiben gültig: ein gesetzter Key verbessert nur noch die Rückfallebene (500 statt20 Anfragen/Minute, keine401-Anti-Abuse-Klasse), ist aber kein Betriebsblocker mehr. Verifikation des Primärwegs: der Diagnoseschritt meldet `Leseweg: crawl4ai`; ohne installiertes Crawl4AI meldet er `Leseweg: jina-rueckfall` (unverändertes anonymes Verhalten, fail-safe).
