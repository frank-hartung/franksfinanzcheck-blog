# F4-Entscheidungsvorlage — offene Live-Befunde (Vorschlag)

**Status: VORSCHLAG – nichts entschieden.** Die Artikel bleiben in der
Scorecard blockiert, bis der Herausgeber die heutigen Fassungen bestätigt.
Dieses Dokument schreibt nichts in den Ledger und erzeugt keine Entscheidung.

**Bezugsstand: 2026-12-07** – der Stand der Befundakte (`erzeugt` aus `data/faktenfrische_befunde_state.json`), nicht die Wanduhr. So ist die Vorlage reproduzierbar und `--check` uhrfest.

**Keine Prüfsummen im Dokument.** Maßgeblich ist, welche Befunde offen sind und ob die beanstandeten Werte heute noch im Text stehen; die Fassungsbindung führt der Ledger (`geprueft_fassung`). So altert die Vorlage nicht an fremden Commits.

**238 offene Live-Befunde auf 59 Artikeln.** Für **111** gibt es frühere Entscheidungen zu diesem Befund;
die heutige Fassung ist erneut zu prüfen – ein Rückfall ist möglich. **127** Befunde haben keine frühere aktive Entscheidung.

Erzeugt von `scripts/f4_entscheidungsvorlage.py` aus `data/faktenfrische_befunde_state.json`,
`data/faktenfrische_entscheidungen.yaml`, dem Scorecard-Siegel und den heutigen Artikeln.
Regel: F4 ist per SSOT **menschlich** – die Maschine schließt hier nichts.

## Neu ohne frühere Entscheidung

- `1b7c9b9cac0290f71242` · `2026-08-10-dsl-wechselbonus-sichern` · Aktuelle Wechselangebote ermöglichen oft Einsparungen von ca. 10 € bis 25 € pro Monat im Vergleich zu veralteten Bestandskundentarifen.
- `ee260c27a6bfdd60fa04` · `2026-08-10-dsl-wechselbonus-sichern` · Ein Tarif mit ca. 200 € bis 300 € Bonus wirkt auf den ersten Blick unschlagbar; das ist ein Modellwert.
- `1d4095501e717fb30d7b` · `2026-08-12-geld-abheben-im-ausland-gebuehren-vermeiden` · Der Hinweis auf einen „Wochenend‑Effekt“ bei Devisenkursen wird ohne Quellenangabe gemacht.
- `77520584b5afd8ebd7f7` · `2026-08-12-geld-abheben-im-ausland-gebuehren-vermeiden` · Es wird angegeben, dass der Kurs am Automaten häufig über dem Referenzkurs der Bank liegt, jedoch fehlt ein Beleg dafür.
- `a3be3d50280d4fe0a1d8` · `2026-08-12-geld-abheben-im-ausland-gebuehren-vermeiden` · Der Artikel behauptet, dass der Betreiber des Automaten ein eigenes Entgelt verlangt, ohne dafür eine Quelle anzugeben.
- `d6cc7bae16dead3e610b` · `2026-08-12-geld-abheben-im-ausland-gebuehren-vermeiden` · Die Empfehlung, nur Automaten von Banken und nicht von Aufstellern in Touristenzonen zu nutzen, ist unspezifisch und nicht durch Daten belegt.
- `15d4cb6e0ced7db9fe34` · `2026-08-14-gasrechnung-senken-fehler-im-spaetsommer-vermeiden` · Bei angenommenen 18.000 kWh im Jahr ergibt ein Cent Unterschied je kWh rechnerisch 180 € im Jahr.
- `c09ab92c281899e5eb51` · `2026-08-14-gasrechnung-senken-fehler-im-spaetsommer-vermeiden` · Bei einer einseitigen Preisänderung können Verbraucher grundsätzlich zum Zeitpunkt der Änderung kündigen; Ausnahmen sind möglich.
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
- `7bcf175b7cea3864945f` · `2026-08-21-mietwagen-buchen-ohne-kaution-fallen-urlaub` · Angaben zur Selbstbeteiligung von 900 € bis 1.500 € sind nicht durch die Quelle gestützt.
- `86eddc83fca5e493c162` · `2026-08-21-mietwagen-buchen-ohne-kaution-fallen-urlaub` · Die Aussage, dass die Kaution 3 bis 21 Werktage blockiert bleibt, ist nicht belegt.
- `d5fb8c9586bba14c7d5c` · `2026-08-21-mietwagen-buchen-ohne-kaution-fallen-urlaub` · Preisangaben für Zusatzfahrer (8 €–15 € pro Tag) fehlen einer fundierten Quelle.
- `dc6c6317742d5982ffa4` · `2026-08-21-mietwagen-buchen-ohne-kaution-fallen-urlaub` · Keine Quelle belegt die genannte Kautionshöhe von 900 € bis 2.500 € bei Mietwagen.
- `8f979be0c97c3b1b430f` · `2026-08-24-preisgarantie-gas-so-schuetzt-du-dich-vor-preisspruengen` · Unklar, welche Preisbestandteile exakt von einer Preisgarantie erfasst werden; die Aussage fehlt an einer konkreten Definition.
- `98d628db587d892c4b1b` · `2026-08-24-preisgarantie-gas-so-schuetzt-du-dich-vor-preisspruengen` · Keine Quelle belegt, dass für die Grundversorgung strengere Regeln nach § 5 StromGVV/GasGVV gelten.
- `a695026c0271f3b73c46` · `2026-08-24-preisgarantie-gas-so-schuetzt-du-dich-vor-preisspruengen` · Die pauschale Aussage, dass bei jeder einseitigen Preisänderung grundsätzlich Sonderkündigungsrecht besteht, ist zu allgemein und nennt keine gesetzlichen Voraussetzungen.
- `ae5c1cc959922995cf1b` · `2026-08-24-preisgarantie-gas-so-schuetzt-du-dich-vor-preisspruengen` · Keine Quelle belegt, dass beim Lieferantenwechsel der technische Anschluss unverändert bleibt und bei Verzögerung Grund‑ oder Ersatzversorgung greift.
- `0b4755213f0c38321710` · `2026-08-26-handytarif-vergleichen-2026-guenstige-tarife` · Behauptung 'kein üblicher Wechselgewinn' ohne Daten
- `3e0c5fa74179e97866b8` · `2026-08-26-handytarif-vergleichen-2026-guenstige-tarife` · Preisangabe 9,99 € monatlich ohne Quelle
- `ae90ebae2842ff9f97f1` · `2026-08-26-handytarif-vergleichen-2026-guenstige-tarife` · Aussage über Downloadwert vs Gesprächsqualität ohne Beleg
- `b2611d9120121d0ad785` · `2026-08-26-handytarif-vergleichen-2026-guenstige-tarife` · Empfehlung, nicht den günstigsten Tarif zu wählen, fehlt Beleg
- `fcb8168c18bd423c5180` · `2026-08-26-handytarif-vergleichen-2026-guenstige-tarife` · Unterschiedliche Aufgaben von 2‑Jahres‑ vs monatlich kündbarem Vertrag ohne Beleg
- `3ad12cdcf94bd8459bd8` · `2026-08-26-tagesgeld-zinsen-2026-die-besten-zinssaetze-im-vergleich` · Bei der Erläuterung von Vermittlungsportalen fehlt die Einordnung als 'Kreditdienstleistungsinstitute', die die Bundesbank als spezifischen Aspekt der Finanzaufsicht führt.
- `14a502160c6c539cc949` · `2026-08-26-warmwasser-sparen-rechnung-hinter-dem-hahn` · Bei Kostensteigerungen wird nur zur Nachfrage geraten; aktuelle Urteile zeigen jedoch, dass Preiserhöhungen (wie bei ExtraEnergie) unzulässig sein können und rechtlich angefochten werden sollten.
- `6f15e221c937801bf8c6` · `2026-08-26-warmwasser-sparen-rechnung-hinter-dem-hahn` · Der Ratgeber rät zur Nutzung des eigenen Tarifs für Berechnungen, lässt aber die laut vzbv für 49 % der Haushalte unklare Unterscheidung zwischen Grundversorgung und Sonderverträgen aus.
- `955e7ce750cd60cbfb4c` · `2026-08-26-warmwasser-sparen-rechnung-hinter-dem-hahn` · Die Annahme einer stabilen Tarifbasis ist riskant, da Anbieter trotz langjähriger Preisgarantien die Belieferung kurzfristig einstellen können, was Sammelklagen der VZBV nach sich zieht.
- `9bb3978a2857df956e0c` · `2026-08-26-warmwasser-sparen-rechnung-hinter-dem-hahn` · Die Aufforderung zur Nutzung des eigenen Tarifs ignoriert, dass 49 % der Haushalte den Unterschied zwischen teurer Grundversorgung und Sonderverträgen nicht kennen.
- `cb5a134476563731ba2f` · `2026-08-26-warmwasser-sparen-rechnung-hinter-dem-hahn` · Die Kalkulation mit dem eigenen Tarif ist unpräzise, da Marktdaten zeigen, dass Preiserhöhungen (z. B. ExtraEnergie) oft unzulässig sind und die Rechenbasis verfälschen.
- `f34a58e7513ee2b08339` · `2026-08-26-warmwasser-sparen-rechnung-hinter-dem-hahn` · Die Verlässlichkeit von Tarifen mit Preisgarantien ist aktuell eingeschränkt, da Anbieter wie grüüün die Belieferung trotz langfristiger Zusagen eingestellt haben.
- `1cc830a25d3ae505dd0e` · `2026-08-28-lastschrift-und-dauerauftrag-abbuchungen-pruefen` · Die Frist von acht Wochen gilt für autorisierte Lastschriften (ohne Angabe von Gründen). Bei unautorisierten Lastschriften (ohne Mandat) beträgt die gesetzliche Frist zur Rückgabe 13 Monate.
- `32f827af8f4695488e97` · `2026-08-28-lastschrift-und-dauerauftrag-abbuchungen-pruefen` · Banken dürfen vom Zahler (Kontoinhaber) in der Regel kein Entgelt für eine Rücklastschrift verlangen, die mangels Deckung oder wegen eines berechtigten Widerspruchs erfolgt.
- `642d9c53e557ff642257` · `2026-08-28-lastschrift-und-dauerauftrag-abbuchungen-pruefen` · Es fehlt der Hinweis auf die gesetzliche 13-Monats-Frist gemäß Zahlungsdiensterecht (PSD2) für die Meldung nicht autorisierter oder fehlerhafter Kartenzahlungen.
- `8230373c2c33722d66d8` · `2026-08-28-lastschrift-und-dauerauftrag-abbuchungen-pruefen` · Die Bezeichnung als 'wirksamste Maßnahme' ist ein Superlativ ohne messbare Datenbasis oder Vergleich mit anderen Sicherheitsmechanismen.
- `efee7b0cefffa501cc57` · `2026-08-28-lastschrift-und-dauerauftrag-abbuchungen-pruefen` · Stromabschläge sind untypisch für Daueraufträge, da sich die Beträge nach Jahresabrechnungen meist ändern; hier ist die Lastschrift der Standard, um Zahlungsfehler zu vermeiden.
- `dc1e5d50a58f50e0ade1` · `2026-08-31-nachtstrom-tarife-wann-sich-ein-doppeltarifzaehler-noch-lohnt` · Die verlinkte Seite der Bundesnetzagentur ist eine reine Navigations-Übersicht und enthält keine der im Text versprochenen Beschreibungen zu Tarifbestandteilen oder Preisregelungen.
- `def8ad23c34566c795fe` · `2026-08-31-nachtstrom-tarife-wann-sich-ein-doppeltarifzaehler-noch-lohnt` · Die Verknüpfung der HT/NT-Definition mit der Bundesnetzagentur ist unpräzise, da die verlinkte Seite lediglich eine Themenübersicht ohne fachliche Definitionen darstellt.
- `3a607c5a8d1ea38f6b9c` · `2026-09-07-heizkosten-senken-mit-diesen-strategien-sparst-du-sofort` · Die Verbraucherzentrale nennt rund 6 % weniger Heizenergie pro Grad als Faustwert im Modellfall.
- `009906e47bcc8265b36a` · `2026-09-09-notgroschen-die-wahrheit-ueber-das-finanzielle-polster` · Angestellte reichen oft drei bis sechs Monatsausgaben als Sicherheit
- `e0293a43782c64955b27` · `2026-09-09-notgroschen-die-wahrheit-ueber-das-finanzielle-polster` · Selbstständige sollten sechs‑ bis zwölf‑Monats‑Ausgaben als Reserve planen
- `3eab428a91b1b16b7df8` · `2026-09-20-finanzieller-puffer-wie-viel-notgroschen-ist-genug` · Die aktuelle Inflationsrate von +2,8 % wird nicht genannt, obwohl sie für die empfohlene regelmäßige Prüfung der Pufferhöhe die zentrale Rechengröße darstellt.
- `7da9383cbc6a45e1a3ac` · `2026-09-20-finanzieller-puffer-wie-viel-notgroschen-ist-genug` · Der Modellwert für Lebensmittel (320 €) wird nicht mit der aktuellen Preissteigerung von +0,4 % abgeglichen, um die Validität der Kalkulationsbasis zu stützen.
- `da7852bcca291061c39b` · `2026-09-20-finanzieller-puffer-wie-viel-notgroschen-ist-genug` · Die Modellrechnung für Fixkosten berücksichtigt nicht die spezifische Teuerung bei Energie (+12,7 %), was bei der Kalkulation von Strom und Gas zu einer Unterdeckung führen kann.
- `4f72f4588ad6b244e421` · `2026-09-20-gasrechnung-senken-so-bereitest-du-dich-im-spaetsommer-vor` · Bei einer Zentralheizung im Mehrfamilienhaus läuft der Gasvertrag meist über den Vermieter oder die Eigentümer.
- `ad92ffe623820d88fbed` · `2026-09-20-gasrechnung-senken-so-bereitest-du-dich-im-spaetsommer-vor` · Laut Bundesnetzagentur muss eine Preisänderung klar angekündigt und begründet sein.
- `ba5dce2d58340a2e130a` · `2026-09-20-gasrechnung-senken-so-bereitest-du-dich-im-spaetsommer-vor` · Bei 18.000 kWh sind 1 Cent pro kWh bereits 180 € im Jahr; das ist ein Beispielwert.
- `674b00dc56e6fbd80c65` · `2026-09-20-gasrechnung-senken-spaetsommer-check-spart-hunderte-euro` · Aussage, dass bei zentraler Heizung der Mieter den Gas‑Anbieter meist nicht selbst wechseln kann, fehlt an belegbarer Grundlage.
- `cbc90c8599328f2fab9b` · `2026-09-20-gasrechnung-senken-spaetsommer-check-spart-hunderte-euro` · Keine Quelle für den behaupteten Preis von 1 Cent pro kWh bei 18.000 kWh Jahresverbrauch, obwohl im Text 180 € Jahresersparnis gerechnet werden.
- `68afba3e6a16a364ce45` · `2026-09-21-grundversorgung-strom-und-gas-was-sie-leistet` · Die Kündigungsfrist in der Grundversorgung ist gesetzlich exakt auf zwei Wochen festgelegt, was für den Leser eine wichtigere Information ist als die vage Bezeichnung 'kurze Fristen'.
- `dc5ff05c5dda79d01373` · `2026-09-21-grundversorgung-strom-und-gas-was-sie-leistet` · Es fehlt der Hinweis auf die gesetzliche Befristung der Ersatzversorgung auf maximal drei Monate, nach denen sie automatisch endet.
- `5c096f87730532352820` · `2026-09-23-einlagensicherung-wie-viel-guthaben-geschuetzt-ist` · Gesetze nennen konkrete Auszahlungsfristen im Einlagensicherungsfall.
- `06bc5a6bc11098317697` · `2026-09-28-zaehlerstand-ablesen-und-melden-schaetzwerte-vermeiden` · Keine Quelle für Umrechnungsfaktor von Kubikmetern in Kilowattstunden angegeben.
- `471944cae24a034c7c00` · `2026-09-28-zaehlerstand-ablesen-und-melden-schaetzwerte-vermeiden` · Keine Quelle für Aufbewahrungsfrist von drei Jahren angegeben.
- `780af701a2eaa465d46a` · `2026-09-28-zaehlerstand-ablesen-und-melden-schaetzwerte-vermeiden` · Behauptung, dass die meisten Versorger Selbstablesungen außerhalb des Fensters akzeptieren, fehlt belegt.
- `1779a7cc061ccc054a53` · `2026-10-02-gasabschlag-berechnen-so-planst-du-die-heizsaison-richtig` · Superlativ, dass Grundversorgung „fast sicher im teuersten Tarif des Marktes“ liegt, ohne Messdaten.
- `1b56378df8e0324814ad` · `2026-10-02-gasabschlag-berechnen-so-planst-du-die-heizsaison-richtig` · Keine Quelle belegt, dass ein Grad weniger Raumtemperatur rund 6 % Heizenergie spart.
- `2eaf11bd229f7172ddeb` · `2026-10-02-gasabschlag-berechnen-so-planst-du-die-heizsaison-richtig` · Behauptung, dass Grundversorgung häufig teurer ist, wird nicht durch die angegebenen Quellen gestützt.
- `753d85e326de7fc00df0` · `2026-10-02-gasabschlag-berechnen-so-planst-du-die-heizsaison-richtig` · Angabe zum Sonderkündigungsrecht nach § 41 Abs. 3 EnWG fehlt eine Quelle.
- `cd9dc1437a57dc410aa6` · `2026-10-02-gasabschlag-berechnen-so-planst-du-die-heizsaison-richtig` · Keine Quelle belegt, dass ein monatliches Zählerstand‑Ablesen ausreichend ist.
- `6b5921bdc76490587167` · `2026-10-02-preiswert-surfen-so-findest-du-den-optimalen-dsl-anschluss` · Seit 2026 nutzen die großen Anbieter die Technik mit dem Namen Vectoring; das ist ein Modellwert. Sie senkt das Rauschen auf der Leitung. In der Stadt sind damit bis zu 250 Mbps stabil drin.
- `a4ff01e649b789f19e6a` · `2026-10-02-preiswert-surfen-so-findest-du-den-optimalen-dsl-anschluss` · Für 50 Mbps zahlst du heute meist ca. 20–40 € im Monat; das ist ein Beispielwert.
- `0d3a66e46cf1582223b3` · `2026-10-02-weihnachten-budget-planen-ohne-schulden-durch-die-feiertage` · Keine Quelle für die „Drittel‑Regel“ (Fest, Tagesgeld, Schulden)
- `1b5e7d775f46dd8c289b` · `2026-10-02-weihnachten-budget-planen-ohne-schulden-durch-die-feiertage` · Keine Quelle für die Angabe, dass eine vierköpfige Familie mehrere hundert Euro ausgibt
- `762d9fca4959597198f7` · `2026-10-02-weihnachten-budget-planen-ohne-schulden-durch-die-feiertage` · Unpräzise Preisbehauptung zu Einkauf im November vs. 22. Dezember ohne Datenbasis
- `02441382ad867abc6391` · `2026-10-05-erster-eigener-haushalt-fixkosten-richtig-ordnen` · Die Nebenkostenvorauszahlung wird als feste Größe behandelt. Sie ist eine Prognose. Am Ende des Jahres wird abgerechnet, und die Abweichung kann in beide Richtungen gehen.
- `42ccdfc1be1b43090a40` · `2026-10-05-erster-eigener-haushalt-fixkosten-richtig-ordnen` · Ein niedriger Startpreis mit teurem Gerät und hoher Folgegebühr ist über 24 Monate nicht günstiger als ein höherer Preis ohne Zusatzkosten; das ist ein Modellwert.
- `a67440a0785b3016ff83` · `2026-10-05-erster-eigener-haushalt-fixkosten-richtig-ordnen` · Ein Wechsel ist heute meist in wenigen Wochen erledigt.
- `c92de62eaad3f27928c1` · `2026-10-05-erster-eigener-haushalt-fixkosten-richtig-ordnen` · Der Gesetzgeber begrenzt die erste Bindung auf höchstens zwei Jahre. Danach kannst du mit einem Monat Vorlauf aussteigen.
- `25d6b9a720f981e8e9df` · `2026-10-07-7-gewohnheiten-fuer-finanzielle-freiheit` · Bei der Bewertung flexibler Kosten sollte die moderate Preisentwicklung bei Nahrungsmitteln (+0,4 %) den stark steigenden Energiekosten gegenübergestellt werden, um Sparpotenziale zu priorisieren.
- `3693b612533c24dcd1ea` · `2026-10-07-7-gewohnheiten-fuer-finanzielle-freiheit` · Der Ratgeber empfiehlt die Prüfung von Stromverträgen, vernachlässigt aber den massiven Preistrend bei Energie von +12,2 %, der die Kalkulation der Fixkosten aktuell dominiert.
- `c877eeff8842942c0071` · `2026-10-07-7-gewohnheiten-fuer-finanzielle-freiheit` · Die allgemeine Budget-Transparenz ist ohne Einbezug der Inflationsrate von 2,8 % unvollständig, da Preissteigerungen die Planungssicherheit der 'festen Kosten' kontinuierlich untergraben.
- `0f2e858bcc88bc896619` · `2026-10-07-campingurlaub-2026-clever-sparen-ohne-komfortverlust` · Ein einfacher Plan senkt die Zahl der spontanen Einkäufe.
- `13f8cc92fccd1df81bd0` · `2026-10-07-campingurlaub-2026-clever-sparen-ohne-komfortverlust` · Ein teurerer Platz kann sich lohnen, wenn er wichtige Leistungen schon enthält.
- `a1617bdcc28149802f6d` · `2026-10-07-campingurlaub-2026-clever-sparen-ohne-komfortverlust` · Ein günstiger Stellplatz kann mehr Fahrten oder zusätzliche Anschaffungen nötig machen.
- `c65cde888121a4bf6bfb` · `2026-10-07-campingurlaub-2026-clever-sparen-ohne-komfortverlust` · Affiliate-Links (Werbung). Beim Abschluss über einen Link erhalten wir eine Provision – für dich entstehen keine Mehrkosten.
- `26b1c694d76bcc7af50f` · `2026-10-07-handyvertrag-kuendigen-raus-aus-der-kostenfalle-verlaengerung` · Der Ratgeber versäumt es, den für den Verbraucherschutz zentralen Regulierungsrahmen der 'Unternehmenspflichten' zu nennen, den die Bundesnetzagentur explizit als Fachthema führt.
- `9593e535bce55f4283e6` · `2026-10-07-handyvertrag-kuendigen-raus-aus-der-kostenfalle-verlaengerung` · Die Empfehlung zum Preisvergleich lässt den aktuellen Marktdruck (sinkende Umsätze bei O2) außer Acht, der für die Verhandlung von Rückholangeboten bei Kündigung entscheidend sein kann.
- `5204dfa2373f7ace266c` · `2026-10-07-urlaub-sparen-7-clevere-wege-deine-kasse-zu-fuellen` · Keine Quelle belegt die Empfehlung der Verbraucherzentrale, größere Ausgaben vorauszuplanen.
- `d6c7c3fa163d2d132d7f` · `2026-10-07-urlaub-sparen-7-clevere-wege-deine-kasse-zu-fuellen` · Keine Quelle belegt, dass der erste angezeigte Preis selten die ganze Reise abdeckt.
- `a10511ed618384aa7b88` · `2026-10-07-wie-smart-home-geraete-deine-stromrechnung-wirklich-druecken` · Der Artikel nennt keine regulatorischen Vorgaben oder Zertifizierungen (z. B. CE‑Kennzeichnung, Sicherheitsanforderungen) für Smart‑Home‑Geräte, obwohl solche Vorgaben von der Bundesnetzagentur beschrieben werden.
- `a74029dd4e284794d697` · `2026-10-09-balkonkraftwerk-foerderung-so-holst-du-dir-geld-zurueck` · Eine separate Meldung beim Netzbetreiber ist im Standardfall nicht mehr nötig.
- `c45ea4bb1a6f2330679a` · `2026-10-09-balkonkraftwerk-foerderung-so-holst-du-dir-geld-zurueck` · Keine bundesweite Zuschusspflicht: Zuschüsse kommen, wenn überhaupt, von Städten, Gemeinden oder Ländern.
- `4d0125136c5b940946e4` · `2026-10-09-energiekosten-senken-smarte-helfer-fuer-den-haushalt` · Lichtsteuerung: Bedarfssteuerung – 2 bis 5 % des Stromverbrauchs.
- `7aeb2098034d16a46885` · `2026-10-09-energiekosten-senken-smarte-helfer-fuer-den-haushalt` · Anbieter locken mit Neukundenboni, die nach der üblichen Erstlaufzeit entfallen; danach steigt der Arbeitspreis massiv an.
- `7c2624072c861d136c96` · `2026-10-12-dein-weg-zu-geringeren-monatskosten-schritt-fuer-schritt` · Die pauschale Behauptung zu Preisunterschieden zwischen Standardtarifen und Angeboten ist ein Marktdatum ohne Beleg oder eigene Messung (Regel 9a/9e).
- `d9d3004fbc05895c3f79` · `2026-10-12-dein-weg-zu-geringeren-monatskosten-schritt-fuer-schritt` · Die Aussage zum steigenden Strompreis ist unpräzise; die Quelle belegt einen konkreten Anstieg der Energiepreise um +12,7 %.
- `1dc0f20f9ab3a6b783bc` · `2026-10-12-energieausweis-was-das-dokument-fuer-deine-fixkosten` · Behauptung, dass ein fehlender Ausweis zu empfindlichen Bußgeldern führt, fehlt eine belegbare Quelle.
- `7b94ca07b36c0b7cb1cc` · `2026-10-12-energieausweis-was-das-dokument-fuer-deine-fixkosten` · Aussage, dass Baudenkmäler von der Ausweispflicht befreit sind, wird nicht durch die angegebene Quelle gestützt.
- `985f506ee04087bf7253` · `2026-10-12-energieausweis-was-das-dokument-fuer-deine-fixkosten` · Angabe, dass ein Wechsel von Energieeffizienzklasse F zu C über 2.000 € Jahresersparnis bringt, ist unbelegt.
- `ee321fa37210590f7e9b` · `2026-10-12-energieausweis-was-das-dokument-fuer-deine-fixkosten` · Keine Quelle für die Angabe, dass ein Energieausweis ein volles Jahrzehnt gültig ist, sofern keine größeren Umbauten erfolgen.
- `372bb51051e8bd7c5f71` · `2026-10-12-kleine-energiespar-tricks-die-deine-kosten-sofort-senken` · Viele Anbieter belohnen einen niedrigen Verbrauch mit besseren Konditionen
- `6aaff85e3a7591d0c5b2` · `2026-10-12-kleine-energiespar-tricks-die-deine-kosten-sofort-senken` · für dich entstehen keine Mehrkosten
- `7e6087a4117a857a92c8` · `2026-10-12-kleine-energiespar-tricks-die-deine-kosten-sofort-senken` · Durch diese zwei Maßnahmen sparst du in dieser Beispielrechnung jährlich rund 140 €
- `e28b4ad1f6d608d2ec77` · `2026-10-12-kleine-energiespar-tricks-die-deine-kosten-sofort-senken` · Strom (LED‑Umrüstung) | 100 € – 140 € | etwa 8 %
- `5c63bac8285f4680dae4` · `2026-10-12-waermepumpe-vs-gasheizung-2026-so-entscheidest-du-richtig` · Staatliche Zuschüsse senken deinen Eigenanteil in der Beispielrechnung unten um bis zu 70 %
- `9699ad0b7d870208a4bb` · `2026-10-12-waermepumpe-vs-gasheizung-2026-so-entscheidest-du-richtig` · Die Wärmepumpe spart dir in dieser Beispielrechnung 375 € pro Jahr an reinen Heizkosten
- `1eae5c7e2bbd95a3362c` · `2026-10-23-stromkosten-senken-clevere-haushaltsgeraete-im-ueberblick` · Tabelle mit konkreten kWh‑Werten und Euro‑Ersparnissen für neue vs. alte Geräte.
- `8547ce3daa75aabb30d4` · `2026-10-23-stromkosten-senken-clevere-haushaltsgeraete-im-ueberblick` · Annahme von 40 ct/kWh und daraus resultierende Jahres‑Ersparnis von 52 € für einen Kühlschrank‑Tausch.
- `c8b197692bd0023c87bf` · `2026-10-23-stromkosten-senken-clevere-haushaltsgeraete-im-ueberblick` · Behauptung, dass ein neuer Wärmepumpentrockner „sogar noch schneller“ die Anschaffungskosten amortisiert.
- `e40a2ee5c7baa5f8567b` · `2026-10-23-stromkosten-senken-clevere-haushaltsgeraete-im-ueberblick` · Sparsame Geräte senken deinen Verbrauch in der Beispielrechnung unten um bis zu 40 %.
- `feb71513c6fb7064dc92` · `2026-10-23-stromkosten-senken-clevere-haushaltsgeraete-im-ueberblick` · Der Stromverbrauch von Kühlschrank und Waschmaschine macht in der Modellrechnung rund 30 % der Kosten im Haushalt aus.
- `04ae33652c1c5eb4e2b8` · `2026-10-24-bankgebuehren-senken-7-schritte-zum-guenstigeren-konto` · Ein kurzer Check spart dir oft mehrere hundert Euro im Jahr.
- `5223a3c7287ff81939cd` · `2026-10-24-bankgebuehren-senken-7-schritte-zum-guenstigeren-konto` · Faustregel: ... mehr als 5 % deines Nettoeinkommens ... Meist sinken diese Kosten um über 80 %
- `9800545ae945ec280b34` · `2026-10-24-bankgebuehren-senken-7-schritte-zum-guenstigeren-konto` · Ein Wechsel ist für dich in der Regel komplett kostenlos als Beispielwert.
- `bc0e4f2eb357a682c674` · `2026-10-24-bankgebuehren-senken-7-schritte-zum-guenstigeren-konto` · Bei einem normalen Einkommen sollten die Gebühren fast Null sein.
- `0d1977a0b6a7b59136f2` · `2026-10-24-energieeffizienz-im-haushalt-5-schnelle-spartricks` · Die Bezeichnung als 'beste Tarife' ist ein Superlativ ohne messbare Daten oder eigene Vergleichsmetrik.
- `228ef205074fdc3fb4b3` · `2026-10-24-energieeffizienz-im-haushalt-5-schnelle-spartricks` · Der Heiz-Faustwert (6 % Ersparnis pro Grad) fehlt in der angegebenen Quelle und ist nicht am Satz belegt.
- `d7c301604b02d49e8d65` · `2026-10-24-energieeffizienz-im-haushalt-5-schnelle-spartricks` · Der behauptete Budgetanteil von 30 % für Energie ist ein spezifischer Marktwert, der in der angegebenen Quelle nicht vorkommt.
- `3bfeb0118af92a780a47` · `2026-10-24-etf-sparplan-starten-schritt-fuer-schritt-zum-monatlichen` · Bei 5 % Rendite im Jahr entstehen rund 30.000 € – keine Quelle für die angenommene Rendite angegeben.
- `ed2161154dcee85da1ee` · `2026-10-24-etf-sparplan-starten-schritt-fuer-schritt-zum-monatlichen` · Angabe, dass die Einrichtung eines Sparplans meist weniger als 15 Minuten dauert, fehlt belegt.
- `f593fe21275bd9dcefef` · `2026-10-24-etf-sparplan-starten-schritt-fuer-schritt-zum-monatlichen` · Behauptung, dass einige Broker bereits ab 1 € monatlich starten, ohne Quelle.
- `381dd90113dd1ee72f39` · `2026-10-28-flugvergleich-im-winter-so-findest-du-echte-billigfluege` · Das Versprechen, 'alle Gebühren' auf Portalen zu sehen, ist ohne Messgröße unpräzise, da Portale systembedingt nur eine Marktauswahl zeigen.
- `4483a81dd1c292034cd0` · `2026-10-28-flugvergleich-im-winter-so-findest-du-echte-billigfluege` · Die Warnung vor einer 'sehr hohen Strafgebühr' am Gate ist ein Superlativ ohne messbare Daten oder konkrete Preisbeispiele.
- `6f4b591e9cadb27adf49` · `2026-10-28-flugvergleich-im-winter-so-findest-du-echte-billigfluege` · Bei der Erwähnung von Stornierungen durch Airlines fehlt der Hinweis auf den rechtlichen Rahmen (z. B. EU-Fluggastrechte).
- `cf60024b74a5e86b50c0` · `2026-10-28-flugvergleich-im-winter-so-findest-du-echte-billigfluege` · Die statistische Aussage zur Preisgünstigkeit von Dienstag und Mittwoch ist eine Marktprognose ohne Beleg in der genannten Quelle.
- `2e13614d0439afbe45d7` · `2026-11-10-fenster-abdichten-so-stoppst-du-zugluft-an-alten-rahmen` · Ein Haus braucht immer einen gewissen Luftaustausch; hermetisches Verschließen erhöht Luftfeuchtigkeit
- `33bbada850220b68555f` · `2026-11-10-fenster-abdichten-so-stoppst-du-zugluft-an-alten-rahmen` · Abdichten reduziert Schall von außen
- `ad78f8828672acd54a15` · `2026-11-10-fenster-abdichten-so-stoppst-du-zugluft-an-alten-rahmen` · Schaumstoffstreifen halten nur 1‑2 Jahre

