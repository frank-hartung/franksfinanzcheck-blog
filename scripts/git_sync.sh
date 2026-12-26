#!/usr/bin/env bash
# ============================================================
#  git_sync.sh – zentraler, robuster Commit+Push für ALLE Workflows
#  ------------------------------------------------------------
#  ERSETZT das in 16 von 27 Workflows kopierte Muster (31 Stellen):
#
#      git add <pfad> 2>/dev/null || true
#      ...
#      if git diff --cached --quiet; then ... else
#        git commit -m "..."
#        git pull --rebase --autostash origin main 2>/dev/null \
#            || git rebase --abort 2>/dev/null || true   # <- Fehler verschluckt
#        git push                                        # <- ungeschützt -> rejected
#      fi
#
#  DREI FEHLER DARIN:
#    1. Der Rebase-Fehler wird mit `|| true` verschluckt. Danach wird
#       trotzdem gepusht -> non-fast-forward -> "rejected" -> roter Run
#       MIT einer Meldung, die nichts über die eigentliche Ursache sagt.
#    2. `git push` ohne Retry: ein Transient-Fehler (GitHub-5xx, kurzer
#       Netzwerk-Blip) oder ein paralleler Commit eines ANDEREN deiner
#       27 Workflows macht den Lauf rot.
#    3. Kein Staging-Schutz: es wird blind alles gestagt (bei dir teils
#       `git add content/`, d.h. auch fremde, laufende Änderungen).
#
#  ZWEI BETRIEBSARTEN
#    a) Vollständig – stagen, committen, rebasen, pushen:
#         scripts/git_sync.sh "<commit-message>" <pfad1> [pfad2 ...]
#
#    b) Nur Rebase+Push – der Commit kam schon aus dem Workflow:
#         scripts/git_sync.sh --push-only
#       Das ist der Modus für die Bestandsumstellung: alle `git add`-
#       und `git commit`-Zeilen bleiben unangetastet, nur die zwei
#       kaputten Zeilen werden ersetzt. Minimaler Diff, maximale Wirkung.
#
#  HÄRTUNG #233 (Wöchentliche SEO-Optimierung, 09.09.2026):
#    Der Lauf starb an "Pull von origin/main fehlgeschlagen – kein
#    Konflikt": ein EINMALIGER transienter Netzwerkfehler beim
#    `git pull` (fetch) reichte, weil nur der PUSH Retries hatte –
#    nicht der Fetch. Härtung in vier Lagen:
#      1. fetch_mit_retry(): fetch wird wiederholt (exponentielles
#         Backoff + Jitter), nach dem ersten Rückschlag zusätzlich mit
#         HTTP/1.1 (bekanntes Mittel gegen GitHubs „RPC failed; HTTP/2
#         stream"-Transients) und größerem postBuffer.
#      2. Fehlerklassifikation: Auth-/Berechtigungsfehler werden NICHT
#         wiederholt (sinnlos) sondern sofort und präzise gemeldet;
#         nur echte Transients werden wiederholt.
#      3. Rettungsanker: Schlägt der fetch endgültig fehl, wird ein
#         direkter Push versucht – ist origin nicht weitergelaufen,
#         geht er als Fast-Forward durch (Run bleibt grün).
#      4. Runden-Logik: Rebase+Push als Gesamtzyklus mit Wiederholung –
#         auch ein mitten im Rennen abgelehnter Push (paralleler Bot)
#         heilt sich durch erneutes Angleichen selbst.
#
#  HÄRTUNG #295 (Content-Reserve, 15.09.2026):
#    Der nächtliche Reserve-Lauf startete um 03:25 UTC, arbeitete 12 Minuten
#    fehlerfrei (Produktion, Veredelung, Zertifizierung, Triage) und wurde am
#    ENDE rot: Der Rebase auf origin/main kollidierte auf
#    `data/reserve-readiness.json` – genau der Datei, die der Lauf selbst
#    frisch geschrieben hatte und die ein paralleler Deploy-/Auslieferungslauf
#    (10:50:30 UTC) gleichzeitig nach main schrieb. Die Auto-Heilung kannte nur
#    Reports/JSONL, also brach sie ab ("Kein Push").
#    Dauerhaft: maschinengenerierte Zertifikate/Manifeste
#    (data/reserve-readiness.json, data/covers_manifest.json) sind jetzt als
#    „letzter Schreiber gewinnt“ eingestuft – der frische Lauf gewinnt, weil
#    jeder Lauf diese Dateien ohnehin vollständig neu erzeugt.
#    Zusätzlich heilt ein Konflikt auf einem RESERVE-KANDIDATEN
#    (content/posts/*/index.md mit `reserve: true` auf BEIDEN Seiten und ohne
#    `draft: false`): Kandidaten sind bis zur Veröffentlichung
#    maschinenverwaltet, und ihr sha256-Zertifikat gilt nur für genau diese
#    Bytes – der frische Lauf gewinnt. Live-Artikel, Re-Queue-Posts und
#    Hand-Entwürfe bleiben unverändert ein HARTER Stopp (kein Blind-Merge
#    über Content).
#
#  HÄRTUNG #329 (Startseiten-Refresh, 21.09.2026):
#    Ein TAG-Push (kurzlebiger Probe-Tag _arena-perm-probe auf a224d072)
#    triggerte den Workflow – Tag-Pushes unterliegen KEINEM paths-Filter –
#    und der Tag wurde Sekunden später gelöscht. Der Lauf (detached HEAD,
#    Remote-Ref weg) starb dann mit Exit 128:
#        fatal: "You must fully qualify the ref"
#    Ursache: `git push origin HEAD:<name>` mit KURZEM Ziel-Refnamen kann
#    <name> nur auflösen, wenn remote ein Ref mit dem Namen existiert ODER
#    die Quelle selbst in refs/{heads,tags}/ liegt. In CI ist HEAD
#    GETRENNT (detached) und der Ref war gerade gelöscht → Git gibt auf.
#    Drei Schichten heilen die Klasse dauerhaft (alle Workflows profitieren,
#    die git_sync.sh nutzen):
#      1. VOLLE REFQUALITÄT: Beide Push-Stellen pushen nach
#         refs/heads/$BRANCH – deterministisch auflösbar, unabhängig von
#         Remote-Zustand und detached HEAD.
#      2. TAG-TRIGGER-SCHUTZ: GITHUB_REF_TYPE=tag OHNE expliziten BRANCH-
#         Override = kein Push (grün, klare Logzeile). Ein Tag-Lauf, der
#         Content veröffentlichen würde, erzeugte nur einen Müll-Ref (neue
#         Branch mit fremdem Commit); die Änderung gehört auf main, wo der
#         nächste reguläre Lauf sie dort verarbeitet.
#      3. FERN-REF-PRÜFUNG: "couldn't find remote ref" ist KEIN Netzwerk-
#         Transient (Retries ändern nichts am fehlenden Ref) – wird sofort
#         klassifiziert und direkt zum Rettungsanker durchgereicht, statt
#         drei Backoff-Runden zu verbrennen.
#    Belege: Runs 35529554343/35529670073 (20.09.2026), Issue #329;
#    dieselbe Exit-128-Klasse bereits 28.08./31.08.2026 (gelöschte
#    Feature-Branches), siehe scripts/tests/test_git_sync.py.
#
#  HÄRTUNG #590 (Content-Engine v2, Vorgang WF-A535, 05.10.2026):
#    Run 37325495772 lief 23 Minuten fehlerfrei und verlor am Ende ALLES:
#    drei fertige Bot-Commits (Qualitäts-Fixes, Sofort-Optimierung, finale
#    Veröffentlichungsgates) wurden nie gepusht. Hergang:
#      14:26  Engine startet auf main-Stand 30263d66.
#      14:46  Ein Mensch merged PR #585 und schreibt neun BESTANDS-Artikel
#             redaktionell um; 14:47 heilt der Deploy-Lauf drei davon erneut.
#      14:53  Der Phase-2-Push rebaset gegen diesen neuen Stand und trifft auf
#             sieben Konflikte in `content/posts/*/index.md`. Harter Stopp
#             (richtig: kein Blind-Merge über Content) – aber der Schritt hat
#             `continue-on-error: true`, also lief der Lauf weiter.
#      14:55  Phase 3 und die Endabnahme stapeln zwei weitere Commits auf den
#             NICHT gepushten Stand. Der letzte Schritt ohne `continue-on-error`
#             („Persist final acceptance corrections") scheitert am selben
#             Konflikt → roter Lauf, Fehlerticket #590 rät zu API-Keys.
#    Beides war falsch: der Tagesertrag darf nicht an einer parallelen
#    Bearbeitung sterben, und redaktioneller Text darf nicht überschrieben
#    werden. Auflösung (OPT-IN, Default bleibt hart):
#      GIT_SYNC_BESTAND_POLICY=bestand-gewinnt
#        → Kollidiert ein Bestands-Artikel, gewinnt der FREMDE (neuere) Stand
#          aus origin/$BRANCH (`--ours` im Rebase). Kein Zeichen fremder
#          Redaktion geht verloren; verloren geht nur die maschinelle Heilung
#          für genau diese Datei – und die ist deterministisch reproduzierbar.
#        → Jeder so aufgelöste Pfad wird in $GIT_SYNC_NACHHEIL_LOG protokolliert.
#          `scripts/nachheilung.py --fix` zieht die Heilung danach auf dem
#          neuen Textstand nach (Content-Engine tut das im selben Lauf).
#        → Wird ein Bot-Commit dadurch vollständig gegenstandslos, wird er
#          übersprungen (`git rebase --skip`) statt den Rebase zu blockieren.
#    Ohne die Variable verhält sich der Kern exakt wie vorher: echter
#    Content-Konflikt = harter Stopp. Belege: Run 37325495772 (#590),
#    37066812647, 37007043195; Tests in scripts/tests/test_git_sync.py.
#
#  NOTBREMSE #864 (25.10.2026) – kein Push mit einem kaputten Skript:
#    Am 25.10.2026 stand `scripts/redaktions_standard.py` mit einem
#    IndentationError auf main (Squash-Merge von PR #869 auf eine gewanderte
#    main). Jeder folgende Bot-Commit – Scorecard, Social, Governance, Gate –
#    schob den kaputten Stand weiter, weil der gemeinsame Schreibweg nur
#    Konflikte kannte, nicht Syntax. Der Watchdog sah den Fehler, aber sein
#    Selbsttest starb daran (Meldung #864).
#    Diese Notbremse prüft NUR die Dateien, die DIESER Commit anfasst:
#      · vor dem Commit:  die gestageten `.py`-Dateien
#      · vor dem Push:    die `.py`-Dateien, die origin/$BRANCH noch nicht hat
#    Ein bereits kaputter Fremdstand auf main blockiert damit keinen Lauf –
#    er heilt sich über `scripts/skript_syntax_heiler.py` (Bot-Watchdog).
#    Ohne python3 wird nur gewarnt: die Notbremse darf die Automatisierung
#    nicht an einem fehlenden Werkzeug aufhalten (der Push-Lauf prüft ohnehin).
#
#  NOTBREMSE #1073+ (06.11.2026) – kein Commit/Push mit unaufgelösten
#  Merge-Konfliktmarkern, in JEDEM Dateityp:
#    Am 05.11.2026 landete ein unaufgelöst aufgelöster Merge in
#    BEFUND-AKTE.md und data/faktenfrische_befunde_state.json auf main
#    (PR #1088) – Syntax für .py prüfte die Notbremse oben, der
#    Artefakt-Wächter prüft data/** (JSON/JSONL/YAML) und Frontmatter,
#    der Deploy-Schritt content/layouts/static/hugo.toml; die Repo-Wurzel
#    und Markdown waren ungeschirmt. Jetzt prüft
#    `scripts/konfliktmarker_wache.py` den gestageten Stand bzw. den
#    zu pushenden Diff (Block-Automat statt Zeilenmuster, Haus-Docstrings
#    mit Sieben-Gleichheitszeichen-Überschriften bleiben sauber).
#    Ohne python3 oder ohne origin/$BRANCH wird gewarnt; sonst hart.
#
#  NOTBREMSE (22.11.2026) – TRIGGER-VERTRAG: kein Commit/Push, der einen
#  Workflow etwas aufrufen lässt, das sein eigener paths-Filter nicht auslöst:
#    Am 21.11.2026 stand `code-selbstheilung.yml` mit einem Aufruf von
#    `scripts/git_sync.sh` auf main, ohne die Datei in den `paths`-Listen zu
#    nennen (Skript-Syntax rot, Run 44941227657). Der nächste main-Commit kam
#    per `GITHUB_TOKEN` (Automationslauf 5e8233e) – und Token-Pushes lösen
#    keine Folgeläufe aus. Also maß niemand den liegenden Stand, und der
#    Befund wartete über einen Tag auf den nächsten fremden PR.
#    Jetzt prüft `scripts/trigger_wache.py --bezogen-auf <pfad>` den Vertrag
#    für genau die Pfade dieses Commits (`.github/workflows`, `scripts`,
#    `tools`, `e2e`, inklusive gelöschter Dateien für W2). Fremde Altlast
#    blockiert keinen Lauf; die Bestandsmessung bleibt im Gate, das seitdem
#    zusätzlich als Zeitlauf läuft (skript-syntax.yml).
#    Ohne python3 oder ohne Trigger-Wache wird gewarnt; sonst hart.
#
#  Umgebung:
#    BRANCH       Zielbranch (Default: GITHUB_HEAD_REF/REF_NAME, sonst main)
#    GIT_USER     Committer-Name                (Default: Automation-Bot)
#    GIT_MAIL     Committer-E-Mail
#    DRY_RUN=1    nur anzeigen, nichts pushen
#    SYNC_OK_VAR  Name der Variable, die bei ERFOLG in $GITHUB_ENV
#                 geschrieben wird (Default: GEHEILT). Damit bleiben
#                 bestehende Auswertungen wie `if: env.ARTIKEL_ERSTELLT
#                 == 'true'` unverändert nutzbar – nur ehrlicher:
#                 gesetzt wird sie erst NACHweislich erfolgreichem Push.
#    GIT_SYNC_TRIES        Gesamt-Runden Rebase+Push   (Default: 5, #1244–#1246)
#    GIT_SYNC_FETCH_TRIES  Fetch-Versuche pro Runde    (Default: 3)
#    GIT_SYNC_BACKOFF      Backoff-Basis in Sekunden   (Default: 4)
#    GIT_SYNC_BESTAND_POLICY  hart (Default) | bestand-gewinnt  (#590, s. o.)
#    GIT_SYNC_NACHHEIL_LOG    Protokoll der nachzuheilenden Artikel
#                             (Default: .git_sync_nachheilung.txt, gitignored)
#
#  Exit-Codes:
#    0 = alles ok (oder nichts zu committen / nichts zu pushen)
#    1 = KEIN Commit (sauber, kein Halb-Zustand) – Rebase/Push endgültig
#        fehlgeschlagen
# ============================================================
set -Eeuo pipefail

