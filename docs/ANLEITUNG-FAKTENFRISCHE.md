# Faktenfrische – Internet-Recherche für jeden Artikel (Agent Reach + Claude)

> Eingeführt am 27.09.2026. Betrifft **alle bestehenden und alle zukünftigen**
> Blogartikel sowie die Ratgeber-Silos unter `content/pillar/`.

## Warum es das gibt

Stil-Politur macht einen Text schön, nicht richtig. Ein Finanz-Ratgeber altert
über seine **Zahlen**: Strompreise, Netzentgelte, Kündigungsfristen,
Beitragsspannen, Stichtage. Für Google (E-E-A-T, YMYL) und noch stärker für
Antwortmaschinen (AI Overviews, ChatGPT Search, Perplexity) entscheidet die
**Belegkette**, ob eine Seite zitiert wird oder nur mitläuft.

Der Betrieb hatte bisher zwei Hälften: eine breite wöchentliche
Signalsammlung (`scripts/agent_reach_research.py`) und einen Verfallsmesser
(`scripts/decay_radar.py`). Was fehlte, war die Brücke – **artikelgenaue
Recherche, die zu einem prüfbaren Beleg im Artikel führt.** Das ist
`scripts/faktenfrische.py`.

## Die zwei Takte

| Takt | Auslöser | Befehl | Wo |
|---|---|---|---|
| **Erstellung** | jeder neue Artikel (kein `faktencheck` im Frontmatter) | `faktenfrische.py --neu --apply` | `content-engine-v2.yml`, Phase 3 |
| **Bestand** | Fälligkeit nach Risikoklasse | `faktenfrische.py --apply` | `faktenfrische.yml`, **täglich** 04:40 UTC (06:40 MESZ / 05:40 MEZ) |

Fälligkeit (SSOT `data/agent_reach/faktenfrische.yaml → intervalle`):

| Klasse | Erkennung | Intervall |
|---|---|---|
| saisonal | Heizung, Winter, Stichtag 30.11., Jahreswechsel … | 30 Tage |
| YMYL | Versicherung, Kredit, Zins, Tarif, Frist, Energie … | 45 Tage |
| standard | alles andere | 90 Tage |

**Bereiche:** `content/posts` (Blogartikel) und `content/pillar`
(Ratgeberseiten) laufen gemeinsam (`--scope alle`, Default). Bei gleicher
Dringlichkeit wird die Ratgeberseite zuerst bearbeitet – sie trägt die interne
Verlinkung ihrer ganzen Themenwelt.

