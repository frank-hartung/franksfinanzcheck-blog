#!/usr/bin/env bash
# ============================================================
#  HOST-ABNAHME (Timer-Lauf) – Evidenz vom n8n-Host, automatisch
#  ------------------------------------------------------------
#  WARUM ES DIESES SKRIPT GIBT (28.12.2026)
#  Die Host-Abnahme ist der einzige Schritt eines n8n-Upgrades, der
#  nicht in CI läuft: Sie misst den laufenden Stack auf dem Host
#  (Image == Pin, Whisper gesund, Ports nicht öffentlich, keine
#  produktiven Workflows aktiv, optionaler Webhook-Nachweis) und
#  schreibt eine JSON-Evidenz ohne Secrets nach data/n8n_abnahmen/.
#  Von Hand ist das ein Befehl pro Pin – vergessen heißt: Die
#  GitHub-Tageswache (n8n-Abnahme-Wache) alarmiert täglich. Dieser
#  Timer-Lauf schließt die Lücke dauerhaft: Nach einmaliger
#  Einrichtung (UPGRADE.md, Abschnitt 4, „Dauerbetrieb“) erzeugt der
#  Host die Evidenz selbst; kein Pin-Wechsel braucht mehr einen
#  manuellen Abnahme-Lauf.
#
#  PUSH-POLITIK (fail-safe)
#  Standardmäßig pusht dieses Skript NICHTS: Es schreibt die Evidenz
#  lokal und lässt das Ergebnis im Journal (journalctl -u
#  n8n-abnahme). Nur mit ABNAHME_PUSH=1 (Env-Datei
#  /etc/franksfinanzcheck/n8n-abnahme.env) wird zusätzlich
#  committet+gepusht – und auch dann nur eine BESTANDENE Abnahme:
#  Eine durchgefallene Evidenz ist ein Befund für den Operator
#  (Journal + systemd-Fehlzustand), kein Grund für nächtliche
#  Fehl-Commits; die GitHub-Tageswache alarmiert über die dann
#  fehlende/veraltete Evidenz ohnehin. Der Push braucht einen
#  dafür dedizierten Clone mit Deploy-Key (Schreibrecht) – der
#  manuelle Arbeits-Clone des Operators bleibt unangetastet.
#
#  EXIT-CODES: 0 = Abnahme bestanden (und, falls aktiviert, gepusht),
#  1 = Abnahme nicht bestanden oder Push fehlgeschlagen, 2 = Startfehler.
#  Bewusst ohne `set -e`: Die Exit-Codes werden ausgewertet, nicht
#  abgebrochen – ein Timer darf einen Befund melden, statt in einem
#  Zwischenschritt zu sterben.
# ============================================================
set -uo pipefail

# Repo-Wurzel relativ zu diesem Skript (tools/n8n/host/ → drei Ebenen hoch).
cd "$(cd "$(dirname "$0")/../../.." && pwd)" || exit 2

# Auf dem aktuellen Stand messen (best effort): Schlägt der Pull fehl
# (z. B. lokaler Bedienstand), wird der lokale Stand gemessen statt
# gar nichts – die Evidenz beschreibt dann genau diesen Stand.
if ! git pull --ff-only -q; then
  echo "n8n-abnahme: git pull fehlgeschlagen – lokaler Stand wird gemessen." >&2
fi

code=0
bash tools/n8n/abschalten.sh --abnahme || code=$?

# Push nur auf ausdrückliche Aktivierung und nur nach bestandener
# Abnahme (siehe „Push-Politik“ oben).
if [ "${ABNAHME_PUSH:-0}" = "1" ] && [ "$code" = "0" ]; then
  git add data/n8n_abnahmen/
  if git diff --cached --quiet; then
    echo "n8n-abnahme: Keine neue Evidenz zu committen."
  elif git commit -q -m "n8n: Host-Abnahme (automatisch, Timer)" && git push -q; then
    echo "n8n-abnahme: Evidenz committet und gepusht."
  else
    echo "n8n-abnahme: FEHLER beim Commit/Push der Evidenz (Details: git status)." >&2
    exit 1
  fi
fi

exit "$code"
