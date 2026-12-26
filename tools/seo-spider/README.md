# FF SEO Spider

Eigenständiger, kostenlos nutzbarer Technical-SEO-Crawler als Ergänzung zu Hugos Build-Checks und dem vorhandenen SEO-Cockpit. Die Anwendung verwendet die Python-Standardbibliothek und die repository-eigene Snippet-Messung (`scripts/serp_limits.py`). Kein Screaming-Frog-Produkt, keine Lizenzumgehung und kein Anspruch auf vollständige Feature-Gleichheit mit einer kommerziellen SEO-Suite.

## Lokal starten

Im Repository-Root:

```bash
npm run seo:spider
```

Danach `http://127.0.0.1:8765` öffnen. Beenden mit `Strg+C`. Der Server bindet fest an `127.0.0.1`, prüft Cross-Origin-POSTs und persistiert keine Crawl-Daten.

## Crawl-Funktionen

- Same-host Spider und URL-Listenmodus, konfigurierbare Seitenobergrenze, Klicktiefe, Anfragepause, optionale `nofollow`-Verfolgung.
- `robots.txt` inklusive `Crawl-delay`; Sitemap- und Sitemap-Index-Dateien (bis zu 12) werden erkannt und mit gecrawlten URLs abgeglichen. Als Seiten zählen nur direkte `url/loc`-Einträge; `image:loc` und andere Erweiterungen sind keine Seiten-Waisen.
- Statuscodes, Weiterleitungen, Content-Type/-Größe, Antwortzeit, ETag, Last-Modified, Cache-Control, Server-Header und Noindex/X-Robots-Tag.
- Title, Description mit repository-eigener Zeichen-/Pixelmessung, Canonical-Konsistenz, H1/H2 und Heading-Sprünge, Sprache/Viewport, Open Graph, Twitter Cards, hreflang-Vorkommen, JSON-LD-Parsefehler und Schema-Typen.
- Wortanzahl, exakte Inhalts-Duplikate, doppelte Titel/Descriptions/Canonicals, Bilder und fehlende Alt-Texte.
- Interner und externer Linkgraph mit Ankertext/rel, Inlinks, Outlinks, Tiefe, leere Linktexte, bekannte defekte interne Ziele, Fragmentziele, Sitemap-Waisen und nicht gelistete indexierbare URLs.
- Such-/Issue-Filter, sortierbare Spalten, Seitenpaginierung, kompletter JSON-/Seiten-CSV-/Linkgraph-CSV-Export sowie Vorher/Nachher-Vergleich von Crawl-JSON-Berichten im Browser oder CLI. CSV-Zellen werden gegen Tabellenkalkulations-Formelinjektion geschützt.
- Optionale externe Linkprüfung per HEAD: höchstens 100 eindeutige Ziele, mindestens eine Sekunde zwischen Abfragen. Standardmäßig deaktiviert, da dabei Drittserver kontaktiert werden.
- **CDN-Routen sind keine Seiten:** Pfade unter `/cdn-cgi/` (Cloudflare E-Mail-Schutz, Beacon, Speculation Rules) werden nicht als Inhalt gecrawlt, bleiben aber als Kante im Linkgraph stehen – mit Grund, Zähler pro Seite und entschlüsselter Adresse im Bericht (`emails_obfuscated`). Eine Codierung ohne lesbare Adresse bleibt ein Befund (`Email obfuscated without decodable address`).
- **Bot-Schutz ist kein SEO-Befund:** Antworten mit `cf-mitigated: challenge` oder Cloudflare-Hinweisseite tragen den Befund „Bot-Challenge (Cloudflare)“ und zählen als `bot_challenges`. Bekam der Lauf keine einzige Antwort unter HTTP 400, gilt er als `blocked` – er hat nichts gemessen und darf nicht grün aussehen.
- **Flüchtige Störungen heilen selbst:** 429/5xx und Verbindungsabbrüche werden einmalig mit Staffelung (1,5 s, 4 s) wiederholt; `--retries 0` schaltet es ab. Eine Bot-Prüfung wird bewusst nicht erneut abgeholt.
- `--exclude` / `--exclude-file` (Regex, mehrfache Angabe) hält beliebige URLs aus dem Crawl aus; die Kante behält die Regel im Bericht (`status: EXCLUDED`, `reason`).

## Kommandozeile

```bash
npm run seo:spider:crawl -- --url https://franksfinanzcheck.de/ \
  --max-pages 500 --depth 10 --delay 0.5 --time-limit 900 \
  --json /tmp/seo-spider.json --csv /tmp/seo-spider-pages.csv \
  --links-csv /tmp/seo-spider-links.csv
```

Für den Verlauf einen früheren JSON-Bericht angeben: `--compare /pfad/zum/vorherigen.json --diff-json /tmp/seo-spider-diff.json`. Die interaktive Oberfläche kann ebenfalls einen früheren JSON-Export lokal im Browser vergleichen.