# Auf GitHub Actions immer den tatsächlich ausgecheckten Ref verwenden.
# So kann ein workflow_dispatch auf einem Prüf-/Feature-Branch niemals
# versehentlich dessen HEAD nach main pushen.
#
# BRANCH_WAR_SETZT merkt, ob der Workflow BRANCH explizit übersteuert hat –
# der Tag-Trigger-Schutz weiter unten respektiert diese Override.
BRANCH_WAR_SETZT="${BRANCH:-}"
BRANCH="${BRANCH:-${GITHUB_HEAD_REF:-${GITHUB_REF_NAME:-main}}}"
GIT_USER="${GIT_USER:-Automation-Bot}"
GIT_MAIL="${GIT_MAIL:-automation-bot@users.noreply.github.com}"
DRY_RUN="${DRY_RUN:-0}"
SYNC_OK_VAR="${SYNC_OK_VAR:-GEHEILT}"
GIT_SYNC_TRIES="${GIT_SYNC_TRIES:-5}"
GIT_SYNC_FETCH_TRIES="${GIT_SYNC_FETCH_TRIES:-3}"
GIT_SYNC_BACKOFF="${GIT_SYNC_BACKOFF:-4}"
# #590 (WF-A535): Umgang mit Konflikten auf BESTANDS-Artikeln.
#   hart            = wie bisher: kein Blind-Merge, Lauf endet rot.
#   bestand-gewinnt = der fremde (neuere) Stand aus origin/$BRANCH gewinnt,
#                     die maschinelle Heilung wird protokolliert und später
#                     auf dem neuen Text nachgezogen.
GIT_SYNC_BESTAND_POLICY="${GIT_SYNC_BESTAND_POLICY:-hart}"
GIT_SYNC_NACHHEIL_LOG="${GIT_SYNC_NACHHEIL_LOG:-.git_sync_nachheilung.txt}"
# #661 (08.10.2026): Umgang mit Konflikten auf MASCHINENVERWALTETEN
# POOL-ENTWÜRFEN der Content-Reserve (draft: true + reserve: true, Basis
# ebenfalls Reserventwurf).
#   hart (Default)          = wie bisher: kein Blind-Merge, Lauf endet rot.
#   reserve-verwaltet       = zwei Klassen werden entschieden, in denen auf
#                             main nichts verloren gehen kann (Pfad auf main
#                             nicht mehr vorhanden bzw. dort veröffentlicht).
#                             Opt-in, ausschließlich für content-reserve.yml.
GIT_SYNC_RESERVE_POLICY="${GIT_SYNC_RESERVE_POLICY:-hart}"
# Zähler für die Abschlussmeldung (wie viele Artikel wurden abgegeben?).
BESTAND_UEBERNOMMEN=0
POOL_UEBERNOMMEN=0

# Warum der letzte Synchronisierungsversuch gescheitert ist:
#   netzwerk | auth | schutz | konflikt | rebase | autostash | leer | ref_fehlt
#   „schutz“ = Branch-Schutz/Ruleset lehnt den Push ab: Wiederholen bringt
#   nichts, der Lauf bricht sofort ab und nennt die Reparatur-Anleitung.
#   „ref_fehlt“ = das Ziel-Ref existiert remote NICHT (gelöschte Branch/Tag,
#   #329-Klasse): kein Retry bringt es zurück – der (vollqualifizierte)
#   Rettungsanker-Push erzeugt den Ref neu.
SYNC_FAIL_URSACHE=""

# ---------------------------------------------------------------------------
#  TAG-TRIGGER-SCHUTZ (Reparatur Issue #329, 21.09.2026)
#  ---------------------------------------------------------------------------
#  Ein Tag-Push ist KEINE Branch: der Lauf liegt auf detached HEAD des
#  getagten Commits, und es gibt KEIN refs/heads-Ref, das den Lauf trägt.
#  In der Praxis (Probe-Tags, die Sekunden nach dem Push gelöscht werden,
#  Beleg: _arena-perm-probe / _arena-visibility-probe, 20.09.2026) führte
#  das zu zwei Schadensbildern:
#    1. Der Push scheiterte mit Exit 128 („You must fully qualify the
#       ref“) – roter Lauf + Fehlalarm-Issue, obwohl nichts zu pushen war.
#    2. Hätte er durchgekommen, hätte er einen Müll-Ref mit fremdem
#       Content im Remote erzeugt.
#  Profi-Vertrag: Ein Tag-Trigger PUBLIZIERT NICHT. Der Lauf endet grün
#  mit klarer Logzeile; die Content-Änderung gehört auf main, wo der
#  nächste reguläre Lauf (Schedule/Push) sie dort verarbeitet.
#  Bewusste Ausnahme: ein EXPLIZITER BRANCH-Override (z. B. BRANCH=main im
#  Workflow) heißt „ja, hier soll bewusst auf eine echte Branch
#  gesyncen werden“ – dann greift der Schutz nicht.
# ---------------------------------------------------------------------------
if [ "${GITHUB_REF_TYPE:-branch}" = "tag" ] && [ -z "$BRANCH_WAR_SETZT" ]; then
  echo "git_sync.sh: Lauf wurde von einem TAG ausgelöst (refs/tags/$BRANCH) – es gibt keine syncbare Branch."
  echo "git_sync.sh: KEIN Push (bewusst grün, kein Müll-Ref): Tag-Läufe veröffentlichen keinen Content;"
  echo "             der nächste reguläre main-Lauf übernimmt die Änderung dort, wo sie hingehört."
  exit 0
fi

PUSH_ONLY=0
if [ "${1:-}" = "--push-only" ]; then
  PUSH_ONLY=1
  shift
fi

MSG="${1:-}"
[ "$PUSH_ONLY" = "0" ] && { shift || true; }

# ---------- Identität ---------------------------------------------------
if [ "$PUSH_ONLY" = "1" ]; then
  # Der Commit kam aus dem Workflow – dessen Identität darf nicht
  # überschrieben werden (sonst ändert ein Rebase den Committer).
  # Nur setzen, falls noch gar nichts konfiguriert ist: `git stash`
  # (via --autostash) benötigt eine Identität.
  git config user.name  >/dev/null 2>&1 || git config user.name  "$GIT_USER"
  git config user.email >/dev/null 2>&1 || git config user.email "$GIT_MAIL"
else
  if [ -z "$MSG" ]; then
    echo "::error::git_sync.sh: Commit-Message fehlt. Benutzung: git_sync.sh \"<msg>\" <pfad...>"
    exit 1
  fi
  git config user.name  "$GIT_USER"
  git config user.email "$GIT_MAIL"
fi

# ---------- Erfolg an die Workflow-Umgebung melden ----------------------
sync_ok() {
  if [ -n "${GITHUB_ENV:-}" ]; then
    echo "${SYNC_OK_VAR}=true" >> "$GITHUB_ENV"
  fi
}

# ---------- Hilfen ------------------------------------------------------
# Auth-/Berechtigungsfehler erkennen: erneutes Versuchen ist sinnlos,
# sie müssen sofort, präzise und mit Handlungsempfehlung gemeldet werden.
ist_auth_fehler() {
  printf '%s' "$1" | grep -qiE \
    'could not read [Uu]sername|[Aa]uthentication failed|[Aa]uthorization failed|[Pp]ermission denied|[Aa]ccess denied|HTTP 403|403 [Ff]orbidden|remote: Permission to|supported authentication'
}

# --- Fehlt das Ziel-Ref remote? (#329-Klasse) --------------------------------
#  "couldn't find remote ref" ist KEIN Netzwerk-Transient: Der Ref wurde
#  gelöscht (Probe-Branch/Tag, aufgeräumte Feature-Branch) oder existierte
#  nie. Retries ändern daran nichts – der (vollqualifizierte)
#  Rettungsanker-Push kann den Ref einfach neu anlegen.
ist_ref_fehlt() {
  printf '%s' "$1" | grep -qiE "couldn't find remote ref"
}

# --- Schutz-Ablehnung (Branch-Schutz / Ruleset) -----------------------------
#  GH006/GH013/GH014 sind GitHubs Antwort, wenn ein REGELWERK den Push ablehnt:
#  verlangte Status-Checks, Pflicht-Reviews, Signaturpflicht, Namensregeln,
#  Lösch-/Force-Push-Verbot. Entscheidend: Ein `required status check` gilt auch
#  für DIREKTE Pushes. Entsteht der Check aber nur in Pull Requests (Workflow-
#  Trigger `pull_request`), blockiert er jeden Bot-Push, bis ein Bypass-Akteur im
#  Ruleset steht – Wiederholen ändert daran nichts.
#  Vorfall 2026-09-19: Deploy #998 verbrannte drei Runden im Backoff, gab als
#  „netzwerk“ auf, der Schritt „Deploy auf gh-pages“ wurde übersprungen – die
#  Seite blieb vier Stunden alt und das Log nannte die wahre Ursache nicht.
#  Reparatur: docs/PFLICHT-CHECK-RUNBOOK.md, Abschnitt „Direkte Pushes“.
ist_schutz_fehler() {
  printf '%s' "$1" | grep -qiE \
    'GH001|GH006|GH007|GH013|GH014|push protection|protected branch|'\
'repository rule|rule violation|required status check|'\
'changes must be made through a pull request|hook declined|push declined|'\
'update-ref failed|must be signed'
}

# --- Push-Rennen (paralleler Bot-Commit auf main, #1244–#1246) ----------------
#  Trennt echte Gleichzeitigkeit (non-fast-forward / cannot lock ref) sauber von
#  HTTP-/Netzwerk-Transients, damit die Abschlussmeldung die wahre Klasse nennt.
ist_push_rennen() {
  printf '%s' "$1" | grep -qiE \
    'non-fast-forward|fetch first|cannot lock ref|stale info'
}

# --- Geheimnis-freie Kurzdiagnose für Log/Annotation (#1244–#1246) ------------
saeubere_git_diagnose() {
  printf '%s\n' "$1" | sed -E \
    -e 's#(https?://)[^/@[:space:]]+@#\1[redacted]@#g' \
    -e 's#(x-access-token:|gh[pousr]_|github_pat_|Bearer[[:space:]]+)[^@[:space:]"'\'']+#\1[redacted]#g'
}

# --- HTTP/1.1 + größerer postBuffer nach fehlgeschlagenem Netzwerk-Schritt ----
aktiviere_http_fallback() {
  git config http.version HTTP/1.1        2>/dev/null || true
  git config http.postBuffer 33554432     2>/dev/null || true  # 32 MiB
}

backoff_sekunden() {  # $1 = Rundennummer (1-basiert)
  local b="$GIT_SYNC_BACKOFF" d
  d=$(( b * (1 << ( ($1 - 1) > 4 ? 4 : ($1 - 1) )) ))
  d=$(( d + RANDOM % 3 ))   # Jitter gegen synchronisierte Bot-Retrys
  printf '%s' "$d"
}

# ========================================================================
#  fetch mit Retry – die eigentliche #233-Reparatur.
#  Ein einzelner Transient (GitHub-5xx, „Empty reply", „RPC failed;
#  curl 92 HTTP/2 stream", DNS-Hickser) darf keinen Lauf mehr rot machen.
# ========================================================================
fetch_mit_retry() {
  local i out versuche="$GIT_SYNC_FETCH_TRIES"
  for (( i = 1; i <= versuche; i++ )); do
    if out=$(git fetch origin "$BRANCH" --prune --no-tags 2>&1); then
      [ -n "$out" ] && printf '%s\n' "$out" | sed 's/^/  fetch: /'
      return 0
    fi
    printf '%s\n' "$out" | sed 's/^/  fetch: /'
    if ist_ref_fehlt "$out"; then
      # #329: gelöschtes/niemals-existiertes Ziel-Ref ist keine
      # Wackelnetz-Klasse – sofort durchreichen, statt 3 Backoff-Runden
      # zu verbrennen. Der vollqualifizierte Rettungsanker legt den
      # Ref neu an.
      SYNC_FAIL_URSACHE=ref_fehlt
      echo "  fetch: origin/$BRANCH existiert remote NICHT (gelöschte Branch/Tag) –"
      echo "         kein Retry sinnvoll; direkter (vollqualifizierter) Push-Versuch."
      return 1
    fi
    if ist_auth_fehler "$out"; then
      SYNC_FAIL_URSACHE=auth
      echo "::error::git_sync.sh: fetch von origin/$BRANCH abgelehnt "\
           "(Auth/Berechtigung). Kein Retry sinnvoll – prüfe "\
           "'contents: write' im Workflow und den Token-Zugriff."
      return 1
    fi
    if (( i < versuche )); then
      echo "  fetch: Versuch $i/$versuche fehlgeschlagen (transient?) – "\
           "erneuter Versuch in $(backoff_sekunden "$i") s."
      sleep "$(backoff_sekunden "$i")"
      # Bekannte Gegenmittel bei HTTP/2-/Buffer-Transients nachrüsten
      # (schadet nie, hilft bei großen Pushes und Proxy-Zickereien):
      aktiviere_http_fallback
    fi
  done
  SYNC_FAIL_URSACHE=netzwerk
  echo "::error::git_sync.sh: fetch von origin/$BRANCH nach $versuche "\
       "Versuchen fehlgeschlagen (Netzwerk-/GitHub-Transient)."
  return 1
}

# ========================================================================
#  Rebase gegen den aktuellen Stand (SICHTBAR, ohne `|| true`)
# ========================================================================
# Automatische Konfliktlösung für rein generierte Bot-Artefakte.
# Hintergrund: Lange SEO-/Content-Läufe starten auf einem alten main-Stand,
# während andere Bots Reports/JSONL-Historien fortschreiben. Das ist kein
# fachlicher Konflikt und soll keinen roten Run erzeugen (#233-Klasse).
# Content-Dateien bleiben bewusst tabu: echter Textkonflikt => harter Fehler.
# --- #590: Bestands-Konflikt sauber abgeben statt blockieren -----------------
#  Voraussetzung: Die Datei existiert auf BEIDEN Seiten (Stufe 2 = origin,
#  Stufe 3 = der gerade anzuwendende Bot-Commit). Lösch-/Umbenenn-Konflikte
#  bleiben bewusst hart – dort ist „wer gewinnt" keine Formsache.
bestand_konflikt_abgebbar() {
  local f="$1"
  git show ":2:$f" >/dev/null 2>&1 || return 1
  git show ":3:$f" >/dev/null 2>&1 || return 1
  return 0
}

