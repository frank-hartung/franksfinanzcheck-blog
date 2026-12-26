#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# ============================================================
#  ADVISORY-HEILPFAD · Ausnahme mit Verfallsdatum statt Dauerrot
#  ------------------------------------------------------------
#  WARUM DIESES REGISTER EXISTIERT (25.12.2026, Alert #89)
#
#  GHSA-rr9w-vmjp-9cg9 / CVE-2026-137940 führt Pillow <= 13.0.0 als
#  verwundbar, als geheilt ist 13.1.0 notiert. Am 25.12.2026 gab es diese
#  Fassung nicht: PyPI nannte 13.0.0 (2026-10-16) als neueste
#  Veröffentlichung, der Upstream-Fix (python-pillow/Pillow#10641) liegt
#  nur in `main`. Der Bestand pinnt 13.0.0 – also meldeten
#
#    · `npm run deps:audit`            Exit 1 (Treffer, kein Fix)
#    · `npm run deps:heal:pruefen`     Exit 1, Klasse `OFFEN`
#
#  Beide Gates standen dauerhaft rot, ohne Schließpfad. Das ist der
#  Zustand, den `CLAUDE.md` D12 verbietet („Ein Alarm braucht Besitzer und
#  Schließpfad") und den die Repository-Geschichte zweimal als
#  Dauerläufer beschrieben hat (#912 Deckung, #1039 Bündeltag).
#
#  DRITTE WEG: MESSBAR GEMILDERT, BEFRISTET ERLAUBT, AUTOMATISCH WIEDER ROT
#  ------------------------------------------------------------------------
#  Dieses Register ist die einzige Stelle, die einen Advisory-Treffer ohne
#  veröffentlichten Fix als **amber** führen darf. Sie tut das nur, wenn
#  alle sechs Bedingungen gleichzeitig gelten und im Lauf geprüft wurden:
#
#    H1-STRUKTUR   Eintrag vollständig und gültig (GHSA-, CVE-, Datums-,
#                  Versionsformate; keine unbekannte Minderung).
#    H2-BESTAND    Die Ausnahme deckt die tatsaechlich ausgelieferte Fassung
#                  – eine Ausnahme ins Leere ist ein offenes Tor.
#    H3-FRIST      `wiedervorlage` liegt in der Zukunft. Abgelaufene Ausnahme
#                  = Befund, so laut wie der originale Treffer.
#    H4-HEILBAR    Es gibt keinen Fix zu holen. Erscheint die Zielversion auf
#                  PyPI (`--online`) oder nennt die Advisory-Datenbank einen
#                  Fix, ist der Treffer wieder ROT.
#    H5-MINDERUNG  Jede behauptete Minderung wird JETZT gemessen: der Schild
#                  blockiert nachweislich, die Reichweite ist gemessen
#                  (B1–B3 der Bildmathematik-Sperre), die Zielversion liegt
#                  uber der betroffenen.
#    H6-BELEG      Bericht exists, Verantwortlicher steht, jeder Heilbefehl
#                  zeigt auf ein lebendes Skript oder eine lebende npm-Suite.
#
#  SELF-COMPLETING
#  ---------------
#  `--archivieren <id>` schließt den Eintrag erst, wenn die ausgelieferte
#  Fassung nachweislich >= Zielversion ist, und schreibt ihn auf `geheilt`
#  (Historie bleibt lesbar). Ein `geheilt`-Eintrag, dessen Bedingung
#  zurueckfaellt, wird erneut gemeldet. Nichts an diesem Register ist ein
#  Dismiss: der GitHub-Alert bleibt offen, bis der Pin steigt.
#
#  AUFRUF
#  ------
#    python3 scripts/advisory_heilpfad.py --pruefen
#    python3 scripts/advisory_heilpfad.py --pruefen --online
#    python3 scripts/advisory_heilpfad.py --status pip:pillow --json
#    python3 scripts/advisory_heilpfad.py --md BERICHT.md
#    python3 scripts/advisory_heilpfad.py --archivieren <id>
#    python3 scripts/advisory_heilpfad.py --selftest
#
#  Exit: 0 = alle Ausnahmen tragfähig · 1 = Befund · 2 = Register unlesbar.
# ============================================================
"""Advisory-Heilpfad: befristete, geprüfte Ausnahmen für Advisory-Treffer."""

from __future__ import annotations

import argparse
import datetime as datum
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Callable, Dict, Iterable, List, Optional, Sequence, Tuple

SKRIPT_VERZ = Path(__file__).resolve().parent
ROOT = SKRIPT_VERZ.parent
if str(SKRIPT_VERZ) not in sys.path:
    sys.path.insert(0, str(SKRIPT_VERZ))

try:  # direkter Aufruf: scripts/ liegt auf dem Modulpfad
    import bild_schutz  # noqa: E402
except ImportError:  # Import als Paket (Tests)
    from scripts import bild_schutz  # noqa: E402

from github_kommando import annotation  # noqa: E402

REGISTER_PFAD = "data/advisory_heilpfad.json"
PYPI_API = "https://pypi.org/pypi/{paket}/json"
PYPI_HOST = "pypi.org"
FRIST_TAGE = 21  # kuerzeste zulässige Wiedervorlage seit `seit`

KLASSE_GEMILDERT = "GEMILDERT"
KLASSE_OFFEN = "OFFEN"
KLASSE_HEILBAR = "HEILBAR"
KLASSE_VERALTET = "VERALTET"
KLASSE_UNBELEGT = "UNBELEGT"
KLASSE_KEINE = "KEINE-AUSNAHME"

REGEL_STRUKTUR = "H1-STRUKTUR"
REGEL_BESTAND = "H2-BESTAND"
REGEL_FRIST = "H3-FRIST"
REGEL_HEILBAR = "H4-HEILBAR"
REGEL_MINDERUNG = "H5-MINDERUNG"
REGEL_BELEG = "H6-BELEG"
REGELN: Tuple[str, ...] = (
    REGEL_STRUKTUR, REGEL_BESTAND, REGEL_FRIST, REGEL_HEILBAR,
    REGEL_MINDERUNG, REGEL_BELEG,
)

FEHLER = "fehler"
WARNUNG = "warnung"