Weitere Optionen: `--sitemap URL`, `--seed-file datei.txt`, `--follow-nofollow`, `--check-external`, `--fail-on-errors`, `--retries 0|1|2`, `--exclude REGEX`, `--exclude-file datei.txt`, `--github-summary datei.md` (Actions-Job-Zusammenfassung plus `::error::`-Annotationen), `--selftest`.

Ausgang: **0** sauber · **1** Befund an der Website (HTTP-/Verbindungsfehler, Zeitlimit) · **2** Bedienerfehler · **3** Messweg blockiert (nichts gemessen) · **4** Werkzeugfehler des Spiders. Die Trennung ist der Vertrag des Wochenlaufs: Rot mit falscher Ursache kostet Wochen, Rot mit richtiger eine Stunde. URL-Listen sind zeilengetrennt; `#` am Zeilenanfang kommentiert eine Zeile. Externe Linkprüfung kann durch `--check-external` bewusst eingeschaltet werden.

## Automatischer Blog-Lauf

`.github/workflows/seo-spider-weekly.yml` prüft sonntags bis zu 500 Live-URLs (0,5 s Mindestpause, 10 s Netzwerk-Timeout, 15 min Gesamtbudget, ein Wiederholversuch pro flüchtiger Störung). Berichte als befristetes Artefakt `seo-spider-report` (21 Tage): JSON, Seiten-CSV, Linkgraph-CSV, Differenz-JSON, Markdown-Zusammenfassung und Log. Ergebnisse werden nicht in Blog-Inhalte oder Commits geschrieben.

Der Lauf ist zusätzlich selbst dokumentierend – das war die zweite Hälfte der Dauerheilung von #1399:

- Der Spider schreibt seine Ursache in die Job-Zusammenfassung (`seo-spider-summary.md`): fehlerhafte URLs mit den Seiten, die auf sie verlinken, Befunde nach Art, CDN-Routen und Bot-Prüfungen.
- Jede Ursache wird als `::error::`-Annotation ausgegeben. Der zentrale Alarm (`alert-on-failure.yml`) liest genau diese Annotation und wählt daraus eine von vier Runbook-Klassen: `live-crawl-befund`, `live-crawl-blockiert`, `live-crawl-werkzeug`, `live-crawl-unbelegt`. Kein Beleg, keine Behauptung.
- Vor dem Crawl wird der Bericht der Vorwoche geladen (best effort) und als `--compare` eingehängt. Ein neuer Defekt ist damit von einem bekannten zu unterscheiden.
- Exit 3 (blockiert) startet den Crawl einmal neu, weil die Entscheidung vom Runner-Standort abhängen kann. Exit 1, 2 und 4 werden nicht wiederholt – dasselbe Werkzeug liefert dasselbe Ergebnis.
- `workflow_dispatch` erlaubt manuelle Läufe mit eigener Seitengrenze.

## Dauerheilung: Cloudflare-E-Mail-Schutz und rote Wochenläufe (Issue #1399)

**Der Vorgang.** Vom 29.11.2026 bis 20.12.2026 war der wöchentliche Live-Crawl
fünfmal in Folge rot. Die Alert-Meldung riet jedes Mal zu GROQ/GEMINI-Schlüsseln,
GitHub-Ausfall und Neustart – drei Ursachen, die dieser Workflow nicht haben kann
(kein Schlüssel, kein Modell, nur die eigene Website). Die Antwort stand im Log:

```
SEO Spider: 154 URLs geprüft · 34 URLs mit Befunden · 1 HTTP-/Verbindungsfehler
404  https://franksfinanzcheck.de/cdn-cgi/l/email-protection  — HTTP error
```

**Die Ursache.** Cloudfares „Email Address Obfuscation“ schreibt im ausgelieferten
HTML jedes `mailto:` auf `href="/cdn-cgi/l/email-protection#<hex>"` um und legt
die Adresse als `data-cfemail` ab. Die Route gehört zum CDN, nicht zur Website:
ein direkter GET antwortet mit 404, weil die Adresse erst im Browser durch den
von Cloudflare eingespritzten Decoder aufgelöst wird. Der Spider behandelte sie
als interne Seite – Folge: ein HTTP-Fehler im Lauf und zusätzlich „Broken
internal link“ auf jeder Seite mit Kontaktadresse (Impressum, Über, Datenschutz,
Presse, Studien, Newsletter …).

**Warum nicht der Link entfernt wurde.** Betreiberentscheidung: Der E-Mail-Schutz
bleibt an. Kontaktadressen sollen weiterhin verschleiert werden, und der Spider
führt den eingespritzten Decoder nicht aus – sein 404 beweist weder, dass der
Link im Browser kaputt ist, noch dass ein JavaScript-Crawl ihn heilt. Bereits
vorher war nur der *adresslose* Empfehlungslink in `layouts/_partials/ff_teilen.html`
per `<!--email_off-->`-Markern ausgenommen worden (`hugo.toml`:
`[minify.tdewolff.html] keepComments = true`; Regressionsnachweis:
`python3 -m unittest scripts.tests.test_email_share_cloudflare`).

