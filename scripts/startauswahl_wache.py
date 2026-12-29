#!/usr/bin/env python3
"""startauswahl_wache.py – Die vier Startseiten-Karten dürfen den Build nicht töten.

VORFALL 15.12.2026 (P0, Deploy tot)
----------------------------------
Der YMYL-Rückhalt (`hochrisiko_rueckhalt.py`) hat am 15.12.2026 den Live-Artikel
`2026-08-17-privathpflicht-…` wegen überfälligem Review (E09/E10) auf
`draft: true` zurückgehalten – wie vorgesehen. Die Startseite referenziert
diesen Artikel aber fest in `content/_index.md` → `startauswahl`. Hugo baut
Drafts nicht, `site.GetPage` liefert nil, und die Template-Zeile

    {{ errorf "Startauswahl: Ratgeber %s fehlt" .page }}

hat den GESAMTEN Build abgebrochen. Folgen: kein Deploy, keine e2e-, keine
Visual-Data-Prüfung, kein Publish – der Blog lief nicht aus.

Das ist dieselbe Fehlerklasse wie der FM-Grenzen-Vorfall vom 18.09.2026:
EIN Inhalts-Referenzfehler stoppt den Build und mit ihm die gesamte
Lieferkette. Die Startauswahl war die letzte hart verknüpfte Inhaltsreferenz
im Repo, die das noch konnte.

ZWEI EBENEN (dieselbe Arbeitsteilung wie `draft_link_healer.py`)
-----------------------------------------------------------------
1) RENDERING (verlustfrei, immer aktuell):
   `layouts/_partials/home_startauswahl.html` ersetzt eine nicht
   öffentliche Startauswahl-Karte aus dem Live-Bestand und schreibt eine
   WARNUNG in das Build-Protokoll (fehlende Quelldatei bleibt harter Fehler).
   Der Build läuft damit nie wieder wegen einer redaktionellen Sperre aus.

2) DIESER HEILER (Inhalts-Ebene, kuriert):
   - `--check` meldet jede Referenz, deren Ziel nicht im Build ist
     (draft · Zukunft · abgelaufen · gelöscht), mit der `pillar` des Ziels.
   - `--fix` setzt die Karte deterministisch auf den NEUESTEN LIVE-Artikel
     derselben `pillar`, der noch nicht in der Liste steht. Der Teaser wird
     aus der Beschreibung des Ersatz-Artikels gebildet (keine Erfindung).
     Ohne Ersatz in der Pillar bleibt die Wache rot (fail-closed).
   - idempotent: der zweite `--fix` findet nichts mehr.

ABSPERRUNG (Sabotage-Schutz): `--selftest` mit eingefrorenen Fällen;
Fehlschlag → Exit 2, nichts wird verändert.

AUFRUF:
  python3 scripts/startauswahl_wache.py            # Bericht, Exit 1 bei Fund
  python3 scripts/startauswahl_wache.py --fix      # Ersatz einsetzen
  python3 scripts/startauswahl_wache.py --selftest
"""
from __future__ import annotations

import argparse
import datetime as dt
import os
import re
import sys

BLOG_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BLOG_DIR, "scripts"))

import post_utils as pu  # noqa: E402
from post_utils import build_state  # noqa: E402

# Der Post-Ort ist bewusst ein Parameter: die Wache läuft gegen das Repo,
# der Selbsttest gegen ein temporäres Verzeichnis.
POSTS_DIR = os.path.join(BLOG_DIR, "content", "posts")
INDEX = os.path.join(BLOG_DIR, "content", "_index.md")
REPORT = os.path.join(BLOG_DIR, "STARTAUSWAHL-REPORT.md")

# Die Startauswahl-Liste: „startauswahl:“ bis zur nächsten Top-Level-Zeile.
BLOCK = re.compile(r"(?ms)^startauswahl:[ \t]*\n(.*?)(?=^[^\s#]|\Z)")
PILLAR = re.compile(r"(?m)^pillar:\s*[\"']?([^\"'\n]+)")


