#!/usr/bin/env python3
"""Der Rollenkatalog ist ein Gate, kein Dokument (#1365-Nachbar, 24.11.2026).

WARUM DIESE DATEI
=================
Am 23.11.2026 wurde entschieden, die 54 Beiträge ohne Rolle in drei Wellen bis
15.12. zu kuratieren. Am 24.11. lag der Katalog (`data/rollen_katalog.yaml`)
fertig vor und wurde mit einem Befehl eingespielt – 16 Cluster, keine Ausnahmen,
alle sechs Pillars vollständig. Damit ist die *Frist* erledigt, aber die Arbeit
beginnt erst: Ein Katalog, den niemand prüft, verrottet wie jede Liste.

Diese Tests halten drei Zusagen:

  1. Der Katalog ist vollständig und widerspruchsfrei (`rollen_katalog.pruefen`):
     keine Lücke, keine doppelte Rolle, keine Kollision in den ersten 40 Zeichen
     des Titels (R4), kein Entwurf im Katalog (R3).
  2. Die Map trägt den Katalog: Einspielen ist idempotent, die Ausnahmen sind
     abgeschafft, und die Rollenpflicht gilt für alle sechs Pillars.
  3. Ein neuer Beitrag ohne Rolle fällt auf. Das ist der eigentliche Zweck –
     nicht die Zahl 54, sondern dass 55 nicht still passiert.
"""
from __future__ import annotations

import hashlib
import sys
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

import rollen_katalog  # noqa: E402
import yaml  # noqa: E402

MAP = SCRIPTS.parent / "data" / "kannibalisierung_map.yaml"
KATALOG = SCRIPTS.parent / "data" / "rollen_katalog.yaml"


class KatalogTest(unittest.TestCase):
    def test_katalog_ist_widerspruchsfrei(self):
        befunde = rollen_katalog.pruefen(rollen_katalog.katalog_laden())
        self.assertEqual(befunde, [], f"Katalog nicht sauber: {befunde[:5]}")

    def test_jeder_oeffentliche_beitrag_hat_eine_rolle(self):
        posts = rollen_katalog.bestand()
        rollen = rollen_katalog.rollen_in_map()
        ohne = sorted(s for s, p in posts.items() if not p["entwurf"] and s not in rollen)
        self.assertEqual(ohne, [], f"Ohne Rolle: {ohne[:5]}")

    def test_katalog_und_map_stimmen_ueberein(self):
        katalog = rollen_katalog.katalog_laden()
        im_katalog = {b["slug"] for c in katalog["cluster"] for b in c["beitraege"]}
        in_map = rollen_katalog.rollen_in_map()
        self.assertEqual(sorted(im_katalog - in_map), [],
                         "Katalog nennt Beiträge, die die Map nicht kennt")
        posts = rollen_katalog.bestand()
        # R3: Ein dokumentierter Halt ist kein „Entwurf im Katalog“ (HoldTest,
        # Kadenz-Halt 19.12.2026). DIE Regel steht in r3_verstoss() – hier nur
        # ihr Aufruf, keine eigene Fassung (V7).
        self.assertEqual(
            sorted(s for s in im_katalog if rollen_katalog.r3_verstoss(posts[s])), [],
            "Entwürfe im Katalog verletzen R3")


class HoldTest(unittest.TestCase):
    """R3: Ein dokumentiert gehaltener Beitrag ist kein „Entwurf im Katalog“.

    Vorfall 15.12.2026: Der YMYL-Rückhalt setzte drei kuratierten Artikel auf
    `draft: true` (`cadence_grund: ki-autopilot-rueckhalt …`). Der Katalog
    meldete sie als R3, die Pillar-Wiedervorlage als W11 – beide Wachen waren
    falsch, nicht der Bestand: Die Artikel sind bewusst gesperrt und kommen
    über `editorial_review_gate --seal` zurück. Ein stiller `manual`-Entwurf
    bleibt dagegen Befund.
    """

    @staticmethod
    def _post(slug: str, *, entwurf: bool, gehalten: bool) -> dict:
        return {"titel": f"Titel {slug}", "pillar": "versicherungen",
                "entwurf": entwurf, "gehalten": gehalten, "pfad": slug}

    def _katalog(self, *slugs: str) -> dict:
        return {"cluster": [{"id": "K16-versicherungen", "pillar": "versicherungen",
                             "entscheidung": "x",
                             "beitraege": [{"slug": s, "rolle": "Rolle " + s}
                                           for s in slugs]}]}

    def test_gehaltener_beitrag_ist_kein_r3_befund(self):
        posts = {"a-hold": self._post("a-hold", entwurf=True, gehalten=True)}
        self.assertEqual(
            [b for b in rollen_katalog.pruefen(self._katalog("a-hold"), posts=posts)
             if "R3" in b], [],
            "Ein dokumentierter Hold darf nicht als „Entwurf im Katalog“ gelten")

    def test_stiller_entwurf_ist_ein_r3_befund(self):
        posts = {"b-manual": self._post("b-manual", entwurf=True, gehalten=False)}
        befunde = rollen_katalog.pruefen(self._katalog("b-manual"), posts=posts)
        self.assertTrue(any("R3" in b for b in befunde), befunde)

    def test_live_beitrag_ist_kein_r3_befund(self):
        posts = {"c-live": self._post("c-live", entwurf=False, gehalten=False)}
        self.assertEqual(
            [b for b in rollen_katalog.pruefen(self._katalog("c-live"), posts=posts)
             if "R3" in b], [])


class MapAbdeckungTest(unittest.TestCase):
    @staticmethod
    def _map():
        return yaml.safe_load(MAP.read_text(encoding="utf-8")) or {}

    def test_keine_ausnahmen_mehr(self):
        self.assertEqual(self._map()["abdeckung"]["ausnahmen"], [],
                         "Die Ausnahmen vom 23.11. sollten am 24.11. entfallen sein")

    def test_alle_pillars_sind_vollstaendig(self):
        pillars = {p["pillar"] for p in self._map()["abdeckung"]["vollstaendige_pillars"]}
        erwartet = {"internet-dsl", "strom-sparen", "frugalismus",
                    "konto-karten", "mietwagen", "versicherungen"}
        self.assertEqual(pillars, erwartet)

    def test_gas_cluster_gehoeren_zur_strom_abdeckung(self):
        """K1/K2 bedienen `strom-sparen`, obwohl der Katalog sie nicht nennt.

        Wer die Abdeckung nur aus dem Katalog ableitet, macht neun
        Gas-/Heizungsbeiträge sofort rot – beim ersten Einspielen passiert.
        """
        zuordnung = {p["pillar"]: p["cluster"]
                     for p in self._map()["abdeckung"]["vollstaendige_pillars"]}
        self.assertIn("K1-gas-preisgarantie", zuordnung["strom-sparen"])
        self.assertIn("K2-gasrechnung-heizkosten", zuordnung["strom-sparen"])

    def test_einspielen_ist_idempotent(self):
        vorher = hashlib.sha256(MAP.read_bytes()).hexdigest()
        rollen_katalog.uebernehmen(rollen_katalog.katalog_laden())
        nachher = hashlib.sha256(MAP.read_bytes()).hexdigest()
        self.assertEqual(vorher, nachher,
                         "`--uebernehmen` hat die Map verändert, obwohl nichts fehlte")


if __name__ == "__main__":
    unittest.main()