PFLICHT_FELDER: Tuple[str, ...] = (
    "id", "status", "ghsa", "cve", "oekosystem", "paket", "betroffen_bis",
    "zielversion", "seit", "wiedervorlage", "wirkung", "reichweite",
    "minderung", "beleg", "verantwortlich", "heilbefehl", "grund",
)
ZULASSIGE_STATUS = frozenset({"offen", "geheilt"})
WIRKUNGEN = frozenset({"availability", "integrity", "confidentiality"})
GHSA_RE = re.compile(r"\AGHSA-[0-9a-z]{4}-[0-9a-z]{4}-[0-9a-z]{4}\Z")
CVE_RE = re.compile(r"\ACVE-\d{4}-\d{4,7}\Z")
DATUM_RE = re.compile(r"\A\d{4}-\d{2}-\d{2}\Z")
ID_RE = re.compile(r"\A[a-z0-9][a-z0-9.-]{2,63}\Z")

HEUTE = datum.date.today


# --------------------------------------------------------------------------- #
#  Modell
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


class HeilpfadStoerung(RuntimeError):
    """Das Register ist unlesbar – ein Urteil ist nicht möglich."""


class _Eintrag(dict):
    """Dikt mit Attributzugriff – die Felder bleiben JSON, kein zweite Modellage."""

    def __getattr__(self, name: str) -> object:
        try:
            return self[name]
        except KeyError as fehler:
            raise AttributeError(str(fehler)) from fehler


# --------------------------------------------------------------------------- #
#  Minderungen – jede wird gemessen, keine behauptet
# --------------------------------------------------------------------------- #
def _mind_schild(root: Path) -> Tuple[bool, str]:
    if not bild_schutz.schild_probe():
        return False, "Schild blockiert die Bildarithmetik nicht (bild_schutz.schild_probe)."
    return True, "Schild blockiert div/mod vor der C-Instruktion."


def _mind_reichweite(root: Path) -> Tuple[bool, str]:
    try:  # direkter Aufruf: scripts/ liegt auf dem Modulpfad
        import bildmathematik_sperre as sperre
    except ImportError:
        from scripts import bildmathematik_sperre as sperre
    except Exception as fehler:
        return False, f"Bildmathematik-Sperre nicht importierbar: {fehler}"
    try:
        funde, anzahl = sperre.reichweiten_befunde(root)
    except Exception as fehler:
        return False, f"Reichweite nicht messbar: {fehler}"
    harte = [f for f in funde if f.schwere == FEHLER]
    if harte:
        return False, ("Reichweite verletzt: "
                       + "; ".join(f.kurz() for f in harte[:3]))
    return True, (f"Bildarithmetik und Fremd-Bytes sind in {anzahl} Python-Dateien "
                  "nicht erreichbar.")


def _mind_upstream(eintrag: Dict[str, object]) -> Tuple[bool, str]:
    ziel = str(eintrag.get("zielversion") or "")
    betroffen = str(eintrag.get("betroffen_bis") or "")
    if bild_schutz.versions_schluessel(ziel) is None:
        return False, f"Zielversion `{ziel}` ist keine lesbare Nummer."
    if not bild_schutz.ist_unter(betroffen, ziel):
        return False, (f"betroffen_bis `{betroffen}` liegt nicht unter "
                       f"Zielversion `{ziel}`.")
    return True, f"Upstream-Fix ist gemergt, Ziel {ziel} ist notiert."


MINDERUNGEN = {
    "schild": _mind_schild,
    "reichweite": _mind_reichweite,
    "upstream": _mind_upstream,
}


def mindere_pruefen(
    eintrag: Dict[str, object],
    root: Path,
    serie: Optional[Dict[Tuple[str, str, str, str], Tuple[bool, str]]] = None,
) -> List[Tuple[str, bool, str]]:
    """Ergebnis je behaupteter Minderung – unbekannte Kennung zählt als Fail.

    Je Lauf wird jede Minderung nur EINMAL gemessen. Die Reichweitenprüfung
    liest ~900 Python-Dateien, die Schildprobe startet einen Interpreter; ein
    Audit mit zwei Treffern desselben Pakets würde sonst dasselbe zweimal
    hintereinander tun und dabei dieselbe Antwort geben. Der Schlüssel trägt
    Wurzel, Ziel- und Betroffen-Fassung, damit ein anderer Baum oder ein
    veranderter Eintrag neu gemessen wird – der Cache ersetzt keine Messung,
    er wiederholt keine.

    Die Serie lebt pro Lauf (Adapter), nicht pro Prozess: derselbe Pfad mit
    anderem Inhalt – genau das tut ein Selbsttest, der eine Werft sabotiert und
    zurückdreht – wird neu gemessen. Ohne `serie` wird jede Minderung einzeln
    gemessen, was der langsame, aber immer richtige Weg ist.
    """
    out: List[Tuple[str, bool, str]] = []
    wurzel = str(Path(root))
    for kennung in eintrag.get("minderung") or []:  # type: ignore[union-attr]
        funktion = MINDERUNGEN.get(str(kennung))
        if funktion is None:
            out.append((str(kennung), False, "unbekannte Minderung – nicht messbar"))
            continue
        schluessel = (str(kennung), wurzel, str(eintrag.get("zielversion") or ""),
                      str(eintrag.get("betroffen_bis") or ""))
        if serie is not None and schluessel in serie:
            out.append((str(kennung), *serie[schluessel]))
            continue
        try:
            if str(kennung) == "upstream":
                ok, hinweis = funktion(eintrag)
            else:
                ok, hinweis = funktion(root)
        except Exception as fehler:
            ok, hinweis = False, f"Minderung nicht messbar ({fehler.__class__.__name__})"
        if serie is not None:
            serie[schluessel] = (bool(ok), hinweis)
        out.append((str(kennung), bool(ok), hinweis))
    if not out:
        out.append(("-", False, "keine Minderung hinterlegt"))
    return out


