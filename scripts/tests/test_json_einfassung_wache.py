"""Regressionen für die JSON-Einfassung: Chimären, halbe Zeilen, Belegkette.

DER FALL, DEN DIESE TESTS FESTHALTEN (02.12.2026)
=================================================
`main` war an drei Stellen gleichzeitig rot, jede mit demselben Muster
„zwei Fassungen in einer Datei“:

  * `package.json` mit `"ws": ">=8.23.0"` und `"ws": "8.23.1"` (kein Komma)
    → ungültiges JSON, fällt sofort auf;
  * `data/abhaengigkeits_schutz_vertrag.json` mit doppeltem `seit`
    → GÜLTIGES JSON, fällt NUR einer Schlüsselprüfung auf;
  * `data/abhaengigkeits_schutz_belege.jsonl` mit doppeltem `seq`
    → Wettlauf beim Anhängen.

Der zweite Fall ist der gefährliche: `json.loads` ist zufrieden, die Datei
sieht gesund aus, und die zweite Fassung gewinnt still. Genau deshalb prüft
die Wache die Einfassung (doppelte Schlüssel) und nicht nur die Syntax.
"""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from scripts import json_einfassung_wache as wache


def _git(root: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=root, check=True,
                   stdout=subprocess.PIPE, stderr=subprocess.PIPE)


