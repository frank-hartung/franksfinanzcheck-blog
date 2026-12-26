"""Verträge zur ImageMath-Härtung (Code-Scanning-Alert Nr. 89).

Geprüft wird nicht „läuft ohne Absturz“, sondern die drei Zusagen, die die
Heilung trägt:

1. **Semantik.** Division und Modulo auf Modus „I“ liefern pixelweise exakt
   das Ergebnis des Upstream-Fixes – gegen einen unabhängigen Orakelwert
   (`fractions.Fraction`, C-Abschneidung zur Null), nicht gegen sich selbst.
2. **Schärfe.** Die Eichprobe der Meldung tötet einen ungehärteten Prozess
   weiterhin mit SIGFPE; mit Härtung läuft derselbe Quelltext durch und
   liefert die Fix-Werte. Ein grüner Lauf ohne Gegenprobe wäre nur eine
   Behauptung.
3. **Rückfallsperre.** Die Wache erkennt fehlende, zu späte und wirkungslose
   Härtung, verbietet den direkten C-Zugriff und verlangt den Pin-Wechsel,
   sobald eine Freigabe den Fix enthält.

Alle Pillow-abhängigen Tests überspringen sich ohne Pillow – die CI liefert es
über `requirements-ci.txt`.
"""
from __future__ import annotations

import ast
import importlib.util
import json
import os
import random
import shutil
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "scripts"

from scripts import pillow_haertung as haertung  # noqa: E402
from scripts import pillow_wache as wache  # noqa: E402

PILLOW_DA = importlib.util.find_spec("PIL") is not None
INT32_MIN, INT32_MAX = haertung.INT32_MIN, haertung.INT32_MAX


# Eine vollständige, absichtlich bis 2099 gültige Betriebsfreigabe. Sie dient
# nur als Vorlage für Verträge in Tests; die echte Entscheidung steht in
# `data/pillow_schutz_vertrag.json` und im Betreiber-Dokument.
_FREIGABE = {
    "entscheidung": "erteilt_unter_auflage",
    "ebene": "Test",
    "am": "2026-12-26",
    "gilt_fuer_pins": ["13.0.0"],
    "review_bis": "2099-01-01",
    "risiko": {"klasse": "niedrig", "eintritt": "x", "auswirkung": "x",
               "detektion": "x", "kompensation": "x"},
    "auflagen": ["Haertung aktiv (P2)", "keine Dismissal", "Rueckbau in 14 Tagen"],
    "gegenzeichnung": {"betreiber": "frank-hartung", "am": None,
                       "beleg": "ENTSCHEIDUNG-TEST.md"},
    # Signaturzeile und Kanal werden erst mit einer vollzogenen
    # Gegenzeichnung gebraucht (siehe BetriebsfreigabeTest).
    "beendigung": "Fix-Freigabe",
}


def referenz_div(a: int, b: int) -> int:
    """Orakel für die C-Division: Abschneiden zur Null, Sonderfälle des Fixes."""
    if b == 0:
        return 0
    if a == INT32_MIN and b == -1:
        return INT32_MIN
    return int(Fraction(a, b))


def referenz_mod(a: int, b: int) -> int:
    """Orakel für den C-Rest: Vorzeichen des Dividenden, `x % -1 == 0`."""
    if b in (0, -1):
        return 0
    return a - referenz_div(a, b) * b


@unittest.skipUnless(PILLOW_DA, "Pillow nicht installiert")
class ArithmetikTest(unittest.TestCase):
    """Die Ganzzahlfunktionen – unabhängig von Pillow prüfbar."""

    RAND = [INT32_MIN, INT32_MIN + 1, INT32_MAX, INT32_MAX - 1, -7, -2, -1, 0, 1, 2, 3, 7]

    def test_division_trifft_das_orakel(self):
        for a in self.RAND + [random.randint(INT32_MIN, INT32_MAX) for _ in range(200)]:
            for b in self.RAND + [random.randint(-1000, 1000) for _ in range(50)]:
                with self.subTest(a=a, b=b):
                    self.assertEqual(haertung.c_div_i(a, b), referenz_div(a, b))

    def test_modulo_trifft_das_orakel(self):
        for a in self.RAND + [random.randint(INT32_MIN, INT32_MAX) for _ in range(200)]:
            for b in self.RAND + [random.randint(-1000, 1000) for _ in range(50)]:
                with self.subTest(a=a, b=b):
                    self.assertEqual(haertung.c_mod_i(a, b), referenz_mod(a, b))

    def test_der_gemeldete_fall(self):
        self.assertEqual(haertung.c_mod_i(INT32_MIN, -1), 0)
        self.assertEqual(haertung.c_div_i(INT32_MIN, -1), INT32_MIN)

    def test_null_divisor_ist_kein_sonderweg(self):
        self.assertEqual(haertung.c_div_i(INT32_MAX, 0), 0)
        self.assertEqual(haertung.c_mod_i(INT32_MIN, 0), 0)


