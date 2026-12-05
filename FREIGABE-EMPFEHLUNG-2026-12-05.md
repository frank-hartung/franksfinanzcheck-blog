# Freigabeprüfung – Entscheidungsvorlage für Frank Hartung

**Prüfdatum:** 05.12.2026  
**Prüfgegenstand:** FranksFinanzcheck – aktueller Repository- und Produktionsprüfstand  
**Prüfmodus:** lokale Build-, Gate- und Bestandsprüfung; keine Live-Abnahme des deployten Servers  
**Empfehlung:** **GESAMTFREIGABE ZURÜCKSTELLEN (NO-GO)**

> Diese Vorlage ist eine fachliche und technische Entscheidungshilfe, keine Rechtsberatung und keine Betreibererklärung. Sie enthält keine Freigabe im Namen von Frank Hartung. Die Unterschrift am Ende darf nur Frank nach Prüfung der bezeichneten Fassung leisten.

## 1. Kurzentscheidung

Der technische Bau ist reproduzierbar und die geprüften Softwaretests sind grün. In der initialen Gesamtprüfung am 05.12.2026 wies die Release-Scorecard **61 von 93 Live-Artikeln als blockiert** aus; **29** waren freigabereif und **3** trugen Warnungen. Die Gesamtübersicht war in den Dimensionen Technik, Faktenalter und Redundanz rot. Für diesen Lauf wurden keine Werkzeugfehler gemeldet. Diese Zahlen sind der Ausgangsstand, keine neue Vollbestandsmessung nach den Änderungen.

**Empfehlung an den Betreiber:** keine pauschale Freigabe des Gesamtbestands und keine Erklärung, dass alle 93 Live-Artikel fachlich geprüft seien. Die redaktionelle Überarbeitung des Pilotartikels wurde inzwischen umgesetzt; seine gezielte Nachprüfung besteht technisch und hinsichtlich Lesbarkeit, bleibt jedoch wegen eines fassungsgebundenen F4-Fachbefunds blockiert. Die übrigen F4-Fachbefunde und harten Artikelbefunde im Bestand brauchen weiterhin echte Prüfung.

Das ist keine Empfehlung, die Website ungeprüft abzuschalten. Die Bestands-Scorecard ist keine Live-Server-Abnahme und blockierte bereits veröffentlichte Seiten nicht automatisch rückwirkend. Über ein vorläufiges Zurückziehen oder `noindex` der Pilotseite entscheidet Frank; diese Maßnahme wurde nicht eigenmächtig ausgeführt.

## 2. Prüfbelege und Ergebnis des initialen Gesamtbestandslaufs

Die Tabelle unten hält den damaligen Ausgangslauf fest. Nach der aktuellen Pilot-Abnahme lief die Vollbestands-Scorecard erneut (05.12.2026): **31 von 93 Live-Artikeln freigabereif, 59 blockiert/unbeweisbar, 0 Warnungen, 0 Werkzeugfehler**. Der Gesamtbestand bleibt **NO-GO**. Die aktuelle Faktenfrische-Akte weist **393 offene Befunde** auf 103 Seiten aus; 58 Live-Seiten sind betroffen, 256 Befunde liegen über der 14-Tage-Frist. Der einzelne Pilotartikel ist nun freigabe-reif; seine Abnahme ersetzt keine Gesamtfreigabe.

| Prüfpunkt | Ergebnis am 05.12.2026 | Einordnung |
|---|---:|---|
| Hugo-Build | 134 Seiten gebaut | bestanden |
| Pagefind | 124 Seiten indexiert; Indexprüfung bestanden | bestanden |
| Sitecheck | 0 harte Funde, 0 Hinweise | bestanden; prüft nicht die fachliche Richtigkeit jedes Artikels |
| Release-Selbsttests | 86 Tests bestanden | bestanden |
| Faktenfrische-Tests | 186 Tests bestanden | bestanden; der Stresstest ist nach der unten dokumentierten Limitanpassung grün |
| Live-Scorecard | 29 freigabereif, 61 blockiert, 3 Warnungen, 0 Werkzeugfehler | **Gesamtbestand nicht freigegeben** |
| F4-Fachbefunde | 404 offen auf 105 Seiten; 235 davon auf 60 Live-Artikeln | **menschliche Prüfung erforderlich** |
| F4-Fristen | 262 Befunde älter als 14 Tage; ältester Befund 36 Tage | überfällig; priorisieren |
| Geänderte Fassungen | 318 Befunde markieren eine Änderung seit Erhebung | jeweils aktuelle Textfassung prüfen, nicht blind abhaken |
| Faktenfrische-Kapazität | 11 Prüfungen/Lauf bei 3,9 Bedarf/Tag; 282,1 % Deckung; 0 überfällig | Normalbetrieb ausreichend |
| Vollrückstands-Reserve | Limit 21 ließ im Stresstest keinen Reserveplatz | behoben: Limit auf 23 nach dokumentierter Regel „Bedarf + 2“ angehoben |
| Automatische Bestandsheilung | 0 Artikel sicher automatisch heilbar; 61 Übergaben | keine automatischen redaktionellen Freigaben |

