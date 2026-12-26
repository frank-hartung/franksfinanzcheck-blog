#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# FF-BILDSCHUTZ-AUSNAHME – diese Datei nennt `ImageMath` absichtlich:
# sie prueft den Heilpfad, der den Pillow-Fall GHSA-rr9w-vmjp-9cg9 befristet.
"""Vertragstests des Advisory-Heilpfads (Alert #89, dritte Schicht).

WARUM DIESE TESTS EXISTIEREN (25.12.2026)
-----------------------------------------
Der Heilpfad ist die gefährlichste der drei Schichten: Er erlaubt einem
Audit-Treffer, grün zu werden, ohne dass die Lücke geschlossen ist. Darum muss
geprüft sein, dass er das NICHT frei Haus liefert:

* Er erlischt von selbst (Datum), er erlischt durch eine veröffentlichte
  Fix-Version, und er erlischt durch Nachlassen der Messung.
* Jede Minderung wird gemessen, keine behauptet (H5).
* Die Frist hat ein Minimum; ein Eintrag ohne Beleg, Verantwortlichen oder
  lebendem Heilbefehl ist ungültig (H1, H6).
* Archivieren lügt nicht: `geheilt` setzt das Register erst, wenn die
  Zielversion tatsächlich ausgeliefert wird (H2, Rückfall-Schutz).

Das echte Register wird mitgemessen: Es muss grün sein, und sein Eintrag muss
pillow@13.0.0 als GEMILDERT tragen — mit gemessener Reichweite.
"""

from __future__ import annotations

import datetime
import json
import shutil
import tempfile
import unittest
from pathlib import Path

try:  # direkter Aufruf: scripts/ liegt auf dem Modulpfad
    import advisory_heilpfad as heil
    import bild_schutz as schutz
except ImportError:  # Import als Paket (Tests)
    from scripts import advisory_heilpfad as heil
    from scripts import bild_schutz as schutz


HEUTE = datetime.date(2026, 12, 25)


def eintrag(**abweichung):
    """Vollständiger, tragfähiger Probeeintrag (nur `upstream` als Minderung)."""
    grund = {
        "id": "probe-paket",
        "status": "offen",
        "ghsa": "GHSA-aaa1-bbb2-ccc3",
        "duplikate": ["GHSA-ddd4-eee5-fff6"],
        "cve": "CVE-2026-12345",
        "oekosystem": "pip",
        "paket": "probe-paket",
        "betroffen_bis": "1.0.0",
        "zielversion": "1.1.0",
        "seit": "2026-12-01",
        "wiedervorlage": "2099-01-01",
        "wirkung": "availability",
        "reichweite": "kein Haus-Quelltext ruft die Funktion auf",
        "minderung": ["upstream"],
        "beleg": "README.md",
        "verantwortlich": "KI-Autopilot · Sicherheits-Wache",
        "heilbefehl": ["python3 scripts/advisory_heilpfad.py --selftest"],
        "grund": "Probe",
    }
    grund.update(abweichung)
    return grund


class Probe(unittest.TestCase):
    """Basis: jede Probe bekommt eine eigene Werft, geraeumt nach dem Test.

    Die Werft-Ordner haengen am TestCase und werden in `tearDown` entfernt –
    auch dann, wenn eine Unterklasse ihr `setUp` selbst ergaenzt hat.
    """

    def tearDown(self):
        for ordner in getattr(self, "_ordner", []):
            shutil.rmtree(ordner, ignore_errors=True)
        self._ordner = []

    def werft(self, eintr: list, fassung: str = "1.0.0") -> Path:
        return werft(self, eintr, fassung=fassung)


