# n8n-Host-Upgrade: 3.6.2 → 3.7.4 (PR #1786)

<!-- n8n-upgrade-marker: von=3.6.2 nach=3.7.4 pr=1786 -->

> **Status: Quellstand aktualisiert · Host-Abnahme per Skript prüfbar.**
> Der Tag in `docker-compose.yml` ist **keine** laufende Aktualisierung.
> Dieses Repo hat keinen Zugriff auf den Host und führt keine
> Datenbankmigration aus. Erst der Ablauf in Abschnitt 4 macht aus dem
> Quellstand eine laufende Installation der Version 3.7.4; die Abnahme ist
> dabei kein Freitext: Der Befehl auf dem Host
> (`bash tools/n8n/abschalten.sh --abnahme`, Schritt 6, Exit 0/1) schreibt
> eine JSON-Evidenz ohne Secrets nach `data/n8n_abnahmen/`, die
> mitcommittet wird. Zwei Wachen teilen sich die Pflicht: Die
> Schutz-Wache (Quell-CI) prüft die **Integrität** der Evidenz hart —
> ungültige, unvollständige oder durchgefallene Evidenz ist ein Befund;
> bloß fehlende oder veraltete Evidenz ist dort eine Warnung und harter
> Alarm im eigenen Tageslauf der n8n-Abnahme-Wache
> (`python3 scripts/n8n_schutz_wache.py --abnahme`), dessen Rot über
> alert-on-failure als Issue ankommt. Ohne Evidenz gilt die Abnahme als
> nicht erfolgt, und das Repo behauptet sie nicht als erfolgt — der
> Tageslauf meldet sich täglich, bis sie vorliegt.
> `n8n_data` enthält Zugangsdaten: Backups nie ins Repo, nie in
> GitHub-Artefakte laden.

## 1. Versions- und Herkunftsnachweis

