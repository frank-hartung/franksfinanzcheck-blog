#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# ============================================================
#  ABHÄNGIGKEITS-WACHE – 58 offene Alerts, 0 belegbare Fundstellen
#  ------------------------------------------------------------
#  WARUM ES DIESE WACHE GIBT (24.10.2026)
#
#  GitHub meldete auf `main` 58 offene Schwachstellen
#  (7 kritisch, 30 hoch, 18 mäßig, 3 niedrig). Eine vollständige
#  Prüfung des ausgelieferten Bestands gegen dieselbe Advisory-
#  Datenbank, die Dependabot benutzt, ergab am selben Tag:
#
#      292 Abfragen (272 npm-Versionen, 16 pip-Pins, 5 Range-Untergrenzen)
#      → 0 Treffer.
#
#  Die Alarmliste war also älter als der Bestand. Zwei Ursachen
#  sind belegt und werden hier dauerhaft geschlossen:
#
#   U1  AUFLÖSUNGS-AMBIGUITÄT. `requirements-ci.in`,
#       `requirements-werkbank.txt` und `requirements-agent-reach.txt`
#       nannten Versionen als RANGE (`>=`, ohne Pin). Dependabot löst
#       solche Anforderungen EINMAL auf und merkt sich das Ergebnis.
#       Ändert sich nur `requirements-ci.txt` (die hashgesperrte
#       Auslieferungsdatei), sieht Dependabot keinen Anlass, die
#       Auflösung zu erneuern – der Alert überlebt die Heilung.
#       Heilung: jede Anforderung ist exakt gepinnt. Ein Pin ist
#       eine Aussage, ein Range ist eine Hoffnung.
#
#   U2  KEINE GEGENPROBE. Es gab keine Stimme im Repo, die den
#       ausgelieferten Bestand selbst gegen die Advisory-Datenbank
#       prüft. Der Sicherheitsstatus hing allein an GitHubs
#       Alarmtabelle – und die ist ein Cache, kein Beweis.
#       Heilung: diese Wache. Sie liest ALLE Manifeste (npm-Locks,
#       pip-Pins, Action-Pins, Docker-Tags), fragt die öffentliche
#       Advisory-API und nennt Paket, Version, Schweregrad, Fix und
#       Herkunftsdatei.
#
#  DIE DRITTE BLINDSTELLE (WF-E813 / #972, 01.11.2026)
#  --------------------------------------------------------------
#  Der Bestand war nach A1/A2 sauber gepinnt – und trotzdem lief
#  am 31.10.2026 ein grüner Struktur-Lauf neben einem roten Audit:
#  `pypdf==6.21.2` (7× HIGH) stand im Lock, Dependabot hatte den
#  Fix-PR (#988) geöffnet, aber der Struktur-Test sah keinen Grund,
#  ihn zu verlangen. Gleichzeitig installieren mehrere Workflows
#  Pakete AD HOC aus der Registry (`pip install pyyaml pypdf …`) –
#  diese Versionen stehen in keiner Requirements-Datei und wurden
#  vom Audit deshalb NIE geprüft. „0 Struktur-Fehler“ war damit
#  keine Aussage über alles, was ausgeliefert wird.
#  Zwei Regeln schließen das:
#    A7  Ein `pip install` in einem Workflow ohne `-r <datei>` ist
#        nur erlaubt, wenn JEDES Paket exakt gepinnt ist (`==`).
#    A8  Dasselbe für `pip install` im Image-Build (Dockerfile):
#        ein Build-Artefakt ist Auslieferung.
#  Und A9 macht den Audit selbst ehrlich: Liegt für die geprüfte
#  Version ein Fix vor, ist der Befund nur dann geschlossen, wenn
#  der BESTAND den Fix bereits ausliefert – sonst meldet der Lauf
#  „veralteter Pin“, nicht bloß „betroffen“.
#
#  VIERTE BLINDSTELLE · PYPI-NAMEN (05.12.2026)
#  --------------------------------------------------------------
#  `requirements-poppy.txt` schrieb `lxml_html_clean`; zwei neue
#  Advisories (GHSA-5gvf-7wqf-r4cv und GHSA-vfhw-gfwp-vxfj) waren in
#  GitHubs Advisory-Datenbank dagegen unter der PEP-503-Schreibweise
#  `lxml-html-clean` indiziert. Die Abfrage mit dem unveränderten
#  Unterstrich-Namen lieferte still 0 Treffer. Der Audit kanonisiert
#  deshalb PyPI-Namen vor Abfrage, Deduplizierung und A9-Abgleich:
#  Bindestrich, Unterstrich und Punkt sind dieselbe Distributions-ID.
#  Der Pin auf 0.4.7 und A9 halten beide XSS-Fixes dauerhaft fest.
#
#  ZWEI BETRIEBSARTEN, WEIL SIE VERSCHIEDENE FRAGEN BEANTWORTEN
#  ------------------------------------------------------------
#    --check   OFFLINE, deterministisch, in Sekunden:
#              Sind alle Anforderungen gepinnt, stimmen Quelle und
#              Hash-Lock überein, sind Actions mit SHA + Version
#              gepinnt, tragen Images feste Tags?
#              Diese Prüfung ist falsch-negativ-frei, weil sie nur
#              Syntax und Herkunft beurteilt – nie das Netz braucht.
#
#    --audit   ONLINE, täglich und auf Zuruf:
#              Ist eine ausgelieferte Version von einer bekannten
#              Schwachstelle betroffen? Nutzt dieselbe Logik wie
#              Dependabot (GitHub Advisory Database, serverseitige
#              Versionsprüfung über `affects=name@version`).
#              Ein Netzfehler ist STÖRUNG (Exit 2), kein Befund –
#              ungeprüft ist nicht sauber (Vertrag C34).
#
#  EIN BEFUND BRAUCHT EINEN HEILER
#  -------------------------------
#  Jeder Treffer nennt `first_patched_version`. Ist sie gesetzt,
#  ist die Heilung ein Pin auf genau diese Version. Ist sie leer
#  (kein Fix veröffentlicht), bleibt der Eintrag als bewusster
#  Befund stehen – er darf nicht stillschweigend verschwinden.
#
#  REGEL A10 · BEWUSSTER BEFUND MIT FRIST (22.12.2026)
#  ---------------------------------------------------
#  „Kein Fix veröffentlicht" war bisher ein Dauerzustand ohne
#  Entscheidung: Der Treffer blieb rot, aber niemand nannte, wie
#  lange, warum und mit welcher Massnahme. Genau so verkommt ein
#  Alarm zur Routine. A10 verwandelt den stillen Befund in eine
#  bezifferte, zeitlich begrenzte Akzeptanz:
#    · `data/abhaengigkeits_schutz_vertrag.json#akzeptierte_risiken`
#      nennt Paket, exakte Version, GHSA, Schwere, Anlass, die
#      dokumentierte Massnahme, Freigabeherkunft und eine Frist.
#    · Solange die Frist läuft und die Advisory-Datenbank keinen
#      Heiler nennt, ist der Treffer ein **bewusster Befund**:
#      sichtbar (Warnung, Bericht, `--json`), aber nicht blockierend.
#    · Erscheint ein Heiler (`first_patched_version` gesetzt) ODER
#      läuft die Frist ab, wird dieselbe Stelle wieder rot –
#      automatisch, ohne menschliches Nachdenken. Ein akzeptiertes
#      Risiko kann also nicht still werden; es kann nur auslaufen
#      oder überholt werden.
#  Belegt am 22.12.2026 an `pillow@13.0.0` (GHSA-rr9w-vmjp-9cg9,
#  GHSA-fmhg-jj2c-g77v, beide MEDIUM, `first_patched_version: null`):
#  Upstream hat die ImageMath-Validierung bereits auf Pillow-`main`
#  (`3656153cf7`, `ab309bc6b0`), aber kein Release erschien. Das Repo
#  ruft `ImageMath` nirgends auf – der verwundbare Pfad ist im
#  ausgelieferten Bestand nicht erreicht.
#
#  SABOTAGE-SCHUTZ
#  ---------------
#  `--selftest` baut Bäume im temporären Verzeichnis, vergiftet sie
#  gezielt und verlangt, dass GENAU die zuständige Regel feuert.
#  Dazu drei Gegenproben: (1) ein sauberer Baum bleibt grün,
#  (2) eine leere Advisory-Quelle erzeugt keinen Treffer,
#  (3) eine immer-treffende Quelle wird als Treffer gemeldet.
#  Eine Wache, die nur grün sein kann, ist keine Wache.
#
#  AUFRUF
#  ------
#    python3 scripts/abhaengigkeits_wache.py --check
#    python3 scripts/abhaengigkeits_wache.py --audit
#    python3 scripts/abhaengigkeits_wache.py --audit --json
#    python3 scripts/abhaengigkeits_wache.py --audit --report audit.md
#    python3 scripts/abhaengigkeits_wache.py --check --audit --json
#    python3 scripts/abhaengigkeits_wache.py --selftest
#
#  Exit: 0 = sauber · 1 = Befund · 2 = Störung/Werkzeugfehler.
# ============================================================
"""Abhängigkeits-Wache: Pin-Treue offline, Advisory-Audit online."""

from __future__ import annotations

import argparse
import datetime
import json
import os
import re
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

ROOT = Path(__file__).resolve().parents[1]

try:  # direkter Aufruf: scripts/ liegt auf dem Modulpfad
    from github_kommando import annotation as _kommando_annotation
except ImportError:  # Import als Paket (Tests: from scripts import ...)
    from scripts.github_kommando import annotation as _kommando_annotation

# --------------------------------------------------------------------------- #
#  Regel-IDs – stabil, weil CI-Annotationen und Tests sie zitieren.
# --------------------------------------------------------------------------- #
REGEL_PIN = "A1"          # Anforderung ohne exakten Pin
REGEL_SSOT = "A2"         # Quelle (.in) und Hash-Lock (.txt) driften
REGEL_LOCK = "A3"         # Manifest mit Abhängigkeiten ohne Lockfile (Warnung)
REGEL_AKTION = "A4"       # Action ohne SHA-Pin oder ohne Versionskommentar
REGEL_DOCKER = "A5"       # bewegliches Image-Tag
REGEL_MEHRFACH = "A6"     # gleiche Anforderung mit zwei Versionen
REGEL_LAUFZEIT = "A7"     # Ad-hoc-pip-Install im Workflow ohne Pin/Hash
REGEL_IMAGE_PIP = "A8"    # pip-Install im Image-Build ohne Pin
REGEL_UNTERGRENZE = "A9"  # Sicherheits-Untergrenze (Vertrag / overrides) unterschritten
REGEL_RISIKO = "A10"      # bewusster Befund: Akzeptanz mit Frist (oder deren Verfall)

SCHUTZ_VERTRAG_PFAD = "data/abhaengigkeits_schutz_vertrag.json"

# A10-Vertragsteil: `akzeptierte_risiken`. Fehlt der Schlüssel, gilt die
# Liste als leer (rückwärtskompatibel zu Verträgen aus der A9-Ära).
RISIKO_SCHLUESSEL = "akzeptierte_risiken"
RISIKO_STATUS_AKZEPTIERT = "akzeptiert"
RISIKO_FREIGABE_BETREIBER = "betreiber"
RISIKO_FELDER = (
    "id",
    "oekosystem",
    "paket",
    "version",
    "ghsa",
    "schwere",
    "freigabe",
    "seit",
    "frist",
    "anlass",
    "massnahme",
)
RISIKO_FELDER_OPTIONAL = ("status", "quelle")
RISIKO_ID = re.compile(r"^[a-z0-9][a-z0-9._-]{1,63}$")
RISIKO_GHSA = re.compile(r"^GHSA-[a-z0-9]{4}-[a-z0-9]{4}-[a-z0-9]{4}$", re.IGNORECASE)
RISIKO_DATUM = re.compile(r"^\d{4}-\d{2}-\d{2}$")

SCHWERE_FEHLER = "fehler"
SCHWERE_WARNUNG = "warnung"

# Reihenfolge der Schweregrade für die Sortierung im Bericht.
SCHWERE_RANG = {"critical": 0, "high": 1, "medium": 2, "low": 3, "unknown": 4}

# GitHub-Advisory-API. Öffentliche Daten, kein Sonderrecht nötig.
ADVISORY_API = "https://api.github.com/advisories"
API_VERSION = "2022-11-28"
MAX_ABFRAGEN = 900  # 5000/h authentifiziert; Reserve für Wiederholungen


# --------------------------------------------------------------------------- #
#  Datenmodell
# --------------------------------------------------------------------------- #
def normalisiere_paketname(oekosystem: str, name: str) -> str:
    """Kanonisiert Registry-Namen für Abgleich und Advisory-Abfragen.

    PyPI/PEP 503 behandelt Bindestriche, Unterstriche und Punkte äquivalent.
    GitHub führt einzelne Advisories dennoch unter der normalisierten
    Bindestrich-Schreibweise, daher muss z. B. `lxml_html_clean` vor der
    Abfrage zu `lxml-html-clean` werden.
    """
    wert = name.strip().lower()
    if oekosystem.strip().lower() in {"pip", "pypi"}:
        return re.sub(r"[-_.]+", "-", wert)
    return wert


