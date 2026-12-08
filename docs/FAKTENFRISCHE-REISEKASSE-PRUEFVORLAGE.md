# Prüfvorschlag: Reisekasse-Befunde und Rechercheabbruch

Stand der Recherche: 08.12.2026. Die Betreiberfreigabe für die drei
Entscheidungen zur geprüften Fassung erfolgte im Arena-Dialog am 08.12.2026.
Die fassungsgebundenen Entscheidungen sind mit Begründung und Quelle in
`data/faktenfrische_entscheidungen.yaml` dokumentiert. Diese Vorlage ersetzt
keine rechtliche Prüfung und gilt nicht automatisch für spätere Fassungen.

## Gegenstand und Grenzen

Geprüfte lokale Artikeldatei: `content/posts/2026-10-25-strategisch-sparen-so-kannst-du-deine-reisekasse-fuellen/index.md`, Datei-SHA-256
`1b3cc5bca0062de5d9787d6842eb769170e3fd8a4777da901509db1c39321ea4`.
Der Datei-Hash dient nur der Wiedererkennung dieser Arbeitskopie; die
Ledger-Prüfversion ist ein eigener, nicht austauschbarer Hash. Vor einer
Entscheidung den aktuellen Text und die aktuelle Ledger-Fassung erneut prüfen.
Die offenen IDs und Textanker stammen aus der bestehenden Befundakte.

| ID | Beobachtung am Text | Rechercheansatz und offene Entscheidung |
|---|---|---|
| `2733677ffe11162d739f` | Anker: „Hole Angebote ein und zähle alles zusammen: Gepäck, Transfer, Parken, Gebühren, Puffer.“ Der Anker behauptet keine konkrete Bahnpreisstatistik. | Der [vzbv](https://www.vzbv.de/pressemitteilungen/bahnpreise-werbung-guenstig-realitaet-teurer) beschreibt eine Untersuchung bestimmter Fernverkehrsverbindungen und Einschränkungen der Preisnachvollziehbarkeit. Redaktionell entscheiden, ob ein solcher Zusatz zum allgemeinen Budgetrat nötig und aktuell ist; nicht als pauschale Aussage über alle Fahrten wiedergeben. |
| `91c0225e11ffb4e26277` | Der Anker behandelt allgemein Pauschalreiserecht; er nennt weder AIDA noch eine allgemeine Quarantänekosten-Regel. | Die [Verbraucherzentrale](https://www.verbraucherzentrale.de/verbandsklagen/klage-gegen-aida-cruises-german-branch-of-costa-crociere-spa-110426) führt die konkrete Klage und ein Urteil vom 22.07.2026 auf. Die bloße Registerseite belegt nicht ohne weitere Prüfung Reichweite und Rechtskraft der im Befund behaupteten allgemeinen Regel. Vor einem Rechtszusatz Urteil und Verfahrensstand fachlich prüfen. |
| `ddb26601f48978f2e04f` | Der Anker „Ein Endpreis schlägt jeden Bonus“ steht in einer allgemeinen Cashback-Tabelle; er nennt weder Volotea noch eine gerichtliche Entscheidung. | Die [Verbraucherzentrale](https://www.verbraucherzentrale.de/verbandsklagen/klage-gegen-volotea-sl-98096) dokumentiert ein Verfahren zu einem nur für Mitglieder verfügbaren beworbenen Flugpreis und nennt das LG Berlin II und den 02.04.2026. Die Registerseite allein belegt nicht, dass alle Rabatte mit kostenpflichtigem Bonusprogramm unzulässig sind; genaue Entscheidung und Rechtskraft vor Verwendung prüfen. |

Die redaktionelle Entscheidung lautet für diese Fassung: keine der drei
pauschalen Aussagen ergänzen. Dass ein Thema nicht genannt wird, beweist weder
seine Unwichtigkeit noch, dass ein Fachbefund generell falsch ist.

## Abbruch Stromanbieter-Recherche

Im lokalen Dossier zum Artikel `2026-10-23-stromanbieter-wechseln-und-bis-zu-300-euro-sparen` stehen ein Jina-Abruf mit HTTP 401 und eine unvollständige
Modellprüfung (Gemini HTTPError, Groq ohne verwertbare Antwort, Cloudflare
HTTPError). Das beweist weder, dass alle Schlüssel ungültig sind, noch einen
allgemeinen Ausfall der Bundesnetzagentur. Die bestehende Queue führt den
nicht abgeschlossenen Lauf zu Recht als Arbeit; der Datensatz darf nicht zur
optischen Begrünung geändert werden.

Für die Betriebsprüfung: den konkreten Actions-Lauf und seine Ausgaben im
Betreiberkonto ansehen, Jina- und Modelltransport getrennt prüfen, keine
Schlüsselwerte in Logs oder Chat kopieren. Erst ein neuer vollständiger Lauf
mit belastbaren Quellen und gültiger Fachprüfung kann den Abbruch ersetzen.
Die lokalen Netzwerkbeschränkungen erlauben keinen Nachweis dieses Live-Wegs.
