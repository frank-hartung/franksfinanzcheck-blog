# BEFUND-AKTE – offene Fachbefunde der Faktenfrische

_Stand 2027-01-01 · erzeugt von `scripts/faktenfrische_befund_akte.py` · Quelle: `data/faktenfrische_queue.json` + `data/faktenfrische_entscheidungen.yaml` (eine Regel, zwei Leser)._

**828 offene Befunde auf 139 Seiten · davon 65 Live-Seiten mit 247 Befunden · ältester 63 Tage · Frist 14 Tage.**

| Kennzahl | Wert |
|---|---|
| Offene Befunde | 828 |
| Seiten betroffen | 139 (davon live: 65) |
| Text seit dem Befund geändert | 414 |
| Altbestand ohne Fassungs-Hash | 13 |
| Nicht entscheidbar (Seite fehlt) | 0 |
| Entfallen (Beitrag entfernt, s. data/faktenfrische_entfernt.yaml) | 3 |
| Über der Frist (14 Tage) | 420 |
| In Eskalation (21 Tage) | 313 |

> 🤖 **KI-Autopilot aktiv (seit 06.12.2026) – hier ist nichts für dich zu tun.** `scripts/f4_autopilot.py` arbeitet diese Liste täglich ab (Workflow „Faktenfrische (Bestand)“, Entscheider „KI-Autopilot“). Die Anleitung unten gilt nur, wenn du freiwillig selbst entscheiden willst oder in `data/betriebsmodell.yaml` den Altmodus einschaltest.

## So schließt du einen Befund (freiwillig)

1. **Text und Beleg prüfen.** Mangel korrigieren (Zahl belegen oder entfernen, Aussage präzisieren) oder den Befund fachlich begründet zurückweisen. Der KI-Autopilot korrigiert nur minimal (streichen, abschwächen, als Beispiel kennzeichnen) und erfindet nie Zahlen oder Quellen.
2. **Entscheidung dokumentieren** (eine Zeile, bindet an den heutigen Text und an genau diesen Befund):

   ```bash
   python3 scripts/faktenfrische_befund_ledger.py --entscheiden <BEFUND-ID> --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
   ```

3. **Akte und Messung nachziehen:**

   ```bash
   python3 scripts/faktenfrische_befund_akte.py --schreiben
   python3 scripts/release_scorecard.py --live --streng
   ```

Ein neues `faktencheck`-Datum schließt **keinen** Befund (F4 ≠ F1). Und: Ein Befund ist an den **Text** gebunden, nicht an die Quellen – eine automatische Quellenpflege öffnet keine erledigte Entscheidung, eine Textänderung dagegen schon.

> **Wichtig – betrifft 427 von 828 Befunden** (in der Tabelle als Fassung markiert): Der Text ist seit dem Befund bereits geändert worden (Heilung) oder stammt aus dem Altbestand. Die Entscheidung bezieht sich ausdrücklich auf den HEUTIGEN Text – bitte diesen lesen, nicht den alten Befund abnicken. Im KI-Autopilot prüft genau das `scripts/f4_autopilot.py` am heutigen Text.

## Seiten

### `2026-08-21-mietwagen-buchen-ohne-kaution-fallen-urlaub` · **LIVE** (blockiert) · Risikoklasse standard · 6 Befund(e)

Datei: `content/posts/2026-08-21-mietwagen-buchen-ohne-kaution-fallen-urlaub/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `86eddc83fca5e493c162` | luecke | 33 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Aussage, dass die Kaution 3 bis 21 Werktage blockiert bleibt, ist nicht belegt. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |
| `53c3fde8e986e6560890` | luecke | 63 T | Altbestand ohne Fassungs-Hash – am heutigen Text prüfen | Die Behauptung, dass Flughafen‑Mietstationen 15 %‑25 % teurer sind, wird von der Verbraucherzentrale nicht bestätigt. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |
| `89adecebaae75c147402` | luecke | 63 T | Altbestand ohne Fassungs-Hash – am heutigen Text prüfen | Die Aussage, dass eine „Zero‑Excess“-Option die Kaution komplett auf 0 € senkt und dafür 5 €‑12 € pro Tag kostet, wird von der Verbraucherzentrale nicht belegt. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |
| `a1a269b73a1b9c2dfc88` | luecke | 63 T | Altbestand ohne Fassungs-Hash – am heutigen Text prüfen | Der Hinweis, dass eine Vollkasko ohne Selbstbeteiligung nur 3 €‑8 € pro Tag mehr kostet, fehlt in den Angaben der Verbraucherzentrale. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |
| `05e3dbf0f37f5fb46154` | luecke | 2 T | Text unverändert seit dem Befund | Die Verbraucherzentrale rät zu einem Schutz ohne Selbstbeteiligung. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |
| `d7d9a3388c4986ef49b9` | luecke | 2 T | Text unverändert seit dem Befund | Versichert ist nur, wer im Mietvertrag als Fahrer steht. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 86eddc83fca5e493c162 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 53c3fde8e986e6560890 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 89adecebaae75c147402 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a1a269b73a1b9c2dfc88 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 05e3dbf0f37f5fb46154 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d7d9a3388c4986ef49b9 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-08-12-preisgarantie-gas-so-sicherst-du-dir-guenstige-tarife-fuer-2026` · **LIVE** (blockiert) · Risikoklasse standard · 8 Befund(e)

Datei: `content/posts/2026-08-12-preisgarantie-gas-so-sicherst-du-dir-guenstige-tarife-fuer-2026/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `30caa57be394afb62947` | luecke | 61 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Für den angeführten BDEW-Durchschnittspreis von 11,93 Cent/kWh fehlt in den Recherche-Fundstellen ein entsprechender Beleg. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `32a3ea879f2cf126b3a7` | luecke | 61 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Der Artikel lässt den in der Quelle explizit genannten Regulierungsrahmen der 'Unternehmenspflichten' unerwähnt, der für den Schutz der Verbraucher beim Anbieterwechsel zentral ist. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `c583efe1ce02df3ca2d7` | luecke | 61 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die im Artikel genannte Ersparnis-Berechnung der Bundesnetzagentur für Januar 2026 (360 €) wird durch die allgemeine Übersichtsseite der Behörde nicht gestützt. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `58c4402b0ff3bc45d5cc` | luecke | 30 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die genannten Sonderkündigungsrechte bei einseitiger Preiserhöhung werden in den bereitgestellten Quellen nicht behandelt. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `5a33a73fefff74aa0a57` | luecke | 30 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Keine Quelle aus den bereitgestellten URLs bestätigt die Pflicht zur ein‑monatigen Vorabinformation bei Preisänderungen für Haushaltskunden. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `d6ae25dfbe5a1b2f622d` | luecke | 30 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Keine der angegebenen Quellen erklärt die Funktionsweise von Pakettarifen und die mögliche Verfall‑Risiken bei Unterverbrauch. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `5510ff45348f8ed3626e` | luecke | 0 T | Text unverändert seit dem Befund | Der Artikel behauptet, es gebe eine Gaspreisgarantie 2026. | – |
| `b0216d07aca92fc9f048` | luecke | 0 T | Text unverändert seit dem Befund | Empfehlungen der Verbraucherzentrale werden genannt, jedoch fehlt ein passender Beleg. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 30caa57be394afb62947 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 32a3ea879f2cf126b3a7 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c583efe1ce02df3ca2d7 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 58c4402b0ff3bc45d5cc --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 5a33a73fefff74aa0a57 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d6ae25dfbe5a1b2f622d --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 5510ff45348f8ed3626e --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden b0216d07aca92fc9f048 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-08-24-preisgarantie-gas-so-schuetzt-du-dich-vor-preisspruengen` · **LIVE** (blockiert) · Risikoklasse standard · 9 Befund(e)

Datei: `content/posts/2026-08-24-preisgarantie-gas-so-schuetzt-du-dich-vor-preisspruengen/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `252413dcc16cea146beb` | luecke | 61 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Der Artikel behauptet, dass eine Preisänderung meist einen Monat vorher angekündigt werden muss, ohne dafür eine Quelle anzugeben. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `48a0a962046c8315270e` | praezision | 61 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Behauptung, dass eine Preisgarantie einen Teil des Risikos auf den Anbieter überträgt und dafür ein höherer Startpreis üblich ist, fehlt eine konkrete Quelle und bleibt vage. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `9326152f4d788cff56bd` | praezision | 61 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Aussage, dass man „in der Regel“ zum Zeitpunkt der Preisänderung Sonderkündigungsrecht hat, ist unpräzise und wird nicht durch eine konkrete Regelung belegt. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `d215addd22dea72c44df` | luecke | 61 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Angabe, dass die Verbraucherzentrale etwa 6 % weniger Heizenergie pro Grad niedrigerer Raumtemperatur nennt, fehlt eine Quellenangabe. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `98d628db587d892c4b1b` | luecke | 30 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Keine Quelle belegt, dass für die Grundversorgung strengere Regeln nach § 5 StromGVV/GasGVV gelten. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `ae5c1cc959922995cf1b` | luecke | 30 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Keine Quelle belegt, dass beim Lieferantenwechsel der technische Anschluss unverändert bleibt und bei Verzögerung Grund‑ oder Ersatzversorgung greift. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `499a8e4150ec9068361e` | luecke | 0 T | Text unverändert seit dem Befund | Die Aussage, dass eine Preisgarantie ausschließlich die im Vertrag genannten Preisteile schützt, wird nicht durch die angegebenen Quellen belegt. | – |
| `7eec4b8800b6124c8bb9` | luecke | 0 T | Text unverändert seit dem Befund | Der Anteil von bis zu 70 % des Gaspreises durch Netzentgelte, Steuern und Abgaben wird angegeben, jedoch fehlt in den aktuellen Quellen die entsprechende Angabe. | – |
| `859d1f67986bdc50a14e` | luecke | 0 T | Text unverändert seit dem Befund | Für die Grundversorgung wird eine sechs‑Wochen‑Frist vor Preisänderungen gefordert – die genannte Frist ist in den verfügbaren Quellen nicht nachweisbar. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 252413dcc16cea146beb --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 48a0a962046c8315270e --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 9326152f4d788cff56bd --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d215addd22dea72c44df --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 98d628db587d892c4b1b --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ae5c1cc959922995cf1b --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 499a8e4150ec9068361e --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 7eec4b8800b6124c8bb9 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 859d1f67986bdc50a14e --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-09-07-heizkosten-senken-mit-diesen-strategien-sparst-du-sofort` · **LIVE** (blockiert) · Risikoklasse standard · 6 Befund(e)

Datei: `content/posts/2026-09-07-heizkosten-senken-mit-diesen-strategien-sparst-du-sofort/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `3f0a88ede9d44ee910cb` | luecke | 60 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Es fehlt der Hinweis auf das offizielle Beschwerdeportal der Bundesnetzagentur, über das Verbraucher Probleme mit Anbietern direkt melden können. | – |
| `51e259fd2d8582e774f7` | luecke | 60 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Der Ratgeber versäumt es, bei der Tarifprüfung auf die behördlichen Schlichtungsverfahren hinzuweisen, die Verbrauchern bei Streitigkeiten mit Energieversorgern zur Verfügung stehen. | – |
| `55f8eeedc587cf0895ee` | luecke | 60 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Der Artikel erwähnt keine behördlichen Informationsquellen wie das Verbraucher-Radar, das Transparenz über den Energiemarkt und Verbraucherschutzthemen bietet. | – |
| `9b34ec7151fd56fed6e7` | luecke | 0 T | Text unverändert seit dem Befund | Die Verbraucherzentrale nennt rund 6 % weniger Heizenergie pro Grad als Faustwert im Modellfall; das ist ein Modellwert. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `b2910b8e827e89209eec` | luecke | 0 T | Text unverändert seit dem Befund | Der Verbraucherservice Energie der Bundesnetzagentur nimmt Anfragen und Beschwerden entgegen. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `e99defc40b999db32d7e` | luecke | 0 T | Text unverändert seit dem Befund | Ein Abschlag von 130 € macht den Tarif nicht günstiger; das ist ein Modellwert. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3f0a88ede9d44ee910cb --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 51e259fd2d8582e774f7 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 55f8eeedc587cf0895ee --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 9b34ec7151fd56fed6e7 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden b2910b8e827e89209eec --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e99defc40b999db32d7e --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-09-20-gasrechnung-senken-so-bereitest-du-dich-im-spaetsommer-vor` · **LIVE** (blockiert) · Risikoklasse standard · 5 Befund(e)

Datei: `content/posts/2026-09-20-gasrechnung-senken-so-bereitest-du-dich-im-spaetsommer-vor/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `6fdf31c3b68b6122bd0d` | praezision | 60 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die pauschale Formulierung, dass bei zentraler Heizung der Vermieter oder die Eigentümergemeinschaft den Anbieter wählt, ist zu ungenau und nicht belegt. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `3e614db9d9c92d351e18` | praezision | 0 T | Text unverändert seit dem Befund | „Der Tarif kann völlig richtig sein. Trotzdem kommt eine Nachzahlung, wenn die Abschläge zu niedrig waren.“ – keine quantitative Untermauerung. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `589f576ccdaaca917b06` | praezision | 0 T | Text unverändert seit dem Befund | „Bei einer Zentralheizung im Mehrfamilienhaus läuft der Gasvertrag häufig über den Vermieter oder die Eigentümer.“ – ungenaue Angabe ohne Daten oder Quellen. | – |
| `722a160a215d8ee2b8e7` | praezision | 0 T | Text unverändert seit dem Befund | „Eine Abschlagssenkung spart nichts; sie kann eine Nachzahlung vergrößern.“ – pauschale Aussage ohne Nachweis. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `a6dca04512f9a10fc936` | luecke | 0 T | Text unverändert seit dem Befund | Bei 18.000 kWh sind 1 Cent pro kWh bereits 180 € im Jahr; das ist ein Beispielwert. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 6fdf31c3b68b6122bd0d --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3e614db9d9c92d351e18 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 589f576ccdaaca917b06 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 722a160a215d8ee2b8e7 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a6dca04512f9a10fc936 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-10-02-gasabschlag-berechnen-so-planst-du-die-heizsaison-richtig` · **LIVE** (blockiert) · Risikoklasse standard · 8 Befund(e)

Datei: `content/posts/2026-10-02-gasabschlag-berechnen-so-planst-du-die-heizsaison-richtig/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `04e40219cb4ff593b415` | praezision | 59 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Angabe, dass Anbieter den Abschlag auf elf oder zwölf Raten verteilen, ist ohne Beleg ungenau, da die Ratenzahl vertraglich variieren kann. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `2d01dc2629ad9c81f569` | luecke | 59 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Aussage, dass die Grundversorgung fast immer der teuerste Tarif ist, wird nicht durch eine Quelle belegt. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `799c93c89a10fc3cf267` | luecke | 59 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Das Sonderkündigungsrecht bei Preiserhöhungen im Winter wird genannt, ohne regulatorische Grundlage zu nennen. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `1779a7cc061ccc054a53` | praezision | 29 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Superlativ, dass Grundversorgung „fast sicher im teuersten Tarif des Marktes“ liegt, ohne Messdaten. | – |
| `2eaf11bd229f7172ddeb` | luecke | 29 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Behauptung, dass Grundversorgung häufig teurer ist, wird nicht durch die angegebenen Quellen gestützt. | – |
| `753d85e326de7fc00df0` | luecke | 29 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Angabe zum Sonderkündigungsrecht nach § 41 Abs. 3 EnWG fehlt eine Quelle. | – |
| `cd9dc1437a57dc410aa6` | luecke | 29 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Keine Quelle belegt, dass ein monatliches Zählerstand‑Ablesen ausreichend ist. | – |
| `c4b06582dc54864914fa` | praezision | 0 T | Text unverändert seit dem Befund | Ein kleiner Abschlag macht dein Gas nicht billiger. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 04e40219cb4ff593b415 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 2d01dc2629ad9c81f569 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 799c93c89a10fc3cf267 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1779a7cc061ccc054a53 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 2eaf11bd229f7172ddeb --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 753d85e326de7fc00df0 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden cd9dc1437a57dc410aa6 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c4b06582dc54864914fa --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-10-02-weihnachten-budget-planen-ohne-schulden-durch-die-feiertage` · **LIVE** (blockiert) · Risikoklasse standard · 9 Befund(e)

Datei: `content/posts/2026-10-02-weihnachten-budget-planen-ohne-schulden-durch-die-feiertage/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `58f03a64adaaf8125959` | praezision | 59 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Während der Artikel vor hohen Kosten für Festmenüs warnt, liegt die Preissteigerung bei Nahrungsmitteln laut Destatis im Oktober 2026 bei lediglich +0,4 % und damit deutlich unter der allgemeinen Inflation. | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |
| `a7f5f01ef15a38839a0d` | praezision | 59 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Pauschale für 'Anreise und Mobilität' (10 % des Budgets) berücksichtigt nicht die überdurchschnittliche Preissteigerung bei Energie von +14,9 %, die Fahrtkosten im Vergleich zum Vorjahr massiv verteuern kann. | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |
| `bcc2bdf06220d5097133` | luecke | 59 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Modellrechnung für das Weihnachtsbudget (600 €) lässt die aktuelle Teuerungsrate unberücksichtigt. Laut Statistischen Bundesamt liegt die Inflationsrate im Oktober 2026 bei +2,8 %, was als Referenzwert für die Budgetplanung zum Vorjahr fehlt. | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |
| `0d3a66e46cf1582223b3` | luecke | 29 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Keine Quelle für die „Drittel‑Regel“ (Fest, Tagesgeld, Schulden) | – |
| `1b5e7d775f46dd8c289b` | luecke | 29 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Keine Quelle für die Angabe, dass eine vierköpfige Familie mehrere hundert Euro ausgibt | – |
| `762d9fca4959597198f7` | praezision | 29 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Unpräzise Preisbehauptung zu Einkauf im November vs. 22. Dezember ohne Datenbasis | – |
| `0e8700198654b79cceea` | luecke | 0 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Spielzeug und Technik sind im November am billigsten, rund um die großen Aktionstage | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |
| `3f8a93ad50cbf2a330dc` | luecke | 0 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Inflation lag im Oktober 2026 bei +2,8 %, Nahrungsmittel verteuerten sich mit +0,4 % deutlich schwächer, Energie dagegen mit +14,9 % stark | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |
| `aa69f9e90775868c2304` | luecke | 0 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Viele Banken nehmen dafür mehr als zwölf Prozent Zinsen | – |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 58f03a64adaaf8125959 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a7f5f01ef15a38839a0d --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden bcc2bdf06220d5097133 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 0d3a66e46cf1582223b3 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1b5e7d775f46dd8c289b --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 762d9fca4959597198f7 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 0e8700198654b79cceea --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3f8a93ad50cbf2a330dc --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden aa69f9e90775868c2304 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-10-12-waermepumpe-vs-gasheizung-2026-so-entscheidest-du-richtig` · **LIVE** (blockiert) · Risikoklasse standard · 5 Befund(e)

Datei: `content/posts/2026-10-12-waermepumpe-vs-gasheizung-2026-so-entscheidest-du-richtig/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `34e4bb2acfa235699da5` | luecke | 59 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Der Artikel erwähnt keinen regulatorischen Rahmen (z. B. Bundesnetzagentur) obwohl diese Institution für Strom‑ und Gasmärkte zuständig ist. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `42b9d842341d892d42d0` | luecke | 59 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Angaben zu staatlichen Zuschüssen (bis zu 70 %) und deren Auswirkung auf den Eigenanteil fehlen eine Quellenangabe. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `866d8b711dc2de369444` | luecke | 59 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Hinweis, dass ein spezieller Stromtarif für Wärmepumpen die Kosten senkt, wird nicht durch eine Quelle belegt. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `bd4c46a336f33a639f05` | luecke | 59 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Preisannahmen für Strom (30 ¢/kWh), Gas (10 ¢/kWh) und CO₂‑Aufschlag (5 ¢/kWh) werden ohne belegbare Daten präsentiert. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `e76768fdef3ef5afa026` | luecke | 59 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die behauptete Amortisationsdauer von 10‑12 Jahren für eine Wärmepumpe basiert auf einer Modellrechnung ohne nachweisbare Quelle. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 34e4bb2acfa235699da5 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 42b9d842341d892d42d0 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 866d8b711dc2de369444 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden bd4c46a336f33a639f05 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e76768fdef3ef5afa026 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-08-21-haushaltsbuch-fuehren-app-excel-oder-papier` · **LIVE** (blockiert) · Risikoklasse standard · 6 Befund(e)

Datei: `content/posts/2026-08-21-haushaltsbuch-fuehren-app-excel-oder-papier/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `9eb9a90899cc8ca66020` | luecke | 58 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Sparpotenzial‑Beispiele (z. B. DSL‑Tarifwechsel von 44 € auf 24 €) enthalten konkrete Zahlen ohne Quellenangabe. | – |
| `b4bd085bc84a6131b644` | luecke | 58 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Behauptung, dass 60 % der Haushalte in Deutschland ihr Geld nicht nachverfolgen, wird mit einer Auswertung der Stiftung Warentest angegeben, jedoch fehlt ein entsprechender Nachweis. | – |
| `baed76dc211bd15dd46f` | praezision | 58 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Versprechen, dass ein Haushaltsbuch „schnell“ zeigt, welche Posten sich lohnen, ist nicht quantifiziert und fehlt an konkreten Evidenzangaben. | – |
| `d7c3cfb422310cf26ca6` | praezision | 58 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Aussage, dass die 50‑30‑20‑Regel für ein Nettoeinkommen von 2.500 € realistisch sei, wird ohne Hinweis auf regionale Unterschiede oder empirische Daten präsentiert. | – |
| `3fb91ad1e24531f1b5d1` | luecke | 10 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Der für App-Anbieter relevante Regulierungsrahmen (Zulassungspflicht für Kontoinformationsdienste) wird erwähnt, aber nicht durch die BaFin-Quelle belegt. | – |
| `cd40b4a0eea8a19acc9d` | luecke | 10 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Angabe, dass Lebenshaltungskosten oft über 50 % des Nettoeinkommens liegen, ist ein unbelegtes Marktdatum. | [Quelle](https://www.bundesbank.de/de/presse/pressenotizen) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 9eb9a90899cc8ca66020 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden b4bd085bc84a6131b644 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden baed76dc211bd15dd46f --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d7c3cfb422310cf26ca6 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3fb91ad1e24531f1b5d1 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden cd40b4a0eea8a19acc9d --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-08-24-mehr-freiheit-durch-verzicht-clevere-frugalismus-tipps` · **LIVE** (blockiert) · Risikoklasse standard · 4 Befund(e)

Datei: `content/posts/2026-08-24-mehr-freiheit-durch-verzicht-clevere-frugalismus-tipps/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `3fe383f6d452737f66f2` | praezision | 58 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die im Teaser und Text genannten monatlichen Ersparnisse von 350 € bis 600 € werden als Marktfakten ohne Quellenbeleg oder methodische Herleitung (z. B. Referenzhaushalt des Statistischen Bundesamtes) angeführt. | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |
| `7bba759bbb4ca14c7f35` | luecke | 58 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Der Ratgeber empfiehlt Tarifwechsel bei Energie zur Kostensenkung, verschweigt aber den aktuellen Markttrend massiv steigender Energiepreise (+14,9 %), was die Kalkulation der 50-Prozent-Fixkostenquote gefährdet. | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |
| `e8e32a383b6f803cc8d4` | veraltet | 58 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Einschätzung zur Inflation ist unpräzise: Die aktuelle Inflationsrate liegt laut Destatis bei +2,8 % (Oktober 2026), wodurch die genannten Tagesgeldzinsen von 0,5 % bis 1,5 % den Wertverlust deutlich weniger ausgleichen als suggeriert. | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |
| `efa222efbc6799636a7f` | praezision | 10 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Einsparungen werden als Fakten ('Typische Ersparnis') statt als Modellannahmen deklariert; die zugrunde liegenden Referenzwerte fehlen in der genannten Quelle. | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3fe383f6d452737f66f2 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 7bba759bbb4ca14c7f35 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e8e32a383b6f803cc8d4 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden efa222efbc6799636a7f --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-09-04-finanzielle-freiheit-erreichen-denke-dich-reich` · **LIVE** (blockiert) · Risikoklasse standard · 5 Befund(e)

Datei: `content/posts/2026-09-04-finanzielle-freiheit-erreichen-denke-dich-reich/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `20c08cb650ef6e24af64` | luecke | 57 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Der Ratgeber vernachlässigt bei der Kalkulation der Sparfähigkeit die massive Preissteigerung bei Energie (+14,9 %), die das Budget für monatliche Sparraten erheblich belastet. | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |
| `6aafb23c0c6dbb06ce3b` | veraltet | 57 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die im Rechenbeispiel zur Realrendite genutzte Inflationsrate von 2 % ist veraltet; die vorläufige Rate für Oktober 2026 beträgt laut Statistischem Bundesamt 2,8 %. | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |
| `37e0b592433e2bbbd9c7` | praezision | 10 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Angabe einer TER von 0,15 % für einen MSCI ACWI ist ein konkreter Marktwert, der weder durch die Fundstellen belegt noch als rein fiktive Modellannahme ausreichend isoliert ist. | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |
| `8b7142bcd60f15b3e6ce` | luecke | 10 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die genannten Inflationsdaten für Oktober 2026 (2,8 % Gesamt, 14,9 % Energie) werden durch die allgemeine Übersichtsseite nicht gestützt; zudem liegt das im Beleg genannte Abrufdatum (August 2026) vor dem Berichtszeitraum (Oktober 2026). | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |
| `a755f8339b5f0d339cba` | luecke | 10 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Für den Referenzwert zur Risikoreduktion nach 15 Jahren fehlt die Nennung eines Absenders oder einer statistischen Basis (z. B. historisches Renditedreieck). | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 20c08cb650ef6e24af64 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 6aafb23c0c6dbb06ce3b --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 37e0b592433e2bbbd9c7 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 8b7142bcd60f15b3e6ce --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a755f8339b5f0d339cba --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-09-07-frugalismus-tipps-mehr-freiheit-durch-bewussten-konsum` · **LIVE** (blockiert) · Risikoklasse standard · 5 Befund(e)

Datei: `content/posts/2026-09-07-frugalismus-tipps-mehr-freiheit-durch-bewussten-konsum/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `24f05ddc03ffdd50118f` | praezision | 57 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Kalkulation der Fixkostenersparnis bei Energie (Strom/Gas) ist unpräzise, da sie den aktuellen Preisanstieg von +14,9 % bei Energieprodukten nicht einbezieht. | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |
| `4816322f061dfdc03bcd` | luecke | 57 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Bei den Einsparpotenzialen für Lebensmittel fehlt der Bezug zur aktuellen Preissteigerung von +0,4 % bei Nahrungsmitteln. | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |
| `7017065ee7c74c7ae452` | veraltet | 57 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Der Artikel nutzt Kostenszenarien für 2024/2025, während aktuelle Daten für Oktober 2026 eine Inflationsrate von +2,8 % ausweisen. | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |
| `27ba1df3c2fc5e700d86` | luecke | 10 T | Text unverändert seit dem Befund | Die Preissteigerung bei Nahrungsmitteln (+0,4 %) für Oktober 2026 wird von der verlinkten Übersichtsseite nicht ausgewiesen; eine allgemeine Themen-Übersicht belegt keine konkreten Prozentwerte. | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |
| `de65803a98a29f6d85bc` | luecke | 10 T | Text unverändert seit dem Befund | Der Anstieg der Energiepreise um 14,9 % für Oktober 2026 ist in der verlinkten Übersicht nicht enthalten; zudem liegt das Abrufdatum der Quelle (August 2026) vor dem behaupteten Datenstand. | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 24f05ddc03ffdd50118f --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 4816322f061dfdc03bcd --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 7017065ee7c74c7ae452 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 27ba1df3c2fc5e700d86 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden de65803a98a29f6d85bc --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-11-05-waschmaschine-beladen-weniger-kosten-bei-jedem-waschgang` · **LIVE** (blockiert) · Risikoklasse standard · 6 Befund(e)

Datei: `content/posts/2026-11-05-waschmaschine-beladen-weniger-kosten-bei-jedem-waschgang/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `4284fd2d9c9005e7af8f` | praezision | 57 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Behauptung, dass Überladung der Maschine zu schnellerem Verschleiß und teuren Reparaturen führt, wird ohne konkrete Daten oder Messgröße angegeben. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `84e247f17354e224c973` | praezision | 57 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Aussage, dass das richtige Beladen allein die Fixkosten senkt, ohne weitere Maßnahmen, ist ein pauschales Leistungsversprechen ohne Nennung von Mechanismen oder Grenzen. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `a2a7dc69f10393af6531` | luecke | 57 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Modellrechnung (0,9 kWh/50 L bei vollem Waschgang, 0,6 kWh/35 L bei halbem Waschgang, Strompreis 0,40 €/kWh, Wasserpreis 0,005 €/L) und die daraus resultierende Jahresersparnis von 22 € fehlen einer fundierten Quelle. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `cb794331f1cc0c715a55` | luecke | 57 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Aussage, dass bei 4 Waschgängen pro Woche ein durchschnittlicher Haushalt rund 5 € jährlich an Strom‑ und Wasserkosten spart, ist nicht mit einer Quelle belegt. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `e6729081522126e972c2` | luecke | 57 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Angabe, dass ein optimal beladener Trommel (ca. 80 % Kapazität) bis zu 15 % weniger Wasser und Energie verbraucht, wird nicht durch eine Quelle belegt. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `1b476b7809e89bce644c` | luecke | 7 T | Text unverändert seit dem Befund | In der Modellrechnung kostet eine volle Ladung rund 0,57 €, zwei halbe Ladungen kosten rund 0,85 bis 0,99 €. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 4284fd2d9c9005e7af8f --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 84e247f17354e224c973 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a2a7dc69f10393af6531 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden cb794331f1cc0c715a55 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e6729081522126e972c2 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1b476b7809e89bce644c --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-09-07-frugalismus-tipps-so-vermeidest-du-teure-alltagsfehler` · **LIVE** (blockiert) · Risikoklasse standard · 5 Befund(e)

Datei: `content/posts/2026-09-07-frugalismus-tipps-so-vermeidest-du-teure-alltagsfehler/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `1e06a96f6f71e104ce0b` | praezision | 56 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Während Meal Prep als großer Sparhebel betont wird, zeigt die Marktlage für Nahrungsmittel eine moderate Teuerung von nur 0,4 %, was die Priorisierung der Sparbemühungen relativiert. | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |
| `81c6a707139046b83ccd` | luecke | 56 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Der Ratgeber empfiehlt die Revision von Fixkosten, lässt aber die drastische Preissteigerung bei Energie von +14,9 % unerwähnt, die ein wesentlicher Treiber der Haushaltsausgaben ist. | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |
| `8cc00288af8a1f2b02d8` | veraltet | 56 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Budget-Tipps berücksichtigen nicht die aktuelle Inflationsrate von 2,8 % (Stand Oktober 2026), was die Kaufkraft-Annahmen im Haushaltsbuch beeinflusst. | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |
| `653abcc37c989926d117` | luecke | 7 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Realistisches Potenzial: Schon kleine Anpassungen sparen oft 1.200 bis 3.700 € pro Jahr als Beispielwert. | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |
| `cb74cb9f7bbb1ee6169d` | luecke | 7 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Legst du diese Summe jedes Jahr mit rund 7 % Rendite an, stehen nach 20 Jahren etwa 150.000 € auf dem Depot. | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1e06a96f6f71e104ce0b --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 81c6a707139046b83ccd --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 8cc00288af8a1f2b02d8 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 653abcc37c989926d117 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden cb74cb9f7bbb1ee6169d --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-09-11-5-einfache-frugalismus-tricks-fuer-den-alltag` · **LIVE** (blockiert) · Risikoklasse standard · 4 Befund(e)

Datei: `content/posts/2026-09-11-5-einfache-frugalismus-tricks-fuer-den-alltag/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `5a1bf10697f58e5fe14a` | luecke | 56 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Der Ratgeber nennt Sparbeispiele für Heizkosten, lässt aber die aktuelle Preissteigerung bei Energie von +14,9 % (Stand Oktober 2026) unerwähnt, die den finanziellen Druck auf Haushalte massiv erhöht. | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |
| `e48f9237cff6397c49a6` | praezision | 56 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die in Aussicht gestellten Ersparnisse von bis zu 200 € werden nicht ins Verhältnis zur aktuellen Inflationsrate von +2,8 % gesetzt, welche die reale Kaufkraft des gesparten Geldes mindert. | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |
| `f6de6b078d49f9d42e0e` | praezision | 56 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Beim Fokus auf Lebensmittelplanung fehlt der Hinweis auf die vergleichsweise moderate Preissteigerung von +0,4 % bei Nahrungsmitteln, was diesen Hebel gegenüber den stark steigenden Energiekosten relativiert. | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |
| `0e4522466b6a0b102d0b` | luecke | 7 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Preissteigerung bei Nahrungsmitteln von +0,4 % im Oktober 2026 wird angegeben, ohne Nachweis. | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 5a1bf10697f58e5fe14a --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e48f9237cff6397c49a6 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden f6de6b078d49f9d42e0e --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 0e4522466b6a0b102d0b --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-09-11-50-30-20-regel-beherrsche-dein-budget-im-jahr-2026` · **LIVE** (blockiert) · Risikoklasse standard · 2 Befund(e)

Datei: `content/posts/2026-09-11-50-30-20-regel-beherrsche-dein-budget-im-jahr-2026/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `6cb2229c5eb83b02da23` | veraltet | 56 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Kalkulation der Fixkosten (Energie 140 €) und die Empfehlung zur Senkung der Kosten ignorieren den aktuellen Markttrend massiv steigender Energiepreise (+14,9 %), was die 50-Prozent-Quote für notwendige Ausgaben gefährdet. | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |
| `f00055a1cb65ee22165f` | luecke | 56 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Der Ratgeber verspricht eine 'planbare' Budgetierung, lässt aber die aktuelle Inflationsrate von 2,8 % unerwähnt, die insbesondere den Block der notwendigen Ausgaben (Nahrungsmittel +0,4 %) dynamisch belastet. | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 6cb2229c5eb83b02da23 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden f00055a1cb65ee22165f --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-08-26-warmwasser-sparen-rechnung-hinter-dem-hahn` · **LIVE** (blockiert) · Risikoklasse erhoeht · 1 Befund(e)

Datei: `content/posts/2026-08-26-warmwasser-sparen-rechnung-hinter-dem-hahn/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `7efbcd7a4275fe1577bb` | luecke | 55 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Verweise auf die Verbraucherzentrale (Tipps zum Heizkosten sparen, Heizung optimieren) können nicht mit den angegebenen Fundstellen belegt werden. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 7efbcd7a4275fe1577bb --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-09-11-standby-kosten-reduzieren-so-entlarvst-du-stromfresser` · **LIVE** (blockiert) · Risikoklasse standard · 3 Befund(e)

Datei: `content/posts/2026-09-11-standby-kosten-reduzieren-so-entlarvst-du-stromfresser/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `9d67a5e6bd11212c7c1e` | praezision | 52 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Aussage, dass bestimmte Gerätegruppen (TV‑Ecke, Homeoffice, alte Audio‑Technik) zuerst zu senken „lohnt“, wird ohne messbare Daten oder Vergleichskriterien gemacht. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `a7f69a854430d62a4a3e` | luecke | 52 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Empfehlung, dass ein günstigerer Arbeitspreis der zweite wichtigste Hebel sei, fehlt jede Quelle oder regulatorische Einordnung. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `e6e6a44d490c2049d063` | luecke | 4 T | Text unverändert seit dem Befund | Keine Angabe zum regulatorischen Rahmen für Stromversorgung und Grundversorgung | – |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 9d67a5e6bd11212c7c1e --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a7f69a854430d62a4a3e --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e6e6a44d490c2049d063 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-10-09-energiekosten-senken-smarte-helfer-fuer-den-haushalt` · **LIVE** (blockiert) · Risikoklasse standard · 3 Befund(e)

