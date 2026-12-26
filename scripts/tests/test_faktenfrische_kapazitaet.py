#!/usr/bin/env python3
"""Regressionstests für die Frischhalte-Deckung (Issue #912, 29.10.2026).

DER BEFUND, DEN DIESE DATEI FESTSCHREIBT
========================================
Die Release-Scorecard („Produktionswahrheit“) war ab dem 27.10.2026 jeden
Tag rot, und Ticket #912 ließ sich nicht schließen. Gemeldet wurde das
Symptom: „Faktenalter blockiert“ bei zehn, dann dreizehn Artikeln.

Die Ursache stand nirgends, weil sie niemand rechnete:

    Bedarf   = Σ 1/Intervall über den Bestand
             = 2,58 Faktenprüfungen je Tag (≈ 18/Woche bei 106 Seiten)
    Angebot  = 3 Artikel je Lauf × 2 Läufe je Woche = 0,86/Tag
    Deckung  = 33 %

Jede Woche wurden also zwölf Seiten mehr überfällig, als geprüft werden
konnten. Die Scorecard konnte NIE grün werden – ein Dauer-Alarm ohne
Schließpfad, den die eigene Governance (C14) verbietet.

Die Intervalle waren richtig. Geliefert wurde zu wenig. Diese Datei hält
die Reparatur in fünf Richtungen fest:

  1. BEDARF ist eine Rechnung, keine Zählung: 1/Intervall je Seite.
  2. ANGEBOT kommt aus dem echten Plan (cron) und dem echten Budget.
  3. EDF statt Klassenrang: Die früheste Frist zuerst – sonst verhungern
     Standard-Seiten (90 Tage) hinter saisonalen (30 Tage) unbegrenzt.
  4. VORLAUF: Arbeit beginnt vor der roten Kante, nicht an ihr.
  5. Der REPO-ZUSTAND ist gedeckt – die Kadenz hält den Bestand, und die
     Scorecard nennt die Ursache statt nur das Symptom.
  6. #1023: Das C45-Urteil prüft den PLAN, den der Lauf wirklich fährt
     (bei Auto-Skalierung das empfohlene Budget), nicht den Sockel als
     vermeintlichen Alltag. Reserve unter dem harten Limit ist Pflicht;
     Dauer-Spitzenbetrieb und strukturelle Unterdeckung sind rot.
  7. #1039: „Heute“ ist der ruhigste Tag, nicht der härteste – die
     Prüftermine sind BÜNDEL. Diese Datei hält die Spitzentag-Messung
     (`spitzenlast_stichtag`), ihre drei Zustände und den
     Kalender-Sweep des ausgelieferten Korridors (52 Montage) fest.
  8. #1107: Die Projektion in die Zukunft rechnet den WEG des Bots, nicht
     den eingefrorenen Stand von heute. Der eingefrorene Stand machte aus
     einer Messung „rot am 26.11./31.12.“. Diese Datei hält beide Richtungen
     fest: das Fehlbild bleibt rot, die Trajektorie wird grün, ein echter
     Engpass bleibt rot (`ProjektionTrajektorieTest`).
  9. #1107, Selbstheilung: Die Regel „Zukunft ab heute“ steht in
     `projektions_ausgangspunkt`; die CLI (`main`) benutzt sie – geprüft
     durch den Einstiegspunkt, nicht nur durch `plan`. Das Urteil nennt
     zusätzlich den ersten Tag, an dem etwas reißt (`kadenz_horizont`),
     damit ein Ticket ein Datum aus dem heutigen Lauf trägt statt einer
     Momentaufnahme (`KadenzHorizontTest`, `MessungSelbstheilungTest`).

Alle Proben laufen gegen eingefrorene Tage (Uhr-Zwang, `selftest_clock`):
Ein Test, der die Wanduhr liest, ist eine Verabredung mit dem Kalender.
"""
from __future__ import annotations

import contextlib
import datetime as dt
import io
import json
import os
import sys
import unittest
import unittest.mock as mock
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import faktenfrische as ff                      # noqa: E402
import faktenfrische_kapazitaet as kap          # noqa: E402

PROBETAG = dt.date(2026, 10, 29)


def cfg_probe(budget: int = 3, limit: int = 10) -> dict:
    return {
        "intervalle": {"ymyl_tage": 45, "standard_tage": 90, "saison_tage": 30,
                       "erstrecherche_bei_erstellung": True},
        "budget": {"max_artikel_pro_lauf": budget, "auto_skalierung": True,
                   "hartes_limit_pro_lauf": limit},
        "planung": {"vorlauf_tage": 7, "nachhol_frist_tage": 7,
                    "horizont_tage": 120, "min_deckung_prozent": 110},
    }


def kap_probe_bundel(n: int = 8) -> list[dict]:
    """n saisonale Seiten (Intervall 30) mit derselben Frist PROBETAG + 10.

    Vorlaufbeginn ist PROBETAG + 3: Erst dann kann der Bot sie arbeiten –
    genau das macht den Unterschied zwischen Weg und eingefrorenem Stand.
    """
    letzte = PROBETAG - dt.timedelta(days=20)
    return [{"slug": f"bundel-{i:03d}", "titel": "Heizung Winter saisonal",
             "beschreibung": "", "keywords": ["Heizung"], "pillar": "energie",
             "faktencheck": letzte}
            for i in range(n)]


def ueberfaellig(n: int, start: int = 0) -> list[dict]:
    """n saisonale Seiten (Intervall 30), alle seit gestern überfällig."""
    basis = PROBETAG - dt.timedelta(days=31)
    return [{"slug": f"probe-{start + i:03d}",
             "titel": "Heizung Winter saisonal", "beschreibung": "",
             "keywords": ["Heizung"], "pillar": "energie",
             "faktencheck": basis}
            for i in range(n)]


class CronPlanTest(unittest.TestCase):
    """Das Angebot wird gelesen, nicht abgetippt (slot_wache-Prinzip)."""

    def test_taeglicher_plan_ist_ein_lauf(self):
        self.assertEqual(kap.laeufe_je_tag(["40 4 * * *"])[0], 1.0)

    def test_zwei_wochentage_sind_zwei_siebentel(self):
        self.assertEqual(kap.laeufe_je_tag(["40 4 * * 2,4"])[0], 2 / 7)

    def test_stundenraster_und_werktage(self):
        self.assertEqual(kap.laeufe_je_tag(["0 */6 * * *"])[0], 4.0)
        self.assertEqual(kap.laeufe_je_tag(["0 6 * * 1-5"])[0], 5 / 7)

    def test_sonntag_ist_null_und_sieben(self):
        self.assertEqual(kap.laeufe_je_tag(["0 6 * * 7"])[0], 1 / 7)

    def test_kalenderbindung_wird_nicht_geraten(self):
        # Monatsgebundene Pläne sind keine Tagesrate – lieber „nicht lesbar“.
        self.assertIsNone(kap.laeufe_je_tag(["0 6 1 * *"])[0])
        self.assertIsNone(kap.laeufe_je_tag(["quatsch"])[0])
        self.assertIsNone(kap.laeufe_je_tag([])[0])
        self.assertIsNone(kap.feld_werte("*/0", 0, 23))

    def test_workflow_datei_liefert_den_plan(self):
        laeufe, hinweise = kap.laeufe_aus_workflow()
        self.assertIsNotNone(laeufe, f"Plan nicht lesbar: {hinweise}")
        self.assertGreaterEqual(laeufe, 0.9,
                                "Der Bestands-Takt muss mindestens täglich "
                                "laufen – sonst ist #912 zurück")


class BedarfTest(unittest.TestCase):
    """Σ 1/Intervall – unabhängig davon, wie viele Seiten heute rot sind."""

    def test_dreissig_saisonale_seiten_brauchen_eine_pruefung_je_tag(self):
        self.assertAlmostEqual(
            kap.bedarf_je_tag(ueberfaellig(30), cfg_probe(), PROBETAG), 1.0,
            places=6)

    def test_ueberfaelligkeit_erhoeht_den_bedarf_nicht(self):
        cfg = cfg_probe()
        frisch = [{"slug": "f1", "titel": "Heizung Winter saisonal",
                   "beschreibung": "", "keywords": ["Heizung"], "pillar": "",
                   "faktencheck": PROBETAG}]
        alt = [dict(frisch[0], faktencheck=PROBETAG - dt.timedelta(days=31))]
        self.assertAlmostEqual(kap.bedarf_je_tag(frisch, cfg, PROBETAG),
                               kap.bedarf_je_tag(alt, cfg, PROBETAG), places=6)

    def test_klassen_haben_die_ssot_intervalle(self):
        cfg = cfg_probe()
        saison = ff.faelligkeit({"titel": "Heizung", "keywords": [],
                                 "faktencheck": PROBETAG}, cfg, PROBETAG)
        stino = ff.faelligkeit({"titel": "Aufräumen", "keywords": [],
                                "faktencheck": PROBETAG}, cfg, PROBETAG)
        self.assertEqual((saison["intervall"], stino["intervall"]), (30, 90))


class FristTest(unittest.TestCase):
    """Die Frist kommt aus der EINEN Fälligkeitsregel (C19, keine zweite)."""

    def test_faelligkeit_liefert_frist_und_restlaufzeit(self):
        cfg = cfg_probe()
        art = {"titel": "Heizung", "keywords": [],
               "faktencheck": PROBETAG - dt.timedelta(days=24)}
        status = ff.faelligkeit(art, cfg, PROBETAG)
        self.assertEqual(status["frist"], PROBETAG + dt.timedelta(days=6))
        self.assertEqual(status["restlaufzeit"], 6)
        self.assertFalse(status["faellig"])

    def test_erstrecherche_hat_keine_frist(self):
        status = ff.faelligkeit({"titel": "Heizung", "keywords": [],
                                 "faktencheck": None},
                                cfg_probe(), PROBETAG)
        self.assertIsNone(status["frist"])
        self.assertTrue(status["faellig"])


