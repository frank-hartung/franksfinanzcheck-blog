#!/usr/bin/env python3
"""security_txt_gate.py — RFC-9116-Wache für security.txt (Quelle, Spiegel, Frist).

Warum diese Wache existiert
---------------------------
Am 01.12.2026 zeigte Cloudflare weiterhin den Insight „Konfigurieren Sie das
Security.txt Ihrer Website" – obwohl `static/.well-known/security.txt` seit
dem 25.10.2026 live ausgeliefert wird (nach dem Dotfile-404 aus #750, siehe
LIVE-PROBEN-SECURITY-SW-SHA-2026-10-25.md). Zwei Lücken blieben offen:

  1. Der Alt-Pfad `/security.txt` lieferte 404. Scanner, die (noch) den
     Draft-Pfad abfragen, fanden dort nichts – die Datei war „da" und für
     einen Teil der Suchenden nicht auffindbar.
  2. Es gab keine Wache für den Lebenszyklus: RFC 9116 verlangt `Expires`,
     und ein abgelaufenes Datum macht die Datei wertlos, ohne dass es
     jemandem auffällt. Dazu kommt die Zwei-Wahrheiten-Gefahr: Cloudflares
     „Managed Security.txt" (Security → Settings) antwortet am Edge VOR dem
     Origin (cloudflare/edge-schutz.md, A7). Wer dort die Werte ändert und
     die Repo-Datei nicht, hat genau jene zweite Wahrheit, die dieses Haus
     sonst per Wache ausschließt.

Diese Wache hält deshalb drei Verträge:

  QUELLE   `static/.well-known/security.txt` ist RFC-9116-konform
           (Contact, Expires, Canonical …) und trägt ein Ablaufdatum in der
           Zukunft. Unter 60 Tagen Restlaufzeit wird sie rot – genug Vorlauf
           zum Erneuern (Frist `security-txt-erneuerung` erinnert ab 30
           Tagen, data/recht-fristen.yaml).
  SPIEGEL  `static/security.txt` ist eine byte-identische Kopie (Alt-Pfad
           für Scanner), und `data/recht-fristen.yaml` spiegelt das
           Ablaufdatum (`faellig_am` der Frist muss dem Expires-Datum
           entsprechen) – der Kalender darf die Datei nicht outen.
  LIVE     Die vier Auslieferungspfade (apex/www × .well-known/root) liefern
           HTTP 200 und semantisch dieselben Felder wie die Repo-Datei.
           Erwischt auch Drift des Cloudflare-Managed-Eintrags.

Bauarten
--------
  --selftest   prüft die Prüfung (Sabotage-Fälle, kein Netz)  → CI vor dem Lauf
  --offline    nur die Repo-Verträge QUELLE/SPIEGEL (schnell, kein Netz)
  (Vorgabe)    zusätzlich LIVE (Netz nötig)
  --md PFAD    Bericht zusätzlich anhängen (z. B. $GITHUB_STEP_SUMMARY)

Klassen (wie blog_header_gate.py – ungeprüft ist nicht sauber):

    OK          alle Verträge erfüllt                       → Exit 0
    TEILWEISE   Repo sauber, mindestens ein Live-Ziel nicht  → Exit 0
                erreichbar (ausdrücklich „nicht gemessen",
                nie „in Ordnung") – aber ein erreichbares
                Ziel mit Befund bleibt BEFUND.
    BEFUND      ein Vertrag ist gebrochen (Feld, Spiegel,    → Exit 1
                Frist, abgelaufen, Drift, HTTP≠200)
    STOERUNG    keine einzige Messung möglich oder die       → Exit 2
                Wache selbst findet ihre Grundlagen nicht
                (kein Befund, sondern eine nicht durch-
                geführte Prüfung)

Transiente Netzfehler heilt die Wache selbst (drei Versuche mit 2 s/8 s
Pause). Erst was danach noch unerreichbar ist, gilt als nicht gemessen.
"""

from __future__ import annotations

import argparse
import datetime as dt
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
QUELLE = REPO / "static" / ".well-known" / "security.txt"
SPIEGEL = REPO / "static" / "security.txt"
FRISTEN_YAML = REPO / "data" / "recht-fristen.yaml"
FRIST_ID = "security-txt-erneuerung"
CANONICAL = "https://franksfinanzcheck.de/.well-known/security.txt"

