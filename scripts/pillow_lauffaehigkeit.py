#!/usr/bin/env python3
"""Pillow-Lauffähigkeit: Ist diese Fassung hier überhaupt benutzbar?

WOZU DIESE WACHE DA IST (27.12.2026)
------------------------------------
Am 26.12.2026, 18:09 endete der letzte grüne Deploy. Danach ging zwei Tage
nichts live – und die Ursache war weder ein Inhalt noch eine kaputte Wache,
sondern ein **Artefakt mit einer unerklärten Laufzeit-Abhängigkeit**:

Das Patchwerk-Wheel 13.0.1 war auf einem Rechner mit `libraqm-dev` gebaut
worden (`pillow-patchwerk-freigabe.yml:72`). Pillow linkt dann dynamisch
gegen `libraqm.so.0`. Die PyPI-Wheels bringen RaQM gebündelt mit; dieses
Wheel nicht. Ergebnis in jedem Laufzeit-Job:

    ImportError: libraqm.so.0: cannot open shared object file

Der Fehler trat erst beim **Import** auf, also mitten in der Kette: im Deploy
an Schritt 36 von über 40, nach rund 20 Minuten, als Traceback ohne
`::error::`-Zeile. Im Check-Run stand nur „Process completed with exit code
1" – im selben Werkzeug die Signatur für „Inhaltsbefund".

Diese Wache trennt die beiden Fragen, die vorher vermischt waren:

* `pillow_wache.py` fragt: **ist diese Fassung sicher?** (Härtung, Pin,
  Vertrag, P1–P6)
* `pillow_lauffaehigkeit.py` fragt: **läuft diese Fassung hier?** (Import,
  Codecs, Schrift, gebündelte Bibliotheken)

Sie meldet fehlende Shared Libraries mit Paketnamen und Exit 2
(Werkzeugfehler, C33/C38) – nie Exit 1. Damit ist ein Artefaktdefekt in
Sekunden benannt statt nach zwanzig Minuten am Ende der Kette.

Aufruf:
    python3 scripts/pillow_lauffaehigkeit.py --pruefen
    python3 scripts/pillow_lauffaehigkeit.py --selftest
    python3 scripts/pillow_lauffaehigkeit.py --md
"""

from __future__ import annotations

# ImageMath-Härtung am 28.12.2026 zurückgebaut (#1749): Der Pin trägt den
# Upstream-Fix, die Eichprobe läuft auf dem Zielrunner ohne Härtung sauber
# (data/pillow_schutz_vertrag.json → `haertung_aktiv: false`). Diese Wache
# importiert Pillow und ist damit selbst Zeuge: Steht der Pin wieder unter der
# Fix-Fassung, meldet `pillow_wache.py` (P2/P4) den fehlenden Schutz – nicht
# dieses Skript.

import argparse
import io
import platform
import re
import sys
from pathlib import Path

# Debian/Ubuntu-Paket zu einer fehlenden Shared Library. Nur die Namen, die
# im Pillow-Pfad real vorkommen – geraten wird nicht. Was hier fehlt, wird
# als „Paket unbekannt" gemeldet und bleibt damit sichtbar statt still.
PAKETE = {
    "libraqm.so.0": "libraqm0",
    "libfreetype.so.6": "libfreetype6",
    "libjpeg.so.8": "libjpeg-turbo8",
    "libtiff.so.6": "libtiff6",
    "libwebp.so.7": "libwebp7",
    "libwebpdemux.so.2": "libwebpdemux2",
    "libopenjp2.so.7": "libopenjp2-7",
    "liblcms2.so.2": "liblcms2-2",
    "libz.so.1": "zlib1g",
}

# „libraqm.so.0: cannot open shared object file: No such file or directory"
# und die ldconfig-Variante „libraqm.so.0 => not found" (aus OSError-Texten).
_FEHLT = re.compile(
    r"\b(lib[\w.+-]*?\.so(?:\.\d+)*)\b"
    r"(?::\s*cannot open shared object file|\s*=>\s*not found)")
# Nötige Ausgabeformate: ohne sie rendert der Cover-Pfad nichts, was
# ausgeliefert werden darf (JPEG ist das Auslieferungsformat der Cover).
_FORMATE = ("JPEG", "PNG")


def fehlende_bibliotheken(text: str) -> list[str]:
    """Shared Libraries aus einer Ladefehler-Meldung ziehen – ohne Doppelte."""
    gefunden: list[str] = []
    for name in _FEHLT.findall(text or ""):
        if name not in gefunden:
            gefunden.append(name)
    return gefunden


