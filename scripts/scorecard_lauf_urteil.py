#!/usr/bin/env python3
"""Urteil über einen roten Release-Scorecard-Lauf: Bestand blockiert ≠ Werkzeug defekt.

WARUM DIESE DATEI EXISTIERT (Vorgang WF-AFEB, 27.12.2026)
=========================================================
Der tägliche Lauf „Release-Scorecard (Produktionswahrheit)“ war vom
23.11.2026 bis zum 26.12.2026 an jedem einzelnen Tag rot – und meldete
sich jeden Tag aufs Neue über das zentrale Fehler-Alerting (WF-AFEB).
Der Alarm riet zum Prüfen der GROQ/GEMINI-Schlüssel, zu GitHub-Status
und zu einem Neustart. Nichts davon war die Ursache.

Die Messung war nie kaputt. Sie hat getan, was der Vertrag verlangt:

  * `scripts/release_scorecard.py --live --streng` beendet sich mit
    Exit 1, sobald der Bestand blockierende Funde trägt (Exit-Vertrag:
    0 = freigabe-reif · 1 = blockierende Funde · 2 = Werkzeugfehler).
  * Am 26.12.2026 waren das 57 von 96 Artikeln (55 × F4-Fachbefund,
    3 × F1-Faktenfrische) – alle beim KI-Autopilot in Arbeit, keiner
    unentscheidbar (`befundlage.nicht_entscheidbar = 0`), kein einziger
    Werkzeugfehler (`tool_fehler = {}`).
  * Der Schritt läuft mit `continue-on-error: true`, damit Report,
    Siegel und Ticket IMMER geschrieben werden. Er zeigt deshalb
    „success“, sein `outcome` bleibt aber `failure`.
  * Der letzte Schritt „Lauf-Ergebnis durchreichen“ hat genau dieses
    verborgene `outcome` wieder hochgezogen und den Job rot gemacht.

Damit standen sich im SELBEN Workflow zwei Aussagen gegenüber:

  * Der Ticket-Schritt sagt (seit dem Betriebsmodell vom 06.12.2026):
    „Ein blockierter Bestand ist ein Zustand (RELEASE-SCORECARD.md),
    keine Aufgabe für Menschen – die Maschine heilt oder hält zurück.“
    Er schweigt im KI-Autopilot ausdrücklich (test_ki_autopilot.py
    friert das ein).
  * Der Durchreich-Schritt rief trotzdem den Menschen – mit einem Rat,
    der auf einen Werkzeugfehler zeigte, den es nicht gab.

Das ist die Fehlerklasse, die `scripts/alert_router.py` „doppelte
Buchführung“ nennt: Für denselben Sachverhalt zwei Meldungen, zwei
Besitzer, keine Ruhe. Ein Monat Dauer-Alarm ohne Schließpfad ist genau
die Alarm-Müdigkeit, gegen die Governance-Vertrag C4 existiert.

DIE REGEL (eine Quelle der Wahrheit – diese Datei)
--------------------------------------------------
Ein roter Scorecard-Lauf wirdNUR dann zum roten Workflow-Lauf, wenn die
MASCHINE defekt ist. Ein roter BESTAND ist ein Messergebnis, kein
Betriebsunfall:

  `werkzeugfehler`      → Lauf rot. Siegel unlesbar, `tool_fehler`
                          gefüllt, Exit 2, Siegel älter als der Lauf
                          oder ein Maschinen-Schritt (Heilung,
                          Bestätigung, Rollback, Ticket, Commit) rot.
                          Im Zweifel: rot (fail-closed).
  `bestand-blockiert`   → Lauf grün, aber sichtbar: `::warning::` plus
                          Schritt-Zusammenfassung mit Zahl und Pfaden.
                          Der Kanal ist das Scorecard-Ticket
                          (`wache-id: release-scorecard`, Schließpfad:
                          grün → zu) bzw. im KI-Autopilot der täglich
                          committete Stand RELEASE-SCORECARD.md samt
                          Arbeitsliste BEFUND-AKTE.md.
  `gruen`               → Lauf grün.

Der Deploy bleibt davon unberührt: `deploy.yml` fährt die Scorecard
weiterhin hart und fail-closed über die heutigen Live-Kandidaten. Hier
geht es allein um die TAGES-Sicht auf den Bestand.

NUTZUNG
  python3 scripts/scorecard_lauf_urteil.py \\
      --state data/release_scorecard_state.json --frisch-ab 2026-12-27T05:07:12Z \\
      --scorecard-exit 1 \\
      --heilung success --bestaetigung skipped --rollback success \\
      --ticket success --commit success
  python3 scripts/scorecard_lauf_urteil.py --klasse …     # nur das Wort
  python3 scripts/scorecard_lauf_urteil.py --selftest

Exit: 0 = Urteil gefällt (auch „werkzeugfehler“ – das ist ein Urteil,
nicht ein Absturz; über den Lauf entscheidet der Aufrufer) · 2 = das
Werkzeug selbst ist nicht lauffähig.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STATE = ROOT / "data" / "release_scorecard_state.json"

GRUEN = "gruen"
BESTAND = "bestand-blockiert"
WERKZEUG = "werkzeugfehler"

# Schritte, deren Rot NICHT vom Bestand kommen kann. Wer hier rot ist, hat
# einen Ablauf- oder Werkzeugfehler – und der gehört gemeldet.
SCHRITT_FELDER = ("heilung", "bestaetigung", "rollback", "ticket", "commit")

BLOCKIERENDE_DIMENSIONEN = ("blockiert", "nicht beweisbar")


def _exit(wert) -> int | None:
    """Exit-Vermerk eines Schritts als Zahl – leer/„skipped“ → None."""
    text = str("" if wert is None else wert).strip()
    if not text:
        return None
    try:
        return int(text)
    except ValueError:
        return None


def blockierte_artikel(state: dict) -> tuple[int, int]:
    """(blockierte Artikel, Artikel gesamt) aus dem Siegel."""
    artikel = state.get("artikel")
    if not isinstance(artikel, dict):
        return 0, 0
    blockiert = 0
    for eintrag in artikel.values():
        if not isinstance(eintrag, dict):
            continue
        if eintrag.get("urteil") == "blockiert":
            blockiert += 1
            continue
        dimensionen = eintrag.get("dimensionen")
        if isinstance(dimensionen, dict) and any(
                wert in BLOCKIERENDE_DIMENSIONEN for wert in dimensionen.values()):
            blockiert += 1
    return blockiert, len(artikel)


def urteil(*, state_pfad, scorecard_exit=None, scorecard_rollback_exit=None,
           schritte: dict | None = None, frisch_ab: str | None = None
           ) -> tuple[str, str]:
    """(Klasse, Begründung). Reihenfolge = Fail-closed-Reihenfolge."""
    schritte = schritte or {}

    # (1) Ein roter Maschinen-Schritt ist nie ein Inhaltsbefund.
    kaputt = [name for name in SCHRITT_FELDER
              if str(schritte.get(name) or "").strip() == "failure"]
    if kaputt:
        return WERKZEUG, ("Maschinen-Schritt rot: " + ", ".join(kaputt)
                          + " – Ablauf-/Werkzeugfehler, kein Bestandsbefund.")

    hin, nach = _exit(scorecard_exit), _exit(scorecard_rollback_exit)

    # (2) Ohne Exit-Vermerk wurde nicht gemessen – nicht messen ist nicht grün.
    if hin is None and nach is None:
        return WERKZEUG, ("Kein Exit-Vermerk der Messung im Lauf – ohne Messung "
                          "keine Aussage (fail-closed).")

    # (3) Exit 2 ist per Vertrag der Werkzeugfehler.
    for name, wert in (("Hinmessung", hin), ("Nachmessung", nach)):
        if wert == 2:
            return WERKZEUG, (f"{name} meldet Exit 2 (Werkzeugfehler) – "
                              "fail-closed, Log prüfen.")

    # (4) Ohne lesbares Siegel gibt es nichts zu beurteilen.
    try:
        state = json.loads(Path(state_pfad).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return WERKZEUG, f"Siegel nicht lesbar ({exc}) – ohne Siegel keine Aussage."
    if not isinstance(state, dict):
        return WERKZEUG, "Siegel hat kein Wörterbuch-Schema – fail-closed."

    # (5) Ein verzeichneter Werkzeugfehler schlägt jede Inhaltsdeutung.
    fehler = state.get("tool_fehler")
    if fehler:
        anzahl = len(fehler) if hasattr(fehler, "__len__") else 1
        return WERKZEUG, f"Das Siegel verzeichnet {anzahl} Werkzeugfehler."

    # (6) Ein altes Siegel beweist nichts über diesen Lauf (Lehre aus #815).
    if frisch_ab:
        erzeugt = str(state.get("generated_at") or "")
        if not erzeugt or erzeugt < str(frisch_ab):
            return WERKZEUG, (f"Siegel vom {erzeugt or '?'} ist älter als der Lauf "
                              f"({frisch_ab}) – eine alte Messung beweist nichts.")

    # (7) Exit 1 heißt: der Bestand trägt blockierende Funde.
    if hin == 1 or nach == 1:
        blockiert, gesamt = blockierte_artikel(state)
        if blockiert == 0:
            return WERKZEUG, ("Die Messung meldet Exit 1, das Siegel nennt aber "
                              "keinen blockierten Artikel – Widerspruch, fail-closed.")
        return BESTAND, (f"{blockiert} von {gesamt} Artikeln blockiert; kein "
                         "Werkzeugfehler, kein unentscheidbarer Befund. Report, "
                         "Siegel und Ticket sind geschrieben.")

    # (8) Alles andere ist grün – oder unbekannt, und dann rot.
    if hin == 0 or nach == 0:
        return GRUEN, "Die Messung ist grün (Exit 0)."
    return WERKZEUG, (f"Unbekannte Messlage (Exit {scorecard_exit!r}/"
                      f"{scorecard_rollback_exit!r}) – fail-closed.")


def erklaerung(klasse: str, grund: str) -> str:
    """Menschenlesbarer Text für die Schritt-Zusammenfassung."""
    kopf = {"bestand-blockiert": "Bestand blockiert – kein Werkzeugfehler",
            "werkzeugfehler": "Werkzeug-/Ablauffehler",
            "gruen": "grün"}.get(klasse, klasse)
    zeilen = [f"**Urteil Release-Scorecard: {kopf}**", "", f"- {grund}", ""]
    if klasse == BESTAND:
        zeilen += [
            "- **Kein Alarm an Menschen.** Ein blockierter Bestand ist ein "
            "Zustand, keine Aufgabe: `RELEASE-SCORECARD.md` ist der Stand, "
            "`BEFUND-AKTE.md` die Arbeitsliste, `scripts/f4_autopilot.py` "
            "schließt die Fachbefunde nach festen Regeln.",
            "- Ein generischer Zustell-Alarm für dieselbe Messung wäre doppelte "
            "Buchführung (C14) – der Kanal dieser Wache ist ihr eigenes Ticket "
            "(`wache-id: release-scorecard`), das bei Grün schließt.",
            "- Der **Deploy** ist davon unberührt: `deploy.yml` fährt die "
            "Scorecard weiter hart und fail-closed über die Live-Kandidaten.",
        ]
    elif klasse == WERKZEUG:
        zeilen += [
            "- **Das ist ein echter Fehler.** Exit 2 = Werkzeugfehler, ein "
            "unlesbares oder altes Siegel und rote Maschinen-Schritte sind "
            "nie ein Inhaltsbefund.",
            "- Log des roten Schritts prüfen; Report und Siegel liegen als "
            "Artefakt am Lauf.",
        ]
    return "\n".join(zeilen)


def selftest() -> int:
    """Die Gegenproben des Vorgangs WF-AFEB – inklusive des Fehlalarms."""
    import tempfile  # noqa: PLC0415

    def siegel(blockiert: int = 1, werkzeugfehler=None, erzeugt="2026-12-27T05:20:00Z"):
        artikel = {}
        for i in range(blockiert):
            artikel[f"a{i}"] = {"urteil": "blockiert",
                                "dimensionen": {"faktenalter": "blockiert"}}
        artikel["gut"] = {"urteil": "freigabe-reif",
                          "dimensionen": {"faktenalter": "bestanden"}}
        return {"generated_at": erzeugt, "tool_fehler": werkzeugfehler or {},
                "artikel": artikel}

    with tempfile.TemporaryDirectory() as tmp:
        pfad = Path(tmp) / "state.json"

        def schreib(daten):
            pfad.write_text(json.dumps(daten), encoding="utf-8")
            return pfad

        frisch = "2026-12-27T05:07:00Z"
        schritte_ok = dict.fromkeys(SCHRITT_FELDER, "success")

        # (a) DER FEHLALARM: Exit 1, blockierter Bestand, Maschine gesund.
        #     Genau dieser Fall hat einen Monat lang Alarm geschlagen.
        klasse, grund = urteil(
            state_pfad=schreib(siegel(blockiert=57)), scorecard_exit=1,
            scorecard_rollback_exit=None,
            schritte={**schritte_ok, "bestaetigung": "skipped"}, frisch_ab=frisch)
        assert klasse == BESTAND, (klasse, grund)
        assert "57 von 58" in grund, grund

        # (b) Werkzeugfehler im Siegel schlägt die Inhaltsdeutung.
        klasse, _ = urteil(state_pfad=schreib(siegel(werkzeugfehler={"x": "boom"})),
                           scorecard_exit=1, schritte=schritte_ok, frisch_ab=frisch)
        assert klasse == WERKZEUG, klasse

        # (c) Exit 2 = Werkzeugfehler (der Vertrag der Engine).
        klasse, _ = urteil(state_pfad=schreib(siegel()), scorecard_exit=2,
                           schritte=schritte_ok, frisch_ab=frisch)
        assert klasse == WERKZEUG, klasse

        # (d) Ein roter Maschinen-Schritt ist nie ein Inhaltsbefund.
        for name in SCHRITT_FELDER:
            klasse, _ = urteil(state_pfad=schreib(siegel()), scorecard_exit=1,
                               schritte={**schritte_ok, name: "failure"},
                               frisch_ab=frisch)
            assert klasse == WERKZEUG, (name, klasse)

        # (e) Altes Siegel beweist nichts über diesen Lauf.
        klasse, _ = urteil(state_pfad=schreib(siegel(erzeugt="2026-12-26T05:20:00Z")),
                           scorecard_exit=1, schritte=schritte_ok, frisch_ab=frisch)
        assert klasse == WERKZEUG, klasse

        # (f) Unlesbares/fehlendes Siegel → fail-closed, nie grün.
        klasse, _ = urteil(state_pfad=Path(tmp) / "fehlt.json", scorecard_exit=1,
                           schritte=schritte_ok)
        assert klasse == WERKZEUG, klasse
        (Path(tmp) / "kaputt.json").write_text("{", encoding="utf-8")
        klasse, _ = urteil(state_pfad=Path(tmp) / "kaputt.json", scorecard_exit=1,
                           schritte=schritte_ok)
        assert klasse == WERKZEUG, klasse

        # (g) Ohne Messung keine Aussage: ein übersprungener Durchreicher
        #     (kein Exit-Vermerk) darf nicht als Entwarnung gelten.
        klasse, _ = urteil(state_pfad=schreib(siegel()), scorecard_exit=None,
                           schritte=schritte_ok)
        assert klasse == WERKZEUG, klasse

        # (h) Widerspruch: Exit 1, aber kein blockierter Artikel im Siegel.
        klasse, _ = urteil(state_pfad=schreib(siegel(blockiert=0)),
                           scorecard_exit=1, schritte=schritte_ok, frisch_ab=frisch)
        assert klasse == WERKZEUG, klasse

        # (i) Grün bleibt grün.
        klasse, _ = urteil(state_pfad=schreib(siegel(blockiert=0)),
                           scorecard_exit=0, schritte=schritte_ok, frisch_ab=frisch)
        assert klasse == GRUEN, klasse

        # (j) Die Erklärung nennt Zahl, Kanal und den unberührten Deploy.
        text = erklaerung(BESTAND, "57 von 96 Artikeln blockiert.")
        assert "RELEASE-SCORECARD.md" in text and "BEFUND-AKTE.md" in text
        assert "deploy.yml" in text and "C14" in text

    # (k) Der Workflow benutzt dieses Urteil und reicht den Exit-Vermerk durch.
    #     Ohne `exit`-Output wäre die Klasse nicht bestimmbar – dann bliebe nur
    #     „rot“, also genau der Fehlalarm.
    wf = (ROOT / ".github" / "workflows" / "release-scorecard.yml").read_text(encoding="utf-8")
    assert "scorecard_lauf_urteil.py" in wf, "Workflow nutzt das Urteil nicht"
    assert 'echo "exit=$CODE" >> "$GITHUB_OUTPUT"' in wf, "Exit-Vermerk fehlt"

    print("✅ scorecard_lauf_urteil.py: Selbsttest bestanden "
          "(Fehlalarm WF-AFEB, Werkzeugfehler, altes Siegel, Fail-closed).")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--state", default=str(STATE))
    parser.add_argument("--scorecard-exit", default=None)
    parser.add_argument("--scorecard-rollback-exit", default=None)
    for name in SCHRITT_FELDER:
        parser.add_argument(f"--{name}", default=None)
    parser.add_argument("--frisch-ab", default=None)
    parser.add_argument("--klasse", action="store_true",
                        help="nur die Klasse ausgeben (maschinenlesbar)")
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args(argv)
    if args.selftest:
        return selftest()

    schritte = {name: getattr(args, name.replace("-", "_")) for name in SCHRITT_FELDER}
    try:
        klasse, grund = urteil(state_pfad=args.state,
                               scorecard_exit=args.scorecard_exit,
                               scorecard_rollback_exit=args.scorecard_rollback_exit,
                               schritte=schritte, frisch_ab=args.frisch_ab)
    except Exception as exc:  # noqa: BLE001 – nie grün auf einem Werkzeugfehler
        print(f"❌ Urteil nicht möglich: {exc}", file=sys.stderr)
        return 2
    if args.klasse:
        print(klasse)
    else:
        print(erklaerung(klasse, grund))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
