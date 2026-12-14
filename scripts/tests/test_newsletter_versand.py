#!/usr/bin/env python3
"""Regressionstest für den Newsletter-Mailer (`scripts/newsletter_versand.py`).

Der Mailer hat einen eigenen Selbsttest (`--selftest`, 90 Fälle). Der läuft in
beiden Versand-Workflows – aber NICHT in der normalen Python-Suite. Genau
deshalb hing der teuerste Fehler des Audits vom 13.12.2026 so lange: ein
gescheiterter Bestätigungsversand galt als „gesendet“ und die Adresse war
nach drei Fehlschlägen ohne eine einzige Mail gesperrt.

Dieses Set schließt die Lücke:
  1. Der Selbsttest selbst läuft mit (ein kaputter Selbsttest bleibt rot,
     auch wenn ihn kein Workflow aufruft).
  2. Die P1-Verträge werden direkt geprüft – nicht über den Selbsttest,
     sondern über die Funktionen: Anspruch vor Versand, „gesendet“ NUR nach
     bestätigter Annahme, Fehlschlag zählt als Fehlschlag, Sperre wirkt
     unabhängig vom Anmeldealter, nach der dritten Mail wird nichts mehr
     versendet und NICHTS „abgelaufen“ gemeldet.
  3. Der Hash-Schlüssel-Vertrag (P2): Live-Versand ohne Schlüssel ist
     gesperrt, der isolierte Testbetrieb bleibt erlaubt.

Kein Netz, keine Uhr: alles über monkeypatchte Worker-/Transport-Aufrufe.
"""
from __future__ import annotations