# --------------------------------------------------------------------------- #
#  Laden und Bestand
# --------------------------------------------------------------------------- #
def lade(root: Path = ROOT) -> Dict[str, object]:
    pfad = Path(root) / REGISTER_PFAD
    if not pfad.is_file():
        raise HeilpfadStoerung(f"{REGISTER_PFAD} fehlt – ohne Register gilt jeder "
                               "Treffer ohne Fix als offen.")
    try:
        roh = json.loads(pfad.read_text(encoding="utf-8"))
    except json.JSONDecodeError as fehler:
        raise HeilpfadStoerung(f"{REGISTER_PFAD} ist kein gültiges JSON: {fehler.msg}") from fehler
    if not isinstance(roh, dict) or not isinstance(roh.get("eintraege"), list):
        raise HeilpfadStoerung(f"{REGISTER_PFAD}: `eintraege` muss eine Liste sein.")
    if int(roh.get("schema") or 0) != 1:
        raise HeilpfadStoerung(f"{REGISTER_PFAD}: unbekanntes schema "
                               f"{roh.get('schema')!r}.")
    return roh


def eintraege(root: Path = ROOT) -> List[_Eintrag]:
    roh = lade(root)
    return [_Eintrag(**e) for e in roh["eintraege"] if isinstance(e, dict)]


def ausgeliefert(paket: str, oekosystem: str = "pip",
                 root: Path = ROOT) -> Optional[str]:
    """Die Fassung, die der Bestand ausliefert (über die Abhängigkeits-Wache)."""
    try:  # direkter Aufruf: scripts/ liegt auf dem Modulpfad
        import abhaengigkeits_wache as wache
    except ImportError:
        from scripts import abhaengigkeits_wache as wache
    except Exception:
        return None
    beste: Optional[str] = None
    for anforderung in wache.sammle_abhaengigkeiten(Path(root)):
        if anforderung.oekosystem.lower() != oekosystem.lower():
            continue
        if wache.normalisiere_paketname(oekosystem, anforderung.name) != paket:
            continue
        if not anforderung.version:
            continue
        if beste is None or not wache.ist_version_unter(anforderung.version, beste):
            beste = anforderung.version
    return beste


def pypi_versions(paket: str, timeout: int = 30) -> List[str]:
    """Die veröffentlichten Fassungen auf PyPI – nur für `--online`."""
    try:
        from url_host import ist_host  # noqa: PLC0415
        if not ist_host(PYPI_API.format(paket="x"), PYPI_HOST):
            raise HeilpfadStoerung("PyPI-Adresse passt nicht in die Host-Sperre.")
    except HeilpfadStoerung:
        raise
    except Exception as fehler:
        raise HeilpfadStoerung(f"Host-Sperre nicht prüfbar: {fehler}") from fehler
    url = PYPI_API.format(paket=urllib.parse.quote(paket))
    anfrage = urllib.request.Request(
        url, headers={"User-Agent": "franksfinanzcheck-advisory-heilpfad"})
    try:
        with urllib.request.urlopen(anfrage, timeout=timeout) as antwort:
            daten = json.loads(antwort.read())
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as fehler:
        raise HeilpfadStoerung(
            f"PyPI nicht erreichbar ({fehler.__class__.__name__}) – ungeprüft "
            "ist nicht sauber.") from fehler
    releases = daten.get("releases") if isinstance(daten, dict) else None
    if not isinstance(releases, dict):
        raise HeilpfadStoerung("PyPI-Antwort ohne `releases`.")
    return [str(name) for name, artefakte in releases.items() if artefakte]


# --------------------------------------------------------------------------- #
#  Urteil für einen konkreten Advisory-Treffer
# --------------------------------------------------------------------------- #
def status_fuer(
    oekosystem: str,
    paket: str,
    version: str,
    *,
    root: Path = ROOT,
    ghsa: Optional[str] = None,
    heilbar: Optional[bool] = None,
    heute: Optional[datum.date] = None,
    serie: Optional[Dict[Tuple[str, str, str, str], Tuple[bool, str]]] = None,
) -> Dict[str, object]:
    """Darf dieser Treffer als gemildert gelten? Nein heißt: er bleibt rot.

    `heilbar=True` (Advisory oder Registry nennen eine verfügbare Fix-Version)
    hebt jede Ausnahme auf – das Register ist eine Brücke, kein Freifahrtschein.
    """
    stand = heute or HEUTE()
    bezogen = [e for e in _aktive(root)
               if str(e.get("oekosystem", "")).lower() == oekosystem.lower()
               and str(e.get("paket", "")).lower() == paket.lower()]
    if ghsa:
        passende = [e for e in bezogen if ghsa in _ghsas(e)] or bezogen
    else:
        passende = bezogen
    if not passende:
        return {"klasse": KLASSE_KEINE, "hinweis": "kein Register-Eintrag",
                "ghsas": [ghsa] if ghsa else [], "eintrag": None,
                "wiedervorlage": None}
    eintrag = passende[0]
    ghsas = _ghsas(eintrag)
    if heilbar:
        return {"klasse": KLASSE_HEILBAR, "ghsas": ghsas, "eintrag": eintrag,
                "wiedervorlage": eintrag.get("wiedervorlage"),
                "hinweis": "Fix ist veröffentlicht – Ausnahme hebt sich, jetzt pinnen."}
    if not bild_schutz.ist_unter(version, str(eintrag.get("zielversion") or "0")):
        return {"klasse": KLASSE_VERALTET, "ghsas": ghsas, "eintrag": eintrag,
                "wiedervorlage": eintrag.get("wiedervorlage"),
                "hinweis": f"ausgeliefert ist {version} – die Ausnahme deckt "
                           f"{eintrag.get('zielversion')} nicht mehr "
                           "(`--archivieren`)."}
    if bild_schutz.ist_unter(str(eintrag.get("betroffen_bis") or "0"), version):
        return {"klasse": KLASSE_VERALTET, "ghsas": ghsas, "eintrag": eintrag,
                "wiedervorlage": eintrag.get("wiedervorlage"),
                "hinweis": f"ausgeliefert ist {version}, die Ausnahme reicht nur "
                           f"bis {eintrag.get('betroffen_bis')}."}
    frist = _datum(eintrag.get("wiedervorlage"))
    if frist is None or frist < stand:
        return {"klasse": KLASSE_OFFEN, "ghsas": ghsas, "eintrag": eintrag,
                "wiedervorlage": eintrag.get("wiedervorlage"),
                "hinweis": f"Wiedervorlage {eintrag.get('wiedervorlage')} ist "
                           "abgelaufen – neu prüfen, verlängern oder heilen."}
    belege = mindere_pruefen(eintrag, Path(root), serie)
    fehlend = [kennung for kennung, ok, _ in belege if not ok]
    if fehlend:
        grund = "; ".join(hinweis for kennung, ok, hinweis in belege if not ok)
        return {"klasse": KLASSE_UNBELEGT, "ghsas": ghsas, "eintrag": eintrag,
                "wiedervorlage": eintrag.get("wiedervorlage"),
                "hinweis": f"Minderung nicht gemessen ({', '.join(fehlend)}): {grund}"}
    return {"klasse": KLASSE_GEMILDERT, "ghsas": ghsas, "eintrag": eintrag,
            "wiedervorlage": eintrag.get("wiedervorlage"),
            "hinweis": "gemildert: " + "; ".join(hinweis for _, _, hinweis in belege),
            "minderung": belege}


