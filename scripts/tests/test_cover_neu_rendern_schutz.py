#!/usr/bin/env python3
"""Der Schutz steht vor der Warteschlange (28.12.2026).

DER ANLASS IST EIN SCHADEN, KEIN VERDACHT
-----------------------------------------
Die vier Cover, die am 27.12. als befristete Ausnahme eingetragen wurden,
standen noch in `data/cover_render_queue.json`. Der nächste Lauf der Kette
(52263669051, Commit f98674f) hat sie deshalb **neu gerendert**: Die Ausnahme
hatte die Wache stillgelegt, nicht die Schreibstelle. Ergebnis: Beleg und
Bild passten zueinander und die Wache war grün – nur war das Bild nicht mehr
das, das die Ausnahme beschreiben sollte. Ein Schutz, der nur die Prüfung
abschaltet, ist eine Einladung zum Überschreiben.

Diese Tests halten die drei Regeln fest, die daraus folgen:

1. Geschützt ist die Vereinigung aus deklarierten KI-Covers
   (`protected_paths()`) und aktiven Ausnahmen (`render_ausnahmen()`).
2. Ein ausdrücklich mit `--nur` angefordertes geschütztes Cover wird
   ABGELEHNT (Exit 2) – kein stiller Teilerfolg.
3. Ein geschützter Eintrag in der Warteschlange wird nicht gerendert und
   fällt aus der Warteschlange, damit der nächste Lauf ihn nicht wieder
   anfordert.
"""
from __future__ import annotations

import datetime as dt
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path
from unittest import mock

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

import cover_neu_rendern as cnr  # noqa: E402
import ki_cover_herkunft as kh  # noqa: E402
import pillow_werkbank  # noqa: E402


class SchutzTest(unittest.TestCase):
    def test_deklariertes_ki_cover_und_ausnahme_sperren(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "data").mkdir()
            (root / "static/images/covers").mkdir(parents=True)
            (root / "static/images/covers/ki-post.jpg").write_bytes(b"KI-original")
            post = root / "content/posts/ki-post/index.md"
            post.parent.mkdir(parents=True)
            post.write_text(textwrap.dedent('''\
                ---
                title: KI-Post
                cover:
                  image: "images/covers/ki-post.jpg"
                  ai_generated: true
                ---
                Text
                '''), encoding="utf-8")
            # RELATIVE Daten (Uhr-Probe!): Die Uhr-Probe stellt die Uhr um
            # 97 Tage vor - feste Daten liefen damit in eine abgelaufene
            # Ausnahme und der Test wurde selbst zum Datumsbefund (Lauf
            # 52274989801). Heute +/- Versatz bleibt unter jeder Vorstellung
            # gleich weit von der Grenze.
            heute = dt.date.today()
            aktiv_bis = (heute + dt.timedelta(days=180)).isoformat()
            abgelaufen_am = (heute - dt.timedelta(days=1)).isoformat()
            (root / "data" / "cover_render_ausnahmen.yaml").write_text(
                'ausnahmen:\n'
                '  - slug: "ausnahme-post"\n'
                '    grund: "im CI-Renderer nicht pixelgleich reproduzierbar"\n'
                f'    geprueft_am: "{heute.isoformat()}"\n'
                f'    pruefung: "{aktiv_bis}"\n'
                '  - slug: "abgelaufen-post"\n'
                '    grund: "abgelaufene Ausnahme als Negativprobe im Test"\n'
                f'    geprueft_am: "{heute.isoformat()}"\n'
                f'    pruefung: "{abgelaufen_am}"\n', encoding="utf-8")

            schutz = cnr._geschuetzte_cover(root)

            self.assertIn("ki-post", schutz, "deklariertes KI-Cover nicht gesch\u00fctzt")
            self.assertIn("ausnahme-post", schutz, "aktive Ausnahme nicht geschützt")
            self.assertNotIn("abgelaufen-post", schutz,
                             "abgelaufene Ausnahme darf nicht schützen")

    def test_jede_aktive_ausnahme_ist_fuer_den_renderer_gesperrt(self):
        """Die Kopplung selbst: Ausnahme ohne Sperre wäre der alte Fehler."""
        schutz = cnr._geschuetzte_cover()
        for slug in kh.render_ausnahmen():
            self.assertIn(slug, schutz,
                          f"Ausnahme {slug} schützt das Bild nicht vor dem Renderer")

    def test_explizit_angefordertes_geschuetztes_cover_wird_abgelehnt(self):
        # WERKBANK (#1794): Der Riegel steht vor allem anderen und würde hier
        # mit Exit 2 antworten – richtig, aber nicht der Fall, den dieser Test
        # meint. Er prüft den Schutz geschützter Cover, also wird der Riegel
        # erlaubt; sein eigenes Verhalten steht in test_pillow_werkbank.py.
        with mock.patch.object(pillow_werkbank, "verlangen", return_value=0), \
             mock.patch.object(cnr, "_geschuetzte_cover",
                               return_value={"x": "befristete Ausnahme"}), \
             mock.patch.object(cnr, "abweichungen") as messung:
            code = cnr.main(["--ja", "--nur", "x"])
        self.assertEqual(code, 2, "geschütztes Cover wurde nicht abgelehnt")
        messung.assert_not_called()

    def test_geschuetzter_warteschlangen_eintrag_wird_uebersprungen(self):
        geschrieben = []

        def merken(offen, erledigt):
            geschrieben.append(list(offen))

        with mock.patch.object(pillow_werkbank, "verlangen", return_value=0), \
             mock.patch.object(cnr, "_geschuetzte_cover",
                               return_value={"b": "befristete Ausnahme"}), \
             mock.patch.object(cnr, "queue_lesen", return_value=["a", "b"]), \
             mock.patch.object(cnr, "queue_schreiben", side_effect=merken), \
             mock.patch.object(cnr, "abweichungen",
                               return_value=(["a"], [], 1)), \
             mock.patch.object(cnr, "_lauf", return_value=0) as lauf:
            code = cnr.main(["--ja"])

        self.assertEqual(code, 0)
        gerendert = [a for c in lauf.call_args_list for a in c.args[0]]
        self.assertIn("a", gerendert)
        self.assertNotIn("b", gerendert, "geschütztes Cover wurde gerendert")
        self.assertTrue(geschrieben, "Warteschlange wurde nicht bereinigt")
        self.assertNotIn("b", geschrieben[0], "geschützter Eintrag blieb in der Warteschlange")

    def test_ohne_geschuetzte_teilt_und_verliert_nichts(self):
        erlaubt, gesperrt = cnr.ohne_geschuetzte(["a", "b", "c"], {"b": "Grund"})
        self.assertEqual(erlaubt, ["a", "c"])
        self.assertEqual(gesperrt, ["b"])


if __name__ == "__main__":
    unittest.main()
