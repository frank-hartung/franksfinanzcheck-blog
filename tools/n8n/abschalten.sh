#!/usr/bin/env bash
# ============================================================
#  n8n SICHER ABSCHALTEN – Sicherheitsaudit 14.10.2026 (H-06, N-11)
#
#  Läuft AUF DEM n8n-RECHNER (dort, wo `docker compose` den Stack
#  ff-n8n-automation / ff-whisper-api betreibt). Ein Befehl:
#
#      bash tools/n8n/abschalten.sh            # Workflows aus + gehärtet neu starten
#      bash tools/n8n/abschalten.sh --stoppen  # zusätzlich n8n + Whisper ganz stoppen
#      bash tools/n8n/abschalten.sh --pruefen  # nur Zustand anzeigen, nichts ändern
#      bash tools/n8n/abschalten.sh --abnahme  # Abnahme-Check nach Host-Upgrade
#                                              # (UPGRADE.md Schritt 6, Exit 0/1)
#
#  Was das Skript tut (idempotent, bricht bei Fehlern laut ab):
#    1. Sicherung aller Workflows (verschlüsselt im n8n-Volume, nicht im Repo)
#    2. ALLE Workflows deaktivieren (n8n-CLI im Container)
#    3. Prüfen, dass kein Workflow mehr aktiv ist
#    4. Container mit der gehärteten docker-compose.yml neu erstellen:
#       Ports nur 127.0.0.1, Image in der fest gepinnten Fassung aus
#       docker-compose.yml (Version wird zur Laufzeit ausgelesen – keine
#       hartcodierte Zweitangabe), Execute-Command gesperrt, Repo nur lesend
#    5. Prüfen, dass 5678/8765 nicht mehr von außen lauschen
#    6. Nächste Schritte ausgeben (Token-Rotation)
# ============================================================
set -euo pipefail

MODUS="${1:-}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CONTAINER="${N8N_CONTAINER:-ff-n8n-automation}"
WHISPER_CONTAINER="${WHISPER_CONTAINER:-ff-whisper-api}"
STEMPEL="$(date -u +%Y%m%d-%H%M%S)"

rot()  { printf '\033[31m%s\033[0m\n' "$*"; }
gruen(){ printf '\033[32m%s\033[0m\n' "$*"; }
gelb() { printf '\033[33m%s\033[0m\n' "$*"; }

