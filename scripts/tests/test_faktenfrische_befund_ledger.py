#!/usr/bin/env python3
"""Regressionen für #912: Kalender, Prüfumfang und dauerhafte Fachbefunde."""
import datetime as dt
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import yaml

from scripts import faktenfrische as ff
from scripts import faktenfrische_befund_ledger as ledger
from scripts import faktenfrische_kapazitaet as kap
from scripts import publish_gate as pg
from scripts import release_scorecard as rs

TAG = dt.date(2026, 10, 30)


def artikel(slug, alter, titel="Heizung Winter"):
    return {"slug": slug, "titel": titel, "beschreibung": "", "keywords": [],
            "pillar": "", "bereich": "artikel", "faktencheck": TAG - dt.timedelta(days=alter)}


class KalenderTests(unittest.TestCase):
    def test_wochenende_hat_keine_geliehenen_plaetze(self):
        # Freitag geprüft, Montag wieder fällig. Di+Do kann diese Frist nicht halten.
        cfg = {"intervalle": {"saison_tage": 3},
               "planung": {"vorlauf_tage": 0, "nachhol_frist_tage": 7, "horizont_tage": 7}}
        a = artikel("freitag", 0)
        tage = kap.lauf_tage(["0 4 * * 2,4"], TAG, 7)
        p = kap.plan([a], cfg, 10, 2 / 7, TAG, lauftage=tage)
        self.assertFalse(p["puenktlich"])
        self.assertGreater(p["verletzungen_neu"], 0)

    def test_tagesbudget_wird_nicht_angеспart(self):
        entries = kap.eintraege_bauen([artikel("a", 40), artikel("b", 40)],
                                      ff.lade_config(), TAG)
        result = kap.simuliere(entries, 1, TAG, 0, {TAG})
        self.assertEqual(len(result["erledigt"]), 1)

    def test_auswahl_und_simulation_benutzen_denselben_schluessel(self):
        a = [artikel("alt-standard", 200, "Aufräumen"),
             artikel("neu-saison", 31), artikel("noch-saison", 35)]
        cfg = ff.lade_config()
        for item in a:
            item["_faellig"] = ff.faelligkeit(item, cfg, TAG)
        real = sorted(a, key=lambda x: ff.edf_schluessel(x, x["_faellig"]))
        entries = kap.eintraege_bauen(a, cfg, TAG)
        for e in entries:
            e["_faellig"] = {"prio": e["prio"], "frist": e["frist"]}
        geplant = sorted(entries, key=lambda x: ff.edf_schluessel(x, x["_faellig"]))
        self.assertEqual([x["slug"] for x in real], [x["slug"] for x in geplant])

    def test_folgetermin_zaehlt_ab_echtem_prueftag(self):
        cfg = {"intervalle": {"saison_tage": 3},
               "planung": {"vorlauf_tage": 0, "horizont_tage": 5}}
        e = kap.eintraege_bauen([artikel("a", 10)], cfg, TAG)
        p = kap.plan([artikel("a", 10)], cfg, 1, 1.0, TAG, horizont_tage=5)
        self.assertEqual(p["abbau_tage"], 0)
        self.assertEqual(p["verletzungen_folge"], 0)
        self.assertEqual(e[0]["frist"], TAG - dt.timedelta(days=7))

    def test_kalenderfehler_ist_nicht_gruen(self):
        self.assertIsNone(kap.lauf_tage(["0 4 1 * *"], TAG, 7))
        self.assertIsNone(kap.lauf_tage(["ungültig"], TAG, 7))
        with self.assertRaises(ValueError):
            kap.plan([], ff.lade_config(), 3, 2 / 7, TAG)

    def test_doppelter_slug_ist_werkzeugfehler(self):
        e = kap.eintraege_bauen([artikel("a", 1)], ff.lade_config(), TAG)
        with self.assertRaises(ValueError):
            kap.simuliere(e + e, 1, TAG, 1, {TAG})


