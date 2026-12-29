#!/usr/bin/env python3
# ============================================================
#  REVIEW-STACK-WACHE – die Prüf-Schicht bewacht sich selbst
#  ------------------------------------------------------------
#  ANLASS (29.12.2026): Zwei Konfigurationsdateien tragen ab heute den
#  Betrieb – `.coderabbit.yaml` (KI-Review) und `sonar-project.properties`
#  (Qualitäts-Gate). Beide sind reine Textdateien, die niemand liest.
#
#  Das ist genau die Sorte stiller Entscheidung, die dieses Repo sonst
#  überall bewacht:
#    · `profile: assertive`  → 30 Kommentare je PR → der Bot wird nach
#      drei Wochen ignoriert und ist dann teurer als keiner.
#    · `request_changes_workflow: true` → ein LLM blockiert den
#      Deploy-Pfad, den CodeQL und die Deploy-Kette verantworten (D10).
#    · ein entfernter `data/**`-Filter → der Reviewer urteilt über
#      1.000 Zustandsdateien, für die es eigene Instanzen gibt.
#    · `pruefung_faellig` überschritten → die Kostenannahme ist gealtert,
#      ohne dass es jemand merkt.
#
#  Keine dieser Änderungen fällt in einem Test auf. Sie fallen nur hier auf.
#
#  DIE ENTSCHEIDUNG STEHT NICHT HIER, SONDERN IN `data/review_stack.yaml`.
#  Diese Wache ist der Vollzugsbeamte: sie vergleicht SSOT und
#  Konfiguration und nennt Regel, Datei und Grund. Wer die Entscheidung
#  ändert, ändert die SSOT – nicht die Wache.
#
#  REGELN (jede mit Grund, nicht mit Geschmack):
#    R1  SSOT lesbar, Pflichtfelder vollständig, Akte existiert
#    R2  Jedes beschlossene Werkzeug hat seine Konfigurationsdatei
#    R3  Die Konfigurationsdateien sind gültiges YAML/Properties
#    R4  Reviewersprache ist Deutsch (de*)
#    R5  Der Bot hat KEINE Merge-Autorität (request_changes_workflow: false)
#    R6  Profil ist quiet oder chill – nicht assertive
#    R7  Höchstens 2 geprüfte Pushes je Pull Request
#    R8  CodeRabbit filtert content/, data/, .claude/ aus
#    R9  Sonar schließt content/, data/, .claude/ aus
#    R10 Kein Coverage-Verweis ohne Erzeuger (D9 im Kleinen)
#    R11 Prüffrist nicht überschritten (30 Tage vorher gelb)
#    R12 Kostenannahme: bei privatem Repo ist der Free-Tier gebrochen
#
#  GRENZE: Die Wache prüft Form und Übereinstimmung, nicht Wirkung. Ob
#  CodeRabbit gute Befunde schreibt, misst sie nicht – das kann sie nicht.
#  Sie verhindert nur, dass die Entscheidung unbemerkt zu etwas anderem wird.
#
#  Nutzung:
#    python3 scripts/review_stack_wache.py                  # Bericht + Exit
#    python3 scripts/review_stack_wache.py --check           # CI: nur Befunde
#    python3 scripts/review_stack_wache.py --json            # Maschinenausgabe
#    python3 scripts/review_stack_wache.py --heute 2027-07-01   # Fristprobe
#    python3 scripts/review_stack_wache.py --repo-privat      # Kostenprobe
#    python3 scripts/review_stack_wache.py --selftest         # 6 Sabotage-Proben
#
#  Exit: 0 = grün oder gelb (gelb mit Warnung) · 1 = roter Befund ·
#        2 = Werkzeugfehler (Selbsttest rot, SSOT unlesbar) – blockiert
#        nach D10 nie die Live-Site.
# ============================================================
from __future__ import annotations

import argparse
import datetime
import json
import os
import sys