# Die einzige gepflegte n8n-Version ist der Image-Tag in docker-compose.yml.
# Sie wird hier ausgelesen statt dupliziert: Eine hartcodierte Zweitangabe
# wäre beim nächsten Dependabot-Bump still falsch – genau das war der Zustand,
# den die Doku-Aktualisierung am 28.12.2026 behoben hat.
# Die Schutz-Wache (scripts/n8n_schutz_wache.py) verbietet hartcodierte
# Versionsangaben in dieser Datei, damit der Zustand nicht zurückkehrt.
COMPOSE_DATEI="$SCRIPT_DIR/docker-compose.yml"
[ -f "$COMPOSE_DATEI" ] || { rot "docker-compose.yml fehlt – erst 'git pull' im Repo."; exit 2; }
IMAGE_VERSION="$(grep -E 'image:[[:space:]]*"?n8nio/n8n:' "$COMPOSE_DATEI" 2>/dev/null | head -n 1 | sed -E 's/.*n8nio\/n8n:([^"[:space:]#]+).*/\1/' || true)"
if ! printf '%s' "$IMAGE_VERSION" | grep -Eq '^[0-9]+\.[0-9]+\.[0-9]+$'; then
  rot "Image-Tag in docker-compose.yml nicht als feste Version erkannt (gefunden: '${IMAGE_VERSION:-leer}') – bitte festen Tag setzen (kein :latest)."
  exit 2
fi

command -v docker >/dev/null 2>&1 || { rot "docker fehlt – bitte auf dem n8n-Rechner ausführen."; exit 2; }
if docker compose version >/dev/null 2>&1; then DC=(docker compose); elif command -v docker-compose >/dev/null 2>&1; then DC=(docker-compose); else rot "docker compose fehlt."; exit 2; fi

laeuft() { docker ps --format '{{.Names}}' | grep -qx "$CONTAINER"; }
n8n_cli() { docker exec -u node "$CONTAINER" n8n "$@"; }

aktive_workflows() {
  # n8n-CLI: list:workflow --active=true gibt "id|name" je Zeile aus
  # (Ausgabeformat im gepinnten Image verifiziert; die Regex bleibt tolerant).
  n8n_cli list:workflow --active=true 2>/dev/null | grep -E '^[A-Za-z0-9]+\|' || true
}

ports_zeigen() {
  if command -v ss >/dev/null 2>&1; then
    ss -ltn 2>/dev/null | awk 'NR==1 || /:5678 |:8765 /'
  else
    docker ps --format '{{.Names}}\t{{.Ports}}' | grep -E "ff-n8n|ff-whisper" || true
  fi
}

oeffentlich_lauschend() {
  # true, wenn 5678/8765 auf 0.0.0.0/:: lauschen
  if command -v ss >/dev/null 2>&1; then
    ss -ltn 2>/dev/null | awk '{print $4}' | grep -Eq '^(0\.0\.0\.0|\[::\]|\*):(5678|8765)$'
  else
    docker ps --format '{{.Ports}}' | grep -Eq '0\.0\.0\.0:(5678|8765)|:::(5678|8765)'
  fi
}

echo "== n8n-Abschaltung (Audit H-06) – $(date) =="

if [ "$MODUS" = "--pruefen" ]; then
  echo "Gepinntes Image (docker-compose.yml): n8nio/n8n:$IMAGE_VERSION"
  if laeuft; then
    echo "Laufendes Container-Image: $(docker inspect --format '{{.Config.Image}}' "$CONTAINER" 2>/dev/null || echo unbekannt)"
    echo "Container $CONTAINER läuft."
    echo "Aktive Workflows:"; aktive_workflows | sed 's/^/  /'
  else
    echo "Container $CONTAINER läuft nicht."
  fi
  echo "Lauschende Ports:"; ports_zeigen
  if oeffentlich_lauschend; then rot "⚠ 5678/8765 lauschen öffentlich!"; exit 1; fi
  gruen "Keine öffentlich lauschenden n8n/Whisper-Ports."
  exit 0
fi

if [ "$MODUS" = "--abnahme" ]; then
  # Abnahme nach dem Host-Upgrade (UPGRADE.md Schritt 6) als ausführbarer
  # Ein-Kommando-Check statt nur Checkliste. Exit wie die Wachen im Repo:
  # 0 = bestanden · 1 = Befund. (Docker fehlt -> weiter oben Exit 2.)
  # Der Lauf schreibt eine Evidenz-JSON ohne Secrets nach
  # data/n8n_abnahmen/ (ABNAHME_PROTOKOLL setzt den Pfad, "0" = aus) – die
  # Schutz-Wache verlangt diese Datei je gepinntem Stand; ohne sie gilt die
  # Abnahme als nicht erfolgt. Der Webhook-Nachweis wird nur mit explizit
  # gesetztem ABNAHME_WEBHOOK_URL automatisiert (Test-Endpunkt ohne
  # Produktivwirkung!) und bleibt sonst der manuelle Schritt 6 im Runbook.
  fehler=0
  LAUFENDES_IMAGE="unbekannt"
  IMAGE_DIGEST="unbekannt"
  AKTIVE=""
  C_IMAGE="fehler:nicht_geprueft"
  C_WORKFLOWS="fehler:nicht_geprueft"
  C_WHISPER="fehler:nicht_geprueft"
  C_PORTS="fehler:nicht_geprueft"
  C_PROBE_OHNE="nicht_konfiguriert"
  C_PROBE_MIT="nicht_konfiguriert"
  echo "Gepinntes Image (docker-compose.yml): n8nio/n8n:$IMAGE_VERSION"
  if laeuft; then
    LAUFENDES_IMAGE="$(docker inspect --format '{{.Config.Image}}' "$CONTAINER" 2>/dev/null || echo unbekannt)"
    IMAGE_DIGEST="$(docker inspect --format '{{.Image}}' "$CONTAINER" 2>/dev/null || echo unbekannt)"
    echo "Laufendes Container-Image: $LAUFENDES_IMAGE"
    if [ "$LAUFENDES_IMAGE" = "n8nio/n8n:$IMAGE_VERSION" ]; then
      gruen "   ✔ Laufendes Image entspricht dem gepinnten Stand."
      C_IMAGE="bestanden"
    else
      rot "   ✖ Laufendes Image ($LAUFENDES_IMAGE) != gepinnt (n8nio/n8n:$IMAGE_VERSION) – Host-Stand prüfen ('git pull' + 'docker compose up -d n8n')."
      fehler=1; C_IMAGE="fehler:bild_abweichung"
    fi
    AKTIVE="$(aktive_workflows)"
    if [ -n "$AKTIVE" ]; then
      gelb "   ⚠ Aktive Workflows – vor der Abnahme bestätigen, dass keiner produktiv sein soll:"
      echo "$AKTIVE" | sed 's/^/     /'
      C_WORKFLOWS="warnung:aktiv"
    else
      gruen "   ✔ Keine Workflows aktiv."
      C_WORKFLOWS="bestanden"
    fi
  else
    rot "   ✖ Container $CONTAINER läuft nicht – zuerst UPGRADE.md Schritt 5 ausführen."
    fehler=1
  fi
  WHISPER_STATUS="$(docker inspect --format '{{.State.Health.Status}}' "$WHISPER_CONTAINER" 2>/dev/null || echo unbekannt)"
  case "$WHISPER_STATUS" in
    healthy) gruen "   ✔ Whisper-Healthcheck: healthy."; C_WHISPER="bestanden" ;;
    unbekannt) gelb "   ⚠ Whisper-Healthstatus unbekannt – 'docker compose ps' prüfen."; C_WHISPER="warnung:unbekannt" ;;
    *) rot "   ✖ Whisper-Healthcheck: $WHISPER_STATUS – Logs in UPGRADE.md Schritt 5 prüfen."; fehler=1; C_WHISPER="fehler:$WHISPER_STATUS" ;;
  esac
  echo "Lauschende Ports:"; ports_zeigen
  if oeffentlich_lauschend; then
    rot "   ✖ 5678/8765 lauschen öffentlich!"; fehler=1; C_PORTS="fehler:oeffentlich"
  else
    gruen "   ✔ Keine öffentlich lauschenden n8n/Whisper-Ports."
    C_PORTS="bestanden"
  fi
  # Webhook-Nachweis: ohne Secret muss die Auth abweisen (401/403), mit
  # Secret muss sie durchlassen (alles außer 401/403/404/000). Das Token
  # kommt aus der lokalen .env und landet nie in der Evidenz.
  if [ -n "${ABNAHME_WEBHOOK_URL:-}" ] && command -v curl >/dev/null 2>&1; then
    WEBHOOK_TOKEN="$(grep -E '^N8N_WEBHOOK_TOKEN=' "$SCRIPT_DIR/.env" 2>/dev/null | head -n 1 | cut -d= -f2- || true)"
    CODE_OHNE="$(curl -s -o /dev/null -w '%{http_code}' --max-time 10 -X POST -H 'Content-Type: application/json' -d '{}' "$ABNAHME_WEBHOOK_URL" 2>/dev/null || echo 000)"
    case "$CODE_OHNE" in
      401|403) gruen "   ✔ Webhook ohne Secret abgewiesen (HTTP $CODE_OHNE)."; C_PROBE_OHNE="bestanden" ;;
      *) rot "   ✖ Webhook ohne Secret NICHT abgewiesen (HTTP $CODE_OHNE) – Header-Auth prüfen!"; fehler=1; C_PROBE_OHNE="fehler:HTTP_$CODE_OHNE" ;;
    esac
    if [ -n "$WEBHOOK_TOKEN" ]; then
      CODE_MIT="$(curl -s -o /dev/null -w '%{http_code}' --max-time 10 -X POST -H 'Content-Type: application/json' -H "X-Webhook-Secret: $WEBHOOK_TOKEN" -d '{}' "$ABNAHME_WEBHOOK_URL" 2>/dev/null || echo 000)"
      case "$CODE_MIT" in
        401|403|404|000) rot "   ✖ Webhook mit Secret nicht akzeptiert (HTTP $CODE_MIT) – Secret/Test-URL prüfen."; fehler=1; C_PROBE_MIT="fehler:HTTP_$CODE_MIT" ;;
        *) gruen "   ✔ Webhook mit Secret akzeptiert (HTTP $CODE_MIT)."; C_PROBE_MIT="bestanden" ;;
      esac
    else
      rot "   ✖ Kein N8N_WEBHOOK_TOKEN in der lokalen .env – Probe mit Secret nicht möglich."
      fehler=1; C_PROBE_MIT="fehler:kein_token"
    fi
  else
    gelb "   ⚠ Webhook-Probe nicht automatisiert (ABNAHME_WEBHOOK_URL fehlt) – manueller Nachweis nach UPGRADE.md Schritt 6 nötig."
  fi
  # Evidenz-JSON schreiben (ohne Secrets). String-Werte werden minimal
  # escaped; die Datei darf committet werden.
  json_escape() { printf '%s' "$1" | tr '\n\r\t' '   ' | sed -e 's/\\/\\\\/g' -e 's/"/\\"/g'; }
  ABNAHME_DATEI="${ABNAHME_PROTOKOLL:-$SCRIPT_DIR/../../data/n8n_abnahmen/n8n-$IMAGE_VERSION-$(date -u +%Y%m%d-%H%M%S).json}"
  if [ "$fehler" = "1" ]; then ERGEBNIS="nicht_bestanden"; else ERGEBNIS="bestanden"; fi
  if [ "$ABNAHME_DATEI" != "0" ] && [ "$ABNAHME_DATEI" != "none" ]; then
    WF_ITEMS=""
    while IFS= read -r zeile; do
      [ -n "$zeile" ] || continue
      WF_ITEMS="${WF_ITEMS:+$WF_ITEMS, }\"$(json_escape "$zeile")\""
    done < <(printf '%s\n' "$AKTIVE")
    mkdir -p "$(dirname "$ABNAHME_DATEI")" 2>/dev/null || true
    if {
      printf '{\n'
      printf '  "schema": 1,\n'
      printf '  "typ": "n8n-host-abnahme",\n'
      printf '  "erstellt_am": "%s",\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
      printf '  "host": "%s",\n' "$(json_escape "$(hostname 2>/dev/null || echo unbekannt)")"
      printf '  "operator": "%s",\n' "$(json_escape "${USER:-unbekannt}")"
      printf '  "image_gepinnt": "n8nio/n8n:%s",\n' "$IMAGE_VERSION"
      printf '  "image_laufend": "%s",\n' "$(json_escape "$LAUFENDES_IMAGE")"
      printf '  "image_digest": "%s",\n' "$(json_escape "$IMAGE_DIGEST")"
      printf '  "checks": {\n'
      printf '    "image_entspricht_pin": "%s",\n' "$C_IMAGE"
      printf '    "keine_workflows_aktiv": "%s",\n' "$C_WORKFLOWS"
      printf '    "whisper_health": "%s",\n' "$C_WHISPER"
      printf '    "ports_nicht_oeffentlich": "%s",\n' "$C_PORTS"
      printf '    "webhook_probe_ohne_secret": "%s",\n' "$C_PROBE_OHNE"
      printf '    "webhook_probe_mit_secret": "%s"\n' "$C_PROBE_MIT"
      printf '  },\n'
      printf '  "aktive_workflows": [%s],\n' "$WF_ITEMS"
      printf '  "ergebnis": "%s",\n' "$ERGEBNIS"
      printf '  "exit_code": %s\n' "$fehler"
      printf '}\n'
    } > "$ABNAHME_DATEI" 2>/dev/null; then
      gruen "   ✔ Abnahme-Evidenz: $ABNAHME_DATEI (committen – die Schutz-Wache verlangt sie je Pin)."
    else
      gelb "   ⚠ Abnahme-Evidenz konnte nicht geschrieben werden ($ABNAHME_DATEI) – Pfad/ABNAHME_PROTOKOLL prüfen."
    fi
  fi
  if [ "$fehler" = "1" ]; then
    rot "Abnahme NICHT bestanden (Exit 1) – Befunde oben beheben, dann erneut: bash tools/n8n/abschalten.sh --abnahme"
    exit 1
  fi
  gruen "Abnahme bestanden (Exit 0). Evidenz committen und UPGRADE.md Schritt 6/7 abschließen (manueller Webhook-Nachweis nur nötig, wenn die Probe oben nicht konfiguriert war)."
  exit 0
