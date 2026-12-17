# Empfehlung: Dauerbetrieb des Blogs mit vertretbarer Betreiberlast

**Agentur-Einschätzung · 17.12.2026 · Gegenstand:** Anforderungen aus #1028
gegenüber dem Betreiberziel „dauerhaft einfach".
**Keine Rechtsberatung. Behauptet keine Konformität.** #1028 bleibt offen,
solange echte Belege fehlen; nichts hiervon ersetzt Live-Abnahme (§4) oder
Betreiberfreigabe (§5.2).

---

## 1. Ziel des Betreibers, aufgenommen wie gesagt

> „Der Betreiber möchte dauerhaft keinen technisch komplizierten Blog, der
> menschliche Freigaben fordert und ihm Dokumentationspflichten, wie die
> Anbieter-Briefe ihm abverlangt. Wenn beides von einem Anfänger des Blogs und
> Blogbetreiber dauerhaft erwartet wird, kann das Blogprojekt dauerhaft
> begraben werden."

Zerlegt in drei Einzelanforderungen:

| | Anforderung |
|---|---|
| **E1** | dauerhaft keine technische Komplexität im Alltag |
| **E2** | dauerhaft keine menschlichen Freigaben im Alltag |
| **E3** | dauerhaft keine aufwendigen Dokumentationspflichten wie Anbieter-Briefe |

## 2. Befund: was davon ist heute schon erfüllt

Gemessen am 17.12.2026 gegen den laufenden Betrieb:

| | Ist-Zustand | Bewertung |
|---|---|---|
| **E1** | 16 KI-Prüfschritte laufen in jeder Deployment-Kette, zusätzlich Provenienz-Wache und täglicher Fristen-Check. Gemessen: Register-Gate exit 0, Abzeichnungs-Wache GRÜN mit 0 Blockern, Fristen-Check der letzten Läufe success, Auslieferung auf GitHub Pages success. Sie prüfen nichts, Sie installieren nichts, Sie pflegen keine Konfiguration. | **erfüllt** |
| **E2** | Im laufenden Betrieb gibt es **keinen einzigen menschlichen Freigabeschritt**: Push nach `main` → automatische Prüfung → automatische Auslieferung. Der eine Befehl `ki_pflege.py` ist eine Bequemlichkeits-Zusammenfassung, kein Schutz — die Schutz-Gates laufen im Deploy ohnehin mit. | **erfüllt** |
| **E3** | Für den **laufenden Betrieb entfällt sie vollständig**: Solange Sie den Nachweis nicht abschließen, müssen Sie keine Briefe schreiben. Offene Einträge sind vom Gate ausdrücklich erlaubt (exit 0, gemessen). Für den **Abschluss** von #1028 ist sie nicht ersetzbar — Antworten können nur von den Anbietern kommen, nicht aus unserem Haus. | im Betrieb **erfüllt**, beim Abschluss **nicht erfüllbar** |

**Kernsatz:** Der aufwendige Teil — die ganze Technik — ist bereits gebaut und
kostet Sie dauerhaft nichts. Der menschliche Teil fällt **nur beim Abschluss
von #1028** an, und nur dann, wenn Sie ihn wollen.

## 3. Was beim Abschluss dauerhaft nicht vermeidbar wäre

Falls der Nachweis je geschlossen werden soll, braucht es genau drei Dinge —
nicht technisch, sondern menschlich, und **einmalig**, nicht dauerhaft:

1. **Sechs kurze Anfragen** an die Anbieter. Die Antworten kann nur jemand
   beschaffen, der sie erhält; wir können Text und Adressen vorbereiten,
   das Senden ist ein Handgriff von etwa zehn Minuten.
2. **Eine Live-Abnahme** nach §4. Der überwiegende Teil ist ein automatisierter
   Lauf (`ki_live_abnahme.py`), den wir machen; der Handteil (Browser,
   Plattform) dauert rund zwanzig Minuten.
3. **Eine Unterschrift** auf einer Seite. Das ist bewusst nicht delegierbar:
   Eine von uns gesetzte Unterschrift wäre keine Freigabe, sondern eine
   Fälschung — genau das verhindert dieses Verfahren.

Geschätzt zusammen **eine Stunde echter Arbeitszeit, einmalig**, mit
Vorbereitung vollständig durch uns. Kein Termin ist heute nötig.

## 4. Vier Wege

### Weg A — Weiterbetrieb im dokumentierten Offenstand **(Empfehlung)**