class EinfassungTest(unittest.TestCase):
    def test_gueltiges_json_ist_kein_befund(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            p = root / "gut.json"
            p.write_text('{"a": {"x": 1}, "b": [1, 2]}\n', encoding="utf-8")
            self.assertEqual(wache.pruefe_datei(p, root), [])

    def test_zwei_fassungen_in_gueltigem_json(self):
        """Der Vertrag vom 02.12.: doppeltes `seit`, JSON bleibt gültig."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            p = root / "vertrag.json"
            p.write_text(
                '{\n  "npm:ws": {\n    "seit": "2026-12-01",\n'
                '    "seit": "2026-12-02"\n  }\n}\n', encoding="utf-8")
            json.loads(p.read_text(encoding="utf-8"))   # Vorbedingung: gültig
            treffer = wache.pruefe_datei(p, root)
            self.assertTrue(treffer)
            self.assertIn("J2", treffer[0])
            self.assertIn("seit", treffer[0])

    def test_fehlendes_komma_ist_j1(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            p = root / "package.json"
            p.write_text(
                '{\n  "overrides": {\n    "ws": ">=8.23.0"\n'
                '    "ws": "8.23.1"\n  }\n}\n', encoding="utf-8")
            treffer = wache.pruefe_datei(p, root)
            self.assertTrue(treffer)
            self.assertIn("J1", treffer[0])
            # Die Ursache (doppelter Schlüssel) wird mitgenannt, der Fix ist
            # derselbe – sonst repariert jemand nur das Komma.
            self.assertIn("ws", treffer[0])

    def test_gleicher_schluessel_in_verschiedenen_objekten_ist_kein_befund(self):
        """Gegenprobe gegen den Fehlalarm: Listen wiederholen Schlüssel."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            p = root / "liste.json"
            p.write_text(
                '{\n  "eintraege": [\n    {\n      "name": "a",\n'
                '      "wert": 1\n    },\n    {\n      "name": "b",\n'
                '      "wert": 2\n    }\n  ]\n}\n', encoding="utf-8")
            self.assertEqual(wache.pruefe_datei(p, root), [])
            self.assertEqual(wache.benachbarte_doppelte(p.read_text(encoding="utf-8")), [])

    def test_benachbarte_schluessel_finden_den_taeter_im_kaputten_json(self):
        text = ('{\n  "overrides": {\n    "ws": ">=8.23.0"\n'
                '    "ws": "8.23.1"\n  }\n}\n')
        self.assertEqual(wache.benachbarte_doppelte(text), ["ws"])

    def test_halb_angehaengte_jsonl_zeile(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            p = root / "belege.jsonl"
            p.write_text('{"seq": 1}\n{"seq": 2', encoding="utf-8")
            treffer = wache.pruefe_datei(p, root)
            self.assertEqual(len(treffer), 1)
            self.assertIn(":2:", treffer[0])

    def test_saubere_jsonl(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            p = root / "belege.jsonl"
            p.write_text('{"seq": 1}\n{"seq": 2}\n', encoding="utf-8")
            self.assertEqual(wache.pruefe_datei(p, root), [])

    def test_ausnahmen_sind_eng(self):
        for pfad in ("node_modules/x/package.json", "public/a.json",
                     "themes/t/data.json", "tools/wrangler/.wrangler/x.json"):
            self.assertTrue(wache.ist_ausgenommen(pfad), pfad)
        for pfad in ("data/abhaengigkeits_schutz_vertrag.json",
                     "cloudflare/klick-zaehler/package.json",
                     "package.json"):
            self.assertFalse(wache.ist_ausgenommen(pfad), pfad)


class SammelTest(unittest.TestCase):
    def _repo(self, root: Path) -> None:
        _git(root, "init")
        _git(root, "config", "user.email", "test@example.org")
        _git(root, "config", "user.name", "Test")

    def test_staged_prueft_den_index_nicht_den_arbeitsbaum(self):
        """Ein halbfertiger Arbeitsbaum darf den Commit nicht bewerten."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._repo(root)
            (root / "data").mkdir()
            (root / "data" / "gut.json").write_text('{"a": 1}\n', encoding="utf-8")
            _git(root, "add", "data/gut.json")
            _git(root, "commit", "-m", "base")
            # Index bleibt sauber, der Arbeitsbaum bekommt die Chimäre.
            (root / "data" / "gut.json").write_text(
                '{"a": 1, "a": 2}\n', encoding="utf-8")
            self.assertEqual(wache.json_dateien(root, staged=True), [])
            self.assertEqual(wache.pruefen(root, staged=True), [])
            # Erst wenn sie gestagt ist, wird sie zum Commit-Befund.
            _git(root, "add", "data/gut.json")
            self.assertEqual(len(wache.pruefen(root, staged=True)), 1)

    def test_index_bytes_statt_arbeitsbaum_in_beide_richtungen(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._repo(root)
            p = root / "probe.json"
            p.write_text('{"a": 1}\n', encoding="utf-8")
            _git(root, "add", "probe.json")
            _git(root, "commit", "-m", "base")
            p.write_text('{"a": 1, "a": 2}\n', encoding="utf-8")
            _git(root, "add", "probe.json")
            p.write_text('{"a": 3}\n', encoding="utf-8")
            self.assertTrue(any("J2" in x for x in wache.pruefen(root, staged=True)))
            p.write_text('{"a": 4}\n', encoding="utf-8")
            _git(root, "add", "probe.json")
            p.write_text('{"a": 1, "a": 2}\n', encoding="utf-8")
            self.assertEqual(wache.pruefen(root, staged=True), [])
            p.unlink()  # unstaged Löschung darf Indexprüfung nicht unterdrücken
            self.assertEqual(wache.pruefen(root, staged=True), [])

    def test_push_prueft_head_und_nicht_den_arbeitsbaum(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._repo(root)
            p = root / "probe.json"
            p.write_text('{"ok": 1}\n', encoding="utf-8")
            _git(root, "add", "probe.json")
            _git(root, "commit", "-m", "base")
            p.write_text('{"x": 1, "x": 2}\n', encoding="utf-8")
            _git(root, "add", "probe.json")
            _git(root, "commit", "-m", "broken")
            p.write_text('{"ok": 2}\n', encoding="utf-8")
            self.assertTrue(any("J2" in x for x in wache.pruefen(root, gegen="HEAD~1")))
            self.assertTrue(any("J2" in x for x in wache.pruefen(root, head=True)))
            p.write_text('{"ok": 3}\n', encoding="utf-8")
            _git(root, "add", "probe.json")
            _git(root, "commit", "-m", "fixed")
            p.write_text('{"x": 1, "x": 2}\n', encoding="utf-8")
            self.assertEqual(wache.pruefen(root, gegen="HEAD~1"), [])

    def test_ledger_aus_index_geprueft(self):
        import abhaengigkeits_selbstheilung as heiler
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._repo(root)
            p = root / wache.BELEGKETTE
            p.parent.mkdir()
            leer = heiler.Messbild(0, [], [], [])
            heiler.haenge_beleg_an(p, klasse="GEHEILT", befund_id="a", vorher=leer,
                nachher=leer, geheilte_ghsa=[], schritte=[], install_skript_pakete=[], gruende=[])
            _git(root, "add", str(wache.BELEGKETTE))
            _git(root, "commit", "-m", "base")
            clean = p.read_text(encoding="utf-8")
            zeile = json.loads(clean)
            zeile["seq"] = 2
            p.write_text(json.dumps(zeile) + "\n", encoding="utf-8")
            _git(root, "add", str(wache.BELEGKETTE))
            p.write_text(clean, encoding="utf-8")
            self.assertTrue(any("J4" in x for x in wache.pruefen(root, staged=True)))

    def test_jsonl_wert_muss_objekt_sein(self):
        self.assertTrue(any("J3" in x for x in wache.pruefe_text('[1, 2]\n', 'data/x.jsonl')))
        self.assertEqual(wache.pruefe_text('{"liste": [1, 2]}\n', 'data/x.jsonl'), [])

    def test_sonderzeichen_pfad_und_typwechsel(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._repo(root)
            p = root / "ä\n sonder\t.json"
            p.write_text('{"a": 1}\n', encoding="utf-8")
            _git(root, "add", p.name)
            _git(root, "commit", "-m", "base")
            p.write_text('{"a": 1, "a": 2}\n', encoding="utf-8")
            _git(root, "add", p.name)
            self.assertTrue(any("J2" in x for x in wache.pruefen(root, staged=True)))
            p.unlink()
            p.symlink_to('"kein JSON-Inhalt"')
            _git(root, "add", p.name)
            self.assertTrue(any("J0" in x for x in wache.pruefen(root, staged=True)))
            _git(root, "commit", "-m", "symlink")
            self.assertTrue(any("J0" in x for x in wache.pruefen(root, gegen="HEAD~1")))
            self.assertTrue(any("J0" in x for x in wache.pruefen(root, head=True)))

    def test_import_veraendert_bytecode_schalter_nicht(self):
        import os
        import sys
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
        code = ("import sys; sys.dont_write_bytecode=False; "
                "from scripts import json_einfassung_wache as w; "
                "assert not sys.dont_write_bytecode; w._lade_heiler(); "
                "assert not sys.dont_write_bytecode")
        subprocess.run([sys.executable, "-c", code], cwd=Path(__file__).resolve().parents[2],
                       env=env, check=True)

    def test_ungueltiges_utf8_ist_werkzeugfehler(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._repo(root)
            p = root / "probe.json"
            p.write_text('{}\n', encoding="utf-8")
            _git(root, "add", p.name)
            _git(root, "commit", "-m", "base")
            p.write_bytes(b'\xff')
            _git(root, "add", p.name)
            self.assertEqual(wache.main(["--root", str(root), "--staged"]), 2)

    def test_geaendert_grenzt_auf_den_diff_ein(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._repo(root)
            (root / "alt.json").write_text('{"a": 1, "a": 2}\n', encoding="utf-8")
            (root / "neu.json").write_text('{"b": 1, "b": 2}\n', encoding="utf-8")
            _git(root, "add", "alt.json")
            _git(root, "commit", "-m", "base")
            _git(root, "add", "neu.json")
            _git(root, "commit", "-m", "zwei")
            # HEAD~1..HEAD enthält nur neu.json; der Altbestand wird nicht
            # erneut gemeldet (sonst wäre die Wache im Diff-Modus nutzlos).
            treffer = wache.pruefen(root, gegen="HEAD~1")
            self.assertEqual(len(treffer), 1)
            self.assertIn("neu.json", treffer[0])

    def test_prueffehler_ist_exit_2_nicht_exit_0(self):
        """Fail-closed: ein kaputter Aufruf darf nicht als „sauber“ gelten."""
        with tempfile.TemporaryDirectory() as tmp:
            leer = Path(tmp) / "kein_repo"
            leer.mkdir()
            self.assertEqual(wache.main(["--root", str(leer), "--check"]), 2)


class BelegketteTest(unittest.TestCase):
    def test_zerrissene_kette_ist_befund(self):
        """Der Wettlauf vom 02.12.: zwei Läufe lesen denselben Kopf."""
        import abhaengigkeits_selbstheilung as heiler

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "data").mkdir()
            kette = root / wache.BELEGKETTE
            leer = heiler.Messbild(0, [], [], [])
            for _ in range(2):
                heiler.haenge_beleg_an(
                    kette, klasse="GEHEILT", befund_id="t", vorher=leer,
                    nachher=leer, geheilte_ghsa=[], schritte=["p"],
                    install_skript_pakete=[], gruende=["p"],
                    zeit_utc="2026-12-04T00:00:00Z", lauf_id="l")
            self.assertEqual(wache.pruefe_belegkette(root), [])

            zeilen = kette.read_text(encoding="utf-8").splitlines()
            letzte = json.loads(zeilen[-1])
            letzte["seq"] = 1          # doppelter Kopf, Kette reißt
            zeilen[-1] = json.dumps(letzte, sort_keys=True, ensure_ascii=False)
            kette.write_text("\n".join(zeilen) + "\n", encoding="utf-8")
            treffer = wache.pruefe_belegkette(root)
            self.assertTrue(treffer)
            self.assertIn("J4", treffer[0])

    def test_selftest_laeuft_durch(self):
        self.assertEqual(wache.main(["--selftest"]), 0)


if __name__ == "__main__":
    unittest.main()