Datei: `content/posts/2026-10-09-energiekosten-senken-smarte-helfer-fuer-den-haushalt/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `4d0125136c5b940946e4` | luecke | 49 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Lichtsteuerung: Bedarfssteuerung – 2 bis 5 % des Stromverbrauchs. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `1636b5a333581ca6dfa1` | praezision | 2 T | Text unverändert seit dem Befund | Aussage, sich ein Smart‑Home‑Gerät nach weniger als vier Jahren amortisiert, ohne Messgröße oder klare Annahmen. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `e1eb9c061c729a86c8c5` | luecke | 2 T | Text unverändert seit dem Befund | Angabe, smarte Thermostate sparen 10 % bis 25 % der Heizkosten – fehlt belegbare Quelle. | – |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 4d0125136c5b940946e4 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1636b5a333581ca6dfa1 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e1eb9c061c729a86c8c5 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-10-24-bankgebuehren-senken-7-schritte-zum-guenstigeren-konto` · **LIVE** (blockiert) · Risikoklasse standard · 6 Befund(e)

Datei: `content/posts/2026-10-24-bankgebuehren-senken-7-schritte-zum-guenstigeren-konto/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `04ae33652c1c5eb4e2b8` | luecke | 49 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Ein kurzer Check spart dir oft mehrere hundert Euro im Jahr. | – |
| `9800545ae945ec280b34` | luecke | 49 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Ein Wechsel ist für dich in der Regel komplett kostenlos als Beispielwert. | – |
| `1f7545c4430047a6f432` | luecke | 2 T | Text unverändert seit dem Befund | Aussage, dass bei normalem Einkommen Gebühren fast Null seien, ohne Evidenz. | [Quelle](https://www.bundesbank.de/de/presse/pressenotizen) |
| `29b0e5039988b1e64fe6` | luecke | 2 T | Text unverändert seit dem Befund | Behauptet, ein Kontowechsel sei in der Regel komplett kostenlos, ohne Beleg. | [Quelle](https://www.bundesbank.de/de/presse/pressenotizen) |
| `d9d0bdc39f071b10aec3` | luecke | 2 T | Text unverändert seit dem Befund | Behauptet, ein kurzer Check spare mehrere hundert Euro im Jahr, ohne Quelle. | [Quelle](https://www.bundesbank.de/de/presse/pressenotizen) |
| `deb99c077490b30d718d` | luecke | 2 T | Text unverändert seit dem Befund | Fehlt Hinweis auf den gesetzlichen Kontowechselservice und die Aufsicht (BaFin/EU‑Aufsichtsrahmen). | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/ezb/eurosystem-veroeffentlicht-positionspapier-mit-konkreten-vorschlaegen-zur-bevorstehenden-reform-des-eu-aufsichtsrahmens-945100) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 04ae33652c1c5eb4e2b8 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 9800545ae945ec280b34 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1f7545c4430047a6f432 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 29b0e5039988b1e64fe6 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d9d0bdc39f071b10aec3 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden deb99c077490b30d718d --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-10-07-7-gewohnheiten-fuer-finanzielle-freiheit` · **LIVE** (blockiert) · Risikoklasse standard · 3 Befund(e)

Datei: `content/posts/2026-10-07-7-gewohnheiten-fuer-finanzielle-freiheit/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `25d6b9a720f981e8e9df` | praezision | 47 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Bei der Bewertung flexibler Kosten sollte die moderate Preisentwicklung bei Nahrungsmitteln (+0,4 %) den stark steigenden Energiekosten gegenübergestellt werden, um Sparpotenziale zu priorisieren. | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |
| `3693b612533c24dcd1ea` | luecke | 47 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Der Ratgeber empfiehlt die Prüfung von Stromverträgen, vernachlässigt aber den massiven Preistrend bei Energie von +12,2 %, der die Kalkulation der Fixkosten aktuell dominiert. | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |
| `c877eeff8842942c0071` | praezision | 47 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die allgemeine Budget-Transparenz ist ohne Einbezug der Inflationsrate von 2,8 % unvollständig, da Preissteigerungen die Planungssicherheit der 'festen Kosten' kontinuierlich untergraben. | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 25d6b9a720f981e8e9df --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3693b612533c24dcd1ea --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c877eeff8842942c0071 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-10-07-handyvertrag-kuendigen-raus-aus-der-kostenfalle-verlaengerung` · **LIVE** (blockiert) · Risikoklasse erhoeht · 4 Befund(e)

Datei: `content/posts/2026-10-07-handyvertrag-kuendigen-raus-aus-der-kostenfalle-verlaengerung/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `9593e535bce55f4283e6` | praezision | 46 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Empfehlung zum Preisvergleich lässt den aktuellen Marktdruck (sinkende Umsätze bei O2) außer Acht, der für die Verhandlung von Rückholangeboten bei Kündigung entscheidend sein kann. | [Quelle](https://www.heise.de/news/O2-mit-maessigen-Geschaeftszahlen-11525319.html?wt_mc=rss.red.ho.ho.atom.beitrag.beitrag) |
| `087adbe2545ba4786a10` | luecke | 2 T | Text unverändert seit dem Befund | Angabe, dass nach stillschweigender Verlängerung mit einem Monat Frist gekündigt werden kann, wird nicht durch aktuelle Quellen belegt. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |
| `71c6a3f8971debc0d261` | luecke | 2 T | Text unverändert seit dem Befund | Behauptung, ein Kündigungs‑Button sei für bestimmte kostenpflichtige Verträge vorgeschrieben, fehlt an aktueller Quellenunterstützung. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |
| `ce72c58d4b7abfd4b0f0` | praezision | 2 T | Text unverändert seit dem Befund | Der Artikel behauptet, es gebe keine einheitliche Kündigungsfrist für Handyverträge, obwohl gesetzliche Vorgaben existieren. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 9593e535bce55f4283e6 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 087adbe2545ba4786a10 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 71c6a3f8971debc0d261 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ce72c58d4b7abfd4b0f0 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-10-07-wie-smart-home-geraete-deine-stromrechnung-wirklich-druecken` · **LIVE** (blockiert) · Risikoklasse standard · 1 Befund(e)

Datei: `content/posts/2026-10-07-wie-smart-home-geraete-deine-stromrechnung-wirklich-druecken/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `a10511ed618384aa7b88` | luecke | 46 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Der Artikel nennt keine regulatorischen Vorgaben oder Zertifizierungen (z. B. CE‑Kennzeichnung, Sicherheitsanforderungen) für Smart‑Home‑Geräte, obwohl solche Vorgaben von der Bundesnetzagentur beschrieben werden. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a10511ed618384aa7b88 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-10-24-energieeffizienz-im-haushalt-5-schnelle-spartricks` · **LIVE** (blockiert) · Risikoklasse standard · 6 Befund(e)

Datei: `content/posts/2026-10-24-energieeffizienz-im-haushalt-5-schnelle-spartricks/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `228ef205074fdc3fb4b3` | luecke | 46 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Der Heiz-Faustwert (6 % Ersparnis pro Grad) fehlt in der angegebenen Quelle und ist nicht am Satz belegt. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `d7c301604b02d49e8d65` | luecke | 46 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Der behauptete Budgetanteil von 30 % für Energie ist ein spezifischer Marktwert, der in der angegebenen Quelle nicht vorkommt. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `13881a9dcd52a15f3ae7` | luecke | 2 T | Text unverändert seit dem Befund | Freie Heizkörper und schlaue Regler sparen im Schnitt 10 % der Kosten. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `e26ca714c5240c70b8fb` | luecke | 2 T | Text unverändert seit dem Befund | Deutsche Haushalte geben rund 30 % ihres Budgets für Energie aus; das ist ein Modellwert. | – |
| `e6582cb3b97ad1898bb4` | luecke | 2 T | Text unverändert seit dem Befund | Neue Gummis an Fenstern senken den Wärmeverlust um bis zu 15 % | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `f62226cd18ab40805f0b` | luecke | 2 T | Text unverändert seit dem Befund | Ein jährlicher Vergleich der Anbieter bringt oft 5 % Ersparnis. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 228ef205074fdc3fb4b3 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d7c301604b02d49e8d65 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 13881a9dcd52a15f3ae7 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e26ca714c5240c70b8fb --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e6582cb3b97ad1898bb4 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden f62226cd18ab40805f0b --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-10-23-stromkosten-senken-clevere-haushaltsgeraete-im-ueberblick` · **LIVE** (blockiert) · Risikoklasse standard · 6 Befund(e)

Datei: `content/posts/2026-10-23-stromkosten-senken-clevere-haushaltsgeraete-im-ueberblick/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `1eae5c7e2bbd95a3362c` | luecke | 45 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Tabelle mit konkreten kWh‑Werten und Euro‑Ersparnissen für neue vs. alte Geräte. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `8547ce3daa75aabb30d4` | luecke | 45 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Annahme von 40 ct/kWh und daraus resultierende Jahres‑Ersparnis von 52 € für einen Kühlschrank‑Tausch. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `e40a2ee5c7baa5f8567b` | luecke | 45 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Sparsame Geräte senken deinen Verbrauch in der Beispielrechnung unten um bis zu 40 %. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `feb71513c6fb7064dc92` | luecke | 45 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Der Stromverbrauch von Kühlschrank und Waschmaschine macht in der Modellrechnung rund 30 % der Kosten im Haushalt aus. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `0ebdf4b9b8bff57102eb` | luecke | 0 T | Text unverändert seit dem Befund | Ein altes A+++ Gerät landet heute oft nur noch in Klasse D oder E. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `18b3deb861e1a9634936` | luecke | 0 T | Text unverändert seit dem Befund | Strompreis von 40 ct/kWh wird als Annahme verwendet. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1eae5c7e2bbd95a3362c --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 8547ce3daa75aabb30d4 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e40a2ee5c7baa5f8567b --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden feb71513c6fb7064dc92 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 0ebdf4b9b8bff57102eb --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 18b3deb861e1a9634936 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-08-12-geld-abheben-im-ausland-gebuehren-vermeiden` · **LIVE** (blockiert) · Risikoklasse erhoeht · 1 Befund(e)

Datei: `content/posts/2026-08-12-geld-abheben-im-ausland-gebuehren-vermeiden/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `1d4095501e717fb30d7b` | luecke | 43 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Der Hinweis auf einen „Wochenend‑Effekt“ bei Devisenkursen wird ohne Quellenangabe gemacht. | – |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1d4095501e717fb30d7b --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-10-12-dein-weg-zu-geringeren-monatskosten-schritt-fuer-schritt` · **LIVE** (blockiert) · Risikoklasse standard · 1 Befund(e)

Datei: `content/posts/2026-10-12-dein-weg-zu-geringeren-monatskosten-schritt-fuer-schritt/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `7c2624072c861d136c96` | luecke | 43 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die pauschale Behauptung zu Preisunterschieden zwischen Standardtarifen und Angeboten ist ein Marktdatum ohne Beleg oder eigene Messung (Regel 9a/9e). | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 7c2624072c861d136c96 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-10-28-flugvergleich-im-winter-so-findest-du-echte-billigfluege` · **LIVE** (blockiert) · Risikoklasse standard · 5 Befund(e)

Datei: `content/posts/2026-10-28-flugvergleich-im-winter-so-findest-du-echte-billigfluege/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `381dd90113dd1ee72f39` | praezision | 43 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Das Versprechen, 'alle Gebühren' auf Portalen zu sehen, ist ohne Messgröße unpräzise, da Portale systembedingt nur eine Marktauswahl zeigen. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |
| `4483a81dd1c292034cd0` | praezision | 43 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Warnung vor einer 'sehr hohen Strafgebühr' am Gate ist ein Superlativ ohne messbare Daten oder konkrete Preisbeispiele. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |
| `6f4b591e9cadb27adf49` | luecke | 43 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Bei der Erwähnung von Stornierungen durch Airlines fehlt der Hinweis auf den rechtlichen Rahmen (z. B. EU-Fluggastrechte). | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |
| `cf60024b74a5e86b50c0` | luecke | 43 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die statistische Aussage zur Preisgünstigkeit von Dienstag und Mittwoch ist eine Marktprognose ohne Beleg in der genannten Quelle. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |
| `8c132945f1733bd3136a` | luecke | 10 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die statistische Aussage zu günstigeren Preisen an Dienstagen und Mittwochen ist ein Marktdatum ohne Fundstelle in der Quelle. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 381dd90113dd1ee72f39 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 4483a81dd1c292034cd0 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 6f4b591e9cadb27adf49 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden cf60024b74a5e86b50c0 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 8c132945f1733bd3136a --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-08-26-handytarif-vergleichen-2026-guenstige-tarife` · **LIVE** (blockiert) · Risikoklasse standard · 5 Befund(e)

Datei: `content/posts/2026-08-26-handytarif-vergleichen-2026-guenstige-tarife/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `0b4755213f0c38321710` | luecke | 42 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Behauptung 'kein üblicher Wechselgewinn' ohne Daten | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |
| `3e0c5fa74179e97866b8` | luecke | 42 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Preisangabe 9,99 € monatlich ohne Quelle | [Quelle](https://www.heise.de/news/Glasfaserausbau-Kupfer-steht-halt-im-Weg-11531556.html?wt_mc=rss.red.ho.ho.atom.beitrag.beitrag) |
| `ae90ebae2842ff9f97f1` | praezision | 42 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Aussage über Downloadwert vs Gesprächsqualität ohne Beleg | [Quelle](https://www.heise.de/ratgeber/Router-Vertragslaufzeit-Tempo-So-finden-Sie-den-richtigen-Glasfasertarif-11526708.html?wt_mc=rss.red.ho.ho.atom.beitrag_plus.beitrag_plus) |
| `b2611d9120121d0ad785` | praezision | 42 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Empfehlung, nicht den günstigsten Tarif zu wählen, fehlt Beleg | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |
| `fcb8168c18bd423c5180` | praezision | 42 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Unterschiedliche Aufgaben von 2‑Jahres‑ vs monatlich kündbarem Vertrag ohne Beleg | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 0b4755213f0c38321710 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3e0c5fa74179e97866b8 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ae90ebae2842ff9f97f1 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden b2611d9120121d0ad785 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden fcb8168c18bd423c5180 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-08-28-lastschrift-und-dauerauftrag-abbuchungen-pruefen` · **LIVE** (blockiert) · Risikoklasse erhoeht · 5 Befund(e)

Datei: `content/posts/2026-08-28-lastschrift-und-dauerauftrag-abbuchungen-pruefen/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `1cc830a25d3ae505dd0e` | praezision | 41 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Frist von acht Wochen gilt für autorisierte Lastschriften (ohne Angabe von Gründen). Bei unautorisierten Lastschriften (ohne Mandat) beträgt die gesetzliche Frist zur Rückgabe 13 Monate. | – |
| `32f827af8f4695488e97` | praezision | 41 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Banken dürfen vom Zahler (Kontoinhaber) in der Regel kein Entgelt für eine Rücklastschrift verlangen, die mangels Deckung oder wegen eines berechtigten Widerspruchs erfolgt. | – |
| `642d9c53e557ff642257` | luecke | 41 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Es fehlt der Hinweis auf die gesetzliche 13-Monats-Frist gemäß Zahlungsdiensterecht (PSD2) für die Meldung nicht autorisierter oder fehlerhafter Kartenzahlungen. | – |
| `8230373c2c33722d66d8` | praezision | 41 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Bezeichnung als 'wirksamste Maßnahme' ist ein Superlativ ohne messbare Datenbasis oder Vergleich mit anderen Sicherheitsmechanismen. | – |
| `efee7b0cefffa501cc57` | praezision | 41 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Stromabschläge sind untypisch für Daueraufträge, da sich die Beträge nach Jahresabrechnungen meist ändern; hier ist die Lastschrift der Standard, um Zahlungsfehler zu vermeiden. | – |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1cc830a25d3ae505dd0e --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 32f827af8f4695488e97 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 642d9c53e557ff642257 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 8230373c2c33722d66d8 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden efee7b0cefffa501cc57 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-09-09-notgroschen-die-wahrheit-ueber-das-finanzielle-polster` · **LIVE** (blockiert) · Risikoklasse standard · 1 Befund(e)

Datei: `content/posts/2026-09-09-notgroschen-die-wahrheit-ueber-das-finanzielle-polster/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `009906e47bcc8265b36a` | luecke | 41 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Angestellte reichen oft drei bis sechs Monatsausgaben als Sicherheit | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 009906e47bcc8265b36a --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-09-20-finanzieller-puffer-wie-viel-notgroschen-ist-genug` · **LIVE** (blockiert) · Risikoklasse standard · 2 Befund(e)

Datei: `content/posts/2026-09-20-finanzieller-puffer-wie-viel-notgroschen-ist-genug/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `7da9383cbc6a45e1a3ac` | praezision | 39 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Der Modellwert für Lebensmittel (320 €) wird nicht mit der aktuellen Preissteigerung von +0,4 % abgeglichen, um die Validität der Kalkulationsbasis zu stützen. | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |
| `da7852bcca291061c39b` | praezision | 39 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Modellrechnung für Fixkosten berücksichtigt nicht die spezifische Teuerung bei Energie (+12,7 %), was bei der Kalkulation von Strom und Gas zu einer Unterdeckung führen kann. | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 7da9383cbc6a45e1a3ac --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden da7852bcca291061c39b --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-09-21-grundversorgung-strom-und-gas-was-sie-leistet` · **LIVE** (blockiert) · Risikoklasse erhoeht · 2 Befund(e)

Datei: `content/posts/2026-09-21-grundversorgung-strom-und-gas-was-sie-leistet/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `68afba3e6a16a364ce45` | praezision | 39 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Kündigungsfrist in der Grundversorgung ist gesetzlich exakt auf zwei Wochen festgelegt, was für den Leser eine wichtigere Information ist als die vage Bezeichnung 'kurze Fristen'. | – |
| `dc5ff05c5dda79d01373` | luecke | 39 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Es fehlt der Hinweis auf die gesetzliche Befristung der Ersatzversorgung auf maximal drei Monate, nach denen sie automatisch endet. | – |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 68afba3e6a16a364ce45 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden dc5ff05c5dda79d01373 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-09-28-zaehlerstand-ablesen-und-melden-schaetzwerte-vermeiden` · **LIVE** (blockiert) · Risikoklasse erhoeht · 1 Befund(e)

Datei: `content/posts/2026-09-28-zaehlerstand-ablesen-und-melden-schaetzwerte-vermeiden/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `780af701a2eaa465d46a` | luecke | 38 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Behauptung, dass die meisten Versorger Selbstablesungen außerhalb des Fensters akzeptieren, fehlt belegt. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 780af701a2eaa465d46a --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-10-05-erster-eigener-haushalt-fixkosten-richtig-ordnen` · **LIVE** (blockiert) · Risikoklasse standard · 1 Befund(e)

Datei: `content/posts/2026-10-05-erster-eigener-haushalt-fixkosten-richtig-ordnen/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `c92de62eaad3f27928c1` | luecke | 33 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Der Gesetzgeber begrenzt die erste Bindung auf höchstens zwei Jahre. Danach kannst du mit einem Monat Vorlauf aussteigen. | – |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c92de62eaad3f27928c1 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-11-18-gas-anbieter-wechseln-strategien-gegen-hohe-heizkosten` · **LIVE** (blockiert) · Risikoklasse erhoeht · 3 Befund(e)

Datei: `content/posts/2026-11-18-gas-anbieter-wechseln-strategien-gegen-hohe-heizkosten/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `132f115281c0b3eeec27` | luecke | 25 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Der Hinweis, man habe meist nur zwei Wochen Zeit für die Kündigung, fehlt eine Quellenangabe. | – |
| `3089c1619ee4735513b4` | luecke | 25 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Der Artikel behauptet, ein Wechsel sei technisch sicher und ohne Unterbrechung der Versorgung möglich, liefert aber keinen Nachweis dafür. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `bbe384d44dcda4d6e7ee` | luecke | 25 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Es wird angegeben, dass viele Versorger den Preis nach dem ersten Jahr anheben, ohne dafür eine Quelle zu nennen. | – |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 132f115281c0b3eeec27 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3089c1619ee4735513b4 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden bbe384d44dcda4d6e7ee --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-10-28-oekostrom-anbieter-wechseln-sicher-gruen-und-bezahlbar` · **LIVE** (blockiert) · Risikoklasse standard · 9 Befund(e)

Datei: `content/posts/2026-10-28-oekostrom-anbieter-wechseln-sicher-gruen-und-bezahlbar/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `c08b944bb13dd55b2193` | praezision | 24 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Erklärung, dass Ökostromtarif den Verbrauch Strom aus grünen Quellen zuordnet, aber nicht exakt liefert, ohne Quellenangabe | – |
| `e8fda8bf680cbcccf982` | luecke | 24 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Aussage, dass im Jahr 2026 viele Zähler digital sind | – |
| `f4d56a75ae2d0043e372` | praezision | 24 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Preisgarantie‑Definitionen (Voll‑ vs. Nettopreisgarantie) ohne klare Quellenangabe | – |
| `294a7c7c900cfc2ad45e` | praezision | 23 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Eine Preisgarantie bietet keine absolute Sicherheit; Anbieter wie 'grüüün' stellten trotz 10-jähriger Garantie die Belieferung kurzfristig ein. | – |
| `bd24be597976801c89c2` | luecke | 23 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Unkenntnis über Tarifunterschiede ist ein quantifizierbares Marktrisiko: 49 % der Haushalte kennen den Unterschied zwischen Grundversorgung und Sondervertrag nicht. | – |
| `eba3aa50dc083b67f7ed` | praezision | 23 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Garantien schützen nicht faktisch vor Preissprüngen, da Anbieter (z. B. ExtraEnergie) unzulässige Erhöhungen vornahmen, die gerichtlich gestoppt werden mussten. | – |
| `05a80f9df75d17566a35` | praezision | 22 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Preiserhöhungen können trotz vertraglicher Bindung unzulässig sein, wie ein erfolgreiches Urteil gegen ExtraEnergie wegen unberechtigter Erhöhungen zeigt. | – |
| `c5f8ad70e876aa5dc07d` | praezision | 22 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Eine Preisgarantie schützt nicht vor plötzlicher Einstellung der Belieferung; der Anbieter 'grüüün' kündigte dies trotz 10-jähriger Garantie zum 31.10.2026 an (vzbv prüft Sammelklage). | – |
| `f93c9b2ca81b485fbc4a` | luecke | 22 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Relevanz der Aufklärung ist hoch, da laut vzbv-Gutachten 49 Prozent der Haushalte den Unterschied zwischen Grundversorgung und Sonderverträgen nicht kennen. | – |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c08b944bb13dd55b2193 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e8fda8bf680cbcccf982 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden f4d56a75ae2d0043e372 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 294a7c7c900cfc2ad45e --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden bd24be597976801c89c2 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden eba3aa50dc083b67f7ed --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 05a80f9df75d17566a35 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c5f8ad70e876aa5dc07d --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden f93c9b2ca81b485fbc4a --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-10-12-kleine-energiespar-tricks-die-deine-kosten-sofort-senken` · **LIVE** (blockiert) · Risikoklasse standard · 1 Befund(e)

Datei: `content/posts/2026-10-12-kleine-energiespar-tricks-die-deine-kosten-sofort-senken/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `160952f2b75799295e08` | praezision | 23 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die wichtige Unterscheidung zwischen teurer Grundversorgung und Sonderverträgen fehlt; fast jeder zweite Haushalt kennt diesen preisentscheidenden Unterschied nicht. | – |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 160952f2b75799295e08 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-11-01-energieeffiziente-geraete-so-sinken-deine-fixkosten` · **LIVE** (blockiert) · Risikoklasse standard · 5 Befund(e)

Datei: `content/posts/2026-11-01-energieeffiziente-geraete-so-sinken-deine-fixkosten/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `44f5c5a9286b731dc6f3` | luecke | 18 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Seit 2021 gibt es eine neue Skala von A bis G; alte Bezeichnungen wie A+++ wurden abgeschafft. | – |
| `567db5c17f67e9e010a9` | luecke | 18 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Der Strompreis liegt bei 0,40 € pro kWh. | – |
| `cf3382a7c7895a57c72f` | luecke | 18 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Ein alter Kühlschrank verbraucht 350 kWh pro Jahr, ein neues Gerät der Klasse A 100 kWh pro Jahr. | – |
| `1c16fbf05dbe78d0d01d` | luecke | 13 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Modellrechnung nutzt 0,40 €/kWh als Basis; die als Beleg angeführte Seite der Bundesnetzagentur ist eine reine Themenübersicht ohne die erforderlichen Marktdaten oder Referenzpreise. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `542cf25eca2a7b674283` | praezision | 13 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Darstellung als „Versicherung gegen steigende Energiepreise“ ist riskant, da selbst langjährige Preisgarantien durch Anbieter-Lieferstopps (Fall „grüüün“) hinfällig werden können. | – |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 44f5c5a9286b731dc6f3 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 567db5c17f67e9e010a9 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden cf3382a7c7895a57c72f --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1c16fbf05dbe78d0d01d --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 542cf25eca2a7b674283 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-12-16-gaspreisgarantie-nutzen-so-sicherst-du-dir-stabile-tarife` · **LIVE** (blockiert) · Risikoklasse standard · 2 Befund(e)

Datei: `content/posts/2026-12-16-gaspreisgarantie-nutzen-so-sicherst-du-dir-stabile-tarife/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `25d501487b22419f2535` | praezision | 14 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Eine Preisgarantie schützt nicht zwingend vor plötzlicher Einstellung der Belieferung; ein Anbieter beendete die Versorgung trotz 10-jähriger Garantieankündigung kurzfristig zum 31.10.2026. | – |
| `db089bda4286a65b7bb9` | luecke | 14 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Der Ratgeber setzt die Kenntnis der Tarifunterschiede voraus, obwohl 49 % der Haushalte den Unterschied zwischen Grundversorgung und Sonderverträgen nicht kennen. | – |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 25d501487b22419f2535 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden db089bda4286a65b7bb9 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-11-10-kaffeemaschine-stromverbrauch-was-kostet-die-tasse-kaffee` · **LIVE** (blockiert) · Risikoklasse standard · 2 Befund(e)

Datei: `content/posts/2026-11-10-kaffeemaschine-stromverbrauch-was-kostet-die-tasse-kaffee/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `6de961441bbd3c211982` | luecke | 7 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | In einer Modellrechnung für ein älteres Gerät gehen wir von einer Standby‑Leistung von 5 Watt aus (Annahme: Gerät ist 24 Stunden am Netz). | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `fd3df8b187aeca1ce8fb` | luecke | 7 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Kalk wirkt wie eine Isolierung auf den Heizelementen; die Maschine braucht bis zu 30 % mehr Energie. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 6de961441bbd3c211982 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden fd3df8b187aeca1ce8fb --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-11-20-mehrwegflaschen-pfand-so-optimierst-du-deine-fixkosten` · **LIVE** (blockiert) · Risikoklasse standard · 2 Befund(e)

Datei: `content/posts/2026-11-20-mehrwegflaschen-pfand-so-optimierst-du-deine-fixkosten/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `9a66d85df090c6b968c5` | luecke | 6 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Mehrwegflaschen Pfand ist gebundenes Kapital in deinem Haushalt. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `c3a3399922cefeb883e2` | luecke | 6 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Pfandsatz Kasten mit 12 Flaschen: 3,30 € (Modellrechnung) (0,15 € (Modellrechnung) pro Flasche + 1,50 € (Modellrechnung) Kasten). | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 9a66d85df090c6b968c5 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c3a3399922cefeb883e2 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-10-07-urlaub-sparen-7-clevere-wege-deine-kasse-zu-fuellen` · **LIVE** (blockiert) · Risikoklasse standard · 3 Befund(e)

Datei: `content/posts/2026-10-07-urlaub-sparen-7-clevere-wege-deine-kasse-zu-fuellen/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `5204dfa2373f7ace266c` | luecke | 29 T | Text unverändert seit dem Befund | Keine Quelle belegt die Empfehlung der Verbraucherzentrale, größere Ausgaben vorauszuplanen. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |
| `d6c7c3fa163d2d132d7f` | luecke | 29 T | Text unverändert seit dem Befund | Keine Quelle belegt, dass der erste angezeigte Preis selten die ganze Reise abdeckt. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |
| `186f7e3707689af1bcb6` | praezision | 0 T | Text unverändert seit dem Befund | Eine zentrale Lage kann den Preis erhöhen, aber Wege verkürzen. | – |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 5204dfa2373f7ace266c --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d6c7c3fa163d2d132d7f --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 186f7e3707689af1bcb6 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-10-27-frugalismus-familie-clever-sparen-ohne-verzicht` · **LIVE** (blockiert) · Risikoklasse standard · 1 Befund(e)

Datei: `content/posts/2026-10-27-frugalismus-familie-clever-sparen-ohne-verzicht/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `c50fa5aac65321c98175` | luecke | 24 T | Text unverändert seit dem Befund | Die massive Preissteigerung bei Energie von +12,7 % wird nicht als Ursache für die „Anspannung“ bei der Abrechnung angeführt, obwohl die Quelle dies explizit ausweist. | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c50fa5aac65321c98175 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-08-18-wohngebaeudeversicherung-vergleich-worauf-du-achten-musst` · **LIVE** (blockiert) · Risikoklasse hoch · 11 Befund(e)

Datei: `content/posts/2026-08-18-wohngebaeudeversicherung-vergleich-worauf-du-achten-musst/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `a4bf64b9c8e925f6b4a1` | luecke | 21 T | Text unverändert seit dem Befund | Der Artikel nennt keine Marktdaten zur Verbreitung des Schutzes; laut vzbv sind rund acht Millionen Wohngebäude in Deutschland nicht gegen Elementarschäden wie Hochwasser und Starkregen versichert. | – |
| `b0c9d35baec72cee98cf` | luecke | 21 T | Text unverändert seit dem Befund | Der relevante Regulierungsrahmen fehlt; der vzbv fordert aktuell eine gesetzliche Weiterentwicklung (Pflichtversicherung), um das wachsende finanzielle Risiko durch die Klimakrise abzufedern. | – |
| `c05585d8490a00ed6a2d` | luecke | 21 T | Text unverändert seit dem Befund | Der Artikel versäumt es, die Klimakrise als Ursache für das steigende Risiko zu benennen; laut vzbv nimmt Extremwetter zu, was den Elementarschutz zur finanziellen Notwendigkeit macht. | – |
| `cbe3541943b9f672a035` | luecke | 20 T | Text unverändert seit dem Befund | Der relevante Regulierungsrahmen fehlt: Der vzbv fordert von der Bundesregierung eine Weiterentwicklung der im Koalitionsvertrag angekündigten Elementarschadenversicherung. | – |
| `e123244a63264d09c1c0` | luecke | 19 T | Text unverändert seit dem Befund | Der Artikel nennt keine Marktdaten zur Verbreitung des Elementarschutzes; laut VZBV sind aktuell rund acht Millionen Wohngebäude in Deutschland nicht gegen Naturgefahren versichert. | – |
| `3c00a2866c1ae39221a6` | luecke | 16 T | Text unverändert seit dem Befund | Es fehlt die Einordnung der Marktlage: Rund acht Millionen Wohngebäude in Deutschland verfügen aktuell über keinen Schutz gegen Elementarschäden wie Hochwasser oder Starkregen. | – |
| `06c02adb918539c238ae` | luecke | 14 T | Text unverändert seit dem Befund | Es fehlt der Hinweis auf den Regulierungsrahmen zur im Koalitionsvertrag angekündigten Weiterentwicklung der Elementarschadenversicherung, was für die langfristige Planung relevant ist. | – |
| `57081ee4e7dd07aeb8ad` | luecke | 14 T | Text unverändert seit dem Befund | Der Artikel nennt keine Marktdaten zur Verbreitung des Schutzes. Laut VZBV sind rund acht Millionen Wohngebäude in Deutschland nicht gegen Naturgefahren wie Hochwasser und Starkregen versichert. | – |
| `91c4c4469ebbe25123e2` | luecke | 14 T | Text unverändert seit dem Befund | Der Artikel nennt keine Marktdaten zur Versicherungslücke; laut VZBV sind rund acht Millionen Wohngebäude in Deutschland nicht gegen Naturgefahren wie Hochwasser und Starkregen versichert. | – |
| `de2155e8bea3393a4885` | luecke | 14 T | Text unverändert seit dem Befund | Es fehlt der Hinweis auf den aktuellen Regulierungsrahmen; der VZBV verweist auf die im Koalitionsvertrag angekündigte Weiterentwicklung der Elementarschadenversicherung. | – |
| `346b5e90d411e723678c` | luecke | 13 T | Text unverändert seit dem Befund | Es fehlt die Einordnung der Marktsituation: Rund acht Millionen Wohngebäude in Deutschland sind aktuell nicht gegen Hochwasser oder Starkregen versichert. | – |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a4bf64b9c8e925f6b4a1 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden b0c9d35baec72cee98cf --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c05585d8490a00ed6a2d --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden cbe3541943b9f672a035 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e123244a63264d09c1c0 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3c00a2866c1ae39221a6 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 06c02adb918539c238ae --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 57081ee4e7dd07aeb8ad --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 91c4c4469ebbe25123e2 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden de2155e8bea3393a4885 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 346b5e90d411e723678c --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-10-30-gaspreiserhoehung-sonderkuendigungsrecht-raus-aus-dem` · **LIVE** (blockiert) · Risikoklasse standard · 4 Befund(e)

Datei: `content/posts/2026-10-30-gaspreiserhoehung-sonderkuendigungsrecht-raus-aus-dem/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `b1a7022065cbd04a0da2` | luecke | 18 T | Text unverändert seit dem Befund | Die Grundversorgung ist gesetzlich geregelt. Jeder Haushalt bekommt dort Gas. | – |
| `3d7a8571394455828972` | praezision | 13 T | Text unverändert seit dem Befund | Die Aufforderung zur Klärung der Vertragsart ist für viele Leser eine Hürde, da laut Gutachten 49 Prozent der Haushalte den Unterschied zwischen Grundversorgung und Sondervertrag nicht kennen. | – |
| `b773c4f38a8bff927592` | praezision | 13 T | Text unverändert seit dem Befund | Eine Preisgarantie bietet keinen absoluten Schutz vor einseitiger Beendigung der Belieferung, wie aktuelle Verfahren gegen Anbieter zeigen, die trotz Garantie die Lieferung einstellen. | – |
| `c633e5a55e66db2a6b8c` | luecke | 13 T | Text unverändert seit dem Befund | Es fehlt der Hinweis auf den Regulierungsrahmen für Beschwerden und Schlichtungsverfahren (Schlichtungsstelle Energie), falls der Versorger das Sonderkündigungsrecht verweigert. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden b1a7022065cbd04a0da2 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3d7a8571394455828972 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden b773c4f38a8bff927592 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c633e5a55e66db2a6b8c --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-11-01-flugverspaetung-entschaedigung-so-holst-du-dein-geld-zurueck` · **LIVE** (blockiert) · Risikoklasse standard · 2 Befund(e)

