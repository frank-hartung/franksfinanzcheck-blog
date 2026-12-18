# Release-Scorecard – die Produktionswahrheit

**Stand:** 2026-12-18 · **Modus:** kandidaten · **Engine:** `scripts/release_scorecard.py` · **SSOT:** `data/release_scorecard.yaml`

> Eine Zeile pro Artikel, acht Dimensionen, ein Wahrheitsort. Was hier rot ist, ist rot – nichts wird weggeklammert.

**Die sechs Fragen – kurz beantwortet (ausführlich: `docs/ANLEITUNG-RELEASE-SCORECARD.md`)**

| Frage | Antwort |
|---|---|
| 1. Was blockiert Veröffentlichung? | jeder Check mit `wirkung: blockiert` in der SSOT – maschinell durchgesetzt (Governance C19) |
| 2. Was warnt nur? | Checks mit `wirkung: warnung` – sichtbar, stoppen nicht |
| 3. Wer entscheidet fachlich? | KI-Autopilot nach festen Regeln (`data/betriebsmodell.yaml`, `scripts/f4_autopilot.py`); im Zweifel streichen oder zurückhalten. Risikoklasse hoch nur mit menschlichem Siegel |
| 4. Falsche Positivmeldungen? | keine zweite Messregel (Scorecard nutzt die Publish-Gate-Collectoren), fail-closed bei nicht führbarem Beweis, befristete Ausnahmen mit Ablaufdatum |
| 5. Fachliche Freigabe? | Risikoklasse hoch: Prüfer + Belegkette + Zahlenprotokoll + `--seal`; sonst AUTO-Bahn der Gate-Kette |
| 6. Nachweis der geprüften Version? | Release-Siegel: SHA-256 je Artikel + Dimensionen + Deploy-Commit in `data/release_scorecard_state.json` (Historie append-only) |

## Gesamtergebnis je Dimension (Live-Bestand)

| Technik | Quellen | Faktenalter | Affiliate-Integrität | Redundanz | YMYL-Risiko | menschliche Freigabe | nächste Überprüfung |
|---|---|---|---|---|---|---|---|
| ❌ blockiert | ⚠️ warnung | ❌ blockiert | ✅ bestanden | ❌ blockiert | ✅ bestanden | ➖ nicht erforderlich | ❌ blockiert |

## Live-Bestand (Artikel für Artikel)

| Artikel | Technik | Quellen | Faktenalter | Affiliate-Integrität | Redundanz | YMYL-Risiko | menschliche Freigabe | nächste Überprüfung | Urteil |
|---|---|---|---|---|---|---|---|---|---|
| `2026-08-10-dsl-wechselbonus-sichern` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-03 | **blockiert** |
| `2026-08-10-sicher-heizen-so-schuetzt-dich-eine-preisgarantie-gas` | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-01 | **freigabe-reif** |
| `2026-08-12-geld-abheben-im-ausland-gebuehren-vermeiden` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (erhöht) | nicht erforderlich | 2027-01-03 | **blockiert** |
| `2026-08-12-preisgarantie-gas-so-sicherst-du-dir-guenstige-tarife-fuer-2026` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-01 | **blockiert** |
| `2026-08-14-gasrechnung-senken-fehler-im-spaetsommer-vermeiden` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-01 | **blockiert** |
| `2026-08-14-internet-dsl-wechseln-praxis-tipps-fuer-den-anbieterwechsel` | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-04 | **freigabe-reif** |
| `2026-08-14-sparen-im-herbst-die-besten-spartipps-fuer-die-goldene-jahreszeit` | ⚠️ warnung | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2026-12-29 | **warnung** |
| `2026-08-14-wlan-verbessern-so-bringst-du-speed-in-jede-ecke` | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-04 | **freigabe-reif** |
| `2026-08-17-abos-und-vertraege-stiller-posten-haushaltsplan` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (erhöht) | nicht erforderlich | 2027-01-04 | **blockiert** |
| `2026-08-17-kostenloses-girokonto-so-findest-du-ein-konto-ohne-gebuehren` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (erhöht) | nicht erforderlich | 2027-01-01 | **blockiert** |
| `2026-08-18-wohngebaeudeversicherung-vergleich-worauf-du-achten-musst` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (hoch, freigegeben) | vorhanden | 2027-01-05 | **blockiert** |
| `2026-08-19-dsl-vergleich-so-findest-du-guenstigeres-internet` | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-04 | **freigabe-reif** |
| `2026-08-19-energiediebe-stoppen-so-kannst-du-stromfresser-finden` | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2026-12-22 | **freigabe-reif** |
| `2026-08-20-so-findest-du-den-richtigen-dsl-tarif-fuer-dein-zuhause` | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-04 | **freigabe-reif** |
| `2026-08-21-haushaltsbuch-fuehren-app-excel-oder-papier` | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2026-12-19 | **freigabe-reif** |
| `2026-08-21-mietwagen-buchen-ohne-kaution-fallen-urlaub` | ⚠️ warnung | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2026-12-29 | **blockiert** |
| `2026-08-24-mehr-freiheit-durch-verzicht-clevere-frugalismus-tipps` | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2026-12-19 | **freigabe-reif** |
| `2026-08-24-preisgarantie-gas-so-schuetzt-du-dich-vor-preisspruengen` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-01 | **blockiert** |
| `2026-08-26-dns-server-wechseln-schnelleres-sichereres-internet` | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-12 | **freigabe-reif** |
| `2026-08-26-handytarif-vergleichen-2026-guenstige-tarife` | ⚠️ warnung | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-04 | **blockiert** |
| `2026-08-26-kfz-versicherung-vergleich-bis-zu-800-euro-sparen` | ❌ blockiert | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (hoch, freigegeben) | vorhanden | 2027-01-05 | **blockiert** |
| `2026-08-26-tagesgeld-zinsen-2026-die-besten-zinssaetze-im-vergleich` | ⚠️ warnung | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (erhöht) | nicht erforderlich | 2027-01-05 | **warnung** |
| `2026-08-26-warmwasser-sparen-rechnung-hinter-dem-hahn` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (erhöht) | nicht erforderlich | 2027-01-05 | **blockiert** |
| `2026-08-28-lastschrift-und-dauerauftrag-abbuchungen-pruefen` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (erhöht) | nicht erforderlich | 2027-01-05 | **blockiert** |
| `2026-08-31-nachtstrom-tarife-wann-sich-ein-doppeltarifzaehler-noch-lohnt` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (erhöht) | nicht erforderlich | 2027-01-05 | **blockiert** |
| `2026-08-31-stoerung-beim-internetanbieter-so-sicherst-du-deine-rechte` | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (erhöht) | nicht erforderlich | 2027-01-05 | **freigabe-reif** |
| `2026-09-02-september-roadtrip-clevere-wege-zum-mietwagen-schnaeppchen` | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2026-12-26 | **freigabe-reif** |
| `2026-09-03-kreditkarte-vergleichen-kostenlos-sicher-bezahlen` | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (erhöht) | nicht erforderlich | 2026-12-19 | **freigabe-reif** |
| `2026-09-04-digitaler-turbo-warum-der-dns-hack-dein-netz-beschleunigt` | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-12 | **freigabe-reif** |
| `2026-09-04-finanzielle-freiheit-erreichen-denke-dich-reich` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2026-12-20 | **blockiert** |
| `2026-09-04-umzug-mit-internet-anschluss-und-rufnummer-mitnehmen` | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (erhöht) | nicht erforderlich | 2027-01-11 | **freigabe-reif** |
| `2026-09-07-frugalismus-tipps-mehr-freiheit-durch-bewussten-konsum` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2026-12-20 | **blockiert** |
| `2026-09-07-frugalismus-tipps-so-vermeidest-du-teure-alltagsfehler` | ⚠️ warnung | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2026-12-21 | **warnung** |
| `2026-09-07-heizkosten-senken-mit-diesen-strategien-sparst-du-sofort` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ❌ blockiert | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-01 | **blockiert** |
| `2026-09-09-notgroschen-die-wahrheit-ueber-das-finanzielle-polster` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-05 | **blockiert** |
| `2026-09-11-5-einfache-frugalismus-tricks-fuer-den-alltag` | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2026-12-21 | **freigabe-reif** |
| `2026-09-11-50-30-20-regel-beherrsche-dein-budget-im-jahr-2026` | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2026-12-21 | **freigabe-reif** |
| `2026-09-11-guenstig-durch-den-winter-heizungs-check-im-spaetsommer` | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-01 | **freigabe-reif** |
| `2026-09-11-standby-kosten-reduzieren-so-entlarvst-du-stromfresser` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2026-12-25 | **blockiert** |
| `2026-09-20-finanzieller-puffer-wie-viel-notgroschen-ist-genug` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-07 | **blockiert** |
| `2026-09-20-gasrechnung-senken-so-bereitest-du-dich-im-spaetsommer-vor` | ❌ blockiert | ✅ bestanden | ✅ bestanden | ✅ bestanden | ❌ blockiert | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-01 | **blockiert** |
| `2026-09-20-gasrechnung-senken-spaetsommer-check-spart-hunderte-euro` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-01 | **blockiert** |
| `2026-09-21-grundversorgung-strom-und-gas-was-sie-leistet` | ❌ blockiert | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (erhöht) | nicht erforderlich | 2027-01-07 | **blockiert** |
| `2026-09-23-einlagensicherung-wie-viel-guthaben-geschuetzt-ist` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (erhöht) | nicht erforderlich | 2027-01-07 | **blockiert** |
| `2026-09-24-internet-dsl-update-was-sich-jetzt-fuer-dich-aendert` | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-07 | **freigabe-reif** |
| `2026-09-27-wlan-verstaerker-vs-mesh-wlan-was-brauchst-du-wirklich` | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-11 | **freigabe-reif** |
| `2026-09-28-zaehlerstand-ablesen-und-melden-schaetzwerte-vermeiden` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (erhöht) | nicht erforderlich | 2027-01-08 | **blockiert** |
| `2026-09-30-grosseinkauf-und-vorrat-wann-bevorraten-sich-rechnet` | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-11 | **freigabe-reif** |
| `2026-09-30-last-minute-urlaub-so-schnappst-du-dir-das-sommer-schnaepp` | ⚠️ warnung | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-06 | **blockiert** |
| `2026-10-02-gasabschlag-berechnen-so-planst-du-die-heizsaison-richtig` | ❌ blockiert | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-02 | **blockiert** |
| `2026-10-02-preiswert-surfen-so-findest-du-den-optimalen-dsl-anschluss` | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2026-12-27 | **freigabe-reif** |
| `2026-10-02-weihnachten-budget-planen-ohne-schulden-durch-die-feiertage` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-02 | **blockiert** |
| `2026-10-05-bueroausstattung-steuerlich-clever-absetzen-so-vermeidest` | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (erhöht) | nicht erforderlich | 2026-12-27 | **freigabe-reif** |
| `2026-10-05-erster-eigener-haushalt-fixkosten-richtig-ordnen` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-13 | **blockiert** |
| `2026-10-07-7-gewohnheiten-fuer-finanzielle-freiheit` | ❌ blockiert | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2026-12-30 | **blockiert** |
| `2026-10-07-campingurlaub-2026-clever-sparen-ohne-komfortverlust` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-03 | **blockiert** |
| `2026-10-07-dsl-anbieter-wechseln-warum-treue-dich-bares-geld-kostet` | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (erhöht) | nicht erforderlich | 2026-12-30 | **freigabe-reif** |
| `2026-10-07-handyvertrag-kuendigen-raus-aus-der-kostenfalle-verlaengerung` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (erhöht) | nicht erforderlich | 2026-12-31 | **blockiert** |
| `2026-10-07-urlaub-sparen-7-clevere-wege-deine-kasse-zu-fuellen` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-02 | **blockiert** |
| `2026-10-07-wie-smart-home-geraete-deine-stromrechnung-wirklich-druecken` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2026-12-31 | **blockiert** |
| `2026-10-09-balkonkraftwerk-foerderung-so-holst-du-dir-geld-zurueck` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-02 | **blockiert** |
| `2026-10-09-energiekosten-senken-smarte-helfer-fuer-den-haushalt` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2026-12-28 | **blockiert** |
| `2026-10-09-vpn-zuhause-schutzschild-oder-unnoetige-fixkosten-falle` | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-07 | **freigabe-reif** |
| `2026-10-12-dein-weg-zu-geringeren-monatskosten-schritt-fuer-schritt` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-03 | **blockiert** |
| `2026-10-12-energieausweis-was-das-dokument-fuer-deine-fixkosten` | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-09 | **freigabe-reif** |
| `2026-10-12-haushaltskosten-reduzieren-so-gewinnst-du-die-kontrolle` | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2026-12-31 | **freigabe-reif** |
| `2026-10-12-kleine-energiespar-tricks-die-deine-kosten-sofort-senken` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-09 | **blockiert** |
| `2026-10-12-waermepumpe-vs-gasheizung-2026-so-entscheidest-du-richtig` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-03 | **blockiert** |
| `2026-10-23-stromkosten-senken-clevere-haushaltsgeraete-im-ueberblick` | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-01 | **freigabe-reif** |
| `2026-10-24-bankgebuehren-senken-7-schritte-zum-guenstigeren-konto` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2026-12-28 | **blockiert** |
| `2026-10-24-energieeffizienz-im-haushalt-5-schnelle-spartricks` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2026-12-31 | **blockiert** |
| `2026-10-24-etf-sparplan-starten-schritt-fuer-schritt-zum-monatlichen` | ⚠️ warnung | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (erhöht) | nicht erforderlich | 2027-01-01 | **warnung** |
| `2026-10-25-strategisch-sparen-so-kannst-du-deine-reisekasse-fuellen` | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-07 | **freigabe-reif** |
| `2026-10-27-frugalismus-familie-clever-sparen-ohne-verzicht` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-22 | **blockiert** |
| `2026-10-28-flugvergleich-im-winter-so-findest-du-echte-billigfluege` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2026-12-19 | **blockiert** |
| `2026-10-28-oekostrom-anbieter-wechseln-sicher-gruen-und-bezahlbar` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ❌ blockiert | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-24 | **blockiert** |
| `2026-10-30-gaspreiserhoehung-sonderkuendigungsrecht-raus-aus-dem` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-02-01 | **blockiert** |
| `2026-11-01-energieeffiziente-geraete-so-sinken-deine-fixkosten` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2026-12-14 (überfällig) | **blockiert** |
| `2026-11-01-flugverspaetung-entschaedigung-so-holst-du-dein-geld-zurueck` | ⚠️ warnung | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2026-12-16 (überfällig) | **blockiert** |
| `2026-11-05-waschmaschine-beladen-weniger-kosten-bei-jedem-waschgang` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2026-12-20 | **blockiert** |
| `2026-11-10-fenster-abdichten-so-stoppst-du-zugluft-an-alten-rahmen` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2026-12-29 | **blockiert** |
| `2026-11-10-kaffeemaschine-stromverbrauch-was-kostet-die-tasse-kaffee` | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2026-12-24 | **freigabe-reif** |
| `2026-11-10-wlan-frust-loesen-so-findest-du-den-besten-router-standort` | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-02-07 | **freigabe-reif** |
| `2026-11-12-wie-viel-streaming-bandbreite-du-wirklich-brauchst-dein` | ⚠️ warnung | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-02-07 | **warnung** |
| `2026-11-13-geschenkkarte-was-du-beim-kauf-und-aufladen-wissen-musst` | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2026-12-28 | **freigabe-reif** |
| `2026-11-13-geschirrspueler-voll-so-sparst-du-wasser-und-strom` | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2026-12-24 | **freigabe-reif** |
| `2026-11-13-mesh-wlan-nachruesten-schluss-mit-funkloechern-in-der-wohnung` | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2026-12-25 | **freigabe-reif** |
| `2026-11-13-secondhand-kleidung-so-erkennst-du-qualitaet-sparst` | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-02-11 | **freigabe-reif** |
| `2026-11-18-gas-anbieter-wechseln-strategien-gegen-hohe-heizkosten` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (erhöht) | nicht erforderlich | 2027-01-06 | **blockiert** |
| `2026-11-20-mehrwegflaschen-pfand-so-optimierst-du-deine-fixkosten` | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2026-12-24 | **freigabe-reif** |
| `2026-11-30-deine-naechtliche-grundlast-strom-so-erkennst-du-wo` | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2026-12-27 | **freigabe-reif** |
| `2026-12-16-gaspreisgarantie-nutzen-so-sicherst-du-dir-stabile-tarife` | ❌ blockiert | ⚠️ warnung | ❌ blockiert | ✅ bestanden | ❌ blockiert | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-16 | **blockiert** |

