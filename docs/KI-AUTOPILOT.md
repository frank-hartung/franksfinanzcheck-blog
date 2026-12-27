# KI-Autopilot: So läuft dein Blog ab jetzt

**Stand: 06.12.2026** · Einstellung in einer Datei: [`data/betriebsmodell.yaml`](../data/betriebsmodell.yaml)

> **Kurz gesagt:** Der Blog läuft ab jetzt allein. Du musst nichts freigeben,
> nichts bestätigen und keine Tickets abarbeiten. Was die Maschine nicht sicher
> lösen kann, hält sie zurück (der Artikel bleibt dann Entwurf). Fragen stellt
> sie dir nicht. Der Rest der Seite läuft dabei ganz normal weiter.

---

## 1. Was du ab heute NICHT mehr tun musst

| Früher | Jetzt |
|---|---|
| Offene Fachbefunde (F4) einzeln prüfen und mit `--entscheiden` abzeichnen | Macht der **KI-Autopilot** jeden Morgen selbst (bis zu 30 Befunde pro Lauf) |
| Arbeits-Tickets lesen: Release-Scorecard, Fachbefunde, SEO, Meta-Daten, Bestand, Governance, Kennzahlen, Authority-Radar, YMYL-Prüfqueue | Diese Tickets werden **nicht mehr eröffnet**. Vorhandene wurden mit einer Erklärung geschlossen. Die Berichte liegen weiter im Repo |
| Den Uptime-Alarm alle 30 Minuten ertragen | Cloudflares Bot-Abfrage gilt nicht mehr als Ausfall. Echte Ausfälle meldet er höchstens einmal am Tag |
| Bei einer überfälligen Versicherungs-Prüfung den ganzen Blog stillstehen lassen | Nur **dieser eine Artikel** geht automatisch offline. Alle anderen bleiben live |

**Was du trotzdem noch siehst:**

- **„🔧 Wartung · … · Vorgang WF-…“**: technische Störmeldungen. Die darfst du
  ignorieren. Sie sind für Technik bzw. einen KI-Coding-Agenten gedacht und
  schließen sich von selbst, sobald der betroffene Ablauf wieder fehlerfrei läuft.
- **„⏰ Frist: …“**: rechtliche Erinnerungen (siehe Abschnitt 4). Nur diese
  betreffen wirklich dich als Herausgeber.

## 2. Was die Maschine jeden Tag macht

1. **Ca. 04:40 Uhr (UTC):** Die Faktenfrische prüft den Bestand. Danach arbeitet der
   KI-Autopilot offene Fachbefunde ab, live-Artikel und die ältesten zuerst.
2. **Bei jeder Veröffentlichung:** Alle Qualitäts-Wachen laufen. Ein Artikel, der
   nicht durchkommt, wird einzeln zurückgehalten. Der Blog friert dabei nicht ein.
3. **Rund um die Uhr:** Wachen prüfen Links, Partner-Kennzeichnung und Erreichbarkeit.
   Sie reparieren, was eine Maschine sicher reparieren kann.

## 3. Nach welchen Regeln der KI-Autopilot entscheidet

Er arbeitet nach festen Regeln, nicht nach Gefühl:

- **Nichts erfinden.** Er darf eine Aussage nur *streichen*, *abschwächen* oder
  *als Beispiel kennzeichnen*. Neue Zahlen, Quellen oder Links schreibt er nie hinein.
- **Im Zweifel weglassen.** Ist eine Aussage nach zwei Anläufen immer noch unklar,
  wird der Satz gestrichen.
- **Geschützte Artikel bleiben, wie sie sind.** Versiegelte Artikel (mit
  menschlicher Fachprüfung) und Artikel mit Rückfallschutz-Test ändert er nicht.
  Hat so ein geschützter **Entwurf** einen offenen Fachbefund, bleibt er einfach
  unveröffentlicht – das Publish-Gate hält ihn fest. Das ist kein Fehler, kein
  roter Testlauf und keine Aufgabe für dich (Regel seit 08.12.2026).
