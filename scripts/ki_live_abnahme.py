#!/usr/bin/env python3
"""KI-Live-Abnahme – die HTTP-prüfbaren Teile von docs/KI-TRANSPARENZ-ABNAHME.md §4.

§4 verlangt Messungen an der **live ausgelieferten** Fassung, nicht am lokalen
Build. Dieses Werkzeug macht daraus einen reproduzierbaren Lauf mit Zeitstempel
und Fundstellen: Es prüft die maschinenlesbaren Ebenen (Meta-Tags, JSON-LD,
Feed, llms.txt, Audiometadaten) und protokolliert jede Prüfung als

  erfuellt   – die Eigenschaft ist nachweisbar vorhanden,
  offen      – die Eigenschaft fehlt oder widerspricht dem Bestand,
  nicht pruefbar – die Messung ist aus diesem Lauf nicht möglich
  fehler     – die Messung selbst ist gescheitert (kein Befund, kein grünes Licht).

Bewusst **nicht** automatisiert (bleiben Handarbeit, siehe §4): Screenreader-
Wanderung, Themenkontrast, Pinterest-Plattformprüfung, Dialogführung des
Assistenten, Social-Ausgaben. Das Werkzeug erfindet dafür keinen Status, sondern
schreibt „nicht pruefbar" – ein fehlender Status ist keine bestandene Prüfung.

Exit-Codes (Hauskonvention): 0 = keine offenen Befunde, 1 = Befund, 2 = Werkzeug-
oder Messfehler.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import re
import sys
import tempfile
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path

try:  # mutagen ist für die Audioprüfung nötig, nicht für den Rest
    import mutagen  # noqa: F401
    _MUTAGEN = True
except Exception:  # noqa: BLE001
    _MUTAGEN = False

UA = {"User-Agent": "Mozilla/5.0 (KI-Transparenz-Abnahme/1.0)"}
ANFRAGE_ZEIT = 25
MAX_BYTES = 8_000_000

#: Erwartete Zielangabe des describedby-Verweises.
IMPRESSUM_ANKER = "/impressum/#ki-hinweis"


@dataclass
class Befund:
    code: str
    titel: str
    status: str          # erfuellt | offen | nicht_pruefbar | fehler
    detail: str = ""
    evidenz: str = ""
    feld: dict = field(default_factory=dict)

    @property
    def ok(self) -> bool:
        return self.status == "erfuellt"

    def as_dict(self) -> dict:
        return {"code": self.code, "titel": self.titel, "status": self.status,
                "detail": self.detail, "evidenz": self.evidenz, **self.feld}


def _text(content) -> str:
    return (content or "").strip()


def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1].lower()


def _fetch(url: str, *, binär: bool = False, timeout: int = ANFRAGE_ZEIT):
    """Holt eine URL und liefert (status, bytes). Wirft bei Netzfehlern."""
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        daten = resp.read(MAX_BYTES + 1)
        if len(daten) > MAX_BYTES:
            raise ValueError(f"Antwort über {MAX_BYTES} Bytes – verworfen")
        return getattr(resp, "status", 200) or 200, daten


def _html(url: str) -> tuple[int, str]:
    status, roh = _fetch(url)
    return status, roh.decode("utf-8", "replace")


def _meta(html: str, name: str) -> str:
    """Inhalt eines Meta-Tags, tolerant gegenüber Attributreihenfolge."""
    for treffer in re.finditer(r"<meta\b[^>]*>", html, flags=re.IGNORECASE):
        tag = treffer.group(0)
        if re.search(rf"""\bname\s*=\s*["']{re.escape(name)}["']""", tag,
                     flags=re.IGNORECASE):
            m = re.search(r"""\bcontent\s*=\s*["']([^"']*)["']""", tag,
                          flags=re.IGNORECASE)
            if m:
                return m.group(1).strip()
    return ""


def _hat(html: str, muster: str) -> bool:
    return re.search(muster, html, flags=re.IGNORECASE) is not None