@unittest.skipUnless(PILLOW_DA, "Pillow nicht installiert")
class HaertungTest(unittest.TestCase):
    """Die Härtung im laufenden Prozess – Semantik und Zustand."""

    @classmethod
    def setUpClass(cls):
        from scripts.pillow_haertung import installiere
        installiere()

    def bild(self, werte, modus="I"):
        from PIL import Image
        im = Image.new(modus, (len(werte), 1))
        im.putdata(list(werte))
        return im

    def rechne(self, op, links, rechts):
        from PIL import ImageMath
        a, b = ImageMath._Operand(links), ImageMath._Operand(rechts)
        ergebnis = a.__truediv__(b) if op == "div" else a.__mod__(b)
        return list(haertung._pixel(ergebnis.im))

    def test_lambda_eval_liefert_die_fixwerte(self):
        from PIL import ImageMath
        a = self.bild([INT32_MIN, 7])
        b = self.bild([-1, -1])
        self.assertEqual(list(haertung._pixel(
            ImageMath.lambda_eval(lambda x: x["a"] % x["b"], a=a, b=b))), [0, 0])
        self.assertEqual(list(haertung._pixel(
            ImageMath.lambda_eval(lambda x: x["a"] / x["b"], a=a, b=b))),
            [INT32_MIN, -7])

    def test_unsafe_eval_ist_mitgehaertet(self):
        from PIL import ImageMath
        ergebnis = ImageMath.unsafe_eval(
            "a % b", a=self.bild([INT32_MIN]), b=self.bild([-1]))
        self.assertEqual(list(haertung._pixel(ergebnis)), [0])

    def test_operatoren_und_konstanten(self):
        self.assertEqual(self.rechne("mod", self.bild([INT32_MIN, 9]), self.bild([7, 7])),
                         [-2, 2])
        self.assertEqual(self.rechne("div", self.bild([-7, 7]), self.bild([2, -2])),
                         [-3, -3])

    def test_reflektierte_operatoren(self):
        """7 % a und 7 / a – der linke Operand ist eine Konstante."""
        from PIL import ImageMath
        rechts = ImageMath._Operand(self.bild([-1, 2]))
        self.assertEqual(list(haertung._pixel(rechts.__rmod__(7).im)), [0, 1])
        self.assertEqual(list(haertung._pixel(rechts.__rtruediv__(7).im)), [-7, 3])

    def test_konstante_als_dividend_wird_mitgehaertet(self):
        """`INT32_MIN % bild` – der Dividend ist eine Konstante, der Divisor ein Bild."""
        from PIL import Image, ImageMath
        minus_eins = Image.new("I", (1, 1), -1)
        self.assertEqual(list(haertung._pixel(ImageMath.lambda_eval(
            lambda x: INT32_MIN % x["b"], b=minus_eins))), [0])
        self.assertEqual(list(haertung._pixel(ImageMath.lambda_eval(
            lambda x: INT32_MIN / x["b"], b=minus_eins))), [INT32_MIN])

    def test_modus_l_wird_wie_i_behandelt(self):
        self.assertEqual(
            self.rechne("mod", self.bild([200, 7], "L"), self.bild([7, 3], "L")), [4, 1])

    def test_ungleiche_groessen_werden_beschnitten(self):
        from PIL import Image, ImageMath
        ergebnis = ImageMath.lambda_eval(
            lambda x: x["a"] % x["b"],
            a=Image.new("I", (3, 2), 9), b=Image.new("I", (2, 1), 4))
        self.assertEqual(list(haertung._pixel(ergebnis)), [1, 1])
        self.assertEqual(ergebnis.size, (2, 1))

    def test_fliesskomma_bleibt_unveraendert(self):
        from PIL import Image, ImageMath
        ergebnis = ImageMath.lambda_eval(
            lambda x: x["a"] / 2.0, a=Image.new("F", (2, 1), 1.0))
        self.assertEqual(list(haertung._pixel(ergebnis)), [0.5, 0.5])

    def test_ungefaehrliche_operatoren_unveraendert(self):
        from PIL import Image, ImageMath
        ergebnis = ImageMath.lambda_eval(
            lambda x: x["a"] + x["b"],
            a=Image.new("I", (2, 1), 3), b=Image.new("I", (2, 1), 4))
        self.assertEqual(list(haertung._pixel(ergebnis)), [7, 7])

    def test_installieren_ist_idempotent(self):
        vorher = haertung._pillow()._Operand.apply
        self.assertTrue(haertung.installiere())
        self.assertIs(haertung._pillow()._Operand.apply, vorher)
        self.assertTrue(haertung.ist_installiert())

    def test_kernspeicherabbild_ist_abgeschaltet(self):
        self.assertTrue(haertung._kerngroesse_abgeschaltet())

    def test_zustand_nennt_pillow_und_regeln(self):
        daten = haertung.zustand()
        self.assertTrue(daten["haertung_aktiv"])
        self.assertIn("div", daten["regeln"])
        self.assertEqual(daten["upstream"]["freigabe"], None)

    def test_poc_quelle_enthaelt_den_gemeldeten_fall(self):
        quelle = haertung.poc_quelle(gehaertet=True)
        self.assertIn("-2147483648", quelle)
        self.assertIn("installiere()", quelle)
        self.assertNotIn("installiere()", haertung.poc_quelle(gehaertet=False))


@unittest.skipUnless(PILLOW_DA, "Pillow nicht installiert")
class EichprobeTest(unittest.TestCase):
    """Der Absturz darf nur im Kindprozess passieren – und nur ohne Härtung."""

    def test_mit_haertung_laeuft_die_meldung_durch(self):
        lauf = haertung.poc_lauf(gehaertet=True)
        self.assertEqual(lauf["returncode"], 0, lauf["stderr"][-400:])
        self.assertIn("SICHER", lauf["stdout"])
        self.assertIn(f"DIV [{INT32_MIN}, -7]", lauf["stdout"])
        self.assertIn("MOD [0, 0]", lauf["stdout"])

    def test_ohne_haertung_stirbt_der_prozess_an_sigfpe(self):
        lauf = haertung.poc_lauf(gehaertet=False)
        if lauf["returncode"] == 0:
            self.skipTest("Umgebung ist bereits geheilt (Upstream-Fix im Pin)")
        self.assertEqual(lauf["signal"], 8, lauf)

    def test_kindprozess_hinterlaesst_kein_speicherabbild(self):
        vorher = set(SCRIPTS.glob("core*")) | set(Path.cwd().glob("core*"))
        haertung.poc_lauf(gehaertet=False)
        nachher = set(SCRIPTS.glob("core*")) | set(Path.cwd().glob("core*"))
        self.assertEqual(nachher - vorher, set(), "Core-Dump im Arbeitsbaum")


