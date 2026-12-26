#!/usr/bin/env python3
"""Pillow-Wache – der Rückfallweg zu Code-Scanning-Alert Nr. 89 ist gesperrt.

WARUM DIESE WACHE EXISTIERT (26.12.2026)
----------------------------------------
Gemeldet wurde ein Absturz, kein Schönheitsfehler: `ImageMath` teilt und
modulo-rechnet auf Modus-„I“-Bildern in C; für `INT32_MIN / -1` und
`INT32_MIN % -1` löst `idiv` eine Hardware-Ausnahme aus (SIGFPE, Exit 136,
Core-Dump). Der Fix existiert nur auf Pillows `main` (PR #10641 und die
Härtungsserie vom 23.12.2026); **13.0.0 ist die neueste Freigabe und weiter
betroffen**. Es gibt also keinen Pin, auf den man ausweichen könnte.

`scripts/pillow_haertung.py` repariert die Semantik im laufenden Prozess.
Eine Reparatur ohne Wächter ist ein Zustand, kein Vertrag – deshalb prüft
diese Wache vier Dinge bei jedem Push, ohne Netz, ohne SARIF, ohne API:

P0-SYNTAX       Ein Python-Modul ist nicht lesbar. Unlesbar ist fail-closed
                ein Befund, niemals „sauber“.
P1-C-ENGINE     Jemand importiert `PIL._imagingmath` direkt. Dieser Weg
                umgeht jede Python-Ebene – auch die Härtung. Es gibt keinen
                Anwendungsfall in diesem Repo.
P2-HÄRTUNG      Jedes Modul, das Pillow importiert, installiert vorher die
                Härtung (`pillow_haertung.installiere()`), und zwar vor dem
                ersten `PIL`-Import auf Modulebene. Ohne diese Zeile ist der
                Prozess ungeschützt, sobald ein Aufrufer ImageMath benutzt.
P3-VERTRAG      `data/pillow_schutz_vertrag.json` nennt Paket, Pin, Upstream-
                Fix, Härtung, Besitzer und Schließpfad. Solange keine
                Freigabe den Fix enthält, muss der ausgelieferte Pin dort
                als betroffen stehen. Sobald eine Freigabe ihn enthält, muss
                der Pin **mindestens** diese Fassung sein – der Vertrag
                erzwingt den Versionswechsel, statt ihn zu erinnern.
P4-LAUFZEIT     Die Eichprobe der Meldung läuft zweimal in Kindprozessen:
                mit Härtung (muss durchlaufen und die Fix-Werte liefern) und
                ohne Härtung. Deren Ausgang ist die Messung des IST-Zustands:
                · SIGFPE  → die Umgebung ist betroffen, die Härtung trägt.
                · sauber  → die Umgebung ist bereits geheilt. Dann müssen
                            Vertrag und Pin das belegen, sonst ist der
                            Vertrag veraltet und die Wache rot.
                Fehlt Pillow ganz, ist das eine STÖRUNG (Exit 2), kein
                Freibrief: ungeprüft ist nicht sauber (Vertrag C34).
P5-FREIGABE     Der Freigabe-Radar (`--online`) fragt den Advisory-Feed zu
                genau den GHSA-Kennungen aus dem Vertrag – derselbe Datensatz,
                aus dem Dependabot den Alert führt. Meldet der Feed eine
                gepatchte Fassung, wird die Wache rot, bis Pin und Vertrag
                nachgezogen sind. Ohne Netz läuft die Regel nicht und sagt
                das als Hinweis; ein Netzfehler bei `--online` ist STÖRUNG.
P6-RUECKBAU     Die Härtung ist eine Brücke, kein Denkmal. Sobald die
                Umgebung den Fix selbst trägt (P4 sauber) oder der Vertrag
                `haertung_aktiv: false` setzt, verlangt diese Regel den
                Rückbau: kein Modul darf `installiere()` noch aufrufen, und
                eine betroffene Umgebung bei zurückgebauter Härtung ist ein
                Befund, kein Zustand.

LEBENSZYKLUS (eine Wahrheit, zwei Richtungen)
    haertung_aktiv=true  · Messung SIGFPE  → grün (Brücke trägt)
    haertung_aktiv=true  · Messung sauber  → P6: Rückbau fällig
    haertung_aktiv=false · Messung sauber  → grün (Zielzustand erreicht)
    haertung_aktiv=false · Messung SIGFPE  → P6: Vertrag behauptet Sicherheit

BEWUSSTE GRENZEN
----------------
* Die Wache urteilt über **dieses** Repository. Sie ersetzt nicht CodeQLs
  Sicht auf Pillow selbst und nicht den Upstream-Prozess.
* P2 prüft statisch, dass die Härtung installiert wird – nicht, dass sie
  wirkt. Das beweist P4 in einem echten Kindprozess, bei jedem Lauf.
* Andere undefinierte C-Klassen in `ImageMath` (`neg`/`abs` von INT32_MIN,
  Überläufe, Schiebeweiten) lösen keine Hardware-Ausnahme aus; sie gehören
  zum selben Upstream-Strang und werden mit dem Pin nachgezogen (P3).

AUFRUF
------
    python3 scripts/pillow_wache.py                    # Bestand prüfen (Exit 0/1/2)
    python3 scripts/pillow_wache.py --json             # maschinenlesbar
    python3 scripts/pillow_wache.py --online           # + Freigabe-Radar (Netz)
    python3 scripts/pillow_wache.py --advisory-datei D # Radar gegen eingefrorene Antwort
    python3 scripts/pillow_wache.py --selftest         # Schärfe- und Gegenproben
    python3 scripts/pillow_wache.py --root DIR         # anderen Baum prüfen

EXIT: 0 = grün · 1 = Befund · 2 = Störung/Werkzeugfehler (fail-closed)
"""
from __future__ import annotations

import argparse
import ast
import datetime
import importlib
import json
import os
import re
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VERTRAG_REL = "data/pillow_schutz_vertrag.json"
REQUIREMENTS_REL = "requirements-ci.txt"
HAERTUNG_REL = "scripts/pillow_haertung.py"

REGEL_SYNTAX = "P0-SYNTAX"
REGEL_C_ENGINE = "P1-C-ENGINE"
REGEL_HAERTUNG = "P2-HAERTUNG"
REGEL_VERTRAG = "P3-VERTRAG"
REGEL_LAUFZEIT = "P4-LAUFZEIT"
REGEL_FREIGABE = "P5-FREIGABE"
REGEL_RUECKBAU = "P6-RUECKBAU"
REGEL_BETRIEBSFREIGABE = "P7-BETRIEBSFREIGABE"
ADVISORY_API = "https://api.github.com/advisories"
GHSA_KENNUNG = re.compile(r"^GHSA(-[0-9a-z]{4}){3}$")
ENTSCHEIDUNGEN = ("erteilt_unter_auflage", "zurueckgenommen")
# Stichworte, die in den Auflagen vorkommen müssen: die Härtung, der Verzicht
# auf Dismissal und der Rückbau sind der Kern der Freigabe – fehlt eines,
# ist es eine Freigabe für etwas anderes.
PFLICHT_AUFLAGEN = ("haertung", "dismiss", "rueckbau")

# Die beiden Werkzeuge der Heilung selbst: Sie *sind* die Härtung bzw. die
# Wache und dürfen Pillow ohne die Importzeile benutzen. Mehr Ausnahmen gibt
# es nicht – eine Ausnahme, die man erweitern kann, ist keine Grenze.
OHNE_HAERTUNGSPFLICHT = frozenset({HAERTUNG_REL, "scripts/pillow_wache.py"})

AUSGESCHLOSSEN = frozenset({
    ".git", "node_modules", ".venv", "venv", "__pycache__", ".mypy_cache",
    ".cache", ".pytest_cache", ".ruff_cache", "public", "resources", "build",
    "dist", ".claude", "themes", "static", "content", "data", "assets",
})
VERSION = re.compile(r"^(?P<major>\d+)\.(?P<minor>\d+)\.(?P<patch>\d+)$")


@dataclass(frozen=True)
class Befund:
    regel: str
    pfad: str
    zeile: int
    text: str

    def kurz(self) -> str:
        return f"{self.regel} {self.pfad}:{self.zeile} – {self.text}"


@dataclass
class Bericht:
    geprueft: int = 0
    funde: list[Befund] = field(default_factory=list)
    hinweise: list[str] = field(default_factory=list)
    pin: str | None = None
    pillow: str | None = None
    laufzeit: dict = field(default_factory=dict)
    freigabe: dict = field(default_factory=dict)
    stoerung: str | None = None

    def json(self) -> dict:
        return {
            "geprueft": self.geprueft,
            "pin": self.pin,
            "pillow": self.pillow,
            "laufzeit": self.laufzeit,
            "freigabe": self.freigabe,
            "stoerung": self.stoerung,
            "hinweise": self.hinweise,
            "funde": [asdict(f) for f in self.funde],
            "ok": not self.funde and not self.stoerung,
        }


