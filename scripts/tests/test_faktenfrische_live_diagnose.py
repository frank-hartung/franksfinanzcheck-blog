"""Schreibfreie Live-Diagnose: Status, Abschaltung und Fehlertransport."""
import sys
import unittest
from pathlib import Path
from unittest.mock import patch
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import faktenfrische_live_diagnose as diag


class DiagnoseTest(unittest.TestCase):
    def test_beide_transportwege_und_alle_anbieter(self):
        hit = {'url': diag.URL, 'auszug': 'Quelle'}
        with patch.object(diag.ff, 'sammle_web', return_value=(hit, None)), \
             patch.object(diag.ff, 'verfuegbare_anbieter', return_value=['gemini', 'groq']), \
             patch.object(diag.ff, 'claude_fachpruefung', side_effect=[([], [], 'geprüft (gemini:m)'), ([], [], 'Fehler: groq/m: HTTP 401')]):
            result, rc = diag.diagnose({})
        self.assertEqual(result, [('leser', 'ok'), ('jina', 'ok'), ('gemini', 'ok'), ('groq', 'HTTP 401')])
        self.assertEqual(rc, 1)

    def test_fehler_und_inhalt_werden_nicht_ausgegeben(self):
        with patch.object(diag.ff, 'sammle_web', side_effect=RuntimeError('secret')), \
             patch.object(diag.ff, 'verfuegbare_anbieter', return_value=['gemini']), \
             patch.object(diag.ff, 'claude_fachpruefung', side_effect=RuntimeError('secret')):
            result, rc = diag.diagnose({})
        self.assertEqual(result, [('leser', 'ok'), ('jina', 'fehlgeschlagen'), ('gemini', 'fehlgeschlagen')])
        self.assertEqual(rc, 1)
        self.assertNotIn('secret', str(result))

    def test_keine_anbieter_und_jina_401_sind_rot(self):
        with patch.object(diag.ff, 'sammle_web', return_value=(None, 'Jina HTTP Error 401: Unauthorized')), \
             patch.object(diag.ff, 'verfuegbare_anbieter', return_value=[]):
            result, rc = diag.diagnose({})
        self.assertEqual(result, [('leser', 'ok'), ('jina', 'HTTP 401'), ('modell', 'kein-anbieter-konfiguriert')])
        self.assertEqual(rc, 1)

    def test_ungueltige_oder_verworfene_antwort_ist_nicht_erfolg(self):
        with patch.object(diag.ff, 'sammle_web', return_value=({'url': diag.URL, 'auszug': 'Text'}, None)), \
             patch.object(diag.ff, 'verfuegbare_anbieter', return_value=['gemini']), \
             patch.object(diag.ff, 'claude_fachpruefung', return_value=([], [], 'geprüft (gemini:m); 1 Befund verworfen')):
            self.assertEqual(diag.diagnose({})[1], 1)

    def test_workflow_diagnose_trennt_schreibenden_job(self):
        workflow = yaml.load((Path(__file__).resolve().parents[2] / '.github/workflows/faktenfrische.yml').read_text(), Loader=yaml.BaseLoader)
        self.assertEqual(workflow['jobs']['diagnose']['permissions'], {'contents': 'read'})
        self.assertIn('inputs.diagnose', workflow['jobs']['diagnose']['if'])
        self.assertIn('!inputs.diagnose', workflow['jobs']['recherche']['if'])
        self.assertIn('set -o pipefail', workflow['jobs']['diagnose']['steps'][-1]['run'])


if __name__ == '__main__':
    unittest.main()