@dataclass(frozen=True)
class Anforderung:
    """Eine Version, die ausgeliefert wird – mit Herkunft."""

    oekosystem: str          # npm | pip | actions
    name: str
    version: str
    quelle: str              # Repo-relativer Pfad
    zeile: int = 0
    herkunft: str = "pin"    # lock | pin | range | action

    @property
    def schluessel(self) -> Tuple[str, str, str]:
        oekosystem = self.oekosystem.lower()
        return (oekosystem, normalisiere_paketname(oekosystem, self.name), self.version)


@dataclass(frozen=True)
class Befund:
    regel: str
    schwere: str
    datei: str
    zeile: int
    text: str

    def als_dict(self) -> Dict[str, object]:
        return {
            "regel": self.regel,
            "schwere": self.schwere,
            "datei": self.datei,
            "zeile": self.zeile,
            "text": self.text,
        }


@dataclass(frozen=True)
class Treffer:
    oekosystem: str
    name: str
    version: str
    ghsa: str
    schwere: str
    zusammenfassung: str
    fix: Optional[str]
    quellen: Tuple[str, ...]
    herkunft: str

    def als_dict(self) -> Dict[str, object]:
        return {
            "oekosystem": self.oekosystem,
            "paket": self.name,
            "version": self.version,
            "ghsa": self.ghsa,
            "schwere": self.schwere,
            "zusammenfassung": self.zusammenfassung,
            "fix": self.fix,
            "quellen": list(self.quellen),
            "herkunft": self.herkunft,
        }


@dataclass(frozen=True)
class Risiko:
    """Ein bewusster Befund: ein Treffer, den die Frist noch trägt.

    A10 hält die Akzeptanz als eigenständigen Datensatz fest, damit sie
    überprüfbar bleibt: Form, Frist und Deckung sind maschinell prüfbar,
    nicht Banner im Kopf.
    """

    id: str
    oekosystem: str
    paket: str
    version: str
    ghsa: Tuple[str, ...]
    schwere: str
    freigabe: str
    seit: str
    frist: str
    anlass: str
    massnahme: str
    status: str = RISIKO_STATUS_AKZEPTIERT
    quelle: str = ""
    zeile: int = 0

    def als_dict(self) -> Dict[str, object]:
        return {
            "id": self.id,
            "oekosystem": self.oekosystem,
            "paket": self.paket,
            "version": self.version,
            "ghsa": list(self.ghsa),
            "schwere": self.schwere,
            "freigabe": self.freigabe,
            "seit": self.seit,
            "frist": self.frist,
            "anlass": self.anlass,
            "massnahme": self.massnahme,
            "status": self.status,
            "quelle": self.quelle,
        }


@dataclass
class Bilanz:
    geprueft: int = 0
    treffer: List[Treffer] = field(default_factory=list)
    akzeptierte_risiken: List[Risiko] = field(default_factory=list)
    stoerung: Optional[str] = None

    def als_dict(self) -> Dict[str, object]:
        nach_schwere: Dict[str, int] = {}
        for t in self.treffer:
            nach_schwere[t.schwere] = nach_schwere.get(t.schwere, 0) + 1
        return {
            "geprueft": self.geprueft,
            "treffer": len(self.treffer),
            "schwere": nach_schwere,
            "bewusste_befunde": len(self.akzeptierte_risiken),
            "akzeptierte_risiken": [r.als_dict() for r in self.akzeptierte_risiken],
            "stoerung": self.stoerung,
        }


class Stoerung(RuntimeError):
    """Die Prüfung konnte nicht durchgeführt werden (nicht: sie war sauber)."""


def _json_ohne_doppelte_schluessel(text: str) -> Tuple[object, List[str]]:
    """JSON lesen – doppelt beschriftete Schlüssel werden nicht still verworfen.

    Ein Chimäre-Baum (`json_einfassung_wache`) bleibt gültiges JSON, verliert
    aber je nach Parser eine der zwei Fassungen. Für den Schutz-Vertrag ist das
    genau der falsche Kompromiss: Hier muss die Fassung sichtbar sein, weil
    sonst ein Eintrag ungemerkt zum Zombi wird.
    """
    doppelt: List[str] = []

    def _paar_hook(paare: List[Tuple[str, object]]) -> Dict[str, object]:
        gesehen_lokal: set = set()
        for schluessel, _ in paare:
            if schluessel in gesehen_lokal and schluessel not in doppelt:
                doppelt.append(schluessel)
            gesehen_lokal.add(schluessel)
        return dict(paare)

    return json.loads(text, object_pairs_hook=_paar_hook), doppelt


def _datum_pruefen(wert: object, feld: str) -> str:
    """`YYYY-MM-DD` – oder ein hübscher Fehler, weil ein Tippfehler keine Frist ist."""
    text = str(wert or "").strip()
    if not RISIKO_DATUM.match(text):
        return f"`{feld}` ist kein Datum der Form `YYYY-MM-DD` (bekam `{text or 'leer'}`)."
    try:
        datetime.date.fromisoformat(text)
    except ValueError:
        return f"`{feld}` ist ein ungültiges Kalenderdatum (`{text}`)."
    return ""


def heute_utc() -> datetime.date:
    """Stichtag in UTC – bewusst nicht lokal, damit CI und Betreiber deckungsgleich urteilen."""
    return datetime.datetime.now(datetime.timezone.utc).date()


def _zeile_von(text: str, schluessel: str, wert: str) -> int:
    """Zeilennummer einer `"id": "…"`-Zeile – für Annotationen mit wirklichem Ort."""
    if not wert:
        return 0
    muster = re.compile(
        r'"' + re.escape(schluessel) + r'"\s*:\s*"' + re.escape(wert) + r'"'
    )
    for nr, zeile in enumerate(text.splitlines(), start=1):
        if muster.search(zeile):
            return nr
    return 0


def lese_risiken(root: Path) -> Tuple[List[Risiko], List[Befund]]:
    """Liest und prüft `akzeptierte_risiken` (A10) – Befund statt Absturz.

    Fail-closed: Ein Eintrag mit Formfehler wird nicht in die Liste
    übernommen. Er gewährt also keine Deckung, während er gleichzeitig
    als Befund sichtbar ist. Ein Vertrag, der schweigt, wäre schlimmer.

    Bewusst NICHT hier gemeldet: unlesbare Datei, kaputtes JSON und doppelt
    beschriftete Schlüssel. Das ist Regelfall A9 und dort schon bestraft –
    dieselbe Ursache zweimal zu melden, kostet nur Annotationsbudget.
    """
    pfad = root / SCHUTZ_VERTRAG_PFAD
    if not pfad.is_file():
        return [], []
    try:
        text = pfad.read_text(encoding="utf-8")
        daten, _doppelt = _json_ohne_doppelte_schluessel(text)
    except (OSError, json.JSONDecodeError):
        return [], []
    if not isinstance(daten, dict):
        return [], [
            Befund(REGEL_RISIKO, SCHWERE_FEHLER, SCHUTZ_VERTRAG_PFAD, 1,
                   "Schutz-Vertrag muss ein Objekt sein.")
        ]
    if RISIKO_SCHLUESSEL not in daten:
        return [], []
    roh_liste = daten[RISIKO_SCHLUESSEL]
    if not isinstance(roh_liste, list):
        return [], [
            Befund(REGEL_RISIKO, SCHWERE_FEHLER, SCHUTZ_VERTRAG_PFAD, 1,
                   f"`{RISIKO_SCHLUESSEL}` muss eine Liste sein.")
        ]

    risiken: List[Risiko] = []
    befunde: List[Befund] = []
    ids: set = set()
    for idx, roh in enumerate(roh_liste, start=1):
        def befund(fehler: str) -> None:
            befunde.append(
                Befund(REGEL_RISIKO, SCHWERE_FEHLER, SCHUTZ_VERTRAG_PFAD,
                       _zeile_von(text, "id", str(roh.get("id", ""))) if isinstance(roh, dict) else 0,
                       f"{RISIKO_SCHLUESSEL}[{idx}]: {fehler}")
            )

        if not isinstance(roh, dict):
            befund("Eintrag muss ein Objekt sein.")
            continue
        fehlend = [f for f in RISIKO_FELDER if f not in roh]
        if fehlend:
            befund(f"ohne Pflichtfeld {', '.join(fehlend)}.")
            continue
        fremd = sorted(set(roh) - set(RISIKO_FELDER) - set(RISIKO_FELDER_OPTIONAL))
        if fremd:
            befund(f"mit unbekanntem Feld {', '.join(fremd)} – Tippfehler machen eine "
                  "Akzeptanz unprüfbar.")
            continue

        ident = str(roh["id"]).strip()
        if not RISIKO_ID.match(ident):
            befund(f"`id` `{ident}` entspricht nicht `[a-z0-9][a-z0-9._-]{{1,63}}`.")
            continue
        if ident in ids:
            befund(f"`id` `{ident}` kommt doppelt vor – zwei Akzeptanzen für denselben "
                  "Befund sind eine Entscheidung zu viel.")
            continue

        oekosystem = str(roh["oekosystem"]).strip().lower()
        if oekosystem not in ("npm", "pip", "actions"):
            befund(f"`oekosystem` `{oekosystem}` ist nicht npm|pip|actions.")
            continue
        paket = normalisiere_paketname(oekosystem, str(roh["paket"]))
        if not paket:
            befund("`paket` ist leer.")
            continue
        version = str(roh["version"]).strip()
        if versions_schluessel(version) is None:
            befund(f"`version` `{version}` ist keine gültige Versionsangabe – eine "
                  "Akzeptanz braucht die exakte Version.")
            continue
        if not isinstance(roh["ghsa"], list) or not roh["ghsa"]:
            befund("`ghsa` muss eine nicht-leere Liste sein.")
            continue
        ghsa: List[str] = []
        ungueltig = False
        for eintrag in roh["ghsa"]:
            wert = str(eintrag).strip()
            if not RISIKO_GHSA.match(wert):
                befund(f"`ghsa`-Eintrag `{wert}` ist keine GHSA-Kennung.")
                ungueltig = True
                break
            # Die Schreibweise bleibt die des Vertrags; der Abgleich in
            # `_finde_risiko` vergleicht case-insensitiv.
            ghsa.append(wert)
        if ungueltig:
            continue
        schwere = str(roh["schwere"]).strip().lower()
        if schwere not in SCHWERE_RANG:
            befund(f"`schwere` `{schwere}` ist nicht einer der bekannten Grade "
                  f"({', '.join(sorted(SCHWERE_RANG))}).")
            continue
        freigabe = str(roh["freigabe"]).strip().lower()
        if freigabe != RISIKO_FREIGABE_BETREIBER:
            befund(f"`freigabe` `{freigabe}` ist nicht `{RISIKO_FREIGABE_BETREIBER}` – eine "
                  "Akzeptanz ohne benannten Freigeber ist keine Entscheidung.")
            continue
        status = str(roh.get("status", RISIKO_STATUS_AKZEPTIERT)).strip().lower()
        if status != RISIKO_STATUS_AKZEPTIERT:
            befund(f"`status` `{status}` ist nicht `{RISIKO_STATUS_AKZEPTIERT}`.")
            continue
        seit = str(roh["seit"]).strip()
        fehler = _datum_pruefen(seit, "seit")
        if fehler:
            befund(fehler)
            continue
        frist = str(roh["frist"]).strip()
        fehler = _datum_pruefen(frist, "frist")
        if fehler:
            befund(fehler)
            continue
        if frist <= seit:
            befund(f"`frist` {frist} liegt nicht nach `seit` {seit} – eine Akzeptanz "
                  "mit eigener Vergangenheit ist eine rückwärtsgewandte Entscheidung.")
            continue
        anlass = str(roh["anlass"]).strip()
        if not anlass:
            befund("`anlass` ist leer – ohne Begründung ist eine Akzeptanz nicht "
                  "nachvollziehbar.")
            continue
        massnahme = str(roh["massnahme"]).strip()
        if not massnahme:
            befund("`massnahme` ist leer – ein akzeptiertes Risiko braucht die "
                  "dokumentierte Gegenmassnahme.")
            continue

        ids.add(ident)
        risiken.append(
            Risiko(
                id=ident,
                oekosystem=oekosystem,
                paket=paket,
                version=version,
                ghsa=tuple(sorted(set(ghsa))),
                schwere=schwere,
                freigabe=freigabe,
                seit=seit,
                frist=frist,
                anlass=anlass,
                massnahme=massnahme,
                status=status,
                quelle=str(roh.get("quelle", "")).strip(),
                zeile=_zeile_von(text, "id", ident),
            )
        )
    return risiken, befunde


def _finde_risiko(risiken: Sequence[Risiko], treffer: Treffer) -> Optional[Risiko]:
    """Der Eintrag, der genau diesen Treffer deckt – Ökosystem, Name, Version, GHSA."""
    name = normalisiere_paketname(treffer.oekosystem, treffer.name)
    treffer_ghsa = (treffer.ghsa or "").upper()
    for risiko in risiken:
        if (
            risiko.oekosystem == treffer.oekosystem.lower()
            and risiko.paket == name
            and risiko.version == treffer.version
            # GHSA-Kennungen vergleicht die Deckung case-insensitiv: Der Vertrag
            # schreibt sie kleiner als die Advisory-Antwort – die Deckung darf
            # nicht an der Schreibweise scheitern.
            and treffer_ghsa in {g.upper() for g in risiko.ghsa}
        ):
            return risiko
    return None


