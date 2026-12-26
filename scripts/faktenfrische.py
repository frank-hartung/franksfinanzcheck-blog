#!/usr/bin/env python3
# ============================================================
#  FAKTENFRISCHE – Agent-Reach-Recherche + Claude-Fachprüfung
#  für BESTEHENDE und ZUKÜNFTIGE Blogartikel
#  ------------------------------------------------------------
#  AUFTRAG (Frank, 27.09.2026), sinngemäß wörtlich:
#    „Die bestehenden Blogartikel und zukünftigen Blogartikel
#     sollten automatisch mit Agent Reach und Claude dahingehend
#     optimiert werden, dass bei Content-Erstellung und in
#     sinnvollen Abständen eine Recherche im Internet erfolgt, um
#     die Blogartikel fachlich und inhaltlich auf Premium-Level
#     einer Profi-Agentur zu optimieren.“
#
#  EINORDNUNG (Regel genau einmal):
#    scripts/agent_reach_research.py  → BREITE Signalsammlung
#                                       (Themenplan, ein Brief/Woche)
#    DIESE Datei                      → TIEFE, artikelgenaue
#                                       Faktenrecherche + Belegkette
#    DIESE Datei                      → FACHLICHKEIT (ob es stimmt)
#    scripts/decay_radar.py           → misst Alter/Verfall
#    DIESE Datei                      → handelt: recherchiert, belegt,
#                                       meldet fachliche Befunde
#
#  WAS SIE TUT
#    1. Fälligkeit: Welche Artikel brauchen JETZT Recherche?
#       - Neu erstellt & ohne `faktencheck` → Priorität 0
#         (das ist der „bei Content-Erstellung“-Teil des Auftrags)
#       - YMYL-Artikel nach `intervalle.ymyl_tage`
#       - Saison-Artikel im Saisonfenster früher
#       - Rest nach `intervalle.standard_tage`
#    2. Recherche (NUR LESEND, Agent-Reach-Kanäle rss/web):
#       je Themenwelt kuratierte Feeds + Referenzseiten aus
#       data/agent_reach/faktenfrische.yaml, gefiltert auf die
#       Schlagworte/Keywords DES ARTIKELS.
#    3. Dossier: data/research/artikel/<slug>.md + .json
#       (datierte Fundstellen mit Quelle – prüfbar, nicht behauptet)
#    4. KI-Fachprüfung über den gemeinsamen Multi-Provider-Zugang:
#       findet veraltete Angaben und schlägt Belege vor.
#       ANTI-HALLUZINATIONS-VERTRAG: Jede von Claude genannte URL
#       muss WÖRTLICH im Dossier stehen UND auf einer Allowlist-
#       Domain liegen – sonst wird sie verworfen. Erfundene Belege
#       können dieses Skript nicht verlassen.
#    5. Anwenden (eng begrenzt, deshalb gefahrlos automatisierbar):
#       nur die Frontmatter-Felder `faktencheck` (Datum der Prüfung)
#       und `quellen` (Belegkette). Ein von publish_gate gesetzter
#       `faktenfrische:`-Hold darf nach erfolgreicher Recherche außerdem
#       ausschließlich in die Re-Queue zurückkehren – nie direkt live.
#       Der ARTIKELTEXT wird NIE automatisch umgeschrieben; fachliche
#       Befunde landen in data/faktenfrische_queue.json +
#       FAKTENFRISCHE-REPORT.md.
#       `lastmod` bleibt unangetastet (keine Frische-Inflation).
#
#  NUTZUNG
#    python3 scripts/faktenfrische.py                  # Report (trocken)
#    python3 scripts/faktenfrische.py --apply          # Belege schreiben
#    python3 scripts/faktenfrische.py --neu --apply    # nur neue Artikel
#    python3 scripts/faktenfrische.py --file <pfad>    # ein Artikel
#    python3 scripts/faktenfrische.py --offline        # ohne Netz (GEO-Reife)
#    python3 scripts/faktenfrische.py --selftest       # eingefrorene Fälle
#    python3 scripts/faktenfrische.py --queue-normalisieren [--apply]
#                                                      # Queue auf Schema 2 heben
#                                                      # (offen=Arbeit, vorlauf=Termin)
#
#  EXIT: 0 gelaufen · 1 offene fachliche Befunde (nur --strict)
#        2 Selbsttest rot / Konfigurationsfehler
#        3 keine einzige Quelle erreichbar · 4 KI-Fachprüfung unvollständig
#        5 mindestens eine Seite brach ab (Queue, Report und Ledger sind
#          trotzdem geschrieben – Beweise überleben den Fehler, #984)
# ============================================================
from __future__ import annotations

import argparse
import contextlib
import datetime as dt
import email.utils
import functools
from pathlib import Path
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import traceback
import urllib.error
import urllib.parse
import urllib.request

BLOG_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BLOG_DIR, "scripts"))

import post_utils as pu  # noqa: E402
import faktenfrische_befund_ledger as ledger  # noqa: E402
import reserve_schreibschutz as schutz  # noqa: E402
from net_safety import jina_kopf, pruefe_url_ziel, sicherer_abruf  # noqa: E402

try:  # gemeinsamer Multi-Provider-Zugang (nur Standardbibliothek)
    import llm_client  # noqa: E402
except Exception:  # noqa: BLE001 - ohne Client läuft alles außer der Fachprüfung
    llm_client = None

# Spiegelung von routing.faktenpruefung in data/ki_transportweg.yaml.
# Gemini zuerst für Modellvielfalt; Groq, NVIDIA und Cloudflare als Fallback.
# Ein Schlüssel bedeutet keine bestätigte Erreichbarkeit oder Fachqualität.
PROVIDER_ORDER = ("gemini", "groq", "nvidia", "cloudflare")
TRANSPORT_PFAD = os.path.join(BLOG_DIR, "data", "ki_transportweg.yaml")

CONFIG_PFAD = os.path.join(BLOG_DIR, "data", "agent_reach", "faktenfrische.yaml")
DOSSIER_DIR = os.path.join(BLOG_DIR, "data", "research", "artikel")
QUEUE_PFAD = os.path.join(BLOG_DIR, "data", "faktenfrische_queue.json")
HISTORIE_PFAD = os.path.join(BLOG_DIR, "data", "faktenfrische_history.jsonl")
REPORT_PFAD = os.path.join(BLOG_DIR, "FAKTENFRISCHE-REPORT.md")

# HOLD-QUOTE (Reparatur 14.12.2026, Arena #1536): Wie viele Cadence-Holds mit
# eindeutigem „faktenfrische:“-Grund ein Korpus-Lauf höchstens vorn einreiht.
# Sie blockieren die Publikation und sind deshalb dringlicher als jede Frist;
# die Quote bleibt klein, damit sie das Budget der fälligen Seiten nicht
# auffressen. Ein Hold ist eine Arbeitsanweisung, keine Fristangelegenheit.
HALT_QUOTE = 5

USER_AGENT = "franksfinanzcheck-faktenfrische/1.0 (Agent-Reach-Integration)"
TIMEOUT_STD = 30
MAX_ABRUF_BYTES = 2 * 1024 * 1024

# YMYL-Erkennung: Geld, Verträge, Fristen, Gesundheit/Absicherung.
YMYL_MUSTER = re.compile(
    r"versicher|kredit|zins|konto|karte|tarif|vertrag|frist|kündig|steuer|"
    r"rente|altersvorsorge|police|beitrag|geb(ü|ue)hr|strom|gas|heiz|energie|"
    r"preisgarantie|geld|budget|notgroschen|schuld",
    re.IGNORECASE)

# Saison-Erkennung: Artikel mit hartem Zeitbezug altern schneller.
SAISON_MUSTER = re.compile(
    r"heiz|winter|herbst|spätsommer|spaetsommer|jahreswechsel|stichtag|"
    r"30\.\s?11|kfz-versicherung|wechselfrist|urlaub|sommer|weihnacht",
    re.IGNORECASE)

# Eine Fundstelle zählt nur, wenn sie ein Datum ODER eine Zahl trägt:
# „Premium“ heißt belegbar, nicht bloß thematisch verwandt.
ZAHL_MUSTER = re.compile(r"\d")


# ----------------------------------------------------------------------
# DETERMINISMUS-VERTRAG (Uhr-Probe des Selbsttest-Runners)
# ----------------------------------------------------------------------
# Der Selbsttest darf niemals eine „Verabredung mit dem Kalender“ sein:
# Die Wirkungsprobe schreibt ein `faktencheck:`-Datum in eine Fixture. Stand
# dort früher ein Literal `2026-`, war der Test am Tag seines Einbaus grün und
# unter der +97-/ +1461-Tage-Probe des Runners rot – ohne dass jemand den Code
# angefasst hatte. Dauerheilung statt Jahreszahl:
#   1. `SELFTEST_TESTDATUM` ist das EINE eingefrorene Testdatum. `heute()`
#      liefert es während des Selbsttests, sonst die echte Wanduhr.
#   2. `_selftest_uhr()` legt zusätzlich eine fremde, aber feste Uhr um den
#      ganzen Selbsttest (auch um Hilfsmodule, die selbst Datum lesen).
#      Damit bleibt der Test unter der äußeren Uhr-Probe des Runners grün.
#   3. Der Schreibpfad nimmt `stichtag`/`pruefdatum`/`erzeugt` als Parameter.
#      Ein Test muss keine Wanduhr mehr lesen, um einen echten Lauf zu prüfen.
#   4. Fixtures werden RELATIV zum Testdatum gebaut und ihre mtime ABSOLUT
#      gestempelt (`selftest_clock.stempel`) – nie „JETZT minus n Tage“.
#   5. `wirkungsprobe()` ist die letzte Bindung dieses Namens im Modul. Ein
#      später eingemischtes, datumsabhängiges Vorgänger-Exemplar kann die
#      geprüfte Fassung nicht wieder überschreiben.
# Siehe scripts/selftest_clock.py und scripts/selftest_runner.py.
# ----------------------------------------------------------------------

SELFTEST_TESTDATUM = dt.date(2026, 9, 27)
SELFTEST_TESTDATEN = (
    dt.date(2026, 9, 27),   # eingefrorenes Haupttestdatum
    dt.date(2026, 12, 24),  # Feiertag / Jahreswechsel
    dt.date(2028, 2, 29),   # Schalttag
    dt.date(2031, 5, 4),    # vier Jahre voraus (+1461-Tage-Klasse)
)
_SELFTEST_STICHTAG: dt.date | None = None


def _uhr_module() -> list:
    """Schon geladene Hilfsmodule, deren `datetime`-Binding mit muss."""
    namen = ("park_state", "publish_gate", "editorial_review_gate",
             "post_utils", "reserve_schreibschutz", "net_safety",
             "faktenfrische_befund_ledger", "llm_client")
    module = [sys.modules[__name__]]
    for name in namen:
        modul = sys.modules.get(name)
        if modul is not None:
            module.append(modul)
    return module


@contextlib.contextmanager
def _selftest_uhr():
    """Feste Uhr + fester Stichtag für die gesamte Dauer des Selbsttests."""
    global _SELFTEST_STICHTAG
    try:
        from selftest_clock import MITTAG, MODUS_VERSCHOBEN, uhr  # type: ignore
    except Exception as exc:  # noqa: BLE001 – ohne Werkzeug kein Uhr-Beweis
        raise RuntimeError(
            "scripts/selftest_clock.py fehlt oder ist nicht importierbar – "
            "ohne Uhr-Zwang wäre der Faktenfrische-Selbsttest wieder "
            "datumsabhängig") from exc
    instant = dt.datetime.combine(SELFTEST_TESTDATUM, MITTAG,
                                  tzinfo=dt.timezone.utc)
    alt = _SELFTEST_STICHTAG
    _SELFTEST_STICHTAG = SELFTEST_TESTDATUM
    try:
        with uhr(instant, MODUS_VERSCHOBEN, module=_uhr_module()):
            yield SELFTEST_TESTDATUM
    finally:
        _SELFTEST_STICHTAG = alt


def _uhrfester_selftest(fn):
    """Selbsttest läuft IMMER unter dem eingefrorenen Testdatum."""
    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        with _selftest_uhr():
            code = fn(*args, **kwargs)
            # Der echte Schreib-/Re-Queue-Pfad gehört zum Beweis, nicht nur
            # die reinen Funktionen. Ein zweiter Aufruf (z. B. durch eine
            # später ergänzte Prüfzeile) ist durch den Cache wirkungslos.
            if code == 0 and wirkungsprobe() != 0:
                return 2
            return code
    return wrapper


def _pruefdatum(stichtag: dt.date | None = None,
                pruefdatum: dt.date | str | None = None) -> dt.date:
    """Eine Wahrheit für das Prüfdatum: Injektion schlägt `heute()`."""
    if isinstance(pruefdatum, str):
        return dt.date.fromisoformat(pruefdatum[:10])
    return pruefdatum or stichtag or heute()


def _pruefzeit(erzeugt: str | None = None,
              stichtag: dt.date | None = None) -> str:
    """Laufzeit als Text: übergeben oder aus dem Stichtag, nie doppelt gelesen."""
    if erzeugt:
        return erzeugt
    tag = stichtag or heute()
    return f"{tag.isoformat()} 12:00 UTC"


@contextlib.contextmanager
def _stichtag_setzen(tag: dt.date):
    """Testdatum auch für einen DIREKTEN Aufruf der Wirkungsprobe setzen."""
    global _SELFTEST_STICHTAG
    alt = _SELFTEST_STICHTAG
    _SELFTEST_STICHTAG = tag
    try:
        yield tag
    finally:
        _SELFTEST_STICHTAG = alt


# ----------------------------------------------------------------------
# Kleinkram
# ----------------------------------------------------------------------

def heute() -> dt.date:
    # Während des Selbsttests ist das Testdatum die einzige Uhr. Produktion
    # und alle Aufrufer außerhalb des Selbsttests lesen weiter die Wanduhr.
    if _SELFTEST_STICHTAG is not None:
        return _SELFTEST_STICHTAG
    return dt.date.today()


def jetzt_utc() -> str:
    if _SELFTEST_STICHTAG is not None:
        return f"{_SELFTEST_STICHTAG.isoformat()} 12:00 UTC"
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")


def lade_config(pfad: str = CONFIG_PFAD) -> dict:
    try:
        import yaml
    except ImportError:
        raise SystemExit("PyYAML fehlt: pip install pyyaml")
    if not os.path.exists(pfad):
        raise SystemExit(f"Recherche-Vertrag nicht gefunden: {pfad}")
    with open(pfad, encoding="utf-8") as fh:
        daten = yaml.safe_load(fh) or {}
    if not isinstance(daten, dict):
        raise SystemExit(f"Recherche-Vertrag ungültig (kein Mapping): {pfad}")
    return daten


def domain_von(url: str) -> str:
    try:
        netloc = urllib.parse.urlparse(url).netloc.lower()
    except ValueError:
        return ""
    return netloc[4:] if netloc.startswith("www.") else netloc


def allowlist_index(cfg: dict) -> dict:
    """{domain: {herausgeber, rang}} – die einzige Belegwahrheit."""
    index = {}
    for eintrag in cfg.get("quellen_allowlist") or []:
        domain = (eintrag.get("domain") or "").strip().lower()
        if domain:
            index[domain] = {
                "herausgeber": eintrag.get("herausgeber") or domain,
                "rang": int(eintrag.get("rang") or 3),
            }
    return index


def ist_belegfaehig(url: str, index: dict) -> dict | None:
    """Beleg nur von Allowlist-Domains (inkl. Subdomains), nur https."""
    if not url.startswith("https://"):
        return None
    dom = domain_von(url)
    if not dom:
        return None
    for erlaubt, meta in index.items():
        if dom == erlaubt or dom.endswith("." + erlaubt):
            return dict(meta, domain=erlaubt)
    return None


def yaml_quote(wert: str) -> str:
    """YAML-sicherer doppelt gequoteter Skalar (FM-Grenzen-Wache, F4)."""
    return json.dumps(str(wert), ensure_ascii=False)


# ----------------------------------------------------------------------
# Artikel lesen
# ----------------------------------------------------------------------

def fm_wert(fm: str, key: str) -> str:
    m = re.search(rf"^{re.escape(key)}:\s*(.+?)\s*$", fm, re.MULTILINE)
    if not m:
        return ""
    return m.group(1).strip().strip('"').strip("'")


def fm_liste(fm: str, key: str) -> list[str]:
    """Liest sowohl Inline-Listen (`k: ["a","b"]`) als auch Blocklisten."""
    inline = re.search(rf"^{re.escape(key)}:\s*\[(.*?)\]\s*$", fm, re.MULTILINE | re.DOTALL)
    if inline:
        return [t.strip().strip('"').strip("'") for t in inline.group(1).split(",") if t.strip()]
    block = re.search(rf"^{re.escape(key)}:\s*$\n((?:[ \t]+[-#].*\n?)+)", fm, re.MULTILINE)
    if block:
        return [re.sub(r"^\s*-\s*", "", z).strip().strip('"').strip("'")
                for z in block.group(1).splitlines() if z.strip().startswith("-")]
    return []


def datum_von(text: str) -> dt.date | None:
    if not text:
        return None
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", text.strip())
    if not m:
        return None
    try:
        return dt.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    except ValueError:
        return None


def _quellenbasis_vorhanden(roh: str) -> bool:
    """Trägt die Seite einen belegten `quellen:`-Block? (Gate-SSOT, keine Kopie)

    REPARATUR 14.12.2026 (Arena #1536/#1279): Die eigene Erkennung hier war
    eine zweite Wahrheit und zu grob – sie sah nur den nackten `quellen:`-Schlüssel
    (`quellen:` ohne Folgetext), ignorierte aber `quellen: []` und Inline-Listen.
    Damit galt ein Artikel mit leerem `quellen: []` als „belegt“ und wurde
    nicht erneut geprüft, obwohl das Publish-Gate ihn für unbelegt hält.
    Die EINE Regel liegt in `publish_gate.quellenbasis_vorhanden` (M4,
    #1146–#1204); hier wird sie benutzt, nicht nachgebaut (C19).
    Fällt der Import, ist die Belegwahrheit unbekannt: dann `True` (keine
    zusätzliche Fälligkeit aus einer unbekannten Lage erfinden).
    """
    try:
        import publish_gate as pg
        return bool(pg.quellenbasis_vorhanden(roh))
    except Exception:  # noqa: BLE001 – unbekannt heißt: keine neue Fälligkeit
        return True


def lade_artikel(pfad: str) -> dict | None:
    try:
        with open(pfad, encoding="utf-8") as fh:
            roh = fh.read()
    except OSError:
        return None
    _, fm, body = pu.split_article(roh)
    if not fm:
        return None
    titel = fm_wert(fm, "title")
    keywords = fm_liste(fm, "keywords") or fm_liste(fm, "tags")
    return {
        "pfad": pfad,
        "slug": os.path.basename(os.path.dirname(pfad)),
        "titel": titel,
        "beschreibung": fm_wert(fm, "description"),
        "kurzantwort": fm_wert(fm, "kurzantwort"),
        "pillar": fm_wert(fm, "pillar"),
        "keywords": keywords,
        "draft": fm_wert(fm, "draft").lower() == "true",
        "reserve": fm_wert(fm, "reserve").lower() == "true",
        "cadence_grund": fm_wert(fm, "cadence_grund"),
        "datum": datum_von(fm_wert(fm, "date")),
        "faktencheck": datum_von(fm_wert(fm, "faktencheck")),
        "quellen_vorhanden": _quellenbasis_vorhanden(roh),
        "fm": fm,
        "body": body,
        "roh": roh,
    }


def eigene_belegkette(art: dict) -> list[dict]:
    """Die vom Artikel SELBST zitierte Belegkette aus dem Frontmatter.

    WARUM (10.11.2026, #1098): Die KI-Fachprüfung bekam bis heute nur die
    frischen Recherche-Fundstellen. Eine Aussage, die der Artikel mit
    „laut BDEW“ belegt und im Frontmatter als Quelle führt, war für den
    Prüfer damit „ohne Quellenangabe“ – obwohl die Quelle im selben Dokument
    steht. Die Folge waren Fachbefunde, die nur ein Mensch schließen darf,
    und eine Scorecard, die wegen dieser Blindstelle dauerhaft rot blieb.
    Die eigene Belegkette ist Prüfgegenstand, kein Freibrief: Ein Befund
    bleibt zulässig, wenn die zitierte Quelle die Aussage nicht trägt –
    behauptet werden darf aber nicht mehr, es gebe gar keine Quelle.
    """
    try:
        import yaml
    except ImportError:                                  # pragma: no cover
        return []
    try:
        fm = yaml.safe_load(art.get("fm", "")) or {}
    except Exception:                                    # noqa: BLE001
        return []
    roh = fm.get("quellen") if isinstance(fm, dict) else None
    if not isinstance(roh, list):
        return []
    out = []
    for q in roh[:10]:
        if not isinstance(q, dict) or not q.get("url"):
            continue
        out.append({
            "titel": str(q.get("titel") or "")[:140],
            "url": str(q.get("url")),
            "herausgeber": str(q.get("herausgeber") or "")[:80],
            "datum": str(q.get("datum") or "")[:10],
        })
    return out


def _belegketten_block(art: dict) -> str:
    """Prompt-Block der eigenen Belegkette (leer, wenn keine existiert)."""
    ketten = eigene_belegkette(art)
    if not ketten:
        return ("EIGENE BELEGKETTE DES ARTIKELS: keine (Frontmatter ohne "
                "`quellen`) – eine Beleglücke ist hier zulässig.")
    zeilen = ["EIGENE BELEGKETTE DES ARTIKELS (vom Autor zitiert, im "
              "Frontmatter geführt):"]
    for q in ketten:
        zeilen.append(f"- {q['titel']} | {q['herausgeber']}"
                      f"{' | ' + q['datum'] if q['datum'] else ''} | {q['url']}")
    zeilen.append(
        "Regel dazu: Eine Aussage, die durch einen dieser Belege gedeckt ist, "
        "ist KEINE Beleglücke. Melde nur, wenn der Beleg die Aussage nicht "
        "tragen kann (falsche Seite, anderer Zeitraum, andere Zielgruppe) – "
        "und nenne dann genau diesen Grund. Erfinde keine fehlende Quelle, "
        "wo eine Quelle im Dokument steht.")
    return "\n".join(zeilen)