# --------------------------------------------------------------------------
# AST-Hilfen
# --------------------------------------------------------------------------
def _modul_von(node: ast.ImportFrom) -> str:
    return node.module or ""


def _importiert_pillow(baum: ast.Module) -> list[tuple[int, bool]]:
    """Alle `PIL`-Importe: (Zeilennummer, auf Modulebene?)."""
    treffer: list[tuple[int, bool]] = []

    class Besuch(ast.NodeVisitor):
        def __init__(self) -> None:
            self.tiefe = 0

        def generic_visit(self, node: ast.AST) -> None:
            ist_funktion = isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda))
            if ist_funktion:
                self.tiefe += 1
            super().generic_visit(node)
            if ist_funktion:
                self.tiefe -= 1

        def visit_Import(self, node: ast.Import) -> None:
            for alias in node.names:
                if alias.name == "PIL" or alias.name.startswith("PIL."):
                    treffer.append((node.lineno, self.tiefe == 0))
            self.generic_visit(node)

        def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
            modul = _modul_von(node)
            if modul == "PIL" or modul.startswith("PIL."):
                treffer.append((node.lineno, self.tiefe == 0))
            self.generic_visit(node)

    Besuch().visit(baum)
    return treffer


def _referenziert(baum: ast.Module, name: str) -> list[int]:
    """Zeilen, in denen `name` als Import oder Attribut/Aufruf vorkommt."""
    zeilen: list[int] = []
    for node in ast.walk(baum):
        if isinstance(node, ast.Import):
            if any(alias.name.split(".")[-1] == name for alias in node.names):
                zeilen.append(node.lineno)
        elif isinstance(node, ast.ImportFrom):
            if _modul_von(node).split(".")[-1] == name:
                zeilen.append(node.lineno)
            if any(alias.name == name for alias in node.names):
                zeilen.append(node.lineno)
        elif isinstance(node, ast.Name) and node.id == name:
            zeilen.append(node.lineno)
        elif isinstance(node, ast.Attribute) and node.attr == name:
            zeilen.append(node.lineno)
    return sorted(zeilen)


def _imagingmath_zugriffe(baum: ast.Module) -> list[int]:
    """Direkte Importe von `PIL._imagingmath` – auch über `importlib`/`__import__`."""
    zeilen: list[int] = []
    for node in ast.walk(baum):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if "_imagingmath" in alias.name:
                    zeilen.append(node.lineno)
        elif isinstance(node, ast.ImportFrom):
            if "_imagingmath" in _modul_von(node) or any(
                    "_imagingmath" in alias.name for alias in node.names):
                zeilen.append(node.lineno)
        elif isinstance(node, ast.Attribute) and node.attr == "_imagingmath":
            zeilen.append(node.lineno)
        elif isinstance(node, ast.Name) and node.id == "_imagingmath":
            zeilen.append(node.lineno)
        elif isinstance(node, ast.Call) and _laedt_modul_dynamisch(node):
            if any(isinstance(arg, ast.Constant) and isinstance(arg.value, str)
                   and "_imagingmath" in arg.value for arg in node.args):
                zeilen.append(node.lineno)
    return sorted(zeilen)


def _laedt_modul_dynamisch(node: ast.Call) -> bool:
    """`__import__("…")` oder `importlib.import_module("…")`?"""
    func = node.func
    if isinstance(func, ast.Name) and func.id == "__import__":
        return True
    return isinstance(func, ast.Attribute) and func.attr == "import_module"


def _installiert_haertung(baum: ast.Module) -> bool:
    """Wird `installiere()` im Modul aufgerufen?"""
    for node in ast.walk(baum):
        if not isinstance(node, ast.Call):
            continue
        func = node.func
        if isinstance(func, ast.Attribute) and func.attr == "installiere":
            return True
        if isinstance(func, ast.Name) and func.id == "installiere":
            return True
    return False


def _dateien(root: Path) -> list[Path]:
    aus: list[Path] = []
    for pfad in sorted(root.rglob("*.py")):
        if any(teil in AUSGESCHLOSSEN for teil in pfad.relative_to(root).parts):
            continue
        aus.append(pfad)
    return aus


# --------------------------------------------------------------------------
# P0/P1/P2 – Quelltext
# --------------------------------------------------------------------------
def pruefe_quelle(root: Path, haertung_aktiv: bool = True) -> Bericht:
    """P0–P2 über den Quelltext.

    `haertung_aktiv=False` dreht P2 um: Dann ist nicht die fehlende Härtung
    der Befund, sondern ihr Überrest (Regel P6).
    """
    bericht = Bericht()
    for pfad in _dateien(root):
        relativ = pfad.relative_to(root).as_posix()
        bericht.geprueft += 1
        try:
            quelle = pfad.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            bericht.funde.append(Befund(
                REGEL_SYNTAX, relativ, 0,
                f"nicht lesbar ({exc.__class__.__name__}) – fail-closed"))
            continue
        try:
            baum = ast.parse(quelle, filename=relativ)
        except SyntaxError as exc:
            bericht.funde.append(Befund(
                REGEL_SYNTAX, relativ, exc.lineno or 0,
                f"nicht parsebar: {exc.msg} – fail-closed"))
            continue

        for zeile in _imagingmath_zugriffe(baum):
            bericht.funde.append(Befund(
                REGEL_C_ENGINE, relativ, zeile,
                "direkter Zugriff auf PIL._imagingmath umgeht die Härtung – "
                "über ImageMath bzw. pillow_haertung arbeiten"))

        if relativ in OHNE_HAERTUNGSPFLICHT:
            continue
        if not haertung_aktiv:
            # Der Vertrag sagt: die Brücke ist zurückgebaut. Dann ist jeder
            # stehengebliebene Aufruf ein Rest, der wieder eingeschaltet
            # werden könnte – und niemand mehr prüft ihn.
            reste = _referenziert(baum, "pillow_haertung")
            if reste:
                bericht.funde.append(Befund(
                    REGEL_RUECKBAU, relativ, reste[0],
                    "Härtung ist laut Vertrag zurückgebaut, dieses Modul ruft "
                    "`installiere()` noch auf – Rückbau abschließen "
                    "(Alert Nr. 89, `rueckbau`)"))
            continue
        pillow_importe = _importiert_pillow(baum)
        if not pillow_importe:
            continue
        haertung_zeilen = _referenziert(baum, "pillow_haertung")
        if not haertung_zeilen:
            bericht.funde.append(Befund(
                REGEL_HAERTUNG, relativ, pillow_importe[0][0],
                "importiert Pillow ohne `pillow_haertung.installiere()` – "
                "die ImageMath-Falle (Alert Nr. 89) bleibt offen"))
            continue
        if not _installiert_haertung(baum):
            bericht.funde.append(Befund(
                REGEL_HAERTUNG, relativ, haertung_zeilen[0],
                "importiert die Härtung, ruft `installiere()` aber nie auf"))
            continue
        auf_modulebene = [zeile for zeile, oben in pillow_importe if oben]
        if auf_modulebene and min(haertung_zeilen) > min(auf_modulebene):
            bericht.funde.append(Befund(
                REGEL_HAERTUNG, relativ, min(auf_modulebene),
                "Pillow wird auf Modulebene importiert, bevor die Härtung "
                "installiert ist – Reihenfolge tauschen"))
    return bericht


# --------------------------------------------------------------------------
# P3 – Pin und Vertrag
# --------------------------------------------------------------------------
def _haertungsmodul():
    """Das Härtungsmodul – als Skript, als Paket und aus der Repo-Wurzel."""
    name = f"{__package__}.pillow_haertung" if __package__ else "pillow_haertung"
    return importlib.import_module(name)


def _version(text: str) -> tuple[int, int, int] | None:
    treffer = VERSION.match(text.strip())
    if not treffer:
        return None
    return (int(treffer.group("major")), int(treffer.group("minor")),
            int(treffer.group("patch")))


def pin_lesen(root: Path = ROOT) -> str | None:
    """Der ausgelieferte Pin aus `requirements-ci.txt` (hashgesperrte Quelle)."""
    pfad = root / REQUIREMENTS_REL
    try:
        text = pfad.read_text(encoding="utf-8")
    except OSError:
        return None
    for zeile in text.splitlines():
        if zeile.startswith("pillow=="):
            return zeile.split("\\")[0].strip().split("==", 1)[1].strip()
    return None


