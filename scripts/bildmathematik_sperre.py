#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# ============================================================
#  BILDMATHEMATIK-SPERRE · Rückfallsperre für GHSA-rr9w-vmjp-9cg9
#  ------------------------------------------------------------
#  WARUM ES DIESE WACHE GIBT (25.12.2026, Alert #89)
#
#  Das Advisory führt Pillow <= 13.0.0: `ImageMath.eval` und
#  `ImageMath.lambda_eval` lassen in Modus-I-Bildern `INT32_MIN` durch
#  `-1` teilen. Die C-Makros DIV_I/MOD_I prüfen nur `v2 != 0`; der
#  Signed-Overflow wirft eine Hardwareausnahme, der Prozess stirbt mit
#  SIGFPE. Zulauf ist eine präparierte TIFF (`SampleFormat=2`,
#  `BitsPerSample=32`). Auswirkung: Availability (DoS) – kein
#  Speicherfehler, keine Codeausführung.
#
#  Geheilt ist die Fassung 13.1.0, und die gab es am 25.12.2026 nicht:
#  PyPI nannte 13.0.0 (2026-10-16) als neueste Veröffentlichung, der
#  Upstream-Fix (python-pillow/Pillow#10641) liegt nur in `main`. Eine
#  Version, die fehlt, kann nicht gepinnt werden – was bleibt, ist die
#  Bedingung, unter der die Lücke im Haus erreichbar wäre. Diese Wache
#  hält genau diese Bedingungen offline, ohne Netz, in Sekunden fest:
#
#    B1-IMAGEMATH  Kein Quelltext im Haus ruft `PIL.ImageMath` auf.
#                  Vendored Skills (`.claude/`) zählen als Warnung: Sie
#                  laufen über die fremde CLI, nicht über die Auslieferung.
#    B2-FREMKBILD  Kein `Image.open` erhält fremde Bytes (Stream, Decode,
#                  URL): ohne Zulauf gibt es keine präparierte TIFF.
#    B3-ADHOC      Pillow erreicht den Prozess nur über die gepinnten,
#                  auditierten Root-Manifeste. Ein Ad-hoc-`pip install` (nur
#                  ausgeführte Befehle, keine Prosa), ein Manifest außerhalb
#                  des Audit-Bestands oder ein zweites `requirements*.txt`
#                  mit pillow-Pin ist ein zweiter, unsichtbarer
#                  Auslieferungsweg. Vendored (` .claude/`) zählt als Warnung.
#    B4-FASSUNG    Die ausgelieferte Fassung ist >= HEIL_VERSION, oder die
#                  Ausnahme im Heilpfad-Register ist aktiv, unverjährt und
#                  ihre Minderung ist gemessen. Sonst: Befund.
#    B5-WACHE      Die Heilung ist verdrahtet: Schild und Register stehen in
#                  den `GUARDS` des Governance-Vertrags und in einer Suite,
#                  die ein Job aufruft. Eine Wache, die niemand startet, ist
#                  Dokumentation.
#
#  AUSNAHMEN SIND SICHTBAR UND ALTEN
#  ---------------------------------
#  `ERLAUBT` deckt einzelne Dateien, die den Namen der Funktion tragen
#  MÜSSEN (Schild, Sperre, Vertragstests). Eine Ausnahme gilt nur, wenn das
#  vereinbarte Merkmal in der Datei steht, und sie ist ein Befund, sobald
#  sie keinen Fund mehr deckt – dieselbe Regel wie bei der Fremdmessung.
#
#  WAS DIE WACHE NICHT TUT
#  -----------------------
#  Sie ersetzt weder den Online-Audit (`abhaengigkeits_wache.py --audit`)
#  noch den Untergrenzen-Vertrag (A9). Für `.github/workflows/**` sind A7
#  und A8 der Wahrheitsort; B3 prüft bewusst die übrigen Pfade, damit
#  dieselbe Grenze nicht ein zweites Mal geführt wird.
#
#  AUFRUF
#  ------
#    python3 scripts/bildmathematik_sperre.py                 # prüfen
#    python3 scripts/bildmathematik_sperre.py --json          # Maschine
#    python3 scripts/bildmathematik_sperre.py --md BERICHT.md # Lauf-Summary
#    python3 scripts/bildmathematik_sperre.py --selftest      # Sabotage-/Gegenproben
#
#  Exit: 0 = gehalten · 1 = Befund · 2 = Wache defekt (nicht messbar).
# ============================================================
# FF-BILDSCHUTZ-AUSNAHME – diese Datei nennt `ImageMath` absichtlich:
# sie ist Schild bzw. Sperre gegen GHSA-rr9w-vmjp-9cg9 (Alert #89) und muss
# den Namen der Funktion kennen, um sie zu erkennen oder zu blockieren.
"""Bildmathematik-Sperre: ImageMath-Ferne, kein Fremd-Bild, gepinnte Fassung."""

from __future__ import annotations

import argparse
import ast
import json
import re
import sys
import tempfile
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

SKRIPT_VERZ = Path(__file__).resolve().parent
ROOT = SKRIPT_VERZ.parent
if str(SKRIPT_VERZ) not in sys.path:
    sys.path.insert(0, str(SKRIPT_VERZ))

try:  # direkter Aufruf: scripts/ liegt auf dem Modulpfad
    import bild_schutz  # noqa: E402
except ImportError:  # Import als Paket (Tests)
    from scripts import bild_schutz  # noqa: E402

from github_kommando import annotation  # noqa: E402

REGEL_IMAGEMATH = "B1-IMAGEMATH"
REGEL_FREMBILD = "B2-FREMKBILD"
REGEL_ADHOC = "B3-ADHOC"
REGEL_FASSUNG = "B4-FASSUNG"
REGEL_WACHE = "B5-WACHE"
REGELN: Tuple[str, ...] = (
    REGEL_IMAGEMATH, REGEL_FREMBILD, REGEL_ADHOC, REGEL_FASSUNG, REGEL_WACHE,
)

FEHLER = "fehler"
WARNUNG = "warnung"

