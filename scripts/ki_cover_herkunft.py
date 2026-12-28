#!/usr/bin/env python3
"""Bildherkunft der Cover: belegen statt offen lassen (#1028, Frist 02.12.2026).

DIE FRAGE, DIE HIER BEANTWORTET WIRD
------------------------------------
Am 13.11.2026 stand in der Akte: „Bildherkunft je Datei: 0 Cover als KI
deklariert; aus dem Repo allein ist Vollständigkeit nicht belegbar." Das war
richtig – solange man Herkunft für eine Behauptung hält.

Für die Cover dieses Blogs ist sie keine Behauptung, sondern nachrechenbar:
`scripts/generate_covers.py` zeichnet jede Datei aus einem Verlauf, einem
Badge, dem Titeltext und einem Markenband. Kein Bildmodell, kein Training,
keine Zufallsquelle. Derselbe Input ergibt dieselbe Datei. Am 13.11.2026
nachgemessen: **132 von 132 Covern** sind pixelidentisch zu einem frischen
Render (`cover_render_check.py`, 0 Befunde), und ein Lauf ohne `--force`
rendert nichts.

WAS DAS RECHTLICH BEDEUTET – UND WAS NICHT
------------------------------------------
Ein so erzeugtes Bild ist `algorithmicMedia` im Sinne des IPTC-Vokabulars:
von einem Algorithmus erzeugt, aber **nicht** mit Trainingsdaten eines
generativen Modells. Art. 50 Abs. 2 KI-VO spricht von Inhalten, die ein
KI-System erzeugt hat; eine deterministische Zeichenroutine ist kein solches
System. Die Covers sind deshalb **nicht** kennzeichnungspflichtig – und
genau das ist der Punkt: Ohne Beleg wäre „nicht deklariert" von „nicht
geprüft" nicht zu unterscheiden. Mit Beleg ist es eine Aussage.

Ausdrücklich **nicht** behauptet wird:
  · dass die Covers keine Rechte Dritter berühren (Schrift, Farben, Marke),
  · dass ein Leser die Herkunft nachprüfen kann, ohne dieses Repo zu haben,
  · dass ein späterer Lauf mit einem Bildmodell dieselbe Aussage trägt –
    dagegen steht die Reproduktionswache (`--pruefen`).

DREI BELEGE, EIN WERKZEUG
-------------------------
1. `--attestieren` schreibt je Cover `cover.ki_pruefung` ins Frontmatter:
   `digital_source_type: algorithmicMedia`, `variante: renderer-v3`,
   `sha256` der Datei, `verfahren` (Generator + Version) und `geprueft_am`.
   Das ist derselbe Ort, an dem ein KI-Cover seine Erzeugungsart belegt –
   ein Wahrheitsort, zwei mögliche Werte.
2. `--markieren` schreibt `DigitalSourceType=algorithmicMedia` als
   IPTC-XMP **in die Bilddatei** (ohne Neukodierung, APP1-Segment vor den
   Bilddaten). Damit trägt die Datei ihre Herkunft selbst – dieselbe
   Anforderung, die für Ton am 13.11.2026 umgesetzt wurde.
3. `--pruefen` ist die Wache: Es rendert jedes Cover erneut (ohne
   Schreibzugriff) und verlangt Pixelgleichheit. Weicht eines ab, ist die
   Attestation falsch geworden – dann ist das ein Befund, kein Rauschen.
   Seit dem 22.11.2026 prüft sie zusätzlich die BYTES des Belegs: Nennt
   `cover.ki_pruefung.sha256` einen anderen Wert, als die Datei trägt, ist
   die Erklärung veraltet (Befundklasse „Beleg-Drift"). Anlass: 13 Cover auf
   `main`, deren Bild `check_covers.py --fix` nach einer Titeländerung neu
   gerendert hatte – Pixelmessung grün, sha256 aus der Vorfassung, gemessen
   von niemandem.
   Zusätzlich: Steht `trainedAlgorithmicMedia` im Frontmatter, gehört die
   Datei dem KI-Weg (`ki_bild_markierung.py`), nicht diesem.
4. `--heilen` zieht den Beleg (1) für genau die Cover nach, die die Messung
   (3) im selben Lauf BESTANDEN haben. Der Befund dahinter: Der Beleg war
   bis 17.11.2026 ein manueller Schritt – kein Workflow schrieb ihn. Sechs
   Reserve-Entwürfe mit pixelidentisch reproduzierbaren Covern hielten damit
   den Deploy an (#1236-Folge, Lauf 44123560026), obwohl an den Bildern
   nichts falsch war. Abweichende Cover heilt `--heilen` ausdrücklich NICHT:
   Eine Erklärung, die die eigene Messung widerlegt, wäre schlimmer als der
   Befund. `--pruefen` bleibt die harte Instanz.

Aufruf:
  python3 scripts/ki_cover_herkunft.py --attestieren [--trocken]
  python3 scripts/ki_cover_herkunft.py --markieren [--trocken] [--force]
  python3 scripts/ki_cover_herkunft.py --heilen [--trocken]  # Belege nachziehen
  python3 scripts/ki_cover_herkunft.py --pruefen        # Exit 0/1/2
  python3 scripts/ki_cover_herkunft.py --selftest

Exit-Codes: 0 sauber · 1 Inhaltsbefund · 2 Werkzeugfehler (C33/C38).
"""

from __future__ import annotations

# ImageMath-Härtung am 28.12.2026 zurückgebaut (#1749): Der Pin trägt den
# Upstream-Fix selbst – die Eichprobe läuft auf dem Zielrunner ohne Härtung
# sauber (data/pillow_schutz_vertrag.json → `haertung_aktiv: false`). Der
# Hinweis bleibt stehen, weil die Entscheidung an den Pin gebunden ist: Wer
# unter die Fix-Fassung zurückgeht, muss die Härtung wieder einschalten –
# `scripts/pillow_wache.py` (P2/P4) meldet es sonst als Befund.

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import sys

