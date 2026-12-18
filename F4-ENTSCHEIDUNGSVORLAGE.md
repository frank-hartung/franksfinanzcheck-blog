# F4-Entscheidungsvorlage — offene Live-Befunde (Vorschlag)

**Status: VORSCHLAG – nichts entschieden.** Die Artikel bleiben in der
Scorecard blockiert, bis der Herausgeber die heutigen Fassungen bestätigt.
Dieses Dokument schreibt nichts in den Ledger und erzeugt keine Entscheidung.

**Bezugsstand: 2026-12-18** – der Stand der Befundakte (`erzeugt` aus `data/faktenfrische_befunde_state.json`), nicht die Wanduhr. So ist die Vorlage reproduzierbar und `--check` uhrfest.

**Keine Prüfsummen im Dokument.** Maßgeblich ist, welche Befunde offen sind und ob die beanstandeten Werte heute noch im Text stehen; die Fassungsbindung führt der Ledger (`geprueft_fassung`). So altert die Vorlage nicht an fremden Commits.

**143 offene Live-Befunde auf 43 Artikeln.** Für **39** gibt es frühere Entscheidungen zu diesem Befund;
die heutige Fassung ist erneut zu prüfen – ein Rückfall ist möglich. **104** Befunde haben keine frühere aktive Entscheidung.

Erzeugt von `scripts/f4_entscheidungsvorlage.py` aus `data/faktenfrische_befunde_state.json`,
`data/faktenfrische_entscheidungen.yaml`, dem Scorecard-Siegel und den heutigen Artikeln.
Regel: F4 ist per SSOT **menschlich** – die Maschine schließt hier nichts.

## Neu ohne frühere Entscheidung