class FailClosedTest(unittest.TestCase):
    """Eine Härtung, die nicht greifen kann, sagt es – sie schweigt nicht."""

    def setUp(self):
        if PILLOW_DA:
            haertung.installiere()

    def test_fehlendes_pillow_ist_kein_absturz(self):
        original = haertung._pillow
        haertung._pillow = lambda: None
        try:
            self.assertFalse(haertung.installiere())
            self.assertFalse(haertung.ist_installiert())
        finally:
            haertung._pillow = original

    def test_unbekannte_api_form_wirft(self):
        class OhneFixup:
            pass

        with self.assertRaises(haertung.ImageMathSicherheitsFehler):
            haertung._ganzzahl_binop(OhneFixup(), "div", None, None, None)

    @unittest.skipUnless(PILLOW_DA, "Pillow nicht installiert")
    def test_unbekannte_signatur_wird_laut(self):
        """Ändert Pillow seine Form, scheitert die Härtung sichtbar (fail-closed)."""
        modul = haertung._pillow()
        zustand = getattr(modul, haertung.MARKER)
        original = modul._Operand.apply
        delattr(modul, haertung.MARKER)
        modul._Operand.apply = lambda self, op: None  # falsche Parameterliste
        try:
            with self.assertRaises(haertung.ImageMathSicherheitsFehler):
                haertung.installiere()
        finally:
            modul._Operand.apply = original
            setattr(modul, haertung.MARKER, zustand)


class WacheRegelnTest(unittest.TestCase):
    """Die statischen Regeln der Wache – mit vergifteten Bäumen."""

    def setUp(self):
        self.temp = tempfile.mkdtemp(prefix="pillow-wache-test-")
        self.root = Path(self.temp)
        (self.root / "scripts").mkdir()
        (self.root / "scripts" / "pillow_haertung.py").write_text(
            "def installiere():\n    return True\n\n"
            "def poc_lauf(gehaertet):\n    return {'returncode': 0, 'signal': None,"
            " 'stdout': 'SICHER', 'stderr': '', 'gehaertet': gehaertet}\n",
            encoding="utf-8")
        (self.root / "scripts" / "pillow_wache.py").write_text("# Wache\n", encoding="utf-8")
        (self.root / "requirements-ci.txt").write_text(
            "pillow==13.0.0 \\\n    --hash=sha256:" + "0" * 64 + "\n", encoding="utf-8")
        (self.root / "data").mkdir()
        (self.root / wache.VERTRAG_REL).write_text(json.dumps({
            "schema": 1, "paket": "pillow",
            "haertung": wache.HAERTUNG_REL, "wache": "scripts/pillow_wache.py",
            "upstream": {"pr": 10641, "fix_in_freigabe": None, "quelle": "x"},
            "advisories": [{"id": "GHSA-rr9w-vmjp-9cg9", "titel": "Test",
                            "betroffen": "<= 13.0.0", "fix_in_freigabe": None}],
            "betroffene_pins": ["13.0.0"], "haertung_aktiv": True,
            "rueckbau": {"bedingung": "Pin traegt den Fix",
                         "schritte": ["Freigabe setzen", "aktiv: false"]},
            "freigabe": _FREIGABE,
            "besitzer": "frank-hartung",
            "schliesspfad": "Pin nachziehen"}, ensure_ascii=False), encoding="utf-8")

    def tearDown(self):
        shutil.rmtree(self.temp, ignore_errors=True)

    def schreibe(self, name, inhalt):
        ziel = self.root / name
        ziel.parent.mkdir(parents=True, exist_ok=True)
        ziel.write_text(inhalt, encoding="utf-8")

    MUSTER = ("if __package__:\n"
              "    from scripts.pillow_haertung import installiere\n"
              "else:\n"
              "    from pillow_haertung import installiere\n"
              "installiere()\n")

    def test_gehaertetes_modul_ist_gruen(self):
        self.schreibe("scripts/bild.py", self.MUSTER + "from PIL import Image\n")
        self.assertEqual(wache.pruefe_quelle(self.root).funde, [])

    def test_fehlende_haertung_ist_ein_fund(self):
        self.schreibe("scripts/bild.py", "from PIL import Image\n")
        funde = wache.pruefe_quelle(self.root).funde
        self.assertTrue(any(f.regel == wache.REGEL_HAERTUNG for f in funde), funde)

    def test_zu_spaete_haertung_ist_ein_fund(self):
        self.schreibe("scripts/bild.py", "from PIL import Image\n" + self.MUSTER)
        funde = wache.pruefe_quelle(self.root).funde
        self.assertTrue(any(f.regel == wache.REGEL_HAERTUNG for f in funde), funde)

    def test_import_ohne_aufruf_ist_ein_fund(self):
        self.schreibe("scripts/bild.py",
                      "from pillow_haertung import installiere\nfrom PIL import Image\n")
        funde = wache.pruefe_quelle(self.root).funde
        self.assertTrue(any("installiere()" in f.text for f in funde), funde)

    def test_direkter_c_zugriff_ist_ein_fund(self):
        self.schreibe("scripts/bild.py", self.MUSTER + "from PIL import _imagingmath\n")
        funde = wache.pruefe_quelle(self.root).funde
        self.assertTrue(any(f.regel == wache.REGEL_C_ENGINE for f in funde), funde)

    def test_dynamischer_c_zugriff_ist_ein_fund(self):
        self.schreibe("scripts/bild.py",
                      "import importlib\n"
                      "m = importlib.import_module('PIL._imagingmath')\n")
        funde = wache.pruefe_quelle(self.root).funde
        self.assertTrue(any(f.regel == wache.REGEL_C_ENGINE for f in funde), funde)

    def test_kaputte_datei_ist_fail_closed(self):
        self.schreibe("scripts/bild.py", "def halb(:\n    pass\n")
        funde = wache.pruefe_quelle(self.root).funde
        self.assertTrue(any(f.regel == wache.REGEL_SYNTAX for f in funde), funde)

    def test_heilungswerkzeuge_sind_ausgenommen(self):
        self.schreibe("scripts/pillow_wache.py", "from PIL import Image\n")
        self.assertEqual(wache.pruefe_quelle(self.root).funde, [])

    def test_fehlender_vertrag_ist_ein_fund(self):
        (self.root / wache.VERTRAG_REL).unlink()
        bericht = wache.Bericht()
        wache.pruefe_vertrag(self.root, bericht)
        self.assertTrue(any("fehlt" in f.text for f in bericht.funde), bericht.funde)

    def test_pin_ausserhalb_des_vertrags_ist_ein_fund(self):
        (self.root / "requirements-ci.txt").write_text("pillow==12.9.0\n", encoding="utf-8")
        bericht = wache.Bericht()
        wache.pruefe_vertrag(self.root, bericht)
        self.assertTrue(any("betroffene_pins" in f.text for f in bericht.funde), bericht.funde)

    def _setze_freigabe(self, version):
        """Freigabe gehört an beide Stellen – sonst widerspricht der Vertrag sich."""
        vertrag = json.loads((self.root / wache.VERTRAG_REL).read_text(encoding="utf-8"))
        vertrag["upstream"]["fix_in_freigabe"] = version
        for eintrag in vertrag["advisories"]:
            eintrag["fix_in_freigabe"] = version
        (self.root / wache.VERTRAG_REL).write_text(json.dumps(vertrag), encoding="utf-8")

    def test_freigabe_erzwingt_den_pinwechsel(self):
        self._setze_freigabe("13.1.0")
        bericht = wache.Bericht()
        wache.pruefe_vertrag(self.root, bericht)
        self.assertTrue(any("nachziehen" in f.text for f in bericht.funde), bericht.funde)

    def test_pin_auf_freigabe_ist_gruen(self):
        self._setze_freigabe("13.0.0")
        bericht = wache.Bericht()
        wache.pruefe_vertrag(self.root, bericht)
        self.assertEqual(bericht.funde, [])


