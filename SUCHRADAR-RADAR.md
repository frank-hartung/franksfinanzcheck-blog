# SUCHRADAR – Status

> Stand: 2026-12-12 23:13:00 Uhr · Anbieter: searxng, duckduckgo, duckduckgo_lite, mojeek, wikipedia
> Schlüssellos · 0 € · Anleitung: `docs/ANLEITUNG-SUCHRADAR.md`

## Lauf

| Kennzahl | Wert |
|---|---|
| Anfragen geplant | 25 |
| Erfolgreich | 23 |
| Aus dem Zwischenspeicher | 0 |
| Fehlgeschlagen | 2 |
| Übersprungen (Budget) | 0 |
| Treffer gesamt | 206 |
| Davon organisch | 20 |
| Eigene Treffer | 1 von 23 Anfragen |

## Datenqualität

| Kennzahl | Wert |
|---|---|
| Anfragen mit echtem Suchindex | 2 von 23 |
| Anfragen nur mit Wissens-Rückfall | 21 |
| Organische Treffer | 20 von 206 |
| Rückfall-Anteil | 90 % |
| Aussagekraft | eingeschraenkt |

_Nur organische Treffer gehen in Rang und Wettbewerb ein. Der Wikipedia-Rückfall verhindert leere Läufe, ist aber kein Ranking._

## Abrufbudget heute

| Anbieter | Abrufe | Limit |
|---|---|---|
| searxng | 2 | 400 |
| wikipedia | 43 | 300 |

## Eigene Sichtbarkeit

| Suchbegriff | Rang | Vorher | Δ | Quelle |
|---|---|---|---|---|
| FranksFinanzcheck | 1 | – | · 0 | searxng |

## Wettbewerb

| Domäne | Treffer | Top 3 | Ø Rang | Bester Rang |
|---|---|---|---|---|
| franksfinanzcheck.de | 2 | 1 | 5.5 | 1 |
| ing.de | 1 | 1 | 1.0 | 1 |
| bank99.at | 1 | 1 | 2.0 | 2 |
| linkedin.com | 1 | 1 | 2.0 | 2 |
| lexware.de | 1 | 1 | 3.0 | 3 |
| xing.com | 1 | 1 | 3.0 | 3 |
| lswf.de | 1 | 0 | 4.0 | 4 |
| peaks.com | 1 | 0 | 4.0 | 4 |
| freshfields.com | 1 | 0 | 5.0 | 5 |
| ndr.de | 1 | 0 | 5.0 | 5 |
| kfw.de | 1 | 0 | 6.0 | 6 |
| sparkasse.de | 1 | 0 | 6.0 | 6 |

## Störungen

| Suchbegriff | Meldung |
|---|---|
| franksfinanzcheck.de | Kein Anbieter lieferte Treffer für 'franksfinanzcheck.de': searxng: SearXNG: keine Instanz lieferte Treffer – https://priv.au: keine Treffer / https://paulgo.io: keine Treffer / ht |
| Gaskosten senken | Kein Anbieter lieferte Treffer für 'Gaskosten senken': searxng: SearXNG: keine Instanz lieferte Treffer – https://priv.au: keine Treffer / https://paulgo.io: keine Treffer / https: |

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