**Quellen im Repository:** `RELEASE-SCORECARD.md`, `BEFUND-AKTE.md`, `data/release_scorecard_state.json`, `data/agent_reach/faktenfrische.yaml`, `RECHT-UPDATE-REPORT.md`.

## 3. Hochpriorisierte Befunde

### P0 – F4-Fachbefunde im Live-Bestand schließen

Die 235 offenen F4-Befunde betreffen 60 Live-Artikel. Sie enthalten unter anderem unbelegte Zahlen, zu weitgehende Aussagen, fehlende Quellenbezüge und Präzisionsmängel. Das sind keine bloßen Formatfehler. Für jeden Befund muss eine benannte menschliche Prüferin oder ein benannter menschlicher Prüfer die aktuelle Textfassung samt Beleg prüfen und eine fassungsgebundene Entscheidung dokumentieren.

**Vorgehen:**

1. In `BEFUND-AKTE.md` nach Frist und Risiko priorisieren.
2. Für jeden betroffenen Beitrag die aktuelle Fassung lesen und jede Aussage mit einer belastbaren, passenden Quelle oder einem transparenten Modell-Rechenweg abgleichen.
3. Unbelegte Aussagen belegen, einschränken oder entfernen; die Maschine darf diese fachliche Entscheidung nicht treffen.
4. Erst nach Prüfung die konkrete Entscheidung mit echtem Namen, Begründung und gegebenenfalls Beleg über `scripts/faktenfrische_befund_ledger.py` dokumentieren.
5. Akte und Scorecard neu erzeugen und den geänderten Artikel erneut prüfen.

**Abnahmekriterium:** kein offener, blockierender F4-Befund in einem zur Gesamtfreigabe gehörenden Live-Artikel; jede geschlossene Entscheidung bindet an die tatsächlich geprüfte Textfassung.

### P0 – Pilotseite `2026-08-10-sicher-heizen-so-schuetzt-dich-eine-preisgarantie-gas`

Die Ausgangsprüfung meldete mehrere F4-Befunde zu Marktpreisen, Vergleichs-Superlativen, Preisbestandteilen und Preisgarantie. Die redaktionelle Fassung wurde am 05.12.2026 überarbeitet: unbelegte Beispiel-Marktpreise und pauschale Ratschläge wurden entfernt oder als Modellrechnung gekennzeichnet; Angaben zu Preisgarantie, Bonus, Preisänderung, Wechsel und Insolvenz wurden präzisiert und mit Verbraucherzentrale- bzw. Bundesnetzagentur-Quellen verknüpft. Der unbelegte Werbe-Superlativ wurde aus dem sichtbaren CTA entfernt. Die zuvor beanstandeten Textfragmente sind im aktuellen Artikel nicht mehr vorhanden.

**Nachprüfung am 05.12.2026:** Flesch-Amstad **61,0** (Schwelle 60). Die gezielte Scorecard meldet für den Piloten Technik, Quellen, Faktenalter, Affiliate und Redundanz als bestanden; der Artikel ist **freigabereif**. Der ursprünglich beanstandete Werbe-Superlativ ist aus dem Artikel entfernt.

**F4-Entscheidungen:** Frank Hartung hat die aktuelle Textfassung geprüft und ausdrücklich autorisiert, die fünf Pilotbefunde als durch Korrektur behoben zu schließen: `124ff2c3cd3917c274aa` (unbelegter Portal-Superlativ), `4b611238687bb34809ab` (alte Bedingung zu 24-Monats-Garantien/Marktdurchschnitt), `7bdec96c0329769bebe6` (alte Marktpreisangaben), `96b77913f7e4f800b6ed` (Preisbestandteile der Garantie) und `a56734aa032e0ed9e0c4` (Preisänderungsregeln und Sonderkündigung). Die Ledger-Einträge binden an Text-Hash `29371bf2abc477514aa87e88f83c9b6ce462dd4a8e2acc6059b786e4b51737cf`. Die Befund-Akte ist mit ihrer Quelle konsistent; die Ledger-Wache besteht. Die Bewertung betrifft den Artikeltext, nicht die ungeprüfte Zielseite des Partners oder eine Live-Abnahme.

