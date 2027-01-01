# F4-Entscheidungsvorlage — offene Live-Befunde (Vorschlag)

**Status: VORSCHLAG – nichts entschieden.** Die Artikel bleiben in der
Scorecard blockiert, bis der Herausgeber die heutigen Fassungen bestätigt.
Dieses Dokument schreibt nichts in den Ledger und erzeugt keine Entscheidung.

**Bezugsstand: 2027-01-01** – der Stand der Befundakte (`erzeugt` aus `data/faktenfrische_befunde_state.json`), nicht die Wanduhr. So ist die Vorlage reproduzierbar und `--check` uhrfest.

**Keine Prüfsummen im Dokument.** Maßgeblich ist, welche Befunde offen sind und ob die beanstandeten Werte heute noch im Text stehen; die Fassungsbindung führt der Ledger (`geprueft_fassung`). So altert die Vorlage nicht an fremden Commits.

**243 offene Live-Befunde auf 64 Artikeln.** Für **99** gibt es frühere Entscheidungen zu diesem Befund;
die heutige Fassung ist erneut zu prüfen – ein Rückfall ist möglich. **144** Befunde haben keine frühere aktive Entscheidung.

Erzeugt von `scripts/f4_entscheidungsvorlage.py` aus `data/faktenfrische_befunde_state.json`,
`data/faktenfrische_entscheidungen.yaml`, dem Scorecard-Siegel und den heutigen Artikeln.
Regel: F4 ist per SSOT **menschlich** – die Maschine schließt hier nichts.

## Neu ohne frühere Entscheidung

- `0180df5f2977b207c54e` · `2026-08-10-sicher-heizen-so-schuetzt-dich-eine-preisgarantie-gas` · Acht Wochen vor Garantieende können dafür ein guter Zeitpunkt sein; das ist ein Modellwert.
- `1eeb2f6dbfdc8f8aa26f` · `2026-08-10-sicher-heizen-so-schuetzt-dich-eine-preisgarantie-gas` · Bei einer Preisänderung gelten die Fristen aus dem Schreiben.
- `5124203f8ec7ccb9f7a6` · `2026-08-10-sicher-heizen-so-schuetzt-dich-eine-preisgarantie-gas` · Die Verbraucherzentrale empfiehlt, beim Tarifvergleich einen Bonus nicht einzurechnen.
- `df58ab03c5b788079ee4` · `2026-08-10-sicher-heizen-so-schuetzt-dich-eine-preisgarantie-gas` · Ein hoher Rabatt am Anfang sagt wenig über die Kosten danach aus.
- `ff5bdce0a2c63bc2bc59` · `2026-08-10-sicher-heizen-so-schuetzt-dich-eine-preisgarantie-gas` · Die Verbraucherzentrale ordnet ein, dass Preisgarantien die Beschaffungskosten erfassen; viele Garantien nehmen Netzentgelte, Steuern, Abgaben oder Umlagen aus.
- `5510ff45348f8ed3626e` · `2026-08-12-preisgarantie-gas-so-sicherst-du-dir-guenstige-tarife-fuer-2026` · Der Artikel behauptet, es gebe eine Gaspreisgarantie 2026.
- `b0216d07aca92fc9f048` · `2026-08-12-preisgarantie-gas-so-sicherst-du-dir-guenstige-tarife-fuer-2026` · Empfehlungen der Verbraucherzentrale werden genannt, jedoch fehlt ein passender Beleg.
- `ee51e2741c0f51da9534` · `2026-08-14-gasrechnung-senken-fehler-im-spaetsommer-vermeiden` · Der Oktober ist dafür ein guter Monat.
- `663ba4fc43042b66ff99` · `2026-08-14-sparen-im-herbst-die-besten-spartipps-fuer-die-goldene-jahreszeit` · Saisonales Gemüse ist in der Haupterntezeit oft ca. 40 % – 60 % günstiger als außerhalb der Saison; das ist ein Rechenbeispiel.
- `82055525fc0132246299` · `2026-08-14-sparen-im-herbst-die-besten-spartipps-fuer-die-goldene-jahreszeit` · Entlüften – 5 min pro Heizkörper, spart bis zu 5 % des Verbrauchs; das ist ein Modellwert.
- `9f6952efebf7d8c6ab2e` · `2026-08-14-sparen-im-herbst-die-besten-spartipps-fuer-die-goldene-jahreszeit` · Nur bei Ablauf am 31. Dezember und einem Monat Kündigungsfrist ist der 30. November der reguläre Stichtag.
- `ab9c935f979b868d8841` · `2026-08-14-sparen-im-herbst-die-besten-spartipps-fuer-die-goldene-jahreszeit` · Bei angenommenen 2.000 € verbrauchsabhängigen Heizkosten im Jahr entsprechen 8 % weniger Verbrauch 160 €.
- `06c02adb918539c238ae` · `2026-08-18-wohngebaeudeversicherung-vergleich-worauf-du-achten-musst` · Es fehlt der Hinweis auf den Regulierungsrahmen zur im Koalitionsvertrag angekündigten Weiterentwicklung der Elementarschadenversicherung, was für die langfristige Planung relevant ist.
- `346b5e90d411e723678c` · `2026-08-18-wohngebaeudeversicherung-vergleich-worauf-du-achten-musst` · Es fehlt die Einordnung der Marktsituation: Rund acht Millionen Wohngebäude in Deutschland sind aktuell nicht gegen Hochwasser oder Starkregen versichert.
- `3c00a2866c1ae39221a6` · `2026-08-18-wohngebaeudeversicherung-vergleich-worauf-du-achten-musst` · Es fehlt die Einordnung der Marktlage: Rund acht Millionen Wohngebäude in Deutschland verfügen aktuell über keinen Schutz gegen Elementarschäden wie Hochwasser oder Starkregen.
- `57081ee4e7dd07aeb8ad` · `2026-08-18-wohngebaeudeversicherung-vergleich-worauf-du-achten-musst` · Der Artikel nennt keine Marktdaten zur Verbreitung des Schutzes. Laut VZBV sind rund acht Millionen Wohngebäude in Deutschland nicht gegen Naturgefahren wie Hochwasser und Starkregen versichert.
- `91c4c4469ebbe25123e2` · `2026-08-18-wohngebaeudeversicherung-vergleich-worauf-du-achten-musst` · Der Artikel nennt keine Marktdaten zur Versicherungslücke; laut VZBV sind rund acht Millionen Wohngebäude in Deutschland nicht gegen Naturgefahren wie Hochwasser und Starkregen versichert.
- `a4bf64b9c8e925f6b4a1` · `2026-08-18-wohngebaeudeversicherung-vergleich-worauf-du-achten-musst` · Der Artikel nennt keine Marktdaten zur Verbreitung des Schutzes; laut vzbv sind rund acht Millionen Wohngebäude in Deutschland nicht gegen Elementarschäden wie Hochwasser und Starkregen versichert.
- `b0c9d35baec72cee98cf` · `2026-08-18-wohngebaeudeversicherung-vergleich-worauf-du-achten-musst` · Der relevante Regulierungsrahmen fehlt; der vzbv fordert aktuell eine gesetzliche Weiterentwicklung (Pflichtversicherung), um das wachsende finanzielle Risiko durch die Klimakrise abzufedern.
- `c05585d8490a00ed6a2d` · `2026-08-18-wohngebaeudeversicherung-vergleich-worauf-du-achten-musst` · Der Artikel versäumt es, die Klimakrise als Ursache für das steigende Risiko zu benennen; laut vzbv nimmt Extremwetter zu, was den Elementarschutz zur finanziellen Notwendigkeit macht.
- `cbe3541943b9f672a035` · `2026-08-18-wohngebaeudeversicherung-vergleich-worauf-du-achten-musst` · Der relevante Regulierungsrahmen fehlt: Der vzbv fordert von der Bundesregierung eine Weiterentwicklung der im Koalitionsvertrag angekündigten Elementarschadenversicherung.
- `de2155e8bea3393a4885` · `2026-08-18-wohngebaeudeversicherung-vergleich-worauf-du-achten-musst` · Es fehlt der Hinweis auf den aktuellen Regulierungsrahmen; der VZBV verweist auf die im Koalitionsvertrag angekündigte Weiterentwicklung der Elementarschadenversicherung.
- `e123244a63264d09c1c0` · `2026-08-18-wohngebaeudeversicherung-vergleich-worauf-du-achten-musst` · Der Artikel nennt keine Marktdaten zur Verbreitung des Elementarschutzes; laut VZBV sind aktuell rund acht Millionen Wohngebäude in Deutschland nicht gegen Naturgefahren versichert.
- `344ecc2b8deb12f5eca6` · `2026-08-19-energiediebe-stoppen-so-kannst-du-stromfresser-finden` · Unpräzise Aussage zum Kompressor‑Stromstoß ohne Daten
- `3fb91ad1e24531f1b5d1` · `2026-08-21-haushaltsbuch-fuehren-app-excel-oder-papier` · Der für App-Anbieter relevante Regulierungsrahmen (Zulassungspflicht für Kontoinformationsdienste) wird erwähnt, aber nicht durch die BaFin-Quelle belegt.
- `cd40b4a0eea8a19acc9d` · `2026-08-21-haushaltsbuch-fuehren-app-excel-oder-papier` · Die Angabe, dass Lebenshaltungskosten oft über 50 % des Nettoeinkommens liegen, ist ein unbelegtes Marktdatum.
- `05e3dbf0f37f5fb46154` · `2026-08-21-mietwagen-buchen-ohne-kaution-fallen-urlaub` · Die Verbraucherzentrale rät zu einem Schutz ohne Selbstbeteiligung.
- `d7d9a3388c4986ef49b9` · `2026-08-21-mietwagen-buchen-ohne-kaution-fallen-urlaub` · Versichert ist nur, wer im Mietvertrag als Fahrer steht.
- `499a8e4150ec9068361e` · `2026-08-24-preisgarantie-gas-so-schuetzt-du-dich-vor-preisspruengen` · Die Aussage, dass eine Preisgarantie ausschließlich die im Vertrag genannten Preisteile schützt, wird nicht durch die angegebenen Quellen belegt.
- `7eec4b8800b6124c8bb9` · `2026-08-24-preisgarantie-gas-so-schuetzt-du-dich-vor-preisspruengen` · Der Anteil von bis zu 70 % des Gaspreises durch Netzentgelte, Steuern und Abgaben wird angegeben, jedoch fehlt in den aktuellen Quellen die entsprechende Angabe.
- `859d1f67986bdc50a14e` · `2026-08-24-preisgarantie-gas-so-schuetzt-du-dich-vor-preisspruengen` · Für die Grundversorgung wird eine sechs‑Wochen‑Frist vor Preisänderungen gefordert – die genannte Frist ist in den verfügbaren Quellen nicht nachweisbar.
- `98d628db587d892c4b1b` · `2026-08-24-preisgarantie-gas-so-schuetzt-du-dich-vor-preisspruengen` · Keine Quelle belegt, dass für die Grundversorgung strengere Regeln nach § 5 StromGVV/GasGVV gelten.
- `ae5c1cc959922995cf1b` · `2026-08-24-preisgarantie-gas-so-schuetzt-du-dich-vor-preisspruengen` · Keine Quelle belegt, dass beim Lieferantenwechsel der technische Anschluss unverändert bleibt und bei Verzögerung Grund‑ oder Ersatzversorgung greift.
- `532c106715d8b48988db` · `2026-09-02-september-roadtrip-clevere-wege-zum-mietwagen-schnaeppchen` · Keine Quelle für die Faustregel, dass eine Buchung 3‑4 Monate im Voraus die Hälfte des Schalterpreises spart
- `ce6cf97fbf75b663a7b7` · `2026-09-02-september-roadtrip-clevere-wege-zum-mietwagen-schnaeppchen` · Keine Quelle für die behauptete Preisreduktion von 40‑50 % im September gegenüber August
- `0443661e8d7a5606c3fb` · `2026-09-03-kreditkarte-vergleichen-kostenlos-sicher-bezahlen` · Die Haftungsgrenze von 50 Euro ist kein frei gewählter Modellwert, sondern die gesetzliche Obergrenze für Verbraucher bei nicht autorisierten Zahlungen vor der Sperranzeige gemäß Zahlungsdiensterecht.
- `1eb52ad82f673c85eda9` · `2026-09-03-kreditkarte-vergleichen-kostenlos-sicher-bezahlen` · Für die Angabe des üblichen Kreditrahmens (500 bis 5.000 €) fehlt ein Beleg durch Marktdaten oder eine Referenz auf Verbraucherschutz-Standards, da dies als Marktfaktum positioniert wird.
- `37e0b592433e2bbbd9c7` · `2026-09-04-finanzielle-freiheit-erreichen-denke-dich-reich` · Die Angabe einer TER von 0,15 % für einen MSCI ACWI ist ein konkreter Marktwert, der weder durch die Fundstellen belegt noch als rein fiktive Modellannahme ausreichend isoliert ist.
- `8b7142bcd60f15b3e6ce` · `2026-09-04-finanzielle-freiheit-erreichen-denke-dich-reich` · Die genannten Inflationsdaten für Oktober 2026 (2,8 % Gesamt, 14,9 % Energie) werden durch die allgemeine Übersichtsseite nicht gestützt; zudem liegt das im Beleg genannte Abrufdatum (August 2026) vor dem Berichtszeitraum (Oktober 2026).
- `a755f8339b5f0d339cba` · `2026-09-04-finanzielle-freiheit-erreichen-denke-dich-reich` · Für den Referenzwert zur Risikoreduktion nach 15 Jahren fehlt die Nennung eines Absenders oder einer statistischen Basis (z. B. historisches Renditedreieck).
- `27ba1df3c2fc5e700d86` · `2026-09-07-frugalismus-tipps-mehr-freiheit-durch-bewussten-konsum` · Die Preissteigerung bei Nahrungsmitteln (+0,4 %) für Oktober 2026 wird von der verlinkten Übersichtsseite nicht ausgewiesen; eine allgemeine Themen-Übersicht belegt keine konkreten Prozentwerte.
- `de65803a98a29f6d85bc` · `2026-09-07-frugalismus-tipps-mehr-freiheit-durch-bewussten-konsum` · Der Anstieg der Energiepreise um 14,9 % für Oktober 2026 ist in der verlinkten Übersicht nicht enthalten; zudem liegt das Abrufdatum der Quelle (August 2026) vor dem behaupteten Datenstand.
- `653abcc37c989926d117` · `2026-09-07-frugalismus-tipps-so-vermeidest-du-teure-alltagsfehler` · Realistisches Potenzial: Schon kleine Anpassungen sparen oft 1.200 bis 3.700 € pro Jahr als Beispielwert.
- `9b34ec7151fd56fed6e7` · `2026-09-07-heizkosten-senken-mit-diesen-strategien-sparst-du-sofort` · Die Verbraucherzentrale nennt rund 6 % weniger Heizenergie pro Grad als Faustwert im Modellfall; das ist ein Modellwert.
- `b2910b8e827e89209eec` · `2026-09-07-heizkosten-senken-mit-diesen-strategien-sparst-du-sofort` · Der Verbraucherservice Energie der Bundesnetzagentur nimmt Anfragen und Beschwerden entgegen.
- `e99defc40b999db32d7e` · `2026-09-07-heizkosten-senken-mit-diesen-strategien-sparst-du-sofort` · Ein Abschlag von 130 € macht den Tarif nicht günstiger; das ist ein Modellwert.
- `0e4522466b6a0b102d0b` · `2026-09-11-5-einfache-frugalismus-tricks-fuer-den-alltag` · Preissteigerung bei Nahrungsmitteln von +0,4 % im Oktober 2026 wird angegeben, ohne Nachweis.
- `96e87ecf842514cd0269` · `2026-09-11-guenstig-durch-den-winter-heizungs-check-im-spaetsommer` · Bei 18.000 kWh im Jahr macht schon ein Cent Preisunterschied rund 180 € im Jahr aus; das ist ein Modellwert.
- `e6e6a44d490c2049d063` · `2026-09-11-standby-kosten-reduzieren-so-entlarvst-du-stromfresser` · Keine Angabe zum regulatorischen Rahmen für Stromversorgung und Grundversorgung
- `7da9383cbc6a45e1a3ac` · `2026-09-20-finanzieller-puffer-wie-viel-notgroschen-ist-genug` · Der Modellwert für Lebensmittel (320 €) wird nicht mit der aktuellen Preissteigerung von +0,4 % abgeglichen, um die Validität der Kalkulationsbasis zu stützen.
- `da7852bcca291061c39b` · `2026-09-20-finanzieller-puffer-wie-viel-notgroschen-ist-genug` · Die Modellrechnung für Fixkosten berücksichtigt nicht die spezifische Teuerung bei Energie (+12,7 %), was bei der Kalkulation von Strom und Gas zu einer Unterdeckung führen kann.
- `3e614db9d9c92d351e18` · `2026-09-20-gasrechnung-senken-so-bereitest-du-dich-im-spaetsommer-vor` · „Der Tarif kann völlig richtig sein. Trotzdem kommt eine Nachzahlung, wenn die Abschläge zu niedrig waren.“ – keine quantitative Untermauerung.
- `589f576ccdaaca917b06` · `2026-09-20-gasrechnung-senken-so-bereitest-du-dich-im-spaetsommer-vor` · „Bei einer Zentralheizung im Mehrfamilienhaus läuft der Gasvertrag häufig über den Vermieter oder die Eigentümer.“ – ungenaue Angabe ohne Daten oder Quellen.
- `722a160a215d8ee2b8e7` · `2026-09-20-gasrechnung-senken-so-bereitest-du-dich-im-spaetsommer-vor` · „Eine Abschlagssenkung spart nichts; sie kann eine Nachzahlung vergrößern.“ – pauschale Aussage ohne Nachweis.
- `a6dca04512f9a10fc936` · `2026-09-20-gasrechnung-senken-so-bereitest-du-dich-im-spaetsommer-vor` · Bei 18.000 kWh sind 1 Cent pro kWh bereits 180 € im Jahr; das ist ein Beispielwert.
- `264c091aac928b06ed23` · `2026-09-20-gasrechnung-senken-spaetsommer-check-spart-hunderte-euro` · Bei zentraler Heizung tritt die Heizkostenabrechnung an die Stelle eines eigenen Gasvertrags; den Anbieter kannst du dann häufig nicht selbst wechseln, wobei dies nicht immer belegt ist.
- `5a25ddcd4aa09d063d92` · `2026-09-20-gasrechnung-senken-spaetsommer-check-spart-hunderte-euro` · Ein Tarifabstand von 300 € ist dringlicher als eine Thermostateinstellung für fünf Euro; das ist ein Modellwert.
- `63f8afa26e15923e859e` · `2026-09-20-gasrechnung-senken-spaetsommer-check-spart-hunderte-euro` · Bei 18.000 kWh Jahresverbrauch macht schon 1 Cent pro kWh rechnerisch rund 180 € im Jahr aus.
- `c4b06582dc54864914fa` · `2026-10-02-gasabschlag-berechnen-so-planst-du-die-heizsaison-richtig` · Ein kleiner Abschlag macht dein Gas nicht billiger.
- `0005291b262ac8a808cf` · `2026-10-02-preiswert-surfen-so-findest-du-den-optimalen-dsl-anschluss` · Kabel (Koax) – Preis im Monat ca. 25–50 €.
- `074a3633b3918a84b7f8` · `2026-10-02-preiswert-surfen-so-findest-du-den-optimalen-dsl-anschluss` · In der Stadt ermöglicht Vectoring bis zu 250 Mbps stabil.
- `36e2ad0d3e81d496c0bc` · `2026-10-02-preiswert-surfen-so-findest-du-den-optimalen-dsl-anschluss` · Ein Film in Full‑HD braucht rund 10 Mbps, in 4K etwa 25 Mbps.
- `ad8aea33e6a8366f153a` · `2026-10-02-preiswert-surfen-so-findest-du-den-optimalen-dsl-anschluss` · Glasfaser – Preis im Monat ca. 30–60 €.
- `0e8700198654b79cceea` · `2026-10-02-weihnachten-budget-planen-ohne-schulden-durch-die-feiertage` · Spielzeug und Technik sind im November am billigsten, rund um die großen Aktionstage
- `3f8a93ad50cbf2a330dc` · `2026-10-02-weihnachten-budget-planen-ohne-schulden-durch-die-feiertage` · Die Inflation lag im Oktober 2026 bei +2,8 %, Nahrungsmittel verteuerten sich mit +0,4 % deutlich schwächer, Energie dagegen mit +14,9 % stark
- `aa69f9e90775868c2304` · `2026-10-02-weihnachten-budget-planen-ohne-schulden-durch-die-feiertage` · Viele Banken nehmen dafür mehr als zwölf Prozent Zinsen
- `2c3e53344be00d8a4db8` · `2026-10-05-bueroausstattung-steuerlich-clever-absetzen-so-vermeidest` · Keine Quelle für die 800 €‑Grenze (netto) als GWG‑Schwelle angegeben
- `437f7d2dc3cf276d97d9` · `2026-10-05-bueroausstattung-steuerlich-clever-absetzen-so-vermeidest` · Fehlende Quelle für die 10 %‑Grenze bei gemischter privater/beruflicher Nutzung
- `5eca58740b965fa41afd` · `2026-10-05-bueroausstattung-steuerlich-clever-absetzen-so-vermeidest` · Fehlende Quelle für die Abschreibungsdauer von Büromöbeln (13 Jahre)
- `6724b86c440104232596` · `2026-10-05-bueroausstattung-steuerlich-clever-absetzen-so-vermeidest` · Keine Quelle für die ein‑jährige Nutzungsdauer von Computern und Peripherie angegeben
- `6f57e818d57c755f729f` · `2026-10-05-bueroausstattung-steuerlich-clever-absetzen-so-vermeidest` · Keine Quelle für die Home‑Office‑Tagespauschale von 6 € (max. 1.260 €) angegeben
- `c92de62eaad3f27928c1` · `2026-10-05-erster-eigener-haushalt-fixkosten-richtig-ordnen` · Der Gesetzgeber begrenzt die erste Bindung auf höchstens zwei Jahre. Danach kannst du mit einem Monat Vorlauf aussteigen.
- `25d6b9a720f981e8e9df` · `2026-10-07-7-gewohnheiten-fuer-finanzielle-freiheit` · Bei der Bewertung flexibler Kosten sollte die moderate Preisentwicklung bei Nahrungsmitteln (+0,4 %) den stark steigenden Energiekosten gegenübergestellt werden, um Sparpotenziale zu priorisieren.
- `0862d76bfb5a19057926` · `2026-10-07-dsl-anbieter-wechseln-warum-treue-dich-bares-geld-kostet` · Meist nichts. Der neue Anbieter übernimmt die Portierung.
- `5840903607078278ac92` · `2026-10-07-dsl-anbieter-wechseln-warum-treue-dich-bares-geld-kostet` · Die anfängliche Bindung darf bei Internetverträgen nicht länger als 24 Monate sein ([§ 56 TKG])
- `c8e272981ba0d2c4f537` · `2026-10-07-dsl-anbieter-wechseln-warum-treue-dich-bares-geld-kostet` · Ein Tarif mit höchstens zwölf Monaten Laufzeit muss dir ebenfalls angeboten werden ([§ 56 Absatz 1 TKG])
- `e7251952c94ea8212810` · `2026-10-07-dsl-anbieter-wechseln-warum-treue-dich-bares-geld-kostet` · Der Wechsel soll den Anschluss nicht länger als einen Arbeitstag unterbrechen. Das regelt § 59 Absatz 2 TKG.
- `087adbe2545ba4786a10` · `2026-10-07-handyvertrag-kuendigen-raus-aus-der-kostenfalle-verlaengerung` · Angabe, dass nach stillschweigender Verlängerung mit einem Monat Frist gekündigt werden kann, wird nicht durch aktuelle Quellen belegt.
- `71c6a3f8971debc0d261` · `2026-10-07-handyvertrag-kuendigen-raus-aus-der-kostenfalle-verlaengerung` · Behauptung, ein Kündigungs‑Button sei für bestimmte kostenpflichtige Verträge vorgeschrieben, fehlt an aktueller Quellenunterstützung.
- `9593e535bce55f4283e6` · `2026-10-07-handyvertrag-kuendigen-raus-aus-der-kostenfalle-verlaengerung` · Die Empfehlung zum Preisvergleich lässt den aktuellen Marktdruck (sinkende Umsätze bei O2) außer Acht, der für die Verhandlung von Rückholangeboten bei Kündigung entscheidend sein kann.
- `ce72c58d4b7abfd4b0f0` · `2026-10-07-handyvertrag-kuendigen-raus-aus-der-kostenfalle-verlaengerung` · Der Artikel behauptet, es gebe keine einheitliche Kündigungsfrist für Handyverträge, obwohl gesetzliche Vorgaben existieren.
- `186f7e3707689af1bcb6` · `2026-10-07-urlaub-sparen-7-clevere-wege-deine-kasse-zu-fuellen` · Eine zentrale Lage kann den Preis erhöhen, aber Wege verkürzen.
- `5204dfa2373f7ace266c` · `2026-10-07-urlaub-sparen-7-clevere-wege-deine-kasse-zu-fuellen` · Keine Quelle belegt die Empfehlung der Verbraucherzentrale, größere Ausgaben vorauszuplanen.
- `d6c7c3fa163d2d132d7f` · `2026-10-07-urlaub-sparen-7-clevere-wege-deine-kasse-zu-fuellen` · Keine Quelle belegt, dass der erste angezeigte Preis selten die ganze Reise abdeckt.
- `3cd72b529d5798ecc13f` · `2026-10-09-balkonkraftwerk-foerderung-so-holst-du-dir-geld-zurueck` · Der Bund zahlt für Balkonkraftwerke keinen Zuschuss an Privathaushalte.
- `9a8af8f58e0f0cf08538` · `2026-10-09-balkonkraftwerk-foerderung-so-holst-du-dir-geld-zurueck` · Die BAFA fördert keine Balkonkraftwerke.
- `a308f98c9d23da43b94b` · `2026-10-09-balkonkraftwerk-foerderung-so-holst-du-dir-geld-zurueck` · Ein regionaler Zuschuss beträgt 100 €.
- `1636b5a333581ca6dfa1` · `2026-10-09-energiekosten-senken-smarte-helfer-fuer-den-haushalt` · Aussage, sich ein Smart‑Home‑Gerät nach weniger als vier Jahren amortisiert, ohne Messgröße oder klare Annahmen.
- `4d0125136c5b940946e4` · `2026-10-09-energiekosten-senken-smarte-helfer-fuer-den-haushalt` · Lichtsteuerung: Bedarfssteuerung – 2 bis 5 % des Stromverbrauchs.
- `e1eb9c061c729a86c8c5` · `2026-10-09-energiekosten-senken-smarte-helfer-fuer-den-haushalt` · Angabe, smarte Thermostate sparen 10 % bis 25 % der Heizkosten – fehlt belegbare Quelle.
- `7c2624072c861d136c96` · `2026-10-12-dein-weg-zu-geringeren-monatskosten-schritt-fuer-schritt` · Die pauschale Behauptung zu Preisunterschieden zwischen Standardtarifen und Angeboten ist ein Marktdatum ohne Beleg oder eigene Messung (Regel 9a/9e).
- `4db094b921c9c90bdb99` · `2026-10-12-haushaltskosten-reduzieren-so-gewinnst-du-die-kontrolle` · Keine Quelle für die Aussage, dass die Grundversorgung gesetzlich garantiert ist.
- `77e26ed8030c93d096dc` · `2026-10-12-haushaltskosten-reduzieren-so-gewinnst-du-die-kontrolle` · Keine Quelle für die Faustregel, dass Fixkosten maximal etwa die Hälfte des Nettoeinkommens betragen sollten.
- `db9c0b67a94801732866` · `2026-10-12-haushaltskosten-reduzieren-so-gewinnst-du-die-kontrolle` · Keine Quelle für die Behauptung, dass ein neues Gesetz monatliche Kündigungen ermöglicht.
- `f344ccf3edd576ba7da4` · `2026-10-12-haushaltskosten-reduzieren-so-gewinnst-du-die-kontrolle` · Keine Quelle für die Angabe, dass ein Stromanbieterwechsel online nur wenige Minuten dauert.
- `160952f2b75799295e08` · `2026-10-12-kleine-energiespar-tricks-die-deine-kosten-sofort-senken` · Die wichtige Unterscheidung zwischen teurer Grundversorgung und Sonderverträgen fehlt; fast jeder zweite Haushalt kennt diesen preisentscheidenden Unterschied nicht.
- `0ebdf4b9b8bff57102eb` · `2026-10-23-stromkosten-senken-clevere-haushaltsgeraete-im-ueberblick` · Ein altes A+++ Gerät landet heute oft nur noch in Klasse D oder E.
- `18b3deb861e1a9634936` · `2026-10-23-stromkosten-senken-clevere-haushaltsgeraete-im-ueberblick` · Strompreis von 40 ct/kWh wird als Annahme verwendet.
- `1f7545c4430047a6f432` · `2026-10-24-bankgebuehren-senken-7-schritte-zum-guenstigeren-konto` · Aussage, dass bei normalem Einkommen Gebühren fast Null seien, ohne Evidenz.
- `29b0e5039988b1e64fe6` · `2026-10-24-bankgebuehren-senken-7-schritte-zum-guenstigeren-konto` · Behauptet, ein Kontowechsel sei in der Regel komplett kostenlos, ohne Beleg.
- `d9d0bdc39f071b10aec3` · `2026-10-24-bankgebuehren-senken-7-schritte-zum-guenstigeren-konto` · Behauptet, ein kurzer Check spare mehrere hundert Euro im Jahr, ohne Quelle.
- `deb99c077490b30d718d` · `2026-10-24-bankgebuehren-senken-7-schritte-zum-guenstigeren-konto` · Fehlt Hinweis auf den gesetzlichen Kontowechselservice und die Aufsicht (BaFin/EU‑Aufsichtsrahmen).
- `13881a9dcd52a15f3ae7` · `2026-10-24-energieeffizienz-im-haushalt-5-schnelle-spartricks` · Freie Heizkörper und schlaue Regler sparen im Schnitt 10 % der Kosten.
- `e26ca714c5240c70b8fb` · `2026-10-24-energieeffizienz-im-haushalt-5-schnelle-spartricks` · Deutsche Haushalte geben rund 30 % ihres Budgets für Energie aus; das ist ein Modellwert.
- `e6582cb3b97ad1898bb4` · `2026-10-24-energieeffizienz-im-haushalt-5-schnelle-spartricks` · Neue Gummis an Fenstern senken den Wärmeverlust um bis zu 15 %
- `f62226cd18ab40805f0b` · `2026-10-24-energieeffizienz-im-haushalt-5-schnelle-spartricks` · Ein jährlicher Vergleich der Anbieter bringt oft 5 % Ersparnis.
- `c7bafbddc103c3d5c136` · `2026-10-24-etf-sparplan-starten-schritt-fuer-schritt-zum-monatlichen` · Bei einem günstigen Anbieter liegen deine Kosten unter 0,2 % des Kapitals; das ist ein Modellwert.
- `e14269917c362bb58b96` · `2026-10-24-etf-sparplan-starten-schritt-fuer-schritt-zum-monatlichen` · Bei 5 % Rendite im Jahr entstehen rund 30.000 €.
- `e8fe54706b3912e7c826` · `2026-10-24-etf-sparplan-starten-schritt-fuer-schritt-zum-monatlichen` · Ein Index wie der MSCI World enthält über 1.500 Firmen aus der ganzen Welt; das ist ein Beispielwert.
- `c50fa5aac65321c98175` · `2026-10-27-frugalismus-familie-clever-sparen-ohne-verzicht` · Die massive Preissteigerung bei Energie von +12,7 % wird nicht als Ursache für die „Anspannung“ bei der Abrechnung angeführt, obwohl die Quelle dies explizit ausweist.
- `8c132945f1733bd3136a` · `2026-10-28-flugvergleich-im-winter-so-findest-du-echte-billigfluege` · Die statistische Aussage zu günstigeren Preisen an Dienstagen und Mittwochen ist ein Marktdatum ohne Fundstelle in der Quelle.
- `cf60024b74a5e86b50c0` · `2026-10-28-flugvergleich-im-winter-so-findest-du-echte-billigfluege` · Die statistische Aussage zur Preisgünstigkeit von Dienstag und Mittwoch ist eine Marktprognose ohne Beleg in der genannten Quelle.
- `05a80f9df75d17566a35` · `2026-10-28-oekostrom-anbieter-wechseln-sicher-gruen-und-bezahlbar` · Preiserhöhungen können trotz vertraglicher Bindung unzulässig sein, wie ein erfolgreiches Urteil gegen ExtraEnergie wegen unberechtigter Erhöhungen zeigt.
- `294a7c7c900cfc2ad45e` · `2026-10-28-oekostrom-anbieter-wechseln-sicher-gruen-und-bezahlbar` · Eine Preisgarantie bietet keine absolute Sicherheit; Anbieter wie 'grüüün' stellten trotz 10-jähriger Garantie die Belieferung kurzfristig ein.
- `bd24be597976801c89c2` · `2026-10-28-oekostrom-anbieter-wechseln-sicher-gruen-und-bezahlbar` · Die Unkenntnis über Tarifunterschiede ist ein quantifizierbares Marktrisiko: 49 % der Haushalte kennen den Unterschied zwischen Grundversorgung und Sondervertrag nicht.
- `c08b944bb13dd55b2193` · `2026-10-28-oekostrom-anbieter-wechseln-sicher-gruen-und-bezahlbar` · Erklärung, dass Ökostromtarif den Verbrauch Strom aus grünen Quellen zuordnet, aber nicht exakt liefert, ohne Quellenangabe
- `c5f8ad70e876aa5dc07d` · `2026-10-28-oekostrom-anbieter-wechseln-sicher-gruen-und-bezahlbar` · Eine Preisgarantie schützt nicht vor plötzlicher Einstellung der Belieferung; der Anbieter 'grüüün' kündigte dies trotz 10-jähriger Garantie zum 31.10.2026 an (vzbv prüft Sammelklage).
- `eba3aa50dc083b67f7ed` · `2026-10-28-oekostrom-anbieter-wechseln-sicher-gruen-und-bezahlbar` · Garantien schützen nicht faktisch vor Preissprüngen, da Anbieter (z. B. ExtraEnergie) unzulässige Erhöhungen vornahmen, die gerichtlich gestoppt werden mussten.
- `f93c9b2ca81b485fbc4a` · `2026-10-28-oekostrom-anbieter-wechseln-sicher-gruen-und-bezahlbar` · Die Relevanz der Aufklärung ist hoch, da laut vzbv-Gutachten 49 Prozent der Haushalte den Unterschied zwischen Grundversorgung und Sonderverträgen nicht kennen.
- `3d7a8571394455828972` · `2026-10-30-gaspreiserhoehung-sonderkuendigungsrecht-raus-aus-dem` · Die Aufforderung zur Klärung der Vertragsart ist für viele Leser eine Hürde, da laut Gutachten 49 Prozent der Haushalte den Unterschied zwischen Grundversorgung und Sondervertrag nicht kennen.
- `b1a7022065cbd04a0da2` · `2026-10-30-gaspreiserhoehung-sonderkuendigungsrecht-raus-aus-dem` · Die Grundversorgung ist gesetzlich geregelt. Jeder Haushalt bekommt dort Gas.
- `b773c4f38a8bff927592` · `2026-10-30-gaspreiserhoehung-sonderkuendigungsrecht-raus-aus-dem` · Eine Preisgarantie bietet keinen absoluten Schutz vor einseitiger Beendigung der Belieferung, wie aktuelle Verfahren gegen Anbieter zeigen, die trotz Garantie die Lieferung einstellen.
- `c633e5a55e66db2a6b8c` · `2026-10-30-gaspreiserhoehung-sonderkuendigungsrecht-raus-aus-dem` · Es fehlt der Hinweis auf den Regulierungsrahmen für Beschwerden und Schlichtungsverfahren (Schlichtungsstelle Energie), falls der Versorger das Sonderkündigungsrecht verweigert.
- `1c16fbf05dbe78d0d01d` · `2026-11-01-energieeffiziente-geraete-so-sinken-deine-fixkosten` · Die Modellrechnung nutzt 0,40 €/kWh als Basis; die als Beleg angeführte Seite der Bundesnetzagentur ist eine reine Themenübersicht ohne die erforderlichen Marktdaten oder Referenzpreise.
- `567db5c17f67e9e010a9` · `2026-11-01-energieeffiziente-geraete-so-sinken-deine-fixkosten` · Der Strompreis liegt bei 0,40 € pro kWh.
- `cf3382a7c7895a57c72f` · `2026-11-01-energieeffiziente-geraete-so-sinken-deine-fixkosten` · Ein alter Kühlschrank verbraucht 350 kWh pro Jahr, ein neues Gerät der Klasse A 100 kWh pro Jahr.
- `13324b72be7ab565816f` · `2026-11-01-flugverspaetung-entschaedigung-so-holst-du-dein-geld-zurueck` · Ab drei Stunden Verspannung am Endziel kann ein Anspruch auf Ausgleich bestehen; das ist ein Modellwert.
- `b447cbb719ea82e21b45` · `2026-11-01-flugverspaetung-entschaedigung-so-holst-du-dein-geld-zurueck` · Schlichtungsstelle Reise & Verkehr bzw. Schlichtungsstelle Luftverkehr beim Bundesamt für Justiz sind zuständig.
- `1b476b7809e89bce644c` · `2026-11-05-waschmaschine-beladen-weniger-kosten-bei-jedem-waschgang` · In der Modellrechnung kostet eine volle Ladung rund 0,57 €, zwei halbe Ladungen kosten rund 0,85 bis 0,99 €.
- `6de961441bbd3c211982` · `2026-11-10-kaffeemaschine-stromverbrauch-was-kostet-die-tasse-kaffee` · In einer Modellrechnung für ein älteres Gerät gehen wir von einer Standby‑Leistung von 5 Watt aus (Annahme: Gerät ist 24 Stunden am Netz).
- `fd3df8b187aeca1ce8fb` · `2026-11-10-kaffeemaschine-stromverbrauch-was-kostet-die-tasse-kaffee` · Kalk wirkt wie eine Isolierung auf den Heizelementen; die Maschine braucht bis zu 30 % mehr Energie.
- `04475d72b6e87813b890` · `2026-11-13-geschenkkarte-was-du-beim-kauf-und-aufladen-wissen-musst` · Keine Quelle für die genannte Aktivierungsgebühr von 4,95 € angegeben.
- `3b5b2135f91cdcc02949` · `2026-11-13-geschenkkarte-was-du-beim-kauf-und-aufladen-wissen-musst` · Fehlende Belegangabe für die Aussage, dass eine Barauszahlung in der Regel nicht vorgesehen ist.
- `3f246c74c41dc0111081` · `2026-11-13-geschenkkarte-was-du-beim-kauf-und-aufladen-wissen-musst` · Keine Quelle für die gesetzliche Verjährungsfrist von drei Jahren für Gutscheine angegeben.
- `9ecc1b160748ea851a9c` · `2026-11-13-geschenkkarte-was-du-beim-kauf-und-aufladen-wissen-musst` · Keine Quelle für die Behauptung, dass Gutscheininhaber im Insolvenzfall ganz hinten stehen, angegeben.
- `e479cdbd9c8e81a8f025` · `2026-11-13-geschenkkarte-was-du-beim-kauf-und-aufladen-wissen-musst` · Fehlende Belegangabe für die behauptete monatliche Servicegebühr bei Inaktivität.
- `b24ebdeb8258bdf8a3b1` · `2026-11-13-geschirrspueler-voll-so-sparst-du-wasser-und-strom` · ... spart in der Beispielrechnung bis zu 50 € pro Jahr.
- `132f115281c0b3eeec27` · `2026-11-18-gas-anbieter-wechseln-strategien-gegen-hohe-heizkosten` · Der Hinweis, man habe meist nur zwei Wochen Zeit für die Kündigung, fehlt eine Quellenangabe.
- `c3a3399922cefeb883e2` · `2026-11-20-mehrwegflaschen-pfand-so-optimierst-du-deine-fixkosten` · Pfandsatz Kasten mit 12 Flaschen: 3,30 € (Modellrechnung) (0,15 € (Modellrechnung) pro Flasche + 1,50 € (Modellrechnung) Kasten).
- `037a2c049ee9a1c4185f` · `2026-11-30-deine-naechtliche-grundlast-strom-so-erkennst-du-wo` · Keine Quelle für die Behauptung, dass digitale Zähler nach Eingabe einer kostenlosen PIN die aktuelle Leistung in Watt anzeigen.
- `c56b2870cfe21d2ebf12` · `2026-11-30-deine-naechtliche-grundlast-strom-so-erkennst-du-wo` · Keine Quelle für die Aussage, dass Messgeräte kostenlos bei Stadtwerken, Bibliotheken oder der Verbraucherzentrale ausgeliehen werden können.
- `d901918bc718dc8b8400` · `2026-11-30-deine-naechtliche-grundlast-strom-so-erkennst-du-wo` · Die Aussage, dass ein Blick auf den Zähler am Abend und Morgen ausreicht, ist zu pauschal, weil nicht alle Zählerarten sofortige Leistungswerte liefern.
- `25d501487b22419f2535` · `2026-12-16-gaspreisgarantie-nutzen-so-sicherst-du-dir-stabile-tarife` · Eine Preisgarantie schützt nicht zwingend vor plötzlicher Einstellung der Belieferung; ein Anbieter beendete die Versorgung trotz 10-jähriger Garantieankündigung kurzfristig zum 31.10.2026.
- `db089bda4286a65b7bb9` · `2026-12-16-gaspreisgarantie-nutzen-so-sicherst-du-dir-stabile-tarife` · Der Ratgeber setzt die Kenntnis der Tarifunterschiede voraus, obwohl 49 % der Haushalte den Unterschied zwischen Grundversorgung und Sonderverträgen nicht kennen.