# --- Konflikt-Diagnose (Issue #661, 08.10.2026) --------------------------------
#  Zehn von zwölf Nachtläufen der Content-Reserve wurden rot, und jedes Log
#  sagte dasselbe: „ein paralleler Workflow hat dieselben Zeilen geändert“.
#  Welche KLASSE der Konflikt ist, stand nirgends – also riet das Ticket zu
#  API-Keys und Produktion, statt den wirklichen Grund zu nennen (derselbe
#  Fehler wie in #295 und #590 vor ihren Reparaturen).
#  `konflikt_seite` beantwortet je Stufe eine einzige, entscheidbare Frage:
#     fehlt              – diese Seite kennt den Pfad nicht (Umbenennung,
#                          Janitor, Parallel-Löschung)
#     reserve-entwurf    – maschinenverwalteter Pool-Kandidat
#                          (draft: true + reserve: true)
#     veroeffentlicht    – LIVE-Artikel (draft: false): unantastbar
#     fremd              – Entwurf ohne Reserve-Fahne (Hand-Entwurf, Re-Queue)
#     vorhanden          – sonstige Datei (JSON, Report …) ist da
#  Die Diagnose entscheidet NICHTS. Sie macht die Entscheidung begründbar.
konflikt_seite() {
  python3 -c '
import re, subprocess, sys
path, stage = sys.argv[1], sys.argv[2]
r = subprocess.run(["git", "show", f":{stage}:{path}"], capture_output=True, text=True)
if r.returncode != 0:
    print("fehlt"); raise SystemExit(0)
if not path.endswith(".md"):
    print("vorhanden"); raise SystemExit(0)
text = r.stdout
fm = text.split("---", 2)[1] if text.startswith("---") else ""
if re.search(r"(?m)^draft:\s*false\s*$", fm):
    print("veroeffentlicht"); raise SystemExit(0)
if re.search(r"(?m)^reserve:\s*(true|yes|1)\s*$", fm):
    print("reserve-entwurf"); raise SystemExit(0)
print("fremd")
' "$1" "$2" 2>/dev/null || printf '%s' "fehlt"
}

konflikt_diagnose() {
  local f s1 s2 s3 treiber
  while IFS= read -r f; do
    [ -n "$f" ] || continue
    s1=$(konflikt_seite "$f" 1); s2=$(konflikt_seite "$f" 2)
    s3=$(konflikt_seite "$f" 3)
    case "$f" in
      content/posts/*/index.md) treiber="inhalt" ;;
      data/*.jsonl|*.jsonl)     treiber="historie-jsonl" ;;
      data/*.json)              treiber="maschine-json" ;;
      *)                        treiber="sonst" ;;
    esac
    echo "  konflikt: $f [klasse: $treiber] stufe1=$s1 stufe2=$s2 stufe3=$s3"
  done <<< "$(git diff --name-only --diff-filter=U 2>/dev/null)"
}

# Pfad für die spätere Nachheilung vormerken (dedupliziert, eine Zeile je Datei).
nachheilung_vormerken() {
  local f="$1" log="$GIT_SYNC_NACHHEIL_LOG"
  [ -n "$log" ] || return 0
  mkdir -p "$(dirname "$log")" 2>/dev/null || true
  if [ -f "$log" ] && grep -qxF "$f" "$log" 2>/dev/null; then
    return 0
  fi
  printf '%s\n' "$f" >> "$log"
}

auto_resolve_generated_rebase_conflicts() {
  local conflicts f safe=1 guard=0 FAKTENFRISCHE_ABLEITUNG=0
  conflicts=$(git diff --name-only --diff-filter=U || true)
  [ -n "$conflicts" ] || return 1

  # Mehrere Commits können nacheinander konflikten – solange heilen,
  # bis der Rebase durch ist (Guard gegen Endlosschleifen).
  while [ -n "$(git diff --name-only --diff-filter=U || true)" ]; do
    guard=$(( guard + 1 ))
    if [ "$guard" -gt 25 ]; then
      echo "  rebase: zu viele Konfliktwellen – Abbruch."
      return 1
    fi
    conflicts=$(git diff --name-only --diff-filter=U || true)
    echo "  rebase: prüfe automatisch lösbare Bot-Artefakt-Konflikte:"
    printf '%s\n' "$conflicts" | sed 's/^/    - /'

    while IFS= read -r f; do
      [ -n "$f" ] || continue
      case "$f" in
        hugo-build.log|indexhygiene.log)
          # #1441: Laufprotokolle sind jetzt ignoriert. Auch Alt-Bots dürfen
          # sie bei modify/delete- oder add/add-Konflikten nicht zurückholen.
          # Bewusst nur diese beiden Root-Pfade, niemals pauschal *.log.
          git rm -f -- "$f" >/dev/null 2>&1 || safe=0
          ;;
        data/abhaengigkeits_schutz_belege.jsonl|data/produktions_schutz_belege.jsonl)
          # Hashketten dürfen niemals durch Zeilen-Union geheilt werden.
          echo "    ↪ Belegketten-Konflikt: kein automatischer Blind-Merge ($f)"
          safe=0
          ;;
        data/*.jsonl|data/**/*.jsonl|*.jsonl)
          # JSONL-Historien sind append-only. Nimm beide Seiten, entferne
          # exakte Duplikate und halte die Datei valides zeilenbasiertes JSON.
          python3 - "$f" <<'PY'
import pathlib, subprocess, sys
path = pathlib.Path(sys.argv[1])
parts = []
for stage in (2, 3):
    r = subprocess.run(["git", "show", f":{stage}:{path.as_posix()}"], text=True, capture_output=True)
    if r.returncode == 0:
        parts.extend(r.stdout.splitlines())
seen = set()
out = []
for line in parts:
    if not line.strip():
        continue
    if line in seen:
        continue
    seen.add(line)
    out.append(line)
path.parent.mkdir(parents=True, exist_ok=True)
path.write_text("\n".join(out) + ("\n" if out else ""), encoding="utf-8")
PY
          git add -- "$f"
          ;;
        *-REPORT.md|*REPORT.md|*STATUS.md|BOT-STATUS.md|PRODUKTIONS-STATUS.md|PIN-STATUS.md|SOCIAL-STATUS.md|ENGINE-STATUS.md)
          # Reports/Statusseiten werden vollständig aus dem aktuellen Lauf
          # erzeugt. Beim Rebase ist --theirs der gerade zu pushende Bot-Commit.
          git checkout --theirs -- "$f" >/dev/null 2>&1 || safe=0
          git add -- "$f"
          ;;
        .meta_cache.json|.meta_report.json|.keyword_suggestions.json|.affiliate_report.json|.affiliate_integrity_state.json|.indexnow_submitted.json)
          git checkout --theirs -- "$f" >/dev/null 2>&1 || safe=0
          git add -- "$f"
          ;;
        data/reserve-topic-ledger.json|data/reserve-custody.json|data/reserve-quarantine.json|data/reserve-janitor-state.json|data/reserve-intake.json)
          # Schlüsselbasierte Gedächtnisse: keine Text-/JSONL-Vereinigung.
          # #634: striktes JSON und atomarer Ganzdatei-Schreiber. Defekte
          # Seiten bleiben ein harter Konflikt, statt zu {} zu verschwinden.
          # Quarantäne zählt bei gleichem Fund die verschiedenen Lauf-IDs;
          # ein neuer Fund beginnt weiterhin eine eigene Beweislast.
          if python3 - "$f" "$(dirname "${BASH_SOURCE[0]}")" <<'PYMERGE'
import pathlib, subprocess, sys
sys.path.insert(0, str(pathlib.Path(sys.argv[2]).resolve()))
import reserve_artifacts as artifacts
path = pathlib.Path(sys.argv[1])
def seite(stage):
    # #661: Ein GANZER Schnappschuss kennt keine „halbe“ Seite. Fehlt eine
    # Seite (frisch angelegt, parallel gelöscht), gewinnt die vorhandene –
    # aber nur, wenn sie vollständig und streng gültig ist. Vorher brach hier
    # eine MissingPage den ganzen Reserve-Lauf ab (#634-Kommentar behalten
    # wir bei: defekte Seiten bleiben ein harter Konflikt).
    r = subprocess.run(["git", "show", f":{stage}:{path.as_posix()}"],
                       text=True, capture_output=True)
    if r.returncode != 0:
        return None
    return artifacts.parse_object(r.stdout)
def alter(eintrag):
    if not isinstance(eintrag, dict):
        return ""
    return max([str(v) for k, v in eintrag.items()
                if isinstance(v, str) and k.startswith(
                    ("letzter", "zuletzt", "last", "seit", "first"))] or [""])
ours, theirs = seite(2), seite(3)
if ours is None and theirs is None:
    raise ValueError(f"beide Konfliktseiten fehlen: {path}")
if path.name == "reserve-intake.json":
    # An adoption journal is a list of complete events, not a counter map.
    # Validate BOTH complete sides and retain every distinct provenance event.
    merged, entries, seen = {}, [], set()
    import json
    for side in (ours, theirs):
        if side is None:
            continue
        events = side.get("uebernahmen", [])
        if not isinstance(events, list) or any(not isinstance(e, dict) for e in events):
            raise ValueError("Intake-Gedächtnis beschädigt; kein Blind-Merge")
        merged.update(side)
        for event in events:
            identity = json.dumps(event, sort_keys=True, ensure_ascii=False)
            if identity not in seen:
                seen.add(identity)
                entries.append(event)
    merged["uebernahmen"] = entries
else:
    merged = dict(theirs if ours is None else ours)
    if ours is not None and theirs is not None:
        for schluessel, eintrag in theirs.items():
            previous = merged.get(schluessel)
            chosen = eintrag if previous is None or alter(eintrag) >= alter(previous) else previous
            if (path.name in ("reserve-quarantine.json", "reserve-janitor-state.json") and isinstance(previous, dict)
                    and isinstance(eintrag, dict) and eintrag.get("signatur")
                    and eintrag.get("signatur") == previous.get("signatur")):
                chosen = dict(chosen)
                runs = sorted(set(previous.get("laeufe", [])) | set(eintrag.get("laeufe", [])))
                chosen["laeufe"] = runs
                chosen["hits"] = max(len(runs), previous.get("hits", 0), eintrag.get("hits", 0))
                first = [v for v in (previous.get("first"), eintrag.get("first")) if v]
                if first:
                    chosen["first"] = min(first)
            merged[schluessel] = chosen
artifacts.write_object(path, merged, sort_keys=True)
PYMERGE
          then
            git add -- "$f"
          else
            safe=0
          fi
          ;;
        data/faktenfrische_queue.json|data/faktenfrische_entscheidungen.yaml|data/faktenfrische_befunde_1072.yaml|data/faktenfrische_merge_quarantaene_*.json|data/f4_autopilot_state.json)
          # STRUKTUR-MERGE BEIDER STÄNDE (Dauerheilung #1625, 20.12.2026):
          # Die Queue ist seit dem Ledger-Ausbau kein ersetzbarer Snapshot:
          # `fachbefunde` wird aus früheren Läufen fortgeschrieben. --theirs
          # kann Befunde des parallelen Laufs verwerfen; `safe=0` ließ den
          # Faktenfrische-Lauf dauerhaft rot (Run 156172822026: „git conflict
          # resolution failed“), weil beide Bots diese Dateien bei jedem Lauf
          # schreiben. Jetzt vereinigt ein 3-wege-Struktur-Merge BEIDE
          # Stände belegbar: Dicts nach Schlüsselunion, Listen nach Eintrags-
          # Identität (id/befund_id/slug/stand/lauf, sonst der ganze Eintrag),
          # Löschungen der einen Seite respektieren die unveränderte andere,
          # beide geänderte Einträge löst das neuere Datumsfeld auf – und die
          # Queue-Partition (arbeitsvorrat = offen + vorlauf, feldgleich,
          # Schema 2 #1126) wird direkt aus dem gemergten Vorrat neu gebaut.
          # Scheitert der Merge (Parsefehler, fehlende PyYAML, Widerspruch
          # gegen queue_invariante), bleibt der sichtbare Konflikt ein harter
          # Stopp – keine Seite wird je geraten.
          if python3 - "$f" "$(dirname "${BASH_SOURCE[0]}")" <<'PYFAKT'
import json, pathlib, subprocess, sys
sys.path.insert(0, str(pathlib.Path(sys.argv[2]).resolve()))
path = pathlib.Path(sys.argv[1])
json_datei = path.suffix == ".json"

def seite(stage):
    r = subprocess.run(["git", "show", f":{stage}:{path.as_posix()}"],
                       text=True, capture_output=True)
    return None if r.returncode != 0 else r.stdout

def laden(roh):
    if json_datei:
        return json.loads(roh)
    import yaml
    return yaml.safe_load(roh)

roh = {n: seite(n) for n in (1, 2, 3)}
# Stufe 2 = ours (origin/main), Stufe 3 = theirs (der frische Bot-Lauf),
# Stufe 1 = gemeinsame Basis für echtes 3-Wege-Semantik.
if roh[2] is None and roh[3] is None:
    raise SystemExit("beide Konfliktseiten fehlen")
a = laden(roh[2]) if roh[2] is not None else None
b = laden(roh[3]) if roh[3] is not None else None
z = laden(roh[1]) if roh[1] is not None else None
if a is None or b is None:
    merged = b if a is None else a   # eine Seite fehlt: die vorhandene gewinnt