BLOG_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SSOT_PFAD = os.path.join("data", "review_stack.yaml")
PFLICHTFELDER = ("entschieden_am", "pruefung_faellig", "akte", "kosten_modell",
                 "repo_oeffentlich", "werkzeuge", "grenzen", "filter_pflicht")
PROFILE_ERLAUBT = {"quiet", "chill"}
WARNFRIST_TAGE = 30

# Ein Befund ist ein Satz mit Adresse, keine Zahl. (regel, schwere, text)
# schwere: "rot" = Befund (Exit 1) · "gelb" = Warnung (Exit 0)


def _yaml():
    """PyYAML ist CI-Abhängigkeit (requirements-ci.in, pyyaml==6.0.4)."""
    import yaml  # noqa: PLC0415 – fail-closed: fehlt es, ist der Lauf Exit 2
    return yaml


def lies_properties(pfad: str) -> dict[str, str]:
    """Liest eine Java-Properties-Datei (Kommentare, Leerzeilen, Fortsetzung)."""
    werte: dict[str, str] = {}
    if not os.path.exists(pfad):
        return werte
    puffer = ""
    with open(pfad, encoding="utf-8", errors="ignore") as fh:
        for roh in fh:
            zeile = roh.rstrip("\n")
            if not puffer and (not zeile.strip() or zeile.lstrip().startswith(("#", "!"))):
                continue
            if zeile.rstrip().endswith("\\"):
                puffer += zeile.rstrip()[:-1]
                continue
            zeile = puffer + zeile
            puffer = ""
            if "=" not in zeile:
                continue
            schluessel, wert = zeile.split("=", 1)
            werte[schluessel.strip()] = wert.strip()
    return werte


def _pflicht_filter_deckt(filter_liste: list[str], pflicht: str) -> bool:
    """Steht zu `pflicht` eine Negation (`!pfad/**`) in den path_filters?"""
    for eintrag in filter_liste:
        text = str(eintrag).strip()
        if not text.startswith("!"):
            continue
        rest = text[1:].lstrip("/")
        if rest.startswith(pflicht) and ("*" in rest or rest.rstrip("/") == pflicht):
            return True
    return False


def _exclusion_deckt(exclusions: str, pflicht: str) -> bool:
    for teil in exclusions.split(","):
        if teil.strip().lstrip("/").startswith(pflicht):
            return True
    return False