## Was blockiert – nach Prüfung, nicht nach Dimension

_Die Dimension sagt, wo es weh tut; der Check sagt, was zu tun ist. Besitz und Entscheidung stehen in `data/release_scorecard.yaml`._

| Check | Dimension | Wirkung | Entscheidet | Artikel |
|---|---|---|---|---|
| **F4-fachbefund** | faktenalter | blockiert | Maschine (deterministisch/KI-Autopilot) | 47 |
| **T1w-zeichenlaenge-optimum** | technik | warnung | Maschine (deterministisch/KI-Autopilot) | 4 |
| **T5-lesbarkeit** | technik | blockiert | Maschine (deterministisch/KI-Autopilot) | 4 |
| **F1-faktenfrische** | faktenalter | blockiert | Maschine (deterministisch/KI-Autopilot) | 3 |
| **RD1-duplikate** | redundanz | blockiert | Maschine (deterministisch/KI-Autopilot) | 2 |
| **RD2-einzigartigkeit** | redundanz | blockiert | KI-Autopilot hält zurück (kein Handlungsbedarf) | 2 |
| **T6-textverstaendnis** | technik | blockiert | Maschine (deterministisch/KI-Autopilot) | 2 |
| **Q2-quellen-vorhanden** | quellen | warnung | Maschine (deterministisch/KI-Autopilot) | 1 |
| **T1-zeichenlaenge** | technik | blockiert | Maschine (deterministisch/KI-Autopilot) | 1 |

- **RD2-einzigartigkeit** – Schließweg: scripts/check_uniqueness.py U1–U2 (via publish_gate.uniqueness_failures) · betroffen: `2026-10-28-oekostrom-anbieter-wechseln-sicher-gruen-und-bezahlbar`, `2026-12-16-gaspreisgarantie-nutzen-so-sicherst-du-dir-stabile-tarife`

## Offene Fachbefunde (F4) – in Arbeit beim KI-Autopiloten

**526** offene Befunde auf **109** Seiten (live: 178 auf 47 Artikeln) · ältester **49 Tage** · Frist 14 Tage · über der Frist: **244**.

**Ein Prüfdatum schließt keinen Fachbefund.** F1 (Alter) und F4 (Inhalt) sind getrennte Verträge. Kein menschlicher Handlungsbedarf: `scripts/f4_autopilot.py` arbeitet die Befunde täglich ab (Workflow „Faktenfrische (Bestand)“) – Fortgeltung bei reiner Typografie, deterministische Prüfung, KI-Urteil mit Minimal-Korrektur ohne neue Zahlen oder Quellen. Jede Entscheidung steht fassungsgebunden im Ledger (`KI-Autopilot`); der Stand je Befund steht in `BEFUND-AKTE.md`.

⚠️ **271 Befunde** wurden an einem älteren Text erhoben; der Text wurde seither geändert. Entschieden wird der HEUTIGE Text – genau das macht `--entscheiden` fassungsgebunden.

🔴 **Eskalation:** 244 Befunde sind älter als 14 Tage. Der KI-Autopilot nimmt Live-Artikel und die ältesten Befunde zuerst.

_Zusätzlich ist F1 (Faktenalter) blockiert – siehe Deckung unten. Beide Ursachen sind getrennt zu behandeln._

## Faktenfrische-Deckung (der Takt gegen den Bestand)

_Ein Faktenalter wird nicht „plötzlich“ rot: Es wird überfällig, weil der Bestand mehr Prüfungen braucht, als der Takt liefert. Diese Rechnung ist die Ursache der F1-Funde – nicht der F4-Funde._

