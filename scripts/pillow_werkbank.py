#!/usr/bin/env python3
"""Pillow-Werkbank: Ist dieser Rechner die Referenz für Bild-Bytes?

WARUM DIESES MODUL EXISTIERT (#1794, 28.12.2026)
-------------------------------------------------
Der Pin ist ein **Plattform-Artefakt**:

    requirements-ci.txt:566
    pillow @ …/pillow-13.0.1-cp312-cp312-linux_x86_64.whl

Er lässt sich auf macOS/Windows nicht installieren. Bis hierher hieß das nur
„lokal geht es nicht" – und weil es nicht ausgesprochen war, wurde lokal
trotzdem gerendert, gemessen und attestiert. Die Folge war zweimal dieselbe
Fehlspur: Die Reproduktionswache meldete „Abweichung", obwohl das Bild zum
CI-Renderer passte (`DEPLOY-BLOCKADE-LIBRAQM-HIGHEND-2026-12-27.md` §8, §11).

**Die Entscheidung.** Pixelgleichheit entsteht nicht durch denselben
Pillow-Quelltext, sondern durch **dieselbe Werkbank**: gleiche FreeType-Fassung,
gleicher JPEG-Encoder, gleiche Plattform. Ein macOS- oder Windows-Wheel wäre
deshalb kein zweiter Pin, sondern eine zweite Werkbank mit eigenen Bytes – und
jede Attestierung von dort wäre eine Falschaussage mit gutem Gewissen. Darum
gibt es genau **eine Referenz** (deklariert im Vertrag, `data/
pillow_schutz_vertrag.json` → `werkbank.referenz`) und einen geprüften Weg für
alles andere:

* `ist_referenz()` misst die Umgebung (Plattform, Architektur, Python,
  Pillow-Fassung, Wheel-Hash) und vergleicht sie mit der Deklaration.
* `verlangen()` ist der Riegel: Wer Bytes **erzeugen oder belegen** will,
  braucht die Referenz. Sonst Exit 2 mit Adresse (`::error::`), kein stiller
  Durchmarsch. Ein ausdrückliches `FF_WERKBANK_ABWEICHEND=1` erlaubt es – und
  protokolliert es als Warnung, damit es nie unbemerkt passiert.
* Lokale Entwicklung bleibt möglich (`requirements-werkbank.txt`): Sie darf
  rendern, was sie will – sie darf nur nicht behaupten, es sei der Bestand.

FAIL-CLOSED: Fehlt die Deklaration im Vertrag, gilt **kein** Rechner als
Referenz. „Nicht deklariert" ist keine Erlaubnis.

AUFRUF
    python3 scripts/pillow_werkbank.py --pruefen    # Bericht, Exit 2 = nicht Referenz
    python3 scripts/pillow_werkbank.py --json       # maschinenlesbar
    python3 scripts/pillow_werkbank.py --selftest   # Schärfe- und Gegenproben
"""
from __future__ import annotations

import json
import os
import platform
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERTRAG_REL = "data/pillow_schutz_vertrag.json"
UEBERSTEUERUNG = "FF_WERKBANK_ABWEICHEND"


def vertrag_lesen(root: Path = ROOT) -> dict:
    """Den Vertrag lesen – fehlt er, ist das ein Werkzeugdefekt (keine Ausrede)."""
    pfad = root / VERTRAG_REL
    daten = json.loads(pfad.read_text(encoding="utf-8"))
    if not isinstance(daten, dict):
        raise ValueError(f"{VERTRAG_REL} ist kein Objekt")
    return daten


