# Betreiber-Entscheidung: Umgang mit den offenen Anbieternachweisen (#1028)

**Datum:** 15.12.2026 · **Frist:** 02.12.2026 (§3b, Art. 111 Abs. 4 KI-VO) — bereits verstrichen,
Ausnahmezeitraum läuft · **Frist-ID:** `ki-vo-kennzeichnung-bestand`
**Ebene:** Beleg-Zusammenstellung und Technik. **Keine Rechtsberatung.**
**Gegenstand:** die vier Textanbieter, zwei Stimmenanbieter, der lokale Renderer und der Assistent
**Messstand:** Branch `arena/1a3cce25-franksfinanzcheck-blog`, Commit `6664118` (Basis `main`),
Register `data/ki_systeme.yaml` (9 Einträge), Protokollregel in `scripts/ki_angebotsprotokoll.py`

---

## 1. Ausgangslage

Die technische Seite ist gebaut und geprüft: Das Systemregister hält die Inventur nach §1,
das Angebotsprotokoll macht sichtbar, welcher Gliedpunkt einer Fallback-Kette tatsächlich
geantwortet hat, beide laufen im Deploy und in der Provenienz-Wache. Was fehlt, sind ausschließlich
**externe** Antworten und die daraus folgende Freigabe. Keine weitere Code-Arbeit kann diese Lücke
schließen – jede Behauptung im Gegenzug wäre eine Erfindung.

Die Entscheidung betrifft deshalb nicht „wie baut man das weiter", sondern „was gilt bis die
Antworten kommen".

## 2. Entscheidung 1 — Unbekannt bleibt offen, ohne Ausnahme

Es wird **keine** Auskunft geschätzt, abgeleitet oder aus Produktdokumentation „abgeleitet".
Der Registereintrag `anbieterauskunft: offen` ist die korrekte Endaussage, solange kein Schreiben
vorliegt. Eine allgemeine Produkt- oder Forschungsseite wird nicht als Bestätigung der konkreten
Konfiguration geführt.

**Begründung:** Ein falsches „bestätigt" ist im Fehlerfall schwerer zu korrigieren als ein offener
Eintrag, und der offene Eintrag ist ehrlich prüfbar (Wache zählt ihn, Status meldet ihn).

## 3. Entscheidung 2 — Der Assistent bleibt deaktiviert

Der `/chat`-Assistent bleibt aus, bis für die **vier Textketten** (Groq, NVIDIA, Cloudflare,
Gemini) schriftliche Auskünfte vorliegen. Aktiviert wird er ausschließlich über das Setzen von
`kiAssistentEndpoint` in `hugo.toml` – also über einen bewussten Konfigurationsakt, nicht durch
einen Code-Commit.

**Begründung:** Das Impressum sagt heute zutreffend, dass keine KI „direkt mit Besuchern interagiert".
Würde der Worker parallel zur offenen Auskunft aktiviert, wäre diese Aussage sofort falsch und die
Dialog-Hinweisfläche wäre ein Gegenstand des laufenden §1-Verfahrens. Die bereits eingebaute
Art.-50-Abs.-1-Offenlegung im Dialogkopf bleibt davon unberührt; sie wird mit dem Endpoint wirksam.

## 4. Entscheidung 3 — Das Protokoll ist ein Laufbeleg, kein Bestandteil des Repos

`data/ki_angebotsprotokoll.jsonl` bleibt ein Laufartefakt im Arbeitsverzeichnis. Es wird nicht
eingecheckt und nicht dauerhaft „geschrieben", sondern pro Release-Fenster archiviert:

    python3 scripts/ki_angebotsprotokoll.py --snapshot docs/ki-vo-abschluss/laufprotokoll-<fenster>.jsonl

Der Befehl kopiert nur bei sauberem Gate-Stand, weigert sich, eine bestehende Datei zu überschreiben,
und drucket SHA-256, Größe und Zeitraum. Genau diese Datei kann §5.2 als `nachweis` referenzieren.

**Begründung:** (a) Laufprotokolle sind volumen- und zeitabhängig; ein eingecheckter Log altert ohne
Belegwert. (b) §5.1 verlangt redigierte, freigabefähige Nachweise unter `docs/ki-vo-abschluss/` –
ein Snapshot ist genau das, ein Arbeitsbaum-Log nicht. (c) Ein beschädigter Log wird dadurch nie als
„Beleg" archiviert, weil der Snapshot bei Befunden abbrecht.

## 5. Entscheidung 4 — Reihenfolge der Anfragen

1. **Groq, NVIDIA, Cloudflare, Gemini** – die vier Textketten, die heute aktiv laufen; je ein
   Antwortbogen aus `ki_systemregister.py --brief <id>`.
2. **ElevenLabs und Microsoft (Edge-Neuralstimmen)** – Tonkanal; eigene Fragen zu Markierung und
   zu der Stimme als „modellhaft erzeugtes Audio".
3. **Piper** – kein API-Aufruf, keine ausgelieferte Cloud-Ressource. Hier ist keine Anbieterauskunft
   nach §1 fällig, sondern die dokumentierte Rollenprüfung (Betreiberrolle, lokale Inferenz), die im
   Register bereits als `rolle: betreiber` mit Begründung steht.

## 6. Entscheidung 5 — Was bei Nichterscheinen der Antworten gilt

Bleibt eine Antwort aus, bleibt der Eintrag offen; das Register zeigt das, die Wache meldet es, und
der Fristen-Workflow-Lauf `erledigt=ki-vo-kennzeichnung-bestand` wird **nicht** gestartet. Es wird
nicht auf ein automatisiertes „erledigt" zurückgegriffen. Die Ausnahmezeit nach §3b ist zu
dokumentieren, nicht zu überspielen.

## 7. Was diese Entscheidung nicht leistet

Sie begründet keine Rechtskonformität und ersetzt weder die schriftlichen Auskünfte noch die
Live-Abnahme nach §4 oder die ausdrückliche Betreiberfreigabe nach §5.2. Ein grünes Gate beweist
keine Anbieter-Konformität; diese Entscheidung verhindert nur, dass aus einer Lücke eine
Behauptung wird.

## 8. Nächste ausführbare Schritte

| Schritt | Träger | Output |
|---|---|---|
| Briefe versenden (Reihenfolge §5) | Betreiber | Versandnachweis je Anbieter |
| Antworten eintragen (`anbieterauskunft`, `mitteilung_am`, `nachweis`) | Agent | Register-Diff, Wache bleibt grün |
| Live-Abnahme §4 | Agent | `live.md` mit UTC-Zeitpunkt und URLs |
| Manifest §5.2 | Agent | `abschluss.json` mit `buendel_sha256` |
| Freigabe | Betreiber | `freigabe.md` |
