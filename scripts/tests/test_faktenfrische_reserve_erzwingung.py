"""Regressionsverträge für die #1570-Faktenfrische-Auswahl und Hold-Queue.

Offline, ohne Artikel im echten Korpus zu ändern. Diese Tests sichern den
Einzeldatei-Auftrag, die begrenzte Hold-Quote, die EDF-Restqueue und die
separate, verlustfreie Serialisierung der Faktenfrische-Cadence-Holds.
"""
from __future__ import annotations

import datetime as dt
import json
import sys
import tempfile
import unittest
from contextlib import ExitStack
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import faktenfrische as ff  # noqa: E402


STICHTAG = dt.date(2026, 12, 15)


def artikel(slug: str, *, hold: bool = False, live: bool = False,
            faktencheck: dt.date | None = None) -> dict:
    """Kleines Article-Objekt; `roh` ist der tatsächliche Park-State-Beleg."""
    draft = "false" if live else "true"
    park = ""
    if hold:
        park = ('cadence_demoted: "2026-12-01T00:00:00Z"\n'
                'cadence_grund: "faktenfrische: Quellenbasis fehlt"\n')
    factcheck_line = (f"faktencheck: {faktencheck.isoformat()}\n"
                      if faktencheck else "")
    return {
        "slug": slug,
        "titel": slug,
        "beschreibung": "",
        "keywords": [],
        "pillar": "",
        "faktencheck": faktencheck,
        "roh": f'---\ntitle: "{slug}"\ndraft: {draft}\n{factcheck_line}{park}---\n\nText.\n',
    }


def faellig(art: dict, *, ist_faellig: bool = False,
            restlaufzeit: int | None = 30, frist: dt.date | None = None) -> dict:
    return {
        "faellig": ist_faellig,
        "restlaufzeit": restlaufzeit,
        "frist": frist or STICHTAG + dt.timedelta(days=30),
        "prio": 0 if art.get("faktencheck") is None else 2,
        "grund": "Erstrecherche" if art.get("faktencheck") is None else "Frist",
    }


def georeife(_art: dict) -> dict:
    return {"prozent": 50, "offen": []}


