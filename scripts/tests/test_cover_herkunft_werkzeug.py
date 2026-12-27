"""Regressionstest: Cover-Herkunft meldet Werkzeugausfälle als Werkzeugausfall.

Befund vom 27.12.2026 (`.github`-Lauf 52135394445): Das selbst gebaute
Pillow-Wheel bindet `libraqm.so.0` dynamisch; in den Laufzeit-Jobs fehlt die
Bibliothek, `import PIL` warf `ImportError`. Der Selbsttest ließ die Ausnahme
als Traceback durchlaufen und endete mit **Exit 1** – und 1 heißt in diesem
Werkzeug „Inhaltsbefund". Auf dem Schirm stand damit ein Cover-Befund, obwohl
das Werkzeug nie gelaufen war; die zugehörige `::error::`-Annotation fehlte,
die Ursache stand nur im Job-Log.

Festschreibung: Ausnahme und abgebrochener Start sind **Exit 2**
(Werkzeugfehler, C33/C38), mit Annotation und Umgebungszeile. Ein sauberer
Ausstieg (`SystemExit` ohne Code) bleibt unangetastet.
"""

import contextlib
import io
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import ki_cover_herkunft  # noqa: E402  (Pfadaufbau muss davor stehen)


class WerkzeugabbruchTest(unittest.TestCase):
    def _still(self):
        return contextlib.redirect_stdout(io.StringIO()), \
            contextlib.redirect_stderr(io.StringIO())

    def test_ausnahme_wird_werkzeugfehler_mit_annotation(self):
        """Ein ImportError ist Exit 2 mit `::error::` – nie Exit 1."""
        aus, err = self._still()
        original = ki_cover_herkunft.selbsttest
        try:
            def kaputt():
                raise ImportError(
                    "libraqm.so.0: cannot open shared object file")

            ki_cover_herkunft.selbsttest = kaputt
            with aus as stdout, err as stderr:
                code = ki_cover_herkunft.main(["--selftest"])
        finally:
            ki_cover_herkunft.selbsttest = original

        self.assertEqual(code, 2, "Werkzeugausfall muss Exit 2 sein")
        ausgabe = stdout.getvalue() + stderr.getvalue()
        self.assertIn("::error title=Cover-Herkunft (Werkzeug)", ausgabe)
        self.assertIn("libraqm.so.0", ausgabe)
        self.assertIn("Umgebung:", ausgabe, "Umgebung fehlt – Diagnose blind")
        self.assertIn("Python", ausgabe)

    def test_abgebrochener_start_wird_werkzeugfehler(self):
        """`sys.exit("FEHLER: …")` aus einem Modul (kein Pillow) ist Exit 2."""
        aus, err = self._still()
        original = ki_cover_herkunft.selbsttest
        try:
            def ohne_pillow():
                sys.exit("FEHLER: pillow nicht installiert –  pip install pillow")

            ki_cover_herkunft.selbsttest = ohne_pillow
            with aus as stdout, err as stderr:
                code = ki_cover_herkunft.main(["--selftest"])
        finally:
            ki_cover_herkunft.selbsttest = original

        self.assertEqual(code, 2)
        ausgabe = stdout.getvalue() + stderr.getvalue()
        self.assertIn("Selbsttest abgebrochen", ausgabe)
        self.assertIn("pillow nicht installiert", ausgabe)
        self.assertIn("Umgebung:", ausgabe)

    def test_sauberer_ausstieg_bleibt_sauber(self):
        """`SystemExit` ohne Code ist kein Werkzeugfehler und wird durchgereicht."""
        original = ki_cover_herkunft.selbsttest
        try:
            def sauber():
                raise SystemExit()

            ki_cover_herkunft.selbsttest = sauber
            with self.assertRaises(SystemExit):
                with contextlib.redirect_stdout(io.StringIO()):
                    ki_cover_herkunft.main(["--selftest"])
        finally:
            ki_cover_herkunft.selbsttest = original


if __name__ == "__main__":
    unittest.main()
