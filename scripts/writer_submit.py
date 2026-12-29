#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Writer-Submit: Dateiänderungen als Branch + PR einreichen (Phase 2, #1748)

WARUM (28.12.2026, D2-Freigabe)
------------------------------
Bot-Schreibrechte auf `main` hebeln jeden Branch-Schutz aus: Wer direkt
pushen darf, braucht keine Review. Dieser Submit-Kern ersetzt den
Direkt-Push betroffener Workflows: Er erzeugt einen Branch
`automation/<workflow>-<run-id>`, committet die erzeugten Dateien,
pusht (niemals mit Force) und öffnet einen Pull Request gegen `main`.
Der Token kommt aus der GitHub-App „FFC Writer“ (kurzlebig,
least-privilege) – der Workflow übergibt ihn per `GH_TOKEN`-Env an
`gh`; `git push` nutzt die von `actions/checkout` hinterlegten
Credentials. Dieses Skript fasst keine Secrets an und gibt keine aus.

VERTRAG
-------
* Keine Änderungen an den angegebenen Pfaden -> Exit 0 (No-op,
  idempotent; ein Lauf ohne Befund ist kein Fehler).
* Push-Ablehnung (nicht fast-forward) -> genau ein Rebase-Versuch auf
  den aktuellen `main`-Stand, dann ein zweiter Push. Konflikt beim
  Rebase oder erneute Ablehnung -> harter Fehler (Exit 3). Niemals
  `--force`, niemals Reset auf fremde Historie.
* Offener PR für denselben Branch existiert bereits -> kein Duplikat,
  nur die URL ausgeben.
* Fehlendes `gh` oder fehlender Token -> harter Fehler (Exit 4);
  kein stiller Fallback auf Direkt-Push.

AUFRUF
------
    python3 scripts/writer_submit.py --workflow kennzahlen-radar \
        --title "radar(kennzahlen): Frühwarn-Report aktualisiert" \
        --paths KENNZAHLEN-RADAR.md data/kennzahlen_radar.json

    python3 scripts/writer_submit.py --selftest   # hermetische Proben

Exit-Codes: 0 ok/No-op · 2 Konfiguration · 3 Git-Konflikt/Push · 4 PR/gh
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

BOT_NAME = "FFC Writer Bot"
BOT_EMAIL = "ffc-writer-bot@users.noreply.github.com"


class SubmitFehler(Exception):
    """Harter Fehler mit Exit-Code (nie stillschweigend weitermachen)."""

    def __init__(self, code: int, message: str) -> None:
        super().__init__(message)
        self.code = code


def sanitize(name: str) -> str:
    """Branch-sicheren Slug bilden (nur [a-z0-9-], keine Doppelstriche)."""
    slug = re.sub(r"[^a-z0-9-]+", "-", name.lower()).strip("-")
    slug = re.sub(r"-{2,}", "-", slug)
    return slug or "unbekannt"


def branch_name(workflow: str, run_id: str) -> str:
    """Deterministischer Branch-Name aus Workflow + Lauf-ID."""
    rid = re.sub(r"[^a-zA-Z0-9-]+", "-", str(run_id)).strip("-") or "0"
    return f"automation/{sanitize(workflow)}-{rid}"