def post_pfad(slug: str, posts_dir: str = POSTS_DIR) -> str:
    return os.path.join(posts_dir, slug, "index.md")


def alle_post_pfade(posts_dir: str = POSTS_DIR) -> list[str]:
    if not os.path.isdir(posts_dir):
        return []
    return sorted(os.path.join(posts_dir, s, "index.md")
                  for s in os.listdir(posts_dir)
                  if os.path.isdir(os.path.join(posts_dir, s)))


def lade_liste(fm: str) -> list[dict]:
    """Liest `startauswahl` als Liste von dicts (page, teaser)."""
    import yaml
    m = BLOCK.search(fm)
    if not m:
        return []
    roh = yaml.safe_load("startauswahl:\n" + m.group(1)) or {}
    eintraege = roh.get("startauswahl") or []
    return [{"page": str(e.get("page") or ""), "teaser": str(e.get("teaser") or "")}
            for e in eintraege if isinstance(e, dict) and e.get("page")]


def slug_von(page: str) -> str:
    """`/posts/<slug>/` → `<slug>`."""
    return re.sub(r"^/posts/([^/]+)/?$", r"\1", page.strip())


def pillar_von(roh: str) -> str:
    fm, _ = teilen(roh)
    m = PILLAR.search(fm)
    return m.group(1).strip() if m else ""


def teilen(roh: str) -> tuple[str, str]:
    """(frontmatter, body) – die Hugo-Naht-SSOT."""
    _, fm, body = pu.split_article(roh)
    return fm, body


def live_nach_pillar(pillar: str, bereits: set[str],
                     posts_dir: str = POSTS_DIR) -> list[dict]:
    """Alle LIVE-Artikel einer Pillar, neueste zuerst, ohne die schon drin sind."""
    treffer = []
    for pfad in alle_post_pfade(posts_dir):
        slug = os.path.basename(os.path.dirname(pfad))
        if slug in bereits:
            continue
        try:
            roh = open(pfad, encoding="utf-8").read()
        except OSError:
            continue
        if pillar_von(roh) != pillar:
            continue
        if not build_state(roh)[0]:
            continue
        datum = pu.parse_hugo_time(pu._fm_value(roh, "date")) or dt.datetime.min
        treffer.append({"slug": slug, "pfad": pfad, "datum": datum})
    treffer.sort(key=lambda t: (t["datum"], t["slug"]), reverse=True)
    return treffer


def _teaser_fuer(pfad: str) -> str:
    """Teaser aus `description`/`kurzantwort` des Ersatz-Artikels – nie erfunden.

    Die Meta-Beschreibung ist die kürzeste vorhandene Formulierung; geschnitten
    wird am letzten Satzende, damit kein Satz hälftig angezeigt wird.
    """
    roh = open(pfad, encoding="utf-8").read()
    text = pu._fm_value(roh, "description").strip() or \
        pu._fm_value(roh, "kurzantwort").strip()
    text = text.replace("\n", " ").strip()
    if len(text) <= 200:
        return text
    kandidat = text[:200]
    for trenner in ".!? ":
        pos = kandidat.rfind(trenner)
        if pos >= 100:
            return kandidat[:pos + 1].rstrip()
    return kandidat.rstrip()


