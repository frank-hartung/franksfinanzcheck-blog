#!/usr/bin/env python3
"""F4-Entscheidungsvorlage (#1098) – das Dossier für die MENSCHLICHE Entscheidung.

F4 (`data/release_scorecard.yaml`: `entscheidung: human`) ist die einzige
Prüfung, die keine Maschine schließen darf. Damit der Herausgeber sie in einem
Durchgang schließen kann, braucht er je Befund:

  * den Wortlaut der Beanstandung und die Quelle,
  * die **frühere** Entscheidung (wer, wann, mit welcher Begründung),
  * die **heutige** Textlage: stehen die beanstandeten Werte noch im Artikel –
    und sind sie dort gekennzeichnet,
  * den fertigen Schließweg (`faktenfrische_befund_ledger.py --entscheiden`).

WARUM DIESES SKRIPT EXISTIERT
  In #1098 wurde genau dieses Dossier von Hand gebaut. Es war nach dem nächsten
  Automatik-Commit unvollständig (5 neue Befunde auf einem Artikel, den die
  Tageswache erst danach geprüft hatte) – ein Dossier, das der Wirklichkeit
  hinterherläuft, ist derselbe Fehler wie ein veraltetes Register. Deshalb ist
  die Vorlage jetzt eine Projektion mit `--check` und einem Test
  (`scripts/tests/test_1098_produktionswahrheit.py`), der beweist, dass jeder
  offene Live-Befund im Dokument steht.

DAS DOKUMENT ENTSCHEIDET NICHTS
  Es schreibt in keinen Ledger und schließt keinen Befund. Es macht nur
  sichtbar, was zu entscheiden ist.

WARUM HIER KEIN DATEI-HASH STEHT (22.11.2026)
  Bis heute trug jeder Artikelblock einen SHA-256 über die ROHE Datei. Damit
  war die Vorlage „veraltet", sobald irgendein fremder Lauf Bytes bewegte:
  ein `lastmod`, eine Provenienz-Zeile am Cover, eine aufgefrischte
  Quellenliste, eine Typografie-Heilung (`fix_spaces`/`fix_linebreaks`) –
  und vor allem jeder neue Commit auf `main`. Der CI prüft den MERGE-Stand
  (`refs/pull/N/merge`), also Branch plus aktuelles `main`; ein Bot-Commit
  genügte, um `test_dossier_ist_aktuell` in `Code-Regression` UND `Uhr-Probe`
  rot zu färben, ohne dass sich eine Aussage bewegt hatte.

  Zwischenschritt war der Aussage-Hash (`text_hash()`, Projektion
  `betrieb-v4`) – stabil gegen Typografie und Metadaten, aber weiterhin
  abhängig vom Merge-Stand: Sobald `main` eine Aussage ändert, die mit
  keinem offenen Befund zu tun hat, galt das Dossier als veraltet.

  Deshalb trägt das Dokument jetzt **gar keinen Hash** mehr. Es ist ein
  Arbeitsdokument für eine menschliche Entscheidung, kein Register:
  Die Fassungsbindung gehört zum Ledger (`geprueft_fassung` in
  `data/faktenfrische_entscheidungen.yaml`, geschrieben von
  `--entscheiden`). Was F4 aktuell halten MUSS, steht ohnehin im Text und
  wird aus dem heutigen Artikel erzeugt: welche Befunde offen sind und ob
  die beanstandeten Werte heute noch im Text stehen (Spalte „Betroffene
  Werte heute"). Ändert sich daran etwas, wird `--check` sofort rot.

  Grenze, bewusst: Eine reine Stiländerung an einem Artikel, die keinen
  beanstandeten Wert berührt, lässt `--check` grün. Das ist die Regel,
  nicht die Ausnahme – der Befund ist dann inhaltlich unverändert.

Nutzung:
  python3 scripts/f4_entscheidungsvorlage.py             # schreiben
  python3 scripts/f4_entscheidungsvorlage.py --check     # Exit 1 = veraltet
  python3 scripts/f4_entscheidungsvorlage.py --stdout    # nur ausgeben
  python3 scripts/f4_entscheidungsvorlage.py --stichtag 2026-11-10

Exit: 0 = geschrieben/aktuell · 1 = veraltet (--check) · 2 = Werkzeugfehler
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

ZIEL = ROOT / "F4-ENTSCHEIDUNGSVORLAGE.md"
POSTS = ROOT / "content" / "posts"
ENTSCHEIDUNGEN = ROOT / "data" / "faktenfrische_entscheidungen.yaml"
ZUSTAND = ROOT / "data" / "faktenfrische_befunde_state.json"

# Werte mit Einheit – bewusst MIT Einheit: „2026“ ist kein Betrag
# (Lehre aus der ersten Handfassung, in der die Zahl „2026“ als Wert galt).
ZAHL = re.compile(
    r"(?<![\w.,])(\d{1,3}(?:\.\d{3})*(?:,\d+)?|\d+(?:,\d+)?)"
    r"\s*(€|Euro|Prozent|%|Cent|ct|kWh|kW|Stunden|Stunde|Tage|Jahre|Monate|Grad)"
)
# Kennzeichnung als Rechnung (D15). Die erste Fassung kannte nur die Woerter,
# die das Generator-Werkzeug selbst schreibt („Modellwert“, „Beispielwert“).
# Die Redaktion schreibt aber deutsch: „angenommenen 18.000 kWh … rechnerisch
# 180 €“ ist eine gekennzeichnete Rechnung, und die Vorlage meldete sie als
# „ohne Kennzeichnung“. Das Ergebnis war eine Schleife, die niemand schliessen
# konnte: 15 der 31 R3-Befunde waren Falschpositive, weil das Messwerkzeug
# die Kennzeichnung nicht las.
#
# Bewusst NICHT dabei: „rund“, „ca.“, „etwa“, „typisch“, „häufig“,
# „durchschnittlich“. Das sind Abschwaichungen, keine Rechnungen – D15 nennt
# sie ausdruecklich als unzureichend.
KENNZEICHNUNG = ("modellwert", "modellrechnung", "beispielwert", "rechenannahme",
                 "als beispiel", "beispielrechnung", "schätzwert", "annahme",
                 "gekennzeichnet", "orientierungswert",
                 # Redaktionssprache, die in den Artikeln tatsaechlich steht:
                 "angenommen", "rechnerisch", "modellspanne", "faustregel",
                 "hochgerechnet", "überschlag", "ueberschlag", "kalkulation",
                 "schätzung", "schaetzung", "rechenbeispiel")


def prosa(text: str) -> str:
    """Artikelkörper ohne Frontmatter (für den Werteabgleich)."""
    teile = text.split("---", 2)
    return teile[2] if len(teile) >= 3 else text


def bezugsdatum() -> dt.date:
    """Das Datum, auf das sich die Vorlage bezieht – NICHT die Wanduhr.

    WARUM (10.11.2026, CI rot um 0:00 UTC): Die erste Fassung schrieb
    `date.today()` in die Überschrift. `--check` verglich damit einen Text,
    den die Uhr erzeugt – um Mitternacht war die Vorlage „veraltet“, obwohl
    sich keine Zeile Inhalt geändert hatte. Ein Selbsttest, der die Wanduhr
    liest, ist keine Prüfung, sondern eine Verabredung mit dem Kalender
    (dieselbe Lehre wie `selftest_runner` mit den Uhr-Proben).

    Bezug ist deshalb der Stand der Befundakte (`erzeugt` in
    `data/faktenfrische_befunde_state.json`) – eine Quelle, committet und
    damit reproduzierbar.
    """
    try:
        daten = json.loads(ZUSTAND.read_text(encoding="utf-8"))
        erzeugt = str(daten.get("erzeugt") or "")
        return dt.date.fromisoformat(erzeugt[:10])
    except (OSError, ValueError):
        return dt.date.today()


def entscheidungen(aliases: dict[str, str]) -> dict[tuple[str, str], list[dict]]:
    """Entscheidungen an die heutige Artikelidentität binden, nie schließen.

    Slugs ändern sich durch Datums-Lifts. Das Ledger löst sie über dieselbe
    Alias-Karte auf; die redaktionelle Vorlage darf frühere Entscheidungen
    deshalb nicht fälschlich als „neu“ ausgeben.
    """
    import yaml
    import faktenfrische_befund_ledger as ledger
    try:
        daten = yaml.safe_load(ENTSCHEIDUNGEN.read_text(encoding="utf-8")) or {}
    except Exception as exc:  # noqa: BLE001 – fail-closed: ohne Entscheidungen kein Dossier
        raise SystemExit(f"🛑 Entscheidungen nicht lesbar: {exc.__class__.__name__}: {exc}")
    liste = daten.get("entscheidungen") if isinstance(daten, dict) else None
    register: dict[tuple[str, str], list[dict]] = {}
    for eintrag in liste or []:
        if not isinstance(eintrag, dict):
            continue
        slug = ledger.canonical_slug(str(eintrag.get("slug") or ""), aliases)
        schluessel = (slug, str(eintrag.get("befund_id") or ""))
        register.setdefault(schluessel, []).append(eintrag)
    for treffer in register.values():
        treffer.sort(key=lambda e: str(e.get("entschieden_am") or ""))
    return register


def werte(beanstandung: str) -> list[tuple[str, str]]:
    """(Zahl, Einheit) aus der Beanstandung – in Textreihenfolge, ohne Dubletten."""
    gesehen, ergebnis = set(), []
    for treffer in ZAHL.finditer(beanstandung):
        paar = (treffer.group(1), treffer.group(2))
        if paar not in gesehen:
            gesehen.add(paar)
            ergebnis.append(paar)
    return ergebnis


def _zahl_muster(wert: str) -> re.Pattern:
    """1.100 € findet auch 1100 € – Trenner bleiben trennbar."""
    teile = [re.escape(t) for t in re.split(r"[.,]", wert) if t]
    return re.compile(r"[.,]?".join(teile))


def block_um(zeilen: list[str], nummer: int) -> list[str]:
    """Zeilen des Blocks (Absatz oder Tabelle), der Zeile `nummer` enthaelt.

    Ein Block ist ein zusammenhaengender Streckenabschnitt gleicher Art: eine
    Tabelle endet an der ersten Zeile ohne `|`, ein Absatz an der ersten
    leeren Zeile. So findet die Kennzeichnung ihren Platz auch dann, wenn sie
    nicht in derselben Zeile wie der Wert steht.
    """
    start = ende = nummer - 1
    ist_tabelle = zeilen[start].lstrip().startswith("|")
    while start > 0:
        vor = zeilen[start - 1].strip()
        if not vor or vor.startswith("|") != ist_tabelle:
            break
        start -= 1
    while ende + 1 < len(zeilen):
        nach = zeilen[ende + 1].strip()
        if not nach or nach.startswith("|") != ist_tabelle:
            break
        ende += 1
    return zeilen[start:ende + 1]


def lage(text: str, beanstandung: str) -> tuple[str, str]:
    """Heutige Textlage zu den beanstandeten Werten.

    Rückgabe: (Kurzfassung für die Tabelle, Langfassung für den Befund-Block).
    """
    werte_liste = werte(beanstandung)
    if not werte_liste:
        return ("kein Wert genannt (Aussage/Präzision)",
                "Kein Zahlenwert – die Beanstandung betrifft Aussage/Präzision.")
    # DAUERHEILUNG 27.12.2026: Das Protokoll im Frontmatter (`wert:`,
    # `rechenweg:`, `konsistenzpruefung:`) fuehrt dieselben Zahlen wie der
    # Artikel – es IST die dokumentierte Rechnung, die D15 verlangt. Suchte
    # dieser Abgleich in der ganzen Datei, traf er zuerst das Protokoll, fand
    # dort kein Kennzeichnungswort und meldete „ohne Kennzeichnung“. Die Folge:
    # 15 von 31 R3-Befunden waren Falschpositive an Artikeln, deren Zahl sauber
    # als Rechnung gekennzeichnet war – eine Schleife, die niemand schliessen
    # konnte, weil der Text gar nicht falsch war.
    #
    # Der Koerper geht vor. Das Protokoll bleibt nur als Fallback, damit ein
    # Wert, der ausschliesslich dort steht, nicht als „nicht mehr im Text“
    # verschwindet.
    koerper = prosa(text)
    quellen = [koerper, text] if koerper.strip() else [text]
    fehlend, gefunden = [], []
    for wert, einheit in werte_liste:
        muster = _zahl_muster(wert)
        zeilen, treffer = [], []
        for quelle in quellen:
            kandidat = quelle.splitlines()
            treffer = [i for i, zeile in enumerate(kandidat, 1)
                       if muster.search(zeile)]
            if treffer:
                zeilen = kandidat
                break
        if not treffer:
            fehlend.append(f"{wert} {einheit}")
            continue
        # Die Kennzeichnung steht selten in derselben Zeile wie der Wert: in
        # einer Tabelle traegt sie die Kopfzeile oder die Ueberschrift darüber,
        # in einem Absatz steht sie am Satzanfang. Ein Zeilenvergleich sah
        # deshalb „ohne Kennzeichnung“, wo ein Mensch „angenommenen … rechnerisch“
        # liest. Gemessen wird der Block – Absatz oder Tabelle –, nicht die Zeile.
        block = " ".join(block_um(zeilen, treffer[0])).lower()
        kennung = next((k for k in KENNZEICHNUNG if k in block), None)
        gefunden.append((f"{wert} {einheit}", treffer[0], kennung))
    kurz = []
    if fehlend:
        kurz.append("nicht mehr im Text: " + ", ".join(fehlend))
    for wert, nummer, kennung in gefunden:
        kurz.append(f"{wert} in Zeile {nummer} "
                    + ("gekennzeichnet" if kennung else "ohne Kennzeichnung"))
    lang = []
    if fehlend:
        lang.append("Im heutigen Text nicht mehr vorhanden: " + ", ".join(fehlend))
    for wert, nummer, kennung in gefunden:
        lang.append(f"Heute in Zeile {nummer}: {wert} – "
                    + (f"gekennzeichnet („{kennung}“)" if kennung else "**ohne** Kennzeichnung"))
    if not kurz:
        kurz.append("Werte im Text nicht gefunden")
    return (" · ".join(kurz), "\n".join(f"- {z}" for z in lang))


def baue(stichtag: dt.date) -> str:
    import faktenfrische_befund_akte as akte
    import faktenfrische_befund_ledger as ledger

    fassungen, aliases = ledger.bestand_identitaeten()
    befunde = ledger.befunde_mit_status(stichtag=stichtag, fassungen=fassungen,
                                        aliases=aliases)
    live = akte.live_seiten()
    entschieden = entscheidungen(aliases)

    offen = [b for b in befunde if b["slug"] in live]
    neu = [b for b in offen if (b["slug"], b["id"]) not in entschieden]
    alt = [b for b in offen if (b["slug"], b["id"]) in entschieden]
    seiten = sorted({b["slug"] for b in offen})

    z: list[str] = []
    z.append("# F4-Entscheidungsvorlage — offene Live-Befunde (Vorschlag)")
    z.append("")
    z.append("**Status: VORSCHLAG – nichts entschieden.** Die Artikel bleiben in der")
    z.append("Scorecard blockiert, bis der Herausgeber die heutigen Fassungen bestätigt.")
    z.append("Dieses Dokument schreibt nichts in den Ledger und erzeugt keine Entscheidung.")
    z.append("")
    z.append(f"**Bezugsstand: {stichtag.isoformat()}** – der Stand der Befundakte "
             "(`erzeugt` aus `data/faktenfrische_befunde_state.json`), nicht die "
             "Wanduhr. So ist die Vorlage reproduzierbar und `--check` uhrfest.")
    z.append("")
    z.append("**Keine Prüfsummen im Dokument.** Maßgeblich ist, welche Befunde "
             "offen sind und ob die beanstandeten Werte heute noch im Text stehen; "
             "die Fassungsbindung führt der Ledger (`geprueft_fassung`). So altert "
             "die Vorlage nicht an fremden Commits.")
    z.append("")
    z.append(f"**{len(offen)} offene Live-Befunde auf {len(seiten)} Artikeln.** Für "
             f"**{len(alt)}** gibt es frühere Entscheidungen zu diesem Befund;")
    z.append(f"die heutige Fassung ist erneut zu prüfen – ein Rückfall ist möglich. "
             f"**{len(neu)}** Befunde haben keine frühere aktive Entscheidung.")
    z.append("")
    z.append(f"Erzeugt von `scripts/f4_entscheidungsvorlage.py` aus "
             f"`data/faktenfrische_befunde_state.json`,")
    z.append("`data/faktenfrische_entscheidungen.yaml`, dem Scorecard-Siegel und den "
             "heutigen Artikeln.")
    z.append("Regel: F4 ist per SSOT **menschlich** – die Maschine schließt hier nichts.")
    z.append("")

    z.append("## Neu ohne frühere Entscheidung")
    z.append("")
    if neu:
        for b in sorted(neu, key=lambda x: (x["slug"], x["id"])):
            z.append(f"- `{b['id']}` · `{b['slug']}` · {b.get('text') or ''}")
    else:
        z.append("_Keine – jeder offene Live-Befund hat eine frühere Entscheidung._")
    z.append("")

    for slug in seiten:
        pfad = POSTS / slug / "index.md"
        eintraege = sorted([b for b in offen if b["slug"] == slug],
                           key=lambda b: b["id"])
        z.append(f"## `{slug}`")
        z.append("")
        body = prosa(pfad.read_text(encoding="utf-8")) if pfad.exists() else ""
        z.append(f"- Offene Live-Befunde: **{len(eintraege)}**")
        z.append("")
        z.append("| Befund | Typ | Frühere Entscheidung | Betroffene Werte heute | Befund |")
        z.append("|---|---|---|---|---|")
        for b in eintraege:
            frueher = entschieden.get((slug, b["id"]), [])
            if frueher:
                letzte = frueher[-1]
                kennung = (f"{letzte.get('entschieden_am') or '–'} · "
                           f"{len(frueher)}. Entscheidung")
            else:
                kennung = "**neu**"
            kurz, _ = lage(body, b.get("text") or "")
            text = str(b.get("text") or "").replace("|", "\\|")
            if len(text) > 120:
                text = text[:117].rstrip() + "…"
            z.append(f"| `{b['id']}` | {b.get('typ') or '–'} | {kennung} | {kurz} | {text} |")
        z.append("")

        for b in eintraege:
            frueher = entschieden.get((slug, b["id"]), [])
            z.append(f"### `{b['id']}`")
            z.append("")
            z.append(f"**Befund:** {b.get('text') or ''}")
            z.append("")
            if frueher:
                letzte = frueher[-1]
                z.append(f"**Frühere Entscheidung ({letzte.get('entschieden_am') or '–'}):** "
                         f"{letzte.get('entschieden_von') or '–'}")
                z.append("")
                begruendung = str(letzte.get("begruendung") or "").strip()
                if begruendung:
                    z.append("> " + begruendung.replace("\n", "\n> "))
                    z.append("")
            else:
                z.append("**Frühere Entscheidung:** keine – dieser Befund ist neu.")
                z.append("")
            _, lang = lage(body, b.get("text") or "")
            z.append(lang)
            z.append("")

    z.append("---")
    z.append("")
    z.append("## Schließweg (eine Zeile je Befund)")
    z.append("")
    z.append("```bash")
    for b in sorted(offen, key=lambda x: (x["slug"], x["id"])):
        z.append(f'python3 scripts/faktenfrische_befund_ledger.py --entscheiden {b["id"]} '
                 f'--von "<Name>" --begruendung "<was am heutigen Text geprüft wurde>"')
    z.append("python3 scripts/faktenfrische_befund_akte.py --schreiben")
    z.append("python3 scripts/release_scorecard.py --live --streng")
    z.append("```")
    z.append("")
    z.append("_Jede Entscheidung ist fassungsgebunden: Sie gilt für den heute geprüften")
    z.append("Text (Projektion `betrieb-v4`). Ändert sich ein Satz, öffnet der Befund")
    z.append("erneut – das ist gewollt. Abgeleitete Blöcke und Leerzeilen öffnen nichts._")
    z.append("")
    return "\n".join(z)


def collect() -> str:
    """Die EINE Wahrheit über die Vorlage – für `--check`, das Schreiben und
    `scripts/abgeleitete_register.py` (Selbsttest braucht `render`/`collect`).
    """
    return baue(bezugsdatum())


def render(text: str) -> str:
    return text


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="F4-Entscheidungsvorlage erzeugen")
    parser.add_argument("--check", action="store_true",
                        help="nur prüfen: Exit 1, wenn die Vorlage veraltet ist")
    parser.add_argument("--stdout", action="store_true", help="auf die Ausgabe schreiben")
    parser.add_argument("--stichtag", default=None,
                        help="JJJJ-MM-TT (Vorgabe: Stand der Befundakte, nicht die Uhr)")
    args = parser.parse_args(argv)

    try:
        stichtag = (dt.date.fromisoformat(args.stichtag) if args.stichtag
                    else bezugsdatum())
    except ValueError:
        print("🛑 --stichtag muss JJJJ-MM-TT sein", file=sys.stderr)
        return 2

    try:
        text = baue(stichtag)
    except SystemExit as exc:
        print(str(exc), file=sys.stderr)
        return 2

    if args.stdout:
        print(text, end="")
        return 0

    if args.check:
        try:
            alt = ZIEL.read_text(encoding="utf-8")
        except OSError:
            print(f"🛑 {ZIEL.name} fehlt – python3 scripts/f4_entscheidungsvorlage.py")
            return 1
        if alt != text:
            print(f"🛑 {ZIEL.name} ist veraltet – "
                  f"python3 scripts/f4_entscheidungsvorlage.py")
            return 1
        print(f"✅ {ZIEL.name} ist aktuell")
        return 0

    ZIEL.write_text(text, encoding="utf-8")
    print(f"✅ {ZIEL.name} geschrieben ({len(text.splitlines())} Zeilen)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