else:
    IDENT = ("id", "befund_id", "slug", "stand", "lauf", "key")
    DATUM = ("entschieden_am", "umgebunden_am", "zuletzt_gesehen", "zuletzt",
             "stand", "lauf", "erzeugt", "zeit", "at", "first",
             "letzter_lauf")
    def ident(e):
        if isinstance(e, dict):
            for k in IDENT:
                if k in e and isinstance(e[k], (str, int)) \
                        and not isinstance(e[k], bool):
                    return (k, str(e[k]))
        return ("roh", json.dumps(e, sort_keys=True, ensure_ascii=False,
                                  default=str))
    def alter(e):
        if isinstance(e, dict):
            return max((str(v) for k, v in e.items()
                        if k in DATUM and isinstance(v, (str, int))
                        and not isinstance(v, bool)),
                       default="")
        return ""
    def skalar(x, y, zbase):
        if zbase is not None and x == zbase:
            return y
        if zbase is not None and y == zbase:
            return x
        if type(x) is type(y) and isinstance(x, (int, float)) \
                and not isinstance(x, bool):
            return max(x, y)
        if isinstance(x, str) and isinstance(y, str):
            # Datums- und Zeitstempel sortieren lexikografisch chronologisch;
            # andere Texte bleiben auf der geteilten Basis (main gewinnt).
            import re as _re
            if _re.match(r"^\d{4}-\d{2}", x) and _re.match(r"^\d{4}-\d{2}", y):
                return max(x, y)
            return x
        return x
    def merge(x, y, zb):
        if isinstance(x, dict) and isinstance(y, dict):
            zdict = zb if isinstance(zb, dict) else {}
            out = {}
            for k in dict.fromkeys([*(x or {}), *(y or {})]):
                xv, yv = (x or {}).get(k), (y or {}).get(k)
                if k not in (x or {}):
                    out[k] = yv
                elif k not in (y or {}):
                    out[k] = xv
                else:
                    out[k] = merge(xv, yv, zdict.get(k))
            return out
        if isinstance(x, list) and isinstance(y, list):
            zb_list = zb if isinstance(zb, list) else []
            def idx(lst):
                m = {}
                for e in lst or []:
                    m.setdefault(ident(e), e)
                return m
            ia, ib, iz = idx(x), idx(y), idx(zb_list)
            out, used = [], set()
            for key in [ident(e) for e in (x or [])] + \
                      [ident(e) for e in (y or []) if ident(e) not in ia]:
                if key in used:
                    continue
                used.add(key)
                ea, eb = ia.get(key), ib.get(key)
                if ea is not None and eb is not None:
                    if ea == eb:
                        out.append(ea)
                    elif alter(ea) != alter(eb):
                        out.append(ea if alter(ea) > alter(eb) else eb)
                    else:
                        out.append(merge(ea, eb, iz.get(key)))
                elif ea is not None:
                    if key in iz and key not in ib:
                        continue   # Seite B hat gelöscht – Löschtung gilt
                    out.append(ea)
                else:
                    if key in iz and key not in ia:
                        continue   # Seite A hat gelöscht
                    out.append(eb)
            return out
        if x is None:
            return y
        if y is None:
            return x
        if type(x) is type(y):
            return skalar(x, y, zb)
        return x
    merged = merge(a, b, z)
    if merged is None:
        raise SystemExit("Merge-Ergebnis leer")
    if json_datei and path.name == "faktenfrische_queue.json":
        # Schema-2-Partition (#1126): offen/vorlauf sind eine ABLEITUNG aus
        # dem Vorrat – aus dem gemergten Vorrat neu gebaut, feldgleich per
        # Konstruktion, kein Widerspruch zwischen den drei Listen möglich.
        vorrat = merged.get("arbeitsvorrat")
        if not isinstance(vorrat, list):
            raise SystemExit("arbeitsvorrat feht nach Merge")
        def status_von(e):
            if not isinstance(e, dict):
                raise SystemExit("Vorratseintrag ist kein Objekt")
            return e.get("status") or ("unvollstaendig" if e.get("unvollstaendig")
                   else "befund" if e.get("befund")
                   else "faellig" if e.get("faellig") else "vorlauf")
        merged["offen"] = [e for e in vorrat
                           if status_von(e) in ("faellig", "befund",
                                                "unvollstaendig")]
        merged["vorlauf"] = [e for e in vorrat if status_von(e) == "vorlauf"]
        slugs = [e.get("slug") for e in vorrat]
        if any(not isinstance(s, str) or not s.strip() for s in slugs) \
                or len(set(slugs)) != len(slugs):
            raise SystemExit("Vorrat mit doppeltem oder leerem Slug")
        if {e.get("slug") for e in merged["offen"]} & \
           {e.get("slug") for e in merged["vorlauf"]}:
            raise SystemExit("Partition überschneidet sich")
        if {e.get("slug") for e in merged["offen"]} | \
           {e.get("slug") for e in merged["vorlauf"]} != set(slugs):
            raise SystemExit("Partition deckt den Vorrat nicht ab")
        try:
            from faktenfrische import queue_invariante
            probleme = queue_invariante(merged)
        except ImportError:
            probleme = []   # synthetisches Repo ohne den Schreiber
        if probleme:
            raise SystemExit("Queue widersprüchlich: " + "; ".join(probleme))
if json_datei:
    text = json.dumps(merged, ensure_ascii=False, indent=2) + "\n"
else:
    import yaml
    text = yaml.safe_dump(merged, allow_unicode=True, sort_keys=False,
                          default_flow_style=False)
path.write_text(text, encoding="utf-8")
PYFAKT
          then
            git add -- "$f"
            echo "    ↪ Faktenfrische-Struktur-Merge: beide Stände vereinigt ($f)."
          else
            echo "    ↪ Faktenfrische-Konflikt: Merge nicht belegbar – sichtbarer Stopp ($f)."
            safe=0
          fi
          ;;
        data/faktenfrische_befunde_state.json|BEFUND-AKTE.md|F4-ENTSCHEIDUNGSVORLAGE.md)
          # PROJEKTIONEN FOLGEN IHRER QUELLE (#1625): Befundzustand, Akte
          # und F4-Vorlage sind ABLEITUNGEN aus Queue/Entscheidungen, die in
          # derselben Konfliktwelle oben strukturell gemergt wurden. Hier
          # gewinnt die frische Fassung (--theirs); der Nachzugs-Haken nach
          # der Schleife erzeugt alle drei sofort aus den gemergten Quellen
          # neu. Fehlt der Generator (synthetisches Repo), bleibt die frische
          # Fassung stehen – projections carry no unique information.
          if git checkout --theirs -- "$f" >/dev/null 2>&1; then
            git add -- "$f"
            FAKTENFRISCHE_ABLEITUNG=1
            echo "    ↪ Faktenfrische-Projektion: frische Fassung übernommen, Ableitung folgt ($f)."
          else
            safe=0
          fi
          ;;
        data/research/artikel/*)
          # Recherchedossiers bleiben laufbezogene Einzelartefakte (#497).
          # Artikel unter content/ und die Befund-Queue oben bleiben tabu.
          git checkout --theirs -- "$f" >/dev/null 2>&1 || safe=0
          git add -- "$f"
          ;;
        data/social/kalender/*|static/kalender/*)
          # REPARATUR 04.10.2026 (Issue #547 – „Shorts-Schmiede“ rot an
          # „Stand sichern“, Vorgang WF-C545):
          #   Social-Autopilot (alle 2 h, u. a. 05:20 UTC) und Shorts-Schmiede
          #   (Di/Sa 05:20 UTC – BEWUSST dieselbe Taktminute, damit Video- und
          #   Text-Produktion sich nicht im Runner drängeln) schreiben beide am
          #   Ende ihres Laufs `scripts/social_calendar.py --build` und damit
          #   JEDEN Kanal-Kalender unter data/social/kalender/*.md/*.ics sowie
          #   dessen öffentliche Kopie static/kalender/*.ics + index.html neu.
          #   Starten beide Läufe in derselben Taktminute (Run 37116487089,
          #   03.10.2026, 12:27 UTC), kollidiert der Rebase exakt auf diesen
          #   Dateien – obwohl KEINE redaktionelle Information drinsteckt.
          #   Diese Dateien sind REINE ABLEITUNGEN aus den versionierten
          #   Quellen (data/social/schedule.yaml, state.yaml, channels.yaml,
          #   video_state.yaml): `--build` schreibt sie bei JEDEM Lauf
          #   vollständig neu, nichts darin wird von Hand gepflegt oder
          #   akkumuliert. Ein Konflikt ist also nie fachlich – es gewinnt
          #   deterministisch der frische Lauf (--theirs); der jeweils
          #   nächste Lauf (spätestens in 2 h) schreibt ohnehin wieder exakt
          #   denselben Stand aus denselben Quellen. Die Quelldateien selbst
          #   (schedule.yaml, state.yaml, video_state.yaml) sind NICHT Teil
          #   dieses Musters und bleiben bei echten Konflikten ein harter Stopp.
          git checkout --theirs -- "$f" >/dev/null 2>&1 || safe=0
          git add -- "$f"
          ;;
        data/reserve-readiness.json|data/covers_manifest.json)
          # REPARATUR 15.09.2026 (Issue #295 – „Content-Reserve rot trotz
          # gesundem Inhalt“):
          #   Diese beiden Dateien sind REINE MASCHINEN-ARTEFAKTE und werden von
          #   JEDEM schreibenden Workflow bei jedem Lauf komplett neu erzeugt:
          #     * data/reserve-readiness.json – hash-gesichertes Reife-Zertifikat
          #       des Reserve-Pools (reserve_readiness.py),
          #     * data/covers_manifest.json   – Cover-Fingerprints
          #       (generate_covers.py / check_covers.py).
          #   Der content-reserve-Lauf (03:25 UTC) schrieb sein Zertifikat genau
          #   in dem Moment nach main, in dem ein paralleler Lauf (Deploy/
          #   Auslieferung) dieselbe Datei committete. Der Rebase-Konflikt brach
          #   den Push ab -> der ganze Lauf wurde rot, obwohl Pool und Content
          #   gesund waren (Run 34949097389, 15.09.2026, 10:50 UTC).
          #   Auflösung = letzter Schreiber gewinnt (--theirs = der frische Lauf,
          #   dessen Ergebnis gerade gepusht wird). Die Dateien sind hash- bzw.
          #   rein generiert: kein fachlicher Merge nötig, kein Datenverlust,
          #   weil der jeweils nächste Lauf sie ohnehin vollständig neu schreibt.
          if git checkout --theirs -- "$f" >/dev/null 2>&1; then
            if [ "$f" != "data/reserve-readiness.json" ] || \
               python3 - "$f" "$(dirname "${BASH_SOURCE[0]}")" <<'PYVERIFY'
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(sys.argv[2]).resolve()))
from reserve_artifacts import read_object
read_object(pathlib.Path(sys.argv[1]))
PYVERIFY
            then
              git add -- "$f"
            else
              safe=0
            fi
          else
            safe=0
          fi
          ;;
        content/posts/*-heizoel-preise-2026-so-findest-du-den-optimalen-kaufzeitpu/index.md|content/posts/*-oekostrom-anbieter-wechseln-sicher-gruen-und-bezahlbar/index.md|content/posts/*-kreditkarte-ohne-jahresgebuehr-die-besten-kostenlosen-karten/index.md)
          # #1207: Heizöl und Ökostrom fielen zurück; der Kreditkarten-Draft
          # wurde ebenfalls geändert und enthielt in beiden Fassungen Befunde.
          # Auch ein Reserve-Flag bedeutet hier KEINEN Vorrang für eine alte
          # Bot-Fassung. Beide Seiten sichern und redaktionell abgleichen;
          # die generische Reserve-/Bestandspolitik darf keine verwerfen.
          echo "    ↪ Faktenfrische-Konflikt: redaktionelle Artikel-Fassungen prüfen; keine automatische Übernahme ($f)."
          safe=0
          ;;
        content/posts/*/index.md)
          # REPARATUR 15.09.2026 (Issue #295):
          # Reserve-Kandidaten (draft: true + reserve: true) sind bis zur
          # Veröffentlichung MASCHINENVERWALTET: nur die Reserve-Stufe darf sie
          # schreiben, ihr Zertifikat (sha256) gilt exakt für diese Bytes. Trifft
          # der Rebase hier auf einen Konflikt, hat ein parallel laufender
          # Korpus-Heiler eine stale Kopie des Kandidaten angefasst. Richtig ist
          # dann: der frische Reserve-Lauf gewinnt (--theirs) – sonst passt das
          # gerade geschriebene Zertifikat nicht mehr zum Inhalt.
          # HARTER STOFF bleibt hart: Die Regel greift NUR, wenn BEIDE Seiten
          # unmissverständlich Reserve-Entwürfe sind (reserve: true und KEIN
          # draft: false). Live-Artikel, Re-Queue-Posts und Hand-Entwürfe lösen
          # weiterhin den harten Stopp aus (kein Blind-Merge über Content).
          if python3 -c '
