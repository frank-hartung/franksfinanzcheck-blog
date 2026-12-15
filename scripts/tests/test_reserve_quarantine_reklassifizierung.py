"""Regressionen: gespeicherte Reserve-Klassen sind Cache, nicht SSOT."""
from __future__ import annotations

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import reserve_blocker_klassen as bk  # noqa: E402
import reserve_quarantine as rq  # noqa: E402


QUELLENFUND = (
    "Quellen-Gate nicht bestanden: Quellenbasis fehlt im Frontmatter "
    "(quellen) – veröffentlichte Ratgeber brauchen eine belegte Quellenbasis"
)


class QuarantineReklassifizierungTests(unittest.TestCase):
    def _statefile(self, root: Path, state: dict) -> Path:
        path = root / "reserve-quarantine.json"
        path.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n",
                        encoding="utf-8")
        return path

    def test_stale_unheilbar_wird_persistent_aus_der_ssot_geheilt(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = self._statefile(root, {
                "2026-12-14-quellen": {
                    "grund": QUELLENFUND, "klasse": bk.UNHEILBAR,
                    "hits": 1, "signatur": rq.signatur(QUELLENFUND),
                },
            })
            geaendert = rq.reklassifiziere(path=path)
            state = json.loads(path.read_text(encoding="utf-8"))
            record = state["2026-12-14-quellen"]
            self.assertEqual(geaendert, ["2026-12-14-quellen"])
            self.assertEqual(record["klasse"], bk.HEILBAR)
            self.assertEqual(record["heiler"], ["faktenfrische.py"])
            self.assertEqual(record["klassen_korrigiert"]["war"], bk.UNHEILBAR)
            self.assertEqual(record["klassen_korrigiert"]["ist"], bk.HEILBAR)

    def test_heiler_cache_wird_auch_bei_unveraenderter_klasse_geheilt(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self._statefile(Path(tmp), {
                "2026-12-14-quellen": {
                    "grund": QUELLENFUND, "klasse": bk.HEILBAR,
                    "hits": 1, "signatur": rq.signatur(QUELLENFUND),
                    "heiler": None,
                },
            })
            self.assertEqual(rq.reklassifiziere(path=path),
                             ["2026-12-14-quellen"])
            record = json.loads(path.read_text(encoding="utf-8"))["2026-12-14-quellen"]
            self.assertEqual(record["heiler"], ["faktenfrische.py"])
            self.assertNotIn("klassen_korrigiert", record)

    def test_unbekannter_fund_faellt_fail_closed_nicht_auf_unheilbar(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self._statefile(Path(tmp), {
                "2026-12-14-neu": {
                    "grund": "neue, noch nicht klassifizierte Gate-Regel",
                    "klasse": bk.UNHEILBAR, "hits": 2,
                },
            })
            rq.reklassifiziere(path=path)
            record = json.loads(path.read_text(encoding="utf-8"))["2026-12-14-neu"]
            self.assertEqual(record["klasse"], "unbekannt")
            self.assertEqual(record["heiler"], [])
            self.assertFalse(bk.gate_befund_ausmusterbar(record["grund"])[0])

    def test_record_reklassifiziert_vor_seiner_quarantaeneentscheidung(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            posts = root / "posts"
            slug = "2026-12-14-quellen"
            article_dir = posts / slug
            article_dir.mkdir(parents=True)
            article = article_dir / "index.md"
            article.write_text(
                '---\ntitle: "Quellen-Test"\ndraft: true\nreserve: true\n'
                '---\n\nText.\n', encoding="utf-8")
            path = self._statefile(root, {
                slug: {"grund": QUELLENFUND, "klasse": bk.UNHEILBAR,
                       "hits": 0, "signatur": rq.signatur(QUELLENFUND)},
            })
            blocked = rq.record(
                [{"slug": slug, "ready": False, "reason": QUELLENFUND}],
                state_path=path, posts_dir=posts, apply=True, run_key="run:test")
            state = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual([], blocked)
            self.assertEqual(state[slug]["klasse"], bk.HEILBAR)
            self.assertEqual(state[slug]["heiler"], ["faktenfrische.py"])
            self.assertIn("reserve: true", article.read_text(encoding="utf-8"))
            self.assertNotIn("reserve_blocked", article.read_text(encoding="utf-8"))

    def test_cli_reklassifiziere_nutzt_den_injizierten_state_pfad(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            selected = self._statefile(root, {
                "2026-12-14-quellen": {
                    "grund": QUELLENFUND, "klasse": bk.UNHEILBAR,
                    "hits": 1,
                },
            })
            default_state = root / "should-not-exist.json"
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                code = rq.main(["--reklassifiziere", "--state", str(selected), "--json"])
            self.assertEqual(code, 0)
            self.assertIn('"anzahl": 1', output.getvalue())
            self.assertFalse(default_state.exists())
            self.assertEqual(
                json.loads(selected.read_text(encoding="utf-8"))[
                    "2026-12-14-quellen"]["klasse"], bk.HEILBAR)

    def test_dry_run_schreibt_weder_reklassifizierung_noch_quarantaenezustand(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            posts = root / "posts"
            slug = "2026-12-14-quellen"
            article_dir = posts / slug
            article_dir.mkdir(parents=True)
            (article_dir / "index.md").write_text(
                '---\ntitle: "Quellen-Test"\ndraft: true\nreserve: true\n'
                '---\n\nText.\n', encoding="utf-8")
            path = self._statefile(root, {
                slug: {"grund": QUELLENFUND, "klasse": bk.UNHEILBAR,
                       "hits": 0, "signatur": rq.signatur(QUELLENFUND)},
            })
            rq.record(
                [{"slug": slug, "ready": False, "reason": QUELLENFUND}],
                state_path=path, posts_dir=posts, apply=False, run_key="run:dry")
            self.assertEqual(
                json.loads(path.read_text(encoding="utf-8"))[slug]["klasse"],
                bk.UNHEILBAR)
            self.assertIn("reserve: true",
                          (article_dir / "index.md").read_text(encoding="utf-8"))

    def test_reklassifizierung_ist_idempotent(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self._statefile(Path(tmp), {
                "2026-12-14-quellen": {
                    "grund": QUELLENFUND, "klasse": bk.UNHEILBAR,
                    "hits": 1,
                },
            })
            self.assertEqual(rq.reklassifiziere(path=path), ["2026-12-14-quellen"])
            before = path.read_bytes()
            self.assertEqual(rq.reklassifiziere(path=path), [])
            self.assertEqual(path.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