Datei: `content/posts/2026-11-01-flugverspaetung-entschaedigung-so-holst-du-dein-geld-zurueck/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `13324b72be7ab565816f` | luecke | 13 T | Text unverändert seit dem Befund | Ab drei Stunden Verspannung am Endziel kann ein Anspruch auf Ausgleich bestehen; das ist ein Modellwert. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |
| `b447cbb719ea82e21b45` | luecke | 13 T | Text unverändert seit dem Befund | Schlichtungsstelle Reise & Verkehr bzw. Schlichtungsstelle Luftverkehr beim Bundesamt für Justiz sind zuständig. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 13324b72be7ab565816f --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden b447cbb719ea82e21b45 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-09-03-kreditkarte-vergleichen-kostenlos-sicher-bezahlen` · **LIVE** (blockiert) · Risikoklasse erhoeht · 2 Befund(e)

Datei: `content/posts/2026-09-03-kreditkarte-vergleichen-kostenlos-sicher-bezahlen/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `0443661e8d7a5606c3fb` | praezision | 10 T | Text unverändert seit dem Befund | Die Haftungsgrenze von 50 Euro ist kein frei gewählter Modellwert, sondern die gesetzliche Obergrenze für Verbraucher bei nicht autorisierten Zahlungen vor der Sperranzeige gemäß Zahlungsdiensterecht. | – |
| `1eb52ad82f673c85eda9` | luecke | 10 T | Text unverändert seit dem Befund | Für die Angabe des üblichen Kreditrahmens (500 bis 5.000 €) fehlt ein Beleg durch Marktdaten oder eine Referenz auf Verbraucherschutz-Standards, da dies als Marktfaktum positioniert wird. | – |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 0443661e8d7a5606c3fb --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1eb52ad82f673c85eda9 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-08-19-energiediebe-stoppen-so-kannst-du-stromfresser-finden` · **LIVE** (blockiert) · Risikoklasse standard · 1 Befund(e)

Datei: `content/posts/2026-08-19-energiediebe-stoppen-so-kannst-du-stromfresser-finden/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `344ecc2b8deb12f5eca6` | praezision | 7 T | Text unverändert seit dem Befund | Unpräzise Aussage zum Kompressor‑Stromstoß ohne Daten | – |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 344ecc2b8deb12f5eca6 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-11-13-geschirrspueler-voll-so-sparst-du-wasser-und-strom` · **LIVE** (blockiert) · Risikoklasse standard · 1 Befund(e)

Datei: `content/posts/2026-11-13-geschirrspueler-voll-so-sparst-du-wasser-und-strom/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `b24ebdeb8258bdf8a3b1` | luecke | 7 T | Text unverändert seit dem Befund | ... spart in der Beispielrechnung bis zu 50 € pro Jahr. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden b24ebdeb8258bdf8a3b1 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-09-02-september-roadtrip-clevere-wege-zum-mietwagen-schnaeppchen` · **LIVE** (blockiert) · Risikoklasse standard · 2 Befund(e)

Datei: `content/posts/2026-09-02-september-roadtrip-clevere-wege-zum-mietwagen-schnaeppchen/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `532c106715d8b48988db` | luecke | 4 T | Text unverändert seit dem Befund | Keine Quelle für die Faustregel, dass eine Buchung 3‑4 Monate im Voraus die Hälfte des Schalterpreises spart | – |
| `ce6cf97fbf75b663a7b7` | luecke | 4 T | Text unverändert seit dem Befund | Keine Quelle für die behauptete Preisreduktion von 40‑50 % im September gegenüber August | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 532c106715d8b48988db --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ce6cf97fbf75b663a7b7 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-10-02-preiswert-surfen-so-findest-du-den-optimalen-dsl-anschluss` · **LIVE** (blockiert) · Risikoklasse standard · 4 Befund(e)

Datei: `content/posts/2026-10-02-preiswert-surfen-so-findest-du-den-optimalen-dsl-anschluss/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `0005291b262ac8a808cf` | luecke | 4 T | Text unverändert seit dem Befund | Kabel (Koax) – Preis im Monat ca. 25–50 €. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |
| `074a3633b3918a84b7f8` | praezision | 4 T | Text unverändert seit dem Befund | In der Stadt ermöglicht Vectoring bis zu 250 Mbps stabil. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |
| `36e2ad0d3e81d496c0bc` | praezision | 4 T | Text unverändert seit dem Befund | Ein Film in Full‑HD braucht rund 10 Mbps, in 4K etwa 25 Mbps. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |
| `ad8aea33e6a8366f153a` | luecke | 4 T | Text unverändert seit dem Befund | Glasfaser – Preis im Monat ca. 30–60 €. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 0005291b262ac8a808cf --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 074a3633b3918a84b7f8 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 36e2ad0d3e81d496c0bc --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ad8aea33e6a8366f153a --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-10-05-bueroausstattung-steuerlich-clever-absetzen-so-vermeidest` · **LIVE** (blockiert) · Risikoklasse erhoeht · 5 Befund(e)

Datei: `content/posts/2026-10-05-bueroausstattung-steuerlich-clever-absetzen-so-vermeidest/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `2c3e53344be00d8a4db8` | luecke | 4 T | Text unverändert seit dem Befund | Keine Quelle für die 800 €‑Grenze (netto) als GWG‑Schwelle angegeben | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |
| `437f7d2dc3cf276d97d9` | luecke | 4 T | Text unverändert seit dem Befund | Fehlende Quelle für die 10 %‑Grenze bei gemischter privater/beruflicher Nutzung | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |
| `5eca58740b965fa41afd` | luecke | 4 T | Text unverändert seit dem Befund | Fehlende Quelle für die Abschreibungsdauer von Büromöbeln (13 Jahre) | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |
| `6724b86c440104232596` | luecke | 4 T | Text unverändert seit dem Befund | Keine Quelle für die ein‑jährige Nutzungsdauer von Computern und Peripherie angegeben | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |
| `6f57e818d57c755f729f` | luecke | 4 T | Text unverändert seit dem Befund | Keine Quelle für die Home‑Office‑Tagespauschale von 6 € (max. 1.260 €) angegeben | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 2c3e53344be00d8a4db8 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 437f7d2dc3cf276d97d9 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 5eca58740b965fa41afd --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 6724b86c440104232596 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 6f57e818d57c755f729f --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-11-30-deine-naechtliche-grundlast-strom-so-erkennst-du-wo` · **LIVE** (blockiert) · Risikoklasse standard · 3 Befund(e)

Datei: `content/posts/2026-11-30-deine-naechtliche-grundlast-strom-so-erkennst-du-wo/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `037a2c049ee9a1c4185f` | luecke | 4 T | Text unverändert seit dem Befund | Keine Quelle für die Behauptung, dass digitale Zähler nach Eingabe einer kostenlosen PIN die aktuelle Leistung in Watt anzeigen. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `c56b2870cfe21d2ebf12` | luecke | 4 T | Text unverändert seit dem Befund | Keine Quelle für die Aussage, dass Messgeräte kostenlos bei Stadtwerken, Bibliotheken oder der Verbraucherzentrale ausgeliehen werden können. | – |
| `d901918bc718dc8b8400` | praezision | 4 T | Text unverändert seit dem Befund | Die Aussage, dass ein Blick auf den Zähler am Abend und Morgen ausreicht, ist zu pauschal, weil nicht alle Zählerarten sofortige Leistungswerte liefern. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 037a2c049ee9a1c4185f --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c56b2870cfe21d2ebf12 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d901918bc718dc8b8400 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-08-10-sicher-heizen-so-schuetzt-dich-eine-preisgarantie-gas` · **LIVE** (blockiert) · Risikoklasse standard · 5 Befund(e)

Datei: `content/posts/2026-08-10-sicher-heizen-so-schuetzt-dich-eine-preisgarantie-gas/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `0180df5f2977b207c54e` | praezision | 2 T | Text unverändert seit dem Befund | Acht Wochen vor Garantieende können dafür ein guter Zeitpunkt sein; das ist ein Modellwert. | – |
| `1eeb2f6dbfdc8f8aa26f` | praezision | 2 T | Text unverändert seit dem Befund | Bei einer Preisänderung gelten die Fristen aus dem Schreiben. | – |
| `5124203f8ec7ccb9f7a6` | luecke | 2 T | Text unverändert seit dem Befund | Die Verbraucherzentrale empfiehlt, beim Tarifvergleich einen Bonus nicht einzurechnen. | – |
| `df58ab03c5b788079ee4` | praezision | 2 T | Text unverändert seit dem Befund | Ein hoher Rabatt am Anfang sagt wenig über die Kosten danach aus. | – |
| `ff5bdce0a2c63bc2bc59` | luecke | 2 T | Text unverändert seit dem Befund | Die Verbraucherzentrale ordnet ein, dass Preisgarantien die Beschaffungskosten erfassen; viele Garantien nehmen Netzentgelte, Steuern, Abgaben oder Umlagen aus. | – |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 0180df5f2977b207c54e --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1eeb2f6dbfdc8f8aa26f --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 5124203f8ec7ccb9f7a6 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden df58ab03c5b788079ee4 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ff5bdce0a2c63bc2bc59 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-08-14-sparen-im-herbst-die-besten-spartipps-fuer-die-goldene-jahreszeit` · **LIVE** (blockiert) · Risikoklasse standard · 4 Befund(e)

Datei: `content/posts/2026-08-14-sparen-im-herbst-die-besten-spartipps-fuer-die-goldene-jahreszeit/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `663ba4fc43042b66ff99` | luecke | 2 T | Text unverändert seit dem Befund | Saisonales Gemüse ist in der Haupterntezeit oft ca. 40 % – 60 % günstiger als außerhalb der Saison; das ist ein Rechenbeispiel. | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |
| `82055525fc0132246299` | luecke | 2 T | Text unverändert seit dem Befund | Entlüften – 5 min pro Heizkörper, spart bis zu 5 % des Verbrauchs; das ist ein Modellwert. | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |
| `9f6952efebf7d8c6ab2e` | luecke | 2 T | Text unverändert seit dem Befund | Nur bei Ablauf am 31. Dezember und einem Monat Kündigungsfrist ist der 30. November der reguläre Stichtag. | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |
| `ab9c935f979b868d8841` | luecke | 2 T | Text unverändert seit dem Befund | Bei angenommenen 2.000 € verbrauchsabhängigen Heizkosten im Jahr entsprechen 8 % weniger Verbrauch 160 €. | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 663ba4fc43042b66ff99 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 82055525fc0132246299 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 9f6952efebf7d8c6ab2e --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ab9c935f979b868d8841 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-10-07-dsl-anbieter-wechseln-warum-treue-dich-bares-geld-kostet` · **LIVE** (blockiert) · Risikoklasse erhoeht · 4 Befund(e)

Datei: `content/posts/2026-10-07-dsl-anbieter-wechseln-warum-treue-dich-bares-geld-kostet/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `0862d76bfb5a19057926` | luecke | 2 T | Text unverändert seit dem Befund | Meist nichts. Der neue Anbieter übernimmt die Portierung. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |
| `5840903607078278ac92` | luecke | 2 T | Text unverändert seit dem Befund | Die anfängliche Bindung darf bei Internetverträgen nicht länger als 24 Monate sein ([§ 56 TKG]) | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |
| `c8e272981ba0d2c4f537` | luecke | 2 T | Text unverändert seit dem Befund | Ein Tarif mit höchstens zwölf Monaten Laufzeit muss dir ebenfalls angeboten werden ([§ 56 Absatz 1 TKG]) | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |
| `e7251952c94ea8212810` | luecke | 2 T | Text unverändert seit dem Befund | Der Wechsel soll den Anschluss nicht länger als einen Arbeitstag unterbrechen. Das regelt § 59 Absatz 2 TKG. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 0862d76bfb5a19057926 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 5840903607078278ac92 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c8e272981ba0d2c4f537 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e7251952c94ea8212810 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-10-12-haushaltskosten-reduzieren-so-gewinnst-du-die-kontrolle` · **LIVE** (blockiert) · Risikoklasse standard · 4 Befund(e)

Datei: `content/posts/2026-10-12-haushaltskosten-reduzieren-so-gewinnst-du-die-kontrolle/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `4db094b921c9c90bdb99` | luecke | 2 T | Text unverändert seit dem Befund | Keine Quelle für die Aussage, dass die Grundversorgung gesetzlich garantiert ist. | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |
| `77e26ed8030c93d096dc` | luecke | 2 T | Text unverändert seit dem Befund | Keine Quelle für die Faustregel, dass Fixkosten maximal etwa die Hälfte des Nettoeinkommens betragen sollten. | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |
| `db9c0b67a94801732866` | luecke | 2 T | Text unverändert seit dem Befund | Keine Quelle für die Behauptung, dass ein neues Gesetz monatliche Kündigungen ermöglicht. | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |
| `f344ccf3edd576ba7da4` | luecke | 2 T | Text unverändert seit dem Befund | Keine Quelle für die Angabe, dass ein Stromanbieterwechsel online nur wenige Minuten dauert. | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 4db094b921c9c90bdb99 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 77e26ed8030c93d096dc --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden db9c0b67a94801732866 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden f344ccf3edd576ba7da4 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-11-13-geschenkkarte-was-du-beim-kauf-und-aufladen-wissen-musst` · **LIVE** (blockiert) · Risikoklasse standard · 5 Befund(e)

Datei: `content/posts/2026-11-13-geschenkkarte-was-du-beim-kauf-und-aufladen-wissen-musst/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `04475d72b6e87813b890` | luecke | 2 T | Text unverändert seit dem Befund | Keine Quelle für die genannte Aktivierungsgebühr von 4,95 € angegeben. | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/bekanntgabe-des-basiszinssatzes-zum-1-januar-2027-anpassung-auf-2-02--1019710) |
| `3b5b2135f91cdcc02949` | luecke | 2 T | Text unverändert seit dem Befund | Fehlende Belegangabe für die Aussage, dass eine Barauszahlung in der Regel nicht vorgesehen ist. | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/ezb/ezb-aktualisiert-makroprudenzielle-strategie-fuer-den-bankensektor-und-legt-fokus-auf-aufbau-freigebbarer-kapitalpuffer-945140) |
| `3f246c74c41dc0111081` | luecke | 2 T | Text unverändert seit dem Befund | Keine Quelle für die gesetzliche Verjährungsfrist von drei Jahren für Gutscheine angegeben. | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/bekanntgabe-des-basiszinssatzes-zum-1-januar-2027-anpassung-auf-2-02--1019710) |
| `9ecc1b160748ea851a9c` | luecke | 2 T | Text unverändert seit dem Befund | Keine Quelle für die Behauptung, dass Gutscheininhaber im Insolvenzfall ganz hinten stehen, angegeben. | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/ezb/eurosystem-veroeffentlicht-positionspapier-mit-konkreten-vorschlaegen-zur-bevorstehenden-reform-des-eu-aufsichtsrahmens-945100) |
| `e479cdbd9c8e81a8f025` | luecke | 2 T | Text unverändert seit dem Befund | Fehlende Belegangabe für die behauptete monatliche Servicegebühr bei Inaktivität. | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/ezb/ezb-aktualisiert-makroprudenzielle-strategie-fuer-den-bankensektor-und-legt-fokus-auf-aufbau-freigebbarer-kapitalpuffer-945140) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 04475d72b6e87813b890 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3b5b2135f91cdcc02949 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3f246c74c41dc0111081 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 9ecc1b160748ea851a9c --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e479cdbd9c8e81a8f025 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-08-14-gasrechnung-senken-fehler-im-spaetsommer-vermeiden` · **LIVE** (blockiert) · Risikoklasse standard · 1 Befund(e)

Datei: `content/posts/2026-08-14-gasrechnung-senken-fehler-im-spaetsommer-vermeiden/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `ee51e2741c0f51da9534` | luecke | 0 T | Text unverändert seit dem Befund | Der Oktober ist dafür ein guter Monat. | – |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ee51e2741c0f51da9534 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-09-11-guenstig-durch-den-winter-heizungs-check-im-spaetsommer` · **LIVE** (blockiert) · Risikoklasse standard · 1 Befund(e)

Datei: `content/posts/2026-09-11-guenstig-durch-den-winter-heizungs-check-im-spaetsommer/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `96e87ecf842514cd0269` | luecke | 0 T | Text unverändert seit dem Befund | Bei 18.000 kWh im Jahr macht schon ein Cent Preisunterschied rund 180 € im Jahr aus; das ist ein Modellwert. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 96e87ecf842514cd0269 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-09-20-gasrechnung-senken-spaetsommer-check-spart-hunderte-euro` · **LIVE** (blockiert) · Risikoklasse standard · 3 Befund(e)

Datei: `content/posts/2026-09-20-gasrechnung-senken-spaetsommer-check-spart-hunderte-euro/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `264c091aac928b06ed23` | luecke | 0 T | Text unverändert seit dem Befund | Bei zentraler Heizung tritt die Heizkostenabrechnung an die Stelle eines eigenen Gasvertrags; den Anbieter kannst du dann häufig nicht selbst wechseln, wobei dies nicht immer belegt ist. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `5a25ddcd4aa09d063d92` | praezision | 0 T | Text unverändert seit dem Befund | Ein Tarifabstand von 300 € ist dringlicher als eine Thermostateinstellung für fünf Euro; das ist ein Modellwert. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `63f8afa26e15923e859e` | luecke | 0 T | Text unverändert seit dem Befund | Bei 18.000 kWh Jahresverbrauch macht schon 1 Cent pro kWh rechnerisch rund 180 € im Jahr aus. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 264c091aac928b06ed23 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 5a25ddcd4aa09d063d92 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 63f8afa26e15923e859e --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-10-09-balkonkraftwerk-foerderung-so-holst-du-dir-geld-zurueck` · **LIVE** (blockiert) · Risikoklasse standard · 3 Befund(e)

Datei: `content/posts/2026-10-09-balkonkraftwerk-foerderung-so-holst-du-dir-geld-zurueck/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `3cd72b529d5798ecc13f` | luecke | 0 T | Text unverändert seit dem Befund | Der Bund zahlt für Balkonkraftwerke keinen Zuschuss an Privathaushalte. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `9a8af8f58e0f0cf08538` | luecke | 0 T | Text unverändert seit dem Befund | Die BAFA fördert keine Balkonkraftwerke. | – |
| `a308f98c9d23da43b94b` | luecke | 0 T | Text unverändert seit dem Befund | Ein regionaler Zuschuss beträgt 100 €. | – |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3cd72b529d5798ecc13f --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 9a8af8f58e0f0cf08538 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a308f98c9d23da43b94b --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-10-24-etf-sparplan-starten-schritt-fuer-schritt-zum-monatlichen` · **LIVE** (blockiert) · Risikoklasse erhoeht · 3 Befund(e)

Datei: `content/posts/2026-10-24-etf-sparplan-starten-schritt-fuer-schritt-zum-monatlichen/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `c7bafbddc103c3d5c136` | luecke | 0 T | Text unverändert seit dem Befund | Bei einem günstigen Anbieter liegen deine Kosten unter 0,2 % des Kapitals; das ist ein Modellwert. | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |
| `e14269917c362bb58b96` | luecke | 0 T | Text unverändert seit dem Befund | Bei 5 % Rendite im Jahr entstehen rund 30.000 €. | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |
| `e8fe54706b3912e7c826` | luecke | 0 T | Text unverändert seit dem Befund | Ein Index wie der MSCI World enthält über 1.500 Firmen aus der ganzen Welt; das ist ein Beispielwert. | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c7bafbddc103c3d5c136 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e14269917c362bb58b96 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e8fe54706b3912e7c826 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-09-23-einlagensicherung-wie-viel-guthaben-geschuetzt-ist` · **LIVE** · Risikoklasse erhoeht · 1 Befund(e)

Datei: `content/posts/2026-09-23-einlagensicherung-wie-viel-guthaben-geschuetzt-ist/index.md`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `5c096f87730532352820` | luecke | 39 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Gesetze nennen konkrete Auszahlungsfristen im Einlagensicherungsfall. | – |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 5c096f87730532352820 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `versicherungen` · nicht im Live-Bestand · 7 Befund(e)