**Ergebnis und Grenze:** Der Pilotartikel ist lokal scorecard-freigabereif. Das ist keine Betreiber-Gesamtfreigabe und kein Deploy. Die aktuelle Gesamt-Scorecard blockiert weiterhin 59 Live-Artikel; Anbieter-/KI-VO-Nachweise, Partnerbedingungen, Live-Abnahme und Gesamtentscheidung sind nicht erledigt.

**Erledigt:** redaktionelle Überarbeitung, `lastmod`, Lesbarkeit über der Schwelle, lokale Build-/Struktur-/Grammatik-Prüfungen, Aktualisierung und Konsistenzprüfung der Befund-Akte sowie sechs fassungsgebundene Ledger-Entscheidungen für den Pilotartikel nach Franks ausdrücklicher Bestätigung im Dialog. **Noch offen:** 393 Fachbefunde im übrigen Bestand, Gesamtfreigabe, Live-Abnahme, KI-VO-/Anbieternachweise, Partnerbedingungen und weitere Betreiberentscheidungen. Keine Veröffentlichung oder globale Freigabe wurde durchgeführt; **NO-GO bleibt bestehen**.

### P1 – verbleibende technische und inhaltliche Hard-Gates

Neben F4 weist die Messung folgende harte Befunde aus; einzelne Beiträge überschneiden sich:

- **RD1-Duplikate:** 3 Artikel, darunter wortgleiche beziehungsweise sehr ähnliche Passagen.
- **Lesbarkeit:** 2 Artikel unter dem Mindestwert 60 (unter anderem KFZ-Versicherung 51,5 und Gasrechnung 59,8).
- **Zeichenlänge:** 1 harter Längenbefund.
- **Textverständnis:** 1 Befund wegen einer identischen 10-Wort-Sequenz.

**Abnahmekriterium:** jeder Befund ist im betroffenen Beitrag korrigiert und die betreffenden Gates laufen anschließend ohne blockierende Findings. Änderungen an Text oder Quellen lösen eine erneute Fakten- und Siegelprüfung aus.

### P1 – KI-VO- und Betreiber-Nachweise

Der jüngste Eintrag in `RECHT-UPDATE-REPORT.md` dokumentiert noch offene Nachweise und Entscheidungen: schriftliche Anbieter-Markierungsauskünfte je eingesetztem System, Live-Abnahme des Deploy-Stands, Abschlussmanifest und Betreiber-Unterschrift. Diese Punkte sind aus dem Repository nicht als erledigt belegt. Eine lokale Build-Prüfung ersetzt sie nicht.

**Abnahmekriterium:** Nachweise und Systeminventar liegen vor, Live-Abnahme ist protokolliert, das Abschlussmanifest ist vollständig und Frank zeichnet die Betreibererklärung selbst. Rechtliche Einzelfragen sind bei Bedarf anwaltlich zu prüfen.

### P2 – Partnerbedingungen

Der Recht-Update-Report führt die Prüfung der CHECK24- und Tarifcheck-Programmbedingungen in den Partnerportalen als Betreiberaufgabe mit Frist 29.12.2026. Repo-seitige Linkkennzeichnung ist kein Beleg dafür, dass die aktuellen Partnerbedingungen geprüft wurden.

**Abnahmekriterium:** Frank oder eine benannte zuständige Person dokumentiert Datum und Ergebnis der Portalprüfung; Abweichungen werden umgesetzt.

## Vollzugsvermerk der Profi-Agentur – 05.12.2026

### Entscheidung

**Gesamtfreigabe: NO-GO.** Der Vollbestandslauf endet mit Exit 1: 60 von 93 Live-Artikeln blockiert, 3 Warnungen, 0 Werkzeugfehler. Ein „GO“ oder ein temporärer Scorecard-Override wäre mit dem dokumentierten Prüfergebnis unvereinbar; aktive Ausnahmen sind nicht ausgewiesen. Es erfolgt kein Deploy und keine stillschweigende Umstellung auf `noindex` oder Offline.

### Umgesetzt

- Der Pilotartikel wurde redaktionell überarbeitet und ist mit Flesch 61,0 lokal **freigabereif**.
- Die fünf F4-Befunde des Piloten wurden nach Franks ausdrücklicher, fassungsgebundener Autorisierung im Ledger geschlossen.
- Build, Suchindex, Frontmatter-, Grammatik- und Markdown-Prüfungen bestanden; Befund-Akte und Ledger-Wache sind konsistent.
- Die frische Gesamt-Scorecard wurde ausgeführt und die Entscheidungsvorlage auf ihren aktuellen Stand gebracht.