class FaktenfrischeArbeitsvorrat(unittest.TestCase):
    def auswerten(self, articles, status_by_slug, **kwargs):
        with patch.object(ff, "geo_reife", side_effect=georeife), \
                patch.object(ff, "faelligkeit",
                             side_effect=lambda art, _cfg, _tag:
                             status_by_slug[art["slug"]]):
            return ff.arbeitsvorrat(articles, {}, STICHTAG, **kwargs)

    def test_einzeldatei_erzwingt_genau_einen_frischen_artikel(self):
        target = artikel("2026-12-01-frisch")
        faelligkeit = {target["slug"]: faellig(target, ist_faellig=False,
                                               restlaufzeit=30)}
        kandidaten, vorlauf, holds, _, _ = self.auswerten(
            [target], faelligkeit, erzwinge=True)
        self.assertEqual([target], kandidaten)
        self.assertTrue(target["_erzwinge_faktenfrische"])
        self.assertEqual([], vorlauf)
        self.assertEqual([], holds)

    def test_erzwungen_mehrere_artikel_erweitert_nicht_den_korpus(self):
        frisch = artikel("frisch")
        faelliger_artikel = artikel("faellig")
        status = {
            "frisch": faellig(frisch, ist_faellig=False, restlaufzeit=30),
            "faellig": faellig(faelliger_artikel, ist_faellig=True, restlaufzeit=-1),
        }
        kandidaten, _, _, _, _ = self.auswerten(
            [frisch, faelliger_artikel], status, erzwinge=True)
        self.assertEqual([faelliger_artikel], kandidaten)
        self.assertFalse(frisch.get("_erzwinge_faktenfrische", False))

    def test_normale_korpusauswahl_erfindet_keine_erzwungene_faelligkeit(self):
        one, two = artikel("frisch-a"), artikel("frisch-b")
        status = {a["slug"]: faellig(a, ist_faellig=False, restlaufzeit=30)
                  for a in (one, two)}
        kandidaten, vorlauf, holds, _, _ = self.auswerten(
            [one, two], status, erzwinge=False)
        self.assertEqual(([], [], []), (kandidaten, vorlauf, holds))
        self.assertFalse(any(a.get("_erzwinge_faktenfrische") for a in (one, two)))

    def test_explizite_datei_ueberstimmt_neu_filter_nur_fuer_diese_datei(self):
        existing = artikel("gezielt", faktencheck=dt.date(2026, 12, 10))
        status = {"gezielt": faellig(existing, ist_faellig=False, restlaufzeit=30)}
        kandidaten, _, _, _, _ = self.auswerten(
            [existing], status, neu=True, erzwinge=True)
        self.assertEqual([existing], kandidaten)

    def test_faktenfrische_holds_sind_eigene_queue_auch_wenn_faellig(self):
        hold_fresh = artikel("hold-frisch", hold=True)
        hold_due = artikel("hold-faellig", hold=True)
        normal_due = artikel("normal-faellig")
        status = {
            "hold-frisch": faellig(hold_fresh, ist_faellig=False, restlaufzeit=30),
            "hold-faellig": faellig(hold_due, ist_faellig=True, restlaufzeit=-4),
            "normal-faellig": faellig(normal_due, ist_faellig=True, restlaufzeit=-1),
        }
        kandidaten, vorlauf, holds, _, _ = self.auswerten(
            [hold_fresh, hold_due, normal_due], status, halte=True)
        self.assertEqual([normal_due], kandidaten)
        self.assertEqual([], vorlauf)
        self.assertEqual({"hold-frisch", "hold-faellig"},
                         {a["slug"] for a in holds})

    def test_manueller_hold_und_live_restmarker_sind_keine_fakten_holds(self):
        manual = artikel("manual")
        manual["roh"] = manual["roh"].replace(
            "draft: true", 'draft: true\ncadence_demoted: "2026-12-01"\n'
                           'cadence_grund: "redaktioneller Hold"')
        live = artikel("live-rest", live=True, hold=True)
        status = {a["slug"]: faellig(a, ist_faellig=False, restlaufzeit=30)
                  for a in (manual, live)}
        kandidaten, vorlauf, holds, _, _ = self.auswerten(
            [manual, live], status, halte=True)
        self.assertEqual(([], [], []), (kandidaten, vorlauf, holds))

    def test_hold_quote_geht_vor_edf_restbudget_bleibt_vollstaendig(self):
        holds = [artikel(f"hold-{i}", hold=True) for i in range(4)]
        deadlines = [artikel(f"deadline-{i}") for i in range(5)]
        for i, art in enumerate(holds):
            art["_faellig"] = faellig(art, ist_faellig=False,
                                      restlaufzeit=20 - i,
                                      frist=STICHTAG + dt.timedelta(days=20 - i))
        for i, art in enumerate(deadlines):
            art["_faellig"] = faellig(art, ist_faellig=True,
                                      restlaufzeit=-i,
                                      frist=STICHTAG + dt.timedelta(days=i))
        plan = ff.laufauswahl(deadlines, [], holds, budget=4, halt_quote=2)
        self.assertEqual(["hold-3", "hold-2"],
                         [a["slug"] for a in plan["hold_auswahl"]])
        self.assertEqual([a["slug"] for a in deadlines[:2]],
                         [a["slug"] for a in plan["fristen_auswahl"]])
        self.assertEqual(4, len(plan["auswahl"]))
        self.assertEqual({"hold-0", "hold-1"},
                         {a["slug"] for a in plan["holds_rest"]})
        self.assertEqual({"deadline-2", "deadline-3", "deadline-4"},
                         {a["slug"] for a in plan["fristen_rest"]})
        alle = ({a["slug"] for a in plan["auswahl"]}
                | {a["slug"] for a in plan["holds_rest"]}
                | {a["slug"] for a in plan["fristen_rest"]})
        self.assertEqual({a["slug"] for a in holds + deadlines}, alle)

    def test_budget_unter_quote_ist_kein_zusatzbudget(self):
        holds = [artikel(f"hold-{i}", hold=True) for i in range(3)]
        deadlines = [artikel(f"deadline-{i}") for i in range(2)]
        for art in holds + deadlines:
            art["_faellig"] = faellig(art, ist_faellig=True,
                                      restlaufzeit=-1)
        plan = ff.laufauswahl(deadlines, [], holds, budget=2, halt_quote=5)
        self.assertEqual(2, len(plan["auswahl"]))
        self.assertEqual(2, len(plan["hold_auswahl"]))
        self.assertEqual([], plan["fristen_auswahl"])
        self.assertEqual(1, len(plan["holds_rest"]))
        self.assertEqual(2, len(plan["fristen_rest"]))

    def test_separate_hold_queue_ist_verlustfreie_projection(self):
        data = ff.queue_daten_bauen(
            uebersicht={}, fachbefunde=[], kapazitaet={}, abbrueche=[], laeufe=[],
            erzeugt="2026-12-15T00:00:00Z",
            arbeitsvorrat=[
                {"slug": "hold", "titel": "Hold", "grund": "Recherche",
                 "faellig": False, "frist": "2026-12-22", "geo": 40,
                 "warteschlange": "faktenfrische_hold"},
                {"slug": "standard", "titel": "Standard", "grund": "Vorlauf",
                 "faellig": False, "frist": "2026-12-25", "geo": 80},
            ])
        self.assertEqual(["hold"], [e["slug"] for e in data["cadence_holds"]])
        self.assertEqual({"hold", "standard"},
                         {e["slug"] for e in data["arbeitsvorrat"]})
        self.assertEqual([], ff.queue_invariante(data))

    def test_hold_projection_darf_nicht_vom_arbeitsvorrat_abweichen(self):
        data = ff.queue_daten_bauen(
            uebersicht={}, fachbefunde=[], kapazitaet={}, abbrueche=[], laeufe=[],
            erzeugt="2026-12-15T00:00:00Z",
            arbeitsvorrat=[
                {"slug": "hold", "titel": "Hold", "grund": "Recherche",
                 "faellig": True, "frist": "2026-12-15", "geo": 40,
                 "warteschlange": "faktenfrische_hold"},
            ])
        kaputt = {**data, "cadence_holds": [dict(data["cadence_holds"][0],
                                                   titel="Fremdkopie")]}
        self.assertTrue(any("cadence_holds" in f
                            for f in ff.queue_invariante(kaputt)))