def wende_risiken_an(
    treffer: Sequence[Treffer],
    risiken: Sequence[Risiko],
    heute: Optional[datetime.date] = None,
) -> Tuple[List[Treffer], List[Risiko], List[Befund]]:
    """Deckt akzeptierte Risiken ab – oder eskaliert, sobald die Grundlage wegfällt.

    Drei Zustände, drei Folgen:
      · keine Deckung            -> Treffer bleibt blockierend (Status quo).
      · Deckung, Frist läuft,
        kein Heiler veröffentlicht -> bewusster Befund (sichtbar, nicht blockierend).
      · Deckung, aber Heiler
        erschienen ODER Frist
        abgelaufen                -> A10-Fehler, der Treffer bleibt zusätzlich
                                     blockierend. Nichts verschwindet still.
    """
    stichtag = (heute or heute_utc()).isoformat()
    verbleibend: List[Treffer] = []
    akzeptierte: List[Risiko] = []
    befunde: List[Befund] = []
    for fund in treffer:
        risiko = _finde_risiko(risiken, fund)
        if risiko is None:
            verbleibend.append(fund)
            continue
        if fund.fix:
            befunde.append(
                Befund(
                    REGEL_RISIKO, SCHWERE_FEHLER, SCHUTZ_VERTRAG_PFAD, risiko.zeile,
                    f"Heiler erschienen: {fund.name}@{fund.version} ({fund.ghsa}) hat "
                    f"`first_patched_version {fund.fix}`. Die Akzeptanz `{risiko.id}` "
                    "ist damit hinfällig – heilen oder die Frist neu begründen.",
                )
            )
            verbleibend.append(fund)
            continue
        if risiko.frist < stichtag:
            befunde.append(
                Befund(
                    REGEL_RISIKO, SCHWERE_FEHLER, SCHUTZ_VERTRAG_PFAD, risiko.zeile,
                    f"Akzeptanz `{risiko.id}` ist am {risiko.frist} abgelaufen – "
                    "heilen, neu freigenen oder streichen. Ein bewusster Befund darf "
                    "kein Dauerzustand werden.",
                )
            )
            verbleibend.append(fund)
            continue
        if risiko not in akzeptierte:
            akzeptierte.append(risiko)
    return verbleibend, akzeptierte, befunde


def pruefe_risikoliste(root: Path, heute: Optional[datetime.date] = None) -> List[Befund]:
    """A10 offline: Vertragsform und Frist – deterministisch, ohne Netz."""
    risiken, befunde = lese_risiken(root)
    stichtag = heute or heute_utc()
    for risiko in risiken:
        if risiko.frist < stichtag.isoformat():
            befunde.append(
                Befund(
                    REGEL_RISIKO, SCHWERE_FEHLER, SCHUTZ_VERTRAG_PFAD, risiko.zeile,
                    f"Akzeptanz `{risiko.id}` ist am {risiko.frist} abgelaufen "
                    f"(Stichtag {stichtag.isoformat()}) – heilen, neu freigeben oder "
                    "streichen.",
                )
            )
    # Zochnell-Prüfung: Ein Eintrag, der nichts mehr im Bestand deckt, ist ein
    # Zombi. Der schadet nicht, verkommt aber zur Manier – darum Warnung, kein Fehler.
    try:
        bestand = {
            (a.oekosystem.lower(), normalisiere_paketname(a.oekosystem, a.name), a.version)
            for a in sammle_abhaengigkeiten(root)
            if a.version
        }
    except Stoerung:
        return befunde
    for risiko in risiken:
        if (risiko.oekosystem, risiko.paket, risiko.version) not in bestand:
            befunde.append(
                Befund(
                    REGEL_RISIKO, SCHWERE_WARNUNG, SCHUTZ_VERTRAG_PFAD, risiko.zeile,
                    f"`{risiko.id}` deckt {risiko.oekosystem}:{risiko.paket}@"
                    f"{risiko.version} ab, das im Bestand nicht ausgeliefert wird – "
                    "aus dem Vertrag streichen.",
                )
            )
    return befunde


def json_strict(text: str, quelle: str) -> Dict[str, object]:
    """JSON lesen – ungültig ODER doppelt beschriftet ist eine Störung.

    WARUM (14.12.2026, Dauerheilung der #1545/#1546-Merge-Korruption):
    Der Squash-Merge von #1545 (lighthouse 13.7.0) traf auf #1546
    (jsdom 31.0.1) und hinterließ in `package.json` und
    `package-lock.json` dieselben Schlüssel zweimal – die eine Zeile ohne
    Kommaseparator. `json.loads` hätte die Duplicate-Variante still den
    LETZTEN Wert genommen: Die ältere Version wäre weiter ausgeliefert,
    während jeder Reader „gültiges JSON" meldet. Ein stiller Rückfall ist
    genau die Fehlerklasse, die diese Wache schließen soll. Dieser Loader
    weigert sich bei beiden Varianten.
    """
    def objekte(paare: List[Tuple[str, object]]) -> Dict[str, object]:
        gesehen: Dict[str, object] = {}
        for schluessel, wert in paare:
            if schluessel in gesehen:
                raise Stoerung(
                    f"{quelle}: Schlüssel `{schluessel}` steht zweimal in demselben Objekt"
                )
            gesehen[schluessel] = wert
        return gesehen

    try:
        return json.loads(text, object_pairs_hook=objekte)
    except json.JSONDecodeError as fehler:
        raise Stoerung(
            f"{quelle}: kein gültiges JSON ({fehler.msg}, Zeile {fehler.lineno})"
        ) from fehler


def _stoerung_datei(text: str) -> str:
    """Den Dateinamen aus einer Störungs-Meldung herauslesen."""
    return text.split(":", 1)[0].strip() or "<unbekannt>"


def _befundstext(fehler: Stoerung, rel: str) -> str:
    """Die Störung ohne doppelten Dateinamen – er steht schon im Befund."""
    text = str(fehler)
    praefix = f"{rel}: "
    return text[len(praefix):] if text.startswith(praefix) else text


# --------------------------------------------------------------------------- #
#  Parser – Requirements
# --------------------------------------------------------------------------- #
RE_REQ_NAME = re.compile(r"^(?P<name>[A-Za-z0-9][A-Za-z0-9._-]*)")
RE_REQ_OP = re.compile(r"^\s*(?P<op>===|==|~=|>=|<=|!=|>|<)\s*(?P<ver>[^\s;#]+)")
RE_HASH = re.compile(r"--hash=\S+")
RE_URL = re.compile(r"^(?:[a-z][a-z0-9+.-]*://|git\+|\.{0,2}/)")


def _fortsetzungen(roh: str) -> Iterable[Tuple[int, str]]:
    """Führt Backslash-Fortsetzungen zusammen und behält die Startzeile."""
    puffer = ""
    startzeile = 0
    for nummer, zeile in enumerate(roh.splitlines(), start=1):
        if not puffer:
            startzeile = nummer
        ohne_ende = zeile.rstrip()
        if ohne_ende.endswith("\\"):
            puffer += ohne_ende[:-1] + " "
            continue
        puffer += zeile
        yield startzeile, puffer
        puffer = ""
    if puffer:
        yield startzeile, puffer


def parse_requirements(text: str, quelle: str = "<memory>") -> List[Anforderung]:
    """Liest eine Requirements-Datei ohne Netz und ohne pip.

    Erkennt Pins (`==`), Bereiche (`>=`, `~=`, …) und ungepinnte
    Zeilen. Kommentare, `--hash`-Blöcke, Extras und Marker werden
    entfernt, damit nur die Version übrig bleibt, die installiert
    würde.
    """
    ergebnis: List[Anforderung] = []
    for nummer, roh in _fortsetzungen(text):
        zeile = RE_HASH.sub(" ", roh)
        zeile = zeile.split(" #", 1)[0].strip()
        if not zeile or zeile.startswith("#"):
            continue
        if zeile.startswith("-"):
            # -r/-c/--index-url/--extra-index-url: keine Version, keine Aussage.
            continue
        if RE_URL.match(zeile):
            # Direkte URL-Abhängigkeit (Agent Reach): Version steckt im Pfad.
            continue
        name_treffer = RE_REQ_NAME.match(zeile)
        if not name_treffer:
            continue
        name = name_treffer.group("name")
        rest = zeile[name_treffer.end():]
        # Extras entfernen: Paket[extra1,extra2]==1.2.3
        rest = re.sub(r"^\s*\[[^\]]*\]", "", rest)
        # Umgebungsmarker abschneiden: ; python_version >= "3.10"
        rest = rest.split(";", 1)[0]
        op_treffer = RE_REQ_OP.match(rest)
        if not op_treffer:
            ergebnis.append(Anforderung("pip", name, "", quelle, nummer, "range"))
            continue
        op = op_treffer.group("op")
        version = op_treffer.group("ver")
        if op == "==":
            # Wildcard-Pins (==1.2.*) sind Bereiche, keine Pins.
            if version.endswith(".*"):
                ergebnis.append(Anforderung("pip", name, version, quelle, nummer, "range"))
            else:
                ergebnis.append(Anforderung("pip", name, version, quelle, nummer, "pin"))
        else:
            ergebnis.append(Anforderung("pip", name, version, quelle, nummer, "range"))
    return ergebnis


# --------------------------------------------------------------------------- #
#  Parser – npm-Lockfiles
# --------------------------------------------------------------------------- #
def parse_lockfile(text: str, quelle: str = "<memory>") -> List[Anforderung]:
    """Liest lockfileVersion 2/3 (Feld `packages`)."""
    daten = json_strict(text, quelle)
    pakete = daten.get("packages")
    if not isinstance(pakete, dict):
        return []
    ergebnis: List[Anforderung] = []
    for pfad, eintrag in pakete.items():
        if not pfad:
            continue  # Wurzel-Eintrag trägt die Deklaration, nicht die Auflösung
        if not isinstance(eintrag, dict):
            continue
        if eintrag.get("link") is True:
            continue
        version = eintrag.get("version")
        if not isinstance(version, str) or not version:
            continue
        name = eintrag.get("name")
        if not isinstance(name, str) or not name:
            name = pfad.split("node_modules/")[-1]
        ergebnis.append(Anforderung("npm", name, version, quelle, 0, "lock"))
    return ergebnis


# --------------------------------------------------------------------------- #
#  Parser – GitHub Actions
# --------------------------------------------------------------------------- #
RE_USES = re.compile(
    r"""^\s*(?:-\s*)?uses:\s*["']?
        (?P<name>(?!\./|docker://)[^@"'\s]+)
        @(?P<ref>[^"'\s#]+)
        ["']?
        \s*(?:\#\s*(?P<version>v?\d+(?:\.\d+){0,2}))?""",
    re.VERBOSE,
)
RE_SHA = re.compile(r"^[0-9a-f]{40}$")
RE_SEMVER = re.compile(r"^v?(\d+)(?:\.(\d+))?(?:\.(\d+))?$")


def parse_workflow(text: str, quelle: str = "<memory>") -> List[Anforderung]:
    """Liest Action-Pins samt Versionskommentar (`# v7.0.1`)."""
    ergebnis: List[Anforderung] = []
    for nummer, zeile in enumerate(text.splitlines(), start=1):
        if "uses:" not in zeile:
            continue
        treffer = RE_USES.match(zeile)
        if not treffer:
            continue
        name = treffer.group("name").strip()
        ref = treffer.group("ref").strip()
        version = treffer.group("version")
        if not version:
            continue  # A4 meldet den fehlenden Kommentar separat
        roh = RE_SEMVER.match(version)
        if not roh:
            continue
        teile = [int(g) if g else 0 for g in roh.groups()]
        # Actions werden über Major.Version gepflegt; die Advisory-Ranges
        # der actions-Ökosysteme sind ebenfalls semver-basiert.
        version_normalisiert = ".".join(str(t) for t in teile)
        herkunft = "action" if RE_SHA.match(ref) else "range"
        ergebnis.append(Anforderung("actions", name, version_normalisiert, quelle, nummer, herkunft))
    return ergebnis


# --------------------------------------------------------------------------- #
#  Parser – Container
# --------------------------------------------------------------------------- #
RE_IMAGE = re.compile(r"^\s*image:\s*[\"']?(?P<bild>[^\"'\s#]+)")
RE_FROM = re.compile(r"^\s*FROM\s+(?:--platform=\S+\s+)?(?P<bild>[^\s#]+)", re.IGNORECASE)


def parse_container(text: str, quelle: str = "<memory>") -> List[Befund]:
    """Bewegliche Image-Tags sind keine Reproduzierbarkeit."""
    befunde: List[Befund] = []
    for nummer, zeile in enumerate(text.splitlines(), start=1):
        for muster in (RE_IMAGE, RE_FROM):
            treffer = muster.match(zeile)
            if not treffer:
                continue
            bild = treffer.group("bild")
            if "$" in bild or bild == "scratch" or "@sha256:" in bild:
                continue
            tag = bild.rsplit(":", 1)[1] if ":" in bild.split("/")[-1] else ""
            if tag in ("", "latest"):
                befunde.append(
                    Befund(
                        REGEL_DOCKER,
                        SCHWERE_WARNUNG,
                        quelle,
                        nummer,
                        f"Bewegliches Image `{bild}` – bitte festen Tag oder Digest pinnen.",
                    )
                )
    return befunde


