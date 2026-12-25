#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# ============================================================
#  AUTOMATION-TAKT-WACHE – Der externe Taktgeber bleibt, was er
#  sein soll (#1515, Cron-Lieferung).
#  ------------------------------------------------------------
#  WARUM DIESE WACHE EXISTIERT (25.12.2026)
#  Der Worker `cloudflare/automation-takt/` ist die bevorzugte Lösung
#  für die plattformseitig unzuverlässige Cron-Lieferung (Issue #1515).
#  Seine Sicherheit liegt in seiner Verfassung: feste Workflow-Allowlist,
#  Beobachtungsmodus als Standard, Durable-Object-Cooldown, keine
#  HTTP-Route, `redirect: manual`, keine fremden Ziele. Genau diese
#  Verfassung ist durch einen Merge still driftet – und ein Deploy mit
#  einem einzigen `dispatch` zu früh oder zu spät ist ein Produktionsakt.
#  Umgekehrt darf der Betreiber nicht raten, ob auf `main` überhaupt beide
#  Wachen aktiv und dispatch-fähig sind und ob sein Token das Repo liest.
#
#  DIESE WACHE MACHT BEIDES NACHWEISBAR
#    1. --pruefe     Die Verfassung im Repo wird gegen den Vertrag aus
#                    `cloudflare/automation-takt/README.md` geprüft:
#                    Allowlist, Altersgrenzen, Cooldown, Beobachtungsstandard,
#                    DO-Bindung/Migration, Cron, workers_dev, Ziel-Workflows.
#    2. --preflight  Vor dem Deploy (Operator, autorisiert) prüft die
#                    Voraussetzungen auf `main`: Repo lesbar, beide Wachen
#                    `active`, beide dispatch-fähig, Token muss das Repo
#                    lesen. Read-only. Der Token und die Healthchecks-URL
#                    werden nie ausgegeben, nie geloggt, nie in Dateien
#                    geschrieben.
#
#  SABOTAGE-SCHUTZ
#  `--selftest` baut eine gültige und elf verstümmelte Verfassungen im
#  Speicher und verlangt, dass jede Regel genau dort feuert. Die
#  Preflight-Prüfung wird gegen eine Stub-Funktion `holen` gelenkt:
#  kein Netz, kein Token, kein Transport.
#
#  Aufruf:
#    python3 scripts/automation_takt_wache.py --selftest
#    python3 scripts/automation_takt_wache.py --pruefe
#    python3 scripts/automation_takt_wache.py --preflight
#    python3 scripts/automation_takt_wache.py --pruefe --json
#
#  Exit: 0 = grün · 1 = Befund · 2 = nicht prüfbar (Werkzeugfehler,
#        fehlendes Token, Netzstörung). Ein nicht prüfbarer Zustand ist
#        kein grüner Zustand.
#  Runbook: cloudflare/automation-takt/README.md (Freigabe und
#  Inbetriebnahme), Abnahmeprotokoll:
#  cloudflare/automation-takt/FREIGABE-PROTOKOLL.md
# ============================================================
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import tempfile
import urllib.error
import urllib.request
from dataclasses import asdict, dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VERZEICHNIS = "cloudflare/automation-takt"
WRANGLER = VERZEICHNIS + "/wrangler.toml"
ARBEIT = VERZEICHNIS + "/worker.mjs"
RUNBOOK = VERZEICHNIS + "/README.md"
PROTOKOLL = VERZEICHNIS + "/FREIGABE-PROTOKOLL.md"

REPO = "frank-hartung/franksfinanzcheck-blog"
API = "https://api.github.com/repos/" + REPO

# Vertrag: die Allowlist ist genau diese beiden Wachen. Alles andere ist
# entweder ein stiller Verlust oder eine Ausweitung des Blutradius.
ZIELE = (
    {"datei": "slot-wache.yml", "stale_min": 60, "inputs": {}},
    {"datei": "bot-watchdog.yml", "stale_min": 120, "inputs": {"takt": "triage"}},
)
COOLDOWN_MIN = 40
CRON = "*/20 * * * *"
HEARTBEAT_HOST = "hc-ping.com"
HEALTHCHECKS_RE = re.compile(
    r"^https://hc-ping\.com/[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$",
    re.IGNORECASE,
)

