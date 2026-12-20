#!/usr/bin/env python3
"""report_hygiene.py – Root-Aufräumen, ohne die CI-Dashboards zu zerstören.

WARUM (12.09.2026, Auftrag „REPORT-Dateien aus dem Repo nehmen"):
Im Root liegen ~70 versionierte `*-REPORT.md` / `*-STATUS.md`. Pauschal aus dem
Git nehmen wäre fatal – es gibt vier völlig verschiedene Sorten, und nur eine
davon ist wirklicher Müll:

  1. ci-dashboard – ein Workflow staged die Datei explizit (`git add …`) oder ein
     Skript / eine Workflow-Zeile liest sie (z. B. governance_contract C7 gegen
     CWV-REPORT.md). Bewusst so gewollt: Frank liest diese Dateien in der
     GitHub-Oberfläche, und ein `git add` auf eine ignorierte, UNVERSIONIERTE
     Datei bricht den Lauf hart ab (siehe frankautoops-report.yml). Bleibt im Root.
  2. doku         – von README/docs referenziert (z. B. VORLESEN-HIGHEND-REPORT.md).
     Steht falsch im Root, hängt aber an Referenzen: Verschieben ist opt-in
     (`--move-doku`), weil Links aus Issues auf die Root-Pfade zeigen können.
  3. maschinen-muell – ein Skript/Workflow SCHREIBT die Datei, aber niemand liest
     oder staged sie: reproduzierbarer Nebenbefund, im Repo nur History-Churn.
     Seit 02.12.2026 wird sie ebenfalls nach `docs/archiv/` VERSCHOBEN statt
     nur ent-versioniert. Grund: `git rm --cached` lässt die Datei auf der
     Platte liegen, und der tägliche `git add -A` (blog-health-daily) nimmt
     eine noch nicht ignorierte Datei beim nächsten Lauf wieder auf – der
     Churn, den man gerade beseitigt hatte, kehrt zurück. Ein Archiv-Umzug ist
     dagegen dauerhaft und verliert keinen Inhalt.
  4. verwaist     – kein Schreiber, kein Leser, keine Referenz: meist ein manuell
     geschriebener Projektbericht → ebenfalls nach `docs/archiv/` (Endstation,
     kein Referenzgeber), Inhalt bleibt erhalten.

`--check` ist die dauerhafte Regel: maschinen-muell und verwaiste Berichte im Root
sind ein Fehler. Damit sammelt sich nichts wieder an, und die erlaubten Sorten
(Dashboard, referenzierte Doku) bleiben unangetastet.

SPERRE (dokumentierter Unfall vom 12.09.2026, damit er nie wieder passiert): Der
erste Entwurf löste Klassen gegen das Temp-Verzeichnis auf, ließ aber `_git()` und
die Workflow-/Skript-Korpora auf dem Modul-Root laufen – der Selbsttest
ent-versionierte daraufhin 68 echte Dateien und verschob eine per `git mv`. Seitdem
wird `root` durch JEDE Hilfsfunktion durchgereicht, und jede schreibende
Git-Operation ist an die Worktree-Sperre gebunden: sie erlaubt Schreiben nur, wenn
`git rev-parse --show-toplevel` exakt das übergebene root ist.

Nutzung:
    python3 scripts/report_hygiene.py                       # Klassifikation
    python3 scripts/report_hygiene.py --check               # CI-Modus (Exit 1)
    python3 scripts/report_hygiene.py --apply               # Müll + Verwaistes ins Archiv
    python3 scripts/report_hygiene.py --apply --dry-run     # zeigen, nicht tun
    python3 scripts/report_hygiene.py --apply --move-doku   # + referenzierte Doku
    python3 scripts/report_hygiene.py --selftest

Exit: 0 = Ordnung · 1 = Funde (--check) · 2 = Ausführungsfehler/Sperre
"""
from __future__ import annotations

import argparse
import glob
import os
import re
import subprocess
import sys