LIVE_ZIELE = (
    "https://franksfinanzcheck.de/.well-known/security.txt",
    "https://franksfinanzcheck.de/security.txt",
    "https://www.franksfinanzcheck.de/.well-known/security.txt",
    "https://www.franksfinanzcheck.de/security.txt",
)

KLASSEN = {"OK": 0, "TEILWEISE": 0, "BEFUND": 1, "STOERUNG": 2}

ABLAUF_BEFUND_TAGE = 60    # harte Grenze: ab hier ist Erneuern Pflicht
ABLAUF_HINWEIS_TAGE = 90   # weiche Grenze: Hinweis im Bericht
ABLAUF_MAX_TAGE = 400      # RFC 9116: „so kurz wie möglich" – >400 Tage ist zu lang

BEKANNTE_FELDER = {
    "contact", "expires", "encryption", "acknowledgments",
    "preferred-languages", "policy", "hiring", "canonical", "csaf",
}
# Felder, deren Wert zwingend eine https-URL ist (RFC 9116 §2.4).
HTTPS_FELDER = {
    "encryption", "acknowledgments", "policy", "hiring", "canonical", "csaf",
}
SPRACHCODE = re.compile(r"^[A-Za-z]{2,3}(-[A-Za-z0-9]{2,8})*$")

PAUSEN = (2.0, 8.0)
ZEITLIMIT = 15.0
BENUTZER = "franksfinanzcheck-security-txt-wache/1.0 (+https://franksfinanzcheck.de/)"


# ------------------------------------------------------------
#  Parsing und Normalisierung
# ------------------------------------------------------------
def parse(inhalt: str) -> tuple[dict[str, list[str]], list[str]]:
    """Zerlegt eine security.txt in Felder und Syntaxfehler.

    Kommentare (`#`) und Leerzeilen sind erlaubt; alles andere muss
    `Feld: Wert` sein. Feldnamen sind case-insensitiv (RFC 9116 §2.2).
    """
    felder: dict[str, list[str]] = {}
    fehler: list[str] = []
    for nr, roh in enumerate(inhalt.splitlines(), 1):
        zeile = roh.strip()
        if not zeile or zeile.startswith("#"):
            continue
        if ":" not in zeile:
            fehler.append(f"Zeile {nr}: weder Kommentar noch `Feld: Wert` – {zeile[:60]!r}")
            continue
        name, wert = zeile.split(":", 1)
        name = name.strip().lower()
        wert = wert.strip()
        if not name or " " in name or "\t" in name:
            fehler.append(f"Zeile {nr}: ungültiger Feldname – {name!r}")
            continue
        felder.setdefault(name, []).append(wert)
    return felder, fehler


def parse_zeit(wert: str) -> tuple[dt.datetime | None, bool]:
    """Liest ein Ablaufdatum. Liefert (Zeitpunkt, streng).

    `streng` meint RFC 3339 `date-time` mit Uhrzeit UND Zeitzone (so verlangt
    es RFC 9116 für `Expires`). Ein reines Datum wird – zum Vergleich – als
    00:00:00 UTC gelesen, gilt für die Quelle aber als Verstoß.
    """
    kandidat = wert.strip()
    if kandidat.endswith(("Z", "z")):
        kandidat = kandidat[:-1] + "+00:00"
    try:
        zeit = dt.datetime.fromisoformat(kandidat)
    except ValueError:
        return None, False
    streng = zeit.tzinfo is not None and "T" in wert
    if zeit.tzinfo is None:
        zeit = zeit.replace(tzinfo=dt.timezone.utc)
    return zeit, streng


def _norm_wert(name: str, wert: str) -> str:
    """Normalisiert einen Feldwert für den semantischen Vergleich.

    Reihenfolge (mehrere Contact-Zeilen), Datumsformat (`.000Z` gegen `Z`)
    und Leerzeichen in der Sprachenliste dürfen den Vergleich nicht spalten –
    nur echte Wertänderungen sollen als Drift auffallen.
    """
    wert = wert.strip()
    if name == "expires":
        zeit, _ = parse_zeit(wert)
        return zeit.astimezone(dt.timezone.utc).isoformat() if zeit else wert
    if name == "preferred-languages":
        teile = [t.strip().lower() for t in wert.split(",") if t.strip()]
        return ",".join(sorted(teile))
    return wert