- `1b7c9b9cac0290f71242` · `2026-08-10-dsl-wechselbonus-sichern` · Aktuelle Wechselangebote ermöglichen oft Einsparungen von ca. 10 € bis 25 € pro Monat im Vergleich zu veralteten Bestandskundentarifen.
- `15d4cb6e0ced7db9fe34` · `2026-08-14-gasrechnung-senken-fehler-im-spaetsommer-vermeiden` · Bei angenommenen 18.000 kWh im Jahr ergibt ein Cent Unterschied je kWh rechnerisch 180 € im Jahr.
- `d1c2882100e34a8e3f00` · `2026-08-14-gasrechnung-senken-fehler-im-spaetsommer-vermeiden` · Ein sehr kleiner Preis je kWh geht oft mit einem hohen Grundpreis einher.
- `3a3269aa4a2e95d780ad` · `2026-08-17-abos-und-vertraege-stiller-posten-haushaltsplan` · Ein Jahresabo ohne Abbuchung im letzten Monat ist im Haushalt trotzdem eine laufende Verpflichtung
- `06c02adb918539c238ae` · `2026-08-18-wohngebaeudeversicherung-vergleich-worauf-du-achten-musst` · Es fehlt der Hinweis auf den Regulierungsrahmen zur im Koalitionsvertrag angekündigten Weiterentwicklung der Elementarschadenversicherung, was für die langfristige Planung relevant ist.
- `0b56f83262a9287aa88a` · `2026-08-18-wohngebaeudeversicherung-vergleich-worauf-du-achten-musst` · wenn ein einzelner Schaden schnell 8.000 € oder 15.000 € kosten kann
- `1250f1754d0a4bb1bf2b` · `2026-08-18-wohngebaeudeversicherung-vergleich-worauf-du-achten-musst` · Die Begründung für das Risiko bleibt vage. Die Fundstelle präzisiert, dass das finanzielle Risiko für Eigentümer durch die Klimakrise und die Zunahme von Extremwetter konkret wächst.
- `271a1deaa6d916cbdf35` · `2026-08-18-wohngebaeudeversicherung-vergleich-worauf-du-achten-musst` · alter Standardtarif ... 580 € | günstiger Basistarif ... 285 € | starker Tarif ... 395 € | teurer Filialtarif ... 735 €
- `3079351263f58920fe35` · `2026-08-18-wohngebaeudeversicherung-vergleich-worauf-du-achten-musst` · Ein Aufpreis von ein paar zig oder einigen hundert Euro pro Jahr wirkt plötzlich klein
- `3c00a2866c1ae39221a6` · `2026-08-18-wohngebaeudeversicherung-vergleich-worauf-du-achten-musst` · Es fehlt die Einordnung der Marktlage: Rund acht Millionen Wohngebäude in Deutschland verfügen aktuell über keinen Schutz gegen Elementarschäden wie Hochwasser oder Starkregen.
- `3f2884379fc837769bc7` · `2026-08-18-wohngebaeudeversicherung-vergleich-worauf-du-achten-musst` · Elementarschutz ist oft ein extra Baustein
- `57081ee4e7dd07aeb8ad` · `2026-08-18-wohngebaeudeversicherung-vergleich-worauf-du-achten-musst` · Der Artikel nennt keine Marktdaten zur Verbreitung des Schutzes. Laut VZBV sind rund acht Millionen Wohngebäude in Deutschland nicht gegen Naturgefahren wie Hochwasser und Starkregen versichert.
- `5769c3c4a5d0d1633494` · `2026-08-18-wohngebaeudeversicherung-vergleich-worauf-du-achten-musst` · Elementarschutz ist oft ein extra Baustein.
- `77f731c5501a6b8f3c6f` · `2026-08-18-wohngebaeudeversicherung-vergleich-worauf-du-achten-musst` · ohne Selbstbeteiligung | 420 € | 500 € Selbstbeteiligung | 380 € | 1.000 € Selbstbeteiligung | 340 €
- `7890acbc296922e688ac` · `2026-08-18-wohngebaeudeversicherung-vergleich-worauf-du-achten-musst` · Die Deklaration als "wichtigste Vergleichsregel" ist ein unbelegtes Pauschalurteil; die Fundstellen priorisieren stattdessen die existenzielle Risikoabdeckung von Naturgefahren.
- `801e27d72e94324054bb` · `2026-08-18-wohngebaeudeversicherung-vergleich-worauf-du-achten-musst` · Die Begründung für die Relevanz bleibt allgemein; die Quelle präzisiert das finanzielle Risiko durch die Klimakrise und die Zunahme von Extremwetterereignissen.
- `80b7cbed15a631a51e6a` · `2026-08-18-wohngebaeudeversicherung-vergleich-worauf-du-achten-musst` · Die Begründung für die Wichtigkeit des Schutzes sollte den direkten Zusammenhang mit der Klimakrise und der Zunahme von Extremwetterereignissen laut Verbraucherschutz nennen.
- `91c4c4469ebbe25123e2` · `2026-08-18-wohngebaeudeversicherung-vergleich-worauf-du-achten-musst` · Der Artikel nennt keine Marktdaten zur Versicherungslücke; laut VZBV sind rund acht Millionen Wohngebäude in Deutschland nicht gegen Naturgefahren wie Hochwasser und Starkregen versichert.
- `a4bf64b9c8e925f6b4a1` · `2026-08-18-wohngebaeudeversicherung-vergleich-worauf-du-achten-musst` · Der Artikel nennt keine Marktdaten zur Verbreitung des Schutzes; laut vzbv sind rund acht Millionen Wohngebäude in Deutschland nicht gegen Elementarschäden wie Hochwasser und Starkregen versichert.
- `a68e23b0ffab97e91916` · `2026-08-18-wohngebaeudeversicherung-vergleich-worauf-du-achten-musst` · Standard sind meist Feuer, Leitungswasser, Sturm und Hagel.
- `b0c9d35baec72cee98cf` · `2026-08-18-wohngebaeudeversicherung-vergleich-worauf-du-achten-musst` · Der relevante Regulierungsrahmen fehlt; der vzbv fordert aktuell eine gesetzliche Weiterentwicklung (Pflichtversicherung), um das wachsende finanzielle Risiko durch die Klimakrise abzufedern.
- `c05585d8490a00ed6a2d` · `2026-08-18-wohngebaeudeversicherung-vergleich-worauf-du-achten-musst` · Der Artikel versäumt es, die Klimakrise als Ursache für das steigende Risiko zu benennen; laut vzbv nimmt Extremwetter zu, was den Elementarschutz zur finanziellen Notwendigkeit macht.
- `cbe3541943b9f672a035` · `2026-08-18-wohngebaeudeversicherung-vergleich-worauf-du-achten-musst` · Der relevante Regulierungsrahmen fehlt: Der vzbv fordert von der Bundesregierung eine Weiterentwicklung der im Koalitionsvertrag angekündigten Elementarschadenversicherung.
- `de2155e8bea3393a4885` · `2026-08-18-wohngebaeudeversicherung-vergleich-worauf-du-achten-musst` · Es fehlt der Hinweis auf den aktuellen Regulierungsrahmen; der VZBV verweist auf die im Koalitionsvertrag angekündigte Weiterentwicklung der Elementarschadenversicherung.
- `e123244a63264d09c1c0` · `2026-08-18-wohngebaeudeversicherung-vergleich-worauf-du-achten-musst` · Der Artikel nennt keine Marktdaten zur Verbreitung des Elementarschutzes; laut VZBV sind aktuell rund acht Millionen Wohngebäude in Deutschland nicht gegen Naturgefahren versichert.
- `8f979be0c97c3b1b430f` · `2026-08-24-preisgarantie-gas-so-schuetzt-du-dich-vor-preisspruengen` · Unklar, welche Preisbestandteile exakt von einer Preisgarantie erfasst werden; die Aussage fehlt an einer konkreten Definition.
- `98d628db587d892c4b1b` · `2026-08-24-preisgarantie-gas-so-schuetzt-du-dich-vor-preisspruengen` · Keine Quelle belegt, dass für die Grundversorgung strengere Regeln nach § 5 StromGVV/GasGVV gelten.
- `a695026c0271f3b73c46` · `2026-08-24-preisgarantie-gas-so-schuetzt-du-dich-vor-preisspruengen` · Die pauschale Aussage, dass bei jeder einseitigen Preisänderung grundsätzlich Sonderkündigungsrecht besteht, ist zu allgemein und nennt keine gesetzlichen Voraussetzungen.
- `ae5c1cc959922995cf1b` · `2026-08-24-preisgarantie-gas-so-schuetzt-du-dich-vor-preisspruengen` · Keine Quelle belegt, dass beim Lieferantenwechsel der technische Anschluss unverändert bleibt und bei Verzögerung Grund‑ oder Ersatzversorgung greift.
- `955e7ce750cd60cbfb4c` · `2026-08-26-warmwasser-sparen-rechnung-hinter-dem-hahn` · Die Annahme einer stabilen Tarifbasis ist riskant, da Anbieter trotz langjähriger Preisgarantien die Belieferung kurzfristig einstellen können, was Sammelklagen der VZBV nach sich zieht.
- `dc1e5d50a58f50e0ade1` · `2026-08-31-nachtstrom-tarife-wann-sich-ein-doppeltarifzaehler-noch-lohnt` · Die verlinkte Seite der Bundesnetzagentur ist eine reine Navigations-Übersicht und enthält keine der im Text versprochenen Beschreibungen zu Tarifbestandteilen oder Preisregelungen.
- `3a607c5a8d1ea38f6b9c` · `2026-09-07-heizkosten-senken-mit-diesen-strategien-sparst-du-sofort` · Die Verbraucherzentrale nennt rund 6 % weniger Heizenergie pro Grad als Faustwert im Modellfall.
- `7da9383cbc6a45e1a3ac` · `2026-09-20-finanzieller-puffer-wie-viel-notgroschen-ist-genug` · Der Modellwert für Lebensmittel (320 €) wird nicht mit der aktuellen Preissteigerung von +0,4 % abgeglichen, um die Validität der Kalkulationsbasis zu stützen.
- `da7852bcca291061c39b` · `2026-09-20-finanzieller-puffer-wie-viel-notgroschen-ist-genug` · Die Modellrechnung für Fixkosten berücksichtigt nicht die spezifische Teuerung bei Energie (+12,7 %), was bei der Kalkulation von Strom und Gas zu einer Unterdeckung führen kann.
- `cbc90c8599328f2fab9b` · `2026-09-20-gasrechnung-senken-spaetsommer-check-spart-hunderte-euro` · Keine Quelle für den behaupteten Preis von 1 Cent pro kWh bei 18.000 kWh Jahresverbrauch, obwohl im Text 180 € Jahresersparnis gerechnet werden.
- `74ebb28f8045ce060b8e` · `2026-09-30-last-minute-urlaub-so-schnappst-du-dir-das-sommer-schnaepp` · Keine Quelle für die Angabe, dass Nachlässe von bis zu 50 % nur Einzelfälle sind.
- `a67440a0785b3016ff83` · `2026-10-05-erster-eigener-haushalt-fixkosten-richtig-ordnen` · Ein Wechsel ist heute meist in wenigen Wochen erledigt.
- `c92de62eaad3f27928c1` · `2026-10-05-erster-eigener-haushalt-fixkosten-richtig-ordnen` · Der Gesetzgeber begrenzt die erste Bindung auf höchstens zwei Jahre. Danach kannst du mit einem Monat Vorlauf aussteigen.
- `25d6b9a720f981e8e9df` · `2026-10-07-7-gewohnheiten-fuer-finanzielle-freiheit` · Bei der Bewertung flexibler Kosten sollte die moderate Preisentwicklung bei Nahrungsmitteln (+0,4 %) den stark steigenden Energiekosten gegenübergestellt werden, um Sparpotenziale zu priorisieren.
- `c877eeff8842942c0071` · `2026-10-07-7-gewohnheiten-fuer-finanzielle-freiheit` · Die allgemeine Budget-Transparenz ist ohne Einbezug der Inflationsrate von 2,8 % unvollständig, da Preissteigerungen die Planungssicherheit der 'festen Kosten' kontinuierlich untergraben.
- `13f8cc92fccd1df81bd0` · `2026-10-07-campingurlaub-2026-clever-sparen-ohne-komfortverlust` · Ein teurerer Platz kann sich lohnen, wenn er wichtige Leistungen schon enthält.
- `a1617bdcc28149802f6d` · `2026-10-07-campingurlaub-2026-clever-sparen-ohne-komfortverlust` · Ein günstiger Stellplatz kann mehr Fahrten oder zusätzliche Anschaffungen nötig machen.
- `9593e535bce55f4283e6` · `2026-10-07-handyvertrag-kuendigen-raus-aus-der-kostenfalle-verlaengerung` · Die Empfehlung zum Preisvergleich lässt den aktuellen Marktdruck (sinkende Umsätze bei O2) außer Acht, der für die Verhandlung von Rückholangeboten bei Kündigung entscheidend sein kann.
- `5204dfa2373f7ace266c` · `2026-10-07-urlaub-sparen-7-clevere-wege-deine-kasse-zu-fuellen` · Keine Quelle belegt die Empfehlung der Verbraucherzentrale, größere Ausgaben vorauszuplanen.
- `d6c7c3fa163d2d132d7f` · `2026-10-07-urlaub-sparen-7-clevere-wege-deine-kasse-zu-fuellen` · Keine Quelle belegt, dass der erste angezeigte Preis selten die ganze Reise abdeckt.
- `4d0125136c5b940946e4` · `2026-10-09-energiekosten-senken-smarte-helfer-fuer-den-haushalt` · Lichtsteuerung: Bedarfssteuerung – 2 bis 5 % des Stromverbrauchs.
- `7c2624072c861d136c96` · `2026-10-12-dein-weg-zu-geringeren-monatskosten-schritt-fuer-schritt` · Die pauschale Behauptung zu Preisunterschieden zwischen Standardtarifen und Angeboten ist ein Marktdatum ohne Beleg oder eigene Messung (Regel 9a/9e).
- `160952f2b75799295e08` · `2026-10-12-kleine-energiespar-tricks-die-deine-kosten-sofort-senken` · Die wichtige Unterscheidung zwischen teurer Grundversorgung und Sonderverträgen fehlt; fast jeder zweite Haushalt kennt diesen preisentscheidenden Unterschied nicht.
- `b7469099f04c0a8ccca5` · `2026-10-12-kleine-energiespar-tricks-die-deine-kosten-sofort-senken` · Der Referenzwert von 6 % Heizkostenersparnis wird der Verbraucherzentrale zugeschrieben, findet sich jedoch in keiner der bereitgestellten Fachquellen der VZBV.
- `5c63bac8285f4680dae4` · `2026-10-12-waermepumpe-vs-gasheizung-2026-so-entscheidest-du-richtig` · Staatliche Zuschüsse senken deinen Eigenanteil in der Beispielrechnung unten um bis zu 70 %
- `04ae33652c1c5eb4e2b8` · `2026-10-24-bankgebuehren-senken-7-schritte-zum-guenstigeren-konto` · Ein kurzer Check spart dir oft mehrere hundert Euro im Jahr.
- `5223a3c7287ff81939cd` · `2026-10-24-bankgebuehren-senken-7-schritte-zum-guenstigeren-konto` · Faustregel: ... mehr als 5 % deines Nettoeinkommens ... Meist sinken diese Kosten um über 80 %
- `bc0e4f2eb357a682c674` · `2026-10-24-bankgebuehren-senken-7-schritte-zum-guenstigeren-konto` · Bei einem normalen Einkommen sollten die Gebühren fast Null sein.
- `0d1977a0b6a7b59136f2` · `2026-10-24-energieeffizienz-im-haushalt-5-schnelle-spartricks` · Die Bezeichnung als 'beste Tarife' ist ein Superlativ ohne messbare Daten oder eigene Vergleichsmetrik.
- `c50fa5aac65321c98175` · `2026-10-27-frugalismus-familie-clever-sparen-ohne-verzicht` · Die massive Preissteigerung bei Energie von +12,7 % wird nicht als Ursache für die „Anspannung“ bei der Abrechnung angeführt, obwohl die Quelle dies explizit ausweist.
- `fbf03940d647d0866136` · `2026-10-27-frugalismus-familie-clever-sparen-ohne-verzicht` · Der Artikel versäumt es, die aktuelle Inflationsrate von +2,6 % (Stand November 2026) zu nennen, um den beschriebenen finanziellen Druck statistisch zu untermauern.
- `cf60024b74a5e86b50c0` · `2026-10-28-flugvergleich-im-winter-so-findest-du-echte-billigfluege` · Die statistische Aussage zur Preisgünstigkeit von Dienstag und Mittwoch ist eine Marktprognose ohne Beleg in der genannten Quelle.
- `05a80f9df75d17566a35` · `2026-10-28-oekostrom-anbieter-wechseln-sicher-gruen-und-bezahlbar` · Preiserhöhungen können trotz vertraglicher Bindung unzulässig sein, wie ein erfolgreiches Urteil gegen ExtraEnergie wegen unberechtigter Erhöhungen zeigt.
- `294a7c7c900cfc2ad45e` · `2026-10-28-oekostrom-anbieter-wechseln-sicher-gruen-und-bezahlbar` · Eine Preisgarantie bietet keine absolute Sicherheit; Anbieter wie 'grüüün' stellten trotz 10-jähriger Garantie die Belieferung kurzfristig ein.
- `41a98db8e5c79ed64da6` · `2026-10-28-oekostrom-anbieter-wechseln-sicher-gruen-und-bezahlbar` · Die Markttransparenz wird regulatorisch durch die neue Festlegung HEDWIG der Bundesnetzagentur zur Erhebung von Energiemarktdaten gestützt.
- `bd24be597976801c89c2` · `2026-10-28-oekostrom-anbieter-wechseln-sicher-gruen-und-bezahlbar` · Die Unkenntnis über Tarifunterschiede ist ein quantifizierbares Marktrisiko: 49 % der Haushalte kennen den Unterschied zwischen Grundversorgung und Sondervertrag nicht.
- `c08b944bb13dd55b2193` · `2026-10-28-oekostrom-anbieter-wechseln-sicher-gruen-und-bezahlbar` · Erklärung, dass Ökostromtarif den Verbrauch Strom aus grünen Quellen zuordnet, aber nicht exakt liefert, ohne Quellenangabe
- `c5f8ad70e876aa5dc07d` · `2026-10-28-oekostrom-anbieter-wechseln-sicher-gruen-und-bezahlbar` · Eine Preisgarantie schützt nicht vor plötzlicher Einstellung der Belieferung; der Anbieter 'grüüün' kündigte dies trotz 10-jähriger Garantie zum 31.10.2026 an (vzbv prüft Sammelklage).
- `e794266c45e96d579c02` · `2026-10-28-oekostrom-anbieter-wechseln-sicher-gruen-und-bezahlbar` · Die Markttransparenz wird Ende 2026 durch die neue HEDWIG-Festlegung der Bundesnetzagentur zur Veröffentlichung von Energiemarktdaten regulatorisch verschärft.
- `e8fda8bf680cbcccf982` · `2026-10-28-oekostrom-anbieter-wechseln-sicher-gruen-und-bezahlbar` · Aussage, dass im Jahr 2026 viele Zähler digital sind
- `eba3aa50dc083b67f7ed` · `2026-10-28-oekostrom-anbieter-wechseln-sicher-gruen-und-bezahlbar` · Garantien schützen nicht faktisch vor Preissprüngen, da Anbieter (z. B. ExtraEnergie) unzulässige Erhöhungen vornahmen, die gerichtlich gestoppt werden mussten.
- `f4d56a75ae2d0043e372` · `2026-10-28-oekostrom-anbieter-wechseln-sicher-gruen-und-bezahlbar` · Preisgarantie‑Definitionen (Voll‑ vs. Nettopreisgarantie) ohne klare Quellenangabe
- `f51de60f63472dd2c3dc` · `2026-10-28-oekostrom-anbieter-wechseln-sicher-gruen-und-bezahlbar` · Behauptung, dass Neukunden‑Boni meist nur im ersten Jahr gelten und danach die Preise stark steigen
- `f93c9b2ca81b485fbc4a` · `2026-10-28-oekostrom-anbieter-wechseln-sicher-gruen-und-bezahlbar` · Die Relevanz der Aufklärung ist hoch, da laut vzbv-Gutachten 49 Prozent der Haushalte den Unterschied zwischen Grundversorgung und Sonderverträgen nicht kennen.
- `3d7a8571394455828972` · `2026-10-30-gaspreiserhoehung-sonderkuendigungsrecht-raus-aus-dem` · Die Aufforderung zur Klärung der Vertragsart ist für viele Leser eine Hürde, da laut Gutachten 49 Prozent der Haushalte den Unterschied zwischen Grundversorgung und Sondervertrag nicht kennen.
- `66b86a915dfbf0cbd0b4` · `2026-10-30-gaspreiserhoehung-sonderkuendigungsrecht-raus-aus-dem` · Die als Beleg genannte Seite der Bundesnetzagentur ist eine allgemeine Themenübersicht und belegt keine konkreten Preis-Trends oder die Pauschale, dass Grundversorgungstarife teurer sind.
- `b1a7022065cbd04a0da2` · `2026-10-30-gaspreiserhoehung-sonderkuendigungsrecht-raus-aus-dem` · Die Grundversorgung ist gesetzlich geregelt. Jeder Haushalt bekommt dort Gas.
- `b773c4f38a8bff927592` · `2026-10-30-gaspreiserhoehung-sonderkuendigungsrecht-raus-aus-dem` · Eine Preisgarantie bietet keinen absoluten Schutz vor einseitiger Beendigung der Belieferung, wie aktuelle Verfahren gegen Anbieter zeigen, die trotz Garantie die Lieferung einstellen.
- `c633e5a55e66db2a6b8c` · `2026-10-30-gaspreiserhoehung-sonderkuendigungsrecht-raus-aus-dem` · Es fehlt der Hinweis auf den Regulierungsrahmen für Beschwerden und Schlichtungsverfahren (Schlichtungsstelle Energie), falls der Versorger das Sonderkündigungsrecht verweigert.
- `44f5c5a9286b731dc6f3` · `2026-11-01-energieeffiziente-geraete-so-sinken-deine-fixkosten` · Seit 2021 gibt es eine neue Skala von A bis G; alte Bezeichnungen wie A+++ wurden abgeschafft.
- `473ba166be861aa018e8` · `2026-11-01-energieeffiziente-geraete-so-sinken-deine-fixkosten` · Die besten Tarife findest du über unseren Partner‑Vergleich.
- `567db5c17f67e9e010a9` · `2026-11-01-energieeffiziente-geraete-so-sinken-deine-fixkosten` · Der Strompreis liegt bei 0,40 € pro kWh.
- `cf3382a7c7895a57c72f` · `2026-11-01-energieeffiziente-geraete-so-sinken-deine-fixkosten` · Ein alter Kühlschrank verbraucht 350 kWh pro Jahr, ein neues Gerät der Klasse A 100 kWh pro Jahr.
- `e7cc7f311e7496ef0a40` · `2026-11-01-energieeffiziente-geraete-so-sinken-deine-fixkosten` · Ein hocheffizientes Gerät der Klasse A kostet im Laden oft mehr als ein Modell der Kategorie C oder D.
- `2e13614d0439afbe45d7` · `2026-11-10-fenster-abdichten-so-stoppst-du-zugluft-an-alten-rahmen` · Ein Haus braucht immer einen gewissen Luftaustausch; hermetisches Verschließen erhöht Luftfeuchtigkeit
- `33bbada850220b68555f` · `2026-11-10-fenster-abdichten-so-stoppst-du-zugluft-an-alten-rahmen` · Abdichten reduziert Schall von außen
- `ad78f8828672acd54a15` · `2026-11-10-fenster-abdichten-so-stoppst-du-zugluft-an-alten-rahmen` · Schaumstoffstreifen halten nur 1‑2 Jahre
- `22bf3cc75ff090026952` · `2026-11-16-die-50-30-20-regel-bringt-ordnung-wohin-mit-dem-gehalt` · Die 50‑30‑20‑Regel ist für fast jedes Einkommen geeignet.
- `63842a5456fc12f1c90e` · `2026-11-16-die-50-30-20-regel-bringt-ordnung-wohin-mit-dem-gehalt` · Regelmäßige Vertragschecks können die Fixlast senken und den Spielraum für Wünsche erhöhen.
- `676ef4593c35f53c18f1` · `2026-11-16-die-50-30-20-regel-bringt-ordnung-wohin-mit-dem-gehalt` · Faustregel: Fixkosten > 60 % erfordern Handlungsbedarf
- `e7c56c7e5d7324a7324d` · `2026-11-16-die-50-30-20-regel-bringt-ordnung-wohin-mit-dem-gehalt` · Die 60-Prozent-Schwelle für Fixkosten wird als pauschale Faustregel ohne Quellenbeleg oder Datengrundlage angeführt.
- `f08252247ff51df5074e` · `2026-11-16-die-50-30-20-regel-bringt-ordnung-wohin-mit-dem-gehalt` · Wenn deine Fixkosten dauerhaft mehr als 60 % deines Nettoeinkommens fressen, besteht dringender Handlungsbedarf bei deinen Verträgen.
- `f23c87ce3ee2be2ed7f4` · `2026-11-16-die-50-30-20-regel-bringt-ordnung-wohin-mit-dem-gehalt` · Beim Abschluss über einen Link erhalten wir eine Provision – für dich entstehen keine Mehrkosten.
- `f4ecb817eaa3ce1f2c2f` · `2026-11-16-die-50-30-20-regel-bringt-ordnung-wohin-mit-dem-gehalt` · Ein automatisiertes System hilft dabei, das Geld einteilen lernen dauerhaft umzusetzen.
- `132f115281c0b3eeec27` · `2026-11-18-gas-anbieter-wechseln-strategien-gegen-hohe-heizkosten` · Der Hinweis, man habe meist nur zwei Wochen Zeit für die Kündigung, fehlt eine Quellenangabe.
- `3089c1619ee4735513b4` · `2026-11-18-gas-anbieter-wechseln-strategien-gegen-hohe-heizkosten` · Der Artikel behauptet, ein Wechsel sei technisch sicher und ohne Unterbrechung der Versorgung möglich, liefert aber keinen Nachweis dafür.
- `bbe384d44dcda4d6e7ee` · `2026-11-18-gas-anbieter-wechseln-strategien-gegen-hohe-heizkosten` · Es wird angegeben, dass viele Versorger den Preis nach dem ersten Jahr anheben, ohne dafür eine Quelle zu nennen.
- `867189db96f7f3f0b59b` · `2026-12-07-notgroschen-hoehe-wie-viel-puffer-brauchst-du-wirklich` · Der Ratgeber thematisiert die Sicherheit der Einlagen, lässt aber den aktuellen Regulierungsrahmen für die Stabilität der Institute (Ratings) aus. Die EZB hat die Übergangsregelung für Ratings, die staatliche Unterstützung einpreisen, bis zum 31.12.2027 verlängert.
- `e89f7062136b15dde8b1` · `2026-12-07-notgroschen-hoehe-wie-viel-puffer-brauchst-du-wirklich` · Wer 50.000 € (Modellwert) unverzinst liegen lässt, verliert Kaufkraft durch Inflation.
- `1c3b312ea78cfd6b7026` · `2026-12-09-heizung-wartung-gaskosten-im-spaetsommer-clever-senken` · Für den Tarifvergleich fehlt der Hinweis auf die neue regulatorische Festlegung (HEDWIG) zur verbesserten Veröffentlichung von Energiemarktdaten durch die Aufsichtsbehörde.
- `53821fc84577e672d420` · `2026-12-09-heizung-wartung-gaskosten-im-spaetsommer-clever-senken` · Bei der Warnung vor Kostenfallen fehlen Hinweise auf unzulässige Preiserhöhungen in Sonderverträgen, gegen die Verbraucherschützer bereits erfolgreich Sammelklagen geführt haben.
- `5df44bc6441982728e63` · `2026-12-09-heizung-wartung-gaskosten-im-spaetsommer-clever-senken` · Der Artikel nutzt den Begriff Grundversorgung für eine Ersparnisrechnung, ohne zu klären, dass laut Gutachten 49 % der Haushalte den Unterschied zum Sondervertrag gar nicht kennen.
- `84a569ed8fd6948f252b` · `2026-12-09-heizung-wartung-gaskosten-im-spaetsommer-clever-senken` · Die Behauptung saisonaler Preisvorteile im Oktober ist eine unbelegte Marktprognose; die Bundesnetzagentur hat erst im November 2026 Regeln zur Erhebung valider Marktdaten (HEDWIG) festgelegt.
- `9c5588a2756c7e523d84` · `2026-12-09-heizung-wartung-gaskosten-im-spaetsommer-clever-senken` · Der Artikel suggeriert Planungssicherheit durch Kündigungsfristen, lässt aber das Risiko eines plötzlichen Belieferungsstopps durch den Anbieter (trotz Preisgarantie) unerwähnt.
- `a94cc3c5c90095a1e19f` · `2026-12-09-heizung-wartung-gaskosten-im-spaetsommer-clever-senken` · Bei Preiserhöhungen wird nur der Wechsel als Option genannt; dass Erhöhungen rechtlich unzulässig sein können und erfolgreich beklagt wurden, wird nicht erwähnt.
- `25d501487b22419f2535` · `2026-12-16-gaspreisgarantie-nutzen-so-sicherst-du-dir-stabile-tarife` · Eine Preisgarantie schützt nicht zwingend vor plötzlicher Einstellung der Belieferung; ein Anbieter beendete die Versorgung trotz 10-jähriger Garantieankündigung kurzfristig zum 31.10.2026.
- `372a30ac7880a7039c1a` · `2026-12-16-gaspreisgarantie-nutzen-so-sicherst-du-dir-stabile-tarife` · Die Stabilität der vom Versorger beeinflussbaren Preisbestandteile ist rechtlich oft strittig; Gerichte mussten Preiserhöhungen aus 2022 trotz Garantien für unzulässig erklären.
- `acb553260430ccc2c9d8` · `2026-12-16-gaspreisgarantie-nutzen-so-sicherst-du-dir-stabile-tarife` · Für die Marktprüfung ist die neue Festlegung HEDWIG der Bundesnetzagentur zur Veröffentlichung von Energiemarktdaten relevant, die im November 2026 erlassen wurde.
- `db089bda4286a65b7bb9` · `2026-12-16-gaspreisgarantie-nutzen-so-sicherst-du-dir-stabile-tarife` · Der Ratgeber setzt die Kenntnis der Tarifunterschiede voraus, obwohl 49 % der Haushalte den Unterschied zwischen Grundversorgung und Sonderverträgen nicht kennen.

