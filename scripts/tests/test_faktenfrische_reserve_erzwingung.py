#!/usr/bin/env python3
"""Vertrag: Die Reserve-Kette bekommt ihre Einzeldatei wirklich verarbeitet.

Befund 14.12.2026 (Arena #1536/#1279): `reserve_finisher.HEALER_CHAIN` ruft
`faktenfrische.py --apply --erlaube-reserve --file <pfad>` auf, damit der
Quellen-Heiler die Erstrecherche einer Reserve-Entwurfs schreibt. Der Lauf
hat darauf „0 in diesem Lauf (Budget 12)“ geantwortet: `--file` setzte
`bestand` auf genau diesen EINEN Artikel, aber die Auswahl blieb an
`faelligkeit()` hängen. Ein Entwurf, der nicht zufällig fällig war, kam in
keine Liste, der Heiler arbeitete an nichts – und die vier Quellen-Kandidaten
(carsharing, ferienwohnung, handy-kosten, heizperiode) blieben ohne Belegkette.
Der Vorrat konnte nicht reifen, die Publikationstage blieben aus.

Die Auswahl wurde in `arbeitsvorrat()` gezogen, damit der Unsinn diesmal
maschinell festgehalten ist: der Untermonteur ist ein Vertrag, keine Notiz.

Die Tests laufen ohne Netz, ohne hugo, ohne KI-Schlüssel und schreiben
nirgends – die Auswahl liest den Bestand nur.
"""
from __future__ import annotations

import datetime as dt
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import faktenfrische as ff  # noqa: E402

# Uhr-Bombe (15.12.2026): Diese Fixtures hatten ein festes
# `faktencheck: 2026-12-10` und behaupteten „nicht fällig“. Die Uhr-Probe
# (selftest_clock) stellte die Uhr um +97 Tage → 103 Tage alt → 6 Tests rot,
# ohne dass Code oder Bestand sich änderten. Der Stichtag ist jetzt
# ausdrücklich und wird an jede Fristen-Rechnung durchgereicht.
PROBETAG = dt.date(2026, 12, 14)


def _artikel(slug: str = "2026-12-14-x", *,
             faktencheck=PROBETAG - dt.timedelta(days=4)) -> dict:
    """Ein frischer Entwurf: faktencheck liegt 4 Tage zurück → NICHT fällig."""
    return {
        "slug": slug,
        "pfad": f"/tmp/{slug}/index.md",
        "titel": "Testartikel",
        "beschreibung": "Test",
        "kurzantwort": "Antwort.",
        "keywords": ["Test"],
        "pillar": "",
        "bereich": "artikel",
        "fm": "",
        "body": "Fliesstext",
        "faktencheck": faktencheck,
    }