def _feed_befunde(xml_text: str) -> list[Befund]:
    """Kanal- und Item-Ebene des KI-Feeds prüfen.

    `rel="describedby"` sitzt im Feed am <link>-Element (Kanal wie Item),
    die Herkunftsangaben als `ffki:`-Attribute am jeweiligen Element.
    """
    befunde: list[Befund] = []
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError as exc:
        return [Befund("feed", "Feed ist lesbar", "fehler",
                       f"XML nicht parsebar: {exc}")]
    if _local(root.tag) != "rss":
        return [Befund("feed", "Feed ist lesbar", "fehler",
                       f"Wurzelelement ist {_local(root.tag)}, nicht rss")]

    def _attrib(elem, name):
        for key, wert in (elem.attrib or {}).items():
            if _local(key) == name:
                return wert
        # manche Fässer tragen die Angabe als Kindelement statt als Attribut
        for kind in elem:
            if _local(kind.tag) == name:
                return (kind.text or "").strip()
        return ""

    def _describedby(elem):
        for kind in elem:
            if _local(kind.tag) == "link":
                rel = _attrib(kind, "rel")
                href = _attrib(kind, "href")
                if "describedby" in rel.lower() or "ki-hinweis" in href:
                    return href or rel
        return ""

    kanael = root.find(".//channel")
    if kanael is None:
        return [Befund("feed-kanal", "Feed-Kanal ist vorhanden", "fehler",
                       "channel-Element fehlt")]
    kanael_rel = _describedby(kanael)
    kanael_ai = _attrib(kanael, "ai-generated")
    kanael_scope = _attrib(kanael, "ai-generated-scope")
    if kanael_rel and kanael_ai and kanael_scope:
        befunde.append(Befund(
            "feed-kanal", "Feed-Kanal trägt Herkunftsangaben", "erfuellt",
            f"rel=describedby → {kanael_rel}; ai-generated={kanael_ai}; "
            f"scope={kanael_scope}",
            f"channel: link rel={kanael_rel}; ai-generated={kanael_ai}"))
    else:
        fehlend = [name for name, wert in
                   (("rel=describedby", kanael_rel),
                    ("ffki:ai-generated", kanael_ai),
                    ("ffki:ai-generated-scope", kanael_scope)) if not wert]
        befunde.append(Befund("feed-kanal", "Feed-Kanal trägt Herkunftsangaben",
                              "offen", "fehlt: " + ", ".join(fehlend)))

    items = [e for e in root.iter() if _local(e.tag) == "item"]
    if not items:
        befunde.append(Befund("feed-item", "Feed-Items vorhanden", "offen",
                              "keine item-Elemente"))
        return befunde
    pro_item: list[str] = []
    for index, item in enumerate(items, start=1):
        rel = _describedby(item)
        ai = _attrib(item, "ai-generated")
        scope = _attrib(item, "ai-generated-scope")
        text = "".join(item.itertext())
        hinweis = bool(re.search(r"KI", text))
        werbung = bool(re.search(r"\*?\s*Werbung\s*\|", text, flags=re.IGNORECASE))
        if rel and (ai or scope):
            pro_item.append(f"Item {index}: rel={rel}, ai={ai or '–'}, "
                            f"scope={scope or '–'}, Hinweis im Text: {hinweis}, "
                            f"Werbung: {werbung}")
        else:
            fehlend = [n for n, w in (("rel=describedby", rel),
                                      ("ffki:ai-generated", ai),
                                      ("ffki:ai-generated-scope", scope)) if not w]
            befunde.append(Befund(
                "feed-item", f"Feed-Item {index} trägt Herkunftsangaben", "offen",
                "fehlt: " + ", ".join(fehlend)))
    befunde.append(Befund("feed-item", "Feed-Items geprüft",
                          "erfuellt" if pro_item else "offen",
                          f"{len(pro_item)} von {len(items)} Items mit "
                          "rel=describedby und Herkunftsfeld",
                          "; ".join(pro_item[:3]) + (" …" if len(pro_item) > 3 else "")))
    return befunde


def _feed(feed_url: str) -> tuple[list[Befund], str]:
    try:
        _, roh = _fetch(feed_url)
    except Exception as exc:  # noqa: BLE001
        return [Befund("feed", "Feed erreichbar", "fehler",
                       f"{type(exc).__name__}: {exc}")], ""
    return _feed_befunde(roh.decode("utf-8", "replace")), roh.decode("utf-8", "replace")


def _jsonld(html: str) -> list[dict]:
    ergebnis = []
    for treffer in re.finditer(r"<script[^>]*application/ld\+json[^>]*>(.*?)</script>",
                               html, flags=re.IGNORECASE | re.DOTALL):
        try:
            daten = json.loads(treffer.group(1).strip())
        except json.JSONDecodeError:
            continue
        ergebnis.append(daten)
    return ergebnis


def _credit_text(html: str) -> str:
    for daten in _jsonld(html):
        for stück in (daten if isinstance(daten, list) else [daten]):
            if isinstance(stück, dict) and stück.get("creditText"):
                return str(stück["creditText"])
    return ""