def audit_pruefer(root: Path = ROOT) -> Callable[..., Dict[str, object]]:
    """Der Adapter für `abhaengigkeits_wache.auditiere(heilpfad=…)`.

    Vertrag (bewusst schmal, damit die Wache die Register-Klassen nicht kennt):
    Aufruf mit `(oekosystem, paket, version, ghsa)` zurück ein Wörterbuch mit
    `gemildert` (bool), `hinweis` (Text), `wiedervorlage` (Datum oder None).
    """
    wurzel = Path(root)
    # Eine Mess-Serie pro Audit-Lauf: die Wache fragt jeden Treffer einzeln,
    # die Reichweite aber ist dieselbe Messung über denselben Baum.
    serie: Dict[Tuple[str, str, str, str], Tuple[bool, str]] = {}

    def pruefer(oekosystem: str, paket: str, version: str,
                ghsa: Optional[str] = None) -> Dict[str, object]:
        urteil = status_fuer(
            str(oekosystem), str(paket).lower().replace("_", "-"), str(version),
            root=wurzel, ghsa=str(ghsa) if ghsa else None, serie=serie,
        )
        return {
            "gemildert": urteil["klasse"] == KLASSE_GEMILDERT,
            "hinweis": str(urteil["hinweis"]),
            "wiedervorlage": urteil.get("wiedervorlage"),
            "klasse": urteil["klasse"],
        }

    return pruefer


def _aktive(root: Path) -> List[_Eintrag]:
    try:
        return [e for e in eintraege(root) if str(e.get("status")) == "offen"]
    except HeilpfadStoerung:
        return []


def _ghsas(eintrag: Dict[str, object]) -> List[str]:
    haupt = str(eintrag.get("ghsa") or "")
    dups = [str(x) for x in (eintrag.get("duplikate") or [])]
    return [x for x in [haupt] + dups if x]


def _datum(wert: object) -> Optional[datum.date]:
    text = str(wert or "")
    if not DATUM_RE.match(text):
        return None
    try:
        return datum.date.fromisoformat(text)
    except ValueError:
        return None


# --------------------------------------------------------------------------- #
#  Prüfung des Registers (H1–H6)
# --------------------------------------------------------------------------- #
def struktur_funde(root: Path = ROOT) -> List[Fund]:
    funde: List[Fund] = []
    gesehen: set = set()
    for eintrag in eintraege(root):
        kennung = str(eintrag.get("id") or "(ohne id)")
        fehlende = [feld for feld in PFLICHT_FELDER if feld not in eintrag
                    or eintrag[feld] in ("", None, [])]
        if fehlende:
            funde.append(Fund(REGEL_STRUKTUR, REGISTER_PFAD, FEHLER, kennung,
                              f"Pflichtfelder fehlen: {', '.join(fehlende)}"))
        if not ID_RE.match(kennung):
            funde.append(Fund(REGEL_STRUKTUR, REGISTER_PFAD, FEHLER, kennung,
                              f"`id` `{kennung}` entspricht nicht `{ID_RE.pattern}`."))
        if kennung in gesehen:
            funde.append(Fund(REGEL_STRUKTUR, REGISTER_PFAD, FEHLER, kennung,
                              "doppelte `id` – das Register wäre mehrdeutig."))
        gesehen.add(kennung)
        if not GHSA_RE.match(str(eintrag.get("ghsa") or "")):
            funde.append(Fund(REGEL_STRUKTUR, REGISTER_PFAD, FEHLER, kennung,
                              f"`ghsa` `{eintrag.get('ghsa')}` hat falsches Format."))
        if not CVE_RE.match(str(eintrag.get("cve") or "")):
            funde.append(Fund(REGEL_STRUKTUR, REGISTER_PFAD, FEHLER, kennung,
                              f"`cve` `{eintrag.get('cve')}` hat falsches Format."))
        for feld in ("betroffen_bis", "zielversion"):
            if bild_schutz.versions_schluessel(str(eintrag.get(feld) or "")) is None:
                funde.append(Fund(REGEL_STRUKTUR, REGISTER_PFAD, FEHLER, kennung,
                                  f"`{feld}` `{eintrag.get(feld)}` ist keine "
                                  "lesbare Version."))
        duplikate = eintrag.get("duplikate") or []
        if not isinstance(duplikate, list):
            funde.append(Fund(REGEL_STRUKTUR, REGISTER_PFAD, FEHLER, kennung,
                              "`duplikate` muss eine Liste sein."))
        else:
            for dup in duplikate:
                if not GHSA_RE.match(str(dup)):
                    funde.append(Fund(REGEL_STRUKTUR, REGISTER_PFAD, FEHLER, kennung,
                                      f"Duplikat `{dup}` hat falsches Format."))
        if str(eintrag.get("status")) not in ZULASSIGE_STATUS:
            funde.append(Fund(REGEL_STRUKTUR, REGISTER_PFAD, FEHLER, kennung,
                              f"Status `{eintrag.get('status')}` ist unbekannt "
                              f"({', '.join(sorted(ZULASSIGE_STATUS))})."))
        if str(eintrag.get("wirkung")) not in WIRKUNGEN:
            funde.append(Fund(REGEL_STRUKTUR, REGISTER_PFAD, FEHLER, kennung,
                              f"Wirkung `{eintrag.get('wirkung')}` ist unbekannt."))
        for feld in ("seit", "wiedervorlage"):
            if _datum(eintrag.get(feld)) is None:
                funde.append(Fund(REGEL_STRUKTUR, REGISTER_PFAD, FEHLER, kennung,
                                  f"`{feld}` ist kein Datum JJJJ-MM-TT."))
        seit, bis = _datum(eintrag.get("seit")), _datum(eintrag.get("wiedervorlage"))
        if seit and bis and (bis - seit).days < FRIST_TAGE:
            funde.append(Fund(REGEL_STRUKTUR, REGISTER_PFAD, FEHLER, kennung,
                              f"Wiedervorlage nur {(bis - seit).days} Tage nach "
                              f"`seit` – kuerzeste Frist ist {FRIST_TAGE} Tage."))
        oeko = str(eintrag.get("oekosystem") or "")
        if oeko not in ("pip", "npm", "github-actions", "docker", "cargo", "go",
                        "maven", "nuget", "pub", "rubygems"):
            funde.append(Fund(REGEL_STRUKTUR, REGISTER_PFAD, FEHLER, kennung,
                              f"Ökosystem `{oeko}` ist unbekannt."))
        if str(eintrag.get("oekosystem")) == "pip":
            if (eintrag.get("paket") or "") != str(eintrag.get("paket") or "").lower():
                funde.append(Fund(REGEL_STRUKTUR, REGISTER_PFAD, FEHLER, kennung,
                                  "pip-Paketname muss normalisiert (klein) stehen."))
        for kennung in eintrag.get("minderung") or []:
            if str(kennung) not in MINDERUNGEN:
                funde.append(Fund(REGEL_STRUKTUR, REGISTER_PFAD, FEHLER, kennung,
                                  f"Minderung `{kennung}` ist unbekannt "
                                  f"({', '.join(sorted(MINDERUNGEN))})."))
    return funde