class PruefumfangTests(unittest.TestCase):
    def test_pruefung_erhaelt_den_gesamten_text_und_bindet_die_antwort(self):
        body = "Anfang. " + "Mitte. " * 2000 + "LETZTER ABSATZ mit Preisangabe."
        art = {"titel": "Test", "beschreibung": "", "body": body}
        digest = ledger.pruef_hash(art)
        dossier = {"treffer": [{"url": "https://www.destatis.de/x", "titel": "Quelle"}]}
        answer = json.dumps({"artikel_sha256": digest, "befunde": [], "quellen": []})
        with patch.object(ff, "verfuegbare_anbieter", return_value=["groq"]), \
             patch.object(ff.llm_client, "model_for", return_value="modell"), \
             patch.object(ff.llm_client, "chat", return_value=answer) as chat:
            self.assertTrue(ff.claude_fachpruefung(art, dossier, {})[2].startswith("geprüft"))
            prompt = chat.call_args.kwargs["prompt"]
            self.assertIn("LETZTER ABSATZ", prompt)
            self.assertIn(digest, prompt)
            self.assertNotIn("ARTIKELTEXT (gekürzt)", prompt)

    def test_falsche_fassung_ist_keine_pruefung(self):
        art = {"titel": "Test", "beschreibung": "", "body": "A"}
        dossier = {"treffer": [{"url": "https://www.destatis.de/x", "titel": "Quelle"}]}
        answer = json.dumps({"artikel_sha256": "0" * 64, "befunde": [], "quellen": []})
        with patch.object(ff, "verfuegbare_anbieter", return_value=["groq"]), \
             patch.object(ff.llm_client, "model_for", return_value="modell"), \
             patch.object(ff.llm_client, "chat", return_value=answer):
            self.assertIn("Prüfversion passt nicht", ff.claude_fachpruefung(art, dossier, {})[2])


