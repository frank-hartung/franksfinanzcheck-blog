#!/usr/bin/env python3
"""Betriebsmodell lesen – die EINE Antwort auf „Wer entscheidet?“ (06.12.2026).

Seit dem Auftrag des Inhabers vom 06.12.2026 läuft der Blog im Modus
`ki-autopilot`: keine menschliche Freigabe, keine Bestätigungen, keine
Aufgaben-Tickets an Menschen. Die SSOT ist `data/betriebsmodell.yaml`.

Alle Skripte fragen den Modus hier ab, statt ihn einzeln zu codieren:

    import betriebsmodell as bm
    if bm.autopilot_aktiv(): ...
    bm.entscheider()            # "KI-Autopilot" – Name im Ledger
    bm.menschliche_tickets()    # False im Autopilot-Betrieb

Fehlerverhalten (bewusst): Ist die SSOT nicht lesbar, gilt der strengere
Altmodus `herausgeber-freigabe`. Eine kaputte Datei darf nie still
Entscheidungen an die Maschine übertragen. Der Fehler wird gemeldet,
nicht verschluckt.

CLI:
    python3 scripts/betriebsmodell.py --status          # Klartext
    python3 scripts/betriebsmodell.py --modus           # nur der Modus
    python3 scripts/betriebsmodell.py --tickets-erlaubt # Exit 0 = ja, 1 = nein
    python3 scripts/betriebsmodell.py --selftest
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SSOT = ROOT / "data" / "betriebsmodell.yaml"

AUTOPILOT = "ki-autopilot"
ALTMODUS = "herausgeber-freigabe"
MODI = (AUTOPILOT, ALTMODUS)
STANDARD_ENTSCHEIDER = "KI-Autopilot"


class BetriebsmodellFehler(RuntimeError):
    """SSOT fehlt oder ist ungültig (Werkzeugfehler, nie stilles Grün)."""


def lade(pfad: Path | str = SSOT) -> dict:
    """SSOT lesen und validieren. Wirft BetriebsmodellFehler."""
    try:
        import yaml  # noqa: PLC0415 – Standardbibliothek reicht für den Rest
    except ImportError as exc:  # pragma: no cover – CI installiert PyYAML
        raise BetriebsmodellFehler("PyYAML fehlt") from exc
    try:
        daten = yaml.safe_load(Path(pfad).read_text(encoding="utf-8")) or {}
    except (OSError, yaml.YAMLError) as exc:
        raise BetriebsmodellFehler(f"{pfad}: nicht lesbar ({exc.__class__.__name__})") from exc
    if not isinstance(daten, dict):
        raise BetriebsmodellFehler(f"{pfad}: kein Mapping")
    if daten.get("modus") not in MODI:
        raise BetriebsmodellFehler(f"{pfad}: modus muss einer von {MODI} sein")
    return daten


def _sicher(pfad: Path | str = SSOT) -> dict:
    try:
        return lade(pfad)
    except BetriebsmodellFehler as exc:
        print(f"⚠ Betriebsmodell: {exc} – es gilt der strengere Altmodus "
              f"`{ALTMODUS}`.", file=sys.stderr)
        return {"modus": ALTMODUS}


def modus(pfad: Path | str = SSOT) -> str:
    return str(_sicher(pfad).get("modus"))


def autopilot_aktiv(pfad: Path | str = SSOT) -> bool:
    return modus(pfad) == AUTOPILOT


def entscheider(pfad: Path | str = SSOT) -> str:
    daten = _sicher(pfad)
    name = str(((daten.get("entscheider") or {}).get("name")) or "").strip()
    return name or STANDARD_ENTSCHEIDER


def menschliche_tickets(pfad: Path | str = SSOT) -> bool:
    """Dürfen Automationen Aufgaben-Tickets an Menschen eröffnen?"""
    daten = _sicher(pfad)
    if daten.get("modus") != AUTOPILOT:
        return True
    meldungen = daten.get("meldungen") or {}
    return bool(meldungen.get("menschliche_tickets", False))


def f4_einstellungen(pfad: Path | str = SSOT) -> dict:
    standard = {"max_befunde_pro_lauf": 30, "wiederholung_nach_tagen": 7,
                # 27.12.2026 (Vorgang WF-AFEB-Nachlauf): Ein Befund, dessen
                # KI-Aufruf am TRANSPORT scheiterte (HTTP 429, „keine
                # verwertbare Antwort“), wird so viele Tage nicht erneut
                # angerufen. Ohne diese Sperre belegte die immer gleiche
                # Kopfzeile der Liste jeden Tag das gesamte Tagesbudget.
                "ausfall_wiederholung_nach_tagen": 2,
                # So viele Transport-Fehlschläge IN FOLGE gelten als Ausfall:
                # Danach stellt der Lauf die KI-Stufe ein, statt das Budget
                # gegen eine tote Leitung zu verbrennen.
                "transport_ausfall_grenze": 5,
                "max_korrekturen_je_befund": 3, "live_zuerst": True,
                # 14.12.2026 (#1536): Holds blockieren die Publikation; ein
                # offener Befund auf einem Cadence-Hold ist dringlicher als
                # jede Verbesserung an einem liveArtikel.
                "holds_zuerst": True}
    roh = _sicher(pfad).get("f4_autopilot") or {}
    if isinstance(roh, dict):
        for k in standard:
            if k in roh:
                standard[k] = roh[k]
    return standard


def status_text(pfad: Path | str = SSOT) -> str:
    daten = _sicher(pfad)
    zeilen = [f"Betriebsmodell: {daten.get('modus')}"]
    if daten.get("modus") == AUTOPILOT:
        zeilen.append(f"  seit: {daten.get('seit')} · Entscheider im Ledger: {entscheider(pfad)}")
        zeilen.append("  menschliche Aufgaben-Tickets: "
                      + ("ja" if menschliche_tickets(pfad) else "nein"))
        for g in daten.get("grundsaetze") or []:
            zeilen.append(f"  · {g}")
    return "\n".join(zeilen)


def selftest() -> int:
    import tempfile  # noqa: PLC0415
    fehler = []
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp) / "b.yaml"
        p.write_text("modus: ki-autopilot\nentscheider:\n  name: KI-Autopilot\n"
                     "meldungen:\n  menschliche_tickets: false\n", encoding="utf-8")
        if not autopilot_aktiv(p):
            fehler.append("Autopilot nicht erkannt")
        if menschliche_tickets(p):
            fehler.append("Tickets trotz Autopilot erlaubt")
        if entscheider(p) != "KI-Autopilot":
            fehler.append("Entscheider falsch")
        p.write_text("modus: unsinn\n", encoding="utf-8")
        if autopilot_aktiv(p) or not menschliche_tickets(p):
            fehler.append("Ungültiger Modus fällt nicht auf den strengen Altmodus zurück")
        p.write_text(": : :\n", encoding="utf-8")
        if autopilot_aktiv(p):
            fehler.append("Kaputte SSOT aktiviert den Autopiloten")
        missing = Path(tmp) / "fehlt.yaml"
        if autopilot_aktiv(missing):
            fehler.append("Fehlende SSOT aktiviert den Autopiloten")
    try:
        lade(SSOT)
    except BetriebsmodellFehler as exc:
        fehler.append(f"Repo-SSOT ungültig: {exc}")
    if fehler:
        for f in fehler:
            print(f"✗ {f}")
        return 1
    print("✅ Betriebsmodell-Selbsttest grün (Autopilot, Rückfall auf Altmodus, Repo-SSOT).")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--status", action="store_true")
    ap.add_argument("--modus", action="store_true")
    ap.add_argument("--tickets-erlaubt", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args(argv)
    if args.selftest:
        return selftest()
    if args.modus:
        print(modus())
        return 0
    if args.tickets_erlaubt:
        erlaubt = menschliche_tickets()
        print("ja" if erlaubt else "nein")
        return 0 if erlaubt else 1
    print(status_text())
    return 0


if __name__ == "__main__":
    sys.exit(main())