fi

# 1 + 2 + 3: nur möglich, solange der Container läuft
if laeuft; then
  echo "1) Sicherung der Workflows (bleibt im n8n-Volume, nicht im Repo) …"
  n8n_cli export:workflow --all --output="/home/node/.n8n/sicherung-workflows-${STEMPEL}.json" >/dev/null \
    && gruen "   ✔ /home/node/.n8n/sicherung-workflows-${STEMPEL}.json" \
    || gelb "   ⚠ Sicherung fehlgeschlagen – fahre trotzdem mit der Deaktivierung fort."

  echo "2) Alle Workflows deaktivieren …"
  if ! n8n_cli update:workflow --all --active=false 2>/dev/null; then
    # Fallback: Veröffentlichung zurücknehmen
    n8n_cli unpublish:workflow --all 2>/dev/null || true
  fi

  echo "3) Kontrolle …"
  REST="$(aktive_workflows)"
  if [ -n "$REST" ]; then
    rot "   ✖ Noch aktiv:"; echo "$REST" | sed 's/^/     /'
    rot "   Bitte in der n8n-Oberfläche (http://127.0.0.1:5678) von Hand deaktivieren und erneut starten."
    exit 1
  fi
  gruen "   ✔ Kein Workflow mehr aktiv."
else
  gelb "Container $CONTAINER läuft nicht – Schritte 1–3 entfallen (nichts aktiv)."
