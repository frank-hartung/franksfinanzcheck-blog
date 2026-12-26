# WF-3CAD – Blog-Gesundheits-Check „Fehltag-Wache“ rot: Diagnose 21.12.2026

**Vorgang:** WF-3CAD (#1389) · Health-Kadenz-Gate, Lauf 50812132105 (21.12.2026)
**Befund in einem Satz:** Kein Werkzeug- und kein Queue-Flag-Fehler, sondern drei echte, vergangene
Mindestziel-Fehlttage (14./16./18.12.) im Prüffenster – heute ist die Quote erfüllt; das Fenster
rückt von selbst vor, sobald 23.12. und 25.12. je ≥2 LIVE bringen (frühestes Grün: Sa 26.12.).
Zusätzlich schließt dieser Lauf die eine Inkonsistenz, die der #1279-Fix vom 21.12. offenließ:
die Endabnahme überspringt F4-blockierte Re-Queue-Kandidaten jetzt namentlich, statt jeden mit
Hugo-Build + STRICT-Gate zu verbrennen.

## 1. Lokal nachgefahren (21.12.2026, ~20:00 UTC)

```text
$ python3 scripts/cadence_guard.py --check          # Exit 1
✅ Kadenz ohne Off-Day/Über-Max: 0 Off-Day, 0 Over-Cap.
🛑 2026-12-14: nur 0 Posts (Min 2) – Fehltag im Prüffenster …
🛑 2026-12-16: nur 1 Posts (Min 2) – Fehltag im Prüffenster …
🛑 2026-12-18: nur 0 Posts (Min 2) – Fehltag im Prüffenster …

$ python3 scripts/engine_issue.py --lage
{"heute":"2026-12-21","n":2,"ziel":2,"zustand":"erfuellt", …}

$ python3 scripts/slot_wache.py --pruefen --ohne-dispatch   # Exit 0
Tagesziel erreicht: 2/2 LIVE – verpasste Slots sind heute ohne Folge.

$ python3 scripts/cadence_guard.py --selftest   # Exit 0 (alle Park-Zustände, Fehltag-Fenster)
```

Heute live (Datum = 21.12., Min 2 erfüllt): `2026-12-19-carsharing-kosten-…` und
`2026-12-19-ferienwohnung-vergleich-…` (beide `reserve_published: 2026-12-21`).
Engine-Lauf 50829866728 (15:06Z, schedule) und Kadenz-Endkontrolle 50850705717/50885735036
sind heute **success**. Keine verlorenen Queue-Flags (`lost` = 0; Queue = 12, Holds = 12,
manuelle Entwürfe = 53 laut `CADENCE-GATE-REPORT.md`).

## 2. Die drei Fenstertage – Slot- und Engine-Läufe (GitHub-API, `gh`)

| Tag | LIVE | Content-Engine v2 | Kadenz-Endkontrolle | Slot-Wache |
|---|---|---|---|---|
| Mo 14.12. | 0/2 | **0 Läufe** | **0 Läufe** | 1 Tick (06:29Z) – vor Ablauf der 45-min-Gnadenfrist des 06:10-Slots |
| Mi 16.12. | 1/2 | 5 Läufe: 4 failure, 1 cancelled, 1 success (23:32Z) | 3 Läufe: 2 failure, 1 cancelled | 2 Ticks, beide success (Slots „bedient“) |
| Fr 18.12. | 0/2 | 4 Läufe, alle failure – ausnahmslos nur im letzten Schritt „Do not report a quota deficit as success“ (ehrliches Tagesdefizit, kein Crash) | 5 Läufe, alle failure | 5 Ticks, alle success (Slots „bedient“) |

Lesart:

- **14.12. ist der Scheduler-Verlust-Tag** (Klasse aus Issue #601): Engine und Kadenz starteten
  gar nicht, und auch die Slot-Wache bekam an dem Tag nur einen Tick um 06:29Z – bevor der
  erste Slot (06:10Z + 45 min = 06:55Z) überhaupt als verpasst gelten konnte. Ein Netz, das am
  selben Haken hängt, kann einen ganzen Tag ohne Tick nicht fangen; ein Repo-Code-Fehler ist
  das nicht (die Entscheidungslogik ist per Selbsttest + Simulation auf den 14.12. korrekt:
  0 Läufe + Quote offen ⇒ „nachholen“ für beide Workflows).
- **16./18.12. liefen die Slots und scheiterten ehrlich am Tagesdefizit** der Endabnahme:
  Die Kandidaten des Tages fielen an harten Publish-Gates heraus (Faktenfrische-Holds, s. §3),
  die Quote-Nachfüllung (Re-Queue, dann Reserve) fand kein Material, das die Gates bestand.
  Roter letzter Schritt = korrektes Verhalten, kein API-Key- und kein Build-Befund.

## 3. Qualitätsblocker (warum die Nachfüllung leer griff)

- **Re-Queue:** 12 wartende Posts (`cadence_wait: true`, am 16./18.12. demotet, per
  Faktenfrische-Läufen am 19./21.12. mit „faktenfrische aufgehoben: faktencheck: …“ rearmt).
  **Alle 12 haben offene F4-Fachbefunde** (Ledger: 594 offene Befunde blogweit). Das
  Publish-Gate hält sie zu Recht zurück – sie live zu stellen und am selben Tag zurückzustufen
  war genau der #1279-Mechanismus („promote/demote-Schleife bei verbranntem Slot“).
- **Reserve:** Pool 10, **ready 2/6** (Stand 21.12. 18:20Z). Die 2 ready-Kandidaten
  (`2026-12-19-handy-kosten-senken-…`, `2026-12-19-heizperiode-beginn-2026-…`,
  `faktencheck: 2026-12-21`, keine offenen Befunde) sind das Material für die Nachfüllung
  am 23.12. Die 6er-Ziel-Lücke ist der eigene Vorgang WF-D4E0 („Stock shortage“) und
  **nicht** Gegenstand von WF-3CAD.
- **Holds:** 12 gehaltene Posts, davon 2 >7 Tage (Redaktions-Standard RS2/RS3 seit 11.12.) –
  Verlust-Radar im Report, redaktionell zu bearbeiten, aber kein Fenster-Defizit (Holds werden
  zu Recht nicht gefördert).

## 4. Was #1279 (21.12. 11:56, `825112266`) bereits geschlossen hat – und was offen war

Bereits auf `main`: Defizit-Kappe der blinden Re-Queue (nur bis Minimum statt Tages-Max),
F4-Skip **in `cadence_guard.requeue_to_capacity`**, Rearm-Vorbedingung in der Faktenfrische
(kein Rearm bei offenen Befunden oder fehlender Quellenbasis), gezielter Reserve-Finish in der
Kadenz-Endkontrolle per Env, Timeout 45→75 min.

Offen war der **zweite Griff**: `publication_release.promote_requeue_to_min` (Engine-Endabnahme,
Kadenz-Backstop, Deploy-Refill) kannte den F4-Skip nicht. Es versuchte jeden der 12
F4-blockierten Wartenden einzeln – Vorheilung, Qualitätsmessung, vollständiger Hugo-Build,
STRICT-Publish-Gate – nur um ihn bytegenau wieder zurückzustellen. Bei 12 Kandidaten sind das
12 volle Builds, bevor die Reserve-Nachfüllung überhaupt drankommt (Timeout-Risiko in der
75-min-Endkontrolle, Klasse #1230).

**Fix in diesem Lauf:**

- `scripts/cadence_guard.py`: `_offene_befund_slugs()` → öffentliche SSOT-Helferin
  `offene_befund_slugs()` (Verhalten unverändert: Ledger-Fehler ⇒ `None` ⇒ kein Skip,
  Gate entscheidet).
- `scripts/publication_release.py`: `promote_requeue_to_min` überspringt F4-blockierte
  Kandidaten namentlich („⛔ Re-Queue-Fallback zurückgestellt (offene Fachbefunde): …“) –
  analog zu Weiterleitungsquelle und Reserve-Sperre im selben Griff. Kein Kandidat wird
  dadurch freigegeben; das Publish-Gate bleibt die Instanz für alle Nicht-Übersprungenen.
- `scripts/tests/test_publication_reliability.py`: neuer Test
  `test_requeue_fallback_skips_open_f4_befunde` (Blockierter wird ohne Validator-Aufruf
  übersprungen und bleibt bytegleich; freier Kandidat füllt das Minimum).

## 5. Fenster-Forecast (simuliert mit `cadence_guard.defizit_fenster_start`)

Fenster = letzte 3 Publikationstage **strikt vor** heute. Mit 21.12. erfüllt (2/2) und
unter der Bedingung 23.12. ≥2 und 25.12. ≥2:

| Health-Lauf am | Fenster | `--check` |
|---|---|---|
| Di 22.12. / Mi 23.12. | 16., 18., 21.12. | rot (16./18. noch im Fenster) |
| Do 24.12. / Fr 25.12. | 18., 21., 23.12. | rot (18. noch im Fenster) |
| **Sa 26.12.** | 21., 23., 25.12. | **grün** |

Scheitert der 23.12. erneut, verlängert sich das Rot entsprechend (nächste Chance Di 29.12.
mit Fenster 23./25./28.12. – bei dann erfüllten Tagen). **Keine Rückdatierung, kein
Gate-Bypass:** `--check` bleibt bis dahin ehrlich Exit 1; dieser Lauf ändert daran nichts
und macht es nicht grün.

## 6. Verifikation

```text
python3 scripts/cadence_guard.py --selftest                       # ✅ Exit 0
python3 scripts/publication_release.py --selftest                 # ✅ Exit 0
python3 scripts/slot_wache.py --selftest                          # ✅ 33 Fälle
python3 -m unittest …test_requeue_fallback_skips_open_f4_befunde  # ✅
        …test_requeue_fallback_does_not_promote_a_reserve_hold     # ✅
        …test_requeue_fallback_restores_rejected_and_fills_min     # ✅
        …test_requeue_alias_source_is_never_promoted               # ✅
python3 scripts/cadence_guard.py --check                           # Exit 1 (erwartet, s. §1/§5)
python3 scripts/engine_issue.py --lage                             # erfuellt (2/2 heute)
python3 scripts/slot_wache.py --pruefen --ohne-dispatch            # Exit 0 (2/2 heute)
```

*Hinweis zur Beleglage: Die Schrittliste der Läufe (oben) stammt aus der GitHub-API
(`gh run view`); das Log-ZIP selbst war aus der Sandbox nicht abrufbar (results-receiver
EOF) – die Klassifikation „ehrliches Tagesdefizit statt Crash“ stützt sich auf den
fehlschlagenden Schritt (nur der Defizit-Schluss) und den Repo-Zustand.*