BLOG_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Ablage für abgeschlossene Berichte. Bewusst ein eigener Ort: `docs/` selbst
# zählt als lebender Referenzgeber (markdown_files), das Archiv ausdrücklich
# nicht – sonst würden sich archivierte Berichte gegenseitig am Leben halten.
ARCHIV_DIR = os.path.join("docs", "archiv")
# Altname für `--move-doku` (referenzierte Doku wandert weiter nach docs/).
DOCS_DIR = "docs"
ROOT_REPORT_RE = re.compile(r"^[^/]+-(?:REPORT|STATUS)\.md$")
# DATIERTE PROJEKTBERICHTE (02.12.2026, Aufräumung): Bis hierher kannte die Wache
# NUR `*-REPORT.md` / `*-STATUS.md`. Die 250+ Wegwerf-Berichte im Root heißen aber
# nach dem Muster `<THEMA>-<VORGANG>-<PREMIUM|HIGHEND>-JJJJ-MM-TT.md` – ein Abschlussbericht je
# Vorgangslauf, den niemand liest und kein Skript je zurückbringt. Genau die lagen
# monatelang als Ballast im Root, ohne dass `--check` sie sah. Der Ausdruck trifft
# bewusst nur das Datums-Suffix; lebende Doku im Root (README, DESIGN, PRODUCT,
# BEFUND-AKTE, Kurz-Radare) trägt kein Datum und bleibt unangetastet.
DATED_REPORT_RE = re.compile(r"^[^/]+-(?:19|20)\d{2}-\d{2}-\d{2}\.md$")
# Dateiname mit Endung, Großbuchstaben-Konvention der Reports; bewusst ohne
# Quote-Klassen drumherum – die umgebenden Zeichen sind im Suchfenster egal.
FILE_LITERAL_RE = re.compile(r"([A-Z][A-Z0-9_\-]{3,}[.](?:md|json|jsonl|csv))")
# Nur echte Schreibsignale. Ein zu weites Muster (z. B. „REPORT" oder „open(")
# würde auch reine Leser als Schreiber melden – und ein als „maschinen-muell"
# fehlklassifizierter von-Hand-geschriebener Bericht würde ent-versioniert, also
# aus dem Repo verschwinden. Lieber zu eng: dann bleibt die Datei liegen.
WRITE_SIGNALS = ("> ", "tee ", "write_text", "--out", "out_path", "f.write",
                 ', "w")', ", 'w')", "mode=\"w\"")
# Lese-Signale. WICHTIG: das blanke Zitat eines Report-Namens ist noch kein Leser –
# derselbe String steht auch im Schreibaufruf. Ohne diese Unterscheidung wären alle
# von den Wachen geschriebenen Reports „gelesen", die Müll-Kategorie leer und die
# --check-Regel taub wäre. Ein Literal mit Schreibsignal in der Nähe zählt als Leser NUR,
# wenn es KEIN Schreibsignal hat.
READ_SIGNALS = ("open(", ".read()", "readFile", "os.path.isfile", "exists",
                "cat ", "test -f", "read_text", "grep")


# ----------------------------------------------------------------------- Git-Zugriff
def git(*args: str, root: str) -> str:
    """Alle Git-Aufrufe hier, mit ausdrücklichem root (kein Modul-Default)."""
    try:
        r = subprocess.run(["git", "-C", root, *args], capture_output=True,
                           text=True, timeout=120)
        return r.stdout
    except (OSError, subprocess.TimeoutExpired):
        return ""


def assert_worktree(root: str) -> str | None:
    """Sperre: schreiben darf nur, wer selbst der Worktree-Root ist."""
    top = git("rev-parse", "--show-toplevel", root=root).strip()
    if not top:
        return f"{root}: kein Git-Worktree gefunden"
    if os.path.realpath(top) != os.path.realpath(root):
        return (f"Sperre: {root} liegt im Worktree von {top} – schreibende "
                "Git-Befehle würden das Eltern-Repo ändern")
    return None


# ------------------------------------------------------------------ Bestandsaufnahme
def tracked_root_reports(root: str) -> list[str]:
    return sorted(f for f in git("ls-files", root=root).splitlines()
                  if ROOT_REPORT_RE.match(f) or DATED_REPORT_RE.match(f))


def _scan_corpus(root: str) -> list[str]:
    files = (sorted(glob.glob(os.path.join(root, "scripts", "*.py")))
             + sorted(glob.glob(os.path.join(root, "scripts", "tests", "*.py")))
             + sorted(glob.glob(os.path.join(root, "scripts", "*.sh")))
             + sorted(glob.glob(os.path.join(root, "scripts", "*.mjs")))
             + sorted(glob.glob(os.path.join(root, ".github", "workflows", "*.yml"))))
    texts = []
    for path in files:
        try:
            texts.append(open(path, encoding="utf-8", errors="ignore").read())
        except OSError:
            continue
    return texts