fi

echo "4) Gehärtete Konfiguration anwenden (docker-compose.yml aus dem Repo) …"
cd "$SCRIPT_DIR"
grep -q '127.0.0.1:5678:5678' docker-compose.yml || { rot "docker-compose.yml ist nicht die gehärtete Fassung – erst 'git pull' im Repo."; exit 2; }
grep -q 'n8n-nodes-base.executeCommand' docker-compose.yml || { rot "docker-compose.yml sperrt executeCommand nicht – erst 'git pull' im Repo."; exit 2; }
"${DC[@]}" pull n8n >/dev/null 2>&1 || gelb "   ⚠ pull fehlgeschlagen (offline?) – nutze vorhandenes Image."
if [ "$MODUS" = "--stoppen" ]; then
  "${DC[@]}" down
  gruen "   ✔ n8n und Whisper gestoppt (Daten-Volumes bleiben erhalten)."
else
  "${DC[@]}" up -d --force-recreate
  gruen "   ✔ Neu erstellt: Ports nur 127.0.0.1, Image $IMAGE_VERSION, Execute-Command gesperrt, Repo nur lesend."
  sleep 5
  if laeuft; then
    REST="$(aktive_workflows)"
    if [ -n "$REST" ]; then rot "   ✖ Nach Neustart wieder aktiv: $REST"; exit 1; fi
  fi
fi

echo "5) Netzwerk-Kontrolle …"
ports_zeigen
if oeffentlich_lauschend; then
  rot "   ✖ 5678/8765 lauschen weiterhin öffentlich – Firewall/Portfreigabe im Router prüfen!"
  exit 1
fi
gruen "   ✔ Keine öffentlich lauschenden n8n/Whisper-Ports."

cat <<'HINWEIS'

6) Jetzt noch (5 Minuten, siehe Umsetzungs-Runbook):
   • GitHub-Token des n8n-Rechners widerrufen (github.com → Settings →
     Developer settings → Tokens). Er konnte repository_dispatch auslösen.
   • Eine eventuelle Portfreigabe 5678/8765 im Router löschen.
   • Falls n8n wieder gebraucht wird: nur hinter Cloudflare Access/Tunnel,
     Workflows ohne Execute-Command, Token nur mit actions:write auf EIN Repo.
HINWEIS
gruen "Fertig."