## `2026-08-10-dsl-wechselbonus-sichern`

- Offene Live-Befunde: **1**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `1b7c9b9cac0290f71242` | luecke | **neu** | 10 € in Zeile 24 ohne Kennzeichnung · 25 € in Zeile 24 ohne Kennzeichnung | Aktuelle Wechselangebote ermöglichen oft Einsparungen von ca. 10 € bis 25 € pro Monat im Vergleich zu veralteten Best… |

### `1b7c9b9cac0290f71242`

**Befund:** Aktuelle Wechselangebote ermöglichen oft Einsparungen von ca. 10 € bis 25 € pro Monat im Vergleich zu veralteten Bestandskundentarifen.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 24: 10 € – **ohne** Kennzeichnung
- Heute in Zeile 24: 25 € – **ohne** Kennzeichnung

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

- Offene Live-Befunde: **6**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `30caa57be394afb62947` | luecke | 2026-12-07 · 7. Entscheidung | nicht mehr im Text: 11,93 Cent | Für den angeführten BDEW-Durchschnittspreis von 11,93 Cent/kWh fehlt in den Recherche-Fundstellen ein entsprechender… |
| `32a3ea879f2cf126b3a7` | luecke | 2026-12-07 · 7. Entscheidung | kein Wert genannt (Aussage/Präzision) | Der Artikel lässt den in der Quelle explizit genannten Regulierungsrahmen der 'Unternehmenspflichten' unerwähnt, der… |
| `58c4402b0ff3bc45d5cc` | luecke | 2026-12-10 · 3. Entscheidung | kein Wert genannt (Aussage/Präzision) | Die genannten Sonderkündigungsrechte bei einseitiger Preiserhöhung werden in den bereitgestellten Quellen nicht behan… |
| `5a33a73fefff74aa0a57` | luecke | 2026-12-10 · 3. Entscheidung | kein Wert genannt (Aussage/Präzision) | Keine Quelle aus den bereitgestellten URLs bestätigt die Pflicht zur ein‑monatigen Vorabinformation bei Preisänderung… |
| `c583efe1ce02df3ca2d7` | luecke | 2026-12-07 · 7. Entscheidung | nicht mehr im Text: 360 € | Die im Artikel genannte Ersparnis-Berechnung der Bundesnetzagentur für Januar 2026 (360 €) wird durch die allgemeine… |
| `d6ae25dfbe5a1b2f622d` | luecke | 2026-12-10 · 3. Entscheidung | kein Wert genannt (Aussage/Präzision) | Keine der angegebenen Quellen erklärt die Funktionsweise von Pakettarifen und die mögliche Verfall‑Risiken bei Unterv… |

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

### `58c4402b0ff3bc45d5cc`

**Befund:** Die genannten Sonderkündigungsrechte bei einseitiger Preiserhöhung werden in den bereitgestellten Quellen nicht behandelt.

**Frühere Entscheidung (2026-12-10):** KI-Autopilot

> [erledigt] Im heutigen Artikel wird kein Satz mit dem Wortlaut „Steigt der Preis einseitig, hast du ein Sonderkündigungsrecht: Du kannst zum Zeitpunkt der Änderung kündigen.“ gefunden. Der Text spricht lediglich von der Prüfung eines Preisschreibens und einer möglichen Beratung, aber nicht von einem generellen Sonderkündigungsrecht. Daher liegt kein falscher Fakt vor. [KI-Autopilot (groq); Plausibilität: Stelle nicht mehr wörtlich im Text]

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `5a33a73fefff74aa0a57`

**Befund:** Keine Quelle aus den bereitgestellten URLs bestätigt die Pflicht zur ein‑monatigen Vorabinformation bei Preisänderungen für Haushaltskunden.

**Frühere Entscheidung (2026-12-10):** KI-Autopilot

> [erledigt] Die beanstandete Aussage zur einmonatigen Vorabinformationspflicht bei Preisänderungen ist im aktuellen Text nicht mehr enthalten. [KI-Autopilot (gemini); Plausibilität: Stelle nicht mehr wörtlich im Text]

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `c583efe1ce02df3ca2d7`

**Befund:** Die im Artikel genannte Ersparnis-Berechnung der Bundesnetzagentur für Januar 2026 (360 €) wird durch die allgemeine Übersichtsseite der Behörde nicht gestützt.

**Frühere Entscheidung (2026-12-07):** KI-Autopilot

> [erledigt] Fortgeltung: Seit der Entscheidung vom 2026-12-05 (Frank Hartung) wurde der Text nur typografisch oder betrieblich geändert (Groß-/Kleinschreibung, Leerzeichen, Links, Betriebsflächen); der Wortlaut der Aussagen ist identisch. Die Entscheidung gilt fort. Deterministisch geprüft vom KI-Autopiloten.

- Im heutigen Text nicht mehr vorhanden: 360 €

### `d6ae25dfbe5a1b2f622d`

**Befund:** Keine der angegebenen Quellen erklärt die Funktionsweise von Pakettarifen und die mögliche Verfall‑Risiken bei Unterverbrauch.

**Frühere Entscheidung (2026-12-10):** KI-Autopilot

> [erledigt] Die beanstandete Aussage zum Verfall von Energiemengen wurde entfernt. Der heutige Text enthält stattdessen einen neutralen Hinweis, die vertraglichen Regeln für Mehr- oder Minderverbrauch bei Pakettarifen selbst zu prüfen. [KI-Autopilot (gemini); Plausibilität: Stelle nicht mehr wörtlich im Text]

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-08-14-gasrechnung-senken-fehler-im-spaetsommer-vermeiden`

- Offene Live-Befunde: **2**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `15d4cb6e0ced7db9fe34` | luecke | **neu** | 18.000 kWh in Zeile 42 ohne Kennzeichnung · 180 € in Zeile 42 ohne Kennzeichnung | Bei angenommenen 18.000 kWh im Jahr ergibt ein Cent Unterschied je kWh rechnerisch 180 € im Jahr. |
| `d1c2882100e34a8e3f00` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Ein sehr kleiner Preis je kWh geht oft mit einem hohen Grundpreis einher. |

### `15d4cb6e0ced7db9fe34`

**Befund:** Bei angenommenen 18.000 kWh im Jahr ergibt ein Cent Unterschied je kWh rechnerisch 180 € im Jahr.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 42: 18.000 kWh – **ohne** Kennzeichnung
- Heute in Zeile 42: 180 € – **ohne** Kennzeichnung

### `d1c2882100e34a8e3f00`

**Befund:** Ein sehr kleiner Preis je kWh geht oft mit einem hohen Grundpreis einher.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-08-17-abos-und-vertraege-stiller-posten-haushaltsplan`

- Offene Live-Befunde: **1**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `3a3269aa4a2e95d780ad` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Ein Jahresabo ohne Abbuchung im letzten Monat ist im Haushalt trotzdem eine laufende Verpflichtung |

### `3a3269aa4a2e95d780ad`