def paketname(lib: str) -> str:
    """Debian-Paket zu einer Library – oder ein ehrliches „unbekannt"."""
    return PAKETE.get(lib, "Paket unbekannt")


def umgebung() -> str:
    """Eine Zeile: Plattform/Maschinenarchitektur/Python dieser Umgebung.

    Gehört in JEDEN Befund – auch in den, in dem Pillow gar nicht lädt
    (#1794, 28.12.2026): „Nicht ladbar" ohne Adresse klingt wie eine
    Fassungsfrage; erst `darwin/arm64 · Python 3.11` macht daraus die
    Antwort „falsche Werkbank für ein cp312-linux_x86_64-Wheel".
    """
    maschine = (platform.machine() or "?").lower()
    return (f"{sys.platform}/{maschine} · "
            f"Python {sys.version_info.major}.{sys.version_info.minor}")


def pruefe() -> tuple[list[str], list[str], str]:
    """Läuft Pillow hier? Rückgabe: (Befunde, Hinweise, Kennung).

    Befunde sind Werkzeugdefekte (Exit 2): Pillow nicht ladbar, Pflicht-
    Ausgabeformate fehlen. Hinweise sind Beobachtungen ohne Folgen.
    """
    befunde: list[str] = []
    hinweise: list[str] = []
    kennung = f"Pillow nicht ladbar · {umgebung()}"

    try:
        from PIL import Image, ImageDraw, ImageFont  # noqa: PLC0415
    except ImportError as exc:
        fehlend = fehlende_bibliotheken(str(exc))
        if fehlend:
            for lib in fehlend:
                befunde.append(
                    f"Shared Library fehlt: {lib} (Debian/Ubuntu-Paket: "
                    f"{paketname(lib)}) – das installierte Wheel bindet sie "
                    f"dynamisch statt sie mitzubringen")
            befunde.append(
                "Folge: jede Stufe, die Pillow benutzt, bricht beim Import ab "
                "– das sieht wie ein Inhaltsbefund aus, ist aber ein "
                "Artefaktdefekt")
        else:
            befunde.append(f"Pillow ist nicht ladbar: {exc}")
        return befunde, hinweise, kennung

    try:
        import PIL  # noqa: PLC0415
        fassung = getattr(PIL, "__version__", "?")
        # Die Plattform gehört in die Kennung (#1794): „Pillow 13.0.0" allein
        # klingt wie eine Fassungsfrage – erst „darwin/arm64" macht daraus die
        # Antwort auf „ist das hier die Werkbank, die den Bestand erzeugt?".
        kennung = f"Pillow {fassung} · {umgebung()}"
    except Exception:  # pragma: no cover – Fassung ist Beiwerk, nicht Pflicht
        fassung = "?"

    # 1) Pflicht-Ausgabeformate: ohne sie rendert der Cover-Pfad nichts.
    try:
        Image.init()
        fehlend = [f for f in _FORMATE if f not in Image.SAVE]
    except Exception as exc:  # noqa: BLE001 – jeder Ladefehler zählt
        fehlend = list(_FORMATE)
        hinweise.append(f"Image.init() meldete: {exc}")
    for f in fehlend:
        befunde.append(f"Ausgabeformat fehlt: {f} – Image.SAVE kennt es nicht")

    # 2) Zeichnen und Speichern einmal echt durchlaufen (kein Trockenlauf:
    #    ein Wheel kann importierbar sein und beim Rechnen trotzdem brechen).
    try:
        bild = Image.new("RGB", (24, 16), (7, 46, 34))
        zeichner = ImageDraw.Draw(bild)
        zeichner.rectangle((2, 2, 21, 13), outline=(212, 175, 55))
        puffer = io.BytesIO()
        bild.save(puffer, "PNG")
    except Exception as exc:  # noqa: BLE001
        befunde.append(f"Zeichnen/Speichern scheitert: "
                       f"{exc.__class__.__name__}: {exc}")

    # 3) Schrift: Der Cover-Pfad braucht TrueType. Fehlt sie, ist das ein
    #    Hinweis – die Schrift kommt aus dem Repo, nicht aus dem System.
    try:
        schrift = ImageFont.truetype("DejaVuSans.ttf", 12)
        zeichner = ImageDraw.Draw(bild)
        zeichner.text((2, 2), "Aa", font=schrift, fill=(255, 255, 255))
    except Exception as exc:  # noqa: BLE001
        hinweise.append(f"Systemschrift nicht nutzbar ({exc.__class__.__name__}) "
                        f"– unkritisch, solange die Repo-Schrift lädt")

    # 4) RaQM: Textformung für komplexe Schriften. Für deutsche Cover-Texte
    #    nicht nötig – aber es erklärt, warum ein Wheel eine Bibliothek zieht.
    try:
        from PIL import features  # noqa: PLC0415
        if features.check("raqm"):
            hinweise.append("RaQM ist aktiv (komplexe Textformung verfügbar)")
        else:
            hinweise.append("RaQM ist nicht aktiv – für deutsche Cover-Texte "
                            "unerheblich")
    except Exception:  # pragma: no cover
        pass

    return befunde, hinweise, kennung


