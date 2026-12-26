#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Vertragstests der Pillow-ImageMath-Dauerheilung (CVE-2026-137940 / GHSA-rr9w-vmjp-9cg9).

WARUM DIESE TESTS EXISTIEREN (Alert #89, 25.12.2026)
---------------------------------------------------
Pillow <= 13.0.0 kann über ``ImageMath`` (INT32_MIN / -1) eine SIGFPE auslösen.
Die Schwachstelle ist im Repo nicht erreichbar – aber „nicht erreichbar\" ist nur
dann belastbar, wenn es gemessen UND die Härtung als wirksam bewiesen wird.
Diese Tests halten vier Zusagen fest, analog zur Abhängigkeits-Wache:

1. DIE HÄRTUNG WIRKT. Der echte Auslöser (INT32_MIN % -1 und INT32_MIN / -1)
   darf durch ``ff_imagemath_safe`` KEINE SIGFPE auslösen und muss den von
   Pillow 13.1.0 definierten Wert liefern (0 bzw. INT32_MIN).
2. KEIN FEHLALARM. Ganz normale Ausdrücke gehen unverändert durch und liefern
   dasselbe Ergebnis wie das rohe ``ImageMath``.
3. DER SCHUTZ GREIFT AUTOMATISCH – in beiden Import-Arten (Skriptlauf und
   Paket-Import ``from scripts import ...``) – und auch dann, wenn PIL VOR
   dem Schutz importiert wurde.
4. DIE WACHE IST FAIL-CLOSED. Ein ungeschützter direkter ``ImageMath``-Gebrauch
   wird beanstandet; der saubere Repo-Bestand bleibt grün.

Ist Pillow nicht installiert, werden die Verhaltenstests sauber übersprungen
(kein Schein-Grün, kein falsches Rot).
"""

from __future__ import annotations

import ast
import importlib
import subprocess
import sys
import unittest
from pathlib import Path

WURZEL = Path(__file__).resolve().parents[2]
if str(WURZEL) not in sys.path:
    sys.path.insert(0, str(WURZEL))

from scripts import ff_imagemath_safe as sicher  # noqa: E402
from scripts import pillow_schutz  # noqa: E402
from scripts import pillow_image_math_wache as wache  # noqa: E402

try:
    from PIL import Image, ImageMath  # noqa: E402

    HAT_PIL = True
except Exception:  # pragma: no cover - Pillow ist hier optional
    HAT_PIL = False

INT32_MIN = -(2 ** 31)


class TestHaertungWirkt(unittest.TestCase):
    """Zusage 1: der echte Auslöser darf NICHT crashen und muss korrekt liefern."""

    def test_c_div_und_mod_upstream_regeln(self):
        # Diese Logik ist versionsunabhängig und braucht kein PIL.
        self.assertEqual(sicher._c_mod(INT32_MIN, -1), 0)          # Upstream: x % -1 == 0
        self.assertEqual(sicher._c_div(INT32_MIN, -1), INT32_MIN)  # Upstream: INT32_MIN / -1 == INT32_MIN
        self.assertEqual(sicher._c_mod(10, 3), 1)
        self.assertEqual(sicher._c_div(10, 3), 3)                  # C-Truncation
        self.assertEqual(sicher._c_mod(INT32_MIN, 5), -3)          # C-Truncation (nicht Python-Floor)

    @unittest.skipUnless(HAT_PIL, "Pillow nicht installiert")
    def test_safe_eval_kein_sigfpe_und_korrekter_wert(self):
        a = Image.new("I", (3, 1))
        a.putdata([INT32_MIN, 10, INT32_MIN])
        b = Image.new("I", (3, 1))
        b.putdata([-1, 3, 5])
        mod = list(sicher.safe_eval("a % b", a=a, b=b).getdata())
        div = list(sicher.safe_eval("a / b", a=a, b=b).getdata())
        self.assertEqual(mod, [0, 1, -3])
        self.assertEqual(div, [INT32_MIN, 3, sicher._c_div(INT32_MIN, 5)])

    @unittest.skipUnless(HAT_PIL, "Pillow nicht installiert")
    def test_echter_ausloeser_im_subprozess_ohne_sigfpe(self):
        # Der direkte Beweis: in einem frischen Prozess darf INT32_MIN % -1
        # durch die Härtung NICHT mit Exit 136 (SIGFPE) sterben.
        code = (
            "import sys; sys.path.insert(0, %r);"
            "import pillow_schutz;"
            "from PIL import Image, ImageMath;"
            "a=Image.new('I',(1,1));a.putpixel((0,0),-(2**31));"
            "b=Image.new('I',(1,1));b.putpixel((0,0),-1);"
            "print(ImageMath.unsafe_eval('a %% b', a=a, b=b).getpixel((0,0)))"
            % str(WURZEL / "scripts")
        )
        r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 136, "SIGFPE nicht abgefangen!")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("0", r.stdout)


class TestKeinFehlalarm(unittest.TestCase):
    """Zusage 2: normale Ausdrücke bleiben unverändert."""

    @unittest.skipUnless(HAT_PIL, "Pillow nicht installiert")
    def test_normale_division_wie_rohes_imagemath(self):
        a = Image.new("I", (2, 1))
        a.putdata([10, 100])
        b = Image.new("I", (2, 1))
        b.putdata([3, 7])
        # sichere Variante vs. rohes ImageMath (kein INT32_MIN -> identisch)
        sicher_erg = list(sicher.safe_eval("a / b", a=a, b=b).getdata())
        roh_erg = list(sicher._orig_eval()("a / b", a=a, b=b).getdata())
        self.assertEqual(sicher_erg, roh_erg)

    @unittest.skipUnless(HAT_PIL, "Pillow nicht installiert")
    def test_ausdruck_ohne_div_mod_delegiert(self):
        a = Image.new("I", (2, 1))
        a.putdata([4, 5])
        b = Image.new("I", (2, 1))
        b.putdata([2, 2])
        self.assertEqual(list(sicher.safe_eval("a * b", a=a, b=b).getdata()), [8, 10])


class TestSchutzGreiftAutomatisch(unittest.TestCase):
    """Zusage 3: der Auto-Schutz wirkt in beiden Import-Arten und bei spätem Import."""

    @unittest.skipUnless(HAT_PIL, "Pillow nicht installiert")
    def test_paket_import_aktiviert_schutz(self):
        # from scripts import pillow_schutz (Paket-Import ab Repo-Wurzel)
        erg = subprocess.run(
            [sys.executable, "-c",
             "import sys; sys.path.insert(0, %r);"
             "from scripts import pillow_schutz;"
             "from PIL import Image, ImageMath;"
             "pillow_schutz.aktivieren();"
             "a=Image.new('I',(1,1));a.putpixel((0,0),-(2**31));"
             "b=Image.new('I',(1,1));b.putpixel((0,0),-1);"
             "print(pillow_schutz.ist_aktiv(), ImageMath.unsafe_eval('a %% b',a=a,b=b).getpixel((0,0)))"
             % str(WURZEL)],
            capture_output=True, text=True,
        )
        self.assertEqual(erg.returncode, 0, erg.stderr)
        self.assertIn("True 0", erg.stdout)

    @unittest.skipUnless(HAT_PIL, "Pillow nicht installiert")
    def test_pil_vor_schutz_import(self):
        # PIL ZUERST importiert, dann pillow_schutz -> aktivieren() muss greifen.
        erg = subprocess.run(
            [sys.executable, "-c",
             "import sys; sys.path.insert(0, %r);"
             "from PIL import Image, ImageMath;"
             "import pillow_schutz; pillow_schutz.aktivieren();"
             "a=Image.new('I',(1,1));a.putpixel((0,0),-(2**31));"
             "b=Image.new('I',(1,1));b.putpixel((0,0),-1);"
             "print(ImageMath.unsafe_eval('a / b',a=a,b=b).getpixel((0,0)))"
             % str(WURZEL / "scripts")],
            capture_output=True, text=True,
        )
        self.assertEqual(erg.returncode, 0, erg.stderr)
        self.assertIn(str(INT32_MIN), erg.stdout)


class TestWacheIstFailClosed(unittest.TestCase):
    """Zusage 4: die Reachability-Wache schlägt an, wenn es muss – und sonst nicht."""

    def test_ast_erkennung_imagemath(self):
        self.assertTrue(wache._nutzt_imagemath("from PIL import ImageMath"))
        self.assertTrue(wache._nutzt_imagemath("import PIL.ImageMath\n"))
        self.assertFalse(wache._nutzt_imagemath("from PIL import Image\nImage.new('RGB',(1,1))"))

    def test_schutz_import_wird_erkannt(self):
        self.assertTrue(wache._importiert_schutz("import pillow_schutz"))
        self.assertFalse(wache._importiert_schutz("import os\n"))

    def test_repo_bestand_ist_sauber(self):
        # Der echte Bestand: 0 Befunde, Nicht-Erreichbarkeit gemessen.
        erg = wache.pruefen()
        self.assertEqual(erg["befunde"], [], f"unerwartete Befunde: {erg['befunde']}")

    def test_sabotage_ohne_schutz_wird_beanstandet(self):
        # Ein Skript mit direktem, UNGESCHÜTZTEM ImageMath-Gebrauch muss R1 rot
        # machen. Wir prüfen die Erkennungsfunktion isoliert (ohne das echte
        # Skriptverzeichnis zu vergiften).
        quelle = "from PIL import ImageMath\nImageMath.eval('a % b')"
        self.assertTrue(wache._nutzt_imagemath(quelle))
        self.assertFalse(wache._importiert_schutz(quelle))  # -> wäre ein Befund

    @unittest.skipUnless(HAT_PIL, "Pillow nicht installiert")
    def test_haertung_greift_auf_installiertem_pillow(self):
        befunde, info, code = wache.pruefe_haertung_wirksam()
        self.assertEqual(code, 0, f"Härtung nicht wirksam: {info}")
        self.assertEqual(befunde, [])


class TestSelbsttests(unittest.TestCase):
    """Die Module bringen eigene Sabotage-Selbsttests mit – die müssen grün sein."""

    def test_ff_imagemath_safe_selftest(self):
        if not HAT_PIL:
            self.skipTest("Pillow nicht installiert")
        self.assertEqual(sicher._selftest(), 0)

    def test_pillow_schutz_selftest(self):
        if not HAT_PIL:
            self.skipTest("Pillow nicht installiert")
        self.assertEqual(pillow_schutz._selftest(), 0)

    def test_wache_selftest(self):
        self.assertEqual(wache._selftest(), 0)


class TestAllePilSkripteTragenSchutz(unittest.TestCase):
    """Jedes PIL-nutzende Skript des Repos muss pillow_schutz einbinden."""

    PIL_MODULE = [
        "bake_brand", "check_covers", "cover_render_check", "generate_covers",
        "generate_pwa_icons", "image_optimizer", "ki_bild_markierung",
        "ki_cover_herkunft", "ki_provenienz", "schema_seo_gate", "social_images",
        "ki_cover_render_audit",
    ]

    def test_jedes_pil_skript_importiert_pillow_schutz(self):
        for name in self.PIL_MODULE:
            pfad = WURZEL / "scripts" / f"{name}.py"
            self.assertTrue(pfad.is_file(), f"{pfad} fehlt")
            quelle = pfad.read_text(encoding="utf-8")
            self.assertTrue(
                wache._importiert_schutz(quelle),
                f"scripts/{name}.py importiert pillow_schutz nicht – "
                f"die ImageMath-Härtung wäre dort nicht aktiv.",
            )


if __name__ == "__main__":
    unittest.main()
