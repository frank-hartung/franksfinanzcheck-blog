# Agentur-Entscheidungen – Groq-Kontingent-Folgefragen, 01.12.2026

**Vorgang:** PR #1424 (Free-Tier-Grenzen ab 14.12.2026), Befundbericht
`GROQ-KONTINGENT-WECHSEL-PREMIUM-2026-12-01.md`, Ankündigung GroqCloud
vom 01.12.2026. Der Auftrag vom 01.12.2026 lautet: die drei offenen
Punkte **auf Highend-Level einer Profi-Agentur entscheiden** – nicht
durchreichen. Dieses Dokument fällt vier Entscheidungen: begründet, mit
Quellen, Kosten und Rücknahmeweg. **Eine Empfehlung, kein Menü.**

**Primärquelle (verifiziert am 01.12.2026):**
<https://console.groq.com/docs/rate-limits> – abgerufen und gelesen,
nicht aus dem Gedächtnis. Beleg-Zitate unten im Fließtext.

---

## Entscheidung 1 – Token-Grenzen: verifiziert, dokumentiert, nicht erzwungen

**Entscheidung:** Die Token-Zahlen der alten Doku waren **richtig** und
werden als **dokumentiert-aber-nicht-erzwungen** in die Kontingent-SSOT
aufgenommen (`GROQ_TPM = 8.000`, `GROQ_TPD = 200.000` in
`scripts/ki_kontingent.py`). Erzwungen werden weiterhin nur die
**gesicherten** Grenzen: Requests (10/Min · 100/Tag je Modell ab
14.12.2026) und Whisper-Audio (30 Min/Std · 2 Std/Tag).

### Was die Recherche ergeben hat – belegt

| Modell | RPM | RPD | TPM | TPD | ASH | ASD |
|---|---|---|---|---|---|---|
| `openai/gpt-oss-120b` (Base-Tabelle, Stand 01.12.2026) | 30 | 1.000 | **8.000** | **200.000** | – | – |
| `whisper-large-v3-turbo` (Base-Tabelle) | 20 | 2.000 | – | – | 7.200 s | 28.800 s |
| **Free Tier ab 14.12.2026 (Ankündigung)** | **10** | **100** | *unverändert?* | *unverändert?* | **1.800 s** | **7.200 s** |

Zwei Funde, die die alte Doku nicht hatte: **TPM = 8.000 Tokens/Min**
(war nirgends vermerkt – für 14k-Zeichen-Artikel unkritisch, aber es
existiert) und die exakte Header-Semantik:

> `x-ratelimit-limit-requests` / `-remaining-requests` → **immer RPD**
> `x-ratelimit-limit-tokens` / `-remaining-tokens` → **immer TPM**
> `retry-after` → nur bei 429, Sekunden; die übrigen Header sind
> „always included“ (Quelle: Rate-Limits-Doc, Abschnitt „Rate Limit
> Headers“).

Die Ankündigung ändert laut eigenem Wortlaut ausschließlich die
**Request**-Grenzen („10 requests per minute and 100 requests per day
for each model“). Ob das Free Tier ab 14.12. auch TPM/TPD behält, sagt
sie **nicht** – und genau dafür gibt es jetzt die **Live-Header-Beobachtung**
(`ki_kontingent.merke_antwort_header`, in Chat, Whisper und Key-Probe):
Beobachtet ein Lauf `x-ratelimit-limit-requests = 1000`, meldet die
Betriebslage **„Umstellung steht aus“**; steht dort `100`, ist der
Wechsel bestätigt. **Keine Zahl ohne Quelle, kein zweiter Zähler** –
der Drift misst sich von selbst, ohne dass ein Mensch raten muss.

### Kosten – ehrlich beziffert

- Enforcement: **0 €** und 0 zusätzliche Anfragen (Header liegen auf
  jeder Antwort ohnehin an).
- Ein Zeiler-Zuwachs in der Zählerdatei (`beobachtet`, zuletzt gesehen),
  keine Schlüssel, keine Inhalte – Selbsttest prüft das mit.

### Rücknahme (falls du anders entscheidest)

```python
# scripts/ki_kontingent.py – zwei Konstanten streichen oder ändern
GROQ_TPM = 8_000
GROQ_TPD = 200_000
```

Folge: keine – sie sind nicht verdrahtet. **Dokumentiert, nicht
erzwungen, ist der Zustand, der keinen Schaden anrichten kann.**

---

## Entscheidung 2 – Poppy-Langepisoden: KEIN ffmpeg-Splitting