def _digital_source_type(html: str) -> str:
    m = re.search(r"digitalSourceType\s*:\s*[\"']([^\"']+)[\"']", html)
    return m.group(1) if m else ""


def _audio_befund(audio_url: str) -> Befund:
    if not _MUTAGEN:
        return Befund("audio", "Tondatei-Metadaten", "nicht_pruefbar",
                      "mutagen ist nicht installiert – Fremdleser nötig")
    try:
        _, roh = _fetch(audio_url)
        with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as fh:
            fh.write(roh)
            pfad = fh.name
        try:
            meta = mutagen.File(pfad)
            if meta is None or meta.tags is None:
                return Befund("audio", "Tondatei-Metadaten", "offen",
                              "keine lesbaren ID3-Tags")
            werte = {str(k): str(v) for k, v in meta.tags.items()}
        finally:
            Path(pfad).unlink(missing_ok=True)
    except Exception as exc:  # noqa: BLE001
        return Befund("audio", "Tondatei-Metadaten", "fehler",
                      f"{type(exc).__name__}: {exc}")
    quelle = werte.get("DigitalSourceType", "")
    if not quelle:
        return Befund("audio", "Tondatei-Metadaten", "offen",
                      "DigitalSourceType fehlt")
    if "trainedAlgorithmicMedia" not in quelle:
        return Befund("audio", "Tondatei-Metadaten", "offen",
                      f"DigitalSourceType={quelle!r} ist nicht "
                      "trainedAlgorithmicMedia")
    return Befund("audio", "Tondatei-Metadaten", "erfuellt",
                  f"DigitalSourceType={quelle}", f"DigitalSourceType={quelle}; "
                  f"AISystemUsed={werte.get('AISystemUsed', '–')}")


def pruefen(basis: str, artikel: str | None = None, audio: str | None = None,
            feed: str | None = None) -> list[Befund]:
    basis = basis.rstrip("/") + "/"
    befunde: list[Befund] = []
    try:
        status, _ = _fetch(basis)
        if status >= 400:
            befunde.append(Befund("basis", "Basis erreichbar", "fehler",
                                  f"HTTP {status}"))
        else:
            befunde.append(Befund("basis", "Basis erreichbar", "erfuellt",
                                  f"HTTP {status}"))
    except Exception as exc:  # noqa: BLE001
        befunde.append(Befund("basis", "Basis erreichbar", "fehler",
                              f"{type(exc).__name__}: {exc}"))
        return befunde

    # Impressum-Anker – ohne ihn ist describedby ins Leere gezeigt.
    try:
        _, impressum = _html(basis + "impressum/")
        anker = bool(re.search(r"""\bid\s*=\s*["']ki-hinweis["']""", impressum,
                               flags=re.IGNORECASE))
        befunde.append(Befund(
            "impressum", "Impressum-Anker #ki-hinweis erreichbar",
            "erfuellt" if anker else "offen",
            "Anker vorhanden" if anker else "id=\"ki-hinweis\" fehlt"))
    except Exception as exc:  # noqa: BLE001
        befunde.append(Befund("impressum", "Impressum-Anker #ki-hinweis erreichbar",
                              "fehler", f"{type(exc).__name__}: {exc}"))

    if artikel:
        try:
            status, html = _html(artikel if artikel.startswith("http") else basis + artikel)
            if status >= 400:
                befunde.append(Befund("artikel", "Artikelseite erreichbar", "fehler",
                                      f"HTTP {status}"))
            else:
                erfuellt = _meta(html, "ai-generated")
                scope = _meta(html, "ai-generated-scope")
                describedby = bool(re.search(
                    r"""rel\s*=\s*["']describedby["'][^>]*href\s*=\s*["'][^"']*ki-hinweis""",
                    html, flags=re.IGNORECASE))
                credit = _credit_text(html)
                befunde.append(Befund(
                    "meta", "Maschinenlesbare Kennzeichnung im Artikel",
                    "erfuellt" if erfuellt == "true" else "offen",
                    f"ai-generated={erfuellt or '–'!r}, "
                    f"scope={scope or '–'!r}, describedby={describedby}, "
                    f"creditText={credit[:80] or '–'}"))
                befunde.append(Befund(
                    "meta", "Herkunftsverweis zeigt auf das Impressum",
                    "erfuellt" if describedby else "offen",
                    f"rel=describedby → {IMPRESSUM_ANKER}"))
                if credit and "KI" in credit:
                    befunde.append(Befund("jsonld", "JSON-LD creditText nennt KI",
                                          "erfuellt", credit[:120]))
                else:
                    befunde.append(Befund("jsonld", "JSON-LD creditText nennt KI",
                                          "offen",
                                          credit[:120] or "creditText fehlt"))
                dst = _digital_source_type(html)
                befunde.append(Befund(
                    "schema", "schema.org digitalSourceType (nur bei belegter Erzeugungsart)",
                    "nicht_pruefbar",
                    f"Wert im Quelltext: {dst or '–'}; ohne "
                    "cover.ki_pruefung.digital_source_type ist ein Wert nicht "
                    "erwartet (§4)"))
        except Exception as exc:  # noqa: BLE001
            befunde.append(Befund("artikel", "Artikelseite erreichbar", "fehler",
                                  f"{type(exc).__name__}: {exc}"))

    feed_url = feed or basis + "index.xml"
    feed_befunde, _ = _feed(feed_url)
    befunde.extend(feed_befunde)

    try:
        _, llms = _html(basis + "llms.txt")
        vier = ["maschinenlesbare", "Erzeugungsart", "Betreiber",
                "Herkunftsbeweis"]
        treffer = [w for w in vier if w.lower() in llms.lower()]
        befunde.append(Befund(
            "llms", "llms.txt nennt die vier Herkunftsanker", "erfuellt" if len(treffer) == 4 else "offen",
            f"{len(treffer)}/4 gefunden" + ("" if len(treffer) == 4 else
                                             ": " + ", ".join(vier))))
    except Exception as exc:  # noqa: BLE001
        befunde.append(Befund("llms", "llms.txt erreichbar", "fehler",
                              f"{type(exc).__name__}: {exc}"))

    if audio:
        befunde.append(_audio_befund(audio))
    return befunde