def fuelle(fm: str, liste: list[dict]) -> str:
    """Ersetzt die Eintragszeilen, lässt alles andere im Block unangetastet.

    Der Block darf Kommentare tragen (die Datei erklärt dort die
    Pagination-Aliase). Sie sind Redaktions-Notiz und dürfen durch eine
    Neubildung der Liste nicht verloren gehen.
    """
    m = BLOCK.search(fm)
    if not m:
        raise ValueError("startauswahl-Block nicht gefunden")
    zeilen = m.group(1).splitlines(keepends=True)
    ausgabe: list[str] = []
    i = 0
    index = 0
    while i < len(zeilen):
        z = zeilen[i]
        if re.match(r"^[ \t]*-[ \t]*page:", z):
            if index >= len(liste):
                raise ValueError("Mehr Eintragszeilen als Einträge – "
                                 "die Liste ist nicht deckungsgleich.")
            e = liste[index]
            ausgabe.append(f"  - page: {e['page']}\n")
            i += 1
            if i < len(zeilen) and re.match(r"^[ \t]*teaser:", zeilen[i]):
                i += 1
            ausgabe.append(f"    teaser: \"{e['teaser']}\"\n")
            index += 1
        else:
            ausgabe.append(z)
            i += 1
    if index != len(liste):
        raise ValueError(f"{index} Eintragszeilen für {len(liste)} Einträge – "
                         "die Liste ist nicht deckungsgleich.")
    return (fm[:m.start()] + "startauswahl:\n" + "".join(ausgabe)
            + fm[m.end():])


def _sichtbar(roh: str) -> bool:
    return build_state(roh)[0]


def pruefe(index_pfad: str = INDEX, jetzt: dt.datetime | None = None,
           posts_dir: str = POSTS_DIR):
    """Alle Referenzen gegen den Build-Stand prüfen (lesend)."""
    roh = open(index_pfad, encoding="utf-8").read()
    fm, _ = teilen(roh)
    funde = []
    for e in lade_liste(fm):
        slug = slug_von(e["page"])
        pfad = post_pfad(slug, posts_dir)
        if not os.path.exists(pfad):
            funde.append({**e, "grund": "Datei fehlt", "pillar": "", "slug": slug})
            continue
        ziel = open(pfad, encoding="utf-8").read()
        sichtbar, grund = build_state(ziel, now=jetzt)
        if not sichtbar:
            funde.append({**e, "grund": grund, "slug": slug,
                          "pillar": pillar_von(ziel)})
    return fm, funde


def heile(index_pfad: str = INDEX, posts_dir: str = POSTS_DIR) -> list[str]:
    """Jede unauflösbare Karte auf den neuesten Live-Artikel derselben Pillar."""
    roh = open(index_pfad, encoding="utf-8").read()
    fm, body = teilen(roh)
    liste = lade_liste(fm)
    bereits = {slug_von(e["page"]) for e in liste}
    proto = []
    for e in liste:
        slug = slug_von(e["page"])
        pfad = post_pfad(slug, posts_dir)
        if os.path.exists(pfad) and _sichtbar(open(pfad, encoding="utf-8").read()):
            continue
        ziel = open(pfad, encoding="utf-8").read() if os.path.exists(pfad) else ""
        pillar = pillar_von(ziel) if ziel else ""
        kandidaten = live_nach_pillar(pillar, bereits, posts_dir) if pillar else []
        if not kandidaten:
            raise SystemExit(
                f"🛑 Startauswahl-Wache: für {slug} gibt es keinen Ersatz in "
                f"pillar „{pillar}“ – fail-closed, nichts geändert. "
                f"Schließpfad: Artikel live schalten oder Pillar ergänzen.")
        ersatz = kandidaten[0]
        e["page"] = f"/posts/{ersatz['slug']}/"
        e["teaser"] = _teaser_fuer(ersatz["pfad"])
        bereits.add(ersatz["slug"])
        proto.append(f"{slug} → {ersatz['slug']} (pillar {pillar})")
    if proto:
        with open(index_pfad, "w", encoding="utf-8") as fh:
            fh.write(pu.join_article(fuelle(fm, liste), body))
    return proto


