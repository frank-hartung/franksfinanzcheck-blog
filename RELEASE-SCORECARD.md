# Release-Scorecard – die Produktionswahrheit

**Stand:** 2027-01-02 · **Modus:** live · **Engine:** `scripts/release_scorecard.py` · **SSOT:** `data/release_scorecard.yaml`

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
| ⚠️ warnung | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | ✅ bestanden | ➖ nicht erforderlich | ❌ blockiert |

## Live-Bestand (Artikel für Artikel)

| Artikel | Technik | Quellen | Faktenalter | Affiliate-Integrität | Redundanz | YMYL-Risiko | menschliche Freigabe | nächste Überprüfung | Urteil |
|---|---|---|---|---|---|---|---|---|---|
| `2026-08-10-dsl-wechselbonus-sichern` | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-03 | **freigabe-reif** |
| `2026-08-10-sicher-heizen-so-schuetzt-dich-eine-preisgarantie-gas` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-29 | **blockiert** |
| `2026-08-12-geld-abheben-im-ausland-gebuehren-vermeiden` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (erhöht) | nicht erforderlich | 2027-01-03 | **blockiert** |
| `2026-08-12-preisgarantie-gas-so-sicherst-du-dir-guenstige-tarife-fuer-2026` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-30 | **blockiert** |
| `2026-08-14-gasrechnung-senken-fehler-im-spaetsommer-vermeiden` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-30 | **blockiert** |
| `2026-08-14-internet-dsl-wechseln-praxis-tipps-fuer-den-anbieterwechsel` | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-04 | **freigabe-reif** |
| `2026-08-14-sparen-im-herbst-die-besten-spartipps-fuer-die-goldene-jahreszeit` | ⚠️ warnung | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-28 | **blockiert** |
| `2026-08-14-wlan-verbessern-so-bringst-du-speed-in-jede-ecke` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-04 | **blockiert** |
| `2026-08-17-abos-und-vertraege-stiller-posten-haushaltsplan` | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (erhöht) | nicht erforderlich | 2027-01-04 | **freigabe-reif** |
| `2026-08-17-kostenloses-girokonto-so-findest-du-ein-konto-ohne-gebuehren` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (erhöht) | nicht erforderlich | 2027-01-01 (überfällig) | **blockiert** |
| `2026-08-18-wohngebaeudeversicherung-vergleich-worauf-du-achten-musst` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (hoch, freigegeben) | vorhanden | 2027-01-05 | **blockiert** |
| `2026-08-19-dsl-vergleich-so-findest-du-guenstigeres-internet` | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-04 | **freigabe-reif** |
| `2026-08-19-energiediebe-stoppen-so-kannst-du-stromfresser-finden` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-02-08 | **blockiert** |
| `2026-08-20-so-findest-du-den-richtigen-dsl-tarif-fuer-dein-zuhause` | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-04 | **freigabe-reif** |
| `2026-08-21-haushaltsbuch-fuehren-app-excel-oder-papier` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-02-04 | **blockiert** |
| `2026-08-21-mietwagen-buchen-ohne-kaution-fallen-urlaub` | ⚠️ warnung | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-28 | **blockiert** |
| `2026-08-24-mehr-freiheit-durch-verzicht-clevere-frugalismus-tipps` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-02-04 | **blockiert** |
| `2026-08-24-preisgarantie-gas-so-schuetzt-du-dich-vor-preisspruengen` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-31 | **blockiert** |
| `2026-08-26-dns-server-wechseln-schnelleres-sichereres-internet` | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-12 | **freigabe-reif** |
| `2026-08-26-handytarif-vergleichen-2026-guenstige-tarife` | ⚠️ warnung | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-04 | **blockiert** |
| `2026-08-26-kfz-versicherung-vergleich-bis-zu-800-euro-sparen` | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (hoch, freigegeben) | vorhanden | 2027-01-05 | **freigabe-reif** |
| `2026-08-26-tagesgeld-zinsen-2026-die-besten-zinssaetze-im-vergleich` | ⚠️ warnung | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (erhöht) | nicht erforderlich | 2027-01-05 | **warnung** |
| `2026-08-26-warmwasser-sparen-rechnung-hinter-dem-hahn` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (erhöht) | nicht erforderlich | 2027-01-05 | **blockiert** |
| `2026-08-28-lastschrift-und-dauerauftrag-abbuchungen-pruefen` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (erhöht) | nicht erforderlich | 2027-01-05 | **blockiert** |
| `2026-08-31-nachtstrom-tarife-wann-sich-ein-doppeltarifzaehler-noch-lohnt` | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (erhöht) | nicht erforderlich | 2027-01-05 | **freigabe-reif** |
| `2026-08-31-stoerung-beim-internetanbieter-so-sicherst-du-deine-rechte` | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (erhöht) | nicht erforderlich | 2027-01-05 | **freigabe-reif** |
| `2026-09-02-september-roadtrip-clevere-wege-zum-mietwagen-schnaeppchen` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-03-28 | **blockiert** |
| `2026-09-03-kreditkarte-vergleichen-kostenlos-sicher-bezahlen` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (erhöht) | nicht erforderlich | 2027-02-04 | **blockiert** |
| `2026-09-04-digitaler-turbo-warum-der-dns-hack-dein-netz-beschleunigt` | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-12 | **freigabe-reif** |
| `2026-09-04-finanzielle-freiheit-erreichen-denke-dich-reich` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-02-04 | **blockiert** |
| `2026-09-04-umzug-mit-internet-anschluss-und-rufnummer-mitnehmen` | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (erhöht) | nicht erforderlich | 2027-01-11 | **freigabe-reif** |
| `2026-09-07-frugalismus-tipps-mehr-freiheit-durch-bewussten-konsum` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-02-04 | **blockiert** |
| `2026-09-07-frugalismus-tipps-so-vermeidest-du-teure-alltagsfehler` | ⚠️ warnung | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-02-08 | **blockiert** |
| `2026-09-07-heizkosten-senken-mit-diesen-strategien-sparst-du-sofort` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-30 | **blockiert** |
| `2026-09-09-notgroschen-die-wahrheit-ueber-das-finanzielle-polster` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-05 | **blockiert** |
| `2026-09-11-5-einfache-frugalismus-tricks-fuer-den-alltag` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-02-08 | **blockiert** |
| `2026-09-11-50-30-20-regel-beherrsche-dein-budget-im-jahr-2026` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-02-08 | **blockiert** |
| `2026-09-11-guenstig-durch-den-winter-heizungs-check-im-spaetsommer` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-30 | **blockiert** |
| `2026-09-11-standby-kosten-reduzieren-so-entlarvst-du-stromfresser` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-02-10 | **blockiert** |
| `2026-09-20-finanzieller-puffer-wie-viel-notgroschen-ist-genug` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-07 | **blockiert** |
| `2026-09-20-gasrechnung-senken-so-bereitest-du-dich-im-spaetsommer-vor` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-30 | **blockiert** |
| `2026-09-20-gasrechnung-senken-spaetsommer-check-spart-hunderte-euro` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-30 | **blockiert** |
| `2026-09-21-grundversorgung-strom-und-gas-was-sie-leistet` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (erhöht) | nicht erforderlich | 2027-01-07 | **blockiert** |
| `2026-09-23-einlagensicherung-wie-viel-guthaben-geschuetzt-ist` | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (erhöht) | nicht erforderlich | 2027-01-07 | **freigabe-reif** |
| `2026-09-24-internet-dsl-update-was-sich-jetzt-fuer-dich-aendert` | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-07 | **freigabe-reif** |
| `2026-09-27-wlan-verstaerker-vs-mesh-wlan-was-brauchst-du-wirklich` | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-11 | **freigabe-reif** |
| `2026-09-28-zaehlerstand-ablesen-und-melden-schaetzwerte-vermeiden` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (erhöht) | nicht erforderlich | 2027-01-08 | **blockiert** |
| `2026-09-30-grosseinkauf-und-vorrat-wann-bevorraten-sich-rechnet` | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-11 | **freigabe-reif** |
| `2026-09-30-last-minute-urlaub-so-schnappst-du-dir-das-sommer-schnaepp` | ⚠️ warnung | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-06 | **warnung** |
| `2026-10-02-gasabschlag-berechnen-so-planst-du-die-heizsaison-richtig` | ⚠️ warnung | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-31 | **blockiert** |
| `2026-10-02-preiswert-surfen-so-findest-du-den-optimalen-dsl-anschluss` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-02-11 | **blockiert** |
| `2026-10-02-weihnachten-budget-planen-ohne-schulden-durch-die-feiertage` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-31 | **blockiert** |
| `2026-10-05-bueroausstattung-steuerlich-clever-absetzen-so-vermeidest` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (erhöht) | nicht erforderlich | 2027-02-11 | **blockiert** |
| `2026-10-05-erster-eigener-haushalt-fixkosten-richtig-ordnen` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-13 | **blockiert** |
| `2026-10-07-7-gewohnheiten-fuer-finanzielle-freiheit` | ⚠️ warnung | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-02-13 | **blockiert** |
| `2026-10-07-campingurlaub-2026-clever-sparen-ohne-komfortverlust` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-02-01 | **blockiert** |
| `2026-10-07-dsl-anbieter-wechseln-warum-treue-dich-bares-geld-kostet` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (erhöht) | nicht erforderlich | 2027-02-13 | **blockiert** |
| `2026-10-07-handyvertrag-kuendigen-raus-aus-der-kostenfalle-verlaengerung` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (erhöht) | nicht erforderlich | 2027-02-13 | **blockiert** |
| `2026-10-07-urlaub-sparen-7-clevere-wege-deine-kasse-zu-fuellen` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-31 | **blockiert** |
| `2026-10-07-wie-smart-home-geraete-deine-stromrechnung-wirklich-druecken` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-02-13 | **blockiert** |
| `2026-10-09-balkonkraftwerk-foerderung-so-holst-du-dir-geld-zurueck` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-02-15 | **blockiert** |
| `2026-10-09-energiekosten-senken-smarte-helfer-fuer-den-haushalt` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-02-12 | **blockiert** |
| `2026-10-09-vpn-zuhause-schutzschild-oder-unnoetige-fixkosten-falle` | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-07 | **freigabe-reif** |
| `2026-10-12-dein-weg-zu-geringeren-monatskosten-schritt-fuer-schritt` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-03 | **blockiert** |
| `2026-10-12-energieausweis-was-das-dokument-fuer-deine-fixkosten` | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-09 | **freigabe-reif** |
| `2026-10-12-haushaltskosten-reduzieren-so-gewinnst-du-die-kontrolle` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-02-13 | **blockiert** |
| `2026-10-12-kleine-energiespar-tricks-die-deine-kosten-sofort-senken` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-09 | **blockiert** |
| `2026-10-12-waermepumpe-vs-gasheizung-2026-so-entscheidest-du-richtig` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-03 | **blockiert** |
| `2026-10-23-stromkosten-senken-clevere-haushaltsgeraete-im-ueberblick` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-02-14 | **blockiert** |
| `2026-10-24-bankgebuehren-senken-7-schritte-zum-guenstigeren-konto` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-02-12 | **blockiert** |
| `2026-10-24-energieeffizienz-im-haushalt-5-schnelle-spartricks` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-02-13 | **blockiert** |
| `2026-10-24-etf-sparplan-starten-schritt-fuer-schritt-zum-monatlichen` | ⚠️ warnung | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (erhöht) | nicht erforderlich | 2027-02-15 | **blockiert** |
| `2026-10-25-strategisch-sparen-so-kannst-du-deine-reisekasse-fuellen` | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-07 | **freigabe-reif** |
| `2026-10-27-frugalismus-familie-clever-sparen-ohne-verzicht` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-22 | **blockiert** |
| `2026-10-28-flugvergleich-im-winter-so-findest-du-echte-billigfluege` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-20 | **blockiert** |
| `2026-10-28-oekostrom-anbieter-wechseln-sicher-gruen-und-bezahlbar` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-24 | **blockiert** |
| `2026-10-30-gaspreiserhoehung-sonderkuendigungsrecht-raus-aus-dem` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-02-01 | **blockiert** |
| `2026-11-01-energieeffiziente-geraete-so-sinken-deine-fixkosten` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-02-02 | **blockiert** |
| `2026-11-01-flugverspaetung-entschaedigung-so-holst-du-dein-geld-zurueck` | ⚠️ warnung | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-02-02 | **blockiert** |
| `2026-11-05-waschmaschine-beladen-weniger-kosten-bei-jedem-waschgang` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-02-08 | **blockiert** |
| `2026-11-10-fenster-abdichten-so-stoppst-du-zugluft-an-alten-rahmen` | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-28 | **freigabe-reif** |
| `2026-11-10-kaffeemaschine-stromverbrauch-was-kostet-die-tasse-kaffee` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-02-08 | **blockiert** |
| `2026-11-10-wlan-frust-loesen-so-findest-du-den-besten-router-standort` | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-02-07 | **freigabe-reif** |
| `2026-11-12-wie-viel-streaming-bandbreite-du-wirklich-brauchst-dein` | ⚠️ warnung | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-02-07 | **warnung** |
| `2026-11-13-geschenkkarte-was-du-beim-kauf-und-aufladen-wissen-musst` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-02-12 | **blockiert** |
| `2026-11-13-geschirrspueler-voll-so-sparst-du-wasser-und-strom` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-02-08 | **blockiert** |
| `2026-11-13-mesh-wlan-nachruesten-schluss-mit-funkloechern-in-der-wohnung` | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-02-10 | **freigabe-reif** |
| `2026-11-13-secondhand-kleidung-so-erkennst-du-qualitaet-sparst` | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-02-11 | **freigabe-reif** |
| `2026-11-18-gas-anbieter-wechseln-strategien-gegen-hohe-heizkosten` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (erhöht) | nicht erforderlich | 2027-01-06 | **blockiert** |
| `2026-11-20-mehrwegflaschen-pfand-so-optimierst-du-deine-fixkosten` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-02-09 | **blockiert** |
| `2026-11-30-deine-naechtliche-grundlast-strom-so-erkennst-du-wo` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-02-11 | **blockiert** |
| `2026-12-16-gaspreisgarantie-nutzen-so-sicherst-du-dir-stabile-tarife` | ✅ bestanden | ✅ bestanden | ❌ blockiert | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-16 | **blockiert** |
| `2026-12-19-carsharing-kosten-lohnt-sich-das-auto-teilen-fuer-dich` | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-03-21 | **freigabe-reif** |
| `2026-12-19-ferienwohnung-vergleich-so-rechnest-du-kosten-ehrlich` | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-20 | **freigabe-reif** |
| `2026-12-19-handy-kosten-senken-so-entlarvst-du-teure-tarif-fallen` | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-02-04 | **freigabe-reif** |
| `2026-12-19-heizperiode-beginn-2026-warum-der-gas-check-im-oktober` | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | ✅ bestanden | geprüft (kein Hochrisiko) | nicht erforderlich | 2027-01-20 | **freigabe-reif** |

