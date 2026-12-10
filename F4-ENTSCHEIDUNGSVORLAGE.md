# F4-Entscheidungsvorlage — offene Live-Befunde (Vorschlag)

**Status: VORSCHLAG – nichts entschieden.** Die Artikel bleiben in der
Scorecard blockiert, bis der Herausgeber die heutigen Fassungen bestätigt.
Dieses Dokument schreibt nichts in den Ledger und erzeugt keine Entscheidung.

**Bezugsstand: 2026-12-10** – der Stand der Befundakte (`erzeugt` aus `data/faktenfrische_befunde_state.json`), nicht die Wanduhr. So ist die Vorlage reproduzierbar und `--check` uhrfest.

**Keine Prüfsummen im Dokument.** Maßgeblich ist, welche Befunde offen sind und ob die beanstandeten Werte heute noch im Text stehen; die Fassungsbindung führt der Ledger (`geprueft_fassung`). So altert die Vorlage nicht an fremden Commits.

**162 offene Live-Befunde auf 55 Artikeln.** Für **56** gibt es frühere Entscheidungen zu diesem Befund;
die heutige Fassung ist erneut zu prüfen – ein Rückfall ist möglich. **106** Befunde haben keine frühere aktive Entscheidung.

Erzeugt von `scripts/f4_entscheidungsvorlage.py` aus `data/faktenfrische_befunde_state.json`,
`data/faktenfrische_entscheidungen.yaml`, dem Scorecard-Siegel und den heutigen Artikeln.
Regel: F4 ist per SSOT **menschlich** – die Maschine schließt hier nichts.

## Neu ohne frühere Entscheidung