def vertrag_lesen(root: Path = ROOT) -> dict:
    """Liest und prüft den Schutzvertrag. Fehler werden als Befund gemeldet."""
    pfad = root / VERTRAG_REL
    if not pfad.is_file():
        raise ValueError(f"{VERTRAG_REL} fehlt – ohne Vertrag kein Schließpfad")
    try:
        daten = json.loads(pfad.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"{VERTRAG_REL} nicht lesbar: {exc.__class__.__name__}") from exc
    if not isinstance(daten, dict):
        raise ValueError(f"{VERTRAG_REL} ist kein Objekt")
    for schluessel in ("schema", "paket", "haertung", "wache", "upstream",
                       "betroffene_pins", "besitzer", "schliesspfad"):
        if schluessel not in daten:
            raise ValueError(f"{VERTRAG_REL}: Pflichtfeld `{schluessel}` fehlt")
    if daten["schema"] != 1:
        raise ValueError(f"{VERTRAG_REL}: unbekanntes Schema {daten['schema']}")
    if daten["paket"] != "pillow":
        raise ValueError(f"{VERTRAG_REL}: Paket ist {daten['paket']}, erwartet `pillow`")
    upstream = daten["upstream"]
    for schluessel in ("pr", "fix_in_freigabe", "quelle"):
        if schluessel not in upstream:
            raise ValueError(f"{VERTRAG_REL}: `upstream.{schluessel}` fehlt")
    if daten["haertung"] != HAERTUNG_REL:
        raise ValueError(f"{VERTRAG_REL}: `haertung` muss {HAERTUNG_REL} sein")
    if daten["wache"] != "scripts/pillow_wache.py":
        raise ValueError(f"{VERTRAG_REL}: `wache` muss scripts/pillow_wache.py sein")
    if not (root / HAERTUNG_REL).is_file():
        raise ValueError(f"{HAERTUNG_REL} fehlt – der Vertrag zeigt ins Leere")
    if not isinstance(daten["betroffene_pins"], list) or not daten["betroffene_pins"]:
        raise ValueError(f"{VERTRAG_REL}: `betroffene_pins` muss eine Liste sein")
    _pruefe_advisories(daten)
    _pruefe_lebenszyklus(daten)
    _pruefe_freigabe(daten)
    return daten


def _datum(wert) -> datetime.date:
    """ISO-Datum oder laute Ausnahme – ein Datum, das niemand lesen kann, zählt nicht."""
    try:
        return datetime.date.fromisoformat(str(wert))
    except ValueError as exc:
        raise ValueError(f"{VERTRAG_REL}: `{wert!r}` ist kein ISO-Datum (JJJJ-MM-TT)") from exc


def _pruefe_freigabe(daten: dict) -> None:
    """Die Betriebsfreigabe ist ein Datensatz, kein Absatz (D12)."""
    freigabe = daten.get("freigabe")
    if not isinstance(freigabe, dict):
        raise ValueError(f"{VERTRAG_REL}: `freigabe` fehlt – ohne Entscheidung kein Betrieb")
    if freigabe.get("entscheidung") not in ENTSCHEIDUNGEN:
        raise ValueError(
            f"{VERTRAG_REL}: `freigabe.entscheidung` muss eine von {ENTSCHEIDUNGEN} sein")
    for feld in ("ebene", "am", "gilt_fuer_pins", "review_bis", "risiko",
                 "auflagen", "gegenzeichnung", "beendigung"):
        if not freigabe.get(feld):
            raise ValueError(f"{VERTRAG_REL}: `freigabe.{feld}` fehlt")
    _datum(freigabe["am"])
    review = _datum(freigabe["review_bis"])
    if review < _datum(freigabe["am"]):
        raise ValueError(
            f"{VERTRAG_REL}: `freigabe.review_bis` ({review}) liegt vor `freigabe.am` "
            f"({freigabe['am']}) – eine Freigabe, die vor ihrer Erteilung abläuft, ist keine")
    if not isinstance(freigabe["gilt_fuer_pins"], list) or not freigabe["gilt_fuer_pins"]:
        raise ValueError(f"{VERTRAG_REL}: `freigabe.gilt_fuer_pins` muss eine Liste sein")
    auflagen = freigabe["auflagen"]
    if not isinstance(auflagen, list) or len(auflagen) < 3:
        raise ValueError(
            f"{VERTRAG_REL}: `freigabe.auflagen` muss mindestens drei Auflagen nennen")
    text = " ".join(str(a) for a in auflagen).lower()
    for stichwort in PFLICHT_AUFLAGEN:
        if stichwort not in text:
            raise ValueError(
                f"{VERTRAG_REL}: `freigabe.auflagen` nennt `{stichwort}` nicht – ohne diese "
                "Auflage ist es eine Freigabe für etwas anderes")
    risiko = freigabe["risiko"]
    if not isinstance(risiko, dict):
        raise ValueError(f"{VERTRAG_REL}: `freigabe.risiko` muss ein Objekt sein")
    for feld in ("klasse", "eintritt", "auswirkung", "detektion", "kompensation"):
        if not risiko.get(feld):
            raise ValueError(f"{VERTRAG_REL}: `freigabe.risiko.{feld}` fehlt")
    gegen = freigabe["gegenzeichnung"]
    if not isinstance(gegen, dict) or not gegen.get("betreiber") or not gegen.get("beleg"):
        raise ValueError(
            f"{VERTRAG_REL}: `freigabe.gegenzeichnung` braucht `betreiber` und `beleg`")
    if gegen.get("am") is not None:
        signiert = _datum(gegen["am"])
        if signiert < _datum(freigabe["am"]):
            raise ValueError(
                f"{VERTRAG_REL}: `freigabe.gegenzeichnung.am` ({signiert}) liegt vor der "
                f"Entscheidung ({freigabe['am']}) – gegenzeichnen kann nur, was entschieden ist")
        if not str(gegen.get("kanal") or "").strip():
            raise ValueError(
                f"{VERTRAG_REL}: `freigabe.gegenzeichnung.kanal` fehlt – eine Unterschrift "
                "ohne Herkunft ist keine")
        if not str(gegen.get("beleg_zeile") or "").strip():
            raise ValueError(
                f"{VERTRAG_REL}: `freigabe.gegenzeichnung.beleg_zeile` fehlt – ohne die "
                "Zeile, die im Dokument stehen muss, ist Papier nicht an den Datensatz gebunden")


def _pruefe_advisories(daten: dict) -> None:
    """Die GHSA-Kennungen sind der Anker zum Advisory-Feed (Radar, Dependabot)."""
    advisories = daten.get("advisories")
    if not isinstance(advisories, list) or not advisories:
        raise ValueError(
            f"{VERTRAG_REL}: `advisories` fehlt – ohne GHSA-Kennung kein Radar")
    for eintrag in advisories:
        if not isinstance(eintrag, dict):
            raise ValueError(f"{VERTRAG_REL}: `advisories`-Eintrag ist kein Objekt")
        kennung = str(eintrag.get("id", ""))
        if not GHSA_KENNUNG.match(kennung):
            raise ValueError(
                f"{VERTRAG_REL}: `advisories[].id` ist keine GHSA-Kennung: {kennung!r}")
        for feld in ("titel", "betroffen", "fix_in_freigabe"):
            if feld not in eintrag:
                raise ValueError(
                    f"{VERTRAG_REL}: `advisories[{kennung}].{feld}` fehlt")
        if eintrag["fix_in_freigabe"] is not None and _version(
                str(eintrag["fix_in_freigabe"])) is None:
            raise ValueError(
                f"{VERTRAG_REL}: `advisories[{kennung}].fix_in_freigabe` ist keine "
                f"Version: {eintrag['fix_in_freigabe']!r}")


def _pruefe_lebenszyklus(daten: dict) -> None:
    """`haertung_aktiv` und `rueckbau` machen aus der Brücke einen Vorgang."""
    if not isinstance(daten.get("haertung_aktiv"), bool):
        raise ValueError(
            f"{VERTRAG_REL}: `haertung_aktiv` muss true/false sein – ohne diese "
            "Angabe ist nicht entscheidbar, ob P2 die Härtung verlangt oder verbietet")
    rueckbau = daten.get("rueckbau")
    if not isinstance(rueckbau, dict):
        raise ValueError(f"{VERTRAG_REL}: `rueckbau` fehlt")
    for feld in ("bedingung", "schritte"):
        if not rueckbau.get(feld):
            raise ValueError(f"{VERTRAG_REL}: `rueckbau.{feld}` fehlt")
    if not isinstance(rueckbau["schritte"], list) or len(rueckbau["schritte"]) < 2:
        raise ValueError(
            f"{VERTRAG_REL}: `rueckbau.schritte` muss mindestens zwei Schritte nennen")
    upstream = daten.get("upstream", {})
    freigabe = upstream.get("fix_in_freigabe")
    for eintrag in daten.get("advisories", []):
        if eintrag.get("fix_in_freigabe") != freigabe:
            raise ValueError(
                f"{VERTRAG_REL}: `advisories[{eintrag.get('id')}].fix_in_freigabe` "
                f"({eintrag.get('fix_in_freigabe')!r}) widerspricht "
                f"`upstream.fix_in_freigabe` ({freigabe!r})")