# Felder, die NUR der Lauf kennt und die in keiner Datei stehen. Wer eine
# frisch gelesene Fassung an ihre Stelle setzt, verliert sie (#984).
LAUF_FELDER = ("_faellig", "_geo", "bereich")


class ArtikelAbbruch(RuntimeError):
    """Eine einzelne Seite ist nicht abschließbar – der Lauf bleibt beweisfähig.

    Der Fehler beendet NICHT den Lauf: Queue, Report und Ledger werden
    trotzdem geschrieben, damit ein Abbruch keinen Befund verschluckt. Der
    Lauf endet dann mit Exit 5 und nennt Seite und Ursache.
    """


def fassung_nach_schreiben(art: dict) -> dict:
    """Die hinterlassene Fassung erneut lesen – getrennt von der Buchhaltung.

    `lade_artikel()` liefert ausschließlich, was in der Datei steht. Der Lauf
    hängt daran abgeleitete Felder (`_faellig`, `_geo`, `bereich`), die der
    Lauf-Eintrag danach braucht. Am 31.10.2026 wurde das Ergebnis dieser
    Funktion an `art` zurückgebunden; der nächste Zugriff auf `_faellig`
    beendete den Lauf mit `KeyError`, nachdem die erste Seite geschrieben
    war: Queue, Report und Ledger fielen aus, fünf belegte Befunde lagen nur
    noch im Dossier (Vorgang WF-8F6F / #984). Deshalb gilt:

      * die neue Fassung wird GETRENNT zurückgegeben (`fassung`),
      * die Lauf-Buchhaltung bleibt an `art`,
      * und die neue Fassung trägt sie zusätzlich mit sich, falls sie später
        doch jemand allein weiterreicht.

    Nicht lesbar = lauter Abbruch dieser Seite, keine stillen Ersatzwerte.
    """
    neu = lade_artikel(art["pfad"])
    if neu is None:
        raise ArtikelAbbruch(f"geschriebene Fassung nicht erneut lesbar: {art['pfad']}")
    for feld in LAUF_FELDER:
        if feld in art:
            neu[feld] = art[feld]
    neu.setdefault("bereich", art.get("bereich", "artikel"))
    return neu


def alle_artikel(scope: str = "alle") -> list[dict]:
    """Bestand nach Bereich.

    `posts`  – Blogartikel (content/posts)
    `pillar` – RATGEBERSEITEN (content/pillar): die Silo-Seiten sind die
               langlebigsten YMYL-Texte des Blogs und altern am teuersten,
               weil jede interne Verlinkung auf sie zeigt.
    `alle`   – beides (Default; Auftrag 27.09.2026 nennt ausdrücklich
               „Blogartikel UND Ratgeberseiten").
    """
    treffer = []
    if scope in ("alle", "posts"):
        basis = os.path.join(BLOG_DIR, "content", "posts")
        for eintrag in sorted(os.listdir(basis)) if os.path.isdir(basis) else []:
            pfad = os.path.join(basis, eintrag, "index.md")
            if os.path.exists(pfad):
                art = lade_artikel(pfad)
                if art:
                    art["bereich"] = "artikel"
                    treffer.append(art)
    if scope in ("alle", "pillar"):
        pillar = os.path.join(BLOG_DIR, "content", "pillar")
        for eintrag in sorted(os.listdir(pillar)) if os.path.isdir(pillar) else []:
            pfad = os.path.join(pillar, eintrag, "index.md")
            if os.path.exists(pfad):
                art = lade_artikel(pfad)
                if art:
                    art["pillar"] = art["pillar"] or eintrag
                    art["bereich"] = "ratgeber"
                    treffer.append(art)
    return treffer


# ----------------------------------------------------------------------
# Fälligkeit („in sinnvollen Abständen“)
# ----------------------------------------------------------------------

def edf_schluessel(art: dict, status: dict) -> tuple:
    """EINE Reihenfolge für Arbeitsauswahl und Kapazitätssimulation (#912).

    Erstrecherche zuerst, danach echte Frist. Der Vorlauf bestimmt nur die
    Arbeitsbarkeit, nicht den Rang. Sonst plant die Simulation andere Seiten
    ein als der Lauf anschließend auswählt.
    """
    return (0 if status.get("prio") == 0 else 1,
            status.get("frist") or dt.date.min,
            int(status.get("prio", 9)),
            0 if art.get("bereich") == "ratgeber" else 1,
            art.get("slug") or "")


def faelligkeit(art: dict, cfg: dict, stichtag: dt.date | None = None) -> dict:
    """(faellig, prio, grund, alter_tage, frist, restlaufzeit).

    DIE EINE FÄLLIGKEITSREGEL. Publish-Gate (`publish_gate.
    faktenfrische_failures`), Release-Scorecard und Deckungsrechnung lesen
    ausschließlich diese Funktion – wer sie umgeht, baut eine zweite
    Wahrheit (Lektion #521, Governance C19).

    Seit 29.10.2026 (#912) liefert sie zusätzlich die FRIST selbst
    (`frist` = letzter Prüftag + Intervall) und die Restlaufzeit in
    Tagen. Vorher rechnete die Scorecard „faktencheck + Intervall“ ein
    zweites Mal nach (§`naechste_pruefung`) – zwei Stellen, eine Zahl,
    aber zwei Chancen, sich zu unterscheiden. Jetzt gibt es die eine
    Stelle, und alle anderen lesen sie.
    """
    stichtag = stichtag or heute()
    iv = cfg.get("intervalle") or {}
    text = " ".join([art.get("titel", ""), art.get("beschreibung", ""),
                     " ".join(art.get("keywords") or []), art.get("pillar", "")])
    ymyl = bool(YMYL_MUSTER.search(text))
    saison = bool(SAISON_MUSTER.search(text))

    if saison:
        intervall = int(iv.get("saison_tage", 30))
        klasse = "saisonal"
    elif ymyl:
        intervall = int(iv.get("ymyl_tage", 45))
        klasse = "YMYL"
    else:
        intervall = int(iv.get("standard_tage", 90))
        klasse = "standard"

    if art.get("faktencheck") is None:
        if iv.get("erstrecherche_bei_erstellung", True):
            return {"faellig": True, "prio": 0, "klasse": klasse,
                    "grund": "Erstrecherche – noch nie faktengeprüft",
                    "alter_tage": None, "intervall": intervall,
                    "frist": None, "restlaufzeit": None}
        return {"faellig": False, "prio": 9, "klasse": klasse,
                "grund": "Erstrecherche abgeschaltet", "alter_tage": None,
                "intervall": intervall, "frist": None, "restlaufzeit": None}

    alter = (stichtag - art["faktencheck"]).days
    frist = art["faktencheck"] + dt.timedelta(days=intervall)
    rest = (frist - stichtag).days
    if alter >= intervall:
        return {"faellig": True, "prio": 1 if klasse != "standard" else 2,
                "klasse": klasse,
                "grund": f"{alter} Tage seit letzter Prüfung (Intervall {intervall} Tage, {klasse})",
                "alter_tage": alter, "intervall": intervall,
                "frist": frist, "restlaufzeit": rest}
    return {"faellig": False, "prio": 9, "klasse": klasse,
            "grund": f"frisch geprüft vor {alter} Tagen (Intervall {intervall} Tage)",
            "alter_tage": alter, "intervall": intervall,
            "frist": frist, "restlaufzeit": rest}


# ----------------------------------------------------------------------
# GEO-Reife (Generative Engine Optimization je Artikel)
# ----------------------------------------------------------------------

GEO_KRITERIEN = (
    ("kurzantwort", "Kurzantwort-Box (direkte Antwort für AI Overviews)"),
    ("faq", "FAQ-Abschnitt (FAQPage-Schema, Antwortmaschinen-Futter)"),
    ("quellen", "Belegkette im Frontmatter (`quellen:` → citation-Schema)"),
    ("zahlen", "Konkrete Zahlen/Euro-Beträge im Text (Zitierbarkeit)"),
    ("tabelle", "Mindestens eine Tabelle (extrahierbare Struktur)"),
    ("faktencheck", "Sichtbares Prüfdatum (`faktencheck:`)"),
)


def geo_reife(art: dict) -> dict:
    body = art.get("body") or ""
    treffer = {
        "kurzantwort": bool(art.get("kurzantwort")),
        "faq": bool(re.search(r"^#{2,3}\s*(häufige fragen|faq|fragen und antworten)",
                              body, re.IGNORECASE | re.MULTILINE)),
        "quellen": art.get("quellen_vorhanden", False),
        "zahlen": len(re.findall(r"\d+\s?(?:€|%|Euro|Prozent)", body)) >= 3,
        "tabelle": "|---" in body.replace(" ", "") or bool(re.search(r"^\|.+\|$", body, re.MULTILINE)),
        "faktencheck": art.get("faktencheck") is not None,
    }
    erfuellt = sum(1 for k, _ in GEO_KRITERIEN if treffer[k])
    return {
        "punkte": erfuellt,
        "maximum": len(GEO_KRITERIEN),
        "prozent": round(100 * erfuellt / len(GEO_KRITERIEN)),
        "offen": [beschr for k, beschr in GEO_KRITERIEN if not treffer[k]],
        "treffer": treffer,
    }


# ----------------------------------------------------------------------
# Recherche (Agent-Reach-Kanäle, NUR LESEND)
# ----------------------------------------------------------------------

def suchbegriffe(art: dict, cfg: dict) -> list[str]:
    welt = (cfg.get("themenwelten") or {}).get(art.get("pillar") or "", {})
    begriffe = list(art.get("keywords") or [])
    begriffe += list(welt.get("schlagworte") or [])
    titelworte = [w for w in re.findall(r"[A-Za-zÄÖÜäöüß]{5,}", art.get("titel", ""))]
    begriffe += titelworte[:4]
    gesehen, sauber = set(), []
    for b in begriffe:
        k = b.strip().lower()
        if k and k not in gesehen:
            gesehen.add(k)
            sauber.append(b.strip())
    return sauber[:12]


def passt(text: str, begriffe: list[str]) -> int:
    """Wie viele Suchbegriffe kommen im Text vor? (0 = kein Bezug)"""
    klein = text.lower()
    return sum(1 for b in begriffe if b.lower() in klein)


def _abruf_mit_kurzretry(url: str, headers: dict[str, str]) -> bytes:
    """Ein Kurz-Retry bei transientem Netz-/TLS-Fehler (nie bei HTTP 4xx, #1191)."""
    letzter: Exception | None = None
    for versuch in range(2):
        try:
            _status, _kopf, daten = sicherer_abruf(
                url,
                headers=headers,
                timeout=TIMEOUT_STD,
                max_bytes=MAX_ABRUF_BYTES,
                erlaube_loopback=False,
            )
            return daten
        except ValueError:
            raise
        except urllib.error.HTTPError as exc:
            if 400 <= exc.code < 500 and exc.code != 429:
                raise
            letzter = exc
        except Exception as exc:  # noqa: BLE001
            letzter = exc
        if versuch == 0:
            time.sleep(1.0)
    if letzter is not None:
        raise letzter
    raise RuntimeError("Abruf ohne Ergebnis")


def _stdlib_feed_eintraege(daten: bytes) -> list[dict] | None:
    """Sicherer RSS-2.0-/Atom-Fallback ohne `feedparser` (#1191)."""
    import safe_xml
    try:
        wurzel = safe_xml.fromstring(daten, max_bytes=4 * 1024 * 1024)
    except safe_xml.ParseError:
        return None

    def _lokal(tag: str) -> str:
        return tag.rsplit("}", 1)[-1] if "}" in tag else tag

    def _kind_text(el, namen: tuple[str, ...]) -> str:
        for k in el:
            if _lokal(k.tag) in namen and (k.text or "").strip():
                return k.text.strip()
        return ""

    eintraege: list[dict] = []
    for el in wurzel.iter():
        art = _lokal(el.tag)
        if art not in ("item", "entry"):
            continue
        link = _kind_text(el, ("link",))
        if not link:
            for k in el:
                if _lokal(k.tag) == "link":
                    href = (k.attrib.get("href") or "").strip()
                    rel = (k.attrib.get("rel") or "alternate").strip()
                    if href and rel in ("alternate", ""):
                        link = href
                        break
        eintraege.append({
            "title": _kind_text(el, ("title",)),
            "link": link,
            "summary": _kind_text(el, ("description", "summary", "content")),
            "published": _kind_text(el, ("pubDate", "published")),
            "updated": _kind_text(el, ("updated", "date")),
        })
    return eintraege


def sammle_rss(feed: dict, begriffe: list[str], limit: int) -> tuple[list[dict], str | None]:
    try:
        import feedparser  # type: ignore[import-not-found]
    except ImportError:
        feedparser = None
    name = feed.get("name") or "Feed"
    url = feed.get("url") or ""
    kopf = {
        "User-Agent": USER_AGENT,
        "Accept": "application/rss+xml, application/atom+xml, application/xml, text/xml;q=0.9, */*;q=0.8",
    }
    try:
        daten = _abruf_mit_kurzretry(url, kopf)
    except ValueError as exc:
        if "Groessenlimit" in str(exc):
            return [], f"{name}: Feed überschreitet das Größenlimit"
        return [], f"{name}: Abruf fehlgeschlagen ({exc})"
    except Exception as exc:  # noqa: BLE001
        return [], f"{name}: Abruf fehlgeschlagen ({exc})"
    rohe_eintraege: list = []
    if feedparser is not None:
        parsed = feedparser.parse(daten)
        rohe_eintraege = list(getattr(parsed, "entries", None) or [])
        if not rohe_eintraege and getattr(parsed, "bozo", 0):
            fb = _stdlib_feed_eintraege(daten)
            if fb is None:
                return [], f"{name}: Feed nicht lesbar"
            rohe_eintraege = fb
    else:
        fb = _stdlib_feed_eintraege(daten)
        if fb is None:
            return [], f"{name}: Feed nicht lesbar"
        rohe_eintraege = fb
    treffer = []
    for e in rohe_eintraege[:60]:
        titel = (e.get("title") or "").strip()
        zusammenfassung = re.sub(r"<[^>]+>", " ", e.get("summary", "") or "")[:400]
        score = passt(f"{titel} {zusammenfassung}", begriffe)
        if score == 0:
            continue
        datum = ""
        for feld in ("published", "updated"):
            if e.get(feld):
                datum = str(e[feld])[:16]
                break
        treffer.append({
            "titel": titel or "(ohne Titel)",
            "url": e.get("link", ""),
            "datum": datum,
            "quelle": name,
            "kanal": "rss",
            "auszug": zusammenfassung.strip(),
            "score": score,
        })
    treffer.sort(key=lambda t: t["score"], reverse=True)
    return treffer[:limit], None


def _sammle_web_crawl4ai(url: str, max_zeichen: int, timeout: int) -> str | None:
    """Stufe 1: Crawl4AI (Apache-2.0, eigener Browser) – nur wenn installiert.

    Der gewerblich unbeschränkt nutzbare Leseweg; Jina Reader bleibt die
    Rückfallebene (Vertrag B2/B3, wie in der Werkbank). Jeder Ausfall dieser
    Stufe führt zu None – die Aufruferin fährt mit Jina Reader fort.
    """
    try:
        import werkbank_adapters as wa
    except Exception:  # noqa: BLE001 – Werkbank ist optional
        return None
    if not wa._modul_da("crawl4ai"):
        return None
    try:
        ergebnis = wa._lies_crawl4ai([url], max_zeichen, timeout)
    except Exception as exc:  # noqa: BLE001
        print(f"⚠ Crawl4AI für {url} gescheitert ({type(exc).__name__}) – Jina übernimmt.")
        return None
    # Umleitungen ändern die Antwort-URL; dann greift der erste Treffer.
    eintrag = ergebnis.get(url) or (next(iter(ergebnis.values())) if ergebnis else None) or {}
    return (eintrag.get("text") or "").strip() or None


def sammle_web(url: str, begriffe: list[str], max_zeichen: int) -> tuple[dict | None, str | None]:
    """Klartext-Lektüre über den Agent-Reach-Kanal „web" (Crawl4AI → Jina Reader)."""
    ok_ziel, ziel_grund = pruefe_url_ziel(url, erlaube_loopback=False, aufloesen=False)
    if not ok_ziel:
        return None, f"{domain_von(url)}: Ziel abgelehnt ({ziel_grund})"

    # Stufe 1: Crawl4AI (Apache-2.0, gewerblich frei) – Stufe 2: Jina Reader.
    text = _sammle_web_crawl4ai(url, max_zeichen, TIMEOUT_STD)
    if text is None:
        ziel = f"https://r.jina.ai/{url}"
        try:
            daten = _abruf_mit_kurzretry(ziel, jina_kopf(USER_AGENT))
        except ValueError as exc:
            if "Groessenlimit" in str(exc):
                return None, f"{domain_von(url)}: Antwort überschreitet das Größenlimit"
            return None, f"{domain_von(url)}: Jina-Reader-Abruf fehlgeschlagen ({exc})"
        except Exception as exc:  # noqa: BLE001
            return None, f"{domain_von(url)}: Jina-Reader-Abruf fehlgeschlagen ({exc})"
        text = daten.decode("utf-8", errors="replace")
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    # Ein HTTP-200 ohne Text ist kein Rechercheergebnis: sonst wird die URL
    # als Fundstelle gezählt und kann ohne lesbaren Beleg in der Fachprüfung
    # landen. Das Ziel bleibt in der Fehlerliste und die Prüfung fail-closed.
    if not text:
        return None, f"{domain_von(url)}: Jina Reader lieferte keinen lesbaren Text"
    # Nur die Absätze mit Artikelbezug – sonst ist das Dossier Rauschen.
    absaetze = [a.strip() for a in text.split("\n\n") if passt(a, begriffe) > 0]
    auszug = "\n\n".join(absaetze)[:max_zeichen] or text[:max_zeichen]
    return {
        "titel": f"Referenzseite {domain_von(url)}",
        "url": url,
        "datum": "",
        "quelle": domain_von(url),
        "kanal": "web",
        "auszug": auszug,
        "score": passt(auszug, begriffe),
    }, None


def recherchiere(art: dict, cfg: dict, offline: bool = False, *,
                  erzeugt: str | None = None) -> dict:
    """Recherche; `erzeugt` trägt die Laufzeit aus `main()` in das Dossier."""
    laufzeit = erzeugt or jetzt_utc()
    begriffe = suchbegriffe(art, cfg)
    welt = (cfg.get("themenwelten") or {}).get(art.get("pillar") or "")
    plan = welt or cfg.get("standard") or {}
    budget = cfg.get("budget") or {}
    max_treffer = int(budget.get("max_treffer_je_artikel", 6))
    index = allowlist_index(cfg)

    treffer: list[dict] = []
    fehler: list[str] = []
    kanaele: list[str] = []

    if offline:
        return {"begriffe": begriffe, "treffer": [], "fehler": ["offline: keine Abrufe"],
                "kanaele": [], "erzeugt": laufzeit}

    for feed in plan.get("rss") or []:
        kanaele.append(f"rss:{feed.get('name')}")
        got, err = sammle_rss(feed, begriffe, max_treffer)
        treffer += got
        if err:
            fehler.append(err)

    for url in (plan.get("web") or [])[:2]:
        kanaele.append(f"web:{domain_von(url)}")
        got, err = sammle_web(url, begriffe, int(budget.get("web_max_zeichen", 1800)))
        if got:
            treffer.append(got)
        if err:
            fehler.append(err)

    # Bewertung: Allowlist-Rang schlägt Trefferzahl, Belegbarkeit schlägt Nähe.
    bewertet = []
    for t in treffer:
        meta = ist_belegfaehig(t.get("url", ""), index)
        t["belegfaehig"] = bool(meta)
        t["herausgeber"] = (meta or {}).get("herausgeber", t.get("quelle", ""))
        t["rang"] = (meta or {}).get("rang", 9)
        t["zitierbar"] = bool(ZAHL_MUSTER.search(t.get("auszug", "") + t.get("titel", "")))
        bewertet.append(t)
    bewertet.sort(key=lambda t: (t["rang"], -t["score"], not t["zitierbar"]))

    return {
        "begriffe": begriffe,
        "treffer": bewertet[:max_treffer],
        "fehler": fehler,
        "kanaele": kanaele,
        "erzeugt": laufzeit,
    }


# ----------------------------------------------------------------------
# Dossier
# ----------------------------------------------------------------------

