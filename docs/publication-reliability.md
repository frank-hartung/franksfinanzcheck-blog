# Veröffentlichungs-Zuverlässigkeit – Issue #217 / #287 / #537 / #538

## Nachhärtung am 03.10.2026 (Issue #538 / WF-7C1F – erster #537-Fix wurde übersprungen)

- Der erste #537-Fix ergänzte korrekt `actions/deploy-pages`, wurde nach dem
  Merge aber **nicht ausgeführt**: Der Push-Lauf `37086053804` endete grün,
  während sowohl `deploy` als auch `pages-deployment` übersprungen wurden.
- Ursache: Das Deploy-Entlastungs-Gate las weiterhin nur die Commit-Nachricht
  des `gh-pages`-Branches. Der Cache war durch einen älteren manuellen Lauf
  bereits auf Source-SHA `c721e2a` aktualisiert. Da zwischen diesem Cache-Stand
  und dem #537-Merge nur Workflow/Dokumentation lagen, wertete die Negativliste
  alles als deploy-irrelevant. Die echte Deployment-API zeigte dagegen
  weiterhin als jüngsten öffentlichen Stand `f641f41` vom 30.09.; es existierte
  **kein** offizielles Deployment von `main`. Der Reparaturjob war vorhanden,
  konnte wegen des vorgeschalteten Gates aber nie anlaufen.

### Dauerhafte Nachhärtung #538

1. Das Gate trennt nun Cache und Auslieferungsnachweis: `gh-pages` bleibt nur
   Diff-/Audio-/Audit-Basis; Live-Beleg ist ausschließlich das neueste
   Deployment im Environment `github-pages` für Ref `main` mit Status
   `success`.
2. Vor jedem Entlastungs-Shortcut müssen Source-SHA des erfolgreichen
   offiziellen Deployments und Source-SHA in der `gh-pages`-Commit-Nachricht
   identisch sein. Fehlt Deployment, Status oder API-Antwort, gilt
   **fail-safe `deploy=true`**. Damit bootstrapped bereits der Merge dieses
   Fixes den zuvor übersprungenen Pages-Job.
3. Erst nach dieser Invariante dürfen ein identischer Zielstand oder reine
   Zustands-/Doku-Pfade den teuren Build überspringen. Ein frischer Cache kann
   nie wieder einen fehlenden öffentlichen Livegang verdecken.
4. Der Vertragstest `test_pages_deployment_guard.py` friert API-Abfrage,
   Erfolgsstatus, SHA-Gleichheit und die Reihenfolge „Live-Beleg vor Skip“ ein.

## Befund am 03.10.2026 (Issue #537 – öffentliche Auslieferung dauerhaft unter Mindestziel)

- Symptom: `publication_check.py --online` meldete am 02.10. 23:45 UTC
  `source=2/2` (`2026-10-02-gasabschlag-berechnen-…`,
  `2026-10-02-preiswert-surfen-…`), aber `delivered=0/2`. `publication_incident.py`
  diagnostizierte reflexhaft „Source ok, Public defizit → Deploy/CDN-Propagation“
  und stieß – wie bei jedem Public-only-Defizit – nur `deploy.yml` erneut an.
  Das Muster war nicht neu: Dieselbe Diagnose wurde seit dem 30.09.2026 bei
  **jedem** Lauf gestellt, ohne dass sich etwas änderte.
- **Root-Cause (die eigentliche Ursache, nicht „CDN-Lag“):** Die Pages-
  Konfiguration dieses Repos steht auf `build_type: workflow`, und das
  GitHub-Environment `github-pages` ist mit einer Branch-Policy
  (`main`, `gh-pages`) angelegt – beides Voraussetzungen für ein offizielles
  Actions-Pages-Deployment (`actions/deploy-pages`). `deploy.yml` kannte diesen
  Schritt nie; es pushte ausschließlich mit `peaceiris/actions-gh-pages` auf den
  Branch `gh-pages`. Solange die Pages-Quelle „Branch“ war, hat GitHub jeden
  Push automatisch gebaut und ausgeliefert (`github-pages[bot]`-Deployments,
  zuletzt SHA `f641f413`, **2026-09-30T13:00:07 UTC**). Seit genau diesem
  Zeitpunkt ist die Quelle `workflow` – jeder weitere Push auf `gh-pages` wurde
  von GitHub Pages kommentarlos **ignoriert**. Der Deploy-Job meldete trotzdem
  `success` (er pusht ja erfolgreich einen Branch), der `deploy-gate`-Vergleich
  und `deploy_drift_guard.py` hielten `gh-pages` weiter für die SSOT des
  Live-Stands – beide Annahmen waren seit dem 30.09. falsch. Ergebnis: Die
  öffentliche Site war über drei Tage auf dem Stand vom 30.09. eingefroren,
  während Source, Gates, Reserve und `gh-pages`-Branch vollkommen gesund
  aussahen. Jede automatische Recovery (erneuter `deploy.yml`-Lauf) wiederholte
  exakt denselben wirkungslosen Schritt.
- Auslöser des Quellwechsels (Branch → Workflow) ist aus dem Repo-Verlauf nicht
  rekonstruierbar (keine Audit-Log-Berechtigung in dieser Umgebung); relevant
  für die Reparatur ist nur, dass der Workflow ab sofort zur **tatsächlichen**
  Pages-Konfiguration passt, statt sich auf eine der beiden Quellen zu
  verlassen.

### Dauerhafte Reparatur 03.10.2026

1. `deploy.yml`: Nach dem `peaceiris`-Push (bleibt als Cache-/Backup-/
   Audio-Quelle für `gh-pages` bestehen) lädt `actions/configure-pages` +
   `actions/upload-pages-artifact` denselben `public/`-Stand als Artefakt hoch.
   Ein neuer Job `pages-deployment` (Environment `github-pages`, Rechte
   `pages: write` + `id-token: write`) liefert mit `actions/deploy-pages` aus –
   das ist jetzt der einzige Schritt, der tatsächlich bestimmt, was öffentlich
   erreichbar ist.
2. Die Environment-Branch-Policy (`main`, `gh-pages`) bleibt unverändert aktiv:
   Ein versehentlicher Lauf von einem Feature-Branch kann nicht mehr
   ausliefern, selbst wenn `workflow_dispatch` falsch ausgelöst würde – vorher
   hätte ein solcher Lauf blind auf den Produktions-`gh-pages`-Branch gepusht.
3. `gh-pages`-Branch, `deploy-gate`-Diff-Logik und `deploy_drift_guard.py`
   bleiben als Cache-/Entlastungs-/Audit-Mechanismus bestehen (Audio-Cache,
   Offsite-Backup, Deploy-Entlastung) – sie sind jetzt aber ausdrücklich NICHT
   mehr die Quelle der Wahrheit für „live“. Das ist ausschließlich
   `GET /repos/.../deployments?environment=github-pages` bzw. der öffentliche
   Nachweis aus `publication_check.py --online`.
4. Empfehlung für die nächste Inbetriebnahme: `Deploy auf GitHub Pages` einmal
   manuell auslösen und im Lauf-Summary prüfen, dass der neue Job
   `pages-deployment` grün ist und `actions/deploy-pages` eine `page_url`
   liefert. Erst danach `Publication Delivery` erneut laufen lassen.

## Befund am 15.09.2026 (Issue #287 – öffentlicher Mindestziel-Bruch)

- Mo 14.09. UTC: Source hatte zeitweise nur **1 LIVE-Artikel**. Der öffentliche
  Nachweis (`publication_check.py --online`) meldete zu Recht
  `delivered=[frugalismus-tricks]`, `ok=false` → Issue #287.