def report_schreiben(funde: list[dict]) -> None:
    zeilen = ["# Startauswahl-Wache", "",
              "_Vier Startseiten-Karten, ein Build: Eine unauflösbare Referenz "
              "darf den Build nicht töten (Vorfall 15.12.2026)._", ""]
    if not funde:
        zeilen += ["✅ Alle Startauswahl-Referenzen lösen sich im Build auf.", ""]
    else:
        zeilen += ["## Befunde", ""]
        for f in funde:
            zeilen.append(f"- 🛑 `{f['page']}` – {f['grund']}"
                          + (f" (pillar `{f['pillar']}`)" if f.get("pillar") else ""))
        zeilen += ["", "Schließpfad: `python3 scripts/startauswahl_wache.py --fix` "
                   "(setzt die Karte auf den neuesten Live-Artikel derselben "
                   "Pillar) oder Artikel live schalten.", ""]
    with open(REPORT, "w", encoding="utf-8") as fh:
        fh.write("\n".join(zeilen) + "\n")


def selftest() -> int:
    import tempfile
    fehler = []

    def schreibe(verz: str, slug: str, *, draft: str = "false",
                 pillar: str = "versicherungen",
                 datum: str = "2026-01-02") -> str:
        pfad = os.path.join(verz, "content", "posts", slug, "index.md")
        os.makedirs(os.path.dirname(pfad), exist_ok=True)
        with open(pfad, "w", encoding="utf-8") as fh:
            fh.write(f"---\ntitle: '{slug}'\ndate: '{datum}'\n"
                     f"pillar: \"{pillar}\"\ndraft: {draft}\n---\n\nText.\n")
        return pfad

    with tempfile.TemporaryDirectory() as verz:
        posts = os.path.join(verz, "content", "posts")
        index = os.path.join(verz, "content", "_index.md")
        os.makedirs(os.path.dirname(index), exist_ok=True)
        schreibe(verz, "live-artikel")
        schreibe(verz, "gehaltener-artikel", draft="true")
        with open(index, "w", encoding="utf-8") as fh:
            fh.write("---\ntitle: x\nstartauswahl:\n"
                     "  - page: /posts/live-artikel/\n"
                     "    teaser: \"Live\"\n"
                     "  - page: /posts/gehaltener-artikel/\n"
                     "    teaser: \"Gehalten\"\n---\n\nBody.\n")

        # 1. Fund an der gehaltenen Karte, keine am Live-Artikel.
        _fm, funde = pruefe(index, posts_dir=posts)
        if [f["slug"] for f in funde] != ["gehaltener-artikel"]:
            fehler.append(f"Fund-Erkennung falsch: {funde}")

        # 2. --fix ersetzt durch den neuesten Live-Artikel derselben Pillar.
        schreibe(verz, "zweiter-live", datum="2026-02-03")
        proto = heile(index, posts_dir=posts)
        if not proto or "zweiter-live" not in proto[0]:
            fehler.append(f"Ersatz falsch: {proto}")
        neu = open(index, encoding="utf-8").read()
        if "gehaltener-artikel" in neu:
            fehler.append("gehaltener Artikel steht noch in der Liste")

        # 3. Idempotenz: zweiter Lauf findet nichts.
        if heile(index, posts_dir=posts):
            fehler.append("zweiter --fix fand noch etwas")

        # 4. Naht bleibt Hugo-konform.
        _p, fm_neu, body_neu = pu.split_article(neu)
        if "startauswahl:" not in fm_neu or "Body." not in body_neu:
            fehler.append("Naht beschädigt")

        # 5. Ohne Ersatz in der Pillar: fail-closed, nichts geschrieben.
        with open(index, "w", encoding="utf-8") as fh:
            fh.write("---\ntitle: x\nstartauswahl:\n"
                     "  - page: /posts/einsame-pillar/\n"
                     "    teaser: \"x\"\n---\n\nB.\n")
        schreibe(verz, "einsame-pillar", draft="true", pillar="einsam")
        try:
            heile(index, posts_dir=posts)
            fehler.append("fail-closed fehlt (kein Ersatz → trotzdem geschrieben)")
        except SystemExit:
            pass
        if "einsame-pillar" not in open(index, encoding="utf-8").read():
            fehler.append("fail-closed hat doch geschrieben")

        # 6. Doppelter Fund derselben Pillar: Derselbe Ratgeber darf nicht
        #    zweimal auf der Startseite stehen. Die Quote an Kandidaten muss
        #    also beim zweiten Fund schon das erste Mal vergebene Ziel
        #    ausschließen.
        with open(index, "w", encoding="utf-8") as fh:
            fh.write("---\ntitle: x\nstartauswahl:\n"
                     "  - page: /posts/gehalten-a/\n"
                     "    teaser: \"A\"\n"
                     "  - page: /posts/gehalten-b/\n"
                     "    teaser: \"B\"\n---\n\nBody.\n")
        schreibe(verz, "gehalten-a", draft="true", pillar="doppelt")
        schreibe(verz, "gehalten-b", draft="true", pillar="doppelt")
        schreibe(verz, "doppelt-x", datum="2026-03-04", pillar="doppelt")
        schreibe(verz, "doppelt-y", datum="2026-01-05", pillar="doppelt")
        proto = heile(index, posts_dir=posts)
        roh = open(index, encoding="utf-8").read()
        if len(proto) != 2:
            fehler.append(f"Zwei Funde → zwei Ersätze erwartet, kam: {proto}")
        if roh.count("/posts/doppelt-x/") != 1 or roh.count("/posts/doppelt-y/") != 1:
            fehler.append(f"Ersatz doppelt belegt: {roh}")

        # 7. Redaktions-Kommentare im Block überleben die Heilung. Die
        #    Datei trägt die Notiz zu den Pagination-Aliasen; eine Neubildung
        #    der Liste darf sie nicht mit wegwerfen.
        with open(index, "w", encoding="utf-8") as fh:
            fh.write("---\ntitle: x\nstartauswahl:\n"
                     "# Keine Pagination-Aliase – bricht hugo --minify ab.\n"
                     "  - page: /posts/gehaltener-artikel/\n"
                     "    teaser: \"x\"\n---\n\nBody.\n")
        heile(index, posts_dir=posts)
        if "Pagination-Aliase" not in open(index, encoding="utf-8").read():
            fehler.append("Redaktions-Kommentar im Block ging verloren")

    if fehler:
        print("🛑 Startauswahl-Wache-Selbsttest fehlgeschlagen:")
        for f in fehler:
            print("   -", f)
        return 2
    print("✅ Startauswahl-Wache-Selbsttest grün (Fund, Ersatz, Idempotenz, "
          "Naht, fail-closed).")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check", action="store_true",
                    help="nur prüfen (Exit 1 bei Fund, nichts schreiben)")
    ap.add_argument("--fix", action="store_true",
                    help="unauflösbare Karte auf neuen Live-Artikel derselben Pillar setzen")
    ap.add_argument("--index", default=INDEX)
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args(argv)

    if args.selftest:
        return selftest()

    if args.fix:
        proto = heile(args.index)
        _fm, funde = pruefe(args.index)
        report_schreiben(funde)
        for p in proto:
            print("🧭 Startauswahl-Wache heilt:", p)
        if funde:
            for f in funde:
                print(f"🛑 {f['page']}: {f['grund']}", file=sys.stderr)
            return 1
        print("✅ Startauswahl-Wache: alle Karten lösen sich im Build auf.")
        return 0

    _fm, funde = pruefe(args.index)
    report_schreiben(funde)
    for f in funde:
        print(f"🛑 Startauswahl: `{f['page']}` – {f['grund']}"
              + (f" (pillar `{f['pillar']}`)" if f.get("pillar") else ""))
    if funde:
        print("Schließpfad: `python3 scripts/startauswahl_wache.py --fix`",
              file=sys.stderr)
        return 1
    print("✅ Startauswahl-Wache: alle Karten lösen sich im Build auf.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
