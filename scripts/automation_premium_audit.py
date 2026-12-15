#!/usr/bin/env python3
"""Read-only quality audit for the GitHub Actions control plane.

The blog has many deliberately separate workflows. This audit does not merge
jobs or change schedules; it makes the operational contracts measurable so a
new workflow cannot quietly bypass the basics of a production pipeline.

Usage:
  python3 scripts/automation_premium_audit.py
  python3 scripts/automation_premium_audit.py --json
  python3 scripts/automation_premium_audit.py --strict

Strict mode requires explicit least-privilege permissions, job timeouts, a
well-formed concurrency contract (workflow-level or job-level), no duplicate
workflow names, and a classified fallback signal for every counted
`continue-on-error` key. Classification is structural (result consumer,
in-step diagnostic, downstream report marker) – never a semantic guarantee.
Without PyYAML the audit extracts job/step boundaries line by line; where the
structure cannot be proven it fails safe with unclassified entries instead of
claiming coverage, so a clean runner never reports a green strict audit it
has not actually measured.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover - CI installs PyYAML
    yaml = None

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = ROOT / ".github" / "workflows"
SHA = re.compile(r"@[0-9a-f]{40}$", re.IGNORECASE)
USES = re.compile(r"^\s*uses:\s*([^\s#]+)", re.MULTILINE)


def load(path: Path) -> dict:
    if yaml is None:
        raise RuntimeError("PyYAML fehlt: python3 -m pip install pyyaml")
    value = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    return value if isinstance(value, dict) else {}


def has_schedule(data: dict) -> bool:
    trigger = data.get("on", data.get(True, {}))
    return isinstance(trigger, dict) and "schedule" in trigger


def valid_concurrency(value: object) -> bool:
    """A concurrency contract must name its group and cancellation policy."""
    if not isinstance(value, dict):
        return False
    group = value.get("group")
    cancellation = value.get("cancel-in-progress")
    cancel_is_boolean_or_expression = (
        isinstance(cancellation, bool)
        or isinstance(cancellation, str)
        and re.fullmatch(r"\$\{\{\s*.+?\s*\}\}", cancellation.strip()) is not None
    )
    return isinstance(group, str) and bool(group.strip()) and cancel_is_boolean_or_expression


def workflow_has_concurrency(data: dict) -> bool:
    if data.get("_fallback_has_concurrency") is True:
        return True
    if valid_concurrency(data.get("concurrency")):
        return True
    jobs = data.get("jobs") if isinstance(data.get("jobs"), dict) else {}
    return any(isinstance(job, dict) and valid_concurrency(job.get("concurrency"))
               for job in jobs.values())


def _line_offsets(text: str) -> tuple[list[str], list[int]]:
    """Zeilen und Start-Offsets – zeilenweise Verarbeitung statt Mehrzeilen-Regex.

    Regel 6 aus CLAUDE.md: eingerückte Blöcke werden mit klaren Grenzen
    zeilenweise geparsed, nicht mit Rückblick-Regexen über den Gesamttext.
    """
    lines = text.splitlines(keepends=True)
    offsets: list[int] = []
    total = 0
    for line in lines:
        offsets.append(total)
        total += len(line)
    return lines, offsets


def _is_ignorable(line: str) -> bool:
    """Leere und Kommentarzeilen ziehen bei der Block-Grenze nicht mit."""
    stripped = line.strip()
    return not stripped or stripped.startswith("#")


def _indent_of(line: str) -> int:
    return len(line) - len(line.lstrip(" "))


def _mapping_key(line: str, indent: int) -> str | None:
    """`<indent>key:` mit leerem Rest, Wert oder Kommentar – eine Zeile."""
    if _indent_of(line) != indent or _is_ignorable(line):
        return None
    match = re.match(r"([A-Za-z0-9_.-]+):(.*)$", line.strip())
    if match is None:
        return None
    rest = match.group(2)
    if rest and not rest.startswith((" ", "#")):
        return None
    return match.group(1)


def _scalar_value(line: str) -> str | None:
    """Wert hinter dem ersten Doppelpunkt, ohne Inline-Kommentar.

    Ein `#` wird nur außerhalb von Anführungszeichen und erst ab einem
    Leerzeichen davor als Kommentar gekappt – zeilenweise, ein Durchlauf.
    """
    body = line.strip()
    _, sep, rest = body.partition(":")
    if not sep:
        return None
    rest = rest.strip()
    if not rest or rest.startswith("#"):
        return None
    cut = len(rest)
    quote: str | None = None
    for index, char in enumerate(rest):
        if quote is not None:
            if char == quote:
                quote = None
        elif char in "\"'":
            quote = char
        elif char == "#" and (index == 0 or rest[index - 1].isspace()):
            cut = index
            break
    value = rest[:cut].strip()
    if len(value) >= 2 and value[0] in "\"'" and value[-1] == value[0]:
        value = value[1:-1]
    return value or None


def fallback_has_concurrency(text: str) -> bool:
    """Dependency-free, indentation-aware extraction of workflow/job blocks."""
    matches = list(re.finditer(r"^(?P<indent> *)concurrency:\s*(?:#.*)?$", text,
                               re.MULTILINE))
    lines, offsets = _line_offsets(text)
    for match in matches:
        start_line = text.count("\n", 0, match.start())
        indent = len(match.group("indent"))
        start = offsets[start_line]
        end = len(text)
        for line_no in range(start_line + 1, len(lines)):
            line = lines[line_no]
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            current_indent = len(line) - len(line.lstrip(" "))
            if current_indent <= indent:
                end = offsets[line_no]
                break
        block = text[start:end]
        if (re.search(r"^\s+group:\s*\S", block, re.MULTILINE)
                and re.search(r"^\s+cancel-in-progress:\s*(?:true|false|\$\{\{.+\}\})",
                              block, re.MULTILINE)):
            return True
    return False


FALLBACK_MARKERS = re.compile(
    r"GITHUB_STEP_SUMMARY|::(?:warning|error|notice)::|"
    r"issues\.(?:create|update|comment|close)|gh issue|upload-artifact|"
    r"--report(?:\s|=)|report\.(?:json|md|txt)|\btee\s+",
    re.IGNORECASE,
)


def _classify_signal(step_id: str | None, step_blob: str,
                     following_blob: str, text: str) -> str:
    """Ein Schritt muss genau ein sichtbares Fallback-Signal tragen.

    Strukturelle Klassifikation, keine semantische Erfolgsgarantie –
    identisch für Parser- und zeilenweisen Pfad, damit beide niemals
    auseinanderlaufen.
    """
    if step_id and re.search(
            rf"steps\.{re.escape(step_id)}\.(?:outcome|conclusion|outputs\.[A-Za-z0-9_-]+)",
            text):
        return "step-result-consumer"
    if FALLBACK_MARKERS.search(step_blob):
        return "in-step-diagnostic"
    if FALLBACK_MARKERS.search(following_blob):
        return "downstream-report-marker"
    return "unclassified"


def _classify_job_signal(job_name: str, job_blob: str, text: str) -> str:
    """Job-Level `continue-on-error` ist der heimlichste Fall: ein ganzer
    Job kann nie scheitern. Signal ist der ausdrückliche Verbraucher
    `needs.<job>.result`/`outputs.*` oder ein Diagnose-Marker im Job-Block."""
    if re.search(rf"needs\.{re.escape(job_name)}\.(?:result|outputs\.[A-Za-z0-9_-]+)",
                 text):
        return "step-result-consumer"
    if FALLBACK_MARKERS.search(job_blob):
        return "in-step-diagnostic"
    return "unclassified"


def _blind_evidence(text: str) -> list[dict]:
    """Struktur nicht beweisbar: zählen und jeden Treffer unklassifiziert
    lassen. Fail-safe – strenge Modi bleiben rot statt erfundene Deckung."""
    count = len(re.findall(r"^\s+continue-on-error:\s*[^#\n]+", text, re.MULTILINE))
    return [{"job": "unknown", "step": f"unparsed-step-{index + 1}",
             "signal": "unclassified"} for index in range(count)]


def _parsed_evidence(jobs: dict, text: str) -> list[dict]:
    """Signale aus dem geparsten Job-Baum (inkl. Job-Level-Tasten)."""
    evidence = []
    for job_name, job in jobs.items():
        if not isinstance(job, dict):
            continue
        if "continue-on-error" in job:
            evidence.append({
                "job": str(job_name),
                "step": f"{job_name} (job-level)",
                "signal": _classify_job_signal(str(job_name), str(job), text),
            })
        steps = job.get("steps") if isinstance(job.get("steps"), list) else []
        for index, step in enumerate(steps):
            if not isinstance(step, dict) or "continue-on-error" not in step:
                continue
            step_id = step.get("id")
            following = "\n".join(str(item) for item in steps[index + 1:]
                                 if isinstance(item, dict))
            evidence.append({
                "job": str(job_name),
                "step": str(step.get("name", step_id or f"step-{index + 1}")),
                "signal": _classify_signal(
                    str(step_id) if step_id is not None else None,
                    str(step), following, text),
            })
    return evidence


def fallback_step_blocks(text: str) -> dict | None:
    """Job- und Schrittgrenzen zeilenweise bestimmen – ohne YAML-Parser.

    Standard-Struktur (Jobs auf Ebene 2, `steps:` auf 4, Schritte auf 6,
    Schlüssel auf 8) wird anhand von Einrückung und `- ` erkannt. Liefert
    None, wenn kein Top-Level-`jobs:`-Block erkennbar ist; der Aufrufer
    fällt dann auf die blinde Zählung zurück.
    """
    lines, offsets = _line_offsets(text)
    jobs_index = next((index for index, line in enumerate(lines)
                       if _indent_of(line) == 0 and _mapping_key(line, 0) == "jobs"),
                      None)
    if jobs_index is None:
        return None
    section_end = len(lines)
    for index in range(jobs_index + 1, len(lines)):
        if not _is_ignorable(lines[index]) and _indent_of(lines[index]) == 0:
            section_end = index
            break
    job_starts = [index for index in range(jobs_index + 1, section_end)
                  if _mapping_key(lines[index], 2) is not None]
    jobs: list[tuple[str, int, int]] = []
    steps: list[dict] = []
    for position, start in enumerate(job_starts):
        end = job_starts[position + 1] if position + 1 < len(job_starts) else section_end
        job_name = str(_mapping_key(lines[start], 2))
        jobs.append((job_name, offsets[start],
                     offsets[end] if end < len(lines) else len(text)))
        steps_index = next((index for index in range(start + 1, end)
                            if _mapping_key(lines[index], 4) == "steps"), None)
        if steps_index is None:
            continue
        steps_end = end
        for index in range(steps_index + 1, end):
            if not _is_ignorable(lines[index]) and _indent_of(lines[index]) <= 4:
                steps_end = index
                break
        item_indent = 6
        key_indent = item_indent + 2
        item_starts = [index for index in range(steps_index + 1, steps_end)
                       if _indent_of(lines[index]) == item_indent
                       and (lines[index].strip() == "-"
                            or lines[index].strip().startswith("- "))]
        index_in_job = 0
        for item_position, item_start in enumerate(item_starts):
            item_end = (item_starts[item_position + 1]
                        if item_position + 1 < len(item_starts) else steps_end)
            step_id = None
            step_name = None
            for line_position in range(item_start, item_end):
                candidate = lines[line_position]
                if line_position == item_start:
                    # `- key:` auf die Schlüsselebene spiegeln, damit id/name
                    # wie beim Parser auf Einrückung key_indent erkannt werden.
                    dash_at = _indent_of(candidate)
                    candidate = candidate[:dash_at] + " " + candidate[dash_at + 1:]
                if _indent_of(candidate) != key_indent:
                    continue
                key = _mapping_key(candidate, key_indent)
                if key == "id" and step_id is None:
                    step_id = _scalar_value(candidate)
                elif key == "name" and step_name is None:
                    step_name = _scalar_value(candidate)
            steps.append({"job": job_name, "index": index_in_job,
                          "start": offsets[item_start],
                          "end": offsets[item_end] if item_end < len(lines) else len(text),
                          "id": step_id, "name": step_name})
            index_in_job += 1
    return {"jobs": jobs, "steps": steps}


def _fallback_evidence(text: str, structure: dict) -> list[dict]:
    """Jeden gezählten `continue-on-error:`-Schlüssel einem extrahierten
    Block zuordnen und mit derselben Taxonomie klassifizieren wie der
    Parser-Pfad. Die Treffermenge entspricht exakt `count_continue_on_error`
    im Fallback, damit Zählung und Evidenz nie auseinanderlaufen."""
    matches = list(re.finditer(r"^\s+continue-on-error:\s*[^#\n]+", text,
                               re.MULTILINE))
    steps = structure["steps"]
    jobs = structure["jobs"]
    evidence = []
    for ordinal, match in enumerate(matches):
        key_pos = text.find("continue-on-error:", match.start(), match.end())
        if key_pos < 0:
            key_pos = match.start()
        step_hit = next((step for step in steps
                         if step["start"] <= key_pos < step["end"]), None)
        if step_hit is not None:
            step_text = text[step_hit["start"]:step_hit["end"]]
            following = "\n".join(
                text[later["start"]:later["end"]]
                for later in steps
                if later["job"] == step_hit["job"]
                and later["index"] > step_hit["index"])
            evidence.append({
                "job": step_hit["job"],
                "step": str(step_hit["name"] or step_hit["id"]
                            or f"step-{step_hit['index'] + 1}"),
                "signal": _classify_signal(step_hit["id"], step_text,
                                           following, text),
            })
            continue
        job_hit = next((job for job in jobs if job[1] <= key_pos < job[2]), None)
        if job_hit is not None:
            job_name, job_start, job_end = job_hit
            evidence.append({
                "job": job_name,
                "step": f"{job_name} (job-level)",
                "signal": _classify_job_signal(job_name,
                                               text[job_start:job_end], text),
            })
            continue
        evidence.append({"job": "unknown",
                         "step": f"unparsed-step-{ordinal + 1}",
                         "signal": "unclassified"})
    return evidence


def continue_on_error_evidence(data: dict, text: str) -> list[dict]:
    """Inventory observable recovery/reporting signals for each YAML step.

    This is a structural safeguard, not a proof that the fallback's business
    meaning is correct. The audit retains the signal and requires at least one
    explicit result/output consumer, in-step diagnostic, or downstream report
    marker. With PyYAML the parsed jobs are authoritative; without a parser
    the same taxonomy is applied to blocks extracted line by line, and only
    when even that structure cannot be proven do counted keys stay
    unclassified (fail-safe, no invented coverage).
    """
    jobs = data.get("jobs") if isinstance(data.get("jobs"), dict) else None
    if jobs is not None:
        return _parsed_evidence(jobs, text)
    structure = fallback_step_blocks(text)
    if structure is None:
        return _blind_evidence(text)
    return _fallback_evidence(text, structure)


def count_continue_on_error(data: dict, text: str) -> int:
    jobs = data.get("jobs") if isinstance(data.get("jobs"), dict) else None
    if jobs is not None:
        total = 0
        for job in jobs.values():
            if not isinstance(job, dict):
                continue
            total += int("continue-on-error" in job)
            total += sum(1 for step in job.get("steps", [])
                         if isinstance(step, dict) and "continue-on-error" in step)
        return total
    # Only actual YAML keys, not comments or prose mentions.
    return len(re.findall(r"^\s+continue-on-error:\s*[^#\n]+", text, re.MULTILINE))


def audit_file(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    # PyYAML ist optional: der Fallback extrahiert bewusst nur die Verträge,
    # die dieser Audit besitzt – Permissions, Concurrency und (siehe
    # `fallback_step_blocks`) die Job-/Schrittgrenzen für die
    # continue-on-error-Klassifikation. So bleibt der Befehl auf einem
    # nackten Runner wahrhaftig: grün wird nur, was dort tatsächlich
    # gemessen werden kann – nie eine behauptete Deckung.
    if yaml is None:
        name_match = re.search(r"^name:\s*(.+?)\s*$", text, re.MULTILINE)
        name = name_match.group(1).strip().strip('"').strip("'") if name_match else path.stem
        jobs_match = re.search(r"^jobs:\s*$([\s\S]*)", text, re.MULTILINE)
        job_names = re.findall(r"^  ([A-Za-z0-9_-]+):\s*$", jobs_match.group(1), re.MULTILINE) if jobs_match else []
        missing_timeout = [job for job in job_names if not re.search(
            rf"^  {re.escape(job)}:[\s\S]*?(?=^  [A-Za-z0-9_-]+:|\Z)", text, re.MULTILINE
        ) or not re.search(
            rf"^  {re.escape(job)}:[\s\S]*?^    timeout-minutes:", text, re.MULTILINE)]
        data = {"name": name, "jobs": job_names,
                "on": {"schedule": True} if re.search(r"^\s+schedule:", text, re.MULTILINE) else {}}
        # Schlüssel nur bei einem echten Top-Level-Vertrag setzen. Zuvor wurde
        # auch bei Abwesenheit `permissions: None` eingetragen; die spätere
        # Schlüsselprüfung meldete dadurch ausgerechnet fehlende Permissions
        # fälschlich als vorhanden.
        if re.search(r"^permissions:\s*(?:#.*)?$", text, re.MULTILINE):
            data["permissions"] = {}
        data["_fallback_has_concurrency"] = fallback_has_concurrency(text)
    else:
        data = load(path)
        jobs = data.get("jobs") if isinstance(data.get("jobs"), dict) else {}
        missing_timeout = [name for name, job in jobs.items()
                           if isinstance(job, dict) and "timeout-minutes" not in job]
    jobs = data.get("jobs") if isinstance(data.get("jobs"), (dict, list)) else {}
    refs = [ref for ref in USES.findall(text) if not ref.startswith("./")]
    floating = [ref for ref in refs if not SHA.search(ref)]
    continue_count = count_continue_on_error(data, text)
    fallback_evidence = continue_on_error_evidence(data, text)
    return {
        "file": str(path.relative_to(ROOT)),
        "name": data.get("name", path.stem),
        "scheduled": has_schedule(data),
        "jobs": len(jobs),
        # Nur die granulare Mapping-Form ist ein belastbarer Least-Privilege-
        # Vertrag. `permissions: null`, `read-all` und `write-all` zählen nicht.
        "has_permissions": isinstance(data.get("permissions"), dict),
        "has_concurrency": workflow_has_concurrency(data),
        "missing_timeout_jobs": missing_timeout,
        "floating_action_refs": floating,
        "continue_on_error_count": continue_count,
        "continue_on_error_source_mentions": len(re.findall(r"continue-on-error:", text)),
        "continue_on_error_fallback_evidence": fallback_evidence,
    }


def build_report(rows: list[dict]) -> dict:
    names: dict[str, list[str]] = {}
    for row in rows:
        names.setdefault(str(row["name"]), []).append(row["file"])
    duplicates = {name: files for name, files in names.items() if len(files) > 1}
    scheduled = [r for r in rows if r["scheduled"]]
    return {
        "workflow_count": len(rows),
        "scheduled_count": len(scheduled),
        "missing_permissions": [r["file"] for r in rows if not r["has_permissions"]],
        "missing_concurrency": [r["file"] for r in rows if not r["has_concurrency"]],
        "missing_timeout": {r["file"]: r["missing_timeout_jobs"] for r in rows
                            if r["missing_timeout_jobs"]},
        "floating_actions": {r["file"]: r["floating_action_refs"] for r in rows
                             if r["floating_action_refs"]},
        "duplicate_names": duplicates,
        "continue_on_error_total": sum(r["continue_on_error_count"] for r in rows),
        "continue_on_error_source_mentions": sum(
            r.get("continue_on_error_source_mentions", r["continue_on_error_count"])
            for r in rows),
        "continue_on_error_unclassified": [
            {"file": r["file"], **item}
            for r in rows for item in r.get("continue_on_error_fallback_evidence", [])
            if item["signal"] == "unclassified"],
        "continue_on_error_fallback_signal_counts": {
            signal: sum(item["signal"] == signal
                        for r in rows for item in r.get("continue_on_error_fallback_evidence", []))
            for signal in ("step-result-consumer", "in-step-diagnostic",
                           "downstream-report-marker", "unclassified")
        },
        "workflows": rows,
    }


def print_text(report: dict) -> None:
    print("AUTOMATION PREMIUM AUDIT – read-only")
    print(f"Workflows: {report['workflow_count']}  |  geplant: {report['scheduled_count']}")
    print(f"Action-Refs ohne Commit-SHA: {sum(map(len, report['floating_actions'].values()))}")
    print(f"Jobs ohne Timeout: {sum(map(len, report['missing_timeout'].values()))}")
    print(f"Ohne explizite Permissions: {len(report['missing_permissions'])}")
    print(f"Ohne Concurrency-Vertrag: {len(report['missing_concurrency'])}")
    print(f"continue-on-error-Schritte (geparst): {report['continue_on_error_total']}"
          f"  | Texttreffer inkl. Kommentare: {report['continue_on_error_source_mentions']}")
    print("Fallback-Signale (strukturell, keine semantische Erfolgsgarantie): "
          + ", ".join(f"{key}={value}" for key, value in
                       report["continue_on_error_fallback_signal_counts"].items()))
    print(f"Ohne sichtbares Fallback-Signal: {len(report['continue_on_error_unclassified'])}")
    if report["duplicate_names"]:
        print("DUPLIKATE WORKFLOW-NAMEN:")
        for name, files in report["duplicate_names"].items():
            print(f"  - {name}: {', '.join(files)}")
    print("\nNächste Premium-Priorität:")
    if report["floating_actions"]:
        print("  1. ungepinnte Drittanbieter-Actions auf Commit-SHAs pinnen")
    else:
        print("  1. ✅ Drittanbieter-Actions sind auf Commit-SHAs gepinnt")
    if report["missing_timeout"] or report["missing_permissions"]:
        print("  2. fehlende Timeouts und explizite Least-Privilege-Permissions schließen")
    else:
        print("  2. ✅ alle Jobs haben Timeouts und alle Workflows explizite Permissions")
    if report["missing_concurrency"]:
        print("  3. Concurrency-Lücken der %d betroffenen Workflows prüfen; "
              "Event-Verluste durch pauschales Serialisieren vermeiden" %
              len(report["missing_concurrency"]))
    else:
        print("  3. ✅ alle Workflows haben einen Concurrency-Vertrag")
    if report["continue_on_error_unclassified"]:
        print("  4. %d continue-on-error-Schritte ohne erkennbares Fallback-Signal nachprüfen" %
              len(report["continue_on_error_unclassified"]))
    else:
        print("  4. ✅ alle %d continue-on-error-Schritte haben ein klassifiziertes Fallback-Signal"
              % report["continue_on_error_total"])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="maschinenlesbarer Bericht")
    parser.add_argument("--strict", action="store_true",
                        help="nicht erfolgreich bei doppelten Namen, fehlenden Timeouts/Permissions "
                             "fehlenden/ungültigen Concurrency-Verträgen oder unklassifizierten "
                             "continue-on-error-Schritten")
    args = parser.parse_args(argv)
    rows = [audit_file(path) for path in sorted(WORKFLOWS.glob("*.yml"))]
    report = build_report(rows)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print_text(report)
    if args.strict and (report["duplicate_names"] or report["missing_timeout"]
                        or report["missing_permissions"] or report["missing_concurrency"]
                        or report["continue_on_error_unclassified"]):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