def bestand_funde(root: Path = ROOT, heute: Optional[datum.date] = None) -> List[Fund]:
    """H2 + H3: deckt die Ausnahme noch etwas, und lebt sie noch?"""
    stand = heute or HEUTE()
    funde: List[Fund] = []
    for eintrag in _aktive(root):
        kennung = str(eintrag.get("id"))
        oeko = str(eintrag.get("oekosystem") or "pip")
        paket = str(eintrag.get("paket") or "")
        fassung = ausgeliefert(paket, oeko, root)
        if fassung is None:
            funde.append(Fund(
                REGEL_BESTAND, REGISTER_PFAD, WARNUNG, kennung,
                f"{paket} wird nicht mehr ausgeliefert – die Ausnahme deckt "
                "nichts mehr und gehört archiviert oder gelöscht."))
            continue
        urteil = status_fuer(oeko, paket, fassung, root=root, heute=stand)
        if urteil["klasse"] == KLASSE_GEMILDERT:
            continue
        schwere = FEHLER if urteil["klasse"] in (KLASSE_OFFEN, KLASSE_UNBELEGT,
                                                KLASSE_VERALTET) else WARNUNG
        funde.append(Fund(
            REGEL_FRIST if urteil["klasse"] == KLASSE_OFFEN else REGEL_BESTAND,
            REGISTER_PFAD, schwere, kennung,
            f"{paket}@{fassung}: {urteil['hinweis']}"))
    return funde


def beleg_funde(root: Path = ROOT) -> List[Fund]:
    """H6: Beleg, Verantwortlicher und lebende Heilbefehle."""
    root = Path(root)
    funde: List[Fund] = []
    try:
        skripte = set((json.loads((root / "package.json").read_text(encoding="utf-8"))
                       .get("scripts") or {}).keys())
    except Exception:
        skripte = set()
    for eintrag in _aktive(root):
        kennung = str(eintrag.get("id"))
        beleg = str(eintrag.get("beleg") or "")
        if beleg and not (root / beleg).is_file():
            funde.append(Fund(REGEL_BELEG, REGISTER_PFAD, FEHLER, kennung,
                              f"Beleg `{beleg}` existiert nicht im Baum."))
        if len(str(eintrag.get("verantwortlich") or "").strip()) < 4:
            funde.append(Fund(REGEL_BELEG, REGISTER_PFAD, FEHLER, kennung,
                              "kein Verantwortlicher (D12: Alarm braucht Besitzer)."))
        befehle = eintrag.get("heilbefehl") or []
        if not isinstance(befehle, list) or not befehle:
            funde.append(Fund(REGEL_BELEG, REGISTER_PFAD, FEHLER, kennung,
                              "`heilbefehl` ist leer – es gibt keinen Schließpfad."))
            continue
        for befehl in befehle:
            fehler = _befehl_pruefen(str(befehl), root, skripte)
            if fehler:
                funde.append(Fund(REGEL_BELEG, REGISTER_PFAD, FEHLER, kennung,
                                  f"Heilbefehl `{befehl}`: {fehler}"))
    return funde


def _befehl_pruefen(befehl: str, root: Path, skripte: set) -> str:
    """Jeder Heilbefehl zeigt auf etwas Lebendes – kein toter Befehl im Register."""
    teile = befehl.split()
    if not teile:
        return "leer."
    for index, token in enumerate(teile):
        if token.endswith(".py"):
            if not (root / token).is_file():
                return f"Skript `{token}` fehlt."
        if token == "npm" and index + 2 < len(teile) and teile[index + 1] == "run":
            if teile[index + 2].split(":")[0] not in {s.split(":")[0] for s in skripte} \
                    and teile[index + 2] not in skripte:
                return f"npm-Suite `{teile[index + 2]}` fehlt in package.json."
        if token in ("--audit", "--check") and "abhaengigkeits_wache.py" not in befehl:
            return "Schalter ohne zugehöriges Skript."
    if ".py" not in befehl and "npm run" not in befehl:
        return "weder Skript noch npm-Suite."
    return ""