def markdown(befunde: list[Befund], *, zeitpunkt: str, basis: str,
             artikel: str | None) -> str:
    zeilen = [f"# KI-Live-Abnahme – {zeitpunkt}", "",
              f"Basis: `{basis}`" + (f" · Artikel: `{artikel}`" if artikel else ""), "",
              "| Status | Prüfung | Befund |", "|---|---|---|"]
    for b in befunde:
        zeilen.append(f"| {b.status} | {b.titel} | {b.detail} |")
    zeilen += ["", "Legende: `erfuellt` = nachweisbar vorhanden · `offen` = "
                   "fehlt oder widerspricht · `nicht_pruefbar` = aus diesem Lauf "
                   "nicht messbar · `fehler` = Messung gescheitert (kein Befund).", ""]
    return "\n".join(zeilen)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--basis", default="https://franksfinanzcheck.de",
                        help="Basis-URL der ausgelieferten Seite")
    parser.add_argument("--artikel", default=None,
                        help="Pfad oder URL einer bekannten KI-Textseite")
    parser.add_argument("--audio", default=None,
                        help="URL einer ausgelieferten Tondatei (optional)")
    parser.add_argument("--feed", default=None,
                        help="Abweichende Feed-URL (Test)")
    parser.add_argument("--json", action="store_true", help="Maschinenlesbar")
    parser.add_argument("--ausgabe", default=None,
                        help="Schreibt Markdown zusätzlich in diese Datei")
    parser.add_argument("--selbsttest", action="store_true")
    args = parser.parse_args(argv)
    if args.selbsttest:
        return selbsttest()

    zeitpunkt = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    befunde = pruefen(args.basis, args.artikel, args.audio, args.feed)
    offen = [b for b in befunde if b.status == "offen"]
    fehler = [b for b in befunde if b.status == "fehler"]
    if args.json:
        print(json.dumps({"zeitpunkt": zeitpunkt, "basis": args.basis,
                          "ergebnis": "offen" if offen else ("fehler" if fehler else "erfuellt"),
                          "befunde": [b.as_dict() for b in befunde]},
                         ensure_ascii=False, indent=2))
    else:
        print(markdown(befunde, zeitpunkt=zeitpunkt, basis=args.basis,
                        artikel=args.artikel))
        if offen:
            print(f"\n{len(offen)} offene(s) Prüfung(en) – §5 ist gesperrt.",
                  file=sys.stderr)
    if fehler:
        return 2
    return 1 if offen else 0


