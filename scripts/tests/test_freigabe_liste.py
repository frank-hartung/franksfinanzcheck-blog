"""Die historische Checkliste darf keine KI-Fristfreigabe behaupten."""
import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from scripts import freigabe_liste as liste


class HistorischeFreigabeliste(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root = Path(self.tmp.name)
        self.register = root / "register.yaml"
        self.provenienz = root / "provenienz.json"
        self.state = root / "state.json"
        self.provenienz.write_text('{"ungeklaert_erstmals": {}}', encoding="utf-8")
        self.patches = [
            mock.patch.object(liste, "KI_KENNZEICHNUNG", self.register),
            mock.patch.object(liste, "PROVENIENZ_STATE", self.provenienz),
            mock.patch.object(liste, "FREIGABE_STATE", self.state, create=True),
        ]
        for patcher in self.patches:
            patcher.start()
            self.addCleanup(patcher.stop)

    def test_leeres_register_ist_keine_freigabe(self):
        self.register.write_text("menschlich: []\n", encoding="utf-8")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(liste.main(["--liste"]), 0)
        self.assertIn("Keine Einträge", out.getvalue())
        self.assertIn("kein Herkunftsnachweis und keine Freigabe", out.getvalue())

    def test_menschliche_eintraege_werden_nur_angezeigt(self):
        self.register.write_text("menschlich:\n  - artikel\n", encoding="utf-8")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(liste.main(["--liste"]), 0)
        self.assertIn("artikel", out.getvalue())
        self.assertFalse(self.state.exists())

    def test_fehlerhaftes_register_ist_nicht_leer(self):
        self.register.write_text("menschlich: falsches-format\n", encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(liste.main(["--liste"]), 2)

    def test_alte_freigabe_und_abhaken_sind_auch_bei_geticktem_state_gesperrt(self):
        self.register.write_text("menschlich:\n  - artikel\n", encoding="utf-8")
        ursprung = json.dumps({"getickt": {"artikel": True}})
        self.state.write_text(ursprung, encoding="utf-8")
        for args in (["--freigabe"], ["--abhaken", "artikel"]):
            with self.subTest(args=args), contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(liste.main(args), 1)
                self.assertIn("KI-TRANSPARENZ-ABNAHME.md", out.getvalue())
                self.assertNotIn("Unterschrift:", out.getvalue())
                self.assertEqual(self.state.read_text(encoding="utf-8"), ursprung)


if __name__ == "__main__":
    unittest.main()