def workflow_staged(root: str) -> set[str]:
    """Markdown-Dateinamen, die ein Workflow in einem `git add` nennt.

    Mehrzeilige `git add a \\` / `  b` werden zu einem Block zusammengezogen:
    die Report-Namen stehen fast immer in den Fortsetzungszeilen, ein
    zeilenweiser Blick würde genau die verlieren.
    """
    blob: list[str] = []
    for text in _scan_corpus(root):
        for m in re.finditer(r"git add([^\n]*(?:\\\n[^\n]*)*)", text):
            blob.append(m.group(1))
    joined = re.sub(r"\\\s*\n\s*", " ", " ".join(blob))
    return {t.strip("`'\"") for t in joined.split()
            if t.strip("`'\"").endswith(".md")}


def script_readers(root: str) -> set[str]:
    """Namen, die ein Skript/Workflow LIEST (nicht bloß erwähnt).

    Ein zitiertes `\"LAYOUT-REPORT.md\"` steht genauso im Schreibaufruf – wer das
    für einen Leser hält, bekommt eine Wache, die niemals Müll meldet. Deshalb:
    Lese-Signal required, Schreib-Signal schließt aus (writers() übernimmt die).
    """
    names: set[str] = set()
    for text in _scan_corpus(root):
        for m in re.finditer(r"""["']([A-Z][A-Z0-9_\-]{3,}\.md)["']""", text):
            window = text[max(0, m.start() - 420):m.end() + 420]
            if any(sig in window for sig in WRITE_SIGNALS):
                continue
            if any(sig in window for sig in READ_SIGNALS):
                names.add(m.group(1))
    return names


def writers(root: str) -> set[str]:
    """Reports, die im Umkreis von 140 Zeichen ein Schreibsignal haben.

    Entscheidend nur für die Frage: wiederkaufbar (darf aus dem Index) oder von
    Hand geschrieben (darf das nicht). Bewusst Klartext-Signale statt Regex-
    Akrobatik – ein gequetschter Escape-Regex in einem Shell-Heredoy ist genau
    die Fehlerklasse, die dieses Skript vermeiden will.
    """
    out: set[str] = set()
    for text in _scan_corpus(root):
        for m in FILE_LITERAL_RE.finditer(text):
            name = m.group(1)
            if not name.endswith(".md"):
                continue
            window = text[max(0, m.start() - 420):m.end() + 420]
            if any(sig in window for sig in WRITE_SIGNALS):
                out.add(name)
    return out


def markdown_files(root: str) -> list[str]:
    """Dokumentation, die als LEBENDER Leser zählt.

    BEWUSST OHNE die Root-Berichte und ohne docs/archiv (02.12.2026): Vorher
    zählten alle `*.md` im Root als Referenzgeber – damit hat sich der
    Report-Friedhof selbst am Leben gehalten (Bericht A verweist auf Bericht B,
    B zurück auf A: beide „referenzierte Doku", keiner wird je aufgeräumt).
    Seit der Aufräumung zählt nur, was tatsächlich gelesen wird: README, die
    gepflegte Doku (docs/, cloudflare/, .claude/, tools/ …) und der Code.
    Das Archiv ist bewusst Endstation, kein Zeuge.
    """
    treffer = []
    for path in glob.glob(os.path.join(root, "**", "*.md"), recursive=True):
        rel = os.path.relpath(path, root).replace(os.sep, "/")
        if "/" not in rel:          # Root-Berichte: nie Referenzgeber
            continue
        if rel.startswith("docs/archiv/"):
            continue
        if rel.startswith(("node_modules/", ".git/", "public/")):
            continue
        treffer.append(path)
    return [os.path.join(root, "README.md")] + sorted(treffer)


def doc_referenced(name: str, root: str) -> list[str]:
    hits = []
    for path in markdown_files(root):
        if os.path.basename(path) == name:
            continue
        try:
            text = open(path, encoding="utf-8", errors="ignore").read()
        except OSError:
            continue
        if name in text:
            hits.append(os.path.relpath(path, root))
    return hits


