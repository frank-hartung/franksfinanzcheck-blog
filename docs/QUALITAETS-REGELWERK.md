# 📕 QUALITÄTS-REGELWERK – FranksFinanzcheck

**Version:** 1.1 · **Stand:** 09.09.2026 · **Geltungsbereich:** gesamtes Blog
(alles unter `content/`, die Startseite, die Skripte in `scripts/`, die
Workflows in `.github/workflows/`)

> **Zweck in einem Satz:** Jede Lektorats-Regel ist hier genau einmal
> dokumentiert – mit Entscheider, Schutzzonen und Selbstheilung. Kein
> Fehler darf sich jemals zweimal wiederholen.

---

## 🗺️ Die Qualitäts-Kette (Inkraft in Content-Engine v2, Phase 2)

Reihenfolge ist **absichtlich** so (erst Struktur, dann Sprache, dann Stil,
dann Länge – und Brand-Guard immer NACH Emoji-Guard, damit das Marken-Lock
das letzte Wort hat):

```
KI-Artikel (engine_generate.py)
   │
   ├─► profi_polish.py          KI-Feinschliff
   ├─► fix_linebreaks.py        Zeilenfluss (Markdown)
   ├─► ↔️ umbruch_guard.py      Premium-Zeilenumbruch (Komposita, U+00AD)
   ├─► fix_spaces.py            Leerzeichen-Hygiene
   ├─► spellcheck.py            Rechtschreibung (Hunspell, de-DE)
   ├─► grammar_check.py         Grammatik (LT1–LT4, offline LanguageTool-Nachbau, ohne API, 25.09.2026)
   ├─► sprachglatt.py           Glättung (DW1–DW9 + V1, offline DeepL-Write-Nachbau, ohne API, 25.09.2026)
   │
   ├─► 🔠 casing_guard.py       Groß-/Kleinschreibung + Überschriften-Kanon (C1–C17, T1)
   ├─► 📏 dash_guard.py         Strich-Typografie (R1–R8) + KI-Stil (S1/S3)
   ├─► fix_dash_breaks.py       Umbruch NACH Gedankenstrich
   ├─► fix_heading_breaks.py    Teilüberschrift:<br>-Umbruch
   ├─► 🧩 compound_guard.py     Komposita („Preisgarantie Gas"-Falle)
   ├─► 😀 emoji_guard.py        Touchpoints & Text-Hygiene (E1–E5)
   ├─► 🔒 brand_guard.py        MARKEN-LOCK (unantastbar, siehe unten)
   ├─► 📏📝 length_guard.py     Längen-Korridore + KI-Selbstheilung
   │
  ├─► profi_text_check.py      Stil-Gate (Schwelle)
  ├─► readability_check.py     Lesbarkeits-Gate (> 75)
  ├─► 📰 redaktions_standard.py  Capital/WiWo/ZEIT-Standard RS1–RS8 (02.09.2026)
   ├─► check_titles.py          Titel-Gate
   ├─► pinterest_seo_healer.py  Pinterest+Google SEO (Titel/Cover/Pin/KW)*
   ├─► generate_covers.py       Titelbilder (Manifest-selbstheilend*)
   ├─► check_uniqueness.py      Duplikat-Audit (kritisch nur live↔live; interne Ankertexte zählen nicht — #490)
   ├─► affiliate_link_check.py  Check24-/Tarifcheck-Link-Pflege
   ├─► check_covers.py --fix    *Cover-Stale-Erkennung über Manifest
   ├─► generate_kurzantworten.py  💡-Box „Kurz & knapp"
   │
   ├─► 🧠 duplikat_guard.py       R1 Duplikate (parkt neue Artikel)
   ├─► 🧠 textverstaendnis_guard.py R2-R5/R7/R8 Verständnis (parkt neue Artikel)
   ├─► 🔗 link_guard.py           Links (Slugs, Ziele, UTM)
   ├─► 📖 absorb_whitelist.py     Rechtschreib-Rauschen (Komposita → Whitelist)
 ├─► 🧴 sprachglatt.py          Glätt-Gate (DW1–DW9, offline DeepL-Write-Nachbau, V1 Vorschläge)
 ├─► 🩺 grammar_check.py        Grammatik-Gate (LT1–LT4, offline, Exit 2 bei Selbsttest-Rot)
 └─► ✍️ hemingway_check.py      Hemingway-Lesbarkeitscheck (kostenlos, offline,
                                Flesch, Satzlänge, lange Wörter, Passiv und
                                Schachtelsätze; keine automatische Umschreibung)
```

Ausführung aller Regeln: **niemals blockierend** (`|| echo "nicht kritisch"`).
Fehler dürfen nie die Veröffentlichung stoppen, aber sie werden sichtbar gemacht.
**Ausnahme (01.09.2026):** Die Verständnis-Gates (R1/R2/R3/R6/R7/R8) parken neue
Artikel als `draft: true` statt sie still zu publizieren („Entwurf statt
Publikation“ – siehe unten).

---

## 🧠 Verständnis-Guards R1–R10 (Inkraft 01.09.2026)

Umsetzung des `TEXTVERSTAENDNIS-AUDIT-REPORT.md`. Zielwerte (6-Monats-Horizont):
Flesch-Amstad Ø ≥ 62 · LIX-Median ≤ 48 · Ø Satzlänge ≤ 15 · >25-Wort-Sätze < 10 % ·
offene Rechtschreib-Funde < 30 · 0 Duplikate · 0 Keyword-Dumps · 0 Intro-Formeln.