import yaml  # noqa: E402  (Ausnahmenliste unten)
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

# IPTC-Wert für „von einem Algorithmus erzeugt, ohne Trainingsdaten".
# Bewusst NICHT `trainedAlgorithmicMedia`: Das behauptete ein trainiertes
# Modell, das hier nicht im Spiel ist (siehe Modul-Dokumentation).
TYP = "algorithmicMedia"
VARIANTE = "renderer-v3"
VERFAHREN = "generate_covers.py (Pillow, deterministisch)"
FRONTMATTER_FELD = "ki_pruefung"

# Felder, die ein KI-Cover belegen. Steht eines davon im Frontmatter, ist die
# Datei Sache des KI-Wegs – dieses Werkzeug fasst sie nicht an.
KI_FELDER = ("trainedAlgorithmicMedia", "compositeWithTrainedAlgorithmicMedia")


class WerkzeugFehler(RuntimeError):
    """Messung nicht möglich – nie als Inhaltsbefund ausgeben."""


def _kern():
    try:
        import ki_cover_provenienz as kp
        import generate_covers as gc
    except ImportError as exc:  # pragma: no cover – Umgebung, nicht Inhalt
        raise WerkzeugFehler(f"Cover-Kern nicht ladbar: {exc}") from exc
    return kp, gc


def _ruhig_rendern(gc):
    """Varianten beim Test-Rendern abschalten.

    `make_cover` schreibt sonst responsive Ableitungen neben die Datei – im
    Selbsttest in ein temporäres Verzeichnis, das `image_optimizer` nicht
    kennt (`relative_to(BLOG_DIR)` wirft). Die Wache selbst rendert über
    `cover_render_check.render_to`, der genau das schon tut.
    """
    gc.save_modern_variants = lambda *a, **k: []
    return gc


def _sha256(pfad: Path) -> str:
    return hashlib.sha256(pfad.read_bytes()).hexdigest()


def _frontmatter_bereich(text: str) -> tuple[int, int]:
    """(Start, Ende) des YAML-Blocks zwischen den `---`-Zäunen."""
    if not text.startswith("---"):
        raise ValueError("kein YAML-Frontmatter")
    ende = text.find("\n---", 3)
    if ende < 0:
        raise ValueError("Frontmatter nicht abgeschlossen")
    return 3, ende


def _cover_block(text: str) -> tuple[int, int, int]:
    """(Start, Ende, Einrückung) des `cover:`-Blocks im Frontmatter.

    Ohne diesen Block kann kein Cover-Beleg eingetragen werden – und eine
    Attestation an der falschen Stelle wäre schlimmer als keine.
    """
    a, e = _frontmatter_bereich(text)
    fm = text[a:e]
    m = re.search(r"(?m)^cover:[ \t]*\r?\n", fm)
    if not m:
        raise ValueError("kein `cover:`-Block")
    start = a + m.end()
    rest = fm[m.end():]
    # Der Block endet an der ersten Zeile, die nicht eingerückt ist.
    versatz = 0
    for zeile in rest.splitlines(keepends=True):
        if zeile.strip() and not zeile.startswith((" ", "\t")):
            break
        versatz += len(zeile)
    return start, a + m.end() + versatz, len(re.match(r"[ \t]*", fm[m.end():]).group(0))


def beleg_vorhanden(cover: dict) -> bool:
    pruefung = cover.get(FRONTMATTER_FELD)
    return isinstance(pruefung, dict) and pruefung.get("digital_source_type") == TYP


def _beleg_zeilen(slug: str, sha: str, datum: str | None = None) -> list[str]:
    tag = datum or dt.date.today().isoformat()
    return [
        f"  {FRONTMATTER_FELD}:",
        f"    digital_source_type: {TYP}",
        f"    variante: {VARIANTE}",
        f'    verfahren: "{VERFAHREN}"',
        f"    sha256: {sha}",
        f"    geprueft_am: {tag}",
    ]


AUSNAHMEN = ROOT / "data" / "cover_render_ausnahmen.yaml"


def render_ausnahmen(root: Path = ROOT, heute: dt.date | None = None) -> dict[str, dict]:
    """Befristete Ausnahmen der Reproduktionsmessung (siehe Datenfile).

    Ein Eintrag zählt nur, wenn `grund` (≥ 20 Zeichen) und ein `pruefung`-Datum
    in der Zukunft stehen. Abgelaufene oder leere Einträge werden ignoriert –
    dann ist der Befund wieder hart. Fail-closed: Die Liste kann die
    Auslieferung nicht dauerhaft freikaufen, nur einen benannten Fall tragen.
    """
    pfad = root / "data" / "cover_render_ausnahmen.yaml"
    if not pfad.is_file():
        return {}
    try:
        daten = yaml.safe_load(pfad.read_text(encoding="utf-8")) or {}
    except yaml.YAMLError:
        return {}
    heute = heute or dt.date.today()
    aktiv = {}
    for eintrag in daten.get("ausnahmen") or []:
        slug = (eintrag.get("slug") or "").strip()
        grund = (eintrag.get("grund") or "").strip()
        pruefung = str(eintrag.get("pruefung") or "")
        try:
            faellig = dt.date.fromisoformat(pruefung)
        except ValueError:
            continue
        if slug and len(grund) >= 20 and faellig >= heute:
            aktiv[slug] = eintrag
    return aktiv