def pruefe_vertrag(root: Path, bericht: Bericht) -> tuple[dict | None, str | None]:
    pin = pin_lesen(root)
    bericht.pin = pin
    if pin is None:
        bericht.funde.append(Befund(
            REGEL_VERTRAG, REQUIREMENTS_REL, 0,
            "kein exakter `pillow==<version>`-Pin gefunden – ohne Pin keine Aussage"))
        return None, pin
    if _version(pin) is None:
        bericht.funde.append(Befund(
            REGEL_VERTRAG, REQUIREMENTS_REL, 0,
            f"Pin `{pin}` ist keine exakte Version (x.y.z)"))
        return None, pin
    try:
        vertrag = vertrag_lesen(root)
    except ValueError as exc:
        bericht.funde.append(Befund(REGEL_VERTRAG, VERTRAG_REL, 0, str(exc)))
        return None, pin
    freigabe = vertrag["upstream"]["fix_in_freigabe"]
    if freigabe is None:
        if pin not in vertrag["betroffene_pins"]:
            bericht.funde.append(Befund(
                REGEL_VERTRAG, VERTRAG_REL, 0,
                f"Pin {pin} steht nicht in `betroffene_pins` "
                f"{vertrag['betroffene_pins']} – unbekannte Fassung ist ein Befund"))
        else:
            bericht.hinweise.append(
                f"Pin {pin} ist von Alert Nr. 89 betroffen; der Upstream-Fix "
                f"(PR {vertrag['upstream']['pr']}) ist in keiner Freigabe. "
                "Die Härtung trägt, bis der Pin nachgezogen werden kann.")
        return vertrag, pin
    freigabe_version = _version(str(freigabe))
    if freigabe_version is None:
        bericht.funde.append(Befund(
            REGEL_VERTRAG, VERTRAG_REL, 0,
            f"`upstream.fix_in_freigabe` ist keine Version: {freigabe!r}"))
        return vertrag, pin
    if _version(pin) < freigabe_version:
        bericht.funde.append(Befund(
            REGEL_VERTRAG, REQUIREMENTS_REL, 0,
            f"Fix ist seit {freigabe} freigegeben, der Pin steht auf {pin} – "
            "`requirements-ci.in` und `requirements-ci.txt` nachziehen"))
    else:
        bericht.hinweise.append(
            f"Pin {pin} enthält den Upstream-Fix (seit {freigabe}); die Härtung "
            "bleibt als zweite Ebene, weil sie semantisch identisch ist.")
    return vertrag, pin


# --------------------------------------------------------------------------
# P4 – Laufzeitbeweis
# --------------------------------------------------------------------------
def pruefe_laufzeit(bericht: Bericht, vertrag: dict | None, pin: str | None,
                    poc_lauf=None, haertung_aktiv: bool = True) -> None:
    """P4 – Eichprobe in Kindprozessen. P6 – Lebenszyklus der Härtung."""
    if poc_lauf is None:  # pragma: no cover – im Gesamtlauf immer gesetzt
        poc_lauf = _haertungsmodul().poc_lauf

    if not haertung_aktiv:
        # Zielzustand: die Umgebung trägt den Fix selbst, die Härtung ist
        # zurückgebaut. Dann gibt es nur eine Messung – und sie entscheidet.
        ohne = poc_lauf(gehaertet=False)
        bericht.laufzeit = {
            "ohne_haertung": {"returncode": ohne["returncode"], "signal": ohne["signal"]},
        }
        if ohne.get("returncode") is None:
            bericht.funde.append(Befund(
                REGEL_LAUFZEIT, HAERTUNG_REL, 0,
                f"Eichprobe nicht ausführbar: {str(ohne.get('stderr', ''))[:200]}"))
            return
        if ohne.get("signal") is not None:
            bericht.funde.append(Befund(
                REGEL_RUECKBAU, VERTRAG_REL, 0,
                "der Vertrag setzt `haertung_aktiv: false`, aber die Eichprobe "
                f"stirbt ohne Härtung mit Signal {ohne['signal']} – die Umgebung "
                "ist weiter betroffen: Härtung wiederherstellen oder Pin nachziehen"))
            return
        bericht.hinweise.append(
            "Lebenszyklus: die Umgebung trägt den Fix selbst, die Härtung ist "
            "zurückgebaut (Zielzustand).")
        return

    mit = poc_lauf(gehaertet=True)
    ohne = poc_lauf(gehaertet=False)
    bericht.laufzeit = {
        "mit_haertung": {"returncode": mit["returncode"], "signal": mit["signal"]},
        "ohne_haertung": {"returncode": ohne["returncode"], "signal": ohne["signal"]},
    }
    if mit["returncode"] is None:  # Werkzeugfehler (Zeitlimit)
        bericht.funde.append(Befund(
            REGEL_LAUFZEIT, HAERTUNG_REL, 0,
            f"Eichprobe mit Härtung nicht ausführbar: {mit['stderr'][:200]}"))
        return
    if mit["returncode"] != 0 or "SICHER" not in mit["stdout"]:
        bericht.funde.append(Befund(
            REGEL_LAUFZEIT, HAERTUNG_REL, 0,
            "die Härtung hält die Eichprobe nicht aus (Alert Nr. 89): "
            f"rc={mit['returncode']} sig={mit['signal']} "
            f"{mit['stderr'].strip().splitlines()[-1:] or ''}"))
        return
    ohne_signal = ohne["signal"]
    if ohne_signal is not None:
        if vertrag is not None and pin not in vertrag["betroffene_pins"]:
            bericht.funde.append(Befund(
                REGEL_VERTRAG, VERTRAG_REL, 0,
                f"die Umgebung ist betroffen (SIG{ohne_signal}), aber Pin {pin} "
                "steht nicht in `betroffene_pins`"))
        return
    # Ohne Härtung sauber: die Umgebung enthält den Upstream-Fix. Dann ist die
    # Brücke überflüssig – der Rückbau ist keine Kür, sondern die nächste Pflicht.
    freigabe = (vertrag or {}).get("upstream", {}).get("fix_in_freigabe")
    if freigabe is None:
        bericht.funde.append(Befund(
            REGEL_RUECKBAU, VERTRAG_REL, 0,
            "die Umgebung ist bereits geheilt (Eichprobe stirbt ohne Härtung "
            "nicht), der Vertrag nennt aber keine Freigabe – "
            "`upstream.fix_in_freigabe` und `advisories[].fix_in_freigabe` auf die "
            "getragene Fassung setzen, Pin nachziehen, dann `haertung_aktiv: false` "
            "und die Härtung zurückbauen"))
        return
    if pin is not None and _version(pin) is not None and _version(freigabe) is not None \
            and _version(pin) < _version(freigabe):
        bericht.funde.append(Befund(
            REGEL_VERTRAG, REQUIREMENTS_REL, 0,
            f"Umgebung und Vertrag nennen den Fix ab {freigabe}, der Pin steht "
            f"auf {pin} – nachziehen"))
        return
    bericht.funde.append(Befund(
        REGEL_RUECKBAU, VERTRAG_REL, 0,
        f"Rückbau überfällig: Pin {pin} trägt den Fix ab {freigabe}, die Härtung "
        "ist damit überflüssig – `haertung_aktiv: false` setzen und "
        "`installiere()` aus allen Modulen entfernen"))


# --------------------------------------------------------------------------
# P5 – Freigabe-Radar (Advisory-Feed, derselbe Datensatz wie Dependabot)
# --------------------------------------------------------------------------
def gepatchte_version(advisory: dict) -> str | None:
    """`first_patched_version` für Pillow aus einer Advisory-Antwort."""
    for eintrag in advisory.get("vulnerabilities", []):
        paket = (eintrag.get("package") or {}).get("name")
        if paket == "pillow":
            return eintrag.get("first_patched_version")
    return None


def _advisory_lesen(kennung: str, token: str | None = None,
                    timeout: float = 20.0) -> dict:
    """Eine GHSA-Kennung beim Advisory-Feed abfragen (Netz, fail-closed)."""
    import urllib.request  # noqa: PLC0415 – nur der Radar braucht Netz

    kopf = {"Accept": "application/vnd.github+json",
            "User-Agent": "franksfinanzcheck-pillow-wache"}
    if token:
        kopf["Authorization"] = f"Bearer {token}"
    anfrage = urllib.request.Request(f"{ADVISORY_API}/{kennung}", headers=kopf)
    with urllib.request.urlopen(anfrage, timeout=timeout) as antwort:
        return json.loads(antwort.read().decode("utf-8"))


def _advisory_datei(pfad: Path):
    """Eingefrorene Advisory-Antworten: Datei mit `{ghsa: {…}}`."""
    daten = json.loads(pfad.read_text(encoding="utf-8"))

    def quelle(kennung: str) -> dict:
        if kennung not in daten:
            raise KeyError(f"Advisory {kennung} steht nicht in {pfad.name}")
        return daten[kennung]

    return quelle


