#!/usr/bin/env python3
"""Die Werkbank ist deklariert, geprüft und geriegelt (#1794, 28.12.2026).

DER ANLASS
----------
Der Pin ist ein `linux_x86_64`-Wheel. Auf macOS/Windows ließ er sich nie
installieren – und weil das nirgends stand, wurde dort trotzdem gerendert und
attestiert. Die Reproduktionswache meldete dann „Abweichung", obwohl das Bild
zum CI-Renderer passte; zwei Tage Fehlspur (`DEPLOY-BLOCKADE-LIBRAQM-HIGHEND-
2026-12-27.md` §8/§11).

Diese Tests halten die Entscheidung fest:

1. **Eine Referenz, deklariert im Vertrag** – mit Plattform, Architektur,
   Python, Pillow-Fassung und Wheel-Hash. Fehlt die Deklaration, gilt KEIN
   Rechner als Referenz (fail-closed).
2. **Die Erkennung misst** und benennt jede Abweichung mit Ist und Soll.
3. **Der Riegel steht an den Schreibstellen** – Belege (`--heilen`,
   `--attestieren`, `--markieren`) und Cover-Neu-Rendern verweigern auf einer
   fremden Werkbank mit Exit 2; ein ausdrückliches
   `FF_WERKBANK_ABWEICHEND=1` erlaubt es und protokolliert es als Warnung.
4. **Die Wache nennt die Werkbank**, wenn sie „Umgebung betroffen" meldet –
   sonst ist der Befund wieder eine Meldung ohne Adresse.
"""
from __future__ import annotations

import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SCRIPTS = Path(__file__).resolve().parents[1]
ROOT = SCRIPTS.parent
sys.path.insert(0, str(SCRIPTS))

import cover_neu_rendern as cnr  # noqa: E402
import ki_cover_herkunft as kh  # noqa: E402
import pillow_wache as wache  # noqa: E402
import pillow_werkbank as werkbank  # noqa: E402

SOLL = {"sys_platform": "linux", "machine": "x86_64", "python": "3.12",
        "pillow": "13.0.1", "wheel_sha256": "a" * 64, "wheel_url": "https://x/w.whl"}


def _still(funktion, *args, **kwargs):
    """Aufruf mit abgefangener Ausgabe: Rückgabe (Wert, stdout, stderr)."""
    aus, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(aus), contextlib.redirect_stderr(err):
        wert = funktion(*args, **kwargs)
    return wert, aus.getvalue(), err.getvalue()


class ReferenzTest(unittest.TestCase):
    def test_vertrag_deklariert_genau_eine_referenz(self):
        vertrag = werkbank.vertrag_lesen()
        soll = vertrag["werkbank"]["referenz"]
        for feld in ("sys_platform", "machine", "python", "pillow", "wheel_sha256"):
            self.assertTrue(str(soll.get(feld, "")).strip(), f"werkbank.referenz.{feld}")
        self.assertEqual(soll["sys_platform"], "linux")
        self.assertRegex(soll["wheel_sha256"], r"^[0-9a-f]{64}$")

    def test_referenz_wird_gemessen_nicht_angenommen(self):
        """Das Urteil folgt der Messung – auf JEDER Maschine.

        Der erste CI-Lauf dieses Tests (Run 52351503010, 28.12.2026) hat den
        TEST überführt, nicht den Riegel: Er behauptete „hier ist keine
        Referenz" – wahr in der Sandbox (3.11/13.0.0), falsch auf dem
        Zielrunner (3.12/13.0.1). Ein Test, der den Arbeitsplatz festschreibt,
        ist kein Vertrag, sondern ein Foto.
        """
        bericht = werkbank.pruefe()
        self.assertEqual(bericht["ist_referenz"], not bericht["gruende"],
                         "Urteil und Begründung müssen zusammenpassen")
        # Gemessen wird wirklich: die Ist-Werte kommen von dieser Maschine.
        self.assertEqual(bericht["umgebung"]["sys_platform"], sys.platform)
        self.assertEqual(bericht["umgebung"]["python"],
                         f"{sys.version_info.major}.{sys.version_info.minor}")
        if not bericht["ist_referenz"]:
            self.assertTrue(bericht["gruende"])

    def test_fremde_plattform_ist_keine_referenz(self):
        bericht = werkbank.pruefe(ist=dict(SOLL, sys_platform="darwin", machine="arm64"))
        self.assertFalse(bericht["ist_referenz"])
        self.assertTrue(any("Plattform" in g for g in bericht["gruende"]), bericht)

    def test_fehlende_deklaration_ist_fail_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "data").mkdir()
            (root / werkbank.VERTRAG_REL).write_text(json.dumps({"schema": 1}),
                                                     encoding="utf-8")
            bericht = werkbank.pruefe(root, ist=dict(SOLL))
        self.assertFalse(bericht["ist_referenz"])
        self.assertFalse(bericht["deklariert"])


