# ANLEITUNG – Interaktive Ratgeber-Rechner (H6)

> **Seit:** 28.09.2026 · **Ursprung:** Quick Win H6 aus der
> Konkurrenz-Analyse Finanztip (`KONKURRENZ-ANALYSE-FINANZTIP-KI-TOOLS-2026-09-28.md`)
> **Teile:** `layouts/shortcodes/rechner.html` (Renderer + Optik) ·
> `static/premium/ff-rechner.js` (Rechenlogik) · `tools/ff-rechner.test.cjs`
> (Tests) · Einbettungen in mehreren Artikeln
>
> **Stand 13.12.2026:** FÜNF Rechner-Typen (nicht mehr drei), der Rechenkern
> hat eine eigene Testsuite (`npm run test:rechner`) und ist damit in der CI.

---

## Warum genau diese Rechner?

Finanztip hat ein ganzes `/rechner/`-Verzeichnis. Frank braucht keinen
Rechner-Silo – sondern Werkzeuge **genau dort, wo Leser sie brauchen**,
in seinen Kern-Nischen (Anti-Blindspots: eigene Stärken ausbauen, nicht
Finanztips Breite kopieren):

| Rechner | Typ | Antwortet auf |
|---|---|---|
| Notgroschen | `notgroschen` | „Wie viel Notgroschen ist genug?" |
| 50–30–20-Budget | `budget-503020` | „Wie teile ich mein Nettoeinkommen sinnvoll auf?" |
| Strom-Abschlag | `strom-abschlag` | „Ist mein Stromabschlag fair?" |
| Gas-Abschlag | `gas-abschlag` | „Ist mein Gasabschlag fair – oder kommt eine Nachzahlung?" |
| DSL-Effektivpreis | `dsl-effektiv` | „Was kostet der Tarif WIRKLICH (mit Bonus und Kosten)?" |