# --------------------------------------------------------------------------- #
#  Bestandsaufnahme
# --------------------------------------------------------------------------- #
def _rel(pfad: Path, root: Path) -> str:
    try:
        return pfad.relative_to(root).as_posix()
    except ValueError:
        return pfad.as_posix()


def finde_dateien(root: Path, muster: str) -> List[Path]:
    return sorted(p for p in root.glob(muster) if p.is_file())


def sammle_abhaengigkeiten(root: Path) -> List[Anforderung]:
    """Alle ausgelieferten Versionen – die Grundlage beider Betriebsarten."""
    ergebnis: List[Anforderung] = []

    for pfad in finde_dateien(root, "requirements*.txt"):
        ergebnis += parse_requirements(pfad.read_text(encoding="utf-8"), _rel(pfad, root))

    for pfad in root.glob("**/package-lock.json"):
        if "node_modules" in pfad.parts:
            continue
        ergebnis += parse_lockfile(pfad.read_text(encoding="utf-8"), _rel(pfad, root))

    for ordner in (".github/workflows", ".github/actions"):
        for pfad in (root / ordner).glob("**/*.yml"):
            ergebnis += parse_workflow(pfad.read_text(encoding="utf-8"), _rel(pfad, root))

    return ergebnis


# --------------------------------------------------------------------------- #
#  Offline-Prüfung
# --------------------------------------------------------------------------- #
def _manifest_paare(root: Path) -> List[Tuple[Path, Optional[Path]]]:
    paare: List[Tuple[Path, Optional[Path]]] = []
    for manifest in sorted(root.glob("**/package.json")):
        if "node_modules" in manifest.parts or ".claude" in manifest.parts:
            continue
        lock = manifest.with_name("package-lock.json")
        paare.append((manifest, lock if lock.exists() else None))
    return paare


def pruefe_manifest_paar(manifest: Path, lock: Optional[Path], root: Path) -> List[Befund]:
    befunde: List[Befund] = []
    rel = _rel(manifest, root)
    try:
        daten = json_strict(manifest.read_text(encoding="utf-8"), rel)
    except Stoerung as fehler:
        return [
            Befund(
                REGEL_LOCK,
                SCHWERE_FEHLER,
                rel,
                0,
                f"package.json ist nicht lesbar: {_befundstext(fehler, rel)}",
            )
        ]
    felder = ("dependencies", "devDependencies", "optionalDependencies", "peerDependencies")
    anzahl = sum(len(daten.get(feld) or {}) for feld in felder)
    if anzahl and lock is None:
        befunde.append(
            Befund(
                REGEL_LOCK,
                SCHWERE_WARNUNG,
                _rel(manifest, root),
                0,
                f"{anzahl} deklarierte Abhängigkeit(en), aber kein package-lock.json – "
                "die aufgelösten Versionen sind nicht nachweisbar.",
            )
        )
    if lock is not None:
        # Das Lockfile muss LESBAR sein – unabhängig davon, ob ein
        # Mindestversions-Vertrag existiert. Ein Merge, der es korrumpiert,
        # bricht jeden npm-Gate und die Sicherheits-Wache; das darf ein
        # strukturierter Befund sein, kein Absturz und kein stilles Nichtsnuten.
        try:
            parse_lockfile(lock.read_text(encoding="utf-8"), _rel(lock, root))
        except Stoerung as fehler:
            rel_lock = _rel(lock, root)
            befunde.append(
                Befund(
                    REGEL_LOCK,
                    SCHWERE_FEHLER,
                    rel_lock,
                    0,
                    _befundstext(fehler, rel_lock),
                )
            )
    return befunde


def pruefe_requirement_datei(pfad: Path, root: Path) -> List[Befund]:
    befunde: List[Befund] = []
    for anforderung in parse_requirements(pfad.read_text(encoding="utf-8"), _rel(pfad, root)):
        if anforderung.herkunft == "pin":
            continue
        if not anforderung.version:
            befunde.append(
                Befund(
                    REGEL_PIN,
                    SCHWERE_FEHLER,
                    _rel(pfad, root),
                    anforderung.zeile,
                    f"`{anforderung.name}` ist ohne Version genannt – Dependabot "
                    "löst das einmal auf und hält das Ergebnis fest. Bitte exakt pinnen.",
                )
            )
        else:
            befunde.append(
                Befund(
                    REGEL_PIN,
                    SCHWERE_FEHLER,
                    _rel(pfad, root),
                    anforderung.zeile,
                    f"`{anforderung.name}` ist als Bereich genannt (Untergrenze "
                    f"{anforderung.version}) – ein Bereich lässt die aufgelöste Version offen. "
                    "Bitte `==<version>` schreiben.",
                )
            )
    return befunde


def pruefe_ssot(root: Path) -> List[Befund]:
    """`requirements-ci.in` ist die Quelle, `requirements-ci.txt` die Auslieferung."""
    befunde: List[Befund] = []
    quelle = root / "requirements-ci.in"
    sperre = root / "requirements-ci.txt"
    if not quelle.exists() or not sperre.exists():
        return befunde
    pins_quelle = {
        a.name.lower(): a
        for a in parse_requirements(quelle.read_text(encoding="utf-8"), "requirements-ci.in")
        if a.herkunft == "pin"
    }
    pins_sperre = {
        a.name.lower(): a
        for a in parse_requirements(sperre.read_text(encoding="utf-8"), "requirements-ci.txt")
        if a.herkunft == "pin"
    }
    for name, pin in sorted(pins_quelle.items()):
        gesperrt = pins_sperre.get(name)
        if gesperrt is None:
            befunde.append(
                Befund(
                    REGEL_SSOT,
                    SCHWERE_FEHLER,
                    "requirements-ci.in",
                    pin.zeile,
                    f"`{pin.name}=={pin.version}` fehlt im Hash-Lock `requirements-ci.txt`.",
                )
            )
            continue
        if gesperrt.version != pin.version:
            befunde.append(
                Befund(
                    REGEL_SSOT,
                    SCHWERE_FEHLER,
                    "requirements-ci.in",
                    pin.zeile,
                    f"`{pin.name}` driftet: Quelle {pin.version}, Auslieferung "
                    f"{gesperrt.version}. Der Hash-Lock ist die Wahrheit.",
                )
            )
    return befunde


def pruefe_actions(root: Path) -> List[Befund]:
    befunde: List[Befund] = []
    for ordner in (".github/workflows", ".github/actions"):
        for pfad in sorted((root / ordner).glob("**/*.yml")):
            rel = _rel(pfad, root)
            for nummer, zeile in enumerate(pfad.read_text(encoding="utf-8").splitlines(), start=1):
                if "uses:" not in zeile:
                    continue
                treffer = RE_USES.match(zeile)
                if not treffer:
                    continue
                ref = treffer.group("ref").strip()
                if not RE_SHA.match(ref):
                    befunde.append(
                        Befund(
                            REGEL_AKTION,
                            SCHWERE_FEHLER,
                            rel,
                            nummer,
                            f"Action `{treffer.group('name')}` hängt an `{ref}` statt an "
                            "einer Commit-SHA – Lieferketten-Risiko.",
                        )
                    )
                if not treffer.group("version"):
                    befunde.append(
                        Befund(
                            REGEL_AKTION,
                            SCHWERE_WARNUNG,
                            rel,
                            nummer,
                            f"Action `{treffer.group('name')}` hat keinen Versionskommentar "
                            "(`# vX.Y.Z`) – ohne ihn ist die Version im Audit nicht prüfbar.",
                        )
                    )
    return befunde


def pruefe_doppelte(root: Path) -> List[Befund]:
    """Zwei Versionen desselben Pakets in derselben Datei sind ein Stillstand."""
    befunde: List[Befund] = []
    for pfad in finde_dateien(root, "requirements*.txt"):
        gesehen: Dict[str, Anforderung] = {}
        for anforderung in parse_requirements(pfad.read_text(encoding="utf-8"), _rel(pfad, root)):
            if anforderung.herkunft != "pin":
                continue
            paket_key = normalisiere_paketname("pip", anforderung.name)
            vorher = gesehen.get(paket_key)
            if vorher and vorher.version != anforderung.version:
                befunde.append(
                    Befund(
                        REGEL_MEHRFACH,
                        SCHWERE_FEHLER,
                        _rel(pfad, root),
                        anforderung.zeile,
                        f"`{anforderung.name}` steht zweimal mit verschiedenen Versionen "
                        f"({vorher.version} und {anforderung.version}).",
                    )
                )
            gesehen[paket_key] = anforderung
    return befunde


RE_PIP_INSTALL = re.compile(r"\bpip3?\s+install\b|\bpython3?\s+-m\s+pip\s+install\b")
RE_INSTALL_ZEILE = re.compile(
    r"""^\s*(?:-\s*)?(?P<name>[A-Za-z0-9][A-Za-z0-9._-]*)
        (?P<extra>\[[^\]]*\])?
        (?P<rest>.*)$""",
    re.VERBOSE,
)
# Argumente, die kein Paket nennen, sondern den Aufruf steuern.
WERKZEUG_PAKETE = {"pip", "setuptools", "wheel"}
PIP_SCHALTER_MIT_WERT = {
    "--index-url", "-i", "--extra-index-url", "--find-links", "-f", "--trusted-host",
    "--target", "-t", "--prefix", "--root", "--platform", "--python-version",
    "--implementation", "--abi", "--src", "--upgrade-strategy", "--timeout",
    "--retries", "--cache-dir", "--log", "--proxy", "--cert", "--client-cert",
    "--constraint", "-c", "--requirement", "-r", "--progress-bar", "--only-binary",
    "--no-binary", "--config-settings", "-C", "--report", "--python", "--editable", "-e",
    "--global-option", "--install-option",
}


def _pip_argumente(zeile: str) -> List[str]:
    """Zerlegt eine `pip install …`-Zeile in ihre Argumente (ohne Kommentar).

    Reihenfolge ist wichtig: Erst den Befehl FINDEN, dann hinter ihm
    abschneiden. Wer vorher an `&&` trennt, verliert genau die Kette, um die
    es geht – `apt-get install … && pip install …` (Whisper-Image) war
    deshalb am 01.11.2026 unsichtbar.
    """
    # Reine Kommentarzeilen (Dockerfile/YAML) nennen keinen Befehl – der
    # Satz „wird nach pip install wieder entfernt“ ist Prosa, kein Install.
    if zeile.lstrip().startswith("#"):
        return []
    treffer = RE_PIP_INSTALL.search(zeile)
    if not treffer:
        return []
    # Zitat-Erkennung: `… pip install X …` in Prosa (Rat, Fehlertext) steht
    # mitten im Satz; ein echter Aufruf steht am Zeilenanfang (nach
    # Einrückung) oder nach einem Shell-Trenner.
    vorher = zeile[: treffer.start()]
    if vorher.strip() and not re.search(r"(?:^|[|;]|&&?|run:|RUN |\$\()\s*$", vorher):
        return []
    rest = zeile[treffer.end():]
    for trenner in (" #", "\t#", "||", "&&", ";", "|"):
        rest = rest.split(trenner, 1)[0]
    rest = rest.split("`", 1)[0]
    return rest.replace("\\", " ").split()


def pruefe_pip_ad_hoc(text: str, quelle: str, regel: str) -> List[Befund]:
    """A7/A8: `pip install` ohne Requirements-Datei muss exakt gepinnt sein.

    WARUM (WF-E813 / #972): Ein Ad-hoc-Install ist eine ausgelieferte
    Version ohne Manifest. Sie fehlt in `requirements-ci.txt`, wird vom
    Advisory-Audit nie abgefragt und von Dependabot nie aktualisiert –
    der Bestand kann also nachweislich grün sein und trotzdem eine
    bekannte Schwachstelle im Lauf tragen. Ein `==` macht daraus eine
    Aussage; `--require-hashes` ist für `-r`-Dateien weiterhin Pflicht
    (die Wache prüft die Pins dort über A1/A2).
    """
    befunde: List[Befund] = []
    for nummer, roh in _fortsetzungen(text):
        argumente = _pip_argumente(roh)
        if not argumente:
            continue
        if any(a in ("-r", "--requirement") or a.startswith("--requirement=") for a in argumente):
            # Gepflegte Requirements-Datei: A1/A2 prüfen die Pins dort.
            continue
        if any(a == "-e" or a == "--editable" or a.startswith("-e") and a != "-e"
               for a in argumente):
            continue
        if any(a in ("--version", "-V", "--help", "-h") for a in argumente):
            continue
        offen: List[str] = []
        ueberspringen = False
        for roh_arg in argumente:
            if ueberspringen:
                ueberspringen = False
                continue
            arg = roh_arg.strip('"\'')
            if not arg or arg.startswith("-") and arg not in ("-e",):
                if arg in PIP_SCHALTER_MIT_WERT:
                    ueberspringen = True
                continue
            if RE_URL.match(arg) or arg.startswith(".") or "/" in arg:
                # URL/Pfad-Abhängigkeit: keine Version, keine Registry-Aussage.
                continue
            treffer = RE_INSTALL_ZEILE.match(arg)
            if not treffer:
                continue
            # Werkzeug-Aktualisierung (pip/setuptools/wheel) ist kein
            # ausgeliefertes Paket, sondern das Installationsprogramm selbst.
            if treffer.group("name").lower() in WERKZEUG_PAKETE:
                continue
            rest = treffer.group("rest") or ""
            if "==" in rest and "==" in rest.split(";")[0]:
                version = rest.split("==", 1)[1].split(";")[0].split(",")[0].strip()
                if version.endswith(".*"):
                    offen.append(f"{treffer.group('name')}{rest.split(';')[0].strip()}")
                continue
            offen.append(arg)
        for paket in offen:
            befunde.append(
                Befund(
                    regel,
                    SCHWERE_FEHLER,
                    quelle,
                    nummer,
                    f"`pip install {paket}` nennt keine exakte Version. Eine Ad-hoc-"
                    "Installation steht in keinem Manifest: Sie wird nie auditiert und nie "
                    "aktualisiert. Bitte `==<version>` schreiben oder eine gepinnte "
                    "Requirements-Datei mit `-r` verwenden.",
                )
            )
    return befunde