class RiegelTest(unittest.TestCase):
    def test_fremde_werkbank_wird_abgelehnt(self):
        fremd = {"ist_referenz": False, "deklariert": True,
                 "umgebung": dict(SOLL, sys_platform="darwin", machine="arm64"),
                 "gruende": ["Plattform: hier darwin/arm64, Referenz linux/x86_64"],
                 "hinweise": []}
        with mock.patch.object(werkbank, "pruefe", return_value=fremd):
            code, aus, err = _still(werkbank.verlangen, "Cover-Belege schreiben")
        self.assertEqual(code, 2)
        self.assertIn("::error", err)
        self.assertIn("Referenz-Werkbank", err)
        self.assertIn("darwin/arm64", err)

    def test_uebersteuerung_erlaubt_und_warnt(self):
        fremd = {"ist_referenz": False, "deklariert": True,
                 "umgebung": dict(SOLL, pillow="13.0.0"),
                 "gruende": ["Pillow: hier 13.0.0, Referenz 13.0.1"],
                 "hinweise": []}
        with mock.patch.dict(os.environ, {werkbank.UEBERSTEUERUNG: "1"}), \
             mock.patch.object(werkbank, "pruefe", return_value=fremd):
            code, aus, _ = _still(werkbank.verlangen, "Selbsttest")
        self.assertEqual(code, 0)
        self.assertIn("::warning", aus)

    def test_belegpflege_der_cover_wird_geriegelt(self):
        """`--heilen` darf außerhalb der Referenz nichts schreiben."""
        with mock.patch.object(werkbank, "verlangen", return_value=2) as riegel, \
             mock.patch.object(kh, "heilen") as heilen:
            code = kh.main(["--heilen"])
        self.assertEqual(code, 2)
        riegel.assert_called_once()
        heilen.assert_not_called()

    def test_cover_neu_rendern_wird_geriegelt(self):
        with mock.patch.object(werkbank, "verlangen", return_value=2) as riegel, \
             mock.patch.object(cnr, "_geschuetzte_cover", return_value={}), \
             mock.patch.object(cnr, "queue_lesen", return_value=None), \
             mock.patch.object(cnr, "abweichungen", return_value=(["a"], [], 1)), \
             mock.patch.object(cnr, "_lauf") as lauf:
            code = cnr.main(["--ja"])
        self.assertEqual(code, 2)
        riegel.assert_called_once()
        lauf.assert_not_called()

    def test_trockenlauf_bleibt_ueberall_erlaubt(self):
        """Messen ohne Schreiben braucht keine Referenz."""
        with mock.patch.object(werkbank, "verlangen", return_value=2) as riegel, \
             mock.patch.object(kh, "heilen", return_value={
                 "geschrieben": 0, "erneuert": 0, "geprueft": 0,
                 "hart": [], "fehler": []}):
            code = kh.main(["--heilen", "--trocken"])
        self.assertEqual(code, 0)
        riegel.assert_not_called()


class WacheTextTest(unittest.TestCase):
    def test_umgebungsbefund_nennt_die_werkbank(self):
        text = wache._werkbank_kurz()
        self.assertIn("Referenz", text)

    def test_selbsttest_der_werkbank_ist_gruen(self):
        lauf = subprocess.run([sys.executable, str(SCRIPTS / "pillow_werkbank.py"),
                               "--selftest"], capture_output=True, text=True,
                              timeout=120, cwd=ROOT)
        self.assertEqual(lauf.returncode, 0, lauf.stdout + lauf.stderr)
        self.assertIn("SELBSTTEST", lauf.stdout)


if __name__ == "__main__":
    unittest.main()
