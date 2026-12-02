#!/usr/bin/env python3
"""root_hygiene_wache.py – keine Lauf-Artefakte und kein Test-Kram im Root.

WARUM DIESE WACHE EXISTIERT (02.12.2026, Aufräumung)
Im Root lagen zwei Dateien, die dort nie hätten liegen dürfen, und niemand hat
es je bemerkt – weil keine Wache den Root als Ganzes betrachtete:

  · `hugo-build.log` und `indexhygiene.log` – reine Lauf-Protokolle. Die CI
    schreibt sie nach `/tmp` bzw. in den Step-Summary; als Version im Repo
    waren sie nur Diff-Rauschen und mussten von Hand gepflegt werden.
    Entfernt, und in `.gitignore` eingetragen.

  · `spam-schutz-wache.yml` feuerte um 11:38 UTC statt 05:41 UTC, weil ein
    „TEST: sofortiger Auslöser"-Vermerk aus einer Debug-Sitzung stehen blieb.
    Die Wache lief damit SECHS Stunden nach der Endredaktion, deren Handshake
    sie absichern soll – ein grüner Lauf, der nichts mehr bewies.

Beides ist derselbe Fehlertyp: **Betriebsmüll, der sich als Quelle tarnt.**
`report_hygiene.py` deckt die Berichte (`*-REPORT.md`, `*-STATUS.md`, datierte
Projektberichte) ab. Diese Wache schließt die zwei Lücken daneben:

  W1  Build-Artefakte im Root   – versionierte `*.log` / `*.tmp` / `*.bak`
                                   (Ausnahme: dokumentierte Whitelist)
  W2  Test-Vermerke in Crons    – ein `cron:`-Wert mit `TEST`/`DEBUG`/`XXX`
                                   im Kommentar bricht den Lauf (Exit 1)
  W3  Ignorier-Regel fehlt      – ein Build-Artefakt im Root, das NICHT in
                                   `.gitignore` steht, darf nicht neu entstehen
  W4  Toter Markdown-Link        – ein `](…)md`-Ziel in lebender Doku
                                   (Root, docs/, cloudflare/) fehlt
  W5  Ignoriert UND versioniert  – die gefährlichste Kombination: Die Datei
                                   steht in `.gitignore`, ist aber weiter im
                                   Index. Jeder Bot-Commit mit `git add -A`
                                   holt sie zurück, und bei einem Bot, der sie
                                   löscht, entsteht auf jedem Merge ein
                                   „modify/delete"-Konflikt.
                                   (Genau das war `hugo-build.log`: in
                                   `.gitignore` eingetragen, aber versioniert –
                                   drei Merge-Konflikte an einem Tag.)

Fail-closed und ohne Netzzugriff; reine Textprüfung, Sekunden.

Nutzung:
    python3 scripts/root_hygiene_wache.py            # Bericht + Exit-Code
    python3 scripts/root_hygiene_wache.py --check    # CI-Modus (nur Befunde)
    python3 scripts/root_hygiene_wache.py --md       # Markdown für Step-Summary
    python3 scripts/root_hygiene_wache.py --selftest

Exit: 0 = sauber · 1 = Funde · 2 = Ausführungsfehler
"""
from __future__ import annotations

import argparse
import glob
import os
import re
import sys

BLOG_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Lauf-Protokolle und Editor-/Werkzeug-Reste, die im Root NICHTS zu suchen haben.
ARTIFACT_SUFFIXES = (".log", ".tmp", ".bak", ".orig", ".rej", ".swp")
# Ausnahmen: historisch gewachsen, aber bewusst versioniert (mit Grund).
ARTIFACT_WHITELIST = {
    "requirements-ci.txt",  # kein Artefakt, nur Endung .txt – Sicherheitsnetz
}

CRON_COMMENT_RE = re.compile(r"cron:\s*[\"']?([^\"'\n#]+)[\"']?\s*(#.*)?$", re.M)
VERDACHT_RE = re.compile(r"\b(TEST|DEBUG|XXX|FIXME|PROVISORISCH)\b")


def _tracked(root: str) -> list[str]:
    """Versionierte Dateien im Root – über git, damit ignoriertes Rauschen zählt nicht."""
    import subprocess

    try:
        out = subprocess.run(["git", "-C", root, "ls-files"], capture_output=True,
                             text=True, timeout=120, check=True).stdout
    except (OSError, subprocess.SubprocessError) as exc:  # noqa: BLE001
        raise RuntimeError(f"git ls-files nicht möglich: {exc}") from exc
    return [f for f in out.splitlines() if f and "/" not in f]