class LedgerTests(unittest.TestCase):
    def setUp(self):
        self.finding = {"typ": "praezision", "text": "Preis ohne Beleg", "beleg": ""}
        self.entry = {"id": ledger.befund_id("a", self.finding), "slug": "a",
                      "fassung_sha256": ledger.body_hash("Fassung A"), **self.finding}
        self.tmp = tempfile.TemporaryDirectory()
        self.queue = Path(self.tmp.name) / "queue.json"
        self.decisions = Path(self.tmp.name) / "decisions.yaml"
        self.queue.write_text(json.dumps({"fachbefunde": [self.entry]}))
        self.decisions.write_text("entscheidungen: []\n")

    def tearDown(self):
        self.tmp.cleanup()

    def test_spaeterer_lauf_loescht_befund_nicht(self):
        self.assertEqual(ledger.offene_befunde(self.queue, self.decisions), [self.entry])
        self.assertEqual(ledger.zusammenfuehren({"fachbefunde": [self.entry]}, []), [self.entry])

    def test_menschliche_entscheidung_ist_fassungsgebunden(self):
        decision = {"slug": "a", "befund_id": self.entry["id"],
                    "fassung_sha256": self.entry["fassung_sha256"],
                    "entschieden_von": "Redaktion", "begruendung": "Preisangabe entfernt"}
        self.decisions.write_text(yaml.safe_dump({"entscheidungen": [decision]}))
        self.assertEqual(ledger.offene_befunde(self.queue, self.decisions), [])
        changed = dict(self.entry, fassung_sha256=ledger.body_hash("Fassung B"))
        self.queue.write_text(json.dumps({"fachbefunde": [changed]}))
        self.assertEqual(ledger.offene_befunde(self.queue, self.decisions), [changed])

    def test_abgeleitete_bildzeile_oeffnet_keine_entscheidung(self):
        """Eine ABGELEITETE Bildzeile ist Text, aber keine Behauptung.

        Der Ableiter schreibt seine Herkunft in die Zeile
        („(eigene Darstellung …)"). Sie darf den Aussage-Hash nicht ändern –
        sonst reißt jede Bildpflege eine dokumentierte Entscheidung auf (#1072)
        –, muss im VOLLTEXT-Hash aber sichtbar bleiben.
        """
        fm = 'title: "Warmwasser"\nkurzantwort: "rund 16 Prozent"'
        kern = "Warmwasser braucht rund 16 Prozent der Haushaltsenergie."
        vorher = {"fm": fm, "body": kern + "\n\n"
                  "![Merkkarte](abbildung-merkkarte.svg)\n\n"
                  "*Abbildung: Merkkarte zu „Warmwasser“ "
                  "(eigene Darstellung aus diesem Beitrag).*"}
        nachher = {"fm": fm, "body": kern + "\n\n"
                   "![Merkkarte](abbildung-merkkarte.svg)\n\n"
                   "*Abbildung: Merkkarte zu „Warmwasser Warmwasserbereitung“ "
                   "(eigene Darstellung aus diesem Beitrag).*"}
        self.assertEqual(ledger.text_hash(vorher), ledger.text_hash(nachher))
        self.assertNotEqual(ledger.text_hash_volltext(vorher),
                            ledger.text_hash_volltext(nachher))
        geaendert = {"fm": fm, "body": nachher["body"].replace("16", "22")}
        self.assertNotEqual(ledger.text_hash(geaendert), ledger.text_hash(nachher))

    def test_handgeschriebene_bildzeile_bleibt_aussage(self):
        """Ohne Herkunftsvermerk ist eine Bildzeile Redaktion – samt Zahl.

        Vor dem 08.11.2026 galt JEDE `*Abbildung:`-Zeile als abgeleitet. Eine
        handgeschriebene Unterschrift mit Prozentwert fiel damit still aus dem
        Aussage-Hash: Die Entscheidung wäre für immer blind gewesen.
        """
        fm = 'title: "Messreihe"'
        ohne = {"fm": fm, "body": "Eigene Messung."}
        mit = {"fm": fm, "body": "Eigene Messung.\n\n"
               "*Abbildung: eigene Messreihe 2026 mit 30 Prozent Abweichung.*"}
        self.assertNotEqual(ledger.text_hash(ohne), ledger.text_hash(mit))

    def test_entscheidung_schliesst_nur_die_gelesene_fassung(self):
        """Die Fassungsbindung ist streng: kein Freibrief für Alt-Hashes.

        Eine Entscheidung, die auf einen Volltext-Hash lautet, schließt den
        Befund nur, wenn der heutige Text genau diese Fassung reproduziert.
        Wird ein Satz geändert, ist der Befund wieder offen – auch dann, wenn
        die Entscheidung am unveränderten Text getroffen wurde (die Regel aus
        #1072: geprüft wird der Text, den der Mensch gelesen hat).
        """
        fm = 'title: "Warmwasser"'
        artikel_heute = {"fm": fm, "body": "Der Abschlag bleibt eine Vorauszahlung.\n\n"
                         "*Abbildung: Merkkarte zu „Warmwasser“ "
                         "(eigene Darstellung aus diesem Beitrag).*"}
        voll = ledger.text_hash_volltext(artikel_heute)
        kern = ledger.text_hash(artikel_heute)
        self.assertNotEqual(voll, kern)
        entry = dict(self.entry)
        entry["fassung_sha256"] = ledger.body_hash("Befund vorher")
        entry["text_sha256"] = entry["fassung_sha256"]
        self.queue.write_text(json.dumps({"fachbefunde": [entry]}))
        basis = {"slug": "a", "befund_id": entry["id"],
                 "befund_fassung": entry["fassung_sha256"],
                 "entschieden_von": "Redaktion", "entschieden_am": "2026-11-08",
                 "begruendung": "Am heutigen Text geprüft, Zahl entfernt"}
        # Der Mensch hat den VOLLTEXT gelesen – heute ist der Text ohne
        # Betriebsflächen maßgeblich: Der Befund bleibt offen, nicht still zu.
        self.decisions.write_text(yaml.safe_dump({"entscheidungen": [
            dict(basis, geprueft_fassung=voll)]}, allow_unicode=True))
        fassungen = {"a": {"text": kern, "pruef": ledger.body_hash("pruef")}}
        self.assertEqual(len(ledger.offene_befunde(
            self.queue, self.decisions, fassungen)), 1)
        # Dieselbe Entscheidung auf den heutigen Aussage-Hash schließt ihn.
        self.decisions.write_text(yaml.safe_dump({"entscheidungen": [
            dict(basis, geprueft_fassung=kern)]}, allow_unicode=True))
        self.assertEqual(ledger.offene_befunde(
            self.queue, self.decisions, fassungen), [])
        # Und ein echter Satz öffnet sie sofort wieder.
        geaendert = {"a": {"text": ledger.body_hash("geänderte Aussage"),
                           "pruef": ledger.body_hash("pruef2")}}
        self.assertEqual(len(ledger.offene_befunde(
            self.queue, self.decisions, geaendert)), 1)

    def test_doppelter_schluessel_ist_werkzeugfehler_und_heilbar(self):
        """Ein Listeneintrag trägt GENAU EINE Entscheidung (#1098).

        Der Writer-Fehler vom 08.11.2026 hängte Folgeentscheidungen in einen
        fremden Eintrag. YAML nimmt dann still den letzten Wert – die Akte sah
        wie ein Widerspruch aus, die Scorecard fiel als Werkzeugfehler aus.
        Seither gilt: laut scheitern, beweisbar heilen, nichts verlieren.
        """
        hash_a, hash_b = ledger.body_hash("A"), ledger.body_hash("B")
        kaputt = (
            "entscheidungen:\n"
            "- slug: a\n"
            "  befund_id: %s\n"
            "  befund_fassung: %s\n"
            "  geprueft_fassung: %s\n"
            "  typ: praezision\n"
            "  beanstandung: Preis ohne Beleg\n"
            "  entschieden_von: Redaktion\n"
            "  entschieden_am: '2026-11-08'\n"
            "  begruendung: Am heutigen Text geprueft, Preis entfernt\n"
            "  geprueft_fassung: %s\n"
            "  typ: praezision\n"
            "  beanstandung: Preis ohne Beleg\n"
            "  entschieden_von: Redaktion\n"
            "  entschieden_am: '2026-11-08'\n"
            "  begruendung: Zweite Pruefung nach redaktioneller Umformulierung\n"
            "  vorgaenger_geprueft_fassung: %s\n"
            "  folgeentscheidung: true\n"
        ) % (self.entry["id"], hash_a, hash_a, hash_b, hash_a)
        self.decisions.write_text(kaputt, encoding="utf-8")
        with self.assertRaises(ledger.LedgerFehler) as ctx:
            ledger.entscheidungen_laden(self.decisions)
        self.assertIn("Doppelter Schlüssel", str(ctx.exception))
        self.assertFalse(ledger.struktur_pruefen(self.decisions)["ok"])
        bericht = ledger.struktur_reparieren(
            self.decisions, queue_path=self.queue, apply=True)
        self.assertTrue(bericht["geschrieben"], bericht)
        self.assertTrue(ledger.struktur_pruefen(self.decisions)["ok"])
        geladen = ledger.entscheidungen_laden(self.decisions)
        self.assertEqual(geladen[("a", self.entry["id"])]["geprueft_fassung"],
                         hash_b)
        self.assertEqual(
            geladen[("a", self.entry["id"])]["vorgaenger_geprueft_fassung"],
            hash_a)

    def test_verklebter_block_mit_kopf_wird_ein_entscheid(self):
        """Befund vom 23.11.2026 (#1329): fehlender `- `-Trenner.

        Der Writer schrieb zwei Entscheidungen aneinander. `yaml.compose()`
        zerlegt den Eintrag dann in DREI Segmente: Kopf (slug, ID, beide
        Fassungen), jüngerer Entscheid und den ÄLTEREN Entscheid ohne
        Fassung. Getrennt behandelt wäre der Kopf ein „Fragment" (verworfen,
        eine Fassung verloren) und der ältere Entscheid ungültig (keine
        Fassung) – der Heiler rollte deshalb zurück und `main` war rot.

        Geprüft wird: beide Fassungen überleben, die Kette läuft
        chronologisch (älterer Entscheid nennt den dokumentierten Vorgänger,
        jüngerer den älteren), und keine Begründung geht verloren.
        """
        a, b, c = (ledger.body_hash(x) for x in ("a", "b", "c"))
        verklebt = (
            "entscheidungen:\n"
            "- slug: a\n"
            "  befund_id: %s\n"
            "  befund_fassung: %s\n"
            "  geprueft_fassung: %s\n"
            "  geprueft_fassung: %s\n"
            "  typ: praezision\n"
            "  beanstandung: Preis ohne Beleg\n"
            "  entschieden_von: Redaktion\n"
            "  entschieden_am: '2026-11-23'\n"
            "  begruendung: Juengere Pruefung am heutigen Volltext des Artikels\n"
            "  entschieden_von: Redaktion\n"
            "  entschieden_am: '2026-11-22'\n"
            "  begruendung: Aeltere Pruefung am damaligen Volltext des Artikels,\n"
            "    geprueft wurde die Fassung %s; Vorgaenger war %s\n"
        ) % (self.entry["id"], a, b, c, c, a)
        self.decisions.write_text(verklebt, encoding="utf-8")
        with self.assertRaises(ledger.LedgerFehler):
            ledger.entscheidungen_laden(self.decisions)
        bericht = ledger.struktur_reparieren(
            self.decisions, queue_path=self.queue, apply=True)
        self.assertTrue(bericht["geschrieben"], bericht)
        self.assertEqual(1, len(bericht["zusammengefuehrt"]), bericht)
        self.assertTrue(ledger.struktur_pruefen(self.decisions)["ok"])
        geladen = ledger.entscheidungen_laden(self.decisions)
        eintraege = geladen[("a", self.entry["id"])]
        # Zuordnung über den TEXTZEUGEN, nicht über die Position: Der ältere
        # Entscheid nennt c als seine Prüffassung – also bekommt er c. Der
        # jüngere (vom 23.11.) behält die übrige Kopf-Fassung b und nennt c
        # als Vorgänger. Beide Fassungen überleben als eigene Einträge.
        self.assertEqual(eintraege["geprueft_fassung"], b, eintraege)
        self.assertEqual(eintraege["vorgaenger_geprueft_fassung"], c, eintraege)
        self.assertEqual(eintraege["entschieden_am"], "2026-11-23")
        # Und die ältere, wiederhergestellte Fassung bleibt als eigener
        # Listeneintrag lesbar (Anfügeprotokoll, nicht überschrieben).
        roh = self.decisions.read_text(encoding="utf-8")
        # Zwei eigenständige Listeneinträge (Anfügeprotokoll): der
        # wiederhergestellte ältere und der jüngere. Gezählt wird der
        # Listenmarker, nicht ein bestimmtes Feld – die Schlüsselreihenfolge
        # im ersten Eintrag ist nicht garantiert.
        import yaml as _yaml
        self.assertEqual(2, len(_yaml.safe_load(roh)["entscheidungen"]), roh)
        self.assertIn(a, roh)          # dessen Vorgänger (Kette)
        self.assertIn(c, roh)          # seine (wiederhergestellte) Fassung
        # Und die ältere Begründung ist nicht verloren gegangen.
        self.assertIn("Aeltere Pruefung",
                      self.decisions.read_text(encoding="utf-8"))

    def test_legacy_migration_verliert_keinen_befund(self):
        old = {"erzeugt": "2026-10-27", "laeufe": [{"slug": "a", "befunde": [self.finding]}]}
        entries = ledger.eintraege_aus_queue(old)
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0]["fassung_sha256"], "legacy-unbekannt")

    def test_beschaedigtes_ledger_ist_werkzeugfehler(self):
        self.queue.write_text('{kaputt')
        failed, warning, tool = pg.fakten_befund_failures(
            ["a"], queue_path=self.queue, decisions_path=self.decisions)
        self.assertTrue(tool)
        self.assertEqual(failed, {})
        self.assertIn("nicht beweisbar", warning)
        with self.assertRaises(ledger.LedgerFehler):
            ledger.offene_befunde(self.queue, self.decisions)
        self.decisions.write_text("entscheidungen: [null]\n")
        with self.assertRaises(ledger.LedgerFehler):
            ledger.offene_befunde(self.queue, self.decisions)

    def test_scorecard_und_publish_gate_lesen_denselben_collector(self):
        failed = {"a": ["Preis ohne Beleg"]}
        with patch.object(pg, "fakten_befund_failures", return_value=(failed, None, False)) :
            ctx = rs.bewerte_artikel("a", {"a": {"F4-fachbefund": ["Preis ohne Beleg"]}},
                                     {}, {"erg": {}, "fakten": {}},
                                     rs.check_register(rs.ssot_laden()), {}, TAG)
            self.assertEqual(ctx["dimensionen"]["faktenalter"], "blockiert")
        self.assertIn("publish_gate.fakten_befund_failures", Path(rs.__file__).read_text())
        self.assertIn("fakten_befund_failures(candidates)", Path(pg.__file__).read_text())

    # ------------------------------------------------------------------
    # #984 – Nachlese: Dossier-Befunde dürfen nicht außerhalb des Ledgers enden
    # ------------------------------------------------------------------
    def _dossier(self, name, fassung=None, befunde=None):
        dossier_dir = Path(self.tmp.name) / "artikel"
        dossier_dir.mkdir(exist_ok=True)
        daten = {"slug": name, "erzeugt": "2026-10-31 10:34 UTC",
                 "befunde": befunde if befunde is not None else [self.finding]}
        if fassung is not None:
            daten["fassung_sha256"] = fassung
        (dossier_dir / f"{name}.json").write_text(json.dumps(daten), encoding="utf-8")
        return dossier_dir

    def test_nachlese_holt_verlorene_dossier_befunde_ins_ledger(self):
        """#984: Ein Abbruch nach dem Dossier-Schreiben verschluckt keinen Befund."""
        dossier_dir = self._dossier("seite", ledger.body_hash("Fassung Seite"))
        self.assertEqual({e["slug"] for e in ledger.offene_befunde(self.queue, self.decisions)}, {"a"})
        ergebnis = ledger.nachlese_anwenden(dossier_dir, self.queue)
        self.assertEqual(ergebnis["ergaenzt"], 1)
        offen = ledger.offene_befunde(self.queue, self.decisions)
        self.assertEqual({(e["slug"], e["id"]) for e in offen},
                         {("a", self.entry["id"]),
                          ("seite", ledger.befund_id("seite", self.finding))})
        # Idempotent: zweimal ist einmal – und nichts wird dabei geschlossen.
        self.assertEqual(ledger.nachlese_anwenden(dossier_dir, self.queue)["fehlend"], [])
        self.assertEqual(len(ledger.zusammenfuehren(
            ledger._json_object(self.queue), [])), 2)

    def test_nachlese_erfindet_keine_fassung_und_schweigt_nicht(self):
        """Ohne echten SHA-256 ist eine spätere Entscheidung nicht bindbar."""
        dossier_dir = self._dossier("ohne_hash")
        (dossier_dir / "kaputt.json").write_text("{kaputt", encoding="utf-8")
        ergebnis = ledger.nachlese(dossier_dir, self.queue)
        self.assertEqual(ergebnis["fehlend"], [])
        self.assertEqual(ergebnis["befunde_im_dossier"], 0)
        self.assertTrue(any("ohne_hash.json" in h and "Fassungs-Hash" in h
                            for h in ergebnis["hinweise"]))
        self.assertTrue(any("kaputt.json" in h for h in ergebnis["hinweise"]))
        # Eine vorhandene Entscheidung bleibt unberührt – die Nachlese schließt nie.
        decision = {"slug": "a", "befund_id": self.entry["id"],
                    "fassung_sha256": self.entry["fassung_sha256"],
                    "entschieden_von": "Redaktion", "begruendung": "Preisangabe entfernt"}
        self.decisions.write_text(yaml.safe_dump({"entscheidungen": [decision]}))
        ledger.nachlese_anwenden(dossier_dir, self.queue)
        self.assertEqual(ledger.offene_befunde(self.queue, self.decisions), [])

    def test_unbekannte_legacy_fassung_kann_nicht_unterschrieben_werden(self):
        self.decisions.write_text(yaml.safe_dump({"entscheidungen": [{
            "slug": "a", "befund_id": self.entry["id"], "fassung_sha256": "legacy-unbekannt",
            "entschieden_von": "Redaktion", "begruendung": "nicht zulässig"}]}))
        with self.assertRaises(ledger.LedgerFehler):
            ledger.offene_befunde(self.queue, self.decisions)