class ArbeitsvorratErzwingungTests(unittest.TestCase):
    def setUp(self):
        self.cfg = ff.lade_config()

    def test_nicht_faellig_ohne_erzwingung_nicht_im_lauf(self):
        art = _artikel()
        f = ff.faelligkeit(art, self.cfg, PROBETAG)
        self.assertFalse(f["faellig"], "Fixture muss nicht fällig sein")
        kandidaten, vorlauf, halte, luecken, werte = ff.arbeitsvorrat(
            [art], self.cfg, PROBETAG, vorlauf_tage=7, erzwinge=False)
        self.assertEqual([], kandidaten)

    def test_erzwingung_nimmt_die_einzeldatei(self):
        art = _artikel()
        kandidaten, vorlauf, halte, luecken, werte = ff.arbeitsvorrat(
            [art], self.cfg, PROBETAG, vorlauf_tage=7, erzwinge=True)
        self.assertEqual([art], kandidaten)
        self.assertEqual([], vorlauf)

    def test_erzwingung_ist_einpflaster_kein_korpus(self):
        """Die Erzwingung darf den Korpus-Lauf nie ausweiten (C45-Fristen)."""
        frisch = [_artikel(f"2026-12-14-{i}") for i in range(5)]
        kandidaten, _, _, _, _ = ff.arbeitsvorrat(
            frisch, self.cfg, PROBETAG, vorlauf_tage=7, erzwinge=True)
        self.assertEqual([], kandidaten, "Erzwingung mit Korpus wäre ein Takt-Bruch")

    def test_faellig_bleibt_faellig_ohne_erzwingung(self):
        art = _artikel(faktencheck=PROBETAG - dt.timedelta(days=200))
        f = ff.faelligkeit(art, self.cfg, PROBETAG)
        self.assertTrue(f["faellig"], "Fixture muss fällig sein")
        kandidaten, _, _, _, _ = ff.arbeitsvorrat(
            [art], self.cfg, PROBETAG, vorlauf_tage=7, erzwinge=False)
        self.assertEqual([art], kandidaten)

    def test_neu_spricht_artikel_mit_faktencheck_aus(self):
        art = _artikel()
        kandidaten, _, _, _, _ = ff.arbeitsvorrat(
            [art], self.cfg, PROBETAG, vorlauf_tage=7, neu=True, erzwinge=False)
        self.assertEqual([], kandidaten)

    def test_erzwingung_deckt_vorlauf_nicht_ab(self):
        """Der Vorlauf bleibt eine eigene Liste – die Rechnung liest beide."""
        art = _artikel()
        f = ff.faelligkeit(art, self.cfg, PROBETAG)
        self.assertFalse(f["faellig"])
        # Wenn der Artikel frisch ist, ist er weder fällig noch im Vorlauf.
        _, vorlauf, _, _, _ = ff.arbeitsvorrat(
            [art], self.cfg, PROBETAG, vorlauf_tage=7, erzwinge=False)
        self.assertEqual([], vorlauf)

    def test_hold_landet_in_eigener_liste(self):
        """Cadence-Holds sind Arbeitsanweisungen, keine Fristangelegenheiten."""
        art = _artikel()
        art["cadence_grund"] = ("faktenfrische: 5fbc934e00d504cf392c (luecke): "
                                "unbelegte Aussage")
        kandidaten, vorlauf, halte, _, _ = ff.arbeitsvorrat(
            [art], self.cfg, PROBETAG, vorlauf_tage=7, halte=True)
        self.assertEqual([], kandidaten, "Hold ist nicht fällig")
        self.assertEqual([art], halte)

    def test_hold_nur_wenn_gefordert(self):
        art = _artikel()
        art["cadence_grund"] = "faktenfrische: abc (luecke): x"
        kandidaten, vorlauf, halte, _, _ = ff.arbeitsvorrat(
            [art], self.cfg, PROBETAG, vorlauf_tage=7, halte=False)
        self.assertEqual([], halte)
        self.assertEqual([], kandidaten)

    def test_anderer_cadence_grund_ist_kein_faktenfrische_hold(self):
        art = _artikel()
        art["cadence_grund"] = "publish-gate: Textverständnis-Gate nicht bestanden"
        _, _, halte, _, _ = ff.arbeitsvorrat(
            [art], self.cfg, PROBETAG, vorlauf_tage=7, halte=True)
        self.assertEqual([], halte)

    def test_holdquote_ist_begrenzt(self):
        quelle = (ROOT / "scripts" / "faktenfrische.py").read_text(encoding="utf-8")
        self.assertIn("HALT_QUOTE = 5", quelle)
        self.assertIn("halt_auswahl = sorted(halt_kandidaten, key=halt_alter)[:HALT_QUOTE]",
                      quelle)

    def test_holdquote_nimmt_die_aeltesten_holds(self):
        """Eine begrenzte Quote muss dort ansetzen, wo der Schaden längst läuft.

        Die Fundstelle `cadence_demoted` ist die Zeit, seit der die Publikation
        blockiert ist. Der HALT_QUOTE holt zuerst den, der am längsten weg ist.
        """
        alt = _artikel("2026-12-14-alt")
        alt["fm"] = "title: x\ndraft: true\ncadence_demoted: 2026-11-27T14:57:01Z"
        alt["cadence_grund"] = "faktenfrische: abc (luecke): x"
        jung = _artikel("2026-12-14-jung")
        jung["fm"] = "title: y\ndraft: true\ncadence_demoted: 2026-12-11T00:11:42Z"
        jung["cadence_grund"] = "faktenfrische: def (luecke): y"
        ohne = _artikel("2026-12-14-ohne")
        ohne["cadence_grund"] = "faktenfrische: ghi (luecke): z"
        reihenfolge = sorted([alt, jung, ohne], key=ff.halt_alter)
        self.assertEqual([alt, jung, ohne], reihenfolge)
        _, _, halte, _, _ = ff.arbeitsvorrat(
            [jung, alt], self.cfg, PROBETAG, vorlauf_tage=7, halte=True)
        self.assertEqual([alt, jung], sorted(halte, key=ff.halt_alter))

    def test_selftest_des_heilers_bleibt_gruen(self):
        import subprocess

        r = subprocess.run([sys.executable, str(ROOT / "scripts" / "faktenfrische.py"),
                            "--selftest"], capture_output=True, text=True,
                           cwd=str(ROOT), timeout=300)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("47/47", r.stdout)


if __name__ == "__main__":
    unittest.main()