# ------------------------------------------------------------------------ Klassen
def classify(root: str) -> dict[str, list[tuple[str, str]]]:
    staged = workflow_staged(root)
    read = script_readers(root)
    made = writers(root)
    buckets: dict[str, list[tuple[str, str]]] = {"ci-dashboard": [], "doku": [],
                                                  "maschinen-muell": [], "verwaist": []}
    for name in tracked_root_reports(root):
        why = []
        if name in staged:
            why.append("Workflow staged sie")
        if name in read:
            why.append("Skript/Workflow liest sie")
        if why:
            buckets["ci-dashboard"].append((name, " + ".join(why)))
            continue
        refs = doc_referenced(name, root)
        if refs:
            buckets["doku"].append((name, "referenziert in " + ", ".join(refs[:3])))
            continue
        # Keine Referenz, kein Leser: entweder Nachbefund einer Wache (weg aus dem
        # Index – er wird bei jedem Lauf neu geschrieben) oder ein Handtext
        # (in docs/ – der Inhalt ist sonst verloren).
        if name in made or looks_generated(os.path.join(root, name)):
            buckets["maschinen-muell"].append(
                (name, "generierter Nachbefund, den niemand liest"))
        else:
            buckets["verwaist"].append(
                (name, "kein Schreiber, kein Leser, keine Referenz"))
    return buckets


def check(buckets: dict) -> list[str]:
    """CI-Regel: Dashboard und referenzierte Doku sind erlaubt, der Rest nicht."""
    problems = [f"{n}: {w} → python3 scripts/report_hygiene.py --apply"
                for n, w in buckets["maschinen-muell"]]
    problems += [f"{n}: {w} → gehört in docs/: python3 scripts/report_hygiene.py --apply"
                 for n, w in buckets["verwaist"]]
    return problems


# -------------------------------------------------------------------------- Heilung
def looks_generated(path: str) -> bool:
    """Maschinen-Header erkennen: diese Reports schreiben `**Stand:** … UTC`.

    Warum das entscheidet: ent-versionieren darf nur, was ein Skript jederzeit
    zurückbringt. Die Repo-Konvention trennt das sauber – generierte Reports
    tragen den Zeitstempel-Header, von Hand geschriebene Projektberichte
    (`**Datum:**`, Issue-Schreibweise) nicht. Für die gilt: verschieben statt
    ent-versionieren, sonst wäre der Text weg.
    """
    try:
        head = "".join(open(path, encoding="utf-8", errors="ignore").readlines()[:6])
    except OSError:
        return False
    return bool(re.search(r"\*\*Stand:\*\*|erzeugt|Erzeugt|\bModus:\b|\bReport\b.*\bStand\b", head))


def archive(name: str, root: str) -> bool:
    """Verschiebt einen Root-Bericht nach docs/archiv/ – mit Link-Nachzug.

    Warum Verschieben statt `git rm --cached`: siehe Docstring oben (Klasse 3).
    Der alte Pfad wird in allen lebenden Markdown-Dateien mitgezogen, damit
    kein `](BERICHT.md)` als toter Link zurückbleibt.

    Zielpfad schon belegt (Dauerheilung, 20.12.2026): Früher brach die
    Funktion kommentarlos ab – `--apply` meldete „0 archiviert", der Befund
    kam beim nächsten Lauf zurück und heilte nie. Jetzt:
      · Inhalt identisch → die Root-Kopie ist reine Doppelkopie (Klassiker:
        `git add -A`-Bot holt eine verschobene Datei zurück) → entfernen.
      · Inhalt abweichend → nichts automatisch löschen, aber DEUTLICH
        melden; die Entscheidung gehört einem Menschen.
    """
    ziel_rel = os.path.join(ARCHIV_DIR, name)
    ziel = os.path.join(root, ziel_rel)
    if os.path.exists(ziel):
        try:
            with open(os.path.join(root, name), encoding="utf-8") as q:
                with open(ziel, encoding="utf-8") as z:
                    identisch = q.read() == z.read()
        except OSError:
            return False
        if not identisch:
            print(f"  ⚠ {name}: {ziel_rel} existiert bereits mit ANDEREM "
                  "Inhalt – manuell entscheiden, Quelle bleibt liegen")
            return False
        if not remove_via_git(name, root):
            return False
    else:
        os.makedirs(os.path.join(root, ARCHIV_DIR), exist_ok=True)
        if not move_via_git(name, ziel_rel, root):
            return False
    for path in markdown_files(root):
        try:
            text = open(path, encoding="utf-8").read()
        except (OSError, UnicodeDecodeError):
            continue
        neu = re.sub(r"\]\((?:\.\./)?(?:\./)?" + re.escape(name) + r"\)",
                     "](" + ziel_rel.replace(os.sep, "/") + ")", text)
        if neu != text:
            with open(path, "w", encoding="utf-8") as f:
                f.write(neu)
    return True