def vergleichsform(felder: dict[str, list[str]]) -> dict[str, tuple[str, ...]]:
    return {n: tuple(sorted(_norm_wert(n, w) for w in ws)) for n, ws in felder.items()}


# ------------------------------------------------------------
#  Repo-Verträge: QUELLE und SPIEGEL (offline)
# ------------------------------------------------------------
def _anzeige(pfad: Path) -> str:
    """Pfad für Meldungen: repo-relativ, außerhalb des Repos nur der Name
    (der Selbsttest prüft mit Temp-Dateien)."""
    try:
        return str(pfad.relative_to(REPO))
    except ValueError:
        return pfad.name
def _faellig_aus_yaml(lader) -> dt.date | None:
    """`faellig_am` der Frist `security-txt-erneuerung` aus dem Kalender."""
    for frist in lader() or []:
        if frist.get("id") == FRIST_ID:
            try:
                return dt.date.fromisoformat(str(frist.get("faellig_am")))
            except ValueError:
                return None
    return None


def _standard_lader():
    try:
        import yaml
    except ImportError:
        raise RuntimeError(
            "PyYAML fehlt – ohne den Kalender-Check ist der Fristenspiegel "
            "ungeprüft. Installation: python3 -m pip install pyyaml") from None
    daten = yaml.safe_load(FRISTEN_YAML.read_text(encoding="utf-8")) or {}
    return daten.get("fristen") or []


