#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Kanalmatrix-Wache – sind die kuratierten RSS-Kanäle noch lebend?

WARUM (14.12.2026, Dauerheilung der Kanalmatrix-Reparaturen des
Übergabe-PR #1471):
---------------------------------------------------------------------------
Die Kanalmatrix in `data/agent_reach/faktenfrische.yaml` ist die Quelle
der Bestands-Recherche. Ein Feed, der nicht mehr antwortet, senkt die
Fundstelle-Zahl still – der Lauf meldet `treffer: 0`, aber erst wenn
ALLE Kanäle tot sind, wird ein Exit 3 ausgelöst. Zwei Kanäle
(Destatis, Bundesbank) waren am 14.12.2026 mit HTTP 404 erledigt,
weil ihre Adressen umgezogen waren; niemand hat es bemerkt, weil die
anderen Kanäle weiterliefen.

Diese Wache misst jeden kurierten Feed einzeln und spricht die
Fehlerklasse aus:

    ok        HTTP 2xx mit nicht-leerem Dokument
    tot       HTTP 404/410 – der Feed ist erledigt und muss ersetzt werden
    stoerung  Timeout, Verbindungsfehler, 5xx, leeres Dokument –
              transient oder blockiert; das ist eine Warnung, kein
              „tot", damit ein kurzer Netzfehler den Wochenlauf nicht
              rot macht (ungleprüft ist dann nicht sauber, aber auch
              nicht tot).

EXIT: 0 alle Kanäle lebend oder nur gestört · 1 mindestens ein Feed tot
      · 2 Werkzeugfehler (Konfiguration nicht lesbar)

Aufruf:
    python3 scripts/kanalmatrix_wache.py            # menschenlesbar
    python3 scripts/kanalmatrix_wache.py --json     # maschinenlesbar
    python3 scripts/kanalmatrix_wache.py --selftest # ohne Netz
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional, Sequence, Tuple

import yaml

try:  # Import als Skript (Workflow) oder als Paket (Tests)
    from github_kommando import annotation as _kommando_annotation
except ImportError:  # pragma: no cover – hängt an der Aufrufart
    from scripts.github_kommando import annotation as _kommando_annotation

ROOT = Path(__file__).resolve().parent.parent
KONFIG_PFAD = ROOT / "data" / "agent_reach" / "faktenfrische.yaml"
USER_AGENT = "franksfinanzcheck-kanalmatrix-wache/1.0"
MAX_KOERPER = 1024 * 1024          # 1 MB genügen für „da ist etwas"
PAUSEN = (2.0, 8.0)                # Rückoff zwischen den Versuchen


@dataclass(frozen=True)
class Kanal:
    welt: str
    name: str
    url: str


@dataclass(frozen=True)
class Messung:
    kanal: Kanal
    status: str      # ok | tot | stoerung
    detail: str


class Stoerung(RuntimeError):
    """Die Konfiguration ist nicht lesbar – nicht: die Kanäle sind sauber."""


def lese_konfiguration(pfad: Path = KONFIG_PFAD) -> List[Kanal]:
    """Alle kuratierten RSS-Kanäle in Lesereihenfolge, ohne Duplikate."""
    try:
        daten = yaml.safe_load(pfad.read_text(encoding="utf-8"))
    except OSError as fehler:
        raise Stoerung(f"{pfad}: nicht lesbar ({fehler})") from fehler
    except yaml.YAMLError as fehler:
        raise Stoerung(f"{pfad}: kein gültiges YAML ({fehler})") from fehler
    if not isinstance(daten, dict):
        raise Stoerung(f"{pfad}: kein Mapping – Kanalmatrix unbrauchbar")

    kanaele: List[Kanal] = []
    gesehen = set()
    welten = daten.get("themenwelten") or {}
    if not isinstance(welten, dict):
        raise Stoerung(f"{pfad}: `themenwelten` ist kein Mapping")
    for welt, eintrag in welten.items():
        for feed in (eintrag or {}).get("rss") or []:
            kanal = _kanal(str(welt), feed)
            if kanal.url not in gesehen:
                gesehen.add(kanal.url)
                kanaele.append(kanal)
    standard = (daten.get("standard") or {}).get("rss") or []
    for feed in standard:
        kanal = _kanal("standard", feed)
        if kanal.url not in gesehen:
            gesehen.add(kanal.url)
            kanaele.append(kanal)
    if not kanaele:
        raise Stoerung(f"{pfad}: keine RSS-Kanäle konfiguriert")
    return kanaele


def _kanal(welt: str, feed: object) -> Kanal:
    if not isinstance(feed, dict):
        raise Stoerung(f"{KONFIG_PFAD}: RSS-Eintrag ohne Mapping in `{welt}`")
    url = str(feed.get("url") or "").strip()
    if not url:
        raise Stoerung(f"{KONFIG_PFAD}: RSS-Eintrag ohne `url` in `{welt}`")
    return Kanal(welt=welt, name=str(feed.get("name") or url), url=url)


def klassifiziere(statuscode: Optional[int], koerper: bytes) -> Tuple[str, str]:
    """Reine Entscheidung – schlägt in Tests und im selbsttest ohne Netz."""
    if statuscode is None:
        return "stoerung", "keine Antwort"
    if statuscode in (404, 410):
        return "tot", f"HTTP {statuscode}"
    if not (200 <= statuscode < 300):
        return "stoerung", f"HTTP {statuscode}"
    if not koerper.strip():
        return "stoerung", "leere Antwort"
    return "ok", f"HTTP {statuscode}"


def _abruf(url: str, timeout: float) -> Tuple[Optional[int], bytes, str]:
    """Ein GET; liefert (Statuscode, Körper, Fehlerdetail)."""
    anfrage = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "application/rss+xml, application/xml, text/xml, */*",
            "Accept-Language": "de,en;q=0.7",
        },
        method="GET",
    )
    try:
        with urllib.request.urlopen(anfrage, timeout=timeout) as antwort:
            return antwort.status, antwort.read(MAX_KOERPER), ""
    except urllib.error.HTTPError as fehler:
        # HTTPError ist auch eine Antwort: Körper kann die Diagnose tragen.
        try:
            koerper = fehler.read(MAX_KOERPER)
        except Exception:  # noqa: BLE001 – Fehlerbehandlung hier ist reine Diagnose
            koerper = b""
        return fehler.code, koerper, f"HTTP {fehler.code}"
    except (urllib.error.URLError, TimeoutError, OSError) as fehler:
        return None, b"", str(getattr(fehler, "reason", fehler))


