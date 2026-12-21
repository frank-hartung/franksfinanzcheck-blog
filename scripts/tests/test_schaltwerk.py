#!/usr/bin/env python3
"""Tests für das Schaltwerk (scripts/schaltwerk.py) – den Zapier-Nachbau.

Hintergrund: Ab dem 01.10.2026 verdrahtet das Schaltwerk die Social-Media-
Automatisierung ohne Zapier und ohne Fremdkosten. Weil es scharf posten
und Issues anlegen kann, nageln diese Tests die Sicherheitsversprechen fest:

  1. Dedupe: dasselbe Ereignis feuert niemals zweimal.
  2. Throttle: Tageslimit und Sperrfrist greifen hart.
  3. Probelauf: `--dry-run` verändert weder State noch Dateien.
  4. Fail-safe: eine kaputte Regel killt den Lauf nicht.
  5. Standby ≠ Fehler: ein Kanal ohne Token lässt den Lauf grün.
  6. Self-Healing: eine gescheiterte Kette wird NICHT als erledigt markiert.
  7. Leitplanke: Agent-Reach-Signale werden nie direkt gepostet.
  8. Pfad-Schutz: `datei_anhaengen` darf das Repository nicht verlassen.

Läuft deterministisch ohne Netz:
    python3 -m unittest scripts.tests.test_schaltwerk
"""
from __future__ import annotations

import json
import os
import sys
import tempfile
import unittest
from datetime import datetime, timedelta
from unittest.mock import patch

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import schaltwerk as sw            # noqa: E402
import schaltwerk_actions as act   # noqa: E402
import schaltwerk_triggers as trg  # noqa: E402

JETZT = sw.berlin_now()


def leerer_state() -> dict:
    return {"version": 1, "ausgeloest": {}, "zaehler": {},
            "letzter_lauf": {}, "slots": {}, "marker": {}}


def regelwerk(aktionen=None, **extra) -> dict:
    regel = {
        "id": "probe",
        "name": "Probe",
        "enabled": True,
        "trigger": {"typ": "manuell", "params": {}},
        "aktionen": aktionen or [{"typ": "protokoll", "params": {"text": "hallo"}}],
        "dedupe_key": "fix",
    }
    regel.update(extra)
    return {"version": 1, "meta": {}, "regeln": [regel]}


class TestFilterOperatoren(unittest.TestCase):
    daten = {"artikel": {"title": "Strom sparen 2026", "slug": "abc", "draft": False},
             "zahl": 12}

    def test_textoperatoren(self):
        for op, wert, erwartet in [
            ("enthaelt", "strom", True),
            ("enthaelt", "gas", False),
            ("enthaelt_nicht", "gas", True),
            ("beginnt_mit", "Strom", True),
            ("endet_mit", "2026", True),
            ("regex", r"\d{4}$", True),
        ]:
            with self.subTest(op=op):
                ok, _ = sw.pruefe_filter(
                    {"feld": "artikel.title", "operator": op, "wert": wert}, self.daten)
                self.assertIs(ok, erwartet)

    def test_zahlenoperatoren(self):
        self.assertTrue(sw.pruefe_filter(
            {"feld": "zahl", "operator": "groesser", "wert": 5}, self.daten)[0])
        self.assertFalse(sw.pruefe_filter(
            {"feld": "zahl", "operator": "kleiner", "wert": 5}, self.daten)[0])

    def test_unbekannter_operator_ist_fail_closed(self):
        ok, grund = sw.pruefe_filter({"feld": "zahl", "operator": "xyz"}, self.daten)
        self.assertFalse(ok)
        self.assertIn("unbekannter Operator", grund)

    def test_fehlendes_feld_blockiert_statt_zu_krachen(self):
        ok, _ = sw.pruefe_filter(
            {"feld": "gibt.es.nicht", "operator": "nicht_leer"}, self.daten)
        self.assertFalse(ok)

    def test_filterkette_ist_und_verknuepft(self):
        regel = {"filter": [
            {"feld": "artikel.title", "operator": "enthaelt", "wert": "Strom"},
            {"feld": "artikel.title", "operator": "enthaelt", "wert": "Gas"},
        ]}
        self.assertFalse(sw.filter_erfuellt(regel, self.daten)[0])