## `2026-08-10-sicher-heizen-so-schuetzt-dich-eine-preisgarantie-gas`

- Offene Live-Befunde: **5**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `0180df5f2977b207c54e` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Acht Wochen vor Garantieende können dafür ein guter Zeitpunkt sein; das ist ein Modellwert. |
| `1eeb2f6dbfdc8f8aa26f` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Bei einer Preisänderung gelten die Fristen aus dem Schreiben. |
| `5124203f8ec7ccb9f7a6` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Die Verbraucherzentrale empfiehlt, beim Tarifvergleich einen Bonus nicht einzurechnen. |
| `df58ab03c5b788079ee4` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Ein hoher Rabatt am Anfang sagt wenig über die Kosten danach aus. |
| `ff5bdce0a2c63bc2bc59` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Die Verbraucherzentrale ordnet ein, dass Preisgarantien die Beschaffungskosten erfassen; viele Garantien nehmen Netze… |

### `0180df5f2977b207c54e`

**Befund:** Acht Wochen vor Garantieende können dafür ein guter Zeitpunkt sein; das ist ein Modellwert.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `1eeb2f6dbfdc8f8aa26f`

**Befund:** Bei einer Preisänderung gelten die Fristen aus dem Schreiben.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `5124203f8ec7ccb9f7a6`

**Befund:** Die Verbraucherzentrale empfiehlt, beim Tarifvergleich einen Bonus nicht einzurechnen.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `df58ab03c5b788079ee4`

**Befund:** Ein hoher Rabatt am Anfang sagt wenig über die Kosten danach aus.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `ff5bdce0a2c63bc2bc59`

**Befund:** Die Verbraucherzentrale ordnet ein, dass Preisgarantien die Beschaffungskosten erfassen; viele Garantien nehmen Netzentgelte, Steuern, Abgaben oder Umlagen aus.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-08-12-geld-abheben-im-ausland-gebuehren-vermeiden`

- Offene Live-Befunde: **1**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `1d4095501e717fb30d7b` | luecke | 2026-12-13 · 2. Entscheidung | kein Wert genannt (Aussage/Präzision) | Der Hinweis auf einen „Wochenend‑Effekt“ bei Devisenkursen wird ohne Quellenangabe gemacht. |

### `1d4095501e717fb30d7b`

**Befund:** Der Hinweis auf einen „Wochenend‑Effekt“ bei Devisenkursen wird ohne Quellenangabe gemacht.

**Frühere Entscheidung (2026-12-13):** KI-Autopilot

> [korrigiert] Im Artikel wird im Abschnitt „Der Wochenend‑Effekt“ ein Hinweis auf unterschiedliche Kurse am Wochenende gegeben, jedoch ohne Quellenangabe. Da die Aussage als Tatsache präsentiert wird, muss sie gekennzeichnet oder abgeschwächt werden. [KI-Autopilot (groq); Text minimal korrigiert]

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-08-12-preisgarantie-gas-so-sicherst-du-dir-guenstige-tarife-fuer-2026`

- Offene Live-Befunde: **8**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `30caa57be394afb62947` | luecke | 2026-12-07 · 7. Entscheidung | nicht mehr im Text: 11,93 Cent | Für den angeführten BDEW-Durchschnittspreis von 11,93 Cent/kWh fehlt in den Recherche-Fundstellen ein entsprechender… |
| `32a3ea879f2cf126b3a7` | luecke | 2026-12-07 · 7. Entscheidung | kein Wert genannt (Aussage/Präzision) | Der Artikel lässt den in der Quelle explizit genannten Regulierungsrahmen der 'Unternehmenspflichten' unerwähnt, der… |
| `5510ff45348f8ed3626e` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Der Artikel behauptet, es gebe eine Gaspreisgarantie 2026. |
| `58c4402b0ff3bc45d5cc` | luecke | 2026-12-21 · 4. Entscheidung | kein Wert genannt (Aussage/Präzision) | Die genannten Sonderkündigungsrechte bei einseitiger Preiserhöhung werden in den bereitgestellten Quellen nicht behan… |
| `5a33a73fefff74aa0a57` | luecke | 2026-12-21 · 4. Entscheidung | kein Wert genannt (Aussage/Präzision) | Keine Quelle aus den bereitgestellten URLs bestätigt die Pflicht zur ein‑monatigen Vorabinformation bei Preisänderung… |
| `b0216d07aca92fc9f048` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Empfehlungen der Verbraucherzentrale werden genannt, jedoch fehlt ein passender Beleg. |
| `c583efe1ce02df3ca2d7` | luecke | 2026-12-07 · 7. Entscheidung | nicht mehr im Text: 360 € | Die im Artikel genannte Ersparnis-Berechnung der Bundesnetzagentur für Januar 2026 (360 €) wird durch die allgemeine… |
| `d6ae25dfbe5a1b2f622d` | luecke | 2026-12-21 · 4. Entscheidung | kein Wert genannt (Aussage/Präzision) | Keine der angegebenen Quellen erklärt die Funktionsweise von Pakettarifen und die mögliche Verfall‑Risiken bei Unterv… |

### `30caa57be394afb62947`

**Befund:** Für den angeführten BDEW-Durchschnittspreis von 11,93 Cent/kWh fehlt in den Recherche-Fundstellen ein entsprechender Beleg.

**Frühere Entscheidung (2026-12-07):** KI-Autopilot

> [erledigt] Fortgeltung: Seit der Entscheidung vom 2026-12-05 (Frank Hartung) wurde der Text nur typografisch oder betrieblich geändert (Groß-/Kleinschreibung, Leerzeichen, Links, Betriebsflächen); der Wortlaut der Aussagen ist identisch. Die Entscheidung gilt fort. Deterministisch geprüft vom KI-Autopiloten.

- Im heutigen Text nicht mehr vorhanden: 11,93 Cent

### `32a3ea879f2cf126b3a7`

**Befund:** Der Artikel lässt den in der Quelle explizit genannten Regulierungsrahmen der 'Unternehmenspflichten' unerwähnt, der für den Schutz der Verbraucher beim Anbieterwechsel zentral ist.

**Frühere Entscheidung (2026-12-07):** KI-Autopilot

> [erledigt] Fortgeltung: Seit der Entscheidung vom 2026-12-05 (Frank Hartung) wurde der Text nur typografisch oder betrieblich geändert (Groß-/Kleinschreibung, Leerzeichen, Links, Betriebsflächen); der Wortlaut der Aussagen ist identisch. Die Entscheidung gilt fort. Deterministisch geprüft vom KI-Autopiloten.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `5510ff45348f8ed3626e`

**Befund:** Der Artikel behauptet, es gebe eine Gaspreisgarantie 2026.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `58c4402b0ff3bc45d5cc`

**Befund:** Die genannten Sonderkündigungsrechte bei einseitiger Preiserhöhung werden in den bereitgestellten Quellen nicht behandelt.

**Frühere Entscheidung (2026-12-21):** KI-Autopilot

> [erledigt] Im Artikeltext kommt die Formulierung "Steigt der Preis einseitig, hast du ein Sonderkündigungsrecht: Du kannst zum Zeitpunkt der Änderung kündigen" nicht vor. Die Passage wird nicht erwähnt, daher ist die Beanstandung nicht mehr relevant. [KI-Autopilot (groq); Plausibilität: Stelle nicht mehr wörtlich im Text]

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `5a33a73fefff74aa0a57`

**Befund:** Keine Quelle aus den bereitgestellten URLs bestätigt die Pflicht zur ein‑monatigen Vorabinformation bei Preisänderungen für Haushaltskunden.

**Frühere Entscheidung (2026-12-21):** KI-Autopilot

> [erledigt] Der Artikel enthält keine Aussage, dass Lieferanten Haushaltskunden bei Preisänderungen mindestens einen Monat vorher informieren müssen; die entsprechende Formulierung fehlt vollständig im Text. [KI-Autopilot (cloudflare); Plausibilität: Stelle nicht mehr wörtlich im Text]

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `b0216d07aca92fc9f048`

**Befund:** Empfehlungen der Verbraucherzentrale werden genannt, jedoch fehlt ein passender Beleg.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `c583efe1ce02df3ca2d7`

**Befund:** Die im Artikel genannte Ersparnis-Berechnung der Bundesnetzagentur für Januar 2026 (360 €) wird durch die allgemeine Übersichtsseite der Behörde nicht gestützt.

**Frühere Entscheidung (2026-12-07):** KI-Autopilot

> [erledigt] Fortgeltung: Seit der Entscheidung vom 2026-12-05 (Frank Hartung) wurde der Text nur typografisch oder betrieblich geändert (Groß-/Kleinschreibung, Leerzeichen, Links, Betriebsflächen); der Wortlaut der Aussagen ist identisch. Die Entscheidung gilt fort. Deterministisch geprüft vom KI-Autopiloten.

- Im heutigen Text nicht mehr vorhanden: 360 €

### `d6ae25dfbe5a1b2f622d`

**Befund:** Keine der angegebenen Quellen erklärt die Funktionsweise von Pakettarifen und die mögliche Verfall‑Risiken bei Unterverbrauch.

**Frühere Entscheidung (2026-12-21):** KI-Autopilot

> [erledigt] Im Artikel steht nur, dass bei einem Pakettarif eine feste Menge vereinbart wird und man im Vertrag prüfen soll, was bei höherem oder niedrigerem Verbrauch gilt; ein Hinweis darauf, dass ein Teil verfällt, fehlt. [KI-Autopilot (cloudflare); Plausibilität: Stelle nicht mehr wörtlich im Text]

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-08-14-gasrechnung-senken-fehler-im-spaetsommer-vermeiden`

- Offene Live-Befunde: **1**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `ee51e2741c0f51da9534` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Der Oktober ist dafür ein guter Monat. |

### `ee51e2741c0f51da9534`

**Befund:** Der Oktober ist dafür ein guter Monat.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-08-14-sparen-im-herbst-die-besten-spartipps-fuer-die-goldene-jahreszeit`

- Offene Live-Befunde: **4**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `663ba4fc43042b66ff99` | luecke | **neu** | 40 % in Zeile 53 ohne Kennzeichnung · 60 % in Zeile 14 gekennzeichnet | Saisonales Gemüse ist in der Haupterntezeit oft ca. 40 % – 60 % günstiger als außerhalb der Saison; das ist ein Reche… |
| `82055525fc0132246299` | luecke | **neu** | 5 % in Zeile 6 ohne Kennzeichnung | Entlüften – 5 min pro Heizkörper, spart bis zu 5 % des Verbrauchs; das ist ein Modellwert. |
| `9f6952efebf7d8c6ab2e` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Nur bei Ablauf am 31. Dezember und einem Monat Kündigungsfrist ist der 30. November der reguläre Stichtag. |
| `ab9c935f979b868d8841` | luecke | **neu** | 2.000 € in Zeile 22 gekennzeichnet · 8 % in Zeile 14 gekennzeichnet · 160 € in Zeile 22 gekennzeichnet | Bei angenommenen 2.000 € verbrauchsabhängigen Heizkosten im Jahr entsprechen 8 % weniger Verbrauch 160 €. |

### `663ba4fc43042b66ff99`

**Befund:** Saisonales Gemüse ist in der Haupterntezeit oft ca. 40 % – 60 % günstiger als außerhalb der Saison; das ist ein Rechenbeispiel.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 53: 40 % – **ohne** Kennzeichnung
- Heute in Zeile 14: 60 % – gekennzeichnet („beispielrechnung“)

### `82055525fc0132246299`

**Befund:** Entlüften – 5 min pro Heizkörper, spart bis zu 5 % des Verbrauchs; das ist ein Modellwert.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 6: 5 % – **ohne** Kennzeichnung

### `9f6952efebf7d8c6ab2e`

**Befund:** Nur bei Ablauf am 31. Dezember und einem Monat Kündigungsfrist ist der 30. November der reguläre Stichtag.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `ab9c935f979b868d8841`

**Befund:** Bei angenommenen 2.000 € verbrauchsabhängigen Heizkosten im Jahr entsprechen 8 % weniger Verbrauch 160 €.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 22: 2.000 € – gekennzeichnet („angenommen“)
- Heute in Zeile 14: 8 % – gekennzeichnet („beispielrechnung“)
- Heute in Zeile 22: 160 € – gekennzeichnet („angenommen“)

## `2026-08-18-wohngebaeudeversicherung-vergleich-worauf-du-achten-musst`

