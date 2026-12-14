# 📐 Layout-Automatisierung – Wächter, Budgets und Reparatur (Issue #338 / #900)

**Stand:** 2026-10-30 · **Basis:** `scripts/dom_audit.py`-Vermessung des
minifizierten Produktionsbaus (`hugo --minify`) · **Anlass:** Issue
„⚠ Layout-Automatisierung: Probleme gefunden" (#338, dauerhaft behoben #900)

**Dauerhafte Behebung (#900, Highend-Profi-Agentur-Standard):**

Die Reparatur vom 29.10.2026 (PR #937) war eine Teilmenge: Sie räumte
`open()`-Leichen und beschrieb Zustände, die die Automatisierung noch nicht
konnte. Die Meldung #900 blieb danach offen – zu Recht. Am 30.10.2026 sind
die vier Ursachen geheilt, jede mit Test und Zahl:

| # | Ursache (belegt am Lauf 40336062251 / am echten Bau) | Heilung | Wächter |
|---|---|---|---|
| 1 | **Grün ohne Messung:** `layout_audit.py` prüfte nur, ob `public/` existiert. Ein leerer oder abgebrochener Bau ergab „0 Links kaputt, alle OK" und Exit 0. | `pruefe_baubasis()`: fehlendes Verzeichnis, fehlende Startseite, < 20 Seiten oder 0 Artikel sind **kritisch** (Exit 1) – mit Klartext, Zahlen und Report. | `test_layout_audit_bau_basis.py` (6 Fälle, inkl. „Teilbau vom 26.10.") |
| 2 | **Fehldiagnose im Browser-Audit:** Ohne Bau lud er die 404-Seite und meldete „kein `<title>`, kein `<h1>`, console 404" als **Layout-Befunde**. | Vorprüfung vor dem Start: kein messbarer Bau = **Werkzeugfehler Exit 3** (fail-closed), nicht Befund (1) und nicht weiche Überspringung (2). | `BrowserVorpruefungTests` (führt das Skript wirklich aus) |
| 3 | **Fehlalarm Alt-Texte:** `hugo --minify` schreibt `alt=""` als bloßes `alt`. Die Regex suchte `alt=` und meldete **77 dekorative Kartenbilder** als „Bild ohne alt-Attribut" – jede Woche. | Attribut-Scanner `tag_attributes()`: fehlend ≠ leer. `alt` + `aria-hidden`/`role=presentation` ist ein *leerer, dekorativer* Alt-Text. Echter Befund bleibt echt. | `test_tag_attributes_*`, `test_minifiziertes_leeres_alt_*` |
| 4 | **Alarm ohne Schließpfad:** Geheilt wird über einen PR; der PR-Lauf pflegt keine Issues, der Wochenlauf kam erst Montag. #900 stand deshalb über den Merge von PR #937 hinaus offen (Regel #272). | `push` auf `main` mit **identischer Pfadliste** wie der PR-Trigger: der Merge prüft den ausgelieferten Stand und schließt die Meldung. Auto-Heilung läuft bei `push` **nicht** (kein Selbst-Anstoßen, kein Schreiben). | `AlarmLebenszyklusTest` (5 Verträge, inkl. Gleichheit beider Pfadlisten) |

Zusätzlich in derselben Runde:
- Alle verbliebenen `open()`-Zugriffe in `layout_audit.py` (Covers, Frontmatter,
  Auto-Fix) laufen jetzt im `with`-Kontext – die Zusage aus PR #937 gilt
  damit wirklich für die ganze Datei, nicht nur für die ersten Aufrufe.
- Der Browser-Audit nimmt einen **freien Port** (Standard 0) statt fest 8099;
  eine Portkollision war früher ein Werkzeugfehler mitten im Lauf.
- Die Automatisierung prüft sich selbst: `test_workflow_yaml.py` (YAML,
  JS-Syntax, Duplicate-Keys, Backslash-Faltung), `test_dom_audit.py`
  (Parser-Vertrag, Budget, Chunker, Alt-Texte, hreflang),
  `layout_browser_check.js --selftest` (Severity-Vertrag),
  `test_layout_ai_bauausfall.py` (Wahrheitstabelle des Schluss-Schritts,
  Alarm-Lebenszyklus).
- Keine zweite Zahlenkopie: Budgets kommen ausschließlich aus
  `.cache/layout/dom-audit.json`, nicht mehr als duplizierter Wert.
- Issue-Pflege dedupliziert über Marker **und** festen Titel: kein
  Dauer-Issue mehr (Regel #272).

Diese Datei ist das Runbook zur Layout-Wache: was sie prüft, warum die Grenzen
so liegen, wie man sie ändert – und was am 21.09.2026 repariert wurde, damit
derselbe Fehlalarm nicht wiederkommt.

---

## 1. Zwei Ebenen, ein Budget

| Ebene | Werkzeug | Umfang | Läuft |
|---|---|---|---|
| **Statisch** (kein Browser, ohne Netz) | `scripts/dom_audit.py` | **jede** gebaute Seite | in `layout_audit.py` und damit in jedem Layout-AI-Lauf |
| **Browser** (Chrome headless) | `scripts/layout_browser_check.js` | Startseite + 3 neueste Artikel + die statisch schwersten Seiten, je Desktop & Mobile | im Layout-AI-Workflow (weich: fehlt Chrome, wird übersprungen) |

**Exit-Codes des Browser-Audits (seit #900, 30.10.2026):** `0` grün
(ggf. mit Frühwarnungen) · `1` harte Befunde · `2` **weich übersprungen**
(kein Chrome/kein puppeteer-core – das statische Budget hat trotzdem jede
Seite vermessen) · `3` **Werkzeugfehler** (kein messbarer Bau, Server nicht
startbar) und damit fail-closed. Vorher teilten sich „kein Chrome" und „leerer
Bau" den Code 2: Der Lauf war grün, obwohl nichts gemessen wurde.

`layout_audit.py` prüft intern: interne Links, Cover-Varianten, Alt-Texte,
Schema/og/Meta/H1, **hreflang-Hygiene** (siehe § 3.1), DOM-Budget und
Chunker-Vertrag. Es vereint beides im Report `LAYOUT-REPORT.md` (gitignored,
Lauf-Artefakt) und legt die Maschinenzahlen unter
`.cache/layout/dom-audit.json` ab. Genau diese Datei liest der Browser-Audit:
er vergleicht seine echten Browsermesswerte mit den Parserwerten (Toleranz
2 Kinder / 2 Tiefe / 5 Elemente) und meldet **Parser-Drift** als Befund. Damit
prüft sich der Parser bei jedem Lauf selbst mit – gegen einen echten Browser.

**Budgets (eine Wahrheit: `scripts/dom_audit.py`)**

| Metrik | Frühwarnung (ausgeliefert) | Lighthouse-Grenze | Ist ausgeliefert (21.09.2026) |
|---|---|---|---|
| Kinder eines Elements | 54 | 60 | **49** (`html > head`) |
| Kinder im `<head>` | 52 | 58 | **49** |
| Tiefe | 28 | 32 | **12** |
| Elemente je Seite | 1100 | 1400 | **968** |

**Zwei Messbereiche – das war die zweite Ursache der roten Läufe:** Der
statische Audit vermisst die **ausgelieferte HTML** (jede Seite). Der Browser
sieht mehr: `static/premium/ff-premium.js` baut zur Laufzeit die
Mini-Inhaltsübersicht, Anker-Buttons und die Lese-Fortschrittsleiste, die
Lesehilfen kommen dazu – nachgemessen **968 → 1109 Elemente** auf der
schwersten Artikelseite (+141, wachsend mit der Artikel-Länge). Das ist eine
Funktion, kein Fehler. Deshalb:

* **Laufzeit-DOM** wird gegen `fruehwarnung_runtime` geprüft (Kopf/Tiefe
  unverändert 52/28, Elemente **1350**); harte Grenze bleibt overall die
  Lighthouse-Grenze 1400 – sie billigt auch Lighthouse dem Laufzeit-DOM zu.
  Ein eigener Kopf-/Tiefenwert wäre eine erfundene Zahl und steht deshalb auf
  demselben Wert wie statisch.
* **Parser-Gegenrechnung:** Die ausgelieferte HTML-Datei wird im
  **Sandbox-Iframe per `srcdoc`** geparst (`sandbox="allow-same-origin"`, also
  ein echter Browserparser ohne Skriptausführung, ohne Netz, ohne Cache) – nur
  so sieht der Browser genau das, was `dom_audit.py` sieht. Vorher verglich er
  Laufzeit gegen Parser und meldete jede legitime Erweiterung als „Drift"
  (Δ92–171) – ein Dauer-Fehlalarm, der nach einem echten Parser-Fehler aussah.
  Auch dieser Messweg musste zweimal gelernt werden: Ein Netzfilter für
  Fremd-Skripte scheiterte erst am HTTP-Cache (zweites Laden kam aus dem
  Speicher → „Erweiterungsschicht +0") und dann daran, dass die Seiten eigene
  **Inline-Skripte** mitbringen, die kein Netzfilter aufhält. Der Sandbox-Parser
  umgeht beides; die Tests `BrowserCheckVertragTests` halten den Weg fest.
  Die verbleibende, bewusste Abweichung: Im Sandbox-Iframe ist Scripting aus,
  deshalb parst der Browser `<noscript>`-Inhalte als Markup – die Toleranz
  davon (Elemente ±12) ist begründet, und `staticVsHtml` im Browser-JSON zeigt
  jeden Rohdelta, damit jede Schwelle nachmessbar bleibt. Eine Referenz, die
  nicht sagt, ob sie funktioniert hat, ist keine: Scheitert die Messung
  (Datei nicht lesbar, 0 Elemente), ist das ein **harter Befund**.
* Beide Zahlen stehen im Browser-JSON (`domMetrics`, `domMetricsHtmlOnly`,
  `erweiterungsschicht`) und in der `::notice::`-Annotation.

Frühwarnungen stehen nur im Report (Exit 0). Ein Issue und ein roter Lauf
entstehen erst an der Lighthouse-Grenze – außer man ruft mit `--strict`
(Befund auch bei Frühwarnung).

### Laufzeit-DOM: Ziel 1200 Elemente je Seite (Nachtrag zu #900, 30.10.2026)

Der Nachtrag vom 30.10.2026 hat einen zweiten, stillen Fehler derselben Klasse
gefunden: Die Frühwarnung (1350) war **keine** Grenze, sondern eine Notiz. Die
längste Artikelseite lag zur Laufzeit bei **1401** Elementen – ein Element über
der harten Lighthouse-Grenze –, und niemand wurde rot. Aufgefallen ist es erst
im Browser-Lauf, also nach dem teuren Teil der Kette.

Drei Dinge sind daraus geworden:

1. **Die Elemente sind weg, nicht das Budget erhöht.** Von den 368
   Laufzeit-Elementen der Seite kamen 288 aus einer einzigen Stelle: je
   Überschrift ein Inline-`<svg>` mit drei `<path>` (vier Knoten für ein
   Symbol). Seit #900 zeichnet CSS das Symbol als **Maske** auf `::before`,
   der Haken nach dem Kopieren ist die Klasse `.ff-copied`, der TOC-Titel ist
   ein **Textknoten** im `<a>` (zweite CSS-Grid-Spalte) und der Zieh-Griff ein
   `radial-gradient` statt `<svg>` mit sechs `<circle>`. Ergebnis auf derselben
   Seite: **1195** statt 1401 – 205 Elemente Luft bis zur harten Grenze.
2. **Es gibt eine eigene Messung dafür:** `scripts/dom_laufzeit_messung.mjs`
   baut den Laufzeit-DOM mit jsdom nach (echte DOM, dieselben lokalen Skripte,
   kein Modell, kein Netz) und prüft **jede** Seite gegen 1200. Der Lauf ist
   rot, wenn eine Seite darüber liegt, wenn der Bau fehlt oder wenn jsdom
   fehlt (fail-closed, Exit 2 – keine stille Übersprung-Meldung).
   ```bash
   node scripts/dom_laufzeit_messung.mjs --dir public --top 10
   node scripts/dom_laufzeit_messung.mjs --selftest    # ohne Bau, ohne DOM
   ```
   Der `layout-ai`-Lauf führt sie nach dem Bau aus; `LAUFZEIT_EXIT` fließt in
   den Schluss-Schritt ein (fehlender Wert = rot). `static/premium/**` steht
   deshalb in beiden Pfadlisten des Workflows – wer die Quelle ändert, sieht
   die Messung.
3. **Ein Rückfall wird sofort rot, nicht erst im Browser.** Der Vertrag steht
   zweifach: `scripts/tests/test_dom_element_vertrag.py` prüft die Quelle
   (höchstens zwei Elemente je Überschrift, kein `innerHTML` mit Symbol, kein
   Titel-`<span>`, Maske im Stylesheet) und die jsdom-„§“-Wache prüft das
   fertige DOM (Kopierknopf mit **null** Kindknoten).

> Regel: Das Budget wird nicht erhöht. Wächst der DOM an einer Stelle, wird
> dort ein Element ersetzt (CSS statt Knoten, Textknoten statt `<span>`), oder
> das Feature wird kleiner. 1200 ist das Ziel, 1400 die Wand.

**Nachtrag 14.12.2026 – der Lauf war wieder rot, geheilt ohne Budgetänderung.**
`/pillar/strom-sparen/` lag zur Laufzeit bei **1202** Elementen (Ziel 1200) –
genau an einer Stelle zu viel: `<span class="ff-pc-card__cover">` war eine
reine Hülle um `<picture>`. Die Klasse sitzt jetzt direkt auf `<picture>`
(CSS unverändert: `display: block; overflow: hidden`), ein Element weniger je
Karte – **1202 → 1169** auf dem Strom-Ratgeber (1128 → 1095 ausgeliefert),
schwerste Seite bleibt `/posts/2026-08-12-dein-haus-sicher-…/` mit 1199.
`layout_audit.py` ist wieder grün (die Element-Frühwarnung 1100 auf
`/pillar/strom-sparen/` ist mit weg). Der Rückbau ist festgehalten in
`scripts/tests/test_dom_audit.py` (`test_keine_span_huelle_um_das_karten_cover`:
Markup im Template, Klasse auf `<picture>`, Fallback bleibt ein `<span>`,
CSS-Regel trägt `display:block` und `overflow:hidden`).
`layouts/pillar/single.html` steht unter dem Integritäts-Siegel (Klasse FEST):
neu signiert mit `--heal`, Herkunft im Lock.

---

## 2. Wurzelursachen von #338 (alle fünf behoben)

| # | Ursache | Wirkung | Heilung |
|---|---|---|---|
| 1 | Audit-Sample: nur Startseite + 3 neueste Artikel | Die Tag-Übersicht `/tags/` mit **136 direkten Kindern** in *einer* Liste war nie im Blick | `dom_audit.py` vermisst **jede** Seite; `/tags/` ist jetzt nach Anfangsbuchstaben gruppiert (max. 21 Kinder je Liste) |
| 2 | Gemessen wurde `hugo --quiet` (unminifiziert) | Zahlen entsprachen nicht dem ausgelieferten Stand | Bau im Workflow + Vermessung jetzt `hugo --minify` wie in `deploy.yml` |
| 3 | Budget war unerreichbar („Head 59 > 58") | Dauer-Fehlalarm auf praktisch jeder Artikelseite | Head strukturell verkleinert (60 → 49) **und** Budget begründet (`52`/`58`) – die Zahl ist jetzt template-, nicht redaktionsabhängig |
| 4 | Alt-Text-Warnung kam aus dem Frontmatter | Der gemeldete Beitrag ist ein **Entwurf ohne Cover** – ein Bild ohne Bild hat keinen Alt-Text | Prüfung läuft am **gebauten Stand** (Artikel-Inhalt); Frontmatter nur für *veröffentlichte* Beiträge; Entwürfe erscheinen als Hinweiszeile, nicht als Warnung |
| 5 | Statischer Audit konnte kein Issue auslösen (`|| true`) und das Issue wurde nur *erstellt*, nie aktualisiert/geschlossen | Befunde verpufften; ein einmal geöffnetes Issue blieb für immer offen | Workflow wertet `STATIC_EXIT`/`BROWSER_EXIT` aus, wird bei Befunden rot, **aktualisiert** das Issue (Marker) und **schließt** es, sobald der Lauf grün ist |

---

## 3. Was am Bau geändert wurde

### 3.1 Head-DOM: 60 → 49 Kinder (Artikel-Seiten)

* **`article:tag` entfernt** (`layouts/_partials/templates/opengraph.html`).
  Bis zu **sechs** Meta-Tags pro Artikel, die nachweislich kein Konsument mehr
  auswertet: dieselben Begriffe stehen als `keywords` im Article-JSON-LD und
  sichtbar in der Tag-Navigation. Der größte Einzelposten am Budget.
* **Service-Worker ans Body-Ende**
  (`layouts/_partials/deferred_scripts.html`, eingebunden von `footer.html`).
  Die SW-Registrierung blockiert nichts und gehört nicht in den kritischen
  Pfad. (Stand 11.10.2026: Der früher dort mitgeladene Analytics-Loader und
  das Consent-Gate sind entfernt – es gibt kein Reichweiten-Tracking mehr.)
* **`apple-mobile-web-app-status-bar-style` entfernt** – der gesetzte Wert
  `default` *ist* das Plattformverhalten, das Tag änderte nichts.
* **Doppelte hreflang-Selbstreferenz entfernt** (`extend_head.html`). Das
  versiegelte `head.html` setzt über `range .AllTranslations` bereits
  `<link rel=alternate hreflang=de …>`; `extend_head.html` setzte dieselbe
  Zeile noch einmal – auf **jeder** Seite doppelt, auf 12 Paginierungsseiten
  sogar mit zwei verschiedenen Zielen (Abschnitts-Wurzel vs. Seiten-URL).
  Zwei Werte für eine Sprache sind ein Widerspruch und werden ignoriert.
  Jetzt gilt: genau **eine** Angabe je Sprache, und sie zeigt auf das
  Canonical – gesetzt wird sie nur, wenn `head.html` sie nicht schon
  (identisch) setzt. Neue Wache: `check_hreflang()` in `layout_audit.py`
  (Doppelung = kritisch, fehlende Selbstreferenz = kritisch, Pager-Abweichung
  = Warnung).
* **Zusammengeführt aus PR #344** (parallel gemergt): die beiden inline
  `<style>`-Blöcke des Heads sind EIN Block, `@font-face` liegt in
  `layouts/_partials/ff_fontfaces.html` – ein direktes Head-Kind weniger
  (dieser Commit hat `head.html` neu signiert, der Integritäts-Lock ist
  entsprechend aktualisiert).
* **Bewusst NICHT übernommen:** die in #344 vorgeschlagene Verengung der
  „Max. Kinder"-Metrik auf `<body>`-Knoten. Der Befund lautete
  `Max. Kinder 59 > 58 – Element: html > head`; die Heilung ist die
  Verkleinerung des Heads (60 → 49, siehe oben), nicht das Ausblenden des
  Messwerts. `dom_audit.py` wendet dieselbe Grenze auf JEDE Seite an – eine
  verengte Browsermetrik wäre dazu inkonsistent. Der Code hält die
  Entscheidung mit Begründung fest.
* **Geprüft und bewusst behalten:** `og:image:type` (dokumentierte Entscheidung
  aus `docs/PREMIUM-AUDIT-2026-09-11.md` § 2.10), Maße, Alt,
  Verification-Tags, Twitter-Cards, Preloads.
* Nicht angefasst: `layouts/_partials/head.html` ist im Integritäts-Lock
  **KRITISCH-versiegelt** (menschliche Signatur nötig). Die Verkleinerung
  kommt deshalb vollständig aus freien Partials.

> **Regel für neue Metas:** Der Head ist ab jetzt eine harte Budgetgröße.
> Wer ein Tag ergänzt, nimmt ein anderes weg – oder `BUDGET.head_children` in
> `scripts/dom_audit.py` wird bewusst angehoben (und der Test
> `scripts/tests/test_dom_audit.py` mit). Der Layout-Audit zählt es sonst als
> Frühwarnung.

### 3.2 Text-Teilung (DOM-Gruppen in langen Ratgebern)

`layouts/_partials/sectioned_content.html` teilte Markdown-Inhalte nur an
`<h2>` – ein langer H2-Abschnitt blieb damit bei bis zu 58 direkten Kindern.
Jetzt wird zusätzlich an **jeder `h3`** geteilt (`<h[23] id="…">`), die Gruppen
folgen der Gliederung. Die Teilung ist eine Textoperation auf dem gerenderten
Markdown; sie greift nur bei Überschriften **mit `id`** (also nur bei
Goldmark-Überschriften, nie bei Template-/Shortcode-Überschriften). Den Vertrag
prüft der Audit nach: **Chunker-Vertrag** – H2/H3 mit `id` im Artikel-Inhalt
müssen direkt im Inhaltsblock oder in einer Gruppe liegen (sonst „Container
aufgerissen" = kritisch).

### 3.3 Tag-Übersicht: 136 → max. 21 Kinder je Liste

`layouts/taxonomy.html` (neuer Site-Override, gilt für `/tags/` **und**
`/categories/`) gruppiert die Begriffe nach Anfangsbuchstaben:

* eine `<ul class="terms-tags">` **je Buchstabe** statt einer Liste mit 136 `<li>`,
* A–Z-Sprungleiste (`.terms-index`) und echte `<h2>`-Überschriften je Gruppe
  (Struktur für Screenreader, `id="term-a"`… als Anker),
* Optik unverändert: dieselben Chips, dieselbe Hochzahl (`.terms-tags` bleibt
  der Theme-Selektor), neue Zusatzstile nur in
  `assets/css/extended/zzz-taxonomie-gruppen.css`.

### 3.4 Alt-Texte: geprüft wird, was ankommt

`check_alts()` in `scripts/layout_audit.py` prüft jedes `<img>` im
**gerenderten Artikel-Inhalt**. Ein leeres `alt` ist erlaubt, wenn das Bild
ausdrücklich dekorativ ist (`aria-hidden="true"` / `role="presentation"`,
z. B. das Logo-Lockup im Header, dessen Link den Namen trägt). Gemeldet wird
außerdem, was wie ein Alt-Text aussieht, aber keiner ist („generisch"):
Dateinamen (`cover.jpg`), Kürzel (`bild`, `foto`) und Dateistämme mit
Größen-Suffix (`hero-1200`) – `is_generic_alt()` in derselben Datei.
Zusätzlich (warnend) geprüft: veröffentlichte Beiträge mit Cover, aber ohne
`cover.alt` – Entwürfe ohne Cover werden als Hinweis gezählt.

---

## 4. Verifikation (Beleg statt Behauptung)

| Beweis | Ergebnis |
|---|---|
| Parser gegen **parse5** (`scriptingEnabled: true` = Browser mit JS), alle 371 gebauten Seiten | **0 Abweichungen** bei Elementen, Tiefe, max. Kindern, Head-Kindern |
| `python3 scripts/dom_audit.py --selftest` | 8 eingefrorene Parser-Fälle (unquotierte Attribute, impliziter `<tbody>`, `<p>`-Autoclose, `<noscript>`-Rohtext, SVG-Selbstschluss, Fremdinhalt, Kommentare/`<script>`-Inhalte, Pfadangaben) |
| Browser-Audit im CI (Puppeteer) | rechnet jeden Lauf gegen `.cache/layout/dom-audit.json` (Budget-SSOT), misst Laufzeit-DOM **und** HTML-Messung ohne Fremd-Skripte; Drift zwischen Parser und HTML-Messung = Befund |
| `node scripts/layout_browser_check.js --selftest` | 13 Verträge ohne Chrome (Budget-/Severity-Logik inkl. Laufzeitsatz) (u. a. „Laufzeit 1109 Elemente ist kein Befund", „ausgeliefert wären 1109 eine Frühwarnung", „+1 über der Lighthouse-Grenze ist rot") |
| `python3 -m unittest discover -s scripts/tests` | **557 Tests grün** (14 übersprungen: jsdom-Parität ohne `NODE_PATH`), davon 62 neue in dieser Runde (`test_dom_audit.py` 38: Parservertrag, Budget-/Exit-Logik, Chunker-Vertrag, Alt-Prüfung, hreflang-Hygiene, Template- und Browser-Verträge, optionaler jsdom-Parallelbeweis; `test_layout_annotations.py` 12: Annotationen/Deckel/Escaping/Notiz; `test_workflow_yaml.py` 6: YAML-, Step-, JS- und Skriptpfad-Wachen; `test_integrity_guard.py` 24, davon 6 neue: der Betreiber-Weg `--set-current` und der Prüfstein „ausgelieferter Baum gegen Siegel", siehe § 8) |
| Layout-AI im CI, Stand `3641a09` ([Lauf 35637093358](https://github.com/frank-hartung/franksfinanzcheck-blog/actions/runs/35637093358)) | **grün**: 213 Seiten · max. Kinder 49 statisch / 50 Laufzeit · Head 49/50 · Tiefe 12 · Elemente 967 statisch / 1108 Laufzeit · HTML ohne Fremd-Skripte max. 970 · Erweiterungsschicht +1…+168 · Parser-Gegenrechnung an 14 Messungen, **Drift 0** |
| hreflang-Hygiene (`check_hreflang()`) | 371 Seiten je **genau eine** Angabe pro Sprache, keine Doppelung; auf 12 Paginierungsseiten zeigt das geerbte `de` auf die Abschnitts-Wurzel → **Warnung** mit Quelle (`head.html`, versiegelt) statt stiller Duldung |
| `python3 scripts/integrity_guard.py` | grün – 7 KRITISCH-versiegelte Knoten unangetastet. Am 21.09. **war das nicht so**: #344 heilte `head.html` (KRITISCH) und signierte den Lock nicht mit; `main` lief aus dem Siegel (Gate Exit 3), der nächste Lauf der Content-Engine wäre im ersten Schritt hart gestoppt. Siehe § 8 |

**Vorher → Nachher (minifizierter Bau, 213 Seiten ohne Paginierung):**

| Kennzahl | vorher | nachher | Budget |
|---|---|---|---|
| max. Kinder eines Elements | **136** (`/tags/`, `ul.terms-tags`) | **49** (`html > head`) | 54 / 60 |
| max. Kinder im `<head>` | **60** (Artikel mit FAQ) | **49** | 52 / 58 |
| `article:tag`-Metas je Artikel | bis **6** | 0 | – |
| Seiten im Blick der Vermessung | 4 | **213** | – |
| Skripte im `<head>` | 8 | 6 | – |

---

## 5. Betrieb

```bash
# Vollständig (Statisch + DOM-Budget + Chunker-Vertrag)
python3 scripts/layout_audit.py

# Nur DOM-Budget, mit Zahlen und JSON
python3 scripts/dom_audit.py --top 15 --json .cache/layout/dom-audit.json
python3 scripts/dom_audit.py --only /tags/          # eine Seite
python3 scripts/dom_audit.py --strict               # Frühwarnung = Exit 1
python3 scripts/dom_audit.py --selftest

# Browser-Audit (lokal, wenn Chrome vorhanden ist)
LAYOUT_BASE=$PWD/public LAYOUT_PORT=8099 CHROME_PATH=/pfad/chrome \
  node scripts/layout_browser_check.js
```

**Workflow `.github/workflows/layout-ai.yml`** (Mo 07:00 UTC, manuell und
bei Pull Requests mit Layout-Pfaden):

1. `hugo --minify` (identisch zur Produktion),
2. statisches Audit → `STATIC_EXIT`, Report + Zahlen,
3. Auto-Heilung: `check_covers.py --fix`, Commit + Push (`git_sync.sh --push-only`),
4. Browser-Audit → `BROWSER_EXIT` (0 grün, 1 Befunde, **2 = übersprungen**, wenn
   kein Chrome installierbar ist – dokumentiert und gewollt, weil das statische
   Budget jede Seite abdeckt),
5. **Annotationen in den Checks** (`layout_annotations.py`): kritische Befunde
   als `::error::` (rot in der PR-/Checks-Ansicht), Frühwarnungen als
   `::warning::`, Kennzahlen als `::notice::` – gedeckelt auf 10 je Stufe, mit
   Nennung der verschwiegenen Anzahl,
6. Job-Summary mit Report und Browser-JSON,
7. Issue-Lebenszyklus über Marker `<!-- layout-ai-report -->` **oder** den
   festen Titel (Alt-Issues aus früheren Workflow-Versionen ohne Marker werden
   übernommen – sonst bleibt der alte Alarm offen *und* ein zweiter entsteht):
   **anlegen oder aktualisieren** bei Befunden, **kommentieren + schließen**
   bei grün. Ein Issue ohne Schließpfad ist ein Alarm ohne Ende – genau das
   war #338.

Im **Pull-Request-Modus** läuft derselbe Bau und derselbe Audit, aber ohne
Auto-Heilung und ohne Issue-Pflege – ein PR darf keine Commits in seinen
Branch schreiben und keine Alarm-Issues erzeugen. Befunde machen den Lauf rot
und stehen in der Job-Summary; dieser Lauf ist das Gate vor dem Merge.

**Offener Punkt (versiegelt, menschliche Entscheidung):** Auf 12
Paginierungsseiten (`/…/page/N/`, N≥2) setzt das **KRITISCH-versiegelte**
`head.html` die `de`-Selbstreferenz auf die Abschnitts-Wurzel statt auf die
Seite. Der Audit meldet das als Warnung (kein roter Lauf – sonst entstünde
wieder ein Dauer-Alarm). Behebbar ist es nur durch eine signierte Änderung an
`head.html` (`integrity_guard.py --set-current` nach menschlicher Prüfung);
alles außerhalb des Siegels ist bereits korrekt (`x-default` zeigt überall auf
das Canonical).

**Grenzen der Automatik:** Der statische Audit misst ohne Browser; gerechnet
wird mit den Regeln des HTML5-Parsers (siehe Kopf von `dom_audit.py`). Läuft
der Browser-Audit, wird diese Annahme bei jedem Lauf gegengeprüft. Läuft er
nicht, bleibt die Annahme ungeprüft – deshalb ist der Skip sichtbar
(`::warning::` + Job-Summary), nicht still.

## 6. Selbstschutz: die Automatik darf nicht still sterben

Am 21.09.2026 (beim Umbau genau dieser Dateien) stand in einem Step-Namen ein
ungeschützter Doppelpunkt:

```yaml
- name: Website bauen (identisch zur Produktion: `hugo --minify`)   # ✗ YAML-Fehler
```

Das ist gültiges Aussehen, aber kein gültiges YAML: GitHub legt die Datei
still („This run likely failed because of a workflow file issue"), der Lauf
stirbt vor dem ersten Step. Der Fehler war nur zufällig sichtbar, weil für den
Push ein Fehl-Lauf angelegt wurde – **kein Test und kein Lint im Repo hätte
ihn gefunden**.

Seitdem prüft `scripts/tests/test_workflow_yaml.py` **alle** Workflows:

1. gültiges YAML (jede Datei),
2. keine doppelten Schlüssel (PyYAML nimmt sonst still den letzten – so
   verschwindet ein Step, ohne dass es auffällt),
3. vorhandenen `on:`-Auslöser, je Job `runs-on`, Steps mit `run` oder `uses`,
   keine unbekannten Step-Schlüssel,
4. Step-Namen ohne die YAML-Falle „Doppelpunkt + Leerzeichen" (quotiert ist
   erlaubt).

4b. die JavaScript-Blöcke der `actions/github-script`-Steps syntaktisch
    gültig sind (in der Hülle, in der die Action sie ausführt). Warum:
    der Issue-Step steht auf `continue-on-error: true` – ein Syntaxfehler
    darin würde still übersprungen, und das Issue würde nie gepflegt.

Der Test läuft in `python3 -m unittest discover -s scripts/tests` mit – also
vor jedem Push, den die Pipeline ernst nimmt. Regel daraus: **jede Datei, die
einen Lauf steuert, hat einen Test, der sie parst.** Eine Wache ohne Wache ist
keine Wache.

Und ein zweiter Beschluss aus #338: Die Issue-Pflege dedupliziert über den
Marker **und** den festen Titel. Issues aus einer älteren Workflow-Version
(ohne Marker) werden damit übernommen und bei Grün geschlossen – sonst bliebe
der alte Alarm offen und der nächste Befund erzeugte einen zweiten.

## 6b. Vierte Lehre: ein toter Bau ist kein Befund (WF-9FD5, 26.10.2026)

Der Lauf vom 26.10.2026 ([40336062251](https://github.com/frank-hartung/franksfinanzcheck-blog/actions/runs/40336062251),
Meldung [#901](https://github.com/frank-hartung/franksfinanzcheck-blog/issues/901))
fiel am Schritt **„Website bauen“** aus: ein unquotierter Doppelpunkt im
Frontmatter einer Content-Datei. Das statische Audit lief danach **nicht**
(`skipped`), der Browser-Audit fand kein `public/` – und die Meldung behauptete
trotzdem „Statisches Audit: Exit 1 · kritische Befunde“. Grund: Im
Meldungsskript stand `STATIC_EXIT ?? '1'`; ein fehlender Wert wurde zur **1**.

Drei Änderungen halten das fest:

1. **Der Bau hat eine `id` und wird ausgewertet.** Sein Exit-Code steht als
   `BAU_EXIT` in der Umgebung; Statisches Audit und Browser-Audit laufen nur
   bei `BAU_EXIT == 0`. Der Schluss-Schritt meldet zuerst den Bau und kennt für
   „nicht gelaufen“ einen eigenen Zustand (fail-closed), statt eine Zahl zu
   erfinden.
2. **Die Ursache steht im Text.** Die Build-Action gibt `erste-fehlerzeile`
   aus; Meldung und Job-Summary übernehmen sie wörtlich.
3. **Das Frontmatter wird vor dem Bau geprüft.** `scripts/frontmatter_wache.py`
   läuft in `.github/actions/hugo-build` (Vertrag H9) und in `e2e.yml` und nennt
   Datei, Zeile, Spalte. Heilung: `npm run frontmatter:fix`.

Der Vertrag ist ausführbar geprüft: `scripts/tests/test_layout_ai_bauausfall.py`
startet den echten Schluss-Schritt in acht Kombinationen (Bau rot, Audit nicht
gelaufen, Browser-Fehler …) und verlangt in jeder Lage die Wahrheit.

---

## 7. Zweite Lehre: eine Prüfung, die immer Alarm schlägt, wird abgeschaltet

Der erste PR-Gate-Lauf (21.09.2026) war rot – und zwar an einer Stelle, die
niemand sehen konnte: Die Befunde standen nur im Log, der Issue-Step ist im
PR-Modus (richtig) ausgeschaltet. Zwei Fehler steckten darin:

1. **Unsichtbarkeit.** Ein Befund, den man erst nach dem Klick in den Lauf
   findet, existiert für die Entscheidung nicht. Behoben mit
   `scripts/layout_annotations.py`: kritische Befunde werden `::error::`,
   Frühwarnungen `::warning::`, dazu eine `::notice::` mit den Kennzahlen –
   direkt in der Checks-/PR-Ansicht, gedeckelt auf 10 je Stufe, mit Nennung der
   verschwiegenen Anzahl.
2. **Falsche Bezugsgröße.** Der Browser verglich sein Laufzeit-DOM mit dem
   Parser: Δ92–171 Elemente Unterschied, auf jeder Artikelseite, bei jedem
   Lauf. Das sah nach „Parser kaputt" aus, war aber die Erweiterungsschicht der
   Site (Mini-Inhaltsübersicht, Anker, Fortschrittsleiste, Lesehilfen). Zwei
   Messungen statt einer Meinung: Laufzeit gegen Laufzeit-Budget, HTML-Messung
   (Fremd-Skripte ersetzt) gegen Parser. Erst dadurch ist „Drift" wieder ein
   Signal für einen echten Parser-Fehler. Beim ersten Versuch war auch diese
   Messung noch falsch (HTTP-Cache lieferte die Skripte aus dem Speicher) – die
   Differenz war „+0" und damit sichtbar: seitdem prüft sich das Instrument
   selbst (siehe § 1) und der Fehler kann nicht mehr still auftreten.

Nebenbei fiel dabei ein echter Fehler auf: jede Seite trug die
hreflang-Selbstreferenz **doppelt** (versiegeltes `head.html` und
`extend_head.html`), auf 12 Paginierungsseiten mit widersprüchlichen Zielen.
Siehe § 3.1 und die Warnung in `check_hreflang()`.

**Regel:** Wenn eine Prüfung wiederholt Alarm schlägt, ist zuerst die
Bezugsgröße falsch – nicht die Schwelle. Schwellen anzupassen, bis es grün
ist, war die Ursache von #338; Bezugsgrößen zu trennen ist die Heilung.

---

## 8. Dritte Lehre: Wer den Kern anfasst, signiert mit

Diese Runde hat den teuersten Befund nicht im Layout gefunden, sondern im
Siegel – und zwar erst, als ich den gemergten Stand verifizieren wollte.

**Der Vorfall.** #344 hat `layouts/_partials/head.html` geheilt (genau die
Heilung, um die es hier geht) und den Integritäts-Lock **nicht mit-signiert**.
`head.html` gehört zur Klasse KRITISCH (7 Knoten). Ergebnis: `main` war ab
`ea509c1` aus dem Siegel, `integrity_guard.py --gate` Exit 3, und `--heal`
läuft dort in den Hard Stop (Exit 3) – die Content-Engine wäre beim nächsten
Lauf im **ersten** Schritt gestorben: kein Artikel, kein Slot, Defizit-Alarm.
Genau der Fehlpfad, gegen den `integrity-lock.yml` gebaut wurde (#315), nur
eine Station weiter.

**Warum es niemand sah.** Der Lauf des PR-Gates zeigte es (rot), aber der
Branch-Schutz verlangt den Check `Integritäts-Siegel` nicht – dokumentierter
Dauerzustand, kein Admin-Recht in dieser Runde (`docs/PFLICHT-CHECK-RUNBOOK.md`).
Ein rotes Kreuz, das nichts aufhält, liest niemand. Dazu kam: die
Reparaturzeile des Gates lautet `--set-current`, und **genau dieser Weg
schrieb keine Herkunft in die Akte** (im Gegensatz zu `--heal`). Die stille
Neuzeichnung war damit der bequemste und zugleich der einzige Weg ohne Spur –
die Akte im Lock hätte nie gesagt, welcher Commit gezeichnet wurde.

**Nachweis-Routine für einen gemergten Stand (read-only, Sekunden):**

```bash
git worktree add --detach /tmp/pruefstein origin/main   # fremder Stand, eigener Ordner
cd /tmp/pruefstein && python3 scripts/integrity_guard.py --gate
# Exit 0 = Kern wie signiert · Exit 3 = Herkunft + Reparaturzeile im Klartext
git worktree remove /tmp/pruefstein
```

**Was dauerhaft geändert wurde:**

1. **`--set-current` nennt, was es zeichnet.** Klasse, Urteil und die
   belegenden Commits landen in der Akte, und der Vorgang hinterlässt eine
   Zeile in `data/integrity_history.jsonl` (`modus: set-current`). Die
   Signatur bleibt eine menschliche Entscheidung – aber keine stumme.
2. **Der ausgelieferte Baum wird im Testlauf geprüft.** `RepoSealTests` in
   `scripts/tests/test_integrity_guard.py` vergleicht die 43 Kerndateien
   dieses Repos mit ihrer Signatur und nennt im Fehlerfall die Reparaturzeile.
   Bisher war die Mechanik lückenlos getestet und der *echte* Stand trotzdem
   unsigniert – auf `main` (Stand `ea509c1`) schlägt der neue Test bewiesen
   fehl und benennt `layouts/_partials/head.html`. Der Weg, den CLAUDE.md vor
   dem Push nennt (`unittest discover`), schweigt dazu nicht mehr.
3. **Signiert wurde mit Herkunft**, nicht per stillem `--set-current`: siehe
   Commit `3641a09`, Akteneintrag `set-current` mit `ea509c1` und Betreff.

**Bewusst nicht getan:** einen zweiten Siegel-Check in `layout-ai.yml` legen
(zwei Kopien derselben Wahrheit – der Wächter steht in `integrity-lock.yml`
und im Testlauf), und die 12 Pager-`hreflang`-Zeilen durch ein weiteres
Anfassen von `head.html` glattziehen (das riss das Siegel erneut auf: eine
Betreiber-Entscheidung, keine Automatik-Entscheidung).

**Regel:** Ein Layout-Fix, der eine versiegelte Kerndatei berührt, ist erst
fertig, wenn der Lock **im selben Commit** mit-signiert ist – und die Akte
sagt, warum.