# Nur diese GitHub-Pfade; kein Aufrufer-Input, keine Weitergabe.
API_PFADE = {
    "repo": API,
    "slot-wache.yml": API + "/actions/workflows/slot-wache.yml",
    "bot-watchdog.yml": API + "/actions/workflows/bot-watchdog.yml",
}


class WerkzeugFehler(Exception):
    """Die Wache kann nicht urteilen (Exit 2) – nicht die Verfassung ist rot."""


@dataclass(frozen=True)
class Fund:
    code: str
    text: str
    quelle: str = ""

    def als_dict(self) -> dict:
        return asdict(self)


# =====================================================================
#  Einlesen ohne Seiteneffekte
# =====================================================================
def _lies(pfad: Path) -> str | None:
    try:
        return pfad.read_text(encoding="utf-8")
    except OSError:
        return None


def _ohne_kommentar(zeile: str) -> str:
    return zeile.split("#", 1)[0].strip()


def _toml_wert(text: str, schluessel: str) -> str | None:
    """Wert einer `schluessel = wert`-Zeile, zeilenweise, Kommentare entfernt."""
    for zeile in text.splitlines():
        z = _ohne_kommentar(zeile)
        if z.startswith(schluessel + "=") or z.startswith(schluessel + " ="):
            return z.split("=", 1)[1].strip()
    return None


def _zahl_ausdruck_auswerten(ausdruck: str) -> int | None:
    """`40 * 60_000` → 2400000. Nur Ziffern, Unterstriche, Multiplikation."""
    teile = [t.strip() for t in ausdruck.split("*")]
    if not teile:
        return None
    produkt = 1
    for teil in teile:
        if not re.fullmatch(r"[0-9_]+", teil):
            return None
        produkt *= int(teil.replace("_", ""))
    return produkt


def _ziel_zellen_lesen(text: str) -> list[dict]:
    """Die `{ file: …, staleMs: …, inputs: … }`-Zellen aus dem TARGETS-Block.

    Zeilenweise und ohne rückverfolgende Regexe: Die Datei ist kleinteilig
    formatiert, und ein Regex über den ganzen Block würde die Absicht
    verbergen.
    """
    zellen: list[dict] = []
    for zeile in text.splitlines():
        z = _ohne_kommentar(zeile)
        if "file:" not in z:
            continue
        datei = re.search(r"file:\s*'([^']+)'", z)
        stale = re.search(r"staleMs:\s*([0-9_]+(?:\s*\*\s*[0-9_]+)*)", z)
        inputs = re.search(r"inputs:\s*\{(.*?)\}", z)
        if not datei or not stale or inputs is None:
            raise WerkzeugFehler("TARGETS-Zelle unlesbar – Allowlist nicht lesbar")
        roh = inputs.group(1).strip()
        argumente: dict[str, str] = {}
        if roh:
            for paar in roh.split(","):
                if ":" not in paar:
                    raise WerkzeugFehler("inputs-Paar unlesbar")
                schluessel, wert = paar.split(":", 1)
                argumente[schluessel.strip()] = wert.strip().strip("'\"")
        zellen.append({
            "datei": datei.group(1),
            "stale_min": (_zahl_ausdruck_auswerten(stale.group(1)) or 0) // 60_000,
            "inputs": argumente,
        })
    return zellen


def _standard_export_ohne_http(text: str) -> bool:
    """Die `export default`-Fassung darf nur `scheduled` tragen, keinen HTTP-`fetch`."""
    index = text.find("export default {")
    if index < 0:
        return False
    fassung = text[index:]
    return "async scheduled(" in fassung and "async fetch(" not in fassung


def _workflow_dispatch_faehig(text: str) -> bool:
    return re.search(r"^\s*workflow_dispatch:", text, re.MULTILINE) is not None


def _triage_option(text: str) -> bool:
    return re.search(r"^\s*-\s*triage\s*(?:#.*)?$", text, re.MULTILINE) is not None