import re, subprocess, sys
path = sys.argv[1]
def stage(n):
    r = subprocess.run(["git", "show", f":{n}:{path}"],
                       capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None
def is_reserve_draft(text):
    if not text:
        return False
    fm = text.split("---", 2)[1] if text.startswith("---") else ""
    if re.search(r"(?m)^draft:\s*false\s*$", fm):
        return False
    return bool(re.search(r"(?m)^reserve:\s*(true|yes|1)\s*$", fm))
sys.exit(0 if is_reserve_draft(stage(2)) and is_reserve_draft(stage(3)) else 1)
' "$f"; then
            git checkout --theirs -- "$f" >/dev/null 2>&1 || safe=0
            git add -- "$f"
          elif [ "$GIT_SYNC_RESERVE_POLICY" = "reserve-verwaltet" ] \
               && [ "$(konflikt_seite "$f" 1)" = "reserve-entwurf" ]; then
            # REPARATUR 08.10.2026 (Issue #661, Content-Reserve):
            #   Der nächtliche Reserve-Lauf veredelt 6–15 Pool-Entwürfe über
            #   45–90 Minuten und hebt sie dabei auf das Tagesdatum
            #   (Ordner-Umbenennung). In derselben Zeit fassen andere Bot-
            #   Ketten dieselben Entwürfe an. Trifft der Rebase danach auf
            #   eine Seite, die es auf main gar nicht mehr gibt (umbenannt,
            #   vom Janitor ausgemustert), war das bisher ein HARTER Stopp –
            #   obwohl auf main nichts zu verlieren war. Zehn von zwölf
            #   Läufen starben daran, ohne dass ein Log die Klasse nannte.
            #   Zwei Fälle sind jetzt entscheidbar, beide VERLIEREN NICHTS:
            #     a) main kennt den Pfad nicht mehr (stufe2 = fehlt):
            #        Der Entwurf dieses Laufs gewinnt – auf main existiert
            #        keine Fassung, die überschrieben werden könnte.
            #     b) main hat den Kandidaten inzwischen VERÖFFENTLICHT
            #        (stufe2 = veroeffentlicht): Ein LIVE-Artikel ist
            #        unantastbar, die fremde Fassung gewinnt (--ours) und der
            #        Pfad wandert ins Nachheil-Protokoll – die Reserve-
            #        Zertifizierung misst ihn ohnehin neu.
            #   Voraussetzung in BEIDEN Fällen: die Basis (Stufe 1) war ein
            #   Reserve-Entwurf. Damit bleibt jeder LIVE-Artikel, jeder
            #   Hand-Entwurf und jeder Bestands-Artikel außen vor.
            #   OPT-IN: Nur die Content-Reserve setzt diese Politik; für alle
            #   anderen Aufrufer bleibt es beim harten Stopp (Default hart).
            if [ "$(konflikt_seite "$f" 2)" = "fehlt" ] \
               && [ "$(konflikt_seite "$f" 3)" = "reserve-entwurf" ]; then
              git checkout --theirs -- "$f" >/dev/null 2>&1 || safe=0
              git add -- "$f"
              POOL_UEBERNOMMEN=$(( POOL_UEBERNOMMEN + 1 ))
              echo "    ↪ Pool-Stand gewinnt: $f (auf main nicht mehr vorhanden)"
            elif [ "$(konflikt_seite "$f" 2)" = "veroeffentlicht" ] \
                 && [ "$(konflikt_seite "$f" 3)" = "reserve-entwurf" ]; then
              git checkout --ours -- "$f" >/dev/null 2>&1 || safe=0
              git add -- "$f"
              nachheilung_vormerken "$f"
              BESTAND_UEBERNOMMEN=$(( BESTAND_UEBERNOMMEN + 1 ))
              echo "    ↪ Veröffentlicht: $f (Live-Fassung von main gewinnt)"
            else
              safe=0
            fi
          elif [ "$GIT_SYNC_BESTAND_POLICY" = "bestand-gewinnt" ] \
               && bestand_konflikt_abgebbar "$f"; then
            # REPARATUR 05.10.2026 (Issue #590, Vorgang WF-A535):
            # Ein BESTANDS-Artikel wurde parallel fremd bearbeitet (Mensch per
            # PR, Deploy-Heilung, Bestands-Workflow), während dieser Lauf ihn
            # maschinell geheilt hat. Beide Seiten sind legitim – aber nur eine
            # ist unwiederbringlich: der fremde TEXT. Die Heilung dieses Laufs
            # ist deterministisch und auf dem neuen Text in Sekunden erneut
            # herstellbar.
            # Deshalb: der fremde (neuere) Stand gewinnt (`--ours` = origin),
            # der Pfad wandert ins Nachheil-Protokoll, und `nachheilung.py`
            # zieht die Heilung unmittelbar danach auf dem neuen Text nach.
            # Diese Klasse ist OPT-IN (GIT_SYNC_BESTAND_POLICY) – ohne die
            # Variable bleibt es beim harten Stopp.
            git checkout --ours -- "$f" >/dev/null 2>&1 || safe=0
            git add -- "$f"
            nachheilung_vormerken "$f"
            BESTAND_UEBERNOMMEN=$(( BESTAND_UEBERNOMMEN + 1 ))
            echo "    ↪ Bestand gewinnt: $f (fremde Fassung übernommen, Heilung wird nachgezogen)"
          else
            safe=0
          fi
          ;;
        *)
          safe=0
          ;;
      esac
    done <<< "$conflicts"

    if [ "$safe" -ne 1 ]; then
      echo "  rebase: enthält nicht automatisch lösbare Dateien – kein Blind-Merge."
      return 1
    fi

    if git diff --name-only --diff-filter=U | grep -q .; then
      echo "  rebase: Restkonflikte vorhanden – Abbruch."
      return 1
    fi

    # ABLEITUNGEN SOFORT NACHZIEHEN (#1625): Die Quellen dieser Welle sind
    # oben strukturell gemergt – Befundzustand, Akte und F4-Vorlage werden
    # hier und jetzt aus dem gemergten Stand neu erzeugt, damit keine
    # Projektion hinter der Quelle zurückbleibt (genau das meldet die
    # Nachlauf-Wache später als „veraltet auf main“). Best effort: Scheitert
    # ein Generator, bleibt die frische Fassung aus dem Konflikt stehen und
    # der Nachlauf (befund-akte-nachziehen.yml) holt den Rest.
    if [ "$FAKTENFRISCHE_ABLEITUNG" = "1" ]; then
      FAKTENFRISCHE_ABLEITUNG=0
      if command -v python3 >/dev/null 2>&1; then
        if [ -f scripts/faktenfrische_befund_akte.py ] && \
           ! python3 scripts/faktenfrische_befund_akte.py --schreiben \
               >/dev/null 2>&1; then
          echo "  rebase: Befund-Akte nicht neu ableitbar – frische Fassung bleibt (Nachlauf-Wache meldet den Rest)."
        fi
        if [ -f scripts/f4_entscheidungsvorlage.py ] && \
           ! python3 scripts/f4_entscheidungsvorlage.py >/dev/null 2>&1; then
          echo "  rebase: F4-Vorlage nicht neu ableitbar – frische Fassung bleibt (Nachlauf-Wache meldet den Rest)."
        fi
        for ab in data/faktenfrische_befunde_state.json BEFUND-AKTE.md F4-ENTSCHEIDUNGSVORLAGE.md; do
          [ -f "$ab" ] || continue
          if ! git diff --quiet -- "$ab" 2>/dev/null; then
            git add -- "$ab" || true
            echo "  rebase: Ableitung neu erzeugt: $ab"
          fi
        done
      fi
    fi

    # #590: Nach einer Abgabe an den Bestand kann der Bot-Commit vollständig
    # gegenstandslos sein (alle seine Änderungen sind im Zielstand bereits
    # enthalten oder wurden bewusst dem Bestand überlassen). `git rebase
    # --continue` bricht dann mit „No changes" ab und der komplette Rebase
    # bliebe stecken – obwohl es nichts mehr zu entscheiden gibt. Genau das
    # darf keinen roten Lauf erzeugen: der Commit wird übersprungen.
    if git diff --cached --quiet 2>/dev/null; then
      echo "  rebase: Commit nach Konfliktlösung gegenstandslos – wird übersprungen."
      GIT_EDITOR=true git rebase --skip 2>&1 | sed 's/^/  rebase: /' || true
    else
      GIT_EDITOR=true git rebase --continue 2>&1 | sed 's/^/  rebase: /' || true
    fi
  done

  # Der Rebase muss jetzt WIRKLICH beendet sein (kein rebase-merge/-apply
  # mehr vorhanden), sonst war die letzte Welle doch nicht heilbar.
  if [ -d "$(git rev-parse --git-path rebase-merge 2>/dev/null)" ] || \
     [ -d "$(git rev-parse --git-path rebase-apply 2>/dev/null)" ]; then
    echo "  rebase: trotz Konfliktlösung nicht abgeschlossen – Abbruch."
    return 1
  fi

  # #661: Auch eine übernommene Pool-Entscheidung steht sichtbar im Lauf.
  # Sie betrifft ausschließlich maschinenverwaltete Entwürfe; die Reserve
  # zertifiziert ihren Bestand ohnehin nach jedem Lauf neu.
  if [ "$POOL_UEBERNOMMEN" -gt 0 ]; then
    echo "::warning::git_sync.sh: $POOL_UEBERNOMMEN Reserve-Entwurf/Entwürfe "\
         "wurden übernommen (auf main nicht mehr vorhanden – Reservestand "\
         "gewinnt). Der Nachtlauf misst den Pool danach neu."
  fi

  # #590: Eine Abgabe an den Bestand ist kein Fehler, aber auch keine
  # Nebensache – sie steht sichtbar im Lauf und benennt den Nachheil-Auftrag.
  if [ "$BESTAND_UEBERNOMMEN" -gt 0 ]; then
    echo "::warning::git_sync.sh: $BESTAND_UEBERNOMMEN Bestands-Artikel wurden "\
         "parallel fremd bearbeitet – die fremde (neuere) Fassung gewinnt, "\
         "kein Text geht verloren. Die maschinelle Heilung wird auf dem neuen "\
         "Stand nachgezogen (Protokoll: $GIT_SYNC_NACHHEIL_LOG, Werkzeug: "\
         "python3 scripts/nachheilung.py --fix)."
    if [ -n "${GITHUB_STEP_SUMMARY:-}" ]; then
      {
        echo "### Bestands-Abgleich (WF-A535 #590)"
        echo ""
        echo "$BESTAND_UEBERNOMMEN Artikel wurden parallel fremd bearbeitet; die fremde Fassung gewinnt."
        echo "Die maschinelle Heilung wird auf dem neuen Textstand nachgezogen:"
        echo ""
        echo '```'
        cat "$GIT_SYNC_NACHHEIL_LOG" 2>/dev/null || true
        echo '```'
      } >> "$GITHUB_STEP_SUMMARY"
    fi
  fi
  return 0
}

# ------------------------------------------------------------------------
#  AUTOSTASH-REST SICHERN (21.12.2026, Vorgang WF-AFEB / #1350)
#
#  BEFUND: Der Faktenfrische-Lauf vom 21.12.2026 (Run 50798499224) hat seine
#  Tagesarbeit vollständig erledigt – Recherche, Fachprüfung, frischer
#  `faktencheck`, F4-Autopilot – und am Ende NICHT gepusht:
#      „Autostash konnte nach dem Rebase nicht wieder eingesetzt werden …
#       Kein Push."
#  Damit alterte `main` weiter, die Release-Scorecard maß dieselben 49
#  blockierten Artikel erneut und blieb rot – einen Tag länger, obwohl der
#  Lauf die Ursache an diesem Tag bereits behoben hatte.
#
#  URSACHE: `git rebase --autostash` stasht VOR dem Rebase JEDE ungetrackte
#  Änderung im Baum – auch solche, die mit diesem Commit nichts zu tun haben
#  (`faktenfrische-lauf.log`, halb geschriebene Ableitungen, Reste eines
#  Vor-Schritts). Kollidiert das Wiedereinsetzen mit dem neuen Stand, ist der
#  REBASE trotzdem fertig: der Auftrag (unser Commit) steht korrekt auf dem
#  frischen Stand, nur die Reständer passen nicht mehr in den Baum.
#  Zwei Git-Fassungen melden das unterschiedlich – 2.39 gibt Exit 0 und sagt
#  „Applying autostash resulted in conflicts." (der Baum bleibt mit
#  Konfliktmarkern liegen!), andere geben Exit ≠ 0. Beide Fälle endeten
#  bisher im Stillstand.
#
#  HEILUNG: Der Rebase-Erfolg wird anerkannt, die Reständer bleiben
#  BEWEISBAR im Stash (`git stash list`, nichts wird gelöscht), der Baum wird
#  auf HEAD zurückgesetzt – damit ist er sauber und die Notbremsen
#  (Konfliktmarker, JSON-Einfassung) prüfen den echten Stand. Der Push läuft.
#  Fail-closed: Liegt kein Stash-Eintrag vor, ist der Rest NICHT gesichert –
#  dann bleibt es beim harten Stopp.
# ------------------------------------------------------------------------
# Zählt die Stash-Einträge. Der Zähler ist der MASCHINENLESBARE Beweis, dass
# ein Autostash NICHT wieder eingesetzt wurde – unabhängig davon, wie die
# laufende Git-Version den Konflikt formuliert (26.12.2026: Der Läufer mit
# Git 2.4x schreibt „Your local changes are stashed, however applying them
# resulted in conflicts.", ältere Fassungen „Applying autostash resulted in
# conflicts." – die Textsuche unten sah deshalb im CI nichts, der Heiler lief
# nicht, und der Schritt färbte rot, obwohl der Stash den Rest sicher hielt).
# Ein erfolgreich eingesetzter Autostash wird von Git VERWORFEN, die Zahl der
# Einträge bleibt dann gleich; ein gescheiterter hinterlässt einen mehr.
stash_anzahl() {
  local n
  # `grep -c` druckt die Zahl auch bei 0 und endet dann mit Exit 1 – beides
  # wird hier zu einer reinen Zahl zusammengefasst, damit der Vergleich
  # unten nie auf einer leeren Zeichenkette rechnet.
  n=$(git stash list 2>/dev/null | grep -c . || true)
  printf '%s' "${n:-0}"
}

autostash_rest_sichern() {
  local dateien
  if ! git stash list 2>/dev/null | grep -q .; then
    return 1
  fi
  dateien=$(git diff --name-only --diff-filter=U 2>/dev/null | head -n 12 | tr '\n' ' ')
  git reset --hard -q HEAD 2>/dev/null || true
  echo "::warning::git_sync.sh: Reständer im Baum kollidierten beim Wiedereinsetzen "\
       "des Autostash (${dateien:-unbekannt}). Der Rebase selbst ist abgeschlossen "\
       "und der Commit wird gepusht; die Reständer liegen unverändert im Stash "\
       "('git stash list') – sie sind kein Auftrag dieses Commits und werden vom "\
       "nächsten Lauf neu erzeugt. Kein Tagesertrag geht verloren."
  return 0
}

rebase_gegen_origin() {
  local out ahead rebase_dir

  # 1) Aktuellen Stand holen – MIT Retry (die #233-Ursache war genau hier).
  fetch_mit_retry || return 1

  # 2) Rebase überhaupt nötig? (spart Autostash-Risiken im Normalfall)
  if ahead=$(git rev-list --count "HEAD..origin/$BRANCH" 2>/dev/null) \
     && [ "$ahead" -eq 0 ]; then
    echo "  rebase: origin/$BRANCH nicht weitergelaufen – kein Rebase nötig."
    return 0
  fi

  # 3) Rebase mit Autostash gegen den frischen Stand.
  local stash_vorher
  stash_vorher=$(stash_anzahl)
  if ! out=$(git rebase --autostash "origin/$BRANCH" 2>&1); then
    printf '%s\n' "$out" | sed 's/^/  rebase: /'
    rebase_dir=$(git rev-parse --git-path rebase-merge 2>/dev/null || true)
    if [ -d "$rebase_dir" ] || [ -d "$(git rev-parse --git-path rebase-apply 2>/dev/null || true)" ]; then
      # #590: Die Dateiliste ist die Diagnose. Sie wird VOR dem Abbruch
      # gesichert, damit die Annotation (und damit das Fehlerticket) die
      # Wahrheit nennt, statt zu API-Keys und GitHub-Status zu raten.
      local offene
      offene=$(git diff --name-only --diff-filter=U 2>/dev/null | head -n 12 | tr '\n' ' ')
      if auto_resolve_generated_rebase_conflicts; then
        echo "  rebase: generierte Bot-Artefakt-Konflikte automatisch gelöst."
        return 0
      fi
      # #661: Vor dem Abbruch sagt das Log, WELCHE Klasse hier blockiert –
      # Dateinamen allein haben zehn Nächte lang zu keiner Heilung geführt.
      konflikt_diagnose
      git rebase --abort 2>/dev/null || true
      SYNC_FAIL_URSACHE=konflikt
      echo "::error::git_sync.sh: Rebase-Konflikt gegen origin/$BRANCH "\
           "(ein paralleler Workflow hat dieselben Zeilen geändert). "\
           "Betroffen: ${offene:-unbekannt}. "\
           "Kein Push – Arbeitsstand bleibt lokal sauber. "\
           "Nur echte Content-Konflikte benötigen manuelles Mergen; "\
           "geeignete Report-/JSONL-Konflikte werden automatisch geheilt; "\
           "Belegketten bleiben ein harter Konflikt. "\
           "Bestands-Artikel kann der Aufrufer per "\
           "GIT_SYNC_BESTAND_POLICY=bestand-gewinnt abgeben (WF-A535 #590)."
    elif printf '%s' "$out" | grep -qi 'autostash'; then
      # Extremfall: Rebase selbst ok, aber das Wiedereinsetzen des Autostash
      # stand in Konflikt. Die Änderungen liegen sicher im Stash – laut
      # melden statt halb zurücklassen.
      # Der Rebase selbst ist durch (kein rebase-merge/-apply mehr): der
      # Commit steht auf dem frischen Stand. Nur die Reständer passen nicht
      # mehr – sie bleiben im Stash, der Push darf deshalb laufen (21.12.2026).
      if autostash_rest_sichern; then
        return 0
      fi
      SYNC_FAIL_URSACHE=autostash
      echo "::error::git_sync.sh: Autostash konnte nach dem Rebase nicht "\
           "wieder eingesetzt werden. Die lokalen Änderungen liegen sicher "\
           "im Stash ('git stash list') – bitte aufräumen und erneut laufen "\
           "lassen. Kein Push."
    else
      SYNC_FAIL_URSACHE=rebase
      echo "::error::git_sync.sh: Rebase gegen origin/$BRANCH ohne Konflikt-"\
           "Marker gescheitert (siehe rebase-Ausgabe oben). Kein Push."
    fi
    return 1
  fi
  printf '%s\n' "$out" | sed 's/^/  rebase: /'
  # Git 2.39 (CI: ubuntu-24.04) meldet einen gescheiterten Autostash mit
  # Exit 0 und hinterlässt Konfliktmarker im Baum. Ohne diese Zeile hielte
  # git_sync den Lauf für sauber und die nächsten Schritte arbeiteten in
  # einem Konfliktbaum (21.12.2026, WF-AFEB).
  local autostash_rest=0
  if printf '%s' "$out" | grep -qi 'Applying autostash resulted in conflicts' \
     || printf '%s' "$out" | grep -qi 'applying them.*resulted in conflicts'; then
    autostash_rest=1
  fi
  if [ "$autostash_rest" -eq 0 ] && [ "$(stash_anzahl)" -gt "${stash_vorher:-0}" ]; then
    # Der Stash ist gewachsen und niemand hat ihn angelegt: Das ist der
    # zurückgelassene Autostash. Kein Textvergleich, sondern Zustand.
    autostash_rest=1
  fi
  if [ "$autostash_rest" -eq 1 ]; then
    if ! autostash_rest_sichern; then
      SYNC_FAIL_URSACHE=autostash
      echo "::error::git_sync.sh: Autostash-Konflikt ohne gesicherten "\
           "Stash-Eintrag – kein Push (fail-closed)."
      return 1
    fi
  fi
  return 0
}