def freigabe_radar(bericht: Bericht, vertrag: dict | None, pin: str | None,
                   quelle=None) -> None:
    """P5 – gibt es eine gepatchte Freigabe? Ohne `quelle` läuft nichts."""
    if quelle is None:
        bericht.hinweise.append(
            "Freigabe-Radar nicht gelaufen (offline) – `--online` fragt den "
            "Advisory-Feed nach einer gepatchten Fassung.")
        return
    advisories = (vertrag or {}).get("advisories") or []
    if not advisories:
        bericht.funde.append(Befund(
            REGEL_FREIGABE, VERTRAG_REL, 0,
            "kein `advisories`-Eintrag im Vertrag – der Radar hat nichts zu fragen"))
        return
    stand: dict[str, str | None] = {}
    try:
        for eintrag in advisories:
            kennung = eintrag["id"]
            stand[kennung] = gepatchte_version(quelle(kennung))
    except Exception as exc:  # noqa: BLE001 – Netz/API: Störung, kein Urteil
        bericht.stoerung = (
            f"Freigabe-Radar gestört: {exc.__class__.__name__}: {exc} – "
            "ungeprüft gilt nicht als sauber (Vertrag C34)")
        return
    gepatcht = {kennung: version for kennung, version in stand.items() if version}
    bericht.freigabe = {"advisories": stand, "gepatcht": gepatcht,
                        "pin": pin}
    if not gepatcht:
        bericht.hinweise.append(
            "Freigabe-Radar: keine gepatchte Fassung veröffentlicht ("
            + ", ".join(sorted(stand)) + ") – die Härtung trägt.")
        return
    versionen = [version for version in gepatcht.values() if _version(version)]
    if not versionen:
        bericht.funde.append(Befund(
            REGEL_FREIGABE, VERTRAG_REL, 0,
            f"der Advisory-Feed nennt eine unlesbare Fix-Fassung: {gepatcht}"))
        return
    neueste = max(versionen, key=_version)
    if pin is not None and _version(pin) is not None and _version(pin) < _version(neueste):
        bericht.funde.append(Befund(
            REGEL_FREIGABE, REQUIREMENTS_REL, 0,
            f"der Advisory-Feed meldet den Fix in Pillow {neueste}, der Pin steht "
            f"auf {pin} – nachziehen: `requirements-ci.in`/`requirements-ci.txt` "
            "(mit Hashes), `upstream.fix_in_freigabe` und "
            f"`advisories[].fix_in_freigabe` auf {neueste}, danach `haertung_aktiv: "
            "false` und die Härtung zurückbauen"))
        return
    bericht.funde.append(Befund(
        REGEL_RUECKBAU, VERTRAG_REL, 0,
        f"Pillow {neueste} trägt den Fix, der Pin steht auf {pin} – Vertrag "
        f"nachziehen (`fix_in_freigabe: {neueste}`) und die Härtung zurückbauen"))


# --------------------------------------------------------------------------
# P7 – Betriebsfreigabe (Entscheidung mit Ablaufdatum, nicht mit Gedächtnis)
# --------------------------------------------------------------------------
def pruefe_betriebsfreigabe(bericht: Bericht, vertrag: dict | None, root: Path,
                            pin: str | None, haertung_aktiv: bool, geheilt: bool,
                            heute: datetime.date | None = None) -> None:
    """Ist der Betrieb für **diesen** Zustand freigegeben – und noch gültig?"""
    freigabe = (vertrag or {}).get("freigabe")
    if not isinstance(freigabe, dict):
        return  # der Befund kommt aus P3 (Vertragsprüfung)
    heute = heute or datetime.date.today()
    review = _datum(freigabe["review_bis"])
    if review < heute:
        bericht.funde.append(Befund(
            REGEL_BETRIEBSFREIGABE, VERTRAG_REL, 0,
            f"die Betriebsfreigabe ist am {review.isoformat()} abgelaufen – der Betrieb "
            "läuft ohne gültige Freigabe: neu bewerten und neu entscheiden, nicht verlängern"))
        return
    entscheidung = freigabe["entscheidung"]
    betroffen = haertung_aktiv and not geheilt
    if betroffen:
        if entscheidung != "erteilt_unter_auflage":
            bericht.funde.append(Befund(
                REGEL_BETRIEBSFREIGABE, VERTRAG_REL, 0,
                "die Umgebung ist betroffen, die Betriebsfreigabe ist aber zurückgenommen – "
                "Betrieb ohne Freigabe"))
            return
        if pin not in [str(p) for p in freigabe["gilt_fuer_pins"]]:
            bericht.funde.append(Befund(
                REGEL_BETRIEBSFREIGABE, VERTRAG_REL, 0,
                f"die Betriebsfreigabe gilt für Pin(s) {freigabe['gilt_fuer_pins']}, "
                f"ausgeliefert ist {pin} – für diese Fassung ist nichts entschieden"))
            return
        bericht.hinweise.append(
            f"Betriebsfreigabe: {entscheidung} vom {freigabe['am']}, gültig bis "
            f"{review.isoformat()}, {len(freigabe['auflagen'])} Auflagen, "
            f"Risikoklasse {freigabe['risiko']['klasse']}.")
    else:
        if entscheidung == "erteilt_unter_auflage":
            bericht.funde.append(Befund(
                REGEL_BETRIEBSFREIGABE, VERTRAG_REL, 0,
                "die Betriebsfreigabe gilt für den betroffenen Zustand, die Umgebung trägt "
                "den Fix aber selbst (oder die Härtung ist zurückgebaut) – Freigabe "
                "zurücknehmen (`entscheidung: \"zurueckgenommen\"`) und Rückbau abschließen"))
            return
        bericht.hinweise.append(
            f"Betriebsfreigabe zurückgenommen ({freigabe['beendigung']}).")
    gegen = freigabe["gegenzeichnung"]
    if not (root / str(gegen["beleg"])).is_file():
        bericht.funde.append(Befund(
            REGEL_BETRIEBSFREIGABE, str(gegen["beleg"]), 0,
            "die Betriebsfreigabe verweist auf ein Belegdokument, das es nicht gibt – "
            "eine Entscheidung ohne Dokument ist eine Behauptung"))
        return
    if not gegen.get("am"):
        bericht.hinweise.append(
            f"Gegenzeichnung des Betreibers steht aus ({gegen['beleg']}).")
        return
    signiert = _datum(gegen["am"])
    if signiert > heute:
        bericht.funde.append(Befund(
            REGEL_BETRIEBSFREIGABE, VERTRAG_REL, 0,
            f"die Gegenzeichnung ist auf den {signiert.isoformat()} datiert – das liegt in "
            "der Zukunft: eine Unterschrift wird nicht angekündigt, sie wird geleistet"))
        return
    beleg_text = (root / str(gegen["beleg"])).read_text(encoding="utf-8", errors="replace")
    if str(gegen["beleg_zeile"]) not in beleg_text:
        bericht.funde.append(Befund(
            REGEL_BETRIEBSFREIGABE, str(gegen["beleg"]), 0,
            f"der Datensatz nennt die Gegenzeichnung vom {signiert.isoformat()}, im "
            "Belegdokument fehlt aber die Signaturzeile – Papier und Datensatz "
            "widersprechen sich"))
        return
    bericht.hinweise.append(
        f"Gegengezeichnet von {gegen['betreiber']} am {signiert.isoformat()} "
        f"({gegen.get('kanal')}), Beleg: {gegen['beleg']}.")


# --------------------------------------------------------------------------
# Gesamtlauf
# --------------------------------------------------------------------------
def pruefe_bestand(root: Path = ROOT, poc_lauf=None, radar=None,
                   heute: datetime.date | None = None) -> Bericht:
    """Alle Regeln. `radar` ist die Advisory-Quelle (None = offline)."""
    bericht = Bericht()
    # Die Polarität von P2 hängt am Vertrag – deshalb zuerst der Vertrag,
    # aber ohne Doppelbefund: die Meldung selbst kommt aus `pruefe_vertrag`.
    haertung_aktiv = True
    if pin_lesen(root) is not None:
        try:
            haertung_aktiv = bool(vertrag_lesen(root).get("haertung_aktiv", True))
        except ValueError:
            haertung_aktiv = True
    quelle = pruefe_quelle(root, haertung_aktiv=haertung_aktiv)
    bericht.geprueft = quelle.geprueft
    bericht.funde.extend(quelle.funde)
    bericht.hinweise.extend(quelle.hinweise)
    vertrag, pin = pruefe_vertrag(root, bericht)
    if poc_lauf is None:
        haertungsmodul = _haertungsmodul()
        bericht.pillow = haertungsmodul.pillow_version()
        if bericht.pillow is None:
            bericht.funde.append(Befund(
                REGEL_LAUFZEIT, "requirements-ci.txt", 0,
                "Pillow ist nicht installiert – die Eichprobe ist nicht "
                "ausführbar. Ungeprüft ist nicht sauber (Exit 2)."))
            return bericht
        poc_lauf = haertungsmodul.poc_lauf
    pruefe_laufzeit(bericht, vertrag, pin, poc_lauf=poc_lauf,
                    haertung_aktiv=haertung_aktiv)
    ohne = bericht.laufzeit.get("ohne_haertung") or {}
    geheilt = ohne.get("returncode") is not None and ohne.get("signal") is None
    pruefe_betriebsfreigabe(bericht, vertrag, root, pin, haertung_aktiv, geheilt,
                            heute=heute)
    freigabe_radar(bericht, vertrag, pin, quelle=radar)
    return bericht