- Root-Cause: `publish_gate.py` im **Deploy** verwarf den neuen Tages-Artikel
  (`2026-09-14-finanzplan-…`, FM-Korruption `---TITEL:`) und stufte/verwarf
  weitere Kandidaten. Die Quote-Nachfüllung (Re-Queue + Reserve) lief nur in
  Engine-Endabnahme und Kadenz-Backstop – **nicht** im Deploy. Zwischen
  Gate-Verwurf (~22:23 UTC) und nächtlichem Backstop (~23:11 UTC) stand die
  öffentliche Site unter dem Mindestziel.
- Zweitrangig: `data/reserve-readiness.json` zählte bereits live geschaltete
  Slugs weiter als `ready=true` → Content-Reserve-Gate sah 6/6, obwohl der
  echte Pool kleiner war (Issue #295).

### Dauerhafte Reparatur 15.09.2026

1. `publication_release.refill_to_min()` – gemeinsame Brandschutzlinie
   (Re-Queue → Reserve bis LIVE-Minimum, ohne KI).
2. `deploy.yml` ruft nach `publish_gate` `publication_release.py --refill-only`
   auf; Heilungen laufen über den bestehenden Gate-Diff-Commit.
3. `reserve_readiness`/`reserve_gate` zählen ready **nur** aus aktuellen
   `draft+reserve`-Entwürfen (kein Blindvertrauen auf das `ready`-Feld).
4. `reserve_pool.reserve_drafts()` priorisiert hash-zertifizierte Kandidaten.
5. `publication_incident` stößt bei Source-Defizit zuerst die Kadenz-
   Endkontrolle an, nicht nur Deploy.
6. Regressionen: `scripts/tests/test_publication_reliability.py`
   (`QuoteRefillAfterGateLossTests`, `ReserveCertFreshnessTests`).

## Befund am 15.09.2026 (Issue #295 – Content-Reserve tagelang rot)

- Der nächtliche Reserve-Lauf `34949097389` (03:25 UTC) war nach 12 grünen
  Fachstufen rot: Der Sicherungs-Schritt kollidierte beim Rebase mit dem
  parallel laufenden Deploy-/Auslieferungslauf genau auf
  `data/reserve-readiness.json` (Deploy-Commit `344bc20`, 10:50:30 UTC), und der
  End-Gate meldete zu Recht Knappheit (Pool 5 Entwürfe < Ziel 6).
- Drei weitere Ursachen machten die Knappheit chronisch: Der Top-up produzierte
  höchstens einen Kandidaten pro Nacht (Verbrauch: bis 3/Tag), der
  In-Flight-Schutz blockierte den Nachschub derselben Nacht, und
  `check_length.py` übersprang Entwürfe – zwei Pool-Kandidaten wurden deshalb
  nie verlängert (Struktur-Score 0.70 bei < 1.200 Wörtern).
- Zusätzlich staggte der Lauf mit `git add -A` auch LIVE-Content und Live-Cover
  mit, die korpusweite Heiler der Veredelungs-Kette nebenbei verändert hatten.

### Dauerhafte Reparatur 15.09.2026

0. **Heiler-Deckung (Nachtrag 15.09.2026):** Jedes Gate, das über die Reife
   entscheidet, hat jetzt einen Heiler. Das Meta-Gate verlangt ein Satzende der
   Description (−0,3) – `meta_optimizer.py` prüfte bisher nur die Länge, ein
   Kandidat mit punktloser Description hing damit dauerhaft bei `meta 0.70`
   unter der Schwelle 0.85 und der Pool erreichte `RESERVE_TARGET` nie
   (Schwesterbefund zum Struktur-Gate, das `check_length.py` heilt). Der Heiler
   spiegelt das Gate (`desc_has_sentence_end`), repariert deterministisch ohne
   KI und wird am Ende der Kette erneut angewendet (letzte Instanz).
1. `git_sync.sh`: Zertifikat und Cover-Manifest sind maschinengenerierte
   Artefakte → Auto-Heilung nach „letzter Schreiber gewinnt“. Ebenso heilt ein
   Konflikt auf einem Reserve-Kandidaten (beide Seiten `draft+reserve`):
   Kandidaten sind maschinenverwaltet und ihr Hash-Zertifikat gilt exakt für
   diese Bytes. Live-Content, Re-Queue-Posts und Hand-Entwürfe bleiben ein
   harter Stopp (kein Blind-Merge).
2. `reserve_finisher.py`: **Live-Korpus-Isolation** – außerhalb der
   Pool-Kandidaten wird jede Änderung bytegenau zurückgestellt, neue
   Fremd-Dateien wandern in Quarantäne; Cover werden nur noch pro Kandidat
   gerendert.
3. `reserve_stage_guard.py` (neu): Staging-Politik – nur Pool-Content wird
   committet, Live-Content wird gemeldet statt mitgeschrieben.
4. `reserve_converge.py` (neu): begrenzte, zielgerichtete Konvergenz
   (max. 3 Runden, Batch = Fehlbestand, Dedup + Kapazitätsdeckel) ersetzt den
   wirkungslosen Einzel-Nachschub; `RESERVE_FORCE_TOPUP` hebt den
   In-Flight-Schutz nur dort und nur begrenzt auf.
5. `check_length.py`: `--include-drafts` + `--file` – Pool-Kandidaten werden
   verlängert, der Korpus bleibt unangetastet (Reserve-#4-Klasse).
6. `reserve_gate.py`: Frische-Prüfung des Zertifikats
   (`RESERVE_CERT_MAX_AGE_H`, Default 36 h) – veraltete Zertifikate sind kein
   Reife-Nachweis.
7. Regressionen: `scripts/tests/test_reserve_pipeline.py` (neu),
   `scripts/tests/test_git_sync.py` (Zertifikat-/Manifest-Konflikt),
   Selbsttests in `content-reserve.yml`.

Details, Beweise und Runbook:
`docs/archiv/CONTENT-RESERVE-295-REPARATUR-2026-09-15.md`.

## Befund am 22.09.2026 (Issue #349 – eine Gate-Regel ohne Heiler)

- Der nächtliche Reserve-Lauf `35706157938` (22.09., 08:41 UTC) war nach allen
  Fachstufen rot: `Stock shortage must not look successful`. Das Zertifikat
  wies **5/6** aus – ein Kandidat war nicht reif, einer war bereits
  ausgemustert (`blocked`, 2 Treffer).
- **Root-Cause 1 – Intent-Gate ohne Heiler.** `publish_gate` erzwingt als
  Kriterium 5 den Intent-Wächter (`affiliate_intent_guard.py`, IW0–IW9). Die
  Heiler-Kette der Reserve (`reserve_finisher.HEALER_CHAIN`) fuhr ihn nicht –
  obwohl der Wächter seinen Heil-Aufruf `--fix --heal --file <pfad>`
  ausdrücklich für die Reserve mitbringt. Der Konvergenz-Nachschub erzeugte
  einen Kandidaten (`2026-09-22-stromfresser-…`), der Wächter meldete „IW8 –
  Anker nennt kein Angebot“, die Zertifizierung läuft im STRICT-DRY-RUN
  (schreibt nicht) → 5/6. Beweis, dass der Fund heilbar war: Der tägliche
  Affiliate-Lauf heilte DIESELBE Datei sieben Minuten später mit DEMSELBEN
  Skript **byte-identisch** (`f7cb1481`, 08:56:35 UTC).
- **Root-Cause 2 – Quarantäne zählte Zertifizierungen statt Läufe.** Ein
  Nachtlauf zertifiziert mehrfach (Stufe 3 + jede Konvergenz-Runde); der
  Zähler `RESERVE_QUARANTINE_HITS` (Vertrag: zwei **Läufe**) war damit schon
  nach einer Nacht voll. Zusätzlich lag `data/reserve-quarantine.json`
  ungetrackt – das „Gedächtnis über Läufe hinweg“ begann jeden Lauf bei null.
- **Root-Cause 3 – ein quarantänisierter Entwurf verschwand spurlos.** Die
  Staging-Politik kannte nur `reserve: true`; `reserve_quarantine` ersetzt die
  Fahne aber durch `reserve_blocked:` (Zusage: „nichts wird gelöscht“). Der
  Entwurf `2026-09-22-50-30-20-im-test-…` wurde damit als fremder Content
  behandelt, nie committet und starb mit dem Runner (404 auf `main`, keine
  Commits zu diesem Pfad).

### Dauerhafte Reparatur 22.09.2026

1. `reserve_finisher.py`: `affiliate_intent_guard.py --fix --heal --file`
   läuft zweimal in der Kette – nach dem Affiliate-Block und als
   **allerletzter Schritt** (Keyword-Lauf und URL-Hygiene liegen davor; nach
   dem Wächter wird der Kandidat bis zur Zertifizierung nicht mehr angefasst).
   Dieselbe Doppelung wie bei der CTA-Hygiene, weil fast jeder Schritt davor
   Anker, Route oder CTA-Satz umschreibt.
2. `reserve_finisher.py`: `keyword_optimizer.py --fix --include-drafts` läuft
   in Phase 2 und 3 (spiegelbildlich zur Live-Engine). Am Gate heilt das
   Keyword-Gate nur LIVE-Kandidaten (`keyword_self_heal_candidates` überspringt
   `draft: true`) – für die Reserve fehlte der Heiler komplett.
3. `reserve_healer_coverage.py` (**neu**): Deckungs-Wache „ablehnende
   Publish-Gate-Regel ↔ Heiler der Reserve-Kette“. Die Regeln werden aus
   `publish_gate.py` gelesen (jede `<regel>_failures`-Funktion), nicht
   abgetippt; jede Regel braucht einen Heiler in der Kette oder eine begründete
   Ausnahme. Eine Lücke stoppt `reserve_finisher --finish` laut und früh
   (`::error::`, rc=1) statt als stiller 5/6-Lauf. Der Selbsttest beweist, dass
   der reale #349-Fall, eine neue Gate-Regel, eine Ausnahme ohne Begründung,
   eine verschwundene Regel und ein Heiler-Tippfehler erkannt werden.
4. `reserve_quarantine.py`: Treffer zählen **Läufe** (`GITHUB_RUN_ID`; ohne
   Actions der Kalendertag) – mehrfache Zertifizierungen einer Nacht zählen
   zusammen einmal. Der Vertrag „zwei Läufe mit demselben Fund“ gilt wieder.
5. `reserve_stage_guard.py`: `reserve_blocked`-Entwürfe sind Reserve-Eigentum
   und werden gestagt; `data/reserve-quarantine.json` gehört zum Commit (nur so
   überlebt der Zähler den Lauf). Live-Content (`reserve_published`,
   `draft: false`) bleibt wie bisher unangetastet.
6. Regressionen: `scripts/tests/test_reserve_pipeline.py` – Intent-Heiler in
   der Kette + seine Wirkung (ID: IW8) samt Verdrahtungs-Beweis
   (`--file` erreicht den Wächter), Lauf-Zählung, „nichts geht verloren“,
   Deckungs-Wache. Selbsttest des Finishers rechnet die Deckung mit.

Runbook-Schnelltest nach dem Deploy:
`python3 scripts/reserve_healer_coverage.py` (grün = jede Gate-Regel gedeckt),
`python3 scripts/reserve_finisher.py --selftest`, `python3 scripts/reserve_quarantine.py --selftest`,
`python3 -m unittest scripts.tests.test_reserve_pipeline -v`.

## Befund am 08.09.2026

- Issue #217 dokumentiert am 07.09. mehrfach 0 veröffentlichte Artikel und
  bis zu sechs Gate-Holds (Länge, Qualitäts-Score, Titel, Textverständnis).
- Engine-Erfolg bezog sich auf Frontmatter **vor** späteren Gates.
- Der Backstop zählte vor seiner Reserve-Veröffentlichung, nicht nach den
  Deploy-Gates, und konnte trotz Defizit erfolgreich enden.
- `publish_day_check.py` akzeptierte bereits einen Entwurf als erfüllte Kadenz.
- Im untersuchten Checkout liegen **keine Reserve-Entwürfe**. Zwei Artikel
  haben dort ein freigegebenes Frontmatter für Montag; das ist kein Beleg,
  dass beide öffentlich ausgeliefert wurden. Der öffentliche Abruf aus der
  Arbeitsumgebung scheiterte mit TLS-EOF. Die Nutzerbeobachtung „nur einer“
  wird deshalb nicht durch die Repository-Zahl widerlegt.

## Neuer Betriebsvertrag

UTC bleibt die Zeitbasis der bestehenden Kadenz (Mo/Mi/Fr, mindestens 2,
standardmäßig höchstens 3). Keine Rückdatierung, keine Veröffentlichung am
Dienstag zur nachträglichen Schönung des Montags. GitHub-Cron ist best effort;
eine absolute Ausfallfreiheit kann weder GitHub noch ein KI-Provider garantieren.

1. Engine und Backstop verwenden dieselbe `content-bot`-Sperre.
2. Nach allen Engine-Optimierungen: Score >= 0,85, echter Hugo-Build,
   Publish-Gates, Reserve-Nachfüllen, erneute Gates und Abschlusszählung.
   Gate-/Werkzeugfehler werden nicht in Erfolg umgewandelt.
3. Reserve-Kandidaten werden **einzeln** vor Freigabe am Qualitäts-Score und
   denselben Publish-Gates einschließlich gerendertem Affiliate-Nachweis geprüft.
   Ablehnung stellt den ursprünglichen Entwurf wieder her und versucht den
   nächsten Kandidaten; Werkzeugfehler stellen ebenfalls wieder her und stoppen.
4. Backstop um 10:35, 16:35, 19:35 und 21:35 UTC. Commit auch bei Teildefizit,
   expliziter Deploy auch bei unverändertem Source-Stand. Fehlende Quote = rot.
5. Reserve-Produktion täglich um 03:25 UTC, unabhängig vom Publikationstag.
   Ziel sechs **gate-geprüfte** Kandidaten, Bestand auf zwölf begrenzt.
   Der Nachschub ist bedarfsgesteuert statt mengenbegrenzt: Die Konvergenz-Stufe
   produziert in bis zu drei Runden exakt den Fehlbestand
   (`RESERVE_TOPUP_BATCH`, hart gedeckelt auf vier Generierungen pro Aufruf)
   und bricht bei Zielerreichung oder ohne Fortschritt ab. Ein Hash schützt vor
   veralteten Zertifikaten, ein Alter-Gate (36 h) vor eingefrorenen Nachweisen.
   Vorprüfung schreibt `data/reserve-readiness.json`. Freigabe prüft erneut;
   das Zertifikat ist niemals ein Gate-Bypass.
6. Öffentlicher Nachweis um 20:17/22:17 UTC und am Folgetag 07:17 UTC:
   Datum aus Source, URL in öffentlicher Sitemap **und** HTTP 200 am exakten
   Artikelziel mit Artikel-HTML. Redirects zur Homepage gelten nicht als Erfolg.
   Fünf Versuche mit 60 Sekunden Pause. JSON-Beleg als Actions-Artefakt.
7. Ein dedupliziertes Delivery-Issue bleibt bis zum erfolgreichen öffentlichen
   Nachweis offen. Bei Defizit: Deploy erneut anstoßen, am Publikationstag
   zusätzlich Backstop. Keine rekursive `workflow_run`-Reparaturschleife.
8. Die neuen Workflows sind im zentralen Fehler-Alerting erfasst.

## Inbetriebnahme / Abnahme

Änderungen müssen zunächst über den PR nach `main` übernommen werden. Die
Produktions-Jobs sind absichtlich auf `main` beschränkt; ein Feature-Branch darf
keine Produktionsartikel oder Deploys erzeugen.

Danach:

1. `Content-Reserve (täglicher Vorrat)` manuell starten; Bestand/Zertifikat prüfen.
   Die erstmalige Befüllung benötigt mehrere Läufe (Kostenlimit zwei Artikel/Lauf).
2. Bei zwölf Kandidaten und weniger als sechs Freigaben: Bericht und Gate-Logs
   redaktionell prüfen. Blockierte Texte nicht blind freigeben. Provider- und
   Themenprobleme können weiterhin menschliche Hilfe erfordern; sie sind nun rot
   und alarmiert, statt als gefüllter Pool zu gelten.
3. Am nächsten Publikationstag Engine und Endkontrolle prüfen. Nach dem Deploy
   `Publication Delivery (öffentlicher Nachweis)` starten. Abnahme erst bei
   mindestens zwei nachgewiesenen URLs und ohne Gate-Rückstufung im Folge-Deploy.
4. Issue #217 erst nach diesem öffentlichen Nachweis schließen. Ein erfolgreiches
   Dispatch oder ein Commit ist ausdrücklich kein Veröffentlichungsbeweis.
5. Über zwei Wochen mindestens sechs Publikationstage samt Folgetagsnachweis
   beobachten. Bei anhaltendem Provider-/Gate-Problem: Qualität reparieren,
   nicht Mindestschwellen absenken oder Veröffentlichungsdaten manipulieren.

## Lokale Regressionen

```sh
python3 -m unittest discover -s scripts/tests -v
python3 scripts/engine_generate.py --selftest
python3 scripts/reserve_pool.py --selftest
python3 scripts/publication_release.py --selftest
python3 scripts/cadence_guard.py --selftest
```

Abgedeckt: Entwürfe zählen nicht, Wochenendkadenz, Mindestziel, Gate-Ablehnung
mit nächstem Kandidaten, Wiederholung ohne Doppelveröffentlichung, manueller
Entwurfsschutz, Werkzeugfehler mit Rollback, Off-Day-Schutz, HTTP-Soft-404,
Netzfehler, Folgetagsalarm trotz eines vorhandenen Artikels, **Quote-Nachfüllung
nach Gate-Verlust im Deploy (#287)**, Reserve-Zertifikat ohne LIVE-Geister (#295).

Vollständige Provider-/Hugo-/Pages-Integration wird in der Produktionsabnahme
geprüft; lokale Unit-Tests allein beweisen keine erfolgreiche Auslieferung.

## Nachtrag 07.10.2026 – WACHE-609: „Deckung heißt Wirkung" (#609)

Die Produktions-Wache meldete für den 05.10.2026 **1/2** Artikel (P2) und
nannte im selben Body den Bestand: „2 von Gates gehalten". Die Ursache war
kein Alarm-, sondern ein **Heilungsproblem**: `data/reserve-readiness.json`
stand bei *Ziel 6, bereit 2* – **sieben Kandidaten allein am harten
Lesbarkeits-Gate** (Flesch 53,1–59,9; Schwelle `NEW_FLESCH_MIN` = 60 seit
#585), ein achter am Textverständnis. Die Deckungs-Wache führte die Regel
formal als „gedeckt", weil `profi_polish.py` in der Kette stand – **ein Name,
keine Wirkung**. Ein Vorrat, der sein Ziel nicht erreicht, kann weder einen
verpassten Slot (#601) noch einen Synchronverlust (#590) auffangen; der Tag
endet 1/2, die Wache öffnet den nächsten Auftrag. **Die Quote ist das
Symptom; der trockene Vorrat ist die Krankheit.**

Die dauerhafte Reparatur hat vier Teile:

1. `scripts/lesbarkeit_heiler.py` (**neu**) – der fehlende Heiler der Klasse.
   Stufe A deterministisch (Schachtelsätze an sicheren Nahtstellen zerlegen,
   Füllphrasen kürzen, Absatz-Split über die R5-SSOT), Stufe B KI-gezielt auf
   den echten Hebel: Flesch hängt hier an den **Silben je Wort** (VPN-Text:
   Ø Satzlänge 9,9 Wörter, Ø 1,95 Silben/Wort ⇒ 55,8), deshalb verlangt der
   Auftrag lange Komposita durch Alltagswörter zu ersetzen, bevor Sätze
   geschnitten werden. Das **Tor T1–T4** entscheidet, nicht der Schreiber:
   Flesch ≥ importierte Schwelle UND besser als vorher, kein neuer harter
   Textverständnis-Fund (`publish_gate.HARTE_REGELN`), Publikations-Vertrag
   V1–V3 (#607), formale Bewahrung (Links, /go/-Anker, Überschriften,
   Shortcodes, Tabellen, Zahlen-Multiset, Frontmatter byte-identisch, Länge
   ≥ 90 %). Scheitert eine Zeile, bleibt die Datei **byte-identisch** liegen.
2. **Wirkungsnachweis statt Namensliste:** `reserve_healer_coverage.py` führt
   jetzt `WIRKUNGS_PROBEN` + `wirkungsdeckung()` – für Regeln mit
   Zahlen-Versprechen (`PROBEN_PFLICHT`, zuerst `readability_failures`) muss
   mindestens ein Heiler eine **grüne Wirkungsprobe** haben
   (`python3 scripts/lesbarkeit_heiler.py --wirkungsprobe`, Exit 0, ohne Netz
   und Kontingent). `reserve_finisher.HEALER_CHAIN` fährt den Heiler als
   letzten Textschritt, vor Linker/URL-Hygiene/Intent.
3. **Governance-Regel C25 („Deckung heißt Wirkung")**: Code C25, weil „C24"
   im Haus die C24 Bank bezeichnet. Sie prüft Struktur **und** Wirkung (Probe
   jetzt grün), damit die Regel nicht wieder zu einer Behauptung veraltet.
4. **Der Weg zurück in die Produktion:** `requeue_quality_holds.py` kennt die
   Lesbarkeits-Klasse (Wort-Erkennung „Lesbarkeits-Gate"/„Lesbarkeits-Score")
   und hebt einen Hold nur auf, wenn die Schwelle im **Ergebnis** steht; die
   Live-Engine heilt in Phase 0.5 (Keys ergänzt) und Phase 2 die Artikel des
   Tages (`--new-only --fix`). `reserve_blocker_klassen.py` nennt den Heiler
   als Klassen-Heiler; `integrity_guard.FEST` führt ihn unter Siegel
   (Schwellen-Wache wie `publikations_vertrag.py`).

Regressionen: `scripts/tests/test_lesbarkeit_heiler.py` (29 Tests: Wirkung,
Tor-Sabotage, Stufe-B-Attrappe, Scope, Verdrahtung) und der erweiterte
Selbsttest der Deckungs-Wache.

## Nachtrag 07.10.2026 – WF-54C4 #610: „Ein Beleg gehört seinem Tag“ (#610)

Der Auslieferungskanal (P1, Marker `<!-- publication-delivery-slo -->`) meldete
für den **05.10.2026**: `Source LIVE 1/2`, `Öffentlich geliefert 1/2`
(Beleg-JSON im Issue-Body, UTC 2026-10-06T14:15:07Z). Der Fehltag selbst ist
nicht nachholbar – wohl aber die zwei Lücken, die ihn **unsichtbar** und den
Vorrat **schmaler** gemacht hätten.

**Die Nacht des 05.10.2026 in der Akte** (`data/audit/2026-10-05.jsonl`,
`data/content_fingerprints.jsonl`, `data/reserve-intake.json`):

| Zeit (UTC) | Ereignis |
|---|---|
| 21:27/21:59 | Der intakte Reserve-Kandidat `2026-09-10-energie-update-…` steht als Tageskandidat in der Scorecard (`live` 39, `freigabe_reif` 32, `blockiert` 0). |
| 21:51/22:16 | Zwei Fingerabdrücke desselben Textes (1557 → 1554 Wörter). |
| 22:20 | „Redaktions-Standard neu“ schreibt ihn KI-geheilt um – Flesch 44,3 + R7-Intro-Formel (Reparatur #607). |
| 22:41 | `publish_gate` stuft ihn auf `draft: true` zurück; der Tag steht bei **1/2**. |
| Nacht | Sichtung/Janitor lesen `reserve_published` + `draft: true` als **Rückläufer** („der Inhalt lebt live weiter“) und löschen den Text. Er war nie öffentlich; mit ihm verschwand das Material, das den nächsten Tag hätte tragen können. |

### Die zwei Befunde

1. **Der Beweis gehörte niemandem.** `scripts/publication_check.py` schrieb
   seinen Beleg bei jedem Lauf in dieselbe Datei `tmp/publication-receipt.json`,
   und `scripts/publication_incident.py` schloss das offene Issue bei jedem
   grünen Lauf – ohne zu prüfen, **welchem Tag** der Beleg gehört. Die SLO misst
   aber immer den *jüngsten* Publikationstag: Das Ticket vom 05.10. wäre am
   07.10. mit dem Beleg des 07.10. geschlossen worden. Der Fehltag wäre nie
   verbucht worden – und der Beweis mit der Datei überschrieben. Ein grüner
   Fremdtag darf keinen roten Tag abräumen.
2. **„Rückläufer“ war eine Behauptung.** `reserve_published` + `draft: true`
   galt Sichtung und Janitor als Beweis, dass der Inhalt öffentlich weiterlebt
   – die Signatur entsteht aber schon durch eine späte Gate-Zurückstufung
   (`publish_gate` → `park_state.hold`). Wer nicht beweisen kann, dass ein Text
   veröffentlicht wurde, darf ihn nicht als Kopie vernichten.

### Dauerhafte Reparatur

1. **Tagesgebundener Beleg:** `publication_check.py` schreibt zusätzlich
   `tmp/publication-receipt-<tag>.json` und eine versionierte Zeile in
   `data/publication-delivery-history.jsonl` (`beleg_schreiben()`). Der
   generische Beleg bleibt als Lauf-Artefakt; der Tagesbeleg ist der Beweis, der
   einem Tag gehört. Der Workflow lädt beide hoch
   (`tmp/publication-receipt*.json`).
2. **Tagesgebundener Abschluss:** `publication_incident.py` schließt nur mit
   einem Beleg **desselben** Tages. Zieht der gemessene Tag weiter, wird der
   Fehltag als **Quittung** verbucht („verbucht, nicht behoben“, Zahlen aus dem
   eingefrorenen Issue-JSON, Hinweis auf die verbotene Nachdatierung) – ohne Tag
   oder ohne Zahlen bleibt das Issue offen (fail-closed). Der Issue-Body trägt
   den gemessenen Tag sichtbar (`- **Gemessener Tag:** …`); Alt-Issues wie #610
   liefern ihn aus dem eingefrorenen Beleg-JSON.
3. **Nachweis-Pflicht beim Rückläufer:** `reserve_pool.live_zwilling()` sucht den
   LIVE-Artikel mit demselben Thema (gleicher Slug-Rumpf ODER gleicher
   normalisierter Titel). Ohne Zwilling ist der Entwurf kein Rückläufer, sondern
   **nicht ausgelieferter Nachschub**: `reserve_custody.bestandsaufnahme()`
   führt ihn als `ruecklaeufer_ohne_nachweis`, der Janitor löscht ihn nicht
   (Klasse `ohne-nachweis`, Berichtsfeld `wiederhergestellt`) und
   `reserve_pool.zurueck_in_den_pool()` holt ihn zurück in den Vorrat
   (Protokoll in `data/reserve-history.jsonl`). Mit belegtem Zwilling bleibt es
   bei der Sichtung – jetzt mit dem Zwilling im Löschgrund.
4. **Konvergente Nachfüllung:** `publication_release.py` füllt nicht mehr mit
   genau einem (doppelten) Durchgang nach, sondern in begrenzten Runden
   (`refill_until_min()`, Standard 3): Jede Runde räumt verworfenen Nachschub
   zurück in den Vorrat (`sichere_verworfene_nachschuebe()`) und greift dann den
   nächsten Kandidaten. Abbrüche: Mindestziel erreicht, kein Fortschritt (dann
   ausdrücklich „ehrliches Defizit“), Runden erschöpft, Off-Day (eine Runde, die
   nichts tun darf, wird gar nicht erst gestartet). Die Rettung zählt als
   Fortschritt – Zurückstufen darf Material kosten, aber nicht den nächsten
   Versuch.
5. **Governance C26 („Ein Beleg gehört seinem Tag“):** Die Regel prüft
   Tagesbeleg + Historie, den tagesgebundenen Schließpfad des Melders, die
   Konvergenz, die Nachweis-Pflicht beim Rückläufer und das Tages-Artefakt im
   Workflow – mit fünf Kunstbefunden im Kontrakt-Selbsttest.
   `publication_incident.py` steht zusätzlich in `GUARDS` (Selbsttest im
   vertraglichen Minimum, inklusive Uhr-Proben über `selftest_runner.py`).

### Betrieb: was tun, wenn ein Tag als Quittung verbucht ist

- **Vergangen ist vergangen.** Ein Fehltag wird nicht nachdatiert: kein
  Nachschieben mit altem Datum, kein Absenken von Schwellen, kein
  „kosmetisches“ Zurücksetzen des Messwerts. Die Quittung ist die Buchung.
- **Nachsehen, was der Tag wirklich hatte:** `data/publication-delivery-history.jsonl`
  (eine Zeile je Lauf: `day`, `source`, `delivered`, `ok`), der tagesgenaue
  Beleg im Lauf-Artefakt (`publication-receipt`) und der eingefrorene
  Beleg-JSON im Issue-Body.
- **Vorwärts heilen:** Zuerst die Ursache des Fehltags, dann die Reserve.
  `python3 scripts/reserve_custody.py --md` zeigt, was ohne LIVE-Nachweis im
  Vorrat liegt; `python3 scripts/publication_release.py --refill-only` füllt
  konvergent nach; die Reserve-Kette (`content-reserve.yml`) heilt die Klassen,
  bevor der nächste Slot greift.
- **Rückläufer prüfen:** Ein Löschgrund des Janitors nennt jetzt den belegenden
  Zwilling. Fehlt der Nachweis, ist der Text Material – er landet wieder im
  Vorrat statt im Nichts.

Regressionen: `scripts/tests/test_publication_reliability.py`
(`NachschubOhneNachweisTests`, `KonvergenzTests`, `BelegJeTagTests`),
`python3 scripts/publication_incident.py --selftest`,
`python3 scripts/reserve_pool.py --selftest`,
`python3 scripts/reserve_custody.py --selftest`,
`python3 scripts/reserve_janitor.py --selftest`,
`python3 scripts/publication_release.py --selftest`.

## Nachtrag 07.10.2026 – WF-7C1F #611: „Die Klasse geht dem Kanal vor" (#611)

Der öffentliche Nachweis (`Publication Delivery`, Marker
`<!-- publication-delivery-slo -->`) lief am **05./06.10.2026 zweimal rot** und
erzeugte das generische Wartungs-Issue **#611** („Häufigste Ursachen: API-Key
abgelaufen / GitHub-Ausfall / transienter Fehler"). Keine dieser Ursachen traf
zu. Der Beleg sprach für sich selbst:

```json
{"day": "2026-10-05", "mode": "public", "minimum": 2, "maximum": 3,
 "source": ["2026-10-02-preiswert-surfen-…"], "delivered": ["2026-10-02-preiswert-surfen-…"],
 "errors": [], "ok": false}
```

`delivered == source` und `errors: []`: **Die Auslieferung war vollständig –
der Bestand trug den gemessenen Tag nicht.** Der Montag endete bei 1/2 LIVE
(der 19:22 UTC nachgelieferte Slot rettete genau einen Artikel, und Nachtragen
von Inhalten ist verboten). Damit konnte kein Lauf diesen Tag mehr bestätigen;
jeder weitere Lauf musste rot bleiben und meldete die Ursache nicht, weil der
Schritt „Missing public delivery is a failed run" nur ein Sammel-Boolean prüfte.
Das zentrale Fehler-Alerting legte deshalb ein Wartungs-Issue mit falschem
Runbook an – obwohl der Fachkanal `engine-deficit` (C23, #602/#608) für genau
diesen Zustand existiert: dieselbe Doppelmeldung, nur beim zweiten Melder
derselben Sache.

### Dauerhafte Reparatur

1. **Die Klasse gehört in den Beleg** (`scripts/publication_check.py`): Neue
   reine Funktion `klasse(result)` mit vier Defizitklassen plus `ok` –
   `quelle_unter` (Bestand unter Mindestziel), `quelle_ueber` (über
   Tagesmaximum), `auslieferung` (Bestand im Band, öffentlich fehlt etwas),
   `unbekannt` (kein lesbarer Beleg, fail-closed). `ok` wird zuerst geprüft;
   die Klasse steht im Beleg (`check()`), im tagesgenauen Beleg, in der
   Historie (`data/publication-delivery-history.jsonl`) und auf der Kommando-
   zeile (`--klasse`, ohne Netz und ohne Schreiben; Exit 2 = kein Beleg).
   Die Klasse ist **additiv** – `ok` behält seine Bedeutung.
2. **Der Workflow antwortet der Klasse** (`.github/workflows/publication-delivery.yml`):
   Nach den beiden Belegen wird die Klasse des gültigen Nachweises gelesen
   (der zweite, wenn die Wiederherstellung lief) und mit einem eigenen,
   ehrlichen roten Schritt beantwortet statt mit dem Sammel-Boolean.
3. **Fachkanal mit Frischebeweis:** Der Schritt „TAGESDEFIZIT – Fachmeldung
   engine-deficit ist zuständig (Auslieferungs-SLO)" belegt den Fachkanal
   (`engine_issue.py --deficit`) **vor** dem roten Exit – nur dieser Schritt
   trägt die beiden Kennwörter, an denen die Stummschaltung des zentralen
   Fehler-Alertings hängt (#602-Regel). Überschuss (`quelle_ueber`) und
   Auslieferungsdefizit (`auslieferung`) bleiben laut mit eigenem Namen.
4. **Governance C28 („Die Klasse geht dem Kanal vor")** friert Klasse,
   Schrittnamen, Reihenfolge und die beidseitige Alerting-Zuordnung ein – mit
   sechs Kunstbefunden im Kontrakt-Selbsttest (u. a. Frischebeweis hinter dem
   roten Exit und ein stiller unbekannter Beleg).
5. **Regressionen:** `scripts/tests/test_publication_delivery_workflow.py`
   (Workflow-Vertrag: Klassenschritt, Schrittnamen, Reihenfolge, Alerting-
   Kennwörter, fail-closed) und `KlassenRoutingTests` in
   `scripts/tests/test_publication_reliability.py` (Klasse, Beleg, Historie,
   CLI). Bedienung: `npm run delivery:klasse` ·
   `python3 scripts/publication_check.py --selftest` (Logik-Beweis, uhrfest –
   läuft seit dieser Heilung automatisch im Qualitäts-Gate mit).

### Betrieb: welche Klasse ruft wen

| Klasse | Bedeutung | Zuständig |
|---|---|---|
| `quelle_unter` | Bestand unter dem Mindestziel des gemessenen Tages | Fachkanal `engine-deficit` (Nachfüllung durch Kadenz/Reserve) |
| `quelle_ueber` | Bestand über dem Tagesmaximum | Kadenz-Gate (stuft im nächsten Deploy zurück) |
| `auslieferung` | Bestand im Zielband, öffentlich fehlt etwas | Deploy/CDN, P1-Kanal (#610) |
| `unbekannt` | kein lesbarer Beleg | fail-closed laut – Belegkette prüfen |

Ein vergangener Fehltag wird weiterhin **nicht** nachdatiert: Der P1-Kanal
verbucht ihn als Quittung, die Klasse nennt nur den Besitzer der Heilung.

### gh-pages-Cache-Ausfall WF-54C4 / #932

Am 28.10.2026 scheiterte [Lauf 40735343102](https://github.com/frank-hartung/franksfinanzcheck-blog/actions/runs/40735343102) im Schritt „Deploy auf gh-pages“; die GitHub-Annotation meldet einen Git-Exit 1. Der genaue Git-Befehl und dessen Ursache sind ohne vollständiges Log nicht belegt. Das Auslieferungs-Siegel meldete zutreffend, dass kein Pages-Artefakt hochgeladen wurde; es war ein Folgefehler. Spätere Läufe, beispielsweise [40833583517](https://github.com/frank-hartung/franksfinanzcheck-blog/actions/runs/40833583517), lieferten wieder erfolgreich über den offiziellen Pages-Job aus.

Der `gh-pages`-Branch bleibt Cache, Audio-Quelle und Backup-/Diff-Spur, aber ist nicht die öffentliche Pages-Quelle. Sein Schreibfehler blockiert nun weder den Artefakt-Upload noch das offizielle Deployment eines bereits durch alle Qualitäts-Gates gegangenen Builds. Der Schritt ist auf 15 Minuten begrenzt; sein **ursprüngliches `outcome`** gelangt ins nachgelagerte Auslieferungs-Siegel. Ist der Cache fehlgeschlagen, übersprungen oder unbekannt, obwohl ein Artefakt erstellt wurde, bleibt der Lauf dort rot. Das Siegel unterscheidet weiterhin zwischen erfolgreicher und nicht belegter öffentlicher Auslieferung. Fehler der Qualitäts-Gates, des Uploads oder des offiziellen Deployments werden nicht unterdrückt. Ein Cache-Fehler wird nicht automatisch als behoben behauptet: Bei nicht übereinstimmender Cache-/Pages-SHA verlangt das Deploy-Gate weiterhin einen vollständigen Reparatur-Deploy.

**Betrieb:** Im roten Lauf zuerst das Log „Deploy auf gh-pages“ auf den konkreten Git-Befehl, Netzwerk-, Rechte-, Quota- oder Branch-Schutzfehler prüfen. Das Ergebnis des offiziellen `pages-deployment` und den Artefakt-Beleg separat prüfen; ein rotes Siegel allein beweist weder eine erfolgreiche noch eine ausgebliebene Auslieferung. Solange der Cache veraltet ist, können Audio-Wiederverwendung, Backup und Diff-Basis veraltet sein. Nach Behebung der Ursache den Deploy auf `main` manuell erneut auslösen und sowohl Cache-Schritt, offizielles Pages-Deployment als auch Siegel kontrollieren. Keine Branch-Schutzregeln abschalten und keinen Force-Push von Hand als Standardreparatur einsetzen. Regressionen: `python3 -m unittest scripts.tests.test_deploy_cache_isolation scripts.tests.test_pages_deployment_guard scripts.tests.test_deploy_publication_priority`.

### Zertifikats-Wahrheit und Schreibschutz für Reserve-Entwürfe (#900, 30.10.2026)

Der Daily-Lauf vom 30.10.2026 hat einen Fehler gezeigt, der nicht im Content
lag, sondern in der Buchführung: `data/reserve-readiness.json` belegte sechs
gate-fertige Reserve-Entwürfe mit ihrer SHA-256. Um 10:57 UTC heilte der
Pinterest-Watchdog drei dieser Entwürfe (Transparenz-Zeile über
`spam_guard.fix_blog`, gekürzte `keywords` über die Pin-Heiler) und committete
sie mit `git add -A`. Danach zeigte der Nachweis auf Bytes, die es nicht mehr
gab. Beide Vorgänge waren für sich „grün“; sichtbar wurde der Widerspruch erst
im nächsten Gate (`test_reserve_artifacts`, `test_inhalts_register`).

Drei Antworten, jede an der Ursache:

1. **Der Nachweis kann nicht mehr lügen.** `scripts/git_sync.sh` – der einzige
   Weg, auf dem Bots committen – zieht ungültige READY-Nachweise **vor** dem
   Commit zurück (`reserve_artifacts.py --withdraw-invalid`, keine
   Nachmessung) und nimmt den Rückzug in denselben Commit. Im Modus
   `--push-only` (der Workflow hat selbst committet) reist die Korrektur als
   eigener Commit hinterher. Nachgemessen wird dort, wo Hugo und Hunspell
   laufen: in der Reserve-Kette.
2. **„Nicht prüfbar“ ist nicht „falsch“.** Am selben Tag lief
   `--withdraw-invalid` ohne PyYAML. Jede Zeile lautete „Entwurf nicht
   prüfbar“, und der Rückzug nahm den ganzen Vorrat mit (6 → 0). Der
   destruktive Pfad prüft jetzt zuerst die Werkzeuge (`require_metadata_support`)
   und bricht mit Exit 2 ab, ohne eine Zeile anzufassen. `git_sync.sh` meldet
   das als Warnung und zieht nichts zurück.
3. **Reserve-Entwürfe sind bytegebunden.** `scripts/reserve_schreibschutz.py`
   kennt die eine Regel, die alle Hygiene-Heiler teilen: `draft: true` **und**
   `reserve: true` = nicht anfassen. `spam_guard.fix_blog` (Transparenz-Zeile),
   `pinterest_duplicate_guard` (Pin-Texte) und `pinterest_seo_healer` (Titel,
   Description, Keywords, Alt-Texte) melden den Fund weiter, schreiben aber
   nicht; die Heilung passiert beim Übergang in die Auslieferung, wenn der
   Entwurf kein Reserve-Entwurf mehr ist. Der Schutz ist rein textuell (kein
   PyYAML), damit er auch in Umgebungen ohne Zusatzpakete greift.

**Betrieb:** Ein zurückgezogener Nachweis ist kein Content-Problem. Er heißt
„nachmessen“ – `python3 scripts/reserve_recert.py --fix --refresh-stale` im
CI-Lauf mit Hugo und Hunspell. Ein Hinweis „unangetastet – bytegebundener
Reserve-Entwurf“ in `SPAM-REPORT.md` ist der Beweis, dass der Schutz gegriffen
hat, nicht eine offene Heilung.

**Regressionen:** `scripts/tests/test_reserve_schreibschutz.py` (Regel, alle
drei Heiler, Strukturvertrag), `WithdrawalTests.test_missing_parser_never_withdraws`
in `scripts/tests/test_reserve_artifacts.py`,
`ReserveNachweisWahrheitTests` in `scripts/tests/test_git_sync.py` (Vollmodus,
`--push-only`, Werkzeugausfall).

## 21.12.2026 – #1279: Die Defizit-Kette (blinde Förderung, stale Build, leere Reserve)

**Befund:** Jeder Publikationstag seit 27.11.2026 unter dem Minimum von 2.
Am 21.12.2026 stellte die Kadenz drei gate-blockierte Re-Queue-Posts live –
und stufte sie am selben Tag wieder zurück. Der Deploy starb einen Schritt
später am KI-Transparenz-Test, bevor die Quote-Nachfüllung laufen konnte.

**Drei verkettete Ursachen, drei Reparaturen:**

1. **Blinde Kadenz-Förderung bis zur Tages-Max** (`cadence_guard.py`).
   `requeue_to_capacity()` füllte den Tag ohne jede Gate-Prüfung bis MAX (3)
   und ignorierte die Neuproduktions-Reserve, die die Engine selbst schützt.
   Jetzt: Im Defizit (live < Minimum) fördert die blinde Re-Queue nur bis
   `max(Minimum, MAX − MIN_NEUE_PRO_TAG)`; Kandidaten mit offenen
   Fachbefunden (F4, Ledger-SSOT) werden übersprungen. Validierte Förderung
   bleibt `publication_release.promote_requeue_to_min`.
2. **Rearm auf Zuruf** (`faktenfrische.py:rearm_faktenfrische_hold`).
   Ein frischer `faktencheck`-Stempel legte Holds wieder in die Re-Queue –
   auch mit offenen Befunden und ohne `quellen:`-Basis. Jetzt ist der Rearm
   an beide Bedingungen geknüpft (keine offenen Befunde, belegte
   Quellenbasis); sonst bleibt der Hold stehen.
3. **Stale Build im Deploy** (`deploy.yml`). Build #1 lief *vor* dem
   Publish-Gate; demotete das Gate Kandidaten, verglich der
   KI-Transparenz-Test den alten Build mit dem mutierten Source und meldete
   M5-Funde für Pages, die gar nicht mehr existierten. Der Schritt steht jetzt
   nach allen Heilungen und dem letzten Rebuild und misst exakt das
   auszuliefernde Artefakt.

**Dazu:** Faktenfrische-Limit 27 → 30 (`data/agent_reach/faktenfrische.yaml`,
gemessener Bedarf 28 + 2 Reserve; Budget 27 riss eine Frist, C45 war rot).
Die Kadenz-Endkontrolle aktiviert per Env den *gezielten* Reserve-Finish
(nur Defizit-Anzahl Kandidaten, danach unverändert die harten Gates –
kein Marathon, kein Gate-Verzicht; Default bleibt aus, #258).

**Betrieb:** Ein Tagesdefizit ist jetzt ehrlich sichtbar statt durch
Promote/Demote-Churn verdeckt: Engine erzeugt neu (Reserve-Slot bleibt frei),
die Endkontrolle füllt validiert nach (Re-Queue → gezielter Finish → Reserve),
und jeder Schritt misst den Stand, der am Ende ausgeliefert wird.

## 21.12.2026 – #1279-Nachlauf: Sitemap-Fallback + WAF-Operator-Auftrag

**Befund:** Der öffentliche Nachweis (`publication_check.py --online`) verlangte
beide Belege: URL in `/sitemap.xml` **und** Artikel per Direktabruf. Ließ die
Cloudflare-WAF die Sitemap mit 403 abweisen (Allow-Regel für die Watcher-
Kennung `FFC-Publication-Watch/1.0` existierte nur als Operator-Vormerkung),
maß die SLO „Auslieferung fehlt“ – auch bei vorbildlich live stehenden
Artikeln. Ein Messfehler der Infrastruktur wurde so zum falschen P1-Alarm.

**Reparatur (`publication_check.py`):** Die Sitemap bleibt der Primärweg und,
wenn erreichbar, Pflicht (Entdeckbarkeit ist Teil des Beweises). Ist sie
*nicht* erreichbar, trägt die Direktprüfung der Artikel-URLs (HTTP 200,
echter Artikelinhalt, kein Soft-404) den Nachweis allein – fail-closed bleibt:
Fehlt ein Artikel auch direkt, bleibt der Tag rot. Der Beleg nennt den Weg
(`nachweis: sitemap+direkt | direkt`, plus `sitemap_fehler`), der Lauf warnt
laut per Annotation. Gemessen wird die *Auslieferung*; die blockierte Sitemap
ist ein Infrastruktur-Hinweis, kein Auslieferungsdefizit mehr.

**Operator-Auftrag (einmalig, Cloudflare-Dashboard, Zone
`franksfinanzcheck.de`):** Sicherheits-Wache → WAF → Custom rules → Regel
*ganz oben* anlegen:

- **Name:** `FFC Publication Watch Sitemap erlauben`
- **Bedingung (Expression):**
  `(http.request.uri.path eq "/sitemap.xml" and http.user_agent contains "FFC-Publication-Watch/1.0")`
  (Builder: Feld *URI Path* = `/sitemap.xml` **und** Feld *User Agent*
  enthält `FFC-Publication-Watch/1.0`)
- **Aktion:** **Skip** – für diese Regel alle angebotenen Komponenten
  überspringen (übrige Custom Rules, Managed Rules, Rate Limiting,
  Bot-/Super-Bot-Fight-Mode-Regeln).
- **Verifikation:** Der nächste Publication-Delivery-Lauf protokolliert im
  Beleg `sitemap: ok` und `nachweis: sitemap+direkt` ohne Warnung. Bis dahin
  misst der Fallback direkt und warnt – gewollt, damit der Auftrag sichtbar
  bleibt. Die Regel ist bewusst schmal (nur Watcher-Kennung, nur Sitemap-
  Pfad); sie lockert keinen Bot-Schutz für die übrige Fläche.

**Verifikation (21.12.2026, #1653):** `publication_check.py --selftest` grün
(inkl. Fallback-Fälle); komplette Governance-Kette lokal reproduziert
(`selftest_runner.py`: 313 Wachen + 626 Uhr-Proben grün) – der im PR-Gate
rot gemeldete Rollen-Katalog war Bestandsdrift des Tages (zwei neue
Live-Seiten), kein Defekt der Änderung.

## 21.12.2026 – WF-7C1F: Die Klasse bestimmt den Rat (und den Schließpfad)

**Befund (Lauf 49705649609, 16.12.2026, `schedule`):** Der öffentliche
Nachweis war ehrlich rot – im Zielband fehlte öffentlich etwas. Der rote
Schritt hieß „AUSLIEFERUNGS-DEFIZIT – öffentlicher Nachweis fehlt“ und deckte
in seiner Bedingung **auch** `unbekannt` (kein lesbarer Beleg) ab. Das
zentrale Fehler-Alerting liest nur den fehlgeschlagenen Schrittnamen; aus
einem Sammelschritt kann es keinen Besitzer ableiten. Ergebnis: Meldung
**#1280** (WF-7C1F) mit dem allgemeinen Rat – *„API-Key abgelaufen (GROQ/
GEMINI)“*, *„GitHub-Ausfall prüfen“*, *„Workflow neu starten“*. Keine dieser
drei Ursachen kann diesen Schritt auslösen: Er benutzt weder ein Modell noch
eine Registry, und der Lauf hatte seine eigene Wiederherstellung (Kadenz-
Backstop + Deploy) bereits gefahren.

**Zweiter Befund (dieselbe Meldung):** #1280 stand vom **19.11. bis
21.12.2026** offen. Sie schwieg bei jedem roten Lauf, weil die Fachkanäle
`engine-deficit` (Tagesdefizit) und „P1: Öffentliche Artikel-Auslieferung
unter Mindestziel“ den Zustand führten (#602-Stummschaltung) – und ein
Kanal, der nicht mehr schreibt, hatte keinen Schließpfad. Genau die
Sackgasse, gegen die der Alarm-Router gebaut wurde („Ein Melder ohne
Schließpfad ist ein Dauerläufer“).

**Reparatur 1 – getrennte Schritte (`publication-delivery.yml`):**

| Klasse | Schritt | Besitzer |
|---|---|---|
| `quelle_unter` | „TAGESDEFIZIT – Fachmeldung engine-deficit ist zuständig“ | Defizit-Wache (`engine-deficit`) |
| `quelle_ueber` | „KADENZ-ÜBERSCHUSS – Bestand über dem Tagesmaximum“ | Kadenz-Gate (stuft im Deploy zurück) |
| `auslieferung` | „AUSLIEFERUNGS-DEFIZIT – öffentlicher Nachweis fehlt“ | Auslieferung selbst (Deploy/CDN, P1-Kanal) |
| `unbekannt` | „BELEG FEHLT – kein lesbarer öffentlicher Nachweis (fail-closed)“ | der Nachweis selbst (Werkzeug/Artefakt) |

Beide bleiben ehrlich rot (`exit 1`). Neu ist nur, dass der fehlende Beleg
nicht mehr als Auslieferungsdefizit ausgegeben wird – *nicht gemessen* ist
keine Aussage über die Website.

**Reparatur 2 – ein Rat je Klasse (`alert-on-failure.yml`):** Die
Schrittnamen werden gelesen und auf vier Runbook-Klassen abgebildet:
`auslieferung-defizit`, `beleg-fehlt`, `kadenz-ueberschuss`, `tagesdefizit`.
Jeder Rat nennt Besitzer, Beleg (Artefakt `publication-receipt`, `--klasse`,
`cadence_guard.py --check`, `engine_issue.py --lage`) und den nächsten
Schritt. Der allgemeine Rat ist für diesen Workflow nicht mehr erreichbar.

**Reparatur 3 – Schließpfad (`uebergabeAnFachkanal`):** Gehört der Zustand
nachweisbar einem Fachkanal (offen **und** für diesen Lauf frisch belegt:
`engine-deficit`-Marker bzw. `<!-- publication-delivery-slo -->`), wird eine
offene generische Meldung **an ihn übergeben und geschlossen** – mit
Quittung im Body (Kanal, Nummer, Lauf, Rat dieser Meldung). Der bisherige
Body bleibt darunter erhalten, damit Marker, `alert-jobs` und Alt-Titel-
Erkennung (Dedupe, Aufräumlauf) unverändert funktionieren. Ist der Fachkanal
nicht beweisbar, bleibt es fail-open: Dann entsteht die Meldung mit dem Rat
ihrer Klasse.

**Eingefroren:** Governance-Regel **C28** prüft beides am echten Baum
(getrennte Schritte, ein Rat je Klasse, Übergabe statt Dauerläufer) und
weist die Rückkehr jeder Hälfte mit einer eigenen Sabotageprobe nach
(`governance_contract.py --selftest`, Fälle g–j). Verhalten:
`scripts/tests/sim/alert_scoping_sim.mjs` (Szenarien „WF-7C1F: …“), Struktur:
`scripts/tests/test_alert_scoping.py`,
`scripts/tests/test_publication_delivery_workflow.py`.

**Was diese Heilung NICHT tut:** Sie repariert keine Quote. Der Lauf vom
16.12. war zusätzlich ein echter Auslieferungsbefund am gemessenen Tag; die
Tageslage gehört weiter dem P1-Kanal (Beleg, Quittung, Nachmessung). Und ein
fehlender LIVE-Artikel ist nie durch einen Schlüssel zu beheben – genau
deshalb ist der Rat jetzt klassen-scharf.