- Offene Live-Befunde: **11**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `06c02adb918539c238ae` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Es fehlt der Hinweis auf den Regulierungsrahmen zur im Koalitionsvertrag angekündigten Weiterentwicklung der Elementa… |
| `346b5e90d411e723678c` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Es fehlt die Einordnung der Marktsituation: Rund acht Millionen Wohngebäude in Deutschland sind aktuell nicht gegen H… |
| `3c00a2866c1ae39221a6` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Es fehlt die Einordnung der Marktlage: Rund acht Millionen Wohngebäude in Deutschland verfügen aktuell über keinen Sc… |
| `57081ee4e7dd07aeb8ad` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Der Artikel nennt keine Marktdaten zur Verbreitung des Schutzes. Laut VZBV sind rund acht Millionen Wohngebäude in De… |
| `91c4c4469ebbe25123e2` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Der Artikel nennt keine Marktdaten zur Versicherungslücke; laut VZBV sind rund acht Millionen Wohngebäude in Deutschl… |
| `a4bf64b9c8e925f6b4a1` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Der Artikel nennt keine Marktdaten zur Verbreitung des Schutzes; laut vzbv sind rund acht Millionen Wohngebäude in De… |
| `b0c9d35baec72cee98cf` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Der relevante Regulierungsrahmen fehlt; der vzbv fordert aktuell eine gesetzliche Weiterentwicklung (Pflichtversicher… |
| `c05585d8490a00ed6a2d` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Der Artikel versäumt es, die Klimakrise als Ursache für das steigende Risiko zu benennen; laut vzbv nimmt Extremwette… |
| `cbe3541943b9f672a035` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Der relevante Regulierungsrahmen fehlt: Der vzbv fordert von der Bundesregierung eine Weiterentwicklung der im Koalit… |
| `de2155e8bea3393a4885` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Es fehlt der Hinweis auf den aktuellen Regulierungsrahmen; der VZBV verweist auf die im Koalitionsvertrag angekündigt… |
| `e123244a63264d09c1c0` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Der Artikel nennt keine Marktdaten zur Verbreitung des Elementarschutzes; laut VZBV sind aktuell rund acht Millionen… |

### `06c02adb918539c238ae`

**Befund:** Es fehlt der Hinweis auf den Regulierungsrahmen zur im Koalitionsvertrag angekündigten Weiterentwicklung der Elementarschadenversicherung, was für die langfristige Planung relevant ist.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `346b5e90d411e723678c`

**Befund:** Es fehlt die Einordnung der Marktsituation: Rund acht Millionen Wohngebäude in Deutschland sind aktuell nicht gegen Hochwasser oder Starkregen versichert.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `3c00a2866c1ae39221a6`

**Befund:** Es fehlt die Einordnung der Marktlage: Rund acht Millionen Wohngebäude in Deutschland verfügen aktuell über keinen Schutz gegen Elementarschäden wie Hochwasser oder Starkregen.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `57081ee4e7dd07aeb8ad`

**Befund:** Der Artikel nennt keine Marktdaten zur Verbreitung des Schutzes. Laut VZBV sind rund acht Millionen Wohngebäude in Deutschland nicht gegen Naturgefahren wie Hochwasser und Starkregen versichert.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `91c4c4469ebbe25123e2`

**Befund:** Der Artikel nennt keine Marktdaten zur Versicherungslücke; laut VZBV sind rund acht Millionen Wohngebäude in Deutschland nicht gegen Naturgefahren wie Hochwasser und Starkregen versichert.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `a4bf64b9c8e925f6b4a1`

**Befund:** Der Artikel nennt keine Marktdaten zur Verbreitung des Schutzes; laut vzbv sind rund acht Millionen Wohngebäude in Deutschland nicht gegen Elementarschäden wie Hochwasser und Starkregen versichert.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `b0c9d35baec72cee98cf`

**Befund:** Der relevante Regulierungsrahmen fehlt; der vzbv fordert aktuell eine gesetzliche Weiterentwicklung (Pflichtversicherung), um das wachsende finanzielle Risiko durch die Klimakrise abzufedern.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `c05585d8490a00ed6a2d`

**Befund:** Der Artikel versäumt es, die Klimakrise als Ursache für das steigende Risiko zu benennen; laut vzbv nimmt Extremwetter zu, was den Elementarschutz zur finanziellen Notwendigkeit macht.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `cbe3541943b9f672a035`

**Befund:** Der relevante Regulierungsrahmen fehlt: Der vzbv fordert von der Bundesregierung eine Weiterentwicklung der im Koalitionsvertrag angekündigten Elementarschadenversicherung.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `de2155e8bea3393a4885`

**Befund:** Es fehlt der Hinweis auf den aktuellen Regulierungsrahmen; der VZBV verweist auf die im Koalitionsvertrag angekündigte Weiterentwicklung der Elementarschadenversicherung.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `e123244a63264d09c1c0`

**Befund:** Der Artikel nennt keine Marktdaten zur Verbreitung des Elementarschutzes; laut VZBV sind aktuell rund acht Millionen Wohngebäude in Deutschland nicht gegen Naturgefahren versichert.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-08-19-energiediebe-stoppen-so-kannst-du-stromfresser-finden`

- Offene Live-Befunde: **1**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `344ecc2b8deb12f5eca6` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Unpräzise Aussage zum Kompressor‑Stromstoß ohne Daten |

### `344ecc2b8deb12f5eca6`

**Befund:** Unpräzise Aussage zum Kompressor‑Stromstoß ohne Daten

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-08-21-haushaltsbuch-fuehren-app-excel-oder-papier`

- Offene Live-Befunde: **6**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `3fb91ad1e24531f1b5d1` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Der für App-Anbieter relevante Regulierungsrahmen (Zulassungspflicht für Kontoinformationsdienste) wird erwähnt, aber… |
| `9eb9a90899cc8ca66020` | luecke | 2026-12-09 · 4. Entscheidung | 44 € in Zeile 39 gekennzeichnet · 24 € in Zeile 18 ohne Kennzeichnung | Sparpotenzial‑Beispiele (z. B. DSL‑Tarifwechsel von 44 € auf 24 €) enthalten konkrete Zahlen ohne Quellenangabe. |
| `b4bd085bc84a6131b644` | luecke | 2026-12-08 · 3. Entscheidung | 60 % in Zeile 42 gekennzeichnet | Behauptung, dass 60 % der Haushalte in Deutschland ihr Geld nicht nachverfolgen, wird mit einer Auswertung der Stiftu… |
| `baed76dc211bd15dd46f` | praezision | 2026-12-08 · 3. Entscheidung | kein Wert genannt (Aussage/Präzision) | Versprechen, dass ein Haushaltsbuch „schnell“ zeigt, welche Posten sich lohnen, ist nicht quantifiziert und fehlt an… |
| `cd40b4a0eea8a19acc9d` | luecke | **neu** | 50 % in Zeile 12 ohne Kennzeichnung | Die Angabe, dass Lebenshaltungskosten oft über 50 % des Nettoeinkommens liegen, ist ein unbelegtes Marktdatum. |
| `d7c3cfb422310cf26ca6` | praezision | 2026-12-09 · 3. Entscheidung | 2.500 € in Zeile 20 gekennzeichnet | Die Aussage, dass die 50‑30‑20‑Regel für ein Nettoeinkommen von 2.500 € realistisch sei, wird ohne Hinweis auf region… |

### `3fb91ad1e24531f1b5d1`

**Befund:** Der für App-Anbieter relevante Regulierungsrahmen (Zulassungspflicht für Kontoinformationsdienste) wird erwähnt, aber nicht durch die BaFin-Quelle belegt.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `9eb9a90899cc8ca66020`

**Befund:** Sparpotenzial‑Beispiele (z. B. DSL‑Tarifwechsel von 44 € auf 24 €) enthalten konkrete Zahlen ohne Quellenangabe.

**Frühere Entscheidung (2026-12-09):** KI-Autopilot

> [erledigt] Die beanstandeten Zahlen in der Tabelle sind durch die Spaltenüberschrift „Modell-Monatsersparnis“ sowie den Hinweis „Summe der Annahmen“ in der Summenzeile ausdrücklich als Modellwerte und Annahmen gekennzeichnet. [KI-Autopilot (gemini); Plausibilität: Stelle nicht mehr wörtlich im Text]

- Heute in Zeile 39: 44 € – gekennzeichnet („annahme“)
- Heute in Zeile 18: 24 € – **ohne** Kennzeichnung

### `b4bd085bc84a6131b644`

**Befund:** Behauptung, dass 60 % der Haushalte in Deutschland ihr Geld nicht nachverfolgen, wird mit einer Auswertung der Stiftung Warentest angegeben, jedoch fehlt ein entsprechender Nachweis.

**Frühere Entscheidung (2026-12-08):** KI-Autopilot

> [erledigt] Die beanstandete Aussage über die 60 % der Haushalte und der Verweis auf die Stiftung Warentest sind im aktuellen Text nicht mehr enthalten. [KI-Autopilot (gemini); Plausibilität: Stelle nicht mehr wörtlich im Text]

- Heute in Zeile 42: 60 % – gekennzeichnet („annahme“)

### `baed76dc211bd15dd46f`

**Befund:** Versprechen, dass ein Haushaltsbuch „schnell“ zeigt, welche Posten sich lohnen, ist nicht quantifiziert und fehlt an konkreten Evidenzangaben.

**Frühere Entscheidung (2026-12-08):** KI-Autopilot

> [korrigiert] Im Artikel steht der Satz "Wer alle Ausgaben für einige Wochen erfasst, sieht schnell, welche Posten sich lohnen." Diese Formulierung suggeriert ein garantiertes, schnelles Ergebnis, ohne quantitative Angabe oder Evidenz. Daher muss die Aussage als Beispiel gekennzeichnet oder abgeschwächt werden, um die fehlende Präzision zu korrigieren. [KI-Autopilot (groq); Text minimal korrigiert]

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `cd40b4a0eea8a19acc9d`

**Befund:** Die Angabe, dass Lebenshaltungskosten oft über 50 % des Nettoeinkommens liegen, ist ein unbelegtes Marktdatum.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 12: 50 % – **ohne** Kennzeichnung

### `d7c3cfb422310cf26ca6`

**Befund:** Die Aussage, dass die 50‑30‑20‑Regel für ein Nettoeinkommen von 2.500 € realistisch sei, wird ohne Hinweis auf regionale Unterschiede oder empirische Daten präsentiert.

**Frühere Entscheidung (2026-12-09):** KI-Autopilot

> [erledigt] Die Berechnung mit 2.500 € Nettoeinkommen ist im Text explizit als Beispielwert gekennzeichnet. Zudem weist der FAQ-Bereich ausdrücklich darauf hin, dass die Fixkostenanteile je nach Wohnort und Miete variieren können. [KI-Autopilot (gemini); Plausibilität: Stelle nicht mehr wörtlich im Text]

- Heute in Zeile 20: 2.500 € – gekennzeichnet („beispielwert“)

## `2026-08-21-mietwagen-buchen-ohne-kaution-fallen-urlaub`

- Offene Live-Befunde: **6**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `05e3dbf0f37f5fb46154` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Die Verbraucherzentrale rät zu einem Schutz ohne Selbstbeteiligung. |
| `53c3fde8e986e6560890` | luecke | 2026-12-19 · 3. Entscheidung | 15 % in Zeile 4 ohne Kennzeichnung · 25 % in Zeile 5 ohne Kennzeichnung | Die Behauptung, dass Flughafen‑Mietstationen 15 %‑25 % teurer sind, wird von der Verbraucherzentrale nicht bestätigt. |
| `86eddc83fca5e493c162` | luecke | 2026-12-19 · 2. Entscheidung | kein Wert genannt (Aussage/Präzision) | Die Aussage, dass die Kaution 3 bis 21 Werktage blockiert bleibt, ist nicht belegt. |
| `89adecebaae75c147402` | luecke | 2026-12-19 · 3. Entscheidung | 0 € in Zeile 2 ohne Kennzeichnung · 5 € in Zeile 4 ohne Kennzeichnung · 12 € in Zeile 77 ohne Kennzeichnung | Die Aussage, dass eine „Zero‑Excess“-Option die Kaution komplett auf 0 € senkt und dafür 5 €‑12 € pro Tag kostet, wir… |
| `a1a269b73a1b9c2dfc88` | luecke | 2026-12-19 · 3. Entscheidung | 3 € in Zeile 18 ohne Kennzeichnung · 8 € in Zeile 75 gekennzeichnet | Der Hinweis, dass eine Vollkasko ohne Selbstbeteiligung nur 3 €‑8 € pro Tag mehr kostet, fehlt in den Angaben der Ver… |
| `d7d9a3388c4986ef49b9` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Versichert ist nur, wer im Mietvertrag als Fahrer steht. |

### `05e3dbf0f37f5fb46154`

**Befund:** Die Verbraucherzentrale rät zu einem Schutz ohne Selbstbeteiligung.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `53c3fde8e986e6560890`

**Befund:** Die Behauptung, dass Flughafen‑Mietstationen 15 %‑25 % teurer sind, wird von der Verbraucherzentrale nicht bestätigt.

**Frühere Entscheidung (2026-12-19):** KI-Autopilot

> [erledigt] Fortgeltung: Seit der Entscheidung vom 2026-11-23 (Frank Hartung (Betreiber-Freigabe über Arena-Session, 23.11.2026)) wurde der Text nur typografisch oder betrieblich geändert (Groß-/Kleinschreibung, Leerzeichen, Links, Betriebsflächen); der Wortlaut der Aussagen ist identisch. Die Entscheidung gilt fort. Deterministisch geprüft vom KI-Autopiloten.

- Heute in Zeile 4: 15 % – **ohne** Kennzeichnung
- Heute in Zeile 5: 25 % – **ohne** Kennzeichnung

### `86eddc83fca5e493c162`

**Befund:** Die Aussage, dass die Kaution 3 bis 21 Werktage blockiert bleibt, ist nicht belegt.

**Frühere Entscheidung (2026-12-19):** KI-Autopilot

> [erledigt] Fortgeltung: Seit der Entscheidung vom 2026-12-08 (KI-Autopilot) wurde der Text nur typografisch oder betrieblich geändert (Groß-/Kleinschreibung, Leerzeichen, Links, Betriebsflächen); der Wortlaut der Aussagen ist identisch. Die Entscheidung gilt fort. Deterministisch geprüft vom KI-Autopiloten.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `89adecebaae75c147402`

**Befund:** Die Aussage, dass eine „Zero‑Excess“-Option die Kaution komplett auf 0 € senkt und dafür 5 €‑12 € pro Tag kostet, wird von der Verbraucherzentrale nicht belegt.

**Frühere Entscheidung (2026-12-19):** KI-Autopilot

> [erledigt] Fortgeltung: Seit der Entscheidung vom 2026-11-23 (Frank Hartung (Betreiber-Freigabe über Arena-Session, 23.11.2026)) wurde der Text nur typografisch oder betrieblich geändert (Groß-/Kleinschreibung, Leerzeichen, Links, Betriebsflächen); der Wortlaut der Aussagen ist identisch. Die Entscheidung gilt fort. Deterministisch geprüft vom KI-Autopiloten.

- Heute in Zeile 2: 0 € – **ohne** Kennzeichnung
- Heute in Zeile 4: 5 € – **ohne** Kennzeichnung
- Heute in Zeile 77: 12 € – **ohne** Kennzeichnung

### `a1a269b73a1b9c2dfc88`

**Befund:** Der Hinweis, dass eine Vollkasko ohne Selbstbeteiligung nur 3 €‑8 € pro Tag mehr kostet, fehlt in den Angaben der Verbraucherzentrale.

**Frühere Entscheidung (2026-12-19):** KI-Autopilot

> [erledigt] Fortgeltung: Seit der Entscheidung vom 2026-11-23 (Frank Hartung (Betreiber-Freigabe über Arena-Session, 23.11.2026)) wurde der Text nur typografisch oder betrieblich geändert (Groß-/Kleinschreibung, Leerzeichen, Links, Betriebsflächen); der Wortlaut der Aussagen ist identisch. Die Entscheidung gilt fort. Deterministisch geprüft vom KI-Autopiloten.

- Heute in Zeile 18: 3 € – **ohne** Kennzeichnung
- Heute in Zeile 75: 8 € – gekennzeichnet („modellrechnung“)

### `d7d9a3388c4986ef49b9`

**Befund:** Versichert ist nur, wer im Mietvertrag als Fahrer steht.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-08-24-mehr-freiheit-durch-verzicht-clevere-frugalismus-tipps`

- Offene Live-Befunde: **4**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `3fe383f6d452737f66f2` | praezision | 2026-12-08 · 2. Entscheidung | nicht mehr im Text: 350 € · 600 € in Zeile 114 gekennzeichnet | Die im Teaser und Text genannten monatlichen Ersparnisse von 350 € bis 600 € werden als Marktfakten ohne Quellenbeleg… |
| `7bba759bbb4ca14c7f35` | luecke | 2026-12-08 · 2. Entscheidung | 14,9 % in Zeile 171 ohne Kennzeichnung | Der Ratgeber empfiehlt Tarifwechsel bei Energie zur Kostensenkung, verschweigt aber den aktuellen Markttrend massiv s… |
| `e8e32a383b6f803cc8d4` | veraltet | 2026-12-08 · 2. Entscheidung | 2,8 % in Zeile 86 gekennzeichnet · 0,5 % in Zeile 79 ohne Kennzeichnung · 1,5 % in Zeile 10 gekennzeichnet | Die Einschätzung zur Inflation ist unpräzise: Die aktuelle Inflationsrate liegt laut Destatis bei +2,8 % (Oktober 202… |
| `efa222efbc6799636a7f` | praezision | 2026-12-27 · 1. Entscheidung | kein Wert genannt (Aussage/Präzision) | Die Einsparungen werden als Fakten ('Typische Ersparnis') statt als Modellannahmen deklariert; die zugrunde liegenden… |

### `3fe383f6d452737f66f2`

**Befund:** Die im Teaser und Text genannten monatlichen Ersparnisse von 350 € bis 600 € werden als Marktfakten ohne Quellenbeleg oder methodische Herleitung (z. B. Referenzhaushalt des Statistischen Bundesamtes) angeführt.

**Frühere Entscheidung (2026-12-08):** KI-Autopilot

> [erledigt] Im vorliegenden Artikeltext wird nur der Beispielwert von 390 € genannt; die genannten Ersparnisse von 350 € bis 600 € erscheinen weder im Teaser noch im Text. Damit liegt die beanstandete Aussage nicht mehr vor. [KI-Autopilot (groq); Plausibilität: Stelle nicht mehr wörtlich im Text]

- Im heutigen Text nicht mehr vorhanden: 350 €
- Heute in Zeile 114: 600 € – gekennzeichnet („beispielwert“)

### `7bba759bbb4ca14c7f35`

**Befund:** Der Ratgeber empfiehlt Tarifwechsel bei Energie zur Kostensenkung, verschweigt aber den aktuellen Markttrend massiv steigender Energiepreise (+14,9 %), was die Kalkulation der 50-Prozent-Fixkostenquote gefährdet.

**Frühere Entscheidung (2026-12-08):** KI-Autopilot

> [erledigt] Im Artikel wird lediglich empfohlen, durch Tarifwechsel die Energiekosten zu senken, es wird jedoch kein Hinweis auf den aktuellen Anstieg der Energiepreise gegeben. Da die beanstandete Aussage (die fehlende Erwähnung des Preis‑Trends) keine falsche Behauptung im Text darstellt, sondern ein fehlender Hinweis, ist keine Korrektur nötig. [KI-Autopilot (groq); Plausibilität: Stelle nicht mehr wörtlich im Text]

- Heute in Zeile 171: 14,9 % – **ohne** Kennzeichnung

### `e8e32a383b6f803cc8d4`

**Befund:** Die Einschätzung zur Inflation ist unpräzise: Die aktuelle Inflationsrate liegt laut Destatis bei +2,8 % (Oktober 2026), wodurch die genannten Tagesgeldzinsen von 0,5 % bis 1,5 % den Wertverlust deutlich weniger ausgleichen als suggeriert.

**Frühere Entscheidung (2026-12-08):** KI-Autopilot

> [erledigt] Im Artikel wird die Inflationsrate von +2,8 % genannt und erklärt, dass Tagesgeld den Kaufkraftverlust nur teilweise ausgleicht, aber es werden keine konkreten Tagesgeldzinsen von 0,5 % bis 1,5 % angegeben. Damit steht die beanstandete Aussage nicht mehr im Text. [KI-Autopilot (groq); Plausibilität: Stelle nicht mehr wörtlich im Text]

- Heute in Zeile 86: 2,8 % – gekennzeichnet („rechenbeispiel“)
- Heute in Zeile 79: 0,5 % – **ohne** Kennzeichnung
- Heute in Zeile 10: 1,5 % – gekennzeichnet („modellwert“)

### `efa222efbc6799636a7f`

**Befund:** Die Einsparungen werden als Fakten ('Typische Ersparnis') statt als Modellannahmen deklariert; die zugrunde liegenden Referenzwerte fehlen in der genannten Quelle.

**Frühere Entscheidung (2026-12-27):** Arena-Redaktion (Herausgeber-Auftrag: Frank Hartung), 27.12.2026

> Heilung 27.12.2026: Die Tabelle 'Typische Ersparnis' stellte 900/540/1680/1440/4560 Euro als Fakten dar. Ueberschrift in 'eine Modellrechnung' geaendert, Satz 'Rechenbeispiele, keine Marktmittel und keine Zusage' ergaenzt.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-08-24-preisgarantie-gas-so-schuetzt-du-dich-vor-preisspruengen`

- Offene Live-Befunde: **9**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `252413dcc16cea146beb` | luecke | 2026-12-27 · 6. Entscheidung | kein Wert genannt (Aussage/Präzision) | Der Artikel behauptet, dass eine Preisänderung meist einen Monat vorher angekündigt werden muss, ohne dafür eine Quel… |
| `48a0a962046c8315270e` | praezision | 2026-11-23 · 5. Entscheidung | kein Wert genannt (Aussage/Präzision) | Die Behauptung, dass eine Preisgarantie einen Teil des Risikos auf den Anbieter überträgt und dafür ein höherer Start… |
| `499a8e4150ec9068361e` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Die Aussage, dass eine Preisgarantie ausschließlich die im Vertrag genannten Preisteile schützt, wird nicht durch die… |
| `7eec4b8800b6124c8bb9` | luecke | **neu** | 70 % in Zeile 67 gekennzeichnet | Der Anteil von bis zu 70 % des Gaspreises durch Netzentgelte, Steuern und Abgaben wird angegeben, jedoch fehlt in den… |
| `859d1f67986bdc50a14e` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Für die Grundversorgung wird eine sechs‑Wochen‑Frist vor Preisänderungen gefordert – die genannte Frist ist in den ve… |
| `9326152f4d788cff56bd` | praezision | 2026-11-23 · 5. Entscheidung | kein Wert genannt (Aussage/Präzision) | Die Aussage, dass man „in der Regel“ zum Zeitpunkt der Preisänderung Sonderkündigungsrecht hat, ist unpräzise und wir… |
| `98d628db587d892c4b1b` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Keine Quelle belegt, dass für die Grundversorgung strengere Regeln nach § 5 StromGVV/GasGVV gelten. |
| `ae5c1cc959922995cf1b` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Keine Quelle belegt, dass beim Lieferantenwechsel der technische Anschluss unverändert bleibt und bei Verzögerung Gru… |
| `d215addd22dea72c44df` | luecke | 2026-11-23 · 5. Entscheidung | 6 % in Zeile 38 ohne Kennzeichnung | Die Angabe, dass die Verbraucherzentrale etwa 6 % weniger Heizenergie pro Grad niedrigerer Raumtemperatur nennt, fehl… |

### `252413dcc16cea146beb`

**Befund:** Der Artikel behauptet, dass eine Preisänderung meist einen Monat vorher angekündigt werden muss, ohne dafür eine Quelle anzugeben.

**Frühere Entscheidung (2026-12-27):** Arena-Redaktion (Herausgeber-Auftrag: Frank Hartung), 27.12.2026

> Rechtlich zutreffend: § 41 Abs. 5 EnWG verlangt die Information mindestens einen Monat vorher. Der Artikel nennt die Norm im selben Text (Zeile 130 und 218), der Befund meint den Satz oben ohne Verweis.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `48a0a962046c8315270e`

**Befund:** Die Behauptung, dass eine Preisgarantie einen Teil des Risikos auf den Anbieter überträgt und dafür ein höherer Startpreis üblich ist, fehlt eine konkrete Quelle und bleibt vage.

**Frühere Entscheidung (2026-11-23):** Frank Hartung (Betreiber-Freigabe über Arena-Session, 23.11.2026)

> Volltext am 23.11.2026 geprüft (Welle 1): Risiko- und Preisgarantie-Einordnung ist im heutigen Text sachlich unter Bezug auf Verbraucherzentrale und Vertragsbedingungen präzisiert.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `499a8e4150ec9068361e`

**Befund:** Die Aussage, dass eine Preisgarantie ausschließlich die im Vertrag genannten Preisteile schützt, wird nicht durch die angegebenen Quellen belegt.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `7eec4b8800b6124c8bb9`

**Befund:** Der Anteil von bis zu 70 % des Gaspreises durch Netzentgelte, Steuern und Abgaben wird angegeben, jedoch fehlt in den aktuellen Quellen die entsprechende Angabe.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 67: 70 % – gekennzeichnet („modellrechnung“)

### `859d1f67986bdc50a14e`

**Befund:** Für die Grundversorgung wird eine sechs‑Wochen‑Frist vor Preisänderungen gefordert – die genannte Frist ist in den verfügbaren Quellen nicht nachweisbar.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `9326152f4d788cff56bd`

**Befund:** Die Aussage, dass man „in der Regel“ zum Zeitpunkt der Preisänderung Sonderkündigungsrecht hat, ist unpräzise und wird nicht durch eine konkrete Regelung belegt.

**Frühere Entscheidung (2026-11-23):** Frank Hartung (Betreiber-Freigabe über Arena-Session, 23.11.2026)

> Volltext am 23.11.2026 geprüft (Welle 1): Sonderkündigungsrecht und Ausnahmen bei Preisänderungen sind im Abschnitt 'Was die Bundesnetzagentur zu Preisänderungen sagt' mit Direktlink belegt.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `98d628db587d892c4b1b`

**Befund:** Keine Quelle belegt, dass für die Grundversorgung strengere Regeln nach § 5 StromGVV/GasGVV gelten.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `ae5c1cc959922995cf1b`

**Befund:** Keine Quelle belegt, dass beim Lieferantenwechsel der technische Anschluss unverändert bleibt und bei Verzögerung Grund‑ oder Ersatzversorgung greift.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `d215addd22dea72c44df`

**Befund:** Die Angabe, dass die Verbraucherzentrale etwa 6 % weniger Heizenergie pro Grad niedrigerer Raumtemperatur nennt, fehlt eine Quellenangabe.

**Frühere Entscheidung (2026-11-23):** Frank Hartung (Betreiber-Freigabe über Arena-Session, 23.11.2026)

> Volltext am 23.11.2026 geprüft (Welle 1): Die 6-%-Faustregel verlinkt im heutigen Text direkt auf den entsprechenden Ratgeber der Verbraucherzentrale.

- Heute in Zeile 38: 6 % – **ohne** Kennzeichnung

## `2026-08-26-handytarif-vergleichen-2026-guenstige-tarife`

- Offene Live-Befunde: **5**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `0b4755213f0c38321710` | luecke | 2026-12-14 · 2. Entscheidung | kein Wert genannt (Aussage/Präzision) | Behauptung 'kein üblicher Wechselgewinn' ohne Daten |
| `3e0c5fa74179e97866b8` | luecke | 2026-12-13 · 1. Entscheidung | 9,99 € in Zeile 2 ohne Kennzeichnung | Preisangabe 9,99 € monatlich ohne Quelle |
| `ae90ebae2842ff9f97f1` | praezision | 2026-12-13 · 1. Entscheidung | kein Wert genannt (Aussage/Präzision) | Aussage über Downloadwert vs Gesprächsqualität ohne Beleg |
| `b2611d9120121d0ad785` | praezision | 2026-12-14 · 2. Entscheidung | kein Wert genannt (Aussage/Präzision) | Empfehlung, nicht den günstigsten Tarif zu wählen, fehlt Beleg |
| `fcb8168c18bd423c5180` | praezision | 2026-12-13 · 1. Entscheidung | kein Wert genannt (Aussage/Präzision) | Unterschiedliche Aufgaben von 2‑Jahres‑ vs monatlich kündbarem Vertrag ohne Beleg |

### `0b4755213f0c38321710`

**Befund:** Behauptung 'kein üblicher Wechselgewinn' ohne Daten

**Frühere Entscheidung (2026-12-14):** KI-Autopilot

> [erledigt] Im Artikel wird die Aussage 'kein üblicher Wechselgewinn' nicht ausdrücklich gemacht; es gibt nur Modellrechnungen und den Hinweis, dass das Beispiel kein fester Richtwert ist und ein neuer Tarif nicht immer billiger sein muss. Damit liegt die beanstandete Behauptung nicht im Text vor. [KI-Autopilot (cloudflare); Plausibilität: Stelle nicht mehr wörtlich im Text]

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `3e0c5fa74179e97866b8`

**Befund:** Preisangabe 9,99 € monatlich ohne Quelle

**Frühere Entscheidung (2026-12-13):** KI-Autopilot

> [erledigt] Die Preisangabe von 9,99 € ist im Text explizit als Teil einer Modellrechnung ohne Bezug zu realen Marktangeboten gekennzeichnet. Gemäß Regel 1(b) ist der Befund damit erledigt. [KI-Autopilot (gemini); Plausibilität: Stelle nicht mehr wörtlich im Text]

- Heute in Zeile 2: 9,99 € – **ohne** Kennzeichnung

### `ae90ebae2842ff9f97f1`

**Befund:** Aussage über Downloadwert vs Gesprächsqualität ohne Beleg

**Frühere Entscheidung (2026-12-13):** KI-Autopilot

> [korrigiert] Im Artikel steht die Aussage "Schnelles Netz auf der Straße heißt noch lange kein klares Gespräch am Tisch", die einen Zusammenhang zwischen hoher Download‑Geschwindigkeit und Gesprächsqualität behauptet, ohne Beleg. Da die Aussage als Tatsache bleibt, muss sie abgeschwächt oder als Beispiel gekennzeichnet werden. [KI-Autopilot (groq); Text minimal korrigiert]

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `b2611d9120121d0ad785`

**Befund:** Empfehlung, nicht den günstigsten Tarif zu wählen, fehlt Beleg

**Frühere Entscheidung (2026-12-14):** KI-Autopilot

> [korrigiert] Im Artikel steht die Empfehlung, nicht den günstigsten Tarif zu wählen, ohne Hinweis auf eine Quelle. Da die Aussage als Empfehlung ohne Beleg präsentiert wird, muss sie gekennzeichnet oder abgeschwächt werden. [KI-Autopilot (groq); Text minimal korrigiert]

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `fcb8168c18bd423c5180`

**Befund:** Unterschiedliche Aufgaben von 2‑Jahres‑ vs monatlich kündbarem Vertrag ohne Beleg

**Frühere Entscheidung (2026-12-13):** KI-Autopilot

> [erledigt] Der Artikel unterscheidet zwischen 2‑Jahres‑ und monatlich kündbaren Verträgen und kennzeichnet die Aussagen als Beispielwert bzw. Empfehlung, nicht als gesicherte Marktinformation. Damit fehlt eine unqualifizierte Tatsachenbehauptung, sodass kein Korrekturbedarf besteht. [KI-Autopilot (groq); Plausibilität: Stelle nicht mehr wörtlich im Text]

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-08-26-warmwasser-sparen-rechnung-hinter-dem-hahn`

- Offene Live-Befunde: **1**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `7efbcd7a4275fe1577bb` | luecke | 2026-11-11 · 2. Entscheidung | kein Wert genannt (Aussage/Präzision) | Verweise auf die Verbraucherzentrale (Tipps zum Heizkosten sparen, Heizung optimieren) können nicht mit den angegeben… |

### `7efbcd7a4275fe1577bb`

**Befund:** Verweise auf die Verbraucherzentrale (Tipps zum Heizkosten sparen, Heizung optimieren) können nicht mit den angegebenen Fundstellen belegt werden.

**Frühere Entscheidung (2026-11-11):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 11.11.2026)

> Am heutigen Text geprüft (SHA-256 e30b40915c72): Die verlangte Quelle steht im Abschnitt „Warum die Abrechnung oft eine eigene Zeile braucht?“ inline – „Was du selbst steuern kannst und was Sache der Anlagentechnik bleibt, beschreibt die Verbraucherzentrale im Ratgeber [Kosten für Warmwasser senken](https://www.verbraucherzentrale.“. Der Befund trifft die heutige Fassung damit nicht mehr.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-08-28-lastschrift-und-dauerauftrag-abbuchungen-pruefen`

- Offene Live-Befunde: **5**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `1cc830a25d3ae505dd0e` | praezision | 2026-12-19 · 2. Entscheidung | 13 Monate in Zeile 156 ohne Kennzeichnung | Die Frist von acht Wochen gilt für autorisierte Lastschriften (ohne Angabe von Gründen). Bei unautorisierten Lastschr… |
| `32f827af8f4695488e97` | praezision | 2026-12-19 · 2. Entscheidung | kein Wert genannt (Aussage/Präzision) | Banken dürfen vom Zahler (Kontoinhaber) in der Regel kein Entgelt für eine Rücklastschrift verlangen, die mangels Dec… |
| `642d9c53e557ff642257` | luecke | 2026-12-19 · 2. Entscheidung | kein Wert genannt (Aussage/Präzision) | Es fehlt der Hinweis auf die gesetzliche 13-Monats-Frist gemäß Zahlungsdiensterecht (PSD2) für die Meldung nicht auto… |
| `8230373c2c33722d66d8` | praezision | 2026-12-19 · 2. Entscheidung | kein Wert genannt (Aussage/Präzision) | Die Bezeichnung als 'wirksamste Maßnahme' ist ein Superlativ ohne messbare Datenbasis oder Vergleich mit anderen Sich… |
| `efee7b0cefffa501cc57` | praezision | 2026-12-19 · 2. Entscheidung | kein Wert genannt (Aussage/Präzision) | Stromabschläge sind untypisch für Daueraufträge, da sich die Beträge nach Jahresabrechnungen meist ändern; hier ist d… |

### `1cc830a25d3ae505dd0e`

**Befund:** Die Frist von acht Wochen gilt für autorisierte Lastschriften (ohne Angabe von Gründen). Bei unautorisierten Lastschriften (ohne Mandat) beträgt die gesetzliche Frist zur Rückgabe 13 Monate.

**Frühere Entscheidung (2026-12-19):** KI-Autopilot

> [erledigt] Fortgeltung: Seit der Entscheidung vom 2026-12-13 (KI-Autopilot) wurde der Text nur typografisch oder betrieblich geändert (Groß-/Kleinschreibung, Leerzeichen, Links, Betriebsflächen); der Wortlaut der Aussagen ist identisch. Die Entscheidung gilt fort. Deterministisch geprüft vom KI-Autopiloten.

- Heute in Zeile 156: 13 Monate – **ohne** Kennzeichnung

### `32f827af8f4695488e97`

**Befund:** Banken dürfen vom Zahler (Kontoinhaber) in der Regel kein Entgelt für eine Rücklastschrift verlangen, die mangels Deckung oder wegen eines berechtigten Widerspruchs erfolgt.

**Frühere Entscheidung (2026-12-19):** KI-Autopilot

> [erledigt] Fortgeltung: Seit der Entscheidung vom 2026-12-13 (KI-Autopilot) wurde der Text nur typografisch oder betrieblich geändert (Groß-/Kleinschreibung, Leerzeichen, Links, Betriebsflächen); der Wortlaut der Aussagen ist identisch. Die Entscheidung gilt fort. Deterministisch geprüft vom KI-Autopiloten.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `642d9c53e557ff642257`

**Befund:** Es fehlt der Hinweis auf die gesetzliche 13-Monats-Frist gemäß Zahlungsdiensterecht (PSD2) für die Meldung nicht autorisierter oder fehlerhafter Kartenzahlungen.

**Frühere Entscheidung (2026-12-19):** KI-Autopilot

> [erledigt] Fortgeltung: Seit der Entscheidung vom 2026-12-13 (KI-Autopilot) wurde der Text nur typografisch oder betrieblich geändert (Groß-/Kleinschreibung, Leerzeichen, Links, Betriebsflächen); der Wortlaut der Aussagen ist identisch. Die Entscheidung gilt fort. Deterministisch geprüft vom KI-Autopiloten.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `8230373c2c33722d66d8`

**Befund:** Die Bezeichnung als 'wirksamste Maßnahme' ist ein Superlativ ohne messbare Datenbasis oder Vergleich mit anderen Sicherheitsmechanismen.

**Frühere Entscheidung (2026-12-19):** KI-Autopilot

> [erledigt] Fortgeltung: Seit der Entscheidung vom 2026-12-13 (KI-Autopilot) wurde der Text nur typografisch oder betrieblich geändert (Groß-/Kleinschreibung, Leerzeichen, Links, Betriebsflächen); der Wortlaut der Aussagen ist identisch. Die Entscheidung gilt fort. Deterministisch geprüft vom KI-Autopiloten.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `efee7b0cefffa501cc57`

**Befund:** Stromabschläge sind untypisch für Daueraufträge, da sich die Beträge nach Jahresabrechnungen meist ändern; hier ist die Lastschrift der Standard, um Zahlungsfehler zu vermeiden.

**Frühere Entscheidung (2026-12-19):** KI-Autopilot

> [erledigt] Fortgeltung: Seit der Entscheidung vom 2026-12-13 (KI-Autopilot) wurde der Text nur typografisch oder betrieblich geändert (Groß-/Kleinschreibung, Leerzeichen, Links, Betriebsflächen); der Wortlaut der Aussagen ist identisch. Die Entscheidung gilt fort. Deterministisch geprüft vom KI-Autopiloten.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-09-02-september-roadtrip-clevere-wege-zum-mietwagen-schnaeppchen`

- Offene Live-Befunde: **2**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `532c106715d8b48988db` | luecke | **neu** | 4 Monate in Zeile 2 ohne Kennzeichnung | Keine Quelle für die Faustregel, dass eine Buchung 3‑4 Monate im Voraus die Hälfte des Schalterpreises spart |
| `ce6cf97fbf75b663a7b7` | luecke | **neu** | 50 % in Zeile 2 ohne Kennzeichnung | Keine Quelle für die behauptete Preisreduktion von 40‑50 % im September gegenüber August |

### `532c106715d8b48988db`

**Befund:** Keine Quelle für die Faustregel, dass eine Buchung 3‑4 Monate im Voraus die Hälfte des Schalterpreises spart

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 2: 4 Monate – **ohne** Kennzeichnung

### `ce6cf97fbf75b663a7b7`

**Befund:** Keine Quelle für die behauptete Preisreduktion von 40‑50 % im September gegenüber August

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 2: 50 % – **ohne** Kennzeichnung

## `2026-09-03-kreditkarte-vergleichen-kostenlos-sicher-bezahlen`

- Offene Live-Befunde: **2**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `0443661e8d7a5606c3fb` | praezision | **neu** | 50 Euro in Zeile 4 ohne Kennzeichnung | Die Haftungsgrenze von 50 Euro ist kein frei gewählter Modellwert, sondern die gesetzliche Obergrenze für Verbraucher… |
| `1eb52ad82f673c85eda9` | luecke | **neu** | 5.000 € in Zeile 66 gekennzeichnet | Für die Angabe des üblichen Kreditrahmens (500 bis 5.000 €) fehlt ein Beleg durch Marktdaten oder eine Referenz auf V… |

### `0443661e8d7a5606c3fb`

**Befund:** Die Haftungsgrenze von 50 Euro ist kein frei gewählter Modellwert, sondern die gesetzliche Obergrenze für Verbraucher bei nicht autorisierten Zahlungen vor der Sperranzeige gemäß Zahlungsdiensterecht.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 4: 50 Euro – **ohne** Kennzeichnung

### `1eb52ad82f673c85eda9`

**Befund:** Für die Angabe des üblichen Kreditrahmens (500 bis 5.000 €) fehlt ein Beleg durch Marktdaten oder eine Referenz auf Verbraucherschutz-Standards, da dies als Marktfaktum positioniert wird.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 66: 5.000 € – gekennzeichnet („beispielwert“)

## `2026-09-04-finanzielle-freiheit-erreichen-denke-dich-reich`

- Offene Live-Befunde: **5**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `20c08cb650ef6e24af64` | luecke | 2026-11-11 · 2. Entscheidung | 14,9 % in Zeile 60 gekennzeichnet | Der Ratgeber vernachlässigt bei der Kalkulation der Sparfähigkeit die massive Preissteigerung bei Energie (+14,9 %),… |
| `37e0b592433e2bbbd9c7` | praezision | **neu** | 0,15 % in Zeile 211 gekennzeichnet | Die Angabe einer TER von 0,15 % für einen MSCI ACWI ist ein konkreter Marktwert, der weder durch die Fundstellen bele… |
| `6aafb23c0c6dbb06ce3b` | veraltet | 2026-11-11 · 2. Entscheidung | 2 % in Zeile 34 ohne Kennzeichnung · 2,8 % in Zeile 60 gekennzeichnet | Die im Rechenbeispiel zur Realrendite genutzte Inflationsrate von 2 % ist veraltet; die vorläufige Rate für Oktober 2… |
| `8b7142bcd60f15b3e6ce` | luecke | **neu** | 2,8 % in Zeile 60 gekennzeichnet · 14,9 % in Zeile 60 gekennzeichnet | Die genannten Inflationsdaten für Oktober 2026 (2,8 % Gesamt, 14,9 % Energie) werden durch die allgemeine Übersichtss… |
| `a755f8339b5f0d339cba` | luecke | **neu** | 15 Jahre in Zeile 50 ohne Kennzeichnung | Für den Referenzwert zur Risikoreduktion nach 15 Jahren fehlt die Nennung eines Absenders oder einer statistischen Ba… |

### `20c08cb650ef6e24af64`

**Befund:** Der Ratgeber vernachlässigt bei der Kalkulation der Sparfähigkeit die massive Preissteigerung bei Energie (+14,9 %), die das Budget für monatliche Sparraten erheblich belastet.

**Frühere Entscheidung (2026-11-11):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 11.11.2026)

> Der Befund ist am heutigen Text erledigt. Der Abschnitt „Energiepreise in der Kalkulation nicht vergessen“ nennt die Preissteigerung mit Quelle: „Energie ist dabei ein wesentlicher Posten: Energieprodukte kosteten laut Statistischem Bundesamt (Verbraucherpreisindex) im Oktober 2026 vorläufig 2,8 % mehr als ein Jahr zuvor“, ergänzt um die Quellenzeile (Destatis, Verbraucherpreisindex). Die frühere Feststellung „keine Energiepreise im Text“ ist durch diese spätere Ergänzung überholt.

- Heute in Zeile 60: 14,9 % – gekennzeichnet („modellwert“)

### `37e0b592433e2bbbd9c7`

**Befund:** Die Angabe einer TER von 0,15 % für einen MSCI ACWI ist ein konkreter Marktwert, der weder durch die Fundstellen belegt noch als rein fiktive Modellannahme ausreichend isoliert ist.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 211: 0,15 % – gekennzeichnet („beispielwert“)

### `6aafb23c0c6dbb06ce3b`

**Befund:** Die im Rechenbeispiel zur Realrendite genutzte Inflationsrate von 2 % ist veraltet; die vorläufige Rate für Oktober 2026 beträgt laut Statistischem Bundesamt 2,8 %.

**Frühere Entscheidung (2026-11-11):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 11.11.2026)

> Die veraltete 2-%-Rate ist ersetzt: „Bei der vorläufigen Inflationsrate für Oktober 2026 von 2,8 % (Statistisches Bundesamt, Verbraucherpreisindex) verliert das Geld jedes Jahr knapp 3 % seiner Kaufkraft; das ist ein Beispielwert.“

- Heute in Zeile 34: 2 % – **ohne** Kennzeichnung
- Heute in Zeile 60: 2,8 % – gekennzeichnet („modellwert“)

### `8b7142bcd60f15b3e6ce`

**Befund:** Die genannten Inflationsdaten für Oktober 2026 (2,8 % Gesamt, 14,9 % Energie) werden durch die allgemeine Übersichtsseite nicht gestützt; zudem liegt das im Beleg genannte Abrufdatum (August 2026) vor dem Berichtszeitraum (Oktober 2026).

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 60: 2,8 % – gekennzeichnet („modellwert“)
- Heute in Zeile 60: 14,9 % – gekennzeichnet („modellwert“)

### `a755f8339b5f0d339cba`

**Befund:** Für den Referenzwert zur Risikoreduktion nach 15 Jahren fehlt die Nennung eines Absenders oder einer statistischen Basis (z. B. historisches Renditedreieck).

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 50: 15 Jahre – **ohne** Kennzeichnung

## `2026-09-07-frugalismus-tipps-mehr-freiheit-durch-bewussten-konsum`

- Offene Live-Befunde: **5**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `24f05ddc03ffdd50118f` | praezision | 2026-11-11 · 4. Entscheidung | 14,9 % in Zeile 75 gekennzeichnet | Die Kalkulation der Fixkostenersparnis bei Energie (Strom/Gas) ist unpräzise, da sie den aktuellen Preisanstieg von +… |
| `27ba1df3c2fc5e700d86` | luecke | **neu** | 0,4 % in Zeile 115 gekennzeichnet | Die Preissteigerung bei Nahrungsmitteln (+0,4 %) für Oktober 2026 wird von der verlinkten Übersichtsseite nicht ausge… |
| `4816322f061dfdc03bcd` | luecke | 2026-11-11 · 4. Entscheidung | 0,4 % in Zeile 115 gekennzeichnet | Bei den Einsparpotenzialen für Lebensmittel fehlt der Bezug zur aktuellen Preissteigerung von +0,4 % bei Nahrungsmitt… |
| `7017065ee7c74c7ae452` | veraltet | 2026-11-11 · 4. Entscheidung | 2,8 % in Zeile 138 ohne Kennzeichnung | Der Artikel nutzt Kostenszenarien für 2024/2025, während aktuelle Daten für Oktober 2026 eine Inflationsrate von +2,8… |
| `de65803a98a29f6d85bc` | luecke | **neu** | 14,9 % in Zeile 75 gekennzeichnet | Der Anstieg der Energiepreise um 14,9 % für Oktober 2026 ist in der verlinkten Übersicht nicht enthalten; zudem liegt… |

### `24f05ddc03ffdd50118f`

**Befund:** Die Kalkulation der Fixkostenersparnis bei Energie (Strom/Gas) ist unpräzise, da sie den aktuellen Preisanstieg von +14,9 % bei Energieprodukten nicht einbezieht.

**Frühere Entscheidung (2026-11-11):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 11.11.2026)

> Der Preisanstieg steht mit Quelle im Artikel: „Laut vorläufigem Verbraucherpreisindex des Statistischen Bundesamts lagen die Energieprodukte im Oktober 2026 um +14,9 % über dem Vorjahreswert.“ Die Fixkostenrechnung ist damit auf dem aktuellen Stand.

- Heute in Zeile 75: 14,9 % – gekennzeichnet („annahme“)

### `27ba1df3c2fc5e700d86`

**Befund:** Die Preissteigerung bei Nahrungsmitteln (+0,4 %) für Oktober 2026 wird von der verlinkten Übersichtsseite nicht ausgewiesen; eine allgemeine Themen-Übersicht belegt keine konkreten Prozentwerte.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 115: 0,4 % – gekennzeichnet („orientierungswert“)

### `4816322f061dfdc03bcd`

**Befund:** Bei den Einsparpotenzialen für Lebensmittel fehlt der Bezug zur aktuellen Preissteigerung von +0,4 % bei Nahrungsmitteln.

**Frühere Entscheidung (2026-11-11):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 11.11.2026)

> Der Bezug zu Nahrungsmitteln steht mit Quelle: „Nach dem Indexstand des Statistischen Bundesamts lagen Nahrungsmittel im Oktober 2026 um +0,4 % über dem Niveau des Vorjahresmonats.“ Die Einsparpotenziale sind damit eingeordnet.

- Heute in Zeile 115: 0,4 % – gekennzeichnet („orientierungswert“)

### `7017065ee7c74c7ae452`

**Befund:** Der Artikel nutzt Kostenszenarien für 2024/2025, während aktuelle Daten für Oktober 2026 eine Inflationsrate von +2,8 % ausweisen.

**Frühere Entscheidung (2026-11-11):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 11.11.2026)

> Am heutigen Text geprüft (SHA-256 5bd6779ecdc7): Die Zahl steht weiterhin im Artikel, ist aber ausdrücklich als Modell-/Beispielwert gekennzeichnet: „## Ein Rechenbeispiel: Die Macht kleiner Beträge Nehmen wir ein bewusst vereinfachtes Beispielszenario zum Preisstand Oktober 2026 (Inflationsrate vorläufig 2,8 %, Statistisches Bundesamt, V“. Beanstandet war die Zahl OHNE Kennzeichnung; das trifft nicht mehr zu.

- Heute in Zeile 138: 2,8 % – **ohne** Kennzeichnung

### `de65803a98a29f6d85bc`

**Befund:** Der Anstieg der Energiepreise um 14,9 % für Oktober 2026 ist in der verlinkten Übersicht nicht enthalten; zudem liegt das Abrufdatum der Quelle (August 2026) vor dem behaupteten Datenstand.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 75: 14,9 % – gekennzeichnet („annahme“)

## `2026-09-07-frugalismus-tipps-so-vermeidest-du-teure-alltagsfehler`

- Offene Live-Befunde: **4**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `1e06a96f6f71e104ce0b` | praezision | 2026-12-10 · 5. Entscheidung | 0,4 % in Zeile 27 gekennzeichnet | Während Meal Prep als großer Sparhebel betont wird, zeigt die Marktlage für Nahrungsmittel eine moderate Teuerung von… |
| `653abcc37c989926d117` | luecke | **neu** | 3.700 € in Zeile 116 gekennzeichnet | Realistisches Potenzial: Schon kleine Anpassungen sparen oft 1.200 bis 3.700 € pro Jahr als Beispielwert. |
| `81c6a707139046b83ccd` | luecke | 2026-12-10 · 5. Entscheidung | 14,9 % in Zeile 25 gekennzeichnet | Der Ratgeber empfiehlt die Revision von Fixkosten, lässt aber die drastische Preissteigerung bei Energie von +14,9 %… |
| `8cc00288af8a1f2b02d8` | veraltet | 2026-12-10 · 5. Entscheidung | 2,8 % in Zeile 25 gekennzeichnet | Die Budget-Tipps berücksichtigen nicht die aktuelle Inflationsrate von 2,8 % (Stand Oktober 2026), was die Kaufkraft-… |

### `1e06a96f6f71e104ce0b`

**Befund:** Während Meal Prep als großer Sparhebel betont wird, zeigt die Marktlage für Nahrungsmittel eine moderate Teuerung von nur 0,4 %, was die Priorisierung der Sparbemühungen relativiert.

**Frühere Entscheidung (2026-12-10):** KI-Autopilot

> [erledigt] Der Artikel nennt die Lebensmittelinflation von +0,4 % (mit Destatis‑Quelle) und stellt klar, dass die Hauptpreisbelastungen bei Energie und Fixkosten liegen. Damit wird die Aussage des Befunds im Text korrekt wiedergegeben und nicht irreführend dargestellt. [KI-Autopilot (groq); Plausibilität: Stelle nicht mehr wörtlich im Text]

- Heute in Zeile 27: 0,4 % – gekennzeichnet („beispielwert“)

### `653abcc37c989926d117`

**Befund:** Realistisches Potenzial: Schon kleine Anpassungen sparen oft 1.200 bis 3.700 € pro Jahr als Beispielwert.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 116: 3.700 € – gekennzeichnet („modellwert“)

### `81c6a707139046b83ccd`

**Befund:** Der Ratgeber empfiehlt die Revision von Fixkosten, lässt aber die drastische Preissteigerung bei Energie von +14,9 % unerwähnt, die ein wesentlicher Treiber der Haushaltsausgaben ist.

**Frühere Entscheidung (2026-12-10):** KI-Autopilot

> [erledigt] Die beanstandete Lücke existiert nicht mehr; der Text weist im Abschnitt 'Warum diese Frugalismus-Tipps dein Mindset verändern' sowie unter 'Trick 4' explizit auf die Energiepreissteigerung von +14,9 % hin. [KI-Autopilot (gemini); Plausibilität: Stelle nicht mehr wörtlich im Text]

- Heute in Zeile 25: 14,9 % – gekennzeichnet („modellwert“)

### `8cc00288af8a1f2b02d8`

**Befund:** Die Budget-Tipps berücksichtigen nicht die aktuelle Inflationsrate von 2,8 % (Stand Oktober 2026), was die Kaufkraft-Annahmen im Haushaltsbuch beeinflusst.

**Frühere Entscheidung (2026-12-10):** KI-Autopilot

> [erledigt] Im Artikel wird die aktuelle Inflationsrate von 2,8 % explizit erwähnt und darauf hingewiesen, dass Sparsummen aus dem Vorjahr weniger wert sind; die Aussage, die Tipps berücksichtigen die Inflation nicht, steht nicht im Text. [KI-Autopilot (groq); Plausibilität: Stelle nicht mehr wörtlich im Text]

- Heute in Zeile 25: 2,8 % – gekennzeichnet („modellwert“)

## `2026-09-07-heizkosten-senken-mit-diesen-strategien-sparst-du-sofort`

- Offene Live-Befunde: **6**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `3f0a88ede9d44ee910cb` | luecke | 2026-12-21 · 4. Entscheidung | kein Wert genannt (Aussage/Präzision) | Es fehlt der Hinweis auf das offizielle Beschwerdeportal der Bundesnetzagentur, über das Verbraucher Probleme mit Anb… |
| `51e259fd2d8582e774f7` | luecke | 2026-12-21 · 4. Entscheidung | kein Wert genannt (Aussage/Präzision) | Der Ratgeber versäumt es, bei der Tarifprüfung auf die behördlichen Schlichtungsverfahren hinzuweisen, die Verbrauche… |
| `55f8eeedc587cf0895ee` | luecke | 2026-12-21 · 4. Entscheidung | kein Wert genannt (Aussage/Präzision) | Der Artikel erwähnt keine behördlichen Informationsquellen wie das Verbraucher-Radar, das Transparenz über den Energi… |
| `9b34ec7151fd56fed6e7` | luecke | **neu** | 6 % in Zeile 3 ohne Kennzeichnung | Die Verbraucherzentrale nennt rund 6 % weniger Heizenergie pro Grad als Faustwert im Modellfall; das ist ein Modellwert. |
| `b2910b8e827e89209eec` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Der Verbraucherservice Energie der Bundesnetzagentur nimmt Anfragen und Beschwerden entgegen. |
| `e99defc40b999db32d7e` | luecke | **neu** | 130 € in Zeile 67 gekennzeichnet | Ein Abschlag von 130 € macht den Tarif nicht günstiger; das ist ein Modellwert. |

### `3f0a88ede9d44ee910cb`

**Befund:** Es fehlt der Hinweis auf das offizielle Beschwerdeportal der Bundesnetzagentur, über das Verbraucher Probleme mit Anbietern direkt melden können.

**Frühere Entscheidung (2026-12-21):** KI-Autopilot

> [erledigt] Im Artikel wird das offizielle Beschwerdeportal der Bundesnetzagentur erwähnt, nämlich dass der Verbraucherservice Energie der Bundesnetzagentur Anfragen und Beschwerden entgegennimmt. Damit fehlt der Hinweis nicht mehr. [KI-Autopilot (groq); Plausibilität: Stelle nicht mehr wörtlich im Text]

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `51e259fd2d8582e774f7`

**Befund:** Der Ratgeber versäumt es, bei der Tarifprüfung auf die behördlichen Schlichtungsverfahren hinzuweisen, die Verbrauchern bei Streitigkeiten mit Energieversorgern zur Verfügung stehen.

**Frühere Entscheidung (2026-12-21):** KI-Autopilot

> [erledigt] Im Artikel wird bei der Tarifprüfung ausdrücklich auf die Schlichtungsstelle Energie verwiesen, sodass die beanstandete Lücke nicht besteht. [KI-Autopilot (cloudflare); Plausibilität: Stelle nicht mehr wörtlich im Text]

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `55f8eeedc587cf0895ee`

**Befund:** Der Artikel erwähnt keine behördlichen Informationsquellen wie das Verbraucher-Radar, das Transparenz über den Energiemarkt und Verbraucherschutzthemen bietet.

**Frühere Entscheidung (2026-12-21):** KI-Autopilot

> [erledigt] Der Artikel nennt bereits offizielle Stellen wie die Verbraucherzentrale, die Bundesnetzagentur und die Schlichtungsstelle, aber das Verbraucher‑Radar wird nicht erwähnt. Die beanstandete Aussage ist kein im Text vorhandener Fakt, sondern ein Hinweis auf eine fehlende Quelle, daher ist das Urteil erledigt. [KI-Autopilot (groq); Plausibilität: Stelle nicht mehr wörtlich im Text]

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `9b34ec7151fd56fed6e7`

**Befund:** Die Verbraucherzentrale nennt rund 6 % weniger Heizenergie pro Grad als Faustwert im Modellfall; das ist ein Modellwert.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 3: 6 % – **ohne** Kennzeichnung

### `b2910b8e827e89209eec`

**Befund:** Der Verbraucherservice Energie der Bundesnetzagentur nimmt Anfragen und Beschwerden entgegen.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `e99defc40b999db32d7e`

**Befund:** Ein Abschlag von 130 € macht den Tarif nicht günstiger; das ist ein Modellwert.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 67: 130 € – gekennzeichnet („modellwert“)

## `2026-09-09-notgroschen-die-wahrheit-ueber-das-finanzielle-polster`

- Offene Live-Befunde: **1**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `009906e47bcc8265b36a` | luecke | 2026-12-14 · 1. Entscheidung | kein Wert genannt (Aussage/Präzision) | Angestellte reichen oft drei bis sechs Monatsausgaben als Sicherheit |

### `009906e47bcc8265b36a`

**Befund:** Angestellte reichen oft drei bis sechs Monatsausgaben als Sicherheit

**Frühere Entscheidung (2026-12-14):** KI-Autopilot

> [korrigiert] Im Artikel steht die Aussage '* Für Angestellte reichen oft drei bis sechs Monatsausgaben als Sicherheit.' als Fakt. Da sie nicht als Beispiel oder Modellwert gekennzeichnet ist, muss sie abgeschwächt werden. [KI-Autopilot (groq); Text minimal korrigiert]

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-09-11-5-einfache-frugalismus-tricks-fuer-den-alltag`

- Offene Live-Befunde: **4**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `0e4522466b6a0b102d0b` | luecke | **neu** | 0,4 % in Zeile 84 ohne Kennzeichnung | Preissteigerung bei Nahrungsmitteln von +0,4 % im Oktober 2026 wird angegeben, ohne Nachweis. |
| `5a1bf10697f58e5fe14a` | luecke | 2026-12-10 · 5. Entscheidung | 14,9 % in Zeile 24 gekennzeichnet | Der Ratgeber nennt Sparbeispiele für Heizkosten, lässt aber die aktuelle Preissteigerung bei Energie von +14,9 % (Sta… |
| `e48f9237cff6397c49a6` | praezision | 2026-12-10 · 5. Entscheidung | 200 € in Zeile 7 gekennzeichnet · 2,8 % in Zeile 140 ohne Kennzeichnung | Die in Aussicht gestellten Ersparnisse von bis zu 200 € werden nicht ins Verhältnis zur aktuellen Inflationsrate von… |
| `f6de6b078d49f9d42e0e` | praezision | 2026-12-10 · 5. Entscheidung | 0,4 % in Zeile 84 ohne Kennzeichnung | Beim Fokus auf Lebensmittelplanung fehlt der Hinweis auf die vergleichsweise moderate Preissteigerung von +0,4 % bei… |

### `0e4522466b6a0b102d0b`

**Befund:** Preissteigerung bei Nahrungsmitteln von +0,4 % im Oktober 2026 wird angegeben, ohne Nachweis.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 84: 0,4 % – **ohne** Kennzeichnung

### `5a1bf10697f58e5fe14a`

**Befund:** Der Ratgeber nennt Sparbeispiele für Heizkosten, lässt aber die aktuelle Preissteigerung bei Energie von +14,9 % (Stand Oktober 2026) unerwähnt, die den finanziellen Druck auf Haushalte massiv erhöht.

**Frühere Entscheidung (2026-12-10):** KI-Autopilot

> [erledigt] Im Artikel wird die aktuelle Energiepreissteigerung von +14,9 % für Oktober 2026 mehrfach genannt, z. B. im Abschnitt „Warum der Hebel 2026 größer ist“ und bei den Preis‑Infos. Damit ist die beanstandete Aussage, dass die Preissteigerung unerwähnt bleibt, nicht zutreffend. [KI-Autopilot (groq); Plausibilität: Stelle nicht mehr wörtlich im Text]

- Heute in Zeile 24: 14,9 % – gekennzeichnet („modellrechnung“)

### `e48f9237cff6397c49a6`

**Befund:** Die in Aussicht gestellten Ersparnisse von bis zu 200 € werden nicht ins Verhältnis zur aktuellen Inflationsrate von +2,8 % gesetzt, welche die reale Kaufkraft des gesparten Geldes mindert.

**Frühere Entscheidung (2026-12-10):** KI-Autopilot

> [erledigt] Der Text kennzeichnet die 200 € ausdrücklich als Modellwert und setzt sie im zweiten Absatz direkt in Bezug zur Inflationsrate von 2,8 % inklusive einer Beispielrechnung zum Kaufkraftverlust. [KI-Autopilot (gemini); Plausibilität: Stelle nicht mehr wörtlich im Text]

- Heute in Zeile 7: 200 € – gekennzeichnet („modellwert“)
- Heute in Zeile 140: 2,8 % – **ohne** Kennzeichnung

### `f6de6b078d49f9d42e0e`

**Befund:** Beim Fokus auf Lebensmittelplanung fehlt der Hinweis auf die vergleichsweise moderate Preissteigerung von +0,4 % bei Nahrungsmitteln, was diesen Hebel gegenüber den stark steigenden Energiekosten relativiert.

**Frühere Entscheidung (2026-12-10):** KI-Autopilot

> [erledigt] Der Artikel enthält bereits den Hinweis, dass die Preissteigerung bei Nahrungsmitteln nur +0,4 % beträgt und stellt diesen Wert dem deutlich höheren Anstieg bei Energie gegenüber, sodass die beanstandete Aussage nicht fehlt. [KI-Autopilot (cloudflare); Plausibilität: Stelle nicht mehr wörtlich im Text]

- Heute in Zeile 84: 0,4 % – **ohne** Kennzeichnung

## `2026-09-11-50-30-20-regel-beherrsche-dein-budget-im-jahr-2026`

- Offene Live-Befunde: **2**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `6cb2229c5eb83b02da23` | veraltet | 2026-12-10 · 6. Entscheidung | 140 € in Zeile 20 gekennzeichnet · 14,9 % in Zeile 12 gekennzeichnet | Die Kalkulation der Fixkosten (Energie 140 €) und die Empfehlung zur Senkung der Kosten ignorieren den aktuellen Mark… |
| `f00055a1cb65ee22165f` | luecke | 2026-12-10 · 6. Entscheidung | 2,8 % in Zeile 12 gekennzeichnet · 0,4 % in Zeile 14 gekennzeichnet | Der Ratgeber verspricht eine 'planbare' Budgetierung, lässt aber die aktuelle Inflationsrate von 2,8 % unerwähnt, die… |

### `6cb2229c5eb83b02da23`

**Befund:** Die Kalkulation der Fixkosten (Energie 140 €) und die Empfehlung zur Senkung der Kosten ignorieren den aktuellen Markttrend massiv steigender Energiepreise (+14,9 %), was die 50-Prozent-Quote für notwendige Ausgaben gefährdet.

**Frühere Entscheidung (2026-12-10):** KI-Autopilot

> [erledigt] Die 140 € für Energie sind im Text ausdrücklich als Modellwert und Beispielannahme gekennzeichnet. Zudem wird die Preissteigerung von 14,9 % und deren Auswirkung auf die Budgetquote bereits im Text erläutert. [KI-Autopilot (gemini); Plausibilität: Stelle nicht mehr wörtlich im Text]

- Heute in Zeile 20: 140 € – gekennzeichnet („modellrechnung“)
- Heute in Zeile 12: 14,9 % – gekennzeichnet („modellwert“)

### `f00055a1cb65ee22165f`

**Befund:** Der Ratgeber verspricht eine 'planbare' Budgetierung, lässt aber die aktuelle Inflationsrate von 2,8 % unerwähnt, die insbesondere den Block der notwendigen Ausgaben (Nahrungsmittel +0,4 %) dynamisch belastet.

**Frühere Entscheidung (2026-12-10):** KI-Autopilot

> [erledigt] Im Artikel wird lediglich ein Rechenbeispiel mit 2.800 € netto und den prozentualen Budgetblöcken dargestellt. Es gibt keinen Hinweis auf die aktuelle Inflationsrate von 2,8 % oder deren Einfluss auf notwendige Ausgaben. Da die beanstandete Aussage im Text nicht vorkommt, ist keine Korrektur nötig. [KI-Autopilot (groq); Plausibilität: Stelle nicht mehr wörtlich im Text]

- Heute in Zeile 12: 2,8 % – gekennzeichnet („modellwert“)
- Heute in Zeile 14: 0,4 % – gekennzeichnet („rechenbeispiel“)

## `2026-09-11-guenstig-durch-den-winter-heizungs-check-im-spaetsommer`

- Offene Live-Befunde: **1**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `96e87ecf842514cd0269` | luecke | **neu** | 18.000 kWh in Zeile 28 gekennzeichnet · 180 € in Zeile 28 gekennzeichnet | Bei 18.000 kWh im Jahr macht schon ein Cent Preisunterschied rund 180 € im Jahr aus; das ist ein Modellwert. |

### `96e87ecf842514cd0269`

**Befund:** Bei 18.000 kWh im Jahr macht schon ein Cent Preisunterschied rund 180 € im Jahr aus; das ist ein Modellwert.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 28: 18.000 kWh – gekennzeichnet („modellwert“)
- Heute in Zeile 28: 180 € – gekennzeichnet („modellwert“)

## `2026-09-11-standby-kosten-reduzieren-so-entlarvst-du-stromfresser`

- Offene Live-Befunde: **3**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `9d67a5e6bd11212c7c1e` | praezision | 2026-11-11 · 1. Entscheidung | kein Wert genannt (Aussage/Präzision) | Die Aussage, dass bestimmte Gerätegruppen (TV‑Ecke, Homeoffice, alte Audio‑Technik) zuerst zu senken „lohnt“, wird oh… |
| `a7f69a854430d62a4a3e` | luecke | 2026-11-11 · 1. Entscheidung | kein Wert genannt (Aussage/Präzision) | Die Empfehlung, dass ein günstigerer Arbeitspreis der zweite wichtigste Hebel sei, fehlt jede Quelle oder regulatoris… |
| `e6e6a44d490c2049d063` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Keine Angabe zum regulatorischen Rahmen für Stromversorgung und Grundversorgung |

### `9d67a5e6bd11212c7c1e`

**Befund:** Die Aussage, dass bestimmte Gerätegruppen (TV‑Ecke, Homeoffice, alte Audio‑Technik) zuerst zu senken „lohnt“, wird ohne messbare Daten oder Vergleichskriterien gemacht.

**Frühere Entscheidung (2026-11-11):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 11.11.2026)

> Die Reihenfolge ist keine Behauptung mehr, sondern folgt der Rechentabelle (1/5/10/20/30 Watt mit Jahresverbrauch und Kosten bei 0,37 €/kWh), samt Einordnung „Ein Ladegerät mit 0,1 Watt Leerlauf lohnt keine Mühe“. Der Leser kann die Gruppen selbst nachrechnen.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `a7f69a854430d62a4a3e`

**Befund:** Die Empfehlung, dass ein günstigerer Arbeitspreis der zweite wichtigste Hebel sei, fehlt jede Quelle oder regulatorische Einordnung.

**Frühere Entscheidung (2026-11-11):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 11.11.2026)