**Entscheidung:** Wir bauen **keine** Audio-Aufteilung. Episoden, die
über der Stundenquote liegen (30 Min/Std ab 14.12.), werden weiter
**vor dem Upload** abgelehnt; Shownotes bleiben die Basis der Karte
(umgesetzt in PR #1424). Stand heute ohne Splitting – und zwar
**begründet so**, nicht als Rückstand.

### Warum ein Profi-Team hier Nein sagt

1. **Physik des Limits:** Die 30 Min/Std gelten als **Zeitfenster**, nicht
   pro Datei. Eine 50-Minuten-Episode passt in **kein** Fenster – selbst
   in zwei Hälften (25+25) nicht, weil beide Hälften dasselbe
   Stundenfenster füllen würden. Splitting erfordert zwingend **mehrere
   Zeitfenster**, also stundenübergreifendes Warten oder einen
   re-entranten Warteschlangen-Workflow mit Zustand, Resume und
   Fehlerpfaden.
2. **Nutzen-Kosten-Verhältnis:** Die Transkription ist **opt-in**
   (`audio_transkription: false` als Default) und bereits auf 25 MB/Datei
   begrenzt (≈ 25–30 Min bei Podcast-Bitraten). Der reale Bedarf an
   >30-Min-Episoden ist ein Nischenfall einer Nischenfunktion.
3. **Keine neue Betriebslast:** ffmpeg ist im Repo optional (WAV-Fallback
   der TTS-Schiene); ein harter ffmpeg-Pfad plus Aufteilungslogik plus
   Warteschleife wären drei neue Fehlerquellen für Feature-Nachfrage, die
   niemand gestellt hat.

### Revisionstrigger – WANN wir das anders entscheiden

Wenn **beides** zutrifft: (a) `audio_transkription` ist dauerhaft
aktiviert, **und** (b) ≥ 25 % der verarbeiteten Episoden sind > 30 Min
Audio. Dann gibt es den Auftrag „Whisper-Warteschleife“ (budget-bewusst,
über `data/ki_kontingent/` fortsetzbar, stundenfenster-fest). Bis dahin:
**nicht bauen.**

### Rücknahme

Kein Code, keine Rücknahme nötig – die konservative Dauerschätzung
(64 kbit/s) und die Ablehnung vor dem Upload stehen schon.

---

## Entscheidung 3 – NVIDIA/Cloudflare: eine Enforcement-SSOT, Beobachtung für alle

**Entscheidung:** Die **eine** Kontingent-SSOT (`scripts/ki_kontingent.py`)
bleibt die einzige Handhabe, und sie erzwingt nur **gesicherte** Zahlen
(heute: Groq). Für alle vier Gratis-Hoster sammelt die Header-Beobachtung
ab sofort die Live-Limits mit (RPD/TPM, „always included“) und meldet
Knappheit bei ≤ 10 % Rest.

### Warum keine zweite erzwungene SSOT

Die NVIDIA- und Cloudflare-Grenzen sind im Repo **geschätzt**
(„ca. 40/Min“, „10.000 Neuronen/Tag ≈ 100+ Anfragen“ – die Neuronen-
Umrechnung hängt vom Modell ab). Eine erzwungene Grenze mit falscher
Zahl ist **schlimmer als keine**: sie schickt die Kette früher weg, als
nötig, und niemand merkt es. Die Kette selbst ist die eigentliche
Sicherheit (T3/T9): fällt ein Hoster mit 429 aus, rückt der nächste nach
– das ist gemessen, getestet und produktionserprobt.

### Revisionstrigger – WANN hier erzwungen wird

Wenn die Beobachtungsdaten (`beobachtet` in der Zählerdatei) zeigen, dass
`x-ratelimit-remaining-requests` von NVIDIA oder Cloudflare an
**mehreren Tagen** unter 20 % fällt: dann werden die beobachteten Grenzen
**in dieselbe SSOT übernommen** und ebenfalls erzwungen (kleiner,
umschriebener Auftrag – die Mechanik existiert dann schon).

### Rücknahme

Kein Code, keine Rücknahme nötig. Die Beobachtung lässt sich per
Konstante `BEACHTETE_HEADER` in der SSOT abschalten.

---

## Entscheidung 4 – Merge PR #1424: freigegeben, sofort

**Entscheidung:** PR #1424 wird **sofort in `main` gemerged**.

### Begründung

- **Zeitkritisch:** Das Wechseldatum ist der **14.12.2026** – in 13 Tagen.
  Jeder Tag Produktion ohne Budget ist ein Tag mit 429-Sturm und
  Blind-Retries um die Mittagszeit.
- **Gemessen, nicht geglaubt:** T1–T11 grün, 108 + 38 + 26 Prüfungen
  grün, alle Selbsttests offline; Workflow-Dateien unangetastet; die
  Kostenregel (nur Gratis) ist konstruktiv unberührt (T10 grün).
- **Produktionsschutz ist eingebaut, nicht versprochen:** Volles
  Kontingent heißt automatischer Fallback (NVIDIA/Cloudflare/Gemini),
  nie Stillstand. Das Budget (90/Modell) ist defensiv gesetzt; die
  Reserve (10) bleibt für Handbetrieb.
- **Rückweg ist kurz:** `git revert` des Merge-Commits stellt den
  Zustand von heute Morgen her; die Zählerdatei ist abwärtskompatibel
  und wird beim Revert nicht gebraucht.

### Was damit live geht

Budget-SSOT + Tagesbudget 90/Modell, 10/Min-Drossel, 429-Cooldown,
Whisper-Audioquoten, Live-Limit-Beobachtung, aktualisierte Doku/SSOT,
dieses Dokument und der Befundbericht.

---

## Nachweis der Umsetzung (dieser Stand)

| Prüfung | Ergebnis |
|---|---|
| `python3 scripts/ki_kontingent.py --selftest` | 26/26 grün (inkl. Beobachtung/Drift) |
| `unittest test_llm_client_transport + test_poppy_werkbank` | 38 OK (2 neue Beobachtungs-Tests) |
| `npm run test:ki` | ALLE PRÜFUNGEN OK (108 Tests, T1–T11) |
| Quellenprüfung | Rate-Limits-Doc abgerufen 01.12.2026, Zitate oben |
