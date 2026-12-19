# Highend-Beweisbericht · Lighthouse 13.7.0 (Bump 13.6.0 → 13.7.0)

**Datum:** 15.12.2026
**Vorgang:** Dependabot-Bump #1545 (`chore(deps): bump lighthouse from 13.6.0 to 13.7.0`) und die daraus folgende Dauerhärtung
**Zweig:** `arena/2b6edeef-franksfinanzcheck-blog` (Basis `9eb8f03`)
**Status:** Version im Bestand, Schutzschichten verifiziert, Restbefunde benannt

---

## 0. Kurzfassung

1. **Die Anhebung ist vollzogen.** `package.json` (Zeile 396) und `package-lock.json` (Zeile 18 sowie die `node_modules/lighthouse`-Einträge) stehen auf `13.7.0`. Kein anderes Manifest des Repos deklariert `lighthouse`.
2. **Der Weg dahin war kein sauberer Merge.** PR #1545 (Lighthouse) und PR #1546 (jsdom) wurden im selben Zeitfenster auf `main` gemergt; der Squash-Merge von #1545 kollidierte mit #1546 und hinterließ in `package.json` **und** `package-lock.json` doppelte Schlüssel (`jsdom`, `lighthouse`) sowie eine Zeile ohne Komma. Beide Dateien waren damit kein gültiges JSON; `deps:check` brach mit Traceback ab, alle npm-Gates und die Sicherheits-Wache liefen rot. Aufgehoben in PR #1567 (`20ea9184`, gemergt 17:33:23Z).
3. **Die Reparatur ist kein Einzelfall-Patch.** `scripts/abhaengigkeits_wache.py` liest Manifeste jetzt über `json_strict()`, das bei doppelten Schlüsseln bewusst `Stoerung` wirft, statt still den letzten Wert zu nehmen. Ein unlesbares Lockfile wird als strukturierter Befund gemeldet, nicht als Absturz. Regressionstests liegen in `JsonVerfassungTest` (6 Tests), dazu ein Vertragstest über den echten Bestand.
4. **Neu in diesem Schritt: ein Guard für die zweite stille Fehlerklasse.** Unbekannte Audit-IDs filtert Lighthouse ohne Fehlermeldung (`core/config/filters.js`). Genau daran scheiterte jahrelang ein toter Eintrag (`uses-http2`). `scripts/tests/lighthouse_audit_ids.test.mjs` prüft die vier Konfigurationsstellen des Repos gegen den installierten Katalog – und ist im Wochenlauf verdrahtet.
5. **Kompatibilität geprüft, drei Auffälligkeiten behandelt.** Ein toter `skipAudits`-Eintrag wurde entfernt; die Skill-Dokumentation wurde auf 13.7.0 synchronisiert; ein echter Verhaltensunterschied im `llms-txt`-Spiegel (HTTP 429) wurde korrigiert und testgesichert.

---

## 1. Was tatsächlich passierte (Rekonstruktion)

| Zeitpunkt (UTC) | Ereignis |
|---|---|
| 2026-12-14 16:09:52 | PR #1546 (`jsdom 31.0.0 → 31.0.1`) gemergt |
| 2026-12-14 16:11:15 | PR #1545 (`lighthouse 13.6.0 → 13.7.0`) gemergt |
| 16:18 – 17:33 | Folge-Warnungen (`#1562`–`#1566`): Qualitätsprüfung rot, Wartungsprozesse gemeldet |
| 17:33:23 | PR #1567 (`fix(pipeline): … dauerhaft heilen`) gemergt |

Der Commit `20ea9184` beschreibt den Schaden ausdrücklich: In beiden Manifesten standen danach je zwei `jsdom`- und zwei `lighthouse`-Schlüssel, dazwischen eine Zeile ohne Komma. Der damalige Stand ist **nicht** der Dependabot-Commit, sondern dessen Reparatur – der Arbeitsbaum enthält die Reparatur als einzigen (squashierten) Commit `9eb8f03`; die Historie ist über die PR-API rekonstruiert, nicht aus `git log` ablesbar.

Die Wurzelursache liegt nicht in `npm` oder Dependabot, sondern im Merge-Mechanismus: Ein Squash-Merge übernimmt die Dateiversion des PR-Zweigs; kollidiert diese mit einer parallel gemergten Änderung an derselben Datei, entstehen Duplikate, die von keinem Linter der Datei selbst auffallen – sie sind syntaktisch gültig *bis zum* fehlenden Komma, und `json.loads` hätte die Dubletten ohnehin still kompiliert.