def im_renderbereich(pfad: Path) -> bool:
    """Gehört diese Seite zum Prüfbereich des Cover-Renderers?

    WARUM DIE FRAGE NÖTIG IST (Befund 13.11.2026)
    `cover_render_check.py` prüft Artikel (`content/posts`) und
    Ratgeber-Säulen (`content/pillar`) – das sind 132 der 134 Cover-
    Referenzen. Die übrigen zeigen das Markenbild
    (`brand-franksfinanzcheck.jpg`) auf statischen Seiten wie /newsletter/.
    Für die wäre „nicht reproduzierbar" kein Befund, sondern eine falsche
    Erwartung: Sie haben keinen eigenen Renderer-Lauf.

    Ein Beleg, der auch falsche Fälle prüft, ist kein Beleg. Deshalb wird
    der Bereich benannt und die Zahl der ausgeschlossenen Referenzen
    berichtet – nicht verschwiegen.
    """
    teile = pfad.resolve().parts
    return "posts" in teile or "pillar" in teile


def _ohne_beleg(block: str, einzug: int) -> str:
    """Entfernt einen bereits vorhandenen `ki_pruefung:`-Block aus `cover:`.

    Der Block gehört zu `cover:` und steht auf dessen Einrückungsebene
    (zwei Leerzeichen im Regelfall). Alles, was tiefer eingerückt ist,
    gehört zum Beleg und fällt mit weg.
    """
    zeilen = block.splitlines(keepends=True)
    behalten, ueberspringen = [], False
    for zeile in zeilen:
        if re.match(r"^" + re.escape(" " * einzug) + FRONTMATTER_FELD + r":", zeile):
            ueberspringen = True
            continue
        if ueberspringen:
            if zeile.strip() and not zeile.startswith(" " * (einzug + 1)):
                ueberspringen = False
            else:
                continue
        behalten.append(zeile)
    return "".join(behalten)


def attestieren(root: Path = ROOT, trocken: bool = False, nur: str | None = None):
    """Beleg je Cover ins Frontmatter. Rückgabe: (geschrieben, übersprungen, Fehler)."""
    kp, _ = _kern()
    geschrieben, uebersprungen, fehler = 0, 0, []
    for pfad, _fm, cover in kp.collect(root):
        slug = pfad.parent.name
        if nur and slug != nur:
            continue
        if not im_renderbereich(pfad):
            uebersprungen += 1
            continue
        datei = cover.get("image")
        if not datei:
            continue
        try:
            ziel = kp.local_cover(root, datei)
        except ValueError as exc:
            fehler.append(f"{slug}: {exc}")
            continue
        if not ziel.is_file():
            fehler.append(f"{slug}: Bilddatei fehlt ({datei})")
            continue
        # Fremde Belege nicht überschreiben: Ein KI-Cover gehört dem
        # KI-Weg, ein bereits attestiertes bleibt, wie es ist.
        vorhanden = cover.get(FRONTMATTER_FELD)
        if isinstance(vorhanden, dict) and vorhanden.get("digital_source_type") in KI_FELDER:
            uebersprungen += 1
            continue
        if beleg_vorhanden(cover):
            # Attestation vorhanden: nur die sha256 nachziehen, wenn die
            # Datei sich legitim geändert hat (sonst wäre der Beleg falsch).
            if vorhanden.get("sha256") == _sha256(ziel):
                uebersprungen += 1
                continue
        text = pfad.read_text(encoding="utf-8")
        try:
            start, ende, einzug = _cover_block(text)
        except ValueError as exc:
            fehler.append(f"{slug}: {exc}")
            continue
        block = text[start:ende]
        # Bestehenden Beleg-Block entfernen (idempotent neu setzen).
        # Vorhandenen Beleg entfernen – ohne Regex mit Rückverweisen
        # (der erste Entwurf hatte eine Gruppe, die es nicht gab, und warf
        # `invalid group reference`). Zeilenweise ist es außerdem lesbarer.
        block = _ohne_beleg(block, einzug)
        if not block.endswith("\n"):
            block += "\n"
        # Einrückung: `_beleg_zeilen` liefert bereits den Block-Einzug (zwei
        # Leerzeichen) und die Unterebene (vier). Vorher wurde der Einzug des
        # `cover:`-Blocks zusätzlich davorgesetzt – der Beleg rutschte damit
        # unter `alt:` statt unter `cover:` und das YAML war kaputt.
        neue_zeilen = "\n".join(_beleg_zeilen(slug, _sha256(ziel)))
        # Zwischen Block und Beleg darf keine Leerzeile entstehen: YAML liest
        # eine Leerzeile innerhalb eines Mappings als Trenner.
        neu_text = text[:start] + block.rstrip("\n") + "\n" + neue_zeilen + "\n" + text[ende:]
        if not trocken:
            pfad.write_text(neu_text, encoding="utf-8")
        geschrieben += 1
    return geschrieben, uebersprungen, fehler


def markieren(root: Path = ROOT, trocken: bool = False, force: bool = False):
    """IPTC `algorithmicMedia` in die Bilddatei schreiben (ohne Neukodierung)."""
    kp, _ = _kern()
    import ki_bild_markierung as km
    geschrieben, uebersprungen, fehler = 0, 0, []
    for pfad, _fm, cover in kp.collect(root):
        slug = pfad.parent.name
        if not im_renderbereich(pfad):
            uebersprungen += 1
            continue
        datei = cover.get("image")
        if not datei:
            continue
        try:
            ziel = kp.local_cover(root, datei)
        except ValueError as exc:
            fehler.append(f"{slug}: {exc}")
            continue
        if not ziel.is_file():
            fehler.append(f"{slug}: Bilddatei fehlt")
            continue
        if ziel.suffix.lower() != ".jpg":
            uebersprungen += 1  # PNG/WebP: eigener Container-Schreiber nötig
            continue
        stand = km.lesen(ziel)
        ist = stand.get("digital_source_type")
        if ist in KI_FELDER:
            uebersprungen += 1  # KI-Beleg — nicht überschreiben
            continue
        if ist == TYP:
            uebersprungen += 1
            continue
        if ist and not force:
            fehler.append(f"{slug}: fremde Erzeugungsart `{ist}` in der Datei "
                          "– nicht überschrieben (--force entscheidet)")
            continue
        paket = km.paket_bauen(TYP, werkzeug=VERFAHREN,
                               hinweis="Cover von FranksFinanzcheck – "
                                       "deterministisch gezeichnet, kein KI-Bildmodell")
        if trocken:
            geschrieben += 1
            continue
        km.schreiben(ziel, paket, force=True)
        geschrieben += 1
    return geschrieben, uebersprungen, fehler


