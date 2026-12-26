#!/usr/bin/env python3
"""
BOT-WATCHDOG – Profi-Agentur-Level Selbstüberwachung
====================================================

Erweitert den bisherigen Bot-Watchdog um:
  • Affiliate-Manager-Perspektive: Affiliate-Integritäts-Wache, Affiliate-Health
  • Pinterest-Experten-Perspektive: Token-Lebenszyklus, Watchdog-Liveness, Duplikat-Sperre
  • Robuste Live-Site-Prüfung (Redirects, Timeout, Retry)
  • Sichere Env-Handling (kein EOF-Collision)
  • Selftest + deterministische Checks

Checks:
  1a) META: Läuft die Produktions-Wache noch? (26h Fenster)
  1b) PUBLIKATIONSTAG-BILANZ: letzter abgeschlossener Mo/Mi/Fr
  2)  Skript-Syntax (py_compile)
  3)  Live-Site: neuester Artikel wirklich live?
  4)  TLS-Zertifikat (GitHub Pages)
  5)  Affiliate-Integritäts-Wache aktiv? (30h, nur FEHLERFREIE Läufe zählen)
  5b) Affiliate-Integrität: Befund aus dem Zustand, Frische per Herzschlag
      ODER fehlerfreiem Lauf (Reparatur #281 – siehe unten)
  6)  Pinterest-Watchdog aktiv? (30h)
  7)  Pinterest-Kanal (Token + Domain-Sperre + Frische) – MIT BESITZER
  8)  Content-Reserve Gesundheit (frisches Zertifikat + Hash der READY-Drafts)
  9)  Affiliate-Health Report Frische
  10) Pinterest-Kanal geparkt? (aktive Domain-Sperre)

ALARM-ROUTING (seit #272, 12.09.2026)
  Jeder Befund trägt einen BESITZER:
    · `auto`  – eine Maschine kann ihn heilen → Automations-Ticket
                (Label `bot-watchdog`), und nur diese Befunde füllen PROBLEMS.
    · `human` – nur ein Mensch kann ihn heilen → Fach-Ticket mit Runbook und
                Eskalationsleiter (z. B. `pinterest-token`, `pinterest-parked`).
  Menschliche Befunde öffnen und blockieren KEIN Automations-Ticket – genau
  das war die Sackgasse: „wird automatisch geschlossen, sobald alles grün
  ist" konnte nie eintreten, weil das Grün am Menschen hing (#251 → #272 → …).

HERZSCHLAG STATT BEFUND-ZEITSTEMPEL (Reparatur #281, 15.09.2026)
  Check 5b meldete „Integritäts-Wache schweigt: State 64 h alt" (P1) – obwohl
  die Wache jeden Tag fehlerfrei lief. Ursache: Der Zustand der Wache wurde
  „konvergent" geschrieben (nur bei geändertem Befund), sein Zeitstempel fror
  an ruhigen Tagen ein – und genau diesen als LEBENSZEICHEN zu lesen, war die
  Frische-Prüfung vom 12.09.2026. Ein Befund-Zeitstempel beweist keinen Lauf.
  Jetzt (dauerhaft, fail-safe):
    · Das Gate erneuert bei JEDEM Lauf den Herzschlag (`generated_at`) und
      schreibt `verdict_changed` als eigenes Feld (Befund ≠ Lebenszeichen).
    · 5b liest den BEFUND aus dem Zustand (rot bleibt rot) und belegt die
      FRISCHE per Herzschlag ODER per fehlerfreiem Lauf im 30-h-Fenster.
    · Bleibt der Herzschlag > 54 h alt trotz fehlerfreier Läufe, meldet der
      Watchdog genau das („Nachweis landet nicht im Repo") – statt eines
      Fehlalarms „Wache schweigt".
    · Check 5 wertet nur noch fehlerfreie Läufe: eine dauerhaft rote Wache
      ist kein Grün (C2: eine nicht ausgeführte Messung ist kein Grün).

ZWEI TAKTE – MELDETAKT AN DEN AUSFALL GEBUNDEN (#676, 10.10.2026)
  Der Watchdog lief einmal täglich um 08:30 UTC. Damit lag zwischen dem
  Beginn eines Ausfalls und seiner Entdeckung bis zu 23,5 Stunden. Am
  09.10.2026 fror die öffentliche Auslieferung 19 h 38 min ein – der ganze
  Ausfall fand zwischen zwei Watchdog-Läufen statt.
  Seit #676 gibt es deshalb zwei Takte in EINEM Workflow:
    · AUSFALL-TAKT  `--triage`, stündlich :05 UTC – read-only, misst nur die
      Ausfall-Klasse (1a Produktions-Wache, 2 Skript-Syntax, 3 Live-Site,
      3b Auslieferungs-Kette) und heilt den Live-Site-Befund selbst.
    · VOLL-LAUF     täglich 08:30 UTC – unverändert alle Checks inkl. Hugo,
      Reserve-Nachzertifizierung und Pinterest-Report.
  Die nicht gemessenen Checks stehen im Ausfall-Takt als ÜBERSPRUNGEN in der
  Env, niemals als OK (Vertrag C2: eine nicht ausgeführte Messung ist kein
  Grün). Der Meldetakt des Alarm-Routers ist an den AUSFALL gebunden, nicht
  an den Kalender: akute Befunde melden nach 0/1/6/24 h und danach alle 24 h,
  chronische Befunde behalten ihre 72-h-Kadenz (scripts/alert_router.py).

DRITTER AUSLÖSER FÜR DEN SCHLIESSPFAD (#1503, Option B, 24.12.2026):
  Ein grüner Deploy (`deploy.yml`, Job `watchdog-auto-close` nach
  `release-seal`) misst dieselbe Triage-SSOT sofort am Ende des Laufs statt
  erst zur nächsten vollen Stunde. Damit die Run-Historie während des
  noch laufenden Heil-Deploys nicht dessen blockierten Vorgänger meldet,
  kennt `run_all(triage=True, seit_lauf_id=…)` die Grenze `seit_lauf_id`:
  `deploy_blockade()` und `deploy_ausfall_spur()` werten nur abgeschlossene
  Läufe JÜNGER als dieser Referenzlauf. Die Historien-Korrektur sitzt damit
  in der Messung, nicht in einem nachträglichen Wegfiltern von Befunden.
  Der stündliche Ausfall-Takt und der Voll-Lauf bleiben das Sicherheitsnetz.

Exit-Codes:
  0 = Lauf ok (Befunde stehen in Env/Report; Meldung macht der Router)
  2 = Selbsttest defekt

Nutzung:
  python3 scripts/bot_watchdog.py --check      # nur prüfen (prüft + berichtet)
  python3 scripts/bot_watchdog.py --triage     # nur die Ausfall-Klasse (stündlicher Takt)
  python3 scripts/bot_watchdog.py --emit-env   # schreibt /tmp/bot_watchdog.env + /tmp/problems.txt
  python3 scripts/bot_watchdog.py --route      # meldet über scripts/alert_router.py
  python3 scripts/bot_watchdog.py --selftest
"""

import datetime
import glob
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from collections.abc import Sequence
from pathlib import Path
from urllib.parse import quote

BLOG_DIR = Path(__file__).parent.parent
sys.path.insert(0, str(BLOG_DIR / "scripts"))

# Import cadence guard as SSOT
try:
    import cadence_guard as cg
except ImportError:
    cg = None

# State-Vertrag der Affiliate-Wache: genau dieselbe Restmengen-Semantik wie
# das Gate und der Workflow. Historische Heilungen dürfen nie einen P1 öffnen.
from affiliate_integrity_state import unresolved_problems, state_contract_error

# Alarm-Router (SSOT für Besitz, Kadenz, Schließpfad – seit Issue #272)
try:
    import alert_router as ar
except ImportError:
    ar = None
import reserve_economy  # SSOT für Ziel und Alarmschwelle der Reserve (#393)
import reserve_gate

# Pinterest-Report-Provenienz als SSOT importieren. Der Watchdog darf einen
# alten, von einem anderen Bot mitgeschleppten Report nicht als aktuellen
# Grün-Nachweis werten (Root-Cause von Issue #390).
try:
    import pinterest_check as pinterest_audit
except ImportError:
    pinterest_audit = None

# Skript-Syntax: EINE Quelle der Wahrheit (Meldung #864, 25.10.2026). Die
# Regel „jedes Skript im Repo kompiliert" stand vorher zweimal hier – einmal
# als Check 2 und einmal als Selbsttest-Bedingung. Der Import scheitert
# nicht still: Fehlt die Wache, fällt `check_syntax` auf die eingebaute
# Prüfung zurück und der Befund nennt den fehlenden Baustein.
try:
    import skript_syntax_wache as syntax_wache
except ImportError:            # pragma: no cover – nur bei kaputtem Baum
    syntax_wache = None

REPORT_PATH = BLOG_DIR / "BOT-WATCHDOG-REPORT.md"
FINDINGS_PATH = Path("/tmp/bot_watchdog_findings.json")

# Kennzeichnung für Prüfungen, die der stündliche Ausfall-Takt bewusst nicht
# misst (#676 Teil 2). Der Wortlaut ist Vertragsbestandteil: Er darf weder
# „OK“ noch „WARN“/„FAIL“ enthalten, damit kein Schritt im Workflow eine
# übersprungene Messung als Grün oder als Befund liest (Vertrag C2).
TRIAGE_SKIP = "ÜBERSPRUNGEN (Ausfall-Takt – Voll-Lauf 08:30 UTC)"

# Wie alt ein Pinterest-Lagebild sein darf, bevor die Wache selbst zum Befund
# wird (ein veraltetes Bild ist kein Beweis für einen toten Kanal).
STATE_MAX_AGE_HOURS = 48

# Frische der Affiliate-Integritäts-Wache (täglich 06:00 MESZ).
#   · Der ZUSTAND (Herzschlag) darf bis 30 h alt sein – ein verpasster Lauf
#     oder ein ausgebliebener Push fällt so am nächsten Tag auf.
#   · Bleibt der Herzschlag länger als 54 h alt, obwohl die Wache fehlerfrei
#     lief, landet der Nachweis dauerhaft nicht im Repo → eigener Befund
#     (Reparatur #281: „Herzschlag vs. Befund" statt P1-Fehlalarm).
AFFILIATE_STATE_MAX_AGE_HOURS = 30
AFFILIATE_STATE_ESCALATE_HOURS = 54

# Fach-Kanäle: ein Besitzer pro Ticket (Alarm-Routing).
PINTEREST_TOKEN_CHANNEL = "pinterest-token"     # besetzt von pinterest-token.yml
PINTEREST_PARKED_CHANNEL = "pinterest-parked"   # besetzt vom Bot-Watchdog

# Eine Domain-Sperre dauert Wochen, nicht Tage → eigene, langsamere Leiter.
PINTEREST_PARKED_LADDER = ((0, "Meldung"), (14, "Erinnerung"), (30, "Eskalation"))

# Konfiguration
PRODUKTIONS_WACHE_WORKFLOW = "produktions-wache.yml"
AFFILIATE_WACHE_WORKFLOW = "affiliate-integrity-daily.yml"
PINTEREST_WATCHDOG_WORKFLOW = "pinterest-watchdog.yml"
PINTEREST_TOKEN_WORKFLOW = "pinterest-token.yml"
CONTENT_RESERVE_WORKFLOW = "content-reserve.yml"
# Der Deploy ist der einzige Weg, auf dem ein Artikel öffentlich wird. Wer
# „neuester Artikel nicht live" meldet, ohne den Deploy zu benennen, meldet
# ein Symptom ohne Ursache (Dauerheilung #676, 09.10.2026).
DEPLOY_WORKFLOW = "deploy.yml"
DEPLOY_WORKFLOW = "deploy.yml"
DEPLOY_CATCHUP_WORKFLOW = "deploy-catchup.yml"

# Dauerheilung #676 (10.10.2026): Namen, an denen der Watchdog den
# AUSLIEFERUNGSWEG in deploy.yml wiedererkennt. Fällt einer dieser Schritte
# aus, bevor das Pages-Artefakt hochgeladen ist, ist die Live-Site
# eingefroren – unabhängig davon, wie viele Gates davor grün waren.
DEPLOY_JOB_NAME = "deploy"
ARTEFAKT_SCHRITT = "Artefakt für offizielles Pages-Deployment hochladen"
PAGES_JOB_NAME = "An GitHub Pages ausliefern (Environment github-pages)"

# Mindestziel
def effective_min():
    try:
        return max(2, int(os.environ.get("MIN_ARTIKEL_PRO_TAG") or "2"))
    except ValueError:
        return 2

def effective_max():
    try:
        return max(2, int(os.environ.get("MAX_ARTIKEL_PRO_TAG") or "3"))
    except ValueError:
        return 3

# Hilfen
def _parse_ts(raw):
    """ISO-Zeitstempel tolerant lesen (None bei Unlesbarkeit)."""
    if not raw:
        return None
    try:
        dt = datetime.datetime.fromisoformat(str(raw).replace("Z", "+00:00"))
    except ValueError:
        return None
    return dt if dt.tzinfo else dt.replace(tzinfo=datetime.timezone.utc)


def run_cmd(argv: Sequence[str], timeout: int | float = 30):
    """Führt ausschließlich einen expliziten Argumentvektor ohne Shell aus.

    Der Watchdog verarbeitet unter anderem Slugs aus Frontmatter sowie
    Workflow-Namen. Diese Werte dürfen nie Teil einer Shell-Zeile werden:
    Ein Argumentvektor übergibt sie wortwörtlich an das Zielprogramm. Strings
    als kompletter Befehl sind daher absichtlich kein unterstütztes API.
    """
    if isinstance(argv, (str, bytes)) or not argv:
        raise TypeError("run_cmd erwartet einen nicht-leeren Argumentvektor")
    if not all(isinstance(argument, str) and argument for argument in argv):
        raise TypeError("run_cmd akzeptiert nur nicht-leere String-Argumente")
    try:
        seconds = float(timeout)
    except (TypeError, ValueError) as exc:
        raise ValueError("timeout muss numerisch sein") from exc
    if not 0 < seconds <= 900:
        raise ValueError("timeout muss zwischen 0 und 900 Sekunden liegen")

    try:
        result = subprocess.run(
            list(argv), capture_output=True, text=True, timeout=seconds,
            check=False, shell=False,
        )
        return result.returncode, result.stdout, result.stderr
    except subprocess.TimeoutExpired:
        return 124, "", "timeout"
    except OSError as exc:
        # Ein fehlendes curl/gh ist ein Werkzeugfehler, aber niemals ein Grund,
        # auf eine Shell oder einen unsicheren Fallback auszuweichen.
        return 127, "", str(exc)


def _safe_timeout(value: object, *, maximum: int = 120) -> int | None:
    """Normalisiert Netzwerk-Timeouts, statt externe Werte an curl zu reichen."""
    try:
        seconds = int(value)
    except (TypeError, ValueError):
        return None
    return seconds if 1 <= seconds <= maximum else None


def _valid_workflow_file(value: object) -> bool:
    """Akzeptiert nur lokale Workflow-Dateinamen (keine Optionen/Pfade)."""
    return isinstance(value, str) and bool(
        re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*\.ya?ml", value)
    )


def _curl_status(url: str, request_timeout: int) -> tuple[int, str, str]:
    """Liest einen HTTP-Status mit festem curl-Argumentvertrag.

    ``--`` beendet die Optionsverarbeitung zusätzlich. Auch falls künftig ein
    dynamischer URL-Bestandteil eingeführt wird, kann er kein curl-Flag werden.
    """
    return run_cmd([
        "curl", "--location", "--silent", "--output", "/dev/null",
        "--write-out", "%{http_code}", "--max-time", str(request_timeout),
        "--retry", "2", "--retry-delay", "2", "--", url,
    ], timeout=request_timeout + 8)

def _cloudflare_botschutz(url: str, request_timeout: int) -> bool:
    """403 mit `cf-mitigated: challenge` = Cloudflares Bot-Abfrage, kein Ausfall.

    GitHub-Runner bekommen diese Abfrage, Besucher lösen sie im Browser
    (Nachweis: Uptime-Lauf 47705613217, Ticket #1461). Gelesen werden nur die
    Kopfzeilen; derselbe feste curl-Argumentvertrag wie `_curl_status`.
    """
    _, out, _ = run_cmd([
        "curl", "--location", "--silent", "--output", "/dev/null",
        "--dump-header", "-", "--max-time", str(request_timeout), "--", url,
    ], timeout=request_timeout + 8)
    return bool(re.search(r"(?im)^cf-mitigated:\s*challenge\b", out or ""))