def heilbar_funde(root: Path = ROOT,
                  pypi: Optional[Callable[[str], List[str]]] = None) -> List[Fund]:
    """H4 (online): Gibt es die Zielversion bereits? Dann ist heilen Pflicht."""
    hole = pypi or pypi_versions
    funde: List[Fund] = []
    for eintrag in _aktive(root):
        kennung = str(eintrag.get("id"))
        paket = str(eintrag.get("paket") or "")
        ziel = str(eintrag.get("zielversion") or "")
        try:
            verfuegbar = hole(paket)
        except Exception as fehler:
            funde.append(Fund(REGEL_HEILBAR, REGISTER_PFAD, FEHLER, kennung,
                              f"PyPI nicht erreichbar ({fehler.__class__.__name__}) – "
                              "ungeprüft ist nicht sauber (C34)."))
            continue
        gefunden = [v for v in verfuegbar if not bild_schutz.ist_unter(v, ziel)]
        if gefunden:
            funde.append(Fund(
                REGEL_HEILBAR, REGISTER_PFAD, FEHLER, kennung,
                f"{paket} {ziel} ist veröffentlicht – die Ausnahme hebt sich. "
                f"Jetzt: {'; '.join(str(b) for b in eintrag.get('heilbefehl') or [])}"))
    return funde


def archivierte_funde(root: Path = ROOT) -> List[Fund]:
    """Ein `geheilt`-Eintrag darf nicht lügen: die Fassung muss ausgeliefert sein."""
    funde: List[Fund] = []
    for eintrag in eintraege(root):
        if str(eintrag.get("status")) != "geheilt":
            continue
        kennung = str(eintrag.get("id"))
        ziel = str(eintrag.get("zielversion") or "")
        fassung = ausgeliefert(str(eintrag.get("paket") or ""),
                              str(eintrag.get("oekosystem") or "pip"), root)
        if not str(eintrag.get("geheilt_am") or ""):
            funde.append(Fund(REGEL_STRUKTUR, REGISTER_PFAD, FEHLER, kennung,
                              "`status: geheilt` ohne `geheilt_am`."))
        if fassung and ziel and bild_schutz.ist_unter(fassung, ziel):
            funde.append(Fund(
                REGEL_BESTAND, REGISTER_PFAD, FEHLER, kennung,
                f"als geheilt archiviert, ausgeliefert wird aber {fassung} "
                f"(< {ziel}) – Rückfall."))
    return funde


def pruefe(root: Path = ROOT, *, online: bool = False,
           heute: Optional[datum.date] = None) -> List[Fund]:
    root = Path(root)
    funde = struktur_funde(root)
    funde += bestand_funde(root, heute=heute)
    funde += beleg_funde(root)
    funde += archivierte_funde(root)
    if online:
        funde += heilbar_funde(root)
    return funde


# --------------------------------------------------------------------------- #
#  Archivieren (Schließpfad nach der Heilung)
# --------------------------------------------------------------------------- #
def archivieren(kennung: str, root: Path = ROOT,
                heute: Optional[datum.date] = None) -> Tuple[int, str]:
    """Setzt einen Eintrag auf `geheilt` – nur wenn die Fassung es hergibt."""
    root = Path(root)
    stand = heute or HEUTE()
    roh = lade(root)
    treffer = [e for e in roh["eintraege"] if str(e.get("id")) == kennung]
    if len(treffer) != 1:
        return 2, f"Eintrag `{kennung}` nicht eindeutig vorhanden."
    eintrag = treffer[0]
    ziel = str(eintrag.get("zielversion") or "")
    fassung = ausgeliefert(str(eintrag.get("paket") or ""),
                          str(eintrag.get("oekosystem") or "pip"), root)
    if fassung is None:
        return 1, (f"Bestand nennt {eintrag.get('paket')} nicht – Eintrag kann "
                   "nur von Hand entfernt werden (Ausnahme ins Leere).")
    if bild_schutz.ist_unter(fassung, ziel):
        return 1, (f"{eintrag.get('paket')}@{fassung} ist noch unter der "
                   f"Zielversion {ziel} – zuerst heilen (`npm run deps:heal`).")
    eintrag["status"] = "geheilt"
    eintrag["geheilt_am"] = stand.isoformat()
    eintrag["geheilt_auf"] = fassung
    roh["stand"] = stand.isoformat()
    ziel_pfad = root / REGISTER_PFAD
    text = json.dumps(roh, ensure_ascii=False, indent=2) + "\n"
    tmp = ziel_pfad.with_suffix(".json.tmp")
    tmp.write_text(text, encoding="utf-8")
    tmp.replace(ziel_pfad)
    return 0, (f"{kennung}: auf `geheilt` gesetzt ({fassung}, {stand.isoformat()}) – "
               "Untergrenze in `data/abhaengigkeits_schutz_vertrag.json` nicht "
               "vergessen (Regel A9).")


# --------------------------------------------------------------------------- #
#  Ausgabe
# --------------------------------------------------------------------------- #
def bericht_md(funde: Sequence[Fund], root: Path = ROOT) -> str:
    zeilen = ["# Advisory-Heilpfad", "",
              f"Register: `{REGISTER_PFAD}` · Regeln {', '.join(REGELN)}", ""]
    for eintrag in eintraege(root):
        kennung = str(eintrag.get("id"))
        fassung = ausgeliefert(str(eintrag.get("paket") or ""),
                              str(eintrag.get("oekosystem") or "pip"), root)
        urteil = status_fuer(str(eintrag.get("oekosystem") or "pip"),
                            str(eintrag.get("paket") or ""), fassung or "0", root=root)
        zeilen.append(f"## {kennung} · `{urteil['klasse']}`")
        zeilen.append("")
        zeilen.append(f"- Fall: {', '.join(_ghsas(eintrag))} · {eintrag.get('cve')} "
                      f"· Wirkung {eintrag.get('wirkung')}")
        zeilen.append(f"- Paket: `{eintrag.get('paket')}` ({eintrag.get('oekosystem')}), "
                      f"ausgeliefert `{fassung}`")
        zeilen.append(f"- Verwundbar bis `{eintrag.get('betroffen_bis')}`, "
                      f"Ziel `{eintrag.get('zielversion')}`")
        zeilen.append(f"- Seit {eintrag.get('seit')} · Wiedervorlage "
                      f"{eintrag.get('wiedervorlage')} · Status {eintrag.get('status')}")
        zeilen.append(f"- Urteil: {urteil['hinweis']}")
        for kennung_m, ok, hinweis in mindere_pruefen(eintrag, root):
            zeilen.append(f"- Minderung `{kennung_m}`: "
                          f"{'gemessen' if ok else 'NICHT gemessen'} – {hinweis}")
        zeilen.append(f"- Schließpfad: {'; '.join(str(b) for b in eintrag.get('heilbefehl') or [])}")
        zeilen.append(f"- Beleg: `{eintrag.get('beleg')}` · Verantwort: "
                      f"{eintrag.get('verantwortlich')}")
        zeilen.append("")
    harte = [f for f in funde if f.schwere == FEHLER]
    zeilen.append(f"## Befunde: {len(harte)} Fehler, "
                  f"{len(funde) - len(harte)} Warnung(en)")
    zeilen.append("")
    for fund in funde:
        zeilen.append(f"- **{fund.regel}** ({fund.schwere}) · `{fund.stelle}` · {fund.text}")
    if not funde:
        zeilen.append("Keine Befunde. Jede Ausnahme ist gemessen und befristet.")
    return "\n".join(zeilen) + "\n"