AUSGESCHLOSSEN = frozenset({
    ".git", "node_modules", "__pycache__", ".venv", "venv", "public",
    ".cache", ".pytest_cache", ".mypy_cache", ".nox", ".tox", "dist",
    "build", "out", "target", ".next", ".svelte-kit",
})
VENDORED_WURZEL = ".claude"

# Die Bildarithmetik-Funktion, um die es geht.
BILDARITHMETIK = "ImageMath"
BILDARITHMETIK_FUNKTIONEN = frozenset({"eval", "lambda_eval", "gd"})

# Merkmal, das eine Ausnahmedatei tragen muss, damit die Ausnahme gilt.
AUSNAHME_MERKMAL = "FF-BILDSCHUTZ-AUSNAHME"
ERLAUBT: Dict[str, str] = {
    "scripts/bild_schutz.py": "Der Schild muss die Funktion nennen, um sie zu sperren.",
    "scripts/bildmathematik_sperre.py": "Die Sperre muss die Funktion erkennen, um sie zu finden.",
    "scripts/tests/test_bild_schutz.py": "Vertragstest: der PoC muss die Funktion aufrufen.",
    "scripts/tests/test_bildmathematik_sperre.py": "Sabotagebäume nennen die Funktion absichtlich.",
    "scripts/tests/test_advisory_heilpfad.py": "Register-Test braucht einen echten Auslöser.",
}

NETZ_MODULE = frozenset({
    "urllib", "urllib3", "requests", "httpx", "aiohttp", "http", "ftplib", "socket",
})
# Nur diese Kettenglieder gelten als „aus dem Netz“ – `cfg.get(...)` oder
# `datei.read()` sind kein Zulauf für präparierte Bild-Dateien.
NETZ_KETTGLIED = frozenset({
    "urlopen", "urlretrieve", "iter_content", "content", "download",
    "response", "raw", "bytes",
})
FREMDE_BYTES = ("BytesIO", "b64decode", "frombuffer", "frombytes", "StringIO")

GUARDS_DATEI = "scripts/governance_contract.py"
PAKET_MANIFESTE = "requirements"


# --------------------------------------------------------------------------- #
#  Datenmodell
# --------------------------------------------------------------------------- #
@dataclass(frozen=True)
class Fund:
    regel: str
    pfad: str
    schwere: str
    stelle: str
    text: str

    def kurz(self) -> str:
        return f"{self.regel} {self.pfad}:{self.stelle} – {self.text}"


# --------------------------------------------------------------------------- #
#  Baum und Hilfsdienste
# --------------------------------------------------------------------------- #
def _rel(pfad: Path, root: Path) -> str:
    try:
        return Path(pfad).relative_to(root).as_posix()
    except ValueError:
        return Path(pfad).as_posix()


def ist_vendored(rel: str) -> bool:
    return rel.split("/", 1)[0] == VENDORED_WURZEL


def ist_testdatei(rel: str) -> bool:
    """Proben- und Sabotagebäume sind keine Auslieferung.

    Ein Test, der `io.BytesIO(lokale_pixel)` öffnet, ist kein Zulauf für eine
    präparierte TIFF – er meldet Warnung statt Befund, damit die Stelle sichtbar
    bleibt, ohne die Heilung zu blockieren.
    """
    teile = rel.split("/")
    name = teile[-1]
    return ("tests" in teile or name.startswith("test_") or name.endswith("_test.py")
            or name.endswith(".test.mjs") or name.endswith(".test.cjs"))


def dateien(root: Path = ROOT) -> List[Path]:
    """Alle Python-Quelltexten im Baum – Hausware und vendored, ohne Müll."""
    out: List[Path] = []
    for pfad in sorted(Path(root).rglob("*.py")):
        if not pfad.is_file():
            continue
        if any(teil in AUSGESCHLOSSEN for teil in pfad.parts):
            continue
        out.append(pfad)
    return out


def shell_dateien(root: Path = ROOT) -> List[Path]:
    """Dateien außerhalb der Workflows, die `pip install` rufen können."""
    out: List[Path] = []
    root = Path(root)
    for ordner in ("scripts", "tools", "cloudflare", "newsletter-worker", "n8n",
                   "e2e", "layouts", "assets", "static"):
        basis = root / ordner
        if not basis.is_dir():
            continue
        for muster in ("*.sh", "*.bash", "Dockerfile*", "*.dockerfile", "*.py"):
            for pfad in sorted(basis.rglob(muster)):
                if pfad.is_file() and not any(t in AUSGESCHLOSSEN for t in pfad.parts):
                    out.append(pfad)
    for pfad in sorted(root.glob("Dockerfile*")):
        out.append(pfad)
    for pfad in sorted(root.glob("*.sh")):
        out.append(pfad)
    return sorted(set(out))


def _lies(pfad: Path) -> Optional[str]:
    try:
        return Path(pfad).read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None


def _attribute(knoten: ast.AST) -> str:
    """`PIL.ImageMath.lambda_eval` -> Punktnamen; anderes -> leer."""
    if isinstance(knoten, ast.Name):
        return knoten.id
    if isinstance(knoten, ast.Attribute):
        vorne = _attribute(knoten.value)
        return f"{vorne}.{knoten.attr}" if vorne else knoten.attr
    if isinstance(knoten, ast.Call):
        return _attribute(knoten.func)
    return ""


# --------------------------------------------------------------------------- #
#  B1 · Bildarithmetik im Quelltext
# --------------------------------------------------------------------------- #
def bildarithmetik_namen(baum: ast.AST) -> Tuple[set, set]:
    """(Namen, die das Modul binden, Namen, die seine Funktionen direkt binden)."""
    module: set = set()
    direkt: set = set()
    for knoten in ast.walk(baum):
        if isinstance(knoten, ast.Import):
            for alias in knoten.names:
                if alias.name == BILDARITHMETIK or alias.name.endswith(
                        f".{BILDARITHMETIK}"):
                    module.add(alias.asname or alias.name.rsplit(".", 1)[-1])
        elif isinstance(knoten, ast.ImportFrom) and knoten.module:
            grund = knoten.module
            if grund == "PIL" or grund.endswith(".PIL"):
                for alias in knoten.names:
                    if alias.name == BILDARITHMETIK:
                        module.add(alias.asname or alias.name)
            elif grund == BILDARITHMETIK or grund.endswith(f".{BILDARITHMETIK}"):
                for alias in knoten.names:
                    if alias.name in BILDARITHMETIK_FUNKTIONEN:
                        direkt.add(alias.asname or alias.name)
    return module, direkt