def offline_pruefen(*, jetzt: dt.datetime | None = None,
                    quelle: Path = QUELLE, spiegel: Path = SPIEGEL,
                    lader=_standard_lader) -> dict:
    """Repo-Verträge QUELLE und SPIEGEL. Liefert {klasse, befunde, hinweise}."""
    jetzt = jetzt or dt.datetime.now(dt.timezone.utc)
    befunde: list[str] = []
    hinweise: list[str] = []

    if not quelle.is_file():
        befunde.append(f"Quelle fehlt: `{_anzeige(quelle)}` – ohne sie "
                       "gibt es keine security.txt zum Ausliefern.")
        return {"klasse": "BEFUND", "befunde": befunde, "hinweise": hinweise}

    inhalt = quelle.read_text(encoding="utf-8")
    felder, syntax = parse(inhalt)
    befunde.extend(syntax)

    # --- Contact (Pflicht, RFC 9116 §2.4.1) -----------------------------
    kontakte = felder.get("contact") or []
    if not kontakte:
        befunde.append("RFC 9116 verlangt mindestens ein `Contact:`-Feld – es fehlt.")
    for wert in kontakte:
        if not wert.startswith(("mailto:", "tel:", "https://")):
            befunde.append(f"`Contact: {wert}` weder `mailto:` noch `tel:` noch `https://`.")

    # --- Expires (Pflicht, genau einmal) --------------------------------
    ablauf = felder.get("expires") or []
    if len(ablauf) != 1:
        befunde.append(f"`Expires:` muss genau einmal stehen (gefunden: {len(ablauf)}).")
    else:
        zeit, streng = parse_zeit(ablauf[0])
        if zeit is None:
            befunde.append(f"`Expires: {ablauf[0]}` ist kein lesbares Datum (RFC 3339).")
        else:
            if not streng:
                befunde.append(f"`Expires: {ablauf[0]}` braucht Uhrzeit und Zeitzone "
                               "(RFC 3339 `date-time`, z. B. `2027-10-01T00:00:00.000Z`).")
            tage = (zeit - jetzt).days
            if zeit <= jetzt:
                befunde.append(f"`Expires: {ablauf[0]}` ist abgelaufen – die Datei "
                               "gilt als verwaist und muss erneuert werden.")
            elif tage < ABLAUF_BEFUND_TAGE:
                befunde.append(f"`Expires` läuft in {tage} Tagen ab (< {ABLAUF_BEFUND_TAGE}) – "
                               "jetzt erneuern (Frist `security-txt-erneuerung`).")
            elif tage <= ABLAUF_HINWEIS_TAGE:
                hinweise.append(f"`Expires` läuft in {tage} Tagen ab – Erneuerung "
                                f"einplanen (Grenze: {ABLAUF_BEFUND_TAGE} Tage).")
            if tage > ABLAUF_MAX_TAGE:
                hinweise.append(f"`Expires` liegt {tage} Tage in der Zukunft – RFC 9116 "
                                f"will die Laufzeit so kurz wie möglich (max. {ABLAUF_MAX_TAGE}).")

    # --- Canonical (genau einmal, fest) ---------------------------------
    kanonisch = felder.get("canonical") or []
    if len(kanonisch) != 1:
        befunde.append(f"`Canonical:` muss genau einmal stehen (gefunden: {len(kanonisch)}).")
    elif kanonisch[0] != CANONICAL:
        befunde.append(f"`Canonical: {kanonisch[0]}` weicht vom Soll ab ({CANONICAL}).")

    # --- https-Pflicht und Sprachcodes ----------------------------------
    for name in sorted(HTTPS_FELDER):
        for wert in felder.get(name) or []:
            if not wert.startswith("https://"):
                befunde.append(f"`{name}: {wert}` muss mit `https://` beginnen (RFC 9116 §2.4).")
    for wert in felder.get("preferred-languages") or []:
        codes = [t.strip() for t in wert.split(",") if t.strip()]
        if not codes or any(not SPRACHCODE.match(c) for c in codes):
            befunde.append(f"`Preferred-Languages: {wert}` enthält keinen gültigen Sprachcode.")
    for name in sorted(set(felder) - BEKANNTE_FELDER):
        hinweise.append(f"Unbekanntes Feld `{name}:` – kein RFC-9116-Feld (Hinweis, kein Befund).")

    # --- SPIEGEL: Alt-Pfad byte-identisch --------------------------------
    if not spiegel.is_file():
        befunde.append(f"Spiegel fehlt: `{_anzeige(spiegel)}` – der Alt-Pfad "
                       "`/security.txt` würde live 404 liefern.")
    elif spiegel.read_bytes() != quelle.read_bytes():
        befunde.append(f"`{_anzeige(spiegel)}` weicht von "
                       f"`{_anzeige(quelle)}` ab – byte-identisch erwartet "
                       "(Kopie: `cp static/.well-known/security.txt static/security.txt`).")

    # --- Fristenspiegel: Kalender == Datei -------------------------------
    zeit, _ = parse_zeit(ablauf[0]) if len(ablauf) == 1 else (None, False)
    if zeit is not None:
        try:
            faellig = _faellig_aus_yaml(lader)
        except RuntimeError as fehler:
            return {"klasse": "STOERUNG", "befunde": [str(fehler)], "hinweise": hinweise}
        if faellig is None:
            befunde.append(f"data/recht-fristen.yaml trägt die Frist `{FRIST_ID}` "
                           "nicht (oder ohne lesbares `faellig_am`) – die Erinnerung "
                           "zur Erneuerung läuft ins Leere.")
        elif faellig != zeit.date():
            befunde.append(f"Fristenspiegel driftet: `faellig_am: {faellig}` in "
                           f"data/recht-fristen.yaml, aber `Expires: {zeit.date()}` in "
                           "der Datei – beides muss gleich sein.")

    klasse = "BEFUND" if befunde else "OK"
    return {"klasse": klasse, "befunde": befunde, "hinweise": hinweise}


# ------------------------------------------------------------
#  LIVE: vier Ziele gegen die Repo-Wahrheit
# ------------------------------------------------------------
def url_holen(url: str, *, timeout: float = ZEITLIMIT) -> tuple[int, str]:
    """GET einer security.txt; liefert (Status, Text). HTTP-Fehlerstatus
    kommen als Rückgabe, Netzfehler als Exception – die Wache unterscheidet
    bewusst „gemessen und abweichend" von „nicht gemessen"."""
    anfrage = urllib.request.Request(url, headers={
        "user-agent": BENUTZER,
        "accept": "text/plain, */*",
    })
    try:
        with urllib.request.urlopen(anfrage, timeout=timeout) as antwort:  # noqa: S310
            return antwort.status, antwort.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as fehler:
        # Ein Fehlerstatus ist eine GEMESSENE Antwort (z. B. 404), kein
        # Netzfehler – sonst würde „wird nicht ausgeliefert" zu „nicht
        # gemessen" umgedeutet (WF-E813-Klasse, ungeprüft ≠ fehlend).
        return fehler.code, fehler.read().decode("utf-8", errors="replace")