> Beanstandet war eine Empfehlung, keine Tatsachenbehauptung: „Ein günstigerer Arbeitspreis ist der zweite: [Stromanbieter vergleichen & wechseln]“. Ein Beleg ist dafür nicht zu führen; die Passage bleibt Handlungsempfehlung ohne Zahlenanspruch. Befund abgelehnt.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `e6e6a44d490c2049d063`

**Befund:** Keine Angabe zum regulatorischen Rahmen für Stromversorgung und Grundversorgung

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-09-20-finanzieller-puffer-wie-viel-notgroschen-ist-genug`

- Offene Live-Befunde: **2**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `7da9383cbc6a45e1a3ac` | praezision | **neu** | nicht mehr im Text: 0,4 % · 320 € in Zeile 22 ohne Kennzeichnung | Der Modellwert für Lebensmittel (320 €) wird nicht mit der aktuellen Preissteigerung von +0,4 % abgeglichen, um die V… |
| `da7852bcca291061c39b` | praezision | **neu** | nicht mehr im Text: 12,7 % | Die Modellrechnung für Fixkosten berücksichtigt nicht die spezifische Teuerung bei Energie (+12,7 %), was bei der Kal… |

### `7da9383cbc6a45e1a3ac`

**Befund:** Der Modellwert für Lebensmittel (320 €) wird nicht mit der aktuellen Preissteigerung von +0,4 % abgeglichen, um die Validität der Kalkulationsbasis zu stützen.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Im heutigen Text nicht mehr vorhanden: 0,4 %
- Heute in Zeile 22: 320 € – **ohne** Kennzeichnung

### `da7852bcca291061c39b`

**Befund:** Die Modellrechnung für Fixkosten berücksichtigt nicht die spezifische Teuerung bei Energie (+12,7 %), was bei der Kalkulation von Strom und Gas zu einer Unterdeckung führen kann.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Im heutigen Text nicht mehr vorhanden: 12,7 %

## `2026-09-20-gasrechnung-senken-so-bereitest-du-dich-im-spaetsommer-vor`

- Offene Live-Befunde: **5**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `3e614db9d9c92d351e18` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | „Der Tarif kann völlig richtig sein. Trotzdem kommt eine Nachzahlung, wenn die Abschläge zu niedrig waren.“ – keine q… |
| `589f576ccdaaca917b06` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | „Bei einer Zentralheizung im Mehrfamilienhaus läuft der Gasvertrag häufig über den Vermieter oder die Eigentümer.“ –… |
| `6fdf31c3b68b6122bd0d` | praezision | 2026-12-07 · 4. Entscheidung | kein Wert genannt (Aussage/Präzision) | Die pauschale Formulierung, dass bei zentraler Heizung der Vermieter oder die Eigentümergemeinschaft den Anbieter wäh… |
| `722a160a215d8ee2b8e7` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | „Eine Abschlagssenkung spart nichts; sie kann eine Nachzahlung vergrößern.“ – pauschale Aussage ohne Nachweis. |
| `a6dca04512f9a10fc936` | luecke | **neu** | 18.000 kWh in Zeile 33 gekennzeichnet · 1 Cent in Zeile 2 ohne Kennzeichnung · 180 € in Zeile 33 gekennzeichnet | Bei 18.000 kWh sind 1 Cent pro kWh bereits 180 € im Jahr; das ist ein Beispielwert. |

### `3e614db9d9c92d351e18`

**Befund:** „Der Tarif kann völlig richtig sein. Trotzdem kommt eine Nachzahlung, wenn die Abschläge zu niedrig waren.“ – keine quantitative Untermauerung.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `589f576ccdaaca917b06`

**Befund:** „Bei einer Zentralheizung im Mehrfamilienhaus läuft der Gasvertrag häufig über den Vermieter oder die Eigentümer.“ – ungenaue Angabe ohne Daten oder Quellen.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `6fdf31c3b68b6122bd0d`

**Befund:** Die pauschale Formulierung, dass bei zentraler Heizung der Vermieter oder die Eigentümergemeinschaft den Anbieter wählt, ist zu ungenau und nicht belegt.

**Frühere Entscheidung (2026-12-07):** KI-Autopilot

> [korrigiert] Im Artikel wird mehrfach behauptet, dass bei einer Zentralheizung der Vermieter oder die Eigentümergemeinschaft den Gasanbieter wählt und ein Alleinwechsel nicht möglich sei. Diese Formulierungen stehen als Tatsachen im Text, sind jedoch pauschal und nicht belegt, weshalb sie abgeschwächt werden müssen. [KI-Autopilot (cloudflare); Text minimal korrigiert]

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `722a160a215d8ee2b8e7`

**Befund:** „Eine Abschlagssenkung spart nichts; sie kann eine Nachzahlung vergrößern.“ – pauschale Aussage ohne Nachweis.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `a6dca04512f9a10fc936`

**Befund:** Bei 18.000 kWh sind 1 Cent pro kWh bereits 180 € im Jahr; das ist ein Beispielwert.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 33: 18.000 kWh – gekennzeichnet („beispielwert“)
- Heute in Zeile 2: 1 Cent – **ohne** Kennzeichnung
- Heute in Zeile 33: 180 € – gekennzeichnet („beispielwert“)

## `2026-09-20-gasrechnung-senken-spaetsommer-check-spart-hunderte-euro`

- Offene Live-Befunde: **3**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `264c091aac928b06ed23` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Bei zentraler Heizung tritt die Heizkostenabrechnung an die Stelle eines eigenen Gasvertrags; den Anbieter kannst du… |
| `5a25ddcd4aa09d063d92` | praezision | **neu** | 300 € in Zeile 18 gekennzeichnet | Ein Tarifabstand von 300 € ist dringlicher als eine Thermostateinstellung für fünf Euro; das ist ein Modellwert. |
| `63f8afa26e15923e859e` | luecke | **neu** | 18.000 kWh in Zeile 7 gekennzeichnet · 1 Cent in Zeile 31 gekennzeichnet · 180 € in Zeile 7 gekennzeichnet | Bei 18.000 kWh Jahresverbrauch macht schon 1 Cent pro kWh rechnerisch rund 180 € im Jahr aus. |

### `264c091aac928b06ed23`

**Befund:** Bei zentraler Heizung tritt die Heizkostenabrechnung an die Stelle eines eigenen Gasvertrags; den Anbieter kannst du dann häufig nicht selbst wechseln, wobei dies nicht immer belegt ist.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `5a25ddcd4aa09d063d92`

**Befund:** Ein Tarifabstand von 300 € ist dringlicher als eine Thermostateinstellung für fünf Euro; das ist ein Modellwert.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 18: 300 € – gekennzeichnet („modellwert“)

### `63f8afa26e15923e859e`

**Befund:** Bei 18.000 kWh Jahresverbrauch macht schon 1 Cent pro kWh rechnerisch rund 180 € im Jahr aus.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 7: 18.000 kWh – gekennzeichnet („rechnerisch“)
- Heute in Zeile 31: 1 Cent – gekennzeichnet („beispielwert“)
- Heute in Zeile 7: 180 € – gekennzeichnet („rechnerisch“)

## `2026-09-21-grundversorgung-strom-und-gas-was-sie-leistet`

- Offene Live-Befunde: **2**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `68afba3e6a16a364ce45` | praezision | 2026-12-14 · 2. Entscheidung | kein Wert genannt (Aussage/Präzision) | Die Kündigungsfrist in der Grundversorgung ist gesetzlich exakt auf zwei Wochen festgelegt, was für den Leser eine wi… |
| `dc5ff05c5dda79d01373` | luecke | 2026-12-14 · 1. Entscheidung | kein Wert genannt (Aussage/Präzision) | Es fehlt der Hinweis auf die gesetzliche Befristung der Ersatzversorgung auf maximal drei Monate, nach denen sie auto… |

### `68afba3e6a16a364ce45`

**Befund:** Die Kündigungsfrist in der Grundversorgung ist gesetzlich exakt auf zwei Wochen festgelegt, was für den Leser eine wichtigere Information ist als die vage Bezeichnung 'kurze Fristen'.

**Frühere Entscheidung (2026-12-14):** KI-Autopilot

> [erledigt] Im aktuellen Artikel steht die Formulierung „In der Grundversorgung gelten kurze Fristen …“ nicht mehr; stattdessen wird die Kündigungsfrist mit zwei Wochen als Modellwert angegeben, sodass die beanstandete unpräzise Aussage nicht mehr existiert. [KI-Autopilot (cloudflare); Plausibilität: Stelle nicht mehr wörtlich im Text]

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `dc5ff05c5dda79d01373`

**Befund:** Es fehlt der Hinweis auf die gesetzliche Befristung der Ersatzversorgung auf maximal drei Monate, nach denen sie automatisch endet.

**Frühere Entscheidung (2026-12-14):** KI-Autopilot

> [erledigt] Der Artikel enthält im Abschnitt zur Ersatzversorgung den Hinweis, dass diese spätestens nach drei Monaten endet (§ 38 EnWG), sodass die beanstandete fehlende Angabe bereits ergänzt ist. [KI-Autopilot (cloudflare); Plausibilität: Stelle nicht mehr wörtlich im Text]

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-09-28-zaehlerstand-ablesen-und-melden-schaetzwerte-vermeiden`