Seite: `versicherungen`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `30d1471b67c834cdaf78` | luecke | 33 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Angabe einer dreimonatigen Kündigungsfrist für die meisten Sachversicherungen (Haftpflicht, Hausrat) fehlt eine belegbare Quelle. | – |
| `360dbd44c71db04f43e0` | luecke | 63 T | Altbestand ohne Fassungs-Hash – am heutigen Text prüfen | Preisangaben für die Privathaftpflicht (35 – 65 € jährlich) werden ohne Quellenangabe genannt. | [Quelle](https://www.gdv.de/gdv/medien/medieninformationen) |
| `a4f736ca6f8f1a70fe60` | praezision | 63 T | Altbestand ohne Fassungs-Hash – am heutigen Text prüfen | Der Hinweis, dass ein jährlicher Kfz‑Wechsel‑Check zum Stichtag 30. November „fast immer“ zu Einsparungen führt, ist pauschal und nicht durch konkrete Daten gestützt. | – |
| `c2de49121dea2b8b7cc6` | luecke | 63 T | Altbestand ohne Fassungs-Hash – am heutigen Text prüfen | Die Empfehlung einer Mindestdeckungssumme von 50 Millionen Euro für Personen‑, Sach‑ und Vermögensschäden in der Privathaftpflicht wird nicht durch eine Quelle belegt. | [Quelle](https://www.gdv.de/gdv/medien/medieninformationen) |
| `de9bc512fad04e99c1da` | praezision | 63 T | Altbestand ohne Fassungs-Hash – am heutigen Text prüfen | Die Aussage, dass Elementarschäden bei Wohn‑ und Hausratversicherung „unverzichtbar“ seien, ist ein unqualifiziertes Superlativ ohne messbare Grundlage. | – |
| `e7ab68c9e3b2f443c904` | luecke | 63 T | Altbestand ohne Fassungs-Hash – am heutigen Text prüfen | Die Behauptung, dass ein Kfz‑Wechsel zum 30. November jährlich 100 – 300 € spart, fehlt jede belegbare Marktinformation. | [Quelle](https://www.gdv.de/gdv/medien/medieninformationen) |
| `9da741aab8f9f9f8d522` | luecke | 2 T | Text unverändert seit dem Befund | Kündigungsfrist von drei Monaten ohne Quelle | [Quelle](https://www.gdv.de/gdv/medien/medieninformationen) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 30d1471b67c834cdaf78 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 360dbd44c71db04f43e0 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a4f736ca6f8f1a70fe60 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c2de49121dea2b8b7cc6 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden de9bc512fad04e99c1da --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e7ab68c9e3b2f443c904 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 9da741aab8f9f9f8d522 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-10-30-kostenloses-girokonto-ohne-gebuehren-finden` · nicht im Live-Bestand · 6 Befund(e)

Seite: `2026-10-30-kostenloses-girokonto-ohne-gebuehren-finden`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `176642ea8acfa44f1152` | luecke | 62 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Behauptung, dass Inlands‑Überweisungen in der Regel kostenlos sind, fehlt eine entsprechende Quelle. | – |
| `2520f45d441ef87614e3` | luecke | 62 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Behauptung, dass ein kostenloses Girokonto keine reguläre Kontoführungsgebühr erhebt, wird nicht durch die bereitgestellten Quellen belegt. | – |
| `33bda5941052d9334598` | luecke | 62 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Quantitative Aussage, dass ein kostenloses Girokonto mindestens ein Drittel der bisherigen Kontokosten einsparen kann, ist unbelegt. | – |
| `7406eaba3aa749c46f4b` | luecke | 62 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Zeitangabe, dass die Kontoeröffnung meist innerhalb weniger Werktage abgeschlossen ist, wird nicht durch die genannten Quellen gestützt. | – |
| `9f47e6d2aa8cf2a8ff91` | luecke | 62 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Angabe, dass die meisten Banken ein Mindestguthaben von ein paar hundert Euro verlangen, fehlt eine fundierte Quelle. | – |
| `c1c0fe2b605f9c5f2adf` | praezision | 13 T | Text unverändert seit dem Befund | Die Empfehlung eines Portals als 'unabhängig' ohne Angabe von Auswahlkriterien oder Marktabdeckung ist unpräzise; Portale zeigen systembedingt nur eine Auswahl. | – |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 176642ea8acfa44f1152 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 2520f45d441ef87614e3 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 33bda5941052d9334598 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 7406eaba3aa749c46f4b --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 9f47e6d2aa8cf2a8ff91 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c1c0fe2b605f9c5f2adf --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-11-02-last-minute-urlaubsangebote-sichern` · nicht im Live-Bestand · 11 Befund(e)

Seite: `2026-11-02-last-minute-urlaubsangebote-sichern`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `0a2bec9dc02e16c057ee` | luecke | 59 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die 50‑30‑20‑Regel für die Urlaubsbudget‑Aufteilung wird ohne Quellenangabe präsentiert. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |
| `274c32d1a16e9dffcf1a` | luecke | 59 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Angabe, dass das Weglassen der Vollkasko‑Selbstbeteiligung die Kosten um 10 % bis 20 % senken kann, ist nicht mit einer Quelle belegt. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |
| `5c572a933edece129bba` | luecke | 59 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Aussage, dass Stornogebühren häufig einem Tagespreis entsprechen, ist unbelegt. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |
| `9d9d4afc8d6c421a0d14` | luecke | 59 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Behauptung, dass Last‑Minute‑Deals wegen Restkapazitäten zu niedrigeren Preisen führen, fehlt eine fundierte Quelle. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |
| `fb50388539a0e8b4461c` | praezision | 59 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Empfehlung, ausschließlich CHECK24 für den Mietwagenvergleich zu nutzen, ist ein unqualifiziertes Superlativ ohne Messgrundlage. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |
| `3420aeae6aa6ed6b88c0` | luecke | 29 T | Text unverändert seit dem Befund | Die Kosten sinken scheinbar kurz vor dem Start der Reise. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |
| `6c8716aa989c64b340d5` | luecke | 29 T | Text unverändert seit dem Befund | Die Firmen verlangen Preise weit über dem Markt. Das vermeidest du durch eine gute Planung. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |
| `33d21fa4f9732d45dda4` | luecke | 0 T | Text unverändert seit dem Befund | Eine Faustregel besagt: Ohne diesen Schutz sinkt der Preis oft um 10 bis 20 %. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |
| `a6f53b60c3f4f90df3ab` | luecke | 0 T | Text unverändert seit dem Befund | Die Firmen verlangen Preise weit über dem Markt. | – |
| `b7697b146ccb2e8b4e98` | praezision | 0 T | Text unverändert seit dem Befund | Die Kosten sinken scheinbar kurz vor dem Start der Reise. Die Firmen wollen ihre Autos nicht ungenutzt stehen lassen. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |
| `da7567cdffcbf8e622d2` | luecke | 0 T | Text unverändert seit dem Befund | Viele Verträge erlauben eine kostenlose Stornierung. Das geht oft bis 24 Stunden vor dem Start der Miete. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 0a2bec9dc02e16c057ee --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 274c32d1a16e9dffcf1a --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 5c572a933edece129bba --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 9d9d4afc8d6c421a0d14 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden fb50388539a0e8b4461c --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3420aeae6aa6ed6b88c0 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 6c8716aa989c64b340d5 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 33d21fa4f9732d45dda4 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a6f53b60c3f4f90df3ab --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden b7697b146ccb2e8b4e98 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden da7567cdffcbf8e622d2 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-11-04-guenstigen-mietwagen-fuer-den-urlaub-buchen` · nicht im Live-Bestand · 12 Befund(e)

Seite: `2026-11-04-guenstigen-mietwagen-fuer-den-urlaub-buchen`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `785eee76d888bb05ad96` | luecke | 57 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die im Rechenbeispiel genutzte Kilometerpauschale von 0,20 €/km wird als Referenzwert ohne Quellenangabe (z. B. Branchenverband) angeführt. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |
| `843ec148e23841b7bf35` | luecke | 57 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Der als Handlungsschritt empfohlene '4K-Prüfpfad' wird im Text nicht erläutert und ist in der genannten Quelle nicht enthalten. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |
| `def43a04853be4c35f7f` | luecke | 57 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Preisprognose (Anstieg in den letzten 3 Wochen) und der empfohlene Buchungsvorlauf (3-4 Wochen) sind Marktdaten ohne Beleg durch die Fachquelle. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |
| `f064ea49ccefde26aef9` | praezision | 57 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Das Versprechen, CHECK24 vergleiche 'alle großen Anbieter', ist ein Vollständigkeitsversprechen ohne Nennung von Auswahlkriterien oder der Marktabdeckung. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |
| `9d7beece3f3b4d9525a9` | praezision | 27 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Zusicherung eines 'ehrlichen Preises' auf Portalen ignoriert die rechtliche Praxis intransparenter Preisgestaltung in der Reisebranche. | – |
| `cbc38336cac13950beaf` | praezision | 27 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Behauptung geräteabhängiger Preise (Handy vs. Tablet) ist eine Marktdaten-Aussage ohne Beleg oder eigene Messung. | – |
| `f8974e370153e12df1f8` | praezision | 27 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Das Versprechen einer Marktübersicht ('viele Firmen auf einen Blick') ist ohne Nennung von Auswahlkriterien unpräzise; Portale zeigen systembedingt nur eine Auswahl. | – |
| `1557c4212c1192d74934` | praezision | 26 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Aussage zum Endpreis vernachlässigt, dass Preiswerbung laut Rechtsprechung keine Rabatte enthalten darf, die an kostenpflichtige Programme gebunden sind. | – |
| `7a68e4da8a1609e645cc` | luecke | 26 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die pauschale Ersparnis von 10 bis 20 % in kleinen Städten ist ein Marktfakt ohne Referenzwert; die Themen-Übersicht der Quelle belegt keine konkreten Prozentwerte. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |
| `846d558b185b948e8fc0` | luecke | 26 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Angabe zu Preissteigerungen in den letzten drei Wochen ist ein Marktdatum ohne Beleg; die angegebene Quelle ist eine allgemeine Übersichtsseite ohne diese Daten. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |
| `da07e6bf34ab969f5c4b` | luecke | 26 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die saisonale Preisprognose für eine Buchung drei Monate im Voraus ist ohne Datenbasis oder wörtliche Fundstelle in der genannten Quelle aufgeführt. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |
| `f16af03f7c4758cae21c` | praezision | 26 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Das Versprechen eines ehrlichen Endpreises ist ohne Hinweis auf intransparente Preisgestaltungen in der Reisebranche unpräzise. | – |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 785eee76d888bb05ad96 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 843ec148e23841b7bf35 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden def43a04853be4c35f7f --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden f064ea49ccefde26aef9 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 9d7beece3f3b4d9525a9 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden cbc38336cac13950beaf --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden f8974e370153e12df1f8 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1557c4212c1192d74934 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 7a68e4da8a1609e645cc --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 846d558b185b948e8fc0 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden da07e6bf34ab969f5c4b --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden f16af03f7c4758cae21c --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-09-23-5-einfache-frugalismus-tricks-fuer-den-alltag` · nicht im Live-Bestand · 7 Befund(e)

Seite: `2026-09-23-5-einfache-frugalismus-tricks-fuer-den-alltag`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `82cc87314e0d4fcb21e9` | luecke | 56 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die kalkulierte Ersparnis bei Energiekosten (15 €/Monat) berücksichtigt nicht den aktuellen Markttrend massiv steigender Preise (+14,9 % bei Energie). | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |
| `bd5ee70c85ec7db78f26` | luecke | 56 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die pauschalen Jahressparwerte von 300 € bis 1.000 € werden in Marktfakten-Positur ohne Nennung einer Referenzquelle oder eines Absenders (z. B. Destatis) aufgeführt. | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |
| `f83f21c1f2e2012f672e` | praezision | 56 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Sparversprechen im Bereich Lebensmittel vernachlässigen die Inflationsrate bei Nahrungsmitteln (+0,4 %), was Modellrechnungen ohne Inflationsbereinigung ungenau macht. | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |
| `00c14c25f631fa64fc9a` | praezision | 7 T | Text unverändert seit dem Befund | Schon einfache Routinen sparen oft 300 € bis 1.000 € pro Jahr | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |
| `5f90d8f13118fe2ea319` | praezision | 7 T | Text unverändert seit dem Befund | Ein separates Tagesgeldkonto schützt gute Vorsätze oft besser als reine Disziplin. | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |
| `a48fc3478a2c9185300c` | luecke | 7 T | Text unverändert seit dem Befund | Im Oktober 2026 lag die Teuerung bei +2,8 %, bei Energie bei +14,9 % und bei Nahrungsmitteln bei +0,4 % | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |
| `abeffccf9612bc378c2f` | praezision | 7 T | Text unverändert seit dem Befund | Dann sparst du zusammen 44 € pro Monat. Das sind 528 € pro Jahr. | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 82cc87314e0d4fcb21e9 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden bd5ee70c85ec7db78f26 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden f83f21c1f2e2012f672e --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 00c14c25f631fa64fc9a --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 5f90d8f13118fe2ea319 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a48fc3478a2c9185300c --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden abeffccf9612bc378c2f --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-11-06-guenstige-fluege-fuer-den-spaetsommer-finden` · nicht im Live-Bestand · 11 Befund(e)

Seite: `2026-11-06-guenstige-fluege-fuer-den-spaetsommer-finden`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `0e68294e193918d5b5b0` | luecke | 55 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Der Text nennt eine angeblich gängige Faustregel von 20 % Rabatt im Spätsommer (Beispiel 300 € → 240 €) ohne Quellenangabe. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |
| `4d91ef71fa76febdb769` | luecke | 55 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Es wird angegeben, dass Flüge an Dienstagen und Mittwochen günstiger seien und an Freitagen bzw. Sonntagen teurer, ohne Beleg. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |
| `5b427fb4f05b475d9a89` | luecke | 55 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Empfehlung, Flüge vier bis acht Wochen im Voraus zu buchen, weil die Preise dann am niedrigsten seien, wird nicht belegt. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |
| `e933e34672f0b6464d1e` | luecke | 55 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Der Artikel behauptet, dass im Spätsommer die Nachfrage nach Flügen sinkt und dadurch die Preise fallen, ohne dafür eine Quelle anzugeben. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |
| `eb6a47df5535fa267a82` | luecke | 55 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Behauptet wird, dass Kombi‑Deals für Flug + Mietwagen typischerweise 5–15 % Einsparungen bringen, ohne Nachweis. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |
| `25fda880eb9b6c145912` | luecke | 27 T | Text unverändert seit dem Befund | Kombinierte Buchungen von Flug und Mietwagen sparen häufig zwischen 5 % und 15 % vom Gesamtpreis. | – |
| `ab787947c9864bc71c9d` | luecke | 27 T | Text unverändert seit dem Befund | Fliegen Sie lieber am Dienstag oder Mittwoch – diese Wochentage sind günstiger als Freitag oder Sonntag. | – |
| `9448fdde4ec5b1b07504` | luecke | 26 T | Text unverändert seit dem Befund | Die konkrete Gebührenersparnis für den Online-Check-in (20 bis 50 €) ist nicht durch die vorliegenden Marktdaten belegt. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |
| `e1fff3418acbedfc8e8d` | praezision | 26 T | Text unverändert seit dem Befund | Die Bewertung des Portals als „sehr gute Hilfe“ ist ein Superlativ ohne messbare Daten oder einen Vergleich der Marktabdeckung. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |
| `e5ba34c1e60d841b08d0` | praezision | 26 T | Text unverändert seit dem Befund | Die behauptete Ersparnis gegenüber Bahntickets ist unpräzise, da die Preisgestaltung im Fernverkehr laut vzbv intransparent und schwer nachvollziehbar ist. | – |
| `ef8c5a8475d43086599d` | luecke | 26 T | Text unverändert seit dem Befund | Das empfohlene Buchungsfenster von vier bis acht Wochen ist eine saisonale Preisprognose ohne Beleg durch Marktdaten. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 0e68294e193918d5b5b0 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 4d91ef71fa76febdb769 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 5b427fb4f05b475d9a89 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e933e34672f0b6464d1e --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden eb6a47df5535fa267a82 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 25fda880eb9b6c145912 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ab787947c9864bc71c9d --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 9448fdde4ec5b1b07504 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e1fff3418acbedfc8e8d --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e5ba34c1e60d841b08d0 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ef8c5a8475d43086599d --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `strom-sparen` · nicht im Live-Bestand · 11 Befund(e)

Seite: `strom-sparen`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `0f248aaad2d2b8d87d0d` | luecke | 55 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die im Marktradar angegebenen Durchschnittspreise für Strom (37,3 ct/kWh) und Gas (12,23 ct/kWh) werden ohne Quellenangabe genannt. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `3a69bd57886154a18b8e` | luecke | 55 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Aussage, dass bei Preiserhöhungen ein gesetzliches 14‑tägiges Sonderkündigungsrecht besteht, fehlt eine rechtliche Quellenangabe. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `4f777954306ac7b21e03` | luecke | 55 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Behauptung, dass ein Lieferantenwechsel und ein technischer Anschlusswechsel nicht dasselbe seien, wird nicht durch eine Quelle belegt. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `0f50e78c8667f4664ceb` | luecke | 27 T | Text unverändert seit dem Befund | Die Bundesnetzagentur führt aktuell Aufsichtsverfahren gegen Energielieferanten durch; die Aufsicht betrifft somit nicht nur Netzentgelte, sondern auch das Marktverhalten. | – |
| `77870ec75dd5e8324253` | luecke | 27 T | Text unverändert seit dem Befund | Die begriffliche Abgrenzung zwischen Grundversorgung und Sonderverträgen ist für Leser kritisch, da laut vzbv 49 % der Haushalte den Unterschied nicht kennen. | – |
| `adbfefe154a975920617` | praezision | 27 T | Text unverändert seit dem Befund | Neben der Kündigung können Preiserhöhungen auch rechtlich unzulässig sein; das OLG Hamm gab einer Sammelklage gegen ExtraEnergie wegen unzulässiger Erhöhungen statt. | – |
| `dac275902f249cdce8c8` | praezision | 27 T | Text unverändert seit dem Befund | Preisgarantien schützen nicht vor einer kurzfristigen Einstellung der Belieferung durch den Anbieter, wie der Fall der Marke „grüüün“ (Münch Energie) zum 31.10.2026 zeigt. | – |
| `1d434feb15b96b45131e` | praezision | 26 T | Text unverändert seit dem Befund | Eine Preisgarantie schützt nicht vor der einseitigen Einstellung der Belieferung durch den Anbieter, wie der Fall der Marke grüüün (Münch Energie) zum 31.10.2026 trotz 10-jähriger Zusage zeigt. | – |
| `82f380743affc0c80010` | luecke | 26 T | Text unverändert seit dem Befund | Die regulatorische Basis für die Veröffentlichung von Marktdaten wurde durch die Festlegung HEDWIG der Bundesnetzagentur Ende November 2026 neu definiert. | – |
| `89f0869bb7a1f164b81b` | praezision | 26 T | Text unverändert seit dem Befund | Gegen unzulässige Preiserhöhungen ist neben der Kündigung auch der Rechtsweg über Sammelklagen möglich, wie ein erfolgreiches Urteil gegen ExtraEnergie zeigt. | – |
| `e03a5540799bf0f8058e` | luecke | 26 T | Text unverändert seit dem Befund | Fast die Hälfte der Haushalte (49 %) kennt den Unterschied zwischen Grundversorgung und Sonderverträgen nicht; eine explizite Abgrenzung fehlt im Ratgeber. | – |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 0f248aaad2d2b8d87d0d --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3a69bd57886154a18b8e --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 4f777954306ac7b21e03 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 0f50e78c8667f4664ceb --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 77870ec75dd5e8324253 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden adbfefe154a975920617 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden dac275902f249cdce8c8 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1d434feb15b96b45131e --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 82f380743affc0c80010 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 89f0869bb7a1f164b81b --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e03a5540799bf0f8058e --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-11-22-strompreis-2026-herbst-check-fuer-deine-stromkosten` · nicht im Live-Bestand · 6 Befund(e)

Seite: `2026-11-22-strompreis-2026-herbst-check-fuer-deine-stromkosten`

Herkunft nach Datums-Lift: `2026-11-09-strompreis-2026-herbst-check-fuer-deine-stromkosten` → `2026-11-22-strompreis-2026-herbst-check-fuer-deine-stromkosten`. Befund-ID und Fassungsanker bleiben unverändert; das Re-Dating ist keine fachliche Entscheidung.

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `1c6e4d2f12da24ec4081` | luecke | 53 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Der Hinweis, dass ein Anbieterwechsel im Durchschnitt 3‑6 Wochen dauert, fehlt eine nachweisbare Quelle. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `5b539daf371f7362a3ef` | praezision | 53 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Empfehlung, dynamische Tarife erforderten zwingend einen Smart Meter, wird ohne Angabe von Voraussetzungen, Kosten oder Verfügbarkeit präzisiert. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `77d809de9e06d1d6910d` | luecke | 53 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Es wird eine Prognose für den Strompreis 2026 angegeben („Trends erkennen“, „Netzentgelte steigen“), ohne dass dafür aktuelle Marktdaten oder offizielle Prognosen genannt werden. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `f227178fbda2cc59c350` | luecke | 53 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Aussage, dass Ökostrom‑Tarife häufig günstiger als die Grundversorgung seien, wird nicht durch eine Quelle belegt. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `0d13cc04d07b47167b36` | luecke | 25 T | Text unverändert seit dem Befund | Bei einer Insolvenz springt sofort der örtliche Grundversorger ein. | – |
| `47c93f0dab491c04700e` | luecke | 25 T | Text unverändert seit dem Befund | Ein Wechsel dauert meist nur 15 Minuten (Beispielrechnung). | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1c6e4d2f12da24ec4081 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 5b539daf371f7362a3ef --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 77d809de9e06d1d6910d --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden f227178fbda2cc59c350 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 0d13cc04d07b47167b36 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 47c93f0dab491c04700e --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-10-08-energie-update-was-sich-jetzt-fuer-dich-aendert` · nicht im Live-Bestand · 7 Befund(e)

Seite: `2026-10-08-energie-update-was-sich-jetzt-fuer-dich-aendert`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `1d448c9cdc2618ef9bdf` | luecke | 52 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Der Hinweis, dass Festpreis‑Tarife in der Regel einen Aufschlag enthalten, fehlt jede Beleggrundlage. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `2188f6b0006eb0607871` | luecke | 52 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Behauptung, die Bundesnetzagentur fordere die getrennte Angabe von Grund‑ und Arbeitspreis, wird nicht durch die verlinkte Quelle belegt. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `33917254a91a1c551389` | praezision | 52 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Aussage, dass variable Tarife mit Preisgarantie oder Deckel im Vergleich „selten ganz oben“ stehen, ist ein untermauertes Superlativ ohne Messgröße. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `82badcfa80493134c12a` | luecke | 52 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Aussage, dass variable Tarife das Marktpreisrisiko vollständig auf den Kunden übertragen, wird ohne Quellenangabe gemacht. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `b44fd9621fb708f45c90` | luecke | 52 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Behauptung, dass sich die Energiemärkte 2026 wieder stärker bewegen, wird ohne aktuelle Marktdaten belegt. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `0e96d6a16db7beae63d1` | luecke | 4 T | Text unverändert seit dem Befund | Behauptung über steigende Preis‑Volatilität fehlt jede Datenbasis. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `5e24f99102944695f5ca` | praezision | 4 T | Text unverändert seit dem Befund | Allgemeine Aussage, dass Anbieter bei Festpreisen das Risiko übernehmen und einen Aufschlag kalkulieren, ist unbelegt. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1d448c9cdc2618ef9bdf --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 2188f6b0006eb0607871 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 33917254a91a1c551389 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 82badcfa80493134c12a --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden b44fd9621fb708f45c90 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 0e96d6a16db7beae63d1 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 5e24f99102944695f5ca --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-11-09-handytarife-vergleichen-so-findest-du-den-guenstigsten-tarif` · nicht im Live-Bestand · 10 Befund(e)

Seite: `2026-11-09-handytarife-vergleichen-so-findest-du-den-guenstigsten-tarif`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `3efe31a371440636f465` | luecke | 52 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Empfehlung, den Handytarif einmal jährlich bzw. vierteljährlich zu prüfen, fehlt eine Quellenangabe. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |
| `49c1a762c2df16c52b7a` | luecke | 52 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Der Artikel behauptet, dass Verträge nach sechs Monaten die Preise erhöhen, ohne dafür eine Quelle anzugeben. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |
| `56c5b1f92a70c6ebeb0b` | praezision | 52 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Aussage, dass CHECK24 alle aktuellen Angebote liefert, ist ein Vollständigkeitsversprechen ohne Messgröße. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |
| `c6d20c93f94cee2ae5ae` | praezision | 52 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Regel „Datenvolumen halbieren, das du wirklich brauchst“ wird als allgemeine Faustregel präsentiert, ohne Messdaten oder Quelle. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |
| `f6a30c4191c47f5cdf0a` | luecke | 52 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Faustregel, dass zusätzliche Gebühren mindestens 5 % der Grundgebühr betragen müssen, wird nicht belegt. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |
| `5286818e4c66ad5c1c0b` | luecke | 4 T | Text unverändert seit dem Befund | Nach sechs Monaten steigt der Preis meistens stark an. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |
| `686481055dbfc4900965` | luecke | 4 T | Text unverändert seit dem Befund | Ein Rabatt von 50 % gilt oft nur für drei Monate. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |
| `96d2938f45dced8d97d6` | luecke | 4 T | Text unverändert seit dem Befund | Der Preis für dein Handy steigt jedes Jahr ein bisschen an. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |
| `aee4e23061d025870fa8` | praezision | 4 T | Text unverändert seit dem Befund | In Städten ist das Netz meistens sehr gut, auf dem Land gibt es oft noch Lücken. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |
| `d3b46a1cc266b648f9ac` | luecke | 4 T | Text unverändert seit dem Befund | Die Rufnummernportierung kostet seit einiger Zeit keine Gebühr mehr. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3efe31a371440636f465 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 49c1a762c2df16c52b7a --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 56c5b1f92a70c6ebeb0b --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c6d20c93f94cee2ae5ae --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden f6a30c4191c47f5cdf0a --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 5286818e4c66ad5c1c0b --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 686481055dbfc4900965 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 96d2938f45dced8d97d6 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden aee4e23061d025870fa8 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d3b46a1cc266b648f9ac --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-09-29-konto-karten-update-was-sich-jetzt-fuer-dich-aendert` · nicht im Live-Bestand · 5 Befund(e)

Seite: `2026-09-29-konto-karten-update-was-sich-jetzt-fuer-dich-aendert`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `2140cb752c4069ae86a0` | luecke | 51 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Für die herkömmliche Girocard werden häufig Gebühren von etwa 0,99 Euro monatlich erhoben – Angabe fehlt in den bereitgestellten Quellen. | [Quelle](https://www.verbraucherzentrale.de/aktuelle-meldungen) |
| `766e3df5f10bb91ff03b` | luecke | 51 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Ein schneller Kontowechsel sei jederzeit kostenlos und sichere dauerhaft die besten Zinsen – diese Aussage fehlt in den bereitgestellten Quellen. | [Quelle](https://www.tagesschau.de/wirtschaft/unternehmen/faq-nvidia-spionage-100.html) |
| `d11731ee598db94f14c0` | luecke | 51 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Maestro‑Funktion soll seit Juli 2023 schrittweise eingestellt werden – keine Quelle dafür vorhanden. | [Quelle](https://www.verbraucherzentrale.de/aktuelle-meldungen) |
| `ef34d0d6243902be1bc9` | luecke | 51 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Befristete Sonderzinsen bei Tagesgeldkonten und deren starke Absenkung nach der Aktionsphase werden behauptet, ohne dass die angegebenen Quellen dies belegen. | [Quelle](https://www.tagesschau.de/wirtschaft/unternehmen/faq-nvidia-spionage-100.html) |
| `f48dd250f165f647c90a` | luecke | 51 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Viele Banken stellen ihre Standardkarten auf kostenlose Debit‑Visas oder Mastercards um – ohne aktuelle Quelle belegt. | [Quelle](https://www.verbraucherzentrale.de/aktuelle-meldungen) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 2140cb752c4069ae86a0 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 766e3df5f10bb91ff03b --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d11731ee598db94f14c0 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ef34d0d6243902be1bc9 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden f48dd250f165f647c90a --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `frugalismus` · nicht im Live-Bestand · 4 Befund(e)

Seite: `frugalismus`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `760cdea8544be9d1c7c0` | luecke | 51 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die im 'Zins-Marktradar Q4 2026' genannten Benchmark-Daten für Tagesgeld (3,10–3,45 %) und Dispozinsen (11,5–13,8 %) werden der Bundesbank und BaFin zugeschrieben, sind jedoch in den Recherche-Fundstellen nicht belegt. | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |
| `cacd65ac080f79a719ae` | praezision | 51 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Der Ratgeber thematisiert Fixkosten-Senkungen allgemein, lässt aber die laut Destatis signifikante Preissteigerung bei Energie (+12,2 %) unerwähnt, die den Spielraum für die angestrebte 50-Prozent-Quote prägt. | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |
| `d2bfec8aa9b7a0807f0e` | luecke | 51 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die 50–30–20-Budgetformel wird als Destatis-Standardmodell ausgewiesen; die angegebene Quelle des Statistischen Bundesamtes enthält jedoch nur Daten zum Verbraucherpreisindex, keine Budget-Verteilungsschlüssel. | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |
| `a8a1327b746590a865ec` | luecke | 4 T | Text unverändert seit dem Befund | Keine Quelle für die Aussage, dass ein Dispozins von 12,5 % jede Rendite vernichtet. | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 760cdea8544be9d1c7c0 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden cacd65ac080f79a719ae --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d2bfec8aa9b7a0807f0e --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a8a1327b746590a865ec --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-10-19-urlaubskasse-clever-aufbessern` · nicht im Live-Bestand · 6 Befund(e)

Seite: `2026-10-19-urlaubskasse-clever-aufbessern`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `17cddd994cefcdc30f31` | luecke | 50 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Ein Mietwagen ist oft ein teurer Posten. Er kostet meistens fast so viel wie der Flug oder das Hotel. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |
| `676fdb5ff70228b06bdc` | luecke | 50 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Geld sollte innerhalb von 48 Stunden zurück sein. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |
| `88051266499d4040f7f3` | luecke | 50 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Preise werden dort fair und offen gezeigt. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |
| `0d15b3d6fc3d79829571` | praezision | 24 T | Text unverändert seit dem Befund | Die Behauptung, Portale zeigten alle Kosten 'fair und offen', widerspricht der Feststellung der Verbraucherzentrale zur Intransparenz bei Reisepreisen. | – |
| `d0b47a658cf119b5967b` | luecke | 24 T | Text unverändert seit dem Befund | Die genannte Obergrenze für Kautionen (doppelter Wochenpreis) ist ein Referenzwert ohne Fundstelle in der Belegquelle. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |
| `d3412f3bba2a455a4bc8` | luecke | 24 T | Text unverändert seit dem Befund | Die geforderte Rückzahlungsfrist für Kautionen von 48 Stunden wird in der angegebenen Fachquelle nicht erwähnt. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 17cddd994cefcdc30f31 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 676fdb5ff70228b06bdc --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 88051266499d4040f7f3 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 0d15b3d6fc3d79829571 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d0b47a658cf119b5967b --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d3412f3bba2a455a4bc8 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-11-11-kreditkarte-ohne-jahresgebuehr-die-besten-kostenlosen-karten` · nicht im Live-Bestand · 8 Befund(e)

Seite: `2026-11-11-kreditkarte-ohne-jahresgebuehr-die-besten-kostenlosen-karten`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `228c9da3c42ee90e34bf` | luecke | 50 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Eine typische Auslandseinsatzgebühr liegt bei 1 % des Umsatzes. | – |
| `cc0de46a82ad90851506` | luecke | 50 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Du investierst 15 Minuten in den CHECK24‑Filter und sparst im Schnitt 5 Minuten pro Anbieter. | – |
| `d553d0d6c7706a69ad13` | luecke | 50 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Keine versteckten Kosten, wenn die Karte „keine Jahres‑ und keine Auslandseinsatzgebühr“ nennt. | – |
| `02b451faba197088765e` | luecke | 4 T | Text unverändert seit dem Befund | Ein Mindestentgelt pro Vorgang kann wichtiger sein als der auf den ersten Blick niedrige Prozentsatz. | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/bekanntgabe-des-basiszinssatzes-zum-1-januar-2027-anpassung-auf-2-02--1019710) |
| `6592f9dfb501a3d4ad4f` | luecke | 4 T | Text unverändert seit dem Befund | „Keine Jahresgebühr“ sagt noch nichts über Bargeldgebühren, Wechselkurse, Zinsen oder Kosten eines eventuell erforderlichen Kontos. | [Quelle](https://www.bundesbank.de/en/press/press-releases/announcement-of-the-basic-rate-of-interest-as-of-1-january-2027-adjustment-to-2-02--1019712) |
| `72ddda6d713ca29586ca` | luecke | 4 T | Text unverändert seit dem Befund | Bei voller Zahlung können bei Bargeld je nach Vertrag schon ab dem Tag der Abhebung Zinsen anfallen. | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/ezb/ezb-aktualisiert-makroprudenzielle-strategie-fuer-den-bankensektor-und-legt-fokus-auf-aufbau-freigebbarer-kapitalpuffer-945140) |
| `c26e8c37e7092f1c76c1` | luecke | 4 T | Text unverändert seit dem Befund | Prüfe den effektiven Jahreszins bei Kreditkarten. | [Quelle](https://www.bundesbank.de/en/press/press-releases/the-bundesbank-s-forecast-for-germany-german-economy-in-an-upswing-1019410) |
| `efb416307c0b216a93a8` | luecke | 4 T | Text unverändert seit dem Befund | Eine feste Zeitersparnis ist nicht belegt. | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/bekanntgabe-des-basiszinssatzes-zum-1-januar-2027-anpassung-auf-2-02--1019710) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 228c9da3c42ee90e34bf --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden cc0de46a82ad90851506 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d553d0d6c7706a69ad13 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 02b451faba197088765e --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 6592f9dfb501a3d4ad4f --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 72ddda6d713ca29586ca --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c26e8c37e7092f1c76c1 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden efb416307c0b216a93a8 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-11-13-tagesgeld-und-zinsen-so-parkst-du-dein-geld-sicher` · nicht im Live-Bestand · 5 Befund(e)

Seite: `2026-11-13-tagesgeld-und-zinsen-so-parkst-du-dein-geld-sicher`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `32467bdd3433317393b9` | luecke | 47 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Auszahlungsgebühr – selten, aber bei manchen Anbietern möglich. | [Quelle](https://www.bundesbank.de/de/presse/pressenotizen) |
| `ad932db898c534874507` | luecke | 47 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Durch die gesetzliche Einlagensicherung ist dein Geld bis zu einem hohen Betrag geschützt. | [Quelle](https://www.bundesbank.de/de/presse/pressenotizen) |
| `ccf8977f44f05ea2de0a` | luecke | 47 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Mindesteinlage – manchmal 1 000 €, häufig aber keine Mindestgrenze. | [Quelle](https://www.bundesbank.de/de/presse/pressenotizen) |
| `d561837e6b7d7ee02a8e` | luecke | 47 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Neukunden‑Zins – Oft 6‑12 Monate, danach Rückkehr zum Basissatz. | [Quelle](https://www.bundesbank.de/de/presse/pressenotizen) |
| `fc0e4ba836f5e544d957` | luecke | 47 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Kündigungsfrist – in der Regel sofort, bei Sonderkonditionen kann es Einschränkungen geben. | [Quelle](https://www.bundesbank.de/de/presse/pressenotizen) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 32467bdd3433317393b9 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ad932db898c534874507 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ccf8977f44f05ea2de0a --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d561837e6b7d7ee02a8e --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden fc0e4ba836f5e544d957 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-11-16-die-50-30-20-regel-bringt-ordnung-wohin-mit-dem-gehalt` · nicht im Live-Bestand · 17 Befund(e)

Seite: `2026-11-16-die-50-30-20-regel-bringt-ordnung-wohin-mit-dem-gehalt`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `30d4af7eef58e74bd3b6` | luecke | 46 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | 20 % des Einkommens für Sparen/Vorsorge | – |
| `676ef4593c35f53c18f1` | luecke | 46 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Faustregel: Fixkosten > 60 % erfordern Handlungsbedarf | – |
| `7fe714402ea2428ccea8` | luecke | 46 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | 50 % des Einkommens in lebensnotwendige Ausgaben | – |
| `9051f78fea0408adbe70` | luecke | 46 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Vertragschecks senken die Fixlast | – |
| `b11782f36d73e5a16b7a` | luecke | 46 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | 30 % des Einkommens für Wünsche | – |
| `2d1ad5d25bcd65c8d97e` | praezision | 18 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Unbelegter Superlativ ('Die besten Tarife') ohne Nennung von Auswahlkriterien oder einer Vergleichsmetrik. | – |
| `e7c56c7e5d7324a7324d` | luecke | 18 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die 60-Prozent-Schwelle für Fixkosten wird als pauschale Faustregel ohne Quellenbeleg oder Datengrundlage angeführt. | – |
| `22bf3cc75ff090026952` | praezision | 13 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die 50‑30‑20‑Regel ist für fast jedes Einkommen geeignet. | – |
| `63842a5456fc12f1c90e` | luecke | 13 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Regelmäßige Vertragschecks können die Fixlast senken und den Spielraum für Wünsche erhöhen. | – |
| `f08252247ff51df5074e` | praezision | 13 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Wenn deine Fixkosten dauerhaft mehr als 60 % deines Nettoeinkommens fressen, besteht dringender Handlungsbedarf bei deinen Verträgen. | – |
| `f23c87ce3ee2be2ed7f4` | luecke | 13 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Beim Abschluss über einen Link erhalten wir eine Provision – für dich entstehen keine Mehrkosten. | – |
| `f4ecb817eaa3ce1f2c2f` | luecke | 13 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Ein automatisiertes System hilft dabei, das Geld einteilen lernen dauerhaft umzusetzen. | – |
| `2e3a193a6db870584106` | luecke | 11 T | Text unverändert seit dem Befund | Behauptung, dass Vertragschecks die Fixlast senken, ohne Nachweis | [Quelle](https://www.bundesbank.de/de/presse/pressenotizen) |
| `38bcd1b1cfe8683ce5c7` | luecke | 11 T | Text unverändert seit dem Befund | Spezifische Schwelle von 60 % Fixkosten ohne belegbare Grundlage | [Quelle](https://www.bundesbank.de/de/presse/pressenotizen) |
| `a6fc20ba4ccf72743f2d` | luecke | 11 T | Text unverändert seit dem Befund | Angabe der 30 %‑Quote für persönliche Wünsche ohne Quelle | [Quelle](https://www.bundesbank.de/de/presse/pressenotizen) |
| `ae472b4b0bf5e8f18613` | luecke | 11 T | Text unverändert seit dem Befund | Angabe der 20 %‑Quote für Vorsorge ohne Quelle | [Quelle](https://www.bundesbank.de/de/presse/pressenotizen) |
| `c91fe6397da412c8423c` | luecke | 11 T | Text unverändert seit dem Befund | Angabe der 50 %‑Quote für Miete, Energie und Lebensmittel ohne Quelle | [Quelle](https://www.bundesbank.de/de/presse/pressenotizen) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 30d4af7eef58e74bd3b6 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 676ef4593c35f53c18f1 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 7fe714402ea2428ccea8 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 9051f78fea0408adbe70 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden b11782f36d73e5a16b7a --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 2d1ad5d25bcd65c8d97e --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e7c56c7e5d7324a7324d --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 22bf3cc75ff090026952 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 63842a5456fc12f1c90e --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden f08252247ff51df5074e --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden f23c87ce3ee2be2ed7f4 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden f4ecb817eaa3ce1f2c2f --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 2e3a193a6db870584106 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 38bcd1b1cfe8683ce5c7 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a6fc20ba4ccf72743f2d --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ae472b4b0bf5e8f18613 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c91fe6397da412c8423c --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-10-21-mietwagen-fallen-im-urlaub-vermeiden` · nicht im Live-Bestand · 8 Befund(e)

Seite: `2026-10-21-mietwagen-fallen-im-urlaub-vermeiden`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `4246118449c91859654d` | praezision | 45 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Faustregel lautet: Jede Zusatzoption sollte höchstens ein Drittel der Miete kosten. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |
| `4f62641b3af8d53ba65d` | praezision | 45 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Ein Navi kostet oft zehn Euro oder mehr pro Tag. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |
| `5f76a2f9b3a57de72e73` | praezision | 45 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Ein Schutz ohne Eigenanteil ist meist teurer pro Tag. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |
| `6df8b77e2840e62c5711` | luecke | 45 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Frühbucherrabatte gelten meist nur bis zu einer bestimmten Anzahl Tage vor Mietbeginn. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |
| `0aabbdc7d67d8fff440c` | luecke | 13 T | Text unverändert seit dem Befund | Die Kautionsspanne von 500 bis 2.000 € ist ein unbelegter Marktwert; die angegebene Quelle [1] ist eine allgemeine Übersichtsseite ohne diese Daten. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |
| `5bd9e9a2fef972d5601e` | praezision | 13 T | Text unverändert seit dem Befund | Das Vergleichsversprechen des Portals ist ohne Auswahlkriterien unpräzise; Preisgestaltungen im Reisebereich können laut vzbv intransparent sein. | – |
| `91d915837b91cfdd98d7` | luecke | 13 T | Text unverändert seit dem Befund | Der für Tankkosten relevante Regulierungsrahmen (geplanter Spritpreisdeckel zur Entlastung) wird trotz Bezug zu hohen Spritgebühren nicht erwähnt. | – |
| `fe79ee5a2bf2b3327258` | luecke | 13 T | Text unverändert seit dem Befund | Die 'Faustregel' zur Preisobergrenze von Zusatzoptionen (ein Drittel der Miete) ist ein unbelegter Marktwert ohne Fundstelle. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 4246118449c91859654d --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 4f62641b3af8d53ba65d --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 5f76a2f9b3a57de72e73 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 6df8b77e2840e62c5711 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 0aabbdc7d67d8fff440c --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 5bd9e9a2fef972d5601e --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 91d915837b91cfdd98d7 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden fe79ee5a2bf2b3327258 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-11-22-wertvolle-gebrauchte-moebel-finden-so-pruefst-du-qualitaet` · nicht im Live-Bestand · 3 Befund(e)

Seite: `2026-11-22-wertvolle-gebrauchte-moebel-finden-so-pruefst-du-qualitaet`

Herkunft nach Datums-Lift: `2026-11-17-wertvolle-gebrauchte-moebel-finden-so-pruefst-du-qualitaet` → `2026-11-22-wertvolle-gebrauchte-moebel-finden-so-pruefst-du-qualitaet`. Befund-ID und Fassungsanker bleiben unverändert; das Re-Dating ist keine fachliche Entscheidung.

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `842ddd33d3dd6b0b97f7` | luecke | 45 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Muffiger Geruch deutet oft auf tiefliegenden Schimmel oder Feuchtigkeit hin. | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |
| `d3e210fb738bd77ef594` | luecke | 45 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Neue Möbel verlieren oft sofort nach dem Kauf massiv an Wert. | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |
| `da84fa452f879ea8f2da` | luecke | 45 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Eigenleistung lohnt sich finanziell, wenn die Ersparnis den Zeitaufwand rechtfertigt. | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 842ddd33d3dd6b0b97f7 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d3e210fb738bd77ef594 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden da84fa452f879ea8f2da --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-10-07-notgroschen-aufbauen-wie-viel-reicht-wirklich` · nicht im Live-Bestand · 8 Befund(e)

Seite: `2026-10-07-notgroschen-aufbauen-wie-viel-reicht-wirklich`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `7312c88fd0b751847ccf` | praezision | 44 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Ein Konto für Tagesgeld ist die beste Wahl für dich. | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |
| `a8ddfb1310192fb9c280` | luecke | 44 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die 50–30–20-Regel hilft dir bei der Ordnung deines Geldes. | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |
| `c6ab40eeb8dea1d1c3da` | luecke | 44 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Als sicherer Rahmen gilt seit langer Zeit eine einfache Faustregel. Spare etwa drei bis sechs Netto-Monatslöhne an. | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |
| `c858896722ed308b0271` | praezision | 44 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Dein Sparbetrag steigt dadurch leicht um fünf bis zehn Prozent an. | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |
| `cd38bc25c828bedd7b72` | luecke | 44 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Viele Experten raten zu 10 % des Nettolohns. | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |
| `3cfd04caa8991bac77a9` | luecke | 0 T | Text unverändert seit dem Befund | Viele Experten raten zu 10 % des Nettolohns | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |
| `c56787d8c8e5b9d67991` | luecke | 0 T | Text unverändert seit dem Befund | Ein Konto für Tagesgeld ist die beste Wahl für dich | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |
| `fe0369666428f624b812` | luecke | 0 T | Text unverändert seit dem Befund | Die 50‑30‑20‑Regel hilft dir bei der Ordnung deines Geldes | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 7312c88fd0b751847ccf --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a8ddfb1310192fb9c280 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c6ab40eeb8dea1d1c3da --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c858896722ed308b0271 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden cd38bc25c828bedd7b72 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3cfd04caa8991bac77a9 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c56787d8c8e5b9d67991 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden fe0369666428f624b812 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-11-18-strom-sparen-im-haushalt-20-tipps-fuer-die-naechste-rechnung` · nicht im Live-Bestand · 3 Befund(e)

Seite: `2026-11-18-strom-sparen-im-haushalt-20-tipps-fuer-die-naechste-rechnung`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `2841f905d6afd6b62283` | luecke | 43 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Der Artikel nutzt einen Pauschalpreis von 30 Cent/kWh als Marktfakt ohne Quellenbeleg. Referenzwerte für den Energiemarkt unterliegen der Aufsicht der Bundesnetzagentur. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `517fa8859b484cd76465` | luecke | 43 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Der relevante Regulierungsrahmen für den Energiemarkt und die damit verbundenen Unternehmenspflichten gegenüber Verbrauchern werden nicht erwähnt. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `e11e305aefae61e25820` | praezision | 43 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Empfehlung eines einzelnen Portals zur Prüfung von Förderungen oder Tarifen suggeriert eine Marktvollständigkeit, die ohne Nennung von Auswahlkriterien unpräzise ist. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 2841f905d6afd6b62283 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 517fa8859b484cd76465 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e11e305aefae61e25820 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `internet-dsl` · nicht im Live-Bestand · 2 Befund(e)

Seite: `internet-dsl`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `088b234647d33a67dc6d` | praezision | 43 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Bezeichnung als 'Markt-Benchmarks' suggeriert eine Marktabdeckung ohne Nennung von Messgrößen, Datenbasis oder Auswahlkriterien. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |
| `b8885c27121a5cc10a85` | praezision | 43 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die BNetzA 'garantiert' die Weiterversorgung nicht selbst; sie überwacht die gesetzlichen Anbieterpflichten, die den technischen Prozess regeln. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 088b234647d33a67dc6d --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden b8885c27121a5cc10a85 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `konto-karten` · nicht im Live-Bestand · 2 Befund(e)

Seite: `konto-karten`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `5bf7111c673ee53be341` | praezision | 43 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Superlativ „Mehrfach als Testsieger ausgezeichnet“ ohne messbare Daten oder Quelle. | – |
| `b3c137c4bb2ebd44eb74` | luecke | 43 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Keine Quelle für die Aussage, dass viele Banken Neukunden‑Zinsgarantien für drei bis sechs Monate bieten. | – |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 5bf7111c673ee53be341 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden b3c137c4bb2ebd44eb74 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-11-20-waermepumpe-vs-gasheizung-was-lohnt-sich-2026` · nicht im Live-Bestand · 6 Befund(e)

Seite: `2026-11-20-waermepumpe-vs-gasheizung-was-lohnt-sich-2026`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `05386fbefbe0bd793d3d` | luecke | 41 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Prognose zu Preisunterschieden zwischen variablen und Festpreisen ist ein Marktdatum, das ohne Bezug auf offizielle Monitoring-Daten der Aufsichtsbehörde bleibt. | – |
| `10917941e9fae9a9cf04` | luecke | 41 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Bei der Empfehlung zum Prüfen von Kündigungsfristen und Verträgen fehlt der Hinweis auf die gesetzlichen Schlichtungs- und Beschwerdestellen der Bundesnetzagentur. | – |
| `ab0470bc947932366bc4` | luecke | 41 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Der Artikel führt Marktdaten und Preis-Szenarien für 2026 an, ohne die Bundesnetzagentur als zuständige Aufsichtsbehörde für die Marktbeobachtung zu nennen. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `debb746fa094bc79dbd1` | praezision | 7 T | Text unverändert seit dem Befund | Die Aussage, dass Anbieter spezielle Tarife für Wärmepumpen anbieten, die den Preis pro kWh senken, ist unpräzise, weil Preisgarantien nicht zuverlässig sind. | – |
| `ef595314c0a20a07b57a` | luecke | 7 T | Text unverändert seit dem Befund | Keine Erklärung zu Grund‑ und Sonderversorgung, obwohl Verbraucher darüber häufig nicht informiert sind. | – |
| `f9e34699a7acfbb344e9` | luecke | 7 T | Text unverändert seit dem Befund | Der Artikel erwähnt keine Aufsichtsbehörde, obwohl die Bundesnetzagentur den Energiemarkt reguliert. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 05386fbefbe0bd793d3d --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 10917941e9fae9a9cf04 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ab0470bc947932366bc4 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden debb746fa094bc79dbd1 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ef595314c0a20a07b57a --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden f9e34699a7acfbb344e9 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-11-23-photovoltaik-lohnt-sich-eine-solaranlage-2026` · nicht im Live-Bestand · 4 Befund(e)

Seite: `2026-11-23-photovoltaik-lohnt-sich-eine-solaranlage-2026`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `3f9faeecdb0a51f6dcc2` | luecke | 39 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Keine Fundstelle für die Faustregel, dass die jährliche Einsparung mindestens 10 % der Investitionssumme betragen muss. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `885b9067fc764e8b1be0` | luecke | 39 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Keine Quelle für die Angabe, dass pro 1 000 kWh Jahresverbrauch etwa 1 kW installierte PV‑Leistung empfohlen wird. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `befb17bec837c9aaecda` | praezision | 39 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Aussage, dass nach der Amortisation „kostenloser Strom“ entsteht, lässt die weiterhin anfallenden Betriebs‑ und Wartungskosten sowie die Degradation der Module außer Acht. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `d2bb167f864ceae0328e` | luecke | 39 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Fehlende Quelle für den durchschnittlichen Netzpreis von 0,30 €/kWh, der als Basis für die Einsparungsrechnung dient. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3f9faeecdb0a51f6dcc2 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 885b9067fc764e8b1be0 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden befb17bec837c9aaecda --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d2bb167f864ceae0328e --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-11-25-balkonkraftwerk-der-einfache-einstieg-in-die-solarenergie` · nicht im Live-Bestand · 3 Befund(e)

Seite: `2026-11-25-balkonkraftwerk-der-einfache-einstieg-in-die-solarenergie`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `3d2d36e19ac1ec848670` | luecke | 37 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Amortisationsdauer von etwa zehn Jahren entspricht einer gängigen Erwartungshaltung für kleine Solaranlagen. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `74ec0b50099e3723c1c2` | luecke | 37 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Meldung ist in der Regel unverbindlich und kostet kaum etwas. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `fa697489f22c6a9b4df7` | luecke | 37 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Für Balkonkraftwerke gibt es derzeit keine speziellen Förderprogramme. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3d2d36e19ac1ec848670 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 74ec0b50099e3723c1c2 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden fa697489f22c6a9b4df7 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-11-25-dsl-wechseln-ohne-ausfall-so-sparst-du-beim-internet` · nicht im Live-Bestand · 4 Befund(e)

Seite: `2026-11-25-dsl-wechseln-ohne-ausfall-so-sparst-du-beim-internet`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `78969434dfaab5679386` | praezision | 37 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Pauschale 15 %‑Ersparnis‑Regel ohne Quellenangabe oder Modellkennzeichnung. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |
| `30718ee7138fca757816` | luecke | 10 T | Text unverändert seit dem Befund | Der Artikel nennt allgemeine gesetzliche Regelungen, lässt aber die spezifischen 'Unternehmenspflichten' unerwähnt, die laut Bundesnetzagentur den verbindlichen Rahmen für Anbieter bilden. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |
| `4b98b7beed6e2f4b8e69` | luecke | 10 T | Text unverändert seit dem Befund | Der technologische Wechsel von DSL zu Glasfaser unterliegt dem spezifischen regulatorischen Prozess der 'Kupfer-Glas-Migration', der im Ratgeber für Wechsler nicht adressiert wird. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |
| `e9643da498d49bc6f1e3` | praezision | 10 T | Text unverändert seit dem Befund | Die Rufnummernmitnahme ist regulatorisch im Fachbereich 'Nummerierung' verankert, was für die Durchsetzung von Verbraucherrechten gegenüber den Anbietern relevant ist. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 78969434dfaab5679386 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 30718ee7138fca757816 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 4b98b7beed6e2f4b8e69 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e9643da498d49bc6f1e3 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-11-27-festgeld-vs-tagesgeld-wo-gibt-es-die-besten-zinsen` · nicht im Live-Bestand · 4 Befund(e)

Seite: `2026-11-27-festgeld-vs-tagesgeld-wo-gibt-es-die-besten-zinsen`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `260694ca9f8aa3c67016` | luecke | 35 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Der Freibetrag beträgt 1.000 € für Alleinstehende, 2.000 € für Verheiratete. | – |
| `2b139ae02e3770919d4a` | praezision | 35 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Der CHECK24‑Vergleichsrechner hilft, aktuelle Angebote schnell zu überblicken. | – |
| `2b893d34db225ebefcd2` | luecke | 35 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Zinsen aus beiden Produkten unterliegen der Abgeltungssteuer. | – |
| `3b14c4212263b135196f` | luecke | 35 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | In der Regel gibt es keine vorzeitige Kündigung ohne Kosten. | – |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 260694ca9f8aa3c67016 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 2b139ae02e3770919d4a --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 2b893d34db225ebefcd2 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3b14c4212263b135196f --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-11-27-notgroschen-anlegen-wo-dein-geld-sicher-parkt-zinsen` · nicht im Live-Bestand · 21 Befund(e)

Seite: `2026-11-27-notgroschen-anlegen-wo-dein-geld-sicher-parkt-zinsen`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `35d43e7146e4b6a23a6e` | luecke | 33 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Der als Rechenbasis genutzte Zinssatz von 3,5 % für Tagesgeld ist nicht durch aktuelle Marktdaten oder Zinsstatistiken in den Fundstellen belegt. | – |
| `3c35128816b9d6f7bde2` | praezision | 33 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Einstufung als 'beste Wahl' ist ein Superlativ ohne hinterlegte Vergleichsmetrik oder Marktanalyse in den Recherche-Fundstellen. | – |
| `a974800265fc407704a8` | luecke | 33 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die beispielhafte Inflationsrate von 2 % wird in den Fundstellen nicht durch aktuelle Daten der Bundesbank validiert. | – |
| `ba51d8984cf91fffd212` | luecke | 33 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die gesetzliche Einlagensicherungsgrenze von 100.000 € wird in der Recherchequelle (Bundesbank-Presseportal) nicht durch konkrete Daten oder Verweise auf das Einlagensicherungsgesetz gestützt. | – |
| `2cc8873ba35739c67e55` | luecke | 13 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Für die Kalkulation des Notgroschens (3-6 Gehälter) fehlt der Bezug zur aktuellen Lohnentwicklung; laut EZB-Wage-Tracker steigen die Tarifverdienste 2027 voraussichtlich um 2,7 %. | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/ezb/wage-tracker-der-ezb-bei-2-7-im-jahr-2027-1019468) |
| `69eb6f82485cdc186d65` | praezision | 13 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Bundesbank prognostiziert im Dezember 2026, dass die Inflation weiterhin „erhöht“ bleibt. Das statische Beispiel von 2 % im Artikel könnte die reale Kaufkraftminderung daher unterschätzen. | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/deutschland-prognose-der-bundesbank-deutsche-wirtschaft-im-aufschwung-1019294) |
| `a7f176cd717ab6a050fb` | praezision | 13 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die gesetzliche Einlagensicherung von 100.000 € ist ein verbindlicher Regulierungsrahmen der EU und keine frei gewählte „Modellannahme“ oder ein „Rechenbeispiel“. | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/ezb/ezb-veroeffentlicht-statistik-der-bankenaufsicht-ueber-bedeutende-institute-fuer-das-dritte-quartal-2026-945132) |
| `5a80aa736af64379ecc4` | luecke | 9 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Keine Quelle belegt, dass ein regelmäßiger Tagesgeld‑Vergleich dauerhaft zu attraktiven Zinsen führt. | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/bekanntgabe-des-basiszinssatzes-zum-1-januar-2027-anpassung-auf-2-02--1019710) |
| `9a064fe62cd8fa62fdd1` | luecke | 9 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Keine Quelle bestätigt die EU‑weite Einlagensicherung bis 100.000 € pro Person. | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/bekanntgabe-des-basiszinssatzes-zum-1-januar-2027-anpassung-auf-2-02--1019710) |
| `7660b3a88bd86f17ff82` | luecke | 7 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Angabe zu Neukunden‑Angeboten (zeitlich begrenzt, sehr hohe Zinsen) ist unbelegt. | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/bekanntgabe-des-basiszinssatzes-zum-1-januar-2027-anpassung-auf-2-02--1019710) |
| `8a2bb5c26b05391d42ac` | luecke | 7 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Keine Quelle für die genannte Faustregel von drei bis sechs Netto‑Monatsgehältern als Notgroschen‑Höhe angegeben. | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/bekanntgabe-des-basiszinssatzes-zum-1-januar-2027-anpassung-auf-2-02--1019710) |
| `ba39aa4b49607fc9bec3` | luecke | 7 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Behauptung, dass ein regelmäßiger Tagesgeld‑Vergleich dauerhaft attraktive Zinsen liefert, fehlt jede Datenbasis. | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/bekanntgabe-des-basiszinssatzes-zum-1-januar-2027-anpassung-auf-2-02--1019710) |
| `394c132a9853d1a7f6d6` | praezision | 4 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Aussage, dass Geldmarkt‑ oder verzinste Verrechnungskonten ebenfalls gute Parkplätze seien, fehlt jede Evidenz. | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/ezb/eurosystem-veroeffentlicht-positionspapier-mit-konkreten-vorschlaegen-zur-bevorstehenden-reform-des-eu-aufsichtsrahmens-945100) |
| `5690ef5efb12144ebe7c` | luecke | 4 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Behauptung, dass Einlagen bis zu 100.000 € EU‑weit gesetzlich geschützt sind, fehlt jede Quellenangabe. | [Quelle](https://www.bundesbank.de/en/press/press-releases/announcement-of-the-basic-rate-of-interest-as-of-1-january-2027-adjustment-to-2-02--1019712) |
| `69d154dd683b621ae825` | luecke | 4 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Keine Quelle für die empfohlene Höhe des Notgroschens von drei bis sechs Netto‑Monatsgehältern angegeben. | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/bekanntgabe-des-basiszinssatzes-zum-1-januar-2027-anpassung-auf-2-02--1019710) |
| `87bcf99dfc90fe1278ea` | praezision | 4 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Behauptung, dass ein regelmäßiger Tagesgeld‑Vergleich dauerhaft attraktive Zinsen liefert, ist nicht quantifiziert und unbelegt. | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/ezb/eurosystem-veroeffentlicht-positionspapier-mit-konkreten-vorschlaegen-zur-bevorstehenden-reform-des-eu-aufsichtsrahmens-945100) |
| `d1487b67a2bb4e6ae9d3` | luecke | 4 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Neukunden-Angebote: Diese sind oft zeitlich begrenzt (z. B. für 3 oder 6 Monate) und bieten sehr hohe Zinsen; das ist ein Beispielwert. | [Quelle](https://www.bundesbank.de/en/press/press-releases/announcement-of-the-basic-rate-of-interest-as-of-1-january-2027-adjustment-to-2-02--1019712) |
| `a3ccd6618613977db01d` | luecke | 2 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Ein regelmäßiger Tagesgeld Vergleich hilft dir, dauerhaft von attraktiven Zinsen zu profitieren, ohne unnötiges Risiko einzugehen. | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/bekanntgabe-des-basiszinssatzes-zum-1-januar-2027-anpassung-auf-2-02--1019710) |
| `aba8726e1078874552a5` | luecke | 2 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Innerhalb der Europäischen Union sind Guthaben bis zu 100.000 € pro Bank und Person gesetzlich geschützt; das ist ein Rechenbeispiel. | – |
| `c8e5f1334b8a46084bed` | luecke | 2 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Es reicht völlig aus, alle drei bis sechs Monate die Konditionen zu prüfen; das ist ein Rechenbeispiel. | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/ezb/ezb-aktualisiert-makroprudenzielle-strategie-fuer-den-bankensektor-und-legt-fokus-auf-aufbau-freigebbarer-kapitalpuffer-945140) |
| `05a462f18ad92317c6c2` | luecke | 0 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Keine Quelle, die die EU‑Einlagensicherung von 100.000 € pro Kunde bestätigt. | [Quelle](https://www.bundesbank.de/de/presse/pressenotizen) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 35d43e7146e4b6a23a6e --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3c35128816b9d6f7bde2 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a974800265fc407704a8 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ba51d8984cf91fffd212 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 2cc8873ba35739c67e55 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 69eb6f82485cdc186d65 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a7f176cd717ab6a050fb --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 5a80aa736af64379ecc4 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 9a064fe62cd8fa62fdd1 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 7660b3a88bd86f17ff82 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 8a2bb5c26b05391d42ac --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ba39aa4b49607fc9bec3 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 394c132a9853d1a7f6d6 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 5690ef5efb12144ebe7c --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 69d154dd683b621ae825 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 87bcf99dfc90fe1278ea --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d1487b67a2bb4e6ae9d3 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a3ccd6618613977db01d --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden aba8726e1078874552a5 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c8e5f1334b8a46084bed --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 05a462f18ad92317c6c2 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-11-30-kabel-internet-vs-dsl-was-ist-2026-die-bessere-wahl` · nicht im Live-Bestand · 3 Befund(e)

Seite: `2026-11-30-kabel-internet-vs-dsl-was-ist-2026-die-bessere-wahl`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `0e80dfd1e45d7824d219` | luecke | 32 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Kabel‑Internet kann also höhere Spitzenwerte erreichen, weil das Signal weniger gedämpft wird. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |
| `1bf77a835764793d6025` | luecke | 32 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | DSL bleibt jedoch überall dort verfügbar, wo ein Telefonanschluss existiert. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |
| `80909d5c513d010ab789` | luecke | 32 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Ein regelmäßiger Anbieterwechsel sichert dir attraktive Neukunden- und Wechselboni für schnelles Internet zum Bestpreis. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 0e80dfd1e45d7824d219 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1bf77a835764793d6025 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 80909d5c513d010ab789 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-11-30-notgroschen-hoehe-wie-viel-puffer-braucht-dein-haushalt` · nicht im Live-Bestand · 17 Befund(e)

Seite: `2026-11-30-notgroschen-hoehe-wie-viel-puffer-braucht-dein-haushalt`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `17bcdecab3df3df6d4e6` | luecke | 32 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Ein Dispokredit ist eine sehr teure Form der kurzfristigen Finanzierung. Die Zinsen für geduldete Überziehungen liegen oft im zweistelligen Bereich. | – |
| `1f37e5677a8457a62c7e` | luecke | 16 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Keine Quelle für die Empfehlung, drei bis sechs volle Monatsausgaben als Notgroschen zu halten. | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/ezb/ezb-waehlt-design-der-neuen-euro-banknoten-aus-945122) |
| `29f865cbb90abfb8e9a1` | luecke | 16 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Keine Quelle für die Aussage, ein Tagesgeldkonto sei die beste Wahl für den Notgroschen. | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/ezb/ezb-waehlt-design-der-neuen-euro-banknoten-aus-945122) |
| `1bf285fe86def2ae164a` | veraltet | 13 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Bundesbank prognostiziert im Dezember 2026 einen „anhaltenden Aufschwung“, was der Darstellung einer aktuell schweren wirtschaftlichen Lage widerspricht. | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/deutschland-prognose-der-bundesbank-deutsche-wirtschaft-im-aufschwung-1019294) |
| `61c82782eb7adf6ef341` | luecke | 13 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Es fehlt der Bezug zum aktuellen Marktdatum der Lohnentwicklung (2,7 % für 2027), das als Referenzwert für die notwendige Anpassung der Reservehöhe dienen muss. | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/ezb/wage-tracker-der-ezb-bei-2-7-im-jahr-2027-1019468) |
| `74b6c53a7fce5286b5f3` | luecke | 9 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Keine Quelle für die Empfehlung, zunächst einen Puffer von etwa 1.000 € aufzubauen. | [Quelle](https://www.bundesbank.de/de/presse/pressenotizen) |
| `e5178dca2dfc0cc6a9ee` | luecke | 9 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Keine Quelle für die Angabe, dass ein guter Schutz drei bis sechs volle Monatsausgaben umfassen soll. | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/ezb/ezb-aktualisiert-makroprudenzielle-strategie-fuer-den-bankensektor-und-legt-fokus-auf-aufbau-freigebbarer-kapitalpuffer-945140) |
| `56f2dbe6ea670a69b4fa` | luecke | 4 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Keine Quelle für die Empfehlung, dass ein Notgroschen drei bis sechs volle Monatsausgaben betragen soll. | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/ezb/ezb-aktualisiert-makroprudenzielle-strategie-fuer-den-bankensektor-und-legt-fokus-auf-aufbau-freigebbarer-kapitalpuffer-945140) |
| `ed6e28ac0a392513c654` | luecke | 4 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Keine Quelle für die Aussage, dass ein Tagesgeldkonto die beste Wahl für den Notgroschen sei. | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/ezb/ezb-aktualisiert-makroprudenzielle-strategie-fuer-den-bankensektor-und-legt-fokus-auf-aufbau-freigebbarer-kapitalpuffer-945140) |
| `482bd366a131e75efbd4` | luecke | 2 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | In der EU ist dein Guthaben bis zu einer gewissen Grenze gesetzlich gesichert; | [Quelle](https://www.bundesbank.de/de/presse/pressenotizen) |
| `a244dde9f0211122e1d6` | praezision | 2 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Ein Tagesgeldkonto ist hier die beste Wahl. | [Quelle](https://www.bundesbank.de/de/presse/pressenotizen) |
| `c6bf453bccf82072c610` | luecke | 2 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Ein voller Puffer schützt dich vor neuen Schulden. | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/ezb/ezb-aktualisiert-makroprudenzielle-strategie-fuer-den-bankensektor-und-legt-fokus-auf-aufbau-freigebbarer-kapitalpuffer-945140) |
| `dc48cd7fb278c1394649` | luecke | 2 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Ein Dispokredit kann je nach Bank eine teure Art der Finanzierung sein; die Zinsen für das Überziehen sind oft hoch; das ist ein Modellwert. | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/bekanntgabe-des-basiszinssatzes-zum-1-januar-2027-anpassung-auf-2-02--1019710) |
| `e61bc7c2c54aff7ed99d` | luecke | 2 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Ein Dispokredit kann je nach Bank eine teure Art der Finanzierung sein; die Zinsen für das Überziehen sind oft hoch; | [Quelle](https://www.bundesbank.de/de/presse/pressenotizen) |
| `f2a7a2b99f3d4fd51639` | luecke | 2 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Ein guter Schutz umfasst drei bis sechs volle Monatsausgaben. | [Quelle](https://www.bundesbank.de/de/presse/pressenotizen) |
| `20ba2a14e669374a3947` | praezision | 0 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Unpräzise Angabe zum EU‑Einlagenschutz ohne konkrete Rechtsgrundlage oder Quelle. | [Quelle](https://www.bundesbank.de/de/presse/pressenotizen) |
| `c88d3151d6b1d450733d` | luecke | 0 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Keine Quelle für die Angabe, dass Zinsen auf dem Konto der Kapitalertragsteuer unterliegen und ein Sparer‑Freibetrag existiert. | – |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 17bcdecab3df3df6d4e6 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1f37e5677a8457a62c7e --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 29f865cbb90abfb8e9a1 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1bf285fe86def2ae164a --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 61c82782eb7adf6ef341 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 74b6c53a7fce5286b5f3 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e5178dca2dfc0cc6a9ee --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 56f2dbe6ea670a69b4fa --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ed6e28ac0a392513c654 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 482bd366a131e75efbd4 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a244dde9f0211122e1d6 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c6bf453bccf82072c610 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden dc48cd7fb278c1394649 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e61bc7c2c54aff7ed99d --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden f2a7a2b99f3d4fd51639 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 20ba2a14e669374a3947 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c88d3151d6b1d450733d --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-11-30-urlaub-trotz-kleinem-budget-clevere-tricks-fuer-die-reise` · nicht im Live-Bestand · 14 Befund(e)

Seite: `2026-11-30-urlaub-trotz-kleinem-budget-clevere-tricks-fuer-die-reise`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `5a447ca1fb86e112454d` | luecke | 32 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Modellrechnung nutzt Referenzwerte für jährliche Ersparnisse (z. B. 120 € bei Strom), ohne eine Primärquelle oder einen Absender (wie BDEW oder VZ) für diese Marktdaten zu nennen. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |
| `d6fd8334ef54109d7cd5` | luecke | 32 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Es fehlt der Hinweis auf den relevanten Regulierungsrahmen (z. B. Fahrgastrechte oder Pauschalreiserecht), den die Verbraucherzentrale als zentrales Wissen für diesen Bereich ausweist. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |
| `e131b8407ab983849272` | praezision | 32 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Aussage zu günstigeren Flugpreisen an Dienstagen ist ein unbelegter Markttrend; die Quelle führt 'Preise & Tarife' allgemein auf, ohne diesen spezifischen Wochentags-Vorteil zu stützen. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |
| `2f7d4bdd224d6203ddee` | luecke | 16 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Wichtige Rechtsprechung zu unzulässigen Kostenabwälzungen fehlt; laut OLG Rostock dürfen Veranstalter Mehrkosten (z. B. bei Quarantäne) nicht auf Reisende übertragen, was das finanzielle Risiko mindert. | – |
| `762612b127b93c107506` | luecke | 16 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Checkliste zum Pauschalreiserecht bleibt unkonkret; aktuelle Urteile verbieten unfaire Klauseln, die Reisende bei Ereignissen wie Quarantäne finanziell belasten. | – |
| `8e5e70b300b1477b0007` | luecke | 16 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Bei der Warnung vor mangelnder Transparenz fehlt der Hinweis auf den Fernverkehr der Bahn; laut VZBV-Untersuchung ist die Preisgestaltung dort für Verbraucher oft schwer nachvollziehbar. | – |
| `8f0b2fb9fd6eef82a307` | luecke | 16 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Bei der Kalkulation von Spritkosten fehlt der Hinweis auf die aktuelle Marktdebatte um überhöhte Gewinnmargen der Raffinerien, die laut vzbv die Entlastung der Verbraucher an Tankstellen bremsen. | – |
| `b66d5887450842768f9b` | luecke | 16 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Der Ratgeber warnt vor Stornorisiken, versäumt aber den Hinweis auf aktuelle Rechtsprechung, nach der Reiseveranstalter Mehrkosten für Quarantäne nicht auf Kunden abwälzen dürfen. | – |
| `692daa3d7cedb7e41cef` | praezision | 14 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Empfehlung öffentlicher Verkehrsmittel ignoriert die laut VZBV-Untersuchung oft intransparente und schwer nachvollziehbare Preisgestaltung bei Fernverkehrstickets, was die Budgetplanung erschwert. | – |
| `cfaed9d7a4526a8d159c` | luecke | 14 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Der Artikel warnt vor Stornobedingungen, lässt aber aktuelle Rechtsprechung zu unwirksamen Klauseln (z. B. Abwälzung von Quarantänekosten) aus, die Reisende vor unberechtigten Forderungen schützen. | – |
| `ff7bcfdc123e24195b0a` | luecke | 14 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Beim Thema Spritkosten fehlt der Hinweis auf die aktuelle Marktsituation und die politische Debatte um überhöhte Gewinnmargen bei Kraftstoffen, die die Kostenkalkulation beeinflussen können. | – |
| `2bb08fa979513757bbe7` | luecke | 11 T | Text unverändert seit dem Befund | Keine Quelle für die Behauptung, dass Flüge am Dienstag preiswerter sind als am Freitagabend. | – |
| `568663689aef71d8bb4f` | praezision | 11 T | Text unverändert seit dem Befund | Pauschale Aussage ohne messbare Daten, dass All‑Inclusive nicht immer günstiger ist und Ferienwohnungen günstiger seien. | – |
| `fd020c1290a0c82f8081` | luecke | 11 T | Text unverändert seit dem Befund | Keine Quelle für die Aussage, dass günstig verreisen am besten außerhalb der starren Ferienzeiten funktioniert. | – |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 5a447ca1fb86e112454d --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d6fd8334ef54109d7cd5 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e131b8407ab983849272 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 2f7d4bdd224d6203ddee --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 762612b127b93c107506 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 8e5e70b300b1477b0007 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 8f0b2fb9fd6eef82a307 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden b66d5887450842768f9b --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 692daa3d7cedb7e41cef --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden cfaed9d7a4526a8d159c --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ff7bcfdc123e24195b0a --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 2bb08fa979513757bbe7 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 568663689aef71d8bb4f --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden fd020c1290a0c82f8081 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-12-02-gas-preisgarantie-lohnt-sich-der-schutz-fuer-2026-jetzt` · nicht im Live-Bestand · 20 Befund(e)

Seite: `2026-12-02-gas-preisgarantie-lohnt-sich-der-schutz-fuer-2026-jetzt`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `5fbc934e00d504cf392c` | luecke | 30 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | In Deutschland fallen für den Wechsel des Gasanbieters normalerweise keine Gebühren an. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `eb758627f22255c605e6` | luecke | 30 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Eine Preisgarantie schützt oft nur vor Schwankungen beim Energiepreis, nicht vor Steuern oder staatlichen Umlagen. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `ebfd79520e6bb4b43951` | praezision | 30 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Eine Preisgarantie ist besonders dann sinnvoll, wenn sie mindestens die gesamte kommende Heizperiode abdeckt und die Laufzeit mit der Garantiedauer identisch ist. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `fda1671a1135e68a2daf` | luecke | 30 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Grundversorgung ist gesetzlich verpflichtet, jeden zu beliefern, ist aber fast immer der teuerste Tarif am Markt. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `19bfde0294f4154c6bf7` | praezision | 16 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die pauschale Aussage zur Weitergabe von Kosten ist unpräzise, da Gerichte Preiserhöhungen trotz Preisgarantie (z. B. bei ExtraEnergie) bereits für unzulässig erklärt haben. | – |
| `2e8b229840c150f5dc0d` | praezision | 16 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Eine Preisgarantie bietet keine verlässliche Sicherheit vor plötzlichen Lieferstopps; Anbieter wie 'grüüün' stellten die Belieferung trotz 10-jähriger Garantie kurzfristig ein. | – |
| `40cc2786307979fe4104` | luecke | 16 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Für die Markttransparenz und Datenerhebung hat die Bundesnetzagentur die neue Festlegung HEDWIG erlassen, die bei der Beurteilung der Marktabdeckung von Plattformen relevant ist. | – |
| `61356effe6ce97272cd4` | luecke | 16 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Statt vager 'Expertenbeobachtungen' sollte die neue Festlegung 'HEDWIG' der Bundesnetzagentur zur systematischen Erhebung von Marktdaten als Referenz dienen. | – |
| `7193e5e6bc1b18783afd` | praezision | 16 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die pauschale Aussage, Preiserhöhungen bei Umlagen seien zulässig, ignoriert aktuelle Rechtsprechung; das OLG Hamm erklärte solche Erhöhungen bei ExtraEnergie für unzulässig. | – |
| `76894960f2a97b457be7` | luecke | 16 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Warnung vor der Grundversorgung ignoriert ein massives Wissensdefizit: Laut Erhebungen kennen 49 Prozent der Haushalte den Unterschied zwischen Grundversorgung und Sonderverträgen nicht. | – |
| `a14711b5963da1b950f5` | praezision | 16 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die suggerierte Sicherheit einer Preisgarantie ist lückenhaft; Anbieter können die Belieferung trotz langjähriger Garantien kurzfristig einstellen (Fall 'grüüün'). | – |
| `d85bb0c1edfe97cc4997` | luecke | 16 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Der Artikel vernachlässigt die mangelnde Transparenz für Verbraucher; laut vzbv-Gutachten kennen 49 % der Haushalte den Unterschied zwischen Grundversorgung und Sondervertrag nicht. | – |
| `0be3f99f1ec296ac6803` | luecke | 14 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Der Artikel verschweigt das Risiko einer plötzlichen Einstellung der Belieferung trotz Preisgarantie, wie der aktuelle Fall des Anbieters 'grüüün' zeigt. | – |
| `4fd54a7977e13f1e13e2` | luecke | 14 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die 'absolute Sicherheit' einer Garantie wird rechtlich oft angegriffen; das OLG Hamm bestätigte erst kürzlich die Unzulässigkeit von Preiserhöhungen trotz Garantie bei ExtraEnergie. | – |
| `97dd47b45005efcca309` | praezision | 14 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Grundversorgung kennt keine 'Verlängerungen' im Sinne von Vertragslaufzeiten; sie ist der gesetzliche Auffangtarif ohne feste Laufzeit. 49 % der Haushalte kennen den Unterschied zum Sondervertrag nicht. | – |
| `c57479ce36ac760cd177` | luecke | 14 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Bei der Suche nach verlässlichen Angeboten fehlt der Hinweis auf die neue Festlegung 'HEDWIG' der Bundesnetzagentur zur verbesserten Veröffentlichung von Energiemarktdaten. | – |
| `48e087c4995b65392c06` | luecke | 11 T | Text unverändert seit dem Befund | Eine Garantie schützt oft nur vor Schwankungen beim Preis für die Energie. Steuern oder Abgaben vom Staat sind oft nicht enthalten; das ist ein Modellwert. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `7045ee3c1aeb02490185` | luecke | 11 T | Text unverändert seit dem Befund | Eine volle Garantie für den gesamten Preis ist am Markt selten. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `abdab2215ebe2c289a36` | luecke | 11 T | Text unverändert seit dem Befund | Die Preise für Gas werden auf lange Sicht eher steigen. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `c0854628cd40463fc4d3` | luecke | 11 T | Text unverändert seit dem Befund | In Deutschland kostet der Wechsel zu einem neuen Gasanbieter in der Regel kein Geld; Ausnahmen können jedoch vorkommen. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 5fbc934e00d504cf392c --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden eb758627f22255c605e6 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ebfd79520e6bb4b43951 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden fda1671a1135e68a2daf --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 19bfde0294f4154c6bf7 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 2e8b229840c150f5dc0d --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 40cc2786307979fe4104 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 61356effe6ce97272cd4 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 7193e5e6bc1b18783afd --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 76894960f2a97b457be7 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a14711b5963da1b950f5 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d85bb0c1edfe97cc4997 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 0be3f99f1ec296ac6803 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 4fd54a7977e13f1e13e2 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 97dd47b45005efcca309 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c57479ce36ac760cd177 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 48e087c4995b65392c06 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 7045ee3c1aeb02490185 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden abdab2215ebe2c289a36 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c0854628cd40463fc4d3 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-12-04-glasfaserausbau-wann-lohnt-sich-der-anschluss` · nicht im Live-Bestand · 5 Befund(e)

Seite: `2026-12-04-glasfaserausbau-wann-lohnt-sich-der-anschluss`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `0e1b670348b404925113` | luecke | 28 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Preisangabe für einen 200 Mbit/s Glasfaser‑Tarif fehlt völlig belegt. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |
| `0edc99f17c6d411832fa` | luecke | 28 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Behauptung einer einheitlichen dreimonatigen Kündigungsfrist ist unbelegt. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |
| `5a704fa136f9d6a41e20` | luecke | 28 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Keine Quelle für die angegebenen typischen Geschwindigkeiten und Latenzwerte von DSL, Kabel‑Internet und Glasfaser. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |
| `5fdf5b4e053aac8fe179` | praezision | 28 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Angabe zu den Installationskosten ist vage und nicht durch Quelle belegt, obwohl ein Heise‑Artikel konkrete Probleme beschreibt. | [Quelle](https://www.heise.de/news/Vorsicht-Kunde-Wenn-die-Glasfaser-nicht-im-Haus-ankommt-11548624.html?wt_mc=rss.red.ho.ho.atom.beitrag.beitrag) |
| `c8ef85c6f43f6faff434` | luecke | 28 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Aussage über kommunale und bundesweite Förderprogramme fehlt jede Quellenangabe. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 0e1b670348b404925113 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 0edc99f17c6d411832fa --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 5a704fa136f9d6a41e20 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 5fdf5b4e053aac8fe179 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c8ef85c6f43f6faff434 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-12-04-heizoel-kaufen-wann-ist-der-beste-zeitpunkt` · nicht im Live-Bestand · 4 Befund(e)

Seite: `2026-12-04-heizoel-kaufen-wann-ist-der-beste-zeitpunkt`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `5c95367f5bb520bfc89c` | luecke | 28 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Angenommen, du verbrauchst 2 000 Liter Heizöl im Jahr. Wenn du im Frühjahr zu einem Preis von 0,90 €/Liter bestellst … Kaufst du diesel Menge im Winter zu 0,95 €/Liter, zahlst du 1 900 € … Der Unterschied von 100 € entspricht einer Einsparung von rund 5 % – das ist ein typischer Effekt, den du mit rechtzeitigem Timing erzielen kannst. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `680396ffc35a0c70e041` | praezision | 28 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Im Frühjahr, insbesondere von Februar bis April, liegt die Nachfrage niedrig und die Preise tendieren nach unten. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `832f0f87da0ffe164d63` | luecke | 28 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Preisgarantien gibt es, aber sie sind meist an Mindestabnahmemengen und längere Laufzeiten gebunden. Prüfe die Bedingungen genau. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `88aeb64c8cadbd038e4e` | praezision | 28 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Im Winter erreichen die Preise dann oft ihren Höhepunkt, weil die Lagerbestände schrumpfen und die Lieferketten stärker belastet werden. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 5c95367f5bb520bfc89c --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 680396ffc35a0c70e041 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 832f0f87da0ffe164d63 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 88aeb64c8cadbd038e4e --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-12-04-notgroschen-anlegen-wo-dein-geld-2026-sicher-parkt` · nicht im Live-Bestand · 10 Befund(e)

Seite: `2026-12-04-notgroschen-anlegen-wo-dein-geld-2026-sicher-parkt`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `88d0c77803418e6cf6fb` | praezision | 28 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Ein Notgroschen sollte nicht unendlich groß sein. Alles, was über die sechs Monatsgehälter hinausgeht, könnte langfristig rentabler in ETFs angelegt werden. | – |
| `8b5abbb20c53185ebfc4` | luecke | 28 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Du musst innerhalb von 24 bis 48 Stunden über den Betrag verfügen können; das ist ein Modellwert. | – |
| `d57feba331d66fa5ce1d` | luecke | 28 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Ein Wechsel dauert heute oft weniger als zehn Minuten; das ist ein Rechenbeispiel. | – |
| `dd8b87f83ba85d06930f` | luecke | 28 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Ein guter Tagesgeld Vergleich hilft dir, Anbieter mit fairen Konditionen zu finden. Achte dabei nicht nur auf den hohen Lockzins für Neukunden. Oft sinkt dieser nach wenigen Monaten drastisch ab. | – |
| `161ce218a822537af2a0` | luecke | 16 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | In der EU sind Guthaben bis zu einer Grenze von 100.000 € pro Bank und Kunde geschützt; das ist ein Beispielwert. | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/ezb/ezb-verlaengert-uebergangsregelung-der-zufolge-banken-ratings-verwenden-duerfen-die-annahmen-ueber-implizite-staatliche-unterstuetzung-enthalten-945130) |
| `b5b8d00c8a1e69b1d9b7` | luecke | 16 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Faustregel: Halte mindestens drei bis sechs Netto-Monatsgehälter als Reserve bereit, bevor du über riskantere Anlagen nachdenkst. | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/ezb/ezb-verlaengert-uebergangsregelung-der-zufolge-banken-ratings-verwenden-duerfen-die-annahmen-ueber-implizite-staatliche-unterstuetzung-enthalten-945130) |
| `e58a614f4b7e6ab1501e` | praezision | 16 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Ein Wechsel dauert heute oft weniger als zehn Minuten; das ist ein Rechenbeispiel. | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/ezb/ezb-waehlt-design-der-neuen-euro-banknoten-aus-945122) |
| `f6e085603f5b5f9417dd` | luecke | 16 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Inflation bedeutet Kaufkraftverlust; ein Notgroschen auf dem Girokonto schrumpft also real jedes Jahr. | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/ezb/ezb-waehlt-design-der-neuen-euro-banknoten-aus-945122) |
| `1d89fb8c746e144ab225` | praezision | 13 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die geforderte Stabilität der Banken lässt sich für 2026 quantifizieren: Die harte Kernkapitalquote bedeutender Institute lag im dritten Quartal 2026 bei 15,74 %. | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/ezb/ezb-veroeffentlicht-statistik-der-bankenaufsicht-ueber-bedeutende-institute-fuer-das-dritte-quartal-2026-945132) |
| `b4d7416f4c9a964e3f67` | praezision | 13 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Inflation wird im Artikel als abstraktes Risiko beschrieben; laut Bundesbank-Prognose vom Dezember 2026 bleibt sie jedoch konkret „erhöht“, was den Handlungsdruck für die Verzinsung des Notgroschens verschärft. | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/deutschland-prognose-der-bundesbank-deutsche-wirtschaft-im-aufschwung-1019294) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 88d0c77803418e6cf6fb --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 8b5abbb20c53185ebfc4 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d57feba331d66fa5ce1d --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden dd8b87f83ba85d06930f --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 161ce218a822537af2a0 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden b5b8d00c8a1e69b1d9b7 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e58a614f4b7e6ab1501e --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden f6e085603f5b5f9417dd --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1d89fb8c746e144ab225 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden b4d7416f4c9a964e3f67 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-12-07-handytarif-vergleichen-2026-so-sparst-du-bei-allnet-flats` · nicht im Live-Bestand · 10 Befund(e)

Seite: `2026-12-07-handytarif-vergleichen-2026-so-sparst-du-bei-allnet-flats`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `2d2e36a405dcc778427b` | luecke | 25 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | 5G ist längst keine Zukunftsmusik mehr. Im Jahr 2026 ist die Abdeckung in Deutschland sehr weit fortgeschritten. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |
| `338fa44e8f897cb6c530` | luecke | 25 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Regelmäßiges Prüfen der Mobilfunkkosten senkt die monatlichen Fixkosten dauerhaft. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |
| `90034cbc0f7553090ad3` | luecke | 25 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Seit Ende 2021 darf die Mitnahme der Rufnummer zu einem anderen Anbieter für dich nichts mehr kosten. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |
| `467a3ceea49e0f255695` | praezision | 14 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Anzahl der Netzbetreiber ist ein Marktfakt ohne Beleg; die Übersicht der Bundesnetzagentur führt die Marktakteure nicht namentlich auf. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |
| `8439229ed774993191e1` | luecke | 14 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Der für den Mobilfunkmarkt und den Anbieterwechsel relevante Regulierungsrahmen (Bundesnetzagentur) wird nicht explizit als zuständige Instanz benannt. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |
| `f7fccc160970ed3e0527` | luecke | 14 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Angabe zur kostenlosen Rufnummernmitnahme erfolgt ohne den erforderlichen Behördenbezug zur Bundesnetzagentur oder die Nennung der gesetzlichen Norm. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |
| `f836d65e1fb36b057558` | luecke | 14 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Der Spar-Tipp zu DSL-Tarifen ignoriert die technologische Entwicklung; laut Fachmedien rückt die DSL-Abschaltung zugunsten von Glasfaser bereits näher. | [Quelle](https://www.heise.de/hintergrund/Wie-Mehrfamilienhaeuser-mit-Glasfaser-ausgestattet-werden-sollen-11542758.html?wt_mc=rss.red.ho.ho.atom.beitrag_plus.beitrag_plus) |
| `6f2ad3eb836cd230a56c` | luecke | 11 T | Text unverändert seit dem Befund | Seit Ende 2021 ist die Mitnahme der Nummer zu einem neuen Anbieter für dich kostenlos. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |
| `793d8df56ae7a3b8650b` | luecke | 11 T | Text unverändert seit dem Befund | Die Preise für den Funk sinken stetig. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |
| `ff66dd019f6217404ac7` | luecke | 11 T | Text unverändert seit dem Befund | Im Jahr 2026 ist das Netz in ganz Deutschland sehr weit ausgebaut; das ist ein Modellwert. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 2d2e36a405dcc778427b --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 338fa44e8f897cb6c530 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 90034cbc0f7553090ad3 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 467a3ceea49e0f255695 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 8439229ed774993191e1 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden f7fccc160970ed3e0527 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden f836d65e1fb36b057558 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 6f2ad3eb836cd230a56c --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 793d8df56ae7a3b8650b --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ff66dd019f6217404ac7 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-12-07-notgroschen-hoehe-wie-viel-puffer-brauchst-du-wirklich` · nicht im Live-Bestand · 7 Befund(e)

Seite: `2026-12-07-notgroschen-hoehe-wie-viel-puffer-brauchst-du-wirklich`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `322d9a4f30f54092a766` | luecke | 25 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Faustregel: Multipliziere deine monatlichen Fixkosten mit einem Faktor zwischen drei und sechs (Annahme), um deine ideale Reserve zu ermitteln. | – |
| `acba89193b1cc19309b2` | luecke | 25 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die pauschale Empfehlung von drei Monaten (Annahme) dient nur als grobe Orientierung. | – |
| `e89f7062136b15dde8b1` | luecke | 25 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Wer 50.000 € (Modellwert) unverzinst liegen lässt, verliert Kaufkraft durch Inflation. | – |
| `867189db96f7f3f0b59b` | luecke | 14 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Der Ratgeber thematisiert die Sicherheit der Einlagen, lässt aber den aktuellen Regulierungsrahmen für die Stabilität der Institute (Ratings) aus. Die EZB hat die Übergangsregelung für Ratings, die staatliche Unterstützung einpreisen, bis zum 31.12.2027 verlängert. | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/ezb/ezb-verlaengert-uebergangsregelung-der-zufolge-banken-ratings-verwenden-duerfen-die-annahmen-ueber-implizite-staatliche-unterstuetzung-enthalten-945130) |
| `1d2e9d29767d3253091f` | luecke | 11 T | Text unverändert seit dem Befund | Empfohlen wird ein Notgroschen von drei bis sechs Monats-Fixkosten. | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/deutschland-prognose-der-bundesbank-deutsche-wirtschaft-im-aufschwung-1019294) |
| `bd65d5a7d54a8315daa2` | luecke | 11 T | Text unverändert seit dem Befund | Die pauschale Empfehlung von drei Monaten dient nur als grobe Orientierung. | [Quelle](https://www.bundesbank.de/de/presse/pressenotizen) |
| `fe0fbf4f2c0ac378f7c0` | luecke | 11 T | Text unverändert seit dem Befund | Ein ETF ist nicht empfehlenswert für das Notfallpolster. | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/ezb/wage-tracker-der-ezb-bei-2-7-im-jahr-2027-1019468) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 322d9a4f30f54092a766 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden acba89193b1cc19309b2 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e89f7062136b15dde8b1 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 867189db96f7f3f0b59b --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1d2e9d29767d3253091f --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden bd65d5a7d54a8315daa2 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden fe0fbf4f2c0ac378f7c0 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-12-07-stromtarif-fuer-waermepumpe-so-sparst-du-beim-heizen` · nicht im Live-Bestand · 4 Befund(e)

Seite: `2026-12-07-stromtarif-fuer-waermepumpe-so-sparst-du-beim-heizen`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `5d4144a382a4daa21e40` | praezision | 24 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Verbrauchs-Schwelle von 3.000 kWh als Tarifregel ist ohne aktuelle Marktdaten nicht belegt; die Wahl hängt vom individuellen Preisrisiko ab. | – |
| `5d6562c4cfdfb7cd62e4` | luecke | 24 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Der Hinweis auf AGB-Prüfung reicht nicht aus; Verbraucher sollten das Risiko unzulässiger Preiserhöhungen (siehe Urteil gegen ExtraEnergie) kennen. | – |
| `64d8181099ad4d0ddd89` | praezision | 24 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Preisgarantien bieten keinen Schutz vor plötzlicher Einstellung der Belieferung, wie der aktuelle Fall des Anbieters grüüün (Münch Energie) zeigt. | – |
| `691c5625e164529dded5` | luecke | 24 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Der Artikel vernachlässigt die wichtige Unterscheidung zwischen Grundversorgung und Sonderverträgen, die 49 % der Haushalte laut Gutachten nicht bekannt ist. | – |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 5d4144a382a4daa21e40 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 5d6562c4cfdfb7cd62e4 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 64d8181099ad4d0ddd89 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 691c5625e164529dded5 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-12-09-zweite-welle-gaspreis-anpassung-jetzt-sichern` · nicht im Live-Bestand · 2 Befund(e)

Seite: `2026-12-09-zweite-welle-gaspreis-anpassung-jetzt-sichern`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `b62fb8e8af2cfc216633` | luecke | 23 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Nach einer Preissteigerung von 15 % beim Arbeitspreis beträgt der neue Arbeitspreis 11,5 Cent/kWh. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `fe2033d2d4306ce9e954` | luecke | 23 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Du sparst 180 € im Jahr – das entspricht etwa 15 % deiner bisherigen Heizkosten. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden b62fb8e8af2cfc216633 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden fe2033d2d4306ce9e954 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-12-11-dsl-wechselbonus-mitnehmen-so-klappt-der-anbieterwechsel` · nicht im Live-Bestand · 3 Befund(e)

Seite: `2026-12-11-dsl-wechselbonus-mitnehmen-so-klappt-der-anbieterwechsel`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `0cd9f24f18195a9b4004` | luecke | 20 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Warnung vor einer 12-monatigen automatischen Verlängerung lässt den aktuellen Regulierungsrahmen der „Unternehmenspflichten“ aus, der verbraucherschützende Regeln für Vertragslaufzeiten vorgibt. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |
| `9f0b00856f3471d07cd7` | praezision | 20 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Empfehlung zur Router-Nutzung vernachlässigt die technische Systemgrenze des „passiven Netzabschlusspunkts“, der für die rechtliche Durchsetzung der Routerfreiheit maßgeblich ist. | [Quelle](https://www.heise.de/news/EU-Parlament-Binnenmarktausschuss-staerkt-Routerfreiheit-nur-unverbindlich-11558284.html?wt_mc=rss.red.ho.ho.atom.beitrag.beitrag) |
| `d2c7a0afbb2782c2ec37` | luecke | 20 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Bei der Erörterung von Kündigungsfolgen fehlt der Hinweis auf die gesetzliche „Grundversorgung“, die den unterbrechungsfreien Internetzugang beim Anbieterwechsel absichert. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 0cd9f24f18195a9b4004 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 9f0b00856f3471d07cd7 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d2c7a0afbb2782c2ec37 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-11-25-internet-tuning-kostenlos-dns-server-fuer-mehr-speed` · nicht im Live-Bestand · 7 Befund(e)

Seite: `2026-11-25-internet-tuning-kostenlos-dns-server-fuer-mehr-speed`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `2f9e297b28e776f50b71` | luecke | 18 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Der Ratgeber empfiehlt bei Performance-Problemen den Anbieterwechsel, lässt aber den gesetzlichen Anspruch auf Grundversorgung unerwähnt. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |
| `bb765d45c8f48615cb96` | praezision | 18 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Das Versprechen einer schnelleren Reaktion differenziert nicht zwischen der Software-Latenz (DNS) und der regulatorisch definierten Breitbandversorgung. | – |
| `2a5c87b95aa46131f576` | luecke | 13 T | Text unverändert seit dem Befund | Alle genannten Dienste sind (nach aktuellem Stand) kostenlos; das ist ein Hinweis, keine Garantie. | [Quelle](https://www.heise.de/ratgeber/E-Auto-als-Stromspeicher-Ein-Blick-auf-Wallboxen-fuer-V2G-und-V2H-11488335.html?wt_mc=rss.red.ho.ho.atom.beitrag_plus.beitrag_plus) |
| `40f818cafad1fcfdd871` | praezision | 13 T | Text unverändert seit dem Befund | Die besten kostenlosen DNS-Anbieter im Vergleich | [Quelle](https://www.heise.de/news/Bundestag-beschliesst-TKG-Novelle-Vorrang-fuer-Funkmasten-Bahn-und-Glasfaser-11564584.html?wt_mc=rss.red.ho.ho.atom.beitrag.beitrag) |
| `987625ed779e8495170d` | praezision | 13 T | Text unverändert seit dem Befund | Wähle Cloudflare, wenn du maximal schneller surfen willst. | [Quelle](https://www.heise.de/meinung/Glasfaserausbau-Ein-Gesetz-das-helfen-koennte-11565853.html?wt_mc=rss.red.ho.ho.atom.beitrag.beitrag) |
| `6cfbc8d88f6630e83472` | luecke | 10 T | Text unverändert seit dem Befund | Der Artikel empfiehlt einen Partner-Vergleich für DSL-Tarife, lässt aber den Hinweis auf die von der Bundesnetzagentur regulierten unabhängigen Vergleichsinstrumente im Sektor vermissen. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |
| `e19e946171561c319676` | luecke | 10 T | Text unverändert seit dem Befund | Bei der Kritik an trägen Provider-Servern fehlt der relevante Regulierungsrahmen der Unternehmenspflichten, die von der Aufsichtsbehörde für den Telekommunikationssektor definiert werden. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 2f9e297b28e776f50b71 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden bb765d45c8f48615cb96 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 2a5c87b95aa46131f576 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 40f818cafad1fcfdd871 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 987625ed779e8495170d --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 6cfbc8d88f6630e83472 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e19e946171561c319676 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-12-14-depot-eroeffnen-worauf-anfaenger-2026-achten-sollten` · nicht im Live-Bestand · 4 Befund(e)

Seite: `2026-12-14-depot-eroeffnen-worauf-anfaenger-2026-achten-sollten`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `015bbe85d8a4508d5d23` | luecke | 16 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die als Marktfakten präsentierten Gebühren-Pauschalen (0 € bis 30 € Grundgebühr, bis 0,5 % Orderkosten) entbehren einer Fundstelle in der Recherche und sind nicht als reine Modellannahme markiert. | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/ezb/ezb-waehlt-design-der-neuen-euro-banknoten-aus-945122) |
| `0f258d184f1dff2ec4ce` | luecke | 16 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Begriffe 'kostenlose Depots' und 'kostenloser Transfer' werden ohne den erforderlichen Norm- oder Behördenbezug sowie ohne Nennung der Zielgruppe verwendet. | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/ezb/ezb-waehlt-design-der-neuen-euro-banknoten-aus-945122) |
| `0f988c89a2a439938f25` | praezision | 16 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Empfehlung zur Kündigungsfrist nennt keine konkreten gesetzlichen Fristen oder die Abgrenzung zwischen technischem Übertrag und rechtlicher Vertragskündigung. | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/ezb/ezb-waehlt-design-der-neuen-euro-banknoten-aus-945122) |
| `4607f37f73e04589a5da` | luecke | 16 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Der für das Thema zentrale Regulierungsrahmen der Einlagensicherung ('Bundesanstalt- oder EU-Standard') wird ohne konkreten Beleg für den Stand 2026 angeführt. | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/ezb/ezb-waehlt-design-der-neuen-euro-banknoten-aus-945122) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 015bbe85d8a4508d5d23 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 0f258d184f1dff2ec4ce --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 0f988c89a2a439938f25 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 4607f37f73e04589a5da --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-12-16-etf-sparplan-fuer-einsteiger-so-startest-du-monatlich` · nicht im Live-Bestand · 5 Befund(e)

Seite: `2026-12-16-etf-sparplan-fuer-einsteiger-so-startest-du-monatlich`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `09515783971af73e8484` | luecke | 16 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Ein breit gestreuter Welt‑ETF, der große und mittlere Unternehmen aus vielen Ländern abbildet, bietet die höchste Diversifikation bei moderaten Kosten. | [Quelle](https://www.destatis.de/DE/Presse/Pressemitteilungen/2026/12/PD26_N087_61.html) |
| `0ef53b00d393f52eddaf` | luecke | 16 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Du sparst 100 € monatlich in einen ETF mit einer TER von 0,2 %. | [Quelle](https://www.destatis.de/DE/Presse/Pressemitteilungen/2026/12/PD26_N087_61.html) |
| `10b9e68e6cf45800c1b8` | luecke | 16 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Eine gängige Faustregel ist die 50‑30‑20‑Regel: 20 % deines Nettoeinkommens für langfristiges Sparen und Investieren. | [Quelle](https://www.destatis.de/DE/Presse/Pressemitteilungen/2026/12/PD26_N087_61.html) |
| `7a107ad437625be465e5` | luecke | 16 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Der monatliche Betrag lässt sich flexibel an dein Budget anpassen – du kannst sofort starten, sobald du einen kleinen Notgroschen von drei bis sechs Monatsgehältern aufgebaut hast. | [Quelle](https://www.destatis.de/DE/Presse/Pressemitteilungen/2026/12/PD26_N087_61.html) |
| `a87bd7a8a9183fe6ca00` | luecke | 16 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Viele Anbieter erlauben eine Kündigung zum Monatsende, wenn du die Mindestlaufzeit von drei Monaten überschreitest. | [Quelle](https://www.destatis.de/DE/Presse/Pressemitteilungen/2026/12/PD26_N087_61.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 09515783971af73e8484 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 0ef53b00d393f52eddaf --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 10b9e68e6cf45800c1b8 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 7a107ad437625be465e5 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a87bd7a8a9183fe6ca00 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-12-09-heizung-wartung-gaskosten-im-spaetsommer-clever-senken` · nicht im Live-Bestand · 4 Befund(e)

Seite: `2026-12-09-heizung-wartung-gaskosten-im-spaetsommer-clever-senken`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `5df44bc6441982728e63` | luecke | 14 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Der Artikel nutzt den Begriff Grundversorgung für eine Ersparnisrechnung, ohne zu klären, dass laut Gutachten 49 % der Haushalte den Unterschied zum Sondervertrag gar nicht kennen. | – |
| `84a569ed8fd6948f252b` | praezision | 14 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Behauptung saisonaler Preisvorteile im Oktober ist eine unbelegte Marktprognose; die Bundesnetzagentur hat erst im November 2026 Regeln zur Erhebung valider Marktdaten (HEDWIG) festgelegt. | – |
| `5110c277b918d7084817` | luecke | 10 T | Text unverändert seit dem Befund | Die Behauptung, Energiepreise würden saisonal anziehen ('wenn alle gleichzeitig suchen'), ist eine Prognose ohne Datenbeleg oder Quellenverweis auf der Referenzseite. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `d1f4f171a5d300409ae4` | luecke | 10 T | Text unverändert seit dem Befund | Der Referenzwert von 15.000 kWh für den Gasverbrauch wird ohne konkrete Quelle als Marktfakt verwendet; die verlinkte BNetzA-Übersichtsseite enthält diesen Wert nicht. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 5df44bc6441982728e63 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 84a569ed8fd6948f252b --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 5110c277b918d7084817 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d1f4f171a5d300409ae4 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-12-16-bueroausstattung-diese-kosten-kannst-du-von-der-steuer-absetzen` · nicht im Live-Bestand · 4 Befund(e)

Seite: `2026-12-16-bueroausstattung-diese-kosten-kannst-du-von-der-steuer-absetzen`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `19c3c824035b29926025` | luecke | 14 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Fehlende Quelle für die Pauschale von 1.200 € bei Angestellten | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |
| `1ace15df29a6200af3c1` | luecke | 14 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Fehlende Quelle für die Abschreibungsdauer von Möbeln (fünf Jahre) | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |
| `a8593c58b97ad189fea6` | luecke | 14 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Fehlende Quelle für die Sofortabschreibung eines ergonomischen Stuhls unter 800 € netto | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |
| `e949cf6be78cc65019dc` | luecke | 14 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Fehlende Quelle für die Abschreibungsdauer von PC, Monitor, Drucker (drei Jahre) | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 19c3c824035b29926025 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1ace15df29a6200af3c1 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a8593c58b97ad189fea6 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e949cf6be78cc65019dc --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-12-18-finanzielle-freiheit` · nicht im Live-Bestand · 24 Befund(e)

Seite: `2026-12-18-finanzielle-freiheit`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `cbd93fd6504f85007c4d` | luecke | 14 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Keine Quelle für die Aussage, dass Automatisierung der wichtigste Hebel ist. | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/ezb/ezb-veroeffentlicht-statistik-der-bankenaufsicht-ueber-bedeutende-institute-fuer-das-dritte-quartal-2026-945132) |
| `ed934c3319467b6b5055` | luecke | 14 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Keine Quelle für die Empfehlung, ein Tagesgeldkonto sei die ideale Wahl. | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/ezb/wage-tracker-der-ezb-bei-2-7-im-jahr-2027-1019468) |
| `0390bd9ea409d877a906` | praezision | 9 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Superlative ohne Messgrundlage – „Ein Tagesgeldkonto ist der beste Ort.“ | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/ezb/ezb-veroeffentlicht-statistik-der-bankenaufsicht-ueber-bedeutende-institute-fuer-das-dritte-quartal-2026-945132) |
| `15fdc4b72e3462702702` | luecke | 9 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Behauptung zur Inflation 2026 ohne konkrete Daten | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/deutschland-prognose-der-bundesbank-deutsche-wirtschaft-im-aufschwung-1019294) |
| `1a911dc39982341fd624` | luecke | 9 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Prognose zu attraktiven Bankkonditionen 2026 ohne belegbare Quelle. | [Quelle](https://www.bundesbank.de/en/press/press-releases/the-bundesbank-s-forecast-for-germany-german-economy-in-an-upswing-1019410) |
| `36291c7b0955891faab4` | praezision | 9 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Behauptung über technische Möglichkeit der Kopplung von Sparraten an Ausgaben ohne Nachweis. | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/ezb/eurosystem-veroeffentlicht-positionspapier-mit-konkreten-vorschlaegen-zur-bevorstehenden-reform-des-eu-aufsichtsrahmens-945100) |
| `5dab0adb04685e8f7322` | luecke | 9 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Keine Angabe aktueller Tagesgeldzinsen, obwohl Basiszinssatz 2,02 % bekannt ist | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/bekanntgabe-des-basiszinssatzes-zum-1-januar-2027-anpassung-auf-2-02--1019710) |
| `5e8850d1e59334abb546` | praezision | 9 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Superlative Aussage ohne Nachweis, dass Automatisierung der wichtigste Hebel ist. | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/ezb/ezb-aktualisiert-makroprudenzielle-strategie-fuer-den-bankensektor-und-legt-fokus-auf-aufbau-freigebbarer-kapitalpuffer-945140) |
| `6ac0d7bd2b16ea6de598` | praezision | 9 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Behauptung, dass Automatisierung der wichtigste Hebel sei, ohne Nachweis | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/ezb/ezb-veroeffentlicht-statistik-der-bankenaufsicht-ueber-bedeutende-institute-fuer-das-dritte-quartal-2026-945132) |
| `71a7df93797337f96647` | praezision | 9 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Superlative Behauptung, dass ein Tagesgeldkonto der beste Ort ist, ohne Messgrundlage. | [Quelle](https://www.bundesbank.de/de/presse/pressenotizen) |
| `13d78daa1618320921dc` | luecke | 8 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Achte bei der Wahl des Kontos auf die Einlagensicherung. | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/ezb/eurosystem-veroeffentlicht-positionspapier-mit-konkreten-vorschlaegen-zur-bevorstehenden-reform-des-eu-aufsichtsrahmens-945100) |
| `2c10df7dfb8dddad59e8` | luecke | 7 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Achte bei der Wahl des Kontos auf die Einlagensicherung. Dein Geld muss geschützt sein. Vermeide riskante Anlagen für deinen Notgroschen. | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/ezb/eurosystem-veroeffentlicht-positionspapier-mit-konkreten-vorschlaegen-zur-bevorstehenden-reform-des-eu-aufsichtsrahmens-945100) |
| `4e79b446fab1302ce387` | luecke | 7 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die wirtschaftliche Lage hat sich verändert. Die Preise für Dienstleistungen sind gestiegen. | [Quelle](https://www.bundesbank.de/de/presse/pressenotizen) |
| `5a122882f5ccfc4178c7` | luecke | 7 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Im Jahr 2026 könnten viele Banken wieder attraktive Konditionen für Parkgeld anbieten; das ist eine Prognose und nicht gesichert, aktuelle Tagesgeldzinsen werden nicht angegeben. | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/bekanntgabe-des-basiszinssatzes-zum-1-januar-2027-anpassung-auf-2-02--1019710) |
| `ab06019ba53318f07405` | praezision | 4 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Behauptung, dass Automatisierung ein wichtiger Hebel für langfristigen Erfolg ist, ohne Mechanismus oder Grenzen zu nennen. | [Quelle](https://www.bundesbank.de/de/presse/pressenotizen) |
| `b0d19be31d5cc34b0dc4` | luecke | 4 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Prozentangabe von zehn % Sparquote fehlt jede Quelle oder Modellkennzeichnung. | [Quelle](https://www.bundesbank.de/de/presse/pressenotizen) |
| `d4a9b1f0f3d6a2f56708` | praezision | 4 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Ein Tagesgeldkonto ist der beste Ort; das ist ein Modellwert. | [Quelle](https://www.bundesbank.de/de/presse/pressenotizen) |
| `fb097ff30d88f025804a` | praezision | 4 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Superlativ „bester Ort“ für Tagesgeldkonto ohne messbare Daten oder Vergleichsgrundlage. | [Quelle](https://www.bundesbank.de/de/presse/pressenotizen) |
| `8856161b7cfa1ccdc727` | luecke | 2 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Im Jahr 2026 ist die Inflation weiterhin ein Thema; das ist ein Beispiel. | – |
| `8d9bfb51f3f1bc0420d3` | luecke | 2 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Im Jahr 2026 könnten viele Banken wieder attraktive Konditionen für Parkgeld anbieten; das ist eine Prognose und nicht gesichert. | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/ezb/ezb-aktualisiert-makroprudenzielle-strategie-fuer-den-bankensektor-und-legt-fokus-auf-aufbau-freigebbarer-kapitalpuffer-945140) |
| `ffed18d084ad3f7192dd` | luecke | 2 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Achte bei der Wahl des Kontos auf die Einlagensicherung – es fehlt ein Hinweis auf den gesetzlichen Rahmen (Einlagensicherungsfonds, BaFin). | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/bekanntgabe-des-basiszinssatzes-zum-1-januar-2027-anpassung-auf-2-02--1019710) |
| `5b3478cec0e434efbad8` | luecke | 0 T | Text unverändert seit dem Befund | Keine Quelle belegt die Behauptung, dass Automatisierung der wichtigste Hebel für langfristigen Erfolg ist. | [Quelle](https://www.bundesbank.de/de/presse/pressenotizen) |
| `dd06180b6ca87901fbdf` | luecke | 0 T | Text unverändert seit dem Befund | Keine Quelle belegt die Behauptung, dass Automatisierung der wichtigste Hebel für langfristigen Erfolg beim Notgroschenaufbau ist. | [Quelle](https://www.bundesbank.de/de/presse/pressenotizen) |
| `f7b09eac61c9c45c16f8` | luecke | 0 T | Text unverändert seit dem Befund | Keine Quelle belegt die Aussage, dass ein Tagesgeldkonto der beste Ort zum Parken des Notgroschens ist. | [Quelle](https://www.bundesbank.de/de/presse/pressenotizen) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden cbd93fd6504f85007c4d --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ed934c3319467b6b5055 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 0390bd9ea409d877a906 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 15fdc4b72e3462702702 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1a911dc39982341fd624 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 36291c7b0955891faab4 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 5dab0adb04685e8f7322 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 5e8850d1e59334abb546 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 6ac0d7bd2b16ea6de598 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 71a7df93797337f96647 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 13d78daa1618320921dc --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 2c10df7dfb8dddad59e8 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 4e79b446fab1302ce387 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 5a122882f5ccfc4178c7 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ab06019ba53318f07405 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden b0d19be31d5cc34b0dc4 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d4a9b1f0f3d6a2f56708 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden fb097ff30d88f025804a --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 8856161b7cfa1ccdc727 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 8d9bfb51f3f1bc0420d3 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ffed18d084ad3f7192dd --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 5b3478cec0e434efbad8 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden dd06180b6ca87901fbdf --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden f7b09eac61c9c45c16f8 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-12-18-mietwagen-mit-elektroauto-so-klappt-die-fahrt-in-den-urlaub` · nicht im Live-Bestand · 6 Befund(e)

Seite: `2026-12-18-mietwagen-mit-elektroauto-so-klappt-die-fahrt-in-den-urlaub`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `694d2c63a7555c2766fc` | luecke | 14 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Der angenommene Strompreis von 0,30 €/kWh ist veraltet bzw. nicht belegt; aktuelle Preise liegen höher. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |
| `75c937a2c4e1426020c1` | luecke | 14 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Keine Quelle, die belegt, dass Nachladen üblicherweise zum höheren Schnellladen‑Tarif abgerechnet wird. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |
| `b869a6e115f495e6d0a9` | luecke | 14 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Behauptung, dass Strom an Normalladern generell günstiger als Benzin sei, fehlt jede belegbare Preisgrundlage. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |
| `115bab88c8350d91a22d` | luecke | 13 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Strom ist in der Regel günstiger als Benzin, besonders an Normalladern. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |
| `6b76ba7103bd7b7069ca` | praezision | 13 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Vorausschauendes Fahren reduziert Energieverbrauch um bis zu 10 %. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |
| `ca37bdbc927219490d08` | luecke | 13 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Verbrauchs‑ und Preisannahmen (15 kWh/100 km, 0,30 €/kWh) sind nicht als Modellrechnung gekennzeichnet. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 694d2c63a7555c2766fc --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 75c937a2c4e1426020c1 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden b869a6e115f495e6d0a9 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 115bab88c8350d91a22d --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 6b76ba7103bd7b7069ca --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ca37bdbc927219490d08 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-12-02-notgroschen-anlegen-so-parkst-du-dein-geld-2026-klug` · nicht im Live-Bestand · 21 Befund(e)

Seite: `2026-12-02-notgroschen-anlegen-so-parkst-du-dein-geld-2026-klug`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `8ec3a1fd5ce57398bcd7` | luecke | 9 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Keine Quelle für die Angabe, dass Einlagen in der EU bis 100.000 € pro Person und Bank geschützt sind. | – |
| `d28f0be45347a71a3293` | luecke | 9 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Keine Quelle für den genannten Sparer‑Pauschbetrag von 1.000 € (Stand 2024/2025/2026). | [Quelle](https://www.bundesbank.de/en/press/press-releases/the-bundesbank-s-forecast-for-germany-german-economy-in-an-upswing-1019410) |
| `ebc43ba915c137b38e72` | luecke | 9 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Keine Quelle für die genannte Tagesgeld‑Zinsrate von 3,5 % p.a. | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/bekanntgabe-des-basiszinssatzes-zum-1-januar-2027-anpassung-auf-2-02--1019710) |
| `2b0d3732070144709aa6` | veraltet | 7 T | Text unverändert seit dem Befund | Ein attraktives Tagesgeldkonto bietet 3,5 % Zinsen pro Jahr. | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/bekanntgabe-des-basiszinssatzes-zum-1-januar-2027-anpassung-auf-2-02--1019710) |
| `ae9d3f3b1186f3ebef9f` | luecke | 7 T | Text unverändert seit dem Befund | Zinsen sind nicht mehr auf dem Nullpunkt; das ist ein Modellwert. | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/bekanntgabe-des-basiszinssatzes-zum-1-januar-2027-anpassung-auf-2-02--1019710) |
| `734ddaa687fc2c70e62a` | luecke | 4 T | Text unverändert seit dem Befund | Angabe eines Tagesgeldzinses von 3,5 % ohne Quelle | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/ezb/ezb-aktualisiert-makroprudenzielle-strategie-fuer-den-bankensektor-und-legt-fokus-auf-aufbau-freigebbarer-kapitalpuffer-945140) |
| `848c097e9ab13629c832` | luecke | 4 T | Text unverändert seit dem Befund | Angabe der EU‑Einlagensicherung von 100.000 € ohne Quelle | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/ezb/eurosystem-veroeffentlicht-positionspapier-mit-konkreten-vorschlaegen-zur-bevorstehenden-reform-des-eu-aufsichtsrahmens-945100) |
| `a426c93357bd96c7b2a1` | luecke | 4 T | Text unverändert seit dem Befund | Behauptung, Girokonto habe keine Verzinsung und sei deshalb ungeeignet | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/bekanntgabe-des-basiszinssatzes-zum-1-januar-2027-anpassung-auf-2-02--1019710) |
| `b5fe8d5a597c4c2e0a0b` | luecke | 4 T | Text unverändert seit dem Befund | Angabe des Sparer‑Pauschbetrags von 1.000 € (Stand 2024/2025/2026) ohne Quelle | [Quelle](https://www.bundesbank.de/en/press/press-releases/announcement-of-the-basic-rate-of-interest-as-of-1-january-2027-adjustment-to-2-02--1019712) |
| `3199ed23c3a08eb88a46` | luecke | 2 T | Text unverändert seit dem Befund | Keine Quelle für die Behauptung, dass Girokonten keine Zinsen bieten und deshalb ungeeignet sind. | – |
| `6dc9b7eb170fe8eb8f7c` | luecke | 2 T | Text unverändert seit dem Befund | Innerhalb der EU sind Guthaben bis 100.000 € pro Person und Bank gesetzlich geschützt; das ist ein Rechenbeispiel. | [Quelle](https://www.bundesbank.de/de/presse/pressenotizen) |
| `77fa6962027d9dd1776b` | luecke | 2 T | Text unverändert seit dem Befund | Das Girokonto ist aufgrund fehlender Verzinsung der falsche Ort für die dauerhafte Parkposition; das ist ein Modellwert. | [Quelle](https://www.bundesbank.de/de/presse/pressenotizen) |
| `8ff96f9f9d3148154f70` | luecke | 2 T | Text unverändert seit dem Befund | Keine Quelle für die Angabe, dass Einlagen bis 100.000 € gesetzlich geschützt sind. | – |
| `c59f229debd98a483d7e` | praezision | 2 T | Text unverändert seit dem Befund | Pauschale Aussage, dass Tagesgeldkonten keine Kündigungsfristen haben, ist nicht belegt und kann irreführend sein. | – |
| `c5f36c18db3848056d62` | luecke | 2 T | Text unverändert seit dem Befund | Keine Quelle für den Sparer‑Pauschbetrag von 1.000 € pro Person. | – |
| `0171b9349f2ce662811e` | luecke | 0 T | Text unverändert seit dem Befund | Keine Quelle, dass Girokonten keine Zinsen bieten. | [Quelle](https://www.bundesbank.de/de/presse/pressenotizen) |
| `05d431775a70564c4e2c` | luecke | 0 T | Text unverändert seit dem Befund | Keine Quelle, die die gesetzliche Einlagensicherung von 100.000 € pro Person und Bank bestätigt; die angeführte Bundesbank‑Pressmitteilung behandelt den Basiszinssatz, nicht Einlagensicherung. | – |
| `53733ca7a3fc49d43162` | luecke | 0 T | Text unverändert seit dem Befund | Keine Quelle für die EU‑Einlagensicherung von 100.000 € pro Person und Bank. | [Quelle](https://www.bundesbank.de/de/presse/pressenotizen) |
| `91996ca9854c69fa471c` | luecke | 0 T | Text unverändert seit dem Befund | Keine Quelle, die belegt, dass Girokonten generell keine Zinsen zahlen; die zitierte Bundesbank‑Quelle bezieht sich ausschließlich auf den Basiszinssatz. | – |
| `f2daa6544f61b3e56552` | luecke | 0 T | Text unverändert seit dem Befund | Keine Quelle, die einen Tagesgeldzins von 3,5 % für 2026 belegt; die angeführte Bundesbank‑Pressmitteilung liefert nur den Basiszinssatz, nicht Tagesgeldzinsen. | – |
| `fda93379b94727cb10a6` | luecke | 0 T | Text unverändert seit dem Befund | Keine Quelle für die genannte Tagesgeld‑Zinshöhe von 3,5 % p.a. | [Quelle](https://www.bundesbank.de/de/presse/pressenotizen) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 8ec3a1fd5ce57398bcd7 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d28f0be45347a71a3293 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ebc43ba915c137b38e72 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 2b0d3732070144709aa6 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ae9d3f3b1186f3ebef9f --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 734ddaa687fc2c70e62a --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 848c097e9ab13629c832 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a426c93357bd96c7b2a1 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden b5fe8d5a597c4c2e0a0b --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3199ed23c3a08eb88a46 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 6dc9b7eb170fe8eb8f7c --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 77fa6962027d9dd1776b --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 8ff96f9f9d3148154f70 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c59f229debd98a483d7e --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c5f36c18db3848056d62 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 0171b9349f2ce662811e --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 05d431775a70564c4e2c --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 53733ca7a3fc49d43162 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 91996ca9854c69fa471c --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden f2daa6544f61b3e56552 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden fda93379b94727cb10a6 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-12-23-strom-sparen-im-sommer-10-tipps-fuer-heisse-monate` · nicht im Live-Bestand · 4 Befund(e)

Seite: `2026-12-23-strom-sparen-im-sommer-10-tipps-fuer-heisse-monate`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `42aee0060300fc8df128` | luecke | 8 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Kosten‑Nutzen‑Behauptung zum Smart‑Plug fehlt jede Quelle. | – |
| `4cd90a3943a70a6c0d8f` | praezision | 8 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Behauptung, dass die Klimaanlage der größte Hebel ist, wird nicht durch Daten gestützt. | – |
| `6da45c23f2e71506a543` | luecke | 8 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Keine Quelle für die Angabe, dass bis zu 15 % des Jahresverbrauchs eingespart werden können. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `b191d9b91f3c743dd53a` | luecke | 8 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Preis pro kWh mit 30 Cent wird nicht belegt. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 42aee0060300fc8df128 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 4cd90a3943a70a6c0d8f --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 6da45c23f2e71506a543 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden b191d9b91f3c743dd53a --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-12-25-tagesgeld-co-clever-nutzen-wohin-mit-dem-notgroschen` · nicht im Live-Bestand · 3 Befund(e)

Seite: `2026-12-25-tagesgeld-co-clever-nutzen-wohin-mit-dem-notgroschen`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `85ab63349e59de3115a6` | luecke | 7 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | C24 Bank bietet dauerhaft attraktive und faire Konditionen für dein flexibel geparktes Geld | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/bekanntgabe-des-basiszinssatzes-zum-1-januar-2027-anpassung-auf-2-02--1019710) |
| `a9f4503e53878d1f3a79` | luecke | 7 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Aktuelle Zinsen auf ein kostenloses Tagesgeldkonto gibt es bei der C24 Bank (CHECK24-Tochter) | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/bekanntgabe-des-basiszinssatzes-zum-1-januar-2027-anpassung-auf-2-02--1019710) |
| `d71af90c9b7fba42b4d2` | luecke | 7 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Tagesgeld eignet sich perfekt für deinen flexiblen Notgroschen (3 bis 6 Monatsgehälter) | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/bekanntgabe-des-basiszinssatzes-zum-1-januar-2027-anpassung-auf-2-02--1019710) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 85ab63349e59de3115a6 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a9f4503e53878d1f3a79 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d71af90c9b7fba42b4d2 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-12-30-billig-fliegen-im-winter-10-geheimtipps` · nicht im Live-Bestand · 2 Befund(e)

Seite: `2026-12-30-billig-fliegen-im-winter-10-geheimtipps`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `8fdc4653329292042979` | luecke | 2 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Aussage, dass kleine Anpassungen im Konsumverhalten zu einer „beachtlichen Ersparnis“ führen, wird nicht durch Daten oder eine Modellrechnung belegt. | – |
| `edf9eba3fcdf11d07b28` | praezision | 2 T | Text seit dem Befund geändert – bitte den HEUTIGEN Text prüfen | Die Formulierung „Die besten Tarife findest du über unseren Partner‑Vergleich“ ist ein unbelegtes Superlativ‑Versprechen ohne Angabe von Auswahlkriterien oder Messgrößen. | – |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 8fdc4653329292042979 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden edf9eba3fcdf11d07b28 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-10-28-dsl-und-internet-flat-guenstig-sichern` · nicht im Live-Bestand · 7 Befund(e)

Seite: `2026-10-28-dsl-und-internet-flat-guenstig-sichern`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `05be346e82c80b2a8664` | luecke | 63 T | Altbestand ohne Fassungs-Hash – am heutigen Text prüfen | Wechselboni von 50 € bis 100 € werden genannt, jedoch fehlt jede belegbare Angabe zu deren Höhe oder Häufigkeit. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |
| `d0a5cf7bb64eb0cd46c8` | luecke | 63 T | Altbestand ohne Fassungs-Hash – am heutigen Text prüfen | Der Artikel erwähnt keinen regulatorischen Rahmen (z. B. Informations‑ und Preisbindungspflichten der Bundesnetzagentur) obwohl die Fundstelle darauf hinweist, dass solche Vorgaben existieren. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |
| `ec53e181336df8dc61ac` | luecke | 63 T | Altbestand ohne Fassungs-Hash – am heutigen Text prüfen | Der Artikel behauptet, dass DSL‑Verträge häufig eine Laufzeit von 24 Monaten haben und danach eine Kündigungsfrist von einem Monat gilt, ohne dafür eine Quelle anzugeben. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |
| `f3f9184bfca9b097f68e` | luecke | 63 T | Altbestand ohne Fassungs-Hash – am heutigen Text prüfen | Die 50‑30‑20‑Regel wird als allgemein gültige Budget‑Methode dargestellt, ohne Hinweis, dass es sich um ein Modell handelt oder Quelle dafür zu nennen. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |
| `fb4d2260f4fa291c35ae` | praezision | 63 T | Altbestand ohne Fassungs-Hash – am heutigen Text prüfen | Die Angabe, dass für zwei HD‑Streams gleichzeitig etwa 30 Mbit/s benötigt werden, ist nicht durch Daten belegt und lässt Spielraum für Fehlinterpretationen. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |
| `96d9be26e7a67d92eff3` | luecke | 14 T | Text unverändert seit dem Befund | Die Empfehlung von WLAN 6 als technischem Standard für hohe Geschwindigkeiten ist in den vorliegenden regulatorischen Quellen nicht belegt. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |
| `d10bc3d46b74e063a249` | luecke | 14 T | Text unverändert seit dem Befund | Die technischen Richtwerte für HD-Streams (8-12 Mbit/s) sind als Modellannahme ohne Quellenangabe (z. B. BNetzA) aufgeführt, was gegen die Transparenzregeln für Referenzwerte verstößt. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 05be346e82c80b2a8664 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d0a5cf7bb64eb0cd46c8 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ec53e181336df8dc61ac --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden f3f9184bfca9b097f68e --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden fb4d2260f4fa291c35ae --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 96d9be26e7a67d92eff3 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d10bc3d46b74e063a249 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-09-17-versicherung-update-was-sich-jetzt-fuer-dich-aendert` · nicht im Live-Bestand · 4 Befund(e)

Seite: `2026-09-17-versicherung-update-was-sich-jetzt-fuer-dich-aendert`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `0c24d583c701498bd791` | luecke | 33 T | Text unverändert seit dem Befund | Besonders wichtig ist der 30. November bei der Kfz-Versicherung. | [Quelle](https://www.gdv.de/gdv/medien/medieninformationen) |
| `1f9b85c9394071bcfeab` | luecke | 33 T | Text unverändert seit dem Befund | Ein guter Jahresend-Check spart oft 100 € bis 500 € pro Jahr. | [Quelle](https://www.gdv.de/gdv/medien/medieninformationen) |
| `2df328fc6b17096cfd22` | luecke | 33 T | Text unverändert seit dem Befund | Sonderkündigungsrecht bei Beitragserhöhung ohne Mehrleistung. | [Quelle](https://www.gdv.de/gdv/medien/medieninformationen) |
| `f88f01e9d45f072a21cf` | luecke | 33 T | Text unverändert seit dem Befund | Viele Versicherer passen Beiträge zum Jahresende an. | [Quelle](https://www.gdv.de/gdv/medien/medieninformationen) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 0c24d583c701498bd791 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1f9b85c9394071bcfeab --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 2df328fc6b17096cfd22 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden f88f01e9d45f072a21cf --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-10-09-7-gewohnheiten-fuer-finanzielle-freiheit` · nicht im Live-Bestand · 4 Befund(e)

Seite: `2026-10-09-7-gewohnheiten-fuer-finanzielle-freiheit`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `1e044ca11629f6ae582e` | luecke | 33 T | Text unverändert seit dem Befund | Die Rendite-Referenzwerte für ETFs (6-8 % p.a.) fehlen in der als Beleg angeführten Destatis-Quelle. | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |
| `c19ec1b8325fb81bbc80` | veraltet | 33 T | Text unverändert seit dem Befund | Die aktuelle Inflationsrate liegt laut Statistisches Bundesamt bei 2,8 %, nicht bei 3,3 %. | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |
| `dfa55d97d9b577fe159f` | veraltet | 33 T | Text unverändert seit dem Befund | Die Verbraucherpreise für Energie sind laut Destatis um 12,7 % gestiegen, nicht um 14,9 %. | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |
| `e842978458239495ff7a` | luecke | 33 T | Text unverändert seit dem Befund | Der Referenzwert für den Notgroschen (3–6 Monatsgehälter) wird ohne Fundstelle in der Quelle genannt. | [Quelle](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1e044ca11629f6ae582e --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c19ec1b8325fb81bbc80 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden dfa55d97d9b577fe159f --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e842978458239495ff7a --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-10-12-stromfresser-im-haushalt-entlarven` · nicht im Live-Bestand · 3 Befund(e)

Seite: `2026-10-12-stromfresser-im-haushalt-entlarven`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `4cd764b1692ad73a62ab` | luecke | 33 T | Text unverändert seit dem Befund | Die technischen Referenzwerte für den Stand-by-Verbrauch aktueller Geräte (0,5 bis 2 Watt) sind in der angegebenen Quelle nicht enthalten. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `65cbd6b49d9411a61efa` | luecke | 33 T | Text unverändert seit dem Befund | Eine offizielle Empfehlung der Bundesnetzagentur zur Amortisationsdauer von fünf Jahren für Neukäufe ist auf der verlinkten Fachseite nicht belegt. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `7bd31e392d1d9688e752` | luecke | 33 T | Text unverändert seit dem Befund | Der als Marktfakt dargestellte Durchschnittspreis von 40 Cent/kWh für Haushalte wird auf der angegebenen Quellseite nicht aufgeführt. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 4cd764b1692ad73a62ab --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 65cbd6b49d9411a61efa --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 7bd31e392d1d9688e752 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-11-13-heizoel-preise-2026-so-findest-du-den-optimalen-kaufzeitpu` · nicht im Live-Bestand · 2 Befund(e)

Seite: `2026-11-13-heizoel-preise-2026-so-findest-du-den-optimalen-kaufzeitpu`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `728ec969dadf1715b4c5` | luecke | 29 T | Text unverändert seit dem Befund | Ein voller Tank senkt den Aufwand je Liter oft. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `f1c8e8db0c87b05f4496` | praezision | 29 T | Text unverändert seit dem Befund | Ein voller Tank senkt den Aufwand je Liter oft. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 728ec969dadf1715b4c5 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden f1c8e8db0c87b05f4496 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-10-14-heizperiode-vorbereiten-im-spaetsommer` · nicht im Live-Bestand · 3 Befund(e)

Seite: `2026-10-14-heizperiode-vorbereiten-im-spaetsommer`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `1b1154d73fbe2b5d824a` | luecke | 25 T | Text unverändert seit dem Befund | Kalte Winter treiben die Kosten für Gas nach oben. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `90e4f8c69808695989b8` | praezision | 25 T | Text unverändert seit dem Befund | Ein Wert von 20 Grad kann ein guter Start für den Wohnraum sein. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `fb21e86bf29ede217351` | praezision | 25 T | Text unverändert seit dem Befund | Portale zeigen nicht immer alle Angebote am Markt. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1b1154d73fbe2b5d824a --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 90e4f8c69808695989b8 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden fb21e86bf29ede217351 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-08-12-dein-haus-sicher-schuetzen-das-neue-vorsorge-update-2026` · nicht im Live-Bestand · 38 Befund(e)

Seite: `2026-08-12-dein-haus-sicher-schuetzen-das-neue-vorsorge-update-2026`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `16bb1371279728518137` | luecke | 21 T | Text unverändert seit dem Befund | Der relevante Regulierungsrahmen (geplante Weiterentwicklung laut Koalitionsvertrag) wird trotz Relevanz für den Elementarschutz nicht erwähnt. | – |
| `48fbfe3b9bdd07aaeda8` | luecke | 21 T | Text unverändert seit dem Befund | Die genannten Schadenssummen für Rückstau und Einbruch sind Referenzwerte ohne Beleg in den aktuellen Marktdaten der Fundstellen. | – |
| `4abc18b945a7bc79fb33` | luecke | 21 T | Text unverändert seit dem Befund | Das Ausmaß der Versicherungslücke (8 Mio. Gebäude ohne Schutz) fehlt; die Quelle belegt ein massives Fehlen von Policen, nicht nur Detailmängel. | – |
| `5ac1b9e16058723c3d96` | luecke | 21 T | Text unverändert seit dem Befund | Die detaillierte Schadenskalkulation (6.800 € bis 21.000 €) ist eine Zahlen-Positur ohne Fundstelle in den Marktdaten. | – |
| `9d0211513f286631e682` | luecke | 21 T | Text unverändert seit dem Befund | Die Behauptung eines stabilen oder sinkenden Preistrends bei besseren Leistungen ist eine unbelegte Marktdaten-Annahme. | [Quelle](https://www.gdv.de/gdv/medien/medieninformationen) |
| `1bcb2c33b9d490854f3a` | praezision | 20 T | Text unverändert seit dem Befund | Die Relevanz des Elementarschutzes lässt sich konkretisieren: Rund acht Millionen Wohngebäude in Deutschland sind aktuell nicht gegen Naturgefahren versichert. | – |
| `8a6754549dec13a381f1` | luecke | 20 T | Text unverändert seit dem Befund | Der Beitragsvergleich suggeriert konkrete Marktpreise ohne Beleg; solche Pauschalen sind ohne Fundstelle als Lücke einzustufen (Regel 9a). | [Quelle](https://www.gdv.de/gdv/medien/medieninformationen) |
| `b642592f660eb5724928` | luecke | 20 T | Text unverändert seit dem Befund | Die genannten Schadenskosten zwischen 6.000 € und 25.000 € sind als Marktfakten positioniert, entbehren aber einer Grundlage in den vorliegenden Quellen (Regel 9b). | [Quelle](https://www.gdv.de/gdv/medien/medieninformationen) |
| `dd12a9c8c0795c44a83f` | luecke | 20 T | Text unverändert seit dem Befund | Der spezifische Richtwert von 650 € pro m² wird in den aktuellen Meldungen der Verbraucherzentrale nicht bestätigt; Referenzwerte benötigen laut Regel 11b eine wörtliche Fundstelle. | – |
| `01f037fdeadb125619b7` | praezision | 19 T | Text unverändert seit dem Befund | Die Behauptung, neue Tarife seien oft nicht teurer als Altverträge, ist ein Preis-Trend ohne messbare Datenbasis oder Fundstelle. | [Quelle](https://www.gdv.de/gdv/medien/medieninformationen) |
| `3418a8efcf3ec168398b` | luecke | 19 T | Text unverändert seit dem Befund | Der relevante Regulierungsrahmen (politische Forderung nach Weiterentwicklung der Elementarversicherung) wird trotz aktueller vzbv-Meldung nicht erwähnt. | – |
| `83d03dfe7f38f1173172` | luecke | 19 T | Text unverändert seit dem Befund | Die genannten Schadenskosten (6.000 € bis 25.000 €) sind Marktdaten in Fakten-Positur ohne Quellenbeleg oder Kennzeichnung als Modellannahme. | [Quelle](https://www.gdv.de/gdv/medien/medieninformationen) |
| `aeb9264c7161e31cb086` | luecke | 19 T | Text unverändert seit dem Befund | Der Referenzwert von 650 €/m² wird der Verbraucherzentrale zugeschrieben, findet sich aber nicht in den aktuellen Meldungen der Organisation wieder. | – |
| `4a84f9ca3374daa1bb32` | praezision | 18 T | Text unverändert seit dem Befund | Viele denken, Starkregen und Rückstau seien automatisch dabei. Das stimmt nicht. | – |
| `8b67d7ca9f74ec1fd5ba` | luecke | 18 T | Text unverändert seit dem Befund | Ein Schaden durch Rückstau, Wasser oder Einbruch kann heute oft 6.000 € bis 25.000 € kosten. Bei schweren Gebäudeschäden wird es sechsstellig. | – |
| `8f4326b24b18f3b3ecfe` | luecke | 18 T | Text unverändert seit dem Befund | Der Markt ist in Bewegung. Neue Tarife bieten oft mehr Leistung. Und sie kosten gleich viel oder sogar weniger als dein alter Vertrag. | – |
| `b4d537898b6b0127d8ec` | luecke | 18 T | Text unverändert seit dem Befund | Empfohlener Richtwert: rund 650 € pro m² (übliche Empfehlung der Verbraucherzentrale) | – |
| `046fd93a6047547a8e50` | luecke | 16 T | Text unverändert seit dem Befund | Ein Schaden durch Rückstau, Wasser oder Einbruch kann heute oft 6.000 € bis 25.000 € kosten. | – |
| `1956e054a843c83b6701` | praezision | 16 T | Text unverändert seit dem Befund | Ein moderner Tarif fängt die ganze Summe auf. | – |
| `208660b8ddabb214d4c5` | luecke | 16 T | Text unverändert seit dem Befund | Neue Tarife bieten oft mehr Leistung. Und sie kosten gleich viel oder sogar weniger als dein alter Vertrag. | – |
| `5eef251b7dd79815d4e0` | luecke | 16 T | Text unverändert seit dem Befund | Die pauschale Marktdaten-Aussage zu stabilen Preisen bei Mehrleistung ist unbelegt; die aktuelle Fundstelle betont hingegen das wachsende finanzielle Risiko durch die Klimakrise. | – |
| `8eec9fd51528ae56628b` | luecke | 16 T | Text unverändert seit dem Befund | Der Ratgeber verschweigt das enorme Ausmaß der Versicherungslücke; laut VZBV verfügen rund acht Millionen Wohngebäude in Deutschland über keinen Schutz gegen Naturgefahren. | – |
| `a386808cd024d5627030` | luecke | 16 T | Text unverändert seit dem Befund | Es fehlt der Hinweis auf den aktuellen Regulierungsrahmen, konkret die vom VZBV geforderte Weiterentwicklung der Elementarschadenversicherung gemäß Koalitionsvertrag. | – |
| `21367fb84f5772ed4a16` | luecke | 14 T | Text unverändert seit dem Befund | Die genannten Schadenskosten (6.000 € bis 25.000 €) werden als Marktfakten präsentiert, ohne durch die aktuellen GDV-Daten belegt zu sein. | [Quelle](https://www.gdv.de/gdv/medien/medieninformationen) |
| `3ae6499793f60f73310d` | luecke | 14 T | Text unverändert seit dem Befund | Die für die Risikoeinschätzung relevante Marktzahl von rund acht Millionen nicht gegen Naturgefahren versicherten Wohngebäuden fehlt. | – |
| `490591c8589daf864290` | luecke | 14 T | Text unverändert seit dem Befund | Der spezifische Richtwert der Verbraucherzentrale von 650 €/m² für Hausrat ist in den aktuellen Fundstellen nicht belegt. | – |
| `767f3c628238a9caa582` | praezision | 14 T | Text unverändert seit dem Befund | Die Aussage zur Marktdynamik ist ein Pauschalurteil ohne messbare Daten oder Vergleichsgrößen. | [Quelle](https://www.gdv.de/gdv/medien/medieninformationen) |
| `8cc45e22c4e7dd35daeb` | praezision | 14 T | Text unverändert seit dem Befund | Die detaillierte Schadenskalkulation (6.800 € bis 21.000 €) wird als Marktfakt ohne Quellenangabe oder Herleitung präsentiert. | [Quelle](https://www.gdv.de/gdv/medien/medieninformationen) |
| `9ee1e43992d9a2df1330` | luecke | 14 T | Text unverändert seit dem Befund | Die Behauptung, moderne Tarife seien oft nicht teurer als Altverträge, ist eine Markt-Pauschale ohne Beleg durch aktuelle Preis-Indizes in den Quellen. | [Quelle](https://www.gdv.de/gdv/medien/medieninformationen) |
| `a5a31b85911e094c7d52` | praezision | 14 T | Text unverändert seit dem Befund | Zur Risikoeinschätzung fehlt die Information, dass laut vzbv rund acht Millionen Wohngebäude in Deutschland nicht gegen Elementargefahren versichert sind. | – |
| `a753e20454d4c66bb649` | luecke | 14 T | Text unverändert seit dem Befund | Der Artikel lässt die aktuelle politische Debatte und die Forderung der Verbraucherzentralen nach einer gesetzlichen Pflichtversicherung für Elementarschäden unerwähnt. | – |
| `abe0e8a226c19f2bc5f3` | luecke | 14 T | Text unverändert seit dem Befund | Der aktuelle Regulierungsrahmen (Forderung des vzbv nach Weiterentwicklung der Elementarversicherung) wird nicht erwähnt. | – |
| `f6d5329312d167082ee1` | luecke | 14 T | Text unverändert seit dem Befund | Die Behauptung eines Preistrends, nach dem moderne Tarife bei Mehrleistung oft günstiger sind, ist ohne Beleg durch Marktdaten. | [Quelle](https://www.gdv.de/gdv/medien/medieninformationen) |
| `58830c1df8dd5f7ef6c6` | luecke | 13 T | Text unverändert seit dem Befund | Für diese konkreten Schadensummen in Marktfakten-Positur fehlt in den Fundstellen ein Beleg; sie sind weder als Modellrechnung markiert noch durch die Quellen gedeckt. | – |
| `65849b68d606c550503e` | luecke | 13 T | Text unverändert seit dem Befund | Dieser spezifische Referenzwert für 2026 wird in den aktuellen Meldungen der Verbraucherzentrale nicht bestätigt und ist somit als Beleglücke einzustufen. | – |
| `7ee1efe1f3e81f2a0d6d` | luecke | 13 T | Text unverändert seit dem Befund | Es fehlt der Hinweis auf den aktuellen Regulierungsrahmen; die Verbraucherzentralen fordern von der Bundesregierung die im Koalitionsvertrag versprochene Weiterentwicklung des Schutzes. | – |
| `ac24a0f42f665fa20cea` | luecke | 13 T | Text unverändert seit dem Befund | Die Fundstelle belegt eine massive Deckungslücke im Markt: Rund acht Millionen Wohngebäude in Deutschland sind aktuell überhaupt nicht gegen Elementargefahren versichert. | – |
| `b8f6f6c2251f25c905d4` | praezision | 13 T | Text unverändert seit dem Befund | Diese Pauschalaussage zu Preis-Trends vernachlässigt die in den GDV-Themen gelisteten Faktoren wie Inflation und Baukosten, die den Preisdruck erhöhen. | [Quelle](https://www.gdv.de/gdv/medien/medieninformationen) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 16bb1371279728518137 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 48fbfe3b9bdd07aaeda8 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 4abc18b945a7bc79fb33 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 5ac1b9e16058723c3d96 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 9d0211513f286631e682 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1bcb2c33b9d490854f3a --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 8a6754549dec13a381f1 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden b642592f660eb5724928 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden dd12a9c8c0795c44a83f --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 01f037fdeadb125619b7 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3418a8efcf3ec168398b --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 83d03dfe7f38f1173172 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden aeb9264c7161e31cb086 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 4a84f9ca3374daa1bb32 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 8b67d7ca9f74ec1fd5ba --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 8f4326b24b18f3b3ecfe --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden b4d537898b6b0127d8ec --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 046fd93a6047547a8e50 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1956e054a843c83b6701 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 208660b8ddabb214d4c5 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 5eef251b7dd79815d4e0 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 8eec9fd51528ae56628b --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a386808cd024d5627030 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 21367fb84f5772ed4a16 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3ae6499793f60f73310d --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 490591c8589daf864290 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 767f3c628238a9caa582 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 8cc45e22c4e7dd35daeb --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 9ee1e43992d9a2df1330 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a5a31b85911e094c7d52 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a753e20454d4c66bb649 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden abe0e8a226c19f2bc5f3 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden f6d5329312d167082ee1 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 58830c1df8dd5f7ef6c6 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 65849b68d606c550503e --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 7ee1efe1f3e81f2a0d6d --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ac24a0f42f665fa20cea --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden b8f6f6c2251f25c905d4 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-08-17-privathaftpflicht-warum-sie-so-wichtig-ist-und-was-sie-kostet` · nicht im Live-Bestand · 34 Befund(e)

Seite: `2026-08-17-privathaftpflicht-warum-sie-so-wichtig-ist-und-was-sie-kostet`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `7209e2ad7a97835dcfe9` | luecke | 21 T | Text unverändert seit dem Befund | „Darum nennen Fachleute sie unverzichtbar.“ | [Quelle](https://www.gdv.de/gdv/medien/medieninformationen) |
| `75cf7b56a46553b69cc2` | luecke | 21 T | Text unverändert seit dem Befund | Sehr hohe Deckungssumme (empfohlen werden heute oft 50 Mio. Euro oder mehr). | [Quelle](https://www.gdv.de/gdv/medien/medieninformationen) |
| `b30ff6bb0e30b34853b6` | luecke | 21 T | Text unverändert seit dem Befund | Kosten für den Austausch einer Schließanlage können ca. 3.000 € bis 15.000 € betragen. | [Quelle](https://www.gdv.de/gdv/medien/medieninformationen) |
| `2ce80e59004cbd9e77d3` | praezision | 20 T | Text unverändert seit dem Befund | Die Erwähnung eines „Testsiegers“ ohne Nennung der zugrunde liegenden Messung oder des konkreten Vergleichszeitraums ist ein Pauschalurteil ohne belegte Datenbasis. | [Quelle](https://www.gdv.de/gdv/medien/medieninformationen) |
| `4596ec48238e7de46a59` | luecke | 20 T | Text unverändert seit dem Befund | Die genannten Jahresbeiträge für 2026 (z. B. Single 45–75 €) sind Marktdaten ohne Quellenbeleg; die allgemeine Themenübersicht des GDV bietet keine Grundlage für diese spezifischen Werte. | [Quelle](https://www.gdv.de/gdv/medien/medieninformationen) |
| `a92fb678f4728499b1ab` | luecke | 20 T | Text unverändert seit dem Befund | Die Empfehlung einer Deckungssumme von 30 bis 50 Mio. Euro ist ein Referenzwert ohne Nennung einer wörtlichen Fundstelle oder eines Absenders (z. B. GDV oder BaFin). | [Quelle](https://www.gdv.de/gdv/medien/medieninformationen) |
| `e1ec79471dae31eb7897` | luecke | 20 T | Text unverändert seit dem Befund | Die Kostenspannen für Alltagsschäden (z. B. Schlüsselverlust bis 12.000 €) sind Marktfakten, die weder als Modellrechnung markiert noch durch eine Fundstelle belegt sind. | [Quelle](https://www.gdv.de/gdv/medien/medieninformationen) |
| `b9e7704ef805029adb92` | praezision | 19 T | Text unverändert seit dem Befund | Die Erwähnung eines 'Testsiegers' ohne Nennung der zugrunde liegenden Untersuchung oder Messgröße ist ein unbelegtes Pauschalurteil. | – |
| `c129511e5ebead988fb4` | luecke | 19 T | Text unverändert seit dem Befund | Für die konkreten Schadensummen bei Schlüsselverlust fehlt ein Herkunftsnachweis oder die Kennzeichnung als Modellrechnung. | – |
| `e9e29cfe3a0826c5b1c3` | luecke | 19 T | Text unverändert seit dem Befund | Die Einordnung von 50 Mio. Euro als Marktstandard ist durch die Quellen nicht gedeckt; die Verbraucherzentrale nennt dort keine konkrete Summe. | – |
| `3118535bad1721b5b820` | praezision | 18 T | Text unverändert seit dem Befund | Privathaftpflicht bleibt 2026 die wichtigste freiwillige Versicherung. | – |
| `44cd7bf183dddc2186dc` | luecke | 18 T | Text unverändert seit dem Befund | Schlüsselverlust kann Kosten von ca. 3.000 € bis 15.000 € verursachen. | – |
| `b5f4828cd89390008133` | luecke | 18 T | Text unverändert seit dem Befund | Guter Schutz ist schon für 4 bis 8 € im Monat erhältlich. | – |
| `0c873b3b1ffb6711c81f` | luecke | 16 T | Text unverändert seit dem Befund | Der Schutz kostet nur wenige Euro im Monat – keine Quelle angegeben, Preisangaben fehlen. | – |
| `0e1d7ce4310440bfc12a` | luecke | 16 T | Text unverändert seit dem Befund | Personenschäden können im Ernstfall schnell Forderungen in sechs- oder siebenstelliger Höhe nach sich ziehen – keine Belegangabe. | – |
| `1efb6b9c681527bdc3f1` | luecke | 16 T | Text unverändert seit dem Befund | Kosten für Schlüsselverlust von ca. 3.000 € bis 15.000 € werden genannt, jedoch ohne Quelle. | – |
| `3472b7257b9fe7753f7c` | luecke | 16 T | Text unverändert seit dem Befund | Preis von 4 bis 8 € im Monat für guten Schutz wird angegeben, jedoch nicht belegt. | – |
| `4b20faa6f7e1fd8c9d47` | luecke | 16 T | Text unverändert seit dem Befund | Sehr hohe Deckungssumme (empfohlen werden heute oft 50 Mio. Euro oder mehr) | – |
| `a45ea1281adca2a19fd8` | luecke | 16 T | Text unverändert seit dem Befund | Personenschäden können Forderungen in sechs- oder siebenstelliger Höhe nach sich ziehen | – |
| `c194699a362e8da49f88` | luecke | 16 T | Text unverändert seit dem Befund | Kosten von ca. 3.000 € bis 15.000 € bei Schlüsselverlust | – |
| `dfc7551a7e97153ec60b` | luecke | 16 T | Text unverändert seit dem Befund | Empfohlen werden heute oft 50 Mio. Euro oder mehr als Deckungssumme – unbelegt. | – |
| `e6ad464ee44102f0f371` | luecke | 16 T | Text unverändert seit dem Befund | Guter Schutz ist schon für 4 bis 8 € im Monat erhältlich | – |
| `f66e2859fec38cf18b98` | luecke | 16 T | Text unverändert seit dem Befund | Der Schutz kostet nur wenige Euro im Monat. | – |
| `0374d0dc1f2e6fed2d48` | luecke | 14 T | Text unverändert seit dem Befund | Preisangabe: Der Schutz kostet nur wenige Euro im Monat. | – |
| `055d80f9edc66a35e13c` | luecke | 14 T | Text unverändert seit dem Befund | Empfohlene Deckungssumme von 50 Mio. € oder mehr wird nicht belegt. | – |
| `10d515e4b6735437e447` | praezision | 14 T | Text unverändert seit dem Befund | Superlativ „wichtigste freiwillige Versicherung“ ohne Messgrundlage. | – |
| `4f77b64844ac2a55c8c7` | luecke | 14 T | Text unverändert seit dem Befund | Kosten für Schlüsselverlust von 3.000 € bis 15.000 € ohne Quelle angegeben. | – |
| `b6d1d3aaa8939d507c5c` | luecke | 14 T | Text unverändert seit dem Befund | Die pauschale Empfehlung einer Deckungssumme von 50 Mio. Euro findet in den genannten Quellen der BaFin und Verbraucherzentrale keine wörtliche Entsprechung. | – |
| `be5daf547ce46aa6d1f0` | luecke | 14 T | Text unverändert seit dem Befund | Personenschäden werden mit sechs‑ bis siebenstelligen Forderungen angegeben, ohne Beleg. | – |
| `d37bf3d2e7a83613a0a0` | praezision | 14 T | Text unverändert seit dem Befund | Die Einstufung als 'wichtigste' Versicherung ist ein Superlativ ohne messbare Datenbasis; die Quelle nennt sie lediglich ein 'absolutes Muss'. | – |
| `0503e03961bcf93ce5b5` | luecke | 13 T | Text unverändert seit dem Befund | Die Angabe von 30 bis 50 Mio. Euro als Marktstandard für Deckungssummen ist ein Referenzwert, der in der vorliegenden GDV-Themenübersicht nicht validiert wird. | [Quelle](https://www.gdv.de/gdv/medien/medieninformationen) |
| `9f22cf3fab0959ba43dc` | praezision | 13 T | Text unverändert seit dem Befund | Die Einstufung als 'wichtigste' Versicherung ist ein Superlativ ohne messbare Datenbasis; die Branchenübersicht führt den Bereich lediglich als eines von vielen Themen. | [Quelle](https://www.gdv.de/gdv/medien/medieninformationen) |
| `b2056655968e6efdc2e7` | luecke | 13 T | Text unverändert seit dem Befund | Die konkreten Kostenspannen für den Austausch von Schließanlagen (3.000 bis 15.000 Euro) werden als Marktfakten ohne Quellenbeleg angeführt. | [Quelle](https://www.gdv.de/gdv/medien/medieninformationen) |
| `d51ac75377978096758b` | luecke | 13 T | Text unverändert seit dem Befund | Die genannten Jahresbeiträge für Single-, Paar- und Familientarife sind Marktdaten in Fakten-Positur, für die in der Branchenübersicht des GDV keine Belege vorliegen. | [Quelle](https://www.gdv.de/gdv/medien/medieninformationen) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 7209e2ad7a97835dcfe9 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 75cf7b56a46553b69cc2 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden b30ff6bb0e30b34853b6 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 2ce80e59004cbd9e77d3 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 4596ec48238e7de46a59 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a92fb678f4728499b1ab --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e1ec79471dae31eb7897 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden b9e7704ef805029adb92 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c129511e5ebead988fb4 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e9e29cfe3a0826c5b1c3 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3118535bad1721b5b820 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 44cd7bf183dddc2186dc --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden b5f4828cd89390008133 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 0c873b3b1ffb6711c81f --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 0e1d7ce4310440bfc12a --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1efb6b9c681527bdc3f1 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3472b7257b9fe7753f7c --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 4b20faa6f7e1fd8c9d47 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a45ea1281adca2a19fd8 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c194699a362e8da49f88 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden dfc7551a7e97153ec60b --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e6ad464ee44102f0f371 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden f66e2859fec38cf18b98 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 0374d0dc1f2e6fed2d48 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 055d80f9edc66a35e13c --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 10d515e4b6735437e447 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 4f77b64844ac2a55c8c7 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden b6d1d3aaa8939d507c5c --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden be5daf547ce46aa6d1f0 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d37bf3d2e7a83613a0a0 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 0503e03961bcf93ce5b5 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 9f22cf3fab0959ba43dc --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden b2056655968e6efdc2e7 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d51ac75377978096758b --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-09-21-ratenkredit-vergleich-zinsen-kosten-fallen` · nicht im Live-Bestand · 7 Befund(e)

Seite: `2026-09-21-ratenkredit-vergleich-zinsen-kosten-fallen`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `1a8f890aa4b4fd58b4c4` | luecke | 19 T | Text unverändert seit dem Befund | Keine Quelle belegt den durchschnittlichen Effektivzins von 7,60 % für Ratenkredite im Jahr 2026. | – |
| `d411660ec266386a310f` | luecke | 19 T | Text unverändert seit dem Befund | Keine Quelle belegt den durchschnittlichen Dispozins von 11,30 % im Jahr 2026. | – |
| `818616e120e6e290b61a` | luecke | 14 T | Text unverändert seit dem Befund | Ein Ratenkredit kostet laut Bundesbank im Schnitt nur 7,60 % – und löst den Dispo mit einer einzigen Überweisung ab. | – |
| `87d3f70af6ac04473d0b` | luecke | 14 T | Text unverändert seit dem Befund | Der Dispo verlangt dafür im Schnitt 11,30 % Zinsen im Jahr. | – |
| `520f8c03368b4cee65cb` | praezision | 13 T | Text unverändert seit dem Befund | Das BaFin-Portal dient dem individuellen Konditionsvergleich; die Nennung eines festen Durchschnittswerts von 11,30 % ist ohne Verweis auf eine statistische Erhebung der BaFin unpräzise. | – |
| `526a87b98ac99aaf1ea0` | luecke | 13 T | Text unverändert seit dem Befund | Für die pauschale Ersparnis von einem Prozentpunkt bei zweckgebundenen Autokrediten fehlt ein Beleg in der zitierten Verbraucherzentrale-Quelle. | – |
| `d6e443b97c446c4de576` | luecke | 13 T | Text unverändert seit dem Befund | Der spezifische Marktwert für Schaufensterzinsen (0,68 %) wird durch die MFI-Zinsstatistik nicht gedeckt, da diese lediglich gewichtete Durchschnittszinsen ausweist. | – |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1a8f890aa4b4fd58b4c4 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d411660ec266386a310f --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 818616e120e6e290b61a --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 87d3f70af6ac04473d0b --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 520f8c03368b4cee65cb --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 526a87b98ac99aaf1ea0 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d6e443b97c446c4de576 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-09-21-tierkrankenversicherung-hund-katze-kosten` · nicht im Live-Bestand · 14 Befund(e)

Seite: `2026-09-21-tierkrankenversicherung-hund-katze-kosten`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `691d9f6502c3ab27ab1f` | luecke | 19 T | Text unverändert seit dem Befund | Seit der Novelle der Gebührenordnung für Tierärzte (GOT) im November 2022 sind tierärztliche Leistungen spürbar teurer geworden; Berichte nennen Steigerungen von rund 15 bis 20 % gegenüber der alten Ordnung. | [Quelle](https://www.gdv.de/gdv/medien/medieninformationen) |
| `92791afa8961fe131b43` | luecke | 19 T | Text unverändert seit dem Befund | Beitragsspannen von rund 8 bis über 60 € monatlich zeigen, wie weit der Markt auseinanderliegt. | [Quelle](https://www.gdv.de/gdv/medien/medieninformationen) |
| `62d1a4e3464f2b467c0e` | luecke | 16 T | Text unverändert seit dem Befund | Früher Abschluss ist günstiger, weil junge Tiere meist günstigere Beiträge haben | – |
| `68da95d4a469007cdbdc` | luecke | 16 T | Text unverändert seit dem Befund | Stiftung Warentest hat in Finanztest 05/2025 insgesamt 121 Hunde‑OP‑Tarife geprüft | – |
| `cc4adf86e759173f2157` | luecke | 16 T | Text unverändert seit dem Befund | Seit der Novelle der Gebührenordnung für Tierärzte (GOT) im November 2022 sind tierärztliche Leistungen spürbar teurer geworden; Steigerungen von rund 15 % bis 20 % | – |
| `d83e50a30ac38824f0ae` | luecke | 16 T | Text unverändert seit dem Befund | Keine Quelle für die genannte Kostensteigerung von 15‑20 % nach GOT‑Novelle 2022 angegeben. | – |
| `f3e72ee66b01870f85af` | luecke | 16 T | Text unverändert seit dem Befund | Größere OP beim Hund inklusive Narkose und Nachsorge: 1.800 € bis 3.000 € | – |
| `1c3aa96470048753c59a` | luecke | 14 T | Text unverändert seit dem Befund | Keine Quelle für die Behauptung, dass Stiftung Warentest 121 Hunde‑OP‑Tarife geprüft hat und Beiträge von 8 bis über 60 € monatlich liegen. | – |
| `37e934006b0d7610e184` | luecke | 14 T | Text unverändert seit dem Befund | Keine Quelle für die Angabe, dass die GOT‑Novelle 2022 Tierarztkosten um 15‑20 % erhöht hat. | [Quelle](https://www.gdv.de/gdv/medien/medieninformationen) |
| `3974d7aff7ad0985f591` | luecke | 14 T | Text unverändert seit dem Befund | Die genannten Kostenspannen für Operationen (bis 5.000 €) sind als Marktfakten formuliert, aber weder durch die GOT-Einzelposten noch durch die aktuellen Meldungen der Verbraucherverbände gedeckt. | – |
| `68607629e581e19b45b9` | luecke | 14 T | Text unverändert seit dem Befund | Die Angabe einer pauschalen Kostensteigerung von 15 bis 20 % ist ein Marktdatum ohne Beleg; die zitierte Gebührenordnung (GOT) enthält lediglich Einzelgebührensätze, aber keine prozentualen Gesamttrends. | – |
| `aab12311fb4419ef69f5` | luecke | 14 T | Text unverändert seit dem Befund | Keine Quelle für die „3.000‑Euro‑Test‑Faustregel“ zur Bewertung von Rücklagen. | – |
| `d073745f7e942e0b3c9e` | praezision | 14 T | Text unverändert seit dem Befund | Dem Leistungsversprechen der OP-Versicherung fehlt die Nennung von Systemgrenzen; laut Verbraucherzentrale ist die Definition einer 'Operation' (z. B. Schnittführung) entscheidend für die Erstattung. | – |
| `d2a5e8a8444fe7ab6e03` | praezision | 14 T | Text unverändert seit dem Befund | Die Einstufung als 'bester Tarif' ist ein Superlativ ohne messbare Daten; die zugrunde liegende Untersuchung von Stiftung Warentest nutzt differenzierte Gewichtungen statt eines Pauschalurteils. | – |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 691d9f6502c3ab27ab1f --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 92791afa8961fe131b43 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 62d1a4e3464f2b467c0e --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 68da95d4a469007cdbdc --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden cc4adf86e759173f2157 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d83e50a30ac38824f0ae --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden f3e72ee66b01870f85af --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1c3aa96470048753c59a --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 37e934006b0d7610e184 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3974d7aff7ad0985f591 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 68607629e581e19b45b9 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden aab12311fb4419ef69f5 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d073745f7e942e0b3c9e --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d2a5e8a8444fe7ab6e03 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-09-21-zahnzusatzversicherung-kosten-leistungen-vergleich` · nicht im Live-Bestand · 11 Befund(e)

Seite: `2026-09-21-zahnzusatzversicherung-kosten-leistungen-vergleich`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `08fc7a260bd073baca94` | luecke | 18 T | Text unverändert seit dem Befund | Beitragsspanne 10 € bis 20 € (jung) bis 30 € bis 55 € (50 plus). | – |
| `70e057d4ede390391955` | luecke | 18 T | Text unverändert seit dem Befund | Zahnstaffel im ersten Jahr maximal 1.000 € bis 1.500 € erstattungsfähig. | – |
| `abda107da50f6ba21186` | luecke | 18 T | Text unverändert seit dem Befund | Implantat‑Beispiel: 3.200 € Kosten, Festzuschuss 230 €, Eigenanteil 2.970 €. | – |
| `d07bd58582b2fd581028` | luecke | 18 T | Text unverändert seit dem Befund | Viele Tarife leisten bis zum 3,5‑fachen GOZ‑Satz. | – |
| `37742b4b9dec824f79bf` | praezision | 14 T | Text unverändert seit dem Befund | Die Nennung eines pauschalen Festzuschusses von 230 € ist irreführend, da die Krankenkasse befundbezogene Festzuschüsse zahlt, die unabhängig von der Therapieform (Implantat) sind. | – |
| `4468d2a5b7b57bc856b9` | luecke | 14 T | Text unverändert seit dem Befund | Der Artikel verschweigt kollektive Rechtsschutzmöglichkeiten (Sammelklagen) gegen Versicherer bei unzulässigen Praktiken. | – |
| `7d051943f0c95f6b8a6e` | luecke | 14 T | Text unverändert seit dem Befund | Die Kostenspanne für Kieferorthopädie (3.000 € bis 6.000 €) wird ohne Referenzwert oder Absender als Marktfakt dargestellt. | – |
| `fe562d520c37bb807683` | praezision | 14 T | Text unverändert seit dem Befund | Die Bewertung als 'stärkster Tarif' ist ein Superlativ ohne messbare Datenbasis oder Verweis auf eine eigene Messung. | [Quelle](https://www.gdv.de/gdv/medien/medieninformationen) |
| `5c45a3753ee95f4f8ce9` | praezision | 13 T | Text unverändert seit dem Befund | Die Einstufung als 'gute Tarife' erfolgt ohne messbare Datenbasis oder Verweis auf eine spezifische Untersuchungsmethodik. | – |
| `96f64de8a19c297f4a99` | luecke | 13 T | Text unverändert seit dem Befund | Der konkrete Festzuschuss von 230 € wird als Marktfakt ohne Nennung des zugrunde liegenden Befundes oder einer behördlichen Quelle angeführt. | – |
| `a76760c3c79658bf7d5d` | luecke | 13 T | Text unverändert seit dem Befund | Es fehlt der Hinweis auf den relevanten Regulierungsrahmen (BaFin) für private Zusatzversicherungen, der für die Einordnung der Leistungsversprechen wesentlich ist. | – |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 08fc7a260bd073baca94 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 70e057d4ede390391955 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden abda107da50f6ba21186 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d07bd58582b2fd581028 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 37742b4b9dec824f79bf --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 4468d2a5b7b57bc856b9 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 7d051943f0c95f6b8a6e --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden fe562d520c37bb807683 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 5c45a3753ee95f4f8ce9 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 96f64de8a19c297f4a99 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a76760c3c79658bf7d5d --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-11-20-standby-kosten-senken-die-fiesesten-stromfresser-im-check` · nicht im Live-Bestand · 3 Befund(e)

Seite: `2026-11-20-standby-kosten-senken-die-fiesesten-stromfresser-im-check`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `a500dac95a8313ce0908` | praezision | 18 T | Text unverändert seit dem Befund | Das Versprechen, die 'besten Tarife' zu finden, ist ohne Nennung von Auswahlkriterien und Marktabdeckung unpräzise, da Portale nur eine Selektion und nicht den Gesamtmarkt abbilden. | – |
| `c4ad642118782d94b196` | luecke | 13 T | Text unverändert seit dem Befund | Es fehlt der Hinweis auf die Bundesnetzagentur als zuständige Aufsichtsbehörde für den Energiemarkt, die den regulatorischen Rahmen für Unternehmen und Technik setzt. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `f2b729044ee40c48a581` | praezision | 13 T | Text unverändert seit dem Befund | Die Empfehlung zum Anbieterwechsel ignoriert das Risiko kurzfristiger Lieferstopps trotz Preisgarantien, was aktuell Gegenstand von Sammelklage-Prüfungen gegen Anbieter wie grüüün ist. | – |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a500dac95a8313ce0908 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c4ad642118782d94b196 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden f2b729044ee40c48a581 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-09-21-unfallversicherung-vergleich-sinnvoll-kosten` · nicht im Live-Bestand · 14 Befund(e)

Seite: `2026-09-21-unfallversicherung-vergleich-sinnvoll-kosten`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `b35c8587f5fcf32eabe5` | luecke | 16 T | Text unverändert seit dem Befund | Keine Quelle für die empfohlene Grundsumme von 100.000 € für Kinder. | – |
| `f8378d325179de30c027` | luecke | 16 T | Text unverändert seit dem Befund | Keine Quelle für die Kosten‑Nutzen‑Behauptung, dass 100 € im Jahr eine sechsstellige Summe sichern. | – |
| `58e3ef65f211c3e8fac4` | luecke | 14 T | Text unverändert seit dem Befund | Es fehlt ein Hinweis auf den Regulierungsrahmen (BaFin) oder außergerichtliche Schlichtungsstellen, obwohl die Fundstellen die Relevanz rechtlicher Durchsetzung zeigen. | – |
| `a3e1c1518aadef8192f9` | praezision | 14 T | Text unverändert seit dem Befund | Das Vergleichsversprechen nennt keine Auswahlkriterien oder die Anzahl der berücksichtigten Tarife, was bei Affiliate-Links zur Einordnung der Marktabdeckung nötig wäre. | – |
| `b46c12ffb931ad0efab6` | luecke | 14 T | Text unverändert seit dem Befund | Es fehlt der Hinweis auf den relevanten Regulierungsrahmen (Aufsicht durch BaFin) und gesetzliche Informationspflichten, die für den Verbraucherschutz zentral sind. | – |
| `b842a5cc37b9c3276039` | praezision | 14 T | Text unverändert seit dem Befund | Der Artikel nennt keine konkreten Fristen für die Invaliditätsfeststellung (marktüblich 15 Monate), obwohl er diese als zentrales Prüfkriterium anführt. | – |
| `b8b1e0aad34be6b6e177` | luecke | 14 T | Text unverändert seit dem Befund | Die genannten Preisspannen für Kinder und Erwachsene sind Marktdaten ohne konkreten Quellenbeleg; die allgemeine Themen-Übersicht der Verbraucherzentrale belegt diese Werte nicht. | – |
| `cd122e06d6763deea614` | luecke | 14 T | Text unverändert seit dem Befund | Die genannten Jahresbeiträge für 2026 (z. B. 60 € bis 120 € für Büroberufe) sind Markt-Pauschalen ohne Quellenbeleg oder Absenderangabe (z. B. GDV oder VZ). | [Quelle](https://www.gdv.de/gdv/medien/medieninformationen) |
| `d99214e796768d95f585` | luecke | 14 T | Text unverändert seit dem Befund | Die Angabe der GDV-Empfehlung (z. B. Hand 55 %) ist ein konkreter Marktwert, der in der verlinkten Themen-Übersicht des Verbandes nicht aufgeführt ist. | [Quelle](https://www.gdv.de/gdv/medien/medieninformationen) |
| `e09c4c5bb477cb5c3265` | luecke | 14 T | Text unverändert seit dem Befund | Die als GDV-Standard deklarierten Werte der Gliedertaxe (z. B. Hand 55 %) sind durch die Branchen-Referenzseite nicht belegt; konkrete Prozentwerte fehlen in der Quelle. | [Quelle](https://www.gdv.de/gdv/medien/medieninformationen) |
| `071ac4d25cbe297dc57f` | luecke | 13 T | Text unverändert seit dem Befund | Referenzwerte für die Grundsumme werden ohne Nennung eines Absenders (z. B. laut Verbraucherzentrale) aufgeführt, was die Nachvollziehbarkeit der Empfehlung schwächt. | – |
| `246a9785c898ac3bbac6` | luecke | 13 T | Text unverändert seit dem Befund | Es fehlt die Erwähnung der zuständigen Aufsichtsbehörde (BaFin) als Teil des notwendigen Regulierungsrahmens für private Versicherungsunternehmen. | – |
| `d871c63b2c226e8c3a36` | luecke | 13 T | Text unverändert seit dem Befund | Die als GDV-Standard deklarierten Prozentsätze der Gliedertaxe werden durch die GDV-Fundstelle nicht gestützt; diese enthält lediglich eine Themenübersicht ohne konkrete Tabellenwerte. | [Quelle](https://www.gdv.de/gdv/medien/medieninformationen) |
| `e61a9aab041e37376b44` | praezision | 13 T | Text unverändert seit dem Befund | Der Ratgeber nennt keine konkreten Fristen für die Feststellung der Invalidität (üblich sind 12 oder 15 Monate), was für den Leser ein hohes Risiko für den Verlust von Leistungsansprüchen bedeutet. | – |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden b35c8587f5fcf32eabe5 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden f8378d325179de30c027 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 58e3ef65f211c3e8fac4 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a3e1c1518aadef8192f9 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden b46c12ffb931ad0efab6 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden b842a5cc37b9c3276039 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden b8b1e0aad34be6b6e177 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden cd122e06d6763deea614 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d99214e796768d95f585 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e09c4c5bb477cb5c3265 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 071ac4d25cbe297dc57f --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 246a9785c898ac3bbac6 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d871c63b2c226e8c3a36 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e61a9aab041e37376b44 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-11-16-stabile-gaskosten-lohnt-sich-eine-preisgarantie-fuer-dich` · nicht im Live-Bestand · 9 Befund(e)

Seite: `2026-11-16-stabile-gaskosten-lohnt-sich-eine-preisgarantie-fuer-dich`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `5a62c972f0d233911499` | praezision | 13 T | Text unverändert seit dem Befund | Superlatives ohne Messgrundlage – „Die besten Tarife findest du über unseren Partner‑Vergleich“ ist nicht belegt. | – |
| `6b4c2a24bb8e75decd34` | luecke | 13 T | Text unverändert seit dem Befund | Keine Quelle für die Aussage, dass eine Preisgarantie vor steigenden Beschaffungskosten und Netzentgelten schützt und Steuern ggf. ausgeschlossen sind. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `95f4f279372b73e1a247` | luecke | 13 T | Text unverändert seit dem Befund | Fehlende Belegangabe für die Behauptung, dass Steuern und staatliche Umlagen oft von der Garantie ausgenommen sind. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `fe60edbc0cbabfa38fcd` | luecke | 13 T | Text unverändert seit dem Befund | Keine Quelle für die Aussage, dass bei Insolvenz des Anbieters die Preisgarantie erlischt und der Grundversorger die Versorgung übernimmt. | – |
| `0b75fd46990b9ebd217b` | luecke | 10 T | Text unverändert seit dem Befund | Für den als Rechenbasis genutzten Referenzwert von 15.000 kWh fehlt die Angabe einer offiziellen Quelle (z. B. BDEW oder Bundesnetzagentur). | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `3ebcffb03060521f3ffd` | luecke | 10 T | Text unverändert seit dem Befund | Die Prognose steigender Kosten für 2026 und die Behauptung sinkender Neukundenpreise sind Marktdaten, für die im Text keine konkrete Fundstelle genannt wird. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `6516fd94cf1770038124` | luecke | 10 T | Text unverändert seit dem Befund | Eine Preisgarantie schützt nicht zwingend vor einseitiger Belieferungseinstellung; der vzbv prüft aktuell eine Sammelklage gegen einen Anbieter, der trotz Garantie die Lieferung einstellte. | – |
| `6ddaee93f9fd16091780` | praezision | 10 T | Text unverändert seit dem Befund | Das Risiko bei Anbieterproblemen umfasst nicht nur die Insolvenz, sondern auch die kurzfristige, unangekündigte Einstellung der Belieferung von Privatkunden. | – |
| `7c1694e3f3cc7825caf2` | praezision | 10 T | Text unverändert seit dem Befund | Die Ursache für das Verbleiben in der Grundversorgung ist oft mangelndes Wissen: Laut vzbv kennen 49 Prozent der Haushalte den Unterschied zum Sondervertrag nicht. | – |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 5a62c972f0d233911499 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 6b4c2a24bb8e75decd34 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 95f4f279372b73e1a247 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden fe60edbc0cbabfa38fcd --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 0b75fd46990b9ebd217b --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3ebcffb03060521f3ffd --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 6516fd94cf1770038124 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 6ddaee93f9fd16091780 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 7c1694e3f3cc7825caf2 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `mietwagen` · nicht im Live-Bestand · 2 Befund(e)

Seite: `mietwagen`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `7e17946c5bc8d95449ba` | luecke | 11 T | Text unverändert seit dem Befund | Der Mietwagen ist der Teil der Reise, an dem aus 29 €/Tag 79 €/Tag werden, wenn du unvorbereitet ankommst. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |
| `94830fb3a5d7de06e8d1` | luecke | 11 T | Text unverändert seit dem Befund | Echte Kreditkarte ... mit mindestens 1.000 € bis 1.500 € freiem Limit wird verlangt. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 7e17946c5bc8d95449ba --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 94830fb3a5d7de06e8d1 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-11-27-finanzielles-sicherheitsnetz-so-schuetzt-du-dein-erspartes` · nicht im Live-Bestand · 5 Befund(e)

Seite: `2026-11-27-finanzielles-sicherheitsnetz-so-schuetzt-du-dein-erspartes`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `4d4213b1f3c1cd21f12a` | praezision | 10 T | Text unverändert seit dem Befund | Die Inflation bleibt laut Prognose vor allem wegen gestiegener Energiepreise und deren Folgewirkungen noch längere Zeit erhöht. | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/deutschland-prognose-der-bundesbank-deutsche-wirtschaft-im-aufschwung-1019294) |
| `5b7597138d43e69aae6a` | praezision | 10 T | Text unverändert seit dem Befund | Für die Planung der Sparrate ist das prognostizierte Wachstum der Tarifverdienste von 2,7 % im Jahr 2027 eine relevante Rechenbasis. | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/ezb/wage-tracker-der-ezb-bei-2-7-im-jahr-2027-1019468) |
| `8b50b47fb447ffe3736a` | luecke | 10 T | Text unverändert seit dem Befund | Die Einlagensicherung ist ein relevanter Regulierungsrahmen, der im Artikel ohne Beleg bleibt und fälschlich als Modellwert deklariert wird (Regel 9c, 11b). | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/ezb/ezb-veroeffentlicht-statistik-der-bankenaufsicht-ueber-bedeutende-institute-fuer-das-dritte-quartal-2026-945132) |
| `a0926871a05d6d9d0bda` | praezision | 10 T | Text unverändert seit dem Befund | Das Risiko eines Jobverlusts wird durch den prognostizierten anhaltenden wirtschaftlichen Aufschwung und eine sich erholende Binnennachfrage relativiert. | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/deutschland-prognose-der-bundesbank-deutsche-wirtschaft-im-aufschwung-1019294) |
| `ce76dc5e2978be4c1d79` | luecke | 10 T | Text unverändert seit dem Befund | Die Behauptung hoher Dispozinsen ist eine Marktdatenaussage ohne Beleg; konkrete Neukundenpreise oder Referenzwerte fehlen gemäß Regel 9(a). | [Quelle](https://www.bundesbank.de/de/presse/pressenotizen) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 4d4213b1f3c1cd21f12a --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 5b7597138d43e69aae6a --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 8b50b47fb447ffe3736a --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a0926871a05d6d9d0bda --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ce76dc5e2978be4c1d79 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-12-18-reisekasse-fuellen-mehr-geld-fuer-deinen-naechsten-urlaub` · nicht im Live-Bestand · 15 Befund(e)

Seite: `2026-12-18-reisekasse-fuellen-mehr-geld-fuer-deinen-naechsten-urlaub`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `06d0ac273f32c241021d` | luecke | 4 T | Text unverändert seit dem Befund | Keine Quelle für die behauptete Einsparung von 300 € jährlich durch Vertrags‑Check angegeben. | – |
| `71339af352c2f5abbffc` | praezision | 4 T | Text unverändert seit dem Befund | Behauptung, dass ein separates Urlaubskonto das Ausgeben verhindert, ohne Evidenz angegeben. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |
| `95910ca58ba8bf97c8e3` | luecke | 4 T | Text unverändert seit dem Befund | Doch auf das Jahr gerechnet ergibt das eine Summe von über 900 € bei 230 Arbeitstagen (Modellrechnung). | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |
| `a9689328f32c28f29856` | luecke | 4 T | Text unverändert seit dem Befund | Keine Quelle für die angenommene Cashback‑Ersparnis von 120 € pro Jahr angegeben. | – |
| `af3ee3a3128d79c2a00c` | luecke | 4 T | Text unverändert seit dem Befund | Wenn du konsequent drei Tage pro Woche auf kleine Spontankäufe von je 10 € verzichtest, sparst du im Monat 120 € (Modellrechnung). Auf das Jahr gerechnet sind das 1.440 € (Modellrechnung). | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |
| `c4c73dc7d243a721abe9` | luecke | 4 T | Text unverändert seit dem Befund | Keine Quelle für die angenommene monatliche Ersparnis von 120 € durch No‑Spend‑Tage angegeben. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |
| `f7cb9c9eeacd16696172` | praezision | 4 T | Text unverändert seit dem Befund | Leistungsversprechen ohne Mechanismus: „Ein Wechsel dauert heute oft nur wenige Minuten …“ | – |
| `0a85e19f359c6fe362cc` | luecke | 2 T | Text unverändert seit dem Befund | Keine Quelle für die Angabe, dass durch Anbieterwechsel 100‑200 € pro Jahr eingespart werden können. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |
| `4d7dc946e146840e67d7` | luecke | 2 T | Text unverändert seit dem Befund | Keine Quelle für die genannte Einsparung von 300 € jährlich durch Prüfung von Strom-, Gas- und Internetverträgen. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |
| `d54ed4e490193cb340a3` | praezision | 2 T | Text unverändert seit dem Befund | Die Aussage, dass ein separates Urlaubskonto das Ausgeben des gesparten Geldes verhindert, ist nicht belegt und zu pauschal. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |
| `e2803b338e7fe105f250` | praezision | 2 T | Text unverändert seit dem Befund | Ein separates Urlaubskonto verhindert, dass das gesparte Geld für andere Dinge ausgegeben wird. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |
| `132fb452a6ccb6a2afef` | luecke | 0 T | Text unverändert seit dem Befund | Unbelegte Aussage, dass ein separates Urlaubskonto Ausgaben verhindert | – |
| `605983152ed5a7203567` | luecke | 0 T | Text unverändert seit dem Befund | Keine Quelle für die behauptete Ersparnis von 300 € jährlich durch Strom‑, Gas‑ und Internet‑Check | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |
| `6594218827fcd94e0d91` | luecke | 0 T | Text unverändert seit dem Befund | Keine Daten zu 5 % Cashback‑Rate bei 200 € Einkauf | – |
| `82fb41c70de68ce8d4ab` | luecke | 0 T | Text unverändert seit dem Befund | Ein Wechsel dauert heute oft nur wenige Minuten und wird meist komplett digital abgewickelt; das ist ein Modellwert. | [Quelle](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 06d0ac273f32c241021d --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 71339af352c2f5abbffc --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 95910ca58ba8bf97c8e3 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a9689328f32c28f29856 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden af3ee3a3128d79c2a00c --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c4c73dc7d243a721abe9 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden f7cb9c9eeacd16696172 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 0a85e19f359c6fe362cc --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 4d7dc946e146840e67d7 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d54ed4e490193cb340a3 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e2803b338e7fe105f250 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 132fb452a6ccb6a2afef --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 605983152ed5a7203567 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 6594218827fcd94e0d91 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 82fb41c70de68ce8d4ab --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-12-25-smart-home-diese-geraete-sparen-wirklich-strom` · nicht im Live-Bestand · 5 Befund(e)

Seite: `2026-12-25-smart-home-diese-geraete-sparen-wirklich-strom`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `09e59b44da8028c32eb4` | luecke | 4 T | Text unverändert seit dem Befund | Die Heizung ist im Winter der größte Strom‑ und Gasverbraucher. | – |
| `321b656b99fcd0854f29` | luecke | 4 T | Text unverändert seit dem Befund | bei einem durchschnittlichen Strompreis von etwa 30 Cent pro kWh (allgemeine Faustregel für Haushaltsstrom) | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `867a55eb5a8b1448dd84` | luecke | 4 T | Text unverändert seit dem Befund | Die Kosten für eine smarte Steckdose liegen meist im niedrigen zweistelligen Euro‑Bereich. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `da006e50a0e52c8f7659` | praezision | 4 T | Text unverändert seit dem Befund | Durch einen Bewegungsmelder reduziert sich der Verbrauch auf das notwendige Minimum. | – |
| `e7399e8f2ec7fe822c9e` | luecke | 4 T | Text unverändert seit dem Befund | Ein Energiemonitor, der zwischen Zähler und Hausanschluss geschaltet wird, liefert Echtzeit‑Daten. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 09e59b44da8028c32eb4 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 321b656b99fcd0854f29 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 867a55eb5a8b1448dd84 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden da006e50a0e52c8f7659 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e7399e8f2ec7fe822c9e --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-12-28-heizung-fit-fuer-den-winter-sparen-beginnt-im-spaetsommer` · nicht im Live-Bestand · 5 Befund(e)

Seite: `2026-12-28-heizung-fit-fuer-den-winter-sparen-beginnt-im-spaetsommer`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `03ab6b542ad9d370bded` | luecke | 4 T | Text unverändert seit dem Befund | Neukunden erhalten saubere Rabatte und Wechselboni, während Bestandskunden oft viel zu viel zahlen. | – |
| `1833a8b3c66cac311dc9` | luecke | 4 T | Text unverändert seit dem Befund | Ein jährlicher Vergleich sichert dir dauerhaft die besten Preise. | – |
| `869752c5d5dcb428bf09` | luecke | 4 T | Text unverändert seit dem Befund | Treue zahlt sich bei Dienstleistern leider fast nie aus. | – |
| `a5d2e012d516e5ed2474` | luecke | 4 T | Text unverändert seit dem Befund | Die Aussage, dass bei Affiliate‑Links für den Nutzer keine Mehrkosten entstehen, wird nicht belegt. | – |
| `c15f827f68b834869143` | luecke | 4 T | Text unverändert seit dem Befund | Der Artikel nennt keinen regulatorischen Rahmen (z. B. Bundesnetzagentur) für Heizung, Strom oder Gas. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 03ab6b542ad9d370bded --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1833a8b3c66cac311dc9 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 869752c5d5dcb428bf09 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a5d2e012d516e5ed2474 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c15f827f68b834869143 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-10-26-gastarife-vergleichen-vor-dem-herbst` · nicht im Live-Bestand · 2 Befund(e)

Seite: `2026-10-26-gastarife-vergleichen-vor-dem-herbst`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `9722352fd50346b6dcef` | luecke | 2 T | Text unverändert seit dem Befund | Beim Strom ist der technische Wechsel seit dem 6. Juni 2025 an Werktagen binnen 24 Stunden möglich (Q2). | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `ebe0d7200afe364045c1` | luecke | 2 T | Text unverändert seit dem Befund | Die Behörde beaufsichtigt den Gasmarkt und legt die Regeln für den Wechsel fest. Die Preise für Haushalte genehmigt sie nicht. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 9722352fd50346b6dcef --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ebe0d7200afe364045c1 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-12-28-handyvertrag-kuendigen-so-kommst-du-aus-der-vertragsverlaengerung` · nicht im Live-Bestand · 5 Befund(e)

Seite: `2026-12-28-handyvertrag-kuendigen-so-kommst-du-aus-der-vertragsverlaengerung`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `19211b0974032436c2b1` | veraltet | 2 T | Text unverändert seit dem Befund | Eine Kündigung per E‑Mail ist rechtlich nicht zulässig; das Gesetz verlangt Schriftform. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |
| `949b1d9e49be3e3c8d7c` | luecke | 2 T | Text unverändert seit dem Befund | Kein Hinweis auf die gesetzliche Grundlage des Sonderkündigungsrechts bei Preiserhöhung. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |
| `98f2a4305e502634053b` | luecke | 2 T | Text unverändert seit dem Befund | Keine Quelle angegeben, die die allgemeine Angabe einer drei‑Wochen‑Frist belegt. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |
| `da5708e408c4f6ae4c7f` | praezision | 2 T | Text unverändert seit dem Befund | Pauschale Aussage, dass die meisten Verträge sich automatisch um 12 Monate verlängern, ohne Datenbasis. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |
| `fc30ba441081323295a6` | veraltet | 2 T | Text unverändert seit dem Befund | Die gesetzliche Kündigungsfrist für Mobilfunkverträge beträgt drei Monate, nicht drei Wochen. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 19211b0974032436c2b1 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 949b1d9e49be3e3c8d7c --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 98f2a4305e502634053b --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden da5708e408c4f6ae4c7f --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden fc30ba441081323295a6 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-12-30-so-gross-sollte-dein-notgroschen-wirklich-sein` · nicht im Live-Bestand · 3 Befund(e)

Seite: `2026-12-30-so-gross-sollte-dein-notgroschen-wirklich-sein`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `38b79ae553ce8640475e` | luecke | 2 T | Text unverändert seit dem Befund | Behauptung, dass jährlicher Vertragsvergleich bei Strom/Internet Geld spart, ohne Beleg. | [Quelle](https://www.bundesbank.de/en/press/press-releases/announcement-of-the-basic-rate-of-interest-as-of-1-january-2027-adjustment-to-2-02--1019712) |
| `6812731efdc13ad2279b` | praezision | 2 T | Text unverändert seit dem Befund | Pauschale Aussage, dass Treue bei Dienstleistern fast nie lohnt, ohne Messgröße. | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/ezb/ezb-aktualisiert-makroprudenzielle-strategie-fuer-den-bankensektor-und-legt-fokus-auf-aufbau-freigebbarer-kapitalpuffer-945140) |
| `ebad24e2dcfce254471f` | luecke | 2 T | Text unverändert seit dem Befund | Empfehlung 3‑6 Monatsausgaben als Notgroschen ohne Quellenangabe. | [Quelle](https://www.bundesbank.de/de/presse/pressemitteilungen/bekanntgabe-des-basiszinssatzes-zum-1-januar-2027-anpassung-auf-2-02--1019710) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 38b79ae553ce8640475e --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 6812731efdc13ad2279b --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ebad24e2dcfce254471f --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-11-16-e-auto-laden-so-senkst-du-deine-stromkosten` · nicht im Live-Bestand · 2 Befund(e)

Seite: `2026-11-16-e-auto-laden-so-senkst-du-deine-stromkosten`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `93e306bd7ce714dba274` | luecke | 0 T | Text unverändert seit dem Befund | Preisgarantie von zwölf Monaten ist ein guter Wert | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |
| `cf61733003e99b7203fb` | luecke | 0 T | Text unverändert seit dem Befund | Preis an Schnellladestationen ist meist 20 Cent oder mehr höher als zu Hause | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 93e306bd7ce714dba274 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden cf61733003e99b7203fb --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

### `2026-11-09-wlan-verbessern-mesh-system-oder-repeater-im-check` · nicht im Live-Bestand · 3 Befund(e)

Seite: `2026-11-09-wlan-verbessern-mesh-system-oder-repeater-im-check`

| Befund-ID | Typ | Alter | Fassung | Beanstandung | Beleg |
|---|---|---|---|---|---|
| `6d89862b38c33c827817` | praezision | 52 T | Seite nicht lesbar – nicht entscheidbar | Die pauschale Behauptung, Hardware bleibe stets Eigentum des Nutzers, ist unpräzise, da die Bundesnetzagentur die Kupfer-Glas-Migration begleitet, die oft providerseitige Technikwechsel und neue Netzabschlusspunkte erfordert. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |
| `72bbf29e4ef70a71ad06` | luecke | 52 T | Seite nicht lesbar – nicht entscheidbar | Aussagen zu Markttrends wie hohen Neukundenrabatten und Wechselprämien werden als Marktfakten ohne Bezug zu offiziellen Referenzwerten oder Berichten der Aufsichtsbehörde dargestellt. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |
| `f0103f4c6a777aaa4845` | luecke | 52 T | Seite nicht lesbar – nicht entscheidbar | Der Ratgeber thematisiert den Anbieterwechsel und Bandbreiten, lässt aber den regulatorischen Rahmen der Bundesnetzagentur zur Breitbandversorgung und zum Verbraucherschutz bei Minderleistung unerwähnt. | [Quelle](https://www.bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/start.html) |

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 6d89862b38c33c827817 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 72bbf29e4ef70a71ad06 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden f0103f4c6a777aaa4845 --von "<Name>" --begruendung "<was geprüft/geändert wurde>"
```

---

_Diese Akte entscheidet nichts und schließt nichts. Sie macht sichtbar, was zu entscheiden ist, wer es entscheiden muss (Herausgeber/Redaktion) und wie der Schließweg lautet. Regel: `scripts/faktenfrische_befund_ledger.py`, Governance C46._