**Befund:** Ein Jahresabo ohne Abbuchung im letzten Monat ist im Haushalt trotzdem eine laufende Verpflichtung

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-08-18-wohngebaeudeversicherung-vergleich-worauf-du-achten-musst`

- Offene Live-Befunde: **21**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `06c02adb918539c238ae` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Es fehlt der Hinweis auf den Regulierungsrahmen zur im Koalitionsvertrag angekündigten Weiterentwicklung der Elementa… |
| `0b56f83262a9287aa88a` | luecke | **neu** | 8.000 € in Zeile 63 ohne Kennzeichnung · 15.000 € in Zeile 63 ohne Kennzeichnung | wenn ein einzelner Schaden schnell 8.000 € oder 15.000 € kosten kann |
| `1250f1754d0a4bb1bf2b` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Die Begründung für das Risiko bleibt vage. Die Fundstelle präzisiert, dass das finanzielle Risiko für Eigentümer durc… |
| `271a1deaa6d916cbdf35` | luecke | **neu** | 580 € in Zeile 132 ohne Kennzeichnung · 285 € in Zeile 133 ohne Kennzeichnung · 395 € in Zeile 134 ohne Kennzeichnung · 735 € in Zeile 135 ohne Kennzeichnung | alter Standardtarif ... 580 € \| günstiger Basistarif ... 285 € \| starker Tarif ... 395 € \| teurer Filialtarif ...… |
| `3079351263f58920fe35` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Ein Aufpreis von ein paar zig oder einigen hundert Euro pro Jahr wirkt plötzlich klein |
| `3c00a2866c1ae39221a6` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Es fehlt die Einordnung der Marktlage: Rund acht Millionen Wohngebäude in Deutschland verfügen aktuell über keinen Sc… |
| `3f2884379fc837769bc7` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Elementarschutz ist oft ein extra Baustein |
| `57081ee4e7dd07aeb8ad` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Der Artikel nennt keine Marktdaten zur Verbreitung des Schutzes. Laut VZBV sind rund acht Millionen Wohngebäude in De… |
| `5769c3c4a5d0d1633494` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Elementarschutz ist oft ein extra Baustein. |
| `77f731c5501a6b8f3c6f` | luecke | **neu** | 420 € in Zeile 120 ohne Kennzeichnung · 500 € in Zeile 71 ohne Kennzeichnung · 380 € in Zeile 121 ohne Kennzeichnung · 1.000 € in Zeile 122 ohne Kennzeichnung · 340 € in Zeile 122 ohne Kennzeichnung | ohne Selbstbeteiligung \| 420 € \| 500 € Selbstbeteiligung \| 380 € \| 1.000 € Selbstbeteiligung \| 340 € |
| `7890acbc296922e688ac` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Die Deklaration als "wichtigste Vergleichsregel" ist ein unbelegtes Pauschalurteil; die Fundstellen priorisieren stat… |
| `801e27d72e94324054bb` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Die Begründung für die Relevanz bleibt allgemein; die Quelle präzisiert das finanzielle Risiko durch die Klimakrise u… |
| `80b7cbed15a631a51e6a` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Die Begründung für die Wichtigkeit des Schutzes sollte den direkten Zusammenhang mit der Klimakrise und der Zunahme v… |
| `91c4c4469ebbe25123e2` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Der Artikel nennt keine Marktdaten zur Versicherungslücke; laut VZBV sind rund acht Millionen Wohngebäude in Deutschl… |
| `a4bf64b9c8e925f6b4a1` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Der Artikel nennt keine Marktdaten zur Verbreitung des Schutzes; laut vzbv sind rund acht Millionen Wohngebäude in De… |
| `a68e23b0ffab97e91916` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Standard sind meist Feuer, Leitungswasser, Sturm und Hagel. |
| `b0c9d35baec72cee98cf` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Der relevante Regulierungsrahmen fehlt; der vzbv fordert aktuell eine gesetzliche Weiterentwicklung (Pflichtversicher… |
| `c05585d8490a00ed6a2d` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Der Artikel versäumt es, die Klimakrise als Ursache für das steigende Risiko zu benennen; laut vzbv nimmt Extremwette… |
| `cbe3541943b9f672a035` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Der relevante Regulierungsrahmen fehlt: Der vzbv fordert von der Bundesregierung eine Weiterentwicklung der im Koalit… |
| `de2155e8bea3393a4885` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Es fehlt der Hinweis auf den aktuellen Regulierungsrahmen; der VZBV verweist auf die im Koalitionsvertrag angekündigt… |
| `e123244a63264d09c1c0` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Der Artikel nennt keine Marktdaten zur Verbreitung des Elementarschutzes; laut VZBV sind aktuell rund acht Millionen… |

### `06c02adb918539c238ae`

**Befund:** Es fehlt der Hinweis auf den Regulierungsrahmen zur im Koalitionsvertrag angekündigten Weiterentwicklung der Elementarschadenversicherung, was für die langfristige Planung relevant ist.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `0b56f83262a9287aa88a`

**Befund:** wenn ein einzelner Schaden schnell 8.000 € oder 15.000 € kosten kann

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 63: 8.000 € – **ohne** Kennzeichnung
- Heute in Zeile 63: 15.000 € – **ohne** Kennzeichnung

### `1250f1754d0a4bb1bf2b`

**Befund:** Die Begründung für das Risiko bleibt vage. Die Fundstelle präzisiert, dass das finanzielle Risiko für Eigentümer durch die Klimakrise und die Zunahme von Extremwetter konkret wächst.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `271a1deaa6d916cbdf35`

**Befund:** alter Standardtarif ... 580 € | günstiger Basistarif ... 285 € | starker Tarif ... 395 € | teurer Filialtarif ... 735 €

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 132: 580 € – **ohne** Kennzeichnung
- Heute in Zeile 133: 285 € – **ohne** Kennzeichnung
- Heute in Zeile 134: 395 € – **ohne** Kennzeichnung
- Heute in Zeile 135: 735 € – **ohne** Kennzeichnung

### `3079351263f58920fe35`

**Befund:** Ein Aufpreis von ein paar zig oder einigen hundert Euro pro Jahr wirkt plötzlich klein

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `3c00a2866c1ae39221a6`

**Befund:** Es fehlt die Einordnung der Marktlage: Rund acht Millionen Wohngebäude in Deutschland verfügen aktuell über keinen Schutz gegen Elementarschäden wie Hochwasser oder Starkregen.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `3f2884379fc837769bc7`

**Befund:** Elementarschutz ist oft ein extra Baustein

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `57081ee4e7dd07aeb8ad`

**Befund:** Der Artikel nennt keine Marktdaten zur Verbreitung des Schutzes. Laut VZBV sind rund acht Millionen Wohngebäude in Deutschland nicht gegen Naturgefahren wie Hochwasser und Starkregen versichert.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `5769c3c4a5d0d1633494`

**Befund:** Elementarschutz ist oft ein extra Baustein.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `77f731c5501a6b8f3c6f`

**Befund:** ohne Selbstbeteiligung | 420 € | 500 € Selbstbeteiligung | 380 € | 1.000 € Selbstbeteiligung | 340 €

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 120: 420 € – **ohne** Kennzeichnung
- Heute in Zeile 71: 500 € – **ohne** Kennzeichnung
- Heute in Zeile 121: 380 € – **ohne** Kennzeichnung
- Heute in Zeile 122: 1.000 € – **ohne** Kennzeichnung
- Heute in Zeile 122: 340 € – **ohne** Kennzeichnung

### `7890acbc296922e688ac`

**Befund:** Die Deklaration als "wichtigste Vergleichsregel" ist ein unbelegtes Pauschalurteil; die Fundstellen priorisieren stattdessen die existenzielle Risikoabdeckung von Naturgefahren.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `801e27d72e94324054bb`

**Befund:** Die Begründung für die Relevanz bleibt allgemein; die Quelle präzisiert das finanzielle Risiko durch die Klimakrise und die Zunahme von Extremwetterereignissen.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `80b7cbed15a631a51e6a`

**Befund:** Die Begründung für die Wichtigkeit des Schutzes sollte den direkten Zusammenhang mit der Klimakrise und der Zunahme von Extremwetterereignissen laut Verbraucherschutz nennen.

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

### `a68e23b0ffab97e91916`

**Befund:** Standard sind meist Feuer, Leitungswasser, Sturm und Hagel.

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

## `2026-08-24-preisgarantie-gas-so-schuetzt-du-dich-vor-preisspruengen`

- Offene Live-Befunde: **4**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `8f979be0c97c3b1b430f` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Unklar, welche Preisbestandteile exakt von einer Preisgarantie erfasst werden; die Aussage fehlt an einer konkreten D… |
| `98d628db587d892c4b1b` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Keine Quelle belegt, dass für die Grundversorgung strengere Regeln nach § 5 StromGVV/GasGVV gelten. |
| `a695026c0271f3b73c46` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Die pauschale Aussage, dass bei jeder einseitigen Preisänderung grundsätzlich Sonderkündigungsrecht besteht, ist zu a… |
| `ae5c1cc959922995cf1b` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Keine Quelle belegt, dass beim Lieferantenwechsel der technische Anschluss unverändert bleibt und bei Verzögerung Gru… |

### `8f979be0c97c3b1b430f`

**Befund:** Unklar, welche Preisbestandteile exakt von einer Preisgarantie erfasst werden; die Aussage fehlt an einer konkreten Definition.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `98d628db587d892c4b1b`

**Befund:** Keine Quelle belegt, dass für die Grundversorgung strengere Regeln nach § 5 StromGVV/GasGVV gelten.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `a695026c0271f3b73c46`

**Befund:** Die pauschale Aussage, dass bei jeder einseitigen Preisänderung grundsätzlich Sonderkündigungsrecht besteht, ist zu allgemein und nennt keine gesetzlichen Voraussetzungen.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `ae5c1cc959922995cf1b`

**Befund:** Keine Quelle belegt, dass beim Lieferantenwechsel der technische Anschluss unverändert bleibt und bei Verzögerung Grund‑ oder Ersatzversorgung greift.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-08-26-handytarif-vergleichen-2026-guenstige-tarife`

- Offene Live-Befunde: **3**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `3e0c5fa74179e97866b8` | luecke | 2026-12-13 · 1. Entscheidung | 9,99 € in Zeile 31 gekennzeichnet | Preisangabe 9,99 € monatlich ohne Quelle |
| `ae90ebae2842ff9f97f1` | praezision | 2026-12-13 · 1. Entscheidung | kein Wert genannt (Aussage/Präzision) | Aussage über Downloadwert vs Gesprächsqualität ohne Beleg |
| `fcb8168c18bd423c5180` | praezision | 2026-12-13 · 1. Entscheidung | kein Wert genannt (Aussage/Präzision) | Unterschiedliche Aufgaben von 2‑Jahres‑ vs monatlich kündbarem Vertrag ohne Beleg |

### `3e0c5fa74179e97866b8`

**Befund:** Preisangabe 9,99 € monatlich ohne Quelle

**Frühere Entscheidung (2026-12-13):** KI-Autopilot

> [erledigt] Die Preisangabe von 9,99 € ist im Text explizit als Teil einer Modellrechnung ohne Bezug zu realen Marktangeboten gekennzeichnet. Gemäß Regel 1(b) ist der Befund damit erledigt. [KI-Autopilot (gemini); Plausibilität: Stelle nicht mehr wörtlich im Text]

- Heute in Zeile 31: 9,99 € – gekennzeichnet („modellrechnung“)

### `ae90ebae2842ff9f97f1`

**Befund:** Aussage über Downloadwert vs Gesprächsqualität ohne Beleg

**Frühere Entscheidung (2026-12-13):** KI-Autopilot

> [korrigiert] Im Artikel steht die Aussage "Schnelles Netz auf der Straße heißt noch lange kein klares Gespräch am Tisch", die einen Zusammenhang zwischen hoher Download‑Geschwindigkeit und Gesprächsqualität behauptet, ohne Beleg. Da die Aussage als Tatsache bleibt, muss sie abgeschwächt oder als Beispiel gekennzeichnet werden. [KI-Autopilot (groq); Text minimal korrigiert]

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `fcb8168c18bd423c5180`

**Befund:** Unterschiedliche Aufgaben von 2‑Jahres‑ vs monatlich kündbarem Vertrag ohne Beleg

**Frühere Entscheidung (2026-12-13):** KI-Autopilot

> [erledigt] Der Artikel unterscheidet zwischen 2‑Jahres‑ und monatlich kündbaren Verträgen und kennzeichnet die Aussagen als Beispielwert bzw. Empfehlung, nicht als gesicherte Marktinformation. Damit fehlt eine unqualifizierte Tatsachenbehauptung, sodass kein Korrekturbedarf besteht. [KI-Autopilot (groq); Plausibilität: Stelle nicht mehr wörtlich im Text]

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-08-26-warmwasser-sparen-rechnung-hinter-dem-hahn`

- Offene Live-Befunde: **2**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `7efbcd7a4275fe1577bb` | luecke | 2026-11-11 · 2. Entscheidung | kein Wert genannt (Aussage/Präzision) | Verweise auf die Verbraucherzentrale (Tipps zum Heizkosten sparen, Heizung optimieren) können nicht mit den angegeben… |
| `955e7ce750cd60cbfb4c` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Die Annahme einer stabilen Tarifbasis ist riskant, da Anbieter trotz langjähriger Preisgarantien die Belieferung kurz… |

### `7efbcd7a4275fe1577bb`

**Befund:** Verweise auf die Verbraucherzentrale (Tipps zum Heizkosten sparen, Heizung optimieren) können nicht mit den angegebenen Fundstellen belegt werden.

**Frühere Entscheidung (2026-11-11):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 11.11.2026)

> Am heutigen Text geprüft (SHA-256 e30b40915c72): Die verlangte Quelle steht im Abschnitt „Warum die Abrechnung oft eine eigene Zeile braucht?“ inline – „Was du selbst steuern kannst und was Sache der Anlagentechnik bleibt, beschreibt die Verbraucherzentrale im Ratgeber [Kosten für Warmwasser senken](https://www.verbraucherzentrale.“. Der Befund trifft die heutige Fassung damit nicht mehr.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `955e7ce750cd60cbfb4c`

**Befund:** Die Annahme einer stabilen Tarifbasis ist riskant, da Anbieter trotz langjähriger Preisgarantien die Belieferung kurzfristig einstellen können, was Sammelklagen der VZBV nach sich zieht.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-08-31-nachtstrom-tarife-wann-sich-ein-doppeltarifzaehler-noch-lohnt`

- Offene Live-Befunde: **1**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `dc1e5d50a58f50e0ade1` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Die verlinkte Seite der Bundesnetzagentur ist eine reine Navigations-Übersicht und enthält keine der im Text versproc… |

### `dc1e5d50a58f50e0ade1`

**Befund:** Die verlinkte Seite der Bundesnetzagentur ist eine reine Navigations-Übersicht und enthält keine der im Text versprochenen Beschreibungen zu Tarifbestandteilen oder Preisregelungen.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-09-04-finanzielle-freiheit-erreichen-denke-dich-reich`

- Offene Live-Befunde: **2**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `20c08cb650ef6e24af64` | luecke | 2026-11-11 · 2. Entscheidung | 14,9 % in Zeile 116 gekennzeichnet | Der Ratgeber vernachlässigt bei der Kalkulation der Sparfähigkeit die massive Preissteigerung bei Energie (+14,9 %),… |
| `6aafb23c0c6dbb06ce3b` | veraltet | 2026-11-11 · 2. Entscheidung | 2 % in Zeile 5 ohne Kennzeichnung · 2,8 % in Zeile 116 gekennzeichnet | Die im Rechenbeispiel zur Realrendite genutzte Inflationsrate von 2 % ist veraltet; die vorläufige Rate für Oktober 2… |

### `20c08cb650ef6e24af64`

**Befund:** Der Ratgeber vernachlässigt bei der Kalkulation der Sparfähigkeit die massive Preissteigerung bei Energie (+14,9 %), die das Budget für monatliche Sparraten erheblich belastet.

**Frühere Entscheidung (2026-11-11):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 11.11.2026)

> Der Befund ist am heutigen Text erledigt. Der Abschnitt „Energiepreise in der Kalkulation nicht vergessen“ nennt die Preissteigerung mit Quelle: „Energie ist dabei ein wesentlicher Posten: Energieprodukte kosteten laut Statistischem Bundesamt (Verbraucherpreisindex) im Oktober 2026 vorläufig 2,8 % mehr als ein Jahr zuvor“, ergänzt um die Quellenzeile (Destatis, Verbraucherpreisindex). Die frühere Feststellung „keine Energiepreise im Text“ ist durch diese spätere Ergänzung überholt.

- Heute in Zeile 116: 14,9 % – gekennzeichnet („modellwert“)

### `6aafb23c0c6dbb06ce3b`

**Befund:** Die im Rechenbeispiel zur Realrendite genutzte Inflationsrate von 2 % ist veraltet; die vorläufige Rate für Oktober 2026 beträgt laut Statistischem Bundesamt 2,8 %.

**Frühere Entscheidung (2026-11-11):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 11.11.2026)

> Die veraltete 2-%-Rate ist ersetzt: „Bei der vorläufigen Inflationsrate für Oktober 2026 von 2,8 % (Statistisches Bundesamt, Verbraucherpreisindex) verliert das Geld jedes Jahr knapp 3 % seiner Kaufkraft; das ist ein Beispielwert.“

- Heute in Zeile 5: 2 % – **ohne** Kennzeichnung
- Heute in Zeile 116: 2,8 % – gekennzeichnet („modellwert“)

## `2026-09-07-frugalismus-tipps-mehr-freiheit-durch-bewussten-konsum`

- Offene Live-Befunde: **3**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `24f05ddc03ffdd50118f` | praezision | 2026-11-11 · 4. Entscheidung | 14,9 % in Zeile 111 gekennzeichnet | Die Kalkulation der Fixkostenersparnis bei Energie (Strom/Gas) ist unpräzise, da sie den aktuellen Preisanstieg von +… |
| `4816322f061dfdc03bcd` | luecke | 2026-11-11 · 4. Entscheidung | 0,4 % in Zeile 151 gekennzeichnet | Bei den Einsparpotenzialen für Lebensmittel fehlt der Bezug zur aktuellen Preissteigerung von +0,4 % bei Nahrungsmitt… |
| `7017065ee7c74c7ae452` | veraltet | 2026-11-11 · 4. Entscheidung | 2,8 % in Zeile 174 ohne Kennzeichnung | Der Artikel nutzt Kostenszenarien für 2024/2025, während aktuelle Daten für Oktober 2026 eine Inflationsrate von +2,8… |

### `24f05ddc03ffdd50118f`

**Befund:** Die Kalkulation der Fixkostenersparnis bei Energie (Strom/Gas) ist unpräzise, da sie den aktuellen Preisanstieg von +14,9 % bei Energieprodukten nicht einbezieht.

**Frühere Entscheidung (2026-11-11):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 11.11.2026)

> Der Preisanstieg steht mit Quelle im Artikel: „Laut vorläufigem Verbraucherpreisindex des Statistischen Bundesamts lagen die Energieprodukte im Oktober 2026 um +14,9 % über dem Vorjahreswert.“ Die Fixkostenrechnung ist damit auf dem aktuellen Stand.

- Heute in Zeile 111: 14,9 % – gekennzeichnet („annahme“)

### `4816322f061dfdc03bcd`

**Befund:** Bei den Einsparpotenzialen für Lebensmittel fehlt der Bezug zur aktuellen Preissteigerung von +0,4 % bei Nahrungsmitteln.

**Frühere Entscheidung (2026-11-11):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 11.11.2026)

> Der Bezug zu Nahrungsmitteln steht mit Quelle: „Nach dem Indexstand des Statistischen Bundesamts lagen Nahrungsmittel im Oktober 2026 um +0,4 % über dem Niveau des Vorjahresmonats.“ Die Einsparpotenziale sind damit eingeordnet.

- Heute in Zeile 151: 0,4 % – gekennzeichnet („orientierungswert“)

### `7017065ee7c74c7ae452`

**Befund:** Der Artikel nutzt Kostenszenarien für 2024/2025, während aktuelle Daten für Oktober 2026 eine Inflationsrate von +2,8 % ausweisen.

**Frühere Entscheidung (2026-11-11):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 11.11.2026)

> Am heutigen Text geprüft (SHA-256 5bd6779ecdc7): Die Zahl steht weiterhin im Artikel, ist aber ausdrücklich als Modell-/Beispielwert gekennzeichnet: „## Ein Rechenbeispiel: Die Macht kleiner Beträge Nehmen wir ein bewusst vereinfachtes Beispielszenario zum Preisstand Oktober 2026 (Inflationsrate vorläufig 2,8 %, Statistisches Bundesamt, V“. Beanstandet war die Zahl OHNE Kennzeichnung; das trifft nicht mehr zu.

- Heute in Zeile 174: 2,8 % – **ohne** Kennzeichnung

## `2026-09-07-heizkosten-senken-mit-diesen-strategien-sparst-du-sofort`

- Offene Live-Befunde: **1**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `3a607c5a8d1ea38f6b9c` | luecke | **neu** | 6 % in Zeile 19 ohne Kennzeichnung | Die Verbraucherzentrale nennt rund 6 % weniger Heizenergie pro Grad als Faustwert im Modellfall. |

### `3a607c5a8d1ea38f6b9c`

**Befund:** Die Verbraucherzentrale nennt rund 6 % weniger Heizenergie pro Grad als Faustwert im Modellfall.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 19: 6 % – **ohne** Kennzeichnung

## `2026-09-09-notgroschen-die-wahrheit-ueber-das-finanzielle-polster`

- Offene Live-Befunde: **1**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `e0293a43782c64955b27` | luecke | 2026-12-08 · 1. Entscheidung | kein Wert genannt (Aussage/Präzision) | Selbstständige sollten sechs‑ bis zwölf‑Monats‑Ausgaben als Reserve planen |

### `e0293a43782c64955b27`

**Befund:** Selbstständige sollten sechs‑ bis zwölf‑Monats‑Ausgaben als Reserve planen

**Frühere Entscheidung (2026-12-08):** KI-Autopilot

> [erledigt] Im Artikel steht bereits die Empfehlung, dass Selbstständige besser mit sechs bis zwölf Monatsausgaben planen, sowohl im Überblick als auch im Abschnitt zu Selbstständigen. Da die beanstandete Aussage bereits enthalten ist, ist keine Korrektur nötig. [KI-Autopilot (groq); Plausibilität: Stelle nicht mehr wörtlich im Text]

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-09-11-standby-kosten-reduzieren-so-entlarvst-du-stromfresser`

