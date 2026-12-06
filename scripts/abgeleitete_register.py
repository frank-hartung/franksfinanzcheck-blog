#!/usr/bin/env python3
"""abgeleitete_register.py – eine Ableitung folgt ihrer Quelle, im SELBEN Commit.

ANLASS (09.11.2026, Regressionsbefund nach #1137)
=================================================
`data/fachpruefung_register.yaml` ist keine Redaktionsdatei, sondern eine
ABLEITUNG aus dem Live-Bestand: Slug, Titel, Risikoklasse, Status und alle
Sätze mit Euro-/Prozentangaben. Die Gates im Deploy heilen laufend Inhalt –
Titel, Links, Formulierungen, Frontmatter. Niemand zog die Ableitung nach.
Ergebnis im Lauf `42609545452`:

    FAIL: test_register_ist_aktuell
    AssertionError: 1 != 0
    🛑 fachpruefung_register.yaml ist veraltet

Der Bestand war zu diesem Zeitpunkt **korrekt**; falsch war allein die Kopie.
Der Befund erreichte die Suite Wochen später – und kostete einen roten
Lieferketten-Job, weil ein abgeleitetes Artefakt als Handarbeit gepflegt wurde.

DIE REGEL
---------
    Eine Ableitung folgt ihrer Quelle – im selben Commit, maschinell.

Deshalb steht genau dort, wo die Gate-Heilungen committet werden, ein
deterministischer Nachzug (deploy.yml, vor „Gate-Heilungen committen“). Der
Schritt ist idempotent, ohne Netz und ohne KI: er ruft die Schreiber auf, die
das Haus für diese Register schon hat. Keine zweite Erzeugungslogik – die
Wahrheit über ein Register bleibt sein eigenes Skript.

WARUM EIN VERZEICHNIS UND KEIN EINZELAUFRUF
-------------------------------------------
Damit die Klasse nicht beim nächsten Register von vorn beginnt. Wer eine neue
Ableitung baut, trägt sie in `REGISTER` ein – dann gilt für sie automatisch:
Selbsttest, Nachzug im Commit-Pfad und ein Test, der die Einhängung prüft
(`scripts/tests/test_abgeleitete_register.py`).

CLI:
  python3 scripts/abgeleitete_register.py --check     # Exit 1, wenn veraltet
  python3 scripts/abgeleitete_register.py --fix       # nachziehen (schreiben)
  python3 scripts/abgeleitete_register.py --selftest  # Sabotage-Schutz
  python3 scripts/abgeleitete_register.py             # Bericht (Trockenlauf)
"""
from __future__ import annotations

import argparse
import importlib
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import List, Sequence, Tuple

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))


@dataclass(frozen=True)
class Register:
    """Ein abgeleitetes Artefakt und sein Schreiber."""

    pfad: str          # repo-relativ, wird committet
    skript: str        # repo-relativ, der EINZIGE Schreiber
    modul: str         # Importname des Schreibers (für den Selbsttest)
    zweck: str         # wofür die Ableitung gebraucht wird
    probe: Tuple[str, str] = ("anzahl:", "anzahl :")  # Sabotage-Paar für Selbsttest
    # 21.11.2026: Nicht jeder Schreiber erzeugt Text mit einem `anzahl:`-Paar.
    # Die Sabotage-Probe muss zum Artefakt passen – `render`/`collect` liefert
    # bei der Befund-Akte Markdown, nicht das YAML des Fachprüfungs-Registers.
    # `check`/`fix` benennen die Unterbefehle des Schreibers (Default leer =
    # `--check` / kein Argument, wie bei den beiden ersten Registern).
    check: str = "--check"
    fix: str = ""
    # Schreiber, deren Wahrheit ein Zustands-JSON ist (nicht der Markdown-
    # Text): Die Sabotage richtet sich dann gegen den Ziel-Ausdruck direkt.
    probe_collect: bool = True