if __name__ == "__main__":
    unittest.main()


class TextankerTests(unittest.TestCase):
    """Entscheidung 27.12.2026: ohne Stelle im Artikel ist kein Weg offen.

    Ein Befund, der die Stelle nicht nennt, ist weder streichbar (die Stelle
    ist unbekannt) noch belegbar. Er bleibt offen und sichtbar (`F4b`), kostet
    aber kein KI-Budget mehr und blockiert den Bestand nicht dauerhaft.
    """

    def test_mit_stelle_ist_verfolgbar(self):
        self.assertEqual(
            ledger.ohne_textanker({"typ": "praezision", "stelle": "Satz."}), "")

    def test_praezision_ohne_stelle_ist_nicht_verfolgbar(self):
        grund = ledger.ohne_textanker({"typ": "praezision", "stelle": ""})
        self.assertIn("Textanker", grund)

    def test_luecke_mit_zahl_ohne_stelle_ist_nicht_verfolgbar(self):
        grund = ledger.ohne_textanker(
            {"typ": "luecke", "text": "Die Angabe „etwa 6 % weniger“ fehlt."})
        self.assertTrue(grund)

    def test_luecke_ohne_zahl_bleibt_verfolgbar(self):
        # Regel 5 darf eine Ergänzung ohne Beleggrundlage ablehnen – der
        # Befund hat also einen Schließweg und darf hier nicht landen.
        self.assertEqual(
            ledger.ohne_textanker(
                {"typ": "luecke", "text": "Eine Quellenangabe fehlt."}), "")

    def test_status_traegt_das_merkmal(self):
        treffer = [b for b in ledger.befunde_mit_status()
                   if b["entscheidbar"] and not b["verfolgbar"]]
        self.assertTrue(treffer, "im Bestand gibt es ankerlose Befunde")
        self.assertTrue(all(b["ohne_anker_grund"] for b in treffer))
        self.assertTrue(all(b["verfolgbar"] for b in ledger.befunde_mit_status()
                            if str(b.get("stelle") or "").strip()))

    def test_unlesbares_register_gibt_nichts_frei(self):
        # Fail-closed: ohne Registerwissen gilt JEDER ankerlose Befund als
        # verfolgbar – er blockiert weiter, statt still freigegeben zu werden.
        with patch.object(ledger, "rueckfall_register_ids", return_value=None), \
                patch.object(ledger, "entfernte_slugs", return_value=set()), \
                patch.object(ledger, "offene_befunde", return_value=[
                    {"id": "x1", "slug": "s", "typ": "praezision", "stelle": "",
                     "text": "ohne Stelle", "zuletzt_gesehen": "2026-12-01"}]):
            befunde = ledger.befunde_mit_status(
                fassungen={"s": {"text": "a", "pruef": "b"}})
        self.assertTrue(befunde[0]["verfolgbar"])