# =====================================================================
#  1) Statische Verfassung (offline, CI)
# =====================================================================
def pruefe_verfassung(root: Path = ROOT) -> tuple[list[Fund], dict]:
    """Befunde und eingelesene Fakten. Liest nur, schreibt nie."""
    funde: list[Fund] = []
    fakten: dict = {"verzeichnis": VERZEICHNIS, "ziele": [], "cooldown_min": None,
                    "cron": None, "dispatch_standard": None, "workers_dev": None}

    wrangler_pfad = root / WRANGLER
    wrangler = _lies(wrangler_pfad)
    if wrangler is None:
        return [Fund("W0", f"{WRANGLER} fehlt", WRANGLER)], fakten
    ohne = "\n".join(_ohne_kommentar(z) for z in wrangler.splitlines())

    name = _toml_wert(wrangler, "name")
    if name != '"blog-automation-takt"':
        funde.append(Fund("W1", f"name ist {name!r}, verlangt wird \"blog-automation-takt\"", WRANGLER))
    main = _toml_wert(wrangler, "main")
    if main != '"worker.mjs"':
        funde.append(Fund("W2", f"main ist {main!r}, verlangt wird \"worker.mjs\"", WRANGLER))
    fakten["workers_dev"] = _toml_wert(wrangler, "workers_dev")
    if fakten["workers_dev"] != "false":
        funde.append(Fund("W3", "workers_dev = false fehlt – der Takt wäre unter *.workers.dev erreichbar", WRANGLER))
    if _toml_wert(wrangler, "preview_urls") != "false":
        funde.append(Fund("W4", "preview_urls = false fehlt – der Takt wäre unter einer Vorschau-URL erreichbar", WRANGLER))
    if re.search(r"^\s*workers_dev\s*=\s*true", wrangler, re.MULTILINE):
        funde.append(Fund("W5", "workers_dev = true gefunden", WRANGLER))
    if re.search(r"^\s*\[routes\]", wrangler, re.MULTILINE):
        funde.append(Fund("W6", "[routes] gefunden – der Takt ist ein Cron-Taktgeber, keine HTTP-Route", WRANGLER))
    if _toml_wert(wrangler, "compatibility_date") is None:
        funde.append(Fund("W7", "compatibility_date fehlt", WRANGLER))

    fakten["dispatch_standard"] = _toml_wert(wrangler, "DISPATCH_ENABLED")
    if fakten["dispatch_standard"] != '"false"':
        funde.append(Fund("W8", f"DISPATCH_ENABLED-Standard ist {fakten['dispatch_standard']!r}, verlangt wird \"false\"", WRANGLER))

    fakten["cron"] = _toml_wert(wrangler, "crons")
    if fakten["cron"] != f'["{CRON}"]':
        funde.append(Fund("W9", f"Cron-Trigger ist {fakten['cron']!r}, verlangt wird [\"{CRON}\"]", WRANGLER))

    if 'name = "TAKT"' not in ohne or 'class_name = "Takt"' not in ohne:
        funde.append(Fund("W10", "Durable-Object-Bindung TAKT→Takt fehlt oder ist abgewandelt", WRANGLER))
    if 'new_sqlite_classes = ["Takt"]' not in ohne:
        funde.append(Fund("W11", "SQLite-Migration für die Takt-Klasse fehlt", WRANGLER))
    if _toml_wert(wrangler, "tag") != '"v1"':
        funde.append(Fund("W12", "Migrations-Tag ist nicht \"v1\"", WRANGLER))

    # --- Worker-Code -------------------------------------------------
    arbeit_pfad = root / ARBEIT
    arbeit = _lies(arbeit_pfad)
    if arbeit is None:
        funde.append(Fund("C0", f"{ARBEIT} fehlt", ARBEIT))
    else:
        if "const API = 'https://api.github.com/repos/" + REPO + "';" not in arbeit:
            funde.append(Fund("C1", "API-Konstante weicht vom vereinbarten Repository-Pfad ab", ARBEIT))
        try:
            ziele = _ziel_zellen_lesen(arbeit)
        except WerkzeugFehler as fehler:
            funde.append(Fund("C2", f"TARGETS nicht lesbar: {fehler}", ARBEIT))
            ziele = []
        fakten["ziele"] = ziele
        if ziele != [dict(z) for z in ZIELE]:
            funde.append(Fund("C2", "Allowlist weicht vom Vertrag ab – exakt slot-wache.yml (60 Min) "
                                      "und bot-watchdog.yml (120 Min, triage) sind erlaubt", ARBEIT))
        cooldown = re.search(r"COOLDOWN_MS\s*=\s*([0-9_]+(?:\s*\*\s*[0-9_]+)*)", arbeit)
        minuten = (_zahl_ausdruck_auswerten(cooldown.group(1)) or 0) // 60_000 if cooldown else 0
        fakten["cooldown_min"] = minuten
        if minuten != COOLDOWN_MIN:
            funde.append(Fund("C3", f"Cooldown ist {minuten} Minuten, verlangt werden {COOLDOWN_MIN}", ARBEIT))
        if arbeit.count("redirect: 'manual'") < 2:
            funde.append(Fund("C4", "redirect: 'manual' fehlt – GitHub-Token oder Healthchecks-URL könnten durch eine Weiterleitung weitergegeben werden", ARBEIT))
        if "hc-ping" not in arbeit:
            funde.append(Fund("C5", f"Heartbeat-Host {HEARTBEAT_HOST} fehlt", ARBEIT))
        if arbeit.count("dispatchEnabled = false") < 2:
            funde.append(Fund("C6", "tick()/monitoredTick() haben keinen Beobachtungsstandard (dispatchEnabled = false)", ARBEIT))
        if r"\x21-\x7e" not in arbeit:
            funde.append(Fund("C7", "Token-Formatprüfung fehlt", ARBEIT))
        if not _standard_export_ohne_http(arbeit):
            funde.append(Fund("C8", "export default trägt einen HTTP-fetch – der Takt darf keine HTTP-Route haben", ARBEIT))

    # --- Ziel-Workflows ---------------------------------------------
    for ziel in ZIELE:
        pfad = root / ".github" / "workflows" / ziel["datei"]
        text = _lies(pfad)
        if text is None:
            funde.append(Fund("Z1", f"Ziel-Workflow .github/workflows/{ziel['datei']} fehlt", ".github/workflows/" + ziel["datei"]))
            continue
        if not _workflow_dispatch_faehig(text):
            funde.append(Fund("Z2", f".github/workflows/{ziel['datei']} ist nicht per workflow_dispatch auslösbar", str(pfad)))
        if ziel["datei"] == "bot-watchdog.yml" and not _triage_option(text):
            funde.append(Fund("Z3", "bot-watchdog.yml kennt die triage-Option nicht – der Takt sendet inputs.takt = 'triage'", str(pfad)))

    # --- Runbook -----------------------------------------------------
    runbook = _lies(root / RUNBOOK)
    if runbook is None:
        funde.append(Fund("R1", f"{RUNBOOK} fehlt", RUNBOOK))
    else:
        for ziel in ZIELE:
            if ziel["datei"] not in runbook:
                funde.append(Fund("R2", f"Runbook nennt {ziel['datei']} nicht – Verfassung und Dokumentation driften", RUNBOOK))
        if "DISPATCH_ENABLED" not in runbook or "HEALTHCHECKS_URL" not in runbook:
            funde.append(Fund("R3", "Runbook nennt DISPATCH_ENABLED/HEALTHCHECKS_URL nicht", RUNBOOK))
    if _lies(root / PROTOKOLL) is None:
        funde.append(Fund("R4", f"{PROTOKOLL} fehlt – die Abnahme hat keine dauerhafte Belegvorlage", PROTOKOLL))

    return funde, fakten


