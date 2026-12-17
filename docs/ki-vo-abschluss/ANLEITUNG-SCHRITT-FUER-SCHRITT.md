# KI-VO-Kennzeichnung des Bestands — Schritt-für-Schritt-Anleitung

Diese Anleitung führt den Betreiber vom heutigen Stand bis zum Start des
Fristen-Workflows. Sie ist als Wegbeschreibung gedacht: Jeder Schritt nennt
das Ziel, den Befehl (falls vorhanden), das erwartete Ergebnis und **wer** ihn
ausführen muss. Die technischen Prüfungen sind automatisiert; die drei
menschlichen Schritte aus `docs/KI-TRANSPARENZ-ABNAHME.md` §6 bleiben Ihre.

> **Wichtig:** Diese Anleitung ist ein Navigationshilfsmittel, kein Nachweis und
> keine Freigabe. Ein grüner Lauf eines Prüfwerkzeugs heißt „die geprüften
> Angaben sind konsistent", nicht „die Kennzeichnung ist vollständig" oder
> „der Anbieter ist konform". Nichts wird hier nachträglich „nachgereicht";
> was fehlt, bleibt offen.

> **Vorab: Der Blog läuft ohne die Schritte 2 bis 12 weiter.**
> Veröffentlichen, Deploy und die täglichen Prüfungen hängen an keinem dieser
> Schritte — sie laufen auch dann, wenn Sie davon nichts ausführen. Schritt 0
> und 1 gehören zum laufenden Betrieb; alles ab Schritt 2 dient dem
> **Abschluss-Nachweis** (#1028). Solange der nicht abgeschlossen ist, bleibt
> die Akte offen — ein dokumentierter Zustand
> (`docs/ENTSCHEIDUNG-KI-VO-BESTAND-2026-12-15.md`, Entscheidung 5), kein
> Betriebsstopp. Keiner der Schritte muss heute erledigt werden, und keiner
> darf übersprungen werden, indem ein Ergebnis behauptet wird.

## Schnellübersicht

| # | Schritt | Ausführend | Vorbedingung |
|---|---|---|---|
| 0 | Stand prüfen | Werkzeug | – |
| 1 | Dauerbetrieb etablieren | Werkzeug | – |
| 2 | Schriftliche Anbieterauskunft je System | **Betreiber** (Versenden, Einordnen) | Register |
| 3 | Bildherkunft dokumentieren | Werkzeug + Betreiber | – |
| 4 | Registerentscheidungen für `menschlich`-Einträge | **Betreiber** | Bildnachweis |
| 5 | Deploy auf `main` abwarten | Werkzeug/CI | 3, 4 |
| 6 | Live-Abnahme §4 | Werkzeug + **Betreiber** (Browser/Plattform) | 5 |
| 7 | Laufprotokoll-Snapshot | Werkzeug | sauberes Protokoll |
| 8 | Belegmanifest `abschluss.json` | Werkzeug + Betreiber (Inhalt) | 2, 3, 6, 7 |
| 9 | Mechanischer Gegencheck | Werkzeug | 8 |
| 10 | Ausdrückliche Freigabe `freigabe.md` | **nur Betreiber** | 9 |
| 11 | Integration nach `main`, Deploy-Abgleich | Werkzeug/CI | 10 |
| 12 | Fristen-Workflow starten | **nur `frank-hartung`** | 11 |

Schritte 2, 4, 6 (Browser-Teil) und 10 sind die menschlichen Teile. Sie sind
bewusst nicht in eine Pipeline verlagert: Sie erzeugen Belege und Entscheidungen,
keine Messwerte.

Schritt 0 und 1 sind der **laufende Betrieb** — diese beiden brauchen Sie
dauerhaft, den Rest nur beim Abschluss. Schritte 2 bis 12 sperren nichts zu:
solange sie offen bleiben, gilt der Stand aus Entscheidung 5 der
Betreiber-Entscheidung vom 15.12.2026, und der Blog wird normal betrieben.

## 0. Den aktuellen Stand sehen

```bash
python3 scripts/ki_abschluss_roestung.py
```

Die Ausgabe ist eine Liste von sechs Voraussetzungen — Systemregister,
schriftliche Anbieterauskunft, Live-Abnahme-Dokument, Laufprotokoll-Snapshot,
Belegmanifest, Betreiberfreigabe — jeweils mit Befund und nächstem Schritt. Der
Befehl endet mit Exit 1, solange nicht alle erfüllt sind. `--json` liefert dieselbe
Fassung maschinenlesbar.

Zum technischen Alltag gehört später `python3 scripts/ki_pflege.py` (Schritt 1);
der Reifegrad-Bericht bleibt der Überblick **vor** einem Freigabefenster.

## 1. Dauerbetrieb: der eine Befehl

```bash
python3 scripts/ki_pflege.py
```

Der Lauf prüft drei Dinge und ändert nichts außer dem Bericht:

1. das **Systemregister** gegen den Code (Anbieter, Modell-IDs, Transportweg),
2. das **Angebotsprotokoll** auf Struktur und Anbieter-Zuordnung,
3. – falls vorhanden – das **Belegmanifest** auf Konsistenz.

Er schreibt `docs/ki-vo-abschluss/pflege-<datum>.md`; Exit 0 heißt
„technisch sauber", Exit 1 nennt die Befunde samt erstem Handgriff.

**Sie müssen diesen Befehl nicht ausführen:** Seit 17.12.2026 liefert der
Deploy den Bericht nach jedem Push nach `main` automatisch in die
Lauf-Zusammenfassung des `deploy`-Jobs — auch bei Änderungen an
`llm_client.py`, `ff_voice_backends.py`, `cloudflare/ki-assistent/worker.js`
oder `data/ki_transportweg.yaml`. Der Einzelaufruf bleibt für spontane
Zwischenstände, etwa vor einem Freigabefenster. Ein Lauf ersetzt weder
Live-Abnahme noch Freigabe — er hält nur den technischen Teil auf Stand.

## 2. Schriftliche Anbieterauskunft (§1)

> **Für den laufenden Betrieb des Blogs nicht nötig.** Dieser Schritt wird nur
> ausgeführt, wenn der Abschluss-Nachweis abgeschlossen werden soll. Ohne ihn
> bleibt der Register-Eintrag `offen` — erlaubt, ehrlich und vom Gate nicht
> beanstandet — und der Fristen-Workflow wird nicht gestartet. Der Blog läuft
> gleichwohl weiter. Die Briefe selbst sind ein Handgriff des Betreibers: Text
> aus `--brief` kopieren, Absender und Kontakt ergänzen, absenden — in welcher
> Reihenfolge und wann, entscheiden Sie; nichts daran hängt im Tagesbetrieb.

### 2.1 Entscheiden, welche Systeme betroffen sind

`ki_abschluss_roestung.py` nennt aktuell sechs Systeme ohne schriftliche Auskunft:
Groq, NVIDIA NIM, Cloudflare Workers AI, Google Gemini, ElevenLabs und Microsoft
Edge-Neuralstimmen. Zwei Einträge brauchen **keinen** Brief:

- **Piper (lokal):** läuft lokal, kein externer Anbieter.
- **Cover-Renderer v3:** deterministischer Renderer ohne Bildmodell.

Diese beiden weist der Reifegrad-Bericht ausdrücklich als „ohne Anbieterfrage"
aus; das ist eine Aussage über den Einsatz, kein Freibrief für später hinzugefügte
Systeme.

### 2.2 Brief erzeugen

```bash
python3 scripts/ki_systemregister.py --brief groq-gpt-oss-120b
```

Das erzeugt den Antwortbogen nach §1 der Abnahmedokumentation, vorformuliert mit
Anbieter, Produkt, Modell und Zweck. Die System-ID findet sich in
`data/ki_systeme.yaml` (Feld `id`). Für jeden der sechs Briefe ein Aufruf; die
Ausgabe kann direkt als Nachricht an den Anbieter verwendet werden. Die Fragen
sind bewusst konkret: Anbieterrolle, Zeitpunkt des In-Verkehr-Bringens,
maschinenlesbare Markierung nach Art. 50 Abs. 2, Modalitäten/Regionen,
Prüfbarkeit und Robustheit bei Bearbeitung, Kompression, Konvertierung und
Weitergabe.

### 2.3 Antwort einordnen und ablegen

Antworten nicht ungeprüft übernehmen: Datum, Produktversion, Quelle und
Ansprechpartner müssen zusammenpassen; eine allgemeine Produkt- oder
Forschungsseite ist **keine** Bestätigung der konkreten Konfiguration. Eine
Antwort ist ebenfalls keine Freigabe. Vertrauliche Inhalte gehören nicht ins
Repository; unter `docs/ki-vo-abschluss/` liegt dann eine redigierte Zusammenfassung
mit Datum, Herkunft und nachprüfbarem Verweis oder Hash der intern verwahrten
Originale. Der Hash belegt die Datei, nicht die Wahrheit ihres Inhalts.

### 2.4 Register aktualisieren

In `data/ki_systeme.yaml` je betroffenem Eintrag:

```yaml
anbieterauskunft: eingetroffen      # oder "bestaetigt", wenn der Stand belegt ist
mitteilung_am: "2026-12-20"
nachweis:
  datei: docs/ki-vo-abschluss/anbieter-groq.md
  sha256: "<sha256sum der abgelegten Datei>"
```

Danach prüfen:

```bash
python3 scripts/ki_systemregister.py --gate
```

Das Gate verlangt bei einer als „eingetroffen" oder „bestätigt" geführten
Auskunft tatsächlich Datum und Datei mit Hash. „Unbekannt" bleibt erlaubt und
wird ehrlich als offen gemeldet — es ist keine Schande, sondern der korrekte
Zustand, solange die Antwort fehlt.

## 3. Bildherkunft dokumentieren (§2)

Die Covers sind deterministisch gerendert und bereits maschinenlesbar markiert;
die Gates `ki_bild_markierung.py --gate` und `ki_cover_provenienz.py --gate` prüfen
das. Für das Abschlussdokument genügt eine redigierte Zusammenfassung in
`docs/ki-vo-abschluss/bilder.md`:

- welche Covers als `algorithmicMedia` deklariert sind und woran das belegt ist
  (Pixelgleichheit zum frischen Render, XMP/IPTC in der Datei),
- der Prüflauf vom 13.11.2026 (132 von 132 pixelidentisch) und die
  wiederkehrende Wache,
- offene Fälle (z. B. Bilder ohne Beleg, externe Assets) ausdrücklich als offen.

Nicht behaupten: dass ein fehlendes Wasserzeichen menschliche Herkunft beweist,
oder dass `deepfake: false` eine geprüfte Aussage ist.

## 4. Registerentscheidungen für `menschlich`-Einträge (§3)

Die Wache behandelt jeden `menschlich`-Eintrag als ungeklärt, bis eine
belegte Einzelfallentscheidung vorliegt. Das ist kein technischer Defekt, sondern
die Schutzregel: Ein Häkchen ist kein Nachweis menschlicher Prüfung. Wer
nachträglich eine andere Einstufung für richtig hält, korrigiert Register **und**
Wachzustand bewusst gemeinsam und lässt die Änderung reviewen — nicht durch
Löschen der Zeile. Die konkreten Einträge stehen in `data/ki_kennzeichnung.yaml`;
der historische Stand von 23.11.2026 ist in den dort genannten Dokumenten
niedergelegt.

## 5. Deploy abwarten (§5.1, Schritt 3)

Nach den inhaltlichen Korrekturen muss ein **gesamter** Deploy-Lauf auf `main`
gelingen: Build- und Pages-Job im selben Workflow-Versuch, finale Cover- und
Provenienz-Gates vor dem offiziellen Pages-Artefakt. Ein grüner lokaler Build
oder allein `gh-pages` genügt nicht. Notieren Sie für später:

- `run_id` und `deployment_id` des Laufs,
- `head_sha` (Ausgangsrevision; **kein** Hash des ausgelieferten Artefakts —
  Heilungen im Lauf können das Artefakt verändern).

## 6. Live-Abnahme (§4)

### 6.1 Automatisierter Teil

```bash
python3 scripts/ki_live_abnahme.py \
  --basis https://franksfinanzcheck.de \
  --artikel posts/2026-08-14-internet-dsl-wechseln-…/ \
  --ausgabe docs/ki-vo-abschluss/live.md
```

`--artikel` ist ein Pfad oder eine URL einer bekannten KI-Textseite; optional
`--audio <url>` für eine ausgelieferte Tondatei, `--feed` für einen
Abweichungstest. Der Lauf misst ausschließlich die **live ausgelieferte**
Fassung (Meta-Tags, JSON-LD, Feed, `llms.txt`, Audiometadaten) und protokolliert
jede Prüfung als `erfuellt`, `offen`, `nicht_pruefbar` oder `fehler`. Exit 0 =
keine offenen Befunde, 1 = Befund, 2 = Mess- oder Werkzeugfehler. `--json`
liefert dieselbe Fassung für maschinenlesbare Auswertung.

### 6.2 Der Teil, den kein Skript ersetzt

Diese Prüfungen bleiben Handarbeit und müssen im Dokument mit Zeit, URL und
Ergebnis erscheinen — ein fehlender Status ist **keine** bestandene Prüfung:

- Screenreader-Wanderung und Bedienung mit und ohne JavaScript,
- helles und dunkles Thema, Kontrast ≥ 4.5:1,
- Feed: `rel="describedby"` auf Kanal- und Item-Ebene, `ffki:ai-generated`,
  `ffki:ai-generated-scope`, `media:credit` am richtigen Medium; jedes Item muss
  eindeutig zu seinem eigenen Link gehören,
- Tondatei mit einem **fremden** Metadaten-Leser öffnen
  (`ffprobe -show_entries format_tags` oder `mutagen`) und prüfen, ob
  `DigitalSourceType`, `AISystemUsed`, `Provenance` vorhanden sind; die
  Audiodaten müssen vor und nach der Markierung byteweise gleich bleiben,
- Pinterest: Test-Pin auf der Plattform selbst prüfen (Ziel-URL, Beschreibung,
  Hinweise, Bild); API-Tests prüfen nur den ausgehenden Payload,
- Assistent nur, wenn `site.Params.kiAssistentEndpoint` gesetzt ist; sonst ist die
  richtige Abnahme, dass keine Schaltfläche existiert.

## 7. Laufprotokoll-Snapshot (§5.1)

```bash
python3 scripts/ki_angebotsprotokoll.py --snapshot \
  docs/ki-vo-abschluss/laufprotokoll-<fenster>.jsonl
```

Der Befehl kopiert nur bei sauberem Gate-Stand (keine doppelten Einträge,
keine unbekannten Anbieter, keine Nicht-UTC-Zeitstempel) und weigert sich,
eine bestehende Zieldatei zu überschreiben. Die Datei enthält ausschließlich
SHA-256-Werte und Längen — keine Inhalte. Sie belegt, welcher Gliedpunkt der
Fallback-Kette geliefert hat; sie ist **kein** Anbieternachweis und darf im
Manifest nicht so geführt werden.

## 8. Belegmanifest anlegen (§5.2)

`docs/ki-vo-abschluss/abschluss.json` entsteht **erst nach** den tatsächlichen
Prüfungen. Das Muster in §5.2 der Abnahmedokumentation ist Gerüst, kein Beleg:
alle Platzhalter ersetzen, alle eingesetzten Systeme vollständig ergänzen,
jede referenzierte Datei mit ihrem SHA-256 eintragen. Die UTC-Zeitpunkte müssen
in der Reihenfolge **Deploy-Ende → Live-Abnahme → Betreiberfreigabe** liegen.

```bash
sha256sum docs/ki-vo-abschluss/anbieter.md
sha256sum docs/ki-vo-abschluss/bilder.md
sha256sum docs/ki-vo-abschluss/register.md
sha256sum docs/ki-vo-abschluss/live.md
```

Der Bündel-Hash (ohne `betreiberfreigabe`) wird erst nach dem Ausfüllen aller
anderen Felder berechnet:

```bash
python3 - <<'PY'
import json
from pathlib import Path
from scripts.ki_frist_freigabe import buendel_sha256
beleg = json.loads(Path('docs/ki-vo-abschluss/abschluss.json').read_text(encoding='utf-8'))
print(buendel_sha256(beleg))
PY
```

## 9. Gegencheck

```bash
python3 scripts/ki_manifest_pruefung.py --manifest docs/ki-vo-abschluss/abschluss.json
```

Der Lauf prüft Pflichtfelder, Rollen, die 900.000-Byte-Grenze je Datei, die
SHA-256-Werte, die UTC-Form und die Reihenfolge der Zeitstempel sowie die Bindung
von `buendel_sha256` und GitHub-Login. Ein grüner Lauf heißt „das Manifest ist
konsistent" — nicht „die Freigabe ist erteilt" und nicht „die Unterlagen sind
wahr".

## 10. Ausdrückliche Freigabe (§5.2)

Die Vorlage liegt unter `docs/ki-vo-abschluss/FREIGABE-VORLAGE.md` und ist
bewusst **nicht** `freigabe.md`, damit die Unterzeichnung nicht übersprungen
wird. Vorgehen:

1. Vorlage lesen; Abschnitt 2 („Was hier bewusst nicht behauptet wird") ist die
   Leitplanke für die Formulierung.
2. Zum Zeitpunkt der Entscheidung kopieren und als `freigabe.md` ablegen.
3. Die leeren Felder ausfüllen: Bündel-SHA-256, GitHub-Konto `frank-hartung`,
   UTC-Zeitpunkt — identisch mit dem Manifest.
4. Unterschrift bzw. ausdrückliche schriftliche Erklärung hinzufügen.
5. Hash eintragen: `sha256sum docs/ki-vo-abschluss/freigabe.md`, danach
   `betreiberfreigabe.nachweis` im Manifest setzen.
6. Beide Prüfungen erneut laufen lassen (Schritt 9 und
   `python3 scripts/ki_frist_freigabe.py --check`).

Die Unterschrift ist persönlich. Ein Agent kann sie nicht ersetzen, einen
Bündel-Hash nicht „glaubwürdig schätzen" und auch keinen Zeitpunkt vorab
ausfüllen. Eine Vorlage darf die Freigabe nicht schon durch den Wortlaut
behaupten.

## 11. Integration und Deploy-Abgleich

Manifest und redigierte Nachweise nach `main` integrieren (der Ordner
`docs/ki-vo-abschluss/` ist im Deploy-Gate als Dokumentation ausgenommen). Danach
wieder abwarten: Sind seit dem abgenommenen Deploy Site-/KI-Pfade geändert worden
oder läuft noch ein regulärer oder Notfall-Deploy, ist die abgenommene Fassung
verdrängt — dann erneut deployen, live abnehmen und Manifest sowie Freigabe
aktualisieren. Ein neueres Pages-Deployment verdrängt die abgenommene Fassung
unabhängig vom Ref; bei unklarem Vergleich bleibt die Frist offen.

## 12. Fristen-Workflow starten (§5.3)

Erst nach Schritt 11 startet der freigebende Repository-Inhaber
`frank-hartung` in GitHub Actions den Workflow **„Fristen-Check (Recht)"** auf
`main` — ohne `nur_scan`, mit der Eingabe
`erledigt=ki-vo-kennzeichnung-bestand`. Die Beschränkung auf das Inhaberkonto
ist eine technische Betriebsvorgabe, keine Identitätsprüfung des Unternehmens
und keine Rechtsberatung.

Der Lauf prüft Belege und Identität, speichert zunächst nur eine Vormerkung; ein
separater Testjob muss im selben Workflow-Versuch einschließlich seines
Testschritts grün sein. Erst danach prüft der KI-Freigabejob erneut Dokumente,
Deploy, wartende Deploys und Register, pusht den Erledigt-State und liest State
und Belege von `main` zurück. Ein einzelner `erledigt_am`-Wert ist kein
Abschluss; bricht der Lauf zwischen Push und Readback ab, gilt der Wert bis zum
Readback als unbestätigt. Ein abgebrochener Lauf wird neu gestartet — ein bloßer
Wiederanlauf nur fehlgeschlagener Jobs kann an der Bindung an die
`run_attempt`-Nummer scheitern.

## Was Sie nicht tun sollten

- Keine Secrets, personenbezogenen Rohdaten oder vertraulichen Anbieterantworten
  ins Repository schreiben (§5.1).
- Keine Anbieterantwort oder Freigabe „nachreichen", wenn der Gate-Stand nicht
  sauber ist; ein Beleg-Snapshot ist nur bei sauberem Stand zulässig.
- Kein `freigabe.md` vor Schritt 10 anlegen und keinen Hash erfinden.
- Nicht `#1028` manuell schließen oder den Workflow als bloße Formalie starten:
  Der Workflow verweigert den Lauf, solange Belege fehlen.
- Ein Notfall-Deploy über `notfall-deploy.yml` bleibt ein Ausnahmeweg **ohne**
  diese KI-Gates; danach Provenienz und Kanäle gesondert prüfen.

## Wo es hakt

| Symptom | Bedeutung | Erster Handgriff |
|---|---|---|
| `ki_pflege.py` Exit 1 | Befund im Register oder Protokoll | Befundzeile lesen, dann `ki_systemregister.py --status` |
| `ki_systemregister.py --gate` Exit 1 | Anbieter im Code ohne Zeile oder umgekehrt | Zeile nachziehen, nicht löschen |
| `ki_live_abnahme.py` Exit 2 | Messung nicht möglich | Basis-URL/Netz prüfen; nicht als „grün" verbuchen |
| `--snapshot` bricht ab | Protokoll nicht sauber oder Ziel existiert | Befund beheben, Ziel umbenennen |
| `ki_manifest_pruefung.py` Exit 1 | Manifest inkonsistent | Hash/Zeitstempel/Größe prüfen |
| `ki_abschluss_roestung.py` Exit 1 | Mindestens eine Voraussetzung offen | Zeile „nächster Schritt" ausführen |

Wenn ein Schritt nicht durchgeht: offen lassen und im Bericht benennen. Ein
fehlender Nachweis ist kein Grund, ihn zu schließen — die Frist bleibt sichtbar,
bis die Unterlage wirklich vorliegt.