# --------------------------------------------------------------------------
# Selbsttest
# --------------------------------------------------------------------------
_MUSTER_HAERTUNG = (
    "import sys\n"
    "if __package__:\n"
    "    from scripts.pillow_haertung import installiere\n"
    "else:\n"
    "    from pillow_haertung import installiere\n"
    "installiere()\n"
)


def _baum(files: dict[str, str], vertrag: dict | None = None,
          pin: str | None = "13.0.0") -> Path:
    import tempfile  # noqa: PLC0415

    verzeichnis = Path(tempfile.mkdtemp(prefix="pillow-wache-"))
    modul = verzeichnis / "scripts"
    modul.mkdir(parents=True, exist_ok=True)
    (modul / "pillow_haertung.py").write_text(
        "def installiere():\n    return True\n\n"
        "def poc_lauf(gehaertet):\n    return {'returncode': 0, 'signal': None,"
        " 'stdout': 'SICHER', 'stderr': '', 'gehaertet': gehaertet}\n",
        encoding="utf-8")
    (modul / "pillow_wache.py").write_text("# Wache\n", encoding="utf-8")
    for name, inhalt in files.items():
        ziel = verzeichnis / name
        ziel.parent.mkdir(parents=True, exist_ok=True)
        ziel.write_text(inhalt, encoding="utf-8")
    if pin is not None:
        (verzeichnis / REQUIREMENTS_REL).write_text(
            f"pillow=={pin} \\\n    --hash=sha256:{'0' * 64}\n", encoding="utf-8")
    if vertrag is not None:
        (verzeichnis / "data").mkdir(parents=True, exist_ok=True)
        (verzeichnis / VERTRAG_REL).write_text(
            json.dumps(vertrag, ensure_ascii=False), encoding="utf-8")
    return verzeichnis


def _standard_vertrag(**aenderungen) -> dict:
    daten = {
        "schema": 1,
        "paket": "pillow",
        "haertung": HAERTUNG_REL,
        "wache": "scripts/pillow_wache.py",
        "upstream": {"pr": 10641, "fix_in_freigabe": None,
                     "quelle": "https://github.com/python-pillow/Pillow/pull/10641"},
        "advisories": [
            {"id": "GHSA-rr9w-vmjp-9cg9", "titel": "Test-Advisory",
             "betroffen": "<= 13.0.0", "fix_in_freigabe": None},
        ],
        "betroffene_pins": ["13.0.0"],
        "haertung_aktiv": True,
        "rueckbau": {"bedingung": "Pin trägt den Fix",
                     "schritte": ["fix_in_freigabe setzen", "haertung_aktiv: false"]},
        "freigabe": {
            "entscheidung": "erteilt_unter_auflage",
            "ebene": "Profi-Agentur im Auftrag des Betreibers",
            "am": "2026-12-26", "gilt_fuer_pins": ["13.0.0"],
            "review_bis": "2099-01-01",
            "risiko": {"klasse": "niedrig", "eintritt": "x", "auswirkung": "x",
                       "detektion": "x", "kompensation": "x"},
            "auflagen": ["Haertung aktiv (P2)", "keine Dismissal",
                         "Rueckbau binnen 14 Tagen"],
            "gegenzeichnung": {"betreiber": "frank-hartung", "am": None,
                               "beleg": "ENTSCHEIDUNG-TEST.md"},
            "beendigung": "Fix-Freigabe",
        },
        "besitzer": "frank-hartung",
        "schliesspfad": "Pin nachziehen, sobald eine Freigabe den Fix enthält.",
    }
    daten.update(aenderungen)
    # Die Advisories folgen der Freigabe, sofern der Test sie nicht selbst
    # setzt – zwei Quellen im selben Vertrag dürfen sich nie widersprechen.
    if "advisories" not in aenderungen:
        freigabe = daten.get("upstream", {}).get("fix_in_freigabe")
        for eintrag in daten["advisories"]:
            eintrag["fix_in_freigabe"] = freigabe
    return daten