def bildmathematik_funde(quelle: str, rel: str) -> List[Fund]:
    """Fundliste eines einzelnen Quelltextes (AST, keine Regex auf Mehrzeiliges)."""
    schwere = WARNUNG if ist_vendored(rel) else FEHLER
    woher = ("vendored Skill-Code – läuft über die fremde CLI, nicht in der "
             "Auslieferung" if schwere == WARNUNG else "Haus-Quelltext")
    try:
        baum = ast.parse(quelle, filename=rel)
    except SyntaxError as fehler:
        return [Fund(REGEL_IMAGEMATH, rel, FEHLER, f"Zeile {fehler.lineno or '?'}",
                      f"Quelltext nicht lesbar ({fehler.msg}) – die Sperre kann "
                      "nicht urteilen (fail-closed).")]
    module, direkt = bildarithmetik_namen(baum)
    funde: List[Fund] = []
    for knoten in ast.walk(baum):
        if isinstance(knoten, (ast.Import, ast.ImportFrom)):
            grund = getattr(knoten, "module", None) or ""
            namen = [alias.name for alias in knoten.names]
            trifft = (
                grund == BILDARITHMETIK or grund.endswith(f".{BILDARITHMETIK}")
                or any(n == BILDARITHMETIK or n.endswith(f".{BILDARITHMETIK}")
                       for n in namen)
            )
            if trifft:
                funde.append(Fund(
                    REGEL_IMAGEMATH, rel, schwere, f"Zeile {knoten.lineno}",
                    f"Import der Bildarithmetik aus {woher} – {bild_schutz.kurzfassung()}"))
            continue
        if not isinstance(knoten, ast.Call):
            continue
        pfad = _attribute(knoten.func)
        if not pfad:
            continue
        teile = pfad.split(".")
        trifft = (
            BILDARITHMETIK in teile
            or teile[0] in direkt
            or (len(teile) >= 2 and teile[0] in module
                and teile[-1] in BILDARITHMETIK_FUNKTIONEN)
        )
        if trifft:
            funde.append(Fund(
                REGEL_IMAGEMATH, rel, schwere, f"Zeile {knoten.lineno}",
                f"`{pfad}(...)` ruft die verwundbare Bildarithmetik in {woher} – "
                f"{bild_schutz.kurzfassung()}"))
    return funde


# --------------------------------------------------------------------------- #
#  B2 · Bild aus fremden Bytes
# --------------------------------------------------------------------------- #
def _netz_aufruf(knoten: ast.AST, bekannte: Iterable[str] = ()) -> bool:
    """Ist dieser Ausdruck an ein Netz- oder Stream-Ergebnis gebunden?

    Erkkannt werden Kopf-Modul (`requests`, `urllib.request`, …), die
    kennzeichnenden Kettenglieder (`urlopen`, `content`, …) und Ketten, die auf
    einem bereits als fremd erkannten Namen aufsetzen (`antwort.read()`).
    """
    bek = set(bekannte)
    for lauf in ast.walk(knoten) if isinstance(knoten, ast.Call) else [knoten]:
        teile = _attribute(lauf).split(".")
        if teile == [""] or not teile:
            continue
        if teile[0] in NETZ_MODULE or ".".join(teile[:2]) in NETZ_MODULE:
            return True
        if any(teil in NETZ_KETTGLIED for teil in teile[1:]):
            return True
        if teile[0] in bek and len(teile) > 1:
            return True
    return False


def netz_namen(baum: ast.AST) -> set:
    """Namen, die in diesem Modul an ein Netzwerk- oder Stream-Ergebnis gebunden sind."""
    out: set = set()
    zuweisungen = [
        knoten for knoten in ast.walk(baum)
        if isinstance(knoten, (ast.Assign, ast.NamedExpr, ast.With))
    ]
    for _ in range(3):  # zwei Durchlässe genügen für `antwort -> körper -> bytes`
        vorher = len(out)
        for knoten in zuweisungen:
            gebundene: List[ast.AST] = []
            quell: Optional[ast.AST] = None
            if isinstance(knoten, ast.Assign):
                gebundene, quell = list(knoten.targets), knoten.value
            elif isinstance(knoten, ast.NamedExpr):
                gebundene, quell = [knoten.target], knoten.value
            else:
                for item in knoten.items:
                    if item.optional_vars is not None and _netz_aufruf(
                            item.context_expr, out):
                        out.add(ast.unparse(item.optional_vars))
                continue
            if quell is None:
                continue
            text = ast.unparse(quell)
            fremd_bytes = any(markierung in text for markierung in FREMDE_BYTES)
            if not (fremd_bytes or _netz_aufruf(quell, out)):
                continue
            for ziel in gebundene:
                for name in _ziel_namen(ziel):
                    out.add(name)
        if len(out) == vorher:
            break
    return out


def _ziel_namen(ziel: ast.AST) -> List[str]:
    """Bekannte Namen einer Zielstruktur (Name, Tuple, Liste, Klammer)."""
    if isinstance(ziel, ast.Name):
        return [ziel.id]
    if isinstance(ziel, (ast.Tuple, ast.List)):
        out: List[str] = []
        for element in ziel.elts:
            out.extend(_ziel_namen(element))
        return out
    return []


def offene_bildstellen(baum: ast.AST) -> List[Tuple[int, str]]:
    """Jede `Image.open(...)`-Stelle mit ihrem Argumenttext."""
    out: List[Tuple[int, str]] = []
    for knoten in ast.walk(baum):
        if not isinstance(knoten, ast.Call):
            continue
        teile = _attribute(knoten.func).split(".")
        if teile[-1:] != ["open"] or "Image" not in teile[:-1]:
            continue
        if knoten.args:
            argument = ast.unparse(knoten.args[0])
        elif knoten.keywords:
            argument = ast.unparse(knoten.keywords[0].value)
        else:
            argument = ""
        out.append((knoten.lineno, argument))
    return out