- `1b7c9b9cac0290f71242` · `2026-08-10-dsl-wechselbonus-sichern` · Aktuelle Wechselangebote ermöglichen oft Einsparungen von ca. 10 € bis 25 € pro Monat im Vergleich zu veralteten Bestandskundentarifen.
- `77520584b5afd8ebd7f7` · `2026-08-12-geld-abheben-im-ausland-gebuehren-vermeiden` · Es wird angegeben, dass der Kurs am Automaten häufig über dem Referenzkurs der Bank liegt, jedoch fehlt ein Beleg dafür.
- `a3be3d50280d4fe0a1d8` · `2026-08-12-geld-abheben-im-ausland-gebuehren-vermeiden` · Der Artikel behauptet, dass der Betreiber des Automaten ein eigenes Entgelt verlangt, ohne dafür eine Quelle anzugeben.
- `d6cc7bae16dead3e610b` · `2026-08-12-geld-abheben-im-ausland-gebuehren-vermeiden` · Die Empfehlung, nur Automaten von Banken und nicht von Aufstellern in Touristenzonen zu nutzen, ist unspezifisch und nicht durch Daten belegt.
- `15d4cb6e0ced7db9fe34` · `2026-08-14-gasrechnung-senken-fehler-im-spaetsommer-vermeiden` · Bei angenommenen 18.000 kWh im Jahr ergibt ein Cent Unterschied je kWh rechnerisch 180 € im Jahr.
- `d1c2882100e34a8e3f00` · `2026-08-14-gasrechnung-senken-fehler-im-spaetsommer-vermeiden` · Ein sehr kleiner Preis je kWh geht oft mit einem hohen Grundpreis einher.
- `29eea3c457afaba3d7bd` · `2026-08-14-wlan-verbessern-so-bringst-du-speed-in-jede-ecke` · Ein Wechsel zum modernen Provider bringt oft über 350 € in 24 Monaten; das ist eine Modellannahme.
- `8a0df5531569ec042ec4` · `2026-08-14-wlan-verbessern-so-bringst-du-speed-in-jede-ecke` · Ein freier Standplatz steigert den Empfang um bis zu 40 %.
- `bda1b543db068b3e00ff` · `2026-08-14-wlan-verbessern-so-bringst-du-speed-in-jede-ecke` · Im Check: Du zahlst jeden Monat rund 45 € für einen schnellen Anschluss; das ist ein Modellwert.
- `3a3269aa4a2e95d780ad` · `2026-08-17-abos-und-vertraege-stiller-posten-haushaltsplan` · Ein Jahresabo ohne Abbuchung im letzten Monat ist im Haushalt trotzdem eine laufende Verpflichtung
- `c3ff13d7ca048da95112` · `2026-08-17-abos-und-vertraege-stiller-posten-haushaltsplan` · Bei einer Lastschrift kannst du die Abbuchung über deine Bank zurückgeben lassen
- `ec052a0155f98740a3b5` · `2026-08-17-abos-und-vertraege-stiller-posten-haushaltsplan` · Ein Dienst, der gegen Gebühr kündigt, ändert nichts an den Fristen
- `ee3a722844f4b84b84b8` · `2026-08-17-abos-und-vertraege-stiller-posten-haushaltsplan` · Die häufigste Panne ist die Kündigung zum falschen Zeitpunkt
- `991bda7b2298b751f4e6` · `2026-08-19-dsl-vergleich-so-findest-du-guenstigeres-internet` · Die Behauptung einer garantierten Versorgung ist rechtlich zu weitgehend; die Bundesnetzagentur führt lediglich Unternehmenspflichten und die Grundversorgung als Aufsichtsthemen auf.
- `ae71596724d7a243217b` · `2026-08-19-dsl-vergleich-so-findest-du-guenstigeres-internet` · Der Artikel ignoriert die regulatorisch und technisch relevante Kupfer-Glas-Migration, welche die langfristige Verfügbarkeit und den Wechselzwang von DSL-Anschlüssen maßgeblich beeinflusst.
- `f7b9c93c6a9be1368b06` · `2026-08-20-so-findest-du-den-richtigen-dsl-tarif-fuer-dein-zuhause` · Die Einstufung von Glasfaser als teure 'Premium-Variante' ist überholt, da neue Schnäppchentarife den Markt preislich verändern.
- `d5fb8c9586bba14c7d5c` · `2026-08-21-mietwagen-buchen-ohne-kaution-fallen-urlaub` · Preisangaben für Zusatzfahrer (8 €–15 € pro Tag) fehlen einer fundierten Quelle.
- `dc6c6317742d5982ffa4` · `2026-08-21-mietwagen-buchen-ohne-kaution-fallen-urlaub` · Keine Quelle belegt die genannte Kautionshöhe von 900 € bis 2.500 € bei Mietwagen.
- `8f979be0c97c3b1b430f` · `2026-08-24-preisgarantie-gas-so-schuetzt-du-dich-vor-preisspruengen` · Unklar, welche Preisbestandteile exakt von einer Preisgarantie erfasst werden; die Aussage fehlt an einer konkreten Definition.
- `98d628db587d892c4b1b` · `2026-08-24-preisgarantie-gas-so-schuetzt-du-dich-vor-preisspruengen` · Keine Quelle belegt, dass für die Grundversorgung strengere Regeln nach § 5 StromGVV/GasGVV gelten.
- `a695026c0271f3b73c46` · `2026-08-24-preisgarantie-gas-so-schuetzt-du-dich-vor-preisspruengen` · Die pauschale Aussage, dass bei jeder einseitigen Preisänderung grundsätzlich Sonderkündigungsrecht besteht, ist zu allgemein und nennt keine gesetzlichen Voraussetzungen.
- `ae5c1cc959922995cf1b` · `2026-08-24-preisgarantie-gas-so-schuetzt-du-dich-vor-preisspruengen` · Keine Quelle belegt, dass beim Lieferantenwechsel der technische Anschluss unverändert bleibt und bei Verzögerung Grund‑ oder Ersatzversorgung greift.
- `3e0c5fa74179e97866b8` · `2026-08-26-handytarif-vergleichen-2026-guenstige-tarife` · Preisangabe 9,99 € monatlich ohne Quelle
- `ae90ebae2842ff9f97f1` · `2026-08-26-handytarif-vergleichen-2026-guenstige-tarife` · Aussage über Downloadwert vs Gesprächsqualität ohne Beleg
- `fcb8168c18bd423c5180` · `2026-08-26-handytarif-vergleichen-2026-guenstige-tarife` · Unterschiedliche Aufgaben von 2‑Jahres‑ vs monatlich kündbarem Vertrag ohne Beleg
- `3ad12cdcf94bd8459bd8` · `2026-08-26-tagesgeld-zinsen-2026-die-besten-zinssaetze-im-vergleich` · Bei der Erläuterung von Vermittlungsportalen fehlt die Einordnung als 'Kreditdienstleistungsinstitute', die die Bundesbank als spezifischen Aspekt der Finanzaufsicht führt.
- `955e7ce750cd60cbfb4c` · `2026-08-26-warmwasser-sparen-rechnung-hinter-dem-hahn` · Die Annahme einer stabilen Tarifbasis ist riskant, da Anbieter trotz langjähriger Preisgarantien die Belieferung kurzfristig einstellen können, was Sammelklagen der VZBV nach sich zieht.
- `1cc830a25d3ae505dd0e` · `2026-08-28-lastschrift-und-dauerauftrag-abbuchungen-pruefen` · Die Frist von acht Wochen gilt für autorisierte Lastschriften (ohne Angabe von Gründen). Bei unautorisierten Lastschriften (ohne Mandat) beträgt die gesetzliche Frist zur Rückgabe 13 Monate.
- `32f827af8f4695488e97` · `2026-08-28-lastschrift-und-dauerauftrag-abbuchungen-pruefen` · Banken dürfen vom Zahler (Kontoinhaber) in der Regel kein Entgelt für eine Rücklastschrift verlangen, die mangels Deckung oder wegen eines berechtigten Widerspruchs erfolgt.
- `642d9c53e557ff642257` · `2026-08-28-lastschrift-und-dauerauftrag-abbuchungen-pruefen` · Es fehlt der Hinweis auf die gesetzliche 13-Monats-Frist gemäß Zahlungsdiensterecht (PSD2) für die Meldung nicht autorisierter oder fehlerhafter Kartenzahlungen.
- `8230373c2c33722d66d8` · `2026-08-28-lastschrift-und-dauerauftrag-abbuchungen-pruefen` · Die Bezeichnung als 'wirksamste Maßnahme' ist ein Superlativ ohne messbare Datenbasis oder Vergleich mit anderen Sicherheitsmechanismen.
- `efee7b0cefffa501cc57` · `2026-08-28-lastschrift-und-dauerauftrag-abbuchungen-pruefen` · Stromabschläge sind untypisch für Daueraufträge, da sich die Beträge nach Jahresabrechnungen meist ändern; hier ist die Lastschrift der Standard, um Zahlungsfehler zu vermeiden.
- `dc1e5d50a58f50e0ade1` · `2026-08-31-nachtstrom-tarife-wann-sich-ein-doppeltarifzaehler-noch-lohnt` · Die verlinkte Seite der Bundesnetzagentur ist eine reine Navigations-Übersicht und enthält keine der im Text versprochenen Beschreibungen zu Tarifbestandteilen oder Preisregelungen.
- `def8ad23c34566c795fe` · `2026-08-31-nachtstrom-tarife-wann-sich-ein-doppeltarifzaehler-noch-lohnt` · Die Verknüpfung der HT/NT-Definition mit der Bundesnetzagentur ist unpräzise, da die verlinkte Seite lediglich eine Themenübersicht ohne fachliche Definitionen darstellt.
- `3a607c5a8d1ea38f6b9c` · `2026-09-07-heizkosten-senken-mit-diesen-strategien-sparst-du-sofort` · Die Verbraucherzentrale nennt rund 6 % weniger Heizenergie pro Grad als Faustwert im Modellfall.
- `009906e47bcc8265b36a` · `2026-09-09-notgroschen-die-wahrheit-ueber-das-finanzielle-polster` · Angestellte reichen oft drei bis sechs Monatsausgaben als Sicherheit
- `3eab428a91b1b16b7df8` · `2026-09-20-finanzieller-puffer-wie-viel-notgroschen-ist-genug` · Die aktuelle Inflationsrate von +2,8 % wird nicht genannt, obwohl sie für die empfohlene regelmäßige Prüfung der Pufferhöhe die zentrale Rechengröße darstellt.
- `7da9383cbc6a45e1a3ac` · `2026-09-20-finanzieller-puffer-wie-viel-notgroschen-ist-genug` · Der Modellwert für Lebensmittel (320 €) wird nicht mit der aktuellen Preissteigerung von +0,4 % abgeglichen, um die Validität der Kalkulationsbasis zu stützen.
- `da7852bcca291061c39b` · `2026-09-20-finanzieller-puffer-wie-viel-notgroschen-ist-genug` · Die Modellrechnung für Fixkosten berücksichtigt nicht die spezifische Teuerung bei Energie (+12,7 %), was bei der Kalkulation von Strom und Gas zu einer Unterdeckung führen kann.
- `cbc90c8599328f2fab9b` · `2026-09-20-gasrechnung-senken-spaetsommer-check-spart-hunderte-euro` · Keine Quelle für den behaupteten Preis von 1 Cent pro kWh bei 18.000 kWh Jahresverbrauch, obwohl im Text 180 € Jahresersparnis gerechnet werden.
- `dc5ff05c5dda79d01373` · `2026-09-21-grundversorgung-strom-und-gas-was-sie-leistet` · Es fehlt der Hinweis auf die gesetzliche Befristung der Ersatzversorgung auf maximal drei Monate, nach denen sie automatisch endet.
- `06bc5a6bc11098317697` · `2026-09-28-zaehlerstand-ablesen-und-melden-schaetzwerte-vermeiden` · Keine Quelle für Umrechnungsfaktor von Kubikmetern in Kilowattstunden angegeben.
- `471944cae24a034c7c00` · `2026-09-28-zaehlerstand-ablesen-und-melden-schaetzwerte-vermeiden` · Keine Quelle für Aufbewahrungsfrist von drei Jahren angegeben.
- `74ebb28f8045ce060b8e` · `2026-09-30-last-minute-urlaub-so-schnappst-du-dir-das-sommer-schnaepp` · Keine Quelle für die Angabe, dass Nachlässe von bis zu 50 % nur Einzelfälle sind.
- `2eaf11bd229f7172ddeb` · `2026-10-02-gasabschlag-berechnen-so-planst-du-die-heizsaison-richtig` · Behauptung, dass Grundversorgung häufig teurer ist, wird nicht durch die angegebenen Quellen gestützt.
- `6b5921bdc76490587167` · `2026-10-02-preiswert-surfen-so-findest-du-den-optimalen-dsl-anschluss` · Seit 2026 nutzen die großen Anbieter die Technik mit dem Namen Vectoring; das ist ein Modellwert. Sie senkt das Rauschen auf der Leitung. In der Stadt sind damit bis zu 250 Mbps stabil drin.
- `a4ff01e649b789f19e6a` · `2026-10-02-preiswert-surfen-so-findest-du-den-optimalen-dsl-anschluss` · Für 50 Mbps zahlst du heute meist ca. 20–40 € im Monat; das ist ein Beispielwert.
- `42ccdfc1be1b43090a40` · `2026-10-05-erster-eigener-haushalt-fixkosten-richtig-ordnen` · Ein niedriger Startpreis mit teurem Gerät und hoher Folgegebühr ist über 24 Monate nicht günstiger als ein höherer Preis ohne Zusatzkosten; das ist ein Modellwert.
- `a67440a0785b3016ff83` · `2026-10-05-erster-eigener-haushalt-fixkosten-richtig-ordnen` · Ein Wechsel ist heute meist in wenigen Wochen erledigt.
- `c92de62eaad3f27928c1` · `2026-10-05-erster-eigener-haushalt-fixkosten-richtig-ordnen` · Der Gesetzgeber begrenzt die erste Bindung auf höchstens zwei Jahre. Danach kannst du mit einem Monat Vorlauf aussteigen.
- `25d6b9a720f981e8e9df` · `2026-10-07-7-gewohnheiten-fuer-finanzielle-freiheit` · Bei der Bewertung flexibler Kosten sollte die moderate Preisentwicklung bei Nahrungsmitteln (+0,4 %) den stark steigenden Energiekosten gegenübergestellt werden, um Sparpotenziale zu priorisieren.
- `3693b612533c24dcd1ea` · `2026-10-07-7-gewohnheiten-fuer-finanzielle-freiheit` · Der Ratgeber empfiehlt die Prüfung von Stromverträgen, vernachlässigt aber den massiven Preistrend bei Energie von +12,2 %, der die Kalkulation der Fixkosten aktuell dominiert.
- `c877eeff8842942c0071` · `2026-10-07-7-gewohnheiten-fuer-finanzielle-freiheit` · Die allgemeine Budget-Transparenz ist ohne Einbezug der Inflationsrate von 2,8 % unvollständig, da Preissteigerungen die Planungssicherheit der 'festen Kosten' kontinuierlich untergraben.
- `13f8cc92fccd1df81bd0` · `2026-10-07-campingurlaub-2026-clever-sparen-ohne-komfortverlust` · Ein teurerer Platz kann sich lohnen, wenn er wichtige Leistungen schon enthält.
- `a1617bdcc28149802f6d` · `2026-10-07-campingurlaub-2026-clever-sparen-ohne-komfortverlust` · Ein günstiger Stellplatz kann mehr Fahrten oder zusätzliche Anschaffungen nötig machen.
- `26b1c694d76bcc7af50f` · `2026-10-07-handyvertrag-kuendigen-raus-aus-der-kostenfalle-verlaengerung` · Der Ratgeber versäumt es, den für den Verbraucherschutz zentralen Regulierungsrahmen der 'Unternehmenspflichten' zu nennen, den die Bundesnetzagentur explizit als Fachthema führt.
- `9593e535bce55f4283e6` · `2026-10-07-handyvertrag-kuendigen-raus-aus-der-kostenfalle-verlaengerung` · Die Empfehlung zum Preisvergleich lässt den aktuellen Marktdruck (sinkende Umsätze bei O2) außer Acht, der für die Verhandlung von Rückholangeboten bei Kündigung entscheidend sein kann.
- `5204dfa2373f7ace266c` · `2026-10-07-urlaub-sparen-7-clevere-wege-deine-kasse-zu-fuellen` · Keine Quelle belegt die Empfehlung der Verbraucherzentrale, größere Ausgaben vorauszuplanen.
- `d6c7c3fa163d2d132d7f` · `2026-10-07-urlaub-sparen-7-clevere-wege-deine-kasse-zu-fuellen` · Keine Quelle belegt, dass der erste angezeigte Preis selten die ganze Reise abdeckt.
- `a10511ed618384aa7b88` · `2026-10-07-wie-smart-home-geraete-deine-stromrechnung-wirklich-druecken` · Der Artikel nennt keine regulatorischen Vorgaben oder Zertifizierungen (z. B. CE‑Kennzeichnung, Sicherheitsanforderungen) für Smart‑Home‑Geräte, obwohl solche Vorgaben von der Bundesnetzagentur beschrieben werden.
- `a74029dd4e284794d697` · `2026-10-09-balkonkraftwerk-foerderung-so-holst-du-dir-geld-zurueck` · Eine separate Meldung beim Netzbetreiber ist im Standardfall nicht mehr nötig.
- `4d0125136c5b940946e4` · `2026-10-09-energiekosten-senken-smarte-helfer-fuer-den-haushalt` · Lichtsteuerung: Bedarfssteuerung – 2 bis 5 % des Stromverbrauchs.
- `7c2624072c861d136c96` · `2026-10-12-dein-weg-zu-geringeren-monatskosten-schritt-fuer-schritt` · Die pauschale Behauptung zu Preisunterschieden zwischen Standardtarifen und Angeboten ist ein Marktdatum ohne Beleg oder eigene Messung (Regel 9a/9e).
- `d9d3004fbc05895c3f79` · `2026-10-12-dein-weg-zu-geringeren-monatskosten-schritt-fuer-schritt` · Die Aussage zum steigenden Strompreis ist unpräzise; die Quelle belegt einen konkreten Anstieg der Energiepreise um +12,7 %.
- `0bc3c32748dd7fd7b2be` · `2026-10-12-energieausweis-was-das-dokument-fuer-deine-fixkosten` · Für die behauptete volle Kontrolle fehlt der Hinweis auf den Unterschied zwischen Grundversorgung und Sonderverträgen, den 49 % der Haushalte nicht kennen.
- `188eeb2e94dcb37798ce` · `2026-10-12-energieausweis-was-das-dokument-fuer-deine-fixkosten` · Das Versprechen stabiler Fixkosten durch die Energieklasse ignoriert das Marktrisiko plötzlicher Lieferstopps trotz langfristiger Preisgarantien.
- `1dc0f20f9ab3a6b783bc` · `2026-10-12-energieausweis-was-das-dokument-fuer-deine-fixkosten` · Behauptung, dass ein fehlender Ausweis zu empfindlichen Bußgeldern führt, fehlt eine belegbare Quelle.
- `7b94ca07b36c0b7cb1cc` · `2026-10-12-energieausweis-was-das-dokument-fuer-deine-fixkosten` · Aussage, dass Baudenkmäler von der Ausweispflicht befreit sind, wird nicht durch die angegebene Quelle gestützt.
- `d80fab5e57c1d253cfec` · `2026-10-12-energieausweis-was-das-dokument-fuer-deine-fixkosten` · Die Modellrechnung suggeriert kalkulierbare Kosten, lässt aber das Risiko unzulässiger Preiserhöhungen durch Anbieter außer Acht.
- `ee321fa37210590f7e9b` · `2026-10-12-energieausweis-was-das-dokument-fuer-deine-fixkosten` · Keine Quelle für die Angabe, dass ein Energieausweis ein volles Jahrzehnt gültig ist, sofern keine größeren Umbauten erfolgen.
- `160952f2b75799295e08` · `2026-10-12-kleine-energiespar-tricks-die-deine-kosten-sofort-senken` · Die wichtige Unterscheidung zwischen teurer Grundversorgung und Sonderverträgen fehlt; fast jeder zweite Haushalt kennt diesen preisentscheidenden Unterschied nicht.
- `1f858dcbf40cca0ffc49` · `2026-10-12-kleine-energiespar-tricks-die-deine-kosten-sofort-senken` · Die Aussage zu dauerhaft stabilen Kosten ignoriert die aktuellen wettbewerblichen und regulatorischen Herausforderungen auf den Energiemärkten.
- `372bb51051e8bd7c5f71` · `2026-10-12-kleine-energiespar-tricks-die-deine-kosten-sofort-senken` · Viele Anbieter belohnen einen niedrigen Verbrauch mit besseren Konditionen
- `7e6087a4117a857a92c8` · `2026-10-12-kleine-energiespar-tricks-die-deine-kosten-sofort-senken` · Durch diese zwei Maßnahmen sparst du in dieser Beispielrechnung jährlich rund 140 €
- `97a5ffcafe13478133a4` · `2026-10-12-kleine-energiespar-tricks-die-deine-kosten-sofort-senken` · Bei der Analyse der Jahresabrechnung fehlt der Hinweis, dass Preiserhöhungen rechtlich unzulässig sein können und erfolgreich beklagt werden (Fall ExtraEnergie).
- `e28b4ad1f6d608d2ec77` · `2026-10-12-kleine-energiespar-tricks-die-deine-kosten-sofort-senken` · Strom (LED‑Umrüstung) | 100 € – 140 € | etwa 8 %
- `5c63bac8285f4680dae4` · `2026-10-12-waermepumpe-vs-gasheizung-2026-so-entscheidest-du-richtig` · Staatliche Zuschüsse senken deinen Eigenanteil in der Beispielrechnung unten um bis zu 70 %
- `1eae5c7e2bbd95a3362c` · `2026-10-23-stromkosten-senken-clevere-haushaltsgeraete-im-ueberblick` · Tabelle mit konkreten kWh‑Werten und Euro‑Ersparnissen für neue vs. alte Geräte.
- `04ae33652c1c5eb4e2b8` · `2026-10-24-bankgebuehren-senken-7-schritte-zum-guenstigeren-konto` · Ein kurzer Check spart dir oft mehrere hundert Euro im Jahr.
- `5223a3c7287ff81939cd` · `2026-10-24-bankgebuehren-senken-7-schritte-zum-guenstigeren-konto` · Faustregel: ... mehr als 5 % deines Nettoeinkommens ... Meist sinken diese Kosten um über 80 %
- `9800545ae945ec280b34` · `2026-10-24-bankgebuehren-senken-7-schritte-zum-guenstigeren-konto` · Ein Wechsel ist für dich in der Regel komplett kostenlos als Beispielwert.
- `bc0e4f2eb357a682c674` · `2026-10-24-bankgebuehren-senken-7-schritte-zum-guenstigeren-konto` · Bei einem normalen Einkommen sollten die Gebühren fast Null sein.
- `0d1977a0b6a7b59136f2` · `2026-10-24-energieeffizienz-im-haushalt-5-schnelle-spartricks` · Die Bezeichnung als 'beste Tarife' ist ein Superlativ ohne messbare Daten oder eigene Vergleichsmetrik.
- `d7c301604b02d49e8d65` · `2026-10-24-energieeffizienz-im-haushalt-5-schnelle-spartricks` · Der behauptete Budgetanteil von 30 % für Energie ist ein spezifischer Marktwert, der in der angegebenen Quelle nicht vorkommt.
- `3bfeb0118af92a780a47` · `2026-10-24-etf-sparplan-starten-schritt-fuer-schritt-zum-monatlichen` · Bei 5 % Rendite im Jahr entstehen rund 30.000 € – keine Quelle für die angenommene Rendite angegeben.
- `ed2161154dcee85da1ee` · `2026-10-24-etf-sparplan-starten-schritt-fuer-schritt-zum-monatlichen` · Angabe, dass die Einrichtung eines Sparplans meist weniger als 15 Minuten dauert, fehlt belegt.
- `f593fe21275bd9dcefef` · `2026-10-24-etf-sparplan-starten-schritt-fuer-schritt-zum-monatlichen` · Behauptung, dass einige Broker bereits ab 1 € monatlich starten, ohne Quelle.
- `c50fa5aac65321c98175` · `2026-10-27-frugalismus-familie-clever-sparen-ohne-verzicht` · Die massive Preissteigerung bei Energie von +12,7 % wird nicht als Ursache für die „Anspannung“ bei der Abrechnung angeführt, obwohl die Quelle dies explizit ausweist.
- `fbf03940d647d0866136` · `2026-10-27-frugalismus-familie-clever-sparen-ohne-verzicht` · Der Artikel versäumt es, die aktuelle Inflationsrate von +2,6 % (Stand November 2026) zu nennen, um den beschriebenen finanziellen Druck statistisch zu untermauern.
- `381dd90113dd1ee72f39` · `2026-10-28-flugvergleich-im-winter-so-findest-du-echte-billigfluege` · Das Versprechen, 'alle Gebühren' auf Portalen zu sehen, ist ohne Messgröße unpräzise, da Portale systembedingt nur eine Marktauswahl zeigen.
- `6f4b591e9cadb27adf49` · `2026-10-28-flugvergleich-im-winter-so-findest-du-echte-billigfluege` · Bei der Erwähnung von Stornierungen durch Airlines fehlt der Hinweis auf den rechtlichen Rahmen (z. B. EU-Fluggastrechte).
- `cf60024b74a5e86b50c0` · `2026-10-28-flugvergleich-im-winter-so-findest-du-echte-billigfluege` · Die statistische Aussage zur Preisgünstigkeit von Dienstag und Mittwoch ist eine Marktprognose ohne Beleg in der genannten Quelle.
- `294a7c7c900cfc2ad45e` · `2026-10-28-oekostrom-anbieter-wechseln-sicher-gruen-und-bezahlbar` · Eine Preisgarantie bietet keine absolute Sicherheit; Anbieter wie 'grüüün' stellten trotz 10-jähriger Garantie die Belieferung kurzfristig ein.
- `bd24be597976801c89c2` · `2026-10-28-oekostrom-anbieter-wechseln-sicher-gruen-und-bezahlbar` · Die Unkenntnis über Tarifunterschiede ist ein quantifizierbares Marktrisiko: 49 % der Haushalte kennen den Unterschied zwischen Grundversorgung und Sondervertrag nicht.
- `c08b944bb13dd55b2193` · `2026-10-28-oekostrom-anbieter-wechseln-sicher-gruen-und-bezahlbar` · Erklärung, dass Ökostromtarif den Verbrauch Strom aus grünen Quellen zuordnet, aber nicht exakt liefert, ohne Quellenangabe
- `e794266c45e96d579c02` · `2026-10-28-oekostrom-anbieter-wechseln-sicher-gruen-und-bezahlbar` · Die Markttransparenz wird Ende 2026 durch die neue HEDWIG-Festlegung der Bundesnetzagentur zur Veröffentlichung von Energiemarktdaten regulatorisch verschärft.
- `e8fda8bf680cbcccf982` · `2026-10-28-oekostrom-anbieter-wechseln-sicher-gruen-und-bezahlbar` · Aussage, dass im Jahr 2026 viele Zähler digital sind
- `eba3aa50dc083b67f7ed` · `2026-10-28-oekostrom-anbieter-wechseln-sicher-gruen-und-bezahlbar` · Garantien schützen nicht faktisch vor Preissprüngen, da Anbieter (z. B. ExtraEnergie) unzulässige Erhöhungen vornahmen, die gerichtlich gestoppt werden mussten.
- `f4d56a75ae2d0043e372` · `2026-10-28-oekostrom-anbieter-wechseln-sicher-gruen-und-bezahlbar` · Preisgarantie‑Definitionen (Voll‑ vs. Nettopreisgarantie) ohne klare Quellenangabe
- `f51de60f63472dd2c3dc` · `2026-10-28-oekostrom-anbieter-wechseln-sicher-gruen-und-bezahlbar` · Behauptung, dass Neukunden‑Boni meist nur im ersten Jahr gelten und danach die Preise stark steigen
- `2e13614d0439afbe45d7` · `2026-11-10-fenster-abdichten-so-stoppst-du-zugluft-an-alten-rahmen` · Ein Haus braucht immer einen gewissen Luftaustausch; hermetisches Verschließen erhöht Luftfeuchtigkeit
- `33bbada850220b68555f` · `2026-11-10-fenster-abdichten-so-stoppst-du-zugluft-an-alten-rahmen` · Abdichten reduziert Schall von außen
- `ad78f8828672acd54a15` · `2026-11-10-fenster-abdichten-so-stoppst-du-zugluft-an-alten-rahmen` · Schaumstoffstreifen halten nur 1‑2 Jahre
- `132f115281c0b3eeec27` · `2026-11-18-gas-anbieter-wechseln-strategien-gegen-hohe-heizkosten` · Der Hinweis, man habe meist nur zwei Wochen Zeit für die Kündigung, fehlt eine Quellenangabe.
- `3089c1619ee4735513b4` · `2026-11-18-gas-anbieter-wechseln-strategien-gegen-hohe-heizkosten` · Der Artikel behauptet, ein Wechsel sei technisch sicher und ohne Unterbrechung der Versorgung möglich, liefert aber keinen Nachweis dafür.
- `bbe384d44dcda4d6e7ee` · `2026-11-18-gas-anbieter-wechseln-strategien-gegen-hohe-heizkosten` · Es wird angegeben, dass viele Versorger den Preis nach dem ersten Jahr anheben, ohne dafür eine Quelle zu nennen.

## `2026-08-10-dsl-wechselbonus-sichern`

- Offene Live-Befunde: **1**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `1b7c9b9cac0290f71242` | luecke | **neu** | 10 € in Zeile 22 ohne Kennzeichnung · 25 € in Zeile 22 ohne Kennzeichnung | Aktuelle Wechselangebote ermöglichen oft Einsparungen von ca. 10 € bis 25 € pro Monat im Vergleich zu veralteten Best… |