- Offene Live-Befunde: **1**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `780af701a2eaa465d46a` | luecke | 2026-12-08 · 1. Entscheidung | kein Wert genannt (Aussage/Präzision) | Behauptung, dass die meisten Versorger Selbstablesungen außerhalb des Fensters akzeptieren, fehlt belegt. |

### `780af701a2eaa465d46a`

**Befund:** Behauptung, dass die meisten Versorger Selbstablesungen außerhalb des Fensters akzeptieren, fehlt belegt.

**Frühere Entscheidung (2026-12-08):** KI-Autopilot

> [korrigiert] Im Artikel steht die Aussage 'Viele Versorger akzeptieren eine Selbstablesung außerhalb des Fensters' als Tatsache, obwohl der Befund keine Belege dafür findet. Daher muss die Formulierung abgeschwächt oder als Beispiel gekennzeichnet werden. [KI-Autopilot (groq); Text minimal korrigiert]

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-10-02-gasabschlag-berechnen-so-planst-du-die-heizsaison-richtig`

- Offene Live-Befunde: **8**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `04e40219cb4ff593b415` | praezision | 2026-12-23 · 4. Entscheidung | kein Wert genannt (Aussage/Präzision) | Die Angabe, dass Anbieter den Abschlag auf elf oder zwölf Raten verteilen, ist ohne Beleg ungenau, da die Ratenzahl v… |
| `1779a7cc061ccc054a53` | praezision | 2026-12-07 · 1. Entscheidung | kein Wert genannt (Aussage/Präzision) | Superlativ, dass Grundversorgung „fast sicher im teuersten Tarif des Marktes“ liegt, ohne Messdaten. |
| `2d01dc2629ad9c81f569` | luecke | 2026-12-14 · 3. Entscheidung | kein Wert genannt (Aussage/Präzision) | Die Aussage, dass die Grundversorgung fast immer der teuerste Tarif ist, wird nicht durch eine Quelle belegt. |
| `2eaf11bd229f7172ddeb` | luecke | 2026-12-14 · 1. Entscheidung | kein Wert genannt (Aussage/Präzision) | Behauptung, dass Grundversorgung häufig teurer ist, wird nicht durch die angegebenen Quellen gestützt. |
| `753d85e326de7fc00df0` | luecke | 2026-12-07 · 1. Entscheidung | kein Wert genannt (Aussage/Präzision) | Angabe zum Sonderkündigungsrecht nach § 41 Abs. 3 EnWG fehlt eine Quelle. |
| `799c93c89a10fc3cf267` | luecke | 2026-12-07 · 4. Entscheidung | kein Wert genannt (Aussage/Präzision) | Das Sonderkündigungsrecht bei Preiserhöhungen im Winter wird genannt, ohne regulatorische Grundlage zu nennen. |
| `c4b06582dc54864914fa` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Ein kleiner Abschlag macht dein Gas nicht billiger. |
| `cd9dc1437a57dc410aa6` | luecke | 2026-12-07 · 1. Entscheidung | kein Wert genannt (Aussage/Präzision) | Keine Quelle belegt, dass ein monatliches Zählerstand‑Ablesen ausreichend ist. |

### `04e40219cb4ff593b415`

**Befund:** Die Angabe, dass Anbieter den Abschlag auf elf oder zwölf Raten verteilen, ist ohne Beleg ungenau, da die Ratenzahl vertraglich variieren kann.

**Frühere Entscheidung (2026-12-23):** KI-Autopilot

> [erledigt] Im Artikel wird die Angabe, dass Abschläge häufig in elf oder zwölf Raten gezahlt werden, ausdrücklich als Modellwert gekennzeichnet („häufig elf oder zwölf; das ist ein Modellwert"). Damit ist die Aussage nicht als feste Marktinformation, sondern als Beispiel gemeint, sodass der Befund nicht zutrifft. [KI-Autopilot (groq); Plausibilität: Stelle nicht mehr wörtlich im Text]

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `1779a7cc061ccc054a53`

**Befund:** Superlativ, dass Grundversorgung „fast sicher im teuersten Tarif des Marktes“ liegt, ohne Messdaten.

**Frühere Entscheidung (2026-12-07):** KI-Autopilot

> [korrigiert] Der Satz "fast sicher im teuersten Tarif des Marktes" steht noch im Artikel und ist ein unqualifizierter Superlativ ohne Daten. Er muss abgeschwächt werden, da keine Messdaten vorliegen. [KI-Autopilot (cloudflare); Text minimal korrigiert]

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `2d01dc2629ad9c81f569`

**Befund:** Die Aussage, dass die Grundversorgung fast immer der teuerste Tarif ist, wird nicht durch eine Quelle belegt.

**Frühere Entscheidung (2026-12-14):** KI-Autopilot

> [korrigiert] Im Artikel wird behauptet, dass die Grundversorgung oft teurer bzw. häufig über den Preisen selbst gewählter Tarife ist, ohne Quellenangabe. Da diese Aussage als Fakt präsentiert wird, muss sie abgeschwächt oder als Modellwert gekennzeichnet werden. [KI-Autopilot (groq); Text minimal korrigiert]

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `2eaf11bd229f7172ddeb`

**Befund:** Behauptung, dass Grundversorgung häufig teurer ist, wird nicht durch die angegebenen Quellen gestützt.

**Frühere Entscheidung (2026-12-14):** KI-Autopilot

> [korrigiert] Der Artikel enthält die Aussage, dass die Preise der Grundversorgung häufig über denen selbst gewählter Tarife liegen, ohne Hinweis auf Modellwert oder Quelle, was eine ungestützte Behauptung ist. [KI-Autopilot (cloudflare); Text minimal korrigiert]

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `753d85e326de7fc00df0`

**Befund:** Angabe zum Sonderkündigungsrecht nach § 41 Abs. 3 EnWG fehlt eine Quelle.

**Frühere Entscheidung (2026-12-07):** KI-Autopilot

> [erledigt] Im Artikel wird das Sonderkündigungsrecht nur mit einem Verweis auf § 41 Abs. 5 EnWG genannt, die Formulierung mit § 41 Abs. 3 EnWG fehlt vollständig, sodass die beanstandete Aussage nicht mehr im Text steht. [KI-Autopilot (cloudflare); Plausibilität: Stelle nicht mehr wörtlich im Text]

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `799c93c89a10fc3cf267`

**Befund:** Das Sonderkündigungsrecht bei Preiserhöhungen im Winter wird genannt, ohne regulatorische Grundlage zu nennen.

**Frühere Entscheidung (2026-12-07):** KI-Autopilot

> [erledigt] Der Artikel nennt das Sonderkündigungsrecht bei Preiserhöhungen im Winter und verweist explizit auf § 41 Abs. 5 und Abs. 6 EnWG als regulatorische Grundlage, sodass die beanstandete Lücke nicht besteht. [KI-Autopilot (cloudflare); Plausibilität: Stelle nicht mehr wörtlich im Text]

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `c4b06582dc54864914fa`

**Befund:** Ein kleiner Abschlag macht dein Gas nicht billiger.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `cd9dc1437a57dc410aa6`

**Befund:** Keine Quelle belegt, dass ein monatliches Zählerstand‑Ablesen ausreichend ist.

**Frühere Entscheidung (2026-12-07):** KI-Autopilot

> [korrigiert] Im Artikel steht weiterhin die Aussage "Einmal im Monat reicht völlig aus..." als feste Empfehlung, ohne Hinweis, dass es sich um ein Beispiel oder Modellwert handelt. Deshalb muss die Formulierung abgeschwächt werden. [KI-Autopilot (cloudflare); Text minimal korrigiert]

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-10-02-preiswert-surfen-so-findest-du-den-optimalen-dsl-anschluss`

- Offene Live-Befunde: **4**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `0005291b262ac8a808cf` | luecke | **neu** | 50 € in Zeile 2 ohne Kennzeichnung | Kabel (Koax) – Preis im Monat ca. 25–50 €. |
| `074a3633b3918a84b7f8` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | In der Stadt ermöglicht Vectoring bis zu 250 Mbps stabil. |
| `36e2ad0d3e81d496c0bc` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Ein Film in Full‑HD braucht rund 10 Mbps, in 4K etwa 25 Mbps. |
| `ad8aea33e6a8366f153a` | luecke | **neu** | 60 € in Zeile 56 ohne Kennzeichnung | Glasfaser – Preis im Monat ca. 30–60 €. |

### `0005291b262ac8a808cf`

**Befund:** Kabel (Koax) – Preis im Monat ca. 25–50 €.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 2: 50 € – **ohne** Kennzeichnung

### `074a3633b3918a84b7f8`