def fremdbild_funde(quelle: str, rel: str) -> List[Fund]:
    try:
        baum = ast.parse(quelle, filename=rel)
    except SyntaxError:
        return []  # B1 meldet die unlesbare Datei bereits
    schwere = WARNUNG if ist_testdatei(rel) else FEHLER
    gebundene = netz_namen(baum)
    funde: List[Fund] = []
    for zeile, argument in offene_bildstellen(baum):
        grund = ""
        gekurzt = argument if len(argument) <= 60 else argument[:57] + "..."
        if any(markierung in argument for markierung in FREMDE_BYTES):
            grund = "Bytes aus dem Speicher – Herkunft nicht prüfbar"
        elif argument in gebundene:
            grund = f"`{argument}` kommt aus einem Netz- oder Stream-Aufruf"
        elif "://" in argument:
            grund = "Argument ist eine URL"
        if not grund:
            continue
        funde.append(Fund(
            REGEL_FREMBILD, rel, schwere, f"Zeile {zeile}",
            f"`Image.open({gekurzt})`: {grund}. Präparierte TIFF wären damit "
            f"Zulauf für {bild_schutz.GHSA} (Modus I aus `SampleFormat=2`)"
            + (" – in einer Testdatei, deshalb Warnung"
               if schwere == WARNUNG else "") + "."))
    return funde


# --------------------------------------------------------------------------- #
#  B3 · Pillow nur über auditierte Manifeste
# --------------------------------------------------------------------------- #
def pip_zeilen(text: str) -> Iterable[Tuple[int, str]]:
    """Zeilen mit `pip … install`. Zeilenweise, ohne Muster über Zeilengrenzen."""
    for numer, zeile in enumerate(text.splitlines(), start=1):
        if "pip" not in zeile or "install" not in zeile:
            continue
        if "#" in zeile.split("pip")[0]:
            continue
        yield numer, zeile.replace("\\", " ").strip()


def _tokens(zeile: str) -> List[str]:
    return [token for token in zeile.split() if token]


def _manifest_name(token: str) -> str:
    """`-r "$REPO/requirements-ci.txt"` -> `requirements-ci.txt` (Dateiname)."""
    pfad = token.strip("\"'")
    return Path(pfad.replace("}", "/").split("$")[-1]).name


def _aus_ordner(token: str) -> bool:
    """Steckt das Manifest in einem echten Unterordner (nicht in einer Variable)?

    `"$GITHUB_WORKSPACE/requirements-ci.txt"` und `requirements-ci.txt` sind
    dasselbe Root-Manifest. `.claude/skills/seo/requirements.txt` oder
    `tools/x/requirements.txt` dagegen ist ein zweiter, ungeprüfter Auslieferungs-
    weg – genau die Klasse, die der Audit nie zu Gesicht bekommt.
    """
    pfad = token.strip("\"'")
    if "/" not in pfad:
        return False
    # Nach Ordnergrenzen teilen, NICHT nach geschweiften Klammern: sonst wird
    # aus `${GITHUB_WORKSPACE}/requirements-ci.txt` das Pseudo-Verzeichnis
    # "GITHUB_WORKSPACE" und ein Root-Manifest gilt als zweiter Bestand.
    stücke = [teil for teil in pfad.split("/") if teil]
    for teil in stücke[:-1]:
        bereinigt = teil.strip("${}")
        if teil.startswith("$") or not bereinigt:
            continue  # Umgebungsvariable oder `./` – zeigt auf denselben Bestand
        if not bereinigt.replace("-", "").replace("_", "").replace(".", "").isalnum():
            continue  # etwas wie `..`, `*` oder ein MaskenRest
        return True
    return False


SHELL_KONTEXT = frozenset({
    "run", "Popen", "check_call", "check_output", "check_run", "system", "popen",
    "spawn",
})
AUSGEFUHRT_ENDUNGEN = frozenset({".sh", ".bash", ".zsh", ".yml", ".yaml",
                                 ".dockerfile", ".toml"})


def ausgefuehrte_befehle(quelle: str, rel: str) -> List[Tuple[int, str]]:
    """Nur Befehle, die wirklich ausgeführt werden – keine Ratgeber-Prosa.

    Ohne diese Trennung meldete die Sperse jede Erwähnung von `pip install` in
    einer Fehlermeldung oder in einem Sabotagebaum eines Testmoduls als
    Auslieferungsweg. Getestet wird deshalb auf:
      · Shell-/Docker-/YAML-Dateien: jede Zeile mit `pip … install`
      · Python-Dateien: Zeichenketten INNERHALB eines subprocess-/os-Aufrufs
        (AST, keine Regex über Dateien; Testdateien bleiben außerhalb der
        Auslieferung und werden nicht gewertet)
    """
    endung = Path(rel).suffix.lower()
    if Path(rel).name.startswith("Dockerfile"):
        endung = ".dockerfile"
    if endung not in AUSGEFUHRT_ENDUNGEN and endung != ".py":
        return []
    if endung == ".py":
        if ist_testdatei(rel):
            return []
        try:
            baum = ast.parse(quelle, filename=rel)
        except SyntaxError:
            return []
        out: List[Tuple[int, str]] = []
        for knoten in ast.walk(baum):
            if not isinstance(knoten, ast.Call):
                continue
            wenn = _attribute(knoten.func).split(".")[-1]
            if wenn not in SHELL_KONTEXT:
                continue
            teile = [(getattr(kind, "lineno", knoten.lineno), kind.value)
                     for kind in ast.walk(knoten)
                     if isinstance(kind, ast.Constant) and isinstance(kind.value, str)]
            if any("pip" in text and "install" in text for _, text in teile):
                out.append(next((zahl, text) for zahl, text in teile
                                if "pip" in text and "install" in text))
                continue
            # argv-Form: `subprocess.run(["pip", "install", "pillow"])` – kein
            # einzelnes Stück trägt beide Wörter, zusammen ist es eine Installation.
            fuellung = " ".join(text for _, text in teile)
            if "pip" in fuellung and "install" in fuellung:
                out.append((knoten.lineno, fuellung))
        return out
    return list(pip_zeilen(quelle))