def messung(root: Path = ROOT) -> dict:
    """Ein Render-Durchlauf, strukturiert: Sätze UND ihre Klassen.

    `pruefen()` braucht die Sätze für das Protokoll, `heilen()` braucht die
    Klassen: Nachgezogen werden darf ein Beleg NUR für ein Cover, das die
    Pixelmessung gerade bestanden hat. Ein Cover, das vom Renderer abweicht,
    ist eine Entscheidung (neu rendern oder Beleg zurückziehen) und bleibt
    ein harter Befund – sonst schriebe die Heilung eine Herkunftserklärung,
    die die eigene Messung widerlegt.
    """
    ergebnis = {"befunde": [], "geprueft": 0, "ausserhalb": 0,
                "ohne_beleg": [], "abweichung": [], "beleg_veraltet": [],
                "ausnahmen": []}
    kp, gc = _kern()
    try:
        import cover_render_check as crc
    except ImportError as exc:
        raise WerkzeugFehler(f"Render-Wache nicht ladbar: {exc}") from exc
    befunde = ergebnis["befunde"]
    with tempfile.TemporaryDirectory(prefix="cover-herkunft-") as tmp:
        for pfad, _fm, cover in kp.collect(root):
            slug = pfad.parent.name
            if not cover.get("image"):
                continue
            if not im_renderbereich(pfad):
                # Kein Renderer-Lauf für diese Seite (Markenbild auf einer
                # statischen Seite). Gezählt, nicht bewertet.
                ergebnis["ausserhalb"] += 1
                continue
            try:
                ziel = kp.local_cover(root, cover.get("image"))
            except ValueError:
                continue
            if not ziel.is_file():
                befunde.append(f"{slug}: Bilddatei fehlt")
                continue
            try:
                inhalt = pfad.read_text(encoding="utf-8")
                _slug, titel, badge, savings = crc.expected_inputs(gc, str(pfad), inhalt)
            except Exception as exc:  # pragma: no cover
                befunde.append(f"{slug}: Erwartung nicht ableitbar ({exc})")
                continue
            neu = os.path.join(tmp, f"{slug}.jpg")
            try:
                crc.render_to(gc, titel, badge, savings, neu)
            except Exception as exc:
                raise WerkzeugFehler(f"{slug}: Render nicht möglich ({exc})") from exc
            ergebnis["geprueft"] += 1
            if not crc.same_pixels(str(ziel), neu):
                if slug in render_ausnahmen(root) and beleg_vorhanden(cover):
                    # Die Ausnahme deckt NUR die Reproduktionsmessung. Ein
                    # Cover ohne Herkunftserklärung bleibt auch hier hart –
                    # sonst wäre die Liste eine Hintertür für „kein Beleg".
                    ergebnis["ausnahmen"].append(slug)
                    print(f"::warning title=Cover-Herkunft (Ausnahme)::{slug}: "
                          "Bild weicht im CI-Renderer ab – befristete Ausnahme mit "
                          "Grund und Prüfdatum in data/cover_render_ausnahmen.yaml")
                    continue
                befunde.append(f"{slug}: Bild weicht vom Renderer ab – die "
                               "Herkunftsangabe ist damit nicht mehr belegt "
                               "(Cover neu rendern, dann Beleg nachziehen)")
                ergebnis["abweichung"].append(slug)
                continue
            if not beleg_vorhanden(cover):
                befunde.append(f"{slug}: reproduzierbar, aber ohne Beleg im "
                               "Frontmatter (--attestieren schreibt ihn)")
                ergebnis["ohne_beleg"].append(slug)
                continue
            # ------------------------------------------------------------
            #  BELEG-DRIFT (22.11.2026) – die Erklärung nennt die falschen Bytes
            #  ----------------------------------------------------------
            #  BEFUND: `generate_covers.py` rendert ein Cover neu, sobald der
            #  Titel driftet (`check_covers.py --fix` im Deploy ruft genau das).
            #  Die Bilddatei ändert damit ihre Bytes – der Beleg im Frontmatter
            #  (`cover.ki_pruefung.sha256`) bleibt auf dem alten Stand stehen,
            #  weil `--heilen` bis hierher ausschließlich die Klasse „noch gar
            #  kein Beleg" nachzog. Am 22.11.2026 lagen 13 solcher Belege auf
            #  `main`: Pixelmessung grün (das Bild IST das Renderer-Ergebnis),
            #  sha256 falsch (sie beschreibt die Vorfassung). Gemessen hat das
            #  niemand – `--pruefen` verglich nur Pixel.
            #
            #  Die Pixelgleichheit ist hier die Legitimation: Sie belegt, dass
            #  die Datei das ist, was der Renderer für diesen Artikel zeichnet.
            #  Ein Beleg, der dieselbe Datei mit einer anderen sha256 beschreibt,
            #  ist damit nachweislich veraltet – und `--heilen` darf ihn
            #  nachziehen. Weicht das Bild dagegen ab, bleibt alles hart: Dann
            #  wäre ein nachgezogener Beleg eine Erklärung, die die eigene
            #  Messung widerlegt (dieselbe Grenze wie oben).
            # ------------------------------------------------------------
            belegt = str((cover.get(FRONTMATTER_FELD) or {}).get("sha256") or "")
            tatsaechlich = _sha256(ziel)
            if belegt.strip().lower() != tatsaechlich:
                befunde.append(f"{slug}: Beleg nennt sha256 {belegt.strip()[:12]}…, "
                               f"die Datei trägt {tatsaechlich[:12]}… – die "
                               "Herkunftserklärung beschreibt nicht diese Bytes "
                               "(Pixelmessung grün: --heilen zieht den Beleg nach)")
                ergebnis["beleg_veraltet"].append(slug)
    return ergebnis


