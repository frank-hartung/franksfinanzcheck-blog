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
| Tickets wie „Release-Scorecard rot“ oder „Menschliche Aktion nötig“ lesen | Diese Tickets werden **nicht mehr eröffnet**. Vorhandene schließen sich mit einer Erklärung |
| Den Uptime-Alarm alle 30 Minuten ertragen | Cloudflares Bot-Abfrage gilt nicht mehr als Ausfall. Echte Ausfälle meldet er höchstens einmal am Tag |
| Bei einer überfälligen Versicherungs-Prüfung den ganzen Blog stillstehen lassen | Nur **dieser eine Artikel** geht automatisch offline. Alle anderen bleiben live |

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
- **Keine falsche Unterschrift.** Seine Entscheidungen heißen immer „KI-Autopilot“,
  nie „Frank Hartung“. Deine früheren Entscheidungen bleiben unverändert stehen.
- **Ehrlich zum Leser.** Jeder Artikel zeigt weiter „Mit KI erstellt oder bearbeitet“.
  Das verlangt die EU-KI-Verordnung (Art. 50), wenn kein Mensch mehr gegenliest.

## 4. Was keine Software für dich übernehmen kann

Das sind **keine Aufgaben und keine Tickets**. Es ist nur gut zu wissen:

- **Du bleibst Herausgeber.** Im Impressum stehst du als Verantwortlicher
  (§ 5 DDG, § 18 Abs. 2 MStV). Diese Verantwortung kann keine KI übernehmen.
  Deshalb geht der Autopilot so vorsichtig vor.
- **Versicherungs- und Kreditartikel (Risikoklasse „hoch“)** gehen ohne menschliche
  Fachprüfung nicht neu online. Ist ihre Prüfung abgelaufen, nimmt der Autopilot
  sie automatisch offline. Das betrifft zwei Artikel ab dem **15.12.2026** und zwei
  weitere ab dem **06.01.2027**. *Willst du sie dauerhaft online halten, ist eine
  neue Fachprüfung der einzige Weg. Das ist freiwillig.*
- **Post von Partnerprogrammen** (CHECK24, Tarifcheck) kommt per E-Mail an dich.
  Links und Kennzeichnung prüfen die Wachen täglich selbst.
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
- F4: `scripts/f4_autopilot.py` (Regeln 0–6 im Kopf der Datei, `--selftest`).
  Der Aufruf steht in `.github/workflows/faktenfrische.yml`.
- Gesperrte Live-Artikel: `scripts/hochrisiko_rueckhalt.py` (Deploy-Schritt
  „YMYL-Bestand“).
- Tickets: `alert_router.route(..., menschen_tickets=False)`, plus die
  Scorecard-Ticket-Sperre in `release-scorecard.yml`.
- Tests: `scripts/tests/test_ki_autopilot.py`, `test_uptime_monitor.py`.