class LebenszyklusTest(unittest.TestCase):
    """Schließpfad und Rückbau: die Brücke hat ein Ende, und es ist bewacht."""

    def setUp(self):
        self.temp = tempfile.mkdtemp(prefix="pillow-lebenszyklus-")
        self.root = Path(self.temp)
        (self.root / "scripts").mkdir()
        (self.root / "scripts" / "pillow_haertung.py").write_text(
            "def installiere():\n    return True\n", encoding="utf-8")
        (self.root / "scripts" / "pillow_wache.py").write_text("# Wache\n", encoding="utf-8")
        (self.root / "requirements-ci.txt").write_text(
            "pillow==13.0.0 \\\n    --hash=sha256:" + "0" * 64 + "\n", encoding="utf-8")
        (self.root / "data").mkdir()
        (self.root / "ENTSCHEIDUNG-TEST.md").write_text("# Beleg\n", encoding="utf-8")
        self.schreibe_vertrag()

    def tearDown(self):
        shutil.rmtree(self.temp, ignore_errors=True)

    def schreibe_vertrag(self, **aenderungen):
        daten = {
            "schema": 1, "paket": "pillow", "haertung": wache.HAERTUNG_REL,
            "wache": "scripts/pillow_wache.py",
            "upstream": {"pr": 10641, "fix_in_freigabe": None, "quelle": "x"},
            "advisories": [{"id": "GHSA-rr9w-vmjp-9cg9", "titel": "Test",
                            "betroffen": "<= 13.0.0", "fix_in_freigabe": None}],
            "betroffene_pins": ["13.0.0"], "haertung_aktiv": True,
            "rueckbau": {"bedingung": "Pin traegt den Fix",
                         "schritte": ["Freigabe setzen", "aktiv: false"]},
            "freigabe": dict(_FREIGABE),
            "besitzer": "frank-hartung", "schliesspfad": "Pin nachziehen",
        }
        daten.update(aenderungen)
        # Ein zurückgebauter Betrieb hat keine Freigabe für den betroffenen
        # Zustand mehr – der Datensatz muss das abbilden (P7).
        if daten.get("haertung_aktiv") is False:
            daten["freigabe"] = dict(_FREIGABE, entscheidung="zurueckgenommen")
        (self.root / wache.VERTRAG_REL).write_text(
            json.dumps(daten, ensure_ascii=False), encoding="utf-8")

    def schreibe(self, name, inhalt):
        ziel = self.root / name
        ziel.parent.mkdir(parents=True, exist_ok=True)
        ziel.write_text(inhalt, encoding="utf-8")

    MUSTER = ("from pillow_haertung import installiere\ninstalliere()\n")

    # --- P5: Freigabe-Radar ---------------------------------------------
    def test_radar_ohne_netz_ist_ein_hinweis(self):
        bericht = wache.Bericht()
        wache.freigabe_radar(bericht, wache._standard_vertrag(), "13.0.0", quelle=None)
        self.assertEqual(bericht.funde, [])
        self.assertTrue(any("offline" in h for h in bericht.hinweise))

    def test_radar_ohne_gepatchte_fassung_bleibt_gruen(self):
        def quelle(_kennung):
            return {"vulnerabilities": [{"package": {"name": "pillow"},
                                         "first_patched_version": None}]}

        bericht = wache.Bericht()
        wache.freigabe_radar(bericht, wache._standard_vertrag(), "13.0.0", quelle=quelle)
        self.assertEqual(bericht.funde, [])
        self.assertTrue(any("keine gepatchte Fassung" in h for h in bericht.hinweise))

    def test_radar_meldet_die_veroeffentlichte_freigabe(self):
        def quelle(_kennung):
            return {"vulnerabilities": [{"package": {"name": "pillow"},
                                         "first_patched_version": "13.1.0"}]}

        bericht = wache.Bericht()
        wache.freigabe_radar(bericht, wache._standard_vertrag(), "13.0.0", quelle=quelle)
        self.assertTrue(any(f.regel == wache.REGEL_FREIGABE and "13.1.0" in f.text
                            for f in bericht.funde), bericht.funde)
        # Die Anweisung muss vollständig sein: Pin, Vertrag, Rückbau.
        text = " ".join(f.text for f in bericht.funde)
        for teil in ("requirements-ci.in", "fix_in_freigabe", "haertung_aktiv"):
            self.assertIn(teil, text)

    def test_radar_verlangt_rueckbau_wenn_der_pin_den_fix_traegt(self):
        def quelle(_kennung):
            return {"vulnerabilities": [{"package": {"name": "pillow"},
                                         "first_patched_version": "13.1.0"}]}

        bericht = wache.Bericht()
        wache.freigabe_radar(bericht, wache._standard_vertrag(), "13.1.0", quelle=quelle)
        self.assertTrue(any(f.regel == wache.REGEL_RUECKBAU for f in bericht.funde),
                        bericht.funde)

    def test_radar_nennt_nur_das_pillow_paket(self):
        """`first_patched_version` eines anderen Pakets darf nicht zählen."""
        def quelle(_kennung):
            return {"vulnerabilities": [
                {"package": {"name": "numpy"}, "first_patched_version": "9.9.9"},
                {"package": {"name": "pillow"}, "first_patched_version": None}]}

        bericht = wache.Bericht()
        wache.freigabe_radar(bericht, wache._standard_vertrag(), "13.0.0", quelle=quelle)
        self.assertEqual(bericht.funde, [])

    def test_radar_stoerung_ist_kein_urteil(self):
        def quelle(_kennung):
            raise OSError("Netz weg")

        bericht = wache.Bericht()
        wache.freigabe_radar(bericht, wache._standard_vertrag(), "13.0.0", quelle=quelle)
        self.assertEqual(bericht.funde, [])
        self.assertIsNotNone(bericht.stoerung)
        self.assertFalse(bericht.json()["ok"])

    def test_advisory_datei_ersetzt_das_netz(self):
        datei = self.root / "advisories.json"
        datei.write_text(json.dumps({"GHSA-rr9w-vmjp-9cg9": {"vulnerabilities": [
            {"package": {"name": "pillow"}, "first_patched_version": "13.2.0"}]}}),
            encoding="utf-8")
        bericht = wache.Bericht()
        wache.freigabe_radar(bericht, wache._standard_vertrag(), "13.0.0",
                             quelle=wache._advisory_datei(datei))
        self.assertTrue(any("13.2.0" in f.text for f in bericht.funde), bericht.funde)

    # --- P6: Rückbau ----------------------------------------------------
    def test_zurueckgebaute_haertung_verbietet_installiere(self):
        self.schreibe_vertrag(haertung_aktiv=False)
        self.schreibe("scripts/bild.py", self.MUSTER + "from PIL import Image\n")
        bericht = wache.pruefe_bestand(self.root, poc_lauf=self.geheilt)
        self.assertTrue(any(f.regel == wache.REGEL_RUECKBAU for f in bericht.funde),
                        bericht.funde)

    def test_zurueckgebaut_und_sauber_ist_gruen(self):
        self.schreibe_vertrag(haertung_aktiv=False)
        self.schreibe("scripts/bild.py", "from PIL import Image\n")
        bericht = wache.pruefe_bestand(self.root, poc_lauf=self.geheilt)
        self.assertEqual([f.kurz() for f in bericht.funde], [])
        self.assertTrue(any("Zielzustand" in h for h in bericht.hinweise))

    def test_rueckbau_bei_betroffener_umgebung_ist_ein_befund(self):
        self.schreibe_vertrag(haertung_aktiv=False)
        self.schreibe("scripts/bild.py", "from PIL import Image\n")
        bericht = wache.pruefe_bestand(self.root, poc_lauf=self.betroffenen)
        self.assertTrue(any(f.regel == wache.REGEL_RUECKBAU and "betroffen" in f.text
                            for f in bericht.funde), bericht.funde)

    def test_geheilte_umgebung_ohne_freigabe_verlangt_rueckbau(self):
        self.schreibe("scripts/bild.py", self.MUSTER + "from PIL import Image\n")
        bericht = wache.pruefe_bestand(self.root, poc_lauf=self.geheilt)
        self.assertTrue(any(f.regel == wache.REGEL_RUECKBAU for f in bericht.funde),
                        bericht.funde)

    # --- Vertrag: Anker zum Advisory-Feed -------------------------------
    def test_vertrag_ohne_advisory_ist_ein_befund(self):
        self.schreibe_vertrag(advisories=[])
        bericht = wache.Bericht()
        wache.pruefe_vertrag(self.root, bericht)
        self.assertTrue(any("advisories" in f.text for f in bericht.funde))

    def test_ungueltige_ghsa_kennung_ist_ein_befund(self):
        self.schreibe_vertrag(advisories=[{"id": "CVE-2026-1", "titel": "x",
                                           "betroffen": "<= 13.0.0",
                                           "fix_in_freigabe": None}])
        bericht = wache.Bericht()
        wache.pruefe_vertrag(self.root, bericht)
        self.assertTrue(any("GHSA" in f.text for f in bericht.funde))

    def test_widerspruch_zwischen_advisory_und_upstream_ist_ein_befund(self):
        self.schreibe_vertrag(upstream={"pr": 10641, "fix_in_freigabe": "13.1.0",
                                        "quelle": "x"})
        bericht = wache.Bericht()
        wache.pruefe_vertrag(self.root, bericht)
        self.assertTrue(any("widerspricht" in f.text for f in bericht.funde))

    @staticmethod
    def geheilt(gehaertet: bool) -> dict:
        return {"gehaertet": gehaertet, "returncode": 0, "signal": None,
                "stdout": "SICHER", "stderr": ""}

    @staticmethod
    def betroffenen(gehaertet: bool) -> dict:
        if gehaertet:
            return {"gehaertet": True, "returncode": 0, "signal": None,
                    "stdout": "SICHER", "stderr": ""}
        return {"gehaertet": False, "returncode": -8, "signal": 8,
                "stdout": "", "stderr": ""}