## 2. Warum „dauerhaft“ hier mehr als ein Patch heißt

Drei Fehlerklassen sind in diesem Vorfall sichtbar geworden; jede braucht eine eigene Sperre:

| Klasse | Symptom | Dauerhafte Antwort |
|---|---|---|
| Syntaxkorruption | Doppelte Schlüssel, fehlendes Komma → Datei ungültig | Strikter Parser + Lesbarkeitstest + Befund- statt Absturz-Vertrag |
| Stille Wirkungslosigkeit | Eintrag in `skipAudits`, den es nicht (mehr) gibt → Lauf bleibt grün, Absicht verpufft | Audit-ID-Guard gegen den installierten Katalog |
| Veraltete Nachbildung | Skill-Doku und lokaler Spiegel laufen weiter mit alter Semantik | Versionsspur in `VERIFIED_LIGHTHOUSE` + Vertragstests |

## 3. Die Schutzschichten im Bestand

| # | Schicht | Ort | Wirkung |
|---|---|---|---|
| 1 | Strikter JSON-Leser | `json_strict()` in `scripts/abhaengigkeits_wache.py` | `object_pairs_hook` erkennt jeden Schlüssel zweimal und nennt ihn im Fehler; `json.loads` würde sonst den letzten Wert genommen haben |
| 2 | Unabhängige Lockfile-Lesbarkeit | `pruefe_manifest_paar()` | Jedes Lockfile wird auch dann geparst, wenn kein Untergrenzen-Vertrag greift; Korrumpierung wird Befund |
| 3 | Befund statt Absturz | `--check`, `_paar_hook`, Overrides-Lesen | `Stoerung` wird abgefangen und in `REGEL_LOCK`-Befunde übersetzt; der Lauf bleibt für die übrigen Regeln prüfbar |
| 4 | Audit-ID-Guard | `scripts/tests/lighthouse_audit_ids.test.mjs` (neu) | 7 Tests gegen den echten Katalog des installierten Pakets |
| 5 | Verdrahtung | `.github/workflows/web-vitals-woche.yml` | Guard läuft nach `npm ci`, bevor Chromium und Messung starten |

Schicht 4 im Detail: Der Test liest `lighthouserc.cjs`, `lighthouse/assertions.json`, `e2e/variant-metrics.mjs` und `scripts/lighthouse_live.mjs`, sammelt die Audit-IDs aus `categories.*.auditRefs` und `groups.*.auditRefs` des installierten `default-config.js` und verlangt:

- jede `skipAudits`-ID existiert,
- jede Assertion in `assertions.json` löst sich auf eine existierende Kategorie oder ein existierendes Audit auf (mit `dom-size → dom-size-insight` als bewusster Ausnahme),
- `onlyCategories` nennt nur existierende Kategorien,
- die neun in 13.0 entfernten Legacy-Audits (`uses-http2`, `first-meaningful-paint`, `font-size`, `no-document-write`, `offscreen-images`, `preload-fonts`, `third-party-facades`, `uses-passive-event-listeners`, `uses-rel-preload`) kommen nirgends als ID vor,
- die Umbenennung, auf der der `dom-size`-Alias beruht, ist noch gültig (`dom-size` abwesend, `dom-size-insight` anwesend) und `modern-http-insight` als Ersatz für `uses-http2` vorhanden ist,
- der installierte Katalog gehört zur gepinnten Version in `package.json`.