## `2026-08-10-dsl-wechselbonus-sichern`

- Offene Live-Befunde: **2**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `1b7c9b9cac0290f71242` | luecke | **neu** | 10 € in Zeile 21 ohne Kennzeichnung · 25 € in Zeile 21 ohne Kennzeichnung | Aktuelle Wechselangebote ermöglichen oft Einsparungen von ca. 10 € bis 25 € pro Monat im Vergleich zu veralteten Best… |
| `ee260c27a6bfdd60fa04` | luecke | **neu** | 200 € in Zeile 47 gekennzeichnet · 300 € in Zeile 47 gekennzeichnet | Ein Tarif mit ca. 200 € bis 300 € Bonus wirkt auf den ersten Blick unschlagbar; das ist ein Modellwert. |

### `1b7c9b9cac0290f71242`

**Befund:** Aktuelle Wechselangebote ermöglichen oft Einsparungen von ca. 10 € bis 25 € pro Monat im Vergleich zu veralteten Bestandskundentarifen.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 21: 10 € – **ohne** Kennzeichnung
- Heute in Zeile 21: 25 € – **ohne** Kennzeichnung

### `ee260c27a6bfdd60fa04`

**Befund:** Ein Tarif mit ca. 200 € bis 300 € Bonus wirkt auf den ersten Blick unschlagbar; das ist ein Modellwert.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 47: 200 € – gekennzeichnet („modellwert“)
- Heute in Zeile 47: 300 € – gekennzeichnet („modellwert“)

## `2026-08-10-sicher-heizen-so-schuetzt-dich-eine-preisgarantie-gas`