def selbsttest() -> int:
    import shutil  # noqa: PLC0415

    ok = 0
    fehler: list[str] = []
    baeume: list[Path] = []

    def pruefe(name: str, bedingung: bool, detail: str = "") -> None:
        nonlocal ok
        if bedingung:
            ok += 1
        else:
            fehler.append(f"{name}{': ' + detail if detail else ''}")

    def baue(**kwargs) -> Path:
        pfad = _baum(**kwargs)
        baeume.append(pfad)
        return pfad

    try:
        sauber = baue(files={"scripts/bild.py": _MUSTER_HAERTUNG + "from PIL import Image\n"},
                      vertrag=_standard_vertrag())
        bericht = pruefe_quelle(sauber)
        pruefe("G1 sauberes Modul bleibt grün", not bericht.funde, str(bericht.funde))

        ohne = baue(files={"scripts/bild.py": "from PIL import Image\n"},
                    vertrag=_standard_vertrag())
        pruefe("P1 fehlende Härtung wird erkannt",
               any(f.regel == REGEL_HAERTUNG for f in pruefe_quelle(ohne).funde))

        reihenfolge = baue(files={"scripts/bild.py":
                                  "from PIL import Image\n" + _MUSTER_HAERTUNG},
                           vertrag=_standard_vertrag())
        pruefe("P2 Reihenfolge (PIL vor Härtung) wird erkannt",
               any("Reihenfolge" in f.text or "bevor die Härtung" in f.text
                   for f in pruefe_quelle(reihenfolge).funde))

        import_ohne_aufruf = baue(files={"scripts/bild.py":
                                         "from pillow_haertung import installiere\n"
                                         "from PIL import Image\n"},
                                 vertrag=_standard_vertrag())
        pruefe("P3 importierte, aber nie installierte Härtung wird erkannt",
               any("ruft `installiere()`" in f.text
                   for f in pruefe_quelle(import_ohne_aufruf).funde))

        c_engine = baue(files={"scripts/bild.py":
                               "import PIL\nfrom PIL import _imagingmath\n"},
                        vertrag=_standard_vertrag())
        pruefe("P4 direkter _imagingmath-Zugriff wird erkannt",
               any(f.regel == REGEL_C_ENGINE for f in pruefe_quelle(c_engine).funde))

        kaputt = baue(files={"scripts/bild.py": "def halb(:\n    pass\n"},
                      vertrag=_standard_vertrag())
        pruefe("P5 nicht parsebarer Quelltext ist fail-closed",
               any(f.regel == REGEL_SYNTAX for f in pruefe_quelle(kaputt).funde))

        wache_und_haertung = baue(
            files={"scripts/pillow_wache.py": "from PIL import Image\n"},
            vertrag=_standard_vertrag())
        pruefe("G2 die beiden Heilungswerkzeuge sind von P2 ausgenommen",
               not pruefe_quelle(wache_und_haertung).funde)

        # --- Vertrag und Pin ---------------------------------------------
        bericht = Bericht()
        pruefe_vertrag(baue(files={"scripts/bild.py": _MUSTER_HAERTUNG},
                            vertrag=_standard_vertrag()), bericht)
        pruefe("G3 Vertrag + betroffener Pin bleibt grün", not bericht.funde,
               str(bericht.funde))

        bericht = Bericht()
        pruefe_vertrag(baue(files={"scripts/bild.py": _MUSTER_HAERTUNG},
                            vertrag=_standard_vertrag(betroffene_pins=["12.9.0"])), bericht)
        pruefe("P6 unbekannter Pin ohne Freigabe ist ein Befund",
               any("betroffene_pins" in f.text for f in bericht.funde), str(bericht.funde))

        bericht = Bericht()
        pruefe_vertrag(baue(files={"scripts/bild.py": _MUSTER_HAERTUNG},
                            vertrag=_standard_vertrag(), pin=None), bericht)
        pruefe("P7 fehlender Pin ist ein Befund",
               any("kein exakter" in f.text for f in bericht.funde), str(bericht.funde))

        bericht = Bericht()
        pruefe_vertrag(baue(files={"scripts/bild.py": _MUSTER_HAERTUNG},
                            vertrag=None), bericht)
        pruefe("P8 fehlender Vertrag ist ein Befund",
               any("fehlt" in f.text for f in bericht.funde), str(bericht.funde))

        bericht = Bericht()
        pruefe_vertrag(baue(files={"scripts/bild.py": _MUSTER_HAERTUNG},
                            vertrag=_standard_vertrag(
                                upstream={"pr": 10641, "fix_in_freigabe": "13.1.0",
                                          "quelle": "x"})), bericht)
        pruefe("P9 Fix freigegeben, Pin zu alt → Befund",
               any("nachziehen" in f.text for f in bericht.funde), str(bericht.funde))

        bericht = Bericht()
        pruefe_vertrag(baue(files={"scripts/bild.py": _MUSTER_HAERTUNG},
                            vertrag=_standard_vertrag(
                                upstream={"pr": 10641, "fix_in_freigabe": "13.0.0",
                                          "quelle": "x"})), bericht)
        pruefe("G4 Pin auf/über der Fix-Freigabe bleibt grün", not bericht.funde,
               str(bericht.funde))

        # --- Lebenszyklus: Rückbau (P6) -----------------------------------
        ohne_haertung = baue(files={"scripts/bild.py": "from PIL import Image\n"},
                             vertrag=_standard_vertrag())
        pruefe("G8 ohne Härtungspflicht ist ein nacktes PIL-Modul grün",
               not pruefe_quelle(ohne_haertung, haertung_aktiv=False).funde,
               str(pruefe_quelle(ohne_haertung, haertung_aktiv=False).funde))

        reste = baue(files={"scripts/bild.py": _MUSTER_HAERTUNG + "from PIL import Image\n"},
                     vertrag=_standard_vertrag())
        pruefe("P14 ein Rest der Härtung bei `haertung_aktiv: false` ist ein Befund",
               any(f.regel == REGEL_RUECKBAU
                   for f in pruefe_quelle(reste, haertung_aktiv=False).funde),
               str(pruefe_quelle(reste, haertung_aktiv=False).funde))

        # --- Freigabe-Radar (P5) ------------------------------------------
        bericht = Bericht()
        freigabe_radar(bericht, _standard_vertrag(), "13.0.0", quelle=None)
        pruefe("G10 Radar offline ist ein Hinweis, kein Befund",
               not bericht.funde and any("offline" in h for h in bericht.hinweise),
               f"{bericht.funde} / {bericht.hinweise}")

        leise = {"GHSA-rr9w-vmjp-9cg9": {"vulnerabilities": [
            {"package": {"name": "pillow"}, "first_patched_version": None}]}}
        bericht = Bericht()
        freigabe_radar(bericht, _standard_vertrag(), "13.0.0",
                       quelle=lambda k: leise[k])
        pruefe("G11 Radar ohne gepatchte Fassung bleibt grün",
               not bericht.funde and any("keine gepatchte Fassung" in h
                                         for h in bericht.hinweise),
               f"{bericht.funde} / {bericht.hinweise}")

        spaeht = {"GHSA-rr9w-vmjp-9cg9": {"vulnerabilities": [
            {"package": {"name": "pillow"}, "first_patched_version": "13.1.0"}]}}
        bericht = Bericht()
        freigabe_radar(bericht, _standard_vertrag(), "13.0.0",
                       quelle=lambda k: spaeht[k])
        pruefe("P16 veröffentlichte Fix-Fassung bei altem Pin ist ein Befund",
               any(f.regel == REGEL_FREIGABE and "13.1.0" in f.text
                   for f in bericht.funde), str(bericht.funde))

        bericht = Bericht()
        freigabe_radar(bericht, _standard_vertrag(), "13.1.0",
                       quelle=lambda k: spaeht[k])
        pruefe("P17 Pin trägt den Fix, Vertrag hinkt → Rückbau fällig",
               any(f.regel == REGEL_RUECKBAU and "13.1.0" in f.text
                   for f in bericht.funde), str(bericht.funde))

        def kaputter_feed(_kennung: str) -> dict:
            raise OSError("Netz weg")

        bericht = Bericht()
        freigabe_radar(bericht, _standard_vertrag(), "13.0.0", quelle=kaputter_feed)
        pruefe("P18 gestörter Advisory-Feed ist eine Störung, kein Urteil",
               bericht.stoerung is not None and not bericht.funde, str(bericht.stoerung))

        bericht = Bericht()
        pruefe_vertrag(baue(files={"scripts/bild.py": _MUSTER_HAERTUNG},
                            vertrag=_standard_vertrag(advisories=[])), bericht)
        pruefe("P19 Vertrag ohne GHSA-Kennung ist ein Befund",
               any("advisories" in f.text for f in bericht.funde), str(bericht.funde))

        # --- Laufzeit (injizierte Messungen) ------------------------------
        def lauf(mit_signal: int | None):
            def _lauf(gehaertet: bool) -> dict:
                return {
                    "gehaertet": gehaertet,
                    "returncode": 0 if gehaertet else (
                        None if mit_signal is None else -mit_signal),
                    "signal": None if gehaertet else mit_signal,
                    "stdout": "SICHER" if gehaertet else "",
                    "stderr": "",
                }
            return _lauf

        bericht = Bericht()
        pruefe_laufzeit(bericht, _standard_vertrag(), "13.0.0", poc_lauf=lauf(8))
        pruefe("G5 betroffene Umgebung + Härtung + Vertrag bleibt grün",
               not bericht.funde, str(bericht.funde))

        def geheilt(gehaertet: bool) -> dict:
            return {"gehaertet": gehaertet, "returncode": 0, "signal": None,
                    "stdout": "SICHER", "stderr": ""}

        bericht = Bericht()
        pruefe_laufzeit(bericht, _standard_vertrag(), "13.0.0",
                        poc_lauf=geheilt, haertung_aktiv=False)
        pruefe("G9 zurückgebaut + geheilt ist der Zielzustand",
               not bericht.funde and any("Zielzustand" in h for h in bericht.hinweise),
               f"{bericht.funde} / {bericht.hinweise}")

        bericht = Bericht()
        pruefe_laufzeit(bericht, _standard_vertrag(), "13.0.0",
                        poc_lauf=lauf(8), haertung_aktiv=False)
        pruefe("P15 zurückgebaut, aber Umgebung betroffen ist ein Befund",
               any(f.regel == REGEL_RUECKBAU and "betroffen" in f.text
                   for f in bericht.funde), str(bericht.funde))

        def haertung_kaputt(gehaertet: bool) -> dict:
            if gehaertet:
                return {"gehaertet": True, "returncode": 1, "signal": None,
                        "stdout": "", "stderr": "TypeError: API-Form"}
            return {"gehaertet": False, "returncode": -8, "signal": 8,
                    "stdout": "", "stderr": ""}

        bericht = Bericht()
        pruefe_laufzeit(bericht, _standard_vertrag(), "13.0.0",
                        poc_lauf=haertung_kaputt)
        pruefe("P10 eine wirkungslose Härtung ist ein Befund",
               any(f.regel == REGEL_LAUFZEIT for f in bericht.funde), str(bericht.funde))

        bericht = Bericht()
        pruefe_laufzeit(bericht, _standard_vertrag(betroffene_pins=["12.9.0"]),
                        "13.0.0", poc_lauf=lauf(8))
        pruefe("P10b betroffene Umgebung außerhalb des Vertrags ist ein Befund",
               any("betroffene_pins" in f.text for f in bericht.funde), str(bericht.funde))

        bericht = Bericht()
        vertrag_alt = _standard_vertrag()
        pruefe_laufzeit(bericht, vertrag_alt, "13.0.0", poc_lauf=lauf(None))
        pruefe("P11 geheilt ohne Vertragsfreigabe ist ein Befund",
               any("bereits geheilt" in f.text for f in bericht.funde), str(bericht.funde))

        bericht = Bericht()
        pruefe_laufzeit(bericht, _standard_vertrag(
            upstream={"pr": 10641, "fix_in_freigabe": "13.1.0", "quelle": "x"}),
            "13.0.0", poc_lauf=lauf(None))
        pruefe("P12 geheilt, aber Pin unter der Fix-Freigabe ist ein Befund",
               any("nachziehen" in f.text for f in bericht.funde), str(bericht.funde))

        bericht = Bericht()
        pruefe_laufzeit(bericht, _standard_vertrag(), "13.0.0",
                        poc_lauf=lambda gehaertet: {
                            "gehaertet": gehaertet, "returncode": None if gehaertet else -8,
                            "signal": None if gehaertet else 8,
                            "stdout": "", "stderr": "Zeitlimit"})
        pruefe("P13 nicht ausführbare Eichprobe ist ein Befund",
               any("nicht ausführbar" in f.text for f in bericht.funde), str(bericht.funde))

        # --- Betriebsfreigabe (P7) ----------------------------------------
        def freigabe_baum(**aenderungen) -> Path:
            vertrag = _standard_vertrag()
            vertrag["freigabe"].update(aenderungen)
            baum = baue(files={"scripts/bild.py": _MUSTER_HAERTUNG}, vertrag=vertrag)
            (baum / "ENTSCHEIDUNG-TEST.md").write_text("# Test\n", encoding="utf-8")
            return baum

        bericht = Bericht()
        pruefe_betriebsfreigabe(bericht, _standard_vertrag(), freigabe_baum(),
                                "13.0.0", True, False)
        pruefe("G12 gültige Betriebsfreigabe für den betroffenen Zustand ist grün",
               not bericht.funde and any("Betriebsfreigabe" in h for h in bericht.hinweise),
               f"{bericht.funde} / {bericht.hinweise}")

        bericht = Bericht()
        pruefe_betriebsfreigabe(bericht, _standard_vertrag(), freigabe_baum(),
                                "13.0.0", True, False,
                                heute=datetime.date(2099, 6, 1))
        pruefe("P20 abgelaufene Betriebsfreigabe ist ein Befund",
               any("abgelaufen" in f.text for f in bericht.funde), str(bericht.funde))

        bericht = Bericht()
        pruefe_betriebsfreigabe(bericht, _standard_vertrag(), freigabe_baum(),
                                "13.2.0", True, False)
        pruefe("P21 Freigabe für eine andere Fassung ist ein Befund",
               any("nichts entschieden" in f.text for f in bericht.funde),
               str(bericht.funde))

        bericht = Bericht()
        pruefe_betriebsfreigabe(bericht, _standard_vertrag(), freigabe_baum(),
                                "13.0.0", True, True)
        pruefe("P22 Freigabe für den betroffenen Zustand bei geheilter Umgebung ist ein Befund",
               any("zurücknehmen" in f.text for f in bericht.funde), str(bericht.funde))

        bericht = Bericht()
        offen = _standard_vertrag()
        offen["freigabe"]["entscheidung"] = "zurueckgenommen"
        pruefe_betriebsfreigabe(bericht, offen, freigabe_baum(), "13.0.0", True, False)
        pruefe("P23 zurückgenommene Freigabe bei betroffenem Betrieb ist ein Befund",
               any("Betrieb ohne Freigabe" in f.text for f in bericht.funde),
               str(bericht.funde))

        bericht = Bericht()
        ohne_beleg = baue(files={"scripts/bild.py": _MUSTER_HAERTUNG},
                          vertrag=_standard_vertrag())
        pruefe_betriebsfreigabe(bericht, _standard_vertrag(), ohne_beleg,
                                "13.0.0", True, False)
        pruefe("P24 Belegdokument fehlt ist ein Befund",
               any("Belegdokument" in f.text for f in bericht.funde), str(bericht.funde))

        # --- Gegenzeichnung ------------------------------------------------
        def signierter_vertrag(**gegen) -> dict:
            vertrag = _standard_vertrag()
            vertrag["freigabe"]["gegenzeichnung"] = {
                "betreiber": "frank-hartung", "am": None, "kanal": "Arena-Session",
                "beleg": "ENTSCHEIDUNG-TEST.md", "beleg_zeile": "GEGENGEZEICHNET-TEST",
            } | gegen
            return vertrag

        baum_signiert = baue(files={"scripts/bild.py": _MUSTER_HAERTUNG},
                             vertrag=signierter_vertrag())
        (baum_signiert / "ENTSCHEIDUNG-TEST.md").write_text(
            "# Test\n\nGEGENGEZEICHNET-TEST\n", encoding="utf-8")
        bericht = Bericht()
        pruefe_betriebsfreigabe(bericht, signierter_vertrag(am="2026-12-26"),
                                baum_signiert, "13.0.0", True, False)
        pruefe("G13 vollzogene Gegenzeichnung ist grün und wird benannt",
               not bericht.funde and any("Gegengezeichnet" in h for h in bericht.hinweise),
               f"{bericht.funde} / {bericht.hinweise}")

        bericht = Bericht()
        pruefe_betriebsfreigabe(bericht, signierter_vertrag(am="2027-06-01"),
                                baum_signiert, "13.0.0", True, False)
        pruefe("P26 Gegenzeichnung in der Zukunft ist ein Befund",
               any("Zukunft" in f.text for f in bericht.funde), str(bericht.funde))

        baum_ohne_zeile = baue(files={"scripts/bild.py": _MUSTER_HAERTUNG},
                               vertrag=signierter_vertrag(am="2026-12-26"))
        (baum_ohne_zeile / "ENTSCHEIDUNG-TEST.md").write_text("# Test\n", encoding="utf-8")
        bericht = Bericht()
        pruefe_betriebsfreigabe(bericht, signierter_vertrag(am="2026-12-26"),
                                baum_ohne_zeile, "13.0.0", True, False)
        pruefe("P27 Signaturzeile fehlt im Belegdokument ist ein Befund",
               any("Signaturzeile" in f.text for f in bericht.funde), str(bericht.funde))

        # --- Bestand ------------------------------------------------------
        # Ist Pillow nicht installiert, kann der Bestand nicht bewertet
        # werden – dann muss die Wache das SAGEN (Exit 2), nicht schweigen.
        # So bleibt dieser Selbsttest auch im Qualitäts-Gate lauffähig, das
        # die Abhängigkeiten nur nach bestem Bemühen installiert.
        echt = pruefe_bestand(ROOT)
        if _haertungsmodul().pillow_version() is None:
            pruefe("G6 ohne Pillow ist die Wache fail-closed",
                   any("nicht installiert" in f.text for f in echt.funde),
                   " | ".join(f.kurz() for f in echt.funde)[:300])
        else:
            pruefe("G6 der echte Bestand ist grün", not echt.funde,
                   " | ".join(f.kurz() for f in echt.funde)[:300])
            pruefe("G7 der Bestand hat einen Pin gelesen", echt.pin == pin_lesen(ROOT),
                   f"{echt.pin} vs {pin_lesen(ROOT)}")
    finally:
        for pfad in baeume:
            shutil.rmtree(pfad, ignore_errors=True)

    if fehler:
        print(f"🛑 PILLOW-WACHE SELBSTTEST: {len(fehler)} von {ok + len(fehler)} Fällen rot")
        for name in fehler:
            print(f"   ✗ {name}")
        return 2
    print(f"✅ PILLOW-WACHE SELBSTTEST: {ok} Fälle grün")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Wache gegen die ImageMath-Falle aus Code-Scanning-Alert Nr. 89.")
    parser.add_argument("--selftest", action="store_true", help="Schärfe- und Gegenproben")
    parser.add_argument("--json", action="store_true", help="Bericht als JSON")
    parser.add_argument("--root", type=Path, default=ROOT, help="zu prüfendes Verzeichnis")
    parser.add_argument("--online", action="store_true",
                        help="Freigabe-Radar gegen den Advisory-Feed (Netz)")
    parser.add_argument("--advisory-datei", type=Path,
                        help="eingefrorene Advisory-Antworten statt Netz (Tests, Luftnotbetrieb)")
    args = parser.parse_args(argv)

    if args.selftest:
        return selbsttest()

    root = args.root.resolve()
    if not root.is_dir():
        print(f"🛑 Kein Verzeichnis: {root}")
        return 2
    radar = None
    if args.advisory_datei:
        try:
            radar = _advisory_datei(args.advisory_datei)
        except (OSError, json.JSONDecodeError, ValueError) as exc:
            print(f"🛑 Advisory-Datei nicht lesbar: {exc.__class__.__name__}: {exc}")
            return 2
    elif args.online:
        token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
        radar = lambda kennung: _advisory_lesen(kennung, token=token)  # noqa: E731
    try:
        bericht = pruefe_bestand(root, radar=radar)
    except Exception as exc:  # noqa: BLE001 – Werkzeugfehler ist eine Störung
        print(f"🛑 PILLOW-WACHE: Werkzeugfehler – {exc.__class__.__name__}: {exc}")
        return 2
    if bericht.geprueft < 10:
        print(f"🛑 Dateiauswahl zu klein ({bericht.geprueft}) – ein leerer Baum "
              "ist kein grüner Baum.")
        return 2
    stoerung = (bericht.stoerung is not None) or any(
        f.regel == REGEL_LAUFZEIT and "nicht installiert" in f.text
        for f in bericht.funde)
    if args.json:
        print(json.dumps(bericht.json(), ensure_ascii=False, indent=2))
    else:
        for hinweis in bericht.hinweise:
            print(f"   · {hinweis}")
        if bericht.stoerung:
            print(f"🛑 PILLOW-WACHE: {bericht.stoerung}")
        if bericht.funde:
            print(f"🛑 PILLOW-WACHE: {len(bericht.funde)} Fund(e) in "
                  f"{bericht.geprueft} Python-Dateien (Pin {bericht.pin}, "
                  f"Pillow {bericht.pillow})")
            for fund in bericht.funde:
                print(f"   ✗ {fund.kurz()}")
                print(f"::error file={fund.pfad},line={fund.zeile},"
                      f"title={fund.regel}::{fund.text}")
        else:
            print(f"✅ PILLOW-WACHE: {bericht.geprueft} Python-Dateien, 0 Funde "
                  f"(Pin {bericht.pin}, Pillow {bericht.pillow})")
    if stoerung:
        return 2
    return 1 if bericht.funde else 0


if __name__ == "__main__":
    sys.exit(main())