def dossier_schreiben(art: dict, dossier: dict, geo: dict, faellig: dict,
                      befunde: list[dict], trocken: bool,
                      fachpruefung: str = "unbekannt") -> str:
    os.makedirs(DOSSIER_DIR, exist_ok=True)
    basis = os.path.join(DOSSIER_DIR, art["slug"])
    zeilen = [
        f"# Faktenfrische: {art['titel']}",
        "",
        f"> Automatisch erzeugt von `scripts/faktenfrische.py` am {dossier['erzeugt']}.",
        "> Agent-Reach-Kanäle, nur lesend. Fundstellen sind Signale, keine Freigabe.",
        "",
        f"- **Artikel:** `{os.path.relpath(art['pfad'], BLOG_DIR)}`",
        f"- **Themenwelt:** {art.get('pillar') or '–'}",
        f"- **Fälligkeit:** {faellig['grund']} (Klasse: {faellig['klasse']})",
        f"- **GEO-Reife:** {geo['punkte']}/{geo['maximum']} ({geo['prozent']} %)",
        f"- **Suchbegriffe:** {', '.join(dossier['begriffe']) or '–'}",
        f"- **Kanäle:** {', '.join(dossier['kanaele']) or '–'}",
        "",
        "## Fundstellen",
        "",
    ]
    if dossier["treffer"]:
        for t in dossier["treffer"]:
            marke = "✅ belegfähig" if t.get("belegfaehig") else "· Signal"
            zeilen.append(f"### {t['titel']}")
            zeilen.append("")
            zeilen.append(f"- {marke} · Herausgeber: {t.get('herausgeber')}"
                          f"{' · ' + t['datum'] if t.get('datum') else ''}")
            zeilen.append(f"- Quelle: <{t.get('url')}>")
            if t.get("auszug"):
                zeilen.append("")
                zeilen.append("> " + t["auszug"][:600].replace("\n", "\n> "))
            zeilen.append("")
    else:
        zeilen += ["_Keine thematisch passende Fundstelle in diesem Lauf._", ""]

    zeilen += ["## Fachliche Befunde (KI-Fachprüfung)", "",
               f"Status: {fachpruefung}", ""]
    if befunde:
        for b in befunde:
            zeilen.append(f"- **{b.get('typ', 'Befund')}** – {b.get('text', '').strip()}"
                          + (f" (Beleg: <{b['beleg']}>)" if b.get("beleg") else ""))
    else:
        zeilen.append("_Keine Befunde gemeldet; Prüfstatus siehe oben._")
    zeilen += ["", "## Offene GEO-Punkte", ""]
    zeilen += [f"- {p}" for p in geo["offen"]] or ["- keine"]
    if dossier["fehler"]:
        zeilen += ["", "## Kanal-Störungen", ""] + [f"- {f}" for f in dossier["fehler"]]
    text = "\n".join(zeilen) + "\n"

    if not trocken:
        with open(basis + ".md", "w", encoding="utf-8") as fh:
            fh.write(text)
        with open(basis + ".json", "w", encoding="utf-8") as fh:
            # `default=str`: `faellig` trägt seit #912 die Frist als Datum
            # (`frist`). Ohne diesen Rückfall stirbt der ERSTE Lauf mit einem
            # echten Prüfdatum an „Object of type date is not JSON
            # serializable“ – ein Fehler, der erst in Produktion auffällt.
            json.dump({"slug": art["slug"], "titel": art["titel"], "erzeugt": dossier["erzeugt"],
                       "faellig": faellig, "geo": geo, "treffer": dossier["treffer"],
                       "befunde": befunde, "fehler": dossier["fehler"],
                       "fassung_sha256": ledger.pruef_hash(art),
                       "text_sha256": ledger.text_hash(art),
                       "fachpruefung": fachpruefung},
                      fh, ensure_ascii=False, indent=2, default=str)
    return basis + ".md"


# ----------------------------------------------------------------------
# KI-Fachprüfung über den gemeinsamen Multi-Provider-Zugang
# ----------------------------------------------------------------------

SYSTEM_PROMPT = """Du bist Fachprüfer einer deutschen Premium-Finanzredaktion \
(Niveau Capital/Finanztest). Du prüfst einen veröffentlichten Ratgeber gegen \
frische Recherche-Fundstellen.

HARTE REGELN:
1. Du erfindest NICHTS. Jede Aussage, die du als Beleg nutzt, muss in den \
gelieferten Fundstellen stehen.
2. Du nennst NUR URLs, die wörtlich in den Fundstellen vorkommen.
3. Du schreibst den Artikel NICHT um. Du meldest Befunde.
4. Antworte AUSSCHLIESSLICH mit einem JSON-Objekt, ohne Vorspann, ohne \
Code-Fence, in diesem Schema:
{"artikel_sha256":"den übergebenen PRUEF_HASH wörtlich zurückgeben",
 "befunde":[{"typ":"veraltet|luecke|praezision","text":"...","stelle":"wörtliches Zitat aus dem Artikeltext","beleg":"https://..."}],
 "quellen":[{"titel":"...","url":"https://...","herausgeber":"...","datum":"YYYY-MM-DD"}],
 "kurzfazit":"ein Satz"}
5. Maximal 5 Befunde, maximal 4 Quellen. Deutsche Sprache, konkret, ohne Floskeln.
6. Ein Befund ist nur dann ein Befund, wenn er dem Leser Geld, Zeit oder einen \
Fehler erspart.
7. Trenne Tatsachenbehauptungen, ausdrücklich als solche markierte \
Modellannahmen und Werbung. Modellannahmen sind keine Marktdaten; prüfe ihre \
Rechnung, Einheiten, Voraussetzungen und die Kennzeichnung, statt einen \
Quellenbeleg für frei gewählte Eingabewerte zu verlangen.
8. Eine Übersichtsseite belegt keine konkreten Prozent-, Geräte- oder \
Marktwerte. Fehlende Erwähnung ist kein Gegenbeweis: Melde gegebenenfalls \
eine Beleglücke, aber behaupte nicht, die Quelle widerlege den Artikel. \
Ein klar gekennzeichneter Affiliate-Link braucht keine behördliche Empfehlung; \
prüfe stattdessen unbelegte Preis-, Vollständigkeits- oder Empfehlungsaussagen. \
Erfinde weder ein Quellen-Publikationsdatum noch eine Quellenempfehlung.
9. Befund-Klassen aus #823 (20.10.2026) ausdrücklich mitprüfen: \
(a) Preis-Trends und Markt-Pauschalen („Neukundenpreise sind stark gesunken“, \
„nach 24 Monaten wird es massiv teurer“) sind Marktdaten – ohne Fundstelle \
sind sie veraltet oder luecke. (b) Zahlen in Marktfakten-Positur (Preise, \
Gebühren, Ersparnisse) brauchen eine Fundstelle ODER die klare Kennzeichnung \
als Modellrechnung mit frei gewählten Annahmen; fehlt beides, melde luecke. \
(c) Fehlt ein für das Thema relevanter Regulierungsrahmen, den die Fundstellen \
nahelegen (Aufsichtsbehörde, Pflichten für Unternehmen), melde luecke. \
(d) Leistungsversprechen müssen den betroffenen Mechanismus nennen und \
Systemgrenzen einräumen (Namensauflösung ist nicht Bandbreite; Router, WLAN \
und Hardware setzen Obergrenzen) – sonst praezision. (e) Anbieter-Rankings \
und Superlative ohne messbare Daten („oft die beste Wahl für hohes Tempo“) \
sind praezision-Befunde; verlange eigene Messung statt Pauschalurteil.
10. Befund-Klassen aus #911 (27.10.2026) ausdrücklich mitprüfen: \
(a) Vollständigkeits- und Vergleichsversprechen von Portalen („fast alle \
Firmen und Tarife“, „alle wichtigen Konditionen“) sind ohne Messgröße und \
Auswahlkriterium praezision; ein Portal zeigt eine Auswahl, nicht den \
gesamten Markt. (b) Verbrauchs-Schwellen als Tarifregel („ab 3.000 kWh \
Festpreis“, „unter 2.000 kWh variabel“) sind ohne Daten praezision; die \
Tarifwahl hängt vom Angebot und vom Preisrisiko ab. (c) „Kostenlos“, „keine \
Gebühr“ oder „keine Abschiedsgebühr“ nur mit Norm- oder Behördenbezug und \
genannter Zielgruppe (Haushaltskunden) – sonst luecke. (d) Sparprozente aus \
Heizverhalten brauchen Quelle und Kennzeichnung als Richtwert; \
Scheingenauigkeit („2 °C = 6 %“) und Hochrechnungen ohne Verbrauchsanteil \
sind praezision. (e) Aufsicht ist keine Preisgenehmigung: „reguliert“ oder \
„überwacht“ nicht mit „genehmigt“ verwechseln und nicht „nicht jeden Preis“ \
schreiben, wenn es keine staatliche Genehmigung gibt. (f) Behördenfristen \
(Preisänderung, Wechsel) mit Zielgruppe, Stichtag und der Abgrenzung \
zwischen technischem Prozess und Vertragskündigung nennen.
11. Befund-Klassen aus #996 (01.11.2026) ausdrücklich mitprüfen: \
(a) Eine allgemeine Themen- oder Übersichtsseite belegt keine konkreten \
Preise, Prozentwerte oder Fristen; ein Beleg muss die Aussage selbst tragen \
(z. B. Preisänderungen auf der Seite zu Preisen und Abschlägen, nicht auf \
einer Fachthemen-Übersicht) – sonst luecke, aber kein Gegenbeweis. \
(b) Durchschnitts- und Referenzwerte mit Absender („laut BDEW“, „laut \
Bundesnetzagentur“, „laut Verbraucherzentrale“) ohne wörtliche Fundstelle \
sind luecke – auch dann, wenn sie nur als Rechenbasis dienen. \
(c) Saisonale Preisprognosen und Wechselzeit-Versprechen („im Oktober \
bessere Preise“, „beste Zeit für den Wechsel“, „Preise ziehen an“) ohne \
Daten sind luecke oder praezision. (d) Verbrauchswerte (z. B. 18.000 kWh) \
sind nur als ausdrücklich gekennzeichnete Rechenannahme zulässig, nie als \
typischer Verbrauch ohne Quelle. (e) Heiz-Faustwerte brauchen die Quelle \
am Satz und ihren Geltungsbereich: Eine richtig eingestellte Anlage ist \
nicht die gesamte Gasrechnung; Faustwerte weder addieren noch \
vervielfachen. (f) Grund- und Ersatzversorgung sind fallbezogen zu \
unterscheiden (Wechselverzögerung, Vertragsende, Insolvenz); eine \
pauschale Versorgungs-Garantie beim Wechsel ist praezision. \
(g) Eine Preisgarantie schützt nur die vertraglich genannten \
Bestandteile; ein Aufpreis ist eine zu rechnende Größe und ohne Beleg \
nicht „üblich“. (h) Werbeflächen (pin_title, pin_description und \
Social-Texte) sind Aussageflächen wie der Text: Superlative, Preis-Trends \
und Euro-Sparversprechen dort sind zu prüfen wie im Artikel."""


def lade_provider_order(pfad: str = TRANSPORT_PFAD) -> tuple[str, ...]:
    """Routing aus der SSOT lesen; ungültige Konfiguration nicht kaschieren."""
    daten = lade_config(pfad)
    routing = daten.get("routing")
    eintrag = routing.get("faktenpruefung") if isinstance(routing, dict) else None
    kette = eintrag.get("kette") if isinstance(eintrag, dict) else None
    erlaubt = set(PROVIDER_ORDER)
    if (not isinstance(kette, list) or len(kette) < 2
            or any(not isinstance(p, str) or p not in erlaubt for p in kette)
            or len(set(kette)) != len(kette)
            or not any(p in ("groq", "nvidia", "cloudflare") for p in kette)):
        raise SystemExit("KI-Transportweg: ungültiges Routing für faktenpruefung")
    return tuple(kette)


def verfuegbare_anbieter() -> list:
    """Anbieter mit Schlüssel in der Reihenfolge der Transportweg-SSOT."""
    kette = lade_provider_order()
    if llm_client is None:
        return []
    return [p for p in kette if llm_client.available(p)]


def claude_fachpruefung(art: dict, dossier: dict, cfg: dict,
                        trocken: bool = False) -> tuple[list[dict], list[dict], str]:
    """Fachprüfung über den gemeinsamen LLM-Zugang des Blogs.

    Der Anti-Halluzinations-Vertrag (claude_antwort_pruefen) bleibt unverändert:
    Befunde zählen nur mit Beleg aus dem Dossier. Geändert hat sich allein der
    Transportweg – statt der nie genutzten Puter-Brücke die Schlüssel, die im
    Repo tatsächlich gesetzt sind.
    """
    ccfg = cfg.get("claude") or {}
    if trocken:
        return [], [], "übersprungen (Trockenlauf)"
    anbieter = verfuegbare_anbieter()
    if not anbieter:
        return [], [], "übersprungen (kein KI-Schlüssel: GROQ_API_KEY/GEMINI_API_KEY)"
    if not dossier["treffer"]:
        return [], [], "übersprungen (keine Fundstellen)"

    pruef_hash = ledger.pruef_hash(art)
    fund_text = "\n\n".join(
        f"[{i+1}] {t['titel']}\nURL: {t['url']}\nHerausgeber: {t.get('herausgeber')}"
        f"{chr(10) + 'Datum: ' + t['datum'] if t.get('datum') else ''}\n"
        f"Auszug: {t.get('auszug', '')[:900]}"
        for i, t in enumerate(dossier["treffer"]))

    user = (
        f"ARTIKEL: {art['titel']}\n"
        f"BESCHREIBUNG: {art['beschreibung']}\n"
        f"KURZANTWORT: {art.get('kurzantwort') or '–'}\n"
        f"PIN-TITEL: {fm_wert(art.get('fm', ''), 'pin_title') or '–'}\n"
        f"PIN-BESCHREIBUNG: {fm_wert(art.get('fm', ''), 'pin_description') or '–'}\n\n"
        f"PRUEF_HASH: {pruef_hash}\n\n"
        f"{_belegketten_block(art)}\n\n"
        f"ARTIKELTEXT (vollständig):\n{art['body']}\n\n"
        f"FRISCHE FUNDSTELLEN:\n{fund_text}\n\n"
        "Aufgabe: Nenne fachliche Befunde (veraltete Angaben, fehlende Aspekte, "
        "unpräzise Formulierungen) und belege sie ausschließlich mit den obigen URLs. "
        "Jeder Befund nennt in `stelle` den betroffenen Satz AUS DEM ARTIKELTEXT "
        "wörtlich (max. 200 Zeichen). Ein Befund ohne wörtliche Fundstelle im Text "
        "wird verworfen."
    )
    fehler = []
    for provider in anbieter:
        modell = llm_client.model_for(provider)
        try:
            antwort = llm_client.chat(
                provider, system=SYSTEM_PROMPT, prompt=user,
                temperature=float(ccfg.get("temperatur", 0.2)),
                max_tokens=int(ccfg.get("max_tokens", 8192)),
                timeout=int(ccfg.get("timeout", 60)), attempts=int(ccfg.get("versuche", 2)),
                require_complete=True, raise_on_error=True, log_errors=False)
        except urllib.error.HTTPError as exc:
            # Nur den numerischen Status protokollieren – URLs, Header und
            # Fehlertexte können Zugangsdaten enthalten. Authentifizierung,
            # Rate-Limit und fehlerhafte Modellkonfiguration bleiben so
            # unterscheidbar, ohne die Ursache zu erraten.
            code = exc.code if isinstance(exc.code, int) and 100 <= exc.code <= 599 else 0
            fehler.append(f"{provider}/{modell}: HTTP {code}" if code
                          else f"{provider}/{modell}: HTTPError")
            continue
        except Exception as exc:  # noqa: BLE001 - Lauf darf daran nicht sterben
            fehler.append(f"{provider}/{modell}: {type(exc).__name__}")
            continue
        if isinstance(antwort, str) and antwort.strip():
            daten = _antwort_daten(antwort)
            if daten is not None:
                if daten.get("artikel_sha256") != pruef_hash:
                    fehler.append(f"{provider}/{modell}: Prüfversion passt nicht")
                    continue
                verworfen: list = []
                befunde, quellen = claude_antwort_pruefen(
                    antwort, dossier, cfg, artikel_body=art.get("body", ""),
                    verworfen=verworfen)
                status = f"geprüft ({provider}:{modell})"
                if verworfen:
                    # Sichtbar machen, nicht verschweigen: Ein verworfener
                    # Befund ist ein Formatfehler des Prüfers, kein Freispruch.
                    status += (f"; {len(verworfen)} Befund(e) ohne belegbaren "
                               "Textanker verworfen")
                return befunde, quellen, status
            fehler.append(f"{provider}/{modell}: ungültiges Antwortformat")
            continue
        fehler.append(f"{provider}/{modell}: keine verwertbare Antwort")
    return [], [], "Fehler: " + "; ".join(fehler)[:300]


def _antwort_daten(rohantwort: str) -> dict | None:
    """Validiert das äußere Antwortschema; ungültig ist nicht gleich befundfrei."""
    if not isinstance(rohantwort, str):
        return None
    match = re.search(r"\{.*\}", rohantwort.strip(), re.DOTALL)
    if not match:
        return None
    try:
        daten = json.loads(match.group(0))
    except (ValueError, RecursionError):
        return None
    if (not isinstance(daten, dict)
            or not isinstance(daten.get("befunde"), list)
            or not isinstance(daten.get("quellen"), list)):
        return None
    for b in daten["befunde"]:
        if (not isinstance(b, dict) or not isinstance(b.get("text"), str)
                or not b["text"].strip()
                or any(k in b and not isinstance(b[k], str) for k in ("typ", "beleg"))):
            return None
    for q in daten["quellen"]:
        if (not isinstance(q, dict) or not isinstance(q.get("url"), str)
                or not q["url"].strip()
                or any(k in q and not isinstance(q[k], str)
                       for k in ("titel", "herausgeber", "datum"))):
            return None
    return daten


def _text(wert: object) -> str:
    return wert.strip() if isinstance(wert, str) else ""


def _anker_form(text: str) -> str:
    """Vergleichsform für einen wörtlichen Textanker.

    Entfernt nur Markdown-Schmuck und vereinheitlicht Leerraum. Inhaltliche
    Glättung findet NICHT statt: Ein Befund, der seinen Satz nicht wiederfindet,
    ist kein Befund über diesen Text.
    """
    text = re.sub(r"[*_`>#\[\]()]", " ", str(text or ""))
    return re.sub(r"\s+", " ", text).strip().lower()


def _anker_belegt(stelle: str, body: str) -> bool:
    """True, wenn `stelle` wörtlich (markdown-normalisiert) im Body steht."""
    anker = _anker_form(stelle)
    if len(anker) < 12:
        return False
    return anker in _anker_form(body)


def claude_antwort_pruefen(rohantwort: str, dossier: dict, cfg: dict,
                           artikel_body: str | None = None,
                           verworfen: list | None = None) -> tuple[list[dict], list[dict]]:
    """ANTI-HALLUZINATIONS-VERTRAG.

    Verworfen wird alles, was nicht doppelt gedeckt ist:
      (a) die URL muss WÖRTLICH im Dossier stehen und
      (b) ihre Domain muss auf der Allowlist liegen.
    Seit 10.11.2026 (#1098) gilt zusätzlich:
      (c) der Befund muss seinen Satz WÖRTLICH im Artikeltext haben
          (`stelle`), wenn der Aufrufer den Body mitgibt. Ein Befund ohne
          Textanker beschreibt keinen Text – er ist nicht entscheidbar und
          darf keinen Menschen binden.
    Damit kann keine erfundene Quelle, keine Provisionsseite und kein
    freischwebender Befund in einen Artikel gelangen – unabhängig davon, was
    das Modell antwortet.
    """
    index = allowlist_index(cfg)
    erlaubte_urls = {t.get("url", "") for t in dossier.get("treffer", []) if t.get("url")}
    daten = _antwort_daten(rohantwort)
    if daten is None:
        return [], []

    befunde = []
    for b in (daten.get("befunde") or [])[:5]:
        if not isinstance(b, dict) or not _text(b.get("text")):
            continue
        stelle = _text(b.get("stelle"))
        if artikel_body is not None and not _anker_belegt(stelle, artikel_body):
            if verworfen is not None:
                verworfen.append(stelle or _text(b["text"])[:80])
            continue
        beleg = _text(b.get("beleg"))
        if beleg and (beleg not in erlaubte_urls or not ist_belegfaehig(beleg, index)):
            beleg = ""   # ungedeckte URL fliegt raus, der Befund bleibt lesbar
        befunde.append({"typ": (_text(b.get("typ")) or "befund")[:20],
                        "text": _text(b["text"])[:400], "stelle": stelle[:200],
                        "beleg": beleg})

    max_q = int((cfg.get("budget") or {}).get("max_quellen_frontmatter", 4))
    quellen, gesehen = [], set()
    fundstellen = {t.get("url"): t for t in dossier.get("treffer", []) if t.get("url")}
    if max_q <= 0:
        return befunde, quellen
    for q in (daten.get("quellen") or []):
        if not isinstance(q, dict):
            continue
        url = _text(q.get("url"))
        meta = ist_belegfaehig(url, index)
        if url not in erlaubte_urls or not meta or url in gesehen:
            continue
        gesehen.add(url)
        quellen.append({
            "titel": _text(fundstellen[url].get("titel"))[:140] or meta["herausgeber"],
            "url": url,
            "herausgeber": meta["herausgeber"][:80],
            "datum": datum_aus_feed(_text(fundstellen[url].get("datum"))),
        })
        if len(quellen) >= max_q:
            break
    return befunde, quellen


def quellen_aus_dossier(dossier: dict, cfg: dict) -> list[dict]:
    """Belegfähige Dossier-Signale; die Allowlist wird erneut geprüft.

    Ein Treffer ist kein Nachweis für eine konkrete Aussage im Artikel.
    """
    max_q = int((cfg.get("budget") or {}).get("max_quellen_frontmatter", 4))
    quellen, gesehen = [], set()
    index = allowlist_index(cfg)
    if max_q <= 0:
        return quellen
    for t in dossier.get("treffer", []):
        url = t.get("url", "")
        meta = ist_belegfaehig(url, index)
        if not t.get("belegfaehig") or not meta or url in gesehen:
            continue
        gesehen.add(url)
        quellen.append({
            "titel": t.get("titel", "")[:140],
            "url": t.get("url", ""),
            "herausgeber": meta["herausgeber"],
            "datum": (datum_aus_feed(t.get("datum", "")) or ""),
        })
        if len(quellen) >= max_q:
            break
    return quellen