class TestDedupeUndThrottle(unittest.TestCase):
    def test_dedupe_verhindert_zweiten_lauf(self):
        state = leerer_state()
        regeln = regelwerk()
        with tempfile.TemporaryDirectory() as tmp:
            pfad = os.path.join(tmp, "state.json")
            sw.STATE_PATH, alt = pfad, sw.STATE_PATH
            sw.LOG_PATH, alt_log = os.path.join(tmp, "log.jsonl"), sw.LOG_PATH
            try:
                b1 = sw.run(regeln, state=state, jetzt=JETZT)
                b2 = sw.run(regeln, state=sw.load_state(), jetzt=JETZT)
            finally:
                sw.STATE_PATH, sw.LOG_PATH = alt, alt_log
        self.assertEqual(b1["regeln"][0]["treffer"], 1)
        self.assertEqual(b2["regeln"][0]["treffer"], 0, "Dedupe hat nicht gegriffen")

    def test_tageslimit_sperrt(self):
        state = leerer_state()
        state["zaehler"]["probe"] = {JETZT.date().isoformat(): 3}
        ok, grund = sw.throttle_ok({"id": "probe", "throttle": {"max_pro_tag": 3}},
                                   state, JETZT)
        self.assertFalse(ok)
        self.assertIn("Tageslimit", grund)

    def test_sperrfrist_greift(self):
        state = leerer_state()
        state["letzter_lauf"]["probe"] = sw.iso(JETZT)
        ok, _ = sw.throttle_ok({"id": "probe", "throttle": {"cooldown_minuten": 120}},
                               state, JETZT)
        self.assertFalse(ok)

    def test_dedupe_key_vorlage(self):
        key = sw.dedupe_key({"dedupe_key": "u:{artikel.slug}"},
                            {"daten": {"artikel": {"slug": "xy"}}})
        self.assertEqual(key, "u:xy")


class TestProbelauf(unittest.TestCase):
    def test_dry_run_schreibt_nichts(self):
        with tempfile.TemporaryDirectory() as tmp:
            pfad = os.path.join(tmp, "state.json")
            log = os.path.join(tmp, "log.jsonl")
            sw.STATE_PATH, alt = pfad, sw.STATE_PATH
            sw.LOG_PATH, alt_log = log, sw.LOG_PATH
            try:
                sw.run(regelwerk(), dry_run=True, state=leerer_state(), jetzt=JETZT)
                self.assertFalse(os.path.exists(pfad), "Probelauf hat State geschrieben")
                self.assertFalse(os.path.exists(log), "Probelauf hat protokolliert")
            finally:
                sw.STATE_PATH, sw.LOG_PATH = alt, alt_log

    def test_datei_anhaengen_im_probelauf(self):
        res = act.aktion_datei_anhaengen(
            {"datei": "data/test.log", "text": "x"}, {}, {"dry_run": True})
        self.assertEqual(res["status"], "uebersprungen")


class TestFailSafe(unittest.TestCase):
    def test_unbekannte_aktion_meldet_fehler_statt_absturz(self):
        res = sw.fuehre_aktionen({"id": "x", "aktionen": [{"typ": "gibtsnicht"}]},
                                 {"daten": {}}, {"jetzt": JETZT, "dry_run": True})
        self.assertEqual(res[0]["status"], "fehler")

    def test_unbekannter_trigger_stoppt_den_lauf_nicht(self):
        regeln = {"version": 1, "meta": {}, "regeln": [
            {"id": "kaputt", "trigger": {"typ": "gibtsnicht"},
             "aktionen": [{"typ": "protokoll", "params": {"text": "a"}}]},
            {"id": "heil", "trigger": {"typ": "manuell"},
             "aktionen": [{"typ": "protokoll", "params": {"text": "b"}}]},
        ]}
        bericht = sw.run(regeln, dry_run=True, state=leerer_state(), jetzt=JETZT)
        self.assertIn("unbekannter Trigger", bericht["regeln"][0]["notiz"])
        self.assertEqual(bericht["regeln"][1]["treffer"], 1)

    def test_aktion_die_wirft_wird_gefangen(self):
        def bombe(params, daten, ctx):
            raise RuntimeError("peng")

        act.AKTION["testbombe"] = bombe
        try:
            res = sw.fuehre_aktionen({"id": "x", "aktionen": [{"typ": "testbombe"}]},
                                     {"daten": {}}, {"jetzt": JETZT, "dry_run": True})
        finally:
            act.AKTION.pop("testbombe", None)
        self.assertEqual(res[0]["status"], "fehler")
        self.assertIn("peng", res[0]["meldung"])