def _installiertes_wheel() -> dict:
    """`direct_url.json` der Pillow-Distribution – URL und sha256, wenn vorhanden.

    Nur so ist der Pin prüfbar: Eine `pip install --upgrade pillow`-Fassung
    ohne direkte URL hat keinen Hash und damit keinen Beleg.
    """
    try:
        from importlib.metadata import distribution  # noqa: PLC0415
        dist = distribution("pillow")
    except Exception:  # noqa: BLE001 – Pillow kann fehlen
        return {}
    info: dict = {}
    try:
        roh = dist.read_text("direct_url.json")
    except Exception:  # noqa: BLE001
        roh = None
    if roh:
        try:
            daten = json.loads(roh)
            info["url"] = daten.get("url") or ""
            archiv = daten.get("archive_info") or {}
            hashes = archiv.get("hashes") or {}
            info["sha256"] = hashes.get("sha256") or ""
            # pip schrieb früher `"hash": "sha256=…"` statt `hashes`. Beide
            # Formen lesen – ein Formatwechsel von pip darf den Riegel nicht
            # dichtmachen (sonst wäre die Wache ein Formattest).
            if not info["sha256"]:
                alt = str(archiv.get("hash") or "")
                if alt.startswith("sha256="):
                    info["sha256"] = alt.split("=", 1)[1]
        except ValueError:
            info["url"] = ""
    return info


def umgebung() -> dict:
    """Was ist diese Maschine – gemessen, nicht angenommen."""
    try:
        import PIL  # noqa: PLC0415
        fassung = getattr(PIL, "__version__", "") or None
    except Exception:  # noqa: BLE001
        fassung = None
    wheel = _installiertes_wheel()
    return {
        "sys_platform": sys.platform,
        "machine": (platform.machine() or "").lower(),
        "python": f"{sys.version_info.major}.{sys.version_info.minor}",
        "pillow": fassung,
        "wheel_sha256": wheel.get("sha256") or None,
        "wheel_url": wheel.get("url") or None,
    }


def _vergleiche(ist: dict, soll: dict) -> tuple[list[str], list[str]]:
    """Abweichungen (hart) und Beobachtungen (weich) benennen – mit Ist und Soll.

    Der **Wheel-Hash** ist hart, wenn er hier bekannt ist und abweicht (dann ist
    ein anderes Artefakt installiert). Ist er nicht feststellbar, ist das eine
    Beobachtung: Die Hash-Bindung liegt in `requirements-ci.txt` (jede
    Installationszeile trägt `--hash`), nicht in der Umgebungsabfrage. Ein
    Formatwechsel von pip darf die Kette nicht anhalten – er darf nur auffallen.
    """
    gruende: list[str] = []
    hinweise: list[str] = []
    paare = (
        ("sys_platform", "Plattform"),
        ("machine", "Architektur"),
        ("python", "Python"),
        ("pillow", "Pillow"),
    )
    for schluessel, name in paare:
        erwartet = (soll.get(schluessel) or "").strip()
        if not erwartet:
            continue
        gemessen = (ist.get(schluessel) or "").strip()
        if schluessel == "machine":
            gemessen, erwartet = gemessen.lower(), erwartet.lower()
        if gemessen != erwartet:
            gruende.append(f"{name}: hier {gemessen or 'unbekannt'}, "
                           f"Referenz {erwartet}")
    erwarteter_hash = (soll.get("wheel_sha256") or "").strip()
    if erwarteter_hash:
        gemessen = ist.get("wheel_sha256") or ""
        if not gemessen:
            hinweise.append("Wheel-Hash nicht abfragbar (keine `direct_url.json`) "
                            "– die Bindung liegt in `requirements-ci.txt` "
                            "(`--hash` je Zeile)")
        elif gemessen != erwarteter_hash:
            gruende.append(f"Wheel-Hash: hier {gemessen[:12]}…, "
                           f"Referenz {erwarteter_hash[:12]}…")
    return gruende, hinweise