def find_artifacts(root: str) -> list[str]:
    treffer = []
    for name in _tracked(root):
        if name in ARTIFACT_WHITELIST:
            continue
        if name.lower().endswith(ARTIFACT_SUFFIXES):
            treffer.append(name)
    return sorted(treffer)


def find_test_crons(root: str) -> list[tuple[str, str, str]]:
    """Crons mit Test-Vermerk: (Workflow, Cron, Kommentar)."""
    treffer = []
    for path in sorted(glob.glob(os.path.join(root, ".github", "workflows", "*.yml"))):
        try:
            text = open(path, encoding="utf-8", errors="ignore").read()
        except OSError:
            continue
        for m in CRON_COMMENT_RE.finditer(text):
            cron, kommentar = m.group(1).strip(), (m.group(2) or "")
            if VERDACHT_RE.search(kommentar):
                treffer.append((os.path.basename(path), cron, kommentar.strip("# ").strip()))
    return treffer


def _ist_ignoriert(root: str, name: str, auch_versioniert: bool = False) -> bool:
    """Prüft `.gitignore` – mit `--no-index` auch für VERSIONIERTE Dateien.

    WARUM `--no-index` (02.12.2026): `git check-ignore` überspringt
    versionierte Dateien per Design – „tracked ist nicht ignored“. Genau
    diese Auskunft braucht W5 aber: Steht die Datei in einer Ignorier-Regel,
    obwohl sie im Index liegt? Ohne `--no-index` wäre die Wache blind für
    den `hugo-build.log`-Fall, den sie fangen soll.
    """
    import subprocess

    cmd = ["git", "-C", root, "check-ignore", "-q"]
    if auch_versioniert:
        cmd.append("--no-index")
    cmd.append(name)
    r = subprocess.run(cmd, capture_output=True, timeout=60)
    return r.returncode == 0


def ungeschuetzte_artefakte(root: str) -> list[str]:
    """Artefakt-Endungen, die im Root AUFTAUCHEN, aber von `.gitignore` nicht
    abgedeckt sind.

    Bewusst kein Wunschzettel über alle Endungen: geprüft wird nur, was es im
    Root wirklich gibt (versioniert oder nicht). Eine Endung, die nirgends
    vorkommt, ist kein Befund – sonst wäre die Wache beim ersten Lauf rot,
    ohne dass irgendetwas passiert ist.
    """
    kandidaten = set()
    for name in os.listdir(root):
        if os.path.isfile(os.path.join(root, name)) and \
                name.lower().endswith(ARTIFACT_SUFFIXES) and name not in ARTIFACT_WHITELIST:
            kandidaten.add(os.path.splitext(name)[1].lower())
    # auch die Endungen der bereits versionierten Artefakte prüfen
    for name in find_artifacts(root):
        kandidaten.add(os.path.splitext(name)[1].lower())
    fehlend = []
    for suffix in sorted(kandidaten):
        # `auch_versioniert`: Die Regel muss auch für eine Datei greifen, die
        # bereits im Index liegt – sonst meldet W3 „nicht abgedeckt“, obwohl
        # `/hugo-build.log` in `.gitignore` steht (Fehlalarm am echten Fall).
        probe = "probe" + suffix
        if not _ist_ignoriert(root, probe, auch_versioniert=True):
            fehlend.append(suffix)
    return fehlend


MD_LINK_RE = re.compile(r"\]\((?!https?://|mailto:|#)([^)#\s]+?\.md)(?:#[^)]*)?\)")


def tote_md_links(root: str) -> list[tuple[str, str]]:
    """Markdown-Links in lebender Doku, deren Ziel es nicht gibt.

    Nach dem Archiv-Umzug der 273 Vorgangsberichte (02.12.2026) blieben 62
    Links wie `](../BERICHT-2026-10-05.md)` zurück – sie zeigten auf Dateien,
    die jetzt unter `docs/archiv/` liegen. Ein Betriebs-Runbook mit einem
    toten Link ist im Störfall wertlos. Geprüft wird nur, was ein Mensch
    anklickt: die Doku im Root, unter `docs/` (ohne Archiv) und `cloudflare/`.
    """
    treffer: list[tuple[str, str]] = []
    kandidaten = ([p for p in glob.glob(os.path.join(root, "*.md"))]
                  + glob.glob(os.path.join(root, "docs", "*.md"))
                  + glob.glob(os.path.join(root, "cloudflare", "*.md")))
    for pfad in kandidaten:
        rel = os.path.relpath(pfad, root)
        if rel.startswith(os.path.join("docs", "archiv")):
            continue
        try:
            text = open(pfad, encoding="utf-8", errors="ignore").read()
        except OSError:
            continue
        for m in MD_LINK_RE.finditer(text):
            ziel = os.path.normpath(os.path.join(os.path.dirname(pfad), m.group(1)))
            if not os.path.exists(ziel):
                treffer.append((rel, m.group(1)))
    return treffer