- Offene Live-Befunde: **2**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `9d67a5e6bd11212c7c1e` | praezision | 2026-11-11 · 1. Entscheidung | kein Wert genannt (Aussage/Präzision) | Die Aussage, dass bestimmte Gerätegruppen (TV‑Ecke, Homeoffice, alte Audio‑Technik) zuerst zu senken „lohnt“, wird oh… |
| `a7f69a854430d62a4a3e` | luecke | 2026-11-11 · 1. Entscheidung | kein Wert genannt (Aussage/Präzision) | Die Empfehlung, dass ein günstigerer Arbeitspreis der zweite wichtigste Hebel sei, fehlt jede Quelle oder regulatoris… |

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

## `2026-09-20-finanzieller-puffer-wie-viel-notgroschen-ist-genug`

- Offene Live-Befunde: **2**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `7da9383cbc6a45e1a3ac` | praezision | **neu** | nicht mehr im Text: 0,4 % · 320 € in Zeile 80 ohne Kennzeichnung | Der Modellwert für Lebensmittel (320 €) wird nicht mit der aktuellen Preissteigerung von +0,4 % abgeglichen, um die V… |
| `da7852bcca291061c39b` | praezision | **neu** | nicht mehr im Text: 12,7 % | Die Modellrechnung für Fixkosten berücksichtigt nicht die spezifische Teuerung bei Energie (+12,7 %), was bei der Kal… |

### `7da9383cbc6a45e1a3ac`

**Befund:** Der Modellwert für Lebensmittel (320 €) wird nicht mit der aktuellen Preissteigerung von +0,4 % abgeglichen, um die Validität der Kalkulationsbasis zu stützen.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Im heutigen Text nicht mehr vorhanden: 0,4 %
- Heute in Zeile 80: 320 € – **ohne** Kennzeichnung

### `da7852bcca291061c39b`

**Befund:** Die Modellrechnung für Fixkosten berücksichtigt nicht die spezifische Teuerung bei Energie (+12,7 %), was bei der Kalkulation von Strom und Gas zu einer Unterdeckung führen kann.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Im heutigen Text nicht mehr vorhanden: 12,7 %

## `2026-09-20-gasrechnung-senken-spaetsommer-check-spart-hunderte-euro`

- Offene Live-Befunde: **1**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `cbc90c8599328f2fab9b` | luecke | **neu** | 1 Cent in Zeile 3 ohne Kennzeichnung · 18.000 kWh in Zeile 7 ohne Kennzeichnung · 180 € in Zeile 7 ohne Kennzeichnung | Keine Quelle für den behaupteten Preis von 1 Cent pro kWh bei 18.000 kWh Jahresverbrauch, obwohl im Text 180 € Jahres… |

### `cbc90c8599328f2fab9b`

**Befund:** Keine Quelle für den behaupteten Preis von 1 Cent pro kWh bei 18.000 kWh Jahresverbrauch, obwohl im Text 180 € Jahresersparnis gerechnet werden.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 3: 1 Cent – **ohne** Kennzeichnung
- Heute in Zeile 7: 18.000 kWh – **ohne** Kennzeichnung
- Heute in Zeile 7: 180 € – **ohne** Kennzeichnung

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

## `2026-09-30-last-minute-urlaub-so-schnappst-du-dir-das-sommer-schnaepp`

- Offene Live-Befunde: **1**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `74ebb28f8045ce060b8e` | luecke | **neu** | 50 % in Zeile 13 ohne Kennzeichnung | Keine Quelle für die Angabe, dass Nachlässe von bis zu 50 % nur Einzelfälle sind. |

### `74ebb28f8045ce060b8e`

**Befund:** Keine Quelle für die Angabe, dass Nachlässe von bis zu 50 % nur Einzelfälle sind.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 13: 50 % – **ohne** Kennzeichnung

## `2026-10-02-gasabschlag-berechnen-so-planst-du-die-heizsaison-richtig`

- Offene Live-Befunde: **7**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `04e40219cb4ff593b415` | praezision | 2026-12-07 · 3. Entscheidung | kein Wert genannt (Aussage/Präzision) | Die Angabe, dass Anbieter den Abschlag auf elf oder zwölf Raten verteilen, ist ohne Beleg ungenau, da die Ratenzahl v… |
| `1779a7cc061ccc054a53` | praezision | 2026-12-07 · 1. Entscheidung | kein Wert genannt (Aussage/Präzision) | Superlativ, dass Grundversorgung „fast sicher im teuersten Tarif des Marktes“ liegt, ohne Messdaten. |
| `1b56378df8e0324814ad` | luecke | 2026-12-07 · 1. Entscheidung | 6 % in Zeile 12 ohne Kennzeichnung | Keine Quelle belegt, dass ein Grad weniger Raumtemperatur rund 6 % Heizenergie spart. |
| `753d85e326de7fc00df0` | luecke | 2026-12-07 · 1. Entscheidung | kein Wert genannt (Aussage/Präzision) | Angabe zum Sonderkündigungsrecht nach § 41 Abs. 3 EnWG fehlt eine Quelle. |
| `799c93c89a10fc3cf267` | luecke | 2026-12-07 · 4. Entscheidung | kein Wert genannt (Aussage/Präzision) | Das Sonderkündigungsrecht bei Preiserhöhungen im Winter wird genannt, ohne regulatorische Grundlage zu nennen. |
| `cd81b3d9001b04c0a4e1` | luecke | 2026-12-07 · 3. Entscheidung | kein Wert genannt (Aussage/Präzision) | Die Behauptung, der Grundtarif der Stadtwerke sei ausschließlich eine Notversorgung und nie ein Bestpreis, ist unbelegt. |
| `cd9dc1437a57dc410aa6` | luecke | 2026-12-07 · 1. Entscheidung | kein Wert genannt (Aussage/Präzision) | Keine Quelle belegt, dass ein monatliches Zählerstand‑Ablesen ausreichend ist. |

### `04e40219cb4ff593b415`

**Befund:** Die Angabe, dass Anbieter den Abschlag auf elf oder zwölf Raten verteilen, ist ohne Beleg ungenau, da die Ratenzahl vertraglich variieren kann.

**Frühere Entscheidung (2026-12-07):** KI-Autopilot

> [korrigiert] Im Artikel steht, dass der Anbieter die Summe auf die im Vertrag vereinbarte Zahl von Raten (häufig elf oder zwölf) verteilt, ohne Quellenangabe. Diese Angabe bleibt als Tatsache erhalten und muss als Beispiel gekennzeichnet werden, um die Ungenauigkeit zu beheben. [KI-Autopilot (cloudflare); Text minimal korrigiert]

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `1779a7cc061ccc054a53`

**Befund:** Superlativ, dass Grundversorgung „fast sicher im teuersten Tarif des Marktes“ liegt, ohne Messdaten.

**Frühere Entscheidung (2026-12-07):** KI-Autopilot

> [korrigiert] Der Satz "fast sicher im teuersten Tarif des Marktes" steht noch im Artikel und ist ein unqualifizierter Superlativ ohne Daten. Er muss abgeschwächt werden, da keine Messdaten vorliegen. [KI-Autopilot (cloudflare); Text minimal korrigiert]

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `1b56378df8e0324814ad`

**Befund:** Keine Quelle belegt, dass ein Grad weniger Raumtemperatur rund 6 % Heizenergie spart.

**Frühere Entscheidung (2026-12-07):** KI-Autopilot

> [korrigiert] Im Artikel steht die Aussage "Ein Grad weniger Raumtemperatur spart nach Einschätzung der Verbraucherzentralen rund 6 % Heizenergie" als Tatsache, ohne Hinweis, dass es sich um einen Modell‑ oder Beispielwert handelt. Sie muss als solcher gekennzeichnet werden, um die fehlende Quellenangabe zu kompensieren. [KI-Autopilot (cloudflare); Text minimal korrigiert]

- Heute in Zeile 12: 6 % – **ohne** Kennzeichnung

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

### `cd81b3d9001b04c0a4e1`

**Befund:** Die Behauptung, der Grundtarif der Stadtwerke sei ausschließlich eine Notversorgung und nie ein Bestpreis, ist unbelegt.

**Frühere Entscheidung (2026-12-07):** KI-Autopilot

> [erledigt] Im Artikel wird die Grundversorgung lediglich als oft teurer und als mögliche Notversorgung beschrieben, aber es wird nicht behauptet, dass der Grundtarif der Stadtwerke ausschließlich eine Notversorgung und nie ein Bestpreis sei. Die beanstandete Aussage fehlt im Text. [KI-Autopilot (cloudflare); Plausibilität: Stelle nicht mehr wörtlich im Text]

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `cd9dc1437a57dc410aa6`

**Befund:** Keine Quelle belegt, dass ein monatliches Zählerstand‑Ablesen ausreichend ist.

**Frühere Entscheidung (2026-12-07):** KI-Autopilot

> [korrigiert] Im Artikel steht weiterhin die Aussage "Einmal im Monat reicht völlig aus..." als feste Empfehlung, ohne Hinweis, dass es sich um ein Beispiel oder Modellwert handelt. Deshalb muss die Formulierung abgeschwächt werden. [KI-Autopilot (cloudflare); Text minimal korrigiert]

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-10-05-erster-eigener-haushalt-fixkosten-richtig-ordnen`

- Offene Live-Befunde: **2**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `a67440a0785b3016ff83` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Ein Wechsel ist heute meist in wenigen Wochen erledigt. |
| `c92de62eaad3f27928c1` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Der Gesetzgeber begrenzt die erste Bindung auf höchstens zwei Jahre. Danach kannst du mit einem Monat Vorlauf ausstei… |

### `a67440a0785b3016ff83`

**Befund:** Ein Wechsel ist heute meist in wenigen Wochen erledigt.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `c92de62eaad3f27928c1`

**Befund:** Der Gesetzgeber begrenzt die erste Bindung auf höchstens zwei Jahre. Danach kannst du mit einem Monat Vorlauf aussteigen.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-10-07-7-gewohnheiten-fuer-finanzielle-freiheit`

- Offene Live-Befunde: **2**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `25d6b9a720f981e8e9df` | praezision | **neu** | nicht mehr im Text: 0,4 % | Bei der Bewertung flexibler Kosten sollte die moderate Preisentwicklung bei Nahrungsmitteln (+0,4 %) den stark steige… |
| `c877eeff8842942c0071` | praezision | **neu** | 2,8 % in Zeile 119 ohne Kennzeichnung | Die allgemeine Budget-Transparenz ist ohne Einbezug der Inflationsrate von 2,8 % unvollständig, da Preissteigerungen… |

### `25d6b9a720f981e8e9df`

**Befund:** Bei der Bewertung flexibler Kosten sollte die moderate Preisentwicklung bei Nahrungsmitteln (+0,4 %) den stark steigenden Energiekosten gegenübergestellt werden, um Sparpotenziale zu priorisieren.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Im heutigen Text nicht mehr vorhanden: 0,4 %

### `c877eeff8842942c0071`