def pruefen(root: Path = ROOT):
    """Reproduktionswache: Rendert jedes Cover neu und verlangt Pixelgleichheit.

    Das ist der eigentliche Beweis. Eine Attestation im Frontmatter ist eine
    Erklärung; die Pixelgleichheit ist eine Messung. Wer die Renderer-Version
    ändert, ohne neu zu rendern, bekommt hier einen Befund – nicht in einem
    halben Jahr bei einer Aufsicht.
    """
    m = messung(root)
    return m["befunde"], m["geprueft"], m["ausserhalb"]


def heilen(root: Path = ROOT, trocken: bool = False) -> dict:
    """Belege nachziehen, die die Messung bereits trägt – und sonst nichts.

    BEFUND, DER DIESEN EINGRIFF NÖTIG MACHT (17.11.2026, Folge von #1236):
    Nachdem die llms.txt-Drift geheilt war, stand derselbe Deploy-Lauf
    (44123560026) einen Schritt weiter erneut still – „Cover-Herkunft –
    Reproduktionswache (fail-closed)", Exit 1. Sechs Reserve-Entwürfe der
    Tage 16./17.11. hatten Cover, die der Renderer PIXELIDENTISCH
    nachzeichnete, aber keinen Beleg im Frontmatter. An den Bildern war
    nichts falsch; `generate_covers.py` schreibt die IPTC-Markierung in die
    Datei, den Frontmatter-Beleg aber schreibt nur `--attestieren` – und das
    lief in keinem Workflow mit. Ein neuer Entwurf fror damit die
    Auslieferung ein, bis ein Mensch den Beleg von Hand nachzog (zuletzt
    13.11.2026 für 132 Cover).

    Geheilt wird ausschließlich, was die Messung dieses Laufs trägt:
      · „reproduzierbar, aber ohne Beleg" → Beleg schreiben,
      · „reproduzierbar, aber Beleg nennt eine fremde sha256" → Beleg auf die
        Bytes dieser Datei nachziehen (22.11.2026: 13 Cover auf `main`, deren
        Erklärung die Vorfassung beschrieb, weil `check_covers.py --fix` das
        Bild nach einer Titeländerung neu gerendert hatte).
    Die Pixelmessung ist in beiden Fällen in diesem Lauf grün gelaufen, der
    Beleg erklärt also genau das, was gemessen wurde. Alles Übrige bleibt hart:
      · „Bild weicht vom Renderer ab" → Entscheidung (neu rendern oder Beleg
        zurückziehen), nie eine Heilung – auch dann nicht, wenn zusätzlich die
        sha256 veraltet ist.
      · fehlende Bilddatei, nicht ableitbare Erwartung → Befund.
      · Render nicht möglich → WerkzeugFehler (Exit 2), blinde Messung.
    Fremde Belege (KI-Cover, `trainedAlgorithmicMedia`) tastet `attestieren()`
    ohnehin nicht an; der Lauf ist idempotent.

    Rückgabe: {geschrieben, erneuert, fehler, hart, geprueft, ausserhalb, trocken}.
    """
    m = messung(root)
    geschrieben, erneuert, fehler = 0, 0, []
    for klasse, slug in ([("neu", s) for s in m["ohne_beleg"]]
                         + [("erneuert", s) for s in m["beleg_veraltet"]]):
        try:
            anz, _uebersprungen, slug_fehler = attestieren(root, trocken=trocken,
                                                           nur=slug)
        except WerkzeugFehler as exc:
            fehler.append(f"{slug}: {exc}")
            continue
        geschrieben += anz
        if klasse == "erneuert":
            erneuert += anz
        fehler.extend(slug_fehler)
    return {"geschrieben": geschrieben, "erneuert": erneuert, "fehler": fehler,
            "hart": list(m["abweichung"]), "geprueft": m["geprueft"],
            "ausserhalb": m["ausserhalb"], "trocken": trocken}