REGISTER: Tuple[Register, ...] = (
    Register(
        pfad="data/fachpruefung_register.yaml",
        skript="scripts/fachpruefung_register.py",
        modul="fachpruefung_register",
        zweck="Prüfpfad für YMYL-Beiträge (Zahlenfundstellen, offener Prüfer)",
        probe=("anzahl:", "anzahl :"),
    ),
    Register(
        pfad="static/llms.txt",
        skript="scripts/generate_llms_txt.py",
        modul="generate_llms_txt",
        zweck="Maschinenlesbares Verzeichnis für KI-Antwortmaschinen (Regel M9, #1236)",
        probe=("# FranksFinanzcheck", "#  FranksFinanzcheck"),
    ),
    # ==================================================================
    #  WF-B16A / #1229·#1251·#1252·#1266·#1267·#1271 (21.11.2026)
    #  ----------------------------------------------------------------
    #  Die BEFUND-AKTE ist die zweite große Ableitung des Hauses: 162 KB
    #  Markdown + ein Zustands-JSON, erzeugt aus `data/faktenfrische_queue.json`
    #  und `data/faktenfrische_entscheidungen.yaml`. Sie stand NICHT in diesem
    #  Verzeichnis – und damit fehlte ihr genau der Nachzug-Pfad, den das
    #  Fachprüfungs-Register seit dem 09.11.2026 hat.
    #
    #  Folge (fünf Tage, fünf Meldungen): `faktenfrische.yml` schrieb die
    #  Quelle, die Akte zog niemand nach, `veroeffentlichungs_wache.py` fand
    #  sie Stunden später veraltet auf `main` – und jede Meldung nannte nur
    #  „Akte: 202 offen, Ledger: 202“, also zwei gleiche Zahlen statt der
    #  Ursache. Der Nachzug läuft jetzt dort, wo ohnehin committet wird, und
    #  der Test unten hält die Einhängung fest.
    #
    #  `--schreiben` ist der Nachzug, `--check` das Urteil, `--selftest` der
    #  Sabotage-Schutz: dasselbe Dreigespann wie bei den anderen Registern.
    # ==================================================================
    Register(
        pfad="BEFUND-AKTE.md",
        skript="scripts/faktenfrische_befund_akte.py",
        modul="faktenfrische_befund_akte",
        zweck="Redaktionsakte der offenen Fachbefunde (F4) aus Queue + "
              "Entscheidungen – Schließweg je Befund",
        check="--check",
        fix="--schreiben",
        # 21.11.2026 (ZWEITE Runde): Die Probe stand auf dem Wortlaut einer
        # bestimmten Befundzahl („**293 offene Befunde"). Sobald eine
        # redaktionelle Entscheidung einen Befund schließt – hier: sieben
        # Heizöl-Folgeentscheidungen – ändert sich die Zahl, und die
        # Sabotage-Probe findet ihren Suchtext nicht mehr. Ergebnis: „Sabotage
        # hat nichts geändert (Probe taugt nicht)" – ein roter Test, der nicht
        # die Drift-Erkennung prüft, sondern nur den Kalender.
        #
        # Die Probe zielt deshalb auf die Tabellenzeile, die es in JEDER
        # Fassung gibt: `| Offene Befunde | 286 |` bleibt als Struktur stabil,
        # auch wenn 286 eine andere Zahl wird. Sabotiert wird die Zellentrennung
        # – daran muss die Drift-Erkennung scheitern, unabhängig vom Bestand.
        probe=("| Offene Befunde |", "| Offene Befunde  |"),
    ),
    # ==================================================================
    #  02.12.2026 – die KLASSE statt des Einzelfalls.
    #
    #  Der Regression-Job war am 01./02.12. rot, weil zwei Ableitungen
    #  ihrer Quelle hinterherliefen:
    #    * `data/lcp_images.json` – der Deploy erzeugt es aus dem finalen
    #      Live-Bestand (`lcp_image_optimizer.py --fix`), aber der
    #      Content-Bot veröffentlicht danach weiter. Ein Artikel, der
    #      zwischen Deploy und Testlauf dazukommt, steht im Manifest des
    #      Deploys, nicht im Text des Artikels: der Test verglich
    #      gespeicherten Stand gegen frisch abgeleiteten und wurde rot.
    #    * `F4-ENTSCHEIDUNGSVORLAGE.md` – wurde nur im Nachtlauf der
    #      Faktenfrische geschrieben, nicht im Commit-Pfad, der die
    #      Befundlage ändert.
    #  Beide sind exakt derselbe Fehler wie `fachpruefung_register.yaml`
    #  am 09.11.: eine Ableitung als Handarbeit. Deshalb stehen sie hier
    #  und nicht als Sonderfall im Workflow – der Nachzug im Deploy
    #  (`abgeleitete_register.py --fix`) zieht sie ab jetzt im SELBEN
    #  Commit nach, der ihre Quelle ändert.
    # ==================================================================
    Register(
        pfad="data/lcp_images.json",
        skript="scripts/lcp_image_optimizer.py",
        modul="lcp_image_optimizer",
        zweck="LCP-Preload-Manifest des finalen Live-Bestands (Cover eager)",
        check="--check",
        fix="--fix",
        # Probe auf das Strategie-Feld: in jeder Fassung vorhanden und
        # unabhängig vom Artikelbestand stabil.
        probe=('"preloadFormat": "avif"', '"preloadFormat": "webp"'),
    ),
    Register(
        pfad="F4-ENTSCHEIDUNGSVORLAGE.md",
        skript="scripts/f4_entscheidungsvorlage.py",
        modul="f4_entscheidungsvorlage",
        zweck="Entscheidungsvorlage der offenen Fachbefunde (F4) mit "
              "fertigem Schließbefehl je Befund",
        check="--check",
        fix="",
        # Probe auf den Statusvertrag des Dokuments („VORSCHLAG"), der in
        # JEDER Fassung steht – nicht auf eine Befundzahl, die von
        # redaktionellen Entscheidungen abhängt (dieselbe Lehre wie bei der
        # Befund-Akte).
        probe=("**Status: VORSCHLAG", "**Status: ENTSCHIEDEN"),
    ),
)