def pruefe(root: str = BLOG_DIR, heute: datetime.date | None = None,
          repo_privat: bool | None = None) -> list[tuple[str, str, str]]:
    """Vergleicht SSOT und Konfiguration. Reine Leseoperation, kein Netz."""
    heute = heute or datetime.date.today()
    befunde: list[tuple[str, str, str]] = []
    yaml = _yaml()

    # --- R1: SSOT -------------------------------------------------------
    ssot_pfad = os.path.join(root, SSOT_PFAD)
    if not os.path.exists(ssot_pfad):
        return [("R1", "rot", f"{SSOT_PFAD} fehlt – ohne SSOT ist keine Entscheidung "
                              "durchsetzbar (siehe ENTSCHEIDUNG-REVIEW-STACK-2026-12-29.md).")]
    try:
        with open(ssot_pfad, encoding="utf-8") as fh:
            ssot = yaml.safe_load(fh)
    except Exception as exc:  # noqa: BLE001 – fail-closed mit Klartext
        return [("R1", "rot", f"{SSOT_PFAD} ist kein gültiges YAML: {exc}")]
    if not isinstance(ssot, dict):
        return [("R1", "rot", f"{SSOT_PFAD} enthält kein Mapping.")]

    fehlend = [f for f in PFLICHTFELDER if f not in ssot]
    if fehlend:
        befunde.append(("R1", "rot", f"{SSOT_PFAD} ohne Pflichtfeld(er): {', '.join(fehlend)}."))

    akte = str(ssot.get("akte", ""))
    if akte and not os.path.exists(os.path.join(root, akte)):
        befunde.append(("R1", "rot", f"SSOT nennt Akte `{akte}` – die Datei fehlt. "
                                     "Eine Entscheidung ohne Aktenschluss ist ein Gerücht."))

    # --- R2: jede beschlossene Datei existiert --------------------------
    werkzeuge = ssot.get("werkzeuge") or []
    if not isinstance(werkzeuge, list) or not werkzeuge:
        befunde.append(("R2", "rot", "SSOT nennt kein Werkzeug (feld `werkzeuge`)."))
        werkzeuge = []
    for werkzeug in werkzeuge:
        if not isinstance(werkzeug, dict):
            continue
        name = werkzeug.get("name", "?")
        config = str(werkzeug.get("config", ""))
        if not config:
            befunde.append(("R2", "rot", f"Werkzeug `{name}` nennt keine Konfigurationsdatei."))
        elif not os.path.exists(os.path.join(root, config)):
            befunde.append(("R2", "rot", f"Werkzeug `{name}`: `{config}` fehlt. "
                                         "Beschlossen, aber wirkungslos."))

    # --- R3–R8: CodeRabbit ---------------------------------------------
    cr_pfad = os.path.join(root, ".coderabbit.yaml")
    cr: dict = {}
    if os.path.exists(cr_pfad):
        try:
            with open(cr_pfad, encoding="utf-8") as fh:
                cr = yaml.safe_load(fh) or {}
            if not isinstance(cr, dict):
                befunde.append(("R3", "rot", ".coderabbit.yaml enthält kein Mapping."))
                cr = {}
        except Exception as exc:  # noqa: BLE001
            befunde.append(("R3", "rot", f".coderabbit.yaml ist kein gültiges YAML ({exc}) – "
                                         "der Dienst fällt still auf Standardwerte zurück."))
            cr = {}

    reviews = cr.get("reviews") if isinstance(cr.get("reviews"), dict) else {}
    auto = reviews.get("auto_review") if isinstance(reviews.get("auto_review"), dict) else {}

    # R4 – Reviewersprache: das Repo ist deutsch, die Akte ist deutsch.
    sprache = str(cr.get("language", "")).strip()
    if cr and not sprache.lower().startswith("de"):
        befunde.append(("R4", "rot", f"Reviewersprache ist `{sprache or 'unset'}` statt `de-DE` "
                                     "(CLAUDE.md: Deutsch, datierte Namen, eigene Stimme)."))

    # R5 – keine Merge-Autorität für ein LLM.
    if reviews.get("request_changes_workflow") is not False:
        befunde.append(("R5", "rot", "`reviews.request_changes_workflow` ist nicht `false` – "
                                     "damit könnte ein Fehlalarm den Deploy-Pfad blockieren, "
                                     "den CodeQL und die Deploy-Kette verantworten (D10)."))

    # R6 – Profil: Rauschen ist die eigentliche Kostenposition.
    profil = str(reviews.get("profile", "")).strip()
    if profil not in PROFILE_ERLAUBT:
        befunde.append(("R6", "rot", f"`reviews.profile` ist `{profil or 'unset'}` – erlaubt sind "
                                     f"{', '.join(sorted(PROFILE_ERLAUBT))}. Ein Reviewer mit 30 "
                                     "Funden je PR wird nach drei Wochen ignoriert."))

    # R7 – Aufmerksamkeitsbudget je Pull Request.
    pause = auto.get("auto_pause_after_reviewed_commits")
    budget = (ssot.get("grenzen") or {}).get("max_push_reviews", 2)
    if not isinstance(pause, int):
        befunde.append(("R7", "rot", "`reviews.auto_review.auto_pause_after_reviewed_commits` "
                                     "fehlt – ohne Deckel kommentiert der Bot jeden Tippfehler-Commit."))
    elif pause > int(budget):
        befunde.append(("R7", "rot", f"`auto_pause_after_reviewed_commits: {pause}` überschreitet "
                                     f"das beschlossene Budget von {budget} (SSOT `max_push_reviews`)."))

    # R8 – Pflichtfilter: kein Urteil über Redaktion, Zustand, Fremdcode.
    filters = reviews.get("path_filters") or []
    if not isinstance(filters, list):
        filters = []
    for pflicht in ssot.get("filter_pflicht") or []:
        if not _pflicht_filter_deckt(filters, str(pflicht)):
            befunde.append(("R8", "rot", f"CodeRabbit filtert `{pflicht}` nicht aus – dort stehen "
                                         "fremde Instanzen (Redaktion, Zustand, vendored Skills)."))

    # --- R9–R10: Sonar --------------------------------------------------
    sonar = lies_properties(os.path.join(root, "sonar-project.properties"))
    if not sonar:
        befunde.append(("R9", "rot", "`sonar-project.properties` fehlt oder ist leer – "
                                     "das Qualitäts-Gate hat dann keine Adresse."))
    else:
        exclusions = sonar.get("sonar.exclusions", "")
        for pflicht in ssot.get("filter_pflicht") or []:
            if not _exclusion_deckt(exclusions, str(pflicht)):
                befunde.append(("R9", "rot", f"Sonar schließt `{pflicht}` nicht aus – die "
                                             "Technical-Debt-Zahl würde Fremdcode mitzählen."))

        # R10 – D9 im Kleinen: kein Verweis auf einen Bericht ohne Erzeuger.
        cov = sonar.get("sonar.python.coverage.reportPaths", "")
        if cov:
            pfade = [p.strip() for p in cov.split(",") if p.strip()]
            fehlt = [p for p in pfade if not os.path.exists(os.path.join(root, p))]
            if fehlt:
                befunden = ", ".join(fehlt)
                befunde.append(("R10", "rot", f"Coverage-Verweis auf `{befunden}`, aber kein "
                                              "Bericht vorhanden. D9: kein Schritt ohne lebenden "
                                              "Erzeuger – erst `pytest --cov`, dann verweisen."))

    # --- R11: Prüffrist -------------------------------------------------
    try:
        faellig = datetime.date.fromisoformat(str(ssot.get("pruefung_faellig", "")))
    except ValueError:
        befunde.append(("R11", "rot", f"`pruefung_faellig` ist kein Datum "
                                      f"(`{ssot.get('pruefung_faellig')}`)."))
    else:
        rest = (faellig - heute).days
        if rest < 0:
            befunde.append(("R11", "rot", f"Prüffrist überschritten ({faellig} war vor "
                                          f"{-rest} Tagen). Entscheidung neu treffen oder in "
                                          f"{SSOT_PFAD} bewusst verlängern."))
        elif rest <= WARNFRIST_TAGE:
            befunde.append(("R11", "gelb", f"Prüffrist naht: {faellig} in {rest} Tagen."))

    # --- R12: Kostenannahme ---------------------------------------------
    erklaert = ssot.get("repo_oeffentlich")
    if repo_privat is True:
        befunde.append(("R12", "rot", "Das Repository ist PRIVAT – die Kostenannahme "
                                      "`oss-gratis` ist damit gebrochen. CodeRabbit berechnet "
                                      "ab 1 USD/Review, SonarQube Cloud ab 34 USD/Monat. "
                                      "Entscheidung neu treffen, nicht übersehen."))
    elif repo_privat is None:
        befunde.append(("R12", "gelb", "Kostenannahme ungeprüft (kein --repo-oeffentlich/"
                                       "--repo-privat übergeben). In CI prüft der Workflow "
                                       "die Sichtbarkeit gegen die Plattform."))
    elif erklaert is not True:
        befunde.append(("R12", "rot", "SSOT sagt `repo_oeffentlich: false`, die Probe sagt "
                                      "öffentlich – eine der beiden Quellen ist falsch."))

    return befunde


