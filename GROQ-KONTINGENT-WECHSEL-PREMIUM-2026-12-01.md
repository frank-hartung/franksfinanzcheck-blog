# Groq-Kontingent-Wechsel zum 14.12.2026 – Befund und Anpassung

> **Auftrag (Frank, Chat, 01.12.2026):** Ankündigung „changing the rate
> limits on the GroqCloud Free tier“ auswirken und die Automatik anpassen.
> Strategie: **Groq bleibt erste Wahl der Ketten, aber mit harten Budgets**
> (ca. 90 Anfragen/Tag je Modell, 10/Min gedrosselt) – alles darüber fällt
> automatisch auf NVIDIA/Cloudflare/Gemini ab.
> **Quelle:** GroqCloud-Ankündigung (E-Mail) vom 01.12.2026, gültig ab
> **14.12.2026**; Kontrollort für den Live-Stand:
> <https://console.groq.com/docs/rate-limits>.

---

## 1. Was sich ändert (Free Tier, je Organisation)

| Grenze | bis 13.12.2026 | **ab 14.12.2026** |
|---|---|---|
| Chat-Anfragen je Modell | 30/Min · 1.000/Tag | **10/Min · 100/Tag** |
| Whisper-Audio | (nur 25 MB/Datei, intern) | **30 Min/Std · 2 Std/Tag** |
| Überziehung | – | **HTTP 429** |

Unverändert laut Ankündigung: API-Schlüssel bleiben gültig, alle
Free-Tier-Modelle bleiben in API und Playground nutzbar. Das früher
dokumentierte Token-Limit (200.000 Token/Tag) ist **nicht** Teil der
Ankündigung und damit unbestätigt – auf der Limits-Seite verifizieren
(siehe Empfehlungen).

**Zahl im Klartext:** Die Tageskapazität von Groq schrumpft um den
Faktor 10. Wer die Automatik ungebremst weiterlaufen lässt, bekommt
gegen Mittag 429er und – ohne Anpassung – lange Kettenversuche mit
Blind-Retries.

## 2. Befund: wo Groq im Repo überhaupt ankommt

* **Ein Transportweg.** Alle Modell- und Whisper-Aufrufe laufen durch
  `scripts/llm_client.py` (Gate T6). Damit ist die Anpassung an
  **einer** Stelle wirksam – so wie es der Vertrag aus Issue #514 will.
* **Chat-Verbraucher (Kette `groq → nvidia → cloudflare → gemini`):**
  `content-engine-v2`, `content-reserve`, `ki-redaktion`,
  `endredaktion`, `faktenfrische`, `werkbank`, `poppy-werkbank`,
  `saisonaler-hero-refresh`, `seo-weekly`, `social-autopilot/-dialog/
  -video`, `update-quarterly`, `schaltwerk`, `redaktions-standard-*`,
  `reserve-nachweis*`, `premium-governance` – dazu die Rollen-Skripte
  `generate_drafts`, `claude_writer`, `engine_generate`,
  `extend_articles`, `fix_linebreaks`, `dash_guard`, `compound_guard`,
  `antwortwerk` u. a.
* **Whisper:** nur der Poppy-Weg (`poppy_lib.transkribiere_audio`,
  opt-in, Podcast-Episoden bis 24 MB). Die `whisper_engine.py` läuft
  bewusst lokal (faster-whisper/whisper.cpp) und berührt Groq nicht.
* **Alte Zahlen standen an vier Stellen:** `data/ki_transportweg.yaml`
  (SSOT), `data/ki_redaktion.yaml`, `docs/ANLEITUNG-KI-TRANSPORTWEG.md`,
  `scripts/llm_client.py` – alle aktualisiert. Der historische Bericht
  `CHATGPT-GRATIS-TRANSPORTWEG-PREMIUM-2026-10-03.md` bleibt unangetastet
  (Historie wird nicht umgeschrieben).

## 3. Umsetzung (auf diesem Branch)

1. **`scripts/ki_kontingent.py` (neu) – Kontingent-SSOT.** Die Zahlen
   stehen hier einmalig: 10/Min · 100/Tag je Modell, Whisper
   30 Min/Std · 2 Std/Tag. Dazu das Zählwerk (datei-basiert,
   atomar) und die Regeln:
   * **Tagesbudget 90/Modell** (Env `GROQ_TAGESBUDGET` darf nur senken,
     nie über die Anbietergrenze 100 heben). 10 Stück Reserve bleiben
     für Handbetrieb/Playground beim Anbieter.
   * **Minutenfenster 10/Modell:** kurz warten (max. 70 s), sonst
     abrücken – nie die Kette anhalten.
   * **429 → Cooldown** (Retry-After, sonst 60 s) statt Blind-Retry.
   * **Audio-Budget** für Whisper inkl. Dauerschätzung
     (64 kbit/s konservativ) und Tages-/Stundenfenster.
   * Zählerdatei `data/ki_kontingent/groq.json` – bewusst versioniert
     (wie `data/newsletter_state.json`), enthält nur Zählwerte.