## Was blockiert – nach Prüfung, nicht nach Dimension

_Die Dimension sagt, wo es weh tut; der Check sagt, was zu tun ist. Besitz und Entscheidung stehen in `data/release_scorecard.yaml`._

| Check | Dimension | Wirkung | Entscheidet | Artikel |
|---|---|---|---|---|
| **F4-fachbefund** | faktenalter | blockiert | Maschine (deterministisch/KI-Autopilot) | 65 |
| **T1w-zeichenlaenge-optimum** | technik | warnung | Maschine (deterministisch/KI-Autopilot) | 8 |
| **F1-faktenfrische** | faktenalter | blockiert | Maschine (deterministisch/KI-Autopilot) | 1 |
| **F2-stand-kennzeichnung** | faktenalter | blockiert | KI-Autopilot hält zurück (kein Handlungsbedarf) | 1 |

- **F2-stand-kennzeichnung** – Schließweg: scripts/editorial_review_gate.py (E16) · betroffen: `2026-08-14-wlan-verbessern-so-bringst-du-speed-in-jede-ecke`

## Offene Fachbefunde (F4) – in Arbeit beim KI-Autopiloten

**820** offene Befunde auf **140** Seiten (live: 238 auf 65 Artikeln) · ältester **64 Tage** · Frist 14 Tage · über der Frist: **478**.

**Ein Prüfdatum schließt keinen Fachbefund.** F1 (Alter) und F4 (Inhalt) sind getrennte Verträge. Kein menschlicher Handlungsbedarf: `scripts/f4_autopilot.py` arbeitet die Befunde täglich ab (Workflow „Faktenfrische (Bestand)“) – Fortgeltung bei reiner Typografie, deterministische Prüfung, KI-Urteil mit Minimal-Korrektur ohne neue Zahlen oder Quellen. Jede Entscheidung steht fassungsgebunden im Ledger (`KI-Autopilot`); der Stand je Befund steht in `BEFUND-AKTE.md`.

⚠️ **394 Befunde** wurden an einem älteren Text erhoben; der Text wurde seither geändert. Entschieden wird der HEUTIGE Text – genau das macht `--entscheiden` fassungsgebunden.

🔴 **Eskalation:** 478 Befunde sind älter als 14 Tage. Der KI-Autopilot nimmt Live-Artikel und die ältesten Befunde zuerst.

_Zusätzlich ist F1 (Faktenalter) blockiert – siehe Deckung unten. Beide Ursachen sind getrennt zu behandeln._

## Faktenfrische-Deckung (der Takt gegen den Bestand)

_Ein Faktenalter wird nicht „plötzlich“ rot: Es wird überfällig, weil der Bestand mehr Prüfungen braucht, als der Takt liefert. Diese Rechnung ist die Ursache der F1-Funde – nicht der F4-Funde._