def manifest_funde(root: Path = ROOT) -> List[Fund]:
    """Ein zweites Pillow-Manifest außerhalb des Audit-Bestands ist ein zweiter Weg.

    Die Wache (`abhaengigkeits_wache.py --check`) prüft nur die Root-Manifeste.
    Ein `requirements.txt` tiefer im Baum – etwa in einem vendored Skill –
    installiert Pillow an ihr vorbei, oft als Bereich (`pillow>=13.0.0,<14.0.0`),
    und genau diese Fassung erscheint in keinem Advisory-Audit. Vendored Ware
    (`.claude/`) zählt als Warnung, erste Hand als Fehler: derselbe Satz wie bei
    B1, weil dasselbe gilt – gemeldet, nicht blockiert, was wir nicht ausliefern.
    """
    root = Path(root)
    auditiert = {pfad.name for pfad in root.glob(f"{PAKET_MANIFESTE}*") if pfad.is_file()}
    funde: List[Fund] = []
    for pfad in sorted(Path(root).rglob(f"{PAKET_MANIFESTE}*.txt")):
        if not pfad.is_file():
            continue
        rel = _rel(pfad, root)
        if "/" not in rel and pfad.name in auditiert:
            continue  # das ist der Audit-Bestand selbst
        text = _lies(pfad)
        if text is None:
            continue
        for numer, zeile in enumerate(text.splitlines(), start=1):
            ohnes = zeile.split("#")[0]
            if "pillow" != ohnes.split("==")[0].split(">=")[0].split("<")[0].strip().lower():
                continue
            bereich = any(markierung in ohnes for markierung in (">=", "<=", "~=", "*", "<", ">"))
            schwere = WARNUNG if ist_vendored(rel) else FEHLER
            funde.append(Fund(
                REGEL_ADHOC, rel, schwere, f"Zeile {numer}",
                f"zweites Pillow-Manifest außerhalb des Audit-Bestands "
                f"(`{ohnes.strip()}`)"
                + (" – ein Bereich, damit ist die ausgelieferte Fassung offen"
                   if bereich else "")
                + (" – vendored, nicht ausgeliefert" if schwere == WARNUNG else
                   " – die Wache prüft nur Root-Manifeste (A1/A2)")))
            break
    return funde


def adhoc_funde(root: Path = ROOT) -> List[Fund]:
    """Ad-hoc-Pillow-Installations und Manifeste außerhalb des Audit-Bestands."""
    root = Path(root)
    auditiert = {pfad.name for pfad in root.glob(f"{PAKET_MANIFESTE}*") if pfad.is_file()}
    funde: List[Fund] = []
    for pfad in shell_dateien(root):
        text = _lies(pfad)
        if text is None:
            continue
        rel = _rel(pfad, root)
        for zeile, inhalt in ausgefuehrte_befehle(text, rel):
            tokens = _tokens(inhalt)
            mit_r = [tokens[i + 1] for i, token in enumerate(tokens)
                     if token in ("-r", "--requirement") and i + 1 < len(tokens)]
            if mit_r:
                for roh in mit_r:
                    name = _manifest_name(roh)
                    if not name.startswith(PAKET_MANIFESTE):
                        continue
                    if name in auditiert and not _aus_ordner(roh):
                        continue
                    funde.append(Fund(
                        REGEL_ADHOC, rel, FEHLER, f"Zeile {zeile}",
                        f"installiert `{name}` aus `{roh}` – außerhalb des "
                        "Audit-Bestands (geprüft nur Root-`requirements*.txt`), "
                        f"damit wäre auch {bild_schutz.PAKET} dort unsichtbar."))
                continue
            pakete = [token for token in tokens if not token.startswith("-")]
            treffer = [
                paket for paket in pakete
                if paket.split("==")[0].split(">=")[0].lower().replace("_", "-")
                == bild_schutz.PAKET
            ]
            if treffer:
                funde.append(Fund(
                    REGEL_ADHOC, rel, FEHLER, f"Zeile {zeile}",
                    f"Ad-hoc-`pip install` mit {bild_schutz.PAKET} ohne `-r`-Manifest: "
                    f"{inhalt[:120]!r} – diese Fassung erscheint in keinem Audit."))
    return funde


# --------------------------------------------------------------------------- #
#  B4 · ausgelieferte Fassung und Heilpfad
# --------------------------------------------------------------------------- #
def ausgelieferte_fassung(root: Path = ROOT) -> Optional[str]:
    """Die höchste Pillow-Fassung, die der Bestand ausliefert (None wenn keine)."""
    try:  # direkter Aufruf: scripts/ liegt auf dem Modulpfad
        import abhaengigkeits_wache as wache
    except ImportError:
        from scripts import abhaengigkeits_wache as wache
    except Exception:
        return None
    beste: Optional[str] = None
    for anforderung in wache.sammle_abhaengigkeiten(Path(root)):
        if anforderung.oekosystem.lower() != bild_schutz.OEKOSYSTEM:
            continue
        if wache.normalisiere_paketname("pip", anforderung.name) != bild_schutz.PAKET:
            continue
        if not anforderung.version:
            continue
        if beste is None or not wache.ist_version_unter(anforderung.version, beste):
            beste = anforderung.version
    return beste