Sie tun nichts von dem, was Sie nicht wollen. Blog, Publikationen und Schutz
laufen unverändert weiter. Der Nachweis bleibt offen — so seit der
Betreiber-Entscheidung vom 15.12.2026 dokumentiert (Entscheidung 5): Register
`offen`, #1028 nicht geschlossen, Fristen-Workflow nicht gestartet,
Ausnahmezeitraum statt behauptetem Abschluss. Das ist ein korrekter,
nachprüfbarer Zustand, kein Fehler und kein Stillstand.

- **Ihre Last sofort:** null. **Ihre Last dauerhaft:** null (ein optionaler
  Befehl, wenn Sie einmal nachsehen wollen).
- **Ehrliches Risiko:** die Nachweislücke bleibt bestehen. Sie ist benannt,
  datiert und dokumentiert — genau das ist der Unterschied zu einer Lücke,
  die jemand schönt.

### Weg B — einmaliges Freigabefenster, wann immer Sie wollen

Ein gemeinsamer Termin, sobald Sie ihn setzen: Wir legen Briefe,
Abnahme-Lauf und Vorlage vor; Sie senden sechs E-Mails, lesen ein Ergebnis
gegen, unterschreiben eine Seite. Danach gilt wieder Weg A — mit
geschlossenem Nachweis. **Kein Zeitdruck von unserer Seite:** Die Frist ist
ohnehin verstrichen, und der Ausnahmezeitraum ist dokumentiert.

### Weg C — Blogprojekt einstellen

**Wird nicht empfohlen.** Einstellen beantwortet die Dokumentationsfrage
nicht — es legt sie nur nieder. Ob für den bereits veröffentlichten Bestand
nach einer Einstellung noch Pflichten bestehen, ist eine Rechtsfrage, die
weder dieses Repository noch wir beantworten können. Sie würden den
laufenden Betrieb opfern, der fast nichts kostet, ohne die Akte besser zu
machen.

### Weg D — alle KI-Systeme abschalten

Weniger Systeme hieße weniger Anfragen. Aber genau die KI-Unterstützung ist
es, die den Blog für einen Anfänger erst machbar macht; Weg D tauscht E1
gegen dauerhafte Handarbeit. **Nicht empfohlen.**

## 5. Empfehlung der Agentur

1. **Weg A jetzt** — Betrieb unverändert weiterführen. Ihre Last ist
   dauerhaft ungefähr null; das ist bereits der heutige Zustand.
2. **Weg B als ein optionaler Termin** — nicht heute, nicht nötig, jederzeit
   möglich. Sie entscheiden, ob und wann der Nachweis geschlossen wird.
3. **Weg C nicht** — er begräbt das Projekt, nicht die Frage.
4. **Umgesetzt am 17.12.2026:** `ki_pflege.py` läuft als automatisierter
   Bericht nach jedem Deploy in der Lauf-Zusammenfassung — selbst der eine
   optionale Handgriff entfällt. Bequemlichkeit, kein Nachweis und keine
   Freigabe; ersetzt nichts aus §4/§5.2.

## 6. Wer was übernimmt

| Dauerhaft automatisiert (uns) | Optional für Sie | Nur beim Abschluss (Ihre drei Schritte) | Ausdrücklich nicht unsere Sache |
|---|---|---|---|
| Deploy-Gates, Wachen, Fristen-Check, Protokoll, Register, Live-Abnahme-Werkzeug, Gegencheck | `ki_pflege.py` ansehen, wann immer Sie wollen | sechs E-Mails senden · Browser-Teil der Abnahme · unterschreiben | Rechtsberatung · die Freigabe selbst · das Schließen von #1028 durch Behauptung |

## 7. Grenzen dieser Empfehlung

- Sie ersetzt keine Rechtsberatung und erzeugt keine Anbieter-Antwort, keine
  Abnahme und keine Freigabe.
- Sie behauptet keine Konformität und schließt #1028 nicht; der
  Fristen-Workflow läuft erst nach echten Belegen **und** Ihrer
  Unterschrift.
- Sie dokumentiert nur, was gemessen wurde: Gate-Stände vom 17.12.2026 wie
  oben angegeben.

## 8. Entscheidung

Der Betreiber wählt **A**, **B** oder **C** — ein Satz genügt, wir führen
aus. Bis zur Entscheidung gilt **Weg A** als aktueller Stand; das ist
exakt der Zustand, der seit dem 15.12.2026 dokumentiert ist.