| Kennzahl | Wert |
|---|---|
| Seiten im Bestand (Posts + Ratgeber) | 176 |
| Fällig heute / überfällig | 19 / 11 |
| Bedarf | 4,23 Prüfungen/Tag (29,6/Woche) |
| Angebot | 19,00/Tag (Budget 19 × 1,00 Läufe/Tag) |
| **Deckung** | **449 %** |
| Rückstand abgebaut | in 0 Tagen (Frist 7 Tage) |
| Nächste Frist | `2026-08-21-haushaltsbuch-fuehren-app-excel-oder-papier` am 2026-12-19 (in 1 Tagen) |
| Empfohlenes Budget | 19 je Lauf (Limit 23) |
| Spitzentag (#1039) | ✅ mitgemessen (50 Bündeltage, kein Befund) |

✅ Deckung ausreichend: Der Takt kann den Bestand halten. Ein roter Faktenstand ist damit ein echter Inhaltsbefund (F4), kein Kadenz-Artefakt.

## Blockierende Funde (51 Artikel)

### `2026-08-10-dsl-wechselbonus-sichern` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 1b7c9b9cac0290f71242 (luecke): Aktuelle Wechselangebote ermöglichen oft Einsparungen von ca. 10 € bis 25 € pro Monat im Vergleich zu veralteten Bestandskundentarifen.

### `2026-08-12-geld-abheben-im-ausland-gebuehren-vermeiden` (blockiert, Risikoklasse erhoeht)

- **F4-fachbefund** [faktenalter]: 1d4095501e717fb30d7b (luecke): Der Hinweis auf einen „Wochenend‑Effekt“ bei Devisenkursen wird ohne Quellenangabe gemacht.; 77520584b5afd8ebd7f7 (luecke): Es wird angegeben, dass der Kurs am Automaten häufig über dem Referenzkurs der Bank liegt, jedoch fehlt ein Beleg dafür.; a3be3d50280d4fe0a1d8 (luecke): Der Artikel behauptet, dass der Betreiber des Automaten ein eigenes Entgelt verlangt, ohne dafür eine Quelle anzugeben.; d6cc7bae16dead3e610b (praezision): Die Empfehlung, nur Automaten von Banken und nicht von Aufstellern in Touristenzonen zu nutzen, ist unspezifisch und nicht durch Daten belegt.

### `2026-08-12-preisgarantie-gas-so-sicherst-du-dir-guenstige-tarife-fuer-2026` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 30caa57be394afb62947 (luecke): Für den angeführten BDEW-Durchschnittspreis von 11,93 Cent/kWh fehlt in den Recherche-Fundstellen ein entsprechender Beleg.; 32a3ea879f2cf126b3a7 (luecke): Der Artikel lässt den in der Quelle explizit genannten Regulierungsrahmen der 'Unternehmenspflichten' unerwähnt, der für den Schutz der Verbraucher beim Anbieterwechsel zentral ist.; 58c4402b0ff3bc45d5cc (luecke): Die genannten Sonderkündigungsrechte bei einseitiger Preiserhöhung werden in den bereitgestellten Quellen nicht behandelt.; 5a33a73fefff74aa0a57 (luecke): Keine Quelle aus den bereitgestellten URLs bestätigt die Pflicht zur ein‑monatigen Vorabinformation bei Preisänderungen für Haushaltskunden.; c583efe1ce02df3ca2d7 (luecke): Die im Artikel genannte Ersparnis-Berechnung der Bundesnetzagentur für Januar 2026 (360 €) wird durch die allgemeine Übersichtsseite der Behörde nicht gestützt.; d6ae25dfbe5a1b2f622d (luecke): Keine der angegebenen Quellen erklärt die Funktionsweise von Pakettarifen und die mögliche Verfall‑Risiken bei Unterverbrauch.

### `2026-08-14-gasrechnung-senken-fehler-im-spaetsommer-vermeiden` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 15d4cb6e0ced7db9fe34 (luecke): Bei angenommenen 18.000 kWh im Jahr ergibt ein Cent Unterschied je kWh rechnerisch 180 € im Jahr.; d1c2882100e34a8e3f00 (praezision): Ein sehr kleiner Preis je kWh geht oft mit einem hohen Grundpreis einher.

### `2026-08-17-abos-und-vertraege-stiller-posten-haushaltsplan` (blockiert, Risikoklasse erhoeht)

- **F4-fachbefund** [faktenalter]: 3a3269aa4a2e95d780ad (luecke): Ein Jahresabo ohne Abbuchung im letzten Monat ist im Haushalt trotzdem eine laufende Verpflichtung

### `2026-08-17-kostenloses-girokonto-so-findest-du-ein-konto-ohne-gebuehren` (blockiert, Risikoklasse erhoeht)

- **F4-fachbefund** [faktenalter]: 1dbeb2f8c51e78d11d49 (luecke): Behauptung, dass klassische Filialbanken jährlich 150 € bis 250 € an reinen Gebühren kosten, ist unbelegt.; 33e736ac6afe996b491a (luecke): Behauptung, dass Echtzeit‑Überweisungen bei kostenlosen Konten generell gebührenfrei sind, fehlt jede Quelle.; 96b7b7768d402884810c (luecke): Aussage, dass Einlagen bis 100.000 € durch die deutsche Einlagensicherung geschützt sind, wird nicht belegt.; a25bb6bbcb25ba8b0e22 (luecke): Angabe von Dispozinsen von 8 % bis 11 % ohne Quellenangabe.; f94f8ba1e4342e67e45a (luecke): Angabe, dass ein Kontowechsel 120 € bis 180 € im Jahr spart, fehlt jede Quelle.

### `2026-08-18-wohngebaeudeversicherung-vergleich-worauf-du-achten-musst` (blockiert, Risikoklasse hoch)

- **F1-faktenfrische** [faktenalter]: 49 Tage seit letzter Prüfung (Intervall 45 Tage, YMYL) – keine Veröffentlichung ohne aktuellen Beleg
- **F4-fachbefund** [faktenalter]: 06c02adb918539c238ae (luecke): Es fehlt der Hinweis auf den Regulierungsrahmen zur im Koalitionsvertrag angekündigten Weiterentwicklung der Elementarschadenversicherung, was für die langfristige Planung relevant ist.; 0b56f83262a9287aa88a (luecke): wenn ein einzelner Schaden schnell 8.000 € oder 15.000 € kosten kann; 1250f1754d0a4bb1bf2b (praezision): Die Begründung für das Risiko bleibt vage. Die Fundstelle präzisiert, dass das finanzielle Risiko für Eigentümer durch die Klimakrise und die Zunahme von Extremwetter konkret wächst.; 271a1deaa6d916cbdf35 (luecke): alter Standardtarif ... 580 € | günstiger Basistarif ... 285 € | starker Tarif ... 395 € | teurer Filialtarif ... 735 €; 3079351263f58920fe35 (praezision): Ein Aufpreis von ein paar zig oder einigen hundert Euro pro Jahr wirkt plötzlich klein; 3c00a2866c1ae39221a6 (luecke): Es fehlt die Einordnung der Marktlage: Rund acht Millionen Wohngebäude in Deutschland verfügen aktuell über keinen Schutz gegen Elementarschäden wie Hochwasser oder Starkregen.; 3f2884379fc837769bc7 (praezision): Elementarschutz ist oft ein extra Baustein; 57081ee4e7dd07aeb8ad (luecke): Der Artikel nennt keine Marktdaten zur Verbreitung des Schutzes. Laut VZBV sind rund acht Millionen Wohngebäude in Deutschland nicht gegen Naturgefahren wie Hochwasser und Starkregen versichert.; 5769c3c4a5d0d1633494 (praezision): Elementarschutz ist oft ein extra Baustein.; 77f731c5501a6b8f3c6f (luecke): ohne Selbstbeteiligung | 420 € | 500 € Selbstbeteiligung | 380 € | 1.000 € Selbstbeteiligung | 340 €; 7890acbc296922e688ac (praezision): Die Deklaration als "wichtigste Vergleichsregel" ist ein unbelegtes Pauschalurteil; die Fundstellen priorisieren stattdessen die existenzielle Risikoabdeckung von Naturgefahren.; 801e27d72e94324054bb (praezision): Die Begründung für die Relevanz bleibt allgemein; die Quelle präzisiert das finanzielle Risiko durch die Klimakrise und die Zunahme von Extremwetterereignissen.; 80b7cbed15a631a51e6a (praezision): Die Begründung für die Wichtigkeit des Schutzes sollte den direkten Zusammenhang mit der Klimakrise und der Zunahme von Extremwetterereignissen laut Verbraucherschutz nennen.; 91c4c4469ebbe25123e2 (luecke): Der Artikel nennt keine Marktdaten zur Versicherungslücke; laut VZBV sind rund acht Millionen Wohngebäude in Deutschland nicht gegen Naturgefahren wie Hochwasser und Starkregen versichert.; a4bf64b9c8e925f6b4a1 (luecke): Der Artikel nennt keine Marktdaten zur Verbreitung des Schutzes; laut vzbv sind rund acht Millionen Wohngebäude in Deutschland nicht gegen Elementarschäden wie Hochwasser und Starkregen versichert.; a68e23b0ffab97e91916 (luecke): Standard sind meist Feuer, Leitungswasser, Sturm und Hagel.; b0c9d35baec72cee98cf (luecke): Der relevante Regulierungsrahmen fehlt; der vzbv fordert aktuell eine gesetzliche Weiterentwicklung (Pflichtversicherung), um das wachsende finanzielle Risiko durch die Klimakrise abzufedern.; c05585d8490a00ed6a2d (luecke): Der Artikel versäumt es, die Klimakrise als Ursache für das steigende Risiko zu benennen; laut vzbv nimmt Extremwetter zu, was den Elementarschutz zur finanziellen Notwendigkeit macht.; cbe3541943b9f672a035 (luecke): Der relevante Regulierungsrahmen fehlt: Der vzbv fordert von der Bundesregierung eine Weiterentwicklung der im Koalitionsvertrag angekündigten Elementarschadenversicherung.; de2155e8bea3393a4885 (luecke): Es fehlt der Hinweis auf den aktuellen Regulierungsrahmen; der VZBV verweist auf die im Koalitionsvertrag angekündigte Weiterentwicklung der Elementarschadenversicherung.; e123244a63264d09c1c0 (luecke): Der Artikel nennt keine Marktdaten zur Verbreitung des Elementarschutzes; laut VZBV sind aktuell rund acht Millionen Wohngebäude in Deutschland nicht gegen Naturgefahren versichert.

### `2026-08-21-mietwagen-buchen-ohne-kaution-fallen-urlaub` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 0051151e6c46f4c2bdb3 (luecke): Der Artikel nennt eine Kautionshöhe von 900 € bis 2.500 €, ohne dass die Verbraucherzentrale diese Spanne angibt.; 0790f52160dfaa819917 (luecke): Die angegebene Ersparnis von 145 € bei einer einwöchigen Anmietung ist nicht durch Zahlen der Verbraucherzentrale gedeckt.; 53c3fde8e986e6560890 (luecke): Die Behauptung, dass Flughafen‑Mietstationen 15 %‑25 % teurer sind, wird von der Verbraucherzentrale nicht bestätigt.; 7bcf175b7cea3864945f (luecke): Angaben zur Selbstbeteiligung von 900 € bis 1.500 € sind nicht durch die Quelle gestützt.; 86eddc83fca5e493c162 (luecke): Die Aussage, dass die Kaution 3 bis 21 Werktage blockiert bleibt, ist nicht belegt.; 89adecebaae75c147402 (luecke): Die Aussage, dass eine „Zero‑Excess“-Option die Kaution komplett auf 0 € senkt und dafür 5 €‑12 € pro Tag kostet, wird von der Verbraucherzentrale nicht belegt.; a1a269b73a1b9c2dfc88 (luecke): Der Hinweis, dass eine Vollkasko ohne Selbstbeteiligung nur 3 €‑8 € pro Tag mehr kostet, fehlt in den Angaben der Verbraucherzentrale.; d5fb8c9586bba14c7d5c (luecke): Preisangaben für Zusatzfahrer (8 €–15 € pro Tag) fehlen einer fundierten Quelle.; dc6c6317742d5982ffa4 (luecke): Keine Quelle belegt die genannte Kautionshöhe von 900 € bis 2.500 € bei Mietwagen.

### `2026-08-24-preisgarantie-gas-so-schuetzt-du-dich-vor-preisspruengen` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 8f979be0c97c3b1b430f (praezision): Unklar, welche Preisbestandteile exakt von einer Preisgarantie erfasst werden; die Aussage fehlt an einer konkreten Definition.; 98d628db587d892c4b1b (luecke): Keine Quelle belegt, dass für die Grundversorgung strengere Regeln nach § 5 StromGVV/GasGVV gelten.; a695026c0271f3b73c46 (praezision): Die pauschale Aussage, dass bei jeder einseitigen Preisänderung grundsätzlich Sonderkündigungsrecht besteht, ist zu allgemein und nennt keine gesetzlichen Voraussetzungen.; ae5c1cc959922995cf1b (luecke): Keine Quelle belegt, dass beim Lieferantenwechsel der technische Anschluss unverändert bleibt und bei Verzögerung Grund‑ oder Ersatzversorgung greift.

### `2026-08-26-handytarif-vergleichen-2026-guenstige-tarife` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 3e0c5fa74179e97866b8 (luecke): Preisangabe 9,99 € monatlich ohne Quelle; ae90ebae2842ff9f97f1 (praezision): Aussage über Downloadwert vs Gesprächsqualität ohne Beleg; fcb8168c18bd423c5180 (praezision): Unterschiedliche Aufgaben von 2‑Jahres‑ vs monatlich kündbarem Vertrag ohne Beleg

### `2026-08-26-kfz-versicherung-vergleich-bis-zu-800-euro-sparen` (blockiert, Risikoklasse hoch)

- **T1-zeichenlaenge** [technik]: Zeichenlänge zu-kurz/zu-lang (check_length.py)
- **T5-lesbarkeit** [technik]: Flesch 51.5 (Mindestwert 60) – ein Artikel unter dieser Schwelle zieht den Bestands-Durchschnitt nach unten (#585)

### `2026-08-26-warmwasser-sparen-rechnung-hinter-dem-hahn` (blockiert, Risikoklasse erhoeht)

- **F4-fachbefund** [faktenalter]: 14a502160c6c539cc949 (praezision): Bei Kostensteigerungen wird nur zur Nachfrage geraten; aktuelle Urteile zeigen jedoch, dass Preiserhöhungen (wie bei ExtraEnergie) unzulässig sein können und rechtlich angefochten werden sollten.; 278d89267d9122a1e9d8 (luecke): Angaben zu gesetzlichen Vorgaben für Warmwassertemperaturen zur Vermeidung von Legionellen werden nicht durch die bereitgestellten Quellen gestützt.; 450c3aa629342062825e (luecke): Die Aussage, dass Warmwasser der zweitgrößte Kostenposten im Haushalt ist, wird nicht durch eine der bereitgestellten Quellen belegt.; 6f15e221c937801bf8c6 (luecke): Der Ratgeber rät zur Nutzung des eigenen Tarifs für Berechnungen, lässt aber die laut vzbv für 49 % der Haushalte unklare Unterscheidung zwischen Grundversorgung und Sonderverträgen aus.; 7601167c9f3560093fb0 (luecke): Die Behauptung, dass Warmwasser in der Heizkostenabrechnung üblicherweise als eigener Block ausgewiesen wird, fehlt eine Quellenangabe.; 7efbcd7a4275fe1577bb (luecke): Verweise auf die Verbraucherzentrale (Tipps zum Heizkosten sparen, Heizung optimieren) können nicht mit den angegebenen Fundstellen belegt werden.; 955e7ce750cd60cbfb4c (praezision): Die Annahme einer stabilen Tarifbasis ist riskant, da Anbieter trotz langjähriger Preisgarantien die Belieferung kurzfristig einstellen können, was Sammelklagen der VZBV nach sich zieht.; 971a719f94ca492f640e (luecke): Der Preis von 0,30 € pro Kilowattstunde in der Modellrechnung ist nicht mit einer Quelle belegt.; 9bb3978a2857df956e0c (luecke): Die Aufforderung zur Nutzung des eigenen Tarifs ignoriert, dass 49 % der Haushalte den Unterschied zwischen teurer Grundversorgung und Sonderverträgen nicht kennen.; cb5a134476563731ba2f (praezision): Die Kalkulation mit dem eigenen Tarif ist unpräzise, da Marktdaten zeigen, dass Preiserhöhungen (z. B. ExtraEnergie) oft unzulässig sind und die Rechenbasis verfälschen.; f34a58e7513ee2b08339 (luecke): Die Verlässlichkeit von Tarifen mit Preisgarantien ist aktuell eingeschränkt, da Anbieter wie grüüün die Belieferung trotz langfristiger Zusagen eingestellt haben.

### `2026-08-28-lastschrift-und-dauerauftrag-abbuchungen-pruefen` (blockiert, Risikoklasse erhoeht)

- **F4-fachbefund** [faktenalter]: 1cc830a25d3ae505dd0e (praezision): Die Frist von acht Wochen gilt für autorisierte Lastschriften (ohne Angabe von Gründen). Bei unautorisierten Lastschriften (ohne Mandat) beträgt die gesetzliche Frist zur Rückgabe 13 Monate.; 32f827af8f4695488e97 (praezision): Banken dürfen vom Zahler (Kontoinhaber) in der Regel kein Entgelt für eine Rücklastschrift verlangen, die mangels Deckung oder wegen eines berechtigten Widerspruchs erfolgt.; 642d9c53e557ff642257 (luecke): Es fehlt der Hinweis auf die gesetzliche 13-Monats-Frist gemäß Zahlungsdiensterecht (PSD2) für die Meldung nicht autorisierter oder fehlerhafter Kartenzahlungen.; 8230373c2c33722d66d8 (praezision): Die Bezeichnung als 'wirksamste Maßnahme' ist ein Superlativ ohne messbare Datenbasis oder Vergleich mit anderen Sicherheitsmechanismen.; efee7b0cefffa501cc57 (praezision): Stromabschläge sind untypisch für Daueraufträge, da sich die Beträge nach Jahresabrechnungen meist ändern; hier ist die Lastschrift der Standard, um Zahlungsfehler zu vermeiden.

### `2026-08-31-nachtstrom-tarife-wann-sich-ein-doppeltarifzaehler-noch-lohnt` (blockiert, Risikoklasse erhoeht)

- **F4-fachbefund** [faktenalter]: dc1e5d50a58f50e0ade1 (luecke): Die verlinkte Seite der Bundesnetzagentur ist eine reine Navigations-Übersicht und enthält keine der im Text versprochenen Beschreibungen zu Tarifbestandteilen oder Preisregelungen.

### `2026-09-04-finanzielle-freiheit-erreichen-denke-dich-reich` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 20c08cb650ef6e24af64 (luecke): Der Ratgeber vernachlässigt bei der Kalkulation der Sparfähigkeit die massive Preissteigerung bei Energie (+14,9 %), die das Budget für monatliche Sparraten erheblich belastet.; 6aafb23c0c6dbb06ce3b (veraltet): Die im Rechenbeispiel zur Realrendite genutzte Inflationsrate von 2 % ist veraltet; die vorläufige Rate für Oktober 2026 beträgt laut Statistischem Bundesamt 2,8 %.

### `2026-09-07-frugalismus-tipps-mehr-freiheit-durch-bewussten-konsum` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 24f05ddc03ffdd50118f (praezision): Die Kalkulation der Fixkostenersparnis bei Energie (Strom/Gas) ist unpräzise, da sie den aktuellen Preisanstieg von +14,9 % bei Energieprodukten nicht einbezieht.; 4816322f061dfdc03bcd (luecke): Bei den Einsparpotenzialen für Lebensmittel fehlt der Bezug zur aktuellen Preissteigerung von +0,4 % bei Nahrungsmitteln.; 7017065ee7c74c7ae452 (veraltet): Der Artikel nutzt Kostenszenarien für 2024/2025, während aktuelle Daten für Oktober 2026 eine Inflationsrate von +2,8 % ausweisen.

### `2026-09-07-heizkosten-senken-mit-diesen-strategien-sparst-du-sofort` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 3a607c5a8d1ea38f6b9c (luecke): Die Verbraucherzentrale nennt rund 6 % weniger Heizenergie pro Grad als Faustwert im Modellfall.
- **RD1-duplikate** [redundanz]: D4-X: Fast-Duplikat über Artikel (Ratio 0.87, content/posts/2026-09-07-heizkosten-senken-mit-diesen-strategien-sparst-du-sofort/index.md ≈ content/posts/2026-09-20-gasrechnung-senken-so-

### `2026-09-09-notgroschen-die-wahrheit-ueber-das-finanzielle-polster` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: e0293a43782c64955b27 (luecke): Selbstständige sollten sechs‑ bis zwölf‑Monats‑Ausgaben als Reserve planen

### `2026-09-11-standby-kosten-reduzieren-so-entlarvst-du-stromfresser` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 7a87eaaa2b863ba8cc46 (luecke): Ein relevanter regulatorischer Rahmen (z. B. Vorgaben der Bundesnetzagentur oder BDEW) wird nicht genannt, obwohl die Fundstelle darauf hinweist, dass solche Vorgaben existieren.; 9d67a5e6bd11212c7c1e (praezision): Die Aussage, dass bestimmte Gerätegruppen (TV‑Ecke, Homeoffice, alte Audio‑Technik) zuerst zu senken „lohnt“, wird ohne messbare Daten oder Vergleichskriterien gemacht.; a54abc1cad73d20fb689 (luecke): Die konkreten Jahreskosten (z. B. 32 € für 10 W Standby) beruhen auf dem nicht belegten Strompreis und werden nicht als Modellrechnung gekennzeichnet.; a7d1cf6485921e117919 (luecke): Der angegebene durchschnittliche Strompreis von 37,3 Cent/kWh (BDEW‑Schnitt) wird ohne Quellenangabe genannt.; a7f69a854430d62a4a3e (luecke): Die Empfehlung, dass ein günstigerer Arbeitspreis der zweite wichtigste Hebel sei, fehlt jede Quelle oder regulatorische Einordnung.

### `2026-09-20-finanzieller-puffer-wie-viel-notgroschen-ist-genug` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 7da9383cbc6a45e1a3ac (praezision): Der Modellwert für Lebensmittel (320 €) wird nicht mit der aktuellen Preissteigerung von +0,4 % abgeglichen, um die Validität der Kalkulationsbasis zu stützen.; da7852bcca291061c39b (praezision): Die Modellrechnung für Fixkosten berücksichtigt nicht die spezifische Teuerung bei Energie (+12,7 %), was bei der Kalkulation von Strom und Gas zu einer Unterdeckung führen kann.

### `2026-09-20-gasrechnung-senken-so-bereitest-du-dich-im-spaetsommer-vor` (blockiert, Risikoklasse standard)

- **RD1-duplikate** [redundanz]: D4-X: Fast-Duplikat über Artikel (Ratio 0.87, content/posts/2026-09-07-heizkosten-senken-mit-diesen-strategien-sparst-du-sofort/index.md ≈ content/posts/2026-09-20-gasrechnung-senken-so-
- **T5-lesbarkeit** [technik]: Flesch 59.8 (Mindestwert 60) – ein Artikel unter dieser Schwelle zieht den Bestands-Durchschnitt nach unten (#585)

### `2026-09-20-gasrechnung-senken-spaetsommer-check-spart-hunderte-euro` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: cbc90c8599328f2fab9b (luecke): Keine Quelle für den behaupteten Preis von 1 Cent pro kWh bei 18.000 kWh Jahresverbrauch, obwohl im Text 180 € Jahresersparnis gerechnet werden.

### `2026-09-21-grundversorgung-strom-und-gas-was-sie-leistet` (blockiert, Risikoklasse erhoeht)

- **T5-lesbarkeit** [technik]: Flesch 56.4 (Mindestwert 60) – ein Artikel unter dieser Schwelle zieht den Bestands-Durchschnitt nach unten (#585)

### `2026-09-23-einlagensicherung-wie-viel-guthaben-geschuetzt-ist` (blockiert, Risikoklasse erhoeht)

- **F4-fachbefund** [faktenalter]: 5c096f87730532352820 (luecke): Gesetze nennen konkrete Auszahlungsfristen im Einlagensicherungsfall.

### `2026-09-28-zaehlerstand-ablesen-und-melden-schaetzwerte-vermeiden` (blockiert, Risikoklasse erhoeht)

- **F4-fachbefund** [faktenalter]: 06bc5a6bc11098317697 (luecke): Keine Quelle für Umrechnungsfaktor von Kubikmetern in Kilowattstunden angegeben.; 471944cae24a034c7c00 (luecke): Keine Quelle für Aufbewahrungsfrist von drei Jahren angegeben.; 780af701a2eaa465d46a (luecke): Behauptung, dass die meisten Versorger Selbstablesungen außerhalb des Fensters akzeptieren, fehlt belegt.

### `2026-09-30-last-minute-urlaub-so-schnappst-du-dir-das-sommer-schnaepp` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 74ebb28f8045ce060b8e (luecke): Keine Quelle für die Angabe, dass Nachlässe von bis zu 50 % nur Einzelfälle sind.

### `2026-10-02-gasabschlag-berechnen-so-planst-du-die-heizsaison-richtig` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 04e40219cb4ff593b415 (praezision): Die Angabe, dass Anbieter den Abschlag auf elf oder zwölf Raten verteilen, ist ohne Beleg ungenau, da die Ratenzahl vertraglich variieren kann.; 1779a7cc061ccc054a53 (praezision): Superlativ, dass Grundversorgung „fast sicher im teuersten Tarif des Marktes“ liegt, ohne Messdaten.; 1b56378df8e0324814ad (luecke): Keine Quelle belegt, dass ein Grad weniger Raumtemperatur rund 6 % Heizenergie spart.; 753d85e326de7fc00df0 (luecke): Angabe zum Sonderkündigungsrecht nach § 41 Abs. 3 EnWG fehlt eine Quelle.; 799c93c89a10fc3cf267 (luecke): Das Sonderkündigungsrecht bei Preiserhöhungen im Winter wird genannt, ohne regulatorische Grundlage zu nennen.; cd81b3d9001b04c0a4e1 (luecke): Die Behauptung, der Grundtarif der Stadtwerke sei ausschließlich eine Notversorgung und nie ein Bestpreis, ist unbelegt.; cd9dc1437a57dc410aa6 (luecke): Keine Quelle belegt, dass ein monatliches Zählerstand‑Ablesen ausreichend ist.
- **T5-lesbarkeit** [technik]: Flesch 59.5 (Mindestwert 60) – ein Artikel unter dieser Schwelle zieht den Bestands-Durchschnitt nach unten (#585)

### `2026-10-02-weihnachten-budget-planen-ohne-schulden-durch-die-feiertage` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 0d3a66e46cf1582223b3 (luecke): Keine Quelle für die „Drittel‑Regel“ (Fest, Tagesgeld, Schulden); 1b5e7d775f46dd8c289b (luecke): Keine Quelle für die Angabe, dass eine vierköpfige Familie mehrere hundert Euro ausgibt; 58f03a64adaaf8125959 (praezision): Während der Artikel vor hohen Kosten für Festmenüs warnt, liegt die Preissteigerung bei Nahrungsmitteln laut Destatis im Oktober 2026 bei lediglich +0,4 % und damit deutlich unter der allgemeinen Inflation.; 762d9fca4959597198f7 (praezision): Unpräzise Preisbehauptung zu Einkauf im November vs. 22. Dezember ohne Datenbasis; a7f5f01ef15a38839a0d (praezision): Die Pauschale für 'Anreise und Mobilität' (10 % des Budgets) berücksichtigt nicht die überdurchschnittliche Preissteigerung bei Energie von +14,9 %, die Fahrtkosten im Vergleich zum Vorjahr massiv verteuern kann.; bcc2bdf06220d5097133 (luecke): Die Modellrechnung für das Weihnachtsbudget (600 €) lässt die aktuelle Teuerungsrate unberücksichtigt. Laut Statistischen Bundesamt liegt die Inflationsrate im Oktober 2026 bei +2,8 %, was als Referenzwert für die Budgetplanung zum Vorjahr fehlt.

### `2026-10-05-erster-eigener-haushalt-fixkosten-richtig-ordnen` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 02441382ad867abc6391 (luecke): Die Nebenkostenvorauszahlung wird als feste Größe behandelt. Sie ist eine Prognose. Am Ende des Jahres wird abgerechnet, und die Abweichung kann in beide Richtungen gehen.; 42ccdfc1be1b43090a40 (luecke): Ein niedriger Startpreis mit teurem Gerät und hoher Folgegebühr ist über 24 Monate nicht günstiger als ein höherer Preis ohne Zusatzkosten; das ist ein Modellwert.; a67440a0785b3016ff83 (praezision): Ein Wechsel ist heute meist in wenigen Wochen erledigt.; c92de62eaad3f27928c1 (luecke): Der Gesetzgeber begrenzt die erste Bindung auf höchstens zwei Jahre. Danach kannst du mit einem Monat Vorlauf aussteigen.

### `2026-10-07-7-gewohnheiten-fuer-finanzielle-freiheit` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 25d6b9a720f981e8e9df (praezision): Bei der Bewertung flexibler Kosten sollte die moderate Preisentwicklung bei Nahrungsmitteln (+0,4 %) den stark steigenden Energiekosten gegenübergestellt werden, um Sparpotenziale zu priorisieren.; c877eeff8842942c0071 (praezision): Die allgemeine Budget-Transparenz ist ohne Einbezug der Inflationsrate von 2,8 % unvollständig, da Preissteigerungen die Planungssicherheit der 'festen Kosten' kontinuierlich untergraben.
- **T6-textverstaendnis** [technik]: R15-PHRASEN-DOPPEL: identische 10-Wort-Sequenz im Fließtext: „…darum geht es hier konkret sieben gewohnheiten für finanzielle freiheit…“ – doppelte Passage, manuell reparieren; R15-PHRASEN-DOPPEL: identische 10-Wort-Sequenz im Fließtext: „…genau das ist der hebel sieben gewohnheiten für finanzielle freiheit…“ – doppelte Passage, manuell reparieren

### `2026-10-07-campingurlaub-2026-clever-sparen-ohne-komfortverlust` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 13f8cc92fccd1df81bd0 (praezision): Ein teurerer Platz kann sich lohnen, wenn er wichtige Leistungen schon enthält.; a1617bdcc28149802f6d (praezision): Ein günstiger Stellplatz kann mehr Fahrten oder zusätzliche Anschaffungen nötig machen.

### `2026-10-07-handyvertrag-kuendigen-raus-aus-der-kostenfalle-verlaengerung` (blockiert, Risikoklasse erhoeht)

- **F4-fachbefund** [faktenalter]: 26b1c694d76bcc7af50f (luecke): Der Ratgeber versäumt es, den für den Verbraucherschutz zentralen Regulierungsrahmen der 'Unternehmenspflichten' zu nennen, den die Bundesnetzagentur explizit als Fachthema führt.; 9593e535bce55f4283e6 (praezision): Die Empfehlung zum Preisvergleich lässt den aktuellen Marktdruck (sinkende Umsätze bei O2) außer Acht, der für die Verhandlung von Rückholangeboten bei Kündigung entscheidend sein kann.

### `2026-10-07-urlaub-sparen-7-clevere-wege-deine-kasse-zu-fuellen` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 5204dfa2373f7ace266c (luecke): Keine Quelle belegt die Empfehlung der Verbraucherzentrale, größere Ausgaben vorauszuplanen.; d6c7c3fa163d2d132d7f (luecke): Keine Quelle belegt, dass der erste angezeigte Preis selten die ganze Reise abdeckt.

### `2026-10-07-wie-smart-home-geraete-deine-stromrechnung-wirklich-druecken` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: a10511ed618384aa7b88 (luecke): Der Artikel nennt keine regulatorischen Vorgaben oder Zertifizierungen (z. B. CE‑Kennzeichnung, Sicherheitsanforderungen) für Smart‑Home‑Geräte, obwohl solche Vorgaben von der Bundesnetzagentur beschrieben werden.

### `2026-10-09-balkonkraftwerk-foerderung-so-holst-du-dir-geld-zurueck` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: a74029dd4e284794d697 (luecke): Eine separate Meldung beim Netzbetreiber ist im Standardfall nicht mehr nötig.; c45ea4bb1a6f2330679a (luecke): Keine bundesweite Zuschusspflicht: Zuschüsse kommen, wenn überhaupt, von Städten, Gemeinden oder Ländern.

### `2026-10-09-energiekosten-senken-smarte-helfer-fuer-den-haushalt` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 4d0125136c5b940946e4 (luecke): Lichtsteuerung: Bedarfssteuerung – 2 bis 5 % des Stromverbrauchs.; 7aeb2098034d16a46885 (luecke): Anbieter locken mit Neukundenboni, die nach der üblichen Erstlaufzeit entfallen; danach steigt der Arbeitspreis massiv an.; ea97b5dd6695de127fd2 (luecke): Heizungssteuerung: Smarte Thermostate können Heizkosten einsparen. Die Spanne von 10 bis 25 % ist ein Beispielwert aus der Rechnung unten.

### `2026-10-12-dein-weg-zu-geringeren-monatskosten-schritt-fuer-schritt` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 7c2624072c861d136c96 (luecke): Die pauschale Behauptung zu Preisunterschieden zwischen Standardtarifen und Angeboten ist ein Marktdatum ohne Beleg oder eigene Messung (Regel 9a/9e).

### `2026-10-12-kleine-energiespar-tricks-die-deine-kosten-sofort-senken` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 160952f2b75799295e08 (praezision): Die wichtige Unterscheidung zwischen teurer Grundversorgung und Sonderverträgen fehlt; fast jeder zweite Haushalt kennt diesen preisentscheidenden Unterschied nicht.; b7469099f04c0a8ccca5 (luecke): Der Referenzwert von 6 % Heizkostenersparnis wird der Verbraucherzentrale zugeschrieben, findet sich jedoch in keiner der bereitgestellten Fachquellen der VZBV.

### `2026-10-12-waermepumpe-vs-gasheizung-2026-so-entscheidest-du-richtig` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 34e4bb2acfa235699da5 (luecke): Der Artikel erwähnt keinen regulatorischen Rahmen (z. B. Bundesnetzagentur) obwohl diese Institution für Strom‑ und Gasmärkte zuständig ist.; 42b9d842341d892d42d0 (luecke): Angaben zu staatlichen Zuschüssen (bis zu 70 %) und deren Auswirkung auf den Eigenanteil fehlen eine Quellenangabe.; 5c63bac8285f4680dae4 (luecke): Staatliche Zuschüsse senken deinen Eigenanteil in der Beispielrechnung unten um bis zu 70 %; 866d8b711dc2de369444 (luecke): Hinweis, dass ein spezieller Stromtarif für Wärmepumpen die Kosten senkt, wird nicht durch eine Quelle belegt.; 9699ad0b7d870208a4bb (luecke): Die Wärmepumpe spart dir in dieser Beispielrechnung 375 € pro Jahr an reinen Heizkosten; bd4c46a336f33a639f05 (luecke): Preisannahmen für Strom (30 ¢/kWh), Gas (10 ¢/kWh) und CO₂‑Aufschlag (5 ¢/kWh) werden ohne belegbare Daten präsentiert.; e76768fdef3ef5afa026 (luecke): Die behauptete Amortisationsdauer von 10‑12 Jahren für eine Wärmepumpe basiert auf einer Modellrechnung ohne nachweisbare Quelle.

### `2026-10-24-bankgebuehren-senken-7-schritte-zum-guenstigeren-konto` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 04ae33652c1c5eb4e2b8 (luecke): Ein kurzer Check spart dir oft mehrere hundert Euro im Jahr.; 5223a3c7287ff81939cd (luecke): Faustregel: ... mehr als 5 % deines Nettoeinkommens ... Meist sinken diese Kosten um über 80 %; bc0e4f2eb357a682c674 (luecke): Bei einem normalen Einkommen sollten die Gebühren fast Null sein.

### `2026-10-24-energieeffizienz-im-haushalt-5-schnelle-spartricks` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 0d1977a0b6a7b59136f2 (praezision): Die Bezeichnung als 'beste Tarife' ist ein Superlativ ohne messbare Daten oder eigene Vergleichsmetrik.

### `2026-10-27-frugalismus-familie-clever-sparen-ohne-verzicht` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: c50fa5aac65321c98175 (luecke): Die massive Preissteigerung bei Energie von +12,7 % wird nicht als Ursache für die „Anspannung“ bei der Abrechnung angeführt, obwohl die Quelle dies explizit ausweist.; fbf03940d647d0866136 (luecke): Der Artikel versäumt es, die aktuelle Inflationsrate von +2,6 % (Stand November 2026) zu nennen, um den beschriebenen finanziellen Druck statistisch zu untermauern.

### `2026-10-28-flugvergleich-im-winter-so-findest-du-echte-billigfluege` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 381dd90113dd1ee72f39 (praezision): Das Versprechen, 'alle Gebühren' auf Portalen zu sehen, ist ohne Messgröße unpräzise, da Portale systembedingt nur eine Marktauswahl zeigen.; 4483a81dd1c292034cd0 (praezision): Die Warnung vor einer 'sehr hohen Strafgebühr' am Gate ist ein Superlativ ohne messbare Daten oder konkrete Preisbeispiele.; 6f4b591e9cadb27adf49 (luecke): Bei der Erwähnung von Stornierungen durch Airlines fehlt der Hinweis auf den rechtlichen Rahmen (z. B. EU-Fluggastrechte).; cf60024b74a5e86b50c0 (luecke): Die statistische Aussage zur Preisgünstigkeit von Dienstag und Mittwoch ist eine Marktprognose ohne Beleg in der genannten Quelle.

### `2026-10-28-oekostrom-anbieter-wechseln-sicher-gruen-und-bezahlbar` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 05a80f9df75d17566a35 (praezision): Preiserhöhungen können trotz vertraglicher Bindung unzulässig sein, wie ein erfolgreiches Urteil gegen ExtraEnergie wegen unberechtigter Erhöhungen zeigt.; 294a7c7c900cfc2ad45e (praezision): Eine Preisgarantie bietet keine absolute Sicherheit; Anbieter wie 'grüüün' stellten trotz 10-jähriger Garantie die Belieferung kurzfristig ein.; 41a98db8e5c79ed64da6 (luecke): Die Markttransparenz wird regulatorisch durch die neue Festlegung HEDWIG der Bundesnetzagentur zur Erhebung von Energiemarktdaten gestützt.; bd24be597976801c89c2 (luecke): Die Unkenntnis über Tarifunterschiede ist ein quantifizierbares Marktrisiko: 49 % der Haushalte kennen den Unterschied zwischen Grundversorgung und Sondervertrag nicht.; c08b944bb13dd55b2193 (praezision): Erklärung, dass Ökostromtarif den Verbrauch Strom aus grünen Quellen zuordnet, aber nicht exakt liefert, ohne Quellenangabe; c5f8ad70e876aa5dc07d (praezision): Eine Preisgarantie schützt nicht vor plötzlicher Einstellung der Belieferung; der Anbieter 'grüüün' kündigte dies trotz 10-jähriger Garantie zum 31.10.2026 an (vzbv prüft Sammelklage).; e794266c45e96d579c02 (luecke): Die Markttransparenz wird Ende 2026 durch die neue HEDWIG-Festlegung der Bundesnetzagentur zur Veröffentlichung von Energiemarktdaten regulatorisch verschärft.; e8fda8bf680cbcccf982 (luecke): Aussage, dass im Jahr 2026 viele Zähler digital sind; eba3aa50dc083b67f7ed (praezision): Garantien schützen nicht faktisch vor Preissprüngen, da Anbieter (z. B. ExtraEnergie) unzulässige Erhöhungen vornahmen, die gerichtlich gestoppt werden mussten.; f4d56a75ae2d0043e372 (praezision): Preisgarantie‑Definitionen (Voll‑ vs. Nettopreisgarantie) ohne klare Quellenangabe; f51de60f63472dd2c3dc (luecke): Behauptung, dass Neukunden‑Boni meist nur im ersten Jahr gelten und danach die Preise stark steigen; f93c9b2ca81b485fbc4a (luecke): Die Relevanz der Aufklärung ist hoch, da laut vzbv-Gutachten 49 Prozent der Haushalte den Unterschied zwischen Grundversorgung und Sonderverträgen nicht kennen.
- **RD2-einzigartigkeit** [redundanz]: U1-PHRASEN: 8 gleiche 7-Wort-Phrasen mit 2026-12-16-gaspreisgarantie-nutzen-so-sicherst-du-dir-stabile-tarife (z. B. „4k pruefpfad von franks fixkosten kompass so“) – ab 5 ist es Dopplung, Passage umschreiben

### `2026-10-30-gaspreiserhoehung-sonderkuendigungsrecht-raus-aus-dem` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: b1a7022065cbd04a0da2 (luecke): Die Grundversorgung ist gesetzlich geregelt. Jeder Haushalt bekommt dort Gas.; f464221306bdcda67360 (luecke): Die Energiepreise an den Börsen haben sich nach den extremen Spitzen stabilisiert.

### `2026-11-01-energieeffiziente-geraete-so-sinken-deine-fixkosten` (blockiert, Risikoklasse standard)

- **F1-faktenfrische** [faktenalter]: 49 Tage seit letzter Prüfung (Intervall 45 Tage, YMYL) – keine Veröffentlichung ohne aktuellen Beleg
- **F4-fachbefund** [faktenalter]: 44f5c5a9286b731dc6f3 (luecke): Seit 2021 gibt es eine neue Skala von A bis G; alte Bezeichnungen wie A+++ wurden abgeschafft.; 473ba166be861aa018e8 (praezision): Die besten Tarife findest du über unseren Partner‑Vergleich.; 567db5c17f67e9e010a9 (luecke): Der Strompreis liegt bei 0,40 € pro kWh.; cf3382a7c7895a57c72f (luecke): Ein alter Kühlschrank verbraucht 350 kWh pro Jahr, ein neues Gerät der Klasse A 100 kWh pro Jahr.; e7cc7f311e7496ef0a40 (praezision): Ein hocheffizientes Gerät der Klasse A kostet im Laden oft mehr als ein Modell der Kategorie C oder D.

### `2026-11-01-flugverspaetung-entschaedigung-so-holst-du-dein-geld-zurueck` (blockiert, Risikoklasse standard)

- **F1-faktenfrische** [faktenalter]: 47 Tage seit letzter Prüfung (Intervall 45 Tage, YMYL) – keine Veröffentlichung ohne aktuellen Beleg

### `2026-11-05-waschmaschine-beladen-weniger-kosten-bei-jedem-waschgang` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 4284fd2d9c9005e7af8f (praezision): Behauptung, dass Überladung der Maschine zu schnellerem Verschleiß und teuren Reparaturen führt, wird ohne konkrete Daten oder Messgröße angegeben.; 84e247f17354e224c973 (praezision): Aussage, dass das richtige Beladen allein die Fixkosten senkt, ohne weitere Maßnahmen, ist ein pauschales Leistungsversprechen ohne Nennung von Mechanismen oder Grenzen.; a2a7dc69f10393af6531 (luecke): Die Modellrechnung (0,9 kWh/50 L bei vollem Waschgang, 0,6 kWh/35 L bei halbem Waschgang, Strompreis 0,40 €/kWh, Wasserpreis 0,005 €/L) und die daraus resultierende Jahresersparnis von 22 € fehlen einer fundierten Quelle.; cb794331f1cc0c715a55 (luecke): Die Aussage, dass bei 4 Waschgängen pro Woche ein durchschnittlicher Haushalt rund 5 € jährlich an Strom‑ und Wasserkosten spart, ist nicht mit einer Quelle belegt.; e6729081522126e972c2 (luecke): Angabe, dass ein optimal beladener Trommel (ca. 80 % Kapazität) bis zu 15 % weniger Wasser und Energie verbraucht, wird nicht durch eine Quelle belegt.

### `2026-11-10-fenster-abdichten-so-stoppst-du-zugluft-an-alten-rahmen` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 2e13614d0439afbe45d7 (luecke): Ein Haus braucht immer einen gewissen Luftaustausch; hermetisches Verschließen erhöht Luftfeuchtigkeit; 33bbada850220b68555f (luecke): Abdichten reduziert Schall von außen; ad78f8828672acd54a15 (luecke): Schaumstoffstreifen halten nur 1‑2 Jahre

### `2026-11-18-gas-anbieter-wechseln-strategien-gegen-hohe-heizkosten` (blockiert, Risikoklasse erhoeht)

- **F4-fachbefund** [faktenalter]: 132f115281c0b3eeec27 (luecke): Der Hinweis, man habe meist nur zwei Wochen Zeit für die Kündigung, fehlt eine Quellenangabe.; 3089c1619ee4735513b4 (luecke): Der Artikel behauptet, ein Wechsel sei technisch sicher und ohne Unterbrechung der Versorgung möglich, liefert aber keinen Nachweis dafür.; bbe384d44dcda4d6e7ee (luecke): Es wird angegeben, dass viele Versorger den Preis nach dem ersten Jahr anheben, ohne dafür eine Quelle zu nennen.

### `2026-12-16-gaspreisgarantie-nutzen-so-sicherst-du-dir-stabile-tarife` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 25d501487b22419f2535 (praezision): Eine Preisgarantie schützt nicht zwingend vor plötzlicher Einstellung der Belieferung; ein Anbieter beendete die Versorgung trotz 10-jähriger Garantieankündigung kurzfristig zum 31.10.2026.; 372a30ac7880a7039c1a (praezision): Die Stabilität der vom Versorger beeinflussbaren Preisbestandteile ist rechtlich oft strittig; Gerichte mussten Preiserhöhungen aus 2022 trotz Garantien für unzulässig erklären.; acb553260430ccc2c9d8 (luecke): Für die Marktprüfung ist die neue Festlegung HEDWIG der Bundesnetzagentur zur Veröffentlichung von Energiemarktdaten relevant, die im November 2026 erlassen wurde.; db089bda4286a65b7bb9 (luecke): Der Ratgeber setzt die Kenntnis der Tarifunterschiede voraus, obwohl 49 % der Haushalte den Unterschied zwischen Grundversorgung und Sonderverträgen nicht kennen.
- **RD2-einzigartigkeit** [redundanz]: U1-PHRASEN: 8 gleiche 7-Wort-Phrasen mit 2026-10-28-oekostrom-anbieter-wechseln-sicher-gruen-und-bezahlbar (z. B. „4k pruefpfad von franks fixkosten kompass so“) – ab 5 ist es Dopplung, Passage umschreiben
- **T6-textverstaendnis** [technik]: R5-ABSATZ-HART: Absatz mit 7 Sätzen (Limit 6): Stell dir vor, du öffnest an einem grauen Dienstagnachmittag deinen Briefkasten. Zwischen …; R5-ABSATZ-HART: Absatz mit 8 Sätzen (Limit 6): Wer seine Fixkosten im Griff behalten will, muss die Details kennen. Es geht nicht nur dar…; R5-ABSATZ-HART: Absatz mit 7 Sätzen (Limit 6): Ein vorausschauender Blick hilft dir, böse Überraschungen zu vermeiden. Wenn du heute die …; R5-ABSATZ-HART: Absatz mit 7 Sätzen (Limit 6): Dabei solltest du die CO2-Bepreisung nicht vergessen. Diese steigt in den kommenden Jahren…; R5-ABSATZ-HART: Absatz mit 8 Sätzen (Limit 6): Wenn du dir einen neuen **Gastarif sichern** willst, achte auf die Details. Eine Garantie …

## Warnungen ohne Blockade (5 Artikel)

- `2026-08-14-sparen-im-herbst-die-besten-spartipps-fuer-die-goldene-jahreszeit` – T1w-zeichenlaenge-optimum: Zeichenlänge ueber-optimum (18809 Zeichen, Optimum 12.000–18.000)
- `2026-08-26-tagesgeld-zinsen-2026-die-besten-zinssaetze-im-vergleich` – T1w-zeichenlaenge-optimum: Zeichenlänge unter-optimum (10818 Zeichen, Optimum 12.000–18.000)
- `2026-09-07-frugalismus-tipps-so-vermeidest-du-teure-alltagsfehler` – T1w-zeichenlaenge-optimum: Zeichenlänge ueber-optimum (20367 Zeichen, Optimum 12.000–18.000)
- `2026-10-24-etf-sparplan-starten-schritt-fuer-schritt-zum-monatlichen` – T1w-zeichenlaenge-optimum: Zeichenlänge unter-optimum (10477 Zeichen, Optimum 12.000–18.000)
- `2026-11-12-wie-viel-streaming-bandbreite-du-wirklich-brauchst-dein` – T1w-zeichenlaenge-optimum: Zeichenlänge unter-optimum (11425 Zeichen, Optimum 12.000–18.000)

## Entwürfe – was vor dem Livegang noch offen ist

| Artikel | Risikoklasse | Freigabe | Faktenstand | Nächste Prüfung |
|---|---|---|---|---|
| `2026-08-12-dein-haus-sicher-schuetzen-das-neue-vorsorge-update-2026` | hoch | ausstehend | 49 Tage seit letzter Prüfung (Intervall 45 Tage, YMYL) | unbekannt ⚠️ überfällig |
| `2026-08-17-privathaftpflicht-warum-sie-so-wichtig-ist-und-was-sie-kostet` | hoch | ausstehend | 49 Tage seit letzter Prüfung (Intervall 45 Tage, YMYL) | unbekannt ⚠️ überfällig |
| `2026-09-17-versicherung-update-was-sich-jetzt-fuer-dich-aendert` | hoch | ausstehend | frisch geprüft vor 19 Tagen (Intervall 30 Tage) | unbekannt ⚠️ überfällig |
| `2026-09-21-ratenkredit-vergleich-zinsen-kosten-fallen` | hoch | ausstehend | 49 Tage seit letzter Prüfung (Intervall 45 Tage, YMYL) | unbekannt ⚠️ überfällig |
| `2026-09-21-tierkrankenversicherung-hund-katze-kosten` | hoch | ausstehend | 49 Tage seit letzter Prüfung (Intervall 45 Tage, YMYL) | unbekannt ⚠️ überfällig |
| `2026-09-21-unfallversicherung-vergleich-sinnvoll-kosten` | hoch | ausstehend | 49 Tage seit letzter Prüfung (Intervall 45 Tage, YMYL) | unbekannt ⚠️ überfällig |
| `2026-09-21-zahnzusatzversicherung-kosten-leistungen-vergleich` | hoch | ausstehend | 49 Tage seit letzter Prüfung (Intervall 45 Tage, YMYL) | unbekannt ⚠️ überfällig |
| `2026-09-23-5-einfache-frugalismus-tricks-fuer-den-alltag` | standard | nicht erforderlich | frisch geprüft vor 42 Tagen (Intervall 45 Tage) | 2026-12-21 |
| `2026-09-29-konto-karten-update-was-sich-jetzt-fuer-dich-aendert` | standard | nicht erforderlich | frisch geprüft vor 37 Tagen (Intervall 45 Tage) | 2026-12-26 |
| `2026-10-05-die-50-30-20-regel-einfach-erklaert` | standard | nicht erforderlich | frisch geprüft vor 74 Tagen (Intervall 90 Tage) | 2027-01-03 |
| `2026-10-06-markt-update-was-sich-jetzt-fuer-dich-aendert` | standard | nicht erforderlich | frisch geprüft vor 71 Tagen (Intervall 90 Tage) | 2027-01-06 |
| `2026-10-07-notgroschen-aufbauen-wie-viel-reicht-wirklich` | standard | nicht erforderlich | frisch geprüft vor 30 Tagen (Intervall 45 Tage) | 2027-01-02 |
| `2026-10-08-energie-update-was-sich-jetzt-fuer-dich-aendert` | standard | nicht erforderlich | frisch geprüft vor 38 Tagen (Intervall 45 Tage) | 2026-12-25 |
| `2026-10-09-7-gewohnheiten-fuer-finanzielle-freiheit` | standard | nicht erforderlich | frisch geprüft vor 19 Tagen (Intervall 45 Tage) | 2027-01-13 |
| `2026-10-12-stromfresser-im-haushalt-entlarven` | standard | nicht erforderlich | frisch geprüft vor 19 Tagen (Intervall 45 Tage) | 2027-01-13 |
| `2026-10-14-heizperiode-vorbereiten-im-spaetsommer` | standard | nicht erforderlich | frisch geprüft vor 11 Tagen (Intervall 30 Tage) | 2027-01-06 |
| `2026-10-15-saison-update-was-sich-jetzt-fuer-dich-aendert` | hoch | ausstehend | 30 Tage seit letzter Prüfung (Intervall 30 Tage, saisonal) | unbekannt ⚠️ überfällig |
| `2026-10-16-dns-server-aendern-fuer-schnelleres-internet` | standard | nicht erforderlich | frisch geprüft vor 59 Tagen (Intervall 90 Tage) | 2027-01-18 |
| `2026-10-19-urlaubskasse-clever-aufbessern` | standard | nicht erforderlich | frisch geprüft vor 10 Tagen (Intervall 30 Tage) | 2027-01-07 |
| `2026-10-21-mietwagen-fallen-im-urlaub-vermeiden` | standard | nicht erforderlich | 31 Tage seit letzter Prüfung (Intervall 30 Tage, saisonal) | 2026-12-17 ⚠️ überfällig |
| `2026-10-23-stromanbieter-wechseln-und-bis-zu-300-euro-sparen` | standard | nicht erforderlich | frisch geprüft vor 7 Tagen (Intervall 45 Tage) | 2027-01-25 |
| `2026-10-26-gastarife-vergleichen-vor-dem-herbst` | standard | nicht erforderlich | frisch geprüft vor 19 Tagen (Intervall 30 Tage) | 2026-12-29 |
| `2026-10-28-dsl-und-internet-flat-guenstig-sichern` | standard | nicht erforderlich | frisch geprüft vor 1 Tagen (Intervall 45 Tage) | 2027-01-31 |
| `2026-10-30-kostenloses-girokonto-ohne-gebuehren-finden` | erhoeht | nicht erforderlich | 48 Tage seit letzter Prüfung (Intervall 45 Tage, YMYL) | 2026-12-15 ⚠️ überfällig |
| `2026-11-02-last-minute-urlaubsangebote-sichern` | standard | nicht erforderlich | frisch geprüft vor 15 Tagen (Intervall 30 Tage) | 2027-01-02 |
| `2026-11-04-guenstigen-mietwagen-fuer-den-urlaub-buchen` | standard | nicht erforderlich | frisch geprüft vor 12 Tagen (Intervall 30 Tage) | 2027-01-05 |
| `2026-11-06-guenstige-fluege-fuer-den-spaetsommer-finden` | standard | nicht erforderlich | frisch geprüft vor 12 Tagen (Intervall 30 Tage) | 2027-01-05 |
| `2026-11-09-handytarife-vergleichen-so-findest-du-den-guenstigsten-tarif` | erhoeht | nicht erforderlich | frisch geprüft vor 38 Tagen (Intervall 45 Tage) | 2026-12-25 |
| `2026-11-11-kreditkarte-ohne-jahresgebuehr-die-besten-kostenlosen-karten` | erhoeht | nicht erforderlich | frisch geprüft vor 36 Tagen (Intervall 45 Tage) | 2026-12-27 |
| `2026-11-13-heizoel-preise-2026-so-findest-du-den-optimalen-kaufzeitpu` | erhoeht | nicht erforderlich | frisch geprüft vor 15 Tagen (Intervall 30 Tage) | 2027-01-02 |
| `2026-11-13-tagesgeld-und-zinsen-so-parkst-du-dein-geld-sicher` | erhoeht | nicht erforderlich | frisch geprüft vor 33 Tagen (Intervall 45 Tage) | 2026-12-30 |
| `2026-11-16-die-50-30-20-regel-bringt-ordnung-wohin-mit-dem-gehalt` | standard | nicht erforderlich | frisch geprüft vor 0 Tagen (Intervall 45 Tage) | 2027-02-01 |
| `2026-11-16-e-auto-laden-so-senkst-du-deine-stromkosten` | erhoeht | nicht erforderlich | frisch geprüft vor 32 Tagen (Intervall 45 Tage) | 2026-12-31 |
| `2026-11-16-stabile-gaskosten-lohnt-sich-eine-preisgarantie-fuer-dich` | standard | nicht erforderlich | frisch geprüft vor 0 Tagen (Intervall 45 Tage) | 2027-02-01 |
| `2026-11-18-strom-sparen-im-haushalt-20-tipps-fuer-die-naechste-rechnung` | standard | nicht erforderlich | frisch geprüft vor 29 Tagen (Intervall 45 Tage) | 2027-01-03 |
| `2026-11-20-standby-kosten-senken-die-fiesesten-stromfresser-im-check` | standard | nicht erforderlich | frisch geprüft vor 4 Tagen (Intervall 45 Tage) | 2027-01-28 |
| `2026-11-20-waermepumpe-vs-gasheizung-was-lohnt-sich-2026` | standard | nicht erforderlich | frisch geprüft vor 27 Tagen (Intervall 30 Tage) | 2026-12-21 |
| `2026-11-22-strompreis-2026-herbst-check-fuer-deine-stromkosten` | standard | nicht erforderlich | frisch geprüft vor 11 Tagen (Intervall 30 Tage) | 2027-01-06 |
| `2026-11-22-wertvolle-gebrauchte-moebel-finden-so-pruefst-du-qualitaet` | standard | nicht erforderlich | frisch geprüft vor 31 Tagen (Intervall 90 Tage) | 2027-02-15 |
| `2026-11-23-photovoltaik-lohnt-sich-eine-solaranlage-2026` | standard | nicht erforderlich | frisch geprüft vor 25 Tagen (Intervall 45 Tage) | 2027-01-07 |
| `2026-11-25-balkonkraftwerk-der-einfache-einstieg-in-die-solarenergie` | standard | nicht erforderlich | frisch geprüft vor 23 Tagen (Intervall 45 Tage) | 2027-01-09 |
| `2026-11-25-dsl-wechseln-ohne-ausfall-so-sparst-du-beim-internet` | standard | nicht erforderlich | frisch geprüft vor 0 Tagen (Intervall 45 Tage) | 2027-02-01 |
| `2026-11-25-internet-tuning-kostenlos-dns-server-fuer-mehr-speed` | standard | nicht erforderlich | frisch geprüft vor 0 Tagen (Intervall 90 Tage) | 2027-03-18 |
| `2026-11-27-festgeld-vs-tagesgeld-wo-gibt-es-die-besten-zinsen` | erhoeht | nicht erforderlich | frisch geprüft vor 21 Tagen (Intervall 45 Tage) | 2027-01-11 |
| `2026-11-27-finanzielles-sicherheitsnetz-so-schuetzt-du-dein-erspartes` | standard | nicht erforderlich | frisch geprüft vor 0 Tagen (Intervall 45 Tage) | 2027-02-01 |
| `2026-11-27-notgroschen-anlegen-wo-dein-geld-sicher-parkt-zinsen` | erhoeht | nicht erforderlich | frisch geprüft vor 2 Tagen (Intervall 45 Tage) | 2027-01-30 |
| `2026-11-30-kabel-internet-vs-dsl-was-ist-2026-die-bessere-wahl` | standard | nicht erforderlich | frisch geprüft vor 18 Tagen (Intervall 45 Tage) | 2027-01-14 |
| `2026-11-30-notgroschen-hoehe-wie-viel-puffer-braucht-dein-haushalt` | standard | nicht erforderlich | frisch geprüft vor 2 Tagen (Intervall 45 Tage) | 2027-01-30 |
| `2026-11-30-urlaub-trotz-kleinem-budget-clevere-tricks-fuer-die-reise` | standard | nicht erforderlich | frisch geprüft vor 1 Tagen (Intervall 30 Tage) | 2027-01-16 |
| `2026-12-02-gas-preisgarantie-lohnt-sich-der-schutz-fuer-2026-jetzt` | standard | nicht erforderlich | frisch geprüft vor 1 Tagen (Intervall 30 Tage) | 2027-01-16 |
| `2026-12-02-notgroschen-anlegen-so-parkst-du-dein-geld-2026-klug` | erhoeht | nicht erforderlich | frisch geprüft vor 2 Tagen (Intervall 45 Tage) | 2027-01-30 |
| `2026-12-04-glasfaserausbau-wann-lohnt-sich-der-anschluss` | standard | nicht erforderlich | frisch geprüft vor 14 Tagen (Intervall 90 Tage) | 2027-03-04 |
| `2026-12-04-heizoel-kaufen-wann-ist-der-beste-zeitpunkt` | standard | nicht erforderlich | frisch geprüft vor 14 Tagen (Intervall 30 Tage) | 2027-01-03 |
| `2026-12-04-notgroschen-anlegen-wo-dein-geld-2026-sicher-parkt` | erhoeht | nicht erforderlich | frisch geprüft vor 2 Tagen (Intervall 45 Tage) | 2027-01-30 |
| `2026-12-07-handytarif-vergleichen-2026-so-sparst-du-bei-allnet-flats` | standard | nicht erforderlich | frisch geprüft vor 1 Tagen (Intervall 45 Tage) | 2027-01-31 |
| `2026-12-07-notgroschen-hoehe-wie-viel-puffer-brauchst-du-wirklich` | standard | nicht erforderlich | frisch geprüft vor 1 Tagen (Intervall 45 Tage) | 2027-01-31 |
| `2026-12-07-stromtarif-fuer-waermepumpe-so-sparst-du-beim-heizen` | erhoeht | nicht erforderlich | frisch geprüft vor 10 Tagen (Intervall 30 Tage) | 2027-01-07 |
| `2026-12-09-heizung-wartung-gaskosten-im-spaetsommer-clever-senken` | standard | nicht erforderlich | frisch geprüft vor 1 Tagen (Intervall 30 Tage) | 2027-01-16 |
| `2026-12-09-zweite-welle-gaspreis-anpassung-jetzt-sichern` | erhoeht | nicht erforderlich | frisch geprüft vor 9 Tagen (Intervall 30 Tage) | 2027-01-08 |
| `2026-12-11-dsl-wechselbonus-mitnehmen-so-klappt-der-anbieterwechsel` | standard | nicht erforderlich | frisch geprüft vor 6 Tagen (Intervall 90 Tage) | 2027-03-12 |
| `2026-12-14-depot-eroeffnen-worauf-anfaenger-2026-achten-sollten` | erhoeht | nicht erforderlich | frisch geprüft vor 2 Tagen (Intervall 45 Tage) | 2027-01-30 |
| `2026-12-16-bueroausstattung-diese-kosten-kannst-du-von-der-steuer-absetzen` | erhoeht | nicht erforderlich | frisch geprüft vor 1 Tagen (Intervall 45 Tage) | 2027-01-31 |
| `2026-12-16-carsharing-kosten-lohnt-sich-das-auto-teilen-fuer-dich` | standard | nicht erforderlich | frisch geprüft vor 2 Tagen (Intervall 90 Tage) | 2027-03-16 |
| `2026-12-16-etf-sparplan-fuer-einsteiger-so-startest-du-monatlich` | erhoeht | nicht erforderlich | frisch geprüft vor 2 Tagen (Intervall 90 Tage) | 2027-03-16 |
| `2026-12-16-ferienwohnung-vergleich-so-rechnest-du-kosten-ehrlich` | standard | nicht erforderlich | frisch geprüft vor 2 Tagen (Intervall 30 Tage) | 2027-01-15 |
| `2026-12-16-handy-kosten-senken-so-entlarvst-du-teure-tarif-fallen` | standard | nicht erforderlich | frisch geprüft vor 2 Tagen (Intervall 45 Tage) | 2027-01-30 |
| `2026-12-16-heizperiode-beginn-2026-warum-der-gas-check-im-oktober` | standard | nicht erforderlich | frisch geprüft vor 14 Tagen (Intervall 30 Tage) | 2027-01-03 |
| `2026-12-16-homeoffice-zu-zweit-reicht-deine-leitung-wirklich-aus` | standard | nicht erforderlich | Erstrecherche – noch nie faktengeprüft | unbekannt (Erstrecherche ausstehend) ⚠️ überfällig |
| `2026-12-16-kleiderkreislauf-im-freundeskreis-so-klappt-dein-tausch` | standard | nicht erforderlich | Erstrecherche – noch nie faktengeprüft | unbekannt (Erstrecherche ausstehend) ⚠️ überfällig |
| `2026-12-16-kreditkarte-ohne-fremdwaehrungsgebuehr-2026` | erhoeht | nicht erforderlich | Erstrecherche – noch nie faktengeprüft | unbekannt (Erstrecherche ausstehend) ⚠️ überfällig |
| `2026-12-16-lebensmittel-retten-clever-planen-statt-teuer-wegwerfen` | standard | nicht erforderlich | Erstrecherche – noch nie faktengeprüft | unbekannt (Erstrecherche ausstehend) ⚠️ überfällig |
| `2026-12-16-strom-sparen-sommer-10-smarte-tipps-fuer-heisse-tage` | standard | nicht erforderlich | Erstrecherche – noch nie faktengeprüft | unbekannt (Erstrecherche ausstehend) ⚠️ überfällig |
| `2026-12-16-stromspar-apps-so-findest-du-stromfresser-im-haushalt` | standard | nicht erforderlich | Erstrecherche – noch nie faktengeprüft | unbekannt (Erstrecherche ausstehend) ⚠️ überfällig |
| `2026-12-16-vorrat-planen-leicht-gemacht-so-sparst-du-beim` | standard | nicht erforderlich | frisch geprüft vor 31 Tagen (Intervall 90 Tage) | 2027-02-15 |
| `2026-12-16-wlan-verbessern-verstaerker-oder-mesh-was-passt` | standard | nicht erforderlich | Erstrecherche – noch nie faktengeprüft | unbekannt (Erstrecherche ausstehend) ⚠️ überfällig |
| `2026-12-18-finanzielle-freiheit` | erhoeht | nicht erforderlich | frisch geprüft vor 0 Tagen (Intervall 45 Tage) | 2027-02-01 |
| `2026-12-18-mietwagen-mit-elektroauto-so-klappt-die-fahrt-in-den-urlaub` | standard | nicht erforderlich | frisch geprüft vor 0 Tagen (Intervall 30 Tage) | 2027-01-17 |
| `2026-12-18-reisekasse-fuellen-mehr-geld-fuer-deinen-naechsten-urlaub` | standard | nicht erforderlich | frisch geprüft vor 0 Tagen (Intervall 30 Tage) | 2027-01-17 |

## Ausnahmen (Falsch-Alarm-Protokoll)

Keine aktiven Ausnahmen – alle Checks wirken unverändert.

---
_Exit-Code-Vertrag: 0 = freigabe-reif · 1 = blockierende Funde im Scope · 2 = Werkzeugfehler (fail-closed). Ein nicht führbarer Beweis ist niemals „bestanden“._