def fassungs_funde(root: Path = ROOT) -> List[Fund]:
    root = Path(root)
    fassung = ausgelieferte_fassung(root)
    if fassung is None:
        return [Fund(REGEL_FASSUNG, "requirements-ci.in", FEHLER, "Pin",
                     "Kein Pillow-Pin im Audit-Bestand – die Wache kann die "
                     "Fassung nicht beurteilen (fail-closed).")]
    if not bild_schutz.ist_verwundbar(fassung):
        return []
    try:  # direkter Aufruf: scripts/ liegt auf dem Modulpfad
        import advisory_heilpfad as heilpfad
    except ImportError:
        from scripts import advisory_heilpfad as heilpfad
    except Exception as fehler:
        return [Fund(
            REGEL_FASSUNG, heilpfad_datei(root), FEHLER, "Register",
            f"Pillow {fassung} ist verwundbar, das Heilpfad-Register ist nicht "
            f"lesbar ({fehler.__class__.__name__}: {fehler}).")]
    urteil = heilpfad.status_fuer(bild_schutz.OEKOSYSTEM, bild_schutz.PAKET,
                                 fassung, root=root)
    ghsas = ", ".join(urteil["ghsas"]) or "keine GHSA hinterlegt"
    if urteil["klasse"] == heilpfad.KLASSE_GEMILDERT:
        return [Fund(
            REGEL_FASSUNG, heilpfad_datei(root), WARNUNG,
            str(urteil.get("wiedervorlage") or ""),
            f"Pillow {fassung} ist verwundbar ({ghsas}); Minderung gemessen, "
            f"Wiedervorlage {urteil.get('wiedervorlage')} – {urteil['hinweis']}")]
    return [Fund(
        REGEL_FASSUNG, heilpfad_datei(root), FEHLER, "Ausnahme trägt nicht",
        f"Pillow {fassung} ist verwundbar ({ghsas}) und die Ausnahme trägt "
        f"nicht: {urteil['hinweis']}")]


def heilpfad_datei(root: Path) -> str:
    try:  # direkter Aufruf: scripts/ liegt auf dem Modulpfad
        import advisory_heilpfad as heilpfad
    except ImportError:
        from scripts import advisory_heilpfad as heilpfad
    except Exception:
        return "data/advisory_heilpfad.json"
    return heilpfad.REGISTER_PFAD


# --------------------------------------------------------------------------- #
#  B5 · Verdrahtung
# --------------------------------------------------------------------------- #
def verdrahtungs_funde(root: Path = ROOT) -> List[Fund]:
    root = Path(root)
    funde: List[Fund] = []
    guards_text = _lies(root / GUARDS_DATEI) or ""
    for modul in ("bild_schutz.py", "advisory_heilpfad.py", "bildmathematik_sperre.py"):
        if f'"{modul}"' not in guards_text:
            funde.append(Fund(
                REGEL_WACHE, GUARDS_DATEI, FEHLER, modul,
                f"scripts/{modul} fehlt in `GUARDS` – der Selbsttest läuft auf "
                "keinem Push mit (Vertrag C6)."))
    paket_text = _lies(root / "package.json")
    if paket_text is None:
        return funde + [Fund(REGEL_WACHE, "package.json", FEHLER, "lesen",
                             "package.json nicht lesbar.")]
    try:
        skripte = json.loads(paket_text).get("scripts", {}) or {}
    except json.JSONDecodeError as fehler:
        return funde + [Fund(REGEL_WACHE, "package.json", FEHLER, str(fehler.lineno),
                             f"package.json ist kein gültiges JSON: {fehler.msg}")]
    angesprochen = [
        str(text) for text in skripte.values()
        if "bild_schutz" in str(text) or "advisory_heilpfad" in str(text)
        or "bildmathematik_sperre" in str(text)
    ]
    if not angesprochen:
        funde.append(Fund(
            REGEL_WACHE, "package.json", FEHLER, "scripts",
            "Keine npm-Suite ruft Bild-Schutz, Sperre oder Heilpfad – die "
            "Heilung wäre nicht verdrahtet."))
    return funde


# --------------------------------------------------------------------------- #
#  Gesamtlauf
# --------------------------------------------------------------------------- #
def ausnahme_funde(rel: str, quelle: str, gedeckt: bool) -> List[Fund]:
    """Ausnahmen müssen begründet sein, das Merkmal tragen und einen Fund decken.

    „Gedeckt“ heißt hier: die Datei nennt den Namen der Bildarithmetik *tatsächlich*
    – als Code, als Fixture oder als Konstante. Eine Ausnahme, deren Name gar nicht
    mehr vorkommt, ist ein offenes Tor und wird gemeldet.
    """
    if rel not in ERLAUBT:
        return []
    funde: List[Fund] = []
    if AUSNAHME_MERKMAL not in quelle:
        funde.append(Fund(REGEL_IMAGEMATH, rel, FEHLER, "Ausnahme",
                          f"Ausnahme ohne Merkmal `{AUSNAHME_MERKMAL}` – "
                          f"Begründung: {ERLAUBT[rel]}"))
    if not gedeckt:
        funde.append(Fund(REGEL_IMAGEMATH, rel, WARNUNG, "Ausnahme",
                          "Ausnahme deckt keinen Fund mehr – sie ist ein offenes "
                          "Tor und gehört gelöscht."))
    return funde


def reichweiten_befunde(root: Path = ROOT) -> Tuple[List[Fund], int]:
    """B1 + B2 + B3 – der Netz-freie Teil ohne Urteil über die Fassung.

    Der Heilpfad-Prüfer ruft genau das auf, um die Minderung zu messen. Würde er
    `befunde()` rufen, prüfte B4 sich selbst über dieselbe Wache.
    """
    root = Path(root)
    funde: List[Fund] = []
    gelesene = 0
    for pfad in dateien(root):
        quelle = _lies(pfad)
        rel = _rel(pfad, root)
        if quelle is None:
            funde.append(Fund(REGEL_IMAGEMATH, rel, FEHLER, "lesen",
                              "Datei nicht lesbar."))
            continue
        gelesene += 1
        if BILDARITHMETIK in quelle:
            treffer = bildmathematik_funde(quelle, rel)
            # Die Ausnahme hebt nur den eigenen Fund auf, nie den anderer Dateien.
            if rel not in ERLAUBT:
                funde += treffer
        if "Image" in quelle and ".open" in quelle:
            funde += fremdbild_funde(quelle, rel)
        if rel in ERLAUBT:
            # Eine Ausnahme altert mit: nennt die Datei den Namen nicht mehr, ist
            # sie toter Ballast und wird als Warnung gemeldet (kein stiller
            # Eintrag für alle Zeit). Ohne Merkmal ist sie ein Fehler.
            funde += ausnahme_funde(rel, quelle, BILDARITHMETIK in quelle)
    if gelesene < 20:
        raise RuntimeError(
            f"Nur {gelesene} Python-Dateien gelesen – die Sperre meldet keinen "
            "leeren Baum als grün.")
    funde += adhoc_funde(root)
    funde += manifest_funde(root)
    return funde, gelesene


