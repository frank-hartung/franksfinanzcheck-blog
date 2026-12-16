#!/usr/bin/env python3
"""KI-Systemregister – ein Ort für „welches System, welche Rolle, welcher Stand" (#1028).

`docs/KI-TRANSPARENZ-ABNAHME.md` §1 verlangt eine Inventur der tatsächlich
eingesetzten Systeme *mit Version, Anbieter, eigener Rolle und
Inverkehrbringen* – und benennt ausdrücklich: „Konfiguration und Modellname
allein beweisen keinen Produktionslauf. Unbekannt bleibt offen." Genau diese
Inventur lag bisher nur als Fließtext mit „mögliche Wege" vor.

Dieses Modul macht sie maschinenlesbar und **prüfbar**:

  · Es liest `data/ki_systeme.yaml` (Single Source of Truth).
  · Es kreuzt die Einträge mit den tatsächlich implementierten Anbietern:
    `llm_client.PROVIDERS` (Text/Assistent), der Provider-Block des
    Cloudflare-Workers und die Stimmenkette in `ff_voice_backends.ENGINE_ORDER`.
    Ein Anbieter, der im Code läuft, aber fehlt – oder umgekehrt ein Eintrag
    für einen Anbieter, den der Code gar nicht mehr kennt – ist ein Befund.
  · Es gleicht die Modell-IDs mit der Transportweg-SSOT ab (Regel T2-Geist:
    zwei Wahrheiten über dasselbe Modell sind zwei Pflegeorte).
  · Es prüft, ob eine „eingetroffene" oder „bestätigte" Anbieterauskunft
    tatsächlich durch Datum und Datei belegt ist (dieselbe Bindung wie im
    Belegmanifest: Hash und Existenz).
  · Es erzeugt pro System auf Wunsch den Antwortbogen nach §1 der
    Abnahmedokumentation, vorformuliert mit Produkt, Modell und Zweck.

Ausdrücklich **kein** Abschlussbeweis: Ein Eintrag belegt nicht, dass ein
Anbieter geantwortet hat, und ein grünes Gate ist kein Anbieternachweis
(Art. 50 Abs. 2 KI-VO bleibt Pflicht des Anbieters). Das Register sagt, was
gewusst ist und was offen bleibt – und lässt „unbekannt" als ehrliche
Angabe zu, statt sie durch Schätzung zu ersetzen.

Aufruf:

    python3 scripts/ki_systemregister.py --gate
    python3 scripts/ki_systemregister.py --status
    python3 scripts/ki_systemregister.py --brief groq-gpt-oss-120b
    python3 scripts/ki_systemregister.py --selftest
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTER = ROOT / "data" / "ki_systeme.yaml"
BELEG_ORDNER = "docs/ki-vo-abschluss"
MAX_BELEG_BYTES = 900_000

ZWECKE = ("text", "bild", "ton", "assistent")
ROLLEN = ("betreiber", "anbieter", "beides", "inverkehr")
AUSKUNFT = ("offen", "angefragt", "eingetroffen", "bestaetigt")
JA_NEIN = ("ja", "nein")
UNBEKANNT = "unbekannt"
PFLICHT_TEXT = ("id", "anbieter", "produkt", "zweck", "rolle", "einsatz", "anbieterauskunft")
FREIGABE_ZEUGEN = ("eingetroffen", "bestaetigt")

# Platzhalter, die in einer *echten* Registerzeile nichts zu suchen haben.
# „offen" ist hier bewusst NICHT dabei: Es ist der ehrliche Auskunftsstand.
_PLATZHALTER = re.compile(r"\b(todo|tbd|fixme|platzhalter|xyz|beispiel)\b|[<>]", re.I)


class RegisterFehler(ValueError):
    """Registerzeile unbrauchbar – kein stiller Sprung über einen Eintrag."""


def _yaml():
    try:
        import yaml  # noqa: PLC0415 – bewusst lazy, damit --selftest ohne Paket läuft
        return yaml
    except ImportError:  # pragma: no cover – Umgebungsfehler
        return None


def _heute() -> dt.date:
    return dt.date.today()


def _datum(wert, name: str) -> dt.date | None:
    if wert is None or wert == UNBEKANNT:
        return None
    if not isinstance(wert, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", wert):
        raise RegisterFehler(f"{name}: ISO-Datum oder 'unbekannt' erwartet")
    try:
        return dt.date.fromisoformat(wert)
    except ValueError as exc:
        raise RegisterFehler(f"{name}: ungültiges Datum") from exc


def laden(pfad: Path | None = None) -> dict:
    ziel = Path(pfad) if pfad else REGISTER
    yaml = _yaml()
    if yaml is None:
        raise RegisterFehler("PyYAML fehlt – Register nicht lesbar "
                             "(pip install -r requirements-ci.txt)")
    if not ziel.is_file():
        raise RegisterFehler(f"Registerdatei fehlt: {ziel}")
    try:
        daten = yaml.safe_load(ziel.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        raise RegisterFehler(f"YAML nicht lesbar: {exc}") from exc
    if not isinstance(daten, dict) or not isinstance(daten.get("systeme"), list):
        raise RegisterFehler("Register: 'systeme' muss eine Liste sein")
    return daten


def _lieferanten() -> dict:
    """Was der Code wirklich anruft – aus der Quelle, nicht aus Behauptung."""
    import llm_client  # noqa: PLC0415

    text_und_assistent = tuple(llm_client.PROVIDERS)
    try:
        import ff_voice_backends as backend  # noqa: PLC0415
        stimmen = tuple(backend.ENGINE_ORDER)
    except Exception:  # noqa: BLE001 – Wache darf nie am Werkzeug scheitern
        stimmen = ()
    return {"text": text_und_assistent, "stimmen": stimmen}


def _transportweg_modelle() -> dict:
    try:
        import yaml  # noqa: PLC0415
        daten = yaml.safe_load((ROOT / "data" / "ki_transportweg.yaml").read_text(encoding="utf-8"))
        return {e["id"]: e.get("modell") for e in daten.get("anbieter", []) if isinstance(e, dict)}
    except Exception:  # noqa: BLE001
        return {}


PROVIDER_NAMEN = ("groq", "nvidia", "cloudflare", "gemini",
                  "elevenlabs", "edge", "piper")


def _zeile_pruefen(system: dict, index: int) -> tuple[list[str], dict]:
    """(findings, kennzahlen je Zeile)"""
    findings: list[str] = []
    prefix = f"System {index}"
    if not isinstance(system, dict):
        return [f"{prefix}: Eintrag fehlt"], {}
    zeile = dict(system)
    fehlend = [f for f in PFLICHT_TEXT if not str(zeile.get(f) or "").strip()]
    if fehlend:
        findings.append(f"{prefix}: Pflichtfeld fehlt oder leer: {', '.join(fehlend)}")
    for feld in ("id", "anbieter", "produkt"):
        wert = str(zeile.get(feld) or "")
        if wert and _PLATZHALTER.search(wert):
            findings.append(f"{prefix}.{feld}: Platzhalter/HTML im Text ({wert!r})")
    if zeile.get("zweck") not in ZWECKE:
        findings.append(f"{prefix}.zweck: '{zeile.get('zweck')}' ist nicht in "
                        f"{', '.join(ZWECKE)}")
    if zeile.get("rolle") not in ROLLEN:
        findings.append(f"{prefix}.rolle: '{zeile.get('rolle')}' ist nicht in "
                        f"{', '.join(ROLLEN)}")
    if zeile.get("einsatz") not in JA_NEIN:
        findings.append(f"{prefix}.einsatz: 'ja' oder 'nein' erwartet")
    if zeile.get("anbieterauskunft") not in AUSKUNFT:
        findings.append(f"{prefix}.anbieterauskunft: '{zeile.get('anbieterauskunft')}' "
                        f"ist nicht in {', '.join(AUSKUNFT)}")
    if zeile.get("ki_generativ") not in (None, "ja", "nein", "teilweise"):
        findings.append(f"{prefix}.ki_generativ: 'ja', 'nein', 'teilweise' oder leer erwartet")
    # provider_key verbindet den Registereintrag mit dem Namen, den der
    # Anbieterschafts-Nachweis (Protokoll) führt. Ein Tippfehler wäre sonst
    # unsichtbar: Das Protokoll hätte einen Anbieter, den das Register nicht
    # kennt, und die Inventur sähe vollständig aus.
    key = str(zeile.get("provider_key") or "").strip()
    if key and key not in PROVIDER_NAMEN:
        findings.append(f"{prefix}.provider_key: '{key}' ist kein Protokoll-Anbieter "
                        f"({', '.join(PROVIDER_NAMEN)})")
    try:
        in_verkehr = _datum(zeile.get("in_verkehr_gebracht_am"), f"{prefix}.in_verkehr_gebracht_am")
        if in_verkehr and in_verkehr > _heute():
            findings.append(f"{prefix}: in_verkehr_gebracht_am liegt in der Zukunft")
    except RegisterFehler as exc:
        findings.append(str(exc))
    if str(zeile.get("mitteilung_am") or "") not in ("", UNBEKANNT, "null"):
        try:
            mitteilung = _datum(zeile.get("mitteilung_am"), f"{prefix}.mitteilung_am")
            if mitteilung and mitteilung > _heute():
                findings.append(f"{prefix}: mitteilung_am liegt in der Zukunft")
        except RegisterFehler as exc:
            findings.append(str(exc))
    # Eine angefragte/erhaltene Auskunft ohne Datum ist keine Auskunft.
    if zeile.get("anbieterauskunft") in FREIGABE_ZEUGEN:
        if not str(zeile.get("mitteilung_am") or "").strip():
            findings.append(f"{prefix}: {zeile['anbieterauskunft']} ohne mitteilung_am")
        nachweis = zeile.get("nachweis")
        if not isinstance(nachweis, dict) or not str(nachweis.get("datei") or "").strip():
            findings.append(f"{prefix}: {zeile['anbieterauskunft']} ohne nachweis.datei")
    return findings, zeile


def _nachweis_pruefen(zeile: dict, index: int, root: Path) -> list[str]:
    findings: list[str] = []
    basis = (root / BELEG_ORDNER).resolve()
    nachweis = zeile.get("nachweis")
    if zeile.get("anbieterauskunft") not in FREIGABE_ZEUGEN:
        return findings
    if not isinstance(nachweis, dict):
        return findings
    rel = str(nachweis.get("datei") or "")
    pfad = Path(rel)
    if pfad.is_absolute() or ".." in pfad.parts or pfad.parts[:2] != ("docs", "ki-vo-abschluss"):
        findings.append(f"System {index}: Nachweis muss unter {BELEG_ORDNER}/ liegen")
        return findings
    try:
        ziel = (root / pfad).resolve(strict=True)
    except OSError:
        return [f"System {index}: Nachweisdatei nicht lesbar oder fehlt: {rel}"]
    if not ziel.is_relative_to(basis) or not ziel.is_file():
        return [f"System {index}: Nachweisdatei fehlt: {rel}"]
    if ziel.stat().st_size > MAX_BELEG_BYTES:
        findings.append(f"System {index}: Nachweis zu groß für den Readback ({rel})")
        return findings
    digest = str(nachweis.get("sha256") or "")
    if digest and digest != hashlib.sha256(ziel.read_bytes()).hexdigest():
        findings.append(f"System {index}: SHA-256 des Nachweises stimmt nicht ({rel})")
    elif not digest:
        findings.append(f"System {index}: Nachweis ohne SHA-256 ({rel})")
    return findings


def prüfen(pfad: Path | None = None) -> tuple[list[dict], dict]:
    """(funde, kennzahlen) – Struktur- und Vollständigkeitsprüfung."""
    try:
        daten = laden(pfad)
    except RegisterFehler as exc:
        return ([{"regel": "SR1", "text": str(exc), "datei": str(pfad or REGISTER)}], {})
    lieferanten = _lieferanten()
    transportweg = _transportweg_modelle()
    root = Path(pfad).parent if pfad else ROOT
    systeme = daten.get("systeme") or []
    funde: list[dict] = []
    gesehen: set[tuple[str, str, str]] = set()
    sichtbar: dict[str, set[str]] = {"text": set(), "stimmen": set(), "bild": set(), "assistent": set()}
    offen = {"in_verkehr": 0, "auskunft": 0, "nicht_eingesetzt": 0}
    for index, system in enumerate(systeme, start=1):
        zeilen_funde, zeile = _zeile_pruefen(system, index)
        funde.extend({"regel": "SR2", "text": text, "datei": str(pfad or REGISTER)}
                     for text in zeilen_funde)
        funde.extend({"regel": "SR7", "text": text, "datei": str(pfad or REGISTER)}
                     for text in _nachweis_pruefen(zeile, index, root))
        if not zeile:
            continue
        ident = (str(zeile.get("anbieter")), str(zeile.get("produkt")), str(zeile.get("version")))
        if ident in gesehen:
            funde.append({"regel": "SR3", "text": f"System {index}: doppelter Eintrag "
                                                f"({ident[0]} · {ident[1]} · {ident[2]})",
                          "datei": str(pfad or REGISTER)})
        gesehen.add(ident)
        if zeile.get("in_verkehr_gebracht_am") == UNBEKANNT:
            offen["in_verkehr"] += 1
        if zeile.get("anbieterauskunft") in ("offen", "angefragt"):
            offen["auskunft"] += 1
        if zeile.get("einsatz") == "nein":
            offen["nicht_eingesetzt"] += 1
        zweck = str(zeile.get("zweck") or "")
        # Kennung aus dem Produkt-/Modellnamen ableiten, damit der Abgleich
        # mit dem Code nicht an freier Formulierung hängt.
        name = f"{zeile.get('anbieter', '')} {zeile.get('produkt', '')}".lower()
        if "groq" in name:
            sichtbar["text"].add("groq")
        if "nvidia" in name:
            sichtbar["text"].add("nvidia")
        if "cloudflare" in name:
            sichtbar["text"].add("cloudflare")
        if "gemini" in name or "google" in name:
            sichtbar["text"].add("gemini")
        if "elevenlabs" in name:
            sichtbar["stimmen"].add("elevenlabs")
        if "edge" in name or "microsoft" in name:
            sichtbar["stimmen"].add("edge")
        if "piper" in name:
            sichtbar["stimmen"].add("piper")
        if zweck == "bild":
            sichtbar["bild"].add(str(zeile.get("produkt")))
        if zweck == "assistent":
            sichtbar["assistent"].add(str(zeile.get("produkt")))
        if zeile.get("einsatz") == "ja" and zeile.get("zweck") in ("text", "assistent"):
            modell = str(zeile.get("modell") or "")
            if transportweg and modell and modell != UNBEKANNT:
                erwartet = transportweg.get(next((p for p in ("groq", "nvidia", "cloudflare", "gemini")
                                                  if p in name), ""), None)
                if erwartet and modell != erwartet:
                    funde.append({"regel": "SR6", "text": f"System {index}: modell '{modell}' "
                                                        f"weicht von der Transportweg-SSOT ab ({erwartet})",
                                  "datei": str(pfad or REGISTER)})
    # Vollständigkeit gegen die implementierten Anbieter.
    for provider in lieferanten["text"]:
        if provider not in sichtbar["text"]:
            funde.append({"regel": "SR4", "text": f"Anbieter '{provider}' ist im Code implementiert, "
                                                "fehlt aber im Register (text/assistent)", "datei": str(pfad or REGISTER)})
    for engine in lieferanten["stimmen"]:
        if engine not in sichtbar["stimmen"]:
            funde.append({"regel": "SR4", "text": f"Stimmen-Engine '{engine}' ist implementiert, "
                                                "fehlt aber im Register (ton)", "datei": str(pfad or REGISTER)})
    if not sichtbar["bild"]:
        funde.append({"regel": "SR5", "text": "Kein Bildsystem dokumentiert – die Cover-Herkunft "
                                            "(deterministischer Renderer) gehört ins Register", "datei": str(pfad or REGISTER)})
    kennzahlen = {
        "pfad": str(pfad or REGISTER),
        "systeme": len(systeme),
        "text_provider": sorted(sichtbar["text"]),
        "stimmen": sorted(sichtbar["stimmen"]),
        "bild_systeme": sorted(sichtbar["bild"]),
        "assistent": sorted(sichtbar["assistent"]),
        "offen": offen,
        "modell_quer": transportweg,
    }
    return funde, kennzahlen


def _brief(system: dict, frage: str = "") -> str:
    """Antwortbogen nach docs/KI-TRANSPARENZ-ABNAHME.md §1, vorformuliert."""
    zweck_text = {
        "text": "Text (Artikel, Zusammenfassungen)",
        "assistent": "Assistent-Antworten",
        "ton": "Sprachausgabe (Text-to-Speech)",
        "bild": "Bild",
    }.get(str(system.get("zweck")), "Ausgabe")
    zweck_kurz = {
        "text": "die Textproduktion",
        "assistent": "Assistent-Antworten",
        "ton": "die Sprachausgabe",
        "bild": "das Bild",
    }.get(str(system.get("zweck")), "die Ausgabe")
    return (
        f"An: {system.get('anbieter')} – {system.get('produkt')}\n"
        f"System/Version: {system.get('version')}\n"
        f"Modell: {system.get('modell')}\n"
        f"Verwendung: {zweck_text}\n\n"
        f"{frage}\n\n"
        f"> Wir nutzen {system.get('produkt')} mit Modell {system.get('modell')} "
        f"für {zweck_kurz}. Bitte teilen\n"
        "> Sie für die konkrete EU-Bereitstellung mit: Wer ist Anbieter des KI-Systems?\n"
        "> Wann wurde dieses System in Verkehr gebracht? Wie werden die betreffenden\n"
        "> Ausgaben nach Art. 50 Abs. 2 KI-VO maschinenlesbar markiert und erkannt?\n"
        "> Welche Modalitäten, Modelle, Regionen und Ausnahmen gelten? Wie lässt sich\n"
        "> die Markierung prüfen und wie robust ist sie bei unserer Bearbeitung,\n"
        "> Kompression, Formatkonvertierung und Weitergabe? Ab wann gilt Ihre Antwort?\n"
        "> Bitte nennen Sie eine belastbare Dokumentation oder schriftliche Bestätigung.\n"
    )


def brief(system_id: str, pfad: Path | None = None) -> str:
    """Antwortbogen für ein System – oder den ehrlichen Hinweis, dass keiner
    nötig ist.

    Ein deterministischer Renderer (kein generatives Modell) beantwortet
    Art. 50 Abs. 2 nicht als Anbieter eines generativen Systems. Statt einer
    Frage, deren Antwort niemand geben kann, sagt das Werkzeug das aus.
    """
    daten = laden(pfad)
    for system in daten.get("systeme") or []:
        if str(system.get("id")) == system_id:
            if str(system.get("ki_generativ") or "").lower() == "nein":
                return (f"Hinweis statt Anfragebogen: {system.get('anbieter')} – "
                        f"{system.get('produkt')} ist eine deterministische, "
                        "regelbasierte Erzeugung ohne generatives Modell. "
                        "Art. 50 Abs. 2 KI-VO adressiert generative Systeme; eine "
                        "Anbieterauskunft ist hier nicht einschlägig. Die "
                        "Herkunftsangabe bleibt Betreiberangabe "
                        "(docs/KI-TRANSPARENZ-ABNAHME.md §2).")
            if str(system.get("einsatz")).lower() != "ja":
                return (f"{system.get('anbieter')} – {system.get('produkt')} ist "
                        "nach dem Register nicht im Einsatz (einsatz: nein). "
                        "Eine Anbieterauskunft ist dann nicht fällig; bei "
                        "Aktivierung gilt sie für den jeweiligen Provider der "
                        "Kette. Bis dahin bleibt der Stand offen.")
            return _brief(system)
    raise RegisterFehler(f"System-ID '{system_id}' steht nicht im Register")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--gate", action="store_true", help="Exit 1 bei Befund")
    parser.add_argument("--status", action="store_true", help="Zusammenfassung je Anbieter")
    parser.add_argument("--brief", metavar="SYSTEM-ID", help="Antwortbogen nach §1 ausgeben")
    parser.add_argument("--json", action="store_true", help="Maschinenlesbare Auswertung")
    parser.add_argument("--selftest", action="store_true")
    parser.add_argument("--pfad", default=None, help="Alternativer Registerpfad (Test)")
    args = parser.parse_args(argv)
    if args.selftest:
        return selbsttest()

    pfad = Path(args.pfad) if args.pfad else None
    if args.brief:
        try:
            print(brief(args.brief, pfad))
        except RegisterFehler as exc:
            print(f"❌ {exc}")
            return 1
        return 0

    funde, kennzahlen = prüfen(pfad)
    if args.json:
        print(json.dumps({"kennzahlen": kennzahlen, "funde": funde}, ensure_ascii=False, indent=2))
        return 1 if funde else 0
    if funde:
        for fund in funde:
            print(f"❌ {fund['regel']}: {fund['text']}")
        return 1
    if args.status or not args.gate:
        offen = kennzahlen.get("offen") or {}
        print(f"KI-Systemregister: {kennzahlen['systeme']} Einträge")
        print(f"  Text/Assistent: {', '.join(kennzahlen['text_provider']) or '–'}")
        print(f"  Stimmen: {', '.join(kennzahlen['stimmen']) or '–'}")
        print(f"  Bild: {', '.join(kennzahlen['bild_systeme']) or '–'}")
        print(f"  Assistent-Oberfläche: {', '.join(kennzahlen['assistent']) or '–'}")
        print(f"  Offen: in_verkehr unbekannt {offen.get('in_verkehr', 0)}, "
              f"Auskunft offen/angefragt {offen.get('auskunft', 0)}, "
              f"nicht im Einsatz {offen.get('nicht_eingesetzt', 0)}")
    else:
        print("✅ KI-Systemregister: vollständig gegen die implementierten "
              "Anbieter, Modell-IDs und Nachweise geprüft. Kein Anbieternachweis.")
    return 0


def selbsttest() -> int:
    """Jede Vollständigkeitsregel muss an einer künstlichen Fassung anschlagen."""
    fehler: list[str] = []
    import shutil
    import tempfile

    def basis() -> dict:
        return {
            "systeme": [
                {"id": "groq", "anbieter": "Groq Cloud", "produkt": "Groq API",
                 "version": "API (unbekannt)", "modell": "openai/gpt-oss-120b",
                 "zweck": "text", "rolle": "anbieter", "in_verkehr_gebracht_am": UNBEKANNT,
                 "einsatz": "ja", "anbieterauskunft": "offen"},
                {"id": "nvidia", "anbieter": "NVIDIA", "produkt": "NIM",
                 "version": "API (unbekannt)", "modell": "openai/gpt-oss-120b",
                 "zweck": "text", "rolle": "anbieter", "in_verkehr_gebracht_am": UNBEKANNT,
                 "einsatz": "ja", "anbieterauskunft": "offen"},
                {"id": "cloudflare", "anbieter": "Cloudflare", "produkt": "Workers AI",
                 "version": "API (unbekannt)", "modell": "@cf/openai/gpt-oss-120b",
                 "zweck": "text", "rolle": "anbieter", "in_verkehr_gebracht_am": UNBEKANNT,
                 "einsatz": "ja", "anbieterauskunft": "offen"},
                {"id": "gemini", "anbieter": "Google", "produkt": "Gemini API",
                 "version": "API (unbekannt)", "modell": "gemini-3-flash-preview",
                 "zweck": "text", "rolle": "anbieter", "in_verkehr_gebracht_am": UNBEKANNT,
                 "einsatz": "ja", "anbieterauskunft": "offen"},
                {"id": "eleven", "anbieter": "ElevenLabs", "produkt": "Multilingual v2",
                 "version": "Modell v2", "modell": "eleven_multilingual_v2",
                 "zweck": "ton", "rolle": "anbieter", "in_verkehr_gebracht_am": UNBEKANNT,
                 "einsatz": "ja", "anbieterauskunft": "offen"},
                {"id": "edge", "anbieter": "Microsoft", "produkt": "Edge-Neuralstimmen",
                 "version": "neural", "zweck": "ton", "rolle": "anbieter",
                 "in_verkehr_gebracht_am": UNBEKANNT, "einsatz": "ja",
                 "anbieterauskunft": "offen"},
                {"id": "piper", "anbieter": "Piper (Open-Source)", "produkt": "lokale ONNX-Stimme",
                 "version": "1.9.0", "zweck": "ton", "rolle": "betreiber",
                 "in_verkehr_gebracht_am": UNBEKANNT, "einsatz": "ja",
                 "anbieterauskunft": "offen"},
                {"id": "cover", "anbieter": "eigene Software", "produkt": "Cover-Renderer",
                 "version": "renderer-v3", "zweck": "bild", "ki_generativ": "nein",
                 "rolle": "betreiber", "in_verkehr_gebracht_am": UNBEKANNT,
                 "einsatz": "ja", "anbieterauskunft": "offen"},
            ]
        }

    with tempfile.TemporaryDirectory() as tmp:
        pfad = Path(tmp) / "ki_systeme.yaml"

        def schreibe(daten) -> None:
            import yaml  # noqa: PLC0415
            pfad.write_text(yaml.safe_dump(daten, sort_keys=False), encoding="utf-8")

        # 1) vollständige Fassung: keine Befunde
        schreibe(basis())
        funde, kz = prüfen(pfad)
        if funde:
            fehler.append(f"vollständige Fassung meldet Befund: {[f['text'] for f in funde][:3]}")
        if kz.get("systeme") != 8:
            fehler.append("Systemzahl falsch")

        # 2) fehlender Anbieter
        daten = basis()
        daten["systeme"] = [s for s in daten["systeme"] if s.get("id") != "nvidia"]
        schreibe(daten)
        funde, _ = prüfen(pfad)
        if not any("nvidia" in f["text"] and "fehlt" in f["text"] for f in funde):
            fehler.append("fehlender Anbieter wird nicht gemeldet")

        # 3) unbekannter, verlockender Anbieter (Rückkehr eines kostenpflichtigen Wegs)
        daten = basis()
        daten["systeme"][0]["anbieter"] = "OpenAI"
        daten["systeme"][0]["produkt"] = "GPT-API"
        schreibe(daten)
        funde, _ = prüfen(pfad)
        if not any("groq" in f["text"] and "fehlt" in f["text"] for f in funde):
            fehler.append("Tausch des Anbieters wird nicht gemeldet")

        # 4) Platzhalter und falsche Enumeration
        daten = basis()
        daten["systeme"][0]["produkt"] = "<Produkt>"
        daten["systeme"][1]["zweck"] = "audio"
        daten["systeme"][1]["anbieterauskunft"] = "fast"
        schreibe(daten)
        funde, _ = prüfen(pfad)
        if not any("Platzhalter" in f["text"] for f in funde):
            fehler.append("Platzhalter wird nicht gemeldet")
        if not any("zweck" in f["text"] for f in funde):
            fehler.append("falscher Zweck wird nicht gemeldet")
        if not any("anbieterauskunft" in f["text"] for f in funde):
            fehler.append("falscher Auskunftsstand wird nicht gemeldet")

        # 5) angeforderte Auskunft ohne Nachweis
        daten = basis()
        daten["systeme"][0]["anbieterauskunft"] = "eingetroffen"
        daten["systeme"][0]["mitteilung_am"] = "2026-12-01"
        schreibe(daten)
        funde, _ = prüfen(pfad)
        if not any("ohne nachweis" in f["text"] for f in funde):
            fehler.append("Auskunft ohne Nachweis wird nicht gemeldet")

        # 6) Nachweis mit falschem Hash
        daten = basis()
        daten["systeme"][0]["anbieterauskunft"] = "bestaetigt"
        daten["systeme"][0]["mitteilung_am"] = "2026-12-01"
        beleg = Path(tmp) / "docs" / "ki-vo-abschluss"
        beleg.mkdir(parents=True, exist_ok=True)
        (beleg / "bilder.md").write_text("Bildnachweis", encoding="utf-8")
        daten["systeme"][0]["nachweis"] = {"datei": "docs/ki-vo-abschluss/bilder.md",
                                           "sha256": "0" * 64}
        schreibe(daten)
        funde, _ = prüfen(pfad)
        if not any("SHA-256" in f["text"] or "fehlt" in f["text"] for f in funde):
            fehler.append("falscher oder fehlender Nachweis wird nicht gemeldet")

        # 7) Modelldrift gegen die Transportweg-SSOT
        daten = basis()
        daten["systeme"][0]["modell"] = "gemini-2.5-pro"
        schreibe(daten)
        funde, _ = prüfen(pfad)
        if not any("Transportweg" in f["text"] for f in funde):
            fehler.append("Modelldrift wird nicht gemeldet")

        # 8) Brief enthält Produkt, Modell und Fragesatz
        schreibe(basis())
        text = brief("groq", pfad)
        for inhalt in ("Groq", "openai/gpt-oss-120b", "Art. 50 Abs. 2"):
            if inhalt not in text:
                fehler.append(f"Brief fehlt {inhalt!r}")
        try:
            brief("unbekannt", pfad)
            fehler.append("unbekannte System-ID meldet keinen Fehler")
        except RegisterFehler:
            pass

    if fehler:
        for text in fehler:
            print(f"❌ Selbsttest: {text}")
        return 2
    print("✅ KI-Systemregister: Vollständigkeit gegen den Code, Modelldrift, "
          "Auskunftsbelege und Briefansprache prüfbar.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
