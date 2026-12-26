#!/usr/bin/env python3
"""KI-Angebotsprotokoll – wer hat wann welchen Text/Ton geliefert (#1028).

Die KI-VO-Frage „Wer ist Anbieter des Systems, das diese Ausgabe erzeugt
hat?" lässt sich nicht aus einem Modellnamen in einer Config beantworten.
Sie lässt sich nur beantworten, wenn man festhält, *welcher* Anbieter bei
*welchem* Lauf tatsächlich geantwortet hat. Genau diese Aufzeichnung fehlt
im Bestand: `data/ki_redaktion.yaml` und `data/ki_transportweg.yaml`
beschreiben mögliche Ketten, `scripts/llm_client.py` liefert eine Fallback-
Kette – aber nirgends steht pro Ausgabe, welcher Gliedpunkt gewonnen hat.

Dieses Modul schreibt genau das, und nichts Vertrauliches:

  · Zeitstempel (UTC), Zweck, aufrufende Pipeline,
  · Anbieter und Modell,
  · SHA-256 von Prompt und Antwort (nur Hashes, keine Inhalte),
  · Zeichenlängen und Laufzeit.

Bewusst **kein** Prompt-Text, **keine** Antwortkopie, **keine**
personenbezogenen Rohdaten: Der Nachweis soll belegen, *wer* geliefert hat,
nicht *was* gesagt wurde. Eine Ausgabe, die einen Hash plus Länge enthält,
ist für einen Anbieter nicht rückrechenbar.

Schreibfehler dürfen eine Generierung nie abbrechen (ein Logging-Problem ist
kein Grund, einen Artikel nicht erscheinen zu lassen). Sie werden laut auf
stderr gemeldet; die Wache darunter macht daraus einen sichtbaren Befund,
weil ein stummes Protokoll genau die Behauptung erzeugt, die es nicht
belegen kann.

Bewusst **kein** Eintrag für einen fehlgeschlagenen Aufruf: Dieses Protokoll
beantwortet „wer hat geliefert", nicht „wer wurde versucht". Ein Versuch ohne
Antwort ist kein Anbieterergebnis und als solcher ausgewiesen nichts – er
würde die Datei mit Zeilen füllen, die niemand lesen kann. Die Fallback-Kette
bleibt über `chat_kette()` sichtbar (Rückgabe `(text, provider)`), ein Ausfall
zeigt der Log mit Zeitstempel und Fehlerart.

Aufruf (als Bibliothek):

    from ki_angebotsprotokoll import protokolliere
    protokolliere(zweck="text", provider="groq", modell="openai/gpt-oss-120b",
                  prompt=prompt, antwort=text)

CLI:

    python3 scripts/ki_angebotsprotokoll.py --gate     # Strukturprüfung
    python3 scripts/ki_angebotsprotokoll.py --auswertung
    python3 scripts/ki_angebotsprotokoll.py --selftest
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
#: Standardpfad der echten Belegdatei.
PROTOKOLL = ROOT / "data" / "ki_angebotsprotokoll.jsonl"


def _ziel(pfad: Path | str | None = None) -> Path:
    """Zieldatei – die Umgebungsvariable wird bei JEDEM Aufruf gelesen.

    `KI_ANGEBOTSPROTOKOLL` trennt Tests und Probeläufe von der echten
    Belegdatei; sie ersetzt keinen Eintrag. Bis 24.12.2026 wurde sie nur beim
    Import ausgewertet. Hatte ein anderes Testmodul dieses Modul schon geladen,
    blieb die Umlenkung wirkungslos: Ein voller Suite-Lauf schrieb vier
    Testzeilen in die echte Datei. Zwei davon waren einmal identisch, und das
    Doppel-Verbot des Gates hielt damit den Deploy an (#1684).
    """
    if pfad:
        return Path(pfad)
    return Path(os.environ.get("KI_ANGEBOTSPROTOKOLL") or PROTOKOLL)

#: Zwecke sind ein geschlossenes Vokabular: Ein Eintrag, dessen Zweck niemand
#: einordnen kann, taugt als Nachweis nicht.
ZWECKE = ("text", "assistent", "transkription", "bild_alt_text", "sonstiges")

#: Erlaubte Felder. Alles andere – insbesondere ein Feld mit dem Antworttext –
#: ist ein Befund: Der Nachweis darf keine Inhalte duplizieren.
FELDER = (
    "ts_utc", "zweck", "aufrufer", "provider", "modell",
    "prompt_sha256", "prompt_zeichen", "antwort_sha256", "antwort_zeichen",
    "dauer_ms", "kette",
)

#: Pflichtfelder. `kette` ist optional: Eine Einzelkette hat keinen Namen.
PFLICHT_FELDER = tuple(f for f in FELDER if f != "kette")

PROVIDER = ("groq", "nvidia", "cloudflare", "gemini", "elevenlabs", "edge", "piper")

_HEX64 = 64


class ProtokollFehler(ValueError):
    """Struktureller Befund im Protokoll (kein Laufzeitabbruch)."""


def _sha(text: str) -> str:
    return hashlib.sha256((text or "").encode("utf-8")).hexdigest()


def _eingabe(text) -> tuple[str, int]:
    """Hash und Länge der Eingabe.

    Für Text die UTF-8-Bytes; für Rohdaten (Transkription) die Audiodaten
    selbst. Beides ist ein Hash ohne Inhalt – aber nur der eine ist beim
    anderen Fall ein Hash über ein Audio-File statt über ein Transkript.
    """
    if isinstance(text, (bytes, bytearray)):
        daten = bytes(text)
        return hashlib.sha256(daten).hexdigest(), len(daten)
    wert = text or ""
    return _sha(wert), len(wert)


def _ts(jetzt: dt.datetime | None = None) -> str:
    moment = jetzt or dt.datetime.now(dt.timezone.utc)
    return moment.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def protokolliere(zweck: str, provider: str, modell: str, prompt: str,
                  antwort: str, *, dauer_ms: int = 0, kette: str | None = None,
                  aufrufer: str | None = None, pfad: Path | None = None,
                  jetzt: dt.datetime | None = None) -> bool:
    """Hängt einen Eintrag an. Kein Exception bei Schreibfehlern."""
    ziel = _ziel(pfad)
    prompt_hash, prompt_laenge = _eingabe(prompt)
    if isinstance(antwort, (bytes, bytearray)):
        antwort_hash = hashlib.sha256(bytes(antwort)).hexdigest()
        antwort_n = len(antwort)
    else:
        antwort_hash = _sha(antwort)
        antwort_n = len(antwort or "")
    eintrag = {
        "ts_utc": _ts(jetzt),
        "zweck": zweck,
        "aufrufer": aufrufer or "unbekannt",
        "provider": provider,
        "modell": modell,
        "prompt_sha256": prompt_hash,
        "prompt_zeichen": prompt_laenge,
        "antwort_sha256": antwort_hash,
        "antwort_zeichen": antwort_n,
        "dauer_ms": int(dauer_ms),
    }
    if kette:
        eintrag["kette"] = kette
    try:
        ziel.parent.mkdir(parents=True, exist_ok=True)
        with ziel.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(eintrag, ensure_ascii=False, sort_keys=True) + "\n")
        return True
    except OSError as exc:
        print(f"  ⚠ ki_angebotsprotokoll: Eintrag nicht geschrieben ({ziel}): "
              f"{type(exc).__name__}: {exc}", file=sys.stderr)
        return False


def eintraege(pfad: Path | None = None) -> list[dict]:
    ziel = _ziel(pfad)
    if not ziel.is_file():
        return []
    out = []
    for nummer, zeile in enumerate(ziel.read_text(encoding="utf-8").splitlines(), start=1):
        if not zeile.strip():
            continue
        try:
            eintrag = json.loads(zeile)
        except json.JSONDecodeError as exc:
            out.append({"_zeile": nummer, "_fehler": f"JSON nicht lesbar: {exc}"})
            continue
        if not isinstance(eintrag, dict):
            out.append({"_zeile": nummer, "_fehler": "Eintrag ist kein JSON-Objekt"})
            continue
        eintrag["_zeile"] = nummer
        out.append(eintrag)
    return out


def _einzelpruefung(eintrag: dict) -> list[str]:
    findings = []
    zeile = eintrag.get("_zeile")
    prefix = f"Zeile {zeile}: " if zeile else ""
    fehler = eintrag.get("_fehler")
    if fehler:
        return [f"{prefix}{fehler}"]
    fehlend = [f for f in PFLICHT_FELDER if f not in eintrag]
    if fehlend:
        findings.append(f"{prefix}fehlende Pflichtfelder: {', '.join(fehlend)}")
    fremd = sorted(set(eintrag) - set(FELDER) - {"_zeile"})
    if fremd:
        findings.append(f"{prefix}unbekannte Felder (Inhalte dürfen nicht "
                        f"dupliziert werden): {', '.join(fremd)}")
    if eintrag.get("zweck") not in ZWECKE:
        findings.append(f"{prefix}zweck '{eintrag.get('zweck')}' ist nicht in "
                        f"{', '.join(ZWECKE)}")
    if eintrag.get("provider") not in PROVIDER:
        findings.append(f"{prefix}provider '{eintrag.get('provider')}' ist kein "
                        "bekannter Anbieter")
    if not str(eintrag.get("modell") or "").strip():
        findings.append(f"{prefix}modell fehlt")
    for feld in ("prompt_sha256", "antwort_sha256"):
        wert = str(eintrag.get(feld) or "")
        if len(wert) != _HEX64 or set(wert) - set("0123456789abcdef"):
            findings.append(f"{prefix}{feld} ist kein SHA-256-Hash")
    for feld in ("prompt_zeichen", "antwort_zeichen", "dauer_ms"):
        wert = eintrag.get(feld)
        if not isinstance(wert, int) or isinstance(wert, bool) or wert < 0:
            findings.append(f"{prefix}{feld} muss eine nicht-negative Ganzzahl sein")
    zeit = str(eintrag.get("ts_utc") or "")
    try:
        moment = dt.datetime.fromisoformat(zeit.replace("Z", "+00:00"))
    except ValueError:
        findings.append(f"{prefix}ts_utc '{zeit}' ist kein UTC-Zeitstempel")
    else:
        if moment.tzinfo is None or moment.utcoffset() != dt.timedelta(0):
            findings.append(f"{prefix}ts_utc '{zeit}' ist nicht als UTC deklariert")
        elif moment > dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=1):
            findings.append(f"{prefix}ts_utc '{zeit}' liegt in der Zukunft")
    if isinstance(eintrag.get("kette"), str) and not eintrag["kette"].strip():
        findings.append(f"{prefix}kette ist leer")
    return findings


def _register_provider() -> set[str] | None:
    """Anbieter-Namen aus dem Systemregister, oder None, wenn es fehlt."""
    pfad = ROOT / "data" / "ki_systeme.yaml"
    if not pfad.is_file():
        return None
    try:
        import yaml  # noqa: PLC0415
        daten = yaml.safe_load(pfad.read_text(encoding="utf-8")) or {}
    except Exception:  # noqa: BLE001
        return None
    namen = set()
    for system in daten.get("systeme") or []:
        if not isinstance(system, dict):
            continue
        key = str(system.get("provider_key") or "").strip()
        if key:
            namen.add(key)
        else:
            # Ohne expliziten Schlüssel bleibt die Produktbezeichnung die
            # einzige Verbindung; sie wird bewusst nur als grober Hinweis
            # herangezogen, nie als Beweis.
            namen.add(_anbieter_slug(system.get("anbieter")))
            namen.add(_anbieter_slug(system.get("produkt")))
    return namen


def _anbieter_slug(wert) -> str:
    text = str(wert or "").lower()
    for teil in ("cloud", "groq", "nvidia", "gemini", "google", "elevenlabs",
                 "eleven labs", "microsoft", "edge", "piper", "openai"):
        if teil in text:
            return teil.replace(" ", "-")
    return ""


def pruefe(pfad: Path | None = None) -> tuple[list[dict], dict]:
    """(funde, kennzahlen). Strukturfehler sind Befunde, keine Ausnahme."""
    ziel = _ziel(pfad)
    eintrag_liste = eintraege(ziel)
    funde = []
    for eintrag in eintrag_liste:
        for text in _einzelpruefung(eintrag):
            funde.append({"regel": "RP", "text": text, "datei": str(ziel)})
    gesehen = set()
    for eintrag in eintrag_liste:
        if eintrag.get("_fehler"):
            continue
        schluessel = (eintrag.get("ts_utc"), eintrag.get("provider"),
                      eintrag.get("prompt_sha256"), eintrag.get("antwort_sha256"))
        if schluessel in gesehen:
            funde.append({"regel": "RP", "text": f"Zeile {eintrag.get('_zeile')}: "
                                                "doppelter Eintrag", "datei": str(ziel)})
        gesehen.add(schluessel)
    protokoll = [e for e in eintrag_liste if not e.get("_fehler")]
    # Ein Anbieter, der im Protokoll auftaucht, muss im Systemregister
    # stehen. Sonst wäre ein Lauf nicht einer erfassten Rolle (Betreiber oder
    # Anbieter) zuzuordnen – die Inventur nach §1 wäre unvollständig, ohne dass
    # es ein Gate dafür gäbe. Fehlt das Register, ist das kein Befund dieses
    # Werkzeugs (es prüft das Protokoll, nicht die Inventur).
    register_provider = _register_provider()
    for eintrag in protokoll:
        anbieter = str(eintrag.get("provider"))
        if register_provider and anbieter not in register_provider:
            funde.append({"regel": "RP2", "text": f"Zeile {eintrag.get('_zeile')}: "
                         f"Anbieter '{anbieter}' steht nicht im Systemregister", "datei": str(ziel)})
    nach_provider: dict[str, int] = {}
    nach_zweck: dict[str, int] = {}
    for eintrag in protokoll:
        nach_provider[str(eintrag.get("provider"))] = nach_provider.get(str(eintrag.get("provider")), 0) + 1
        nach_zweck[str(eintrag.get("zweck"))] = nach_zweck.get(str(eintrag.get("zweck")), 0) + 1
    zeiten = sorted(e["ts_utc"] for e in protokoll if e.get("ts_utc"))
    kennzahlen = {
        "pfad": str(ziel),
        "vorhanden": ziel.is_file(),
        "eintraege": len(protokoll),
        "zeilen": len(eintrag_liste),
        "fehlerzeilen": sum(1 for e in eintrag_liste if e.get("_fehler")),
        "nach_provider": dict(sorted(nach_provider.items())),
        "nach_zweck": dict(sorted(nach_zweck.items())),
        "erste": zeiten[0] if zeiten else None,
        "letzte": zeiten[-1] if zeiten else None,
    }
    return funde, kennzahlen


def zusammenfassung(kennzahlen: dict) -> str:
    if not kennzahlen.get("vorhanden"):
        return ("Kein KI-Angebotsprotokoll unter data/ki_angebotsprotokoll.jsonl. "
                "Bis der erste Eintrag geschrieben ist, belegt nichts, welcher "
                "Anbieter geliefert hat – die Registerauskunft bleibt offen.")
    if kennzahlen.get("eintraege") == 0:
        return "Protokoll vorhanden, aber ohne Einträge."
    zeilen = [
        f"KI-Angebotsprotokoll: {kennzahlen['eintraege']} Eintrag/Einträge "
        f"({kennzahlen.get('fehlerzeilen', 0)} nicht lesbar), "
        f"{kennzahlen.get('erste')} → {kennzahlen.get('letzte')}"
    ]
    if kennzahlen.get("nach_provider"):
        zeilen.append("Anbieter: " + ", ".join(
            f"{name} {anzahl}" for name, anzahl in kennzahlen["nach_provider"].items()))
    if kennzahlen.get("nach_zweck"):
        zeilen.append("Zwecke: " + ", ".join(
            f"{name} {anzahl}" for name, anzahl in kennzahlen["nach_zweck"].items()))
    zeilen.append("Nur Hashes und Längen – keine Inhalte, keine personenbezogenen Daten.")
    return "\n".join(zeilen)


def snapshot(pfad: Path | None, ziel: Path) -> int:
    """Kopiert das Protokoll als Beleg – nur, wenn es sauber ist.

    Ein Beleg darf keine ungeklärte Zeile enthalten: Wird ein Archiv erstellt,
    dessen Inhalt das Gate beanstandet, steht danach ein Ordner, der wie ein
    Nachweis aussieht und keinen beweist. Deshalb wird zuerst geprüft und bei
    einem Befund gar nicht kopiert. Eine bestehende Zieldatei wird nicht
    überschrieben – ein Beleg wird angehängt oder behalten, nie ersetzt.
    """
    funde, kennzahlen = pruefe(pfad)
    if funde:
        print(f"❌ Kein Beleg: {len(funde)} Befund(e) im Protokoll – "
              f"das Archiv würde einen ungeklärten Stand sichern.", file=sys.stderr)
        for fund in funde:
            print(f"   • {fund['text']}", file=sys.stderr)
        return 1
    if not kennzahlen.get("vorhanden"):
        print("❌ Kein Protokoll vorhanden – ein leerer Beleg belegt nichts.",
              file=sys.stderr)
        return 1
    quelle = _ziel(pfad)
    if ziel.exists():
        print(f"❌ {ziel} existiert bereits. Ein Beleg wird nicht ersetzt.",
              file=sys.stderr)
        return 1
    try:
        ziel.parent.mkdir(parents=True, exist_ok=True)
        daten = quelle.read_bytes()
        ziel.write_bytes(daten)
    except OSError as exc:
        print(f"❌ Beleg nicht geschrieben: {type(exc).__name__}: {exc}",
              file=sys.stderr)
        return 1
    digest = hashlib.sha256(daten).hexdigest()
    print(f"✅ Beleg geschrieben: {ziel}")
    print(f"   SHA-256: {digest}")
    print(f"   Größe: {len(daten)} Bytes · {kennzahlen['eintraege']} Eintrag/Einträge")
    print(f"   Zeitraum: {kennzahlen.get('erste')} → {kennzahlen.get('letzte')}")
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gate", action="store_true", help="Exit 1 bei Strukturfehler")
    parser.add_argument("--auswertung", action="store_true", help="Zusammenfassung je Anbieter und Zweck")
    parser.add_argument("--json", action="store_true", help="Maschinenlesbare Zusammenfassung")
    parser.add_argument("--selftest", action="store_true")
    parser.add_argument("--pfad", default=None, help="Alternativer Protokollpfad (Test)")
    parser.add_argument("--snapshot", metavar="ZIEL",
                        help="Kopiert das Protokoll als Beleg nach ZIEL (nur ohne Befund)")
    args = parser.parse_args(argv)
    if args.selftest:
        return selbsttest()

    pfad = Path(args.pfad) if args.pfad else None
    if args.snapshot:
        return snapshot(pfad, Path(args.snapshot))
    if args.gate:
        funde, kennzahlen = pruefe(pfad)
        for fund in funde:
            print(f"❌ {fund['text']}")
        if funde:
            return 1
        print(zusammenfassung(kennzahlen))
        return 0
    if args.auswertung:
        funde, kennzahlen = pruefe(pfad)
        if args.json:
            print(json.dumps({"kennzahlen": kennzahlen, "funde": funde},
                             ensure_ascii=False, indent=2, default=str))
        else:
            print(zusammenfassung(kennzahlen))
            for fund in funde:
                print(f"⚠ {fund['text']}")
        return 0
    print(zusammenfassung(pruefe(pfad)[1]))
    return 0


def selbsttest() -> int:
    """Jede Strukturregel muss an einer bewusst kaputten Zeile anschlagen."""
    fehler: list[str] = []
    with tempfile.TemporaryDirectory() as tmp:
        pfad = Path(tmp) / "protokoll.jsonl"

        def schreibe(eintrag) -> None:
            pfad.write_text(json.dumps(eintrag, ensure_ascii=False) + "\n", encoding="utf-8")

        gueltig = {
            "ts_utc": "2026-12-15T12:00:00Z", "zweck": "text", "aufrufer": "claude_writer",
            "provider": "groq", "modell": "openai/gpt-oss-120b",
            "prompt_sha256": _sha("prompt"), "prompt_zeichen": 7,
            "antwort_sha256": _sha("antwort"), "antwort_zeichen": 7, "dauer_ms": 1200,
        }
        schreibe(gueltig)
        funde, kz = pruefe(pfad)
        if funde:
            fehler.append(f"gültiger Eintrag meldet Befund: {[f['text'] for f in funde]}")
        if kz["eintraege"] != 1:
            fehler.append("gültiger Eintrag nicht gezählt")
        if kz["nach_provider"].get("groq") != 1 or kz["nach_zweck"].get("text") != 1:
            fehler.append("Auswertung je Anbieter/Zweck falsch")

        # Inhalt darf nicht dupliziert werden.
        schreibe(dict(gueltig, antwort="Der ganze Artikel steht hier."))
        funde, _ = pruefe(pfad)
        if not any("unbekannte Felder" in f["text"] for f in funde):
            fehler.append("Antworttext im Protokoll wird nicht beanstandet")

        # Falscher Anbieter / Platzhalter-Zweck.
        schreibe(dict(gueltig, provider="openai-web", zweck="kurz"))
        funde, _ = pruefe(pfad)
        if not any("kein bekannter Anbieter" in f["text"] for f in funde):
            fehler.append("unbekannter Anbieter wird nicht beanstandet")
        if not any("zweck" in f["text"] for f in funde):
            fehler.append("unbekannter Zweck wird nicht beanstandet")

        # Doppelter Eintrag.
        pfad.write_text(json.dumps(gueltig) + "\n" + json.dumps(gueltig) + "\n",
                        encoding="utf-8")
        funde, _ = pruefe(pfad)
        if not any("doppelter Eintrag" in f["text"] for f in funde):
            fehler.append("doppelter Eintrag wird nicht beanstandet")

        # Zeitstempel ohne Zeitzone / in der Zukunft.
        pfad.write_text(json.dumps(dict(gueltig, ts_utc="2026-12-15T12:00:00")) + "\n",
                        encoding="utf-8")
        funde, _ = pruefe(pfad)
        if not any("nicht als UTC" in f["text"] for f in funde):
            fehler.append("Zeitstempel ohne UTC wird nicht beanstandet")

        # Schreibfehler darf nicht werfen (Ziel unter einer Datei, nicht im
        # Verzeichnis – ein erfundener Pfad könnte als root angelegt werden).
        blocker = Path(tmp) / "blocker.txt"
        blocker.write_text("x", encoding="utf-8")
        if protokolliere("text", "groq", "m", "p", "a", pfad=blocker / "sub" / "p.jsonl"):
            fehler.append("Schreiben unter einer Datei meldet Erfolg")
        if protokolliere("text", "groq", "m", "p", "a", pfad=pfad) is not True:
            fehler.append("gültiger Eintrag wird nicht geschrieben")

    if fehler:
        for text in fehler:
            print(f"❌ Selbsttest: {text}")
        return 2
    print("✅ KI-Angebotsprotokoll: Struktur-, Anbieter-, Inhalts- und "
          "Zeitregeln prüfbar.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