Priorität 0 hat immer die **Erstrecherche**. Danach gilt **EDF – earliest
deadline first**: Wer die früheste Frist hat, kommt zuerst. (Bis 29.10.2026
sortierte der Lauf nach Risikoklasse; bei dauerhaftem Rückstand verhungerten
die Standard-Seiten mit 90-Tage-Intervall unbegrenzt hinter den saisonalen
Seiten, obwohl sie längst überfällig waren. Die Klasse war stärker als die
Frist – einer der Gründe für den Dauer-Alarm #912.)

## Deckung: der Takt muss zum Bestand passen (#912, 29.10.2026)

Ein Intervalldatum ist keine Messung, sondern eine Rechnung: Eine Seite mit
30-Tage-Intervall braucht 1/30 Prüfung je Tag. Über den Bestand summiert sich
das zu einem **Bedarf**; dem steht ein **Angebot** gegenüber (Budget je Lauf ×
Läufe je Tag aus dem cron). Solange das Angebot unter dem Bedarf liegt, wächst
der Rückstand jeden Tag – und die Release-Scorecard meldet „Faktenalter
blockiert“, obwohl kein Artikel falsch ist.

Am 27.10.2026 war genau das der Fall:

| Kennzahl | vor der Reparatur | nach der Reparatur |
|---|---|---|
| Bedarf | 2,58 Prüfungen/Tag (≈ 18/Woche) | unverändert |
| Takt | 2 Läufe/Woche × 3 = 0,86/Tag | 1 Lauf/Tag × 4 (Sockel seit 06.11.2026, vorher 12; elastisch bis 16) |
| Deckung | **33 %** | 146 % beim Bestand vom 03.11.2026 (112 Seiten) · **425 %** beim Bestand vom 06.11.2026 (115 Seiten) – seit dem 04.11.2026 wird zusätzlich der Spitzentag mitgemessen |
| Rückstand | +12 Seiten/Woche, nie abbaubar | im Kalenderplan in 3 Tagen abgebaut |

Die Intervalle wurden **nicht** angefasst. Weniger messen wäre keine Heilung.
Es wird mehr geliefert:

- **`planung.vorlauf_tage`:** Eine Seite wird *arbeitbar*, bevor sie
  fällig wird. Der aktuelle Wert steht in der SSOT (ursprünglich sieben,
  seit 06.11.2026 14 Tage). Wer erst am Stichtag anfängt, arbeitet an einer
  roten Scorecard.
- **`budget.auto_skalierung`:** Der Lauf nimmt so viele Seiten, wie die
  Deckungsrechnung für fristgerechten Abbau **und** neue sowie folgende
  Fristen braucht – nie unter `max_artikel_pro_lauf` (Sockel), nie über
  `hartes_limit_pro_lauf`.
- **`planung.nachhol_frist_tage` (7):** Ein Rückstand, der sich nicht binnen
  sieben Tagen abbauen lässt, macht den Lauf rot. Auch bei fristgerechtem
  Abbau bleibt er rot, wenn eine neue oder spätere Frist verletzt wird.
  Beides ist getrennt auszuweisen; die Wache darf das eine nicht als das
  andere ausgeben.

Die Rechnung selbst steht in `scripts/faktenfrische_kapazitaet.py`; sie liest
ausschließlich die eine Fälligkeitsregel (`faktenfrische.faelligkeit`) und den
echten cron der Workflow-Datei. Wer den Plan verschiebt, verschiebt die
Rechnung mit. Governance **C45** prüft den Plan, den der Lauf wirklich fährt:
Bei `auto_skalierung: true` ist das das **empfohlene Budget** (Sockel als
Untergrenze, hartes Limit als Obergrenze). Der Plan muss den Bedarf mit
`min_deckung_prozent` (110 %) decken und **unter** dem harten Limit bleiben –
sonst ist es ein Dauer-Spitzenbetrieb. Reicht die Kapazität nicht, wird der
**Bau** rot, bevor der Bestand rot wird.

```bash
python3 scripts/faktenfrische_kapazitaet.py            # Bedarf, Angebot, Abbauplan
python3 scripts/faktenfrische_kapazitaet.py --wache    # Exit 1 bei Fristriss, fehlendem Abbau oder Spitzentag
python3 scripts/faktenfrische_kapazitaet.py --json     # maschinenlesbar
python3 scripts/faktenfrische_kapazitaet.py --stichtag 2026-12-31 --json
#   → Projektion: Stichtag 2026-12-31 ab heute gerechnet (Weg des Bots),
#     nie mit dem eingefrorenen Prüfstand (#1107)
python3 scripts/faktenfrische_kapazitaet.py --stichtag 2026-12-31 --gegenprobe
#   → ⚠️ eingefrorene Gegenprobe (Fehlbild aus #1107) – laut markiert,
#     kein Betriebsnachweis, und nie mit --wache kombinierbar
```

### Nachzug 06.11.2026: der Spitzentag wird mitgemessen (#1039)

Die Wache prüfte bis hierher **eine** Frage: „Was ist heute zu tun?“ Das ist
der ruhigste Tag des Jahres, nicht der härteste – die Prüftermine sind
**Bündel**. Am 04.11.2026 verteilten sich 113 Seiten auf nur **34
Fristtage**, 29 davon mit demselben `faktencheck: 2026-10-13`; dieselbe
Wache war grün – und ab dem **20.11.2026** hätte derselbe Bestand ohne
eine einzige Code-Änderung rot gemeldet (49 rote Kalendertage im
Folgejahr – Messung vom 04.11.2026, dokumentiert im Bericht
`WARTUNG-VEROEFFENTLICHUNG-WF-829B-922-BUENDEL-DAUERHEILUNG-2026-11-04.md`).
**Korrektur 06.11.2026 (#1107):** Die Zahl „38 von 83 am 26.11.“ und der
Befund „Sockel 4 rot“ stammten aus einer Messung, die den Bot bis zum
Bündeltag nichts prüfen ließ (eingefrorenes Prüfdatum). Die Projektion
rechnet jetzt die Trajektorie ab heute – die Arbeit, die der Bot bis zum
Stichtag wirklich leistet. Die Tabelle unten ist die korrigierte Messung.

Seit dem 04.11. misst C45 deshalb **zwei** Tage mit derselben Planrechnung:

1. den **Stichtag** (Deckung, Rückstand, Reserve), und
2. den **Spitzentag** (`spitzenlast_stichtag`): den Bündeltag im Horizont,
   an dem eine **heute noch frische** Seite zu spät geprüft würde.
   Bewusst NICHT der Tag, an dem längst alles überfällig ist – dort misst
   man den Rückstand (dafür gibt es `rueckstand_abgebaut`), nicht die
   Kadenz. Ohne diese Trennung wäre jeder Bestand „rot“ – eine Schwelle
   durch die Hintertür.

**Gemessen, nicht geschätzt** (06.11.2026, 115 Seiten, 35 Fristtage,
23 am 27.11.2026):

| Sockel (`max_artikel_pro_lauf`) | Bündel-Befund, Trajektorie ab heute (Kalender-Sweep, 52 Montage, #1107) |
|---|---|
| 1 oder 2 | 52 von 52 rot |
| 3 | 12 von 52 rot |
| 4 | **0 von 52** – Bündel-Boden |
| 12 (seit 06.11.2026) | 0 von 52 |

**Entscheidung des Herausgebers (06.11.2026): Sockel 12 → 4.** Der Sockel ist die
Untergrenze; die Automatik hebt das Budget bis zum Limit an, sobald der Rückstand
es verlangt. Die Ausfalltoleranz trägt der **Vorlauf** (`planung.vorlauf_tage`:
7 → 14), nicht der Sockel. Limit (16) und Nachholfrist (7) bleiben unverändert.

**Selbstheilung, nicht nur Messung (06.11.2026).** Der rote Lauf ist
jetzt ein geschlossener Kreislauf statt eines Dauer-Alarms ohne
Schließpfad (C14): `--wache` misst beide Tage (Exit 1 bei Spitzentag-
Befund; die `::error::`-Zeile nennt den Bündeltag und die Zahlen). Der
Lauf `faktenfrische.yml` führt danach **genau ein** Ticket (Label
`faktenfrische-deckung`): erstellt oder aktualisiert statt dupliziert,
mit den Zahlen der Messung und drei Schließpfaden (Bündelung entzerren /
Takt enger stellen / Korridor in der SSOT anpassen) – die Entscheidung
treffen Takt, Sockel, Limit und Intervall in
`data/agent_reach/faktenfrische.yaml` durch den Herausgeber, nie die
Maschine. Und das Ticket **schließt sich selbst**, sobald die Messung
wieder grün ist. Werkzeuge: `scripts/faktenfrische_deckung_ticket.py`
(`--apply`), Vertrag C45 (`spitzenlast_stichtag` und `spitze_geprueft`
sind Pflichtmarker), Tests `scripts/tests/test_faktenfrische_deckung_ticket.py`
sowie der Kalender-Sweep `BuenndelWacheSweepTest` (52 Montage des
Folgejahrs gegen den ausgelieferten Bestand).

**Nachzug 07.11.2026: Die Projektion ist eine Dauerwache (#1107).** Die
Korrektur vom 06.11. war richtig, aber noch umgehbar: `basis` war optional,
und ein Handlauf konnte weiterhin einen Zukunftstag einfrieren. Jetzt gilt:

1. **Eine Regel, ein Aufrufer.** `projektions_ausgangspunkt()` entscheidet:
   Stichtag in der Zukunft → Ausgangspunkt **heute**; heute oder
   Vergangenheit → der Stichtag selbst (Nachweis, kein Hellsehen). Die CLI
   benutzt ausschließlich diese Funktion; `messe()` ist auch ohne Angabe von
   sich aus sicher. Der eingefrorene Vergleich bleibt möglich, muss aber
   `basis=stichtag` heißen; ein Ausgangspunkt **nach** dem Stichtag wirft
   (fail-closed).
2. **Jede Ausgabe nennt ihren Ausgangspunkt.** `basis`, `projektion`
   (Stichtag, Ausgangspunkt, `trajektorie: true|false`) und
   `kadenz_horizont` (erster Termin mit **zukünftiger** Frist, der reißt,
   plus Horizont-Ende; der Alt-Rückstand bleibt beim Nachholfrist-Urteil)
   stehen im JSON.
3. **Das Ticket entsteht nur aus dem Lauf.** `faktenfrische_deckung_ticket.py`
   trägt die Projektion aus derselben Messung: „Der Weg des Bots ist bis
   **D** frei“ oder „reißt zuerst am **D2** (`seite`, Frist F)“. Eine
   Momentaufnahme von Hand kann kein Ticket mehr füllen; der Alarm öffnet,
   aktualisiert und schließt sich weiter selbst (C14).

**Nachzug 10.11.2026: Drei Zustände statt zwei – die Gegenprobe ist laut (#1107).**
Die Heilung vom 07.11. ließ genau zwei Fälle übrig: `trajektorie: true`
(Weg ab heute) und `trajektorie: false`. Der zweite Fall trug im Klartext
den Satz „Stichtag selbst (Nachweis, keine Projektion in die Zukunft)“ – und
das ist für einen **Zukunftstag mit dem Prüfstand seines eigenen Tages**
nachweislich falsch: Es *ist* eine Projektion und sie *ist* eingefroren.
Genau dieser Satz hat aus dem Fehlbild ein Ticket mit Frist gemacht
(#1107). Wer den API-Weg `plan(..., basis=stichtag)` benutzte, bekam
weiterhin eine Zahl, die sich wie ein Betriebsnachweis las.

Seit 10.11.2026 sagt jede Messung, **welche Art Zahl** sie ist:

| `projektion.modus` | Wann | Bedeutung |
|---|---|---|
| `weg` | Stichtag in der Zukunft, ab heute gerechnet | der Weg des Bots (Betriebsnachweis) |
| `nachweis` | Stichtag heute/gestern | Stand des Tages – Ausgangspunkt der 120-Tage-Prognose |
| `eingefroren` | Stichtag in der Zukunft, aus seinem eigenen Stand gemessen | ⚠️ **Gegenprobe, kein Betriebsnachweis** |

Was daran bindend ist:

1. **Die Entscheidung steht in EINER Funktion** (`projektions_modus`,
   Marker in C45). Eine Oberfläche, die selbst rät, gibt es nicht mehr.
2. **Eingefroren ist laut, nicht still:** `eingefroren: true` und `warnung`
   im JSON, eine ⚠️-Zeile **vor** den Zahlen im Klartext („Weg des Bots
   (im eingefrorenen Stand) …“), und eine Schlusszeile nach dem Bericht.
3. **Kein Gate frisst eine Gegenprobe:** `--wache --gegenprobe` endet mit
   **Exit 2** („eine Wache auf einer Gegenprobe wäre ein Scheinnachweis“).
   Das Deckungs-Ticket bewertet eine eingefrorene Messung als
   **beweislos** – sie schließt nichts und erzeugt keinen Auftrag.
4. **Erreichbar nur noch absichtlich:** `--gegenprobe` verlangt `--stichtag`
   in der Zukunft; heute/gestern sind ein echter Nachweis und werden
   abgewiesen. Damit lässt sich das Fehlbild von #1107 **reproduzieren**,
   ohne es zu behaupten:

   ```bash
   python3 scripts/faktenfrische_kapazitaet.py --stichtag 2026-11-26 --json
   # → modus "weg", 0 überfällig, Weg frei
   python3 scripts/faktenfrische_kapazitaet.py --stichtag 2026-11-26 --gegenprobe --json
   # → modus "eingefroren", 25 überfällig, 13 gerissene Termine
   ```

**Vertrag:** C45 verlangt zusätzlich `projektions_modus`, `eingefroren` und
`--gegenprobe` – wer die Unterscheidung löscht, macht den Bau rot.
**Tests:** `MessartDreiZustaendeTest` (kapazität) und
`EingefroreneGegenprobeTest` (Ticket); ST15 im Selbsttest der Kapazität.

**Arbeitsliste ist kein Befund.** Wer wissen will, ob ein Befund offen ist,
fragt das **Ledger** (`scripts/faktenfrische_befund_ledger.py`), nicht
`data/faktenfrische_queue.json`. Seit **Queue-Schema 2** (10.11.2026, #1126)
ist auch die Datei selbst eindeutig:

| Feld | Inhalt |
|---|---|
| `offen` | **Arbeit** – fällig (`status: faellig`), offener Fachbefund (`befund`) oder abgebrochener Lauf (`unvollstaendig`) |
| `vorlauf` | **Termin** – Frist rückt näher, aber weder fällig noch befundbehaftet („frisch geprüft vor N Tagen“) |
| `arbeitsvorrat` | Obermenge beider (Planung/Kapazität) |
| `fachbefunde` | Befunde – ausschließlich hier |

Bis zum 10.11. war `offen` ein Alias des Arbeitsvorrats: Eine Seite stand dort
turnusmäßig mit dem Grund „frisch geprüft vor N Tagen“, `faellig: false` und
einer Frist in der Zukunft – ein Eintrag, der sich selbst widersprach. Genau
diese Doppeldeutigkeit machte am 07.11.2026 drei Aktentests (#763, #823, #911)
rot, ohne dass ein Sachfehler zurückkam, und hielt `regression` repo-weit rot
(#1126). Jetzt gilt: `offen` führt **nur** Arbeit; `queue_invariante` prüft die
Zerlegung vor jedem Schreiben und verweigert einen widersprüchlichen Datensatz.
Die Aktentests prüfen über `scripts/tests/faktenfrische_gleis.py` das Ledger,
den Vorlauf und den Arbeitsvorrat – alle drei Messhöhen.

Bestehende Dateien hebt die idempotente Migration ohne Netz und ohne
Artikeländerung:

```sh
python3 scripts/faktenfrische.py --queue-normalisieren          # Trockenlauf
python3 scripts/faktenfrische.py --queue-normalisieren --apply  # schreiben
```

**Vertrag:** C45 verlangt die Marker `bestand_trajektorie`,
`projektions_ausgangspunkt` und `kadenz_horizont` – wer die Heilung löscht,
macht den Bau rot. **Tests:** `ProjektionsAusgangspunktTest`,
`KadenzHorizontTest`, `MessungSelbstheilungTest` (CLI und Voreinstellung mit
eingefrorener Uhr), `ProjektionTrajektorieTest` sowie ST14 im Selbsttest.

**Selbstheilung der Arbeitsliste (06.11.2026, `befund-akte-nachziehen.yml`).**
Die committed BEFUND-AKTE ist die einzige Arbeitsliste der Redaktion – sie
darf deshalb nicht hinter den Bestand zurückfallen. Am 06.11.2026 stand auf
`main` 11 Befunde committed vs. 19 erzeugt, weil Inhalts-Edits außerhalb der
Faktenfrische-Pfadliste Fassungen kippten und niemand nachzog. Seitdem zieht
ein eigener Lauf (`Befundakte nachziehen`, push auf `content/posts/**`, die
Queue, die Entscheidungen und den Generator selbst) die Akte automatisch
nach und committet **nur bei echter Änderung** (`git diff -I'^\s*"erzeugt":'`
schließt den Zeitstempel aus; `[skip ci]`). Der Tageslauf schreibt sie
weiterhin bei jedem Lauf; der Push-Lauf schließt die Lücke zwischen zwei
Läufen. Beobachtung: der Lauf committet nur `BEFUND-AKTE.md` und
`data/faktenfrische_befunde_state.json` und heilt sich nicht selbst an, eine
Schleife entsteht nicht.

**Korrektur (#1107):** Die frühere Aussage „am 31.12.2026 baut sich ein
Rückstand von über 100 Seiten auf, den kein Limit abbaut“ war ein Messfehler
desselben Typs (eingefrorener Stand). Auf der Trajektorie ab heute ist der
31.12.2026 ohne Befund.

**Ausfalltoleranz (Entscheidung 06.11.2026: 7 Tage, Hebel Vorlauf).** Gemessen
mit der echten Automatik: an jedem Lauftag wird das Budget aus
`empfohlenes_budget` gewählt, 7-Tage-Ausfall, 46 Starttage (0–45). Ein Ausfall
erzwingt keinen vorherigen Aufbau, weil die Automatik nur den heutigen Rückstand
sieht und keinen künftigen Ausfall.

| Konfiguration | Starttage mit Fristverletzung | Max. Verletzungen je Start |
|---|---|---|
| Sockel 12, Vorlauf 7 (bis 06.11.2026) | 3 (Tag 0, 14, 15) | 11 |
| Sockel 4, Vorlauf 7 | 35 von 46 | 27 |
| **Sockel 4, Vorlauf 14 (Stand 06.11.2026)** | 3 (Tag 0, 1, 2) | 6 |
| Sockel 4, Vorlauf 21 | 3 (Tag 0, 1, 2) | 6 |

Tag 0 ist mit jedem Limit inhärent (5 Verletzungen auch bei Limit 16). Der Vorlauf
allein reicht nicht für Tag 1 und 2 (4 bzw. 1 Verletzung): Dort hilft nur der Sockel
(Sockel 8 mit Vorlauf 14 hält Tag 1–3 ohne Verletzung). Das ist eine offene
Stellschraube für den Herausgeber, kein Fehler der Messung. Der Test
`AusfallToleranzTest` vergleicht seit der Nachmessung unten dieselbe
Bestandslage mit und ohne Ausfall. Die Gegenprobe mit Vorlauf 7 bleibt bestehen.

**Nachmessung 21.12.2026 (176 Artikel):** Im Bestand ohne Ausfall gibt es
keine durch das Simulationsfenster zusätzlich erzeugte Fristverletzung. Mit
Sockel 13 erzeugt ein 7-Tage-Ausfall ab Tag 3 eine zusätzliche YMYL-Fristlücke;
Sockel 14 hält die Starts 3, 10 und 20 auf dem jeweiligen No-Ausfall-Stand.
Die Zusage lautet „keine zusätzlichen Lücken durch den simulierten Ausfall“;
die reale Providerverfügbarkeit ist damit nicht bewiesen. Fachintervalle und
Nachholfristen bleiben unverändert.

**Nachmessung 24.12.2026 (180 Artikel, Freigabe-22):** Re-Queue der
Endredaktion und die neuen Beiträge vom 24.12. verdichteten die Fristen
erneut; Sockel 21 erzeugte beim 7-Tage-Ausfall ab Tag 3 drei zusätzliche
Fristlücken (null ohne Ausfall; Starts 10/20 unberührt). Sockel 22 ist die
kleinste gemessene Untergrenze mit null Zusatzverletzungen auf allen
Starttagen (3, 10, 20); 23–26 ebenso. Freigabe des Betriebers im
Arena-Dialog; Fachintervalle und Nachholfristen bleiben unverändert.

**Nachmessung 23.12.2026 (180 Artikel, Freigabe-21):** Die Reserve-Füllung
(176 → 180 Artikel) verdichtete die Fristen; Sockel 14 erzeugte beim
7-Tage-Ausfall ab Tag 3 sechsundzwanzig zusätzliche Lücken (sechs ohne
Ausfall), Sockel 16/18/20 reichten nicht (18 bzw. 10 bzw. 2). Sockel 21 ist
die kleinste gemessene Untergrenze mit null Zusatzverletzungen auf allen
Starttagen (3, 10, 20). Der Realbetrieb war zeitgleich grün: Deckung 322 %,
„kein Prüftermin reißt bis 2027-04-22“. Freigabe des Betriebers im
Arena-Dialog; Fachintervalle und Nachholfristen bleiben unverändert.

Die Messung vom 20.12.2026 dokumentiert den Vorzustand: Dort gab es acht
bereits bestehende Lücken; Sockel 13 hielt damals die simulierten Ausfälle auf
dem No-Ausfall-Stand. Die geänderte Bestandslage vom Folgetag erfordert Sockel
14 für dieselbe Zusage.

### Nachzug 30.10.2026: Kalender statt Wochenmittel (#912)

Ein Wochendurchschnitt kann keine tägliche Frist beweisen. Die Simulation läuft
daher über **120 echte Kalendertage**, arbeitet nur an cron-Tagen und darf
ein Tagesbudget nicht ansparen. Auswahl und Simulation verwenden denselben
EDF-Schlüssel. Nach jeder Prüfung entsteht aus dem tatsächlichen Prüftag die
nächste Frist; auch diese Folgetermine werden geprüft. Verspätung wird vor
der Arbeit des Tages gemessen, nicht erst danach weggeschrieben.

Die Wache und der Scorecard-Bericht prüfen bei `auto_skalierung: true` das
**empfohlene Budget**, das der Lauf auch verwendet. Der Sockel (4, Stand
06.11.2026) bleibt als Untergrenze sichtbar; das harte Limit (16 seit
04.11.2026) ist die Obergrenze. Die Kalendersimulation bestimmt das Budget;
die Reserve zwischen Plan und Limit ist die Pufferfläche für
Nachfrage-Spitzen. Wächst der Bestand, wächst das empfohlene Budget mit – bis
zum harten Limit. Wird das Limit erreicht, wird C45 rot; dann müssen Takt,
Limit oder Intervall entschieden werden. Das ist der Schließpfad, kein
Dauerzustand. Das ist ein Plan, kein Nachweis erfolgreich ausgeführter
CI-Läufe. Ausfälle und nicht bestandene Prüfungen bleiben eigene, sichtbare
Befunde.

Die Uhrprobe am 04.11.2026 (+97 Tage) bündelte alle 112 Prüftermine in einem
Vollrückstand. Limit 10 konnte diesen nicht binnen der unveränderten
7-Tage-Nachholfrist abbauen. Die Kalenderrechnung benötigt dafür 14 Prüfungen
je Lauf; das Limit 16 lässt zwei Plätze Reserve. Bei etwa 30 Sekunden je Seite
sind das rund acht Minuten innerhalb des unveränderten 25-Minuten-Timeouts.
Eine feste Regression am 09.02.2027 prüft Abbaufrist, Folgefristen und Reserve.

## Prüfdatum ist keine inhaltliche Freigabe (#912)

`faktencheck` beantwortet nur: Wann wurde recherchiert? Es beantwortet nicht:
Sind alle gefundenen fachlichen Mängel entschieden? Deshalb gelten zwei
unabhängige Verträge:

- **F1 – Faktenalter:** Ist die Recherche innerhalb des Risikointervalls?
- **F4 – Fachbefund:** Gibt es noch einen offenen, nicht redaktionell
  entschiedenen Befund? F4 blockiert Publish-Gate und Release-Scorecard über
  denselben Collector `publish_gate.fakten_befund_failures()`.

Befunde liegen dauerhaft unter `fachbefunde` in
`data/faktenfrische_queue.json`. Ein späterer Lauf kann sie ergänzen, aber
nicht durch eine leere Antwort löschen. Die Queue wird atomar ersetzt.
Alt-Befunde aus `laeufe[].befunde` werden beim Lesen migriert; fehlt die
frühere Fassungsbindung, heißen sie `legacy-unbekannt` – sie bleiben offen,
sind aber am heutigen Text entscheidbar (siehe unten).

### Zwei Hashes: warum eine Heilung den Befund nicht mehr sperrt (03.11.2026)

Bis zum 02.11.2026 hing **alles** an `pruef_hash`: Titel, Beschreibung,
Kurzantwort, **Quellen** und Text. Das hatte zwei Folgen, die zusammen den
Bestand dauerhaft rot hielten (Ticket #912):

1. Die Maschine schreibt `quellen` selbst. Jede Quellenpflege änderte damit
   die „Fassung“ – und machte eine bereits dokumentierte Entscheidung
   ungültig. Der Schließpfad wurde durch die eigene Arbeit gelöscht.
2. Wurde ein Text zur Heilung eines Befunds geändert (genau der Zweck des
   Befunds!), passte der alte Hash nicht mehr. Eine Entscheidung über den
   neuen Text konnte den alten Befund **nie** schließen. Am 03.11.2026 standen
   so 21 von 57 Befunden an einem überholten Text, 20 weitere ohne Hash –
   unschließbar, per Konstruktion.

Seit dem 03.11.2026 gilt:

| Hash | Umfasst | Zweck |
|---|---|---|
| `pruef_hash` | Titel, Beschreibung, Kurzantwort, **Quellen**, Text | bindet die KI-Antwort an die vollständige Prüffassung |
| `text_hash` | Titel, Beschreibung, Kurzantwort, **Kerntext** (ohne Quellen, ohne abgeleitete Bildblöcke) | bindet den Befund und die menschliche Entscheidung an die Aussageflächen |

Eine Entscheidung nennt **beides**: `befund_fassung` (welcher Ledger-Eintrag
gemeint ist) und `geprueft_fassung` (welcher Text tatsächlich gelesen wurde).
Quellenpflege öffnet keine Entscheidung; eine Textänderung öffnet sie – dann
muss der Mensch die neue Aussage erneut anschauen. Die Maschine entscheidet
weiterhin nie fachlich.

### Nachzug 07.11.2026: abgeleitete Bildzeilen öffnen nicht mehr (#1098)

`abbildungen_ableiten.py` erzeugt Bildzeile und Unterschrift (`*Abbildung: …*`)
aus Titel, Kurzantwort und Zwischenüberschriften. Der Textpflege-Bot zieht
diese Zeilen nach, wenn sich ein Text ändert. Genau das passierte am
07.11.2026 in `d1e1c4a`: Zwei frisch entschiedene Befunde öffneten sich erneut,
obwohl kein Mensch eine Aussage angefasst hatte – die Maschine öffnete durch
ihre eigene Routinearbeit den Schließpfad.

Seitdem hashen wir den **Kerntext**: Ein abgeleitetes Bild
(`abbildung-merkkarte.svg`, `abbildung-ablauf.svg`) samt der direkt folgenden
Unterschrift zählt nicht zur Aussagefläche. Das ist keine Lockerung –
beide Zeilen tragen nichts, was nicht schon in Titel, Kurzantwort oder Body
steht. Eine handgeschriebene `*Abbildung: …*`-Zeile bleibt Aussage, und jede
echte Textänderung öffnet die Entscheidung weiter.

Alt-Entscheidungen hängen am vollständigen Body (`text_hash_volltext`). Diese
Bindung ist *strenger* als der Kern-Hash und trägt deshalb weiter. Damit sie
auch einen künftigen Bot-Nachzug überlebt, übersetzt sie eine einmalige,
beweisbare Hash-Normalisierung:

```bash
python3 scripts/faktenfrische_befund_ledger.py --fassung-normalisierung          # Trockenlauf
python3 scripts/faktenfrische_befund_ledger.py --fassung-normalisierung --apply  # schreiben
```

Kandidat ist nur, wessen Alt-Hash beim Migrieren **bytegleich** zum Bestand
ist. Geschrieben wird eine reine Hash-Übersetzung unter
`fassung_normalisierungen` – niemals eine fachliche Entscheidung. Ein
erfundenes Ziel schließt nichts (die Wirkung tritt nur ein, wenn `nach` der
heutige Kern-Hash ist), Formfehler sind Werkzeugfehler.

### Maschinenstempel bleibt Maschinenstempel (#1098, 07.11.2026)

`faktencheck` ist das Datum des **echten Laufs** – belegbar im Dossier
(`data/research/artikel/<slug>.json`, Feld `erzeugt`). Eine redaktionelle
Änderung läuft über `lastmod`, nie über `faktencheck`. Ein handgesetztes
Prüfdatum täuscht eine Prüfung vor, die nicht stattgefunden hat; der
Rückfallschutz `test_faktenfrische_996` hält das seit dem 03.11.2026 fest und
stoppt damit das Deploy. Am 07.11.2026 waren sechs Artikel so gestempelt;
die Stempel sind auf den Dossierlauf zurückgesetzt.

### Befund redaktionell schließen (der Schließpfad)

Die Arbeitsliste ist **`BEFUND-AKTE.md`** – erzeugt aus Ledger und
Entscheidungen, mit Befund-ID, Typ, Alter, Fassungsstand, Beanstandung,
Beleg und dem fertigen Befehl. Sie wird vom Bestands-Takt täglich
aktualisiert und als GitHub-Ticket gespiegelt.

1. **Text und Beleg prüfen.** Mangel korrigieren (Zahl belegen oder entfernen,
   Aussage präzisieren) oder den Befund fachlich begründet zurückweisen.
   Keine automatische Textumschrift und keine Schein-Freigabe.
2. **Entscheidung dokumentieren** – eine Zeile, fassungsgebunden:

   ```bash
   python3 scripts/faktenfrische_befund_ledger.py \
     --entscheiden <BEFUND-ID> --von "Frank Hartung" \
     --begruendung "BDEW-Preis entfernt, 6-%-Wert an der Quelle verlinkt"
   ```

   Der Befehl prüft: der Befund ist offen, die ID ist eindeutig, die Seite
   ist lesbar, Person und Begründung (≥ 20 Zeichen) sind vorhanden. Er
   schreibt `data/faktenfrische_entscheidungen.yaml` atomar (Kommentarkopf
   bleibt), bindet an den heutigen `text_hash` und kontrolliert danach
   selbst, dass der Befund wirklich geschlossen ist. Ohne Person und
   Begründung schreibt er **nichts**.

   Übersicht und Stand:

   ```bash
   python3 scripts/faktenfrische_befund_akte.py --schreiben   # Akte + Zustand
   python3 scripts/faktenfrische_befund_ledger.py --wache     # Exit 1 ohne Schließweg
   python3 scripts/faktenfrische_befund_ledger.py --json      # offene Befunde
   ```

3. **Neu messen:** Die Akte neu erzeugen (`--schreiben`), dann
   Publish-Gate/Scorecard (`scripts/release_scorecard.py --live --streng`).
   Erst wenn alle anderen Checks grün sind, endet der Vorgang.

**Frist und Eskalation:** `befunde.frist_tage` (Standard 14) und
`befunde.eskalation_tage` (Standard 21) in `data/agent_reach/faktenfrische.yaml`.
Überschrittene Befunde stehen oben in der Akte und im Scorecard-Ticket als
Eskalation an den Herausgeber. Die Frist senkt keine Schwelle: Ein Befund
blockiert weiter, bis er entschieden ist – sie bestimmt nur, wer wann davon
erfährt.

Ein neues Prüfdatum allein schließt F4 nicht. Ebenso darf ein Mensch die
Entscheidung nicht stellvertretend durch eine Maschine erfinden lassen.
`data/faktenfrische_befunde_state.json` ist das Siegel der Akte (Zahlen für
Ticket und Bericht), `BEFUND-AKTE.md` die Sicht für Menschen – beide aus
derselben Regel.

## Was die Maschine schreiben darf – und was nicht

**Darf sie:** genau zwei Frontmatter-Felder.

```yaml
faktencheck: 2026-09-27
quellen:
  - titel: "BDEW-Strompreisanalyse: Haushaltsstrompreis 2026 bei 37,0 ct/kWh"
    url: "https://www.bdew.de/service/daten-und-grafiken/bdew-strompreisanalyse/"
    herausgeber: "BDEW Bundesverband der Energie- und Wasserwirtschaft"
    datum: "2026-08-21"
```

**Darf sie nicht:** den Artikeltext. Kein Satz, keine Zahl, keine Überschrift.
Fachliche Befunde („Wert X ist überholt“, „Aspekt Y fehlt“) landen in
`FAKTENFRISCHE-REPORT.md`, `data/faktenfrische_queue.json` und – ab
`melden.issue_ab_befunden` – in einem GitHub-Issue. Über Text entscheidet ein
Mensch (KI-Redaktions-Statut).

Ebenfalls tabu: `lastmod`. Ein Faktencheck ist keine inhaltliche
Überarbeitung; ihn als Frische auszuweisen wäre genau die Frische-Inflation,
die am 21.09.2026 abgeschaltet wurde.

### Nur arbeitsbare Seiten belegen Budget (21.12.2026, WF-AFEB / #1350)

Die Auswahl arbeitet nach Frist (Earliest Deadline First,
`edf_schluessel`). Sie darf aber **kein Budget an Seiten vergeben, die dieser
Lauf beweisbar nicht schreiben wird**:

| Klasse | Warum tabu | Wirkung im Lauf |
|---|---|---|
| bytegebundener Reserve-Entwurf (#900/#1230) | die Bytes zertifiziert erst die Reserve-Kette neu | `unangetastet`, kein Schreibvorgang |
| versiegelte YMYL-Freigabe (#826) | den Takt gibt der Review-Termin vor | `unangetastet`, kein Schreibvorgang |

Beide Klassen bleiben in `kandidaten` (Report und Deckungsrechnung sehen sie
weiter), sind aber aus der Fristenordnung für das Budget heraus
(`nicht_arbeitsbar()`, sichtbar als `⏸ kein Budget: <slug> – <grund>` und in
der Kopfzeile als „n nicht arbeitsbar (Siegel/Reserve, kein Budget)").

**Warum das nötig war:** Am 21.12.2026 waren von 22 Budgetplätzen 15 an genau
diese Seiten vergeben (6 Reserve-Entwürfe, 9 versiegelte Freigaben). Die vier
Seiten, die die Release-Scorecard als `F1-faktenfrische` blockierten, standen
am Ende der Fristenordnung und kamen nie dran – die Scorecard konnte deshalb
nie grün werden. Ein Bestand, der nach Frist arbeitet, verhungert am Ende,
wenn der Kopf der Schlange aus Seiten besteht, die niemand arbeiten darf.
Nicht die Intervalle sind dann zu lang, sondern der Vorrat zu klein.

Hintergrund und Beweisführung:
`docs/INCIDENT-2026-12-21-WF-AFEB-RELEASE-SCORECARD-DAUERROT.md`.

## Anti-Halluzination: der doppelte Deckel

Claude bekommt den Artikel und das Dossier und antwortet in JSON. Bevor
irgendetwas geschrieben wird, gilt für **jede** URL:

1. Sie muss **wörtlich im Dossier** stehen (also wirklich abgerufen worden sein).
2. Ihre Domain muss auf der **Allowlist** in `faktenfrische.yaml` liegen
   (amtlich Rang 1, etablierte Instanz Rang 2, Wirtschaftsredaktion Rang 3).

Beides nicht erfüllt → die Quelle wird verworfen, der Befund bleibt ohne Beleg
stehen. Affiliate-Partner (CHECK24, Tarifcheck) sind bewusst **nicht**
belegfähig: Provisionsquelle ≠ Faktenquelle. `--selftest` friert genau diesen
Fall ein (ST3), inklusive einer erfundenen Beispiel-URL.

Die Fachprüfung läuft über den gemeinsamen LLM-Zugang des Blogs
(`scripts/llm_client.py`) mit den bereits etablierten Schlüsseln
`GROQ_API_KEY`, `NVIDIA_API_KEY`, `CLOUDFLARE_API_TOKEN` (+ `CLOUDFLARE_ACCOUNT_ID`)
oder `GEMINI_API_KEY` – alle kostenlos; kostenpflichtige Anbieter gibt es seit
dem 03.10.2026 nicht mehr. Der erste verfügbare Anbieter gewinnt, bei Ausfall rückt der
nächste nach. Ohne jeden Schlüssel läuft alles außer der Fachprüfung; die
Belegkette wird dann deterministisch aus den belegfähigen Fundstellen gebildet.

**Abgrenzung redaktionell versiegelter YMYL-Quellen:** Das jeweils letzte
automatische Dossier ist eine austauschbare Signalsammlung, nicht die Historie
aller früher redaktionell geprüften Quellen. Beim Saison-Entwurf ersetzte die
Prüfung #826 die Pseudoquelle des Automaten durch drei tatsächlich geprüfte
Belege; ihr Siegel bindet Quellen, Text und Prüfprotokoll und ist in
`data/editorial_review_history.jsonl` dokumentiert. Der #823-Regressionstest
prüft daher Siegel **und** zugehörigen Historieneintrag, einschließlich
Gegenproben für veränderte URLs und fehlende Historie. Eine spätere Recherche
mit anderen Treffern darf diese Freigabe nicht überschreiben. Das ändert nichts
am obigen Dossier- und Allowlist-Vertrag für KI-Vorschläge und begründet keine
neue menschliche Prüfung.

> **Korrektur 02.10.2026:** Die frühere Browser-Brücke über ein geteiltes
> Fremdkonto ist ersatzlos entfernt – sie wurde im Betrieb nie genutzt, die
> Fachprüfung war damit dauerhaft „übersprungen".
>
> **Seit 03.10.2026** hält das Transportweg-Gate diese Bauweise generell
> draußen: `scripts/ki_transportweg.py` Regel **T5** verbietet jede
> Browser-Brücke und jedes UI-Scraping (auch das von ChatGPT) in Skripten
> **und** Workflows, Regel **T9** verlangt, dass dieser Workflow mindestens
> zwei kostenlose Schlüssel durchreicht – damit ein leeres Tageskontingent
> die Fachprüfung nicht erneut still ausfallen lässt. Tests:
> `scripts/tests/test_ki_transportweg.py`, Runbook:
> `docs/ANLEITUNG-KI-TRANSPORTWEG.md`.

## Was der Leser sieht

`layouts/_partials/ff_quellen_box.html` rendert am Artikelende die Box
**„Quellen & Faktenstand“** mit nummerierten Belegen. Liegt für einen
manuellen Nachtrag `recherchiert_am` vor, zeigt die Box dieses Datum je
Quelle und den bisherigen allgemeinen Faktencheck getrennt. Ohne Einzelstempel
bleibt die bisherige Anzeige des Recherchezeitpunkts erhalten.

Dieselben Quellen gehen als `citation` in das Article-JSON-LD. Ein belegtes
Quellen-Publikationsdatum `datum` wird dort als `datePublished` ausgegeben –
nicht das Recherche- oder Faktencheckdatum. `sdDatePublished` bezeichnet laut
[Schema.org](https://schema.org/sdDatePublished) die Veröffentlichung der
strukturierten Daten selbst und wird ohne belegten Zeitpunkt nicht ausgegeben.

Ohne `quellen:` rendert nichts. Kein leerer Kasten, kein Platzhalter.

## Befehle

```bash
python3 scripts/faktenfrische.py                 # Trockenlauf + Report
python3 scripts/faktenfrische.py --apply         # Belege schreiben
python3 scripts/faktenfrische.py --neu --apply   # nur neue Artikel
python3 scripts/faktenfrische.py --scope pillar --apply   # nur Ratgeberseiten
python3 scripts/faktenfrische.py --scope posts --apply    # nur Blogartikel
python3 scripts/faktenfrische.py --file content/posts/<slug>/index.md
python3 scripts/faktenfrische.py --offline       # ohne Netz: nur GEO-Reife
python3 scripts/faktenfrische.py --selftest      # eingefrorene Fälle + uhrfeste Wirkungsprobe
npm run test:faktenfrische                       # Selbsttests + Offline-Regressionen
npm run faktenfrische                            # = Trockenlauf
python3 scripts/selftest_clock.py --trap scripts/faktenfrische.py --offset 97
python3 scripts/selftest_clock.py --trap scripts/faktenfrische.py --offset 1461
```

Der Selbsttest klebt nicht am Kalender: Er läuft unter einem eingefrorenen
Testdatum, baut Fixtures relativ dazu und stempelt Dateialter absolut. Der
Schreibpfad nimmt den Stichtag als Parameter; eine harte Jahreszahl in einer
`faktencheck:`-Erwartung wäre eine Zeitbombe. Details und der
Regressionstest stehen in `scripts/FAKTENFRISCHE.md` sowie
`scripts/tests/test_faktenfrische_uhrfest.py`.

Exit-Codes: `0` gelaufen · `1` offene Befunde (nur `--strict`) ·
`2` Selbsttest/Konfiguration rot (nichts geschrieben) · `3` keine Quelle
erreichbar · `4` KI-Fachprüfung unvollständig · `5` mindestens eine Seite
brach ab (Queue, Report und Ledger sind geschrieben).

## Wenn ein Lauf abbricht (#984, 01.11.2026)

Der Lauf vom 31.10.2026 schrieb eine Seite, verlor danach seine Buchhaltung
(`KeyError: _faellig`), und **Queue, Report und Ledger fielen mit ihm aus**.
Übrig blieben ein Dossier mit fünf belegten Befunden und ein Alarm, der nur
den letzten Schritt nannte. Drei Konsequenzen gelten dauerhaft:

1. **Seiten sind isoliert.** Eine Seite prüfen, schreiben und bilanzieren ist
   eine Einheit (`verarbeite_seite`). Wirft sie, steht sie mit Ursache unter
   „Abgebrochene Seiten“ in Report und Queue, der Lauf macht weiter und endet
   mit **Exit 5**. Kein stiller Teilerfolg: Der Ausfall bleibt rot.
2. **Neuladen löscht keine Buchhaltung.** `_faellig`, `_geo` und `bereich`
   sind Lauf-Wissen, nicht Datei-Wissen. Die geschriebene Fassung wird
   getrennt zurückgegeben (`fassung_nach_schreiben`) und ersetzt den
   Lauf-Datensatz nicht. Der Selbsttest friert den Fall ein (ST8).
3. **Die Meldung nennt die Ursache.** Der Workflow schreibt das Protokoll in
   `faktenfrische-lauf.log` (Artefakt + Step-Summary) und übersetzt den
   Exit-Code in der letzten Zeile in Klartext. Wer ein Ticket liest, muss
   nicht raten und kein fremdes Blob-Log laden.

**Nachlese.** Befunde, die nur im Dossier stehen, holt
`python3 scripts/faktenfrische_befund_ledger.py --nachlese --apply` ins
Ledger – idempotent, ohne erfundene Fassung und ohne je einen Befund zu
schließen. Der Bestands-Workflow fährt sie nach jedem Lauf, auch nach einem
Abbruch.

## GEO-Reife

Jeder Lauf bewertet nebenbei jeden Artikel auf sechs Merkmale, die
Antwortmaschinen brauchen: Kurzantwort, FAQ-Abschnitt, Belegkette, konkrete
Zahlen, Tabelle, Prüfdatum. Der Durchschnitt und die häufigsten Lücken stehen
im Report – das ist die Redaktions-Landkarte für den nächsten Ausbau.

## Pflege

- **Quartalsweise:** Feeds in `faktenfrische.yaml` prüfen (Kanal-Störungen
  stehen in jedem Dossier unter „Kanal-Störungen“).
- **Neue Themenwelt:** Block unter `themenwelten:` ergänzen – ohne Eintrag
  greift `standard:`.
- **Neue Belegquelle:** nur nach Prüfung in `quellen_allowlist` aufnehmen und
  den Rang begründen. Die Allowlist ist der einzige Schutz davor, dass eine
  Werbeseite zum „Beleg“ wird.


## Betriebsnachtrag 10.11.2026 – Kapazität mit realem Bestand nachgemessen

Die vollständige Regression mit **126 Artikeln** deckte zwei Randfälle auf, die
mit dem früheren Sockel 4 nicht mehr abgesichert waren: Ein siebentägiger
Ausfall ab Tag 10 ließ zwei YMYL-Fristen um je einen Tag reißen; der
+97-Tage-Vollrückstand benötigte das gesamte Limit 16 und ließ damit keine
Reserve. Das war kein fachlicher Befund zu den Artikeln, sondern ein
Betriebs-/Kapazitätsfehler.

Die SSOT (`data/agent_reach/faktenfrische.yaml`) ist nachgemessen:

- **Sockel 10** ist die kleinste gemessene Untergrenze für den erweiterten Bestand vom 18.11.2026, die einen siebentägigen
  Ausfall bei Start an Tag 3, 10 oder 20 mit der echten Automatik ohne
  Fristverletzung übersteht.
- **Hartes Limit 19** lässt im Vollrückstand zwei Plätze über dem gemessenen
  Bedarf von 17 (Nachmessung vom 14.11.2026 mit 132 Artikeln, davon 131 mit
  Frist; `scripts/tests/test_faktenfrische_kapazitaet.py`). Das Limit ist
  eine Obergrenze für Rückstände, nicht das tägliche Normalbudget.
  Bis zum 14.11.2026 galt Limit 18 bei einem gemessenen Bedarf von 16
  (Messung vom 10.11.2026 mit 126 Artikeln).
- **Der Tag des Vollrückstands wird aus dem Bestand gerechnet**, nicht mehr
  als festes Datum geführt: späteste Frist im Bestand plus Nachholfrist
  (`faktenfrische_kapazitaet.vollrueckstand_stichtag`). Ein festes Datum
  beschreibt nur so lange einen Vollrückstand, bis die nächste Seite
  geprüft wird; danach liegt deren neue Frist hinter dem Datum, und der
  Test misst etwas anderes, als sein Name sagt. Steigt der Bedarf auf das
  Limit, meldet der Test die aufgebrauchte Reserve – nach heutiger
  Messung ab 144 Seiten mit Frist.
- Intervalle, Publikationstakt, Vorlauf 14, Mindestdeckung und menschliche
  Fachfreigaben bleiben unverändert.
- Eine Gegenprobe mit dem früheren Sockel 4 bleibt im Regressionstest rot;
  so kann die Betriebsanpassung nicht später unbemerkt zurückgenommen werden.

Nachweise:

```bash
python3 -m unittest \
  scripts.tests.test_faktenfrische_kapazitaet.RepoZustandTest.test_kadenz_deckt_den_bestand \
  scripts.tests.test_faktenfrische_kapazitaet.RepoZustandTest.test_vollrueckstand_nach_97_tagen_behaelt_reserve \
  scripts.tests.test_faktenfrische_kapazitaet.AusfallToleranzTest -v
python3 scripts/faktenfrische_kapazitaet.py --wache --json
```

Die tägliche Faktenfrische-Wache misst den Vertrag weiterhin live; bei
Unterdeckung wird kein Siegel erteilt, sondern der vorhandene deduplizierte
Schließpfad ausgelöst. Die volle Regression läuft bei Änderungen an `scripts/**`,
`data/**`, Content und Workflows.