def move_via_git(name: str, ziel_rel: str, root: str) -> bool:
    """`git mv`, mit Dateisystem-Fallback (nicht versioniert / git fehlt)."""
    r = subprocess.run(["git", "-C", root, "mv", "--", name, ziel_rel],
                       capture_output=True, text=True, timeout=120)
    if r.returncode == 0:
        return True
    quelle, ziel = os.path.join(root, name), os.path.join(root, ziel_rel)
    try:
        os.replace(quelle, ziel)
        return True
    except OSError:
        return False


def remove_via_git(name: str, root: str) -> bool:
    """`git rm` für eine überflüssige Doppelkopie, Fallback: Datei löschen."""
    r = subprocess.run(["git", "-C", root, "rm", "-q", "--", name],
                       capture_output=True, text=True, timeout=120)
    if r.returncode == 0:
        return True
    try:
        os.remove(os.path.join(root, name))
        return True
    except OSError:
        return False


def apply_fixes(buckets: dict, root: str, move_doku: bool, dry: bool) -> tuple[int, int]:
    """Heilt den Root. Rückgabe: (archiviert, ent-versioniert).

    Zweiter Wert bleibt aus Kompatibilität erhalten (Selbsttest/CI lesen ihn);
    er ist seit 02.12.2026 immer 0, weil auch Maschinen-Müll ins Archiv wandert.
    """
    blocked = assert_worktree(root)
    if blocked:
        print(f"🛑 {blocked}")
        return 0, 0
    archiviert = 0
    todo = list(buckets["verwaist"]) + list(buckets["maschinen-muell"])
    if move_doku:
        todo += list(buckets["doku"])
    elif buckets["doku"]:
        print(f"  ℹ {len(buckets['doku'])} referenzierte Doku-Dateien bleiben im Root "
              "(Verschiebung nur mit --apply --move-doku)")
    for name, _why in todo:
        if dry:
            print(f"  würde archivieren: {name} → {ARCHIV_DIR}/")
            continue
        if archive(name, root):
            print(f"  ✓ nach {ARCHIV_DIR}/ archiviert: {name}")
            archiviert += 1
    return archiviert, 0


