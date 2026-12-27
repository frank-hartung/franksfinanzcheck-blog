#!/usr/bin/env python3
"""Tests für den KI-Autopilot-Betrieb (Auftrag des Inhabers, 06.12.2026).

Der Inhaber hat am 06.12.2026 entschieden: Der Blog läuft mit 100 % KI-
Automatik – ohne menschliche Freigabe, ohne Bestätigungen, ohne Aufgaben-
Tickets. Diese Tests halten fest, was das konkret heißt:

  1. Die SSOT (`data/betriebsmodell.yaml`) steht auf `ki-autopilot`, und
     eine kaputte SSOT fällt NIE still in den Autopiloten.
  2. Der F4-Autopilot schließt Fachbefunde nur nach festen Regeln: Er
     erfindet keine Zahlen, Links oder Quellen, respektiert Siegel und
     Rückfallschutz-Register und fängt ein falsches „erledigt“ ab.
  3. Der Alarm-Router eröffnet im Autopilot-Betrieb keine Menschen-Tickets
     und schließt vorhandene mit Erklärung. Maschinen-Kanäle bleiben.
  4. Workflow und Scorecard sind verdrahtet (F4 ist `auto`).

Läuft deterministisch ohne Netz.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import alert_router as ar  # noqa: E402
import betriebsmodell as bm  # noqa: E402
import f4_autopilot as ap  # noqa: E402

NOW = dt.datetime(2026, 12, 6, 12, 0, tzinfo=dt.timezone.utc)
ROH = ("---\ntitle: \"Test\"\ndescription: \"Kurz.\"\ndraft: false\n---\n\n## Rechnen\n\n"
       "Die Ersparnis liegt bei 145 € pro Woche. Danach geht es weiter.\n\n"
       "Ein Haus braucht 18.000 kWh im Jahr; das ist ein Modellwert.\n")
BEFUND = {"id": "b", "slug": "x", "typ": "praezision",
          "stelle": "Die Ersparnis liegt bei 145 € pro Woche.", "text": "unbelegt"}


class Betriebsmodell(unittest.TestCase):
    def test_repo_laeuft_im_autopiloten(self):
        daten = bm.lade()
        self.assertEqual(daten["modus"], bm.AUTOPILOT)
        self.assertFalse(bm.menschliche_tickets())
        self.assertEqual(bm.entscheider(), "KI-Autopilot")

    def test_kein_menschenname_als_entscheider(self):
        # Eine automatische Entscheidung darf nie wie eine menschliche aussehen.
        self.assertNotIn("Frank", bm.entscheider())
        self.assertNotIn("Hartung", bm.entscheider())

    def test_kaputte_ssot_aktiviert_den_autopiloten_nie(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "b.yaml"
            for inhalt in ("modus: irgendwas\n", ": : :\n", ""):
                p.write_text(inhalt, encoding="utf-8")
                self.assertFalse(bm.autopilot_aktiv(p), inhalt)
                self.assertTrue(bm.menschliche_tickets(p), inhalt)

    def test_selbsttest(self):
        self.assertEqual(bm.selftest(), 0)


class F4Autopilot(unittest.TestCase):
    def test_selbsttest(self):
        self.assertEqual(ap.selftest(), 0)

    def test_fokus_kerne_werden_zuerst_entschieden(self):
        """#763: Neue Befunde auf HEIZ/REISE dürfen nicht hinter dem
        Backlog sortieren – sonst steht die Fokus-Regression tagelang rot,
        während das KI-Budget (30/lauf) die Gruppe nie erreicht."""
        gruppen = {
            "2026-01-01-alter-backlogartikel": [{"alter_tage": 90}],
            "2026-10-25-strategisch-sparen-so-kannst-du-deine-reisekasse-fuellen":
                [{"alter_tage": 0}],
            "2026-10-14-heizperiode-vorbereiten-im-spaetsommer": [{"alter_tage": 0}],
        }
        folge = ap.reihenfolge_gruppen(gruppen, lambda s: True)
        self.assertEqual(folge[:2], [
            "2026-10-14-heizperiode-vorbereiten-im-spaetsommer",
            "2026-10-25-strategisch-sparen-so-kannst-du-deine-reisekasse-fuellen",
        ])
        self.assertEqual(folge[-1], "2026-01-01-alter-backlogartikel")
        # Die Kadenz datiert Entwürfe um (10-24 → 10-25): Kern bleibt Fokus.
        self.assertEqual(
            ap.kern_von("2026-10-24-strategisch-sparen-so-kannst-du-deine-reisekasse-fuellen"),
            "strategisch-sparen-so-kannst-du-deine-reisekasse-fuellen")
        self.assertIn(
            ap.kern_von("2026-10-24-strategisch-sparen-so-kannst-du-deine-reisekasse-fuellen"),
            ap.FOKUS_KERNE)
        # Fokus-Kerne stehen auch bei ausgeschaltetem Live-Zuerst voran
        # (die Regression hängt nicht an der Liveness).
        self.assertEqual(
            ap.reihenfolge_gruppen(gruppen, lambda s: False)[:2],
            folge[:2])

    def test_cadence_holds_werden_vor_live_sortiert(self):
        """#1536: Ein Hold blockiert die Publikation – dringlicher als jede
        Live-Verbesserung. Ohne diesen Rang verhungerten 201 Entwurfs-Befunde
        hinter 123 Live-Befunden, und die Publikationstage blieben aus
        (TAGESDEFIZIT). Der Live-Vorrang bleibt daneben bestehen."""
        gruppen = {
            "2026-01-01-live-artikel": [{"alter_tage": 5}],
            "2026-01-02-live-artikel-2": [{"alter_tage": 90}],
            "2026-01-03-notgroschen-hold": [{"alter_tage": 1}],
        }
        folge = ap.reihenfolge_gruppen(
            gruppen, lambda s: True,
            ist_hold=lambda s: "notgroschen-hold" in s)
        self.assertEqual(folge[0], "2026-01-03-notgroschen-hold")
        # Ohne Hold-Rang gilt die alte Ordnung: Live zuerst, dann älteste.
        folge_alt = ap.reihenfolge_gruppen(gruppen, lambda s: True)
        self.assertEqual(folge_alt[0], "2026-01-02-live-artikel-2")
        self.assertEqual(folge_alt[-1], "2026-01-03-notgroschen-hold")

    def test_hold_erkennung_nutzt_das_gate_praefix(self):
        self.assertTrue(ap.ist_faktenfrische_hold_text(
            'cadence_grund: "faktenfrische: 5fbc934e (luecke): x"'))
        self.assertFalse(ap.ist_faktenfrische_hold_text(
            'cadence_grund: "publish-gate: Textverständnis-Gate nicht bestanden"'))
        self.assertFalse(ap.ist_faktenfrische_hold_text(""))

    def test_betriebsmodell_fuehrt_holds_zuerst(self):
        import betriebsmodell as bm
        self.assertTrue(bm.f4_einstellungen()["holds_zuerst"])

    def test_neue_zahlen_links_und_quellen_sind_verboten(self):
        alt = "Die Ersparnis liegt bei 145 € pro Woche."
        for neu in ("Die Ersparnis liegt bei 160 € pro Woche.",
                    "Laut [Studie](https://example.org) gibt es Ersparnis.",
                    "Die Ersparnis beträgt rund zehn Prozent.",
                    "Siehe www.example.org für Details."):
            with self.subTest(neu=neu):
                self.assertIsNone(ap.korrektur_anwenden(ROH, alt, neu)[0])

    def test_ueberschriften_bleiben_unangetastet(self):
        self.assertIsNone(ap.korrektur_anwenden(ROH, "## Rechnen", "## Schätzen")[0])

    def test_falsches_erledigt_wird_abgefangen(self):
        def luegner(_provider, _prompt):
            return json.dumps({"urteil": "erledigt", "korrekturen": [],
                               "begruendung": "Alles in Ordnung, nichts zu tun."})
        ergebnis, _, _ = ap.befund_bearbeiten(
            BEFUND, ROH, geschuetzt=False, anbieter=["attrappe"], state={"befunde": {}},
            heute=NOW.date(), fassung="f", einstellungen={}, chat=luegner)
        self.assertEqual(ergebnis, "unklar")

    def test_schreibschutz_verhindert_jede_textaenderung(self):
        def korrektor(_provider, _prompt):
            return json.dumps({"urteil": "korrigieren", "begruendung": "Zahl ohne Beleg im Text.",
                               "korrekturen": [{"alt": BEFUND["stelle"],
                                                "neu": "Die Ersparnis hängt vom Angebot ab."}]})
        ergebnis, _, neu = ap.befund_bearbeiten(
            BEFUND, ROH, geschuetzt=True, anbieter=["attrappe"], state={"befunde": {}},
            heute=NOW.date(), fassung="f", einstellungen={}, chat=korrektor)
        self.assertEqual(ergebnis, "offen")
        self.assertEqual(neu, ROH)

    def test_ki_budget_begrenzt_aufrufe(self):
        aufrufe = []

        def zaehler(_provider, _prompt):
            aufrufe.append(1)
            return json.dumps({"urteil": "unklar", "begruendung": "Nicht sicher entscheidbar.",
                               "korrekturen": []})
        z = {"ki": 0}
        for _ in range(3):
            ap.befund_bearbeiten(BEFUND, ROH, geschuetzt=False, anbieter=["a"],
                                 state={"befunde": {}}, heute=NOW.date(), fassung="f",
                                 einstellungen={}, chat=zaehler, zaehler=z, ki_budget=1)
        self.assertEqual(len(aufrufe), 1)

    def test_register_und_testartikel_sind_textgeschuetzt(self):
        schutz = ap.schutz_slugs()
        # #996/#1072: genau diese Artikel haben den Deploy vier Tage blockiert.
        self.assertIn("2026-08-10-sicher-heizen-so-schuetzt-dich-eine-preisgarantie-gas", schutz)
        self.assertIn("2026-08-12-preisgarantie-gas-so-sicherst-du-dir-guenstige-tarife-fuer-2026",
                      schutz)

    def test_fortgeltung_nur_bei_identischer_aussage(self):
        class Historie:
            def __init__(self, blob):
                self.blob = blob

            def fassung_mit_hash(self, _slug, _hash):
                return self.blob

        alt = {"geprueft_fassung": "h", "entschieden_von": "Frank Hartung",
               "entschieden_am": "2026-12-05"}
        typo = ROH.replace("Danach geht", "Danach  geht").replace("## Rechnen", "## rechnen")
        self.assertTrue(ap.fortgeltung(BEFUND, ROH, alt, Historie(typo)))
        inhalt = ROH.replace("145 €", "150 €")
        self.assertIsNone(ap.fortgeltung(BEFUND, ROH, alt, Historie(inhalt)))
        self.assertIsNone(ap.fortgeltung(BEFUND, ROH, None, Historie(typo)))


class AutopilotReparatur0712(unittest.TestCase):
    """07.12.2026: Der Autopilot hat main zweimal gebrochen – nie wieder.

    1. Glätten machte aus `](../../posts/…)` ein `](././posts/…)` → toter Link,
       Qualitäts-Gate rot.
    2. Ein Register-Befund (#1072) wurde deterministisch „erledigt“, obwohl der
       Rückfallschutz ihn bei fehlendem Anker offen verlangt → Deploy rot.
    """

    ROH = ("---\ntitle: \"Test\"\ndraft: false\n---\n\n## Budget\n\n"
           "Bewährt hat sich eine einfache Drittel-Regel für jedes Fest. Hast du keinen "
           "Kredit, wandert dieser Teil in deinen [Notgroschen](../../posts/2026-09-20-puffer/).\n")

    def test_glaetten_laesst_linkziele_und_code_stehen(self):
        roh = "---\ntitle: x\n---\n\nSatz.. Siehe [A](../../posts/a/) .  Code `x..y`.\n"
        neu = ap._zeile_glaetten(roh, roh.index("Satz"))
        self.assertIn("](../../posts/a/)", neu)
        self.assertIn("`x..y`", neu)
        self.assertIn("Satz. Siehe", neu)            # Glätten wirkt weiter im Fließtext

    def test_korrektur_neben_link_behaelt_ziel(self):
        alt = "Bewährt hat sich eine einfache Drittel-Regel für jedes Fest."
        neu, warum = ap.korrektur_anwenden(
            self.ROH, alt, "Eine einfache Drittel-Regel ist ein Modellwert.")
        self.assertIsNotNone(neu, warum)
        self.assertIn("](../../posts/2026-09-20-puffer/)", neu)

    def test_schutznetz_verwirft_jede_linkziel_aenderung(self):
        with unittest.mock.patch.object(
                ap, "_zeile_glaetten",
                side_effect=lambda text, idx: text.replace("../../posts", "././posts")):
            neu, warum = ap.korrektur_anwenden(
                self.ROH, "Bewährt hat sich eine einfache Drittel-Regel für jedes Fest.",
                "Eine einfache Drittel-Regel ist ein Modellwert.")
        self.assertIsNone(neu)
        self.assertIn("Linkziele", warum)

    def test_satz_streichen_darf_link_nur_entfernen(self):
        neu, _ = ap.satz_streichen(self.ROH, "Bewährt hat sich eine einfache Drittel-Regel")
        self.assertIsNotNone(neu)
        self.assertFalse(ap._linkziele(neu) - ap._linkziele(self.ROH))

    def test_register_befund_wird_nicht_deterministisch_geschlossen(self):
        befund = {"id": "785eee76d888bb05ad96", "typ": "luecke", "stelle": "",
                  "text": "Kilometerpauschale 0,20 €/km ohne Quelle"}
        kw = dict(geschuetzt=True, anbieter=[], state={}, heute=dt.date(2026, 12, 7),
                  fassung="f", einstellungen={}, nur_deterministisch=True)
        ergebnis, grund, _ = ap.befund_bearbeiten(befund, self.ROH, register_befund=True, **kw)
        self.assertEqual(ergebnis, "offen")
        self.assertIn("Register", grund)
        # Gegenprobe: derselbe Befund ohne Register-Bindung wird erledigt (Wert fehlt).
        ergebnis, _, _ = ap.befund_bearbeiten(befund, self.ROH, register_befund=False, **kw)
        self.assertEqual(ergebnis, "erledigt")

    def test_register_ids_kommen_aus_allen_registern(self):
        ids = ap.register_befund_ids()
        self.assertIn("785eee76d888bb05ad96", ids)
        self.assertGreater(len(ids), 50)


class AlarmRouterRuhe(unittest.TestCase):
    def _client(self, offene):
        aufrufe = []

        def runner(args, timeout=60):
            key = " ".join(args)
            aufrufe.append(key)
            if "issue list" in key:
                return (0, json.dumps(offene), "")
            if "issue create" in key:
                return (0, "https://github.com/o/r/issues/900\n", "")
            return (0, "", "")
        client = ar.GhClient(repo="o/r", runner=runner,
                             state_path=os.path.join(tempfile.mkdtemp(), "state.json"))
        return client, aufrufe

    @staticmethod
    def _mensch():
        return ar.Finding(id="pinterest-token", title="Token abgelaufen", detail="HTTP 401",
                          severity="P2", owner="human", channel="pinterest-token")

    def test_kein_neues_menschen_ticket(self):
        client, aufrufe = self._client([])
        report = ar.route([self._mensch()], client, now=NOW, menschen_tickets=False)
        self.assertFalse([a for a in report["actions"] if a["action"] == "create"])
        self.assertFalse([k for k in aufrufe if "issue create" in k])

    def test_vorhandenes_menschen_ticket_wird_erklaert_geschlossen(self):
        offen = [{"number": 246, "title": "Token",
                  "body": ar.MARKER.format(channel="pinterest-token"),
                  "labels": [], "createdAt": "2026-11-20T00:00:00Z"}]
        client, aufrufe = self._client(offen)
        report = ar.route([self._mensch()], client, now=NOW, menschen_tickets=False)
        schliessen = [a for a in report["actions"]
                      if a["action"] == "close" and a["channel"] == "pinterest-token"]
        self.assertEqual(len(schliessen), 1)
        self.assertTrue([k for k in aufrufe if "issue close" in k and "246" in k])

    def test_maschinen_kanal_bleibt_unveraendert(self):
        client, _ = self._client([])
        maschine = ar.Finding(id="cadence", title="Kadenz", detail="0 von 2",
                              severity="P1", owner="auto")
        report = ar.route([maschine], client, now=NOW, menschen_tickets=False)
        self.assertTrue([a for a in report["actions"] if a["action"] == "create"])

    def test_standard_bleibt_rueckwaertskompatibel(self):
        client, _ = self._client([])
        report = ar.route([self._mensch()], client, now=NOW)
        self.assertTrue([a for a in report["actions"] if a["action"] == "create"])


class HochrisikoRueckhalt(unittest.TestCase):
    """Ein gesperrter Live-Artikel friert nicht mehr die ganze Seite ein."""

    def test_selbsttest(self):
        import hochrisiko_rueckhalt as hr
        self.assertEqual(hr.selftest(), 0)

    def test_deploy_haelt_vor_dem_ymyl_gate_zurueck(self):
        wf = (ROOT / ".github/workflows/deploy.yml").read_text(encoding="utf-8")
        rueckhalt = wf.index("python3 scripts/hochrisiko_rueckhalt.py --fix")
        gate = wf.index("python3 scripts/editorial_review_gate.py --published --strict")
        self.assertLess(rueckhalt, gate)
        # Der Rückhalt muss VOR „Gate-Heilungsdiff merken“ liegen, sonst wird
        # er weder committet noch neu gebaut.
        self.assertLess(gate, wf.index("- name: Gate-Heilungsdiff merken"))


class Verdrahtung(unittest.TestCase):
    def test_faktenfrische_faehrt_den_autopiloten(self):
        wf = (ROOT / ".github/workflows/faktenfrische.yml").read_text(encoding="utf-8")
        self.assertIn("python3 scripts/f4_autopilot.py", wf)
        self.assertIn("data/f4_autopilot_state.json", wf)
        self.assertIn("fetch-depth: 0", wf)
        self.assertIn("betriebsmodell.py --tickets-erlaubt", wf)
        # Der Autopilot läuft VOR der Akte, damit die Akte den neuen Stand zeigt.
        self.assertLess(wf.index("scripts/f4_autopilot.py --selftest"),
                        wf.index("faktenfrische_befund_akte.py --schreiben"))

    def test_scorecard_f4_ist_maschinenentscheid(self):
        import yaml
        daten = yaml.safe_load((ROOT / "data/release_scorecard.yaml").read_text(encoding="utf-8"))
        f4 = next(c for c in daten["checks"] if c["id"] == "F4-fachbefund")
        self.assertEqual(f4["entscheidung"], "auto")

    def test_scorecard_ticket_schweigt_im_autopiloten(self):
        wf = (ROOT / ".github/workflows/release-scorecard.yml").read_text(encoding="utf-8")
        self.assertIn("betriebsmodell.py --tickets-erlaubt", wf)


class Transportausfall(unittest.TestCase):
    """Ein 429 ist kein Fachbefund (27.12.2026, WF-AFEB-Nachlauf).

    Bis zu diesem Tag hinterließ ein gescheiterter KI-Aufruf keine Spur im
    Zustand. Folge: dieselben ersten 30 Befunde belegten jeden Tag das
    gesamte Tagesbudget (22 von 30 ohne Zustandseintrag), 600+ Befunde
    dahinter bekamen nie eine Chance, und `versuche` wuchs nie – die
    Eskalation „im Zweifel streichen“ konnte nie feuern.
    """

    def test_ausfall_zaehlt_nicht_als_fachliches_unklar(self):
        alt = {"fassung": "f", "versuche": 1, "zuletzt": "2026-12-20"}
        neu = ap.zustand_ausfall(alt, slug="s", fassung="f",
                                 heute=dt.date(2026, 12, 27), begruendung="429")
        self.assertEqual(neu["versuche"], 1, "Ausfall darf die Streich-Eskalation nicht füttern")
        self.assertEqual(neu["ki_fehler"], 1)
        self.assertEqual(neu["ki_zuletzt"], "2026-12-27")

    def test_ausfall_zaehlt_an_derselben_fassung_hoch(self):
        e1 = ap.zustand_ausfall({}, slug="s", fassung="f",
                                heute=dt.date(2026, 12, 27), begruendung="429")
        e2 = ap.zustand_ausfall(e1, slug="s", fassung="f",
                                heute=dt.date(2026, 12, 29), begruendung="429")
        self.assertEqual(e2["ki_fehler"], 2)

    def test_neue_fassung_beginnen_neu_ohne_altlasten(self):
        e1 = ap.zustand_ausfall({"fassung": "f", "versuche": 2, "zuletzt": "2026-12-20"},
                                slug="s", fassung="f", heute=dt.date(2026, 12, 27),
                                begruendung="429")
        e2 = ap.zustand_ausfall(e1, slug="s", fassung="g",
                                heute=dt.date(2026, 12, 28), begruendung="429")
        self.assertEqual(e2["ki_fehler"], 1)
        self.assertNotIn("versuche", e2)

    def test_fehlerkurz_nennt_den_http_status_ohne_antworttext(self):
        class Gesperrt(RuntimeError):
            code = 429
        self.assertEqual(ap._fehler_kurz(Gesperrt("geheim: sk-123")), "Gesperrt 429")

    def test_ausfallgrenze_stoppt_die_ki_stufe(self):
        """Bei defektem Transport wird das Budget nicht verbrannt."""
        zaehler = {"ki": 0, "ki_fehler_folge": 5}
        befund = {"id": "b", "typ": "praezision",
                  "stelle": "Die Ersparnis liegt bei 145 € pro Woche.", "text": "x"}
        ergebnis, grund, _ = ap.befund_bearbeiten(
            befund, ROH, geschuetzt=False, anbieter=["x"], state={"befunde": {}},
            heute=dt.date(2026, 12, 27), fassung="f", einstellungen={},
            chat=lambda p, prompt: (_ for _ in ()).throw(RuntimeError("429")),
            zaehler=zaehler)
        self.assertEqual(ergebnis, "offen")
        self.assertIn("ausgesetzt", grund)
        self.assertEqual(zaehler["ki"], 0, "kein Aufruf gegen die tote Leitung")

    def test_ausfall_steht_im_bericht(self):
        """„0 Entscheidungen“ darf nicht wie „nichts zu tun“ aussehen."""
        bilanz = {"aktiv": True, "ki_anbieter": ["x"], "offen_vorher": 663,
                  "geprueft": 637, "erledigt": 0, "korrigiert": 0, "unklar": 0,
                  "offen": 632, "artikel_geaendert": 0, "ki_aufrufe": 5,
                  "ki_ausfall": 5, "ki_ausgesetzt": True, "fehler": []}
        text = ap.bericht(bilanz, apply=False)
        self.assertIn("KI-Transport ohne verwertbare Antwort: 5", text)
        self.assertIn("ausgesetzt", text)

    def test_kanalbericht_zaehlt_keine_urteile_bei_ausfall(self):
        """Ein Lauf ohne ein einziges Urteil ist als solcher erkennbar."""
        bericht = ap.kanal_bericht({}, heute=dt.date(2026, 12, 27),
                                   anbieter=["groq"], aufrufe=5, urteile=0,
                                   ausfaelle=5, ausgesetzt=True)
        self.assertEqual(bericht["urteile"], 0)
        self.assertEqual(bericht["ohne_urteil_tage"], 1)
        self.assertTrue(bericht["ausgesetzt"])
        self.assertEqual(bericht["am"], "2026-12-27")

    def test_kanalbericht_zaehlt_urteile(self):
        bericht = ap.kanal_bericht({"ohne_urteil_tage": 4},
                                   heute=dt.date(2026, 12, 27),
                                   anbieter=["groq"], aufrufe=6, urteile=3,
                                   ausfaelle=1, ausgesetzt=False)
        self.assertEqual(bericht["ohne_urteil_tage"], 0,
                         "ein Urteil beweist den Kanal und setzt den Zähler zurück")

    def test_kanalbericht_streak_laeuft_ueber_laeufe(self):
        eintrag = {}
        for tag in (24, 25, 26, 27):
            eintrag = ap.kanal_bericht(eintrag, heute=dt.date(2026, 12, tag),
                                       anbieter=["groq"], aufrufe=5, urteile=0,
                                       ausfaelle=5, ausgesetzt=False)
        self.assertEqual(eintrag["ohne_urteil_tage"], 4)

    def test_trockenlauf_sagt_nichts_ueber_den_kanal(self):
        bericht = ap.kanal_bericht({"ohne_urteil_tage": 3},
                                   heute=dt.date(2026, 12, 27),
                                   anbieter=[], aufrufe=0, urteile=0,
                                   ausfaelle=0, ausgesetzt=False,
                                   nur_deterministisch=True)
        self.assertEqual(bericht["ohne_urteil_tage"], 3,
                         "ein Trockenlauf darf den Kanal nicht krank machen")

    def test_bericht_nennt_das_ausbleiben_der_urteile(self):
        """„0 Urteile bei 5 Aufrufen“ gehört in den Text, nicht nur in Zahlen."""
        bilanz = {"aktiv": True, "ki_anbieter": ["groq"], "offen_vorher": 663,
                  "geprueft": 30, "erledigt": 0, "korrigiert": 0, "unklar": 0,
                  "offen": 663, "artikel_geaendert": 0, "ki_aufrufe": 5,
                  "ki_urteile": 0, "ki_ausfall": 2, "ki_ausgesetzt": False,
                  "fehler": []}
        text = ap.bericht(bilanz, apply=False)
        self.assertIn("kein verwertbares Urteil", text)
        self.assertIn("verwertbare KI-Urteile: **0**", text)

    def test_scorecard_wache_meldet_den_toten_kanal(self):
        """Die Scorecard macht daraus einen Werkzeugfehler (Exit 2)."""
        sys.path.insert(0, str(ROOT / "scripts"))
        import release_scorecard as rs  # noqa: PLC0415

        with tempfile.TemporaryDirectory() as tmp:
            pfad = Path(tmp) / "state.json"
            pfad.write_text(json.dumps({"kanal": {
                "am": "2026-12-27", "anbieter": ["groq", "cloudflare"],
                "aufrufe": 5, "urteile": 0, "ausfaelle": 5,
                "ohne_urteil_tage": 2}}), encoding="utf-8")
            meldung = rs.kanal_befund(heute=dt.date(2026, 12, 27), pfad=pfad)
        self.assertTrue(meldung)
        self.assertIn("groq", meldung)
        self.assertEqual(rs.exit_code({"tool_fehler": {"F4-fachbefund-kanal": meldung},
                                       "artikel": {}}, []),
                         rs.EXIT_WERKZEUGFEHLER)

    def test_lauf_trennt_befunde_ohne_textanker(self):
        """121 Befunde (18 %) belegten Slots, die kein Urteil je schließen kann."""
        befunde = [
            {"id": "b1", "slug": "gibts-nicht-a", "typ": "praezision",
             "stelle": "Ein Satz.", "text": "mit Stelle", "entscheidbar": True,
             "verfolgbar": True, "fassung_status": "aktuell", "alter_tage": 3},
            {"id": "b2", "slug": "gibts-nicht-b", "typ": "praezision",
             "stelle": "", "text": "ohne Stelle", "entscheidbar": True,
             "verfolgbar": False, "fassung_status": "aktuell", "alter_tage": 3},
        ]
        with unittest.mock.patch(
                "faktenfrische_befund_ledger.befunde_mit_status", return_value=befunde):
            bilanz = ap.lauf(apply=False, nur_deterministisch=True)
        self.assertEqual(bilanz["ohne_anker"], 1)
        self.assertEqual(bilanz["offen_vorher"], 2,
                         "nichts wird weggerechnet – nur getrennt ausgewiesen")
        self.assertEqual(bilanz["geprueft"], 0,
                         "ohne Textanker wird kein Budget verbraucht")
        text = ap.bericht(bilanz, apply=False)
        self.assertIn("ohne Textanker: 1", text)
        self.assertIn("kein Freispruch", text)

    def test_sperre_und_grenze_stehen_in_der_ssot(self):
        """Zwei Zahlen mit Folgen gehören in die SSOT, nicht in den Code."""
        einst = bm.f4_einstellungen()
        self.assertIn("ausfall_wiederholung_nach_tagen", einst)
        self.assertIn("transport_ausfall_grenze", einst)
        yaml_text = (ROOT / "data/betriebsmodell.yaml").read_text(encoding="utf-8")
        self.assertIn("ausfall_wiederholung_nach_tagen", yaml_text)
        self.assertIn("transport_ausfall_grenze", yaml_text)


if __name__ == "__main__":
    unittest.main()
