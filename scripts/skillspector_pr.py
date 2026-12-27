#!/usr/bin/env python3
"""Scan every changed external skill directory on a pull request (read-only)."""
from __future__ import annotations

import json
import os
import re
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path('.claude/skills')


def changed_skills(base: str) -> list[Path]:
    diff = subprocess.check_output([
        'git', 'diff', '--name-only', '--diff-filter=ACMRT', '-z',
        f'{base}...HEAD', '--', str(ROOT),
    ])
    skills = set()
    for name in diff.split(b'\0'):
        if not name:
            continue
        path = Path(os.fsdecode(name))
        if len(path.parts) < 4 or path.parts[:2] != ('.claude', 'skills'):
            raise ValueError(f'Unexpected skill path: {path}')
        skill = ROOT / path.parts[2]
        # Existing ff-* skills belong to this repository. A newly introduced
        # ff-* directory must not bypass the external-skill scan by name alone.
        if skill.name.startswith('ff-'):
            existing = subprocess.run([
                'git', 'cat-file', '-e', f'{base}:{skill}/SKILL.md',
            ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
            if existing.returncode == 0:
                continue
        skills.add(skill)
    return sorted(skills)


def main() -> int:
    base = os.environ.get('SKILLSPECTOR_BASE_SHA', '')
    if len(base) != 40 or any(c not in '0123456789abcdef' for c in base):
        print('Missing or invalid base commit SHA', file=sys.stderr)
        return 2
    try:
        targets = changed_skills(base)
    except (OSError, subprocess.CalledProcessError, ValueError) as exc:
        print(f'Could not discover changed skills: {exc}', file=sys.stderr)
        return 2
    if not targets:
        print('No changed third-party skills.')
        return 0
    failed = False
    for target in targets:
        if target.is_symlink() or not target.is_dir() or not (target / 'SKILL.md').is_file():
            print(f'Incomplete or unsafe skill directory: {target}', file=sys.stderr)
            failed = True
            continue
        print(f'Scanning {target}', flush=True)
        with tempfile.TemporaryDirectory() as tmp:
            report = Path(tmp) / 'report.json'
            command = [
                'skillspector', 'scan', str(target), '--no-llm',
                '--fail-on-findings', '--fail-on-incomplete',
                '--format', 'json', '--output', str(report),
            ]
            if target == ROOT / 'skill-inspector':
                command += ['--baseline', 'tools/skillspector/skill-inspector-baseline.yaml']
            result = subprocess.run(command, check=False)
            if report.is_file():
                data = json.loads(report.read_text())
                risk = data.get('risk_assessment', {})
                issues = data.get('issues', [])
                # Only bounded numeric evidence in GitHub annotations; never
                # interpolate untrusted skill text into workflow commands.
                ids = sorted({str(issue.get('id')) for issue in issues
                              if isinstance(issue, dict) and
                              re.fullmatch(r'[A-Za-z0-9_-]{1,32}', str(issue.get('id', '')))})
                score = risk.get('score')
                if not isinstance(score, int):
                    raise ValueError('Invalid SkillSpector risk score')
                completeness = data.get('analysis_completeness', {})
                flags = [(key, value) for key, value in completeness.items()
                         if isinstance(value, (bool, int))]
                gaps = completeness.get('ledger_exceptions', [])
                gap_codes = [str(gap.get('reason_code', 'unknown'))
                             for gap in gaps[:12] if isinstance(gap, dict)]
                gap_codes = [code for code in gap_codes
                             if re.fullmatch(r'[A-Za-z0-9_-]{1,64}', code)]
                print(f'::notice title=SkillSpector::score {score}, '
                      f'issues {len(issues)}, rules {",".join(ids[:12])}, '
                      f'flags {str(flags[:16])[:400]}, gaps {",".join(gap_codes)}, '
                      f'execution {data.get("execution_successful")}')
                for gap in gaps[:5]:
                    parser = gap.get('parser_diagnostic') or {}
                    detail = (f'{gap.get("reason_code")} {gap.get("path")}:'
                              f'{gap.get("start_line")} {gap.get("message")}; '
                              f'parser lines {parser.get("start_line")}-{parser.get("end_line")}')
                    detail = detail[:350].replace('%', '%25').replace('\r', '%0D').replace('\n', '%0A')
                    print(f'::notice title=SkillSpector coverage::{detail}')
                for issue in issues[:20]:
                    location = issue.get('location', {})
                    detail = (f'{issue.get("id")} {issue.get("severity")} '
                              f'{location.get("file")}:{location.get("start_line")} '
                              f'{issue.get("finding")}')
                    # GitHub workflow commands are a control channel: escape
                    # untrusted scanner text before emitting an annotation.
                    detail = detail[:300].replace('%', '%25').replace('\r', '%0D').replace('\n', '%0A')
                    print(f'::notice title=SkillSpector finding::{detail}')
            if result.returncode:
                print(f'SkillSpector returned {result.returncode}: {target}', file=sys.stderr)
                failed = True
    return int(failed)


if __name__ == '__main__':
    sys.exit(main())