import datetime
import os
import sys
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SCRIPTS = os.path.join(ROOT, "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)

import newsletter_versand as nv  # noqa: E402

KONF = {
    "email": {
        "absender": {"name": "Frank", "email": "news@franksfinanzcheck.de"},
        "antwort_an": "kontakt@franksfinanzcheck.de",
        "versand": {"transport": "resend"},
    },
    "design": {},
}
ENV = {
    "NEWSLETTER_WORKER_BASE": "https://abos.beispiel.de",
    "NEWSLETTER_WORKER_EXPORT_KEY": "lese-schluessel",
    "NEWSLETTER_WORKER_WRITE_KEY": "schreib-schluessel",
    "NEWSLETTER_HASH_KEY": "h" * 40,
    "FF_NEWSLETTER_TESTMODUS": "1",
}
JETZT = datetime.datetime(2026, 12, 13, 12, 0, tzinfo=datetime.timezone.utc)


def person(versuche: int = 0, gesendet_vor: int | None = None) -> dict:
    """Offene Bestätigung, optional mit Zustellzeitpunkt in der Vergangenheit."""
    p = {"email": "k@beispiel.de", "token": "tok-1", "versuche": versuche,
         "seit": (JETZT - datetime.timedelta(hours=3)).isoformat()}
    if gesendet_vor is not None:
        p["bestaetigung_gesendet"] = (
            JETZT - datetime.timedelta(minutes=gesendet_vor)).isoformat()
    return p


class SelbsttestLaeuftMit(unittest.TestCase):
    """Der Selbsttest ist der Vertrag des Mailers – er muss grün sein."""

    def test_selftest_gruen(self):
        self.assertEqual(0, nv._selftest())


class BestaetigungZustellen(unittest.TestCase):
    """Kernvertrag P1: erst Anspruch, dann Versand, dann (nur!) bei Annahme melden."""

    def _zustellen(self, *, anspruch=None, rc=0, gemeldet=True):
        """Eine Zustellung mit gestubbten Grenzen; gibt (ergebnis, aufrufe) zurück."""
        anspruch = anspruch if anspruch is not None else {
            "status": "ok", "abo_status": "pending", "anspruch": True}
        aufrufe = {"abfrage": [], "melden": [], "sende": 0}

        def abfrage(pfad, param=None, *, base, key, methode="GET"):
            aufrufe["abfrage"].append((pfad, dict(param or {})))
            return anspruch

        def sende(datei, **kwargs):
            aufrufe["sende"] += 1
            return rc

        def melden(base, key, token, ergebnis):
            aufrufe["melden"].append(ergebnis)
            return gemeldet

        with mock.patch.object(nv, "worker_abfrage", abfrage), \
                mock.patch.object(nv, "sende_datei", sende), \
                mock.patch.object(nv, "worker_melden", melden), \
                mock.patch.object(nv, "bestaetigung_html",
                                  lambda *a, **k: ("<p>h</p>", "t", "Betreff")):
            ergebnis = nv.bestaetigung_zustellen(
                person(), base=ENV["NEWSLETTER_WORKER_BASE"],
                schreibschluessel=ENV["NEWSLETTER_WORKER_WRITE_KEY"],
                konf=KONF, env=ENV, root=ROOT, schlafen=lambda s: None)
        return ergebnis, aufrufe

    def test_erfolg_meldet_gesendet_nach_dem_versand(self):
        ergebnis, aufrufe = self._zustellen(rc=0)
        self.assertEqual("zugestellt", ergebnis)
        self.assertEqual([("gesendet")], aufrufe["melden"])
        self.assertEqual(1, aufrufe["sende"])
        # Anspruch zuerst – sonst wäre der 3er-Deckel umgehbar.
        self.assertEqual("/export/versuch", aufrufe["abfrage"][0][0])
        self.assertEqual("anspruch", aufrufe["abfrage"][0][1]["ergebnis"])

    def test_anbieterfehler_wird_nicht_als_gesendet_gemeldet(self):
        """rc != 0 (Resend 5xx, SMTP-Abbruch): kein „gesendet“, Versuch offen."""
        ergebnis, aufrufe = self._zustellen(rc=2)
        self.assertEqual("fehler", ergebnis)
        self.assertEqual([], aufrufe["melden"],
                         "ein Fehlschlag darf NIE als Zustellung gebucht werden")

    def test_smtp_aufraeumfehler_zaehlt_ebenfalls_als_fehler(self):
        ergebnis, aufrufe = self._zustellen(rc=1)
        self.assertEqual("fehler", ergebnis)
        self.assertEqual([], aufrufe["melden"])

    def test_fehlende_anspruchsbestaetigung_verhindert_den_versand(self):
        ergebnis, aufrufe = self._zustellen(anspruch={"status": "fehler"})
        self.assertEqual("kein-anspruch", ergebnis)
        self.assertEqual(0, aufrufe["sende"], "ohne Anspruch keine Mail")
        self.assertEqual([], aufrufe["melden"])

    def test_anspruch_abgelehnt_nach_drei_zustellungen(self):
        ergebnis, aufrufe = self._zustellen(
            anspruch={"status": "ok", "abo_status": "pending",
                      "anspruch": False, "versuche": 3})
        self.assertEqual("bereits-bestellt", ergebnis)
        self.assertEqual(0, aufrufe["sende"])
        self.assertEqual([], aufrufe["melden"])

    def test_abo_nicht_mehr_pending_versendet_nichts(self):
        ergebnis, aufrufe = self._zustellen(
            anspruch={"status": "ok", "abo_status": "abgelaufen", "anspruch": True})
        self.assertEqual("abgelaufen", ergebnis)
        self.assertEqual(0, aufrufe["sende"])

    def test_statusnachtrag_fehlschlag_bleibt_zugestellt(self):
        """Die Mail ist raus – ein verlorener Nachtrag darf den Lauf nicht kippen."""
        ergebnis, aufrufe = self._zustellen(rc=0, gemeldet=False)
        self.assertEqual("zugestellt", ergebnis)
        self.assertEqual(["gesendet"], aufrufe["melden"])


class Nachgang(unittest.TestCase):
    """P1: Sperre je Adresse, 3er-Deckel, kein vorzeitiges „abgelaufen“."""

    def _lauf(self, offen, *, env=None, zustellen=None):
        """Ein Nachgang-Lauf mit gestubbter Worker-Antwort; gibt (rc, sends) zurück."""
        env = dict(ENV if env is None else env)
        sends = []
        zustellen = zustellen or (lambda p, **k: "zugestellt")

        def abfrage(pfad, param=None, *, base, key, methode="GET"):
            assert pfad == "/export/pending", pfad
            assert param.get("mit_token") == "1"
            return {"offen": offen}

        def zustelle(p, **kwargs):
            sends.append(p["email"])
            return zustellen(p, **kwargs)

        echt = nv.datetime.datetime

        class Uhr(echt):  # noqa: N801 – nur für "now"
            @classmethod
            def now(cls, tz=None):
                return JETZT

        # Die Grenzen lesen die ECHTE Umgebung des Laufs (kein Überschreiben),
        # sonst wäre der Fall „Variable fehlt“ nicht prüfbar.
        echt_konfig = nv.worker_konfig
        echt_schreiben = nv.worker_schreibschluessel
        with mock.patch.object(nv, "worker_abfrage", abfrage), \
                mock.patch.object(nv, "bestaetigung_zustellen", zustelle), \
                mock.patch.object(nv, "studio") as studio:
            studio.konfiguration.return_value = KONF
            with mock.patch.object(nv.datetime, "datetime", Uhr), \
                    mock.patch.object(nv, "worker_konfig",
                                      lambda e=None: echt_konfig(env)), \
                    mock.patch.object(nv, "worker_schreibschluessel",
                                      lambda e=None: echt_schreiben(env)):
                rc = nv.sende_nachgang(root=ROOT, env=env, schlafen=lambda s: None)
        return rc, sends

    def test_frische_anmeldung_wartet(self):
        frisch = person()
        frisch["seit"] = (JETZT - datetime.timedelta(minutes=5)).isoformat()
        rc, sends = self._lauf([frisch])
        self.assertEqual(0, rc)
        self.assertEqual([], sends, "der Dispatch macht frische Anmeldungen sofort")

    def test_sperre_greift_unabhaengig_vom_anmeldealter(self):
        """Befund P1: vorher war die 60-Minuten-Sperre an das Anmeldealter gekoppelt."""
        alt = person(versuche=1, gesendet_vor=10)   # Anmeldung 3 h alt, Mail vor 10 min
        rc, sends = self._lauf([alt])
        self.assertEqual(0, rc)
        self.assertEqual([], sends, "10 Minuten nach der letzten Mail keine zweite")

    def test_sperre_abgelaufen_versendet_wieder(self):
        alt = person(versuche=1, gesendet_vor=61)
        rc, sends = self._lauf([alt])
        self.assertEqual(0, rc)
        self.assertEqual(["k@beispiel.de"], sends)

    def test_nach_dritter_mail_keine_weitere_und_kein_abgelaufen(self):
        voll = person(versuche=3, gesendet_vor=600)
        rc, sends = self._lauf([voll])
        self.assertEqual(0, rc)
        self.assertEqual([], sends, "der 3er-Deckel beendet den Versand")
        # Kein „abgelaufen“-Vermerk: der Worker hält die Adresse offen.

    def test_fehlschlag_zaehlt_als_fehler_und_roetet_den_lauf(self):
        rc, sends = self._lauf([person()], zustellen=lambda p, **k: "fehler")
        self.assertEqual(1, rc, "offener Rest → Exit 1, damit es auffällt")
        self.assertEqual(["k@beispiel.de"], sends)

    def test_ohne_worker_basis_ist_der_lauf_nicht_still_gruen(self):
        rc, sends = self._lauf([person()], env={**ENV, "NEWSLETTER_WORKER_BASE": ""})
        self.assertEqual(1, rc, "unkonfigurierte Installation darf nicht „erledigt“ melden")
        self.assertEqual([], sends)

    def test_ohne_getrennten_schreibschluessel_kein_token_abruf(self):
        rc, sends = self._lauf([person()], env={
            **ENV, "NEWSLETTER_WORKER_WRITE_KEY": "lese-schluessel"})
        self.assertEqual(2, rc)
        self.assertEqual([], sends)


class HashSchluesselVertrag(unittest.TestCase):
    """P2: Live-Versand ohne stabilen Schlüssel ist fail-closed gesperrt."""

    def test_ohne_schluessel_gesperrt(self):
        with self.assertRaises(SystemExit):
            nv.pruefe_hash_schluessel({})

    def test_resend_schluessel_genuegt(self):
        nv.pruefe_hash_schluessel({"RESEND_API_KEY": "re_test_123"})

    def test_eigener_hash_schluessel_genuegt(self):
        nv.pruefe_hash_schluessel({"NEWSLETTER_HASH_KEY": "x" * 32})

    def test_isolierter_testmodus_bleibt_erlaubt(self):
        nv.pruefe_hash_schluessel({"FF_NEWSLETTER_TESTMODUS": "1"})

    def test_hash_ist_mit_schluessel_kein_nackter_sha256(self):
        import hashlib
        adresse = "k@beispiel.de"
        nackt = hashlib.sha256(adresse.encode("utf-8")).hexdigest()[:16]
        with mock.patch.dict(os.environ, {"NEWSLETTER_HASH_KEY": "geheim" * 8},
                             clear=False):
            gesalzen = nv.hash16(adresse)
        self.assertNotEqual(nackt, gesalzen)
        self.assertEqual(16, len(gesalzen))


if __name__ == "__main__":
    unittest.main()