class TestStandbyUndSelfHealing(unittest.TestCase):
    def test_standby_ist_kein_fehler(self):
        res = act.aktion_social_post({"kanal": "mastodon"}, {}, {"dry_run": True})
        self.assertIn(res["status"], ("standby", "uebersprungen", "fehler"))
        if res["status"] == "fehler":
            self.fail(f"Fehlendes Token darf kein Fehler sein: {res['meldung']}")

    def test_unbekannter_kanal_ist_ein_fehler(self):
        res = act.aktion_social_post({"kanal": "gibtsnicht"}, {}, {"dry_run": True})
        self.assertEqual(res["status"], "fehler")

    def test_gescheiterte_kette_wird_nicht_als_erledigt_markiert(self):
        regeln = regelwerk(aktionen=[{"typ": "gibtsnicht"}])
        state = leerer_state()
        with tempfile.TemporaryDirectory() as tmp:
            sw.STATE_PATH, alt = os.path.join(tmp, "s.json"), sw.STATE_PATH
            sw.LOG_PATH, alt_log = os.path.join(tmp, "l.jsonl"), sw.LOG_PATH
            try:
                sw.run(regeln, state=state, jetzt=JETZT)
                neu = sw.load_state()
            finally:
                sw.STATE_PATH, sw.LOG_PATH = alt, alt_log
        self.assertEqual(neu.get("ausgeloest"), {},
                         "Fehlgeschlagene Kette darf nicht als erledigt gelten")

    def test_autopilot_aktion_liest_verschachtelte_ergebniszaehler(self):
        bericht = {"results": {"sent": 2, "failed": 0, "blocked": 0}}
        with patch("social_channels.load_config", return_value={}), \
             patch("social_studio.run_once", return_value=bericht):
            res = act.aktion_social_autopilot_lauf(
                {"modus": "run"}, {}, {"dry_run": True})
        self.assertEqual(res["status"], "ok")
        # Seit #716 nennt die Meldung alle vier Zähler, nicht nur einen.
        self.assertIn("2 gesendet", res["meldung"])
        self.assertEqual(res["gesendet"], 2)

    def test_stiller_kanal_erneuert_plan_vor_escalation(self):
        regel = next(r for r in sw.load_regeln().get("regeln") or []
                     if r.get("id") == "stiller-kanal")
        aktionen = regel.get("aktionen") or []
        self.assertGreaterEqual(len(aktionen), 2)
        self.assertEqual(aktionen[0].get("typ"), "social_autopilot_lauf")
        self.assertEqual((aktionen[0].get("params") or {}).get("modus"), "recover")
        self.assertEqual((aktionen[0].get("params") or {}).get("kanal"), "{kanal}")
        self.assertFalse(aktionen[0].get("stoppe_bei_fehler", True))
        self.assertEqual(aktionen[1].get("typ"), "github_issue")