2. **`scripts/llm_client.py`:** Groq-Chat und `transcribe_audio()` fragen
   vor jedem Aufruf das Kontingent an; leer/voll → `None`, die Ketten
   rücken automatisch nach (Regel T3/T9: Produktion hält nie an).
   429 setzt Cooldown und bricht den Retry ab. Gezählt wird bewusst
   **unter** der Mock-Grenze (`_post_json`/echte HTTP-Erfolge):
   Offline-Tests und Attrappen-Selbsttests verbrauchen kein Budget.
3. **Poppy (`poppy_lib`/`poppy_ingest`):** echte Episodendauer aus
   `itunes:duration` fließt ins Audio-Budget; ohne Angabe schätzt der
   Client konservativ. Episoden, die in 30 Min/Std nicht passen, werden
   **vor** dem Upload abgelehnt – Shownotes bleiben die Basis der Karte.
4. **Dokumentation:** SSOT-YAML, `data/ki_redaktion.yaml`,
   `docs/ANLEITUNG-KI-TRANSPORTWEG.md`, `.gitignore`-Kommentar
   (Zählerdatei bewusst versioniert), `package.json` (`test:ki` führt
   den Kontingent-Selbsttest mit).

**Workflow-Dateien wurden nicht geändert** – nötig war es nicht: die
Budget-Prüfung liegt im Client, und die etablierten `git add data/`-
Schritte der KI-Workflows persistieren den Zähler automatisch.

## 4. Verbleibende Risiken (ehrlich benannt)

* **Zähler = Best-Effort über Laufgrenzen.** Läufe, die ihren Stand
  nicht committen (z. B. `faktenfrische` ohne Git-Schreibschritt), und
  parallele Jobs mit verlorenen Updates unterschätzen den Tagesverbrauch
  im Zweifel. Die harte Grenze bleibt der **429 des Anbieters plus
  Fallback** – der Zähler ist Schutzschild, nicht Wahrheit.
* **Token-Limit unbestätigt:** die alten 200.000 Token/Tag stehen nicht
  in der Ankündigung. Wer sehr lange Artikel fährt, sollte den
  Live-Stand auf der Limits-Seite gegenprüfen.
* **Whisper wird sparsamer:** Podcast-Episoden über ~30 Minuten Audio
  sind im Free Tier nicht mehr in einem Lauf transkribierbar (die
  Stundengrenze gilt auch für eine einzelne Datei). Auswege – alle mit
  Auftrag: lokale Aufteilung per ffmpeg vor dem Upload, Shownotes-
  Fallback (heute Standard) oder eine bewusste Kosten-Entscheidung.
* **Coole Nebenwirkung der Reserve:** `probe_key`/`--ping` (GET
  `/models`) zählt nicht mit – die Secret-Wache bleibt unbeeinflusst.

## 5. Empfehlungen an den Inhaber

> **Nachtrag (01.12.2026, noch am selben Tag entschieden):** Alle vier
> Punkte sind entschieden und umgesetzt – ① Token-/Tagesgrenzen mit
> Primärquelle verifiziert (Rate-Limits-Doc, abgerufen 01.12.2026) und
> Live-Header-Beobachtung nachgerüstet, ② kein ffmpeg-Splitting, aber
> mit Revisionstrigger, ③ Beobachtung statt zweiter Enforcement-SSOT,
> ④ Merge freigegeben. Maßgeblich: **`ENTSCHEIDUNG-AGENTUR-GROQ-KONTINGENT-2026-12-01.md`**.

1. **Limits-Seite prüfen** (Token-/Tag-Limit, exakte Whisper-Grenzen)
   und bei Abweichung `scripts/ki_kontingent.py` (SSOT-Zeilen) anpassen.
2. **NVIDIA/Cloudflare im Blick behalten:** Fällt das Gros des Tages auf
   diese Bahnen, deren Kontingente (40/Min bzw. 10.000 Neuronen/Tag)
   als zweite Budget-SSOT nachziehen.
3. **Poppy-Langepisoden:** nur mit lokaler Aufteilung (ffmpeg) – kleiner,
   klar umrissener Auftrag, wenn gewünscht.
4. Die **Kostenregel (nur Gratis)** bleibt unberührt: kein bezahlter
   Pfad, kein neuer Schlüssel.

## 6. Nachweis (alles offline, mit Attrappen-Schlüsseln)

| Prüfung | Ergebnis |
|---|---|
| `python3 scripts/ki_kontingent.py --selftest` | 20/20 grün |
| `unittest scripts.tests.test_llm_client_transport scripts.tests.test_poppy_werkbank` | 36 OK |
| `unittest scripts.tests.test_ki_transportweg scripts.tests.test_kostensperre` | 58 OK |
| `python3 scripts/ki_transportweg.py` (T1–T11) | grün, Cockpit erneuert |
| `python3 scripts/llm_client.py` (Status) | Kontingent-Zeile sichtbar |
| `poppy_ingest/-repurpose/-board --selftest` | grün |

Neue Vertragstests: `KontingentTests` in
`scripts/tests/test_llm_client_transport.py` (Budget, Ketten-Fallback,
429-Cooldown ohne Blind-Retry, Minutenfenster, Audio-Grenzen,
Attrappen zählen nicht) – sie laufen im CI-Verbund des Workflows
`saisonaler-hero-refresh.yml` mit.
