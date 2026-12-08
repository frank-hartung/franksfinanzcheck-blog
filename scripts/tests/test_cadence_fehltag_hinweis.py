"""Vergangene Fehltage dürfen weder schöngerechnet noch rückdatiert werden."""
import datetime as dt
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from scripts import cadence_guard as cadence


class FehltagHinweisTest(unittest.TestCase):
    def test_report_benennt_defizit_ohne_rueckdatierungsaufforderung(self):
        tag = dt.date(2026, 12, 7)
        with tempfile.TemporaryDirectory() as temp:
            report = Path(temp) / 'report.md'
            with (mock.patch.object(cadence, 'REPORT_PATH', str(report)),
                  mock.patch.object(cadence, 'load_posts', return_value=[]),
                  mock.patch.object(cadence, 'defizit_im_fenster', return_value=[(tag, 0)])):
                cadence.write_report([], [], [(tag, 0)], [], [], 2, 3)
            text = report.read_text(encoding='utf-8')
        self.assertIn('2026-12-07', text)
        self.assertIn('--check` Exit 1', text)
        self.assertIn('vergangener Tag nicht nachholbar', text)
        self.assertNotIn('Nachlieferung nötig', text)

    def test_fenster_schliesst_laufenden_tag_aus(self):
        heute = dt.date(2026, 12, 9)
        unter = cadence.find_violations([], 2, 3, heute=heute)[2]
        self.assertNotIn(heute, [tag for tag, _ in unter])
        self.assertIn((dt.date(2026, 12, 7), 0), unter)


if __name__ == '__main__':
    unittest.main()