class TestLeitplanken(unittest.TestCase):
    def test_pfad_ausbruch_wird_abgelehnt(self):
        for pfad in ("../geheim.txt", "/etc/passwd"):
            res = act.aktion_datei_anhaengen({"datei": pfad, "text": "x"}, {},
                                             {"dry_run": False})
            self.assertEqual(res["status"], "fehler", pfad)

    def test_regelwerk_postet_keine_reach_signale(self):
        regeln = sw.load_regeln()
        for r in regeln.get("regeln") or []:
            if (r.get("trigger") or {}).get("typ") != "recherche_signal":
                continue
            for a in r.get("aktionen") or []:
                self.assertNotIn((a or {}).get("typ"),
                                 ("social_post", "social_welle", "social_autopilot_lauf"),
                                 f"Regel {r.get('id')} postet Recherche-Signale direkt")

    def test_regelwerk_verdrahtet_keinen_kostenpflichtigen_kanal(self):
        regeln = sw.load_regeln()
        teuer = {str(k).lower() for k in
                 (regeln.get("meta") or {}).get("kostenpflichtige_kanaele") or []}
        for r in regeln.get("regeln") or []:
            for a in r.get("aktionen") or []:
                params = (a or {}).get("params") or {}
                self.assertNotIn(str(params.get("kanal") or "").lower(), teuer)
                for k in params.get("kanaele") or []:
                    self.assertNotIn(str(k).lower(), teuer)

    def test_jede_regel_ist_ausfuehrbar(self):
        regeln = sw.load_regeln()
        self.assertTrue(regeln.get("regeln"))
        for r in regeln["regeln"]:
            self.assertIn((r.get("trigger") or {}).get("typ"), trg.PROVIDER, r.get("id"))
            for a in r.get("aktionen") or []:
                self.assertIn((a or {}).get("typ"), act.AKTION, r.get("id"))

    def test_workflow_persistiert_nur_existente_pfade_und_fail_closed(self):
        # Repository-Root liegt drei Ebenen über dieser Testdatei; der
        # explizite Pfad hält den Test unabhängig vom Arbeitsverzeichnis.
        blog_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        workflow = os.path.join(blog_dir, ".github", "workflows", "schaltwerk.yml")
        with open(workflow, encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn('STAGE+=("$pfad")', text)
        self.assertNotIn("git add $PFADE", text)
        self.assertIn("scripts/git_sync.sh --push-only", text)
        self.assertNotIn("scripts/git_sync.sh --push-only ||", text)

    def test_selftest_der_engine_besteht(self):
        self.assertEqual(sw.selftest(), 0)


class TestTrigger(unittest.TestCase):
    def test_zeitplan_feuert_nur_im_toleranzfenster(self):
        state = leerer_state()
        ctx = {"jetzt": JETZT, "state": state}
        zeit = JETZT.strftime("%H:%M")
        self.assertEqual(len(trg.trigger_zeitplan({"zeiten": [zeit]}, ctx)), 1)
        # zweiter Aufruf im selben Slot → nichts (Slot verbraucht)
        self.assertEqual(len(trg.trigger_zeitplan({"zeiten": [zeit]}, ctx)), 0)

    def test_zeitplan_ausserhalb_des_fensters_schweigt(self):
        ctx = {"jetzt": JETZT, "state": leerer_state()}
        fremd = (JETZT.hour + 5) % 24
        self.assertEqual(trg.trigger_zeitplan(
            {"zeiten": [f"{fremd:02d}:00"], "toleranz_minuten": 10}, ctx), [])

    def test_kritischer_zeitplan_holt_verpassten_slot_nach(self):
        spaet = JETZT.replace(hour=10, minute=0, second=0, microsecond=0)
        ctx = {"jetzt": spaet, "state": leerer_state()}
        params = {"zeiten": ["03:40"], "toleranz_minuten": 50, "nachholen": True}
        events = trg.trigger_zeitplan(params, ctx)
        self.assertEqual(len(events), 1)
        # Dedupe bleibt trotz Nachholen hart.
        self.assertEqual(trg.trigger_zeitplan(params, ctx), [])

    def test_berlin_now_traegt_echten_offset(self):
        jetzt = sw.berlin_now()
        self.assertIn(jetzt.utcoffset(), (timedelta(hours=1), timedelta(hours=2)))

    def test_datei_geaendert_feuert_beim_erstkontakt_nicht(self):
        state = leerer_state()
        ctx = {"jetzt": JETZT, "state": state}
        params = {"datei": "data/automationen.yaml"}
        self.assertEqual(trg.trigger_datei_geaendert(params, ctx), [],
                         "Erstkontakt darf nicht feuern (Rollout-Lawine)")
        self.assertEqual(trg.trigger_datei_geaendert(params, ctx), [])
        state["marker"]["datei:data/automationen.yaml"] = "andererhash"
        self.assertEqual(len(trg.trigger_datei_geaendert(params, ctx)), 1)

    def test_webhook_filtert_nach_typ(self):
        ctx = {"jetzt": JETZT, "state": leerer_state(),
               "event": {"typ": "sofortpost", "kanal": "mastodon"}}
        self.assertEqual(len(trg.trigger_webhook({"typ": "sofortpost"}, ctx)), 1)
        self.assertEqual(trg.trigger_webhook({"typ": "anderes"}, ctx), [])
        self.assertEqual(trg.trigger_webhook({}, {"jetzt": JETZT, "event": None}), [])

    def test_alle_trigger_laufen_ohne_netz_durch(self):
        ctx = {"jetzt": JETZT, "state": leerer_state(), "dry_run": True}
        for name, fn in trg.PROVIDER.items():
            with self.subTest(trigger=name):
                try:
                    res = fn({}, ctx)
                except Exception as exc:  # noqa: BLE001
                    self.fail(f"Trigger {name} wirft {exc!r} statt leer zu liefern")
                self.assertIsInstance(res, list)


class TestCockpit(unittest.TestCase):
    def test_cockpit_wird_geschrieben(self):
        with tempfile.TemporaryDirectory() as tmp:
            pfad = os.path.join(tmp, "COCKPIT.md")
            text = sw.schreibe_cockpit(sw.load_regeln(), state=leerer_state(), pfad=pfad)
        self.assertIn("SCHALTWERK", text)
        self.assertIn("| Kanal |", text)
        for r in sw.load_regeln().get("regeln") or []:
            self.assertIn(str(r.get("id")), text)


class TestStatePflege(unittest.TestCase):
    def test_alte_marken_verfallen(self):
        state = leerer_state()
        alt = sw.iso(JETZT - __import__("datetime").timedelta(days=90))
        state["ausgeloest"] = {"a::alt": alt, "a::neu": sw.iso(JETZT)}
        sw.prune_state(state)
        self.assertNotIn("a::alt", state["ausgeloest"])
        self.assertIn("a::neu", state["ausgeloest"])

    def test_render_entfernt_unbekannte_platzhalter(self):
        self.assertEqual(sw.render("x {fehlt.da} y", {}), "x  y")

    def test_render_arbeitet_rekursiv_in_params(self):
        out = sw.render({"a": "{n}", "b": ["{n}", {"c": "{n}"}]}, {"n": 5})
        self.assertEqual(out, {"a": "5", "b": ["5", {"c": "5"}]})


class TestBedingteAktionen716(unittest.TestCase):
    """`wenn:` – Zapiers „Only continue if" auf Aktionsebene.

    Meldung #716: Das Issue „Kanal sendet seit 48 h nicht" entstand 7 Sekunden,
    NACHDEM die Sofortheilung denselben Kanal wieder beliefert hatte. Die
    Eskalation darf nur feuern, wenn Schritt 1 nichts gebracht hat.
    """

    def _kette(self, geheilt):
        """Zwei Schritte: Heilung (Stub) → bedingte Eskalation."""
        regeln = regelwerk(aktionen=[
            {"typ": "probe_heilung", "params": {}},
            {"typ": "protokoll",
             "wenn": [{"feld": "schritte.1.geheilt", "operator": "ist_falsch"}],
             "params": {"text": "eskalation"}},
        ])
        vorher = act.AKTION.get("probe_heilung")
        act.AKTION["probe_heilung"] = (
            lambda params, daten, ctx: act.ok("Sofortheilung", geheilt=geheilt))
        try:
            return sw.fuehre_aktionen(regeln["regeln"][0], {"daten": {}},
                                      {"jetzt": JETZT, "dry_run": True})
        finally:
            if vorher is None:
                act.AKTION.pop("probe_heilung", None)
            else:
                act.AKTION["probe_heilung"] = vorher

    def test_schritt_wird_uebersprungen_wenn_bedingung_nicht_erfuellt(self):
        # Schritt 1 hat wirklich gesendet → die Eskalation muss ausbleiben.
        ergebnisse = self._kette(geheilt=True)
        self.assertEqual(ergebnisse[0]["status"], "ok")
        self.assertEqual(ergebnisse[1]["status"], "uebersprungen")
        self.assertIn("Bedingung nicht erfüllt", ergebnisse[1]["meldung"])

    def test_schritt_laeuft_wenn_bedingung_erfuellt(self):
        # Schritt 1 ohne Versand → die Eskalation ist der richtige Weg.
        ergebnisse = self._kette(geheilt=False)
        self.assertEqual(ergebnisse[0]["status"], "ok")
        self.assertEqual(ergebnisse[1]["status"], "ok")
        self.assertIn("eskalation", ergebnisse[1]["meldung"])

    def test_unbekanntes_ergebnis_eskaliert(self):
        # Fail-safe: Fehlt das Feld (Aktion abgestürzt), gilt „nicht geheilt".
        regeln = regelwerk(aktionen=[
            {"typ": "protokoll", "wenn": [{"feld": "schritte.1.geheilt",
                                           "operator": "ist_falsch"}],
             "params": {"text": "eskalation"}},
        ])
        ergebnisse = sw.fuehre_aktionen(regeln["regeln"][0], {"daten": {}},
                                        {"jetzt": JETZT, "dry_run": True})
        self.assertEqual(ergebnisse[0]["status"], "ok")

    def test_regelwerk_verdrahtet_die_eskalations_bedingung(self):
        regel = next(r for r in sw.load_regeln().get("regeln") or []
                     if r.get("id") == "stiller-kanal")
        issue = next(a for a in regel["aktionen"] if a.get("typ") == "github_issue")
        self.assertEqual(issue.get("wenn"),
                         [{"feld": "schritte.1.geheilt", "operator": "ist_falsch"}])
        protokoll = [a for a in regel["aktionen"] if a.get("typ") == "protokoll"]
        self.assertTrue(protokoll, "kein Erfolgs-Pfad für eine gelungene Heilung")
        self.assertEqual(protokoll[0].get("wenn"),
                         [{"feld": "schritte.1.geheilt", "operator": "ist_wahr"}])

    def test_dedupe_schluessel_traegt_datum(self):
        # Ohne {datum} galt die Marke 45 Tage – ein zweiter Ausfall im
        # Folgemonat wäre nie gemeldet worden.
        regel = next(r for r in sw.load_regeln().get("regeln") or []
                     if r.get("id") == "stiller-kanal")
        self.assertEqual(regel.get("dedupe_key"), "stille:{kanal}:{datum}")
        gerendert = sw.render(regel["dedupe_key"],
                              {"kanal": "mastodon", "datum": "2026-10-12"})
        self.assertEqual(gerendert, "stille:mastodon:2026-10-12")


class TestStilleDiagnose716(unittest.TestCase):
    """Der Alarm nennt die Ursache, nicht nur die Stille."""

    def test_ereignis_traegt_ursache_und_befund(self):
        import social_planner as planner

        state = {
            "version": 1,
            "history": [],
            "failures": [
                {"at": sw.iso(JETZT - timedelta(hours=3)), "channel": "mastodon",
                 "slug": "blocker", "reason": "L9 Zahl ohne Beleg im Artikel: 503020"},
                {"at": sw.iso(JETZT - timedelta(hours=2)), "channel": "mastodon",
                 "slug": "blocker", "reason": "L9 Zahl ohne Beleg im Artikel: 503020"},
            ],
        }
        with patch.object(planner, "load_state", return_value=state), \
             patch.object(planner, "load_schedule", return_value={"items": [
                 {"channel": "mastodon", "status": "planned"}]}), \
             patch.object(act, "kanal_zustand", return_value=[
                 {"id": "mastodon", "label": "Mastodon", "bereit": True, "enabled": True,
                  "grund": ""}]):
            events = trg.trigger_kanal_stille({"stunden": 48}, {"jetzt": JETZT})

        self.assertEqual(len(events), 1)
        daten = events[0]["daten"]
        self.assertIn("L9 Zahl ohne Beleg", daten["ursache"])
        self.assertEqual(daten["blockaden"], 2)
        self.assertEqual(daten["quarantaene"], 1)
        self.assertEqual(daten["datum"], JETZT.date().isoformat())
        self.assertEqual(daten["geplant"], 1)
        self.assertEqual(events[0]["key"], f"stille:mastodon:{JETZT.date().isoformat()}")

    def test_meldungstext_nennt_ursache_und_pruefpfad(self):
        regel = next(r for r in sw.load_regeln().get("regeln") or []
                     if r.get("id") == "stiller-kanal")
        issue = next(a for a in regel["aktionen"] if a.get("typ") == "github_issue")
        text = sw.render(issue["params"]["text"], {
            "kanal": "mastodon", "kanal_label": "Mastodon", "stille_stunden": 51.5,
            "letzter_post": "2026-10-10T18:15:58+02:00", "geplant": 3, "blockaden": 5,
            "quarantaene": 1, "quarantaene_liste": "blocker",
            "ursache": "L9 Zahl ohne Beleg im Artikel: 503020"})
        self.assertIn("51.5", text)
        self.assertIn("L9 Zahl ohne Beleg", text)
        self.assertIn("--dry-run --channel mastodon", text)
        self.assertNotIn("{", text, "Platzhalter blieb stehen")


class TestStilleKadenz1554(unittest.TestCase):
    """Der Stille-Wachhund zählt Sendefenster, nicht Wochenendstunden.

    Mastodon sendet nur Mo/Mi/Fr (channels.yaml `days: [0, 2, 4]`).
    Zwischen Freitagabend und Montagmorgen liegen ~60 Stunden – die reine
    48-h-Schwelle meldete deshalb JEDES Wochenende fälschlich „Kanal
    still“ (#1554) und ließ die Sofortheilung planwidrig am Sonntag
    posten (schaltwerk_log, Heilungen am 15.11. und 06.12.).
    """

    KADENZ = {"mastodon": {"id": "mastodon", "enabled": True,
                           "cadence": {"days": [0, 2, 4],
                                       "times": ["07:30", "11:30"]}}}

    @staticmethod
    def _state(posted_at: str) -> dict:
        return {"version": 1,
                "history": [{"channel": "mastodon", "slug": "vorher",
                             "ok": True, "posted_at": posted_at}],
                "failures": []}

    def _feuert(self, state: dict, jetzt: datetime, karte: dict) -> list:
        import social_planner as planner

        with patch.object(trg, "_cadence_karte", return_value=karte), \
             patch.object(act, "kanal_zustand", return_value=[{
                 "id": "mastodon", "label": "Mastodon", "bereit": True,
                 "enabled": True, "grund": "", "pflicht_env": []}]), \
             patch.object(planner, "load_state", return_value=state), \
             patch.object(planner, "load_schedule", return_value={"items": []}):
            return trg.trigger_kanal_stille({"stunden": 48},
                                            {"jetzt": jetzt})

    def test_wochenendstille_ohne_sendefenster_feuert_nicht(self):
        # Freitag 19:11 → Sonntag 20:05 sind >48 h, aber KEIN Sendefenster
        # (Mo/Mi/Fr) lag dazwischen und heute ist kein Sendetag.
        events = self._feuert(self._state("2026-12-18T19:11:00+01:00"),
                              datetime(2026, 12, 20, 20, 5), self.KADENZ)
        self.assertEqual(events, [], "Wochenendstille eskalierte trotz Cadence")

    def test_versaumtes_sendefenster_am_sendetag_feuert(self):
        # Montag 08:05: der 07:30-Slot ist verstrichen, der Kanal seit
        # Freitag still → das ist ein echter Befund (wie #1554 ihn wollte).
        events = self._feuert(self._state("2026-12-18T19:11:00+01:00"),
                              datetime(2026, 12, 21, 8, 5), self.KADENZ)
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0]["key"],
                         "stille:mastodon:2026-12-21")

    def test_sendetag_ohne_versaumten_slot_feuert_nicht(self):
        # Mittwoch 20:00 → Samstag 12:00: Schwelle und Slot (Do 07:30)
        # sind erfüllt, aber Samstag ist kein Sendetag – kein Alarm.
        karte = {"mastodon": {"id": "mastodon", "enabled": True,
                              "cadence": {"days": [0, 1, 2, 3, 4],
                                          "times": ["07:30"]}}}
        events = self._feuert(self._state("2026-12-16T20:00:00+01:00"),
                              datetime(2026, 12, 19, 12, 0), karte)
        self.assertEqual(events, [])

    def test_kanal_ohne_raster_behaelt_alte_schwelle(self):
        # Fehlt das Cadence-Raster, greift weiterhin die reine
        # Stunden-Schwelle (Ausfall-Sicherheit ohne Ratespiel).
        karte = {"mastodon": {"id": "mastodon", "enabled": True}}
        events = self._feuert(self._state("2026-12-18T19:11:00+01:00"),
                              datetime(2026, 12, 20, 20, 5), karte)
        self.assertEqual(len(events), 1)