**Befund:** Die allgemeine Budget-Transparenz ist ohne Einbezug der Inflationsrate von 2,8 % unvollständig, da Preissteigerungen die Planungssicherheit der 'festen Kosten' kontinuierlich untergraben.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 119: 2,8 % – **ohne** Kennzeichnung

## `2026-10-07-campingurlaub-2026-clever-sparen-ohne-komfortverlust`

- Offene Live-Befunde: **2**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `13f8cc92fccd1df81bd0` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Ein teurerer Platz kann sich lohnen, wenn er wichtige Leistungen schon enthält. |
| `a1617bdcc28149802f6d` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Ein günstiger Stellplatz kann mehr Fahrten oder zusätzliche Anschaffungen nötig machen. |

### `13f8cc92fccd1df81bd0`

**Befund:** Ein teurerer Platz kann sich lohnen, wenn er wichtige Leistungen schon enthält.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `a1617bdcc28149802f6d`

**Befund:** Ein günstiger Stellplatz kann mehr Fahrten oder zusätzliche Anschaffungen nötig machen.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-10-07-handyvertrag-kuendigen-raus-aus-der-kostenfalle-verlaengerung`

- Offene Live-Befunde: **1**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `9593e535bce55f4283e6` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Die Empfehlung zum Preisvergleich lässt den aktuellen Marktdruck (sinkende Umsätze bei O2) außer Acht, der für die Ve… |

### `9593e535bce55f4283e6`

**Befund:** Die Empfehlung zum Preisvergleich lässt den aktuellen Marktdruck (sinkende Umsätze bei O2) außer Acht, der für die Verhandlung von Rückholangeboten bei Kündigung entscheidend sein kann.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-10-07-urlaub-sparen-7-clevere-wege-deine-kasse-zu-fuellen`

- Offene Live-Befunde: **2**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `5204dfa2373f7ace266c` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Keine Quelle belegt die Empfehlung der Verbraucherzentrale, größere Ausgaben vorauszuplanen. |
| `d6c7c3fa163d2d132d7f` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Keine Quelle belegt, dass der erste angezeigte Preis selten die ganze Reise abdeckt. |

### `5204dfa2373f7ace266c`

**Befund:** Keine Quelle belegt die Empfehlung der Verbraucherzentrale, größere Ausgaben vorauszuplanen.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `d6c7c3fa163d2d132d7f`

**Befund:** Keine Quelle belegt, dass der erste angezeigte Preis selten die ganze Reise abdeckt.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-10-09-energiekosten-senken-smarte-helfer-fuer-den-haushalt`

- Offene Live-Befunde: **1**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `4d0125136c5b940946e4` | luecke | **neu** | 5 % in Zeile 12 gekennzeichnet | Lichtsteuerung: Bedarfssteuerung – 2 bis 5 % des Stromverbrauchs. |

### `4d0125136c5b940946e4`

**Befund:** Lichtsteuerung: Bedarfssteuerung – 2 bis 5 % des Stromverbrauchs.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 12: 5 % – gekennzeichnet („beispielwert“)

## `2026-10-12-dein-weg-zu-geringeren-monatskosten-schritt-fuer-schritt`

- Offene Live-Befunde: **1**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `7c2624072c861d136c96` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Die pauschale Behauptung zu Preisunterschieden zwischen Standardtarifen und Angeboten ist ein Marktdatum ohne Beleg o… |

### `7c2624072c861d136c96`

**Befund:** Die pauschale Behauptung zu Preisunterschieden zwischen Standardtarifen und Angeboten ist ein Marktdatum ohne Beleg oder eigene Messung (Regel 9a/9e).

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-10-12-kleine-energiespar-tricks-die-deine-kosten-sofort-senken`

- Offene Live-Befunde: **2**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `160952f2b75799295e08` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Die wichtige Unterscheidung zwischen teurer Grundversorgung und Sonderverträgen fehlt; fast jeder zweite Haushalt ken… |
| `b7469099f04c0a8ccca5` | luecke | **neu** | 6 % in Zeile 5 ohne Kennzeichnung | Der Referenzwert von 6 % Heizkostenersparnis wird der Verbraucherzentrale zugeschrieben, findet sich jedoch in keiner… |

### `160952f2b75799295e08`

**Befund:** Die wichtige Unterscheidung zwischen teurer Grundversorgung und Sonderverträgen fehlt; fast jeder zweite Haushalt kennt diesen preisentscheidenden Unterschied nicht.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `b7469099f04c0a8ccca5`

**Befund:** Der Referenzwert von 6 % Heizkostenersparnis wird der Verbraucherzentrale zugeschrieben, findet sich jedoch in keiner der bereitgestellten Fachquellen der VZBV.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 5: 6 % – **ohne** Kennzeichnung

## `2026-10-12-waermepumpe-vs-gasheizung-2026-so-entscheidest-du-richtig`

- Offene Live-Befunde: **1**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `5c63bac8285f4680dae4` | luecke | **neu** | 70 % in Zeile 16 gekennzeichnet | Staatliche Zuschüsse senken deinen Eigenanteil in der Beispielrechnung unten um bis zu 70 % |

### `5c63bac8285f4680dae4`

**Befund:** Staatliche Zuschüsse senken deinen Eigenanteil in der Beispielrechnung unten um bis zu 70 %

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 16: 70 % – gekennzeichnet („beispielrechnung“)

## `2026-10-24-bankgebuehren-senken-7-schritte-zum-guenstigeren-konto`

- Offene Live-Befunde: **3**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `04ae33652c1c5eb4e2b8` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Ein kurzer Check spart dir oft mehrere hundert Euro im Jahr. |
| `5223a3c7287ff81939cd` | luecke | **neu** | 5 % in Zeile 57 ohne Kennzeichnung · 80 % in Zeile 79 ohne Kennzeichnung | Faustregel: ... mehr als 5 % deines Nettoeinkommens ... Meist sinken diese Kosten um über 80 % |
| `bc0e4f2eb357a682c674` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Bei einem normalen Einkommen sollten die Gebühren fast Null sein. |

### `04ae33652c1c5eb4e2b8`

**Befund:** Ein kurzer Check spart dir oft mehrere hundert Euro im Jahr.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `5223a3c7287ff81939cd`

**Befund:** Faustregel: ... mehr als 5 % deines Nettoeinkommens ... Meist sinken diese Kosten um über 80 %

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 57: 5 % – **ohne** Kennzeichnung
- Heute in Zeile 79: 80 % – **ohne** Kennzeichnung

### `bc0e4f2eb357a682c674`

**Befund:** Bei einem normalen Einkommen sollten die Gebühren fast Null sein.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-10-24-energieeffizienz-im-haushalt-5-schnelle-spartricks`

- Offene Live-Befunde: **1**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `0d1977a0b6a7b59136f2` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Die Bezeichnung als 'beste Tarife' ist ein Superlativ ohne messbare Daten oder eigene Vergleichsmetrik. |

### `0d1977a0b6a7b59136f2`

**Befund:** Die Bezeichnung als 'beste Tarife' ist ein Superlativ ohne messbare Daten oder eigene Vergleichsmetrik.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-10-27-frugalismus-familie-clever-sparen-ohne-verzicht`

- Offene Live-Befunde: **2**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `c50fa5aac65321c98175` | luecke | **neu** | nicht mehr im Text: 12,7 % | Die massive Preissteigerung bei Energie von +12,7 % wird nicht als Ursache für die „Anspannung“ bei der Abrechnung an… |
| `fbf03940d647d0866136` | luecke | **neu** | 2,6 % in Zeile 3 ohne Kennzeichnung | Der Artikel versäumt es, die aktuelle Inflationsrate von +2,6 % (Stand November 2026) zu nennen, um den beschriebenen… |

### `c50fa5aac65321c98175`

**Befund:** Die massive Preissteigerung bei Energie von +12,7 % wird nicht als Ursache für die „Anspannung“ bei der Abrechnung angeführt, obwohl die Quelle dies explizit ausweist.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Im heutigen Text nicht mehr vorhanden: 12,7 %

### `fbf03940d647d0866136`

**Befund:** Der Artikel versäumt es, die aktuelle Inflationsrate von +2,6 % (Stand November 2026) zu nennen, um den beschriebenen finanziellen Druck statistisch zu untermauern.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 3: 2,6 % – **ohne** Kennzeichnung

## `2026-10-28-flugvergleich-im-winter-so-findest-du-echte-billigfluege`

- Offene Live-Befunde: **1**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `cf60024b74a5e86b50c0` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Die statistische Aussage zur Preisgünstigkeit von Dienstag und Mittwoch ist eine Marktprognose ohne Beleg in der gena… |

### `cf60024b74a5e86b50c0`

**Befund:** Die statistische Aussage zur Preisgünstigkeit von Dienstag und Mittwoch ist eine Marktprognose ohne Beleg in der genannten Quelle.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-10-28-oekostrom-anbieter-wechseln-sicher-gruen-und-bezahlbar`

- Offene Live-Befunde: **12**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `05a80f9df75d17566a35` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Preiserhöhungen können trotz vertraglicher Bindung unzulässig sein, wie ein erfolgreiches Urteil gegen ExtraEnergie w… |
| `294a7c7c900cfc2ad45e` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Eine Preisgarantie bietet keine absolute Sicherheit; Anbieter wie 'grüüün' stellten trotz 10-jähriger Garantie die Be… |
| `41a98db8e5c79ed64da6` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Die Markttransparenz wird regulatorisch durch die neue Festlegung HEDWIG der Bundesnetzagentur zur Erhebung von Energ… |
| `bd24be597976801c89c2` | luecke | **neu** | nicht mehr im Text: 49 % | Die Unkenntnis über Tarifunterschiede ist ein quantifizierbares Marktrisiko: 49 % der Haushalte kennen den Unterschie… |
| `c08b944bb13dd55b2193` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Erklärung, dass Ökostromtarif den Verbrauch Strom aus grünen Quellen zuordnet, aber nicht exakt liefert, ohne Quellen… |
| `c5f8ad70e876aa5dc07d` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Eine Preisgarantie schützt nicht vor plötzlicher Einstellung der Belieferung; der Anbieter 'grüüün' kündigte dies tro… |
| `e794266c45e96d579c02` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Die Markttransparenz wird Ende 2026 durch die neue HEDWIG-Festlegung der Bundesnetzagentur zur Veröffentlichung von E… |
| `e8fda8bf680cbcccf982` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Aussage, dass im Jahr 2026 viele Zähler digital sind |
| `eba3aa50dc083b67f7ed` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Garantien schützen nicht faktisch vor Preissprüngen, da Anbieter (z. B. ExtraEnergie) unzulässige Erhöhungen vornahme… |
| `f4d56a75ae2d0043e372` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Preisgarantie‑Definitionen (Voll‑ vs. Nettopreisgarantie) ohne klare Quellenangabe |
| `f51de60f63472dd2c3dc` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Behauptung, dass Neukunden‑Boni meist nur im ersten Jahr gelten und danach die Preise stark steigen |
| `f93c9b2ca81b485fbc4a` | luecke | **neu** | nicht mehr im Text: 49 Prozent | Die Relevanz der Aufklärung ist hoch, da laut vzbv-Gutachten 49 Prozent der Haushalte den Unterschied zwischen Grundv… |

### `05a80f9df75d17566a35`

**Befund:** Preiserhöhungen können trotz vertraglicher Bindung unzulässig sein, wie ein erfolgreiches Urteil gegen ExtraEnergie wegen unberechtigter Erhöhungen zeigt.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `294a7c7c900cfc2ad45e`

**Befund:** Eine Preisgarantie bietet keine absolute Sicherheit; Anbieter wie 'grüüün' stellten trotz 10-jähriger Garantie die Belieferung kurzfristig ein.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `41a98db8e5c79ed64da6`

**Befund:** Die Markttransparenz wird regulatorisch durch die neue Festlegung HEDWIG der Bundesnetzagentur zur Erhebung von Energiemarktdaten gestützt.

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

### `e794266c45e96d579c02`

**Befund:** Die Markttransparenz wird Ende 2026 durch die neue HEDWIG-Festlegung der Bundesnetzagentur zur Veröffentlichung von Energiemarktdaten regulatorisch verschärft.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `e8fda8bf680cbcccf982`

**Befund:** Aussage, dass im Jahr 2026 viele Zähler digital sind

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `eba3aa50dc083b67f7ed`

**Befund:** Garantien schützen nicht faktisch vor Preissprüngen, da Anbieter (z. B. ExtraEnergie) unzulässige Erhöhungen vornahmen, die gerichtlich gestoppt werden mussten.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `f4d56a75ae2d0043e372`

**Befund:** Preisgarantie‑Definitionen (Voll‑ vs. Nettopreisgarantie) ohne klare Quellenangabe

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `f51de60f63472dd2c3dc`

**Befund:** Behauptung, dass Neukunden‑Boni meist nur im ersten Jahr gelten und danach die Preise stark steigen

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `f93c9b2ca81b485fbc4a`

**Befund:** Die Relevanz der Aufklärung ist hoch, da laut vzbv-Gutachten 49 Prozent der Haushalte den Unterschied zwischen Grundversorgung und Sonderverträgen nicht kennen.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Im heutigen Text nicht mehr vorhanden: 49 Prozent

## `2026-10-30-gaspreiserhoehung-sonderkuendigungsrecht-raus-aus-dem`

- Offene Live-Befunde: **5**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `3d7a8571394455828972` | praezision | **neu** | nicht mehr im Text: 49 Prozent | Die Aufforderung zur Klärung der Vertragsart ist für viele Leser eine Hürde, da laut Gutachten 49 Prozent der Haushal… |
| `66b86a915dfbf0cbd0b4` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Die als Beleg genannte Seite der Bundesnetzagentur ist eine allgemeine Themenübersicht und belegt keine konkreten Pre… |
| `b1a7022065cbd04a0da2` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Die Grundversorgung ist gesetzlich geregelt. Jeder Haushalt bekommt dort Gas. |
| `b773c4f38a8bff927592` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Eine Preisgarantie bietet keinen absoluten Schutz vor einseitiger Beendigung der Belieferung, wie aktuelle Verfahren… |
| `c633e5a55e66db2a6b8c` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Es fehlt der Hinweis auf den Regulierungsrahmen für Beschwerden und Schlichtungsverfahren (Schlichtungsstelle Energie… |

### `3d7a8571394455828972`

**Befund:** Die Aufforderung zur Klärung der Vertragsart ist für viele Leser eine Hürde, da laut Gutachten 49 Prozent der Haushalte den Unterschied zwischen Grundversorgung und Sondervertrag nicht kennen.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Im heutigen Text nicht mehr vorhanden: 49 Prozent

### `66b86a915dfbf0cbd0b4`

**Befund:** Die als Beleg genannte Seite der Bundesnetzagentur ist eine allgemeine Themenübersicht und belegt keine konkreten Preis-Trends oder die Pauschale, dass Grundversorgungstarife teurer sind.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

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
| `44f5c5a9286b731dc6f3` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Seit 2021 gibt es eine neue Skala von A bis G; alte Bezeichnungen wie A+++ wurden abgeschafft. |
| `473ba166be861aa018e8` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Die besten Tarife findest du über unseren Partner‑Vergleich. |
| `567db5c17f67e9e010a9` | luecke | **neu** | 0,40 € in Zeile 58 gekennzeichnet | Der Strompreis liegt bei 0,40 € pro kWh. |
| `cf3382a7c7895a57c72f` | luecke | **neu** | 350 kWh in Zeile 56 gekennzeichnet · 100 kWh in Zeile 57 gekennzeichnet | Ein alter Kühlschrank verbraucht 350 kWh pro Jahr, ein neues Gerät der Klasse A 100 kWh pro Jahr. |
| `e7cc7f311e7496ef0a40` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Ein hocheffizientes Gerät der Klasse A kostet im Laden oft mehr als ein Modell der Kategorie C oder D. |

### `44f5c5a9286b731dc6f3`

**Befund:** Seit 2021 gibt es eine neue Skala von A bis G; alte Bezeichnungen wie A+++ wurden abgeschafft.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `473ba166be861aa018e8`

**Befund:** Die besten Tarife findest du über unseren Partner‑Vergleich.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `567db5c17f67e9e010a9`

**Befund:** Der Strompreis liegt bei 0,40 € pro kWh.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 58: 0,40 € – gekennzeichnet („annahme“)

### `cf3382a7c7895a57c72f`

**Befund:** Ein alter Kühlschrank verbraucht 350 kWh pro Jahr, ein neues Gerät der Klasse A 100 kWh pro Jahr.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 56: 350 kWh – gekennzeichnet („annahme“)
- Heute in Zeile 57: 100 kWh – gekennzeichnet („annahme“)

### `e7cc7f311e7496ef0a40`

**Befund:** Ein hocheffizientes Gerät der Klasse A kostet im Laden oft mehr als ein Modell der Kategorie C oder D.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-11-05-waschmaschine-beladen-weniger-kosten-bei-jedem-waschgang`

