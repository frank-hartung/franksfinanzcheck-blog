#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Vertragstests der Bildmathematik-Sperre (Alert #89, zweite Schicht).

WARUM DIESE TESTS EXISTIEREN (25.12.2026)
-----------------------------------------
Der Schild (`bild_schutz.py`) dichtet eine Lücke. Die Sperre hält die Lücke
dauerhaft *unerreichbar* – und das ist der Teil, der in einem Repo mit 900
Python-Dateien leichter kaputtgeht als der Schild selbst:

* B1/B2 erkennen anhand des Syntaxbaums, nicht anhand von Mustern. Ein Test,
  der `"%s"` in einem String hat, darf nicht feuern; ein `operator.mod` muss.
* B2 muss Herkunft raten. Ein `io.BytesIO`-Bild darf in einer Testdatei andere
  Folgen haben als in Auslieferung – Schwere statt Verschweigen.
* B3 unterscheidet ausgeführten Befehl von Prosa. Ein `sys.exit("pip install
  pillow")` ist eine Fehlermeldung, keine Installation.
* B5 prüft die Verdrahtung. Eine Wache, die in keinem Gate läuft, ist Prosa.

Der echte Baum wird mitgeprüft: Er muss fehlerfrei sein. Was bleiben darf,
sind belegte Ausnahmen – die hier gezählt, nicht verglichen werden, damit die
Tests nicht mit jeder Doku-Ergänzung brechen.
"""
# FF-BILDSCHUTZ-AUSNAHME – diese Datei nennt `ImageMath` absichtlich:
# sie ist Vertragstest der Bildmathematik-Sperre bzw. des Schildes und muss
# den Namen der Funktion führen, um ihn zu sperren und zu melden (Alert #89).


from __future__ import annotations

import ast
import datetime
import tempfile
import unittest
from pathlib import Path

try:  # direkter Aufruf: scripts/ liegt auf dem Modulpfad
    import advisory_heilpfad as heil
    import bild_schutz as schutz
    import bildmathematik_sperre as sperre
except ImportError:  # Import als Paket (Tests)
    from scripts import advisory_heilpfad as heil
    from scripts import bild_schutz as schutz
    from scripts import bildmathematik_sperre as sperre


class B1Bildarithmetik(unittest.TestCase):
    def test_importformen_werden_erkannt(self):
        for quelle in (
            "from PIL import ImageMath\nImageMath.eval('a % b')\n",
            "import PIL.ImageMath as im\nim.lambda_eval(f)\n",
            "from PIL.ImageMath import lambda_eval\nlambda_eval(f)\n",
            "from PIL.ImageMath import gd\ngd(lambda a: a)\n",
            "import PIL\nPIL.ImageMath.eval('a / b')\n",
        ):
            funde = sperre.bildmathematik_funde(quelle, "probe.py")
            self.assertTrue(funde, quelle)
            self.assertEqual(funde[0].regel, sperre.REGEL_IMAGEMATH)
            self.assertEqual(funde[0].schwere, sperre.FEHLER)

    def test_harmlose_PIL_Nutzung_bleibt_still(self):
        for quelle in (
            "from PIL import Image\nImage.blend(a, b, 0.5)\n",
            "from PIL import ImageDraw\nImageDraw.Draw(im).text((0, 0), t)\n",
            "bild.eval = 'a % b'\n",              # Attribut, kein PIL-Aufruf
            "hinweis = '50 % Rabatt'\n",
        ):
            self.assertFalse(sperre.bildmathematik_funde(quelle, "probe.py"),
                             quelle)

    def test_unlesbarer_Baum_ist_Fehler_mit_Klartext(self):
        funde = sperre.bildmathematik_funde(
            "from PIL import ImageMath\n( unmatched\n", "probe.py")
        self.assertEqual([f.schwere for f in funde], [sperre.FEHLER])
        self.assertIn("nicht lesbar", funde[0].text)
        self.assertIn("fail-closed", funde[0].text)

    def test_vendored_Ware_ist_Warnung_statt_Fehler(self):
        """`.claude/` ist beiliegende Dritware – gemeldet, nicht blockiert."""
        funde = sperre.bildmathematik_funde("from PIL import ImageMath\n",
                                            ".claude/skills/x/y.py")
        self.assertEqual(funde[0].schwere, sperre.WARNUNG)
        self.assertTrue(sperre.ist_vendored(".claude/skills/x/y.py"))

    def test_Regelnamen_und_Merkmal_stehen_im_Kopf(self):
        quelltext = (Path(sperre.__file__)).read_text(encoding="utf-8")
        for regel in sperre.REGELN:
            self.assertIn(regel, quelltext)
        self.assertIn(sperre.AUSNAHME_MERKMAL, quelltext)


class B2FremdesBild(unittest.TestCase):
    def test_Netzbindung_wird_verfolgt(self):
        namen = sperre.netz_namen(ast.parse(
            "import urllib.request\n"
            "daten = urllib.request.urlopen(u).read()\n"
            "puffer = io.BytesIO(daten)\n"
            "lokal = open('a.txt').read()\n", "p.py"))
        self.assertIn("daten", namen)
        self.assertIn("puffer", namen)
        self.assertNotIn("lokal", namen)

    def test_Fremdbytes_feuern_mit_Begruendung(self):
        funde = sperre.fremdbild_funde(
            "from PIL import Image\nimport io\nImage.open(io.BytesIO(b))\n",
            "werkzeug.py")
        self.assertEqual([f.regel for f in funde], [sperre.REGEL_FREMBILD])
        self.assertIn("Speicher", funde[0].text)
        self.assertIn(schutz.GHSA, funde[0].text)

    def test_URL_und_netzgefundene_Variable(self):
        funde = sperre.fremdbild_funde(
            "from PIL import Image\nimport urllib.request\n"
            "daten = urllib.request.urlopen(u).read()\nImage.open(daten)\n"
            "Image.open('https://example.de/a.tif')\n", "werkzeug.py")
        self.assertEqual(len(funde), 2, [f.kurz() for f in funde])
        self.assertTrue(any("Netz" in f.text for f in funde), funde)
        self.assertTrue(any("URL" in f.text for f in funde), funde)

    def test_lokale_Pfade_bleiben_still(self):
        for quelle in (
            "from PIL import Image\nImage.open('static/cover.jpg')\n",
            "from PIL import Image\nfor datei in dateien: Image.open(datei)\n",
            "from PIL import Image\npfad = konfig.get('cover')\nImage.open(pfad)\n",
        ):
            self.assertFalse(sperre.fremdbild_funde(quelle, "werkzeug.py"), quelle)

    def test_Testdatei_wird_nicht_zum_Auslieferungsbefund(self):
        grund = ("from PIL import Image\nimport io\nImage.open(io.BytesIO(b))\n")
        self.assertEqual(sperre.fremdbild_funde(grund, "werkzeug.py")[0].schwere,
                         sperre.FEHLER)
        for rel in ("scripts/tests/test_werkzeug.py", "tests/werkzeug.py",
                    "scripts/werkzeug_test.py", "static/app.test.mjs"):
            self.assertTrue(sperre.ist_testdatei(rel), rel)
            fund = sperre.fremdbild_funde(grund, rel)[0]
            self.assertEqual(fund.schwere, sperre.WARNUNG, rel)
            self.assertIn("deshalb Warnung", fund.text)

    def test_Testdatei_erkennung_hat_Grenzen(self):
        for rel in ("scripts/wachen_vertrag.py", "data/tests.json"):
            self.assertFalse(sperre.ist_testdatei(rel), rel)


class B3Installationswege(unittest.TestCase):
    def test_manifestname_und_Ordnerzuordnung(self):
        self.assertEqual(sperre._manifest_name("./requirements-ci.txt"),
                         "requirements-ci.txt")
        self.assertEqual(sperre._manifest_name("${REPO}/requirements.txt"),
                         "requirements.txt")
        self.assertEqual(sperre._manifest_name('"$REPO/requirements-ci.txt"'),
                         "requirements-ci.txt")
        # Variablen zeigen auf den Audit-Ordner, nicht in einen zweiten Bestand.
        self.assertFalse(sperre._aus_ordner("$REPO/requirements-ci.txt"))
        self.assertFalse(sperre._aus_ordner("${GITHUB_WORKSPACE}/requirements.txt"))
        self.assertTrue(sperre._aus_ordner(".claude/skills/seo/requirements.txt"))
        self.assertTrue(sperre._aus_ordner("tools/werkbank/requirements.txt"))
        self.assertFalse(sperre._aus_ordner("./requirements-ci.txt"))

    def test_Probefenster_liest_pip_Zeilen(self):
        zeilen = dict((zahl, text) for zahl, text in sperre.pip_zeilen(
            "#! /bin/sh\npython3 -m pip install pillow==13.0.0\n"
            "pip3  install -r requirements-ci.txt\n"))
        self.assertEqual(len(zeilen), 2, zeilen)

    def test_Prosa_ist_kein_Auslieferungsbefehl(self):
        """`sys.exit("pip install pillow")` installiert nichts."""
        grund = ("import sys\n"
                 'sys.exit("FEHLER: pillow fehlt – pip install pillow")\n'
                 "subprocess.run(['pip', 'install', 'numpy'])\n")
        befehle = sperre.ausgefuehrte_befehle(grund, "scripts/werkzeug.py")
        self.assertEqual(len(befehle), 1, befehle)
        self.assertIn("numpy", befehle[0][1])
        # argv-Form: die Einzelstücke ergeben zusammen eine Installation
        self.assertTrue(sperre.ausgefuehrte_befehle(
            "import subprocess\nsubprocess.run(['pip', 'install', 'pillow'])\n",
            "scripts/werkzeug.py"), "argv-Form nicht erkannt")
        # Testdateien sind keine Auslieferung.
        self.assertEqual(sperre.ausgefuehrte_befehle(grund,
                                                    "scripts/tests/t.py"), [])
        # Shell-Dateien werden zeilenweise gelesen.
        self.assertTrue(sperre.ausgefuehrte_befehle(
            "#!/bin/sh\npip install pillow\n", "tools/run.sh"))

    def test_Werft_Fehler_und_Gegenprobe(self):
        with tempfile.TemporaryDirectory() as td:
            wurzel = Path(td)
            for rel, text in {
                "scripts/install.sh": "python3 -m pip install pillow\n",
                "scripts/gut.sh": 'python3 -m pip install -r "$REPO/requirements-ci.txt"\n',
                "scripts/fremd.sh": ("python3 -m pip install -r "
                                     ".claude/skills/seo/requirements.txt\n"),
                "tools/werkbank/install.sh": ("python3 -m pip install -r "
                                             "tools/werkbank/requirements.txt\n"),
                "requirements-ci.in": "pillow==13.0.0\n",
                "requirements-ci.txt": "pillow==13.0.0\n",
                "scripts/leer.py": "print(1)\n",
            }.items():
                ziel = wurzel / rel
                ziel.parent.mkdir(parents=True, exist_ok=True)
                ziel.write_text(text, encoding="utf-8")
            funde = [f for f in sperre.adhoc_funde(wurzel) if f.regel == sperre.REGEL_ADHOC]
            self.assertEqual(len(funde), 3, [f.kurz() for f in funde])
            self.assertFalse(any("requirements-ci.txt" in f.text for f in funde),
                             "Root-Manifest darf nicht feuern")


class B4B5Verdrahtung(unittest.TestCase):
    def test_Fassung_liest_die_pinnte_Ware(self):
        with tempfile.TemporaryDirectory() as td:
            wurzel = Path(td)
            (wurzel / "requirements-ci.in").write_text("pillow==13.0.0\n", encoding="utf-8")
            (wurzel / "requirements-ci.txt").write_text("pillow==13.0.0\n", encoding="utf-8")
            self.assertEqual(sperre.ausgelieferte_fassung(wurzel), "13.0.0")

    def test_Fehlende_Manifeste_sind_kein_Grün(self):
        with tempfile.TemporaryDirectory() as td:
            self.assertIsNone(sperre.ausgelieferte_fassung(Path(td)))

    def test_Echte_Verdrahtung_laeuft_in_C6_und_npm(self):
        harte = [f for f in sperre.verdrahtungs_funde(sperre.ROOT)
                 if f.schwere == sperre.FEHLER]
        self.assertEqual(harte, [], [f.kurz() for f in harte])


class EchterBaum(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.funde, cls.anzahl = sperre.befunde(sperre.ROOT)

    def test_kein_Fehler_im_ausgelieferten_Bestand(self):
        harte = [f for f in self.funde if f.schwere == sperre.FEHLER]
        self.assertEqual(harte, [], [f.kurz() for f in harte])

    def test_Pinning_und_Register_bleiben_ein_Paar(self):
        """Solange verwundbar gepinnt ist, muss das Register es tragen – und umgekehrt.

        Nach der Heilung (Pillow >= 13.1.0) kippt dieselbe Prüfung: dann darf kein
        offener Heilpfad-Eintrag mehr auf dem Fall sitzen. Der Test ist damit kein
        Datum, das man nachziehen muss, sondern die Schließbedingung selbst.
        """
        self.assertGreater(self.anzahl, 500, self.anzahl)
        fassung = sperre.ausgelieferte_fassung(sperre.ROOT)
        self.assertIsNotNone(fassung, "kein gepinnte Pillow-Fassung im Bestand")
        pillow = [e for e in heil.eintraege(heil.ROOT) if e.get("paket") == "pillow"]
        offene = [e for e in pillow if str(e.get("status")) == "offen"]
        if schutz.ist_verwundbar(fassung):
            self.assertEqual(fassung, schutz.VERWUNDBAR_BIS,
                             "neue verwundbare Fassung gepinnt – Register nachziehen")
            self.assertEqual(len(offene), 1,
                             f"verwundbar {fassung}, aber {len(offene)} offene Ausnahmen")
            self.assertEqual(offene[0]["betroffen_bis"], fassung)
            self.assertTrue(schutz.ist_unter(fassung, str(offene[0]["zielversion"])),
                            "Zielversion der Ausnahme liegt nicht über der Pinning")
            frist = datetime.date.fromisoformat(str(offene[0]["wiedervorlage"]))
            self.assertGreater(frist, datetime.date.today(),
                               "offene Ausnahme mit abgelaufener Frist – H3")
        else:
            self.assertEqual(offene, [],
                             f"{fassung} ist geheilt, aber das Register meldet noch "
                             f"{[e['id'] for e in offene]} – `--archivieren` fehlt")

    def test_Ausnahmen_sind_nur_begruendete_Warnungen(self):
        for fund in self.funde:
            self.assertEqual(fund.schwere, sperre.WARNUNG, fund.kurz())
            self.assertTrue(fund.text.strip(), fund.kurz())

    def test_bericht_md_nennt_Fall_und_Zahlen(self):
        text = sperre.bericht_md(self.funde, self.anzahl, sperre.ROOT)
        for teil in (schutz.GHSA, schutz.CVE, schutz.HEIL_VERSION,
                     "Bildmathematik-Sperre", str(self.anzahl)):
            self.assertIn(teil, text)

    def test_KI_Bildmarkierung_oeffnet_nur_pruefbare_Dateien(self):
        """Die 24 PIL-Nutzer im Haus bleiben prüfbar – B2 darf nicht stumm werden."""
        funde, _ = sperre.reichweiten_befunde(sperre.ROOT)
        ort = {f.pfad for f in funde if f.regel == sperre.REGEL_FREMBILD}
        for datei in ort:
            self.assertTrue(sperre.ist_testdatei(datei),
                            f"{datei} lädt Fremd-Bytes in Auslieferung")


class CLI(unittest.TestCase):
    def test_selbsttest_gestaltet_exit_0(self):
        self.assertEqual(sperre.main(["--selftest"]), 0)

    def test_Messung_des_echten_Baums_gestaltet_exit_0(self):
        self.assertEqual(sperre.main([]), 0)

    def test_unlesbarer_Root_ist_Störung_nicht_Grün(self):
        self.assertEqual(sperre.main(["--root", "/gibt-es-nicht"]), 2)

    def test_leerer_Baum_ist_kein_Grün(self):
        with tempfile.TemporaryDirectory() as td:
            with self.assertRaises(RuntimeError):
                sperre.reichweiten_befunde(Path(td))


if __name__ == "__main__":
    unittest.main(verbosity=2)