def _inhalt(pfad: Path) -> bytes | None:
    """Bytes einer Ableitung – None, wenn sie (noch) nicht existiert."""
    try:
        return pfad.read_bytes()
    except OSError:
        return None


def _lauf(skript: str, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(ROOT / skript), *args],
        capture_output=True, text=True, check=False, cwd=str(ROOT),
    )


def _abweichung(erwartet: str, ist: str) -> List[str]:
    """Nennt die abweichenden Zeilen – eine Zahl allein hilft niemandem."""
    e, i = erwartet.splitlines(), ist.splitlines()
    zeilen: List[str] = []
    for nr in range(max(len(e), len(i))):
        links = e[nr] if nr < len(e) else "∅"
        rechts = i[nr] if nr < len(i) else "∅"
        if links != rechts:
            zeilen.append(f"Zeile {nr + 1}: erwartet {links[:110]!r} · gefunden {rechts[:110]!r}")
    return zeilen


def pruefen(register: Register) -> Tuple[bool, str]:
    """Delegiert an den Schreiber: SEIN `--check` ist die Wahrheit."""
    erg = _lauf(register.skript, register.check)
    text = (erg.stdout or erg.stderr or "").strip()
    return erg.returncode == 0, text


def nachziehen(register: Register) -> str:
    args = (register.fix,) if register.fix else ()
    erg = _lauf(register.skript, *args)
    return (erg.stdout or erg.stderr or "").strip()


def bericht() -> int:
    for register in REGISTER:
        ok, text = pruefen(register)
        print(f"{'✅' if ok else '🛑'} {register.pfad} – {register.zweck}")
        if text:
            print(f"   {text}")
    return 0


def nachzug() -> int:
    """Zieht ALLE Register nach und meldet die berührten Pfade.

    Für den Push-Trichter (`scripts/git_sync.sh`), damit die Regel nicht an
    der Disziplin einzelner Workflows hängt: Jede Ableitung folgt ihrer
    Quelle, egal welcher Bot die Quelle gerade geändert hat. Meldet genau
    die Pfade, die sich wirklich geändert haben – dieselbe Bauart wie
    `abbildungen_ableiten.py --nachzug` (`ÄNDERUNG <pfad>`), damit der
    Aufrufer exakt diese Pfade stagen kann.

    Heiler, kein Gate: Exit 0, auch wenn ein Schreiber scheitert. Was offen
    bleibt, meldet `--check` (und damit der Test) hart.
    """
    for register in REGISTER:
        ziel = ROOT / register.pfad
        # Vorher/Nachher am INHALT messen, nicht am Index: `git diff` gegen
        # HEAD meldete sonst jeden noch nicht committeten Stand als Änderung
        # – und der Aufrufer stagt eine Datei, die er selbst nicht geändert
        # hat (ein Folge-Commit ohne eigenen Grund).
        vorher = _inhalt(ziel)
        try:
            ausgabe = nachziehen(register)
        except Exception as exc:  # noqa: BLE001 – ein Schreiber darf den Push nicht kippen
            print(f"⚠ {register.pfad}: Nachzug nicht möglich ({exc})")
            continue
        for zeile in ausgabe.splitlines()[:2]:
            if zeile.strip():
                print(f"  · {register.pfad}: {zeile.strip()}")
        if _inhalt(ziel) != vorher:
            print(f"ÄNDERUNG {register.pfad}")
    return 0