def _im_ausgelieferten_stand(slug: str) -> bool | None:
    """Liegt `posts/<slug>/index.html` im ausgelieferten Stand (gh-pages)?

    True = belegt, False = fehlt (GitHub antwortet 404), None = nicht prüfbar
    (kein Token, kein Netz, anderer Fehler). Der Deploy schreibt jeden
    ausgelieferten Stand nach gh-pages – das ist der Beweis, den die
    Bot-Abfrage dem Runner verwehrt.
    """
    repo = os.environ.get("GITHUB_REPOSITORY", "").strip()
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repo):
        return None
    pfad = f"repos/{repo}/contents/posts/{quote(slug, safe='-._~')}/index.html?ref=gh-pages"
    rc, out, err = run_cmd(["gh", "api", pfad, "--jq", ".sha"], timeout=30)
    if rc == 0 and out.strip():
        return True
    if "404" in (err or "") or "Not Found" in (err or ""):
        return False
    return None


def _nicht_live_oder_botschutz(url: str, slug: str, request_timeout: int, code: str):
    """Letzte Stufe von `check_live_site`: 403-Bot-Abfrage ehrlich einordnen.

    Ohne diese Stufe galt die Bot-Abfrage als „Neuester Artikel nicht live“
    (P1, #1430) – und der Watchdog stieß stündlich unnötige Catchup-Deploys an.
    """
    if code != "403" or not _cloudflare_botschutz(url, request_timeout):
        return False, code
    beleg = _im_ausgelieferten_stand(slug)
    if beleg is True:
        return True, "403 Cloudflare-Botschutz – Artikel im ausgelieferten Stand (gh-pages) belegt"
    if beleg is False:
        return False, "403 Cloudflare-Botschutz und Artikel fehlt im ausgelieferten Stand (gh-pages)"
    return None, "403 Cloudflare-Botschutz – aus dem Runner nicht messbar"


def newest_slug():
    """Find newest article by frontmatter date (full ISO) + fallback to folder."""
    best = None
    best_dt = None
    for p in (glob.glob(str(BLOG_DIR / "content/posts/*/index.md")) +
              glob.glob(str(BLOG_DIR / "content/posts/*.md"))):
        try:
            c = Path(p).read_text(encoding="utf-8")
        except OSError:
            continue
        if re.search(r"(?m)^draft:\s*true\s*$", c):
            continue
        # Full ISO with time
        m = re.search(r"(?m)^date:\s*[\"']?([0-9T:\-Z\.]+)", c)
        if not m:
            continue
        raw = m.group(1)
        try:
            # Parse ISO, handle Z
            if raw.endswith("Z"):
                dt = datetime.datetime.fromisoformat(raw.replace("Z", "+00:00"))
            else:
                dt = datetime.datetime.fromisoformat(raw)
                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=datetime.timezone.utc)
        except ValueError:
            # Fallback to date only
            try:
                d = datetime.date.fromisoformat(raw[:10])
                dt = datetime.datetime.combine(d, datetime.time.min, tzinfo=datetime.timezone.utc)
            except ValueError:
                continue
        slug = (os.path.basename(os.path.dirname(p))
                if os.path.basename(p) == "index.md"
                else os.path.basename(p)[:-3])
        if best_dt is None or dt > best_dt:
            best_dt = dt
            best = (dt, slug, p)
    return best[1] if best else "", best_dt

def _herkunft(datei: str) -> str:
    """Welcher Commit hat den kaputten Stand zuletzt angefasst?

    Für den Heilweg ist das die entscheidende Zeile: Ein Ticket, das nur
    „Irgendwo ist ein Syntaxfehler" sagt, schickt jeden Leser auf dieselbe
    Suche – der Heiler dagegen braucht nur Datei und Geschichte.
    """
    try:
        ausgabe = subprocess.run(
            ["git", "log", "-1", "--format=%h %s", "--", datei],
            cwd=str(BLOG_DIR), capture_output=True, text=True, timeout=10,
        ).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""
    return ausgabe[:140]


class _NotnagelFehler:
    """Befund-Ersatz, wenn die Syntax-Wache selbst fehlt (gleiche Felder)."""

    __slots__ = ("datei", "zeile", "art", "quelle")

    def __init__(self, datei: str, zeile: int, art: str, quelle: str = "") -> None:
        self.datei, self.zeile, self.art, self.quelle = datei, zeile, art, quelle

    def text(self) -> str:
        return f"{self.datei}:{self.zeile}: {self.art}"


def syntax_fehler() -> list:
    """Alle Syntaxfehler im Repo – über die Wache, sonst eingebaut.

    Der Rückfall ist Absicht: Ist `skript_syntax_wache.py` selbst nicht
    importierbar, muss diese Messung trotzdem stattfinden (und der Befund
    nennt den Grund über die leere Liste + `syntax_wache is None`).
    """
    if syntax_wache is not None:
        return syntax_wache.finde(BLOG_DIR)

    # Notnagel ohne Fremdmodul: derselbe Vertrag, kleinere Ausgabe. Bewusst
    # ohne py_compile – das schreibt `__pycache__` in den Arbeitsbaum.
    fehler = []
    for pfad in sorted((BLOG_DIR / "scripts").rglob("*.py")):
        if "__pycache__" in pfad.parts:
            continue
        try:
            quelle = pfad.read_text(encoding="utf-8")
            compile(quelle, pfad.name, "exec")
        except SyntaxError as exc:
            fehler.append(_NotnagelFehler(
                datei=pfad.relative_to(BLOG_DIR).as_posix(),
                zeile=int(exc.lineno or 0),
                art=f"{type(exc).__name__}: {exc.msg}"))
        except (OSError, UnicodeError):
            continue
    return fehler


def check_syntax():
    """Check 2: Kompiliert jedes Python-Skript, so wie es im Repo liegt?

    Rückgabe bleibt `(ok, meldung)` – Aufrufer und Tests hängen an dieser
    Form. Neu ist der INHALT der Meldung: Datei, Zeile, Fehlerart und der
    Commit, der den Stand zuletzt angefasst hat. Die alte Fassung gab
    `Sorry: IndentationError … (redaktions_standard.py, line 424)` aus –
    ohne Pfad, ohne Quellzeile, ohne Herkunft (Meldung #864).
    """
    if syntax_wache is None:
        # Die Wache fehlt (z. B. von einem Merge zerschnitten): Der Befund
        # nennt BEIDES – den fehlenden Baustein und die Notnagel-Funde.
        funde = syntax_fehler()
        hinweis = "skript_syntax_wache.py nicht importierbar – Notnagel-Prüfung"
        if not funde:
            return True, ""
        return False, hinweis + ": " + " | ".join(f.text() for f in funde[:8])

    alle = syntax_wache.dateien(BLOG_DIR)
    if not alle:
        return False, "scripts-Verzeichnis enthält keine Python-Dateien"
    fehler = syntax_wache.finde(BLOG_DIR)
    if not fehler:
        return True, ""

    zeilen = []
    for f in fehler[:8]:
        herkunft = _herkunft(f.datei)
        zeilen.append(f"{f.text()}" + (f" · zuletzt: {herkunft}" if herkunft else ""))
    if len(fehler) > 8:
        zeilen.append(f"… und {len(fehler) - 8} weitere")
    return False, " | ".join(zeilen)[:900]


def syntax_detektor_sichtbar() -> tuple[bool, str]:
    """Kann die Wache einen Syntaxfehler überhaupt SEHEN?

    Das ist die eigentliche Frage hinter „Wache muss sehen können": nicht
    „ist das Repo grün", sondern „funktioniert der Detektor". Die alte
    Selbsttest-Bedingung verwechselte beides – ein fremdes kaputtes Skript
    kippte den Selbsttest und damit den ganzen Lauf, samt aller Heil- und
    Meldestufen (Meldung #864, 25.10.2026).
    """
    if syntax_wache is None:
        return False, "skript_syntax_wache.py nicht importierbar – Syntaxprüfung blind"
    with tempfile.TemporaryDirectory() as tmp:
        probe = Path(tmp) / "probe.py"
        probe.write_text("def f():\n    return 1\n        return 2\n", encoding="utf-8")
        fund = syntax_wache.pruefe_datei(probe, Path(tmp))
        if fund is None:
            return False, "Detektor übersieht einen absichtlich kaputten Text"
        if fund.zeile != 3:
            return False, f"Detektor nennt Zeile {fund.zeile} statt 3"
        gut = Path(tmp) / "gut.py"
        gut.write_text("def f():\n    return 1\n", encoding="utf-8")
        if syntax_wache.pruefe_datei(gut, Path(tmp)) is not None:
            return False, "Detektor meldet fehlerfreien Code als Befund"
    return True, ""


def _ist_neuer_lauf(row, seit_lauf_id):
    """Ist der abgeschlossene Lauf jünger als der Referenzlauf (#1503)?

    `seit_lauf_id` grenzt die Historie auf Läufe ein, die NACH dem
    gerade siegelnden Heil-Deploy abgeschlossen wurden. Während dieses
    Laufs ist er selbst noch `in_progress`; der vorherige blockierte Lauf
    darf dann nicht als aktuelle Ursache in den Befund wandern. Ein
    nicht lesbarer `databaseId` gilt fail-closed als „nicht jünger“.
    """
    if seit_lauf_id is None:
        return True
    try:
        return int(row.get("databaseId")) > int(seit_lauf_id)
    except (TypeError, ValueError):
        return False


def deploy_ausfall_spur(workflow_file=None, limit=15, *, seit_lauf_id=None):
    """WARUM der Deploy nicht ausliefert – Job und Schritt, nicht nur „rot".

    Dauerheilung Issue #676 (09.10.2026): Der neueste Artikel lieferte 404,
    und das Ticket riet „Deploy prüfen, ggf. Deploy-Catchup triggern". Der
    Catchup lief längst stündlich und hatte den Deploy sechsmal angestoßen –
    alle sechs Läufe starben am selben Schritt („Release-Scorecard …
    fail-closed", Exit 1). Der Ratschlag war also nicht nur ungenau, er
    beschrieb eine Maßnahme, die den Ausfall nachweislich verlängerte.

    Rückgabe ist ein Dict oder None (None = nicht ermittelbar, nie raten):
      laeufe_fehlend  aufeinanderfolgende Fehlschläge ab dem jüngsten Lauf
      job             Name des fehlgeschlagenen Jobs
      schritt         Name des fehlgeschlagenen Schritts (die Ursache)
      lauf_id         Run-ID des jüngsten Fehlschlags (Nachweis)

    Offline/gh-Fehler sind KEIN Befund: Der Aufrufer fällt dann auf die
    allgemeine Formulierung zurück (C2: eine nicht ausgeführte Messung ist
    kein Grün – aber auch kein erfundener Schuldiger).

    Mit ``seit_lauf_id`` (#1503) zählen nur Fehlschläge abgeschlossener
    Läufe, die jünger sind als dieser Referenzlauf – der blockierte
    Vorgänger eines gerade grün siegelnden Heil-Deploys bleibt draußen.
    """
    workflow_file = workflow_file or DEPLOY_WORKFLOW
    if not _valid_workflow_file(workflow_file):
        return None
    rc, out, _err = run_cmd([
        "gh", "run", "list", "--workflow", workflow_file, "--limit", str(limit),
        "--json", "databaseId,status,conclusion",
    ], timeout=25)
    if rc != 0:
        return None
    try:
        rows = json.loads(out.strip() or "[]")
    except ValueError:
        return None
    if not isinstance(rows, list):
        return None

    # Aufeinanderfolgende Fehlschläge ab dem jüngsten ABGESCHLOSSENEN Lauf.
    # `cancelled` ist gewolltes Verdrängen in der Warteschlange (Kommentar
    # deploy.yml, #218) und zählt weder als Erfolg noch als Fehlschlag.
    fehlende = 0
    juengster_fehlschlag = None
    for row in rows:
        row = row or {}
        if (row.get("status") or "") != "completed":
            continue
        if not _ist_neuer_lauf(row, seit_lauf_id):
            continue
        schluss = (row.get("conclusion") or "").lower()
        if schluss == "success":
            break
        if schluss == "cancelled":
            continue
        fehlende += 1
        if juengster_fehlschlag is None:
            juengster_fehlschlag = row.get("databaseId")
    if not fehlende or juengster_fehlschlag is None:
        return None

    # Job/Schritt-Ebene: die Annotation „Process completed with exit code 1"
    # nennt die Ursache nicht, der Schrittname schon.
    ausdrueck = ("[.jobs[] | select(.conclusion == \"failure\") | "
                 "{job: .name, schritte: [.steps[] | "
                 "select(.conclusion == \"failure\") | .name]}][0]")
    rc2, out2, _err2 = run_cmd([
        "gh", "api", f"repos/:owner/:repo/actions/runs/{juengster_fehlschlag}/jobs",
        "--jq", ausdrueck,
    ], timeout=25)
    job = schritt = ""
    if rc2 == 0 and out2.strip() and out2.strip() != "null":
        try:
            daten = json.loads(out2)
        except ValueError:
            daten = {}
        if isinstance(daten, dict):
            job = str(daten.get("job") or "")
            schritte = [s for s in (daten.get("schritte") or []) if s]
            schritt = str(schritte[0]) if schritte else ""
    return {
        "laeufe_fehlend": fehlende,
        "job": job,
        "schritt": schritt,
        "lauf_id": juengster_fehlschlag,
    }


def check_live_site(slug, timeout=20):
    """Live-Site mit Redirect-Follow, Retry und sicherem URL-Transport prüfen."""
    if not isinstance(slug, str) or not slug.strip():
        return None, "kein gültiger Slug gefunden (kein live Artikel)"
    request_timeout = _safe_timeout(timeout)
    if request_timeout is None:
        return None, "ungültiger Live-Site-Timeout"

    # Ein Slug stammt zwar aus dem Repository, ist aber redaktionell änderbar.
    # URL-Encoding macht daraus genau ein Pfadsegment – nie eine Option, einen
    # zusätzlichen Pfad oder eine Shell-Syntax.
    safe_slug = quote(slug.strip(), safe="-._~")
    url = f"https://franksfinanzcheck.de/posts/{safe_slug}/"
    rc, out, _ = _curl_status(url, request_timeout)
    code = out.strip()
    if code == "200":
        return True, code
    # Zweiter Versuch
    if code in ("", "000"):
        # Prüfe ob generell offline (kein Internet im Runner/Sandbox)
        _, out_off, _ = _curl_status("https://www.google.com/", 5)
        if out_off.strip() in ("", "000"):
            # Offline-Umgebung – kein harter Fail, sondern UNKNOWN
            return None, f"offline (kein Internet, curl {code})"
        # Online, aber Seite liefert 000 -> Netzwerk/Cloudflare blockt, Retry
        rc2, out2, _ = _curl_status(url, request_timeout)
        code2 = out2.strip()
        if code2 == "200":
            return True, code2
        # 301/302 können bei Cloudflare vorkommen, als OK werten wenn Location vorhanden
        if code2 in ("301", "302", "303", "307", "308"):
            return True, f"{code2} (Redirect, als live gewertet)"
        if code2 == "403":
            return _nicht_live_oder_botschutz(url, slug.strip(), request_timeout, code2)
        return False, code2 or f"curl rc {rc} / {code}"
    if code in ("301", "302", "303", "307", "308"):
        # Redirects (z.B. trailing slash) sind ok
        return True, f"{code} (Redirect)"
    # Retry für andere Codes
    _, out2, _ = _curl_status(url, request_timeout)
    code2 = out2.strip()
    if code2 == "200" or code2 in ("301", "302", "303", "307", "308"):
        return True, code2
    return _nicht_live_oder_botschutz(url, slug.strip(), request_timeout, code2 or code)

# ============================================================
#  CHECK 3b – AUSLIEFERUNGS-KETTE (Dauerheilung #676, 10.10.2026)
#  ------------------------------------------------------------
#  Der Befund „Neuester Artikel nicht live" ist eine FOLGE, keine Ursache.
#  Am 09.10.2026 brach deploy.yml 20× in Folge am Release-Scorecard-Schritt
#  ab – VOR dem Hochladen des Pages-Artefakts. Die Live-Site fror 15,5
#  Stunden ein, der um 14:02 UTC veröffentlichte Artikel blieb 404, und das
#  Ticket #676 nannte als nächsten Schritt „Deploy prüfen, ggf.
#  Deploy-Catchup triggern", ohne den blockierenden Schritt zu benennen.
#
#  Der Watchdog liest deshalb jetzt den Auslieferungsweg selbst: Welcher
#  Schritt hat den deploy-Job beendet, und wurde das Auslieferungs-Artefakt
#  überhaupt hochgeladen? Damit trägt der Befund die URSACHE (Schrittname)
#  und nicht nur den HTTP-Status.
# ============================================================