def _git(repo: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess:
    proc = subprocess.run(
        ["git", "-C", str(repo), *args],
        capture_output=True, text=True, timeout=120,
    )
    if check and proc.returncode != 0:
        detail = (proc.stderr or proc.stdout or "").strip().splitlines()
        kurz = detail[-1][:200] if detail else "keine Meldung"
        raise SubmitFehler(3, f"git {' '.join(args[:2])} fehlgeschlagen: {kurz}")
    return proc


def _ensure_identity(repo: Path) -> None:
    """Bot-Identität nur setzen, wenn der Lauf keine mitbringt."""
    if not _git(repo, "config", "--get", "user.name", check=False).stdout.strip():
        _git(repo, "config", "user.name", BOT_NAME)
    if not _git(repo, "config", "--get", "user.email", check=False).stdout.strip():
        _git(repo, "config", "user.email", BOT_EMAIL)


def _gh(*args: str) -> subprocess.CompletedProcess:
    gh = shutil.which("gh")
    if not gh:
        raise SubmitFehler(4, "`gh` nicht gefunden – PR-Erzeugung nicht möglich")
    return subprocess.run([gh, *args], capture_output=True, text=True, timeout=120)


def submit(repo: Path, *, workflow: str, title: str, paths: list[str] | None,
           body_file: str | None, base: str, run_id: str) -> str:
    """Änderungen einreichen. Gibt die PR-URL zurück ('' bei No-op)."""
    if not (os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")):
        raise SubmitFehler(4, "GH_TOKEN/GITHUB_TOKEN fehlt – fail-closed, kein Direkt-Push")
    if not (repo / ".git").exists():
        raise SubmitFehler(2, f"Kein Git-Arbeitsbaum in {repo}")
    branch = branch_name(workflow, run_id)

    _ensure_identity(repo)
    if paths:
        _git(repo, "add", "--", *paths)
    else:
        _git(repo, "add", "-A")
    gestaged = _git(repo, "diff", "--cached", "--quiet", check=False)
    if gestaged.returncode == 0:
        print(f"ℹ️ Writer-Submit: keine Änderungen {paths or '(Arbeitsbaum)'} – No-op.")
        return ""
    if gestaged.returncode != 1:
        raise SubmitFehler(3, "git diff --cached lieferte unerwarteten Status")

    existiert = _git(repo, "rev-parse", "--verify", f"refs/heads/{branch}", check=False)
    if existiert.returncode == 0:
        _git(repo, "checkout", branch)
    else:
        _git(repo, "checkout", "-b", branch)
    _git(repo, "commit", "-m", title, "-q")

    push = _git(repo, "push", "-u", "origin", branch, check=False)
    if push.returncode != 0:
        # Genau ein Rebase-Versuch auf den frischen Basisstand. Konflikt
        # oder zweite Ablehnung = harter Fehler; Force-Push gibt es nicht.
        _git(repo, "fetch", "origin", base)
        rebase = _git(repo, "rebase", f"origin/{base}", check=False)
        if rebase.returncode != 0:
            _git(repo, "rebase", "--abort", check=False)
            raise SubmitFehler(
                3, f"Rebase auf origin/{base} konfligiert – Lauf manuell prüfen, "
                   "kein Force-Push (Writer-Governance).")
        push2 = _git(repo, "push", "origin", branch, check=False)
        if push2.returncode != 0:
            raise SubmitFehler(
                3, "Push nach Rebase weiter abgelehnt (fremde Historie auf dem "
                   "Branch) – kein Force-Push, Lauf manuell prüfen.")

    liste = _gh("pr", "list", "--head", branch, "--state", "open",
                "--json", "number,url")
    if liste.returncode != 0:
        raise SubmitFehler(4, "gh pr list fehlgeschlagen")
    try:
        offen = json.loads(liste.stdout or "[]")
    except json.JSONDecodeError as exc:
        raise SubmitFehler(4, f"gh pr list: ungültige JSON-Antwort ({exc})") from exc
    if offen:
        url = str(offen[0].get("url", ""))
        print(f"ℹ️ Writer-Submit: offener PR existiert bereits: {url}")
        return url

    if body_file:
        erzeugen = _gh("pr", "create", "--base", base, "--head", branch,
                       "--title", title, "--body-file", body_file)
    else:
        erzeugen = _gh("pr", "create", "--base", base, "--head", branch,
                       "--title", title,
                       "--body", f"Automatisch eingereicht von {workflow} "
                                   f"(Writer-Submit, Run {run_id}).")
    if erzeugen.returncode != 0:
        detail = (erzeugen.stderr or "").strip().splitlines()
        kurz = detail[-1][:200] if detail else "keine Meldung"
        raise SubmitFehler(4, f"gh pr create fehlgeschlagen: {kurz}")
    url = ""
    for zeile in erzeugen.stdout.splitlines():
        if zeile.startswith("https://"):
            url = zeile.strip()
    if not url:
        raise SubmitFehler(4, "gh pr create ohne URL-Antwort")
    print(f"✅ Writer-Submit: PR erstellt: {url}")
    return url


def selbsttest() -> int:
    """Hermetische Proben: lokales Bare-Remote + `gh`-Stub auf dem PATH.

    Prüft den ganzen Vertrag ohne Netzwerk: Branch+PR entstehen, No-op
    bei fehlender Änderung, und ein divergenter Remote-Branch wird
    niemals force-überschrieben (Konflikt = harter Fehler, Exit 3).
    """
    fehler: list[str] = []

    def probe(bedingung: bool, label: str) -> None:
        if not bedingung:
            fehler.append(label)

    probe(sanitize("Kennzahlen Radar!") == "kennzahlen-radar", "sanitize-Slug")
    probe(branch_name("Mein WF", "42") == "automation/mein-wf-42", "branch_name")

    tmp = Path(tempfile.mkdtemp(prefix="writer-submit-"))
    try:
        remote = tmp / "remote.git"
        work = tmp / "work"
        bindir = tmp / "bin"
        bindir.mkdir()
        _lokal = lambda *a: subprocess.run(a, capture_output=True, text=True, check=True)  # noqa: E731
        _lokal("git", "init", "-q", "--bare", str(remote))
        _lokal("git", "init", "-q", "-b", "main", str(work))
        for key, val in (("user.name", "Test"), ("user.email", "t@example.invalid")):
            _lokal("git", "-C", str(work), "config", key, val)
        (work / "a.txt").write_text("basis\n", encoding="utf-8")
        _lokal("git", "-C", str(work), "add", "-A")
        _lokal("git", "-C", str(work), "commit", "-qm", "basis")
        _lokal("git", "-C", str(work), "remote", "add", "origin", str(remote))
        _lokal("git", "-C", str(work), "push", "-q", "-u", "origin", "main")

        stub = bindir / "gh"
        stub.write_text(
            "#!/usr/bin/env python3\n"
            "import sys, json\n"
            "args = sys.argv[1:]\n"
            "if args[:2] == ['pr', 'list']:\n"
            "    print('[]'); raise SystemExit(0)\n"
            "if args[:2] == ['pr', 'create']:\n"
            "    open('gh-calls.log', 'a', encoding='utf-8').write(json.dumps(args) + '\\n')\n"
            "    print('https://example.invalid/pull/1'); raise SystemExit(0)\n"
            "print('stub: unbekannter Aufruf', file=sys.stderr); raise SystemExit(9)\n",
            encoding="utf-8")
        stub.chmod(0o755)

        env = dict(os.environ)
        env["PATH"] = f"{bindir}:{env.get('PATH', '')}"
        env["GH_TOKEN"] = "stub-token"
        env["GITHUB_RUN_ID"] = "42"
        dieses = str(Path(__file__).resolve())

        def submit_lauf(pfade: str) -> subprocess.CompletedProcess:
            return subprocess.run(
                [sys.executable, dieses, "--workflow", "Test WF",
                 "--title", "test: aendern", "--paths", "a.txt"],
                cwd=work, env=env, capture_output=True, text=True, timeout=120)

        # 1) Änderung -> Branch + PR, Inhalt auf dem Remote-Branch.
        (work / "a.txt").write_text("neu\n", encoding="utf-8")
        r1 = submit_lauf("a.txt")
        probe(r1.returncode == 0, f"Submit 1 Exit {r1.returncode}: {r1.stderr.strip()[-200:]}")
        probe("WRITER_SUBMIT_URL=https://example.invalid/pull/1" in r1.stdout,
              "Submit 1 ohne PR-URL in der Ausgabe")
        zeige = _lokal("git", f"--git-dir={remote}", "show",
                       "automation/test-wf-42:a.txt")
        probe(zeige.stdout == "neu\n", f"Remote-Branch-Inhalt falsch: {zeige.stdout!r}")
        calls = (work / "gh-calls.log").read_text(encoding="utf-8")
        probe('"--head"' in calls and "automation/test-wf-42" in calls
              and '"--base"' in calls, "gh pr create mit falschen Argumenten")

        # 2) Keine Änderung -> No-op, kein neuer Branch, kein PR-Aufruf.
        r2 = submit_lauf("a.txt")
        probe(r2.returncode == 0 and "No-op" in r2.stdout, "No-op-Pfad defekt")
        branches = _lokal("git", f"--git-dir={remote}", "branch", "--list").stdout
        probe(branches.count("automation/test-wf-42") == 1, "No-op hat Branch verändert")

        # 3) Divergenter Remote-Branch (von Hand forciert gesetzt) + lokale
        #    Änderung am selben Branch -> Exit 3, Remote bleibt unangetastet.
        work2 = tmp / "work2"
        _lokal("git", "clone", "-q", str(remote), str(work2))
        for key, val in (("user.name", "Test2"), ("user.email", "t2@example.invalid")):
            _lokal("git", "-C", str(work2), "config", key, val)
        _lokal("git", "-C", str(work2), "checkout", "-q", "-b",
               "automation/test-wf-42", "origin/main")
        (work2 / "a.txt").write_text("fremd\n", encoding="utf-8")
        _lokal("git", "-C", str(work2), "add", "-A")
        _lokal("git", "-C", str(work2), "commit", "-qm", "fremd")
        # Testaufbau simuliert einen fremden, divergenten Schreibstand:
        # nur dieser Setup-Push forciert – der Submit-Pfad tut es nie.
        _lokal("git", "-C", str(work2), "push", "-q", "--force", "origin",
               "automation/test-wf-42")
        fremd_sha = _lokal("git", f"--git-dir={remote}", "rev-parse",
                           "automation/test-wf-42").stdout.strip()
        (work / "a.txt").write_text("lokal\n", encoding="utf-8")
        r3 = submit_lauf("a.txt")
        probe(r3.returncode == 3, f"Konflikt-Pfad Exit {r3.returncode} statt 3")
        nachher_sha = _lokal("git", f"--git-dir={remote}", "rev-parse",
                             "automation/test-wf-42").stdout.strip()
        probe(nachher_sha == fremd_sha, "Remote-Branch wurde trotz Konflikt verändert (Force?)")
    except subprocess.CalledProcessError as exc:
        fehler.append(f"Testaufbau fehlgeschlagen: {exc.cmd}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    if fehler:
        for f in fehler:
            print(f"❌ Writer-Submit-Selbsttest: {f}", file=sys.stderr)
        return 1
    print("✅ Writer-Submit-Selbsttest: 8 Proben grün (PR-Weg, No-op, "
          "Never-Force bei Divergenz)")
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--workflow", help="Workflow-Name für Branch-Präfix")
    parser.add_argument("--title", help="Commit- und PR-Titel")
    parser.add_argument("--paths", nargs="+",
                        help="nur diese Pfade stagen (Standard: alles)")
    parser.add_argument("--body-file", help="PR-Body aus Datei")
    parser.add_argument("--base", default="main", help="Basis-Branch (main)")
    parser.add_argument("--run-id", help="Lauf-ID (Standard: GITHUB_RUN_ID oder Zeit)")
    parser.add_argument("--repo", default=".", help="Arbeitsbaum (Standard: .)")
    parser.add_argument("--selftest", action="store_true", help="Hermetische Proben")
    args = parser.parse_args(argv)

    if args.selftest:
        return selbsttest()
    if not args.workflow or not args.title:
        parser.error("--workflow und --title sind Pflicht")
    run_id = (args.run_id or os.environ.get("GITHUB_RUN_ID")
              or time.strftime("%Y%m%d%H%M%S"))
    try:
        url = submit(Path(args.repo).resolve(), workflow=args.workflow,
                     title=args.title, paths=args.paths,
                     body_file=args.body_file, base=args.base, run_id=run_id)
    except SubmitFehler as exc:
        print(f"❌ Writer-Submit: {exc}", file=sys.stderr)
        return exc.code
    if url:
        print(f"WRITER_SUBMIT_URL={url}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