- Offene Live-Befunde: **5**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `124ff2c3cd3917c274aa` | praezision | 2026-12-05 · 3. Entscheidung | kein Wert genannt (Aussage/Präzision) | Die Bewerbung des Vergleichsportals mit dem Superlativ 'Die besten Tarife' erfolgt ohne messbare Daten oder Auswahlkr… |
| `4b611238687bb34809ab` | luecke | 2026-12-05 · 1. Entscheidung | kein Wert genannt (Aussage/Präzision) | Behauptung, dass eine 24‑Monate‑Garantie nur vorteilhaft ist, wenn der Einstiegspreis nicht massiv über dem Marktdurc… |
| `7bdec96c0329769bebe6` | luecke | 2026-12-05 · 3. Entscheidung | 13 Cent in Zeile 87 ohne Kennzeichnung | Die im Artikel als Fakten genannten Gaspreise für Oktober 2026 (11 bis 13 Cent/kWh) sind nicht durch die Fundstelle b… |
| `96b77913f7e4f800b6ed` | luecke | 2026-12-05 · 1. Entscheidung | kein Wert genannt (Aussage/Präzision) | Keine Quelle belegt, dass Steuern, Umlagen oder Netzentgelte bei einer Gaspreisgarantie vertraglich ausgenommen werde… |
| `a56734aa032e0ed9e0c4` | luecke | 2026-12-05 · 3. Entscheidung | kein Wert genannt (Aussage/Präzision) | Der für den Verbraucherschutz zentrale Regulierungsrahmen (Sonderkündigungsrecht, Informationspflichten der Versorger… |

### `124ff2c3cd3917c274aa`

**Befund:** Die Bewerbung des Vergleichsportals mit dem Superlativ 'Die besten Tarife' erfolgt ohne messbare Daten oder Auswahlkriterien in der Recherchegrundlage.

**Frühere Entscheidung (2026-12-05):** Frank Hartung

> F4 als durch redaktionelle Korrektur behoben geprüft: Die beanstandete Formulierung 'Die besten Tarife' wurde entfernt. Der aktuelle CTA lädt neutral zum Tarifvergleich ein; die geprüfte Textfassung enthält keine unbelegte Rangbehauptung. Entscheidung gilt nur für die heute geprüfte Fassung.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `4b611238687bb34809ab`

**Befund:** Behauptung, dass eine 24‑Monate‑Garantie nur vorteilhaft ist, wenn der Einstiegspreis nicht massiv über dem Marktdurchschnitt liegt, fehlt jede Marktdaten‑Quelle.

**Frühere Entscheidung (2026-12-05):** Frank Hartung

> F4 als durch redaktionelle Korrektur behoben geprüft: Die frühere pauschale Bedingung zur 24-Monats-Garantie und zum Marktdurchschnitt steht nicht mehr im Text. Die aktuelle Passage empfiehlt den Vergleich von Preis, Laufzeit und Kündigungsbedingungen ohne Marktpreisbehauptung. Gilt für die geprüfte Textfassung.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `7bdec96c0329769bebe6`

**Befund:** Die im Artikel als Fakten genannten Gaspreise für Oktober 2026 (11 bis 13 Cent/kWh) sind nicht durch die Fundstelle belegt, die lediglich eine allgemeine Themenübersicht darstellt.

**Frühere Entscheidung (2026-12-05):** Frank Hartung

> F4 als durch redaktionelle Korrektur behoben geprüft: Die beanstandeten Marktpreise für Oktober 2026 werden nicht mehr als Tatsachen dargestellt. Die Zahlen im Tarifbeispiel sind ausdrücklich fiktive Modellwerte und als keine Marktpreise gekennzeichnet. Gilt für die geprüfte Textfassung.

- Heute in Zeile 87: 13 Cent – **ohne** Kennzeichnung

### `96b77913f7e4f800b6ed`

**Befund:** Keine Quelle belegt, dass Steuern, Umlagen oder Netzentgelte bei einer Gaspreisgarantie vertraglich ausgenommen werden können.

**Frühere Entscheidung (2026-12-05):** Frank Hartung

> F4 als durch redaktionelle Korrektur behoben geprüft: Die Aussage zu ausgenommenen Preisbestandteilen ist eingeschränkt, der konkrete Vertrag als maßgeblich benannt und die Verbraucherzentrale als Quelle verlinkt. Gilt für die geprüfte Textfassung.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `a56734aa032e0ed9e0c4`

**Befund:** Der für den Verbraucherschutz zentrale Regulierungsrahmen (Sonderkündigungsrecht, Informationspflichten der Versorger) wird in der Fundstelle nicht inhaltlich bestätigt.

**Frühere Entscheidung (2026-12-05):** Frank Hartung

> F4 als durch redaktionelle Korrektur behoben geprüft: Informationspflichten und Sonderkündigungsrecht bei Preisänderungen werden mit der einschlägigen Bundesnetzagentur-Seite belegt; die dort genannte Ausnahme wird ausdrücklich benannt und individuelle Klauseln bleiben prüfungsbedürftig. Gilt für die geprüfte Textfassung.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-08-12-geld-abheben-im-ausland-gebuehren-vermeiden`

- Offene Live-Befunde: **4**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `1d4095501e717fb30d7b` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Der Hinweis auf einen „Wochenend‑Effekt“ bei Devisenkursen wird ohne Quellenangabe gemacht. |
| `77520584b5afd8ebd7f7` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Es wird angegeben, dass der Kurs am Automaten häufig über dem Referenzkurs der Bank liegt, jedoch fehlt ein Beleg dafür. |
| `a3be3d50280d4fe0a1d8` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Der Artikel behauptet, dass der Betreiber des Automaten ein eigenes Entgelt verlangt, ohne dafür eine Quelle anzugeben. |
| `d6cc7bae16dead3e610b` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Die Empfehlung, nur Automaten von Banken und nicht von Aufstellern in Touristenzonen zu nutzen, ist unspezifisch und… |

### `1d4095501e717fb30d7b`

**Befund:** Der Hinweis auf einen „Wochenend‑Effekt“ bei Devisenkursen wird ohne Quellenangabe gemacht.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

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
| `30caa57be394afb62947` | luecke | 2026-12-05 · 6. Entscheidung | nicht mehr im Text: 11,93 Cent | Für den angeführten BDEW-Durchschnittspreis von 11,93 Cent/kWh fehlt in den Recherche-Fundstellen ein entsprechender… |
| `32a3ea879f2cf126b3a7` | luecke | 2026-12-05 · 6. Entscheidung | kein Wert genannt (Aussage/Präzision) | Der Artikel lässt den in der Quelle explizit genannten Regulierungsrahmen der 'Unternehmenspflichten' unerwähnt, der… |
| `58c4402b0ff3bc45d5cc` | luecke | 2026-12-05 · 1. Entscheidung | kein Wert genannt (Aussage/Präzision) | Die genannten Sonderkündigungsrechte bei einseitiger Preiserhöhung werden in den bereitgestellten Quellen nicht behan… |
| `5a33a73fefff74aa0a57` | luecke | 2026-12-05 · 1. Entscheidung | kein Wert genannt (Aussage/Präzision) | Keine Quelle aus den bereitgestellten URLs bestätigt die Pflicht zur ein‑monatigen Vorabinformation bei Preisänderung… |
| `c583efe1ce02df3ca2d7` | luecke | 2026-12-05 · 6. Entscheidung | nicht mehr im Text: 360 € | Die im Artikel genannte Ersparnis-Berechnung der Bundesnetzagentur für Januar 2026 (360 €) wird durch die allgemeine… |
| `d6ae25dfbe5a1b2f622d` | luecke | 2026-12-05 · 1. Entscheidung | kein Wert genannt (Aussage/Präzision) | Keine der angegebenen Quellen erklärt die Funktionsweise von Pakettarifen und die mögliche Verfall‑Risiken bei Unterv… |

### `30caa57be394afb62947`

**Befund:** Für den angeführten BDEW-Durchschnittspreis von 11,93 Cent/kWh fehlt in den Recherche-Fundstellen ein entsprechender Beleg.

**Frühere Entscheidung (2026-12-05):** Frank Hartung

> Persönlich geprüft für Text-Hash 88dc026a8780a9864473eed8255d8ea32072a81b360c278e358760d2ad8d27ab: Der beanstandete BDEW-Mittelwert von 11,93 Cent/kWh wurde entfernt; der Artikel enthält weder diese Zahl noch eine andere konkrete BDEW-Marktpreisbehauptung. Der verbliebene Hinweis, Durchschnittswerte seien kein individuelles Angebot, ist eine allgemeine Vergleichseinordnung.

- Im heutigen Text nicht mehr vorhanden: 11,93 Cent

### `32a3ea879f2cf126b3a7`

**Befund:** Der Artikel lässt den in der Quelle explizit genannten Regulierungsrahmen der 'Unternehmenspflichten' unerwähnt, der für den Schutz der Verbraucher beim Anbieterwechsel zentral ist.

**Frühere Entscheidung (2026-12-05):** Frank Hartung

> Persönlich geprüft für Text-Hash 88dc026a8780a9864473eed8255d8ea32072a81b360c278e358760d2ad8d27ab: Der Ratgeber beschreibt den praktischen Wechselablauf, die Aufgaben des neuen Anbieters, Ausnahmen und die Versorgung beim Wechsel. Der Befund benennt keine konkrete fehlende Unternehmenspflicht; sein damaliger Beleg ist eine allgemeine BNetzA-Übersicht. Für den Zweck dieses Tarifvergleichs sind die vorhandenen konkreten Wechselhinweise ausreichend; ein allgemeiner Rechtsüberblick wird nicht ergänzt.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `58c4402b0ff3bc45d5cc`

**Befund:** Die genannten Sonderkündigungsrechte bei einseitiger Preiserhöhung werden in den bereitgestellten Quellen nicht behandelt.

**Frühere Entscheidung (2026-12-05):** Frank Hartung

> Persönlich geprüft für Text-Hash 88dc026a8780a9864473eed8255d8ea32072a81b360c278e358760d2ad8d27ab: Die pauschale Aussage zum Sonderkündigungsrecht wurde entfernt. Der aktuelle Text verspricht kein bestimmtes Recht, sondern fordert dazu auf, vor einer beabsichtigten Kündigung Vertrag und Mitteilung zu prüfen und bei Unsicherheit Rat einzuholen.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `5a33a73fefff74aa0a57`

**Befund:** Keine Quelle aus den bereitgestellten URLs bestätigt die Pflicht zur ein‑monatigen Vorabinformation bei Preisänderungen für Haushaltskunden.

**Frühere Entscheidung (2026-12-05):** Frank Hartung

> Persönlich geprüft für Text-Hash 88dc026a8780a9864473eed8255d8ea32072a81b360c278e358760d2ad8d27ab: Die unbelegte gesetzliche Ein-Monats-Frist und die pauschale Informationspflicht wurden entfernt. Der aktuelle Artikel verweist nur noch auf Datum, Begründung, betroffene Tarifbestandteile und die im konkreten Schreiben genannten Fristen.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `c583efe1ce02df3ca2d7`

**Befund:** Die im Artikel genannte Ersparnis-Berechnung der Bundesnetzagentur für Januar 2026 (360 €) wird durch die allgemeine Übersichtsseite der Behörde nicht gestützt.

**Frühere Entscheidung (2026-12-05):** Frank Hartung

> Persönlich geprüft für Text-Hash 88dc026a8780a9864473eed8255d8ea32072a81b360c278e358760d2ad8d27ab: Die beanstandete BNetzA-Ersparnis von 360 Euro für Januar 2026 steht nicht mehr im Artikel und wird keiner Behörde zugeschrieben. Die verbleibenden Zahlenbeispiele sind als Modell- bzw. Rechenwerte gekennzeichnet.

- Im heutigen Text nicht mehr vorhanden: 360 €

### `d6ae25dfbe5a1b2f622d`

**Befund:** Keine der angegebenen Quellen erklärt die Funktionsweise von Pakettarifen und die mögliche Verfall‑Risiken bei Unterverbrauch.

**Frühere Entscheidung (2026-12-05):** Frank Hartung

> Persönlich geprüft für Text-Hash 88dc026a8780a9864473eed8255d8ea32072a81b360c278e358760d2ad8d27ab: Die pauschale Aussage, dass Minderverbrauch zum Verfall einer Paketmenge führen könne, steht nicht mehr im Artikel. Der aktuelle Text beschränkt sich darauf, die konkrete Vertragsregel für Mehr- und Minderverbrauch sowie die Abrechnung zusätzlicher Kilowattstunden prüfen zu lassen.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-08-14-gasrechnung-senken-fehler-im-spaetsommer-vermeiden`

- Offene Live-Befunde: **8**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `15d4cb6e0ced7db9fe34` | luecke | **neu** | 18.000 kWh in Zeile 42 ohne Kennzeichnung · 180 € in Zeile 42 ohne Kennzeichnung | Bei angenommenen 18.000 kWh im Jahr ergibt ein Cent Unterschied je kWh rechnerisch 180 € im Jahr. |
| `437b809ffbf41e5af434` | luecke | 2026-11-23 · 3. Entscheidung | kein Wert genannt (Aussage/Präzision) | Keine Quelle für die Aussage, dass das Gesetz bei einem Tarifwechsel die Grundversorgung garantiert – regulatorischer… |
| `9fbacd9942c2dfa1447f` | luecke | 2026-11-23 · 3. Entscheidung | 6 % in Zeile 3 ohne Kennzeichnung | Keine Quelle für die Behauptung, dass ein Grad weniger Raumtemperatur rund 6 % Energie einspart – Prozent‑Angabe fehlt. |
| `c09ab92c281899e5eb51` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Bei einer einseitigen Preisänderung können Verbraucher grundsätzlich zum Zeitpunkt der Änderung kündigen; Ausnahmen s… |
| `d1c2882100e34a8e3f00` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Ein sehr kleiner Preis je kWh geht oft mit einem hohen Grundpreis einher. |
| `da30cbb5fbc8c801daf0` | luecke | 2026-11-23 · 3. Entscheidung | 15 % in Zeile 69 gekennzeichnet | Keine Quelle für die Angabe, dass durch Optimierungsmaßnahmen 10‑15 % Einsparungen realistisch sind – Prozent‑Wert un… |
| `db8a69f08dc0020adebd` | luecke | 2026-11-23 · 3. Entscheidung | kein Wert genannt (Aussage/Präzision) | Keine Quelle für die Aussage, dass im Oktober 2026 bessere Gaspreise gelten – Preis‑Trend‑Behauptung fehlt. |
| `e834f4702e87194affe7` | luecke | 2026-11-23 · 3. Entscheidung | 18.000 kWh in Zeile 42 ohne Kennzeichnung | Keine Quelle für die Angabe, dass ein Einfamilienhaus typischerweise 18.000 kWh/Jahr verbraucht – Verbrauchszahl ist… |

### `15d4cb6e0ced7db9fe34`

**Befund:** Bei angenommenen 18.000 kWh im Jahr ergibt ein Cent Unterschied je kWh rechnerisch 180 € im Jahr.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 42: 18.000 kWh – **ohne** Kennzeichnung
- Heute in Zeile 42: 180 € – **ohne** Kennzeichnung

### `437b809ffbf41e5af434`

**Befund:** Keine Quelle für die Aussage, dass das Gesetz bei einem Tarifwechsel die Grundversorgung garantiert – regulatorischer Rahmen fehlt.

**Frühere Entscheidung (2026-11-23):** Frank Hartung (Betreiber-Freigabe über Arena-Session, 23.11.2026)

> Volltext am 23.11.2026 geprüft (Welle 1): Grund-/Ersatzversorgung beim Anbieterwechsel ist im heutigen Text differenziert mit Verweis auf die Bundesnetzagentur eingeordnet.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `9fbacd9942c2dfa1447f`

**Befund:** Keine Quelle für die Behauptung, dass ein Grad weniger Raumtemperatur rund 6 % Energie einspart – Prozent‑Angabe fehlt.

**Frühere Entscheidung (2026-11-23):** Frank Hartung (Betreiber-Freigabe über Arena-Session, 23.11.2026)

> Volltext am 23.11.2026 geprüft (Welle 1): Die 6-%-Faustregel je Grad Raumtemperatur verlinkt im heutigen Text direkt auf den Ratgeber der Verbraucherzentrale.

- Heute in Zeile 3: 6 % – **ohne** Kennzeichnung

### `c09ab92c281899e5eb51`

**Befund:** Bei einer einseitigen Preisänderung können Verbraucher grundsätzlich zum Zeitpunkt der Änderung kündigen; Ausnahmen sind möglich.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `d1c2882100e34a8e3f00`

**Befund:** Ein sehr kleiner Preis je kWh geht oft mit einem hohen Grundpreis einher.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `da30cbb5fbc8c801daf0`

**Befund:** Keine Quelle für die Angabe, dass durch Optimierungsmaßnahmen 10‑15 % Einsparungen realistisch sind – Prozent‑Wert unbelegt.

**Frühere Entscheidung (2026-11-23):** Frank Hartung (Betreiber-Freigabe über Arena-Session, 23.11.2026)

> Volltext am 23.11.2026 geprüft (Welle 1): Die Einsparspannen bei Heizungsmaßnahmen sind im heutigen Text direkt mit dem Ratgeber der Verbraucherzentrale verknüpft und ohne pauschale Zusage formuliert.

- Heute in Zeile 69: 15 % – gekennzeichnet („beispielwert“)

### `db8a69f08dc0020adebd`

**Befund:** Keine Quelle für die Aussage, dass im Oktober 2026 bessere Gaspreise gelten – Preis‑Trend‑Behauptung fehlt.

**Frühere Entscheidung (2026-11-23):** Frank Hartung (Betreiber-Freigabe über Arena-Session, 23.11.2026)

> Volltext am 23.11.2026 geprüft (Welle 1): Eine Preis-Trend-Behauptung zu 'besseren Gaspreisen im Oktober 2026' steht nicht mehr im Artikel; Oktober 2026 erscheint nur noch als Stichtag für das eigene Zählerfoto.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `e834f4702e87194affe7`

**Befund:** Keine Quelle für die Angabe, dass ein Einfamilienhaus typischerweise 18.000 kWh/Jahr verbraucht – Verbrauchszahl ist unbelegt.

**Frühere Entscheidung (2026-11-23):** Frank Hartung (Betreiber-Freigabe über Arena-Session, 23.11.2026)

> Volltext am 23.11.2026 geprüft (Welle 1): 18.000 kWh/Jahr werden im heutigen Text ausdrücklich als 'angenommene 18.000 kWh im Jahr' (Rechenbeispiel) statt als statistischer Faktenwert geführt.

- Heute in Zeile 42: 18.000 kWh – **ohne** Kennzeichnung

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

## `2026-08-17-kostenloses-girokonto-so-findest-du-ein-konto-ohne-gebuehren`

- Offene Live-Befunde: **5**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `1dbeb2f8c51e78d11d49` | luecke | 2026-11-17 · 3. Entscheidung | nicht mehr im Text: 150 €, 250 € | Behauptung, dass klassische Filialbanken jährlich 150 € bis 250 € an reinen Gebühren kosten, ist unbelegt. |
| `33e736ac6afe996b491a` | luecke | 2026-11-17 · 3. Entscheidung | kein Wert genannt (Aussage/Präzision) | Behauptung, dass Echtzeit‑Überweisungen bei kostenlosen Konten generell gebührenfrei sind, fehlt jede Quelle. |
| `96b7b7768d402884810c` | luecke | 2026-11-17 · 3. Entscheidung | 100.000 € in Zeile 219 gekennzeichnet | Aussage, dass Einlagen bis 100.000 € durch die deutsche Einlagensicherung geschützt sind, wird nicht belegt. |
| `a25bb6bbcb25ba8b0e22` | luecke | 2026-11-17 · 3. Entscheidung | 8 % in Zeile 5 gekennzeichnet · 11 % in Zeile 78 gekennzeichnet | Angabe von Dispozinsen von 8 % bis 11 % ohne Quellenangabe. |
| `f94f8ba1e4342e67e45a` | luecke | 2026-11-17 · 3. Entscheidung | nicht mehr im Text: 180 € · 120 € in Zeile 90 gekennzeichnet | Angabe, dass ein Kontowechsel 120 € bis 180 € im Jahr spart, fehlt jede Quelle. |

### `1dbeb2f8c51e78d11d49`

**Befund:** Behauptung, dass klassische Filialbanken jährlich 150 € bis 250 € an reinen Gebühren kosten, ist unbelegt.

**Frühere Entscheidung (2026-11-17):** Arena-Redaktion (Auftrag: Frank Hartung), 17.11.2026

> Beleglos entschieden, weil es keinen zulässigen Beleg gibt: In der Quellen-Allowlist (data/agent_reach/faktenfrische.yaml) findet sich keine amtliche oder verbraucherschützerische Erhebung zu durchschnittlichen Jahresgebühren von Filialbanken, und Vergleichsportale außerhalb der Allowlist dürfen als Beleg nicht herhalten. Die unbelegte Marktbehauptung 'ca. 140 Euro bis 240 Euro' ist deshalb aus dem Artikel entfernt. Die Tabelle rechnet jetzt offen mit zwei benannten Modellannahmen (10,00 Euro Kontoführung im Monat und 15,00 Euro Karte im Jahr, zusammen 135,00 Euro im Jahr), ist als Modellrechnung gekennzeichnet, und der Text verweist Leser auf beide Preis- und Leistungsverzeichnisse, statt eine Marktzahl zu behaupten.

- Im heutigen Text nicht mehr vorhanden: 150 €, 250 €

### `33e736ac6afe996b491a`

**Befund:** Behauptung, dass Echtzeit‑Überweisungen bei kostenlosen Konten generell gebührenfrei sind, fehlt jede Quelle.

**Frühere Entscheidung (2026-11-17):** Arena-Redaktion (Auftrag: Frank Hartung), 17.11.2026

> Der Befund ist berechtigt, und die Aussage war sachlich falsch: Eine generelle Gebührenfreiheit von Echtzeit-Überweisungen gibt es nicht. Die Bundesbank (Fragen und Antworten zu Echtzeitüberweisungen und Empfängerüberprüfung, geprüft am 17.11.2026) formuliert die Rechtslage so: Die Kosten für Echtzeitüberweisungen dürfen nicht höher sein als die Kosten für herkömmliche Überweisungen gleicher Art - Preisparität also, nicht Kostenlosigkeit. Der Artikel nennt deshalb in Kurzantwort, Wichtigstes in Kürze, Kostenfaktoren, Extras, 10-Minuten-Check und in der Vergleichstabelle nur noch diese Preisparität, mit den Stichtagen 09.01.2025 (Empfangspflicht) und 09.10.2025 (Sendepflicht). Die unbelegte Gratis-Aussage ist entfernt.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `96b7b7768d402884810c`

**Befund:** Aussage, dass Einlagen bis 100.000 € durch die deutsche Einlagensicherung geschützt sind, wird nicht belegt.

**Frühere Entscheidung (2026-11-17):** Arena-Redaktion (Auftrag: Frank Hartung), 17.11.2026

> Am 17.11.2026 gegen die Primärquelle geprüft. Die früher verlinkte Bundesbank-Seite .../bankenaufsicht/einlagensicherung/einlagensicherung-602936 ist tot (läuft ins Leere); im FAQ-Antworttext und im Frontmatter-Block quellen steht jetzt die geprüfte Seite 'Einlagensicherung' (.../finanzaufsicht/einzelaspekte/einlagensicherung-597886). Inhaltlich übernommen: gesetzlicher Anspruch bis 100.000 Euro je Einleger und je Bank einschließlich Zinsansprüchen, Auszahlung spätestens sieben Arbeitstage nach Feststellung des Entschädigungsfalls, erhöhter Schutz von 500.000 Euro für bis zu sechs Monate bei besonders schutzwürdigen Einlagen. Ergänzt wurde außerdem der fehlende Punkt vor 'Moderne Apps sind zudem sicher'. Die Aussage ist damit belegt statt nur behauptet.

- Heute in Zeile 219: 100.000 € – gekennzeichnet („beispielwert“)

### `a25bb6bbcb25ba8b0e22`

**Befund:** Angabe von Dispozinsen von 8 % bis 11 % ohne Quellenangabe.

**Frühere Entscheidung (2026-11-17):** Arena-Redaktion (Auftrag: Frank Hartung), 17.11.2026

> Die Spanne 'ca. 8 % bis 11 %' hatte keine Quelle und ist aus der Vergleichstabelle entfernt. An ihre Stelle tritt der amtliche Messwert: Bundesbank MFI-Zinsstatistik, Bestände, Zeitreihe BBIM1.M.DE.B.A2Z1.A.R.A.2250.EUR.N - revolvierende Kredite und Überziehungskredite an private Haushalte, September 2026: 9,59 % p.a. effektiv bei 28.552 Mio Euro Volumen; die acht Vormonate lagen zwischen 9,19 % und 9,46 % (Statistikstand laut Seitenstempel 02.11.2026, geprüft am 17.11.2026). Der Artikel benennt den Wert ausdrücklich als Durchschnitt über alle Banken und verweist für den eigenen Satz auf das Preisverzeichnis des Kontomodells.

- Heute in Zeile 5: 8 % – gekennzeichnet („modellwert“)
- Heute in Zeile 78: 11 % – gekennzeichnet („modellwert“)

### `f94f8ba1e4342e67e45a`

**Befund:** Angabe, dass ein Kontowechsel 120 € bis 180 € im Jahr spart, fehlt jede Quelle.

**Frühere Entscheidung (2026-11-17):** Arena-Redaktion (Auftrag: Frank Hartung), 17.11.2026

> Die Sparspanne von 120 Euro bis 180 Euro im Jahr war unbelegt und steht nirgends mehr im Artikel; auch pin_description wirbt nicht länger mit 'bis zu 120 Euro im Jahr sparen'. Der Artikel sagt stattdessen, dass die Ersparnis den Gebühren im eigenen alten Preisverzeichnis entspricht. Belegt wird nur noch, was gesetzlich feststeht: der Kontowechselservice nach Paragraf 21 ff. ZKG - die neue Bank muss die alte Bank innerhalb von zwei Geschäftstagen nach der Ermächtigung beauftragen (Paragraf 22 ZKG) und erhält dafür die Daueraufträge, die Lastschriftmandate und die Buchungen der letzten 13 Monate; die Ermächtigung ist auch im Online-Banking möglich (Paragraf 21 Absatz 4 ZKG). Dieselbe Quelle trägt jetzt auch die FAQ-Antwort zum Lastschriftumzug. Deshalb der ZKG-Beleg statt einer erfundenen Sparzahl.

- Im heutigen Text nicht mehr vorhanden: 180 €
- Heute in Zeile 90: 120 € – gekennzeichnet („annahme“)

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

## `2026-08-19-energiediebe-stoppen-so-kannst-du-stromfresser-finden`

- Offene Live-Befunde: **5**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `43470330b3b48c9cee49` | luecke | 2026-11-11 · 2. Entscheidung | 24 Stunden in Zeile 102 ohne Kennzeichnung | Der Artikel empfiehlt, Kühl- und Gefriergeräte mindestens 24 Stunden, besser mehrere Tage zu messen, liefert jedoch k… |
| `8ddc1025e45be176ad3a` | luecke | 2026-11-11 · 2. Entscheidung | kein Wert genannt (Aussage/Präzision) | Es wird kein regulatorischer Rahmen (z. B. Aufgaben der Bundesnetzagentur) genannt, obwohl das Thema Stromversorgung… |
| `95d6d2877620e5a056ce` | luecke | 2026-11-11 · 2. Entscheidung | kein Wert genannt (Aussage/Präzision) | Die Aussage, dass Verbraucherzentralen oder Bibliotheken Messgeräte verleihen, wird ohne Beleg gemacht. |
| `ab16029999747466a638` | luecke | 2026-11-11 · 2. Entscheidung | 0,37 € in Zeile 104 gekennzeichnet | Die Berechnung mit einem Arbeitspreis von 0,37 €/kWh wird angegeben, ohne dass ein aktueller Preis‑ oder Marktwert be… |
| `b057dee3603e09f494b5` | luecke | 2026-11-11 · 2. Entscheidung | 650 € in Zeile 127 ohne Kennzeichnung · 10,3 Jahre in Zeile 128 ohne Kennzeichnung | Das Amortisationsbeispiel (Kaufpreis 650 €, Amortisationszeit 10,3 Jahre) enthält keine Quelle für die zugrunde liege… |

### `43470330b3b48c9cee49`

**Befund:** Der Artikel empfiehlt, Kühl- und Gefriergeräte mindestens 24 Stunden, besser mehrere Tage zu messen, liefert jedoch keine Quelle für diese Messdauer.

**Frühere Entscheidung (2026-11-11):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 11.11.2026)

> Am heutigen Text geprüft (SHA-256 01a0b2abe713): Die verlangte Quelle steht im Abschnitt „Das Wichtigste in Kürze“ inline – „Diese Messdauer empfiehlt die [Verbraucherzentrale](https://www.verbraucherzentrale.de/wissen/energie/strom-sparen/so-finden-sie-den-passenden-kuehlschrank-10573).“. Der Befund trifft die heutige Fassung damit nicht mehr.

- Heute in Zeile 102: 24 Stunden – **ohne** Kennzeichnung

### `8ddc1025e45be176ad3a`

**Befund:** Es wird kein regulatorischer Rahmen (z. B. Aufgaben der Bundesnetzagentur) genannt, obwohl das Thema Stromversorgung berührt wird; entsprechende Vorgaben fehlen im Text.

**Frühere Entscheidung (2026-11-11):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 11.11.2026)

> Am heutigen Text geprüft (SHA-256 01a0b2abe713): Die verlangte Quelle steht im Abschnitt „So misst du sauber statt nur kurz draufzuschauen“ inline – „Die [Bundesnetzagentur](https://www.bundesnetzagentur.de/DE/Vportal/Energie/Metering/artikel.html) erklärt dazu die Rechte der Anschlussnutzer: Bei Zweifeln an der messtechnischen “. Der Befund trifft die heutige Fassung damit nicht mehr.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `95d6d2877620e5a056ce`

**Befund:** Die Aussage, dass Verbraucherzentralen oder Bibliotheken Messgeräte verleihen, wird ohne Beleg gemacht.

**Frühere Entscheidung (2026-11-11):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 11.11.2026)

> Am heutigen Text geprüft (SHA-256 01a0b2abe713): Die verlangte Quelle steht im Abschnitt „Das Wichtigste in Kürze“ inline – „Diese Messdauer empfiehlt die [Verbraucherzentrale](https://www.verbraucherzentrale.de/wissen/energie/strom-sparen/so-finden-sie-den-passenden-kuehlschrank-10573).“. Der Befund trifft die heutige Fassung damit nicht mehr.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `ab16029999747466a638`

**Befund:** Die Berechnung mit einem Arbeitspreis von 0,37 €/kWh wird angegeben, ohne dass ein aktueller Preis‑ oder Marktwert belegt wird.

**Frühere Entscheidung (2026-11-11):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 11.11.2026)

> Am heutigen Text geprüft (SHA-256 01a0b2abe713): Die verlangte Quelle steht im Abschnitt „Die Kostenformel, die du wirklich brauchst“ inline – „Der [BDEW](https://www.bdew.de/service/daten-und-grafiken/bdew-strompreisanalyse/) nennt für Haushalte im Oktober 2026 einen Durchschnittspreis von 37,3 Cent je kWh.“. Der Befund trifft die heutige Fassung damit nicht mehr.

- Heute in Zeile 104: 0,37 € – gekennzeichnet („modellwert“)

### `b057dee3603e09f494b5`

**Befund:** Das Amortisationsbeispiel (Kaufpreis 650 €, Amortisationszeit 10,3 Jahre) enthält keine Quelle für die zugrunde liegenden Annahmen oder Preise.

**Frühere Entscheidung (2026-11-11):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 11.11.2026)

> Am heutigen Text geprüft (SHA-256 01a0b2abe713): Die verlangte Quelle steht im Abschnitt „Die Kostenformel, die du wirklich brauchst“ inline – „Der [BDEW](https://www.bdew.de/service/daten-und-grafiken/bdew-strompreisanalyse/) nennt für Haushalte im Oktober 2026 einen Durchschnittspreis von 37,3 Cent je kWh.“. Der Befund trifft die heutige Fassung damit nicht mehr.

- Heute in Zeile 127: 650 € – **ohne** Kennzeichnung
- Heute in Zeile 128: 10,3 Jahre – **ohne** Kennzeichnung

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

## `2026-08-21-haushaltsbuch-fuehren-app-excel-oder-papier`

- Offene Live-Befunde: **5**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `4afb8daed73677ee6224` | luecke | 2026-11-11 · 2. Entscheidung | nicht mehr im Text: 58 % | Angabe, dass 58 % der Nutzer ihr Haushaltsbuch digital führen, beruft sich angeblich auf Statista 2025, jedoch wird k… |
| `9eb9a90899cc8ca66020` | luecke | 2026-11-11 · 2. Entscheidung | 44 € in Zeile 119 ohne Kennzeichnung · 24 € in Zeile 14 ohne Kennzeichnung | Sparpotenzial‑Beispiele (z. B. DSL‑Tarifwechsel von 44 € auf 24 €) enthalten konkrete Zahlen ohne Quellenangabe. |
| `b4bd085bc84a6131b644` | luecke | 2026-11-11 · 2. Entscheidung | 60 % in Zeile 122 ohne Kennzeichnung | Behauptung, dass 60 % der Haushalte in Deutschland ihr Geld nicht nachverfolgen, wird mit einer Auswertung der Stiftu… |
| `baed76dc211bd15dd46f` | praezision | 2026-11-11 · 2. Entscheidung | kein Wert genannt (Aussage/Präzision) | Versprechen, dass ein Haushaltsbuch „schnell“ zeigt, welche Posten sich lohnen, ist nicht quantifiziert und fehlt an… |
| `d7c3cfb422310cf26ca6` | praezision | 2026-11-11 · 2. Entscheidung | 2.500 € in Zeile 100 gekennzeichnet | Die Aussage, dass die 50‑30‑20‑Regel für ein Nettoeinkommen von 2.500 € realistisch sei, wird ohne Hinweis auf region… |

### `4afb8daed73677ee6224`

**Befund:** Angabe, dass 58 % der Nutzer ihr Haushaltsbuch digital führen, beruft sich angeblich auf Statista 2025, jedoch wird keine Quelle genannt.

**Frühere Entscheidung (2026-11-11):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 11.11.2026)