class OhneAnkerGateTests(unittest.TestCase):
    """Zwei Töpfe: `F4` blockiert, `F4b` warnt – nie stilles Grün."""

    def _queue(self, tmp):
        pfad = Path(tmp) / "queue.json"
        basis = {"slug": "a", "typ": "praezision", "geprueft_am": "2026-12-01",
                 "fassung_sha256": "a" * 64, "text_sha256": "b" * 64,
                 "beleg": "https://example.org"}
        pfad.write_text(json.dumps({"fachbefunde": [
            {**basis, "id": "b1", "stelle": "Satz.", "text": "mit Stelle"},
            {**basis, "id": "b2", "stelle": "", "text": "ohne Stelle"}]}),
            encoding="utf-8")
        return pfad, Path(tmp) / "entscheidungen.yaml"

    def test_gate_trennt_die_beiden_toepfe(self):
        with tempfile.TemporaryDirectory() as tmp:
            qp, dp = self._queue(tmp)
            alle, _, tool = pg.fakten_befund_failures(["a"], queue_path=qp,
                                                      decisions_path=dp)
            self.assertFalse(tool)
            self.assertEqual(len(alle["a"]), 2, "Default bleibt fail-closed")
            verfolgbar, _, _ = pg.fakten_befund_failures(
                ["a"], queue_path=qp, decisions_path=dp, nur_verfolgbar=True)
            self.assertEqual(len(verfolgbar["a"]), 1)
            self.assertIn("mit Stelle", verfolgbar["a"][0])
            ohne, fehler = pg.fakten_befund_ohne_anker(
                ["a"], queue_path=qp, decisions_path=dp)
            self.assertIsNone(fehler)
            self.assertEqual(len(ohne["a"]), 1)
            self.assertIn("ohne Stelle", ohne["a"][0])

    def test_f4b_ist_in_der_ssot_deklariert_und_warnt(self):
        # Ein Befund-Topf ohne Deklaration wäre ein Scheingrün (C19).
        with open(Path(__file__).resolve().parents[2] / "data/release_scorecard.yaml",
                  encoding="utf-8") as fh:
            ssot = yaml.safe_load(fh)
        checks = {c["id"]: c for c in ssot["checks"]}
        self.assertIn("F4b-befund-ohne-anker", checks)
        self.assertEqual(checks["F4b-befund-ohne-anker"]["wirkung"], "warnung")
        self.assertEqual(checks["F4b-befund-ohne-anker"]["dimension"], "faktenalter")
        self.assertEqual(checks["F4-fachbefund"]["wirkung"], "blockiert")

    def test_warnung_schlaegt_nicht_als_bestanden_durch(self):
        # Die Warnung muss das Artikelurteil färben (warnung), nicht grün.
        ssot = {"checks": [{"id": "F4b-befund-ohne-anker", "dimension": "faktenalter",
                            "wirkung": "warnung", "geltung": "alle"}]}
        check = rs.check_register(ssot)["F4b-befund-ohne-anker"]
        ergebnis = rs.check_ergebnis("a", check, {"F4b-befund-ohne-anker": ["x"]},
                                     {}, {}, "standard")
        self.assertEqual(ergebnis["status"], "warnung")