def selbsttest() -> int:
    """Sabotage-Proben an einer echten, aber künstlichen Cover-Lage."""
    import shutil
    fehler = []
    with tempfile.TemporaryDirectory(prefix="cover-herkunft-test-") as tmp:
        root = Path(tmp)
        for unter in ("content/posts", "static/images/covers", "scripts",
                      "layouts", "data"):
            (root / unter).mkdir(parents=True, exist_ok=True)
        # Ein Artikel mit echtem, vom Generator gezeichneten Cover.
        try:
            kp, gc = _kern()
        except WerkzeugFehler as exc:
            print(f"❌ Selbsttest nicht möglich: {exc}")
            return 2
        slug = "test-artikel"
        _ruhig_rendern(gc)
        cover = root / "static" / "images" / "covers" / f"{slug}.jpg"
        gc.make_cover("Strom sparen: Ratgeber", slug, str(cover), force=True,
                      badge="STROM & GAS SPAREN", savings=None)
        artikel = root / "content" / "posts" / slug / "index.md"
        artikel.parent.mkdir(parents=True, exist_ok=True)
        artikel.write_text(
            "---\ntitle: \"Strom sparen: Ratgeber\"\ndescription: Test\n"
            f"ai_generated: true\ncover:\n  image: \"images/covers/{slug}.jpg\"\n"
            "  alt: \"Test\"\n---\nText\n", encoding="utf-8")
        # 1) Ohne Beleg muss die Wache den fehlenden Beleg nennen.
        befunde, geprueft, ausserhalb = pruefen(root)
        if geprueft != 1:
            fehler.append(f"Wache prüfte {geprueft} statt 1 Cover")
        if not any("ohne Beleg" in b for b in befunde):
            fehler.append("Wache merkt einen fehlenden Beleg nicht")
        # 2) Heilung zieht den Beleg nach – und zwar NUR, weil die
        # Pixelmessung in Schritt 1 grün war (das Cover ist reproduzierbar).
        # Trockenlauf plant ohne zu schreiben, Echtlauf schreibt, der zweite
        # Lauf schweigt (Idempotenz).
        trocken = heilen(root, trocken=True)
        if trocken["geschrieben"] != 1:
            fehler.append(f"heilen(trocken=True) plante {trocken['geschrieben']} statt 1")
        if FRONTMATTER_FELD in artikel.read_text(encoding="utf-8"):
            fehler.append("heilen(trocken=True) hat trotz Trockenlauf geschrieben")
        lauf = heilen(root)
        if lauf["geschrieben"] != 1:
            fehler.append(f"heilen schrieb {lauf['geschrieben']} statt 1 Beleg")
        if lauf["hart"]:
            fehler.append(f"heilen meldet im sauberen Fall harte Befunde: {lauf['hart']}")
        befunde, _, _ = pruefen(root)
        if befunde:
            fehler.append(f"nach der Heilung noch Befunde: {befunde}")
        if heilen(root)["geschrieben"] != 0:
            fehler.append("heilen ist nicht idempotent")
        # 2b) BELEG-DRIFT (22.11.2026): Die Datei bleibt das Renderer-Ergebnis,
        # aber der Beleg nennt eine fremde sha256. Genau so lag es auf `main`:
        # `check_covers.py --fix` rendert ein Cover nach einer Titeländerung
        # neu, die Bytes ändern sich, der Beleg bleibt auf der Vorfassung
        # stehen – und `--heilen` zog bisher nur die Klasse „noch kein Beleg"
        # nach. Die Wache muss die Drift nennen, die Heilung muss den Beleg auf
        # die echten Bytes stellen und danach schweigen (Idempotenz).
        echt = _sha256(cover)
        text = artikel.read_text(encoding="utf-8")
        if f"sha256: {echt}" not in text:
            fehler.append("Probe 2b nicht vorbereitet: der Beleg nennt die Datei-sha nicht")
        else:
            artikel.write_text(text.replace(f"sha256: {echt}", "sha256: " + "0" * 64),
                               encoding="utf-8")
            befunde, _, _ = pruefen(root)
            if not any("beschreibt nicht diese Bytes" in b for b in befunde):
                fehler.append("Wache merkt einen Beleg mit veralteter sha256 nicht")
            geplant = heilen(root, trocken=True)
            if geplant["erneuert"] != 1:
                fehler.append(f"heilen(trocken=True) plante {geplant['erneuert']} "
                              "Erneuerung(en) statt 1")
            if "0" * 64 not in artikel.read_text(encoding="utf-8"):
                fehler.append("heilen(trocken=True) hat trotz Trockenlauf geschrieben")
            lauf = heilen(root)
            if lauf["erneuert"] != 1 or lauf["geschrieben"] != 1:
                fehler.append(f"heilen erneuerte {lauf['erneuert']} Beleg(e) statt 1")
            if echt not in artikel.read_text(encoding="utf-8"):
                fehler.append("der erneuerte Beleg nennt nicht die sha256 der Datei")
            befunde, _, _ = pruefen(root)
            if befunde:
                fehler.append(f"nach der Beleg-Erneuerung noch Befunde: {befunde}")
            if heilen(root)["geschrieben"] != 0:
                fehler.append("die Beleg-Erneuerung ist nicht idempotent")
        # 3) Bild manipulieren → die Attestation ist nicht mehr belegt.
        # Gemessen wird das an den PIXELN (die Wache vergleicht Bilder, nicht
        # Bytes). Ein angehängtes Nullbyte änderte kein Pixel – die Probe
        # wäre blind gewesen. Ein Pixel im Titelbereich zu schwärzen ist
        # genau die Manipulation, die auffallen muss.
        from PIL import Image
        bild = Image.open(cover).convert("RGB")
        bild.putpixel((500, 600), (0, 0, 0))
        bild.save(cover, "JPEG", quality=88)
        befunde, _, _ = pruefen(root)
        if not any("weicht vom Renderer ab" in b for b in befunde):
            fehler.append("Wache merkt ein manipuliertes Bild nicht")
        # 3b) Die Heilung darf ein abweichendes Cover NICHT attestieren: Der
        # Beleg wäre eine Herkunftserklärung, die die eigene Messung
        # widerlegt. Er muss als harter Befund stehen bleiben. Das gilt auch
        # dann, wenn derselbe Beleg zusätzlich eine veraltete sha256 nennt
        # (Klasse aus 2b) – beide Klassen zusammen dürfen keine Heilung
        # auslösen, sonst wäre die Pixelabweichung durch die Hintertür heilbar.
        artikel.write_text(
            artikel.read_text(encoding="utf-8").replace(f"sha256: {echt}",
                                                        "sha256: " + "0" * 64),
            encoding="utf-8")
        lauf = heilen(root)
        if lauf["geschrieben"] != 0 or lauf["erneuert"] != 0:
            fehler.append("heilen attestiert ein Cover, das vom Renderer abweicht")
        if slug not in lauf["hart"]:
            fehler.append("heilen nennt das abweichende Cover nicht als hart")
        # 4) Fremder KI-Beleg wird nicht überschrieben.
        # 4) Fremder KI-Beleg wird nicht überschrieben. Der Beleg steht nach
        # Schritt 2 bereits im Frontmatter – hier wird nur sein WERT auf den
        # KI-Wert umgestellt (eine Attestation, die den KI-Beleg ersetzt,
        # wäre ein Datenverlust).
        text = artikel.read_text(encoding="utf-8")
        text = text.replace("digital_source_type: algorithmicMedia",
                            "digital_source_type: trainedAlgorithmicMedia")
        artikel.write_text(text, encoding="utf-8")
        _, uebersprungen, _ = attestieren(root)
        if uebersprungen < 1:
            fehler.append("attestieren überschreibt einen KI-Beleg")
        # 5) Datei-Markierung: make_cover markiert beim Rendern, und
        #    markieren() schreibt nach, falls eine Datei unmarkiert ist.
        gc.make_cover("Strom sparen: Ratgeber", slug, str(cover), force=True,
                      badge="STROM & GAS SPAREN", savings=None)
        import ki_bild_markierung as km
        stand = km.lesen(cover)
        if stand.get("digital_source_type") != TYP:
            fehler.append(f"make_cover markiert nicht "
                          f"(gelesen {stand.get('digital_source_type')})")
        # Markierung entfernen (Neusave streift APP1/XMP), dann muss
        # markieren() sie wiederherstellen.
        from PIL import Image
        Image.open(cover).convert("RGB").save(cover, "JPEG", quality=88)
        markiert, _, _ = markieren(root, force=True)
        stand = km.lesen(cover)
        if markiert != 1 or stand.get("digital_source_type") != TYP:
            fehler.append(f"markieren schreibt nicht nach "
                          f"(geschrieben {markiert}, gelesen {stand.get('digital_source_type')})")
    if fehler:
        print("❌ Cover-Herkunft-Selbsttest FEHLGESCHLAGEN:")
        for f in fehler:
            print("   -", f)
        return 2
    print("✅ Cover-Herkunft: Beleg erkannt, Attestation wirksam, Manipulation "
          "erkannt, Beleg-Drift (veraltete sha256) erkannt und auf die Bytes der "
          "Datei erneuert – bei Pixelabweichung bewusst nicht –, KI-Beleg "
          "geschützt, IPTC in der Datei lesbar.")
    return 0