| Kennzahl | Wert |
|---|---|
| Seiten im Bestand (Posts + Ratgeber) | 189 |
| Fällig heute / überfällig | 13 / 11 |
| Bedarf | 4,56 Prüfungen/Tag (31,9/Woche) |
| Angebot | 27,00/Tag (Budget 27 × 1,00 Läufe/Tag) |
| **Deckung** | **593 %** |
| Rückstand abgebaut | in 0 Tagen (Frist 7 Tage) |
| Nächste Frist | `2026-08-10-dsl-wechselbonus-sichern` am 2027-01-03 (in 1 Tagen) |
| Empfohlenes Budget | 27 je Lauf (Limit 30) |
| Spitzentag (#1039) | ✅ mitgemessen (57 Bündeltage, kein Befund) |

✅ Deckung ausreichend: Der Takt kann den Bestand halten. Ein roter Faktenstand ist damit ein echter Inhaltsbefund (F4), kein Kadenz-Artefakt.

## Blockierende Funde (67 Artikel)

### `2026-08-10-sicher-heizen-so-schuetzt-dich-eine-preisgarantie-gas` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 0180df5f2977b207c54e (praezision): Acht Wochen vor Garantieende können dafür ein guter Zeitpunkt sein; das ist ein Modellwert.; 1eeb2f6dbfdc8f8aa26f (praezision): Bei einer Preisänderung gelten die Fristen aus dem Schreiben.; 5124203f8ec7ccb9f7a6 (luecke): Die Verbraucherzentrale empfiehlt, beim Tarifvergleich einen Bonus nicht einzurechnen.; df58ab03c5b788079ee4 (praezision): Ein hoher Rabatt am Anfang sagt wenig über die Kosten danach aus.; ff5bdce0a2c63bc2bc59 (luecke): Die Verbraucherzentrale ordnet ein, dass Preisgarantien die Beschaffungskosten erfassen; viele Garantien nehmen Netzentgelte, Steuern, Abgaben oder Umlagen aus.

### `2026-08-12-geld-abheben-im-ausland-gebuehren-vermeiden` (blockiert, Risikoklasse erhoeht)

- **F4-fachbefund** [faktenalter]: 1d4095501e717fb30d7b (luecke): Der Hinweis auf einen „Wochenend‑Effekt“ bei Devisenkursen wird ohne Quellenangabe gemacht.

### `2026-08-12-preisgarantie-gas-so-sicherst-du-dir-guenstige-tarife-fuer-2026` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 30caa57be394afb62947 (luecke): Für den angeführten BDEW-Durchschnittspreis von 11,93 Cent/kWh fehlt in den Recherche-Fundstellen ein entsprechender Beleg.; 32a3ea879f2cf126b3a7 (luecke): Der Artikel lässt den in der Quelle explizit genannten Regulierungsrahmen der 'Unternehmenspflichten' unerwähnt, der für den Schutz der Verbraucher beim Anbieterwechsel zentral ist.; 5510ff45348f8ed3626e (luecke): Der Artikel behauptet, es gebe eine Gaspreisgarantie 2026.; 58c4402b0ff3bc45d5cc (luecke): Die genannten Sonderkündigungsrechte bei einseitiger Preiserhöhung werden in den bereitgestellten Quellen nicht behandelt.; 5a33a73fefff74aa0a57 (luecke): Keine Quelle aus den bereitgestellten URLs bestätigt die Pflicht zur ein‑monatigen Vorabinformation bei Preisänderungen für Haushaltskunden.; b0216d07aca92fc9f048 (luecke): Empfehlungen der Verbraucherzentrale werden genannt, jedoch fehlt ein passender Beleg.; c583efe1ce02df3ca2d7 (luecke): Die im Artikel genannte Ersparnis-Berechnung der Bundesnetzagentur für Januar 2026 (360 €) wird durch die allgemeine Übersichtsseite der Behörde nicht gestützt.; d6ae25dfbe5a1b2f622d (luecke): Keine der angegebenen Quellen erklärt die Funktionsweise von Pakettarifen und die mögliche Verfall‑Risiken bei Unterverbrauch.

### `2026-08-14-gasrechnung-senken-fehler-im-spaetsommer-vermeiden` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: ee51e2741c0f51da9534 (luecke): Der Oktober ist dafür ein guter Monat.

### `2026-08-14-sparen-im-herbst-die-besten-spartipps-fuer-die-goldene-jahreszeit` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 663ba4fc43042b66ff99 (luecke): Saisonales Gemüse ist in der Haupterntezeit oft ca. 40 % – 60 % günstiger als außerhalb der Saison; das ist ein Rechenbeispiel.; 82055525fc0132246299 (luecke): Entlüften – 5 min pro Heizkörper, spart bis zu 5 % des Verbrauchs; das ist ein Modellwert.; 9f6952efebf7d8c6ab2e (luecke): Nur bei Ablauf am 31. Dezember und einem Monat Kündigungsfrist ist der 30. November der reguläre Stichtag.; ab9c935f979b868d8841 (luecke): Bei angenommenen 2.000 € verbrauchsabhängigen Heizkosten im Jahr entsprechen 8 % weniger Verbrauch 160 €.

### `2026-08-14-wlan-verbessern-so-bringst-du-speed-in-jede-ecke` (blockiert, Risikoklasse standard)

- **F2-stand-kennzeichnung** [faktenalter]: E16: veralteter Artikelstand 2026 in einem Beitrag aus 2027

### `2026-08-17-kostenloses-girokonto-so-findest-du-ein-konto-ohne-gebuehren` (blockiert, Risikoklasse erhoeht)

- **F1-faktenfrische** [faktenalter]: 46 Tage seit letzter Prüfung (Intervall 45 Tage, YMYL) – keine Veröffentlichung ohne aktuellen Beleg

### `2026-08-18-wohngebaeudeversicherung-vergleich-worauf-du-achten-musst` (blockiert, Risikoklasse hoch)

- **F4-fachbefund** [faktenalter]: 06c02adb918539c238ae (luecke): Es fehlt der Hinweis auf den Regulierungsrahmen zur im Koalitionsvertrag angekündigten Weiterentwicklung der Elementarschadenversicherung, was für die langfristige Planung relevant ist.; 346b5e90d411e723678c (luecke): Es fehlt die Einordnung der Marktsituation: Rund acht Millionen Wohngebäude in Deutschland sind aktuell nicht gegen Hochwasser oder Starkregen versichert.; 3c00a2866c1ae39221a6 (luecke): Es fehlt die Einordnung der Marktlage: Rund acht Millionen Wohngebäude in Deutschland verfügen aktuell über keinen Schutz gegen Elementarschäden wie Hochwasser oder Starkregen.; 57081ee4e7dd07aeb8ad (luecke): Der Artikel nennt keine Marktdaten zur Verbreitung des Schutzes. Laut VZBV sind rund acht Millionen Wohngebäude in Deutschland nicht gegen Naturgefahren wie Hochwasser und Starkregen versichert.; 91c4c4469ebbe25123e2 (luecke): Der Artikel nennt keine Marktdaten zur Versicherungslücke; laut VZBV sind rund acht Millionen Wohngebäude in Deutschland nicht gegen Naturgefahren wie Hochwasser und Starkregen versichert.; a4bf64b9c8e925f6b4a1 (luecke): Der Artikel nennt keine Marktdaten zur Verbreitung des Schutzes; laut vzbv sind rund acht Millionen Wohngebäude in Deutschland nicht gegen Elementarschäden wie Hochwasser und Starkregen versichert.; b0c9d35baec72cee98cf (luecke): Der relevante Regulierungsrahmen fehlt; der vzbv fordert aktuell eine gesetzliche Weiterentwicklung (Pflichtversicherung), um das wachsende finanzielle Risiko durch die Klimakrise abzufedern.; c05585d8490a00ed6a2d (luecke): Der Artikel versäumt es, die Klimakrise als Ursache für das steigende Risiko zu benennen; laut vzbv nimmt Extremwetter zu, was den Elementarschutz zur finanziellen Notwendigkeit macht.; cbe3541943b9f672a035 (luecke): Der relevante Regulierungsrahmen fehlt: Der vzbv fordert von der Bundesregierung eine Weiterentwicklung der im Koalitionsvertrag angekündigten Elementarschadenversicherung.; de2155e8bea3393a4885 (luecke): Es fehlt der Hinweis auf den aktuellen Regulierungsrahmen; der VZBV verweist auf die im Koalitionsvertrag angekündigte Weiterentwicklung der Elementarschadenversicherung.; e123244a63264d09c1c0 (luecke): Der Artikel nennt keine Marktdaten zur Verbreitung des Elementarschutzes; laut VZBV sind aktuell rund acht Millionen Wohngebäude in Deutschland nicht gegen Naturgefahren versichert.

### `2026-08-19-energiediebe-stoppen-so-kannst-du-stromfresser-finden` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 344ecc2b8deb12f5eca6 (praezision): Unpräzise Aussage zum Kompressor‑Stromstoß ohne Daten

### `2026-08-21-haushaltsbuch-fuehren-app-excel-oder-papier` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 3fb91ad1e24531f1b5d1 (luecke): Der für App-Anbieter relevante Regulierungsrahmen (Zulassungspflicht für Kontoinformationsdienste) wird erwähnt, aber nicht durch die BaFin-Quelle belegt.; 9eb9a90899cc8ca66020 (luecke): Sparpotenzial‑Beispiele (z. B. DSL‑Tarifwechsel von 44 € auf 24 €) enthalten konkrete Zahlen ohne Quellenangabe.; b4bd085bc84a6131b644 (luecke): Behauptung, dass 60 % der Haushalte in Deutschland ihr Geld nicht nachverfolgen, wird mit einer Auswertung der Stiftung Warentest angegeben, jedoch fehlt ein entsprechender Nachweis.; baed76dc211bd15dd46f (praezision): Versprechen, dass ein Haushaltsbuch „schnell“ zeigt, welche Posten sich lohnen, ist nicht quantifiziert und fehlt an konkreten Evidenzangaben.; cd40b4a0eea8a19acc9d (luecke): Die Angabe, dass Lebenshaltungskosten oft über 50 % des Nettoeinkommens liegen, ist ein unbelegtes Marktdatum.; d7c3cfb422310cf26ca6 (praezision): Die Aussage, dass die 50‑30‑20‑Regel für ein Nettoeinkommen von 2.500 € realistisch sei, wird ohne Hinweis auf regionale Unterschiede oder empirische Daten präsentiert.

### `2026-08-21-mietwagen-buchen-ohne-kaution-fallen-urlaub` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 05e3dbf0f37f5fb46154 (luecke): Die Verbraucherzentrale rät zu einem Schutz ohne Selbstbeteiligung.; 53c3fde8e986e6560890 (luecke): Die Behauptung, dass Flughafen‑Mietstationen 15 %‑25 % teurer sind, wird von der Verbraucherzentrale nicht bestätigt.; 86eddc83fca5e493c162 (luecke): Die Aussage, dass die Kaution 3 bis 21 Werktage blockiert bleibt, ist nicht belegt.; 89adecebaae75c147402 (luecke): Die Aussage, dass eine „Zero‑Excess“-Option die Kaution komplett auf 0 € senkt und dafür 5 €‑12 € pro Tag kostet, wird von der Verbraucherzentrale nicht belegt.; a1a269b73a1b9c2dfc88 (luecke): Der Hinweis, dass eine Vollkasko ohne Selbstbeteiligung nur 3 €‑8 € pro Tag mehr kostet, fehlt in den Angaben der Verbraucherzentrale.; d7d9a3388c4986ef49b9 (luecke): Versichert ist nur, wer im Mietvertrag als Fahrer steht.

### `2026-08-24-mehr-freiheit-durch-verzicht-clevere-frugalismus-tipps` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 3fe383f6d452737f66f2 (praezision): Die im Teaser und Text genannten monatlichen Ersparnisse von 350 € bis 600 € werden als Marktfakten ohne Quellenbeleg oder methodische Herleitung (z. B. Referenzhaushalt des Statistischen Bundesamtes) angeführt.; 7bba759bbb4ca14c7f35 (luecke): Der Ratgeber empfiehlt Tarifwechsel bei Energie zur Kostensenkung, verschweigt aber den aktuellen Markttrend massiv steigender Energiepreise (+14,9 %), was die Kalkulation der 50-Prozent-Fixkostenquote gefährdet.; e8e32a383b6f803cc8d4 (veraltet): Die Einschätzung zur Inflation ist unpräzise: Die aktuelle Inflationsrate liegt laut Destatis bei +2,8 % (Oktober 2026), wodurch die genannten Tagesgeldzinsen von 0,5 % bis 1,5 % den Wertverlust deutlich weniger ausgleichen als suggeriert.; efa222efbc6799636a7f (praezision): Die Einsparungen werden als Fakten ('Typische Ersparnis') statt als Modellannahmen deklariert; die zugrunde liegenden Referenzwerte fehlen in der genannten Quelle.

### `2026-08-24-preisgarantie-gas-so-schuetzt-du-dich-vor-preisspruengen` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 252413dcc16cea146beb (luecke): Der Artikel behauptet, dass eine Preisänderung meist einen Monat vorher angekündigt werden muss, ohne dafür eine Quelle anzugeben.; 48a0a962046c8315270e (praezision): Die Behauptung, dass eine Preisgarantie einen Teil des Risikos auf den Anbieter überträgt und dafür ein höherer Startpreis üblich ist, fehlt eine konkrete Quelle und bleibt vage.; 499a8e4150ec9068361e (luecke): Die Aussage, dass eine Preisgarantie ausschließlich die im Vertrag genannten Preisteile schützt, wird nicht durch die angegebenen Quellen belegt.; 7eec4b8800b6124c8bb9 (luecke): Der Anteil von bis zu 70 % des Gaspreises durch Netzentgelte, Steuern und Abgaben wird angegeben, jedoch fehlt in den aktuellen Quellen die entsprechende Angabe.; 859d1f67986bdc50a14e (luecke): Für die Grundversorgung wird eine sechs‑Wochen‑Frist vor Preisänderungen gefordert – die genannte Frist ist in den verfügbaren Quellen nicht nachweisbar.; 9326152f4d788cff56bd (praezision): Die Aussage, dass man „in der Regel“ zum Zeitpunkt der Preisänderung Sonderkündigungsrecht hat, ist unpräzise und wird nicht durch eine konkrete Regelung belegt.; 98d628db587d892c4b1b (luecke): Keine Quelle belegt, dass für die Grundversorgung strengere Regeln nach § 5 StromGVV/GasGVV gelten.; ae5c1cc959922995cf1b (luecke): Keine Quelle belegt, dass beim Lieferantenwechsel der technische Anschluss unverändert bleibt und bei Verzögerung Grund‑ oder Ersatzversorgung greift.; d215addd22dea72c44df (luecke): Die Angabe, dass die Verbraucherzentrale etwa 6 % weniger Heizenergie pro Grad niedrigerer Raumtemperatur nennt, fehlt eine Quellenangabe.

### `2026-08-26-handytarif-vergleichen-2026-guenstige-tarife` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 0b4755213f0c38321710 (luecke): Behauptung 'kein üblicher Wechselgewinn' ohne Daten; 3e0c5fa74179e97866b8 (luecke): Preisangabe 9,99 € monatlich ohne Quelle; ae90ebae2842ff9f97f1 (praezision): Aussage über Downloadwert vs Gesprächsqualität ohne Beleg; b2611d9120121d0ad785 (praezision): Empfehlung, nicht den günstigsten Tarif zu wählen, fehlt Beleg; fcb8168c18bd423c5180 (praezision): Unterschiedliche Aufgaben von 2‑Jahres‑ vs monatlich kündbarem Vertrag ohne Beleg

### `2026-08-26-warmwasser-sparen-rechnung-hinter-dem-hahn` (blockiert, Risikoklasse erhoeht)

- **F4-fachbefund** [faktenalter]: 7efbcd7a4275fe1577bb (luecke): Verweise auf die Verbraucherzentrale (Tipps zum Heizkosten sparen, Heizung optimieren) können nicht mit den angegebenen Fundstellen belegt werden.

### `2026-08-28-lastschrift-und-dauerauftrag-abbuchungen-pruefen` (blockiert, Risikoklasse erhoeht)

- **F4-fachbefund** [faktenalter]: 1cc830a25d3ae505dd0e (praezision): Die Frist von acht Wochen gilt für autorisierte Lastschriften (ohne Angabe von Gründen). Bei unautorisierten Lastschriften (ohne Mandat) beträgt die gesetzliche Frist zur Rückgabe 13 Monate.; 32f827af8f4695488e97 (praezision): Banken dürfen vom Zahler (Kontoinhaber) in der Regel kein Entgelt für eine Rücklastschrift verlangen, die mangels Deckung oder wegen eines berechtigten Widerspruchs erfolgt.; 642d9c53e557ff642257 (luecke): Es fehlt der Hinweis auf die gesetzliche 13-Monats-Frist gemäß Zahlungsdiensterecht (PSD2) für die Meldung nicht autorisierter oder fehlerhafter Kartenzahlungen.; 8230373c2c33722d66d8 (praezision): Die Bezeichnung als 'wirksamste Maßnahme' ist ein Superlativ ohne messbare Datenbasis oder Vergleich mit anderen Sicherheitsmechanismen.; efee7b0cefffa501cc57 (praezision): Stromabschläge sind untypisch für Daueraufträge, da sich die Beträge nach Jahresabrechnungen meist ändern; hier ist die Lastschrift der Standard, um Zahlungsfehler zu vermeiden.

### `2026-09-02-september-roadtrip-clevere-wege-zum-mietwagen-schnaeppchen` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 532c106715d8b48988db (luecke): Keine Quelle für die Faustregel, dass eine Buchung 3‑4 Monate im Voraus die Hälfte des Schalterpreises spart; ce6cf97fbf75b663a7b7 (luecke): Keine Quelle für die behauptete Preisreduktion von 40‑50 % im September gegenüber August

### `2026-09-03-kreditkarte-vergleichen-kostenlos-sicher-bezahlen` (blockiert, Risikoklasse erhoeht)

- **F4-fachbefund** [faktenalter]: 0443661e8d7a5606c3fb (praezision): Die Haftungsgrenze von 50 Euro ist kein frei gewählter Modellwert, sondern die gesetzliche Obergrenze für Verbraucher bei nicht autorisierten Zahlungen vor der Sperranzeige gemäß Zahlungsdiensterecht.; 1eb52ad82f673c85eda9 (luecke): Für die Angabe des üblichen Kreditrahmens (500 bis 5.000 €) fehlt ein Beleg durch Marktdaten oder eine Referenz auf Verbraucherschutz-Standards, da dies als Marktfaktum positioniert wird.

### `2026-09-04-finanzielle-freiheit-erreichen-denke-dich-reich` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 20c08cb650ef6e24af64 (luecke): Der Ratgeber vernachlässigt bei der Kalkulation der Sparfähigkeit die massive Preissteigerung bei Energie (+14,9 %), die das Budget für monatliche Sparraten erheblich belastet.; 37e0b592433e2bbbd9c7 (praezision): Die Angabe einer TER von 0,15 % für einen MSCI ACWI ist ein konkreter Marktwert, der weder durch die Fundstellen belegt noch als rein fiktive Modellannahme ausreichend isoliert ist.; 6aafb23c0c6dbb06ce3b (veraltet): Die im Rechenbeispiel zur Realrendite genutzte Inflationsrate von 2 % ist veraltet; die vorläufige Rate für Oktober 2026 beträgt laut Statistischem Bundesamt 2,8 %.; 8b7142bcd60f15b3e6ce (luecke): Die genannten Inflationsdaten für Oktober 2026 (2,8 % Gesamt, 14,9 % Energie) werden durch die allgemeine Übersichtsseite nicht gestützt; zudem liegt das im Beleg genannte Abrufdatum (August 2026) vor dem Berichtszeitraum (Oktober 2026).; a755f8339b5f0d339cba (luecke): Für den Referenzwert zur Risikoreduktion nach 15 Jahren fehlt die Nennung eines Absenders oder einer statistischen Basis (z. B. historisches Renditedreieck).

### `2026-09-07-frugalismus-tipps-mehr-freiheit-durch-bewussten-konsum` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 24f05ddc03ffdd50118f (praezision): Die Kalkulation der Fixkostenersparnis bei Energie (Strom/Gas) ist unpräzise, da sie den aktuellen Preisanstieg von +14,9 % bei Energieprodukten nicht einbezieht.; 27ba1df3c2fc5e700d86 (luecke): Die Preissteigerung bei Nahrungsmitteln (+0,4 %) für Oktober 2026 wird von der verlinkten Übersichtsseite nicht ausgewiesen; eine allgemeine Themen-Übersicht belegt keine konkreten Prozentwerte.; 4816322f061dfdc03bcd (luecke): Bei den Einsparpotenzialen für Lebensmittel fehlt der Bezug zur aktuellen Preissteigerung von +0,4 % bei Nahrungsmitteln.; 7017065ee7c74c7ae452 (veraltet): Der Artikel nutzt Kostenszenarien für 2024/2025, während aktuelle Daten für Oktober 2026 eine Inflationsrate von +2,8 % ausweisen.; de65803a98a29f6d85bc (luecke): Der Anstieg der Energiepreise um 14,9 % für Oktober 2026 ist in der verlinkten Übersicht nicht enthalten; zudem liegt das Abrufdatum der Quelle (August 2026) vor dem behaupteten Datenstand.

### `2026-09-07-frugalismus-tipps-so-vermeidest-du-teure-alltagsfehler` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 1e06a96f6f71e104ce0b (praezision): Während Meal Prep als großer Sparhebel betont wird, zeigt die Marktlage für Nahrungsmittel eine moderate Teuerung von nur 0,4 %, was die Priorisierung der Sparbemühungen relativiert.; 653abcc37c989926d117 (luecke): Realistisches Potenzial: Schon kleine Anpassungen sparen oft 1.200 bis 3.700 € pro Jahr als Beispielwert.; 81c6a707139046b83ccd (luecke): Der Ratgeber empfiehlt die Revision von Fixkosten, lässt aber die drastische Preissteigerung bei Energie von +14,9 % unerwähnt, die ein wesentlicher Treiber der Haushaltsausgaben ist.; 8cc00288af8a1f2b02d8 (veraltet): Die Budget-Tipps berücksichtigen nicht die aktuelle Inflationsrate von 2,8 % (Stand Oktober 2026), was die Kaufkraft-Annahmen im Haushaltsbuch beeinflusst.

### `2026-09-07-heizkosten-senken-mit-diesen-strategien-sparst-du-sofort` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 3f0a88ede9d44ee910cb (luecke): Es fehlt der Hinweis auf das offizielle Beschwerdeportal der Bundesnetzagentur, über das Verbraucher Probleme mit Anbietern direkt melden können.; 51e259fd2d8582e774f7 (luecke): Der Ratgeber versäumt es, bei der Tarifprüfung auf die behördlichen Schlichtungsverfahren hinzuweisen, die Verbrauchern bei Streitigkeiten mit Energieversorgern zur Verfügung stehen.; 55f8eeedc587cf0895ee (luecke): Der Artikel erwähnt keine behördlichen Informationsquellen wie das Verbraucher-Radar, das Transparenz über den Energiemarkt und Verbraucherschutzthemen bietet.; 9b34ec7151fd56fed6e7 (luecke): Die Verbraucherzentrale nennt rund 6 % weniger Heizenergie pro Grad als Faustwert im Modellfall; das ist ein Modellwert.; b2910b8e827e89209eec (luecke): Der Verbraucherservice Energie der Bundesnetzagentur nimmt Anfragen und Beschwerden entgegen.; e99defc40b999db32d7e (luecke): Ein Abschlag von 130 € macht den Tarif nicht günstiger; das ist ein Modellwert.

### `2026-09-09-notgroschen-die-wahrheit-ueber-das-finanzielle-polster` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 009906e47bcc8265b36a (luecke): Angestellte reichen oft drei bis sechs Monatsausgaben als Sicherheit

### `2026-09-11-5-einfache-frugalismus-tricks-fuer-den-alltag` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 0e4522466b6a0b102d0b (luecke): Preissteigerung bei Nahrungsmitteln von +0,4 % im Oktober 2026 wird angegeben, ohne Nachweis.; 5a1bf10697f58e5fe14a (luecke): Der Ratgeber nennt Sparbeispiele für Heizkosten, lässt aber die aktuelle Preissteigerung bei Energie von +14,9 % (Stand Oktober 2026) unerwähnt, die den finanziellen Druck auf Haushalte massiv erhöht.; e48f9237cff6397c49a6 (praezision): Die in Aussicht gestellten Ersparnisse von bis zu 200 € werden nicht ins Verhältnis zur aktuellen Inflationsrate von +2,8 % gesetzt, welche die reale Kaufkraft des gesparten Geldes mindert.; f6de6b078d49f9d42e0e (praezision): Beim Fokus auf Lebensmittelplanung fehlt der Hinweis auf die vergleichsweise moderate Preissteigerung von +0,4 % bei Nahrungsmitteln, was diesen Hebel gegenüber den stark steigenden Energiekosten relativiert.

### `2026-09-11-50-30-20-regel-beherrsche-dein-budget-im-jahr-2026` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 6cb2229c5eb83b02da23 (veraltet): Die Kalkulation der Fixkosten (Energie 140 €) und die Empfehlung zur Senkung der Kosten ignorieren den aktuellen Markttrend massiv steigender Energiepreise (+14,9 %), was die 50-Prozent-Quote für notwendige Ausgaben gefährdet.; f00055a1cb65ee22165f (luecke): Der Ratgeber verspricht eine 'planbare' Budgetierung, lässt aber die aktuelle Inflationsrate von 2,8 % unerwähnt, die insbesondere den Block der notwendigen Ausgaben (Nahrungsmittel +0,4 %) dynamisch belastet.

### `2026-09-11-guenstig-durch-den-winter-heizungs-check-im-spaetsommer` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 96e87ecf842514cd0269 (luecke): Bei 18.000 kWh im Jahr macht schon ein Cent Preisunterschied rund 180 € im Jahr aus; das ist ein Modellwert.

### `2026-09-11-standby-kosten-reduzieren-so-entlarvst-du-stromfresser` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 9d67a5e6bd11212c7c1e (praezision): Die Aussage, dass bestimmte Gerätegruppen (TV‑Ecke, Homeoffice, alte Audio‑Technik) zuerst zu senken „lohnt“, wird ohne messbare Daten oder Vergleichskriterien gemacht.; a7f69a854430d62a4a3e (luecke): Die Empfehlung, dass ein günstigerer Arbeitspreis der zweite wichtigste Hebel sei, fehlt jede Quelle oder regulatorische Einordnung.; e6e6a44d490c2049d063 (luecke): Keine Angabe zum regulatorischen Rahmen für Stromversorgung und Grundversorgung

### `2026-09-20-finanzieller-puffer-wie-viel-notgroschen-ist-genug` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 7da9383cbc6a45e1a3ac (praezision): Der Modellwert für Lebensmittel (320 €) wird nicht mit der aktuellen Preissteigerung von +0,4 % abgeglichen, um die Validität der Kalkulationsbasis zu stützen.; da7852bcca291061c39b (praezision): Die Modellrechnung für Fixkosten berücksichtigt nicht die spezifische Teuerung bei Energie (+12,7 %), was bei der Kalkulation von Strom und Gas zu einer Unterdeckung führen kann.

### `2026-09-20-gasrechnung-senken-so-bereitest-du-dich-im-spaetsommer-vor` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 3e614db9d9c92d351e18 (praezision): „Der Tarif kann völlig richtig sein. Trotzdem kommt eine Nachzahlung, wenn die Abschläge zu niedrig waren.“ – keine quantitative Untermauerung.; 589f576ccdaaca917b06 (praezision): „Bei einer Zentralheizung im Mehrfamilienhaus läuft der Gasvertrag häufig über den Vermieter oder die Eigentümer.“ – ungenaue Angabe ohne Daten oder Quellen.; 6fdf31c3b68b6122bd0d (praezision): Die pauschale Formulierung, dass bei zentraler Heizung der Vermieter oder die Eigentümergemeinschaft den Anbieter wählt, ist zu ungenau und nicht belegt.; 722a160a215d8ee2b8e7 (praezision): „Eine Abschlagssenkung spart nichts; sie kann eine Nachzahlung vergrößern.“ – pauschale Aussage ohne Nachweis.; a6dca04512f9a10fc936 (luecke): Bei 18.000 kWh sind 1 Cent pro kWh bereits 180 € im Jahr; das ist ein Beispielwert.

### `2026-09-20-gasrechnung-senken-spaetsommer-check-spart-hunderte-euro` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 264c091aac928b06ed23 (luecke): Bei zentraler Heizung tritt die Heizkostenabrechnung an die Stelle eines eigenen Gasvertrags; den Anbieter kannst du dann häufig nicht selbst wechseln, wobei dies nicht immer belegt ist.; 5a25ddcd4aa09d063d92 (praezision): Ein Tarifabstand von 300 € ist dringlicher als eine Thermostateinstellung für fünf Euro; das ist ein Modellwert.; 63f8afa26e15923e859e (luecke): Bei 18.000 kWh Jahresverbrauch macht schon 1 Cent pro kWh rechnerisch rund 180 € im Jahr aus.

### `2026-09-21-grundversorgung-strom-und-gas-was-sie-leistet` (blockiert, Risikoklasse erhoeht)

- **F4-fachbefund** [faktenalter]: 68afba3e6a16a364ce45 (praezision): Die Kündigungsfrist in der Grundversorgung ist gesetzlich exakt auf zwei Wochen festgelegt, was für den Leser eine wichtigere Information ist als die vage Bezeichnung 'kurze Fristen'.; dc5ff05c5dda79d01373 (luecke): Es fehlt der Hinweis auf die gesetzliche Befristung der Ersatzversorgung auf maximal drei Monate, nach denen sie automatisch endet.

### `2026-09-28-zaehlerstand-ablesen-und-melden-schaetzwerte-vermeiden` (blockiert, Risikoklasse erhoeht)

- **F4-fachbefund** [faktenalter]: 780af701a2eaa465d46a (luecke): Behauptung, dass die meisten Versorger Selbstablesungen außerhalb des Fensters akzeptieren, fehlt belegt.

### `2026-10-02-gasabschlag-berechnen-so-planst-du-die-heizsaison-richtig` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 04e40219cb4ff593b415 (praezision): Die Angabe, dass Anbieter den Abschlag auf elf oder zwölf Raten verteilen, ist ohne Beleg ungenau, da die Ratenzahl vertraglich variieren kann.; 1779a7cc061ccc054a53 (praezision): Superlativ, dass Grundversorgung „fast sicher im teuersten Tarif des Marktes“ liegt, ohne Messdaten.; 2d01dc2629ad9c81f569 (luecke): Die Aussage, dass die Grundversorgung fast immer der teuerste Tarif ist, wird nicht durch eine Quelle belegt.; 2eaf11bd229f7172ddeb (luecke): Behauptung, dass Grundversorgung häufig teurer ist, wird nicht durch die angegebenen Quellen gestützt.; 753d85e326de7fc00df0 (luecke): Angabe zum Sonderkündigungsrecht nach § 41 Abs. 3 EnWG fehlt eine Quelle.; 799c93c89a10fc3cf267 (luecke): Das Sonderkündigungsrecht bei Preiserhöhungen im Winter wird genannt, ohne regulatorische Grundlage zu nennen.; c4b06582dc54864914fa (praezision): Ein kleiner Abschlag macht dein Gas nicht billiger.; cd9dc1437a57dc410aa6 (luecke): Keine Quelle belegt, dass ein monatliches Zählerstand‑Ablesen ausreichend ist.

### `2026-10-02-preiswert-surfen-so-findest-du-den-optimalen-dsl-anschluss` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 0005291b262ac8a808cf (luecke): Kabel (Koax) – Preis im Monat ca. 25–50 €.; 074a3633b3918a84b7f8 (praezision): In der Stadt ermöglicht Vectoring bis zu 250 Mbps stabil.; 36e2ad0d3e81d496c0bc (praezision): Ein Film in Full‑HD braucht rund 10 Mbps, in 4K etwa 25 Mbps.; ad8aea33e6a8366f153a (luecke): Glasfaser – Preis im Monat ca. 30–60 €.

### `2026-10-02-weihnachten-budget-planen-ohne-schulden-durch-die-feiertage` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 0e8700198654b79cceea (luecke): Spielzeug und Technik sind im November am billigsten, rund um die großen Aktionstage; 3f8a93ad50cbf2a330dc (luecke): Die Inflation lag im Oktober 2026 bei +2,8 %, Nahrungsmittel verteuerten sich mit +0,4 % deutlich schwächer, Energie dagegen mit +14,9 % stark; aa69f9e90775868c2304 (luecke): Viele Banken nehmen dafür mehr als zwölf Prozent Zinsen

### `2026-10-05-bueroausstattung-steuerlich-clever-absetzen-so-vermeidest` (blockiert, Risikoklasse erhoeht)

- **F4-fachbefund** [faktenalter]: 2c3e53344be00d8a4db8 (luecke): Keine Quelle für die 800 €‑Grenze (netto) als GWG‑Schwelle angegeben; 437f7d2dc3cf276d97d9 (luecke): Fehlende Quelle für die 10 %‑Grenze bei gemischter privater/beruflicher Nutzung; 5eca58740b965fa41afd (luecke): Fehlende Quelle für die Abschreibungsdauer von Büromöbeln (13 Jahre); 6724b86c440104232596 (luecke): Keine Quelle für die ein‑jährige Nutzungsdauer von Computern und Peripherie angegeben; 6f57e818d57c755f729f (luecke): Keine Quelle für die Home‑Office‑Tagespauschale von 6 € (max. 1.260 €) angegeben

### `2026-10-05-erster-eigener-haushalt-fixkosten-richtig-ordnen` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: c92de62eaad3f27928c1 (luecke): Der Gesetzgeber begrenzt die erste Bindung auf höchstens zwei Jahre. Danach kannst du mit einem Monat Vorlauf aussteigen.

### `2026-10-07-7-gewohnheiten-fuer-finanzielle-freiheit` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 25d6b9a720f981e8e9df (praezision): Bei der Bewertung flexibler Kosten sollte die moderate Preisentwicklung bei Nahrungsmitteln (+0,4 %) den stark steigenden Energiekosten gegenübergestellt werden, um Sparpotenziale zu priorisieren.; 3693b612533c24dcd1ea (luecke): Der Ratgeber empfiehlt die Prüfung von Stromverträgen, vernachlässigt aber den massiven Preistrend bei Energie von +12,2 %, der die Kalkulation der Fixkosten aktuell dominiert.; c877eeff8842942c0071 (praezision): Die allgemeine Budget-Transparenz ist ohne Einbezug der Inflationsrate von 2,8 % unvollständig, da Preissteigerungen die Planungssicherheit der 'festen Kosten' kontinuierlich untergraben.

### `2026-10-07-campingurlaub-2026-clever-sparen-ohne-komfortverlust` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: a5d105b57e5550fa6b49 (luecke): Eine einzelne Stellplatzbuchung ist nicht automatisch eine Pauschalreise. Ob Mietrecht, ein anderer Vertrag oder Pauschalreiserecht relevant ist, hängt von den konkret gebuchten Leistungen und dem Vertrag ab.

### `2026-10-07-dsl-anbieter-wechseln-warum-treue-dich-bares-geld-kostet` (blockiert, Risikoklasse erhoeht)

- **F4-fachbefund** [faktenalter]: 0862d76bfb5a19057926 (luecke): Meist nichts. Der neue Anbieter übernimmt die Portierung.; 5840903607078278ac92 (luecke): Die anfängliche Bindung darf bei Internetverträgen nicht länger als 24 Monate sein ([§ 56 TKG]); c8e272981ba0d2c4f537 (luecke): Ein Tarif mit höchstens zwölf Monaten Laufzeit muss dir ebenfalls angeboten werden ([§ 56 Absatz 1 TKG]); e7251952c94ea8212810 (luecke): Der Wechsel soll den Anschluss nicht länger als einen Arbeitstag unterbrechen. Das regelt § 59 Absatz 2 TKG.

### `2026-10-07-handyvertrag-kuendigen-raus-aus-der-kostenfalle-verlaengerung` (blockiert, Risikoklasse erhoeht)

- **F4-fachbefund** [faktenalter]: 087adbe2545ba4786a10 (luecke): Angabe, dass nach stillschweigender Verlängerung mit einem Monat Frist gekündigt werden kann, wird nicht durch aktuelle Quellen belegt.; 71c6a3f8971debc0d261 (luecke): Behauptung, ein Kündigungs‑Button sei für bestimmte kostenpflichtige Verträge vorgeschrieben, fehlt an aktueller Quellenunterstützung.; 9593e535bce55f4283e6 (praezision): Die Empfehlung zum Preisvergleich lässt den aktuellen Marktdruck (sinkende Umsätze bei O2) außer Acht, der für die Verhandlung von Rückholangeboten bei Kündigung entscheidend sein kann.; ce72c58d4b7abfd4b0f0 (praezision): Der Artikel behauptet, es gebe keine einheitliche Kündigungsfrist für Handyverträge, obwohl gesetzliche Vorgaben existieren.

### `2026-10-07-urlaub-sparen-7-clevere-wege-deine-kasse-zu-fuellen` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 186f7e3707689af1bcb6 (praezision): Eine zentrale Lage kann den Preis erhöhen, aber Wege verkürzen.; 5204dfa2373f7ace266c (luecke): Keine Quelle belegt die Empfehlung der Verbraucherzentrale, größere Ausgaben vorauszuplanen.; d6c7c3fa163d2d132d7f (luecke): Keine Quelle belegt, dass der erste angezeigte Preis selten die ganze Reise abdeckt.

### `2026-10-07-wie-smart-home-geraete-deine-stromrechnung-wirklich-druecken` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: a10511ed618384aa7b88 (luecke): Der Artikel nennt keine regulatorischen Vorgaben oder Zertifizierungen (z. B. CE‑Kennzeichnung, Sicherheitsanforderungen) für Smart‑Home‑Geräte, obwohl solche Vorgaben von der Bundesnetzagentur beschrieben werden.

### `2026-10-09-balkonkraftwerk-foerderung-so-holst-du-dir-geld-zurueck` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 3cd72b529d5798ecc13f (luecke): Der Bund zahlt für Balkonkraftwerke keinen Zuschuss an Privathaushalte.; 9a8af8f58e0f0cf08538 (luecke): Die BAFA fördert keine Balkonkraftwerke.; a308f98c9d23da43b94b (luecke): Ein regionaler Zuschuss beträgt 100 €.

### `2026-10-09-energiekosten-senken-smarte-helfer-fuer-den-haushalt` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 1636b5a333581ca6dfa1 (praezision): Aussage, sich ein Smart‑Home‑Gerät nach weniger als vier Jahren amortisiert, ohne Messgröße oder klare Annahmen.; 4d0125136c5b940946e4 (luecke): Lichtsteuerung: Bedarfssteuerung – 2 bis 5 % des Stromverbrauchs.; e1eb9c061c729a86c8c5 (luecke): Angabe, smarte Thermostate sparen 10 % bis 25 % der Heizkosten – fehlt belegbare Quelle.

### `2026-10-12-dein-weg-zu-geringeren-monatskosten-schritt-fuer-schritt` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 7c2624072c861d136c96 (luecke): Die pauschale Behauptung zu Preisunterschieden zwischen Standardtarifen und Angeboten ist ein Marktdatum ohne Beleg oder eigene Messung (Regel 9a/9e).

### `2026-10-12-haushaltskosten-reduzieren-so-gewinnst-du-die-kontrolle` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 4db094b921c9c90bdb99 (luecke): Keine Quelle für die Aussage, dass die Grundversorgung gesetzlich garantiert ist.; 77e26ed8030c93d096dc (luecke): Keine Quelle für die Faustregel, dass Fixkosten maximal etwa die Hälfte des Nettoeinkommens betragen sollten.; db9c0b67a94801732866 (luecke): Keine Quelle für die Behauptung, dass ein neues Gesetz monatliche Kündigungen ermöglicht.; f344ccf3edd576ba7da4 (luecke): Keine Quelle für die Angabe, dass ein Stromanbieterwechsel online nur wenige Minuten dauert.

### `2026-10-12-kleine-energiespar-tricks-die-deine-kosten-sofort-senken` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 160952f2b75799295e08 (praezision): Die wichtige Unterscheidung zwischen teurer Grundversorgung und Sonderverträgen fehlt; fast jeder zweite Haushalt kennt diesen preisentscheidenden Unterschied nicht.

### `2026-10-12-waermepumpe-vs-gasheizung-2026-so-entscheidest-du-richtig` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 34e4bb2acfa235699da5 (luecke): Der Artikel erwähnt keinen regulatorischen Rahmen (z. B. Bundesnetzagentur) obwohl diese Institution für Strom‑ und Gasmärkte zuständig ist.; 42b9d842341d892d42d0 (luecke): Angaben zu staatlichen Zuschüssen (bis zu 70 %) und deren Auswirkung auf den Eigenanteil fehlen eine Quellenangabe.; 866d8b711dc2de369444 (luecke): Hinweis, dass ein spezieller Stromtarif für Wärmepumpen die Kosten senkt, wird nicht durch eine Quelle belegt.; bd4c46a336f33a639f05 (luecke): Preisannahmen für Strom (30 ¢/kWh), Gas (10 ¢/kWh) und CO₂‑Aufschlag (5 ¢/kWh) werden ohne belegbare Daten präsentiert.; e76768fdef3ef5afa026 (luecke): Die behauptete Amortisationsdauer von 10‑12 Jahren für eine Wärmepumpe basiert auf einer Modellrechnung ohne nachweisbare Quelle.

### `2026-10-23-stromkosten-senken-clevere-haushaltsgeraete-im-ueberblick` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 0ebdf4b9b8bff57102eb (luecke): Ein altes A+++ Gerät landet heute oft nur noch in Klasse D oder E.; 18b3deb861e1a9634936 (luecke): Strompreis von 40 ct/kWh wird als Annahme verwendet.; 1eae5c7e2bbd95a3362c (luecke): Tabelle mit konkreten kWh‑Werten und Euro‑Ersparnissen für neue vs. alte Geräte.; 8547ce3daa75aabb30d4 (luecke): Annahme von 40 ct/kWh und daraus resultierende Jahres‑Ersparnis von 52 € für einen Kühlschrank‑Tausch.; e40a2ee5c7baa5f8567b (luecke): Sparsame Geräte senken deinen Verbrauch in der Beispielrechnung unten um bis zu 40 %.; feb71513c6fb7064dc92 (luecke): Der Stromverbrauch von Kühlschrank und Waschmaschine macht in der Modellrechnung rund 30 % der Kosten im Haushalt aus.

### `2026-10-24-bankgebuehren-senken-7-schritte-zum-guenstigeren-konto` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 04ae33652c1c5eb4e2b8 (luecke): Ein kurzer Check spart dir oft mehrere hundert Euro im Jahr.; 1f7545c4430047a6f432 (luecke): Aussage, dass bei normalem Einkommen Gebühren fast Null seien, ohne Evidenz.; 29b0e5039988b1e64fe6 (luecke): Behauptet, ein Kontowechsel sei in der Regel komplett kostenlos, ohne Beleg.; 9800545ae945ec280b34 (luecke): Ein Wechsel ist für dich in der Regel komplett kostenlos als Beispielwert.; d9d0bdc39f071b10aec3 (luecke): Behauptet, ein kurzer Check spare mehrere hundert Euro im Jahr, ohne Quelle.; deb99c077490b30d718d (luecke): Fehlt Hinweis auf den gesetzlichen Kontowechselservice und die Aufsicht (BaFin/EU‑Aufsichtsrahmen).

### `2026-10-24-energieeffizienz-im-haushalt-5-schnelle-spartricks` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 13881a9dcd52a15f3ae7 (luecke): Freie Heizkörper und schlaue Regler sparen im Schnitt 10 % der Kosten.; 228ef205074fdc3fb4b3 (luecke): Der Heiz-Faustwert (6 % Ersparnis pro Grad) fehlt in der angegebenen Quelle und ist nicht am Satz belegt.; d7c301604b02d49e8d65 (luecke): Der behauptete Budgetanteil von 30 % für Energie ist ein spezifischer Marktwert, der in der angegebenen Quelle nicht vorkommt.; e26ca714c5240c70b8fb (luecke): Deutsche Haushalte geben rund 30 % ihres Budgets für Energie aus; das ist ein Modellwert.; e6582cb3b97ad1898bb4 (luecke): Neue Gummis an Fenstern senken den Wärmeverlust um bis zu 15 %; f62226cd18ab40805f0b (luecke): Ein jährlicher Vergleich der Anbieter bringt oft 5 % Ersparnis.

### `2026-10-24-etf-sparplan-starten-schritt-fuer-schritt-zum-monatlichen` (blockiert, Risikoklasse erhoeht)

- **F4-fachbefund** [faktenalter]: c7bafbddc103c3d5c136 (luecke): Bei einem günstigen Anbieter liegen deine Kosten unter 0,2 % des Kapitals; das ist ein Modellwert.; e14269917c362bb58b96 (luecke): Bei 5 % Rendite im Jahr entstehen rund 30.000 €.; e8fe54706b3912e7c826 (luecke): Ein Index wie der MSCI World enthält über 1.500 Firmen aus der ganzen Welt; das ist ein Beispielwert.

### `2026-10-27-frugalismus-familie-clever-sparen-ohne-verzicht` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: c50fa5aac65321c98175 (luecke): Die massive Preissteigerung bei Energie von +12,7 % wird nicht als Ursache für die „Anspannung“ bei der Abrechnung angeführt, obwohl die Quelle dies explizit ausweist.

### `2026-10-28-flugvergleich-im-winter-so-findest-du-echte-billigfluege` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 381dd90113dd1ee72f39 (praezision): Das Versprechen, 'alle Gebühren' auf Portalen zu sehen, ist ohne Messgröße unpräzise, da Portale systembedingt nur eine Marktauswahl zeigen.; 4483a81dd1c292034cd0 (praezision): Die Warnung vor einer 'sehr hohen Strafgebühr' am Gate ist ein Superlativ ohne messbare Daten oder konkrete Preisbeispiele.; 6f4b591e9cadb27adf49 (luecke): Bei der Erwähnung von Stornierungen durch Airlines fehlt der Hinweis auf den rechtlichen Rahmen (z. B. EU-Fluggastrechte).; 8c132945f1733bd3136a (luecke): Die statistische Aussage zu günstigeren Preisen an Dienstagen und Mittwochen ist ein Marktdatum ohne Fundstelle in der Quelle.; cf60024b74a5e86b50c0 (luecke): Die statistische Aussage zur Preisgünstigkeit von Dienstag und Mittwoch ist eine Marktprognose ohne Beleg in der genannten Quelle.

### `2026-10-28-oekostrom-anbieter-wechseln-sicher-gruen-und-bezahlbar` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 05a80f9df75d17566a35 (praezision): Preiserhöhungen können trotz vertraglicher Bindung unzulässig sein, wie ein erfolgreiches Urteil gegen ExtraEnergie wegen unberechtigter Erhöhungen zeigt.; 294a7c7c900cfc2ad45e (praezision): Eine Preisgarantie bietet keine absolute Sicherheit; Anbieter wie 'grüüün' stellten trotz 10-jähriger Garantie die Belieferung kurzfristig ein.; bd24be597976801c89c2 (luecke): Die Unkenntnis über Tarifunterschiede ist ein quantifizierbares Marktrisiko: 49 % der Haushalte kennen den Unterschied zwischen Grundversorgung und Sondervertrag nicht.; c08b944bb13dd55b2193 (praezision): Erklärung, dass Ökostromtarif den Verbrauch Strom aus grünen Quellen zuordnet, aber nicht exakt liefert, ohne Quellenangabe; c5f8ad70e876aa5dc07d (praezision): Eine Preisgarantie schützt nicht vor plötzlicher Einstellung der Belieferung; der Anbieter 'grüüün' kündigte dies trotz 10-jähriger Garantie zum 31.10.2026 an (vzbv prüft Sammelklage).; e8fda8bf680cbcccf982 (luecke): Aussage, dass im Jahr 2026 viele Zähler digital sind; eba3aa50dc083b67f7ed (praezision): Garantien schützen nicht faktisch vor Preissprüngen, da Anbieter (z. B. ExtraEnergie) unzulässige Erhöhungen vornahmen, die gerichtlich gestoppt werden mussten.; f4d56a75ae2d0043e372 (praezision): Preisgarantie‑Definitionen (Voll‑ vs. Nettopreisgarantie) ohne klare Quellenangabe; f93c9b2ca81b485fbc4a (luecke): Die Relevanz der Aufklärung ist hoch, da laut vzbv-Gutachten 49 Prozent der Haushalte den Unterschied zwischen Grundversorgung und Sonderverträgen nicht kennen.

### `2026-10-30-gaspreiserhoehung-sonderkuendigungsrecht-raus-aus-dem` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 3d7a8571394455828972 (praezision): Die Aufforderung zur Klärung der Vertragsart ist für viele Leser eine Hürde, da laut Gutachten 49 Prozent der Haushalte den Unterschied zwischen Grundversorgung und Sondervertrag nicht kennen.; b1a7022065cbd04a0da2 (luecke): Die Grundversorgung ist gesetzlich geregelt. Jeder Haushalt bekommt dort Gas.; b773c4f38a8bff927592 (praezision): Eine Preisgarantie bietet keinen absoluten Schutz vor einseitiger Beendigung der Belieferung, wie aktuelle Verfahren gegen Anbieter zeigen, die trotz Garantie die Lieferung einstellen.; c633e5a55e66db2a6b8c (luecke): Es fehlt der Hinweis auf den Regulierungsrahmen für Beschwerden und Schlichtungsverfahren (Schlichtungsstelle Energie), falls der Versorger das Sonderkündigungsrecht verweigert.

### `2026-11-01-energieeffiziente-geraete-so-sinken-deine-fixkosten` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 1c16fbf05dbe78d0d01d (luecke): Die Modellrechnung nutzt 0,40 €/kWh als Basis; die als Beleg angeführte Seite der Bundesnetzagentur ist eine reine Themenübersicht ohne die erforderlichen Marktdaten oder Referenzpreise.; 44f5c5a9286b731dc6f3 (luecke): Seit 2021 gibt es eine neue Skala von A bis G; alte Bezeichnungen wie A+++ wurden abgeschafft.; 542cf25eca2a7b674283 (praezision): Die Darstellung als „Versicherung gegen steigende Energiepreise“ ist riskant, da selbst langjährige Preisgarantien durch Anbieter-Lieferstopps (Fall „grüüün“) hinfällig werden können.; 567db5c17f67e9e010a9 (luecke): Der Strompreis liegt bei 0,40 € pro kWh.; cf3382a7c7895a57c72f (luecke): Ein alter Kühlschrank verbraucht 350 kWh pro Jahr, ein neues Gerät der Klasse A 100 kWh pro Jahr.

### `2026-11-01-flugverspaetung-entschaedigung-so-holst-du-dein-geld-zurueck` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 13324b72be7ab565816f (luecke): Ab drei Stunden Verspannung am Endziel kann ein Anspruch auf Ausgleich bestehen; das ist ein Modellwert.; b447cbb719ea82e21b45 (luecke): Schlichtungsstelle Reise & Verkehr bzw. Schlichtungsstelle Luftverkehr beim Bundesamt für Justiz sind zuständig.

### `2026-11-05-waschmaschine-beladen-weniger-kosten-bei-jedem-waschgang` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 1b476b7809e89bce644c (luecke): In der Modellrechnung kostet eine volle Ladung rund 0,57 €, zwei halbe Ladungen kosten rund 0,85 bis 0,99 €.; 4284fd2d9c9005e7af8f (praezision): Behauptung, dass Überladung der Maschine zu schnellerem Verschleiß und teuren Reparaturen führt, wird ohne konkrete Daten oder Messgröße angegeben.; 84e247f17354e224c973 (praezision): Aussage, dass das richtige Beladen allein die Fixkosten senkt, ohne weitere Maßnahmen, ist ein pauschales Leistungsversprechen ohne Nennung von Mechanismen oder Grenzen.; a2a7dc69f10393af6531 (luecke): Die Modellrechnung (0,9 kWh/50 L bei vollem Waschgang, 0,6 kWh/35 L bei halbem Waschgang, Strompreis 0,40 €/kWh, Wasserpreis 0,005 €/L) und die daraus resultierende Jahresersparnis von 22 € fehlen einer fundierten Quelle.; cb794331f1cc0c715a55 (luecke): Die Aussage, dass bei 4 Waschgängen pro Woche ein durchschnittlicher Haushalt rund 5 € jährlich an Strom‑ und Wasserkosten spart, ist nicht mit einer Quelle belegt.; e6729081522126e972c2 (luecke): Angabe, dass ein optimal beladener Trommel (ca. 80 % Kapazität) bis zu 15 % weniger Wasser und Energie verbraucht, wird nicht durch eine Quelle belegt.

### `2026-11-10-kaffeemaschine-stromverbrauch-was-kostet-die-tasse-kaffee` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 6de961441bbd3c211982 (luecke): In einer Modellrechnung für ein älteres Gerät gehen wir von einer Standby‑Leistung von 5 Watt aus (Annahme: Gerät ist 24 Stunden am Netz).; fd3df8b187aeca1ce8fb (luecke): Kalk wirkt wie eine Isolierung auf den Heizelementen; die Maschine braucht bis zu 30 % mehr Energie.

### `2026-11-13-geschenkkarte-was-du-beim-kauf-und-aufladen-wissen-musst` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 04475d72b6e87813b890 (luecke): Keine Quelle für die genannte Aktivierungsgebühr von 4,95 € angegeben.; 3b5b2135f91cdcc02949 (luecke): Fehlende Belegangabe für die Aussage, dass eine Barauszahlung in der Regel nicht vorgesehen ist.; 3f246c74c41dc0111081 (luecke): Keine Quelle für die gesetzliche Verjährungsfrist von drei Jahren für Gutscheine angegeben.; 9ecc1b160748ea851a9c (luecke): Keine Quelle für die Behauptung, dass Gutscheininhaber im Insolvenzfall ganz hinten stehen, angegeben.; e479cdbd9c8e81a8f025 (luecke): Fehlende Belegangabe für die behauptete monatliche Servicegebühr bei Inaktivität.

### `2026-11-13-geschirrspueler-voll-so-sparst-du-wasser-und-strom` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: b24ebdeb8258bdf8a3b1 (luecke): ... spart in der Beispielrechnung bis zu 50 € pro Jahr.

### `2026-11-18-gas-anbieter-wechseln-strategien-gegen-hohe-heizkosten` (blockiert, Risikoklasse erhoeht)

- **F4-fachbefund** [faktenalter]: 132f115281c0b3eeec27 (luecke): Der Hinweis, man habe meist nur zwei Wochen Zeit für die Kündigung, fehlt eine Quellenangabe.

### `2026-11-20-mehrwegflaschen-pfand-so-optimierst-du-deine-fixkosten` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 9a66d85df090c6b968c5 (luecke): Mehrwegflaschen Pfand ist gebundenes Kapital in deinem Haushalt.; c3a3399922cefeb883e2 (luecke): Pfandsatz Kasten mit 12 Flaschen: 3,30 € (Modellrechnung) (0,15 € (Modellrechnung) pro Flasche + 1,50 € (Modellrechnung) Kasten).

### `2026-11-30-deine-naechtliche-grundlast-strom-so-erkennst-du-wo` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 037a2c049ee9a1c4185f (luecke): Keine Quelle für die Behauptung, dass digitale Zähler nach Eingabe einer kostenlosen PIN die aktuelle Leistung in Watt anzeigen.; c56b2870cfe21d2ebf12 (luecke): Keine Quelle für die Aussage, dass Messgeräte kostenlos bei Stadtwerken, Bibliotheken oder der Verbraucherzentrale ausgeliehen werden können.; d901918bc718dc8b8400 (praezision): Die Aussage, dass ein Blick auf den Zähler am Abend und Morgen ausreicht, ist zu pauschal, weil nicht alle Zählerarten sofortige Leistungswerte liefern.

### `2026-12-16-gaspreisgarantie-nutzen-so-sicherst-du-dir-stabile-tarife` (blockiert, Risikoklasse standard)

- **F4-fachbefund** [faktenalter]: 25d501487b22419f2535 (praezision): Eine Preisgarantie schützt nicht zwingend vor plötzlicher Einstellung der Belieferung; ein Anbieter beendete die Versorgung trotz 10-jähriger Garantieankündigung kurzfristig zum 31.10.2026.; db089bda4286a65b7bb9 (luecke): Der Ratgeber setzt die Kenntnis der Tarifunterschiede voraus, obwohl 49 % der Haushalte den Unterschied zwischen Grundversorgung und Sonderverträgen nicht kennen.

## Warnungen ohne Blockade (3 Artikel)

- `2026-08-26-tagesgeld-zinsen-2026-die-besten-zinssaetze-im-vergleich` – T1w-zeichenlaenge-optimum: Zeichenlänge unter-optimum (10919 Zeichen, Optimum 12.000–18.000)
- `2026-09-30-last-minute-urlaub-so-schnappst-du-dir-das-sommer-schnaepp` – T1w-zeichenlaenge-optimum: Zeichenlänge ueber-optimum (18295 Zeichen, Optimum 12.000–18.000)
- `2026-11-12-wie-viel-streaming-bandbreite-du-wirklich-brauchst-dein` – T1w-zeichenlaenge-optimum: Zeichenlänge unter-optimum (11425 Zeichen, Optimum 12.000–18.000)

## Entwürfe – was vor dem Livegang noch offen ist

| Artikel | Risikoklasse | Freigabe | Faktenstand | Nächste Prüfung |
|---|---|---|---|---|
| `2026-08-12-dein-haus-sicher-schuetzen-das-neue-vorsorge-update-2026` | hoch | ausstehend | 64 Tage seit letzter Prüfung (Intervall 45 Tage, YMYL) | unbekannt ⚠️ überfällig |
| `2026-08-17-privathaftpflicht-warum-sie-so-wichtig-ist-und-was-sie-kostet` | hoch | ausstehend | 64 Tage seit letzter Prüfung (Intervall 45 Tage, YMYL) | unbekannt ⚠️ überfällig |
| `2026-09-17-versicherung-update-was-sich-jetzt-fuer-dich-aendert` | hoch | ausstehend | 34 Tage seit letzter Prüfung (Intervall 30 Tage, saisonal) | unbekannt ⚠️ überfällig |
| `2026-09-21-ratenkredit-vergleich-zinsen-kosten-fallen` | hoch | ausstehend | 64 Tage seit letzter Prüfung (Intervall 45 Tage, YMYL) | unbekannt ⚠️ überfällig |
| `2026-09-21-tierkrankenversicherung-hund-katze-kosten` | hoch | ausstehend | 64 Tage seit letzter Prüfung (Intervall 45 Tage, YMYL) | unbekannt ⚠️ überfällig |
| `2026-09-21-unfallversicherung-vergleich-sinnvoll-kosten` | hoch | ausstehend | 64 Tage seit letzter Prüfung (Intervall 45 Tage, YMYL) | unbekannt ⚠️ überfällig |
| `2026-09-21-zahnzusatzversicherung-kosten-leistungen-vergleich` | hoch | ausstehend | 64 Tage seit letzter Prüfung (Intervall 45 Tage, YMYL) | unbekannt ⚠️ überfällig |
| `2026-09-23-5-einfache-frugalismus-tricks-fuer-den-alltag` | standard | nicht erforderlich | frisch geprüft vor 8 Tagen (Intervall 45 Tage) | 2027-02-08 |
| `2026-09-29-konto-karten-update-was-sich-jetzt-fuer-dich-aendert` | standard | nicht erforderlich | frisch geprüft vor 6 Tagen (Intervall 45 Tage) | 2027-02-10 |
| `2026-10-05-die-50-30-20-regel-einfach-erklaert` | standard | nicht erforderlich | frisch geprüft vor 89 Tagen (Intervall 90 Tage) | 2027-01-03 |
| `2026-10-06-markt-update-was-sich-jetzt-fuer-dich-aendert` | standard | nicht erforderlich | frisch geprüft vor 86 Tagen (Intervall 90 Tage) | 2027-01-06 |
| `2026-10-07-notgroschen-aufbauen-wie-viel-reicht-wirklich` | standard | nicht erforderlich | frisch geprüft vor 1 Tagen (Intervall 45 Tage) | 2027-02-15 |
| `2026-10-08-energie-update-was-sich-jetzt-fuer-dich-aendert` | standard | nicht erforderlich | frisch geprüft vor 6 Tagen (Intervall 45 Tage) | 2027-02-10 |
| `2026-10-09-7-gewohnheiten-fuer-finanzielle-freiheit` | standard | nicht erforderlich | frisch geprüft vor 34 Tagen (Intervall 45 Tage) | 2027-01-13 |
| `2026-10-12-stromfresser-im-haushalt-entlarven` | standard | nicht erforderlich | frisch geprüft vor 34 Tagen (Intervall 45 Tage) | 2027-01-13 |
| `2026-10-14-heizperiode-vorbereiten-im-spaetsommer` | standard | nicht erforderlich | frisch geprüft vor 26 Tagen (Intervall 30 Tage) | 2027-01-06 |
| `2026-10-15-saison-update-was-sich-jetzt-fuer-dich-aendert` | hoch | ausstehend | 45 Tage seit letzter Prüfung (Intervall 30 Tage, saisonal) | unbekannt ⚠️ überfällig |
| `2026-10-16-dns-server-aendern-fuer-schnelleres-internet` | standard | nicht erforderlich | frisch geprüft vor 74 Tagen (Intervall 90 Tage) | 2027-01-18 |
| `2026-10-19-urlaubskasse-clever-aufbessern` | standard | nicht erforderlich | frisch geprüft vor 25 Tagen (Intervall 30 Tage) | 2027-01-07 |
| `2026-10-21-mietwagen-fallen-im-urlaub-vermeiden` | standard | nicht erforderlich | frisch geprüft vor 14 Tagen (Intervall 30 Tage) | 2027-01-18 |
| `2026-10-23-stromanbieter-wechseln-und-bis-zu-300-euro-sparen` | standard | nicht erforderlich | frisch geprüft vor 22 Tagen (Intervall 45 Tage) | 2027-01-25 |
| `2026-10-26-gastarife-vergleichen-vor-dem-herbst` | standard | nicht erforderlich | frisch geprüft vor 4 Tagen (Intervall 30 Tage) | 2027-01-28 |
| `2026-10-28-dsl-und-internet-flat-guenstig-sichern` | standard | nicht erforderlich | frisch geprüft vor 16 Tagen (Intervall 45 Tage) | 2027-01-31 |
| `2026-10-30-kostenloses-girokonto-ohne-gebuehren-finden` | erhoeht | nicht erforderlich | frisch geprüft vor 14 Tagen (Intervall 45 Tage) | 2027-02-02 |
| `2026-11-02-last-minute-urlaubsangebote-sichern` | standard | nicht erforderlich | frisch geprüft vor 1 Tagen (Intervall 30 Tage) | 2027-01-31 |
| `2026-11-04-guenstigen-mietwagen-fuer-den-urlaub-buchen` | standard | nicht erforderlich | frisch geprüft vor 27 Tagen (Intervall 30 Tage) | 2027-01-05 |
| `2026-11-06-guenstige-fluege-fuer-den-spaetsommer-finden` | standard | nicht erforderlich | frisch geprüft vor 27 Tagen (Intervall 30 Tage) | 2027-01-05 |
| `2026-11-09-handytarife-vergleichen-so-findest-du-den-guenstigsten-tarif` | erhoeht | nicht erforderlich | frisch geprüft vor 6 Tagen (Intervall 45 Tage) | 2027-02-10 |
| `2026-11-11-kreditkarte-ohne-jahresgebuehr-die-besten-kostenlosen-karten` | erhoeht | nicht erforderlich | frisch geprüft vor 5 Tagen (Intervall 45 Tage) | 2027-02-11 |
| `2026-11-13-heizoel-preise-2026-so-findest-du-den-optimalen-kaufzeitpu` | erhoeht | nicht erforderlich | frisch geprüft vor 0 Tagen (Intervall 30 Tage) | 2027-02-01 |
| `2026-11-13-tagesgeld-und-zinsen-so-parkst-du-dein-geld-sicher` | erhoeht | nicht erforderlich | frisch geprüft vor 3 Tagen (Intervall 45 Tage) | 2027-02-13 |
| `2026-11-16-die-50-30-20-regel-bringt-ordnung-wohin-mit-dem-gehalt` | standard | nicht erforderlich | frisch geprüft vor 14 Tagen (Intervall 45 Tage) | 2027-02-02 |
| `2026-11-16-e-auto-laden-so-senkst-du-deine-stromkosten` | erhoeht | nicht erforderlich | frisch geprüft vor 1 Tagen (Intervall 45 Tage) | 2027-02-15 |
| `2026-11-16-stabile-gaskosten-lohnt-sich-eine-preisgarantie-fuer-dich` | standard | nicht erforderlich | frisch geprüft vor 12 Tagen (Intervall 45 Tage) | 2027-02-04 |
| `2026-11-18-strom-sparen-im-haushalt-20-tipps-fuer-die-naechste-rechnung` | standard | nicht erforderlich | frisch geprüft vor 44 Tagen (Intervall 45 Tage) | 2027-01-03 |
| `2026-11-20-standby-kosten-senken-die-fiesesten-stromfresser-im-check` | standard | nicht erforderlich | frisch geprüft vor 14 Tagen (Intervall 45 Tage) | 2027-02-02 |
| `2026-11-20-waermepumpe-vs-gasheizung-was-lohnt-sich-2026` | standard | nicht erforderlich | frisch geprüft vor 8 Tagen (Intervall 30 Tage) | 2027-01-24 |
| `2026-11-22-strompreis-2026-herbst-check-fuer-deine-stromkosten` | standard | nicht erforderlich | frisch geprüft vor 26 Tagen (Intervall 30 Tage) | 2027-01-06 |
| `2026-11-22-wertvolle-gebrauchte-moebel-finden-so-pruefst-du-qualitaet` | standard | nicht erforderlich | frisch geprüft vor 46 Tagen (Intervall 90 Tage) | 2027-02-15 |
| `2026-11-23-photovoltaik-lohnt-sich-eine-solaranlage-2026` | standard | nicht erforderlich | frisch geprüft vor 40 Tagen (Intervall 45 Tage) | 2027-01-07 |
| `2026-11-25-balkonkraftwerk-der-einfache-einstieg-in-die-solarenergie` | standard | nicht erforderlich | frisch geprüft vor 38 Tagen (Intervall 45 Tage) | 2027-01-09 |
| `2026-11-25-dsl-wechseln-ohne-ausfall-so-sparst-du-beim-internet` | standard | nicht erforderlich | frisch geprüft vor 12 Tagen (Intervall 45 Tage) | 2027-02-04 |
| `2026-11-25-internet-tuning-kostenlos-dns-server-fuer-mehr-speed` | standard | nicht erforderlich | frisch geprüft vor 12 Tagen (Intervall 90 Tage) | 2027-03-21 |
| `2026-11-27-festgeld-vs-tagesgeld-wo-gibt-es-die-besten-zinsen` | erhoeht | nicht erforderlich | frisch geprüft vor 36 Tagen (Intervall 45 Tage) | 2027-01-11 |
| `2026-11-27-finanzielles-sicherheitsnetz-so-schuetzt-du-dein-erspartes` | standard | nicht erforderlich | frisch geprüft vor 12 Tagen (Intervall 45 Tage) | 2027-02-04 |
| `2026-11-27-notgroschen-anlegen-wo-dein-geld-sicher-parkt-zinsen` | erhoeht | nicht erforderlich | frisch geprüft vor 1 Tagen (Intervall 45 Tage) | 2027-02-15 |
| `2026-11-30-kabel-internet-vs-dsl-was-ist-2026-die-bessere-wahl` | standard | nicht erforderlich | frisch geprüft vor 33 Tagen (Intervall 45 Tage) | 2027-01-14 |
| `2026-11-30-notgroschen-hoehe-wie-viel-puffer-braucht-dein-haushalt` | standard | nicht erforderlich | frisch geprüft vor 1 Tagen (Intervall 45 Tage) | 2027-02-15 |
| `2026-11-30-urlaub-trotz-kleinem-budget-clevere-tricks-fuer-die-reise` | standard | nicht erforderlich | frisch geprüft vor 14 Tagen (Intervall 30 Tage) | 2027-01-18 |
| `2026-12-02-gas-preisgarantie-lohnt-sich-der-schutz-fuer-2026-jetzt` | standard | nicht erforderlich | frisch geprüft vor 14 Tagen (Intervall 30 Tage) | 2027-01-18 |
| `2026-12-02-notgroschen-anlegen-so-parkst-du-dein-geld-2026-klug` | erhoeht | nicht erforderlich | frisch geprüft vor 1 Tagen (Intervall 45 Tage) | 2027-02-15 |
| `2026-12-04-glasfaserausbau-wann-lohnt-sich-der-anschluss` | standard | nicht erforderlich | frisch geprüft vor 29 Tagen (Intervall 90 Tage) | 2027-03-04 |
| `2026-12-04-heizoel-kaufen-wann-ist-der-beste-zeitpunkt` | standard | nicht erforderlich | frisch geprüft vor 29 Tagen (Intervall 30 Tage) | 2027-01-03 |
| `2026-12-04-notgroschen-anlegen-wo-dein-geld-2026-sicher-parkt` | erhoeht | nicht erforderlich | frisch geprüft vor 14 Tagen (Intervall 45 Tage) | 2027-02-02 |
| `2026-12-07-handytarif-vergleichen-2026-so-sparst-du-bei-allnet-flats` | standard | nicht erforderlich | frisch geprüft vor 14 Tagen (Intervall 45 Tage) | 2027-02-02 |
| `2026-12-07-notgroschen-hoehe-wie-viel-puffer-brauchst-du-wirklich` | standard | nicht erforderlich | frisch geprüft vor 14 Tagen (Intervall 45 Tage) | 2027-02-02 |
| `2026-12-07-stromtarif-fuer-waermepumpe-so-sparst-du-beim-heizen` | erhoeht | nicht erforderlich | frisch geprüft vor 25 Tagen (Intervall 30 Tage) | 2027-01-07 |
| `2026-12-09-heizung-wartung-gaskosten-im-spaetsommer-clever-senken` | standard | nicht erforderlich | frisch geprüft vor 12 Tagen (Intervall 30 Tage) | 2027-01-20 |
| `2026-12-09-zweite-welle-gaspreis-anpassung-jetzt-sichern` | erhoeht | nicht erforderlich | frisch geprüft vor 24 Tagen (Intervall 30 Tage) | 2027-01-08 |
| `2026-12-11-dsl-wechselbonus-mitnehmen-so-klappt-der-anbieterwechsel` | standard | nicht erforderlich | frisch geprüft vor 21 Tagen (Intervall 90 Tage) | 2027-03-12 |
| `2026-12-14-depot-eroeffnen-worauf-anfaenger-2026-achten-sollten` | erhoeht | nicht erforderlich | frisch geprüft vor 17 Tagen (Intervall 45 Tage) | 2027-01-30 |
| `2026-12-16-bueroausstattung-diese-kosten-kannst-du-von-der-steuer-absetzen` | erhoeht | nicht erforderlich | frisch geprüft vor 16 Tagen (Intervall 45 Tage) | 2027-01-31 |
| `2026-12-16-etf-sparplan-fuer-einsteiger-so-startest-du-monatlich` | erhoeht | nicht erforderlich | frisch geprüft vor 17 Tagen (Intervall 90 Tage) | 2027-03-16 |
| `2026-12-18-finanzielle-freiheit` | erhoeht | nicht erforderlich | frisch geprüft vor 0 Tagen (Intervall 45 Tage) | 2027-02-16 |
| `2026-12-18-mietwagen-mit-elektroauto-so-klappt-die-fahrt-in-den-urlaub` | standard | nicht erforderlich | frisch geprüft vor 15 Tagen (Intervall 30 Tage) | 2027-01-17 |
| `2026-12-18-reisekasse-fuellen-mehr-geld-fuer-deinen-naechsten-urlaub` | standard | nicht erforderlich | frisch geprüft vor 1 Tagen (Intervall 30 Tage) | 2027-01-31 |
| `2026-12-21-campingurlaub-2026-so-haeltst-du-die-kosten-im-rahmen` | standard | nicht erforderlich | frisch geprüft vor 10 Tagen (Intervall 30 Tage) | 2027-01-22 |
| `2026-12-23-strom-sparen-im-sommer-10-tipps-fuer-heisse-monate` | standard | nicht erforderlich | frisch geprüft vor 10 Tagen (Intervall 30 Tage) | 2027-01-22 |
| `2026-12-25-smart-home-diese-geraete-sparen-wirklich-strom` | standard | nicht erforderlich | frisch geprüft vor 6 Tagen (Intervall 45 Tage) | 2027-02-10 |
| `2026-12-25-tagesgeld-co-clever-nutzen-wohin-mit-dem-notgroschen` | erhoeht | nicht erforderlich | frisch geprüft vor 8 Tagen (Intervall 45 Tage) | 2027-02-08 |
| `2026-12-28-handyvertrag-kuendigen-so-kommst-du-aus-der-vertragsverlaengerung` | erhoeht | nicht erforderlich | frisch geprüft vor 4 Tagen (Intervall 45 Tage) | 2027-02-12 |
| `2026-12-28-heizung-fit-fuer-den-winter-sparen-beginnt-im-spaetsommer` | standard | nicht erforderlich | frisch geprüft vor 5 Tagen (Intervall 30 Tage) | 2027-01-27 |
| `2026-12-30-billig-fliegen-im-winter-10-geheimtipps` | standard | nicht erforderlich | frisch geprüft vor 3 Tagen (Intervall 30 Tage) | 2027-01-29 |
| `2026-12-30-so-gross-sollte-dein-notgroschen-wirklich-sein` | standard | nicht erforderlich | frisch geprüft vor 3 Tagen (Intervall 45 Tage) | 2027-02-13 |
| `2027-01-01-dsl-tarife-im-vergleich-welcher-ist-der-beste` | standard | nicht erforderlich | frisch geprüft vor 1 Tagen (Intervall 45 Tage) | 2027-02-15 |
| `2027-01-02-essensplan-woche-weniger-spontankaeufe-mehr-geld` | standard | nicht erforderlich | frisch geprüft vor 3 Tagen (Intervall 45 Tage) | 2027-02-13 |
| `2027-01-02-homeoffice-zu-zweit-reicht-deine-leitung-wirklich-aus` | standard | nicht erforderlich | frisch geprüft vor 9 Tagen (Intervall 90 Tage) | 2027-03-24 |
| `2027-01-02-kleiderkreislauf-im-freundeskreis-so-klappt-dein-tausch` | standard | nicht erforderlich | Erstrecherche – noch nie faktengeprüft | unbekannt (Erstrecherche ausstehend) ⚠️ überfällig |
| `2027-01-02-kreditkarte-ohne-fremdwaehrungsgebuehr-2026` | erhoeht | nicht erforderlich | frisch geprüft vor 9 Tagen (Intervall 45 Tage) | 2027-02-07 |
| `2027-01-02-lebensmittel-retten-clever-planen-statt-teuer-wegwerfen` | standard | nicht erforderlich | frisch geprüft vor 11 Tagen (Intervall 45 Tage) | 2027-02-05 |
| `2027-01-02-strom-sparen-sommer-10-smarte-tipps-fuer-heisse-tage` | standard | nicht erforderlich | frisch geprüft vor 9 Tagen (Intervall 30 Tage) | 2027-01-23 |
| `2027-01-02-stromspar-apps-so-findest-du-stromfresser-im-haushalt` | standard | nicht erforderlich | frisch geprüft vor 9 Tagen (Intervall 45 Tage) | 2027-02-07 |
| `2027-01-02-vorrat-planen-leicht-gemacht-so-sparst-du-beim` | standard | nicht erforderlich | frisch geprüft vor 46 Tagen (Intervall 90 Tage) | 2027-02-15 |
| `2027-01-02-waeschetrockner-kosten-im-vergleich` | standard | nicht erforderlich | frisch geprüft vor 9 Tagen (Intervall 45 Tage) | 2027-02-07 |
| `2027-01-02-wasserkosten-senken-die-groessten-lecks-im-alltag-finden` | standard | nicht erforderlich | frisch geprüft vor 9 Tagen (Intervall 45 Tage) | 2027-02-07 |
| `2027-01-02-wlan-repeater-vs-powerline` | standard | nicht erforderlich | Erstrecherche – noch nie faktengeprüft | unbekannt (Erstrecherche ausstehend) ⚠️ überfällig |
| `2027-01-02-wlan-verbessern-verstaerker-oder-mesh-was-passt` | standard | nicht erforderlich | frisch geprüft vor 9 Tagen (Intervall 90 Tage) | 2027-03-24 |

## Ausnahmen (Falsch-Alarm-Protokoll)

Keine aktiven Ausnahmen – alle Checks wirken unverändert.

---
_Exit-Code-Vertrag: 0 = freigabe-reif · 1 = blockierende Funde im Scope · 2 = Werkzeugfehler (fail-closed). Ein nicht führbarer Beweis ist niemals „bestanden“._
