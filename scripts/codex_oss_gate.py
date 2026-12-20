#!/usr/bin/env python3
"""Codex-OSS-Gate: Gesundheitsprüfung der kostenlosen Codex-Lokalnutzung.

Teil der Codex-OSS-Einrichtung (siehe docs/ANLEITUNG-CODEX-OSS.md). Das Gate
beantwortet eine Frage: „Kann auf diesem Rechner Codex kostenlos und ohne
OpenAI-Konto lokal am Blog arbeiten?“

Prüfschritte
------------
1. codex-Binary vorhanden und ausführbar (`npm install -g @openai/codex`)?
2. Ein lokaler Modell-Server antwortet: Ollama (Port 11434) oder
   LM Studio (Port 1234)?
3. Bei diesem Server ist mindestens ein Modell geladen/gelistet?
4. Jedes Modell serviert ein Kontextfenster ≥ 65536 Token? (Zu klein = der
   klassische Codex-Fehler „request exceeds the available context size";
   Standard ist Ollamas VRAM-basierter Wert 4096.)
5. Optional (Hinweis, kein Abbruch): `oss_provider` in ~/.codex/config.toml
   gesetzt? AGENTS.md im Repo-Root vorhanden?

Exit-Codes: 0 = einsatzbereit, 1 = Mindestanforderung nicht erfüllt
(kein Server/kein Modell), 2 = schwerer Fehler (kein codex-Binary).

Aufruf
------
  python3 scripts/codex_oss_gate.py               # menschenlesbar
  python3 scripts/codex_oss_gate.py --json        # maschinenlesbar
  python3 scripts/codex_oss_gate.py --provider ollama
  python3 scripts/codex_oss_gate.py --selftest    # offline, ohne Probe-Server
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

OLLAMA_BASE = "http://127.0.0.1:11434"
LMSTUDIO_BASE = "http://127.0.0.1:1234"
PROBE_TIMEOUT_S = 3


# ------------------------------------------------------------------
# Reine Helfer (auch offline testbar)
# ------------------------------------------------------------------

def parse_version(text: str) -> str:
    """Erste semver-artige Version aus einem Freitext ziehen."""
    m = re.search(r"(\d+\.\d+\.\d+)", text or "")
    return m.group(1) if m else "unbekannt"


def oss_provider_aus_config(toml_text: str) -> str | None:
    """`oss_provider`-Wert aus config.toml lesen (einfache Textsuche).

    Die Config ist kleine TOML ohne Nesting für diesen Schlüssel – eine
    Regex reicht und hält das Gate ohne TOML-Parser-Abhängigkeit.
    """
    m = re.search(r'^\s*oss_provider\s*=\s*["\']?([A-Za-z0-9_-]+)',
                  toml_text or "", re.MULTILINE)
    return m.group(1) if m else None


def provider_auswertung(proben: dict) -> tuple[str | None, list[str]]:
    """Aus den Probe-Ergebnissen den besten einsatzbereiten Provider wählen.

    Erwartet pro Provider-Eintrag mindestens: {"erreichbar": bool,
    "modelle": [...]}. Rückgabe: (provider_name | None, hinweise).
    """
    hinweise: list[str] = []
    for name in ("ollama", "lmstudio"):
        eintrag = proben.get(name) or {}
        if not eintrag.get("erreichbar"):
            continue
        if not eintrag.get("modelle"):
            hinweise.append(
                f"{name} läuft, hat aber kein Modell – "
                "z. B. `ollama pull gpt-oss:20b` ausführen")
            continue
        return name, hinweise
    return None, hinweise


# ------------------------------------------------------------------
# Sonden gegen die lokalen Server
# ------------------------------------------------------------------

MIN_KONTEXT = 65536     # Codex-Empfehlung: ≥64k Token (ANLEITUNG-CODEX-OSS)
MIN_KONTEXT_MIN = 8192  # darunter für Codex praktisch unbenutzbar


def _http_json(url: str, data: dict | None = None) -> dict | None:
    try:
        if data is None:
            req = urllib.request.Request(url)
        else:
            req = urllib.request.Request(
                url, data=json.dumps(data).encode("utf-8"),
                headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=PROBE_TIMEOUT_S) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception:
        return None


def kontext_aus_show(daten: dict | None) -> int | None:
    """Kontextfenster aus `ollama show`-JSON lesen (best effort).

    Quellen in absteigender Verlässlichkeit: model_info-Felder mit Suffix
    `.context_length`, danach `num_ctx` im Modelfile-Parameter-Text.
    """
    if not isinstance(daten, dict):
        return None
    werte = [int(v) for k, v in (daten.get("model_info") or {}).items()
             if k.endswith(".context_length") and isinstance(v, (int, float))]
    if werte:
        return max(werte)
    m = re.search(r"num_ctx\s*[=:]?\s*(\d+)", daten.get("parameters") or "")
    return int(m.group(1)) if m else None


def kontext_befunde(proben: dict) -> tuple[list[str], list[str]]:
    """(fehler, hinweise) für die Kontextfenster aller gelisteten Modelle.

    Nur BESTÄTIGT zu kleine Fenster werden zum Fehler (das Gate soll nie
    falsch blockieren); unbekannte Fenster bleiben ein Hinweis.
    """
    fehler: list[str] = []
    hinweise: list[str] = []
    for pname, pe in proben.items():
        if not isinstance(pe, dict) or not pe.get("erreichbar"):
            continue
        for modell, ctx in (pe.get("kontext") or {}).items():
            if ctx is None:
                hinweise.append(
                    f"{pname}/{modell}: Kontextfenster unbekannt – bei "
                    "„exceeds the available context size“ zuerst OLLAMA_CONTEXT_LENGTH prüfen")
            elif ctx < MIN_KONTEXT_MIN:
                fehler.append(
                    f"{pname}/{modell}: Kontextfenster {ctx} Token < {MIN_KONTEXT_MIN} – "
                    "Codex scheitert („request exceeds the available context size“). "
                    f"Behebung: OLLAMA_CONTEXT_LENGTH={MIN_KONTEXT} setzen und Ollama "
                    "komplett neu starten (siehe docs/ANLEITUNG-CODEX-OSS.md)")
            elif ctx < MIN_KONTEXT:
                hinweise.append(
                    f"{pname}/{modell}: Kontextfenster {ctx} Token < {MIN_KONTEXT} – "
                    "kleine Aufträge laufen, große scheitern. Bei RAM-Knappheit "
                    f"akzeptabler Notnagel; besser OLLAMA_KV_CACHE_TYPE=q8_0 + "
                    f"OLLAMA_FLASH_ATTENTION=1 und OLLAMA_CONTEXT_LENGTH={MIN_KONTEXT}")
    return fehler, hinweise


def probe_ollama() -> dict:
    daten = {"erreichbar": False, "version": None, "modelle": [], "kontext": {}}
    version = _http_json(f"{OLLAMA_BASE}/api/version")
    if version is None:
        return daten
    daten["erreichbar"] = True
    daten["version"] = version.get("version")
    tags = _http_json(f"{OLLAMA_BASE}/api/tags") or {}
    daten["modelle"] = [
        m.get("name", "?") for m in tags.get("models", []) if isinstance(m, dict)]
    for name in daten["modelle"]:
        show = _http_json(f"{OLLAMA_BASE}/api/show", {"model": name, "name": name})
        daten["kontext"][name] = kontext_aus_show(show)
    return daten


def probe_lmstudio() -> dict:
    daten = {"erreichbar": False, "version": None, "modelle": []}
    modelle = _http_json(f"{LMSTUDIO_BASE}/v1/models")
    if modelle is None:
        return daten
    daten["erreichbar"] = True
    daten["modelle"] = [
        m.get("id", "?") for m in modelle.get("data", []) if isinstance(m, dict)]
    return daten


def finde_codex() -> str | None:
    return shutil.which("codex")


def hole_codex_version(binpfad: str) -> str:
    try:
        proc = subprocess.run([binpfad, "--version"], capture_output=True,
                              text=True, timeout=30)
        return parse_version((proc.stdout or "") + (proc.stderr or ""))
    except Exception:
        return "unbekannt"


def lies_config() -> tuple[Path | None, str | None]:
    """Pfad und oss_provider-Wert der Nutzerkonfiguration (CODEX_HOME-fähig)."""
    home = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex"))
    config = home / "config.toml"
    if not config.exists():
        return config, None
    try:
        return config, oss_provider_aus_config(config.read_text(encoding="utf-8"))
    except OSError:
        return config, None


# ------------------------------------------------------------------
# Selbsttest (offline, ohne Netz und ohne Server)
# ------------------------------------------------------------------

def selftest() -> int:
    probleme: list[str] = []

    if parse_version("codex-cli 0.179.0") != "0.179.0":
        probleme.append("parse_version findet die Version nicht")
    if parse_version("gar keine Version") != "unbekannt":
        probleme.append("parse_version ohne Treffer muss 'unbekannt' liefern")

    cfg = 'model = "gpt-oss:20b"\noss_provider = "ollama"\n'
    if oss_provider_aus_config(cfg) != "ollama":
        probleme.append("oss_provider_aus_config liest den Wert nicht")
    if oss_provider_aus_config("model = 'x'\n") is not None:
        probleme.append("oss_provider_aus_config darf nichts erfinden")

    bereit, _ = provider_auswertung({
        "ollama": {"erreichbar": True, "modelle": ["gpt-oss:20b"]}})
    if bereit != "ollama":
        probleme.append("provider_auswertung: ollama mit Modell muss gewinnen")

    leer, hinweise = provider_auswertung({
        "ollama": {"erreichbar": True, "modelle": []}})
    if leer is not None or not hinweise:
        probleme.append("provider_auswertung: ohne Modell darf nichts 'bereit' sein")

    tot, _ = provider_auswertung({"ollama": {"erreichbar": False}})
    if tot is not None:
        probleme.append("provider_auswertung: unerreichbarer Server ist nicht bereit")

    if kontext_aus_show({"model_info": {"qwen3.context_length": 4096}}) != 4096:
        probleme.append("kontext_aus_show liest model_info nicht")
    if kontext_aus_show({"parameters": "num_ctx 65536"}) != 65536:
        probleme.append("kontext_aus_show liest num_ctx-Fallback nicht")
    if kontext_aus_show({}) is not None:
        probleme.append("kontext_aus_show darf ohne Daten nichts erfinden")

    f, h = kontext_befunde({"ollama": {"erreichbar": True, "kontext": {
        "klein": 4096, "mittel": 32768, "gut": 65536, "unbekannt": None}}})
    if not any("klein" in x for x in f) or any("gut" in x for x in f) \
            or any("mittel" in x for x in f):
        probleme.append("kontext_befunde: Fehler nur unter 8192, nie ab 32768")
    if not any("unbekannt" in x for x in h) or not any("mittel" in x for x in h):
        probleme.append("kontext_befunde: unbekanntes/mittleres Fenster muss Hinweis sein")

    if probleme:
        for p in probleme:
            print(f"SELBSTTEST FEHLER: {p}")
        return 1
    print("SELBSTTEST OK – alle Prüfungen bestanden")
    return 0


# ------------------------------------------------------------------
# Hauptlauf
# ------------------------------------------------------------------

def main() -> int:
    ap = argparse.ArgumentParser(description="Codex-OSS-Gesundheitsgate")
    ap.add_argument("--json", action="store_true", help="JSON-Ausgabe")
    ap.add_argument("--provider", choices=("auto", "ollama", "lmstudio"),
                    default="auto", help="nur diesen Provider prüfen")
    ap.add_argument("--selftest", action="store_true",
                    help="offline Selbsttest der Prüflogik")
    args = ap.parse_args()

    if args.selftest:
        return selftest()

    bericht: dict = {"einsatzbereit": False, "fehler": [], "hinweise": []}

    binpfad = finde_codex()
    if not binpfad:
        bericht["fehler"].append(
            "codex-Binary nicht gefunden – Installation: "
            "`npm install -g @openai/codex` (siehe docs/ANLEITUNG-CODEX-OSS.md)")
        _ausgabe(bericht, args.json)
        return 2
    bericht["codex"] = {"binary": binpfad, "version": hole_codex_version(binpfad)}

    proben: dict = {}
    if args.provider in ("auto", "ollama"):
        proben["ollama"] = probe_ollama()
    if args.provider in ("auto", "lmstudio"):
        proben["lmstudio"] = probe_lmstudio()
    bericht["provider"] = proben

    provider, hinweise = provider_auswertung(proben)
    bericht["hinweise"].extend(hinweise)
    if provider is None and not hinweise:
        bericht["fehler"].append(
            "kein lokaler Modell-Server erreichbar – Ollama (`ollama serve`) "
            "oder LM Studio starten (Ports 11434 bzw. 1234)")
    bericht["nutzbarer_provider"] = provider

    ctx_fehler, ctx_hinweise = kontext_befunde(proben)
    bericht["fehler"].extend(ctx_fehler)
    bericht["hinweise"].extend(ctx_hinweise)

    config_pfad, oss_provider = lies_config()
    bericht["config"] = {"pfad": str(config_pfad), "oss_provider": oss_provider}
    if provider and oss_provider != provider:
        bericht["hinweise"].append(
            f"oss_provider in {config_pfad} auf '{provider}' setzen, dann "
            "genügt `codex --oss` ohne weitere Flags")

    agents_md = ROOT / "AGENTS.md"
    bericht["repo"] = {"agents_md": agents_md.exists()}
    if not agents_md.exists():
        bericht["hinweise"].append(
            "AGENTS.md fehlt im Repo-Root – Codex kennt sich dann im Blog nicht aus")

    bericht["einsatzbereit"] = not bericht["fehler"]
    _ausgabe(bericht, args.json)
    return 0 if bericht["einsatzbereit"] else 1


def _ausgabe(bericht: dict, als_json: bool) -> None:
    if als_json:
        print(json.dumps(bericht, ensure_ascii=False, indent=2))
        return
    status = "EINSATZBEREIT" if bericht["einsatzbereit"] else "NICHT BEREIT"
    print(f"Codex-OSS-Gate: {status}")
    if "codex" in bericht:
        print(f"  codex:    {bericht['codex']['version']} ({bericht['codex']['binary']})")
    for name, daten in bericht.get("provider", {}).items():
        mark = "ok " if daten.get("erreichbar") else "–  "
        modelle = ", ".join(daten.get("modelle", [])) or "keine Modelle"
        print(f"  {name:9} [{mark}] {modelle}")
    cfg = bericht.get("config", {})
    print(f"  config:   oss_provider = {cfg.get('oss_provider') or '(nicht gesetzt)'}")
    for h in bericht.get("hinweise", []):
        print(f"  HINWEIS: {h}")
    for f in bericht.get("fehler", []):
        print(f"  FEHLER:  {f}")


if __name__ == "__main__":
    sys.exit(main())