def bericht_md(befunde: list[str], hinweise: list[str], kennung: str) -> str:
    """Kurzer Bericht im Hausstil (für Vorgänge und Kommentare)."""
    zeilen = ["# Pillow-Lauffähigkeit", "", f"**Umgebung:** {kennung}", ""]
    if befunde:
        zeilen += ["## Befunde (Artefakt, kein Inhalt)", ""]
        zeilen += [f"- {b}" for b in befunde]
    else:
        zeilen += ["## Befund", "", "- Pillow ist lauffähig (Import, Codecs, "
                   "Zeichnen, Speichern)."]
    if hinweise:
        zeilen += ["", "## Hinweise", ""] + [f"- {h}" for h in hinweise]
    return "\n".join(zeilen) + "\n"


def selbsttest() -> int:
    """Sabotage-Proben: Die Diagnose muss greifen, auch wenn Pillow gesund ist.

    Der Selbsttest prüft die **Erkennung**, nicht die Umgebung – sonst wäre er
    in genau dem Job rot, den er erklären soll.
    """
    fehler: list[str] = []

    echt = ("ImportError: libraqm.so.0: cannot open shared object file: "
            "No such file or directory")
    libs = fehlende_bibliotheken(echt)
    if libs != ["libraqm.so.0"]:
        fehler.append(f"echter Ladefehler nicht erkannt: {libs!r}")
    if paketname("libraqm.so.0") != "libraqm0":
        fehler.append("Paketzuordnung libraqm.so.0 falsch")

    ldconfig = "libfreetype.so.6 => not found"
    if fehlende_bibliotheken(ldconfig) != ["libfreetype.so.6"]:
        fehler.append("ldconfig-Variante nicht erkannt")

    doppelt = f"{echt}\n{echt}"
    if len(fehlende_bibliotheken(doppelt)) != 1:
        fehler.append("Doppelte Nennung wird nicht entdoppelt")

    if fehlende_bibliotheken("ImportError: No module named 'PIL'") != []:
        fehler.append("Meldung ohne Bibliothek wird falsch gedeutet")

    if paketname("libvoelligunbekannt.so.9") != "Paket unbekannt":
        fehler.append("Unbekannte Library wird geraten statt benannt")

    # Die Kennung muss die Adresse der Umgebung tragen (#1794) – sonst
    # steht im Befund nur „nicht ladbar" und niemand sieht, dass Python
    # 3.11/darwin gemeint war, nicht die Fassung.
    adr = umgebung()
    if sys.platform not in adr or "Python" not in adr:
        fehler.append(f"Umgebungs-Kennung ohne Plattform/Python: {adr!r}")

    if fehler:
        for f in fehler:
            print(f"❌ Pillow-Lauffähigkeit: {f}", file=sys.stderr)
        return 1
    print("✅ Pillow-Lauffähigkeit: 6 Sabotage-Proben grün "
          "(Ladefehler, ldconfig, Doppelte, falsche Fährte, unbekannte "
          "Library, Umgebungs-Kennung)")
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--pruefen", action="store_true",
                        help="Pillow in dieser Umgebung prüfen (Exit 2 bei Defekt)")
    parser.add_argument("--selftest", action="store_true",
                        help="Sabotage-Proben der Diagnose")
    parser.add_argument("--md", action="store_true", help="Bericht als Markdown")
    args = parser.parse_args(argv)

    if args.selftest:
        return selbsttest()

    if args.pruefen or args.md:
        befunde, hinweise, kennung = pruefe()
        if args.md:
            print(bericht_md(befunde, hinweise, kennung), end="")
        else:
            print(f"Umgebung: {kennung}")
            for h in hinweise:
                print(f"· {h}")
            for b in befunde:
                print(f"::error title=Pillow-Lauffähigkeit::{b}")
        if befunde:
            # Werkzeugdefekt, kein Inhaltsbefund (C33/C38).
            print(f"FEHLER (Werkzeug): Pillow ist in dieser Umgebung nicht "
                  f"lauffähig – {len(befunde)} Befund(e).", file=sys.stderr)
            return 2
        print("✅ Pillow-Lauffähigkeit: importierbar, Codecs, Zeichnen, "
              "Speichern in Ordnung.")
        return 0

    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