- **Register-Befunde schließt er nie selbst.** Befunde aus den
  Rückfallschutz-Registern (#911/#996/#1072) übernimmt er nur, wenn eine frühere
  menschliche Entscheidung für eine rein typografisch geänderte Fassung fortgilt.
- **Linkziele bleiben unangetastet.** Eine Korrektur, die ein Linkziel verändern
  würde, wird verworfen (Lehre aus dem toten Link vom 07.12.2026).
- **Keine falsche Unterschrift.** Seine Entscheidungen heißen immer „KI-Autopilot“,
  nie „Frank Hartung“. Deine früheren Entscheidungen bleiben unverändert stehen.
- **Der Befund zitiert seinen Satz.** Jeder Befund muss die beanstandete Stelle
  wörtlich nennen (`stelle`, mindestens 12 Zeichen, im Artikeltext nachweisbar) –
  sonst wird er beim Prüfen verworfen und gezählt. Das gilt für **jeden** Weg in
  den Ledger, nicht nur für den Prüfpfad: Auch die Nachlese aus den Dossiers
  trägt den Anker weiter, und ein Befund, der seinen Satz selbst wörtlich
  zitiert, hat damit seine Stelle (Entscheidung 27.12.2026).
- **Ohne Stelle wird nicht geraten.** Ein Befund, der die Stelle im Artikel nicht
  nennt, ist weder streichbar (die Stelle ist unbekannt) noch belegbar. Er wird
  nicht entschieden, nicht gelöscht und kostet kein KI-Budget: er steht als
  Warnung `F4b-befund-ohne-anker` in der Scorecard und in der Befundakte, und der
  nächste fällige Prüflauf desselben Artikels erhebt die Beobachtung mit Stelle
  neu. **Kein Freispruch** – für alles, was einen Schließweg hat, blockiert F4
  unverändert (Entscheidung 27.12.2026, 121 von 663 Befunden).
- **Ehrlich zum Leser.** Jeder Artikel zeigt weiter „Mit KI erstellt oder bearbeitet“.
  Das verlangt die EU-KI-Verordnung (Art. 50), wenn kein Mensch mehr gegenliest.

## 4. Was keine Software für dich übernehmen kann

Das sind **keine Tagesaufgaben**. Nur die rechtlichen Fristen erscheinen als
Erinnerung („⏰ Frist: …“), weil sie wirklich dich als Herausgeber betreffen:

- **Du bleibst Herausgeber.** Im Impressum stehst du als Verantwortlicher
  (§ 5 DDG, § 18 Abs. 2 MStV). Diese Verantwortung kann keine KI übernehmen.
  Deshalb geht der Autopilot so vorsichtig vor.
- **Versicherungs- und Kreditartikel (Risikoklasse „hoch“)** gehen ohne menschliche
  Fachprüfung nicht neu online. Ist ihre Prüfung abgelaufen, nimmt der Autopilot
  sie automatisch offline. Nach heutigem Stand betrifft das zwei Artikel ab dem
  **15.12.2026** und zwei weitere ab dem **06.01.2027**. *Willst du sie dauerhaft
  online halten, ist eine neue Fachprüfung der einzige Weg. Das ist freiwillig.*
- **Auch andere Artikel** hält der Autopilot einzeln zurück, wenn sie eine
  Qualitätsprüfung nicht mehr bestehen. Beispiel: Ein Text mit „Stand 2026“ gilt ab
  Januar 2027 als veraltet (heute betrifft das einen WLAN-Ratgeber). Die Seite
  bleibt dabei online, nur dieser Artikel nicht.
- **Post von Partnerprogrammen** (CHECK24, Tarifcheck) kommt per E-Mail an dich.
  Links und Kennzeichnung prüfen die Wachen täglich selbst. Die Partnerbedingungen
  kann nur jemand mit deinem Login lesen (Erinnerung: Ticket „⏰ Frist:
  Partnerbedingungen …“).
- **KI-Verordnung:** Die sichtbaren KI-Hinweise setzt die Seite selbst. Erklärungen
  gegenüber Behörden oder Anbietern kann nur der Herausgeber abgeben (Erinnerung:
  Ticket „⏰ Frist: KI-VO …“).
- **Zugänge laufen beim Anbieter ab** (z. B. Pinterest-Token, API-Schlüssel). Bis
  zur Erneuerung arbeitet der Blog einfach ohne diesen Kanal weiter.
- **Cloudflare-Einstellungen** liegen in deinem Cloudflare-Konto, nicht im Repo.
  Seit dem 02.12.2026 antwortet die Seite automatischen Abrufen aus GitHub mit
  HTTP 403. Für Besucher im Browser ist das normalerweise unsichtbar. Willst du es
  ganz abstellen: In [`cloudflare/edge-schutz.md`](../cloudflare/edge-schutz.md),
  Abschnitt 7, steht die passende Ausnahmeregel zum Kopieren.

## 5. Wenn du doch einmal nachsehen willst (freiwillig)

| Datei | Was drinsteht |
|---|---|
| [`RELEASE-SCORECARD.md`](../RELEASE-SCORECARD.md) | Ampel für den ganzen Bestand |
| [`BEFUND-AKTE.md`](../BEFUND-AKTE.md) | Jeder offene Fachbefund mit Stand |
| `data/f4_autopilot_state.json` | Was der Autopilot zuletzt getan hat |
| [`data/faktenfrische_entscheidungen.yaml`](../data/faktenfrische_entscheidungen.yaml) | Alle Entscheidungen, Mensch und KI (nur anhängen, nie löschen) |

## 6. Notbremse: zurück zur menschlichen Freigabe

In [`data/betriebsmodell.yaml`](../data/betriebsmodell.yaml) **eine Zeile** ändern:

```yaml
modus: herausgeber-freigabe
```

Danach gilt wieder der alte Ablauf mit Tickets und Freigaben durch dich. Ist die
Datei kaputt oder unlesbar, schaltet das System übrigens **von selbst** in diesen
vorsichtigeren Modus. Den Autopiloten schaltet nie ein Fehler ein.

## 7. Für Entwickler und andere Agenten

- SSOT: `data/betriebsmodell.yaml`. Lesen nur über `scripts/betriebsmodell.py`
  (`--status`, `--modus`, `--tickets-erlaubt`).
- F4: `scripts/f4_autopilot.py` (Regeln 0–7 im Kopf der Datei, `--selftest`).
  Der Aufruf steht in `.github/workflows/faktenfrische.yml`.
  **Die Durchsatzgrenze ist das Modell-Kontingent, nicht der Wille:**
  `f4_autopilot.max_befunde_pro_lauf` (30) Urteile pro Lauf, ein Lauf pro Tag –
  und jede Schließung braucht nach Regel 5 **zwei** Urteile an derselben
  Fassung, mindestens `wiederholung_nach_tagen` (7) auseinander. Wer den
  Rückstand schneller abbauen will, dreht an diesen beiden Zahlen in der
  SSOT; mehr Läufe oder ein größeres Kontingent beim Hoster.
  **Ein 429 ist kein Fachbefund (Regel 7, 27.12.2026):** Antwortet der Kanal
  nicht, wird das verbucht (`ki_fehler`) und kurz gesperrt – es zählt nie auf
  `versuche`. Liefert er mehrfach in Folge nichts, stellt der Lauf die KI-Stufe
  ein (`transport_ausfall_grenze`), statt das Budget zu verbrennen.
- **Der Textanker ist eine Invariante des Ledgers (Entscheidung 27.12.2026):**
  Die Regel steht an EINER Stelle: `faktenfrische_befund_ledger.anker_form()` /
  `anker_belegt()`; `scripts/faktenfrische.py` delegiert nur noch. Drei Wege in
  den Ledger, ein Maßstab:
    1. **Prüfpfad** – `faktenfrische.claude_antwort_pruefen()` verwirft einen
       Befund, dessen `stelle` nicht wörtlich im Artikeltext steht, und zählt
       ihn („ohne belegbaren Textanker verworfen“).
    2. **Nachlese** – `ledger.dossier_eintraege()` übernimmt `stelle` aus dem
       Dossier. Bis 27.12.2026 fiel das Feld hier weg: 117 Befunde kamen allein
       im Dezember ohne Anker in den Ledger, obwohl das Dossier ihn hatte.
    3. **Anker-Nachzug** – `ledger.anker_nachziehen(apply=True)`
       (`--anker-nachziehen --apply`, täglich nach der Nachlese in
       `faktenfrische.yml`) holt fehlende Anker zurück: erst aus dem Dossier,
       sonst aus dem wörtlichen Selbstzitat des Befunds. Nur ergänzend,
       idempotent, ohne einen Befund zu schließen; ein vorhandener Anker wird
       nie überschrieben. Ohne Anker in beiden Quellen bleibt der Befund offen
       und landet als `F4b-befund-ohne-anker` in der Warnung.
  Wirkung am 27.12.2026: **121 → 69** ankerlose Befunde (594 von 663
  verfolgbar statt 542).
- **Textanker (Entscheidung 27.12.2026):** `faktenfrische_befund_ledger.ohne_textanker()`
  ist die EINE Regel (Typ `praezision`/`veraltet` oder `luecke` **mit** Zahl und
  ohne `stelle`). `befunde_mit_status()` liefert dazu `verfolgbar`. Der Autopilot
  überspringt diese Befunde (eigener Posten `ohne_anker` in der Bilanz), das
  Publish-Gate trennt sie in `fakten_befund_failures(nur_verfolgbar=True)` und
  `fakten_befund_ohne_anker()` – der Deploy-Pfad bleibt beim strengen Default.
  Ist ein Rückfallschutz-Register unlesbar, gilt **jeder** ankerlose Befund als
  verfolgbar (fail-closed: er blockiert weiter, statt still freigegeben zu werden).
- **Kanalbericht und Kanalwache (Entscheidung 27.12.2026):**
  Jeder schreibende Lauf legt `kanal` in `data/f4_autopilot_state.json` ab –
  `aufrufe`, `urteile`, `ausfaelle`, `ausgesetzt`, `ohne_urteil_tage`. Die
  Release-Scorecard liest ihn (`release_scorecard.kanal_befund()`) und macht
  daraus im **Bestandsmodus** einen Werkzeugfehler (Exit 2), wenn zwei Läufe
  in Folge **kein einziges verwertbares Urteil** zustande kam oder der
  Kanalbericht älter als zwei Tage ist. Grund: Vom 26.11. bis 26.12.2026 lief
  der Autopilot jeden Tag, rief bis zu 30-mal und erhielt null Urteile – im
  Siegel sah das aus wie „Bestand offen“. Ein toter Kanal ist eine Zugangs-
  und Quotenfrage, kein Inhaltsbefund, und muss als solche sichtbar sein.
  Der Deploy-Modus (`--kandidaten`) prüft die Wache bewusst **nicht**: ein
  stehender Abbau darf die Auslieferung neuer Artikel nicht anhalten.
- Gesperrte Live-Artikel: `scripts/hochrisiko_rueckhalt.py` (Deploy-Schritt
  „YMYL-Bestand“).
- Tickets: `alert_router.route(..., menschen_tickets=False)`, plus die
  Ticket-Sperre `python3 scripts/betriebsmodell.py --tickets-erlaubt` (Exit 1 =
  gesperrt, jeder andere Ausgang = Altmodus) in `release-scorecard.yml`,
  `faktenfrische.yml`, `seo-weekly.yml` (Schritt `betriebsmodell`),
  `authority-radar.yml`, `kennzahlen-radar.yml`, `premium-governance.yml` und
  `redaktionelle-ymyl-pruefung.yml`. Bewusst NICHT gesperrt: technische
  Störmeldungen (`alert-on-failure.yml`, Uptime, Bot-Watchdog,
  Produktions-Wache, Auslieferung, Integrität), ablaufende Zugänge und rechtliche
  Fristen (`fristen-check.yml`).
- Tests: `scripts/tests/test_ki_autopilot.py`, `test_uptime_monitor.py`.