class DeckungsTest(unittest.TestCase):
    """Die Rechnung, die den Dauer-Alarm #912 erklärt."""

    def test_unterdeckte_kadenz_wird_rot_gerechnet(self):
        # 60 überfällige Seiten (Bedarf 2,0/Tag) gegen 2 Läufe/Woche mit 3:
        # 0,86/Tag = 43 % – dieselbe Klasse wie der Produktionsbefund.
        p = kap.plan(ueberfaellig(60), cfg_probe(), 3, 2 / 7, PROBETAG,
                     lauftage=kap.lauf_tage(["40 4 * * 2,4"], PROBETAG, 120))
        self.assertEqual(round(p["deckung_prozent"]), 43)
        self.assertFalse(p["rueckstand_abgebaut"])

    def test_taeglicher_takt_deckt_den_bestand(self):
        # 15 überfällige Seiten, 3 je Tag: in 4 Tagen weg (Frist 7).
        p = kap.plan(ueberfaellig(15), cfg_probe(), 3, 1.0, PROBETAG)
        self.assertGreaterEqual(p["deckung_prozent"], 110)
        self.assertTrue(p["rueckstand_abgebaut"])

    def test_am_heutigen_stichtag_offener_rueckstand_ist_nicht_abgebaut(self):
        # Am Fälligkeitstag gibt es noch keine VERSPÄTUNG. Ohne Lauftag ist
        # die fällige Arbeit trotzdem offen und darf nicht als erledigt gelten.
        seite = ueberfaellig(1)[0]
        seite["faktencheck"] = PROBETAG - dt.timedelta(days=30)
        p = kap.plan([seite], cfg_probe(), 1, 1.0, PROBETAG,
                     horizont_tage=0, lauftage=set())
        self.assertEqual(p["faellig"], 1)
        self.assertEqual(p["verletzungen_alt"], 0)
        self.assertIsNone(p["abbau_tage"])
        self.assertFalse(p["rueckstand_abgebaut"])

    def test_grosser_rueckstand_zieht_die_auto_skalierung_nach(self):
        # 60 Seiten bei 3 je Tag bräuchten 19 Tage – die Frist ist 7. Genau
        # dafür existiert `budget.auto_skalierung` (Sockel 3, Limit 10).
        p = kap.plan(ueberfaellig(60), cfg_probe(), 3, 1.0, PROBETAG)
        self.assertFalse(p["rueckstand_abgebaut"])
        emp = kap.empfohlenes_budget(ueberfaellig(60), cfg_probe(), 1.0, PROBETAG)
        self.assertTrue(emp["erreicht"])
        self.assertGreater(emp["budget"], 3)

    def test_abbau_dauert_bei_kleiner_kapazitaet_laenger(self):
        seiten = ueberfaellig(60)
        schnell = kap.plan(seiten, cfg_probe(), 10, 1.0, PROBETAG)["abbau_tage"]
        langsam = kap.plan(seiten, cfg_probe(), 4, 1.0, PROBETAG)["abbau_tage"]
        self.assertLess(schnell, langsam)

    def test_leerer_bestand_ist_kein_alarm(self):
        p = kap.plan([], cfg_probe(), 3, 1.0, PROBETAG)
        self.assertEqual((p["faellig"], p["puenktlich"]), (0, True))
        self.assertEqual(p["deckung_prozent"], 100.0)


class ReihenfolgeTest(unittest.TestCase):
    """EDF statt Klassenrang – sonst verhungert die Standard-Klasse."""

    def test_frueheste_frist_zuerst(self):
        seiten = ueberfaellig(4)
        # Eine Standard-Seite (90 Tage), die LÄNGST überfällig ist, muss vor
        # einer gerade fälligen saisonalen Seite drankommen.
        standard = {"slug": "standard-alt", "titel": "Aufräumen mit System",
                    "beschreibung": "", "keywords": ["Ordnung"], "pillar": "",
                    "faktencheck": PROBETAG - dt.timedelta(days=200)}
        saison = {"slug": "saison-gerade", "titel": "Heizung Winter saisonal",
                  "beschreibung": "", "keywords": ["Heizung"], "pillar": "",
                  "faktencheck": PROBETAG - dt.timedelta(days=30)}
        eintraege = kap.eintraege_bauen(seiten + [standard, saison],
                                        cfg_probe(), PROBETAG)
        nach_ziel = sorted(eintraege, key=lambda e: (e["ziel"], e["frist"]))
        self.assertEqual(nach_ziel[0]["slug"], "standard-alt")

    def test_erstrecherche_hat_auch_in_der_simulation_vorrang(self):
        # Der echte Lauf priorisiert Erstrecherche (prio 0) vor einer alten
        # Frist. ``status.get('prio') or 9`` verwandelte diese 0 in 9 und ließ
        # den simulierten Bot die andere Seite wählen. Verglichen wird mit der
        # echten Auswahlregel, nicht einer zweiten Test-Sortierung.
        neu = {"slug": "neu", "titel": "Heizung", "beschreibung": "",
               "keywords": [], "pillar": "", "bereich": "artikel",
               "faktencheck": None}
        alt = {"slug": "alt", "titel": "Aufräumen", "beschreibung": "",
               "keywords": [], "pillar": "", "bereich": "artikel",
               "faktencheck": PROBETAG - dt.timedelta(days=200)}
        cfg = cfg_probe()
        bestand = [dict(a, _faellig=ff.faelligkeit(a, cfg, PROBETAG))
                   for a in (alt, neu)]
        echte_auswahl = sorted(bestand,
                               key=lambda a: ff.edf_schluessel(a, a["_faellig"]))[0]
        eintraege = kap.eintraege_bauen(bestand, cfg, PROBETAG)
        self.assertEqual(next(e for e in eintraege if e["slug"] == "neu")["prio"], 0)
        lauf = kap.simuliere(eintraege, 1, PROBETAG, 0, {PROBETAG})
        self.assertEqual(echte_auswahl["slug"], "neu")
        self.assertEqual(list(lauf["letzte_pruefung"]), [echte_auswahl["slug"]])

    def test_erstrecherche_wird_danach_zum_normalen_folgetermin(self):
        neu = {"slug": "neu", "titel": "Heizung", "beschreibung": "",
               "keywords": [], "pillar": "", "bereich": "artikel",
               "faktencheck": None}
        alt = {"slug": "alt", "titel": "Aufräumen", "beschreibung": "",
               "keywords": [], "pillar": "", "bereich": "artikel",
               "faktencheck": PROBETAG - dt.timedelta(days=200)}
        eintraege = kap.eintraege_bauen([alt, neu], cfg_probe(), PROBETAG)
        morgen = PROBETAG + dt.timedelta(days=1)
        lauf = kap.simuliere(eintraege, 1, PROBETAG, 1, {PROBETAG, morgen})
        self.assertEqual(lauf["letzte_pruefung"], {"neu": PROBETAG, "alt": morgen})

    def test_deaktivierte_erstrecherche_erzeugt_keinen_erfundenen_prueftermin(self):
        neu = {"slug": "neu", "titel": "Heizung", "beschreibung": "",
               "keywords": [], "pillar": "", "faktencheck": None}
        cfg = cfg_probe()
        cfg["intervalle"]["erstrecherche_bei_erstellung"] = False
        status = ff.faelligkeit(neu, cfg, PROBETAG)
        self.assertFalse(status["faellig"])
        self.assertIsNone(status["frist"])
        with self.assertRaisesRegex(ValueError, "neu.*Frist|Frist.*neu"):
            kap.eintraege_bauen([neu], cfg, PROBETAG)

    def test_ungueltige_oder_fehlende_prioritaet_ist_keine_erstrecherche(self):
        neu = {"slug": "neu", "titel": "Heizung", "beschreibung": "",
               "keywords": [], "pillar": "", "faktencheck": None}
        status = ff.faelligkeit(neu, cfg_probe(), PROBETAG)
        for wert in (None, "ungueltig"):
            with self.subTest(prio=wert), \
                    mock.patch.object(ff, "faelligkeit", return_value=dict(status, prio=wert)):
                with self.assertRaisesRegex(ValueError, "[Pp]riorit"):
                    kap.eintraege_bauen([neu], cfg_probe(), PROBETAG)
        del status["prio"]
        with mock.patch.object(ff, "faelligkeit", return_value=status):
            with self.assertRaisesRegex(ValueError, "[Pp]riorit"):
                kap.eintraege_bauen([neu], cfg_probe(), PROBETAG)

    def test_keine_seite_verhungert_im_horizont(self):
        # Genug Kapazität: Jede Seite wird innerhalb ihres Horizonts erledigt.
        eingabe = ueberfaellig(10) + [
            {"slug": f"std-{i}", "titel": "Aufräumen mit System",
             "beschreibung": "", "keywords": ["Ordnung"], "pillar": "",
             "faktencheck": PROBETAG - dt.timedelta(days=30 + i * 5)}
            for i in range(10)]
        p = kap.plan(eingabe, cfg_probe(), 10, 1.0, PROBETAG)
        self.assertEqual(p["verletzungen_neu"], 0)
        self.assertTrue(p["rueckstand_abgebaut"])


class VorlaufTest(unittest.TestCase):
    """Arbeit beginnt vor der roten Kante (#912: Der Vorlauf ist die Heilung)."""

    def test_zieltag_liegt_vor_der_frist(self):
        eintrag = kap.eintraege_bauen(
            [{"slug": "x", "titel": "Heizung", "keywords": [],
              "faktencheck": PROBETAG - dt.timedelta(days=5)}],
            cfg_probe(), PROBETAG)[0]
        self.assertEqual((eintrag["frist"] - eintrag["ziel"]).days, 7)

    def test_ohne_vorlauf_bleibt_die_frist(self):
        cfg = cfg_probe()
        cfg["planung"]["vorlauf_tage"] = 0
        eintrag = kap.eintraege_bauen(
            [{"slug": "x", "titel": "Heizung", "keywords": [],
              "faktencheck": PROBETAG - dt.timedelta(days=5)}], cfg, PROBETAG)[0]
        self.assertEqual(eintrag["ziel"], eintrag["frist"])


class DossierSerialisierungTest(unittest.TestCase):
    """Der Lauf darf nicht am ersten echten Prüfdatum sterben.

    `faelligkeit()` trägt seit #912 die Frist als `datetime.date`. Das
    Dossier-JSON schreibt den ganzen Fälligkeitsblock mit – ohne Rückfall
    stirbt der ERSTE Lauf mit echtem Prüfdatum an „Object of type date is
    not JSON serializable“. Ein Fehler, der erst in Produktion auffällt,
    ist genau die Klasse, die diese Reparatur beenden soll.
    """

    def test_dossier_json_mit_frist_ist_serialisierbar(self):
        import json
        import tempfile
        art = {"slug": "probe", "titel": "Heizung Winter saisonal",
               "pfad": str(ROOT / "content" / "posts" / "probe" / "index.md"),
               "pillar": "energie", "keywords": [], "beschreibung": "",
               "faktencheck": PROBETAG - dt.timedelta(days=40)}
        faellig = ff.faelligkeit(art, cfg_probe(), PROBETAG)
        self.assertIsInstance(faellig["frist"], dt.date)
        dossier = {"erzeugt": "2026-10-29 10:00 UTC", "begriffe": [],
                   "kanaele": [], "treffer": [], "fehler": []}
        geo = ff.geo_reife(art)
        with tempfile.TemporaryDirectory() as tmp:
            alt = ff.DOSSIER_DIR
            ff.DOSSIER_DIR = tmp
            try:
                md = ff.dossier_schreiben(art, dossier, geo, faellig, [],
                                          trocken=False)
                self.assertTrue(md.endswith(".md"))
                daten = json.loads(Path(md[:-3] + ".json").read_text(encoding="utf-8"))
            finally:
                ff.DOSSIER_DIR = alt
        self.assertEqual(daten["faellig"]["frist"],
                         (PROBETAG - dt.timedelta(days=10)).isoformat())
        self.assertEqual(daten["faellig"]["restlaufzeit"], -10)


