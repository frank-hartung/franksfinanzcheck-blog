#!/usr/bin/env python3
"""Historische Checkliste für KI-Registereinträge (Issue #1028).

Nur die Anzeige der aktuellen `menschlich`-Einträge ist weiterhin verfügbar.
Die frühere Checkbox-Freigabe ist kein Herkunftsnachweis und genügt nicht
für den Fristabschluss. Deshalb sind --abhaken und --freigabe gesperrt.
Maßgeblich ist das Nachweisverfahren in docs/KI-TRANSPARENZ-ABNAHME.md §5.
Eine leere Liste ist weder ein Herkunftsnachweis noch eine Freigabe.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KI_KENNZEICHNUNG = ROOT / "data" / "ki_kennzeichnung.yaml"
PROVENIENZ_STATE = ROOT / "data" / "ki_provenienz_state.json"
FRIST = dt.date(2026, 12, 2)


class WerkzeugFehler(RuntimeError):
    """Messung nicht möglich – nie als Inhaltsbefund ausgeben."""


def _yaml():
    try:
        import yaml  # noqa: PLC0415
    except ImportError as exc:
        raise WerkzeugFehler(f"PyYAML fehlt: {exc}") from exc
    return yaml


def lade_menschlich() -> list[dict]:
    """Aktuelle `menschlich`-Einträge mit Erst-Erwähnung und Fristabstand."""
    try:
        daten = _yaml().safe_load(
            KI_KENNZEICHNUNG.read_text(encoding="utf-8")
        ) or {}
    except FileNotFoundError:
        raise WerkzeugFehler(f"{KI_KENNZEICHNUNG} fehlt")
    menschlich = daten.get("menschlich")
    if not isinstance(menschlich, list):
        raise WerkzeugFehler(f"{KI_KENNZEICHNUNG}: keine gültige `menschlich`-Liste")
    try:
        state = json.loads(PROVENIENZ_STATE.read_text(encoding="utf-8"))
    except FileNotFoundError:
        state = {}
    unklar = state.get("ungeklaert_erstmals") or {}
    heute = dt.date.today()
    eintraege = []
    for slug in menschlich:
        erst = unklar.get(slug)
        erst_datum = dt.date.fromisoformat(erst) if erst else None
        tage_bis_frist = (FRIST - heute).days
        eintraege.append(
            {
                "slug": slug,
                "erstmals_ungeklaert": erst,
                "tage_bis_frist": tage_bis_frist,
            }
        )
    return eintraege



def liste_cmd() -> int:
    eintraege = lade_menschlich()
    print("KI-Register: aktuelle `menschlich`-Einträge (historische Checkliste)")
    print("Eine leere Liste ist kein Herkunftsnachweis und keine Freigabe.")
    print("Fristabschluss: docs/KI-TRANSPARENZ-ABNAHME.md §5.")
    if not eintraege:
        print("Keine Einträge unter `menschlich` im Register.")
    for e in eintraege:
        print(f"- {e['slug']} · erstmals ungeklärt: {e['erstmals_ungeklaert']}")
    return 0


def abhaken_cmd(slug: str) -> int:
    print("::error title=Historische Checkliste::Abhaken ist deaktiviert. "
          "Ein Häkchen belegt weder Herkunft noch redaktionelle Verantwortung. "
          "Siehe docs/KI-TRANSPARENZ-ABNAHME.md §5.")
    return 1


def freigabe_cmd() -> int:
    print("::error title=Keine Freigabe::Die alte Erklärung ist nicht mehr gültig. "
          "Keine Frist allein aufgrund dieser Checkliste abschließen; "
          "siehe docs/KI-TRANSPARENZ-ABNAHME.md §5.")
    return 1


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--liste", action="store_true",
                        help="Aktuelle `menschlich`-Einträge anzeigen (kein Nachweis)")
    parser.add_argument("--abhaken", metavar="SLUG",
                        help="Deaktiviert: alte Checkboxen sind keine Nachweise")
    parser.add_argument("--freigabe", action="store_true",
                        help="Deaktiviert: maßgeblich ist das Nachweisverfahren in §5")
    args = parser.parse_args(argv)

    if not (args.liste or args.abhaken or args.freigabe):
        parser.print_help()
        return 0

    try:
        if args.liste:
            return liste_cmd()
        if args.abhaken:
            return abhaken_cmd(args.abhaken)
        if args.freigabe:
            return freigabe_cmd()
    except WerkzeugFehler as exc:
        print(f"::error title=Freigabe-Liste::{exc}")
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