def pruefe_laufzeit_installationen(root: Path) -> List[Befund]:
    """A7: Workflows · A8: Image-Builds (Dockerfiles) mit pip."""
    befunde: List[Befund] = []
    for ordner in (".github/workflows", ".github/actions"):
        for pfad in sorted((root / ordner).glob("**/*.yml")):
            befunde += pruefe_pip_ad_hoc(
                pfad.read_text(encoding="utf-8"), _rel(pfad, root), REGEL_LAUFZEIT
            )
    for pfad in sorted(root.glob("**/Dockerfile*")):
        if "node_modules" in pfad.parts:
            continue
        befunde += pruefe_pip_ad_hoc(
            pfad.read_text(encoding="utf-8"), _rel(pfad, root), REGEL_IMAGE_PIP
        )
    return befunde


def versions_schluessel(version: str) -> Optional[Tuple[Tuple[int, ...], int, str]]:
    """Zerlegt eine SemVer-/PEP-440-Version linear (ohne Backtracking-Regex).

    Liefert `(zahlen_tupel, freigabe_rang, vorab_rest)`:
    normale Releases (`freigabe_rang = 1`) sortieren nach Vorabversionen (`0`)
    derselben Zahlenbasis (`1.0.0-rc.1 < 1.0.0`). Ungültige Texte liefern `None`.
    """
    if not isinstance(version, str):
        return None
    kern = version.strip()
    if not kern:
        return None
    if kern[0] in ("v", "V"):
        kern = kern[1:]
    kern = kern.split("+", 1)[0].strip()
    if not kern:
        return None
    haupt, *vorab_teile = kern.split("-", 1)
    vorab = vorab_teile[0] if vorab_teile else ""
    segmente = haupt.split(".")
    zahlen: List[int] = []
    for seg in segmente:
        if not seg:
            return None
        ziffern = ""
        rest = ""
        for zeichen in seg:
            if zeichen.isdigit() and not rest:
                ziffern += zeichen
            else:
                rest += zeichen
        if not ziffern:
            return None
        zahlen.append(int(ziffern))
        if rest and not vorab:
            # PEP-440-Suffixe wie `1.2.0rc1` oder `1.2a1` als Vorab-Anteil werten,
            # `post1` dagegen als Nach-Release oberhalb der Basis.
            klein = rest.lower()
            if klein.startswith("post"):
                nach = klein[4:].lstrip("._-")
                zahlen.append(int(nach) if nach.isdigit() else 1)
            else:
                vorab = klein
    while len(zahlen) < 3:
        zahlen.append(0)
    freigabe_rang = 0 if vorab else 1
    return (tuple(zahlen), freigabe_rang, vorab.lower())


def vergleiche_versionen(links: str, rechts: str) -> Optional[int]:
    """`-1` wenn `links < rechts`, `0` bei Gleichheit, `+1` wenn `links > rechts`."""
    sl = versions_schluessel(links)
    sr = versions_schluessel(rechts)
    if sl is None or sr is None:
        return None
    lz, lr, lv = sl
    rz, rr, rv = sr
    breite = max(len(lz), len(rz))
    lz_pad = lz + (0,) * (breite - len(lz))
    rz_pad = rz + (0,) * (breite - len(rz))
    k_links = (lz_pad, lr, lv)
    k_rechts = (rz_pad, rr, rv)
    if k_links < k_rechts:
        return -1
    if k_links > k_rechts:
        return 1
    return 0


def ist_version_unter(ist: str, mindest: str) -> bool:
    """True, wenn `ist` streng unterhalb der Mindestversion `mindest` liegt."""
    vgl = vergleiche_versionen(ist, mindest)
    return vgl == -1


def _trifft_versionsbereich(version: str, bereich: str) -> bool:
    """Prüft GitHub-Advisory-Bereiche der Form `>= 7.0.0, < 11.0.1`."""
    if not bereich or not bereich.strip():
        return True
    for teil in bereich.split(","):
        klausel = teil.strip()
        if not klausel:
            continue
        for op in (">=", "<=", "!=", "==", ">", "<", "="):
            if klausel.startswith(op):
                ziel = klausel[len(op):].strip()
                vgl = vergleiche_versionen(version, ziel)
                if vgl is None:
                    return False
                if op == ">=" and vgl < 0:
                    return False
                if op == "<=" and vgl > 0:
                    return False
                if op == ">" and vgl <= 0:
                    return False
                if op == "<" and vgl >= 0:
                    return False
                if op in ("=", "==") and vgl != 0:
                    return False
                if op == "!=" and vgl == 0:
                    return False
                break
        else:
            return False
    return True


def _override_untergrenze(spezifikation: object) -> Tuple[Optional[str], bool]:
    """Liest aus einem `overrides`-Eintrag `(mindestversion, exakt)`."""
    if not isinstance(spezifikation, str):
        return None, False
    wert = spezifikation.strip()
    if not wert or wert.startswith("$"):
        return None, False
    if wert.startswith(">="):
        ziel = wert[2:].strip()
        if "," in ziel or " " in ziel:
            ziel = ziel.split(",", 1)[0].split()[0]
        return (ziel, False) if versions_schluessel(ziel) is not None else (None, False)
    if wert.startswith("^") or wert.startswith("~"):
        ziel = wert[1:].strip()
        return (ziel, False) if versions_schluessel(ziel) is not None else (None, False)
    if versions_schluessel(wert) is not None:
        return wert, True
    return None, False


def pruefe_untergrenzen(root: Path) -> List[Befund]:
    """A9: Sicherheits-Untergrenzen aus Vertrag und `package.json#overrides`.

    Schließt die Offline-Lücke aus Alert #79 (`minimatch < 11.0.1`,
    `glob < 14.0.2`): Einmal geheilte Schwachstellen verankern ihre
    `first_patched_version` in `data/abhaengigkeits_schutz_vertrag.json`.
    Fällt ein künftiger Merge, Rebase oder transitiver Bump darunter zurück,
    schlägt `--check` sofort ohne Netz an.
    """
    befunde: List[Befund] = []
    vertrag_pfad = root / SCHUTZ_VERTRAG_PFAD
    mindest_map: Dict[Tuple[str, str], Tuple[str, str]] = {}

    if vertrag_pfad.is_file():
        doppelt: List[str] = []
        try:
            vertrag, doppelt = _json_ohne_doppelte_schluessel(
                vertrag_pfad.read_text(encoding="utf-8")
            )
        except json.JSONDecodeError as fehler:
            befunde.append(
                Befund(
                    REGEL_UNTERGRENZE,
                    SCHWERE_FEHLER,
                    SCHUTZ_VERTRAG_PFAD,
                    fehler.lineno,
                    f"Schutz-Vertrag ist kein gültiges JSON: {fehler.msg}",
                )
            )
            vertrag = None

        if doppelt:
            befunde.append(
                Befund(
                    REGEL_UNTERGRENZE,
                    SCHWERE_FEHLER,
                    SCHUTZ_VERTRAG_PFAD,
                    1,
                    f"Doppelte Schlüssel im Schutz-Vertrag: {', '.join(doppelt)}",
                )
            )

        if isinstance(vertrag, dict):
            eintraege = vertrag.get("mindestversionen")
            if not isinstance(eintraege, dict):
                befunde.append(
                    Befund(
                        REGEL_UNTERGRENZE,
                        SCHWERE_FEHLER,
                        SCHUTZ_VERTRAG_PFAD,
                        1,
                        "`mindestversionen` im Schutz-Vertrag muss ein Objekt sein.",
                    )
                )
            else:
                for roher_key, wert in sorted(eintraege.items()):
                    if ":" not in roher_key:
                        befunde.append(
                            Befund(
                                REGEL_UNTERGRENZE,
                                SCHWERE_FEHLER,
                                SCHUTZ_VERTRAG_PFAD,
                                1,
                                f"Ungültiger Schlüssel `{roher_key}` – erwartet `<oekosystem>:<paket>`.",
                            )
                        )
                        continue
                    oeko, paket = roher_key.split(":", 1)
                    ab = ""
                    hinweis = ""
                    if isinstance(wert, str):
                        ab = wert.strip()
                    elif isinstance(wert, dict):
                        ab = str(wert.get("ab") or "").strip()
                        ghsa = wert.get("ghsa")
                        if isinstance(ghsa, list) and ghsa:
                            hinweis = ", ".join(str(x) for x in ghsa)
                        elif isinstance(ghsa, str) and ghsa:
                            hinweis = ghsa
                    if versions_schluessel(ab) is None:
                        befunde.append(
                            Befund(
                                REGEL_UNTERGRENZE,
                                SCHWERE_FEHLER,
                                SCHUTZ_VERTRAG_PFAD,
                                1,
                                f"Ungültige Mindestversion `{ab}` für `{roher_key}`.",
                            )
                        )
                        continue
                    oeko_key = oeko.strip().lower()
                    paket_key = normalisiere_paketname(oeko_key, paket)
                    mindest_map[(oeko_key, paket_key)] = (ab, hinweis)

    if mindest_map:
        try:
            abhaengigkeiten = sammle_abhaengigkeiten(root)
        except Stoerung as fehler:
            # Ein unlesbares Lockfile ist ein Befund, kein Absturz: Der
            # Struktur-Lauf meldet die Ursache und bleibt bei den übrigen
            # Regeln prüfbar (Dauerheilung #1545/#1546, 14.12.2026).
            rel = _stoerung_datei(str(fehler))
            return [
                Befund(
                    REGEL_LOCK,
                    SCHWERE_FEHLER,
                    rel,
                    0,
                    _befundstext(fehler, rel),
                )
            ]
        for dep in abhaengigkeiten:
            if dep.herkunft == "range" or not dep.version:
                continue
            vorgabe = mindest_map.get(
                (dep.oekosystem.lower(), normalisiere_paketname(dep.oekosystem, dep.name))
            )
            if vorgabe is None:
                continue
            ab, ghsa_hinweis = vorgabe
            if ist_version_unter(dep.version, ab):
                zusatz = f" ({ghsa_hinweis})" if ghsa_hinweis else ""
                befunde.append(
                    Befund(
                        REGEL_UNTERGRENZE,
                        SCHWERE_FEHLER,
                        dep.quelle,
                        dep.zeile,
                        f"`{dep.name}@{dep.version}` unterschreitet Sicherheits-Untergrenze "
                        f"`>={ab}` aus `{SCHUTZ_VERTRAG_PFAD}`{zusatz}.",
                    )
                )

    for manifest, lock in _manifest_paare(root):
        if lock is None:
            continue
        try:
            m_daten = json_strict(manifest.read_text(encoding="utf-8"), _rel(manifest, root))
        except Stoerung:
            continue  # pruefe_manifest_paar meldet den JSON-Fehler bereits
        overrides = m_daten.get("overrides")
        if not isinstance(overrides, dict) or not overrides:
            continue
        try:
            aufgeloest = parse_lockfile(lock.read_text(encoding="utf-8"), _rel(lock, root))
        except Stoerung:
            continue
        for paket_name, spez in sorted(overrides.items()):
            untergrenze, exakt = _override_untergrenze(spez)
            if untergrenze is None:
                continue
            treffer_lock = [a for a in aufgeloest if a.name.lower() == paket_name.lower()]
            for eintrag in treffer_lock:
                if exakt and vergleiche_versionen(eintrag.version, untergrenze) != 0:
                    befunde.append(
                        Befund(
                            REGEL_UNTERGRENZE,
                            SCHWERE_FEHLER,
                            eintrag.quelle,
                            eintrag.zeile,
                            f"`{eintrag.name}@{eintrag.version}` weicht vom exakten Override "
                            f"`{untergrenze}` in `{_rel(manifest, root)}` ab.",
                        )
                    )
                elif not exakt and ist_version_unter(eintrag.version, untergrenze):
                    befunde.append(
                        Befund(
                            REGEL_UNTERGRENZE,
                            SCHWERE_FEHLER,
                            eintrag.quelle,
                            eintrag.zeile,
                            f"`{eintrag.name}@{eintrag.version}` unterschreitet Override "
                            f"`>={untergrenze}` aus `{_rel(manifest, root)}`.",
                        )
                    )
    return befunde


