# Freigabe-Vorlage — KI-Kennzeichnung des Bestands (#1028)

**Status: nicht unterschrieben.** Diese Datei ist die Vorlage für die ausdrückliche
Betreiberfreigabe nach `docs/KI-TRANSPARENZ-ABNAHME.md` §5.2. Sie ist **kein** Nachweis,
solange der Abschnitt „Entscheidung" leer bleibt; die formale Prüfung
(`scripts/ki_frist_freigabe.py`) bricht ab, wenn Bündel-Hash, Konto und Zeitpunkt
fehlten.

Ein Hash beweist die Datei, nicht die Wahrheit ihrer Aussage. Unterschreiben heißt
hier: Ich habe die Unterlagen gelesen und trage die Freigabe bewusst.

## 1. Was hier zur Entscheidung steht

| Bestandteil | Zweck | Belegt durch |
|---|---|---|
| `anbieter.md` | schriftliche Auskünfte je System (§1) | Anbieter-Schreiben, Datum, Ansprechpartner |
| `bilder.md` | Herkunft und Ausspielung der Covers (§2) | Pixelgleichheit, Metadaten, Readback |
| `register.md` | Register- und Bildentscheidungen (§3) | Register-Gate, Einzelfallentscheidungen |
| `live.md` | Live-Abnahme (§4) | Lauf von `ki_live_abnahme.py` **plus** die manuellen Browser-/Plattformprüfungen |
| `laufprotokoll-<fenster>.jsonl` | Laufbeleg „wer hat geliefert" | `ki_angebotsprotokoll.py --snapshot` |
| `abschluss.json` | Maschinenlesbares Belegmanifest (§5.2) | dieses Bündel, gebunden über `buendel_sha256` |

## 2. Was hier bewusst **nicht** behauptet wird

- Keine Aussage, dass ein Anbieter seine §50-Abs.-2-Pflicht erfüllt. Das bleibt Aufgabe des Anbieters; das Register dokumentiert nur den Stand der Anfrage.
- Keine Aussage, dass die Kennzeichnung vollständig ist. Ein grünes Gate belegt Konsistenz der geprüften Angaben, nicht die tatsächliche Herkunft.
- Keine Aussage zur Rechtskonformität; dieses Dokument ist keine Rechtsberatung.

## 3. Vor der Unterschrift zu prüfen

1. `python3 scripts/ki_systemregister.py --gate` → kein Befund.
2. `python3 scripts/ki_angebotsprotokoll.py --gate` → kein Befund.
3. Live-Abnahme nach §4 vollständig (inkl. Pinterest und den manuellen Browser-Prüfungen) und `live.md` geschrieben.
4. `python3 scripts/ki_manifest_pruefung.py --manifest docs/ki-vo-abschluss/abschluss.json` → kein Befund.
5. `python3 scripts/ki_frist_freigabe.py --check` (bzw. der Fristen-Workflow) → bestanden.

## 4. Entscheidung

Die Unterlagen oben sind geprüft. Ich genehmige die Freigabe der KI-Kennzeichnung
des Bestands für die Auslieferung zum dokumentierten Stand.

- **Bündel-SHA-256** (ohne Freigabeblock; errechnet sich aus dem Manifest):
  `____________________________________________`
- **GitHub-Konto:** `frank-hartung`
- **UTC-Zeitpunkt:** `____________________Z`

Name: ______________________________________________

Ort, Datum: ________________________________________

Unterschrift / ausdrückliche schriftliche Erklärung: ______________________

## 5. Nach der Unterschrift

1. Datei als UTF-8 speichern, den SHA-256 eintragen:
   `sha256sum docs/ki-vo-abschluss/freigabe.md`
2. Manifest-Feld `betreiberfreigabe.nachweis` setzen und `buendel_sha256` prüfen.
3. `scripts/ki_manifest_pruefung.py` und `scripts/ki_frist_freigabe.py --check` erneut laufen lassen.
4. Erst danach den Fristen-Workflow mit `erledigt=ki-vo-kennzeichnung-bestand` starten.
