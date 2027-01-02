# Befund Abdeckung

## Abdeckung (Search Console, Stand 2026-10-19, 75 Tage alt)

**Gesamtbild: 🟢 GRÜN** · Quelle: `google-search-console (Abdeckungsbericht, CSV-Export)` · Gegenprobe: `content/ (Näherung, kein Build gemessen)`

| Kennzahl | Wert |
|---|---|
| Bekannte URLs | 437 |
| davon indexiert | 117 (26.8 %) |
| davon nicht indexiert | 320 |
| indexierbare Seiten im Repo | 128 |
| Index-Puffer (Altlasten) | -11 |
| Impressionen im Zeitraum | 62 (2.07/Tag, 6 Tage ohne) |

| Grund | Seiten | Erwartung | Urteil |
|---|---|---|---|
| Nicht gefunden (404) | 223 | 32 | offen |
| Gefunden – zurzeit nicht indexiert | 69 | ≤ 128 | plausibel |
| Durch robots.txt-Datei blockiert | 18 | 20 | plausibel |
| Durch „noindex“-Tag ausgeschlossen | 5 | 5 | vollständig erklärt |
| Gecrawlt – zurzeit nicht indexiert | 4 | ≤ 128 | plausibel |
| Seite mit Weiterleitung | 1 | 251 | plausibel |

### Widersprüche

- ℹ️ **W8** Der Abdeckungsbericht ist 75 Tage alt (Stand 2026-10-19). Die Search Console liefert ihn nur als CSV – ohne neuen Export misst dieser Befund die Vergangenheit.
- ℹ️ **W9** Detail-Listen sind 68 Tage alt (`data/gsc/abdeckung/details/`). Ohne sie lassen sich die gemeldeten URLs nicht triagieren – die Summen bleiben Summen.
- ℹ️ **W11** 17 Linkziel(e) im Inhalt werden nicht gebaut (Entwurf oder gelöscht). Das Rendering zeigt dort nur Text – die Verlinkung ist wirkungslos: veröffentlichen oder entlinken.

### Vertrag: noindex-Bestand und Gateways — 🟢 in Ordnung

- 5 noindex-Seiten im Inhalt, 6 im Vertrag (`NOINDEX_VERTRAG`), 20 Gateways.

### Kandidatenraum (Obergrenze für die 404-Erklärung)

- 346 historische URLs aus dem Bestand ableitbar; 258 dokumentiert (Weiterleitung oder bewusst 404), 88 ohne Entscheidung.
- Das ist eine **Obergrenze**, kein Nachweis: Ob Google eine dieser URLs je gesehen hat, sagt nur die Detail-Liste (M1).

### Redaktionelle Verlinkung

- 0 von 102 Inhaltsseiten ohne redaktionellen Inlink, 0 ohne ausgehenden Link, Median 8 ausgehende Links je Seite.

### Links ins Leere

- `/posts/2026-08-12-dein-haus-sicher-schuetzen-das-neue-vorsorge-update-2026/` – 3 Quelle(n); die Seite wird nicht gebaut, der Link erscheint als Text.
- `/posts/2026-08-17-privathaftpflicht-warum-sie-so-wichtig-ist-und-was-sie-kostet/` – 1 Quelle(n); die Seite wird nicht gebaut, der Link erscheint als Text.
- `/posts/2026-09-21-ratenkredit-vergleich-zinsen-kosten-fallen/` – 2 Quelle(n); die Seite wird nicht gebaut, der Link erscheint als Text.
- `/posts/2026-10-05-die-50-30-20-regel-einfach-erklaert/` – 3 Quelle(n); die Seite wird nicht gebaut, der Link erscheint als Text.
- `/posts/2026-10-06-markt-update-was-sich-jetzt-fuer-dich-aendert/` – 1 Quelle(n); die Seite wird nicht gebaut, der Link erscheint als Text.
- `/posts/2026-11-11-kreditkarte-ohne-jahresgebuehr-die-besten-kostenlosen-karten/` – 1 Quelle(n); die Seite wird nicht gebaut, der Link erscheint als Text.
- `/posts/2026-11-16-die-50-30-20-regel-bringt-ordnung-wohin-mit-dem-gehalt/` – 2 Quelle(n); die Seite wird nicht gebaut, der Link erscheint als Text.
- `/posts/2026-11-20-standby-kosten-senken-die-fiesesten-stromfresser-im-check/` – 4 Quelle(n); die Seite wird nicht gebaut, der Link erscheint als Text.
- `/posts/2026-11-25-dsl-wechseln-ohne-ausfall-so-sparst-du-beim-internet/` – 1 Quelle(n); die Seite wird nicht gebaut, der Link erscheint als Text.
- `/posts/2026-11-25-internet-tuning-kostenlos-dns-server-fuer-mehr-speed/` – 14 Quelle(n); die Seite wird nicht gebaut, der Link erscheint als Text.
- `/posts/2026-11-27-notgroschen-anlegen-wo-dein-geld-sicher-parkt-zinsen/` – 1 Quelle(n); die Seite wird nicht gebaut, der Link erscheint als Text.
- `/posts/2026-11-30-notgroschen-hoehe-wie-viel-puffer-braucht-dein-haushalt/` – 1 Quelle(n); die Seite wird nicht gebaut, der Link erscheint als Text.
- `/posts/2026-11-30-urlaub-trotz-kleinem-budget-clevere-tricks-fuer-die-reise/` – 1 Quelle(n); die Seite wird nicht gebaut, der Link erscheint als Text.
- `/posts/2026-12-02-gas-preisgarantie-lohnt-sich-der-schutz-fuer-2026-jetzt/` – 9 Quelle(n); die Seite wird nicht gebaut, der Link erscheint als Text.
- `/posts/2026-12-07-notgroschen-hoehe-wie-viel-puffer-brauchst-du-wirklich/` – 2 Quelle(n); die Seite wird nicht gebaut, der Link erscheint als Text.
- `/posts/2026-12-09-heizung-wartung-gaskosten-im-spaetsommer-clever-senken/` – 2 Quelle(n); die Seite wird nicht gebaut, der Link erscheint als Text.
- `/posts/2026-12-18-reisekasse-fuellen-mehr-geld-fuer-deinen-naechsten-urlaub/` – 27 Quelle(n); die Seite wird nicht gebaut, der Link erscheint als Text.

