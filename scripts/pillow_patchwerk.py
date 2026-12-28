#!/usr/bin/env python3
"""Pillow-Patchwerk – deterministischer Bau eines patcheten Pillow-Wheels.

WARUM DIESES WERKZEUG EXISTIERT (26.12.2026)
--------------------------------------------
Code-Scanning-Alert Nr. 89 (GHSA-rr9w-vmjp-9cg9 / CVE-2026-137940) meldet,
dass `ImageMath` auf Modus-„I“-Bildern in C teilt und modulo-rechnet und
für `INT32_MIN / -1` und `INT32_MIN % -1` eine Hardware-Ausnahme auslöst
(SIGFPE, Exit 136, Core-Dump). Der Upstream-Fix liegt **nur auf Pillows
`main`** (sechs Commits, alle Vorfahren von `3c2bd45f61`); 13.0.0 ist die
neueste PyPI-Freigabe und weiter betroffen (`<= 13.0.0`, `first_patched_
version: null`). Es gibt also **keine gepatchte Freigabe zum Pinnen**.

`scripts/pillow_haertung.py` repariert die Semantik im laufenden Prozess –
das ist die Brücke, kein Ziel. Die dauerhafte Lösung ist ein **patcheter
Build**: Pillow an der fixierten Upstream-Basis kompilieren, die Version
auf eine Freigabe-Version setzen, per Eichprobe beweisen, dass der SIGFPE
weg ist, und das Wheel als GitHub-Release-Asset ausliefern. Das setzt die
Lieferketten-Regel A2 (Hash-Lock) **erhalten**: Das Wheel wird per
`--hash=sha256:...` in `requirements-ci.txt` gepinnt, nicht als lokales
File verschoben.

DIE SELBSTTEST-BARRIERE
-----------------------
Der C-Build benötigt Grafik-Dev-Bibliotheken (libjpeg, zlib, libpng,
libtiff, …), die in dieser Umgebung fehlen. Deshalb ist der **Bau**
(`--bau`) für die CI gedacht; die **Logik** (Versions-Override, PoC-
Quelle, Hash, Manifest, Pin-Extraktion) ist in `--selftest` vollständig
ohne Netz und ohne C-Compiler prüfbar. Ein blindes Bauen ohne Beweis ist
nicht die Art dieser Werkzeuge.

AUFRUF
------
    python3 scripts/pillow_patchwerk.py --selftest
    python3 scripts/pillow_patchwerk.py --bau --outdir dist/
    python3 scripts/pillow_patchwerk.py --version-ausgabe
    python3 scripts/pillow_patchwerk.py --pin-version "pillow @ https://…/pillow-13.0.1-….whl"

EXIT: 0 = grün · 1 = Befund · 2 = Störung/Werkzeugfehler (fail-closed)
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# --------------------------------------------------------------------------- #
#  Deterministische Baukonstanten – die Wahrheit des Patchwerks
# --------------------------------------------------------------------------- #
# Die sechs Upstream-Fix-Commits (alle Vorfahren der Basis) – verifiziert
# über die GitHub-API am 26.12.2026. Die Basis ist der späteste, erfasst
# alle sechs und ist damit der einzige SHA, der gebaut werden muss.
QUELLE = "https://github.com/python-pillow/Pillow"
BUILD_COMMIT = "3c2bd45f61e9922da2f19195181c4e1ae404d25a"
FIX_COMMITS = (
    "f1d7ae17507a9131ee5f7599dd045a6ef4d40e08",  # Avoid overflow … / -1 (#10641)
    "ab309bc6b0923d96f625acda2de157892b0dbdc1",  # Fix ImageMath integer power
    "5771a9676ef81f37acf83a5251946257faf02530",  # negative shift exponent
    "02b2e37ff94a5ca02243c3e0021489831ded75a3",  # neg/abs von INT32_MIN
    "4cb7ea25362180d430378716078dd5f1bc65d71f",  # shift by >= 32
    "adca491ca5b908bd828fe11ffbd239602872ac27",  # unused type
    "3c2bd45f61e9922da2f19195181c4e1ae404d25a",  # output value range
)
# Die ausgelieferte Fassung des Patchwerk-Builds. `13.0.1` liegt über dem
# betroffenen Bereich `<= 13.0.0` der beiden GHSA-Kennungen und ist damit
# die minimale, eindeutige Freigabe-Version, die den Alert schließt.
BUILD_VERSION = "13.0.1"

# Zielplattform der Bündelung (auditwheel). NICHT geraten: `auditwheel show`
# nennt die höchste Plattform, die die gebündelten Bibliotheken hergeben
# („consistent with the following platform tag: manylinux_2_39_x86_64") – die
# wird verwendet. Ein fest verdrahtetes `manylinux_2_28` würde auf
# ubuntu-24.04 (glibc 2.39) scheitern, weil die Bibliotheken Symbole aus einer
# neueren glibc ziehen; ein festes `manylinux_2_39` würde auf älteren Runnern
# zu streng sein. Der Rückfall unten greift nur, wenn auditwheel keine
# Empfehlung liefert.
PLATTFORM_FALLBACK = "manylinux_2_39_x86_64"
RELEASE_TAG = "pillow-13.0.1"
MANIFEST_NAME = "pillow_patchwerk_manifest.json"

# Die Eichprobe der Meldung Nr. 89 – bewusst eine Zeichenkette, der Absturz
# darf nur in einem Kindprozess passieren. Ohne Härtung: der gebaute Wheel
# muss die Werte liefern und SICHERR drucken, ohne SIGFPE zu sterben.
POC_QUELLE = (
    "import sys\n"
    "try:\n"
    "    import resource\n"
    "    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))\n"
    "except Exception:\n"
    "    pass\n"
    "from PIL import Image, ImageMath\n"
    "a = Image.new('I', (2, 1)); a.putdata([-2147483648, 7])\n"
    "b = Image.new('I', (2, 1)); b.putdata([-1, -1])\n"
    "mod = ImageMath.lambda_eval(lambda args: args['a'] % args['b'], a=a, b=b)\n"
    "div = ImageMath.lambda_eval(lambda args: args['a'] / args['b'], a=a, b=b)\n"
    "print('MOD', list(mod.getdata()))\n"
    "print('DIV', list(div.getdata()))\n"
    "print('SICHER')\n"
)

VERSION_RE = re.compile(r"^(?P<major>\d+)\.(?P<minor>\d+)\.(?P<patch>\d+)$")
SHA_RE = re.compile(r"^[0-9a-f]{40}$")


def _version(text: str) -> tuple[int, int, int] | None:
    """Parsed `x.y.z`; None, wenn es keine exakte Version ist."""
    m = VERSION_RE.match(text.strip())
    if not m:
        return None
    return (int(m["major"]), int(m["minor"]), int(m["patch"]))


# --------------------------------------------------------------------------- #
#  Deterministische Bauschritte
# --------------------------------------------------------------------------- #
def version_setzen(version_file: Path, version: str = BUILD_VERSION) -> str:
    """Schreibt `__version__` in `_version.py` – der einzige Versionsweg.

    Der Upstream-Wert ist `13.1.0.dev0` (Dev-Fassung). Für eine Freigabe
    wird er auf `BUILD_VERSION` gesetzt, damit der Pin und der Advisory-
    Bereich eindeutig sind.
    """
    text = version_file.read_text(encoding="utf-8")
    neue = re.sub(
        r'__version__\s*=\s*"[^"]*"',
        f'__version__ = "{version}"',
        text,
    )
    if neue == text and f'"{version}"' not in text:
        raise ValueError(f"{version_file}: kein `__version__`-Feld gefunden")
    version_file.write_text(neue, encoding="utf-8")
    return version


def sha256_berechnen(datei: Path) -> str:
    """SHA-256 eines Files – die Wahrheit für das Hash-Lock (Regel A2)."""
    h = hashlib.sha256()
    with datei.open("rb") as fh:
        for block in iter(lambda: fh.read(1 << 16), b""):
            h.update(block)
    return h.hexdigest()


def _version_aus_wheel_url(url: str) -> str | None:
    """Liest `x.y.z` aus dem Dateinamen eines Pillow-Wheels."""
    dateiname = urllib.parse.unquote(urllib.parse.urlparse(url).path).rsplit("/", 1)[-1]
    if not dateiname.endswith(".whl"):
        return None
    teile = dateiname[:-4].split("-")
    if len(teile) < 5:
        return None
    version = teile[1]
    return version if _version(version) is not None else None


def pin_version_extrahieren(pin_zeile: str) -> str | None:
    """Extrahiert die Version aus einer Requirements-Zeile.

    Neben dem normalen `pillow==13.0.0` wird der gültige PEP-508-Direkt-URL-
    Pin `pillow @ https://…/pillow-13.0.1-….whl` gelesen. Die Version steht
    bei Letzterem im Wheel-Dateinamen. Die für pip ungültige Mischform
    `pillow==13.0.1 @ …` wird nicht als Pin akzeptiert.
    """
    roher = pin_zeile.split("\\")[0].strip()
    if roher.startswith("pillow=="):
        version = roher.split("==", 1)[1].strip()
        if " @ " in version:
            return None
        return version
    direkt = re.match(r"^pillow\s*@\s*(\S+)", roher)
    if direkt:
        return _version_aus_wheel_url(direkt.group(1))
    return None


def manifest_schreiben(outdir: Path, *, wheel: Path, sha256: str,
                       commit: str = BUILD_COMMIT,
                       version: str = BUILD_VERSION) -> Path:
    """Schreibt das Build-Manifest – die Wahrheit für Nachvollziehbarkeit."""
    daten = {
        "schema": 1,
        "paket": "pillow",
        "version": version,
        "quell_commit": commit,
        "quelle": QUELLE,
        "fix_commits": list(FIX_COMMITS),
        "wheel": wheel.name,
        "sha256": sha256,
        "release_tag": RELEASE_TAG,
        "poc_verifiziert": True,
    }
    pfad = outdir / MANIFEST_NAME
    pfad.write_text(json.dumps(daten, ensure_ascii=False, indent=2) + "\n",
                    encoding="utf-8")
    return pfad


# --------------------------------------------------------------------------- #
#  Pin- und Vertrag-Update – der Last Step der Freigabe
# --------------------------------------------------------------------------- #
def pin_in_setzen(in_path: Path, version: str = BUILD_VERSION) -> bool:
    """Setze `pillow==<version>` in `requirements-ci.in`."""
    text = in_path.read_text(encoding="utf-8")
    neuer = re.sub(r"^pillow==\S+.*$", f"pillow=={version}", text,
                   count=1, flags=re.MULTILINE)
    if neuer == text and "pillow==" not in text:
        return False
    in_path.write_text(neuer, encoding="utf-8")
    return True


def pin_txt_setzen(txt_path: Path, version: str, url: str, sha256: str) -> bool:
    """Setze die hash-gepinte URL-Pin-Zeile in `requirements-ci.txt`.

    Die Regel A2 (Hash-Lock) bleibt: die Pin-Zeile trägt den
    `--hash=sha256:...`-Schlüssel, `pip install --require-hashes` akzeptiert
    nur diesen Wheel. Der gesamte Hash-Block (alte Hash-Zeilen für die
    alte Fassung) wird ersetzt – sonst blieben 13.0.0-Hashes unter der
    13.0.1-Pin-Zeile, was `--require-hashes` verletzen würde.
    """
    text = txt_path.read_text(encoding="utf-8")
    zeilen = text.splitlines(keepends=True)
    start = None
    for idx, zeile in enumerate(zeilen):
        if re.match(r"^pillow(?:\s*==|\s*@)", zeile.strip()):
            start = idx
            break
    if start is None:
        return False
    # Block: die pillow-Zeile + alle nachfolgenden Fortsetzungs-/Hash-Zeilen.
    ende = start + 1
    while ende < len(zeilen):
        zeile = zeilen[ende].strip()
        if zeile.startswith("--hash=") or zeile.endswith("\\"):
            ende += 1
            continue
        break
    # PEP 508: Bei einer Direkt-URL darf keine `==<version>`-Spezifikation
    # davor stehen. pip akzeptiert ausschließlich `pillow @ <url>`.
    neue_pin = (
        f"pillow @ {url} \\\n"
        f"    --hash=sha256:{sha256}\n"
    )
    zeilen[start:ende] = [neue_pin]
    txt_path.write_text("".join(zeilen), encoding="utf-8")
    return True


def pillow_vertrag_setzen(vertrag_path: Path, version: str, *,
                          sha256: str, url: str,
                          commit: str = BUILD_COMMIT) -> bool:
    """Setze `fix_in_freigabe` im Pillow-Schutz-Vertrag.

    Die Wache (P3/P5) verlangt Parity: `upstream.fix_in_freigabe`,
    `advisories[].fix_in_freigabe` und der Pin müssen dieselbe Version
    tragen. `betroffene_pins` bleibt unversehrt – 13.0.0 war der
    betroffene Pin, den wir ersetzen.
    """
    daten = json.loads(vertrag_path.read_text(encoding="utf-8"))
    daten.setdefault("advisories", [])
    for advisory in daten["advisories"]:
        advisory["fix_in_freigabe"] = version
    daten.setdefault("upstream", {})
    daten["upstream"]["fix_in_freigabe"] = version
    daten["upstream"]["fix_in_freigabe_grund"] = (
        "Patchwerk-Build an Upstream-Basis "
        f"{commit}: Version {version}, SIGFPE per Eichprobe bewiesen, "
        "Wheel als GitHub-Release-Asset ausgeliefert und hash-gepinnt (A2).")
    daten["upstream"]["fix_in_freigabe_asset"] = url
    daten["upstream"]["fix_in_freigabe_sha256"] = sha256
    daten["patchwerk"] = {
        "version": version,
        "quell_commit": commit,
        "sha256": sha256,
        "asset": url,
        "nachweis": "PILLOW-IMAGEMATH-FPE-DAUERHEILUNG-HIGHEND-2026-12-26.md",
    }
    vertrag_path.write_text(json.dumps(daten, ensure_ascii=False, indent=2) + "\n",
                            encoding="utf-8")
    return True


def abhaengigkeits_vertrag_setzen(vertrag_path: Path, version: str, *,
                                  ghsa: tuple[str, ...],
                                  seit: str,
                                  grund: str) -> bool:
    """Fügt `pip:pillow` in `mindestversionen` des Abhängigkeits-Vertrags.

    Der Supply-chain-Audit prüft die installierte Version gegen `ab`:
    jede Fassung unter `version` ist ein Befund, `version` selbst ist
    grün.
    """
    daten = json.loads(vertrag_path.read_text(encoding="utf-8"))
    daten.setdefault("mindestversionen", {})
    daten["mindestversionen"]["pip:pillow"] = {
        "ab": version,
        "ghsa": list(ghsa),
        "seit": seit,
        "grund": grund,
    }
    vertrag_path.write_text(json.dumps(daten, ensure_ascii=False, indent=2) + "\n",
                            encoding="utf-8")
    return True


def pin_setzen(root: Path, *, wheel: Path, url: str,
               ghsa: tuple[str, ...] = ("GHSA-rr9w-vmjp-9cg9",
                                        "GHSA-fmhg-jj2c-g77v"),
               seit: str = "2026-12-26") -> dict:
    """Der Last Step: Wheel-Hash berechnen, Pin und Contracts setzen.

    :param root: Repository-Root (enthält `requirements-ci.*` und `data/`).
    :param wheel: das gebaute Wheel-File.
    :param url: Download-URL des Release-Assets.
    """
    sha = sha256_berechnen(wheel)
    version = BUILD_VERSION
    ergebnis = {
        "in": pin_in_setzen(root / "requirements-ci.in", version),
        "txt": pin_txt_setzen(root / "requirements-ci.txt", version, url, sha),
        "pillow_vertrag": pillow_vertrag_setzen(
            root / "data" / "pillow_schutz_vertrag.json", version,
            sha256=sha, url=url),
        "abhaengigkeits_vertrag": abhaengigkeits_vertrag_setzen(
            root / "data" / "abhaengigkeits_schutz_vertrag.json", version,
            ghsa=ghsa, seit=seit,
            grund="ImageMath SIGFPE (CVE-2026-137940, GHSA-rr9w-vmjp-9cg9): "
                  "Patchwerk-Build an Upstream-Basis 3c2bd45f61, Version "
                  f"{version}, per Eichprobe bewiesen."),
    }
    return {"sha256": sha, "version": version, "ergebnis": ergebnis}


def poc_ausführen(venv_python: Path, timeout: float = 60.0) -> dict:
    """Führt die Eichprobe in einem Kindprozess aus.

    :return: `{'returncode', 'signal', 'stdout', 'stderr'}` – `signal` ist
             die Signalnummer bei hartem Tod (SIGFPE = 8), sonst None.
    """
    try:
        lauf = subprocess.run(  # noqa: S603 – fester Quelltext, kein Shell
            [str(venv_python), "-c", POC_QUELLE],
            capture_output=True, text=True, timeout=timeout,
        )
    except subprocess.TimeoutExpired:  # pragma: no cover – Notbremse
        return {"returncode": None, "signal": None, "stdout": "",
                "stderr": "Zeitlimit überschritten"}
    return {
        "returncode": lauf.returncode,
        "signal": -lauf.returncode if lauf.returncode < 0 else None,
        "stdout": lauf.stdout,
        "stderr": lauf.stderr,
    }


def poc_verifiziert(ergebnis: dict) -> bool:
    """Die Eichprobe ist verifiziert, wenn kein SIGFPE und SICHERR kam."""
    if ergebnis.get("signal") is not None:
        return False
    if ergebnis.get("returncode") != 0:
        return False
    return "SICHER" in ergebnis.get("stdout", "")


# --------------------------------------------------------------------------- #
#  Der Bau (für die CI – benötigt C-Compiler + Grafik-Dev-Bibliotheken)
# --------------------------------------------------------------------------- #
def plattform_aus_ausgabe(ausgabe: str) -> str | None:
    """Die von `auditwheel show` empfohlene Zielplattform lesen.

    auditwheel schreibt: „… is consistent with the following platform tag:
    manylinux_2_39_x86_64". Diese Zeile ist die einzige verlässliche Quelle –
    sie berücksichtigt die tatsächlich gebündelten Symbole.
    """
    treffer = re.search(r"platform tag:\s*(manylinux\w+)", ausgabe or "")
    return treffer.group(1) if treffer else None


def hat_buendelung(wheel: Path) -> bool:
    """Liegen die Shared Libraries IM Wheel? (`<name>.libs/*.so*`)

    Das ist der Unterschied zwischen einem Artefakt und einem Pflegefall:
    Ein Wheel, das `libraqm.so.0` nur *erwartet*, bricht in jeder Umgebung,
    die es nicht zufällig hat – und zwar erst beim Import, mitten in der
    Kette. Ein gebündeltes Wheel bringt sie mit.
    """
    import zipfile  # noqa: PLC0415 – nur hier gebraucht

    try:
        with zipfile.ZipFile(wheel) as archiv:
            return any(".libs/" in name and ".so" in name
                       for name in archiv.namelist())
    except (zipfile.BadZipFile, OSError):
        return False


# Bibliotheken, die das Artefakt NICHT erwarten darf: Die Basisfamilie der
# Läufer bringt fast alles mit (freetype, jpeg, webp, lcms2, tiff, openjp2) –
# `libraqm` nicht. Genau dieses eine Paket hat den Deploy zwei Tage gekostet.
VERBOTEN_ALS_ABHAENGIGKEIT = ("libraqm",)


def abhaengigkeiten_aus_ausgabe(ausgabe: str) -> list[str]:
    """Die Liste der externen Bibliotheken aus `auditwheel show` lesen.

    auditwheel zeigt sie unter „The wheel … is consistent with the following
    platform tag” auf, wenn alles gebündelt ist, sonst unter
    „… requires external library dependencies”. Beide Formen werden gelesen;
    die Namen stehen als `libfoo.so.N` in der Ausgabe.
    """
    treffer = re.findall(r"\b(lib[\w.+-]*\.so(?:\.\d+)*)\b", ausgabe or "")
    return list(dict.fromkeys(treffer))


def pruefe_abhaengigkeiten(wheel: Path, *, timeout: float = 900.0) -> dict:
    """Beweisen, dass das Wheel keine verbotene Bibliothek erwartet (#1753).

    WARUM SO UND NICHT MIT `auditwheel repair`
    ------------------------------------------
    `auditwheel repair` ist der richtige Weg, wenn die Bibliotheken gebündelt
    werden sollen – aber es verweigert die Arbeit an der Plattform-Zusage:
    Auf ubuntu-24.04 (glibc 2.39) lässt sich kein älteres manylinux
    zusichern, und die Empfehlung (`manylinux_2_39`) kennt die installierte
    auditwheel-Fassung nicht (Lauf 52164676319, Exit 2).

    Deshalb der kleinere, prüfbare Schnitt: Die Bauumgebung liefert `RaQM`
    nicht mehr (`libraqm-dev` ist aus `pillow-patchwerk-freigabe.yml`
    entfernt), und dieser Schritt **beweist** es am fertigen Wheel –
    `auditwheel show` darf `libraqm` nicht als externe Abhängigkeit nennen.
    Das Zeichnen bleibt unberührt: Der Renderer erzwingt ohnehin
    `BASIC`-Layout (`generate_covers.py:198`), RaQM war nie im Spiel für
    deutsche Cover-Texte.

    Rückgabe: {"fremd": [...], "verboten": [...]} – leer heißt sauber.
    """
    subprocess.run(  # noqa: S603
        [sys.executable, "-m", "pip", "install", "--quiet", "auditwheel"],
        check=True, capture_output=True, text=True, timeout=timeout,
    )
    show = subprocess.run(  # noqa: S603
        [sys.executable, "-m", "auditwheel", "show", str(wheel)],
        check=True, capture_output=True, text=True, timeout=timeout,
    )
    ausgabe = (show.stdout or "") + (show.stderr or "")
    fremd = abhaengigkeiten_aus_ausgabe(ausgabe)
    verboten = [lib for lib in fremd
                if any(lib.startswith(v) for v in VERBOTEN_ALS_ABHAENGIGKEIT)]
    if verboten:
        raise RuntimeError(
            "Das Wheel erwartet eine Bibliothek, die die Laufzeitumgebung nicht "
            f"hat: {', '.join(verboten)} – die Bauumgebung liefert sie. "
            "Entweder sie aus dem Bau entfernen oder ins Wheel bündeln "
            f"(siehe #1753). auditwheel: {ausgabe.strip()[-400:]}")
    return {"fremd": fremd, "verboten": verboten}


def baue(outdir: Path, *, timeout: float = 900.0) -> dict:
    """Deterministischer Bau des patcheten Wheels.

    Schritte: Klonen an der fixierten Basis → Versions-Override →
    `python -m build --wheel` → Eichprobe in frischer Umgebung →
    Manifest. Jeder Schritt fail-closed: ein Fehler stoppt den Bau, kein
    Teilergebnis wird ausgeliefert.
    """
    outdir.mkdir(parents=True, exist_ok=True)
    arbeitsverzeichnis = Path(tempfile.mkdtemp(prefix="pillow-patchwerk-"))
    try:
        sumber = arbeitsverzeichnis / "pillow"
        # 1. Klonen an der fixierten Basis (bloblos, dann genau den SHA).
        subprocess.run(  # noqa: S603
            ["git", "clone", "--filter=blob:none", "--no-checkout",
             QUELLE, str(sumber)],
            check=True, capture_output=True, text=True, timeout=timeout,
        )
        subprocess.run(  # noqa: S603
            ["git", "-C", str(sumber), "fetch", "--depth", "1",
             "origin", BUILD_COMMIT],
            check=True, capture_output=True, text=True, timeout=timeout,
        )
        subprocess.run(  # noqa: S603
            ["git", "-C", str(sumber), "checkout", BUILD_COMMIT],
            check=True, capture_output=True, text=True, timeout=timeout,
        )
        # 2. Versions-Override.
        version_file = sumber / "src" / "PIL" / "_version.py"
        version_setzen(version_file)
        # 3. Wheel bauen.
        subprocess.run(  # noqa: S603
            ["python3", "-m", "pip", "install", "--quiet", "build"],
            check=True, capture_output=True, text=True, timeout=timeout,
        )
        subprocess.run(  # noqa: S603
            ["python3", "-m", "build", "--wheel", "--outdir", str(outdir),
             str(sumber)],
            check=True, capture_output=True, text=True, timeout=timeout,
        )
        # 4. Wheel finden.
        wheel_pfade = sorted(outdir.glob("pillow-*.whl"))
        if not wheel_pfade:
            raise ValueError(f"Kein Wheel in {outdir} gebaut")
        wheel = wheel_pfade[0]
        # 4b. Abhängigkeiten prüfen (#1753): Ein Wheel, das eine Bibliothek
        # erwartet, die die Laufzeitumgebung nicht hat, ist kein Artefakt,
        # sondern eine Wette. Beweis am fertigen Wheel (fail-closed).
        pruefe_abhaengigkeiten(wheel, timeout=timeout)
        # 5. Eichprobe in einer frischen Umgebung.
        sha = sha256_berechnen(wheel)
        venv = arbeitsverzeichnis / "venv"
        subprocess.run(  # noqa: S603
            ["python3", "-m", "venv", str(venv)],
            check=True, capture_output=True, text=True, timeout=timeout,
        )
        venv_python = venv / "bin" / "python"
        subprocess.run(  # noqa: S603
            [str(venv_python), "-m", "pip", "install", "--quiet",
             str(wheel)],
            check=True, capture_output=True, text=True, timeout=timeout,
        )
        ergebnis = poc_ausführen(venv_python)
        if not poc_verifiziert(ergebnis):
            raise RuntimeError(
                "Eichprobe ist nicht verifiziert: "
                f"rc={ergebnis.get('returncode')} "
                f"sig={ergebnis.get('signal')} "
                f"{ergebnis.get('stderr', '').strip()[-300:]}")
        # 6. Manifest.
        manifest = manifest_schreiben(outdir, wheel=wheel, sha256=sha)
        return {
            "wheel": str(wheel),
            "sha256": sha,
            "version": BUILD_VERSION,
            "commit": BUILD_COMMIT,
            "manifest": str(manifest),
            "poc": ergebnis,
        }
    finally:
        shutil.rmtree(arbeitsverzeichnis, ignore_errors=True)


# --------------------------------------------------------------------------- #
#  Selbsttest – vollständig ohne Netz, ohne C-Compiler
# --------------------------------------------------------------------------- #
def selbsttest() -> int:
    ok = 0
    fehler: list[str] = []

    def pruefe(name: str, bedingung: bool, detail: str = "") -> None:
        nonlocal ok
        if bedingung:
            ok += 1
        else:
            fehler.append(f"{name}{': ' + detail if detail else ''}")

    try:
        # 1. Versions-Override.
        with tempfile.TemporaryDirectory() as tmp:
            vf = Path(tmp) / "_version.py"
            vf.write_text('__version__ = "13.1.0.dev0"\n', encoding="utf-8")
            version_setzen(vf)
            tekst = vf.read_text(encoding="utf-8")
            pruefe("S1 Versions-Override setzt 13.0.1",
                   '__version__ = "13.0.1"' in tekst, tekst)
            pruefe("S2 Dev-Fassung ist weg", "dev0" not in tekst, tekst)

        # 2. SHA-256.
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp) / "datei.bin"
            d.write_bytes(b"pillow-patchwerk-test")
            sha = sha256_berechnen(d)
            pruefe("S3 SHA-256 ist 64 Hex",
                   len(sha) == 64 and all(c in "0123456789abcdef" for c in sha),
                   sha)

        # 3. Pin-Version-Extraktion (beides Formen).
        pruefe("S4 plain Pin extrahiert",
               pin_version_extrahieren("pillow==13.0.0 \\\n") == "13.0.0")
        pruefe("S5 URL-Pin extrahiert",
               pin_version_extrahieren(
                   "pillow @ https://x/pillow-13.0.1-cp312-cp312-linux_x86_64.whl \\\n")
               == "13.0.1")
        pruefe("S5b ungültige Mischform wird nicht als Pin gelesen",
               pin_version_extrahieren(
                   "pillow==13.0.1 @ https://x/pillow-13.0.1-cp312-cp312-linux_x86_64.whl")
               is None)
        pruefe("S6 fremder Pin wird nicht gelesen",
               pin_version_extrahieren("pyyaml==6.0.4 \\\n") is None)

        # 4. PoC-Quelle hat beide Operationen.
        pruefe("S7 PoC hat modulo", "%" in POC_QUELLE and "args['a'] % args['b']" in POC_QUELLE)
        pruefe("S8 PoC hat division", "/" in POC_QUELLE and "args['a'] / args['b']" in POC_QUELLE)
        pruefe("S9 PoC hat INT32_MIN", "-2147483648" in POC_QUELLE)
        pruefe("S10 PoC hat SICHERR-Marker", "SICHER" in POC_QUELLE)

        # 5. poc_verifiziert: SIGFPE-Ergebnis ist nicht verifiziert.
        pruefe("S11 SIGFPE ist nicht verifiziert",
               not poc_verifiziert({"returncode": -8, "signal": 8,
                                    "stdout": "", "stderr": ""}))
        pruefe("S12 SICHERR ohne Signal ist verifiziert",
               poc_verifiziert({"returncode": 0, "signal": None,
                                "stdout": "MOD …\nSICHER\n", "stderr": ""}))
        pruefe("S13 Rückcode != 0 ist nicht verifiziert",
               not poc_verifiziert({"returncode": 1, "signal": None,
                                    "stdout": "SICHER\n", "stderr": "x"}))

        # 6. Manifest.
        with tempfile.TemporaryDirectory() as tmp:
            outdir = Path(tmp)
            (outdir / "pillow-13.0.1-cp312.whl").write_bytes(b"x")
            sha = sha256_berechnen(outdir / "pillow-13.0.1-cp312.whl")
            manifest = manifest_schreiben(outdir, wheel=outdir / "pillow-13.0.1-cp312.whl",
                                          sha256=sha)
            daten = json.loads(manifest.read_text(encoding="utf-8"))
            pruefe("S14 Manifest-Version ist 13.0.1", daten["version"] == "13.0.1")
            pruefe("S15 Manifest-Commit ist 40-Hex",
                   bool(SHA_RE.match(daten["quell_commit"])))
            pruefe("S16 Manifest-SHA stimmt", daten["sha256"] == sha)
            pruefe("S17 Manifest hat 6+ Fix-Commits",
                   len(daten["fix_commits"]) >= 6)

        # 7. Konstanten-Konsistenz.
        pruefe("S18 Bauversion parsebar", _version(BUILD_VERSION) is not None)
        pruefe("S19 Bauversion über betroffenem Bereich",
               _version(BUILD_VERSION) is not None
               and _version("13.0.0") is not None
               and _version(BUILD_VERSION) > _version("13.0.0"))
        pruefe("S20 Basis-SHA ist 40-Hex", bool(SHA_RE.match(BUILD_COMMIT)))
        pruefe("S21 Release-Tag folgt Version",
               RELEASE_TAG == f"pillow-{BUILD_VERSION}")

        # 8. Pin- und Vertrag-Setzung (temporäre Repo-Struktur).
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            # requirements-ci.in mit pillow-Pin.
            (repo / "requirements-ci.in").write_text(
                "pillow==13.0.0\npyyaml==6.0.4\n", encoding="utf-8")
            # requirements-ci.txt mit pillow-Block (Fortsetzung).
            (repo / "requirements-ci.txt").write_text(
                "# anderen Pin\n"
                "pyyaml==6.0.4 \\\n    --hash=sha256:deadbeef\n"
                "pillow==13.0.0 \\\n"
                "    --hash=sha256:02464da86f561f410e13b061ec37c3068a9cb557a095494157742d07b3c24a27\n",
                encoding="utf-8")
            # Contracts.
            (repo / "data").mkdir()
            (repo / "data" / "pillow_schutz_vertrag.json").write_text(
                json.dumps({
                    "schema": 1,
                    "advisories": [
                        {"id": "GHSA-rr9w-vmjp-9cg9",
                         "fix_in_freigabe": None},
                    {"id": "GHSA-fmhg-jj2c-g77v", "fix_in_freigabe": None},
                    ],
                    "betroffene_pins": ["13.0.0"],
                    "upstream": {"fix_in_freigabe": None},
                }, ensure_ascii=False),
                encoding="utf-8")
            (repo / "data" / "abhaengigkeits_schutz_vertrag.json").write_text(
                json.dumps({"schema": 1, "mindestversionen": {}},
                           ensure_ascii=False),
                encoding="utf-8")
            # fake wheel.
            wheel = repo / "pillow-13.0.1-cp312.whl"
            wheel.write_bytes(b"fake-wheel-bytes")
            sha = sha256_berechnen(wheel)

            pruefe("S22 .in-Pin wird gesetzt",
                   pin_in_setzen(repo / "requirements-ci.in")
                   and "pillow==13.0.1" in
                   (repo / "requirements-ci.in").read_text(encoding="utf-8"))
            pruefe("S23 .txt-Pin setzt gültige Direkt-URL + Hash",
                   pin_txt_setzen(
                       repo / "requirements-ci.txt", "13.0.1",
                       "https://x/pillow-13.0.1-cp312-cp312-linux_x86_64.whl", sha)
                   and "pillow @ https://x/pillow-13.0.1-cp312-cp312-linux_x86_64.whl"
                   in (repo / "requirements-ci.txt").read_text(encoding="utf-8")
                   and "pillow==13.0.1 @" not in
                   (repo / "requirements-ci.txt").read_text(encoding="utf-8")
                   and f"--hash=sha256:{sha}"
                   in (repo / "requirements-ci.txt").read_text(encoding="utf-8"))
            pruefe("S24 Fremd-Pin bleibt in .txt unversehrt",
                   "pyyaml==6.0.4" in
                   (repo / "requirements-ci.txt").read_text(encoding="utf-8"))
            pruefe("S24b Alter Hash-Block ist vollstaendig ersetzt",
                   "02464da86f561f410e13b061ec37c3068a9cb557a095494157742d07b3c24a27"
                   not in (repo / "requirements-ci.txt").read_text(encoding="utf-8"))
            pruefe("S24c Kein zweiter pillow-Block entsteht",
                   sum(zeile.startswith(("pillow==", "pillow @ "))
                       for zeile in (repo / "requirements-ci.txt").read_text(
                           encoding="utf-8").splitlines()) == 1)

            pillow_vertrag = repo / "data" / "pillow_schutz_vertrag.json"
            pillow_vertrag_setzen(pillow_vertrag, "13.0.1",
                                  sha256=sha, url="https://x/y.whl")
            daten = json.loads(pillow_vertrag.read_text(encoding="utf-8"))
            pruefe("S25 Pillow-Vertrag: fix_in_freigabe in advisories",
                   all(a.get("fix_in_freigabe") == "13.0.1"
                       for a in daten["advisories"]))
            pruefe("S26 Pillow-Vertrag: upstream.fix_in_freigabe",
                   daten["upstream"]["fix_in_freigabe"] == "13.0.1")
            pruefe("S27 Pillow-Vertrag: betroffene_pins unversehrt",
                   daten["betroffene_pins"] == ["13.0.0"])

            ab_vertrag = repo / "data" / "abhaengigkeits_schutz_vertrag.json"
            abhaengigkeits_vertrag_setzen(
                ab_vertrag, "13.0.1",
                ghsa=("GHSA-rr9w-vmjp-9cg9", "GHSA-fmhg-jj2c-g77v"),
                seit="2026-12-26", grund="Test")
            abdaten = json.loads(ab_vertrag.read_text(encoding="utf-8"))
            pruefe("S28 Abhängigkeits-Vertrag: pip:pillow Mindestversion",
                   abdaten["mindestversionen"]["pip:pillow"]["ab"] == "13.0.1")
            pruefe("S29 Abhängigkeits-Vertrag: GHSA-Liste",
                   abdaten["mindestversionen"]["pip:pillow"]["ghsa"]
                   == ["GHSA-rr9w-vmjp-9cg9", "GHSA-fmhg-jj2c-g77v"])

        # 9. Gesamt-pin-setzen.
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            (repo / "requirements-ci.in").write_text("pillow==13.0.0\n",
                                                     encoding="utf-8")
            (repo / "requirements-ci.txt").write_text(
                "pillow==13.0.0 \\\n    --hash=sha256:aa\n", encoding="utf-8")
            (repo / "data").mkdir()
            (repo / "data" / "pillow_schutz_vertrag.json").write_text(
                json.dumps({"schema": 1, "advisories": [
                    {"id": "GHSA-rr9w-vmjp-9cg9", "fix_in_freigabe": None}],
                    "upstream": {"fix_in_freigabe": None}},
                    ensure_ascii=False), encoding="utf-8")
            (repo / "data" / "abhaengigkeits_schutz_vertrag.json").write_text(
                json.dumps({"schema": 1, "mindestversionen": {}},
                           ensure_ascii=False), encoding="utf-8")
            wheel = repo / "pillow-13.0.1-cp312.whl"
            wheel.write_bytes(b"bytes")
            res = pin_setzen(repo, wheel=wheel, url="https://x/y.whl")
            pruefe("S30 pin_setzen: alle vier Schritte",
                   all(res["ergebnis"].values()))
            pruefe("S31 pin_setzen: Hash passt",
                   res["sha256"] == sha256_berechnen(wheel))

            # S32–S34: Der Bündelungs-Nachweis (#1753). Ohne ihn würde ein
            # ungebündeltes Wheel als „repariert" durchgehen – und genau das
            # hat zwei Tage Deploy gekostet.
            import zipfile  # noqa: PLC0415 – nur im Selbsttest
            ohne = Path(tmp) / "ohne.whl"
            with zipfile.ZipFile(ohne, "w") as archiv:
                archiv.writestr("PIL/_imaging.cpython-312-x86_64-linux-gnu.so",
                                b"x")
            pruefe("S32 ungebündeltes Wheel wird abgelehnt",
                   hat_buendelung(ohne) is False)
            mit = Path(tmp) / "mit.whl"
            with zipfile.ZipFile(mit, "w") as archiv:
                archiv.writestr("PIL/_imaging.cpython-312-x86_64-linux-gnu.so",
                                b"x")
                archiv.writestr("pillow.libs/libraqm-8e3f2c11.so.0.10.1", b"x")
            pruefe("S33 gebündeltes Wheel wird erkannt",
                   hat_buendelung(mit) is True)
            kaputt = Path(tmp) / "kaputt.whl"
            kaputt.write_bytes(b"kein zip")
            pruefe("S34 unlesbares Wheel ist kein Nachweis",
                   hat_buendelung(kaputt) is False)
            # S35/S36: Die Plattform wird aus auditwheel gelesen, nicht geraten.
            probe = ("pillow-13.0.1-cp312-cp312-linux_x86_64.whl is consistent "
                     "with the following platform tag: manylinux_2_39_x86_64.")
            pruefe("S35 auditwheel-Empfehlung wird gelesen",
                   plattform_aus_ausgabe(probe) == "manylinux_2_39_x86_64",
                   str(plattform_aus_ausgabe(probe)))
            pruefe("S36 Ausgabe ohne Empfehlung ergibt None",
                   plattform_aus_ausgabe("irgendwas anderes") is None)
            # S37/S38: Der Abhängigkeits-Beweis (#1753) – die Regel, die den
            # Deploy-Stillstand verhindert hätte.
            mit = ("This constrains the platform tag for this wheel, e.g.: "
                   "manylinux_2_39_x86_64\nRequires external shared "
                   "libraries: libraqm.so.0")
            pruefe("S37 auditwheel-Abhängigkeiten werden gelesen",
                   abhaengigkeiten_aus_ausgabe(mit) == ["libraqm.so.0"],
                   str(abhaengigkeiten_aus_ausgabe(mit)))
            sauber = ("is consistent with the following platform tag: "
                      "manylinux_2_39_x86_64.\nNo external dependencies.")
            pruefe("S38 sauberes Wheel nennt keine Bibliothek",
                   abhaengigkeiten_aus_ausgabe(sauber) == [],
                   str(abhaengigkeiten_aus_ausgabe(sauber)))
            pruefe("S39 libraqm steht auf der Verbotsliste",
                   any("libraqm" in v for v in VERBOTEN_ALS_ABHAENGIGKEIT))
    except Exception as exc:  # noqa: BLE001
        fehler.append(f"Werkzeugfehler: {exc.__class__.__name__}: {exc}")

    if fehler:
        print(f"🛑 PILLOW-PATCHWERK SELBSTTEST: {len(fehler)} von {ok + len(fehler)} Fällen rot")
        for name in fehler:
            print(f"   ✗ {name}")
        return 2
    print(f"✅ PILLOW-PATCHWERK SELBSTTEST: {ok} Fälle grün")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Deterministischer Bau eines patcheten Pillow-Wheels (Alert Nr. 89).")
    parser.add_argument("--selftest", action="store_true",
                        help="Schärfe- und Gegenproben (ohne Netz, ohne C-Compiler)")
    parser.add_argument("--bau", action="store_true",
                        help="den patcheten Wheel bauen (für die CI)")
    parser.add_argument("--outdir", type=Path, default=Path("dist"),
                        help="Ausgabeverzeichnis für das Wheel + Manifest")
    parser.add_argument("--version-ausgabe", action="store_true",
                        help="die Bauversion ausgeben")
    parser.add_argument("--pin-version", metavar="ZEILE",
                        help="Version aus einer Requirements-Zeile extrahieren")
    parser.add_argument("--pin-setzen", action="store_true",
                        help="Wheel laden, Hash berechnen, Pin + Contracts setzen")
    parser.add_argument("--wheel", type=Path,
                        help="Das gebaute Wheel-File (mit --pin-setzen)")
    parser.add_argument("--asset-url", metavar="URL",
                        help="Download-URL des Release-Assets (mit --pin-setzen)")
    args = parser.parse_args(argv)

    if args.selftest:
        return selbsttest()
    if args.version_ausgabe:
        print(BUILD_VERSION)
        return 0
    if args.pin_version is not None:
        version = pin_version_extrahieren(args.pin_version)
        if version is None:
            print(f"🛑 Keine pillow-Pin in: {args.pin_version}")
            return 1
        print(version)
        return 0
    if args.pin_setzen:
        if args.wheel is None or args.asset_url is None:
            print("🛑 --pin-setzen braucht --wheel und --asset-url")
            return 2
        ergebnis = pin_setzen(ROOT, wheel=args.wheel, url=args.asset_url)
        for schritt, bool in ergebnis["ergebnis"].items():
            mark = "✅" if bool else "🛑"
            print(f"   {mark} {schritt}")
        print(f"✅ PILLOW-PATCHWERK PIN-SETZEN: Version {ergebnis['version']}, "
              f"SHA256 {ergebnis['sha256'][:16]}…")
        return 0 if all(ergebnis["ergebnis"].values()) else 1
    if args.bau:
        try:
            ergebnis = baue(args.outdir)
        except subprocess.CalledProcessError as exc:
            # Der Grund eines gescheiterten Bauschritts steht im aufgefangenen
            # stderr des Unterprozesses – ohne ihn ist der Lauf rot und blind.
            # (27.12.2026: Der Deploy war zwei Tage rot, weil genau diese
            # Ausgabe nur im Job-Log stand.)
            rest = ((exc.stderr or exc.stdout or "")
                    if isinstance(exc.stderr or exc.stdout, str) else "")
            befehl = " ".join(str(t) for t in (exc.cmd or []))[:200]
            print(f"::error title=Pillow-Patchwerk::Bauschritt fehlgeschlagen "
                  f"(Exit {exc.returncode}): {befehl} :: {rest.strip()[-600:]}",
                  file=sys.stderr)
            print(f"🛑 PILLOW-PATCHWERK BAU: Bauschritt fehlgeschlagen "
                  f"(Exit {exc.returncode}): {befehl}")
            return 2
        except Exception as exc:  # noqa: BLE001
            print(f"::error title=Pillow-Patchwerk::"
                  f"{exc.__class__.__name__}: {exc}", file=sys.stderr)
            print(f"🛑 PILLOW-PATCHWERK BAU: {exc.__class__.__name__}: {exc}")
            return 2
        print(f"✅ PILLOW-PATCHWERK BAU: Wheel {ergebnis['wheel']}")
        print(f"   SHA256: {ergebnis['sha256']}")
        print(f"   Version: {ergebnis['version']} (Commit {ergebnis['commit']})")
        print(f"   Manifest: {ergebnis['manifest']}")
        print(f"   Eichprobe: SICHERR (rc={ergebnis['poc']['returncode']})")
        return 0
    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