def ignorierte_versionierte(root: str) -> list[str]:
    """Versionierte Dateien, die `.gitignore` eigentlich ausschließen will.

    WARUM (02.12.2026): `hugo-build.log` stand in `.gitignore` **und** im
    Index. Solange der Bot sie nur überschreibt, fällt es nicht auf – sobald
    aber ein Zweig sie löscht (Aufräumung) und der Bot sie weiter schreibt,
    entsteht bei JEDEM Merge ein „modify/delete"-Konflikt. Der Aufräumer
    glaubt, die Datei sei weg; in Wahrheit kommt sie mit jedem Lauf zurück.

    Das ist kein Artefakt-Problem mehr, sondern ein Widerspruch: Entweder
    gehört die Datei ins Repo (dann Regel aus `.gitignore` entfernen) oder
    nicht (dann `git rm --cached`). Beides ist eine Zeile – der Widerspruch
    selbst ist die Gefahr.
    """
    treffer = []
    for name in _tracked(root):
        if name in ARTIFACT_WHITELIST:
            continue
        if _ist_ignoriert(root, name, auch_versioniert=True):
            treffer.append(name)
    # Lauf-Artefakte meldet W1 schon — W5 ist für den Widerspruch da, den W1
    # nicht sieht (die Datei ist kein Artefakt, steht aber in einer Regel).
    return sorted(set(treffer) - set(find_artifacts(root)))
    return sorted(treffer)


def pruefen(root: str) -> list[str]:
    befunde: list[str] = []
    for name in find_artifacts(root):
        befunde.append(f"W1 Lauf-Artefakt versioniert: {name} "
                       "→ git rm --cached + /{name} in .gitignore".format(name=name))
    for wf, cron, kommentar in find_test_crons(root):
        befunde.append(f"W2 Test-Cron in {wf}: „{cron}\" ({kommentar}) "
                       "→ auf den Betriebs-Slot setzen oder Dispatch nutzen")
    for suffix in ungeschuetzte_artefakte(root):
        befunde.append(f"W3 .gitignore deckt *{suffix} nicht ab – ein Lauf kann "
                       "es erneut committen → Regel ergänzen")
    for quelle, ziel in tote_md_links(root):
        befunde.append(f"W4 toter Link in {quelle}: `{ziel}` – Datei fehlt "
                       "(nach docs/archiv/ verschoben? Pfad nachziehen)")
    for name in ignorierte_versionierte(root):
        befunde.append(f"W5 ignoriert UND versioniert: {name} – `.gitignore` "
                       "sagt „nicht ins Repo“, der Index sagt „doch“. Jeder "
                       "`git add -A` holt sie zurück, jeder Löschzweig erzeugt "
                       "einen Merge-Konflikt → `git rm --cached` ODER Regel "
                       "entfernen")
    return befunde