class EmpfehlungTest(unittest.TestCase):
    """Das Budget folgt dem Bedarf – mit Sockel, Limit und ehrlichem Nein."""

    def test_empfehlung_baut_rueckstand_fristgerecht_ab(self):
        emp = kap.empfohlenes_budget(ueberfaellig(60), cfg_probe(), 1.0, PROBETAG)
        self.assertTrue(emp["erreicht"])
        self.assertGreaterEqual(emp["budget"], emp["sockel"])
        self.assertLessEqual(emp["budget"], emp["limit"])
        self.assertTrue(emp["plan"]["rueckstand_abgebaut"])

    def test_empfehlung_bleibt_nie_unter_dem_sockel(self):
        emp = kap.empfohlenes_budget(ueberfaellig(1), cfg_probe(budget=3),
                                     1.0, PROBETAG)
        self.assertEqual(emp["budget"], 3)

    def test_strukturelle_unterdeckung_wird_ausgesprochen(self):
        emp = kap.empfohlenes_budget(ueberfaellig(200), cfg_probe(), 1.0, PROBETAG)
        self.assertFalse(emp["erreicht"])
        self.assertEqual(emp["budget"], emp["limit"])

    def test_automatik_schaltet_sich_ab_wenn_gewuenscht(self):
        cfg = cfg_probe()
        cfg["budget"]["auto_skalierung"] = False
        budget, info = ff.budget_fuer_lauf(cfg, ueberfaellig(60), PROBETAG)
        self.assertEqual(budget, 3)
        self.assertIn("Sockel", info["quelle"])

    def test_erstellungstakt_bleibt_beim_sockel(self):
        # `--neu` fragt „was ist neu?“, nicht „wie viel Rückstand ist da?“.
        budget, info = ff.budget_fuer_lauf(cfg_probe(), ueberfaellig(60),
                                           PROBETAG, auto_erlaubt=False)
        self.assertEqual(budget, 3)
        self.assertIn("Erstellungstakt", info["quelle"])

    def test_handbetrieb_gewinnt(self):
        budget, info = ff.budget_fuer_lauf(cfg_probe(), ueberfaellig(60),
                                           PROBETAG, explizit=1)
        self.assertEqual((budget, info["quelle"]), (1, "--max"))


class C45UrteilTest(unittest.TestCase):
    """Das Urteil der Deckungswache ist rein und prüfbar (C45, #1023).

    Der Vertrag darf nicht eine zweite, abweichende Schwelle erfinden.
    Diese Probe hält die drei Zustände fest, die #1023 ausgelöst haben:
    Plan mit Reserve (grün), Dauer-Spitzenbetrieb (rot) und strukturelle
    Unterdeckung (rot).
    """

    def basis(self, **overrides):
        werte = {
            "seiten": 112, "bedarf": 2.73, "mindest": 110, "laeufe": 1.0,
            "sockel": 4, "limit": 10, "budget": 4,
            "kapazitaet": 4.0, "kapazitaet_spitze": 10.0,
            "auto": True, "empfehlung_erreicht": True,
            "plan_puenktlich": True, "plan_rueckstand_abgebaut": True,
        }
        werte.update(overrides)
        return werte

    def test_plan_mit_reserve_ist_gruen(self):
        self.assertEqual(kap.c45_urteil(self.basis()), [])

    def test_dauer_spitzenbetrieb_ist_rot(self):
        funde = kap.c45_urteil(self.basis(budget=10, kapazitaet=10.0))
        self.assertTrue(any("Dauer-Spitzenbetrieb" in f for f in funde))

    def test_unterdeckung_ist_rot(self):
        funde = kap.c45_urteil(self.basis(budget=3, kapazitaet=3.0))
        self.assertTrue(any("unterdeckt" in f for f in funde))

    def test_strukturelle_unterdeckung_ist_rot(self):
        funde = kap.c45_urteil(self.basis(
            budget=10, kapazitaet=10.0, empfehlung_erreicht=False))
        self.assertTrue(any("strukturell" in f for f in funde))

    def test_fester_sockel_ist_pruefbar(self):
        # Ohne Auto-Skalierung ist der Sockel der Plan – hier mit Reserve.
        self.assertEqual(kap.c45_urteil(self.basis(auto=False)), [])

    def test_sockel_ueber_limit_ist_rot(self):
        funde = kap.c45_urteil(self.basis(
            sockel=11, limit=10, budget=11, kapazitaet=11.0,
            kapazitaet_spitze=10.0))
        self.assertTrue(any("Ungültiger Korridor" in f for f in funde))

    def test_fristbruch_ist_rot(self):
        funde = kap.c45_urteil(self.basis(plan_puenktlich=False))
        self.assertTrue(any("Frist" in f for f in funde))

    def test_zu_kleines_limit_ist_rot(self):
        funde = kap.c45_urteil(self.basis(
            bedarf=20.0, budget=10, kapazitaet=10.0, kapazitaet_spitze=10.0))
        self.assertTrue(any("strukturell" in f for f in funde))

    def test_deckung_liefert_das_urteil(self):
        import governance_contract as gc
        zahlen, fehler = gc._c45_deckung()
        self.assertIsNone(fehler, fehler)
        self.assertIn("urteil", zahlen)
        # Unter Kunstzeit ist der unveränderte Bestand zwangsläufig veraltet.
        # Die Rechnung muss das echte Urteil weitergeben, aber nicht grün sein.
        self.assertEqual(zahlen["urteil"],
                         kap.c45_urteil(zahlen, ssot_pfad=gc.C45_SSOT))
        if not os.environ.get("FFC_FREMD_UHR"):
            self.assertEqual(zahlen["urteil"], [])


class RepoZustandTest(unittest.TestCase):
    """Der ausgelieferte Zustand selbst muss gedeckt sein – sonst ist #912 zurück."""

    def setUp(self):
        self.cfg = ff.lade_config()
        self.artikel = ff.alle_artikel("alle")

    def test_ssot_nennt_alle_planungsgroessen(self):
        planung = self.cfg.get("planung") or {}
        budget = self.cfg.get("budget") or {}
        for feld in ("vorlauf_tage", "nachhol_frist_tage", "horizont_tage",
                     "min_deckung_prozent"):
            self.assertIsNotNone(planung.get(feld), f"planung.{feld} fehlt")
        for feld in ("auto_skalierung", "hartes_limit_pro_lauf",
                     "max_artikel_pro_lauf"):
            self.assertIsNotNone(budget.get(feld), f"budget.{feld} fehlt")
        self.assertTrue(budget["auto_skalierung"],
                        "Ein festes Budget unter wachsendem Bestand war #912")

    def test_kadenz_deckt_den_bestand(self):
        laeufe, hinweise = kap.laeufe_aus_workflow()
        self.assertIsNotNone(laeufe, f"Laufplan nicht lesbar: {hinweise}")
        bedarf = kap.bedarf_je_tag(self.artikel, self.cfg)
        vorgaben = kap.budget_vorgaben(self.cfg)
        mindest = int(kap.planung(self.cfg)["min_deckung_prozent"])
        sockel = int(vorgaben["max_artikel_pro_lauf"])
        limit = int(vorgaben["hartes_limit_pro_lauf"])
        auto = bool(vorgaben.get("auto_skalierung"))
        # Der Plan, den der Lauf wirklich fährt: bei Auto-Skalierung das
        # empfohlene Budget (Sockel als Untergrenze), sonst der Sockel.
        empfehlung = kap.empfohlenes_budget(self.artikel, self.cfg, laeufe,
                                            PROBETAG)
        budget = max(sockel, int(empfehlung["budget"])) if auto else sockel
        kapazitaet = kap.kapazitaet_je_tag(budget, laeufe)
        self.assertGreater(
            kapazitaet, bedarf * mindest / 100.0,
            f"Kadenz unterdeckt: {kapazitaet:.2f}/Tag gegen {bedarf:.2f}/Tag "
            f"Bedarf ({mindest} % verlangt) – #912 kommt zurück")
        # Reserve: Der Plan darf das harte Limit nicht vollständig
        # verbrauchen – sonst ist die Kadenz nur im Dauer-Spitzenbetrieb
        # grün (#1023).
        self.assertLess(budget, limit,
                        "Der Plan verbraucht das harte Limit vollständig – "
                        "Dauer-Spitzenbetrieb statt Reserve (#1023)")
        self.assertTrue(empfehlung["erreicht"],
                        "Auch das harte Limit baut den Rückstand nicht "
                        "fristgerecht ab (#912)")
        spitze = kap.kapazitaet_je_tag(limit, laeufe)
        self.assertGreaterEqual(spitze, kapazitaet,
                                "hartes Limit muss über dem Plan liegen")

    def test_vollrueckstand_nach_97_tagen_behaelt_reserve(self):
        """Vollrückstand: jede Seite überfällig, die Nachholfrist verbraucht.

        Der Tag kommt aus dem Bestand (späteste Frist + Nachholfrist), nicht
        aus dem Kalender. Bis zum 14.11.2026 stand hier der 09.02.2027
        (04.11.2026 + 90 + 7 = 97 Tage); seit im Bestand eine Seite mit Frist
        11.02.2027 liegt, war das kein Vollrückstand mehr – der Test meldete
        eine „neue“ Frist, die es im Vollrückstand nicht geben kann
        (`kap.vollrueckstand_stichtag`). Kein beobachteter Betriebszustand.
        """
        stichtag = kap.vollrueckstand_stichtag(self.artikel, self.cfg)
        self.assertIsNotNone(stichtag, "Der Bestand nennt keine einzige Frist")
        laeufe, hinweise = kap.laeufe_aus_workflow()
        self.assertIsNotNone(laeufe, f"Laufplan nicht lesbar: {hinweise}")
        horizont = int(kap.planung(self.cfg)["horizont_tage"])
        nachhol = int(kap.planung(self.cfg)["nachhol_frist_tage"])
        lauftage = kap.lauftage_aus_workflow(stichtag, horizont)
        self.assertIsNotNone(lauftage, "Der echte Laufkalender fehlt")
        emp = kap.empfohlenes_budget(self.artikel, self.cfg, laeufe, stichtag,
                                     lauftage=lauftage)
        plan = emp["plan"]
        # Die Voraussetzung des Szenarios, gemessen statt angenommen: Jede
        # Seite mit Frist ist überfällig. Sonst misst der Test etwas anderes,
        # als sein Name sagt – so wie vom 13. bis 14.11.2026.
        mit_frist = sum(1 for art in self.artikel
                        if ff.faelligkeit(art, self.cfg, stichtag).get("frist"))
        self.assertEqual(plan["ueberfaellig"], mit_frist,
                         f"Kein Vollrückstand am {stichtag}: "
                         f"{plan['ueberfaellig']} von {mit_frist} Seiten überfällig")
        self.assertEqual(plan["verletzungen_neu"], 0,
                         "Im Vollrückstand gibt es keine neue Frist")
        lage = (f"{mit_frist} Seiten am {stichtag}, Abbau in "
                f"{plan['abbau_tage']} Tagen (erlaubt {nachhol}), nötiges "
                f"Budget {emp['budget']}, hartes Limit {emp['limit']}, "
                f"Folgefristen gerissen: {plan['verletzungen_folge']}")
        rat = ("`budget.hartes_limit_pro_lauf` in "
               "data/agent_reach/faktenfrische.yaml neu messen und anheben "
               "(nötiges Budget plus Reserve) – Betreiberentscheidung")
        self.assertTrue(emp["erreicht"],
                        f"Das harte Limit baut den Vollrückstand nicht "
                        f"fristgerecht ab: {lage}. {rat}.")
        self.assertTrue(plan["puenktlich"], f"Folgefrist gerissen: {lage}")
        self.assertTrue(plan["rueckstand_abgebaut"],
                        f"Der Alt-Rückstand bleibt über die Nachholfrist: {lage}")
        self.assertLessEqual(plan["abbau_tage"], nachhol)
        self.assertLess(emp["budget"], emp["limit"],
                        f"Der Vollrückstand verbraucht die gesamte Reserve: "
                        f"{lage}. {rat}.")
        bedarf = kap.bedarf_je_tag(self.artikel, self.cfg, stichtag)
        mindest = int(kap.planung(self.cfg)["min_deckung_prozent"])
        self.assertGreater(kap.kapazitaet_je_tag(emp["budget"], laeufe),
                           bedarf * mindest / 100.0)

    def test_vollrueckstand_tag_folgt_dem_bestand(self):
        """Die frühere Konstante ist ein Sonderfall der Regel – und nur der."""
        def seite(slug, geprueft):
            return {"slug": slug, "titel": "Haushaltsbuch führen",
                    "beschreibung": "", "keywords": [], "pillar": "",
                    "faktencheck": geprueft}
        alt = [seite("a", dt.date(2026, 10, 20)), seite("b", dt.date(2026, 11, 4))]
        status = ff.faelligkeit(alt[1], self.cfg, dt.date(2026, 11, 4))
        self.assertEqual(status["frist"] - dt.date(2026, 11, 4),
                         dt.timedelta(days=90),
                         "Probe-Seite ist nicht mehr Standardintervall 90")
        nachhol = int(kap.planung(self.cfg)["nachhol_frist_tage"])
        erwartet = dt.date(2026, 11, 4) + dt.timedelta(days=90 + nachhol)
        self.assertEqual(kap.vollrueckstand_stichtag(alt, self.cfg), erwartet)
        if nachhol == 7:
            self.assertEqual(erwartet, dt.date(2027, 2, 9),
                             "04.11.2026 + 97 Tage war der 09.02.2027")
        # Eine später geprüfte Seite verschiebt den Tag – genau das hat die
        # Konstante am 13.11.2026 nicht mitgemacht.
        neu = alt + [seite("c", dt.date(2026, 11, 13))]
        self.assertEqual(kap.vollrueckstand_stichtag(neu, self.cfg),
                         erwartet + dt.timedelta(days=9))
        # Der Messtag selbst spielt keine Rolle.
        self.assertEqual(
            kap.vollrueckstand_stichtag(neu, self.cfg, dt.date(2031, 1, 1)),
            kap.vollrueckstand_stichtag(neu, self.cfg, dt.date(2026, 11, 14)))

    def test_empfehlung_ist_im_korridor(self):
        laeufe, _ = kap.laeufe_aus_workflow()
        emp = kap.empfohlenes_budget(self.artikel, self.cfg, laeufe, PROBETAG)
        self.assertGreaterEqual(emp["budget"], emp["sockel"])
        self.assertLessEqual(emp["budget"], emp["limit"])

    def test_scorecard_nennt_die_ursache(self):
        quelle = (ROOT / "scripts" / "release_scorecard.py").read_text(encoding="utf-8")
        self.assertIn("faktenfrische_kapazitaet", quelle,
                      "Ohne Deckungsrechnung nennt das Ticket nur das Symptom")
        self.assertIn("Deckung", quelle)

    def test_workflow_faehrt_den_deckungs_nachweis(self):
        wf = (ROOT / ".github" / "workflows" / "faktenfrische.yml").read_text(
            encoding="utf-8")
        self.assertIn("faktenfrische_kapazitaet.py", wf)
        self.assertIn("--wache", wf)

    def test_kapazitaet_misst_ueber_die_eine_regel(self):
        quelle = (ROOT / "scripts" / "faktenfrische_kapazitaet.py").read_text(
            encoding="utf-8")
        self.assertIn("ff.faelligkeit", quelle,
                      "Eine eigene Fälligkeitsregel wäre eine zweite Wahrheit")
        for eigen in ("alter >=", "timedelta(days=30)", "timedelta(days=45)"):
            self.assertNotIn(eigen, quelle,
                             f"`{eigen}` riecht nach zweiter Intervallrechnung")