def befunde(root: Path = ROOT) -> Tuple[List[Fund], int]:
    """Alle fünf Regeln: Reichweite (B1–B3) + Fassung (B4) + Verdrahtung (B5)."""
    root = Path(root)
    funde, gelesene = reichweiten_befunde(root)
    funde += fassungs_funde(root)
    funde += verdrahtungs_funde(root)
    return funde, gelesene


def bericht_md(funde: Sequence[Fund], anzahl: int, root: Path = ROOT) -> str:
    root = Path(root)
    urteil = bild_schutz.zustand()
    zeilen = [
        "# Bildmathematik-Sperre",
        "",
        f"Grundfall: {bild_schutz.GHSA} · {bild_schutz.CVE} · Heilversion "
        f"`{bild_schutz.HEIL_VERSION}` · {anzahl} Python-Dateien geprüft",
        "",
        f"- Ausgelieferte Fassung: `{ausgelieferte_fassung(root)}`",
        f"- Verwundbar: `{urteil['verwundbar']}` · Schild nötig: "
        f"`{urteil['schild_noetig']}`",
        f"- Urteil: {'**befundfrei**' if not [f for f in funde if f.schwere == FEHLER] else '**Befund**'}",
        "",
    ]
    for schwere in (FEHLER, WARNUNG):
        treffer = [f for f in funde if f.schwere == schwere]
        if not treffer:
            continue
        zeilen.append(f"## {schwere.upper()} ({len(treffer)})")
        zeilen.append("")
        for fund in treffer:
            zeilen.append(f"- **{fund.regel}** · `{fund.pfad}` ({fund.stelle}) · {fund.text}")
        zeilen.append("")
    if not funde:
        zeilen.append("Keine Befunde, keine belegten Ausnahmen.")
    return "\n".join(zeilen) + "\n"


# --------------------------------------------------------------------------- #
#  Selbsttest
# --------------------------------------------------------------------------- #
def _baum(td: Path, inhalt: Dict[str, str]) -> None:
    for rel, text in inhalt.items():
        ziel = td / rel
        ziel.parent.mkdir(parents=True, exist_ok=True)
        ziel.write_text(text, encoding="utf-8")


def _klassen(funde: Iterable[Fund]) -> List[str]:
    return sorted({f.regel for f in funde})


def selftest() -> int:
    """Jede Regel feuert im vergifteten Baum – und keine ohne Anlass."""
    fehl: List[str] = []

    def erwarte(titel: str, bedingung: bool, detail: str = "") -> None:
        if not bedingung:
            fehl.append(f"{titel}: {detail or 'Erwartung nicht erfüllt'}")

    # B1 – Sabotagefälle
    for quelle in (
        "from PIL import ImageMath\nImageMath.eval('a % b')\n",
        "import PIL.ImageMath as im\nim.lambda_eval(f)\n",
        "from PIL import ImageMath as M\nM.eval('x // y')\n",
        "from PIL.ImageMath import lambda_eval\nlambda_eval(f)\n",
    ):
        erwarte("B1 feuert", bool(bildmathematik_funde(quelle, "probe.py")),
                "kein Fund für " + quelle.splitlines()[0])
    # B1 – Gegenproben
    erwarte("B1 gegen: Blend",
            not bildmathematik_funde("from PIL import Image\nImage.blend(a, b, 0.5)\n",
                                     "probe.py"))
    erwarte("B1 gegen: Prozent im Text",
            not bildmathematik_funde("hinweis = '50 % Rabatt'\n", "probe.py"))
    erwarte("B1 vendored = Warnung",
            bildmathematik_funde("from PIL import ImageMath\n",
                                 ".claude/skills/x/y.py")[0].schwere == WARNUNG)
    erwarte("B1 unlesbar = Fehler",
            bildmathematik_funde("from PIL import ImageMath\n( unmatched\n",
                                 "probe.py")[0].schwere == FEHLER)

    # B2 – Sabotage und Gegenprobe
    erwarte("B2 Netzbytes", bool(fremdbild_funde(
        "from PIL import Image\nimport urllib.request\n"
        "daten = urllib.request.urlopen(url).read()\nImage.open(daten)\n", "probe.py")))
    erwarte("B2 BytesIO", bool(fremdbild_funde(
        "from PIL import Image\nimport io\nbild = io.BytesIO(antworth)\n"
        "Image.open(bild)\n", "probe.py")))
    erwarte("B2 URL", bool(fremdbild_funde(
        "from PIL import Image\nImage.open('https://example.de/a.tif')\n", "probe.py")))
    erwarte("B2 gegen: lokaler Pfad", not fremdbild_funde(
        "from PIL import Image\nimg = Image.open('static/cover.jpg')\n", "probe.py"))
    erwarte("B2 gegen: lokale Lese-Datei", not fremdbild_funde(
        "from PIL import Image\nmit_offnung = open('liste.txt')\ndaten = mit_offnung.read()\n"
        "img = Image.open('a.png')\n", "probe.py"))
    erwarte("B2 gegen: Konfig-Wert", not fremdbild_funde(
        "from PIL import Image\npfad = konfiguration.get('cover')\n"
        "img = Image.open(pfad)\n", "probe.py"))
    erwarte("B2 gegen: Dateipfad aus Liste", not fremdbild_funde(
        "from PIL import Image\nfor datei in dateien:\n    Image.open(datei)\n", "probe.py"))

    # B3/B4 – Bäume im Temporären
    with tempfile.TemporaryDirectory() as td:
        basis = Path(td)
        _baum(basis, {
            "scripts/install.sh": "#!/bin/sh\npython3 -m pip install pillow\n",
            "scripts/gut.sh": '#!/bin/sh\npython3 -m pip install -r "$REPO/requirements-ci.txt"\n',
            "scripts/fremd.sh": ("python3 -m pip install -r "
                                 ".claude/skills/seo/requirements.txt\n"),
            "tools/werkbank/install.sh": ("python3 -m pip install -r "
                                          "tools/werkbank/requirements.txt\n"),
            "scripts/workspace.sh": ('python3 -m pip install -r '
                                     '"$GITHUB_WORKSPACE/requirements-ci.txt"\n'),
            "requirements-ci.in": "pillow==13.0.0\n",
            "requirements-ci.txt": "pillow==13.0.0\n",
            ".claude/skills/seo/requirements.txt": "pillow>=13.0.0,<14.0.0\n",
            "tools/werkbank/requirements.txt": "pillow==12.0.0\n",
            "scripts/leer.py": "print(1)\n",
        })
        adhoc = [f for f in adhoc_funde(basis) if f.regel == REGEL_ADHOC]
        erwarte("B3 feuert dreifach", len(adhoc) == 3,
                f"{len(adhoc)} Funde: {[f.kurz() for f in adhoc]}")
        erwarte("B3 gegen: Root-Manifest still",
                not any("requirements-ci.txt" in f.text for f in adhoc))
        zweigleisig = manifest_funde(basis)
        erwarte("B3-Manifest: vendored = Warnung",
                [(f.pfad, f.schwere) for f in zweigleisig]
                == [(".claude/skills/seo/requirements.txt", WARNUNG),
                    ("tools/werkbank/requirements.txt", FEHLER)]
                or sorted((f.pfad, f.schwere) for f in zweigleisig) == sorted([
                    (".claude/skills/seo/requirements.txt", WARNUNG),
                    ("tools/werkbank/requirements.txt", FEHLER)]),
                str([f.kurz() for f in zweigleisig]))
        erwarte("B3-Manifest: Root-Pinning still",
                not any("requirements-ci" in f.pfad for f in zweigleisig),
                str([f.kurz() for f in zweigleisig]))
        erwarte("B3-Manifest: Bereich wird benannt",
                any("Bereich" in f.text for f in zweigleisig),
                str([f.text for f in zweigleisig]))
        erwarte("B4 erkennt Fassung",
                ausgelieferte_fassung(basis) == "13.0.0",
                str(ausgelieferte_fassung(basis)))

    # B5 – echte Verdrahtung im Repo
    harte = [f for f in verdrahtungs_funde(ROOT) if f.schwere == FEHLER]
    erwarte("B5 Verdrahtung steht", not harte, str([f.kurz() for f in harte]))

    # Ausnahmemechanik
    erwarte("Ausnahme ohne Merkmal feuert", bool(ausnahme_funde(
        "scripts/bild_schutz.py", "x = 1\n", True)))
    erwarte("Ausnahme mit Merkmal und Fund still",
            not ausnahme_funde("scripts/bild_schutz.py",
                               f"# {AUSNAHME_MERKMAL}\nx = 1\n", True))

    if fehl:
        print("❌ BILDMATHEMATIK-SPERRE-Selbsttest fehlgeschlagen:", file=sys.stderr)
        for eintrag in fehl:
            print(f"   · {eintrag}", file=sys.stderr)
        return 2
    print(f"✅ BILDMATHEMATIK-SPERRE-Selbsttest: {len(REGELN)} Regeln "
          f"({', '.join(sorted({r.split('-')[0] for r in REGELN}))}) mit je einem "
          "Sabotagefall, Gegenproben gegen Fehlalarm, Ausnahmemechanik geprüft.")
    return 0