Eingebettet werden sie genau dort, wo Leser sie brauchen (Post
„Finanzieller Puffer", Ratgeber Strom & Gas sparen, Post
„DSL-Wechselbonus sichern") – kein eigener Rechner-Silo.

## Einbetten (Autoren-View)

```markdown
{{</* rechner typ="notgroschen"
    quelle="Verbraucherzentrale / Destatis (siehe Quellen unten)"
    stand="September 2026" */>}}
```

* `typ` (Pflicht): `notgroschen` | `budget-503020` | `strom-abschlag` |
  `gas-abschlag` | `dsl-effektiv` (jeder andere Wert bricht den Build mit
  einer klaren Meldung – ein Tippfehler wird so sichtbar, statt still einen
  leeren Kasten zu rendern)
* `quelle` / `stand` (optional): landen in der Methodik-Zeile.
  **Regel:** Werte nur aus dem `quellen:`-Frontmatter des Artikels
  belegen – nichts erfinden (Anti-Halluzinations-Statut).
* Ein kurzer Anreißer-Satz im Fließtext davor macht den Rechner zum
  Teil der Antwort (kein „nacktes Widget").
* Der Rechner lädt sein Skript selbst – bei mehreren Rechnern auf
  einer Seite trotzdem nur EINMAL (`.Store`-Wächter im Shortcode).
* Ohne JavaScript bleibt der Rechner unsichtbar (`noscript`-Fallback).

## Vertrag (CLAUDE.md / PRODUCT.md)

* **100 % lokal:** rechnet im Browser, kein Netz, kein Tracking, keine
  Cookies – kein Tracking-Dienst (siehe H4-Doku).
* **Ehrlichkeit vor Buzz:** unter jedem Rechner steht ein Methodik-Block
  „So rechnet dieser Rechner" mit der offenen Formel. Keine versteckten
  Annahmen, keine erfundenen Durchschnitte – der Vorbelegungs-Preis
  37,0 ct/kWh ist der belegte BDEW-Haushaltsdurchschnitt 2026.
* **Keine Frameworks:** Vanilla JS, `defer` geladen, KEIN jQuery (H2).
* **Barrierefrei:** echtes `<form>` + `<label>`, Enter reicht, Ergebnis
  in `aria-live="polite"`, Touch-Ziele ≥ 44 px.
* **Dark Mode:** komplett über globale CSS-Variablen; Hinweis-Texte
  bleiben `var(--primary)` (Kontrast in beiden Themes gesichert).
* **Zielgruppe:** Eingaben verstehen deutsche Notation („1.500" und
  „37,5") **und** die englische Schreibweise („1500.5"). Die Regeln stehen
  unten – sie sind bewusst streng: lieber keine Zahl als eine falsche.

## Zahl-Eingaben: was gilt (Stand 13.12.2026)

| Eingabe | Bedeutung | Beispiel |
|---|---|---|
| `1.500` | deutscher Tausenderpunkt | 1.500 € |
| `1800` | ohne Trenner | 1.800 € |
| `36,8` / `1.500,25` | Komma = Dezimalzeichen | 36,8 ct/kWh |
| `36.8` / `1500.25` | Punkt = Dezimalzeichen (englisch) | 36,8 ct/kWh |
| `1,234.56` / `1.234,56` | Tausender + Dezimal, beide Länderformen | 1.234,56 € |
| `1.500.25`, `1.5.0`, `1 500`, `abc` | **mehrdeutig ⇒ keine Auskunft** | – |

Warum: Bis 13.12.2026 wurden ALLE Punkte gelöscht – „36.8 ct/kWh" wurde als
368 gelesen, und ein 4.000-kWh-Beispiel zeigte 1.238,67 € statt 134,67 €
Monatsabschlag. Eine falsche Finanzauskunft ist schlimmer als ein leeres
Ergebnisfeld, deshalb lehnt der Rechner mehrdeutige Eingaben ab (er sagt
dann: „Bitte fülle die fett markierten Felder aus").

## Rechenlogik prüfen (ohne Browser)

Die vollständige Suite läuft in der CI (`npm run test:rechner`, eigener
Schritt in `.github/workflows/e2e.yml`) und deckt alle fünf Typen sowie die
Zahlen-Notation ab:

`ff-rechner.js` hängt seinen DOM-freien Rechenkern an
`globalThis.FFRechnerLogik`:

```bash
node -e "
eval(require('fs').readFileSync('static/premium/ff-rechner.js','utf8'));
const r = globalThis.FFRechnerLogik.notgroschen({ausgaben:'1.800',erspartes:'4.000',reserve:'3'});
console.log(r.ziel, r.luecke, r.rate12.toFixed(2));
// erwartet: 5400 1400 116.67
"
```

Verifizierte Referenzwerte (unverändert gültig, 13.12.2026 erneut geprüft
in `tools/ff-rechner.test.cjs`):

| Rechner | Eingaben | Erwartung |
|---|---|---|
| notgroschen | 1.800 € notwendige Monatsausgaben, 4.000 € erspart, 3× | Ziel 5.400 €, Lücke 1.400 €, Rate 116,67 €/Monat |
| budget-503020 | 3.000 € netto, 1.800 € Fixkosten | Soll 1.500/900/600 €, Fixkostenquote 60 %, Ampel „Nachzahlung" |
| strom-abschlag | 4.000 kWh, 37,0 ct, 12 €, 100 € aktuell | Jahreskosten 1.624 €, fair 135,33 €, Ampel „Nachzahlung" |
| strom-abschlag | 4.000 kWh, `36.8` ct (Punkt!) | Jahreskosten 1.620 €, fair 134,67 € – nicht 1.238,67 € |
| gas-abschlag | 18.000 kWh, 10,0 ct, 10 €, 160 € aktuell | Jahreskosten 1.920 €, fair 160 €, Ampel „passend" |
| dsl-effektiv | 40 €/Monat, 24 Mon., 150 € Bonus, 40 € Kosten | Gesamt 850 €, Effektiv 35,42 €/Monat |

## Ausbaustufen (bewusst NICHT jetzt)

* **Mehr Rechner** (Tagesgeld-Zinseszins, Ratenkredit-Gesamtkosten):
  neue Logik in `FF_RECHNER`-Block + Formular-Block im Shortcode +
  Methodik-Text. DOM-Budget vorher prüfen (`scripts/dom_audit.py`).
* **Ergebnis teilen/merken:** braucht localStorage/URL-Hash → dann
  Datenschutzhinweis erweitern (derzeit bewusst verzichtet).
* **Eingaben vorbefüllen aus dem Artikel-Beispiel:** schön, aber
  Placeholder (`z. B. 2.500`) leisten dasselbe ohne Magie.