class SpitzentagTest(unittest.TestCase):
    """Der Bündeltag wird mitgemessen – mit derselben Planrechnung (#1039).

    Befund vom 04.11.2026: Die Wache war am ruhigen Stichtag grün; drei
    Wochen später kippten 23 Seiten mit demselben Prüfdatum gemeinsam in
    die Überfälligkeit. Der Sockel 4 trug diese Schübe nicht (am
    26.11. und 02.12. wären 38 Seiten zu spät). Diese Tests halten die
    Heilung fest – in beide Richtungen: Befund wird rot, Fehlalarm bleibt
    grün, und „nicht gemessen“ steht nie wie „grün“ aus (C33).
    """

    def _builtin(self):
        stichtag = PROBETAG
        basis = stichtag - dt.timedelta(days=20)
        stau = [{"slug": f"bundel-{i:03d}", "titel": "Heizung Winter saisonal",
                 "beschreibung": "", "keywords": ["Heizung"],
                 "pillar": "energie", "faktencheck": basis}
                for i in range(10)]
        return stau, cfg_probe(budget=1, limit=10)

    def test_stichtage_nennt_beginn_und_frist(self):
        stau, cfg = self._builtin()
        kandidaten = kap.spitzenlast_stichtage(stau, cfg, PROBETAG)
        self.assertEqual([d.isoformat() for d in kandidaten],
                         ["2026-10-29", "2026-11-01", "2026-11-08"])

    def test_zu_kleines_budget_wird_am_buendeltag_rot(self):
        stau, cfg = self._builtin()
        finde = kap.spitzenlast_stichtag(stau, cfg, 1, 1.0, PROBETAG)
        self.assertIsNotNone(finde)
        self.assertEqual((finde["stichtag"].isoformat(), finde["offen"],
                          finde["frisch"]), ("2026-11-01", 2, 10))

    def test_genuegend_grosses_budget_bleibt_gruen(self):
        stau, cfg = self._builtin()
        self.assertIsNone(kap.spitzenlast_stichtag(stau, cfg, 4, 1.0, PROBETAG))

    def test_spitze_zahlen_steht_immer_in_den_zahlen(self):
        stau, cfg = self._builtin()
        gruen = kap.spitze_zahlen(stau, cfg, 4, 1.0, PROBETAG)
        self.assertEqual(set(gruen), {"spitze_geprueft"})
        self.assertGreater(gruen["spitze_geprueft"], 0)
        rot = kap.spitze_zahlen(stau, cfg, 1, 1.0, PROBETAG)
        self.assertEqual(rot["spitze_puenktlich"], False)
        self.assertEqual(rot["spitze_stichtag"], "2026-11-01")

    def test_spitzenlast_ist_rot(self):
        # 04.11.2026 (#1039): Der Stichtag war grün, drei Wochen später
        # standen 23 Seiten mit demselben Prüfdatum gemeinsam zu spät.
        funde = kap.c45_urteil(C45UrteilTest().basis(
            spitze_stichtag="2026-11-26", spitze_offen=37,
            spitze_puenktlich=False))
        self.assertTrue(any("Spitzenlast" in f for f in funde))

    def test_spitzenlast_ohne_befund_bleibt_gruen(self):
        # Gegenprobe: Ein Bündeltag, den der Plan trägt, ist kein Befund.
        # Ohne diese Probe würde „Spitzenlast“ bei jeder Zeile anschlagen.
        self.assertEqual(kap.c45_urteil(C45UrteilTest().basis(
            spitze_stichtag="2026-11-26", spitze_offen=0,
            spitze_puenktlich=True)), [])

    def test_spitzenlast_ohne_messung_ist_kein_freibrief(self):
        # Fehlt die Messung ganz (alter Aufrufer), darf das Urteil nicht
        # stillschweigend „grün“ bedeuten – es prüft dann nur den Stichtag.
        # Das ist Absicht: die Messung selbst ist die Pflicht (s. u.).
        self.assertEqual(kap.c45_urteil(C45UrteilTest().basis()), [])

    def test_jeder_stichtag_wird_gebunden_geprueft(self):
        # Der Vertrag muss den Bündeltag MITMESSEN, nicht nur den Stichtag.
        import governance_contract as gc
        zahlen, fehler = gc._c45_deckung()
        self.assertIsNone(fehler, fehler)
        # Ohne Befund fehlt `spitze_stichtag` – aber nie der Beleg, DASS
        # gemessen wurde. Sonst wäre „nicht geprüft“ von „grün“ nicht zu
        # unterscheiden (C33).
        self.assertIn("spitze_geprueft", zahlen)
        self.assertGreater(int(zahlen["spitze_geprueft"]), 0,
                           "kein einziger Bündeltag geprüft – die Messung fehlt")
        self.assertEqual(
            zahlen["urteil"],
            kap.c45_urteil(zahlen, ssot_pfad=gc.C45_SSOT),
            "Der Vertrag urteilt – die eine Stelle, nicht eine zweite Schwelle")


class BuenndelWacheSweepTest(unittest.TestCase):
    """Der ausgelieferte Korridor trägt den Bestand auch am Bündeltag.

    Dauerhafte Absicherung gegen die Rückkehr von #1039: Nicht nur der
    heutige Stichtag, sondern jeder Montag im Folgejahr wird mit derselben
    Spitzentag-Messung geprüft. Schlägt der Test rot, ist der Sockel
    (`budget.max_artikel_pro_lauf` in `data/agent_reach/faktenfrische.yaml`)
    dem Bestandswachstum hinterher – eine Entscheidung, kein Schweigen.
    Unter der Fremd-Uhr (FFC_FREMD_UHR, +97 Tage) liegt der gesamte Bestand
    überfällig, es gibt keine frischen Seiten – der Test bleibt grün.
    """

    MONATAGE = 52

    def test_kein_montag_im_folgejahr_reisst_die_frist(self):
        cfg = ff.lade_config()
        artikel = ff.alle_artikel("alle")
        laeufe, hinweise = kap.laeufe_aus_workflow()
        self.assertIsNotNone(laeufe, f"Laufplan nicht lesbar: {hinweise}")
        sockel = int(kap.budget_vorgaben(cfg)["max_artikel_pro_lauf"])
        limit = int(kap.budget_vorgaben(cfg)["hartes_limit_pro_lauf"])
        stichtag = ff.heute()
        erster_montag = stichtag + dt.timedelta(days=(7 - stichtag.weekday()) % 7)
        befunde = []
        for i in range(self.MONATAGE):
            tag = erster_montag + dt.timedelta(weeks=i)
            # Ausgangspunkt ist HEUTE (#1107): Der Montag wird mit dem Stand
            # gemessen, den der Bot bis dahin hinterlässt – nicht mit dem heute
            # eingefrorenen Prüfdatum. Die eingefrorene Sicht war ein Fehlbild.
            finde = kap.spitzenlast_stichtag(artikel, cfg, sockel, laeufe, tag,
                                             basis=stichtag)
            if finde is not None:
                befunde.append((tag.isoformat(), finde["stichtag"].isoformat(),
                                finde["offen"], finde["frisch"]))
        self.assertEqual(
            befunde, [],
            "Der Sockel trägt den Bündeltag nicht – #1039 ist zurück. "
            f"{len(befunde)} von {self.MONATAGE} Montagen reißen die Frist; "
            f"schlimmster: {max(befunde, key=lambda b: b[2]) if befunde else '–'}. "
            f"Sockel ({sockel}) dem Bestandswachstum anpassen (Limit {limit}) "
            "oder die Bündelung entzerren – Entscheidung des Herausgebers "
            "in data/agent_reach/faktenfrische.yaml.")

    def test_der_sweep_hat_zaehne_ein_zu_kleines_budget_wird_rot(self):
        # Gegenprobe (#1107): Der Sweep darf nicht blind werden, wenn die
        # Trajektorie großzügiger rechnet. Budget 2 reißt an den ersten Montagen.
        cfg = ff.lade_config()
        artikel = ff.alle_artikel("alle")
        laeufe, _ = kap.laeufe_aus_workflow()
        stichtag = ff.heute()
        erster_montag = stichtag + dt.timedelta(days=(7 - stichtag.weekday()) % 7)
        rot = [kap.spitzenlast_stichtag(artikel, cfg, 2, laeufe,
                                        erster_montag + dt.timedelta(weeks=i),
                                        basis=stichtag)
               for i in range(4)]
        self.assertTrue(any(r is not None for r in rot),
                        "Ein Budget von 2 je Lauf muss am Bündeltag reißen – "
                        "sonst misst die Wache nichts mehr")