def ziel_messen(url: str, *, holen=url_holen, pausen=PAUSEN, schlaf=time.sleep) -> dict:
    """Ein Live-Ziel mit Selbstheilung gegen transiente Netzfehler."""
    letzter = ""
    for nr, pause in enumerate((None, *pausen)):
        if pause is not None:
            schlaf(pause)
        try:
            status, text = holen(url)
            return {"url": url, "gemessen": True, "status": status,
                    "text": text, "versuche": nr + 1}
        except (urllib.error.URLError, OSError, ValueError) as fehler:
            letzter = str(fehler) or fehler.__class__.__name__
    return {"url": url, "gemessen": False, "status": None, "text": "",
            "versuche": len(pausen) + 1, "grund": letzter}


def live_pruefen(*, jetzt: dt.datetime | None = None, holen=url_holen,
                 pausen=PAUSEN, schlaf=time.sleep,
                 ziele=LIVE_ZIELE, quelle: Path = QUELLE) -> dict:
    """Misst alle Ziele und vergleicht semantisch mit der Repo-Datei."""
    jetzt = jetzt or dt.datetime.now(dt.timezone.utc)
    quell_inhalt = quelle.read_text(encoding="utf-8") if quelle.is_file() else ""
    quell_form = vergleichsform(parse(quell_inhalt)[0])
    befunde: list[str] = []
    hinweise: list[str] = []
    ergebnisse: list[dict] = []

    for url in ziele:
        mess = ziel_messen(url, holen=holen, pausen=pausen, schlaf=schlaf)
        funde: list[str] = []
        if not mess["gemessen"]:
            hinweise.append(f"`{url}` nicht gemessen (Netz nach {mess['versuche']} "
                            f"Versuchen: {mess.get('grund', '?')}) – ausdrücklich "
                            "nicht „in Ordnung“.")
        elif mess["status"] != 200:
            funde.append(f"liefert HTTP {mess['status']} statt 200 – die Datei wird "
                         "unter diesem Pfad nicht ausgeliefert.")
        else:
            felder, syntax = parse(mess["text"])
            funde.extend(syntax)
            form = vergleichsform(felder)
            if form != quell_form:
                for name in sorted(set(form) | set(quell_form)):
                    if form.get(name) != quell_form.get(name):
                        soll = ", ".join(quell_form.get(name) or ("–",))
                        ist = ", ".join(form.get(name) or ("–",))
                        funde.append(f"Feld `{name}` weicht von der Repo-Datei ab "
                                     f"(live: {ist} · Repo: {soll}).")
                funde.append("Gesamt: die ausgelieferte Datei ist nicht die Repo-Datei "
                             "(Cloudflare-Managed-Eintrag? cloudflare/edge-schutz.md, A7).")
        ergebnisse.append({**{k: v for k, v in mess.items() if k != "text"},
                           "befunde": funde})
        befunde.extend(f"{mess['url']}: {f}" for f in funde)

    gemessen = [e for e in ergebnisse if e["gemessen"]]
    if befunde:
        klasse = "BEFUND"
    elif not gemessen:
        klasse = "STOERUNG"
    elif len(gemessen) < len(ergebnisse):
        klasse = "TEILWEISE"
    else:
        klasse = "OK"
    return {"klasse": klasse, "befunde": befunde, "hinweise": hinweise,
            "ziele": ergebnisse, "jetzt": jetzt}