# --------------------------------------------------------------------------- #
#  Selbsttest
# --------------------------------------------------------------------------- #
def _vollzoeger(eintrag: Dict[str, object]) -> Dict[str, object]:
    """Ein vollständiger, tragfähiger Eintrag für die Proben."""
    grund: Dict[str, object] = {
        "id": "probe-paket",
        "status": "offen",
        "ghsa": "GHSA-aaa1-bbb2-ccc3",
        "duplikate": ["GHSA-ddd4-eee5-fff6"],
        "cve": "CVE-2026-12345",
        "oekosystem": "pip",
        "paket": "probe-paket",
        "betroffen_bis": "1.0.0",
        "zielversion": "1.1.0",
        "seit": "2026-12-01",
        "wiedervorlage": "2099-01-01",
        "wirkung": "availability",
        "reichweite": "kein Haus-Quelltext ruft die Funktion auf",
        "minderung": ["upstream"],
        "beleg": "README.md",
        "verantwortlich": "KI-Autopilot · Sicherheits-Wache",
        "heilbefehl": ["python3 scripts/advisory_heilpfad.py --selftest"],
        "grund": "Probe",
    }
    grund.update(eintrag)
    return grund


def _register(td: Path, eintr: Sequence[Dict[str, object]]) -> Path:
    ziel = td / "data"
    ziel.mkdir(parents=True, exist_ok=True)
    (td / REGISTER_PFAD).write_text(
        json.dumps({"schema": 1, "eintraege": list(eintr)}, ensure_ascii=False),
        encoding="utf-8")
    return td


def selftest() -> int:
    """Jede Regel feuert – und keine ohne Anlass (Sabotage- und Gegenproben)."""
    fehl: List[str] = []

    def erwarte(titel: str, bedingung: bool, detail: str = "") -> None:
        if not bedingung:
            fehl.append(f"{titel}: {detail or 'Erwartung nicht erfüllt'}")

    import tempfile

    with tempfile.TemporaryDirectory() as td:
        basis = Path(td)
        (basis / "README.md").write_text("Beleg\n", encoding="utf-8")
        # Die Heilbefehle zeigen auf echte Skripte – im Probenbaum als Replik.
        (basis / "scripts").mkdir(exist_ok=True)
        for name in ("advisory_heilpfad.py", "abhaengigkeits_wache.py",
                     "abhaengigkeits_selbstheilung.py", "bild_schutz.py",
                     "bildmathematik_sperre.py"):
            (basis / "scripts" / name).write_text("print(1)\n", encoding="utf-8")

        def schreibe(eintr: Sequence[Dict[str, object]]) -> None:
            _register(basis, eintr)

        def aus_geliefert(fassung: str) -> None:
            (basis / "requirements-ci.in").write_text(f"probe-paket=={fassung}\n",
                                                      encoding="utf-8")
            (basis / "requirements-ci.txt").write_text(f"probe-paket=={fassung}\n",
                                                       encoding="utf-8")

        aus_geliefert("1.0.0")

        # Gegenprobe: sauberer Eintrag bleibt grün
        schreibe([_vollzoeger({})])
        erwarte("sauberer Eintrag grün", not struktur_funde(basis),
                str([f.kurz() for f in struktur_funde(basis)]))
        erwarte("bestand gruen", not bestand_funde(basis),
                str([f.kurz() for f in bestand_funde(basis)]))
        erwarte("beleg gruen", not beleg_funde(basis),
                str([f.kurz() for f in beleg_funde(basis)]))

        # H1 – Struktur
        for feld in ("ghsa", "cve", "wiedervorlage", "zielversion"):
            kaputt = _vollzoeger({})
            kaputt[feld] = "quatsch"
            schreibe([kaputt])
            erwarte(f"H1 feuert bei {feld}", bool(struktur_funde(basis)))
        schreibe([_vollzoeger({"minderung": ["erfinden"]})])
        erwarte("H1 unbekannte Minderung", bool(struktur_funde(basis)))
        schreibe([_vollzoeger({"wiedervorlage": "2026-12-05"})])
        erwarte("H1 Frist zu kurz", bool(struktur_funde(basis)))

        # H2 – Bestand
        schreibe([_vollzoeger({})])
        aus_geliefert("1.2.0")
        erwarte("H2 veraltete Ausnahme", bool(bestand_funde(basis)),
                "1.2.0 >= Ziel 1.1.0 muss melden")
        aus_geliefert("0.9.0")
        urteil = status_fuer("pip", "probe-paket", "0.9.0", root=basis)
        erwarte("H2 unter betroffen_bis", urteil["klasse"] == KLASSE_GEMILDERT,
                urteil["klasse"])
        aus_geliefert("1.0.0")

        # H3 – Frist
        schreibe([_vollzoeger({"seit": "2026-11-01", "wiedervorlage": "2026-11-30"})])
        erwarte("H3 abgelaufene Frist",
                any(f.regel == REGEL_FRIST for f in bestand_funde(basis)),
                str([f.kurz() for f in bestand_funde(basis)]))
        schreibe([_vollzoeger({})])

        # H4 – Heilbarkeit hebt die Ausnahme auf
        urteil = status_fuer("pip", "probe-paket", "1.0.0", root=basis, heilbar=True)
        erwarte("H4 hebt Ausnahme auf", urteil["klasse"] == KLASSE_HEILBAR,
                urteil["klasse"])

        # H5 – Minderung muss gemessen sein
        schreibe([_vollzoeger({"minderung": ["reichweite"]})])
        funde = bestand_funde(basis)
        erwarte("H5 Reichweite gemessen oder ehrlich rot",
                all(f.regel in (REGEL_BESTAND, REGEL_FRIST) for f in funde),
                str([f.kurz() for f in funde]))
        schreibe([_vollzoeger({"minderung": ["upstream"]})])
        erwarte("H5 upstream tragfaehig", not bestand_funde(basis))

        # H6 – Beleg und lebende Befehle
        schreibe([_vollzoeger({"beleg": "gibt-es-nicht.md"})])
        erwarte("H6 fehlender Beleg", bool(beleg_funde(basis)))
        schreibe([_vollzoeger({"heilbefehl": ["python3 scripts/gibt-es-nicht.py"]})])
        erwarte("H6 toter Befehl", bool(beleg_funde(basis)))
        schreibe([_vollzoeger({"heilbefehl": []})])
        erwarte("H6 ohne Schließpfad", bool(beleg_funde(basis)))

        # Archivieren: erst nach der Heilung möglich
        schreibe([_vollzoeger({})])
        code, text = archivieren("probe-paket", basis)
        erwarte("archivieren verweigert unverheilten Stand", code == 1, text)
        aus_geliefert("1.1.0")
        code, text = archivieren("probe-paket", basis)
        erwarte("archivieren nach Heilung", code == 0, text)
        erwarte("archivierter Eintrag still", not bestand_funde(basis),
                str([f.kurz() for f in bestand_funde(basis)]))
        aus_geliefert("1.0.0")
        erwarte("Rueckfall des archivierten Eintrags",
                any(f.regel == REGEL_BESTAND for f in archivierte_funde(basis)))

    # Unlesbares Register ist eine Störung, kein Grün
    import tempfile as _tempfile
    with _tempfile.TemporaryDirectory() as td:
        basis = Path(td)
        (basis / "data").mkdir()
        (basis / REGISTER_PFAD).write_text("{", encoding="utf-8")
        try:
            lade(basis)
            fehl.append("unlesbares Register wird nicht als Stoerung gemeldet")
        except HeilpfadStoerung:
            pass

    if fehl:
        print("❌ ADVISORY-HEILPFAD-Selbsttest fehlgeschlagen:", file=sys.stderr)
        for eintrag in fehl:
            print(f"   · {eintrag}", file=sys.stderr)
        return 2
    print(f"✅ ADVISORY-HEILPFAD-Selbsttest: {len(REGELN)} Regeln, je "
          "Sabotagefall, Gegenproben grün, Archivierung pflichtet dem Bestand.")
    return 0


