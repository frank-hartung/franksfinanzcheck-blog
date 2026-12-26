#!/usr/bin/env python3
"""KI-Provenienz-Gate – die maschinenlesbare Kennzeichnung bleibt dran (#1028).

Frist `ki-vo-kennzeichnung-bestand` · fällig 02.12.2026 · Issue #1028.

BEFUND, DER DIESEN STAND NÖTIG MACHT (Nachmessung 07.11.2026)
--------------------------------------------------------------
Die Kennzeichnung lag seit dem 05.11.2026 auf vier Kanälen, und das Gate war
grün. Grün war es, weil es nicht überall hinsah. Gemessen am gebauten Bestand
(406 Seiten, Hugo 0.168.0):

  · DECKUNG  Das Gate zählte `content/posts` – 78 Seiten. Der Bau enthält
    109 reguläre Seiten ohne Entwurf. Sechs Ratgeber-Seiten unter
    `content/pillar/` deklarierten `ai-generated-scope: audio`, ohne dass
    eine Regel hinsah.
  · KANALTREUE  Regel M4 verglich das Meta-Signal gegen EINEN Anker:
    `data-ff-ki-label`, den Text-Hinweis. 84 Seiten spielten eine
    synthetische Stimme aus; 18 davon trugen überhaupt keinen sichtbaren
    Hinweis, und die übrigen 66 einen, der vom Text handelt – nicht von der
    Stimme. Maschinenlesbar deklariert, menschenlesbar unsichtbar.
  · VERBREITUNG  Der RSS-Feed – Quelle des Pinterest-Auto-Publish – verteilte
    50 Artikel, davon 45 mit `ai_generated: true`, ohne eine einzige
    Herkunftsangabe. Was die Seite kennzeichnet, ging auf dem
    Verbreitungsweg verloren.
  · ROBUSTHEIT  Ohne PyYAML starb das Gate mit `ModuleNotFoundError` und
    Exit 1. Exit 1 heißt im Deploy „Inhalts-Fund". Ein Abhängigkeitsausfall
    ist ein Werkzeugfehler und gehört über den einen Meldeweg
    (scripts/werkzeugbefund.py, C38), nicht als Traceback in den Schritt.
  · BILD  scripts/image_optimizer.py kannte `cover.ai_generated` nicht und
    hätte zu einem deklarierten KI-Original unmarkierte AVIF/WebP/JPEG-
    Geschwister erzeugt – öffentlich erreichbar, Markierung weg.

REGELN
------
M1  Auslieferung  Jede gebaute Seite trägt genau die Signale, die ihr
    Frontmatter und ihre Ausspielung hergeben: `ai-generated`,
    `ai-generated-scope`, `rel="describedby"`, Bildattribute, `creditText`.
    Geprüft wird der GEBAUTE Baum, alle Abschnitte – nicht nur posts/.
M2  Vertrag       Die Kanäle bleiben eingebunden (Vorlagen, CSS, Engine,
    Feed, Bild-Optimizer).
M3  Dateiebene     Jedes deklarierte KI-Cover trägt IPTC `DigitalSourceType`
    in der Bilddatei (scripts/ki_bild_markierung.py) UND jede
    ausgelieferte Vorlese-Tonspur ihre Herkunft im Container (ID3 bei MP3,
    RIFF-INFO bei WAV, scripts/ki_audio_markierung.py). Beides ist derselbe
    Gedanke: Die Angabe muss die DATEI überleben, sonst geht sie beim
    Herunterladen, Weiterreichen oder Spiegeln verloren.
M4  Kanaltreue    Jede deklarierte Modalität hat einen sichtbaren Anker –
    text → `data-ff-ki-label`, image → `data-ff-ki-image-label`,
    audio → `data-ff-ki-voice-label`. Und umgekehrt: kein sichtbarer Anker
    ohne Deklaration. Leser und Maschine sehen dieselbe Wahrheit.
M5  Feed          Jedes Item trägt dieselbe Angabe wie seine Seite
    (`ffki:`-Namensraum + IANA-Relation `describedby`), der Kanal selbst die
    Relation auf den Hinweis.
M6  Bild-Ableitung  Ein deklariertes KI-Original hat keine unmarkierten
    Ableitungen, und der Optimizer kennt die Ausnahme.
M7  Spiegelung    layouts/rss.xml und layouts/_default/rss.xml sind bytgleich
    (Hugo zieht je Version die eine oder andere – driftet eine, ist die
    Kennzeichnung versionsabhängig).
M9  llms.txt      Der Kanal für KI-Antwortmaschinen nennt die Herkunft:
    maschinenlesbare Kennzeichnung, Erzeugungsart in Bild und Ton,
    Betreiber-Erklärung statt Anbieterpflicht, kein Herkunftsbeweis.
    Und die Datei ist das ERZEUGNIS des Generators: Weicht sie von
    `scripts/generate_llms_txt.py` ab, ist die geprüfte Fassung nicht die
    ausgelieferte (dieselbe Logik wie M7 beim RSS-Spiegel).

SELBSTHEILUNG
-------------
`--heilen` repariert, was deterministisch reparierbar ist (Impressum-Anker,
RSS-Spiegelung, unmarkierte Bild-Ableitungen, Bestands-Drift der
`static/llms.txt`), schreibt jede Zeile in das append-only-Ledger
`data/ki_provenienz_history.jsonl` und meldet alles Übrige als Eskalation.
Eine Heilung, die eine Entscheidung erfindet, ist schlimmer als keine:
Anbieter-Auskünfte, Bildherkunft und die Belege der `menschlich`-Einträge
bleiben Menschen vorbehalten. Die llms.txt ist die Ausnahme, die keine ist:
Ihre richtige Fassung steht vor der Heilung fest – sie ist das Erzeugnis des
Generators aus demselben Live-Bestand, den M9 misst. Geschrieben wird sie
nur nach bestandener Gegenprobe (Abschnitt + alle M9-Anker), sonst geht die
alte Fassung bytegenau zurück (#1236).

`--wache` heilt, misst nach, führt das Alter der ungeklärten Register-
Einträge in `data/ki_provenienz_state.json` und sagt, was offen ist.

INHALTSBEFUND ≠ WERKZEUGFEHLER
------------------------------
Blind ist nicht rot: Fehlt ein Messwerkzeug (PyYAML, Pillow) oder bricht der
llms.txt-Generator ab, ist das W0 und Exit 2 – nie ein Kennzeichnungsbefund.
M9 warf beides zusammen; ein defekter Generator hätte denselben Deploy-Stopp
ausgelöst wie eine wirklich kennzeichnungsfreie Datei und dieselbe Reparatur
verlangt. Das Gate wurde für die Heilung nicht abgeschaltet: Ein echter
Kennzeichnungsbefund blockiert weiter (Art. 50 Abs. 2 KI-VO, Frist
02.12.2026).

Aufruf
------
    python3 scripts/ki_provenienz_gate.py                 # Befund
    python3 scripts/ki_provenienz_gate.py --gate          # Exit 1 bei Fund
    python3 scripts/ki_provenienz_gate.py --heilen        # reparieren + Beleg
    python3 scripts/ki_provenienz_gate.py --wache         # heilen, nachmessen, Altern
    python3 scripts/ki_provenienz_gate.py --selftest
    python3 scripts/ki_provenienz_gate.py --json

Exit: 0 = sauber · 1 = Fund (--gate/--wache) · 2 = Werkzeugfehler
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import tomllib
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.parse import quote, unquote, urljoin, urlsplit

ROOT = Path(__file__).resolve().parents[1]

# EIN Modulobjekt, egal wer ruft. Läuft diese Datei als Skript, liegt
# `scripts/` auf dem Pfad und der Kern heißt `ki_provenienz`; unter
# `python3 -m unittest scripts.tests.…` heißt er `scripts.ki_provenienz`.
# Zwei Namen für dieselbe Datei sind zwei Modulobjekte mit je eigenem
# Vokabular und je eigenem Cache – ein Test, der das eine patcht, prüft
# dann eine Kopie des anderen (gemessen am 07.11.2026: `kp is gate.kp`
# war False). Deshalb wird der Kern über das Paket geladen, das in beiden
# Einstiegswegen dasselbe Objekt liefert.
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
# Geschwister-Module (ki_bild_markierung, werkzeugbefund) werden top-level
# importiert und brauchen `scripts/` auf dem Pfad – unabhängig davon, wie
# DIESER Kern geladen wurde. Fehlt die Zeile, wird M3 blind und sieht aus wie
# ein Inhaltsbefund (gefunden am 07.11.2026 durch die Unit-Tests).
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))
try:
    from scripts import ki_provenienz as kp  # noqa: E402
except ImportError:  # pragma: no cover – ohne Namespace-Paket direkt laden
    import ki_provenienz as kp  # noqa: E402  (ein Wahrheitsort für Vokabular
    #                                           und Heilung)

BAU = kp.BAU
FRIST_ID = kp.FRIST_ID
FRIST_DATUM = kp.FRIST_DATUM


# --------------------------------------------------------------------------
#  Meldeweg
# --------------------------------------------------------------------------

def _melden(ebene: str, text: str, *, datei: str | None = None, titel: str | None = None) -> None:
    """Ein Befund, ein Kommando – über den einen Meldeweg des Hauses.

    Vorher druckte dieses Gate `::error title=…::` selbst. Damit fehlten der
    Fluchtschutz gegen CR/LF/`::` in Fundtexten (die Slugs stammen aus dem
    Baum, also aus PR-Inhalt) und die Teststille: Ein Unit-Test, der `main()`
    aufruft, färbte den eigenen Lauf rot (WF-E813/#815).
    """
    try:
        import github_kommando  # noqa: PLC0415
    except ImportError:  # pragma: no cover – ohne Melder trotzdem lesbar
        print(f"[{ebene}] {titel + ': ' if titel else ''}{text}")
        return
    github_kommando.annotation(ebene, text, datei=datei, titel=titel)


def _datum_heute() -> str:
    return datetime.now(timezone.utc).date().isoformat()


def _frist(root: Path = ROOT) -> str | None:
    """Fälligkeitsdatum der Frist aus data/recht-fristen.yaml.

    Zeilenweise gelesen, ohne PyYAML: Die Frist muss auch dann sichtbar
    bleiben, wenn das YAML-Werkzeug fehlt – sonst eskaliert die Wache im
    falschen Moment nicht.
    """
    pfad = root / "data" / "recht-fristen.yaml"
    try:
        zeilen = pfad.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeError):
        return None
    im_block = False
    anzahl = 0
    daten: list[str] = []
    for zeile in zeilen:
        m = re.match(r"^\s*-\s+id:\s*([^#]+?)\s*(?:#.*)?$", zeile)
        if m:
            im_block = m.group(1).strip().strip("\"'") == FRIST_ID
            if im_block:
                anzahl += 1
            continue
        if im_block:
            m = re.match(r"^\s+faellig_am:\s*[\"']?(\d{4}-\d{2}-\d{2})[\"']?\s*(?:#.*)?$", zeile)
            if m:
                daten.append(m.group(1))
    if anzahl != 1 or len(daten) != 1:
        return None
    return daten[0]


# --------------------------------------------------------------------------
#  Regeln M1–M7
# --------------------------------------------------------------------------

def _fund(regel: str, text: str, datei: str = "") -> dict:
    return {"regel": regel, "text": text, "datei": datei}


def regel_m1_m4(bau: Path, root: Path):
    """Auslieferung und Kanaltreue – über den GANZEN gebauten Baum.

    Beide Regeln teilen denselben Durchlauf, weil sie dieselbe Datei lesen:
    M1 vergleicht Frontmatter/Ausspielung mit den Maschinensignalen, M4
    dieselben Signale mit den sichtbaren Ankern. Getrennte Durchläufe wären
    zweimal dieselbe I/O und zwei Gelegenheiten, unterschiedlich zu zählen.
    """
    funde: list[dict] = []
    if not bau.is_dir():
        return [_fund("M1", f"kein Bauprodukt unter {bau}/ – Auslieferung nicht "
                            "geprüft (nach `hugo` erneut laufen lassen)")], 0, 0

    try:
        basis = _feed_basis_url(root)
    except kp.WerkzeugFehler as exc:
        return [_fund("W0", str(exc))], 0, 0
    hinweis = urljoin(basis, kp.HINWEIS_URL)
    geprueft = 0
    live = 0
    for seite in kp.seiten(root):
        if seite.entwurf:
            continue
        live += 1
        datei = bau / seite.basis / "index.html" if seite.basis else bau / "index.html"
        if not datei.is_file():
            funde.append(_fund("M1", f"{seite.basis or '/'}: kein Bauprodukt unter "
                                     f"{datei.relative_to(bau.parent)} – Auslieferung "
                                     "nicht prüfbar", str(datei)))
            continue
        try:
            html = datei.read_text(encoding="utf-8", errors="ignore")
        except OSError as exc:
            funde.append(_fund("M1", f"{seite.basis}: Bauprodukt nicht lesbar: {exc}",
                               str(datei)))
            continue
        geprueft += 1
        sig = kp.signale(html)
        erwartet = kp.erwartet(seite, sig)
        ort = str(datei)
        kennung = seite.basis or "/"

        # --- M1: Werte und Ziel im tatsächlichen Dokumentkopf -----------
        meta_soll = ["true"] if seite.ki_text else []
        if sig["meta_werte"] != meta_soll:
            funde.append(_fund("M1", f"{kennung}: ai-generated {sig['meta_werte']!r}, "
                                     f"erwartet {meta_soll!r}", ort))
        scope_soll = [",".join(erwartet)] if erwartet else []
        if sig["scope_werte"] != scope_soll:
            funde.append(_fund("M1", f"{kennung}: ai-generated-scope "
                                     f"{sig['scope_werte']!r}, erwartet {scope_soll!r}", ort))
        seiten_url = urljoin(basis, quote(seite.basis.strip("/") + "/", safe="/%:@-._~"))
        ziele = [urljoin(seiten_url, ziel) for ziel in sig["describedby_ziele"]]
        ziel_soll = [hinweis] if erwartet else []
        if ziele != ziel_soll:
            funde.append(_fund("M1", f"{kennung}: rel=\"describedby\" "
                                     f"{ziele!r}, erwartet {ziel_soll!r}", ort))

        # --- M1: Kennzeichnung am tatsächlich verwendeten Cover ---------
        if seite.ki_bild:
            original = kp.pfad_wert(seite.kopf, ("cover", "image")) or ""
            original_url = urljoin(basis, quote(original.lstrip("/"), safe="/%:@-._~"))
            bildpfad = _feed_url_pfad(original_url, basis)
            bilder = [bild for bild in sig["bilder"] if bildpfad and
                      _feed_url_pfad(urljoin(seiten_url, bild.get("src", "")), basis,
                                     query_erlaubt=True) == bildpfad]
            if (len(bilder) != 1 or bilder[0].get("data-ai-generated") != "true"
                    or (seite.quellentyp and
                        bilder[0].get("data-digital-source-type") != seite.quellentyp)
                    or "srcset" in bilder[0]):
                funde.append(_fund("M1", f"{kennung}: KI-Cover fehlt, zeigt nicht auf das "
                                         "Original oder trägt falsche Bildattribute/srcset", ort))

        # --- M1: Article-Schema darf nicht durch Weglassen verschwinden --
        if seite.abschnitt in ("posts", "pillar"):
            if sig["json_fehler"] or len(sig["artikel"]) != 1:
                funde.append(_fund("M1", f"{kennung}: genau ein gültiges Article-JSON-LD "
                                         "im Dokumentkopf erwartet", ort))
            else:
                credit = sig["artikel"][0].get("creditText")
                credit = credit if isinstance(credit, str) else ""
                for modalitaet, text in (("text", "Mit KI erstellt"),
                                         ("image", "Cover mit KI erstellt"),
                                         ("audio", "Tonspur maschinell erzeugt")):
                    if modalitaet in erwartet and text not in credit:
                        funde.append(_fund("M1", f"{kennung}: Article-Schema ohne creditText "
                                                 f"zur Modalität {modalitaet}", ort))

        # --- M4: Kanaltreue je Modalität --------------------------------
        for modalitaet in erwartet:
            if not sig["anker"][modalitaet]:
                funde.append(_fund("M4", f"{kennung}: Modalität „{modalitaet}“ ist "
                                         "maschinenlesbar deklariert, hat aber keinen "
                                         f"sichtbaren Anker ({kp.ANKER[modalitaet]})", ort))
        for modalitaet, anker in kp.ANKER.items():
            if sig["anker_vorhanden"][modalitaet] and modalitaet not in erwartet:
                funde.append(_fund("M4", f"{kennung}: sichtbarer Anker {anker} ohne "
                                         f"deklarierte Modalität „{modalitaet}“", ort))
    return funde, geprueft, live


def regel_m2(root: Path):
    """Vertrag der Vorlagen: die Kanäle müssen eingebunden bleiben."""
    funde = []
    for v in kp.kanal_vertrag(root):
        if v.regel != "M2":
            continue
        datei = root / v.datei
        if not datei.is_file():
            funde.append(_fund("M2", f"{v.datei} fehlt", v.datei))
        elif v.nadel not in datei.read_text(encoding="utf-8", errors="ignore"):
            funde.append(_fund("M2", f"{v.datei}: {v.meldung}", v.datei))
    return funde


def regel_m3(root: Path, *, werkzeug_blind: bool = False):
    """Maschinenlesbare Markierung IN den deklarierten KI-Bilddateien."""
    try:
        import ki_bild_markierung  # noqa: PLC0415
    except ImportError as exc:
        if werkzeug_blind:
            # W0 trägt die Meldung bereits – und zwar mit der richtigen
            # Bedeutung (Exit 2, Werkzeugfehler). Ein zweiter Fund unter M3
            # hieße „Inhaltsbefund" und würde die Ursache verwischen (C33).
            return [], True
        return [_fund("M3", f"ki_bild_markierung.py nicht ladbar – IPTC-Feld in der "
                            f"Bilddatei nicht prüfbar: {exc}")], True
    try:
        _, fehler = ki_bild_markierung.pruefen(root)
    except (OSError, ValueError) as exc:
        return [_fund("M3", f"Bildbestand nicht lesbar: {exc}")], True
    except Exception as exc:  # pragma: no cover – blind melden, nie still grün
        return [_fund("M3", f"Bildbestand nicht prüfbar ({type(exc).__name__}: {exc})")], True
    return [_fund("M3", f) for f in fehler], False


def _feed_basis_url(root: Path) -> str:
    """Produktionsbasis aus Hugos Konfiguration, nicht aus dem zu prüfenden Feed."""
    try:
        with (root / "hugo.toml").open("rb") as datei:
            basis = tomllib.load(datei).get("baseURL")
        if not isinstance(basis, str):
            raise ValueError("baseURL fehlt")
        url = urlsplit(basis)
        if (url.scheme.lower() not in ("http", "https") or not url.hostname
                or url.username is not None or url.password is not None
                or url.query or url.fragment or not url.path.endswith("/")):
            raise ValueError("baseURL ist keine absolute Basis-URL mit abschließendem /")
        _ = url.port  # ungültige Portangaben dürfen nicht unbemerkt bleiben
        return basis
    except (OSError, ValueError, tomllib.TOMLDecodeError) as exc:
        raise kp.WerkzeugFehler(f"Hugo-baseURL nicht verlässlich lesbar: {exc}") from exc


def _feed_url_pfad(url: str, basis: str, *, query_erlaubt: bool = False) -> str | None:
    """URL nur bei exakter Herkunft und eindeutigem Pfad zuordnen.

    Query-Parameter sind nur am Link erlaubt (Pinterest-UTM), nicht an der
    stabilen GUID. Ein gleicher letzter Slug auf fremdem Host oder unter einem
    anderen Pfad ist ausdrücklich keine Identität.
    """
    try:
        teile, grund = urlsplit(url), urlsplit(basis)
        if (teile.scheme.lower() != grund.scheme.lower()
                or teile.netloc.lower() != grund.netloc.lower()
                or teile.username is not None or teile.password is not None
                or teile.fragment or (teile.query and not query_erlaubt)):
            return None
        _ = teile.port
        pfad = unquote(teile.path, errors="strict")
        basis_pfad = unquote(grund.path, errors="strict")
    except (TypeError, UnicodeError, ValueError):
        return None
    if (not pfad.startswith(basis_pfad) or "\\" in pfad or "//" in pfad
            or any(t in (".", "..") for t in pfad.split("/"))):
        return None
    return pfad.rstrip("/") or "/"
def regel_m3_audio(bau: Path, root: Path, *, werkzeug_blind: bool = False):
    """M3 (Ton): Die Herkunft steht IN der Tonspur, nicht nur auf der Seite.

    BEFUND 13.11.2026 – die Lücke, die sieben Kanäle nicht sahen:
    Der Blog liefert vorab erzeugte Vorlese-Tonspuren aus (synthetische
    Stimme, /audio/articles/*.mp3). Die Seite kennzeichnet das sichtbar und
    maschinenlesbar – die DATEI enthielt keine einzige Angabe. Wer sie
    herunterlädt oder weiterreicht, hält synthetische Sprache ohne
    Herkunft in der Hand. Für Bilder gab es diesen Weg seit dem 05.11.2026
    (`ki_bild_markierung.py`), für Ton fehlte er.

    Gemessen wird am AUSGELIEFERTEN Bauprodukt (`public/audio/articles`),
    nicht am Quellbaum: Nur was dort liegt, kommt beim Leser an. Liegt in
    diesem Lauf keine Tonspur vor, ist das kein Fund (Audio ist Zusatz-
    fläche) – aber es wird gezählt und berichtet, damit „0 geprüft" nicht
    wie „0 Probleme" aussieht.
    """
    try:
        import ki_audio_markierung  # noqa: PLC0415
    except ImportError as exc:
        if werkzeug_blind:
            return [], True, 0
        return ([_fund("M3", f"ki_audio_markierung.py nicht ladbar – Markierung in "
                             f"der Tonspur nicht prüfbar: {exc}")], True, 0)
    verzeichnis = Path(bau) / "audio" / "articles"
    try:
        befunde, fehler = ki_audio_markierung.pruefen(verzeichnis)
    except Exception as exc:  # pragma: no cover – blind melden, nie still grün
        return ([_fund("M3", f"Tonspur-Bestand nicht prüfbar "
                             f"({type(exc).__name__}: {exc})")], True, 0)
    return [_fund("M3", f) for f in fehler], False, len(befunde)


def regel_m5(bau: Path, root: Path):
    """Jedes Feed-Item an SEINER gebauten Seite und seinen Werten messen."""
    funde = []
    pfad = Path(bau) / "index.xml"
    if not pfad.is_file():
        if bau.is_dir():
            funde.append(_fund("M5", f"kein Feed unter {pfad} – Verbreitungsweg nicht "
                                     "prüfbar"))
        return funde, 0, []
    try:
        basis = _feed_basis_url(root)
    except kp.WerkzeugFehler as exc:
        return [_fund("W0", str(exc))], 0, []
    try:
        items, kanal_ziele = kp.feed_daten(pfad)
    except kp.WerkzeugFehler as exc:
        return [_fund("M5", str(exc))], 0, []

    hinweis = urljoin(basis, kp.HINWEIS_URL)
    if kanal_ziele != [hinweis]:
        funde.append(_fund("M5", "Kanal-Ebene: genau ein atom:link rel=\"describedby\" "
                                 f"auf {hinweis} erwartet, erhalten {kanal_ziele!r}"))

    seiten: dict[str, list[kp.Seite]] = {}
    for seite in kp.seiten(root):
        if seite.entwurf or seite.abschnitt != "posts":
            continue
        seiten_url = urljoin(basis, quote(seite.basis.strip("/") + "/", safe="/%:@-._~"))
        key = _feed_url_pfad(seiten_url, basis)
        if key is not None:
            seiten.setdefault(key, []).append(seite)
    if not items and any(
            not kp.wahr(kp.pfad_wert(s.kopf, ("hiddenInRss",)))
            and (bau / s.basis / "index.html").is_file()
            for gruppe in seiten.values() for s in gruppe):
        funde.append(_fund("M5", "Feed ist leer, obwohl sichtbare gebaute Artikel existieren"))

    geprueft = 0
    ohne_seite: list[str] = []
    gesehen: set[str] = set()
    for item in items:
        kennung = item["guid"] or "ohne GUID"
        guids, links = item["guids"], item["links"]
        guid = _feed_url_pfad(guids[0], basis) if len(guids) == 1 else None
        link = (_feed_url_pfad(links[0], basis, query_erlaubt=True)
                if len(links) == 1 else None)
        kandidaten = seiten.get(guid, []) if guid else []
        if not guid or guid != link or len(kandidaten) != 1 or guid in gesehen:
            ohne_seite.append(f"{item['slug'] or '–'} ← {kennung}")
            funde.append(_fund("M5", f"{kennung}: GUID und Link müssen eindeutig auf "
                                     "dieselbe gebaute eigene Artikelseite zeigen; "
                                     "fremder Host, anderer Pfad, Dublette oder "
                                     "fehlende/mehrdeutige Zuordnung"))
            continue
        gesehen.add(guid)
        seite = kandidaten[0]
        gebaut = bau / seite.basis / "index.html" if seite.basis else bau / "index.html"
        if not gebaut.is_file():
            ohne_seite.append(f"{item['slug'] or '–'} ← {kennung}")
            funde.append(_fund("M5", f"{kennung}: zugeordnete Seite ist nicht gebaut"))
            continue
        geprueft += 1
        html = gebaut.read_text(encoding="utf-8", errors="strict")
        erwartet = kp.erwartet(seite, kp.signale(html))
        scopes = [",".join(erwartet)] if erwartet else []
        if item["scopes"] != scopes:
            funde.append(_fund("M5", f"{kennung}: ffki:ai-generated-scope "
                                     f"{item['scopes']!r}, erwartet {scopes!r}"))
        ki_werte = ["true"] if "text" in erwartet else []
        if item["ai_werte"] != ki_werte:
            funde.append(_fund("M5", f"{kennung}: ffki:ai-generated "
                                     f"{item['ai_werte']!r}, erwartet {ki_werte!r}"))
        ziele = [hinweis] if erwartet else []
        if item["describedby_ziele"] != ziele:
            funde.append(_fund("M5", f"{kennung}: atom:link rel=\"describedby\" "
                                     f"{item['describedby_ziele']!r}, erwartet {ziele!r}"))

        # ffki ist eine Betreiber-Erweiterung und wird nicht von jedem
        # Empfänger verstanden. Ein früher lesbarer Fallback im tatsächlich
        # gebauten RSS-Text verbessert die Weitergabe, beweist aber NICHT,
        # dass Pinterest ihn übernimmt oder anzeigt.
        beschreibungen = item["descriptions"]
        if len(beschreibungen) != 1 or not beschreibungen[0]:
            funde.append(_fund("M5", f"{kennung}: genau eine nichtleere description erwartet"))
        else:
            beschreibung = beschreibungen[0]
            if len(beschreibung) > 500:
                funde.append(_fund("M5", f"{kennung}: Feed-description ist länger als "
                                         f"500 Zeichen ({len(beschreibung)}); "
                                         "geschützte Angaben nicht abschneiden"))
            if any(beschreibung.count(hinweis) > 1
                   for hinweis in (kp.SOCIAL_TEXT, kp.SOCIAL_BILD)):
                funde.append(_fund("M5", f"{kennung}: doppelter Herkunftshinweis in "
                                         "der Feed-description"))
            if beschreibung.startswith("*Werbung | "):
                beschreibung = beschreibung[len("*Werbung | "):]
            soll = kp.social_hinweis("", ki_text=seite.ki_text, ki_bild=seite.ki_bild)
            if soll and not beschreibung.startswith(soll):
                funde.append(_fund("M5", f"{kennung}: lesbarer Herkunftshinweis am Anfang "
                                         f"der Feed-description fehlt ({soll})"))
            if ((not seite.ki_text and kp.SOCIAL_TEXT in beschreibung)
                    or (not seite.ki_bild and kp.SOCIAL_BILD in beschreibung)):
                funde.append(_fund("M5", f"{kennung}: description behauptet eine nicht "
                                         "deklarierte Text- oder Cover-Herkunft"))

        credits = item["freie_credits"] + [c for m in item["medien"] for c in m["credits"]]
        ki_credits = [c for c in credits if c["rolle"] == "digitalsourcetype"
                      or c["schema"] == kp.IPTC_VOKABULAR]
        # algorithmicMedia beschreibt den deterministischen Renderer, nicht
        # ein mit trainierten Modellen erzeugtes KI-Cover. Dieser belegte Typ
        # ist auch ohne cover.ai_generated zulässig, muss aber ebenso exakt
        # am tatsächlichen Feed-Bild stehen. Trainierte Typen ohne Deklaration
        # und algorithmicMedia mit KI-Bild-Deklaration bleiben Widersprüche.
        widerspruch = (seite.quellentyp and
                       ((not seite.ki_bild and seite.quellentyp != "algorithmicMedia")
                        or (seite.ki_bild and seite.quellentyp == "algorithmicMedia")))
        if widerspruch:
            funde.append(_fund("M5", f"{kennung}: IPTC-Erzeugungsart widerspricht der KI-Cover-Deklaration"))
        elif seite.quellentyp:
            original = kp.pfad_wert(seite.kopf, ("cover", "image")) or ""
            bild_url = urljoin(basis, quote(original.lstrip("/"), safe="/%:@-._~"))
            bild = _feed_url_pfad(bild_url, basis)
            medien = [m for m in item["medien"]
                      if bild and _feed_url_pfad(m["url"], basis) == bild]
            erwartet_credit = {"wert": seite.quellentyp, "rolle": "digitalsourcetype",
                               "schema": kp.IPTC_VOKABULAR}
            if (len(medien) != 1 or medien[0]["credits"] != [erwartet_credit]
                    or ki_credits != [erwartet_credit]):
                funde.append(_fund("M5", f"{kennung}: media:credit muss mit Rolle, "
                                         "IPTC-Schema und belegtem Wert am tatsächlichen "
                                         "Cover-media:content stehen"))
        elif ki_credits:
            funde.append(_fund("M5", f"{kennung}: IPTC-Feedangabe ohne belegte KI-Bildart"))
    return funde, geprueft, ohne_seite


def regel_m6(root: Path):
    """Keine unmarkierte Kopie eines deklarierten KI-Originals."""
    funde = []
    for v in kp.kanal_vertrag(root):
        if v.regel != "M6":
            continue
        datei = root / v.datei
        if not datei.is_file():
            funde.append(_fund("M6", f"{v.datei} fehlt", v.datei))
        elif v.nadel not in datei.read_text(encoding="utf-8", errors="ignore"):
            # Die Nadel steht im Vertrag (ki_provenienz.kanal_vertrag) und wird
            # hier gelesen, nicht ein zweites Mal abgetippt: Zwei Abschriften
            # derselben Bedingung sind genau der Drift, den M2 verhindern soll.
            funde.append(_fund("M6", f"{v.datei}: {v.meldung}", v.datei))
    for seite, rel in kp.unmarkierte_ableitungen(root):
        funde.append(_fund("M6", f"{seite.slug}: static/{rel} ist eine öffentlich "
                                 "erreichbare Ableitung eines deklarierten KI-Originals "
                                 "und trägt dessen IPTC-Markierung nicht", f"static/{rel}"))
    for seite, rel in kp.social_ableitungen(root):
        funde.append(_fund("M6", f"{seite.slug}: static/{rel} ist eine mögliche ältere "
                                 "Social-Variante des KI-Covers; Herkunft und Markierung "
                                 "gesondert prüfen oder Datei bewusst entfernen", f"static/{rel}"))
    return funde


# Die Angaben, ohne die ein Sprachmodell den Korpus falsch einordnet, stehen
# als Vokabular in `ki_provenienz.py` – dieselbe Liste ist dort die
# Abnahmegrenze der Heilung (`_llms_heilen`). Zwei Kopien würden
# auseinanderlaufen: Die Prüfung forderte dann einen Anker, den die Heilung
# nicht kennt, oder umgekehrt.
LLMS_ANKER = kp.LLMS_ANKER
LLMS_ABSCHNITT = kp.LLMS_ABSCHNITT


def regel_m9(root: Path):
    """M9 – llms.txt: Auch der Kanal für Sprachmodelle sagt, was KI ist.

    Warum das ein Kanal ist und nicht Kosmetik: `llms.txt` wird von
    KI-Antwortmaschinen gelesen, bevor sie eine Seite zitieren. Stand dort
    nur „diese Datei hilft beim Zitieren", erfuhr das System das Wichtigste
    nicht – dass ein Teil der Texte maschinell entsteht, dass Titelbilder
    ihre Erzeugungsart in der Datei tragen und dass diese Angaben vom
    Betreiber stammen. Genau die Zielgruppe, die Art. 50 Abs. 2 im Blick
    hat (Maschinen, die Inhalte weiterverarbeiten), war der einzige Kanal
    ohne Aussage (#1028).
    """
    datei = root / "static" / "llms.txt"
    if not datei.is_file():
        return [_fund("M9", "static/llms.txt fehlt – der Kanal für "
                            "KI-Antwortmaschinen ist nicht prüfbar", "static/llms.txt")]
    try:
        text = datei.read_text(encoding="utf-8")
    except OSError as exc:
        return [_fund("M9", f"static/llms.txt nicht lesbar: {exc}", "static/llms.txt")]
    if LLMS_ABSCHNITT not in text:
        return [_fund("M9", "static/llms.txt hat keinen Abschnitt zur "
                            "KI-Kennzeichnung (`generate_llms_txt.py` laufen lassen)",
                      "static/llms.txt")]
    # Zeilenumbrüche sind Formatierung, nicht Inhalt: Ein Satz, der über
    # zwei Zeilen läuft, ist derselbe Satz. Ohne diese Normalisierung wäre
    # die Prüfung eine Layout-Wache (und schlug genau so fehl).
    flach = " ".join(text.split())
    fehlend = [grund for anker, grund in LLMS_ANKER if " ".join(anker.split()) not in flach]
    if fehlend:
        return [_fund("M9", "static/llms.txt " + "; ".join(fehlend),
                      "static/llms.txt")]
    # Der Generator ist die Quelle: Weicht die Datei ab, ist die geprüfte
    # Fassung nicht die ausgelieferte (dieselbe Logik wie M7 beim RSS-Spiegel).
    # Gemessen wird über `kp.llms_drift()` – denselben Weg, den die Heilung
    # nimmt (eine Messung, keine zwei Wahrheiten). `unmessbar` heißt:
    # Prüfliage des Selbsttests; der Generator rechnet aus dem echten
    # Repo-Baum, eine Messung gegen ein Fixture wäre immer rot und damit
    # wertlos.
    # `fehlend` kann hier nicht ankommen: Ohne Datei meldet M9 weiter oben
    # bereits „Kanal nicht prüfbar" und gibt nicht „weicht ab" aus.
    drift = kp.llms_drift(root)
    if drift == "drift":
        return [_fund("M9", "static/llms.txt weicht vom Generator ab – die geprüfte "
                            "Fassung ist nicht die ausgelieferte "
                            "(`generate_llms_txt.py` laufen lassen)", "static/llms.txt")]
    if drift == "werkzeug":
        # Blind ≠ rot: Ein Generator, der nicht läuft, ist ein Messausfall
        # (Exit 2) und kein Kennzeichnungsbefund. Bis 17.11.2026 warf M9
        # beides zusammen – ein defekter Generator hätte denselben
        # Deploy-Stopp ausgelöst wie eine wirklich kennzeichnungsfreie Datei
        # und dieselbe Reparatur verlangt (#1236: echte Inhaltsbefunde von
        # technischen Werkzeugfehlern trennen).
        return [_fund("W0", f"Drift-Prüfung der llms.txt nicht möglich – "
                            f"{kp.LLMS_GENERATOR} bricht ab. Regel M9 "
                            "ist blind, nicht grün.", "static/llms.txt")]
    return []


def regel_m7(root: Path):
    """Beide RSS-Vorlagen bytgleich – sonst hängt die Kennzeichnung an Hugo."""
    abweichung = kp.rss_spiegel_abweichung(root)
    if not abweichung:
        return []
    if abweichung == "beide":
        return [_fund("M7", f"{kp.RSS_QUELLE} und {kp.RSS_SPIEGEL} unterscheiden sich "
                            "und tragen beide den Herkunfts-Kanal – welche Fassung gilt, "
                            "ist eine Entscheidung (kein Heilauftrag)", kp.RSS_SPIEGEL)]
    quelle, spiegel = ((kp.RSS_QUELLE, kp.RSS_SPIEGEL) if abweichung == "quelle"
                       else (kp.RSS_SPIEGEL, kp.RSS_QUELLE))
    return [_fund("M7", f"{spiegel} weicht von {quelle} ab – die Kennzeichnung im Feed "
                        "hängt damit an der Hugo-Version (`--heilen` gleicht an)",
                  spiegel)]


# --------------------------------------------------------------------------
#  Gesamtdurchlauf
# --------------------------------------------------------------------------

def main_exit_werkzeug(funde: list[dict]) -> int:
    """Exit-Code für einen Befundssatz: 2 bei ausgefallener Messung, sonst 1/0.

    Ein Werkzeugfehler ist KEIN Inhaltsbefund (C33/C38). Wer das verwechselt,
    jagt einen kaputten Messlauf wie einen roten Artikel.
    """
    if any(f["regel"] == "W0" for f in funde):
        return 2
    return 1 if funde else 0


def pruefen(root: Path = ROOT, bau: Path | None = None, *, nur_quelle: bool = False):
    """(funde, gepruefte_seiten, kennzahlen) – niemals ein Traceback.

    `nur_quelle` prüft ausschließlich, was keinen Build braucht (M2 Vertrag,
    M3 Bilddatei, M6 Ableitungen, M7 Spiegelung). Das ist der Modus für den
    Selbstheilungs-Schritt VOR dem Build im Deploy: Ein Heillauf, der mangels
    Bauprodukt „kein Bauprodukt" als Fund meldet, würde jeden Deploy stoppen –
    Vorbild ist `fixkosten_kompass_guard.py --source-only`.
    """
    bau = bau or (root / BAU if root == ROOT else root / BAU)
    funde: list[dict] = []
    kennzahlen: dict[str, object] = {}

    fehlende = kp.abhaengigkeiten(root)
    if fehlende:
        # Blind ist nicht grün: Ohne PyYAML/Pillow sind Bild-Register und
        # IPTC-Feld nicht messbar. Das ist ein Werkzeugfehler (Exit 2), kein
        # Inhalts-Fund – und gehört über den einen Meldeweg (C38).
        funde.append(_fund("W0", "Messwerkzeug fehlt: " + "; ".join(fehlende) +
                           " – Regeln M3/M6 sind blind. Installation: "
                           "pip install -r requirements-ci.txt"))
        kennzahlen["werkzeug_blind"] = fehlende

    geprueft = 0
    feed_items = 0
    live = sum(1 for s in kp.seiten(root) if not s.entwurf)
    if not nur_quelle:
        m14, geprueft, live = regel_m1_m4(bau, root)
        funde += m14
    funde += regel_m2(root)
    m3, m3_blind = regel_m3(root, werkzeug_blind=bool(fehlende))
    funde += m3
    ton_funde, ton_blind, ton_geprueft = regel_m3_audio(bau, root,
                                                       werkzeug_blind=bool(fehlende))
    funde += ton_funde
    m3_blind = m3_blind or ton_blind
    feed_ohne_seite: list[str] = []
    if not nur_quelle:
        m5, feed_items, feed_ohne_seite = regel_m5(bau, root)
        funde += m5
    funde += regel_m6(root)
    funde += regel_m7(root)
    try:
        anzahl_ungeklaert = len(kp.ungeklaert(root))
    except kp.WerkzeugFehler as exc:
        funde.append(_fund("W0", str(exc)))
        anzahl_ungeklaert = None
    funde += regel_m9(root)

    kennzahlen.update({
        "nur_quelle": nur_quelle,
        "seiten_live": live,
        "seiten_geprueft": geprueft,
        "feed_items_geprueft": feed_items,
        "feed_items_ohne_seite": feed_ohne_seite,
        "abschnitte": sorted({s.abschnitt for s in kp.seiten(root)}),
        "ki_originale": len(kp.ki_originale(root)),
        "ungeklaert": anzahl_ungeklaert,
        "m3_blind": m3_blind,
        "tonspuren_geprueft": ton_geprueft,
    })
    return funde, geprueft, kennzahlen


# --------------------------------------------------------------------------
#  Selbstheilung und Wache
# --------------------------------------------------------------------------

def heilen(root: Path = ROOT, *, trocken: bool = False, bau: Path | None = None,
           nur_quelle: bool = False) -> dict:
    """Erst reparieren, dann nachmessen – und beides sagen."""
    ergebnis = kp.heilen(root, trocken=trocken)
    funde, geprueft, kennzahlen = pruefen(root, bau, nur_quelle=nur_quelle)
    ergebnis.update({"funde_nachher": funde, "geprueft": geprueft,
                     "kennzahlen": kennzahlen})
    return ergebnis


def wache(root: Path = ROOT, *, trocken: bool = False, bau: Path | None = None,
          nur_quelle: bool = False, heute: str | None = None) -> dict:
    """Dauerlauf: heilen, nachmessen, Alter der offenen Punkte führen.

    Das Alter ist der Teil, der aus einer Warteschlange eine Wache macht:
    Ein ungeklärter Register-Eintrag, der 30 Tage vor der Frist noch offen
    ist, wird benannt – statt täglich grün durchzugehen.
    """
    ergebnis = heilen(root, trocken=trocken, bau=bau, nur_quelle=nur_quelle)
    heute = heute or _datum_heute()
    try:
        state = kp.state_lesen(root)
    except kp.WerkzeugFehler as exc:
        ergebnis["funde_nachher"].append(_fund("W0", str(exc), kp.STATE))
        ergebnis["state"] = {}
        ergebnis["state_geaendert"] = False
        ergebnis["lage"] = {"frist": _frist(root), "tage_bis_frist": None,
                            "ungeklaert": None, "aeltester_eintrag": "",
                            "aeltester_alter_tage": None,
                            "zuletzt_geaendert": None, "revision": ""}
        return ergebnis
    # Nicht die gelesene Referenz verändern: Der Vergleich unten entscheidet,
    # ob der versionierte Zustand bei einem tatsächlichen Befundwechsel schreibt.
    erstmals: dict[str, str] = dict(state["ungeklaert_erstmals"])
    try:
        ungeklaert = kp.ungeklaert(root)
    except kp.WerkzeugFehler as exc:
        # Die Quelle ist nicht messbar. Keinen einzigen alten offenen Eintrag
        # als „geklärt“ löschen und keinen neuen Zustand persistieren – auch
        # wenn das Register erst nach der ersten Messung beschädigt wurde.
        if not any(f.get("regel") == "W0" and f.get("text") == str(exc)
                   for f in ergebnis["funde_nachher"]):
            ergebnis["funde_nachher"].append(_fund("W0", str(exc)))
        ergebnis["state"] = state
        ergebnis["state_geaendert"] = False
        ergebnis["lage"] = {"frist": _frist(root), "tage_bis_frist": None,
                            "ungeklaert": None, "aeltester_eintrag": "",
                            "aeltester_alter_tage": None,
                            "zuletzt_geaendert": state.get("zuletzt_geaendert"),
                            "revision": state.get("revision", "")}
        return ergebnis
    # Aus dem Register verschwunden ≠ geklärt: PRs können Einträge löschen,
    # ohne eine menschliche Prüfung oder die Herkunft nachgewiesen zu haben.
    # Alte Fälle bleiben sichtbar, bis der Betreiber nach dokumentierter
    # Entscheidung Register UND Zustand bewusst berichtigt.
    entfernt = sorted(set(erstmals) - set(ungeklaert))
    ungeklaert = sorted(set(ungeklaert) | set(entfernt))
    for slug in ungeklaert:
        erstmals.setdefault(slug, heute)

    # Ältester Eintrag = kleinestes Erst-Datum. Nicht „größtes Alter > 0":
    # Am ersten Tag ist jedes Alter 0, und dann bliebe der Eintrag namenlos –
    # die Eskalation könnte nichts benennen.
    aeltester = ""
    alter_tage = 0
    if erstmals:
        aeltester = min(erstmals, key=lambda s: erstmals[s])
        try:
            alter_tage = (date.fromisoformat(heute)
                          - date.fromisoformat(erstmals[aeltester])).days
        except ValueError:
            alter_tage = 0

    kalender_frist = _frist(root)
    frist = FRIST_DATUM
    frist_fehler = kalender_frist != FRIST_DATUM
    # Eine versehentliche Verschiebung im Kalender darf die Wache nicht
    # beruhigen. Der gemeinsame Schutzvertrag bleibt maßgeblich, bis eine
    # neue Rechtslage bewusst in BEIDEN Quellen reviewt wurde.
    tage_bis_frist = (date.fromisoformat(frist) - date.fromisoformat(heute)).days
    if frist_fehler:
        ergebnis["funde_nachher"].append(
            _fund("W0", f"Frist {FRIST_ID} fehlt, ist uneindeutig oder weicht vom "
                        f"Schutzvertrag {FRIST_DATUM} ab; Eskalation nutzt den Schutzvertrag",
                  "data/recht-fristen.yaml"))

    eskalation = list(ergebnis.get("eskalation") or [])
    if ungeklaert and tage_bis_frist is not None and tage_bis_frist <= 30:
        eskalation.append({
            "grund": "register",
            "datei": "data/ki_kennzeichnung.yaml",
            "text": f"{len(ungeklaert)} Fälle aus Register und Wachzustand sind "
                    f"{tage_bis_frist} Tage vor der Frist ({frist}) ungeklärt – "
                    f"ältester seit {alter_tage} Tagen ({aeltester}). Ob ein Mensch "
                    "die redaktionelle Verantwortung übernommen hat, weiß nur "
                    "der Betreiber."})
    if entfernt:
        eskalation.append({
            "grund": "register-entfernt",
            "datei": str(kp.STATE),
            "text": "Nicht mehr im Register, aber weiterhin im Wachzustand: "
                    + ", ".join(entfernt)
                    + ". Nur nach dokumentierter Klärung bewusst berichtigen.",
        })

    neu = {
        "frist": frist,
        "ungeklaert_erstmals": erstmals,
        "funde": len(ergebnis["funde_nachher"]),
    }
    # NUR Dauerzustand wird verglichen und geschrieben. Abgeleitete Zahlen
    # (Alter in Tagen, Tage bis zur Frist) ändern sich täglich, ohne dass sich
    # am Bestand etwas geändert hätte – stünden sie im Vergleich, würde die
    # Wache jeden Tag committen und damit genau die Betriebsblindheit
    # trainieren, gegen die dieses Gate existiert (Lehre aus der Befundakte,
    # 06.11.2026: „sonst committete der Bot die Uhr statt des Befunds").
    # Sie werden zur Laufzeit gerechnet und nur berichtet, nie gespeichert.
    alt = {k: state.get(k) for k in neu}
    geaendert = alt != neu and not frist_fehler
    if geaendert:
        state.update(neu)
        state["zuletzt_geaendert"] = heute
        state["revision"] = ergebnis.get("revision", "")
        if not trocken:
            kp.state_schreiben(root, state)
    if not trocken and ergebnis["eingriffe"]:
        # Belegzeilen nur für echte Eingriffe – ein Lauf ohne Eingriff hat
        # nichts zu belegen und soll das Ledger nicht blähen.
        kp.ledger(root, {"schritt": "wache", "revision": state.get("revision", ""),
                         "eingriffe": len(ergebnis["eingriffe"]),
                         "eskalationen": len(eskalation),
                         "funde": len(ergebnis["funde_nachher"]),
                         "ungeklaert": len(ungeklaert)})
    ergebnis["eskalation"] = eskalation
    ergebnis["state"] = state
    ergebnis["state_geaendert"] = geaendert
    #: Berichtslage – zur Laufzeit gerechnet, nie gespeichert.
    ergebnis["lage"] = {
        "frist": frist,
        "tage_bis_frist": tage_bis_frist,
        "ungeklaert": len(ungeklaert),
        "aeltester_eintrag": aeltester,
        "aeltester_alter_tage": alter_tage,
        "zuletzt_geaendert": state.get("zuletzt_geaendert"),
        "revision": state.get("revision", ""),
    }
    return ergebnis


# --------------------------------------------------------------------------
#  Ausgabe
# --------------------------------------------------------------------------

def bericht(funde, kennzahlen, *, json_format: bool = False) -> str:
    if json_format:
        return json.dumps({"kennzahlen": kennzahlen, "funde": funde},
                          ensure_ascii=False, indent=2, default=str)
    if kennzahlen.get("nur_quelle"):
        zeilen = [f"KI-Provenienz (Quelle, ohne Build): "
                  f"{len(kennzahlen.get('abschnitte', []))} Abschnitte, "
                  f"{kennzahlen.get('ki_originale', 0)} deklarierte KI-Cover, "
                  f"{len(funde)} Fund(e)."]
    else:
        zeilen = [
            f"KI-Provenienz: {kennzahlen.get('seiten_geprueft', 0)} von "
            f"{kennzahlen.get('seiten_live', 0)} gebauten Seiten geprüft "
            f"({len(kennzahlen.get('abschnitte', []))} Abschnitte), "
            f"{kennzahlen.get('feed_items_geprueft', 0)} Feed-Items, "
            f"{kennzahlen.get('tonspuren_geprueft', 0)} Tonspur(en), "
            f"{len(funde)} Fund(e).",
        ]
    for f in funde:
        _melden("error", f["text"], datei=f.get("datei") or None,
                titel=f"KI-Provenienz {f['regel']}")
    if not funde and kennzahlen.get("nur_quelle"):
        # Nicht „alle Kanäle" behaupten, wenn der Build gar nicht geprüft wurde.
        zeilen.append("✅ Quellen sauber: Vorlagenvertrag, Impressum-Anker, "
                      "RSS-Spiegelung und Bild-Ableitungen stimmen. "
                      "Die ausgelieferten Seiten prüft M1/M4/M5 nach dem Build.")
    elif not funde:
        zeilen.append("✅ Geprüfte lokale Betreiberangaben im Bauprodukt sind "
                      "konsistent (Meta, Schema, Feed, deklarierte Cover und "
                      "Hinweismarker). Kein Herkunfts-, Anbieter- oder "
                      "Live-Nachweis; externe Plattformen sind separat zu prüfen.")
        zeilen.append("✅ Maschinenlesbare Kennzeichnung liegt auf allen Kanälen: "
                      "Meta + scope + describedby im Kopf, creditText und digitalSourceType "
                      "im Schema, Bildattribut und IPTC-Feld in der Bilddatei, Herkunft in "
                      "Tonspur und Feed – und jede Modalität hat einen sichtbaren Anker.")
    return "\n".join(zeilen)


def wachenbericht(ergebnis: dict) -> str:
    lage = ergebnis.get("lage") or {}
    zeilen = ["## KI-Provenienz – Wache (#1028)", ""]
    eingriffe = ergebnis.get("eingriffe") or []
    eskalation = ergebnis.get("eskalation") or []
    zeilen.append(f"- Selbstheilung: **{len(eingriffe)} Eingriff(e)**, "
                  f"{len(eskalation)} Eskalation(en)")
    for e in eingriffe:
        zeilen.append(f"  - geheilt `{e.get('datei')}`: {e.get('text')}")
    for e in eskalation:
        zeilen.append(f"  - ⚠️ braucht Menschen ({e.get('grund')}) `{e.get('datei')}`: "
                      f"{e.get('text')}")
    zeilen.append(f"- Funde nach der Heilung: **{len(ergebnis.get('funde_nachher') or [])}**")
    if lage:
        zeilen.append(f"- Frist: {lage.get('frist') or 'unbekannt'} "
                      f"({lage.get('tage_bis_frist')} Tage)")
        zeilen.append(f"- Ungeklärte Fälle aus Register und Wachzustand: {lage.get('ungeklaert')} "
                      f"(ältester {lage.get('aeltester_alter_tage')} Tage, "
                      f"{lage.get('aeltester_eintrag') or '–'})")
        zeilen.append(f"- Zustand geändert (Commit nötig): "
                      f"{'ja' if ergebnis.get('state_geaendert') else 'nein'}")
    kenn = ergebnis.get("kennzahlen") or {}
    zeilen.append(f"- Deckung: {kenn.get('seiten_geprueft')}/{kenn.get('seiten_live')} "
                  f"Seiten, {kenn.get('feed_items_geprueft')} Feed-Items, "
                  f"{kenn.get('ki_originale')} deklarierte KI-Cover")
    for f in ergebnis.get("funde_nachher") or []:
        zeilen.append(f"- 🛑 {f['regel']}: {f['text']}")
    return "\n".join(zeilen)


# --------------------------------------------------------------------------
#  Selbsttest
# --------------------------------------------------------------------------

def selbsttest() -> int:
    """Prüft jede Regel an einer künstlichen, aber echten Dateilage.

    Der Selbsttest baut bewusst Fehlstände ein und verlangt die passende
    Regel – sonst ist ein grünes Gate eine Behauptung, keine Messung.
    """
    import shutil
    import tempfile

    fehler: list[str] = []
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "hugo.toml").write_text('baseURL = "https://x/"\n', encoding="utf-8")
        (root / "data").mkdir()
        (root / "data/ki_kennzeichnung.yaml").write_text(
            "maschinell:\n  - ki-artikel\nmenschlich:\n", encoding="utf-8")
        inhalt = root / "content"
        for slug, ki in (("ki-artikel", True), ("mensch-artikel", False)):
            (inhalt / "posts" / slug).mkdir(parents=True)
            (inhalt / "posts" / slug / "index.md").write_text(
                f"---\ntitle: {slug}\nai_generated: {'true' if ki else 'false'}\n---\nText\n",
                encoding="utf-8")
        (inhalt / "posts" / "entwurf").mkdir(parents=True)
        (inhalt / "posts" / "entwurf" / "index.md").write_text(
            "---\ntitle: Entwurf\nai_generated: true\ndraft: true\n---\nText\n",
            encoding="utf-8")
        # Ratgeber-Seite außerhalb von posts/ – der Blindfleck bis 07.11.2026
        (inhalt / "pillar" / "thema").mkdir(parents=True)
        (inhalt / "pillar" / "thema" / "index.md").write_text(
            "---\ntitle: Thema\nai_generated: false\n---\nText\n", encoding="utf-8")

        # 0) Der llms.txt-Kanal gehört zur Prüfliage: Ohne ihn wäre M9 im
        # Selbsttest blind – und ein grüner Selbsttest, der den eigenen
        # Kanal nicht kennt, ist eine Behauptung. Die Datei kommt aus dem
        # Generator des Repos, damit Wortlaut und Anker zusammenpassen.
        (root / "static").mkdir(parents=True, exist_ok=True)
        shutil.copy(ROOT / "static" / "llms.txt", root / "static" / "llms.txt")

        for rel in ("layouts/_partials/head.html", "layouts/_partials/schema_article.html",
                    "layouts/_partials/cover.html", "layouts/_partials/ff_voice_toolbar.html",
                    "layouts/_partials/artikel_einzeln.html", "layouts/_partials/ai-disclosure.html",
                    "layouts/_partials/ki_provenienz.html",
                    "layouts/_partials/_funcs/ki_modalitaeten.html",
                    "assets/css/extended/ff-voice.css", "static/premium/ff-voice.js",
                    "layouts/rss.xml", "layouts/_default/rss.xml",
                    "content/impressum/index.md", "scripts/image_optimizer.py"):
            ziel = root / rel
            ziel.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(ROOT / rel, ziel)
        for script in ("ki_bild_markierung.py", "ki_cover_provenienz.py", "ki_provenienz.py",
                       "github_kommando.py"):
            shutil.copy(ROOT / "scripts" / script, root / "scripts" / script)

        # 1) ohne Bauprodukt: M1 meldet den Hinweis, sonst grün
        funde, _, _ = pruefen(root)
        regeln = {f["regel"] for f in funde}
        if regeln != {"M1"}:
            fehler.append(f"ohne Bauprodukt: {sorted(regeln)} statt nur M1 "
                          f"({[f['text'][:70] for f in funde]})")

        # 2) korrekter Stand: keine Funde, alle Abschnitte gedeckt
        bau = root / BAU
        for basis, meta, scope, label, ton, toolbar in (
                ("posts/ki-artikel", True, "text,audio", True, True, True),
                ("posts/mensch-artikel", False, "audio", False, True, True),
                ("pillar/thema", False, "audio", False, True, True)):
            datei = bau / basis / "index.html"
            datei.parent.mkdir(parents=True, exist_ok=True)
            kopf = '<meta name="ai-generated" content="true">' if meta else ""
            sig = ('<meta name="ai-generated-scope" content="' + scope + '">'
                   '<link rel="describedby" href="/impressum/#ki-hinweis">')
            sichtbar = ('<span data-ff-ki-label>Mit KI erstellt oder bearbeitet</span>'
                        if label else "")
            siegel = '<span data-ff-ki-voice-label>KI-Stimme</span>' if ton else ""
            leiste = '<div class="ff-voice-slot"></div>' if toolbar else ""
            credit = ("Mit KI erstellt. " if meta else "") + "Tonspur maschinell erzeugt."
            artikel = json.dumps({"@type": "Article", "creditText": credit})
            schema = f'<script type="application/ld+json">{artikel}</script>'
            datei.write_text(f"<html><head>{kopf}{sig}{schema}</head><body>{leiste}{sichtbar}"
                             f"{siegel}</body></html>", encoding="utf-8")
        # Das Impressum ist eine reguläre Seite ohne Lesehilfe und ohne
        # KI-Angabe – es muss gebaut sein, sonst meldet M1 zu Recht.
        (bau / "impressum").mkdir(parents=True, exist_ok=True)
        (bau / "impressum" / "index.html").write_text(
            "<html><head></head><body>Impressum</body></html>", encoding="utf-8")

        def feed(items: list[tuple[str, str, bool]], *, kanal: bool = True) -> None:
            """Feed-Fixture: (slug, scope, ai_generated) je Item."""
            kopf = ('<atom:link rel="describedby" '
                    'href="https://x/impressum/#ki-hinweis"/>' if kanal else "")
            körper = "".join(
                f"<item><guid>https://x/posts/{slug}/</guid>"
                f"<link>https://x/posts/{slug}/?utm_source=pinterest</link>"
                f"<description>{kp.social_hinweis('Beispiel', ki_text=ki)}</description>"
                '<atom:link rel="describedby" href="https://x/impressum/#ki-hinweis"/>'
                + ("<ffki:ai-generated>true</ffki:ai-generated>" if ki else "")
                + (f'<ffki:ai-generated-scope>{scope}</ffki:ai-generated-scope>'
                   if scope else "")
                + "</item>"
                for slug, scope, ki in items)
            (bau / "index.xml").write_text(
                '<?xml version="1.0"?><rss version="2.0" '
                'xmlns:atom="http://www.w3.org/2005/Atom" '
                f'xmlns:ffki="{kp.NAMESPACE}"><channel>{kopf}{körper}'
                "</channel></rss>", encoding="utf-8")

        feed([("ki-artikel", "text,audio", True), ("mensch-artikel", "audio", False)])
        funde, geprueft, kenn = pruefen(root)
        if funde:
            fehler.append(f"korrekter Stand meldet {[f['text'][:80] for f in funde]}")
        if geprueft != 4:
            fehler.append(f"{geprueft} Seiten geprüft statt 4 (Entwurf überspringen)")
        if len(kenn["abschnitte"]) < 2:
            fehler.append("nur ein Abschnitt gedeckt – pillar/ wäre wieder blind")
        if kenn["feed_items_geprueft"] != 2:
            fehler.append(f"{kenn['feed_items_geprueft']} Feed-Items geprüft statt 2")
        if kenn["feed_items_ohne_seite"]:
            fehler.append(f"Feed-Items ohne Seite: {kenn['feed_items_ohne_seite']}")

        # 3) Deckung: pillar-Seite mit falschem scope fällt auf
        datei = bau / "pillar" / "thema" / "index.html"
        datei.write_text('<html><head><meta name="ai-generated-scope" content="text">'
                         '</head><body><div class="ff-voice-slot"></div></body></html>',
                         encoding="utf-8")
        regeln = {f["regel"] for f in pruefen(root)[0]}
        if "M1" not in regeln:
            fehler.append(f"falscher scope auf pillar/: {sorted(regeln)} ohne M1")

        # 4) Kanaltreue: Tonspur deklariert, Siegel fehlt → M4
        datei.write_text('<html><head><meta name="ai-generated-scope" content="audio">'
                         '<link rel="describedby" href="/impressum/#ki-hinweis"></head>'
                         '<body><div class="ff-voice-slot"></div>'
                         '<span data-ff-ki-label>x</span></body></html>', encoding="utf-8")
        funde = pruefen(root)[0]
        if not any(f["regel"] == "M4" and "audio" in f["text"] for f in funde):
            fehler.append("M4 merkt eine deklarierte Tonspur ohne sichtbares Siegel nicht")
        if not any(f["regel"] == "M4" and "text" in f["text"] for f in funde):
            fehler.append("M4 merkt einen sichtbaren Text-Anker ohne Deklaration nicht")

        # 5) M2: Einbindung entfernt → Fund
        kopf = root / "layouts/_partials/head.html"
        kopf.write_text(kopf.read_text(encoding="utf-8").replace("ki_provenienz.html",
                                                                 "weg.html"),
                        encoding="utf-8")
        if not any(f["regel"] == "M2" for f in pruefen(root)[0]):
            fehler.append("M2 merkt die entfernte Einbindung nicht")
        shutil.copy(ROOT / "layouts/_partials/head.html", kopf)

        # 6) M2: KI-Siegel der Lesehilfe entfernt → Fund
        leiste = root / "layouts/_partials/ff_voice_toolbar.html"
        original = leiste.read_text(encoding="utf-8")
        leiste.write_text(original.replace("data-ff-ki-voice-label", "data-egal"),
                          encoding="utf-8")
        if not any(f["regel"] == "M2" and "Lesehilfe" in f["text"]
                   for f in pruefen(root)[0]):
            fehler.append("M2 merkt das entfernte KI-Siegel der Lesehilfe nicht")
        leiste.write_text(original, encoding="utf-8")

        # 7) M5: Feed ohne Herkunftsangabe → Fund; mit Angabe → grün
        feed([("ki-artikel", "", False), ("mensch-artikel", "", False)], kanal=False)
        funde = pruefen(root)[0]
        if not any(f["regel"] == "M5" and "Kanal-Ebene" in f["text"] for f in funde):
            fehler.append("M5 merkt die fehlende Herkunftsangabe auf Kanal-Ebene nicht")
        if not any(f["regel"] == "M5" and "ki-artikel" in f["text"] for f in funde):
            fehler.append("M5 merkt ein Feed-Item ohne Herkunftsangabe nicht")
        feed([("ki-artikel", "audio", False), ("mensch-artikel", "audio", False)])
        funde = pruefen(root)[0]
        if not any(f["regel"] == "M5" and "ffki:ai-generated" in f["text"] for f in funde):
            fehler.append("M5 merkt ein fehlendes ffki:ai-generated nicht")
        if not any(f["regel"] == "M5" and "text,audio" in f["text"] for f in funde):
            fehler.append("M5 merkt einen falschen scope im Feed nicht")
        feed([("ki-artikel", "text,audio", True), ("mensch-artikel", "audio", False)])
        m5 = [f for f in pruefen(root)[0] if f["regel"] == "M5"]
        if m5:
            fehler.append(f"M5 meldet trotz vollständiger Angabe: {[f['text'] for f in m5]}")
        # Früher wurden unbekannte Items nur gezählt, aber nicht als Fund
        # durchgereicht. Ein gleicher Slug auf fremdem Host täuschte sogar die
        # Zuordnung; ein vorhandenes Element mit false galt als true.
        feed([("ki-artikel", "text,audio", True), ("nicht-im-bestand", "", False)])
        unbekannt, _, ohne = regel_m5(bau, root)
        if not ohne or not any(f["regel"] == "M5" and "nicht-im-bestand" in f["text"]
                               for f in unbekannt):
            fehler.append("M5 lässt ein unbekanntes Feed-Item ohne Fund passieren")
        feed([("ki-artikel", "text,audio", True)])
        feed_datei = bau / "index.xml"
        original_feed = feed_datei.read_text(encoding="utf-8")
        feed_datei.write_text(original_feed.replace("https://x/posts/ki-artikel/",
                                                    "https://fremd/posts/ki-artikel/"),
                              encoding="utf-8")
        if not regel_m5(bau, root)[0]:
            fehler.append("M5 lässt einen fremden Host mit gleichem Slug passieren")
        feed_datei.write_text(original_feed.replace(">true</ffki:ai-generated>",
                                                    ">false</ffki:ai-generated>"),
                              encoding="utf-8")
        if not any("ffki:ai-generated" in f["text"] for f in regel_m5(bau, root)[0]):
            fehler.append("M5 verwechselt false mit true")
        feed([("ki-artikel", "text,audio", True), ("mensch-artikel", "audio", False)])

        # 8) M7: Spiegel driftet → Fund, und --heilen gleicht an
        spiegel = root / kp.RSS_SPIEGEL
        spiegel.write_text(spiegel.read_text(encoding="utf-8").replace(
            "ffki:ai-generated-scope", "weg"), encoding="utf-8")
        if not any(f["regel"] == "M7" for f in pruefen(root)[0]):
            fehler.append("M7 merkt die drifted RSS-Spiegelung nicht")
        ergebnis = heilen(root)
        if not any(e["art"] == "spiegel" for e in ergebnis["eingriffe"]):
            fehler.append("heilen() gleicht die RSS-Spiegelung nicht an")
        if kp.rss_spiegel_abweichung(root):
            fehler.append("nach der Heilung sind die RSS-Vorlagen noch immer ungleich")
        if any(f["regel"] == "M7" for f in ergebnis["funde_nachher"]):
            fehler.append("M7 bleibt nach der Heilung rot")

        # 8b) M9: Der llms.txt-Kanal verliert seine Herkunftsaussage → Fund.
        # Beide Formen werden geprüft: fehlender Abschnitt und Abschnitt mit
        # einem Satz, der Sachverhalte behauptet, die er nicht belegt.
        llms = root / "static" / "llms.txt"
        llms_original = llms.read_text(encoding="utf-8")
        llms.write_text("# FranksFinanzcheck\n\nNur Zitierhinweise.\n", encoding="utf-8")
        if not any(f["regel"] == "M9" for f in pruefen(root)[0]):
            fehler.append("M9 merkt den fehlenden Kennzeichnungs-Abschnitt nicht")
        # „Herkunftsbeweis" steht im Generator über einen Zeilenumbruch
        # verteilt – ein Ersetzen des ganzen Satzes hätte hier nichts
        # getroffen und die Probe stillschweigend entschärft.
        llms.write_text(llms_original.replace("Herkunftsbeweis",
                                              "Echtheitsgarantie"), encoding="utf-8")
        if not any(f["regel"] == "M9" and "behauptet mehr" in f["text"]
                   for f in pruefen(root)[0]):
            fehler.append("M9 merkt eine überzogene Behauptung im llms.txt nicht")
        llms.write_text(llms_original, encoding="utf-8")
        if any(f["regel"] == "M9" for f in pruefen(root)[0]):
            fehler.append("M9 bleibt nach der Wiederherstellung rot")

        # 8c) Heilung der llms.txt: Gegenprobe und Prüfliagen-Trennung.
        # Zwei Dinge dürfen nie passieren: (a) die Heilung schreibt eine
        # Fassung, die M9 danach trotzdem rot macht – dann wäre öffentlich
        # erreichbar, was die Prüfung ablehnt; (b) die Heilung schreibt in
        # eine Prüfliage, die keinen eigenen Generator mitbringt. Misst sie
        # dort gegen den Generator des Repos, würde die echte static/llms.txt
        # mit Fixture-Inhalt überschrieben.
        if kp.llms_mangel(llms_original):
            fehler.append("llms_mangel() lehnt die gültige Generator-Fassung ab")
        if not kp.llms_mangel("# FranksFinanzcheck\n\nNur Zitierhinweise.\n"):
            fehler.append("llms_mangel() lässt eine Fassung ohne Herkunftsaussage durch")
        if kp.llms_drift(root) != "unmessbar":
            fehler.append("llms_drift() misst eine Prüfliage ohne eigenen Generator")
        vor_heilung = llms.read_bytes()
        ergebnis = heilen(root)
        if any(e["art"] == "llms" for e in ergebnis["eingriffe"]):
            fehler.append("heilen() meldet eine llms.txt-Heilung in einer Prüfliage")
        if llms.read_bytes() != vor_heilung:
            fehler.append("heilen() hat die llms.txt der Prüfliage verändert")

        # 9) Heilung des Impressum-Ankers + Belegzeile
        imp = root / kp.IMPRESSUM
        imp.write_text("## Hinweis zu KI-gestützten Inhalten\n\nText\n", encoding="utf-8")
        if not any(f["regel"] == "M2" for f in pruefen(root)[0]):
            fehler.append("M2 merkt den fehlenden Impressum-Anker nicht")
        ergebnis = heilen(root)
        if kp.IMPRESSUM_ANKER not in imp.read_text(encoding="utf-8"):
            fehler.append("heilen() stellt den Impressum-Anker nicht wieder her")
        if not any(e["art"] == "anker" for e in ergebnis["eingriffe"]):
            fehler.append("die Anker-Heilung fehlt im Ergebnis")
        ledger = root / kp.LEDGER
        if not ledger.is_file() or "anker" not in ledger.read_text(encoding="utf-8"):
            fehler.append("die Heilung hinterlässt keine Belegzeile im Ledger")
        if heilen(root)["eingriffe"]:
            fehler.append("heilen() ist nicht idempotent")

        # 10) M6: unmarkierte Ableitung eines deklarierten KI-Originals
        (inhalt / "posts" / "ki-artikel" / "index.md").write_text(
            "---\ntitle: ki\nai_generated: true\ncover:\n  image: images/covers/x.jpg\n"
            "  ai_generated: true\n  ki_pruefung:\n    digital_source_type: "
            "trainedAlgorithmicMedia\n---\nText\n", encoding="utf-8")
        (root / "static" / "images" / "covers" / "webp").mkdir(parents=True)
        (root / "static" / "images" / "covers" / "webp" / "x.webp").write_bytes(b"x")
        if not any(f["regel"] == "M6" and "x.webp" in f["text"]
                   for f in pruefen(root)[0]):
            fehler.append("M6 merkt eine unmarkierte Ableitung nicht")
        ergebnis = heilen(root)
        if (root / "static" / "images" / "covers" / "webp" / "x.webp").exists():
            fehler.append("heilen() entfernt die unmarkierte Ableitung nicht")
        if not any(e["art"] == "bilder" for e in ergebnis["eingriffe"]):
            fehler.append("die Bild-Heilung fehlt im Ergebnis")

        # 11) Wache führt Alter und Frist
        (root / "data").mkdir(exist_ok=True)
        (root / "data" / "ki_kennzeichnung.yaml").write_text(
            "maschinell:\n  - ki-artikel\nmenschlich:\n  - alt-eintrag\n", encoding="utf-8")
        (root / "data" / "recht-fristen.yaml").write_text(
            f"fristen:\n  - id: {FRIST_ID}\n    faellig_am: \"{FRIST_DATUM}\"\n",
            encoding="utf-8")
        (root / kp.STATE).write_text('{"ungeklaert_erstmals": {}}', encoding="utf-8")
        lauf = wache(root, heute=FRIST_DATUM)
        lage = lauf["lage"]
        if lage["ungeklaert"] != 1 or lage["aeltester_eintrag"] != "alt-eintrag":
            fehler.append(f"Wache führt das Register nicht: {lage}")
        if lauf["state"].get("ungeklaert_erstmals") != {"alt-eintrag": FRIST_DATUM}:
            fehler.append(f"Dauerzustand führt das Erst-Datum nicht: {lauf['state']}")
        if not lauf["state_geaendert"]:
            fehler.append("erster Lauf meldet keine Zustandsänderung")
        if not any(e.get("grund") == "register" for e in lauf["eskalation"]):
            fehler.append("Wache eskaliert ungeklärte Einträge kurz vor der Frist nicht")
        zweiter = wache(root, heute=FRIST_DATUM)
        if zweiter["lage"]["aeltester_alter_tage"] != 0:
            fehler.append("das Alter wird beim zweiten Lauf nicht gehalten")
        if zweiter["lage"]["aeltester_eintrag"] != "alt-eintrag":
            fehler.append("der zweite Lauf verliert den ältesten Eintrag")
        if zweiter["state_geaendert"]:
            fehler.append("zweiter Lauf meldet eine Änderung – die Wache würde "
                          "täglich die Uhr committen")

        # 12) Blindheit ist kein Grün: fehlendes Werkzeug → W0 und Exit 2.
        # Gepatcht wird `kp` – DIE Referenz, mit der pruefen() arbeitet. Ein
        # zweiter `import ki_provenienz` hier drin hätte neben
        # `scripts.ki_provenienz` ein zweites Modulobjekt erzeugt: Der Test
        # patchte dann eine Kopie und die Prüfung lief blind weiter, ohne es
        # zu merken (gefunden am 07.11.2026 durch genau diesen Selbsttest).
        real = kp.abhaengigkeiten
        kp.abhaengigkeiten = lambda root=None: ["pillow (Probe)"]
        try:
            funde, _, kenn = pruefen(root)
            if not any(f["regel"] == "W0" for f in funde):
                fehler.append("fehlendes Werkzeug wird nicht als W0 gemeldet")
            if kenn.get("werkzeug_blind") != ["pillow (Probe)"]:
                fehler.append("die Blindstelle steht nicht in den Kennzahlen")
            if main_exit_werkzeug(funde) != 2:
                fehler.append("Blindheit liefert nicht Exit 2 (C33/C38)")
        finally:
            kp.abhaengigkeiten = real

    for f in fehler:
        print(f"❌ {f}")
    if fehler:
        return 2
    print("✅ KI-Provenienz-Gate: M1 Auslieferung (ganzer Baum), M2 Vorlagenvertrag, "
          "M3 Dateiebene (Bild + Ton), M4 Kanaltreue je Modalität, M5 Feed, "
          "M6 Bild-Ableitungen, M7 RSS-Spiegelung, M9 llms.txt – plus "
          "Selbstheilung mit Beleg und Wache mit Alter.")
    return 0


# --------------------------------------------------------------------------
#  CLI
# --------------------------------------------------------------------------

def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    gruppe = parser.add_mutually_exclusive_group()
    gruppe.add_argument("--gate", action="store_true", help="Exit 1 bei Fund")
    gruppe.add_argument("--selftest", action="store_true")
    gruppe.add_argument("--heilen", action="store_true",
                        help="reparieren, was deterministisch reparierbar ist")
    gruppe.add_argument("--wache", action="store_true",
                        help="heilen, nachmessen, Alter der offenen Punkte führen")
    parser.add_argument("--trocken", action="store_true",
                        help="mit --heilen/--wache: nichts schreiben")
    parser.add_argument("--source-only", action="store_true",
                        help="nur Regeln ohne Bauprodukt (M2/M3/M6/M7) – für den "
                             "Selbstheilungs-Schritt VOR dem Build")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--public", default=None,
                        help="Ort des Bauprodukts (Voreinstellung public/)")
    args = parser.parse_args(argv)

    if args.selftest:
        return selbsttest()

    bau = Path(args.public) if args.public else ROOT / BAU

    try:
        if args.wache:
            ergebnis = wache(ROOT, trocken=args.trocken, bau=bau,
                             nur_quelle=args.source_only)
            if args.json:
                print(json.dumps(ergebnis, ensure_ascii=False, indent=2, default=str))
            else:
                print(wachenbericht(ergebnis))
            funde = ergebnis["funde_nachher"]
            code = main_exit_werkzeug(funde)
            # Eine fällige menschliche Entscheidung ist keine technische
            # Messlücke, aber auch kein abgeschlossenes grünes Verfahren.
            # Werkzeugfehler (2) behalten Vorrang vor Eskalation (1).
            if code == 0 and ergebnis.get("eskalation"):
                code = 1
            if code == 2:
                kp.werkzeugbefund_melden("ki_provenienz",
                                         "KI-Provenienz-Wache blind: "
                                         + "; ".join(f["text"] for f in funde
                                                     if f["regel"] == "W0"))
            return code

        if args.heilen:
            ergebnis = heilen(ROOT, trocken=args.trocken, bau=bau,
                              nur_quelle=args.source_only)
            if args.json:
                print(json.dumps(ergebnis, ensure_ascii=False, indent=2, default=str))
            else:
                for e in ergebnis["eingriffe"]:
                    print(f"🔧 geheilt {e.get('datei')}: {e.get('text')}")
                for e in ergebnis["eskalation"]:
                    print(f"⚠️  braucht Menschen ({e.get('grund')}) {e.get('datei')}: "
                          f"{e.get('text')}")
                print(bericht(ergebnis["funde_nachher"], ergebnis["kennzahlen"]))
            funde = ergebnis["funde_nachher"]
            code = main_exit_werkzeug(funde)
            if code == 2:
                kp.werkzeugbefund_melden("ki_provenienz",
                                         "KI-Provenienz-Heilung blind: "
                                         + "; ".join(f["text"] for f in funde
                                                     if f["regel"] == "W0"))
            return code

        funde, geprueft, kennzahlen = pruefen(ROOT, bau, nur_quelle=args.source_only)
    except (OSError, ValueError) as exc:
        print(f"KI-Provenienz-Gate nicht ausführbar: {exc}")
        return 2

    if args.json:
        print(bericht(funde, kennzahlen, json_format=True))
    else:
        print(bericht(funde, kennzahlen))

    # Blind ≠ grün: Werkzeugfehler ist Exit 2, nicht „Inhalts-Fund" (Exit 1).
    code = main_exit_werkzeug(funde)
    if code == 2:
        kp.werkzeugbefund_melden("ki_provenienz",
                                 next(f["text"] for f in funde if f["regel"] == "W0"))
        return 2
    return code if args.gate else 0


if __name__ == "__main__":
    raise SystemExit(main())
