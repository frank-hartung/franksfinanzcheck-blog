# Edge-Schutz der Zone `franksfinanzcheck.de`

**Was hier steht:** die Cloudflare-Einstellungen, die den Blog schützen, aber
nicht im Repository liegen können — Sicherheits-Header, Mengenregeln auf
lesende Routen, Bot-Schutz und der Proxy-Entscheid. Alles kopierfertig, mit
Prüfkommando danach.

**Warum überhaupt:** GitHub Pages ignoriert `static/_headers` (steht dort selbst
als Kommentar). Deshalb fehlten live HSTS, `X-Frame-Options` und `nosniff` — der
Blog war in fremde Seiten einbettbar. Das lässt sich **nur** über einen Proxy
vor der Seite ändern; die Meta-Angaben im HTML können Weder-HSTS-noch-
`frame-ancestors` leisten. Wer das prüft, prüft `scripts/blog_header_gate.py`.

**Grundlage:** Sicherheitsaudit vom 14./15.10.2026 (F-01, F-02, F-03).
**Schritt-für-Schritt mit Nachweis:** `docs/SICHERHEIT-BETRIEB-RUNBOOK.md`, Abschnitt A1–A3.

---

## 1. A1 — Sicherheits-Header (Finding F-01)

Cloudflare-Dashboard → Zone `franksfinanzcheck.de` → **Rules → Transform Rules →
Modify Response Header → Create rule**

- **Name:** `FF Sicherheits-Header`
- **Filter (Custom filter expression):**
  `(http.host eq "franksfinanzcheck.de" or http.host eq "www.franksfinanzcheck.de")`
