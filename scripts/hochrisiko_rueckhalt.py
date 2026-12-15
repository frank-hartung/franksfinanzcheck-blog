#!/usr/bin/env python3
"""hochrisiko_rueckhalt.py – den einen gesperrten Live-Artikel zurückhalten statt die ganze Seite.

WARUM ES DIESES SKRIPT GIBT (06.12.2026, Auftrag des Inhabers: 100 % KI-Automatik)
  `deploy.yml` prüft mit `editorial_review_gate.py --published --strict` jeden
  Live-Artikel. Zwei Hochrisiko-Artikel (Versicherungen) haben
  `naechste_pruefung: 2026-12-14`. Ab dem 15.12. hätte E10 („nächster
  Review-Termin ist überfällig") den KOMPLETTEN Deploy gestoppt – bis ein Mensch
  neu prüft und versiegelt. Genau solche Aufgaben soll es im KI-Autopilot nicht
  mehr geben (`data/betriebsmodell.yaml`).

  Die Methodik verspricht Lesern öffentlich: „Das Veröffentlichungs-Gate sperrt
  die Fassung dann automatisch bis zur erneuten Prüfung. Dasselbe gilt bei einem
  überfälligen Review-Termin." Dieses Skript hält dieses Versprechen mit dem
  richtigen Sprengradius: Gesperrt wird der EINE Artikel, nicht die ganze Seite.

VERTRAG (im Selbsttest eingefroren)
  * Greift nur im KI-Autopilot. Im Altmodus `herausgeber-freigabe`: nur Bericht –
    dann stoppt das Gate wie bisher und ein Mensch entscheidet.
  * Greift nur bei LIVE-Artikeln, die das Gate als `blocking` meldet und deren
    Frontmatter lesbar ist (E00 = unbekannter Zustand → Finger weg, das Gate
    stoppt ehrlich).
  * `park_state.hold()`: draft: true + Grund, OHNE cadence_wait – die Automatik
    holt den Artikel nicht von selbst zurück. Body, Quellen und Siegel bleiben
    unverändert; `draft` gehört nicht zum Siegel-Fingerabdruck.
  * Erfindet nie eine Prüfung und verschiebt nie einen Review-Termin.
  * Idempotent: ein zweiter Lauf findet nichts mehr.

AUFRUF
  python3 scripts/hochrisiko_rueckhalt.py            # Bericht, kein Griff
  python3 scripts/hochrisiko_rueckhalt.py --fix      # im Autopilot: zurückhalten
  python3 scripts/hochrisiko_rueckhalt.py --selftest

EXIT
  0 = kein gesperrter Live-Artikel (mehr) · 1 = gesperrte Live-Artikel ohne Griff
  (Bericht oder Altmodus) · 2 = Werkzeugfehler
"""
from __future__ import annotations

import argparse
import datetime as dt
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import park_state  # noqa: E402  (SSOT des Park-/Hold-Zustands)

# SSOT: derselbe Marker liest `park_state.ist_ymyl_hold` – und damit jeder
# Register, der später unterscheiden muss, ob ein Entwurf bewusst gehalten ist.
GRUND_PREFIX = park_state.YMYL_HOLD_MARKER


def _gate():
    import editorial_review_gate  # noqa: PLC0415
    return editorial_review_gate


def grund_text(befund: dict) -> str:
    codes = ", ".join(f"{f.get('code')}: {f.get('detail')}" for f in befund.get("findings", [])[:2])
    return (f"{GRUND_PREFIX} ({dt.date.today().isoformat()}): YMYL-Bestand gesperrt ({codes}) – "
            "automatisch zurückgehalten, Rest des Bestands bleibt live. Zurück live nur mit "
            "gültiger Fachprüfung (editorial_review_gate --seal).")[:400]