> Die 58-%-Statista-Angabe steht nicht mehr im Artikel; die Vorentscheidung hat sie entfernt. Die Sparbeträge stehen nur noch in der Tabelle „Modell-Monatsersparnis“ mit dem Hinweis „Summe der Annahmen oben“.

- Im heutigen Text nicht mehr vorhanden: 58 %

### `9eb9a90899cc8ca66020`

**Befund:** Sparpotenzial‑Beispiele (z. B. DSL‑Tarifwechsel von 44 € auf 24 €) enthalten konkrete Zahlen ohne Quellenangabe.

**Frühere Entscheidung (2026-11-11):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 11.11.2026)

> Das DSL-Beispiel (44 € → 24 €) steht ausschließlich in der Tabelle „Modell-Monatsersparnis“; Überschrift und Summenzeile kennzeichnen die Werte als Annahmen. Eine Marktbehauptung ist nicht mehr enthalten.

- Heute in Zeile 119: 44 € – **ohne** Kennzeichnung
- Heute in Zeile 14: 24 € – **ohne** Kennzeichnung

### `b4bd085bc84a6131b644`

**Befund:** Behauptung, dass 60 % der Haushalte in Deutschland ihr Geld nicht nachverfolgen, wird mit einer Auswertung der Stiftung Warentest angegeben, jedoch fehlt ein entsprechender Nachweis.

**Frühere Entscheidung (2026-11-11):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 11.11.2026)

> Die 60-%-Angabe ist nicht mehr im Text; die unbelegte Stiftung-Warentest-Zuordnung wurde in der Vorentscheidung entfernt. Übrig bleiben die als Modell gekennzeichneten Beispielbeträge.

- Heute in Zeile 122: 60 % – **ohne** Kennzeichnung

### `baed76dc211bd15dd46f`

**Befund:** Versprechen, dass ein Haushaltsbuch „schnell“ zeigt, welche Posten sich lohnen, ist nicht quantifiziert und fehlt an konkreten Evidenzangaben.

**Frühere Entscheidung (2026-11-11):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 11.11.2026)

> Die Geschwindigkeitszusage ist quantifiziert und markiert: „Oft reicht schon ein gemeinsamer Monatscheck von 15 Minuten; das ist ein Rechenbeispiel.“ Ein pauschales „schnell“ ohne Maß trägt die Passage nicht mehr.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `d7c3cfb422310cf26ca6`

**Befund:** Die Aussage, dass die 50‑30‑20‑Regel für ein Nettoeinkommen von 2.500 € realistisch sei, wird ohne Hinweis auf regionale Unterschiede oder empirische Daten präsentiert.

**Frühere Entscheidung (2026-11-11):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 11.11.2026)

> Am heutigen Text geprüft (SHA-256 905288727fca): Die Zahl steht weiterhin im Artikel, ist aber ausdrücklich als Modell-/Beispielwert gekennzeichnet: „Bei 2.500 € netto heißt das: 1.250 € Fixkosten, 750 € Freizeit, 500 € Sparrate; das ist ein Beispielwert.“. Beanstandet war die Zahl OHNE Kennzeichnung; das trifft nicht mehr zu.

- Heute in Zeile 100: 2.500 € – gekennzeichnet („beispielwert“)

## `2026-08-21-mietwagen-buchen-ohne-kaution-fallen-urlaub`

- Offene Live-Befunde: **4**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `7bcf175b7cea3864945f` | luecke | **neu** | 900 € in Zeile 5 gekennzeichnet · 1.500 € in Zeile 25 gekennzeichnet | Angaben zur Selbstbeteiligung von 900 € bis 1.500 € sind nicht durch die Quelle gestützt. |
| `86eddc83fca5e493c162` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Die Aussage, dass die Kaution 3 bis 21 Werktage blockiert bleibt, ist nicht belegt. |
| `d5fb8c9586bba14c7d5c` | luecke | **neu** | 8 € in Zeile 57 gekennzeichnet · 15 € in Zeile 57 gekennzeichnet | Preisangaben für Zusatzfahrer (8 €–15 € pro Tag) fehlen einer fundierten Quelle. |
| `dc6c6317742d5982ffa4` | luecke | **neu** | 900 € in Zeile 5 gekennzeichnet · 2.500 € in Zeile 5 gekennzeichnet | Keine Quelle belegt die genannte Kautionshöhe von 900 € bis 2.500 € bei Mietwagen. |

### `7bcf175b7cea3864945f`

**Befund:** Angaben zur Selbstbeteiligung von 900 € bis 1.500 € sind nicht durch die Quelle gestützt.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 5: 900 € – gekennzeichnet („modellwert“)
- Heute in Zeile 25: 1.500 € – gekennzeichnet („beispielwert“)

### `86eddc83fca5e493c162`

**Befund:** Die Aussage, dass die Kaution 3 bis 21 Werktage blockiert bleibt, ist nicht belegt.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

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

## `2026-08-24-mehr-freiheit-durch-verzicht-clevere-frugalismus-tipps`

- Offene Live-Befunde: **3**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `3fe383f6d452737f66f2` | praezision | 2026-11-04 · 1. Entscheidung | nicht mehr im Text: 350 € · 600 € in Zeile 143 gekennzeichnet | Die im Teaser und Text genannten monatlichen Ersparnisse von 350 € bis 600 € werden als Marktfakten ohne Quellenbeleg… |
| `7bba759bbb4ca14c7f35` | luecke | 2026-11-04 · 1. Entscheidung | 14,9 % in Zeile 200 ohne Kennzeichnung | Der Ratgeber empfiehlt Tarifwechsel bei Energie zur Kostensenkung, verschweigt aber den aktuellen Markttrend massiv s… |
| `e8e32a383b6f803cc8d4` | veraltet | 2026-11-04 · 1. Entscheidung | 2,8 % in Zeile 115 ohne Kennzeichnung · 0,5 % in Zeile 108 ohne Kennzeichnung · 1,5 % in Zeile 23 gekennzeichnet | Die Einschätzung zur Inflation ist unpräzise: Die aktuelle Inflationsrate liegt laut Destatis bei +2,8 % (Oktober 202… |

### `3fe383f6d452737f66f2`

**Befund:** Die im Teaser und Text genannten monatlichen Ersparnisse von 350 € bis 600 € werden als Marktfakten ohne Quellenbeleg oder methodische Herleitung (z. B. Referenzhaushalt des Statistischen Bundesamtes) angeführt.

**Frühere Entscheidung (2026-11-04):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 04.11.2026)

> Ersparnis-Spanne 350–600 € als Beispielhaushalt-Rechnung gekennzeichnet; Energiepreis-Kontext ergänzt; Inflations-/Tagesgeld-Einordnung auf Destatis Oktober 2026 (+2,8 %) aktualisiert.

- Im heutigen Text nicht mehr vorhanden: 350 €
- Heute in Zeile 143: 600 € – gekennzeichnet („beispielwert“)

### `7bba759bbb4ca14c7f35`

**Befund:** Der Ratgeber empfiehlt Tarifwechsel bei Energie zur Kostensenkung, verschweigt aber den aktuellen Markttrend massiv steigender Energiepreise (+14,9 %), was die Kalkulation der 50-Prozent-Fixkostenquote gefährdet.

**Frühere Entscheidung (2026-11-04):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 04.11.2026)

> Ersparnis-Spanne 350–600 € als Beispielhaushalt-Rechnung gekennzeichnet; Energiepreis-Kontext ergänzt; Inflations-/Tagesgeld-Einordnung auf Destatis Oktober 2026 (+2,8 %) aktualisiert.

- Heute in Zeile 200: 14,9 % – **ohne** Kennzeichnung

### `e8e32a383b6f803cc8d4`

**Befund:** Die Einschätzung zur Inflation ist unpräzise: Die aktuelle Inflationsrate liegt laut Destatis bei +2,8 % (Oktober 2026), wodurch die genannten Tagesgeldzinsen von 0,5 % bis 1,5 % den Wertverlust deutlich weniger ausgleichen als suggeriert.

**Frühere Entscheidung (2026-11-04):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 04.11.2026)

> Ersparnis-Spanne 350–600 € als Beispielhaushalt-Rechnung gekennzeichnet; Energiepreis-Kontext ergänzt; Inflations-/Tagesgeld-Einordnung auf Destatis Oktober 2026 (+2,8 %) aktualisiert.

- Heute in Zeile 115: 2,8 % – **ohne** Kennzeichnung
- Heute in Zeile 108: 0,5 % – **ohne** Kennzeichnung
- Heute in Zeile 23: 1,5 % – gekennzeichnet („beispielwert“)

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

- Offene Live-Befunde: **5**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `0b4755213f0c38321710` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Behauptung 'kein üblicher Wechselgewinn' ohne Daten |
| `3e0c5fa74179e97866b8` | luecke | **neu** | 9,99 € in Zeile 31 gekennzeichnet | Preisangabe 9,99 € monatlich ohne Quelle |
| `ae90ebae2842ff9f97f1` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Aussage über Downloadwert vs Gesprächsqualität ohne Beleg |
| `b2611d9120121d0ad785` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Empfehlung, nicht den günstigsten Tarif zu wählen, fehlt Beleg |
| `fcb8168c18bd423c5180` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Unterschiedliche Aufgaben von 2‑Jahres‑ vs monatlich kündbarem Vertrag ohne Beleg |

### `0b4755213f0c38321710`

**Befund:** Behauptung 'kein üblicher Wechselgewinn' ohne Daten

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `3e0c5fa74179e97866b8`

**Befund:** Preisangabe 9,99 € monatlich ohne Quelle

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 31: 9,99 € – gekennzeichnet („modellrechnung“)

### `ae90ebae2842ff9f97f1`

**Befund:** Aussage über Downloadwert vs Gesprächsqualität ohne Beleg

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `b2611d9120121d0ad785`

**Befund:** Empfehlung, nicht den günstigsten Tarif zu wählen, fehlt Beleg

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

- Offene Live-Befunde: **11**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `14a502160c6c539cc949` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Bei Kostensteigerungen wird nur zur Nachfrage geraten; aktuelle Urteile zeigen jedoch, dass Preiserhöhungen (wie bei… |
| `278d89267d9122a1e9d8` | luecke | 2026-11-11 · 2. Entscheidung | kein Wert genannt (Aussage/Präzision) | Angaben zu gesetzlichen Vorgaben für Warmwassertemperaturen zur Vermeidung von Legionellen werden nicht durch die ber… |
| `450c3aa629342062825e` | luecke | 2026-11-11 · 2. Entscheidung | kein Wert genannt (Aussage/Präzision) | Die Aussage, dass Warmwasser der zweitgrößte Kostenposten im Haushalt ist, wird nicht durch eine der bereitgestellten… |
| `6f15e221c937801bf8c6` | luecke | **neu** | nicht mehr im Text: 49 % | Der Ratgeber rät zur Nutzung des eigenen Tarifs für Berechnungen, lässt aber die laut vzbv für 49 % der Haushalte unk… |
| `7601167c9f3560093fb0` | luecke | 2026-11-11 · 2. Entscheidung | kein Wert genannt (Aussage/Präzision) | Die Behauptung, dass Warmwasser in der Heizkostenabrechnung üblicherweise als eigener Block ausgewiesen wird, fehlt e… |
| `7efbcd7a4275fe1577bb` | luecke | 2026-11-11 · 2. Entscheidung | kein Wert genannt (Aussage/Präzision) | Verweise auf die Verbraucherzentrale (Tipps zum Heizkosten sparen, Heizung optimieren) können nicht mit den angegeben… |
| `955e7ce750cd60cbfb4c` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Die Annahme einer stabilen Tarifbasis ist riskant, da Anbieter trotz langjähriger Preisgarantien die Belieferung kurz… |
| `971a719f94ca492f640e` | luecke | 2026-11-11 · 2. Entscheidung | 0,30 € in Zeile 53 gekennzeichnet | Der Preis von 0,30 € pro Kilowattstunde in der Modellrechnung ist nicht mit einer Quelle belegt. |
| `9bb3978a2857df956e0c` | luecke | **neu** | nicht mehr im Text: 49 % | Die Aufforderung zur Nutzung des eigenen Tarifs ignoriert, dass 49 % der Haushalte den Unterschied zwischen teurer Gr… |
| `cb5a134476563731ba2f` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Die Kalkulation mit dem eigenen Tarif ist unpräzise, da Marktdaten zeigen, dass Preiserhöhungen (z. B. ExtraEnergie)… |
| `f34a58e7513ee2b08339` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Die Verlässlichkeit von Tarifen mit Preisgarantien ist aktuell eingeschränkt, da Anbieter wie grüüün die Belieferung… |

### `14a502160c6c539cc949`

**Befund:** Bei Kostensteigerungen wird nur zur Nachfrage geraten; aktuelle Urteile zeigen jedoch, dass Preiserhöhungen (wie bei ExtraEnergie) unzulässig sein können und rechtlich angefochten werden sollten.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `278d89267d9122a1e9d8`

**Befund:** Angaben zu gesetzlichen Vorgaben für Warmwassertemperaturen zur Vermeidung von Legionellen werden nicht durch die bereitgestellten Quellen gestützt.

**Frühere Entscheidung (2026-11-11):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 11.11.2026)

> Die gesetzlichen Werte stehen heute mit Quelle im Abschnitt „Was Legionellen mit der Temperatur machen“: „Die Verbraucherzentrale nennt in ihrem Ratgeber Kosten für Warmwasser senken die maßgeblichen Werte: Im gesamten Warmwasser-Leitungssystem sollen mindestens 55 °C herrschen … In Speichern mit mehr als 400 Litern muss das Wasser am Speicherausgang gemäß Trinkwasserverordnung immer mindestens 60 °C erreichen … Prüfe die Einstellung deshalb alle drei Monate.“

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `450c3aa629342062825e`

**Befund:** Die Aussage, dass Warmwasser der zweitgrößte Kostenposten im Haushalt ist, wird nicht durch eine der bereitgestellten Quellen belegt.

**Frühere Entscheidung (2026-11-11):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 11.11.2026)

> Am heutigen Text geprüft (SHA-256 e30b40915c72): Die verlangte Quelle steht im Abschnitt „(Einleitung)“ inline – „Über das Jahr kommt viel zusammen: [co2online](https://www.co2online.de/energie-sparen/) beziffert die Wassererwärmung auf rund 16 Prozent des gesamten Haushalts-Energieverbrauchs,“. Der Befund trifft die heutige Fassung damit nicht mehr.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `6f15e221c937801bf8c6`

**Befund:** Der Ratgeber rät zur Nutzung des eigenen Tarifs für Berechnungen, lässt aber die laut vzbv für 49 % der Haushalte unklare Unterscheidung zwischen Grundversorgung und Sonderverträgen aus.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Im heutigen Text nicht mehr vorhanden: 49 %

### `7601167c9f3560093fb0`

**Befund:** Die Behauptung, dass Warmwasser in der Heizkostenabrechnung üblicherweise als eigener Block ausgewiesen wird, fehlt eine Quellenangabe.

**Frühere Entscheidung (2026-11-11):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 11.11.2026)

> Die Pflicht zur Kostentrennung ist mit der Verordnung belegt: „Bei zentraler Versorgung ist diese Trennung vorgeschrieben: [§ 9 Heizkostenverordnung] verlangt, die gemeinsam entstandenen Kosten einer verbundenen Anlage zu trennen“; § 9 Heizkostenverordnung steht zusätzlich in den Quellen.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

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

**Frühere Entscheidung (2026-11-11):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 11.11.2026)

> Am heutigen Text geprüft (SHA-256 e30b40915c72): Die verlangte Quelle steht im Abschnitt „Modellrechnung: vier Personen, ein Jahr“ inline – „Zum Vergleich: Der [BDEW](https://www.bdew.de/service/daten-und-grafiken/bdew-strompreisanalyse/) nennt für Haushaltsstrom im Oktober 2026 durchschnittlich 37,3 Cent je kWh.“. Der Befund trifft die heutige Fassung damit nicht mehr.

- Heute in Zeile 53: 0,30 € – gekennzeichnet („rechenannahme“)

### `9bb3978a2857df956e0c`

**Befund:** Die Aufforderung zur Nutzung des eigenen Tarifs ignoriert, dass 49 % der Haushalte den Unterschied zwischen teurer Grundversorgung und Sonderverträgen nicht kennen.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Im heutigen Text nicht mehr vorhanden: 49 %

### `cb5a134476563731ba2f`

**Befund:** Die Kalkulation mit dem eigenen Tarif ist unpräzise, da Marktdaten zeigen, dass Preiserhöhungen (z. B. ExtraEnergie) oft unzulässig sind und die Rechenbasis verfälschen.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `f34a58e7513ee2b08339`

**Befund:** Die Verlässlichkeit von Tarifen mit Preisgarantien ist aktuell eingeschränkt, da Anbieter wie grüüün die Belieferung trotz langfristiger Zusagen eingestellt haben.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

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
| `16b3b8584ff802803aa9` | luecke | 2026-11-11 · 2. Entscheidung | kein Wert genannt (Aussage/Präzision) | Angaben zum Fremdwährungsentgelt von „fast zwei Prozent“ bei Zahlungen in fremder Währung fehlen jede belegbare Refer… |
| `7ff042b6fe804cdf101b` | praezision | 2026-11-11 · 2. Entscheidung | kein Wert genannt (Aussage/Präzision) | Formulierungen wie „einige Anbieter ohne Auslandsgebühr gehören zu den besten Karten für Reisen“ sind pauschal und oh… |
| `bec83c4b814183fa1086` | luecke | 2026-11-11 · 2. Entscheidung | kein Wert genannt (Aussage/Präzision) | Die Aussage, dass die kostenlose Sperr‑Notrufnummer 116 für alle Karten in Deutschland gilt, wird nicht durch eine Qu… |
| `f9aff86b6eba71b153a6` | luecke | 2026-11-11 · 2. Entscheidung | 12 % in Zeile 147 ohne Kennzeichnung · 20 % in Zeile 9 ohne Kennzeichnung | Die Angabe, dass Sollzinsen bei Teilzahlung zwischen 12 % und 20 % liegen, ist nicht mit einer Quelle belegt. |
| `fed9215b770ea4879eda` | luecke | 2026-11-11 · 2. Entscheidung | kein Wert genannt (Aussage/Präzision) | Die Behauptung, dass eine gute Kreditkarte im Jahr nichts kostet (keine Jahres‑ und keine Fremdwährungsgebühr), wird… |

### `16b3b8584ff802803aa9`

**Befund:** Angaben zum Fremdwährungsentgelt von „fast zwei Prozent“ bei Zahlungen in fremder Währung fehlen jede belegbare Referenz.

**Frühere Entscheidung (2026-11-11):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 11.11.2026)

> Die unbelegte Spanne „fast zwei Prozent“ ist weg. Der Einstieg nennt sie nur noch als Größe im gekennzeichneten Modellfall („Für viele ist die Kreditkarte eine unsichtbare Gebührenquelle im Modellfall. Zwölf Euro im Jahr hier, zwei Prozent im Ausland dort.“); die Entscheidungskriterien stehen ohne Prozentsatz in der Liste.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `7ff042b6fe804cdf101b`

**Befund:** Formulierungen wie „einige Anbieter ohne Auslandsgebühr gehören zu den besten Karten für Reisen“ sind pauschal und ohne messbare Daten unpräzise.

**Frühere Entscheidung (2026-11-11):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 11.11.2026)

> Der Superlativ ist abgeschwächt: „Anbieter ohne Auslandsgebühr gibt es einige. Für Reisende sind sie deshalb einen genauen Blick wert.“ Eine Rangfolge behauptet der Text nicht mehr.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `bec83c4b814183fa1086`

**Befund:** Die Aussage, dass die kostenlose Sperr‑Notrufnummer 116 für alle Karten in Deutschland gilt, wird nicht durch eine Quelle gestützt.

**Frühere Entscheidung (2026-11-11):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 11.11.2026)

> Am heutigen Text geprüft (SHA-256 a24a9546d5e8): Die Zahl steht weiterhin im Artikel, ist aber ausdrücklich als Modell-/Beispielwert gekennzeichnet: „Die Sperr-Notrufnummer [116 116](https://www.sperr-notruf.de/) sperrt Karten rund um die Uhr; aus dem deutschen Festnetz ist der Anruf kostenlos.“. Beanstandet war die Zahl OHNE Kennzeichnung; das trifft nicht mehr zu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `f9aff86b6eba71b153a6`

**Befund:** Die Angabe, dass Sollzinsen bei Teilzahlung zwischen 12 % und 20 % liegen, ist nicht mit einer Quelle belegt.

**Frühere Entscheidung (2026-11-11):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 11.11.2026)

> Die Spanne „12 % bis 20 %“ steht nicht mehr im Artikel; die Passage sagt jetzt „Die Sollzinsen stehen im Preisverzeichnis und sind in der Regel hoch“ und verweist damit auf die individuelle Vertragsunterlage statt auf eine unbelegte Marktspanne.

- Heute in Zeile 147: 12 % – **ohne** Kennzeichnung
- Heute in Zeile 9: 20 % – **ohne** Kennzeichnung

### `fed9215b770ea4879eda`

**Befund:** Die Behauptung, dass eine gute Kreditkarte im Jahr nichts kostet (keine Jahres‑ und keine Fremdwährungsgebühr), wird ohne jegliche Quelle angegeben.

**Frühere Entscheidung (2026-11-11):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 11.11.2026)

> Die Pauschalaussage ist entschärft: „Eine gute Kreditkarte kann im Jahr ohne Jahresgebühr auskommen und außerhalb Europas ohne Zusatzentgelt funktionieren – der Preis sitzt im Fremdwährungsentgelt und in der Teilzahlung.“ Die Kurzantwort sagt „kann dich im Jahr nichts kosten: Es gibt Karten ohne …“.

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
| `1e06a96f6f71e104ce0b` | praezision | 2026-11-11 · 3. Entscheidung | 0,4 % in Zeile 44 ohne Kennzeichnung | Während Meal Prep als großer Sparhebel betont wird, zeigt die Marktlage für Nahrungsmittel eine moderate Teuerung von… |
| `81c6a707139046b83ccd` | luecke | 2026-11-11 · 3. Entscheidung | 14,9 % in Zeile 44 ohne Kennzeichnung | Der Ratgeber empfiehlt die Revision von Fixkosten, lässt aber die drastische Preissteigerung bei Energie von +14,9 %… |
| `8cc00288af8a1f2b02d8` | veraltet | 2026-11-11 · 3. Entscheidung | 2,8 % in Zeile 44 ohne Kennzeichnung | Die Budget-Tipps berücksichtigen nicht die aktuelle Inflationsrate von 2,8 % (Stand Oktober 2026), was die Kaufkraft-… |

### `1e06a96f6f71e104ce0b`

**Befund:** Während Meal Prep als großer Sparhebel betont wird, zeigt die Marktlage für Nahrungsmittel eine moderate Teuerung von nur 0,4 %, was die Priorisierung der Sparbemühungen relativiert.

**Frühere Entscheidung (2026-11-11):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 11.11.2026)

> Die Priorisierung ist relativiert: „Hinweis zum Stand der Preise: Nach dem Indexstand des Statistischen Bundesamts lagen Nahrungsmittel im Oktober 2026 um +0,4 % über dem Niveau des Vorjahresmonats. Die Beispiele sind Orientierungswerte“ – mit eigener Quellenzeile darunter. Die Meal-Prep-Empfehlung steht damit neben dem belegten Preisfeld.