def pruefe_struktur(root: Path) -> List[Befund]:
    """Alle Offline-Regeln – deterministisch, ohne Netz."""
    befunde: List[Befund] = []
    for pfad in finde_dateien(root, "requirements*.txt"):
        befunde += pruefe_requirement_datei(pfad, root)
    befunde += pruefe_ssot(root)
    for manifest, lock in _manifest_paare(root):
        befunde += pruefe_manifest_paar(manifest, lock, root)
    befunde += pruefe_actions(root)
    befunde += pruefe_doppelte(root)
    befunde += pruefe_laufzeit_installationen(root)
    befunde += pruefe_untergrenzen(root)
    befunde += pruefe_risikoliste(root)
    for muster in ("tools/n8n/docker-compose.yml", "tools/n8n/Dockerfile*"):
        for pfad in sorted(root.glob(muster)):
            befunde += parse_container(pfad.read_text(encoding="utf-8"), _rel(pfad, root))
    # Stabil sortieren: Datei, Zeile, Regel.
    befunde.sort(key=lambda b: (b.datei, b.zeile, b.regel))
    return befunde


# --------------------------------------------------------------------------- #
#  Online-Audit
# --------------------------------------------------------------------------- #
class AdvisoryQuelle:
    """Schnittstelle – HTTP im Betrieb, Datei in Test und Selbsttest."""

    def suche(self, anforderung: Anforderung) -> List[Dict[str, str]]:  # pragma: no cover
        raise NotImplementedError


class HttpAdvisoryQuelle(AdvisoryQuelle):
    def __init__(self, token: Optional[str] = None, api: str = ADVISORY_API, versuche: int = 3) -> None:
        self.token = token
        self.api = api
        self.versuche = versuche

    def _kopf(self) -> Dict[str, str]:
        kopf = {
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": API_VERSION,
            "User-Agent": "franksfinanzcheck-abhaengigkeits-wache",
        }
        if self.token:
            kopf["Authorization"] = f"Bearer {self.token}"
        return kopf

    def suche(self, anforderung: Anforderung) -> List[Dict[str, str]]:
        parameter = urllib.parse.urlencode(
            {
                "ecosystem": anforderung.oekosystem,
                "affects": (
                    f"{normalisiere_paketname(anforderung.oekosystem, anforderung.name)}"
                    f"@{anforderung.version}"
                ),
                "per_page": "100",
            }
        )
        url = f"{self.api}?{parameter}"
        letzter_fehler = ""
        for versuch in range(self.versuche):
            anfrage = urllib.request.Request(url, headers=self._kopf())
            try:
                with urllib.request.urlopen(anfrage, timeout=45) as antwort:
                    roh = antwort.read()
                daten = json.loads(roh)
                if not isinstance(daten, list):
                    raise Stoerung(f"Advisory-API lieferte kein Array für {url}")
                return daten
            except urllib.error.HTTPError as fehler:
                letzter_fehler = f"HTTP {fehler.code} für {anforderung.name}@{anforderung.version}"
                if fehler.code in (403, 429):
                    # Rate-Limit: nicht als Befund werten, sondern als Störung.
                    raise Stoerung(f"{letzter_fehler} – Advisory-API begrenzt die Abfragen.") from fehler
                if fehler.code < 500:
                    raise Stoerung(letzter_fehler) from fehler
            except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as fehler:
                letzter_fehler = f"{type(fehler).__name__}: {fehler}"
            time.sleep(1 + 2 * versuch)
        raise Stoerung(f"Advisory-API nicht erreichbar ({letzter_fehler}).")


class DateiAdvisoryQuelle(AdvisoryQuelle):
    """Liest eine eingefrorene Antwort – für Tests und Selbsttest.

    Format: {"npm:lodash@4.17.15": [{"ghsa": …, "severity": …, …}]}
    Die Struktur ist bewusst flach und unabhängig vom API-Dialekt.
    """

    def __init__(self, daten: Dict[str, List[Dict[str, str]]]) -> None:
        self.daten = daten

    @classmethod
    def aus_datei(cls, pfad: Path) -> "DateiAdvisoryQuelle":
        return cls(json.loads(pfad.read_text(encoding="utf-8")))

    def suche(self, anforderung: Anforderung) -> List[Dict[str, str]]:
        oekosystem = anforderung.oekosystem.lower()
        namen = dict.fromkeys(
            (
                normalisiere_paketname(oekosystem, anforderung.name),
                anforderung.name.strip().lower(),
            )
        )
        for name in namen:
            schluessel = f"{oekosystem}:{name}@{anforderung.version}"
            if schluessel in self.daten:
                return list(self.daten[schluessel])
        return []


def _normalisiere(
    roh: Dict[str, object],
    anforderung: Optional[Anforderung] = None,
) -> Dict[str, str]:
    """Bringt API- und Datei-Dialekt auf eine Form.

    Bei mehrzweigigen GHSA-Einträgen (z. B. `minimatch` mit Fixes `3.1.3`,
    `9.0.6`, `10.2.3`, `11.0.1`) wird der zum abgefragten Paket und
    Versionszweig passende, streng aufsteigende Fix gewählt – niemals ein
    Downgrade auf einen älteren Major-Zweig.
    """
    if "ghsa" in roh:  # Datei-Dialekt
        return {
            "ghsa": str(roh.get("ghsa", "")),
            "severity": str(roh.get("severity", "unknown")),
            "summary": str(roh.get("summary", "")),
            "fixed": str(roh.get("fixed") or ""),
        }
    gefunden = roh.get("vulnerabilities") or []
    fix = ""
    if isinstance(gefunden, list):
        eintraege = [e for e in gefunden if isinstance(e, dict)]
        if anforderung is not None:
            passend_paket = []
            for eintrag in eintraege:
                paket = eintrag.get("package")
                if not isinstance(paket, dict):
                    continue
                p_name = str(paket.get("name") or "").strip()
                p_oeko = str(paket.get("ecosystem") or "").strip().lower()
                if p_oeko and p_oeko != anforderung.oekosystem.lower():
                    continue
                if p_name and normalisiere_paketname(
                    p_oeko or anforderung.oekosystem, p_name
                ) != normalisiere_paketname(anforderung.oekosystem, anforderung.name):
                    continue
                passend_paket.append(eintrag)
            if passend_paket:
                eintraege = passend_paket

        kandidaten_bereich: List[str] = []
        kandidaten_aufwaerts: List[str] = []
        kandidaten_alle: List[str] = []
        for eintrag in eintraege:
            kandidat = eintrag.get("first_patched_version")
            if isinstance(kandidat, dict):
                kandidat = kandidat.get("identifier")
            if not kandidat:
                continue
            kand_str = str(kandidat).strip()
            if not kand_str:
                continue
            kandidaten_alle.append(kand_str)
            if anforderung is not None and anforderung.version:
                bereich = str(eintrag.get("vulnerable_version_range") or "").strip()
                vgl = vergleiche_versionen(kand_str, anforderung.version)
                if vgl is not None and vgl > 0:
                    kandidaten_aufwaerts.append(kand_str)
                    if bereich and _trifft_versionsbereich(anforderung.version, bereich):
                        kandidaten_bereich.append(kand_str)

        auswahl = kandidaten_bereich or kandidaten_aufwaerts
        if auswahl:
            auswahl_sortiert = sorted(
                auswahl,
                key=lambda v: versions_schluessel(v) or ((999999, 0, 0), 1, v),
            )
            fix = auswahl_sortiert[0]
        elif anforderung is None and kandidaten_alle:
            fix = kandidaten_alle[0]
    return {
        "ghsa": str(roh.get("ghsa_id", "")),
        "severity": str(roh.get("severity", "unknown")),
        "summary": str(roh.get("summary", "")),
        "fixed": fix,
    }


def auditiere(
    abhaengigkeiten: Sequence[Anforderung],
    quelle: AdvisoryQuelle,
    max_abfragen: int = MAX_ABFRAGEN,
) -> Bilanz:
    """Fragt für jede ausgelieferte Version die Advisory-Datenbank."""
    bilanz = Bilanz()
    gesehen: Dict[Tuple[str, str, str], List[str]] = {}
    reihenfolge: List[Anforderung] = []
    for anforderung in abhaengigkeiten:
        if not anforderung.version:
            continue
        if anforderung.herkunft == "range":
            # Bereiche sind bereits ein A1-Befund; sie werden nicht auditiert,
            # weil ihre aufgelöste Version nicht feststeht.
            continue
        schluessel = anforderung.schluessel
        if schluessel not in gesehen:
            gesehen[schluessel] = []
            reihenfolge.append(anforderung)
        if anforderung.quelle not in gesehen[schluessel]:
            gesehen[schluessel].append(anforderung.quelle)

    if len(reihenfolge) > max_abfragen:
        raise Stoerung(
            f"{len(reihenfolge)} Abfragen überschreiten das Budget von {max_abfragen} – "
            "bitte MAX_ABFRAGEN anheben oder den Bestand aufteilen."
        )

    for anforderung in reihenfolge:
        treffer = quelle.suche(anforderung)
        bilanz.geprueft += 1
        for roh in treffer:
            normal = _normalisiere(roh, anforderung)
            bilanz.treffer.append(
                Treffer(
                    oekosystem=anforderung.oekosystem,
                    name=anforderung.name,
                    version=anforderung.version,
                    ghsa=normal["ghsa"],
                    schwere=normal["severity"],
                    zusammenfassung=normal["summary"],
                    fix=normal["fixed"] or None,
                    quellen=tuple(gesehen[anforderung.schluessel]),
                    herkunft=anforderung.herkunft,
                )
            )
    bilanz.treffer.sort(
        key=lambda t: (SCHWERE_RANG.get(t.schwere.lower(), 9), t.name, t.version, t.ghsa)
    )
    return bilanz


# --------------------------------------------------------------------------- #
#  Ausgabe
# --------------------------------------------------------------------------- #
def bericht_markdown(befunde: Sequence[Befund], bilanz: Optional[Bilanz]) -> str:
    zeilen = ["# Abhängigkeits-Wache", ""]
    zeilen.append(f"Stand: {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}")
    zeilen.append("")
    if bilanz is not None:
        zeilen.append(f"## Audit (Advisory-Datenbank)")
        zeilen.append("")
        if bilanz.stoerung:
            zeilen.append(f"**STÖRUNG:** {bilanz.stoerung}")
        else:
            zeilen.append(f"Geprüfte Versionen: **{bilanz.geprueft}** · Treffer: **{len(bilanz.treffer)}**")
        zeilen.append("")
        for treffer in bilanz.treffer:
            fix = treffer.fix or "kein Fix veröffentlicht"
            zeilen.append(
                f"- **{treffer.schwere.upper()}** · `{treffer.name}@{treffer.version}` "
                f"({treffer.oekosystem}) · {treffer.ghsa} · Fix: {fix}"
            )
            zeilen.append(f"  - {treffer.zusammenfassung}")
            zeilen.append(f"  - Herkunft: {', '.join(treffer.quellen)}")
        if bilanz.treffer:
            zeilen.append("")
        if bilanz.akzeptierte_risiken:
            zeilen.append("### Bewusste Befunde (A10 – akzeptiert mit Frist)")
            zeilen.append("")
            for risiko in bilanz.akzeptierte_risiken:
                zeilen.append(
                    f"- **{risiko.schwere.upper()}** · `{risiko.paket}@{risiko.version}` "
                    f"({risiko.oekosystem}) · {', '.join(risiko.ghsa)} · "
                    f"bis {risiko.frist} · `{risiko.id}`"
                )
                zeilen.append(f"  - Anlass: {risiko.anlass}")
                zeilen.append(f"  - Massnahme: {risiko.massnahme}")
            zeilen.append("")
    zeilen.append("## Struktur (offline)")
    zeilen.append("")
    if not befunde:
        zeilen.append("Keine Befunde.")
    else:
        for befund in befunde:
            ort = f"{befund.datei}:{befund.zeile}" if befund.zeile else befund.datei
            zeilen.append(f"- **{befund.regel}** ({befund.schwere}) · `{ort}` · {befund.text}")
    zeilen.append("")
    return "\n".join(zeilen)


def _befund_annotieren(befund: Befund) -> bool:
    """Die Befundzeile für GitHub – gebaut vom gemeinsamen Kommando-Melder.

    WARUM NICHT SELBST GEBAUT (WF-E813/#815, 27.10.2026): Diese Funktion
    setzte Dateiname und Text unmaskiert in ein Workflow-Kommando. Ein
    Zeilenumbruch im Befund (Dateiname aus dem Baum, Requirement-Zeile aus
    einer Datei) hätte daraus ein ZWEITES Kommando gemacht; ein `,` im
    Dateinamen hätte eine Eigenschaft wie `line=` eingeschmuggelt. Der
    Melder kodiert nach GitHub-Vorschrift und sendet unter einem Test-Runner
    gar nichts – die drei falschen Annotationen in Lauf 40499567144 kamen
    genau aus dieser Funktion, aufgerufen aus einem Unit-Test.
    """
    ebene = "error" if befund.schwere == SCHWERE_FEHLER else "warning"
    return _kommando_annotation(
        ebene,
        befund.text,
        datei=befund.datei,
        zeile=max(1, befund.zeile),
        titel=f"Abhängigkeits-Wache {befund.regel}",
    )


# --------------------------------------------------------------------------- #
#  Selbsttest
# --------------------------------------------------------------------------- #
def _schreibe(root: Path, pfad: str, inhalt: str) -> None:
    ziel = root / pfad
    ziel.parent.mkdir(parents=True, exist_ok=True)
    ziel.write_text(inhalt, encoding="utf-8")


