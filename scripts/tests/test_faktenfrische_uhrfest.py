#!/usr/bin/env python3
"""Uhr-Festigkeit der Faktenfrische-Wirkungsprobe (Dauerheilung, 15.12.2026).

DER BEFUND
==========
`selftest_runner.py` stellte die Uhr um 97 und 1461 Tage vor. Die
Offline-Wirkungsprobe in `scripts/faktenfrische.py` erwartete danach weiter
ein `faktencheck:`-Datum mit dem Literal `2026-`, während der echte
Schreibpfad `heute()` las. Unter der fremden Uhr stand `2027-` bzw. `2030-`
im Frontmatter – Exit 1, ohne dass jemand den Code angefasst hatte.

DER VERTRAG DIESER TESTS
=========================
* Der Selbsttest läuft unter einem EINGEFRORENEN Testdatum, nicht unter der
  Wanduhr und nicht unter der äußeren Uhr-Probe des Runners.
* Fixtures werden relativ zum Testdatum gebaut; ihre mtime wird absolut
  gestempelt (`selftest_clock.stempel`).
* Der Schreibpfad nimmt `stichtag`/`pruefdatum`/`erzeugt` an. `heute()` ist
  nur während des Selbsttests gefroren; Produktion liest weiter die Wanduhr.
* `wirkungsprobe()` bleibt unter +97 und +1461 Tagen grün und schreibt genau
  das Testdatum – nie eine feste Jahreszahl.

Diese Datei ist bewusst ein Testmodul und kein `scripts/*.py --selftest`:
Der Runner prüft sie über `selftest_clock --trap-discover scripts/tests`.
"""
from __future__ import annotations

import contextlib
import datetime as dt
import io
import unittest

from scripts import faktenfrische as ff
from scripts import park_state
from scripts import selftest_clock as clock


def _instant(tag: dt.date) -> dt.datetime:
    return dt.datetime.combine(tag, clock.MITTAG, tzinfo=dt.timezone.utc)


class FaktenfrischeUhrfest(unittest.TestCase):
    def test_selftest_bleibt_unter_vorgestellter_uhr_gruen(self):
        """+97 und +1461 Tage: der Selbsttest darf nicht am Kalender kleben."""
        for tage in (97, 1461):
            fremd = dt.datetime(2027, 3, 22, 12, 0,
                                tzinfo=dt.timezone.utc) + dt.timedelta(
                                    days=tage - 97)
            with self.subTest(tage=tage), \
                    clock.uhr(fremd, clock.MODUS_VERSCHOBEN), \
                    contextlib.redirect_stdout(io.StringIO()), \
                    contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(ff.selftest(), 0)

    def test_wirkungsprobe_schreibt_jedes_testdatum(self):
        """Schalttag und +4-Jahre-Klasse inklusive – kein `2026-`-Literal."""
        ff._WIRKUNGSPROBE_ERGEBNIS.clear()
        for tag in ff.SELFTEST_TESTDATEN:
            with self.subTest(testdatum=tag.isoformat()), \
                    clock.uhr(_instant(tag), clock.MODUS_VERSCHOBEN), \
                    contextlib.redirect_stdout(io.StringIO()), \
                    contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(ff.wirkungsprobe(tag), 0)

    def test_heute_ist_nur_im_selftest_gefroren(self):
        """Produktionsverhalten bleibt erhalten; der Selbsttest pinnt die Uhr."""
        fremd = ff.SELFTEST_TESTDATUM + dt.timedelta(days=400)
        # `module=[ff]`: auch ein vorher importiertes Modul hält sonst das
        # echte `datetime`-Objekt und liest an der fremden Uhr vorbei.
        with clock.uhr(_instant(fremd), clock.MODUS_VERSCHOBEN, module=[ff]):
            self.assertEqual(ff.heute(), fremd)
            with ff._selftest_uhr():
                self.assertEqual(ff.heute(), ff.SELFTEST_TESTDATUM)
                self.assertEqual(ff.jetzt_utc(),
                                 f"{ff.SELFTEST_TESTDATUM.isoformat()} 12:00 UTC")
            self.assertEqual(ff.heute(), fremd)

    def test_stichtag_wird_in_den_schreibpfad_getragen(self):
        """`verarbeite_seite` reicht den Stichtag als ISO-Datum weiter."""
        tag = dt.date(2028, 2, 29)
        self.assertEqual(ff._pruefdatum(stichtag=tag), tag)
        self.assertEqual(ff._pruefdatum(pruefdatum=tag.isoformat()), tag)
        self.assertEqual(ff._pruefzeit(stichtag=tag),
                         f"{tag.isoformat()} 12:00 UTC")

    def test_park_state_liest_injizierten_stichtag(self):
        """Auch die Re-Queue-Altersrechnung braucht keine echte Wanduhr."""
        tag = dt.date(2028, 2, 29)
        demoted = (tag - dt.timedelta(days=14)).isoformat() + "T00:00:00Z"
        roh = ('---\ndraft: true\n'
               f'cadence_demoted: "{demoted}"\n'
               'cadence_grund: "faktenfrische: Test"\n---\nText.\n')
        zustand = park_state.read(roh, today=tag)
        self.assertEqual(zustand["state"], "hold")
        self.assertEqual(zustand["age_days"], 14)

    def test_absoluter_stempel_ist_tagtreu(self):
        """`stempel` setzt mtime absolut – auch unter einer fremden Uhr."""
        import tempfile
        from pathlib import Path

        tag = dt.date(2031, 5, 4)
        with tempfile.TemporaryDirectory() as tmp, \
                clock.uhr(_instant(tag), clock.MODUS_VERSCHOBEN):
            pfad = Path(tmp) / "fixture.md"
            pfad.write_text("x", encoding="utf-8")
            clock.stempel(str(pfad), tag - dt.timedelta(days=97))
            self.assertEqual(clock.tag_von(str(pfad)),
                             tag - dt.timedelta(days=97))


if __name__ == "__main__":
    unittest.main()