- Offene Live-Befunde: **5**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `4284fd2d9c9005e7af8f` | praezision | 2026-11-12 · 3. Entscheidung | kein Wert genannt (Aussage/Präzision) | Behauptung, dass Überladung der Maschine zu schnellerem Verschleiß und teuren Reparaturen führt, wird ohne konkrete D… |
| `84e247f17354e224c973` | praezision | 2026-11-12 · 3. Entscheidung | kein Wert genannt (Aussage/Präzision) | Aussage, dass das richtige Beladen allein die Fixkosten senkt, ohne weitere Maßnahmen, ist ein pauschales Leistungsve… |
| `a2a7dc69f10393af6531` | luecke | 2026-11-12 · 3. Entscheidung | nicht mehr im Text: 0,40 €, 0,005 € · 0,9 kWh in Zeile 33 gekennzeichnet · 0,6 kWh in Zeile 134 ohne Kennzeichnung · 22 € in Zeile 131 ohne Kennzeichnung | Die Modellrechnung (0,9 kWh/50 L bei vollem Waschgang, 0,6 kWh/35 L bei halbem Waschgang, Strompreis 0,40 €/kWh, Wass… |
| `cb794331f1cc0c715a55` | luecke | 2026-11-12 · 3. Entscheidung | 5 € in Zeile 33 gekennzeichnet | Die Aussage, dass bei 4 Waschgängen pro Woche ein durchschnittlicher Haushalt rund 5 € jährlich an Strom‑ und Wasserk… |
| `e6729081522126e972c2` | luecke | 2026-11-12 · 3. Entscheidung | nicht mehr im Text: 15 % · 80 % in Zeile 144 gekennzeichnet | Angabe, dass ein optimal beladener Trommel (ca. 80 % Kapazität) bis zu 15 % weniger Wasser und Energie verbraucht, wi… |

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
- Heute in Zeile 33: 0,9 kWh – gekennzeichnet („modellrechnung“)
- Heute in Zeile 134: 0,6 kWh – **ohne** Kennzeichnung
- Heute in Zeile 131: 22 € – **ohne** Kennzeichnung

### `cb794331f1cc0c715a55`

**Befund:** Die Aussage, dass bei 4 Waschgängen pro Woche ein durchschnittlicher Haushalt rund 5 € jährlich an Strom‑ und Wasserkosten spart, ist nicht mit einer Quelle belegt.

**Frühere Entscheidung (2026-11-12):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 12.11.2026)

> Paket A, entschieden am 12.11.2026: Die alte „rund 5 € im Modelljahr“-Aussage existiert nicht mehr; der Artikel rechnet 100 volle gegen 200 halbe Ladungen und kommt auf 28 bis 42 € pro Jahr – ausgewiesen als Ergebnis der Modellrechnung. Beleg für den Preisanteil ist die BDEW-Strompreisanalyse (Q3 im Artikel).

- Heute in Zeile 33: 5 € – gekennzeichnet („modellrechnung“)

### `e6729081522126e972c2`

**Befund:** Angabe, dass ein optimal beladener Trommel (ca. 80 % Kapazität) bis zu 15 % weniger Wasser und Energie verbraucht, wird nicht durch eine Quelle belegt.

**Frühere Entscheidung (2026-11-12):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 12.11.2026)

> Paket A, entschieden am 12.11.2026: Die „bis zu 15 %“-Angabe ist entfallen. Der Artikel nennt seine Annahmen und sagt in der Kurzantwort ausdrücklich, dass es eine Rechnung mit Quellenwerten und keine Messung im Haushalt ist. Beleg: BDEW-Strompreisanalyse (Q3); Verbrauchswerte sind als Quelle bzw. Szenario benannt.

- Im heutigen Text nicht mehr vorhanden: 15 %
- Heute in Zeile 144: 80 % – gekennzeichnet („modellrechnung“)

## `2026-11-10-fenster-abdichten-so-stoppst-du-zugluft-an-alten-rahmen`

- Offene Live-Befunde: **3**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `2e13614d0439afbe45d7` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Ein Haus braucht immer einen gewissen Luftaustausch; hermetisches Verschließen erhöht Luftfeuchtigkeit |
| `33bbada850220b68555f` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Abdichten reduziert Schall von außen |
| `ad78f8828672acd54a15` | luecke | **neu** | 2 Jahre in Zeile 62 gekennzeichnet | Schaumstoffstreifen halten nur 1‑2 Jahre |

### `2e13614d0439afbe45d7`

**Befund:** Ein Haus braucht immer einen gewissen Luftaustausch; hermetisches Verschließen erhöht Luftfeuchtigkeit

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `33bbada850220b68555f`

**Befund:** Abdichten reduziert Schall von außen

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `ad78f8828672acd54a15`

**Befund:** Schaumstoffstreifen halten nur 1‑2 Jahre

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 62: 2 Jahre – gekennzeichnet („beispielrechnung“)

## `2026-11-16-die-50-30-20-regel-bringt-ordnung-wohin-mit-dem-gehalt`

- Offene Live-Befunde: **12**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `22bf3cc75ff090026952` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Die 50‑30‑20‑Regel ist für fast jedes Einkommen geeignet. |
| `2d1ad5d25bcd65c8d97e` | praezision | 2026-12-16 · 1. Entscheidung | kein Wert genannt (Aussage/Präzision) | Unbelegter Superlativ ('Die besten Tarife') ohne Nennung von Auswahlkriterien oder einer Vergleichsmetrik. |
| `30d4af7eef58e74bd3b6` | luecke | 2026-12-16 · 1. Entscheidung | 20 % in Zeile 20 ohne Kennzeichnung | 20 % des Einkommens für Sparen/Vorsorge |
| `63842a5456fc12f1c90e` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Regelmäßige Vertragschecks können die Fixlast senken und den Spielraum für Wünsche erhöhen. |
| `676ef4593c35f53c18f1` | luecke | **neu** | 60 % in Zeile 65 ohne Kennzeichnung | Faustregel: Fixkosten > 60 % erfordern Handlungsbedarf |
| `7fe714402ea2428ccea8` | luecke | 2026-12-16 · 1. Entscheidung | 50 % in Zeile 3 ohne Kennzeichnung | 50 % des Einkommens in lebensnotwendige Ausgaben |
| `9051f78fea0408adbe70` | luecke | 2026-12-16 · 1. Entscheidung | kein Wert genannt (Aussage/Präzision) | Vertragschecks senken die Fixlast |
| `b11782f36d73e5a16b7a` | luecke | 2026-12-16 · 1. Entscheidung | 30 % in Zeile 20 ohne Kennzeichnung | 30 % des Einkommens für Wünsche |
| `e7c56c7e5d7324a7324d` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Die 60-Prozent-Schwelle für Fixkosten wird als pauschale Faustregel ohne Quellenbeleg oder Datengrundlage angeführt. |
| `f08252247ff51df5074e` | praezision | **neu** | 60 % in Zeile 65 ohne Kennzeichnung | Wenn deine Fixkosten dauerhaft mehr als 60 % deines Nettoeinkommens fressen, besteht dringender Handlungsbedarf bei d… |
| `f23c87ce3ee2be2ed7f4` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Beim Abschluss über einen Link erhalten wir eine Provision – für dich entstehen keine Mehrkosten. |
| `f4ecb817eaa3ce1f2c2f` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Ein automatisiertes System hilft dabei, das Geld einteilen lernen dauerhaft umzusetzen. |

### `22bf3cc75ff090026952`

**Befund:** Die 50‑30‑20‑Regel ist für fast jedes Einkommen geeignet.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `2d1ad5d25bcd65c8d97e`

**Befund:** Unbelegter Superlativ ('Die besten Tarife') ohne Nennung von Auswahlkriterien oder einer Vergleichsmetrik.

**Frühere Entscheidung (2026-12-16):** KI-Autopilot

> [korrigiert] Im Artikel steht der Satz 'Die besten Tarife findest du über unseren Partner-Vergleich', ein unbelegter Superlativ ohne Angabe von Auswahlkriterien. Der Satz muss abgeschwächt werden, um die Aussage präziser zu machen. [KI-Autopilot (cloudflare); Text minimal korrigiert]

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `30d4af7eef58e74bd3b6`

**Befund:** 20 % des Einkommens für Sparen/Vorsorge

**Frühere Entscheidung (2026-12-16):** KI-Autopilot

> [erledigt] Im Artikel wird die Angabe von 20 % immer als Teil einer Beispiel‑ bzw. Modellrechnung gekennzeichnet (z. B. „In unserer Beispielrechnung…“, „das ist ein Rechenbeispiel“). Damit ist die Zahl nicht als allgemeine Markt‑ oder Faktenangabe dargestellt. [KI-Autopilot (cloudflare); Plausibilität: Zahl im Absatz als Modell-/Beispielwert gekennzeichnet]

- Heute in Zeile 20: 20 % – **ohne** Kennzeichnung

### `63842a5456fc12f1c90e`

**Befund:** Regelmäßige Vertragschecks können die Fixlast senken und den Spielraum für Wünsche erhöhen.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `676ef4593c35f53c18f1`

**Befund:** Faustregel: Fixkosten > 60 % erfordern Handlungsbedarf

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 65: 60 % – **ohne** Kennzeichnung

### `7fe714402ea2428ccea8`

**Befund:** 50 % des Einkommens in lebensnotwendige Ausgaben

**Frühere Entscheidung (2026-12-16):** KI-Autopilot

> [erledigt] Der beanstandete Satz "In diesem Modell reservierst du 50 % für Miete, Energie und Lebensmittel; das ist ein Modellwert." steht im Artikel weiterhin, jedoch wird die 50‑Prozent‑Angabe ausdrücklich als Modellwert gekennzeichnet. Damit ist die Angabe nicht als Marktfakt, sondern als Beispiel gekennzeichnet, sodass kein Korrekturbedarf besteht. [KI-Autopilot (cloudflare); Plausibilität: Zahl im Absatz als Modell-/Beispielwert gekennzeichnet]

- Heute in Zeile 3: 50 % – **ohne** Kennzeichnung

### `9051f78fea0408adbe70`

**Befund:** Vertragschecks senken die Fixlast

**Frühere Entscheidung (2026-12-16):** KI-Autopilot

> [korrigiert] Im Artikel steht die Aussage 'Regelmäßige Vertragschecks senken die Fixlast und erhöhen den Spielraum für Wünsche' als Tatsache. Da diese Behauptung nicht belegt ist, muss sie abgeschwächt werden. [KI-Autopilot (cloudflare); Text minimal korrigiert]

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `b11782f36d73e5a16b7a`

**Befund:** 30 % des Einkommens für Wünsche

**Frühere Entscheidung (2026-12-16):** KI-Autopilot

> [erledigt] Im Artikel wird die Angabe von 30 % ausdrücklich als Modellwert bzw. Beispiel gekennzeichnet, nicht als allgemeine Markt‑ oder Faktenangabe. Damit entspricht die Aussage nicht mehr einer unqualifizierten Behauptung. [KI-Autopilot (cloudflare); Plausibilität: Stelle nicht mehr wörtlich im Text]

- Heute in Zeile 20: 30 % – **ohne** Kennzeichnung

### `e7c56c7e5d7324a7324d`

**Befund:** Die 60-Prozent-Schwelle für Fixkosten wird als pauschale Faustregel ohne Quellenbeleg oder Datengrundlage angeführt.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `f08252247ff51df5074e`

**Befund:** Wenn deine Fixkosten dauerhaft mehr als 60 % deines Nettoeinkommens fressen, besteht dringender Handlungsbedarf bei deinen Verträgen.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 65: 60 % – **ohne** Kennzeichnung

### `f23c87ce3ee2be2ed7f4`

**Befund:** Beim Abschluss über einen Link erhalten wir eine Provision – für dich entstehen keine Mehrkosten.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `f4ecb817eaa3ce1f2c2f`