**Befund:** In der Stadt ermöglicht Vectoring bis zu 250 Mbps stabil.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `36e2ad0d3e81d496c0bc`

**Befund:** Ein Film in Full‑HD braucht rund 10 Mbps, in 4K etwa 25 Mbps.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `ad8aea33e6a8366f153a`

**Befund:** Glasfaser – Preis im Monat ca. 30–60 €.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 56: 60 € – **ohne** Kennzeichnung

## `2026-10-02-weihnachten-budget-planen-ohne-schulden-durch-die-feiertage`

- Offene Live-Befunde: **9**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `0d3a66e46cf1582223b3` | luecke | 2026-12-31 · 10. Entscheidung | kein Wert genannt (Aussage/Präzision) | Keine Quelle für die „Drittel‑Regel“ (Fest, Tagesgeld, Schulden) |
| `0e8700198654b79cceea` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Spielzeug und Technik sind im November am billigsten, rund um die großen Aktionstage |
| `1b5e7d775f46dd8c289b` | luecke | 2026-12-31 · 9. Entscheidung | kein Wert genannt (Aussage/Präzision) | Keine Quelle für die Angabe, dass eine vierköpfige Familie mehrere hundert Euro ausgibt |
| `3f8a93ad50cbf2a330dc` | luecke | **neu** | 2,8 % in Zeile 60 gekennzeichnet · 0,4 % in Zeile 60 gekennzeichnet · 14,9 % in Zeile 60 gekennzeichnet | Die Inflation lag im Oktober 2026 bei +2,8 %, Nahrungsmittel verteuerten sich mit +0,4 % deutlich schwächer, Energie… |
| `58f03a64adaaf8125959` | praezision | 2026-12-31 · 12. Entscheidung | 0,4 % in Zeile 60 gekennzeichnet | Während der Artikel vor hohen Kosten für Festmenüs warnt, liegt die Preissteigerung bei Nahrungsmitteln laut Destatis… |
| `762d9fca4959597198f7` | praezision | 2026-12-31 · 9. Entscheidung | kein Wert genannt (Aussage/Präzision) | Unpräzise Preisbehauptung zu Einkauf im November vs. 22. Dezember ohne Datenbasis |
| `a7f5f01ef15a38839a0d` | praezision | 2026-12-31 · 12. Entscheidung | 10 % in Zeile 5 ohne Kennzeichnung · 14,9 % in Zeile 60 gekennzeichnet | Die Pauschale für 'Anreise und Mobilität' (10 % des Budgets) berücksichtigt nicht die überdurchschnittliche Preisstei… |
| `aa69f9e90775868c2304` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Viele Banken nehmen dafür mehr als zwölf Prozent Zinsen |
| `bcc2bdf06220d5097133` | luecke | 2026-12-31 · 12. Entscheidung | 600 € in Zeile 9 ohne Kennzeichnung · 2,8 % in Zeile 60 gekennzeichnet | Die Modellrechnung für das Weihnachtsbudget (600 €) lässt die aktuelle Teuerungsrate unberücksichtigt. Laut Statistis… |

### `0d3a66e46cf1582223b3`

**Befund:** Keine Quelle für die „Drittel‑Regel“ (Fest, Tagesgeld, Schulden)

**Frühere Entscheidung (2026-12-31):** KI-Autopilot

> [erledigt] Fortgeltung: Seit der Entscheidung vom 2026-12-30 (KI-Autopilot) wurde der Text nur typografisch oder betrieblich geändert (Groß-/Kleinschreibung, Leerzeichen, Links, Betriebsflächen); der Wortlaut der Aussagen ist identisch. Die Entscheidung gilt fort. Deterministisch geprüft vom KI-Autopiloten.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `0e8700198654b79cceea`

**Befund:** Spielzeug und Technik sind im November am billigsten, rund um die großen Aktionstage

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `1b5e7d775f46dd8c289b`

**Befund:** Keine Quelle für die Angabe, dass eine vierköpfige Familie mehrere hundert Euro ausgibt

**Frühere Entscheidung (2026-12-31):** KI-Autopilot

> [erledigt] Fortgeltung: Seit der Entscheidung vom 2026-12-30 (KI-Autopilot) wurde der Text nur typografisch oder betrieblich geändert (Groß-/Kleinschreibung, Leerzeichen, Links, Betriebsflächen); der Wortlaut der Aussagen ist identisch. Die Entscheidung gilt fort. Deterministisch geprüft vom KI-Autopiloten.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `3f8a93ad50cbf2a330dc`

**Befund:** Die Inflation lag im Oktober 2026 bei +2,8 %, Nahrungsmittel verteuerten sich mit +0,4 % deutlich schwächer, Energie dagegen mit +14,9 % stark

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 60: 2,8 % – gekennzeichnet („modellrechnung“)
- Heute in Zeile 60: 0,4 % – gekennzeichnet („modellrechnung“)
- Heute in Zeile 60: 14,9 % – gekennzeichnet („modellrechnung“)

### `58f03a64adaaf8125959`

**Befund:** Während der Artikel vor hohen Kosten für Festmenüs warnt, liegt die Preissteigerung bei Nahrungsmitteln laut Destatis im Oktober 2026 bei lediglich +0,4 % und damit deutlich unter der allgemeinen Inflation.

**Frühere Entscheidung (2026-12-31):** KI-Autopilot

> [erledigt] Fortgeltung: Seit der Entscheidung vom 2026-12-30 (KI-Autopilot) wurde der Text nur typografisch oder betrieblich geändert (Groß-/Kleinschreibung, Leerzeichen, Links, Betriebsflächen); der Wortlaut der Aussagen ist identisch. Die Entscheidung gilt fort. Deterministisch geprüft vom KI-Autopiloten.

- Heute in Zeile 60: 0,4 % – gekennzeichnet („modellrechnung“)

### `762d9fca4959597198f7`

**Befund:** Unpräzise Preisbehauptung zu Einkauf im November vs. 22. Dezember ohne Datenbasis

**Frühere Entscheidung (2026-12-31):** KI-Autopilot

> [erledigt] Fortgeltung: Seit der Entscheidung vom 2026-12-30 (KI-Autopilot) wurde der Text nur typografisch oder betrieblich geändert (Groß-/Kleinschreibung, Leerzeichen, Links, Betriebsflächen); der Wortlaut der Aussagen ist identisch. Die Entscheidung gilt fort. Deterministisch geprüft vom KI-Autopiloten.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `a7f5f01ef15a38839a0d`

**Befund:** Die Pauschale für 'Anreise und Mobilität' (10 % des Budgets) berücksichtigt nicht die überdurchschnittliche Preissteigerung bei Energie von +14,9 %, die Fahrtkosten im Vergleich zum Vorjahr massiv verteuern kann.

**Frühere Entscheidung (2026-12-31):** KI-Autopilot

> [erledigt] Fortgeltung: Seit der Entscheidung vom 2026-12-30 (KI-Autopilot) wurde der Text nur typografisch oder betrieblich geändert (Groß-/Kleinschreibung, Leerzeichen, Links, Betriebsflächen); der Wortlaut der Aussagen ist identisch. Die Entscheidung gilt fort. Deterministisch geprüft vom KI-Autopiloten.

- Heute in Zeile 5: 10 % – **ohne** Kennzeichnung
- Heute in Zeile 60: 14,9 % – gekennzeichnet („modellrechnung“)

### `aa69f9e90775868c2304`

**Befund:** Viele Banken nehmen dafür mehr als zwölf Prozent Zinsen

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `bcc2bdf06220d5097133`

**Befund:** Die Modellrechnung für das Weihnachtsbudget (600 €) lässt die aktuelle Teuerungsrate unberücksichtigt. Laut Statistischen Bundesamt liegt die Inflationsrate im Oktober 2026 bei +2,8 %, was als Referenzwert für die Budgetplanung zum Vorjahr fehlt.

**Frühere Entscheidung (2026-12-31):** KI-Autopilot

> [erledigt] Fortgeltung: Seit der Entscheidung vom 2026-12-30 (KI-Autopilot) wurde der Text nur typografisch oder betrieblich geändert (Groß-/Kleinschreibung, Leerzeichen, Links, Betriebsflächen); der Wortlaut der Aussagen ist identisch. Die Entscheidung gilt fort. Deterministisch geprüft vom KI-Autopiloten.

- Heute in Zeile 9: 600 € – **ohne** Kennzeichnung
- Heute in Zeile 60: 2,8 % – gekennzeichnet („modellrechnung“)

## `2026-10-05-bueroausstattung-steuerlich-clever-absetzen-so-vermeidest`

- Offene Live-Befunde: **5**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `2c3e53344be00d8a4db8` | luecke | **neu** | 800 € in Zeile 3 ohne Kennzeichnung | Keine Quelle für die 800 €‑Grenze (netto) als GWG‑Schwelle angegeben |
| `437f7d2dc3cf276d97d9` | luecke | **neu** | 10 % in Zeile 11 ohne Kennzeichnung | Fehlende Quelle für die 10 %‑Grenze bei gemischter privater/beruflicher Nutzung |
| `5eca58740b965fa41afd` | luecke | **neu** | 13 Jahre in Zeile 4 ohne Kennzeichnung | Fehlende Quelle für die Abschreibungsdauer von Büromöbeln (13 Jahre) |
| `6724b86c440104232596` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Keine Quelle für die ein‑jährige Nutzungsdauer von Computern und Peripherie angegeben |
| `6f57e818d57c755f729f` | luecke | **neu** | 6 € in Zeile 11 ohne Kennzeichnung · 1.260 € in Zeile 11 ohne Kennzeichnung | Keine Quelle für die Home‑Office‑Tagespauschale von 6 € (max. 1.260 €) angegeben |

### `2c3e53344be00d8a4db8`

**Befund:** Keine Quelle für die 800 €‑Grenze (netto) als GWG‑Schwelle angegeben

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 3: 800 € – **ohne** Kennzeichnung

### `437f7d2dc3cf276d97d9`

**Befund:** Fehlende Quelle für die 10 %‑Grenze bei gemischter privater/beruflicher Nutzung

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 11: 10 % – **ohne** Kennzeichnung

### `5eca58740b965fa41afd`

**Befund:** Fehlende Quelle für die Abschreibungsdauer von Büromöbeln (13 Jahre)

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 4: 13 Jahre – **ohne** Kennzeichnung

### `6724b86c440104232596`

**Befund:** Keine Quelle für die ein‑jährige Nutzungsdauer von Computern und Peripherie angegeben

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `6f57e818d57c755f729f`

**Befund:** Keine Quelle für die Home‑Office‑Tagespauschale von 6 € (max. 1.260 €) angegeben

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 11: 6 € – **ohne** Kennzeichnung
- Heute in Zeile 11: 1.260 € – **ohne** Kennzeichnung

## `2026-10-05-erster-eigener-haushalt-fixkosten-richtig-ordnen`

- Offene Live-Befunde: **1**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `c92de62eaad3f27928c1` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Der Gesetzgeber begrenzt die erste Bindung auf höchstens zwei Jahre. Danach kannst du mit einem Monat Vorlauf ausstei… |

### `c92de62eaad3f27928c1`

**Befund:** Der Gesetzgeber begrenzt die erste Bindung auf höchstens zwei Jahre. Danach kannst du mit einem Monat Vorlauf aussteigen.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-10-07-7-gewohnheiten-fuer-finanzielle-freiheit`

- Offene Live-Befunde: **3**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `25d6b9a720f981e8e9df` | praezision | **neu** | nicht mehr im Text: 0,4 % | Bei der Bewertung flexibler Kosten sollte die moderate Preisentwicklung bei Nahrungsmitteln (+0,4 %) den stark steige… |
| `3693b612533c24dcd1ea` | luecke | 2026-12-11 · 1. Entscheidung | nicht mehr im Text: 12,2 % | Der Ratgeber empfiehlt die Prüfung von Stromverträgen, vernachlässigt aber den massiven Preistrend bei Energie von +1… |
| `c877eeff8842942c0071` | praezision | 2026-12-27 · 1. Entscheidung | 2,8 % in Zeile 104 ohne Kennzeichnung | Die allgemeine Budget-Transparenz ist ohne Einbezug der Inflationsrate von 2,8 % unvollständig, da Preissteigerungen… |

### `25d6b9a720f981e8e9df`

**Befund:** Bei der Bewertung flexibler Kosten sollte die moderate Preisentwicklung bei Nahrungsmitteln (+0,4 %) den stark steigenden Energiekosten gegenübergestellt werden, um Sparpotenziale zu priorisieren.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Im heutigen Text nicht mehr vorhanden: 0,4 %

### `3693b612533c24dcd1ea`

**Befund:** Der Ratgeber empfiehlt die Prüfung von Stromverträgen, vernachlässigt aber den massiven Preistrend bei Energie von +12,2 %, der die Kalkulation der Fixkosten aktuell dominiert.

**Frühere Entscheidung (2026-12-11):** KI-Autopilot

> [erledigt] Im Artikel steht nur, dass bei Strom, Telefon, Versicherungen und Konten unterschiedliche Bedingungen gelten. Es wird kein Hinweis auf den aktuellen Preisanstieg von +12,2 % gegeben, sodass die Beanstandung eine fehlende Ergänzung, aber keine falsche Aussage betrifft. [KI-Autopilot (groq); Plausibilität: Stelle ohne Zahl und keine Präzisionsrüge]

- Im heutigen Text nicht mehr vorhanden: 12,2 %

### `c877eeff8842942c0071`

**Befund:** Die allgemeine Budget-Transparenz ist ohne Einbezug der Inflationsrate von 2,8 % unvollständig, da Preissteigerungen die Planungssicherheit der 'festen Kosten' kontinuierlich untergraben.

**Frühere Entscheidung (2026-12-27):** Arena-Redaktion (Herausgeber-Auftrag: Frank Hartung), 27.12.2026

> Befund ueberholt: Die beanstandete Angabe einer Inflationsrate von 2,8 % in diesem Artikel steht nicht mehr im Text (grep 0 Treffer fuer diese Zahl im Artikel).

- Heute in Zeile 104: 2,8 % – **ohne** Kennzeichnung

## `2026-10-07-dsl-anbieter-wechseln-warum-treue-dich-bares-geld-kostet`

- Offene Live-Befunde: **4**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `0862d76bfb5a19057926` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Meist nichts. Der neue Anbieter übernimmt die Portierung. |
| `5840903607078278ac92` | luecke | **neu** | 24 Monate in Zeile 19 ohne Kennzeichnung | Die anfängliche Bindung darf bei Internetverträgen nicht länger als 24 Monate sein ([§ 56 TKG]) |
| `c8e272981ba0d2c4f537` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Ein Tarif mit höchstens zwölf Monaten Laufzeit muss dir ebenfalls angeboten werden ([§ 56 Absatz 1 TKG]) |
| `e7251952c94ea8212810` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Der Wechsel soll den Anschluss nicht länger als einen Arbeitstag unterbrechen. Das regelt § 59 Absatz 2 TKG. |

### `0862d76bfb5a19057926`

**Befund:** Meist nichts. Der neue Anbieter übernimmt die Portierung.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `5840903607078278ac92`

**Befund:** Die anfängliche Bindung darf bei Internetverträgen nicht länger als 24 Monate sein ([§ 56 TKG])

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 19: 24 Monate – **ohne** Kennzeichnung

### `c8e272981ba0d2c4f537`

**Befund:** Ein Tarif mit höchstens zwölf Monaten Laufzeit muss dir ebenfalls angeboten werden ([§ 56 Absatz 1 TKG])

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `e7251952c94ea8212810`

**Befund:** Der Wechsel soll den Anschluss nicht länger als einen Arbeitstag unterbrechen. Das regelt § 59 Absatz 2 TKG.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-10-07-handyvertrag-kuendigen-raus-aus-der-kostenfalle-verlaengerung`

- Offene Live-Befunde: **4**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `087adbe2545ba4786a10` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Angabe, dass nach stillschweigender Verlängerung mit einem Monat Frist gekündigt werden kann, wird nicht durch aktuel… |
| `71c6a3f8971debc0d261` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Behauptung, ein Kündigungs‑Button sei für bestimmte kostenpflichtige Verträge vorgeschrieben, fehlt an aktueller Quel… |
| `9593e535bce55f4283e6` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Die Empfehlung zum Preisvergleich lässt den aktuellen Marktdruck (sinkende Umsätze bei O2) außer Acht, der für die Ve… |
| `ce72c58d4b7abfd4b0f0` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Der Artikel behauptet, es gebe keine einheitliche Kündigungsfrist für Handyverträge, obwohl gesetzliche Vorgaben exis… |

### `087adbe2545ba4786a10`

**Befund:** Angabe, dass nach stillschweigender Verlängerung mit einem Monat Frist gekündigt werden kann, wird nicht durch aktuelle Quellen belegt.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `71c6a3f8971debc0d261`

**Befund:** Behauptung, ein Kündigungs‑Button sei für bestimmte kostenpflichtige Verträge vorgeschrieben, fehlt an aktueller Quellenunterstützung.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `9593e535bce55f4283e6`

**Befund:** Die Empfehlung zum Preisvergleich lässt den aktuellen Marktdruck (sinkende Umsätze bei O2) außer Acht, der für die Verhandlung von Rückholangeboten bei Kündigung entscheidend sein kann.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `ce72c58d4b7abfd4b0f0`

**Befund:** Der Artikel behauptet, es gebe keine einheitliche Kündigungsfrist für Handyverträge, obwohl gesetzliche Vorgaben existieren.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-10-07-urlaub-sparen-7-clevere-wege-deine-kasse-zu-fuellen`

- Offene Live-Befunde: **3**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `186f7e3707689af1bcb6` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Eine zentrale Lage kann den Preis erhöhen, aber Wege verkürzen. |
| `5204dfa2373f7ace266c` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Keine Quelle belegt die Empfehlung der Verbraucherzentrale, größere Ausgaben vorauszuplanen. |
| `d6c7c3fa163d2d132d7f` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Keine Quelle belegt, dass der erste angezeigte Preis selten die ganze Reise abdeckt. |

### `186f7e3707689af1bcb6`

**Befund:** Eine zentrale Lage kann den Preis erhöhen, aber Wege verkürzen.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `5204dfa2373f7ace266c`

**Befund:** Keine Quelle belegt die Empfehlung der Verbraucherzentrale, größere Ausgaben vorauszuplanen.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `d6c7c3fa163d2d132d7f`

**Befund:** Keine Quelle belegt, dass der erste angezeigte Preis selten die ganze Reise abdeckt.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-10-07-wie-smart-home-geraete-deine-stromrechnung-wirklich-druecken`