def formatiere(befunde, breite: str = "") -> str:
    if not befunde:
        return f"{breite}✅ Review-Stack grün: SSOT und Konfiguration stimmen überein."
    zeilen = [f"{breite}🛑 REVIEW-STACK – {len(befunde)} Befund(e)"
              if any(s == "rot" for _, s, _ in befunde)
              else f"{breite}⚠️  REVIEW-STACK – {len(befunde)} Warnung(en)"]
    for regel, schwere, text in befunde:
        zeichen = "❌" if schwere == "rot" else "⚠️ "
        zeilen.append(f"{breite}  {zeichen} {regel}: {text}")
    return "\n".join(zeilen)


# ------------------------------------------------------------------
#  Selbsttest (D4, D6): sechs Sabotage-Proben, eine Gegenprobe
# ------------------------------------------------------------------
GUELTIGE_SSOT = """\
entschieden_am: 2026-12-29
pruefung_faellig: 2027-06-30
akte: AKTE.md
kosten_modell: oss-gratis
repo_oeffentlich: true
filter_pflicht: [content/, data/, .claude/]
grenzen: {bot_hat_merge_autoritaet: false, max_push_reviews: 2}
werkzeuge:
  - {name: CodeRabbit, rolle: pr-review, config: .coderabbit.yaml}
  - {name: Sonar, rolle: qualitaets-gate, config: sonar-project.properties}
"""