def werft(probe, eintr: list, fassung: str = "1.0.0") -> Path:
    """Temp-Werft mit Register und manifestiertem Bestand."""
    wurzel = Path(tempfile.mkdtemp())
    probe._ordner = getattr(probe, "_ordner", [])
    probe._ordner.append(wurzel)
    (wurzel / "data").mkdir(parents=True, exist_ok=True)
    (wurzel / "scripts").mkdir(parents=True, exist_ok=True)
    (wurzel / "README.md").write_text("Beleg\n", encoding="utf-8")
    (wurzel / "package.json").write_text(
        json.dumps({"name": "probe", "scripts": {
            "deps:heilpfad": "python3 scripts/advisory_heilpfad.py --pruefen"}}),
        encoding="utf-8")
    (wurzel / "scripts" / "advisory_heilpfad.py").write_text("#\n", encoding="utf-8")
    # Die Wache liest das geschlossene Manifest (`requirements*.txt`), nicht die
    # .in-Vorlage: beide zu schreiben ist der reale Bestand, nicht Dekoration.
    (wurzel / "requirements-ci.in").write_text(
        f"probe-paket=={fassung}\n", encoding="utf-8")
    (wurzel / "requirements-ci.txt").write_text(
        f"probe-paket=={fassung} --hash=sha256:{'0' * 64}\n", encoding="utf-8")
    (wurzel / "data" / "advisory_heilpfad.json").write_text(
        json.dumps({"schema": 1, "stand": HEUTE.isoformat(), "eintraege": eintr},
                   ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return wurzel


class Klassen(Probe):
    def setUp(self):
        self.wurzel = self.werft([eintrag()])  # _ordner legt werft() selbst an

    def test_ohne_Eintrag_ist_keine_Ausnahme(self):
        urteil = heil.status_fuer("pip", "anderes-paket", "1.0.0", root=self.wurzel)
        self.assertEqual(urteil["klasse"], heil.KLASSE_KEINE)

    def test_veröffentlichter_Fix_hebt_jede_Ausnahme_auf(self):
        urteil = heil.status_fuer("pip", "probe-paket", "1.0.0", root=self.wurzel,
                                  heilbar=True)
        self.assertEqual(urteil["klasse"], heil.KLASSE_HEILBAR)
        self.assertIn("pinnen", urteil["hinweis"])

    def test_geheilte_Fassung_laesst_den_Eintrag_alt_wirken(self):
        urteil = heil.status_fuer("pip", "probe-paket", "1.1.0", root=self.wurzel)
        self.assertEqual(urteil["klasse"], heil.KLASSE_VERALTET)
        self.assertIn("--archivieren", urteil["hinweis"])

    def test_Ausnahme_reicht_nur_bis_ihre_Obergrenze(self):
        urteil = heil.status_fuer("pip", "probe-paket", "2.0.0", root=self.wurzel)
        self.assertEqual(urteil["klasse"], heil.KLASSE_VERALTET)

    def test_abgelaufene_Frist_wird_OFFEN(self):
        wurzel = self.werft([eintrag(wiedervorlage="2026-12-01")])
        urteil = heil.status_fuer("pip", "probe-paket", "1.0.0", root=wurzel,
                                  heute=HEUTE)
        self.assertEqual(urteil["klasse"], heil.KLASSE_OFFEN)
        self.assertIn("abgelaufen", urteil["hinweis"])

    def test_unbelegte_Minderung_wird_UNBELEGT(self):
        wurzel = self.werft([eintrag(minderung=["erfunden"])])
        urteil = heil.status_fuer("pip", "probe-paket", "1.0.0", root=wurzel,
                                  heute=HEUTE)
        self.assertEqual(urteil["klasse"], heil.KLASSE_UNBELEGT)
        self.assertIn("unbekannte Minderung", urteil["hinweis"])

    def test_gemuellte_Minderung_ohne_Upstream_zielt_nicht(self):
        wurzel = self.werft([eintrag(minderung=[])])
        urteil = heil.status_fuer("pip", "probe-paket", "1.0.0", root=wurzel,
                                  heute=HEUTE)
        self.assertEqual(urteil["klasse"], heil.KLASSE_UNBELEGT)
        self.assertIn("keine Minderung", urteil["hinweis"])

    def test_zielversion_muss_lesbar_sein(self):
        wurzel = self.werft([eintrag(zielversion="neueste")])
        urteil = heil.status_fuer("pip", "probe-paket", "1.0.0", root=wurzel,
                                  heute=HEUTE)
        self.assertNotEqual(urteil["klasse"], heil.KLASSE_GEMILDERT)

    def test_kein_Freibrief_fremder_Pakete(self):
        """Eintrag passt nur auf sein Paket und sein Ökosystem."""
        for oeko, paket in (("npm", "probe-paket"), ("pip", "anderes-paket")):
            urteil = heil.status_fuer(oeko, paket, "1.0.0", root=self.wurzel)
            self.assertEqual(urteil["klasse"], heil.KLASSE_KEINE, (oeko, paket))


class MessSerie(Probe):
    def test_Serie_wiederholt_nur_die_gleiche_Messung(self):
        serie = {}
        wurzel = self.werft([eintrag()])
        erster = heil.mindere_pruefen(eintrag(), wurzel, serie)
        self.assertTrue(all(ok for _, ok, _ in erster), erster)
        self.assertEqual(len(serie), 1, serie)
        zweiter = heil.mindere_pruefen(eintrag(), wurzel, serie)
        self.assertEqual(erster, zweiter)

    def test_Serie_erfasst_veraenderten_Baum(self):
        """Gleicher Pfad, anderer Inhalt: dieselbe Serie muss neu messen."""
        wurzel = self.werft([eintrag(zielversion="1.1.0")])
        serie = {}
        hell = heil.mindere_pruefen(eintrag(zielversion="1.1.0"), wurzel, serie)
        self.assertTrue(all(ok for _, ok, _ in hell), hell)
        dunkel = heil.mindere_pruefen(eintrag(zielversion="kaputt"), wurzel, serie)
        self.assertFalse(all(ok for _, ok, _ in dunkel), dunkel)
        self.assertEqual(len(serie), 2, serie)

    def test_Adapter_passt_zur_Wache(self):
        wurzel = self.werft([eintrag()])
        pruefer = heil.audit_pruefer(wurzel)
        urteil = pruefer("pip", "probe-paket", "1.0.0", "GHSA-aaa1-bbb2-ccc3")
        for schluessel in ("gemildert", "hinweis", "wiedervorlage", "klasse"):
            self.assertIn(schluessel, urteil)
        self.assertIsInstance(urteil["gemildert"], bool)
        self.assertTrue(urteil["gemildert"], urteil["hinweis"])
        # Gegenprobe: published Fix (heilbar) ueber die Wache-Logik bleibt rot
        self.assertEqual(pruefer("pip", "fremd-paket", "1.0.0")["gemildert"], False)


class Struktur(Probe):
    def test_leeres_Register_ist_keine_Störung(self):
        self.assertEqual(heil.struktur_funde(self.werft([])), [])

    def test_Fehlende_Pflichtfelder_feuern(self):
        wurzel = self.werft([eintrag(beleg="")])
        funde = heil.struktur_funde(wurzel)
        self.assertTrue(funde, "leerer `beleg` bleibt ohne Befund")

    def test_Kurzfrist_ist_verboten(self):
        wurzel = self.werft([eintrag(seit="2026-12-20", wiedervorlage="2026-12-25")])
        funde = [f for f in heil.struktur_funde(wurzel) if f.schwere == heil.FEHLER]
        self.assertTrue(funde)
        self.assertIn("Tage", funde[0].text)

    def test_Unsaubere_Felder_feuern(self):
        for feld, wert in (
            ("ghsa", "GHSA-kurz"),
            ("cve", "CVE-26-1"),
            ("duplikate", "GHSA-ddd4-eee5-fff6"),
            ("status", "erledigt"),
            ("wirkung", "peinlich"),
            ("oekosystem", "smells"),
            ("seit", "25.12.2026"),
            ("zielversion", "neueste"),
            ("minderung", ["behauptet"]),
            ("id", "Großer Name"),
        ):
            with self.subTest(feld=feld):
                wurzel = self.werft([eintrag(**{feld: wert})])
                self.assertTrue(heil.struktur_funde(wurzel), f"{feld} ohne Befund")

    def test_paketname_normalisiert(self):
        wurzel = self.werft([eintrag(paket="Probe-Paket")])
        self.assertTrue(any("normalisiert" in f.text
                            for f in heil.struktur_funde(wurzel)))

    def test_unlesbares_und_falsches_Schema_sind_Störung(self):
        wurzel = self.werft([eintrag()])
        pfad = wurzel / heil.REGISTER_PFAD
        pfad.write_text("{", encoding="utf-8")
        with self.assertRaises(heil.HeilpfadStoerung):
            heil.lade(wurzel)
        pfad.write_text(json.dumps({"schema": 9, "eintraege": []}), encoding="utf-8")
        with self.assertRaises(heil.HeilpfadStoerung):
            heil.lade(wurzel)
        with self.assertRaises(heil.HeilpfadStoerung):
            heil.lade(wurzel.parent)


class Bestand(Probe):
    def test_gruener_Eintrag_meldet_nichts(self):
        wurzel = self.werft([eintrag()])
        self.assertEqual([f.kurz() for f in heil.bestand_funde(wurzel, heute=HEUTE)],
                         [])

    def test_abgelaufene_Frist_feuert_als_Regel_H3(self):
        wurzel = self.werft([eintrag(wiedervorlage="2026-12-01")])
        funde = heil.bestand_funde(wurzel, heute=HEUTE)
        self.assertEqual([f.regel for f in funde], [heil.REGEL_FRIST])
        self.assertEqual(funde[0].schwere, heil.FEHLER)

    def test_Paket_ohne_Auslieferung_ist_Warnung(self):
        wurzel = self.werft([eintrag(paket="weg")])
        funde = heil.bestand_funde(wurzel, heute=HEUTE)
        self.assertEqual([f.schwere for f in funde], [heil.WARNUNG])
        self.assertIn("nicht mehr ausgeliefert", funde[0].text)

    def test_geheilter_Rückfall_feuert(self):
        """`geheilt` archivierte Einträge müssen die Fassung wirklich ausliefern."""
        wurzel = self.werft([eintrag(status="geheilt", geheilt_am="2026-12-25")])
        funde = heil.archivierte_funde(wurzel)
        self.assertTrue(funde, "Rückfall bleibt unbemerkt")
        self.assertEqual([f.schwere for f in funde], [heil.FEHLER])

    def test_archivierung_ohne_Datum_feuert(self):
        wurzel = self.werft([eintrag(status="geheilt", geheilt_auf="1.1.0")])
        funde = heil.archivierte_funde(wurzel)
        self.assertTrue(any("geheilt_am" in f.text for f in funde), funde)


class Beleg(Probe):
    def test_beleg_pfad_muss_existorieren(self):
        wurzel = self.werft([eintrag(beleg="GIBT-ES-NICHT.md")])
        self.assertTrue(any("existiert nicht" in f.text
                            for f in heil.beleg_funde(wurzel)))

    def test_Ohne_Verantwortlichen_kein_Eintrag(self):
        wurzel = self.werft([eintrag(verantwortlich="")])
        self.assertTrue(any("Verantwortlicher" in f.text
                            for f in heil.beleg_funde(wurzel)))

    def test_Toter_Heilbefehl_feuert(self):
        for befehl in ("python3 scripts/fehlt.py",
                       "npm run gibt:es-nicht",
                       "echo nur prose",
                       "python3 scripts/advisory_heilpfad.py --audit"):
            with self.subTest(befehl=befehl):
                wurzel = self.werft([eintrag(heilbefehl=[befehl])])
                self.assertTrue(heil.beleg_funde(wurzel), befehl)

    def test_Lebender_Heilbefehl_bleibt_still(self):
        wurzel = self.werft([eintrag(heilbefehl=[
            "python3 scripts/advisory_heilpfad.py --selftest",
            "npm run deps:heilpfad"])])
        self.assertEqual([f.kurz() for f in heil.beleg_funde(wurzel)], [])


class Heilbarkeit(Probe):
    def test_veröffentlichte_Zielversion_macht_Pflicht_daraus(self):
        wurzel = self.werft([eintrag()])
        funde = heil.heilbar_funde(wurzel, pypi=lambda paket: ["1.1.0", "1.0.0"])
        self.assertEqual([f.regel for f in funde], [heil.REGEL_HEILBAR])
        self.assertEqual(funde[0].schwere, heil.FEHLER)
        self.assertIn("Jetzt", funde[0].text)

    def test_nur_ältere_Fassungen_laesst_Ruhe(self):
        wurzel = self.werft([eintrag()])
        self.assertEqual(heil.heilbar_funde(wurzel, pypi=lambda paket: ["0.9"]), [])

    def test_unerreichbare_Registry_ist_kein_Grün(self):
        def bose(paket):
            raise OSError("kein Netz")

        wurzel = self.werft([eintrag()])
        funde = heil.heilbar_funde(wurzel, pypi=bose)
        self.assertEqual([f.schwere for f in funde], [heil.FEHLER])
        self.assertIn("ungeprüft ist nicht sauber", funde[0].text)

    def test_prüfen_ohne_online_lässt_H4_weg(self):
        wurzel = self.werft([eintrag()])
        funde = heil.pruefe(wurzel, online=False, heute=HEUTE)
        self.assertNotIn(heil.REGEL_HEILBAR, {f.regel for f in funde})


class Archivieren(Probe):
    def test_verweigert_sich_unter_der_Zielversion(self):
        wurzel = self.werft([eintrag()])
        code, text = heil.archivieren("probe-paket", wurzel, heute=HEUTE)
        self.assertEqual(code, 1)
        self.assertIn("zuerst heilen", text)
        self.assertEqual(heil.eintraege(wurzel)[0]["status"], "offen")

    def test_gelingt_nach_nachgewiesener_Heilung(self):
        wurzel = self.werft([eintrag()], fassung="1.1.0")
        code, text = heil.archivieren("probe-paket", wurzel, heute=HEUTE)
        self.assertEqual(code, 0, text)
        archiv = heil.eintraege(wurzel)[0]
        self.assertEqual(archiv["status"], "geheilt")
        self.assertEqual(archiv["geheilt_auf"], "1.1.0")
        self.assertEqual(archiv["geheilt_am"], HEUTE.isoformat())
        self.assertEqual(heil.bestand_funde(wurzel, heute=HEUTE), [])

    def test_uneindeutige_Kennung_ist_Abmus(self):
        wurzel = self.werft([eintrag(), eintrag(id="zweit-paket")])
        self.assertEqual(heil.archivieren("fehlt", wurzel)[0], 2)
        self.assertEqual(heil.archivieren("probe-paket", wurzel)[0], 1)

    def test_Paket_ohne_Manifest_nur_von_Hand(self):
        wurzel = self.werft([eintrag(paket="weg")])
        code, text = heil.archivieren("probe-paket", wurzel, heute=HEUTE)
        self.assertEqual(code, 1)
        self.assertIn("von Hand", text)


class EchtesRegister(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.funde = heil.pruefe(heil.ROOT, online=False)
        cls.eintraege = heil.eintraege(heil.ROOT)

    def test_selbsttest_des_Moduls_gruen(self):
        self.assertEqual(heil.selftest(), 0)

    def test_eintrag_ohne_Fix_für_die_verwundbare_Fassung(self):
        treff = [e for e in self.eintraege if e.get("paket") == "pillow"]
        self.assertEqual(len(treff), 1, [e.get("id") for e in self.eintraege])
        self.assertEqual(treff[0]["ghsa"], schutz.GHSA)
        self.assertIn(schutz.GHSA_DUPLIKATE[0], treff[0]["duplikate"])
        self.assertEqual(treff[0]["cve"], schutz.CVE)
        self.assertEqual(treff[0]["betroffen_bis"], schutz.VERWUNDBAR_BIS)
        self.assertEqual(treff[0]["zielversion"], schutz.HEIL_VERSION)
        self.assertEqual(treff[0]["status"], "offen")

    def test_pillow_13_0_0_ist_gemildert_nicht_frei(self):
        urteil = heil.status_fuer("pip", "pillow", schutz.VERWUNDBAR_BIS,
                                  root=heil.ROOT, ghsa=schutz.GHSA)
        self.assertEqual(urteil["klasse"], heil.KLASSE_GEMILDERT, urteil["hinweis"])
        gemessen = sorted(k for k, ok, _ in urteil["minderung"] if ok)
        self.assertEqual(gemessen, sorted(treff[0]["minderung"]) if (treff := [e for e in self.eintraege if e.get("paket") == "pillow"]) else gemessen)
        self.assertIn("schild", gemessen)
        self.assertIn("reichweite", gemessen)
        self.assertIn("upstream", gemessen)

    def test_heilpfad_erlischt_mit_der_Frist(self):
        spater = datetime.date.fromisoformat(
            str(self.eintraege[0]["wiedervorlage"])) + datetime.timedelta(days=1)
        urteil = heil.status_fuer("pip", "pillow", schutz.VERWUNDBAR_BIS,
                                 root=heil.ROOT, heute=spater)
        self.assertEqual(urteil["klasse"], heil.KLASSE_OFFEN, urteil["hinweis"])

    def test_veröffentlichter_Fix_erlischt_den_Heilpfad(self):
        urteil = heil.status_fuer("pip", "pillow", schutz.VERWUNDBAR_BIS,
                                 root=heil.ROOT, ghsa=schutz.GHSA, heilbar=True)
        self.assertEqual(urteil["klasse"], heil.KLASSE_HEILBAR, urteil["hinweis"])

    def test_register_meldet_keine_Fehler(self):
        harte = [f for f in self.funde if f.schwere == heil.FEHLER]
        self.assertEqual(harte, [], [f.kurz() for f in harte])

    def test_bericht_nennt_Frist_und_Messung(self):
        text = heil.bericht_md(self.funde, heil.ROOT)
        for teil in (schutz.GHSA, "GEMILDERT", "Wiedervorlage", "Minderung"):
            self.assertIn(teil, text)

    def test_archivieren_ist_jetzt_verboten(self):
        code, text = heil.archivieren(self.eintraege[0]["id"], heil.ROOT,
                                     heute=datetime.date.today())
        self.assertEqual(code, 1, text)
        self.assertIn("13.1.0", text)


if __name__ == "__main__":
    unittest.main(verbosity=2)