- **Then → Set static** — folgende Kopfzeilen (jeweils „Set static"):

| Kopfzeile | Wert |
|---|---|
| `Strict-Transport-Security` | `max-age=31536000; includeSubDomains; preload` |
| `X-Content-Type-Options` | `nosniff` |
| `X-Frame-Options` | `DENY` |
| `Referrer-Policy` | `strict-origin-when-cross-origin` |
| `Permissions-Policy` | `camera=(), microphone=(), geolocation=(), payment=(), usb=()` |
| `Cross-Origin-Opener-Policy` | `same-origin` |
| `Cross-Origin-Resource-Policy` | `same-origin` |
| `Content-Security-Policy` | `default-src 'self'; script-src 'self' 'unsafe-inline' https://challenges.cloudflare.com https://static.cloudflareinsights.com; style-src 'self' 'unsafe-inline'; img-src 'self' data: https:; font-src 'self' data:; connect-src 'self' https://abos.franksfinanzcheck.de https://stats.franksfinanzcheck.de https://challenges.cloudflare.com https://cloudflareinsights.com; frame-src https://challenges.cloudflare.com; frame-ancestors 'none'; base-uri 'self'; form-action 'self' https://abos.franksfinanzcheck.de; object-src 'none'` |

**Beide Domains sind Pflicht — nicht „nice to have".** Der Filter muss
`franksfinanzcheck.de` **und** `www.franksfinanzcheck.de` enthalten. Fehlt
`www`, liefert diese eine Domain keine Sicherheits-Header: kein HSTS, kein
`nosniff`, kein Clickjacking-Schutz, keine CSP. Eine Zone, zwei
Sicherheitsniveaus — und niemand sieht es, weil der Browser bei fehlenden
Kopfzeilen nicht warnt. Die exakte Zeile (aus derselben Tabelle erzeugt, die
`--apply` schreibt):

```
(http.host eq "franksfinanzcheck.de" or http.host eq "www.franksfinanzcheck.de")
```

Kopierfertig für das Dashboard — inklusive aller acht Werte, ohne
Textdoppelung:

```bash
python3 scripts/cloudflare_edge_freigabe.py --dashboard
```

**Warum die CSP so aussieht:** `'unsafe-inline'` bei `script-src` ist noch
nötig (Inline-Skripte für Theme und Service-Worker-Registrierung). Auch damit
ist die Regel ein Fortschritt: **fremde** Skripte, Frames und Formularziele sind
ausgeschlossen. Die beiden Beacon-Domains (`static.cloudflareinsights.com` bei
`script-src`, `cloudflareinsights.com` bei `connect-src`) sind seit 21.11.2026
Pflicht: Cloudflare injiziert Web Analytics an der Edge; ohne die Freigabe
blockiert der Browser den Beacon. Genau dieser Zustand war live messbar und
hat den Layout-Audit falsch rot gemacht — siehe
[`CSP-HERMETIK-HIGHEND-2026-11-21.md`](../docs/archiv/CSP-HERMETIK-HIGHEND-2026-11-21.md).

**Dieselben acht Kopfzeilen stehen seit 27.10.2026 auch in
`static/_headers`** — für den Fall, dass der Blog auf Cloudflare Pages oder
Netlify umzieht: Beide lesen diese Datei, GitHub Pages ignoriert sie. Bis
dahin enthielt sie ausschließlich Cache-Regeln; ein Umzug hätte den Schutz
also stillschweigend zurückgelassen. Die Werte sind nicht neu getippt,
sondern aus der Tabelle oben übernommen und werden von
`npm run header:check` (offline) Zeichen für Zeichen dagegen geprüft
(Regel S1), samt Überschneidungsfreiheit der Regeln (S2: Cloudflare Pages
führt alle passenden Regeln zusammen und verbindet gleiche Kopfzeilen mit
Komma — zwei `Cache-Control`-Werte für denselben Pfad wären ein
widersprüchlicher Cache-Header. Deshalb setzt `static/_headers` kein
Catch-all `Cache-Control`). Eine zweite Wahrheit neben diesem Dokument ist
damit ausgeschlossen; das Dashboard bleibt die Wirkstelle, die Datei der
Migrationsweg.

**Ein Proxy ändert die Rechtslage** — deshalb steht der fertige
Datenschutz-Text in `docs/SICHERHEIT-BETRIEB-RUNBOOK.md`, Schritt B7. Er nennt
Cloudflare als Empfänger der Zugriffsdaten und stimmt damit überein, was
tatsächlich passiert.

**Prüfen:** `curl -sI https://franksfinanzcheck.de/ | grep -Ei 'strict-transport|x-frame|nosniff|content-security'`
→ fünf Zeilen. Dasselbe für `https://www.franksfinanzcheck.de/` — dort ist
die **erste** Antwort die Messung (meist ein 301), nicht das Ziel der
Weiterleitung. Automatisch mit Gegenproben: `npm run header:check` (ohne Netz)
und `npm run header:check:live` (beide Hosts, siehe unten).
**Ein Befehl für die ganze Regel (seit 19.10.2026, gehärtet 24.10.2026 für WF-E813 / #815):**
`npm run edge:freigabe` misst DNS-Proxy, SSL-Modus (`Full (strict)` bevorzugt,
`Full` zulässig, niemals `Flexible`) und genau diese acht Kopfzeilen samt
Aktivierungsstatus und Host-Filter gegen die Cloudflare-API;
`npm run edge:freigabe:apply` stellt sie idempotent her, ohne ein bestehendes
`Full (strict)` je herabzustufen (`scripts/cloudflare_edge_freigabe.py`,
Sollstand wird aus der Tabelle oben gelesen – eine Quelle). Der Apply schreibt
in der Reihenfolge Regel → SSL → DNS, vergleicht danach API-Ist und Soll und
aktualisiert erst dann unmittelbar nach dem Proxy-Start idempotent die
Datenschutzerklärung (Runbook B7). `npm run edge:b7` prüft diesen Textstand
jederzeit separat; ein offener B7 blockiert den finalen Live-Abschluss.

**Live-Messung mit Klassifikation:** `npm run header:check:live` (bzw. der
tägliche Job „Live-Messung“ der Sicherheits-Wache). Seit 21.11.2026 misst sie
**drei Ziele**: Startseite, Inhaltsseite und `www` (erste Antwort, ohne
Weiterleitungs-Folge). Fehlt auf `www` eine Kopfzeile, ist das ein eigener
BEFUND — nicht ein stiller Nebeneffekt der Hauptdomain. Die Wache liefert vier
Klassen statt „rot oder grün“ — `BEFUND` (gemessen und mangelhaft, Exit 1),
`STOERUNG` (nicht messbar, Exit 2, **kein** Sicherheitsbefund), `TEILWEISE`
(ein Ziel gemessen, eines nicht) und `OK`. Transiente Netzfehler heilt sie
vorher selbst (vier Versuche, 2 s/8 s/30 s Pause). Steht in der Diagnose
„Proxy nicht aktiv“ (kein `cf-ray`), kann diese Regel gar nicht wirken — dann
ist Schritt 1 im Runbook fällig, nicht diese Regel hier.

---

## 2. A2 — Mengenregeln (Finding F-03)

Cloudflare-Dashboard → **Security → WAF → Rate limiting rules → Create rule**

| Name | Ausdruck (Filter) | Grenze | Aktion |
|---|---|---|---|
| `FF Anmeldung/Tor` | `(http.host eq "abos.franksfinanzcheck.de" and http.request.method eq "POST")` | 20 / 1 min | Block für 60 s |
| `FF Token-Seiten GET` | `(http.host eq "abos.franksfinanzcheck.de" and http.request.method eq "GET")` | 120 / 1 min | Managed Challenge |
| `FF Anmelde-Seite` | `(http.host eq "franksfinanzcheck.de" and http.request.uri.path contains "/newsletter")` | 60 / 1 min | Managed Challenge |
| `FF Zähler` | `(http.host eq "stats.franksfinanzcheck.de")` | 60 / 1 min | Block für 60 s |

**Warum gerade so:** Der Worker hat seit dem Audit eigene Limits
(`RATE_LIMITER`-Binding plus Mengenklassen im Code). Die WAF ist die *frühere*
Schicht: Sie zählt an der Edge, verbraucht keine KV-Lesevorgänge und schützt
auch dann, wenn der Worker gerade kalt startet. Die Grenzen sind bewusst derart
gesetzt, dass ein Mensch nie in ihre Nähe kommt (ein Leser öffnet wenige Seiten
pro Minute). Ohne WAF-Regel bleibt der Worker-Schutz als zweite Schicht aktiv —
die Regeln sind eine Verstärkung, keine Voraussetzung.

**Prüfen:** Dashboard → Security → Events, nach Regelname filtern; oder
`npm run betrieb:check` (liest den Worker-Zustand und meldet Budget,
Bot-Schutz-Zustand und die letzten Exportaufrufe).

---

## 3. A3 — Bot-Schutz des Anmeldeformulars (Finding F-02)

1. Cloudflare-Dashboard → **Turnstile → Add widget**: Name `FF Newsletter`,
   Domains `franksfinanzcheck.de`, `www.franksfinanzcheck.de`, Widget-Modus
   **Managed**.
2. **Site Key** an **zwei** Stellen eintragen (derselbe Wert): `hugo.toml`
   `params.turnstileSiteKey = "0x4AAA…"` **und** `newsletter-worker/wrangler.toml`
   `TURNSTILE_SITEKEY = "0x4AAA…"` (Paar-Vertrag, Spiegel für den Worker).
   Damit liefert `layouts/shortcodes/newsletter_form.html` das Widget aus und
   `static/premium/ff-newsletter.js` schickt das Token mit.
3. **Secret Key** im Worker hinterlegen:
   `cd newsletter-worker && npx wrangler secret put TURNSTILE_SECRET`
4. Datenschutz-Hinweis ist bereits eingearbeitet (`content/datenschutz/index.md`,
   Abschnitt Newsletter) — der Dienst wird nur beim Absenden geladen.

**Paar-Vertrag (seit 19.10.2026, WF-E813 / #809):** Der Worker prüft
fail-closed, sobald Secret **und** Site-Key gesetzt sind. Der halbgesetzte
Zustand „nur Secret“ war der Anmelde-Ausfall vom 15.10.2026 — jede Anmeldung
scheiterte an einer Sicherheitsprüfung ohne Widget. Seitdem heißt er
**„wartet“**: Die Anmeldung läuft weiter (Honeypot, Zeitfalle,
Mengenklassen, Tagesbudget), `/healthz` meldet den Zustand, und
`scripts/worker_betrieb_wache.py` meldet ihn täglich als Warnung — nebst
Spiegel-Prüfung beider Site-Key-Stellen. „Widget ohne Secret“ bleibt ein
**Fehler** („Fassade“).

**Ohne Turnstile?** Möglich, aber dann bleibt der Schutz bei Honeypot,
Zeitfalle, Mengenklassen und dem Tagesbudget (max. 100 Anmeldungen/Tag). Der
Melder sagt diesen Zustand ausdrücklich als Warnung an — nicht als „in
Ordnung".

---

## 4. A4 — Schlüsselrollen und Freigabe-Environments (F-07/F-08)

**Schlüsselrollen (F-08, gehärtet):** `EXPORT_KEY` darf tokenfreie Listen
lesen. Ein expliziter, davon verschiedener `EXPORT_KEY_WRITE` ist Pflicht für
Token- und personenbezogene Einzel-Lookups (`/export/token`, `/export/kontakt`),
Statusänderungen (`/export/versuch`) sowie Massenexporte mit Tokens. Fehlt der
Schreibschlüssel oder ist er mit dem Leseschlüssel identisch, bleiben diese
Wege fail-closed gesperrt; es gibt keinen Rückfall. Token/E-Mail für die
Einzel-Lookups werden per POST-Body, nicht in der URL übertragen. Einrichtung
und Prüfung stehen in
[`docs/SICHERHEIT-BETRIEB-RUNBOOK.md`, A4](../docs/SICHERHEIT-BETRIEB-RUNBOOK.md#a4--schlüsselrollen-trennen-und-jobs-in-environments-einsperren-findings-f-07-f-08-p-1-p-4). Der Code-Stand im Repository ist kein Beleg für einen Live-Deploy.

**Environment `cloudflare-produktion`:** Ein in YAML benanntes Environment
wird von GitHub beim ersten Zugriff gegebenenfalls ungeschützt angelegt. Es
muss vor dem Betrieb explizit mit mindestens einem *Required Reviewer*, exakt
dem Branch `main` (keine Tags/weiteren Muster) und deaktiviertem
Administrator-Bypass (`can_admins_bypass: false`) abgesichert sein. Der
read-only-Prüfer `scripts/worker_environment_guard.py` belegt diese Policy in
einem vorgelagerten Job ohne Environment und ohne Cloudflare-Secrets; der
Secret-tragende Deploy-Job startet nur nach erfolgreicher Prüfung und ist
zusätzlich auf `main` begrenzt.

Eigener Deploy-Zugang: `CF_WORKERS_DEPLOY_TOKEN`; der Workers-AI-Zugang
`CLOUDFLARE_API_TOKEN` ist ausdrücklich kein Ersatz. Nach der Freigabe löst
`scripts/worker_ressourcen.py` die bereits produktiven KV-/D1-Bindungen über
denselben Zugang auf. Eine fehlende, unlesbare oder mehrdeutige Bindung bricht
vor dem Deploy rot ab; ein grüner Plan mit übersprungenem Deploy ist **kein**
erfolgreicher Deploy. Siehe Runbook A4 und D2 sowie
`.github/workflows/worker-deploy.yml`.

Die Betriebs-Wache prüft die Vollständigkeit dieser Vorlage **auch offline**.
Damit fällt eine verlorene Einrichtungsanleitung schon im Quellseiten-Lauf
auf, statt erst täglich als vermeintlicher Worker-Defekt (#809).

---

## 5. Optionaler Ausbauschritt (empfohlen, 1 Sitzung)

`script-src 'unsafe-inline'` durch Hashes ersetzen (Hugo berechnet sie mit
`resources.FromString` + `sha256`), danach:

```
Content-Security-Policy: … script-src 'self' 'sha256-…' https://challenges.cloudflare.com …; style-src 'self' 'unsafe-inline'; …
```

Begleitend: `npm run content:check` (findet `<script`, `on*=`, `javascript:` in
`content/**`) bleibt scharf, damit kein Inline-Skript über einen automatisch
erzeugten Beitrag zurückkommt.

---

## 6. Proxy-Entscheidung (Finding F-01)

| | **A: Cloudflare-Proxy an** (orange Wolke) | **B: Ohne Proxy bleiben** |
|---|---|---|
| Header (A1) | möglich | **nicht möglich** — GitHub Pages liefert keine |
| Datenschutz | Text anpassen (Runbook B7) | Text bleibt gültig |
| Aufwand | 10 Minuten + Textänderung | keiner |
| Restrisiko | Zugriffsdaten laufen über Cloudflare; Vertrag/DPF prüfen | Clickjacking, fehlendes HSTS, fehlendes nosniff bleiben |

Empfehlung: **A**. Der Blog ist öffentlich und hat ein Anmeldeformular — ein
fehlender Frame-Schutz ist hier die teurere Lücke. Die Wache
`scripts/blog_header_gate.py` meldet in beiden Fällen ehrlich, was live fehlt — und unterscheidet seit WF-E813 (15.10.2026) zwischen „es fehlt etwas“ (BEFUND) und „es konnte nichts gemessen werden“ (STOERUNG).

---

## 7. A1c — WAF Skip-Regel für Sitemap & Feeds (#1279/#1280)

**Ursache:** Cloudflare WAF / Bot Fight Mode beantwortet automatisierte
`GET`-Abrufe auf `/sitemap.xml` mit `HTTP 403 Forbidden`. Dadurch meldet
`Publication Delivery (öffentlicher Nachweis)` ein Auslieferungsdefizit
(`0/2`, `#1279`/`#1280`), und Suchmaschinen-Crawler riskieren denselben 403.

**Regel (kopierfertig):** Cloudflare-Dashboard → Zone `franksfinanzcheck.de` →
**Security → WAF → Custom rules → Create rule**

- **Name:** `FF Allow Sitemap and Feeds`
- **Filter (Custom filter expression):**
  ```
  (http.request.method eq "GET" and http.request.uri.path in {"/sitemap.xml" "/robots.txt" "/index.xml"})
  ```
- **Action:** `Skip` (WAF Managed Rules / Bot-Challenge ausschließlich für diese
  drei statischen, lesenden Endpunkte überspringen — globaler Bot-Schutz bleibt
  aktiv).

**Prüfen:**

```bash
curl -sI https://franksfinanzcheck.de/sitemap.xml | head -n 5
```

Erwartet: `HTTP/2 200` (kein `403`). Anschließend in GitHub:
**Actions → „Publication Delivery (öffentlicher Nachweis)“ → Run workflow (`main`)**.

---

## 8. A7 — Managed Security.txt (RFC 9116, Security-Insight vom 01.12.2026)

*(Nummer wie im Sicherheits-Runbook; A5/A6 sind dort bereits die
Automatik-Kette F-04 und die Zähler-Härtung F-10.)*

**Was hier steht:** die Cloudflare-Einstellung für `security.txt` — kopierfertig,
mit Prüfkommando danach. Sie beantwortet den Security-Insight „Konfigurieren Sie
das Security.txt Ihrer Website" (Kategorie „Clientseitiger Missbrauch") und
macht die Offenlegungs-Datei unabhängig vom Origin erreichbar.

**Warum überhaupt:** Die Datei `static/.well-known/security.txt` (RFC 9116)
liegt seit #750 im Bestand und wird seit dem Dotfile-Fix vom 25.10.2026
(LIVE-PROBEN-SECURITY-SW-SHA-2026-10-25.md) live ausgeliefert. Cloudflares
Insight meldete trotzdem weiterhin — der Insight bewirbt die **verwaltete**
security.txt der Zone (Security Center, seit 09/2024), und Scanner, die den
Alt-Pfad `/security.txt` abfragen, fanden dort bis 01.12.2026 einen 404.

**Mechanik (wichtig für die „eine Wahrheit"):** Ist der Eintrag aktiviert,
antwortet Cloudflare am Edge **vor dem Origin** auf
`/.well-known/security.txt` — die Repo-Datei wird nur noch ausgeliefert, wenn
der Eintrag fehlt oder `enabled: false` gesetzt ist (API-Doku:
„If false, security.txt requests will pass through to the origin server").
Damit gilt hier dieselbe Regel wie für `static/_headers` (Einleitung dieser
Datei): **Die Werte werden nicht zweimal gepflegt.** Quelle der Wahrheit ist
`static/.well-known/security.txt`; das Formular unten wird daraus befüllt, und
`npm run security:txt:live` vergleicht die ausgelieferte Datei semantisch mit
der Repo-Datei (Feld für Feld, Formatfreiheiten wie Datumsformat oder
Reihenfolge zählen nicht). Wer nur im Dashboard ändert, wird von der
Sicherheits-Wache (Tageslauf) als Drift gemeldet.

### Werte (kopierfertig — Stand: wie `static/.well-known/security.txt`)

| Formularfeld / API-Feld | Wert |
|---|---|
| **Contact** (×2, „Add more") / `contact` | `https://github.com/frank-hartung/franksfinanzcheck-blog/security/advisories/new` |
| | `mailto:kontakt@franksfinanzcheck.de` |
| **Expires at** / `expires` | `2027-10-01T00:00:00Z` (UTC — muss zum `Expires:` der Datei passen) |
| **Acknowledgements** / `acknowledgments` | `https://github.com/frank-hartung/franksfinanzcheck-blog/security/policy#dank-an-sicherheitsforschende` |
| **Canonical** / `canonical` | `https://franksfinanzcheck.de/.well-known/security.txt` |
| **Policy** / `policy` | `https://github.com/frank-hartung/franksfinanzcheck-blog/security/policy` |
| **Preferred languages** / `preferred_languages` | `de, en` |
| **Encryption** / `encryption` | leer — bewusst. Verschlüsselte Meldungen laufen über GitHub Private Vulnerability Reporting; ein PGP-Key ohne Pflege wäre ein toter Hinweis (RFC 9116 §2.4.3 will den Schlüssel „abrufbar", nicht nur verlinkt). |
| **Hiring** / `hiring` | leer — keine offenen Sicherheitsstellen. |

### Dashboard (Referenzweg)

Cloudflare-Dashboard → Zone `franksfinanzcheck.de` → **Security → Settings** →
Filter **Web application exploits** → **Security.txt** → **Configurations** →
Bearbeiten-Symbol → Werte aus der Tabelle → **Save**.

### API (gleiche Werte, für Automatik)

Endpunkt (Cloudflare API): `PUT /zones/{zone_id}/security-center/securitytxt` —
Feldnamen siehe Tabelle; `contact`, `acknowledgments`, `canonical`, `policy` sind
Listen, `preferred_languages` ist ein Komma-String, `expires` ein RFC-3339-Zeitpunkt.
Der Aufruf braucht eine API-Token-Permission mit Schreibrecht auf die Zone
(im Zweifel „Zone → Zone → Edit"). Achtung: **API-Schreibweise ist US-Englisch
(`acknowledgments`)**, das Dashboard-Formular schreibt „Acknowledgements".

### Prüfen (danach)

```bash
# Alle vier Pfade müssen 200 liefern und dieselben Felder tragen:
curl -sS https://franksfinanzcheck.de/.well-known/security.txt
curl -sS https://franksfinanzcheck.de/security.txt
curl -sS https://www.franksfinanzcheck.de/.well-known/security.txt
curl -sS https://www.franksfinanzcheck.de/security.txt

# Semantischer Vergleich gegen die Repo-Wahrheit (auch Drift-Falle):
npm run security:txt:live
```

Anschließend den Insight neu bewerten lassen: Cloudflare → **Security Center →
Security Insights** → On-Demand-Scan für die Zone auslösen (granulare
On-Demand-Scans gibt es seit 29.05.2026). Danach sollte der Insight
„Konfigurieren Sie das Security.txt Ihrer Website" verschwinden.

### Erneuerung (Lebenszyklus)

`Expires` ist Pflicht (RFC 9116 §2.4.5) und begrenzt die Gültigkeit. Der
Rechtskalender erinnert ab 30 Tagen vorher (`security-txt-erneuerung` in
`data/recht-fristen.yaml`), die Wache wird 60 Tage vorher rot. Erneuern heißt:
neues `Expires` in `static/.well-known/security.txt`, Spiegel kopieren
(`cp static/.well-known/security.txt static/security.txt`), `faellig_am` im
Kalender angleichen und **dasselbe Datum ins Cloudflare-Formular/API** — die
Checkliste der Frist führt alle Schritte.

### Alternative B: git als einzige Wahrheit

Wer den Managed-Eintrag nicht will, setzt `enabled: false` (API) bzw. löscht
ihn im Dashboard (**Security.txt → Configurations → Bearbeiten → Delete**) —
dann liefert wieder ausschließlich der Origin aus, `npm run security:txt:live`
prüft genau diesen Weg. Der Insight verschwindet dann erst, wenn der
On-Demand-Scan die Origin-Datei findet (sie ist live — die Neu-Bewertung ist
der einzige offene Punkt). Für die Zone `franksfinanzcheck.de` ist Variante A
empfohlen: zwei Auslieferungswege sind zwei Wahrheiten, aber die Wache hier
macht die Differenz sichtbar statt still.