**Befund:** Ein automatisiertes System hilft dabei, das Geld einteilen lernen dauerhaft umzusetzen.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-11-18-gas-anbieter-wechseln-strategien-gegen-hohe-heizkosten`

- Offene Live-Befunde: **3**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `132f115281c0b3eeec27` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Der Hinweis, man habe meist nur zwei Wochen Zeit für die Kündigung, fehlt eine Quellenangabe. |
| `3089c1619ee4735513b4` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Der Artikel behauptet, ein Wechsel sei technisch sicher und ohne Unterbrechung der Versorgung möglich, liefert aber k… |
| `bbe384d44dcda4d6e7ee` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Es wird angegeben, dass viele Versorger den Preis nach dem ersten Jahr anheben, ohne dafür eine Quelle zu nennen. |

### `132f115281c0b3eeec27`

**Befund:** Der Hinweis, man habe meist nur zwei Wochen Zeit für die Kündigung, fehlt eine Quellenangabe.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `3089c1619ee4735513b4`

**Befund:** Der Artikel behauptet, ein Wechsel sei technisch sicher und ohne Unterbrechung der Versorgung möglich, liefert aber keinen Nachweis dafür.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `bbe384d44dcda4d6e7ee`

**Befund:** Es wird angegeben, dass viele Versorger den Preis nach dem ersten Jahr anheben, ohne dafür eine Quelle zu nennen.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-12-07-notgroschen-hoehe-wie-viel-puffer-brauchst-du-wirklich`

- Offene Live-Befunde: **4**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `322d9a4f30f54092a766` | luecke | 2026-12-16 · 1. Entscheidung | kein Wert genannt (Aussage/Präzision) | Faustregel: Multipliziere deine monatlichen Fixkosten mit einem Faktor zwischen drei und sechs (Annahme), um deine id… |
| `867189db96f7f3f0b59b` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Der Ratgeber thematisiert die Sicherheit der Einlagen, lässt aber den aktuellen Regulierungsrahmen für die Stabilität… |
| `acba89193b1cc19309b2` | luecke | 2026-12-16 · 1. Entscheidung | kein Wert genannt (Aussage/Präzision) | Die pauschale Empfehlung von drei Monaten (Annahme) dient nur als grobe Orientierung. |
| `e89f7062136b15dde8b1` | luecke | **neu** | 50.000 € in Zeile 186 gekennzeichnet | Wer 50.000 € (Modellwert) unverzinst liegen lässt, verliert Kaufkraft durch Inflation. |

### `322d9a4f30f54092a766`

**Befund:** Faustregel: Multipliziere deine monatlichen Fixkosten mit einem Faktor zwischen drei und sechs (Annahme), um deine ideale Reserve zu ermitteln.

**Frühere Entscheidung (2026-12-16):** KI-Autopilot

> [korrigiert] Im Artikel steht die genannte Faustregel unverändert als Empfehlung; sie wird nicht als Beispiel gekennzeichnet, daher muss sie abgeschwächt werden. [KI-Autopilot (cloudflare); Text minimal korrigiert]

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `867189db96f7f3f0b59b`

**Befund:** Der Ratgeber thematisiert die Sicherheit der Einlagen, lässt aber den aktuellen Regulierungsrahmen für die Stabilität der Institute (Ratings) aus. Die EZB hat die Übergangsregelung für Ratings, die staatliche Unterstützung einpreisen, bis zum 31.12.2027 verlängert.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `acba89193b1cc19309b2`

**Befund:** Die pauschale Empfehlung von drei Monaten (Annahme) dient nur als grobe Orientierung.

**Frühere Entscheidung (2026-12-16):** KI-Autopilot

> [erledigt] Im Artikel steht die Aussage exakt, jedoch ist die Angabe von drei Monaten mit "(Annahme)" gekennzeichnet, also als Modellannahme und nicht als verbindliche Marktfakt. Daher ist keine Korrektur nötig. [KI-Autopilot (groq); Plausibilität: Stelle ohne Zahl und keine Präzisionsrüge]

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `e89f7062136b15dde8b1`

**Befund:** Wer 50.000 € (Modellwert) unverzinst liegen lässt, verliert Kaufkraft durch Inflation.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 186: 50.000 € – gekennzeichnet („modellwert“)

## `2026-12-09-heizung-wartung-gaskosten-im-spaetsommer-clever-senken`

- Offene Live-Befunde: **6**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `1c3b312ea78cfd6b7026` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Für den Tarifvergleich fehlt der Hinweis auf die neue regulatorische Festlegung (HEDWIG) zur verbesserten Veröffentli… |
| `53821fc84577e672d420` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Bei der Warnung vor Kostenfallen fehlen Hinweise auf unzulässige Preiserhöhungen in Sonderverträgen, gegen die Verbra… |
| `5df44bc6441982728e63` | luecke | **neu** | nicht mehr im Text: 49 % | Der Artikel nutzt den Begriff Grundversorgung für eine Ersparnisrechnung, ohne zu klären, dass laut Gutachten 49 % de… |
| `84a569ed8fd6948f252b` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Die Behauptung saisonaler Preisvorteile im Oktober ist eine unbelegte Marktprognose; die Bundesnetzagentur hat erst i… |
| `9c5588a2756c7e523d84` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Der Artikel suggeriert Planungssicherheit durch Kündigungsfristen, lässt aber das Risiko eines plötzlichen Belieferun… |
| `a94cc3c5c90095a1e19f` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Bei Preiserhöhungen wird nur der Wechsel als Option genannt; dass Erhöhungen rechtlich unzulässig sein können und erf… |

### `1c3b312ea78cfd6b7026`

**Befund:** Für den Tarifvergleich fehlt der Hinweis auf die neue regulatorische Festlegung (HEDWIG) zur verbesserten Veröffentlichung von Energiemarktdaten durch die Aufsichtsbehörde.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `53821fc84577e672d420`

**Befund:** Bei der Warnung vor Kostenfallen fehlen Hinweise auf unzulässige Preiserhöhungen in Sonderverträgen, gegen die Verbraucherschützer bereits erfolgreich Sammelklagen geführt haben.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `5df44bc6441982728e63`

**Befund:** Der Artikel nutzt den Begriff Grundversorgung für eine Ersparnisrechnung, ohne zu klären, dass laut Gutachten 49 % der Haushalte den Unterschied zum Sondervertrag gar nicht kennen.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Im heutigen Text nicht mehr vorhanden: 49 %

### `84a569ed8fd6948f252b`

**Befund:** Die Behauptung saisonaler Preisvorteile im Oktober ist eine unbelegte Marktprognose; die Bundesnetzagentur hat erst im November 2026 Regeln zur Erhebung valider Marktdaten (HEDWIG) festgelegt.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `9c5588a2756c7e523d84`

**Befund:** Der Artikel suggeriert Planungssicherheit durch Kündigungsfristen, lässt aber das Risiko eines plötzlichen Belieferungsstopps durch den Anbieter (trotz Preisgarantie) unerwähnt.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `a94cc3c5c90095a1e19f`

**Befund:** Bei Preiserhöhungen wird nur der Wechsel als Option genannt; dass Erhöhungen rechtlich unzulässig sein können und erfolgreich beklagt wurden, wird nicht erwähnt.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-12-16-gaspreisgarantie-nutzen-so-sicherst-du-dir-stabile-tarife`

- Offene Live-Befunde: **4**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `25d501487b22419f2535` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Eine Preisgarantie schützt nicht zwingend vor plötzlicher Einstellung der Belieferung; ein Anbieter beendete die Vers… |
| `372a30ac7880a7039c1a` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Die Stabilität der vom Versorger beeinflussbaren Preisbestandteile ist rechtlich oft strittig; Gerichte mussten Preis… |
| `acb553260430ccc2c9d8` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Für die Marktprüfung ist die neue Festlegung HEDWIG der Bundesnetzagentur zur Veröffentlichung von Energiemarktdaten… |
| `db089bda4286a65b7bb9` | luecke | **neu** | nicht mehr im Text: 49 % | Der Ratgeber setzt die Kenntnis der Tarifunterschiede voraus, obwohl 49 % der Haushalte den Unterschied zwischen Grun… |

### `25d501487b22419f2535`

**Befund:** Eine Preisgarantie schützt nicht zwingend vor plötzlicher Einstellung der Belieferung; ein Anbieter beendete die Versorgung trotz 10-jähriger Garantieankündigung kurzfristig zum 31.10.2026.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `372a30ac7880a7039c1a`

**Befund:** Die Stabilität der vom Versorger beeinflussbaren Preisbestandteile ist rechtlich oft strittig; Gerichte mussten Preiserhöhungen aus 2022 trotz Garantien für unzulässig erklären.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `acb553260430ccc2c9d8`

**Befund:** Für die Marktprüfung ist die neue Festlegung HEDWIG der Bundesnetzagentur zur Veröffentlichung von Energiemarktdaten relevant, die im November 2026 erlassen wurde.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `db089bda4286a65b7bb9`

**Befund:** Der Ratgeber setzt die Kenntnis der Tarifunterschiede voraus, obwohl 49 % der Haushalte den Unterschied zwischen Grundversorgung und Sonderverträgen nicht kennen.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Im heutigen Text nicht mehr vorhanden: 49 %

---

## Schließweg (eine Zeile je Befund)

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1b7c9b9cac0290f71242 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1d4095501e717fb30d7b --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 30caa57be394afb62947 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 32a3ea879f2cf126b3a7 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 58c4402b0ff3bc45d5cc --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 5a33a73fefff74aa0a57 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c583efe1ce02df3ca2d7 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d6ae25dfbe5a1b2f622d --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 15d4cb6e0ced7db9fe34 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d1c2882100e34a8e3f00 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3a3269aa4a2e95d780ad --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 06c02adb918539c238ae --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 0b56f83262a9287aa88a --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1250f1754d0a4bb1bf2b --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 271a1deaa6d916cbdf35 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3079351263f58920fe35 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3c00a2866c1ae39221a6 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3f2884379fc837769bc7 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 57081ee4e7dd07aeb8ad --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 5769c3c4a5d0d1633494 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 77f731c5501a6b8f3c6f --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 7890acbc296922e688ac --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 801e27d72e94324054bb --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 80b7cbed15a631a51e6a --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 91c4c4469ebbe25123e2 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a4bf64b9c8e925f6b4a1 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a68e23b0ffab97e91916 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden b0c9d35baec72cee98cf --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c05585d8490a00ed6a2d --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden cbe3541943b9f672a035 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden de2155e8bea3393a4885 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e123244a63264d09c1c0 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 8f979be0c97c3b1b430f --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 98d628db587d892c4b1b --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a695026c0271f3b73c46 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ae5c1cc959922995cf1b --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3e0c5fa74179e97866b8 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ae90ebae2842ff9f97f1 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden fcb8168c18bd423c5180 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 7efbcd7a4275fe1577bb --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 955e7ce750cd60cbfb4c --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden dc1e5d50a58f50e0ade1 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 20c08cb650ef6e24af64 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 6aafb23c0c6dbb06ce3b --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 24f05ddc03ffdd50118f --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 4816322f061dfdc03bcd --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 7017065ee7c74c7ae452 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3a607c5a8d1ea38f6b9c --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e0293a43782c64955b27 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 9d67a5e6bd11212c7c1e --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a7f69a854430d62a4a3e --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 7da9383cbc6a45e1a3ac --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden da7852bcca291061c39b --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden cbc90c8599328f2fab9b --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 780af701a2eaa465d46a --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 74ebb28f8045ce060b8e --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 04e40219cb4ff593b415 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1779a7cc061ccc054a53 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1b56378df8e0324814ad --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 753d85e326de7fc00df0 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 799c93c89a10fc3cf267 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden cd81b3d9001b04c0a4e1 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden cd9dc1437a57dc410aa6 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a67440a0785b3016ff83 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c92de62eaad3f27928c1 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 25d6b9a720f981e8e9df --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c877eeff8842942c0071 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 13f8cc92fccd1df81bd0 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a1617bdcc28149802f6d --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 9593e535bce55f4283e6 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 5204dfa2373f7ace266c --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d6c7c3fa163d2d132d7f --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 4d0125136c5b940946e4 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 7c2624072c861d136c96 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 160952f2b75799295e08 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden b7469099f04c0a8ccca5 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 5c63bac8285f4680dae4 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 04ae33652c1c5eb4e2b8 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 5223a3c7287ff81939cd --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden bc0e4f2eb357a682c674 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 0d1977a0b6a7b59136f2 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c50fa5aac65321c98175 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden fbf03940d647d0866136 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden cf60024b74a5e86b50c0 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 05a80f9df75d17566a35 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 294a7c7c900cfc2ad45e --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 41a98db8e5c79ed64da6 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden bd24be597976801c89c2 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c08b944bb13dd55b2193 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c5f8ad70e876aa5dc07d --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e794266c45e96d579c02 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e8fda8bf680cbcccf982 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden eba3aa50dc083b67f7ed --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden f4d56a75ae2d0043e372 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden f51de60f63472dd2c3dc --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden f93c9b2ca81b485fbc4a --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3d7a8571394455828972 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 66b86a915dfbf0cbd0b4 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden b1a7022065cbd04a0da2 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden b773c4f38a8bff927592 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c633e5a55e66db2a6b8c --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 44f5c5a9286b731dc6f3 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 473ba166be861aa018e8 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 567db5c17f67e9e010a9 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden cf3382a7c7895a57c72f --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e7cc7f311e7496ef0a40 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 4284fd2d9c9005e7af8f --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 84e247f17354e224c973 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a2a7dc69f10393af6531 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden cb794331f1cc0c715a55 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e6729081522126e972c2 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 2e13614d0439afbe45d7 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 33bbada850220b68555f --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ad78f8828672acd54a15 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 22bf3cc75ff090026952 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 2d1ad5d25bcd65c8d97e --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 30d4af7eef58e74bd3b6 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 63842a5456fc12f1c90e --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 676ef4593c35f53c18f1 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 7fe714402ea2428ccea8 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 9051f78fea0408adbe70 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden b11782f36d73e5a16b7a --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e7c56c7e5d7324a7324d --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden f08252247ff51df5074e --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden f23c87ce3ee2be2ed7f4 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden f4ecb817eaa3ce1f2c2f --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 132f115281c0b3eeec27 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3089c1619ee4735513b4 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden bbe384d44dcda4d6e7ee --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 322d9a4f30f54092a766 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 867189db96f7f3f0b59b --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden acba89193b1cc19309b2 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e89f7062136b15dde8b1 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1c3b312ea78cfd6b7026 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 53821fc84577e672d420 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 5df44bc6441982728e63 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 84a569ed8fd6948f252b --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 9c5588a2756c7e523d84 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a94cc3c5c90095a1e19f --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 25d501487b22419f2535 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 372a30ac7880a7039c1a --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden acb553260430ccc2c9d8 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden db089bda4286a65b7bb9 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_akte.py --schreiben
python3 scripts/release_scorecard.py --live --streng
```

_Jede Entscheidung ist fassungsgebunden: Sie gilt für den heute geprüften
Text (Projektion `betrieb-v4`). Ändert sich ein Satz, öffnet der Befund
erneut – das ist gewollt. Abgeleitete Blöcke und Leerzeilen öffnen nichts._