def gesperrte_live_artikel(pfade: list[Path] | None = None,
                           heute: dt.date | None = None) -> list[dict]:
    gate = _gate()
    pfade = pfade if pfade is not None else gate.all_post_paths()
    gesperrt = []
    for pfad in pfade:
        if gate._draft_from_path(pfad):  # noqa: SLF001 – dieselbe Lesart wie --published
            continue
        befund = gate.evaluate_path(pfad, today=heute)
        if befund.get("blocking"):
            gesperrt.append(befund)
    return gesperrt


def lesbar(befund: dict) -> bool:
    return not any(f.get("code") == "E00" for f in befund.get("findings", []))


def lauf(*, fix: bool, autopilot: bool, pfade: list[Path] | None = None,
         heute: dt.date | None = None) -> tuple[int, list[str]]:
    import park_state  # noqa: PLC0415
    zeilen: list[str] = []
    gesperrt = gesperrte_live_artikel(pfade, heute)
    if not gesperrt:
        zeilen.append("✅ Hochrisiko-Rückhalt: kein Live-Artikel vom YMYL-Gate gesperrt.")
        return 0, zeilen
    offen = 0
    gehalten: list[str] = []
    for befund in gesperrt:
        slug = befund.get("slug")
        if not lesbar(befund):
            zeilen.append(f"🛑 {slug}: Frontmatter unlesbar (E00) – kein Griff, das Gate entscheidet.")
            offen += 1
            continue
        if not (fix and autopilot):
            grund = "Bericht" if not fix else "Altmodus herausgeber-freigabe"
            zeilen.append(f"⚠ {slug}: gesperrt ({grund}, kein Griff) – "
                          + "; ".join(f.get("code", "?") for f in befund.get("findings", [])))
            offen += 1
            continue
        if park_state.hold(befund["path"], grund_text(befund)):
            zeilen.append(f"⏸ {slug}: automatisch zurückgehalten (draft: true, Siegel unverändert).")
            gehalten.append(slug)
        else:
            zeilen.append(f"🛑 {slug}: park_state.hold() hat nicht geschrieben.")
            offen += 1
    if gehalten:
        # Die Startseite referenziert vier Ratgeber fest. War einer davon
        # gerade die Ursache des Rückhalts, würde `draft: true` den gesamten
        # Hugo-Build abbrechen (Vorfall 15.12.2026: kein Deploy, keine
        # e2e-/Visual-Data-Prüfung). Der Rückhalt repariert die Referenz
        # deshalb selbst, statt den nächsten Gate-Lauf abzuwarten.
        zeilen += startauswahl_reparieren()
    return (1 if offen else 0), zeilen


def startauswahl_reparieren() -> list[str]:
    """Startauswahl-Karten, die auf einen gehaltenen Artikel zeigen, ersetzen."""
    try:
        import startauswahl_wache  # noqa: PLC0415
        proto = startauswahl_wache.heile()
    except Exception as exc:  # noqa: BLE001 – Rückhalt darf nicht am Ersatz sterben
        return [f"⚠ Startauswahl nicht prüfbar: {type(exc).__name__}: {exc}"]
    if not proto:
        return []
    return [f"🧭 Startauswahl: {p}" for p in proto]


# --------------------------------------------------------------------------- Selbsttest
_ARTIKEL = """---
title: "Testartikel Versicherung"
description: "Ein kurzer Test."
author: "Frank Hartung"
draft: false
redaktionelle_pruefung:
  risikoklasse: "hoch"
  status: "freigegeben"
  naechste_pruefung: "2026-12-14"
---

Text, der nicht verändert werden darf.
"""