# ========================================================================
#  Synchronisieren ALS GANZES mit Runden-Logik:
#    Runde = fetch(+Retry) → rebase(Selbstheilung) → push
#  Schlägt ein Teil ab (paralleler Bot, Transient), wird die Runde
#  wiederholt – bis zu GIT_SYNC_TRIES Mal mit exponentiellem Backoff.
# ========================================================================
sync_und_push() {
  local runde out letzte_diag=""
  for (( runde = 1; runde <= GIT_SYNC_TRIES; runde++ )); do
    SYNC_FAIL_URSACHE=""

    if rebase_gegen_origin; then
      # VOLLQUALIFIZIERTES ZIEL (#329): `HEAD:$BRANCH` als Kurzrefname ist
      # bei detached HEAD (CI-Standard) und fehlendem Remote-Ref nicht
      # auflösbar (Exit 128: "You must fully qualify the ref").
      # refs/heads/$BRANCH ist deterministisch – erzeugt das Ref, falls es
      # (als gelöscht) nicht mehr existiert.
      konfliktmarker_notbremse push || return 1
      json_einfassung_notbremse push || return 1
      if out=$(git push origin "HEAD:refs/heads/$BRANCH" 2>&1); then
        saeubere_git_diagnose "$out" | sed 's/^/  push: /'
        return 0
      fi
      out=$(saeubere_git_diagnose "$out")
      printf '%s\n' "$out" | sed 's/^/  push: /'
      letzte_diag=$(printf '%s\n' "$out" | grep -E 'fatal:|error:|! \[rejected\]|! \[remote rejected\]|remote:' | tail -n 1 | tr -s ' ' | cut -c 1-180 || true)
      if ist_schutz_fehler "$out"; then
        SYNC_FAIL_URSACHE=schutz
        echo "::error::git_sync.sh: Push auf origin/$BRANCH von "\
             "Branch-Schutz/Ruleset abgelehnt (Ursache: schutz) – kein Retry "\
             "sinnvoll, dieselbe Regel lehnt wieder ab. Häufigste Ursache: "\
             "verlangter Status-Check OHNE Bypass-Akteur (Pflicht-Checks gelten "\
             "auch für direkte Pushes). Reparatur: "\
             "docs/PFLICHT-CHECK-RUNBOOK.md, „Direkte Pushes“."
        return 1
      fi
      if ist_auth_fehler "$out"; then
        SYNC_FAIL_URSACHE=auth
        echo "::error::git_sync.sh: Push auf origin/$BRANCH abgelehnt "\
             "(Auth/Berechtigung) – kein Retry sinnvoll. Prüfe "\
             "'contents: write' im Workflow, Branch-Schutz und den Token."
        return 1
      fi
      if ist_push_rennen "$out"; then
        SYNC_FAIL_URSACHE=push_rennen
      else
        SYNC_FAIL_URSACHE=netzwerk
        # #1244–#1246: fetch lief über HTTP/2 oft noch durch, erst der Push
        # scheiterte an HTTP/2-Stream-/5xx-Transients → Fallback auch hier.
        aktiviere_http_fallback
      fi
      echo "  push: Versuch $runde/$GIT_SYNC_TRIES fehlgeschlagen "\
           "(Klasse: $SYNC_FAIL_URSACHE) – angleichen und erneut versuchen."
    else
      case "$SYNC_FAIL_URSACHE" in
        ref_fehlt)
          # #329: Das Ziel-Ref existiert remote nicht (zwischenzeitlich
          # gelöschte Branch, Probe-Tag, aufgeräumte Feature-Branch).
          # Kein Retry bringt es zurück – der VOLLQUALIFIZIERTE Push
          # legt es neu an (Branch-Trigger: erwünschtes Verhalten).
          # Tag-Triggers sind oben (Tag-Trigger-Schutz) schon abgefangen,
          # hier kann nur eine echte Branch anstehen.
          echo "  push: Rettungsanker – Ziel-Ref remote nicht vorhanden,"
          echo "        neu anlegen per vollqualifiziertem Refname (refs/heads/$BRANCH) …"
          konfliktmarker_notbremse push || return 1
          json_einfassung_notbremse head || return 1
          if out=$(git push origin "HEAD:refs/heads/$BRANCH" 2>&1); then
            printf '%s\n' "$out" | sed 's/^/  push: /'
            echo "  push: Rettungsanker erfolgreich (Ziel-Ref neu angelegt)."
            return 0
          fi
          printf '%s\n' "$out" | sed 's/^/  push: /'
          if ist_schutz_fehler "$out"; then
            SYNC_FAIL_URSACHE=schutz
            echo "::error::git_sync.sh: Auch der Rettungsanker-Push (Ref neu"
            echo "   anlegen) wurde von Branch-Schutz/Ruleset abgelehnt"
            echo "   (Ursache: schutz) – kein Retry sinnvoll. Reparatur:"
            echo "   docs/PFLICHT-CHECK-RUNBOOK.md, „Direkte Pushes“."
            return 1
          fi
          if ist_auth_fehler "$out"; then
            SYNC_FAIL_URSACHE=auth
            echo "::error::git_sync.sh: Auch der Rettungsanker-Push (Ref neu"
            echo "   anlegen) wurde abgelehnt (Auth/Berechtigung) – kein"
            echo "   Retry sinnvoll."
            return 1
          fi
          ;;
        netzwerk)
          # RETTUNGSANKER: Der fetch ist an Netzwerk/Transient gescheitert.
          # Ist origin/$BRANCH gar nicht weitergelaufen (sehr wahrscheinlich
          # bei einem Gesamt-Ausfall), ist ein direkter Push trotzdem ein
          # sauberes Fast-Forward – dann bleibt der Lauf grün.
          echo "  push: Rettungsanker – direkter Push-Versuch ohne fetch …"
          # VOLLQUALIFIZIERT (#329): ohne refs/heads/-Präfix scheitert der
          # Rettungsanker bei detached HEAD + fehlendem Remote-Ref mit
          # Exit 128 – das war genau der #329-Todespfad.
          konfliktmarker_notbremse push || return 1
          json_einfassung_notbremse push || return 1
          if out=$(git push origin "HEAD:refs/heads/$BRANCH" 2>&1); then
            printf '%s\n' "$out" | sed 's/^/  push: /'
            echo "  push: Rettungsanker erfolgreich (origin war nicht weitergelaufen)."
            return 0
          fi
          printf '%s\n' "$out" | sed 's/^/  push: /'
          if ist_schutz_fehler "$out"; then
            SYNC_FAIL_URSACHE=schutz
            echo "::error::git_sync.sh: Auch der Rettungsanker-Push wurde von "\
                 "Branch-Schutz/Ruleset abgelehnt (Ursache: schutz) – kein Retry "\
                 "sinnvoll. Reparatur: docs/PFLICHT-CHECK-RUNBOOK.md, "\
                 "„Direkte Pushes“."
            return 1
          fi
          if ist_auth_fehler "$out"; then
            SYNC_FAIL_URSACHE=auth
            echo "::error::git_sync.sh: Auch der Rettungsanker-Push wurde "\
                 "abgelehnt (Auth/Berechtigung) – kein Retry sinnvoll."
            return 1
          fi
          ;;
        auth)
          return 1
          ;;
        *)
          # konflikt / rebase / autostash: gezielt gescheitert –
          # ein Repeat ändert daran nichts, kein Blind-Versuch.
          return 1
          ;;
      esac
    fi

    if (( runde < GIT_SYNC_TRIES )); then
      local w
      w=$(backoff_sekunden "$runde")
      echo "  sync: neue Runde in ${w} s (Versuch $(( runde + 1 ))/$GIT_SYNC_TRIES)…"
      sleep "$w"
    fi
  done

  SYNC_FAIL_URSACHE="${SYNC_FAIL_URSACHE:-netzwerk}"
  local diag_zusatz=""
  if [ -n "${letzte_diag:-}" ]; then
    diag_zusatz=" Letzte Git-Meldung: ${letzte_diag}."
  fi
  echo "::error::git_sync.sh: Synchronisation nach $GIT_SYNC_TRIES Runden "\
       "fehlgeschlagen (zuletzt: $SYNC_FAIL_URSACHE).${diag_zusatz} "\
       "Mögliche Ursachen: GitHub-Transient, paralleles Push-Rennen "\
       "(push_rennen), fehlende 'contents: write'-Berechtigung, "\
       "Branch-Schutz (Ruleset mit Pflicht-Check ohne Bypass-Akteur – "\
       "docs/PFLICHT-CHECK-RUNBOOK.md) oder ein zwischenzeitlich gelöschtes "\
       "Ziel-Ref (ref_fehlt)."
  return 1
}

# ========================================================================
#  WAHRHEITSPFLICHT #900: Kein Commit trägt einen READY-Nachweis,
#  dessen Bytes er nicht enthält
#    data/reserve-readiness.json belegt jeden gate-fertigen Reserve-
#    Entwurf mit der SHA-256 der exakten index.md. Schreibt ein Heiler
#    danach noch am Entwurf (Disclosure, Keywords, Pin-Texte), zeigt der
#    Nachweis auf Bytes, die es nicht mehr gibt. Der Fehler fällt erst
#    im nächsten Gate auf – und liest sich dort wie ein Content-Problem.
#
#    Am 30.10.2026 passiert: Der Pinterest-Watchdog heilte drei
#    zertifizierte Entwürfe und committete sie mit `git add -A`; der
#    Nachweis war im selben Commit schon falsch.
#
#    Deshalb zieht dieser Haken den Nachweis VOR dem Commit zurück
#    (`reserve_artifacts.py --withdraw-invalid`, keine Nachmessung) und
#    nimmt ihn in den Commit. Der Bestand wird dadurch nicht kleiner –
#    er wird nur nicht mehr behauptet. Nachgemessen wird dort, wo Hugo
#    und Hunspell wirklich laufen: in der Reserve-Kette.
#    Zweite Lehre aus demselben Tag: Fehlt PyYAML, gilt jede Zeile als
#    „nicht prüfbar“. Ein Rückzug auf dieser Grundlage hat den Vorrat
#    schon einmal von 6 auf 0 gesetzt. Exit 2 = Werkzeug fehlt = nichts
#    zurückziehen, nur melden.
# ========================================================================
reserve_nachweis_nachziehen() {
  local cert="data/reserve-readiness.json" ausgabe="" status=0
  [ -f "$cert" ] || return 0
  [ -f scripts/reserve_artifacts.py ] || return 0
  if [ "${DRY_RUN:-0}" = "1" ]; then
    echo "DRY_RUN – Reserve-Nachweis bleibt unangetastet."
    return 0
  fi
  if ! command -v python3 >/dev/null 2>&1; then
    echo "::warning::git_sync.sh: python3 fehlt – Reserve-Nachweis ungeprüft (kein Rückzug)."
    return 0
  fi
  ausgabe="$(python3 scripts/reserve_artifacts.py --withdraw-invalid 2>&1)" || status=$?
  if [ "$status" = "2" ]; then
    echo "::warning::git_sync.sh: Reserve-Nachweis nicht prüfbar – nichts zurückgezogen: $ausgabe"
    return 0
  fi
  if git diff --quiet -- "$cert"; then
    return 0
  fi
  echo "git_sync.sh: Reserve-Nachweis zurückgezogen (keine Nachmessung, Nachzertifizierung in der Reserve-Kette):"
  printf '%s\n' "$ausgabe" | head -n 2
  git add -- "$cert"
}

# ========================================================================
#  NOTBREMSE #864: Syntaxprüfung für die Dateien DIESES Commits
#    $1 = staged | push
#  Exit 0 = nichts zu prüfen oder alles gültig · 1 = kaputtes Skript
# ========================================================================
syntax_notbremse() {
  local modus="$1" dateien="" f fehler kaputt=0
  if ! command -v python3 >/dev/null 2>&1; then
    echo "::warning::git_sync.sh: python3 fehlt – Syntax-Notbremse (#864) übersprungen."
    return 0
  fi
  case "$modus" in
    staged)
      dateien=$(git diff --cached --name-only --diff-filter=ACMR -- '*.py' || true)
      ;;
    push)
      dateien=$(git diff --name-only "origin/$BRANCH...HEAD" -- '*.py' 2>/dev/null || true)
      ;;
  esac
  [ -n "$dateien" ] || return 0

  while IFS= read -r f; do
    [ -n "$f" ] || continue
    [ -f "$f" ] || continue
    if ! fehler=$(python3 -c '
import sys
pfad = sys.argv[1]
try:
    with open(pfad, encoding="utf-8") as fh:
        compile(fh.read(), pfad, "exec")
except SyntaxError as exc:
    print(f"{pfad}:{exc.lineno}: {type(exc).__name__}: {exc.msg}")
    sys.exit(1)
' "$f"); then
      echo "::error::git_sync.sh: Syntaxfehler – kein Commit/Push (Notbremse #864): $fehler"
      kaputt=1
    fi
  done <<< "$dateien"

  if [ "$kaputt" = "1" ]; then
    echo "::error::git_sync.sh: Mindestens ein Skript dieses Commits kompiliert nicht."\
         " Heilung: python3 scripts/skript_syntax_heiler.py --fix --commit"\
         " (letzte kompilierbare Fassung, Audit in data/skript_syntax_heilungen.jsonl)."
    return 1
  fi
  return 0
}