class AnkerBrueckeTests(unittest.TestCase):
    """Der Textanker ist eine Invariante des Ledgers (Entscheidung 27.12.2026).

    Der Prüfauftrag verlangt den Anker längst (wörtlich, ≥12 Zeichen, sonst
    wird der Befund verworfen). Verloren ging er auf der BRÜCKE: Die Nachlese
    übernahm aus dem Dossier nur Text, Typ und Beleg. 117 Befunde kamen so im
    Dezember ohne Anker in den Ledger – und wurden dadurch „nicht abarbeitbar“.
    """

    FASSUNG = "a" * 64
    TEXT_HASH = "b" * 64

    def _dossier(self, tmp, findings):
        d = Path(tmp) / "dossiers"
        d.mkdir(exist_ok=True)
        (d / "seite.json").write_text(json.dumps({
            "slug": "seite", "erzeugt": "2026-12-01", "fassung_sha256": self.FASSUNG,
            "text_sha256": self.TEXT_HASH, "befunde": findings}), encoding="utf-8")
        return d

    def test_nachlese_traegt_den_anker_weiter(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = self._dossier(tmp, [
                {"typ": "luecke", "text": "Die Zahl ist unbelegt.",
                 "stelle": "Die Ersparnis liegt bei 145 € pro Woche.", "beleg": ""},
                {"typ": "luecke", "text": "Hier fehlt ein Beleg.", "beleg": ""}])
            eintraege, _ = ledger.dossier_eintraege(d)
            self.assertEqual(len(eintraege), 2, "nichts darf verloren gehen")
            mit = [e for e in eintraege if e["stelle"]]
            self.assertEqual(len(mit), 1)
            self.assertEqual(mit[0]["stelle"], "Die Ersparnis liegt bei 145 € pro Woche.")
            ohne = [e for e in eintraege if not e["stelle"]]
            self.assertEqual(len(ohne), 1, "ohne Anker im Dossier bleibt importierbar")

    def _queue(self, tmp, befunde):
        qp = Path(tmp) / "queue.json"
        qp.write_text(json.dumps({"fachbefunde": befunde}), encoding="utf-8")
        return qp

    def test_anker_nachziehen_fuellt_und_ist_idempotent(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = self._dossier(tmp, [
                {"typ": "luecke", "text": "Die Zahl ist unbelegt.",
                 "stelle": "Die Ersparnis liegt bei 145 € pro Woche.", "beleg": ""}])
            befunde, _ = ledger.dossier_eintraege(d)
            offen = {**befunde[0], "stelle": ""}      # Zustand von vor der Reparatur
            qp = self._queue(tmp, [offen])
            bericht = ledger.anker_nachziehen(d, qp, apply=True)
            self.assertEqual(bericht["ergaenzt"], 1)
            self.assertTrue(bericht["geschrieben"])
            nachher = json.loads(qp.read_text(encoding="utf-8"))["fachbefunde"][0]
            self.assertEqual(nachher["stelle"],
                             "Die Ersparnis liegt bei 145 € pro Woche.")
            zweite = ledger.anker_nachziehen(d, qp, apply=True)
            self.assertEqual(zweite["ergaenzt"], 0, "idempotent")
            self.assertFalse(zweite["geschrieben"])

    def test_anker_nachziehen_ueberschreibt_nie(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = self._dossier(tmp, [
                {"typ": "luecke", "text": "T", "stelle": "Satz aus dem Dossier.",
                 "beleg": ""}])
            befunde, _ = ledger.dossier_eintraege(d)
            eigener = {**befunde[0], "stelle": "Ein anderer, bereits belegter Satz."}
            qp = self._queue(tmp, [eigener])
            bericht = ledger.anker_nachziehen(d, qp, apply=True)
            self.assertEqual(bericht["ergaenzt"], 0)
            nachher = json.loads(qp.read_text(encoding="utf-8"))["fachbefunde"][0]
            self.assertEqual(nachher["stelle"], "Ein anderer, bereits belegter Satz.")

    def test_ohne_anker_im_dossier_bleibt_offen(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = self._dossier(tmp, [
                {"typ": "luecke", "text": "T ohne Anker", "beleg": ""}])
            befunde, _ = ledger.dossier_eintraege(d)
            qp = self._queue(tmp, [befunde[0]])
            bericht = ledger.anker_nachziehen(d, qp, apply=True)
            self.assertEqual(bericht["ergaenzt"], 0)
            self.assertEqual(bericht["ohne_quelle"], 1)
            self.assertFalse(bericht["geschrieben"], "nichts geschlossen, nichts gelöscht")
