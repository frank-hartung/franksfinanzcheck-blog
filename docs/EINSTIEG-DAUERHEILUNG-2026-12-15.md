# Einsteiger-Einstieg – Dauerheilung & Highend-Ausbau (15.12.2026)

**Vorgang:** EINSTIEG-DAUERHEILUNG · **Branch:** `arena/5791a4e7-franksfinanzcheck-blog`
**Auftrag:** „Einsteigerfreundlichen Blog-Einstieg ergänzen – bitte dauerhaft
auf Highend-Level einer Profi-Agentur beheben."

## 1. Was war kaputt (und warum es nicht „nur ein Bug" war)

Die Layout-Automatisierung meldete (#1573, 15.12.2026, 03:24 UTC):
„⛔ Layout-Automatisierung: der Bau ist gescheitert –
`ERROR Startauswahl: Ratgeber /posts/2026-08-17-privathaftpflicht-… fehlt`".

Ursachenkette:

1. Die Kadenz-Automation (`ki-autopilot-rueckhalt`, 15.12.2026 01:42 UTC)
   hielt den Privathaftpflicht-Artikel wegen überfälliger Fachprüfung
   (E09/E10) auf `draft: true` zurück – korrektes Verhalten, YMYL-Bestand.
2. Die Startauswahl der Startseite (`content/_index.md` → `startauswahl`)
   ist eine **redaktionell kuratierte Liste** und verweist auf solche
   Artikel. Das alte Template reagierte mit
   `errorf "Startauswahl: Ratgeber %s fehlt"`.
3. Ein `errorf` reißt den **gesamten Hugo-Bau** um. Damit konnte kein
   einziges Update deployen – der Einsteiger-Einstieg, die Artikel, alles
   stand still, obwohl seine Quellen intakt waren.

Die Strukturschwäche: **redaktionelle Verweise harten gegen die
Auslieferung gekoppelt.** Bestands-Rückhalt ist in diesem Betrieb Routine
(Kadenz, Faktenfrische, YMYL-Sperren) – jedes Mal würde der Bau sterben.
Genau das ist der Unterschied zwischen „repariert" und „dauerhaft geheilt".

## 2. Die Dauerheilung: zwei Ebenen (Muster des Draft-Link-Heilers, #129)

### Ebene 1 – Rendering, verlustfrei (`layouts/_partials/home_info.html`)

- Jeder `startauswahl`-Eintrag wird gegen den Build aufgelöst
  (`site.GetPage`, öffentlich = nicht Draft + `RelPermalink`, dieselbe
  Idiomatik wie `saison-kontext.html`).
- Fehlt ein Ziel, wird die Karte **aus dem Live-Bestand ersetzt**
  (neuester öffentlicher Ratgeber außerhalb der Auswahl, Teaser aus der
  Description) und `warnf` nennt die Fundstelle im Bau-Log.
- Der kuratierte Eintrag bleibt in `content/_index.md` vorgemerkt – die
  Karte kehrt automatisch zurück, sobald der Artikel wieder öffentlich
  ist. Kein Linkverlust bei Kadenz-Hin-und-Her (dieselbe Entscheidung wie
  beim Draft-Link-Heiler 31.08.2026, nur auf Frontmatter-Ebene).
- `errorf` bleibt als echter Notnagel: weniger Karten als versprochen,
  weil der Live-Bestand selbst nicht hergibt.

**Gegenbeweis geführt:** Referenzartikel probehaft auf `draft: true`
gesetzt → Bau bleibt grün, `warnf` meldet exakt die Fundstelle, Karte 4
wird ersetzt. Zurückgesetzt → redaktionelle Karte kehrt zurück.

### Ebene 2 – Meldung (`scripts/tests/test_startauswahl.py`, 11 Fälle)

- Quellstand: jeder `startauswahl`-Eintrag zeigt auf eine öffentlich
  buildbare Seite (Auflösung über `post_utils.build_state`, dieselbe
  Hugo-Semantik wie der Draft-Link-Heiler). Bei Rückhalt: rot mit
  Handlungsaufforderung – die Wache schreit, der Bau bleibt grün.
- Rendering-Vertrag: Ersatz-Meldung + Ersatz-Pool vorhanden, der alte
  harte `errorf` darf nicht zurück, der Notnagel muss bleiben.
- Oberflächen-Verträge: Blog-Leiste, Footer-Link, /start/-Versprechen,
  llms.txt-Eintrag + Generator-Driftfreiheit.
- Läuft ohne Wiring in der Suite `publication-reliability-tests`
  (`python3 -m unittest discover -s scripts/tests`).

## 3. Ergänzt: der Einsteiger-Einstieg an allen Einstiegen

| Ort | Was | Datei |
|---|---|---|
| Blog-Übersicht `/posts/` | **Neu:** kompakte Leiste „Neu hier?" VOR der Beitragsflut → `/start/` (ein Satz, ein Link, erste Karte bleibt sichtbar) | `layouts/_default/list.html`, `.ff-einstieg-hinweis` |
| Startseite | Bestehende Einstiegskarte (3 Schritte) bleibt; Startauswahl jetzt ausfallsicher | `layouts/_partials/home_info.html` |
| Footer | „Einfacher Einstieg" → `/start/` (bestehend, jetzt vertraglich gesichert) | `layouts/_partials/footer.html` |
| llms.txt | **Neu:** „Einfacher Einstieg (Neu hier, ohne Vorwissen)" in „Weitere Einstiege" – im Generator, damit die Datei es nie wieder verliert | `scripts/generate_llms_txt.py` |
| `/start/` | Bestehende Schritt-für-Schritt-Anleitung; Versprüche (KI-Kennzeichnung, Disclaimer) jetzt source-seitig vertraglich | `content/start/index.md` |

## 4. Highend-Design-Layer (`assets/css/extended/zzzzz-einstieg.css`)

Die erste Fassung verstieß leise gegen das eigene Design-System. Jetzt gilt
(Stil: „gemessen, nicht geraten"):

- **Radius-Skala** (DESIGN.md §4): 20/14 px → `--ff-radius-lg` (16),
  `--ff-radius-md` (12), `--ff-radius-pill`.
- **Kontraste gemessen** (Kommentare in der CSS-Datei, WCAG-Formel):
  Ink 11,4:1 · Muted 5,7:1 · Eyebrow 7,3:1 · CTA 8,2:1 (hell) ·
  Ink 12,6:1 · Muted 8,7:1 · CTA-Text 9,0:1 (dunkel). Soll ≥ 4,5:1.
- **Fokus** erbt den Haus-Ring (3 px Signalgelb bzw. `--ff-accent-2`
  dunkel) – lokale `outline`-Regeln (`#d28a00`) waren überschreibender
  Ballast und sind entfernt.
- **Motion** nach der Haus-Skala (DESIGN.md §6.1): CTA-Hover „Takt"
  0,18 s + Druck-Feedback (`:active`, Bewegungs-Wache B5) +
  `prefers-reduced-motion: reduce` → Bewegung aus. Geprüft:
  `bewegungs_wache.py` 0 Befunde.
- **Farblogik** (PRODUCT.md): Die Seite hat genau **eine** gelbe
  Aktionszone (Hero „Fixkosten-Check starten"). Die Orientierungs-CTA des
  Einsteiger-Kastens bleibt smaragd – Hierarchie statt Farbrausch,
  kommentiert im CSS-Kopf.
- `text-wrap: balance` auf der H2 (Haus-Stufe), `!important` nur am
  Link-Farbschlag wie `.ff-btn` (Muster aus zzz-agency-polish.css).
- Registriert in **DESIGN.md §5** (Komponenten-Tabelle) mit Klassen,
  Regeln und Vertrags-Dateien.

## 5. Inhaltskorrektur (redaktionell)

`content/_index.md` Startauswahl: Der zurückgehaltene Privathaftpflicht-
Verweis wurde ersetzt durch den öffentlichen
„Wohngebäudeversicherung-Vergleich" (gleiche Themenwelt „Versicherungen",
gleiche Karten-Logik) mit redaktionellem Teaser. Zusätzlich trägt der
Frontmatter-Block jetzt den Vertrags-Kommentar (was ein Eintrag darf, was
passiert, wenn das Ziel zurückgehalten wird).

## 6. Verifikation (alles grün, Stand 15.12.2026)

| Prüfung | Ergebnis |
|---|---|
| `hugo --destination public` | ✅ ohne Warnung/Fehler (vorher: Exit 1) |
| Gegenprobe Ersatz-Pfad | ✅ warnf + ersetzte Karte, Bau grün |
| `frontmatter_wache` | ✅ 201 Dateien, 0 Befunde |
| `h1_wache` (Quelle + Build) | ✅ genau eine H1 |
| `index_hygiene_gate` | ✅ Crawl-Fläche sauber |
| `linktext_wache --public` | ✅ |
| `seo_cockpit --strict` | ✅ P1/P2/P3 = 0 |
| `a11y_audit` | ✅ 0 Probleme, 0 Kontrast-Fehler |
| `casing_guard` / `markdown_struktur_wache` / `metadaten_wache` | ✅ 0 Befunde |
| `bewegungs_wache` | ✅ Skala überall eingehalten |
| `design_variant_gate --produktionswache` | ✅ BESTANDEN |
| `dom_audit --base public` | ✅ Budget eingehalten |
| `generate_llms_txt.py --check` | ✅ driftfrei |
| Unittests (Startauswahl, Bewegung, Frontmatter, Layout-AI, H1, A11y, Themenwelten, Saisonale-Startseite u. a.) | ✅ 212 + 264 Tests grün |
| `unittest discover -s scripts/tests` (CI-Gesamtlauf) | ✅ Exit 0 |
| E2E `home.spec.mjs` + `navigation.spec.mjs` | ✅ 11/11 (inkl. neuer Vertrag „Blog-Übersicht führt Einsteiger zum einfachen Einstieg") |
| E2E `a11y-axe.spec.mjs` + `mobile.spec.mjs` | ✅ 72/72 (axe auf /start/, Tap-Ziele, kein Overflow) |
| `e2e/design-metrics.mjs` (Hell + Dunkel) | ✅ Fokusring 3 px Signalgelb; Kontraste grün; gemessene aaVerstoss-Reste stammen aus dem Saison-Hero (Altbestand, nicht in diesem Vorgang) |

## 7. Was bewusst NICHT passiert ist

- **Kein Hauptmenü-Eintrag:** Die Navigation führt 10 Einträge; Footer,
  Startseite und Blog-Leiste erschließen den Einstieg, ohne die
  mobile Navigation zu belasten (Evolution statt Revolution, PRODUCT.md).
- **Keine automatische Umschreibung von `content/_index.md`:** Ein Heiler,
  der kuratierte Listen selbst umschreibt, nimmt der Redaktion die
  Entscheidung. Die Karte kehrt von selbst zurück; die Wache meldet.
- **Keine neuen Abhängigkeiten, keine Workflow-, keine sicherheitsrelevanten
  Dateien.**

## 8. Vertrags-Dateien (Wahrheitsorte)

- `scripts/tests/test_startauswahl.py` – Quell- und Oberflächen-Vertrag
- `e2e/navigation.spec.mjs` („Blog-Übersicht führt Einsteiger…") ·
  `e2e/home.spec.mjs` (Startseiten-Einstieg + /start/-Versprechen)
- `layouts/_partials/home_info.html` (Rendering-Ersatz, kommentiert)
- `assets/css/extended/zzzzz-einstieg.css` (Design-Audit je Regel)
- `DESIGN.md` §5 · `PRODUCT.md` (Farblogik)