# ------------------------------------------------------------------------ Selbsttest
def _selftest() -> int:
    import shutil
    import tempfile

    errs: list[str] = []
    tmp = tempfile.mkdtemp(prefix="report-hygiene-")
    try:
        os.makedirs(os.path.join(tmp, ".github", "workflows"), exist_ok=True)
        os.makedirs(os.path.join(tmp, "scripts"), exist_ok=True)
        os.makedirs(os.path.join(tmp, "docs"), exist_ok=True)
        for name in ("DASH-REPORT.md", "VORLESEN-HIGHEND-REPORT.md",
                     "VERALTET-REPORT.md", "HANDNOTIZ-REPORT.md"):
            with open(os.path.join(tmp, name), "w", encoding="utf-8") as f:
                # Zwei Konventionen, die die Wache unterscheiden muss: generierte
                # Reports schreiben „**Stand:**", von Hand getippte „**Datum:**".
                header = "**Datum:** Test" if name == "HANDNOTIZ-REPORT.md" else "**Stand:** Test"
                f.write(f"# {name}\n\n{header}\n")
        with open(os.path.join(tmp, "docs", "REFERENZ.md"), "w", encoding="utf-8") as f:
            f.write("[Vorlesen-Kurzfassung](VORLESEN-HIGHEND-REPORT.md)\n")
        # Fortsetzungszeile – der Klassiker, den ein zeilenweiser Parser verliert
        with open(os.path.join(tmp, ".github", "workflows", "x.yml"), "w",
                  encoding="utf-8") as f:
            f.write("      - run: |\n          git add DASH-REPORT.md \\\n"
                    "            data/x.jsonl\n")
        with open(os.path.join(tmp, "scripts", "reader.py"), "w", encoding="utf-8") as f:
            f.write("data = open(\"DASH-REPORT.md\").read()\n")
        with open(os.path.join(tmp, "scripts", "writer.py"), "w", encoding="utf-8") as f:
            f.write('with open("VERALTET-REPORT.md", "w") as fh:\n    fh.write(out)\n')
        for cmd in (["init", "-q"], ["add", "-A"],
                    ["-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "i"]):
            r = subprocess.run(["git", "-C", tmp, *cmd], capture_output=True,
                               text=True, timeout=120)
            if r.returncode:
                raise RuntimeError(f"git {cmd[0]}: {r.stderr[:140]}")

        buckets = classify(tmp)
        names = {k: [n for n, _ in v] for k, v in buckets.items()}
        if "DASH-REPORT.md" not in names["ci-dashboard"]:
            errs.append("CI-Dashboard über Fortsetzungszeile verkannt")
        if "VORLESEN-HIGHEND-REPORT.md" not in names["doku"]:
            errs.append("Doku (nur in docs/ referenziert) nicht erkannt")
        if "VERALTET-REPORT.md" not in names["maschinen-muell"]:
            errs.append("Maschinen-Müll nicht erkannt (Schreiber: scripts/writer.py)")
        if "HANDNOTIZ-REPORT.md" not in names["verwaist"]:
            errs.append("Von Hand geschriebener Bericht nicht als verwaist erkannt")
        probs = check(buckets)
        if not any("VERALTET-REPORT.md" in m for m in probs):
            errs.append("--check benennt den Maschinen-Müll nicht")
        if not any("HANDNOTIZ-REPORT.md" in m for m in probs):
            errs.append("--check benennt den verwaisten Bericht nicht")

        # 2) Sperre: aus einem Unterordner darf das Eltern-Repo nicht geändert werden
        if assert_worktree(os.path.join(tmp, "docs")) is None:
            errs.append("Worktree-Sperre greift nicht bei Unterordner als root")

        # 3) Heilung (seit 02.12.2026): BEIDE Klassen wandern ins Archiv.
        #    Vorher wurde Maschinen-Müll nur ent-versioniert; der tägliche
        #    `git add -A` holte ihn dann zurück (genau der Churn, den man
        #    gerade beseitigt hatte). Verschieben verliert keinen Inhalt.
        moved, untracked = apply_fixes(buckets, tmp, move_doku=False, dry=False)
        if moved != 2 or untracked != 0:
            errs.append(f"apply: {moved} archiviert / {untracked} ent-versioniert "
                        "(erwartet 2/0)")
        if os.path.exists(os.path.join(tmp, "VERALTET-REPORT.md")):
            errs.append("Maschinen-Müll liegt noch im Root")
        if not os.path.exists(os.path.join(tmp, "docs", "archiv", "VERALTET-REPORT.md")):
            errs.append("Maschinen-Müll nicht archiviert – Inhalt wäre weg")
        listed = git("ls-files", root=tmp).split()
        if "VERALTET-REPORT.md" in listed:
            errs.append("Maschinen-Müll weiterhin im Root-Index")
        if "HANDNOTIZ-REPORT.md" in listed:
            errs.append("Verwaister Bericht liegt noch im Root statt im Archiv")
        if "docs/archiv/HANDNOTIZ-REPORT.md" not in listed:
            errs.append("Verwaister Bericht nicht im Archiv versioniert – Inhalt wäre weg")

        # 4) Idempotenz; --move-doku zieht referenzierte Doku ebenfalls ins Archiv
        again = classify(tmp)
        if again["maschinen-muell"] or again["verwaist"]:
            errs.append("Zweiter Lauf meldet weiter Root-Müll")
        moved2, _ = apply_fixes(again, tmp, move_doku=True, dry=False)
        if moved2 != 1:
            errs.append(f"--move-doku verschob {moved2} (erwartet 1)")
        if not os.path.exists(os.path.join(tmp, "docs", "archiv",
                                          "VORLESEN-HIGHEND-REPORT.md")):
            errs.append("Referenzierte Doku liegt nicht im Archiv")
        ref = open(os.path.join(tmp, "docs", "REFERENZ.md"), encoding="utf-8").read()
        if "docs/archiv/VORLESEN-HIGHEND-REPORT.md" not in ref:
            errs.append("Referenz nicht mitgezogen")

        # 5) Zielpfad-Duplikate (Dauerheilung 20.12.2026): identische
        #    Doppelkopie wird bereinigt, abweichende Kopie bleibt liegen.
        for pfad, inhalt in (
                ("docs/archiv/DUP-REPORT.md", "**Datum:** Gleichstand\n"),
                ("DUP-REPORT.md", "**Datum:** Gleichstand\n"),
                ("docs/archiv/DIFF-2026-12-20.md", "**Datum:** alt\n"),
                ("DIFF-2026-12-20.md", "**Datum:** neu\n")):
            with open(os.path.join(tmp, *pfad.split("/")), "w",
                      encoding="utf-8") as f:
                f.write(inhalt)
        subprocess.run(["git", "-C", tmp, "add", "-A"],
                       capture_output=True, timeout=120)
        moved3, _ = apply_fixes(classify(tmp), tmp, move_doku=False, dry=False)
        if moved3 != 1:
            errs.append(f"Duplikat-Heilung bereinigte {moved3} (erwartet 1: nur DUP)")
        if os.path.exists(os.path.join(tmp, "DUP-REPORT.md")):
            errs.append("identische Doppelkopie DUP-REPORT.md nicht entfernt")
        if not os.path.exists(os.path.join(tmp, "docs", "archiv", "DUP-REPORT.md")):
            errs.append("Archivkopie von DUP-REPORT.md fehlt – Inhalt wäre weg")
        if not os.path.exists(os.path.join(tmp, "DIFF-2026-12-20.md")):
            errs.append("abweichende Kopie DIFF-2026-12-20.md wurde gelöscht – "
                        "Inhalt wäre weg, Entscheidung gehört Menschen")
    except Exception as exc:  # noqa: BLE001
        errs.append(f"Ausführung: {exc.__class__.__name__}: {exc}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    if errs:
        print("🛑 report_hygiene-Selbsttest FEHLGESCHLAGEN:")
        for e in errs:
            print("  -", e)
        return 2
    print("✅ Report-Hygiene-Selbsttest: 5 Fälle grün (Klassifikation, Sperre, "
          "Archivierung mit Link-Nachzug, Idempotenz, Zielpfad-Duplikate).")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Report-Hygiene im Root")
    ap.add_argument("--root", default=BLOG_DIR)
    ap.add_argument("--check", action="store_true", help="CI-Modus: Exit 1 bei Müll")
    ap.add_argument("--apply", action="store_true",
                    help="Root-Berichte nach docs/archiv/ archivieren (Inhalt bleibt)")
    ap.add_argument("--move-doku", action="store_true",
                    help="zusaetzlich referenzierte Root-Berichte ins Archiv verschieben")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        return _selftest()

    root = os.path.realpath(args.root)
    buckets = classify(root)
    if args.json:
        import json
        print(json.dumps({"buckets": {k: [n for n, _ in v] for k, v in buckets.items()},
                          "problems": check(buckets)}, ensure_ascii=False, indent=2))
        return 1 if (args.check and check(buckets)) else 0
    if not args.check and not args.apply:
        total = sum(len(v) for v in buckets.values())
        print(f"Report-Hygiene: {total} versionierte Reports/Status-Dateien im Root "
              f"({os.path.basename(root)})")
        for key in ("ci-dashboard", "doku", "maschinen-muell", "verwaist"):
            print(f"\n### {key}: {len(buckets[key])}")
            for name, why in buckets[key]:
                print(f"  · {name}  ← {why}")

    if args.apply:
        print("\n## Anwenden" + (" (Dry-Run)" if args.dry_run else ""))
        moved, _ = apply_fixes(buckets, root, args.move_doku, args.dry_run)
        print(f"→ {moved} nach {ARCHIV_DIR}/ archiviert (Inhalt bleibt, Links "
              "mitgezogen)")
        return 0

    if args.check:
        problems = check(buckets)
        if problems:
            print("\n⚠️ Root-Müll (kein Dashboard, keine referenzierte Doku):")
            for p in problems:
                print("  ❌", p)
            return 1
        print("\n✅ Root sortenrein: jede versionierte Report-/Status-Datei ist "
              "CI-Dashboard oder dokumentierte Doku.")
        return 0

        print("Hinweis: --apply heilt (Verwaistes nach docs/, Generiertes aus dem Index); "
              "--check ist der CI-Modus; --move-doku ist opt-in, weil Issues auf "
              "Root-Pfade verlinken.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