- Heute in Zeile 44: 0,4 % – **ohne** Kennzeichnung

### `81c6a707139046b83ccd`

**Befund:** Der Ratgeber empfiehlt die Revision von Fixkosten, lässt aber die drastische Preissteigerung bei Energie von +14,9 % unerwähnt, die ein wesentlicher Treiber der Haushaltsausgaben ist.

**Frühere Entscheidung (2026-11-11):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 11.11.2026)

> Am heutigen Text geprüft (SHA-256 5708f03841d4): Die verlangte Quelle steht im Abschnitt „Warum diese Frugalismus-Tipps dein Mindset verändern“ inline – „**Hinweis zum Stand der Preise:** Im Oktober 2026 lagen die Verbraucherpreise um **+2,8 %** über dem Vorjahr, Energie um **+14,9 %** und Nahrungsmittel um **+0,4 %** ([Statistische“. Der Befund trifft die heutige Fassung damit nicht mehr.

- Heute in Zeile 44: 14,9 % – **ohne** Kennzeichnung

### `8cc00288af8a1f2b02d8`

**Befund:** Die Budget-Tipps berücksichtigen nicht die aktuelle Inflationsrate von 2,8 % (Stand Oktober 2026), was die Kaufkraft-Annahmen im Haushaltsbuch beeinflusst.

**Frühere Entscheidung (2026-11-11):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 11.11.2026)

> Am heutigen Text geprüft (SHA-256 5708f03841d4): Die verlangte Quelle steht im Abschnitt „Warum diese Frugalismus-Tipps dein Mindset verändern“ inline – „**Hinweis zum Stand der Preise:** Im Oktober 2026 lagen die Verbraucherpreise um **+2,8 %** über dem Vorjahr, Energie um **+14,9 %** und Nahrungsmittel um **+0,4 %** ([Statistische“. Der Befund trifft die heutige Fassung damit nicht mehr.

- Heute in Zeile 44: 2,8 % – **ohne** Kennzeichnung

## `2026-09-07-heizkosten-senken-mit-diesen-strategien-sparst-du-sofort`

- Offene Live-Befunde: **4**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `3a607c5a8d1ea38f6b9c` | luecke | **neu** | 6 % in Zeile 19 ohne Kennzeichnung | Die Verbraucherzentrale nennt rund 6 % weniger Heizenergie pro Grad als Faustwert im Modellfall. |
| `3f0a88ede9d44ee910cb` | luecke | 2026-11-23 · 2. Entscheidung | kein Wert genannt (Aussage/Präzision) | Es fehlt der Hinweis auf das offizielle Beschwerdeportal der Bundesnetzagentur, über das Verbraucher Probleme mit Anb… |
| `51e259fd2d8582e774f7` | luecke | 2026-11-23 · 2. Entscheidung | kein Wert genannt (Aussage/Präzision) | Der Ratgeber versäumt es, bei der Tarifprüfung auf die behördlichen Schlichtungsverfahren hinzuweisen, die Verbrauche… |
| `55f8eeedc587cf0895ee` | luecke | 2026-11-23 · 2. Entscheidung | kein Wert genannt (Aussage/Präzision) | Der Artikel erwähnt keine behördlichen Informationsquellen wie das Verbraucher-Radar, das Transparenz über den Energi… |

### `3a607c5a8d1ea38f6b9c`

**Befund:** Die Verbraucherzentrale nennt rund 6 % weniger Heizenergie pro Grad als Faustwert im Modellfall.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 19: 6 % – **ohne** Kennzeichnung

### `3f0a88ede9d44ee910cb`

**Befund:** Es fehlt der Hinweis auf das offizielle Beschwerdeportal der Bundesnetzagentur, über das Verbraucher Probleme mit Anbietern direkt melden können.

**Frühere Entscheidung (2026-11-23):** Frank Hartung (Betreiber-Freigabe über Arena-Session, 23.11.2026)

> Volltext am 23.11.2026 geprüft & ergänzt (Welle 1): Der Verbraucherservice Energie der Bundesnetzagentur für Anfragen und Beschwerden ist im Artikel explizit genannt.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `51e259fd2d8582e774f7`

**Befund:** Der Ratgeber versäumt es, bei der Tarifprüfung auf die behördlichen Schlichtungsverfahren hinzuweisen, die Verbrauchern bei Streitigkeiten mit Energieversorgern zur Verfügung stehen.

**Frühere Entscheidung (2026-11-23):** Frank Hartung (Betreiber-Freigabe über Arena-Session, 23.11.2026)

> Volltext am 23.11.2026 geprüft (Welle 1): Die kostenfreie Schlichtungsstelle Energie ist im heutigen Text direkt verlinkt.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `55f8eeedc587cf0895ee`

**Befund:** Der Artikel erwähnt keine behördlichen Informationsquellen wie das Verbraucher-Radar, das Transparenz über den Energiemarkt und Verbraucherschutzthemen bietet.

**Frühere Entscheidung (2026-11-23):** Frank Hartung (Betreiber-Freigabe über Arena-Session, 23.11.2026)

> Volltext am 23.11.2026 geprüft (Welle 1): Behördliche Markttransparenzquellen der Bundesnetzagentur (Preisübersichten für Haushaltskunden und SMARD) sind direkt verlinkt.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-09-09-notgroschen-die-wahrheit-ueber-das-finanzielle-polster`

- Offene Live-Befunde: **2**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `009906e47bcc8265b36a` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Angestellte reichen oft drei bis sechs Monatsausgaben als Sicherheit |
| `e0293a43782c64955b27` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Selbstständige sollten sechs‑ bis zwölf‑Monats‑Ausgaben als Reserve planen |

### `009906e47bcc8265b36a`

**Befund:** Angestellte reichen oft drei bis sechs Monatsausgaben als Sicherheit

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `e0293a43782c64955b27`

**Befund:** Selbstständige sollten sechs‑ bis zwölf‑Monats‑Ausgaben als Reserve planen

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-09-11-5-einfache-frugalismus-tricks-fuer-den-alltag`

- Offene Live-Befunde: **3**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `5a1bf10697f58e5fe14a` | luecke | 2026-11-11 · 3. Entscheidung | 14,9 % in Zeile 36 ohne Kennzeichnung | Der Ratgeber nennt Sparbeispiele für Heizkosten, lässt aber die aktuelle Preissteigerung bei Energie von +14,9 % (Sta… |
| `e48f9237cff6397c49a6` | praezision | 2026-11-11 · 3. Entscheidung | 200 € in Zeile 7 gekennzeichnet · 2,8 % in Zeile 9 gekennzeichnet | Die in Aussicht gestellten Ersparnisse von bis zu 200 € werden nicht ins Verhältnis zur aktuellen Inflationsrate von… |
| `f6de6b078d49f9d42e0e` | praezision | 2026-11-11 · 3. Entscheidung | 0,4 % in Zeile 38 ohne Kennzeichnung | Beim Fokus auf Lebensmittelplanung fehlt der Hinweis auf die vergleichsweise moderate Preissteigerung von +0,4 % bei… |

### `5a1bf10697f58e5fe14a`

**Befund:** Der Ratgeber nennt Sparbeispiele für Heizkosten, lässt aber die aktuelle Preissteigerung bei Energie von +14,9 % (Stand Oktober 2026) unerwähnt, die den finanziellen Druck auf Haushalte massiv erhöht.

**Frühere Entscheidung (2026-11-11):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 11.11.2026)

> Am heutigen Text geprüft (SHA-256 86d47ae20559): Die verlangte Quelle steht im Abschnitt „(Einleitung)“ inline – „**Damit du die Summe richtig einordnest:** Die Inflationsrate lag im Oktober 2026 bei **+2,8 %** ([Statistisches Bundesamt](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verb“. Der Befund trifft die heutige Fassung damit nicht mehr.

- Heute in Zeile 36: 14,9 % – **ohne** Kennzeichnung

### `e48f9237cff6397c49a6`

**Befund:** Die in Aussicht gestellten Ersparnisse von bis zu 200 € werden nicht ins Verhältnis zur aktuellen Inflationsrate von +2,8 % gesetzt, welche die reale Kaufkraft des gesparten Geldes mindert.

**Frühere Entscheidung (2026-11-11):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 11.11.2026)

> Am heutigen Text geprüft (SHA-256 86d47ae20559): Die verlangte Quelle steht inline: „**Damit du die Summe richtig einordnest:** Die Inflationsrate lag im Oktober 2026 bei **+2,8 %** ([Statistisches Bundesamt](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpre“. Die Aussage ist an der Fundstelle belegt; der Befund trifft die heutige Fassung nicht mehr.

- Heute in Zeile 7: 200 € – gekennzeichnet („modellwert“)
- Heute in Zeile 9: 2,8 % – gekennzeichnet („modellrechnung“)

### `f6de6b078d49f9d42e0e`

**Befund:** Beim Fokus auf Lebensmittelplanung fehlt der Hinweis auf die vergleichsweise moderate Preissteigerung von +0,4 % bei Nahrungsmitteln, was diesen Hebel gegenüber den stark steigenden Energiekosten relativiert.

**Frühere Entscheidung (2026-11-11):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 11.11.2026)

> Am heutigen Text geprüft (SHA-256 86d47ae20559): Die verlangte Quelle steht im Abschnitt „(Einleitung)“ inline – „**Damit du die Summe richtig einordnest:** Die Inflationsrate lag im Oktober 2026 bei **+2,8 %** ([Statistisches Bundesamt](https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verb“. Der Befund trifft die heutige Fassung damit nicht mehr.

- Heute in Zeile 38: 0,4 % – **ohne** Kennzeichnung

## `2026-09-11-50-30-20-regel-beherrsche-dein-budget-im-jahr-2026`

- Offene Live-Befunde: **2**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `6cb2229c5eb83b02da23` | veraltet | 2026-11-11 · 4. Entscheidung | 140 € in Zeile 104 gekennzeichnet · 14,9 % in Zeile 96 ohne Kennzeichnung | Die Kalkulation der Fixkosten (Energie 140 €) und die Empfehlung zur Senkung der Kosten ignorieren den aktuellen Mark… |
| `f00055a1cb65ee22165f` | luecke | 2026-11-11 · 4. Entscheidung | 2,8 % in Zeile 82 ohne Kennzeichnung · 0,4 % in Zeile 98 ohne Kennzeichnung | Der Ratgeber verspricht eine 'planbare' Budgetierung, lässt aber die aktuelle Inflationsrate von 2,8 % unerwähnt, die… |

### `6cb2229c5eb83b02da23`

**Befund:** Die Kalkulation der Fixkosten (Energie 140 €) und die Empfehlung zur Senkung der Kosten ignorieren den aktuellen Markttrend massiv steigender Energiepreise (+14,9 %), was die 50-Prozent-Quote für notwendige Ausgaben gefährdet.

**Frühere Entscheidung (2026-11-11):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 11.11.2026)

> Am heutigen Text geprüft (SHA-256 b085bf3a0f5a): Die verlangte Quelle steht im Abschnitt „Preisänderungen im Budget berücksichtigen“ inline – „Die Oktober-Schätzung von [Destatis](https://www.destatis.de/DE/Presse/Pressemitteilungen/2026/10/PD26_382_611.html) vom 30.10.2026 zeigt 2,8 Prozent Inflation.“. Der Befund trifft die heutige Fassung damit nicht mehr.

- Heute in Zeile 104: 140 € – gekennzeichnet („modellrechnung“)
- Heute in Zeile 96: 14,9 % – **ohne** Kennzeichnung

### `f00055a1cb65ee22165f`

**Befund:** Der Ratgeber verspricht eine 'planbare' Budgetierung, lässt aber die aktuelle Inflationsrate von 2,8 % unerwähnt, die insbesondere den Block der notwendigen Ausgaben (Nahrungsmittel +0,4 %) dynamisch belastet.

**Frühere Entscheidung (2026-11-11):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 11.11.2026)

> Am heutigen Text geprüft (SHA-256 b085bf3a0f5a): Die verlangte Quelle steht im Abschnitt „Preisänderungen im Budget berücksichtigen“ inline – „Die Oktober-Schätzung von [Destatis](https://www.destatis.de/DE/Presse/Pressemitteilungen/2026/10/PD26_382_611.html) vom 30.10.2026 zeigt 2,8 Prozent Inflation.“. Der Befund trifft die heutige Fassung damit nicht mehr.

- Heute in Zeile 82: 2,8 % – **ohne** Kennzeichnung
- Heute in Zeile 98: 0,4 % – **ohne** Kennzeichnung

## `2026-09-11-guenstig-durch-den-winter-heizungs-check-im-spaetsommer`

- Offene Live-Befunde: **3**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `045ff990e44a7035e9a0` | luecke | 2026-11-23 · 2. Entscheidung | kein Wert genannt (Aussage/Präzision) | Es fehlt der Hinweis auf die behördliche Anlaufstelle für Anfragen und Beschwerden im Bereich Energie, die über die r… |
| `8919c2d1145af782d17a` | luecke | 2026-11-23 · 2. Entscheidung | kein Wert genannt (Aussage/Präzision) | Der Ratgeber empfiehlt Tarifvergleiche und Mängelmeldungen, lässt aber den für den Energiemarkt relevanten Regulierun… |
| `c39938841291b1e9e140` | praezision | 2026-11-23 · 2. Entscheidung | kein Wert genannt (Aussage/Präzision) | Die Markttransparenz und der Verbraucherschutz im Energiesektor werden durch das 'Verbraucher-Radar' der Bundesnetzag… |

### `045ff990e44a7035e9a0`

**Befund:** Es fehlt der Hinweis auf die behördliche Anlaufstelle für Anfragen und Beschwerden im Bereich Energie, die über die rein zivilrechtliche Meldung beim Vermieter hinausgeht.

**Frühere Entscheidung (2026-11-23):** Frank Hartung (Betreiber-Freigabe über Arena-Session, 23.11.2026)

> Volltext am 23.11.2026 geprüft (Welle 1): Der Verbraucherservice der Bundesnetzagentur für Anfragen und Beschwerden ist im heutigen Text explizit genannt.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `8919c2d1145af782d17a`

**Befund:** Der Ratgeber empfiehlt Tarifvergleiche und Mängelmeldungen, lässt aber den für den Energiemarkt relevanten Regulierungsrahmen für den Verbraucherschutz (Schlichtungsverfahren) unerwähnt.

**Frühere Entscheidung (2026-11-23):** Frank Hartung (Betreiber-Freigabe über Arena-Session, 23.11.2026)

> Volltext am 23.11.2026 geprüft (Welle 1): Die kostenfreie Schlichtungsstelle Energie ist im heutigen Text direkt verlinkt.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `c39938841291b1e9e140`

**Befund:** Die Markttransparenz und der Verbraucherschutz im Energiesektor werden durch das 'Verbraucher-Radar' der Bundesnetzagentur statistisch erfasst; dieser Kontext fehlt bei der Einordnung von Marktdaten.

**Frühere Entscheidung (2026-11-23):** Frank Hartung (Betreiber-Freigabe über Arena-Session, 23.11.2026)

> Volltext am 23.11.2026 geprüft (Welle 1): Behördliche Marktdaten der Bundesnetzagentur (SMARD) sind im heutigen Text direkt als Einordnungsquelle verlinkt.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-09-11-standby-kosten-reduzieren-so-entlarvst-du-stromfresser`

- Offene Live-Befunde: **5**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `7a87eaaa2b863ba8cc46` | luecke | 2026-11-11 · 1. Entscheidung | kein Wert genannt (Aussage/Präzision) | Ein relevanter regulatorischer Rahmen (z. B. Vorgaben der Bundesnetzagentur oder BDEW) wird nicht genannt, obwohl die… |
| `9d67a5e6bd11212c7c1e` | praezision | 2026-11-11 · 1. Entscheidung | kein Wert genannt (Aussage/Präzision) | Die Aussage, dass bestimmte Gerätegruppen (TV‑Ecke, Homeoffice, alte Audio‑Technik) zuerst zu senken „lohnt“, wird oh… |
| `a54abc1cad73d20fb689` | luecke | 2026-11-11 · 1. Entscheidung | 32 € in Zeile 29 ohne Kennzeichnung | Die konkreten Jahreskosten (z. B. 32 € für 10 W Standby) beruhen auf dem nicht belegten Strompreis und werden nicht a… |
| `a7d1cf6485921e117919` | luecke | 2026-11-11 · 1. Entscheidung | 37,3 Cent in Zeile 51 gekennzeichnet | Der angegebene durchschnittliche Strompreis von 37,3 Cent/kWh (BDEW‑Schnitt) wird ohne Quellenangabe genannt. |
| `a7f69a854430d62a4a3e` | luecke | 2026-11-11 · 1. Entscheidung | kein Wert genannt (Aussage/Präzision) | Die Empfehlung, dass ein günstigerer Arbeitspreis der zweite wichtigste Hebel sei, fehlt jede Quelle oder regulatoris… |

### `7a87eaaa2b863ba8cc46`

**Befund:** Ein relevanter regulatorischer Rahmen (z. B. Vorgaben der Bundesnetzagentur oder BDEW) wird nicht genannt, obwohl die Fundstelle darauf hinweist, dass solche Vorgaben existieren.

**Frühere Entscheidung (2026-11-11):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 11.11.2026)

> Der Rahmen ist jetzt benannt: „Für viele Standby-Zustände gelten strenge Grenzwerte der EU-Ökodesign-Verordnung. Netzwerk-Bereitschaft und aktive Komfortfunktionen können trotzdem mehr Strom ziehen.“ Preisgrundlage bleibt der inline belegte BDEW-Wert.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `9d67a5e6bd11212c7c1e`

**Befund:** Die Aussage, dass bestimmte Gerätegruppen (TV‑Ecke, Homeoffice, alte Audio‑Technik) zuerst zu senken „lohnt“, wird ohne messbare Daten oder Vergleichskriterien gemacht.

**Frühere Entscheidung (2026-11-11):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 11.11.2026)

> Die Reihenfolge ist keine Behauptung mehr, sondern folgt der Rechentabelle (1/5/10/20/30 Watt mit Jahresverbrauch und Kosten bei 0,37 €/kWh), samt Einordnung „Ein Ladegerät mit 0,1 Watt Leerlauf lohnt keine Mühe“. Der Leser kann die Gruppen selbst nachrechnen.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `a54abc1cad73d20fb689`

**Befund:** Die konkreten Jahreskosten (z. B. 32 € für 10 W Standby) beruhen auf dem nicht belegten Strompreis und werden nicht als Modellrechnung gekennzeichnet.

**Frühere Entscheidung (2026-11-11):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 11.11.2026)

> Die Rechnung ist als Modell gekennzeichnet: „10 Watt rund um die Uhr entsprechen 87,6 kWh und bei 0,37 €/kWh rund 32 € im Jahr (Rechenbeispiel)“, dazu die Tabelle mit dem Rechenweg. Der Preis ist Rechenwert mit BDEW-Beleg.

- Heute in Zeile 29: 32 € – **ohne** Kennzeichnung

### `a7d1cf6485921e117919`

**Befund:** Der angegebene durchschnittliche Strompreis von 37,3 Cent/kWh (BDEW‑Schnitt) wird ohne Quellenangabe genannt.

**Frühere Entscheidung (2026-11-11):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 11.11.2026)

> Am heutigen Text geprüft (SHA-256 0964b3927ad1): Die verlangte Quelle steht im Abschnitt „So rechnest du wenige Watt in Jahreskosten um“ inline – „Der BDEW-Schnitt von 37,3 Cent pro kWh{{< beleg kennzahl="bdew-haushaltsstrompreis" kurz="BDEW" >}} dient hier nur als Rechenwert.“. Der Befund trifft die heutige Fassung damit nicht mehr.

- Heute in Zeile 51: 37,3 Cent – gekennzeichnet („beispielwert“)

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

## `2026-09-20-gasrechnung-senken-so-bereitest-du-dich-im-spaetsommer-vor`

- Offene Live-Befunde: **8**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `0aa915539d57841e5014` | luecke | 2026-11-23 · 3. Entscheidung | kein Wert genannt (Aussage/Präzision) | Die Aussage, dass die Verbraucherzentrale empfiehlt, Boni im ersten Vergleich auszublenden, fehlt eine Quellenangabe. |
| `4f72f4588ad6b244e421` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Bei einer Zentralheizung im Mehrfamilienhaus läuft der Gasvertrag meist über den Vermieter oder die Eigentümer. |
| `5e1be48085014a836807` | luecke | 2026-11-23 · 3. Entscheidung | nicht mehr im Text: 11,93 Cent | Der angegebene BDEW‑Durchschnittspreis von 11,93 Cent/kWh für 2026 wird nicht belegt. |
| `6fdf31c3b68b6122bd0d` | praezision | 2026-11-23 · 3. Entscheidung | kein Wert genannt (Aussage/Präzision) | Die pauschale Formulierung, dass bei zentraler Heizung der Vermieter oder die Eigentümergemeinschaft den Anbieter wäh… |
| `ad92ffe623820d88fbed` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Laut Bundesnetzagentur muss eine Preisänderung klar angekündigt und begründet sein. |
| `ba5dce2d58340a2e130a` | luecke | **neu** | 18.000 kWh in Zeile 33 gekennzeichnet · 1 Cent in Zeile 33 gekennzeichnet · 180 € in Zeile 33 gekennzeichnet | Bei 18.000 kWh sind 1 Cent pro kWh bereits 180 € im Jahr; das ist ein Beispielwert. |
| `c27c182c615bd7ca3b78` | luecke | 2026-11-23 · 3. Entscheidung | kein Wert genannt (Aussage/Präzision) | Der Artikel behauptet, dass laut Bundesnetzagentur Preisänderungen klar angekündigt und begründet sein müssen, liefer… |
| `e1e40e9bbbdd109df86e` | luecke | 2026-12-01 · 4. Entscheidung | kein Wert genannt (Aussage/Präzision) | Es wird angegeben, dass bei einer Preisänderung in der Regel ein Sonderkündigungsrecht besteht, ohne dafür eine Quell… |

### `0aa915539d57841e5014`

**Befund:** Die Aussage, dass die Verbraucherzentrale empfiehlt, Boni im ersten Vergleich auszublenden, fehlt eine Quellenangabe.

**Frühere Entscheidung (2026-11-23):** Frank Hartung (Betreiber-Freigabe über Arena-Session, 23.11.2026)

> Volltext am 23.11.2026 geprüft (Welle 1): Der Hinweis zum Vergleich ohne Bonus und Einbeziehung von Verbraucherzentrale-Empfehlungen ist im heutigen Text sauber verknüpft.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `4f72f4588ad6b244e421`

**Befund:** Bei einer Zentralheizung im Mehrfamilienhaus läuft der Gasvertrag meist über den Vermieter oder die Eigentümer.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `5e1be48085014a836807`

**Befund:** Der angegebene BDEW‑Durchschnittspreis von 11,93 Cent/kWh für 2026 wird nicht belegt.

**Frühere Entscheidung (2026-11-23):** Frank Hartung (Betreiber-Freigabe über Arena-Session, 23.11.2026)

> Volltext am 23.11.2026 geprüft (Welle 1): Der alte Wert 11,93 Cent/kWh wurde entfernt; der Text verlinkt stattdessen direkt auf die BDEW-Gaspreisanalyse Herbst 2026.

- Im heutigen Text nicht mehr vorhanden: 11,93 Cent

### `6fdf31c3b68b6122bd0d`

**Befund:** Die pauschale Formulierung, dass bei zentraler Heizung der Vermieter oder die Eigentümergemeinschaft den Anbieter wählt, ist zu ungenau und nicht belegt.

**Frühere Entscheidung (2026-11-23):** Frank Hartung (Betreiber-Freigabe über Arena-Session, 23.11.2026)

> Volltext am 23.11.2026 geprüft (Welle 1): Der Abschnitt differenziert heute klar zwischen eigenem Gasliefervertrag und Zentralheizung ('in der Regel Vermieter oder Eigentümergemeinschaft').

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `ad92ffe623820d88fbed`

**Befund:** Laut Bundesnetzagentur muss eine Preisänderung klar angekündigt und begründet sein.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `ba5dce2d58340a2e130a`

**Befund:** Bei 18.000 kWh sind 1 Cent pro kWh bereits 180 € im Jahr; das ist ein Beispielwert.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 33: 18.000 kWh – gekennzeichnet („beispielwert“)
- Heute in Zeile 33: 1 Cent – gekennzeichnet („beispielwert“)
- Heute in Zeile 33: 180 € – gekennzeichnet („beispielwert“)

### `c27c182c615bd7ca3b78`

**Befund:** Der Artikel behauptet, dass laut Bundesnetzagentur Preisänderungen klar angekündigt und begründet sein müssen, liefert jedoch keinen Beleg dafür.

**Frühere Entscheidung (2026-11-23):** Frank Hartung (Betreiber-Freigabe über Arena-Session, 23.11.2026)

> Volltext am 23.11.2026 geprüft (Welle 1): Informationspflichten bei Preisänderungen sind im heutigen Text mit Verweis auf die Bundesnetzagentur belegt.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `e1e40e9bbbdd109df86e`

**Befund:** Es wird angegeben, dass bei einer Preisänderung in der Regel ein Sonderkündigungsrecht besteht, ohne dafür eine Quelle zu nennen.

**Frühere Entscheidung (2026-12-01):** Arena-Redaktion (Herausgeber-Auftrag: Frank Hartung), 01.12.2026

> B6-Muster: Rechtsgrundlage ergaenzt – das Sonderkuendigungsrecht bei Preisaenderungen ist jetzt als 41 Abs. 3 EnWG benannt (neben dem bestehenden Bundesnetzagentur-Hinweis und der Beibehaltung der Einzelfall-Klausel zu Steuer-/Umlagenbestandteilen). Text geaendert und gelesen. Befund geschlossen.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-09-20-gasrechnung-senken-spaetsommer-check-spart-hunderte-euro`

- Offene Live-Befunde: **7**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `334751e6f61ad0033fe4` | luecke | 2026-11-23 · 3. Entscheidung | 20.000 kWh in Zeile 162 ohne Kennzeichnung · 360 € in Zeile 162 ohne Kennzeichnung | Die Angabe, dass ein Gaslieferantenwechsel bei 20.000 kWh im Januar 2026 im Schnitt etwa 360 € spart, fehlt jede Quel… |
| `36759a5efe5e8e5163d0` | luecke | 2026-11-23 · 3. Entscheidung | 6 % in Zeile 3 ohne Kennzeichnung | Die Faustregel der Verbraucherzentrale, dass pro Grad weniger Raumtemperatur der Heizbedarf um etwa 6 % sinkt, wird o… |
| `674b00dc56e6fbd80c65` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Aussage, dass bei zentraler Heizung der Mieter den Gas‑Anbieter meist nicht selbst wechseln kann, fehlt an belegbarer… |
| `942922d1afd7844618e9` | luecke | 2026-11-23 · 3. Entscheidung | 1 Cent in Zeile 3 ohne Kennzeichnung · 18.000 kWh in Zeile 7 ohne Kennzeichnung · 180 € in Zeile 7 ohne Kennzeichnung | Die Rechnung „1 Cent pro kWh bei 18.000 kWh Jahresverbrauch ergibt rund 180 € im Jahr“ wird nicht belegt. |
| `cbc90c8599328f2fab9b` | luecke | **neu** | 1 Cent in Zeile 3 ohne Kennzeichnung · 18.000 kWh in Zeile 7 ohne Kennzeichnung · 180 € in Zeile 7 ohne Kennzeichnung | Keine Quelle für den behaupteten Preis von 1 Cent pro kWh bei 18.000 kWh Jahresverbrauch, obwohl im Text 180 € Jahres… |
| `d41f0d5ce8798df0211b` | praezision | 2026-11-23 · 3. Entscheidung | kein Wert genannt (Aussage/Präzision) | Die Aussage „Die besten Tarife findest du über unseren Partner‑Vergleich“ ist ein Superlativ ohne messbare Daten oder… |
| `e139d0769faadd04392a` | luecke | 2026-11-23 · 3. Entscheidung | nicht mehr im Text: 11,93 Cent | Der BDEW‑Durchschnittspreis von 11,93 Cent/kWh für 2026 wird ohne Quellenangabe genannt. |

### `334751e6f61ad0033fe4`

**Befund:** Die Angabe, dass ein Gaslieferantenwechsel bei 20.000 kWh im Januar 2026 im Schnitt etwa 360 € spart, fehlt jede Quellenangabe.

**Frühere Entscheidung (2026-11-23):** Frank Hartung (Betreiber-Freigabe über Arena-Session, 23.11.2026)

> Volltext am 23.11.2026 geprüft & präzisiert (Welle 1): Die 360 € bei 20.000 kWh und 1,8 Cent/kWh Differenz stehen ausdrücklich als 'Rechenbeispiel ohne Marktversprechen' ohne Behauptung eines Januar-2026-Durchschnitts.

- Heute in Zeile 162: 20.000 kWh – **ohne** Kennzeichnung
- Heute in Zeile 162: 360 € – **ohne** Kennzeichnung

### `36759a5efe5e8e5163d0`

**Befund:** Die Faustregel der Verbraucherzentrale, dass pro Grad weniger Raumtemperatur der Heizbedarf um etwa 6 % sinkt, wird ohne Quelle angegeben.

**Frühere Entscheidung (2026-11-23):** Frank Hartung (Betreiber-Freigabe über Arena-Session, 23.11.2026)

> Volltext am 23.11.2026 geprüft (Welle 1): Die 6-%-Faustregel je Grad Raumtemperatur verlinkt direkt auf den Ratgeber der Verbraucherzentrale.

- Heute in Zeile 3: 6 % – **ohne** Kennzeichnung

### `674b00dc56e6fbd80c65`

**Befund:** Aussage, dass bei zentraler Heizung der Mieter den Gas‑Anbieter meist nicht selbst wechseln kann, fehlt an belegbarer Grundlage.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `942922d1afd7844618e9`

**Befund:** Die Rechnung „1 Cent pro kWh bei 18.000 kWh Jahresverbrauch ergibt rund 180 € im Jahr“ wird nicht belegt.

**Frühere Entscheidung (2026-11-23):** Frank Hartung (Betreiber-Freigabe über Arena-Session, 23.11.2026)

> Volltext am 23.11.2026 geprüft (Welle 1): 1 Cent × 18.000 kWh = 180 € ist eine rein arithmetische Beispielrechnung im ausdrücklich gekennzeichneten Modellfall.

- Heute in Zeile 3: 1 Cent – **ohne** Kennzeichnung
- Heute in Zeile 7: 18.000 kWh – **ohne** Kennzeichnung
- Heute in Zeile 7: 180 € – **ohne** Kennzeichnung

### `cbc90c8599328f2fab9b`

**Befund:** Keine Quelle für den behaupteten Preis von 1 Cent pro kWh bei 18.000 kWh Jahresverbrauch, obwohl im Text 180 € Jahresersparnis gerechnet werden.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 3: 1 Cent – **ohne** Kennzeichnung
- Heute in Zeile 7: 18.000 kWh – **ohne** Kennzeichnung
- Heute in Zeile 7: 180 € – **ohne** Kennzeichnung

### `d41f0d5ce8798df0211b`

**Befund:** Die Aussage „Die besten Tarife findest du über unseren Partner‑Vergleich“ ist ein Superlativ ohne messbare Daten oder Vergleichskriterien.

**Frühere Entscheidung (2026-11-23):** Frank Hartung (Betreiber-Freigabe über Arena-Session, 23.11.2026)

> Volltext am 23.11.2026 geprüft (Welle 1): Der Superlativ 'Die besten Tarife' steht nicht mehr im Artikel.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `e139d0769faadd04392a`

**Befund:** Der BDEW‑Durchschnittspreis von 11,93 Cent/kWh für 2026 wird ohne Quellenangabe genannt.

**Frühere Entscheidung (2026-11-23):** Frank Hartung (Betreiber-Freigabe über Arena-Session, 23.11.2026)

> Volltext am 23.11.2026 geprüft (Welle 1): Der alte Wert 11,93 Cent/kWh wurde entfernt; stattdessen verlinkt der Artikel auf die BDEW-Gaspreisanalyse Herbst 2026 (12,23 Cent/kWh) als grobe Orientierung.

- Im heutigen Text nicht mehr vorhanden: 11,93 Cent

## `2026-09-21-grundversorgung-strom-und-gas-was-sie-leistet`

- Offene Live-Befunde: **2**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `68afba3e6a16a364ce45` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Die Kündigungsfrist in der Grundversorgung ist gesetzlich exakt auf zwei Wochen festgelegt, was für den Leser eine wi… |
| `dc5ff05c5dda79d01373` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Es fehlt der Hinweis auf die gesetzliche Befristung der Ersatzversorgung auf maximal drei Monate, nach denen sie auto… |

### `68afba3e6a16a364ce45`

**Befund:** Die Kündigungsfrist in der Grundversorgung ist gesetzlich exakt auf zwei Wochen festgelegt, was für den Leser eine wichtigere Information ist als die vage Bezeichnung 'kurze Fristen'.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `dc5ff05c5dda79d01373`

**Befund:** Es fehlt der Hinweis auf die gesetzliche Befristung der Ersatzversorgung auf maximal drei Monate, nach denen sie automatisch endet.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-09-23-einlagensicherung-wie-viel-guthaben-geschuetzt-ist`

- Offene Live-Befunde: **1**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `5c096f87730532352820` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Gesetze nennen konkrete Auszahlungsfristen im Einlagensicherungsfall. |

### `5c096f87730532352820`

**Befund:** Gesetze nennen konkrete Auszahlungsfristen im Einlagensicherungsfall.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-09-28-zaehlerstand-ablesen-und-melden-schaetzwerte-vermeiden`

- Offene Live-Befunde: **3**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `06bc5a6bc11098317697` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Keine Quelle für Umrechnungsfaktor von Kubikmetern in Kilowattstunden angegeben. |
| `471944cae24a034c7c00` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Keine Quelle für Aufbewahrungsfrist von drei Jahren angegeben. |
| `780af701a2eaa465d46a` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Behauptung, dass die meisten Versorger Selbstablesungen außerhalb des Fensters akzeptieren, fehlt belegt. |

### `06bc5a6bc11098317697`

**Befund:** Keine Quelle für Umrechnungsfaktor von Kubikmetern in Kilowattstunden angegeben.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `471944cae24a034c7c00`

**Befund:** Keine Quelle für Aufbewahrungsfrist von drei Jahren angegeben.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `780af701a2eaa465d46a`

**Befund:** Behauptung, dass die meisten Versorger Selbstablesungen außerhalb des Fensters akzeptieren, fehlt belegt.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-09-30-last-minute-urlaub-so-schnappst-du-dir-das-sommer-schnaepp`

- Offene Live-Befunde: **5**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `33278b9e7942ebfdbbac` | luecke | 2026-11-11 · 1. Entscheidung | 14 Tage in Zeile 26 gekennzeichnet | Definition des Begriffs „Last Minute“ (maximal 14 Tage zwischen Buchung und Abreise) wird mit dem Deutschen Reiseverb… |
| `6ad7358a9afcfef3babb` | praezision | 2026-11-11 · 1. Entscheidung | kein Wert genannt (Aussage/Präzision) | Angabe, dass Preisalarme keinen Tiefstpreis garantieren, wird nicht durch konkrete Zahlen oder Vergleichsstudien belegt. |
| `7c375a3e1a9bfab1468c` | luecke | 2026-11-11 · 1. Entscheidung | kein Wert genannt (Aussage/Präzision) | Hinweis auf § 651r BGB (Insolvenzsicherung bei Pauschalreisen) enthält keinen Verweis auf eine Rechtsquelle oder Verb… |
| `ea11d36614fa115503b4` | luecke | 2026-11-11 · 1. Entscheidung | 50 % in Zeile 22 ohne Kennzeichnung | Behauptung, dass Nachlässe von bis zu 50 % nur Einzelfälle sind, wird ohne Quellenangabe präsentiert. |
| `f7b1c869dd8e442eaf16` | praezision | 2026-11-11 · 1. Entscheidung | kein Wert genannt (Aussage/Präzision) | Aussage, dass der „beste Zeitpunkt zum Buchen“ ein Modellwert sei, bleibt vage und ohne messbare Daten oder Studien u… |

### `33278b9e7942ebfdbbac`

**Befund:** Definition des Begriffs „Last Minute“ (maximal 14 Tage zwischen Buchung und Abreise) wird mit dem Deutschen Reiseverband angegeben, jedoch fehlt ein Nachweis.

**Frühere Entscheidung (2026-11-11):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 11.11.2026)

> Die Definition ist an die Fundstelle gebunden: „Der Deutsche Reiseverband nennt höchstens 14 Tage zwischen Buchung und Abreise als Grenze. Das ZDF gibt diese Definition wieder“ – mit Link auf den ZDF-Ratgeber im selben Absatz; der frühere Zusatz „das ist ein Beispielwert“ ist entfernt.

- Heute in Zeile 26: 14 Tage – gekennzeichnet („modellwert“)

### `6ad7358a9afcfef3babb`

**Befund:** Angabe, dass Preisalarme keinen Tiefstpreis garantieren, wird nicht durch konkrete Zahlen oder Vergleichsstudien belegt.

**Frühere Entscheidung (2026-11-11):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 11.11.2026)

> Der Befund verlangt Messdaten für eine Einschränkung. Der Text behauptet keine Wirkung, er begrenzt sie: „Ein Preisalarm ist ein Hinweis, aber kein Beleg für den niedrigsten verfügbaren Preis“, in der Werkzeug-Tabelle „versprechen keinen Tiefstpreis“. Eine Wirkungsstudie ist für diese Grenze nicht zu führen; Befund abgelehnt.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `7c375a3e1a9bfab1468c`

**Befund:** Hinweis auf § 651r BGB (Insolvenzsicherung bei Pauschalreisen) enthält keinen Verweis auf eine Rechtsquelle oder Verbraucherzentrale‑Information.

**Frühere Entscheidung (2026-11-11):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 11.11.2026)

> Trifft nicht zu: Der Artikel verlinkt den Gesetzestext direkt am Satz – „§ 651r BGB regelt den Sicherungsschein … ([Gesetzestext](https://www.gesetze-im-internet.de/bgb/__651r.html))“ – und führt dieselbe URL in den Quellen.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `ea11d36614fa115503b4`

**Befund:** Behauptung, dass Nachlässe von bis zu 50 % nur Einzelfälle sind, wird ohne Quellenangabe präsentiert.

**Frühere Entscheidung (2026-11-11):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 11.11.2026)

> Die Passage ist an die Fundstelle gebunden und ohne Zahlenversprechen: „Nachlässe von bis zu 50 % sind Einzelfälle, keine verlässliche Erwartung“ mit Link auf die Einordnung zu Last-Minute-Angeboten. Die frühere Modellwert-Formulierung ist entfernt; der Befund trifft die heutige Fassung nicht mehr.

- Heute in Zeile 22: 50 % – **ohne** Kennzeichnung

### `f7b1c869dd8e442eaf16`

**Befund:** Aussage, dass der „beste Zeitpunkt zum Buchen“ ein Modellwert sei, bleibt vage und ohne messbare Daten oder Studien untermauert.

**Frühere Entscheidung (2026-11-11):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 11.11.2026)

> Die Aussage behauptet keinen Modellwert mehr: „Einen Termin, der für alle Reisen der günstigste ist, gibt es nicht – auch nicht drei Monate im Voraus.“ Die vage Prognose ist durch eine Negation ohne Zahlenanspruch ersetzt.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-10-02-gasabschlag-berechnen-so-planst-du-die-heizsaison-richtig`

- Offene Live-Befunde: **10**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `04e40219cb4ff593b415` | praezision | 2026-11-23 · 2. Entscheidung | kein Wert genannt (Aussage/Präzision) | Die Angabe, dass Anbieter den Abschlag auf elf oder zwölf Raten verteilen, ist ohne Beleg ungenau, da die Ratenzahl v… |
| `1779a7cc061ccc054a53` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Superlativ, dass Grundversorgung „fast sicher im teuersten Tarif des Marktes“ liegt, ohne Messdaten. |
| `1b56378df8e0324814ad` | luecke | **neu** | 6 % in Zeile 9 ohne Kennzeichnung | Keine Quelle belegt, dass ein Grad weniger Raumtemperatur rund 6 % Heizenergie spart. |
| `2d01dc2629ad9c81f569` | luecke | 2026-11-23 · 2. Entscheidung | kein Wert genannt (Aussage/Präzision) | Die Aussage, dass die Grundversorgung fast immer der teuerste Tarif ist, wird nicht durch eine Quelle belegt. |
| `2eaf11bd229f7172ddeb` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Behauptung, dass Grundversorgung häufig teurer ist, wird nicht durch die angegebenen Quellen gestützt. |
| `3fd64026f55df4965cc9` | luecke | 2026-11-23 · 2. Entscheidung | 6 % in Zeile 9 ohne Kennzeichnung | Die Angabe, dass ein Grad weniger Raumtemperatur rund 6 % Heizenergie einspart, fehlt eine Quellenangabe. |
| `753d85e326de7fc00df0` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Angabe zum Sonderkündigungsrecht nach § 41 Abs. 3 EnWG fehlt eine Quelle. |
| `799c93c89a10fc3cf267` | luecke | 2026-12-01 · 3. Entscheidung | kein Wert genannt (Aussage/Präzision) | Das Sonderkündigungsrecht bei Preiserhöhungen im Winter wird genannt, ohne regulatorische Grundlage zu nennen. |
| `cd81b3d9001b04c0a4e1` | luecke | 2026-11-23 · 2. Entscheidung | kein Wert genannt (Aussage/Präzision) | Die Behauptung, der Grundtarif der Stadtwerke sei ausschließlich eine Notversorgung und nie ein Bestpreis, ist unbelegt. |
| `cd9dc1437a57dc410aa6` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Keine Quelle belegt, dass ein monatliches Zählerstand‑Ablesen ausreichend ist. |

### `04e40219cb4ff593b415`

**Befund:** Die Angabe, dass Anbieter den Abschlag auf elf oder zwölf Raten verteilen, ist ohne Beleg ungenau, da die Ratenzahl vertraglich variieren kann.

**Frühere Entscheidung (2026-11-23):** Frank Hartung (Betreiber-Freigabe über Arena-Session, 23.11.2026)

> Folgeentscheidung nach Behebung der geklebten FAQ-Überschrift (#1263, Zeile 191); fachliche Prüfung vom 04.11.2026 am heutigen Volltext unverändert bestätigt.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `1779a7cc061ccc054a53`

**Befund:** Superlativ, dass Grundversorgung „fast sicher im teuersten Tarif des Marktes“ liegt, ohne Messdaten.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `1b56378df8e0324814ad`

**Befund:** Keine Quelle belegt, dass ein Grad weniger Raumtemperatur rund 6 % Heizenergie spart.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 9: 6 % – **ohne** Kennzeichnung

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

- Heute in Zeile 9: 6 % – **ohne** Kennzeichnung

### `753d85e326de7fc00df0`

**Befund:** Angabe zum Sonderkündigungsrecht nach § 41 Abs. 3 EnWG fehlt eine Quelle.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `799c93c89a10fc3cf267`

**Befund:** Das Sonderkündigungsrecht bei Preiserhöhungen im Winter wird genannt, ohne regulatorische Grundlage zu nennen.

**Frühere Entscheidung (2026-12-01):** Arena-Redaktion (Herausgeber-Auftrag: Frank Hartung), 01.12.2026

> B6-Muster: Regulatorische Grundlage benannt – der Abschnitt zur Preiserhoehung im Winter nennt jetzt das Sonderkuendigungsrecht nach 41 Abs. 3 EnWG neben dem bereits verlinkten Bundesnetzagentur-Leitfaden. Text geaendert und gelesen. Befund geschlossen.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `cd81b3d9001b04c0a4e1`

**Befund:** Die Behauptung, der Grundtarif der Stadtwerke sei ausschließlich eine Notversorgung und nie ein Bestpreis, ist unbelegt.

**Frühere Entscheidung (2026-11-23):** Frank Hartung (Betreiber-Freigabe über Arena-Session, 23.11.2026)

> Folgeentscheidung nach Behebung der geklebten FAQ-Überschrift (#1263, Zeile 191); fachliche Prüfung vom 04.11.2026 am heutigen Volltext unverändert bestätigt.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `cd9dc1437a57dc410aa6`

**Befund:** Keine Quelle belegt, dass ein monatliches Zählerstand‑Ablesen ausreichend ist.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-10-02-preiswert-surfen-so-findest-du-den-optimalen-dsl-anschluss`

- Offene Live-Befunde: **2**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `6b5921bdc76490587167` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Seit 2026 nutzen die großen Anbieter die Technik mit dem Namen Vectoring; das ist ein Modellwert. Sie senkt das Rausc… |
| `a4ff01e649b789f19e6a` | luecke | **neu** | 40 € in Zeile 70 gekennzeichnet | Für 50 Mbps zahlst du heute meist ca. 20–40 € im Monat; das ist ein Beispielwert. |

### `6b5921bdc76490587167`

**Befund:** Seit 2026 nutzen die großen Anbieter die Technik mit dem Namen Vectoring; das ist ein Modellwert. Sie senkt das Rauschen auf der Leitung. In der Stadt sind damit bis zu 250 Mbps stabil drin.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `a4ff01e649b789f19e6a`

**Befund:** Für 50 Mbps zahlst du heute meist ca. 20–40 € im Monat; das ist ein Beispielwert.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 70: 40 € – gekennzeichnet („beispielwert“)

## `2026-10-02-weihnachten-budget-planen-ohne-schulden-durch-die-feiertage`

- Offene Live-Befunde: **6**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `0d3a66e46cf1582223b3` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Keine Quelle für die „Drittel‑Regel“ (Fest, Tagesgeld, Schulden) |
| `1b5e7d775f46dd8c289b` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Keine Quelle für die Angabe, dass eine vierköpfige Familie mehrere hundert Euro ausgibt |
| `58f03a64adaaf8125959` | praezision | 2026-11-11 · 2. Entscheidung | 0,4 % in Zeile 63 gekennzeichnet | Während der Artikel vor hohen Kosten für Festmenüs warnt, liegt die Preissteigerung bei Nahrungsmitteln laut Destatis… |
| `762d9fca4959597198f7` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Unpräzise Preisbehauptung zu Einkauf im November vs. 22. Dezember ohne Datenbasis |
| `a7f5f01ef15a38839a0d` | praezision | 2026-11-11 · 2. Entscheidung | 10 % in Zeile 30 ohne Kennzeichnung · 14,9 % in Zeile 63 gekennzeichnet | Die Pauschale für 'Anreise und Mobilität' (10 % des Budgets) berücksichtigt nicht die überdurchschnittliche Preisstei… |
| `bcc2bdf06220d5097133` | luecke | 2026-11-11 · 2. Entscheidung | 600 € in Zeile 63 gekennzeichnet · 2,8 % in Zeile 63 gekennzeichnet | Die Modellrechnung für das Weihnachtsbudget (600 €) lässt die aktuelle Teuerungsrate unberücksichtigt. Laut Statistis… |

### `0d3a66e46cf1582223b3`

**Befund:** Keine Quelle für die „Drittel‑Regel“ (Fest, Tagesgeld, Schulden)

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `1b5e7d775f46dd8c289b`

**Befund:** Keine Quelle für die Angabe, dass eine vierköpfige Familie mehrere hundert Euro ausgibt

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `58f03a64adaaf8125959`

**Befund:** Während der Artikel vor hohen Kosten für Festmenüs warnt, liegt die Preissteigerung bei Nahrungsmitteln laut Destatis im Oktober 2026 bei lediglich +0,4 % und damit deutlich unter der allgemeinen Inflation.

**Frühere Entscheidung (2026-11-11):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 11.11.2026)

> Am heutigen Text geprüft (SHA-256 7f8e2a19d909): Die verlangte Quelle steht im Abschnitt „Welche Modellrechnung zeigt dir die passende Wochenrate?“ inline – „Zur Einordnung der Preise: Die Inflation lag im Oktober 2026 bei +2,8 %, Nahrungsmittel verteuerten sich mit +0,4 % deutlich schwächer, Energie dagegen mit +14,9 % stark ([Destatis“. Der Befund trifft die heutige Fassung damit nicht mehr.

- Heute in Zeile 63: 0,4 % – gekennzeichnet („modellrechnung“)

### `762d9fca4959597198f7`

**Befund:** Unpräzise Preisbehauptung zu Einkauf im November vs. 22. Dezember ohne Datenbasis

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `a7f5f01ef15a38839a0d`

**Befund:** Die Pauschale für 'Anreise und Mobilität' (10 % des Budgets) berücksichtigt nicht die überdurchschnittliche Preissteigerung bei Energie von +14,9 %, die Fahrtkosten im Vergleich zum Vorjahr massiv verteuern kann.

**Frühere Entscheidung (2026-11-11):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 11.11.2026)

> Am heutigen Text geprüft (SHA-256 7f8e2a19d909): Die verlangte Quelle steht im Abschnitt „Welche Modellrechnung zeigt dir die passende Wochenrate?“ inline – „Zur Einordnung der Preise: Die Inflation lag im Oktober 2026 bei +2,8 %, Nahrungsmittel verteuerten sich mit +0,4 % deutlich schwächer, Energie dagegen mit +14,9 % stark ([Destatis“. Der Befund trifft die heutige Fassung damit nicht mehr.

- Heute in Zeile 30: 10 % – **ohne** Kennzeichnung
- Heute in Zeile 63: 14,9 % – gekennzeichnet („modellrechnung“)

### `bcc2bdf06220d5097133`

**Befund:** Die Modellrechnung für das Weihnachtsbudget (600 €) lässt die aktuelle Teuerungsrate unberücksichtigt. Laut Statistischen Bundesamt liegt die Inflationsrate im Oktober 2026 bei +2,8 %, was als Referenzwert für die Budgetplanung zum Vorjahr fehlt.

**Frühere Entscheidung (2026-11-11):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 11.11.2026)

> Am heutigen Text geprüft (SHA-256 7f8e2a19d909): Die verlangte Quelle steht im Abschnitt „Welche Modellrechnung zeigt dir die passende Wochenrate?“ inline – „Zur Einordnung der Preise: Die Inflation lag im Oktober 2026 bei +2,8 %, Nahrungsmittel verteuerten sich mit +0,4 % deutlich schwächer, Energie dagegen mit +14,9 % stark ([Destatis“. Der Befund trifft die heutige Fassung damit nicht mehr.

- Heute in Zeile 63: 600 € – gekennzeichnet („modellrechnung“)
- Heute in Zeile 63: 2,8 % – gekennzeichnet („modellrechnung“)

## `2026-10-05-erster-eigener-haushalt-fixkosten-richtig-ordnen`

- Offene Live-Befunde: **4**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `02441382ad867abc6391` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Die Nebenkostenvorauszahlung wird als feste Größe behandelt. Sie ist eine Prognose. Am Ende des Jahres wird abgerechn… |
| `42ccdfc1be1b43090a40` | luecke | **neu** | 24 Monate in Zeile 63 ohne Kennzeichnung | Ein niedriger Startpreis mit teurem Gerät und hoher Folgegebühr ist über 24 Monate nicht günstiger als ein höherer Pr… |
| `a67440a0785b3016ff83` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Ein Wechsel ist heute meist in wenigen Wochen erledigt. |
| `c92de62eaad3f27928c1` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Der Gesetzgeber begrenzt die erste Bindung auf höchstens zwei Jahre. Danach kannst du mit einem Monat Vorlauf ausstei… |

### `02441382ad867abc6391`

**Befund:** Die Nebenkostenvorauszahlung wird als feste Größe behandelt. Sie ist eine Prognose. Am Ende des Jahres wird abgerechnet, und die Abweichung kann in beide Richtungen gehen.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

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
| `c877eeff8842942c0071` | praezision | **neu** | 2,8 % in Zeile 119 ohne Kennzeichnung | Die allgemeine Budget-Transparenz ist ohne Einbezug der Inflationsrate von 2,8 % unvollständig, da Preissteigerungen… |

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

- Heute in Zeile 119: 2,8 % – **ohne** Kennzeichnung

## `2026-10-07-campingurlaub-2026-clever-sparen-ohne-komfortverlust`

- Offene Live-Befunde: **7**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `089b89138417e63a3dcf` | luecke | 2026-11-11 · 4. Entscheidung | kein Wert genannt (Aussage/Präzision) | Es fehlt der für Campingbuchungen relevante Regulierungsrahmen (Unterscheidung Mietrecht bei Stellplätzen vs. Reisere… |
| `0f2e858bcc88bc896619` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Ein einfacher Plan senkt die Zahl der spontanen Einkäufe. |
| `1158934e7a18c7b2099b` | luecke | 2026-11-11 · 4. Entscheidung | nicht mehr im Text: 45 € | Die Preisangabe von 20 bis 45 € pro Nacht wird als realistischer Wert positioniert, ist jedoch nicht durch Marktdaten… |
| `13f8cc92fccd1df81bd0` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Ein teurerer Platz kann sich lohnen, wenn er wichtige Leistungen schon enthält. |
| `3716cfd3ab5aec6d774b` | praezision | 2026-11-11 · 4. Entscheidung | kein Wert genannt (Aussage/Präzision) | Der Verweis auf die Verbraucherzentrale zur Prüfung von Buchungsangaben führt auf eine allgemeine Übersichtsseite ohn… |
| `a1617bdcc28149802f6d` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Ein günstiger Stellplatz kann mehr Fahrten oder zusätzliche Anschaffungen nötig machen. |
| `c65cde888121a4bf6bfb` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Affiliate-Links (Werbung). Beim Abschluss über einen Link erhalten wir eine Provision – für dich entstehen keine Mehr… |

### `089b89138417e63a3dcf`

**Befund:** Es fehlt der für Campingbuchungen relevante Regulierungsrahmen (Unterscheidung Mietrecht bei Stellplätzen vs. Reiserecht), den die Fundstelle für den Bereich Reise nur allgemein andeutet.

**Frühere Entscheidung (2026-11-11):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 11.11.2026)

> Der Rahmen ist unterschieden: „Eine einzelne Stellplatzbuchung ist nicht automatisch eine Pauschalreise. Ob Mietrecht, ein anderer Vertrag oder Pauschalreiserecht relevant ist, hängt von den konkret gebuchten Leistungen und dem Vertrag ab.“ Die pauschale Mietrechtszuordnung ist weg.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `0f2e858bcc88bc896619`

**Befund:** Ein einfacher Plan senkt die Zahl der spontanen Einkäufe.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `1158934e7a18c7b2099b`

**Befund:** Die Preisangabe von 20 bis 45 € pro Nacht wird als realistischer Wert positioniert, ist jedoch nicht durch Marktdaten oder eine Referenzstelle in den Fundstellen belegt.

**Frühere Entscheidung (2026-11-11):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 11.11.2026)

> Die Spanne 20–45 € pro Nacht steht nicht mehr im Artikel. Der Platzpreis ist heute eine offene Modellrechnung: „Angenommen, ein Stellplatz kostet 31 € je Nacht … Der Betrag ist frei gewählt und kein Durchschnittspreis.“

- Im heutigen Text nicht mehr vorhanden: 45 €

### `13f8cc92fccd1df81bd0`

**Befund:** Ein teurerer Platz kann sich lohnen, wenn er wichtige Leistungen schon enthält.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `3716cfd3ab5aec6d774b`

**Befund:** Der Verweis auf die Verbraucherzentrale zur Prüfung von Buchungsangaben führt auf eine allgemeine Übersichtsseite ohne konkrete Checklisten für Camping-Angebote.

**Frühere Entscheidung (2026-11-11):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 11.11.2026)

> Am heutigen Text geprüft (SHA-256 aaf1b8fc6568): Die verlangte Quelle steht im Abschnitt „Welche Kosten gehören in ein Campingbudget?“ inline – „Die Verbraucherzentrale erklärt in ihrem Ratgeber [Online-Reisebüros](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet/urlaub-buchen/onlinereisebueros-so-vermeiden-sie-pr“. Der Befund trifft die heutige Fassung damit nicht mehr.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `a1617bdcc28149802f6d`

**Befund:** Ein günstiger Stellplatz kann mehr Fahrten oder zusätzliche Anschaffungen nötig machen.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `c65cde888121a4bf6bfb`

**Befund:** Affiliate-Links (Werbung). Beim Abschluss über einen Link erhalten wir eine Provision – für dich entstehen keine Mehrkosten.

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

- Offene Live-Befunde: **7**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `5204dfa2373f7ace266c` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Keine Quelle belegt die Empfehlung der Verbraucherzentrale, größere Ausgaben vorauszuplanen. |
| `7067eabb89a917ae67a4` | luecke | 2026-11-11 · 2. Entscheidung | kein Wert genannt (Aussage/Präzision) | Die Verbraucherzentrale sammelt Hinweise zu Reisebuchungen, auch zu unklaren Angeboten und Problemen mit Online-Buchu… |
| `af2ccb4222eeb195222f` | praezision | 2026-11-11 · 2. Entscheidung | kein Wert genannt (Aussage/Präzision) | Ein Mietwagenvergleich kann Angebote sichtbar machen, prüft aber nicht automatisch, ob das Auto zum individuellen Url… |
| `d6c7c3fa163d2d132d7f` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Keine Quelle belegt, dass der erste angezeigte Preis selten die ganze Reise abdeckt. |
| `d9c8b522bf1dcaed0340` | luecke | 2026-11-11 · 2. Entscheidung | kein Wert genannt (Aussage/Präzision) | Die Verbraucherzentrale beschreibt, dass sich eine Pauschalreise unter bestimmten Bedingungen auf eine andere Person… |
| `e2975509f3f130de0755` | luecke | 2026-11-11 · 2. Entscheidung | kein Wert genannt (Aussage/Präzision) | Die Verbraucherzentrale empfiehlt, größere Ausgaben vorauszuplanen und das eigene Budget im Blick zu behalten. |
| `f1704e45e970a8f4b078` | luecke | 2026-11-11 · 2. Entscheidung | kein Wert genannt (Aussage/Präzision) | Bei einer Pauschalreise gilt die Mitteilung als rechtzeitig, wenn sie dem Veranstalter spätestens sieben Tage vor Rei… |

### `5204dfa2373f7ace266c`

**Befund:** Keine Quelle belegt die Empfehlung der Verbraucherzentrale, größere Ausgaben vorauszuplanen.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `7067eabb89a917ae67a4`

**Befund:** Die Verbraucherzentrale sammelt Hinweise zu Reisebuchungen, auch zu unklaren Angeboten und Problemen mit Online-Buchungen.

**Frühere Entscheidung (2026-11-11):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 11.11.2026)

> Am heutigen Text geprüft (SHA-256 de2780e91953): Die verlangte Quelle steht im Abschnitt „Wie setzt du ein realistisches Reisebudget?“ inline – „Die Verbraucherzentrale sammelt [Hinweise zu Reisebuchungen und Problemen mit Online-Buchungen](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet/urlaub-buchen), wenn ein “. Der Befund trifft die heutige Fassung damit nicht mehr.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `af2ccb4222eeb195222f`

**Befund:** Ein Mietwagenvergleich kann Angebote sichtbar machen, prüft aber nicht automatisch, ob das Auto zum individuellen Urlaub passt – ohne Messgröße bleibt die Aussage ungenau.

**Frühere Entscheidung (2026-11-11):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 11.11.2026)

> Am heutigen Text geprüft (SHA-256 de2780e91953): Die verlangte Quelle steht im Abschnitt „Wie setzt du ein realistisches Reisebudget?“ inline – „Die Verbraucherzentrale sammelt [Hinweise zu Reisebuchungen und Problemen mit Online-Buchungen](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet/urlaub-buchen), wenn ein “. Der Befund trifft die heutige Fassung damit nicht mehr.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `d6c7c3fa163d2d132d7f`

**Befund:** Keine Quelle belegt, dass der erste angezeigte Preis selten die ganze Reise abdeckt.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `d9c8b522bf1dcaed0340`

**Befund:** Die Verbraucherzentrale beschreibt, dass sich eine Pauschalreise unter bestimmten Bedingungen auf eine andere Person übertragen lässt.

**Frühere Entscheidung (2026-11-11):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 11.11.2026)

> Am heutigen Text geprüft (SHA-256 de2780e91953): Die verlangte Quelle steht im Abschnitt „Wie setzt du ein realistisches Reisebudget?“ inline – „Die Verbraucherzentrale sammelt [Hinweise zu Reisebuchungen und Problemen mit Online-Buchungen](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet/urlaub-buchen), wenn ein “. Der Befund trifft die heutige Fassung damit nicht mehr.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `e2975509f3f130de0755`

**Befund:** Die Verbraucherzentrale empfiehlt, größere Ausgaben vorauszuplanen und das eigene Budget im Blick zu behalten.

**Frühere Entscheidung (2026-11-11):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 11.11.2026)

> Am heutigen Text geprüft (SHA-256 de2780e91953): Die verlangte Quelle steht im Abschnitt „Wie setzt du ein realistisches Reisebudget?“ inline – „Die Verbraucherzentrale sammelt [Hinweise zu Reisebuchungen und Problemen mit Online-Buchungen](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet/urlaub-buchen), wenn ein “. Der Befund trifft die heutige Fassung damit nicht mehr.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `f1704e45e970a8f4b078`

**Befund:** Bei einer Pauschalreise gilt die Mitteilung als rechtzeitig, wenn sie dem Veranstalter spätestens sieben Tage vor Reisebeginn zugeht (§ 651e BGB).

**Frühere Entscheidung (2026-11-11):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 11.11.2026)

> Am heutigen Text geprüft (SHA-256 de2780e91953): Die verlangte Quelle steht im Abschnitt „Wie setzt du ein realistisches Reisebudget?“ inline – „Die Verbraucherzentrale sammelt [Hinweise zu Reisebuchungen und Problemen mit Online-Buchungen](https://www.verbraucherzentrale.de/wissen/reise-mobilitaet/urlaub-buchen), wenn ein “. Der Befund trifft die heutige Fassung damit nicht mehr.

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

- Offene Live-Befunde: **2**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `a74029dd4e284794d697` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Eine separate Meldung beim Netzbetreiber ist im Standardfall nicht mehr nötig. |
| `c45ea4bb1a6f2330679a` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Keine bundesweite Zuschusspflicht: Zuschüsse kommen, wenn überhaupt, von Städten, Gemeinden oder Ländern. |

### `a74029dd4e284794d697`

**Befund:** Eine separate Meldung beim Netzbetreiber ist im Standardfall nicht mehr nötig.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `c45ea4bb1a6f2330679a`

**Befund:** Keine bundesweite Zuschusspflicht: Zuschüsse kommen, wenn überhaupt, von Städten, Gemeinden oder Ländern.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-10-09-energiekosten-senken-smarte-helfer-fuer-den-haushalt`

- Offene Live-Befunde: **3**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `4d0125136c5b940946e4` | luecke | **neu** | 5 % in Zeile 12 gekennzeichnet | Lichtsteuerung: Bedarfssteuerung – 2 bis 5 % des Stromverbrauchs. |
| `7aeb2098034d16a46885` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Anbieter locken mit Neukundenboni, die nach der üblichen Erstlaufzeit entfallen; danach steigt der Arbeitspreis massi… |
| `ea97b5dd6695de127fd2` | luecke | 2026-12-01 · 1. Entscheidung | 25 % in Zeile 12 gekennzeichnet | Heizungssteuerung: Smarte Thermostate können Heizkosten einsparen. Die Spanne von 10 bis 25 % ist ein Beispielwert au… |

### `4d0125136c5b940946e4`

**Befund:** Lichtsteuerung: Bedarfssteuerung – 2 bis 5 % des Stromverbrauchs.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 12: 5 % – gekennzeichnet („beispielwert“)

### `7aeb2098034d16a46885`

**Befund:** Anbieter locken mit Neukundenboni, die nach der üblichen Erstlaufzeit entfallen; danach steigt der Arbeitspreis massiv an.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `ea97b5dd6695de127fd2`

**Befund:** Heizungssteuerung: Smarte Thermostate können Heizkosten einsparen. Die Spanne von 10 bis 25 % ist ein Beispielwert aus der Rechnung unten.

**Frühere Entscheidung (2026-12-01):** Arena-Redaktion (Herausgeber-Auftrag: Frank Hartung), 01.12.2026

> B8-Anker: Die Modellspanne 10-25 % ist jetzt ausdruecklich als Modellwert der Beispielrechnung ohne belegte Zusage ausgewiesen und mit dem Verbraucherzentrale-Richtwert (rund 6 % je Grad) verankert. Text geaendert und gelesen. Befund geschlossen.

- Heute in Zeile 12: 25 % – gekennzeichnet („beispielwert“)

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

- Offene Live-Befunde: **4**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `1dc0f20f9ab3a6b783bc` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Behauptung, dass ein fehlender Ausweis zu empfindlichen Bußgeldern führt, fehlt eine belegbare Quelle. |
| `7b94ca07b36c0b7cb1cc` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Aussage, dass Baudenkmäler von der Ausweispflicht befreit sind, wird nicht durch die angegebene Quelle gestützt. |
| `985f506ee04087bf7253` | luecke | **neu** | nicht mehr im Text: 2.000 € | Angabe, dass ein Wechsel von Energieeffizienzklasse F zu C über 2.000 € Jahresersparnis bringt, ist unbelegt. |
| `ee321fa37210590f7e9b` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Keine Quelle für die Angabe, dass ein Energieausweis ein volles Jahrzehnt gültig ist, sofern keine größeren Umbauten… |

### `1dc0f20f9ab3a6b783bc`

**Befund:** Behauptung, dass ein fehlender Ausweis zu empfindlichen Bußgeldern führt, fehlt eine belegbare Quelle.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `7b94ca07b36c0b7cb1cc`

**Befund:** Aussage, dass Baudenkmäler von der Ausweispflicht befreit sind, wird nicht durch die angegebene Quelle gestützt.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `985f506ee04087bf7253`

**Befund:** Angabe, dass ein Wechsel von Energieeffizienzklasse F zu C über 2.000 € Jahresersparnis bringt, ist unbelegt.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Im heutigen Text nicht mehr vorhanden: 2.000 €

### `ee321fa37210590f7e9b`

**Befund:** Keine Quelle für die Angabe, dass ein Energieausweis ein volles Jahrzehnt gültig ist, sofern keine größeren Umbauten erfolgen.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-10-12-kleine-energiespar-tricks-die-deine-kosten-sofort-senken`

- Offene Live-Befunde: **4**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `372bb51051e8bd7c5f71` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Viele Anbieter belohnen einen niedrigen Verbrauch mit besseren Konditionen |
| `6aaff85e3a7591d0c5b2` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | für dich entstehen keine Mehrkosten |
| `7e6087a4117a857a92c8` | luecke | **neu** | 140 € in Zeile 34 ohne Kennzeichnung | Durch diese zwei Maßnahmen sparst du in dieser Beispielrechnung jährlich rund 140 € |
| `e28b4ad1f6d608d2ec77` | luecke | **neu** | 100 € in Zeile 34 ohne Kennzeichnung · 140 € in Zeile 34 ohne Kennzeichnung · 8 % in Zeile 34 ohne Kennzeichnung | Strom (LED‑Umrüstung) \| 100 € – 140 € \| etwa 8 % |

### `372bb51051e8bd7c5f71`

**Befund:** Viele Anbieter belohnen einen niedrigen Verbrauch mit besseren Konditionen

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `6aaff85e3a7591d0c5b2`

**Befund:** für dich entstehen keine Mehrkosten

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `7e6087a4117a857a92c8`

**Befund:** Durch diese zwei Maßnahmen sparst du in dieser Beispielrechnung jährlich rund 140 €

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 34: 140 € – **ohne** Kennzeichnung

### `e28b4ad1f6d608d2ec77`

**Befund:** Strom (LED‑Umrüstung) | 100 € – 140 € | etwa 8 %

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 34: 100 € – **ohne** Kennzeichnung
- Heute in Zeile 34: 140 € – **ohne** Kennzeichnung
- Heute in Zeile 34: 8 % – **ohne** Kennzeichnung

## `2026-10-12-waermepumpe-vs-gasheizung-2026-so-entscheidest-du-richtig`

- Offene Live-Befunde: **7**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `34e4bb2acfa235699da5` | luecke | 2026-11-04 · 1. Entscheidung | kein Wert genannt (Aussage/Präzision) | Der Artikel erwähnt keinen regulatorischen Rahmen (z. B. Bundesnetzagentur) obwohl diese Institution für Strom‑ und G… |
| `42b9d842341d892d42d0` | luecke | 2026-11-04 · 1. Entscheidung | 70 % in Zeile 13 gekennzeichnet | Angaben zu staatlichen Zuschüssen (bis zu 70 %) und deren Auswirkung auf den Eigenanteil fehlen eine Quellenangabe. |
| `5c63bac8285f4680dae4` | luecke | **neu** | 70 % in Zeile 13 gekennzeichnet | Staatliche Zuschüsse senken deinen Eigenanteil in der Beispielrechnung unten um bis zu 70 % |
| `866d8b711dc2de369444` | luecke | 2026-11-04 · 1. Entscheidung | kein Wert genannt (Aussage/Präzision) | Hinweis, dass ein spezieller Stromtarif für Wärmepumpen die Kosten senkt, wird nicht durch eine Quelle belegt. |
| `9699ad0b7d870208a4bb` | luecke | **neu** | 375 € in Zeile 169 gekennzeichnet | Die Wärmepumpe spart dir in dieser Beispielrechnung 375 € pro Jahr an reinen Heizkosten |
| `bd4c46a336f33a639f05` | luecke | 2026-11-04 · 1. Entscheidung | kein Wert genannt (Aussage/Präzision) | Preisannahmen für Strom (30 ¢/kWh), Gas (10 ¢/kWh) und CO₂‑Aufschlag (5 ¢/kWh) werden ohne belegbare Daten präsentiert. |
| `e76768fdef3ef5afa026` | luecke | 2026-11-04 · 1. Entscheidung | 12 Jahre in Zeile 14 ohne Kennzeichnung | Die behauptete Amortisationsdauer von 10‑12 Jahren für eine Wärmepumpe basiert auf einer Modellrechnung ohne nachweis… |

### `34e4bb2acfa235699da5`

**Befund:** Der Artikel erwähnt keinen regulatorischen Rahmen (z. B. Bundesnetzagentur) obwohl diese Institution für Strom‑ und Gasmärkte zuständig ist.

**Frühere Entscheidung (2026-11-04):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 04.11.2026)

> Preisannahmen als Modellrechnung mit Annahmen gekennzeichnet; Förderhinweis (bis 70 %) mit Quellenangabe versehen; Wärmepumpen-Tarif relativiert; Regulierungsrahmen Bundesnetzagentur erwähnt.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `42b9d842341d892d42d0`

**Befund:** Angaben zu staatlichen Zuschüssen (bis zu 70 %) und deren Auswirkung auf den Eigenanteil fehlen eine Quellenangabe.

**Frühere Entscheidung (2026-11-04):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 04.11.2026)

> Preisannahmen als Modellrechnung mit Annahmen gekennzeichnet; Förderhinweis (bis 70 %) mit Quellenangabe versehen; Wärmepumpen-Tarif relativiert; Regulierungsrahmen Bundesnetzagentur erwähnt.

- Heute in Zeile 13: 70 % – gekennzeichnet („beispielrechnung“)

### `5c63bac8285f4680dae4`

**Befund:** Staatliche Zuschüsse senken deinen Eigenanteil in der Beispielrechnung unten um bis zu 70 %

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 13: 70 % – gekennzeichnet („beispielrechnung“)

### `866d8b711dc2de369444`

**Befund:** Hinweis, dass ein spezieller Stromtarif für Wärmepumpen die Kosten senkt, wird nicht durch eine Quelle belegt.

**Frühere Entscheidung (2026-11-04):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 04.11.2026)

> Preisannahmen als Modellrechnung mit Annahmen gekennzeichnet; Förderhinweis (bis 70 %) mit Quellenangabe versehen; Wärmepumpen-Tarif relativiert; Regulierungsrahmen Bundesnetzagentur erwähnt.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `9699ad0b7d870208a4bb`

**Befund:** Die Wärmepumpe spart dir in dieser Beispielrechnung 375 € pro Jahr an reinen Heizkosten

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 169: 375 € – gekennzeichnet („beispielrechnung“)

### `bd4c46a336f33a639f05`

**Befund:** Preisannahmen für Strom (30 ¢/kWh), Gas (10 ¢/kWh) und CO₂‑Aufschlag (5 ¢/kWh) werden ohne belegbare Daten präsentiert.

**Frühere Entscheidung (2026-11-04):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 04.11.2026)

> Preisannahmen als Modellrechnung mit Annahmen gekennzeichnet; Förderhinweis (bis 70 %) mit Quellenangabe versehen; Wärmepumpen-Tarif relativiert; Regulierungsrahmen Bundesnetzagentur erwähnt.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `e76768fdef3ef5afa026`

**Befund:** Die behauptete Amortisationsdauer von 10‑12 Jahren für eine Wärmepumpe basiert auf einer Modellrechnung ohne nachweisbare Quelle.

**Frühere Entscheidung (2026-11-04):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 04.11.2026)

> Preisannahmen als Modellrechnung mit Annahmen gekennzeichnet; Förderhinweis (bis 70 %) mit Quellenangabe versehen; Wärmepumpen-Tarif relativiert; Regulierungsrahmen Bundesnetzagentur erwähnt.

- Heute in Zeile 14: 12 Jahre – **ohne** Kennzeichnung

## `2026-10-23-stromkosten-senken-clevere-haushaltsgeraete-im-ueberblick`

- Offene Live-Befunde: **5**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `1eae5c7e2bbd95a3362c` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Tabelle mit konkreten kWh‑Werten und Euro‑Ersparnissen für neue vs. alte Geräte. |
| `8547ce3daa75aabb30d4` | luecke | **neu** | 40 ct in Zeile 9 gekennzeichnet · 52 € in Zeile 74 gekennzeichnet | Annahme von 40 ct/kWh und daraus resultierende Jahres‑Ersparnis von 52 € für einen Kühlschrank‑Tausch. |
| `c8b197692bd0023c87bf` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Behauptung, dass ein neuer Wärmepumpentrockner „sogar noch schneller“ die Anschaffungskosten amortisiert. |
| `e40a2ee5c7baa5f8567b` | luecke | **neu** | 40 % in Zeile 9 gekennzeichnet | Sparsame Geräte senken deinen Verbrauch in der Beispielrechnung unten um bis zu 40 %. |
| `feb71513c6fb7064dc92` | luecke | **neu** | 30 % in Zeile 10 gekennzeichnet | Der Stromverbrauch von Kühlschrank und Waschmaschine macht in der Modellrechnung rund 30 % der Kosten im Haushalt aus. |

### `1eae5c7e2bbd95a3362c`

**Befund:** Tabelle mit konkreten kWh‑Werten und Euro‑Ersparnissen für neue vs. alte Geräte.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `8547ce3daa75aabb30d4`

**Befund:** Annahme von 40 ct/kWh und daraus resultierende Jahres‑Ersparnis von 52 € für einen Kühlschrank‑Tausch.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 9: 40 ct – gekennzeichnet („beispielrechnung“)
- Heute in Zeile 74: 52 € – gekennzeichnet („modellrechnung“)

### `c8b197692bd0023c87bf`

**Befund:** Behauptung, dass ein neuer Wärmepumpentrockner „sogar noch schneller“ die Anschaffungskosten amortisiert.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `e40a2ee5c7baa5f8567b`

**Befund:** Sparsame Geräte senken deinen Verbrauch in der Beispielrechnung unten um bis zu 40 %.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 9: 40 % – gekennzeichnet („beispielrechnung“)

### `feb71513c6fb7064dc92`

**Befund:** Der Stromverbrauch von Kühlschrank und Waschmaschine macht in der Modellrechnung rund 30 % der Kosten im Haushalt aus.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 10: 30 % – gekennzeichnet („modellrechnung“)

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

- Offene Live-Befunde: **3**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `0d1977a0b6a7b59136f2` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Die Bezeichnung als 'beste Tarife' ist ein Superlativ ohne messbare Daten oder eigene Vergleichsmetrik. |
| `228ef205074fdc3fb4b3` | luecke | **neu** | 6 % in Zeile 59 ohne Kennzeichnung | Der Heiz-Faustwert (6 % Ersparnis pro Grad) fehlt in der angegebenen Quelle und ist nicht am Satz belegt. |
| `d7c301604b02d49e8d65` | luecke | **neu** | 30 % in Zeile 7 gekennzeichnet | Der behauptete Budgetanteil von 30 % für Energie ist ein spezifischer Marktwert, der in der angegebenen Quelle nicht… |

### `0d1977a0b6a7b59136f2`

**Befund:** Die Bezeichnung als 'beste Tarife' ist ein Superlativ ohne messbare Daten oder eigene Vergleichsmetrik.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `228ef205074fdc3fb4b3`

**Befund:** Der Heiz-Faustwert (6 % Ersparnis pro Grad) fehlt in der angegebenen Quelle und ist nicht am Satz belegt.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

- Heute in Zeile 59: 6 % – **ohne** Kennzeichnung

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

## `2026-10-28-flugvergleich-im-winter-so-findest-du-echte-billigfluege`

- Offene Live-Befunde: **4**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `381dd90113dd1ee72f39` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Das Versprechen, 'alle Gebühren' auf Portalen zu sehen, ist ohne Messgröße unpräzise, da Portale systembedingt nur ei… |
| `4483a81dd1c292034cd0` | praezision | **neu** | kein Wert genannt (Aussage/Präzision) | Die Warnung vor einer 'sehr hohen Strafgebühr' am Gate ist ein Superlativ ohne messbare Daten oder konkrete Preisbeis… |
| `6f4b591e9cadb27adf49` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Bei der Erwähnung von Stornierungen durch Airlines fehlt der Hinweis auf den rechtlichen Rahmen (z. B. EU-Fluggastrec… |
| `cf60024b74a5e86b50c0` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Die statistische Aussage zur Preisgünstigkeit von Dienstag und Mittwoch ist eine Marktprognose ohne Beleg in der gena… |

### `381dd90113dd1ee72f39`

**Befund:** Das Versprechen, 'alle Gebühren' auf Portalen zu sehen, ist ohne Messgröße unpräzise, da Portale systembedingt nur eine Marktauswahl zeigen.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `4483a81dd1c292034cd0`

**Befund:** Die Warnung vor einer 'sehr hohen Strafgebühr' am Gate ist ein Superlativ ohne messbare Daten oder konkrete Preisbeispiele.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `6f4b591e9cadb27adf49`

**Befund:** Bei der Erwähnung von Stornierungen durch Airlines fehlt der Hinweis auf den rechtlichen Rahmen (z. B. EU-Fluggastrechte).

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

### `cf60024b74a5e86b50c0`

**Befund:** Die statistische Aussage zur Preisgünstigkeit von Dienstag und Mittwoch ist eine Marktprognose ohne Beleg in der genannten Quelle.

**Frühere Entscheidung:** keine – dieser Befund ist neu.

Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.

## `2026-11-05-waschmaschine-beladen-weniger-kosten-bei-jedem-waschgang`

- Offene Live-Befunde: **5**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `4284fd2d9c9005e7af8f` | praezision | 2026-11-12 · 3. Entscheidung | kein Wert genannt (Aussage/Präzision) | Behauptung, dass Überladung der Maschine zu schnellerem Verschleiß und teuren Reparaturen führt, wird ohne konkrete D… |
| `84e247f17354e224c973` | praezision | 2026-11-12 · 3. Entscheidung | kein Wert genannt (Aussage/Präzision) | Aussage, dass das richtige Beladen allein die Fixkosten senkt, ohne weitere Maßnahmen, ist ein pauschales Leistungsve… |
| `a2a7dc69f10393af6531` | luecke | 2026-11-12 · 3. Entscheidung | nicht mehr im Text: 0,40 €, 0,005 € · 0,9 kWh in Zeile 30 gekennzeichnet · 0,6 kWh in Zeile 131 ohne Kennzeichnung · 22 € in Zeile 128 ohne Kennzeichnung | Die Modellrechnung (0,9 kWh/50 L bei vollem Waschgang, 0,6 kWh/35 L bei halbem Waschgang, Strompreis 0,40 €/kWh, Wass… |
| `cb794331f1cc0c715a55` | luecke | 2026-11-12 · 3. Entscheidung | 5 € in Zeile 30 gekennzeichnet | Die Aussage, dass bei 4 Waschgängen pro Woche ein durchschnittlicher Haushalt rund 5 € jährlich an Strom‑ und Wasserk… |
| `e6729081522126e972c2` | luecke | 2026-11-12 · 3. Entscheidung | nicht mehr im Text: 15 % · 80 % in Zeile 141 gekennzeichnet | Angabe, dass ein optimal beladener Trommel (ca. 80 % Kapazität) bis zu 15 % weniger Wasser und Energie verbraucht, wi… |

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
- Heute in Zeile 131: 0,6 kWh – **ohne** Kennzeichnung
- Heute in Zeile 128: 22 € – **ohne** Kennzeichnung

### `cb794331f1cc0c715a55`

**Befund:** Die Aussage, dass bei 4 Waschgängen pro Woche ein durchschnittlicher Haushalt rund 5 € jährlich an Strom‑ und Wasserkosten spart, ist nicht mit einer Quelle belegt.

**Frühere Entscheidung (2026-11-12):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 12.11.2026)

> Paket A, entschieden am 12.11.2026: Die alte „rund 5 € im Modelljahr“-Aussage existiert nicht mehr; der Artikel rechnet 100 volle gegen 200 halbe Ladungen und kommt auf 28 bis 42 € pro Jahr – ausgewiesen als Ergebnis der Modellrechnung. Beleg für den Preisanteil ist die BDEW-Strompreisanalyse (Q3 im Artikel).

- Heute in Zeile 30: 5 € – gekennzeichnet („modellrechnung“)

### `e6729081522126e972c2`

**Befund:** Angabe, dass ein optimal beladener Trommel (ca. 80 % Kapazität) bis zu 15 % weniger Wasser und Energie verbraucht, wird nicht durch eine Quelle belegt.

**Frühere Entscheidung (2026-11-12):** Frank Hartung (Herausgeber-Auftrag über Arena-Session, 12.11.2026)

> Paket A, entschieden am 12.11.2026: Die „bis zu 15 %“-Angabe ist entfallen. Der Artikel nennt seine Annahmen und sagt in der Kurzantwort ausdrücklich, dass es eine Rechnung mit Quellenwerten und keine Messung im Haushalt ist. Beleg: BDEW-Strompreisanalyse (Q3); Verbrauchswerte sind als Quelle bzw. Szenario benannt.

- Im heutigen Text nicht mehr vorhanden: 15 %
- Heute in Zeile 141: 80 % – gekennzeichnet („modellrechnung“)

## `2026-11-10-fenster-abdichten-so-stoppst-du-zugluft-an-alten-rahmen`

- Offene Live-Befunde: **3**

| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |
|---|---|---|---|---|
| `2e13614d0439afbe45d7` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Ein Haus braucht immer einen gewissen Luftaustausch; hermetisches Verschließen erhöht Luftfeuchtigkeit |
| `33bbada850220b68555f` | luecke | **neu** | kein Wert genannt (Aussage/Präzision) | Abdichten reduziert Schall von außen |
| `ad78f8828672acd54a15` | luecke | **neu** | 2 Jahre in Zeile 59 gekennzeichnet | Schaumstoffstreifen halten nur 1‑2 Jahre |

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

- Heute in Zeile 59: 2 Jahre – gekennzeichnet („beispielrechnung“)

---

## Schließweg (eine Zeile je Befund)

```bash
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1b7c9b9cac0290f71242 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ee260c27a6bfdd60fa04 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 124ff2c3cd3917c274aa --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 4b611238687bb34809ab --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 7bdec96c0329769bebe6 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 96b77913f7e4f800b6ed --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a56734aa032e0ed9e0c4 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1d4095501e717fb30d7b --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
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
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 437b809ffbf41e5af434 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 9fbacd9942c2dfa1447f --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c09ab92c281899e5eb51 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d1c2882100e34a8e3f00 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden da30cbb5fbc8c801daf0 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden db8a69f08dc0020adebd --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e834f4702e87194affe7 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 29eea3c457afaba3d7bd --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 8a0df5531569ec042ec4 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden bda1b543db068b3e00ff --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3a3269aa4a2e95d780ad --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c3ff13d7ca048da95112 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ec052a0155f98740a3b5 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ee3a722844f4b84b84b8 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1dbeb2f8c51e78d11d49 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 33e736ac6afe996b491a --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 96b7b7768d402884810c --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a25bb6bbcb25ba8b0e22 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden f94f8ba1e4342e67e45a --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 991bda7b2298b751f4e6 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ae71596724d7a243217b --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 43470330b3b48c9cee49 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 8ddc1025e45be176ad3a --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 95d6d2877620e5a056ce --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ab16029999747466a638 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden b057dee3603e09f494b5 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 91894b9b1535765acdca --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden f7b9c93c6a9be1368b06 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 4afb8daed73677ee6224 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 9eb9a90899cc8ca66020 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden b4bd085bc84a6131b644 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden baed76dc211bd15dd46f --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d7c3cfb422310cf26ca6 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 7bcf175b7cea3864945f --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 86eddc83fca5e493c162 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d5fb8c9586bba14c7d5c --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden dc6c6317742d5982ffa4 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3fe383f6d452737f66f2 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 7bba759bbb4ca14c7f35 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e8e32a383b6f803cc8d4 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 8f979be0c97c3b1b430f --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 98d628db587d892c4b1b --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a695026c0271f3b73c46 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ae5c1cc959922995cf1b --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 0b4755213f0c38321710 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3e0c5fa74179e97866b8 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ae90ebae2842ff9f97f1 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden b2611d9120121d0ad785 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden fcb8168c18bd423c5180 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3ad12cdcf94bd8459bd8 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 14a502160c6c539cc949 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 278d89267d9122a1e9d8 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 450c3aa629342062825e --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 6f15e221c937801bf8c6 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 7601167c9f3560093fb0 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 7efbcd7a4275fe1577bb --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 955e7ce750cd60cbfb4c --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 971a719f94ca492f640e --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 9bb3978a2857df956e0c --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden cb5a134476563731ba2f --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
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
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3f0a88ede9d44ee910cb --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 51e259fd2d8582e774f7 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 55f8eeedc587cf0895ee --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 009906e47bcc8265b36a --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e0293a43782c64955b27 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 5a1bf10697f58e5fe14a --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e48f9237cff6397c49a6 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden f6de6b078d49f9d42e0e --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 6cb2229c5eb83b02da23 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden f00055a1cb65ee22165f --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 045ff990e44a7035e9a0 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 8919c2d1145af782d17a --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c39938841291b1e9e140 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 7a87eaaa2b863ba8cc46 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 9d67a5e6bd11212c7c1e --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a54abc1cad73d20fb689 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a7d1cf6485921e117919 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a7f69a854430d62a4a3e --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3eab428a91b1b16b7df8 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 7da9383cbc6a45e1a3ac --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden da7852bcca291061c39b --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 0aa915539d57841e5014 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 4f72f4588ad6b244e421 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 5e1be48085014a836807 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 6fdf31c3b68b6122bd0d --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ad92ffe623820d88fbed --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ba5dce2d58340a2e130a --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c27c182c615bd7ca3b78 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e1e40e9bbbdd109df86e --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 334751e6f61ad0033fe4 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 36759a5efe5e8e5163d0 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 674b00dc56e6fbd80c65 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 942922d1afd7844618e9 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden cbc90c8599328f2fab9b --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d41f0d5ce8798df0211b --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e139d0769faadd04392a --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 68afba3e6a16a364ce45 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden dc5ff05c5dda79d01373 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 5c096f87730532352820 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 06bc5a6bc11098317697 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 471944cae24a034c7c00 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 780af701a2eaa465d46a --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 33278b9e7942ebfdbbac --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 6ad7358a9afcfef3babb --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 7c375a3e1a9bfab1468c --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ea11d36614fa115503b4 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden f7b1c869dd8e442eaf16 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 04e40219cb4ff593b415 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1779a7cc061ccc054a53 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1b56378df8e0324814ad --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 2d01dc2629ad9c81f569 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 2eaf11bd229f7172ddeb --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3fd64026f55df4965cc9 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 753d85e326de7fc00df0 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 799c93c89a10fc3cf267 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden cd81b3d9001b04c0a4e1 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden cd9dc1437a57dc410aa6 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 6b5921bdc76490587167 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a4ff01e649b789f19e6a --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 0d3a66e46cf1582223b3 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1b5e7d775f46dd8c289b --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 58f03a64adaaf8125959 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 762d9fca4959597198f7 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a7f5f01ef15a38839a0d --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden bcc2bdf06220d5097133 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 02441382ad867abc6391 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 42ccdfc1be1b43090a40 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a67440a0785b3016ff83 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c92de62eaad3f27928c1 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 25d6b9a720f981e8e9df --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3693b612533c24dcd1ea --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c877eeff8842942c0071 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 089b89138417e63a3dcf --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 0f2e858bcc88bc896619 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1158934e7a18c7b2099b --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 13f8cc92fccd1df81bd0 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3716cfd3ab5aec6d774b --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a1617bdcc28149802f6d --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c65cde888121a4bf6bfb --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 26b1c694d76bcc7af50f --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 9593e535bce55f4283e6 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 5204dfa2373f7ace266c --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 7067eabb89a917ae67a4 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden af2ccb4222eeb195222f --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d6c7c3fa163d2d132d7f --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d9c8b522bf1dcaed0340 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e2975509f3f130de0755 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden f1704e45e970a8f4b078 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a10511ed618384aa7b88 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a74029dd4e284794d697 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c45ea4bb1a6f2330679a --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 4d0125136c5b940946e4 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 7aeb2098034d16a46885 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ea97b5dd6695de127fd2 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 7c2624072c861d136c96 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d9d3004fbc05895c3f79 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1dc0f20f9ab3a6b783bc --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 7b94ca07b36c0b7cb1cc --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 985f506ee04087bf7253 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ee321fa37210590f7e9b --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 372bb51051e8bd7c5f71 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 6aaff85e3a7591d0c5b2 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 7e6087a4117a857a92c8 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e28b4ad1f6d608d2ec77 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 34e4bb2acfa235699da5 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 42b9d842341d892d42d0 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 5c63bac8285f4680dae4 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 866d8b711dc2de369444 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 9699ad0b7d870208a4bb --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden bd4c46a336f33a639f05 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e76768fdef3ef5afa026 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 1eae5c7e2bbd95a3362c --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 8547ce3daa75aabb30d4 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden c8b197692bd0023c87bf --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e40a2ee5c7baa5f8567b --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden feb71513c6fb7064dc92 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 04ae33652c1c5eb4e2b8 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 5223a3c7287ff81939cd --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 9800545ae945ec280b34 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden bc0e4f2eb357a682c674 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 0d1977a0b6a7b59136f2 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 228ef205074fdc3fb4b3 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden d7c301604b02d49e8d65 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 3bfeb0118af92a780a47 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ed2161154dcee85da1ee --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden f593fe21275bd9dcefef --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 381dd90113dd1ee72f39 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 4483a81dd1c292034cd0 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 6f4b591e9cadb27adf49 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden cf60024b74a5e86b50c0 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 4284fd2d9c9005e7af8f --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 84e247f17354e224c973 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden a2a7dc69f10393af6531 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden cb794331f1cc0c715a55 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden e6729081522126e972c2 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 2e13614d0439afbe45d7 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden 33bbada850220b68555f --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_ledger.py --entscheiden ad78f8828672acd54a15 --von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"
python3 scripts/faktenfrische_befund_akte.py --schreiben
python3 scripts/release_scorecard.py --live --streng
```

_Jede Entscheidung ist fassungsgebunden: Sie gilt für den heute geprüften
Text (Projektion `betrieb-v4`). Ändert sich ein Satz, öffnet der Befund
erneut – das ist gewollt. Abgeleitete Blöcke und Leerzeilen öffnen nichts._