| Regel | Skript | Definition & Schwelle | Verhalten |
|---|---|---|---|
| R1 | `duplikat_guard.py` | Exakte Absatz-Duplikate (SHA-256) + Near-Duplikate (Ratio ≥ 0,85), H2-Sektions-Duplikate (≥ 0,85), Premium-Anhänge (5er-Shingles); Boilerplate (Disclaimer/„Weiterlesen“) und reine Navigationszeilen (SSOT `template_boilerplate.ist_nur_navigation`: interne Links ohne Fließtext) ausgeschlossen. Bildzeilen (`*Abbildung: …*`) sind Metadaten: aus den D6-Blocklisten ausgenommen, als Zeile aber weiter messbar – deshalb müssen sie artikelgenau erzeugt werden (`abbildungen_ableiten.py`, #824) | `--new-only` blockierend; Bestand Report + `--fix` (ältere Version entfernen) |
| R2 | `textverstaendnis_guard.py` | Keyword-Dump: Fließtext-Absatz > 200 Zeichen, > 12 Kommas, > 40 Tokens, ≤ 2 Verben | hart, blockierend |
| R3 | `textverstaendnis_guard.py` + `data/terminologie.yaml` | Je Konzept ein Leitbegriff (z. B. „DNS-Server“); Synonyme > `max_synonyme` im Artikel → Fund; Ersterwähnung darf erklären | hart, blockierend |
| R4 | `textverstaendnis_guard.py` | Satzanfangs-Echo: gleicher Anfang > 20 % der Fließtextsätze ODER > 4×/1.000 Wörter | weich (Report) |
| R5 | `textverstaendnis_guard.py` + `r5_absatz_splitter.py` | Fließtext-Absatz > 4 Sätze → Fund; > 6 Sätze → hart; Splitter teilt iterativ an Satzgrenzen, bis keine harte Hälfte bleibt | hart ab > 6 Sätzen; Publish-Gate/Re-Queue heilen deterministisch vor dem Blocker |
| R6 | `readability_check.py` (gehärtet) | Flesch ≥ 60, Ø Satzlänge ≤ 16, >25-Wort-Sätze < 10 %, Keyword-Dumps & Absatzlängen separat gemessen, Silbenzählung deutsch korrigiert (End-e nicht abgezogen, -ion/-ie-Endungen), Satzlängen-SD als Metrik | `--new-only` blockierend |
| R7 | `textverstaendnis_guard.py` | Intro-Formel „In diesem Ratgeber/Artikel/…“ → 0 Toleranz | hart, blockierend; Engine-Prompt rotiert 8 Öffnungen |
| R8 | `textverstaendnis_guard.py` + `link_guard.py` | Ankertext-Substantive gegen Titel/Slug des Ziels; Leerzeichen im Slug → hart | hart bei Leerzeichen-Slug; Ziel-Mismatch weich |
| R9 | `length_guard.py` | Längen-Selbstheilung prüft neue Module gegen vorhandenen Text: 5er-Wort-Shingle-Overlap > 40 % → Modul verworfen | verhindert Duplikat-Erzeugung |
| R10 | `quality_score.py` | Lesbarkeit jetzt mit Gewicht 0,20 im Score (vorher 0,00 trotz Docstring-Versprechen) | Publish/Draft-Entscheidung |

**Blockierender Mechanismus „Entwurf statt Publikation“** (`content-engine-v2.yml`,
Phase 2): Nach allen Lektorats-Gates laufen `duplikat_guard --new-only`,
`textverstaendnis_guard --new-only` und `readability_check --new-only`. Bei harten
Funden werden betroffene neue Artikel (≤ 3) auf `draft: true` gesetzt und der
Schritt bricht mit Exit 1 ab – der Artikel bleibt Entwurf, bis er manuell
freigegeben wird. Sind mehr als 3 Artikel betroffen, greift der Circuit-Breaker:
NICHTS wird geparkt, die Guards selbst gelten als fehlerhaft.

**Verständnis-Report im Bestand** (seit Audit 30.09. SSOT: `blog-health-daily.yml`,
täglich): `duplikat_guard` und `textverstaendnis_guard` laufen als Komplett-Audit
über alle Artikel; `absorb_whitelist.py` senkt das Rechtschreib-Rauschen (Wörter,
die in ≥ 3 Artikeln als „unbekannt“ auftauchen, werden in die Whitelist
übernommen). *(Der frühere zusätzliche Wochendurchlauf in `seo-weekly.yml` war
eine 1:1-Wiederholung der Tageswache und wurde entfernt.)*

---

## 📰 Redaktions-Standard RS1–RS8 (Capital · WirtschaftsWoche · DIE ZEIT, 02.09.2026)

Dauerhafter Auftrag: **bestehende und zukünftige** Beiträge auf das
Qualitätsniveau der Online-Redaktionen von Capital, WirtschaftsWoche und
dem Geld-Teil von DIE ZEIT heben. Recherche-Befunde, Methoden-Übertragung
und alle Quellen: `REDAKTIONS-STANDARD-CAPITAL-WIWO-ZEIT.md` (Repo-Root).
Wache: `scripts/redaktions_standard.py`.

| Regel | Vorbild-Methode | Definition & Schwelle | Verhalten |
|---|---|---|---|
| RS1 | ZEIT-„Artikelzusammenfassung“ | Pflicht-Modul „**Das Wichtigste in Kürze**“ mit ≥ 3 Bullet-Punkten nach der Einleitung | hart bei neuen Artikeln (`--gate`); KI-Heilung fügt die Box ein |
| RS2 | Capital-erklärt-Fragenkatalog | ≥ 2 H2-Überschriften in Frageform („Warum…?“, „Was…?“) mit direkter Antwort | hart; KI formuliert vage H2 um (H2-Anzahl bleibt exakt gleich) |
| RS3 | Capital-Faustregeln | ≥ 1 markierte Faustregel („**Faustregel:** …“) | hart; KI ergänzt |
| RS4 | ZEIT-Tipplisten / Capital-Dossiers | ≥ 1 nummerierte Schrittfolge (≥ 3 Schritte) ODER ≥ 2 „Schritt“-Überschriften | hart; KI ergänzt |
| RS5 | WiWo-Verifikation („Informationen verifizieren und gegenprüfen“) | Sätze mit harten Zahlen (€/%/3+-stellig) ohne Einordnung (ca./rund/laut/Stand/Spanne/Rechenbeispiel) | weich (Report); `--ai` formuliert ehrlich um |
| RS6 | WiWo-Quellen-Regel + Pressekodex | Phantom-Quellen („laut einer Studie“, „Experten sagen“ …) – ein Bot darf keine Belege erfinden | weich (Report); `--ai` ersetzt durch belegfreies Allgemeinwissen |
| RS7 | ZEIT-/Capital-Byline, E-E-A-T | Frontmatter `author:` UND `erfahrung:` vorhanden | hart; deterministische Selbstheilung (Standard-Erfahrungstext) |
| RS8 | WiWo-Korrektur-Transparenz („Wir korrigieren transparent Fehler“) | `korrektur:`-Feld → Korrektur-Box im Layout (amber) + Log `data/korrekturen.yaml` | dauerhaft aktiv; `--register-korrektur --file X --grund "…"` |

**Sabotage-Schutz:** `--selftest` mit 22 eingefrorenen Fällen (Exit 2 =
CI-Abbruch) prüft alle Detektoren UND die Heil-Verifikation (Linkziele
byte-identisch, H2-Anzahl stabil, Länge ≥ 90 %, Frontmatter unangetastet,
Idempotenz). **Circuit-Breaker:** > 3 neue Artikel mit harten Funden →
NICHTS wird geparkt (Detektoren gelten als fehlerhaft).

**Verdrahtung:** Content-Engine v2 Phase 2 (`--fix --ai --new-only` +
`--gate --new-only` = Heilung bei der Geburt, harte Funde → Entwurf) ·
Blog-Doktor-Kette (täglich, deterministisch) · SEO-Weekly
(`--fix --ai --backlog 3` = Bestands-Retrofit) · Generation-Prompts in
`generate_drafts.py` (Pflicht-Module + Zahlen-/Quellen-Regeln stehen
direkt im Prompt). Report: `REDAKTIONS-STANDARD-REPORT.md`,
Historie: `data/redaktions_standard_history.jsonl`.

---

## 🔠 Regeln im Detail

### heading_guard.py – Überschriften-Hygiene (27.08.2026, anker-stabil)
| Regel | Inhalt | Verhalten |
|---|---|---|
| H1 | `<br>` (alle Varianten `<br>`, `<br/>`, `<br />`) in ATX-Überschriften → genau ein Leerzeichen | Auto-Fix, **nur wenn der Goldmark-Anker (`id=…`) vor/nach identisch bleibt** – sonst Block (externen Links/Pinterest-Pins-Schutz) |
| H2 | `<br>` am Überschriften-Ende (ohne Folgetext) → Tag weg | Auto-Fix (anker-stabil) |
| H3 | Sonstiges Roh-HTML in Überschriften (`<span>` etc.) | nur Meldung, kein Auto-Fix |

**Warum:** `<br>` in Überschriften zerstört die TOC-Darstellung (sichtbares
Artefakt „Fazit:\ Ein …“ statt „Fazit: Ein …“), wirkt im Artikel wie ein
fehlendes Leerzeichen und ist SEO-/Barrierefreiheits-Risiko. Heilung immer
mit Anker-Beweis (Live-Fall: `#fazit-ein-30-minuten-vergleich-der-sich-auszahlt`
blieb identisch). Selbsttest mit 10 eingefrorenen Fällen (Exit 2 = Stop).
Wired: Doktor-Kette (Phase A, erste Text-Wache), Blog-Health-Wache (täglich –
`blog_health_gate.py` ruft die Wache nach deren Selbsttest anker-stabil auf),
Content-Engine v2 (via Doktor `--new-only` – jeder neue Artikel wird bei der
Geburt geheilt). Deploy-Gate-Anbindung als fertiger Patch bereit:
`patches/heading-gate-2026-08-27-workflows.patch` (einmalig anwenden).
Report: `HEADING-REPORT.md`, Historie: `data/heading_guard_history.jsonl`.
Erstheilung 27.08.2026: 101 Überschriften in 32 Dateien, 0 blockiert.

### ↔️ umbruch_guard.py – Premium-Zeilenumbruch (29.08.2026)
| Regel | Inhalt | Verhalten |
|---|---|---|
| U1 | Kompositum ab **24 Zeichen** ohne Trennstelle → weiche Trennstelle (U+00AD) an Morphem-Grenzen | Auto-Fix (`--fix`), Default = Report |
| U2 | Bruchstücke mindestens **5 Zeichen** (keine Splitter) | deterministisch |
| U3 | Fugen-s-Falle: kollidiert „NACH“- mit „VOR“-Stelle (Abstand ≤ 3) → **VOR** gewinnt (`schlichtungs｜stelle`, nicht `schlichtung｜sstelle`) | deterministisch |
| U4 | ANKER-BEWEIS: Überschriften nur heilen, wenn der Goldmark-Anker identisch bleibt (U+00AD ist kein Buchstabe → fällt weg) | sonst blockiert + Meldung |
| U5 | Schutz: Frontmatter, Code, HTML-Tags, Linkziele, URLs, /go/-Pfade, E-Mails | nie angefasst |
| U6 | Idempotent: zweiter Lauf findet nichts mehr | Selbsttest |

**Warum:** Deutsche Monster-Komposita („Universalschlichtungsstelle“, 27 Zeichen)
kennen keine Leerzeichen – und weil die Haus-Regel *automatische* Silbentrennung
verbietet (`hyphens: manual` – „Wörter werden nie getrennt“), bleibt dem Browser
nur der Notfall-Umbruch: er bricht MITTEN im Wort („Universalschlichtungsst“ /
„elle“). Das wirkt kaputt, nicht premium. Die Wache setzt die Trennstellen
dorthin, wo ein Lektor sie setzen würde – an die Morphem-Grenze. Unsichtbar im
Wort, sichtbar als korrekter Bindestrich, WENN umgebrochen wird.
Erstfall 29.08.2026: Impressum, Abschnitt *Verbraucherstreitbeilegung /
Universalschlichtungsstelle* (Überschrift + Fließtext, Anker nachgewiesen
identisch). Report: `UMBRUCH-REPORT.md`.
Rollout ganzer Blog: `python3 scripts/umbruch_guard.py --fix`
(Rechtschreib-/Grammatik-Wachen sind U+00AD-fest: `spellcheck.py`,
`grammar_check.py` rechnen die Trennstellen vor dem Check heraus,
Offsets bleiben gültig).

### 📊 render-table.html – Premium-Tabellen-System (30.08.2026, Agentur-Level)

| Regel | Inhalt | Verhalten |
|---|---|---|
| R1 | Jede Markdown-Tabelle wird vom Render-Hook `layouts/_default/_markup/render-table.html` in `.ff-table-scroll` (Scroll-Container) + `.ff-tbl` mit `<colgroup>`-Breiten gewickelt | automatisch, gilt auch für **zukünftige** Tabellen |
| R2 | Spaltenbreiten sind **inhaltsbasiert**: Zeichenlängen je Spalte, Labelspalte ≥ 180 px, Numerik-Spalten kompakt; `min-width` pro Tabelle (300–640 px) statt globalem 560 px | kein unnötiges Scrollen bei 2-Spalten-Tabellen |
| R3 | Numerik-Spalten (Geld-/Prozentwerte, erkannt über Zellinhalt, `&nbsp;`-fest) → rechtsbündig, `tabular-nums`, `nowrap` bei kurzen Werten | ruhige Zahlenkolonnen |
| R4 | Ausrichtung aus dem Markdown-Separator (`:---`, `:---:`, `---:`) → `.ff-tbl-a-left/-center/-right` | semantisch, ohne Inline-Styles |
| R5 | Sticky-Kopf (Smaragd, weiss) + Sticky-Labelspalte, Zebra, Hover, abgerundeter Container, Scroll-Fade auf Mobil | Lesbarkeit & Orientierung |
| R6 | Haus-Regeln bleiben: `hyphens: manual`, kein `overflow-wrap: anywhere` in Zellen, `word-break: normal` | UMBRUCH-Report-konform |
| R7 | VERBOTEN: `display:block` auf `.ff-tbl`/`.ff-tv-table`/`.ff-es-table`, `min-width` auf generische `.post-content table` – bricht Sticky & mobile Karten. **Präzisierung 30.09.2026:** innerhalb einer `@media (max-width: …)`-Bedingung ist das Stapeln einer *benannten* Tabelle erlaubt (Spar-Matrix), weil dort kein Sticky-Nutzen mehr besteht | design_guard-Vertrag |
| R9 | Jede Tabelle AUSSERHALB von `.post-content` braucht eine Versorgung ohne diesen Scope (Klassenabdeckung, Zellpolster ≥ 10 px, Kopf-Fläche, Zeilentrenner, Mobilpfad) und darf keine toten Selektoren hinterlassen | `scripts/tabellen_lesbarkeit_guard.py` (L1–L5), `npm run test:tabellen`, e2e `spar-matrix.spec.mjs` + `mobile.spec.mjs` |
| R8 | Shortcodes `tarifvergleich` + `einspartabelle` tragen eigene Premium-Overrides (`ff-tv-style-premium`, `ff-es-style-premium`): Tabelle im Wrapper, Sticky-Z-Lagen, **mobil Karten statt Tabelle** (`display:none !important`) | keine Doppel-Anzeige Tabelle+Karten |

**Warum:** Das Theme rendert Tabellen als `display:block`-Scrollcontainer – dadurch
brachen `border-collapse`, Sticky-Kopf/-Spalte, Spaltenbreiten und die mobile
Card-Ansicht der Premium-Shortcodes (die generische `.post-content table`-Regel
überschrieb `display:none` der Karten-Fallback). Der Hook liefert jetzt sauberes
Markup (`role="region"`, `scope="col"`, `<colgroup>`), CSS in
`assets/css/extended/z-premium-blog.css` („TABELLEN-SYSTEM“). Verifiziert mit
Hugo-WASM-Engine (0.147) + Produktions-Hugo 0.164 (identische Hook-API).
`table_guard.py` arbeitet unverändert auf dem Markdown-Quelltext.

### casing_guard.py – Groß-/Kleinschreibung & Überschriften-Kanon (Duden, deterministisch)

`casing_guard.py` ist ein **Entscheider**, keine bloße Fundliste: Er heilt nur
nachweisbare Fälle, schützt URLs, Slugs, Code und SEO-Keywords strikt und
meldet Zweifelsfälle statt sie zu erraten. `scripts/tag_casing.py` ist der
geteilte Kanon für Wache und Generator; `data/casing_whitelist.txt` schützt
bewusst abweichende Einzelbegriffe ohne Code-Änderung.

| Regeln | Inhalt | Beispiel / Grenze |
|---|---|---|
| C1, C2, C3 | Akronym- und Markenkanon samt Durchkopplung | `dsl Tarif` → `DSL-Tarif`, `CHECK24 Vergleich` → `CHECK24-Vergleich` |
| C4–C8, C13, C15 | sichere deutsche Schreibfälle | `zum sparen` → `zum Sparen`, `etwas neues` → `etwas Neues`, `im august` → `im August`; Satzanfänge sind abkürzungs-, Datums- und Rechtszitat-sicher |
| C9, C10 | Hersteller- und Einheitenkanon | `FritzBox` → `FRITZ!Box`, `KWH` → `kWh`; `KW 42` bleibt Kalenderwoche |
| C11, C14 | Shouting / CamelCase | eindeutige Kompositum-Schreibweise wird geheilt; mehrdeutige Betonung oder Binnenmajuskel wird **nur gemeldet** |
| C12, C16, C17 | Überschriften-Kanon | deutscher Satz-Case statt Title Case, kein redundantes `**Fett**`, `Frugalismus Tipps` → `Frugalismus-Tipps` / `Heizung wartung` → `Heizungswartung` |
| T1 | sichtbare Tags und Kategorien | `dns hack` → `DNS Hack`; gleiches Taxonomie-Slug-Duplikat wird verschmolzen |

**Zonenvertrag:** `keywords`, URLs, Linkziele, Bildpfade, Slugs, Code und
Hashtags bleiben bytegleich. Sichtbarer Linktext, Titel, Pin- und Cover-Texte
werden nach ihrem Feldvertrag behandelt. Dadurch kann ein Linklabel verbessert
werden, ohne dass sich sein Ziel – und damit kein Ranking- oder 404-Risiko –
ändert.

**Klebefugen-Beweis:** Eine lange Überschrift ist kein Befund. Der Strukturmodus
`--split-headglue` trennt Absatztext nur an drei belegten Nähten: einem
Fettkörper, einem Folgesatz nach `?`/`!` oder einem Listen-Kopf mit
Satzanfang und Verbbeleg. Köpfe, die auf Artikel, Demonstrativpronomen oder
Konjunktion enden, sind durch `HG_ENDHANG` vor einer falschen Trennung
abgesichert. Mehrdeutige Fugen bleiben als Redaktionshinweis stehen.

**Nachweis & Betrieb:** `--selftest` läuft vor jedem Schreibvorgang; ein
fehlgeschlagener Test endet mit Exit 2 und schreibt nichts. `--fix --plan`
heilt Bestand und Pinterest-Quelle, `--gate --new-only` hält nur neue Beiträge
mit harten Restbefunden zurück. `CASING-REPORT.md`,
`data/casing_history.jsonl` und `.casing_report.json` protokollieren Bestand,
Quote und Trend für die Scorecard.

### dash_guard.py – Strich-Typografie (Duden + Web)
| Regel | Inhalt |
|---|---|
| R1 | „ Wort - wort" (Minus als Gedankenstrich) → „ – " |
| R3 | US-Geviertstrich „—" → „ – " |
| R4 | „--"/„---" zwischen Wörtern → „ – " (Wort-Anker; schont Zeilenanfänge, Fences!, HR) |
| R5 | Zahlenbereiche → Halbgeviert ohne Leerzeichen: `10-20 Euro` → `10–20 Euro` (Kettenfest: `50-30-20` → `50–30–20`; Schutz: ISO-Daten, „5-jährig") |
| R6 | Asymmetrische Leerzeichen am Gedankenstrich |
| R7 | Satzende-Kollision: „. – Und" → „. Und"｜„. – dann" → „ – dann" |
| R8 | Imperativ am Satzanfang: „. Ließ das" → „. Lies das" (enge Negativ-Kontrollen) |
| S1/S3 | KI-Schiedsrichter (nur `--ai`): Doppelschub-Umformulierung, Strich-vs-Komma – mit 4-fach-Verifikation |

### compound_guard.py – Komposita (SEO-Keyword-Falle)
Regelwerk in `COMPOUND_RULES` oben im Skript. Aktuell: `Preisgarantie Gas|Strom|DSL`,
`Zinsen Tagesgeld|Festgeld`, `Sparplan ETF`, `Tarif DSL`, `Konto Giro`.
Kandidaten-Radar (Kopf-Nomen + Themen-Nomen) landet im Report; `--ai` urteilt selbst.

### emoji_guard.py – Touchpoints & Text-Hygiene
E1 Marken-Emoji an Startseite auto-ergänzen (Themen→Emoji-Mapping, Default 💰) ·
E2 Meta-Description bleibt Emojig-arm · E3 Anti-Overuse (max 2) · E4 Mojibake → Auto-Reparatur ·
E5 Zero-Width-Zeichen (U+200B…) → immer löschen.

## 🏛️ Hoheitskarte (wer regelt was — einmalig festgelegt 11.08.2026)

Bei zwei parallel gebauten Längen-Systemen gilt ab jetzt:

| Klasse | Hoheit | Korridor | Mechanik |
|---|---|---|---|
| **Posts** (normal) | `check_length.py` + `length_guard.py` (SSOT `length_policy.py`) | Floor **10.000 Zeichen** · Optimum **12.000–18.000** · heil < 10.000 | Heilung zur Generierung + tägliche/wöchentliche Wache |
| **Pillar-Seiten** | `length_guard.py` (SSOT `length_policy.py`) | Floor **12.000 Zeichen** · Optimum **15.000–32.000** · heil < 12.000 | Engine + tägliche Wache (Backlog 3) + Weekly (Backlog 5) |
| **Park-Zustand eines Posts** (`draft` + `cadence_wait` + `cadence_demoted` + `cadence_grund`) | `scripts/park_state.py` (SSOT) – geschrieben wird **ausschließlich** über `park()` / `hold()` / `release()` / `rearm()` | queue → automatisch förderbar · hold → blockiert (Grund notiert) · manual → unantastbar · lost → wird rearmt | `cadence_guard.py --fix` (Deploy/Engine/Health) und `--integrity` (Wartung ohne Promotion) |

Damit: Keine Doppel-KI-Kosten, keine Ping-Pong-Loops, getrennte Strenge.
Dash-Guards (dash_guard.py ≠ fix_dash_eol.py/fix_dash_und.py) koexistieren
bewusst – nachgewiesen disjunkte Muster.

---

### length_guard.py – Längen-Korridore (Premium Google + Pinterest, 31.08.2026)
| Typ | Ziel | Warnung | Selbstheilung unter … | **Zeichen-Dauervorgabe (Premium)** |
|---|---|---|---|---|
| posts | 12.000–18.000 Zeichen (≈ 1.700–2.500 Wörter) | < 12.000 | **10.000** | Floor **10.000**, Optimum **12.000–18.000**, fett ab 22.000 |
| pillar | 15.000–32.000 Zeichen (≈ 2.100–4.500 Wörter) | < 15.000 | **12.000** | Floor **12.000**, Optimum **15.000–32.000**, fett ab 38.000 |

### 📌 DAUERVORGABEN Veröffentlichung (festgelegt 19.08.2026 – verbindlich)

- **Blog-Launch: 08.08.2026.** Kein Artikel darf je ein Datum vor dem 08.08.2026
  tragen. Der vor dem Launch datierte Alt-Bestand (36 Posts) wurde am 19.08.2026
  **dauerhaft gelöscht** (inkl. Covers, Manifest, Pins, Fingerprints, interner Links).
- **Veröffentlichungsintervall: nur Mo, Mi, Fr – 2–3 Artikel pro Publikationstag.**
  Haupt-Slot 08:10 MESZ (06:10 UTC), Fallback-Slots 16:10/19:40 MESZ.
  Umgesetzt in `.github/workflows/content-engine-v2.yml` (cron `10 6 * * 1,3,5`)
  plus hartem Wochentags-Guard in `scripts/engine_generate.py`
  (`PUBLICATION_DAYS = {0,2,4}` – gilt auch für manuelle Läufe;
  Notfall-Override `FORCE_PUBLISH_ANY_DAY=1`). Tagesmenge:
  `MIN_ARTIKEL_PRO_TAG` (Default 2) bis `MAX_ARTIKEL_PRO_TAG` (Default 3);
  die Engine erzwingt per Dauervorgabe-Floor mindestens 2 (der Workflow-
  Legacy-Fallback „1“ kann die Kadenz nicht drücken). Empfohlen:
  Repository-Variablen `MAX_ARTIKEL_PRO_TAG=3` / `MIN_ARTIKEL_PRO_TAG=2`.
  Definition siehe `CADENCE-REPORT.md`.
- **Bestands-Kadenz: Der Blog zeigt Artikel nur an Mo/Mi/Fr.** Am 19.08.2026
  wurden 38 Off-Kadenz-Posts vollständig gelöscht (08.08. Sa ×2, 08.09. So ×2,
  08.11. Di ×2 + 32 Evergreen-Posts vom 09.08. So) – inkl. Covers, Manifest,
  Pin-Queue, Fingerprints, Affiliate-Report, IndexNow-Log und interner Links.
  Verblieben: 6 Posts, je 2 an Mo 08.10., Mi 08.12. und Fr 08.14.
- **Hartes Vor-Veröffentlichungs-Gate + Selbstheilung (26.08.2026 –
  verbindlich):** Die Routine wird VOR JEDEM Publish technisch erzwungen,
  nicht nur in der Engine vorgesehen: `cadence_guard.py` (Kadenz-Wache,
  Single Source of Truth, `--selftest` bricht CI ab, wenn das Gate defekt
  ist; `--fix` heilt Off-Day/Über-Max → `draft` + `cadence_wait`
  Re-Queue, Content geht nie verloren) läuft im **Deploy-Gate** (vor
  jedem Hugo-Build), in **Content-Engine Phase 0.5** (vor jedem Slot)
  und in der **Blog-Health-Wache** (täglich 07:45 MESZ).
  `publish_gate.py` prüft zusätzlich **Cover-Text-Komplettheit**
  (R5: unvollständiger Titel → neuer Artikel wird verworfen,
  Re-Queue wird auf draft zurückgestuft); `publish.py` blockiert
  manuelle Freigaben gegen die Routine hart (Notfall:
  `--force-cadence`/`FORCE_PUBLISH_ANY_DAY=1`). Titel-Kürzung läuft
  zentral durch `post_utils.safe_title_cut()` (Wortgrenze, nie mitten im
  Wort, nie mit hängendem Gedankenstrich) — die Ursache der 6
  unvollständigen Cover-Texte vom 26.08. `check_covers.py` C4
  verifiziert für jedes Cover die vollständige Text-Renderbarkeit
  (1:1-Nachbau des Render-Flows; `--fix` rendert neu).
  Untertages-Ziel-Defizite macht `engine_issue.py --deficit` (Phase 6)
  sichtbar. Der Kanal ist ein **Zustandskanal** (Lehre aus #601/#608,
  07.10.2026): Eigentümerin ist die Messung selbst, gemessen wird an jedem
  Kalendertag der jüngste Publikationstag (SSOT
  `cadence_guard.letzter_publikationstag`), und geschlossen wird nur durch
  die eigene Messung – ein Reparatur-Merge kann eine Ursache beheben, aber
  keinen Messwert. Wer den Kanal rot schließt, findet ihn beim nächsten
  Lauf offen; Einzelheiten in `docs/ANLEITUNG-ENGINE-KAPAZITAET.md` und
  Regel **C23** des Governance-Vertrags. Report: `CADENCE-GATE-REPORT.md`.
  Beleg 26.08: 7 Verstöße geheilt (5 Off-Day + 2 Over-Cap) → 18 live,
  jeder Tag exakt 2–3; 6 Titel repariert + Covers neu gerendert.
- **Empfohlene Zeichenlänge pro Blogartikel (Premium, 31.08.2026): 12.000–18.000 Zeichen**
  Fließtext (≈ 1.700–2.500 Wörter; Floor 10.000 Zeichen). Begründung: Google
  rankt YMYL-Finance-Ratgeber nach Tiefe, nicht nach Wortzahl – unter 10.000
  Zeichen gelten Check24-/Tarif-Artikel gegen Portale als dünn. Pinterest
  bewertet die Landingpage über Dwell-Time; Pin-Titel 40–100 Z. (opt. 60),
  Pin-Description 220–500 Z. (opt. 280–480). SSOT: `scripts/length_policy.py`.
  Überwacht von `check_length.py` (Posts) und `length_guard.py` (Posts+Pillar);
  Engine-Prompt und Profi-Gate erzwingen denselben Floor bei der Geburt.

Heilung = KI ergänzt **Mehrwert-Module** (kein Fülltext!): Rechenbeispiel mit Jahr,
typische Fehler, Checkliste, +2 FAQ – eingefügt vor Fazit/Disclaimer, nach Gates.
Neue Artikel: Engine (`--new-only`). Rückstand: Wochen-Audit (`--backlog 3`, Pillars zuerst).

| D10 | CTA-Kasten (gelb) <-> /go/-Gateway-Kontrakt in custom.css | Auto-Heilung |
| D11 | Hover-Transparenz: /go/-Links tragen Tooltip (Ziel + Werbung) | Auto-Heilung (Hook-Re-Write) |

### design_guard.py + design_visual.py – 🎨 Verlagshaus-Design-QA (neu 11.08.)
| Regel/Modul | Inhalt | Lohn/Macht |
|---|---|---|
| Statisch (Guard) | D1 CLS-Bilder dims, D2 alt-Text, D3 Heading-Springe, D4 vage Links, D5 font-display, D6 externe Calls (KRITISCH – Privacy!), D7 doppelte IDs, D8 lang/viewport | Auto-Fix Alt-Text |
| Visuell (Visual) | pHash-Schnappschüsse (Desktop+Mobile) vs. Baseline; Regression -> Issue (Dedupe), Baseline heilt sich mit moderater Drift | Screenshots NIE im Repo (64-Bit-Hashes!) |

Echtes Verfahren wie bei Grossverlagen (Percy/Chromatic): nur deutlich leichter.

### math_guard.py – 🧮 Faktencheck-Schreibtisch (neu 11.08.)
| Regel | Inhalt | Automatik |
|---|---|---|
| M1 | Rate x Zeiteinheit x Dauer = Endbetrag **nachrechnen** („5–10 €/Tag x 14 Tage = 70–140 €") | Auto-Fix (Behauptung, letztes Zahlenpaar); weiche Formen (rund/ca.) nur melden |
| M2 | Prozentformeln („X % von Y") | pruefen |

Ausloeser: Artikel „Urlaub mit Kindern" (Beispielrechnung korrekt; daichere Liste) + Komma-Lookbehind bei Artikeln |
| L1rel | Relativkaskaden „die die meisten" | NIE auto – korrektes Deutsch! (nur Report) |
| L2 | Füllphrasen (Bürokratie-Deutsch) mit Kanon-Ersatz | Auto |
| L3 | Personenkonsistenz Sie↔du | **Nur KI** (--ai) mit Grammatik-Gate (du+Verb-muss) |
| L4 | Ausrufezeichen-Inflation „!!" -> „!"; >3 pro Artikel = Werbeton-Radar | Auto + Report |
| L5 | Echo-Wörter (>4 Buchstaben 2× im Satz) | Report; KI-veredelt mit --ai + Gates |
| L6 | Stale-Jahre („Stand: 2023") | Report |
| L7 | Nominalstil-Radar (>4 Behörden-Nomen -ung/-heit/-keit je Absatz) | Report |
| L8 | Weichmacher-Dichte (>6 Konjunktive könnte/sollte/müsste je Artikel) | Report |
| L9 | Satzanfangs-Echo (gleiches Wort startet 3+ Sätze eines Absatzes) | Report |
| L10 | Zahlenschreibweise Duden (2–12 ausgeschrieben: „3 Tipps"→„drei Tipps"; NIE vor %, €, Euro) | Auto |
| L11 | Werbe-Intensivel („brutal günstig"→„besonders günstig", „sensationell"→„beachtlich"…) | Auto-Kanon |
| L12 | Longsatz-Alarm (>35 Wörter) | Report |

**🛡️ Sabotage-Schutz:** 12 eingefrorene Lektorats-Fälle (inkl. Negativ-Fallen wie
„Spare 3 Euro bleibt Ziffer") prüfen vor jedem Einsatz die Regelmaschine selbst –
Abweichung = Exit 2, keine Zeile wird geschrieben. **Verdrahtung:** Engine Phase 2
(`--fix --ai --new-only`, Lektorat bei der Geburt) + **wöchentliche Archiv-
Gesamtsichtung** im Weekly-Audit (auto-committet). Idempotent (Convergence getestet).

### brand_guard.py – 🔒 Marken-Lock (höchste Stufe)
Sperrt in `data/brand_lock.yaml` enthaltene hugo.toml-Bausteine: Willkommens-Titel/Tagline,
Meta-Description, Affiliate-Disclaimer. **Jede Abweichung wird zurückgerollt.**
Absichtliche Änderung: entweder `hugo.toml` + einmal `python3 scripts/brand_guard.py --set-current`,
oder einfach den Wert in `data/brand_lock.yaml` ändern und commiten – die Automatik folgt.

### affiliate_marketer.py – 🎯 CTA-Routing mit Selbsttest-Batterie (Sabotage-Schutz)
Steuert die 💡-Schnell-Tipp-Box thematisch korrekt (`route_for()` + `DEEP_HINTS`,
Reihenfolge = Spezifität; Register-Gate gegen 404) und retargetet jede falsch
geroutete Box automatisch auf die Ideale-Route. **Sabotage-Schutz:** `run_selftest()`
prüft vor JEDEM Lauf 18 kanonische Routing-Fälle (DSL→dsl, Elementar→hausrat (!),
Depot→tagesgeld, Gas→gas …). Schlägt auch nur einer fehl, bricht der Marketer mit
Exit 2 ab, bevor eine Datei angefasst wird – Mensch oder KI kann das Routing nicht
mehr „aus Versehen" verbiegen.

### affiliate_health.py – 🩺 E2E-Wächter mit Kontrakt + Selbstheilung (haerteste Fassung)
Prueft jede Route **end-to-end**: komplette Redirect-Kette bis zur finalen
Landeseite (nicht nur Tracker-Hop 1!), Endseite < 400, richtige Kategorie per
Keyword-Vertrag (`CONTRACT`, eingefroren), PID-Pins (`pid=80968&aid=18` /
`partner_id=47086&ad_id=15`), Gateway-Drift, CTA-Abdeckung. tarifcheck-WAF-403
(Datacenter-Bots) wird korrekt als erwartbar bewertet.
**Selbstheilung:** tote/falsch geroutete Ziele werden automatisch auf den
sicheren Homepage-Fallback (PID bleibt!) umgebaut, Gateways neu generiert,
Issue an Frank (Label `affiliate-health`). **Sabotage-Schutz:** 14 eingefrorene
Urteils-Faelle testen die `verdict()`-Logik selbst – Abbruch mit Exit 2 vor
jeder Schreibaktion.

---

### sprachkern.py + grammar_check.py + sprachglatt.py – 🧴 Sprach-Politur (offline, ohne API, neu 25.09.2026)

Dauerauftrag (Frank, 25.09.2026): „Sämtliche Blogartikel dauerhaft automatisch mit DeepL Write (kostenlos ohne API nachbauen) oder LanguageTool glätten (kostenlos ohne API nachbauen) und auf Premium-Level einer Profi-Agentur beheben."

**Architektur:**
- `sprachkern.py` – gemeinsamer Kern: Schutzzonen-Maskierung (Code, Links, Shortcodes, HTML, URLs), Case-Erhalt, Regel-Executor mit Identity-Sperre (fix == found = kein Fund), Verifikation vor Schreiben (Link-/Shortcode-/Heading-Zahl konstant, Wortzahl ≥90 %), FM-sicheres Schreiben via `post_utils.join_article`.
- `grammar_check.py` – LanguageTool-Nachbau (Korrektur-Ebene, **komplett offline**, kein `urllib`, kein Netz, kein `api.languagetool.org` mehr). Früher: Online-API mit Exit 2 bei API-Ausfall; jetzt: deterministischer Regelsatz LT1–LT4, Selbsttest hart (Exit 2 = Sabotage).
- `sprachglatt.py` – DeepL-Write-Nachbau (Glätt-Ebene, **komplett offline**, kein `api.deepl.com`). DW1–DW9 Auto-Fix (100 % sicher), V1 Report-only (Sinnrisiko).

**Regeln – jede Regel genau einmal (keine Doppelung mit anderen Guards):**

| ID | Ebene | Beispiel Fehler → Fix | Schutz / Negativ-Falle |
|---|---|---|---|
| LT1 | Grammatik | „wo mit“ → „womit“, „an Hand“ → „anhand“ | „Ich bin da für dich“ bleibt (da für ≠ dafür) |
| LT2 | Grammatik | „im gegensatz“ → „im Gegensatz“, „zu hause“ → „zu Hause“ | Nur Fehler-Kleinschreibung gematcht, korrekte Form kein Fund (Identity-Sperre) |
| LT3 | Grammatik | „seid drei Jahren“ → „seit drei Jahren“, „wieder Erwarten“ → „wider Erwarten“, „vorallem“ → „vor allem“, „wahr nehmen“ → „wahrnehmen“ | „Ihr seid bereit“, „seid dem Kurs gefolgt“, Verb „wieder erwarten“ bleiben |
| LT4 | Grammatik | „ansonten“ → „ansonsten“, „bezeihungsweise“ → „beziehungsweise“ | Whitelist schützt Marken |
| LT5 | Grammatik (Morphologie) | „Dein Schritt-für-Schritt-Anleitung“ → „Deine …“, „die Geld“ → „das Geld“, „einen Konto“ → „ein Konto“ | Beweis aus `data/genus_lexikon.txt`; Auto-Fix nur bei **genau einem** zulässigen Ziel. Relativ-/Demonstrativpronomen, schwache Adjektivdeklination („dem einen Konto“), Komposita mit Leerzeichen, mehrdeutige Genera (der/das Nutzen), gleichlautende Plurale (die Anbieter) und Plural-Dativ bleiben unangetastet |
| LT6 | Grammatik (Kasus) | „mit dein Konto“ → „mit deinem Konto“, „um ein Grad“ → „um einen Grad“ | Kasus kommt aus der Präposition (Dativ-/Akkusativliste), Genus aus dem Lexikon. Wechselpräpositionen (in/an/auf/über …) und Genitivpräpositionen sind **keine** Auslöser |
| DW1 | Glättung | „ist der Meinung, dass“ → „meint, dass“ | „der Meinung des Chefs“ bleibt |
| DW2 | Glättung | „bist in der Lage, Geld zu sparen“ → „kannst Geld sparen“ | Konjugations-Tabelle bin/bist/ist/sind/seid/war/waren → kann/kannst/kann… |
| DW3 | Glättung | „hast die Möglichkeit, zu sparen“ → „kannst sparen“ | „Möglichkeit zum Sparen“ (kein zu-Verb) bleibt |
| DW4 | Glättung | „des Weiteren“ → „Außerdem“ | – |
| DW5 | Glättung | „in Betracht ziehen“ → „erwägen“ | „in Betracht kommen“ bleibt |
| DW6 | Glättung | „eine Entscheidung treffen“ → „entscheiden“ | Mit Pronomen dazwischen nur Vorschlag |
| DW7 | Glättung | „eine Überprüfung vornehmen“ → „überprüfen“ | Kanon (Überprüfung, Anpassung…) |
| DW8 | Glättung | „mit der Folge, dass“ → „sodass“ | – |
| DW9 | Glättung | „findet Anwendung“ → „wird genutzt“ | – |
| V1 | Vorschlag | „im Hinblick auf“, „hinsichtlich“, „eine Vielzahl von“ (Kasus-Falle!), „wegen dem“, „zur Verfügung stellen“, „von Bedeutung sein“, „Es ist möglich, zu“, „trotzdem + Subjekt“, „Es gilt zu beachten, dass“ | **Nur Report**, nie Auto-Fix |

**Bewusst anderswo (keine Doppel-Regeln):**
- Füllphrasen/Intensiv/Pleonasmus/Zahlen = `lektor_guard.py` (L2/L10/L11)
- Fest-Fehler einzigste/daß/seid-Pronomen/Pleonasmen = `hardcases_guard.py` (H1–H9)
- Stil-Messung Passiv/LIX = `stil_guard.py` (S1–S8)
- Rechtschreibung = `spellcheck.py` (Hunspell)

**Verdrahtung:**
- Content-Engine v2 Phase 2: `--selftest` implizit + `--fix --new-only` (nach Spellcheck, vor Casing)
- `hemingway-check.yml`: Mo/Mi/Fr 04:50 UTC – Offline-Kette (LT+DW `--fix` über alle Artikel) und anschließender Hemingway-Lesbarkeitscheck *(seit Audit 30.09. SSOT; der Montags-Cron von `redaktions-politur.yml` und die Sprach-Schritte in `seo-weekly.yml` waren Redundanzen und wurden entfernt; `redaktions-politur.yml` bleibt manueller Notlauf)*

**Aufruf:**
```bash
python3 scripts/grammar_check.py --selftest   # 20 Fälle grün (LT1–LT6)
python3 scripts/sprachglatt.py --selftest     # 12 Fälle grün
python3 scripts/grammar_check.py --fix
python3 scripts/grammar_check.py --fix-titel   # Titel nur bei eindeutigem Beweis
python3 scripts/grammar_check.py --lexikon-pruefen
python3 scripts/sprachglatt.py --fix
```

**Nachtrag 30.10.2026 – Kongruenz (LT5/LT6).** Der Artikel
`2026-10-24-etf-sparplan-…` stand mit „Dein Schritt-für-Schritt-Anleitung“ in
Titel, H1, Cover **und** Pinterest – vier sichtbare Flächen, und alle Wachen
meldeten 0 Funde. Grund: LT1–LT4 prüfen Wendungen, Hunspell kennt keine
Nachbarschaft, die Casing-Wache prüft Groß-/Kleinschreibung. Kongruenz ist
Morphologie und braucht eine Wissensquelle: `data/genus_lexikon.txt`
(730 Oberflächen, 67,4 % Deckung der Artikelwort+Nomen-Stellen). Die Prüfung
liest je Artikelwort alle zulässigen Lesungen (Genus × Numerus × Kasus) und
schreibt nur, wenn genau ein Ziel übrig bleibt; der Titel bleibt
Cover-Marken-Lock (`--fix-titel`), und der Lauf, der ihn heilt, rendert die
Cover danach neu. Governance-Regel **C47** prüft Wache, Lexikon, Reihenfolge
und Test in beide Richtungen. Betriebsanleitung:
[docs/ANLEITUNG-GRAMMATIK-KONGRUENZ.md](ANLEITUNG-GRAMMATIK-KONGRUENZ.md).

**Reports (gitignored):** `GRAMMATIK-REPORT.md`, `.grammar_report.json`, `SPRACHGLATT-REPORT.md`, `.sprachglatt_report.json`
**History (versioniert):** `data/sprachglatt_history.jsonl`

**Tests:** `scripts/tests/test_sprach_politur.py` (23 Fälle: Offline-Vertrag, Schutzzonen, Identity-Falle, Idempotenz, Negativ-Fallen)

---

## 🛡️ Schutzzonen (gelten über allen Guards)

1. **Front-Matter ist SEO-Safe-Zone** (Keywords bleiben; Titel-Semantik geschützt).
2. **URLs/Slugs sind sakrosankt.** Veröffentlichte URLs ändern sich NIE.
3. Code-Fences, Inline-Code, Markdown-Links, Bild-URLs, HTML-Kommentare: unantastbar.
4. Listen-/Zitat-Marker und Überschriften-Hashes bleiben (Inhalt hinter dem Marker wird geprüft).
5. Eigennamen-Whitelists (z. B. „Franks Finanzcheck").
6. **Die FM-Schlussgrenze steht allein.** Geklebte Fences (`---Text`) sind kein
   Eigenbau, sondern ein Defekt: Hugo rendert den Rest zwar als Body, aber
   zeilenweise lesende Wachen werden blind (`park_state.set_field` → still
   `False`, `compound_guard` → 0 statt 1 Fund). Seit 18.09.2026 gilt: Schreiber
   setzen Content-Dateien über `post_utils.join_article` zusammen, die Wache
   `fm_boundary_guard.py` meldet `---Text` als **F6 baukritisch** und trennt die
   Naht mit `--fix` (Naht-SSOT: `post_utils.heal_glued_close`).
7. **Der Kern steht unter Siegel.** Wer eine der gesperrten Kerndateien
   (`data/integrity_lock.json`, Klassen **KRITISCH**/**FEST**) ändert, signiert
   im **selben Commit** neu (`python3 scripts/integrity_guard.py --set-current`)
   — die Herkunft landet als Akte im Lock. Das PR-Gate
   (`.github/workflows/integrity-lock.yml`, `--gate`) prüft das bei jedem Pull
   Request und nennt Reparaturzeile + Herkunft; auf `main` signiert die Engine
   belegten, committeten **FEST**-Drift selbst (`--heal`, mit Commit), während
   **KRITISCH** und nicht committete Laufzeit-Mutationen HARD STOP bleiben
   (Sabotage bleibt eine menschliche Entscheidung). Anlass:
   [Vorfall 19.09.2026](INCIDENT-2026-09-19-integritaets-lock.md) — ein
   vergessener Lock kostete zwei Produktions-Slots (Issue #316).

   Nachgetragen 21.09.2026 (Issue #338, Lehre in
   [docs/LAYOUT-AUTOMATISIERUNG.md § 8](LAYOUT-AUTOMATISIERUNG.md)): #344 hat
   `head.html` geheilt und den Lock nicht mit-signiert — `main` lief aus dem
   Siegel, und weil der Branch-Schutz das Gate nicht verlangt, blieb es
   unbemerkt; der nächste Content-Engine-Lauf wäre im ersten Schritt hart
   gestoppt (kein Artikel, kein Slot, Defizit-Alarm). Deshalb: **`--set-current`
   sagt jetzt, was es zeichnet** (Klasse, Urteil, belegende Commits in der Akte
   + Zeile in `data/integrity_history.jsonl`), und **`unittest discover` prüft
   den ausgelieferten Baum gegen sein Siegel** (`RepoSealTests`) — der Befund
   steht damit dort, wo er vor dem Push gelesen wird, nicht nur im roten Kreuz.
   Nachgetragen 22.09.2026 (Issue #346, Vorfall in
   [docs/INCIDENT-2026-09-22-integritaets-lock-merge.md](INCIDENT-2026-09-22-integritaets-lock-merge.md)):
   Das Siegel ist ein **Maschinen-Artefakt** und wird **niemals gemergt** —
   `merge=binary` in `.gitattributes` verbietet den Text-Zusammenschnitt, und
   bei Konflikt gilt: eine Fassung wählen oder neu signieren. Es ist jetzt
   **selbst prüfbar** (`schema`, `files_sha256`, `prev_sha256`-Kette,
   `audit_start_sha256`) und wird **atomar + rückgelesen** geschrieben; der
   Zustand (`ok`/`ok-legacy`/`beschaedigt`/`chimäre`) ist die **erste** Frage
   jeder Prüfung — ein zerstörtes Siegel heißt nicht „Kerndateien ohne
   Signatur", sondern „keine Aussage möglich". Belegt heilbar per
   `--repair-lock` (Quelle: committeter Stand → lokale Historie → Bergung aus
   dem Artefakt, nur wenn die Map den Baum exakt deckt), automatisch im ersten
   Engine-Schritt (`--heal`). Anlass: ein Merge hat zwei gültige Fassungen zu
   einem kaputten Siegel (Bruchstelle Byte 7.171) verschmolzen; der Kern war
   unversehrt, die Produktion stand trotzdem zweimal — und **beide** Gates
   (Integritäts-Siegel + unittests) waren rot, ohne den Merge aufzuhalten.
   Zusätzlich widerstandsfähig gegen Merge-Konflikte (PR #342): Überschneiden
   sich Zweige dennoch, stellt `--set-current` bzw. `--repair-lock` Baseline
   und Akte automatisch aus Git wieder her, sodass kein Verlust der Signatur-
   Historie eintritt.
8. **Der Pflicht-Check heißt, wie der Branch-Schutz ihn verlangt.** Das PR-Gate
   meldet sich als **`Integritäts-Siegel`**; dieser Name ist ein Vertrag zwischen
   Workflow-Datei und Ruleset (Governance-Regel **C18**: Konstante
   `PFLICHT_CHECK_NAME` = `jobs.lock.name` = Required status check, kein
   `paths`-Filter, kein `if:` am Job, kein `continue-on-error`, nur Leserechte).
   Die Live-Wache `pflichtcheck_guard.py` fragt im Gate selbst, ob `main` den
   Check wirklich verlangt — ein Ruleset ohne Ziel-Zweig schützt nichts (Befund
   vom 19.09.2026: Check `lock`, `include: []`). Umbenennen nur nach
   [Runbook](PFLICHT-CHECK-RUNBOOK.md): Konstante, Workflow und Ruleset im selben
   Atemzug.
   **Lärm-Regel (20.09.2026):** Ist der Vertrag nachweislich nicht erfüllbar —
   Ruleset-Änderung ist Admin-Aufgabe (C15), und das rote Kreuz hielt nie einen
   Merge auf (PR #327 wurde bei `FAILURE` gemergt) — wird er **dokumentiert, nicht
   verschluckt**: `governance_contract.PFLICHT_CHECK_DAUERZUSTAND` legt Zweig,
   Urteil, Belege und Prüffrist fest; die Wache meldet genau diesen Befund als
   BEKANNT (Exit 0, `::warning::`, 🛑 bleibt in Log und Summary) statt als Vorfall.
   Jeder andere Befund, ein neues Ruleset ohne Actions-Bypass, eine abgelaufene
   Frist und eine fehlende Erklärung melden weiter Exit 1; `--strict`
   (`PFLICHTCHECK_STRICT=1`) verschärft auch den bekannten Fall. Das ist die
   Fortsetzung von #206/#272: Ein Befund ohne Besitzer und ohne Schließpfad ist
   Lärm — und Lärm begräbt die echten roten Kreuze.

---

## 🩹 Selbstheilungs-Matrix

| Was schiefgehen kann | Wer heilt es |
|---|---|
| Schwache KI-Antwort → kein Artikel | Engine v2 (3-Ebenen-Fallback) |
| Artikel zu dünn | length_guard (KI-Module, Gate-verifiziert; seit 01.09.2026 R9-Shingle-Check gegen Duplikat-Erzeugung) |
| Neuer Artikel verletzt Verständnis-Regeln (R1/R2/R3/R6/R7/R8) | Verständnis-Gates in content-engine-v2.yml parken ihn als draft (Entwurf statt Publikation); R5-ABSATZ-HART wird vorher deterministisch gesplittet |
| Absätze > 4 Sätze im Bestand | `r5_absatz_splitter.py --apply` (iterativer Satzgrenzen-Split, Abkürzungs-Schutz) |
| Listenpunkte, die in einer Zeile stehen (15.09.2026, als 24. Wache verdrahtet) (Leser sehen Sterne im Fließtext) | `listen_guard.py --fix` L1, mit Wortbeweis und Nachkontrolle – seit 15.09. in der Kette |
| Hold auf einem Entwurf, dessen Ursache längst behoben ist (niemand sieht sie nach) | `requeue_quality_holds.py` neu bewertet quality-score-, Zeichenlänge-, R5-ABSATZ-HART- UND LESBARKEITS-Holds am jeweiligen SSOT → `rearm` in die Kadenz, nie Direkt-Live (15.09.2026; Lesbarkeit 07.10.2026) |
| Flesch < 60 im Entwurf/Reserve-Kandidaten (Lesbarkeits-Gate, #585) – Gate hält, kein Werkzeug hob die Schwelle; der Vorrat stand bei 2/6 | `lesbarkeit_heiler.py`: Stufe A deterministisch (Nahtstellen, Füllphrasen, R5-Split), Stufe B KI-gezielt auf die Silben je Wort, Tor T1–T4 fail-closed (nichts unter der Schwelle wird geschrieben). Deckung gilt nur mit grüner Wirkungsprobe (`--wirkungsprobe`) – Governance-Regel C25 („Deckung heißt Wirkung“, #609) |
| Historie verlustig oder im Mittelteil umgeschrieben (nicht durch W5-Rotation erklärbar) | `history_guard.py` H6 → Exit 2, harte Kette; die Wache heilt nicht, sie nimmt den Befund weg (15.09.2026; Schiebefenster der Rotation ist erlaubt) |
| Fazit im Altbaustil der ersten Schmiede-Generation („Sich gezielt mit dem Thema …“ + „Fang am besten heute an … 💸🚀“, dazu ein Satz der falschen Affiliate-Route) | `fazit_schmiede.py --altlasten` (melden) bzw. `--altlasten --fix` (tauschen); opt-in, nicht in der Kette – nur Sätze mit Formel *und* Aufruf/Emoji, redaktionelle Fazits bleiben |
| Hunspell kennt korrekte Komposita nicht (Rauschen) | `absorb_whitelist.py --apply` (Wort in ≥ 3 Artikeln „unbekannt“ → Whitelist) |
| LanguageTool-API down | grammar_check: Report-Banner „API nicht erreichbar“ + Exit 2 (kein falsch-grün) |
| Titel geändert → Cover alt | check_covers Manifest-Abgleich (--fix) |
| Titel unvollständig (Wortbruch) | safe_title_cut (Vermeidung) + check_titles R5 → publish_gate (Verwurf/Draft) |
| Cover-Text abgeschnitten/veraltete Darstellung | check_covers C4 (--fix rendert neu) + Zeichen-Hard-Wrap/Clamp in generate_covers |
| Kadenz-Verstoß (Off-Day/Über-Max) | cadence_guard --fix (Zurückstufung + Re-Queue; Deploy/Engine/Health) |
| Link zeigt auf eine Seite, die der Build nicht erzeugt (Draft/Zukunfts-
  Zeitstempel/abgelaufen/gelöscht) | Render-Guard in `layouts/_default/_markup/render-link.html` (Ankertext als
  Klartext, Link lebt bei Rückkehr selbst auf) + `draft_link_healer` (entlinkt im
  Inhalt nur noch dauerhaft gelöschte Ziele; SSOT: `post_utils.build_state`) |
| Tagesende unter Mindestziel | `engine_issue.py --deficit` führt den Zustandskanal `engine-deficit`: täglich belegt, Schließung nur durch eigene Messung (Ziel erreicht / Fehltag verbucht), Wiederöffnen nach rotem Schließen – C23 (#608) |
| Kadenz-Gate selbst defekt | cadence_guard --selftest (Exit 2 bricht CI ab) |
| Re-Queue-Flagge verloren → fertig geparkter Post bleibt für immer unsichtbar (Root-Cause von #129) | `cadence_guard.py --fix` ruft `queue_integrity()` (Park-Zustand via `park_state.py`): rearmt `lost`, bereinigt `stale`, respektiert `hold`/`manual`; `--check` meldet es als Fehler |
| bewusste Gate-Hemmung wird vergessen / führt zu Ping-Pong | `publish_gate.py` + `check_uniqueness.py` schreiben ihren Grund (`cadence_grund`) → `hold` wird nie automatisch gefördert, aber ab 7 Tagen im Report markiert (Verlust-Radar) |
| Pinterest-Token läuft ab | pinterest_auth.py (Continuous Refresh, AES) |
| Push-Race zwischen Bots | Rebase-Guards + Concurrency in allen Write-Workflows |
| Bot komplett stumm | bot-watchdog → Issue |
| Website down | uptime-check → Issue (auto-schließend!) |
| Workflow-Fehler | alert-on-failure → Issue (Abdeckung: alle Kern-Workflows) |
| Text-Regelverstoß | die sechs Guards oben (korrigieren selbst) |
| Doctor-Dry-Run schreibt trotzdem (Live-Artikel entlinkt, 63 Deckbilder zum Loeschen vorgemerkt) | `blog_doctor.kinder_args()`: im `--dry-run` wird `--fix` abgezogen, der Doktor-Selbsttest haelt die Regel als Fall fest (14.09.) |
| Leerzeichen um Listen-Marker, um `€`/`%`, zerrissene Domains | `fix_spaces.py` (Regeln A–H; seit 15.09.2026 mit `--selftest` – 40 Fälle, `--selftest`/`--check` sind Trockenlauf, die Bilanz meldet nur echte Änderungen) |
| Prüflauf heilt nebenbei (ein Selbsttest schreibt den Bestand um) | `governance_contract.py` C15 Beweis-Trockenlauf – Nacktheiler müssen `--selftest` trocken führen, `--fix` darf im Selbsttest nicht an Kinder weitergereicht werden |
| Pillar-/Brand-Deckbild als „Phantom“ fehlklassifiziert und von W2 zum `git rm` vorgemerkt | `workspace_guard.py` W2 prueft vor jeder Loeschung `referenzierte_stems()` (content/*.md + hugo.toml) |
| Marken-Text verändert | brand_guard (Lock-Reset) |
| Sperrdatei geändert, Lock nicht mit-signiert (am 18.09.2026 stand die Content-Engine dadurch still) | `integrity_guard.py --gate` im PR (nennen + Reparaturzeile) und `--heal` als erster Engine-Schritt: signiert **nur** versionierten, bytegleich committeten **FEST**-Drift, mit Akte im Lock; KRITISCH und Laufzeit-Mutationen bleiben HARD STOP (19.09.2026, #316) |
| Actions veraltet | Dependabot + Auto-Merge (Patch/Minor auto) |

## 📁 Reports (werden bei Läufen kommittiert)

`LENGTH-REPORT.md` · `DASH-REPORT.md` · `COMPOUND-REPORT.md` · `EMOJI-REPORT.md` ·
`CASING-REPORT.md` · `BRAND-REPORT.md` · `SEO-REPORT.md` · `LAYOUT-REPORT.md` ·
`BOT-STATUS.md` · `ENGINE-STATUS.md` · `PIN-STATUS.md` · `SOCIAL-STATUS.md` ·
`AFFILIATE-REPORT.md` · `BACKLINK-REPORT.md` · `GRAMMATIK-REPORT.md` · `META-REPORT.md` ·\n`CADENCE-GATE-REPORT.md`

## 🛠️ Playbooks (typische Eingriffe)

| Situation | Vorgehen |
|---|---|
| **Neue Regel festnageln** (z. B. neue SEO-Falle) | In `compound_guard.py` / `casing_guard.py` im Regel-Block oben ergänzen. Fertig – ab nächstem Lauf aktiv. |
| Engine manuell anstoßen | Actions → „Content-Engine v2" → Run workflow |
| Selbstheilung pausieren | Workflow im Actions-Tab deaktivieren (Kill-Switch) |
| Guard-False-Positive | Ein melden via Issue; Regel im Skript weicher machen; `HISTORY`-Dateien in `data/` zeigen Verhalten |
| Max. Artikel/Tag ändern | Repo-Variable `MAX_ARTIKEL_PRO_TAG` |
| Wassertemperaturen | `BOT-STATUS.md` / `ENGINE-STATUS.md` jederzeit auf der Repo-Seite sichtbar |

## 🧾 Änderungsjournal (nur Qualitäts-Regelwerk)

- **24.12.2026 (Einstiege gehören der Redaktion):** Keine drei Stunden nach
  dem Merge von #1679 hatte die Automatik alle sieben überarbeiteten Ratgeber
  verändert.
  (1) `keyword_optimizer.py` setzte „{Keyword} im Check:“ vor vier Einstiege und
  das Keyword doppelt vor eine Description. Ursache: Der Vergleich erkannte
  Zusammensetzungen nicht („Gaspreisgarantie“ enthält „Preisgarantie“). Neu:
  Kernwörter ab acht Buchstaben zählen auch am Wortende, und ein fehlendes
  Keyword im ersten Absatz wird **nur gemeldet, nie eingesetzt**. Die Bewertung
  bleibt gleich (174 Artikel verglichen, keine Abweichung). (2) `casing_guard.py`
  schrieb „zwölf raten“ und „zu Fragen“. Neu: `raten` steht in `C12_NOMINAL`,
  und nach „zu“ lässt C15 Wörter stehen, die auch Verb sind (`C15_ZU_INFINITIV`).
  Beide Fälle liegen im Selbsttest. (3) Zwei Testmodule schrieben bei jedem Lauf
  Testzeilen in `data/ki_angebotsprotokoll.jsonl`; zwei gleiche Zeilen hielten
  den Deploy an (#1684). Neu: `KI_ANGEBOTSPROTOKOLL` wird bei jedem Aufruf
  gelesen, nicht nur beim Import.
- **01.10.2026 (Einzigartigkeits-Audit, Issue #490):** Das Duplikat-Audit misst
  ab sofort **Fließtext statt Navigation** und trennt **Veröffentlichtes von
  Entwürfen**. Drei Änderungen, eine Linie — ein Befund zählt nur, wenn er
  wirken kann:
  1. **Interne Link-Ankertexte zählen nicht mehr** (`template_boilerplate.
     strip_internal_link_anchors`, SSOT für `check_uniqueness.py` **und**
     `quality_score.py`). `internal_linker.py` setzt dort per Konstruktion den
     TITEL des Zielartikels; zwei Ratgeber, die denselben Pillar verlinken,
     galten dadurch als Duplikat — die Wache bestrafte korrekte interne
     Verlinkung. Externe Linktexte bleiben in der Messung.
  2. **Befund-Klassen** (`paar_klasse()`): `kritisch` nur **live↔live**,
     Entwürfe (`draft: true`, von Hugo nicht gebaut, in keinem Index) stehen in
     einem eigenen Abschnitt „2b) Entwürfe mit Überlappung“ und bestimmen den
     Exit-Code des Bestands-Audits nicht mehr. Schwelle unverändert:
     `KRITISCH_AB = 5` geteilte 7-Wort-Phrasen.
  3. **C7 GENERATOR-GERÜST** in `content_audit.py` (auto-fixbar): echo-te
     Prompt-Kopfzeilen (`ARTIKEL-TITEL:`, `KEYWORDS:`, `ARTIKEL-TEXT:`) der
     KI-Auffrischung — gefunden in 8 Live-Artikeln. Quelle geschlossen:
     `update_articles.strip_prompt_echo()` + fail-closed in `verify_update()`,
     `news_writer._strip_fences()`; dieselbe Marke (`C7_SCAFFOLD_RE`) in allen
     drei Dateien, kein zweites Muster.
  Neu in der Doktor-Kette (B-Semantik, meldend): `check_uniqueness.py` — der
  Bestand wird damit **täglich** geprüft statt nur im Quartalslauf.
  Bestand bei Inkrafttreten: 61 Artikel, **0 kritische live↔live-Überlappungen**
  (vorher 10 gemeldete, davon 4 Messfehler, 3 Entwürfe, 3 echte Dopplungen; die
  echten sind im selben Commit redaktionell aufgelöst). Regel für Kennzahlen:
  **die Zahl darf überall stehen, der Satz darum muss artikel-eigen sein.**
  Tests: `scripts/tests/test_check_uniqueness.py` (10 Fälle, synthetischer
  Korpus). Details: `EINZIGARTIGKEIT-BESTAND-PREMIUM-2026-10-01.md`.
  **Nachtrag vom selben Tag — Themen-Zwillinge:** Zwei Artikel auf ein
  Hauptkeyword sind kein Formulierungs-, sondern ein Redaktionsproblem;
  Umschreiben versteckt nur den Befund. Verbindlicher Weg ist deshalb
  **zusammenführen statt doppelt veröffentlichen**: die tragenden Passagen
  wandern neu formuliert in den etablierten Artikel (Kanon bleibt die ältere,
  bereits verlinkte URL), interne Links werden umgehängt, und der nie
  veröffentlichte Entwurf wird über `publish_gate.discard_article()`
  zurückgezogen — Bundle plus sämtliche Cover-Varianten, kein Artefakt bleibt
  liegen, die Fassung bleibt in der Git-Historie. Voraussetzung für den
  Rückzug: Der Entwurf taucht in keinem Verteilkanal auf (`pinterest_plan.yaml`,
  `pins_upload.csv`, Newsletter-Stand) — sonst gilt der URL-Schutz und es wird
  weitergeleitet statt gelöscht. Erster Fall: 50-30-20
  (`2026-09-25-die-50-30-20-regel-einfach-erklaert` → `2026-09-11-50-30-20-regel-…`),
  danach **0 Entwurfs-Paare** im Audit.

- **28.09.2026 (Klebe-Artefakte-Premium-Audit):** Dritte Maschinen-Klebe-Klasse
  dauerhaft unter Wache gestellt: **R10-DOPPELWORT** in `textverstaendnis_guard.py`
  (guard-interner Nummernraum R2–R10 — nicht die Ketten-R-Nummern der
  Verständnis-Tabelle oben) erkennt unmittelbare, case-exakte Wortdopplungen
  („Wer seine Gasrechnung **senken senken** will“) sowie die Einschub-Variante
  („… lässt sich die Gasrechnung **senken um bis zu 15 % senken**“) als harte
  Funde. Anlass: Das Lektorat vom 25.09. heilte genau diesen Satz im damaligen
  Slug `…deine-strategie-fuer-den-winter-2026`; beim Rework auf den heutigen
  Slug (`…so-bereitest-du-dich-im-spaetsommer-vor`) überlebte die Dopplung,
  und R2–R9 sahen sie nicht — beide Wörter sind einzeln korrekt geschrieben.
  Präzision (eingefroren im `--selftest`, 12 Sabotage-Fälle): case-exakt
  (Nomen-Verb-Homographen „Konsum-Fallen fallen“ bleiben draußen), reine
  Leerraum-Trennung („kauft, kauft zweimal“, „voll-voll“, „werden, werden“
  bleiben draußen), Relativsatz-Gefüge „…, die die …“ nach Komma erlaubt,
  nur Fließtext („### Kinder“ + Absatz „Kinder haben …“ ist Journal-Muster).
  Seit demselben Audit laufen die Klebe-Regeln (R9/R10, Nested-Links) nicht
  nur über Artikel und Hub-Seiten, sondern über **alle Content-Flächen**
  (Startseite, Pillar-Hubs, Rechts-/Methodik-/Über-/Newsletter-Seiten; neu
  angelegte Seiten rücken automatisch in den Scan). Bestand bei Inkrafttreten:
  52 Artikel + 17 Seiten, 0 harte Klebe-Funde (die zwei Live-Funde des Audits
  sind im selben Commit geheilt). Details:
  `KLEBE-ARTEFAKTE-PREMIUM-2026-09-28.md`.
- **20.09.2026 (Nachtrag zu Regel 8):** Pflicht-Check-Vertrag als
  **Dauerzustand dokumentiert** statt als Dauer-Vorfall (Option B, Frank).
  Bestand: `GET /rules/branches/main` kennt weiterhin keinen
  `required_status_checks` (nur `deletion` + `non_fast_forward` aus #23710849 und
  #23705980), die Reparatur bleibt Admin-Aufgabe, und der Nachweis, dass das Rot
  folgenlos ist, liegt in der Historie: PR #327 ist bei `FAILURE` gemergt. Neu:
  `PFLICHT_CHECK_DAUERZUSTAND` im Governance-Vertrag (Zweig, Urteil, Belege,
  Frist **bis 31.12.2026**), **C18-Zusatzprüfung** auf Vollständigkeit,
  Verdrahtung und Runbook-Rückverweis, weicher Pfad in `pflichtcheck_guard.py`
  (Exit 0 + `::warning::`, 🛑 bleibt lesbar) und sein harter Ausweg `--strict` /
  `PFLICHTCHECK_STRICT=1`. Ein grüner Lauf meldet die Erklärung als überholt und
  verlangt ihren Rückbau. Nicht geändert: der harte Stopp
  (`integrity_guard.py --gate`) — er prüft wie vorher fail-closed. Runbook:
  `docs/PFLICHT-CHECK-RUNBOOK.md`, Abschnitt „Dauerzustand“.
- **20.11.2026 (Nachtrag zu Regel 8 / C18):** Highend-Nachzug zum Dauerzustand.
  Neu belegt: `GET /rules/branches/main` liefert **7 Einträge** aus **drei** aktiven
  Rulesets (#23710849 Lösch-/Force-Push-Schutz, #24247857 „Premium-Schutz für main“
  zusätzlich `required_linear_history`, #23705980 Unveränderlichkeit) – weiterhin
  kein `required_status_checks`, keine `pull_request`-Regel, keine Bypass-Akteure.
  Die Belege in `PFLICHT_CHECK_DAUERZUSTAND` und im Runbook sind auf den lebendigen
  Stand nachgezogen (Alarm-Alterung hätte eine zweite Wahrheit hinterlegt). Die
  **Frist-Wache** (`pflichtcheck_guard.py --frist-report` + Wochen-Governance-Schritt
  `pflichtcheck` im Gate) mahnt ≤ 35 Tage vor Ablauf der Prüffrist 31.12.2026 als
  `AMBER`, bei Ablauf als `RED` – Verlängern bleibt Menschen-Entscheidung, und der
  01.01.2027 kommt nicht mehr als stiller Umschlag. **Die Aktivierung des
  Pflicht-Checks selbst bleibt der separate Admin-Schritt (C15) und wurde nicht
  ausgeführt.** Governance-Vertrag danach: 47 Regeln grün.
- **19.09.2026 (Nachtrag):** Der Pflicht-Check des PR-Gates hieß `lock` (Job-ID
  ohne Anzeigename) und war in einem Ruleset ohne Ziel-Zweig eingetragen —
  `main` war ungeschützt. Jetzt: Job-Anzeigename **`Integritäts-Siegel`** als
  Vertrag (Governance-Regel **C18** friert Name und Form des Pflicht-Checks ein),
  Live-Wache `pflichtcheck_guard.py` als letzter Gate-Schritt (verlangt der
  Branch-Schutz genau diesen Check? — rot mit Diagnose und Reparatur, API-Ausfall
  nur Warnung), Runbook `docs/PFLICHT-CHECK-RUNBOOK.md`. Regel 8 oben.
- **19.09.2026:** Der Integritäts-Lock wurde zur Grenze statt zum Betriebsrisiko
  (Issue #316). Anlass: PR #315 hat sechs gesperrte Skripte geheilt und den Lock
  nicht mit-signiert — die Content-Engine starb am 18.09. in zwei Läufen im
  ersten Schritt, vor jeder Artikelarbeit. Neu: (1) **PR-Gate**
  `.github/workflows/integrity-lock.yml` prüft bei jedem Pull Request auf
  `main` mit `integrity_guard.py --gate` (fail-closed, Herkunft + Reparaturzeile
  im Lauf); (2) **belegte Selbst-Signatur** `--heal` als erster Engine-Schritt —
  signiert ausschließlich versionierten, bytegleich committeten **FEST**-Drift
  und committet die Signatur, während KRITISCH und Laufzeit-Mutationen
  HARD STOP (Exit 3) bleiben; (3) **Akte in jeder Signatur** (`audit` im Lock:
  Commits seit der Vor-Signatur, Klasse, Urteil je Datei) plus `--drift-audit`
  als read-only-Herkunftssicht; (4) Commit-Identität wird direkt nach dem
  Checkout gesetzt (der `!cancelled()`-Commit-Schritt scheiterte sonst ohne
  Identität, wenn frühe Phasen abbrachen). Schutzzone 7 neu. Der Guard steht
  im `GUARDS`-Minimum (C6) und beweist in `--selftest` an einem echten
  Mini-Repo Klassifikation, Signatur-Regel und Konvergenz — schreibfrei (C15);
  18 Regressionstests. Details: `docs/INCIDENT-2026-09-19-integritaets-lock.md`.
- **18.09.2026:** FM-Klebefugen dauerhaft geschlossen (Folge-Befund 5 des
  Gate-Vorfalls). Die Schlussgrenze klebte in 13 Dateien (9 live) am ersten
  Absatz; zwei Produzenten sind per Git-Blame belegt (`keyword_optimizer`:
  `body.split("\n\n")` verlor den führenden Umbruch — 9 Dateien, `6c772fd`;
  `redaktions_standard`: gestrippte KI-Antwort in `parts[2]` — 4 Dateien,
  `7b51187`/`37c1b3d`/`a261d64`, inkl. live sichtbarem Prompt-Gerüst
  „TITEL:/ARTIKEL:"). Neu: Naht-SSOT in `post_utils` (`split_article`,
  `join_article`, `glued_close`, `strip_generator_scaffolding`,
  `heal_glued_close`), 27 Schreiber darauf umgestellt, Regel **F6** in
  `fm_boundary_guard.py` (ohne `--fix` Exit 1, mit `--fix` bytegleiche
  Naht-Heilung), 5 Regressionstests, Wache im GUARDS-Minimum. Schutzzone 6
  neu gefasst (vorher: „geklebte Fences sind Eigenbau").
- **15.09.2026:** Rückweg in die Kadenz, Fazit-Schmiede, Linkdichte, zwei Gate-Korrekturen.
  (1) Die durch die blockierte Kette verursachten Qualitäts-Abstufungen wurden nicht per
  Hand zurückgedreht, sondern über `park_state.rearm()` mit Begründung und `cadence_wait`
  in die Kadenz zurückgeholt (9 × `queue`, 2 × `hold`; `draft` bleibt, solange die Ursache
  steht). (2) `fazit_schmiede.py` lieferte für neun Artikel denselben Fremd-Absatz
  („Kfz‑Versicherung …“) – Ursache: `route_for()` schnüffelte in den ersten 1200 Zeichen
  des Einleitungsfließtexts statt im Titel. Neu: Titelfenster vor dem Intro-Sniff, plus
  Selbsttest-Fall „Gateway schlägt Intro“. Die neun Absätze sind von Hand nachgeschrieben
  (Zahlen aus dem Artikel), die generatorseitigen Standardsätze sind ent-formularisiert.
  (3) Frugalismus-Cluster umbenannt (3 live + 1 Entwurf, Slugs unverändert), `pin_title`
  entwirrt, fehlende `kurzantwort` ergänzt; R5-Phantome in `check_titles.py` bereinigt.
  (4) Linkdichte erst redaktionell gehoben, dann dedupliziert: `internal_linker.py --apply`
  (12 Links, Anker von Hand geprüft) + 4 Inline-Links + 5 Weiterlesen-Zeilen mit lebenden
  Zielen, danach `link_density_guard --fix` (38 Ziel-Duplikate). Korridor 76 % → 100 %,
  unterversorgt 11 → 0, überladen 1 → 0. Nebenbefunde repariert: Markdown-Links in
  `tags`/`keywords` eines WLAN-Artikels, an `**Weiterlesen:**` geklebte `**Lesetipp:**`-Zeilen.
  (5) **Rücknahme eines gemeldeten Befunds.** Ich hatte „`spam_guard` und `stil_guard`
  schreiben ihre Historie zu, statt anzuhängen“ diagnostiziert und als Fund gemeldet.
  Das war falsch – ich hatte einen Diff-Hunk-Header gelesen statt die Dateien selbst. Beide Skripte hängen korrekt an (`spam_guard.py:189`,
  `stil_guard.py:287`). Der Schwund ist die **dokumentierte W5-Rotation** in
  `workspace_guard.py`: jede `data/*_history.jsonl` über `HIST_MAX_LINES = 400` wird auf
  die neuesten 400 Zeilen gestutzt (Zeile 1894 → 400 bei `spam_history.jsonl`). Wer einen
  Befund nicht an der Quelle prüft, meldet Geister.
  (6) Neu am Regelwerk: `fazit_schmiede.py --altlasten` meldet und heilt den Altbaustil der
  ersten Generation – auf Satzebene, damit dazwischenstehender Redaktionstext überlebt, und
  gegen die Titel-Verstümmelung `^[0-9-\s.]+` (die fraß „50-30-20-Regel“ zu „Regel“).
  Bewusst opt-in: Maschinentext in Artikeln darf kein Selbstläufer der Kette werden. Für
  die 11 betroffenen Beiträge gilt der Modus als Struktur-Untergrenze; der Mittelsatz ist
  je Artikel redaktionell nach dessen eigenen Zahlen gefasst (200–2.500 €, 5–15 %,
  10–15 % bei 12 Cent/kWh, Dispo 8–14 % gegen Tagesgeld, 80–150 € Standby, 30–80 €
  Repeater gegen 150–400 € Mesh, 6–8 Wochen und 10–15 % bei Flugtickets).
  (7) Schema-Gate: S3 akzeptiert `wordCount` jetzt auch in Fließkomma-Schreibweise
  („2000.0“), weil Hugo gecachte Seitenwerte so liefert – die Bildmaß-Regel derselben
  Wache tat das längst, und eine Wache, die strenger ist als ihr eigener Nachbarbefund,
  meldet Phantome auf Live-Seiten. Text statt Zahl, Null, Negative und gebrochene Werte
  melden weiterhin (Selbsttest 9b/9c/9d). Auslöser: ein Live-Artikel, dessen Wortzahl nach
  der Fazit-Kur genau 2000 betrug.
  (8) `history_guard.py` bekommt **H6 VERLUSTPRÜFUNG (rotation-bewusst)**: Vergleich
  Arbeitstree gegen den letzten Commit-Stand (HEAD, sonst Index). Anhängen erlaubt;
  Schrumpfen nur, wenn es exakt die W5-Rotation ist (länger als die Kapazität, erhalten
  bleibt der schwanzidentische Teil) – dann gilt es als erlaubt und wird als Rotation
  ausgewiesen. Umschreiben im Mittelteil oder Verlust unter die Kapazität: Exit 2. Die
  Kapazität liest die Wache aus `workspace_guard.py` aus und meldet Auseinanderlaufen der
  beiden Werte. Ohne Git-Baseline (flacher Klon, fehlendes Blob) schweigt H6 – eine Wache,
  die im Zweifel rot meldet, macht ihren Bericht unbrauchbar. Bewiesen an drei
  Selbsttest-Fällen plus Probe am Live-Korpus: mittig umgeschrieben → Exit 2, auf 2
  Zeilen gestutzt → Exit 2, normal angehängt → grün.
  (9) Die zwei am längsten liegenden `hold`-Artikel (`finanzielle-freiheit`, `flugtickets`) standen
  seit 07.09. wegen „publish-gate: Zeichenlänge nicht bestanden“ – eine Ursache, die seit ihrer
  Setzung niemand mehr nachsieht: `check_length.py` überspringt Entwürfe (`draft: true`
  → continue) und `publish_gate` prüft nur Kandidaten des heutigen Datums. Beide messen
  inzwischen 14.107 bzw. 17.276 Zeichen. `requeue_quality_holds.py` kennt jetzt diese
  zweite Klasse und misst sie am Length-SSOT nach (Selbsttest: 2000 Wörter → zu kurz,
  2600 → reif, 30000 → zu lang); reif heißt: `rearm`, also Kadenz plus voller
  Gate-Durchlauf, niemals Direkt-Live. Vorher redaktionell nachgearbeitet: geleimte
  Aufzählungen ausgeleimt (7), 21 Zeilen gerade Anführungszeichen auf deutsche gesetzt,
  9 klebende Überschriften gelöst, Ich/Du-Verlust in einer Anekdote berichtigt, ein
  irreführender Gas-Link in einem Flug-Artikel entfernt, ein doppeltes Fehler-Kapitel
  umbenannt, zwei Kurzantworten auf die belegten Zahlen des Textes zurückgeholt
  („mindestens 20 %“ und „10–15 %“ standen so nie im Körper), Fazits auf Hausstruktur,
  `social_posted: true` auf zwei nie geposteten Entwürfen zurückgesetzt (der Schalter
  wäre nach dem Publish als „bereits gepostet“ gelesen worden).
  (9b) Produktions-Wache #286 (14.09.: 1/2 LIVE, 11 Holds) war dieselbe
  Bauklasse für `R5-ABSATZ-HART`: der Splitter existierte, aber nicht jeder
  Freigabepfad konnte ihn schreiben. Jetzt exportiert `r5_absatz_splitter.py`
  einen in-memory-Heiler, `publish_gate.py` nutzt ihn als letzte Linie vor der
  harten Textverständnisprüfung, `publication_release.accept_candidate()` heilt
  Re-Queue/Reserve-Kandidaten **vor** dem STRICT-Dry-Run-Gate (mit Snapshot-
  Rückbau bei Ablehnung), und `requeue_quality_holds.py` hebt reparierte
  R5-Holds nur nach Gegenprüfung mit `textverstaendnis_guard.py` wieder in die
  Re-Queue. Ergebnis: heilbarer Absatzfehler = Satzgrenzen-Split + voller
  Gate-Durchlauf, nie Dauer-Hold und nie ungeprüft live.
  Im übrigen Bestand:
  nach dem Einmal-Suchlauf 9 Artikel / 26 Punkte – die Wache misst strenger und
  vollständiger (Task-Listen `- [ ] …` mitzählend, Mathe-Zeilen verwerfend):
  **11 Artikel, 40 Zeilen, 41 Punkte, 8 live**. Bewusst keine Flächenheilkur in diesem
  Schritt – die Zeilen stehen auf Live-Seiten und brauchen eine eigene, selbstgetestete
  Wache statt eines Einmal-Skripts (Punkt 10).
  (10) Neu am Regelwerk: `listen_guard.py` – **L1 GELEIMTER PUNKT** (heilbar) und
  **L2 MARKER-STIL JE EBENE** (heilbar), als 24. Wache in der Doktor-Kette (Phase A-Text,
  `--fix` nur im scharfen Lauf). L1 schneidet eine Listenzeile an jedem Marker ab, der
  nach einem Satzzeichen folgt – der Schnitt liegt VOR dem Marker, darum kann der Splitter
  kein Zeichen erfinden und keinen Marker verlieren (Genau das war der Fehler, den der
  Hold-Lauf vom 15.09. zweimal baute). Mathe (`- 40 Watt * 24 Stunden`) und Preisstufen
  (`ab 1. - 5 %`) bleiben Ruhe, weil nach dem Marker kein listenüblicher Anfang steht.
  L2 lernte aus dem ersten Entwurf: `* außen / - darin` ist korrektes Markdown, kein
  Befund – verglichen wird nur innerhalb derselben Einrückungsstufe, Ziel ist die Mehrheit
  der Stufe, bei Gleichstand der erste Eintrag (Autorenwille; der Bestand führt beide
  Kugeln gleichwertig: 320 `-` gegen 240 `*`). Jede Heilung muss den **Wortbeweis**
  bestehen (Wortfolge unverändert, bei L2 höchstens die Marker), sonst wird gemeldet und
  nichts geschrieben; nach dem Schreiben prüft die Wache erneut. 40 Befunde in 11 Artikeln
  geheilt, zweiter Lauf: 0. Nebenbei ein verwaistes `**` ohne Öffner auf einer Live-Seite
  entfernt (renderte literal – dasselbe Muster wie die einzelne Klammer im CTA-Kasten).
  (11) H6 musste nachgezogen werden, und zwar an der Regel, nicht an der Historie: Der
  erste Kettenlauf meldete `stil_history.jsonl` als „umgeschrieben“. Tatsächlich stand die
  Datei bereits auf der Kapazität, Rotation und Anhängen verschieben dort nur das Fenster
  (400 → 400: vorne fällt eine Zeile, hinten kommt eine). H6 vergleicht deshalb jetzt die
  längste Überlappung von Alt- und Neu-Bestand und lässt das Schiebefenster zu, wenn das
  Ergebnis die Kapazität füllt und vor der Rotation die Kapazität überschritten war.
  Eingefrorener Fall `schiebefenster` im Selbsttest (14 Fälle), Gegenproben am echten
  Korpus: 400 → 400 mit Anhang → 🟢, 400 → 398 ohne Anhang → 🛑 Exit 2.
  (12) Falle im Doktor selbst gefunden, beim Belegholen für (10): `blog_doctor.py --selftest`
  war kein reiner Beweis – `main()` führt nach dem Selbsttest die ganze Kette aus, und die
  Trockenregel kannte nur `--dry-run`. Der Selbsttest-Lauf lief also als VISIT und hat dabei
  10 Live-Artikel umgeschrieben (`unit_guard`: NBSP vor `€`, `dash_guard`: Gedankenstriche in
  Zahlbereichen – inhaltlich korrekte Hausregeln, aber zur unrechten Zeit und von einer
  Abfrage, die nur nach einem Beweis fragte). Neu: `trocken(argv)` gilt für `--dry-run`
  UND `--selftest`; der Bericht weist den Modus aus, und drei Selbsttest-Fälle verbieten
  jetzt, dass einem Wache im Selbsttest-Lauf `--fix` weitergereicht wird. Die 10 Zeilen
  bleiben im Bestand – sie sind idempotent und wären beim nächsten scharfen Lauf dieselben.
  (13) Nach (12) die Frage nach der Familie: Wo heilt im Haus ein Aufruf, der nur zur
  Prüfung bestellt war? Grundwahrheit empirisch statt statisch geholt – alle 165 Skripte
  von `scripts/` nackt und mit `--selftest` durch eine Arbeitskopie, als Änderung zählt nur
  `content/`, `layouts/`, `assets/`, `static/`: genau EIN Treffer, `fix_spaces.py`
  (4 Artikel, Marker-Doppelleerzeichen `*  ` → `* `). Ein statisches Zählen der Heil-Schalter
  (72 als riskant gemeldet) war wertlos, weil im Haus --fix, --apply, --live und ein
  handgeschriebenes „--fix in argv“ nebeneinander stehen; die Laufzeit-Kopie ist der Beweis,
  die Zählung war Rauschen. Der Default wird NICHT umgedreht – content-engine-v2.yml und
  seo-weekly.yml rufen den nackten Aufruf als Heiler auf, und ein Prüf-Default wäre der
  Wegfall der Regel, nicht ihre Härtung (Workflows sind für Agenten ohnehin tabu).
  Stattdessen: `fix_spaces.py` hat jetzt einen echten `--selftest` – 20 Paare, jede Regel
  A–H plus der Beweis, was sie verschont (Hard-Break am Zeilenende, z. B., 18.000, 3,5,
  www.example.de, „die Stadt. de“, Tabellen-, Inline-Code- und Blockquote-Zeilen), je ein
  Idempotenz-Fall darunter, und `--selftest` gilt wie `--check` als Trockenlauf. Der
  Selbsttest fand im Anlauf sofort einen echten Defekt: re.subn zählt auch Ersetzungen, die
  den Text so lassen, wie er steht – Regel F traf das von ihr selbst gesetzte NBSP erneut.
  Gemeldet waren 869 Korrekturen in 57 Dateien, geschrieben wurden 53 Umschreibungen ohne
  ein einziges anderes Zeichen. Bilanz jetzt: gemeldet wird nur, was eine Zeile wirklich
  verändert – ehrlich sind es 8 Korrekturen in 4 Artikeln, Wortbeweis 6878 → 6878 über
  alle vier. Dauerhaft im Vertrag: **C15 Beweis-Trockenlauf** mit drei Klauseln
  (registrierte Nacktheiler brauchen einen trockenen `--selftest`, jeder Workflow-
  Nacktaufruf eines `fix_*`-Skripts muss einen Beweispfad ausweisen, ein Kettenleiter darf
  `--fix` im eigenen Selbsttest nicht an seine Kinder weitergeben), vier Kunstbefunden im
  Vertrags-Selbsttest – und beide Altstände laufen ihm nachweislich auf:
  `HEAD:scripts/fix_spaces.py` und `HEAD~1:scripts/blog_doctor.py` werden gefunden, der
  aktuelle Stand bleibt still.
  Lehre: Ein Werkzeug, das „nur prüfen" verspricht, muss das auch gegen seine eigene
  Aufrufreihenfolge verteidigen.
- **14.09.2026:** Doktor-Kette wieder in Betrieb – und die zwei Defekte
  repariert, die ihr Stillstand verdeckt hatte. Der Integritaets-Lock zeigte auf
  einen Commit (f0078db), der auf GitHub nicht mehr existiert; damit stoppte jede
  Visite seit 12.09. an Wache 1 und 22 von 23 Heilungen liefen nie. Nach Sichtung
  der drei offenen Abweichungen (Encoding-Fix, Design-Rollout – beide laengst live)
  und neuer Signatur (42 Dateien) lief die Kette erstmals durch. Dabei zeigte sich:
  (1) `blog_doctor.py --dry-run` war nicht schreibfrei. Es haengte nur `--dry-run`
  an, Wachen ohne dieses Flag (`link_density_guard`, `casing_guard`) schrieben
  trotzdem, und `workspace_guard` war vom Flag ausdruecklich ausgenommen – ein
  Dry-Run entlinkte Live-Artikel und merkte 63 Deckbilder zum `git rm` vor. Neu:
  `kinder_args()` zieht im Dry-Run `--fix` ab; der Doktor-Selbsttest prueft das
  fuer jede Kette-Wache. (2) `workspace_guard.py` W2 glich Cover-Namen nur mit
  Artikel-Ordner-Namen ab: `pillar-*.jpg`, `brand-franksfinanzcheck.jpg` und Cover
  von Einzeldatei-Posts galten als „Phantom“, obwohl content/*.md und hugo.toml sie
  referenzieren. Neu: `referenzierte_stems()` vor jeder Loeschung, plus
  Selbsttest-Faelle „waise-referenz“. Fund auf heutigem Stand: 63 → 0.
- **09.09.2026:** Casing-Bund auf C1–C17 + T1 erweitert: gemeinsamer
  Marken-/Tag-Kanon, Satzanfangs- und Einheiten-Schutz, sichere
  HeadGlue-Trennung, C16-Fettdruck- und C17-Komposita-Entscheider.
  Sichtbare Linklabels werden geheilt, Linkziele/Slugs bleiben unverändert.
  Der Report zählt die gesamte gescannte Wortbasis statt nur Fund-Dateien.
- **02.09.2026:** REDAKTIONS-STANDARD Capital · WirtschaftsWoche · DIE ZEIT
  (Frank-Auftrag: „Blogautomatik dauerhaft auf deren Niveau“). Recherche
  der Online-Methoden der drei Redaktionen
  (`REDAKTIONS-STANDARD-CAPITAL-WIWO-ZEIT.md`, Quellen verlinkt) und
  Übertragung in 8 automatisch geprüfte Regeln RS1–RS8 in der neuen
  Wache `scripts/redaktions_standard.py`:
  RS1 „Das Wichtigste in Kürze“-Box (ZEIT-Artikelzusammenfassung),
  RS2 ≥ 2 Frage-H2 (Capital-erklärt), RS3 Faustregel (Capital),
  RS4 nummerierte Schrittfolge (ZEIT-Tipplisten/Dossiers),
  RS5 Zahlen-Ehrlichkeit – harte Zahlen nur mit Einordnung
  (WiWo-Verifikation), RS6 keine Phantom-Quellen „laut einer Studie“
  (WiWo/Pressekodex), RS7 Byline+erfahrung (E-E-A-T),
  RS8 Korrektur-Transparenz (Korrektur-Box im Layout + Log
  `data/korrekturen.yaml`, WiWo-Korrektur-Prinzip). Sabotage-Schutz:
  22 eingefrorene Selbsttest-Fälle inkl. Heil-Verifikation
  (Linkziele byte-identisch, H2-Anzahl stabil, Länge ≥ 90 %,
  Frontmatter unangetastet, Idempotenz); Circuit-Breaker bei > 3
  harten Funden. Verdrahtung dauerhaft: Content-Engine v2 Phase 2
  (`--fix --ai --new-only` + `--gate --new-only` → harte Funde =
  Entwurf statt Publikation), Blog-Doktor-Kette (täglich), SEO-Weekly
  (`--fix --ai --backlog 3` = Bestands-Retrofit), Generation-Prompts
  in `generate_drafts.py` (Pflicht-Module + Zahlen-/Quellen-Regeln).
  Report: `REDAKTIONS-STANDARD-REPORT.md`, Historie:
  `data/redaktions_standard_history.jsonl`. Erst-Befund Bestand:
  25/25 Artikeln fehlen Kürze-Box/Faustregel u. a. – der Retrofit hebt
  die Flotte wöchentlich (Backlog 3) auf Standard.
- **31.08.2026 (3):** PARK-ZUSTAND digitalisiert – Root-Cause der
  Kadenz-Nebenwirkungen (Folge #129, Premium-Level). Vorher war
  `draft: true` ohne `cadence_wait` MEHRDEUTIG: manueller Entwurf, bewusste
  Gate-Hemmung oder verlorene Flagge – für die Automatik nicht
  unterscheidbar. Folge: vier fertige Artikel lagen dauerhaft unsichtbar im
  Bestand (heute 1 statt 2–3 Live-Artikel), und ihre fehlenden URLs waren
  genau die defekten internen Links aus #129.
  NEU: `scripts/park_state.py` ist die einzige Stelle, die
  `draft`/`cadence_wait`/`cadence_demoted`/`cadence_grund` schreibt, und
  jeder Griff nennt einen Grund:
    - `park()`   → Kadenz: draft + Re-Queue (automatisch förderbar)
    - `hold()`   → publish_gate/check_uniqueness: draft + Grund, KEINE
                   Re-Queue (menschliche Korrektur nötig) – verhindert das
                   Ping-Pong „Gates halten → Kadenz fördert erneut"
    - `release()`→ Promotion: draft:false UND alle Park-Felder weg
                   (sonst sieht jede saubere Promotion später „lost" aus)
    - `rearm()`  → repariert `lost`, ohne `draft` oder den Body anzufassen;
                   das ursprüngliche `cadence_demoted`-Datum bleibt
                   (ehrliches Wartealter im Report)
  `cadence_guard.py` bekommt `queue_integrity()` (in `--fix` + `--requeue`
  aktiv, eigener Modus `--integrity` für Wartung ohne Promotion) und meldet
  im Report die Zustandspalette inkl. Verlust-Radar ab `HOLD_WARN_TAGE=7`.
  `--check` exitet 1, wenn verlorene Flaggen gefunden werden – „alles grün"
  ist jetzt nur noch möglich, wenn wirklich nichts im Verborgenen liegt.
  Selbsttest: 7 → 20 Prüfstellen (Off-Day, Over-Cap, Re-Queue, Draft-Schutz,
  die fünf Park-Zustände queue/hold/manual/lost/stale, Idempotenz,
  Body-Schutz, Promotion-Hygiene).
  Nebenbefund der breiteren stale-Regel (reicht `cadence_wait` alone würde sie
  nie sehen): 3 live-Artikel trugen noch `cadence_demoted` von der
  26.08.-Demotion – Rest einer Promotion, über `park_state.clean_stale()`
  entfernt (1 Zeile je Post, `draft: false` unangetastet). Und die
  manuelle Freigabe (`publish.py`) datierte nur `date: JJJJ-MM-TT` um – bei
  Vollzeitstempeln blieb das Datum stehen, ein Zukunfts-Datum hätte den
  Artikel trotz Freigabe unsichtbar gemacht (wieder der #129-Zustand); jetzt
  Re-Dating auf heute + `release()` über denselben Owner.

- **31.08.2026 (2):** Defekte interne Links nach Kadenz-Zurückstufung –
  Root-Cause-Schicht (Issue #129). Die Kadenz-Wache stuft Over-Capacity-Posts
  auf `draft: true` zurück; ihre URLs fallen aus dem Build, aber Links in
  Ratgebern/Artikeln blieben stehen → 404 + rotes Gate. Der Draft-Link-Heiler
  entlinkte daraufhin IM MARKDOWN – und genau das war die Schwachstelle:
  Jeder Hin-und-Her-Promotion hat kuratierte Listen dauerhaft ausgedünnt
  (Fund: „Cluster-Reihenfolge" in content/pillar/*, Einträge nur noch als
  Resttext). Außerdem verglichen Heiler UND internal_linker „Zukunfts-Post"
  nur auf TAG-Genauigkeit, Hugo vergleicht den ZEITSTEMPEL (buildFuture=false)
  → ein heute 18:00 terminierter Post galt „live", der 03:15-Build baute ihn
  nicht. NEU, in dieser Reihenfolge:
  1. SSOT `post_utils.build_state()`/`parse_hugo_time()` – Build-Teilnahme
     exakt nach hugo.toml (draft · Zukunfts-Zeitstempel · Ablauf-Datum).
  2. Render-Guard in `layouts/_default/_markup/render-link.html`: Links auf
     Nicht-Build-Ziele werden zur Laufzeit zu Klartext (Ankertext 1:1, kein
     Content-Verlust, Link kommt von selbst zurück). Gilt für einsegmentige
     /posts/- und /pillar/-Ziele; /go/ und Paginierung bleiben unberührt.
  3. `draft_link_healer.py` heilt damit nur noch DAUERHAFT tote Ziele
     (Datei weg) und meldet transiente; `--strict` reaktiviert das
     Altverhalten. `internal_linker.py` bietet nur noch Build-Ziele an.
  4. 5 am 31.08. entlinkte Ratgeber-/Artikel-Links wieder hergestellt.
  Selbsttest: 11 Fälle (inkl. Zeitstempel-Präzision + Konvergenz).
  Beweis: Build gegen Head – Link-Inventar byte-identisch außer dem einen
  toten Link; `check_internal_links.sh` 1869 Links / 0 defekt.

- **31.08.2026:** Premium-Zeichenlänge Google + Pinterest dauerhaft verdrahtet.
  SSOT `scripts/length_policy.py`: Posts Floor 10.000 / Optimum 12.000–18.000,
  Pillar Floor 12.000 / Optimum 15.000–32.000. Engine-Prompt 1.500–2.200 Wörter
  (statt 800–1.200), Groq/Gemini `max_tokens` 6.000, Profi-Gate ≥ 1.400 Wörter
  und ≥ 10.000 Zeichen, 5 H2 + 4 FAQ. `length_guard` heilt unter dem Floor
  (nicht erst unter 7.500). Verdrahtung: Content-Engine Phase 2, Blog-Health
  (täglich Backlog 3), SEO-Weekly (Backlog 5), Blog-Doktor-Kette, Publish-Gate
  (`check_length.py`). Pinterest Pin-Description-Minimum 220 Zeichen.
  Workflow-Verdrahtung (Health täglich Backlog 3, Engine `--scope all`,
  SEO-Weekly Backlog 5): `patches/premium-length-2026-08-31-workflows.patch`
  (einmalig anwenden, braucht `workflows`-Recht).

- **27.08.2026:** `heading_guard.py` neu – Überschriften-Hygiene H1–H3
  (Anlass: Live-Befund „Fazit:<br> Ein 30-Minuten-Vergleich“, TOC-Artefakt
  „Fazit:\\ Ein“). Heilt `<br>` in Überschriften anker-stabil (Goldmark-
  Slug vor/nach als Beweis; Block, wenn Anker kollabieren würde).
  Erstheilung: 101 Überschriften / 32 Dateien / 0 blockiert.
  Wired: Doktor-Kette Phase A (erste Text-Wache), Blog-Health-Wache
  (täglich, integriert in `blog_health_gate.py` inkl. Sabotage-Stop),
  Engine via Doktor `--new-only`; Deploy-Gate als Patch bereit
  (`patches/heading-gate-2026-08-27-workflows.patch`).
  `--selftest` mit 10 eingefrorenen Fällen (Exit 2 = Sabotage-Stop).
  Nebenbehebung: `blog_health_gate.py --dry-run` Selbsttest-Falle
  (Heillogik schrieb im Dry-Run nie → Selbsttest scheiterte) behoben –
  Selbsttest testet jetzt auf TEMP-Dateien beweisbar echt.
- **26.08.2026:** Hartes Vor-Veröffentlichungs-Gate + Selbstheilung für
  die DAUERVORGABEN: (1) `cadence_guard.py` neu –
  Kadenz-Wache (Mo/Mi/Fr, 2–3/Tag, Frontmatter-Datum als Single Source
  of Truth) mit `--selftest` (CI-Abort), `--fix` (Zurückstufung +
  Re-Queue, nie Datenverlust) und `CADENCE-GATE-REPORT.md`; wired in
  Deploy-Gate (vor Hugo-Build), Content-Engine v2 (Phase 0.5 vor jedem
  Slot), Blog-Health-Wache (täglich). (2) `publish_gate.py`: 5. harte
  Prüfung „Cover-Text-Komplettheit“ (R5) + Kandidaten zählen jetzt auch
  Frontmatter-Datum = heute (Re-Queue-Promotion); neuer R5-Titel →
  Verwurf, Re-Queue → draft. (3) `publish.py`: Routine-Block für
  manuelle Freigaben (Notfall `--force-cadence`/`FORCE_PUBLISH_ANY_DAY=1`),
  Re-Dating auf den Freigabetag. (4) `post_utils.safe_title_cut()` –
  zentrale Wortgrenzen-Kürzung ersetzt alle harten `[:60]`-Slices
  (meta_optimizer, engine_generate); Ursache der 6 unvollständigen
  Cover-Texte behoben. (5) `check_covers.py` C4: 1:1-Render-Nachbau
  prüft jedes Cover auf vollständigen Titel-Text; `generate_covers.py`
  mit Zeichen-Hard-Wrap + Y-Start-Clamp (absolute Clip-Sicherheit).
  (6) `engine_issue.py --deficit` (Phase 6): auto-schließendes Issue
  bei unter Tagesminimum. Beleg-Lauf: 7 Verstöße geheilt (5 Off-Day +
  2 Over-Cap) → 18 live, exakt 2–3/Tag; 6 Titel repariert, 6 Covers
  neu gerendert, alle Gates grün.

- **11.08.2026 (15):** L14 Unidiom-Fangsatz (Frank-Fund „Jahresetag"):
  Holzrige KI-Komposita-Neubildungen bekommen einen Kanon (auto-fix,
  Fall-kontrolliert) – Pflege nur in L14_KANON (lektor_guard.py). Neu
  geborene Faelle meldet das Compound-Radar, Aufnahme hier durch
  Redaktion. Selbsttest nun 16 Faelle.
- **12.08.2026 (5):** Marken-Band statt Punktewand (Frank: „Die Punkte
  im Hintergrund stoeren"). Neues Footer-Design: tiefes Emerald-Band +
  goldene Fuehrungslinie + „FranksFinanz" weiss + „check" gold. 77 Covers
  neu. C2-Gate-Verifikation: Brand-Staerke jetzt 0.034 gold-Pixel-Anteil
  (vorher 0.0645 Chip-Rahmen) - beide Designs beat die Schwelle seit
  check_covers 2x sicher. Integritaets-Siegel inkl. generate_covers.py
  + check_covers.py neu gelockt (18 Dateien). Aenderungen am Marken-Look
  verlangen jetzt --set-current (siehe ANLEITUNG).
- **12.08.2026 (4):** Profi-Affiliate-Rundgang abgeschlossen (Frank):
      AM7 Mid-CTA eingefuehrt (In-Text-CTA nach Wort-Mitte, C24-rule inklusive),
      integrity_guard.py als SHA-256-Siegelschloss ueber 16 Kerndateien
      (Kritisch=fest stopft, Fest=meldet Sichtung), Deploy-Preflight gegen
      Merge-Marker erweitert (nie wieder roter Build wegen '<'), blog_doctor
      auf 13 Wachen inkl. Lock. (Die damals offene Reichweitenmessung wurde
      am 11.10.2026 ersatzlos entfernt.)
- **12.08.2026 (4):** Brand-Chip auf Covern (Frank: „Markenname nicht
  scharf genug abgebildet"): gold-gerahmter Chip, weisser Text + goldener
  „check"-Ausweis (44 px Inter Bold), Punkte nie mehr in der Textzone.
  check_covers.py C2: Brand-Staerke pro Cover pixelbeweis-bar (0,0645 vs.
  0,002 bei leerem Band) + Selbstheilung per --slug --force-Regen. Alle 77
  Covers neu, Integritaets-Lock neu signiert.
- **12.08.2026 (3):** Der Merge-Marker-Vorfall (Deploy-Todestuetze): Die
  Engine-Kettenliessen ungelöste „<<<<<<< HEAD” in mehrere die Artikelfronts.
  W7 Marker-Jaeger in workspace_guard.py (findet + heilt mit material-
  Mehrheitswahl, dokumentiert). Deploy buildet wieder. Zusatz verteilt:
      spellcheck Whitelist +69 (Marke, Schufa, SEPA, Broker-Vokabeln),
      „begruendungslos"-Adverb Schutz, 5 Split-Link-Unfalle (internal-linker
      Wortspaltung) chirurgisch geheilt, oss-version Engine Skopus jetzt
      inkl. static/images/covers/ (baumitgezwungen Cover-Bote).
- **12.08.2026 (2):** Blog-Doktor installiert (Frank-Befehl „Selbstheilung
  auf Profi-Level fuer die GESAMTE Blogautomatik"): blog_doctor.py fuhrt
  ALLE 12 Wachen in kanonischer Ordnung mit --fix durch, bricht bei einem
  Exit 2 (Sabotage) sofort ab und dokumentiert jede Exit-Signatur
  (0 = sauber, 1 = Fund erlaubt, 2 = Stoppsirene). Ausserdem eigene
  Selbsttest-Phase (7 Faelle) mit Exit 2 vor JEDER Visite. Verankerung:
  eigene Wochenvisite Mi 08:45 MESZ + letzter Beweis in der Engine-Geburt.

- **12.08.2026 (1):** Mittwochs-Domino vorab eingefangen & verhindert:
  spellcheck hard-exitete (141 unbekannte Funde – u.a. der eigene Markenname!)
  und riss die gesamte seo-weekly-Kette (Stufen dahinter kamen nie).
  Reparatur-Wall: 67 Whitelist-Zuwaeche (Marke, Schufa, SEPA, ETF Welt),
  Rechtschreib-Schritt jetzt continue-on-error, Pinterest gaeltig gemacht als
  sauberer Skip bis zum App-Trial (kein Tages-Rot mehr). Plus: ‚vergessene
  Fitnessstud'io-Mitgliedschaft“-Zeile restauriert (Haesslicher interner Linker-
  Bug). workspace_guard bekam seinen Selbsttest (10 Faelle, Exit 2).
- **11.08.2026 (16):** L15 Gedankenstrich-Bruch (Frank „Zeilenumbruch prüfen",
  ETF-Kinder Schritt-5): Engine-Zeilenumbruch-Stil hinterließ Zeilenenden
  „… steuerfrei –  ⏎  der groesste …". jetzt LOT lokalisiert: 35 Bruche
  in 19 Dateien auto-fusioniert, Selbsttest 17, Body-only (FM/Code/Listen
  bleiben). Workflows brauchte es nicht einmal – Lektor laeuft ja ueberall.
- **11.08.2026 (15):** Nachts gehört die Tabellen dem Schlafwandler:
  Frank erwischte den abgerissenen Link-Mitten-In-Zelle-Bruch in der
  ETF-Kinder-Tabelle. Das Zahlenmodell werde jetzt auch wirklich bewiesen
  (50 €/Monat, 6 %, 19 Jahr -> exakt 19.400 €; Appeluft: „halbieren" ->
  „mehr als verdreifachen" bewiesen). Neuer table_guard.py (T1 Spalten-
  Kongruenz, T2 Bruchform-Heilung praezis bewiesen byte-gleich, T3
  Zell-Schutt, T4 absteigende Bereiche), 6 Faelle Selbsttest, verdrahtet
  in Engine + Weekly-Audit.
- **11.08.2026 (14):** Inter-Aera ausgerufen (Frank-Wahl nach Font-Palette):
  Ueberschriften UND Covertext = Inter Bold. Montserrat-Thin-Klone entfernt;
  Head-CSS referenziert nur noch Inter (Variable, 400..700) + Playfair-Akzent.
  76 Covers in Inter neu gebacken; Cover-Generator haengt hart an
  static/fonts/Inter-Bold.ttf (Exit 2 statt Stille). font_guard Vertrag auf
  Inter aktualisiert, Wiederverdrahtung in Engine + Wochenaudit.
  R796-Vorgespraech: zwei Vorab-Font-Commits wurden mit git revert sauber
  zurueckgenommen (kein Verlust, Regeln bewahrt).
- **11.08.2026 (13):** Link-Zivil-Katastrophe gefunden & komplett geheilt:
  Die Engine hatte Dutzende interne Links mit ABGEKNICKTEN Slugs gebaut
  (z. B. …/7-gewohnheiten-finanzielle-freih/) sowie Pillar-Links in die
  falsche Sektion gelegt (../../posts/frugalismus/ statt ../../pillar/).
  Neuer hartnäckiger Waechter link_guard.py (V1/Ziel-Register,
  V2/go-Register, 6-Faelle-Selbsttest, Sektions-Korrektur), ~86 Links
  geheilt inkl. 1 Handchirurgie (zersplitterte Markdown-Zeile). Tot seit:
  beiden Engine-Geburtskette (new-only) UND Weekly-Audit (Vollbestand).
- **11.08.2026 (12):** Archiv-Roundtrip abgeschlossen (alle deterministischen
  Auto-Regeln 0 Rest-Funde; Radar: 148 L8/166 L5 bewusst delegeiert) +
  neuer wochentlicher KI-Lauf „Redaktions-Politur" (Freitag 17:00 MESZ,
  --ai-budget=3 nach Fund-Dichte, Gates aktiv, Franks Quota-Regel).
- **11.08.2026 (11):** Betriebspruefung Frank: vier Massnahmen ausgefuehrt:
  13a. Lektor L13 Doppel-Anlauf-Detektor (KI-Verschleppungen „Ddiebesten" ->
  Report; Selbsttest-Faelle 14+15 inkl. Aachen-Negativfall);
  13b. seo-weekly bekommt die komplette Textbatterie als Anschluss-Stufe
  (Mittwoch-KI-Edits schleichen sich nicht mehr ein);
  13c. deploy.yml mit Pfad-Filter: Nur Nutzersichtbares baut die Seite
  (Report-/Bot-Commits ohne Rebuild);
  13d. FrankAutoOps-Report 08:00 → 07:35 MESZ (raus aus dem Push-Rennen).
- **11.08.2026 (10):** Grossstoerfall-Schlussbericht: Die Quality-Score-
  Inline-Zelle in der Engine bewertete ALLE Posts und parkte „human-review"-
  Faelle — die Kombination Schablonen-Blindheit (Schnell-Tipp/Disclaimer nicht
  ausgeklammert, uniqueness 0.0) + /go/-Blindheit (has_link false, Affiliate-Part 0.5)
  zwang 0.80 ueberall (CI = 42 offline). Fix: quality_score.py erkennt
  /go/-Links + streift Boilerplate vor n-Gramm; Workflow-Skopus auf „nur heute
  geboren" + CIRCUIT-BREAKER (>3 Park-Vorgaenge = verweigert + Alarm statt
  Ausloesung). 38 Artikel zurueckgeholt, 4 legitime Entwürfe bleiben.
- **11.08.2026 (9):** Masken-Kollaps gefunden & geheilt: gieriges Zitat-Regex in
  lektor_guard.mask() fraß Platzhalter verschachtelter Masken (md-Link zwischen
  zwei Zitaten → Link verloren, \x00-Leiche in der Datei). Fix: nicht-gierige
  Klasse + LIFO-unmask mit Fixpunkt; gleiche Panzerung in dash/casing/compound/
  unmask. Neuer Selbsttest-Fall 13 friert den Regressionsfall ein. Zwei seit
  Tagen korrumpierte Artikel (dns-server, balkonkraftwerk) chirurgisch geheilt.
- **11.08.2026 (8):** Cover-404-Fix: AVIF-<source>-Elemente in cover.html +
  extend_post_content.html werden nur noch emittiert, wenn die Datei echt
  existiert (os.FileExists-Gate). Grund: lokal ohne pillow-avif-plugin
  geborenes Cover referenzierte nie erzeugte AVIFs → 404 auf Karte/Artikel.
  check_covers.py (9-Varianten-Vertrag) bleibt Suspender; CI erzeugt AVIF
  vollständig (pillow-avif-plugin im Engine-Step vorhanden).
- **11.08.2026 (7):** Zielredaktions-Erweiterung Lektorat (Frank-Auftrag):
  L7 Nominalstil-Radar, L8 Weichmacher-Dichte, L9 Satzanfangs-Echo,
  L10 Duden-Zahlenschreibweise (Auto, 13 Funde im Archiv geheilt),
  L11 Werbe-Intensivel-Kanon, L12 Longsatz-Alarm + 12-Faelle-Selbsttest
  (Sabotage-Schutz) + woechentliche Archiv-Sichtung im Weekly-Audit.
- **11.08.2026 (6):** Route 19 `hunde` (Tarifcheck Hundekrankenversicherung,
  deep=hundekrankenversicherung) nach Frank-Entscheid aufgenommen — Fund via
  UNREGISTERED-deep-Report; Tier-Artikel oben+unten auf /go/hunde/ geroutet.
  Hinweis-Auto-Tune: Tierversicherung/Hundeversicherung/Katzenversicherung
  routen jetzt thematisch. Deep-First gilt per Auto-Deep im Shield dauerhaft.
- **11.08.2026 (5):** Frank-Bestaetigung aus dem Partnerprogramm eingefroren:
  fluege = offizieller Deep `pauschalreisen-vergleich&cat=9` (Homepage-Landung
  gilt jetzt als Sabotage-Falle im Kontrakt!); tagesgeld = `c24bank&cat=14`
  (es existiert kein eigener Tagesgeld-Link – C24 Bank ist die Heimat).
  C24-Nennungs-Regel ueberall: Tooltips (D11-Canonical + render-link),
  Gateway-Seiten-Text (GO_NAMES im Shield), kuenftige CTA-Anker (Marketer).
- **11.08.2026 (4):** Affiliate-Grossreparatur + E2E-Haertung. Zwei Deeps waren
  TOT (kreditvergleich, tagesgeldvergleich → 404 auf der Endseite; alter Waechter
  pruefte nur Hop 1!). Neu: kredit→kredit-vergleich, tagesgeld→c24bank (C24 =
  Geldanlage-Heimat), fluege→ehrlicher Homepage-Fallback (kein Flug-Deep am
  Tracker, TODO Dashboard). affiliate_health.py jetzt E2E mit Kategorie-Vertrag,
  Auto-Heilung auf sicheren Fallback und 17-Faelle-Selbsttest.
- **12.08.2026 (7):** INTERNAL-LINK-LECK ENTSCHAERFT (Root-Cause-Serie):
  Komplett-Messung zeigte o 1.1 interne Links/Artikel im HTML, obwohl
  im Markdown 5.6 standen. DREI Ursachen: (1) internal_linker.py kuerzte
  Slugs um 3 Zeichen (`tgt_fn[:-3]` – „wechseln"→„wechs" → 404), (2) die
  Inserts arbeiteten sequentiell mit Alt-Offsets → Verschiebe-Kaskade,
  Chaos-Texte wie „Zw[eitwagenre](…)gelung" entstanden – 21 Chaos-Zeilen
  in meiner eigenen heutigen Testrunde (rollbackt!), (3) der Render-Hook
  (render-link.html) gab relative Markdown-Links WORTWOERTLICH aus →
  Browser versuchte /posts/posts/xyz/ → 404 unsichtbar. FIXES:
  - Linker: nie kuerzen (tgt_fn ist sauberer Slug), Inserts geplant
    rueckwaerts einfuegen, anchor_ok-Qualitaetsfilter (keine „es sich"
    -Anker mehr), Deckel 9/Artikel (kein Link-Spam), used_targets prueft
    auch bestehende Datei-Links (kein Dup-Ping-Pong mehr).
  - render-link.html: relative Posts/Pillar-Links werden absolut-site-
    kanonisch (/posts/slug/) ergaenzt um doppelte-Slash-Saeuberung.
  - NEU: scripts/link_density_guard.py (C1 Korridor-Zaehlung 2-9,
    C2 Ziel-Duplikat-Heilung ab >3 Nennungen mit Anker-Dup-Regel, C3
    Header-Link-Relikt-Detektor, 5-Finger-Selbsttest) in blog_doctor-
    Kette eingefuegt (D-Ordnung). Erfolg: ø1.1 → ø5.5 interne Links.
  - 17 semantisch falsche „pro Monat"-Links (Preiseinheiten in Tabellen
    sollten keine Links tragen) entlinkt (Text blieb).
  - Repo-Repair-Beweisstuecke entfernt: 2 alt-kaputte Zeilen in
    frugalismus-im-alltag (Dauer-Klammer-Bruch + Ueberschrift mit
    Link-Rest) geheilt.
  Integrity-FEST: 26 → 28 Dateien (internal_linker, link_density_guard).
  BEKENNENDE LEKTION: Mein basename()-Bug (Trailing-Slash) loeste einen
  Phantom-Alarm aus → Version control ERST prüfen, dann handeln; außerdem
  zeigt das Desaster: Messmethoden-Dokumentation (wie „ø interne Links")
  muss in KLARTEXT definiert sein (HTML vs Markdown – wir zaehlen jetzt
  HTML nach Build, nicht mehr MD-Blindheit).
- **12.08.2026 (9):** PLAGIAT-KANZLEI + CONTENT-AUDIT (Frank: „weltbeste
  Plagiats-/Auditor-Automatik"). Zwei neue Wachen in blog_doctor-Kette:
  scripts/plagiat_guard.py (P1 Shingle-Jaccard 8-Wort-Fenster, P2 Duplikat-
  Saetze cross-artikel, P3 Boilerplate-Quote, P4 FINGERPRINT-REGISTRY mit
  SHA-256 + SimHash-64 + Zeitstempel = URHEBERSCHAFTS-Beweis, P5 Klon-
  Quarantaene bei Jaccard > 0.55: juengerer Artikel → draft:true
  (reversibel). Selbsttest 8 Faelle. Fund: 0 Klone, 0 Verdacht, 1
  legitimes Satz-Duplikat (versicherungstypisch). Boilerplate-Kanon
  erweitert um Disclaimer und Pillar-Kanal-Zeilen.
  scripts/content_audit.py (C1 Duenn-Alarm <750 Woerter, C2 Struktur-
  Vollstaendigkeit Fazit/FAQ, C3 Platzhalter-Kanon mit Auto-Fix [Name]
  → Frank Hartung, Beispiel.com→eigene Domain; TODO/lorem report-only,
  C4 Zahl ohne €/% fehlt, C5 Jahres-Drift, C6 Titel-Versprechen).
  Fund heute: 🚨 C2-Systemluecke: kein Artikel hat eine Fazit-Rubrik
  (echter Auditfund); Roadmap: redaktions-politur-Workflow → erledigt 25.09.2026
  (offline LT+DW, Mo/Mi/Fr 04:50 UTC in hemingway-check.yml, Hook in content-engine-v2; Audit 30.09.).
  Integrity-FEST: 32 -> 35 Dateien (inkl. data/content_fingerprints.jsonl).
  Lektion: Audit-Messung sah zuerst 77/77 ohne Fazit – Messung korrekt:
  C2 deckt echte Strukturlücke auf; Auto-Plattencheck wirkt wie beworben.
- **12.08.2026 (8):** LEKTOR-ELITE (Frank: „weltbestes Pro-Lektorat“): Zwei Wachen
  ergaenzt: scripts/stil_guard.py (S1-S8 Stil-Messung: Satzanfangs-Echo ueber
  Absatzgrenzen, Passiv-Dichte > 28 %, Dass-Ketten, Weiche-Wolke, LIX
  Lesbarkeit-Median 49.1 Flotte, Absatz-Monster, Vokabular-Diversitaet TTR)
  und scripts/hardcases_guard.py (H1-H9 deterministische Fest-Fehler mit
  Auto-Heilung: einzigste→einzige, das selbe→dasselbe, darauf hin→daraufhin,
  seid/seit, wieder/wider, Pleonasmus-Kanon wie „weisser Schimmel", bißchen,
  pre-1996-Schreibung mit Schutz-Schleusen gegen Falsch-Positive).
  Beide in blog_doctor-Kette, Integrity-FEST 30 → 32 Dateien, Wohnplatte
  (Selbsttest vor jedem Schreiben). ERSTE RUNDE bewiesen: Selbsttest faengt
  3 echte Design-Bugs in meinen eigenen Regeln ab (Case-Erledigt, Inline-
  Code-Schutzfehl, m re.I bei Fall 6) – dieser Selbsttest ist die beste
  Investition heute.
- **12.08.2026 (6):** Marken-Relaunch Runde 2 (Frank: „Punkte stoeren, Marke nicht
  sauber genug + Logo fuer ganzen Blog"). BEKENNENDE LEKTION: Mein Punktmuster
  mit Alpha `fill=(255,255,255,18)` wurde von Pillow im RGB-Modus still
  verworfen → Dots renderten KNALLWEISS statt dezent. Konsequenz: Punkte
  KOMPLETT entfernt (nie wieder Alpha-Tricks auf RGB). NEU (Profi-Look):
  Kategorie-Badge (Gold-Pille) oben, Titel ruhig zentriert, Markenband unten
  mit goldenem Haeckchen-Signet + 68px-Wortmarke (weiss/gold). BLOG-LOGO:
  Selbes Lockup wird site-weite Marke — `scripts/bake_brand.py` backt
  logo.svg/logo-light.svg/favicon.svg/apple-touch-icon.png DETERMINISTISCH
  aus Inter-Bold.ttf (Pfade via fonttools = fontlos), Header-Override
  layouts/_partials/header.html (Rest 1:1 Theme), favicon.ico-Data-URI
  ersetzt durch Markenhaken. SCHUTZ: brand_guard wacht jetzt ueber SHA-256
  der 4 Artefakte + Lockup-Marker im Header (Lock data/brand_lock.yaml,
  Selbstheilung via bake_brand — getestet mit Farbdreher- & Loesch-Angriff:
  bytegleich zurueckgeheilt). C2-Wache in check_covers neu kalibriert
  (Brand-Band 0.82–0.97H + Signet-Quadrant C2b). Integrity-Lock: 18→26 Dateien
  (bake_brand, brand_guard, brand_lock, header.html, 4 Artefakte).
- **11.08.2026 (3):** affiliate_marketer.py: Schnell-Tipp-Routing-Korrektur (Fehlrouten
  Depot→girokonto, Elementar→handytarife u.a. geheilt), universelles Retarget +
  17-Fälle-Selbsttest als Sabotage-Schutz (Exit 2 vor jeder Datei-Berührung).
- **11.08.2026 (2):** Verlags-Lektorat `lektor_guard.py` (L1–L5) in die Kette eingebaut.
- **11.08.2026:** Hoheitskarte Längen-Systeme festgelegt (Posts vs. Pillar, Floor 1.000); R9 Fence-Normalisierung dauerhaft; 56 Alt-Fences geheilt.
- **10.08.2026:** Regelwerk 1.0. Neu: casing_guard, dash_guard (R1–R8),
  compound_guard, emoji_guard (E1–E5), length_guard, brand_guard,
  uplift der Workflow-Härtung (Audit-Fixes: Alerting-Blindspot,
  Push-Races, Zeit-Kollision Mo 17:30, Dependabot+Auto-Merge,
  uptime-check). Legacy-Verdrahtung der Umbruch-Skripte reaktiviert.

---

> _Dieses Dokument pflegen heißt: Wenn eine Regel hinzukommt oder sich ändert,
> hier in die Tabelle. Das Regelwerk lebt – aber es vergisst nie._


### pinterest_seo_healer.py – Pinterest + Google SEO (Agentur, Stand 24.08.2026)
Zentrale Selbstheilung für **bestehende und zukünftige** Beiträge:

| Regel | Inhalt | Automatik |
|---|---|---|
| H1 | Titel 30–60 Z., `Hauptkeyword: Untertitel`, keine Ellipsis/hängende Präp. | Auto |
| H2 | Meta-Description 120–160 Z., Keyword vorn | Auto |
| H3 | ≥3 Keywords (Phrasen, keine Stoppwörter) | Auto |
| H4 | Cover-Alt = Titel (nie „Spar-Tipp: 2026…") | Auto |
| H5 | Cover 1000×1500 (2:3), Brand-Band, Stale-Titel → neu | via generate/check_covers |
| H6 | `pin_title` ≤100, `pin_description` ≤500 + `*Werbung \|` + max. 3 ASCII-Hashtags | Auto |
| H7 | Tags aus Keywords (Related + Pinterest) | Auto |

**Verdrahtung:** Content-Engine v2 Phase 3 · seo-weekly · pinterest-watchdog (vor Hugo-Build).
**Aufruf:** `python3 scripts/pinterest_seo_healer.py --fix`
**Report:** `PINTEREST-SEO-HEALER-REPORT.md`
---

## Datei 9/10: `QUALITAETS-REGELWERK.md` (4 gezielte Ergänzungen)

**Ergänzung 1** — Neue Guard-Sektion. In der Datei die Zeile suchen:
`## 🛡️ Schutzzonen (gelten über allen Guards)`
und **direkt DARÜBER** folgenden Block einfügen (ein Leerzeile davor):

```markdown
### spam_guard.py – 🛡️ Spam-Wache (Google + Pinterest, neu 26.08.2026)

Dauerauftrag: Die vier Pin-/Publikations-Kanäle (Blog, RSS-Feed,
CSV-Upload, Pinterest-API) spamfrei halten – harte Funde heilen
sofort (Self-Healing), `--selftest` (eingefrorene Fälle, Exit 2 = CI-
Abort) schützt jede Fix-Aktion. Regeldetails + Schwellen + Nutzung:
`SPAM-SCHUTZ.md`. Hoheit: Spam-/Policy-Ebene (Google Scaled Content
Abuse, UWG-Claims, Pinterest-Spamregeln) – komplementär zu den
inhaltlichen Guards, keine Überschneidung. Cross-Channel-Dedup über
`data/pin_history.jsonl` (RSS-Auto-Publish, API, CSV, `--sync-pins`).
Unbypassbar: A1–A4 laufen im Code von `pinterest_engine.py` /

`generate_pins.py` (importiert, nicht Workflow-Schritt).| Spam-Profil (Claims, Stuffing, Disclosure, Klon) | spam_guard --fix (Blog: Disclosure/Pin-Text einfügen oder hart → draft; Feed: Spezial-Heiler; CSV: Neu-Schreibung; nie Content-Verlust) |
| Repeat-Pin (gleicher Artikel 2×, beliebiger Kanal) | Pin-Registry `data/pin_history.jsonl` + 30-Tage-Rotation (A2/C7 blockiert, `--sync-pins` füllt aus RSS-Live-Pins) |
| Pinterest-API-Rate-/Spam-Antwort (429/403) | spam_guard A3 (eskalierende Pause 1 h → 24 h → 7 Tage, State `data/spam_state.json`, Reset nur `--reset-pause`) |
| Spam-Wache selbst defekt | spam_guard --selftest (Exit 2 bricht CI ab; läuft vor jeder --fix-Aktion) |`CADENCE-GATE-REPORT.md` · `SPAM-REPORT.md` (plus `data/spam_state.json`,
`data/pin_history.jsonl`, `data/spam_history.jsonl`)- **26.08.2026 (Spam-Schutz):** `spam_guard.py` neu – dauerhafter
  Spam-Schutz mit sofortiger Selbstheilung für alle vier Kanäle
  (Blog B1–B8, RSS-Feed F1–F6, CSV-Upload C1–C8, Pinterest-API A1–A4;
  Details: `SPAM-SCHUTZ.md`). Kern: Cross-Channel-Pin-Registry
  (`data/pin_history.jsonl`, Repeat-Fenster 30 Tage, Füllung auch aus
  den RSS-Live-Pins via `--sync-pins`), API-Rate-Limits 10/h + 40/Tag
  mit eskalierender Pause (1 h → 24 h → 7 Tage) bei Spam-/Rate-
  Antworten, `--gen-csv` (kanonisches Pinterest-Bulk-Format,
  Kadenz-verteiltes Scheduling) + CSV-Validator mit Live-Link-Check.
  Eingebunden: Deploy-Gate (vor Publish), Content-Engine v2 (neue
  Artikel), Pinterest-Watchdog (täglich + sync-pins), Blog-Health
  (täglich) – und UNBYPASSBAR in `pinterest_engine.py` /
  `generate_pins.py` (A1–A4 im Code). Erster Beleg-Lauf: 20 Posts
  geheilt (B8: `*Werbung`-Präfix in `pin_description` – ohne diesen
  Fix hätte die API Pin-Texte ohne Werbekennzeichnung erstellt),
  danach 0 harte Funde, 18 live / 7 draft (Kadenz unverändert).
  Selftest: 27 eingefrorene Fälle inkl. Regression „B2-warn +
  B8-hard → heilen, nie demoten“.



## Regel G1–G4: Governance-Messwerte müssen WAHR sein (02.09.2026)

Ein Governance-Report ist nur so viel wert wie die Ehrlichkeit seiner
Kennzahlen. Ein Dauer-Fehlalarm ist teurer als gar keine Messung: Er
verbrennt Aufmerksamkeit, und echte rote Befunde gehen im Rauschen unter
("Alarm-Müdigkeit"). Anlass: Governance-Report #145 meldete vier Befunde,
von denen drei Messfehler waren und einer ins Leere zeigte.

**G1 – Nur echte Render-Blocker zählen (`cwv_guard.py`).**
Die alte Regex `<script(?![\s>]*src=)[^>]*>` zählte JEDES Skript ohne
`src` – also vor allem die 6 JSON-LD-Blöcke pro Seite (Article, FAQPage,
Breadcrumb …). Das ergab "622 Skripte ohne async/defer" und hielt die
CWV-Ampel dauerhaft auf AMBER. Fachlich falsch, gleich doppelt:
`async`/`defer` wirken ausschließlich auf EXTERNE Skripte, und
`application/ld+json` wird nie ausgeführt – es ist SEO-Pflichtinhalt.
Wer diesem Befund gefolgt wäre, hätte die strukturierten Daten entfernt
und die Rich-Snippets zerstört. Verbindlich: `_classify_scripts()`
trennt `blocking_external` (echter Befund), `inline_js` (Hinweis ab
Budget) und `structured_data` (nie ein Befund). Realer Stand: **0**
render-blockierende Skripte.

**G2 – Keine Kennzahl darf dauerhaft `n/a` sein.**
Die Scorecard las Flesch-Werte aus `VERSTAENDNIS-REPORT.md` – eine Datei,
die es im Repo nie gab. Die Lesbarkeit stand auf `n/a` und wurde per
`(v or 100) >= 70` trotzdem GRÜN gefärbt: eine fehlende Messung als
Erfolg verbucht. Verbindlich: gemessen wird an der Quelle
(`readability_check.analyze`, dieselbe Funktion wie Publish-Gate und
Quality-Score), und Unbekannt ist ⚪, niemals 🟢.

**G3 – Empfehlungen müssen ausführbar sein.**
"100 Lektorat-Befunde – `lektor_guard.py --fix`" war ein Ratschlag ins
Leere: Die Summe zählte auch die reinen "(Report)"-Stilradare (Echo,
Nominalstil, Weichmacher), die `--fix` konstruktionsbedingt NICHT
beheben kann – alle "(Auto)"-Regeln stehen längst auf 0. Verbindlich:
auto-behebbare Befunde (Score-relevant) und Stil-Hinweise (Info,
redaktionelle Hand) werden getrennt ausgewiesen.

**G4 – Optionale Secrets erzeugen kein RED; Erfolg wird belegt.**
`PINTEREST_TOKEN_KEY` ist der ALTERNATIVE Auth-Pfad zu
`PINTEREST_ACCESS_TOKEN`, wurde aber als Pflicht-Secret geführt und
färbte die Ampel dauerhaft RED. Verbindlich: `optional`/`alt_of` in
`SECRETS`; fehlt ein optionales Secret bei aktiver Alternative, ist das
kein Befund. Zusätzlich rufen die Workflows, die ein Secret WIRKLICH
nutzen (`pinterest-ai.yml`, `social-ai.yml`), nach Erfolg
`--record-success` auf und committen `data/secrets_state.json` – sonst
bleibt die Wache auf "UNBEKANNT" und ein echter 30-Tage-Token-Ablauf
fiele nicht auf.

Regressionsschutz: `cwv_guard.py --selftest` (11 eingefrorene
Skript-Fälle inkl. JSON-LD-Seite) und `secrets_age_guard.py --selftest`
(optionales Secret erzeugt nie RED, Pflicht-Secret bleibt hart rot).

**Anwendung G4 (Workflow-Teil):** Die beiden `--record-success`-Schritte
liegen als fertiger Patch bereit, weil der Governance-Bot keine
`workflows`-Berechtigung hat:

```
git apply patches/governance-145-2026-09-02-workflows.patch
git commit -am "ci: Secrets-Erfolg in Pinterest-/Social-Workflow vermerken (#145)"
```

Bis der Patch eingespielt ist, bleiben `PINTEREST_ACCESS_TOKEN` und
`MASTODON_ACCESS_TOKEN` in der Wache auf "UNBEKANNT" (AMBER) – die
Skript-Fixes G1–G4 wirken davon unabhängig bereits.
