# Agentur-Entscheidung: TAGESDEFIZIT + Gas-/Notgroschen-Holds, 14.12.2026

**Datum:** 14.12.2026 · **Session:** Arena `arena/b73da845-franksfinanzcheck-blog`
**Auftrag (wörtlich):** „Bitte eine Entscheidung treffen als Profi-Agentur auf
Higend-Level und sämtliche Fehler dauerhaft beheben."
**Betroffene Kanäle:** `publication-delivery`, `kadenz-endkontrolle`
(TAGESDEFIZIT, Klasse `engine-deficit` #1279/#1536) · Entwürfe
`2026-12-02-gas-preisgarantie-…` und fünf `notgroschen-…`-Entwürfe
(`redaktionelle_pruefung.status: ausstehend`).

---

## 1. Die Entscheidung

**A. TAGESDEFIZIT ist codepflegbedingt und wird an der Ursache geheilt.**
Die frühere Einordnung „bekannter Engpass-Kanal, keine Codepflege" trifft nicht
zu: Die Publikationstage blieben aus, weil der Vorrat nicht reif wurde. Drei
Wahrheiten über dieselbe Quellen-Regel haben die Reserve-Kette wirkungslos
gemacht (Klassen-Tabelle, Deckungs-Ausnahme, fehlender Wirkungsnachweis) –
siehe Abschnitt 3. Die Reparatur ist im Code, nicht im Generator-Intervall.

**B. Die Holds werden nicht „durch Freigabe" erledigt, sondern durch die
Recherche, die der Hold verlangt.** Ein `cadence_grund: „faktenfrische: …"`
ist eine Arbeitsanweisung an die Faktenfrische, keine Fristangelegenheit.
Bisher wählte der Korpus-Lauf ihn nie (nicht fällig) und der F4-Autopilot
sortierte ihn hinter 123 Live-Befunden (30 KI-Aufrufe/Lauf) – 201
Entwurfs-Befunde verhungerten, darunter 52, die die Publikation blockierten.
Seit dieser Session gilt: Holds bekommen eine eigene Quote im Korpus-Lauf und
den Vorrang im Autopiloten.

**C. Es wird keine menschliche Freigabe erfunden.** Das Betriebsmodell
(`data/betriebsmodell.yaml`, Auftrag des Inhabers vom 06.12.2026) sagt wörtlich:
„Es wird KEINE menschliche Unterschrift erfunden. Automatische Entscheidungen
tragen immer den Namen „KI-Autopilot“, nie „Frank Hartung"." Die
`redaktionelle_pruefung.status: ausstehend`-Gerüste sind deshalb **kein
Defekt**, sondern der vorgesehene Zustand für Risikoklasse `standard`/`erhoeht`.
Die neue Anweisung ersetzt die ausdrückliche Freigabe für Texteingriffe **nicht**;
sie erlaubt, die maschinell regelbaren Ursachen zu heilen. Ein `status:
freigegeben` mit Prüfername würde eine Redaktionsentscheidung simulieren – das
bleibt Verbot. Die Heilung, die hier greift, ändert **keinen Fließtext**: Sie
schreibt die Belegkette aus dem Recherche-Dossier und den Faktencheck.

**D. Texteingriffe.** Wo der F4-Autopilot nach den Regeln 1–6 korrigiert, sind
es Minimal-Eingriffe (streichen, abschwächen, als Modellwert kennzeichnen) –
der Vertrag verbietet neue Zahlen, Links, Quellen und Überschriften. Eine
Klartext-Neufassung eines Artikels bleibt ein redaktioneller Akt; sie wird
durch diese Session nicht ausgeführt.

---

## 2. Befund am 14.12.2026 (gemessen, nicht abgeschrieben)

| Größe | Wert |
|---|---|
| Publikationstage ohne Ziel im Prüffenster | 07.12. (Mo) 0 · 09.12. (Mi) 1 · 11.12. (Fr) 0 |
| Reserve-Pool / Ziel | 12 Kandidaten · ready **0** / target 6 |
| `data/reserve-quarantine.json` | 12 Einträge, davon 4 mit veralteter `klasse: unheilbar` |
| Offene F4-Fachbefunde | **343** (123 live · 201 Entwurf · 19 ohne Datei) |
| Cadence-Holds mit „faktenfrische:"-Grund | **15** Entwürfe (52 Befunde) |
| `content-engine-v2`-Läufe am Mo 14.12. | **0** (letzte 12.12.) |

Die Quellen-Kandidaten im Pool (carsharing, ferienwohnung, handy-kosten,
heizperiode) tragen keinen `quellen:`-Block – die Erstrecherche wurde nie
ausgeführt. Die Recherche-Freigabe über den Quellen-Gate-Fund war nicht
abgelehnt, sondern nie angeboten.

---

## 3. Ursachen und Heilung (an der Ursache)

| # | Ursache | Heilung |
|---|---|---|
| 1 | Fund „Quellen-Gate …" traf das generische Muster `frontmatter` → `unheilbar`; die Reserve-Kette hätte ihn heilen können | `reserve_blocker_klassen`: zwei spezifische Quellen-Muster **vor** `frontmatter` |
| 2 | `quellen_failures` war eine Deckungs-Ausnahme, obwohl `faktenfrische.py` in der Kette läuft (zwei Wahrheiten) | in `REGEL_HEILER`; C15 bleibt im Schreiber |
| 3 | `faktenfrische.py` hatte keinen Wirkungsnachweis → `reserve_custody.rueckholbar()` verweigerte Quellen-Funde (C25) | `WIRKUNGS_PROBEN` mit `--selftest` (47 Fälle) |
| 4 | Quarantäne-Gedächtnis trug `klasse: unheilbar` aus einer älteren Code-Fassung | `reklassifiziere()` zieht jedes Feld vor jeder Entscheidung auf die SSOT; die vier Einträge geheilt |
| 5 | `faktenfrische --file …` erzwang nichts: Auswahl blieb an `faelligkeit()` hängen → „0 in diesem Lauf" | `arbeitsvorrat()` mit Erzwingung im Einzelpfad (Ein-Pflaster, nie Korpus) |
| 6 | SSOT `quellenbasis_vorhanden` erkannte eine YAML-Sequenz auf Schlüssel-Ebene nicht (kfz-Live-Artikel falsch-negativ) | beide Sequenzformen gelten; `quellen: []`/`null`/nackt bleiben erfunden-frei |
| 7 | Holds: Korpus-Lauf ignoriert sie, Autopilot sortiert sie hinter Live | Hold-Quote (5) im Korpus-Lauf + `holds_zuerst` im Autopilot (SSOT `betriebsmodell.yaml`) |

---

## 4. Was aussteht (ehrlich)

1. **Die Heilung läuft in CI, nicht im Sandbox.** Sie braucht die
   KI-Transportwege (`GROQ_API_KEY`/`GEMINI_API_KEY`) und die Fundstellen der
   Kanalmatrix. Der Sandbox fehlen Schlüssel und Netz; lokal ist der
   KI-Autopilot (Trockenlauf) 0 von 343 Befunden schließbar. Die Korrektur
   der Auswahl- und Klassen-Regeln ist lokal bewiesen (Tests), die
   tatsächliche Befund-Auflösung erst nach dem Lauf auf `main`.
2. **Zeitplan-Stille am 14.12.** `content-engine-v2` (Cron `10 6/10 14/40 17
   * * 1,3,5`) hatte am Montag 14.12. drei Slots, von denen **keiner** lief;
   `content-reserve`, `faktenfrische`, `kadenz-endkontrolle` und
   `publication-delivery` liefen am 14.12. ebenfalls nicht. Die Löcher des
   Prüffensters sind Altbefund und laut #1536 nicht nachholbar. Die Ursache
   der Schedule-Stille ist GitHub-seitig (kein Workflow-Defekt:
   `state: active`, Cron valide) und wird als solche getrennt verortet; der
   Blog ist durch die Hold-Rettung künftig weniger abhängig von einem
   einzelnen Slot.
3. **Hochrisiko (`risikoklasse: hoch`).** Die drei roten Einträge des
   Redaktions-Gates (`2026-09-17-…`, `2026-09-21-…`, `2026-10-15-…`,
   E09/E10) sind YMYL-Artikel mit **menschlichem** Siegel – das bleibt
   Ausnahme und ist nicht Agentur-Aufgabe. Die sechs Gas-/Notgroschen-Entwürfe
   sind `standard`/`erhoeht` und benötigen kein menschliches Siegel.

---

## 5. Beweis

* `reserve_healer_coverage`: 17 Regeln · 11 gedeckt · 6 begründete Ausnahmen · **0 Lücken** · 7 grüne Wirkungsproben.
* `reserve_custody.rueckholbar(Quellen-Fund)` → `True`, Beweis `faktenfrische.py`.
* `publish_gate.quellenbasis_vorhanden`: kfz-Artikel jetzt `True`; repo-weit 123 Artikel mit `quellen:`-Schlüssel, **0** falsch-negativ.
* Teststand: `test_publish_gate_quellen` 12 · `test_faktenfrische_reserve_erzwingung` 11 · `test_reserve_quarantine_reklassifizierung` 6 · `test_ki_autopilot` 31 · Residuat 440/440.

---

## 6. Nachtrag 15.12.2026: Der YMYL-Hold als EIGENER Zustand

**Vorfall (eigener Vorgang, nicht Teil von Abschnitt 1–5).** Der
YMYL-Rückhalt (`hochrisiko_rueckhalt.py`) setzte am 15.12.2026 01:42Z drei
kuratierte Artikel auf `draft: true` mit
`cadence_grund: „ki-autopilot-rueckhalt …"`. Das ist ein **bewusster Zustand**
mit benanntem Pfad zurück (`editorial_review_gate --seal`), kein Entwurf.

Zwei Register lasen ihn dennoch als „Entwurf":

| Register | Befund | Folge |
|---|---|---|
| `rollen_katalog.py` | R3 „Entwurf im Katalog" | `--selftest` Exit 2 · `uebernehmen()` verweigerte die Kannibalisierungs-Map |
| `pillar_wiedervorlage.py` | W11 „Entwurf verlinkt" | tägliches `blog-health-daily` rot · `test_versicherungs_cluster_verlinkung` rot |

**Verortung:** `origin/main` (`5effe01`) identisch rot → **vorbestehend**, keine
Rückwirkung des Startauswahl-Fixes. 37 Tests → 4 Fail + 1 Error, alle aus
dieser einen Ursache. Der Bestand war korrekt; die Lesart der Wachen nicht.

**Entscheidung.** Ein dokumentierter Hold ist ein eigener Zustand und wird
als solcher geführt – nicht als Entwurf, nicht als Fehler. Heilung an der
Ursache:

1. `park_state` wird SSOT: `YMYL_HOLD_MARKER`, `ist_hold()`, `ist_ymyl_hold()`,
   `--selftest` (6 Zustände eindeutig). `hochrisiko_rueckhalt.GRUND_PREFIX`
   ist derselbe Marker (kein zweiter, abstempelnder String mehr).
2. `rollen_katalog` R3 und `pillar_wiedervorlage` R2/W11 greifen nur für
   `draft: true` **ohne** Hold; das Urteil zählt `gehalten`.
3. `render-link.html` behält die Grabschicht: Hold → Klartext, keine tote
   Adresse; der Link lebt nach Aufhebung der Sperre von selbst.
4. Beweis: `test_park_state_hold` 13 (inkl. Template-Vertrag), Hold-Fälle in
   drei Testdateien, `park_state` in `governance_contract.GUARDS` (C6).

**Grenze.** Die dreien Hold-Artikel werden dadurch **nicht** live: Sie bleiben
`draft: true`, bis die Fachprüfung (`editorial_review_gate --seal`) sie
freigibt. Die Heilung ändert keinen Fließtext und hebt keine Sperre auf –
sie räumt nur die Falschmeldung weg, die den Bestand rot machte.