def _regeln(befunde: Iterable[Befund]) -> List[str]:
    return sorted({b.regel for b in befunde})


def run_selftest() -> List[str]:
    """Sabotage- und Gegenproben. Gibt die Fehlerliste zurück (leer = grün)."""
    fehler: List[str] = []

    def pruefe(name: str, bedingung: bool, detail: str = "") -> None:
        if not bedingung:
            fehler.append(f"{name}: {detail}" if detail else name)

    # --- 1 · Parser: Fortsetzungen, Hashes, Extras, Marker -----------------
    text = (
        "# Kommentar\n"
        "Pillow==13.0.0 \\\n"
        "    --hash=sha256:aaaa \\\n"
        "    --hash=sha256:bbbb\n"
        "cryptography>=50,<51  # Bereich\n"
        "requests[security]==2.34.2 ; python_version >= \"3.10\"\n"
        "-r other.txt\n"
        "https://example.org/pkg-1.0.tar.gz\n"
        "rye\n"
    )
    anf = parse_requirements(text)
    nach_name = {a.name: a for a in anf}
    pruefe("Parser/Pillow", nach_name["Pillow"].version == "13.0.0" and nach_name["Pillow"].herkunft == "pin")
    pruefe("Parser/cryptography", nach_name["cryptography"].herkunft == "range")
    pruefe("Parser/requests", nach_name["requests"].version == "2.34.2" and nach_name["requests"].herkunft == "pin")
    pruefe("Parser/rye", nach_name["rye"].herkunft == "range" and nach_name["rye"].version == "")
    pruefe("Parser/URL", {a.name for a in anf} == {"Pillow", "cryptography", "requests", "rye"})

    # --- 2 · Lockfile ------------------------------------------------
    lock = json.dumps(
        {
            "lockfileVersion": 3,
            "packages": {
                "": {"name": "x", "version": "1.0.0"},
                "node_modules/a": {"version": "2.0.0"},
                "node_modules/@s/b": {"name": "@s/b", "version": "3.1.4"},
                "node_modules/link": {"link": True, "resolved": "tools/x"},
            },
        }
    )
    gelockt = parse_lockfile(lock)
    namen = {a.name: a.version for a in gelockt}
    pruefe("Lock/a", namen.get("a") == "2.0.0")
    pruefe("Lock/scoped", namen.get("@s/b") == "3.1.4")
    pruefe("Lock/link übersprungen", "link" not in namen)

    # --- 3 · Workflow-Pins -------------------------------------------
    wf = (
        "      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1\n"
        "      - uses: owner/action@v3\n"
        "      - uses: owner/other@4a4a4a4a4a4a4a4a4a4a4a4a4a4a4a4a4a4a4a4a\n"
        "      - uses: ./.github/actions/hugo-build\n"
    )
    aktionen = parse_workflow(wf)
    pruefe("Workflow/Version", any(a.name == "actions/checkout" and a.version == "7.0.1" for a in aktionen))
    pruefe("Workflow/lokal ignoriert", all(not a.name.startswith(".") for a in aktionen))

    # --- 4 · Container -----------------------------------------------
    container = parse_container("image: n8nio/n8n:2.43.5\nFROM python:3.14-slim\nimage: foo/bar:latest\n")
    pruefe("Container/latest", any(b.regel == REGEL_DOCKER for b in container))
    pruefe("Container/fest", len([b for b in container if "n8nio" in b.text]) == 0)

    # --- 5 · Struktur-Regeln in einem vergifteten Baum ----------------
    with tempfile.TemporaryDirectory() as tmp:
        baum = Path(tmp)
        _schreibe(baum, "requirements-werkbank.txt", "crawl4ai>=0.9.4\ncomposio\n")
        _schreibe(baum, "requirements-ci.in", "pillow==13.0.0\n")
        _schreibe(baum, "requirements-ci.txt", "pillow==12.3.0 \\\n    --hash=sha256:aa\n")
        _schreibe(baum, "package.json", json.dumps({"devDependencies": {"wrangler": "^4.0.0"}}))
        _schreibe(
            baum,
            ".github/workflows/w.yml",
            "      - uses: owner/action@v3\n"
            "      - run: python3 -m pip install -q pyyaml\n",
        )
        _schreibe(baum, "tools/x/Dockerfile", "RUN pip install fastapi\n")
        befunde = pruefe_struktur(baum)
        regeln = _regeln(befunde)
        for regel in (REGEL_PIN, REGEL_SSOT, REGEL_LOCK, REGEL_AKTION, REGEL_LAUFZEIT, REGEL_IMAGE_PIP):
            pruefe(f"Struktur/{regel}", regel in regeln, f"gefeuert: {regeln}")

        # Gegenprobe: sauberer Baum muss grün bleiben.
        with tempfile.TemporaryDirectory() as tmp2:
            sauber = Path(tmp2)
            _schreibe(sauber, "requirements-werkbank.txt", "crawl4ai==0.9.5\ncomposio==0.30.0\n")
            _schreibe(sauber, "requirements-ci.in", "pillow==13.0.0\n")
            _schreibe(sauber, "requirements-ci.txt", "pillow==13.0.0 \\\n    --hash=sha256:aa\n")
            _schreibe(sauber, "package.json", json.dumps({"devDependencies": {"x": "1.0.0"}}))
            _schreibe(sauber, "package-lock.json", lock)
            _schreibe(
                sauber,
                ".github/workflows/w.yml",
                "      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1\n"
                "      - run: python3 -m pip install -q --require-hashes -r requirements-ci.txt\n",
            )
            _schreibe(sauber, "tools/x/Dockerfile", "RUN pip install fastapi==0.143.1\n")
            _schreibe(sauber, "tools/n8n/docker-compose.yml", "    image: n8nio/n8n:2.43.5\n")
            sauber_befunde = pruefe_struktur(sauber)
            pruefe("Gegenprobe/sauber", not sauber_befunde, f"unerwartet: {[b.als_dict() for b in sauber_befunde]}")

    # --- 5b · Ad-hoc-Installationen (A7/A8, WF-E813 / #972) ----------
    # Sabotage: ungepinnte Ad-hoc-Installs in Workflow und Image-Build.
    a7 = pruefe_pip_ad_hoc(
        "run: |\n"
        "  python3 -m pip install -q pyyaml pypdf==6.21.4 \\\n"
        "    edge-tts\n"
        "  pip install --break-system-packages --index-url https://x.invalid/simple trafilatura\n"
        "  python3 -m pip install --upgrade pip\n"
        "  python3 -m pip install -r requirements-ci.txt\n"
        "# Prosa: nach pip install wieder entfernt\n"
        "  python3 -m pip install --require-hashes -r requirements-tts.txt\n"
        # PROSA-Gegenprobe (WF-E813 / #972): Ein Rat, der den Befehl nur
        # zitiert, darf A7 nicht auslösen – sonst wäre die eigene Meldung
        # des Kanals ein Struktur-Fehler (genau das passierte beim Einbau).
        "                '4. Jedes `pip install X` ohne `-r` ist ungepinnt.',\n"
        "  # Dockerfile-Kommentar: Build-Werkzeuge werden nach pip install entfernt\n",
        "wf.yml",
        REGEL_LAUFZEIT,
    )
    offen = [b.text.split("`")[1] for b in a7]
    pruefe("A7/ungepinnt erkannt", len(a7) == 3, f"gefeuert: {offen}")
    pruefe("A7/Pin ist zufrieden", not any("pypdf" in o for o in offen), f"falsch: {offen}")
    pruefe("A7/-r ist zufrieden", not any("requirements" in o for o in offen), f"falsch: {offen}")
    pruefe("A7/Werkzeug pip ist zufrieden", not any("`pip " in o or o.endswith(" pip`") for o in offen),
           f"falsch: {offen}")
    # Kette mit Shell-Trenner (Whisper-Image): `apt-get … && pip install …`
    # war am 01.11.2026 unsichtbar, weil der Parser VOR dem Befehl trennte.
    kette = pruefe_pip_ad_hoc(
        "RUN apt-get update && pip install -y fastapi==0.143.1 uvicorn\n", "D", REGEL_IMAGE_PIP
    )
    pruefe("A8/Kette erkannt", [b.text for b in kette] and "uvicorn" in kette[0].text,
           f"gefeuert: {[b.text for b in kette]}")
    a8 = pruefe_pip_ad_hoc(
        "RUN pip install --no-cache-dir fastapi==0.143.1 uvicorn\n"
        "# 3) Build-Werkzeuge werden nach pip install wieder entfernt\n"
        "RUN pip install \\\n    'pyyaml>=6' \\\n    pillow\n",
        "Dockerfile.x",
        REGEL_IMAGE_PIP,
    )
    pruefe("A8/Image-Build erkannt",
           {b.regel for b in a8} == {REGEL_IMAGE_PIP} and len(a8) == 3
           and "uvicorn" in a8[0].text and "pyyaml>=6" in a8[1].text and "pillow" in a8[2].text,
           f"gefeuert: {[b.text for b in a8]}")
    pruefe("Gegenprobe/A8-sauber", pruefe_pip_ad_hoc("RUN pip install fastapi==0.143.1\n", "D", REGEL_IMAGE_PIP) == [])

    # --- 6 · Audit: Treffer, Gegenprobe, Störung ----------------------
    dep = Anforderung("npm", "lodash", "4.17.15", "package-lock.json", 0, "lock")
    quelle = DateiAdvisoryQuelle(
        {
            "npm:lodash@4.17.15": [
                {"ghsa": "GHSA-test", "severity": "high", "summary": "Testfund", "fixed": "4.17.21"}
            ]
        }
    )
    bilanz = auditiere([dep], quelle)
    pruefe("Audit/Treffer", len(bilanz.treffer) == 1 and bilanz.treffer[0].fix == "4.17.21")

    leer = auditiere([dep], DateiAdvisoryQuelle({}))
    pruefe("Gegenprobe/leere Quelle", not leer.treffer and leer.geprueft == 1)

    sauber_dep = Anforderung("npm", "lodash", "4.17.21", "package-lock.json", 0, "lock")
    sauber_bilanz = auditiere([sauber_dep], quelle)
    pruefe("Gegenprobe/gepatcht", not sauber_bilanz.treffer)

    # Bereiche werden nicht auditiert (sie sind schon ein A1-Befund).
    bereich = auditiere([Anforderung("pip", "crawl4ai", "0.9.4", "x.txt", 1, "range")], quelle)
    pruefe("Audit/Bereich übersprungen", bereich.geprueft == 0)

    # Dedupliziert: gleiche Version aus zwei Dateien -> eine Abfrage.
    doppelt = auditiere([dep, Anforderung("npm", "lodash", "4.17.15", "tools/x/package-lock.json", 0, "lock")], quelle)
    pruefe("Audit/Dedupe", doppelt.geprueft == 1 and len(doppelt.treffer) == 1)

    # Budget: mehr Abfragen als erlaubt -> Störung, nicht Befund.
    try:
        auditiere([dep, sauber_dep], DateiAdvisoryQuelle({}), max_abfragen=1)
        pruefe("Audit/Budget", False, "keine Störung ausgelöst")
    except Stoerung:
        pass

    # --- 7 · A9-Untergrenzen & mehrzweigige Advisory-Normalisierung (#79) ---
    with tempfile.TemporaryDirectory() as tmp_a9:
        baum_a9 = Path(tmp_a9)
        _schreibe(
            baum_a9,
            SCHUTZ_VERTRAG_PFAD,
            json.dumps(
                {
                    "schema": 1,
                    "mindestversionen": {
                        "npm:minimatch": {"ab": "11.0.1", "ghsa": ["GHSA-g3hv-75wg-m249"]},
                        "npm:glob": {"ab": "14.0.2", "ghsa": ["GHSA-3g3m-2fjr-6pw4"]},
                    },
                }
            ),
        )
        _schreibe(
            baum_a9,
            "package.json",
            json.dumps({"devDependencies": {"minimatch": "10.2.6"}, "overrides": {"glob": ">=14.0.4"}}),
        )
        _schreibe(
            baum_a9,
            "package-lock.json",
            json.dumps(
                {
                    "lockfileVersion": 3,
                    "packages": {
                        "": {},
                        "node_modules/minimatch": {"version": "10.2.6"},
                        "node_modules/glob": {"version": "14.0.2"},
                    },
                }
            ),
        )
        funde_a9 = pruefe_untergrenzen(baum_a9)
        pruefe(
            "A9/Vertrag+Override feuern",
            len(funde_a9) == 2 and all(b.regel == REGEL_UNTERGRENZE for b in funde_a9),
            f"gefeuert: {[b.als_dict() for b in funde_a9]}",
        )
        _schreibe(
            baum_a9,
            "package-lock.json",
            json.dumps(
                {
                    "lockfileVersion": 3,
                    "packages": {
                        "": {},
                        "node_modules/minimatch": {"version": "11.0.6"},
                        "node_modules/glob": {"version": "14.0.4"},
                    },
                }
            ),
        )
        pruefe("Gegenprobe/A9-sauber", pruefe_untergrenzen(baum_a9) == [])

    mehrzweig_roh = {
        "ghsa_id": "GHSA-7r86-cg39-jmmj",
        "severity": "high",
        "summary": "Mehrzweig-Test",
        "vulnerabilities": [
            {
                "package": {"ecosystem": "npm", "name": "minimatch"},
                "vulnerable_version_range": "< 3.1.3",
                "first_patched_version": {"identifier": "3.1.3"},
            },
            {
                "package": {"ecosystem": "npm", "name": "minimatch"},
                "vulnerable_version_range": ">= 10.0.0, < 10.2.3",
                "first_patched_version": {"identifier": "10.2.3"},
            },
        ],
    }
    norm_10 = _normalisiere(
        mehrzweig_roh,
        Anforderung("npm", "minimatch", "10.2.1", "package-lock.json", 0, "lock"),
    )
    pruefe("Normalisierung/kein Downgrade", norm_10["fixed"] == "10.2.3", f"bekam: {norm_10}")

    # --- 8 · A10: bewusster Befund mit Frist -----------------------------
    # Der Selbsttest kennt sein eigenes Testdatum – er darf die echte Wanduhr
    # nicht lesen (Uhr-Probe aus selftest_runner). Alles Feststehende wird mit
    # einem festen Stichtag geprüft; der Kalender entscheidet nichts.
    a10_stichtag = datetime.date(2026, 12, 25)
    with tempfile.TemporaryDirectory() as tmp_a10:
        baum_a10 = Path(tmp_a10)
        eintrag = {
            "id": "pillow-13.0.0-imagemath",
            "oekosystem": "pip",
            "paket": "pillow",
            "version": "13.0.0",
            "ghsa": ["GHSA-rr9w-vmjp-9cg9", "GHSA-fmhg-jj2c-g77v"],
            "schwere": "medium",
            "freigabe": "betreiber",
            "seit": "2026-12-22",
            "frist": "2027-03-31",
            "anlass": "Zwei MEDIUM-Advisories ohne veroeffentlichten Fix.",
            "massnahme": "Repo ruft ImageMath nirgends auf; Review-Frist.",
        }
        # Der Bestand liefert pillow@13.0.0 tatsaechlich aus – sonst waere
        # die Akzeptanz ein Zombi und die Deckungsprobe machtlos.
        _schreibe(baum_a10, "requirements-ci.txt", "pillow==13.0.0\n")
        _schreibe(
            baum_a10,
            SCHUTZ_VERTRAG_PFAD,
            json.dumps({"schema": 1, "mindestversionen": {}, RISIKO_SCHLUESSEL: [eintrag]}),
        )
        risiken, form_fehler = lese_risiken(baum_a10)
        pruefe("A10/Vertrag lesbar", len(risiken) == 1 and not form_fehler,
               f"{[b.als_dict() for b in form_fehler]}")
        pruefe("A10/Offline grün", pruefe_risikoliste(baum_a10, a10_stichtag) == [],
               f"{[b.als_dict() for b in pruefe_risikoliste(baum_a10, a10_stichtag)]}")

        treffer = [
            Treffer("pip", "pillow", "13.0.0", "GHSA-rr9w-vmjp-9cg9", "medium", "x", None,
                    ("requirements-ci.txt",), "pin"),
            Treffer("pip", "pillow", "13.0.0", "GHSA-fmhg-jj2c-g77v", "medium", "x", None,
                    ("requirements-ci.txt",), "pin"),
        ]
        rest, bewusst, eskalation = wende_risiken_an(treffer, risiken, a10_stichtag)
        pruefe("A10/Deckung", not rest and len(bewusst) == 1 and not eskalation,
               f"rest={len(rest)} bewusst={len(bewusst)} eskalation={len(eskalation)}")

        # Frist abgelaufen -> rot, der Treffer bleibt zusaetzlich blockierend.
        abgelaufen = replace(risiken[0], frist="2020-01-01")
        rest, bewusst, eskalation = wende_risiken_an(treffer, [abgelaufen], a10_stichtag)
        pruefe("A10/Frist eskaliert",
               len(rest) == 2 and not bewusst
               and len(eskalation) == 2
               and all(b.regel == REGEL_RISIKO for b in eskalation),
               f"rest={len(rest)} bewusst={len(bewusst)} eskalation={len(eskalation)}")
        _schreibe(
            baum_a10,
            SCHUTZ_VERTRAG_PFAD,
            json.dumps({"schema": 1, "mindestversionen": {}, RISIKO_SCHLUESSEL: [
                dict(eintrag, frist="2020-01-01")
            ]}),
        )
        pruefe("A10/Frist offline feuert",
               [b.regel for b in pruefe_risikoliste(baum_a10, a10_stichtag)] == [REGEL_RISIKO],
               f"{[b.als_dict() for b in pruefe_risikoliste(baum_a10, a10_stichtag)]}")

        # Heiler erscheint -> Akzeptanz hinfallig, Treffer bleibt blockierend.
        geheilt = replace(treffer[0], fix="13.1.0")
        rest, bewusst, eskalation = wende_risiken_an([geheilt], risiken, a10_stichtag)
        pruefe("A10/Heiler eskaliert",
               rest == [geheilt] and not bewusst and len(eskalation) == 1,
               f"rest={len(rest)} bewusst={len(bewusst)} eskalation={len(eskalation)}")

        # Falsche Version / fremde GHSA decken nicht: kein Deckungsbetrug.
        falsche_version = replace(risiken[0], version="12.3.0")
        rest, bewusst, eskalation = wende_risiken_an(treffer, [falsche_version], a10_stichtag)
        pruefe("A10/Falsche Version deckt nicht",
               len(rest) == 2 and not bewusst and not eskalation)

        # Formfehler: kein Deckungsschutz, aber sichtbarer Befund.
        for name, defekt in (
            ("unbekanntes Feld", dict(eintrag, bemerkung="x")),
            ("falscher Status", dict(eintrag, status="offen")),
            ("Frist vor Freigabe", dict(eintrag, frist="2026-12-01")),
            ("ungueltige GHSA", dict(eintrag, ghsa=["GHSA-kurz"])),
            ("fehlendes Feld", {k: v for k, v in eintrag.items() if k != "massnahme"}),
        ):
            _schreibe(
                baum_a10,
                SCHUTZ_VERTRAG_PFAD,
                json.dumps({"schema": 1, "mindestversionen": {}, RISIKO_SCHLUESSEL: [defekt]}),
            )
            _, form_fehler = lese_risiken(baum_a10)
            pruefe(f"A10/Form/{name}", len(form_fehler) == 1 and form_fehler[0].regel == REGEL_RISIKO,
                   f"{[b.als_dict() for b in form_fehler]}")
            rest, bewusst, _ = wende_risiken_an(treffer, lese_risiken(baum_a10)[0], a10_stichtag)
            pruefe(f"A10/Form/{name} deckt nicht", len(rest) == 2 and not bewusst)

        # Zombi: deckt nichts im Bestand -> Warnung, kein Fehler.
        _schreibe(baum_a10, "requirements-ci.txt", "pillow==13.1.0\n")
        _schreibe(
            baum_a10,
            SCHUTZ_VERTRAG_PFAD,
            json.dumps({"schema": 1, "mindestversionen": {}, RISIKO_SCHLUESSEL: [eintrag]}),
        )
        zombi = pruefe_risikoliste(baum_a10, a10_stichtag)
        pruefe("A10/Zombi warnt",
               len(zombi) == 1 and zombi[0].schwere == SCHWERE_WARNUNG,
               f"{[b.als_dict() for b in zombi]}")

    return fehler