def _selftest() -> int:
    import shutil
    import tempfile

    fehler: list[str] = []
    tmp = tempfile.mkdtemp(prefix="root-hygiene-")
    try:
        os.makedirs(os.path.join(tmp, ".github", "workflows"))
        open(os.path.join(tmp, "README.md"), "w").close()
        open(os.path.join(tmp, "build.log"), "w").close()          # W1-Kandidat
        open(os.path.join(tmp, ".gitignore"), "w").write("*.log\n*.tmp\n")
        # build.log wird TROTZ Ignore committet – genau der historische Fall
        # (die Datei war vor der Regel schon versioniert). git add -f erzwingt ihn.
        open(os.path.join(tmp, ".github", "workflows", "schlecht.yml"), "w").write(
            'on:\n  schedule:\n    - cron: "38 11 * * *"  # TEST: sofortiger Auslöser\n')
        open(os.path.join(tmp, ".github", "workflows", "gut.yml"), "w").write(
            'on:\n  schedule:\n    - cron: "41 5 * * *"  # täglich vor der Endredaktion\n')
        import subprocess
        for cmd in (["init", "-q"], ["add", "-A", "-f", "build.log"],
                    ["-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "i"]):
            subprocess.run(["git", "-C", tmp, *cmd], capture_output=True, timeout=120,
                           check=True)

        if find_artifacts(tmp) != ["build.log"]:
            fehler.append("W1: build.log im Root nicht erkannt")
        crons = find_test_crons(tmp)
        if [c[0] for c in crons] != ["schlecht.yml"]:
            fehler.append(f"W2: Test-Cron falsch erkannt: {crons}")
        if ungeschuetzte_artefakte(tmp):
            fehler.append("W3: deckt .gitignore doch ab – Fehlalarm")
        if not pruefen(tmp):
            fehler.append("pruefen(): sauberer Lauf trotz Fund")
        # W4: toter Link und heiler Link
        os.makedirs(os.path.join(tmp, "docs"), exist_ok=True)
        open(os.path.join(tmp, "docs", "ZIEL.md"), "w").close()
        open(os.path.join(tmp, "docs", "DOKU.md"), "w", encoding="utf-8").write(
            "[heile](ZIEL.md) · [tot](WEG.md) · [extern](https://example.org/x.md)\n")
        tote = [z for _, z in tote_md_links(tmp)]
        if tote != ["WEG.md"]:
            fehler.append(f"W4: tote Links falsch erkannt: {tote}")

        # W5: ignoriert UND versioniert – an einer Datei, die KEIN Lauf-Artefakt
        # ist (sonst fängt sie schon W1). Genau dieser Widerspruch erzeugte den
        # `hugo-build.log`-Fall: `.gitignore` sagt „nicht ins Repo", der Index
        # sagt „doch", und jeder `git add -A` holt die Datei zurück.
        open(os.path.join(tmp, ".gitignore"), "a").write("notizen.md\n")
        open(os.path.join(tmp, "notizen.md"), "w").close()
        subprocess.run(["git", "-C", tmp, "add", "-f", "notizen.md"],
                       capture_output=True, timeout=120, check=True)
        if ignorierte_versionierte(tmp) != ["notizen.md"]:
            fehler.append(f"W5: ignoriert+versioniert falsch erkannt: "
                          f"{ignorierte_versionierte(tmp)}")
        open(os.path.join(tmp, "protokoll.md"), "w").close()
        # Nicht versioniert und nicht ignoriert: darf W5 NICHT melden.
        if "protokoll.md" in ignorierte_versionierte(tmp):
            fehler.append("W5: nicht versionierte Datei als Befund gemeldet (Fehlalarm)")

        # Heilung beweisen: Datei weg, Cron korrekt, Link gezogen → Befund weg
        os.remove(os.path.join(tmp, "build.log"))
        # W5 heilen: Datei aus dem Index nehmen (die Regel bleibt stehen).
        subprocess.run(["git", "-C", tmp, "rm", "-q", "--cached", "notizen.md"],
                       capture_output=True, timeout=120, check=True)
        open(os.path.join(tmp, "docs", "DOKU.md"), "w", encoding="utf-8").write(
            "[heile](ZIEL.md) · [extern](https://example.org/x.md)\n")
        open(os.path.join(tmp, ".github", "workflows", "schlecht.yml"), "w").write(
            'on:\n  schedule:\n    - cron: "41 5 * * *"  # Betrieb\n')
        subprocess.run(["git", "-C", tmp, "add", "-A"], capture_output=True, check=True)
        subprocess.run(["git", "-C", tmp, "-c", "user.email=t@t", "-c", "user.name=t",
                        "commit", "-qm", "fix"], capture_output=True, check=True)
        if pruefen(tmp):
            fehler.append(f"pruefen() meldet nach Heilung noch: {pruefen(tmp)}")
    except Exception as exc:  # noqa: BLE001
        fehler.append(f"Ausführung: {exc.__class__.__name__}: {exc}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    if fehler:
        print("🛑 root_hygiene-Selbsttest FEHLGESCHLAGEN:")
        for f in fehler:
            print("  -", f)
        return 2
    print("✅ Root-Hygiene-Selbsttest: 5 Fälle grün (Artefakt, Test-Cron, "
          "Ignore-Deckung, toter Link, ignoriert-und-versioniert).")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Root-Hygiene: Artefakte und Test-Crons")
    ap.add_argument("--root", default=BLOG_DIR)
    ap.add_argument("--check", action="store_true", help="CI-Modus: nur Befunde, Exit 1")
    ap.add_argument("--md", action="store_true", help="Markdown für GITHUB_STEP_SUMMARY")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        return _selftest()
    try:
        befunde = pruefen(os.path.realpath(args.root))
    except RuntimeError as exc:
        print(f"🛑 {exc}")
        return 2
    if args.md:
        print("### Root-Hygiene\n")
        if not befunde:
            print("✅ Kein Betriebsmüll im Root, alle Links lebend.")
        for b in befunde:
            print(f"- ❌ {b}")
        return 1 if befunde else 0
    if not befunde:
        print("✅ Root sauber: keine Lauf-Artefakte, keine Test-Crons, Ignore deckt ab.")
        return 0
    print("\n⚠️ Root-Hygiene-Befunde:")
    for b in befunde:
        print(f"  ❌ {b}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