| | |
|---|---|
| **Von** (bisher gepinnt) | `n8nio/n8n:3.6.2` — Release `n8n@3.6.2`, veröffentlicht am 14.12.2026 |
| **Nach** (neu gepinnt) | `n8nio/n8n:3.7.4` — Release `n8n@3.7.4`, veröffentlicht am 18.12.2026 |
| **Sprung** | Minor 3.6 → 3.7 zzgl. Patches 3.7.1–3.7.4; die Major-Version bleibt 3 |
| **Upstream-Diff** | [3.6.2 … 3.7.4](https://github.com/n8n-io/n8n/compare/n8n@3.6.2...n8n@3.7.4) · [Release 3.7.4](https://github.com/n8n-io/n8n/releases/tag/n8n%403.7.4) |
| **Auslöser** | Dependabot-PR #1786 (`docker-compose`, Verzeichnis `/tools/n8n`, 7 Tage Cooldown) |
| **Image-Laufzeit** | Mit 3.7.4 liefert das Docker-Image Node.js 26.15.1 aus (Upstream-Release-Note zu `n8n@3.7.4`) |
| **Gepflegt in** | Ausschließlich der `image:`-Tag in `docker-compose.yml` (Single Source of Truth, siehe Abschnitt 7) |

## 2. Bewertung

- 3.7.0 (15.12.2026) ist ein Feature-Minor, 3.7.1–3.7.4 sind Bugfix-Releases;
  3.7.4 selbst enthält nur eine Korrektur am Formstack-Trigger (Webhook-Handshake).
- In den Release-Notes zu 3.7.0–3.7.4 (geprüft am 28.12.2026) steht **kein**
  Hinweis auf einen Breaking Change oder eine erforderliche Datenmigration.
  Das ist eine Aussage über veröffentlichte Hinweise, keine
  Kompatibilitätsgarantie: n8n kann Datenbank-Migrationen auch in
  Minor-Releases ausführen. Deshalb bleiben Backup (Abschnitt 4, Schritt 3)
  und Rollback-Paar (Abschnitt 5) unverändert Pflicht.
- Für diesen Stack relevant: Keine der Änderungen betrifft den
  Webhook-Empfang, die Header-Auth, die Whisper-Bridge oder die gesperrten
  Knoten (`executeCommand`, `localFileTrigger`, `ssh`). Der Test-Webhook und
  der Zustand der Workflows werden in Schritt 6 trotzdem verifiziert.

## 3. Voraussetzungen (Go / No-Go)

| # | Bedingung | Prüfmethode | Erfüllt? |
|---|---|---|---|
| 1 | Wartungsfenster angekündigt, keine laufenden Ausführungen | UI / `docker compose ps` | ☐ |
| 2 | Compose-Datei syntaktisch gültig, `.env` und `N8N_WEBHOOK_TOKEN` vorhanden | `docker compose ... config --quiet` (Exit 0) | ☐ |
| 3 | Verifiziertes Pre-Upgrade-Backup inkl. Rückleseprobe, **außerhalb** des Repos | Schritt 3 durchgeführt | ☐ |
| 4 | Image der Zielversion gezogen, Digest notiert | `docker images --digests n8nio/n8n` | ☐ |
| 5 | Keine produktiven Workflows aktiv bzw. Aktivierung geplant | Schritt 1 (`--pruefen`) | ☐ |

**Ohne prüfbares Backup (Nr. 3) gilt: No-Go.** Nicht „trotzdem“ fortfahren.

## 4. Ablauf am Host

Alle Befehle auf dem n8n-Host ausführen; `docker compose` jeweils mit
`-f tools/n8n/docker-compose.yml` aus der Repo-Wurzel aufrufen (benötigt die
lokale `.env` inkl. `N8N_WEBHOOK_TOKEN`).

1. **Vorbereitung & Ist-Zustand.** Repo-Stand holen (`git pull`).
   `docker compose -f tools/n8n/docker-compose.yml config --quiet` aus der
   Repo-Wurzel prüfen. `bash tools/n8n/abschalten.sh --pruefen` ausführen und
   Ergebnis notieren: gepinntes Image (muss `n8nio/n8n:3.7.4` zeigen),
   laufendes Container-Image, aktive Workflows, lauschende Ports.
   Laufende Ausführungen abwarten, bis keine mehr läuft.
2. **Workflows deaktivieren.** Aktive Workflows vor dem Backup deaktivieren
   (UI oder `n8n update:workflow --all --active=false` im Container).
   Workflows in `tools/n8n/workflows/` sind seit dem Sicherheitsaudit
   (14.10.2026, H-06) im Repo auf deaktiviert gestellt — nichts blind aktivieren.
3. **Backup (No-Go-Grenze).** `docker compose stop n8n` ausführen, **dann**
   eine vollständige verschlüsselte Sicherung der n8n-Daten (Datenbank,
   Verschlüsselungsschlüssel und `.env`) an einen Ort **außerhalb** des Repos
   erstellen und eine Rückleseprobe durchführen. Keine Kopie einer gerade
   schreibenden SQLite-Datenbank. Für externe Datenbanken stattdessen deren
   konsistenten Dump erstellen und die Wiederherstellung testen.
4. **Image ziehen & Herkunft sichern.** Image der Zielversion ziehen
   (`n8nio/n8n:3.7.4`), Herkunft/Version prüfen und den Digest notieren
   (für Abschnitt 6); auf dem Host den Tag bei Bedarf per Digest fixieren.
5. **Start.** `docker compose up -d n8n`. Status und Logs kontrollieren
   (`docker compose ps`, `docker compose logs --tail=50 n8n`). Das laufende
   Image muss die Zielversion zeigen:
   `docker inspect --format '{{.Config.Image}}' ff-n8n-automation`
   → `n8nio/n8n:3.7.4`. UI nur über den authentifizierten Tunnel öffnen;
   die Ports müssen auf `127.0.0.1` bleiben.
6. **Verifikation & Abnahme-Check.** Zuerst den ausführbaren Abnahme-Check
   ausführen: `bash tools/n8n/abschalten.sh --abnahme`. Er ist nur dann
   bestanden (Exit 0), wenn das laufende Container-Image exakt dem gepinnten
   Stand entspricht, der Whisper-Healthcheck `healthy` meldet und keine
   öffentlichen Ports lauschen; aktive Workflows werden gemeldet und sind
   vor der Abnahme zu bestätigen. Bei Exit 1: Befunde beheben, Check
   wiederholen. Den Webhook-Nachweis automatisiert dieselbe Ausführung,
   wenn `ABNAHME_WEBHOOK_URL` auf einen Test-Endpunkt ohne
   Produktivwirkung zeigt (z. B. n8n-Test-Webhook eines harmlosen
   Test-Workflows): Ohne Secret muss die Auth mit 401/403 abweisen, mit
   dem Secret aus der lokalen `.env` muss der Aufruf durchgelassen werden
   — das Token landet nie in der Evidenz. Ohne gesetzte URL bleibt der
   Nachweis manuell: Test-Webhook **mit** Header-Authentifizierung
   auslösen (Erfolg) und denselben Aufruf **ohne** Secret wiederholen
   (muss abgewiesen werden). Einen deaktivierten Workflow sichten; keine
   produktiven Workflows aktivieren.
   (`--pruefen` bleibt der reine Zustandsbericht ohne Bewertung.)
7. **Abnahme.** Die vom Skript geschriebene JSON-Evidenz
   (`data/n8n_abnahmen/n8n-<version>-<zeitstempel>.json`, ohne Secrets)
   committen (oder vom Host-Timer erledigen lassen, nächster Absatz)
   — sie ist der Abnahmenachweis für die Schutz-Wache und ersetzt das
   handschriftliche Protokoll als Nachweis (Abschnitt 6 bleibt die
   Ablage für Host-/Backup-Details außerhalb des Repos). Erst wenn die
   Schutz-Wache eine gültige Bestanden-Evidenz zum Ziel-Pin sieht, gilt
   die Zielversion als eingeführt.

**Dauerbetrieb ohne Handlauf (optional, einmalig einrichten).** Wer
nicht bei jedem Pin-Wechsel von Hand abnehmen will, installiert den
Host-Timer aus `tools/n8n/host/` (systemd-Units + Runner-Skript): Er
führt `--abnahme` täglich aus und schreibt die Evidenz. Mit
`ABNAHME_PUSH=1` in `/etc/franksfinanzcheck/n8n-abnahme.env` (plus
Deploy-Key mit Schreibrecht auf einem dafür dedizierten Clone)
committet und pusht er *bestandene* Evidenzen automatisch;
durchgefallene bleiben lokal im Journal
(`journalctl -u n8n-abnahme`), statt nächtliche Fehl-Commits zu
erzeugen — die GitHub-Tageswache alarmiert über die dann
fehlende/veraltete Evidenz ohnehin. Einrichtung: Units nach
`/etc/systemd/system/` kopieren, Clone-Pfad in `WorkingDirectory` und
`ExecStart` anpassen, dann
`systemctl daemon-reload && systemctl enable --now n8n-abnahme.timer`;
`systemctl start n8n-abnahme.service` führt die erste Abnahme sofort
aus. Bis der Timer eingerichtet ist (oder der Handlauf oben läuft),
alarmiert die GitHub-Tageswache täglich — sie ist die Kontrolle, dass
keine Abnahme vergessen wird, nicht der Ersatz für sie.

## 5. Rollback

Bei Fehlern in Schritt 5/6: Dienst stoppen. **Nicht** einfach nur das Image
zurückdrehen — Datenbankmigrationen können inkompatibel sein. Vorherigen
Image-Stand **und** das verifizierte Pre-Upgrade-Backup als Paar
wiederherstellen:

1. Aktuelle Daten gesondert sichern (damit nichts unbemerkt verloren geht).
2. Host-Checkout des Repos auf den vorherigen Stand zurücksetzen
   (`git revert` des Bump-Merges, Image danach `n8nio/n8n:3.6.2`) — oder das
   Image auf dem Host äquivalent auf den vorherigen Tag/Digest fixieren.
3. Pre-Upgrade-Backup wiederherstellen, Dienst starten.
4. Verifikation aus Schritt 6 vollständig wiederholen.

## 6. Abnahmeprotokoll

Vom Operator ausfüllen und **außerhalb des Repos** ablegen (enthält Host- und
Pfadangaben, keine Secrets):

| Feld | Eintrag |
|---|---|
| Datum / Uhrzeit (UTC) | |
| Host | |
| Operator | |
| Image-Digest der Zielversion (Schritt 4) | |
| Backup-Pfad + Rückleseprobe erfolgreich | ☐ ja |
| Laufendes Image == `n8nio/n8n:3.7.4` (Schritt 5) | ☐ ja |
| Ports nur auf `127.0.0.1` (Schritt 6) | ☐ ja |
| `--abnahme`-Check mit Exit 0 bestanden (Schritt 6) | ☐ ja |
| Evidenz-JSON nach `data/n8n_abnahmen/` geschrieben und committet | ☐ ja |
| Test-Webhook mit Secret ausgelöst, ohne Secret abgewiesen | ☐ ja |
| Keine produktiven Workflows blind aktiviert | ☐ ja |
| **Ergebnis** | ☐ Abnahme &nbsp;&nbsp; ☐ Rollback (Abschnitt 5) |

## 7. Dauerhaftigkeit — warum diese Doku nicht wieder veraltet

Frühere Fassungen dieser Datei und `tools/n8n/abschalten.sh` nannten einen
hartcodierten Altstand als Soll-Stand, der beim Sprung auf 3.x still
falsch wurde. Vier Regeln verhindern das dauerhaft:

1. **Eine Pflegestelle.** Die n8n-Version wird ausschließlich über den
   `image:`-Tag in `docker-compose.yml` gepflegt. Dependabot bumpt nur dort.
2. **Keine Zweitangabe im Skript.** `tools/n8n/abschalten.sh` liest die
   Version zur Laufzeit aus der Compose-Datei (`IMAGE_VERSION`) und validiert,
   dass ein fester Tag vorliegt — es behauptet keinen eigenen Stand.
3. **Maschinenlesbarer Marker + Wache.** Diese Datei trägt oben
   (`n8n-upgrade-marker: von=… nach=…`) das Upgrade-Paar. Die
   `scripts/n8n_schutz_wache.py` (CI-Lauf „Sicherheits-Wache“) ist rot, wenn
   das Marker-Ziel vom Compose-Tag abweicht, der Marker fehlt oder
   `abschalten.sh` eine feste Version nennen würde. Beim nächsten Bump also:
   nur Marker, Tabelle in Abschnitt 1 und den Rollback-Tag in Abschnitt 5
   aktualisieren — der rote Lauf erinnert sonst daran.
4. **Ausführbare statt behaupteter Abnahme.** Schritt 6 ist ein
   Ein-Kommando-Check (`abschalten.sh --abnahme`, Exit 0/1), kein
   Freitext-Versprechen. Der Check schreibt eine JSON-Evidenz ohne
   Secrets. Die Pflicht ist zweigeteilt: Die Schutz-Wache (Quell-CI)
   prüft die Integrität hart — ungültige, unvollständige, inkonsistente
   oder durchgefallene Evidenz ist ein Befund; ein Pin-Wechsel macht
   alte Evidenz inhaltlich veraltet. Die Existenz einer gültigen
   Bestanden-Evidenz zum aktuellen Pin (oder ihr Veralten) alarmiert
   dagegen der eigene Tageslauf der n8n-Abnahme-Wache
   (`n8n_schutz_wache.py --abnahme`, 06:17 UTC und auf Zuruf) — dessen
   Rot über alert-on-failure anspringt. So ist kein Warten auf einen
   fremden PR nötig, um den offenen Punkt zu sehen, und die Quell-CI
   bleibt frei von Dauer-Rot für einen externen Betriebszustand. Auf
   dem Host schließt der optionale Abnahme-Timer (`tools/n8n/host/`,
   Abschnitt 4) die Evidenz-Erzeugung dauerhaft in den Betrieb ein.
   Historische Dokumente, die einen alten n8n-Stand nennen, müssen ihn
   als abgelöst kennzeichnen und hierher verweisen — auch das prüft die
   Schutz-Wache.

Frühere Sprünge (2.43.5 → 2.44.3, Oktober 2026) sind in der Git-Historie
nachvollziehbar und werden hier bewusst nicht fortgeschrieben.

Die CI prüft YAML, Abhängigkeitspins und Sicherheit; ein echter
Migrationstest benötigt Host, Secrets und Backup. Bis zur Host-Abnahme ist
nur der Quellstand aktualisiert, nicht die laufende Installation.