# --------------------------------------------------------------------------- #
#  Hauptprogramm
# --------------------------------------------------------------------------- #
def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Abhängigkeits-Wache: Pins offline prüfen, Schwachstellen online auditieren.",
    )
    parser.add_argument("--check", action="store_true", help="Offline-Prüfung der Manifeste")
    parser.add_argument("--audit", action="store_true", help="Online-Audit gegen die Advisory-Datenbank")
    parser.add_argument("--selftest", action="store_true", help="Sabotage- und Gegenproben")
    parser.add_argument("--json", action="store_true", help="Maschinenlesbare Ausgabe")
    parser.add_argument("--report", metavar="PFAD", help="Markdown-Bericht schreiben")
    parser.add_argument("--root", metavar="PFAD", default=str(ROOT), help="Wurzelverzeichnis (Tests)")
    parser.add_argument(
        "--advisory-datei",
        metavar="PFAD",
        help="Eingefrorene Advisory-Antwort statt HTTP (Tests, Luftnotbetrieb)",
    )
    parser.add_argument("--max-abfragen", type=int, default=MAX_ABFRAGEN)
    args = parser.parse_args(argv)

    if args.selftest:
        fehler = run_selftest()
        if fehler:
            print("❌ Selbsttest der Abhängigkeits-Wache fehlgeschlagen:", file=sys.stderr)
            for eintrag in fehler:
                print(f"   · {eintrag}", file=sys.stderr)
            return 2
        print("✅ Selbsttest bestanden (5 Parser, 10 Strukturregeln inkl. Ad-hoc-Install, "
              "A9-Untergrenzen und A10-Risikoliste, 5 Gegenproben, Mehrzweig-Fix-Schutz, "
              "Budget-Schutz).")
        return 0

    if not args.check and not args.audit:
        parser.print_help()
        return 2

    root = Path(args.root).resolve()
    befunde: List[Befund] = []
    bilanz: Optional[Bilanz] = None

    if args.check:
        try:
            befunde = pruefe_struktur(root)
        except Stoerung as fehler:
            rel = _stoerung_datei(str(fehler))
            befunde = [
                Befund(REGEL_LOCK, SCHWERE_FEHLER, rel, 0, _befundstext(fehler, rel))
            ]

    if args.audit:
        token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
        try:
            if args.advisory_datei:
                quelle: AdvisoryQuelle = DateiAdvisoryQuelle.aus_datei(Path(args.advisory_datei))
            else:
                if not token:
                    raise Stoerung(
                        "Kein GITHUB_TOKEN/GH_TOKEN gesetzt – ohne Token ist das API-Budget "
                        "zu klein für einen vollständigen Audit (ungeprüft ist nicht sauber)."
                    )
                quelle = HttpAdvisoryQuelle(token)
            bilanz = auditiere(sammle_abhaengigkeiten(root), quelle, args.max_abfragen)
        except Stoerung as fehler:
            bilanz = Bilanz(stoerung=str(fehler))
        except (json.JSONDecodeError, OSError) as fehler:
            bilanz = Bilanz(stoerung=f"Audit nicht durchführbar: {fehler}")

    # A10: Erst decken, dann urteilen. Ein Vertrag mit Formfehlern gewährt
    # keine Deckung (fail-closed) – die Befunde melden sich von selbst.
    if bilanz is not None and not bilanz.stoerung:
        risiken, risiko_form = lese_risiken(root)
        if risiko_form:
            befunde += risiko_form
        else:
            bilanz.treffer, bilanz.akzeptierte_risiken, risiko_befunde = wende_risiken_an(
                bilanz.treffer, risiken
            )
            befunde += risiko_befunde

    if args.report:
        Path(args.report).write_text(bericht_markdown(befunde, bilanz), encoding="utf-8")

    fehler_befunde = [b for b in befunde if b.schwere == SCHWERE_FEHLER]
    warnungen = [b for b in befunde if b.schwere == SCHWERE_WARNUNG]

    if args.json:
        print(
            json.dumps(
                {
                    "stand": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                    "struktur": {
                        "befunde": [b.als_dict() for b in befunde],
                        "fehler": len(fehler_befunde),
                        "warnungen": len(warnungen),
                    },
                    "audit": bilanz.als_dict() if bilanz else None,
                    "treffer": [t.als_dict() for t in (bilanz.treffer if bilanz else [])],
                },
                ensure_ascii=False,
                indent=2,
            )
        )
    else:
        if args.check:
            print(f"Struktur: {len(fehler_befunde)} Fehler, {len(warnungen)} Warnung(en).")
            for befund in befunde:
                _befund_annotieren(befund)
        if bilanz is not None:
            if bilanz.stoerung:
                _kommando_annotation("error", bilanz.stoerung,
                                     titel="Abhängigkeits-Audit gestört")
            else:
                print(f"Audit: {bilanz.geprueft} Versionen geprüft, {len(bilanz.treffer)} Treffer, "
                      f"{len(bilanz.akzeptierte_risiken)} bewusste Befunde.")
                for treffer in bilanz.treffer:
                    fix = treffer.fix or "kein Fix veröffentlicht"
                    _kommando_annotation(
                        "error",
                        f"{treffer.name}@{treffer.version} ({treffer.oekosystem}, "
                        f"{treffer.schwere}) – Fix: {fix} – {treffer.zusammenfassung}",
                        titel=f"Schwachstelle {treffer.ghsa}",
                    )
                # Bewusster Befund: sichtbar, aber nicht blockierend. Die Frist
                # steht in derselben Zeile – aus einem Alarm wird keine Routine.
                for risiko in bilanz.akzeptierte_risiken:
                    _kommando_annotation(
                        "warning",
                        f"{risiko.oekosystem}:{risiko.paket}@{risiko.version} "
                        f"({', '.join(risiko.ghsa)}, {risiko.schwere}) – bewusster Befund "
                        f"bis {risiko.frist}: {risiko.massnahme}",
                        titel=f"Bewusster Befund {risiko.id}",
                    )

    if bilanz is not None and bilanz.stoerung:
        return 2
    if fehler_befunde or (bilanz is not None and bilanz.treffer):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
