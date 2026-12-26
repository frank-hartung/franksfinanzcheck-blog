# Sicherheits-Runbook — Einrichtung und belastbare Betriebsnachweise

**Stand:** 24. Oktober 2026 (WF-E813/#815, Highend-Härtung) · **Grundlage:** `SICHERHEITSAUDIT-PREMIUM-2026-10-14.md`
(Findings F-01 bis F-10, Prüfpunkte P-1 bis P-8)

**Wozu diese Datei:** Quellseitige Schutzmaßnahmen und ihre Regressionstests
ersetzen keine Einrichtung in Cloudflare, GitHub oder auf dem eigenen Rechner.
Die Abschnitte A–C beschreiben diese Einrichtung; D beschreibt den nachweisbaren
Betrieb und den Abschluss einer Meldung. Grün im Offline-Lauf belegt nur den
Repo-Stand — niemals funktionierende Live-Header oder einen ausgeführten Deploy.

**Reihenfolge:** A1 → A2 → A3 sind die wirkungsvollsten und dauern zusammen etwa
20 Minuten. B und C sind Feinheiten, P ist Hygiene.

**Nachweisführung:** Nach jedem Schritt den Prüfbefehl ausführen und das
Ergebnis (Zeile, Screenshot) in `docs/SICHERHEITSNACHWEIS-2026-10-15.md`
eintragen. Eine Behauptung ohne Messung ist keine Behauptung.

---

## A. Ohne diese Schritte bleiben Lücken offen

### A1 · Sicherheits-Header aktivieren (Finding F-01) — 🔴 wichtigster Schritt

**Lage:** Die Seite liegt auf GitHub Pages. GitHub Pages **ignoriert
`static/_headers`**. Die Datei trägt seit 27.10.2026 trotzdem die acht
Sicherheits-Kopfzeilen aus A1 (geprüft von `npm run header:check`, Regeln
S1/S2): Sie ist der Migrationsweg für Cloudflare Pages und Netlify, und ohne
sie hätte ein Umzug den Schutz stillschweigend zurückgelassen. Live wirken
die Header aber erst über den Proxy. Deshalb fehlen
auf GitHub Pages HSTS, Clickjacking-Schutz und `nosniff`. Die Meta-CSP im HTML kann
`frame-ancestors` und HSTS nicht liefern — das geht **nur** als HTTP-Header.
Deshalb: Proxy davor, Header per Transform Rule.

**Variante mit einem Griff (seit 19.10.2026, WF-E813 / #809):** Statt drei
Dashboard-Wegen genügt ein Werkzeug, das die Schritte 1–3 kennt, misst und –
ausdrücklich auf Zuruf – herstellt:

```bash
npm run edge:freigabe          # misst DNS-Proxy, SSL-Modus (strict/full) und Regel A1
npm run edge:freigabe:apply    # Preflight → Regel → SSL → DNS → Gegenmessung → lokaler B7-Text
npm run edge:b7                # bestätigt, dass content/datenschutz/index.md auf Proxy umgestellt ist
```

`scripts/cloudflare_edge_freigabe.py` liest den Sollstand aus der Tabelle in
`cloudflare/edge-schutz.md` (eine Quelle), misst gegen die Cloudflare-API (inkl.
`enabled != false`, Host-Filter und `operation == set`) und meldet Exit 0 (im
Soll) / 1 (offen, mit genauem nächsten Schritt) / 2 (Werkzeugfehler). Ein
vorhandenes `Full (strict)` (`strict`) wird akzeptiert und bei `--apply`
**niemals** auf `Full` herabgestuft (#815). Token: `CLOUDFLARE_API_TOKEN` mit
`Zone.DNS:Edit`, `Zone.Settings:Edit`, `Zone.Transform Rules:Edit` für diese
Zone. **Der Apply führt B7 erst nach erfolgreicher API-Gegenmessung aus.**
Danach den geänderten Datenschutztext prüfen und committen.

**Schritt 1 — Proxy einschalten:** Cloudflare-Dashboard → Zone
`franksfinanzcheck.de` → **DNS** → für `franksfinanzcheck.de` und `www` die
Wolke auf **Proxied** (orange).

**Schritt 2 — SSL-Modus prüfen:** **SSL/TLS → Overview** → bevorzugt
`Full (strict)` mit gültigem GitHub-Pages-Ursprungszertifikat, mindestens `Full`.
Ein vorhandenes `Full (strict)` nicht herunterstufen. Niemals `Flexible`:
Das überträgt zwischen Cloudflare und GitHub unverschlüsselt.

**Schritt 3 — Header-Regel:** Die komplette Regel (Filter + acht Kopfzeilen)
steht kopierfertig in `cloudflare/edge-schutz.md`, Abschnitt A1. Einfach
übernehmen. Der Filter muss **beide Hosts** enthalten
(`franksfinanzcheck.de` und `www.franksfinanzcheck.de`) — sonst liefert `www`
keine Sicherheits-Header. Die Anleitung wird aus derselben A1-Tabelle erzeugt:
`python3 scripts/cloudflare_edge_freigabe.py --dashboard`.

**Schritt 4 — prüfen:**

```bash
curl -sI https://franksfinanzcheck.de/ | grep -Ei 'strict-transport|x-frame|nosniff|content-security'
curl -sI https://www.franksfinanzcheck.de/ | grep -Ei 'strict-transport|x-frame|nosniff|content-security'
npm run header:check:live          # Selbsttest + Live-Messung BEIDER Hosts, Exit 1 bei Befund
npm run edge:freigabe              # dasselbe auf Cloudflare-Ebene (DNS, SSL, Regel)
```

Erwartet: fünf Zeilen (`Strict-Transport-Security`, `X-Content-Type-Options`,
`X-Frame-Options`, `Referrer-Policy`, `Content-Security-Policy`) **auf beiden
Hosts**. Für `www` zählt die erste Antwort (meist 301); die Live-Messung folgt
der Weiterleitung bewusst nicht.

**Danach zwingend B7 (Datenschutz anpassen)** — der Proxy ist rechtlich eine
Änderung, nicht nur eine technische.

**Wache:** `.github/workflows/sicherheits-wache.yml`, Job `live`, täglich 06:05
UTC. Sie misst, **klassifiziert** und meldet – und zwar so, dass die Meldung
den nächsten Schritt nennt statt einer Ratliste (Dauerheilung WF-E813,
15.10.2026). Vier Klassen, erkennbar am Exit-Code und an der
Lauf-Zusammenfassung „F-01 · Sicherheits-Header“:

| Klasse | Exit | Bedeutung | Was du tust |
|---|---|---|---|
| **OK** | 0 | beide Ziele gemessen, alle Pflicht-Header im Soll | F-01 belegt; die Meldung schließt erst, wenn zusätzlich Worker und vollständiger Live-Nachweis grün sind (D1) |
| **TEILWEISE** | 0 (Mess-CLI) | ein Ziel gemessen und sauber, ein Ziel nicht erreichbar | kein neuer Header-Befund, aber **kein Abschlussnachweis**. Der abschließende Live-Nachweis bleibt rot; das nicht gemessene Ziel erneut messen. Die Live-Wache misst derzeit `/` und `/methodik/` auf `franksfinanzcheck.de`, nicht den `www`-Host. Dessen DNS-Proxy-Status zusätzlich mit `npm run edge:freigabe` prüfen. |
| **BEFUND** | 1 | gemessen, und es fehlt etwas | je nach Diagnose Abschnitt A1 Schritt 1 (Proxy aus) oder Schritt 3 (Regel unvollständig) – der Bericht nennt es ausdrücklich |
| **STOERUNG** | 2 | kein Ziel erreichbar | **kein** Sicherheitsbefund: Erreichbarkeit prüfen, Lauf neu starten |
| **WACHE-FEHLER** | sonst / leer | Prüfung selbst defekt, z. B. fehlender Bericht oder Exit-Code | Workflow/Skript prüfen; keine Edge-Änderung auf Verdacht |

Die Wache heilt transiente Netzfehler vorher selbst (vier Versuche mit
2 s/8 s/30 s Pause, `GET`-Nachfrage, wenn ein Proxy auf `HEAD` mit einem
Fehlerstatus antwortet). Erst was danach noch rot ist, erreicht dich. Eine
Netzstörung wird deshalb nie wieder als „fehlender Header“ gemeldet – das war
der Fehler, der WF-E813 ausgelöst hat.

**Solange A1 nicht aktiv ist, bleibt dieser Lauf rot – das ist gewollt und
kein Code-Fehler.** Genau dafür steht die Diagnose: Fehlt `cf-ray` und
`server: cloudflare` in der Antwort, liegt die Zone nicht hinter dem Proxy,
und der Bericht verweist auf Schritt 1 statt auf die Regel.

### A1b · Live-Abschluss #972 — die Reihenfolge

Die Sicherheits-Wache misst zwei unabhängige Dinge: die Header der Seite
(F-01) und das authentifizierte Betriebsbild des Workers (F-02/F-03/F-08).
Beides muss grün sein; ein grüner Offline-Lauf, ein grüner Plan oder ein
einzelnes grünes Ziel genügt nicht. Die Reihenfolge ist so gewählt, dass
jeder Schritt den nächsten belegt:

1. **Environment absichern** (A4): Required Reviewer `Frank Hartung`,
   Deployment branches and tags → `Selected` → ausschließlich `main`,
   *Allow administrators to bypass configured protection rules* → **aus**.
   Nur bei nachweislich leerem Ausgangszustand kann
   `python3 scripts/worker_environment_einrichten.py --anwenden --reviewer frank-hartung`
   Reviewer und Branch-Regel mit einer berechtigten GitHub-Verbindung setzen
   (Repository-Recht `Administration: write`). Andernfalls im Dashboard
   bearbeiten; den Bypass setzt das Werkzeug nie. `npm run worker:environment`
   muss Exit 0 melden.
2. **Zugang hinterlegen** (A4): `CF_WORKERS_DEPLOY_TOKEN` (Workers Scripts:
   Read + Deploy) und `CLOUDFLARE_ACCOUNT_ID` im Environment
   `cloudflare-produktion`. Prüfen ohne Deploy:
   Actions → „Deploy-Zugang prüfen“ → *Run workflow* (`main`).
3. **Worker deployen** (D2): Actions → „Cloudflare-Worker deployen“ →
   `newsletter-worker` von `main`. Der Secret-Job hält auf Freigabe; den
   Lauf freigeben oder abbrechen (A4, „Die Freigabe ist ein Klick“). Der
   Lauf muss `/healthz` mit `bau == ff-newsletter-2026-10-24` belegen.
4. **Edge-Regel und Datenschutz** (A1/B7): Zuerst den Datenschutztext fachlich
   und rechtlich prüfen und die Veröffentlichung passend zur Proxy-Umstellung
   planen. `npm run edge:freigabe` liest den API-Iststand: Exit 1 bedeutet
   belegte Abweichung; Exit 2 bedeutet nicht prüfbar und ist **kein** Grund für
   einen Eingriff auf Verdacht. Bei belegtem Befund und nach Betreiberfreigabe
   `npm run edge:freigabe:apply` ausführen. Der Apply braucht
   `CLOUDFLARE_API_TOKEN` mit `Zone.DNS:Edit`, `Zone.Settings:Edit`,
   `Zone.Transform Rules:Edit` für diese Zone und passt B7 nach erfolgreicher
   API-Gegenmessung lokal an. Den Text prüfen, committen und veröffentlichen;
   `npm run edge:b7` prüft nur den lokalen Checkout. Anschließend
   `npm run edge:freigabe` erneut ausführen und Exit 0 belegen. Ist der
   API-Iststand bereits im Soll, aber die öffentliche Wirkung abweichend,
   keine blinde Änderung durchführen, sondern A1 untersuchen.
5. **Live-Nachweis:** `gh workflow run sicherheits-wache.yml --ref main`.
   Nur der vollständige erfolgreiche Live-Job schließt #972. Für einen neuen
   Worker-Deploy muss das Environment zuvor vollständig abgesichert sein;
   eine spätere Drift-Warnung ist getrennt vom Live-Betriebsbild zu behandeln
   und vor dem nächsten Deploy zu beheben. Seit dem
   05.11.2026 stehen Diagnose und nächster Schritt als erste Annotationen
   des Auswerte-Schritts (F5) – ein roter Lauf ist damit ohne Log-Download
   und ohne Artefakt lesbar.

---

### A1c · F-01-Selbstheilung mit Betreiberfreigabe (WF-E813/#972)

**Status:** Der Heiler ist nach dem Merge zunächst **gesperrt**; ein fehlender
Zone-Token oder fehlendes Opt-in ist kein erfolgreicher Heilungsnachweis. Die
aktuelle Erklärung enthält noch Vor-Proxy-Aussagen (B7). Ein Commit dieses
Werkzeugs, ein grüner Offline-Test oder die API-Gegenmessung allein schließt
#972 nicht. F-02/F-03/F-08, Worker-Deploy und Produktions-Environment werden
von dieser Automatik nicht verändert.

**Vorbereitung durch den Betreiber:**

1. A1/A1b und B7 fachlich und rechtlich prüfen; insbesondere die tatsächliche
   veröffentlichte Datenschutzerklärung und den Zeitpunkt der Proxy-Umstellung
   beurteilen. B7 in `content/datenschutz/index.md` nach Prüfung aktualisieren,
   auf `main` bringen und Veröffentlichung kontrollieren. Die Automatik prüft
   die bekannten B7-Textbausteine im Checkout, **nicht** ob die live ausgelieferte
   Erklärung veröffentlicht oder rechtlich ausreichend ist. Fehlt einer der
   vorgesehenen B7-Bausteine, bleibt sie gesperrt. Der bisherige B7-Apply
   (`npm run edge:b7:apply`) schreibt nur lokal; dessen Ergebnis selbst prüfen.
2. In GitHub Actions ein eigenes Secret `CF_EDGE_HEAL_TOKEN` für ausschließlich
   diese Zone hinterlegen: `Zone.DNS:Edit`, `Zone.Settings:Edit`,
   `Zone.Transform Rules:Edit` und die zum Lesen der Zone benötigten Rechte.
   **Nicht** den Workers-AI-Token `CLOUDFLARE_API_TOKEN` oder den Worker-Deploy-
   Token wiederverwenden. Secrets nie im Bericht oder im Repository ablegen.
3. Erst nach Prüfung die Actions-Repository-Variable `CF_EDGE_AUTOHEAL` exakt
   auf `true` setzen. Zum Deaktivieren Variable entfernen oder anders setzen;
   laufende Versuche zusätzlich in Actions abbrechen. Schreibrechte für Workflow,
   `main`, Variable und Secret angemessen beschränken.
4. Separat A1b für den Worker und die Environment-Freigabe abarbeiten und die
   Sicherheits-Wache auf `main` starten. Das Ergebnis des vollständigen
   Live-Jobs ist der Abschlussnachweis; #972 nicht manuell grün deklarieren.

**Ablauf:** Nur Zeitplan/manueller Live-Job auf `main` nach erfolgreicher
Quellseiten-Prüfung; nur validierter `BEFUND` mit beiden vollständig messbaren
Originalzielen erlaubt einen Versuch. Bei `STOERUNG`, `TEILWEISE`, defektem
Nachweis, fehlender Freigabe, Token oder B7 gibt es keinen API-Schreibzugriff.
Zuerst wird der Cloudflare-API-Iststand gelesen; ist dieser bereits im Soll,
bleibt die abweichende öffentliche Wirkung ein Betreiberfall. Bei API-Befund
stellt das vorhandene A1-Werkzeug Regel → SSL → DNS her und misst API-seitig
gegen, danach misst die Header-Wache unabhängig live. `strict` wird nie auf
`full` herabgestuft. Nur ein Versuch je Lauf; die bestehende Workflow-
Concurrency serialisiert Läufe auf `main`, nicht aber parallele Dashboard- oder
externe API-Änderungen. Diese während des Versuchs vermeiden.

**Nachweis und Störung:** `f01-heilung.jsonl` protokolliert Schritte und Klassen
ohne Token oder Rohantworten im Artifact `sicherheits-live-nachweis` (90 Tage).
Fehlende Betreiberfreigabe oder ein im Repository noch offener/fehlender B7-Text
wird als **Warnung „gesperrt“** protokolliert, nicht als zweite fehlgeschlagene
Reparatur: Das ist die erwartete fail-closed-Schutzschranke. API-/Messfehler und
Fehler nach Beginn eines Schreibversuchs bleiben dagegen Fehler. Vor dem ersten
Write steht `aenderung_begonnen`; Abbruch/Fehler kann
**teilweise Änderungen** hinterlassen, es gibt keinen automatischen Rollback.
Bei Abbruch kann das Artifact fehlen; Actions-Log und Cloudflare-Audit sind dann
zu prüfen.
Der ursprüngliche F-01-Auswerteschritt und der ursprüngliche Gesamtabschluss
bleiben unverändert: ein erfolgreich geheilter roter Lauf bleibt rot. Erst ein
späterer vollständiger Live-Lauf mit Header **und** Worker sowie B7 darf den
Abschluss belegen. Bei fehlendem Token/fehlendem Opt-in nennt der Schritt diese
Betreiberaufgaben statt einen Schein-Erfolg auszugeben.

---

### A2 · Mengenregeln an der Edge (Finding F-03)

**Lage:** Der Worker hat seit dem 15.10.2026 eigene Mengenklassen und ein
Tagesbudget. Die Edge ist die frühere und billigere Schicht — sie zählt, bevor
das KV-Kontingent überhaupt berührt wird (100.000 Lesevorgänge/Tag im Free-Plan;
eine Anfrage an eine Token-Seite kostet einen, ein Token-Erraten also
Lesevorgänge in Serie).

**Schritt:** Cloudflare-Dashboard → **Security → WAF → Rate limiting rules** →
die vier Regeln aus `cloudflare/edge-schutz.md`, Abschnitt A2 anlegen
(Anmeldung/POST 20/min, Token-Seiten GET 120/min, Newsletter-Seiten 60/min,
Zähler 60/min).

**Prüfen:** Dashboard → **Security → Events**, nach Regelname filtern; danach
`npm run betrieb:check:live` (mit `NEWSLETTER_WORKER_EXPORT_KEY` in der
Umgebung) — der Bericht zeigt Budgetstand, Bot-Schutz-Zustand und die letzten
Exportaufrufe.

**Was im Worker selbst gilt (seit 13.12.2026 nachlesbar):** `GET /healthz` mit
`x-ff-key` liefert das Feld `mengenregeln` — je Klasse (`anmeldung`,
`abmeldung`, `lesen`, `feedback`, `export`) steht dort `binding` (Cloudflare-
Binding aktiv) oder `zaehler <Grenze>` (Rückfall im Worker, z. B.
`zaehler 60/min`). Damit ist die Frage „welche Grenze greift gerade?“
beantwortbar, ohne Code oder `wrangler.toml` zu lesen. Die Tabelle mit
Binding-Name und Rückfall-Grenze steht in `newsletter-worker/wrangler.toml`,
Abschnitt „MENGENREGELN“. Lesen/Feedback/Export greifen bewusst **nicht** auf
das 5/min-Schreib-Binding zurück.

---

### A3 · Bot-Schutz des Anmeldeformulars (Finding F-02)

**Lage:** Das Formular war ohne Bot-Schutz; nur Honeypot, Zeitfalle und
IP-Limit. Damit ließen sich fremde Adressen anmelden (Mail-Verstärker), bis das
KV-Schreibkontingent leer war — dann fallen auch Abmeldung und Tagespflege aus.

**Schritt (Paar-Vertrag seit 19.10.2026, WF-E813 / #809):** Site-Key und
Secret sind **ein** Vertrag und werden gemeinsam wirksam:

1. Cloudflare → **Turnstile → Add widget**: Name `FF Newsletter`, Domains
   `franksfinanzcheck.de`, `www.franksfinanzcheck.de`, Modus **Managed**.
2. **Site Key** an **zwei** Stellen eintragen – derselbe Wert:
   `hugo.toml` `params.turnstileSiteKey = "0x4AAA…"` **und**
   `newsletter-worker/wrangler.toml` `TURNSTILE_SITEKEY = "0x4AAA…"` →
   commit → Deploy abwarten. Die Betriebs-Wache vergleicht beide Stellen
   (Spiegel) und meldet jede Abweichung als Fehler.
3. **Secret Key** im Worker hinterlegen:
   `cd newsletter-worker && npx wrangler secret put TURNSTILE_SECRET`

**Warum das Paar:** Erst wenn beide Seiten gesetzt sind (Widget auf der
Website, Secret im Worker), prüft der Worker **fail-closed**. Der
halbgesetzte Zustand „nur Secret“ war der Anmelde-Ausfall vom 15.10.2026:
Jede Anmeldung scheiterte an einer Sicherheitsprüfung ohne Widget – fünf
Tage lang, täglich gemeldet, aber im Code nicht abstellbar. Seitdem heißt
dieser Zustand **„wartet“**: Die Anmeldung läuft weiter (Honeypot,
Zeitfalle, Mengenklassen, Tagesbudget bleiben aktiv), `/healthz` meldet den
Zustand, und die Wache warnt täglich, bis das Paar komplett ist. „Widget
ohne Secret“ bleibt ein **Fehler** (Fassade), keine Warnung.

**Prüfen:** Formular auf `/newsletter/` absenden (Testadresse) → Widget
erscheint, Anmeldung kommt an. Dann:

```bash
NEWSLETTER_WORKER_BASE=https://abos.franksfinanzcheck.de \
NEWSLETTER_WORKER_EXPORT_KEY=… \
NEWSLETTER_WORKER_WRITE_KEY=… python3 scripts/worker_betrieb_wache.py
```

Erwartet: „Turnstile aktiv: Widget ausgeliefert UND Prüfung erzwungen."

**Datenschutz** ist bereits ergänzt (`content/datenschutz/index.md`,
Abschnitt Newsletter: Turnstile, kein Cookie, nur beim Absenden geladen).

---

### A4 · Schlüsselrollen trennen und Jobs in Environments einsperren (Findings F-07, F-08, P-1, P-4)

**Lage:** Der erste F-08-Fix schützte nur `?mit_token=1`. Die Einzelrouten
`/export/token` und `/export/kontakt` gaben mit dem Leseschlüssel weiterhin
Bearer-Token zurück; `/export/versuch` akzeptierte ihn außerdem für
Statusänderungen. Auch ein fehlender Schreibschlüssel fiel auf den Leseschlüssel
zurück. Das war eine echte Umgehung der Rollen-Trennung und ist im Repository
behoben. **Der Worker wurde in dieser Prüfung nicht live deployt; Dashboard-
Secrets und Produktionszustand sind nicht bestätigt.**

**Schritt 1 — zwei zwingend verschiedene Worker-Schlüssel:**

```bash
cd newsletter-worker
openssl rand -hex 32                    # neuen Schreibschlüssel erzeugen
npx wrangler secret put EXPORT_KEY_WRITE  # Wert sicher eingeben
```

In GitHub (Settings → Secrets and variables → Actions):
`NEWSLETTER_WORKER_WRITE_KEY` exakt auf denselben neuen Wert setzen.
Er muss sich von `EXPORT_KEY` / `NEWSLETTER_WORKER_EXPORT_KEY` unterscheiden.
`NEWSLETTER_WORKER_EXPORT_KEY` bleibt ausschließlich der Leseschlüssel.

**Wirkung im gehärteten Code:** Der Leseschlüssel kann Listen/Pending ohne
Token lesen, aber keine Einzeladresse zu einem Token auflösen und keinen
Versandstatus ändern. `/export/token` und `/export/kontakt` verlangen POST;
Token und E-Mail stehen im Request-Body statt in URLs. `EXPORT_KEY_WRITE` fehlt
oder ist identisch? Dann werden Token- und Status-Endpunkte gesperrt und der
Versand bricht fail-closed ab. Es gibt keinen Rückfall und keine Warnungs-
Freigabe.

Nach dem Deploy müssen Worker-Health (`schluesselrollen: getrennt`), ein
kontrollierter Token-Export und die GitHub-Secrets getrennt verifiziert werden.
Bis dahin gilt die Produktionswirkung als **unbestätigt**.

**Schritt 2 — Environments:** Settings → **Environments** → New environment:

| Name | Required reviewer | Deployment branches | Secrets dort ablegen |
|---|---|---|---|
| `cloudflare-produktion` | Frank Hartung | `main` | `CF_WORKERS_DEPLOY_TOKEN`, `CLOUDFLARE_ACCOUNT_ID` |
| `brand-admin` | Frank Hartung | `main` | `BRAND_ADMIN_TOKEN` |
| `backup` | — (keine Required Reviewer; Scheduler) | exakt `main` | `BACKUP_REPO_TOKEN`, `BACKUP_PASSPHRASE` |

**Wichtig für `cloudflare-produktion`:** GitHub kann ein in YAML benanntes
Environment beim ersten Lauf automatisch und **ungeschützt** anlegen. Die
Zeile `environment: cloudflare-produktion` ist keine Freigabe-Policy. In den
Environment-Einstellungen muss deshalb ausdrücklich mindestens ein *Required
Reviewer* hinterlegt, unter *Deployment branches and tags* ausschließlich
`main` als Branch ausgewählt und *Allow administrators to bypass configured
protection rules* deaktiviert sein (`can_admins_bypass: false`). Tags und
weitere Branch-Muster sind nicht zulässig.

Vor jedem Worker-Deploy **und vor der separaten Zugangsprüfung** prüft
`scripts/worker_environment_guard.py` die Policy read-only über die GitHub-API
in einem **separaten Job ohne Environment und ohne Cloudflare-Secrets**
(`actions: read`). Der jeweilige Secret-Job hängt von diesem Gate ab und ist
auf `refs/heads/main` begrenzt. Nach einer Freigabewartezeit wird die Policy
im Secret-Job erneut geprüft, bevor Cloudflare-Zugänge an einen Schritt
übergeben werden. Fehlende oder unlesbare Policies stoppen beide Wege.

Die Vor- und Nachprüfung ersetzen nicht die tatsächlichen GitHub-Schutzregeln:
Secrets werden von GitHub beim Start des Environment-Jobs freigegeben, und
Workflow-Dateien eines anderen Refs können verändert werden. Daher sind die
Reviewer-, Branch- und Bypass-Einstellungen im Dashboard unverzichtbar. Lokal
ist der Selbsttest möglich: `python3 scripts/worker_environment_guard.py
--selftest`. Der Live-Befehl `--check` benötigt `GITHUB_REPOSITORY` und einen
GitHub-Zugang mit `actions: read`.

**Schritt 3 — aufräumen:** Das ungenutzte Environment `GITHUB_WORKFLOW_TOKEN`
löschen (Audit P-4: es wird von keinem Workflow verwendet, existiert aber
weiter).

**Schritt 4 — Actions-Token entschärfen (P-4):** Settings → Actions → General →
Workflow permissions: **Read repository contents**; „Allow GitHub Actions to
create and approve pull requests" **aus**.

**Prüfen:** `python3 scripts/worker_betrieb_wache.py --selftest && python3
scripts/worker_betrieb_wache.py --offline` (Repo-Seite), danach einmal
„Cloudflare-Worker deployen" über **Run workflow** starten — der Lauf zeigt, ob
die Umgebung greift.

**Zugang prüfen, ohne zu deployen (WF-829B/#922, seit 29.10.2026):**
Actions → **„Deploy-Zugang prüfen“** → *Run workflow* (`main`, Freigabe im
Environment `cloudflare-produktion`). Der Lauf liest ausschließlich
(`GET /user/tokens/verify` und die bestehenden Script-Einstellungen), legt
nichts an und deployt nichts. Er nennt **alle** offenen Punkte in einem
Durchgang und schreibt ein Dossier („was fehlt, wohin es gehört, welche
Rechte der Token braucht“) in die Job-Zusammenfassung. Ohne diesen Knopf
wäre der Zugang nur über einen Deploy-Anlauf prüfbar – also über den
Fehler selbst. Lokal und ohne Netz: `python3 scripts/worker_zugang.py
--pruefen` zeigt dieselben Klassen (`FEHLT`, `FORMAT`, `UNGUELTIG`,
`RECHT`, `UNBEKANNT`, `BINDUNG`, `NETZ`, `OFFEN`) aus der eigenen Umgebung.

**Die Freigabe einrichten, statt sie nur zu melden (WF-829B/#922, 30.10.2026):**
Bis zum 30.10.2026 konnte das Repository die fehlende Freigabe nur MELDEN.
`scripts/worker_environment_einrichten.py` kann Reviewer und Branch-Regel
nur bei einem nachweislich leeren, bestehenden Environment herstellen. Der
Schreib-Endpunkt verlangt das Repository-Recht **`Administration: write`**
(zum Lesen `Actions: read`); alternativ alle drei Einstellungen direkt im
Dashboard vornehmen:

```bash
export GITHUB_TOKEN=…                       # darf Environments lesen UND schreiben
python3 scripts/worker_environment_einrichten.py --pruefen    # Stand je Ziel
python3 scripts/worker_environment_einrichten.py --anwenden \
    --reviewer frank-hartung                                  # setzt, was geht
python3 scripts/worker_environment_einrichten.py --inventur   # alle Environments
```

Der Lauf nennt je Ziel eine Klasse und den einen nächsten Schritt:

| Klasse | Bedeutung | Weg |
|---|---|---|
| `ERFUELLT` | belegt | – |
| `MACHBAR` | leerer Ausgangszustand, mit Schreibrecht möglicherweise per API setzbar | `--anwenden` und Nachmessung |
| `OBERFLAECHE` | fehlt, **von diesem Werkzeug nicht automatisch gesetzt** | Settings → Environments → `cloudflare-produktion` → *Allow administrators to bypass configured protection rules* **aus** |
| `ABWEICHUNG` / `UNBEKANNT` | vorhanden, aber nicht von diesem Werkzeug gesetzt (z. B. eine zusätzliche Branch-Regel) | von Hand prüfen |
| `OFFEN` | nicht belegbar – niemals grün | zuerst die Ursache der Unlesbarkeit |

Zwei Grenzen sind für diesen Einrichter wichtig:

1. **`can_admins_bypass` wird vom Werkzeug nicht geschrieben.** Die offizielle
   [REST-Dokumentation](https://docs.github.com/en/rest/deployments/environments#create-or-update-an-environment)
   führt das Feld nicht als Schreibparameter auf. Das ist aber kein Beweis,
   dass jede API-Version es ablehnt: Der
   [go-github-Client](https://github.com/google/go-github/blob/master/github/repos_environments.go)
   modelliert es und ein [externer Test](https://github.com/daiksud/gh-settings/pull/469)
   meldet erfolgreiche Schreib- und Lesetests mit API-Version `2026-03-10`.
   Für dieses Repository und die hier verwendete API-Version wurde das mangels
   Schreibrecht nicht verifiziert. Bis dahin Dashboard nutzen und `--check`
   nachmessen; der Guard bleibt fail-closed.
2. **HTTP 401/403 belegt eine Zugriffsverweigerung**, nicht allein deren Grund.
   Die Verbindung und für Schreibzugriffe `Administration: write` prüfen;
   der fehlende Zugriff ist nicht als Code-Regression auszugeben.

**Schreibgrenze:** `--anwenden` schreibt nur, wenn unmittelbar zuvor ein
bestehendes Environment ohne Protection Rules, ohne Branch-Policy und mit
`can_admins_bypass: true` gelesen wurde. Bei vorhandenen oder unlesbaren
Regeln, bereits abgeschaltetem Bypass, abweichenden Branches oder 404 bleibt
es beim lesenden Befund und der Dashboard-Aufgabe. Das verhindert insbesondere,
vorhandene Reviewer-Listen automatisch zu erweitern: GitHub benötigt die
Zustimmung **eines** Reviewers, zusätzliche Personen vergrößern also den
Freigabekreis. Ein ausgelassenes PUT-Feld beweist zudem nicht, dass jede
API-Version den bisherigen Wert erhält.

Der Einrichter vergleicht den kompletten Stand vor dem PUT erneut, prüft
Reviewer und leere Branch-Liste vor dem POST und liest anschließend nochmals
zurück. Unbelegte oder nur teilweise angenommene Schritte bleiben offen. Die
API bietet dabei keine hier belegte atomare Sperre gegen zeitgleiche
Dashboard-Änderungen: **Konfiguration nicht parallel zum automatischen
Heil-Lauf ändern**. Im Zweifel den Heil-Lauf erst beenden und das Dashboard
verwenden. Alle Environments listet `--inventur` (ein Required Reviewer auf
`github-pages` würde die Veröffentlichung anhalten – diese Entscheidung bleibt
beim Menschen).

**Die Freigabe ist ein Klick – und der Wartezustand ist bewacht (01.11.2026):**
Sobald `cloudflare-produktion` einen Required Reviewer trägt und der
Admin-Bypass aus ist, ist jeder Worker-Deploy **zweistufig**. Das ist die
gewollte Wirkung, sie hat aber einen stillen Preis:

> Ein Lauf, der auf Freigabe wartet, wird nicht rot, meldet nichts und altert
> nur. Er belegt dabei den Concurrency-Slot `worker-deploy`; der nächste Push
> reiht sich dahinter ein, und der Nachweis für #922 entsteht nie.

Deshalb gibt es zwei Griffe, die zusammengehören:

1. **Freigeben** – im Lauf *Review deployments* → Environment wählen →
   *Approve and deploy*. Ohne Oberfläche, mit eigenem Token:
   ```bash
   R=frank-hartung/franksfinanzcheck-blog
   gh api "repos/$R/actions/runs/<run_id>/pending_deployments"          # environment_ids lesen
   gh api -X POST "repos/$R/actions/runs/<run_id>/pending_deployments" \
     -F environment_ids[]=<id> -f state=approved \
     -f comment="Produktionsdeploy freigegeben"
   ```
   Abbrechen (`state=rejected`) ist der zweite legitime Ausgang. Was **nicht**
   geht: den Lauf still liegen lassen – er blockiert die Kette.
2. **Sehen, dass es wartet** – `scripts/worker_freigabe_wache.py` liest die
   Läufe von `worker-deploy.yml` und `worker-zugang-pruefen.yml` (nur
   `actions: read`, kein Schreibzugriff) und nennt jeden Lauf, der über der
   Schwelle wartet, mit Alter und Lauf-Link:
   ```bash
   npm run worker:freigabe                     # Standard: 120 Minuten
   python3 scripts/worker_freigabe_wache.py --check --schwelle 45 --md -
   python3 scripts/worker_freigabe_wache.py --selftest        # 20 Fälle, offline
   ```
   Die Sicherheits-Wache führt ihn täglich als Schritt „Wartende
   Deploy-Freigaben“: Exit `1` ist eine **Warnung** (ein Mensch muss handeln,
   die Zusammenfassung trägt den Link), Exit `2` ist **rot** (Zustand nicht
   belegbar – ungeprüft gilt nicht als sauber, C33). Junge Wartung unter der
   Schwelle bleibt still; sie ist normal und kein Befund.

### A4b · Der Heilweg läuft jetzt selbst (WF-829B / #922, 07.11.2026)

**Zusätzlich zum ungesicherten Environment fehlte ein automatischer Aufruf.**
`--anwenden` (siehe oben) existiert seit dem 30.10.2026, wurde aber zunächst von
**keinem automatischen Lauf** aufgerufen. Die tägliche Sicherheits-Wache rief
nur `--pruefen --warnstufe`: jeden Morgen derselbe Befund, jeden Tag keine
Heilung. Die Verdrahtung allein ersetzt weder die nötigen Schreibrechte noch
belegt sie die tatsächliche Änderung des Environments.

**Seit dem 07.11. läuft `.github/workflows/produktions-schutz-selbstheilung.yml`:**

| Wann | Warum |
|---|---|
| täglich 05:48 UTC | vor der Sicherheits-Wache (06:05 UTC) – Drift messen, bei leerem Ausgangszustand ggf. Teilheilung versuchen |
| nach **jedem** Lauf von „Cloudflare-Worker deployen“ auf `main` | auch nach einem roten Deploy: erneut messen und nur innerhalb der Schreibgrenze handeln |
| `workflow_dispatch` (`modus=heilen`/`pruefen`) | auf Zuruf, `pruefen` ist rein lesend |
| Push/PR an Heiler, Tests, Vertrag, Kette, Workflow, Deploy-Pfad | eine Änderung am Heilwerkzeug löst seine Prüfung aus (Trigger-Wache W1/W3) |

**Der Ablauf ist vierstufig und verlangt an jeder Stelle einen Beweis:**

1. **Eichprobe** (`eichprobe()`): Der Vorfall wird im Speicher nachgebaut, ohne
   Netz und ohne Datei. Erkennt der Prüfer „kein Reviewer, keine Branch-Regel,
   Bypass an“ nicht mehr, gibt es **Exit 3** – kein Urteil, kein Schreibzugriff.
   Dieselbe Lehre wie das zerstörte Integritäts-Siegel vom 04.11.2026.
2. **Messen** über `worker_environment_einrichten.stand()` und `planen()`; die
   Zieldefinition steht in `data/produktions_schutz_vertrag.json` und wird
   strikt gegen die Konstanten des Einrichters und des Gates geprüft.
3. **Begrenzt schreiben** über `einrichter.schreiben()` – nur im leeren
   Ausgangszustand, nach erneuter Vormessung und über genau zwei Wege (`PUT`
   Environment, `POST` Branch-Regel). Vor dem POST muss der Zwischenstand
   stimmen. Bestehende/unklare Schutzregeln werden nicht überschrieben und
   `can_admins_bypass` wird nicht gesendet (Schreibgrenze in A4).
4. **Nachmessen**: Ohne bestätigten Endstand gilt nichts als geheilt. Ein
   verlorenes vorher belegtes Ziel oder ein unlesbarer Stand ergibt Exit 2;
   ein offener Rest bleibt `OFFEN` (Exit 1). Bereits angenommene Teilschritte
   werden bei einem späteren Fehler mitgemeldet.

**Beleg:** `data/produktions_schutz_belege.jsonl`, append-only, jede Zeile mit
`seq`, `prev_sha256` und `sha256` über die vorangehende Zeile (deshalb
`merge=binary` in `.gitattributes` – `merge=union` würde die Kette brechen).
Der Lauf kopiert die Kette nach `$RUNNER_TEMP`, hängt seinen Beleg an und
bewahrt sie 90 Tage als Artefakt `produktions-schutz-beleg` auf. Kein Token,
kein Antworttext, kein Fremdlink.

**Exit-Bedeutung im Lauf** (C34 – der Mess-Schritt bleibt neutral, die
Auswertung entscheidet):

| Exit | Klasse | Wirkung |
|---|---|---|
| 0 | `SICHER` / `GEHEILT` | grün; nur mit Nachmessung belegt |
| 1 | `OFFEN` | `::warning` mit Schließpfad (Rechtebefund / Dashboard-Schalter) – kein Dauer-Rot ohne Handlungsmöglichkeit (C14) |
| 2 | `NICHT_BELEGBAR` / `VERSCHLECHTERUNG` | rot: ungeprüft gilt nicht als sauber |
| 3 | `MESSGERAET` | rot: kein Urteil, kein Schreiben |

**Die Wache über der Wache:** `python3 scripts/produktions_schutz_selbstheilung.py
--wache` läuft in jedem Lauf (auch auf PRs), offline. Sie prüft den Vertrag,
die Kette, dass `--heilen` wirklich in einem `run:`-Block steht (ein Kommentar
zählt nicht), dass der Live-Job auf `main` begrenzt ist, keine Fremd-Secrets
und keine `pending_deployments` vorkommen – **und dass
`worker_environment_guard.py --check` im Deploy-Pfad unangetastet ist**.
Wird die Verdrahtung entfernt, wird sie zum Befund, statt still zu verrotten.

```bash
npm run test:worker:selbstheilung         # Selbsttest, Wache und Vertragstests
npm run worker:selbstheilung:pruefen      # rein lesend, keine Belegzeile
npm run worker:selbstheilung:wache        # Verdrahtung und Kette prüfen
npm run worker:selbstheilung              # heilen + Beleg (lokal, mit Token)
```

**Was ohne passende Rechte offen bleibt:**

1. Reviewer und Branch-Regel im Dashboard einrichten oder bei leerem
   Ausgangszustand eine bereits berechtigte GitHub-Verbindung für den
   Einrichter verwenden. Der schreibende REST-Endpunkt verlangt
   `Administration: write`; ohne Zugriff meldet der Heiler `RECHT` und
   behauptet keine Heilung. Am 07.11.2026 um 09:55 UTC ist eine solche
   403-Antwort als erster Beleg (`seq: 1`) festgehalten.
2. *Allow administrators to bypass configured protection rules* im Dashboard
   **aus**. Der Einrichter schreibt das undokumentierte Feld nicht (siehe A4).
   Danach hält der Deploy wie gewollt bei *Review deployments* – freigeben
   bleibt Menschenhandlung.

**Was dieser Lauf ausdrücklich nicht tut:** keine Deploy-Freigabe, keine
Cloudflare-Secrets, kein Wrangler, kein Überschreiben bestehender Schutzregeln
und kein Ersetzen des harten Stopps. Der harte Stopp steht weiter **vor**
der Übergabe von Cloudflare-Secrets an einen Schritt. Ein Werkzeug, das hier
das Gate entfernt, repariert das Falsche.

---

### A4c · Die Grenze der Automation ist gemessen, nicht behauptet (WF-829B / #922, 10.11.2026)

**Befund am echten Objekt.** `GET /repos/frank-hartung/franksfinanzcheck-blog/environments/cloudflare-produktion`
liefert am 10.11.2026, 17:18 UTC weiterhin `can_admins_bypass: true`,
`protection_rules: []`, `deployment_branch_policy: null`, `updated_at`
**25.10.2026** – seit der automatischen Anlage hat niemand dieses Environment
konfiguriert. Drei Messungen am selben Tag:

| Messung | Ergebnis |
|---|---|
| `python3 scripts/worker_environment_guard.py --check` | Exit 1 · drei Befunde (Reviewer, Bypass, Branch-Policy) |
| `python3 scripts/worker_environment_einrichten.py --pruefen` | `MACHBAR / OBERFLAECHE / MACHBAR` |
| `PUT …/environments/cloudflare-produktion` | **HTTP 403** · Antwortkopf `X-Accepted-Github-Permissions: administration=write` · „Resource not accessible by integration" |
| GraphQL-Introspection `UpdateEnvironmentInput` | nur `waitTimer`, `reviewers`, `preventSelfReview` – **kein** Bypass-Feld |
| Läufe von „Cloudflare-Worker deployen" seit 27.10. | **acht rote Läufe**, jeder mit `production-policy → failure`, `deploy → skipped` |
| Läufe der Selbstheilung seit 07.11. | **7 `success`, davon 4 mit Live-Heiljob**, Environment unverändert (`updated_at` bleibt 25.10.) |

Damit war die Zugriffsgrenze des damaligen Installationstokens belegt:
Der Schreibversuch wurde mit 403 verweigert. Die frühere Schlussfolgerung,
`can_admins_bypass` sei über **keine** API schreibbar, war dagegen zu weit
(siehe A4: undokumentierter Parameter, externe Gegenprobe, hier ungeprüft).
Ein Heil-Lauf, der grün meldet, während das Environment unberührt bleibt,
ist ein grüner Lauf ohne Heilung – dieselbe Klasse wie #809.

**Was am 10.11.2026 im Repository geheilt wurde.** Die Ursache der täglichen
Rotmeldung war nicht das Gate, sondern der **Auslöser**: Ein freigabepflichtiger
Produktions-Deploy wurde von jedem `push` auf einen Worker-Pfad ausgelöst –
auch von Dependabot-Bumps an `tools/wrangler/**`. Bei unverändertem Environment
war jeder dieser Läufe garantiert rot. A4 sagt selbst, dass deployt wird, wenn
ein Mensch *Run workflow* drückt; der `push`-Trigger widersprach dem Runbook.

| Ebene | Vertrag ab 10.11.2026 |
|---|---|
| `workflow_dispatch` auf `main` | `tests` → `plan` → `production-policy` → `deploy`, inklusive hartem Stopp vor Übergabe der Cloudflare-Secrets |
| `push` / `pull_request` | nur `tests` (alle drei Worker, `scripts/ci_tests.py`), kein Environment, kein Secret, kein Wrangler |
| `abschluss` (`if: always()`) | `scripts/worker_deploy_abschluss.py` beweist am **Verhalten**: jeder geplante Deploy muss `success` sein; jeder Deploy-Job auf Push/PR ist ein harter Befund. Ein stiller Skip wird nie grün (Vorfall 24.10., Run 40100342025) |
| Ampel im Heil-Lauf | Der gemessene Zustand steht als Check-Run am Commit: `success` nur bei Exit 0, **`action_required`** bei `OFFEN` (mit Link auf #922 und den zwei Inhaber-Schritten), `failure` bei Exit 2/3. C14 bleibt gewahrt – Warnstufe statt Dauer-Rot –, aber der Commit sieht nicht grün aus. Das einzige neue Recht ist `checks: write` für diesen Status; kein Deploy-Recht, kein Secret, keine Freigabe |

**Nichts wurde gelockert.** Die drei Schutzziele, das Gate, die Reihenfolge,
die Ressourcenauflösung und der `/healthz`-Nachweis stehen unverändert. Der
Heil-Lauf ersetzt das Gate nicht (`--wache`, Regel W5). `#922` bleibt offen:
ein Vorgang schließt mit dem Abschlussvermerk des Workflows (D2), und
`alert_resolve_gate.py` verlangt den **grünen Job, der rot war** – erst ein
echter grüner Deploy-Lauf schließt die Meldung. Ein Bericht tut es nicht.

**Inhaber-Handgriffe (in dieser Reihenfolge):**

1. Settings → Environments → `cloudflare-produktion`: Reviewer hinzufügen,
   unter *Selected branches and tags* **nur den Branch `main`** auswählen und
   *Allow administrators to bypass configured protection rules* **ausschalten**.
   `python3 scripts/worker_environment_guard.py --check` muss Exit 0 melden.
2. Die Cloudflare-Umgebungssecrets auf Vorhandensein und Gültigkeit prüfen;
   Actions → **„Deploy-Zugang prüfen“** → *Run workflow* (`main`) liefert
   nach der erforderlichen Freigabe das lesende Dossier.
3. Actions → **„Cloudflare-Worker deployen“** → *Run workflow* (`main`,
   `newsletter-worker`) → *Review deployments*. Der erfolgreiche Deploy und
   der eigene `Deploy-Nachweis` verlangen von `/healthz` HTTP **200**, `ok: true`
   und den `bau`-Stempel aus `wrangler.toml`. Ein 503 mit passendem Stempel
   genügt nicht. Erst danach darf #922 automatisch schließen.

Der `BUILD`-Stempel ist ein manuell gepflegter Versionswert, kein Hash des
aktuellen Commits. Er muss bei Worker-Änderungen aktualisiert werden; ein
identischer Stempel allein beweist keine neue Auslieferung. Deshalb verlangt
`alert_resolve_gate.py` zusätzlich den erfolgreichen Deploy-Schritt und den
Abschlussjob desselben manuellen Laufs. Der geheimnisfreie Testjob aller drei
Worker läuft dabei ebenfalls: So kann ein zuletzt gemeldeter Testfehler im
Deploy-Lauf nachgewiesen werden, ohne dass ein grüner Test-Push #922 schließt.

Für einen fehlgeschlagenen konkreten anderen Worker verlangt der Schließpfad
stattdessen dessen eigenen erfolgreichen Deploy und Nachweisschritt. Ein
`push`, ein anderes Worker-Deployment oder ein übersprungener Nachweisschritt
ist kein Beweis für den gemeldeten Worker.

**Nachweis der Heilung im Liegenden:**

```bash
npm run test:worker:abschluss       # Gegenproben und Vertragstests am echten Workflow
npm run test:worker:selbstheilung   # Eichprobe, Verdrahtung und Vertragstests
npm run trigger:check               # Trigger-Vollständigkeit
npm run workflow:js                 # alle github-script-Blöcke kompilieren
python3 scripts/workflow_vertrag_wache.py --gate   # Workflow-Regeln V1–V7
```

Bericht mit Messwerten, Gegenproben und Grenzen:
`WARTUNG-VEROEFFENTLICHUNG-WF-829B-922-DAUERHEILUNG-HIGHEND-2026-11-10.md`.

---

### A5 · Automatik-Kette auf dem eigenen Rechner (Finding F-04)

**Lage:** Drei Türen waren offen — Whisper ohne Token (jede besuchte Webseite
konnte Transkriptionen auslösen), drei n8n-Webhooks ohne Authentifizierung,
ein Bridge-Server auf `127.0.0.1:5680`, der jeden POST annahm.

**Schritt 1 — Secrets erzeugen:**

```bash
cd tools/n8n
cp .env.example .env        # falls noch nicht vorhanden
openssl rand -hex 32        # WHISPER_TOKEN
openssl rand -hex 32        # N8N_WEBHOOK_TOKEN
$EDITOR .env                # beide Werte eintragen
```

`docker compose up` **startet nicht mehr**, wenn einer der beiden Werte fehlt
(`${VAR:?…}`) — gewollt: fail-closed statt stiller Öffnung.

**Schritt 2 — n8n-Credentials anlegen:** In n8n → **Credentials**:

- `FF Webhook-Secret` — Typ **Header Auth**, Header-Name `X-Webhook-Secret`,
  Wert = `N8N_WEBHOOK_TOKEN`. Wird von den drei Webhook-Knoten verwendet
  (im Repository bereits verdrahtet).
- `FF Whisper-Token` — Typ **Header Auth**, Header-Name `Authorization`,
  Wert `Bearer <WHISPER_TOKEN>`. Hängt am Knoten „Lokales Whisper".

**Schritt 3 — Workflows neu importieren:** `n8n/workflows/*.json` (und die
identische Kopie in `tools/n8n/workflows/`) erneut importieren, damit die
Credential-Verknüpfungen greifen.

**Prüfen:**

```bash
python3 scripts/n8n_schutz_wache.py                 # Selbsttest + Prüfung
python3 scripts/n8n_bridge.py --selftest            # 5 Gegenproben (401/403/415/413/503)
docker compose exec whisper-api curl -s -o /dev/null -w '%{http_code}\n' \
  -X POST http://localhost:8765/v1/audio/transcriptions   # erwartet: 503/401 ohne Token
```

**Wache:** `scripts/n8n_schutz_wache.py` läuft bei jeder Änderung an
`n8n/`, `tools/n8n/` oder der Bridge (Workflow `sicherheits-wache.yml`).

---

### A6 · Zähler-Härtung (Finding F-10, Nachweis)

**Lage:** Der Klickzähler ist per `curl` fälschbar (Origin-Kopf ist kein
Geheimnis) und schrieb ungefangen in D1 — ein volles Kontingent erzeugte einen
500er im Leserbrowser.

**Bereits behoben im Repo:** `try/catch` um den Schreibpfad (ein Fehler beim
Zählen bricht den Klick nicht mehr), Mengenbegrenzung bleibt, WAF-Regel in A2.

**Rest (F-10b, laut Audit §5 auf „innerhalb 30 Tagen“ terminiert):** ein Nonce
je Artikel (`?n=<HMAC(Slug, Build-SHA)>`) bindet `/e` an die ausgelieferte
`/go/`-Seite. Der Wert entsteht beim Hugo-Bau, der Worker prüft ihn; erst
danach ist die Origin-Prüfung nicht mehr der einzige Herkunftsnachweis. Wenn
der Nonce steht: die 34 Zähler-Tests um den Nonce-Fall erweitern (Muster
`cloudflare/klick-zaehler/test/worker.test.mjs`) und die WAF-Regel aus A2 auf
den `/e`-Pfad nachschärfen.

**Rest-Einschätzung:** Ein gefälschter Zähler verfälscht Statistik, nicht
Sicherheit. Wer ihn zusätzlich härten will: `stats.franksfinanzcheck.de` per
Cloudflare Access hinter die eigene E-Mail legen (dann zählt nur noch, wer
angemeldet ist) — **nicht** empfohlen für den öffentlichen `/go/`-Weg.

---

### A7 · Managed Security.txt (RFC 9116, Security-Insight 01.12.2026)

**Lage:** Cloudflares Insight „Konfigurieren Sie das Security.txt Ihrer
Website" (Kategorie „Clientseitiger Missbrauch") blieb offen, obwohl
`/.well-known/security.txt` seit 25.10.2026 live ist — offen waren der
Alt-Pfad `/security.txt` (404) und der Lebenszyklus (`Expires`). Seit
01.12.2026 tragen Quelle (`static/.well-known/security.txt`), Spiegel
(`static/security.txt`), Fristenspiegel (`data/recht-fristen.yaml`,
`security-txt-erneuerung`) und die Wache `scripts/security_txt_gate.py`
diesen Vertrag.

**Schritte (Inhaber, einmalig — kopierfertig in
[`cloudflare/edge-schutz.md`, A7](../cloudflare/edge-schutz.md)):**

1. Werte-Tabelle aus `static/.well-known/security.txt` ins Cloudflare-Formular
   übertragen (**Security → Settings → Web application exploits →
   Security.txt → Configurations**) oder per API
   (`PUT /zones/{zone_id}/security-center/securitytxt`) setzen.
2. Vier Pfade prüfen (apex/www × .well-known/root, jeweils `HTTP 200`) und
   `npm run security:txt:live` laufen lassen — die Wache vergleicht die
   ausgelieferte Datei semantisch mit der Repo-Datei und meldet jeden Drift.
3. Insight neu bewerten: **Security Center → Security Insights → On-Demand-Scan**.

**Erneuerung:** Frist `security-txt-erneuerung` (Rechtskalender, erinnert ab
30 Tagen vor Ablauf; die Wache wird 60 Tage vorher rot). Alle Schritte stehen
in der Checkliste der Frist — inklusive des Cloudflare-Eintrags, der
mitgezogen werden muss, weil er am Edge VOR dem Origin antwortet.

---

## B. Datenschutz und Betrieb

### B7 · Datenschutz-Text für den Cloudflare-Proxy (zu A1)

Nach dem Einschalten des Proxys wird `content/datenschutz/index.md`,
Abschnitt 3 („Hosting, Domain und Server-Logfiles") angepasst. **Ersetzen:**

> Diese Website wird von **GitHub Pages** ausgeliefert (…). Die Domain
> franksfinanzcheck.de zeigt direkt auf die Server von GitHub Pages. Zum Stand
> 11. Oktober 2026 ist kein Proxy von Cloudflare vor die Website geschaltet.

**durch:**

> Diese Website wird von **GitHub Pages** ausgeliefert (GitHub, Inc., 88 Colin
> P. Kelly Jr. Street, San Francisco, CA 94107, USA). **Vorgeschaltet ist das
> CDN von Cloudflare, Inc.** (101 Townsend St., San Francisco, CA 94107, USA),
> das Zugriffe entgegennimmt, technisch absichert und beschleunigt. Cloudflare
> verarbeitet dabei technische Zugriffsdaten wie IP-Adresse, Zeitpunkt,
> angeforderte Adresse, Browsertyp und Referrer sowie Sicherheitsmerkmale zur
> Abwehr von Angriffen. Details: Cloudflare-Datenschutzhinweise. Die
> Server-Logfiles und Aufbewahrungsfristen richten sich nach Cloudflare.

Zusätzlich im Abschnitt „Domain und DNS" den Satz „Cloudflare erhält dabei
keine Informationen über Seitenaufrufe" streichen — er stimmt mit Proxy nicht
mehr.

**Mit einem Befehl (seit 24.10.2026, WF-E813 / #815):**
`npm run edge:b7:apply` wendet genau diese Anpassung idempotent auf
`content/datenschutz/index.md` an (Abschnitte 2, 3 und 12); `npm run edge:b7`
prüft den Stand. Zudem warnt `blog_header_gate.py` live automatisch, falls
`cf-ray` aktiv ist, aber `content/datenschutz/index.md` noch den Vor-Proxy-Text
trägt.

**Prüfen:** `grep -n "kein Proxy\|keine Informationen über Seitenaufrufe" content/datenschutz/index.md`
→ muss leer sein.

### B8 · Datenschutz und Cookie-Freiheit nachprüfen (P-5)

- Cloudflare → **Caching → Tiered Cache** aus, **Speed → Optimization →
  „Rocket Loader"** aus (verändert Skripte im Browser — für eine Seite mit
  eigener CSP unnötiges Risiko).
- **Workers KV** liegt in der EU? Workers KV ist an das Konto gebunden; die
  Jurisdiktion ist im Konto zu prüfen und in der Datenschutzerklärung ehrlich zu
  benennen (sie sagt derzeit „Drittländer möglich" — das ist der sichere,
  zutreffende Satz, solange nicht anders belegt).
- **Alarme:** Cloudflare → Notifications → „Usage Based Billing"/„Workers KV
  reads" aktivieren, damit ein Kontingent-Sturm auffällt, bevor er den Dienst
  lahmlegt.

---

## C. Repository — bereits erledigt, hier nur die Nachweise

| Finding | Behebung im Repo | Nachweis |
|---|---|---|
| F-01 | Header-Vorlage + Wache + Proxy-Runbook (A1) | `npm run header:check` |
| F-02 | Turnstile-Baustein (Shortcode, JS, `hugo.toml`), Worker fail-closed, Datenschutz | `npm run test:sicherheit`, `npm run betrieb:check` |
| F-03 | Mengenklassen für alle Routen, Tagesbudget, Melder je Stunde, WAF-Vorlage | `newsletter-worker`: 91 Tests, `npm run betrieb:check` |
| F-04 | Webhook-Auth, Whisper fail-closed, Bridge-Auth, Compose-Pflicht, `.env.example` | `npm run n8n:schutz`, `scripts/n8n_bridge.py --selftest` |
| F-05 | Klartext-Log entfernt (Hash statt Adresse) | Test „Log-Hygiene" im Worker |
| F-06 | `[security]` in `hugo.toml`, Inhalts-Wache mit 13 Proben | `npm run content:check` |
| F-07 | Runbook A4 (Environments, Reviewers, Token) | Dashboard-Audit (P-1) |
| F-08 | Zwei Schlüsselrollen, Export-Protokoll, `mit_token`, Fail-closed im Versand | Worker-Tests + `newsletter_digest`/`_versand`-Selbsttests |
| F-09 | Kanal-Hygiene für Workflow-/Zweignamen, Simulationsfall | `python3 -m unittest scripts.tests.test_alert_scoping` |
| F-10 | `try/catch` um D1-Schreibpfad, Tests für 3 Fehlerarten | `node --test` im Zähler-Ordner |

**Ein Befehl für alles Quellseitige:**

```bash
npm run test:sicherheit
```

---

## P. Prüfpunkte im Dashboard (P-1 bis P-8)

| Nr. | Was | Wo | Prüfung |
|---|---|---|---|
| P-1 | Branch-Protection/Ruleset für `main`: Force-Push aus, Löschen aus, 1 Review, „Require approvals", kein Umgehen für Admins | GitHub → Settings → Rules → Rulesets | API: `gh api repos/:owner/:repo/rulesets` |
| P-2 | Secret Scanning + **Push Protection** an; ggf. „Private Vulnerability Reporting" an | Settings → Code security | Screenshot der Schalter |
| P-3 | Private Vulnerability Reporting aktiv | Settings → Code security | Status „Enabled" |
| P-4 | Actions-Default-Token read-only; keine PR-Erzeugung; unnötiges Environment weg | Settings → Actions → General | erledigt in A4 |
| P-5 | WAF-Regeln, KV-Jurisdiktion, Alarme | Cloudflare | A2, B8 |
| P-6 | Deploy-Drift: `wrangler.toml` enthält Platzhalter-IDs → bei jedem Deploy prüfen | `newsletter-worker/wrangler.toml` | `npm run betrieb:check` |
| P-7 | Tote Tokens widerrufen: `PINTEREST_ACCESS_TOKEN` (siehe `data/secrets_state.json`), alter `GH_PAT` | Anbieter-Dashboards | Token-Liste leer |
| P-8 | `EXPORT_KEY`/`EXPORT_KEY_WRITE` ≥ 32 Zeichen, nicht wiederverwendet | `wrangler secret list` | nur Namen, Werte nirgends im Repo |

---

## D. Live-Nachweis und Abschlussvertrag (WF-E813/#809)

### D1 · Offline-Grün ist kein Produktionsnachweis

**Belegt am 18./19.10.2026:** Die Meldung #798 wurde nach dem grünen Push-Lauf
[39125154809](https://github.com/frank-hartung/franksfinanzcheck-blog/actions/runs/39125154809)
geschlossen, obwohl der Job „Live-Messung“ **skipped** war. Der tägliche Lauf
[39254264963](https://github.com/frank-hartung/franksfinanzcheck-blog/actions/runs/39254264963)
meldete dieselben offenen Prüfpfade erneut als #809. Das war kein Nachweis einer
Heilung, sondern ein falscher Abschluss.

**Seit der Korrektur gilt:**

- `main` und ein erfolgreicher Workflow sind notwendig, reichen aber nicht.
- Nur `schedule` oder `workflow_dispatch` mit erfolgreich ausgeführtem Job
  „Live-Messung (täglich und auf Zuruf)“ dürfen WF-E813 schließen.
- Beide Messschritte, beide Auswertungen und der Schritt
  **„Live-Nachweis abschließen (F-01/F-02/F-03/F-08)“** müssen erfolgreich sein.
  Fehlende/übersprungene Schritte und eine nicht abrufbare Job-Lage schließen
  ausdrücklich **nicht**. Andere Workflows behalten ihren bisherigen Schließpfad.
- Der Nachweis verlangt F-01 **OK** für alle vorgesehenen Ziele mit HTTP 2xx
  und ein vollständiges, authentifiziertes Worker-Betriebsbild. `TEILWEISE`,
  ein fehlender Leseschlüssel und eine öffentliche/alte Health-Antwort genügen
  nicht. Warnungen bleiben sichtbar; sie sind keine ungeprüften Messwerte.
- JSON, Markdown-Bericht und echter Prozess-Exit müssen zusammenpassen.
  Fehlende, alte oder beschädigte Dateien sind **WACHE-FEHLER**, kein neuer
  Sicherheitsbefund. Der Messschritt selbst bleibt neutral und speichert den Exit
  auch unter Bash `-e`; die Auswertung entscheidet.
- Jeder belegte Befund steht einzeln als gegen Kommando-Injektion geschützte
  Check-Annotation in GitHub, außerdem in der Lauf-Zusammenfassung. Bereinigte
  Berichte bleiben 90 Tage als Artefakt `sicherheits-live-nachweis` erhalten.
  Keine rohen Health-Antworten, Export-Einträge, Adressen oder Cookies hochladen.

**Nach Übernahme der Korrektur und Einrichtung nach A1/A3/A4:**

```bash
gh workflow run sicherheits-wache.yml --ref main
```

In Actions beide Live-Auswertungen und den vollständigen Live-Nachweis prüfen.
Erst dieser erfolgreiche Lauf ist der Abschlussbeweis. Ein PR-Merge oder ein
erfolgreicher Offline-Push darf die weiterhin offene Einrichtung nicht erledigen.

### D2 · Worker-Rot ohne Ratespiel eingrenzen

| Klasse | Bedeutung | Nächster Schritt |
|---|---|---|
| **BEFUND** | Vollständiges authentifiziertes Betriebsbild belegt eine Abweichung | Konkrete Annotation abarbeiten: KV-Ausfall, Turnstile-Widerspruch, fehlender/abweichender Tagesdeckel oder sprengendes Schreibbudget; A3/A4. Nie Bot-Schutz entfernen, um Grün zu erzeugen. |
| **STOERUNG** | Kein vollständiges Betriebsbild | Zugang/Netz/Deploy anhand der Annotation prüfen. Auch HTTP 200 mit nur `ok`/`ts` ist ausdrücklich ungeprüft; der öffentliche Healthcheck verrät keinen Schutzstatus. |
| **WACHE-FEHLER** | Prozess, JSON und Bericht passen nicht zusammen | Prüfung reparieren und erneut messen; keine Infrastrukturänderung auf Verdacht. |
| **OK** | Alle verlangten Betriebsfelder wurden gemessen; kein harter Befund | Sichtbare Warnungen beachten. Der Gesamtabschluss braucht zusätzlich F-01 und den vollständigen Live-Nachweis. |

**Vollständiger Health-Vertrag:** `ok` (Boolean), `kv` (`ok`/`fehler`),
`bau` (Build-Stempel aus `newsletter-worker/wrangler.toml`, auch öffentlich in
`/healthz`), `budget.anmeldung_heute`, `budget.anmeldung_max`,
`budget.feedback_max` (Ganzzahlen), `turnstile` (`aktiv`/`wartet`/`inaktiv`),
`schluesselrollen` (`getrennt`/`gemeinsam`) und `exporte` (Liste mit gültigen
HTTP-Statuswerten). Anhand von `bau` trennt die Wache seit #815 deterministisch
zwischen einem übersprungenen/veralteten Worker-Deploy und einem abweichenden
Leseschlüssel (`NEWSLETTER_WORKER_EXPORT_KEY`).
Fehlende oder falsch typisierte Werte werden nicht durch Repo-Sollwerte ersetzt.
Ein geschütztes HTTP-503-JSON mit `ok:false`/`kv:fehler` belegt einen KV-Ausfall;
eine 503-HTML-Seite dagegen nicht. Transiente Netz-/5xx-/429-Störungen werden
begrenzt wiederholt. Weiterleitungen tragen den Leseschlüssel niemals weiter;
der Messzugang geht ausschließlich an `https://abos.franksfinanzcheck.de`.

**Zugang prüfen statt raten (WF-829B/#922, seit 29.10.2026):** Actions →
**„Deploy-Zugang prüfen“** → *Run workflow* (`main`) beantwortet die Frage
„was fehlt?“ ohne Deploy und ohne Wrangler. `scripts/worker_zugang.py`
sammelt in **einem** Lauf: Token hinterlegt? Konto-ID im richtigen Format?
Token aktiv? Leserecht auf die Worker-Einstellungen? Bindung `ABO` bzw. `DB`
eindeutig? Jeder Befund steht einzeln als Annotation und im Dossier der
Step Summary. `OFFEN` heißt ausdrücklich „nicht prüfbar“ – nie „in
Ordnung“. Der Deploy prüft denselben Zugang vorher noch einmal
(`Zugang prüfen (alle Befunde auf einmal, lesend)`); ein fehlendes Feld
kostet deshalb keine zweite Freigabe-Runde mehr. Klassen und Massnahmen:
`python3 scripts/worker_zugang.py --pruefen --md -`.

**Falls der Worker-Deploy fehlt/veraltet ist:**

1. `cloudflare-produktion` nach A4 ausdrücklich absichern: mindestens ein
   Required Reviewer, Deployment-Branches **exakt** `main`, Admin-Bypass aus.
   Seit dem 30.10.2026 ist das **kein reiner Handgriff mehr**:
   `python3 scripts/worker_environment_einrichten.py --anwenden
   --reviewer frank-hartung` setzt Reviewer und Branch-Regel `main`, sofern das
   Token Environments schreiben darf; der dritte Punkt (Admin-Bypass) bleibt
   ein Schalter im Dashboard und wird von `--pruefen` als einziger Rest
   benannt. `scripts/worker_environment_guard.py --check` liest die Policy vor
   dem Secret-tragenden Deploy-Job read-only nach; ohne vollständigen Nachweis
   läuft Wrangler nicht. Das Gate braucht dafür nur den GitHub-Workflow-Token
   mit `actions: read`, keinen Cloudflare-Zugang.
   Täglich sichtbar (Warnstufe, kein Rot) im Live-Lauf der Sicherheits-Wache:
   Schritt „Produktions-Environment – Freigabestand und Drift“. Warnung, nicht
   Befund, weil der Zustand im Repository nicht herstellbar ist – rot wäre ein
   Dauer-Alarm ohne Schließpfad (C14). Nicht belegbar (Exit 2) bleibt rot.
2. Erst danach `CF_WORKERS_DEPLOY_TOKEN` und `CLOUDFLARE_ACCOUNT_ID` sicher im
   Environment hinterlegen; keine Werte in Issues/Chat/Reports schreiben. Der
   Deploy-Zugang benötigt neben dem Schreibrecht auch `Workers Scripts: Read`.
3. Actions → **„Cloudflare-Worker deployen“** → `newsletter-worker` von `main`.
   Seit der Freigabe-Regel hält der Secret-tragende Job an, bis ein Mensch ihn
   freigibt (A4, „Die Freigabe ist ein Klick“). Diesen Halt meldet die
   Sicherheits-Wache täglich als „Wartende Deploy-Freigaben“
   (`npm run worker:freigabe`) – ein wartender Lauf ist kein grüner Deploy,
   sondern der Grund, warum #922 noch offen ist.
   Nach der Environment-Freigabe liest `scripts/worker_ressourcen.py` über den
   Deploy-Zugang die **bestehende produktive Bindung** `ABO` aus `ff-newsletter`
   und setzt deren KV-ID nur für diesen Lauf ein. Eine manuell kopierte
   Repository-Variable ist für diesen Regelbetrieb nicht mehr erforderlich.
4. Der Resolver akzeptiert ausschließlich genau eine passende KV-Bindung mit
   Namen `ABO` und `namespace_id`. Fehlt sie, ist sie mehrdeutig oder fehlt der
   Zugang, bricht der Lauf **vor** Wrangler rot ab. Es wird weder ein Namespace
   erzeugt noch eine andere oder geratene ID verwendet. Eine optional gesetzte
   `KV_NAMESPACE_ID_ABO` bleibt für bewussten Bootstrap möglich; ihr Wert wird
   dann verwendet und nicht still durch eine andere Bindung ersetzt.
5. Der Job `deploy` muss tatsächlich ausgeführt werden, nicht nur der Plan grün
   sein. Auch Push-Deploys ohne kopierte ID kommen jetzt in die Matrix; fehlende
   oder unlesbare Bindungen erzeugen keinen stillen Erfolg. Unmittelbar nach
   `wrangler deploy` prüft der Lauf live gegen `/healthz`, dass der neue
   `BUILD`-Stempel aus `newsletter-worker/wrangler.toml` antwortet. Das
   verschlüsselte Offsite-Backup ist ein separater Vertrag und benötigt seine
   dokumentierte `KV_NAMESPACE_ID_ABO` weiterhin.
6. Danach die Sicherheits-Wache von `main` mit Live-Messung starten. Nur das
   vollständige authentifizierte Betriebsbild bestätigt den neuen Stand.
   Site-Key und Turnstile-Secret bleiben in der Reihenfolge aus A3 gekoppelt.

**Zusätzliche Repo-Regressionsursache #809:** Der Live-Prüfer verlangte das
Wort `Environments` in `cloudflare/edge-schutz.md`, die Vorlage enthielt aber
keinen A4-Abschnitt. Selbst ein gesunder Worker wurde dadurch beanstandet,
während die Offline-Prüfung Grün zeigte. A4 ist jetzt ergänzt, und **dieselbe**
Funktion `vorlagen_fehler()` läuft offline und bei der Betriebsbewertung.
Der Regressionstest wertet einen gesunden Stand gegen das **echte Repository**
aus und sabotiert anschließend jede erforderliche Vorlagenkomponente.

**Rückfallschutz:**

```bash
npm run test:sicherheit
# einschließlich echter Workflow-Shellblöcke mit Bash -e und lokaler gh-Attrappe
python3 -m unittest scripts.tests.test_sicherheits_nachweis scripts.tests.test_worker_betrieb_wache
```

---

## Abschlussprüfung

```bash
npm run test:sicherheit                      # vier Wachen, Selbsttest + Quellprüfung
npm run header:check:live                    # Header der echten Seite (A1)
npm run betrieb:check:live                   # Worker-Betrieb (A2/A3/A4)
python3 scripts/n8n_schutz_wache.py          # Automatik-Kette (A5)
cd newsletter-worker && node --test          # 91 Tests
cd ../cloudflare/klick-zaehler && node --test test/worker.test.mjs   # 34 Tests
cd ../../cloudflare/ki-assistent && node --test                      # 17 Tests
```

Quellseitiges Grün belegt die Regressionstests, nicht die Dashboard-Einrichtung.
Erst vollständiges Live-Grün nach D1 belegt die gemessenen Schutzmaßnahmen;
verbleibende Dashboard-Prüfpunkte und Warnungen sind weiterhin abzuarbeiten.
Rot nennt den fehlenden Nachweis oder die belegte Abweichung — nicht beides
als denselben Sicherheitsbefund.


## Wartungsnachweis #782 · WF-E813 · 16.10.2026

**Belegt:** Lauf `38891475692`, Job `116941814761`, meldete
„F-01 WACHE-FEHLER: blog_header_gate.py lieferte Exit [leer]“.
Der Messschritt selbst war bereits fehlgeschlagen. GitHub führt `run` unter
Bash mit `-e` aus; `set -uo pipefail` deaktiviert dieses geerbte `errexit`
nicht. Ein fachlich erwarteter Exit 1 oder 2 brach deshalb den Schritt vor
`GITHUB_OUTPUT` ab. Die vorherigen Textprüfungen erkannten das nicht.

**Korrektur:** Der Messaufruf steht jetzt in einem expliziten `if/else`;
sein unveränderter Exit wird gespeichert, während echte Infrastrukturfehler
(z. B. nicht schreibbares `GITHUB_OUTPUT`) weiterhin den Schritt abbrechen.
BEFUND und STOERUNG bleiben rot, die Messung selbst bleibt neutral.
Die unabhängige Worker-Prüfung schreibt ihren Bericht nun auch bei Fehlern
in die Lauf-Zusammenfassung und erhält ihren ursprünglichen Exit-Code.
Ein fehlender Export-Schlüssel bleibt ausdrücklich **NICHT GEPRÜFT**.

**Rückfallschutz:** `python3 -m unittest scripts.tests.test_blog_header_gate`
führt die tatsächlichen YAML-Shellblöcke mit `bash -e -o pipefail` aus:
Exit 0/1/2/3/127, Auswertung, fehlender Bericht, Output-Schreibfehler sowie
Worker-Erfolg/Befund/Störung/Wachenfehler und fehlender Schlüssel. Diese Tests
laufen im Offline-Job; Änderungen an der Testdatei lösen den Workflow aus.

**Abgrenzung:** Der vollständige historische Job-Log war in der
Bearbeitungsumgebung nicht abrufbar; die Befunde oben stammen aus der
GitHub-Jobs-API und den Check-Annotations. Der Worker-Schritt war ebenfalls
rot, seine konkrete Live-Ursache ist damit noch nicht belegt. Keine Aussage,
dass Live-Header oder Worker jetzt gesund seien; nach Übernahme den Workflow
„Sicherheits-Wache“ auf `main` manuell starten und beide Zusammenfassungen
prüfen. Ein verbleibender fachlicher Befund ist nach A1/A3 zu beheben, nicht
durch Unterdrücken des Alarms.

---

## E. Abhängigkeiten — wenn GitHub Alarme zeigt und der Bestand sauber ist

**Stand 10.11.2026** · Grundlage `ABHAENGIGKEITS-SICHERHEIT-PREMIUM-2026-10-24.md` & `WARTUNG-ABHAENGIGKEITEN-MINIMATCH-79-SELBSTHEILUNG-HIGHEND-2026-11-10.md`

GitHub meldete 58 offene Schwachstellen, während der ausgelieferte Bestand
nach vollständiger Prüfung gegen dieselbe Advisory-Datenbank 0 Fundstellen
hatte. Die Anzeige war älter als der Bestand. Dieser Abschnitt beschreibt,
wie der Zustand **gemessen** wird — und wie Befunde seit Alert `#79`
(`minimatch` DoS `GHSA-g3hv-75wg-m249`) automatisch **geheilt und gegen
Rückfälle verriegelt** werden.

### E1 · Messen, nicht glauben

```bash
npm run deps:check          # offline: Pins (A1–A8) + Sicherheits-Untergrenzen (A9)
npm run deps:audit          # online: jede ausgelieferte Version gegen die Advisory-DB
npm run deps:bildschutz     # Schildzustand + Reichweiten-Messung (Fall #89, E7)
npm run deps:heilpfad       # Register befristeter Ausnahmen, offline (E7)
npm run deps:heal:pruefen   # Eichprobe + Vertrag + Belegkette + Audit (lesend)
npm run deps:heal:wache     # Verdrahtungs-Wache über Vertrag, Kette und Workflows
npm run test:deps           # Sabotage- und Gegenproben von Wache + Selbstheilung
```

Der Audit braucht `GITHUB_TOKEN` (in Actions vorhanden). Rund 339
Versionen, Exit 0 sauber · 1 Befund · 2 Störung · 3 Messgerät defekt (beim Heiler).
Seit dem 10.11.2026 läuft der Online-Audit in `sicherheits-wache.yml` nicht mehr
nur im Tageslauf, sondern bei **jedem** Pull Request und Push, der Manifeste,
Lockfiles, Workflows oder den Schutz-Vertrag berührt (`--audit-bedarf`).

### E2 · Befund heilen — automatisch und lokal (Exit 1)

Der Treffer nennt Paket, Version, Schweregrad, GHSA und `first_patched_version`
(bei mehrzweigigen GHSAs streng aufsteigend für den betroffenen Versionszweig).

- **Automatisch im Betrieb (`Abhängigkeits-Schutz · Selbstheilung`):** Täglich um
  06:18 UTC sowie automatisch nach einem roten Lauf der `Sicherheits-Wache` auf
  `main` führt `.github/workflows/abhaengigkeits-selbstheilung.yml` den Heiler
  aus: Eichprobe → streng monotone Anhebung mit `--package-lock-only
  --ignore-scripts` (inkl. `overrides` bei blockierenden Major-Eltern-Ranges und
  synchronem pip-Hash-Lock) → Lieferketten-Prüfung (`integrity` +
  `registry.npmjs.org` + `hasInstallScript`-Ausweis) → **Nachmessung** (Rollback
  bei Verschlechterung) → SHA-256-Eintrag in
  `data/abhaengigkeits_schutz_belege.jsonl` → Verankerung der
  `first_patched_version` in `data/abhaengigkeits_schutz_vertrag.json` (Regel
  `A9`) → Eröffnung eines geprüften Heilungs-PRs (`automation/deps-heilung-*`,
  Audit H-02: kein blinder Direkt-Merge auf `main`).
- **Lokal auf Zuruf:** `GITHUB_TOKEN="$(gh auth token)" npm run deps:heal`
  führt exakt denselben fünfstufigen Heil- und Nachmesslauf im Arbeitsbaum aus.

Manuelle Checkliste (falls ohne Heiler gearbeitet wird):

1. Version auf `first_patched_version` pinnen — in **allen** Stellen, die die
   Wache als Herkunft nennt (`quellen`).
2. Bei pip: `requirements-ci.in` **und** `requirements-ci.txt` gemeinsam
   ändern; der Hash-Lock wird mit neuen Hashes erzeugt, die Quelle trägt
   denselben Pin (Regel A2 prüft die Gleichheit).
3. `npm run deps:check && npm run deps:audit` — erst danach ist der Befund
   geschlossen.
4. Kein `first_patched_version` veröffentlicht? Dann bleibt der Befund ehrlich
   `OFFEN` (Exit 1, Ampel `action_required`) und wird als bewusster Eintrag
   genannt. Er verschwindet nicht durch Dismiss. **Ausnahme mit Verfallsdatum:**
   Für einen solchen Fall gibt es seit 25.12.2026 das Heilpfad-Register
   (Abschnitt **E7**) – Amber gibt es dort nur gegen Messung, Frist und Beleg.

### E3 · Störung (Exit 2) ist kein Freibrief

Netzfehler, Rate-Limit oder fehlendes Token bedeuten **ungeprüft**. Der Lauf
ist rot, nicht grün. Wiederholen (`workflow_dispatch`), nicht wegsehen.
Ungeprüft ist nicht sauber — dieselbe Regel wie bei der Live-Header-Messung
(Vertrag C34).

### E4 · GitHub-Alarme, die die Wache nicht bestätigt

Reihenfolge, die eine Behauptung von einem Nachweis trennt:

1. `npm run deps:audit` laufen lassen. Exit 0 = der Bestand ist sauber.
2. Prüfen, ob der Alarm eine Version nennt, die im Bestand **nicht mehr**
   vorkommt (die Wache listet alle ausgelieferten Versionen; `--json`).
3. Erst dann in der Security-Tab schließen — mit der Messung als Begründung
   („Version nicht mehr im Bestand, Nachweis: Audit vom <Datum>, 0 Treffer“).
4. Kommt der Alarm wieder, war die Ursache nicht die Version, sondern die
   Auflösung: dann steht ein Range in einer Requirements-Datei (A1) oder ein
   Manifest ohne Lockfile (A3).

### E5 · Was die Wache bewusst nicht tut

- Sie ersetzt Dependabot nicht: Dependabot öffnet die Update-PRs, die Wache
  prüft den ausgelieferten Stand.
- Sie prüft **keine** Container-Inhalte (nur bewegliche Tags).
- Sie prüft nur, was im Repo liegt — nicht, was ein Dienst zur Laufzeit lädt.
- Sie **erfindet keine Freigaben**: eine Ausnahme von einem Advisory-Treffer
  kennt sie nur, wenn das Register (E7) sie trägt, die Minderung im selben Lauf
  gemessen wurde und die Frist noch läuft. Nennt die Advisory-Datenbank einen
  Fix, ist die Ausnahme weg, bevor sie gefragt wird.

### E6 · Der 14.12.2026-Fall: ein Merge, der JSON korrumpiert

Am 14.12.2026 kollidierten zwei Dependabot-Bumps: `lighthouse 13.6.0 → 13.7.0`
(PR `#1545`, gemergt 16:11:15 UTC) und `jsdom 31.0.0 → 31.0.1` (PR `#1546`,
gemergt 16:09:52 UTC). Der Squash-Merge von `#1545` traf auf `#1546` und
hinterließ in `package.json` **und** `package-lock.json` doppelte Schlüssel
(`jsdom`, `lighthouse`) und eine Zeile ohne Komma. Beide Dateien waren damit
kein gültiges JSON: `deps:check` brach mit Traceback ab, die
Sicherheits-Wache und alle npm-Gates liefen rot. Repariert wurde das in PR
`#1567` (Commit `20ea9184`, gemergt 17:33:23 UTC); der heutige Stand ist
dieser Reparaturzustand, nicht der Dependabot-Commit.

Die Lehre ist keine zusätzliche Merge-Disziplin, sondern eine zweite
Prüfungsebene:

- `json_strict()` in `scripts/abhaengigkeits_wache.py` wirft bei doppelten
  Schlüsseln eine `Stoerung` und nennt den Schlüssel. `json.loads` hätte
  still den **letzten** Wert genommen – die ältere Version wäre weiter
  ausgeliefert worden, ohne dass ein Leser es bemerkt.
- Ein kaputtes Lockfile wird als `REGEL_LOCK`-Befund gemeldet, nicht als
  Absturz; der Lauf bleibt für die übrigen Regeln prüfbar.
- Regressionssperre: `JsonVerfassungTest` (6 Tests) plus ein Vertragstest
  über die echten Manifeste.

Dieselbe Klasse „still wirkungslos“ betrifft Lighthouse-IDs: Unbekannte
Einträge in `skipAudits` filtert Lighthouse ohne Fehlermeldung – ein Lauf
bleibt grün, die Absicht verpufft. Gegenmaßnahme:
`scripts/tests/lighthouse_audit_ids.test.mjs` (7 Tests) prüft die
Konfigurationsstellen gegen die installierte Version; verdrahtet läuft er
nach `npm ci` im Wochenlauf „Web-Vitals-Feldmessung“. Vollständige
Dokumentation: `docs/archiv/WARTUNG-LIGHTHOUSE-13-7-0-HIGHEND-2026-12-15.md`.

### E7 · Ausnahme mit Verfallsdatum: der Advisory-Heilpfad (Pillow #89, 25.12.2026)

**Fall:** Dependabot-Alert `#89` = `GHSA-rr9w-vmjp-9cg9` (Duplikat
`GHSA-fmhg-jj2c-g77v`, CVE-2026-137940) auf `pillow==13.0.0`:
`ImageMath` teilt in C mit `int32`, `INT32_MIN` durch `-1` ist ein Überlauf mit
**SIGFPE** – der Prozess stirbt, ohne dass Python es abfangen kann. Der
Upstream-Fix (`Pillow#10641`) ist gemergt, aber **nicht veröffentlicht**
(PyPI nannte am 25.12.2026 `13.0.0` als neueste Fassung). Nichts zu pinnen,
nichts zu dismissen, dauerhaft Rot – dieser Abschnitt ist die Antwort darauf.
Grundlage: `ADVISORY-PILLOW-BILDARITHMETIK-89-DAUERHEILUNG-HIGHEND-2026-12-25.md`.

**Drei Schichten, jede mit eigenem Selbsttest (C6-Minimum, `GUARDS`):**

| Schicht | Werkzeug | Beweis |
|---|---|---|
| **Schild** | `scripts/bild_schutz.py` | sperrt `ImageMath.eval`/`lambda_eval` bei div/mod **vor** der C-Instruktion (AST + Bytecode), `entschaerfen()` hebt `INT32_MIN`, baut sich bei `>= 13.1.0` selbst ab |
| **Reichweite** | `scripts/bildmathematik_sperre.py` | B1 kein `ImageMath`-Aufruf · B2 keine Fremd-Bytes in `Image.open` · B3 Pillow nur über auditierte Root-Manifeste · B4 Fassung oder gemessene Ausnahme · B5 Verdrahtung |
| **Frist** | `scripts/advisory_heilpfad.py` + `data/advisory_heilpfad.json` | H1 Struktur · H2 Bestand · H3 Frist · H4 Heilbarkeit (online) · H5 Minderung gemessen · H6 Beleg, Verantwort, lebender Heilbefehl |

```bash
npm run deps:bildschutz       # Schildzustand + Messung am ausgelieferten Baum
npm run deps:heilpfad         # Register offline prüfen (H1–H3, H5, H6)
npm run deps:heilpfad:online  # + H4: existiert die Zielversion schon?
npm run test:bildschutz       # Selbsttests, Messungen und 103 Vertragstests der Kette
python3 scripts/advisory_heilpfad.py --archivieren <id>   # erst NACH der Heilung
```

**Die Regel dahinter (why):** ein Treffer ohne Fix ist kein Befund, den man
„abarbeitet“, sondern ein Zustand, den man **aushält und beobachtet**. Also wird
beobachtbar gemacht, was ihn aushaltbar macht – und mit einem Datum versehen, an
dem die Antwort neu gegeben werden muss:

1. **Amber statt Rot nur mit Messung.** Die Wache fragt das Register **nur**, wenn
   die Advisory-Datenbank keinen Fix nennt (`_milderung(…, fix)`). Nennt sie einen,
   ist jede Ausnahme gegenstandslos und der Lauf rot – Heilen ist dann die Antwort.
2. **Jede Minderung wird gemessen, keine behauptet** (H5): Schildwirkung,
   Reichweite gegen den echten Baum, Zielversion gegen `betroffen_bis`. Ein
   unbekannter Minderungsschlüssel ist ein Fehler.
3. **Die Frist erlischt von selbst** (H3, mindestens 21 Tage) und **H4** macht den
   Fall rot, sobald PyPI die Zielversion listet. Einträge sterben nicht durch
   Vergessen.
4. **Schließen kann das Register nur, was geheilt ist:** `--archivieren` verweigert
   unterhalb der Zielversion (Exit 1) und meldet einen `geheilt`-Eintrag mit
   tieferer Pinning als **Rückfall**.
5. **Die Kette ist im Tor, ohne eine geschützte Datei zu ändern:** `GUARDS` (C6),
   `package.json` (`deps:*`, `test:bildschutz`, angehängt an `test:deps` und
   `test:sicherheit`) und Block 7 von `npm run deps:heal:wache`
   (`pruefe_bildschutz`), das der *Abhängigkeiten*-Job der Sicherheits-Wache schon
   bisher ausführt. Fällt ein Beweis weg, wird der Job rot.

**Messprotokoll 25.12.2026:** Pillow 13.0.0 im Probevenv → PoC **Exit −8 (SIGFPE)**;
mit Schild **Exit 0** und `GEBLOCKT: BildSperreError`. 892 Python-Dateien, 0
`ImageMath`-Aufrufe, 0 Fehler in B1–B5, 3 Warnungen (Testdatei mit `BytesIO`,
vendored Range-Pin `.claude/skills/seo/requirements.txt`, der Fall selbst).
`--audit`: 325 Versionen, 2 Treffer, 2 gemildert, Exit 0.

**Nebenfunde, die bleiben:** Regel-4-Verstoß in vendored Ware
(`pillow>=13.0.0,<14.0.0`) und `Image.open(io.BytesIO(...))` in
`scripts/tests/test_ki_bild_markierung.py` – beides sichtbar, beides nicht
Auslieferung. **Und: die GitHub-Alarme sind offen.** Amber heißt: ungeheilt, aber
gemessen gemildert – nicht behoben.


---

## F. Signale, die nicht lügen (WF-E813/#815, 27.10.2026)

**Grundlage:** `WARTUNG-BETRIEBSPFLEGE-WF-E813-815-HIGHEND-2026-10-27.md`
**Wozu:** Die Kette aus A1, D1 und D2 funktioniert nur, wenn ein rotes Kreuz
etwas bedeutet und ein grünes nichts verdeckt. Zwei Betriebsfehler dieser Art
sind am 27.10.2026 gemessen und dauerhaft geheilt worden.

### F1 · Ein Befund ist ein Kommando, kein Text

Jede Zeile, die mit `::` beginnt, liest der GitHub-Runner als **Befehl** –
`::error file=…,line=…,title=…::Text` wird daraus eine Annotation. Wer Datei-
oder Textinhalte unmaskiert einsetzt, kann Befehle **erzeugen**: Ein
Zeilenumbruch beginnt ein zweites Kommando, ein `,` bricht aus der
Eigenschaftsliste aus. Genau das war passiert: Die Vertragstests der
Abhängigkeits-Wache riefen `main()` auf einem vergifteten Testbaum auf, und
der **grüne** Job trug danach drei rote Annotationen über eine
`requirements-x.txt`, die es im Repository nicht gibt.

Deshalb gibt es **einen** Meldeweg: `scripts/github_kommando.py`.

```bash
npm run kommando:probe     # sendet dieser Prozess Annotationen? (zeigt ein kodiertes Beispiel)
npm run test:kommando      # 22 Vertragstests: Fluchtschutz, Teststille, Notausgang
```

Regeln für jeden neuen Melder:

1. **Nicht selbst `print("::…")`.** `annotation(ebene, text, datei=…, zeile=…,
   titel=…)` benutzen; die Kodierung (`%`, CR, LF; `:`/`,` in Eigenschaften)
   ist dort an einer Stelle festgelegt.
2. **Ein Befund ist eine Zeile.** Ein Umbruch im Text ist immer ein Fehler in
   der Meldung, nie ein zweiter Befund.
3. **Testläufe färben nichts.** Unter `unittest`/`pytest` sendet der Melder
   nichts, auch mitten in Actions – ein Test prüft Verhalten, er gestaltet
   nicht den Lauf, in dem er läuft.
4. **Notausgang:** `GITHUB_KOMMANDOS=an` erzwingt das Senden (Gegenprobe),
   `GITHUB_KOMMANDOS=aus` erzwingt die Stille. Beides schlägt die Automatik.

### F2 · Was ein Lauf prüft, muss ihn auch auslösen

Ein Gate springt nur an, wenn der `paths`-Filter seines Workflows die
geänderte Datei nennt. Diese Liste wird von Hand gepflegt – zweimal (für
`push` und `pull_request`). Am 27.10.2026 fand die neue Trigger-Wache dort
**36 Befunde in neun Workflows**, darunter `manifest_guard.py` (in fünf Gates
benutzt, in vier Filtern nicht genannt), die Lesehilfen-Liste (17
Abweichungen zwischen push und pull_request) und die Backup-Frischwache, die
ihre eigenen Prüfer nicht auslöste.

```bash
npm run trigger:check      # Exit 0 sauber · 1 Befund · 2 Form nicht lesbar
npm run test:trigger       # Selbsttest (Sabotage) + Vertragstests inkl. PyYAML-Gegenprobe
```

| Regel | Bedeutung | Was du tust |
|---|---|---|
| **W1 Referenz** | Ein Workflow ruft ein Skript auf, das sein `paths`-Filter nicht nennt. | Pfad ergänzen (beide Listen). |
| **W2 Waise** | Ein Filtereintrag zeigt auf eine Datei, die es nicht mehr gibt. | Eintrag entfernen oder Datei wiederherstellen. |
| **W3 Symmetrie** | `push` und `pull_request` tragen unterschiedliche Listen. | Dieselbe Liste in beide Blöcke; im Zweifel die weitere Fassung. |

Der Test `test_dauervertrag_bestand_ohne_befund` hält den Bestand sauber: Wer
einen Prüfer aufruft, ohne ihn zu nennen, macht ihn rot – nicht erst ein Gate,
das nicht anspringt.

**Der Kanal selbst ist überwacht.** Der Lauf „Skript-Syntax (liegender Stand)“
steht seit dem 27.10.2026 auf der Wacht-Liste des zentralen Fehler-Alertings
(Vorgang `WF-CA1D`, Bereich Betriebspflege) und hat eine eigene Triage-Klasse
`skript-syntax`. Eine Regression in genau dieser Wache bleibt damit nicht
still: Sie erzeugt eine Meldung mit Reparaturweg statt eines Funklochs.

**Ehrliche Grenze:** Beide Prüfungen sagen nichts über die *Richtigkeit* eines
Gates, nur über seine Erreichbarkeit. Ob ein Rat zutrifft, entscheidet weiter
die Klassifikation der Wache selbst (Abschnitte A1, D1, D2).

### F3 · Auch das Skript IM Workflow muss kompilieren (29.10.2026)

Der Block unter `uses: actions/github-script@…` ist **JavaScript in YAML**. Die
Python-Wachen sehen ihn nicht. Am 29.10.2026 traf der Squash-Merge von PR #943
eine zwischenzeitlich gewanderte `main` (Environment-Gate #935); in
`alert-on-failure.yml` standen danach zwei Zeichenketten ohne Komma –
`SyntaxError: Unexpected string`, dazu eine verwaiste `failedStepNames.some(…)`-Zeile.
Der Runner führt den Block als Funktion aus: **jeder** Lauf des Fehler-Alertings
starb, also genau der Kanal, der solche Ausfälle meldet.

```bash
python3 scripts/workflow_js_wache.py --check     # Exit 0 sauber · 1 Befund · 2 nicht prüfbar (node fehlt)
python3 scripts/workflow_js_wache.py --selftest  # Extraktion, J1/J2/J3, fail-closed ohne node
npm run workflow:js                              # dasselbe als npm-Skript
```

| Befund | Bedeutung | Was du tust |
|---|---|---|
| **J1** | Ein `github-script`-Block kompiliert nicht; die Meldung nennt die Workflow-Zeile. | Meist ein Zusammenschnitt beim Zusammenführen: fehlendes Komma, verwaiste Zeile, doppelte Rat-Liste. Beide Fassungen vergleichen (`git log -p -- <datei>`), nicht raten. |
| **J2** | `github-script` ohne `script:`-Block. | Der Schritt hätte nichts auszuführen und meldete trotzdem grün – Block ergänzen oder Schritt entfernen. |
| **J3** | Leerer `script:`-Block. | Dasselbe: ergänzen oder entfernen. |

Der Lauf „Skript-Syntax (liegender Stand)“ fährt diese Prüfung mit (Selbsttest
zuerst). Ein fehlendes `node` ergibt **Exit 2** und damit einen roten Lauf –
eine ausgefallene Messung ist kein Grün (C33).

### F4 · Wer meldet den Ausfall des Melders? (WF-829B / #922, 30.10.2026)

F3 hat die Erkennung gebaut – und sie hat funktioniert: Am 30.10.2026 stand
in `alert-on-failure.yml` eine **doppelte `const workerZugangFailed`** im
`github-script`-Block (beim Zusammenführen zweier Fassungen entstanden).
`workflow_js_wache.py` meldete sie (`J1 … block.js:236`), der Lauf
„Skript-Syntax (liegender Stand)“ wurde rot. **Gemeldet hat es niemand**: Der
einzige Kanal, der einen roten Lauf in ein Issue verwandelt, war genau dieses
tote `alert-on-failure.yml`. Belegt im Run-Log:

```text
Unhandled error: SyntaxError: Identifier 'workerZugangFailed' has already been declared
```

Die Lehre ist älter als der Fall (Kopf von `alerting-heartbeat.yml`): *Ein
Wächter, der über die gestörte Leitung alarmiert werden will, schweigt genau
dann, wenn er gebraucht wird.* Die Zustellung zu zählen reicht deshalb nicht –
der Kanal muss auf seine **Lauffähigkeit** geprüft werden, und zwar von einem
Weg, der ihn nicht benutzt.

Seit dem 30.10.2026 tut das der Herzschlag, per `cron`, vor jeder Zählung:

```bash
python3 scripts/alerting_heartbeat.py --kanal          # Exit 0 lauffähig · 1 Befund · 2 nicht prüfbar
python3 scripts/alerting_heartbeat.py --selftest       # u. a. sechs Sabotagefälle K1–K6
```

| Lage | Wirkung |
|---|---|
| Block kompiliert nicht | eigenes Issue **„🫀 Alerting-Kanal: das Fehler-Alerting selbst ist nicht lauffähig“**, die Zählung bleibt aus (eine Zustellquote für einen toten Kanal wäre eine Zahl ohne Bedeutung) |
| `node` fehlt (Exit 2) | ebenfalls rot: keine Messung ist kein Grün (C33) |
| grün | offene Kanal-Meldung wird geschlossen, danach läuft die Zählung wie bisher |

Warum ein **eigener** Issue-Titel: Die Meldung „Zustellung verliert Ereignisse“
würde auf API-Schlüssel und Netz raten, während die Ursache ein Syntaxfehler im
Melder selbst ist. Zwei Titel, zwei Räte, ein Werkzeug.

**Die Reihenfolge der Reparatur, wenn beides rot ist:** erst den Kanal heilen
(F3: eine Fassung, `node --check`), dann den Deploy-Zugang (A4/D2). Solange der
Melder tot ist, ist jede andere Meldung nur zufällig zu sehen – auch diese.

### F5 · Zehn Zeilen pro Schritt: der Rat darf nicht die elfte sein
(WF-E813 / #972, 05.11.2026)

**Gemessen, nicht vermutet:** Im Live-Lauf
[42044923993](https://github.com/frank-hartung/franksfinanzcheck-blog/actions/runs/42044923993)
trug der Schritt „Sicherheits-Header auswerten (F-01)“ genau zehn
`failure`-Annotationen – fünf fehlende Pflicht-Header auf `/` und fünf auf
`/methodik/`. Die elfte Zeile mit der Proxy-Diagnose und dem nächsten Schritt
fehlte im Check-Run. Sie war gesendet worden: `sicherheits_nachweis.py`
schrieb sie nach die Befundliste. GitHub zeigt aber höchstens **zehn
Annotationen je Ebene und Schritt** (50 je Job) und behält die ersten zehn;
alles danach verfällt ohne Hinweis. Ausgerechnet die Meldung #972 verwies mit
„Die Header-Annotation nennt die Diagnose“ auf genau diese unsichtbare Zeile.
Ein Alarm, der auf eine Nachricht zeigt, die es nicht gibt, ist schlimmer als
ein Alarm ohne Rat: Er schickt den Menschen ins Log, wo der Rat nicht steht.

Dieselbe Zahl erklärt einen zweiten, bisher unbenannten Verlust: In den Läufen
`41470449168`, `41844410291` und `42044923993` hatten drei Schritte Exit 1,
aber nur **zwei** Runner-Zeilen „Process completed with exit code 1.“. Dem
F-01-Schritt mit seinen zehn eigenen Fehlerzeilen fehlte die seine. Der
Runner meldet also im selben Budget – wer zehn eigene Zeilen sendet, nimmt
dem Runner die letzte. Für rot endende Melder bleiben deshalb **neun** Zeilen
(`MELDE_BUDGET_ROT`), die zehnte ist reserviert.

**Die Heilung hat drei Teile, alle mit Gegenprobe:**

| Teil | Wo | Wirkung |
|---|---|---|
| `annotationsplan()` | `scripts/github_kommando.py` | Ein gemeinsamer, rein rechnender Meldeplan: Pflichtzeilen zuerst, Einzelbefunde danach, eine Sammelzeile mit der Anzahl der entfallenen Zeilen. Nie mehr als das Budget; für rot endende Schritte neun Zeilen plus Runner-Reserve. Ohne Sammelzeile darf nichts still entfallen (`ValueError`). |
| `diagnose` im Mess-JSON | `scripts/blog_header_gate.py` | Die Proxy-Lage stand bisher nur im Markdown-Bericht. Der Auswerte-Schritt liest JSON; jetzt trägt ein belegter BEFUND die Diagnose als eigenes Feld. STOERUNG und OK erfinden keine. |
| Priorität im Auswerte-Schritt | `scripts/sicherheits_nachweis.py` | Diagnose und nächster Schritt stehen vor den Einzelbefunden; die vollständige Liste bleibt unverändert in der Lauf-Zusammenfassung und im Artefakt `sicherheits-live-nachweis`. Gekappt wird die Fassade, nie der Nachweis. |

`scripts/layout_annotations.py` hatte dieselbe Lücke auf andere Art: zehn
Befunde **plus** ein „+N weitere“-Hinweis ergaben elf Zeilen, von denen
ausgerechnet der Hinweis verfiel. Es nutzt jetzt denselben Meldeplan – mit
zehn Zeilen, denn dieser Schritt endet auch mit Fehlerbefunden auf Exit 0 und
bekommt keine Runner-Zeile. Damit gilt die Plattformgrenze im Repository an
einer Stelle, nicht in mehreren Köpfen.

**Nachfahren ohne Netz** (Nachbau des Laufs mit einer Antwort ohne
Sicherheits-Header, aber mit `cf-ray`):

```bash
python3 -m unittest scripts.tests.test_sicherheits_nachweis scripts.tests.test_github_kommando scripts.tests.test_blog_header_gate scripts.tests.test_layout_annotations
python3 scripts/sicherheits_nachweis.py --selftest
```

Die Regression `test_zehn_f01_befunde_verdraengen_diagnose_und_schritt_nicht`
baut genau zehn Funde und prüft die **gesendeten** `::error::`-Zeilen, nicht
nur den Bericht. Die Gegenproben decken 0–40 Befunde, fehlende Sammelzeile,
leere Pflichtzeilen und falsche Platzhalter ab.

**Grenze:** Das ändert keinen einzigen Header und keinen Worker-Deploy. Es
macht den täglichen Befund lesbar; die beiden Inhaber-Aufgaben aus A1 und
A1b bleiben davon unberührt. #972 bleibt offen, bis der vollständige
Live-Nachweis vorliegt.

---

## G. Das Siegel über dem Regelkern der Skills (01./02.11.2026, #1001/#1004)

Seit dem Skill-Umbau meldet `scripts/skills_vertrag.py` in K8 den Siegelstand –
als **Warnung mit Schlusszeile, nie als Befund**. Der Grund für die
Zurückhaltung ist derselbe wie bei Issue #316: Ein HARD STOP auf eine
ungezeichnete Datei bestraft die Produktion, nicht den Austausch. Zeichnen
bleibt ein Betreiberakt.

### G1 · Vier Dateien stehen im Siegel – ausgeführt und bewacht

Der Skill-Regelkern umfasst vier Dateien (`SIEGEL_PFLICHT` in
`scripts/skills_vertrag.py`):
> **Ausgeführt am 01.11.2026** (`81e45a6 chore(siegel): Skill-Vertrag und
> Lizenz-Register unter Schloss, Zeichnung § G1`). Stand danach: 52 Dateien im
> Lock, `--gate` grün, `--drift-audit` meldet „Kein Drift“, und der Skill-Vertrag
> ist zum ersten Mal völlig still (0 Befunde, 0 Warnungen). Die eigentliche
> Arbeit lag in Schritt 0 – und ihr Ergebnis war eine Verwechslung, die G2
> festhält.
>
> Der Abschnitt steht weiter als stehende Regel, nicht als Protokoll: er ist die
> Anleitung für den nächsten Fall dieser Klasse.

Der Stand des Berichts (nachzulesen mit `python3 scripts/skills_vertrag.py`):

```text
scripts/skills_vertrag.py      – Kernbudget, Router, Befehle, Lizenzen, K8–K10
data/skill_lizenzen.json       – Herkunfts- und Lizenzregister aller Fremd-Skills
scripts/skills_portfolio.py    – Themenzuordnung und Ausschlussvertrag P1–P7
data/skill_portfolio.yaml      – Portfolio-SSOT der Themenwelten und Kanäle
```

Alle vier Dateien stehen in `scripts/integrity_guard.py` unter `FEST` und sind
in `data/integrity_lock.json` mit SHA-256 und verketteter Audit-Spur gezeichnet
(**55 Kerndateien** insgesamt, darunter auch `scripts/serp_limits.py`). K8 in
`scripts/skills_vertrag.py` schweigt seither (`0 Befunde, 0 Warnungen`), und
`SiegelTests.test_siegelzusage_bleibt_stehen` in
`scripts/tests/test_skills_vertrag.py` sperrt Klasse, Signatur, Prüfsumme und
`merge=binary`-Schutz dauerhaft gegen Rückfall.

**Aufklärung des vermeintlichen Defekts aus Schritt 0 (#1001, 02.11.2026).**
Der am 01.11.2026 beobachtete rote Lauf von `redaktions_standard.py --selftest`
(`Vertrag-gute-aenderung-still`, Exit 2) war **kein Defekt der Wache**: In der
Prüfumgebung fehlte `PyYAML` aus `requirements-ci.txt`. Ohne `PyYAML` fällt die
YMYL-Schreibprüfung in `editorial_review_gate.py` absichtlich fail-closed zurück
(`ParseError: PyYAML fehlt`), und die alte Selbsttest-Ausgabe nannte jeden
Abweichungsfall pauschal „die Wache selbst ist defekt“. Mit installierter
Prüfgrundlage bestehen alle **48 eingefrorenen Fälle** in
`redaktions_standard.py --selftest`, alle Proben in
`publikations_vertrag.py --selftest` sowie sämtliche **263 Wachen** im
`selftest_runner.py`.

Seit #1001 gilt über die ganze Kette (`redaktions_standard.py`,
`publikations_vertrag.py`, `selftest_runner.py`):
- **Fail-closed bleibt unantastbar (Exit 2, C33):** Eine fehlende Bibliothek
  wird niemals zu Exit 0 geschönt.
- **Scharfe Diagnose statt Falschalarm:** Fehlt `PyYAML` (bzw. ein Paket aus
  `requirements-ci.in`), melden die Wachen ausdrücklich `Prüfgrundlage fehlt`
  samt gepinntem Installationsbefehl
  `python3 -m pip install --require-hashes -r requirements-ci.txt` – und prüfen
  die übrigen Detektoren trotzdem weiter, damit sich kein echter Logikfehler
  hinter einer fehlenden Bibliothek verstecken kann.

**Nachweis für künftige Zeichnungen am Skill-Regelkern:**
Beide Dateien *entscheiden*: die Wache hält Kernbudget, Router, Befehle und
Lizenzdeckungen zusammen, das Register sagt, welcher Fremdcode überhaupt im Repo
stehen darf. Wer sie austauscht, schreibt die Regeln um, ohne dass ein Gate
aufsteht – und genau das ist die Klasse, die `integrity_guard.py` seit dem
12.08. schließt.

**Schritt 0 · Vorbedingung, nicht überspringbar.** Gezeichnet wird nur ein Stand,
dessen Selbsttests grün sind – sonst erklärt das Schloss einen Zustand für gut,
dessen eigene Messung Nein sagt. Ausgeführt heißt hier: `python3
scripts/selftest_runner.py` über den ganzen Bestand (261 Wachen, davon eine
einzige rot – `cover_render_check.py`, Grund: pillow fehlte, nach
`pip install -r requirements-ci.txt` grün), `integrity_guard.py --selftest`
(11 Fälle, seit 04.11.2026 inkl. des parsebaren Zusammenschnitts) und `redaktions_standard.py --selftest` (48 Fälle). Die Regel bleibt,
ihre Anwendung am 01.11.2026 war lehrreicher als gedacht: siehe G2.

**Schritt 1 · Klasse.** In `scripts/integrity_guard.py` den Block `FEST` um die
beiden Pfade erweitern – mit dem üblichen Kommentarblock, warum FEST und nicht
KRITISCH: kein Render-Hook, keine Affiliate-Kohärenz, aber regsetzend. Die Klasse
ist die Anmeldung zum Schloss; `--add` lehnt Pfade außerhalb von KRITISCH/FEST
ab, es gibt keinen Weg direkt ins Lot.

**Schritt 2 · Zeichnen, im selben Zug wie die Klassenänderung.**

```bash
python3 -m pip install --require-hashes -r requirements-ci.txt
python3 scripts/redaktions_standard.py --selftest
python3 scripts/publikations_vertrag.py --selftest
python3 scripts/integrity_guard.py --set-current
python3 scripts/integrity_guard.py --gate
python3 scripts/integrity_guard.py --drift-audit
python3 scripts/skills_vertrag.py
npm run test:skills
```

Eine Signatur ohne Akteneintrag ist keine – das Protokoll schreibt die Herkunft
mit (`audit` im Lock), und nur daran lässt sich #346 von einer bewussten Zeichnung
unterscheiden.

### G2 · Entscheidungstabelle für künftige Drift-Befunde
### G2 · Was der Audit sonst noch meldet

Der Fall, der diesen Abschnitt ausgelöst hat, ist anders ausgegangen als
angenommen – und die Lehre ist der nützlichere Teil. `--drift-audit` meldete
`scripts/redaktions_standard.py` als FEST-Drift, der Selbsttest der Wache war
rot, und ein Bericht schrieb: „die Wache ist erweislich kaputt.“ Beides war
gemessen, die Deutung war falsch. Der Selbsttest fährt über den
Publikations-Vertrag, der Frontmatter mit PyYAML parst; ohne die in
`requirements-ci.txt` gepinnte Bibliothek meldet der Vertrag fail-closed – und
dann kann der Gegenprobe-Fall „gute Änderung bleibt still“ nicht still bleiben.
Mit der Grundlage: 48/48 grün, im Gate ohnehin seit je. Die Wache war nie
defekt, **die Meldung** war es; sie unterscheidet jetzt („Prüfgrundlage fehlt“
gegen „Wache defekt“, Exit 2 in beiden Fällen – keine Messung ist kein Grün,
aber eine unvollständige Umgebung ist kein Befund am Code). Reihenfolge für
alle künftigen roten Selbsttests: erst die Grundlage prüfen, dann die Wache.

Die Tabelle gilt für jeden Fund:

| Was der Audit sagt | Was folgt | Was nicht folgt |
|---|---|---|
| FEST-Drift, Selbsttests mit `requirements-ci.txt` grün | `--heal` (belegt: committet, bytegleich, nicht KRITISCH) oder `--set-current` im selben Commit wie die Quelltext-Änderung | `--set-current` auf Vorrat |
| Selbsttest meldet `Prüfgrundlage fehlt` (Exit 2) | `python3 -m pip install --require-hashes -r requirements-ci.txt`, danach Selbsttest erneut fahren | Wache als „kaputt“ abschreiben oder blind neu zeichnen |
| FEST-Drift, Selbsttest meldet echten Detektor-Defekt | erst Wache heilen, Selbsttest grün beweisen, dann zeichnen | Signatur unter dem defekten Stand |
| KRITISCH-Abweichung | Ursache über `--drift-audit` klären, dann Mensch entscheidet | `--heal` (hebt für KRITISCH nie die Sperre auf) |
| Lock unlesbar oder zusammengeschnitten | `--repair-lock --dry-run` lesen, dann reparieren | neuen Lock von Hand tippen |

### G3 · Merge-Schutz ohne Lücke (`W5-MERGE-BINARY`)

Das Siegel selbst ist seit #346 durch `merge=binary` geschützt. Dasselbe gilt
für alle vier Register- und Portfolio-Dateien des Skill-Systems
(`data/skill_lizenzen.json`, `data/skill_portfolio.yaml`,
`data/skill_ergaenzungen.json`, `skills-lock.json`) sowie für **sämtliche**
versiegelten Quelltext-Wachen (`scripts/*.py` in `KRITISCH | FEST`, darunter
`scripts/skills_vertrag.py`, `scripts/skills_portfolio.py` und
`scripts/serp_limits.py`). Damit neue `FEST`-Aufnahmen in `.gitattributes` nie
wieder vergessen werden, prüft `scripts/wachen_vertrag.py` die Deckungsgleichheit
zwischen `integrity_guard.py` und `.gitattributes` dauerhaft als harte Klasse
`W5-MERGE-BINARY` (aktiv in C39 bei jedem Push und Pull Request).
### G3b · Der Zusammenschnitt, der PARST (04.11.2026, WF-829B / #1039)

**Der Vorfall.** In `main` stand seit dem 02.11.2026 ein Siegel, das so beginnt:

```json
{"schema": 2,
 "signed_at": "2026-11-02T13:23:38.630367+00:00", "head": "26eedfa",
 "signed_at": "2026-11-01T14:32:11.060118+00:00", "head": "887248e",
 "files": { … },
 "signed_at": "2026-11-01T19:13:31.294398+00:00", "head": "4366b11",
 "files": { … }
```

Drei Fassungen, zeilenweise übereinandergelegt – ein Text-Merge in einer
Maschinendatei. Aufgefallen ist das nur, weil zwischen zwei Blöcken **ein Komma
fehlte**: Die Datei war dadurch unparsebar, und `--gate` meldete „Siegel
ZERSTÖRT". Mit diesem einen Komma wäre sie **gültiges JSON** gewesen, `json
.loads()` hätte still die letzte Fassung genommen, und der Zustand hätte „ok"
gelautet – mit der Datei-Map der 19:13-Fassung und der `signed_at` der
13:23-Fassung. Kette und Map-Prüfsumme hätten das nicht bemerkt: Beide bilden
sich aus den **geparsten** Daten, also aus genau der Mischung.

**Was dagegen jetzt steht – vier Schichten, jede einzeln beweisbar:**

| Schicht | Datei | Was sie tut |
|---|---|---|
| Erkennung im Prüfer | `scripts/integrity_guard.py` (`_doppelte_schluessel`) | Liest die BYTES und fragt, ob ein Objektschlüssel mehrfach vorkommt. Befund vor jeder Map-/Kettenfrage: `beschaedigt` / Verdacht `zusammenschnitt`, mit Namen der doppelten Schlüssel. |
| Eichprobe vor jedem Urteil | `scripts/integrity_guard.py` (`zusammenschnitt_probe`, `_messfaehigkeit_pruefen`) | Baut den Vorfall **ohne Dateizugriff** und verlangt das beschädigte Urteil. Meldet die Messung „ok", ist das Gate rot (Exit 3, „Messgerät nicht eichfähig") – ein Prüfer, der seinen Vorfall nicht mehr sieht, gibt keine Freigabe. Gilt für `--gate` **und** den Standardlauf. |
| Commit-Sperre | `.githooks/pre-commit` | Prüft den **gestageten** Lock (nicht den Arbeitsbaum) auf doppelte Schlüssel und Gesundheit – in einem Wegwerf-Verzeichnis, offline, unter einer Sekunde. Der Fehler entsteht damit dort, wo er entsteht, nicht erst im PR-Gate Tage später. |
| Verträge im PR-Gate | `.github/workflows/integrity-lock.yml` → `python3 -m unittest scripts.tests.test_integrity_guard` | 66 Regressionstests. `test_integrity_guard.py` lief zuvor in **keinem** Workflow – ein Vertrag ohne Lauf ist Prosa. Neu: `ParsebarerZusammenschnittTests` (7 Fälle) und `EichprobeTests` (2). |

**Nachweis am echten Artefakt (04.11.2026, beide Fassungen des Prüfers):**
Derselbe parsebare Zusammenschnitt ergab mit dem Stand von `main` **`ok`** und
mit dem gehärteten Stand **`beschaedigt` / `zusammenschnitt`**. Die Probe ist
damit keine Beschreibung, sondern ein Unterschied, den man messen kann.

**Reparatur bleibt belegt.** `python3 scripts/integrity_guard.py --repair-lock`
nimmt den committeten Stand, sonst die jüngste gültige Fassung der Historie,
sonst die Bergung – und zeichnet **keine** Datei neu. Nach der Reparatur steht
genau **eine** Fassung da (`_doppelte_schluessel` → leer), die Map ist die
belegte Map, die Akte sagt `art: repair` mit Quelle und Bruchstelle.

**Was ausdrücklich offen bleibt.** `merge=binary` für den Lock stand seit #346
in `.gitattributes` – der Vorfall ist trotzdem entstanden. Die Datei kam über
einen Weg nach `main`, den ein Text-Merge nicht erklärt (kein
Konfliktmarker, keine Merge-Beteiligung an dieser Datei im Commit). Was
**nicht** offen bleibt, ist die Frage, ob es jemand merkt: Ab jetzt merkt es
der Commit, der Prüfer und das Gate – jede der drei Stellen mit eigenem Beweis.

### G4 · Was die Zeichnung im Betrieb ändert – und was offen bleibt

**Für den Alltag ändert sich nichts Neues.** Die beiden Dateien stehen in FEST,
nicht in KRITISCH: ein *belegter* Drift (committet, bytegleich mit dem Commit,
nicht KRITISCH) heilt die Engine im ersten Schritt selbst (`--heal`), und das
PR-Gate prüft nur, ob der signierte Stand zum Baum passt. Wer einen Skill
aufnimmt und `data/skill_lizenzen.json` nachzieht, braucht dafür keine
menschliche Unterschrift. Er braucht sie erst, wenn die Änderung ungeklärt ist –
und genau dann ist das der gewünschte Alarm.

**Zwei Entscheidungen bleiben beim Betreiber**, hier notiert, damit sie nicht
als Vergessenheit enden:

| Möglichkeit | Was dagegen spricht | Was dafür spricht | Wenn ja |
|---|---|---|---|
| `skills-lock.json` versiegeln | jede legitime `npx skills update` erzeugt Drift; die Akte füllt sich | der Lock ist die Herkunftsurkunde des Fremdcodes – sein Austausch lenkt künftige Updates um | `FEST` + `--add=skills-lock.json`, Zeichnung im selben Zug |
| `scripts/integrity_guard.py` versiegeln | zirkulär: der Zeichner im Schloss | `KRITISCH`/`FEST` ist die Zugangskontrolle selbst; ohne Siegel kann sie jeder abschalten, der die Regel setzt | `FEST` + `--add=scripts/integrity_guard.py` **und** ein zweiter, anderer Prüfer (z. B. ein Fall in `wachen_vertrag.py`), sonst kontrolliert sich das Werkzeug selbst |

Zur zweiten Zeile der ehrliche Stand: Das Schloss ist **selbstbezüglich** –
`integrity_guard.py` entscheidet, was es schützt, und liegt nicht selbst drin.
Das ist kein neuer Befund (er besteht seit 12.08.2026), aber er gehört benannt,
solange die Rede darauf kommt: Kette (`prev_sha256`, `files_sha256`) und Akten
in `data/integrity_history.jsonl` machen den Austausch *sichtbar*, nicht
*unmöglich*.

**Wo die Akten liegen, steht hier, weil es beim nächsten Mal zählt.** Die
Zeichnung schreibt an drei Orte, und sie sind nicht gleich wert:
`data/integrity_lock.json` trägt das Fenster der letzten **12** Signaturen
(`audit`, mit `art`, `head`, `geaendert`, Herkunft je Datei) – die beiden
`--add`-Vorgänge von heute stehen dort, rotieren aber nach zwölf weiteren
Signaturen heraus. `data/integrity_history.jsonl` ist append-only und
**proportional**: eine Zeile je `set-current` (modus, Klassen-Zählung, geänderte
Dateien) – `--add` schreibt dort nicht hin. Dauerhaft ist der Vorgang deshalb
über die einzige Stelle, die nichts vergisst: `git log -- data/integrity_lock.json`,
denn der Lock ist versioniert. Wer also später fragen will, wer eine Datei
unter Schloss gebracht hat und mit welcher Begründung, sucht im Commit, nicht im
Fenster.

**Folge für #998** (GSC-Heilung, am 01.11.2026 offen): der Zweig zeichnet den
Lock selbst neu (13:09 UTC, head `8dbb3b3`, 50 Dateien). Nach § G1 auf `main`
sind es 52 Dateien – wegen `merge=binary` gibt das einen bewussten Konflikt
statt eines Zusammenschnitts (#346-Regel). Auflösung auf #998: Lock-Fassung von
`main` nehmen, dann `python3 scripts/integrity_guard.py --heal`; die 50er-Fassung
würde die beiden neuen Siegel-Einträge still zurücknehmen.

### G3 · Was schon geregelt ist (kein Auftrag)

### G4 · Abgeschlossene Betreiber-Entscheidungen aus dem Skill-Umbau

| Punkt | Entscheidung und Stand |
|---|---|
| Lizenzlose / unfreie Fremd-Skills | `web-design-guidelines` (ohne Lizenz) über `npx -y skills@1.7.4 remove` entfernt und durch hausgemachte `ff-oberflaeche/references/web-richtlinien.md` ersetzt; `xlsx`/`pdf`/`docx` wegen restriktiver Sonderklausel abgelehnt; K6 erzwingt Freigabe (`MIT`/`Apache-2.0`) oder befristete Ausnahme samt Volltext |
| Siegel über Wachen & Registern | alle vier Dateien in `SIEGEL_PFLICHT` (`skills_vertrag.py`, `skill_lizenzen.json`, `skills_portfolio.py`, `skill_portfolio.yaml`) unter `FEST` gezeichnet (55 Kerndateien); K8 = 0 Warnungen |
| Eigener Gate-Schritt | `Skill-Vertrag` läuft als eigener Schritt in `.github/workflows/link-check.yml` vor dem Hugo-Bau-Vertrag sowie über `GUARDS` (C6) in `governance_contract.py --quick` |
| Schutz repo-eigener Ergänzungen | deutsche Lektorats-Ausgabe aus dem Fremd-Ordner nach `.claude/skills/ff-lektorat/` überführt und in `data/skill_ergaenzungen.json` verankert (K10); `ff-*` im `skills-lock.json` bleibt durch K4 verboten |
| Beschreibungs-Budget | K9 deckelt die Vorladelast aller Skill-Beschreibungen hart auf `56,0 KB`; Themen-Skills stehen zusätzlich unter P1–P7 in `scripts/skills_portfolio.py` |

---

## H. Agentur-Entscheidung & Betriebsfreigabe (Stand 23.11.2026)

Konsolidierte Betreiber-Festlegung für die verbliebenen externen Einrichtungsschritte (Blöcke A, B, C) samt Go/No-Go-Regeln und bewussten Scope-Cuts. Alle quellen- und repo-seitigen Voraussetzungen sind bereits umgesetzt und per Test belegt.

### H1 · WAF Skip-Regel für Sitemap & Feeds (#1279 / #1280)

- **Entscheidung:** Globales Cloudflare Bot Fight Mode bleibt **AN**; stattdessen wird genau eine schmale Custom-WAF-Skip-Regel `FF Allow Sitemap and Feeds` angelegt (vollständiger Ausdruck und Prüfbefehle in `cloudflare/edge-schutz.md`, Abschnitt 7 / A1c).
- **Ausdruck:** `(http.request.method eq "GET" and http.request.uri.path in {"/sitemap.xml" "/robots.txt" "/index.xml"})` → **Skip** (Super Bot Fight Mode / Bot Fight Mode / Managed Rules), **vor** allgemeinen Rate-Limit-/Bot-Regeln einsortieren.
- **Nachweis:** `curl -sI -A "Googlebot/2.1 (+http://www.google.com/bot.html)" https://franksfinanzcheck.de/sitemap.xml` muss HTTP `200` und `content-type: application/xml` ohne `cf-mitigated: challenge` liefern; anschließend `GSC-Abdeckung` manuell anstoßen und `#1279`/`#1280` erst nach grünem Lauf schließen.

### H2 · Block A — Reihenfolge & Newsletter Go/No-Go

| Reihenfolge | Schritt | Status / Nachweis |
|---|---|---|
| 1 | WAF Skip-Regel `FF Allow Sitemap and Feeds` (#1279/#1280) | Cloudflare Dashboard → `curl` HTTP `200` + `GSC-Abdeckung` grün |
| 2 | Edge-Header & Proxy (`npm run edge:freigabe:apply`) | `content/datenschutz/index.md` (**B7**) ist im Repo **bereits umgestellt** (`npm run edge:b7` Exit 0) |
| 3 | Environment `cloudflare-produktion` absichern + Secrets (`CF_WORKERS_DEPLOY_TOKEN`, `CLOUDFLARE_ACCOUNT_ID`) + `newsletter-worker` deployen (#1235) | `npm run worker:environment` Exit 0 → `Deploy-Zugang prüfen` → `Cloudflare-Worker deployen` → `Sicherheits-Wache` Live-Job grün |
| 4 | KV Offsite-Backup E8 → E1–E6 (`npm run backup:einrichten`, #1283/#1284) | `CLOUDFLARE_API_TOKEN` + `KV_BACKUP_PUBLIC_KEY` (age) + `KV_BACKUP_R2_*` → `KV-Offsite-Backup` grün |
| 5 | **Newsletter-Versand Go/No-Go** | **NO-GO** solange `#1235` oder `#1283/#1284` rot; sofort **GO** nach erfolgreichem Abschluss von Schritt 3 + 4 |

### H3 · Block B — Rechtsfristen (fällig 29.11.2026) & 0-€-API-Zugänge (Regel T1)

- **Rechtsfristen (`#1232` `dpf-zertifizierung-pruefen`, `#1233` `affiliate-partnerbedingungen`, `#1234` `rechtslage-screening`):** Niemals nur das Issue manuell schließen — stets den Workflow `Fristen-Check (Recht)` auf `main` mit `erledigt=<id>` ausführen, damit der Fristenzustand im Register sauber fortgeschrieben wird.
- **KI-Betrieb konsequent bei 0 € (Regel T1, `data/ki_transportweg.yaml`):** Kein Pay-as-you-go und keine Kreditkarte nötig. Alle KI-Workflows (`content-engine-v2.yml`, `content-reserve.yml`, `faktenfrische.yml`, `ki-redaktion.yml`, `endredaktion.yml`, `poppy-werkbank.yml`, `redaktions-standard-bestand.yml`, `saisonaler-hero-refresh.yml`) und Python-Rufer nutzen durchgängig die **4-stufige Gratis-Kette** (`GROQ_API_KEY` → `NVIDIA_API_KEY` über `build.nvidia.com` ohne Karte → `CLOUDFLARE_API_TOKEN` + `CLOUDFLARE_ACCOUNT_ID` Workers AI → `GEMINI_API_KEY` Free-Tier).
  - **Empfehlung bei Free-Tier-Spitzen (`#1191`):** Kostenlosen `NVIDIA_API_KEY` + Cloudflare Workers AI als GitHub-Secrets ergänzen und bei Bedarf Artikelzahl je Lauf drosseln statt auf bezahlte Tarife umzustellen.
  - **Agent Reach & Claude:** Agent Reach (`scripts/agent_reach_research.py`) arbeitet rein lesend für **0 € ohne LLM-Key** (RSS/Jina/yt-dlp/gh). Eine automatische Claude-API-Anbindung existiert bewusst nicht (Regel T1 / keine kostenlose Anthropic-API); manuelle Auswertung erzeugter Recherche-Briefs (`data/research/`) in `claude.ai` (Free) bleibt jederzeit möglich.
  - **Einordnung `#1230` (Content-Reserve):** War kein API-Limit, sondern ein Code-/Artefakt-Fehler (`frontmatter_wache.py` Scanner-Kürzung + doppelter Header in `data/faktenfrische_befunde_1072.yaml`), im Repo behoben und per Regressionstest gesichert.
- **Weitere kostenlose Zugänge:** Kostenlosen `PSI_API_KEY` als Secret hinterlegen (`#1152`); `PINTEREST_ACCESS_TOKEN` erneuern.

### H4 · Bewusste Scope-Cuts (zurückgestellt bis Q1/2027)

- **KV-Backup D1 (Verteiler-Prüfung) & E7 (Wiederherstellungsübung):** Optional nach E1–E6, bewusst auf Q1/2027 verschoben.
- **YMYL-Siegel `kfz-versicherung`:** Bleibt bis zur regulären Q1/2027-Quartalsprüfung unangetastet; keine kosmetischen Eingriffe am gesperrten Artikel.
- **Fachbefund-Triage (`BEFUND-AKTE.md`):** Welle 1 (eskalierte Live-Befunde `>= 21 Tage`) im Repo vollständig abgearbeitet; Welle 2 (verbleibende Live-Seiten) in Folge-Sprints; Welle 3 (Entwürfe) erst bedarfsweise vor Veröffentlichung.