class FaktenfrischeFileScope(unittest.TestCase):
    def _main(self, argv, articles, faelligkeit_by_slug):
        tmp = tempfile.TemporaryDirectory(prefix="ff-file-scope-")
        root = Path(tmp.name)
        content = root / "content" / "posts"
        paths = {
            "queue": root / "queue.json",
            "report": root / "report.md",
            "history": root / "history.jsonl",
        }
        calls = []
        first = articles[0]
        post = content / first["slug"] / "index.md"
        post.parent.mkdir(parents=True)
        post.write_text(first["roh"], encoding="utf-8")
        argv = list(argv)
        if "--file" in argv:
            argv[argv.index("--file") + 1] = str(post)

        def fake_process(art, _cfg, **_kwargs):
            calls.append(art["slug"])
            return ({"slug": art["slug"], "titel": art["titel"],
                     "fassung_sha256": "a" * 64, "text_sha256": "b" * 64,
                     "bereich": "artikel", "grund": "fixture", "treffer": 1,
                     "quellen": 1, "befunde": [], "geo": 50, "fehler": [],
                     "fachpruefung": "geprüft (fixture)", "aenderungen": []}, False)

        stack = ExitStack()
        self.addCleanup(stack.close)
        self.addCleanup(tmp.cleanup)
        stack.enter_context(patch.object(ff.sys, "argv", argv))
        stack.enter_context(patch.object(ff, "lade_config", return_value={}))
        stack.enter_context(patch.object(ff, "heute", return_value=STICHTAG))
        stack.enter_context(patch.object(ff, "alle_artikel", return_value=articles))
        stack.enter_context(patch.object(ff, "geo_reife", side_effect=georeife))
        stack.enter_context(patch.object(
            ff, "faelligkeit",
            side_effect=lambda art, _cfg, _tag: faelligkeit_by_slug[art["slug"]]))
        stack.enter_context(patch.object(ff, "budget_fuer_lauf",
                                         return_value=(5, {"quelle": "fixture"})))
        stack.enter_context(patch.object(ff, "_kapazitaet_nachrechnen",
                                         return_value={}))
        stack.enter_context(patch.object(ff, "verarbeite_seite", side_effect=fake_process))
        stack.enter_context(patch.object(ff, "report_schreiben", return_value=None))
        for attr, path in (("QUEUE_PFAD", paths["queue"]),
                           ("REPORT_PFAD", paths["report"]),
                           ("HISTORIE_PFAD", paths["history"])):
            stack.enter_context(patch.object(ff, attr, str(path)))
        stack.enter_context(patch.object(ff.ledger, "_json_object", return_value={}))
        stack.enter_context(patch.object(ff.ledger, "zusammenfuehren", return_value=[]))
        stack.enter_context(patch.object(ff.ledger, "entscheidungen_laden", return_value=[]))
        stack.enter_context(patch.object(ff.ledger, "offene_eintraege", return_value=[]))
        return ff.main(), calls

    def test_file_cli_erzwingt_nur_die_benannte_datei(self):
        target = artikel("gezielt", faktencheck=dt.date(2026, 12, 10))
        status = {"gezielt": faellig(target, ist_faellig=False, restlaufzeit=30)}
        with patch.object(ff, "arbeitsvorrat", wraps=ff.arbeitsvorrat) as arbeitsvorrat:
            code, calls = self._main(
                ["faktenfrische.py", "--file", "/unused/gezielt/index.md"],
                [target], status)
        self.assertEqual(0, code)
        self.assertEqual(["gezielt"], calls)
        self.assertTrue(arbeitsvorrat.call_args.kwargs["erzwinge"])

    def test_korpus_cli_haelt_die_forcierung_aus(self):
        fresh = artikel("fresh", faktencheck=dt.date(2026, 12, 10))
        status = {"fresh": faellig(fresh, ist_faellig=False, restlaufzeit=30)}
        with patch.object(ff, "arbeitsvorrat", wraps=ff.arbeitsvorrat) as arbeitsvorrat:
            code, calls = self._main(["faktenfrische.py"], [fresh], status)
        self.assertEqual(0, code)
        self.assertEqual([], calls)
        self.assertFalse(arbeitsvorrat.call_args.kwargs["erzwinge"])


if __name__ == "__main__":
    unittest.main()
