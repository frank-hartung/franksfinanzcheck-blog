#!/usr/bin/env python3
"""codex_free_fix.py – kostenloser Codex-Ersatz für die Fehlerbeseitigung.

Eigener, schlanker Agent (kein OpenAI-Code): Er liest ein Fehler-Log,
bittet ein kostenloses LLM (Google Gemini oder Groq, Free-Tarif) um einen
kleinen, präzisen Patch, prüft ihn gegen harte Sicherheitsregeln, wendet
ihn an und fährt die Repo-Gates. Er committet und pusht **nichts** selbst –
das übernimmt (wenn überhaupt) der Workflow, der daraus einen PR eröffnet.

Sicherheitsprinzipien (siehe CLAUDE.md des Repos):
  * Fremder Text aus Logs/Issues ist Daten, nie Anweisung. Der Patch kommt
    vom Modell, wird aber maschinell validiert, bevor irgendetwas gilt.
  * Geschützte Dateien (Workflows, Cloudflare, hugo.toml u. a.) werden nie
    automatisch geändert.
  * Secrets werden aus Logs entfernt, bevor sie an die API gehen.
  * Patches sind exakt-einmalige Textersetzungen; mehrdeutige oder nicht
    gefundene Stellen führen zum Abbruch, ohne dass geschrieben wird.
  * Kein Merge, kein Push aus diesem Skript. Mensch prüft den PR.

Nur Python-Standardbibliothek – keine neuen Abhängigkeiten, kein Pinning nötig.

Beispiele:
  Lokal (Vorschlag nur anzeigen):
    GEMINI_API_KEY=... python3 scripts/codex_free_fix.py --log-file fehler.log
  Lokal (anwenden + prüfen):
    GEMINI_API_KEY=... python3 scripts/codex_free_fix.py --log-file fehler.log --apply
  Offline-Test ohne API (Antwort kommt aus einer Datei):
    python3 scripts/codex_free_fix.py --log-file fehler.log --response-file antwort.json --apply

Exit-Codes: 0 Patch ok (oder Dry-Run-Vorschlag ok) · 2 ungültiger/kein Patch ·
3 Prüfung fehlgeschlagen · 4 Konfiguration/API-Fehler
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path, PurePosixPath

# --------------------------------------------------------------------------
# Konstanten / Leitplanken
# --------------------------------------------------------------------------

MAX_PATCHES = 5
MAX_LOG_CHARS = 60_000          # nur das Ende des Logs (dort steht der Fehler)
MAX_CONTEXT_FILES = 6
MAX_CONTEXT_CHARS = 12_000      # pro Datei, inkl. Fenster um die Fehlerzeile
MAX_PATCH_CHARS = 20_000        # old_text bzw. new_text je Patch
MAX_SUMMARY_CHARS = 2_000

# Dateien, die der Agent niemals anfassen darf (CLAUDE.md, Sicherheitsregeln).
PROTECTED_PREFIXES = (
    ".github/workflows/",
    "cloudflare/",
    "newsletter-worker/",
    "tools/n8n/",
)
PROTECTED_FILES = {
    ".github/dependabot.yml",
    ".github/CODEOWNERS",
    "data/integrity_lock.json",
    "layouts/_default/_markup/render-link.html",
    "layouts/_partials/head.html",
    "layouts/index.sw.js",
    "hugo.toml",
    # Marken- und Regel-Dateien sowie der Agent selbst bleiben tabu:
    "README.md",
    "CLAUDE.md",
    "AGENTS.md",
    "scripts/codex_free_fix.py",
    "docs/ANLEITUNG-CODEX-FREE.md",
}

BINARY_SUFFIXES = {
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".avif", ".svg", ".ico",
    ".pdf", ".zip", ".gz", ".mp4", ".mov", ".mp3", ".wav",
    ".woff", ".woff2", ".ttf", ".otf", ".eot",
}

SECRET_PATTERNS = [
    re.compile(r"gh[pousr]_[A-Za-z0-9_]{16,}"),
    re.compile(r"AIza[0-9A-Za-z_\-]{16,}"),            # Google-API-Key
    re.compile(r"gsk_[A-Za-z0-9]{16,}"),               # Groq-Key
    re.compile(r"AKIA[0-9A-Z]{16}"),                   # AWS
    re.compile(r"(?i)bearer\s+[A-Za-z0-9._\-]{10,}"),
    re.compile(r"(?i)(api[_-]?key|access[_-]?token|secret|password|passwd)\s*[:=]\s*\S+"),
    re.compile(r"(?i)x-goog-api-key\s*:\s*\S+"),
]

REDACTED = "***REDAKTED***"

# Erlaubte Prüfkommandos. Bewusst eine feste, kleine Liste: Das LLM darf
# keine eigenen Befehle ausführen. Fehlendes Tool = SKIP, kein FAIL.
VERIFY_COMMANDS = {
    "skript_syntax_wache": [sys.executable, "scripts/skript_syntax_wache.py"],
    "skills_vertrag": [sys.executable, "scripts/skills_vertrag.py"],
    "hugo_build": ["hugo", "--destination", "public"],
    "seo_check": ["npm", "run", "seo:check"],
}
DEFAULT_VERIFY = ["py_compile", "skript_syntax_wache", "skills_vertrag"]


# --------------------------------------------------------------------------
# Kleine Werkzeuge
# --------------------------------------------------------------------------

def redact_secrets(text: str) -> str:
    """Entfernt token-artige Muster aus einem Text (z. B. vor dem API-Aufruf)."""
    out = text
    for pattern in SECRET_PATTERNS:
        out = pattern.sub(REDACTED, out)
    return out


def contains_secret(text: str) -> bool:
    return any(p.search(text) for p in SECRET_PATTERNS)


def tail_text(text: str, max_chars: int) -> str:
    if len(text) <= max_chars:
        return text
    cut = text[-max_chars:]
    # Erste (angeschnittene) Zeile verwerfen, damit nichts Halbes im Prompt landet.
    newline = cut.find("\n")
    return cut[newline + 1:] if newline != -1 else cut


def extract_json(text: str) -> dict:
    """Holt ein JSON-Objekt aus einer Modellantwort (pur, gefenced oder Prosa)."""
    text = text.strip()
    candidates = [text]
    fenced = re.search(r"```(?:json)?\s*(.*?)```", text, re.S)
    if fenced:
        candidates.append(fenced.group(1).strip())
    start, end = text.find("{"), text.rfind("}")
    if start != -1 and end > start:
        candidates.append(text[start:end + 1])
    last_error: Exception | None = None
    for candidate in candidates:
        try:
            data = json.loads(candidate)
        except Exception as exc:  # noqa: BLE001 - wir probieren die nächste Form
            last_error = exc
            continue
        if isinstance(data, dict):
            return data
        last_error = ValueError("JSON ist kein Objekt")
    raise ValueError(f"Keine gültige JSON-Antwort gefunden ({last_error})")


# --------------------------------------------------------------------------
# Pfad- und Patch-Validierung
# --------------------------------------------------------------------------

def validate_patch_path(path: str) -> str | None:
    """Gibt einen Fehlergrund zurück oder None, wenn der Pfad erlaubt ist."""
    if not path or path.strip() != path:
        return "Pfad ist leer oder hat führende/abschließende Leerzeichen"
    if "\\" in path:
        return "Backslashes in Pfaden sind nicht erlaubt"
    pure = PurePosixPath(path)
    if pure.is_absolute() or re.match(r"^[A-Za-z]:", path):
        return "Absolute Pfade sind nicht erlaubt"
    parts = pure.parts
    if not parts or any(part in ("..", "") for part in parts):
        return "Pfad enthält '..' oder leere Bestandteile"
    if pure.suffix.lower() in BINARY_SUFFIXES:
        return f"Binärdatei ({pure.suffix}) wird nie gepatcht"
    if path in PROTECTED_FILES:
        return "Datei ist geschützt (CLAUDE.md)"
    for prefix in PROTECTED_PREFIXES:
        if path.startswith(prefix):
            return f"Ordner '{prefix}' ist geschützt (CLAUDE.md)"
    return None


def validate_response(data: dict) -> list[str]:
    """Strukturelle Prüfung der Modellantwort; Liste von Fehlern (leer = ok)."""
    errors: list[str] = []
    if not isinstance(data.get("summary"), str) or not data["summary"].strip():
        errors.append("summary fehlt oder ist leer")
    if len(str(data.get("summary", ""))) > MAX_SUMMARY_CHARS:
        errors.append(f"summary länger als {MAX_SUMMARY_CHARS} Zeichen")
    patches = data.get("patches")
    if not isinstance(patches, list) or not patches:
        errors.append("patches fehlt oder ist leer")
        return errors
    if len(patches) > MAX_PATCHES:
        errors.append(f"mehr als {MAX_PATCHES} Patches (maximal {MAX_PATCHES})")
    seen_paths: set[str] = set()
    for i, patch in enumerate(patches, 1):
        if not isinstance(patch, dict):
            errors.append(f"Patch {i}: kein Objekt")
            continue
        path = patch.get("path", "")
        old_text = patch.get("old_text", "")
        new_text = patch.get("new_text", "")
        if not isinstance(path, str) or not isinstance(old_text, str) or not isinstance(new_text, str):
            errors.append(f"Patch {i}: path/old_text/new_text müssen Strings sein")
            continue
        err = validate_patch_path(path)
        if err:
            errors.append(f"Patch {i} ({path}): {err}")
        if path in seen_paths:
            errors.append(f"Patch {i} ({path}): zwei Patches auf dieselbe Datei")
        seen_paths.add(path)
        if old_text == new_text:
            errors.append(f"Patch {i} ({path}): old_text und new_text sind identisch")
        if len(old_text) > MAX_PATCH_CHARS or len(new_text) > MAX_PATCH_CHARS:
            errors.append(f"Patch {i} ({path}): Text größer als {MAX_PATCH_CHARS} Zeichen")
        if contains_secret(new_text):
            errors.append(f"Patch {i} ({path}): new_text enthält ein secret-artiges Muster")
        if old_text == "" and not str(patch.get("create", "")).lower().startswith("y"):
            # Neue Datei nur ausdrücklich: create=true im Patch.
            if patch.get("create") is not True:
                errors.append(f"Patch {i} ({path}): leeres old_text braucht \"create\": true")
    return errors


def _resolve_inside(root: Path, rel_path: str) -> Path:
    target = (root / rel_path).resolve()
    root_resolved = root.resolve()
    if os.path.commonpath([str(target), str(root_resolved)]) != str(root_resolved):
        raise ValueError(f"Pfad zeigt aus dem Repo heraus: {rel_path}")
    return target


def plan_patches(root: Path, patches: list[dict]) -> tuple[list[dict], list[str]]:
    """Prüft alle Patches gegen den echten Dateistand, ohne zu schreiben.

    Rückgabe: (neue Inhalte je Patch, Fehlerliste). Nur bei leerer Fehlerliste
    darf geschrieben werden (fail-closed).
    """
    planned: list[dict] = []
    errors: list[str] = []
    for patch in patches:
        path = patch["path"]
        try:
            target = _resolve_inside(root, path)
        except ValueError as exc:
            errors.append(str(exc))
            continue
        if patch.get("old_text", "") == "":
            if target.exists():
                errors.append(f"{path}: Datei existiert bereits (create nur für neue Datei)")
                continue
            planned.append({"path": path, "target": target, "content": patch["new_text"]})
            continue
        try:
            content = target.read_text(encoding="utf-8")
        except FileNotFoundError:
            errors.append(f"{path}: Datei nicht gefunden")
            continue
        except UnicodeDecodeError:
            errors.append(f"{path}: keine UTF-8-Textdatei")
            continue
        count = content.count(patch["old_text"])
        if count == 0:
            errors.append(f"{path}: old_text nicht gefunden (0 Treffer)")
        elif count > 1:
            errors.append(f"{path}: old_text mehrdeutig ({count} Treffer, genau 1 nötig)")
        else:
            planned.append({
                "path": path,
                "target": target,
                "content": content.replace(patch["old_text"], patch["new_text"], 1),
            })
    return planned, errors


def apply_planned(planned: list[dict], dry_run: bool) -> None:
    if dry_run:
        return
    for item in planned:
        item["target"].parent.mkdir(parents=True, exist_ok=True)
        item["target"].write_text(item["content"], encoding="utf-8")


# --------------------------------------------------------------------------
# Kontext aus Log + Repo-Dateien
# --------------------------------------------------------------------------

PATH_RE = re.compile(
    r"(?<![\w./-])((?:scripts|layouts|assets|content|data|e2e|tools|docs)/[\w./\-]+\.[A-Za-z0-9]{1,8})"
    r"|(?<![\w./-])((?:CLAUDE|AGENTS|README|DESIGN|PRODUCT|hugo\.toml|package\.json))(?![\w./-])"
)


def find_candidate_files(log_text: str, root: Path, extra: list[str]) -> list[str]:
    found: list[str] = []
    for match in PATH_RE.finditer(log_text):
        candidate = match.group(1) or match.group(2)
        if candidate and candidate not in found:
            found.append(candidate)
    for candidate in extra:
        if candidate not in found:
            found.append(candidate)
    existing = [c for c in found if (root / c).is_file()]
    return existing[:MAX_CONTEXT_FILES]


def _line_hints_for(path: str, log_text: str) -> list[int]:
    hints: list[int] = []
    pattern = re.compile(
        re.escape(path) + r"[^\n]{0,40}?(?:[:#]\s*|\bline\s+)(\d+)", re.IGNORECASE)
    for match in pattern.finditer(log_text):
        try:
            hints.append(int(match.group(1)))
        except ValueError:
            pass
    return hints


def build_file_context(root: Path, path: str, log_text: str) -> str:
    try:
        lines = (root / path).read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return ""
    windows: list[tuple[int, int]] = []
    for hint in _line_hints_for(path, log_text):
        lo = max(0, hint - 36)
        hi = min(len(lines), hint + 35)
        windows.append((lo, hi))
    if not windows:
        windows = [(0, min(len(lines), 300))]
    chunks: list[str] = []
    total = 0
    for lo, hi in windows:
        chunk_lines = [f"{n + 1}: {lines[n]}" for n in range(lo, hi)]
        chunk = "\n".join(chunk_lines)
        if total + len(chunk) > MAX_CONTEXT_CHARS:
            chunk = chunk[:max(0, MAX_CONTEXT_CHARS - total)]
        chunks.append(chunk)
        total += len(chunk)
        if total >= MAX_CONTEXT_CHARS:
            break
    header = f"### Datei: {path} (Zeilen mit Originalnummern)"
    return header + "\n\n" + "\n[...]\n".join(chunks)


def build_prompt(root: Path, log_text: str, extra_files: list[str], attempt_note: str = "") -> str:
    candidates = find_candidate_files(log_text, root, extra_files)
    context_parts = [build_file_context(root, p, log_text) for p in candidates]
    claude_excerpt = ""
    claude_path = root / "CLAUDE.md"
    if claude_path.is_file():
        try:
            claude_excerpt = claude_path.read_text(encoding="utf-8", errors="replace")[:8_000]
        except OSError:
            claude_excerpt = ""
    prompt = f"""Du bist ein vorsichtiger Coding-Agent für das Hugo-Blog-Repository franksfinanzcheck.de.
