# WF-6BCB · #1399 — Wöchentlicher Live-SEO-Crawl: Dauerheilung

**Stand:** 21.12.2026 · **Zweig:** `arena/491db9e6-franksfinanzcheck-blog` · **PR:** #1662
**Vorgang:** WF-6BCB (Issue #1399, offen seit 29.11.2026, 17:50) · **Bereich:** Technik
**Workflow:** `Wöchentlicher Live-SEO-Crawl` (`.github/workflows/seo-spider-weekly.yml`)

---

## 1. Befund

Fünf Wochenläufe in Folge rot — 29.11., 22.11. (erstmals), 06.12., 13.12., 20.12.2026.
Der rote Schritt war jedes Mal derselbe: **„Öffentliche Blog-Site crawlen“, Exit 1**.

Die Alert-Meldung (Issue #1399) riet in allen fünf Fällen zu drei Ursachen:

> API-Key abgelaufen (GROQ/GEMINI) → GitHub-Ausfall → Workflow neu starten

**Keine davon ist möglich.** Der Lauf benutzt keinen Schlüssel, kein Modell, keine
Registry und kein Fremd-API. Er ruft mit der Python-Standardbibliothek die eigene
öffentliche Website auf. Ein Neustart hätte höchstens dieselben Bytes noch einmal
gelesen. Genau deshalb blieb der Vorgang fünf Wochen offen.

## 2. Beweis (Diagnose-Lauf vom 21.12.2026, Run 50888002268)

Der Run-Log war aus der Sandbox nicht abrufbar (Log- und Artefakt-Endpunkte liegen
auf `*.actions.githubusercontent.com` / Blob-Storage, nicht auf `github.com`). Die
Diagnose lief deshalb auf einem Actions-Runner und meldete das Ergebnis als
Issue-Kommentar zurück — identische Parameter, identische Umgebung.

```
SEO Spider: 154 URLs geprüft · 34 URLs mit Befunden · 1 HTTP-/Verbindungsfehler
robots.txt: gelesen · Sitemaps: 1 · Sitemap-URLs nicht gecrawlt: 0
404  https://franksfinanzcheck.de/cdn-cgi/l/email-protection  — HTTP error
exit_code=1 · dauer=99.2s · status=[[200,153],[404,1]] · fehlerzeilen=1
```

Zusatzprobe mit `curl` (derselbe Runner, derselbe User-Agent): die Startseite
antwortete **403 mit `cf-mitigated: challenge`** („Just a moment …“), `robots.txt`
**200**. Der Python-Spider bekam auf dieselbe URL **200**. Die Cloudflare-Bewertung
hängt am Client-Fingerprint, nicht an der Site — ein zweites, späteres Risiko, das
getrennt behandelt werden muss (Abschnitt 4.2).

## 3. Ursache

**Cloudflare „Email Address Obfuscation“** schreibt im ausgelieferten HTML jedes
`mailto:` um auf:

```html
<a href="/cdn-cgi/l/email-protection#3a48…">[email&#160;protected]</a>
```

Diese Route gehört zum CDN, nicht zur Website. Ein direkter GET antwortet mit 404,
weil die Adresse erst im Browser durch den von Cloudflare eingespritzten Decoder
entstanden wäre. Der Spider behandelte sie als ganz normale interne Seite:

1. Die Route wurde gecrawlt → **1 HTTP-Fehler im Lauf** → `--fail-on-errors` → Exit 1.
2. Jede Seite mit Kontaktadresse bekam zusätzlich **„Broken internal link“** —
   Impressum, Über, Datenschutz, Presse, Studien, Methodik, Transparenz,
   Änderungsprotokoll, Newsletter (abmelden/präferenzen) …

Seit dem 29.11.2026 war damit jeder Wochenlauf rot, obwohl die Website in Ordnung war.

## 4. Was geheilt wurde (und was ausdrücklich nicht)

### 4.1 Der Spider trennt CDN-Route von Website-Seite — `tools/seo-spider/crawler.py`

* `INFRASTRUCTURE_PATH_PREFIXES = ("/cdn-cgi/",)` und `infrastructure_path()`:
  diese Adressen werden **nicht** gecrawlt und **nicht** als defekter Link gewertet.
* Die Fundstelle bleibt sichtbar: Kante im Linkgraph (`status: INFRASTRUCTURE`,
  `reason`), Zähler pro Seite (`infrastructure_links`), Endpunktliste
  (`infrastructure_urls`) und — der eigentliche Mehrwert — `cloudflare_email()`
  **entschlüsselt** die Adresse aus dem Fragment (dokumentierter Algorithmus:
  erstles Byte = Schlüssel, Rest XOR). Der Bericht führt `emails_obfuscated`.
* Eine Verschleierung **ohne** lesbare Adresse bleibt ein Befund
  (`Email obfuscated without decodable address`). Wegsehen ist nicht das Heilmittel.
* Neu: `--exclude` / `--exclude-file` (Regex), `--retries 0|1|2`.

### 4.2 Bot-Schutz ist eine Störung des Messwegs, kein SEO-Befund

* `bot_challenge_reason()` erkennt `cf-mitigated: challenge`, „Just a moment …“,
  `__cf_chl_opt`, WAF-Block. Befund heißt jetzt „Bot-Challenge (Cloudflare)“ statt
  pauschal „HTTP error“; Bericht trägt `bot_challenges`.
* `blocked` = der Lauf hat **keine einzige** Antwort unter HTTP 400 erhalten
  (Bot-Schutz, robots.txt ließ nichts zu, Start-URL unerreichbar, kein Ergebnis).
  Ein blockierter Lauf wird **Exit 3** und darf nie grün aussehen — sonst schließt
  er seinen eigenen Alarm, ohne gemessen zu haben.
* `fetch()` wiederholt flüchtige Störungen einmal (429/5xx, Verbindungsabbruch,
  Staffelung 1,5 s/4 s). Eine Bot-Prüfung wird bewusst **nicht** erneut abgeholt.

### 4.3 Der Lauf erklärt seine eigene Ursache — `scripts/seo_spider.py`, Workflow

* `--github-summary` schreibt die Job-Zusammenfassung: **fehlerhafte URLs mit den
  Seiten, die auf sie verlinken**, Befunde nach Art, CDN-Routen, Bot-Prüfungen,
  Wochenvergleich.
* Dasselbe geht als `::error::`-Annotation ins Protokoll — und damit in den Alarm.
* Wochenvergleich: der Lauf lädt den Vorbericht (best effort, `actions: read`) und
  hängt `--compare`/`--diff-json` an. Neu ≠ bekannt ist damit entscheidbar.
* Exit 3 wird einmalig nach 90 s wiederholt (Runner-Standort kann die Bewertung
  ändern); Exit 1, 2 und 4 werden **nicht** wiederholt — gleiches Werkzeug,
  gleiches Ergebnis. Artefakt-Retention 14 → 21 Tage (Wochenrhythmus + Puffer).

### 4.4 Der zentrale Alarm rät nicht mehr — `alert-on-failure.yml`

Nach dem Vorbild von WF-0032 / #1152 liest der Alarm jetzt **die Annotation des
exakt fehlgeschlagenen Jobs** und ordnet sie über `scripts/alert_seo_crawl_diagnose.cjs`
einer geschlossenen Klassenliste zu. Vier Runbooks statt eines Rattrilog:

| Klasse | Wann | Rat (Kurzfassung) |
|---|---|---|
| `live-crawl-befund` | Annotation nennt eine URL mit Status ≥ 400 | URL und verlinkende Stelle im Artefakt `seo-spider-report` beheben |
| `live-crawl-blockiert` | Bot-Prüfung oder „kein Messergebnis“ | CDN: User-Agent `FF-SEO-Spider/2.0` gezielt freigeben — Website ist nicht beurteilt |
| `live-crawl-werkzeug` | `Spider-Werkzeugfehler (<Klasse>)` | Crawler reparieren (`--selftest`, unittests), Gate **nicht** lockern |
| `live-crawl-unbelegt` | Annotation nicht lesbar | **keine** Ursache behaupten; Zusammenfassung + Exit-Code lesen |

Ein Rat, der nie zutreffen kann, ist keine Diagnose — das war bereits die Lehre
aus #761, #780, #925, #1244 und #1152.

### 4.5 Ausdrücklich nicht getan

* **Keine Kontaktadresse gelöscht**, kein `mailto:` entfernt, der E-Mail-Schutz
  bleibt an (Betreiberentscheidung vom 29.11.2026, README).
* **Kein `continue-on-error`**, kein entferntes `--fail-on-errors`, keine
  weichere Schwelle. Der Lauf prüft exakt so scharf wie vorher — er ist nur
  ehrlich darin, *was* er prüft.
* **Keine pauschale Cloudflare-Ausnahme** für GitHub-Actions-Netzbereiche: das
  öffnete die Site genau für die Automatisierung, die der Schutz abhalten soll.
* Die bereits vorhandene `email_off`-Ausnahme für den adresslosen Empfehlungslink
  (`layouts/_partials/ff_teilen.html`) bleibt unverändert und wird weiter durch
  `scripts/tests/test_email_share_cloudflare.py` belegt.

## 5. Nachweis

| Prüfung | Ergebnis |
|---|---|
| `python3 -m unittest discover -s tools/seo-spider -p 'test_*.py'` | **28 Tests, OK** (10 neue) |
| `python3 scripts/seo_spider.py --selftest` | OK (Bilanz, Fehlerherkunft, Exit-Entscheidung, Zusammenfassung) |
| `node --test scripts/tests/alert_seo_crawl_diagnose.test.cjs` | **7 Tests, pass** |
| `python3 -m unittest scripts.tests.test_alert_scoping` | **36 Tests, OK** (inkl. `alert_scoping_sim.mjs`, 4 neue #1399-Szenarien) |
| `python3 -m unittest scripts.tests.test_seo_spider_alarmvertrag` | **12 Tests, OK** (Melder ↔ Klassifizierer, echte Ausgabe) |
| `python3 scripts/skript_syntax_wache.py` | grün (804 Dateien) |
| `python3 scripts/wachen_vertrag.py` | 436 Skripte, 0 Funde |
| `python3 scripts/skills_vertrag.py` | 91 Skills, 0 Befunde |
| Live-Läufe auf dem Zweig (`workflow_dispatch`) | Runs `50891438043` und `50892011295` **grün** – 0 HTTP-Fehler, 21 CDN-Verweise belegt, Wochenvergleich gegen `50635393730` geladen |

Die Verträge sind nicht nur Wortlaut-Assertions: `test_seo_spider_alarmvertrag.py`
erzeugt die Annotationen **aus der echten Ausgabe** des Spiders und schiebt sie
durch den **echten** Parser. Driftet einer der beiden Texte, fällt der Test.

## 6. Offene Punkte und Übergabe

1. **Merge dieses Zweigs → `main`.** Der Wochenplan läuft auf `main`; erst nach dem
   Merge kann der nächste Sonntagstermin grün werden. `#1399` schließt sich beim
   ersten grünen Lauf auf `main` selbst (Marker `WF-6BCB`, Job `crawl` = success).
2. **Cloudflare-Härtung (optional, Betreiberentscheidung):** Der Diagnose-Lauf
   zeigte eine 403-Bot-Prüfung für `curl`, nicht für den Spider. Fällt ein künftiger
   Lauf mit `live-crawl-blockiert` aus, hilft genau eine FREIGABE: Security → Bots
   bzw. WAF, User-Agent `FF-SEO-Spider/2.0` (kein IP-Bereich, kein globaler Schalter).
3. **Crawl-Bestand:** 154 von deutlich mehr internen Links erkannten URLs — der
   Lauf endet bei `max-pages 500` nicht am Limit, wohl aber an der Klicktiefe und
   an Paginierungsarchiven. Wer den vollen Bestand sehen will: `--max-pages 2500`
   im manuellen Lauf (`workflow_dispatch`), nicht im Wochenplan.
4. **Bekannte, bewusst offene Befunde** (kein Lauf-Rot, weil keine HTTP-Fehler):
   „Long title“ auf den Paginierungsseiten `/page/N/`, „Wide meta description“
   auf `/suche/` und `/newsletter/präferenzen/`, „Noindex/Nofollow“ auf
   Funktionsseiten. Diese gehören in die Redaktion, nicht in den Crawl-Alarm.
5. **Temporäre Diagnose-Hilfsmittel sind entfernt** (`diagnose-seo-spider-tmp.yml`,
   `scripts/_wf6bcb_*_tmp.py`); der Dauerweg ist jetzt der Wochenlauf selbst.
6. **Verdrahtung der Tests:** `npm run test:seo:spider` prüft jetzt zusätzlich den
   Parser-Selbsttest (`node --test scripts/tests/alert_seo_crawl_diagnose.test.cjs`)
   und `python3 scripts/seo_spider.py --selftest`; `npm run test:sicherheit` und die
   Pfadfilter der Sicherheits-Wache enthalten `test_seo_spider_alarmvertrag.py`,
   `scripts/alert_seo_crawl_diagnose.cjs`, `scripts/seo_spider.py` und den Wochenlauf.
