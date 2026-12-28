#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ein Python-Standard für alle Workflows (28.12.2026, #1744).

WARUM DIESE WACHE EXISTIERT
---------------------------
Der Pillow-Pin in `requirements-ci.txt` ist ein selbstgebautes
`cp312`-Wheel. Die Sprach-Qualitäts-Pipeline stellte 3.11 bereit und
scheiterte deshalb bei *jedem* Schedule-Lauf in `pip install
--require-hashes` – Monate, nachdem der Rest des Repos längst auf 3.12
lief. Niemand hatte Drift verboten, also driftete es.

REGEL
-----
Jeder Workflow, der eine Python-Version festlegt, legt **3.12** fest.
Ein anderer Standard braucht einen Eintrag in `AUSNAHMEN` mit Grund –
und selbst dann muss er begründen, warum das gepinnte Wheel dort läuft.
Dynamische Werte (`${{ matrix.… }}`) sind ebenfalls ein Befund: Der
Standard muss im Bestand lesbar sein, nicht errechnet.

Diese Wache ersetzt kein Pinning der Wheel-Artefakte (Phase 1 des
Sanierungsplans); sie verhindert nur, dass Interpreter und Anforderungen
still auseinanderlaufen.
"""
from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WORKFLOWS = ROOT / ".github" / "workflows"

STANDARD = "3.12"
# Datei -> Begründung. Leer ist der Normalfall; Einträge sind die Ausnahme
# und werden im Review sichtbar.
AUSNAHMEN: dict[str, str] = {}

ZEILE = re.compile(r"""py(?:thon-version|thon)\s*:\s*["']?([^"'\s#]+)["']?\s*(?:#.*)?$""")


def versionen_in_workflows() -> dict[str, list[str]]:
    """Dateiname -> festgelegte Python-Versionen (ohne Ausnahmen)."""
    gefunden: dict[str, list[str]] = {}
    for pfad in sorted(WORKFLOWS.glob("*.yml")):
        if pfad.name in AUSNAHMEN:
            continue
        werte: list[str] = []
        for zeile in pfad.read_text(encoding="utf-8").splitlines():
            roh = zeile.strip()
            if roh.startswith("#"):
                continue
            m = ZEILE.search(roh)
            if m and ("python-version" in roh):
                werte.append(m.group(1))
        if werte:
            gefunden[pfad.name] = werte
    return gefunden


class PythonVersionStandardTests(unittest.TestCase):
    def test_jeder_workflow_nutzt_den_standard(self):
        abweichungen = []
        for datei, werte in versionen_in_workflows().items():
            for wert in werte:
                if wert != STANDARD:
                    abweichungen.append(f"{datei}: {wert} (Standard {STANDARD})")
        self.assertEqual(
            [], abweichungen,
            "Python-Version driftet vom Repo-Standard ab (#1744): "
            + "; ".join(abweichungen)
            + " – auf 3.12 vereinheitlichen oder begründete Ausnahme in "
            "AUSNAHMEN dieses Tests eintragen.",
        )

    def test_standard_ist_im_bestand_verankert(self):
        """Gegenprobe: Der Bestand muss den Standard überhaupt nennen,
        sonst misst diese Wache eine leere Menge grün."""
        werte = versionen_in_workflows()
        self.assertGreaterEqual(
            len(werte), 50,
            f"nur {len(werte)} Workflows mit Python-Version gefunden – "
            "Scan defekt oder Workflows umbenannt? (Regex/Dateiendung prüfen)")

    def test_keine_dynamischen_versionen(self):
        dynamisch = []
        for pfad in sorted(WORKFLOWS.glob("*.yml")):
            if pfad.name in AUSNAHMEN:
                continue
            for nr, zeile in enumerate(
                    pfad.read_text(encoding="utf-8").splitlines(), 1):
                if "python-version" in zeile and "${{" in zeile:
                    dynamisch.append(f"{pfad.name}:{nr}")
        self.assertEqual(
            [], dynamisch,
            "Dynamische Python-Version (Matrix/Ausdruck) – der Standard "
            "muss lesbar im Bestand stehen: " + ", ".join(dynamisch))


if __name__ == "__main__":
    unittest.main()