class ProjektionTrajektorieTest(unittest.TestCase):
    """Die Projektion in die Zukunft rechnet den Weg des Bots (#1107, 06.11.2026).

    Befund: Die Wache rechnete einen Stichtag im Zukunft mit dem HEUTIGEN,
    eingefrorenen Prüfdatum jeder Seite. Das unterstellt, der Bot prüfe in
    der Zwischenzeit nichts. Am Bestand vom 06.11.2026 ergab das „rot am
    26.11. und 31.12.“ (30 bzw. 104 überfällige Seiten) – die echte Trajektorie
    (Budget 4 bis 16) hat an beiden Tagen 0 überfällige und 0 gerissene Fristen.

    Diese Tests halten beide Richtungen fest: Die eingefrorene Projektion
    bleibt als Fehlbild rot, die Trajektorie wird grün, wo der Bot trägt – und
    ein echter Engpass bleibt rot (die Wache darf nicht blind werden).
    """

    @staticmethod
    def _bundel(n: int = 8) -> list[dict]:
        """n saisonale Seiten mit derselben Frist PROBETAG + 10 (siehe Helfer)."""
        return kap_probe_bundel(n)

    def test_eingefrorene_projektion_ist_kurz_vor_der_frist_rot(self):
        # Das Fehlbild (wie am 26.11.): Der Tag liegt kurz vor der Frist, die
        # Seiten gelten dort noch nicht als fällig („neu“), und der Stand von
        # heute ist eingefroren – als hätte der Bot die Tage davor nichts geprüft.
        # Am Fristtag selbst zählten sie als Rückstand; deshalb P+9 (#1107).
        bundel = self._bundel(8)
        cfg = cfg_probe(budget=2, limit=10)
        tag = PROBETAG + dt.timedelta(days=9)
        # `plan` ohne basis misst den Stand des Stichtags (historischer
        # Vergleich). Die Messung, aus der ein Ticket entsteht (`messe`),
        # friert von sich aus NICHT ein – siehe MessungSelbstheilungTest.
        p = kap.plan(bundel, cfg, 2, 1.0, tag)
        self.assertFalse(p["puenktlich"],
                         "Der Test verliert seinen Zweck, wenn das Fehlbild grün wird")
        self.assertGreater(p["verletzungen_neu"], 0)

    def test_trajektorie_am_buendeltag_ist_gruen(self):
        # Dieselbe Seitenmenge, dieselbe Frist, derselbe Tag – aber der Bot hat
        # ab dem Vorlaufbeginn (PROBETAG + 3) gearbeitet: 2 je Tag, 8 Seiten in
        # vier Tagen. Der Stand am Tag ist daher ohne offene Frist.
        bundel = self._bundel(8)
        cfg = cfg_probe(budget=2, limit=10)
        tag = PROBETAG + dt.timedelta(days=9)
        p = kap.plan(bundel, cfg, 2, 1.0, tag, basis=PROBETAG)
        self.assertTrue(p["puenktlich"], p["verletzungen"])
        self.assertEqual(p["verletzungen_neu"], 0)
        self.assertEqual(p["ueberfaellig"], 0)

    def test_echter_engpass_bleibt_rot(self):
        # Gegenprobe: 12 Seiten, Budget 1 – acht Plätze bis zur Frist reichen
        # nicht. Die Trajektorie muss das sehen, sonst ist die Wache blind.
        bundel = self._bundel(12)
        cfg = cfg_probe(budget=1, limit=10)
        p = kap.plan(bundel, cfg, 1, 1.0, PROBETAG, basis=PROBETAG)
        self.assertFalse(p["puenktlich"])
        self.assertGreater(p["verletzungen_neu"], 0)

    def test_spitzentag_nutzt_den_stand_des_bots(self):
        # Die Spitzentag-Messung bewertet den Bündeltag mit dem Stand, den der
        # Bot dorthin hinterlässt – nicht mit dem eingefrorenen von heute.
        bundel = self._bundel(8)
        cfg = cfg_probe(budget=2, limit=10)
        self.assertIsNone(kap.spitzenlast_stichtag(bundel, cfg, 2, 1.0, PROBETAG))
        zahlen = kap.spitze_zahlen(bundel, cfg, 2, 1.0, PROBETAG)
        self.assertNotIn("spitze_puenktlich", zahlen,
                         "Ein Bündel, das der Bot trägt, ist kein Befund")
        self.assertGreater(zahlen["spitze_geprueft"], 0)

    def test_stand_am_heutigen_tag_ist_unveraendert(self):
        bundel = self._bundel(8)
        cfg = cfg_probe(budget=2, limit=10)
        stande = kap.bestand_trajektorie(bundel, cfg, 2, 1.0, PROBETAG, {PROBETAG})
        self.assertEqual(stande[PROBETAG], bundel)

    def test_stand_an_einem_tag_haengt_nicht_vom_horizont_ab(self):
        # Kausalität: Was der Bot bis zu einem Tag tut, hängt nicht davon ab,
        # wie weit man danach rechnet. Sonst wäre die Trajektorie Zufall.
        bundel = self._bundel(8)
        cfg = cfg_probe(budget=2, limit=10)
        ziel = PROBETAG + dt.timedelta(days=5)
        kurz = kap.bestand_trajektorie(bundel, cfg, 2, 1.0, PROBETAG, {ziel})
        lang = kap.bestand_trajektorie(bundel, cfg, 2, 1.0, PROBETAG,
                                       {ziel, PROBETAG + dt.timedelta(days=60)})
        self.assertEqual(kurz[ziel], lang[ziel])

    def test_stand_am_tagesbeginn_zaehlt_jeden_tagesplatz_genau_einmal(self):
        # Der Stand gilt ZU BEGINN des Tages: Tag 3 und Tag 4 sind mit je zwei
        # Plätzen verarbeitet (vier Seiten), Tag 5 gehört dem Restart. Ein Stand
        # nach der Verarbeitung würde Tag 5 doppelt zählen (#1107).
        bundel = self._bundel(8)
        cfg = cfg_probe(budget=2, limit=10)
        ziel = PROBETAG + dt.timedelta(days=5)
        stand = kap.bestand_trajektorie(bundel, cfg, 2, 1.0, PROBETAG, {ziel})[ziel]
        geprueft = [a for a in stand if a["faktencheck"] > PROBETAG - dt.timedelta(days=20)]
        self.assertEqual(len(geprueft), 4,
                         "Tage 3 und 4 mit je zwei Plätzen: vier Seiten sind geprüft")



class ProjektionsAusgangspunktTest(unittest.TestCase):
    """Die Regel „Zukunft ab heute“ steht an EINER Stelle (#1107).

    Sie ist die Selbstheilung des Messfehlers: Kein Aufrufer muss (oder kann)
    entscheiden, ob ein Zukunftstag eingefroren oder als Weg gerechnet wird –
    `projektions_ausgangspunkt` entscheidet es, und `plan` weist einen
    Ausgangspunkt NACH dem Stichtag fail-closed ab.
    """

    def test_zukunft_setzt_heute_auf(self):
        self.assertEqual(
            kap.projektions_ausgangspunkt(PROBETAG + dt.timedelta(days=20),
                                          PROBETAG), PROBETAG,
            "Ein Zukunftstag muss ab heute gerechnet werden, sonst ist es #1107")

    def test_heute_und_vergangenheit_bleiben_nachweis(self):
        self.assertEqual(kap.projektions_ausgangspunkt(PROBETAG, PROBETAG),
                         PROBETAG)
        self.assertEqual(
            kap.projektions_ausgangspunkt(PROBETAG - dt.timedelta(days=20),
                                          PROBETAG),
            PROBETAG - dt.timedelta(days=20),
            "Ein vergangener Stichtag ist ein Nachweis jenes Tages – kein Weg")

    def test_ausgangspunkt_nach_dem_stichtag_wirft(self):
        nachher = PROBETAG + dt.timedelta(days=1)
        with self.assertRaises(ValueError):
            kap.plan(ueberfaellig(1), cfg_probe(), 1, 1.0, PROBETAG, basis=nachher)
        with self.assertRaises(ValueError):
            kap.spitzenlast_stichtag(ueberfaellig(1), cfg_probe(), 1, 1.0,
                                     PROBETAG, basis=nachher)

    def test_eingefrorener_vergleich_bleibt_ausdruecklich_moeglich(self):
        # Der historische Vergleich („was hätte der Stand von heute gesagt?“)
        # ist kein Unfall, sondern ein benannter Parameter – und er MUSS sich
        # vom Weg unterscheiden, sonst wäre die Heilung nicht messbar.
        bundel = kap_probe_bundel(8)
        cfg = cfg_probe(budget=2, limit=10)
        tag = PROBETAG + dt.timedelta(days=9)
        eingefroren = kap.plan(bundel, cfg, 2, 1.0, tag, basis=tag)
        weg = kap.plan(bundel, cfg, 2, 1.0, tag, basis=PROBETAG)
        self.assertFalse(eingefroren["puenktlich"])
        self.assertTrue(weg["puenktlich"])
        self.assertFalse(eingefroren["projiziert"])
        self.assertTrue(weg["projiziert"])
        self.assertEqual(weg["basis"], PROBETAG.isoformat())


