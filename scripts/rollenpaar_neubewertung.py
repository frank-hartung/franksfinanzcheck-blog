#!/usr/bin/env python3
"""rollenpaar_neubewertung.py – die Wiedervorlage, die vor der Wache rechnet.

WARUM DIESE DATEI EXISTIERT (Befund 14.12.2026, Vorgang WF-54C4 / #1542)
-----------------------------------------------------------------------
Das Rollenpaar-Gate (`konsolidierung.py --rollenpaare`) ist fail-closed und
verlangt für jedes dokumentierte Paar eine nicht überfällige Wiedervorlage.
Die Wiedervorlage des Paares Kontrollpfad/Jahresplan stand auf 2026-12-12.
Am 13.12.2026 um 02:58 UTC wurde der Deploy rot – nicht weil sich die Seiten
angenähert hätten, sondern weil die Frist ablief, bevor jemand neu gemessen
hatte.

Der eigentliche Mangel lag davor: Vom 14.11. bis 12.12.2026 lag der
GSC-Import aus (jeder Tageslauf 12-06…12-12 rot). Die Neubewertung fiel in
ein dunkles Fenster, in dem es KEINE frische Messung gab; der letzte Stand
war der vom 12.11.2026. Wer in dieser Lage die Frist verlängert oder das Gate
lockert, behauptet eine Prüfung, die nicht stattgefunden hat.

WAS DIESE DATEI TUT – UND WAS SIE AUSDRÜCKLICH NICHT TUT
--------------------------------------------------------
1. Sie verlängert KEINE Frist. Sie bewertet neu – nach denselben Regeln, die
   die Wache prüft – und schreibt das Ergebnis als neue, datierte Entscheidung
   ins Register (`data/gsc/abdeckung/entscheidungen.yaml`), mit dem Namen
   `KI-Autopilot` (Betriebsmodell, `data/betriebsmodell.yaml`).
2. Sie schreibt NUR mit frischer Messung: `data/gsc/meta.json` muss
   `status: ok` tragen, der Stand darf höchstens `BEOBACHTUNG_FRIST_TAGE`
   Tage alt sein, und `data/gsc/top_seiten_28t.json` muss lesbar sein. Ohne
   frische Messung bleibt das Register unangetastet und die Wache meldet
   weiter rot – ein dunkles Fenster ist kein Beweis.
3. Sie prüft den Bestand selbst nach: keine gemeinsamen Zwischenüberschriften,
   höchstens `SCHWELLE_STRUKTUR` wörtliche Sätze, Rollenlink in beide
   Richtungen, und Regel F bleibt unzulässig (`konsolidierung.urteil`). Ist
   eine Zusammenführung danach ZULÄSSIG, schreibt sie nichts – dann ist eine
   Konsolidierung zu prüfen, und das ist eine Entscheidung, keine Frist.
4. Sie schreibt nur im Modus `ki-autopilot`. Im Altmodus
   (`herausgeber-freigabe`) entscheidet keine Maschine: Der Lauf meldet den
   Befund und lässt das Gate rot.
5. Jede Neubewertung wird angehängt in
   `data/gsc/abdeckung/rollenpaar_neubewertung.jsonl` protokolliert (append-
   only): vorherige Frist, neue Frist, Messstand und die gerechneten Belege.

DIE NEUE FRIST ist die SLA des Prioritätsniveaus aus derselben Quelle wie im
Register (`gsc_abdeckung.SLA_TAGE["P2"]` = 30 Tage) – keine eigene Zahl.

AUFRUF
  python3 scripts/rollenpaar_neubewertung.py            # Trockenlauf
  python3 scripts/rollenpaar_neubewertung.py --anwenden # schreiben
  python3 scripts/rollenpaar_neubewertung.py --selftest # offline
  python3 scripts/rollenpaar_neubewertung.py --json

EXIT: 0 = erledigt, nichts fällig oder benannter Bestandsbefund (Wache
          entscheidet) · 1 = Schreibfehler · 2 = Werkzeugfehler.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import betriebsmodell as bm  # noqa: E402
import konsolidierung as k  # noqa: E402


# --------------------------------------------------------------------------
#  Pfade – alles relativ zur Wurzel, damit der Selbsttest in tmp läuft
# --------------------------------------------------------------------------
def _pfade(root: Path) -> dict[str, Path]:
    root = Path(root)
    abdeckung = root / "data" / "gsc" / "abdeckung"
    return {
        "meta": root / "data" / "gsc" / "meta.json",
        "top": root / "data" / "gsc" / "top_seiten_28t.json",
        "register": abdeckung / "entscheidungen.yaml",
        "verlauf": abdeckung / "rollenpaar_neubewertung.jsonl",
        "modell": root / "data" / "betriebsmodell.yaml",
    }


# --------------------------------------------------------------------------
#  Messung: frisch oder nicht – eine Frage, eine Antwort
# --------------------------------------------------------------------------
def messung(root: Path = ROOT, heute: dt.date | None = None,
            g=None) -> dict:
    """Ist die GSC-Messung frisch genug für eine Neubewertung?

    `frisch` ist nur True, wenn der Import erfolgreich war (`status: ok`),
    der Stand höchstens `BEOBACHTUNG_FRIST_TAGE` alt ist und die Top-Seiten
    lesbar sind. Alles andere ist ein dunkles Fenster – kein Beweis.
    """
    heute = heute or dt.date.today()
    g = g or k._gsc()
    p = _pfade(root)
    max_alter = int(g.BEOBACHTUNG_FRIST_TAGE)
    ergebnis = {"frisch": False, "stand": None, "alter_tage": None,
                "zeitraum": {}, "grund": ""}
    if not p["meta"].exists():
        ergebnis["grund"] = "data/gsc/meta.json fehlt – keine Messung vorhanden."
        return ergebnis
    try:
        meta = json.loads(p["meta"].read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        ergebnis["grund"] = "data/gsc/meta.json ist nicht lesbar."
        return ergebnis
    if not isinstance(meta, dict):
        ergebnis["grund"] = "data/gsc/meta.json ist kein Objekt."
        return ergebnis
    ergebnis["zeitraum"] = meta.get("zeitraum") or {}
    if str(meta.get("status") or "") != "ok":
        ergebnis["grund"] = (f"GSC-Import nicht erfolgreich (status "
                             f"{meta.get('status')!r}) – keine frische Messung.")
        return ergebnis
    stand = None
    roh = str(meta.get("stand") or "").strip()
    for leser in (lambda s: dt.datetime.fromisoformat(s.replace("Z", "+00:00")).date(),
                  lambda s: dt.date.fromisoformat(s[:10])):
        try:
            stand = leser(roh)
            break
        except ValueError:
            continue
    if stand is None:
        ergebnis["grund"] = "data/gsc/meta.json trägt kein lesbares Stand-Datum."
        return ergebnis
    alter = (heute - stand).days
    ergebnis.update({"stand": stand.isoformat(), "alter_tage": alter})
    if alter > max_alter:
        ergebnis["grund"] = (f"GSC-Stand {stand.isoformat()} ist {alter} Tage alt "
                             f"(Grenze {max_alter}) – nicht frisch genug.")
        return ergebnis
    if not p["top"].exists():
        ergebnis["grund"] = "data/gsc/top_seiten_28t.json fehlt."
        return ergebnis
    try:
        daten = json.loads(p["top"].read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        ergebnis["grund"] = "data/gsc/top_seiten_28t.json ist nicht lesbar."
        return ergebnis
    if not isinstance(daten, list):
        ergebnis["grund"] = "data/gsc/top_seiten_28t.json ist keine Liste."
        return ergebnis
    ergebnis["frisch"] = True
    return ergebnis


# --------------------------------------------------------------------------
#  Bestand: ein Paar nach denselben Regeln prüfen, die die Wache prüft
# --------------------------------------------------------------------------
def bewerte_paar(a: str, b: str, root: Path = ROOT,
                 register: dict | None = None) -> dict:
    """Rechnet die Rollentrennung am Bestand nach – ohne zu schreiben.

    Rückgabe: `zulaessig` True nur, wenn alle Belege stehen UND Regel F in
    beide Richtungen unzulässig bleibt. `befunde` nennt den Grund, wenn nicht.
    """
    register = register if register is not None else k._gsc().entscheidungen()
    befunde: list[str] = []
    st = k.struktur(a, b, root)
    if not st.get("messbar"):
        befunde.append(f"Struktur nicht messbar: {st.get('grund') or 'unbekannt'}")
    else:
        if st["gemeinsam"]:
            befunde.append("gemeinsame Zwischenüberschriften: "
                           + ", ".join(repr(x) for x in st["gemeinsam"][:3]))
        if (st.get("ueberschneidung") is not None
                and st["ueberschneidung"] > k.SCHWELLE_STRUKTUR):
            befunde.append(
                f"{st['ueberschneidung']:.1%} wörtliche Sätze "
                f"(Schwelle {k.SCHWELLE_STRUKTUR:.0%})")
    for url, partner in ((a, b), (b, a)):
        if not k._verlinkt(url, partner, root):
            befunde.append(f"Rollenlink fehlt: {url} verlinkt {partner} nicht")
    for url, partner in ((a, b), (b, a)):
        eintrag = (register.get(url) or {})
        if not _belegt(eintrag.get("eigentuemer")):
            befunde.append(f"kein Eigentümer für {url}")
    f_urteile = {}
    for von, nach in ((a, b), (b, a)):
        u = k.urteil(von, nach, "F", root)
        f_urteile[von] = {
            "erlaubt": bool(u.get("erlaubt")),
            "fehlend": list(u.get("fehlend") or []),
            "suchabsicht": u["pruefungen"]["suchabsicht"].get("mass"),
            "nachfrage": u["pruefungen"]["nachfrage"].get("impressionen"),
        }
        if u.get("erlaubt"):
            befunde.append(
                f"Regel F wäre für {von} → {nach} ZULÄSSIG – Konsolidierung "
                "ist zu prüfen, keine Frist zu erneuern.")
    nachfrage = {}
    for url in (a, b):
        n = k.nachfrage(url, root)
        nachfrage[url] = {"impressionen": n.get("impressionen"),
                          "position": n.get("position"),
                          "belegt": bool(n.get("belegt"))}
    return {
        "zulaessig": not befunde,
        "befunde": befunde,
        "struktur": {"gemeinsam": st.get("gemeinsam") or [],
                     "ueberschneidung": st.get("ueberschneidung"),
                     "saetze": st.get("saetze")},
        "rollenlinks": {"a_nach_b": k._verlinkt(a, b, root),
                        "b_nach_a": k._verlinkt(b, a, root)},
        "regel_f": f_urteile,
        "nachfrage": nachfrage,
    }


def _belegt(wert: object) -> bool:
    """Wahr, wenn ein Feld belegt ist (nicht leer)."""
    return bool(str(wert or "").strip())


def _begruendung(url: str, entscheidung: str, partner: str, beleg: dict,
                 m: dict, heute: dt.date, vorher: str, neu: str,
                 frist_tage: int) -> str:
    """Der Belegtext der Neubewertung – gerechnet, nicht behauptet."""
    st = beleg["struktur"]
    schnitt = ("—" if st.get("ueberschneidung") is None
               else f"{st['ueberschneidung']:.1%}")
    saetze = st.get("saetze") or (0, 0)
    n = beleg["nachfrage"].get(url) or {}
    pos = n.get("position")
    eigene = (f"{n.get('impressionen', 0)} Impression(en)"
              + (f", Position {pos}" if pos else ""))
    f_fehlend = sorted({t for u in beleg["regel_f"].values()
                        for t in (u.get("fehlend") or [])})
    z = m.get("zeitraum") or {}
    return (
        f"Automatische Rollen-Neubewertung {heute.isoformat()} (KI-Autopilot, "
        f"Regelprüfung am Bestand): {entscheidung} bleibt. Nachgerechnet: "
        f"Titel-Überschneidung "
        f"{beleg['regel_f'].get(url, {}).get('suchabsicht') or 0:.2f}, "
        f"{len(st['gemeinsam'])} gemeinsame Zwischenüberschrift(en), "
        f"{schnitt} wörtliche Sätze ({saetze[0]}/{saetze[1]}), Rollenlinks in "
        f"beide Richtungen vorhanden. Regel F bleibt unzulässig "
        f"({', '.join(f_fehlend) or 'nicht belegt'}). Frische GSC-Messung: "
        f"Import vom {m.get('stand')} ({m.get('alter_tage')} Tag(e) alt), "
        f"Zeitraum {z.get('von')} bis {z.get('bis')}: {eigene}. Neue "
        f"Wiedervorlage {neu} (SLA P2, {frist_tage} Tage), vorher {vorher}. "
        f"Partner: {partner}. Beleg: data/gsc/top_seiten_28t.json; Verlauf: "
        f"data/gsc/abdeckung/rollenpaar_neubewertung.jsonl."
    )


# --------------------------------------------------------------------------
#  Die Neubewertung
# --------------------------------------------------------------------------
def neubewerten(root: Path = ROOT, heute: dt.date | None = None,
                trocken: bool = False) -> dict:
    """Alle dokumentierten Rollenpaare prüfen und fällige neu bewerten.

    Schreibt nur, wenn `trocken` False ist, das Betriebsmodell den Autopilot
    trägt, die Messung frisch ist und die Rollentrennung nachgerechnet belegt
    bleibt. Rückgabe ist ein Bericht (auch für `--json`).
    """
    heute = heute or dt.date.today()
    root = Path(root)
    g = k._gsc()
    p = _pfade(root)
    bericht = {
        "heute": heute.isoformat(), "trocken": bool(trocken), "paare": [],
        "neu_bewertet": [], "offen": [], "uebersprungen": [],
        "modus": "", "messung": {},
    }
    autopilot = bm.autopilot_aktiv(p["modell"])
    bericht["modus"] = bm.modus(p["modell"])
    if not autopilot:
        bericht["uebersprungen"].append(
            "Betriebsmodell ist nicht `ki-autopilot` – keine automatische "
            "Entscheidung; das Gate bleibt zuständig.")
        return bericht
    entscheider = bm.entscheider(p["modell"])
    m = messung(root, heute)
    bericht["messung"] = m
    register = g.entscheidungen(p["register"])
    paare = k.rollenpaare(root, register)
    if not paare:
        return bericht
    if not m["frisch"]:
        bericht["uebersprungen"].append(
            f"Keine frische Messung: {m.get('grund')}")
        return bericht
    frist_tage = int((g.SLA_TAGE or {}).get("P2", 30))
    neu_frist = (heute + dt.timedelta(days=frist_tage)).isoformat()
    verlauf_zeilen: list[dict] = []
    for paar in paare:
        a, b = paar["a"], paar["b"]
        ea, eb = register.get(a) or {}, register.get(b) or {}
        fa = (ea.get("wiedervorlage") or "")[:10]
        fb = (eb.get("wiedervorlage") or "")[:10]
        faellig = False
        for feld in (fa, fb):
            try:
                if feld and (dt.date.fromisoformat(feld) - heute).days < 0:
                    faellig = True
            except ValueError:
                faellig = True  # defekte Frist ist ebenso ein Befund
        bericht["paare"].append({"a": a, "b": b, "wiedervorlage": [fa, fb],
                                 "faellig": faellig})
        if not faellig:
            continue
        beleg = bewerte_paar(a, b, root, register)
        if not beleg["zulaessig"]:
            bericht["offen"].append({
                "a": a, "b": b,
                "befunde": beleg["befunde"],
                "text": ("Rollenpaar bleibt offen – keine automatische "
                         "Neubewertung: " + "; ".join(beleg["befunde"])),
            })
            continue
        for url, partner, eintrag, vorher in ((a, b, ea, fa), (b, a, eb, fb)):
            entscheidung = (eintrag.get("entscheidung")
                            or "Rolle getrennt – nicht konsolidieren")
            erwartung = eintrag.get("erwartung") or "impressionen"
            begruendung = _begruendung(url, entscheidung, partner, beleg, m,
                                       heute, vorher or "—", neu_frist,
                                       frist_tage)
            aktion = {"url": url, "paar": partner, "entscheidung": entscheidung,
                      "vorher": vorher, "neu": neu_frist, "erwartung": erwartung,
                      "eigentuemer": entscheider, "begruendung": begruendung}
            if not trocken:
                try:
                    g.entscheidung_eintragen(
                        url, entscheidung, begruendung,
                        wiedervorlage=neu_frist, erwartung=erwartung,
                        eigentuemer=entscheider, heute=heute,
                        pfad=p["register"], paar=partner)
                except (OSError, ValueError) as exc:
                    bericht["offen"].append({
                        "a": a, "b": b,
                        "befunde": [f"Schreibfehler für {url}: {exc}"],
                        "text": f"Neubewertung nicht schreibbar ({url}): {exc}",
                    })
                    break
            bericht["neu_bewertet"].append(aktion)
            verlauf_zeilen.append({
                "am": heute.isoformat(), "url": url, "paar": partner,
                "entscheidung": entscheidung, "vorher": vorher,
                "neu": neu_frist, "eigentuemer": entscheider,
                "messung": {"stand": m.get("stand"),
                            "alter_tage": m.get("alter_tage"),
                            "zeitraum": m.get("zeitraum")},
                "beleg": beleg,
            })
    if verlauf_zeilen and not trocken:
        try:
            p["verlauf"].parent.mkdir(parents=True, exist_ok=True)
            with p["verlauf"].open("a", encoding="utf-8") as fh:
                for zeile in verlauf_zeilen:
                    fh.write(json.dumps(zeile, ensure_ascii=False,
                                        sort_keys=True) + "\n")
        except OSError as exc:
            bericht["offen"].append({
                "a": "", "b": "", "befunde": [f"Verlauf nicht schreibbar: {exc}"],
                "text": f"Verlauf data/gsc/abdeckung/rollenpaar_neubewertung.jsonl "
                        f"nicht schreibbar: {exc}",
            })
    return bericht


# --------------------------------------------------------------------------
#  Selbsttest – Fixtures mit festem Datum, keine Wanduhr
# --------------------------------------------------------------------------
def selbsttest() -> int:
    import shutil
    import tempfile

    ok, fehler = 0, []

    def pruefe(name: str, bedingung: bool) -> None:
        nonlocal ok
        if bedingung:
            ok += 1
        else:
            fehler.append(name)

    A = "/posts/2026-10-12-kontrollpfad/"
    B = "/posts/2026-10-12-jahresplan/"
    heute = dt.date(2026, 12, 14)

    def baue(tmp: Path, *, autopilot: bool = True, status: str = "ok",
             stand: str = "2026-12-13T08:00:00Z", frist: str = "2026-12-12",
             link: bool = True, gleiche_ueberschrift: bool = False,
             titel_gleich: bool = False, erlaubt_f: bool = False) -> Path:
        posts = tmp / "content" / "posts"
        (posts / "2026-10-12-kontrollpfad").mkdir(parents=True, exist_ok=True)
        (posts / "2026-10-12-jahresplan").mkdir(parents=True, exist_ok=True)
        link_a = ("[Jahresplan](../../posts/2026-10-12-jahresplan/)\n\n"
                  if link else "")
        link_b = ("[Kontrollpfad](../../posts/2026-10-12-kontrollpfad/)\n\n"
                  if link else "")
        h2_b = ("## Preistreiber finden" if gleiche_ueberschrift
                else "## Fristen sichern")
        (posts / "2026-10-12-kontrollpfad" / "index.md").write_text(
            '---\ntitle: "Kontrollpfad"\npillar: "frugalismus"\ndraft: false\n---\n\n'
            + link_a
            + "Der Prüfpfad geht an einem Nachmittag durch alle Fixkosten.\n"
            "## Preistreiber finden\n\nText\n## Konditionen rechnen\n\nText\n",
            encoding="utf-8")
        (posts / "2026-10-12-jahresplan" / "index.md").write_text(
            '---\ntitle: "'
            + ("Kontrollpfad" if titel_gleich else "Jahresplan")
            + '"\npillar: "frugalismus"\ndraft: false\n---\n\n'
            + link_b
            + "Am Anfang sammelst du alle Abbuchungen eines Jahres.\n"
            + f"{h2_b}\n\nText\n## Alle Zahlungen sammeln\n\nText\n",
            encoding="utf-8")
        (tmp / "data" / "gsc" / "abdeckung").mkdir(parents=True, exist_ok=True)
        (tmp / "data" / "gsc" / "meta.json").write_text(json.dumps({
            "stand": stand, "status": status,
            "zeitraum": {"von": "2026-09-12", "bis": "2026-12-10"}}),
            encoding="utf-8")
        (tmp / "data" / "gsc" / "top_seiten_28t.json").write_text(json.dumps([
            {"seite": "https://example.test" + A, "impressions": 1,
             "position": 7.0},
            {"seite": "https://example.test" + B, "impressions": 0,
             "position": None},
        ]), encoding="utf-8")
        (tmp / "data" / "betriebsmodell.yaml").write_text(
            ("modus: ki-autopilot\nentscheider:\n  name: KI-Autopilot\n"
             "meldungen:\n  menschliche_tickets: false\n") if autopilot else
            "modus: herausgeber-freigabe\n", encoding="utf-8")
        zeilen = []
        for url, partner in ((A, B), (B, A)):
            zeilen.append(
                '- {url: "%s", entscheidung: "Rolle getrennt: Test", '
                'am: "2026-11-14", wiedervorlage: "%s", erwartung: "impressionen", '
                'eigentuemer: "redaktion", begruendung: "Altbestand", '
                'paar: "%s"}' % (url, frist, partner))
        (tmp / "data" / "gsc" / "abdeckung" / "entscheidungen.yaml").write_text(
            "\n".join(zeilen) + "\n", encoding="utf-8")
        return tmp

    with tempfile.TemporaryDirectory(prefix="rollenpaar-neu-") as d:
        tmp = Path(d)

        # 1) Fällige Frist + frische Messung + belegte Trennung → schreibt.
        baue(tmp)
        bericht = neubewerten(tmp, heute)
        reg = k._gsc().entscheidungen(tmp / "data" / "gsc" / "abdeckung"
                                      / "entscheidungen.yaml")
        pruefe("Neubewertung schreibt beide Seiten",
               len(bericht["neu_bewertet"]) == 2
               and reg[A]["wiedervorlage"] == "2027-01-13"
               and reg[B]["wiedervorlage"] == "2027-01-13")
        pruefe("Neubewertung trägt den Entscheider des Betriebsmodells",
               reg[A]["eigentuemer"] == "KI-Autopilot")
        pruefe("Neubewertung dokumentiert die Belege",
               "Titel-Überschneidung 0.00" in reg[A]["begruendung"]
               and "Import vom 2026-12-13" in reg[A]["begruendung"])
        pruefe("Neubewertung behält Paar und Erwartung",
               reg[A]["paar"] == B and reg[A]["erwartung"] == "impressionen")
        pruefe("Verlauf wird append-only geschrieben",
               (tmp / "data" / "gsc" / "abdeckung"
                / "rollenpaar_neubewertung.jsonl").exists()
               and len((tmp / "data" / "gsc" / "abdeckung"
                        / "rollenpaar_neubewertung.jsonl")
                       .read_text(encoding="utf-8").splitlines()) == 2)
        pruefe("Nach der Neubewertung ist das Gate grün",
               k.rollenpaare_pruefen(tmp, reg, heute=heute) == [])

        # 2) Veraltete Messung → keine Verlängerung (dunkles Fenster).
        with tempfile.TemporaryDirectory(prefix="rollenpaar-alt-") as d2:
            t2 = baue(Path(d2), stand="2026-11-12T13:44:47Z")
            b2 = neubewerten(t2, heute)
            reg2 = k._gsc().entscheidungen(t2 / "data" / "gsc" / "abdeckung"
                                           / "entscheidungen.yaml")
            pruefe("Alte Messung verlängert keine Frist",
                   not b2["neu_bewertet"] and reg2[A]["wiedervorlage"] == "2026-12-12")
            pruefe("Alte Messung wird benannt",
                   any("frisch" in x.lower() or "Tage alt" in x
                       for x in b2["uebersprungen"]))
            pruefe("Alte Messung lässt das Gate rot",
                   bool(k.rollenpaare_pruefen(t2, reg2, heute=heute)))

        # 3) Fehlgeschlagener Import → keine Neubewertung.
        with tempfile.TemporaryDirectory(prefix="rollenpaar-fehler-") as d3:
            t3 = baue(Path(d3), status="fehler")
            b3 = neubewerten(t3, heute)
            pruefe("Fehlgeschlagener Import schreibt nicht", not b3["neu_bewertet"])

        # 4) Regel F wäre zulässig (gleicher Titel) → keine Fristverlängerung.
        with tempfile.TemporaryDirectory(prefix="rollenpaar-f-") as d4:
            t4 = baue(Path(d4), titel_gleich=True, gleiche_ueberschrift=True,
                      link=False)
            b4 = neubewerten(t4, heute)
            pruefe("Zulässige Konsolidierung wird nicht in eine Frist gedreht",
                   not b4["neu_bewertet"] and bool(b4["offen"]))

        # 5) Fehlender Rollenlink → offen, keine Neubewertung.
        with tempfile.TemporaryDirectory(prefix="rollenpaar-link-") as d5:
            t5 = baue(Path(d5), link=False)
            b5 = neubewerten(t5, heute)
            pruefe("Fehlender Rollenlink bleibt offen",
                   not b5["neu_bewertet"]
                   and any("Rollenlink" in x for o in b5["offen"]
                           for x in o["befunde"]))

        # 6) Gemeinsame Überschrift → offen.
        with tempfile.TemporaryDirectory(prefix="rollenpaar-struk-") as d6:
            t6 = baue(Path(d6), gleiche_ueberschrift=True)
            b6 = neubewerten(t6, heute)
            pruefe("Gemeinsame Überschrift bleibt offen",
                   not b6["neu_bewertet"] and bool(b6["offen"]))

        # 7) Altmodus → keine Maschinenentscheidung.
        with tempfile.TemporaryDirectory(prefix="rollenpaar-altmodus-") as d7:
            t7 = baue(Path(d7), autopilot=False)
            b7 = neubewerten(t7, heute)
            reg7 = k._gsc().entscheidungen(t7 / "data" / "gsc" / "abdeckung"
                                           / "entscheidungen.yaml")
            pruefe("Altmodus schreibt keine Entscheidung",
                   not b7["neu_bewertet"]
                   and reg7[A]["wiedervorlage"] == "2026-12-12")

        # 8) Nicht fällige Frist → nichts zu tun, keine Schreibung.
        with tempfile.TemporaryDirectory(prefix="rollenpaar-ok-") as d8:
            t8 = baue(Path(d8), frist="2027-01-13")
            b8 = neubewerten(t8, heute)
            pruefe("Nicht fällige Frist bleibt unberührt",
                   not b8["neu_bewertet"] and bool(b8["paare"]))

        # 9) Trockenlauf schreibt nicht.
        with tempfile.TemporaryDirectory(prefix="rollenpaar-trocken-") as d9:
            t9 = baue(Path(d9))
            b9 = neubewerten(t9, heute, trocken=True)
            reg9 = k._gsc().entscheidungen(t9 / "data" / "gsc" / "abdeckung"
                                           / "entscheidungen.yaml")
            pruefe("Trockenlauf schreibt nichts",
                   len(b9["neu_bewertet"]) == 2
                   and reg9[A]["wiedervorlage"] == "2026-12-12"
                   and not (t9 / "data" / "gsc" / "abdeckung"
                            / "rollenpaar_neubewertung.jsonl").exists())

        # 10) messung(): frisch / zu alt / status fehler / Datei fehlt.
        with tempfile.TemporaryDirectory(prefix="rollenpaar-mess-") as d10:
            t10 = baue(Path(d10))
            pruefe("messung erkennt frisch", messung(t10, heute)["frisch"])
            pruefe("messung erkennt zu alt",
                   not messung(t10, heute + dt.timedelta(days=30))["frisch"])
            (t10 / "data" / "gsc" / "meta.json").unlink()
            pruefe("messung ohne Datei ist nicht frisch",
                   not messung(t10, heute)["frisch"])

    if fehler:
        print(f"🛑 ROLLENPAAR-NEUBEWERTUNG SELBSTTEST: {len(fehler)} von "
              f"{ok + len(fehler)} rot")
        for name in fehler:
            print(f"   ✗ {name}")
        return 2
    print(f"✅ ROLLENPAAR-NEUBEWERTUNG SELBSTTEST: {ok} Fälle grün")
    return 0


# --------------------------------------------------------------------------
#  CLI
# --------------------------------------------------------------------------
def _ausgabe(bericht: dict) -> None:
    for x in bericht.get("uebersprungen") or []:
        print(f"ℹ️ {x}")
    for aktion in bericht.get("neu_bewertet") or []:
        print(f"🔁 Rollenpaar neu bewertet: {aktion['url']} · Wiedervorlage "
              f"{aktion['vorher'] or '—'} → {aktion['neu']} "
              f"({aktion['eigentuemer']})")
    for offen in bericht.get("offen") or []:
        print(f"::warning title=Rollenpaar::{offen['text']}")
    if not bericht.get("paare"):
        print("ℹ️ Kein Rollenpaar im Register (Feld `paar`) – nichts zu tun.")
    elif not bericht.get("neu_bewertet") and not bericht.get("offen"):
        print("✅ Keine Rollenpaar-Frist fällig – nichts zu tun.")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--anwenden", action="store_true",
                        help="fällige Rollenpaare mit frischer Messung neu "
                             "bewerten und ins Register schreiben")
    parser.add_argument("--selftest", action="store_true",
                        help="offline: Fixtures mit festem Datum")
    parser.add_argument("--json", action="store_true", help="Maschinenausgabe")
    parser.add_argument("--heute", metavar="JJJJ-MM-TT",
                        help="Stichtag (Standard: heute) – für Proben")
    args = parser.parse_args(argv)

    if args.selftest:
        return selbsttest()

    try:
        heute = (dt.date.fromisoformat(args.heute) if args.heute
                 else dt.date.today())
    except ValueError:
        print(f"::error title=Rollenpaar-Neubewertung::--heute erwartet "
              f"JJJJ-MM-TT, war {args.heute!r}")
        return 2
    try:
        bericht = neubewerten(ROOT, heute, trocken=not args.anwenden)
    except Exception as exc:  # Werkzeugfehler – nie stilles Grün
        print(f"::error title=Rollenpaar-Neubewertung::Werkzeugfehler: "
              f"{exc.__class__.__name__}: {exc}")
        return 2
    if args.json:
        print(json.dumps(bericht, ensure_ascii=False, indent=2))
    else:
        _ausgabe(bericht)
    schreibfehler = [o for o in bericht.get("offen") or []
                     if any(("Schreibfehler" in b or "Verlauf nicht schreibbar" in b)
                            for b in o.get("befunde") or [])]
    return 1 if schreibfehler else 0


if __name__ == "__main__":
    sys.exit(main())
