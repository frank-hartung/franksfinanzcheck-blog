#!/usr/bin/env python3
"""Reifegrad-Bericht für den Abschluss (#1028, §5.2) – ohne Eile.

Dieses Werkzeug behauptet nichts und füllt nichts aus. Es beantwortet nur die
Frage: „Was fehlt noch, damit die Freigabe nach §5.2 tatsächlich möglich ist?"

Es prüft die Artefakte, nicht die Wahrheit ihrer Inhalte:

  1. Systemregister vorhanden und gate-clean,
  2. schriftliche Auskunft je eingesetztem System (§1) – offen/angefragt/erhalten,
  3. Live-Abnahme-Dokument vorhanden,
  4. Freigabe-Erklärung vorhanden und an den Bündel-Hash gebunden,
  5. Belegmanifest vorhanden und konsistent (siehe ki_manifest_pruefung).

Exit 0 = alle Voraussetzungen erfüllt (das heißt: der formale Abschluss ist
möglich). Exit 1 = noch offen, mit Auflistung. Exit 2 = Werkzeugfehler.
Kein Exit-Code ersetzt die Entscheidung des Betreibers.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ki_frist_freigabe import buendel_sha256  # noqa: E402
from ki_manifest_pruefung import pruefen as manifest_pruefen  # noqa: E402
from ki_systemregister import REGISTER, prüfen as register_pruefen  # noqa: E402

BELEG_ORDNER = "docs/ki-vo-abschluss"
MAX_DAUER_TAGE = 30


@dataclass
class Zeile:
    voraussetzung: str
    erledigt: bool
    befund: str
    naechster_schritt: str = ""


def _registerpfad(root: Path) -> Path:
    """Register im geprüften Stamm – im Repo ist das `data/ki_systeme.yaml`."""
    return Path(root) / "data" / "ki_systeme.yaml"


def _register(root: Path) -> tuple[bool, str]:
    funde, kz = register_pruefen(_registerpfad(root))
    if funde:
        return False, f"{len(funde)} Befund(e), z. B. {funde[0]['text'][:90]}"
    systeme = (kz or {}).get("systeme") or 0
    return True, f"{systeme} Einträge, 0 Befund"


def _auskunft(root: Path) -> tuple[bool, str]:
    try:
        import yaml  # noqa: PLC0415
        daten = yaml.safe_load(_registerpfad(root).read_text(encoding="utf-8")) or {}
    except Exception:  # noqa: BLE001
        return False, "Register nicht lesbar"
    offen: list[str] = []
    ohne_anfrage: list[str] = []
    for system in daten.get("systeme") or []:
        if str(system.get("einsatz")).lower() != "ja":
            continue
        # Kein generatives Modell (deterministischer Renderer) und keine
        # ausgelieferte Cloud-Ressource: hier ist keine Anbieterauskunft nach
        # §1 fällig – das beschreibt die Betreiber-Entscheidung vom 15.12.2026.
        ident = f"{system.get('id') or ''} {system.get('produkt') or ''}".lower()
        if (str(system.get("ki_generativ") or "").lower() == "nein"
                or "piper" in ident):
            ohne_anfrage.append(str(system.get("id") or system.get("produkt")))
            continue
        stand = str(system.get("anbieterauskunft") or "offen")
        if stand in ("offen", "angefragt"):
            offen.append(str(system.get("id") or system.get("produkt")))
    if not offen:
        return True, "alle einschlägigen Systeme belegt"
    txt = f"{len(offen)} ohne schriftliche Auskunft: {', '.join(offen)}"
    if ohne_anfrage:
        txt += f" (ohne Anbieterfrage: {', '.join(ohne_anfrage)})"
    return False, txt


def _live(root: Path) -> tuple[bool, str]:
    pfad = root / BELEG_ORDNER / "live.md"
    if not pfad.is_file() or pfad.stat().st_size == 0:
        return False, "live.md fehlt noch"
    return True, f"{pfad.name} ({pfad.stat().st_size} Bytes)"


def _freigabe(root: Path, manifest: dict | None) -> tuple[bool, str]:
    pfad = root / BELEG_ORDNER / "freigabe.md"
    if not pfad.is_file():
        return False, "freigabe.md fehlt noch – sie ist der Ort der Unterschrift"
    text = pfad.read_text(encoding="utf-8", errors="replace")
    if manifest is None:
        return False, "freigabe.md vorhanden, aber Manifest fehlt (Hash noch nicht bestimmbar)"
    digest = buendel_sha256(manifest)
    treffer = [digest in text, "frank-hartung" in text,
               re.search(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z", text) is not None]
    if all(treffer):
        return True, f"an Bündel-Hash {digest[:12]}… gebunden"
    fehlend = [name for name, ok in zip(("Bündel-Hash", "Konto", "UTC-Zeitpunkt"), treffer)
               if not ok]
    return False, f"freigabe.md unvollständig: {', '.join(fehlend)}"


def _manifest(root: Path) -> tuple[bool, str, dict | None]:
    pfad = root / BELEG_ORDNER / "abschluss.json"
    if not pfad.is_file():
        return False, "abschluss.json fehlt (erst nach Live-Abnahme und Freigabe anlegen)", None
    zeilen, daten = manifest_pruefen(pfad, root)
    offen = [z for z in zeilen if not z.ok]
    if daten is None:
        return False, "abschluss.json nicht lesbar", None
    if offen:
        return False, f"{len(offen)} Befund(e), z. B. {offen[0].titel}"
    return True, "konsistent (Hashes, Größe, Reihenfolge, Bündelbindung)", daten


def _protokoll(root: Path) -> tuple[bool, str]:
    ordner = root / BELEG_ORDNER
    dateien = sorted(ordner.glob("laufprotokoll-*.jsonl")) if ordner.is_dir() else []
    if not dateien:
        return False, "kein Snapshot des Angebotsprotokolls"
    return True, f"{len(dateien)} Datei(en), z. B. {dateien[-1].name}"


def bericht(root: Path) -> list[Zeile]:
    register_ok, register_txt = _register(root)
    auskunft_ok, auskunft_txt = _auskunft(root)
    live_ok, live_txt = _live(root)
    manifest_ok, manifest_txt, manifest = _manifest(root)
    freigabe_ok, freigabe_txt = _freigabe(root, manifest)
    protokoll_ok, protokoll_txt = _protokoll(root)
    return [
        Zeile("Systemregister (§1)", register_ok, register_txt,
              "python3 scripts/ki_systemregister.py --gate"),
        Zeile("Schriftliche Anbieterauskunft je System (§1)", auskunft_ok,
              auskunft_txt, "Briefe versenden, Antworten eintragen"),
        Zeile("Live-Abnahme-Dokument (§4)", live_ok, live_txt,
              "ki_live_abnahme.py ausführen, live.md schreiben"),
        Zeile("Laufprotokoll-Snapshot (§5.1)", protokoll_ok, protokoll_txt,
              "ki_angebotsprotokoll.py --snapshot docs/ki-vo-abschluss/laufprotokoll-<fenster>.jsonl"),
        Zeile("Belegmanifest (§5.2)", manifest_ok, manifest_txt,
              "abschluss.json anlegen und prüfen"),
        Zeile("Betreiberfreigabe (§5.2)", freigabe_ok, freigabe_txt,
              "freigabe.md ausfüllen und unterschreiben"),
    ]


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--basis", default=".")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--selbsttest", action="store_true")
    args = parser.parse_args(argv)
    if args.selbsttest:
        return selbsttest()
    zeilen = bericht(Path(args.basis))
    if args.json:
        print(json.dumps([{"voraussetzung": z.voraussetzung, "erledigt": z.erledigt,
                           "befund": z.befund, "naechster_schritt": z.naechster_schritt}
                          for z in zeilen], ensure_ascii=False, indent=2))
    else:
        for z in zeilen:
            markierung = "✅" if z.erledigt else "⬜"
            print(f"{markierung} {z.voraussetzung}: {z.befund}")
            if not z.erledigt and z.naechster_schritt:
                print(f"      → {z.naechster_schritt}")
    offen = [z for z in zeilen if not z.erledigt]
    print(f"\n{len(offen)} von {len(zeilen)} Voraussetzungen offen – "
          "die Freigabe ist noch nicht möglich." if offen else
          "\nAlle Voraussetzungen erfüllt: die Freigabe kann gebunden werden.")
    return 1 if offen else 0


def selbsttest() -> int:
    """Jede Vorbedingung muss an einer künstlichen Fassung anschlagen."""
    import tempfile

    fehler: list[str] = []

    def register(stand: str) -> Path:
        tmp = Path(tempfile.mkdtemp(prefix="ki_roestung_"))
        (tmp / "data").mkdir(parents=True, exist_ok=True)
        (tmp / "data" / "ki_systeme.yaml").write_text(
            "systeme:\n  - id: x\n    anbieter: A\n    produkt: P\n"
            "    zweck: text\n    rolle: anbieter\n    einsatz: ja\n"
            f"    anbieterauskunft: {stand}\n"
            "    in_verkehr_gebracht_am: unbekannt\n",
            encoding="utf-8")
        return tmp

    # Auskunftsstand: offen vs. belegt
    tmp = register("offen")
    ok, txt = _auskunft(tmp)
    if ok or "x" not in txt:
        fehler.append("offene Auskunft wird nicht benannt")
    tmp = register("bestaetigt")
    ok, txt = _auskunft(tmp)
    if not ok:
        fehler.append("belegte Auskunft wird nicht als erfüllt gemeldet")

    # Live-Dokument
    tmp = Path(tempfile.mkdtemp(prefix="ki_roestung_"))
    if _live(tmp)[0]:
        fehler.append("fehlendes live.md wird als erfüllt gemeldet")
    (tmp / "docs" / "ki-vo-abschluss").mkdir(parents=True)
    (tmp / "docs" / "ki-vo-abschluss" / "live.md").write_text("live", encoding="utf-8")
    if not _live(tmp)[0]:
        fehler.append("vorhandenes live.md wird nicht erkannt")

    # Manifest und Freigabe
    tmp2 = Path(tempfile.mkdtemp(prefix="ki_roestung_"))
    (tmp2 / "docs" / "ki-vo-abschluss").mkdir(parents=True)
    ok, txt, daten = _manifest(tmp2)
    if ok or daten is not None or "fehlt" not in txt:
        fehler.append("fehlendes Manifest wird nicht als offen gemeldet")
    if _freigabe(tmp2, None)[0]:
        fehler.append("fehlende Freigabe wird als erfüllt gemeldet")

    # Exit-Code bei unvollständigem Zustand
    tmp3 = Path(tempfile.mkdtemp(prefix="ki_roestung_"))
    if bericht(tmp3) and all(z.erledigt for z in bericht(tmp3)):
        fehler.append("unvollständiger Zustand liefert Exit 0")

    if fehler:
        for text in fehler:
            print(f"❌ Selbsttest: {text}")
        return 2
    print("✅ Reifegrad-Bericht: Register, Auskunftsstand, Live-Abnahme, "
          "Protokoll, Manifest und Freigabe werden getrennt und ehrlich "
          "ausgewiesen.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
