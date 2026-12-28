#!/usr/bin/env python3
"""Cover neu rendern: die Entscheidung der Reproduktionswache ausführen.

WOZU (27.12.2026)
-----------------
Die Reproduktionswache (`ki_cover_herkunft.py --pruefen`) verlangt
Pixelgleichheit zwischen Bilddatei und Renderer. Ändert sich der Renderer,
ist das ein **echter Befund** – und die Wache sagt selbst, was zu tun ist:

    Bild weicht vom Renderer ab – die Herkunftsangabe ist damit nicht mehr
    belegt (Cover neu rendern, dann Beleg nachziehen)

Nur: **es gab kein Werkzeug, das diesen Satz ausführt.** Genau das ist die
Lücke, die eine Wache zur Dauermeldung macht (dieselbe Klasse wie #922:
ein Gate, das nur meldet, was niemand herstellen kann).

Warum der Renderer sich am 27.12.2026 bewegte: Das Patchwerk-Wheel 13.0.1
war auf einem Rechner mit eigener FreeType/RaQM gebaut worden. `BASIC`-Layout
ist im Renderer erzwungen (`generate_covers.py:198`), aber die Schrift-Rasterung
kommt aus der FreeType des Wheels. Zehn Cover (vier Artikel, sechs Ratgeber)
wichen darum ab – kein Fehler der Bilder, sondern ein Wechsel der Werkbank.

Was dieses Werkzeug tut:
1. Die Abweichungen **selbst ermitteln** (aus `ki_cover_herkunft.messung()`,
   nicht aus einer gepflegten Liste – Listen veralten, Messungen nicht).
2. Genau diese Cover neu rendern (`generate_covers.py --slug … --force`,
   Ratgeber über `--pillars`).
3. Belege nachziehen (`--attestieren --force`).
4. Die Wache erneut laufen lassen: erst wenn sie grün ist, gilt es.

Aufruf:
    python3 scripts/cover_neu_rendern.py --trocken
    python3 scripts/cover_neu_rendern.py --ja
    python3 scripts/cover_neu_rendern.py --ja --nur strom-sparen,versicherungen

WAS DER SCHUTZ BEDEUTET (Befund 28.12.2026)
-------------------------------------------
Der Schutz eines Covers lag bis hierher NUR in `generate_covers.py`
(`protected_paths()`). Dieses Werkzeug dagegen glaubte der Warteschlange:
Stand ein Slug in `data/cover_render_queue.json` oder in `--nur`, wurde er
gerendert – auch dann, wenn er als KI-Cover deklariert oder als befristete
Ausnahme in `data/cover_render_ausnahmen.yaml` benannt war. Genau das ist
passiert: die vier ausgenommenen Cover wurden von einem Lauf der
Warteschlange neu gerendert, weil die Ausnahme nur die **Wache** stilllegte,
nicht die **Schreibstelle**. Eine Ausnahme, die das Bild überschreibt, löscht
den Fall, statt ihn zu tragen.

Deshalb gilt hier: Der Schutz wird VOR dem Rendern geprüft und ist
fail-closed. Ein geschützter Slug wird nie geschrieben – er wird gemeldet und
aus der Warteschlange genommen. Wer ihn ausdrücklich mit `--nur` anfordert,
bekommt eine Ablehnung (Exit 2), keinen stillen Teilerfolg.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKRIPTE = ROOT / "scripts"

# Die sechs Ratgeber-Cover laufen über `--pillars`, nicht über `--slug`.
# Quelle ist der Renderer selbst – keine zweite Liste, die driften kann.
PILLAR_SLUGS = ("strom-sparen", "internet-dsl", "versicherungen",
                "mietwagen", "konto-karten", "frugalismus")

# Warteschlange über Läufe hinweg (27.12.2026): Ein Renderwechsel betrifft den
# GANZEN Bestand – 184 Cover. Mit dem unbeschleunigten Patchwerk-Wheel dauert
# das Stunden; ein einzelner Lauf läuft ins Zeitlimit und verliert alles
# Gerenderte (gemessen: Lauf 52173662910, über fünf Stunden im Schritt).
# Deshalb: je Lauf eine gebundene Portion, und die Liste der noch offenen
# Cover lebt in einer Datei im Repo – der nächste Lauf setzt fort, statt neu
# zu messen.
QUEUE_REL = "data/cover_render_queue.json"


def _geschuetzte_cover(root: Path = ROOT) -> dict[str, str]:
    """Slugs, deren Cover dieses Werkzeug nicht schreiben darf – Grund je Slug.

    ZWEI QUELLEN, EIN VERBOT (28.12.2026)
    · `ki_cover_provenienz.protected_paths()` – deklarierte KI-Cover
      (`cover.ai_generated` / `ai_disclosure.cover_ai`). `generate_covers`
      verweigert sie ohnehin; hier steht es, damit die Warteschlange sie
      nicht immer wieder anfordert.
    · `ki_cover_herkunft.render_ausnahmen()` – befristete Ausnahmen der
      Reproduktionsmessung. Eine Ausnahme sagt: „dieses Bild ist so gewollt,
      die Messung kann es nicht bestätigen". Wer es trotzdem rendert, löscht
      den Fall, statt ihn zu tragen.

    FAIL-CLOSED: Lässt sich eine der beiden Quellen nicht lesen, wird gar
    nicht gerendert. Wer den Schutz nicht kennt, schreibt nicht.
    """
    sys.path.insert(0, str(SKRIPTE))
    gruende: dict[str, str] = {}
    try:
        import ki_cover_provenienz as kp  # noqa: PLC0415 – Pfadaufbau davor
        for pfad in kp.protected_paths(root):
            gruende.setdefault(
                Path(pfad).stem,
                "deklariertes KI-Cover (cover.ai_generated / ai_disclosure.cover_ai)")
    except Exception as exc:  # noqa: BLE001 – Werkzeugdefekt, kein Inhalt
        raise RuntimeError(
            f"Schutzliste nicht lesbar ({exc.__class__.__name__}: {exc})") from exc
    try:
        import ki_cover_herkunft as kh  # noqa: PLC0415
        for slug, eintrag in kh.render_ausnahmen(root).items():
            grund = " ".join(str(eintrag.get("grund") or "").split())
            gruende.setdefault(
                slug,
                f"befristete Ausnahme bis {eintrag.get('pruefung')}: {grund}")
    except Exception as exc:  # noqa: BLE001
        raise RuntimeError(
            f"Ausnahmeliste nicht lesbar ({exc.__class__.__name__}: {exc})") from exc
    return gruende


def ohne_geschuetzte(slugs: list[str], schutz: dict[str, str]) -> tuple[list[str], list[str]]:
    """Slugs in (rendern, nicht rendern) teilen – eine Stelle, keine Streuung."""
    erlaubt = [s for s in slugs if s not in schutz]
    gesperrt = [s for s in slugs if s in schutz]
    return erlaubt, gesperrt


def queue_lesen() -> list[str] | None:
    """Offene Cover aus der Warteschlange – `None` heißt: noch nie gemessen."""
    pfad = ROOT / QUEUE_REL
    if not pfad.exists():
        return None
    try:
        daten = json.loads(pfad.read_text(encoding="utf-8"))
    except (ValueError, OSError):
        return None
    offen = daten.get("offen")
    return [str(s) for s in offen] if isinstance(offen, list) else None


def queue_schreiben(offen: list[str], erledigt: list[str]) -> None:
    """Den Fortschritt festhalten – klein, lesbar, ohne Zeitstempel-Rauschen."""
    pfad = ROOT / QUEUE_REL
    pfad.parent.mkdir(parents=True, exist_ok=True)
    daten = {
        "hinweis": ("Cover, deren Bild der gepinnte Renderer nicht mehr "
                    "reproduziert. Wird von scripts/cover_neu_rendern.py "
                    "gepflegt – nicht von Hand bearbeiten."),
        "offen": list(offen),
        "erledigt": list(erledigt),
    }
    pfad.write_text(json.dumps(daten, indent=2, ensure_ascii=False) + "\n",
                    encoding="utf-8")


def _python() -> str:
    return sys.executable


def _lauf(args: list[str], titel: str) -> int:
    """Ein Schritt mit klarer Ankündigung und unverändertem Exit-Code."""
    print(f"→ {titel}: {' '.join(args)}", flush=True)
    return subprocess.call([_python(), *args], cwd=str(ROOT))


def abweichungen(nur: list[str] | None = None) -> tuple[list[str], list[str], int]:
    """Cover ermitteln, deren Bild der Renderer nicht mehr reproduziert.

    Rückgabe: (Artikel-Slugs, Ratgeber-Slugs, Zahl der Messfehler-Objekte).
    """
    # SCHNELLPFAD (27.12.2026, gemessen): `messung()` rendert JEDES Cover des
    # Bestands neu, um Abweichungen zu finden – auf dem unbeschleunigten
    # Patchwerk-Wheel sind das zweistellige Minuten, und der erste Lauf stand
    # damit 74 Minuten in einem Schritt (Lauf 52151063591). Wer die Liste
    # bereits kennt (`--nur`, z. B. aus der Annotation der Wache), braucht
    # diese Messung nicht: Er rendert genau das Genannte, und die Wache am
    # Ende beweist trotzdem alles – sie ist der Schiedsrichter, nicht die Suche.
    if nur:
        roh = [s.strip() for s in nur if s and s.strip()]
        posts = [s for s in roh if s not in PILLAR_SLUGS]
        pillars = [s for s in roh if s in PILLAR_SLUGS]
        return posts, pillars, len(roh)

    sys.path.insert(0, str(SKRIPTE))
    import ki_cover_herkunft as kh  # noqa: PLC0415 – Pfadaufbau muss davor stehen

    messung = kh.messung(ROOT)
    roh = list(dict.fromkeys(messung.get("abweichung") or []))
    if nur:
        erlaubt = {s.strip() for s in nur if s.strip()}
        roh = [s for s in roh if s in erlaubt]
    posts = [s for s in roh if s not in PILLAR_SLUGS]
    pillars = [s for s in roh if s in PILLAR_SLUGS]
    return posts, pillars, len(messung.get("befunde") or [])


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--trocken", action="store_true",
                        help="nur zeigen, was gerendert würde")
    parser.add_argument("--ja", action="store_true",
                        help="ohne Rückfrage rendern (CI-Betrieb)")
    parser.add_argument("--nur", default="",
                        help="Komma-Liste: nur diese Slugs (Notbremse)")
    parser.add_argument("--max", type=int, default=0,
                        help="höchstens so viele Cover je Lauf (0 = alle)")
    parser.add_argument("--ohne-pruefung", action="store_true",
                        help="nicht den ganzen Bestand nachmessen (Portionen)")
    args = parser.parse_args(argv)

    nur = [s for s in (args.nur or "").split(",") if s.strip()]

    # SCHUTZ VOR WARTESCHLANGE (28.12.2026): Ein Slug in `--nur` oder in der
    # Warteschlange ist ein Wunsch, keine Erlaubnis. Geschützte Cover werden
    # nie geschrieben – sonst löscht ein Renderlauf genau den Fall, den die
    # Ausnahme tragen sollte (die Wache war danach grün, der Beleg auch; nur
    # das Bild war weg).
    try:
        schutz = _geschuetzte_cover()
    except Exception as exc:  # noqa: BLE001 – Werkzeugdefekt, kein Inhalt
        print(f"::error title=Cover-Neu-Rendern::Schutz nicht prüfbar: {exc}",
              file=sys.stderr)
        return 2
    _erlaubt, gesperrt_explizit = ohne_geschuetzte(nur, schutz)
    if gesperrt_explizit:
        for slug in gesperrt_explizit:
            print(f"::error title=Cover-Neu-Rendern::'{slug}' ist geschützt – "
                  f"{schutz[slug]}", file=sys.stderr)
        print("Abgelehnt: Ein ausdrücklich angefordertes Cover ist geschützt. "
              "Es wird nichts gerendert; ein geschütztes Bild zu überschreiben "
              "wäre ein Belegbruch, kein Fortschritt.", file=sys.stderr)
        return 2

    # Warteschlange hat Vorrang vor einer neuen Messung: Sie ist das
    # Gedächtnis eines Laufs, der ins Zeitlimit lief.
    offen_queue = None if nur else queue_lesen()
    if offen_queue is not None:
        print(f"Warteschlange: {len(offen_queue)} Cover offen "
              f"({QUEUE_REL}) – es wird nicht neu gemessen.")
        nur = offen_queue

    try:
        posts, pillars, alle_befunde = abweichungen(nur or None)
    except Exception as exc:  # noqa: BLE001 – Werkzeugdefekt, kein Inhalt
        print(f"::error title=Cover-Neu-Rendern::Messung nicht möglich: "
              f"{exc.__class__.__name__}: {exc}", file=sys.stderr)
        return 2

    # Warteschlange und Messung können Geschütztes nennen (die Messung nennt
    # es nur noch, wenn der Beleg fehlt). Gesperrt bleibt gesperrt.
    posts, gesperrt_posts = ohne_geschuetzte(posts, schutz)
    pillars, gesperrt_pillars = ohne_geschuetzte(pillars, schutz)
    gesperrt = gesperrt_posts + gesperrt_pillars
    for slug in gesperrt:
        print(f"::warning title=Cover-Neu-Rendern (geschützt)::{slug} wird nicht "
              f"gerendert – {schutz[slug]}")
    if gesperrt and offen_queue is not None:
        # Aus der Warteschlange nehmen: Ein Lauf, der sie stehen lässt,
        # fordert sie beim nächsten Mal wieder an.
        rest = [s for s in offen_queue if s not in schutz]
        queue_schreiben(offen=rest, erledigt=[])
        print(f"Warteschlange bereinigt: {len(gesperrt)} geschützte Cover "
              f"entfernt, {len(rest)} bleiben offen.")

    if not posts and not pillars:
        print("✅ Cover-Neu-Rendern: keine Abweichung – nichts zu tun."
              + (f" ({len(gesperrt)} geschützte Cover übersprungen.)"
                 if gesperrt else ""))
        return 0

    print(f"Befund: {alle_befunde} Befund(e), davon {len(posts) + len(pillars)} "
          f"Cover nicht reproduzierbar")
    if posts:
        print(f"  Artikel  ({len(posts)}): {', '.join(posts)}")
    if pillars:
        print(f"  Ratgeber ({len(pillars)}): {', '.join(pillars)}")

    if args.trocken:
        print("Trockenlauf – es wurde nichts geschrieben.")
        return 0

    if not args.ja:
        print("Ohne --ja wird nicht geschrieben (Rendern ändert Bilddateien).")
        return 0

    # WERKBANK-RIEGEL (#1794, 28.12.2026): Dieses Werkzeug schreibt
    # Bestands-Bytes und zieht Belege nach. Auf einer anderen Werkbank wären
    # die neuen Cover korrekt gerendert und trotzdem falsch – sie zeigten die
    # FreeType/den Encoder des Rechners, nicht den der Referenz.
    import pillow_werkbank as werkbank  # noqa: PLC0415 – Pfad steht oben
    riegel = werkbank.verlangen("Cover neu rendern")
    if riegel:
        return riegel

    # Portion begrenzen (--max): lieber mehrere Läufe als ein Abbruch.
    erledigt: list[str] = []
    alle_offen = list(posts) + list(pillars)   # Stand VOR der Portionierung
    if args.max and len(alle_offen) > args.max:
        # Ratgeber zählen als Block (--pillars ist alles-oder-nichts).
        rest = args.max
        if pillars:
            rest = max(0, rest - len(pillars))
        posts = posts[:rest]
        # BEFUND (28.12.2026, Lauf 52200210597): Vorher wurde der Rest aus der
        # Warteschlange berechnet – beim ersten Lauf ist sie leer, und der
        # Rest ging verloren. Der nächste Lauf hätte wieder den ganzen Bestand
        # gemessen (30 Minuten) statt fortzusetzen. Jetzt zählt die Messung.
        gerendert = list(posts) + list(pillars)
        offen = [s for s in alle_offen if s not in gerendert]
        print(f"Portion: {len(gerendert)} von {len(alle_offen)} Cover in "
              f"diesem Lauf, {len(offen)} bleiben offen.")
    else:
        offen = []

    # 1) Ratgeber-Cover: ein Lauf für alle sechs (--pillars ist alles-oder-nichts).
    if pillars:
        code = _lauf(["scripts/generate_covers.py", "--pillars", "--force"],
                     "Ratgeber-Cover neu rendern")
        if code != 0:
            print(f"::error title=Cover-Neu-Rendern::Ratgeber-Rendern "
                  f"fehlgeschlagen (Exit {code})", file=sys.stderr)
            return 2

    # 2) Artikel-Cover: einzeln, damit ein Fehlschlag die anderen nicht blockiert.
    fehlgeschlagen: list[str] = []
    for slug in posts:
        code = _lauf(["scripts/generate_covers.py", "--slug", slug, "--force"],
                     f"Cover neu rendern: {slug}")
        if code != 0:
            fehlgeschlagen.append(slug)

    # 3) Belege nachziehen – erst jetzt, wo die Bytes die des Renderers sind.
    code = _lauf(["scripts/ki_cover_herkunft.py", "--attestieren", "--force"],
                 "Belege nachziehen")
    if code != 0:
        print(f"::error title=Cover-Neu-Rendern::Belege nicht nachgezogen "
              f"(Exit {code})", file=sys.stderr)
        return 2

    # Fortschritt festhalten: erledigt = gerendert, offen = Rest der Portion.
    erledigt = [s for s in (posts + pillars)]
    if offen:
        queue_schreiben(offen=offen, erledigt=[])
    elif not args.ohne_pruefung:
        # Letzter Lauf der Kette: Warteschlange leeren, wenn die Wache grün ist.
        pass

    if args.ohne_pruefung:
        # Portionen messen nicht nach: Das kostet einen vollen Durchlauf über
        # den Bestand und ist der Grund, warum ein Lauf ins Limit lief. Der
        # Abschlusslauf OHNE --ohne-pruefung entscheidet.
        print(f"✅ Cover-Neu-Rendern: {len(erledigt)} Cover in dieser Portion "
              f"gerendert, Belege nachgezogen"
              + (f", {len(offen)} bleiben offen." if offen else ", Kette fertig."))
        return 0

    # 4) Die Wache entscheidet, nicht dieses Werkzeug.
    code = _lauf(["scripts/ki_cover_herkunft.py", "--pruefen"],
                 "Reproduktionswache erneut messen")
    if fehlgeschlagen:
        print(f"::error title=Cover-Neu-Rendern::Rendern fehlgeschlagen für: "
              f"{', '.join(fehlgeschlagen)}", file=sys.stderr)
        return 2
    if code != 0:
        print("::error title=Cover-Neu-Rendern::Wache weiterhin rot – die "
              "Cover sind nach dem Rendern nicht reproduzierbar",
              file=sys.stderr)
        return 1
    queue_schreiben(offen=[], erledigt=erledigt)
    print("✅ Cover-Neu-Rendern: neu gerendert, Belege nachgezogen, Wache grün.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
