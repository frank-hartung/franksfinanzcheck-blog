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

## Kommandozeile

```bash
npm run seo:spider:crawl -- --url https://franksfinanzcheck.de/ \
  --max-pages 500 --depth 10 --delay 0.5 --time-limit 900 \
  --json /tmp/seo-spider.json --csv /tmp/seo-spider-pages.csv \
  --links-csv /tmp/seo-spider-links.csv
```

Für den Verlauf einen früheren JSON-Bericht angeben: `--compare /pfad/zum/vorherigen.json --diff-json /tmp/seo-spider-diff.json`. Die interaktive Oberfläche kann ebenfalls einen früheren JSON-Export lokal im Browser vergleichen.

Weitere Optionen: `--sitemap URL`, `--seed-file datei.txt`, `--follow-nofollow`, `--check-external`, `--fail-on-errors`. URL-Listen sind zeilengetrennt; `#` am Zeilenanfang kommentiert eine Zeile. Externe Linkprüfung kann durch `--check-external` bewusst eingeschaltet werden.

## Automatischer Blog-Lauf

`.github/workflows/seo-spider-weekly.yml` prüft sonntags bis zu 500 Live-URLs, mit 0,5 Sekunden Mindestpause, 10 Sekunden Netzwerk-Timeout und 15 Minuten Gesamtbudget. Es erstellt JSON-, Seiten- und Linkgraph-CSV-Berichte als zeitlich befristetes GitHub-Actions-Artefakt (14 Tage), statt Ergebnisse in Blog-Inhalte oder Commits zu schreiben. HTTP-/Verbindungsfehler lassen den Workflow fehlschlagen; der Bericht wird dennoch, wenn vorhanden, hochgeladen. `workflow_dispatch` erlaubt manuelle Läufe.

## Live-Befund: Cloudflare-E-Mail-Schutz (Issue #1399)

Der Crawl vom 29.11.2026 (Run `46285961758`) meldete einen HTTP-404 für
`/cdn-cgi/l/email-protection`. Die vom Betreiber bereitgestellte Link-CSV
enthält 125 Verweise auf diesen Pfad von 108 Ursprungsseiten: 104 mit dem
Linktext „Per E-Mail empfehlen“, 21 mit `[email protected]`. Die HTML-Quelle
enthält stattdessen `mailto:`-Links; der Cloudflare-E-Mail-Schutz schreibt sie
bei der Auslieferung um. Vier der gemeldeten Verweise hatten keinen Fragmentwert.
Der Spider führt den nach Angaben von Cloudflare eingespritzten Decoder nicht
aus. Ein HTTP-404 des Schutzpfads ist deshalb kein Beweis, dass alle Links im
Browser kaputt sind; umgekehrt beweist ein JavaScript-Crawl nicht, dass der
Kontakt ohne JavaScript funktioniert.

**Betreiberentscheidung:** Der E-Mail-Schutz bleibt eingeschaltet. Daher ist
im Arbeitsstand nur der **adresslose** Empfehlungslink in
`layouts/_partials/ff_teilen.html` mit Cloudflares dokumentierten
`email_off`-Kommentaren ausgenommen. Kontaktadressen stehen außerhalb dieser
Marker und sollen weiterhin verschleiert werden. `hugo.toml` erhält dafür im
minifizierten Build HTML-Kommentare; der Regressionstest prüft die exakten
Marker, ihre Grenzen und die Kontaktadresse außerhalb der Ausnahme. Dadurch
bleiben auch andere HTML-Kommentare im Build erhalten und müssen bei künftigen
Änderungen für Veröffentlichung geeignet sein. Das ist kein Nachweis über die
tatsächliche Edge-Verarbeitung oder über funktionierende Kontaktlinks.
[Cloudflare-Dokumentation](https://developers.cloudflare.com/waf/tools/scrape-shield/email-address-obfuscation/).

Nach Integration und Deploy: die tatsächlich ausgelieferten HTML-Seiten mit und
ohne JavaScript testen (Startseite, Artikel, Impressum, Datenschutz und Über),
inklusive Empfehlen-Link und vollständiger Betreff-/Textfelder; prüfen, dass
Kontaktadressen weiterhin verschleiert sind. Erst dann den Live-Crawl auf `main`
erneut ausführen. Die geschützten Kontaktlinks können den 404 weiterhin auslösen
und brauchen gesonderte Prüfung – sie dürfen nicht blind ignoriert werden.
`#1399` erst bei einem vollständigen erfolgreichen Lauf schließen.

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
