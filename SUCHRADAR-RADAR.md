# SUCHRADAR – Status

> Stand: 2026-12-20 13:21:03 Uhr · Anbieter: searxng, duckduckgo, duckduckgo_lite, mojeek, wikipedia
> Schlüssellos · 0 € · Anleitung: `docs/ANLEITUNG-SUCHRADAR.md`

## Lauf

| Kennzahl | Wert |
|---|---|
| Anfragen geplant | 25 |
| Erfolgreich | 22 |
| Aus dem Zwischenspeicher | 0 |
| Fehlgeschlagen | 3 |
| Übersprungen (Budget) | 0 |
| Treffer gesamt | 188 |
| Davon organisch | 20 |
| Eigene Treffer | 1 von 22 Anfragen |

## Datenqualität

| Kennzahl | Wert |
|---|---|
| Anfragen mit echtem Suchindex | 2 von 22 |
| Anfragen nur mit Wissens-Rückfall | 20 |
| Organische Treffer | 20 von 188 |
| Rückfall-Anteil | 89 % |
| Aussagekraft | eingeschraenkt |

_Nur organische Treffer gehen in Rang und Wettbewerb ein. Der Wikipedia-Rückfall verhindert leere Läufe, ist aber kein Ranking._

## Abrufbudget heute

| Anbieter | Abrufe | Limit |
|---|---|---|
| searxng | 2 | 400 |
| wikipedia | 20 | 300 |

## Eigene Sichtbarkeit

| Suchbegriff | Rang | Vorher | Δ | Quelle |
|---|---|---|---|---|
| FranksFinanzcheck | 1 | 1 | · 0 | searxng |

## Wettbewerb

| Domäne | Treffer | Top 3 | Ø Rang | Bester Rang |
|---|---|---|---|---|
| franksfinanzcheck.de | 2 | 2 | 1.5 | 1 |
| mastodon.social | 2 | 1 | 5.5 | 3 |
| ing.de | 1 | 1 | 1.0 | 1 |
| bank99.at | 1 | 1 | 2.0 | 2 |
| lexware.de | 1 | 1 | 3.0 | 3 |
| github.com | 1 | 0 | 4.0 | 4 |
| peaks.com | 1 | 0 | 4.0 | 4 |
| ndr.de | 1 | 0 | 5.0 | 5 |
| opnxng.com | 1 | 0 | 5.0 | 5 |
| finanzcheck.com | 1 | 0 | 6.0 | 6 |
| meetadam.io | 1 | 0 | 6.0 | 6 |
| finanzchecks.de | 1 | 0 | 7.0 | 7 |

## Störungen

| Suchbegriff | Meldung |
|---|---|
| franksfinanzcheck.de | Kein Anbieter lieferte Treffer für 'franksfinanzcheck.de': searxng: SearXNG: keine Instanz lieferte Treffer – https://priv.au: keine Treffer / https://paulgo.io: keine Treffer / ht |
| Gaskosten senken | Kein Anbieter lieferte Treffer für 'Gaskosten senken': searxng: SearXNG: keine Instanz lieferte Treffer – https://priv.au: keine Treffer / https://paulgo.io: keine Treffer / https: |
| Haushaltsbudget Rechner | Kein Anbieter lieferte Treffer für 'Haushaltsbudget Rechner': searxng: SearXNG: keine Instanz lieferte Treffer – https://priv.au: keine Treffer / https://paulgo.io: keine Treffer / |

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