def datum_aus_feed(roh: str) -> str:
    """RFC-822/ISO-Datum eines Feeds → YYYY-MM-DD (leer, wenn unklar)."""
    if not roh:
        return ""
    iso = re.match(r"(\d{4}-\d{2}-\d{2})", roh)
    if iso:
        try:
            return dt.date.fromisoformat(iso.group(1)).isoformat()
        except ValueError:
            return ""
    try:
        return email.utils.parsedate_to_datetime(roh).date().isoformat()
    except (ValueError, TypeError, OverflowError):
        return ""



# ----------------------------------------------------------------------
# Frontmatter anwenden (eng begrenzt: faktencheck + quellen)
# ----------------------------------------------------------------------

def fm_setze_faktencheck(fm: str, datum: str) -> str:
    if re.search(r"^faktencheck:\s*.*$", fm, re.MULTILINE):
        return re.sub(r"^faktencheck:\s*.*$", f"faktencheck: {datum}", fm,
                      count=1, flags=re.MULTILINE)
    return fm.rstrip("\n") + f"\nfaktencheck: {datum}"


def fm_setze_quellen(fm: str, quellen: list[dict]) -> str:
    """Schreibt einen kanonischen `quellen:`-Block (YAML-sicher)."""
    if not quellen:
        return fm
    block = ["quellen:"]
    for nr, q in enumerate(quellen, 1):
        # Stabile Quellen-ID für das YMYL-Zahlenprotokoll. Eine geprüfte Zahl
        # verweist auf Q1/Q2 statt lose auf „irgendeine Quelle im Kasten“.
        block.append(f"  - id: {yaml_quote(f'Q{nr}')}")
        block.append(f"    titel: {yaml_quote(q['titel'])}")
        block.append(f"    url: {yaml_quote(q['url'])}")
        if q.get("herausgeber"):
            block.append(f"    herausgeber: {yaml_quote(q['herausgeber'])}")
        if q.get("datum"):
            block.append(f"    datum: {yaml_quote(q['datum'])}")
    neu = "\n".join(block)
    quelle = fm + "\n"
    vorhanden = re.search(r"^quellen:[^\n]*\n(?:[ \t]+.*\n?)*", quelle, re.MULTILINE)
    if vorhanden:
        ersetzt = quelle[:vorhanden.start()] + neu + "\n" + quelle[vorhanden.end():]
        return ersetzt.rstrip("\n")
    return fm.rstrip("\n") + "\n" + neu


def _ymyl_gate():
    """Das Freigabe-Gate als einzige Regelquelle (C19). ``None`` = fail-closed."""
    try:
        import editorial_review_gate  # noqa: PLC0415 – Zyklus vermeiden
        return editorial_review_gate
    except Exception:  # noqa: BLE001 – ohne Gate wird nicht geschrieben
        return None


def _versiegeltes_ymyl(art: dict) -> bool:
    """Positiver Siegelnachweis für den Übersprung in ``verarbeite_seite``.

    Nur ein bewiesenes Siegel führt zum Überspringen: hohes Risiko UND
    ``automatic_write_protected`` – dieselbe Zwei-Fragment-Entscheidung wie
    in ``artikel_anwenden``. Ohne Gate, ohne lesbare Datei oder ohne Siegel
    wird NICHT übersprungen; der Schreibpfad läuft weiter und scheitert
    später fail-closed mit ``ABGEBROCHEN`` (Prüfqueue #826).
    """
    gate = _ymyl_gate()
    if gate is None:
        return False
    try:
        fm_dict, _, _ = gate.load_article(art["pfad"])
        return (gate.inferred_risk(fm_dict) == gate.RISK_HIGH
                and gate.automatic_write_protected(art["pfad"]))
    except Exception:  # noqa: BLE001 – unlesbar/fehlend: nicht überspringen
        return False


def artikel_anwenden(art: dict, quellen: list[dict], datum: str,
                     trocken: bool) -> list[str]:
    """Schreibt NUR Frontmatter. Body bleibt byte-identisch (Vertrag).

    YMYL-Schreibgrenze (Prüfqueue #826, 24.10.2026)
    -------------------------------------------------
    Vorher schrieb dieser Lauf ``quellen:`` aus dem Recherche-Dossier in JEDEN
    Artikel – auch in Hochrisiko-Texte. Zwei Folgen waren real:

    1. Ein *Signal* wurde zur *Belegkette*. Der verworfene Entwurf vom
       15.10.2026 trug danach genau eine „Quelle“: ``Referenzseite
       destatis.de``, ohne Datum und ohne Bezug zu einer Aussage. Das Gate
       liest ``quellen`` als Beweis – Signale gehören ins Dossier.
    2. Der Schreibvorgang lief an ``editorial_review_gate`` vorbei. Ein
       Faktenfrische-Lauf hätte damit ein vorhandenes Siegel (E17) brechen
       können, ohne dass jemand den Text angefasst hat.

    Deshalb gilt jetzt: Hochrisiko-Belegketten bleiben redaktionell (nur der
    ``faktencheck``-Stempel wird gesetzt), und jeder Schreibvorgang wird vor
    dem Schreiben gegen ``automatic_change_findings`` geprüft. Fehlt das Gate,
    wird nichts geschrieben (fail-closed) – dieselbe Lehre wie WF-54C4/#607:
    ein Schreiber ohne zugehöriges Tor ist ein Blocker-Produzent.
    """
    gate = _ymyl_gate()
    if gate is None:
        return ["ABGEBROCHEN: YMYL-Gate nicht verfügbar – fail-closed, nichts geschrieben"]
    try:
        fm_dict, _, roh_alt = gate.load_article(art["pfad"])
    except Exception as exc:  # noqa: BLE001 – unlesbar heißt: nicht schreiben
        return [f"ABGEBROCHEN: Artikel nicht auswertbar ({type(exc).__name__}) – fail-closed"]
    if "roh" in art and roh_alt != art["roh"]:
        return ["ABGEBROCHEN: Artikel seit dem Einlesen verändert – nichts geschrieben"]
    hochrisiko = gate.inferred_risk(fm_dict) == gate.RISK_HIGH

    aenderungen: list[str] = []
    schreibabsicht = False
    fm = art["fm"]
    if hochrisiko:
        if gate.automatic_write_protected(art["pfad"]):
            return ["ABGEBROCHEN: versiegelte YMYL-Freigabe – Faktenfrische schreibt nicht; "
                    "den Takt gibt der Review-Termin vor (Prüfqueue #826)"]
        aenderungen.append(
            "YMYL: Belegkette bleibt redaktionell (Signale nur im Dossier)")
    elif quellen:
        fm_neu = fm_setze_quellen(fm, quellen)
        if fm_neu != fm:
            aenderungen.append(f"quellen: {len(quellen)} Belege")
            fm = fm_neu
            schreibabsicht = True
    fm_neu = fm_setze_faktencheck(fm, datum)
    if fm_neu != fm:
        aenderungen.append(f"faktencheck: {datum}")
        fm = fm_neu
        schreibabsicht = True
    if not schreibabsicht or trocken:
        return aenderungen

    neu = pu.join_article(fm, art["body"])
    # Vertrag: der Body darf sich durch diesen Schreibvorgang nicht ändern.
    _, _, body_neu = pu.split_article(neu)
    if body_neu.strip() != art["body"].strip():
        return ["ABGEBROCHEN: Body-Drift erkannt – nichts geschrieben"]
    # YMYL-Vertrag: eine bestehende Freigabe wird nie automatisch verändert.
    gruende = gate.automatic_change_findings(roh_alt, neu)
    if gruende:
        return ["ABGEBROCHEN: " + "; ".join(gruende) + " – nichts geschrieben"]
    with open(art["pfad"], "w", encoding="utf-8") as fh:
        fh.write(neu)
    return aenderungen


def rearm_faktenfrische_hold(art: dict, beleg: str,
                             today: dt.date | None = None) -> bool:
    """Reife Fakten-Holds nur nach echtem Faktencheck in die Re-Queue legen.

    `publish_gate` markiert fehlende/überfällige Recherche mit dem eindeutigen
    Präfix ``faktenfrische:`` und hält den Inhalt bewusst ohne
    `cadence_wait`. Sobald dieser Lauf einen neuen Faktencheck geschrieben
    hat, darf nur diese maschinenverwaltete Hold-Klasse wieder warten; manuelle
    Entwürfe und andere redaktionelle Holds bleiben unangetastet. Es gibt
    weiterhin keinen Direkt-Publish – die Kadenz und das vollständige Gate
    entscheiden im nächsten Slot.

    `today` ist der Stichtag des Laufs. Er geht an `park_state.rearm()`, damit
    auch der Re-Queue-Pfad unter einer fremden Uhr kein `date.today()` lesen
    muss. Ohne Angabe bleibt das Produktionsverhalten unverändert.

    VORBEDINGUNG (#1279, 21.12.2026): Ein frischer Stempel allein macht einen
    Hold nicht publikationsfähig. Rearm nur, wenn weder offene Fachbefunde
    (Publish-Gate F4, Ledger-SSOT) noch eine fehlende Quellenbasis (M4) die
    Seite weiterhin blockieren. Sonst fördert die Kadenz einen Kandidaten,
    dessen Gate-Lauf ihn noch am selben Tag zurückstuft – Promote/Demote-
    Schleife bei verbranntem Tages-Slot (21.12.2026: drei Notgroschen-Posts
    live gestellt und am selben Tag wieder demotet). Der Hold bleibt dann
    stehen, bis Recherche UND Befundbearbeitung die Seite wirklich reif machen.
    """
    if not str(art.get("cadence_grund") or "").startswith("faktenfrische:"):
        return False
    slug = str(art.get("slug") or "")
    try:
        offene_slugs = {str(b.get("slug")) for b in ledger.offene_befunde()}
    except Exception:  # noqa: BLE001 – Ledger unbekannt: keinen Blocker erfinden
        offene_slugs = set()
    if slug in offene_slugs:
        print(f"  ⏸ Rearm übersprungen ({slug}): offene Fachbefunde – "
              "Hold bleibt stehen (kein blinder Re-Queue-Slot)")
        return False
    try:
        roh = Path(art["pfad"]).read_text(encoding="utf-8")
    except Exception:  # noqa: BLE001 – unlesbar: Park-State unten entscheidet fail-closed
        roh = ""
    if roh and not _quellenbasis_vorhanden(roh):
        print(f"  ⏸ Rearm übersprungen ({slug}): keine belegte Quellenbasis "
              "(M4) – Hold bleibt stehen")
        return False
    try:
        import park_state
        grund = (f"faktenfrische aufgehoben: {beleg} – Re-Queue für "
                 "vollständigen Publish-Gate-Lauf")
        return bool(park_state.rearm(art["pfad"], grund, today=today))
    except Exception as exc:  # noqa: BLE001 – Hold bleibt sicher stehen
        print(f"  ⚠ Faktenfrische-Hold nicht rearmt ({art.get('slug')}): {exc}")
        return False


# ----------------------------------------------------------------------
# Report
# ----------------------------------------------------------------------

def _kapazitaet_nachrechnen(cfg: dict, artikel: list[dict], budget: int,
                            stichtag: dt.date) -> dict:
    """Deckungszahlen für Bericht/Queue – nie ein Absturz, nie ein Scheinwert."""
    try:
        import faktenfrische_kapazitaet as kapazitaet
        laeufe, hinweise = kapazitaet.laeufe_aus_workflow()
        horizont = int(kapazitaet.planung(cfg)["horizont_tage"])
        lauftage = kapazitaet.lauftage_aus_workflow(stichtag, horizont)
        if not laeufe or lauftage is None:
            return {"nicht_beweisbar": "Laufplan (cron) nicht lesbar: " + "; ".join(hinweise)}
        return kapazitaet.plan(artikel, cfg, budget, laeufe, stichtag, lauftage=lauftage)
    except Exception as exc:  # noqa: BLE001 – Bericht darf daran nicht sterben
        return {"nicht_beweisbar": str(exc)}


def budget_fuer_lauf(cfg: dict, artikel: list[dict], stichtag: dt.date | None = None,
                     explizit: int | None = None,
                     auto_erlaubt: bool = True) -> tuple[int, dict]:
    """Wie viele Seiten dieser Lauf schafft – gerechnet, nicht geraten.

    BEFUND #912 (29.10.2026): Das Budget war die einzige Mengengrenze des
    Bestands-Takts (3 je Lauf, zwei Läufe je Woche) und deckte 33 % des
    Bedarfs. Jede Woche wurden zwölf Seiten mehr überfällig, als geprüft
    werden konnten; die Release-Scorecard konnte deshalb nie grün werden.

    Die Heilung ist nicht „weniger messen“, sondern genug liefern: Ist
    `budget.auto_skalierung` gesetzt, nimmt der Lauf so viele Seiten, wie
    die Deckungsrechnung (`faktenfrische_kapazitaet`) für einen
    fristgerechten Abbau braucht – nie unter dem Sockel
    `max_artikel_pro_lauf`, nie über `hartes_limit_pro_lauf`.
    Ein ausdrückliches `--max` gewinnt immer (Handbetrieb, Nachweise).
    """
    vorgaben = {"max_artikel_pro_lauf": 3, "auto_skalierung": True,
                "hartes_limit_pro_lauf": 10}
    vorgaben.update({k: v for k, v in (cfg.get("budget") or {}).items()
                     if v is not None})
    sockel = max(1, int(vorgaben["max_artikel_pro_lauf"]))
    limit = max(sockel, int(vorgaben["hartes_limit_pro_lauf"]))
    if explizit:
        return max(1, int(explizit)), {"quelle": "--max", "sockel": sockel,
                                       "limit": limit, "erreicht": True}
    if not vorgaben.get("auto_skalierung") or not auto_erlaubt:
        # `--neu` (Erstellungstakt der Content-Engine) bleibt beim Sockel:
        # Dort ist die Frage „welche Seite ist neu?“, nicht „wie viel
        # Rückstand ist da?“. Ein skaliertes Budget würde nur Leerlauf
        # erzeugen – die Neu-Artikel sind ohnehin wenige.
        grund = ("Auto-Skalierung aus" if not vorgaben.get("auto_skalierung")
                 else "Erstellungstakt (--neu)")
        return sockel, {"quelle": f"Sockel ({grund})",
                        "sockel": sockel, "limit": limit, "erreicht": True}
    try:
        import faktenfrische_kapazitaet as kapazitaet
        laeufe, _hinweise = kapazitaet.laeufe_aus_workflow()
        if not laeufe:
            # Ohne lesbaren Plan keine Scheinpräzision – Sockel, laut.
            return sockel, {"quelle": "Sockel (Laufplan nicht lesbar)",
                            "sockel": sockel, "limit": limit, "erreicht": False}
        tag = stichtag or heute()
        horizont = int(kapazitaet.planung(cfg)["horizont_tage"])
        lauftage = kapazitaet.lauftage_aus_workflow(tag, horizont)
        if lauftage is None:
            raise ValueError("Laufkalender nicht beweisbar")
        empfehlung = kapazitaet.empfohlenes_budget(
            artikel, cfg, laeufe, tag, lauftage=lauftage)
    except Exception as exc:  # noqa: BLE001 – Sockel ist der sichere Fall
        return sockel, {"quelle": f"Sockel (Deckungsrechnung nicht möglich: {exc})",
                        "sockel": sockel, "limit": limit, "erreicht": False}
    return max(sockel, int(empfehlung["budget"])), {
        "quelle": "Auto-Skalierung (Deckungsrechnung)",
        "sockel": sockel, "limit": limit,
        "erreicht": bool(empfehlung["erreicht"]),
        "plan": empfehlung["plan"],
    }


def ist_faktenfrische_hold(art: dict) -> bool:
    """Trägt der Artikel einen Faktenfrische-Halt (Cadence-Parkgrund)?

    `publish_gate` hält einen Inhalt mit dem eindeutigen Präfix `faktenfrische:`
    in `cadence_grund` und setzt bewusst KEIN `cadence_wait` – er darf nicht
    still befördert werden, bis die Recherche neu lief. Genau dieser Hold ist
    eine Arbeitsanweisung an diesen Lauf, keine Fristangelegenheit.
    """
    return str(art.get("cadence_grund") or "").startswith("faktenfrische:")


def halt_alter(art: dict) -> str:
    """ISO-Zeitstempel des Holds – der ÄLteste Hold zuerst.

    Ein Hold blockiert die Publikation, solange sein Befund offen ist. Je länger
    er liegt, desto länger ist der Artikel unsichtbar. Die Quote (HALT_QUOTE)
    ist begrenzt, also muss sie denjenigen zuerst nehmen, der am längsten
    blockiert – nicht den alphabetisch ersten (`#1536`).
    """
    return fm_wert(art.get("fm") or "", "cadence_demoted") or "9999"


def nicht_arbeitsbar(art: dict, *, erlaube_reserve: bool = False,
                      stichtag: dt.date | None = None) -> str | None:
    """Grund, warum dieser Lauf die Seite NICHT schreiben kann – oder ``None``.

    Zwei Seitenklassen stehen jeden Tag ganz vorn in der Fristenordnung
    (Erstrecherche ohne Frist bzw. die älteste gerissene Frist) und werden in
    ``verarbeite_seite`` anschließend übersprungen:

      * **bytegebundene Reserve-Entwürfe** (#900/#1230) im Korpus-Lauf,
        weil ihre Bytes erst die Reserve-Kette neu zertifiziert;
      * **versiegelte YMYL-Freigaben** (#826), deren Takt die Wiedervorlage
        des Freigabeblocks vorgibt – derselbe Takt, den
        ``publish_gate._versiegelter_review_takt`` für F1 anwendet.

    Beide belegen trotzdem Budget. Am 21.12.2026 war das messbar: von 22
    Plätzen gingen 7 an Reserve-Entwürfe und 8 an versiegelte Freigaben,
    übrig blieben 7 echte Prüfungen – und die vier Seiten, die die
    Release-Scorecard als ``F1-faktenfrische`` blockierten (Frist 20./21.12.),
    standen am Ende der Fristenordnung und kamen nie dran. Ein Bestand, der
    nach Frist sortiert arbeitet, verhungert am Ende, wenn der Kopf der
    Schlange aus Seiten besteht, die niemand arbeiten darf.

    Fail-closed: Ohne positiven Beweis (lesbare Datei, echtes Siegel,
    laufende Wiedervorlage) wird NICHTS übersprungen – im Zweifel arbeitet
    der Lauf die Seite, und ``artikel_anwenden`` entscheidet danach.
    """
    roh = art.get("roh")
    if roh is None:
        try:
            roh = Path(art["pfad"]).read_text(encoding="utf-8")
        except (KeyError, OSError):
            roh = ""
    if not erlaube_reserve and roh and schutz.ist_bytegebunden(roh):
        return "bytegebundener Reserve-Entwurf (#900)"
    if _versiegeltes_ymyl(art):
        # Ein Siegel bricht jeder Schreibpfad (#826) – ob die Wiedervorlage
        # läuft oder überfällig ist, ändert nur, WER den Termin schuldet
        # (Redaktion bzw. F1), nicht ob dieser Lauf hier Bytes schreiben darf.
        takt = _versiegelter_takt(art, stichtag)
        if takt == "faellig":
            return ("versiegelte YMYL-Freigabe (#826) – Wiedervorlage "
                    "überfällig: redaktioneller Termin, kein Recherche-Auftrag")
        return "versiegelte YMYL-Freigabe (#826) – Wiedervorlage läuft"
    return None


def _versiegelter_takt(art: dict, stichtag: dt.date | None = None) -> str | None:
    """F1-Takt einer versiegelten Freigabe – EINE Regel (publish_gate, C19).

    Bewusst nur lesend geliehen: die Ableitung des Takts aus
    ``redaktionelle_pruefung.naechste_pruefung`` steht seit #826 in
    ``publish_gate`` und wird hier nicht ein zweites Mal gebaut. Nicht
    ladbar → ``None`` (rohe Intervall-Regel, fail-closed).
    """
    try:
        import publish_gate  # noqa: PLC0415 – Zyklus vermeiden
        return publish_gate._versiegelter_review_takt(
            art, stichtag or heute())
    except Exception:  # noqa: BLE001 – im Zweifel rohe Intervall-Regel
        return None