class MessartDreiZustaendeTest(unittest.TestCase):
    """Drei Zustände statt zwei – die Gegenprobe ist laut (#1107, 10.11.2026).

    BEFUND: `trajektorie: false` bedeutete zweierlei – „Stand von heute“ UND
    „Zukunftstag mit dem Prüfstand seines eigenen Tages“. Im Klartext stand
    für beide derselbe Satz („Nachweis, keine Projektion in die Zukunft“).
    Genau dieser Satz machte aus dem Fehlbild ein Ticket. Jetzt entscheidet
    `projektions_modus`, und der dritte Zustand ist nicht mehr still:
    Warnung im Klartext, `eingefroren: true` im JSON, kein Ticket, keine
    Wache – und `--gegenprobe` als einziger Weg dorthin.
    """

    ZIEL = PROBETAG + dt.timedelta(days=9)

    def test_modus_trennt_heute_von_der_eingefrorenen_zukunft(self):
        self.assertEqual(
            kap.projektions_modus(self.ZIEL, PROBETAG, PROBETAG),
            kap.PROJEKTION_WEG)
        self.assertEqual(
            kap.projektions_modus(PROBETAG, PROBETAG, PROBETAG),
            kap.PROJEKTION_NACHWEIS)
        self.assertEqual(
            kap.projektions_modus(PROBETAG - dt.timedelta(days=3),
                                  PROBETAG - dt.timedelta(days=3), PROBETAG),
            kap.PROJEKTION_NACHWEIS,
            "Ein vergangener Stichtag ist ein Nachweis – keine Gegenprobe")
        self.assertEqual(
            kap.projektions_modus(self.ZIEL, self.ZIEL, PROBETAG),
            kap.PROJEKTION_EINGEFROREN)

    def test_ausgangspunkt_nach_dem_stichtag_ist_kein_zustand(self):
        with self.assertRaises(ValueError):
            kap.projektions_modus(PROBETAG, PROBETAG + dt.timedelta(days=1),
                                  PROBETAG)

    def test_messe_markiert_die_gegenprobe_und_ihre_warnung(self):
        bundel = kap_probe_bundel(8)
        cfg = cfg_probe(budget=2, limit=10)
        with mock.patch.object(ff, "heute", return_value=PROBETAG):
            gegen = kap.messe(bundel, cfg, 1.0, self.ZIEL,
                              basis=self.ZIEL, budget=2)
            weg = kap.messe(bundel, cfg, 1.0, self.ZIEL, budget=2)
        self.assertTrue(gegen["projektion"]["eingefroren"])
        self.assertEqual(gegen["projektion"]["modus"], kap.PROJEKTION_EINGEFROREN)
        self.assertEqual(gegen["projektion"]["warnung"], kap.EINGEFROREN_WARNUNG)
        self.assertFalse(gegen["projektion"]["trajektorie"])
        self.assertEqual(weg["projektion"]["modus"], kap.PROJEKTION_WEG)
        self.assertFalse(weg["projektion"]["eingefroren"])
        self.assertIsNone(weg["projektion"]["warnung"])
        # Das Fehlbild bleibt sichtbar, der Weg bleibt grün – sonst prüft
        # der Test nichts (Gegenprobe in beide Richtungen).
        self.assertFalse(gegen["puenktlich"])
        self.assertTrue(weg["puenktlich"], weg["verletzungen"])

    def test_klartext_stellt_den_rahmen_vor_die_zahlen(self):
        bundel = kap_probe_bundel(8)
        cfg = cfg_probe(budget=2, limit=10)
        with mock.patch.object(ff, "heute", return_value=PROBETAG):
            gegen = kap.messe(bundel, cfg, 1.0, self.ZIEL,
                              basis=self.ZIEL, budget=2)
        zeilen = kap.diagnose_zeilen(gegen, markdown=False)
        warnung = [i for i, z in enumerate(zeilen)
                   if "Eingefrorene Gegenprobe" in z]
        horizont = [i for i, z in enumerate(zeilen) if "Weg des Bots" in z]
        self.assertEqual(warnung, [0],
                         f"Der Rahmen muss die erste Zeile sein: {zeilen}")
        self.assertTrue(horizont and warnung[0] < horizont[0], zeilen)
        self.assertTrue(any("im eingefrorenen Stand" in z for z in zeilen), zeilen)

    def test_wache_verweigert_eine_eingefrorene_gegenprobe(self):
        fehler = io.StringIO()
        with mock.patch.object(ff, "heute", return_value=PROBETAG), \
                mock.patch.object(sys, "argv", [
                    "faktenfrische_kapazitaet.py", "--gegenprobe",
                    "--stichtag", self.ZIEL.isoformat(), "--wache"]), \
                contextlib.redirect_stderr(fehler):
            rc = kap.main()
        self.assertEqual(rc, 2, "Eine Wache auf einer Gegenprobe ist ein "
                                "Scheinnachweis (#1107)")
        self.assertIn("Gegenprobe", fehler.getvalue())

    def test_gegenprobe_verlangt_einen_zukunftstag(self):
        for argv in (["--gegenprobe", "--stichtag", PROBETAG.isoformat()],
                     ["--gegenprobe"]):
            fehler = io.StringIO()
            with mock.patch.object(ff, "heute", return_value=PROBETAG), \
                    mock.patch.object(sys, "argv",
                                      ["faktenfrische_kapazitaet.py", *argv]), \
                    contextlib.redirect_stderr(fehler):
                rc = kap.main()
            self.assertEqual(rc, 2, argv)
            self.assertIn("ZUKUNFTSTAG" if len(argv) > 1 else "--stichtag",
                          fehler.getvalue())


class KadenzHorizontTest(unittest.TestCase):
    """Der Weg des Bots wird als DATUM berichtet – nicht nur als Urteil (#1107).

    „Rot“ ohne Tag ist eine Meinung. `kadenz_horizont` nennt den ersten Tag,
    an dem ein Prüftermin reißt, und den Horizont, bis zu dem gemessen wurde.
    Dieselbe Simulation, die das Urteil fällt, liefert das Datum (C19).
    """

    def test_plan_nennt_den_ersten_gerissenen_tag(self):
        bundel = kap_probe_bundel(12)
        cfg = cfg_probe(budget=1, limit=10)
        p = kap.plan(bundel, cfg, 1, 1.0, PROBETAG, basis=PROBETAG)
        kh = p["kadenz_horizont"]
        self.assertTrue(kh["geprueft"])
        self.assertFalse(kh["weg_frei"])
        self.assertFalse(p["puenktlich"])
        # Nur Termine mit ZUKÜNFTIGER Frist sind der „Weg“ – der Alt-Rückstand
        # wird über `rueckstand_abgebaut` beurteilt, nicht doppelt gezählt.
        self.assertEqual(kh["verletzungen"],
                         p["verletzungen_neu"] + p["verletzungen_folge"])
        self.assertEqual(kh["rueckstand_verletzungen"], p["verletzungen_alt"])
        # Der Tag, an dem die Verletzung sichtbar wird, liegt nie VOR der Frist.
        self.assertGreaterEqual(dt.date.fromisoformat(kh["erstverletzung"]),
                                dt.date.fromisoformat(kh["erstverletzung_frist"]))
        self.assertTrue(kh["erstverletzung_seite"].startswith("bundel-"))

    def test_alt_rueckstand_ist_kein_weg_befund(self):
        # Eine heute überfällige Seite ist ein Rückstand (Nachholfrist), kein
        # gerissener Zukunftstermin. Sonst stünde in jedem Ticket mit einer
        # Altlast „der Weg reißt heute“ (#1107).
        alt = ueberfaellig(2)
        cfg = cfg_probe(budget=4, limit=10)
        p = kap.plan(alt, cfg, 4, 1.0, PROBETAG, basis=PROBETAG)
        self.assertGreater(p["verletzungen_alt"], 0)
        self.assertTrue(p["kadenz_horizont"]["weg_frei"])
        self.assertIsNone(p["kadenz_horizont"]["erstverletzung"])
        self.assertGreater(p["kadenz_horizont"]["rueckstand_verletzungen"], 0)

    def test_folgetermin_einer_altlast_ist_ein_neuer_weg_befund(self):
        # Ein alter Rückstand wird am ersten Tag erledigt. Reißt später der
        # NEUE Folgetermin, ist er nicht wieder die alte Verspätung: Sonst
        # widerspricht „Weg frei“ dem roten Pünktlichkeitsurteil.
        alt = ueberfaellig(1)
        p = kap.plan(alt, cfg_probe(), 1, 1.0, PROBETAG,
                     horizont_tage=31, lauftage={PROBETAG})
        kh = p["kadenz_horizont"]
        self.assertTrue(p["rueckstand_abgebaut"])
        self.assertFalse(p["puenktlich"])
        self.assertEqual(p["verletzungen_alt"], 1)
        self.assertEqual(p["verletzungen_folge"], 1)
        self.assertFalse(kh["weg_frei"])
        self.assertEqual(kh["verletzungen"], 1)
        self.assertEqual(kh["rueckstand_verletzungen"], 1)
        self.assertEqual(kh["erstverletzung"],
                         (PROBETAG + dt.timedelta(days=31)).isoformat())

    def test_neuer_termin_bleibt_bei_grossem_altrueckstand_sichtbar(self):
        # Die API liefert nur 20 Details. Mehr als 20 alte Verspätungen
        # dürfen den Grund für ein NEU gerissenes Ziel nicht verdrängen.
        alt = ueberfaellig(25)
        neu = {"slug": "neue-frist", "titel": "Heizung Winter saisonal",
               "beschreibung": "", "keywords": ["Heizung"], "pillar": "energie",
               "faktencheck": PROBETAG - dt.timedelta(days=29)}
        p = kap.plan(alt + [neu], cfg_probe(), 1, 1.0, PROBETAG,
                     horizont_tage=2)
        self.assertGreater(p["verletzungen_alt"], 20)
        self.assertEqual(p["verletzungen_neu"], 1)
        self.assertEqual(p["kadenz_horizont"]["erstverletzung_seite"], "neue-frist")
        self.assertTrue(any(v["slug"] == "neue-frist" for v in p["verletzungen"]))
        self.assertLessEqual(len(p["verletzungen"]), 20)

    def test_weg_frei_nennt_den_horizont(self):
        bundel = kap_probe_bundel(8)
        cfg = cfg_probe(budget=2, limit=10)
        p = kap.plan(bundel, cfg, 2, 1.0, PROBETAG, basis=PROBETAG)
        kh = p["kadenz_horizont"]
        self.assertTrue(kh["weg_frei"])
        self.assertIsNone(kh["erstverletzung"])
        self.assertEqual(kh["verletzungen"], 0)
        self.assertEqual(dt.date.fromisoformat(kh["bis"]),
                         PROBETAG + dt.timedelta(days=p["horizont_tage"]))

    def test_messung_nennt_ihren_ausgangspunkt(self):
        bundel = kap_probe_bundel(8)
        cfg = cfg_probe(budget=2, limit=10)
        tag = PROBETAG + dt.timedelta(days=9)
        m = kap.messe(bundel, cfg, 1.0, tag,
                      basis=kap.projektions_ausgangspunkt(tag, PROBETAG))
        self.assertEqual(m["projektion"]["stichtag"], tag.isoformat())
        self.assertEqual(m["projektion"]["ausgangspunkt"], PROBETAG.isoformat())
        self.assertTrue(m["projektion"]["trajektorie"])
        self.assertIn("kadenz_horizont", m)
        self.assertTrue(m["kadenz_horizont"]["geprueft"])