def pruefe(root: Path = ROOT, ist: dict | None = None) -> dict:
    """Ist diese Umgebung die Referenz-Werkbank? Bericht mit Gründen."""
    ist = dict(ist or umgebung())
    try:
        vertrag = vertrag_lesen(root)
    except (OSError, ValueError) as exc:
        return {"ist_referenz": False, "deklariert": False, "umgebung": ist,
                "referenz": None,
                "gruende": [f"Vertrag nicht lesbar: {exc.__class__.__name__}: {exc}"]}
    werkbank = vertrag.get("werkbank") or {}
    soll = werkbank.get("referenz")
    if not isinstance(soll, dict) or not soll:
        return {"ist_referenz": False, "deklariert": False, "umgebung": ist,
                "referenz": None,
                "gruende": [f"{VERTRAG_REL}: `werkbank.referenz` fehlt – ohne "
                            "Deklaration gilt kein Rechner als Referenz"]}
    gruende, hinweise = _vergleiche(ist, soll)
    return {
        "ist_referenz": not gruende,
        "deklariert": True,
        "umgebung": ist,
        "referenz": soll,
        "begruendung": werkbank.get("begruendung", ""),
        "gruende": gruende,
        "hinweise": hinweise,
    }


def kurz(bericht: dict) -> str:
    """Eine Zeile für Logs: Werkbank und Urteil."""
    u = bericht.get("umgebung") or {}
    kennung = (f"{u.get('sys_platform', '?')}/{u.get('machine', '?')} · "
               f"Python {u.get('python', '?')} · Pillow {u.get('pillow') or 'fehlt'}")
    if bericht.get("ist_referenz"):
        return f"{kennung} (Referenz-Werkbank)"
    return f"{kennung} (nicht die Referenz – {len(bericht.get('gruende') or [])} Abweichung(en))"


def verlangen(aktion: str, root: Path = ROOT) -> int:
    """Riegel: 0 = Referenz (oder ausdrücklich übersteuert), 2 = abgelehnt.

    „Bytes erzeugen" und „Bytes belegen" sind auf einer anderen Werkbank keine
    Aussage über den Bestand, sondern über den Rechner.
    """
    bericht = pruefe(root)
    if bericht["ist_referenz"]:
        print(f"Werkbank: {kurz(bericht)} – {aktion} erlaubt.")
        return 0
    gruende = "; ".join(bericht.get("gruende") or ["nicht deklariert"])
    if os.environ.get(UEBERSTEUERUNG) == "1":
        print(f"::warning title=Werkbank (übersteuert)::{aktion} läuft auf einer "
              f"fremden Werkbank ({gruende}) – das Ergebnis belegt NICHT den "
              f"Bestand. {UEBERSTEUERUNG}=1 war gesetzt.")
        return 0
    print(f"::error title=Werkbank::'{aktion}' ist hier nicht erlaubt: {gruende}. "
          f"Belege und Cover-Bytes entstehen nur auf der Referenz-Werkbank "
          f"({VERTRAG_REL} → werkbank.referenz). Lokal: kein Schreiben, keine "
          f"Attestierung; für einen bewussten Einzelfall {UEBERSTEUERUNG}=1.",
          file=sys.stderr)
    return 2


