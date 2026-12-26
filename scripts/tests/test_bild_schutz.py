#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Vertragstests des Bild-Schilds (GHSA-rr9w-vmjp-9cg9, Alert #89).

WARUM DIESE TESTS EXISTIEREN (25.12.2026)
-----------------------------------------
Der Fehler des Advisory #89 ist keine Ausnahme, die man abfangen könnte:
`ImageMath` teilt in C mit `int32`, und `INT32_MIN / -1` ist dort ein
Überlauf, der den Prozess mit SIGFPE tötet. Der Schild von `bild_schutz.py`
setzt deshalb VOR der C-Instruktion an und sperrt Ausdrücke, die div/mod
enthalten. Ein Schild, der zu weit sperrt, bricht die Arbeit; einer, der zu
eng sperrt, lässt den Absturz. Beide Seiten werden hier gehalten:

1. ALLE GEFÄHRLICHEN FORMEN WERDEN ERKANNT – `/`, `//`, `%`, deren Inplace-
   Stufen, `operator.*`/`divmod` als Aufruf, verschachtelte Lambdas, und was
   nicht lesbar ist (fail-closed).
2. HARMLOSE FORMEN BLEIBEN MÖGLICH – Addieren, Vergleichen, ein `%` in einem
   Text. Sonst wäre der Schild ein Funktionsverbot.
3. DER SCHILD LÄSST DAS ORIGINAL NICHT MEHR AUFRUFEN – gemessen wird nicht
   „eine Exception kam\", sondern dass die C-Instruktion unerreicht bleibt.
4. DER SCHILD BAUT SICH SELBST AB, wenn die installierte Fassung geheilt ist.
5. LIVE-NACHWEIS nur, wenn Pillow vorhanden ist (sonst übersprungen, nie
   erfunden).
