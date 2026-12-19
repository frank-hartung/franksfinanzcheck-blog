#!/usr/bin/env python3
"""Gegenprobe zum Belegmanifest (docs/KI-TRANSPARENZ-ABNAHME.md §5.2).

Ein Manifest ist nur so gut wie seine Bindung: Es verweist auf Dateien mit
SHA-256 und behauptet eine UTC-Reihenfolge. Dieses Werkzeug prüft genau das –
rein mechanisch und ohne die Inhalte zu bewerten:

  · Pflichtfelder und Enumerationen (Rolle, Kanal, Frist-ID),
  · Existenz, Größe (≤ 900.000 Bytes) und SHA-256 jeder referenzierten Datei,
  · Zeitstempel im UTC-Format und die Reihenfolge Live-Abnahme → Freigabe,
  · GitHub-Login der Freigabe und Bindung des Bündel-Hashes.

Es prüft **nicht**, ob die Inhalte der Nachweise stimmen – ein Hash beweist die
Datei, nicht die Behauptung darin (§5.1). Ein grüner Lauf heißt daher nur:
„das Manifest ist konsistent", nicht „die Freigabe ist erteilt".

Exit-Codes: 0 = konsistent, 1 = Befund, 2 = Manifest nicht lesbar oder Werkzeug-
fehler.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ki_frist_freigabe import buendel_sha256  # noqa: E402

MAX_BELEG_BYTES = 900_000
ROLE = {"betreiber", "anbieter", "beides"}
KANÄLE = {"seite", "feed", "tonspur", "bild", "pinterest", "schema", "llms"}
FRIST_ID = "ki-vo-kennzeichnung-bestand"


@dataclass
class Zeile:
    code: str
    titel: str
    ok: bool
    detail: str = ""


def _sha(pfad: Path) -> str | None:
    try:
        return hashlib.sha256(pfad.read_bytes()).hexdigest()
    except OSError:
        return None


def _pruefe_datei(basis: Path, rel: str, code: str, titel: str,
                  zeilen: list[Zeile]) -> bool:
    pfad = (basis / rel).resolve()
    if not pfad.is_file():
        zeilen.append(Zeile(code, titel, False, f"Datei fehlt: {rel}"))
        return False
    groesse = pfad.stat().st_size
    if groesse > MAX_BELEG_BYTES:
        zeilen.append(Zeile(code, titel, False,
                            f"{rel}: {groesse} Bytes > {MAX_BELEG_BYTES}"))
        return False
    return True


def _pruefe_hash(basis: Path, nachweis: dict | None, code: str, titel: str,
                 zeilen: list[Zeile]) -> None:
    if not isinstance(nachweis, dict):
        zeilen.append(Zeile(code, titel, False, "nachweis-Block fehlt"))
        return
    rel = str(nachweis.get("datei") or "").strip()
    digest = str(nachweis.get("sha256") or "").strip().lower()
    if not rel or not re.fullmatch(r"[0-9a-f]{64}", digest):
        zeilen.append(Zeile(code, titel, False,
                            "datei oder SHA-256 fehlt/ungültig"))
        return
    if not _pruefe_datei(basis, rel, code, titel, zeilen):
        return
    tatsaechlich = _sha((basis / rel).resolve())
    if tatsaechlich != digest:
        zeilen.append(Zeile(code, titel, False,
                            f"{rel}: SHA-256 stimmt nicht"))
    else:
        zeilen.append(Zeile(code, titel, True,
                            f"{rel} · {tatsaechlich[:12]}…"))


def _utc(wert, code: str, titel: str, zeilen: list[Zeile]) -> dt.datetime | None:
    text = str(wert or "").strip()
    m = re.fullmatch(r"(\d{4}-\d{2}-\d{2})T(\d{2}:\d{2}:\d{2})Z", text)
    if not m:
        zeilen.append(Zeile(code, titel, False,
                            f"kein UTC-Zeitstempel: {text!r}"))
        return None
    try:
        return dt.datetime.fromisoformat(f"{m.group(1)}T{m.group(2)}+00:00")
    except ValueError:
        zeilen.append(Zeile(code, titel, False, f"ungültiger Zeitstempel: {text}"))
        return None


def pruefen(pfad: Path, basis: Path | None = None) -> tuple[list[Zeile], dict | None]:
    basis = (basis or Path.cwd()).resolve()
    zeilen: list[Zeile] = []
    if not pfad.is_file():
        zeilen.append(Zeile("manifest", "Manifest lesbar", False,
                            f"{pfad} fehlt"))
        return zeilen, None
    try:
        daten = json.loads(pfad.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        zeilen.append(Zeile("manifest", "Manifest lesbar", False,
                            f"{type(exc).__name__}: {exc}"))
        return zeilen, None
    if not isinstance(daten, dict):
        zeilen.append(Zeile("manifest", "Manifest ist Objekt", False,
                            "JSON-Wurzel ist kein Objekt"))
        return zeilen, None

    # 1) Frist und Form
    zeilen.append(Zeile("frist_id", "Frist-ID", daten.get("frist_id") == FRIST_ID,
                        f"erwartet {FRIST_ID!r}, gefunden "
                        f"{daten.get('frist_id')!r}"))
    systeme = daten.get("systeme")
    if not isinstance(systeme, list) or not systeme:
        zeilen.append(Zeile("systeme", "Systeme vollständig aufgeführt", False,
                            "leere oder fehlende Liste"))
    else:
        zeilen.append(Zeile("systeme", "Systeme vollständig aufgeführt", True,
                            f"{len(systeme)} Einträge"))
    for index, system in enumerate(systeme or [], start=1):
        if not isinstance(system, dict):
            zeilen.append(Zeile("systeme", f"System {index}", False,
                                "Eintrag ist kein Objekt"))
            continue
        rolle = str(system.get("rolle") or "")
        ok = (str(system.get("name") or "").strip()
              and str(system.get("version") or "").strip()
              and str(system.get("anbieter") or "").strip()
              and rolle in ROLE)
        zeilen.append(Zeile("systeme", f"System {index}: Pflichtfelder und Rolle",
                            ok, f"Rolle={rolle or '–'}"))
        _pruefe_hash(basis, system.get("nachweis"),
                     "systeme", f"System {index}: Anbieter-Nachweis", zeilen)

    # 2) Bildinventar und Registerprüfung
    for feld, titel in (("bildinventar", "Bildinventar"),
                        ("registerpruefung", "Registerprüfung")):
        block = daten.get(feld)
        if isinstance(block, dict) and block.get("datei") and block.get("sha256"):
            _pruefe_hash(basis, block, feld, titel, zeilen)
        else:
            zeilen.append(Zeile(feld, titel, False,
                                "datei oder sha256 fehlt"))

    # 3) Deployment
    deploy = daten.get("deploy")
    if isinstance(deploy, dict):
        run_id = deploy.get("run_id")
        deployment_id = deploy.get("deployment_id")
        head = str(deploy.get("head_sha") or "")
        ok = (isinstance(run_id, int) and run_id > 0
              and isinstance(deployment_id, int) and deployment_id > 0
              and re.fullmatch(r"[0-9a-f]{40}", head) is not None)
        zeilen.append(Zeile("deploy", "Deployment-Run und Revision", ok,
                            f"run_id={run_id}, deployment_id={deployment_id}, "
                            f"head_sha={head[:12]}…"))
    else:
        zeilen.append(Zeile("deploy", "Deployment-Run und Revision", False,
                            "deploy-Block fehlt"))

    # 4) Live-Abnahme
    live = daten.get("live_abnahme")
    if isinstance(live, dict):
        zeit = _utc(live.get("zeitpunkt"), "live", "Live-Abnahme-Zeitpunkt", zeilen)
        kanaele = {str(k).lower() for k in (live.get("kanaele") or [])}
        fehlend = {"seite", "feed"} - kanaele
        ok = (live.get("pruefer") not in (None, "") and not fehlend
              and str(live.get("url") or "").startswith("https://"))
        zeilen.append(Zeile("live", "Live-Abnahme vollständig dokumentiert", ok,
                            f"Prüfer={live.get('pruefer') or '–'}, "
                            f"Kanäle={sorted(kanaele) or '–'}, "
                            f"fehlend={sorted(fehlend) or '–'}"))
        _pruefe_hash(basis, live.get("nachweis"), "live",
                     "Live-Abnahme-Nachweis", zeilen)
    else:
        zeilen.append(Zeile("live", "Live-Abnahme dokumentiert", False,
                            "live_abnahme-Block fehlt"))

    # 5) Betreiberfreigabe und Bündel-Hash
    freigabe = daten.get("betreiberfreigabe")
    freigabe_zeit = None
    if isinstance(freigabe, dict):
        freigabe_zeit = _utc(freigabe.get("zeitpunkt"), "freigabe",
                             "Freigabe-Zeitpunkt", zeilen)
        login = str(freigabe.get("github_login") or "")
        name = str(freigabe.get("name") or "").strip()
        bundle = str(freigabe.get("buendel_sha256") or "").strip().lower()
        erwartet = buendel_sha256(daten)
        ok = (bool(name) and login == "frank-hartung"
              and bundle == erwartet)
        zeilen.append(Zeile("freigabe", "Freigabe an Bündel gebunden", ok,
                            f"Login={login}, Name={name or '–'}, "
                            f"Hash={bundle[:12] + ('…' if bundle else '')}, "
                            f"erwartet={erwartet[:12]}…"))
        _pruefe_hash(basis, freigabe.get("nachweis"), "freigabe",
                     "Freigabe-Nachweis", zeilen)
    else:
        zeilen.append(Zeile("freigabe", "Betreiberfreigabe vorhanden", False,
                            "betreiberfreigabe-Block fehlt"))

    # 6) Reihenfolge: Live-Abnahme vor Freigabe
    if live and isinstance(live, dict):
        live_zeit = _utc(live.get("zeitpunkt"), "live", "Live-Abnahme-Zeitpunkt",
                         zeilen)
        if live_zeit and freigabe_zeit and live_zeit >= freigabe_zeit:
            zeilen.append(Zeile("reihenfolge",
                                "Reihenfolge Deploy → Live → Freigabe",
                                False,
                                f"Live-Abnahme {live_zeit.isoformat()} liegt "
                                f"nicht vor der Freigabe "
                                f"{freigabe_zeit.isoformat()}"))
        elif live_zeit and freigabe_zeit:
            zeilen.append(Zeile("reihenfolge",
                                "Reihenfolge Deploy → Live → Freigabe", True,
                                f"Live {live_zeit.isoformat()} → Freigabe "
                                f"{freigabe_zeit.isoformat()}"))
    return zeilen, daten


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("manifest", nargs="?", default="docs/ki-vo-abschluss/abschluss.json")
    parser.add_argument("--basis", default=".", help="Repository-Wurzel")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--selbsttest", action="store_true")
    args = parser.parse_args(argv)
    if args.selbsttest:
        return selbsttest()

    zeilen, daten = pruefen(Path(args.manifest), Path(args.basis))
    offen = [z for z in zeilen if not z.ok]
    if args.json:
        print(json.dumps({"manifest": args.manifest,
                          "konsistent": not offen,
                          "pruefungen": [{"code": z.code, "titel": z.titel,
                                          "ok": z.ok, "detail": z.detail}
                                         for z in zeilen]},
                         ensure_ascii=False, indent=2))
    else:
        for z in zeilen:
            markierung = "✅" if z.ok else "❌"
            print(f"{markierung} {z.titel}: {z.detail}")
        print(f"\n{len(offen)} Befund(e).")
    if daten is not None and not offen:
        print(f"\nBündel-SHA-256 (ohne Freigabeblock): {buendel_sha256(daten)}")
    return 2 if daten is None else (1 if offen else 0)


def selbsttest() -> int:
    """Jede Invariante muss an einer künstlichen Fassung anschlagen."""
    import tempfile

    fehler: list[str] = []

    def manifest(bundle_hash: str, live_zeit: str, freigabe_zeit: str,
                 systeme: list | None = None) -> dict:
        return {
            "frist_id": FRIST_ID,
            "systeme": systeme or [{
                "name": "Groq API", "version": "unbekannt", "anbieter": "Groq Cloud",
                "rolle": "anbieter", "inverkehrgebracht_am": "unbekannt",
                "nachweis": {"datei": "anbieter.md", "sha256": "0" * 64},
            }],
            "bildinventar": {"datei": "bilder.md", "sha256": "0" * 64},
            "registerpruefung": {"datei": "register.md", "sha256": "0" * 64},
            "deploy": {"run_id": 1, "deployment_id": 1, "head_sha": "a" * 40},
            "live_abnahme": {
                "zeitpunkt": live_zeit, "pruefer": "Name",
                "url": "https://franksfinanzcheck.de/",
                "kanaele": ["seite", "feed", "tonspur", "bild", "pinterest"],
                "nachweis": {"datei": "live.md", "sha256": "0" * 64},
            },
            "betreiberfreigabe": {
                "zeitpunkt": freigabe_zeit, "name": "Name",
                "github_login": "frank-hartung",
                "buendel_sha256": bundle_hash,
                "nachweis": {"datei": "freigabe.md", "sha256": "0" * 64},
            },
        }

    with tempfile.TemporaryDirectory() as tmp:
        basis = Path(tmp)
        (basis / "anbieter.md").write_text("a", encoding="utf-8")
        (basis / "bilder.md").write_text("b", encoding="utf-8")
        (basis / "register.md").write_text("r", encoding="utf-8")
        (basis / "live.md").write_text("l", encoding="utf-8")
        (basis / "freigabe.md").write_text("f", encoding="utf-8")
        pfad = basis / "abschluss.json"

        gut = manifest("0" * 64, "2026-12-15T12:00:00Z", "2026-12-15T13:00:00Z")
        pfad.write_text(json.dumps(gut), encoding="utf-8")
        zeilen, _ = pruefen(pfad, basis)
        # alle Dateien existieren, aber die Hashes sind absichtlich falsch
        if all(z.ok for z in zeilen):
            fehler.append("falsche Hashes werden nicht beanstandet")

        # korrekte Hashes, korrekte Reihenfolge -> konsistent
        for nachweis in (gut["systeme"][0]["nachweis"],
                         gut["bildinventar"], gut["registerpruefung"],
                         gut["live_abnahme"]["nachweis"],
                         gut["betreiberfreigabe"]["nachweis"]):
            nachweis["sha256"] = hashlib.sha256(
                (basis / nachweis["datei"]).read_bytes()).hexdigest()
        gut["betreiberfreigabe"]["buendel_sha256"] = buendel_sha256(gut)
        pfad.write_text(json.dumps(gut), encoding="utf-8")
        zeilen, _ = pruefen(pfad, basis)
        if [z for z in zeilen if not z.ok]:
            fehler.append("konsistentes Manifest meldet Befund: "
                          + "; ".join(z.detail for z in zeilen if not z.ok))

        # Zeitstempel vertauscht
        vertauscht = manifest(gut["betreiberfreigabe"]["buendel_sha256"],
                              "2026-12-15T14:00:00Z", "2026-12-15T13:00:00Z")
        pfad.write_text(json.dumps(vertauscht), encoding="utf-8")
        zeilen, _ = pruefen(pfad, basis)
        if not any(z.code == "reihenfolge" and not z.ok for z in zeilen):
            fehler.append("vertauschte Zeitstempel werden nicht beanstandet")

        # falscher GitHub-Login
        falsch = manifest(gut["betreiberfreigabe"]["buendel_sha256"],
                          "2026-12-15T12:00:00Z", "2026-12-15T13:00:00Z")
        falsch["betreiberfreigabe"]["github_login"] = "fremd"
        pfad.write_text(json.dumps(falsch), encoding="utf-8")
        zeilen, _ = pruefen(pfad, basis)
        if not any(z.code == "freigabe" and not z.ok for z in zeilen):
            fehler.append("fremder GitHub-Login wird nicht beanstandet")

        # fehlende Datei
        pfad.write_text(json.dumps(gut), encoding="utf-8")
        (basis / "live.md").unlink()
        zeilen, _ = pruefen(pfad, basis)
        if not any(z.code == "live" and not z.ok for z in zeilen):
            fehler.append("fehlende Nachweisdatei wird nicht beanstandet")

        # unlesbares Manifest
        pfad.write_text("{ kein json", encoding="utf-8")
        zeilen, _ = pruefen(pfad, basis)
        if not zeilen or zeilen[0].ok:
            fehler.append("unlesbares Manifest meldet keinen Fehler")

    if fehler:
        for text in fehler:
            print(f"❌ Selbsttest: {text}")
        return 2
    print("✅ Manifest-Gegenprobe: Pflichtfelder, Rollen, Dateihashes, "
          "Größenlimit, UTC-Reihenfolge und Bündelbindung prüfbar.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