class MessungSelbstheilungTest(unittest.TestCase):
    """Die Messung, aus der die Wache und das Ticket entstehen, rechnet den Weg.

    Das ist der Unterschied zwischen „Code korrigiert“ und „Selbstheilung“:
    Der tägliche Lauf – nicht ein Handbefehl – benutzt die Regel. Der
    Integrationstest fährt deshalb `main()` mit eingefrorener Uhr, statt
    nur `plan()` zu prüfen.
    """

    def test_messe_am_zukunftstag_nutzt_die_trajektorie(self):
        bundel = kap_probe_bundel(8)
        cfg = cfg_probe(budget=2, limit=10)
        tag = PROBETAG + dt.timedelta(days=9)
        # Gleiches Budget in beiden Richtungen: Der Unterschied darf allein
        # aus dem Ausgangspunkt kommen, nicht aus der Auto-Skalierung.
        weg = kap.messe(bundel, cfg, 1.0, tag, basis=PROBETAG, budget=2)
        eingefroren = kap.messe(bundel, cfg, 1.0, tag, basis=tag, budget=2)
        self.assertTrue(weg["puenktlich"], weg["verletzungen"])
        self.assertFalse(eingefroren["puenktlich"],
                         "Die Gegenprobe muss rot bleiben, sonst prüft der Test nichts")
        self.assertTrue(weg["projektion"]["trajektorie"])
        self.assertFalse(eingefroren["projektion"]["trajektorie"])

    def test_messe_ohne_basis_ist_von_sich_aus_sicher(self):
        # Der Aufrufer muss die Regel nicht kennen: Ohne `basis` rechnet die
        # Messung einen Zukunftstag ab heute (#1107). Nur der ausdrückliche
        # historische Vergleich (`basis=stichtag`) friert ein.
        bundel = kap_probe_bundel(8)
        cfg = cfg_probe(budget=2, limit=10)
        tag = PROBETAG + dt.timedelta(days=9)
        with mock.patch.object(ff, "heute", return_value=PROBETAG):
            m = kap.messe(bundel, cfg, 1.0, tag, budget=2)
        self.assertEqual(m["projektion"]["ausgangspunkt"], PROBETAG.isoformat())
        self.assertTrue(m["projektion"]["trajektorie"])
        self.assertTrue(m["puenktlich"], m["verletzungen"])

    def test_cli_rechnet_einen_zukunftstag_ab_heute(self):
        # integrationstest durch den echten Einstiegspunkt (#1107).
        tag = PROBETAG + dt.timedelta(days=20)
        puffer = io.StringIO()
        with mock.patch.object(ff, "heute", return_value=PROBETAG), \
                mock.patch.object(sys, "argv", [
                    "faktenfrische_kapazitaet.py", "--stichtag", tag.isoformat(),
                    "--laeufe", "1", "--json"]), \
                contextlib.redirect_stdout(puffer):
            rc = kap.main()
        self.assertEqual(rc, 0, puffer.getvalue()[:400])
        daten = json.loads(puffer.getvalue())
        self.assertEqual(daten["projektion"]["ausgangspunkt"], PROBETAG.isoformat(),
                         "Die CLI darf einen Zukunftstag nicht einfrieren (#1107)")
        self.assertTrue(daten["projektion"]["trajektorie"])
        self.assertEqual(daten["projektion"]["stichtag"], tag.isoformat())
        self.assertEqual(daten["basis"], PROBETAG.isoformat())
        self.assertTrue(daten["kadenz_horizont"]["geprueft"])

    def test_cli_an_heute_bleibt_ein_nachweis(self):
        puffer = io.StringIO()
        with mock.patch.object(ff, "heute", return_value=PROBETAG), \
                mock.patch.object(sys, "argv", [
                    "faktenfrische_kapazitaet.py", "--laeufe", "1", "--json"]), \
                contextlib.redirect_stdout(puffer):
            rc = kap.main()
        self.assertEqual(rc, 0, puffer.getvalue()[:400])
        daten = json.loads(puffer.getvalue())
        self.assertFalse(daten["projektion"]["trajektorie"])
        self.assertEqual(daten["projektion"]["ausgangspunkt"], PROBETAG.isoformat())


class WacheAusgabeTest(unittest.TestCase):
    """Das Ausgabeformat darf das Urteil einer angeforderten Wache nicht ändern."""

    @staticmethod
    def _lauf(args, messung):
        out, err = io.StringIO(), io.StringIO()
        with mock.patch.object(ff, "heute", return_value=PROBETAG), \
                mock.patch.object(ff, "lade_config", return_value=cfg_probe()), \
                mock.patch.object(kap, "laeufe_aus_workflow", return_value=(1.0, [])), \
                mock.patch.object(kap, "lauftage_aus_workflow", return_value={PROBETAG}), \
                mock.patch.object(kap, "bestand", return_value=ueberfaellig(1)), \
                mock.patch.object(kap, "messe", return_value=messung), \
                mock.patch.object(kap, "klartext", return_value="Messung"), \
                mock.patch.object(sys, "argv", ["faktenfrische_kapazitaet.py", *args]), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = kap.main()
        return rc, out.getvalue(), err.getvalue()

    def test_json_und_klartext_haben_dasselbe_wache_urteil(self):
        gut = {"empfehlung_erreicht": True, "puenktlich": True,
               "rueckstand_abgebaut": True, "budget": 5,
               "empfohlenes_budget": 5, "sockel": 5, "hartes_limit": 18,
               "spitze_geprueft": 2}
        faelle = (
            ({}, 0),
            ({"empfehlung_erreicht": False}, 1),
            ({"puenktlich": False}, 1),
            ({"rueckstand_abgebaut": False}, 1),
            ({"spitze_stichtag": "2026-11-15", "spitze_puenktlich": False,
              "spitze_offen": 3, "spitze_frisch": 8}, 1),
        )
        for aenderung, erwartet in faelle:
            with self.subTest(aenderung=aenderung):
                messung = dict(gut, **aenderung)
                json_rc, json_out, json_err = self._lauf(["--wache", "--json"], messung)
                text_rc, text_out, _ = self._lauf(["--wache"], messung)
                self.assertEqual(json.loads(json_out), messung)
                self.assertEqual(json_rc, erwartet, json_err)
                self.assertEqual(text_rc, erwartet, text_out)
                if erwartet:
                    self.assertIn("::error::", json_err)
                    self.assertIn("::error::", text_out)

    def test_unterdeckung_benennt_fristriss_und_altlast_getrennt(self):
        grund = {"empfehlung_erreicht": False, "puenktlich": False,
                 "rueckstand_abgebaut": True}
        meldung = kap.wache_befund(grund)
        self.assertIn("Budgetkorridor", meldung)
        self.assertIn("neue oder Folgefristen verletzt", meldung)
        self.assertNotIn("Alt-Rückstand nicht fristgerecht abgebaut", meldung)
        altlast = kap.wache_befund(dict(grund, puenktlich=True,
                                       rueckstand_abgebaut=False))
        self.assertIn("Alt-Rückstand nicht fristgerecht abgebaut", altlast)
        self.assertNotIn("neue oder Folgefristen verletzt", altlast)
        # Ein manuell gewähltes Budget außerhalb des Korridors kann beides
        # schaffen, ohne die rote Korridor-Empfehlung zu widerlegen.
        ausserhalb = kap.wache_befund(dict(grund, puenktlich=True))
        self.assertIn("kein Plan gleichzeitig", ausserhalb)
        self.assertIn("Alt-Rückstand und Fristen erfüllt", ausserhalb)

    def test_auch_die_klare_ausgabe_verwechselt_fristriss_nicht_mit_altlast(self):
        messung = {"empfehlung_erreicht": False, "puenktlich": False,
                   "rueckstand_abgebaut": True, "budget": 18,
                   "empfohlenes_budget": 18, "sockel": 5, "hartes_limit": 18}
        for args, erwartet in (([], 0), (["--wache"], 1)):
            with self.subTest(args=args):
                rc, out, _ = self._lauf(args, messung)
                self.assertEqual(rc, erwartet, out)
                self.assertIn("neue oder Folgefristen verletzt", out)
                self.assertNotIn("Rückstand nicht fristgerecht abbaubar", out)
                self.assertNotIn("Alt-Rückstand nicht fristgerecht abgebaut", out)

    def test_json_wache_erkennt_einen_echt_simulierten_engpass(self):
        out, err = io.StringIO(), io.StringIO()
        cfg = cfg_probe(budget=1, limit=10)
        with mock.patch.object(ff, "heute", return_value=PROBETAG), \
                mock.patch.object(ff, "lade_config", return_value=cfg), \
                mock.patch.object(kap, "bestand", return_value=kap_probe_bundel(12)), \
                mock.patch.object(sys, "argv", ["faktenfrische_kapazitaet.py", "--laeufe", "1",
                                               "--budget", "1", "--wache", "--json"]), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = kap.main()
        daten = json.loads(out.getvalue())
        self.assertTrue(daten["empfehlung_erreicht"])
        self.assertFalse(daten["puenktlich"])
        self.assertEqual(rc, 1, err.getvalue())
        self.assertIn("::error::", err.getvalue())

    def test_json_ohne_wache_bleibt_ein_lesbarer_bericht(self):
        messung = {"empfehlung_erreicht": False}
        rc, out, _ = self._lauf(["--json"], messung)
        self.assertEqual(rc, 0)
        self.assertEqual(json.loads(out), messung)

    def test_budget_nur_ausgeben_kann_keine_wache_ersetzen(self):
        rc, _, err = self._lauf(["--budget-empfehlung", "--wache"], {})
        self.assertEqual(rc, 2)
        self.assertIn("--budget-empfehlung", err)
        self.assertIn("--wache", err)