GUELTIGE_CR = """\
language: "de-DE"
reviews:
  profile: "quiet"
  request_changes_workflow: false
  auto_review:
    auto_pause_after_reviewed_commits: 2
  path_filters:
    - "!content/**"
    - "!data/**"
    - "!.claude/**"
"""

GUELTIGE_SONAR = """\
sonar.projectKey=beispiel
sonar.exclusions=data/**,content/**,.claude/**
"""


def _baue(root: str, ssot: str = GUELTIGE_SSOT, cr: str = GUELTIGE_CR,
          sonar: str = GUELTIGE_SONAR) -> None:
    with open(os.path.join(root, "data", "review_stack.yaml"), "w", encoding="utf-8") as fh:
        fh.write(ssot)
    with open(os.path.join(root, ".coderabbit.yaml"), "w", encoding="utf-8") as fh:
        fh.write(cr)
    with open(os.path.join(root, "sonar-project.properties"), "w", encoding="utf-8") as fh:
        fh.write(sonar)
    with open(os.path.join(root, "AKTE.md"), "w", encoding="utf-8") as fh:
        fh.write("# Akte\n")


def _regeln(befunde) -> set[str]:
    return {regel for regel, _schwere, _text in befunde}


def selftest() -> int:
    import tempfile

    heute = datetime.date(2026, 12, 29)
    faelle: list[tuple[str, dict, set[str]]] = [
        # (Name, Ersetzungen, Regel(n), die feuern MÜSSEN)
        ("Profil assertive (Rauschen)", {"cr": GUELTIGE_CR.replace('"quiet"', '"assertive"')}, {"R6"}),
        ("Merge-Autorität für den Bot", {"cr": GUELTIGE_CR.replace(
            "request_changes_workflow: false", "request_changes_workflow: true")}, {"R5"}),
        ("data/-Filter entfernt", {"cr": GUELTIGE_CR.replace('    - "!data/**"\n', "")}, {"R8"}),
        ("Push-Budget aufgeweicht", {"cr": GUELTIGE_CR.replace(
            "auto_pause_after_reviewed_commits: 2", "auto_pause_after_reviewed_commits: 9")}, {"R7"}),
        ("Prüffrist überschritten", {"ssot": GUELTIGE_SSOT.replace(
            "pruefung_faellig: 2027-06-30", "pruefung_faellig: 2026-12-01")}, {"R11"}),
        ("Coverage ohne Erzeuger (D9)", {"sonar": GUELTIGE_SONAR
            + "sonar.python.coverage.reportPaths=coverage.xml\n"}, {"R10"}),
    ]

    fehler: list[str] = []
    with tempfile.TemporaryDirectory() as tmp:
        os.makedirs(os.path.join(tmp, "data"), exist_ok=True)

        # Gegenprobe: der gültige Bestand muss grün sein.
        _baue(tmp)
        grundbefunde = pruefe(tmp, heute=heute, repo_privat=False)
        if grundbefunde:
            fehler.append("Gegenprobe rot – gültiger Bestand meldet: "
                          + "; ".join(f"{r}: {t}" for r, _s, t in grundbefunde))

        # Sabotage-Proben
        for name, ersetzung, erwartet in faelle:
            _baue(tmp, **ersetzung)
            befunde = pruefe(tmp, heute=heute, repo_privat=False)
            gefeuert = _regeln(befunde)
            nicht_da = erwartet - gefeuert
            if nicht_da:
                fehler.append(f"{name}: Regel(n) {', '.join(sorted(nicht_da))} feuerte nicht.")

        # Kostenprobe: privates Repository muss R12 rot machen.
        _baue(tmp)
        befunde = pruefe(tmp, heute=heute, repo_privat=True)
        if "R12" not in _regeln(befunde):
            fehler.append("Privatprobe: R12 feuerte nicht – die Kostenannahme wäre ungeprüft.")
        # … und ohne Angabe nur gelb, nie still.
        befunde = pruefe(tmp, heute=heute, repo_privat=None)
        if not any(r == "R12" and s == "gelb" for r, s, _t in befunde):
            fehler.append("Ungeprüfte Kostenannahme muss gelb melden, nicht still sein.")

    if fehler:
        print("🛑 Selbsttest FEHLGESCHLAGEN:")
        for zeile in fehler:
            print(f"   · {zeile}")
        return 2
    print(f"✅ Selbsttest grün: 1 Gegenprobe · {len(faelle)} Sabotage-Proben · 2 Kostenproben")
    return 0