class TestGithubIssueAbschlussD2(unittest.TestCase):
    """D2: Die Automatik schließt ihre eigene Meldung mit Vermerk – nie von Hand."""

    def test_regel_traegt_abschluss_schritt(self):
        regel = next(r for r in sw.load_regeln().get("regeln") or []
                     if r.get("id") == "stiller-kanal")
        abschluss = [a for a in regel.get("aktionen") or []
                     if a.get("typ") == "github_issue"
                     and (a.get("params") or {}).get("modus") == "schliessen"]
        self.assertEqual(len(abschluss), 1,
                         "stiller-kanal braucht einen D2-Abschlusspfad")
        self.assertEqual(abschluss[0].get("wenn"),
                         [{"feld": "schritte.1.geheilt", "operator": "ist_wahr"}])
        text = (abschluss[0].get("params") or {}).get("text") or ""
        self.assertIn("Abschlussvermerk", text)
        offen = next(a for a in regel.get("aktionen") or []
                     if a.get("typ") == "github_issue"
                     and (a.get("params") or {}).get("modus") != "schliessen")
        self.assertEqual((offen.get("params") or {}).get("titel"),
                         (abschluss[0].get("params") or {}).get("titel"),
                         "Öffnen und Schließen müssen denselben Titel treffen")

    @patch.dict(os.environ, {"GH_TOKEN": "test-token"})
    @patch("schaltwerk_actions.subprocess.run")
    def test_schliessen_vermerkt_und_schliesst(self, m_run):
        titel = "Schaltwerk: Kanal Mastodon sendet seit 48 h nicht"
        aufrufe = []

        def fake_run(argv, **kw):
            aufrufe.append(list(argv))

            class P:
                returncode, stdout, stderr = 0, "", ""
            if "list" in argv:
                P.stdout = f"1554\t{titel}\n"
            return P()
        m_run.side_effect = fake_run

        res = act.aktion_github_issue(
            {"modus": "schliessen", "titel": titel,
             "text": "**Abschlussvermerk** – vom Schaltwerk geschlossen."},
            {}, {"dry_run": False})
        self.assertEqual(res["status"], "ok", res)
        self.assertIn("geschlossen", res["meldung"])
        close = next(a for a in aufrufe if "close" in a)
        self.assertEqual(close[:3], ["gh", "issue", "close"])
        self.assertIn("1554", close)
        self.assertIn("--comment", close)
        self.assertTrue(any("Abschlussvermerk" in str(x) for x in close))
        self.assertFalse(any("create" in a for a in aufrufe),
                         "der Abschlusspfad legt kein zweites Issue an")

    @patch.dict(os.environ, {"GH_TOKEN": "test-token"})
    @patch("schaltwerk_actions.subprocess.run")
    def test_schliessen_ohne_offenes_issue_ist_idempotent(self, m_run):
        def fake_run(argv, **kw):
            class P:
                returncode, stdout, stderr = 0, "", ""
            if "list" in argv:
                P.stdout = ""
            return P()
        m_run.side_effect = fake_run
        res = act.aktion_github_issue(
            {"modus": "schliessen",
             "titel": "Schaltwerk: Kanal X sendet seit48 h nicht",
             "text": "vermerk"}, {}, {"dry_run": False})
        self.assertEqual(res["status"], "uebersprungen", res)

    @patch.dict(os.environ, {"GH_TOKEN": "test-token"})
    @patch("schaltwerk_actions.subprocess.run")
    def test_schliessen_ohne_vermerk_fehlschlaegt(self, m_run):
        titel = "Schaltwerk: Kanal Mastodon sendet seit 48 h nicht"

        def fake_run(argv, **kw):
            class P:
                returncode, stdout, stderr = 0, "", ""
            if "list" in argv:
                P.stdout = f"1554\t{titel}\n"
            return P()
        m_run.side_effect = fake_run
        res = act.aktion_github_issue(
            {"modus": "schliessen", "titel": titel, "text": "  "},
            {}, {"dry_run": False})
        self.assertEqual(res["status"], "fehler", res)

    @patch.dict(os.environ, {"GH_TOKEN": "test-token"})
    @patch("schaltwerk_actions.subprocess.run")
    def test_betriebssprache_wird_zurueckgenommen(self, m_run):
        """Marken-Wache: Betriebssprache erscheint nicht auf der Meldung."""
        titel = "Schaltwerk: Kanal Mastodon sendet seit 48 h nicht"
        kommentare = []

        def fake_run(argv, **kw):
            class P:
                returncode, stdout, stderr = 0, "", ""
            if "list" in argv:
                P.stdout = f"1554\t{titel}\n"
            if "close" in argv:
                kommentare.append(argv[argv.index("--comment") + 1])
            return P()
        m_run.side_effect = fake_run
        res = act.aktion_github_issue(
            {"modus": "schliessen", "titel": titel,
             "text": "Von der Automatik geschlossen – Workflow grün."},
            {}, {"dry_run": False})
        self.assertEqual(res["status"], "ok", res)
        self.assertEqual(len(kommentare), 1)
        self.assertIn("Abschlussvermerk", kommentare[0])
        self.assertNotIn("Automatik", kommentare[0])
        self.assertNotIn("Workflow", kommentare[0])


if __name__ == "__main__":
    unittest.main(verbosity=2)