def selftest() -> int:
    import park_state  # noqa: PLC0415
    fehler: list[str] = []
    gate = _gate()
    with tempfile.TemporaryDirectory() as tmp:
        pfad = Path(tmp) / "2026-08-17-test" / "index.md"
        pfad.parent.mkdir()
        pfad.write_text(_ARTIKEL, encoding="utf-8")
        gesperrt = {"slug": "2026-08-17-test", "path": str(pfad), "blocking": True,
                    "findings": [{"code": "E10", "detail": "nächster Review-Termin ist überfällig"}]}
        original_eval = gate.evaluate_path
        try:
            gate.evaluate_path = lambda p, today=None: dict(gesperrt)  # noqa: E731
            # 1. Altmodus: kein Griff, Exit 1
            rc, _ = lauf(fix=True, autopilot=False, pfade=[pfad])
            if rc != 1 or "draft: false" not in pfad.read_text(encoding="utf-8"):
                fehler.append("Altmodus darf nicht zurückhalten")
            # 2. Bericht ohne --fix: kein Griff
            rc, _ = lauf(fix=False, autopilot=True, pfade=[pfad])
            if rc != 1 or "draft: false" not in pfad.read_text(encoding="utf-8"):
                fehler.append("Bericht ohne --fix darf nicht schreiben")
            # 3. Autopilot + --fix: hold, Body unverändert
            rc, _ = lauf(fix=True, autopilot=True, pfade=[pfad])
            neu = pfad.read_text(encoding="utf-8")
            if rc != 0 or "draft: true" not in neu:
                fehler.append("Autopilot hat nicht zurückgehalten")
            if "Text, der nicht verändert werden darf." not in neu:
                fehler.append("Body wurde verändert")
            if park_state.state_of(neu) != "hold":
                fehler.append(f"Zustand ist nicht hold: {park_state.state_of(neu)}")
            if "cadence_wait" in neu:
                fehler.append("cadence_wait gesetzt – die Automatik würde ihn zurückholen")
            if 'naechste_pruefung: "2026-12-14"' not in neu:
                fehler.append("Review-Termin wurde verschoben")
            # 4. Idempotent: Entwurf wird nicht erneut angefasst
            vorher = pfad.read_text(encoding="utf-8")
            rc, _ = lauf(fix=True, autopilot=True, pfade=[pfad])
            if rc != 0 or pfad.read_text(encoding="utf-8") != vorher:
                fehler.append("zweiter Lauf ist nicht idempotent")
            # 5. E00 (unlesbar): nie anfassen
            pfad.write_text(_ARTIKEL, encoding="utf-8")
            gate.evaluate_path = lambda p, today=None: {  # noqa: E731
                "slug": "x", "path": str(pfad), "blocking": True,
                "findings": [{"code": "E00", "detail": "kaputt"}]}
            rc, _ = lauf(fix=True, autopilot=True, pfade=[pfad])
            if rc != 1 or "draft: false" not in pfad.read_text(encoding="utf-8"):
                fehler.append("unlesbarer Artikel wurde angefasst")
        finally:
            gate.evaluate_path = original_eval
    # 6. Siegel-Fingerabdruck ignoriert draft (sonst bräche hold das Siegel)
    fm_a = {"title": "t", "draft": False, "redaktionelle_pruefung": {"status": "freigegeben"}}
    fm_b = dict(fm_a, draft=True)
    if gate.content_fingerprint(fm_a, "x") != gate.content_fingerprint(fm_b, "x"):
        fehler.append("draft ist Teil des Siegel-Fingerabdrucks – hold würde Siegel brechen")
    if fehler:
        print("🛑 Hochrisiko-Rückhalt-Selbsttest fehlgeschlagen:")
        for f in fehler:
            print("  -", f)
        return 2
    print("✅ Hochrisiko-Rückhalt-Selbsttest grün (Altmodus, Bericht, hold, Idempotenz, E00, Siegel).")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--fix", action="store_true", help="im KI-Autopilot zurückhalten")
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args(argv)
    if args.selftest:
        return selftest()
    try:
        import betriebsmodell  # noqa: PLC0415
        autopilot = betriebsmodell.autopilot_aktiv()
        rc, zeilen = lauf(fix=args.fix, autopilot=autopilot)
    except Exception as exc:  # noqa: BLE001 – Werkzeugfehler ist kein Inhaltsbefund
        print(f"🛑 Hochrisiko-Rückhalt nicht messbar: {type(exc).__name__}: {exc}")
        return 2
    for zeile in zeilen:
        print(zeile)
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