Ohne `node_modules` überspringt der Test jede Prüfung mit Begründung – die Offline-Selbsttests vor `npm ci` dürfen nie vom Paketbestand abhängen (dasselbe Prinzip wie bei `scripts/lighthouse_live.mjs`, Vorgang #1026). Gegenprobe im Sandbox: Wird `uses-http2` wieder in `lighthouserc.cjs` eingetragen, schlägt Test 1 und Test 5 fehl; ohne `node_modules` sind alle sieben Tests sauber übersprungen.

## 4. Kompatibilität der Lighthouse-Stellen mit 13.7.0

| Stelle | Prüfung gegen 13.7.0 | Ergebnis | Maßnahme |
|---|---|---|---|
| `package.json`, `package-lock.json` | Version in beiden Manifesten identisch, nur Wurzelmanifest betroffen | `13.7.0` exakt gepinnt | keine Änderung |
| `lighthouserc.cjs` | `uses-http2` ist kein Audit mehr (entfernt in 13.0), `canonical` existiert weiter (`seo/canonical.js`) | Eintrag war wirkungslos | `uses-http2` entfernt, Begründung im Kommentar |
| `lighthouse/assertions.json` | 8 Assertions: 4 Kategorien + `largest-contentful-paint`, `cumulative-layout-shift`, `total-blocking-time`, `dom-size` | alle auflösbar; `dom-size` ist der Regelbuch-Key und wird über `AUDIT_ALIAS` auf `dom-size-insight` abgebildet | unverändert (Guard prüft die Auflösung) |
| `e2e/variant-metrics.mjs` | `onlyCategories: performance, accessibility, best-practices, seo`; gelesen werden `total-blocking-time`, `largest-contentful-paint`, `first-contentful-paint`, `cumulative-layout-shift`, `unused-css-rules` | alle vorhanden; Desktop-Profil wird über ein echtes Config-Objekt gesetzt, nicht über `preset` | unverändert |
| `scripts/lighthouse_live.mjs` | Schwellen ausschließlich aus `assertions.json`; Alias `dom-size → dom-size-insight` | korrekt; 27 Tests grün | unverändert |
| `scripts/design_variant_gate.py` | erzeugt `assertions.json` aus dem Regelwerk (`dom-size`-Key beabsichtigt) | keine Schwellenänderung in 13.7.0 | unverändert |
| `lighthouse_agentic.py` | `agentic-browsing`-Kategorie: sieben Refs, Fraktion-Regel | Referenzliste identisch (`agent-accessibility-tree`, drei WebMCP-Audits, `cumulative-layout-shift`, `llms-txt`, `ard-schema`) | `VERIFIED_LIGHTHOUSE` auf `13.7.0`, Semantik aktualisiert |
| `agentic_check.py` | lokaler `llms-txt`-Spiegel | siehe Abschnitt 5.2 | Korrektur + Tests |
| Skill-Referenzen | `seo-agentic/references/*` | Audit-Set unverändert; ARD-Namen und 429-Regel neu | Dokumentation nachgezogen |

## 5. Die drei Auffälligkeiten im Detail

### 5.1 `uses-http2` in `lighthouserc.cjs` – kein 13.7.0-Regression

`uses-http2` wurde in Lighthouse **13.0** entfernt und durch das Insight `modern-http-insight` ersetzt (das Audit ist keine eigenständige Prüfung mehr, sondern eine Insights-Ansicht). In 13.7.0 ist der Name im installierten Paket weder als Audit noch als Modulpfad vorhanden; `modern-http-insight` ist registriert und als Insights-Ref mit Gewicht 0 geführt. Die Zeile in `lighthouserc.cjs` war seit 13.0 ein toter Eintrag: Lighthouse filtert unbekannte IDs in `skipAudits` still heraus, der Lauf blieb grün, die Absicht („HTTP/2 nicht prüfen“) war bereits durch das Insight erfüllt. Entfernt wurde sie deshalb – nicht umbenannt: Ein Insight lässt sich in `skipAudits` nicht adressieren. Funktional ändert sich damit nichts; gewonnen wird ein ehrliches Konfigurationsdokument.

### 5.2 `llms-txt` und HTTP 429 – ein echter Spiegel-Fehler

Der lokale Spiegel in `agentic_check.py` behandelte **jedes** 4xx als `not-applicable`. Lighthouse 13.7.0 prüft dagegen:

```js
if (status >= HTTP_SERVER_ERROR_CODE_LOW || status === 429) {
  return {score: 0, displayValue: 'Failed with HTTP status 429'};
} else if (status >= HTTP_CLIENT_ERROR_CODE_LOW) {
  return {score: 1, notApplicable: true};
}
```

Ein Rate-Limit ist damit ein **Fehler**, kein Ausnahmefall: Eine Seite, die `/llms.txt` nur unter Last mit 429 beantwortet, wurde vom Skill als „info/not applicable“ gemeldet, während Lighthouse denselben Lauf als durchgefallenes Audit zählt. Die Korrektur trennt die Fälle; ein zusätzlicher Hinweis im Ergebnis erklärt die Abweichung, damit niemand später „HTTP 429“ als generischen Fehler liest.

Zwei weitere Grenzfälle wurden auf dieselbe Weise geprüft und angeglichen:

- **H1-Muster:** JavaScript nutzt `^[^\S\r\n]*#[^\S\r\n]+.+`; Python-`\s` schluckt auch `\r` und `\n`. Ein Umbruch direkt vor der Raute erzeugte im Spiegel eine Überschrift, die Lighthouse nicht als H1 zählt.
- **Länge:** `content.length` zählt UTF-16-Codepunkte. Ein Emoji wiegt dort zwei, in Python zählt `len()` einen. Bei genau 50 Zeichen kippte das Urteil.

`scripts/tests/test_agentic_llms_txt_mirror.py` (11 Tests) hält alle drei Fälle fest – inklusive Grenzfall „genau 50 UTF-16-Einheiten“ und „49“. Gegenprobe: Auf dem alten Stand fallen genau diese vier Tests an (429, CRLF-vor-Raute, Doppelklammer, 50-Zeichen-Grenze), auf dem neuen Stand sind alle grün. Die Tests überspringen sich mit Begründung, wenn die `requests`-Abhängigkeit des Skills im Python-Umfeld fehlt.

### 5.3 ARD-Manifestnamen – dokumentierte Abweichung, kein Befund

13.7.0 synchronisiert das Agentic-Resource-Discovery-Manifest: `/.well-known/ard.json` und `rel="ard"` sind der aktuelle Pfad, die Legacy-Namen `ai-catalog.json` und `rel="ai-catalog"` werden weiterhin gelesen, aber als „legacy location“ mit Warnschwere (Score 0.9) ausgewiesen. Der lokale Spiegel `agentic_check.py` prüft weiterhin nur die Legacy-Pfade; `/.well-known/ard.json` wird dort nicht separat abgefragt. Das ist **kein** Fehler der Versionsanhebung – die Legacy-Pfade bleiben gültig –, aber eine bekannte Lücke. Sie wird bewusst nicht in diesem Schritt geschlossen: Eine Erweiterung würde das Datenmodell der Prüfung (`catalog_url`, `signalled`) und zusätzliche Fixtures ändern; das wäre ein eigenes Feature mit eigenem Testpfad. Der Befund ist in der Skill-Referenz und hier dokumentiert.

## 6. Verifikation

| Prüfung | Befehl | Ergebnis |
|---|---|---|
| Version im Bestand | `node -e` gegen `package.json` und `node_modules/lighthouse/package.json` | gepinnt und installiert: `13.7.0` |
| Abhängigkeits-Wache (Selbsttest) | `python3 scripts/abhaengigkeits_wache.py --selftest` | 5 Parser, 9 Strukturregeln, 5 Gegenproben bestanden |
| Abhängigkeits-Wache (Struktur) | `python3 scripts/abhaengigkeits_wache.py --check` | 0 Fehler, 0 Warnungen |
| Wache-Regressionen | `python3 -m unittest scripts.tests.test_abhaengigkeits_wache` | 29 Tests OK |
| Selbstheilung | `python3 scripts/abhaengigkeits_selbstheilung.py --selftest` / `--wache` | Selbsttest grün, Verdrahtungswache grün |
| Manifest-Wache | `python3 scripts/manifest_guard.py --selftest` / ohne Argument | 19 Proben grün; 15 Dateien, 0 Befunde |
| Skill-Vertrag | `python3 scripts/skills_vertrag.py` | 90 Skills geprüft, 0 Befunde, 0 Warnungen |
| Markdown-Struktur | `python3 scripts/markdown_struktur_wache.py` | 179 Dateien, 0 Fundstellen |
| Workflow-Vertrag | `python3 scripts/workflow_vertrag_wache.py --gate` | 106 Workflows, vertragsgemäß (benötigt PyYAML) |
| Workflow-JS | `python3 scripts/workflow_js_wache.py --check` | alle `github-script`-Blöcke kompilieren |
| Labor-Selbsttest | `node scripts/lighthouse_live.mjs --selftest` | 18 Prüfungen, offline, ohne Browser |
| Labor-Tests | `node --test scripts/tests/lighthouse_live.test.mjs` | 27 Tests OK |
| **Audit-ID-Guard** | `node --test scripts/tests/lighthouse_audit_ids.test.mjs` | **7 Tests OK** |
| **llms-txt-Spiegel** | `python3 -m unittest scripts.tests.test_agentic_llms_txt_mirror` | **11 Tests OK** (mit `requests`; sonst übersprungen) |

Die Advisory-Prüfung (`--audit`) bleibt vom vorherigen Stand: 326 geprüfte Versionen, 0 Treffer; der Selbstheilungs-Lauf klassifiziert den Baum als `SICHER` (Exit 0, 0 Treffer, keine geheilten GHSAs). Es entsteht kein advisory-getriebener Folgebefund.

## 7. Laborwerte

Ein Labordurchlauf mit 13.7.0 wurde in diesem Schritt **nicht** gefahren: Chromium ist im Arbeitsumfeld nicht installiert (`npm run browser:setup` nicht ausgeführt) und ein Hugo-Build (`public/`) fehlt, also gäbe es keine Seite zu messen. Ein Vergleichswert ohne saubere Grundlage wäre ein Befund, kein Nachweis.

Der Referenzpunkt bleibt die 13.6.0-Baseline aus `docs/BEFUND-ABNAHME-2026-11-22.md` (mobil: LCP ≈ 1,04 s, TBT 56–86 ms, alle Lighthouse-Kategorien 1,0). Für eine Einordnung: 13.7.0 verändert die Simulator-Infrastruktur (Trace-Engine-Version, LCP-Simulation). Laborscores können sich dadurch **ohne Seitenänderung** verschieben – ein solcher Shift ist kein Regressionsevent und darf nicht als solcher gelesen werden. Ein Lauf mit identischen Bedingungen (3 Läufe, Median, Mobilprofil) bleibt der saubere Weg, die Zahl zu bestätigen.

## 8. Bewusst nicht getan

- **13.8.0 nicht adoptiert.** Lighthouse-CI 0.17.0 (09.12.2026) bringt 13.8.0 mit; die Anfrage nennt 13.7.0. Ein Bump auf 13.8.0 ist ein eigener Vorgang mit eigenem Bericht.
- **Kein lokales `lighthouse-ci`.** `lighthouserc.cjs` ist nur über die CI-Toolchain ausführbar; lokal wurde er statisch geprüft (Syntax, Audit-IDs), nicht ausgeführt.
- **Messprotokolle nicht angefasst.** `data/design/messungen/v-hero-*.json` behalten `13.5.0` als Herkunftsnachweis ihrer Zahlen. Eine rückwirkende Umstzung wäre ein gefälschtes Protokoll.
- **Fixture-Versionen nicht angefasst.** `13.5.0` in `scripts/manifest_guard.py` und dessen Tests sind Testdaten, keine Pins.
- **Kein Rewrite des ARD-Spiegels** (Abschnitt 5.3).

## 9. Offene Restpunkte

1. Der Audit-ID-Guard läuft im Wochenlauf nach `npm ci`, nicht pro Pull Request: Der schnelle Gate-Job installiert bewusst keine Abhängigkeiten (`design-varianten.yml`), und ein zweites `npm ci` nur für eine ID-Prüfung wäre teurer als die Risiko-Abwägung. Wer den Schutz pro PR will, hängt den Test in einen Job mit `npm ci` ein – die Datei ist dafür gebaut.
2. `lighthouse/assertions.json` trägt weiterhin den Key `dom-size` (vom Regelwerk vorgegeben) und übersetzt ihn beim Lesen in `dom-size-insight`. Das ist Absicht (eine Zahl, eine Stelle), wird aber gern als „falsche ID“ missverstanden – der Guard prüft die Auflösung ausdrücklich mit.
3. Die `seo-agentic`-Referenzen außerhalb der drei berührten Dateien nennen weiterhin „13.5.0“ an Stellen, die eine historische Verifikation dokumentieren (z. B. „verified 2026-09-23“). Das bleibt korrekt; nur Aussagen über „npm latest“ wurden angepasst.

## 10. Quellen

- PR #1545 (`lighthouse 13.6.0 → 13.7.0`), PR #1546 (`jsdom 31.0.0 → 31.0.1`), PR #1567 (Reparatur, Commit `20ea9184`).
- Lighthouse-Release 13.7.0 (02.12.2026) und Changelog-Mirror; Entfernungsnachweis für `uses-http2` im Lighthouse-13-Artikel (Developer Chrome) sowie in der 13.0.0-Commit-Liste.
- Installiertes Paket `node_modules/lighthouse@13.7.0` als Quelle der Audit-IDs und der `llms-txt`-/ARD-Logik (nicht der Changelog-Datei – das npm-Paket liefert nur `changelog-pre10.md`).