# =====================================================================
#  2) Live-Preflight (Operator, nur lesend)
# =====================================================================
class _KeineWeiterleitung(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise OSError(f"Unerwartete Weiterleitung HTTP {code}")


def _hole_json(url: str, token: str, holen=None, timeout: float = 10.0) -> dict:
    """Nur lesend, keine Weiterleitung, keine Token-Ausgabe."""
    if holen is not None:
        return holen(url, token)
    anfrage = urllib.request.Request(url, headers={
        "Accept": "application/vnd.github+json",
        "Authorization": "Bearer " + token,
        "User-Agent": "blog-automation-takt-wache",
        "X-GitHub-Api-Version": "2022-11-28",
    })
    opener = urllib.request.build_opener(_KeineWeiterleitung())
    try:
        with opener.open(anfrage, timeout=timeout) as antwort:
            status = getattr(antwort, "status", 200)
            roh = antwort.read(65_537)
    except urllib.error.HTTPError as fehler:
        status = fehler.code
        fehler.close()
        raise OSError(f"HTTP {status}") from None
    if status != 200:
        raise OSError(f"HTTP {status}")
    try:
        return json.loads(roh.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as fehler:
        raise OSError(f"Antwort unlesbar ({type(fehler).__name__})") from None


def _token_aus_umgebung(umgebung: dict | None = None) -> str:
    """Token nur aus der Umgebung, nie aus einem Argument, nie aus einer Datei."""
    umgebung = os.environ if umgebung is None else umgebung
    for schluessel in ("GITHUB_TOKEN", "AUTOMATION_TAKT_GITHUB_TOKEN"):
        wert = (umgebung.get(schluessel) or "").strip()
        if wert:
            return wert
    return ""


def preflight(umgebung: dict | None = None, root: Path = ROOT, holen=None) -> tuple[list[Fund], dict]:
    """Nur lesen. Fehlendes Token = Exit 2 (nicht prüfbar), nicht grün."""
    umgebung = os.environ if umgebung is None else umgebung
    token = _token_aus_umgebung(umgebung)
    if not token:
        raise WerkzeugFehler("GITHUB_TOKEN fehlt – Preflight ist nicht prüfbar (Exit 2)")
    if not re.fullmatch(r"[\x21-\x7e]+", token):
        raise WerkzeugFehler("GITHUB_TOKEN hat ein ungültiges Format – Preflight ist nicht prüfbar (Exit 2)")

    funde: list[Fund] = []
    fakten: dict = {"repo": REPO, "token": "<niemals ausgeben>"}

    try:
        repo = _hole_json(API_PFADE["repo"], token, holen=holen)
    except OSError as fehler:
        raise WerkzeugFehler(f"Repository nicht prüfbar: {fehler}") from None
    fakten["default_branch"] = repo.get("default_branch")
    if repo.get("default_branch") != "main":
        funde.append(Fund("P1", f"Default-Branch ist {repo.get('default_branch')!r}, verlangt wird main"))
    if repo.get("archived") is True:
        funde.append(Fund("P2", "Repository ist archiviert"))
    if repo.get("disabled") is True:
        funde.append(Fund("P3", "Repository ist deaktiviert"))

    for ziel in ZIELE:
        try:
            daten = _hole_json(API_PFADE[ziel["datei"]], token, holen=holen)
        except OSError as fehler:
            raise WerkzeugFehler(f"Workflow {ziel['datei']} nicht prüfbar: {fehler}") from None
        fakten[ziel["datei"]] = {"state": daten.get("state"), "path": daten.get("path")}
        if daten.get("state") != "active":
            funde.append(Fund("P4", f"{ziel['datei']} ist {daten.get('state')!r}, verlangt wird active"))
        if daten.get("path") != f".github/workflows/{ziel['datei']}":
            funde.append(Fund("P5", f"{ziel['datei']} hat einen unerwarteten Pfad: {daten.get('path')!r}"))

    url = (umgebung.get("HEALTHCHECKS_URL") or "").strip()
    if not url:
        fakten["healthchecks"] = "offen"
    elif HEALTHCHECKS_RE.fullmatch(url):
        fakten["healthchecks"] = "gueltig"
    else:
        fakten["healthchecks"] = "ungueltig"
        funde.append(Fund("P6", "HEALTHCHECKS_URL hat kein gültiges https://hc-ping.com/<UUID>-Format – der Herzschlag wäre verschluckt"))

    dispatch = _toml_wert(_lies(root / WRANGLER) or "", "DISPATCH_ENABLED")
    fakten["dispatch_standard"] = dispatch
    fakten["phase"] = "schreibphase" if dispatch == '"true"' else "beobachtung"
    return funde, fakten


# =====================================================================
#  3) Selbsttest (offline, Sabotage)
# =====================================================================
def _kopiere_kontur(quelle: Path, ziel: Path) -> None:
    """Legt die vier Vertragsdateien in einen Temporärbaum – mehr nicht."""
    ziel.mkdir(parents=True, exist_ok=True)
    for pfad in (WRANGLER, ARBEIT, RUNBOOK, PROTOKOLL):
        text = _lies(quelle / pfad)
        if text is not None:
            (ziel / pfad).parent.mkdir(parents=True, exist_ok=True)
            (ziel / pfad).write_text(text, encoding="utf-8")
    ziele = ziel / ".github" / "workflows"
    ziele.mkdir(parents=True, exist_ok=True)
    for name in ("slot-wache.yml", "bot-watchdog.yml"):
        text = _lies(quelle / ".github" / "workflows" / name)
        if text is not None:
            (ziele / name).write_text(text, encoding="utf-8")


def _selftest() -> int:
    fehler: list[str] = []
    with tempfile.TemporaryDirectory() as tmp:
        basis = Path(tmp) / "basis"
        _kopiere_kontur(ROOT, basis)
        funde, _ = pruefe_verfassung(basis)
        if funde:
            fehler.append(f"gültige Kontur nicht grün: {[f.code for f in funde]}")

        def variiere(name: str, alt: str, neu: str, code: str, datei: str = WRANGLER) -> None:
            t = Path(tmp) / name
            _kopiere_kontur(basis, t)
            pfad = t / datei
            text = pfad.read_text(encoding="utf-8")
            if alt not in text:
                fehler.append(f"{name}: Sabotage-Text {alt!r} nicht gefunden")
                return
            pfad.write_text(text.replace(alt, neu), encoding="utf-8")
            funde, _ = pruefe_verfassung(t)
            if not any(f.code == code for f in funde):
                fehler.append(f"{name}: Regel {code} hat nicht gefeuert")

        variiere("dispatch", 'DISPATCH_ENABLED = "false"', 'DISPATCH_ENABLED = "true"', "W8")
        variiere("workersdev", "workers_dev = false", "workers_dev = true", "W3")
        variiere("cron", 'crons = ["*/20 * * * *"]', 'crons = ["*/5 * * * *"]', "W9")
        variiere("do-binding", "name = \"TAKT\"", "name = \"TAKT2\"", "W10")
        variiere("allowlist", "file: 'slot-wache.yml'", "file: 'faktenfrische.yml'", "C2", ARBEIT)
        variiere("altersgrenze", "staleMs: 60 * 60_000", "staleMs: 5 * 60_000", "C2", ARBEIT)
        variiere("cooldown", "COOLDOWN_MS = 40 * 60_000", "COOLDOWN_MS = 5 * 60_000", "C3", ARBEIT)
        variiere("redirect", "redirect: 'manual'", "redirect: 'follow'", "C4", ARBEIT)
        variiere("beobachtung", "dispatchEnabled = false", "dispatchEnabled = true", "C6", ARBEIT)
        variiere("http", "export default {", "export default {\n  async fetch() { return new Response(null); },", "C8", ARBEIT)
        variiere("api", "const API = 'https://api.github.com/repos/" + REPO + "';",
                 "const API = 'https://api.github.com/repos/jemand/anderer';", "C1", ARBEIT)
        variiere("dispatchfaehig", "  workflow_dispatch: {}", "  workflow_dispatch_alt: {}", "Z2",
                 ".github/workflows/slot-wache.yml")
        variiere("triage", "          - triage", "          - triage2", "Z3",
                 ".github/workflows/bot-watchdog.yml")

        # Gegenprobe: Die unveränderte Kontur bleibt grün (oberhalb schon
        # bewiesen, hier gegen Ende der Sabotage noch einmal).
        funde, _ = pruefe_verfassung(basis)
        if funde:
            fehler.append(f"Kontur nach Sabotage nicht wieder grün: {[f.code for f in funde]}")

        # Preflight: gestubbt, kein Netz, kein Token in der Ausgabe.
        antworten = {
            API_PFADE["repo"]: {"default_branch": "main"},
            API_PFADE["slot-wache.yml"]: {"state": "active", "path": ".github/workflows/slot-wache.yml"},
            API_PFADE["bot-watchdog.yml"]: {"state": "active", "path": ".github/workflows/bot-watchdog.yml"},
        }

        def holen(url, token):
            if url not in antworten:
                raise OSError("HTTP 404")
            return antworten[url]

        funde, fakten = preflight({"GITHUB_TOKEN": "test-secret", "HEALTHCHECKS_URL":
                                   "https://hc-ping.com/00000000-0000-4000-8000-000000000001"},
                                  root=basis, holen=holen)
        if funde or fakten.get("phase") != "beobachtung":
            fehler.append("Preflight mit aktiven Wachen nicht grün")
        antworten[API_PFADE["bot-watchdog.yml"]] = {"state": "disabled_manually", "path": ".github/workflows/bot-watchdog.yml"}
        funde, _ = preflight({"GITHUB_TOKEN": "test-secret"}, root=basis, holen=holen)
        if not any(f.code == "P4" for f in funde):
            fehler.append("Preflight erkannte deaktivierten Workflow nicht")
        try:
            preflight({}, root=basis, holen=holen)
            fehler.append("Preflight ohne Token war nicht Exit-2-fähig")
        except WerkzeugFehler:
            pass
        funde, fakten = preflight({"GITHUB_TOKEN": "test-secret", "HEALTHCHECKS_URL": "http://hc-ping.com/x"},
                                  root=basis, holen=holen)
        if not any(f.code == "P6" for f in funde):
            fehler.append("Preflight erkannte ungültige Healthchecks-URL nicht")
        if "test-secret" in json.dumps(fakten):
            fehler.append("Preflight hat den Token ausgegeben")

    if fehler:
        print("❌ AUTOMATION-TAKT-SELBSTTEST fehlgeschlagen:")
        for f in fehler:
            print(f"   - {f}")
        return 1
    print("✅ AUTOMATION-TAKT-SELBSTTEST bestanden (14 Sabotageproben, Gegenprobe, Preflight gestubbt, Token gegen Ausgabe).")
    return 0


# =====================================================================
#  4) Ausführung
# =====================================================================
def _json_ausgabe(modus: str, funde: list[Fund], fakten: dict) -> None:
    print(json.dumps({"modus": modus, "befunde": [f.als_dict() for f in funde], "fakten": fakten},
                     ensure_ascii=False, sort_keys=True))


def _klartext(modus: str, funde: list[Fund], fakten: dict) -> None:
    if funde:
        print(f"❌ {modus}: {len(funde)} Befund/Befunde")
        for f in funde:
            quelle = f" [{f.quelle}]" if f.quelle else ""
            print(f"   - {f.code}: {f.text}{quelle}")
    else:
        if modus == "preflight":
            print("✅ preflight: Voraussetzungen auf main entsprechen dem Vertrag (#1515).")
        else:
            print("✅ pruefe: Verfassung im Repo entspricht dem Vertrag (#1515).")
    if modus == "preflight":
        print("   Hinweis: Der Preflight prüft nur lesend. Die tatsächliche "
              "Schreibfreigabe wird allein durch den dokumentierten Test-Dispatch belegt.")


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Verfassung und Freigabe-Voraussetzungen des externen Taktgebers prüfen.")
    parser.add_argument("--selftest", action="store_true")
    parser.add_argument("--pruefe", action="store_true")
    parser.add_argument("--preflight", action="store_true")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    if args.selftest:
        return _selftest()

    try:
        if args.preflight:
            funde, fakten = preflight()
            modus = "preflight"
        elif args.pruefe:
            funde, fakten = pruefe_verfassung()
            modus = "pruefe"
        else:
            funde, fakten = pruefe_verfassung()
            modus = "pruefe"
    except WerkzeugFehler as fehler:
        if args.json:
            print(json.dumps({"modus": "fehler", "fehler": str(fehler)}, ensure_ascii=False))
        else:
            print(f"⚠️  Nicht prüfbar: {fehler}")
        return 2

    if args.json:
        _json_ausgabe(modus, funde, fakten)
    else:
        _klartext(modus, funde, fakten)
    return 1 if funde else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