def main(argv: list[str] | None = None) -> int:
    zerleger = argparse.ArgumentParser(
        description="Vergleicht data/review_stack.yaml mit den Konfigurationsdateien "
                    "des Review-Stacks (.coderabbit.yaml, sonar-project.properties).")
    zerleger.add_argument("--check", action="store_true", help="CI-Modus: nur Befunde")
    zerleger.add_argument("--json", action="store_true", help="Maschinenausgabe")
    zerleger.add_argument("--heute", help="Datum für die Fristprobe (JJJJ-MM-TT)")
    zerleger.add_argument("--repo-privat", dest="repo_privat", action="store_true",
                          help="Repository ist privat → Kostenannahme gebrochen (R12 rot)")
    zerleger.add_argument("--repo-oeffentlich", dest="repo_oeffentlich", action="store_true",
                          help="Repository ist öffentlich (von CI gegen die Plattform geprüft)")
    zerleger.add_argument("--selftest", action="store_true", help="sechs Sabotage-Proben")
    args = zerleger.parse_args(argv)

    if args.selftest:
        return selftest()

    heute = None
    if args.heute:
        try:
            heute = datetime.date.fromisoformat(args.heute)
        except ValueError:
            print(f"🛑 --heute erwartet JJJJ-MM-TT, bekam `{args.heute}`.")
            return 2

    repo_privat = None
    if args.repo_privat:
        repo_privat = True
    elif args.repo_oeffentlich:
        repo_privat = False

    try:
        befunde = pruefe(BLOG_DIR, heute=heute, repo_privat=repo_privat)
    except Exception as exc:  # noqa: BLE001 – Werkzeugfehler, nie Live-Blockade
        print(f"🛑 Review-Stack-Wache nicht ausführbar: {exc}")
        return 2

    if args.json:
        print(json.dumps([{"regel": r, "schwere": s, "text": t} for r, s, t in befunde],
                         ensure_ascii=False, indent=2))
    elif not (args.check and not befunde):
        print(formatiere(befunde))

    return 1 if any(s == "rot" for _r, s, _t in befunde) else 0


if __name__ == "__main__":
    sys.exit(main())
