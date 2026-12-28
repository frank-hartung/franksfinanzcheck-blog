"""The PR gate must never claim success when discovery or scanning fails."""
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from scripts import skillspector_pr as gate


class SkillSpectorPRTest(unittest.TestCase):
    def test_discovery_includes_entire_changed_external_skill(self):
        paths = (b'.claude/skills/vendor/SKILL.md\0'
                 b'.claude/skills/vendor/scripts/check.py\0'
                 b'.claude/skills/ff-pruefen/SKILL.md\0')
        with patch.object(gate.subprocess, 'check_output', return_value=paths), \
             patch.object(gate.subprocess, 'run', return_value=type('Result', (), {'returncode': 0})()):
            self.assertEqual(gate.changed_skills('a' * 40), [Path('.claude/skills/vendor')])

    def test_new_ff_skill_cannot_bypass_scan(self):
        with patch.object(gate.subprocess, 'check_output', return_value=b'.claude/skills/ff-new/SKILL.md\0'), \
             patch.object(gate.subprocess, 'run', return_value=type('Result', (), {'returncode': 1})()):
            self.assertEqual(gate.changed_skills('a' * 40), [Path('.claude/skills/ff-new')])

    def test_missing_manifest_fails_without_running_scanner(self):
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(gate, 'changed_skills', return_value=[Path(directory)]), \
                 patch.object(gate.subprocess, 'run') as scan, \
                 patch.dict(os.environ, SKILLSPECTOR_BASE_SHA='a' * 40):
                self.assertEqual(gate.main(), 1)
                scan.assert_not_called()

    def test_nonzero_scan_fails(self):
        with tempfile.TemporaryDirectory() as directory:
            (Path(directory) / 'SKILL.md').write_text('---\nname: demo\n---\n')
            with patch.object(gate, 'changed_skills', return_value=[Path(directory)]), \
                 patch.object(gate.subprocess, 'run', return_value=type('Result', (), {'returncode': 1})()) as scan, \
                 patch.dict(os.environ, SKILLSPECTOR_BASE_SHA='a' * 40):
                self.assertEqual(gate.main(), 1)
                self.assertIn('--no-llm', scan.call_args.args[0])
                self.assertIn('--fail-on-incomplete', scan.call_args.args[0])

    def test_missing_base_fails_closed(self):
        with patch.dict(os.environ, SKILLSPECTOR_BASE_SHA=''):
            self.assertEqual(gate.main(), 2)


if __name__ == '__main__':
    unittest.main()