# ------------------------------------------------------------
#  Bericht
# ------------------------------------------------------------
def bericht(offline: dict, live: dict | None) -> str:
    klasse = klasse_bestimmen(offline, live)
    zeilen = [f"# security.txt-Wache · {klasse}", ""]
    zeilen.append(f"**Quelle:** `static/.well-known/security.txt` · "
                  f"**Spiegel:** `static/security.txt` · **Frist:** `{FRIST_ID}`")
    zeilen.append("")
    zeilen.append("## Repo (QUELLE · SPIEGEL · Fristenspiegel)")
    if offline["befunde"]:
        zeilen += [f"- ❌ {b}" for b in offline["befunde"]]
    else:
        zeilen.append("- ✅ Quelle RFC-9116-konform, Spiegel byte-identisch, "
                      "Fristenspiegel stimmig.")
    zeilen += [f"- ⚠️ {h}" for h in offline["hinweise"]]
    if live is not None:
        zeilen.append("")
        zeilen.append("## Live (apex/www × .well-known/root)")
        zeilen.append("")
        zeilen.append("| Ziel | Status | gemessen | Befunde |")
        zeilen.append("|---|---|---|---|")
        for e in live["ziele"]:
            status = e["status"] if e["gemessen"] else "–"
            gemessen = f"ja ({e['versuche']}×)" if e["gemessen"] else "nein"
            funde = "; ".join(e["befunde"]) or ("nicht gemessen" if not e["gemessen"] else "—")
            zeilen.append(f"| `{e['url']}` | {status} | {gemessen} | {funde} |")
        zeilen.append("")
        zeilen += [f"- ❌ {b}" for b in live["befunde"]]
        zeilen += [f"- ⚠️ {h}" for h in live["hinweise"]]
    zeilen.append("")
    zeilen.append("Nächste Schritte bei Befund: `cloudflare/edge-schutz.md` (A7) – "
                  "Werte abgleichen, `npm run security:txt` (offline) und nach dem "
                  "Deploy `npm run security:txt:live`.")
    return "\n".join(zeilen) + "\n"


def klasse_bestimmen(offline: dict, live: dict | None) -> str:
    """Gesamtklasse: ein Repo-Befund bleibt BEFUND, selbst wenn live grün."""
    if offline["klasse"] == "BEFUND":
        return "BEFUND"
    if offline["klasse"] == "STOERUNG":
        return "STOERUNG"
    if live is None:
        return offline["klasse"]
    return live["klasse"]


# ------------------------------------------------------------
#  Selbsttest (Sabotage-Fälle, kein Netz)
# ------------------------------------------------------------
GUTE_DATEI = """\
# Probe
Contact: https://github.com/frank-hartung/franksfinanzcheck-blog/security/advisories/new
Contact: mailto:kontakt@franksfinanzcheck.de
Expires: 2027-10-01T00:00:00.000Z
Preferred-Languages: de, en
Canonical: https://franksfinanzcheck.de/.well-known/security.txt
Policy: https://github.com/frank-hartung/franksfinanzcheck-blog/security/policy
Acknowledgments: https://github.com/frank-hartung/franksfinanzcheck-blog/security/policy#dank-an-sicherheitsforschende
"""
JETZT = dt.datetime(2026, 12, 1, tzinfo=dt.timezone.utc)
FRIST_LADER_GUT = lambda: [  # noqa: E731
    {"id": "security-txt-erneuerung", "faellig_am": "2027-10-01"}]


def _offline(text: str, *, spiegel_text: str | None = None, lader=FRIST_LADER_GUT,
             jetzt=JETZT) -> dict:
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        quelle = Path(tmp) / "well-known.txt"
        spiegel = Path(tmp) / "root.txt"
        quelle.write_text(text, encoding="utf-8")
        if spiegel_text is None:
            spiegel.write_text(text, encoding="utf-8")
        else:
            spiegel.write_text(spiegel_text, encoding="utf-8")
        return offline_pruefen(jetzt=jetzt, quelle=quelle, spiegel=spiegel,
                               lader=lader)