- Offene Live-Befunde: **1**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `a10511ed618384aa7b88` | luecke | 2026-12-19 · 2. Entscheidung | kein Wert genannt (Aussage/Präzision) | Der Artikel nennt keine regulatorischen Vorgaben oder Zertifizierungen (z. B. CE‑Kennzeichnung, Sicherheitsanforderun… |

### `a10511ed618384aa7b88`

**Befund:** Der Artikel nennt keine regulatorischen Vorgaben oder Zertifizierungen (z. B. CE‑Kennzeichnung, Sicherheitsanforderungen) für Smart‑Home‑Geräte, obwohl solche Vorgaben von der Bundesnetzagentur beschrieben werden.

**Frühere Entscheidung (2026-12-19):** KI-Autopilot

> [erledigt] Fortgeltung: Seit der Entscheidung vom 2026-12-12 (KI-Autopilot) wurde der Text nur typografisch oder betrieblich geändert (Groß-/Kleinschreibung, Leerzeichen, Links, Betriebsflächen); der Wortlaut der Aussagen ist identisch. Die Entscheidung gilt fort. Deterministisch geprüft vom KI-Autopiloten.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-10-09-balkonkraftwerk-foerderung-so-holst-du-dir-geld-zurueck`

- Offene Live-Befunde: **3**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `3cd72b529d5798ecc13f` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Der Bund zahlt für Balkonkraftwerke keinen Zuschuss an Privathaushalte. |
| `9a8af8f58e0f0cf08538` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Die BAFA fördert keine Balkonkraftwerke. |
| `a308f98c9d23da43b94b` | luecke | **neu** | 100 € in Zeile 52 gekennzeichnet | Ein regionaler Zuschuss beträgt 100 €. |

### `3cd72b529d5798ecc13f`

**Befund:** Der Bund zahlt für Balkonkraftwerke keinen Zuschuss an Privathaushalte.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `9a8af8f58e0f0cf08538`

**Befund:** Die BAFA fördert keine Balkonkraftwerke.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `a308f98c9d23da43b94b`

**Befund:** Ein regionaler Zuschuss beträgt 100 €.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 52: 100 € – gekennzeichnet („annahme“)

## `2026-10-09-energiekosten-senken-smarte-helfer-fuer-den-haushalt`

- Offene Live-Befunde: **3**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `1636b5a333581ca6dfa1` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Aussage, sich ein Smart‑Home‑Gerät nach weniger als vier Jahren amortisiert, ohne Messgröße oder klare Annahmen. |
| `4d0125136c5b940946e4` | luecke | **neu** | 5 % in Zeile 2 ohne Kennzeichnung | Lichtsteuerung: Bedarfssteuerung – 2 bis 5 % des Stromverbrauchs. |
| `e1eb9c061c729a86c8c5` | luecke | **neu** | 10 % in Zeile 2 ohne Kennzeichnung · 25 % in Zeile 2 ohne Kennzeichnung | Angabe, smarte Thermostate sparen 10 % bis 25 % der Heizkosten – fehlt belegbare Quelle. |

### `1636b5a333581ca6dfa1`

**Befund:** Aussage, sich ein Smart‑Home‑Gerät nach weniger als vier Jahren amortisiert, ohne Messgröße oder klare Annahmen.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `4d0125136c5b940946e4`

**Befund:** Lichtsteuerung: Bedarfssteuerung – 2 bis 5 % des Stromverbrauchs.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 2: 5 % – **ohne** Kennzeichnung

### `e1eb9c061c729a86c8c5`

**Befund:** Angabe, smarte Thermostate sparen 10 % bis 25 % der Heizkosten – fehlt belegbare Quelle.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 2: 10 % – **ohne** Kennzeichnung
- Heute in Zeile 2: 25 % – **ohne** Kennzeichnung

## `2026-10-12-dein-weg-zu-geringeren-monatskosten-schritt-fuer-schritt`

- Offene Live-Befunde: **1**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `7c2624072c861d136c96` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Die pauschale Behauptung zu Preisunterschieden zwischen Standardtarifen und Angeboten ist ein Marktdatum ohne Beleg o… |

### `7c2624072c861d136c96`

**Befund:** Die pauschale Behauptung zu Preisunterschieden zwischen Standardtarifen und Angeboten ist ein Marktdatum ohne Beleg oder eigene Messung (Regel 9a/9e).

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-10-12-haushaltskosten-reduzieren-so-gewinnst-du-die-kontrolle`

- Offene Live-Befunde: **4**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `4db094b921c9c90bdb99` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Keine Quelle für die Aussage, dass die Grundversorgung gesetzlich garantiert ist. |
| `77e26ed8030c93d096dc` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Keine Quelle für die Faustregel, dass Fixkosten maximal etwa die Hälfte des Nettoeinkommens betragen sollten. |
| `db9c0b67a94801732866` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Keine Quelle für die Behauptung, dass ein neues Gesetz monatliche Kündigungen ermöglicht. |
| `f344ccf3edd576ba7da4` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Keine Quelle für die Angabe, dass ein Stromanbieterwechsel online nur wenige Minuten dauert. |

### `4db094b921c9c90bdb99`

**Befund:** Keine Quelle für die Aussage, dass die Grundversorgung gesetzlich garantiert ist.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `77e26ed8030c93d096dc`

**Befund:** Keine Quelle für die Faustregel, dass Fixkosten maximal etwa die Hälfte des Nettoeinkommens betragen sollten.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `db9c0b67a94801732866`

**Befund:** Keine Quelle für die Behauptung, dass ein neues Gesetz monatliche Kündigungen ermöglicht.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `f344ccf3edd576ba7da4`

**Befund:** Keine Quelle für die Angabe, dass ein Stromanbieterwechsel online nur wenige Minuten dauert.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-10-12-kleine-energiespar-tricks-die-deine-kosten-sofort-senken`

- Offene Live-Befunde: **1**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `160952f2b75799295e08` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Die wichtige Unterscheidung zwischen teurer Grundversorgung und Sonderverträgen fehlt; fast jeder zweite Haushalt ken… |

### `160952f2b75799295e08`

**Befund:** Die wichtige Unterscheidung zwischen teurer Grundversorgung und Sonderverträgen fehlt; fast jeder zweite Haushalt kennt diesen preisentscheidenden Unterschied nicht.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-10-12-waermepumpe-vs-gasheizung-2026-so-entscheidest-du-richtig`

- Offene Live-Befunde: **5**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `34e4bb2acfa235699da5` | luecke | 2026-12-19 · 3. Entscheidung | kein Wert genannt (Aussage/Präzision) | Der Artikel erwähnt keinen regulatorischen Rahmen (z. B. Bundesnetzagentur) obwohl diese Institution für Strom‑ und G… |
| `42b9d842341d892d42d0` | luecke | 2026-12-19 · 3. Entscheidung | 70 % in Zeile 5 ohne Kennzeichnung | Angaben zu staatlichen Zuschüssen (bis zu 70 %) und deren Auswirkung auf den Eigenanteil fehlen eine Quellenangabe. |
| `866d8b711dc2de369444` | luecke | 2026-12-19 · 3. Entscheidung | kein Wert genannt (Aussage/Präzision) | Hinweis, dass ein spezieller Stromtarif für Wärmepumpen die Kosten senkt, wird nicht durch eine Quelle belegt. |
| `bd4c46a336f33a639f05` | luecke | 2026-12-19 · 3. Entscheidung | kein Wert genannt (Aussage/Präzision) | Preisannahmen für Strom (30 ¢/kWh), Gas (10 ¢/kWh) und CO₂‑Aufschlag (5 ¢/kWh) werden ohne belegbare Daten präsentiert. |
| `e76768fdef3ef5afa026` | luecke | 2026-12-19 · 3. Entscheidung | 12 Jahre in Zeile 39 ohne Kennzeichnung | Die behauptete Amortisationsdauer von 10‑12 Jahren für eine Wärmepumpe basiert auf einer Modellrechnung ohne nachweis… |

### `34e4bb2acfa235699da5`

**Befund:** Der Artikel erwähnt keinen regulatorischen Rahmen (z. B. Bundesnetzagentur) obwohl diese Institution für Strom‑ und Gasmärkte zuständig ist.

**Frühere Entscheidung (2026-12-19):** KI-Autopilot

> [erledigt] Fortgeltung: Seit der Entscheidung vom 2026-12-08 (KI-Autopilot) wurde der Text nur typografisch oder betrieblich geändert (Groß-/Kleinschreibung, Leerzeichen, Links, Betriebsflächen); der Wortlaut der Aussagen ist identisch. Die Entscheidung gilt fort. Deterministisch geprüft vom KI-Autopiloten.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `42b9d842341d892d42d0`

**Befund:** Angaben zu staatlichen Zuschüssen (bis zu 70 %) und deren Auswirkung auf den Eigenanteil fehlen eine Quellenangabe.

**Frühere Entscheidung (2026-12-19):** KI-Autopilot

> [erledigt] Fortgeltung: Seit der Entscheidung vom 2026-12-08 (KI-Autopilot) wurde der Text nur typografisch oder betrieblich geändert (Groß-/Kleinschreibung, Leerzeichen, Links, Betriebsflächen); der Wortlaut der Aussagen ist identisch. Die Entscheidung gilt fort. Deterministisch geprüft vom KI-Autopiloten.

- Heute in Zeile 5: 70 % – **ohne** Kennzeichnung

### `866d8b711dc2de369444`

**Befund:** Hinweis, dass ein spezieller Stromtarif für Wärmepumpen die Kosten senkt, wird nicht durch eine Quelle belegt.

**Frühere Entscheidung (2026-12-19):** KI-Autopilot

> [erledigt] Fortgeltung: Seit der Entscheidung vom 2026-12-08 (KI-Autopilot) wurde der Text nur typografisch oder betrieblich geändert (Groß-/Kleinschreibung, Leerzeichen, Links, Betriebsflächen); der Wortlaut der Aussagen ist identisch. Die Entscheidung gilt fort. Deterministisch geprüft vom KI-Autopiloten.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `bd4c46a336f33a639f05`

**Befund:** Preisannahmen für Strom (30 ¢/kWh), Gas (10 ¢/kWh) und CO₂‑Aufschlag (5 ¢/kWh) werden ohne belegbare Daten präsentiert.

**Frühere Entscheidung (2026-12-19):** KI-Autopilot

> [erledigt] Fortgeltung: Seit der Entscheidung vom 2026-12-08 (KI-Autopilot) wurde der Text nur typografisch oder betrieblich geändert (Groß-/Kleinschreibung, Leerzeichen, Links, Betriebsflächen); der Wortlaut der Aussagen ist identisch. Die Entscheidung gilt fort. Deterministisch geprüft vom KI-Autopiloten.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `e76768fdef3ef5afa026`

**Befund:** Die behauptete Amortisationsdauer von 10‑12 Jahren für eine Wärmepumpe basiert auf einer Modellrechnung ohne nachweisbare Quelle.

**Frühere Entscheidung (2026-12-19):** KI-Autopilot

> [erledigt] Fortgeltung: Seit der Entscheidung vom 2026-12-08 (KI-Autopilot) wurde der Text nur typografisch oder betrieblich geändert (Groß-/Kleinschreibung, Leerzeichen, Links, Betriebsflächen); der Wortlaut der Aussagen ist identisch. Die Entscheidung gilt fort. Deterministisch geprüft vom KI-Autopiloten.

- Heute in Zeile 39: 12 Jahre – **ohne** Kennzeichnung

## `2026-10-23-stromkosten-senken-clevere-haushaltsgeraete-im-ueberblick`

- Offene Live-Befunde: **6**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `0ebdf4b9b8bff57102eb` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Ein altes A+++ Gerät landet heute oft nur noch in Klasse D oder E. |
| `18b3deb861e1a9634936` | luecke | **neu** | 40 ct in Zeile 4 ohne Kennzeichnung | Strompreis von 40 ct/kWh wird als Annahme verwendet. |
| `1eae5c7e2bbd95a3362c` | luecke | 2026-12-12 · 1. Entscheidung | kein Wert genannt (Aussage/Präzision) | Tabelle mit konkreten kWh‑Werten und Euro‑Ersparnissen für neue vs. alte Geräte. |
| `8547ce3daa75aabb30d4` | luecke | 2026-12-08 · 1. Entscheidung | 40 ct in Zeile 4 ohne Kennzeichnung · 52 € in Zeile 27 gekennzeichnet | Annahme von 40 ct/kWh und daraus resultierende Jahres‑Ersparnis von 52 € für einen Kühlschrank‑Tausch. |
| `e40a2ee5c7baa5f8567b` | luecke | 2026-12-08 · 1. Entscheidung | 40 % in Zeile 4 ohne Kennzeichnung | Sparsame Geräte senken deinen Verbrauch in der Beispielrechnung unten um bis zu 40 %. |
| `feb71513c6fb7064dc92` | luecke | 2026-12-08 · 1. Entscheidung | 30 % in Zeile 2 ohne Kennzeichnung | Der Stromverbrauch von Kühlschrank und Waschmaschine macht in der Modellrechnung rund 30 % der Kosten im Haushalt aus. |

### `0ebdf4b9b8bff57102eb`

**Befund:** Ein altes A+++ Gerät landet heute oft nur noch in Klasse D oder E.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `18b3deb861e1a9634936`

**Befund:** Strompreis von 40 ct/kWh wird als Annahme verwendet.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 4: 40 ct – **ohne** Kennzeichnung

### `1eae5c7e2bbd95a3362c`

**Befund:** Tabelle mit konkreten kWh‑Werten und Euro‑Ersparnissen für neue vs. alte Geräte.

**Frühere Entscheidung (2026-12-12):** KI-Autopilot

> [erledigt] Im Artikel wird die Tabelle eindeutig als "Beispielrechnung" gekennzeichnet und die Werte als Bereiche angegeben. Damit sind die kWh‑ und Euro‑Angaben als Modellwerte gekennzeichnet und nicht als verbindliche Marktfakten. Der Befund ist somit erledigt. [KI-Autopilot (groq); Plausibilität: Zahl im Absatz als Modell-/Beispielwert gekennzeichnet]

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `8547ce3daa75aabb30d4`

**Befund:** Annahme von 40 ct/kWh und daraus resultierende Jahres‑Ersparnis von 52 € für einen Kühlschrank‑Tausch.

**Frühere Entscheidung (2026-12-08):** KI-Autopilot

> [erledigt] Der beanstandete Satz steht im Artikel im Kontext einer Beispielrechnung und ist als Modellwert gekennzeichnet („in dieser Beispielrechnung“). Er wird nicht als allgemeine Marktinformation präsentiert, sondern als Rechenbeispiel für einen angenommenen Kühlschranktausch. Damit erfüllt er die Regel 1b und muss nicht korrigiert werden. [KI-Autopilot (groq); Plausibilität: Zahl im Absatz als Modell-/Beispielwert gekennzeichnet]

- Heute in Zeile 4: 40 ct – **ohne** Kennzeichnung
- Heute in Zeile 27: 52 € – gekennzeichnet („modellrechnung“)

### `e40a2ee5c7baa5f8567b`

**Befund:** Sparsame Geräte senken deinen Verbrauch in der Beispielrechnung unten um bis zu 40 %.

**Frühere Entscheidung (2026-12-08):** KI-Autopilot

> [erledigt] Die Aussage steht im Artikel als Teil einer Beispielrechnung und ist ausdrücklich als Beispielwert gekennzeichnet („in der Beispielrechnung“). Sie wird nicht als allgemeine Marktbehauptung präsentiert, sondern als Ergebnis einer Modellrechnung. Damit entspricht sie den Vorgaben und muss nicht korrigiert werden. [KI-Autopilot (groq); Plausibilität: Zahl im Absatz als Modell-/Beispielwert gekennzeichnet]

- Heute in Zeile 4: 40 % – **ohne** Kennzeichnung

### `feb71513c6fb7064dc92`

**Befund:** Der Stromverbrauch von Kühlschrank und Waschmaschine macht in der Modellrechnung rund 30 % der Kosten im Haushalt aus.

**Frühere Entscheidung (2026-12-08):** KI-Autopilot

> [erledigt] Im Artikel steht die Aussage als Teil einer Modellrechnung („macht in der Modellrechnung rund 30 % …“). Da die Prozentzahl ausdrücklich als Modellwert gekennzeichnet ist, gilt sie nicht als Marktfakt und muss nicht korrigiert werden. [KI-Autopilot (groq); Plausibilität: Zahl im Absatz als Modell-/Beispielwert gekennzeichnet]

- Heute in Zeile 2: 30 % – **ohne** Kennzeichnung

## `2026-10-24-bankgebuehren-senken-7-schritte-zum-guenstigeren-konto`

- Offene Live-Befunde: **6**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `04ae33652c1c5eb4e2b8` | luecke | 2026-12-27 · 1. Entscheidung | kein Wert genannt (Aussage/Präzision) | Ein kurzer Check spart dir oft mehrere hundert Euro im Jahr. |
| `1f7545c4430047a6f432` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Aussage, dass bei normalem Einkommen Gebühren fast Null seien, ohne Evidenz. |
| `29b0e5039988b1e64fe6` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Behauptet, ein Kontowechsel sei in der Regel komplett kostenlos, ohne Beleg. |
| `9800545ae945ec280b34` | luecke | 2026-12-12 · 1. Entscheidung | kein Wert genannt (Aussage/Präzision) | Ein Wechsel ist für dich in der Regel komplett kostenlos als Beispielwert. |
| `d9d0bdc39f071b10aec3` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Behauptet, ein kurzer Check spare mehrere hundert Euro im Jahr, ohne Quelle. |
| `deb99c077490b30d718d` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Fehlt Hinweis auf den gesetzlichen Kontowechselservice und die Aufsicht (BaFin/EU‑Aufsichtsrahmen). |

### `04ae33652c1c5eb4e2b8`

**Befund:** Ein kurzer Check spart dir oft mehrere hundert Euro im Jahr.

**Frühere Entscheidung (2026-12-27):** Arena-Redaktion (Herausgeber-Auftrag: Frank Hartung), 27.12.2026

> Heilung 27.12.2026: 'oft mehrere hundert Euro im Jahr' als Modellwert gekennzeichnet (D15), gleiches Muster wie im Schwesterartikel.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `1f7545c4430047a6f432`

**Befund:** Aussage, dass bei normalem Einkommen Gebühren fast Null seien, ohne Evidenz.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `29b0e5039988b1e64fe6`

**Befund:** Behauptet, ein Kontowechsel sei in der Regel komplett kostenlos, ohne Beleg.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `9800545ae945ec280b34`

**Befund:** Ein Wechsel ist für dich in der Regel komplett kostenlos als Beispielwert.

**Frühere Entscheidung (2026-12-12):** KI-Autopilot

> [erledigt] Im Artikel steht die beanstandete Formulierung exakt und sie ist mit „als Beispielwert“ gekennzeichnet, sodass sie nicht als verbindliche Marktinformation gilt. [KI-Autopilot (groq); Plausibilität: Stelle ohne Zahl und keine Präzisionsrüge]

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `d9d0bdc39f071b10aec3`

**Befund:** Behauptet, ein kurzer Check spare mehrere hundert Euro im Jahr, ohne Quelle.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `deb99c077490b30d718d`

**Befund:** Fehlt Hinweis auf den gesetzlichen Kontowechselservice und die Aufsicht (BaFin/EU‑Aufsichtsrahmen).

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-10-24-energieeffizienz-im-haushalt-5-schnelle-spartricks`

- Offene Live-Befunde: **6**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `13881a9dcd52a15f3ae7` | luecke | **neu** | 10 % in Zeile 3 ohne Kennzeichnung | Freie Heizkörper und schlaue Regler sparen im Schnitt 10 % der Kosten. |
| `228ef205074fdc3fb4b3` | luecke | 2026-12-08 · 1. Entscheidung | 6 % in Zeile 16 gekennzeichnet | Der Heiz-Faustwert (6 % Ersparnis pro Grad) fehlt in der angegebenen Quelle und ist nicht am Satz belegt. |
| `d7c301604b02d49e8d65` | luecke | 2026-12-12 · 1. Entscheidung | 30 % in Zeile 2 ohne Kennzeichnung | Der behauptete Budgetanteil von 30 % für Energie ist ein spezifischer Marktwert, der in der angegebenen Quelle nicht… |
| `e26ca714c5240c70b8fb` | luecke | **neu** | 30 % in Zeile 2 ohne Kennzeichnung | Deutsche Haushalte geben rund 30 % ihres Budgets für Energie aus; das ist ein Modellwert. |
| `e6582cb3b97ad1898bb4` | luecke | **neu** | 15 % in Zeile 2 ohne Kennzeichnung | Neue Gummis an Fenstern senken den Wärmeverlust um bis zu 15 % |
| `f62226cd18ab40805f0b` | luecke | **neu** | 5 % in Zeile 2 ohne Kennzeichnung | Ein jährlicher Vergleich der Anbieter bringt oft 5 % Ersparnis. |

### `13881a9dcd52a15f3ae7`

**Befund:** Freie Heizkörper und schlaue Regler sparen im Schnitt 10 % der Kosten.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 3: 10 % – **ohne** Kennzeichnung

### `228ef205074fdc3fb4b3`

**Befund:** Der Heiz-Faustwert (6 % Ersparnis pro Grad) fehlt in der angegebenen Quelle und ist nicht am Satz belegt.

**Frühere Entscheidung (2026-12-08):** KI-Autopilot

> [erledigt] Im Artikel steht der Satz „Ein Grad weniger spart rund 6 % deiner Heizkosten ein; das ist ein Rechenbeispiel.“ Die Angabe ist ausdrücklich als Rechenbeispiel gekennzeichnet und damit kein behaupteter Marktfakt. Daher ist der Befund unbegründet. [KI-Autopilot (groq); Plausibilität: Stelle nicht mehr wörtlich im Text]

- Heute in Zeile 16: 6 % – gekennzeichnet („rechenbeispiel“)

### `d7c301604b02d49e8d65`

**Befund:** Der behauptete Budgetanteil von 30 % für Energie ist ein spezifischer Marktwert, der in der angegebenen Quelle nicht vorkommt.

**Frühere Entscheidung (2026-12-12):** KI-Autopilot

> [erledigt] Die Angabe von 30 % wird im Text nun ausdrücklich als Modellwert und Modellfall deklariert. Damit ist die Bedingung der Regel 1(b) für eine Erledigung erfüllt. [KI-Autopilot (gemini); Plausibilität: Stelle nicht mehr wörtlich im Text]

- Heute in Zeile 2: 30 % – **ohne** Kennzeichnung

### `e26ca714c5240c70b8fb`

**Befund:** Deutsche Haushalte geben rund 30 % ihres Budgets für Energie aus; das ist ein Modellwert.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 2: 30 % – **ohne** Kennzeichnung

### `e6582cb3b97ad1898bb4`

**Befund:** Neue Gummis an Fenstern senken den Wärmeverlust um bis zu 15 %

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 2: 15 % – **ohne** Kennzeichnung

### `f62226cd18ab40805f0b`

**Befund:** Ein jährlicher Vergleich der Anbieter bringt oft 5 % Ersparnis.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 2: 5 % – **ohne** Kennzeichnung

## `2026-10-24-etf-sparplan-starten-schritt-fuer-schritt-zum-monatlichen`

- Offene Live-Befunde: **3**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `c7bafbddc103c3d5c136` | luecke | **neu** | 0,2 % in Zeile 5 ohne Kennzeichnung | Bei einem günstigen Anbieter liegen deine Kosten unter 0,2 % des Kapitals; das ist ein Modellwert. |
| `e14269917c362bb58b96` | luecke | **neu** | 5 % in Zeile 2 ohne Kennzeichnung · 30.000 € in Zeile 37 ohne Kennzeichnung | Bei 5 % Rendite im Jahr entstehen rund 30.000 €. |
| `e8fe54706b3912e7c826` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Ein Index wie der MSCI World enthält über 1.500 Firmen aus der ganzen Welt; das ist ein Beispielwert. |

### `c7bafbddc103c3d5c136`

**Befund:** Bei einem günstigen Anbieter liegen deine Kosten unter 0,2 % des Kapitals; das ist ein Modellwert.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 5: 0,2 % – **ohne** Kennzeichnung

### `e14269917c362bb58b96`

**Befund:** Bei 5 % Rendite im Jahr entstehen rund 30.000 €.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 2: 5 % – **ohne** Kennzeichnung
- Heute in Zeile 37: 30.000 € – **ohne** Kennzeichnung

### `e8fe54706b3912e7c826`

**Befund:** Ein Index wie der MSCI World enthält über 1.500 Firmen aus der ganzen Welt; das ist ein Beispielwert.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-10-27-frugalismus-familie-clever-sparen-ohne-verzicht`

- Offene Live-Befunde: **1**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `c50fa5aac65321c98175` | luecke | **neu** | nicht mehr im Text: 12,7 % | Die massive Preissteigerung bei Energie von +12,7 % wird nicht als Ursache für die „Anspannung“ bei der Abrechnung an… |

### `c50fa5aac65321c98175`

**Befund:** Die massive Preissteigerung bei Energie von +12,7 % wird nicht als Ursache für die „Anspannung“ bei der Abrechnung angeführt, obwohl die Quelle dies explizit ausweist.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Im heutigen Text nicht mehr vorhanden: 12,7 %

## `2026-10-28-flugvergleich-im-winter-so-findest-du-echte-billigfluege`

- Offene Live-Befunde: **5**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `381dd90113dd1ee72f39` | praezision | 2026-12-19 · 3. Entscheidung | kein Wert genannt (Aussage/Präzision) | Das Versprechen, 'alle Gebühren' auf Portalen zu sehen, ist ohne Messgröße unpräzise, da Portale systembedingt nur ei… |
| `4483a81dd1c292034cd0` | praezision | 2026-12-19 · 5. Entscheidung | kein Wert genannt (Aussage/Präzision) | Die Warnung vor einer 'sehr hohen Strafgebühr' am Gate ist ein Superlativ ohne messbare Daten oder konkrete Preisbeis… |
| `6f4b591e9cadb27adf49` | luecke | 2026-12-19 · 3. Entscheidung | kein Wert genannt (Aussage/Präzision) | Bei der Erwähnung von Stornierungen durch Airlines fehlt der Hinweis auf den rechtlichen Rahmen (z. B. EU-Fluggastrec… |
| `8c132945f1733bd3136a` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Die statistische Aussage zu günstigeren Preisen an Dienstagen und Mittwochen ist ein Marktdatum ohne Fundstelle in de… |
| `cf60024b74a5e86b50c0` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Die statistische Aussage zur Preisgünstigkeit von Dienstag und Mittwoch ist eine Marktprognose ohne Beleg in der gena… |

### `381dd90113dd1ee72f39`

**Befund:** Das Versprechen, 'alle Gebühren' auf Portalen zu sehen, ist ohne Messgröße unpräzise, da Portale systembedingt nur eine Marktauswahl zeigen.

**Frühere Entscheidung (2026-12-19):** KI-Autopilot

> [erledigt] Fortgeltung: Seit der Entscheidung vom 2026-12-17 (KI-Autopilot) wurde der Text nur typografisch oder betrieblich geändert (Groß-/Kleinschreibung, Leerzeichen, Links, Betriebsflächen); der Wortlaut der Aussagen ist identisch. Die Entscheidung gilt fort. Deterministisch geprüft vom KI-Autopiloten.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `4483a81dd1c292034cd0`

**Befund:** Die Warnung vor einer 'sehr hohen Strafgebühr' am Gate ist ein Superlativ ohne messbare Daten oder konkrete Preisbeispiele.

**Frühere Entscheidung (2026-12-19):** KI-Autopilot

> [erledigt] Fortgeltung: Seit der Entscheidung vom 2026-12-17 (KI-Autopilot) wurde der Text nur typografisch oder betrieblich geändert (Groß-/Kleinschreibung, Leerzeichen, Links, Betriebsflächen); der Wortlaut der Aussagen ist identisch. Die Entscheidung gilt fort. Deterministisch geprüft vom KI-Autopiloten.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `6f4b591e9cadb27adf49`

**Befund:** Bei der Erwähnung von Stornierungen durch Airlines fehlt der Hinweis auf den rechtlichen Rahmen (z. B. EU-Fluggastrechte).

**Frühere Entscheidung (2026-12-19):** KI-Autopilot

> [erledigt] Fortgeltung: Seit der Entscheidung vom 2026-12-17 (KI-Autopilot) wurde der Text nur typografisch oder betrieblich geändert (Groß-/Kleinschreibung, Leerzeichen, Links, Betriebsflächen); der Wortlaut der Aussagen ist identisch. Die Entscheidung gilt fort. Deterministisch geprüft vom KI-Autopiloten.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `8c132945f1733bd3136a`

**Befund:** Die statistische Aussage zu günstigeren Preisen an Dienstagen und Mittwochen ist ein Marktdatum ohne Fundstelle in der Quelle.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `cf60024b74a5e86b50c0`

**Befund:** Die statistische Aussage zur Preisgünstigkeit von Dienstag und Mittwoch ist eine Marktprognose ohne Beleg in der genannten Quelle.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-10-28-oekostrom-anbieter-wechseln-sicher-gruen-und-bezahlbar`

- Offene Live-Befunde: **9**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `05a80f9df75d17566a35` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Preiserhöhungen können trotz vertraglicher Bindung unzulässig sein, wie ein erfolgreiches Urteil gegen ExtraEnergie w… |
| `294a7c7c900cfc2ad45e` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Eine Preisgarantie bietet keine absolute Sicherheit; Anbieter wie 'grüüün' stellten trotz 10-jähriger Garantie die Be… |
| `bd24be597976801c89c2` | luecke | **neu** | nicht mehr im Text: 49 % | Die Unkenntnis über Tarifunterschiede ist ein quantifizierbares Marktrisiko: 49 % der Haushalte kennen den Unterschie… |
| `c08b944bb13dd55b2193` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Erklärung, dass Ökostromtarif den Verbrauch Strom aus grünen Quellen zuordnet, aber nicht exakt liefert, ohne Quellen… |
| `c5f8ad70e876aa5dc07d` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Eine Preisgarantie schützt nicht vor plötzlicher Einstellung der Belieferung; der Anbieter 'grüüün' kündigte dies tro… |
| `e8fda8bf680cbcccf982` | luecke | 2026-12-27 · 1. Entscheidung | kein Wert genannt (Aussage/Präzision) | Aussage, dass im Jahr 2026 viele Zähler digital sind |
| `eba3aa50dc083b67f7ed` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Garantien schützen nicht faktisch vor Preissprüngen, da Anbieter (z. B. ExtraEnergie) unzulässige Erhöhungen vornahme… |
| `f4d56a75ae2d0043e372` | praezision | 2026-12-27 · 1. Entscheidung | kein Wert genannt (Aussage/Präzision) | Preisgarantie‑Definitionen (Voll‑ vs. Nettopreisgarantie) ohne klare Quellenangabe |
| `f93c9b2ca81b485fbc4a` | luecke | **neu** | nicht mehr im Text: 49 Prozent | Die Relevanz der Aufklärung ist hoch, da laut vzbv-Gutachten 49 Prozent der Haushalte den Unterschied zwischen Grundv… |

### `05a80f9df75d17566a35`

**Befund:** Preiserhöhungen können trotz vertraglicher Bindung unzulässig sein, wie ein erfolgreiches Urteil gegen ExtraEnergie wegen unberechtigter Erhöhungen zeigt.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `294a7c7c900cfc2ad45e`

**Befund:** Eine Preisgarantie bietet keine absolute Sicherheit; Anbieter wie 'grüüün' stellten trotz 10-jähriger Garantie die Belieferung kurzfristig ein.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `bd24be597976801c89c2`

**Befund:** Die Unkenntnis über Tarifunterschiede ist ein quantifizierbares Marktrisiko: 49 % der Haushalte kennen den Unterschied zwischen Grundversorgung und Sondervertrag nicht.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Im heutigen Text nicht mehr vorhanden: 49 %

### `c08b944bb13dd55b2193`

**Befund:** Erklärung, dass Ökostromtarif den Verbrauch Strom aus grünen Quellen zuordnet, aber nicht exakt liefert, ohne Quellenangabe

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `c5f8ad70e876aa5dc07d`

**Befund:** Eine Preisgarantie schützt nicht vor plötzlicher Einstellung der Belieferung; der Anbieter 'grüüün' kündigte dies trotz 10-jähriger Garantie zum 31.10.2026 an (vzbv prüft Sammelklage).

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `e8fda8bf680cbcccf982`

**Befund:** Aussage, dass im Jahr 2026 viele Zähler digital sind

**Frühere Entscheidung (2026-12-27):** Arena-Redaktion (Herausgeber-Auftrag: Frank Hartung), 27.12.2026

> Heilung 27.12.2026: 'Im Jahr 2026 sind viele Zaehler digital' ohne Quelle. Jetzt erklaert, dass der Smart-Meter-Rollout noch laeuft und die Zahl eine Orientierung, keine Marktstatistik ist.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `eba3aa50dc083b67f7ed`

**Befund:** Garantien schützen nicht faktisch vor Preissprüngen, da Anbieter (z. B. ExtraEnergie) unzulässige Erhöhungen vornahmen, die gerichtlich gestoppt werden mussten.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `f4d56a75ae2d0043e372`

**Befund:** Preisgarantie‑Definitionen (Voll‑ vs. Nettopreisgarantie) ohne klare Quellenangabe

**Frühere Entscheidung (2026-12-27):** Arena-Redaktion (Herausgeber-Auftrag: Frank Hartung), 27.12.2026

> Definition: Voll- vs. Nettopreisgarantie ist eine Begriffsbestimmung aus dem Vertragswesen, kein Marktdatum. Der Artikel erklaert den Unterschied, um Tarife vergleichbar zu machen.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `f93c9b2ca81b485fbc4a`

**Befund:** Die Relevanz der Aufklärung ist hoch, da laut vzbv-Gutachten 49 Prozent der Haushalte den Unterschied zwischen Grundversorgung und Sonderverträgen nicht kennen.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Im heutigen Text nicht mehr vorhanden: 49 Prozent

## `2026-10-30-gaspreiserhoehung-sonderkuendigungsrecht-raus-aus-dem`

- Offene Live-Befunde: **4**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `3d7a8571394455828972` | praezision | **neu** | nicht mehr im Text: 49 Prozent | Die Aufforderung zur Klärung der Vertragsart ist für viele Leser eine Hürde, da laut Gutachten 49 Prozent der Haushal… |
| `b1a7022065cbd04a0da2` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Die Grundversorgung ist gesetzlich geregelt. Jeder Haushalt bekommt dort Gas. |
| `b773c4f38a8bff927592` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Eine Preisgarantie bietet keinen absoluten Schutz vor einseitiger Beendigung der Belieferung, wie aktuelle Verfahren… |
| `c633e5a55e66db2a6b8c` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Es fehlt der Hinweis auf den Regulierungsrahmen für Beschwerden und Schlichtungsverfahren (Schlichtungsstelle Energie… |

### `3d7a8571394455828972`

**Befund:** Die Aufforderung zur Klärung der Vertragsart ist für viele Leser eine Hürde, da laut Gutachten 49 Prozent der Haushalte den Unterschied zwischen Grundversorgung und Sondervertrag nicht kennen.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Im heutigen Text nicht mehr vorhanden: 49 Prozent

### `b1a7022065cbd04a0da2`

**Befund:** Die Grundversorgung ist gesetzlich geregelt. Jeder Haushalt bekommt dort Gas.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `b773c4f38a8bff927592`

**Befund:** Eine Preisgarantie bietet keinen absoluten Schutz vor einseitiger Beendigung der Belieferung, wie aktuelle Verfahren gegen Anbieter zeigen, die trotz Garantie die Lieferung einstellen.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `c633e5a55e66db2a6b8c`

**Befund:** Es fehlt der Hinweis auf den Regulierungsrahmen für Beschwerden und Schlichtungsverfahren (Schlichtungsstelle Energie), falls der Versorger das Sonderkündigungsrecht verweigert.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-11-01-energieeffiziente-geraete-so-sinken-deine-fixkosten`

- Offene Live-Befunde: **5**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `1c16fbf05dbe78d0d01d` | luecke | **neu** | 0,40 € in Zeile 58 gekennzeichnet | Die Modellrechnung nutzt 0,40 €/kWh als Basis; die als Beleg angeführte Seite der Bundesnetzagentur ist eine reine Th… |
| `44f5c5a9286b731dc6f3` | luecke | 2026-12-27 · 1. Entscheidung | kein Wert genannt (Aussage/Präzision) | Seit 2021 gibt es eine neue Skala von A bis G; alte Bezeichnungen wie A+++ wurden abgeschafft. |
| `542cf25eca2a7b674283` | praezision | 2026-12-27 · 1. Entscheidung | kein Wert genannt (Aussage/Präzision) | Die Darstellung als „Versicherung gegen steigende Energiepreise“ ist riskant, da selbst langjährige Preisgarantien du… |
| `567db5c17f67e9e010a9` | luecke | **neu** | 0,40 € in Zeile 58 gekennzeichnet | Der Strompreis liegt bei 0,40 € pro kWh. |
| `cf3382a7c7895a57c72f` | luecke | **neu** | 350 kWh in Zeile 56 gekennzeichnet · 100 kWh in Zeile 57 gekennzeichnet | Ein alter Kühlschrank verbraucht 350 kWh pro Jahr, ein neues Gerät der Klasse A 100 kWh pro Jahr. |

### `1c16fbf05dbe78d0d01d`

**Befund:** Die Modellrechnung nutzt 0,40 €/kWh als Basis; die als Beleg angeführte Seite der Bundesnetzagentur ist eine reine Themenübersicht ohne die erforderlichen Marktdaten oder Referenzpreise.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 58: 0,40 € – gekennzeichnet („modellrechnung“)

### `44f5c5a9286b731dc6f3`

**Befund:** Seit 2021 gibt es eine neue Skala von A bis G; alte Bezeichnungen wie A+++ wurden abgeschafft.

**Frühere Entscheidung (2026-12-27):** Arena-Redaktion (Herausgeber-Auftrag: Frank Hartung), 27.12.2026

> Rechtlich/faktisch zutreffend: Seit 2021 gilt die neue Energieeffizienzskala A bis G (EU-Verordnung 2017/1369). Die Aussage ist richtig, die Fundstelle steht im Artikelkontext.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `542cf25eca2a7b674283`

**Befund:** Die Darstellung als „Versicherung gegen steigende Energiepreise“ ist riskant, da selbst langjährige Preisgarantien durch Anbieter-Lieferstopps (Fall „grüüün“) hinfällig werden können.

**Frühere Entscheidung (2026-12-27):** Arena-Redaktion (Herausgeber-Auftrag: Frank Hartung), 27.12.2026

> Heilung 27.12.2026: 'Das ist wie eine Versicherung gegen steigende Energiepreise' klang wie eine Zusage. Jetzt 'wirkt wie ... - das ist ein Vergleich, keine Zusage'. Die Bildlichkeit bleibt, die Garantie verschwindet.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `567db5c17f67e9e010a9`

**Befund:** Der Strompreis liegt bei 0,40 € pro kWh.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 58: 0,40 € – gekennzeichnet („modellrechnung“)

### `cf3382a7c7895a57c72f`

**Befund:** Ein alter Kühlschrank verbraucht 350 kWh pro Jahr, ein neues Gerät der Klasse A 100 kWh pro Jahr.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 56: 350 kWh – gekennzeichnet („modellrechnung“)
- Heute in Zeile 57: 100 kWh – gekennzeichnet („modellrechnung“)

## `2026-11-01-flugverspaetung-entschaedigung-so-holst-du-dein-geld-zurueck`

- Offene Live-Befunde: **2**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `13324b72be7ab565816f` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Ab drei Stunden Verspannung am Endziel kann ein Anspruch auf Ausgleich bestehen; das ist ein Modellwert. |
| `b447cbb719ea82e21b45` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Schlichtungsstelle Reise & Verkehr bzw. Schlichtungsstelle Luftverkehr beim Bundesamt für Justiz sind zuständig. |

### `13324b72be7ab565816f`

**Befund:** Ab drei Stunden Verspannung am Endziel kann ein Anspruch auf Ausgleich bestehen; das ist ein Modellwert.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `b447cbb719ea82e21b45`

**Befund:** Schlichtungsstelle Reise & Verkehr bzw. Schlichtungsstelle Luftverkehr beim Bundesamt für Justiz sind zuständig.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-11-05-waschmaschine-beladen-weniger-kosten-bei-jedem-waschgang`

- Offene Live-Befunde: **6**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `1b476b7809e89bce644c` | luecke | **neu** | 0,57 € in Zeile 30 gekennzeichnet · 0,99 € in Zeile 30 gekennzeichnet | In der Modellrechnung kostet eine volle Ladung rund 0,57 €, zwei halbe Ladungen kosten rund 0,85 bis 0,99 €. |
| `4284fd2d9c9005e7af8f` | praezision | 2026-11-12 · 3. Entscheidung | kein Wert genannt (Aussage/Präzision) | Behauptung, dass Überladung der Maschine zu schnellerem Verschleiß und teuren Reparaturen führt, wird ohne konkrete D… |
| `84e247f17354e224c973` | praezision | 2026-11-12 · 3. Entscheidung | kein Wert genannt (Aussage/Präzision) | Aussage, dass das richtige Beladen allein die Fixkosten senkt, ohne weitere Maßnahmen, ist ein pauschales Leistungsve… |
| `a2a7dc69f10393af6531` | luecke | 2026-11-12 · 3. Entscheidung | nicht mehr im Text: 0,40 €, 0,005 € · 0,9 kWh in Zeile 30 gekennzeichnet · 0,6 kWh in Zeile 131 gekennzeichnet · 22 € in Zeile 128 gekennzeichnet | Die Modellrechnung (0,9 kWh/50 L bei vollem Waschgang, 0,6 kWh/35 L bei halbem Waschgang, Strompreis 0,40 €/kWh, Wass… |
| `cb794331f1cc0c715a55` | luecke | 2026-11-12 · 3. Entscheidung | 5 € in Zeile 48 ohne Kennzeichnung | Die Aussage, dass bei 4 Waschgängen pro Woche ein durchschnittlicher Haushalt rund 5 € jährlich an Strom‑ und Wasserk… |
| `e6729081522126e972c2` | luecke | 2026-11-12 · 3. Entscheidung | nicht mehr im Text: 15 % · 80 % in Zeile 141 gekennzeichnet | Angabe, dass ein optimal beladener Trommel (ca. 80 % Kapazität) bis zu 15 % weniger Wasser und Energie verbraucht, wi… |

### `1b476b7809e89bce644c`

**Befund:** In der Modellrechnung kostet eine volle Ladung rund 0,57 €, zwei halbe Ladungen kosten rund 0,85 bis 0,99 €.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 30: 0,57 € – gekennzeichnet („modellrechnung“)
- Heute in Zeile 30: 0,99 € – gekennzeichnet („modellrechnung“)

### `4284fd2d9c9005e7af8f`

**Befund:** Behauptung, dass Überladung der Maschine zu schnellerem Verschleiß und teuren Reparaturen führt, wird ohne konkrete Daten oder Messgröße angegeben.

**Frühere Entscheidung (2026-11-12):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 12.11.2026)

> Paket C, entschieden am 12.11.2026: Die Folgebehauptung „Überladung führt zu Verschleiß und teuren Reparaturen“ ist gestrichen. Sie stützte sich allein auf FORUM WASCHEN (ikw.org) – keine Domain der Allowlist, und die Kausalaussage war im Quellentext nicht belegt. Geblieben sind zwei belegbare Sätze: die Empfehlung, die Nennbeladung nicht zu überschreiten (im Text der Quelle Q4 zugeordnet), und die Kostenfolge eines wiederholten Waschgangs, die der Artikel selbst herleitet. Beleglosigkeit wird als Streichung geführt, nicht als Beleg.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `84e247f17354e224c973`

**Befund:** Aussage, dass das richtige Beladen allein die Fixkosten senkt, ohne weitere Maßnahmen, ist ein pauschales Leistungsversprechen ohne Nennung von Mechanismen oder Grenzen.

**Frühere Entscheidung (2026-11-12):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 12.11.2026)

> Paket B, entschieden am 12.11.2026: Der Rückfall saß in den Meta-Flächen – `description` und `pin_description` behaupteten weiter „senkt deine Fixkosten“, der Body „senkt die Betriebskosten … nachhaltig“. Alle drei Stellen stehen wieder in der Möglichkeitsform, der Body nennt den Effekt als kleinen Baustein und nicht als Alleinursache. Die Prüfung deckte bis dahin nur den Body ab; deshalb prüft der Regressionstest jetzt auch Titel, Beschreibung, Kurzantwort und Pin-Text. Beleg: BDEW-Strompreisanalyse (Q3 im Artikel) trägt den Strompreis der Rechnung.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `a2a7dc69f10393af6531`

**Befund:** Die Modellrechnung (0,9 kWh/50 L bei vollem Waschgang, 0,6 kWh/35 L bei halbem Waschgang, Strompreis 0,40 €/kWh, Wasserpreis 0,005 €/L) und die daraus resultierende Jahresersparnis von 22 € fehlen einer fundierten Quelle.

**Frühere Entscheidung (2026-11-12):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 12.11.2026)

> Paket A, entschieden am 12.11.2026: Die Modellrechnung ist heute vollständig offengelegt (Annahmen, Rechenwege, „Ergebnis der Modellrechnung“). Der frühere Beleg (Bundesnetzagentur-Startseite) trug keinen der Werte; er ist durch die BDEW-Strompreisanalyse ersetzt, die im Artikel als Q3 zitiert ist und den Strompreis von 0,373 €/kWh trägt. Die Wasser- und Verbrauchswerte bleiben als Szenario gekennzeichnet.

- Im heutigen Text nicht mehr vorhanden: 0,40 €, 0,005 €
- Heute in Zeile 30: 0,9 kWh – gekennzeichnet („modellrechnung“)
- Heute in Zeile 131: 0,6 kWh – gekennzeichnet („modellrechnung“)
- Heute in Zeile 128: 22 € – gekennzeichnet („modellrechnung“)

### `cb794331f1cc0c715a55`

**Befund:** Die Aussage, dass bei 4 Waschgängen pro Woche ein durchschnittlicher Haushalt rund 5 € jährlich an Strom‑ und Wasserkosten spart, ist nicht mit einer Quelle belegt.

**Frühere Entscheidung (2026-11-12):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 12.11.2026)

> Paket A, entschieden am 12.11.2026: Die alte „rund 5 € im Modelljahr“-Aussage existiert nicht mehr; der Artikel rechnet 100 volle gegen 200 halbe Ladungen und kommt auf 28 bis 42 € pro Jahr – ausgewiesen als Ergebnis der Modellrechnung. Beleg für den Preisanteil ist die BDEW-Strompreisanalyse (Q3 im Artikel).

- Heute in Zeile 48: 5 € – **ohne** Kennzeichnung

### `e6729081522126e972c2`

**Befund:** Angabe, dass ein optimal beladener Trommel (ca. 80 % Kapazität) bis zu 15 % weniger Wasser und Energie verbraucht, wird nicht durch eine Quelle belegt.

**Frühere Entscheidung (2026-11-12):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 12.11.2026)

> Paket A, entschieden am 12.11.2026: Die „bis zu 15 %“-Angabe ist entfallen. Der Artikel nennt seine Annahmen und sagt in der Kurzantwort ausdrücklich, dass es eine Rechnung mit Quellenwerten und keine Messung im Haushalt ist. Beleg: BDEW-Strompreisanalyse (Q3); Verbrauchswerte sind als Quelle bzw. Szenario benannt.

- Im heutigen Text nicht mehr vorhanden: 15 %
- Heute in Zeile 141: 80 % – gekennzeichnet („modellrechnung“)

## `2026-11-10-kaffeemaschine-stromverbrauch-was-kostet-die-tasse-kaffee`

- Offene Live-Befunde: **2**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `6de961441bbd3c211982` | luecke | **neu** | 24 Stunden in Zeile 23 gekennzeichnet | In einer Modellrechnung für ein älteres Gerät gehen wir von einer Standby‑Leistung von 5 Watt aus (Annahme: Gerät ist… |
| `fd3df8b187aeca1ce8fb` | luecke | **neu** | 30 % in Zeile 41 gekennzeichnet | Kalk wirkt wie eine Isolierung auf den Heizelementen; die Maschine braucht bis zu 30 % mehr Energie. |

### `6de961441bbd3c211982`

**Befund:** In einer Modellrechnung für ein älteres Gerät gehen wir von einer Standby‑Leistung von 5 Watt aus (Annahme: Gerät ist 24 Stunden am Netz).

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 23: 24 Stunden – gekennzeichnet („modellrechnung“)

### `fd3df8b187aeca1ce8fb`

**Befund:** Kalk wirkt wie eine Isolierung auf den Heizelementen; die Maschine braucht bis zu 30 % mehr Energie.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 41: 30 % – gekennzeichnet („annahme“)

## `2026-11-13-geschenkkarte-was-du-beim-kauf-und-aufladen-wissen-musst`

- Offene Live-Befunde: **5**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `04475d72b6e87813b890` | luecke | **neu** | 4,95 € in Zeile 103 gekennzeichnet | Keine Quelle für die genannte Aktivierungsgebühr von 4,95 € angegeben. |
| `3b5b2135f91cdcc02949` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Fehlende Belegangabe für die Aussage, dass eine Barauszahlung in der Regel nicht vorgesehen ist. |
| `3f246c74c41dc0111081` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Keine Quelle für die gesetzliche Verjährungsfrist von drei Jahren für Gutscheine angegeben. |
| `9ecc1b160748ea851a9c` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Keine Quelle für die Behauptung, dass Gutscheininhaber im Insolvenzfall ganz hinten stehen, angegeben. |
| `e479cdbd9c8e81a8f025` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Fehlende Belegangabe für die behauptete monatliche Servicegebühr bei Inaktivität. |

### `04475d72b6e87813b890`

**Befund:** Keine Quelle für die genannte Aktivierungsgebühr von 4,95 € angegeben.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 103: 4,95 € – gekennzeichnet („annahme“)

### `3b5b2135f91cdcc02949`

**Befund:** Fehlende Belegangabe für die Aussage, dass eine Barauszahlung in der Regel nicht vorgesehen ist.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `3f246c74c41dc0111081`

**Befund:** Keine Quelle für die gesetzliche Verjährungsfrist von drei Jahren für Gutscheine angegeben.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `9ecc1b160748ea851a9c`

**Befund:** Keine Quelle für die Behauptung, dass Gutscheininhaber im Insolvenzfall ganz hinten stehen, angegeben.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `e479cdbd9c8e81a8f025`

**Befund:** Fehlende Belegangabe für die behauptete monatliche Servicegebühr bei Inaktivität.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-11-13-geschirrspueler-voll-so-sparst-du-wasser-und-strom`

- Offene Live-Befunde: **1**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `b24ebdeb8258bdf8a3b1` | luecke | **neu** | 50 € in Zeile 22 gekennzeichnet | ... spart in der Beispielrechnung bis zu 50 € pro Jahr. |

### `b24ebdeb8258bdf8a3b1`

**Befund:** ... spart in der Beispielrechnung bis zu 50 € pro Jahr.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 22: 50 € – gekennzeichnet („beispielrechnung“)

## `2026-11-18-gas-anbieter-wechseln-strategien-gegen-hohe-heizkosten`

- Offene Live-Befunde: **1**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `132f115281c0b3eeec27` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Der Hinweis, man habe meist nur zwei Wochen Zeit für die Kündigung, fehlt eine Quellenangabe. |

### `132f115281c0b3eeec27`

**Befund:** Der Hinweis, man habe meist nur zwei Wochen Zeit für die Kündigung, fehlt eine Quellenangabe.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-11-20-mehrwegflaschen-pfand-so-optimierst-du-deine-fixkosten`

- Offene Live-Befunde: **2**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `9a66d85df090c6b968c5` | luecke | 2026-12-27 · 1. Entscheidung | kein Wert genannt (Aussage/Präzision) | Mehrwegflaschen Pfand ist gebundenes Kapital in deinem Haushalt. |
| `c3a3399922cefeb883e2` | luecke | **neu** | 3,30 € in Zeile 105 gekennzeichnet · 0,15 € in Zeile 105 gekennzeichnet · 1,50 € in Zeile 105 gekennzeichnet | Pfandsatz Kasten mit 12 Flaschen: 3,30 € (Modellrechnung) (0,15 € (Modellrechnung) pro Flasche + 1,50 € (Modellrechnu… |

### `9a66d85df090c6b968c5`

**Befund:** Mehrwegflaschen Pfand ist gebundenes Kapital in deinem Haushalt.

**Frühere Entscheidung (2026-12-27):** Arena-Redaktion (Herausgeber-Auftrag: Frank Hartung), 27.12.2026

> Definition, kein Marktdatum: Das Pfand ist gebundenes Kapital. Das erklaert das Phaenomen, es behauptet keinen Marktvergleich.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `c3a3399922cefeb883e2`

**Befund:** Pfandsatz Kasten mit 12 Flaschen: 3,30 € (Modellrechnung) (0,15 € (Modellrechnung) pro Flasche + 1,50 € (Modellrechnung) Kasten).

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 105: 3,30 € – gekennzeichnet („modellrechnung“)
- Heute in Zeile 105: 0,15 € – gekennzeichnet („modellrechnung“)
- Heute in Zeile 105: 1,50 € – gekennzeichnet („modellrechnung“)

## `2026-11-30-deine-naechtliche-grundlast-strom-so-erkennst-du-wo`

- Offene Live-Befunde: **3**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `037a2c049ee9a1c4185f` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Keine Quelle für die Behauptung, dass digitale Zähler nach Eingabe einer kostenlosen PIN die aktuelle Leistung in Wat… |
| `c56b2870cfe21d2ebf12` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Keine Quelle für die Aussage, dass Messgeräte kostenlos bei Stadtwerken, Bibliotheken oder der Verbraucherzentrale au… |
| `d901918bc718dc8b8400` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Die Aussage, dass ein Blick auf den Zähler am Abend und Morgen ausreicht, ist zu pauschal, weil nicht alle Zählerarte… |

### `037a2c049ee9a1c4185f`

**Befund:** Keine Quelle für die Behauptung, dass digitale Zähler nach Eingabe einer kostenlosen PIN die aktuelle Leistung in Watt anzeigen.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `c56b2870cfe21d2ebf12`

**Befund:** Keine Quelle für die Aussage, dass Messgeräte kostenlos bei Stadtwerken, Bibliotheken oder der Verbraucherzentrale ausgeliehen werden können.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `d901918bc718dc8b8400`

**Befund:** Die Aussage, dass ein Blick auf den Zähler am Abend und Morgen ausreicht, ist zu pauschal, weil nicht alle Zählerarten sofortige Leistungswerte liefern.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-12-16-gaspreisgarantie-nutzen-so-sicherst-du-dir-stabile-tarife`

- Offene Live-Befunde: **2**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `25d501487b22419f2535` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Eine Preisgarantie schützt nicht zwingend vor plötzlicher Einstellung der Belieferung; ein Anbieter beendete die Vers… |
| `db089bda4286a65b7bb9` | luecke | **neu** | nicht mehr im Text: 49 % | Der Ratgeber setzt die Kenntnis der Tarifunterschiede voraus, obwohl 49 % der Haushalte den Unterschied zwischen Grun… |

### `25d501487b22419f2535`

**Befund:** Eine Preisgarantie schützt nicht zwingend vor plötzlicher Einstellung der Belieferung; ein Anbieter beendete die Versorgung trotz 10-jähriger Garantieankündigung kurzfristig zum 31.10.2026.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `db089bda4286a65b7bb9`

**Befund:** Der Ratgeber setzt die Kenntnis der Tarifunterschiede voraus, obwohl 49 % der Haushalte den Unterschied zwischen Grundversorgung und Sonderverträgen nicht kennen.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Im heutigen Text nicht mehr vorhanden: 49 %

---

## Schließweg (eine Zeile je Befund)

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 0180df5f2977b207c54e --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1eeb2f6dbfdc8f8aa26f --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 5124203f8ec7ccb9f7a6 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden df58ab03c5b788079ee4 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ff5bdce0a2c63bc2bc59 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1d4095501e717fb30d7b --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 30caa57be394afb62947 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 32a3ea879f2cf126b3a7 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 5510ff45348f8ed3626e --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 58c4402b0ff3bc45d5cc --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 5a33a73fefff74aa0a57 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden b0216d07aca92fc9f048 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c583efe1ce02df3ca2d7 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d6ae25dfbe5a1b2f622d --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ee51e2741c0f51da9534 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 663ba4fc43042b66ff99 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 82055525fc0132246299 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 9f6952efebf7d8c6ab2e --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ab9c935f979b868d8841 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 06c02adb918539c238ae --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 346b5e90d411e723678c --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3c00a2866c1ae39221a6 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 57081ee4e7dd07aeb8ad --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 91c4c4469ebbe25123e2 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a4bf64b9c8e925f6b4a1 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden b0c9d35baec72cee98cf --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c05585d8490a00ed6a2d --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden cbe3541943b9f672a035 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden de2155e8bea3393a4885 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e123244a63264d09c1c0 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 344ecc2b8deb12f5eca6 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3fb91ad1e24531f1b5d1 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 9eb9a90899cc8ca66020 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden b4bd085bc84a6131b644 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden baed76dc211bd15dd46f --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden cd40b4a0eea8a19acc9d --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d7c3cfb422310cf26ca6 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 05e3dbf0f37f5fb46154 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 53c3fde8e986e6560890 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 86eddc83fca5e493c162 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 89adecebaae75c147402 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a1a269b73a1b9c2dfc88 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d7d9a3388c4986ef49b9 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3fe383f6d452737f66f2 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 7bba759bbb4ca14c7f35 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e8e32a383b6f803cc8d4 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden efa222efbc6799636a7f --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 252413dcc16cea146beb --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 48a0a962046c8315270e --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 499a8e4150ec9068361e --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 7eec4b8800b6124c8bb9 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 859d1f67986bdc50a14e --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 9326152f4d788cff56bd --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 98d628db587d892c4b1b --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ae5c1cc959922995cf1b --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d215addd22dea72c44df --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 0b4755213f0c38321710 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3e0c5fa74179e97866b8 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ae90ebae2842ff9f97f1 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden b2611d9120121d0ad785 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden fcb8168c18bd423c5180 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 7efbcd7a4275fe1577bb --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1cc830a25d3ae505dd0e --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 32f827af8f4695488e97 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 642d9c53e557ff642257 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 8230373c2c33722d66d8 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden efee7b0cefffa501cc57 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 532c106715d8b48988db --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ce6cf97fbf75b663a7b7 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 0443661e8d7a5606c3fb --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1eb52ad82f673c85eda9 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 20c08cb650ef6e24af64 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 37e0b592433e2bbbd9c7 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 6aafb23c0c6dbb06ce3b --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 8b7142bcd60f15b3e6ce --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a755f8339b5f0d339cba --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 24f05ddc03ffdd50118f --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 27ba1df3c2fc5e700d86 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 4816322f061dfdc03bcd --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 7017065ee7c74c7ae452 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden de65803a98a29f6d85bc --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1e06a96f6f71e104ce0b --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 653abcc37c989926d117 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 81c6a707139046b83ccd --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 8cc00288af8a1f2b02d8 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3f0a88ede9d44ee910cb --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 51e259fd2d8582e774f7 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 55f8eeedc587cf0895ee --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 9b34ec7151fd56fed6e7 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden b2910b8e827e89209eec --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e99defc40b999db32d7e --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 009906e47bcc8265b36a --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 0e4522466b6a0b102d0b --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 5a1bf10697f58e5fe14a --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e48f9237cff6397c49a6 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden f6de6b078d49f9d42e0e --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 6cb2229c5eb83b02da23 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden f00055a1cb65ee22165f --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 96e87ecf842514cd0269 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 9d67a5e6bd11212c7c1e --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a7f69a854430d62a4a3e --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e6e6a44d490c2049d063 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 7da9383cbc6a45e1a3ac --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden da7852bcca291061c39b --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3e614db9d9c92d351e18 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 589f576ccdaaca917b06 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 6fdf31c3b68b6122bd0d --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 722a160a215d8ee2b8e7 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a6dca04512f9a10fc936 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 264c091aac928b06ed23 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 5a25ddcd4aa09d063d92 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 63f8afa26e15923e859e --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 68afba3e6a16a364ce45 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden dc5ff05c5dda79d01373 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 780af701a2eaa465d46a --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 04e40219cb4ff593b415 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1779a7cc061ccc054a53 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 2d01dc2629ad9c81f569 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 2eaf11bd229f7172ddeb --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 753d85e326de7fc00df0 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 799c93c89a10fc3cf267 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c4b06582dc54864914fa --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden cd9dc1437a57dc410aa6 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 0005291b262ac8a808cf --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 074a3633b3918a84b7f8 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 36e2ad0d3e81d496c0bc --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ad8aea33e6a8366f153a --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 0d3a66e46cf1582223b3 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 0e8700198654b79cceea --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1b5e7d775f46dd8c289b --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3f8a93ad50cbf2a330dc --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 58f03a64adaaf8125959 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 762d9fca4959597198f7 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a7f5f01ef15a38839a0d --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden aa69f9e90775868c2304 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden bcc2bdf06220d5097133 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 2c3e53344be00d8a4db8 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 437f7d2dc3cf276d97d9 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 5eca58740b965fa41afd --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 6724b86c440104232596 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 6f57e818d57c755f729f --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c92de62eaad3f27928c1 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 25d6b9a720f981e8e9df --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3693b612533c24dcd1ea --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c877eeff8842942c0071 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 0862d76bfb5a19057926 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 5840903607078278ac92 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c8e272981ba0d2c4f537 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e7251952c94ea8212810 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 087adbe2545ba4786a10 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 71c6a3f8971debc0d261 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 9593e535bce55f4283e6 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ce72c58d4b7abfd4b0f0 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 186f7e3707689af1bcb6 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 5204dfa2373f7ace266c --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d6c7c3fa163d2d132d7f --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a10511ed618384aa7b88 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3cd72b529d5798ecc13f --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 9a8af8f58e0f0cf08538 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a308f98c9d23da43b94b --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1636b5a333581ca6dfa1 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 4d0125136c5b940946e4 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e1eb9c061c729a86c8c5 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 7c2624072c861d136c96 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 4db094b921c9c90bdb99 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 77e26ed8030c93d096dc --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden db9c0b67a94801732866 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden f344ccf3edd576ba7da4 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 160952f2b75799295e08 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 34e4bb2acfa235699da5 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 42b9d842341d892d42d0 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 866d8b711dc2de369444 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden bd4c46a336f33a639f05 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e76768fdef3ef5afa026 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 0ebdf4b9b8bff57102eb --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 18b3deb861e1a9634936 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1eae5c7e2bbd95a3362c --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 8547ce3daa75aabb30d4 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e40a2ee5c7baa5f8567b --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden feb71513c6fb7064dc92 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 04ae33652c1c5eb4e2b8 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1f7545c4430047a6f432 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 29b0e5039988b1e64fe6 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 9800545ae945ec280b34 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d9d0bdc39f071b10aec3 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden deb99c077490b30d718d --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 13881a9dcd52a15f3ae7 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 228ef205074fdc3fb4b3 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d7c301604b02d49e8d65 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e26ca714c5240c70b8fb --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e6582cb3b97ad1898bb4 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden f62226cd18ab40805f0b --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c7bafbddc103c3d5c136 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e14269917c362bb58b96 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e8fe54706b3912e7c826 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c50fa5aac65321c98175 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 381dd90113dd1ee72f39 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 4483a81dd1c292034cd0 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 6f4b591e9cadb27adf49 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 8c132945f1733bd3136a --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden cf60024b74a5e86b50c0 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 05a80f9df75d17566a35 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 294a7c7c900cfc2ad45e --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden bd24be597976801c89c2 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c08b944bb13dd55b2193 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c5f8ad70e876aa5dc07d --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e8fda8bf680cbcccf982 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden eba3aa50dc083b67f7ed --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden f4d56a75ae2d0043e372 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden f93c9b2ca81b485fbc4a --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3d7a8571394455828972 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden b1a7022065cbd04a0da2 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden b773c4f38a8bff927592 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c633e5a55e66db2a6b8c --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1c16fbf05dbe78d0d01d --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 44f5c5a9286b731dc6f3 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 542cf25eca2a7b674283 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 567db5c17f67e9e010a9 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden cf3382a7c7895a57c72f --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 13324b72be7ab565816f --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden b447cbb719ea82e21b45 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1b476b7809e89bce644c --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 4284fd2d9c9005e7af8f --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 84e247f17354e224c973 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a2a7dc69f10393af6531 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden cb794331f1cc0c715a55 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e6729081522126e972c2 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 6de961441bbd3c211982 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden fd3df8b187aeca1ce8fb --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 04475d72b6e87813b890 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3b5b2135f91cdcc02949 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3f246c74c41dc0111081 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 9ecc1b160748ea851a9c --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e479cdbd9c8e81a8f025 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden b24ebdeb8258bdf8a3b1 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 132f115281c0b3eeec27 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 9a66d85df090c6b968c5 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c3a3399922cefeb883e2 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 037a2c049ee9a1c4185f --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c56b2870cfe21d2ebf12 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d901918bc718dc8b8400 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 25d501487b22419f2535 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden db089bda4286a65b7bb9 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_akte.py --schreiben
python3 scripts/release_scorecard.py --live --streng
```

_Jede Entscheidung ist fassungsgebunden: Sie gilt für den heute geprüften
Text (Projektion `betrieb-v4`). Ändert sich ein Satz, öffnet der Befund
erneut – das ist gewollt. Abgeleitete Blöcke und Leerzeilen öffnen nichts._