# ========================================================================
#  NOTBREMSE #1073+ (06.11.2026) – KONFLIKTMARKER: Kein Commit/Push mit
#  unaufgelöstem Merge, in JEDEM Dateityp.
#  Am 05.11.2026 landete ein unaufgelöst aufgelöster Merge in
#  BEFUND-AKTE.md und data/faktenfrische_befunde_state.json auf main
#  (PR #1088) – die Syntax-Notbremse (#864) sieht nur .py, der
#  Artefakt-Wächter nur data/** (JSON/JSONL/YAML) und Frontmatter, der
#  Deploy-Schritt nur content/layouts/static/hugo.toml. Der Block-Automat
#  (scripts/konfliktmarker_wache.py) prüft den GESTAGETEN Stand bzw. den
#  zu pushenden Diff über alle Dateitypen und meldet Datei und Zeile.
#  $1 = staged | push
# ========================================================================
konfliktmarker_notbremse() {
  local modus="$1"
  if ! command -v python3 >/dev/null 2>&1; then
    echo "::error::git_sync.sh: python3 fehlt – Konfliktmarker-Prüfung nicht möglich."
    return 1
  fi
  if [ ! -f scripts/konfliktmarker_wache.py ]; then
    echo "::error::git_sync.sh: Konfliktmarker-Wache fehlt – Prüfung nicht möglich."
    return 1
  fi
  case "$modus" in
    staged)
      python3 scripts/konfliktmarker_wache.py --staged
      ;;
    push)
      # Ohne Remote-Ref wird der vollständige HEAD geprüft, nicht der
      # möglicherweise von ihm abweichende Arbeitsbaum.
      if ! git rev-parse --verify -q "origin/$BRANCH" >/dev/null 2>&1; then
        echo "::warning::git_sync.sh: origin/$BRANCH nicht auflösbar – gesamter Bestand wird geprüft."
        python3 scripts/konfliktmarker_wache.py --head
        return $?
      fi
      python3 scripts/konfliktmarker_wache.py --range "origin/$BRANCH...HEAD"
      ;;
    *)
      return 0
      ;;
  esac
}

# ========================================================================
#  NOTBREMSE (22.11.2026) – TRIGGER-VERTRAG: Kein Commit/Push, der einen
#  Workflow etwas aufrufen lässt, das sein eigener paths-Filter nicht
#  auslöst (W1), oder der einen Filter auf eine verschwundene Datei zeigen
#  lässt (W2).
#
#    BEFUND: Am 21.11.2026 19:29 wurde `Skript-Syntax (liegender Stand)` auf
#    `main` rot (Run 44941227657, Schritt Trigger-Wache):
#    `code-selbstheilung.yml` rief `scripts/git_sync.sh` auf, ohne die Datei
#    in BEIDEN paths-Listen zu nennen. Geheilt hat es niemand, denn der
#    nächste Commit auf `main` (Automationslauf `Schaltwerk`, 5e8233e,
#    22.11. 08:45) wurde mit `GITHUB_TOKEN` gepusht – und Token-Pushes lösen
#    bei GitHub KEINE Folgeläufe aus. Der Befund stand damit über einen Tag
#    unbeobachtet auf `main` und färbte erst am nächsten fremden PR wieder
#    sichtbar rot (dieselbe Blindstelle, für die deploy-catchup.yml und
#    befund-akte-nachziehen.yml je einen Zeitlauf haben).
#
#    Dieser Haken schließt die Lücke an der Quelle, wo der Commit entsteht:
#    Er prüft den Trigger-Vertrag für genau die Pfade, die DIESER Commit
#    anfasst (`scripts/trigger_wache.py --bezogen-auf`). Damit gilt dieselbe
#    Grenze wie bei der Syntax-Notbremse (#864): Ein bereits roter
#    Fremdstand auf `main` blockiert keinen Lauf – gemessen wird die eigene
#    Änderung. Die Bestandsmessung bleibt, wo sie hingehört: im Gate
#    (skript-syntax.yml, dort seit 22.11.2026 zusätzlich als Zeitlauf, der
#    auch Token-Pushes abdeckt).
#
#    Geprüft wird nur, wer Prüfer oder Workflows anfasst (`.github/workflows`,
#    `scripts`, `tools`, `e2e`) – ein reiner Inhalts-Commit bleibt schnell.
#    Gelöschte Dateien zählen mit (`--diff-filter=ACMRD`): Sie sind der
#    W2-Fall, und `aufrufe()` sieht nur existierende Dateien.
#    Ohne python3 oder ohne Trigger-Wache wird gewarnt, nicht blockiert: Die
#    Notbremse darf die Automatisierung nicht an einem fehlenden Werkzeug
#    aufhalten (das Gate misst es ohnehin).
#  $1 = staged | push
# ========================================================================
trigger_notbremse() {
  local modus="$1" dateien="" f wache="scripts/trigger_wache.py"
  local -a bezug=() pfadmuster=('.github/workflows/*' 'scripts/*' 'tools/*' 'e2e/*')
  [ -f "$wache" ] || return 0
  if ! command -v python3 >/dev/null 2>&1; then
    echo "::warning::git_sync.sh: python3 fehlt – Trigger-Notbremse übersprungen."
    return 0
  fi
  case "$modus" in
    staged)
      dateien=$(git diff --cached --name-only --diff-filter=ACMRD -- "${pfadmuster[@]}" || true)
      ;;
    push)
      dateien=$(git diff --name-only --diff-filter=ACMRD "origin/$BRANCH...HEAD" \
                  -- "${pfadmuster[@]}" 2>/dev/null || true)
      ;;
    *)
      return 0
      ;;
  esac
  [ -n "$dateien" ] || return 0
  while IFS= read -r f; do
    [ -n "$f" ] || continue
    bezug+=(--bezogen-auf "$f")
  done <<< "$dateien"
  [ "${#bezug[@]}" -gt 0 ] || return 0
  if ! python3 "$wache" --check "${bezug[@]}"; then
    echo "::error::git_sync.sh: Trigger-Vertrag verletzt – kein Commit/Push (Notbremse)."\
         " Heilung: W1 → die aufgerufene Datei in BEIDE paths-Listen des Workflows"\
         " (push UND pull_request); W2 → den verwaisten Filtereintrag entfernen oder"\
         " die Datei wiederherstellen. Lokal: python3 scripts/trigger_wache.py --check"
    return 1
  fi
  return 0
}

# ========================================================================
#  ABGELEITETE BILDZEILEN NACHZIEHEN (Dauerheilung 30.10.2026)
#
#    Die Bildzeile der Top-20-Abbildungen ist ABGELEITET: aus Titel,
#    Kernsätzen und Abschnittsnamen (`caption_*` in
#    scripts/abbildungen_ableiten.py). Jede Textpflege – Titel-Gate, Casing,
#    Keyword-Optimizer, Lesbarkeit, Affiliate-Deep-Links, Duplikat-Wache –
#    lässt sie damit veralten, ohne dass jemand eine Abbildung anfasst.
#
#    Genau das ist am 30.10.2026 passiert: FF5 meldete auf main 21 Beiträge,
#    obwohl der Fehler in der Textpflege lag. Der Befund erschien dann in
#    JEDEM fremden Pull Request und blockierte Arbeit, die damit nichts zu
#    tun hatte (Blastradius-Klasse #676, nur andersherum).
#
#    Dieser Haken schließt die Lücke am Erzeuger: Wer Inhalt committet,
#    zieht die daraus abgeleitete Bildzeile im selben Commit nach. Gestagt
#    werden ausschließlich die von `--nachzug` GENANNTEN Pfade – kein
#    `git add -A`, keine fremde Arbeit. Fehler blockieren nie den Commit
#    (der Bestand geht vor); das harte Gate bleibt `--check` im Tageslauf
#    und in der PR-Suite.
#    $1 = staged (Vollbedienung, Standard) | push (--push-only)
# ========================================================================
# ========================================================================
#  KEIN COMMIT MIT ZUSAMMENGELEGTEN JSON-FASSUNGEN (04.12.2026)
#  ----------------------------------------------------------------------
#  DIE LÜCKE: `integrity_guard._doppelte_schluessel` erkennt „Chimären" –
#  zeilenweise übereinandergelegte Fassungen derselben Datei (erstmals #1039
#  am Siegel, am 02.12. an drei Dateien gleichzeitig). Die Prüfung lief aber
#  NUR im Gate, also NACH dem Merge und nach dem Bot-Commit. Genau dort, wo
#  die Chimäre entsteht (`git add -A` über einen automatisch zusammengeführten
#  Arbeitsbaum), hat sie niemand angesehen.
#
#  Am 02.12. war `main` deshalb rot: `package.json` mit `"ws": ">=8.23.0"`
#  UND `"ws": "8.23.1"` (kein gültiges JSON), der Schutz-Vertrag mit
#  doppeltem `seit` (GÜLTIGES JSON – fällt nur der Schlüsselprüfung auf) und
#  eine zerrissene Belegkette (Wettlauf; lokale Sperre und atomarer Ersatz).
#
#  Diese Notbremse steht deshalb HIER – im einzigen Push-Trichter – und
#  prüft beide Wege:
#    staged (Vollbedienung): was gerade committet werden soll
#    push   (--push-only)  : geänderte Dateien aus HEAD gegen origin;
#                            ohne Remote-Ref alle Dateien aus HEAD
#  Fail-closed: Ohne python3 oder ohne Wache kein Commit und kein Push.
#  Nach jedem Rebase vor dem Push erneut prüfen: der Commit kann sich ändern.
# ========================================================================
json_einfassung_notbremse() {
  local modus="${1:-staged}"
  if [ "${DRY_RUN:-0}" = "1" ]; then
    echo "DRY_RUN – JSON-Einfassung wird nicht geprüft."
    return 0
  fi
  if ! command -v python3 >/dev/null 2>&1; then
    echo "::error::git_sync.sh: python3 fehlt – JSON-Einfassung ungeprüft, kein Commit/Push."
    return 1
  fi
  if [ ! -f scripts/json_einfassung_wache.py ]; then
    echo "::error::git_sync.sh: json_einfassung_wache.py fehlt – Prüfung nicht möglich."
    return 1
  fi
  case "$modus" in
    staged)
      python3 scripts/json_einfassung_wache.py --staged
      ;;
    head)
      python3 scripts/json_einfassung_wache.py --head
      ;;
    push)
      # KEINE GEISELNAHME: gemessen wird nur, was dieser Push mitbringt.
      # Eine Chimäre, die schon vorher auf `main` lag, ist Sache des Gates –
      # sonst könnte kein Bot mehr heilen, weil der Heilungs-Commit an einem
      # fremden Altbefund hängen bliebe. Ohne auflösbares Remote-Ref wird
      # vollständig geprüft (lieber prüfen als raten – wie #900).
      if git rev-parse --verify -q "origin/$BRANCH" >/dev/null 2>&1; then
        python3 scripts/json_einfassung_wache.py --geaendert "origin/$BRANCH"
      else
        python3 scripts/json_einfassung_wache.py --head
      fi
      ;;
    *) echo "::error::git_sync.sh: unbekannter JSON-Prüfmodus: $modus"; return 1 ;;
  esac
}

# ========================================================================
#  ABGELEITETE REGISTER FOLGEN IHRER QUELLE – IM SELBEN COMMIT (02.12.2026)
#  ----------------------------------------------------------------------
#  DIE KLASSE, zum dritten Mal:
#    09.11.2026  `data/fachpruefung_register.yaml` – Heiler ändert Inhalt,
#                Ableitung blieb alt -> später roter Lieferketten-Job.
#    21.11.2026  `BEFUND-AKTE.md` – eigener Nachzug, eigene Sonderregel.
#    02.12.2026  `data/lcp_images.json` und `F4-ENTSCHEIDUNGSVORLAGE.md` –
#                beide liefen ihrer Quelle hinterher; der Regression-Job war
#                rot, obwohl der Bestand korrekt war (nur die Kopie war falsch).
#  Jedes Mal wurde die Klasse als Einzelfall geheilt. Der nächste Fall wäre
#  Nummer fünf. Deshalb steht der Nachzug jetzt HIER, im einzigen Push-
#  Trichter des Hauses (alle Bot-Commits laufen über git_sync.sh): Das
#  Verzeichnis in `abgeleitete_register.py` ist die Liste, `--push-only` zieht
#  sie alle nach und meldet, was sich geändert hat. Ein neues Register
#  braucht damit KEINEN neuen Workflow-Schritt mehr – nur einen Eintrag.
#
#  Heiler, kein Gate: Scheitert ein Schreiber, wird gewarnt und weiterge-
#  pusht. Was offen bleibt, meldet `abgeleitete_register.py --check` (und
#  damit `scripts/tests/test_abgeleitete_register.py`) hart.
#  $1 = staged | push  (nur `staged` zieht; bei `push` ist der Commit fertig)
# ========================================================================
abgeleitete_register_nachziehen() {
  local modus="${1:-staged}" ausgabe="" status=0 datei gezogen=0
  [ -f scripts/abgeleitete_register.py ] || return 0
  [ "$modus" = "staged" ] || return 0
  if [ "${DRY_RUN:-0}" = "1" ]; then
    echo "DRY_RUN – abgeleitete Register bleiben unangetastet."
    return 0
  fi
  if ! command -v python3 >/dev/null 2>&1; then
    echo "::warning::git_sync.sh: python3 fehlt – abgeleitete Register ungeprüft (kein Nachzug)."
    return 0
  fi
  ausgabe="$(python3 scripts/abgeleitete_register.py --push-only 2>&1)" || status=$?
  if [ "$status" -ne 0 ]; then
    echo "::warning::git_sync.sh: Nachzug abgeleiteter Register nicht möglich – sie bleiben, wie sie sind: $(printf '%s' "$ausgabe" | tail -n 2 | tr '\n' ' ')"
    return 0
  fi
  while IFS= read -r datei; do
    [ -n "$datei" ] || continue
    [ -f "$datei" ] || continue
    git add -- "$datei" || true
    gezogen=$((gezogen + 1))
  done < <(printf '%s\n' "$ausgabe" | sed -n 's/^ÄNDERUNG //p')
  if [ "$gezogen" -gt 0 ]; then
    echo "git_sync.sh: $gezogen abgeleitete(s) Register nachgezogen (kein neuer Inhalt):"
    printf '%s\n' "$ausgabe" | sed -n 's/^ÄNDERUNG /  ↻ /p' | head -n 6 || true
  fi
  return 0
}

