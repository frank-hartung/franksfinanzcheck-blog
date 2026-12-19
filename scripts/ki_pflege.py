#!/usr/bin/env python3
"""Ein Befehl für die laufende Pflege der KI-Kennzeichnung (#1028).

Zweck: Aus „viele Einzelprüfungen" ein einziger, reproduzierbarer Lauf wird –
für den Fall, dass der Betrieb nicht von Spezialisten gepflegt wird. Der Lauf
schreibt einen datierten Bericht und ändert **keine** Freigaben, keine
Registerzeilen und keine Nachweise; er liest nur und protokolliert.

Bestandteile des Berichts:

  · Zeitstempel und Repo-Stand,
  · Systemregister-Gate (Vollständigkeit gegen den Code, Modelldrift),
  · Angebotsprotokoll (Struktur, Anbieter-Zuordnung zum Register),
  · Manifest-Gegenprobe, falls ein Manifest vorliegt,
  · offene Auskunftsstände (informativ, kein Mangel im Betrieb),
  · Liste der nächsten Handgriffe.

Exit 0 = technisch sauber (Register + Protokoll + ggf. Manifest). Die
Auskunfts- und Freigabefragen blockieren den Lauf bewusst nicht: Sie sind
kein Betriebsdefekt, sondern ein offener Rechtsvorgang.

Nutzung:
    python3 scripts/ki_pflege.py
    python3 scripts/ki_pflege.py --json
    python3 scripts/ki_pflege.py --ausgabe docs/ki-vo-abschluss/pflege-2026-12.md
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ki_angebotsprotokoll import pruefe as protokoll_pruefen  # noqa: E402
from ki_manifest_pruefung import pruefen as manifest_pruefen  # noqa: E402
from ki_systemregister import REGISTER, prüfen as register_pruefen  # noqa: E402

BELEG_ORDNER = "docs/ki-vo-abschluss"
PROTOKOLL = "data/ki_angebotsprotokoll.jsonl"


@dataclass
class Befund:
    name: str
    ok: bool
    text: str
    detail: list[str] = field(default_factory=list)


def _register(root: Path) -> Befund:
    pfad = root / "data" / "ki_systeme.yaml"
    funde, kz = register_pruefen(pfad)
    if not pfad.is_file():
        return Befund("Systemregister", False, f"{pfad.name} fehlt")
    if funde:
        return Befund("Systemregister", False,
                      f"{len(funde)} Befund(e): {funde[0]['text'][:110]}")
    systeme = (kz or {}).get("systeme") or 0
    return Befund("Systemregister", True,
                  f"{systeme} Einträge, Vollständigkeit gegen den Code geprüft")


def _protokoll(root: Path) -> Befund:
    pfad = root / PROTOKOLL
    if not pfad.is_file():
        return Befund("Angebotsprotokoll", True,
                      "keine Einträge (noch kein Anbieterlauf aufgezeichnet)")
    funde, kz = protokoll_pruefen(pfad)
    if funde:
        return Befund("Angebotsprotokoll", False,
                      f"{len(funde)} Befund(e): {funde[0]['text'][:110]}")
    return Befund("Angebotsprotokoll", True,
                  f"{kz.get('eintraege', 0)} Einträge, nur Hashes und Längen")


def _manifest(root: Path) -> Befund | None:
    pfad = root / BELEG_ORDNER / "abschluss.json"
    if not pfad.is_file():
        return None
    zeilen, _ = manifest_pruefen(pfad, root)
    offen = [z for z in zeilen if not z.ok]
    if offen:
        return Befund("Belegmanifest", False,
                      f"{len(offen)} Befund(e): {offen[0].titel}")
    return Befund("Belegmanifest", True, "konsistent (Hashes, Größe, Reihenfolge)")


def _stand(root: Path) -> list[str]:
    """Informative Zeilen: offene Auskünfte und offene Manifest-Positionen."""
    try:
        import yaml  # noqa: PLC0415
        pfad = root / "data" / "ki_systeme.yaml"
        daten = yaml.safe_load(pfad.read_text(encoding="utf-8")) or {}
    except Exception:  # noqa: BLE001
        return []
    offen: list[str] = []
    ohne: list[str] = []
    for system in daten.get("systeme") or []:
        if str(system.get("einsatz")).lower() != "ja":
            continue
        ident = f"{system.get('id') or ''} {system.get('produkt') or ''}".lower()
        if str(system.get("ki_generativ") or "").lower() == "nein" or "piper" in ident:
            ohne.append(str(system.get("id") or system.get("produkt")))
            continue  # keine Anbieterauskunft nach §1 fällig
        if str(system.get("anbieterauskunft") or "") in ("offen", "angefragt"):
            offen.append(str(system.get("id") or system.get("produkt")))
    if offen:
        txt = f"{len(offen)} Systeme mit offenem/angefragtem Auskunftsstand: " + ", ".join(offen)
        if ohne:
            txt += f" (ohne Anbieterfrage: {', '.join(ohne)})"
        return [txt]
    if ohne:
        return [f"Keine ausstehende Anbieterauskunft; ohne Anbieterfrage: {', '.join(ohne)}"]
    return ["Alle eingesetzten Systeme haben einen dokumentierten Auskunftsstand"]


def bericht(root: Path, *, zeitpunkt: str | None = None) -> tuple[list[Befund], str]:
    jetzt = zeitpunkt or dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    befunde = [_register(root), _protokoll(root)]
    manifest = _manifest(root)
    if manifest:
        befunde.append(manifest)
    zeilen = [f"# KI-Pflegebericht – {jetzt}", "",
              f"Repository: `{root}`", "",
              "| Prüfung | Ergebnis | Befund |", "|---|---|---|"]
    for b in befunde:
        zeilen.append(f"| {b.name} | {'✅' if b.ok else '❌'} | {b.text} |")
    zeilen += ["", "## Offener Stand (informativ, kein Betriebsdefekt)", ""]
    for text in _stand(root) or ["Register nicht lesbar"]:
        zeilen.append(f"- {text}")
    zeilen += ["", "Der Bericht ändert keine Dateien außer sich selbst. Freigabe, "
                   "Anbieterauskünfte und Live-Abnahme bleiben gesonderte Schritte "
                   "(docs/KI-TRANSPARENZ-ABNAHME.md §4/§5).", ""]
    return befunde, "\n".join(zeilen)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--basis", default=".")
    parser.add_argument("--ausgabe", default=None,
                        help="Pfad für den Bericht (Standard: Pflegebericht im "
                             "Belegordner mit Zeitstempel)")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--selbsttest", action="store_true")
    args = parser.parse_args(argv)

    if args.selbsttest:
        return selbsttest()
    root = Path(args.basis).resolve()
    befunde, text = bericht(root)
    if args.json:
        print(json.dumps([{"pruefung": b.name, "ok": b.ok, "befunde": b.text}
                          for b in befunde], ensure_ascii=False, indent=2))
    else:
        print(text)
        pfad = Path(args.ausgabe) if args.ausgabe else (
            root / BELEG_ORDNER / f"pflege-{dt.datetime.now(dt.timezone.utc):%Y-%m-%d}.md")
        try:
            pfad.parent.mkdir(parents=True, exist_ok=True)
            pfad.write_text(text, encoding="utf-8")
            print(f"Bericht geschrieben: {pfad}")
        except OSError as exc:
            print(f"⚠ Bericht nicht geschrieben: {type(exc).__name__}: {exc}",
                  file=sys.stderr)
    return 0 if all(b.ok for b in befunde) else 1


def selbsttest() -> int:
    """Der Bericht muss einen künstlich defekten Zustand erkennen."""
    import tempfile

    fehler: list[str] = []
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        befunde, text = bericht(root)
        if all(b.ok for b in befunde):
            fehler.append("defekter Zustand wird als sauber gemeldet")
        if "KI-Pflegebericht" not in text:
            fehler.append("Bericht fehlt die Kopfzeile")

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "data").mkdir(parents=True)
        (root / "data" / "ki_systeme.yaml").write_text(
            "systeme:\n  - id: x\n    anbieter: A\n    produkt: P\n"
            "    zweck: text\n    rolle: anbieter\n    einsatz: ja\n"
            "    anbieterauskunft: offen\n    in_verkehr_gebracht_am: unbekannt\n",
            encoding="utf-8")
        befunde, _ = bericht(root)
        if befunde[0].ok:
            fehler.append("defektes Register wird als ok gemeldet")

    if fehler:
        for text in fehler:
            print(f"❌ Selbsttest: {text}")
        return 2
    print("✅ Pflegebericht: Register, Protokoll und Manifest werden geprüft "
          "und datiert protokolliert, ohne Freigaben zu verändern.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