### `1b7c9b9cac0290f71242`

**Befund:** Aktuelle Wechselangebote ermöglichen oft Einsparungen von ca. 10 € bis 25 € pro Monat im Vergleich zu veralteten Bestandskundentarifen.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 22: 10 € – **ohne** Kennzeichnung
- Heute in Zeile 22: 25 € – **ohne** Kennzeichnung

## `2026-08-10-sicher-heizen-so-schuetzt-dich-eine-preisgarantie-gas`

- Offene Live-Befunde: **5**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `124ff2c3cd3917c274aa` | praezision | 2026-12-07 · 4. Entscheidung | kein Wert genannt (Aussage/Präzision) | Die Bewerbung des Vergleichsportals mit dem Superlativ 'Die besten Tarife' erfolgt ohne messbare Daten oder Auswahlkr… |
| `4b611238687bb34809ab` | luecke | 2026-12-07 · 2. Entscheidung | kein Wert genannt (Aussage/Präzision) | Behauptung, dass eine 24‑Monate‑Garantie nur vorteilhaft ist, wenn der Einstiegspreis nicht massiv über dem Marktdurc… |
| `7bdec96c0329769bebe6` | luecke | 2026-12-07 · 4. Entscheidung | 13 Cent in Zeile 84 ohne Kennzeichnung | Die im Artikel als Fakten genannten Gaspreise für Oktober 2026 (11 bis 13 Cent/kWh) sind nicht durch die Fundstelle b… |
| `96b77913f7e4f800b6ed` | luecke | 2026-12-07 · 2. Entscheidung | kein Wert genannt (Aussage/Präzision) | Keine Quelle belegt, dass Steuern, Umlagen oder Netzentgelte bei einer Gaspreisgarantie vertraglich ausgenommen werde… |
| `a56734aa032e0ed9e0c4` | luecke | 2026-12-07 · 4. Entscheidung | kein Wert genannt (Aussage/Präzision) | Der für den Verbraucherschutz zentrale Regulierungsrahmen (Sonderkündigungsrecht, Informationspflichten der Versorger… |

### `124ff2c3cd3917c274aa`

**Befund:** Die Bewerbung des Vergleichsportals mit dem Superlativ 'Die besten Tarife' erfolgt ohne messbare Daten oder Auswahlkriterien in der Recherchegrundlage.

**Frühere Entscheidung (2026-12-07):** KI-Autopilot

> [erledigt] Fortgeltung: Seit der Entscheidung vom 2026-12-05 (Frank Hartung) wurde der Text nur typografisch oder betrieblich geändert (Groß-/Kleinschreibung, Leerzeichen, Links, Betriebsflächen); der Wortlaut der Aussagen ist identisch. Die Entscheidung gilt fort. Deterministisch geprüft vom KI-Autopiloten.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `4b611238687bb34809ab`

**Befund:** Behauptung, dass eine 24‑Monate‑Garantie nur vorteilhaft ist, wenn der Einstiegspreis nicht massiv über dem Marktdurchschnitt liegt, fehlt jede Marktdaten‑Quelle.

**Frühere Entscheidung (2026-12-07):** KI-Autopilot

> [erledigt] Fortgeltung: Seit der Entscheidung vom 2026-12-05 (Frank Hartung) wurde der Text nur typografisch oder betrieblich geändert (Groß-/Kleinschreibung, Leerzeichen, Links, Betriebsflächen); der Wortlaut der Aussagen ist identisch. Die Entscheidung gilt fort. Deterministisch geprüft vom KI-Autopiloten.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `7bdec96c0329769bebe6`

**Befund:** Die im Artikel als Fakten genannten Gaspreise für Oktober 2026 (11 bis 13 Cent/kWh) sind nicht durch die Fundstelle belegt, die lediglich eine allgemeine Themenübersicht darstellt.

**Frühere Entscheidung (2026-12-07):** KI-Autopilot

> [erledigt] Fortgeltung: Seit der Entscheidung vom 2026-12-05 (Frank Hartung) wurde der Text nur typografisch oder betrieblich geändert (Groß-/Kleinschreibung, Leerzeichen, Links, Betriebsflächen); der Wortlaut der Aussagen ist identisch. Die Entscheidung gilt fort. Deterministisch geprüft vom KI-Autopiloten.

- Heute in Zeile 84: 13 Cent – **ohne** Kennzeichnung

### `96b77913f7e4f800b6ed`

**Befund:** Keine Quelle belegt, dass Steuern, Umlagen oder Netzentgelte bei einer Gaspreisgarantie vertraglich ausgenommen werden können.

**Frühere Entscheidung (2026-12-07):** KI-Autopilot

> [erledigt] Fortgeltung: Seit der Entscheidung vom 2026-12-05 (Frank Hartung) wurde der Text nur typografisch oder betrieblich geändert (Groß-/Kleinschreibung, Leerzeichen, Links, Betriebsflächen); der Wortlaut der Aussagen ist identisch. Die Entscheidung gilt fort. Deterministisch geprüft vom KI-Autopiloten.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `a56734aa032e0ed9e0c4`

**Befund:** Der für den Verbraucherschutz zentrale Regulierungsrahmen (Sonderkündigungsrecht, Informationspflichten der Versorger) wird in der Fundstelle nicht inhaltlich bestätigt.

**Frühere Entscheidung (2026-12-07):** KI-Autopilot

> [erledigt] Fortgeltung: Seit der Entscheidung vom 2026-12-05 (Frank Hartung) wurde der Text nur typografisch oder betrieblich geändert (Groß-/Kleinschreibung, Leerzeichen, Links, Betriebsflächen); der Wortlaut der Aussagen ist identisch. Die Entscheidung gilt fort. Deterministisch geprüft vom KI-Autopiloten.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-08-12-geld-abheben-im-ausland-gebuehren-vermeiden`

- Offene Live-Befunde: **3**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `77520584b5afd8ebd7f7` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Es wird angegeben, dass der Kurs am Automaten häufig über dem Referenzkurs der Bank liegt, jedoch fehlt ein Beleg dafür. |
| `a3be3d50280d4fe0a1d8` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Der Artikel behauptet, dass der Betreiber des Automaten ein eigenes Entgelt verlangt, ohne dafür eine Quelle anzugeben. |
| `d6cc7bae16dead3e610b` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Die Empfehlung, nur Automaten von Banken und nicht von Aufstellern in Touristenzonen zu nutzen, ist unspezifisch und… |

### `77520584b5afd8ebd7f7`

**Befund:** Es wird angegeben, dass der Kurs am Automaten häufig über dem Referenzkurs der Bank liegt, jedoch fehlt ein Beleg dafür.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `a3be3d50280d4fe0a1d8`

**Befund:** Der Artikel behauptet, dass der Betreiber des Automaten ein eigenes Entgelt verlangt, ohne dafür eine Quelle anzugeben.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `d6cc7bae16dead3e610b`

**Befund:** Die Empfehlung, nur Automaten von Banken und nicht von Aufstellern in Touristenzonen zu nutzen, ist unspezifisch und nicht durch Daten belegt.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-08-12-preisgarantie-gas-so-sicherst-du-dir-guenstige-tarife-fuer-2026`

- Offene Live-Befunde: **6**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `30caa57be394afb62947` | luecke | 2026-12-07 · 7. Entscheidung | nicht mehr im Text: 11,93 Cent | Für den angeführten BDEW-Durchschnittspreis von 11,93 Cent/kWh fehlt in den Recherche-Fundstellen ein entsprechender… |
| `32a3ea879f2cf126b3a7` | luecke | 2026-12-07 · 7. Entscheidung | kein Wert genannt (Aussage/Präzision) | Der Artikel lässt den in der Quelle explizit genannten Regulierungsrahmen der 'Unternehmenspflichten' unerwähnt, der… |
| `58c4402b0ff3bc45d5cc` | luecke | 2026-12-07 · 2. Entscheidung | kein Wert genannt (Aussage/Präzision) | Die genannten Sonderkündigungsrechte bei einseitiger Preiserhöhung werden in den bereitgestellten Quellen nicht behan… |
| `5a33a73fefff74aa0a57` | luecke | 2026-12-07 · 2. Entscheidung | kein Wert genannt (Aussage/Präzision) | Keine Quelle aus den bereitgestellten URLs bestätigt die Pflicht zur ein‑monatigen Vorabinformation bei Preisänderung… |
| `c583efe1ce02df3ca2d7` | luecke | 2026-12-07 · 7. Entscheidung | nicht mehr im Text: 360 € | Die im Artikel genannte Ersparnis-Berechnung der Bundesnetzagentur für Januar 2026 (360 €) wird durch die allgemeine… |
| `d6ae25dfbe5a1b2f622d` | luecke | 2026-12-07 · 2. Entscheidung | kein Wert genannt (Aussage/Präzision) | Keine der angegebenen Quellen erklärt die Funktionsweise von Pakettarifen und die mögliche Verfall‑Risiken bei Unterv… |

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

**Frühere Entscheidung (2026-12-07):** KI-Autopilot

> [erledigt] Fortgeltung: Seit der Entscheidung vom 2026-12-05 (Frank Hartung) wurde der Text nur typografisch oder betrieblich geändert (Groß-/Kleinschreibung, Leerzeichen, Links, Betriebsflächen); der Wortlaut der Aussagen ist identisch. Die Entscheidung gilt fort. Deterministisch geprüft vom KI-Autopiloten.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `5a33a73fefff74aa0a57`

**Befund:** Keine Quelle aus den bereitgestellten URLs bestätigt die Pflicht zur ein‑monatigen Vorabinformation bei Preisänderungen für Haushaltskunden.

**Frühere Entscheidung (2026-12-07):** KI-Autopilot

> [erledigt] Fortgeltung: Seit der Entscheidung vom 2026-12-05 (Frank Hartung) wurde der Text nur typografisch oder betrieblich geändert (Groß-/Kleinschreibung, Leerzeichen, Links, Betriebsflächen); der Wortlaut der Aussagen ist identisch. Die Entscheidung gilt fort. Deterministisch geprüft vom KI-Autopiloten.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `c583efe1ce02df3ca2d7`

**Befund:** Die im Artikel genannte Ersparnis-Berechnung der Bundesnetzagentur für Januar 2026 (360 €) wird durch die allgemeine Übersichtsseite der Behörde nicht gestützt.

**Frühere Entscheidung (2026-12-07):** KI-Autopilot

> [erledigt] Fortgeltung: Seit der Entscheidung vom 2026-12-05 (Frank Hartung) wurde der Text nur typografisch oder betrieblich geändert (Groß-/Kleinschreibung, Leerzeichen, Links, Betriebsflächen); der Wortlaut der Aussagen ist identisch. Die Entscheidung gilt fort. Deterministisch geprüft vom KI-Autopiloten.

- Im heutigen Text nicht mehr vorhanden: 360 €

### `d6ae25dfbe5a1b2f622d`

**Befund:** Keine der angegebenen Quellen erklärt die Funktionsweise von Pakettarifen und die mögliche Verfall‑Risiken bei Unterverbrauch.

**Frühere Entscheidung (2026-12-07):** KI-Autopilot

> [erledigt] Fortgeltung: Seit der Entscheidung vom 2026-12-05 (Frank Hartung) wurde der Text nur typografisch oder betrieblich geändert (Groß-/Kleinschreibung, Leerzeichen, Links, Betriebsflächen); der Wortlaut der Aussagen ist identisch. Die Entscheidung gilt fort. Deterministisch geprüft vom KI-Autopiloten.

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

## `2026-08-14-wlan-verbessern-so-bringst-du-speed-in-jede-ecke`

- Offene Live-Befunde: **3**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `29eea3c457afaba3d7bd` | luecke | **neu** | 350 € in Zeile 58 gekennzeichnet · 24 Monate in Zeile 58 gekennzeichnet | Ein Wechsel zum modernen Provider bringt oft über 350 € in 24 Monaten; das ist eine Modellannahme. |
| `8a0df5531569ec042ec4` | praezision | **neu** | 40 % in Zeile 23 gekennzeichnet | Ein freier Standplatz steigert den Empfang um bis zu 40 %. |
| `bda1b543db068b3e00ff` | luecke | **neu** | 45 € in Zeile 3 gekennzeichnet | Im Check: Du zahlst jeden Monat rund 45 € für einen schnellen Anschluss; das ist ein Modellwert. |

### `29eea3c457afaba3d7bd`

**Befund:** Ein Wechsel zum modernen Provider bringt oft über 350 € in 24 Monaten; das ist eine Modellannahme.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 58: 350 € – gekennzeichnet („annahme“)
- Heute in Zeile 58: 24 Monate – gekennzeichnet („annahme“)

### `8a0df5531569ec042ec4`

**Befund:** Ein freier Standplatz steigert den Empfang um bis zu 40 %.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 23: 40 % – gekennzeichnet („modellwert“)

### `bda1b543db068b3e00ff`

**Befund:** Im Check: Du zahlst jeden Monat rund 45 € für einen schnellen Anschluss; das ist ein Modellwert.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 3: 45 € – gekennzeichnet („modellwert“)

## `2026-08-17-abos-und-vertraege-stiller-posten-haushaltsplan`

- Offene Live-Befunde: **4**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `3a3269aa4a2e95d780ad` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Ein Jahresabo ohne Abbuchung im letzten Monat ist im Haushalt trotzdem eine laufende Verpflichtung |
| `c3ff13d7ca048da95112` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Bei einer Lastschrift kannst du die Abbuchung über deine Bank zurückgeben lassen |
| `ec052a0155f98740a3b5` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Ein Dienst, der gegen Gebühr kündigt, ändert nichts an den Fristen |
| `ee3a722844f4b84b84b8` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Die häufigste Panne ist die Kündigung zum falschen Zeitpunkt |

### `3a3269aa4a2e95d780ad`

**Befund:** Ein Jahresabo ohne Abbuchung im letzten Monat ist im Haushalt trotzdem eine laufende Verpflichtung

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `c3ff13d7ca048da95112`

**Befund:** Bei einer Lastschrift kannst du die Abbuchung über deine Bank zurückgeben lassen

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `ec052a0155f98740a3b5`

**Befund:** Ein Dienst, der gegen Gebühr kündigt, ändert nichts an den Fristen

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `ee3a722844f4b84b84b8`

**Befund:** Die häufigste Panne ist die Kündigung zum falschen Zeitpunkt

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-08-19-dsl-vergleich-so-findest-du-guenstigeres-internet`

- Offene Live-Befunde: **2**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `991bda7b2298b751f4e6` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Die Behauptung einer garantierten Versorgung ist rechtlich zu weitgehend; die Bundesnetzagentur führt lediglich Unter… |
| `ae71596724d7a243217b` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Der Artikel ignoriert die regulatorisch und technisch relevante Kupfer-Glas-Migration, welche die langfristige Verfüg… |

### `991bda7b2298b751f4e6`

**Befund:** Die Behauptung einer garantierten Versorgung ist rechtlich zu weitgehend; die Bundesnetzagentur führt lediglich Unternehmenspflichten und die Grundversorgung als Aufsichtsthemen auf.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `ae71596724d7a243217b`

**Befund:** Der Artikel ignoriert die regulatorisch und technisch relevante Kupfer-Glas-Migration, welche die langfristige Verfügbarkeit und den Wechselzwang von DSL-Anschlüssen maßgeblich beeinflusst.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-08-20-so-findest-du-den-richtigen-dsl-tarif-fuer-dein-zuhause`

- Offene Live-Befunde: **2**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `91894b9b1535765acdca` | luecke | 2026-12-01 · 1. Entscheidung | kein Wert genannt (Aussage/Präzision) | Der Artikel versäumt es, den gesetzlichen Regulierungsrahmen (z. B. Entschädigung bei Wechselproblemen) zu nennen, ob… |
| `f7b9c93c6a9be1368b06` | veraltet | **neu** | kein Wert genannt (Aussage/Präzision) | Die Einstufung von Glasfaser als teure 'Premium-Variante' ist überholt, da neue Schnäppchentarife den Markt preislich… |

### `91894b9b1535765acdca`

**Befund:** Der Artikel versäumt es, den gesetzlichen Regulierungsrahmen (z. B. Entschädigung bei Wechselproblemen) zu nennen, obwohl die Fachseite der Aufsichtsbehörde als Beleg angeführt wird.

**Frühere Entscheidung (2026-12-01):** Arena-Redaktion (Herausgeber-Auftrag: Frank Hartung), 01.12.2026

> B6-Muster (Regulierungsrahmen ergaenzt): Neuer Abschnitt 'Deine Rechte beim Anbieterwechsel' mit den belegten TKG-Regeln – Ausfallentschaedigung 10 EUR/Arbeitstag oder 20 % Monatsentgelt (das Hoechstere) bei mehr als einem Arbeitstag Ausfall, Erstlaufzeit max. 24 Monate danach Kuendigung 1 Monat, Sonderkündigungsrecht bei Preiserhoehung, Bundesnetzagentur als Beschwerdestelle. Quelle: BNetzA 'Neue Kundenrechte'. Text geaendert und gelesen. Befund geschlossen.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `f7b9c93c6a9be1368b06`

**Befund:** Die Einstufung von Glasfaser als teure 'Premium-Variante' ist überholt, da neue Schnäppchentarife den Markt preislich verändern.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-08-21-mietwagen-buchen-ohne-kaution-fallen-urlaub`

- Offene Live-Befunde: **2**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `d5fb8c9586bba14c7d5c` | luecke | **neu** | 8 € in Zeile 57 gekennzeichnet · 15 € in Zeile 57 gekennzeichnet | Preisangaben für Zusatzfahrer (8 €–15 € pro Tag) fehlen einer fundierten Quelle. |
| `dc6c6317742d5982ffa4` | luecke | **neu** | 900 € in Zeile 5 gekennzeichnet · 2.500 € in Zeile 5 gekennzeichnet | Keine Quelle belegt die genannte Kautionshöhe von 900 € bis 2.500 € bei Mietwagen. |

### `d5fb8c9586bba14c7d5c`

**Befund:** Preisangaben für Zusatzfahrer (8 €–15 € pro Tag) fehlen einer fundierten Quelle.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 57: 8 € – gekennzeichnet („modellwert“)
- Heute in Zeile 57: 15 € – gekennzeichnet („modellwert“)

### `dc6c6317742d5982ffa4`

**Befund:** Keine Quelle belegt die genannte Kautionshöhe von 900 € bis 2.500 € bei Mietwagen.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 5: 900 € – gekennzeichnet („modellwert“)
- Heute in Zeile 5: 2.500 € – gekennzeichnet („modellwert“)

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
| `3e0c5fa74179e97866b8` | luecke | **neu** | 9,99 € in Zeile 31 gekennzeichnet | Preisangabe 9,99 € monatlich ohne Quelle |
| `ae90ebae2842ff9f97f1` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Aussage über Downloadwert vs Gesprächsqualität ohne Beleg |
| `fcb8168c18bd423c5180` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Unterschiedliche Aufgaben von 2‑Jahres‑ vs monatlich kündbarem Vertrag ohne Beleg |

### `3e0c5fa74179e97866b8`

**Befund:** Preisangabe 9,99 € monatlich ohne Quelle

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 31: 9,99 € – gekennzeichnet („modellrechnung“)

### `ae90ebae2842ff9f97f1`

**Befund:** Aussage über Downloadwert vs Gesprächsqualität ohne Beleg

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `fcb8168c18bd423c5180`

**Befund:** Unterschiedliche Aufgaben von 2‑Jahres‑ vs monatlich kündbarem Vertrag ohne Beleg

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-08-26-tagesgeld-zinsen-2026-die-besten-zinssaetze-im-vergleich`

- Offene Live-Befunde: **1**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `3ad12cdcf94bd8459bd8` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Bei der Erläuterung von Vermittlungsportalen fehlt die Einordnung als 'Kreditdienstleistungsinstitute', die die Bunde… |

### `3ad12cdcf94bd8459bd8`

**Befund:** Bei der Erläuterung von Vermittlungsportalen fehlt die Einordnung als 'Kreditdienstleistungsinstitute', die die Bundesbank als spezifischen Aspekt der Finanzaufsicht führt.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-08-26-warmwasser-sparen-rechnung-hinter-dem-hahn`

- Offene Live-Befunde: **6**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `278d89267d9122a1e9d8` | luecke | 2026-11-11 · 2. Entscheidung | kein Wert genannt (Aussage/Präzision) | Angaben zu gesetzlichen Vorgaben für Warmwassertemperaturen zur Vermeidung von Legionellen werden nicht durch die ber… |
| `6f15e221c937801bf8c6` | luecke | 2026-12-08 · 1. Entscheidung | nicht mehr im Text: 49 % | Der Ratgeber rät zur Nutzung des eigenen Tarifs für Berechnungen, lässt aber die laut vzbv für 49 % der Haushalte unk… |
| `7efbcd7a4275fe1577bb` | luecke | 2026-11-11 · 2. Entscheidung | kein Wert genannt (Aussage/Präzision) | Verweise auf die Verbraucherzentrale (Tipps zum Heizkosten sparen, Heizung optimieren) können nicht mit den angegeben… |
| `955e7ce750cd60cbfb4c` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Die Annahme einer stabilen Tarifbasis ist riskant, da Anbieter trotz langjähriger Preisgarantien die Belieferung kurz… |
| `971a719f94ca492f640e` | luecke | 2026-12-08 · 3. Entscheidung | 0,30 € in Zeile 53 gekennzeichnet | Der Preis von 0,30 € pro Kilowattstunde in der Modellrechnung ist nicht mit einer Quelle belegt. |
| `f34a58e7513ee2b08339` | luecke | 2026-12-08 · 1. Entscheidung | kein Wert genannt (Aussage/Präzision) | Die Verlässlichkeit von Tarifen mit Preisgarantien ist aktuell eingeschränkt, da Anbieter wie grüüün die Belieferung… |

### `278d89267d9122a1e9d8`

**Befund:** Angaben zu gesetzlichen Vorgaben für Warmwassertemperaturen zur Vermeidung von Legionellen werden nicht durch die bereitgestellten Quellen gestützt.

**Frühere Entscheidung (2026-11-11):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 11.11.2026)

> Die gesetzlichen Werte stehen heute mit Quelle im Abschnitt „Was Legionellen mit der Temperatur machen“: „Die Verbraucherzentrale nennt in ihrem Ratgeber Kosten für Warmwasser senken die maßgeblichen Werte: Im gesamten Warmwasser-Leitungssystem sollen mindestens 55 °C herrschen … In Speichern mit mehr als 400 Litern muss das Wasser am Speicherausgang gemäß Trinkwasserverordnung immer mindestens 60 °C erreichen … Prüfe die Einstellung deshalb alle drei Monate.“

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `6f15e221c937801bf8c6`

**Befund:** Der Ratgeber rät zur Nutzung des eigenen Tarifs für Berechnungen, lässt aber die laut vzbv für 49 % der Haushalte unklare Unterscheidung zwischen Grundversorgung und Sonderverträgen aus.

**Frühere Entscheidung (2026-12-08):** KI-Autopilot

> [erledigt] Im Artikel steht der Satz "Setze deinen eigenen Tarif ein, um die Ersparnis zu bewerten." als Empfehlung, nicht als behauptete Marktinformation. Die Beanstandung verlangt nur einen ergänzenden Hinweis auf die Unterscheidung von Grundversorgung und Sonderverträgen, ändert aber nichts an einer falschen oder irreführenden Tatsache. Daher ist keine Korrektur nötig. [KI-Autopilot (groq); Plausibilität: Stelle ohne Zahl und keine Präzisionsrüge]

- Im heutigen Text nicht mehr vorhanden: 49 %

### `7efbcd7a4275fe1577bb`

**Befund:** Verweise auf die Verbraucherzentrale (Tipps zum Heizkosten sparen, Heizung optimieren) können nicht mit den angegebenen Fundstellen belegt werden.

**Frühere Entscheidung (2026-11-11):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 11.11.2026)

> Am heutigen Text geprüft (SHA-256 e30b40915c72): Die verlangte Quelle steht im Abschnitt „Warum die Abrechnung oft eine eigene Zeile braucht?“ inline – „Was du selbst steuern kannst und was Sache der Anlagentechnik bleibt, beschreibt die Verbraucherzentrale im Ratgeber [Kosten für Warmwasser senken](https://www.verbraucherzentrale.“. Der Befund trifft die heutige Fassung damit nicht mehr.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `955e7ce750cd60cbfb4c`

**Befund:** Die Annahme einer stabilen Tarifbasis ist riskant, da Anbieter trotz langjähriger Preisgarantien die Belieferung kurzfristig einstellen können, was Sammelklagen der VZBV nach sich zieht.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `971a719f94ca492f640e`

**Befund:** Der Preis von 0,30 € pro Kilowattstunde in der Modellrechnung ist nicht mit einer Quelle belegt.

**Frühere Entscheidung (2026-12-08):** KI-Autopilot

> [erledigt] Im Artikel wird der Preis von 0,30 € pro Kilowattstunde ausdrücklich als frei gewählte Rechenannahme bzw. Modellwert gekennzeichnet („kein Marktpreis, sondern eine Rechenannahme“). Damit ist die fehlende Quellenangabe kein Fehler, sondern bewusst so dargestellt. [KI-Autopilot (groq); Plausibilität: Stelle nicht mehr wörtlich im Text]

- Heute in Zeile 53: 0,30 € – gekennzeichnet („rechenannahme“)

### `f34a58e7513ee2b08339`

**Befund:** Die Verlässlichkeit von Tarifen mit Preisgarantien ist aktuell eingeschränkt, da Anbieter wie grüüün die Belieferung trotz langfristiger Zusagen eingestellt haben.

**Frühere Entscheidung (2026-12-08):** KI-Autopilot

> [erledigt] Im Artikeltext erscheint die Formulierung "Setze deshalb deinen eigenen Tarif ein:", jedoch wird keinerlei Aussage über die Verlässlichkeit von Preisgarantien oder über den Anbieter grüüün gemacht. Da die beanstandete Aussage im Text nicht vorkommt, ist keine Korrektur nötig. [KI-Autopilot (groq); Plausibilität: Stelle ohne Zahl und keine Präzisionsrüge]

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-08-28-lastschrift-und-dauerauftrag-abbuchungen-pruefen`

- Offene Live-Befunde: **5**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `1cc830a25d3ae505dd0e` | praezision | **neu** | 13 Monate in Zeile 177 ohne Kennzeichnung | Die Frist von acht Wochen gilt für autorisierte Lastschriften (ohne Angabe von Gründen). Bei unautorisierten Lastschr… |
| `32f827af8f4695488e97` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Banken dürfen vom Zahler (Kontoinhaber) in der Regel kein Entgelt für eine Rücklastschrift verlangen, die mangels Dec… |
| `642d9c53e557ff642257` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Es fehlt der Hinweis auf die gesetzliche 13-Monats-Frist gemäß Zahlungsdiensterecht (PSD2) für die Meldung nicht auto… |
| `8230373c2c33722d66d8` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Die Bezeichnung als 'wirksamste Maßnahme' ist ein Superlativ ohne messbare Datenbasis oder Vergleich mit anderen Sich… |
| `efee7b0cefffa501cc57` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Stromabschläge sind untypisch für Daueraufträge, da sich die Beträge nach Jahresabrechnungen meist ändern; hier ist d… |

### `1cc830a25d3ae505dd0e`

**Befund:** Die Frist von acht Wochen gilt für autorisierte Lastschriften (ohne Angabe von Gründen). Bei unautorisierten Lastschriften (ohne Mandat) beträgt die gesetzliche Frist zur Rückgabe 13 Monate.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 177: 13 Monate – **ohne** Kennzeichnung

### `32f827af8f4695488e97`

**Befund:** Banken dürfen vom Zahler (Kontoinhaber) in der Regel kein Entgelt für eine Rücklastschrift verlangen, die mangels Deckung oder wegen eines berechtigten Widerspruchs erfolgt.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `642d9c53e557ff642257`

**Befund:** Es fehlt der Hinweis auf die gesetzliche 13-Monats-Frist gemäß Zahlungsdiensterecht (PSD2) für die Meldung nicht autorisierter oder fehlerhafter Kartenzahlungen.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `8230373c2c33722d66d8`

**Befund:** Die Bezeichnung als 'wirksamste Maßnahme' ist ein Superlativ ohne messbare Datenbasis oder Vergleich mit anderen Sicherheitsmechanismen.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `efee7b0cefffa501cc57`

**Befund:** Stromabschläge sind untypisch für Daueraufträge, da sich die Beträge nach Jahresabrechnungen meist ändern; hier ist die Lastschrift der Standard, um Zahlungsfehler zu vermeiden.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-08-31-nachtstrom-tarife-wann-sich-ein-doppeltarifzaehler-noch-lohnt`

- Offene Live-Befunde: **2**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `dc1e5d50a58f50e0ade1` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Die verlinkte Seite der Bundesnetzagentur ist eine reine Navigations-Übersicht und enthält keine der im Text versproc… |
| `def8ad23c34566c795fe` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Die Verknüpfung der HT/NT-Definition mit der Bundesnetzagentur ist unpräzise, da die verlinkte Seite lediglich eine T… |

### `dc1e5d50a58f50e0ade1`

**Befund:** Die verlinkte Seite der Bundesnetzagentur ist eine reine Navigations-Übersicht und enthält keine der im Text versprochenen Beschreibungen zu Tarifbestandteilen oder Preisregelungen.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `def8ad23c34566c795fe`

**Befund:** Die Verknüpfung der HT/NT-Definition mit der Bundesnetzagentur ist unpräzise, da die verlinkte Seite lediglich eine Themenübersicht ohne fachliche Definitionen darstellt.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-09-03-kreditkarte-vergleichen-kostenlos-sicher-bezahlen`

- Offene Live-Befunde: **5**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `16b3b8584ff802803aa9` | luecke | 2026-12-09 · 3. Entscheidung | kein Wert genannt (Aussage/Präzision) | Angaben zum Fremdwährungsentgelt von „fast zwei Prozent“ bei Zahlungen in fremder Währung fehlen jede belegbare Refer… |
| `7ff042b6fe804cdf101b` | praezision | 2026-12-08 · 3. Entscheidung | kein Wert genannt (Aussage/Präzision) | Formulierungen wie „einige Anbieter ohne Auslandsgebühr gehören zu den besten Karten für Reisen“ sind pauschal und oh… |
| `bec83c4b814183fa1086` | luecke | 2026-12-08 · 3. Entscheidung | kein Wert genannt (Aussage/Präzision) | Die Aussage, dass die kostenlose Sperr‑Notrufnummer 116 für alle Karten in Deutschland gilt, wird nicht durch eine Qu… |
| `f9aff86b6eba71b153a6` | luecke | 2026-12-09 · 3. Entscheidung | 12 % in Zeile 147 ohne Kennzeichnung · 20 % in Zeile 9 ohne Kennzeichnung | Die Angabe, dass Sollzinsen bei Teilzahlung zwischen 12 % und 20 % liegen, ist nicht mit einer Quelle belegt. |
| `fed9215b770ea4879eda` | luecke | 2026-12-09 · 3. Entscheidung | kein Wert genannt (Aussage/Präzision) | Die Behauptung, dass eine gute Kreditkarte im Jahr nichts kostet (keine Jahres‑ und keine Fremdwährungsgebühr), wird… |

### `16b3b8584ff802803aa9`

**Befund:** Angaben zum Fremdwährungsentgelt von „fast zwei Prozent“ bei Zahlungen in fremder Währung fehlen jede belegbare Referenz.

**Frühere Entscheidung (2026-12-09):** KI-Autopilot

> [erledigt] Die Angabe von zwei Prozent wird im Text ausdrücklich als Teil eines Modellfalls eingeleitet und nicht als allgemeingültiger Marktfakt dargestellt. Zudem wurde die beanstandete Formulierung 'fast zwei Prozent' entfernt. [KI-Autopilot (gemini); Plausibilität: Stelle nicht mehr wörtlich im Text]

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `7ff042b6fe804cdf101b`

**Befund:** Formulierungen wie „einige Anbieter ohne Auslandsgebühr gehören zu den besten Karten für Reisen“ sind pauschal und ohne messbare Daten unpräzise.

**Frühere Entscheidung (2026-12-08):** KI-Autopilot

> [korrigiert] Im Text steht die pauschale Aussage „Anbieter ohne Auslandsgebühr gibt es einige. Für Reisende sind sie deshalb einen genauen Blick wert.“ Sie enthält keine messbaren Daten und ist damit unpräzise. Deshalb muss die Formulierung abgeschwächt oder als Hinweis gekennzeichnet werden. [KI-Autopilot (groq); Text minimal korrigiert]

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `bec83c4b814183fa1086`

**Befund:** Die Aussage, dass die kostenlose Sperr‑Notrufnummer 116 für alle Karten in Deutschland gilt, wird nicht durch eine Quelle gestützt.

**Frühere Entscheidung (2026-12-08):** KI-Autopilot

> [erledigt] Der Befund schlägt lediglich eine ergänzende Quellenangabe vor. Da die Information zur Sperr-Notrufnummer 116 116 sachlich korrekt ist und durch das Fehlen einer expliziten Quelle nicht irreführend wird, ist gemäß Regel 1c keine Korrektur erforderlich. [KI-Autopilot (gemini); Plausibilität: Stelle nicht mehr wörtlich im Text]

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `f9aff86b6eba71b153a6`

**Befund:** Die Angabe, dass Sollzinsen bei Teilzahlung zwischen 12 % und 20 % liegen, ist nicht mit einer Quelle belegt.

**Frühere Entscheidung (2026-12-09):** KI-Autopilot

> [erledigt] Die beanstandeten Zahlenwerte (12 % bis 20 %) für Sollzinsen sind im aktuellen Artikeltext nicht mehr enthalten. Es wird lediglich allgemein auf hohe Zinsen bei Teilzahlung hingewiesen. [KI-Autopilot (gemini); Plausibilität: Stelle nicht mehr wörtlich im Text]

- Heute in Zeile 147: 12 % – **ohne** Kennzeichnung
- Heute in Zeile 9: 20 % – **ohne** Kennzeichnung

### `fed9215b770ea4879eda`

**Befund:** Die Behauptung, dass eine gute Kreditkarte im Jahr nichts kostet (keine Jahres‑ und keine Fremdwährungsgebühr), wird ohne jegliche Quelle angegeben.

**Frühere Entscheidung (2026-12-09):** KI-Autopilot

> [korrigiert] Die Aussage, dass eine gute Kreditkarte keine Gebühren verursacht, wird an mehreren Stellen als Tatsache ohne Beleg angeführt. Durch die Kennzeichnung als Modell- oder Beispielwert wird die strikte Beweislast gemäß den Regeln abgemildert. [KI-Autopilot (gemini); Text minimal korrigiert]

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

## `2026-09-07-frugalismus-tipps-so-vermeidest-du-teure-alltagsfehler`

- Offene Live-Befunde: **3**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `1e06a96f6f71e104ce0b` | praezision | 2026-12-08 · 4. Entscheidung | 0,4 % in Zeile 32 ohne Kennzeichnung | Während Meal Prep als großer Sparhebel betont wird, zeigt die Marktlage für Nahrungsmittel eine moderate Teuerung von… |
| `81c6a707139046b83ccd` | luecke | 2026-12-09 · 4. Entscheidung | 14,9 % in Zeile 32 ohne Kennzeichnung | Der Ratgeber empfiehlt die Revision von Fixkosten, lässt aber die drastische Preissteigerung bei Energie von +14,9 %… |
| `8cc00288af8a1f2b02d8` | veraltet | 2026-12-09 · 4. Entscheidung | 2,8 % in Zeile 32 ohne Kennzeichnung | Die Budget-Tipps berücksichtigen nicht die aktuelle Inflationsrate von 2,8 % (Stand Oktober 2026), was die Kaufkraft-… |

### `1e06a96f6f71e104ce0b`

**Befund:** Während Meal Prep als großer Sparhebel betont wird, zeigt die Marktlage für Nahrungsmittel eine moderate Teuerung von nur 0,4 %, was die Priorisierung der Sparbemühungen relativiert.

**Frühere Entscheidung (2026-12-08):** KI-Autopilot

> [erledigt] Der Artikel nennt die Lebensmittel‑Teuerung von +0,4 % im Oktober 2026 und beschreibt Meal‑Prep als Möglichkeit, viel zu sparen, wobei er betont, dass die Hauptlast bei Energie‑ und Fixkosten liegt. Damit ist die beanstandete Aussage bereits im Text enthalten und nicht irreführend. [KI-Autopilot (groq); Plausibilität: Stelle nicht mehr wörtlich im Text]

- Heute in Zeile 32: 0,4 % – **ohne** Kennzeichnung

### `81c6a707139046b83ccd`

**Befund:** Der Ratgeber empfiehlt die Revision von Fixkosten, lässt aber die drastische Preissteigerung bei Energie von +14,9 % unerwähnt, die ein wesentlicher Treiber der Haushaltsausgaben ist.

**Frühere Entscheidung (2026-12-09):** KI-Autopilot

> [erledigt] Der heutige Text enthält bereits mehrfach den Hinweis auf die Energiepreissteigerung von +14,9 % sowie die Einordnung als wesentlichen Treiber der Haushaltsausgaben im Vergleich zu Nahrungsmitteln. [KI-Autopilot (gemini); Plausibilität: Stelle nicht mehr wörtlich im Text]

- Heute in Zeile 32: 14,9 % – **ohne** Kennzeichnung

### `8cc00288af8a1f2b02d8`

**Befund:** Die Budget-Tipps berücksichtigen nicht die aktuelle Inflationsrate von 2,8 % (Stand Oktober 2026), was die Kaufkraft-Annahmen im Haushaltsbuch beeinflusst.

**Frühere Entscheidung (2026-12-09):** KI-Autopilot

> [erledigt] Der Artikel enthält bereits einen expliziten Hinweis auf die Inflationsrate von 2,8 % im Oktober 2026 sowie einen eigenen Abschnitt zur Einordnung der Preisentwicklung und deren Einfluss auf die Kaufkraft. [KI-Autopilot (gemini); Plausibilität: Stelle nicht mehr wörtlich im Text]

- Heute in Zeile 32: 2,8 % – **ohne** Kennzeichnung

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
| `009906e47bcc8265b36a` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Angestellte reichen oft drei bis sechs Monatsausgaben als Sicherheit |

### `009906e47bcc8265b36a`

**Befund:** Angestellte reichen oft drei bis sechs Monatsausgaben als Sicherheit

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-09-11-5-einfache-frugalismus-tricks-fuer-den-alltag`

- Offene Live-Befunde: **3**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `5a1bf10697f58e5fe14a` | luecke | 2026-12-08 · 4. Entscheidung | 14,9 % in Zeile 36 gekennzeichnet | Der Ratgeber nennt Sparbeispiele für Heizkosten, lässt aber die aktuelle Preissteigerung bei Energie von +14,9 % (Sta… |
| `e48f9237cff6397c49a6` | praezision | 2026-12-08 · 4. Entscheidung | 200 € in Zeile 7 gekennzeichnet · 2,8 % in Zeile 9 gekennzeichnet | Die in Aussicht gestellten Ersparnisse von bis zu 200 € werden nicht ins Verhältnis zur aktuellen Inflationsrate von… |
| `f6de6b078d49f9d42e0e` | praezision | 2026-12-09 · 4. Entscheidung | 0,4 % in Zeile 38 gekennzeichnet | Beim Fokus auf Lebensmittelplanung fehlt der Hinweis auf die vergleichsweise moderate Preissteigerung von +0,4 % bei… |

### `5a1bf10697f58e5fe14a`

**Befund:** Der Ratgeber nennt Sparbeispiele für Heizkosten, lässt aber die aktuelle Preissteigerung bei Energie von +14,9 % (Stand Oktober 2026) unerwähnt, die den finanziellen Druck auf Haushalte massiv erhöht.

**Frühere Entscheidung (2026-12-08):** KI-Autopilot

> [erledigt] Im Artikel wird die aktuelle Energiepreissteigerung von +14,9 % für Oktober 2026 ausdrücklich genannt (Absatz „Warum der Hebel 2026 größer ist“). Damit ist die beanstandete Lücke nicht vorhanden. [KI-Autopilot (groq); Plausibilität: Stelle nicht mehr wörtlich im Text]

- Heute in Zeile 36: 14,9 % – gekennzeichnet („modellwert“)

### `e48f9237cff6397c49a6`

**Befund:** Die in Aussicht gestellten Ersparnisse von bis zu 200 € werden nicht ins Verhältnis zur aktuellen Inflationsrate von +2,8 % gesetzt, welche die reale Kaufkraft des gesparten Geldes mindert.

**Frühere Entscheidung (2026-12-08):** KI-Autopilot

> [erledigt] Im Artikel wird die Inflationsrate von +2,8 % genannt und es wird erklärt, dass 200 € in einem Jahr etwa 5,60 € an Kaufkraft verlieren; damit wird die Ersparnis ausdrücklich ins Verhältnis zur Inflation gesetzt. [KI-Autopilot (groq); Plausibilität: Stelle nicht mehr wörtlich im Text]

- Heute in Zeile 7: 200 € – gekennzeichnet („modellwert“)
- Heute in Zeile 9: 2,8 % – gekennzeichnet („modellrechnung“)

### `f6de6b078d49f9d42e0e`

**Befund:** Beim Fokus auf Lebensmittelplanung fehlt der Hinweis auf die vergleichsweise moderate Preissteigerung von +0,4 % bei Nahrungsmitteln, was diesen Hebel gegenüber den stark steigenden Energiekosten relativiert.

**Frühere Entscheidung (2026-12-09):** KI-Autopilot

> [erledigt] Der Artikel enthält bereits im Abschnitt 'Trick 4' den expliziten Hinweis auf die moderate Preissteigerung von +0,4 % bei Nahrungsmitteln im Vergleich zu +14,9 % bei Energie und ordnet die Hebelwirkung entsprechend ein. [KI-Autopilot (gemini); Plausibilität: Stelle nicht mehr wörtlich im Text]

- Heute in Zeile 38: 0,4 % – gekennzeichnet („beispielwert“)

## `2026-09-11-50-30-20-regel-beherrsche-dein-budget-im-jahr-2026`

- Offene Live-Befunde: **2**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `6cb2229c5eb83b02da23` | veraltet | 2026-12-08 · 5. Entscheidung | 140 € in Zeile 104 gekennzeichnet · 14,9 % in Zeile 96 gekennzeichnet | Die Kalkulation der Fixkosten (Energie 140 €) und die Empfehlung zur Senkung der Kosten ignorieren den aktuellen Mark… |
| `f00055a1cb65ee22165f` | luecke | 2026-12-08 · 5. Entscheidung | 2,8 % in Zeile 82 ohne Kennzeichnung · 0,4 % in Zeile 98 ohne Kennzeichnung | Der Ratgeber verspricht eine 'planbare' Budgetierung, lässt aber die aktuelle Inflationsrate von 2,8 % unerwähnt, die… |

### `6cb2229c5eb83b02da23`

**Befund:** Die Kalkulation der Fixkosten (Energie 140 €) und die Empfehlung zur Senkung der Kosten ignorieren den aktuellen Markttrend massiv steigender Energiepreise (+14,9 %), was die 50-Prozent-Quote für notwendige Ausgaben gefährdet.

**Frühere Entscheidung (2026-12-08):** KI-Autopilot

> [erledigt] Im Artikel wird die 140 €‑Angabe für Strom und Gas ausdrücklich als Modellwert gekennzeichnet und es wird zudem auf den aktuellen Energiepreis‑Anstieg von +14,9 % hingewiesen. Damit wird die Kritik, die Kalkulation ignoriere den Markttrend, nicht als Tatsache im Text dargestellt. [KI-Autopilot (groq); Plausibilität: Stelle nicht mehr wörtlich im Text]

- Heute in Zeile 104: 140 € – gekennzeichnet („modellrechnung“)
- Heute in Zeile 96: 14,9 % – gekennzeichnet („modellwert“)

### `f00055a1cb65ee22165f`

**Befund:** Der Ratgeber verspricht eine 'planbare' Budgetierung, lässt aber die aktuelle Inflationsrate von 2,8 % unerwähnt, die insbesondere den Block der notwendigen Ausgaben (Nahrungsmittel +0,4 %) dynamisch belastet.

**Frühere Entscheidung (2026-12-08):** KI-Autopilot

> [erledigt] Der Befund schlägt eine Ergänzung bezüglich der Inflation vor, was gemäß Regel 1c als bloßer Ergänzungsvorschlag gilt, da die Beschreibung der Budgetregel dadurch nicht falsch wird. Zudem sind die Werte im Text ausdrücklich als Rechenbeispiel deklariert. [KI-Autopilot (gemini); Plausibilität: Stelle nicht mehr wörtlich im Text]

- Heute in Zeile 82: 2,8 % – **ohne** Kennzeichnung
- Heute in Zeile 98: 0,4 % – **ohne** Kennzeichnung

## `2026-09-11-standby-kosten-reduzieren-so-entlarvst-du-stromfresser`

- Offene Live-Befunde: **3**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `7a87eaaa2b863ba8cc46` | luecke | 2026-12-08 · 2. Entscheidung | kein Wert genannt (Aussage/Präzision) | Ein relevanter regulatorischer Rahmen (z. B. Vorgaben der Bundesnetzagentur oder BDEW) wird nicht genannt, obwohl die… |
| `9d67a5e6bd11212c7c1e` | praezision | 2026-11-11 · 1. Entscheidung | kein Wert genannt (Aussage/Präzision) | Die Aussage, dass bestimmte Gerätegruppen (TV‑Ecke, Homeoffice, alte Audio‑Technik) zuerst zu senken „lohnt“, wird oh… |
| `a7f69a854430d62a4a3e` | luecke | 2026-11-11 · 1. Entscheidung | kein Wert genannt (Aussage/Präzision) | Die Empfehlung, dass ein günstigerer Arbeitspreis der zweite wichtigste Hebel sei, fehlt jede Quelle oder regulatoris… |

### `7a87eaaa2b863ba8cc46`

**Befund:** Ein relevanter regulatorischer Rahmen (z. B. Vorgaben der Bundesnetzagentur oder BDEW) wird nicht genannt, obwohl die Fundstelle darauf hinweist, dass solche Vorgaben existieren.

**Frühere Entscheidung (2026-12-08):** KI-Autopilot

> [erledigt] Im Artikel wird kein Hinweis auf Vorgaben der Bundesnetzagentur oder ähnlicher regulatorischer Rahmen gegeben; die Beanstandung bezieht sich nur auf das Fehlen einer solchen Angabe, nicht auf eine falsche Aussage im Text. Daher ist das Urteil erledigt. [KI-Autopilot (groq); Plausibilität: Stelle nicht mehr wörtlich im Text]

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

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

- Offene Live-Befunde: **3**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `3eab428a91b1b16b7df8` | luecke | **neu** | nicht mehr im Text: 2,8 % | Die aktuelle Inflationsrate von +2,8 % wird nicht genannt, obwohl sie für die empfohlene regelmäßige Prüfung der Puff… |
| `7da9383cbc6a45e1a3ac` | praezision | **neu** | nicht mehr im Text: 0,4 % · 320 € in Zeile 80 ohne Kennzeichnung | Der Modellwert für Lebensmittel (320 €) wird nicht mit der aktuellen Preissteigerung von +0,4 % abgeglichen, um die V… |
| `da7852bcca291061c39b` | praezision | **neu** | nicht mehr im Text: 12,7 % | Die Modellrechnung für Fixkosten berücksichtigt nicht die spezifische Teuerung bei Energie (+12,7 %), was bei der Kal… |

### `3eab428a91b1b16b7df8`

**Befund:** Die aktuelle Inflationsrate von +2,8 % wird nicht genannt, obwohl sie für die empfohlene regelmäßige Prüfung der Pufferhöhe die zentrale Rechengröße darstellt.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Im heutigen Text nicht mehr vorhanden: 2,8 %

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

## `2026-09-21-grundversorgung-strom-und-gas-was-sie-leistet`

- Offene Live-Befunde: **2**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `68afba3e6a16a364ce45` | praezision | 2026-12-08 · 1. Entscheidung | kein Wert genannt (Aussage/Präzision) | Die Kündigungsfrist in der Grundversorgung ist gesetzlich exakt auf zwei Wochen festgelegt, was für den Leser eine wi… |
| `dc5ff05c5dda79d01373` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Es fehlt der Hinweis auf die gesetzliche Befristung der Ersatzversorgung auf maximal drei Monate, nach denen sie auto… |

### `68afba3e6a16a364ce45`

**Befund:** Die Kündigungsfrist in der Grundversorgung ist gesetzlich exakt auf zwei Wochen festgelegt, was für den Leser eine wichtigere Information ist als die vage Bezeichnung 'kurze Fristen'.

**Frühere Entscheidung (2026-12-08):** KI-Autopilot

> [erledigt] Im heutigen Artikel wird die Kündigungsfrist nicht mehr allgemein als „kurze Fristen“ beschrieben, sondern konkret mit einer Frist von zwei Wochen angegeben. Die beanstandete Formulierung fehlt vollständig, daher ist keine Korrektur nötig. [KI-Autopilot (groq); Plausibilität: Stelle nicht mehr wörtlich im Text]

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `dc5ff05c5dda79d01373`

**Befund:** Es fehlt der Hinweis auf die gesetzliche Befristung der Ersatzversorgung auf maximal drei Monate, nach denen sie automatisch endet.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-09-28-zaehlerstand-ablesen-und-melden-schaetzwerte-vermeiden`

- Offene Live-Befunde: **2**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `06bc5a6bc11098317697` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Keine Quelle für Umrechnungsfaktor von Kubikmetern in Kilowattstunden angegeben. |
| `471944cae24a034c7c00` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Keine Quelle für Aufbewahrungsfrist von drei Jahren angegeben. |

### `06bc5a6bc11098317697`

**Befund:** Keine Quelle für Umrechnungsfaktor von Kubikmetern in Kilowattstunden angegeben.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `471944cae24a034c7c00`

**Befund:** Keine Quelle für Aufbewahrungsfrist von drei Jahren angegeben.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-09-30-last-minute-urlaub-so-schnappst-du-dir-das-sommer-schnaepp`

- Offene Live-Befunde: **4**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `33278b9e7942ebfdbbac` | luecke | 2026-12-08 · 2. Entscheidung | 14 Tage in Zeile 15 gekennzeichnet | Definition des Begriffs „Last Minute“ (maximal 14 Tage zwischen Buchung und Abreise) wird mit dem Deutschen Reiseverb… |
| `74ebb28f8045ce060b8e` | luecke | **neu** | 50 % in Zeile 11 ohne Kennzeichnung | Keine Quelle für die Angabe, dass Nachlässe von bis zu 50 % nur Einzelfälle sind. |
| `b214cb80ab95948456fe` | luecke | 2026-12-08 · 1. Entscheidung | 14 Tage in Zeile 15 gekennzeichnet | Keine Quelle für die Definition von „Last Minute“ als maximal 14 Tage zwischen Buchung und Abreise. |
| `f7b1c869dd8e442eaf16` | praezision | 2026-12-08 · 2. Entscheidung | kein Wert genannt (Aussage/Präzision) | Aussage, dass der „beste Zeitpunkt zum Buchen“ ein Modellwert sei, bleibt vage und ohne messbare Daten oder Studien u… |

### `33278b9e7942ebfdbbac`

**Befund:** Definition des Begriffs „Last Minute“ (maximal 14 Tage zwischen Buchung und Abreise) wird mit dem Deutschen Reiseverband angegeben, jedoch fehlt ein Nachweis.

**Frühere Entscheidung (2026-12-08):** KI-Autopilot

> [erledigt] Im Artikel wird die Angabe von maximal 14 Tagen zwischen Buchung und Abreise ausdrücklich als Modellwert gekennzeichnet („das ist ein Modellwert“). Damit wird die Definition nicht als gesicherte Marktinformation präsentiert, sondern als Beispiel, sodass der fehlende Nachweis nicht als Fehler gilt. [KI-Autopilot (groq); Plausibilität: Stelle nicht mehr wörtlich im Text]

- Heute in Zeile 15: 14 Tage – gekennzeichnet („modellwert“)

### `74ebb28f8045ce060b8e`

**Befund:** Keine Quelle für die Angabe, dass Nachlässe von bis zu 50 % nur Einzelfälle sind.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 11: 50 % – **ohne** Kennzeichnung

### `b214cb80ab95948456fe`

**Befund:** Keine Quelle für die Definition von „Last Minute“ als maximal 14 Tage zwischen Buchung und Abreise.

**Frühere Entscheidung (2026-12-08):** KI-Autopilot

> [erledigt] Im Artikel wird die Definition von „Last Minute“ mit dem Hinweis auf den Deutschen Reiseverband und das ZDF angegeben und ausdrücklich als Modellwert gekennzeichnet. Damit ist die Aussage nicht als unbelegte Marktfaktendarstellung zu werten, sondern als beispielhafte Angabe mit Quelle. Der Befund ist daher nicht zutreffend. [KI-Autopilot (groq); Plausibilität: Zahl im Absatz als Modell-/Beispielwert gekennzeichnet]

- Heute in Zeile 15: 14 Tage – gekennzeichnet („modellwert“)

### `f7b1c869dd8e442eaf16`

**Befund:** Aussage, dass der „beste Zeitpunkt zum Buchen“ ein Modellwert sei, bleibt vage und ohne messbare Daten oder Studien untermauert.

**Frühere Entscheidung (2026-12-08):** KI-Autopilot

> [erledigt] Im Text wird der beste Zeitpunkt zum Buchen ausdrücklich als Modellwert bzw. Beispielwert gekennzeichnet (z. B. „zwei Wochen vor Abreise; das ist ein Modellwert“). Damit ist die Aussage nicht als gesicherte Markt‑Fakt‑Behauptung dargestellt, sondern als Modellwert, sodass der Befund keine Korrektur erfordert. [KI-Autopilot (groq); Plausibilität: Stelle nicht mehr wörtlich im Text]

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-10-02-gasabschlag-berechnen-so-planst-du-die-heizsaison-richtig`

- Offene Live-Befunde: **3**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `2d01dc2629ad9c81f569` | luecke | 2026-11-23 · 2. Entscheidung | kein Wert genannt (Aussage/Präzision) | Die Aussage, dass die Grundversorgung fast immer der teuerste Tarif ist, wird nicht durch eine Quelle belegt. |
| `2eaf11bd229f7172ddeb` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Behauptung, dass Grundversorgung häufig teurer ist, wird nicht durch die angegebenen Quellen gestützt. |
| `3fd64026f55df4965cc9` | luecke | 2026-11-23 · 2. Entscheidung | 6 % in Zeile 10 ohne Kennzeichnung | Die Angabe, dass ein Grad weniger Raumtemperatur rund 6 % Heizenergie einspart, fehlt eine Quellenangabe. |

### `2d01dc2629ad9c81f569`

**Befund:** Die Aussage, dass die Grundversorgung fast immer der teuerste Tarif ist, wird nicht durch eine Quelle belegt.

**Frühere Entscheidung (2026-11-23):** Frank Hartung (Betreiber-Freigabe über Arena-Session, 23.11.2026)

> Folgeentscheidung nach Behebung der geklebten FAQ-Überschrift (#1263, Zeile 191); fachliche Prüfung vom 04.11.2026 am heutigen Volltext unverändert bestätigt.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `2eaf11bd229f7172ddeb`

**Befund:** Behauptung, dass Grundversorgung häufig teurer ist, wird nicht durch die angegebenen Quellen gestützt.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `3fd64026f55df4965cc9`

**Befund:** Die Angabe, dass ein Grad weniger Raumtemperatur rund 6 % Heizenergie einspart, fehlt eine Quellenangabe.

**Frühere Entscheidung (2026-11-23):** Frank Hartung (Betreiber-Freigabe über Arena-Session, 23.11.2026)

> Folgeentscheidung nach Behebung der geklebten FAQ-Überschrift (#1263, Zeile 191); fachliche Prüfung vom 04.11.2026 am heutigen Volltext unverändert bestätigt.

- Heute in Zeile 10: 6 % – **ohne** Kennzeichnung

## `2026-10-02-preiswert-surfen-so-findest-du-den-optimalen-dsl-anschluss`

- Offene Live-Befunde: **2**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `6b5921bdc76490587167` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Seit 2026 nutzen die großen Anbieter die Technik mit dem Namen Vectoring; das ist ein Modellwert. Sie senkt das Rausc… |
| `a4ff01e649b789f19e6a` | luecke | **neu** | 40 € in Zeile 71 gekennzeichnet | Für 50 Mbps zahlst du heute meist ca. 20–40 € im Monat; das ist ein Beispielwert. |

### `6b5921bdc76490587167`

**Befund:** Seit 2026 nutzen die großen Anbieter die Technik mit dem Namen Vectoring; das ist ein Modellwert. Sie senkt das Rauschen auf der Leitung. In der Stadt sind damit bis zu 250 Mbps stabil drin.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `a4ff01e649b789f19e6a`

**Befund:** Für 50 Mbps zahlst du heute meist ca. 20–40 € im Monat; das ist ein Beispielwert.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 71: 40 € – gekennzeichnet („beispielwert“)

## `2026-10-02-weihnachten-budget-planen-ohne-schulden-durch-die-feiertage`

- Offene Live-Befunde: **6**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `0d3a66e46cf1582223b3` | luecke | 2026-12-08 · 2. Entscheidung | kein Wert genannt (Aussage/Präzision) | Keine Quelle für die „Drittel‑Regel“ (Fest, Tagesgeld, Schulden) |
| `1b5e7d775f46dd8c289b` | luecke | 2026-12-08 · 1. Entscheidung | kein Wert genannt (Aussage/Präzision) | Keine Quelle für die Angabe, dass eine vierköpfige Familie mehrere hundert Euro ausgibt |
| `58f03a64adaaf8125959` | praezision | 2026-12-08 · 4. Entscheidung | 0,4 % in Zeile 64 gekennzeichnet | Während der Artikel vor hohen Kosten für Festmenüs warnt, liegt die Preissteigerung bei Nahrungsmitteln laut Destatis… |
| `762d9fca4959597198f7` | praezision | 2026-12-08 · 1. Entscheidung | kein Wert genannt (Aussage/Präzision) | Unpräzise Preisbehauptung zu Einkauf im November vs. 22. Dezember ohne Datenbasis |
| `a7f5f01ef15a38839a0d` | praezision | 2026-12-08 · 4. Entscheidung | 10 % in Zeile 31 ohne Kennzeichnung · 14,9 % in Zeile 64 gekennzeichnet | Die Pauschale für 'Anreise und Mobilität' (10 % des Budgets) berücksichtigt nicht die überdurchschnittliche Preisstei… |
| `bcc2bdf06220d5097133` | luecke | 2026-12-08 · 4. Entscheidung | 600 € in Zeile 64 gekennzeichnet · 2,8 % in Zeile 64 gekennzeichnet | Die Modellrechnung für das Weihnachtsbudget (600 €) lässt die aktuelle Teuerungsrate unberücksichtigt. Laut Statistis… |

### `0d3a66e46cf1582223b3`

**Befund:** Keine Quelle für die „Drittel‑Regel“ (Fest, Tagesgeld, Schulden)

**Frühere Entscheidung (2026-12-08):** KI-Autopilot

> [erledigt] Fortgeltung: Seit der Entscheidung vom 2026-12-07 (KI-Autopilot) wurde der Text nur typografisch oder betrieblich geändert (Groß-/Kleinschreibung, Leerzeichen, Links, Betriebsflächen); der Wortlaut der Aussagen ist identisch. Die Entscheidung gilt fort. Deterministisch geprüft vom KI-Autopiloten.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `1b5e7d775f46dd8c289b`

**Befund:** Keine Quelle für die Angabe, dass eine vierköpfige Familie mehrere hundert Euro ausgibt

**Frühere Entscheidung (2026-12-08):** KI-Autopilot

> [korrigiert] Die Angabe zu den Kosten einer vierköpfigen Familie wird im Text als allgemeine Tatsache dargestellt. Sie muss als Rechenbeispiel gekennzeichnet werden, um die fehlende Quelle zu heilen. [KI-Autopilot (gemini); Text minimal korrigiert]

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `58f03a64adaaf8125959`

**Befund:** Während der Artikel vor hohen Kosten für Festmenüs warnt, liegt die Preissteigerung bei Nahrungsmitteln laut Destatis im Oktober 2026 bei lediglich +0,4 % und damit deutlich unter der allgemeinen Inflation.

**Frühere Entscheidung (2026-12-08):** KI-Autopilot

> [erledigt] Fortgeltung: Seit der Entscheidung vom 2026-12-07 (KI-Autopilot) wurde der Text nur typografisch oder betrieblich geändert (Groß-/Kleinschreibung, Leerzeichen, Links, Betriebsflächen); der Wortlaut der Aussagen ist identisch. Die Entscheidung gilt fort. Deterministisch geprüft vom KI-Autopiloten.

- Heute in Zeile 64: 0,4 % – gekennzeichnet („modellrechnung“)

### `762d9fca4959597198f7`

**Befund:** Unpräzise Preisbehauptung zu Einkauf im November vs. 22. Dezember ohne Datenbasis

**Frühere Entscheidung (2026-12-08):** KI-Autopilot

> [korrigiert] Die pauschale Behauptung über Preisunterschiede zwischen November und dem 22. Dezember steht weiterhin als Tatsache im Text. Sie wird gemäß den Regeln als Modellannahme gekennzeichnet. [KI-Autopilot (gemini); Text minimal korrigiert]

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `a7f5f01ef15a38839a0d`

**Befund:** Die Pauschale für 'Anreise und Mobilität' (10 % des Budgets) berücksichtigt nicht die überdurchschnittliche Preissteigerung bei Energie von +14,9 %, die Fahrtkosten im Vergleich zum Vorjahr massiv verteuern kann.

**Frühere Entscheidung (2026-12-08):** KI-Autopilot

> [erledigt] Fortgeltung: Seit der Entscheidung vom 2026-12-07 (KI-Autopilot) wurde der Text nur typografisch oder betrieblich geändert (Groß-/Kleinschreibung, Leerzeichen, Links, Betriebsflächen); der Wortlaut der Aussagen ist identisch. Die Entscheidung gilt fort. Deterministisch geprüft vom KI-Autopiloten.

- Heute in Zeile 31: 10 % – **ohne** Kennzeichnung
- Heute in Zeile 64: 14,9 % – gekennzeichnet („modellrechnung“)

### `bcc2bdf06220d5097133`

**Befund:** Die Modellrechnung für das Weihnachtsbudget (600 €) lässt die aktuelle Teuerungsrate unberücksichtigt. Laut Statistischen Bundesamt liegt die Inflationsrate im Oktober 2026 bei +2,8 %, was als Referenzwert für die Budgetplanung zum Vorjahr fehlt.

**Frühere Entscheidung (2026-12-08):** KI-Autopilot

> [erledigt] Fortgeltung: Seit der Entscheidung vom 2026-12-07 (KI-Autopilot) wurde der Text nur typografisch oder betrieblich geändert (Groß-/Kleinschreibung, Leerzeichen, Links, Betriebsflächen); der Wortlaut der Aussagen ist identisch. Die Entscheidung gilt fort. Deterministisch geprüft vom KI-Autopiloten.

- Heute in Zeile 64: 600 € – gekennzeichnet („modellrechnung“)
- Heute in Zeile 64: 2,8 % – gekennzeichnet („modellrechnung“)

## `2026-10-05-erster-eigener-haushalt-fixkosten-richtig-ordnen`

- Offene Live-Befunde: **3**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `42ccdfc1be1b43090a40` | luecke | **neu** | 24 Monate in Zeile 63 ohne Kennzeichnung | Ein niedriger Startpreis mit teurem Gerät und hoher Folgegebühr ist über 24 Monate nicht günstiger als ein höherer Pr… |
| `a67440a0785b3016ff83` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Ein Wechsel ist heute meist in wenigen Wochen erledigt. |
| `c92de62eaad3f27928c1` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Der Gesetzgeber begrenzt die erste Bindung auf höchstens zwei Jahre. Danach kannst du mit einem Monat Vorlauf ausstei… |

### `42ccdfc1be1b43090a40`

**Befund:** Ein niedriger Startpreis mit teurem Gerät und hoher Folgegebühr ist über 24 Monate nicht günstiger als ein höherer Preis ohne Zusatzkosten; das ist ein Modellwert.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 63: 24 Monate – **ohne** Kennzeichnung

### `a67440a0785b3016ff83`

**Befund:** Ein Wechsel ist heute meist in wenigen Wochen erledigt.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `c92de62eaad3f27928c1`

**Befund:** Der Gesetzgeber begrenzt die erste Bindung auf höchstens zwei Jahre. Danach kannst du mit einem Monat Vorlauf aussteigen.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-10-07-7-gewohnheiten-fuer-finanzielle-freiheit`

- Offene Live-Befunde: **3**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `25d6b9a720f981e8e9df` | praezision | **neu** | nicht mehr im Text: 0,4 % | Bei der Bewertung flexibler Kosten sollte die moderate Preisentwicklung bei Nahrungsmitteln (+0,4 %) den stark steige… |
| `3693b612533c24dcd1ea` | luecke | **neu** | nicht mehr im Text: 12,2 % | Der Ratgeber empfiehlt die Prüfung von Stromverträgen, vernachlässigt aber den massiven Preistrend bei Energie von +1… |
| `c877eeff8842942c0071` | praezision | **neu** | 2,8 % in Zeile 120 ohne Kennzeichnung | Die allgemeine Budget-Transparenz ist ohne Einbezug der Inflationsrate von 2,8 % unvollständig, da Preissteigerungen… |

### `25d6b9a720f981e8e9df`

**Befund:** Bei der Bewertung flexibler Kosten sollte die moderate Preisentwicklung bei Nahrungsmitteln (+0,4 %) den stark steigenden Energiekosten gegenübergestellt werden, um Sparpotenziale zu priorisieren.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Im heutigen Text nicht mehr vorhanden: 0,4 %

### `3693b612533c24dcd1ea`

**Befund:** Der Ratgeber empfiehlt die Prüfung von Stromverträgen, vernachlässigt aber den massiven Preistrend bei Energie von +12,2 %, der die Kalkulation der Fixkosten aktuell dominiert.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Im heutigen Text nicht mehr vorhanden: 12,2 %

### `c877eeff8842942c0071`

**Befund:** Die allgemeine Budget-Transparenz ist ohne Einbezug der Inflationsrate von 2,8 % unvollständig, da Preissteigerungen die Planungssicherheit der 'festen Kosten' kontinuierlich untergraben.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 120: 2,8 % – **ohne** Kennzeichnung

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

- Offene Live-Befunde: **2**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `26b1c694d76bcc7af50f` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Der Ratgeber versäumt es, den für den Verbraucherschutz zentralen Regulierungsrahmen der 'Unternehmenspflichten' zu n… |
| `9593e535bce55f4283e6` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Die Empfehlung zum Preisvergleich lässt den aktuellen Marktdruck (sinkende Umsätze bei O2) außer Acht, der für die Ve… |

### `26b1c694d76bcc7af50f`

**Befund:** Der Ratgeber versäumt es, den für den Verbraucherschutz zentralen Regulierungsrahmen der 'Unternehmenspflichten' zu nennen, den die Bundesnetzagentur explizit als Fachthema führt.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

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

## `2026-10-07-wie-smart-home-geraete-deine-stromrechnung-wirklich-druecken`

- Offene Live-Befunde: **1**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `a10511ed618384aa7b88` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Der Artikel nennt keine regulatorischen Vorgaben oder Zertifizierungen (z. B. CE‑Kennzeichnung, Sicherheitsanforderun… |

### `a10511ed618384aa7b88`

**Befund:** Der Artikel nennt keine regulatorischen Vorgaben oder Zertifizierungen (z. B. CE‑Kennzeichnung, Sicherheitsanforderungen) für Smart‑Home‑Geräte, obwohl solche Vorgaben von der Bundesnetzagentur beschrieben werden.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-10-09-balkonkraftwerk-foerderung-so-holst-du-dir-geld-zurueck`

- Offene Live-Befunde: **1**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `a74029dd4e284794d697` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Eine separate Meldung beim Netzbetreiber ist im Standardfall nicht mehr nötig. |

### `a74029dd4e284794d697`

**Befund:** Eine separate Meldung beim Netzbetreiber ist im Standardfall nicht mehr nötig.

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

- Offene Live-Befunde: **2**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `7c2624072c861d136c96` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Die pauschale Behauptung zu Preisunterschieden zwischen Standardtarifen und Angeboten ist ein Marktdatum ohne Beleg o… |
| `d9d3004fbc05895c3f79` | praezision | **neu** | nicht mehr im Text: 12,7 % | Die Aussage zum steigenden Strompreis ist unpräzise; die Quelle belegt einen konkreten Anstieg der Energiepreise um +… |

### `7c2624072c861d136c96`

**Befund:** Die pauschale Behauptung zu Preisunterschieden zwischen Standardtarifen und Angeboten ist ein Marktdatum ohne Beleg oder eigene Messung (Regel 9a/9e).

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `d9d3004fbc05895c3f79`

**Befund:** Die Aussage zum steigenden Strompreis ist unpräzise; die Quelle belegt einen konkreten Anstieg der Energiepreise um +12,7 %.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Im heutigen Text nicht mehr vorhanden: 12,7 %

## `2026-10-12-energieausweis-was-das-dokument-fuer-deine-fixkosten`

- Offene Live-Befunde: **6**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `0bc3c32748dd7fd7b2be` | luecke | **neu** | nicht mehr im Text: 49 % | Für die behauptete volle Kontrolle fehlt der Hinweis auf den Unterschied zwischen Grundversorgung und Sonderverträgen… |
| `188eeb2e94dcb37798ce` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Das Versprechen stabiler Fixkosten durch die Energieklasse ignoriert das Marktrisiko plötzlicher Lieferstopps trotz l… |
| `1dc0f20f9ab3a6b783bc` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Behauptung, dass ein fehlender Ausweis zu empfindlichen Bußgeldern führt, fehlt eine belegbare Quelle. |
| `7b94ca07b36c0b7cb1cc` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Aussage, dass Baudenkmäler von der Ausweispflicht befreit sind, wird nicht durch die angegebene Quelle gestützt. |
| `d80fab5e57c1d253cfec` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Die Modellrechnung suggeriert kalkulierbare Kosten, lässt aber das Risiko unzulässiger Preiserhöhungen durch Anbieter… |
| `ee321fa37210590f7e9b` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Keine Quelle für die Angabe, dass ein Energieausweis ein volles Jahrzehnt gültig ist, sofern keine größeren Umbauten… |

### `0bc3c32748dd7fd7b2be`

**Befund:** Für die behauptete volle Kontrolle fehlt der Hinweis auf den Unterschied zwischen Grundversorgung und Sonderverträgen, den 49 % der Haushalte nicht kennen.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Im heutigen Text nicht mehr vorhanden: 49 %

### `188eeb2e94dcb37798ce`

**Befund:** Das Versprechen stabiler Fixkosten durch die Energieklasse ignoriert das Marktrisiko plötzlicher Lieferstopps trotz langfristiger Preisgarantien.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `1dc0f20f9ab3a6b783bc`

**Befund:** Behauptung, dass ein fehlender Ausweis zu empfindlichen Bußgeldern führt, fehlt eine belegbare Quelle.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `7b94ca07b36c0b7cb1cc`

**Befund:** Aussage, dass Baudenkmäler von der Ausweispflicht befreit sind, wird nicht durch die angegebene Quelle gestützt.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `d80fab5e57c1d253cfec`

**Befund:** Die Modellrechnung suggeriert kalkulierbare Kosten, lässt aber das Risiko unzulässiger Preiserhöhungen durch Anbieter außer Acht.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `ee321fa37210590f7e9b`

**Befund:** Keine Quelle für die Angabe, dass ein Energieausweis ein volles Jahrzehnt gültig ist, sofern keine größeren Umbauten erfolgen.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-10-12-kleine-energiespar-tricks-die-deine-kosten-sofort-senken`

- Offene Live-Befunde: **6**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `160952f2b75799295e08` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Die wichtige Unterscheidung zwischen teurer Grundversorgung und Sonderverträgen fehlt; fast jeder zweite Haushalt ken… |
| `1f858dcbf40cca0ffc49` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Die Aussage zu dauerhaft stabilen Kosten ignoriert die aktuellen wettbewerblichen und regulatorischen Herausforderung… |
| `372bb51051e8bd7c5f71` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Viele Anbieter belohnen einen niedrigen Verbrauch mit besseren Konditionen |
| `7e6087a4117a857a92c8` | luecke | **neu** | 140 € in Zeile 34 ohne Kennzeichnung | Durch diese zwei Maßnahmen sparst du in dieser Beispielrechnung jährlich rund 140 € |
| `97a5ffcafe13478133a4` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Bei der Analyse der Jahresabrechnung fehlt der Hinweis, dass Preiserhöhungen rechtlich unzulässig sein können und erf… |
| `e28b4ad1f6d608d2ec77` | luecke | **neu** | 100 € in Zeile 34 ohne Kennzeichnung · 140 € in Zeile 34 ohne Kennzeichnung · 8 % in Zeile 34 ohne Kennzeichnung | Strom (LED‑Umrüstung) \| 100 € – 140 € \| etwa 8 % |

### `160952f2b75799295e08`

**Befund:** Die wichtige Unterscheidung zwischen teurer Grundversorgung und Sonderverträgen fehlt; fast jeder zweite Haushalt kennt diesen preisentscheidenden Unterschied nicht.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `1f858dcbf40cca0ffc49`

**Befund:** Die Aussage zu dauerhaft stabilen Kosten ignoriert die aktuellen wettbewerblichen und regulatorischen Herausforderungen auf den Energiemärkten.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `372bb51051e8bd7c5f71`

**Befund:** Viele Anbieter belohnen einen niedrigen Verbrauch mit besseren Konditionen

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `7e6087a4117a857a92c8`

**Befund:** Durch diese zwei Maßnahmen sparst du in dieser Beispielrechnung jährlich rund 140 €

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 34: 140 € – **ohne** Kennzeichnung

### `97a5ffcafe13478133a4`

**Befund:** Bei der Analyse der Jahresabrechnung fehlt der Hinweis, dass Preiserhöhungen rechtlich unzulässig sein können und erfolgreich beklagt werden (Fall ExtraEnergie).

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `e28b4ad1f6d608d2ec77`

**Befund:** Strom (LED‑Umrüstung) | 100 € – 140 € | etwa 8 %

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 34: 100 € – **ohne** Kennzeichnung
- Heute in Zeile 34: 140 € – **ohne** Kennzeichnung
- Heute in Zeile 34: 8 % – **ohne** Kennzeichnung

## `2026-10-12-waermepumpe-vs-gasheizung-2026-so-entscheidest-du-richtig`

- Offene Live-Befunde: **1**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `5c63bac8285f4680dae4` | luecke | **neu** | 70 % in Zeile 14 gekennzeichnet | Staatliche Zuschüsse senken deinen Eigenanteil in der Beispielrechnung unten um bis zu 70 % |

### `5c63bac8285f4680dae4`

**Befund:** Staatliche Zuschüsse senken deinen Eigenanteil in der Beispielrechnung unten um bis zu 70 %

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 14: 70 % – gekennzeichnet („beispielrechnung“)

## `2026-10-23-stromkosten-senken-clevere-haushaltsgeraete-im-ueberblick`

- Offene Live-Befunde: **1**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `1eae5c7e2bbd95a3362c` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Tabelle mit konkreten kWh‑Werten und Euro‑Ersparnissen für neue vs. alte Geräte. |

### `1eae5c7e2bbd95a3362c`

**Befund:** Tabelle mit konkreten kWh‑Werten und Euro‑Ersparnissen für neue vs. alte Geräte.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-10-24-bankgebuehren-senken-7-schritte-zum-guenstigeren-konto`

- Offene Live-Befunde: **4**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `04ae33652c1c5eb4e2b8` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Ein kurzer Check spart dir oft mehrere hundert Euro im Jahr. |
| `5223a3c7287ff81939cd` | luecke | **neu** | 5 % in Zeile 57 ohne Kennzeichnung · 80 % in Zeile 79 ohne Kennzeichnung | Faustregel: ... mehr als 5 % deines Nettoeinkommens ... Meist sinken diese Kosten um über 80 % |
| `9800545ae945ec280b34` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Ein Wechsel ist für dich in der Regel komplett kostenlos als Beispielwert. |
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

### `9800545ae945ec280b34`

**Befund:** Ein Wechsel ist für dich in der Regel komplett kostenlos als Beispielwert.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `bc0e4f2eb357a682c674`

**Befund:** Bei einem normalen Einkommen sollten die Gebühren fast Null sein.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-10-24-energieeffizienz-im-haushalt-5-schnelle-spartricks`

- Offene Live-Befunde: **2**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `0d1977a0b6a7b59136f2` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Die Bezeichnung als 'beste Tarife' ist ein Superlativ ohne messbare Daten oder eigene Vergleichsmetrik. |
| `d7c301604b02d49e8d65` | luecke | **neu** | 30 % in Zeile 7 gekennzeichnet | Der behauptete Budgetanteil von 30 % für Energie ist ein spezifischer Marktwert, der in der angegebenen Quelle nicht… |

### `0d1977a0b6a7b59136f2`

**Befund:** Die Bezeichnung als 'beste Tarife' ist ein Superlativ ohne messbare Daten oder eigene Vergleichsmetrik.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `d7c301604b02d49e8d65`

**Befund:** Der behauptete Budgetanteil von 30 % für Energie ist ein spezifischer Marktwert, der in der angegebenen Quelle nicht vorkommt.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 7: 30 % – gekennzeichnet („beispielwert“)

## `2026-10-24-etf-sparplan-starten-schritt-fuer-schritt-zum-monatlichen`

- Offene Live-Befunde: **3**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `3bfeb0118af92a780a47` | luecke | **neu** | 5 % in Zeile 12 gekennzeichnet · 30.000 € in Zeile 12 gekennzeichnet | Bei 5 % Rendite im Jahr entstehen rund 30.000 € – keine Quelle für die angenommene Rendite angegeben. |
| `ed2161154dcee85da1ee` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Angabe, dass die Einrichtung eines Sparplans meist weniger als 15 Minuten dauert, fehlt belegt. |
| `f593fe21275bd9dcefef` | luecke | **neu** | 1 € in Zeile 13 ohne Kennzeichnung | Behauptung, dass einige Broker bereits ab 1 € monatlich starten, ohne Quelle. |

### `3bfeb0118af92a780a47`

**Befund:** Bei 5 % Rendite im Jahr entstehen rund 30.000 € – keine Quelle für die angenommene Rendite angegeben.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 12: 5 % – gekennzeichnet („beispielwert“)
- Heute in Zeile 12: 30.000 € – gekennzeichnet („beispielwert“)

### `ed2161154dcee85da1ee`

**Befund:** Angabe, dass die Einrichtung eines Sparplans meist weniger als 15 Minuten dauert, fehlt belegt.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `f593fe21275bd9dcefef`

**Befund:** Behauptung, dass einige Broker bereits ab 1 € monatlich starten, ohne Quelle.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 13: 1 € – **ohne** Kennzeichnung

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

- Offene Live-Befunde: **4**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `381dd90113dd1ee72f39` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Das Versprechen, 'alle Gebühren' auf Portalen zu sehen, ist ohne Messgröße unpräzise, da Portale systembedingt nur ei… |
| `4483a81dd1c292034cd0` | praezision | 2026-12-08 · 1. Entscheidung | kein Wert genannt (Aussage/Präzision) | Die Warnung vor einer 'sehr hohen Strafgebühr' am Gate ist ein Superlativ ohne messbare Daten oder konkrete Preisbeis… |
| `6f4b591e9cadb27adf49` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Bei der Erwähnung von Stornierungen durch Airlines fehlt der Hinweis auf den rechtlichen Rahmen (z. B. EU-Fluggastrec… |
| `cf60024b74a5e86b50c0` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Die statistische Aussage zur Preisgünstigkeit von Dienstag und Mittwoch ist eine Marktprognose ohne Beleg in der gena… |

### `381dd90113dd1ee72f39`

**Befund:** Das Versprechen, 'alle Gebühren' auf Portalen zu sehen, ist ohne Messgröße unpräzise, da Portale systembedingt nur eine Marktauswahl zeigen.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `4483a81dd1c292034cd0`

**Befund:** Die Warnung vor einer 'sehr hohen Strafgebühr' am Gate ist ein Superlativ ohne messbare Daten oder konkrete Preisbeispiele.

**Frühere Entscheidung (2026-12-08):** KI-Autopilot

> [korrigiert] Im Artikel steht der Satz "Zu große Taschen am Gate kosten häufig eine sehr hohe Strafgebühr." Dieser Superlativ wird ohne konkrete Zahlen oder Beispiele genannt und kann irreführend sein. Daher muss die Formulierung abgeschwächt oder als Beispiel gekennzeichnet werden. [KI-Autopilot (groq); Text minimal korrigiert]

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `6f4b591e9cadb27adf49`

**Befund:** Bei der Erwähnung von Stornierungen durch Airlines fehlt der Hinweis auf den rechtlichen Rahmen (z. B. EU-Fluggastrechte).

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `cf60024b74a5e86b50c0`

**Befund:** Die statistische Aussage zur Preisgünstigkeit von Dienstag und Mittwoch ist eine Marktprognose ohne Beleg in der genannten Quelle.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-10-28-oekostrom-anbieter-wechseln-sicher-gruen-und-bezahlbar`

- Offene Live-Befunde: **8**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `294a7c7c900cfc2ad45e` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Eine Preisgarantie bietet keine absolute Sicherheit; Anbieter wie 'grüüün' stellten trotz 10-jähriger Garantie die Be… |
| `bd24be597976801c89c2` | luecke | **neu** | nicht mehr im Text: 49 % | Die Unkenntnis über Tarifunterschiede ist ein quantifizierbares Marktrisiko: 49 % der Haushalte kennen den Unterschie… |
| `c08b944bb13dd55b2193` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Erklärung, dass Ökostromtarif den Verbrauch Strom aus grünen Quellen zuordnet, aber nicht exakt liefert, ohne Quellen… |
| `e794266c45e96d579c02` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Die Markttransparenz wird Ende 2026 durch die neue HEDWIG-Festlegung der Bundesnetzagentur zur Veröffentlichung von E… |
| `e8fda8bf680cbcccf982` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Aussage, dass im Jahr 2026 viele Zähler digital sind |
| `eba3aa50dc083b67f7ed` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Garantien schützen nicht faktisch vor Preissprüngen, da Anbieter (z. B. ExtraEnergie) unzulässige Erhöhungen vornahme… |
| `f4d56a75ae2d0043e372` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Preisgarantie‑Definitionen (Voll‑ vs. Nettopreisgarantie) ohne klare Quellenangabe |
| `f51de60f63472dd2c3dc` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Behauptung, dass Neukunden‑Boni meist nur im ersten Jahr gelten und danach die Preise stark steigen |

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

## `2026-11-05-waschmaschine-beladen-weniger-kosten-bei-jedem-waschgang`

- Offene Live-Befunde: **5**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `4284fd2d9c9005e7af8f` | praezision | 2026-11-12 · 3. Entscheidung | kein Wert genannt (Aussage/Präzision) | Behauptung, dass Überladung der Maschine zu schnellerem Verschleiß und teuren Reparaturen führt, wird ohne konkrete D… |
| `84e247f17354e224c973` | praezision | 2026-11-12 · 3. Entscheidung | kein Wert genannt (Aussage/Präzision) | Aussage, dass das richtige Beladen allein die Fixkosten senkt, ohne weitere Maßnahmen, ist ein pauschales Leistungsve… |
| `a2a7dc69f10393af6531` | luecke | 2026-11-12 · 3. Entscheidung | nicht mehr im Text: 0,40 €, 0,005 € · 0,9 kWh in Zeile 31 gekennzeichnet · 0,6 kWh in Zeile 132 ohne Kennzeichnung · 22 € in Zeile 129 ohne Kennzeichnung | Die Modellrechnung (0,9 kWh/50 L bei vollem Waschgang, 0,6 kWh/35 L bei halbem Waschgang, Strompreis 0,40 €/kWh, Wass… |
| `cb794331f1cc0c715a55` | luecke | 2026-11-12 · 3. Entscheidung | 5 € in Zeile 31 gekennzeichnet | Die Aussage, dass bei 4 Waschgängen pro Woche ein durchschnittlicher Haushalt rund 5 € jährlich an Strom‑ und Wasserk… |
| `e6729081522126e972c2` | luecke | 2026-11-12 · 3. Entscheidung | nicht mehr im Text: 15 % · 80 % in Zeile 142 gekennzeichnet | Angabe, dass ein optimal beladener Trommel (ca. 80 % Kapazität) bis zu 15 % weniger Wasser und Energie verbraucht, wi… |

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
- Heute in Zeile 31: 0,9 kWh – gekennzeichnet („modellrechnung“)
- Heute in Zeile 132: 0,6 kWh – **ohne** Kennzeichnung
- Heute in Zeile 129: 22 € – **ohne** Kennzeichnung

### `cb794331f1cc0c715a55`

**Befund:** Die Aussage, dass bei 4 Waschgängen pro Woche ein durchschnittlicher Haushalt rund 5 € jährlich an Strom‑ und Wasserkosten spart, ist nicht mit einer Quelle belegt.

**Frühere Entscheidung (2026-11-12):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 12.11.2026)

> Paket A, entschieden am 12.11.2026: Die alte „rund 5 € im Modelljahr“-Aussage existiert nicht mehr; der Artikel rechnet 100 volle gegen 200 halbe Ladungen und kommt auf 28 bis 42 € pro Jahr – ausgewiesen als Ergebnis der Modellrechnung. Beleg für den Preisanteil ist die BDEW-Strompreisanalyse (Q3 im Artikel).

- Heute in Zeile 31: 5 € – gekennzeichnet („modellrechnung“)

### `e6729081522126e972c2`

**Befund:** Angabe, dass ein optimal beladener Trommel (ca. 80 % Kapazität) bis zu 15 % weniger Wasser und Energie verbraucht, wird nicht durch eine Quelle belegt.

**Frühere Entscheidung (2026-11-12):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 12.11.2026)

> Paket A, entschieden am 12.11.2026: Die „bis zu 15 %“-Angabe ist entfallen. Der Artikel nennt seine Annahmen und sagt in der Kurzantwort ausdrücklich, dass es eine Rechnung mit Quellenwerten und keine Messung im Haushalt ist. Beleg: BDEW-Strompreisanalyse (Q3); Verbrauchswerte sind als Quelle bzw. Szenario benannt.

- Im heutigen Text nicht mehr vorhanden: 15 %
- Heute in Zeile 142: 80 % – gekennzeichnet („modellrechnung“)

## `2026-11-10-fenster-abdichten-so-stoppst-du-zugluft-an-alten-rahmen`

- Offene Live-Befunde: **3**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `2e13614d0439afbe45d7` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Ein Haus braucht immer einen gewissen Luftaustausch; hermetisches Verschließen erhöht Luftfeuchtigkeit |
| `33bbada850220b68555f` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Abdichten reduziert Schall von außen |
| `ad78f8828672acd54a15` | luecke | **neu** | 2 Jahre in Zeile 60 gekennzeichnet | Schaumstoffstreifen halten nur 1‑2 Jahre |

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

- Heute in Zeile 60: 2 Jahre – gekennzeichnet („beispielrechnung“)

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

---

## Schließweg (eine Zeile je Befund)

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1b7c9b9cac0290f71242 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 124ff2c3cd3917c274aa --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 4b611238687bb34809ab --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 7bdec96c0329769bebe6 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 96b77913f7e4f800b6ed --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a56734aa032e0ed9e0c4 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 77520584b5afd8ebd7f7 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a3be3d50280d4fe0a1d8 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d6cc7bae16dead3e610b --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 30caa57be394afb62947 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 32a3ea879f2cf126b3a7 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 58c4402b0ff3bc45d5cc --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 5a33a73fefff74aa0a57 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c583efe1ce02df3ca2d7 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d6ae25dfbe5a1b2f622d --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 15d4cb6e0ced7db9fe34 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d1c2882100e34a8e3f00 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 29eea3c457afaba3d7bd --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 8a0df5531569ec042ec4 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden bda1b543db068b3e00ff --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3a3269aa4a2e95d780ad --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c3ff13d7ca048da95112 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ec052a0155f98740a3b5 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ee3a722844f4b84b84b8 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 991bda7b2298b751f4e6 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ae71596724d7a243217b --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 91894b9b1535765acdca --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden f7b9c93c6a9be1368b06 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d5fb8c9586bba14c7d5c --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden dc6c6317742d5982ffa4 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 8f979be0c97c3b1b430f --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 98d628db587d892c4b1b --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a695026c0271f3b73c46 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ae5c1cc959922995cf1b --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3e0c5fa74179e97866b8 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ae90ebae2842ff9f97f1 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden fcb8168c18bd423c5180 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3ad12cdcf94bd8459bd8 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 278d89267d9122a1e9d8 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 6f15e221c937801bf8c6 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 7efbcd7a4275fe1577bb --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 955e7ce750cd60cbfb4c --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 971a719f94ca492f640e --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden f34a58e7513ee2b08339 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1cc830a25d3ae505dd0e --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 32f827af8f4695488e97 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 642d9c53e557ff642257 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 8230373c2c33722d66d8 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden efee7b0cefffa501cc57 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden dc1e5d50a58f50e0ade1 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden def8ad23c34566c795fe --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 16b3b8584ff802803aa9 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 7ff042b6fe804cdf101b --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden bec83c4b814183fa1086 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden f9aff86b6eba71b153a6 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden fed9215b770ea4879eda --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 20c08cb650ef6e24af64 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 6aafb23c0c6dbb06ce3b --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 24f05ddc03ffdd50118f --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 4816322f061dfdc03bcd --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 7017065ee7c74c7ae452 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1e06a96f6f71e104ce0b --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 81c6a707139046b83ccd --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 8cc00288af8a1f2b02d8 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3a607c5a8d1ea38f6b9c --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 009906e47bcc8265b36a --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 5a1bf10697f58e5fe14a --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e48f9237cff6397c49a6 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden f6de6b078d49f9d42e0e --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 6cb2229c5eb83b02da23 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden f00055a1cb65ee22165f --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 7a87eaaa2b863ba8cc46 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 9d67a5e6bd11212c7c1e --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a7f69a854430d62a4a3e --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3eab428a91b1b16b7df8 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 7da9383cbc6a45e1a3ac --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden da7852bcca291061c39b --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden cbc90c8599328f2fab9b --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 68afba3e6a16a364ce45 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden dc5ff05c5dda79d01373 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 06bc5a6bc11098317697 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 471944cae24a034c7c00 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 33278b9e7942ebfdbbac --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 74ebb28f8045ce060b8e --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden b214cb80ab95948456fe --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden f7b1c869dd8e442eaf16 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 2d01dc2629ad9c81f569 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 2eaf11bd229f7172ddeb --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3fd64026f55df4965cc9 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 6b5921bdc76490587167 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a4ff01e649b789f19e6a --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 0d3a66e46cf1582223b3 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1b5e7d775f46dd8c289b --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 58f03a64adaaf8125959 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 762d9fca4959597198f7 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a7f5f01ef15a38839a0d --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden bcc2bdf06220d5097133 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 42ccdfc1be1b43090a40 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a67440a0785b3016ff83 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c92de62eaad3f27928c1 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 25d6b9a720f981e8e9df --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3693b612533c24dcd1ea --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c877eeff8842942c0071 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 13f8cc92fccd1df81bd0 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a1617bdcc28149802f6d --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 26b1c694d76bcc7af50f --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 9593e535bce55f4283e6 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 5204dfa2373f7ace266c --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d6c7c3fa163d2d132d7f --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a10511ed618384aa7b88 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a74029dd4e284794d697 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 4d0125136c5b940946e4 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 7c2624072c861d136c96 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d9d3004fbc05895c3f79 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 0bc3c32748dd7fd7b2be --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 188eeb2e94dcb37798ce --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1dc0f20f9ab3a6b783bc --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 7b94ca07b36c0b7cb1cc --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d80fab5e57c1d253cfec --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ee321fa37210590f7e9b --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 160952f2b75799295e08 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1f858dcbf40cca0ffc49 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 372bb51051e8bd7c5f71 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 7e6087a4117a857a92c8 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 97a5ffcafe13478133a4 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e28b4ad1f6d608d2ec77 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 5c63bac8285f4680dae4 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1eae5c7e2bbd95a3362c --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 04ae33652c1c5eb4e2b8 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 5223a3c7287ff81939cd --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 9800545ae945ec280b34 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden bc0e4f2eb357a682c674 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 0d1977a0b6a7b59136f2 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d7c301604b02d49e8d65 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3bfeb0118af92a780a47 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ed2161154dcee85da1ee --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden f593fe21275bd9dcefef --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c50fa5aac65321c98175 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden fbf03940d647d0866136 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 381dd90113dd1ee72f39 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 4483a81dd1c292034cd0 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 6f4b591e9cadb27adf49 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden cf60024b74a5e86b50c0 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 294a7c7c900cfc2ad45e --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden bd24be597976801c89c2 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c08b944bb13dd55b2193 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e794266c45e96d579c02 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e8fda8bf680cbcccf982 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden eba3aa50dc083b67f7ed --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden f4d56a75ae2d0043e372 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden f51de60f63472dd2c3dc --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 4284fd2d9c9005e7af8f --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 84e247f17354e224c973 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a2a7dc69f10393af6531 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden cb794331f1cc0c715a55 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e6729081522126e972c2 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 2e13614d0439afbe45d7 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 33bbada850220b68555f --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ad78f8828672acd54a15 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 132f115281c0b3eeec27 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3089c1619ee4735513b4 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden bbe384d44dcda4d6e7ee --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_akte.py --schreiben
python3 scripts/release_scorecard.py --live --streng
```

_Jede Entscheidung ist fassungsgebunden: Sie gilt für den heute geprüften
Text (Projektion `betrieb-v4`). Ändert sich ein Satz, öffnet der Befund
erneut – das ist gewollt. Abgeleitete Blöcke und Leerzeilen öffnen nichts._