abbildungen_nachziehen() {
  local modus="${1:-staged}" ausgabe="" status=0 datei gezogen=0
  [ -f scripts/abbildungen_ableiten.py ] || return 0
  if [ "${DRY_RUN:-0}" = "1" ]; then
    echo "DRY_RUN – Abbildungen bleiben unangetastet."
    return 0
  fi
  if ! command -v python3 >/dev/null 2>&1; then
    echo "::warning::git_sync.sh: python3 fehlt – Abbildungen ungeprüft (kein Nachzug)."
    return 0
  fi
  # In der Vollbedienung nur, wenn dieser Commit Inhalt anfasst: Ein reiner
  # Daten-Commit lässt den Bestand unberührt (und den Lauf schnell).
  if [ "$modus" = "staged" ] && \
     [ -z "$(git diff --cached --name-only -- 'content/' 2>/dev/null || true)" ]; then
    return 0
  fi
  ausgabe="$(python3 scripts/abbildungen_ableiten.py --nachzug 2>&1)" || status=$?
  if [ "$status" -ne 0 ]; then
    echo "::warning::git_sync.sh: Abbildungs-Nachzug nicht möglich – Bildzeilen bleiben, wie sie sind: $(printf '%s' "$ausgabe" | tail -n 2 | tr '\n' ' ')"
    return 0
  fi
  while IFS= read -r datei; do
    [ -n "$datei" ] || continue
    [ -f "$datei" ] || continue
    git add -- "$datei" || true
    gezogen=$((gezogen + 1))
  done < <(printf '%s\n' "$ausgabe" | sed -n 's/^ÄNDERUNG //p')
  if [ "$gezogen" -gt 0 ]; then
    echo "git_sync.sh: $gezogen abgeleitete Abbildungs-Datei(en) nachgezogen (kein neuer Inhalt):"
    printf '%s\n' "$ausgabe" | grep -E '^  ↻' | head -n 5 || true
  fi
  return 0
}

# ========================================================================
#  BEFUND-AKTE FOLGT IHRER QUELLE – IM SELBEN COMMIT (21.11.2026)
#  --------------------------------------------------------------
#  DIE KLASSE (#1229·#1251·#1252·#1266·#1267·#1271):
#    `BEFUND-AKTE.md` + `data/faktenfrische_befunde_state.json` sind eine
#    ABLEITUNG aus `data/faktenfrische_queue.json` und
#    `data/faktenfrische_entscheidungen.yaml`. Wer die Quelle committet,
#    ohne die Ableitung nachzuziehen, macht sie still alt. Sichtbar wurde es
#    erst Stunden später auf `main` – über die Nachlauf-Wache, die dafür ein
#    neues Issue öffnete. Fünf Nummern für einen Gegenstand waren die Folge.
#    Genau diese Lücke schließt `abbildungen_nachziehen` für Bildzeilen seit
#    dem 30.10.2026; die Akte hatte sie nicht.
#
#  WAS HIER PASSIERT (bewusst eng):
#    · Nur wenn DIESER Commit die Quelle anfasst (`content/posts/**`,
#      Faktenfrische-Queue/Entscheidungen/Scorecard-Siegel).
#    · Der Schreiber wird aufgerufen, danach werden AUSSCHLIESSLICH seine
#      beiden Artefakte gestagt – kein `git add -A`, keine fremde Arbeit.
#    · Fehler blockieren nie den Commit (der Bestand geht vor); das harte
#      Gate bleibt `scripts/abgeleitete_register.py --check` im PR-Pfad und
#      die Nachlauf-Wache auf `main`.
#    Der Schreiber ist idempotent auf Bytes (gleicher Inhalt → gleicher
#    Zeitstempel) – ein Commit ohne echte Änderung entsteht hier nicht.
#    $1 = staged (Vollbedienung) | push (--push-only)
# ========================================================================
faktenfrische_akte_nachziehen() {
  local modus="${1:-staged}" treffer="" status=0
  [ -f scripts/faktenfrische_befund_akte.py ] || return 0
  if [ "${DRY_RUN:-0}" = "1" ]; then
    echo "DRY_RUN – Befund-Akte bleibt unangetastet."
    return 0
  fi
  if ! command -v python3 >/dev/null 2>&1; then
    echo "::warning::git_sync.sh: python3 fehlt – Befund-Akte ungeprüft (kein Nachzug)."
    return 0
  fi
  case "$modus" in
    staged)
      treffer=$(git diff --cached --name-only 2>/dev/null | grep -E \
        '^(content/posts/|data/faktenfrische_queue\.json|data/faktenfrische_entscheidungen\.yaml|data/release_scorecard_state\.json|scripts/faktenfrische_befund_(akte|ledger)\.py)' \
        || true)
      ;;
    push)
      if git rev-parse --verify -q "origin/$BRANCH" >/dev/null 2>&1; then
        treffer=$(git diff --name-only "origin/$BRANCH...HEAD" 2>/dev/null | grep -E \
          '^(content/posts/|data/faktenfrische_queue\.json|data/faktenfrische_entscheidungen\.yaml|data/release_scorecard_state\.json|scripts/faktenfrische_befund_(akte|ledger)\.py)' \
          || true)
      else
        treffer="unbekannt"   # ohne Remote-Ref lieber prüfen als raten
      fi
      ;;
  esac
  [ -n "$treffer" ] || return 0
  # Schreibt nur, wenn die Projektion wirklich abweicht (Byte-Idempotenz).
  python3 scripts/faktenfrische_befund_akte.py --schreiben >/dev/null 2>&1 || status=$?
  if [ "$status" -ne 0 ]; then
    echo "::warning::git_sync.sh: Befund-Akte konnte nicht nachgezogen werden (Exit $status) – sie bleibt auf dem alten Stand; die Nachlauf-Wache meldet den Rest."
    return 0
  fi
  local gestagt=0 pfad
  for pfad in BEFUND-AKTE.md data/faktenfrische_befunde_state.json; do
    [ -f "$pfad" ] || continue
    if ! git diff --quiet -- "$pfad" 2>/dev/null; then
      git add -- "$pfad" || true
      gestagt=$((gestagt + 1))
      echo "  ↻ Befund-Akte nachgezogen: $pfad"
    fi
  done
  if [ "$gestagt" -gt 0 ]; then
    echo "git_sync.sh: Befund-Akte folgt ihrer Quelle (Ableitung, kein neuer Inhalt)."
  fi
  return 0
}

# ========================================================================
#  b) --push-only: nur rebasen und pushen
# ========================================================================
if [ "$PUSH_ONLY" = "1" ]; then
  # Fremd-Workflows committen selbst (`git add -A`). Ist darin eine
  # abgeleitete Bildzeile veraltet, wird sie hier nachgezogen und als
  # eigener Commit hinterhergeschoben – dieselbe Bauart wie die
  # Nachweis-Korrektur weiter unten (#900).
  abbildungen_nachziehen push
  if ! git diff --cached --quiet 2>/dev/null; then
    if git commit -q -m "chore(abbildungen): abgeleitete Bildzeilen nachgezogen (Textpflege)"; then
      echo "git_sync.sh: Abbildungs-Nachzug als eigener Commit angehängt."
    fi
  fi

  # 21.11.2026: Fremde Workflows committen selbst (`git add -A`). Steckt darin
  # eine geänderte Faktenfrische-Quelle ohne nachgezogene Befund-Akte, wird
  # die Ableitung hier als eigener Commit hinterhergeschoben – dieselbe
  # Bauart wie oben (#1229/#1251/#1252).
  faktenfrische_akte_nachziehen push
  if ! git diff --cached --quiet 2>/dev/null; then
    if git commit -q -m "chore(faktenfrische): Befund-Akte aus der Quelle nachgezogen"; then
      echo "git_sync.sh: Befund-Akte als eigener Commit angehängt."
    fi
  fi

  # 02.12.2026: Dasselbe für das GANZE Verzeichnis der Ableitungen – wer
  # selbst committet (Fremd-Workflow mit `git add -A`), bekommt die
  # Nachzügler hier als eigenen Commit hinterhergeschoben. Eine Regel,
  # fünf Register, kein weiterer Sonderfall in den Workflows.
  abgeleitete_register_nachziehen push
  if ! git diff --cached --quiet 2>/dev/null; then
    if git commit -q -m "chore(register): abgeleitete Register aus der Quelle nachgezogen"; then
      echo "git_sync.sh: abgeleitete Register als eigener Commit angehängt."
    fi
  fi

  # Nichts zu pushen? Dann ist alles gut (z. B. identischer Commit
  # eines parallelen Laufs) – kein Fehler.
  #
  # WICHTIG: Der Kurzschluss darf NUR greifen, wenn das Remote-Ref
  # tatsächlich auflösbar ist. Sonst würde ein nicht erreichbares oder
  # noch leeres Remote als "nichts zu pushen" durchgehen – genau die
  # Verschleierung, die dieses Skript abschaffen soll.
  if git rev-parse --verify -q "origin/$BRANCH" >/dev/null 2>&1; then
    if [ -z "$(git log "origin/$BRANCH..HEAD" --oneline)" ]; then
      echo "git_sync.sh: nichts zu pushen (HEAD ist bereits in origin/$BRANCH)."
      sync_ok
      exit 0
    fi
  else
    echo "  hinweis: origin/$BRANCH hier nicht auflösbar – Push wird trotzdem versucht."
  fi
  if [ "$DRY_RUN" = "1" ]; then
    echo "DRY_RUN – würde pushen:"; git log origin/"$BRANCH"..HEAD --oneline
    sync_ok
    exit 0
  fi
  # #900: Fremd-Workflows committen selbst (z. B. `git add -A`); ein
  # falscher Nachweis in diesem Commit wird hier korrigiert, bevor er
  # das Repository erreicht.
  if reserve_nachweis_nachziehen; then
    if ! git diff --cached --quiet -- data/reserve-readiness.json 2>/dev/null; then
      git commit -q -m "chore(reserve): ungültige READY-Nachweise zurückgezogen (keine Nachmessung) #900"
      echo "git_sync.sh: Nachweis-Korrektur als eigener Commit angehängt."
    fi
  fi
  syntax_notbremse push || exit 1        # #864: kein Push mit kaputtem Skript
  trigger_notbremse push || exit 1       # 22.11.2026: kein Push mit gebrochenem Trigger-Vertrag
  konfliktmarker_notbremse push || exit 1  # #1073+: kein Push mit Merge-Markern
  # 04.12.2026: Fremd-Workflows committen selbst (`git add -A`) und können
  # eine Chimäre längst im HEAD tragen – dann ist der Index sauber und die
  # Staged-Prüfung blind. Hier wird die zu pushende HEAD-Fassung geprüft.
  json_einfassung_notbremse push || exit 1  # kein Push mit zwei Fassungen
  sync_und_push    || exit 1
  echo "git_sync.sh: Push erfolgreich."
  sync_ok
  exit 0
fi

# ========================================================================
#  a) Vollständig: stagen, committen, rebasen, pushen
# ========================================================================
# #900: erst den Nachweis wahr machen, dann committen – der Rückzug
# gehört in denselben Commit wie die Änderung, die ihn ausgelöst hat.
reserve_nachweis_nachziehen || true

staged=0
for p in "$@"; do
  [ -n "$p" ] || continue
  if [ -e "$p" ] || [ -d "$p" ] || git ls-files --error-unmatch "$p" >/dev/null 2>&1; then
    if git add -- "$p"; then
      staged=$((staged + 1))
      echo "  + gestagt: $p"
    else
      echo "::warning::git_sync.sh: '$p' konnte nicht gestagt werden – übersprungen."
    fi
  else
    echo "  - übersprungen (nicht vorhanden): $p"
  fi
done

# 30.10.2026: Wer Inhalt committet, zieht die daraus abgeleitete Bildzeile
# in DENSELBEN Commit (kein neuer Satz, nur Ableitung) – sonst steht der
# Befund später bei einem fremden PR.
abbildungen_nachziehen staged

# 21.11.2026: Dasselbe für die Faktenfrische-Ableitung. Wer Queue,
# Entscheidungen, Scorecard-Siegel oder Bestand committet, zieht die
# Befund-Akte in DENSELBEN Commit – sonst meldet die Nachlauf-Wache sie
# Stunden später als „veraltet auf main“ (#1229/#1251/#1252).
faktenfrische_akte_nachziehen staged

# 02.12.2026: Das Verzeichnis in scripts/abgeleitete_register.py ist die
# EINE Liste der Ableitungen; sie folgen ihrer Quelle im selben Commit.
# Steht VOR dem Leer-Test, damit ein Nachzug einen sonst leeren Commit
# sichtbar macht (statt ihn still zu verwerfen).
abgeleitete_register_nachziehen staged

if [ "$staged" -eq 0 ] || git diff --cached --quiet; then
  echo "git_sync.sh: keine Änderungen – nichts zu committen."
  exit 0
fi

echo "git_sync.sh: committe $staged Pfad(e) auf '$BRANCH'…"
if [ "$DRY_RUN" = "1" ]; then
  git diff --cached --stat
  echo "DRY_RUN – kein Commit, kein Push."
  exit 0
fi

# #864: Kein Commit, der ein Skript syntaxkaputt macht. Die Staging-Ablage
# bleibt unangetastet (nur der Index wird geleert) – kein Halb-Zustand.
if ! syntax_notbremse staged; then
  git reset -q || true
  echo "::error::git_sync.sh: Commit abgebrochen (Syntax-Notbremse). Keine Änderung gepusht."
  exit 1
fi

# 22.11.2026: Kein Commit, der einen Workflow etwas aufrufen lässt, das sein
# eigener paths-Filter nicht auslöst (W1) – oder der einen Filter auf eine
# verschwundene Datei zeigen lässt (W2). Gemessen wird die eigene Änderung,
# nicht fremde Altlast (dieselbe Grenze wie #864).
if ! trigger_notbremse staged; then
  git reset -q || true
  echo "::error::git_sync.sh: Commit abgebrochen (Trigger-Notbremse). Keine Änderung gepusht."
  exit 1
fi

# #1073+: Kein Commit, der einen unaufgelösten Merge auf main schiebt –
# in JEDEM Dateityp (der Befund vom 05.11.2026, PR #1088).
if ! konfliktmarker_notbremse staged; then
  git reset -q || true
  echo "::error::git_sync.sh: Commit abgebrochen (Konfliktmarker-Notbremse). Keine Änderung gepusht."
  exit 1
fi

# 04.12.2026: Kein Commit mit zusammengelegten JSON-Fassungen (Chimären).
# Steht bewusst NACH den anderen Notbremsen: Syntax/Marker sind billiger und
# erklären den häufigeren Fall schneller.
if ! json_einfassung_notbremse staged; then
  git reset -q || true
  echo "::error::git_sync.sh: Commit abgebrochen (JSON-Einfassung). Eine Datei trägt zwei Fassungen – EINE wählen, nicht Kommas nachtragen. Reparatur: docs/BETRIEB-WARTUNGSLEITFADEN.md"
  exit 1
fi

git commit -m "$MSG"

sync_und_push    || exit 1

echo "git_sync.sh: Push erfolgreich."
sync_ok