def classify_deploy_jobs(jobs):
    """Bewertet die Job-Liste eines deploy.yml-Laufs – rein funktional.

    ``jobs`` ist die Liste aus ``gh run view <id> --json jobs``. Rückgabe
    ``(lage, blockierender_schritt, beleg)`` mit

      lage = "ausgeliefert"  Artefakt hochgeladen, Pages-Job erfolgreich
             "blockiert"     deploy-Job endete VOR dem Artefakt-Upload
             "uebersprungen" Deploy-Gate verlangte keinen Deploy
             "unbekannt"     Lauf nicht auswertbar (kein Urteil, kein Befund)

    Die Funktion ist bewusst frei von I/O: Der Vertrag (welcher Schritt
    blockiert die Auslieferung?) ist damit ohne GitHub-API testbar.
    """
    if not isinstance(jobs, list) or not jobs:
        return "unbekannt", "", "keine Job-Liste"
    deploy_job = None
    pages_job = None
    for job in jobs:
        if not isinstance(job, dict):
            continue
        name = str(job.get("name") or "")
        if name == DEPLOY_JOB_NAME:
            deploy_job = job
        elif name == PAGES_JOB_NAME:
            pages_job = job
    if deploy_job is None:
        return "unbekannt", "", "deploy-Job im Lauf nicht gefunden"

    ergebnis = str(deploy_job.get("conclusion") or "")
    if ergebnis in ("", "skipped"):
        # Kein Deploy verlangt (Entlastungs-Gate) – das ist kein Ausfall.
        return "uebersprungen", "", "deploy-Job übersprungen (kein Deploy verlangt)"
    if ergebnis == "cancelled":
        # Gewolltes Verdrängen durch einen neueren Push (Issue #218).
        return "uebersprungen", "", "deploy-Lauf verdrängt (cancelled)"

    schritte = deploy_job.get("steps") or []
    artefakt = None
    erster_fehler = ""
    for schritt in schritte:
        if not isinstance(schritt, dict):
            continue
        name = str(schritt.get("name") or "")
        fazit = str(schritt.get("conclusion") or "")
        if name == ARTEFAKT_SCHRITT:
            artefakt = fazit
        if not erster_fehler and fazit in ("failure", "timed_out"):
            erster_fehler = name

    if artefakt == "success":
        pages_fazit = str((pages_job or {}).get("conclusion") or "")
        if pages_fazit == "success":
            return "ausgeliefert", "", "Artefakt hochgeladen und Pages-Deployment erfolgreich"
        if pages_fazit in ("", "skipped"):
            # Artefakt vorhanden, aber das offizielle Deployment lief nicht:
            # genau die Issue-#537-Klasse (gh-pages grün, öffentlich eingefroren).
            return ("blockiert", f"{PAGES_JOB_NAME} lief nicht",
                    "Artefakt hochgeladen, aber kein offizielles Pages-Deployment")
        return ("blockiert", f"{PAGES_JOB_NAME} ({pages_fazit})",
                f"Artefakt hochgeladen, Pages-Deployment {pages_fazit}")

    if ergebnis in ("failure", "timed_out"):
        schritt = erster_fehler or "unbenannter Schritt"
        return ("blockiert", schritt,
                f"deploy-Job {ergebnis} – Auslieferung ab Schritt „{schritt}“ nicht erreicht")

    ende = ergebnis or "ohne Ergebnis"
    return "unbekannt", "", f"deploy-Job endete als „{ende}“"


def live_site_findings(slug, code, deploy_lage, block_schritt="", blockade_beleg="",
                       spur=None):
    """Baut die Live-Site-Befunde: Folge (HTTP-Status) UND Ursache (Deploy).

    Rein funktional, damit der Vertrag testbar ist: Ein 404-Befund, der nur
    „Deploy prüfen" sagt, ist eine Arbeitsanweisung an einen Menschen – bei
    Besitzer `auto` muss der Befund die Ursache und den Heilungsweg tragen
    (Dauerheilung #676).

    ZWEI URSACHEN-QUELLEN, EIN BEFUND (Reparatur 10.10.2026): PR #686 las die
    Ursache aus der Job-Liste des letzten Deploy-Laufs (`classify_deploy_jobs`
    → `block_schritt`), PR #684 zählte zusätzlich die aufeinanderfolgenden
    Fehlschläge und nannte Job/Schritt aus der Run-Historie
    (`deploy_ausfall_spur` → `spur`). Beide Wege waren verdrahtet und erzeugten
    ZWEI Befunde mit derselben id `live-site` für dieselbe 404 – derselbe
    Ausfall zweimal im Ticket, einmal mit und einmal ohne Heilungsweg. Jetzt
    trägt der EINE Befund beide Belege.
    """
    spur = spur or {}
    spur_schritt = str(spur.get("schritt") or spur.get("job") or "")
    spur_laeufe = spur.get("laeufe_fehlend")
    spur_run = spur.get("lauf_id")
    spur_belege = []
    if spur_laeufe:
        spur_belege.append(f"DEPLOY_FEHLERSCHLAEGE={spur_laeufe}")
    if spur_schritt:
        spur_belege.append(f"DEPLOY_SCHRITT={spur_schritt}")
    if spur_run:
        spur_belege.append(f"DEPLOY_RUN={spur_run}")
    elif spur_laeufe:
        spur_belege.append(f"DEPLOY_FEHLERSCHLAEGE={spur_laeufe} "
                           "(Job/Schritt nicht ermittelbar)")
    spur_text = ""
    if spur_laeufe and spur_schritt:
        spur_text = (f" `deploy.yml` ist {spur_laeufe}× in Folge fehlgeschlagen, "
                     f"zuletzt am Schritt „{spur_schritt}“"
                     + (f" (Run {spur_run})" if spur_run else "") + ".")

    if deploy_lage == "blockiert":
        ursache = (f" Ursache: Der letzte deploy.yml-Lauf brach VOR der "
                   f"Auslieferung ab – blockierender Schritt „{block_schritt}“."
                   f"{spur_text}")
        naechster = ("Der Watchdog löst Deploy-Catchup selbst aus "
                     "(`scripts/watchdog_recovery.py --live-site`). Heilt das "
                     f"nicht, blockiert Schritt „{block_schritt}“ in deploy.yml "
                     "die Auslieferung – Mess-Schritte dürfen das nicht "
                     "(Dauerheilung #676: erst liefern, dann siegeln).")
        beleg = [f"URL=/posts/{slug}/", f"HTTP={code}",
                 f"BLOCKIERENDER_SCHRITT={block_schritt}", blockade_beleg]
    else:
        ursache = (f" Ursache: `deploy.yml` liefert nicht aus – zuletzt am "
                   f"Schritt „{spur_schritt}“." if spur_schritt else "")
        naechster = ("Der Watchdog löst Deploy-Catchup selbst aus "
                     "(`scripts/watchdog_recovery.py --live-site`) und misst "
                     "danach neu; erst wenn der Artikel dann immer noch nicht "
                     "live ist, bleibt dieses Ticket offen."
                     + (f" Ein Catchup wiederholt sonst nur denselben "
                        f"Fehlschlag am Schritt „{spur_schritt}“ "
                        f"(Run {spur_run})." if spur_schritt and spur_run else ""))
        beleg = [f"URL=/posts/{slug}/", f"HTTP={code}", blockade_beleg]

    befunde = [_f(
        "live-site", "Neuester Artikel nicht live", "P1", "auto",
        detail=f"{slug} liefert HTTP {code}.{ursache}",
        next_step=naechster,
        evidence=[b for b in beleg + spur_belege if b],
        akut=True)]

    # Eigener Ursachen-Befund, unabhängig vom HTTP-Status: Am 09.10.2026 fror
    # die Site 19,6 Stunden ein; sichtbar wurde das erst, als ein neuer
    # Artikel 404 lief. Ohne diesen Befund bleibt ein blockierter
    # Auslieferungsweg unbemerkt, solange kein neuer Artikel erscheint
    # (Klasse #537: alle Signale grün, öffentlich steht die Zeit still).
    if deploy_lage == "blockiert":
        befunde.append(deploy_blockade_finding(block_schritt, blockade_beleg))
    return befunde


def blockade_klasse(block_schritt):
    """Blustradius-Klasse des blockierenden Schritts (C38, Dauerheilung #740).

    Der Watchdog hat am 14.10.2026 zehn Stunden lang korrekt gemeldet, WAS
    blockiert („Quote-Nachfüllung nach Gate-Verlust"), aber nicht, WAS DAS
    BEDEUTET. Im Ticket stand eine Frage: „Ist es ein Inhalts-Gate …; ist es
    ein Mess-/Siegel-Schritt …". Diese Frage beantwortet das Register
    `data/blustradius-deploy.yml` maschinell – jeder Schritt des
    Auslieferungswegs erklärt dort, ob sein rotes Ergebnis die Live-Site
    anhalten DARF.

    Rückgabe: ``(klasse, urteilstext)``. Fehlt das Register oder der
    Schritt, bleibt es bei ``("unbekannt", "")`` – eine fehlende Auskunft
    wird nie zu einer erfundenen (C2: nicht gemessen ist kein Grün).
    """
    name = str(block_schritt or "").strip()
    if not name:
        return "unbekannt", ""
    try:
        import blustradius_register as register
        info = register.klassifiziere(name)
        if not info.get("bekannt"):
            return "unbekannt", ""
        return str(info.get("klasse") or "unbekannt"), register.urteil(name)
    except Exception as exc:  # noqa: BLE001 – eine Auskunft darf nie töten
        print(f"   ⚠ Blustradius-Register nicht lesbar: {exc}")
        return "unbekannt", ""


def deploy_blockade_finding(block_schritt, blockade_beleg=""):
    """Der Ausfall-Befund „Auslieferung blockiert“ – EIN Bauplan, zwei Wege.

    Derselbe Befund entsteht auf zwei Wegen: zusammen mit einem 404
    (:func:`live_site_findings`) und ALLEIN, wenn der neueste Artikel noch
    live ist, die Kette dahinter aber schon steht (#676 Teil 2). Ohne den
    zweiten Weg bliebe eine Blockade unsichtbar, bis der nächste Artikel
    erscheint – und genau dafür misst der Ausfall-Takt stündlich.

    Seit #740 Teil 2 trägt der Befund zusätzlich die KLASSE des
    blockierenden Schritts aus dem Blustradius-Register (C38) – damit im
    Ticket ein Urteil steht statt einer Rückfrage.
    """
    klasse, urteil = blockade_klasse(block_schritt)
    # In JEDEM Zweig genannt: Ein Befund mit Besitzer `auto` ohne maschinellen
    # Heilungsweg ist eine Sackgasse (C34/C35). Der Catchup heilt aber nur die
    # transiente Blockade – das muss dabeistehen, sonst wird er zum Ritual.
    heiler = ("Maschineller Heiler: `scripts/watchdog_recovery.py --live-site` "
              "löst den Deploy-Catchup aus; er greift nur bei einer "
              "vorübergehenden Blockade und scheitert bewusst (Exit 3) in eine "
              "stehende Kette. Die Heilung oben ersetzt er nicht.")
    if klasse == "werkzeug":
        naechster = (f"WERKZEUG-BLOCKADE (Blustradius-Register C38): Der "
                     f"Schritt „{block_schritt}“ ist ein Mess-/Melde-Schritt "
                     f"ohne Inhaltsentscheid – er darf die Auslieferung NIE "
                     f"blockieren. Kein Catchup: Ein Dispatch in eine "
                     f"blockierte Kette scheitert am selben Schritt. Heilung "
                     f"im Schritt selbst: Exit-Code auswerten (`set +e`/`$?`), "
                     f"Befund über `scripts/werkzeugbefund.py --melden` an den "
                     f"Job `release-seal` geben, Schritt mit 0 beenden – erst "
                     f"liefern, dann siegeln (C34/C38). "
                     f"Prüfbefehl: `python3 scripts/blustradius_register.py "
                     f"--check`. {heiler}")
    elif klasse in ("inhalt", "gate-selbsttest"):
        naechster = (f"INHALTS-GATE (Blustradius-Register C38): Der Schritt "
                     f"„{block_schritt}“ darf die Auslieferung anhalten – der "
                     f"Befund ist fachlich gemeint und gehört in den Fachkanal "
                     f"des Gates, nicht in den Deploy. Der Watchdog löst "
                     f"deshalb KEINEN Catchup aus: Ein zweiter Lauf trifft "
                     f"dasselbe Urteil. Heilung: den gemeldeten Inhaltsbefund "
                     f"abarbeiten (Grund steht im Schritt-Log, meist mit "
                     f"`cadence_grund`/Check-ID), danach liefert der nächste "
                     f"Lauf von selbst aus. {heiler}")
    elif klasse == "infra":
        naechster = (f"INFRASTRUKTUR (Blustradius-Register C38): Ohne den "
                     f"Schritt „{block_schritt}“ gibt es keinen "
                     f"Auslieferungsstand (Checkout, Abhängigkeiten, Build, "
                     f"Upload). Erst das Werkzeug wiederherstellen, dann "
                     f"Catchup – ein Dispatch in eine kaputte Kette "
                     f"wiederholt nur den Fehlschlag. {heiler}")
    else:
        naechster = (f"{heiler} Heilung: deploy.yml → "
                     f"deploy-Job → Schritt „{block_schritt}“ öffnen. Ist es "
                     f"ein Inhalts-Gate, ist der Befund fachlich gemeint; ist "
                     f"es ein Mess-/Siegel-Schritt, darf er die Auslieferung "
                     f"nicht blockieren (Dauerheilung #676: erst liefern, dann "
                     f"siegeln – Job `release-seal`). Dieser Schritt steht in "
                     f"keinem Blustradius-Register – nachtragen in "
                     f"data/blustradius-deploy.yml (C38).")
    belege = [f"BLOCKIERENDER_SCHRITT={block_schritt}",
              f"BLUSTRADIUS_KLASSE={klasse}", blockade_beleg]
    detail = (f"Der letzte deploy.yml-Lauf endete, bevor das "
              f"Pages-Artefakt hochgeladen war – blockierender Schritt: "
              f"„{block_schritt}“ (Blustradius-Klasse: {klasse}). "
              f"{blockade_beleg}. Solange das steht, "
              f"geht kein einziger Artikel live, egal wie oft der "
              f"Deploy-Catchup läuft.")
    if urteil:
        detail += f" Urteil: {urteil}"
    return _f(
        "deploy-blockade", "Auslieferung blockiert (Live-Stand eingefroren)",
        "P1", "auto",
        detail=detail,
        next_step=naechster,
        evidence=[e for e in belege if e],
        akut=True)