def selftest() -> int:
    fehlschlaege: list[str] = []

    def probe(name: str, bedingung, hinweis="") -> None:
        if bedingung:
            print(f"   ✅ {name}")
        else:
            fehlschlaege.append(name)
            print(f"   ❌ {name} {hinweis}")

    print("security_txt_gate.py – Selbsttest (Sabotage-Fälle)")

    # 1 · Positivprobe: die gute Datei ist still
    gut = _offline(GUTE_DATEI)
    probe("Gute Datei ohne Befund", gut["klasse"] == "OK" and not gut["befunde"],
          str(gut["befunde"]))

    # 2 · RFC-Pflichtfelder
    ohne_kontakt = GUTE_DATEI.replace(
        "Contact: https://github.com/frank-hartung/franksfinanzcheck-blog/security/advisories/new\n",
        "").replace("Contact: mailto:kontakt@franksfinanzcheck.de\n", "")
    probe("Ohne Contact → Befund",
          any("Contact" in b for b in _offline(ohne_kontakt)["befunde"]))
    probe("Doppeltes Expires → Befund",
          any("genau einmal" in b for b in _offline(
              GUTE_DATEI + "Expires: 2027-10-01T00:00:00.000Z\n")["befunde"]))
    probe("Contact ohne Scheme → Befund",
          any("weder" in b for b in _offline(GUTE_DATEI.replace(
              "mailto:kontakt@franksfinanzcheck.de", "kontakt@franksfinanzcheck.de"))["befunde"]))

    # 3 · Ablaufklassen
    abgelaufen = GUTE_DATEI.replace("2027-10-01T00:00:00.000Z", "2026-11-01T00:00:00.000Z")
    probe("Ablaufdatum in der Vergangenheit → Befund",
          any("abgelaufen" in b for b in _offline(abgelaufen)["befunde"]))
    knapp = GUTE_DATEI.replace("2027-10-01T00:00:00.000Z", "2027-01-15T00:00:00.000Z")
    knapp_ergebnis = _offline(knapp, lader=lambda: [
        {"id": "security-txt-erneuerung", "faellig_am": "2027-01-15"}])
    probe("Restlaufzeit < 60 Tage → Befund",
          any("läuft in" in b for b in knapp_ergebnis["befunde"]))
    bald = GUTE_DATEI.replace("2027-10-01T00:00:00.000Z", "2027-02-15T00:00:00.000Z")
    bald_ergebnis = _offline(bald, lader=lambda: [
        {"id": "security-txt-erneuerung", "faellig_am": "2027-02-15"}])
    probe("Restlaufzeit 60–90 Tage → nur Hinweis",
          bald_ergebnis["klasse"] == "OK" and any("einplanen" in h for h in bald_ergebnis["hinweise"]))
    zu_lang = GUTE_DATEI.replace("2027-10-01T00:00:00.000Z", "2028-06-01T00:00:00.000Z")
    zu_lang_ergebnis = _offline(zu_lang, lader=lambda: [
        {"id": "security-txt-erneuerung", "faellig_am": "2028-06-01"}])
    probe("Laufzeit > 400 Tage → Hinweis",
          any("so kurz wie möglich" in h for h in zu_lang_ergebnis["hinweise"]))
    ohne_zeit = GUTE_DATEI.replace("2027-10-01T00:00:00.000Z", "2027-10-01")
    probe("Expires ohne Uhrzeit/Zone → Befund",
          any("Uhrzeit und Zeitzone" in b for b in _offline(ohne_zeit)["befunde"]))

    # 4 · Canonical und https-Pflicht
    probe("Falsches Canonical → Befund",
          any("Canonical" in b for b in _offline(GUTE_DATEI.replace(CANONICAL,
              "https://franksfinanzcheck.de/security.txt"))["befunde"]))
    probe("Policy ohne https → Befund",
          any("`policy:" in b for b in _offline(GUTE_DATEI.replace(
              "Policy: https://", "Policy: http://"))["befunde"]))

    # 5 · SPIEGEL
    probe("Spiegel weicht ab → Befund",
          any("byte-identisch" in b for b in _offline(GUTE_DATEI, spiegel_text="# anders\n")["befunde"]))

    # 6 · Fristenspiegel
    drift = _offline(GUTE_DATEI, lader=lambda: [
        {"id": "security-txt-erneuerung", "faellig_am": "2027-09-01"}])
    probe("Fristenspiegel driftet → Befund",
          any("Fristenspiegel driftet" in b for b in drift["befunde"]))
    ohne = _offline(GUTE_DATEI, lader=lambda: [])
    probe("Frist fehlt im Kalender → Befund",
          any("nicht" in b and FRIST_ID in b for b in ohne["befunde"]))

    # 7 · Syntax
    probe("Zeile ohne Doppelpunkt → Befund",
          any("Zeile" in b for b in _offline(GUTE_DATEI + "Unsinn ohne Trennzeichen\n")["befunde"]))

    # 8 · Live-Vergleich: Formatfreiheiten sind kein Drift, Änderungen schon
    live_gut = GUTE_DATEI.replace("2027-10-01T00:00:00.000Z", "2027-10-01T00:00:00Z")
    live_gut = live_gut.replace("de, en", "de,en")

    def _holen_gut(url, **_):
        return 200, live_gut

    ergebnis = live_pruefen(holen=_holen_gut, pausen=(), schlaf=lambda _: None)
    probe("Live mit Formatfreiheiten → kein Befund", ergebnis["klasse"] == "OK",
          str(ergebnis["befunde"]))

    def _holen_drift(url, **_):
        return 200, GUTE_DATEI.replace("mailto:kontakt@franksfinanzcheck.de",
                                       "mailto:security@example.org")

    ergebnis = live_pruefen(holen=_holen_drift, pausen=(), schlaf=lambda _: None)
    probe("Live mit geändertem Contact → BEFUND", ergebnis["klasse"] == "BEFUND"
          and any("contact" in b for b in ergebnis["befunde"]))

    def _holen_404(url, **_):
        return 404, "Not Found"

    ergebnis = live_pruefen(holen=_holen_404, pausen=(), schlaf=lambda _: None)
    probe("Live HTTP 404 → BEFUND", ergebnis["klasse"] == "BEFUND"
          and any("404" in b for b in ergebnis["befunde"]))

    def _holen_tot(url, **_):
        raise urllib.error.URLError("kein Netz")

    ergebnis = live_pruefen(holen=_holen_tot, pausen=(), schlaf=lambda _: None)
    probe("Alle Ziele unerreichbar → STOERUNG (kein Befund)",
          ergebnis["klasse"] == "STOERUNG" and not ergebnis["befunde"])
    halb = live_pruefen(holen=lambda url, **k: (200, GUTE_DATEI)
                        if "www" not in url else (_ for _ in ()).throw(urllib.error.URLError("x")),
                        pausen=(), schlaf=lambda _: None)
    probe("Teilweise unerreichbar → TEILWEISE", halb["klasse"] == "TEILWEISE")

    # 9 · Bericht und Gesamtklasse
    text = bericht(gut, None)
    probe("Bericht ist Markdown mit Kopf", text.startswith("# security.txt-Wache"))
    probe("Repo-Befund bleibt BEFUND trotz grünem Live",
          klasse_bestimmen(knapp_ergebnis, ergebnis) == "BEFUND")

    if fehlschlaege:
        print(f"❌ Selbsttest fehlgeschlagen: {len(fehlschlaege)} Fall/Fälle – {fehlschlaege}")
        return 1
    print("✅ Selbsttest grün – alle Sabotage-Fälle angeschlagen.")
    return 0