def selftest() -> int:
    """Sabotage-Schutz: Das Verzeichnis muss stimmen UND Drift erkennbar sein."""
    fehler: List[str] = []

    if not REGISTER:
        fehler.append("leeres Verzeichnis – dann prüft der Wächter nichts")
    if len({r.pfad for r in REGISTER}) != len(REGISTER):
        fehler.append("doppelter Register-Pfad im Verzeichnis")

    for register in REGISTER:
        if not (ROOT / register.skript).is_file():
            fehler.append(f"{register.skript}: Schreiber fehlt")
            continue
        if not (ROOT / register.pfad).is_file():
            fehler.append(f"{register.pfad}: Register fehlt (nicht erzeugt?)")
        try:
            modul = importlib.import_module(register.modul)
        except Exception as exc:  # noqa: BLE001 – jeder Importfehler ist ein Befund
            fehler.append(f"{register.modul}: nicht importierbar ({exc})")
            continue
        if hasattr(modul, "render") and hasattr(modul, "collect"):
            erwartet = modul.render(modul.collect())
        elif hasattr(modul, "build"):
            erwartet = modul.build()
        elif hasattr(modul, "projektion"):
            # Befund-Akte (21.11.2026): Die Wahrheit ist die Projektion aus
            # Queue + Entscheidungen, nicht der Markdown-Text allein. Gewählt
            # wird der dokumentierte Stichtag, damit die Probe nicht vom
            # Kalender abhängt (ein neuer Tag ist keine fachliche Änderung).
            # `projektion()` liefert (Markdown, Zustand) – die Probe zielt auf
            # den MARKDOWN-Text, denn dessen Bytes werden committet.
            import datetime as _dt
            import json as _json
            _zustand_datei = ROOT / "data" / "faktenfrische_befunde_state.json"
            stichtag = _json.loads(
                _zustand_datei.read_text(encoding="utf-8"))["stichtag"]
            erwartet, _zustand = modul.projektion(_dt.date.fromisoformat(stichtag))
        else:
            fehler.append(f"{register.modul}: render/collect bzw. build fehlen – "
                          "der Nachzug wäre blind")
            continue
        # Drift-Erkennung selbst beweisen: zwei Fassungen, ein Unterschied.
        # Die Probe muss auf DAS ARTEFAKT passen (YAML-Text vs. Markdown).
        if not isinstance(erwartet, str):
            import json as _json
            erwartet = _json.dumps(erwartet, ensure_ascii=False, sort_keys=True)
        suchtext, ersatz = register.probe
        getampert = erwartet.replace(suchtext, ersatz, 1)
        if getampert == erwartet:
            fehler.append(f"{register.modul}: Sabotage hat nichts geändert (Probe taugt nicht)")
        elif not _abweichung(erwartet, getampert):
            fehler.append(f"{register.modul}: Drift wird nicht erkannt")
        elif _abweichung(erwartet, erwartet):
            fehler.append(f"{register.modul}: identische Fassungen gelten als Drift")

    if fehler:
        for f in fehler:
            print(f"✗ {f}")
        return 1
    print(f"✓ abgeleitete Register – {len(REGISTER)} Eintrag/Einträge, "
          "Schreiber vorhanden, Drift-Erkennung geprüft")
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="Abgeleitete Register prüfen und nachziehen "
                    "(Ableitung folgt ihrer Quelle, im selben Commit).")
    modus = ap.add_mutually_exclusive_group()
    modus.add_argument("--check", action="store_true",
                       help="Exit 1, wenn ein Register veraltet ist")
    modus.add_argument("--fix", action="store_true",
                       help="Register deterministisch neu erzeugen")
    modus.add_argument("--selftest", action="store_true",
                       help="Sabotage-Schutz für CI")
    modus.add_argument("--push-only", action="store_true",
                       help="Nachzug vor dem Push (git_sync.sh): meldet "
                            "ÄNDERUNG <pfad> für alles, was nachgezogen wurde")
    args = ap.parse_args(argv)

    if args.selftest:
        return selftest()

    if args.push_only:
        return nachzug()

    if args.fix:
        for register in REGISTER:
            print(nachziehen(register))
        ok = all(pruefen(register)[0] for register in REGISTER)
        if not ok:
            print("::error title=Abgeleitete Register::Nach dem Nachzug ist ein "
                  "Register weiterhin veraltet – der Schreiber ist defekt.")
            return 1
        print(f"✅ {len(REGISTER)} abgeleitete(s) Register nachgezogen und geprüft")
        return 0

    if args.check:
        veraltet = [(register, text) for register in REGISTER
                    for ok, text in [pruefen(register)] if not ok]
        for register, text in veraltet:
            print(f"::error title=Abgeleitete Register::{register.pfad} ist "
                  f"veraltet – python3 {register.skript}%0A{text.replace('%', '%25')}")
        if veraltet:
            return 1
        print(f"✅ Abgeleitete Register aktuell ({len(REGISTER)} geprüft)")
        return 0

    return bericht()


if __name__ == "__main__":
    sys.exit(main())