def deploy_blockade(hours=30, *, seit_lauf_id=None):
    """Letzter abgeschlossener deploy.yml-Lauf: ist die Auslieferung blockiert?

    Rückgabe ``(lage, schritt, beleg)`` wie :func:`classify_deploy_jobs`.
    Bei gh-Fehlern oder fehlenden Läufen ist die Lage „unbekannt" – Offline
    ist kein Ausfall, und daraus darf kein Befund entstehen.

    Mit ``seit_lauf_id`` (#1503) werden nur abgeschlossene Läufe jünger als
    dieser Referenzlauf gewertet. Während eines grün siegelnden Heil-Deploys
    ist dieser noch nicht abgeschlossen; ohne die Grenze meldete die Historie
    weiterhin dessen blockierten Vorgänger und das Sofortschließen fände
    keinen Weg zum Grün (Historien-Korrektur in der Messung selbst).
    """
    if not _valid_workflow_file(DEPLOY_WORKFLOW):
        return "unbekannt", "", "ungültiger Workflow-Dateiname"
    rc, out, err = run_cmd([
        "gh", "run", "list", "--workflow", DEPLOY_WORKFLOW, "--limit", "20",
        "--json", "databaseId,createdAt,status,conclusion",
    ], timeout=25)
    if rc != 0:
        return "unbekannt", "", f"gh Fehler: {(err or out or 'ohne Meldung').strip()[:160]}"
    try:
        rows = json.loads(out.strip() or "[]")
    except ValueError:
        return "unbekannt", "", f"gh output unparsable: {str(out)[:160]}"
    if not isinstance(rows, list):
        return "unbekannt", "", f"gh output unerwartet: {str(out)[:160]}"

    cutoff = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=hours)
    kandidat = None
    for row in rows:
        if not isinstance(row, dict):
            continue
        if (row.get("status") or "") != "completed":
            continue
        if not _ist_neuer_lauf(row, seit_lauf_id):
            continue
        erstellt = _parse_ts(row.get("createdAt"))
        if erstellt is None or erstellt < cutoff:
            continue
        if kandidat is None or erstellt > kandidat[0]:
            kandidat = (erstellt, row.get("databaseId"))
    if kandidat is None:
        grenze = (f" jünger als Lauf {seit_lauf_id}" if seit_lauf_id is not None else "")
        return "unbekannt", "", (
            f"kein abgeschlossener Deploy-Lauf{grenze} in den letzten {hours} h")

    lauf_id = str(kandidat[1])
    rc2, out2, err2 = run_cmd([
        "gh", "run", "view", lauf_id, "--json", "jobs",
    ], timeout=40)
    if rc2 != 0:
        return "unbekannt", "", f"gh Fehler beim Lauf {lauf_id}: {(err2 or out2 or 'ohne Meldung').strip()[:160]}"
    try:
        daten = json.loads(out2.strip() or "{}")
    except ValueError:
        return "unbekannt", "", f"gh output unparsable (Lauf {lauf_id}): {str(out2)[:160]}"
    lage, schritt, beleg = classify_deploy_jobs((daten or {}).get("jobs"))
    beleg = f"{beleg} (Lauf {lauf_id}, {kandidat[0].strftime('%Y-%m-%d %H:%M UTC')})"
    return lage, schritt, beleg


def check_tls():
    """Check 4 via existing script."""
    try:
        rc = subprocess.run([sys.executable, str(BLOG_DIR / "scripts/watchdog_check4_tls.py")],
                            timeout=10).returncode
        return rc == 0
    except Exception:
        return False

def check_workflow_liveness(workflow_file, hours=26):
    """Prüft, ob ein erlaubter Workflow im Zeitfenster lief (via gh CLI)."""
    if not _valid_workflow_file(workflow_file):
        return None, "ungültiger Workflow-Dateiname"
    since = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=hours)
    since_iso = since.strftime("%Y-%m-%dT%H:%M:%SZ")
    # Jeder Wert ist ein eigenes argv-Element: keine Shell, keine Umleitung,
    # keine Interpretation eines redaktionell konfigurierten Workflow-Namens.
    rc, out, err = run_cmd([
        "gh", "run", "list", "--workflow", workflow_file,
        "--created", f">{since_iso}", "--json", "databaseId", "--jq", "length",
    ], timeout=20)
    if rc != 0:
        # gh nicht verfügbar oder API Fehler -> Fallback auf Datei-Alter
        return None, f"gh Fehler, Fallback nötig: {err[:200]}"
    try:
        count = int(out.strip() or "0")
        return count, ""
    except ValueError:
        return None, f"gh output unparsable: {out[:200]}"


def workflow_run_evidence(workflow_file, hours=30):
    """Läufe eines Workflows im Fenster – getrennt nach Ergebnis.

    Rückgabe `(total, success, running, err)`:
      total/success = Anzahl aller Läufe / davon FEHLERFREI abgeschlossen
      running      = noch nicht abgeschlossen (neutral, kein Urteil)
      Bei gh-Fehler: `(None, None, None, fehlertext)` – der Aufrufer darf
      daraus KEINEN Befund konstruieren (Offline ist kein Ausfall).

    Warum fehlerfreie Läufe zählen (Reparatur #281, 15.09.2026): Ein
    „Lauf vorhanden" sagt nichts über die Wache – ein dauerhaft rotes
    Wache-Skript dreht täglich und ist trotzdem blind. Und ein Befund-
    Zeitstempel ist kein Lebenszeichen: erst der fehlerfreie Lauf beweist,
    dass der Beweis geführt wurde (C2: „eine nicht ausgeführte Messung ist
    kein Grün").
    """
    if not _valid_workflow_file(workflow_file):
        return None, None, None, "ungültiger Workflow-Dateiname"
    # Bewusst OHNE `--created`: das Flag fehlt in älteren gh-Versionen
    # (Debian 2.23) und machte die Abfrage dort zu einem Werkzeugfehler.
    # Gefiltert wird deshalb im Python-Code – gleiches Ergebnis, überall
    # lauffähig (und lokal prüfbar).
    rc, out, err = run_cmd([
        "gh", "run", "list", "--workflow", workflow_file, "--limit", "100",
        "--json", "createdAt,status,conclusion",
    ], timeout=25)
    if rc != 0:
        return None, None, None, f"gh Fehler: {(err or out or 'ohne Meldung').strip()[:200]}"
    try:
        rows = json.loads(out.strip() or "[]")
    except ValueError:
        return None, None, None, f"gh output unparsable: {out[:200]}"
    if not isinstance(rows, list):
        return None, None, None, f"gh output unerwartet: {str(out)[:200]}"
    cutoff = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=hours)
    total = success = running = 0
    for row in rows:
        created = _parse_ts((row or {}).get("createdAt"))
        if created is None or created < cutoff:
            continue
        total += 1
        if (row.get("status") or "") != "completed":
            running += 1
        elif (row.get("conclusion") or "") == "success":
            success += 1
    return total, success, running, ""


def check_produktions_status_age(max_age_hours=30):
    """Fallback: Wie alt ist PRODUKTIONS-STATUS.md?"""
    p = BLOG_DIR / "PRODUKTIONS-STATUS.md"
    if not p.is_file():
        return False, "PRODUKTIONS-STATUS.md fehlt"
    age = (datetime.datetime.now().timestamp() - p.stat().st_mtime) / 3600
    if age > max_age_hours:
        return False, f"PRODUKTIONS-STATUS.md {age:.1f}h alt (>{max_age_hours}h)"
    return True, f"{age:.1f}h alt"

def _affiliate_open_problems(data):
    """Kompatibilitäts-Wrapper für die kanonische Affiliate-Restmenge.

    Die Semantik lebt absichtlich in ``affiliate_integrity_state.py`` und
    wird auch im täglichen Workflow verwendet. Diese Funktion bleibt nur für
    externe Aufrufer und ältere Selbsttests erhalten.
    """
    return unresolved_problems(data)