def selbsttest() -> int:
    """Jede Prüfung muss an einer künstlichen Fassung anschlagen."""
    import http.server
    import socketserver
    import threading

    SEITE = """<!doctype html><html lang="de"><head>
<meta name="ai-generated" content="true">
<meta name="ai-generated-scope" content="text">
<link rel="describedby" href="/impressum/#ki-hinweis">
<script type="application/ld+json">{"@type":"Article","creditText":"Mit KI erstellt oder bearbeitet."}</script>
</head><body><h1>Test</h1></body></html>"""
    IMPRESSUM = """<html><body><h2 id="ki-hinweis">Hinweis zu KI-unterstützten Inhalten</h2></body></html>"""
    FEED = """<?xml version="1.0" encoding="utf-8"?>
<rss version="2.0" xmlns:ffki="urn:ffki" xmlns:media="http://search.yahoo.com/mrss/">
<channel><title>Test</title>
<link rel="describedby" href="/impressum/#ki-hinweis"/>
<ffki:ai-generated>true</ffki:ai-generated>
<ffki:ai-generated-scope>text</ffki:ai-generated-scope>
<item><title>A</title>
<link rel="describedby" href="/impressum/#ki-hinweis"/>
<ffki:ai-generated>true</ffki:ai-generated>
<ffki:ai-generated-scope>text</ffki:ai-generated-scope>
<description>*Werbung | Zielartikel: mit KI erstellt.</description></item></channel></rss>"""
    LLMS = """# Inhalte\n## Woher diese Inhalte kommen\nmaschinenlesbare Kennzeichnung, Erzeugungsart, Betreiber, Herkunftsbeweis."""
    PAUSCHAL = """<html><body><h2 id="ki-hinweis">Hinweis</h2></body></html>"""

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):  # noqa: N802
            wege = {"/": SEITE, "/impressum/": IMPRESSUM, "/index.xml": FEED,
                    "/llms.txt": LLMS, "/robots.txt": PAUSCHAL, "/posts/a/": SEITE}
            body = wege.get(self.path)
            if body is None:
                self.send_response(404)
                self.end_headers()
                return
            daten = body.encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(daten)))
            self.end_headers()
            self.wfile.write(daten)

        def log_message(self, *args):  # noqa: D102
            pass

    with socketserver.TCPServer(("127.0.0.1", 0), Handler) as server:
        port = server.server_address[1]
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            basis = f"http://127.0.0.1:{port}/"
            befunde = pruefen(basis, "posts/a/", feed=basis + "index.xml")
        finally:
            server.shutdown()
            thread.join(timeout=5)

    fehler: list[str] = []
    zustand = {b.code: b.status for b in befunde}
    if zustand.get("basis") != "erfuellt":
        fehler.append("Basis wird nicht als erreichbar gemeldet")
    if zustand.get("impressum") != "erfuellt":
        fehler.append("Impressum-Anker wird nicht erkannt")
    if zustand.get("meta") != "erfuellt":
        fehler.append("Meta ai-generated=true wird nicht erkannt")
    if zustand.get("jsonld") != "erfuellt":
        fehler.append("creditText mit KI wird nicht erkannt")
    if zustand.get("feed-kanal") != "erfuellt":
        fehler.append("Feed-Kanal wird nicht als vollständig erkannt")
    if zustand.get("feed-item") != "erfuellt":
        fehler.append("Feed-Item wird nicht als vollständig erkannt")
    if zustand.get("llms") != "erfuellt":
        fehler.append("llms.txt-Anker werden nicht erkannt")

    # Negativfall: ohne Kennzeichnung muss „offen" dastehen, nicht „erfuellt".
    class Leer(http.server.BaseHTTPRequestHandler):
        def do_GET(self):  # noqa: N802
            daten = b"<html><body><p>ohne Kennzeichnung</p></body></html>"
            self.send_response(200)
            self.send_header("Content-Length", str(len(daten)))
            self.end_headers()
            self.wfile.write(daten)

        def log_message(self, *args):  # noqa: D102
            pass

    with socketserver.TCPServer(("127.0.0.1", 0), Leer) as server:
        port = server.server_address[1]
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            leer = {b.code: b.status for b in
                    pruefen(f"http://127.0.0.1:{port}/", "posts/a/")}
        finally:
            server.shutdown()
    if leer.get("meta") != "offen":
        fehler.append("fehlende Kennzeichnung wird nicht als offen gemeldet")

    # Nicht erreichbare Basis ist ein Werkzeugfehler, kein Befund.
    erreichbar = {b.code: b.status for b in pruefen("http://127.0.0.1:1/")}
    if erreichbar.get("basis") != "fehler":
        fehler.append("nicht erreichbare Basis meldet keinen Werkzeugfehler")

    if fehler:
        for text in fehler:
            print(f"❌ Selbsttest: {text}")
        return 2
    print("✅ KI-Live-Abnahme: Meta, JSON-LD, Feed-Kanal/-Items, llms.txt und "
          "Negativfall prüfbar; nicht messbare Ebenen werden als solche "
          "gekennzeichnet.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