class AusfallToleranzTest(unittest.TestCase):
    """Die Ausfalltoleranz von 7 Tagen trägt der Vorlauf (#1107, 06.11.2026).

    Ausfalltoleranz 7 Tage. Die Messung startet am letzten Faktencheck im
    Bestand. Bereits vorher entstandene Fristlücken zählen nicht als Folge
    eines späteren Ausfalls.

    SEIT 26.12.2026 MESST DER TEST SEINE KALIBRIERUNG SELBST
    -------------------------------------------------------
    Bis dahin stand hier eine Momentaufnahme („Sockel 22, 180 Artikel, Bestand
    vom 24.12.2026“) – und die verrottete im Tagesrhythmus: Jeder neue Beitrag
    verdichtete die Fristen, jeder zweite Tag verlangte einen höheren Sockel,
    und `main` lief am 25.12. rot (Sockel 22 → 3 zusätzliche Lücken), obwohl
    niemand etwas falsch gemacht hatte. Die Zahl war nicht die Wahrheit,
    sondern das Datum, an dem jemand zuletzt nachgerechnet hatte – eine
    Verabredung mit dem Kalender, dieselbe Klasse wie der eingefrorene
    Vollrückstands-Stichtag (#1039) und die Selbsttests an der Wanduhr.

    Der Test misst deshalb den Bestand, der gerade da ist: Er prüft den
    KONFIGURIERTEN Sockel gegen den 7-Tage-Ausfall. Reicht er nicht, sucht die
    Fehlermeldung den kleinsten tragenden Sockel im Korridor (gemessen mit
    derselben Simulation) und nennt ihn beim Namen. Damit bleibt die Aussage
    hart („der Betriebssockel trägt den Ausfall“), ohne dass eine Zahl im Test
    veraltet: Der Befund zeigt auf die Reparaturstelle
    (`data/agent_reach/faktenfrische.yaml`), nicht auf einen Teststand.

    Gemessen am 26.12.2026 (183 Artikel, Stand 25.12.2026): Sockel 20 → 9,
    21 → 6, 22 → 3, 23 → 0 zusätzliche Lücken. Mit der arbeitsbaren Auswahl
    des Budgets (WF-AFEB, #1704) verschieben sich die Prüfreihenfolgen:
    Sockel 23 → 5, Sockel 25 → 0 Lücken. Deshalb Sockel 25.
    Die reale Providerverfügbarkeit ist damit
    nicht nachgewiesen.
    Fachintervalle bleiben unverändert. Gemessen wird mit der ECHTEN Automatik
    (`empfohlenes_budget` an jedem Lauftag), nicht mit einem festen Budget.

    Verletzung = zwischen zwei Prüfterminen liegt mehr als das Intervall und
    die Frist liegt im Beobachtungsfenster. Starttage 1 und 2 bleiben bewusst
    außerhalb dieses Versprechens: Diese Extremfälle sind nicht durch den
    gemessenen 7-Tage-Ausfallkorridor gedeckt und stehen in der SSOT.
    """

    AUSFALL = 7

    @staticmethod
    def _stand_tag(artikel: list[dict]) -> dt.date:
        """Der Stand des Bestands: der letzte Prüftag, nie die Wanduhr.

        Die Uhr-Probe (`--offset 97`) stellt die Uhr vor. Ein Test, der `heute`
        aus der Uhr liest, fällt dann auf einen überfälligen Bestand herein.
        Der letzte Prüftag ist der Stand, auf dem der Bot tatsächlich aufsetzt.
        """
        return max(a["faktencheck"] for a in artikel if a.get("faktencheck"))

    def _verletzungen(self, cfg: dict, start: int, extra: int = 60,
                      *, ausfall: bool = True) -> int:
        artikel = ff.alle_artikel("alle")
        heute = self._stand_tag(artikel)
        state = [dict(a) for a in artikel]
        intervall = {a["slug"]: int(ff.faelligkeit(a, cfg, heute)["intervall"])
                     for a in state}
        checks = {a["slug"]: [a["faktencheck"]] for a in state}
        ende = start + self.AUSFALL + extra
        for off in range(ende + 1):
            tag = heute + dt.timedelta(days=off)
            if ausfall and start <= off < start + self.AUSFALL:
                continue   # Ausfall: kein Lauf
            budget = kap.empfohlenes_budget(state, cfg, 1.0, tag)["budget"]
            lauf = kap.simuliere(kap.eintraege_bauen(state, cfg, tag), budget,
                                 tag, 0, {tag})
            for a in state:
                if a["slug"] in lauf["letzte_pruefung"]:
                    a["faktencheck"] = tag
                    checks[a["slug"]].append(tag)
        fenster_ende = heute + dt.timedelta(days=ende)
        verletzt = 0
        for slug, reihe in checks.items():
            i = intervall[slug]
            reihe = [x for x in reihe if x is not None]
            for a, b in zip(reihe, reihe[1:]):
                # Nur Fristüberschreitungen zählen, die während der
                # simulierten Ausfallperiode oder danach eintreten. Eine
                # verspätete Prüfung, die bereits am Ausgangsstand vorliegt,
                # kann der spätere Ausfall weder verursachen noch verhindern.
                if (b > heute and (b - a).days > i
                        and a + dt.timedelta(days=i) < fenster_ende):
                    verletzt += 1
        return verletzt

    def _luecken(self, cfg: dict, start: int) -> tuple[int, int]:
        """(Lücken ohne Ausfall, Lücken mit 7-Tage-Ausfall) ab Starttag."""
        return (self._verletzungen(cfg, start, ausfall=False),
                self._verletzungen(cfg, start))

    def _kleinster_tragender_sockel(self, cfg: dict, *, starts: tuple[int, ...],
                                    bei: int) -> int | None:
        """Kleinster Sockel im Korridor, der den Ausfall nachweislich trägt.

        Gemessen, nicht behauptet: Jeder Kandidat fährt dieselbe Simulation wie
        der Test. Der Aufruf passiert NUR auf dem roten Pfad (rund 20 s je
        Kandidat) – ein grüner Lauf bezahlt die Suche nicht. So nennt der
        Befund die Reparatur als Zahl, statt sie raten zu lassen (C33).
        """
        limit = int(cfg["budget"]["hartes_limit_pro_lauf"])
        for sockel in range(max(1, bei), limit + 1):
            probe = dict(cfg)
            probe["budget"] = dict(cfg["budget"], max_artikel_pro_lauf=sockel)
            if all(mit <= ohne for ohne, mit in
                   (self._luecken(probe, s) for s in starts)):
                return sockel
        return None

    def test_sieben_tage_ausfall_erzeugt_keine_zusaetzlichen_luecken(self):
        cfg = ff.lade_config()
        sockel = int(cfg["budget"]["max_artikel_pro_lauf"])
        limit = int(cfg["budget"]["hartes_limit_pro_lauf"])
        self.assertEqual(int(cfg["planung"]["vorlauf_tage"]), 14,
                         "Der Vorlauf trägt die 7-Tage-Toleranz")
        # Korridor und Reserve sind Mechanik, keine Zustandszahl: Ein Sockel
        # am harten Limit ist Dauer-Spitzenbetrieb ohne Luft für den Rückstand
        # (C45). Diese Zusage hängt nicht am Bestand und darf bleiben.
        self.assertLess(sockel, limit,
                        f"Sockel {sockel} muss unter dem harten Limit {limit} "
                        f"liegen – sonst hat die Automatik keinen Raum, einen "
                        f"Rückstand abzubauen (C45).")
        self.assertGreaterEqual(limit - sockel, 2,
                                f"Reserve verbraucht: Sockel {sockel}, hartes "
                                f"Limit {limit} – C45 verlangt zwei Plätze "
                                f"Luft über dem Sockel.")
        for start in (3, 10, 20):
            ohne_ausfall, mit_ausfall = self._luecken(cfg, start)
            if mit_ausfall <= ohne_ausfall:
                continue
            heilung = self._kleinster_tragender_sockel(cfg, starts=(start,),
                                                       bei=sockel)
            empfehlung = (
                f"Gemessen: Sockel {heilung} trägt den Ausfall ab Tag {start}."
                if heilung is not None else
                f"Gemessen: KEIN Sockel im Korridor bis {limit} trägt den "
                f"Ausfall ab Tag {start} – die Kadenz ist strukturell "
                f"unterdeckt."
            )
            self.fail(
                f"7-Tage-Ausfall ab Tag {start} erzeugt "
                f"{mit_ausfall - ohne_ausfall} zusätzliche Fristlücken "
                f"(Bestand ohne Ausfall: {ohne_ausfall}, mit Ausfall: "
                f"{mit_ausfall}) bei Sockel {sockel}. {empfehlung} "
                f"Reparatur: `budget.max_artikel_pro_lauf` in "
                f"data/agent_reach/faktenfrische.yaml auf {heilung or limit} "
                f"heben (Korridor bis {limit}) oder Intervall/Takt dort "
                f"begründet ändern – und die Messung dort als NACHMESSUNG "
                f"eintragen. Der Sockel ist eine Untergrenze: Die Automatik "
                f"hebt das Budget weiterhin selbst.")

    def test_gegenprobe_mit_altem_sockel_4_reisst_die_frist(self):
        # Gegenprobe: der alte Sockel 4 reißt im selben 7-Tage-Ausfall
        # ab Tag 10 Fristen. Damit belegt der Test die Wirksamkeit
        # der kleinsten Betriebsanpassung und prüft nicht nur einen Happy Path.
        #
        # Seit 17.11.2026 hebt `empfohlenes_budget` das Budget bei einem
        # drohenden Termin selbst an (Sockel ist die Untergrenze, das harte
        # Limit die Obergrenze). Eine Gegenprobe, die nur den Sockel senkt,
        # wäre deshalb wirkungslos: Die Automatik fährt einfach über den
        # Sockel. Die Gegenprobe muss den KORRIDOR schließen, sonst prüft sie
        # nichts.
        cfg = ff.lade_config()
        cfg["budget"]["max_artikel_pro_lauf"] = 4
        cfg["budget"]["hartes_limit_pro_lauf"] = 4
        self.assertGreater(self._verletzungen(cfg, 10), 0)


class HeuteFaelligTest(unittest.TestCase):
    """„Heute fällig“ ist keine Altlast – sonst schweigt die Automatik.

    DER BEFUND (17.11.2026, PR-Serie #1237–#1243)
    =============================================
    Eine Seite, deren Frist HEUTE abläuft, ist noch pünktlich: Sie kann heute
    arbeiten. `simuliere` stufte ihre Verspätung trotzdem als Altlast ein
    (`vorher_faellig=True`), weil `bereits_faellig` auch „heute fällig“ heißt.
    `puenktlich` zählt aber nur NEUE Verspätungen – also hob
    `empfohlenes_budget` das Budget nie an, und die Seite war am nächsten Tag
    einen Tag zu spät. Belegt am Bestand: drei Seiten mit Frist 27.11.2026
    (Intervall 45) rutschten am 28.11. nach, bei Sockel 5 und Plan-Urteil
    „pünktlich“. Die Ausfalltoleranz (7 Tage) war damit gerissen, ohne dass
    eine Wache anschlug.
    """

    HEUTE = dt.date(2026, 11, 27)

    def _eintrag(self, frist: dt.date) -> dict:
        return {"slug": "seite", "titel": "Seite", "bereich": "artikel",
                "klasse": "standard", "prio": 2, "intervall": 45,
                "frist": frist, "ziel": frist - dt.timedelta(days=14),
                "_vorlauf": 14, "bereits_faellig": True,
                "restlaufzeit": (frist - self.HEUTE).days}

    def _lauf(self, frist: dt.date) -> dict:
        # Stichtag ist der Fristtag selbst; an diesem Tag läuft der Bot nicht
        # (Ausfall/Überlast). Die Verspätung wird am Folgetag sichtbar – und
        # genau dort entscheidet sich, ob sie „neu“ oder „Altlast“ ist.
        return kap.simuliere([self._eintrag(frist)], 1, self.HEUTE, 1, set())

    def test_heute_faellige_seite_zaehlt_als_neue_verspaetung(self):
        lauf = self._lauf(self.HEUTE)
        self.assertTrue(lauf["verletzungen"], "Verspätung nicht gemeldet")
        self.assertEqual([v["vorher_faellig"] for v in lauf["verletzungen"]],
                         [False],
                         "Eine heute fällige Seite gilt fälschlich als Altlast – "
                         "dann hebt `empfohlenes_budget` das Budget nie an")

    def test_ueberfaellige_seite_zaehlt_weiter_als_altlast(self):
        lauf = self._lauf(self.HEUTE - dt.timedelta(days=3))
        self.assertTrue(lauf["verletzungen"], "Verspätung nicht gemeldet")
        self.assertEqual([v["vorher_faellig"] for v in lauf["verletzungen"]],
                         [True],
                         "Echter Rückstand muss Altlast bleiben (Abbau-Nachweis)")


if __name__ == "__main__":
    unittest.main()