def messe(kanal: Kanal, timeout: float = 20.0, versuche: int = 3) -> Messung:
    """Feed mit kurzem Rückoff messen; der letzte Versuch entscheidet."""
    statuscode: Optional[int] = None
    koerper = b""
    detail = "keine Antwort"
    for nummer in range(max(1, versuche)):
        if nummer:
            time.sleep(PAUSEN[min(nummer - 1, len(PAUSEN) - 1)])
        statuscode, koerper, detail = _abruf(kanal.url, timeout)
        if statuscode is not None and 200 <= statuscode < 300 and koerper.strip():
            break
    status, detail = klassifiziere(statuscode, koerper)
    return Messung(kanal=kanal, status=status, detail=detail)


def run_selftest() -> List[str]:
    """Gegenproben ohne Netz – die Klassifizierung muss trennen."""
    fehler: List[str] = []
    faelle = [
        ((404, b""), "tot"),
        ((410, b""), "tot"),
        ((200, b"<rss/>"), "ok"),
        ((200, b"   "), "stoerung"),
        ((503, b""), "stoerung"),
        ((None, b""), "stoerung"),
    ]
    for (code, koerper), erwartet in faelle:
        if klassifiziere(code, koerper)[0] != erwartet:
            fehler.append(f"klassifiziere({code}) → {klassifiziere(code, koerper)[0]}, "
                          f"erwartet {erwartet}")
    if [k.url for k in lese_konfiguration()] == []:
        fehler.append("die echte Kanalmatrix liefert keine Kanäle")
    return fehler


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Lebendigkeit der Faktenfrische-Kanäle")
    parser.add_argument("--json", action="store_true", help="JSON-Ausgabe")
    parser.add_argument("--selftest", action="store_true", help="Klassifizierung ohne Netz")
    parser.add_argument("--timeout", type=float, default=20.0)
    parser.add_argument("--versuche", type=int, default=3)
    parser.add_argument("--konfig", default=str(KONFIG_PFAD))
    args = parser.parse_args(argv)

    if args.selftest:
        fehler = run_selftest()
        if fehler:
            print("❌ Selbsttest der Kanalmatrix-Wache fehlgeschlagen:", file=sys.stderr)
            for eintrag in fehler:
                print(f"   · {eintrag}", file=sys.stderr)
            return 2
        print("✅ Selbsttest bestanden (6 Klassifizierungsfälle + Konfigurationsleser).")
        return 0

    try:
        kanaele = lese_konfiguration(Path(args.konfig))
    except Stoerung as fehler:
        print(f"❌ Kanalmatrix nicht prüfbar: {fehler}", file=sys.stderr)
        return 2

    messungen = [messe(k, args.timeout, args.versuche) for k in kanaele]
    tot = [m for m in messungen if m.status == "tot"]
    stoerung = [m for m in messungen if m.status == "stoerung"]
    lebend = [m for m in messungen if m.status == "ok"]

    if args.json:
        print(json.dumps({
            "kanale": len(messungen),
            "lebend": len(lebend),
            "tot": [m.kanal.url for m in tot],
            "stoerung": [{"url": m.kanal.url, "detail": m.detail} for m in stoerung],
        }, ensure_ascii=False, indent=2))
    else:
        print(f"Kanalmatrix: {len(messungen)} Kanäle · {len(lebend)} lebend · "
              f"{len(tot)} tot · {len(stoerung)} gestört.")
        for m in tot:
            print(f"   ✖ {m.kanal.name} ({m.kanal.welt}): {m.detail} – {m.kanal.url}")
        for m in stoerung:
            print(f"   ⚠ {m.kanal.name} ({m.kanal.welt}): {m.detail} – {m.kanal.url}")

    for m in tot:
        _kommando_annotation(
            "error",
            f"{m.kanal.name} ({m.kanal.welt}): {m.detail} – Feed erledigt, ersetzen: "
            f"{m.kanal.url}",
            titel="Kanalmatrix: Feed tot",
        )
    for m in stoerung:
        _kommando_annotation(
            "warning",
            f"{m.kanal.name} ({m.kanal.welt}): {m.detail} – {m.kanal.url}",
            titel="Kanalmatrix: Feed gestört",
        )

    if tot:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