def check_affiliate_integrity():
    """Prüft Affiliate-Integrität: Befund aus dem Zustand, Frische belegt.

    Reparatur #281 (15.09.2026) – Lehre aus dem P1-Fehlalarm „Integritäts-
    Wache schweigt: State 64 h alt", obwohl die Wache jeden Tag fehlerfrei
    lief: Damals war der Zustand „konvergent" geschrieben (nur bei
    geändertem Befund), sein Zeitstempel fror an ruhigen Tagen ein – und
    DIESER Zeitstempel war hier das einzige Lebenszeichen. Ein Befund-
    Zeitstempel ist aber kein Lebenszeichen. Deshalb prüft der Check jetzt
    zwei Dinge getrennt:

      BEFUND (Zustand)   exit_code, kanonische `unresolved_problems`, errors
                         – rot bleibt rot, bis ein Lauf heilt. Die historische
                         `content_problems`-Liste öffnet nie selbst einen Alarm.
                         Gilt unabhängig vom Alter.
      FRISCHE            Herzschlag des Zustands ≤ 30 h ODER ein fehler-
                         freier Lauf der Wache im selben Fenster (der Lauf
                         ist die härtere Evidenz: unveränderlich, nicht
                         push-abhängig).
      ESKALATION         Herzschlag > 54 h alt TROTZ fehlerfreier Läufe
                         = der Nachweis landet nicht im Repo (eigener,
                         präziser Befund statt „Wache schweigt").

    Seit dem Gate-Fix schreibt jeder Wache-Lauf einen frischen Herzschlag
    (`.affiliate_integrity_state.json`); der Lauf-Beweis fängt den Fall ab,
    dass dieser Push einmal ausbleibt (Rennen, Rechte) – dann gibt es
    einen Hinweis statt eines P1-Fehlalarms, und erst ein dauerhaft
    fehlender Nachweis (> 54 h) wird wieder ein Befund.
    """
    state_file = BLOG_DIR / ".affiliate_integrity_state.json"
    if state_file.is_file():
        try:
            data = json.loads(state_file.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            data = None
        if isinstance(data, dict) and data.get("generated_at"):
            age_h = None
            for fmt in ("%Y-%m-%d %H:%M:%S UTC", "%Y-%m-%d %H:%M:%S %Z",
                        "%Y-%m-%dT%H:%M:%SZ"):
                try:
                    ts = datetime.datetime.strptime(str(data["generated_at"]), fmt)
                    age_h = ((datetime.datetime.now(datetime.timezone.utc)
                              - ts.replace(tzinfo=datetime.timezone.utc))
                             .total_seconds() / 3600)
                    break
                except ValueError:
                    continue
            # #446: `content_problems` ist eine Laufhistorie. Nur die
            # kanonische Restmenge (bzw. die klar definierte Legacy-Migration)
            # darf einen P1 öffnen. Ein beschädigter v2-Vertrag ist dagegen
            # fail-closed und wird nie als Grün ausgegeben.
            contract_error = state_contract_error(data)
            problems = len(_affiliate_open_problems(data))
            errors = len(data.get("errors") or [])
            age_text = "Alter unlesbar" if age_h is None else f"{age_h:.0f} h alt"

            # 1) BEFUND – hat Vorrang, das Alter spielt hier keine Rolle
            if contract_error:
                return False, (f"Affiliate-Zustandsvertrag beschädigt: {contract_error} "
                               f"(Zustand {age_text})")
            if problems > 0:
                return False, f"{problems} offene Affiliate-Probleme (Zustand {age_text})"
            if data.get("exit_code") != 0 or errors:
                return False, (f"letzter Lauf exit {data.get('exit_code')} · {errors} "
                               f"Werkzeugfehler (Zustand {age_text})")

            # 2) FRISCHE – Herzschlag des Zustands ist der Regelfall
            if age_h is not None and age_h <= AFFILIATE_STATE_MAX_AGE_HOURS:
                return True, (f"ok (Herzschlag {age_h:.0f} h alt, "
                              f"{data.get('checked', '?')} geprüft)")

            # 3) Herzschlag fehlt/alt → Lauf-Beweis (härtere Evidenz)
            total, success, running, err = workflow_run_evidence(
                AFFILIATE_WACHE_WORKFLOW, hours=AFFILIATE_STATE_MAX_AGE_HOURS)
            if total is None:
                return None, (f"Herzschlag {age_text} – Lauf-Beweis nicht prüfbar ({err})")
            if running and not success:
                return None, (f"Herzschlag {age_text} – Lauf läuft gerade "
                              f"({total} Lauf/Läufe im Fenster, keiner abgeschlossen)")
            if success == 0:
                detail = ("kein Lauf" if total == 0
                          else f"{total} Lauf/Läufe, davon keiner fehlerfrei")
                return False, (f"Integritäts-Wache schweigt: {detail} in den letzten "
                               f"{AFFILIATE_STATE_MAX_AGE_HOURS:.0f} h (Herzschlag {age_text})")
            # Wache lebt (fehlerfreier Lauf) – nur der Herzschlag im Repo fehlt.
            # Ein einzelner ausgebliebener Push ist ein HINWEIS, kein Ausfall.
            if age_h is not None and age_h > AFFILIATE_STATE_ESCALATE_HOURS:
                return False, (f"Nachweis landet nicht im Repo: Herzschlag {age_h:.0f} h alt "
                               f"trotz {success} fehlerfreiem Lauf/Läufen "
                               f"(Grenze {AFFILIATE_STATE_ESCALATE_HOURS} h) "
                               f"– Push des Zustands prüfen (git_sync/Rechte)")
            return None, (f"Herzschlag {age_text}, aber {success} fehlerfreier Lauf/Läufe "
                          f"– Beweis über den Lauf geführt (Zustands-Push ausgeblieben?)")
    # Fallback: Report-Inhalts-Scan (früheres Verhalten, z. B. wenn die
    # State-Datei bei einem Lauf nicht geschrieben wurde).
    report = BLOG_DIR / "AFFILIATE-INTEGRITY-REPORT.md"
    if not report.is_file():
        return None, "State+Report fehlen"
    try:
        txt = report.read_text(encoding="utf-8")
        # Suche nach FAIL Markern
        if "🔴" in txt or "FAIL" in txt or "Inhaltsschaden" in txt:
            # Check state file for details
            if state_file.is_file():
                try:
                    data = json.loads(state_file.read_text(encoding="utf-8"))
                    if isinstance(data, dict):
                        contract_error = state_contract_error(data)
                        if contract_error:
                            return False, ("Affiliate-Zustandsvertrag beschädigt: "
                                           f"{contract_error}")
                        problems = len(_affiliate_open_problems(data))
                        if problems > 0:
                            return False, f"{problems} offene Affiliate-Probleme (siehe Report)"
                except Exception:
                    pass
            # If report contains red but state says 0, still warn
            if "✅" in txt and "🔴" not in txt[:500]:
                return True, "ok"
            return False, "Report zeigt offene Probleme"
    except OSError as e:
        return None, f"Report nicht lesbar: {e}"
    return True, "ok"

# Achtung: `check_pinterest_token()` (nur Ampel, ohne Besitzer) wurde am
# 12.09.2026 durch `check_pinterest_channel()` ersetzt – sie bewertet den
# Kanal als Ganzes (Domain-Sperre, Token, Frische) und liefert Befunde MIT
# Besitzer. Zwei Wahrheiten über denselben Kanal sind der Kern von #272.


# #462: Diagnose-Ablage des letzten Reserve-Checks. Das Routing braucht die
# UNTERSCHEIDUNG „Content fehlt" vs. „Nachweis fehlt" – beide Zustände haben
# denselben Zähler, aber völlig verschiedene Heilungen (produzieren vs.
# nachzertifizieren). Ein Befund, dessen nächster Schritt nicht zur Ursache
# passt, ist der Anfang jedes Dauer-Tickets (vgl. #272, #393).
RESERVE_DIAGNOSE: dict = {}


# Wortlaut von `reserve_artifacts.withdraw_invalid_ready()`: „Zertifikat
# zurückgezogen: …“. Der Präfix ist die Unterscheidung zwischen „Nachweis
# entwertet“ (nachzertifizieren) und „Kandidat erfüllt das Gate nicht“
# (produzieren) – beide stehen im selben Feld `reason`.
ZURUECKGEZOGEN_PRAEFIX = "Zertifikat zurückgezogen"


def check_content_reserve():
    """Prüft den belegten, frischen Reife-Nachweis der Reserve.

    Premium-Fix 26.09.2026 (#393): `minimum` war hart die Zahl 4 – eine dritte
    Wahrheit neben dem Workflow-Ziel und dem Feld im Zertifikat. Als der
    Zielbestand auf 4 sank, war die Alarmschwelle identisch mit dem Ziel: Die
    Linie füllte exakt bis zur Alarmgrenze auf, die nächste Veröffentlichung
    löste sofort wieder Alarm aus – dieses Ticket kam per Konstruktion jeden
    Tag zurück. Die Schwelle wird jetzt aus dem Ziel abgeleitet
    (`reserve_economy.alarmschwelle()`, Ziel − Puffer) und ist strukturell
    IMMER echt kleiner als das Ziel. Beim dokumentierten Ziel 6 ergibt das
    weiterhin 4 – die Alarm-Semantik bleibt, die Zahl hat nur einen Besitzer.
    """
    minimum = reserve_economy.alarmschwelle()
    ziel = reserve_economy.ziel()
    # #661: Die Diagnose gehört zu DIESEM Check. Ein Rest aus einem früheren
    # Aufruf würde den nächsten Befund falsch etikettieren (beobachtet in der
    # Regression: nach einem defekten Snapshot blieb „beschädigt“ stehen und
    # färbte den Folgebefund, obwohl längst nur ein Messlauf fehlte).
    RESERVE_DIAGNOSE.clear()
    draft_paths = {}
    for raw_path in glob.glob(str(BLOG_DIR / "content/posts/*/index.md")):
        path = Path(raw_path)
        try:
            content = path.read_text(encoding="utf-8")
        except OSError:
            continue
        if (re.search(r"(?m)^draft:\s*true\s*$", content)
                and re.search(r"(?m)^reserve:\s*true\s*$", content)):
            draft_paths[path.parent.name] = path

    cert_path = BLOG_DIR / "data" / "reserve-readiness.json"
    try:
        from reserve_artifacts import read_certificate
        cert = read_certificate(cert_path)
        if not isinstance(cert, dict) or not isinstance(cert.get("candidates"), list):
            raise ValueError("Kandidatenliste fehlt oder ist ungültig")
    except FileNotFoundError:
        # Kein Zertifikat ist NICHT derselbe Fall wie ein defektes: Es fehlt
        # ein Messlauf, kein Byte. Die #462-Logik greift hier weiter
        # (produzieren/nachzertifizieren), die Snapshot-Heilung würde an einer
        # fehlenden Datei ohnehin nichts tun.
        pass
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        # #661 (08.10.2026): „Nachweis defekt“ ist eine ANDERE Krankheit als
        # „zu wenig Content“ – sie hat eine andere Heilung (Sekunden statt
        # Stunden) und einen anderen nächsten Schritt. Beides in einen Topf
        # zu werfen, erzeugt genau das Dauer-Ticket, das #661 war: 15 Entwürfe
        # im Pool, sechs davon zertifiziert, und das Ticket riet, vier neue
        # Kandidaten zu produzieren. Die Klasse wird deshalb gesondert
        # vermerkt und von reserve_finding() in einen eigenen Befund mit
        # passendem Schließpfad übersetzt.
        RESERVE_DIAGNOSE.update({
            "beschädigt": [f"{cert_path.name}: {exc}"],
            "pool": len(draft_paths),
            "minimum": minimum, "ziel": ziel, "certified": 0, "drifted": [],
        })
        return False, (f"Reserve-Nachweis beschädigt ({exc}); "
                       f"{len(draft_paths)} Reserve-Entwürfe, "
                       f"Nachweis unlesbar")

    fresh, freshness_text = reserve_gate.freshness(cert_path)
    if not fresh:
        return False, (f"Reife-Zertifikat ungültig: {freshness_text}; "
                       f"{len(draft_paths)} Reserve-Entwürfe")

    certified = 0
    blocked = []
    drifted = []
    for candidate in cert["candidates"]:
        if not isinstance(candidate, dict):
            continue
        if candidate.get("ready") is not True:
            reason = str(candidate.get("reason") or "")
            if reason.startswith(ZURUECKGEZOGEN_PRAEFIX):
                # Ein zurückgezogener READY-Beleg ist DRIFT, kein Engpass.
                # `reserve_artifacts.withdraw_invalid_ready()` nimmt ein
                # READY zurück, sobald der Entwurf nach der Messung geändert
                # wurde – gezählt wurde hier aber nur `ready is True`, der
                # Kandidat verschwand also aus beiden Listen. Folge: Der
                # Bestand las sich weiter als „4 von 4, alles gut“, der
                # Nachweis war aber entwertet, und der Nachzertifizierungs-
                # Schritt des Watchdogs (er hängt an genau diesem Befund)
                # lief nie an. Ohne diese Zeile bleibt ein zurückgezogenes
                # Zertifikat liegen, bis jemand von Hand `--fix` aufruft.
                drifted.append(str(candidate.get("slug") or "Kandidat"))
            elif reason:
                blocked.append(reason)
            continue
        slug = candidate.get("slug")
        path = draft_paths.get(slug) if isinstance(slug, str) else None
        expected_hash = candidate.get("sha256")
        if path is None or not isinstance(expected_hash, str):
            blocked.append(f"{slug or 'Kandidat'}: Entwurf oder Hash fehlt")
            continue
        try:
            content = path.read_bytes()
        except OSError as exc:
            blocked.append(f"{slug}: Entwurf nicht lesbar ({exc})")
            continue
        if hashlib.sha256(content).hexdigest() != expected_hash:
            # #462: Das ist KEIN Content-Engpass, sondern ein Nachweis-Engpass.
            # Ein Heiler-Lauf (Stilpolitur, Rechtschreibung, Pinterest-SEO …)
            # hat den Entwurf nach der Zertifizierung angefasst. Der Artikel
            # kann fachlich fertig sein – gemessen wurde er nur nicht erneut.
            drifted.append(slug)
            blocked.append(f"{slug}: Zertifikat passt nicht mehr zum Entwurf "
                           f"(Heiler-Lauf danach – Nachzertifizierung nötig)")
            continue
        certified += 1

    # Beide Zahlen stehen im Befund: Wogegen aufgefüllt wird (Ziel) UND ab
    # wann gemeldet wird (Alarmschwelle). Vorher las sich „4/4 gate-fertig"
    # wie ein Vollbestand, obwohl 4 nur die Alarmgrenze war.
    diagnosis = (f"{certified} gate-fertige Artikel "
                 f"(Ziel {ziel}, Alarm unter {minimum}), "
                 f"{len(draft_paths)} Reserve-Entwürfe")
    if freshness_text.startswith("⚠"):
        diagnosis += f"; {freshness_text}"
    drift = reserve_economy.messlatten_drift(
        reserve_economy.zertifikat_ziel(cert_path), ziel)
    if drift:
        diagnosis += f"; {drift}"
    # #462: Drift ist ein eigener Befund mit eigener Heilung. Er wird hier
    # ausgewiesen, damit das Routing nicht „zu wenig Content" meldet, wenn in
    # Wahrheit „zu wenig frischer Nachweis" das Problem ist.
    RESERVE_DIAGNOSE.clear()
    RESERVE_DIAGNOSE.update({"certified": certified, "minimum": minimum,
                             "ziel": ziel, "drifted": list(drifted),
                             "pool": len(draft_paths)})
    if drifted:
        diagnosis += (f"; {len(drifted)} Kandidat(en) mit Zertifikats-Drift "
                      f"(nach der Zertifizierung geheilt)")
    if certified < minimum or drifted:
        if blocked:
            diagnosis += "; Blocker: " + " | ".join(blocked[:2])
        if certified < minimum:
            return False, f"Reserve unter Mindestbestand ({diagnosis})"
        # Genug Artikel, aber ein Nachweis ist entwertet: kein grüner Haken.
        # Der Befund heißt dann „Nachweis veraltet“ und schickt die Maschine
        # zur Nachzertifizierung statt zur Produktionslinie.
        return False, f"Reserve-Nachweis veraltet ({diagnosis})"
    return True, f"Reserve ausreichend ({diagnosis})"

def reserve_finding(msg: str):
    """Baut den Reserve-Befund – mit dem nächsten Schritt, der zur URSACHE passt.

    #462: Zwei Zustände teilen sich denselben Zähler, brauchen aber
    gegensätzliche Heilungen:

      · NACHWEIS fehlt (Zertifikats-Drift nach einem Heiler-Lauf)
        → nachzertifizieren (`reserve_recert.py --fix`), Sekunden statt Stunden.
      · CONTENT fehlt (zu wenige Kandidaten, echte Gate-Blocker)
        → produzieren (`content-reserve.yml`).

    Ein Ticket, dessen nächster Schritt die Ursache verfehlt, wird nie
    abgearbeitet und kommt jeden Tag zurück – exakt die Historie von #272
    und #393.

    #661 (08.10.2026): Die DRITTE Klasse heißt NACHWEIS DEFEKT. Der Vorrat
    kann vollständig und zertifiziert sein, während `data/reserve-*.json`
    unlesbar ist – dann hilft kein einziger neuer Kandidat, sondern nur ein
    neu gezogener Snapshot. Genau das kann eine Maschine in Sekunden
    (`reserve_snapshot_heiler.py --fix`, danach die echte Nachmessung); der
    Befund bekommt deshalb seinen eigenen Titel und seinen eigenen Schritt,
    statt unter „Content-Reserve niedrig“ durchgereicht zu werden.
    """
    schaden = list(RESERVE_DIAGNOSE.get("beschädigt") or [])
    if schaden:
        return _f(
            "reserve-nachweis", "Reserve-Nachweis beschädigt", "P2", "auto",
            detail=msg,
            next_step=("Snapshot neu ziehen: "
                       "`python3 scripts/reserve_snapshot_heiler.py --fix` "
                       "baut Zertifikat und Gedächtnisse aus dem Bestand neu "
                       "(kein erfundenes READY); danach "
                       "`python3 scripts/reserve_readiness.py` für die echte "
                       "Nachmessung. Ursache: " + " | ".join(schaden[:2])))
    drift_slugs = list(RESERVE_DIAGNOSE.get("drifted") or [])
    nachweis_traegt = (RESERVE_DIAGNOSE.get("certified", 0) + len(drift_slugs)
                       >= RESERVE_DIAGNOSE.get("minimum", 0))
    if drift_slugs and nachweis_traegt:
        return _f(
            "content-reserve", "Reserve-Zertifikat veraltet (Heiler-Drift)",
            "P2", "auto", detail=msg,
            next_step=(
                "Nachzertifizierung starten: "
                "`python3 scripts/reserve_recert.py --fix` – misst nur die "
                f"{len(drift_slugs)} nach der Zertifizierung geheilten Entwürfe "
                "am echten Gate neu und schreibt `data/reserve-readiness.json` "
                "fort. Der Bot-Watchdog tut das ab #462 im selben Lauf selbst; "
                "bleibt der Befund stehen, fehlte die Messkette (Exit 3)."))
    return _f(
        "content-reserve", "Content-Reserve niedrig", "P2", "auto", detail=msg,
        next_step=("`data/reserve-readiness.json` auf konkrete Gate-Blocker prüfen; "
                   "anschließend den letzten Lauf von `content-reserve.yml` "
                   "kontrollieren und mindestens 4 zertifizierte Kandidaten herstellen."))


def check_pinterest_duplicate():
    """Prüft PINTEREST-REPORT auf Duplikat-Befunde."""
    report = BLOG_DIR / "PINTEREST-REPORT.md"
    if not report.is_file():
        return None, "Pinterest-Report fehlt"
    try:
        txt = report.read_text(encoding="utf-8")
        if "Duplikat" in txt or "duplicate" in txt.lower():
            # Suche nach FAIL
            if "❌" in txt or "🔴" in txt or "Probleme" in txt:
                return False, "Duplikate im Pinterest-Report"
    except OSError:
        return None, "Report nicht lesbar"
    return True, "keine Duplikate"


def check_pinterest_report_freshness():
    """Beweist, dass PINTEREST-REPORT zum Quellenstand gehört.

    Vor dem Provenienz-Fix konnte ein Reserve-/SEO-Commit einen alten Report
    mitnehmen. Dann eröffnete der nächste Alarm-Lauf ein Issue anhand eines
    Befunds, den der Report zwar zeigte, der im aktuellen Korpus aber längst
    nicht mehr existierte. Fehlende oder nicht passende Provenienz ist deshalb
    kein Grün, sondern ein maschinell behebbarer Frische-Befund.
    """
    report = BLOG_DIR / "PINTEREST-REPORT.md"
    if pinterest_audit is None:
        return None, "Pinterest-Report-Prüfer nicht importierbar"
    if not report.is_file():
        return False, "Pinterest-Report fehlt"
    try:
        text = report.read_text(encoding="utf-8")
        actual = pinterest_audit.report_source_fingerprint(text)
        if actual is None:
            return False, "Pinterest-Report ohne Quellfingerabdruck (altes Format)"
        expected = pinterest_audit.source_fingerprint()
    except (OSError, ValueError) as exc:
        return None, f"Report-Provenienz nicht prüfbar: {exc}"
    if actual != expected:
        return False, "Pinterest-Report veraltet (Quellfingerabdruck passt nicht)"
    return True, "Report aktuell zum Quellenstand"


def build_bilanz():
    """Publikationstag-Bilanz wie im alten Watchdog, aber als Funktion."""
    if cg is None:
        return None, 0, 0, "-", "cadence_guard nicht importierbar"

    names = ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"]
    today = datetime.date.today()
    now = datetime.datetime.now(datetime.timezone.utc)
    minute = now.hour * 60 + now.minute
    minimum = effective_min()

    day = None
    for back in range(0, 10):
        d = today - datetime.timedelta(days=back)
        if d.weekday() not in cg.PUBLICATION_DAYS:
            continue
        if d == today and minute < (18 * 60 + 30):
            continue
        day = d
        break

    if day is None:
        return "SKIP", 0, minimum, "-", "kein abgeschlossener Publikationstag im Prüfbereich"

    posts = cg.load_posts()
    count = len(cg.published_on(posts, day))
    status = "OK" if count >= minimum else ("FAIL" if count == 0 else "WARN")
    text = f"{names[day.weekday()]} {day.isoformat()}: {count}/{minimum} Artikel"
    return status, count, minimum, day.isoformat(), text

def _f(fid, title, severity="P2", owner="auto", channel="", detail="",
       next_step="", evidence=(), ladder=None, once=False, akut=False):
    """Kurzform für einen Befund.

    Die wichtigste Zeile in jedem Aufruf ist `owner`:
      · `auto`  – eine Maschine kann das heilen → Automations-Ticket (P1/P2)
      · `human` – nur ein Mensch kann das heilen → Fach-Ticket mit Kadenz
    Genau diese Unterscheidung hat in #272 gefehlt (Alarm ohne Besitzer und
    ohne Schließpfad).

    `akut=True` markiert die AUSFALL-Klasse (#676): Der Meldetakt wird an den
    Ausfall gebunden (Stunden statt 72 h), weil der Ausfall-Takt stündlich
    misst. Nur Befunde, die die öffentliche Auslieferung oder die
    Produktionslinie betreffen, dürfen das tragen – ein akuter Takt für einen
    chronischen Befund wäre Taktfeuer.
    """
    return ar.Finding(
        id=fid, title=title, detail=detail, severity=severity, owner=owner,
        channel=channel or (ar.GENERIC_CHANNEL if owner == "auto" else "human-action"),
        next_step=next_step, evidence=tuple(evidence),
        ladder=tuple(ladder or ar.ESCALATION_LADDER), once=once, akut=akut)


def pinterest_domain_block():
    """Aktive Pinterest-Domain-Sperre (data/pinterest_domain_block.json) oder None.

    Solange Pinterest die Domain sperrt (Spam-Markierung, seit 27.08.2026),
    pinnt der Betrieb BEWUSST nicht (`spam_guard.py` blockt jeden Pin). In
    diesem Zustand ist ein toter Token ein Hinweis, kein Zwischenfall – die
    Reihenfolge ist: erst Domain frei, dann Token neu autorisieren.
    """
    path = BLOG_DIR / "data" / "pinterest_domain_block.json"
    if not path.is_file():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    if not isinstance(data, dict) or not str(data.get("since") or "").strip():
        return None
    return data


def check_pinterest_channel():
    """Bewertet den Pinterest-Kanal als GANZES (Domain-Sperre, Token, Frische).

    Rückgabe: (findings, kurztext) – der Kurztext landet in CHECK7/CHECK10.
    """
    findings = []
    state_path = BLOG_DIR / "data" / "pinterest_token_state.json"
    block = pinterest_domain_block()

    if not state_path.is_file():
        findings.append(_f(
            "pinterest-lagebild", "Pinterest-Lagebild fehlt", "P2", "auto",
            detail="data/pinterest_token_state.json fehlt – der Kanal hat kein Lagebild.",
            next_step="`pinterest-token.yml` einmal manuell starten (Actions → Run workflow)."))
        return findings, "Lagebild fehlt"

    try:
        data = json.loads(state_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        findings.append(_f(
            "pinterest-lagebild", "Pinterest-Lagebild unlesbar", "P2", "auto",
            detail=f"data/pinterest_token_state.json nicht parsbar: {exc}",
            next_step="`pinterest-token.yml` neu laufen lassen – sie schreibt das Lagebild."))
        return findings, f"Lagebild unlesbar: {exc}"

    checked_at = _parse_ts(data.get("checked_at"))
    if checked_at is None:
        age_h = None
    else:
        age_h = (datetime.datetime.now(datetime.timezone.utc) - checked_at).total_seconds() / 3600.0

    severity = str(data.get("severity") or "unknown")
    source = data.get("source_label") or data.get("source") or "?"
    detail = str(data.get("detail") or data.get("next_action") or "")
    state = str(data.get("state") or "?")
    renewable = bool(data.get("renewable"))

    # Veraltetes Lagebild ist ein MASCHINELLER Befund: nicht der Kanal ist
    # fragwürdig, sondern die Wache, die ihn vermessen sollte.
    if age_h is None or age_h > STATE_MAX_AGE_HOURS:
        alt = "unbekannt" if age_h is None else f"{age_h:.0f} h"
        findings.append(_f(
            "pinterest-lagebild-veraltet", "Pinterest-Lagebild veraltet", "P2", "auto",
            detail=f"Letztes Lagebild {alt} alt (Fenster: {STATE_MAX_AGE_HOURS} h) – "
                   f"kein verlässlicher Befund möglich.",
            next_step="`pinterest-token.yml` prüfen (täglich 04:40 MESZ) – erst sie schreibt "
                      "ein geprüftes Lagebild.",
            evidence=[f"checked_at={data.get('checked_at')}"]))
        return findings, f"Lagebild {alt} alt"

    if block:
        since = str(block.get("since") or "")[:10]
        reason = str(block.get("reason") or "Domain bei Pinterest gesperrt")
        findings.append(_f(
            "pinterest-kanal-geparkt", "Pinterest-Kanal geparkt: Domain-Sperre aktiv",
            "P3", "human", PINTEREST_PARKED_CHANNEL,
            detail=f"Seit {since} gesperrt ({reason[:140]}). Solange die Sperre steht, pinnt "
                   f"der Betrieb bewusst nicht – Pins würden die Sperre verlängern.",
            next_step="Domain bei Pinterest freibekommen (Kontaktformular „Link gesperrt“, "
                      "Vorlage: `docs/PINTEREST-SPIELBUCH.md`), danach "
                      "`python3 scripts/spam_guard.py --domain-unblock`. Erst DANN lohnt die "
                      "Token-Neu-Autorisierung.",
            evidence=[f"data/pinterest_domain_block.json: since={since}"],
            ladder=PINTEREST_PARKED_LADDER))
        if severity == "red":
            findings.append(_f(
                "pinterest-token", "Pinterest-Token tot (Kanal ohnehin geparkt)",
                "P3", "human", PINTEREST_PARKED_CHANNEL,
                detail=f"Token {state} – Quelle: {source} – {detail[:120]}. Derzeit ohne "
                       f"Betriebswirkung, weil die Domain gesperrt ist.",
                next_step="Nach der Domain-Freigabe: einmalige Neu-Autorisierung "
                          "(`docs/PINTEREST-TOKEN-RUNBOOK.md`).",
                evidence=[f"state={state}", f"source={source}", f"renewable={renewable}"],
                ladder=PINTEREST_PARKED_LADDER))
        return findings, f"Kanal geparkt (Domain-Sperre seit {since}), Token {state}"

    if severity == "red":
        findings.append(_f(
            "pinterest-token", "Pinterest-Token tot: einmalige Neu-Autorisierung nötig",
            "P2", "human", PINTEREST_TOKEN_CHANNEL,
            detail=f"Token {state} – Quelle: {source} – {detail[:140]}",
            next_step="Actions → Pinterest-Token-Wache → Run workflow (`show_auth_url`), "
                      "dann Code eintauschen – Runbook `docs/PINTEREST-TOKEN-RUNBOOK.md`.",
            evidence=[f"state={state}", f"source={source}", f"renewable={renewable}"]))
        return findings, f"Token {state} (Quelle {source}) – Mensch nötig"

    if severity == "amber":
        findings.append(_f(
            "pinterest-token-amber", "Pinterest-Token läuft ab",
            "P2", "auto" if renewable else "human", PINTEREST_TOKEN_CHANNEL,
            detail=f"Token {state} – Quelle: {source} – {detail[:140]}",
            next_step=("Die Token-Wache erneuert proaktiv (täglich 04:40 MESZ) – "
                       "nur beobachten." if renewable else
                       "Ohne Refresh-Token kann nur ein Mensch erneuern: "
                       "`docs/PINTEREST-TOKEN-RUNBOOK.md`."),
            evidence=[f"state={state}", f"renewable={renewable}"]))
        return findings, f"Token {state} (Quelle {source})"

    return findings, f"Token OK (Quelle {source})"


def run_all(triage=False, *, seit_lauf_id=None):
    """Alle Prüfungen – oder, im Ausfall-Takt, nur die Ausfall-Klasse.

    ``triage=True`` ist der stündliche Meldetakt (#676 Teil 2): read-only,
    ohne Hugo, ohne Reserve-Produktion, ohne Report-Nachzug. Gemessen wird
    ausschließlich, was die öffentliche Auslieferung oder die
    Produktionslinie blockiert. Alles andere bleibt im Voll-Lauf (08:30 UTC).

    WICHTIG (Vertrag C2): Eine übersprungene Messung ist KEIN Grün. Die
    nicht gemessenen Checks stehen deshalb als ``ÜBERSPRUNGEN`` in der Env –
    niemals als ``OK``.

    ``seit_lauf_id`` (#1503, Option B) begrenzt die Run-Historie der
    Auslieferungs-Kette auf abgeschlossene Läufe jünger als dieser
    Referenzlauf: Beim Sofortschließen nach einem grünen Deploy ist der
    Heil-Lauf selbst noch nicht abgeschlossen, sein blockierter Vorgänger
    darf dann nicht mehr als aktueller Befund gelten. Ohne Grenze bleibt
    `run_all()` verhaltenstreu.
    """
    findings = []
    env = {}
    if triage:
        env["MODUS"] = "AUSFALL-TAKT (stündlich, nur Ausfall-Klasse)"

    # 1a META: Produktions-Wache
    count, err = check_workflow_liveness(PRODUKTIONS_WACHE_WORKFLOW, hours=26)
    if count is None:
        # Fallback auf Datei-Alter
        ok, msg = check_produktions_status_age(30)
        if ok:
            env["CHECK1A"] = f"OK (Fallback: {msg})"
        else:
            env["CHECK1A"] = f"FAIL ({msg} / gh: {err})"
            findings.append(_f(
                "produktions-wache", "Produktions-Wache dreht nicht", "P1", "auto",
                detail=f"{msg} (gh: {err})"[:200],
                next_step="Cron/Workflow `produktions-wache.yml` prüfen – ohne sie ist die "
                          "Ausfall-Erkennung blind.",
                evidence=[f"CHECK1A={env['CHECK1A']}"]))
    elif count == 0:
        env["CHECK1A"] = "FAIL"
        findings.append(_f(
            "produktions-wache", "Produktions-Wache dreht nicht", "P1", "auto",
            detail="Kein Lauf in den letzten 26 h – die Ausfall-Erkennung ist derzeit blind.",
            next_step="Cron/Workflow `produktions-wache.yml` prüfen (Cron aktiv? Repo inaktiv?).",
            evidence=["CHECK1A=FAIL (0 Läufe/26 h)"]))
    else:
        env["CHECK1A"] = f"OK ({count} Lauf/Läufe in 26h)"

    # 1b Bilanz
    if triage:
        env["CHECK1B"] = TRIAGE_SKIP
        env["BILANZ_TEXT"] = ""
        env["BILANZ_TAG"] = "-"
        env["BILANZ_COUNT"] = "0"
        env["BILANZ_MIN"] = "0"
        status, count_b, min_b, tag_b, text_b = "SKIP", 0, 0, "-", ""
    else:
        status, count_b, min_b, tag_b, text_b = build_bilanz()
        env["CHECK1B"] = status
        env["BILANZ_TEXT"] = text_b
        env["BILANZ_TAG"] = tag_b
        env["BILANZ_COUNT"] = str(count_b)
        env["BILANZ_MIN"] = str(min_b)

    # Nur alarmieren wenn Wache nicht aktiv (Dedupe)
    wache_da = env["CHECK1A"].startswith("OK")
    if not wache_da and status not in ("SKIP",):
        if status == "FAIL":
            findings.append(_f(
                "kadenz", f"Kein Artikel am Publikationstag {tag_b}", "P1", "auto",
                detail=f"0 von {min_b} Artikeln am {tag_b}.",
                next_step="Actions → Content-Engine v2 → letzter Lauf → Phase 1 "
                          "(Tageslimit, Themenpool, API-Keys).",
                evidence=[f"BILANZ={text_b}"]))
        elif status == "WARN":
            findings.append(_f(
                "kadenz", f"Nur {count_b} von {min_b} Artikeln am Publikationstag {tag_b}",
                "P2", "auto", detail=text_b,
                next_step="Kadenz-Endkontrolle (Mo/Mi/Fr) schließt das auf – "
                          "sonst Engine manuell triggern.",
                evidence=[f"BILANZ={text_b}"]))

    # 2 Syntax
    #
    # DAUERHEILUNG #864 (25.10.2026): Der Befund trägt `auto` – also muss es
    # einen maschinellen Weg geben. Bis heute stand hier eine Arbeitsanweisung
    # an einen Menschen („Betroffenes Skript reparieren"), während das Ticket
    # sich nur schließen kann, wenn der Befund verschwindet. Jetzt nennt der
    # nächste Schritt den Heiler, der im selben Workflow läuft
    # (`scripts/skript_syntax_heiler.py --fix --commit`): letzte kompilierbare
    # Fassung, auditiert in `data/skript_syntax_heilungen.jsonl`.
    ok, err = check_syntax()
    if ok:
        env["CHECK2"] = "OK"
    else:
        env["CHECK2"] = "FAIL"
        dateien = [f.datei for f in syntax_fehler()]
        findings.append(_f(
            "skript-syntax", "Skript-Syntaxfehler", "P1", "auto",
            detail=str(err)[:300],
            next_step="Selbstheilung: `python3 scripts/skript_syntax_heiler.py --fix --commit` "
                      "stellt die letzte kompilierbare Fassung her (Audit in "
                      "`data/skript_syntax_heilungen.jsonl`); bleibt der Fund ohne "
                      "Heilweg (`kein-vorgaenger`/`wiederholungsbremse`), ist die "
                      "Datei menschlicher Besitz.",
            evidence=[f"Syntax: {str(err)[:200]}"]
                     + [f"Betroffen: {d}" for d in dateien[:4]]))

    # 3b Auslieferungs-Kette VOR der Live-Messung lesen: Der HTTP-Status ist
    # die Folge, der abgebrochene Deploy-Schritt die Ursache (#676).
    if seit_lauf_id is None:
        deploy_lage, block_schritt, blockade_beleg = deploy_blockade()
    else:
        deploy_lage, block_schritt, blockade_beleg = deploy_blockade(
            seit_lauf_id=seit_lauf_id)
    if deploy_lage == "ausgeliefert":
        env["CHECK3B"] = "OK"
    elif deploy_lage == "uebersprungen":
        env["CHECK3B"] = f"OK ({blockade_beleg})"
    elif deploy_lage == "blockiert":
        env["CHECK3B"] = f"FAIL (Schritt: {block_schritt})"
    else:
        env["CHECK3B"] = f"UNKNOWN ({blockade_beleg})"

    # 3 Live-Site – Profi: Offline = WARN, nicht FAIL (vermeidet Fehlalarm im Sandbox/Runner ohne Netz)
    slug, dt = newest_slug()
    if slug:
        ok, code = check_live_site(slug)
        if ok is True:
            env["CHECK3"] = f"OK ({slug} → {code})"
        elif ok is None:
            env["CHECK3"] = f"WARN ({slug} → {code})"
            # Kein hartes Problem in Offline-Umgebung – nur Hinweis
            # In CI mit Internet wird das als OK/FAIL entschieden, nicht als WARN
        else:
            env["CHECK3"] = f"FAIL ({slug} → {code})"
            # URSACHE STATT SYMPTOM (Dauerheilung #676, 09.10.2026):
            # „Deploy prüfen, ggf. Catchup triggern“ war am 09.10. der
            # falsche Ratschlag – der Catchup lief stündlich und hatte den
            # Deploy sechsmal angestoßen, alle Läufe starben am selben
            # Schritt. Wer das Ticket öffnet, muss den Schritt sehen, nicht
            # eine Maßnahme, die den Ausfall verlängert.
            #
            # REPARATUR 10.10.2026: `deploy_ausfall_spur()` (PR #684) liefert
            # die Fehlschlag-Serie samt Run-Id, `classify_deploy_jobs()`
            # (PR #686) den blockierenden Schritt. Beide Belege gehören in
            # EINEN Befund – zwei Befunde mit derselben id `live-site`
            # zeigten denselben Ausfall doppelt, einmal ohne Heilungsweg.
            findings.extend(live_site_findings(
                slug, code, deploy_lage, block_schritt, blockade_beleg,
                spur=(deploy_ausfall_spur(seit_lauf_id=seit_lauf_id)
                      if seit_lauf_id is not None else deploy_ausfall_spur())))
    else:
        env["CHECK3"] = "FAIL"
        findings.append(_f(
            "live-site", "Kein veröffentlichter Artikel gefunden", "P1", "auto",
            detail="In content/posts/ liegt kein veröffentlichter Artikel – "
                   "Deploy kann nicht geprüft werden.",
            next_step="Content-Engine prüfen (Actions → Content-Engine v2)."))

    # 3c Dauerheilung #676 (Teil 2): Die Blockade ist ein EIGENER Befund – auch
    # dann, wenn der neueste Artikel noch live ist. Ohne diese Zeile blieb ein
    # eingefrorener Auslieferungsweg unsichtbar, solange kein neuer Artikel
    # erschien: CHECK3 maß grün (der letzte Artikel war ja ausgeliefert),
    # CHECK3B maß „FAIL (Schritt: …)“, und aus CHECK3B entstand kein Befund.
    # Genau so lief es am 09.10.2026 – 19 h 38 min ohne Auslieferung, bemerkt
    # erst durch die 404 des nächsten Artikels. Der Ausfall-Takt (:05) macht
    # die Blockade jetzt sichtbar, bevor der nächste Artikel sie offenbart.
    if deploy_lage == "blockiert" and not any(
            f.id == "deploy-blockade" for f in findings):
        findings.append(deploy_blockade_finding(block_schritt, blockade_beleg))

    if triage:
        # Checks 4–10 gehören zum Voll-Lauf (08:30 UTC): Sie brauchen Hugo,
        # den Pinterest-Report, die Reserve-Zertifikate oder eine tägliche
        # Fenstermessung – im stündlichen Ausfall-Takt haben sie nichts zu
        # suchen. Sie werden hier bewusst NICHT gemessen und stehen deshalb
        # als ÜBERSPRUNGEN in der Env, niemals als OK (Vertrag C2: eine nicht
        # ausgeführte Messung ist kein Grün).
        for key in ("CHECK4", "CHECK5", "CHECK5B", "CHECK6", "CHECK7",
                    "CHECK7_OWNER", "CHECK7_CHANNEL", "CHECK8", "CHECK9",
                    "CHECK9B", "CHECK10", "CHECK11"):
            env[key] = TRIAGE_SKIP
        return env, findings, slug

    # 4 TLS
    if check_tls():
        env["CHECK4"] = "OK"
    else:
        env["CHECK4"] = "WAIT"

    # 5 Affiliate-Wache
    # Premium 15.09.2026 (#281): „Lauf vorhanden" ist kein Beweis – ein
    # Wache-Skript, das dauerhaft rot dreht, ist genauso blind wie ein
    # stiller Ausfall. Gewertet wird deshalb der FEHLERFREIE Lauf (C2:
    # eine nicht ausgeführte Messung ist kein Grün).
    count_aff, success_aff, running_aff, aff_err = workflow_run_evidence(
        AFFILIATE_WACHE_WORKFLOW, hours=AFFILIATE_STATE_MAX_AGE_HOURS)
    if count_aff is None:
        grund = f": {aff_err[:80]}" if aff_err else ""
        env["CHECK5"] = f"UNKNOWN (gh Fehler{grund})"
    elif count_aff == 0:
        env["CHECK5"] = "FAIL"
        findings.append(_f(
            "affiliate-wache", "Affiliate-Integritäts-Wache dreht nicht", "P2", "auto",
            detail="Kein Lauf in den letzten 30 h – Affiliate-Links können unbemerkt brechen.",
            next_step="Workflow `affiliate-integrity-daily.yml` prüfen (täglich 06:00 MESZ)."))
    elif success_aff == 0 and not running_aff:
        env["CHECK5"] = f"FAIL ({count_aff} Läufe, keiner fehlerfrei)"
        findings.append(_f(
            "affiliate-wache", "Affiliate-Integritäts-Wache läuft rot", "P2", "auto",
            detail=f"{count_aff} Lauf/Läufe in den letzten 30 h, davon keiner fehlerfrei "
                   f"– der Render-Beweis wird nicht geführt (fail-closed).",
            next_step="Actions → Affiliate-Integritäts-Wache → letzten Lauf öffnen "
                      "(Hugo-Build/Detektor/Selbsttest); Gate ggf. mit --selftest prüfen.",
            evidence=[f"Läufe={count_aff}", f"fehlerfrei={success_aff}"]))
    elif running_aff and not success_aff:
        env["CHECK5"] = f"WAIT ({count_aff} Läufe, einer läuft)"
    else:
        env["CHECK5"] = f"OK ({count_aff} Läufe, {success_aff} fehlerfrei)"

    # 5b Affiliate-Report
    ok_aff, msg_aff = check_affiliate_integrity()
    if ok_aff is False:
        env["CHECK5B"] = f"FAIL ({msg_aff})"
        findings.append(_f(
            "affiliate-integritaet", "Affiliate-Integrität offen", "P1", "auto",
            detail=str(msg_aff),
            next_step="`AFFILIATE-INTEGRITY-REPORT.md` prüfen – Auto-Heilung läuft "
                      "täglich 06:00 MESZ.",
            evidence=[f"CHECK5B={msg_aff}"]))
    elif ok_aff is None:
        env["CHECK5B"] = f"WARN ({msg_aff})"
    else:
        env["CHECK5B"] = "OK"

    # 6 Pinterest-Watchdog
    count_pin, _ = check_workflow_liveness(PINTEREST_WATCHDOG_WORKFLOW, hours=30)
    if count_pin is None:
        env["CHECK6"] = "UNKNOWN"
    elif count_pin == 0:
        env["CHECK6"] = "FAIL"
        findings.append(_f(
            "pinterest-watchdog", "Pinterest-Watchdog dreht nicht", "P2", "auto",
            detail="Kein Lauf in den letzten 30 h – Spam-/SEO-Signale bleiben unbemerkt.",
            next_step="Workflow `pinterest-watchdog.yml` prüfen (täglich 06:30 MESZ)."))
    else:
        env["CHECK6"] = f"OK ({count_pin} Läufe)"

    # 7 Pinterest-Kanal (Domain-Sperre + Token + Frische) – MIT BESITZER
    pin_findings, pin_text = check_pinterest_channel()
    findings += pin_findings
    owned = pin_findings[0] if pin_findings else None
    if owned is None:
        env["CHECK7"] = f"OK ({pin_text})"
    elif owned.owner == "human":
        env["CHECK7"] = f"HUMAN ({pin_text})"
    else:
        env["CHECK7"] = f"FAIL ({pin_text})"
    env["CHECK7_OWNER"] = owned.owner if owned else "-"
    env["CHECK7_CHANNEL"] = owned.channel if owned else "-"

    # 10 Pinterest-Kanal geparkt? (Domain-Sperre)
    block = pinterest_domain_block()
    env["CHECK10"] = (f"PARKED (Domain-Sperre seit {str(block.get('since'))[:10]})"
                      if block else "OK (keine Sperre)")

    # 8 Content-Reserve
    ok_res, msg_res = check_content_reserve()
    if ok_res is False:
        env["CHECK8"] = f"WARN ({msg_res})"
        findings.append(reserve_finding(str(msg_res)))
    else:
        env["CHECK8"] = f"OK ({msg_res})"

    # 9 Pinterest Duplikate
    ok_dup, msg_dup = check_pinterest_duplicate()
    if ok_dup is False:
        env["CHECK9"] = f"FAIL ({msg_dup})"
        findings.append(_f(
            "pinterest-duplikate", "Pinterest-Duplikat-Signal", "P2", "auto", detail=str(msg_dup),
            next_step="`PINTEREST-REPORT.md` und `scripts/pinterest_pin_text_sync.py` prüfen."))
    else:
        env["CHECK9"] = "OK"

    # 9b Provenienz des Pinterest-Reports. Ein alter Report darf weder als
    # aktueller Grün-Nachweis noch als Grundlage für ein neues Issue dienen.
    ok_report, msg_report = check_pinterest_report_freshness()
    if ok_report is False:
        env["CHECK9B"] = f"FAIL ({msg_report})"
        findings.append(_f(
            "pinterest-report", "Pinterest-Report veraltet oder ohne Nachweis", "P2", "auto",
            detail=str(msg_report),
            next_step="Pinterest-Watchdog manuell starten: `python3 scripts/pinterest_check.py --fix`; "
                      "anschließend PINTEREST-REPORT.md committen.",
            evidence=[f"CHECK9B={msg_report}"]))
    elif ok_report is None:
        env["CHECK9B"] = f"WARN ({msg_report})"
    else:
        env["CHECK9B"] = "OK"

    # 11 Offene Änderungsvorschläge ohne Bewegung – MIT BESITZER (Mensch).
    # Chronische Klasse: gehört in den Voll-Lauf, nie in den Ausfall-Takt.
    pr_befund, pr_text = check_pr_bestand()
    env["CHECK11"] = pr_text
    if pr_befund is not None:
        findings.append(pr_befund)

    return env, findings, slug


def check_pr_bestand(messe=None):
    """Check 11 – offene Änderungsvorschläge ohne Bewegung (14.11.2026).

    Rückgabe ``(Befund-oder-None, CHECK11-Text)``. Die Messung selbst liegt
    in `scripts/pr_bestand_wache.py`; hier bekommt sie Besitzer und
    Schließpfad (D12): Nur ein Mensch entscheidet, ob ein Vorschlag
    zusammengeführt, aktualisiert oder geschlossen wird – der Befund ist
    deshalb `human`, P3. Er fällt aus Messung und Bericht, sobald keiner
    mehr liegt; das Fach-Ticket schließt der Mensch, der entschieden hat.

    Nicht messbar ist kein Grün und kein Befund (C2, „Offline ist kein
    Ausfall“): Der Text sagt UNKNOWN, ein Ticket entsteht daraus nicht.
    """
    try:
        import pr_bestand_wache as pbw  # noqa: PLC0415 – Wache gehört zum Bestand
    except ImportError as fehler:
        return None, f"UNKNOWN (PR-Bestands-Wache nicht importierbar: {fehler})"
    try:
        messung = (messe or pbw.messe)()
    except pbw.NichtMessbar as grund:
        return None, f"UNKNOWN (nicht messbar: {str(grund)[:160]})"
    liegend = messung["liegend"]
    if not liegend:
        return None, f"OK ({messung['kurztext']})"
    befund = _f(
        pbw.BEFUND_ID, "Offene Änderungsvorschläge liegen ohne Bewegung",
        "P3", "human",
        detail=messung["kurztext"] + ".",
        next_step=pbw.NAECHSTER_SCHRITT,
        evidence=[pbw.zeile(eintrag) for eintrag in liegend[:20]])
    return befund, f"HUMAN ({messung['kurztext']})"


def split_findings(findings):
    """Trennt Befunde nach Besitzer – die Kernregel des Alarm-Routings.

    `machine` steuert das Automations-Ticket (und NUR dieses).
    `human` geht in seinen Fach-Kanal mit Kadenz – und hält das
    Automations-Ticket niemals offen (Sackgassen-Verbot aus #272).
    """
    machine = [f for f in findings if f.owner == "auto"]
    human = [f for f in findings if f.owner == "human"]
    return machine, human


def write_report(env, findings):
    machine, human = split_findings(findings)
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    triage = str(env.get("MODUS", "")).startswith("AUSFALL-TAKT")
    modus = (env.get("MODUS") if triage else
             "VOLL-LAUF – Selbstüberwachung aller kritischen Automatisierungen")
    lines = [
        "# 🤖 BOT-WATCHDOG-REPORT (Profi-Agentur-Level)",
        "",
        f"**Letzter Lauf:** {now}",
        f"**Branch:** main · **Modus:** {modus}",
        "",
        "## Checks",
        "",
        f"- **Check 1a (Produktions-Wache aktiv):** {env.get('CHECK1A','?')}",
        f"- **Check 1b (Publikationstag-Bilanz):** {env.get('CHECK1B','?')} – {env.get('BILANZ_TEXT','')}",
        f"- **Check 2 (Skript-Syntax):** {env.get('CHECK2','?')}",
        f"- **Check 3 (Live-Site):** {env.get('CHECK3','?')}",
        f"- **Check 3b (Auslieferungs-Kette):** {env.get('CHECK3B','?')}",
        f"- **Check 4 (GitHub-TLS):** {env.get('CHECK4','?')}",
        f"- **Check 5 (Affiliate-Wache aktiv):** {env.get('CHECK5','?')}",
        f"- **Check 5b (Affiliate-Integrität):** {env.get('CHECK5B','?')}",
        f"- **Check 6 (Pinterest-Watchdog aktiv):** {env.get('CHECK6','?')}",
        f"- **Check 7 (Pinterest-Kanal):** {env.get('CHECK7','?')}",
        f"- **Check 8 (Content-Reserve):** {env.get('CHECK8','?')}",
        f"- **Check 9 (Pinterest-Duplikate):** {env.get('CHECK9','?')}",
        f"- **Check 9b (Pinterest-Report-Provenienz):** {env.get('CHECK9B','?')}",
        f"- **Check 10 (Pinterest-Kanal geparkt?):** {env.get('CHECK10','?')}",
        f"- **Check 11 (Änderungsvorschläge ohne Bewegung):** {env.get('CHECK11','?')}",
        "",
        "## Alarm-Routing",
        "",
        f"- **Maschinell behebbar (Automations-Ticket `{ar.GENERIC_CHANNEL if ar else 'bot-watchdog'}`):** {len(machine)}",
        f"- **Menschlicher Besitz (Fach-Kanal mit Kadenz):** {len(human)}",
        "",
    ]
    if machine:
        lines += ["### 🔧 Maschine heilt (blockiert den Betrieb)", ""]
        lines += [f.line() for f in machine]
        lines += [""]
    if human:
        lines += ["### 🙋 Mensch heilt (eigener Kanal, eigene Kadenz)", ""]
        lines += [f.line() for f in human]
        lines += ["", "_Diese Befunde öffnen und blockieren KEIN Automations-Ticket – "
                       "sie haben je ein Fach-Ticket mit Runbook und Eskalationsleiter._", ""]
    if not machine and not human:
        if triage:
            lines += [
                "## Ergebnis", "",
                "✅ **AUSFALL-TAKT GRÜN** – Produktions-Wache lebt, Skript-Syntax sauber, "
                "neuester Artikel live und die Auslieferungs-Kette nicht blockiert.",
                "",
                "_Der Ausfall-Takt misst nur die Ausfall-Klasse. Die übrigen Checks "
                "(TLS, Affiliate, Pinterest, Reserve) laufen im Voll-Lauf um 08:30 UTC – "
                "sie sind hier als ÜBERSPRUNGEN geführt, nicht als grün (Vertrag C2)._", ""]
        else:
            lines += ["## Ergebnis", "",
                      "✅ **ALLES OK** – alle Wachen leben, Live-Site aktuell, Affiliate- und "
                      "Pinterest-Kanäle im grünen Bereich.", ""]
    takt = ("stündlich :05 UTC (Ausfall-Klasse) + täglich 08:30 UTC (Voll-Lauf)"
            if triage else "täglich 08:30 UTC + stündlich :05 UTC für die Ausfall-Klasse")
    lines += ["---",
              f"*Automatisch erstellt vom Bot-Watchdog ({takt}) – "
              "Profi-Agentur-Level, Alarm-Routing seit #272, Meldetakt an den "
              "Ausfall gebunden seit #676.*", ""]
    REPORT_PATH.write_text("\n".join(lines), encoding="utf-8")
    return REPORT_PATH


def emit_env(env, findings):
    """Schreibt /tmp/bot_watchdog.env sicher (ohne EOF-Kollision) + problems.txt.

    WICHTIG (Fix #272): `PROBLEMS` enthält AUSSCHLIESSLICH maschinell behebbare
    Befunde. Menschliche Befunde stehen in `HUMAN_ACTIONS` – sonst hält ein
    Browser-Handschlag das Automations-Ticket für immer offen (Sackgasse).
    """
    machine, human = split_findings(findings)
    delim = f"EOF_{datetime.datetime.now().strftime('%Y%m%d%H%M%S')}_{os.getpid()}"
    env_path = Path("/tmp/bot_watchdog.env")
    prob_path = Path("/tmp/problems.txt")
    prob_env_path = Path("/tmp/bot_watchdog_problems.env")

    machine_text = "\n".join(f.line() for f in machine)
    human_text = "\n".join(f.line() for f in human)

    with env_path.open("w", encoding="utf-8") as f:
        for k, v in env.items():
            safe_v = str(v).replace("\n", " ").replace("\r", "")
            f.write(f"{k}={safe_v}\n")
        f.write(f"MACHINE_COUNT={len(machine)}\n")
        f.write(f"HUMAN_COUNT={len(human)}\n")

    prob_path.write_text(machine_text, encoding="utf-8")
    prob_env_path.write_text(machine_text, encoding="utf-8")

    # Findings als JSON für den Routing-Schritt (--route) im selben Lauf
    if ar is not None:
        try:
            FINDINGS_PATH.write_text(
                json.dumps([f.as_dict() for f in findings], ensure_ascii=False, indent=2),
                encoding="utf-8")
        except (OSError, TypeError) as exc:
            print(f"⚠️  Findings konnten nicht gesichert werden: {exc}")

    # Für GitHub Actions: schreibe in GITHUB_ENV falls vorhanden
    gha_env = os.environ.get("GITHUB_ENV")
    if gha_env:
        with open(gha_env, "a", encoding="utf-8") as out:
            for k, v in env.items():
                safe_v = str(v).replace("\n", " ").replace("\r", "")
                out.write(f"{k}={safe_v}\n")
            out.write(f"MACHINE_COUNT={len(machine)}\n")
            out.write(f"HUMAN_COUNT={len(human)}\n")
            out.write(f"PROBLEMS<<{delim}\n")
            out.write(machine_text + "\n")
            out.write(f"{delim}\n")
            out.write(f"HUMAN_ACTIONS<<{delim}_h\n")
            out.write(human_text + "\n")
            out.write(f"{delim}_h\n")
    return env_path, prob_path


def route_issues(args):
    """Meldet Befunde über den Alarm-Router (Besitz, Kadenz, Schließpfad).

    Der Melder darf NIE selbst zum Vorfall werden (Lehre aus #209/#227):
    Diese Funktion wirft nicht und liefert immer Exit 0 – Fehler stehen im
    Bericht und (in CI) als `::error::`-Annotation im Lauf-Log.
    """
    findings = _load_findings_for_route()
    if findings is None:
        _env, findings, _slug = run_all(triage="--triage" in args)
    machine, human = split_findings(findings)
    print(f"Alarm-Routing: {len(machine)} maschinell · {len(human)} menschlich")

    if ar is None:
        print("⚠️  alert_router.py nicht importierbar – Routing übersprungen.")
        return 0

    # KI-Autopilot (06.12.2026): Menschen-Kanäle eröffnen keine Tickets mehr.
    # Die Entscheidung steht an EINER Stelle (data/betriebsmodell.yaml).
    try:
        import betriebsmodell  # noqa: PLC0415
        menschen_tickets = betriebsmodell.menschliche_tickets()
    except Exception:  # noqa: BLE001 – im Zweifel der alte, lautere Weg
        menschen_tickets = True
    client = ar.GhClient()
    if not client.repo:
        print("⚠️  Kein GITHUB_REPOSITORY – Routing nur als Plan (lokaler Lauf).")
        report = ar.route(findings, client, dry_run=True, menschen_tickets=menschen_tickets)
    else:
        report = ar.route(findings, client, dry_run="--dry-run" in args,
                          menschen_tickets=menschen_tickets)

    print(json.dumps(report, ensure_ascii=False, indent=2))
    _write_step_summary(findings, report)

    for err in report.get("errors") or []:
        line = f"Alarm-Routing: {err}"
        print(f"::error::{line}" if os.environ.get("GITHUB_ACTIONS") else f"❌ {line}")
    return 0


def _load_findings_for_route():
    """Findings aus dem Prüfschritt desselben Laufs (max. 30 Minuten alt)."""
    try:
        if not FINDINGS_PATH.is_file():
            return None
        age = (datetime.datetime.now(datetime.timezone.utc)
               - datetime.datetime.fromtimestamp(FINDINGS_PATH.stat().st_mtime,
                                                 datetime.timezone.utc)).total_seconds()
        if age > 1800:
            return None
        return [ar.Finding.from_dict(d) for d in json.loads(FINDINGS_PATH.read_text(encoding="utf-8"))]
    except (OSError, json.JSONDecodeError, TypeError, ValueError) as exc:
        print(f"⚠️  Findings-Cache unbrauchbar ({exc}) – prüfe neu.")
        return None


def _write_step_summary(findings, report):
    """Kompakte Zusammenfassung für die Actions-Seite (Profi-Standard)."""
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if not summary:
        return
    machine, human = split_findings(findings)
    lines = ["## 🔔 Alarm-Routing", "",
             f"- Maschinell behebbar: **{len(machine)}** · Menschlicher Besitz: **{len(human)}**",
             "", "| Kanal | Aktion | Ticket | Grund |", "|---|---|---|---|"]
    for a in report.get("actions") or []:
        lines.append(f"| `{a.get('channel')}` | {a.get('action')} | "
                     f"{('#' + str(a['issue'])) if a.get('issue') else '–'} | {a.get('reason','')} |")
    if report.get("errors"):
        lines += ["", "### ⚠️ Fehler", ""] + [f"- {e}" for e in report["errors"]]
    lines += ["", "_Regel: menschliche Befunde öffnen kein Automations-Ticket und halten "
                  "keines offen – ein Ticket ohne Schließpfad ist ein Dauerläufer (#272)._", ""]
    try:
        with open(summary, "a", encoding="utf-8") as f:
            f.write("\n".join(lines))
    except OSError:
        pass


def selftest():
    errors = []
    # Test newest_slug
    try:
        slug, dt = newest_slug()
        if not slug:
            errors.append("newest_slug liefert keinen Slug (sollte mindestens einen finden)")
    except Exception as e:
        errors.append(f"newest_slug Exception: {e}")

    # Test bilanz
    try:
        status, cnt, min_v, tag, text = build_bilanz()
        if status not in ("OK","FAIL","WARN","SKIP",None):
            errors.append(f"build_bilanz status ungültig: {status}")
    except Exception as e:
        errors.append(f"build_bilanz Exception: {e}")

    # Syntaxmessung: Hier wird DER DETEKTOR geprüft, nicht der Repo-Stand.
    #
    # Meldung #864 (25.10.2026): Bis heute stand hier `check_syntax()` und
    # ein einziger Fund – damals ein IndentationError in einem fremden
    # Skript – kippte den Selbsttest. Der Workflow-Schritt „Selftest (Wache
    # muss sehen können)" starb damit VOR der Messung: alle Prüfungen, alle
    # Heilungen und das Alarm-Routing standen als `skipped` im Lauf, das
    # Ticket entstand erst durch die Nachmessung des Routers – und der Lauf
    # war rot, ohne dass ihn jemand reparieren konnte.
    #
    # Die Verwechslung ist der eigentliche Defekt: „Das Repo ist kaputt" ist
    # ein BEFUND (Check 2, maschinell heilbar). „Der Detektor sieht nichts"
    # ist ein WERKZEUGFEHLER (Abbruch, denn dann ist keine Aussage möglich).
    try:
        sichtbar, grund = syntax_detektor_sichtbar()
        if not sichtbar:
            errors.append(f"Syntaxdetektor blind: {grund}")
    except Exception as e:
        errors.append(f"Syntaxdetektor-Selbstprobe Exception: {e}")

    # Die Messung selbst muss laufen können (nicht: grün sein).
    try:
        funde = syntax_fehler()
        if not isinstance(funde, list):
            errors.append("syntax_fehler liefert keine Liste")
        # Ein Fund ist KEIN Werkzeugfehler: Er wird als Check 2 gemeldet,
        # geheilt (skript_syntax_heiler.py) und erst dann bewertet.
        print(f"ℹ️  Syntaxmessung: {len(funde)} Befund(e) im Arbeitsbaum"
              + (" (maschinell heilbar)" if funde else " – grün"))
    except Exception as e:
        errors.append(f"Syntaxmessung Exception: {e}")

    # Regression #676: Die Auslieferungs-Kette muss am Artefakt-Upload
    # erkannt werden – nicht am Workflow-Ergebnis. Ein deploy-Job, der vor
    # dem Upload abbricht, ist „blockiert", und der blockierende Schritt
    # muss benannt sein (damit das Ticket die Ursache trägt).
    try:
        lage, schritt, _beleg = classify_deploy_jobs([
            {"name": DEPLOY_JOB_NAME, "conclusion": "failure",
             "steps": [
                 {"name": "Release-Scorecard (Produktionswahrheit versiegeln, fail-closed)",
                  "conclusion": "failure"},
                 {"name": ARTEFAKT_SCHRITT, "conclusion": "skipped"}]},
            {"name": PAGES_JOB_NAME, "conclusion": "skipped"}])
        if lage != "blockiert" or not schritt:
            errors.append("classify_deploy_jobs erkennt blockierten Auslieferungsweg nicht")

        lage, _, _ = classify_deploy_jobs([
            {"name": DEPLOY_JOB_NAME, "conclusion": "success",
             "steps": [{"name": ARTEFAKT_SCHRITT, "conclusion": "success"}]},
            {"name": PAGES_JOB_NAME, "conclusion": "success"}])
        if lage != "ausgeliefert":
            errors.append("classify_deploy_jobs wertet eine belegte Auslieferung nicht als ausgeliefert")

        lage, _, _ = classify_deploy_jobs([
            {"name": DEPLOY_JOB_NAME, "conclusion": "success",
             "steps": [{"name": ARTEFAKT_SCHRITT, "conclusion": "success"}]},
            {"name": PAGES_JOB_NAME, "conclusion": "skipped"}])
        if lage != "blockiert":
            errors.append("classify_deploy_jobs übersieht ein ausgebliebenes Pages-Deployment (#537-Klasse)")

        lage, _, _ = classify_deploy_jobs([
            {"name": DEPLOY_JOB_NAME, "conclusion": "skipped", "steps": []}])
        if lage != "uebersprungen":
            errors.append("classify_deploy_jobs meldet einen übersprungenen Deploy als Befund")

        lage, _, _ = classify_deploy_jobs([])
        if lage != "unbekannt":
            errors.append("classify_deploy_jobs erfindet bei leerer Job-Liste ein Urteil")
    except Exception as e:
        errors.append(f"Auslieferungs-Ketten-Selftest Exception: {e}")

    # Regression #446: Ein grüner Lauf darf seine im selben Lauf geheilten
    # Funde als Historie behalten, ohne dass der Watchdog sie als offen zählt.
    try:
        if _affiliate_open_problems({
                "exit_code": 0, "content_problems": ["im Lauf geheilt"]}):
            errors.append("Affiliate-Watchdog wertet geheilten Legacy-Fund als offen")
        if _affiliate_open_problems({
                "exit_code": 0, "content_problems": ["historisch"],
                "unresolved_problems": []}):
            errors.append("Affiliate-Watchdog ignoriert explizite leere Restmenge nicht")
        if _affiliate_open_problems({
                "exit_code": 1, "content_problems": ["offen"]}) != ["offen"]:
            errors.append("Affiliate-Watchdog verliert roten Legacy-Fund")
        if state_contract_error({
                "state_schema_version": 2, "exit_code": 0,
                "content_problems": ["historisch"],
                "unresolved_problems": ["widerspruch"]}):
            pass
        else:
            errors.append("Affiliate-Watchdog akzeptiert widersprüchlichen grünen Zustand")
        if state_contract_error({
                "state_schema_version": 2, "exit_code": 0,
                "content_problems": ["historisch"],
                "unresolved_problems": []}):
            errors.append("Affiliate-Watchdog verwirft gültigen grünen v2-Zustand")
    except Exception as e:
        errors.append(f"Affiliate-Restmengen-Selftest Exception: {e}")

    # Test Pinterest-Kanal (sollte nicht crashen, liefert Findings + Text)
    try:
        pin_findings, pin_text = check_pinterest_channel()
        if not isinstance(pin_text, str) or not pin_text:
            errors.append("check_pinterest_channel liefert keinen Kurztext")
        for f in pin_findings:
            if f.owner not in ("auto", "human"):
                errors.append(f"Pinterest-Befund ohne gültigen Besitzer: {f.owner}")
            if not f.channel:
                errors.append(f"Pinterest-Befund ohne Kanal: {f.id}")
    except Exception as e:
        errors.append(f"check_pinterest_channel Exception: {e}")

    # Provenienz-Guard: nur die PARSER-Kernlogik selbst testen. Der aktuelle
    # Report darf hier bewusst veraltet sein – genau das soll der anschließende
    # Betriebscheck als maschinell heilbaren Befund melden, nicht der Selftest
    # als Werkzeugfehler fehlklassifizieren (Issue #390).
    try:
        if pinterest_audit is None:
            errors.append("pinterest_check.py nicht importierbar")
        else:
            probe = "**Quellfingerabdruck:** `" + ("a" * 64) + "`"
            if pinterest_audit.report_source_fingerprint(probe) != "a" * 64:
                errors.append("Pinterest-Report-Fingerabdruck-Parser defekt")
    except Exception as e:
        errors.append(f"Pinterest-Report-Provenienz-Selftest Exception: {e}")

    # Test reserve
    try:
        check_content_reserve()
    except Exception as e:
        errors.append(f"check_content_reserve Exception: {e}")

    # Test Alarm-Routing (Kern von #272): der Router muss verfügbar sein und
    # menschliche Befunde vom Automations-Ticket fernhalten.
    if ar is None:
        errors.append("alert_router.py nicht importierbar – Alarm-Routing blind")
    else:
        try:
            rc = ar._selftest()
            if rc != 0:
                errors.append("alert_router.py --selftest nicht bestanden")
        except Exception as e:
            errors.append(f"alert_router Selftest Exception: {e}")
        try:
            mensch = _f("pinterest-token", "Token tot", owner="human",
                        channel=PINTEREST_TOKEN_CHANNEL)
            maschine = _f("cadence", "Kadenz", severity="P1", owner="auto")
            m, h = split_findings([mensch, maschine])
            if len(m) != 1 or len(h) != 1:
                errors.append("split_findings trennt Besitzer nicht sauber")
            decision = ar.plan_generic([mensch], None, datetime.datetime.now(datetime.timezone.utc))
            if decision.action != "none":
                errors.append("menschlicher Befund öffnet ein Automations-Ticket (#272-Regression)")
        except Exception as e:
            errors.append(f"Routing-Selftest Exception: {e}")

    # Ausfall-Takt (#676 Teil 2): Die Ausfall-Klasse muss als AKUT markiert
    # sein, sonst rechnet der Router weiter in Tagen und schweigt 72 h –
    # genau der Befund vom 09.10.2026 (19 h 38 min ohne Auslieferung).
    try:
        blockade = deploy_blockade_finding("49. Release-Scorecard", "Beleg")
        if blockade.id != "deploy-blockade" or blockade.akut is not True:
            errors.append("deploy_blockade_finding ist nicht als akut markiert "
                          "– der Meldetakt bliebe an den Kalender gebunden (#676)")
        live = live_site_findings("slug", "404", "blockiert",
                                  "49. Release-Scorecard", "Beleg")
        if [f.id for f in live] != ["live-site", "deploy-blockade"]:
            errors.append("live_site_findings liefert nicht Folge UND Ursache (#676)")
        if not all(f.akut for f in live):
            errors.append("Live-Site-Befunde sind nicht akut – ein 404-Ausfall "
                          "würde im 72-h-Takt gemeldet (#676)")
        if ar is not None and not ar.akuter_takt(live):
            errors.append("der Router erkennt die Ausfall-Klasse nicht (#676)")
        chronisch = _f("cadence", "Kadenz", severity="P1", owner="auto")
        if chronisch.akut or (ar is not None and ar.akuter_takt([chronisch])):
            errors.append("ein chronischer Befund ist akut markiert – das wäre "
                          "Taktfeuer statt Meldetakt (#676)")
        for token in ("OK", "WARN", "FAIL"):
            if token in TRIAGE_SKIP:
                errors.append(f"TRIAGE_SKIP enthält {token!r} – ein Workflow-"
                              f"Schritt läse eine übersprungene Messung als "
                              f"Befund oder als Grün (Vertrag C2)")
        if "ÜBERSPRUNGEN" not in TRIAGE_SKIP:
            errors.append("TRIAGE_SKIP nennt sich nicht ÜBERSPRUNGEN – eine "
                          "nicht ausgeführte Messung muss als solche lesbar sein")
    except Exception as e:
        errors.append(f"Ausfall-Takt-Selftest Exception: {e}")

    # Check 11 – PR-Bestand (14.11.2026): Besitzer, Schließpfad, kein
    # stilles Grün. Gemessen wird mit eingespeisten Messungen, ohne Netz.
    try:
        import pr_bestand_wache as pbw
        liegt = {"kurztext": "2 von 3 offenen seit 3 Tagen oder länger ohne "
                             "Bewegung, ältester Stillstand 4 Tage (#7)",
                 "liegend": [
                     {"nummer": 7, "ruhe_tage": 4, "alter_tage": 6,
                      "entwurf": False, "konflikt": True, "maschinell": False},
                     {"nummer": 9, "ruhe_tage": 3, "alter_tage": 3,
                      "entwurf": True, "konflikt": False, "maschinell": False}]}
        befund, text = check_pr_bestand(lambda: liegt)
        if befund is None or befund.owner != "human" or befund.severity != "P3":
            errors.append("PR-Bestand: liegende Vorschläge ergeben keinen "
                          "Befund mit menschlichem Besitzer (D12)")
        elif befund.akut:
            errors.append("PR-Bestand ist akut markiert – ein chronischer "
                          "Befund im Stundentakt wäre Taktfeuer (#676)")
        elif not befund.next_step or len(befund.evidence) != 2:
            errors.append("PR-Bestand: Befund ohne nächsten Schritt oder Beleg")
        if not text.startswith("HUMAN ("):
            errors.append(f"PR-Bestand: CHECK11 nennt den Besitzer nicht ({text!r})")
        frei = {"kurztext": "1 offen, keiner seit 3 Tagen oder länger ohne "
                            "Bewegung", "liegend": []}
        befund, text = check_pr_bestand(lambda: frei)
        if befund is not None or not text.startswith("OK ("):
            errors.append("PR-Bestand: ohne liegenden Vorschlag bleibt ein "
                          "Befund stehen – kein Schließpfad (D12)")

        def blind():
            raise pbw.NichtMessbar("HTTP 403")
        befund, text = check_pr_bestand(blind)
        if befund is not None or not text.startswith("UNKNOWN"):
            errors.append("PR-Bestand: nicht messbar wird als Befund oder als "
                          "Grün gelesen (Vertrag C2)")
        for token in ("OK", "WARN", "FAIL"):
            if token in text:
                errors.append(f"PR-Bestand: UNKNOWN-Text enthält {token!r}")
    except Exception as e:
        errors.append(f"PR-Bestand-Selftest Exception: {e}")

    if errors:
        print("🛑 BOT-WATCHDOG SELFTEST FEHLGESCHLAGEN:")
        for er in errors:
            print(f"  - {er}")
        return 2
    print("✅ BOT-WATCHDOG SELFTEST bestanden (Slug, Bilanz, Syntax, Pinterest-Kanal, "
          "Reserve, Alarm-Routing).")
    return 0


def main():
    args = sys.argv[1:]
    if "--selftest" in args:
        sys.exit(selftest())

    if "--route" in args:
        sys.exit(route_issues(args))

    env, findings, slug = run_all(triage="--triage" in args)
    write_report(env, findings)
    emit_env(env, findings)
    machine, human = split_findings(findings)

    # Konsolen-Output
    print(f"Watchdog: {len(machine)} maschinell behebbar · {len(human)} menschlich")
    for k, v in env.items():
        print(f"  {k}={v}")
    if machine:
        print("\nMaschinell behebbar (Automations-Ticket):")
        for f in machine:
            print(f.line())
    if human:
        print("\nMenschlicher Besitz (Fach-Kanal, Kadenz):")
        for f in human:
            print(f.line())
    if not machine and not human:
        print("AUSFALL-TAKT GRÜN (nur Ausfall-Klasse gemessen)"
              if env.get("MODUS", "").startswith("AUSFALL-TAKT") else "ALLES OK")

    if "--emit-env" in args:
        sys.exit(0)

    # Exit Code für CI: 0 = ok, 1 = Probleme, aber Workflow soll nicht rot werden wenn nur WARN?
    # Hier: 0 immer, Probleme werden via Env gemeldet (wie bisher)
    sys.exit(0)


if __name__ == "__main__":
    main()