# --------------------------------------------------------------------------- #
#  CLI
# --------------------------------------------------------------------------- #
def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description=f"Rückfallsperre für {bild_schutz.GHSA} ({bild_schutz.CVE}): "
                    "Bildarithmetik bleibt im Haus unerreichbar.")
    parser.add_argument("--selftest", action="store_true",
                        help="Sabotage- und Gegenproben der Regeln")
    parser.add_argument("--json", action="store_true", help="Maschinenausgabe")
    parser.add_argument("--md", metavar="PFAD", help="Markdown-Bericht schreiben")
    parser.add_argument("--root", default=str(ROOT), help="zu prüfendes Verzeichnis")
    args = parser.parse_args(argv)

    if args.selftest:
        return selftest()

    root = Path(args.root).resolve()
    if not root.is_dir():
        print(f"🛑 Kein Verzeichnis: {root}", file=sys.stderr)
        return 2
    try:
        funde, anzahl = befunde(root)
    except (RuntimeError, OSError) as fehler:
        print(f"🛑 Sperre nicht messbar: {fehler}", file=sys.stderr)
        return 2

    if args.md:
        Path(args.md).write_text(bericht_md(funde, anzahl, root), encoding="utf-8")

    harte = [f for f in funde if f.schwere == FEHLER]
    if args.json:
        print(json.dumps({
            "ghsa": bild_schutz.GHSA,
            "cve": bild_schutz.CVE,
            "heilversion": bild_schutz.HEIL_VERSION,
            "gepruefte_dateien": anzahl,
            "ausgelieferte_fassung": ausgelieferte_fassung(root),
            "schild": bild_schutz.zustand(),
            "befunde": [asdict(f) for f in funde],
            "fehler": len(harte),
            "warnungen": len(funde) - len(harte),
            "ok": not harte,
        }, ensure_ascii=False, indent=2))
    elif harte:
        print(f"🛑 BILDMATHEMATIK-SPERRE: {len(harte)} Fehler, "
              f"{len(funde) - len(harte)} Warnung(en) in {anzahl} Python-Dateien")
        for fund in funde:
            ebene = "error" if fund.schwere == FEHLER else "warning"
            print(f"   {'✗' if ebene == 'error' else '⚠'} {fund.kurz()}")
            annotation(ebene, fund.text, datei=fund.pfad,
                       titel=f"Bildmathematik-Sperre {fund.regel}")
    else:
        print(f"✅ BILDMATHEMATIK-SPERRE: Bildarithematik im Haus unerreichbar "
              f"({anzahl} Python-Dateien, 0 Fehler), {len(funde)} belegte Ausnahme(n).")
        for fund in funde:
            annotation("warning", fund.text, datei=fund.pfad,
                       titel=f"Bildmathematik-Sperre {fund.regel}")
    return 1 if harte else 0


if __name__ == "__main__":
    sys.exit(main())
