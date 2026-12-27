#!/usr/bin/env python3
"""Scan every changed external skill directory on a pull request (read-only)."""
from __future__ import annotations

import os
from pathlib import Path
import subprocess
import sys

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
        result = subprocess.run([
            'skillspector', 'scan', str(target), '--no-llm',
            '--fail-on-findings', '--fail-on-incomplete',
        ], check=False)
        if result.returncode:
            print(f'SkillSpector returned {result.returncode}: {target}', file=sys.stderr)
            failed = True
    return int(failed)


if __name__ == '__main__':
    sys.exit(main())