def _umgebung() -> str:
    """Eine Zeile Umgebung für den Fehlerfall – Fassung, Interpreter, Pfad.

    Liest Pillow direkt: Seit dem Rückbau der ImageMath-Härtung (28.12.2026,
    #1749) ist `pillow_haertung` kein Bestandteil des Bildpfads mehr, und ein
    Diagnosehelfer ist kein Ort, an dem eine zurückgebaute Abhängigkeit
    überlebt – P6 der Wache würde sie zu Recht als Rest melden.
    """
    try:
        import PIL  # noqa: PLC0415 – bewusst spät
        fassung = getattr(PIL, "__version__", "unbekannt")
    except Exception:  # pragma: no cover – Diagnose darf nie selbst scheitern
        fassung = "unbekannt"
    return (f"Pillow {fassung} · Python {sys.version.split()[0]} · {sys.executable}")


def _werkzeugabbruch(exc: BaseException, art: str = "Unerwarteter Ausfall") -> int:
    """Ein Ausfall des Werkzeugs ist Exit 2, nie Exit 1 (C33/C38).

    WARUM DAS HIER STEHT (27.12.2026, nach zwei Tagen falscher Fährte)
    ------------------------------------------------------------------
    Vom 26.12.2026 18:09 bis über den 27.12. hinaus stand der Deploy an
    dieser Wache. Ein **Traceback** endet aber mit Exit 1 – und 1 heißt in
    diesem Werkzeug „Inhaltsbefund". Auf dem Schirm stand damit „Cover-
    Herkunft – Selbsttest" wie ein inhaltlicher Befund, obwohl das Werkzeug
    gar nicht gelaufen war. Schlimmer: eine Ausnahme erzeugt keine
    `::error::`-Zeile, im Check-Run stand deshalb nur „Process completed
    with exit code 1" **ohne Text** – die Ursache war im Lauf nicht lesbar,
    und das Job-Log war der einzige Ort, an dem sie stand.

    Diese Funktion macht den Ausfall selbst benennbar: Klasse, Text, eine
    Zeile Umgebung (Pillow-Fassung, Python, Interpreter) und der Traceback
    – plus den Exit-Code 2, den der Modulkopf ohnehin zusagt.
    """
    import traceback  # noqa: PLC0415 – nur im Fehlerfall

    if isinstance(exc, SystemExit) and not exc.code:
        raise exc  # sauberer Ausstieg (Code 0/None) bleibt ein sauberer Ausstieg

    print(f"::error title=Cover-Herkunft (Werkzeug)::{art}: "
          f"{exc.__class__.__name__}: {exc}")
    print(f"FEHLER (Werkzeug, kein Inhaltsbefund): {art} – Cover-Herkunft ist "
          f"nicht messbar – {exc.__class__.__name__}: {exc}", file=sys.stderr)
    print(f"Umgebung: {_umgebung()}", file=sys.stderr)
    if isinstance(exc, BaseException) and not isinstance(exc, SystemExit):
        traceback.print_exception(type(exc), exc, exc.__traceback__)
    return 2


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--attestieren", action="store_true",
                        help="Beleg (variante + sha256) ins Cover-Frontmatter")
    parser.add_argument("--markieren", action="store_true",
                        help="IPTC algorithmicMedia in die Bilddatei schreiben")
    parser.add_argument("--pruefen", action="store_true",
                        help="Reproduktionswache: Cover nachrendern und vergleichen")
    parser.add_argument("--heilen", action="store_true",
                        help="Belege nachziehen für Cover, die die Pixelmessung "
                             "bestanden haben (abweichende bleiben hart)")
    parser.add_argument("--selftest", action="store_true", help="Sabotage-Proben")
    parser.add_argument("--trocken", action="store_true", help="nur zeigen, nichts schreiben")
    parser.add_argument("--force", action="store_true", help="fremde Angabe ersetzen")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    if args.selftest:
        try:
            return selbsttest()
        except (WerkzeugFehler, SystemExit) as exc:
            return _werkzeugabbruch(exc, "Selbsttest abgebrochen")
        except Exception as exc:  # noqa: BLE001 – Diagnose statt Traceback-Chaos
            return _werkzeugabbruch(exc)
    try:
        # WERKBANK-RIEGEL (#1794, 28.12.2026): Ein Beleg ist eine Aussage über
        # den BESTAND. Auf einer anderen Plattform oder Pillow-Fassung ist er
        # eine Aussage über den Rechner – und damit eine Falschaussage mit
        # gutem Gewissen (genau die Fehlspur aus §8/§11 der Lieferakte).
        # `--trocken` bleibt überall erlaubt: Es schreibt nichts.
        if not args.trocken and (args.heilen or args.attestieren or args.markieren):
            import pillow_werkbank as werkbank  # noqa: PLC0415 – Pfad steht oben
            riegel = werkbank.verlangen("Cover-Belege schreiben (heilen/markieren)")
            if riegel:
                return riegel
        if args.heilen:
            # Heilung VOR der Wache, nie statt ihr: `--pruefen` bleibt die
            # harte Instanz und meldet jedes Cover, das die Heilung bewusst
            # nicht angefasst hat (Abweichung, fehlende Datei).
            ergebnis = heilen(trocken=args.trocken)
            if args.json:
                print(json.dumps(ergebnis, ensure_ascii=False, indent=2))
            else:
                if ergebnis["geschrieben"]:
                    print(f"🔧 Cover-Herkunft: {ergebnis['geschrieben']} Beleg(e) "
                          f"{'geplant' if args.trocken else 'nachgezogen'} "
                          f"(davon {ergebnis['erneuert']} auf die Bytes der Datei "
                          "erneuert) – die Pixelmessung war für genau diese Cover "
                          "bereits grün.")
                for slug in ergebnis["hart"]:
                    print(f"::warning title=Cover-Herkunft::{slug}: Bild weicht vom "
                          "Renderer ab – keine Heilung (Entscheidung: neu rendern "
                          "oder Beleg zurückziehen). Die Wache bleibt hart.")
                for f in ergebnis["fehler"]:
                    print(f"::error title=Cover-Herkunft::{f}")
                print(f"Cover-Herkunft (Heilung): {ergebnis['geprueft']} Cover "
                      f"gemessen, {ergebnis['geschrieben']} Beleg(e) "
                      f"{'geplant' if args.trocken else 'nachgezogen'} "
                      f"({ergebnis['erneuert']} erneuert), "
                      f"{len(ergebnis['hart'])} harte(r) Befund(e) für die Wache, "
                      f"{len(ergebnis['fehler'])} Schreibfehler.")
            return 1 if ergebnis["fehler"] else 0
        if args.pruefen:
            befunde, geprueft, ausserhalb = pruefen()
            if args.json:
                print(json.dumps({"geprueft": geprueft, "ausserhalb": ausserhalb,
                                  "befunde": befunde}, ensure_ascii=False, indent=2))
            else:
                for b in befunde:
                    print(f"::error title=Cover-Herkunft::{b}")
                print(f"Cover-Herkunft: {geprueft} Cover reproduziert, "
                      f"{ausserhalb} außerhalb des Renderbereichs "
                      f"(Marken-/statische Seiten), {len(befunde)} Befund(e).")
            return 1 if befunde else 0
        if args.attestieren:
            geschrieben, uebersprungen, fehler = attestieren(trocken=args.trocken)
            print(f"Cover-Herkunft: {geschrieben} Beleg(e) "
                  f"{'geplant' if args.trocken else 'geschrieben'}, "
                  f"{uebersprungen} bereits belegt, {len(fehler)} Fehler.")
            for f in fehler:
                print(f"::error title=Cover-Herkunft::{f}")
            return 1 if fehler else 0
        if args.markieren:
            geschrieben, uebersprungen, fehler = markieren(
                trocken=args.trocken, force=args.force)
            print(f"Cover-Herkunft: {geschrieben} Bilddatei(en) "
                  f"{'geplant' if args.trocken else 'markiert'}, "
                  f"{uebersprungen} unverändert, {len(fehler)} Fehler.")
            for f in fehler:
                print(f"::error title=Cover-Herkunft::{f}")
            return 1 if fehler else 0
        parser.print_help()
        return 0
    except WerkzeugFehler as exc:
        # Messung ausgefallen ≠ Inhalt falsch (C33/C38).
        print(f"::error title=Cover-Herkunft (Werkzeug)::{exc}")
        return 2
    except SystemExit as exc:
        # `sys.exit("FEHLER: …")` aus einem importierten Modul (z. B.
        # `generate_covers.py` ohne Pillow): ein Abbruch vor der Messung.
        if not exc.code:
            raise
        return _werkzeugabbruch(exc, "Start abgebrochen")
    except Exception as exc:  # noqa: BLE001 – ein Werkzeugfehler ist Exit 2
        return _werkzeugabbruch(exc)


if __name__ == "__main__":
    raise SystemExit(main())