"""
# FF-BILDSCHUTZ-AUSNAHME – diese Datei nennt `ImageMath` absichtlich:
# sie ist Vertragstest der Bildmathematik-Sperre bzw. des Schildes und muss
# den Namen der Funktion führen, um ihn zu sperren und zu melden (Alert #89).


from __future__ import annotations

import types
import unittest

try:  # direkter Aufruf: scripts/ liegt auf dem Modulpfad
    import bild_schutz as schutz
except ImportError:  # Import als Paket (Tests)
    from scripts import bild_schutz as schutz


class _Ersatz:
    """Stellvertreter für `PIL.ImageMath`, ohne Pillow importierbar zu machen."""

    def __init__(self) -> None:
        self.durchgereicht: list = []

    def eval(self, expr, *args, **kwargs):  # noqa: ANN001, ANN002, ANN003
        self.durchgereicht.append(("eval", expr))
        return "original-eval"

    def lambda_eval(self, funktion, *args, **kwargs):  # noqa: ANN001, ANN002, ANN003
        self.durchgereicht.append(("lambda_eval", funktion))
        return "original-lambda"


class Versionsprüfung(unittest.TestCase):
    def test_schluessel_liest_zahlen(self):
        self.assertEqual(schutz.versions_schluessel("13.1.0"), (13, 1, 0))
        self.assertEqual(schutz.versions_schluessel("9.2"), (9, 2))
        self.assertEqual(schutz.versions_schluessel("13.1.0rc1"), (13, 1, 0))
        # Suffix ohne führende Ziffer ("post1") ist keine Nummer, die wir lesen:
        # None, und `ist_unter` zählt das fail-closed als verwundbar. Ein
        # Falsch-Alarm ist korrigierbar, ein Falsch-Grün nicht.
        self.assertIsNone(schutz.versions_schluessel("13.0.0.post1"))
        self.assertTrue(schutz.ist_verwundbar("13.0.0.post1"))

    def test_schluessel_verweigert_unlesbares(self):
        for wert in ("", "neueste", "x1", "13.rc"):
            self.assertIsNone(schutz.versions_schluessel(wert), wert)

    def test_unter_grenze_kuerz_gleich_gross(self):
        self.assertTrue(schutz.ist_unter("13.0.0", "13.1.0"))
        self.assertTrue(schutz.ist_unter("9.2", "13.1.0"))
        self.assertTrue(schutz.ist_unter("13", "13.0.1"))  # fehlende Stelle = 0
        self.assertFalse(schutz.ist_unter("13.1.0", "13.1.0"))
        self.assertFalse(schutz.ist_unter("13.2.0", "13.1.0"))
        self.assertFalse(schutz.ist_unter("14.0.0", "13.1.0"))

    def test_unbekannt_zaehlt_als_verwundbar(self):
        self.assertTrue(schutz.ist_unter("unbekannt", "13.1.0"))
        self.assertTrue(schutz.ist_unter("13.1.0", "kaputt"))

    def test_verwundbarkeit_der_fassungen(self):
        self.assertTrue(schutz.ist_verwundbar("13.0.0"))   # die gepinnte
        self.assertTrue(schutz.ist_verwundbar(schutz.VERWUNDBAR_BIS))
        self.assertFalse(schutz.ist_verwundbar(schutz.HEIL_VERSION))
        self.assertFalse(schutz.ist_verwundbar("14.1.0"))
        self.assertFalse(schutz.ist_verwundbar(None))      # kein PIL, nichts zu tun
        self.assertTrue(schutz.ist_verwundbar("geheimnis"))  # fail-closed


class QuelltextSperre(unittest.TestCase):
    def test_division_und_rest_werden_gesperrt(self):
        for ausdruck in ("a % b", "a / b", "a // b", "a % 2", "(a + b) / c",
                         "a if b else c / d"):
            self.assertTrue(schutz.sperrt_quelltext(ausdruck), ausdruck)

    def test_inplace_stufe_wird_gesperrt(self):
        # `mode="eval"` erlaubt kein `a /= b`; als Aufrufform sehr wohl prüfbar.
        self.assertTrue(schutz.sperrt_quelltext("(a := a) and a % b"))

    def test_aufrufform_wird_gesperrt(self):
        for ausdruck in ("operator.mod(a, b)", "divmod(a, b)", "a.__mod__(b)",
                         "a.__floordiv__(b)", "truediv(a, b)"):
            self.assertTrue(schutz.sperrt_quelltext(ausdruck), ausdruck)

    def test_harmloses_bleibt_erlaubt(self):
        for ausdruck in ("a + b", "a - b", "a * b", "a < b", "min(a, b)",
                         "where(a > b, a, b)", "'50 % Rabatt'", "'a / b'"):
            self.assertFalse(schutz.sperrt_quelltext(ausdruck), ausdruck)

    def test_unlesbares_zaehlt_als_treffend(self):
        for ausdruck in ("a %", "((((", None, 7):
            self.assertTrue(schutz.sperrt_quelltext(ausdruck), repr(ausdruck))

    def test_einstieg_erkennt_beide_formen(self):
        self.assertTrue(schutz.ausdruck_gesperrt("a / b"))

        def gefaehrlich(args):
            return args["a"] % args["b"]

        self.assertTrue(schutz.ausdruck_gesperrt(gefaehrlich))

        def harmlos(args):
            return args["a"] + args["b"]

        self.assertFalse(schutz.ausdruck_gesperrt(harmlos))
        self.assertTrue(schutz.ausdruck_gesperrt(object()))  # unlesbar = dicht


class BytecodeSperre(unittest.TestCase):
    def _code(self, funktion) -> types.CodeType:
        self.assertIsInstance(funktion.__code__, types.CodeType)
        return funktion.__code__

    def test_jede_divisionsform_im_bytecode(self):
        def mod(a, b):
            return a % b

        def echt(a, b):
            return a / b

        def boden(a, b):
            return a // b

        def aufruf(a, b):
            return divmod(a, b)

        def methode(a, b):
            return a.__mod__(b)

        for funktion in (mod, echt, boden, aufruf, methode):
            self.assertTrue(schutz.sperrt_bytecode(self._code(funktion)),
                            funktion.__name__)

    def test_inplace_zuweisung(self):
        def inplace(a, b):
            a %= b
            return a

        def boden(a, b):
            a //= b
            return a

        def echt(a, b):
            a /= b
            return a

        for funktion in (inplace, boden, echt):
            self.assertTrue(schutz.sperrt_bytecode(self._code(funktion)),
                            funktion.__name__)

    def test_verschachtelte_lambda_wird_gefunden(self):
        def huell(a, b):
            return (lambda x, y: x % y)(a, b)

        def tief(a, b):
            def innen():
                return a - b if False else a / b
            return innen()

        for funktion in (huell, tief):
            self.assertTrue(schutz.sperrt_bytecode(self._code(funktion)),
                            funktion.__name__)

    def test_harmlose_funktion_bleibt_durchlaessig(self):
        def addieren(a, b):
            return a + b

        def vergleich(args):
            return args["a"] if args["b"] > 0 else -args["a"]

        for funktion in (addieren, vergleich):
            self.assertFalse(schutz.sperrt_bytecode(self._code(funktion)),
                             funktion.__name__)

    def test_kein_code_objekt_zaehlt_als_treffend(self):
        self.assertTrue(schutz.sperrt_bytecode("a % b"))
        self.assertTrue(schutz.sperrt_bytecode(None))


class SchildWirkung(unittest.TestCase):
    def setUp(self):
        self.ersatz = _Ersatz()
        self.basis = schutz.blockierungen()
        schutz.aufheben(self.ersatz)

    def tearDown(self):
        schutz.aufheben(self.ersatz)

    def test_schild_blockiert_ohne_das_original_zu_rufen(self):
        vor = schutz.blockierungen()
        urteil = schutz.aktivieren(self.ersatz)
        self.assertIn("ghsa", urteil)
        for ruf, ausdruck in ((self.ersatz.eval, "a % b"),
                              (self.ersatz.lambda_eval, lambda args: args[0] % 2)):
            with self.assertRaises(schutz.BildSperreError):
                ruf(ausdruck)
        self.assertEqual(self.ersatz.durchgereicht, [],
                         "der Schild hat durchgereicht – C-Instruktion erreichbar")
        self.assertGreaterEqual(schutz.blockierungen(), vor + 2)

    def test_schild_laesst_harmlose_arithmetik_durch(self):
        schutz.aktivieren(self.ersatz)
        self.assertEqual(self.ersatz.eval("a + b"), "original-eval")
        self.assertEqual(self.ersatz.lambda_eval(lambda args: args[0] + 1),
                         "original-lambda")
        self.assertEqual(len(self.ersatz.durchgereicht), 2)

    def test_schild_ist_idempotent(self):
        schutz.aktivieren(self.ersatz)
        erste = self.ersatz.eval
        schutz.aktivieren(self.ersatz)
        self.assertIs(erste, self.ersatz.eval,
                      "zweimal aktivieren hat das Original verloren")
        # Und das Original bleibt wiederherstellbar, nicht überschrieben.
        schutz.aufheben(self.ersatz)
        self.assertEqual(self.ersatz.eval("a % b"), "original-eval")

    def test_aufheben_stellt_uralt_wieder_her(self):
        uralt = self.ersatz.eval
        schutz.aktivieren(self.ersatz)
        self.assertIsNot(uralt, self.ersatz.eval)
        schutz.aufheben(self.ersatz)
        self.assertIs(uralt.__func__, self.ersatz.eval.__func__)

    def test_schildprobe_wirkt(self):
        self.assertTrue(schutz.schild_probe())

    def test_meldung_nennt_beide_wege_nach_vorn(self):
        schutz.aktivieren(self.ersatz)
        try:
            self.ersatz.eval("a / b")
        except schutz.BildSperreError as fehler:
            text = str(fehler)
        else:
            self.fail("keine Blockade")
        for teil in (schutz.GHSA, schutz.CVE, "entschaerfen", schutz.HEIL_VERSION):
            self.assertIn(teil, text)


class Zustand(unittest.TestCase):
    def test_zustand_schlüsselt_und_luegt_nicht(self):
        urteil = schutz.zustand()
        for schluessel in ("pillow", "verwundbar", "schild_aktiv", "schild_noetig",
                           "blockierungen", "heil_version", "ghsa", "cve",
                           "begruendung"):
            self.assertIn(schluessel, urteil)
        if urteil["pillow"] is None:
            self.assertFalse(urteil["schild_noetig"])
            self.assertFalse(urteil["verwundbar"])
        else:
            self.assertEqual(urteil["schild_noetig"],
                             schutz.ist_verwundbar(urteil["pillow"]))

    def test_aktivieren_ohne_pillow_ist_untätig(self):
        if schutz.pillow_fassung() is not None:
            self.skipTest("Pillow ist installiert – hier wird der echte Pfad geprüft")
        vor = schutz.zustand()
        self.assertEqual(schutz.aktivieren(), vor)
        schutz.aufheben()  # darf nicht fehlen


class Entkräftung(unittest.TestCase):
    """`entschaerfen` ist die dokumentierte Arbeitsumgehung – ohne PIL prüfbar."""

    class Bild:
        def __init__(self, mode, pixel):
            self.mode = mode
            self._pixel = list(pixel)

        def copy(self):
            return Entkräftung.Bild(self.mode, self._pixel)

        def getdata(self):
            return list(self._pixel)

        def putdata(self, werte):
            self._pixel = [int(w) for w in werte]

    def test_int32_min_wird_gehoben(self):
        bild = self.Bild("I", [schutz.INT32_MIN, 5, -1])
        self.assertTrue(schutz.enthaelt_int32_min(bild))
        geheilt = schutz.entschaerfen(bild)
        self.assertEqual(schutz._pixel_liste(geheilt),
                         [schutz.INT32_MIN_SICHER, 5, -1])
        self.assertFalse(schutz.enthaelt_int32_min(geheilt))
        self.assertEqual(schutz._pixel_liste(bild),
                         [schutz.INT32_MIN, 5, -1], "Original verändert")

    def test_bild_ohne_gefährlichen_wert_bleibt_unangetastet(self):
        bild = self.Bild("I", [1, 2, 3])
        self.assertFalse(schutz.enthaelt_int32_min(bild))
        self.assertEqual(schutz._pixel_liste(schutz.entschaerfen(bild)), [1, 2, 3])

    def test_andere_modi_werden_nicht_angetastet(self):
        bild = self.Bild("L", [schutz.INT32_MIN, 200])
        self.assertFalse(schutz.enthaelt_int32_min(bild))
        self.assertIs(schutz.entschaerfen(bild), bild)

    def test_getflattendata_vorzug_ohne_warnung(self):
        class Neu(self.Bild):
            def get_flattened_data(self):
                return list(self._pixel)

            def getdata(self):  # pragma: no cover - darf nicht mehr gerufen werden
                raise AssertionError("getdata in Pillow 14 verboten")

        self.assertEqual(schutz._pixel_liste(Neu("I", [1, 2])), [1, 2])


class LiveNachweis(unittest.TestCase):
    """Echte C-Instruktion: nur mit Pillow messbar, dann aber verbindlich."""

    def setUp(self):
        if schutz.pillow_fassung() is None:
            self.skipTest("Pillow nicht installiert – kein Live-Nachweis möglich")
        if not schutz.ist_verwundbar(schutz.pillow_fassung()):
            self.skipTest(f"Pillow {schutz.pillow_fassung()} ist bereits geheilt")

    def test_poc_ohne_schild_stürzt_die_C_Instruktion(self):
        """Der unbemannte Nachweis: bei 13.0.0 muss der Kindprozess sterben."""
        ergebnis = schutz.poc_ausfuehren(geschuetzt=False)
        self.assertTrue(ergebnis.get("ok"), ergebnis)
        if ergebnis.get("abgestuerzt"):
            self.assertIn(ergebnis["exit"], schutz._SIGFPE_EXITS, ergebnis)
        else:  # Plattform ohne SIGFPE: dann muss die C-Stelle zumindest erreicht werden
            self.assertIn("DURCHGELASSEN", str(ergebnis.get("ausgabe")), ergebnis)
        self.assertNotEqual(ergebnis["exit"], 0,
                            "PoC geht durch, als wäre nichts – Fassung geheilt?")

    def test_poc_mit_schild_wird_geblockt(self):
        """Mit Schild: Prozess lebt, Aufruf wird vorher abgewiesen."""
        ergebnis = schutz.poc_ausfuehren(geschuetzt=True)
        self.assertTrue(ergebnis.get("ok"), ergebnis)
        self.assertFalse(ergebnis.get("abgestuerzt"), ergebnis)
        self.assertEqual(ergebnis["exit"], 0, ergebnis)
        self.assertIn("GEBLOCKT: BildSperreError", str(ergebnis.get("ausgabe")),
                      ergebnis)


class Selbsttest(unittest.TestCase):
    def test_selftest_des_moduls_gruen(self):
        self.assertEqual(schutz.selftest(), 0)

    def test_poc_vorlage_ist_der_advisory_absturz(self):
        """Die Vorlage muss den PoC des Advisory enthalten - sonst beweist sie nichts."""
        for teil in ('Image.new("I"', 'args["a"] % args["b"]',
                     "ImageMath.lambda_eval", "__INT32_MIN__"):
            self.assertIn(teil, schutz.POC_VORLAGE, teil)
        gesetzes = schutz.POC_VORLAGE.replace("__INT32_MIN__", str(schutz.INT32_MIN))
        self.assertIn(str(schutz.INT32_MIN), gesetzes)
        self.assertIn("putpixel((0, 0), -1)", gesetzes)
        self.assertTrue(schutz._SIGFPE_EXITS & {-8, 136},
                        "SIGFPE-Exitcodes fehlen - ein Absturz ginge als Erfolg durch")

    def test_schild_marke_und_zahlen_zum_Advisory(self):
        self.assertEqual(schutz.GHSA, "GHSA-rr9w-vmjp-9cg9")
        self.assertIn("GHSA-fmhg-jj2c-g77v", schutz.GHSA_DUPLIKATE)
        self.assertEqual(schutz.CVE, "CVE-2026-137940")
        self.assertEqual(schutz.VERWUNDBAR_BIS, "13.0.0")
        self.assertEqual(schutz.HEIL_VERSION, "13.1.0")
        self.assertEqual(schutz.INT32_MIN, -(2 ** 31))
        self.assertTrue(schutz.ist_verwundbar(schutz.VERWUNDBAR_BIS))


if __name__ == "__main__":
    unittest.main(verbosity=2)