def arbeitsvorrat(bestand: list[dict], cfg: dict,
                  stichtag: dt.date | None = None, *,
                  vorlauf_tage: int = 7, neu: bool = False,
                  erzwinge: bool = False,
                  halte: bool = False) -> tuple[list[dict], list[dict],
                                                list[dict], dict[str, int],
                                                list]:
    """Wählt die Seiten dieses Laufs aus – und sagt, wer sie arbeitbar macht.

    Vier Wege in den Arbeitsvorrat:
      * fällig (`faellig`) – die Frist ist erreicht;
      * Vorlauf – die Frist liegt innerhalb `vorlauf_tage` vor (#912);
      * `erzwinge` – der Aufrufer hat genau diese Einzeldatei ausdrücklich
        benannt (`--file <pfad>`). Das ist der Reserve-Kette
        (`--erlaube-reserve`) und der gezielten Hold-Rettung gemeinsam;
      * `halte` – Cadence-Holds mit eindeutigem `cadence_grund:
        „faktenfrische: …“`. Sie landen in einer eigene Liste, damit der
        Aufrufer sie mit einer begrenzten Quote vorn einreihen kann, ohne
        die Fristenordnung zu brechen.

    Rückgabe: (fällig, Vorlauf, Holds, GEO-Lücken, GEO-Werte).

    DER ERZWUNGENE PFAD (Reparatur 14.12.2026, Arena #1536/#1279):
    Ohne ihn blieb die Auswahl an `faelligkeit()` hängen – und `--file`
    setzt `bestand` auf genau diesen EINEN Artikel. Ein Entwurf, der nicht
    zufällig fällig war, landete in keiner der Listen, `arbeitsvorrat` war
    leer, und der in der Reserve-Kette verdrahtete Quellen-Heiler
    (`reserve_finisher.HEALER_CHAIN`) arbeitete an nichts: „0 in diesem Lauf“.
    Vier Quellen-Kandidaten blieben so ohne Belegkette im Pool, der Vorrat
    konnte nicht reifen, und die Publikationstage blieben aus. Dasselbe Schweigen
    traf die Cadence-Holds (`cadence_grund: „faktenfrische: …“`) – sie waren
    nicht fällig und wurden nie recherchiert.

    Die Erzwingung gilt bewusst NUR im Einzelpfad: der Korpus-Lauf (C45-
    Fristen) bleibt unverändert, und `--file` ohne `--apply` bleibt ein
    Diagnose-Lauf, der nichts schreibt.
    """
    kandidaten: list[dict] = []
    vorlauf_kandidaten: list[dict] = []
    halt_kandidaten: list[dict] = []
    geo_luecken: dict[str, int] = {}
    geo_werte = []
    for art in bestand:
        geo = geo_reife(art)
        geo_werte.append(geo["prozent"])
        for luecke in geo["offen"]:
            geo_luecken[luecke] = geo_luecken.get(luecke, 0) + 1
        f = faelligkeit(art, cfg, stichtag)
        art["_geo"], art["_faellig"] = geo, f
        if neu and art.get("faktencheck") is not None:
            continue
        # Die Erzwingung ist ein Einzelpflaster: Selbst wenn ein Rufender sie
        # mit einem Korpus koppelt, wird höchstens EINE Datei erzwungen –
        # niemals der Bestand. Das ist die zweite Sicherheitslinie hinter der
        # Kettenseite (`--erlaube-reserve` ist ohnehin nur mit `--file` frei).
        if f["faellig"] or (erzwinge and len(bestand) == 1):
            kandidaten.append(art)
        elif halte and ist_faktenfrische_hold(art):
            # Hold-Rettung: Ein Cadence-Hold mit eindeutigem Faktenfrische-
            # Grund ist eine Arbeitsanweisung, keine Fristangelegenheit.
            # Ohne diese Liste wählte der Korpus-Lauf ihn nie – er war nicht
            # fällig – und die Publikation blieb aus (TAGESDEFIZIT #1536).
            halt_kandidaten.append(art)
        elif (f.get("restlaufzeit") is not None
              and f["restlaufzeit"] <= vorlauf_tage):
            vorlauf_kandidaten.append(art)
    return (kandidaten, vorlauf_kandidaten, halt_kandidaten,
            geo_luecken, geo_werte)


def _de_zahl(wert, stellen: int = 2) -> str:
    """Deutsche Zahlenschreibweise für den Report (Lesetext, keine Daten)."""
    try:
        return f"{float(wert):.{stellen}f}".replace(".", ",")
    except (TypeError, ValueError):
        return "–"


def _report_deckung(uebersicht: dict) -> list[str]:
    """Der Abschnitt, der den Dauer-Alarm #912 erklärt hätte, bevor er kam."""
    deckung = uebersicht.get("deckung_prozent")
    if deckung is None:
        return ["_Deckung nicht berechenbar – Bedarf oder Laufplan nicht lesbar. "
                "Das ist ein Befund, kein Freibrief (fail-closed)._"]
    zeilen = [
        f"- Deckung: **{deckung:.0f} %** · Bedarf "
        f"**{_de_zahl(uebersicht.get('bedarf_je_woche', 0), 1)}** Prüfungen/Woche",
    ]
    if uebersicht.get("abbau_tage") is not None:
        zeilen.append(f"- Rückstand abgebaut in **{uebersicht['abbau_tage']} Tagen** "
                      f"(Frist {uebersicht.get('nachhol_frist_tage', 7)} Tage)")
    elif uebersicht.get("faellig"):
        zeilen.append("- Rückstand **nicht fristgerecht abbaubar** – Kadenz in "
                      "`data/agent_reach/faktenfrische.yaml` erhöhen "
                      "oder Intervall fachlich entscheiden.")
    else:
        zeilen.append("- Kein Rückstand.")
    zeilen.append("- Regel: `scripts/faktenfrische_kapazitaet.py` "
                  "(einzige Fälligkeitsregel `faktenfrische.faelligkeit`, "
                  "Governance C45).")
    return zeilen


def report_schreiben(laeufe: list[dict], uebersicht: dict, trocken: bool,
                     abbrueche: list[dict] | None = None, *,
                     erzeugt: str | None = None) -> None:
    laufzeit = erzeugt or jetzt_utc()
    z = [
        "# Faktenfrische-Report",
        "",
        f"> Erzeugt von `scripts/faktenfrische.py` am {laufzeit}"
        f"{' (Trockenlauf)' if trocken else ''}.",
        "> Recherche: Agent Reach (nur lesend) · Fachprüfung über die",
        "> Gratis-Kette aus `data/ki_transportweg.yaml` (`routing.faktenpruefung`).",
        "> Belege nur von der Allowlist in `data/agent_reach/faktenfrische.yaml` "
        "(kein kostenpflichtiger Anbieter, keine Browser-Brücke).",
        "",
        "## Überblick",
        "",
        f"- Geprüfte Seiten im Bestand: **{uebersicht['gesamt']}** "
        f"(davon Ratgeberseiten: {uebersicht.get('ratgeber', 0)})",
        f"- Recherche-fällig: **{uebersicht['faellig']}** "
        f"(+{uebersicht.get('vorlauf', 0)} im Vorlauf)",
        f"- In diesem Lauf bearbeitet: **{uebersicht['bearbeitet']}** "
        f"(Budget {uebersicht.get('budget')}: {uebersicht.get('budget_quelle')})",
        f"- Durchschnittliche GEO-Reife: **{uebersicht['geo_schnitt']} %**",
        f"- Offene fachliche Befunde: **{uebersicht['befunde']}**",
        f"- Abgebrochene Seiten in diesem Lauf: "
        f"**{uebersicht.get('abbrueche', len(abbrueche or []))}**",
        "",
        "## Deckung (Bedarf gegen Angebot)",
        "",
    ]
    z += _report_deckung(uebersicht)
    z += [
        "",
        "## Läufe",
        "",
        "| Seite | Bereich | Fälligkeit | Fundstellen | Belege | Befunde | GEO |",
        "|---|---|---|---|---|---|---|",
    ]
    for l in laeufe:
        z.append(f"| {l['titel'][:52]} | {l.get('bereich', 'artikel')} | "
                 f"{l['grund'][:40]} | {l['treffer']} | "
                 f"{l['quellen']} | {len(l['befunde'])} | {l['geo']} % |")
    z += ["", "## Fachliche Befunde (redaktionelle Entscheidung)", ""]
    offen = [(l, b) for l in laeufe for b in l["befunde"]]
    if offen:
        for l, b in offen:
            z.append(f"- **{l['slug']}** · {b.get('typ')}: {b.get('text')}"
                     + (f" ([Beleg]({b['beleg']}))" if b.get("beleg") else ""))
    else:
        z.append("_In diesem Lauf keine neuen Befunde; offene Altbefunde stehen im Ledger-Abschnitt._")
    z += ["", "## Dauerhaft offene Fachbefunde (alle Läufe)", ""]
    z += [f"- **{b['slug']}** · `{b['id']}` · {b['text']} "
          f"(Fassung: `{b['fassung_sha256'][:12]}`)"
          for b in uebersicht.get("fachbefunde", [])]
    if not uebersicht.get("fachbefunde"):
        z.append("_Keine offenen Fachbefunde im Ledger._")
    z += ["", "## Abgebrochene Seiten (Lauf unvollständig)", ""]
    if abbrueche:
        z.append("Diese Seiten wurden **nicht** abgeschlossen. Der Rest des Laufs "
                 "ist gültig; Queue, Report und Ledger sind geschrieben (#984).")
        z.append("")
        for a in abbrueche:
            z.append(f"- **{a.get('slug', '?')}** · `{a.get('fehler', 'unbekannt')}`")
    else:
        z.append("_Keine – jede ausgewählte Seite wurde abgeschlossen._")
    z += ["", "## Status der Fachprüfung", ""]
    z += [f"- {l['slug']}: {l.get('fachpruefung', 'unbekannt')}" for l in laeufe] or ["- Kein Artikel bearbeitet."]
    z += ["", "## GEO-Lücken im Bestand", ""]
    for name, anzahl in sorted(uebersicht["geo_luecken"].items(), key=lambda x: -x[1]):
        z.append(f"- {anzahl}× {name}")
    z.append("")
    with open(REPORT_PFAD, "w", encoding="utf-8") as fh:
        fh.write("\n".join(z))


# ----------------------------------------------------------------------
# Eine Seite je Durchgang
# ----------------------------------------------------------------------

def lauf_eintrag(art: dict, fassung: dict, dossier: dict, quellen: list[dict],
                 befunde: list[dict], status: str,
                 aenderungen: list[str]) -> dict:
    """Der Lauf-Eintrag: Inhalt aus der geschriebenen `fassung`, Buchhaltung aus `art`.

    Die Trennung ist der Kern der Reparatur #984: `_faellig` und `_geo` sind
    Lauf-Wissen, `slug`/`titel`/Fassungs-Hash sind Datei-Wissen. Wer beides
    vermischt, verliert entweder die Bilanz oder den Beweis.
    """
    faellig = art.get("_faellig") or {}
    geo = art.get("_geo") or {}
    return {
        "slug": fassung["slug"], "titel": fassung["titel"],
        "fassung_sha256": ledger.pruef_hash(fassung),
        # Entscheidungsbindung (#912): der Hash der Aussageflächen OHNE
        # Quellen. Die Belegkette schreibt dieser Lauf selbst; ein Befund
        # darf nicht dadurch unschließbar werden, dass sie aufgefrischt wird.
        "text_sha256": ledger.text_hash(fassung),
        "bereich": art.get("bereich", "artikel"),
        "grund": str(faellig.get("grund") or "unbekannt"),
        "treffer": len(dossier.get("treffer") or []),
        "quellen": len(quellen),
        "befunde": befunde,
        "geo": int(geo.get("prozent") or 0),
        "fehler": dossier.get("fehler") or [],
        "fachpruefung": status,
        "aenderungen": aenderungen,
    }


def verarbeite_seite(art: dict, cfg: dict, *, trocken: bool = False,
                     schreiben: bool = False,
                     erlaube_reserve: bool = False,
                     stichtag: dt.date | None = None,
                     pruefdatum: dt.date | str | None = None,
                     erzeugt: str | None = None) -> tuple[dict, bool]:
    """Eine Seite prüfen, schreiben, bilanzieren: (Lauf-Eintrag, bleibt_offen).

    `stichtag`/`pruefdatum`/`erzeugt` tragen die EINE Laufzeit von `main()`
    bis in den Schreibpfad. Ein Selbsttest übergibt sein Testdatum und muss
    dafür keine Wanduhr lesen; ohne Angabe bleibt `heute()` die Produktionsuhr.

    Eine Seite ist eine Einheit. Wirft sie, fängt `main()` den Fehler und
    arbeitet weiter – die Beweise des Laufs (Queue, Report, Ledger) dürfen
    nicht an einer einzelnen Seite sterben (#984).

    BYTEGEBUNDENE RESERVE-ENTWÜRFE BLEIBEN UNANGETASTET (#900/#462)
    ---------------------------------------------------------------
    Am 17.11.2026 lagen vier Reserve-Entwürfe vom selben Tag im Bestand, die
    dieser Lauf „auffrischte“ (`a4b3e8942`, `ba515c051`). Damit zeigte das
    Reife-Zertifikat `data/reserve-readiness.json` auf Bytes, die es nicht
    mehr gab – der Nachweis war ungültig, ohne dass eine Zeile fehlschlug.
    Genau die Fehlklasse, gegen die `reserve_schreibschutz` gebaut wurde:
    drei Heiler fragen den Schutz, dieser fragte ihn nicht. Im Korpus-Lauf
    bleibt jeder bytegebundene Reserve-Entwurf unangetastet (`erlaube_reserve=False`).

    AUSNAHME NUR FÜR DIE RESERVE-KETTE SELBST (#1230, reserve_schreibschutz.py):
    Ruft `reserve_finisher.py` gezielt eine einzelne Datei mit
    `--file <pfad> --erlaube-reserve` auf, ist die Erstrecherche erlaubt, weil
    die Reserve-Kette unmittelbar danach neu zertifiziert. Ohne diese Weiche
    hingen neue Reserve-Entwürfe ohne `faktencheck`/`quellen` im Deadlock.

    VERSIEGELTE YMYL-FREIGABEN (#826) ZÄHLEN NICHT ALS OFFEN
    --------------------------------------------------------
    Seit die Prüfqueue #826 YMYL-Artikel versiegelt, endete jeder
    Schreiblauf an `ABGEBROCHEN: versiegelte YMYL-Freigabe` und damit
    täglich mit Exit4 – obwohl nichts zu heilen ist: Der Review-Termin
    gibt den Takt vor. Der Lauf überspringt solche Artikel deshalb VOR
    der teuren Recherche und zählt sie nicht als offen; das Siegel selbst
    bricht ausschließlich `artikel_anwenden` (fail-closed, byte-identisch).
    """
    tag = _pruefdatum(stichtag, pruefdatum)
    try:
        roh = Path(art["pfad"]).read_text(encoding="utf-8")
    except (KeyError, OSError):
        roh = ""
    if not erlaube_reserve and schutz.ist_bytegebunden(roh):
        print(f"\n▸ {art['titel'][:70]}\n  Fälligkeit: {art['_faellig']['grund']}")
        print("  ⏸ " + schutz.schutzvermerk(art["slug"], "faktenfrische.py"))
        return (lauf_eintrag(
            art, art, {"treffer": [], "fehler": []}, [], [],
            "übersprungen (bytegebundener Reserve-Entwurf)",
            ["unangetastet: bytegebundener Reserve-Entwurf (#900) – "
             "Nachmessung gehört zur Reserve-Kette, nicht in diesen Lauf"]),
            False)
    if schreiben and not trocken and _versiegeltes_ymyl(art):
        print(f"\n▸ {art['titel'][:70]}\n  Fälligkeit: {art['_faellig']['grund']}")
        print("  ⏸ Versiegelte YMYL-Freigabe (Prüfqueue #826) – "
              "Review-Termin gibt den Takt vor")
        return (lauf_eintrag(
            art, art, {"treffer": [], "fehler": []}, [], [],
            "übersprungen (versiegelte YMYL-Freigabe – Prüfqueue #826)",
            ["unangetastet: versiegelte YMYL-Freigabe (#826) – "
             "Review-Termin gibt den Takt vor, Faktenfrische schreibt nicht"]),
            False)
    print(f"\n▸ {art['titel'][:70]}\n  Fälligkeit: {art['_faellig']['grund']}")
    # `recherchiere` behält seine alte Aufrufsignatur: Attrappen in den
    # Regressionstests (und andere Aufrufer) müssen kein neues Keyword
    # schlucken. Die EINE Laufzeit wird danach am Dossier überschrieben.
    dossier = recherchiere(art, cfg, offline=trocken)
    if erzeugt:
        dossier = {**dossier, "erzeugt": erzeugt}
    print(f"  Fundstellen: {len(dossier['treffer'])}"
          + (f" · Störungen: {len(dossier['fehler'])}" if dossier["fehler"] else ""))

    befunde, claude_quellen, status = claude_fachpruefung(
        art, dossier, cfg, trocken=trocken)
    print(f"  KI-Fachprüfung: {status}")
    quellen = claude_quellen or quellen_aus_dossier(dossier, cfg)

    aenderungen: list[str] = []
    offen = False
    geprueft = status.startswith("geprüft (")
    if schreiben and not trocken and (not geprueft or not quellen):
        offen = True
        print("  ⚠ Prüfung unvollständig oder belegfähige Quelle fehlt – Artikel bleibt unverändert.")
    if schreiben and quellen and geprueft:
        # Offene Fachbefunde: keine ungeprüfte neue Belegkette neben dem
        # alten Text installieren. Das Prüfdatum dokumentiert den Check;
        # F4 hält die Veröffentlichung bis zur redaktionellen Entscheidung.
        aenderungen = artikel_anwenden(
            art, [] if befunde else quellen, tag.isoformat(), trocken=False)
        if any(a.startswith("ABGEBROCHEN:") for a in aenderungen):
            offen = True
        for a in aenderungen:
            print(f"  ✍ {a}")
        if any(a.startswith("faktencheck:") for a in aenderungen):
            if rearm_faktenfrische_hold(art, "; ".join(aenderungen), today=tag):
                aenderungen.append("faktenfrische-Hold: Re-Queue aktiviert")
                print("  ♻ Faktenfrische-Hold: Re-Queue aktiviert (kein Direkt-Publish)")
    elif quellen and not schreiben:
        print(f"  (Trockenlauf) {len(quellen)} Belege bereit – mit --apply schreiben")

    dossier_schreiben(art, dossier, art["_geo"], art["_faellig"], befunde,
                      trocken=False, fachpruefung=status)

    # Nach dem Schreiben neu lesen: Das Ledger bindet an die tatsächlich
    # hinterlassene Fassung, nicht an einen inzwischen veralteten Input.
    # Die neue Fassung ersetzt `art` NICHT – dort steht die Lauf-Buchhaltung.
    fassung = art
    if any(a.startswith("quellen:") or a.startswith("faktencheck:")
           for a in aenderungen):
        fassung = fassung_nach_schreiben(art)
    return (lauf_eintrag(art, fassung, dossier, quellen, befunde, status,
                         aenderungen), offen)


# ----------------------------------------------------------------------
# Selbsttest (eingefrorene Fälle – läuft vor JEDEM Schreibvorgang)
# ----------------------------------------------------------------------

