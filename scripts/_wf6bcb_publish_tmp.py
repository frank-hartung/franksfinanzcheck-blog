#!/usr/bin/env python3
# TEMPORÄR: publiziert die Diagnose als Issue-Kommentar (WF-6BCB).
from __future__ import annotations

import json
import os
import pathlib
import subprocess
import sys


def main() -> int:
    report = pathlib.Path(sys.argv[1])
    issue = sys.argv[2]
    repo = os.environ["GITHUB_REPOSITORY"]
    text = report.read_text(encoding="utf-8", errors="replace") if report.exists() else "KEINE DIAGNOSE-DATEI"
    header = (f"Lauf {os.environ.get('GITHUB_RUN_ID', '?')} · Branch "
              f"{os.environ.get('GITHUB_REF_NAME', '?')} · Attempt "
              f"{os.environ.get('GITHUB_RUN_ATTEMPT', '?')}\n\n")
    budget = 60000 - len(header)
    if len(text) > budget:
        text = text[: budget // 2] + "\n\n…gekürzt…\n\n" + text[-budget // 2:]
    body = "<!-- temp-diagnose: WF-6BCB -->\n\n" + header + text
    payload = json.dumps({"body": body}).encode("utf-8")
    proc = subprocess.run(
        ["gh", "api", "-X", "POST", f"repos/{repo}/issues/{issue}/comments", "--input", "-"],
        input=payload.decode("utf-8"), capture_output=True, text=True, timeout=120,
    )
    print(proc.stdout[-500:] or proc.stderr[-2000:])
    return proc.returncode


if __name__ == "__main__":
    raise SystemExit(main())