# ------------------------------------------------------------
#  CLI
# ------------------------------------------------------------
def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="RFC-9116-Wache für security.txt")
    parser.add_argument("--selftest", action="store_true",
                        help="prüft die Prüfung (Sabotage-Fälle, kein Netz)")
    parser.add_argument("--offline", action="store_true",
                        help="nur Repo-Verträge (QUELLE/SPIEGEL/Frist), kein Netz")
    parser.add_argument("--md", metavar="PFAD",
                        help="Bericht zusätzlich anhängen (z. B. $GITHUB_STEP_SUMMARY)")
    args = parser.parse_args(argv)

    if args.selftest:
        return selftest()

    try:
        offline = offline_pruefen()
    except RuntimeError as fehler:
        print(f"❌ WACHE-FEHLER: {fehler}")
        return KLASSEN["STOERUNG"]

    live = None if args.offline else live_pruefen()
    klasse = klasse_bestimmen(offline, live)
    text = bericht(offline, live)
    print(text)
    if args.md:
        try:
            with open(args.md, "a", encoding="utf-8") as ziel:
                ziel.write(text)
        except OSError as fehler:
            print(f"⚠️ Bericht konnte nicht nach {args.md} geschrieben werden: {fehler}")
    return KLASSEN[klasse]


if __name__ == "__main__":
    sys.exit(main())