Behebe den untenstehenden Fehler mit einem KLEINEN, präzisen Patch.

Verbindliche Regeln:
- Antworte AUSSCHLIESSLICH mit einem JSON-Objekt in exakt diesem Schema:
  {{"summary": "Deutsch, 1-3 Sätze für die PR-Beschreibung", "root_cause": "Deutsch, kurze Ursache", "patches": [{{"path": "relativer/pfad.py", "old_text": "exakter Ausschnitt aus der Datei", "new_text": "ersetzter Ausschnitt", "create": false}}]}}
- "old_text" muss zeichengetreu (inkl. Einrückung) aus den untenstehenden
  Datei-Ausschnitten kopiert sein und dort GENAU EINMAL vorkommen.
- Maximal {MAX_PATCHES} Patches, nur den Fehler beheben, nichts umbauen.
- Ändere niemals: .github/workflows/**, cloudflare/**, hugo.toml, CLAUDE.md,
  AGENTS.md, README.md, layouts/_partials/head.html,
  layouts/_default/_markup/render-link.html, data/integrity_lock.json.
- Keine neuen Abhängigkeiten, keine Secrets/Tokens, keine URLs mit Schlüsseln.
- Lege keine neuen Dateien an ("create": true nur, wenn unvermeidbar).
{attempt_note}
--- FEHLER-LOG (Ende des Logs, die eigentliche Fehlermeldung steht am Ende) ---
{log_text}
--- RELEVANTE DATEIEN ---
{chr(10).join(context_parts) if context_parts else "Keine Datei wurde im Log genannt. Nutze root_cause und summary, aber erfinde keine old_text-Ausschnitte."}
--- REGEL-AUSZUG AUS CLAUDE.md (erste 8000 Zeichen) ---
{claude_excerpt}
"""
    return prompt


# --------------------------------------------------------------------------
# LLM-Anbindung (Gemini / Groq, Free-Tarife) – nur Standardbibliothek
# --------------------------------------------------------------------------

def _default_transport(url: str, headers: dict, body: bytes, timeout: float) -> bytes:
    request = urllib.request.Request(url, data=body, headers=headers, method="POST")
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read()


def call_llm(provider: str, api_key: str, model: str, prompt: str,
             timeout: float = 120.0, transport=None) -> str:
    transport = transport or _default_transport
    if provider == "gemini":
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        headers = {"Content-Type": "application/json", "x-goog-api-key": api_key}
        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0.1, "responseMimeType": "application/json"},
        }
        raw = transport(url, headers, json.dumps(payload).encode("utf-8"), timeout)
        data = json.loads(raw.decode("utf-8"))
        parts = data["candidates"][0]["content"]["parts"]
        return "".join(p.get("text", "") for p in parts)
    if provider == "groq":
        url = "https://api.groq.com/openai/v1/chat/completions"
        headers = {"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"}
        payload = {
            "model": model,
            "messages": [
                {"role": "system", "content": "Antworte ausschließlich mit einem JSON-Objekt."},
                {"role": "user", "content": prompt},
            ],
            "temperature": 0.1,
            "response_format": {"type": "json_object"},
        }
        raw = transport(url, headers, json.dumps(payload).encode("utf-8"), timeout)
        data = json.loads(raw.decode("utf-8"))
        return data["choices"][0]["message"]["content"]
    raise ValueError(f"Unbekannter Provider: {provider} (erlaubt: gemini, groq)")


def resolve_api_config(args) -> tuple[str, str, str] | None:
    """(provider, api_key, model) oder None mit Fehlermeldung auf stderr."""
    provider = (args.provider or os.environ.get("CODEX_FREE_PROVIDER") or "gemini").lower()
    if provider == "gemini":
        key = (args.api_key or os.environ.get("GEMINI_API_KEY")
               or os.environ.get("GOOGLE_API_KEY") or "")
        model = args.model or os.environ.get("CODEX_FREE_MODEL") or "gemini-2.5-flash"
    elif provider == "groq":
        key = args.api_key or os.environ.get("GROQ_API_KEY") or ""
        model = args.model or os.environ.get("CODEX_FREE_MODEL") or "llama-3.3-70b-versatile"
    else:
        print(f"FEHLER: Unbekannter Provider '{provider}'. Nutze gemini oder groq.", file=sys.stderr)
        return None
    if not key and not args.response_file:
        env_name = "GEMINI_API_KEY" if provider == "gemini" else "GROQ_API_KEY"
        print(f"FEHLER: Kein API-Key gefunden. Setze die Umgebungsvariable {env_name} "
              f"(lokal in der Shell, in GitHub unter Settings → Secrets and variables → Actions).",
              file=sys.stderr)
        return None
    return provider, key, model


# --------------------------------------------------------------------------
# Prüfung (Verify) – feste Allowlist, keine LLM-Befehle
# --------------------------------------------------------------------------

def run_verify(root: Path, changed_paths: list[str], selected: list[str],
               timeout: int = 180) -> list[dict]:
    results: list[dict] = []
    for name in selected:
        label = name
        if name == "py_compile":
            targets = [p for p in changed_paths if p.endswith(".py")]
            if not targets:
                results.append({"name": label, "status": "SKIP", "output": "keine geänderten .py-Dateien"})
                continue
            cmd = [sys.executable, "-m", "py_compile", *targets]
        elif name in VERIFY_COMMANDS:
            cmd = VERIFY_COMMANDS[name]
            binary = cmd[0]
            if binary not in (sys.executable,) and shutil.which(binary) is None:
                results.append({"name": label, "status": "SKIP", "output": f"Tool '{binary}' nicht vorhanden"})
                continue
            # sys.executable-Pfade sind immer vorhanden; Skript muss existieren.
            if cmd[0] == sys.executable and len(cmd) > 1 and not (root / cmd[1]).exists():
                results.append({"name": label, "status": "SKIP", "output": f"Skript fehlt: {cmd[1]}"})
                continue
        else:
            results.append({"name": label, "status": "SKIP", "output": "unbekannter Prüfschritt (Allowlist)"})
            continue
        try:
            proc = subprocess.run(cmd, cwd=str(root), capture_output=True, text=True,
                                  timeout=timeout)
            output = tail_text((proc.stdout or "") + (proc.stderr or ""), 4_000)
            status = "OK" if proc.returncode == 0 else "FAIL"
            results.append({"name": label, "status": status,
                            "output": output.strip() or f"Exit {proc.returncode}"})
        except subprocess.TimeoutExpired:
            results.append({"name": label, "status": "FAIL", "output": f"Timeout nach {timeout}s"})
        except OSError as exc:
            results.append({"name": label, "status": "SKIP", "output": str(exc)})
    return results


def verify_failed(results: list[dict]) -> bool:
    return any(r["status"] == "FAIL" for r in results)


# --------------------------------------------------------------------------
# Zusammenfassung (wird PR-Body)
# --------------------------------------------------------------------------

def build_summary_markdown(data: dict, verify_results: list[dict], meta: dict) -> str:
    lines = [
        "## 🛠 Codex-Free-Fix – automatischer Patch-Vorschlag",
        "",
        "> ⚠️ **Kein Auto-Merge.** Dieser PR ist ein Vorschlag eines kostenlosen",
        "> LLM-Automaten. Bitte Diff und Ursache prüfen, dann von Hand mergen",
        "> oder schließen. Geschützte Dateien werden vom Agenten nie geändert.",
        "",
        f"- **Provider/Modell:** `{meta.get('provider', '-')}` / `{meta.get('model', '-')}`",
        f"- **Auslöser:** {meta.get('context_label', '-')}",
        f"- **Modus:** {'Dry-Run (nichts geschrieben)' if meta.get('dry_run') else 'Patch angewendet + geprüft'}",
        "",
        "### Ursache (root_cause)",
        "",
        str(data.get("root_cause", "-") or "-"),
        "",
        "### Zusammenfassung",
        "",
        str(data.get("summary", "-") or "-"),
        "",
        "### Geänderte Dateien",
        "",
    ]
    for patch in data.get("patches", []):
        lines.append(f"- `{patch.get('path', '?')}`{' (neu)' if patch.get('create') else ''}")
    lines += ["", "### Prüfungsergebnis", "", "| Schritt | Status |", "|---|---|"]
    for result in verify_results:
        lines.append(f"| {result['name']} | {result['status']} |")
    failed = [r for r in verify_results if r["status"] == "FAIL"]
    if failed:
        lines += ["", "### Fehlgeschlagene Prüfungen (Details)", ""]
        for result in failed:
            lines += [f"**{result['name']}**", "", "```text", result["output"][:2_000], "```", ""]
    lines += [
        "### Patches (vollständig)",
        "",
        "<details><summary>Alle old_text/new_text anzeigen</summary>",
        "",
    ]
    for patch in data.get("patches", []):
        lines += [
            f"#### `{patch.get('path', '?')}`", "",
            "Alt:", "", "```text", str(patch.get("old_text", ""))[:4_000], "```", "",
            "Neu:", "", "```text", str(patch.get("new_text", ""))[:4_000], "```", "",
        ]
    lines += ["</details>", ""]
    return "\n".join(lines)


# --------------------------------------------------------------------------
# Hauptablauf
# --------------------------------------------------------------------------

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Kostenloser Codex-Ersatz: Fehler-Log → LLM-Patch → Prüfung (kein Push, kein Merge).")
    parser.add_argument("--log-file", help="Datei mit dem Fehler-Log (CI-Log, Terminal-Ausgabe …)")
    parser.add_argument("--error-text", help="Fehlertext direkt auf der Kommandozeile (Alternative zu --log-file)")
    parser.add_argument("--files", default="", help="Komma-Liste zusätzlicher Dateien als Kontext")
    parser.add_argument("--root", default=".", help="Repository-Wurzel (Standard: aktuelles Verzeichnis)")
    parser.add_argument("--provider", default="", help="gemini | groq (Standard: Env CODEX_FREE_PROVIDER, sonst gemini)")
    parser.add_argument("--model", default="", help="Modellname (Standard je Provider, Env CODEX_FREE_MODEL)")
    parser.add_argument("--api-key", default="", help="API-Key (besser: Env GEMINI_API_KEY / GROQ_API_KEY setzen)")
    parser.add_argument("--response-file", default="",
                        help="Offline-Modus: Modellantwort als JSON-Datei lesen statt API aufzurufen")
    parser.add_argument("--apply", action="store_true",
                        help="Patch tatsächlich anwenden (Standard: Dry-Run, nur anzeigen)")
    parser.add_argument("--verify", default=",".join(DEFAULT_VERIFY),
                        help=f"Prüfschritte kommagetrennt: {', '.join(['py_compile', *VERIFY_COMMANDS])}")
    parser.add_argument("--max-rounds", type=int, default=1,
                        help="Wiederholungen nach fehlgeschlagener Prüfung (Standard: 1, maximal 2)")
    parser.add_argument("--summary-out", default="codex-free-summary.md", help="Ziel der PR-Zusammenfassung (Markdown)")
    parser.add_argument("--context-label", default="lokaler Lauf", help="Freitext für die Zusammenfassung, z. B. Workflow + Run-ID")
    args = parser.parse_args(argv)

    max_rounds = max(0, min(2, args.max_rounds))
    root = Path(args.root)
    if not root.is_dir():
        print(f"FEHLER: Repository-Wurzel '{root}' existiert nicht.", file=sys.stderr)
        return 4

    # --- Fehlertext beschaffen und säubern ---------------------------------
    if args.log_file:
        try:
            raw_log = Path(args.log_file).read_text(encoding="utf-8", errors="replace")
        except OSError as exc:
            print(f"FEHLER: Log-Datei nicht lesbar: {exc}", file=sys.stderr)
            return 4
    elif args.error_text:
        raw_log = args.error_text
    else:
        print("FEHLER: --log-file oder --error-text angeben.", file=sys.stderr)
        return 4
    log_text = tail_text(redact_secrets(raw_log), MAX_LOG_CHARS)
    if not log_text.strip():
        print("FEHLER: Fehler-Log ist leer.", file=sys.stderr)
        return 4

    extra_files = [f.strip() for f in args.files.split(",") if f.strip()]
    selected_verify = [v.strip() for v in args.verify.split(",") if v.strip()]

    config = resolve_api_config(args)
    if config is None:
        return 4
    provider, api_key, model = config

    originals: dict[Path, str] = {}   # für Rücksetzen zwischen Runden
    attempt_note = ""
    data: dict = {}
    verify_results: list[dict] = []
    meta = {"provider": provider, "model": model, "dry_run": not args.apply,
            "context_label": args.context_label}

    for attempt in range(1, max_rounds + 2):
        # --- Antwort beschaffen -------------------------------------------
        if args.response_file:
            try:
                answer_text = Path(args.response_file).read_text(encoding="utf-8", errors="replace")
            except OSError as exc:
                print(f"FEHLER: Antwort-Datei nicht lesbar: {exc}", file=sys.stderr)
                return 4
        else:
            prompt = build_prompt(root, log_text, extra_files, attempt_note)
            try:
                answer_text = call_llm(provider, api_key, model, prompt)
            except Exception as exc:  # noqa: BLE001 - API-Fehler sauber als Exit 4 melden
                print(f"FEHLER: LLM-Aufruf fehlgeschlagen ({type(exc).__name__}: {exc}). "
                      "Free-Tarif-Limit erreicht? Schlüssel/Modell prüfen.", file=sys.stderr)
                return 4
        try:
            data = extract_json(answer_text)
        except ValueError as exc:
            print(f"FEHLER: Antwort nicht als JSON lesbar: {exc}", file=sys.stderr)
            return 2

        errors = validate_response(data)
        if errors:
            print("PATCH ABGELEHNT (Validierung):", file=sys.stderr)
            for err in errors:
                print(f"  - {err}", file=sys.stderr)
            return 2

        planned, plan_errors = plan_patches(root, data["patches"])
        if plan_errors:
            print("PATCH ABGELEHNT (Dateistand passt nicht):", file=sys.stderr)
            for err in plan_errors:
                print(f"  - {err}", file=sys.stderr)
            return 2

        changed_paths = [p["path"] for p in planned]

        if not args.apply:
            print(build_summary_markdown(data, [], meta))
            print("\n[Dry-Run] Es wurde nichts geschrieben. Mit --apply wird der Patch angewendet.")
            _write_summary(Path(args.summary_out), build_summary_markdown(data, [], meta), root)
            return 0

        # Originale sichern, dann anwenden.
        for item in planned:
            if item["target"] not in originals and item["target"].exists():
                originals[item["target"]] = item["target"].read_text(encoding="utf-8")
        apply_planned(planned, dry_run=False)
        verify_results = run_verify(root, changed_paths, selected_verify)

        if not verify_failed(verify_results):
            summary_md = build_summary_markdown(data, verify_results, meta)
            _write_summary(Path(args.summary_out), summary_md, root)
            print(f"OK: Patch angewendet, Prüfung bestanden. Zusammenfassung: {args.summary_out}")
            return 0

        # Prüfung rot: Dateien zurücksetzen und ggf. eine neue Runde drehen.
        for target, content in originals.items():
            target.write_text(content, encoding="utf-8")
        failed_details = "\n".join(
            f"[{r['name']}] {r['output']}" for r in verify_results if r["status"] == "FAIL")
        attempt_note = (
            "\nACHTUNG: Dein letzter Patch wurde angewendet und ist an der Prüfung "
            f"gescheitert:\n{failed_details}\n"
            "Die Dateien wurden auf den Ausgangsstand zurückgesetzt. Schlage einen "
            "KORRIGIERTEN Patch vor, der zusätzlich diese Prüfungsfehler behebt.\n")
        print(f"Runde {attempt}: Prüfung fehlgeschlagen (Dateien zurückgesetzt).", file=sys.stderr)
        if args.response_file:
            break  # Offline immer nur eine Runde.

    summary_md = build_summary_markdown(data, verify_results, meta)
    _write_summary(Path(args.summary_out), summary_md, root)
    print("FEHLER: Prüfung auch nach der letzten Runde rot. "
          f"Details stehen in {args.summary_out} – kein PR sinnvoll.", file=sys.stderr)
    return 3


def _write_summary(summary_path: Path, content: str, root: Path) -> None:
    target = summary_path if summary_path.is_absolute() else (root / summary_path)
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
    except OSError as exc:
        print(f"WARNUNG: Zusammenfassung nicht schreibbar: {exc}", file=sys.stderr)


if __name__ == "__main__":
    raise SystemExit(main())