@_uhrfester_selftest
def selftest() -> int:
    fehler = []
    gezaehlt = 0

    def pruefe(name, ist, soll):
        nonlocal gezaehlt
        gezaehlt += 1
        if ist != soll:
            fehler.append(f"{name}: {ist!r} != {soll!r}")

    cfg = lade_config()
    index = allowlist_index(cfg)

    # ST0 – DETERMINISMUS: Der Selbsttest kennt sein Datum, statt es zu raten.
    # Genau diese Zeilen hätten den `faktencheck:\s*2026-`-Blindgänger am Tag
    # seines Einbaus gemeldet: Unter der +97-/ +1461-Tage-Probe des Runners
    # bleibt `heute()` das eingefrorene Testdatum. Der Schreibpfad nimmt das
    # Datum als Parameter; Fixtures werden relativ dazu gebaut und absolut
    # gestempelt (siehe `wirkungsprobe()` und scripts/selftest_clock.py).
    pruefe("ST0a", heute(), SELFTEST_TESTDATUM)
    pruefe("ST0b", jetzt_utc(),
           f"{SELFTEST_TESTDATUM.isoformat()} 12:00 UTC")
    for tag in SELFTEST_TESTDATEN:
        fm = fm_setze_faktencheck("title: Uhrfest\n", tag.isoformat())
        pruefe(f"ST0c-{tag.isoformat()}", fm_wert(fm, "faktencheck"),
               tag.isoformat())
    pruefe("ST0d", _pruefdatum(pruefdatum=SELFTEST_TESTDATEN[2]),
           SELFTEST_TESTDATEN[2])
    pruefe("ST0e", _pruefzeit(stichtag=SELFTEST_TESTDATEN[2]),
           f"{SELFTEST_TESTDATEN[2].isoformat()} 12:00 UTC")

    # ST1 – Allowlist: nur https, nur erlaubte Domains, Subdomain zählt
    pruefe("ST1a", bool(ist_belegfaehig("https://www.bundesnetzagentur.de/x", index)), True)
    pruefe("ST1b", bool(ist_belegfaehig("https://daten.destatis.de/x", index)), True)
    pruefe("ST1c", ist_belegfaehig("http://www.destatis.de/x", index), None)
    pruefe("ST1d", ist_belegfaehig("https://www.check24.de/strom/", index), None)
    pruefe("ST1e", ist_belegfaehig("https://destatis.de.evil.example/x", index), None)

    # ST2 – Fälligkeit
    basis = {"titel": "Kfz-Versicherung vergleichen", "beschreibung": "",
             "keywords": ["Kfz-Versicherung"], "pillar": "versicherungen"}
    f_neu = faelligkeit(dict(basis, faktencheck=None), cfg)
    pruefe("ST2a", (f_neu["faellig"], f_neu["prio"]), (True, 0))
    stichtag = SELFTEST_TESTDATUM
    f_frisch = faelligkeit(dict(basis, faktencheck=dt.date(2026, 9, 20)), cfg, stichtag)
    pruefe("ST2b", f_frisch["faellig"], False)
    f_alt = faelligkeit(dict(basis, faktencheck=dt.date(2026, 6, 1)), cfg, stichtag)
    pruefe("ST2c", f_alt["faellig"], True)
    f_std = faelligkeit({"titel": "Aufräumen mit System", "beschreibung": "",
                         "keywords": ["Ordnung"], "pillar": "",
                         "faktencheck": dt.date(2026, 8, 1)}, cfg, stichtag)
    pruefe("ST2d", (f_std["klasse"], f_std["faellig"]), ("standard", False))

    # ST3 – Anti-Halluzination: erfundene und nicht gedeckte URLs fliegen raus
    dossier = {"treffer": [{"url": "https://www.destatis.de/echt", "titel": "Echt"}]}
    antwort = json.dumps({
        "befunde": [{"typ": "veraltet", "text": "Zahl X ist alt",
                     "beleg": "https://www.erfunden.example/quelle"}],
        "quellen": [
            {"titel": "Erfunden", "url": "https://www.erfunden.example/q",
             "herausgeber": "X", "datum": "2026-01-01"},
            {"titel": "Echt", "url": "https://www.destatis.de/echt",
             "herausgeber": "Statistisches Bundesamt", "datum": "2026-09-01"},
        ]})
    befunde, quellen = claude_antwort_pruefen(antwort, dossier, cfg)
    pruefe("ST3a", len(befunde), 1)
    pruefe("ST3b", befunde[0]["beleg"], "")
    pruefe("ST3c", [q["url"] for q in quellen], ["https://www.destatis.de/echt"])

    # ST3d–ST3g – Textanker (10.11.2026, #1098): Ein Befund ohne wörtliche
    # Fundstelle im Artikel ist nicht entscheidbar und wird verworfen. Die
    # Prüfung ist mechanisch (Stringvergleich), nicht fachlich.
    body = ("Laut BDEW kostet die Kilowattstunde im Oktober 2026 rund "
            "11,93 Cent. Der Preis gilt für Neukunden.")
    def _antwort(stelle: str) -> str:
        return json.dumps({"artikel_sha256": "x",
                           "befunde": [{"typ": "luecke", "text": "Beleglücke",
                                        "stelle": stelle, "beleg": ""}],
                           "quellen": []})
    b_ok, _ = claude_antwort_pruefen(_antwort("Kilowattstunde im Oktober 2026"),
                                     dossier, cfg, artikel_body=body)
    pruefe("ST3d", len(b_ok), 1)
    verworfen: list = []
    b_frei, _ = claude_antwort_pruefen(
        _antwort("Diese Aussage steht nicht im Artikel"), dossier, cfg,
        artikel_body=body, verworfen=verworfen)
    pruefe("ST3e", (len(b_frei), len(verworfen)), (0, 1))
    # Ohne Body bleibt der Altvertrag gültig (Rückwärtsbindung der Dossiers).
    b_alt, _ = claude_antwort_pruefen(_antwort("irgendetwas"), dossier, cfg)
    pruefe("ST3f", len(b_alt), 1)
    # Die eigene Belegkette ist Prüfgegenstand und steht im Prompt.
    art_q = {"fm": 'title: "X"\nquellen:\n  - titel: "BDEW-Analyse"\n'
                   '    url: "https://www.bdew.de/x"\n    herausgeber: "BDEW"\n'
                   '    datum: "2026-10-28"\n'}
    eigene = eigene_belegkette(art_q)
    pruefe("ST3g", (len(eigene), eigene[0]["url"]),
           (1, "https://www.bdew.de/x"))
    pruefe("ST3h", "BDEW-Analyse" in _belegketten_block(art_q), True)

    # ST4 – Frontmatter: YAML-sicher, idempotent, Body unberührt
    fm = 'title: "Test"\ndate: 2026-09-01\n'
    q = [{"titel": 'Preis: "hoch"', "url": "https://www.destatis.de/x",
          "herausgeber": "Statistisches Bundesamt", "datum": "2026-09-01"}]
    fm1 = fm_setze_quellen(fm, q)
    fm1 = fm_setze_faktencheck(fm1, "2026-09-27")
    fm2 = fm_setze_faktencheck(fm_setze_quellen(fm1, q), "2026-09-27")
    pruefe("ST4a", fm2, fm1)
    pruefe("ST4b", fm1.count("faktencheck:"), 1)
    try:
        import yaml
        geparst = yaml.safe_load(fm1)
        pruefe("ST4c", geparst["quellen"][0]["titel"], 'Preis: "hoch"')
        pruefe("ST4d", str(geparst["faktencheck"]), "2026-09-27")
    except ImportError:
        pass

    # ST5 – GEO-Reife zählt, was Antwortmaschinen brauchen
    reif = geo_reife({"kurzantwort": "Ja.", "quellen_vorhanden": True,
                      "faktencheck": dt.date(2026, 9, 1),
                      "body": "## Häufige Fragen\n\n| a | b |\n|---|---|\n"
                              "10 € sparen, 20 % mehr, 30 Euro weniger"})
    pruefe("ST5a", reif["punkte"], 6)
    mager = geo_reife({"kurzantwort": "", "quellen_vorhanden": False,
                       "faktencheck": None, "body": "Text ohne alles."})
    pruefe("ST5b", mager["punkte"], 0)

    # ST6 – Feed-Datum
    pruefe("ST6a", datum_aus_feed("Fri, 26 Sep 2026 08:00"), "2026-09-26")
    pruefe("ST6b", datum_aus_feed("2026-09-26T08:00"), "2026-09-26")
    pruefe("ST6c", datum_aus_feed(""), "")

    # ST7 – Bereiche: Ratgeberseiten sind Teil des Bestands und als solche
    # erkennbar (Auftrag 27.09.2026: Blogartikel UND Ratgeberseiten).
    nur_pillar = alle_artikel("pillar")
    nur_posts = alle_artikel("posts")
    pruefe("ST7a", bool(nur_pillar) and all(a["bereich"] == "ratgeber" for a in nur_pillar), True)
    pruefe("ST7b", bool(nur_posts) and all(a["bereich"] == "artikel" for a in nur_posts), True)
    pruefe("ST7c", len(alle_artikel("alle")), len(nur_pillar) + len(nur_posts))

    # ST8 – Neuladen nach dem Schreiben (#984): Datei-Wissen und Lauf-Wissen
    # sind zwei Dinge. Am 31.10.2026 verlor der Lauf nach dem ersten
    # Schreibvorgang seine Buchhaltung (`KeyError: _faellig`) und damit Queue,
    # Report und Ledger – fünf belegte Befunde blieben nur im Dossier.
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        pfad = os.path.join(tmp, "index.md")
        with open(pfad, "w", encoding="utf-8") as fh:
            fh.write('---\ntitle: "Girokonto"\nfaktencheck: 2026-10-31\n---\n\nText.\n')
        alt = lade_artikel(pfad)
        alt["_faellig"] = {"grund": "Erstrecherche", "faellig": True, "prio": 0}
        alt["_geo"] = {"prozent": 50, "offen": []}
        alt["bereich"] = "artikel"
        neu = fassung_nach_schreiben(alt)
        pruefe("ST8a", (neu["_faellig"], neu["_geo"], neu["bereich"]),
               (alt["_faellig"], alt["_geo"], "artikel"))
        pruefe("ST8b", neu["titel"], "Girokonto")
        eintrag = lauf_eintrag(alt, neu, {"treffer": [1], "fehler": []}, [], [],
                               "geprüft (test)", ["faktencheck: 2026-10-31"])
        pruefe("ST8c", (eintrag["grund"], eintrag["geo"], eintrag["treffer"]),
               ("Erstrecherche", 50, 1))
        pruefe("ST8d", eintrag["fassung_sha256"], ledger.pruef_hash(neu))
        try:
            fassung_nach_schreiben(dict(alt, pfad=os.path.join(tmp, "fehlt.md")))
            abbruch = "still"
        except ArtikelAbbruch:
            abbruch = "Abbruch"
        pruefe("ST8e", abbruch, "Abbruch")

    # ST9 – OFFEN IST ARBEIT, VORLAUF IST KEINE (Dauerheilung #1126, 10.11.2026).
    # Der Selbsttest prüft den Queue-Datensatz an der reinen Funktion: kein
    # Netz, keine Uhr, keine Datei – ein Selbsttest, der `main()` ruft, hing
    # am Recherche-Netz und wurde von der KI-Probe (#138) zu Recht erschlagen.
    #
    # Was hier festgehalten wird: `offen` führt AUSSCHLIESSLICH Arbeit
    # (fällig, befundbehaftet, abgebrochen); der turnusgemäße Vorlauf steht
    # getrennt in `vorlauf`, beide zusammen in `arbeitsvorrat`. `fachbefunde`
    # trägt Befunde mit id/typ/text/fassung. Vorher konnte ein Eintrag in
    # `offen` stehen und im selben Atemzug „frisch geprüft, Frist in 7 Tagen“
    # sagen – der Widerspruch, der #1126 und drei Aktentests rot machte.
    vorratsliste = [
        {"slug": "2026-10-14-heiz", "titel": "Heiz",
         "grund": "frisch geprüft vor 23 Tagen", "faellig": False,
         "frist": "2026-11-14", "geo": 100},
        {"slug": "2026-10-14-gas", "titel": "Gas",
         "grund": "31 Tage seit letzter Prüfung", "faellig": True,
         "frist": "2026-11-10", "geo": 83},
        {"slug": "2026-10-14-strom", "titel": "Strom",
         "grund": "frisch geprüft vor 20 Tagen", "faellig": False,
         "frist": "2026-11-18", "geo": 100, "befund": True},
        {"slug": "2026-10-14-dsl", "titel": "DSL",
         "grund": "Lauf abgebrochen", "faellig": False,
         "frist": "2026-11-20", "geo": 67, "unvollstaendig": True},
    ]
    befundliste = [{"id": "a" * 20, "slug": "2026-10-14-strom", "typ": "luecke",
                    "text": "Quelle fehlt", "fassung_sha256": "b" * 64}]
    # Der Abbruch ist ein BELEG (17.11.2026): Ein `unvollstaendig` ohne
    # Eintrag in `abbrueche` und ohne offenen Befund wäre eine Behauptung –
    # genau die, die eine frisch geprüfte Seite für immer zur ARBEIT machte.
    abbruchliste = [{"slug": "2026-10-14-dsl", "fehler": "Timeout beim Abruf"}]
    qd = queue_daten_bauen(uebersicht={"befunde": 1}, fachbefunde=befundliste,
                           kapazitaet={}, abbrueche=abbruchliste,
                           arbeitsvorrat=vorratsliste,
                           laeufe=[], erzeugt="2026-11-10 13:00 UTC")
    pruefe("ST9a", qd.get("schema"), QUEUE_SCHEMA)
    pruefe("ST9b", [e["slug"] for e in qd["offen"]],
           ["2026-10-14-gas", "2026-10-14-strom", "2026-10-14-dsl"])
    pruefe("ST9c", [e["slug"] for e in qd["vorlauf"]], ["2026-10-14-heiz"])
    pruefe("ST9d", [e["status"] for e in qd["arbeitsvorrat"]],
           ["vorlauf", "faellig", "befund", "unvollstaendig"])
    # Der Vorrat ist KEINE Befundliste: ihm fehlt die Befund-id.
    pruefe("ST9e", any("id" in v or "text" in v for v in qd["arbeitsvorrat"]),
           False)
    # Und der Befund ist im Befundfeld – nicht im Vorrat.
    pruefe("ST9f", [b["id"] for b in qd["fachbefunde"]], ["a" * 20])
    # Die Zerlegung ist vollständig und überschneidungsfrei.
    pruefe("ST9g", {e["slug"] for e in qd["offen"]} |
           {e["slug"] for e in qd["vorlauf"]},
           {e["slug"] for e in qd["arbeitsvorrat"]})
    pruefe("ST9h", queue_invariante(qd), [])
    # Sabotage 1: ein Vorlauf-Eintrag rutscht zurück in `offen` – genau der
    # Zustand, den #1126 gemeldet hat. Die Wache MUSS ihn nennen.
    kaputt = {**qd, "offen": qd["offen"] + qd["vorlauf"]}
    pruefe("ST9i", any("Vorlauf-Artikel" in f
                       for f in queue_invariante(kaputt)), True)
    # Sabotage 2: ein Arbeitseintrag verschwindet aus `offen` – die
    # Zerlegung wäre unvollständig und die Arbeit unsichtbar.
    kaputt2 = {**qd, "offen": qd["offen"][:-1]}
    pruefe("ST9j", bool(queue_invariante(kaputt2)), True)
    # Sabotage 3: Befunddaten wandern in die Arbeitsliste – dieselbe
    # Schein-Sicherheit wie vor dem 07.11., nur in die andere Richtung.
    kaputt3 = {**qd, "offen": [dict(e, id="c" * 20) if e["slug"].endswith("gas")
                               else e for e in qd["offen"]]}
    pruefe("ST9k", any("Befunddaten" in f
                       for f in queue_invariante(kaputt3)), True)
    # Re-Dating-Vertrag (#1380): Ein Befund im Top-Level-Ledger behält seinen
    # Ursprungs-Slug (Provenienz für historische Entscheidungen), während
    # `uebersicht.fachbefunde` ihn über `faktenfrische_aliases` auf den
    # heutigen Slug projiziert. Nur eine durch `(id, ursprungs_slug)` im
    # Top-Level-Ledger gedeckte Projektion legitimiert den neuen Slug.
    qd_alias = queue_daten_bauen(
        uebersicht={"fachbefunde": [{
            "id": "d" * 20,
            "slug": "2026-11-22-strompreis",
            "ursprungs_slug": "2026-11-09-strompreis",
            "typ": "luecke",
        }]},
        fachbefunde=[{"id": "d" * 20, "slug": "2026-11-09-strompreis",
                      "typ": "luecke"}],
        kapazitaet={}, abbrueche=[],
        arbeitsvorrat=[{
            "slug": "2026-11-22-strompreis", "titel": "Strompreis",
            "grund": "frisch", "faellig": False, "frist": "2026-12-22",
            "geo": 80, "befund": True, "unvollstaendig": False,
        }],
        laeufe=[], erzeugt="2026-11-26 10:00 UTC")
    pruefe("ST9l", queue_invariante(qd_alias), [])
    kaputt4 = {
        **qd_alias,
        "uebersicht": {"fachbefunde": [{
            "id": "e" * 20,  # fremde ID – im Top-Level-Ledger nicht vorhanden
            "slug": "2026-11-22-strompreis",
            "ursprungs_slug": "2026-11-09-strompreis",
            "typ": "luecke",
        }]},
    }
    pruefe("ST9m", bool(queue_invariante(kaputt4)), True)

    if fehler:
        print("🛑 Selbsttest FAKTENFRISCHE rot:")
        for f in fehler:
            print("   -", f)
        return 2
    print(f"✅ Selbsttest Faktenfrische: {gezaehlt}/{gezaehlt} Fälle grün.")
    return 0


# ----------------------------------------------------------------------
# Queue-Datensatz: DREI FELDER, EINE WAHRHEIT (Schema 2)
# ----------------------------------------------------------------------

QUEUE_SCHEMA = 2
# Die vier Zustände eines Arbeitsvorrat-Eintrags. Drei davon sind ARBEIT
# (`offen`), einer ist VORLAUF:
#   faellig        – die Frist ist erreicht/überschritten
#   befund         – ein offener Fachbefund hängt an der Seite (F4)
#   unvollstaendig – der Lauf konnte die Seite nicht abschließen (Retry)
#   vorlauf        – Frist rückt näher, aber weder fällig noch befundbehaftet
QUEUE_STATUS_ARBEIT = ("faellig", "befund", "unvollstaendig")
QUEUE_STATUS = QUEUE_STATUS_ARBEIT + ("vorlauf",)


def lauf_ist_geprueft(lauf: dict) -> bool:
    """Hat dieser Lauf die Fachprüfung abgeschlossen?

    Dieselbe Regel wie in `verarbeite_seite` (`status.startswith("geprüft (")`):
    Alles andere – Ausfall, Timeout, unvollständige Antwort – lässt Arbeit
    stehen. Eine zweite Worterkennung daneben wäre eine zweite Wahrheit.
    """
    return str(lauf.get("fachpruefung") or "").startswith("geprüft (")


def queue_status_von(eintrag: dict) -> str:
    """Den Zustand eines Vorrat-Eintrags aus seinen Fakten ableiten.

    Die eine Stelle, an der `faellig`/`befund`/`unvollstaendig` zu einem
    Namen werden. Reihenfolge = Priorität der Begründung: Ein abgebrochener
    Lauf und ein offener Befund sind konkreter als die reine Fälligkeit.
    """
    if bool(eintrag.get("unvollstaendig")):
        return "unvollstaendig"
    if bool(eintrag.get("befund")):
        return "befund"
    if bool(eintrag.get("faellig")):
        return "faellig"
    return "vorlauf"