### Anfrage-Wellen (M2)

- Welle 1: 40 Seiten · Welle 2: 88 · Kontingent 200 Anfragen/Tag.

| Score | Seite | Impressionen | Inlinks | Grund |
|---|---|---|---|---|
| 13.1 | `/posts/2026-09-21-grundversorgung-strom-und-gas-was-sie-leistet/` | 62 | 6 | verlinkt |
| 12.63 | `/posts/2026-08-19-dsl-vergleich-so-findest-du-guenstigeres-internet/` | 89 | 4 | verlinkt |
| 11.9 | `/posts/2026-11-20-mehrwegflaschen-pfand-so-optimierst-du-deine-fixkosten/` | 38 | 3 | verlinkt |
| 11.73 | `/pillar/versicherungen/` | 27 | 7 | verlinkt |
| 11.44 | `/pillar/konto-karten/` | 73 | 12 | verlinkt |
| 11.19 | `/posts/2026-08-21-haushaltsbuch-fuehren-app-excel-oder-papier/` | 24 | 6 | verlinkt |
| 11.0 | `/posts/2026-08-14-internet-dsl-wechseln-praxis-tipps-fuer-den-anbieterwechsel/` | 65 | 5 | verlinkt |
| 11.0 | `/posts/2026-10-28-oekostrom-anbieter-wechseln-sicher-gruen-und-bezahlbar/` | 46 | 2 | verlinkt |
| 10.84 | `/posts/2026-08-18-wohngebaeudeversicherung-vergleich-worauf-du-achten-musst/` | 23 | 3 | verlinkt |
| 10.07 | `/posts/2026-09-28-zaehlerstand-ablesen-und-melden-schaetzwerte-vermeiden/` | 21 | 6 | verlinkt |

### Sprünge im Verlauf

- **2026-10-17** · nicht_indexiert +59 – kein Beleg im Repo gefunden
- **2026-10-17** · indexiert -21 – Größenordnung passt – Ursache noch nicht belegt
  - Kandidat: Taxonomie-URLs (abgeschaltet) (25), Abweichung 19 %

### Abnahme

| Kriterium | Ziel | Status | Messung |
|---|---|---|---|
| Gate grün (kein Rückschritt, kein Widerspruch) | sofort | ✅ | Gate: gruen |
| Abdeckungsbefund nicht älter als 14 Tage | laufend | 🛑 | Stand 2026-10-19 (75 Tage alt) |
| 404er mit Nachfrage triagiert | sofort | 🛑 | 191 ohne Erklärung im Bestand |
| Indexquote steigt | 14 Tage | ❔ | 26.8 % bei 1 Momentaufnahme(n) |
| Seiten ohne redaktionellen Inlink | 30 Tage | ✅ | 0 Seiten |

### Maßnahmen (Auszug)

| ID | Dringlichkeit | Maßnahme | Beleg |
|---|---|---|---|
| M1 | P1 | 404-Detail-Liste einlesen und triagieren | Übersicht: 223 × 404 · erklärbar 32 · offen 191 |
| M10 | P1 | Neuen Abdeckungs-Export einlesen | Stand 2026-10-19 · 75 Tage alt |
| M2 | P1 | Crawl-Nachfrage für gefundene, nicht abgerufene Seiten | 69 „Gefunden – zurzeit nicht indexiert“ bei 128 indexierbaren Seiten |
| M3 | P2 | Redaktions-Queue für „gecrawlt, nicht indexiert“ | 4 × „Gecrawlt – zurzeit nicht indexiert“ |
| M7 | P2 | Sprung im Abdeckungsbericht erklären | Diagramm 2026-10-17: indexiert 138 → 117 |
| M9 | P2 | Indexquote als Zielgröße etablieren | 117 von 437 bekannten URLs |
| M5 | P3 | noindex-Bestand als Vertrag führen | 5 × robotsNoIndex in content/ · GSC 5 |
| M6 | P3 | robots.txt-Sperre der Gateways dokumentiert lassen | 18 blockiert bei 20 Gateways · 13 Roboter-Gruppen |
| M8 | P3 | Fehlende Detail-Listen nachziehen | 4 URL(s) triagierbar · fehlt: Nicht gefunden (404).csv, Gefunden – zurzeit nicht indexiert.csv, Seite mit Weiterleitung.csv … |