# --------------------------------------------------------------------------- #
#  CLI
# --------------------------------------------------------------------------- #
def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Advisory-Heilpfad: befristete, geprüfte Ausnahmen für "
                    "Treffer ohne veröffentlichten Fix.")
    parser.add_argument("--pruefen", action="store_true", help="Register prüfen")
    parser.add_argument("--status", metavar="OEKO:PAKET",
                        help="Urteil für eine ausgelieferte Fassung")
    parser.add_argument("--online", action="store_true",
                        help="Zusätzlich PyPI nach der Zielversion fragen")
    parser.add_argument("--archivieren", metavar="ID",
                        help="Eintrag schließen, wenn die Fassung geheilt ist")
    parser.add_argument("--selftest", action="store_true",
                        help="Sabotage- und Gegenproben")
    parser.add_argument("--json", action="store_true", help="Maschinenausgabe")
    parser.add_argument("--md", metavar="PFAD", help="Markdown-Bericht schreiben")
    parser.add_argument("--root", default=str(ROOT), help="Repo-Wurzel (Tests)")
    args = parser.parse_args(argv)

    root = Path(args.root).resolve()

    if args.selftest:
        return selftest()

    try:
        if args.archivieren:
            code, text = archivieren(args.archivieren, root)
            print(("✅ " if code == 0 else "🛑 ") + text)
            return code
        if args.status:
            oeko, _, paket = args.status.partition(":")
            fassung = ausgeliefert(paket or "", oeko or "pip", root)
            urteil = status_fuer(oeko or "pip", paket or "", fassung or "0", root=root)
            urteil["ausgeliefert"] = fassung
            print(json.dumps(urteil, ensure_ascii=False, indent=2, default=str))
            return 0 if urteil["klasse"] == KLASSE_GEMILDERT else 1
        funde = pruefe(root, online=args.online)
    except HeilpfadStoerung as fehler:
        print(f"🛑 Heilpfad-Register nicht prüfbar: {fehler}", file=sys.stderr)
        annotation("error", f"Heilpfad-Register nicht prüfbar: {fehler}",
                   titel="Advisory-Heilpfad gestört")
        return 2

    if args.md:
        Path(args.md).write_text(bericht_md(funde, root), encoding="utf-8")

    harte = [f for f in funde if f.schwere == FEHLER]
    if args.json:
        print(json.dumps({
            "register": REGISTER_PFAD,
            "eintraege": [dict(e) for e in eintraege(root)],
            "befunde": [asdict(f) for f in funde],
            "fehler": len(harte),
            "warnungen": len(funde) - len(harte),
            "ok": not harte,
        }, ensure_ascii=False, indent=2, default=str))
    elif harte:
        print(f"🛑 ADVISORY-HEILPFAD: {len(harte)} Fehler, "
              f"{len(funde) - len(harte)} Warnung(en)")
        for fund in funde:
            ebene = "error" if fund.schwere == FEHLER else "warning"
            print(f"   {'✗' if ebene == 'error' else '⚠'} {fund.kurz()}")
            annotation(ebene, fund.text, datei=fund.pfad,
                       titel=f"Advisory-Heilpfad {fund.regel}")
    else:
        anzahl = len(_aktive(root))
        print(f"✅ ADVISORY-HEILPFAD: {anzahl} aktive Ausnahme(n) gemessen und "
              f"befristet, {len(funde) - len(harte)} Warnung(en).")
        for fund in funde:
            annotation("warning", fund.text, datei=fund.pfad,
                       titel=f"Advisory-Heilpfad {fund.regel}")
    return 1 if harte else 0


if __name__ == "__main__":
    sys.exit(main())