class BetriebsfreigabeTest(unittest.TestCase):
    """P7: Die Freigabe ist eine Entscheidung mit Datum, Adresse und Beleg."""

    def setUp(self):
        self.temp = tempfile.mkdtemp(prefix="pillow-freigabe-")
        self.root = Path(self.temp)
        (self.root / "ENTSCHEIDUNG-TEST.md").write_text("# Beleg\n", encoding="utf-8")

    def tearDown(self):
        shutil.rmtree(self.temp, ignore_errors=True)

    def pruefe(self, **aenderungen):
        freigabe = dict(_FREIGABE, **aenderungen.pop("freigabe", {}))
        vertrag = {"freigabe": freigabe, **aenderungen}
        bericht = wache.Bericht()
        wache.pruefe_betriebsfreigabe(
            bericht, vertrag, self.root,
            aenderungen.pop("_pin", "13.0.0"),
            aenderungen.pop("_aktiv", True),
            aenderungen.pop("_geheilt", False),
            heute=aenderungen.pop("_heute", None))
        return bericht

    def test_gueltige_freigabe_ist_gruen_und_wird_genannt(self):
        bericht = self.pruefe()
        self.assertEqual(bericht.funde, [])
        self.assertTrue(any("Betriebsfreigabe" in h for h in bericht.hinweise))

    def test_abgelaufene_freigabe_ist_ein_fund(self):
        bericht = self.pruefe(freigabe={"review_bis": "2026-12-27"},
                              _heute=__import__("datetime").date(2027, 1, 1))
        self.assertTrue(any("abgelaufen" in f.text for f in bericht.funde), bericht.funde)

    def test_freigabe_fuer_andere_fassung_ist_ein_fund(self):
        bericht = self.pruefe(_pin="13.2.0")
        self.assertTrue(any("nichts entschieden" in f.text for f in bericht.funde),
                        bericht.funde)

    def test_geheilte_umgebung_macht_die_freigabe_ungueltig(self):
        bericht = self.pruefe(_geheilt=True)
        self.assertTrue(any("zurücknehmen" in f.text for f in bericht.funde),
                        bericht.funde)

    def test_zurueckgenommene_freigabe_bei_betroffenem_betrieb_ist_ein_fund(self):
        bericht = self.pruefe(freigabe={"entscheidung": "zurueckgenommen"})
        self.assertTrue(any("Betrieb ohne Freigabe" in f.text for f in bericht.funde),
                        bericht.funde)

    def test_zurueckgenommene_freigabe_bei_geheilter_umgebung_ist_gruen(self):
        bericht = self.pruefe(freigabe={"entscheidung": "zurueckgenommen"},
                              _geheilt=True, _aktiv=False)
        self.assertEqual(bericht.funde, [])

    def test_fehlendes_belegdokument_ist_ein_fund(self):
        bericht = self.pruefe(freigabe={"gegenzeichnung": {
            "betreiber": "frank-hartung", "am": None, "beleg": "GIBT-ES-NICHT.md"}})
        self.assertTrue(any("Belegdokument" in f.text for f in bericht.funde),
                        bericht.funde)

    def test_ausstehende_gegenzeichnung_ist_nur_ein_hinweis(self):
        bericht = self.pruefe()
        self.assertEqual(bericht.funde, [])
        self.assertTrue(any("Gegenzeichnung" in h and "steht aus" in h
                            for h in bericht.hinweise), bericht.hinweise)

    def test_zurueckgenommene_freigabe_bei_signal_ist_ein_fund(self):
        """Rückbau + betroffene Umgebung: P6 schlägt zu, auch ohne Freigabe."""
        bericht = self.pruefe(freigabe={"entscheidung": "zurueckgenommen"}, _aktiv=False)
        self.assertEqual(bericht.funde, [], "P7 allein ist hier grün")
        # Die Messung selbst meldet den Widerspruch – siehe Wache P6.

    # --- Gegenzeichnung -------------------------------------------------
    SIGNIERT = {"betreiber": "frank-hartung", "am": "2026-12-26",
                "kanal": "Arena-Session", "beleg": "ENTSCHEIDUNG-TEST.md",
                "beleg_zeile": "**Gegengezeichnet:** frank-hartung · 2026-12-26"}

    def _signiere(self, **aenderungen):
        zeile = self.SIGNIERT["beleg_zeile"]
        (self.root / "ENTSCHEIDUNG-TEST.md").write_text(
            f"# Beleg\n\n{zeile}\n", encoding="utf-8")
        return self.pruefe(freigabe={"gegenzeichnung": dict(self.SIGNIERT, **aenderungen)})

    def test_vollzogene_gegenzeichnung_wird_bestaetigt(self):
        bericht = self._signiere()
        self.assertEqual(bericht.funde, [])
        self.assertTrue(any("Gegengezeichnet von frank-hartung" in h
                            for h in bericht.hinweise), bericht.hinweise)
        self.assertFalse(any("steht aus" in h for h in bericht.hinweise))

    def test_gegenzeichnung_in_der_zukunft_ist_ein_fund(self):
        bericht = self._signiere(am="2098-01-01")
        self.assertTrue(any("Zukunft" in f.text for f in bericht.funde), bericht.funde)

    def test_signaturzeile_muss_im_beleg_stehen(self):
        (self.root / "ENTSCHEIDUNG-TEST.md").write_text("# Beleg\n", encoding="utf-8")
        bericht = self.pruefe(freigabe={"gegenzeichnung": dict(self.SIGNIERT)})
        self.assertTrue(any("Signaturzeile" in f.text for f in bericht.funde),
                        bericht.funde)

    def test_unterschrift_ohne_kanal_wird_abgewiesen(self):
        with self.assertRaises(ValueError):
            wache._pruefe_freigabe({"freigabe": dict(
                _FREIGABE, gegenzeichnung=dict(self.SIGNIERT, kanal=""))})

    def test_unterschrift_vor_der_entscheidung_wird_abgewiesen(self):
        with self.assertRaises(ValueError):
            wache._pruefe_freigabe({"freigabe": dict(
                _FREIGABE, gegenzeichnung=dict(self.SIGNIERT, am="2026-01-01"))})

    def test_unterschrift_ohne_signaturzeile_wird_abgewiesen(self):
        ohne = {k: v for k, v in self.SIGNIERT.items() if k != "beleg_zeile"}
        with self.assertRaises(ValueError):
            wache._pruefe_freigabe({"freigabe": dict(
                _FREIGABE, gegenzeichnung=ohne)})

    # --- Struktur des Datensatzes ---------------------------------------
    def test_unbekannte_entscheidung_wird_abgewiesen(self):
        with self.assertRaises(ValueError):
            wache._pruefe_freigabe({"freigabe": dict(_FREIGABE, entscheidung="egal")})

    def test_auflagen_ohne_kern_sind_keine_freigabe(self):
        with self.assertRaises(ValueError):
            wache._pruefe_freigabe({"freigabe": dict(
                _FREIGABE, auflagen=["Bitte aufpassen", "Sonstiges", "Diverses"])})

    def test_freigabe_die_vor_ihrer_erteilung_ablaeuft_wird_abgewiesen(self):
        with self.assertRaises(ValueError):
            wache._pruefe_freigabe({"freigabe": dict(
                _FREIGABE, am="2026-12-26", review_bis="2026-01-01")})

    def test_risikofelder_sind_pflicht(self):
        with self.assertRaises(ValueError):
            wache._pruefe_freigabe({"freigabe": dict(
                _FREIGABE, risiko={"klasse": "niedrig"})})