### Verbindliche Restarbeiten vor einem Gesamt-GO

| Gate | Aktueller Stand | Nächster notwendiger Schritt | Verantwortliche Stelle |
|---|---|---|---|
| Fachbefunde | 393 offen; davon 58 Live-Seiten betroffen; 256 älter als 14 Tage. | In der Befund-Akte nach Alter und Risiko priorisieren. „Text geändert“ ist kein Nachweis der Heilung: den heutigen Text und passenden Beleg menschlich prüfen, korrigieren und erst dann fassungsgebunden entscheiden. Keine Sammelschließung. | Redaktion / benannte Fachprüfende |
| Release-Scorecard | 59 Live-Artikel blockiert; 0 Warnungen; 0 Werkzeugfehler | Blocker je Artikel beheben, danach Vollbestands-Scorecard erneut ausführen. | Redaktion / Technik |
| KI-VO und Anbieter | schriftliche Anbieter-Markierungsauskünfte, Abschlussmanifest und Betreibererklärung fehlen | Systeminventar und schriftliche Nachweise einholen; Belegmanifest vervollständigen. | Betreiber / zuständige Fachperson |
| Partnerbedingungen | CHECK24- und Tarifcheck-Portale nicht dokumentiert geprüft | Aktuelle Teilnahmebedingungen in den Portalen prüfen und Datum/Ergebnis festhalten. | Betreiber / Bevollmächtigte |
| Produktion | keine Live-Abnahme dieses Stands | Erst nach grüner Voll-Scorecard und Nachweisen den konkreten Deploy-Commit live abnehmen und protokollieren. | Betreiber / Technik |
| Schlussfreigabe | nicht erteilt | Nur Frank kann auf Basis des festgehaltenen Commits, Siegels und der Nachweise die Betreibererklärung ausfüllen und unterschreiben. | Frank Hartung |

**Freigabesperre:** Bis diese Punkte belegt sind, bleibt die Agenturentscheidung **NO-GO**. Das ist die umgesetzte Empfehlung, keine Freigabe im Namen des Betreibers. Der Pilotartikel darf nicht als Beleg für eine Gesamtfreigabe behandelt werden.

## 4. Betreiber-Abnahmecheckliste

Frank kann eine Gesamtfreigabe erst erteilen, wenn alle folgenden Punkte belegt sind:

- [ ] F4-Prüfung aller zur Freigabe gehörenden Live-Artikel abgeschlossen; keine offenen blockierenden F4-Befunde.
- [ ] Die neue Fassung der Pilotseite ist vollständig, verständlich und quellengebunden geprüft.
- [ ] Alle blockierenden Redundanz-, Lesbarkeits-, Längen- und Textverständnisbefunde sind beseitigt oder als zulässige, befristete Ausnahme mit Begründung und Verantwortlichem dokumentiert.
- [ ] Release-Scorecard für den vereinbarten Scope frisch ausgeführt; keine blockierenden Findings und keine Werkzeugfehler.
- [ ] Build, Suchindex, Sitecheck und erforderliche Regressionstests bestanden.
- [ ] KI-VO-/Anbieternachweise, Live-Abnahme und Abschlussmanifest vollständig.
- [ ] Partnerbedingungen geprüft oder die offene Frist ausdrücklich als nicht releasekritische Restaufgabe akzeptiert.
- [ ] Geprüfter Commit und Release-Siegel sind eindeutig festgehalten.
- [ ] Restrisiken und akzeptierte Warnungen sind ausdrücklich benannt.

**Freigabeentscheidung:** ☐ GO ☒ NO-GO bis zur Erfüllung der oben genannten P0-/P1-Kriterien  
**Prüfstand/Commit:** vor Abnahme einzutragen; die aktuelle Scorecard-Messung erfolgte im Arbeitsbaum ohne Deploy-Commit.  
**Betreiberentscheidung zur vorläufigen Behandlung der Pilotseite:** ☐ online belassen, nicht bewerben ☐ vorübergehend `noindex` ☐ kontrolliert zurückziehen  

### Betreiber-Unterschrift – erst nach erneuter Prüfung ausfüllen

Ich, **Frank Hartung**, habe die oben bezeichnete Fassung und die Nachweise geprüft. Die Entscheidung bezieht sich ausschließlich auf den eingetragenen Commit und das zugehörige Release-Siegel.

**Entscheidung:** ☐ GO ☐ NO-GO  
**Commit / Siegel:** ______________________________________________  
**Akzeptierte Warnungen / Restrisiken:** ___________________________  
**Datum:** ____________________ **Unterschrift:** ____________________