def feldgleich(a, b) -> bool:
    """Typgetreuer Wertvergleich für JSON-Daten.

    Gleiche Slugs reichen nicht: Eine veränderte Frist, ein fehlendes Feld
    oder eine andere Begründung in einer Kopie wäre ein zweiter Datenstand.
    Python hält 0 und False für gleich; JSON tut das nicht. Deshalb auch
    verschachtelte Werte typgetreu vergleichen.
    """
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(feldgleich(a[k], b[k]) for k in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(feldgleich(x, y) for x, y in zip(a, b))
    return a == b


def queue_invariante(daten: dict) -> list[str]:
    """Widersprüche im Queue-Datensatz – leere Liste heißt: beweisbar sauber.

    Der Vertrag von Schema 2 (Dauerheilung #1126, 10.11.2026):

      1. `arbeitsvorrat` ist die OBERMENGE; `offen` und `vorlauf` sind eine
         lückenlose, überschneidungsfreie Zerlegung (disjunkte Partition).
      2. `offen` führt ausschließlich ARBEIT – niemals einen Eintrag mit
         `status: vorlauf`. Damit kann „offen“ nicht wieder eine Seite
         führen, die laut eigener Angabe „frisch geprüft“ und erst in
         sieben Tagen fällig ist (der Befund zu #1126).
      3. `vorlauf` führt niemals fällige, befundbehaftete oder abgebrochene
         Arbeit – sonst wäre die Zerlegung eine zweite Wahrheit.
      4. Kein Eintrag der Arbeitsliste transportiert Befunddaten (`id`,
         `text`); Befunde stehen ausschließlich in `fachbefunde`.
      5. Jeder Eintrag nennt `slug`, `faellig` und `frist` (auch `null` ist
         eine Aussage) – ein Vorratseintrag ohne Termin ist keine Planung.
      6. Die Kopie in `offen` bzw. `vorlauf` ist feldgleich zum Vorrat.
         Gleiche Slugs bei abweichender Frist oder Begründung sind keine
         Partition, sondern zwei widersprechende Aussagen.

    Geprüft wird der DATENSATZ, nicht die Absicht: Der Schreiber darf einen
    widersprüchlichen Stand gar nicht erst persistieren (fail-closed).
    """
    fehler: list[str] = []
    for feld in ("arbeitsvorrat", "offen", "vorlauf", "fachbefunde"):
        if not isinstance(daten.get(feld), list):
            fehler.append(f"`{feld}` fehlt oder ist keine Liste")
    if fehler:
        return fehler

    def index(entries: list) -> dict[str, dict]:
        idx: dict[str, dict] = {}
        for eintrag in entries:
            if not isinstance(eintrag, dict):
                fehler.append("Eintrag ist kein Objekt")
                continue
            slug = eintrag.get("slug")
            if not isinstance(slug, str) or not slug.strip():
                fehler.append("Eintrag ohne Slug")
                continue
            if slug in idx:
                fehler.append(f"Slug doppelt im Vorrat: {slug}")
            idx[slug] = eintrag
        return idx

    vorrat = index(daten["arbeitsvorrat"])
    offen = index(daten["offen"])
    vorlauf = index(daten["vorlauf"])

    doppelt = set(offen) & set(vorlauf)
    if doppelt:
        fehler.append("Slug steht in `offen` UND `vorlauf`: "
                      + ", ".join(sorted(doppelt)))
    if set(offen) | set(vorlauf) != set(vorrat):
        fehlt = sorted(set(vorrat) - (set(offen) | set(vorlauf)))
        extra = sorted((set(offen) | set(vorlauf)) - set(vorrat))
        if fehlt:
            fehler.append("Eintrag fehlt in `offen`/`vorlauf`: "
                          + ", ".join(fehlt))
        if extra:
            fehler.append("Eintrag steht nur in `offen`/`vorlauf`: "
                          + ", ".join(extra))

    for slug in sorted(set(vorrat) & (set(offen) | set(vorlauf))):
        teil = offen[slug] if slug in offen else vorlauf[slug]
        if not feldgleich(vorrat[slug], teil):
            felder = sorted(k for k in set(vorrat[slug]) | set(teil)
                            if k not in vorrat[slug] or k not in teil
                            or not feldgleich(vorrat[slug][k], teil[k]))
            fehler.append(f"Vorrat und Partition widersprechen sich bei {slug}: "
                          + ", ".join(felder))

    # Befund-Einträge müssen im Ledger belegt sein – ein gesetztes `befund`
    # ohne Eintrag wäre eine Behauptung, keine Messung.
    # Top-Level `fachbefunde` bewahrt den Ursprungs-Slug (Provenienz für
    # historische Entscheidungen); `uebersicht.fachbefunde` enthält die über
    # `faktenfrische_aliases` auf den heutigen Slug projizierten offenen
    # Befunde (#1380). Ein projizierter Slug zählt nur dann als belegt, wenn
    # derselbe Befund (`id` UND `ursprungs_slug == top.slug`) tatsächlich im
    # Top-Level-Ledger steht – kein erfundenes Flag ohne Ledger-Beleg.
    befund_slugs = {b.get("slug") for b in daten["fachbefunde"]
                    if isinstance(b, dict)}
    befund_slugs |= {b.get("ursprungs_slug") for b in daten["fachbefunde"]
                     if isinstance(b, dict)}
    top_belege = {
        (b.get("id"), b.get("slug"))
        for b in daten["fachbefunde"]
        if isinstance(b, dict) and b.get("id") and b.get("slug")
    }
    uebersicht_obj = daten.get("uebersicht")
    if isinstance(uebersicht_obj, dict):
        for proj in uebersicht_obj.get("fachbefunde") or []:
            if not isinstance(proj, dict):
                continue
            p_slug = proj.get("slug")
            p_ursprung = proj.get("ursprungs_slug")
            p_id = proj.get("id")
            if p_slug and p_ursprung and (p_id, p_ursprung) in top_belege:
                befund_slugs.add(p_slug)
    # Ein Abbruch ist ebenfalls ein Beleg – er steht in `abbrueche` mit dem
    # Slug der Seite. Ohne ihn ist `unvollstaendig` eine unbelegte Behauptung
    # (siehe die Prüfungen unten).
    abbruch_slugs = {a.get("slug") for a in (daten.get("abbrueche") or [])
                     if isinstance(a, dict)}
    # Dritter Beleg: der Lauf-Eintrag selbst. `verarbeite_seite` gibt eine
    # Seite als „nicht abgeschlossen“ zurück, wenn die Fachprüfung nicht
    # „geprüft (…)“ lautet (Ausfall, Timeout, unvollständige Antwort). Diese
    # Seite braucht einen Wiederholungslauf – und der Lauf steht mit seinem
    # Status in `laeufe`. Ein `unvollstaendig` ohne diese drei Belege wäre
    # eine Behauptung, die niemand mehr einlösen kann.
    offene_laeufe = {l.get("slug") for l in (daten.get("laeufe") or [])
                     if isinstance(l, dict) and not lauf_ist_geprueft(l)}

    for slug, eintrag in offen.items():
        status = eintrag.get("status")
        if status == "vorlauf":
            fehler.append(f"`offen` führt einen Vorlauf-Artikel: {slug} "
                          f"(„{eintrag.get('grund', 'ohne Grund')}“)")
        elif status == "befund" and slug not in befund_slugs:
            fehler.append(f"`offen` behauptet Befund, das Ledger kennt keinen: "
                          f"{slug}")
        elif status not in QUEUE_STATUS_ARBEIT:
            fehler.append(f"`offen`-Eintrag mit unbekanntem Status "
                          f"{status!r}: {slug}")
        elif status == "faellig" and not eintrag.get("faellig"):
            fehler.append(f"`offen`-Eintrag behauptet Fälligkeit, "
                          f"`faellig` ist falsch: {slug}")
        elif status == "befund" and not eintrag.get("befund"):
            fehler.append(f"`offen`-Eintrag behauptet Befund, "
                          f"`befund` ist falsch: {slug}")
        elif status == "unvollstaendig" and not eintrag.get("unvollstaendig"):
            fehler.append(f"`offen`-Eintrag behauptet Abbruch, "
                          f"`unvollstaendig` ist falsch: {slug}")

    # Die beiden Behauptungen werden STATUSUNABHÄNGIG geprüft (17.11.2026).
    # Vorher hingen sie in einer `elif`-Kette: Ein Eintrag mit Status
    # `unvollstaendig` kam an der Befund-Prüfung nie vorbei. Genau so stand am
    # 17.11.2026 eine Seite in `offen`, deren `befund: true` das Ledger nicht
    # kannte und deren `unvollstaendig: true` kein Lauf als Abbruch führte –
    # ARBEIT, die niemand je abschließen konnte (#1126-Klasse).
    for slug, eintrag in {**offen, **vorlauf}.items():
        if eintrag.get("befund") and slug not in befund_slugs:
            fehler.append(f"`befund` ist gesetzt, das Ledger kennt keinen "
                          f"offenen Befund für: {slug}")
        if eintrag.get("unvollstaendig") and slug not in abbruch_slugs \
                and slug not in befund_slugs and slug not in offene_laeufe:
            fehler.append(f"`unvollstaendig` ist gesetzt, aber kein Abbruch "
                          f"und kein Befund belegt ihn: {slug}")

    for slug, eintrag in vorlauf.items():
        status = eintrag.get("status")
        if status != "vorlauf":
            fehler.append(f"`vorlauf` führt Arbeit (Status {status!r}): {slug}")
        if eintrag.get("faellig"):
            fehler.append(f"`vorlauf` führt eine fällige Seite: {slug}")
        if eintrag.get("befund"):
            fehler.append(f"`vorlauf` führt eine befundbehaftete Seite: {slug}")
        if eintrag.get("unvollstaendig"):
            fehler.append(f"`vorlauf` führt eine abgebrochene Seite: {slug}")

    for slug, eintrag in {**offen, **vorlauf}.items():
        # Der Status ist eine ABLEITUNG, keine Behauptung: Wer ihn von Hand
        # setzt, kann `offen` und `vorlauf` gegeneinander verdrehen, ohne dass
        # die Zerlegung auffällt. Diese Zeile schließt die letzte Lücke.
        erwartet = queue_status_von(eintrag)
        if eintrag.get("status") != erwartet:
            fehler.append(f"Status {eintrag.get('status')!r} passt nicht zu den "
                          f"Fakten ({erwartet!r}): {slug}")
        if "id" in eintrag or "text" in eintrag:
            fehler.append(f"Befunddaten im Arbeitsvorrat: {slug}")
        if "frist" not in eintrag:
            fehler.append(f"Arbeitsvorrat-Eintrag ohne `frist`: {slug}")
        if not isinstance(eintrag.get("faellig"), bool):
            fehler.append(f"Arbeitsvorrat-Eintrag ohne boolesches "
                          f"`faellig`: {slug}")
        for feld in ("befund", "unvollstaendig"):
            if feld in eintrag and not isinstance(eintrag[feld], bool):
                fehler.append(f"Arbeitsvorrat-Eintrag ohne boolesches "
                              f"`{feld}`: {slug}")

    if type(daten.get("schema")) is not int or daten["schema"] != QUEUE_SCHEMA:
        fehler.append(f"`schema` ist {daten.get('schema')!r}, "
                      f"erwartet Ganzzahl {QUEUE_SCHEMA}")
    return fehler


def queue_daten_bauen(*, uebersicht, fachbefunde, kapazitaet, abbrueche,
                      arbeitsvorrat, laeufe, erzeugt) -> dict:
    """Der Queue-Datensatz – rein, ohne Datei, ohne Netz, ohne Uhr.

    SCHEMA 2 (Dauerheilung #1126, 10.11.2026)
    -----------------------------------------
    Bis heute hieß die Arbeitssliste nur `offen`; am 07.11. wurde sie
    zusätzlich `arbeitsvorrat` genannt und `offen` als gleichlautender Alias
    stehen gelassen. Damit war der Name ehrlich, der Inhalt aber nicht: Ein
    Eintrag konnte „offen“ heißen und gleichzeitig sagen „frisch geprüft vor
    23 Tagen (Frist in 7 Tagen), `faellig: false`“ – ein Satz, der sich
    selbst widerspricht (#1126). Wer die Queue liest, musste wissen, dass
    „offen“ nicht „offen“ bedeutet.

    Jetzt gilt EINE Regel, an der Erzeuger, Migration und Wächter hängen:

      * `offen`    = ARBEIT. Fällig, befundbehaftet oder abgebrochen.
      * `vorlauf`  = Seiten, deren Frist rückt, die aber (noch) keine Arbeit
                     sind – mit Grund und Frist.
      * `arbeitsvorrat` = die Obermenge beider (Planung/Kapazität).
      * `fachbefunde`   = Befunde, ausschließlich hier.

    Ein Eintrag trägt seinen Zustand selbst (`status`), abgeleitet aus
    `faellig`/`befund`/`unvollstaendig` – keine zweite Wahrheit. Vor dem
    Zurückgeben prüft `queue_invariante` die Zerlegung; ein widersprüchlicher
    Datensatz wird verweigert (fail-closed), nicht geschrieben.
    """
    eintraege: list[dict] = []
    gesehen: set[str] = set()
    for roh in arbeitsvorrat:
        if not isinstance(roh, dict):
            raise ValueError("Arbeitsvorrat-Eintrag ist kein Objekt")
        eintrag = dict(roh)
        slug = eintrag.get("slug")
        if not isinstance(slug, str) or not slug.strip():
            raise ValueError("Arbeitsvorrat-Eintrag ohne Slug")
        if slug in gesehen:
            raise ValueError(f"Slug doppelt im Arbeitsvorrat: {slug}")
        gesehen.add(slug)
        eintrag["status"] = queue_status_von(eintrag)
        eintraege.append(eintrag)

    daten = {
        "schema": QUEUE_SCHEMA,
        "erzeugt": erzeugt,
        "uebersicht": uebersicht,
        "fachbefunde": fachbefunde,
        "kapazitaet": kapazitaet,
        "abbrueche": abbrueche,
        "arbeitsvorrat": eintraege,
        "offen": [e for e in eintraege if e["status"] in QUEUE_STATUS_ARBEIT],
        "vorlauf": [e for e in eintraege if e["status"] == "vorlauf"],
        "laeufe": laeufe,
    }
    probleme = queue_invariante(daten)
    if probleme:
        raise ValueError("Queue nicht widerspruchsfrei: " + "; ".join(probleme))
    return daten


def queue_normalisieren(apply: bool = False, pfad: str = QUEUE_PFAD, *,
                         erzeugt: str | None = None) -> dict:
    """Eine BESTEHENDE Queue auf Schema 2 heben – ohne Lauf, Netz oder Uhr.

    Die Migration ist bewusst keine Neuerzeugung: Sie liest den vorhandenen
    Arbeitsvorrat, ergänzt die beiden Fakten, die der Erzeuger kennt
    (`befund` aus dem Ledger, `unvollstaendig` aus dem Eintrag), und lässt
    `queue_daten_bauen` die Zerlegung rechnen. Kein Eintrag wird gelöscht,
    keine Frist, kein Grund und kein `erzeugt`-Stempel erfunden. Zweimal
    ausgeführt ändert sie nichts (idempotent).
    """
    quelle = Path(pfad)
    if not quelle.exists():
        return {"ok": False, "fehler": f"Queue fehlt: {pfad}"}
    try:
        # Derselbe strenge Leser wie im Ledger: Doppelte JSON-Schlüssel
        # dürfen nicht unbemerkt von der Migration überschrieben werden.
        alt = ledger._json_object(quelle)
    except (OSError, ValueError) as exc:
        return {"ok": False, "fehler": f"Queue nicht lesbar: {exc}"}

    schema = alt.get("schema")
    if schema is not None and (type(schema) is not int or schema not in (1, QUEUE_SCHEMA)):
        return {"ok": False, "fehler": f"Unbekanntes Queue-Schema: {schema!r}"}
    if schema != QUEUE_SCHEMA and (isinstance(alt.get("offen"), list)
          and isinstance(alt.get("arbeitsvorrat"), list)
          and json.dumps(alt["offen"], sort_keys=True)
          != json.dumps(alt["arbeitsvorrat"], sort_keys=True)):
        # In Schema 1 waren beide Namen Aliase. Ein Widerspruch könnte
        # Einträge nur in einem der Felder tragen – nicht blind verwerfen.
        return {"ok": False, "fehler": "Schema-1-Listen `offen` und `arbeitsvorrat` widersprechen sich"}

    bestand = alt.get("arbeitsvorrat")
    if not isinstance(bestand, list):
        # Schema 1: `offen` war die einzige Liste.
        bestand = alt.get("offen")
    if not isinstance(bestand, list):
        return {"ok": False, "fehler": "Weder `arbeitsvorrat` noch `offen` "
                                       "ist eine Liste"}
    for roh in bestand:
        if not isinstance(roh, dict):
            return {"ok": False, "fehler": "Arbeitsvorrat-Eintrag ist kein "
                                           "Objekt"}
        # Auch in älteren Schemata darf ein String wie "false" nicht durch
        # bool(...) als True interpretiert oder beim Neuableiten überschrieben
        # werden. Bei unklaren Fakten muss ein Mensch den Datensatz prüfen.
        for feld in ("faellig", "befund", "unvollstaendig"):
            if feld in roh and not isinstance(roh[feld], bool):
                return {"ok": False, "fehler": f"{roh.get('slug', '?')}: "
                                               f"`{feld}` ist nicht boolesch"}

    try:
        fachbefunde = ledger.zusammenfuehren(alt, [])
        offene = ledger.offene_eintraege(fachbefunde,
                                         ledger.entscheidungen_laden())
    except Exception as exc:  # noqa: BLE001 – Ledger bleibt die eine Quelle
        return {"ok": False, "fehler": f"Ledger nicht lesbar: {exc}"}
    offene_slugs = {b.get("slug") for b in offene}
    offene_slugs |= {b.get("ursprungs_slug") for b in offene}
    abbrueche = alt.get("abbrueche") or []
    abbruch_slugs = {a.get("slug") for a in abbrueche if isinstance(a, dict)}
    offene_laeufe = {l.get("slug") for l in (alt.get("laeufe") or [])
                     if isinstance(l, dict) and not lauf_ist_geprueft(l)}

    def _fakten_neu(eintrag: dict) -> dict:
        """Nur die ABGELEITETEN Fakten neu setzen – Frist, Grund, Geo bleiben.

        Mehr heilt die Normalisierung nicht: Was ein Mensch an Fristen oder
        an der Zerlegung verdreht hat, ist ein Befund und wird unten
        verweigert, nicht stillschweigend überschrieben.
        """
        neu = dict(eintrag)
        slug = neu.get("slug")
        neu["befund"] = slug in offene_slugs
        neu["unvollstaendig"] = (slug in abbruch_slugs
                                 or slug in offene_slugs
                                 or slug in offene_laeufe)
        neu["status"] = queue_status_von(neu)
        return neu

    uebersicht_alt = alt.get("uebersicht") or {}
    uebersicht_eff = uebersicht_alt
    if isinstance(uebersicht_alt, dict):
        top_slugs = {b.get("slug") for b in fachbefunde if isinstance(b, dict)}
        vorhandene_proj = {
            (b.get("id"), b.get("slug"))
            for b in (uebersicht_alt.get("fachbefunde") or [])
            if isinstance(b, dict)
        }
        braucht_proj = any(
            b.get("slug") not in top_slugs
            and b.get("ursprungs_slug") in top_slugs
            and (b.get("id"), b.get("slug")) not in vorhandene_proj
            for b in offene
            if isinstance(b, dict)
        )
        if braucht_proj:
            uebersicht_eff = dict(uebersicht_alt, fachbefunde=offene)

    # VORABPRÜFUNG AM ABGELEITETEN DATENSATZ (17.11.2026)
    # ---------------------------------------------------
    # Zwei Dinge waren bisher falsch: Die Vorabprüfung verweigerte eine
    # Queue, deren `befund`/`unvollstaendig` nur noch nicht neu abgeleitet
    # waren (also genau die Fälle, für die es die Normalisierung gibt), und
    # sie erbte `unvollstaendig` ungeprüft weiter. Jetzt wird das Ergebnis
    # der Ableitung geprüft – und was danach noch widersprüchlich ist
    # (Frist neben dem Vorrat, Alias-Verlust, falscher Typ), wird verweigert.
    if schema == QUEUE_SCHEMA:
        vorrat_neu = [_fakten_neu(e) for e in alt.get("arbeitsvorrat") or []]
        nach_slug = {e.get("slug"): e for e in vorrat_neu}

        def _feldgleich_zum_vorrat(liste: list) -> bool:
            """Stehen in dieser Liste dieselben FRISTEN wie im Vorrat?

            Nur dann darf die Zerlegung neu gerechnet werden. Weicht eine
            Frist oder ein Grund ab, ist nicht entscheidbar, welche der
            beiden Fassungen gilt – das bleibt ein Befund (fail-closed) und
            wird nicht überschrieben.
            """
            for eintrag in liste:
                soll = nach_slug.get(eintrag.get("slug"))
                if soll is None or not feldgleich(_fakten_neu(eintrag), soll):
                    return False
            return True

        if _feldgleich_zum_vorrat(alt.get("offen") or []) \
                and _feldgleich_zum_vorrat(alt.get("vorlauf") or []):
            # Die Zerlegung ist eine Ableitung: Status und Listenzugehörigkeit
            # werden neu gerechnet. Genau das ist der Befund vom 17.11.2026 –
            # eine Seite lag mit abgeleitetem Status `unvollstaendig` in
            # `vorlauf`, weil das Flag geerbt und nie neu geprüft wurde.
            probe = dict(
                alt, uebersicht=uebersicht_eff, arbeitsvorrat=vorrat_neu,
                offen=[e for e in vorrat_neu
                       if e["status"] in QUEUE_STATUS_ARBEIT],
                vorlauf=[e for e in vorrat_neu if e["status"] == "vorlauf"])
        else:
            probe = dict(
                alt, uebersicht=uebersicht_eff, arbeitsvorrat=vorrat_neu,
                offen=[_fakten_neu(e) for e in alt.get("offen") or []],
                vorlauf=[_fakten_neu(e) for e in alt.get("vorlauf") or []])
        probleme = queue_invariante(probe)
        if probleme:
            return {"ok": False,
                    "fehler": "Queue widersprüchlich: " + "; ".join(probleme)}

    # Der Ledger ist die Wahrheit über offene Befunde, `abbrueche` die über
    # Abbrüche – nicht das Feld einer alten Datei. Beide Fakten werden
    # deshalb neu gesetzt, nie geerbt. Ein geerbtes `unvollstaendig` machte
    # eine frisch geprüfte Seite für immer zur ARBEIT – der Befund vom
    # 17.11.2026 (#1126-Klasse).
    eintraege = [_fakten_neu(roh) for roh in bestand]

    try:
        neu = queue_daten_bauen(
            uebersicht=uebersicht_eff,
            fachbefunde=fachbefunde,
            kapazitaet=alt.get("kapazitaet") or {},
            abbrueche=abbrueche,
            arbeitsvorrat=eintraege,
            laeufe=alt.get("laeufe") or [],
            erzeugt=erzeugt or alt.get("erzeugt") or jetzt_utc())
    except ValueError as exc:
        return {"ok": False, "fehler": str(exc)}

    # Erweiterungsfelder gehören dem vorhandenen Datensatz. Der Schemawechsel
    # darf sie nicht still löschen, auch wenn der Generator sie nicht kennt.
    for feld, wert in alt.items():
        if feld not in neu:
            neu[feld] = wert

    bericht = {
        "ok": True,
        "geschrieben": False,
        "vorher": {"schema": alt.get("schema"),
                   "offen": len(alt.get("offen") or []),
                   "vorlauf": len(alt.get("vorlauf") or [])},
        "nachher": {"schema": neu["schema"],
                    "arbeitsvorrat": len(neu["arbeitsvorrat"]),
                    "offen": len(neu["offen"]),
                    "vorlauf": len(neu["vorlauf"]),
                    "befund": sum(1 for e in neu["offen"]
                                  if e["status"] == "befund"),
                    "unvollstaendig": sum(1 for e in neu["offen"]
                                          if e["status"] == "unvollstaendig")},
    }
    if apply:
        tmp = Path(str(quelle) + ".tmp")
        with tmp.open("w", encoding="utf-8") as fh:
            json.dump(neu, fh, ensure_ascii=False, indent=2)
        tmp.replace(quelle)
        bericht["geschrieben"] = True
    return bericht


# ----------------------------------------------------------------------
# Hauptlauf
# ----------------------------------------------------------------------

def main() -> int:
    p = argparse.ArgumentParser(description="Faktenfrische: Agent-Reach-Recherche + Claude-Fachprüfung")
    p.add_argument("--apply", action="store_true",
                   help="Belegkette (`quellen`) und `faktencheck` ins Frontmatter schreiben")
    p.add_argument("--neu", action="store_true",
                   help="nur Artikel ohne `faktencheck` (Content-Erstellung)")
    p.add_argument("--file", help="genau diesen Artikel prüfen (Pfad zur index.md)")
    p.add_argument("--erlaube-reserve", action="store_true",
                   help="nur zusammen mit --file: erlaubt der Reserve-Kette "
                        "(reserve_finisher.py), einen Reserve-Entwurf vor der "
                        "Neuzertifizierung zu prüfen (#1230)")
    p.add_argument("--max", type=int, help="Budget je Lauf überschreiben")
    p.add_argument("--scope", choices=("alle", "posts", "pillar"), default="alle",
                   help="Bereich: posts = Blogartikel, pillar = Ratgeberseiten, "
                        "alle = beides (Default)")
    p.add_argument("--offline", action="store_true", help="ohne Netzabruf (nur GEO-Reife)")
    p.add_argument("--strict", action="store_true", help="Exit 1 bei offenen Befunden")
    p.add_argument("--selftest", action="store_true")
    p.add_argument("--queue-normalisieren", action="store_true",
                   help="bestehende Queue auf Schema 2 heben (offen=Arbeit, "
                        "vorlauf=Termine); ohne --apply Trockenlauf, ohne "
                        "Recherche, Netz oder Artikeländerung")
    args = p.parse_args()

    if args.selftest:
        return selftest()
    # EINE Laufzeit für Dossier, Report, Queue, Ledger und Historie. Wer sie
    # fünfmal neu liest, kann fünf verschiedene Minuten in einem Lauf beweisen.
    lauf_zeit = jetzt_utc()
    if args.queue_normalisieren:
        if args.apply and selftest() != 0:
            return 2
        bericht = queue_normalisieren(apply=args.apply, erzeugt=lauf_zeit)
        if not bericht.get("ok"):
            print(f"🛑 Queue-Migration nicht möglich: {bericht['fehler']}",
                  file=sys.stderr)
            return 2
        n = bericht["nachher"]
        print(f"{'✅' if bericht['geschrieben'] else 'Trockenlauf:'} "
              f"Queue-Schema {n['schema']} · {n['arbeitsvorrat']} Einträge · "
              f"offen {n['offen']} (Befund {n['befund']}, "
              f"unvollständig {n['unvollstaendig']}) · "
              f"Vorlauf {n['vorlauf']}"
              + ("" if bericht["geschrieben"] else " – mit --apply schreiben"))
        return 0
    if args.max is not None and args.max < 1:
        p.error("--max muss mindestens 1 sein")
    if args.erlaube_reserve and not args.file:
        p.error("--erlaube-reserve ist nur zusammen mit --file zulässig")

    # Sabotage-Schutz: kein Schreibvorgang ohne grünen Selbsttest.
    if args.apply and selftest() != 0:
        return 2

    cfg = lade_config()
    stichtag = heute()
    try:
        ledger_vorher = ledger._json_object(Path(QUEUE_PFAD))
        ledger.zusammenfuehren(ledger_vorher, [])
        ledger.entscheidungen_laden()
    except Exception as exc:
        print(f"🛑 Fachbefund-Ledger vor dem Lauf nicht beweisbar: {exc}", file=sys.stderr)
        return 2

    if args.file:
        art = lade_artikel(args.file)
        if not art:
            print(f"🛑 Artikel nicht lesbar: {args.file}", file=sys.stderr)
            return 2
        bestand = [art]
    else:
        bestand = alle_artikel(args.scope)

    budget, budget_info = budget_fuer_lauf(cfg, bestand, stichtag, args.max,
                                           auto_erlaubt=not args.neu)
    vorlauf = int((cfg.get("planung") or {}).get("vorlauf_tage", 7))

    # Reserve-/Entwurfsartikel zählen als „neu“ – sie sollen VOR der
    # Veröffentlichung ihre Erstrecherche bekommen.
    # `--file` ist ein ausdrücklicher Auftrag des Aufrufers an genau EINE
    # Datei – der Kette (Reserve) ebenso wie einer gezielten Hold-Rettung.
    # Der Korpus-Lauf bleibt an die Fristen gebunden (C45); die Erzwingung
    # ist ein Einzelpflaster (siehe arbeitsvorrat).
    # Halte retten den Korpus-Lauf aus dem Stillstand: Ein Cadence-Hold mit
    # eindeutigem „faktenfrische:“-Grund ist eine Arbeitsanweisung, keine
    # Fristangelegenheit – im Erstellungstakt (`--neu`) und im Einzelpfad
    # (`--file`) gibt es sie bewusst nicht.
    halte_beruecksichtigen = not (args.neu or args.file)
    kandidaten, vorlauf_kandidaten, halt_kandidaten, geo_luecken, geo_werte = \
        arbeitsvorrat(bestand, cfg, stichtag, vorlauf_tage=vorlauf,
                      neu=bool(args.neu), erzwinge=bool(args.file),
                      halte=halte_beruecksichtigen)

    # Reihenfolge: EDF (früheste Frist zuerst) → Erstrecherche vor allem
    # → Ratgeber-Silo vor Einzelartikel (eine Silo-Seite trägt die interne
    # Verlinkung vieler Artikel) → Slug als stabiler letzter Schlüssel.
    #
    # WARUM EDF (Reparatur #912): Die alte Reihenfolge sortierte nach
    # Prioritätsklasse (saisonal/YMYL vor standard). Bei dauerhaftem
    # Rückstand verhungerten die Standard-Seiten (90 Tage) unbegrenzt,
    # obwohl sie längst überfällig waren – die Klasse war stärker als die
    # Frist. Earliest-Deadline-First ist die Reihenfolge, die nachweislich
    # die wenigsten Fristen reißt, und sie macht Verhungern unmöglich.
    # ARBEITBARE SEITEN ZUERST (21.12.2026, WF-AFEB): Seiten, die dieser Lauf
    # beweisbar nicht schreiben wird (versiegelte Freigabe #826,
    # bytegebundener Reserve-Entwurf #900), bleiben in `kandidaten` – sie
    # gehören in Report und Deckungsrechnung –, belegen aber KEIN Budget
    # mehr. Vorher entschieden sie mit, welche Seiten arbeiten: die
    # Fristenordnung beginnt mit der ältesten Frist, und genau dort standen
    # die gesperrten Seiten. Die vier F1-Blocker der Release-Scorecard
    # (Frist 20./21.12.) fielen dadurch jeden Tag aus dem Budget.
    arbeitsbar: list[dict] = []
    gesperrt: list[tuple[str, str]] = []
    for art in kandidaten + vorlauf_kandidaten:
        grund = nicht_arbeitsbar(art, erlaube_reserve=bool(args.erlaube_reserve),
                                 stichtag=stichtag)
        if grund is None:
            arbeitsbar.append(art)
        else:
            gesperrt.append((art.get("slug") or "?", grund))

    reihenfolge = sorted(arbeitsbar,
                           key=lambda a: edf_schluessel(a, a["_faellig"]))

    # HOLD-QUOTE (Reparatur 14.12.2026, Arena #1536): Ein Hold blockiert die
    # Publikation, solange seine Befunde offen sind – er ist dringlicher als
    # jede Frist. Deshalb bekommt er eine eigene Quote vorn; die Fristen
    # bleiben daneben und verhungern nicht, weil die Quote begrenzt ist.
    # Die Quote nimmt die ÄLTESTEN Holds (halt_alter), nicht die
    # alphabetisch ersten – ein begrenztes Budget muss dort ansetzen, wo der
    # Schaden am längsten läuft.
    halt_auswahl = sorted(halt_kandidaten, key=halt_alter)[:HALT_QUOTE]
    halt_slugs = {a.get("slug") for a in halt_auswahl}
    auswahl = (halt_auswahl
               + [a for a in reihenfolge if a.get("slug") not in halt_slugs])
    auswahl = auswahl[:budget]

    print(f"Faktenfrische: {len(bestand)} Artikel im Blick · {len(kandidaten)} fällig · "
          f"{len(vorlauf_kandidaten)} im Vorlauf ({vorlauf} Tage) · "
          f"{len(halt_auswahl)} Hold-Rettung · "
          f"{len(gesperrt)} nicht arbeitsbar (Siegel/Reserve, kein Budget) · "
          f"{len(auswahl)} in diesem Lauf (Budget {budget}, {budget_info['quelle']})"
          + (" · OFFLINE" if args.offline else ""))
    for slug, grund in gesperrt:
        print(f"  ⏸ kein Budget: {slug} – {grund}")

    laeufe, befunde_gesamt, unvollstaendig, abbrueche = [], 0, [], []
    for art in auswahl:
        # Seiten-Isolation (#984): Ein Fehler auf EINER Seite beendet nicht
        # den Lauf. Sonst gehen Queue, Report und Ledger verloren – und mit
        # ihnen die Befunde der Seiten, die längst geschrieben waren.
        try:
            eintrag, offen = verarbeite_seite(
                art, cfg, trocken=args.offline, schreiben=args.apply,
                erlaube_reserve=bool(args.erlaube_reserve and args.file),
                stichtag=stichtag, erzeugt=lauf_zeit)
        except Exception as exc:  # noqa: BLE001 – Beweise überleben den Fehler
            fehler = f"{type(exc).__name__}: {exc}"
            abbrueche.append({"slug": art.get("slug") or "?", "fehler": fehler})
            print(f"  🛑 Seite abgebrochen – der Lauf macht weiter: {fehler}",
                  file=sys.stderr)
            traceback.print_exc()
            continue
        laeufe.append(eintrag)
        befunde_gesamt += len(eintrag["befunde"])
        if offen:
            unvollstaendig.append(art)

    # Ein Lauf ersetzt nie die offene Redaktions-Queue. Auch eine spätere
    # "ohne Befund"-Antwort löscht keinen menschlich zu entscheidenden Fund.
    try:
        fachbefunde = ledger.zusammenfuehren(
            ledger_vorher,
            [{**b, "id": ledger.befund_id(l["slug"], b), "slug": l["slug"],
              "fassung_sha256": l["fassung_sha256"],
              "text_sha256": l.get("text_sha256", ""),
              "zuletzt_gesehen": lauf_zeit}
             for l in laeufe for b in l["befunde"]])
        offene_fachbefunde = ledger.offene_eintraege(
            fachbefunde, ledger.entscheidungen_laden())
    except Exception as exc:
        print(f"🛑 Fachbefund-Ledger nicht beweisbar: {exc}", file=sys.stderr)
        return 2

    # Deckungsnachweis für Bericht und Queue: EINE Rechnung, zwei Leser.
    kapazitaet = budget_info.get("plan") or _kapazitaet_nachrechnen(
        cfg, bestand, budget, stichtag)

    uebersicht = {
        "gesamt": len(bestand),
        "ratgeber": sum(1 for a in bestand if a.get("bereich") == "ratgeber"),
        "faellig": len(kandidaten),
        "vorlauf": len(vorlauf_kandidaten),
        "bearbeitet": len(auswahl),
        "budget": budget,
        "budget_quelle": budget_info.get("quelle"),
        "geo_schnitt": round(sum(geo_werte) / len(geo_werte)) if geo_werte else 0,
        "befunde": len(offene_fachbefunde),
        "befunde_im_lauf": befunde_gesamt,
        "fachbefunde": offene_fachbefunde,
        "geo_luecken": geo_luecken,
        "deckung_prozent": kapazitaet.get("deckung_prozent"),
        "bedarf_je_woche": kapazitaet.get("bedarf_je_woche"),
        "abbau_tage": kapazitaet.get("abbau_tage"),
        "nachhol_frist_tage": kapazitaet.get("nachhol_frist_tage"),
        "abbrueche": len(abbrueche),
    }
    report_schreiben(laeufe, uebersicht, trocken=not args.apply,
                     abbrueche=abbrueche, erzeugt=lauf_zeit)

    # Arbeitsvorrat = Seiten, die noch nicht dran waren (mit Frist) PLUS die
    # in diesem Lauf abgebrochenen. Das ist KEINE Befundliste; die Begründung
    # steht bei `queue_daten_bauen`. Drei Felder, eine Wahrheit (#1126):
    # `offen` führt nur Arbeit, `vorlauf` nur Termine, `arbeitsvorrat` beide.
    offene_slugs = {b.get("slug") for b in offene_fachbefunde}
    offene_slugs |= {b.get("ursprungs_slug") for b in offene_fachbefunde}

    def vorrats_eintrag(art: dict, abgebrochen: bool = False) -> dict:
        return {
            "slug": art["slug"], "titel": art["titel"],
            "grund": art["_faellig"]["grund"],
            "faellig": bool(art["_faellig"]["faellig"]),
            "frist": (art["_faellig"]["frist"].isoformat()
                      if art["_faellig"].get("frist") else None),
            "geo": art["_geo"]["prozent"],
            "befund": art["slug"] in offene_slugs,
            "unvollstaendig": abgebrochen,
        }

    arbeitsvorrat_eintraege = (
        [vorrats_eintrag(a, abgebrochen=True) for a in unvollstaendig]
        + [vorrats_eintrag(a) for a in reihenfolge[budget:]])
    try:
        queue_daten = queue_daten_bauen(
            uebersicht=uebersicht, fachbefunde=fachbefunde,
            kapazitaet=kapazitaet, abbrueche=abbrueche,
            arbeitsvorrat=arbeitsvorrat_eintraege, laeufe=laeufe,
            erzeugt=lauf_zeit)
    except ValueError as exc:
        # Fail-closed: Ein widersprüchlicher Datensatz wird nicht geschrieben.
        # Die vorherige Queue bleibt stehen; der Lauf ist laut rot (#1126).
        print(f"🛑 Queue nicht widerspruchsfrei baubar: {exc}", file=sys.stderr)
        return 2
    queue_tmp = Path(str(QUEUE_PFAD) + ".tmp")
    with queue_tmp.open("w", encoding="utf-8") as fh:
        json.dump(queue_daten, fh, ensure_ascii=False, indent=2)
    queue_tmp.replace(QUEUE_PFAD)

    if laeufe:
        with open(HISTORIE_PFAD, "a", encoding="utf-8") as fh:
            for l in laeufe:
                fh.write(json.dumps({"zeit": lauf_zeit, **{k: v for k, v in l.items()
                                                             if k != "befunde"},
                                     "befunde": len(l["befunde"])},
                                    ensure_ascii=False) + "\n")

    print(f"\nGEO-Reife im Bestand: {uebersicht['geo_schnitt']} % · "
          f"Report: {os.path.relpath(REPORT_PFAD, BLOG_DIR)}")

    # „Keine Quelle erreichbar“ ist eine Aussage über ALLE Seiten. Eine
    # abgebrochene Seite ist keine Messung – ohne diese Bedingung hätte
    # `all()` über eine leere Liste die Klasse „Netz tot“ erfunden (#984).
    alle_kanaele_tot = (bool(auswahl) and not abbrueche
                        and len(laeufe) == len(auswahl)
                        and all(l["treffer"] == 0 and l["fehler"] for l in laeufe))
    if alle_kanaele_tot and not args.offline:
        print("⚠ Keine einzige Quelle erreichbar – Kanalmatrix prüfen.", file=sys.stderr)
        return 3
    if abbrueche:
        # Kein stiller Teilerfolg: Die Beweise sind geschrieben, der Lauf ist
        # es nicht. Der Exit nennt die Klasse, die Step-Summary die Ursache.
        print(f"⚠ {len(abbrueche)} Seite(n) brachen ab – Queue, Report und Ledger "
              "sind gesichert; Ursachen siehe unten.", file=sys.stderr)
        for a in abbrueche:
            print(f"   - {a['slug']}: {a['fehler']}", file=sys.stderr)
        return 5
    if args.apply and unvollstaendig:
        print("⚠ Recherche oder Schreibvorgang unvollständig – betroffene Artikel bleiben in der Queue.",
              file=sys.stderr)
        return 4
    if args.strict and befunde_gesamt:
        return 1
    return 0


# ----------------------------------------------------------------------
# Offline-Wirkungsprobe: der ECHTE Schreib-/Re-Queue-Pfad unter fester Uhr
# ----------------------------------------------------------------------
# Diese Definition steht bewusst am ENDE des Moduls und ist damit die letzte
# Bindung des Namens `wirkungsprobe`. Wird irgendwo weiter oben noch ein
# älteres, datumsabhängiges Exemplar eingemischt (harte Jahreszahl statt
# Testdatum), kann es diese geprüfte Fassung nicht wieder überschreiben.
# ----------------------------------------------------------------------

_WIRKUNGSPROBE_ERGEBNIS: dict[dt.date, int] = {}


def wirkungsprobe(testdatum: dt.date | None = None) -> int:
    """Beweist den Schreibpfad an temporären Bytes – ohne Netz, ohne Korpus.

    Fixtures sind RELATIV zum Testdatum gebaut, ihre mtime wird ABSOLUT
    gestempelt. Erwartet wird `faktencheck: <testdatum>` und nicht ein
    Literal wie `2026-`: sonst wäre die Probe selbst eine Zeitbombe.
    Mehrfachaufrufe (Selbsttest + ergänzte Prüfzeile) sind gecacht.
    """
    tag = testdatum or _SELFTEST_STICHTAG or SELFTEST_TESTDATUM
    if tag not in _WIRKUNGSPROBE_ERGEBNIS:
        _WIRKUNGSPROBE_ERGEBNIS[tag] = _wirkungsprobe_einmal(tag)
    return _WIRKUNGSPROBE_ERGEBNIS[tag]


def _wirkungsprobe_einmal(tag: dt.date) -> int:
    import unittest.mock
    import park_state  # noqa: PLC0415 – erst im Probeblock nötig
    import publish_gate  # noqa: PLC0415 – Quellen-SSOT, keine zweite Regel

    try:
        from selftest_clock import (MITTAG, MODUS_VERSCHOBEN, stempel,  # type: ignore
                                    tag_von, uhr)
    except Exception as exc:  # noqa: BLE001 – ohne Uhr-Werkzeug kein Beweis
        print(f"🛑 Wirkungsprobe: scripts/selftest_clock.py nicht nutzbar "
              f"({exc.__class__.__name__})", file=sys.stderr)
        return 2

    fehler: list[str] = []
    laufzeit = _pruefzeit(stichtag=tag)
    alter = tag - dt.timedelta(days=14)
    datum_alt = alter.isoformat()
    url = "https://www.destatis.de/wirkungsprobe/faktenfrische"
    dossier = {
        "treffer": [{"url": url, "titel": "Testquelle Destatis",
                     "datum": datum_alt, "belegfaehig": True}],
        "fehler": [], "begriffe": [], "kanaele": [], "erzeugt": laufzeit,
    }
    body = ("## Testabschnitt\n\nEine unveränderte, redaktionelle Aussage.\n"
            "\nDieser Artikeltext darf von der Faktenfrische nicht geändert werden.\n")
    frontmatter = (
        'title: "Zimmerpflanzen richtig pflegen"\n'
        'description: "Ein Fixture für den Offline-Wirkungsnachweis."\n'
        'draft: true\n'
        f'cadence_demoted: "{datum_alt}T00:00:00Z"\n'
        'cadence_grund: "faktenfrische: Quellenbasis fehlt"\n'
    )
    instant = dt.datetime.combine(tag, MITTAG, tzinfo=dt.timezone.utc)

    with _stichtag_setzen(tag), \
            uhr(instant, MODUS_VERSCHOBEN, module=_uhr_module()), \
            tempfile.TemporaryDirectory(prefix="faktenfrische-wirkung-") as tmp:
        pfad = Path(tmp) / "artikel" / "index.md"
        pfad.parent.mkdir(parents=True)
        pfad.write_text(pu.join_article(frontmatter, body), encoding="utf-8")
        # Absoluter Stempel: nie „JETZT minus 14 Tage“. Der separate
        # Beweis bleibt vom späteren Schreibvorgang unberührt.
        stempel(str(pfad), alter)
        stempel_pfad = Path(tmp) / "mtime-beweis.md"
        stempel_pfad.write_text("x", encoding="utf-8")
        stempel(str(stempel_pfad), alter)
        if tag_von(str(stempel_pfad)) != alter:
            fehler.append("absoluter mtime-Stempel liest sich nicht tagtreu zurück")

        art = lade_artikel(str(pfad))
        if not art:
            print("🛑 Wirkungsprobe: Fixture nicht lesbar", file=sys.stderr)
            return 2
        original_body = art["body"]
        art["_faellig"] = {"grund": "Wirkungsprobe", "faellig": True,
                          "prio": 0, "frist": None}
        art["_geo"] = {"prozent": 0, "offen": []}
        cfg = lade_config()

        with (
                unittest.mock.patch(__name__ + ".recherchiere",
                                    return_value=dossier),
                unittest.mock.patch(__name__ + ".claude_fachpruefung",
                                    return_value=([], [], "geprüft (wirkungsprobe)")),
                unittest.mock.patch(__name__ + ".dossier_schreiben",
                                    return_value=None),
        ):
            lauf, offen = verarbeite_seite(
                art, cfg, schreiben=True, stichtag=tag, pruefdatum=tag,
                erzeugt=laufzeit)

        neu = pfad.read_text(encoding="utf-8")
        _, fm_neu, body_neu = pu.split_article(neu)
        if offen:
            fehler.append("Belegte Fixture-Recherche blieb unvollständig")
        if body_neu != original_body:
            fehler.append("Artikel-Body ist nicht byte-identisch")
        if not publish_gate.quellenbasis_vorhanden(neu):
            fehler.append("Quellen-SSOT erkennt die nachgezogene YAML-Sequenz nicht")
        # KEIN hartes Jahr: das Testdatum ist die einzige Erwartung.
        if fm_wert(fm_neu, "faktencheck") != tag.isoformat():
            fehler.append("Faktencheck-Datum wurde nicht geschrieben")
        if not re.search(r"(?m)^faktencheck:\s*" + re.escape(tag.isoformat())
                         + r"\s*$", neu):
            fehler.append("Faktencheck-Datum steht nicht als ISO-Zeile im Frontmatter")
        zustand = park_state.read(neu, today=tag)
        if zustand["state"] != "queue" or not zustand["wait"]:
            fehler.append("erfolgreicher Fakten-Hold ging nicht nur in die Re-Queue")
        if not zustand["draft"]:
            fehler.append("Wirkungsprobe hat den Entwurf direkt veröffentlicht")
        if "redaktionelle_pruefung" in neu or "freigegeben" in neu:
            fehler.append("Wirkungsprobe hat redaktionelle Freigabe simuliert")
        if not any(a.startswith("faktencheck: ") for a in lauf["aenderungen"]):
            fehler.append("Laufbeleg nennt den Faktencheck-Stempel nicht")
        if not any(a.startswith("faktenfrische-Hold: Re-Queue aktiviert")
                   for a in lauf["aenderungen"]):
            fehler.append("Laufbeleg nennt das Hold-Rearm nicht")

        # Ohne belegfähigen Treffer darf weder Quellenbasis entstehen noch
        # der Hold verschwinden – dieselbe reale Schreib- und Re-Queue-Funktion.
        pfad.write_text(pu.join_article(frontmatter, body), encoding="utf-8")
        stempel(str(pfad), alter)
        art_ohne_beleg = lade_artikel(str(pfad))
        art_ohne_beleg["_faellig"] = art["_faellig"]
        art_ohne_beleg["_geo"] = art["_geo"]
        leeres_dossier = {**dossier, "treffer": []}
        with (
                unittest.mock.patch(__name__ + ".recherchiere",
                                    return_value=leeres_dossier),
                unittest.mock.patch(__name__ + ".claude_fachpruefung",
                                    return_value=([], [], "geprüft (wirkungsprobe)")),
                unittest.mock.patch(__name__ + ".dossier_schreiben",
                                    return_value=None),
        ):
            _, unvollstaendig = verarbeite_seite(
                art_ohne_beleg, cfg, schreiben=True, stichtag=tag,
                pruefdatum=tag, erzeugt=laufzeit)
        roh_ohne_beleg = pfad.read_text(encoding="utf-8")
        if not unvollstaendig or park_state.read(
                roh_ohne_beleg, today=tag)["state"] != "hold":
            fehler.append("Hold blieb ohne belegfähige Quelle nicht fail-closed stehen")
        if publish_gate.quellenbasis_vorhanden(roh_ohne_beleg):
            fehler.append("eine leere Dossier-Antwort wurde als Quellenbeleg gewertet")
        if pu.split_article(roh_ohne_beleg)[2] != original_body:
            fehler.append("Body driftete im Fail-closed-Fall")

    if fehler:
        print("🛑 Faktenfrische-Wirkungsprobe fehlgeschlagen:", file=sys.stderr)
        for text in fehler:
            print("   - " + text, file=sys.stderr)
        return 2
    print(f"✅ Faktenfrische-Wirkungsprobe {tag.isoformat()}: belegter "
          "Quellen-Hold → Draft-Re-Queue; ohne Beleg bleibt Hold; Body "
          "byte-identisch, kein Release.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