def selbsttest() -> int:
    """Gegenproben mit erfundenen Umgebungen – ohne Netz, ohne echte Maschine."""
    fehler: list[str] = []
    soll = {"sys_platform": "linux", "machine": "x86_64", "python": "3.12",
            "pillow": "13.0.1", "wheel_sha256": "a" * 64, "wheel_url": "u"}

    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "data").mkdir()

        def schreibe(inhalt: dict) -> None:
            (root / VERTRAG_REL).write_text(json.dumps(inhalt), encoding="utf-8")

        treffer = dict(soll)
        schreibe({"werkbank": {"referenz": soll}})
        bericht = pruefe(root, ist=treffer)
        if not bericht["ist_referenz"]:
            fehler.append(f"exakte Umgebung gilt nicht als Referenz: "
                          f"{bericht['gruende']}")

        anders = dict(soll, sys_platform="darwin", machine="arm64")
        bericht = pruefe(root, ist=anders)
        if bericht["ist_referenz"]:
            fehler.append("macOS/arm64 gilt als Referenz – Plattform wird ignoriert")
        if not any("Plattform" in g for g in bericht["gruende"]):
            fehler.append(f"Plattformabweichung wird nicht benannt: {bericht['gruende']}")

        fremder_hash = dict(soll, wheel_sha256="b" * 64)
        bericht = pruefe(root, ist=fremder_hash)
        if bericht["ist_referenz"] or not any("Wheel-Hash" in g for g in bericht["gruende"]):
            fehler.append("abweichender Wheel-Hash wird nicht als Abweichung benannt")

        ohne_hash = dict(soll, wheel_sha256=None)
        bericht = pruefe(root, ist=ohne_hash)
        if not bericht["ist_referenz"]:
            fehler.append("fehlender Hash (nicht abfragbar) blockiert die "
                          "Referenz – die Hash-Bindung liegt im Lock")
        if not bericht.get("hinweise"):
            fehler.append("nicht abfragbarer Hash erzeugt keine Beobachtung")

        falsche_fassung = dict(soll, pillow="13.0.0")
        bericht = pruefe(root, ist=falsche_fassung)
        if bericht["ist_referenz"]:
            fehler.append("Pillow 13.0.0 gilt als Referenz")

        schreibe({"schema": 1})
        bericht = pruefe(root, ist=dict(soll))
        if bericht["ist_referenz"] or bericht["deklariert"]:
            fehler.append("fehlende Deklaration gilt als Referenz (nicht fail-closed)")

        # 6) Die Übersteuerung ist ein bewusster Einzelfall – sie muss greifen
        #    UND sie muss sich melden (Warnung, nicht stiller Durchmarsch).
        schreibe({"werkbank": {"referenz": soll}})
        alt = os.environ.pop(UEBERSTEUERUNG, None)
        os.environ[UEBERSTEUERUNG] = "1"
        try:
            if verlangen("Selbsttest", root=root) != 0:
                fehler.append("Übersteuerung wird nicht respektiert")
        finally:
            if alt is None:
                os.environ.pop(UEBERSTEUERUNG, None)
            else:
                os.environ[UEBERSTEUERUNG] = alt

    if fehler:
        print(f"🛑 PILLOW-WERKBANK SELBSTTEST: {len(fehler)} Fall/Fälle rot",
              file=sys.stderr)
        for name in fehler:
            print(f"   ✗ {name}", file=sys.stderr)
            print(f"::error title=Pillow-Werkbank (Selbsttest)::{name}", file=sys.stderr)
        return 2
    print("✅ PILLOW-WERKBANK SELBSTTEST: 7 Fälle grün (Referenz, Plattform, "
          "fremder Wheel-Hash, nicht abfragbarer Hash, Fassung, fehlende "
          "Deklaration, Übersteuerung)")
    return 0


def main(argv=None) -> int:
    import argparse  # noqa: PLC0415

    parser = argparse.ArgumentParser(
        description="Ist diese Maschine die Referenz-Werkbank für Bild-Bytes?",
        formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--pruefen", action="store_true",
                        help="Bericht; Exit 2 = keine Referenz-Werkbank")
    parser.add_argument("--json", action="store_true", help="maschinenlesbar")
    parser.add_argument("--selftest", action="store_true",
                        help="Gegenproben der Erkennung")
    parser.add_argument("--root", default=str(ROOT), help="anderer Baum (Tests)")
    args = parser.parse_args(argv)

    if args.selftest:
        return selbsttest()

    bericht = pruefe(Path(args.root))
    if args.json:
        print(json.dumps(bericht, ensure_ascii=False, indent=2))
    else:
        print(f"Werkbank: {kurz(bericht)}")
        for grund in bericht.get("gruende") or []:
            print(f"  · {grund}")
        if bericht.get("begruendung"):
            print(f"  Begründung: {bericht['begruendung']}")
    if args.pruefen and not bericht["ist_referenz"]:
        print("::error title=Werkbank::Diese Maschine ist nicht die Referenz – "
              "hier entstehen keine Belege für den Bestand (Exit 2).",
              file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
