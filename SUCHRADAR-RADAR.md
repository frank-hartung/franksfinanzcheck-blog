# SUCHRADAR – Status

> Stand: 2027-01-02 14:45:43 Uhr · Anbieter: searxng, duckduckgo, duckduckgo_lite, mojeek, wikipedia
> Schlüssellos · 0 € · Anleitung: `docs/ANLEITUNG-SUCHRADAR.md`

## Lauf

| Kennzahl | Wert |
|---|---|
| Anfragen geplant | 25 |
| Erfolgreich | 19 |
| Aus dem Zwischenspeicher | 0 |
| Fehlgeschlagen | 6 |
| Übersprungen (Budget) | 0 |
| Treffer gesamt | 143 |
| Davon organisch | 0 |
| Eigene Treffer | 0 von 19 Anfragen |

## Datenqualität

| Kennzahl | Wert |
|---|---|
| Anfragen mit echtem Suchindex | 0 von 19 |
| Anfragen nur mit Wissens-Rückfall | 19 |
| Organische Treffer | 0 von 143 |
| Rückfall-Anteil | 100 % |
| Aussagekraft | keine |

_Nur organische Treffer gehen in Rang und Wettbewerb ein. Der Wikipedia-Rückfall verhindert leere Läufe, ist aber kein Ranking._

## Abrufbudget heute

| Anbieter | Abrufe | Limit |
|---|---|---|
| wikipedia | 19 | 300 |

## Eigene Sichtbarkeit

_Kein eigener Treffer in den gemessenen Anfragen._

## Wettbewerb

_Keine Treffer ausgewertet._

## Störungen

| Suchbegriff | Meldung |
|---|---|
| franksfinanzcheck.de | Kein Anbieter lieferte Treffer für 'franksfinanzcheck.de': searxng: SearXNG: keine Instanz lieferte Treffer – https://priv.au: keine Treffer / https://paulgo.io: keine Treffer / ht |
| Gaskosten senken | Kein Anbieter lieferte Treffer für 'Gaskosten senken': searxng: SearXNG: keine Instanz lieferte Treffer – https://priv.au: keine Treffer / https://paulgo.io: keine Treffer / https: |
| Konto wechseln | Kein Anbieter lieferte Treffer für 'Konto wechseln': searxng: SearXNG: keine Instanz lieferte Treffer – https://priv.au: keine Treffer / https://paulgo.io: keine Treffer / https:// |
| Kontoführungsgebühren zurückfordern | Kein Anbieter lieferte Treffer für 'Kontoführungsgebühren zurückfordern': searxng: SearXNG: keine Instanz lieferte Treffer – https://priv.au: keine Treffer / https://paulgo.io: kei |
| Kontomanagement | Kein Anbieter lieferte Treffer für 'Kontomanagement': searxng: SearXNG: keine Instanz lieferte Treffer – https://priv.au: keine Treffer / https://paulgo.io: keine Treffer / https:/ |
| Kontowechsel Prämie | Kein Anbieter lieferte Treffer für 'Kontowechsel Prämie': searxng: SearXNG: keine Instanz lieferte Treffer – https://priv.au: keine Treffer / https://paulgo.io: keine Treffer / htt |

## Einordnung

Ohne API-Schlüssel gibt es kein Google-Original-Ranking: SearXNG
bündelt den Google-Index über fremde Instanzen, DuckDuckGo und
Mojeek sind eigene Indizes. Die Ränge sind Indikationen, keine
Positionsgarantie. Für die exakte Position ist die Google Search
Console die richtige Quelle – ebenfalls kostenlos. Ergänzend liegt
ein **einmalig live geprüfter Google-SERP-Snapshot** unter
`data/serp/` (siehe `SERP-LIVE-PRUEFUNG-HIGHEND-2026-10-25.md`);
die Wache `scripts/serp_live_wache.py` hält ihn und die eigenen
Snippets dauerhaft im Blick. Automatisiertes google.com-Scraping
bleibt aus Vertrags- und Datenqualitätsgründen tabu.

Kein Treffer aus diesem Bericht wird ungeprüft in einen Artikel
übernommen. Das Radar misst; die Entscheidung trifft Frank.