**Die Heilung (21.12.2026, diese Datei).** Sie trennt drei Dinge, die vorher
ein Rot waren:

1. **CDN-Route ≠ Seite.** `INFRASTRUCTURE_PATH_PREFIXES` (`/cdn-cgi/`) wird nicht
   gecrawlt. Die Kante bleibt sichtbar: `status: INFRASTRUCTURE`, `reason`,
   Zähler pro Seite (`infrastructure_links`), Endpunktlliste
   (`infrastructure_urls`) und Bericht `emails_obfuscated` – die Adresse wird aus
   dem Fragment entschlüsselt (`cloudflare_email()`), der Algorithmus ist von
   Cloudflare dokumentiert. Eine Verschleierung **ohne** lesbare Adresse bleibt
   ein Befund. Ignorieren wäre blind; das ist es nicht.
2. **Bot-Schutz ≠ Inhalt.** `bot_challenge_reason()` erkennt `cf-mitigated:
   challenge`, „Just a moment …“ und WAF-Block. Solche Antworten tragen „Bot-Challenge
   (Cloudflare)“ und zählen als `bot_challenges`. Ohne eine einzige Antwort unter
   HTTP 400 heißt der Lauf `blocked` (Exit 3) – er hat nichts gemessen, also ist
   er weder grün noch ein Website-Befund. (Im Diagnose-Lauf vom 21.12. antwortete
   `curl` mit 403-Challenge, der Spider selbst mit 200 – die Bewertung hängt am
   Client-Fingerprint, deshalb wird blockiert ≠ defekt gemeldet.)
3. **Der Lauf erklärt sich selbst.** `--github-summary` schreibt Ursache und
   Fundstellen in die Job-Zusammenfassung und `::error::`-Annotationen; der
   zentrale Alarm übersetzt sie in vier Runbooks statt in einen Rattrilog
   (`scripts/alert_seo_crawl_diagnose.cjs`, Tests:
   `python3 -m unittest scripts.tests.test_alert_scoping
   scripts.tests.test_seo_spider_alarmvertrag`).

**Nachweis vor dem Schließen von #1399.** Ein grüner Lauf auf `main`, der Seiten
gemessen hat. Die Belege: `python3 -m unittest discover -s tools/seo-spider -p
'test_*.py'` (CDN-Route, Ausschluss, Bot-Prüfung, Blockade, Wiederholung) und
`python3 scripts/seo_spider.py --selftest`.

## Kosten, Grenzen und Betrieb

- Keine bezahlte Crawl-API, kein Konto und keine externe SEO-Datenbank. Lokaler Betrieb benötigt nur den eigenen Rechner; der geplante Lauf verwendet die verfügbaren GitHub-Actions-Minuten und Artefaktquoten des Repositories. Das ist nicht pauschal ein unbegrenzter/garantiert kostenfreier Hostingdienst.
- Nur öffentliche HTTP-/HTTPS-Ziele. Private/lokale Adressen und domainfremde Weiterleitungen werden blockiert. Exakte Host-Grenze; keine Subdomain-Crawls.
- Antwort-Body-Limit 2 MB; 5.000 URL-Obergrenze; 900 Sekunden Standardzeitbudget.
- Kein JavaScript-Rendering/Headless Browser, Lighthouse, Core Web Vitals, Google Search Console, Backlink-Index, Keyword-/Suchvolumendaten oder SERP-Abfragen. Externe Links werden nicht standardmäßig geprüft.
- JSON-LD wird auf gültiges JSON geprüft, aber nicht vollständig fachlich gegen Schema.org-/Google-Richtlinien validiert. Wortzahl und Metadaten sind heuristische technische Hinweise, keine Rankingsignale.
- Der Crawler ändert keine Website-Dateien und ersetzt keine fachliche Priorisierung. `Noindex` und `Nofollow` sind Hinweise, nicht automatisch Fehler; z. B. können Suche und Paginierung bewusst ausgeschlossen sein. Duplikatmeldungen vergleichen erfolgreiche indexierbare HTML-Seiten. Ein fehlgeschlagenes, nicht-HTML- oder abgeschnittenes Ziel wird nicht zusätzlich als fehlender Fragmentanker behauptet.
- Der Crawler führt kein JavaScript aus: Ein Link, den ein CDN oder ein Skript im Browser umschreibt (etwa eine E-Mail-Schutzadresse), muss gesondert im ausgelieferten HTML und im Browser untersucht werden. HTTP-Fehler werden weiterhin gemeldet; der Schutzpfad wird nicht pauschal ignoriert. Die Link-CSV zeigt die Ursprungsseiten und Ziele.
- Alle externen Prüfungen sind opt-in und erzeugen tatsächliche Requests an Zielserver.

## Tests

```bash
npm run test:seo:spider
```