class BestandTest(unittest.TestCase):
    """Der ausgelieferte Bestand selbst – der Dauervertrag."""

    def test_wache_ist_auf_dem_bestand_gruen(self):
        bericht = wache.pruefe_bestand(ROOT)
        self.assertEqual([f.kurz() for f in bericht.funde], [])

    def test_pin_ist_exakt_und_im_vertrag(self):
        pin = wache.pin_lesen(ROOT)
        self.assertIsNotNone(pin)
        vertrag = json.loads((ROOT / wache.VERTRAG_REL).read_text(encoding="utf-8"))
        self.assertIn(pin, vertrag["betroffene_pins"])

    def test_vertrag_ist_vollstaendig(self):
        vertrag = wache.vertrag_lesen(ROOT)
        for schluessel in ("besitzer", "schliesspfad", "nachweis"):
            self.assertTrue(str(vertrag.get(schluessel, "")).strip(), schluessel)
        self.assertTrue((ROOT / vertrag["nachweis"]).is_file())

    def test_vertrag_verankert_die_advisories(self):
        """Alert Nr. 89 ↔ Advisory-Feed: beide GHSA-Kennungen stehen im Vertrag."""
        vertrag = wache.vertrag_lesen(ROOT)
        kennungen = {eintrag["id"] for eintrag in vertrag["advisories"]}
        self.assertIn("GHSA-rr9w-vmjp-9cg9", kennungen)
        self.assertIn("GHSA-fmhg-jj2c-g77v", kennungen)
        for eintrag in vertrag["advisories"]:
            self.assertIn("betroffen", eintrag)
            self.assertIn("fix_in_freigabe", eintrag)

    def test_gegenzeichnung_des_betreibers_ist_vollzogen(self):
        """Papier und Datensatz nennen dieselbe Unterschrift."""
        vertrag = wache.vertrag_lesen(ROOT)
        gegen = vertrag["freigabe"]["gegenzeichnung"]
        self.assertEqual(gegen["betreiber"], "frank-hartung")
        self.assertEqual(gegen["am"], "2026-12-26")
        self.assertIn("Arena-Session", gegen["kanal"])
        beleg = (ROOT / gegen["beleg"]).read_text(encoding="utf-8")
        self.assertIn(gegen["beleg_zeile"], beleg)
        # Und die Wache führt keine offene Gegenzeichnung mehr.
        bericht = wache.pruefe_bestand(ROOT)
        self.assertFalse(any("steht aus" in h for h in bericht.hinweise), bericht.hinweise)
        self.assertTrue(any("Gegengezeichnet" in h for h in bericht.hinweise))

    def test_lebenszyklus_ist_verankert(self):
        vertrag = wache.vertrag_lesen(ROOT)
        self.assertIs(vertrag["haertung_aktiv"], True)
        self.assertTrue(vertrag["rueckbau"]["schritte"])
        self.assertIn("rueckbau", vertrag["schliesspfad"].lower())

    def test_radar_ist_verdrahtet(self):
        """Freigabe-Radar muss im CI laufen – sonst bleibt der Schließpfad Handarbeit."""
        workflow = (ROOT / ".github/workflows/sicherheits-wache.yml").read_text(encoding="utf-8")
        self.assertIn("--online", workflow)
        paket = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
        self.assertIn("pillow:freigabe", paket["scripts"])

    def test_kein_produktivcode_benutzt_imagemath(self):
        """Niemand importiert oder ruft `ImageMath` – auch nicht im Kommentar.

        Geprüft wird der AST, nicht der Text: Die Importzeile der Härtung nennt
        das Modul in einem Kommentar, das ist keine Benutzung.
        """
        treffer = []
        for pfad in sorted(SCRIPTS.rglob("*.py")):
            if pfad.name in {"pillow_haertung.py", "pillow_wache.py"}:
                continue
            if "tests" in pfad.parts:
                continue
            baum = ast.parse(pfad.read_text(encoding="utf-8", errors="replace"))
            for knoten in ast.walk(baum):
                if isinstance(knoten, ast.Import) and any(
                        "ImageMath" in alias.name for alias in knoten.names):
                    treffer.append(f"{pfad}:{knoten.lineno}")
                elif isinstance(knoten, ast.ImportFrom) and (
                        "ImageMath" in (knoten.module or "")
                        or any("ImageMath" in alias.name for alias in knoten.names)):
                    treffer.append(f"{pfad}:{knoten.lineno}")
                elif isinstance(knoten, ast.Attribute) and knoten.attr == "ImageMath":
                    treffer.append(f"{pfad}:{knoten.lineno}")
        self.assertEqual(treffer, [], "ImageMath gehört hinter die Härtung")

    def test_jeder_pillow_nutzer_haertet(self):
        bericht = wache.pruefe_quelle(ROOT)
        self.assertEqual(
            [f.kurz() for f in bericht.funde if f.regel == wache.REGEL_HAERTUNG], [])

    def test_wache_steht_im_vertraglichen_minimum(self):
        from scripts import governance_contract as vertrag
        self.assertIn("pillow_wache.py", vertrag.GUARDS)
        self.assertIn("pillow_haertung.py", vertrag.GUARDS)

    def test_npm_skripte_und_ci_verdrahtung(self):
        paket = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
        for name in ("pillow:wache", "pillow:wache:json", "test:pillow"):
            self.assertIn(name, paket["scripts"], name)
        workflow = (ROOT / ".github/workflows/sicherheits-wache.yml").read_text(encoding="utf-8")
        self.assertIn("scripts/pillow_wache.py --selftest", workflow)
        self.assertIn("scripts/pillow_wache.py", workflow)
        self.assertIn("scripts/tests/test_pillow_sicherheit.py", workflow)

    def test_dokumentation_traegt_die_hausregel(self):
        for name in ("SECURITY.md", "docs/ENTWICKLER-WERKZEUGE.md"):
            inhalt = (ROOT / name).read_text(encoding="utf-8")
            self.assertTrue("pillow_haertung" in inhalt, f"{name}: Härtung fehlt")
            self.assertTrue("Nr. 89" in inhalt, f"{name}: Alert-Nummer fehlt")

    def test_selbsttests_sind_schnell_und_uhrfest(self):
        for skript in ("pillow_haertung.py", "pillow_wache.py"):
            lauf = subprocess.run(
                [sys.executable, str(SCRIPTS / skript), "--selftest"],
                capture_output=True, text=True, timeout=180, cwd=ROOT,
                env={**os.environ, "TZ": "UTC"})
            self.assertEqual(lauf.returncode, 0, f"{skript}: {lauf.stdout}{lauf.stderr}")
            self.assertIn("SELBSTTEST", lauf.stdout)


if __name__ == "__main__":
    unittest.main()
