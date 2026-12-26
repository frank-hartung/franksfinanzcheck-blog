"""Regressions-Tests: scripts/git_sync.sh – Sync-Kern aller Bots.

Reparatur Issue #233 (Wöchentliche SEO-Optimierung, 09.09.2026):
Der Lauf starb an einem EINMALIGEN transienten Netzwerkfehler beim
`git pull` (fetch) – der alte Kern hatte Retries nur für den PUSH, nicht
für den FETCH, und keine Rettungsanker-Logik. Schritte 18–35 der
Wochenkette (Affiliate-/Bestand-/Cover-Gates, IndexNow) liefen dadurch nie.

Diese Tests beweisen die gehärteten Verträge gegen synthetische Repos
(nie gegen das Live-Repo, nie gegen das Netz):

  1. Happy Path: --push-only und Vollmodus committen+pushen sauber.
  2. Nichts zu pushen ist Erfolg (Exit 0), kein Fake-Push.
  3. Push-Race gegen einen parallelen Bot heilt per Auto-Rebase.
  4. Rebase-Konflikt auf generierten Reports löst sich deterministisch
     (--theirs = der frische Bot-Lauf gewinnt).
  5. Rebase-Konflikt auf append-only JSONL-Historien wird als
     deduplizierter Union-Merge zusammengeführt.
  6. Echter Content-Konflikt bleibt ein HARTER Stopp: kein Push, kein
     Blind-Merge, der lokale Commit bleibt sauber erhalten.
  7. Transienter fetch-Fehler (#233-Ursache!) wird wiederholt und heilt
     sich, sobald GitHub wieder antwortet.
  8. Bleibt der fetch dauerhaft weg, rettet der direkte Push-Versuch den
     Lauf, falls origin nicht weitergelaufen ist (Fast-Forward).
  9. Eine Ruleset-/Branch-Schutz-Ablehnung (Vorfall 19.09.2026, Issue #320)
     ist Klasse `schutz`: sofortiger Abbruch OHNE Backoff-Runden, Meldung mit
     Reparatur-Anleitung – während Netzwerk-Transient und Non-Fast-Forward
     retrybar bleiben. Eine Regel wartet sich nicht weg.
 10. Faktenfrische-QUELLEN (Queue, Entscheidungen) werden strukturell
     vereinigt – keine Seite wird verworfen (#1625); ihre PROJEKTIONEN
     (Befundzustand, Akte, F4-Vorlage) folgen der gemergten Quelle. Die
     redaktionellen Content-Konflikte darüber bleiben ein harter Stopp.

Ausführung wie Bestands-Tests:  python3 -m unittest discover -s scripts/tests -v
"""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
GIT_SYNC = REPO_ROOT / "scripts" / "git_sync.sh"

# Fake-`git`: sabotiert NUR `fetch` (steuerbar über Zählerdateien) und
# delegiert alles andere an das echte git. Damit ist die #233-Klasse
# (transienter Fetch-Ausfall, Push aber möglich) deterministisch testbar.
# {REAL_GIT} wird beim Setup durch den absoluten Pfad des echten git ersetzt
# (kein PATH-Lookup – sonst würde der Fake sich selbst finden).
FAKE_GIT_TEMPLATE = r"""#!/usr/bin/env bash
real="{REAL_GIT}"
[ -x "$real" ] || exit 127
if [ "${1:-}" = "push" ] && [ -n "${SABOTAGE_DIR:-}" ]; then
  v=$(( $(cat "$SABOTAGE_DIR/push_versuche" 2>/dev/null || echo 0) + 1 ))
  echo "$v" > "$SABOTAGE_DIR/push_versuche"
  if [ -f "$SABOTAGE_DIR/push_fehler" ]; then
    cat "$SABOTAGE_DIR/push_fehler" >&2
    exit 1
  fi
fi
if [ "${1:-}" = "fetch" ] && [ -n "${SABOTAGE_DIR:-}" ]; then
  if [ -f "$SABOTAGE_DIR/fetch_fails" ]; then
    n=$(cat "$SABOTAGE_DIR/fetch_fails" 2>/dev/null || echo 0)
    if [ "$n" -gt 0 ]; then
      echo "$((n - 1))" > "$SABOTAGE_DIR/fetch_fails"
      echo "fatal: simulierter Transient: Empty reply from server (EOF)" >&2
      exit 128
    fi
  fi
fi
exec "$real" "$@"
"""


class GitSyncTestBase(unittest.TestCase):
    """Stellt ein synthetisches Remote + zwei Klone bereit."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        base = Path(self.tmp.name)

        self.origin = base / "origin.git"
        subprocess.run(["git", "init", "-q", "-b", "main", "--bare", str(self.origin)],
                       check=True)

        # Seed-Commit direkt ins Remote, damit ALLE Klone einen gemeinsamen
        # Anker haben (leeres Remote ist ein eigener, anderer Fehlerfall).
        seed = base / "seed"
        subprocess.run(["git", "clone", "-q", str(self.origin), str(seed)],
                       check=True, stderr=subprocess.DEVNULL)
        self._cfg(seed)
        (seed / "scripts").mkdir()
        shutil.copy2(REPO_ROOT / "scripts" / "konfliktmarker_wache.py",
                     seed / "scripts" / "konfliktmarker_wache.py")
        # 22.11.2026: Die Trigger-Notbremse braucht ihre Wache im synthetischen
        # Repo – sonst wäre sie in jedem Test still übersprungen (eine
        # Notbremse, die nie greift, ist kein Test). Beide Skripte sind stdlib-
        # rein und laufen damit ohne requirements im Wegwerf-Baum.
        shutil.copy2(REPO_ROOT / "scripts" / "trigger_wache.py",
                     seed / "scripts" / "trigger_wache.py")
        # 04.12.2026: Die JSON-Notbremse braucht ihre Wache UND deren
        # Schlüsselprüfung. Beide stdlib-rein; ohne sie würde die Bremse in
        # jedem Test still übersprungen.
        shutil.copy2(REPO_ROOT / "scripts" / "json_einfassung_wache.py",
                     seed / "scripts" / "json_einfassung_wache.py")
        shutil.copy2(REPO_ROOT / "scripts" / "integrity_guard.py",
                     seed / "scripts" / "integrity_guard.py")
        self._commit(seed, "README.md", "# Start\n", "init")
        subprocess.run(["git", "-C", str(seed), "push", "-q", "origin", "main"], check=True)

        # Klon A ("paralleler Bot") und Klon B ("der lange SEO-Lauf")
        self.bot_a = self._clone("a")
        self.bot_b = self._clone("b")

        # Fake-git für gezielte Fetch-Sabotage
        self.bin = base / "bin"
        self.bin.mkdir()
        real_git = shutil.which("git") or "/usr/bin/git"
        (self.bin / "git").write_text(
            FAKE_GIT_TEMPLATE.replace("{REAL_GIT}", real_git), encoding="utf-8")
        (self.bin / "git").chmod(0o755)
        self.sabotage = base / "sabotage"
        self.sabotage.mkdir()

    # ---------- Helfer ---------------------------------------------------
    def _clone(self, name):
        path = Path(self.tmp.name) / name
        subprocess.run(["git", "clone", "-q", str(self.origin), str(path)], check=True)
        self._cfg(path)
        return path

    @staticmethod
    def _cfg(repo):
        for key, val in (("user.name", "Test-Bot"),
                         ("user.email", "test-bot@example.com"),
                         ("commit.gpgsign", "false")):
            subprocess.run(["git", "-C", str(repo), "config", key, val], check=True)

    @staticmethod
    def _commit(repo, relpath, content, msg):
        target = repo / relpath
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        subprocess.run(["git", "-C", str(repo), "add", "-A"], check=True)
        subprocess.run(["git", "-C", str(repo), "commit", "-q", "-m", msg], check=True)

    def run_sync(self, args, repo=None, env_extra=None, sabotage_fetch=None):
        """Führt git_sync.sh aus (standardmäßig im Klon B)."""
        repo = repo or self.bot_b
        env = dict(os.environ)
        env.update({
            "BRANCH": "main",
            "GIT_USER": "Test-Bot",
            "GIT_MAIL": "test-bot@example.com",
            "GIT_SYNC_BACKOFF": "0",
            "GIT_SYNC_FETCH_TRIES": "3",
            "GIT_SYNC_TRIES": "3",
            "SABOTAGE_DIR": str(self.sabotage),
            # Pufferkanäle zu, damit die Assertion auf stdout stabil ist
            "GITHUB_ENV": "",
        })
        env["PATH"] = f"{self.bin}:{env.get('PATH', '')}"
        if env_extra:
            env.update(env_extra)
        if sabotage_fetch is not None:
            (self.sabotage / "fetch_fails").write_text(str(sabotage_fetch))
        return subprocess.run(
            ["bash", str(GIT_SYNC), *args],
            cwd=str(repo), env=env, capture_output=True, text=True, timeout=120,
        )

    def origin_files(self):
        """Liest Dateien aus dem Remote-HEAD (schlanker als ein Klon)."""
        out = subprocess.run(
            ["git", "--git-dir", str(self.origin), "ls-tree", "-r", "--name-only", "main"],
            capture_output=True, text=True, check=True,
        ).stdout.split()
        return out

    def origin_read(self, relpath):
        return subprocess.run(
            ["git", "--git-dir", str(self.origin), "show", f"main:{relpath}"],
            capture_output=True, text=True, check=True,
        ).stdout

    def origin_log(self):
        out = subprocess.run(
            ["git", "--git-dir", str(self.origin), "log", "--format=%s", "main"],
            capture_output=True, text=True, check=True,
        ).stdout.splitlines()
        return out


class HappyPathTests(GitSyncTestBase):
    def test_push_only_happy_path(self):
        self._commit(self.bot_b, "data/status.jsonl", '{"run": 1}\n', "B: status")
        res = self.run_sync(["--push-only"])
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("Push erfolgreich", res.stdout)
        self.assertIn("data/status.jsonl", self.origin_files())
        self.assertIn("B: status", self.origin_log())

    def test_vollmodus_commit_und_push(self):
        report = self.bot_b / "FOO-REPORT.md"
        report.write_text("# Report\n", encoding="utf-8")
        res = self.run_sync(["chore: Testreport", "FOO-REPORT.md"])
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("chore: Testreport", self.origin_log())
        self.assertIn("FOO-REPORT.md", self.origin_files())

    def test_nichts_zu_pushen_ist_erfolg(self):
        res = self.run_sync(["--push-only"])
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("nichts zu pushen", res.stdout)

    def test_keine_aenderungen_vollmodus(self):
        res = self.run_sync(["chore: leer", "gibt-es-nicht.md"])
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("nichts zu committen", res.stdout)


class TriggerNotbremseTests(GitSyncTestBase):
    """NOTBREMSE 22.11.2026 – kein Commit/Push mit gebrochenem Trigger-Vertrag.

    BEFUND: `code-selbstheilung.yml` rief `scripts/git_sync.sh` auf, ohne die
    Datei in den `paths`-Listen zu nennen (Skript-Syntax rot auf `main`,
    Run 44941227657). Der nächste main-Commit kam per `GITHUB_TOKEN`
    (Automationslauf 5e8233e) – Token-Pushes lösen keine Folgeläufe aus, also
    maß niemand den liegenden Stand, und der Befund wartete über einen Tag.

    Diese Tests halten die Bremse in beide Richtungen scharf: Sie feuert bei
    der EIGENEN Drift (kein Push, kein Commit, klare Meldung) und schweigt bei
    fremder Altlast (ein roter Bestand nimmt keinen Lauf als Geisel – dieselbe
    Grenze wie die Syntax-Notbremse #864).
    """

    AUFRUF = "scripts/konfliktmarker_wache.py"   # liegt im Seed-Repo

    def _workflow(self, pfade: list[str]) -> str:
        """Workflow, der `AUFRUF` aufruft und `pfade` filtert."""
        liste = "\n".join(f'      - "{p}"' for p in pfade)
        return (
            "name: Probe\n"
            "on:\n"
            "  push:\n"
            "    branches: [main]\n"
            "    paths:\n"
            f"{liste}\n"
            "jobs:\n"
            "  probe:\n"
            "    runs-on: ubuntu-24.04\n"
            "    steps:\n"
            "      - name: Prüfen\n"
            "        run: |\n"
            f"          python3 {self.AUFRUF} --selftest\n"
        )

    def _schreiben(self, repo, pfad: str, inhalt: str) -> Path:
        ziel = Path(repo) / pfad
        ziel.parent.mkdir(parents=True, exist_ok=True)
        ziel.write_text(inhalt, encoding="utf-8")
        return ziel

    def test_vollmodus_lehnt_eigene_trigger_drift_ab(self):
        """W1 im eigenen Commit: kein Commit, kein Push, benannte Heilung."""
        pfad = ".github/workflows/probe.yml"
        self._schreiben(self.bot_b, pfad, self._workflow(["scripts/trigger_wache.py"]))
        vorher = self.origin_log()
        res = self.run_sync(["fix: Workflow mit Trigger-Drift", pfad])
        self.assertNotEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("Trigger-Notbremse", res.stdout + res.stderr)
        self.assertIn("BEIDE paths-Listen", res.stdout + res.stderr,
                      "die Meldung muss die Heilung nennen, nicht nur das Verbot")
        self.assertEqual(self.origin_log(), vorher, "trotz Bremse wurde gepusht")
        self.assertNotIn(pfad, self.origin_files())

    def test_vollmodus_laesst_gedeckten_filter_durch(self):
        """Gegenprobe: derselbe Workflow mit Deckung geht durch."""
        pfad = ".github/workflows/probe.yml"
        self._schreiben(self.bot_b, pfad, self._workflow([self.AUFRUF]))
        res = self.run_sync(["fix: Workflow mit Deckung", pfad])
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn(pfad, self.origin_files())

    def test_push_only_lehnt_trigger_drift_ab(self):
        """Auch der Fremd-Modus (Commit kam aus dem Workflow) ist geschirmt."""
        pfad = ".github/workflows/probe.yml"
        self._commit(self.bot_b, pfad, self._workflow(["scripts/trigger_wache.py"]),
                     "B: Workflow mit Trigger-Drift")
        vorher = self.origin_log()
        res = self.run_sync(["--push-only"])
        self.assertNotEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("Trigger-Vertrag verletzt", res.stdout + res.stderr)
        self.assertEqual(self.origin_log(), vorher, "trotz Bremse wurde gepusht")

    def test_fremde_altlast_blockiert_den_eigenen_commit_nicht(self):
        """Der Bestand ist rot, die eigene Änderung sauber → der Lauf geht durch."""
        self._commit(self.bot_a, ".github/workflows/altlast.yml",
                     self._workflow(["scripts/trigger_wache.py"]), "A: Drift-Altlast")
        subprocess.run(["git", "-C", str(self.bot_a), "push", "-q", "origin", "main"],
                       check=True)
        subprocess.run(["git", "-C", str(self.bot_b), "pull", "-q", "--ff-only"],
                       check=True)
        # Der rote Workflow liegt jetzt im Arbeitsbaum von B – gemessen wird
        # trotzdem nur, was B selbst anfasst.
        self.assertTrue((self.bot_b / ".github" / "workflows" / "altlast.yml").is_file())
        self._schreiben(self.bot_b, "scripts/neu.py", "print('sauber')\n")
        res = self.run_sync(["fix: saubere Skriptänderung", "scripts/neu.py"])
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("scripts/neu.py", self.origin_files())

    def test_inhalts_commit_bleibt_schnell_und_unberuehrt(self):
        """Ohne Prüfer-/Workflow-Pfad läuft die Bremse gar nicht erst an."""
        self._schreiben(self.bot_b, "content/posts/x.md", "---\ntitle: X\n---\nText\n")
        res = self.run_sync(["content: neuer Beitrag", "content/posts/x.md"])
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertNotIn("Trigger-Wache", res.stdout)


class JsonEinfassungTests(GitSyncTestBase):
    """NOTBREMSE 04.12.2026 – kein Commit/Push mit zwei Fassungen in einer Datei.

    BEFUND: Am 02.12. standen in `data/abhaengigkeits_schutz_vertrag.json` zwei
    `seit`-Angaben (gültiges JSON, die zweite Fassung gewinnt still) und in
    `package.json` zwei `ws`-Angaben ohne Komma. Entdeckt wurde das erst im
    Gate – also nach Merge und Push. Diese Tests halten fest, dass es jetzt im
    Push-Trichter stoppt, in BEIDEN Modi, und dass eine saubere Datei nicht
    blockiert wird.
    """

    CHIMAERE = ('{\n  "npm:ws": {\n    "seit": "2026-12-01",\n'
                '    "seit": "2026-12-02"\n  }\n}\n')

    def _schreiben(self, repo, pfad: str, inhalt: str) -> Path:
        ziel = Path(repo) / pfad
        ziel.parent.mkdir(parents=True, exist_ok=True)
        ziel.write_text(inhalt, encoding="utf-8")
        return ziel

    def test_vollmodus_bricht_commit_ab(self):
        self._schreiben(self.bot_b, "data/vertrag.json", self.CHIMAERE)
        vorher = self.origin_log()
        res = self.run_sync(["chore: Vertrag", "data/vertrag.json"])
        self.assertNotEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("JSON-Einfassung", res.stdout + res.stderr)
        self.assertIn("EINE wählen", res.stdout + res.stderr,
                      "die Meldung muss die Heilung nennen, nicht nur das Verbot")
        self.assertEqual(self.origin_log(), vorher, "trotz Bremse wurde gepusht")
        self.assertNotIn("data/vertrag.json", self.origin_files())

    def test_saubere_datei_geht_durch(self):
        self._schreiben(self.bot_b, "data/vertrag.json",
                        '{\n  "npm:ws": {\n    "seit": "2026-12-02"\n  }\n}\n')
        res = self.run_sync(["chore: Vertrag", "data/vertrag.json"])
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("data/vertrag.json", self.origin_files())

    def test_push_only_sieht_was_der_workflow_schon_committet_hat(self):
        """Fremde Workflows committen selbst (`git add -A`) – der Index ist
        dann sauber, nur der HEAD trägt die Chimäre. Die Staged-Prüfung wäre
        blind; deshalb misst der Push-Modus die geänderten HEAD-Dateien."""
        self._commit(self.bot_b, "data/vertrag.json", self.CHIMAERE,
                     "Workflow: Vertrag zusammengelegt")
        vorher = self.origin_log()
        res = self.run_sync(["--push-only"])
        self.assertNotEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("JSON-Einfassung", res.stdout + res.stderr)
        self.assertEqual(self.origin_log(), vorher, "trotz Bremse wurde gepusht")

    def test_fremde_altlast_blockiert_den_eigenen_push_nicht(self):
        """Heilung darf nicht an einem fremden Befund hängen bleiben."""
        self._commit(self.bot_a, "data/altlast.json", self.CHIMAERE, "A: Altlast")
        subprocess.run(["git", "-C", str(self.bot_a), "push", "-q", "origin", "main"],
                       check=True)
        subprocess.run(["git", "-C", str(self.bot_b), "pull", "-q", "--ff-only"],
                       check=True)
        self.assertTrue((self.bot_b / "data" / "altlast.json").is_file())
        self._schreiben(self.bot_b, "data/neu.json", '{"a": 1}\n')
        res = self.run_sync(["chore: Neu", "data/neu.json"])
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("data/neu.json", self.origin_files())

    def test_halb_angehaengte_jsonl_bricht_ab(self):
        self._schreiben(self.bot_b, "data/belege.jsonl", '{"seq": 1}\n{"seq": 2')
        res = self.run_sync(["chore: Belege", "data/belege.jsonl"])
        self.assertNotEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("JSON-Einfassung", res.stdout + res.stderr)


class RaceUndKonfliktTests(GitSyncTestBase):
    def test_rebase_erzeugt_chimaere_und_push_wird_gestoppt(self):
        pfad = "data/vertrag.json"
        basis = '{\n  "a": 1,\n  "fueller": 0,\n  "b": 2\n}\n'
        self._commit(self.bot_a, pfad, basis, "base json")
        subprocess.run(["git", "-C", str(self.bot_a), "push", "-q", "origin", "main"], check=True)
        subprocess.run(["git", "-C", str(self.bot_b), "pull", "-q", "--ff-only"], check=True)
        self._commit(self.bot_a, pfad, basis.replace('"a": 1', '"c": 1'), "A: rename")
        subprocess.run(["git", "-C", str(self.bot_a), "push", "-q", "origin", "main"], check=True)
        self._commit(self.bot_b, pfad, basis.replace('"b": 2', '"c": 2'), "B: rename")
        vorher = self.origin_log()
        res = self.run_sync(["--push-only"])
        self.assertNotEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("J2", res.stdout + res.stderr)
        self.assertEqual(self.origin_log(), vorher)
        head = subprocess.run(["git", "-C", str(self.bot_b), "show", "HEAD:" + pfad],
                              check=True, text=True, capture_output=True).stdout
        self.assertEqual(head.count('"c"'), 2, "Rebase hat keine Chimäre erzeugt")

    def test_getrennte_runner_mit_gueltigen_ketten_stoppen_bei_konflikt(self):
        sys.path.insert(0, str(REPO_ROOT / "scripts"))
        try:
            import abhaengigkeits_selbstheilung as heiler
        finally:
            sys.path.pop(0)
        pfad = "data/abhaengigkeits_schutz_belege.jsonl"
        leer = heiler.Messbild(0, [], [], [])
        for repo, name in ((self.bot_a, "a"), (self.bot_b, "b")):
            heiler.haenge_beleg_an(repo / pfad, klasse="GEHEILT", befund_id=name,
                vorher=leer, nachher=leer, geheilte_ghsa=[], schritte=[],
                install_skript_pakete=[], gruende=[])
            self.assertEqual(len(heiler.pruefe_belegkette(repo / pfad)), 1)
            subprocess.run(["git", "-C", str(repo), "add", pfad], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-qm", name], check=True)
        subprocess.run(["git", "-C", str(self.bot_a), "push", "-q", "origin", "main"], check=True)
        vorher = self.origin_read(pfad)
        res = self.run_sync(["--push-only"], env_extra={"PYTHONPATH": str(REPO_ROOT / "scripts")})
        self.assertNotEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("Belegketten-Konflikt", res.stdout + res.stderr)
        self.assertEqual(self.origin_read(pfad), vorher)
        self.assertEqual(heiler.pruefe_belegkette(self.bot_b / pfad)[0]["befund_id"], "b")

    def test_hashketten_konflikt_wird_nicht_per_union_geloest(self):
        pfad = "data/produktions_schutz_belege.jsonl"
        self._commit(self.bot_a, pfad, '{"seq": 1}\n', "A: Kette")
        subprocess.run(["git", "-C", str(self.bot_a), "push", "-q", "origin", "main"], check=True)
        self._commit(self.bot_b, pfad, '{"seq": 2}\n', "B: Kette")
        vorher = self.origin_log()
        res = self.run_sync(["--push-only"])
        self.assertNotEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("Belegketten-Konflikt", res.stdout + res.stderr)
        self.assertEqual(self.origin_log(), vorher)

    def test_push_race_heilt_per_autorebase(self):
        # Paralleler Bot A pusht, während B auf altem Stand committet.
        self._commit(self.bot_a, "docs/a.md", "A\n", "A: docs")
        res_a = self.run_sync(["--push-only"], repo=self.bot_a)
        self.assertEqual(res_a.returncode, 0, res_a.stdout + res_a.stderr)

        self._commit(self.bot_b, "docs/b.md", "B\n", "B: docs")
        res_b = self.run_sync(["--push-only"])
        self.assertEqual(res_b.returncode, 0, res_b.stdout + res_b.stderr)

        # Beide Änderungen live, Historie linear (Rebase, kein Merge-Commit)
        self.assertIn("docs/a.md", self.origin_files())
        self.assertIn("docs/b.md", self.origin_files())
        merge_count = subprocess.run(
            ["git", "--git-dir", str(self.origin), "log", "--merges", "--format=%h", "main"],
            capture_output=True, text=True, check=True,
        ).stdout.strip()
        self.assertEqual(merge_count, "", "Historie muss linear bleiben (Rebase, kein Merge)")

    def test_buildprotokolle_konflikt_entfernt_nur_laufartefakte(self):
        """#1441: zwei alte Bots kollidieren; beide Root-Logs verschwinden."""
        for repo, stand in ((self.bot_a, "A"), (self.bot_b, "B")):
            for path in ("hugo-build.log", "indexhygiene.log"):
                self._commit(repo, path, stand + "\n", stand + ": buildlog")
            self._commit(repo, "docs/" + stand + ".md", stand + "\n", stand + ": docs")
        self.assertEqual(self.run_sync(["--push-only"], repo=self.bot_a).returncode, 0)
        res = self.run_sync(["--push-only"])
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        files = self.origin_files()
        for path in ("hugo-build.log", "indexhygiene.log"):
            self.assertNotIn(path, files)
        self.assertIn("docs/A.md", files)
        self.assertIn("docs/B.md", files)

    def test_buildprotokoll_altbot_respektiert_entfernung(self):
        """Ein vor der Bereinigung gestarteter Bot trifft auf die Löschung."""
        for path in ("hugo-build.log", "indexhygiene.log"):
            self._commit(self.bot_a, path, "Basis\n", "seed: log")
        self.assertEqual(self.run_sync(["--push-only"], repo=self.bot_a).returncode, 0)
        subprocess.run(["git", "-C", str(self.bot_b), "pull", "--ff-only"],
                       check=True, capture_output=True)
        subprocess.run(["git", "-C", str(self.bot_a), "rm", "hugo-build.log",
                        "indexhygiene.log"], check=True, capture_output=True)
        self._commit(self.bot_a, ".gitignore", "/hugo-build.log\n/indexhygiene.log\n",
                     "fix: Laufartefakte ignorieren")
        self.assertEqual(self.run_sync(["--push-only"], repo=self.bot_a).returncode, 0)
        for path in ("hugo-build.log", "indexhygiene.log"):
            self._commit(self.bot_b, path, "Neuer Lauf\n", "bot: log")
        self._commit(self.bot_b, "docs/erhalten.md", "Bestand\n", "bot: bestand")
        res = self.run_sync(["--push-only"])
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        for path in ("hugo-build.log", "indexhygiene.log"):
            self.assertNotIn(path, self.origin_files())
        self.assertEqual(self.origin_read("docs/erhalten.md"), "Bestand\n")

    def test_report_konflikt_wird_deterministisch_autogeloest(self):
        # A (alter Lauf) pusht seinen Report-Stand …
        self._commit(self.bot_a, "SEO-REPORT.md", "Stand aus Lauf A\n", "A: report")
        self.assertEqual(self.run_sync(["--push-only"], repo=self.bot_a).returncode, 0)
        # … B (frischer Lauf) hat einen NEUEN Report committet.
        self._commit(self.bot_b, "SEO-REPORT.md", "Stand aus Lauf B\n", "B: report")
        res = self.run_sync(["--push-only"])
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("Bot-Artefakt-Konflikte automatisch gelöst", res.stdout)
        # Deterministisch: der FRISCHE Lauf (B) gewinnt.
        self.assertEqual(self.origin_read("SEO-REPORT.md"), "Stand aus Lauf B\n")

    def test_reserve_zertifikat_konflikt_heilt_frischer_lauf_gewinnt(self):
        """Issue #295: Das Reserve-Zertifikat ist ein maschinengeneriertes
        Artefakt und wird von JEDEM Lauf komplett neu geschrieben. Ein
        Rebase-Konflikt darauf darf den nächtlichen Reserve-Lauf nicht mehr
        rot machen (Run 34949097389: Deploy-Lauf committete dieselbe Datei
        um 10:50:30, während der Reserve-Lauf pushte)."""
        cert = "data/reserve-readiness.json"
        self._commit(self.bot_a, cert, '{"target": 6, "ready": 6}\n',
                     "A: zertifikat (deploy)")
        self.assertEqual(self.run_sync(["--push-only"], repo=self.bot_a).returncode, 0)
        # Der frische Reserve-Lauf hat SEIN (ehrlicheres) Zertifikat dabei.
        self._commit(self.bot_b, cert, '{"target": 6, "ready": 3}\n',
                     "B: zertifikat (reserve)")
        res = self.run_sync(["--push-only"])
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("Bot-Artefakt-Konflikte automatisch gelöst", res.stdout)
        self.assertEqual(self.origin_read(cert), '{"target": 6, "ready": 3}\n')

    def test_cover_manifest_konflikt_heilt_frischer_lauf_gewinnt(self):
        """Dasselbe für das Cover-Manifest (Fingerprints, rein generiert)."""
        manifest = "data/covers_manifest.json"
        self._commit(self.bot_a, manifest, '{"a": {"title": "alt"}}\n',
                     "A: manifest")
        self.assertEqual(self.run_sync(["--push-only"], repo=self.bot_a).returncode, 0)
        self._commit(self.bot_b, manifest, '{"a": {"title": "neu"}}\n',
                     "B: manifest")
        res = self.run_sync(["--push-only"])
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("neu", self.origin_read(manifest))

    def test_social_kalender_konflikt_heilt_frischer_lauf_gewinnt(self):
        """Issue #547 (Vorgang WF-C545): Social-Autopilot und Shorts-Schmiede
        schreiben beide `scripts/social_calendar.py --build` ans Laufende und
        kollidierten dabei regelmäßig auf denselben Kanal-Kalendern. Die
        Dateien sind reine Ableitungen aus schedule.yaml/state.yaml/
        channels.yaml – kein fachlicher Merge nötig, der frische Lauf
        gewinnt (--theirs), analog zum Reserve-Zertifikat (#295)."""
        md = "data/social/kalender/mastodon.md"
        ics = "static/kalender/mastodon.ics"
        self._commit(self.bot_a, md, "# Mastodon (Stand A)\n", "A: kalender")
        self._commit(self.bot_a, ics, "BEGIN:VCALENDAR\nA\nEND:VCALENDAR\n",
                     "A: kalender ics")
        self.assertEqual(self.run_sync(["--push-only"], repo=self.bot_a).returncode, 0)
        self._commit(self.bot_b, md, "# Mastodon (Stand B)\n", "B: kalender")
        self._commit(self.bot_b, ics, "BEGIN:VCALENDAR\nB\nEND:VCALENDAR\n",
                     "B: kalender ics")
        res = self.run_sync(["--push-only"])
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("Bot-Artefakt-Konflikte automatisch gelöst", res.stdout)
        self.assertEqual(self.origin_read(md), "# Mastodon (Stand B)\n")
        self.assertIn("B", self.origin_read(ics))

    def test_faktenfrische_dossiers_konflikt_heilt_frischer_lauf_gewinnt(self):
        """Laufbezogene Dossiers bleiben automatisch lösbar (#497).

        Anders als die Dossiers enthält die Queue seit dem Ledger-Ausbau
        fortgeschriebene Fachbefunde und darf nicht mehr blind ersetzt werden.
        """
        artefakte = {
            "data/research/artikel/probe.md":
                ("# Dossier alt\n", "# Dossier frisch\n"),
            "data/research/artikel/probe.json":
                ('{"lauf": "alt"}\n', '{"lauf": "frisch"}\n'),
        }

        for pfad, (alt, _) in artefakte.items():
            self._commit(self.bot_a, pfad, alt, f"A: {pfad}")
        self.assertEqual(self.run_sync(["--push-only"], repo=self.bot_a).returncode, 0)

        for pfad, (_, frisch) in artefakte.items():
            self._commit(self.bot_b, pfad, frisch, f"B: {pfad}")
        res = self.run_sync(["--push-only"])

        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("Bot-Artefakt-Konflikte automatisch gelöst", res.stdout)
        for pfad, (_, frisch) in artefakte.items():
            self.assertEqual(self.origin_read(pfad), frisch)

    def _faktenfrische_konflikt_bleibt_unangetastet(self, pfad, basis, a, b,
                                                      env_extra=None):
        # Die echte Attributdatei bewirkt auch bei ansonsten konfliktfreien
        # Textänderungen einen Konflikt. git_sync darf ihn nicht mit --theirs
        # verdecken: beide Seiten enthalten möglicherweise neue Befunde.
        attrs = (REPO_ROOT / ".gitattributes").read_text(encoding="utf-8")
        self._commit(self.bot_a, ".gitattributes", attrs, "Schutz")
        self._commit(self.bot_a, pfad, basis, "Basis")
        self.assertEqual(self.run_sync(["--push-only"], repo=self.bot_a).returncode, 0)
        subprocess.run(["git", "-C", str(self.bot_b), "pull", "-q", "--ff-only"], check=True)
        self._commit(self.bot_a, pfad, a, "A: Fakten")
        self.assertEqual(self.run_sync(["--push-only"], repo=self.bot_a).returncode, 0)
        self._commit(self.bot_b, pfad, b, "B: Fakten")
        vorher = subprocess.check_output(["git", "-C", str(self.bot_b), "rev-parse", "HEAD"], text=True)
        res = self.run_sync(["--push-only"], env_extra=env_extra)
        self.assertEqual(res.returncode, 1, res.stdout + res.stderr)
        self.assertIn("Faktenfrische-Konflikt", res.stdout)
        self.assertEqual(self.origin_read(pfad), a)
        self.assertEqual((self.bot_b / pfad).read_text(encoding="utf-8"), b)
        self.assertEqual(subprocess.check_output(
            ["git", "-C", str(self.bot_b), "rev-parse", "HEAD"], text=True), vorher)
        self.assertEqual(subprocess.check_output(
            ["git", "-C", str(self.bot_b), "status", "--porcelain"], text=True), "")

    def _faktenfrische_struktur_merge(self, pfad, basis, a, b, pruefe):
        """Faktenfrische-QUELLEN werden strukturell vereinigt (#1625).

        Die echte Attributdatei erzwingt `merge=binary` – der Konflikt
        bleibt also sichtbar. Früher stoppte git_sync hier mit `safe=0` und
        der Faktenfrische-Lauf wurde dauerhaft rot (Run 156172822026), weil
        beide Bots diese Dateien bei jedem Lauf schreiben. Jetzt vereinigt
        ein 3-Wege-Struktur-Merge beide Stände belegbar; `pruefe` behauptet,
        was vom Ergebnis erhalten sein muss – keine Seite wird verworfen.
        """
        attrs = (REPO_ROOT / ".gitattributes").read_text(encoding="utf-8")
        self._commit(self.bot_a, ".gitattributes", attrs, "Schutz")
        self._commit(self.bot_a, pfad, basis, "Basis")
        self.assertEqual(self.run_sync(["--push-only"], repo=self.bot_a).returncode, 0)
        subprocess.run(["git", "-C", str(self.bot_b), "pull", "-q", "--ff-only"], check=True)
        self._commit(self.bot_a, pfad, a, "A: Fakten")
        self.assertEqual(self.run_sync(["--push-only"], repo=self.bot_a).returncode, 0)
        self._commit(self.bot_b, pfad, b, "B: Fakten")
        res = self.run_sync(["--push-only"])
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("Bot-Artefakt-Konflikte automatisch gelöst", res.stdout)
        self.assertIn("Struktur-Merge", res.stdout)
        inhalt = self.origin_read(pfad)
        self.assertNotIn("<<<<<<<", inhalt, "Konfliktmarkern im Ergebnis")
        pruefe(inhalt)
        # Beide Commits sind Teil der Historie – kein Stand wurde verworfen.
        log = self.origin_log()
        self.assertIn("A: Fakten", log)
        self.assertIn("B: Fakten", log)

    @staticmethod
    def _queue_fixture(fachbefunde, erzeugt):
        import json as _json
        return _json.dumps({
            "schema": 2, "erzeugt": erzeugt,
            "uebersicht": {"gesamt": 3},
            "fachbefunde": fachbefunde,
            "kapazitaet": {"stichtag": "2026-12-01"},
            "abbrueche": [],
            "arbeitsvorrat": [], "offen": [], "vorlauf": [],
            "laeufe": [],
        }, ensure_ascii=False, indent=2) + "\n"

    def test_faktenfrische_queue_konflikt_verwirft_keine_seite(self):
        import json as _json
        basis = self._queue_fixture(
            [{"id": "stamm", "slug": "a-seite",
              "zuletzt_gesehen": "2026-12-01"}], "2026-12-01 00:00 UTC")
        a = self._queue_fixture(
            [{"id": "stamm", "slug": "a-seite",
              "zuletzt_gesehen": "2026-12-01"},
             {"id": "neu-a", "slug": "a-seite",
              "zuletzt_gesehen": "2026-12-02"}], "2026-12-02 00:00 UTC")
        b = self._queue_fixture(
            [{"id": "stamm", "slug": "a-seite",
              "zuletzt_gesehen": "2026-12-01"},
             {"id": "neu-b", "slug": "b-seite",
              "zuletzt_gesehen": "2026-12-03"}], "2026-12-03 00:00 UTC")

        def pruefe(inhalt):
            daten = _json.loads(inhalt)
            ids = {e["id"] for e in daten["fachbefunde"]}
            self.assertEqual(ids, {"stamm", "neu-a", "neu-b"},
                            "eine Seite hat Befunde verloren")
            self.assertEqual(daten["erzeugt"], "2026-12-03 00:00 UTC",
                             "der frische Lauf gewinnt den Zeitstempel")
            self.assertEqual(daten["arbeitsvorrat"], [])
            self.assertEqual(daten["offen"], [])
            self.assertEqual(daten["vorlauf"], [])

        self._faktenfrische_struktur_merge(
            "data/faktenfrische_queue.json", basis, a, b, pruefe)

    def test_faktenfrische_queue_konflikt_bewaehrt_die_partition(self):
        # Schema 2 (#1126): offen/vorlauf sind eine feldgleiche Ableitung aus
        # arbeitsvorrat. A schiebt einen Eintrag nach vorlauf, B hängt einen
        # neuen fälligen Eintrag an – der Merge darf die Zerlegung nicht
        # zerreißen und nicht feldgleich werden lassen.
        import json as _json
        # Reale Schema-2-Felder: `faellig` ist ein Bool-Flag, `frist` das
        # Datum, `status` eine Ableitung aus den Flags (queue_status_von).
        alt = {"slug": "alt-seite", "titel": "Alt", "status": "faellig",
               "faellig": True, "befund": False, "unvollstaendig": False,
               "frist": "2026-12-05", "grund": "Frist"}
        alt_vorlauf = {"slug": "alt-seite", "titel": "Alt", "status": "vorlauf",
                       "faellig": False, "befund": False,
                       "unvollstaendig": False, "frist": "2026-12-21",
                       "grund": "Frist"}
        neu = {"slug": "neu-seite", "titel": "Neu", "status": "faellig",
               "faellig": True, "befund": False, "unvollstaendig": False,
               "frist": "2026-12-08", "grund": "Neu fällig"}

        def queue(vorrat, offen, vorlauf, erzeugt):
            return _json.dumps({
                "schema": 2, "erzeugt": erzeugt,
                "uebersicht": {"gesamt": 2}, "fachbefunde": [],
                "kapazitaet": {"stichtag": "2026-12-01"}, "abbrueche": [],
                "arbeitsvorrat": vorrat, "offen": offen, "vorlauf": vorlauf,
                "laeufe": [],
            }, ensure_ascii=False, indent=2) + "\n"

        basis = queue([alt], [alt], [], "2026-12-01 00:00 UTC")
        a = queue([alt_vorlauf], [], [alt_vorlauf], "2026-12-02 00:00 UTC")
        b = queue([alt, neu], [alt, neu], [], "2026-12-03 00:00 UTC")

        def pruefe(inhalt):
            daten = _json.loads(inhalt)
            slugs = {e["slug"] for e in daten["arbeitsvorrat"]}
            self.assertEqual(slugs, {"alt-seite", "neu-seite"})
            self.assertEqual({e["slug"] for e in daten["offen"]}
                             | {e["slug"] for e in daten["vorlauf"]},
                             slugs, "Partition deckt den Vorrat nicht ab")
            self.assertEqual({e["slug"] for e in daten["offen"]}
                             & {e["slug"] for e in daten["vorlauf"]}, set(),
                             "Partition überschneidet sich")
            vorrat = {e["slug"]: e for e in daten["arbeitsvorrat"]}
            for teil in daten["offen"] + daten["vorlauf"]:
                self.assertEqual(vorrat[teil["slug"]], teil,
                                 "Teil ist nicht feldgleich zum Vorrat")
            self.assertEqual([e["slug"] for e in daten["vorlauf"]],
                             ["alt-seite"], "A's Verschiebung gilt")
            self.assertEqual([e["slug"] for e in daten["offen"]],
                             ["neu-seite"], "B's neuer Eintrag bleibt")

        self._faktenfrische_struktur_merge(
            "data/faktenfrische_queue.json", basis, a, b, pruefe)

    def test_faktenfrische_entscheidungen_konflikt_verwirft_keine_seite(self):
        basis = ("entscheidungen:\n"
                 "- slug: artikel-eins\n  befund_id: f1\n"
                 "  entschieden_am: '2026-11-01'\n")
        a = basis + ("- slug: artikel-zwei\n  befund_id: f2\n"
                     "  entschieden_am: '2026-11-02'\n")
        b = basis + ("- slug: artikel-drei\n  befund_id: f3\n"
                     "  entschieden_am: '2026-11-03'\n")

        def pruefe(inhalt):
            for befund in ("f1", "f2", "f3"):
                self.assertIn(befund, inhalt,
                              f"Entscheidung {befund} wurde verworfen")

        self._faktenfrische_struktur_merge(
            "data/faktenfrische_entscheidungen.yaml", basis, a, b, pruefe)

    def test_f4_vorlage_konflikt_friscge_fassung_gewinnt_und_wird_abgeleitet(self):
        # F4 ist eine PROJEKTION (erzeugt aus Befundzustand + Entscheidungen):
        # Sie trägt keine eigene Information. Die frische Fassung gewinnt
        # (--theirs); der Nachzugs-Haken in git_sync erzeugt sie in echten
        # Repos aus den in derselben Welle gemergten Quellen neu. Im
        # synthetischen Repo fehlt der Generator – dann bleibt die frische
        # Fassung stehen, nie die alte.
        basis = "Akte\nMitte\nEnde\n"
        a = "Akte neu\nMitte\nEnde\n"
        b = "Akte\nMitte\nEnde neu\n"
        attrs = (REPO_ROOT / ".gitattributes").read_text(encoding="utf-8")
        self._commit(self.bot_a, ".gitattributes", attrs, "Schutz")
        self._commit(self.bot_a, "F4-ENTSCHEIDUNGSVORLAGE.md", basis, "Basis")
        self.assertEqual(self.run_sync(["--push-only"], repo=self.bot_a).returncode, 0)
        subprocess.run(["git", "-C", str(self.bot_b), "pull", "-q", "--ff-only"], check=True)
        self._commit(self.bot_a, "F4-ENTSCHEIDUNGSVORLAGE.md", a, "A: Fakten")
        self.assertEqual(self.run_sync(["--push-only"], repo=self.bot_a).returncode, 0)
        self._commit(self.bot_b, "F4-ENTSCHEIDUNGSVORLAGE.md", b, "B: Fakten")
        res = self.run_sync(["--push-only"])
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("automatisch gelöst", res.stdout)
        self.assertIn("Projektion", res.stdout)
        self.assertEqual(self.origin_read("F4-ENTSCHEIDUNGSVORLAGE.md"), b,
                         "die frische Fassung des laufenden Bots muss gewinnen")

    def test_gepruefter_heizoel_reserve_entwurf_bleibt_auch_mit_pool_politik_erhalten(self):
        pfad = ("content/posts/2026-11-13-heizoel-preise-2026-"
                "so-findest-du-den-optimalen-kaufzeitpu/index.md")
        kopf = "---\ndraft: true\nreserve: true\n---\n"
        self._faktenfrische_konflikt_bleibt_unangetastet(
            pfad, kopf + "Anfang\nMitte\nEnde\n",
            kopf + "Redaktion\nMitte\nEnde\n", kopf + "Anfang\nMitte\nBot\n",
            env_extra={"GIT_SYNC_RESERVE_POLICY": "reserve-verwaltet",
                       "GIT_SYNC_BESTAND_POLICY": "bestand-gewinnt"})

    def test_gepruefter_live_oekostrom_bleibt_auch_mit_bestandspolitik_erhalten(self):
        pfad = ("content/posts/2026-10-28-oekostrom-anbieter-wechseln-"
                "sicher-gruen-und-bezahlbar/index.md")
        kopf = "---\ndraft: false\n---\n"
        self._faktenfrische_konflikt_bleibt_unangetastet(
            pfad, kopf + "Anfang\nMitte\nEnde\n",
            kopf + "Redaktion\nMitte\nEnde\n", kopf + "Anfang\nMitte\nBot\n",
            env_extra={"GIT_SYNC_RESERVE_POLICY": "reserve-verwaltet",
                       "GIT_SYNC_BESTAND_POLICY": "bestand-gewinnt"})

    def test_kreditkarten_entwurf_bleibt_auch_mit_reservepolitik_erhalten(self):
        pfad = ("content/posts/2026-11-11-kreditkarte-ohne-jahresgebuehr-"
                "die-besten-kostenlosen-karten/index.md")
        kopf = "---\ndraft: true\nreserve: true\n---\n"
        self._faktenfrische_konflikt_bleibt_unangetastet(
            pfad, kopf + "Anfang\nMitte\nEnde\n",
            kopf + "Redaktion\nMitte\nEnde\n", kopf + "Anfang\nMitte\nBot\n",
            env_extra={"GIT_SYNC_RESERVE_POLICY": "reserve-verwaltet",
                       "GIT_SYNC_BESTAND_POLICY": "bestand-gewinnt"})

    def test_jsonl_konflikt_wird_union_gemerget(self):
        base_jsonl = 'data/history.jsonl'
        self._commit(self.bot_a, base_jsonl, '{"run": "basis"}\n', "init jsonl")
        self.assertEqual(self.run_sync(["--push-only"], repo=self.bot_a).returncode, 0)

        # Beide Seiten hängen NUR an (append-only) – klassischer Parallel-Bot.
        self._commit(self.bot_a, base_jsonl,
                     '{"run": "basis"}\n{"run": "A"}\n', "A: append")
        self.assertEqual(self.run_sync(["--push-only"], repo=self.bot_a).returncode, 0)
        self._commit(self.bot_b, base_jsonl,
                     '{"run": "basis"}\n{"run": "B"}\n', "B: append")

        res = self.run_sync(["--push-only"])
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        merged = self.origin_read(base_jsonl)
        self.assertIn('"run": "A"', merged)
        self.assertIn('"run": "B"', merged)
        self.assertIn('"run": "basis"', merged)
        # Keine Duplikat-Zeilen (deduplizierter Union-Merge)
        lines = [ln for ln in merged.splitlines() if ln.strip()]
        self.assertEqual(len(lines), len(set(lines)), f"Duplikate im Merge: {lines}")

    def test_content_konflikt_bleibt_harter_stopp(self):
        # A ändert einen Artikel und pusht …
        self._commit(self.bot_a, "content/artikel.md", "Text neu von A\n", "A: artikel")
        self.assertEqual(self.run_sync(["--push-only"], repo=self.bot_a).returncode, 0)
        # … B hat dieselben Zeilen redaktionell geändert -> echter Konflikt.
        self._commit(self.bot_b, "content/artikel.md", "Text neu von B\n", "B: artikel")

        res = self.run_sync(["--push-only"])
        self.assertEqual(res.returncode, 1, "Content-Konflikt muss rot bleiben")
        self.assertIn("Kein Push", res.stdout + res.stderr)
        # Kein Blind-Merge: origin enthält NICHT B Stand …
        self.assertEqual(self.origin_read("content/artikel.md"), "Text neu von A\n")
        # … und B behält seinen Commit sauber lokal (nichts verloren).
        local = subprocess.run(
            ["git", "-C", str(self.bot_b), "log", "--format=%s", "-1"],
            capture_output=True, text=True, check=True,
        ).stdout.strip()
        self.assertEqual(local, "B: artikel")


class ReserveKandidatKonfliktTests(GitSyncTestBase):
    """#295: Reserve-Kandidaten sind maschinenverwaltet (draft+reserve) –
    ein Konflikt darauf heilt (frischer Lauf gewinnt), LIVE-Content bleibt
    ein harter Stopp."""

    SLUG = "content/posts/2026-09-15-gasrechnung-senken-probe/index.md"

    @staticmethod
    def _draft(body, reserve=True, draft=True):
        kopf = ("---\ntitle: Probe\ndate: 2026-09-15T06:00:00Z\n"
                f"draft: {'true' if draft else 'false'}\n")
        if reserve:
            kopf += "reserve: true\n"
        return kopf + "---\n" + body + "\n"

    def test_beide_seiten_reserve_entwurf_heilt(self):
        self._commit(self.bot_a, self.SLUG, self._draft("A: stale Fassung"),
                     "A: stale Veredelung")
        self.assertEqual(self.run_sync(["--push-only"], repo=self.bot_a).returncode, 0)
        self._commit(self.bot_b, self.SLUG, self._draft("B: frische Veredelung"),
                     "B: frische Veredelung")
        res = self.run_sync(["--push-only"])
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("Bot-Artefakt-Konflikte automatisch gelöst", res.stdout)
        self.assertIn("B: frische Veredelung", self.origin_read(self.SLUG))

    def test_live_artikel_bleibt_harter_stopp(self):
        self._commit(self.bot_a, self.SLUG, self._draft("A: live", reserve=False,
                                                        draft=False),
                     "A: live")
        self.assertEqual(self.run_sync(["--push-only"], repo=self.bot_a).returncode, 0)
        self._commit(self.bot_b, self.SLUG, self._draft("B: reserve"),
                     "B: reserve")
        res = self.run_sync(["--push-only"])
        self.assertEqual(res.returncode, 1,
                         "Live-Content darf NIE automatisch gemergt werden")
        self.assertIn("Kein Push", res.stdout + res.stderr)

    def test_hand_entwurf_ohne_reserve_marker_bleibt_harter_stopp(self):
        self._commit(self.bot_a, self.SLUG, self._draft("A: Handentwurf",
                                                        reserve=False),
                     "A: Handentwurf")
        self.assertEqual(self.run_sync(["--push-only"], repo=self.bot_a).returncode, 0)
        self._commit(self.bot_b, self.SLUG, self._draft("B: reserve"),
                     "B: reserve")
        res = self.run_sync(["--push-only"])
        self.assertEqual(res.returncode, 1,
                         "Hand-Entwürfe ohne reserve-Marker sind tabu")


class NetzwerkHaertungTests(GitSyncTestBase):
    """Die eigentliche #233-Reparatur: transiente fetch-Fehler."""

    def _prepare_b_commit(self):
        # B hat einen Commit, origin ist auf gemeinsamem Stand (kein Race).
        self._commit(self.bot_b, "data/run.jsonl", '{"ok": true}\n', "B: lauf")

    def test_transienter_fetch_fehler_heilt_durch_retry(self):
        self._prepare_b_commit()
        # Fetch fällt 2x aus (GitHub-Transient), der 3. Versuch geht durch.
        res = self.run_sync(["--push-only"], sabotage_fetch=2)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("erneuter Versuch", res.stdout, "Retry-Meldung fehlt")
        self.assertIn("Push erfolgreich", res.stdout)
        self.assertIn("B: lauf", self.origin_log())

    def test_dauerhafter_fetch_ausfall_rettungsanker_push(self):
        self._prepare_b_commit()
        # Fetch bleibt tot (#233-Situation) – aber origin ist NICHT
        # weitergelaufen: der Rettungsanker-Push muss den Lauf retten.
        res = self.run_sync(["--push-only"], sabotage_fetch=99,
                            env_extra={"GIT_SYNC_TRIES": "1"})
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("Rettungsanker erfolgreich", res.stdout)
        self.assertIn("B: lauf", self.origin_log())

    def test_dauerhafter_fetch_ausfall_mit_race_bleibt_rot_aber_sauber(self):
        self._prepare_b_commit()
        # A pusht parallel – Bs Rettungsanker-Push wird abgelehnt (non-FF)
        # und der fetch ist tot: dann muss LAUT und sauber rot geendet
        # werden, ohne B's Commit zu beschädigen.
        self._commit(self.bot_a, "docs/parallel.md", "A\n", "A: parallel")
        self.assertEqual(self.run_sync(["--push-only"], repo=self.bot_a).returncode, 0)

        res = self.run_sync(["--push-only"], sabotage_fetch=99,
                            env_extra={"GIT_SYNC_TRIES": "1"})
        self.assertEqual(res.returncode, 1, "Ohne fetch und mit Race muss rot geendet werden")
        combined = res.stdout + res.stderr
        self.assertIn("Rettungsanker", combined)
        # B's Commit bleibt lokal unangetastet (kein Rebase-Halbzustand).
        local = subprocess.run(
            ["git", "-C", str(self.bot_b), "log", "--format=%s", "-1"],
            capture_output=True, text=True, check=True,
        ).stdout.strip()
        self.assertEqual(local, "B: lauf")
        status = subprocess.run(["git", "-C", str(self.bot_b), "status", "--porcelain"],
                                capture_output=True, text=True, check=True).stdout
        self.assertEqual(status.strip(), "", "Arbeitsbaum von B muss sauber sein")


# --------------------------------------------------------------------------- #
#  Vorfall 20./21.09.2026 (Issue #329): Tag-Push-Trigger + gelöschtes Ref
# --------------------------------------------------------------------------- #
#  Ein kurzlebiger Probe-TAG (_arena-perm-probe) triggerte den
#  damalige Startseiten-Refresh (Tag-Pushes unterliegen keinem paths-Filter) und
#  wurde Sekunden später gelöscht. Der Lauf (detached HEAD, Remote-Ref weg)
#  starb mit Exit 128: "You must fully qualify the ref" – der ALTE Push
#  benutzte den KURZEN Refnamen `HEAD:<name>`, den git bei detached HEAD
#  ohne Remote-Ref nicht auflösen kann. Dieselbe Exit-128-Klasse traf am
#  28.08./31.08.2026 gelöschte Feature-Branches (Runs 33131763016 /
#  33408869777).
class TagTriggerUndGeloeschtesRefTests(GitSyncTestBase):
    def _delete_remote_main(self):
        # Das bare Test-Remote verweigert standardmäßig das Löschen seiner
        # HEAD-Branch – das erlauben wir, damit der gelöschte Probe-Ref
        # (CI-Situation) simuliert werden kann.
        subprocess.run(["git", "--git-dir", str(self.origin), "config",
                        "receive.denyDeleteCurrent", "ignore"], check=True)
        subprocess.run(["git", "-C", str(self.bot_b), "push", "-q", "origin", ":main"],
                       check=True)

    def _remote_refs(self):
        out = subprocess.run(
            ["git", "ls-remote", "--heads", "--tags", str(self.origin)],
            capture_output=True, text=True, check=True,
        ).stdout
        return {line.split("\t")[1] for line in out.splitlines() if line}

    def test_tag_trigger_publish_nicht_kein_muell_ref(self):
        # #329-Kern: Tag-Trigger (Probe-Tag, Sekunden später gelöscht)
        # PUBLIZIERT NICHT – grüner Exit, kein Ref im Remote.
        self._commit(self.bot_b, "data/status.jsonl", '{"run": 1}\n', "B: status")
        res = self.run_sync(
            ["--push-only"],
            env_extra={"BRANCH": "", "GITHUB_REF_TYPE": "tag",
                       "GITHUB_REF_NAME": "probe-tag"},
        )
        log = res.stdout + res.stderr
        self.assertEqual(res.returncode, 0, log)
        self.assertIn("TAG ausgelöst", log)
        self.assertIn("KEIN Push", log)
        # Nichts ist im Remote angelegt worden (weder Branch noch Tag).
        refs = self._remote_refs()
        self.assertNotIn("refs/heads/probe-tag", refs)
        self.assertNotIn("refs/tags/probe-tag", refs)
        self.assertNotIn("B: status", self.origin_log())
        # B behält seinen Commit lokal (nichts verloren, kein Halbzustand).
        local = subprocess.run(
            ["git", "-C", str(self.bot_b), "log", "--format=%s", "-1"],
            capture_output=True, text=True, check=True,
        ).stdout.strip()
        self.assertEqual(local, "B: status")

    def test_tag_trigger_mit_explicit_branch_override_push_trotzdem(self):
        # Bewusste Ausnahme: BRANCH explizit gesetzt = der Workflow will
        # auf eine echte Branch syncen – der Schutz greift NICHT.
        self._commit(self.bot_b, "data/status.jsonl", '{"run": 2}\n', "B: status")
        res = self.run_sync(
            ["--push-only"],
            env_extra={"BRANCH": "main", "GITHUB_REF_TYPE": "tag",
                       "GITHUB_REF_NAME": "probe-tag"},
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("Push erfolgreich", res.stdout)
        self.assertIn("B: status", self.origin_log())

    def test_geloeschtes_ref_detached_head_heilt_per_vollqualifiziertem_push(self):
        # #329 exakt (Branch-Variante): CI-Checkout = detached HEAD,
        # Ziel-Ref zwischenzeitlich gelöscht. Der ALTE Code starb hier mit
        # Exit 128 („You must fully qualify the ref"); jetzt legt der
        # vollqualifizierte Rettungsanker den Ref neu an.
        self._commit(self.bot_b, "data/status.jsonl", '{"run": 3}\n', "B: status")
        # CI-Zustand simulieren: detached HEAD …
        subprocess.run(["git", "-C", str(self.bot_b), "checkout", "-q", "--detach"],
                       check=True)
        # … und das Ziel-Ref remote weg (Probe-Ref, der sofort gelöscht wurde).
        self._delete_remote_main()

        res = self.run_sync(["--push-only"])
        log = res.stdout + res.stderr
        self.assertEqual(res.returncode, 0, log)
        self.assertIn("Rettungsanker", log)
        self.assertNotIn("fully qualify", log)          # der #329-Todespfad ist weg
        # main ist im Remote neu angelegt und trägt B's Commit.
        self.assertIn("refs/heads/main", self._remote_refs())
        self.assertIn("B: status", self.origin_log())

    def test_fehlendes_remote_ref_keine_retry_runden(self):
        # Ein gelöschtes Ref ist kein Netzwerk-Transient: keine Backoff-
        # Runden, genau EIN Push-Versuch (der das Ref neu anlegt).
        self._commit(self.bot_b, "data/status.jsonl", '{"run": 4}\n', "B: status")
        subprocess.run(["git", "-C", str(self.bot_b), "checkout", "-q", "--detach"],
                       check=True)
        self._delete_remote_main()

        res = self.run_sync(["--push-only"], env_extra={"GIT_SYNC_TRIES": "3"})
        log = res.stdout + res.stderr
        self.assertEqual(res.returncode, 0, log)
        self.assertIn("existiert remote NICHT", log)
        self.assertNotIn("erneuter Versuch", log,
                         "fehlendes Ref darf nicht als Transient retryen")
        zaehler = self.sabotage / "push_versuche"
        self.assertEqual(int(zaehler.read_text(encoding="utf-8")), 1,
                         "genau EIN Push-Versuch erwartet")





# --------------------------------------------------------------------------- #
#  Vorfall 19.09.2026 (Issue #320): Ruleset-Ablehnung ≠ Wackelkontakt
# --------------------------------------------------------------------------- #
GH014_PFLICHT_CHECK = """remote: error: GH014: Push cannot be completed as the required status check "Integritäts-Siegel" has not passed.
To https://github.com/frank-hartung/franksfinanzcheck-blog.git
 ! [remote rejected] main -> main (update-ref failed)
error: failed to push some refs to 'https://github.com/frank-hartung/franksfinanzcheck-blog.git'
"""

GH006_PR_ZWANG = """remote: error: GH006: Protected branch update failed for 'refs/heads/main'.
remote: error: Changes must be made through a pull request.
To https://github.com/frank-hartung/franksfinanzcheck-blog.git
 ! [remote rejected] main -> main (protected branch hook declined)
error: failed to push some refs
"""

SIGNATURPFLICHT = """remote: error: GH006: Protected branch update failed for 'refs/heads/main'.
remote: error: Commits must be signed.
 ! [remote rejected] main -> main (must be signed)
error: failed to push some refs
"""

NETZWERK_TRANSIENT = """fatal: unable to access 'https://github.com/frank-hartung/franksfinanzcheck-blog.git/': Failed to connect to github.com port 443 after 120035 ms: Couldn't connect to server
"""

NON_FAST_FORWARD = """To https://github.com/frank-hartung/franksfinanzcheck-blog.git
 ! [rejected]        main -> main (fetch first)
error: failed to push some refs
hint: Updates were rejected because the remote contains work that you do not have locally.
"""


class SchutzKlasseTests(GitSyncTestBase):
    """Eine Regel, die den Push ablehnt, darf nicht als Netzwerkfehler durchgehen.

    Am 19.09.2026 verlangte Ruleset #23695872 den Pflicht-Check
    `Integritäts-Siegel` auf `main`, ohne Bypass-Akteur. Der Check entsteht nur
    in Pull Requests, Pflicht-Checks gelten aber für jeden Push – jeder Bot-Push
    wurde abgelehnt, `git_sync.sh` meldete „zuletzt: netzwerk" und verbrannte
    drei Runden Backoff. Deploy #998 starb, „Deploy auf gh-pages" wurde
    übersprungen, die Website blieb vier Stunden alt.
    """

    def _push_versuche(self):
        zaehler = self.sabotage / "push_versuche"
        return int(zaehler.read_text(encoding="utf-8").strip()) if zaehler.exists() else 0

    def _mit_push_fehler(self, fehler_text, args=("--push-only",), sabotage_fetch=None):
        (self.sabotage / "push_fehler").write_text(fehler_text, encoding="utf-8")
        self._commit(self.bot_b, "data/status.jsonl", '{"run": 1}\n', "B: status")
        return self.run_sync(list(args), sabotage_fetch=sabotage_fetch)

    # --- Schutz: sofortiger Abbruch, klare Meldung, KEINE Runden ------------- #
    def test_pflicht_check_ohne_bypass_ist_schutz(self):
        res = self._mit_push_fehler(GH014_PFLICHT_CHECK)
        log = res.stdout + res.stderr
        self.assertEqual(res.returncode, 1, log)
        self.assertIn("::error::", log)
        self.assertIn("schutz", log)                       # Klasse steht im Log
        self.assertIn("Branch-Schutz/Ruleset", log)
        self.assertIn("PFLICHT-CHECK-RUNBOOK.md", log)     # Reparatur, nicht nur Rot
        self.assertNotIn("3 Runden", log)                  # kein Backoff gegen eine Regel
        self.assertEqual(self._push_versuche(), 1, "genau EIN Push-Versuch erwartet")
        self.assertNotIn("B: status", self.origin_log())   # nichts ist durchgerutscht

    def test_pr_zwang_ist_schutz(self):
        res = self._mit_push_fehler(GH006_PR_ZWANG)
        log = res.stdout + res.stderr
        self.assertEqual(res.returncode, 1, log)
        self.assertIn("Branch-Schutz/Ruleset", log)
        self.assertNotIn("Auth/Berechtigung", log)         # nicht als auth fehlgedeutet
        self.assertEqual(self._push_versuche(), 1)

    def test_signaturpflicht_ist_schutz(self):
        res = self._mit_push_fehler(SIGNATURPFLICHT)
        self.assertEqual(res.returncode, 1, res.stdout + res.stderr)
        self.assertIn("Branch-Schutz/Ruleset", res.stdout + res.stderr)
        self.assertEqual(self._push_versuche(), 1)

    def test_schutz_auch_im_vollmodus(self):
        # Vollmodus = committen UND pushen (so laufen die Bots im Deploy).
        (self.sabotage / "push_fehler").write_text(GH014_PFLICHT_CHECK, encoding="utf-8")
        (self.bot_b / "FOO.md").write_text("# Foo\n", encoding="utf-8")
        res = self.run_sync(["chore: Testreport", "FOO.md"])
        log = res.stdout + res.stderr
        self.assertEqual(res.returncode, 1, log)
        self.assertIn("Branch-Schutz/Ruleset", log)
        self.assertIn("Ursache: schutz", log)
        self.assertEqual(self._push_versuche(), 1)
        self.assertNotIn("chore: Testreport", self.origin_log())

    def test_rettungsanker_umgeht_schutz_nicht(self):
        # Selbst wenn der fetch ausfällt (Rettungsanker-Pfad): eine Regel bleibt
        # eine Regel – der direkte Push-Versuch darf sie nicht „ausprobieren".
        res = self._mit_push_fehler(GH014_PFLICHT_CHECK, sabotage_fetch=3)
        log = res.stdout + res.stderr
        self.assertEqual(res.returncode, 1, log)
        self.assertIn("Branch-Schutz/Ruleset", log)

    # --- Die Gegenseite: Transientes muss retrybar bleiben ------------------ #
    def test_netzwerk_transient_bleibt_retrybar(self):
        res = self._mit_push_fehler(NETZWERK_TRANSIENT)
        log = res.stdout + res.stderr
        self.assertEqual(res.returncode, 1, log)
        self.assertIn("3 Runden", log)                     # Backoff wie gehabt
        self.assertNotIn("Branch-Schutz/Ruleset", log)     # keine falsche Diagnose
        self.assertEqual(self._push_versuche(), 3, "drei Versuche bei Transient")

    def test_non_fast_forward_bleibt_retrybar(self):
        res = self._mit_push_fehler(NON_FAST_FORWARD)
        log = res.stdout + res.stderr
        self.assertEqual(res.returncode, 1, log)
        self.assertNotIn("Branch-Schutz/Ruleset", log)
        self.assertEqual(self._push_versuche(), 3, "drei Versuche bei Race")


# --------------------------------------------------------------------------- #
#  Vorfall 05.10.2026 (Meldung #590, Vorgang WF-A535): Tagesertrag verloren
# --------------------------------------------------------------------------- #
#  Die Content-Engine lief 23 Minuten, heilte und veröffentlichte – und verlor
#  am Ende drei fertige Commits, weil ein Mensch (PR #585) und der Deploy-Lauf
#  parallel dieselben Bestands-Artikel bearbeitet hatten. Der harte Stopp war
#  inhaltlich richtig (kein Blind-Merge über Content), die Folge aber falsch:
#  roter Lauf, verworfener Tagesertrag, Fehlerticket mit API-Key-Rateschlägen.
#
#  Auflösung (OPT-IN, Default bleibt hart): Mit
#  GIT_SYNC_BESTAND_POLICY=bestand-gewinnt gibt der Kern den Artikel an den
#  Bestand ab – die FREMDE, neuere Fassung gewinnt, kein Zeichen Redaktion geht
#  verloren – und protokolliert ihn für `scripts/nachheilung.py`.
class BestandsAbgabeTests(GitSyncTestBase):
    SLUG = "content/posts/2026-10-02-weihnachten-budget-planen/index.md"

    @staticmethod
    def _live(body):
        return ("---\ntitle: Weihnachten\ndate: 2026-10-02T06:00:00Z\n"
                "draft: false\n---\n" + body + "\n")

    def _policy(self, **extra):
        env = {"GIT_SYNC_BESTAND_POLICY": "bestand-gewinnt"}
        env.update(extra)
        return env

    def _nachheil_log(self, repo=None):
        pfad = (repo or self.bot_b) / ".git_sync_nachheilung.txt"
        return pfad.read_text(encoding="utf-8").splitlines() if pfad.exists() else []

    def test_fremd_bearbeiteter_bestand_gewinnt_und_lauf_bleibt_gruen(self):
        # A = Mensch/Deploy schreibt den Artikel redaktionell um …
        self._commit(self.bot_a, self.SLUG, self._live("Fassung des Menschen"),
                     "A: redaktionelle Überarbeitung (PR)")
        self.assertEqual(self.run_sync(["--push-only"], repo=self.bot_a).returncode, 0)
        # … B = die Engine hat denselben Artikel maschinell geheilt.
        self._commit(self.bot_b, self.SLUG, self._live("Maschinelle Heilung"),
                     "B: Qualitäts-Fixes")
        # Damit der Lauf etwas zu pushen HAT, hängt wie im Original ein
        # zweiter, unstrittiger Commit darüber (Reserve-Zertifikat).
        self._commit(self.bot_b, "data/reserve-readiness.json",
                     '{"ready": 4}\n', "B: finale Veröffentlichungsgates")

        res = self.run_sync(["--push-only"], env_extra=self._policy())
        log = res.stdout + res.stderr
        self.assertEqual(res.returncode, 0, log)
        self.assertIn("Bestand gewinnt", log)
        # Der TEXT des Menschen steht live – die Maschine hat ihn nicht ersetzt.
        self.assertIn("Fassung des Menschen", self.origin_read(self.SLUG))
        self.assertNotIn("Maschinelle Heilung", self.origin_read(self.SLUG))
        # Der unstrittige Teil des Laufs ist gerettet (genau das ging verloren).
        self.assertIn('"ready": 4', self.origin_read("data/reserve-readiness.json"))
        # Und die abgegebene Heilung ist protokolliert, nicht vergessen.
        self.assertIn(self.SLUG, self._nachheil_log())

    def test_gegenstandsloser_commit_wird_uebersprungen_statt_zu_blockieren(self):
        # Der Bot-Commit besteht AUSSCHLIESSLICH aus der Heilung, die nun dem
        # Bestand überlassen wird: Nach der Auflösung bleibt nichts übrig.
        # Früher blieb der Rebase hier stecken („No changes") – heute wird der
        # Commit übersprungen und der Lauf läuft weiter.
        self._commit(self.bot_a, self.SLUG, self._live("Fassung des Menschen"),
                     "A: redaktionelle Überarbeitung (PR)")
        self.assertEqual(self.run_sync(["--push-only"], repo=self.bot_a).returncode, 0)
        self._commit(self.bot_b, self.SLUG, self._live("Maschinelle Heilung"),
                     "B: Qualitäts-Fixes")

        res = self.run_sync(["--push-only"], env_extra=self._policy())
        log = res.stdout + res.stderr
        self.assertEqual(res.returncode, 0, log)
        self.assertIn("gegenstandslos", log)
        self.assertIn("Fassung des Menschen", self.origin_read(self.SLUG))
        # Kein Halbzustand: der Arbeitsbaum ist sauber, kein Rebase hängt.
        status = subprocess.run(["git", "-C", str(self.bot_b), "status", "--porcelain"],
                                capture_output=True, text=True, check=True).stdout
        self.assertNotIn("UU ", status)

    def test_ohne_opt_in_bleibt_der_harte_stopp(self):
        # Alle anderen Workflows erben NICHTS: ohne die Variable ist ein
        # Content-Konflikt weiterhin ein harter, lauter Stopp.
        self._commit(self.bot_a, self.SLUG, self._live("Fassung des Menschen"),
                     "A: redaktionelle Überarbeitung (PR)")
        self.assertEqual(self.run_sync(["--push-only"], repo=self.bot_a).returncode, 0)
        self._commit(self.bot_b, self.SLUG, self._live("Maschinelle Heilung"),
                     "B: Qualitäts-Fixes")

        res = self.run_sync(["--push-only"])
        log = res.stdout + res.stderr
        self.assertEqual(res.returncode, 1, log)
        self.assertIn("Kein Push", log)
        self.assertIn("Fassung des Menschen", self.origin_read(self.SLUG))
        self.assertEqual(self._nachheil_log(), [])

    def test_konfliktdiagnose_nennt_die_betroffenen_dateien(self):
        # Die Annotation ist die Diagnose: Sie muss die Datei nennen, sonst
        # rät das Fehlerticket wieder zu API-Schlüsseln (#590).
        self._commit(self.bot_a, "content/handbuch.md", "A\n", "A: handbuch")
        self.assertEqual(self.run_sync(["--push-only"], repo=self.bot_a).returncode, 0)
        self._commit(self.bot_b, "content/handbuch.md", "B\n", "B: handbuch")

        res = self.run_sync(["--push-only"], env_extra=self._policy())
        log = res.stdout + res.stderr
        self.assertEqual(res.returncode, 1, log)
        self.assertIn("content/handbuch.md", log)
        self.assertIn("Betroffen:", log)

    def test_reserve_entwurf_bleibt_sache_der_maschine(self):
        # Die ältere Regel (#295) hat Vorrang: Bei zwei Reserve-Entwürfen
        # gewinnt weiterhin der frische Lauf – nicht der Bestand.
        kopf = ("---\ntitle: Probe\ndate: 2026-10-05T06:00:00Z\n"
                "draft: true\nreserve: true\n---\n")
        self._commit(self.bot_a, self.SLUG, kopf + "A: stale\n", "A: reserve")
        self.assertEqual(self.run_sync(["--push-only"], repo=self.bot_a).returncode, 0)
        self._commit(self.bot_b, self.SLUG, kopf + "B: frisch\n", "B: reserve")

        res = self.run_sync(["--push-only"], env_extra=self._policy())
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("B: frisch", self.origin_read(self.SLUG))
        self.assertEqual(self._nachheil_log(), [],
                         "Reserve-Kandidaten brauchen keine Nachheilung")


class ReserveSnapshotKonfliktTests(GitSyncTestBase):
    """#634: binary snapshots still sync, but corrupt evidence never does."""

    def setUp(self):
        super().setUp()
        attributes = "\n".join(
            f"data/reserve-{name}.json merge=binary"
            for name in ("readiness", "custody", "quarantine", "intake", "janitor-state")) + "\n"
        self._commit(self.bot_a, ".gitattributes", attributes, "snapshot policy")
        result = self.run_sync(["--push-only"], repo=self.bot_a)
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        subprocess.run(["git", "-C", str(self.bot_b), "pull", "-q", "--ff-only"], check=True)

    def _compete(self, name, older, newer):
        path = f"data/reserve-{name}.json"
        self._commit(self.bot_a, path, older, "older snapshot")
        result = self.run_sync(["--push-only"], repo=self.bot_a)
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self._commit(self.bot_b, path, newer, "newer snapshot")
        result = self.run_sync(["--push-only"])
        return path, result

    def test_readiness_chooses_one_complete_snapshot(self):
        older = '{"ready": 6, "generated_at": "old"}\n'
        newer = '{"ready": 4, "generated_at": "new"}\n'
        path, result = self._compete("readiness", older, newer)
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertEqual(newer, self.origin_read(path))

    def test_custody_preserves_distinct_identities_and_latest_entry(self):
        import json
        older = {"a": {"slug": "a", "zuletzt_im_pool": "2026-10-07"},
                 "shared": {"slug": "old", "zuletzt_im_pool": "2026-10-07"}}
        newer = {"b": {"slug": "b", "zuletzt_im_pool": "2026-10-08"},
                 "shared": {"slug": "new", "zuletzt_im_pool": "2026-10-08"}}
        path, result = self._compete("custody", json.dumps(older), json.dumps(newer))
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        actual = json.loads(self.origin_read(path))
        self.assertEqual({"a", "b", "shared"}, set(actual))
        self.assertEqual("new", actual["shared"]["slug"])

    def test_quarantine_counts_distinct_runs_of_the_same_finding_once(self):
        import json
        older = {"a": {"signatur": "same", "hits": 2, "laeufe": ["10", "11"],
                       "first": "2026-10-06", "last": "2026-10-07"}}
        newer = {"a": {"signatur": "same", "hits": 2, "laeufe": ["11", "12"],
                       "first": "2026-10-07", "last": "2026-10-08"}}
        path, result = self._compete("quarantine", json.dumps(older), json.dumps(newer))
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        actual = json.loads(self.origin_read(path))["a"]
        self.assertEqual(["10", "11", "12"], actual["laeufe"])
        self.assertEqual(3, actual["hits"])
        self.assertEqual("2026-10-06", actual["first"])
        self.assertEqual("2026-10-08", actual["last"])

    def test_new_quarantine_finding_does_not_inherit_old_hits(self):
        import json
        older = {"a": {"signatur": "old", "hits": 5, "laeufe": ["10"], "last": "2026-10-07"}}
        newer = {"a": {"signatur": "new", "hits": 1, "laeufe": ["12"], "last": "2026-10-08"}}
        path, result = self._compete("quarantine", json.dumps(older), json.dumps(newer))
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertEqual(newer, json.loads(self.origin_read(path)))

    def test_corrupt_memory_or_certificate_is_not_pushed_or_silently_emptied(self):
        for name in ("custody", "quarantine", "readiness", "intake", "janitor-state"):
            with self.subTest(name=name):
                older = '{"a": {"last": "2026-10-07"}}\n'
                newer = '{"a": {"hits": 1, "hits": 2}}\n'
                path, result = self._compete(name, older, newer)
                self.assertNotEqual(0, result.returncode, result.stdout + result.stderr)
                self.assertEqual(older, self.origin_read(path))
                self.assertEqual(newer, (self.bot_b / path).read_text())
                # The failed local commit belongs to this test, not the next
                # synthetic race. Reset only the sandbox clone to its remote.
                subprocess.run(["git", "-C", str(self.bot_b), "reset", "--hard", "origin/main"],
                               check=True, capture_output=True)


    def test_intake_unions_complete_provenance_events_without_collapsing_repeat_adoption(self):
        import json
        shared = {"slug": "a", "datum": "2026-10-07", "grund": "triage"}
        older = {"uebernahmen": [shared, {"slug": "b", "datum": "2026-10-07", "grund": "proof"}]}
        newer = {"uebernahmen": [shared, {"slug": "a", "datum": "2026-10-08", "grund": "recovery"},
                                 {**shared, "quelle": "second independent provenance"}]}
        path, result = self._compete("intake", json.dumps(older), json.dumps(newer))
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        merged = json.loads(self.origin_read(path))["uebernahmen"]
        self.assertEqual(4, len(merged))
        self.assertEqual(1, merged.count(shared))
        self.assertIn(newer["uebernahmen"][2], merged)
        self.assertIn(older["uebernahmen"][1], merged)

    def test_intake_bad_event_is_not_dropped_to_salvage_the_push(self):
        import json
        older = {"uebernahmen": [{"slug": "a", "datum": "2026-10-07", "grund": "triage"}]}
        newer = {"uebernahmen": ["invalid-event"]}
        path, result = self._compete("intake", json.dumps(older), json.dumps(newer))
        self.assertNotEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertEqual(older, json.loads(self.origin_read(path)))
        self.assertEqual(newer, json.loads((self.bot_b / path).read_text()))

    def test_janitor_counter_unions_only_distinct_same_finding_runs(self):
        import json
        older = {"a": {"signatur": "same", "hits": 2, "laeufe": ["10", "11"],
                       "first": "2026-10-06", "last": "2026-10-07"}}
        newer = {"a": {"signatur": "same", "hits": 2, "laeufe": ["11", "12"],
                       "first": "2026-10-07", "last": "2026-10-08"}}
        path, result = self._compete("janitor-state", json.dumps(older), json.dumps(newer))
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        merged = json.loads(self.origin_read(path))["a"]
        self.assertEqual(3, merged["hits"])
        self.assertEqual(["10", "11", "12"], merged["laeufe"])
        self.assertEqual("2026-10-06", merged["first"])

    def test_janitor_new_finding_cannot_inherit_old_deletion_hits(self):
        import json
        older = {"a": {"signatur": "old", "hits": 5, "laeufe": ["10"], "last": "2026-10-07"}}
        newer = {"a": {"signatur": "new", "hits": 1, "laeufe": ["12"], "last": "2026-10-08"}}
        path, result = self._compete("janitor-state", json.dumps(older), json.dumps(newer))
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertEqual(newer, json.loads(self.origin_read(path)))


class ReservePoolKonflikt661Tests(GitSyncTestBase):
    """Issue #661 (08.10.2026): Die Content-Reserve verliert ihren Pool-Stand
    Nacht für Nacht am Rebase – zehn von zwölf Läufen rot.

    Zwei Klassen sind entscheidbar, OHNE dass auf main etwas verloren geht:
      a) main kennt den Pfad nicht mehr (Janitor, Umbenennung) → der Entwurf
         des laufenden Reserve-Laufs gewinnt,
      b) main hat den Kandidaten veröffentlicht → die LIVE-Fassung gewinnt.
    Beide sind OPT-IN (`GIT_SYNC_RESERVE_POLICY=reserve-verwaltet`, gesetzt
    von content-reserve.yml) und setzen zwingend voraus, dass die BASIS ein
    Reserve-Entwurf war. LIVE-Content und Hand-Entwürfe bleiben ein harter
    Stopp – auch mit eingeschalteter Politik.
    """

    ALT = "content/posts/2026-10-07-alpha-probe/index.md"
    NEU = "content/posts/2026-10-08-alpha-probe/index.md"
    SLUG = "content/posts/2026-10-07-beta-probe/index.md"
    POLITIK = {"GIT_SYNC_RESERVE_POLICY": "reserve-verwaltet"}

    @staticmethod
    def _entwurf(slug_titel, draft=True, reserve=True):
        kopf = ("---\n"
                f"title: {slug_titel}\n"
                "date: 2026-10-07T10:00:00Z\n"
                f"draft: {'true' if draft else 'false'}\n")
        if reserve:
            kopf += "reserve: true\n"
        return kopf + "---\n\nText\n"

    def _beide_seiten_legen_los(self):
        """Gemeinsame Basis: beide Klone kennen den Reserve-Entwurf.

        Ohne diesen Abgleich entstünde ein add/add-Konflikt OHNE Basis
        (Stufe 1) – eine andere Klasse als die hier geprüfte.
        """
        self._commit(self.bot_a, self.ALT, self._entwurf("Alpha"), "basis: alpha")
        self._commit(self.bot_a, self.SLUG, self._entwurf("Beta"), "basis: beta")
        self.assertEqual(self.run_sync(["--push-only"], repo=self.bot_a).returncode, 0)
        subprocess.run(["git", "-C", str(self.bot_b), "pull", "-q", "--rebase"],
                       check=True, capture_output=True)

    def test_auf_main_geloeschter_entwurf_heilt_mit_reserve_politik(self):
        self._beide_seiten_legen_los()
        # main: Janitor mustert den Kandidaten aus …
        subprocess.run(["git", "-C", str(self.bot_a), "rm", "-r", "-q",
                        "content/posts/2026-10-07-alpha-probe"], check=True)
        subprocess.run(["git", "-C", str(self.bot_a), "commit", "-q", "-m",
                        "A: janitor"], check=True)
        self.assertEqual(self.run_sync(["--push-only"], repo=self.bot_a).returncode, 0)
        # … der Reserve-Lauf hat ihn umbenannt (Datums-Lift) und veredelt.
        subprocess.run(["git", "-C", str(self.bot_b), "mv",
                        "content/posts/2026-10-07-alpha-probe",
                        "content/posts/2026-10-08-alpha-probe"], check=True)
        (self.bot_b / self.NEU).write_text(self._entwurf("Alpha B"), encoding="utf-8")
        subprocess.run(["git", "-C", str(self.bot_b), "commit", "-q", "-am",
                        "B: lift + veredelung"], check=True)

        res = self.run_sync(["--push-only"], env_extra=self.POLITIK)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("Pool-Stand gewinnt", res.stdout)
        self.assertIn("Alpha B", self.origin_read(self.NEU))

    def test_dieselbe_klasse_bleibt_harter_stopp_ohne_politik(self):
        """Ohne Opt-in bleibt die Politik aus – die Diagnose nennt die Klasse."""
        self._beide_seiten_legen_los()
        subprocess.run(["git", "-C", str(self.bot_a), "rm", "-r", "-q",
                        "content/posts/2026-10-07-alpha-probe"], check=True)
        subprocess.run(["git", "-C", str(self.bot_a), "commit", "-q", "-m",
                        "A: janitor"], check=True)
        self.assertEqual(self.run_sync(["--push-only"], repo=self.bot_a).returncode, 0)
        subprocess.run(["git", "-C", str(self.bot_b), "mv",
                        "content/posts/2026-10-07-alpha-probe",
                        "content/posts/2026-10-08-alpha-probe"], check=True)
        (self.bot_b / self.NEU).write_text(self._entwurf("Alpha B"), encoding="utf-8")
        subprocess.run(["git", "-C", str(self.bot_b), "commit", "-q", "-am",
                        "B: lift + veredelung"], check=True)

        res = self.run_sync(["--push-only"])
        self.assertEqual(res.returncode, 1, res.stdout + res.stderr)
        self.assertIn("Kein Push", res.stdout + res.stderr)
        # #661: Das Log benennt die KLASSE statt nur den Dateinamen.
        self.assertIn("stufe2=fehlt", res.stdout + res.stderr)

    def test_veroeffentlichter_kandidat_gewinnt_mit_reserve_politik(self):
        self._beide_seiten_legen_los()
        # main veröffentlicht den Kandidaten (Publikationskette) …
        self._commit(self.bot_a, self.SLUG,
                     self._entwurf("Beta live von main", draft=False, reserve=False),
                     "A: veroeffentlicht")
        self.assertEqual(self.run_sync(["--push-only"], repo=self.bot_a).returncode, 0)
        # … der Reserve-Lauf veredelt denselben Entwurf weiter.
        self._commit(self.bot_b, self.SLUG, self._entwurf("Beta veredelt"),
                     "B: veredelt")

        res = self.run_sync(["--push-only"], env_extra=self.POLITIK)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("Veröffentlicht", res.stdout)
        # Ein veröffentlichter Artikel wird NIE überschrieben.
        self.assertIn("Beta live von main", self.origin_read(self.SLUG))

    def test_live_auf_beiden_seiten_bleibt_harter_stopp_trotz_politik(self):
        """Schutzprobe: LIVE-Content bleibt unantastbar, auch mit Opt-in."""
        self._beide_seiten_legen_los()
        self._commit(self.bot_a, self.SLUG,
                     self._entwurf("Beta live A", draft=False, reserve=False),
                     "A: live")
        self.assertEqual(self.run_sync(["--push-only"], repo=self.bot_a).returncode, 0)
        self._commit(self.bot_b, self.SLUG,
                     self._entwurf("Beta live B", draft=False, reserve=False),
                     "B: live")
        res = self.run_sync(["--push-only"], env_extra=self.POLITIK)
        self.assertEqual(res.returncode, 1, res.stdout + res.stderr)
        self.assertIn("Beta live A", self.origin_read(self.SLUG))

    def test_hand_entwurf_ohne_reserve_fahne_bleibt_harter_stopp(self):
        """Schutzprobe: Ohne Reserve-Fahne ist es kein Pool-Eigentum."""
        self._beide_seiten_legen_los()
        self._commit(self.bot_a, self.SLUG, self._entwurf("Beta hand", reserve=False),
                     "A: hand-entwurf")
        self.assertEqual(self.run_sync(["--push-only"], repo=self.bot_a).returncode, 0)
        self._commit(self.bot_b, self.SLUG, self._entwurf("Beta reserve"),
                     "B: veredelt")
        res = self.run_sync(["--push-only"], env_extra=self.POLITIK)
        self.assertEqual(res.returncode, 1, res.stdout + res.stderr)
        self.assertIn("Beta hand", self.origin_read(self.SLUG))


# #900: Wahrheitspflicht für den Reserve-Nachweis.
# Der Stub ersetzt `scripts/reserve_artifacts.py` im synthetischen Repo und
# bildet NUR den einen Vertrag nach: passt die SHA nicht mehr, wird der
# READY-Nachweis zurückgezogen (keine Nachmessung). Die echte Rückzugslogik
# ist in scripts/tests/test_reserve_artifacts.py bewiesen.
RESERVE_STUB = r'''#!/usr/bin/env python3
import hashlib, json, pathlib, sys
if "--probe-fehlt" in sys.argv:
    print("Nachweisprüfung nicht möglich: No module named \'yaml\'")
    sys.exit(2)
cert = pathlib.Path("data/reserve-readiness.json")
data = json.loads(cert.read_text(encoding="utf-8"))
changed = []
for row in data["candidates"]:
    index = pathlib.Path("content/posts") / row["slug"] / "index.md"
    if row["ready"] and hashlib.sha256(index.read_bytes()).hexdigest() != row["sha256"]:
        row["ready"] = False
        changed.append(row["slug"])
if changed:
    data["ready"] = sum(1 for r in data["candidates"] if r["ready"])
    cert.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
print("%d READY-Nachweis(e) zurückgezogen (keine Nachmessung)" % len(changed))
'''

ENTWURF = ("---\ntitle: \"Kandidat\"\ndraft: true\nreserve: true\n---\n\n"
           "Erster Absatz.\n")


class ReserveNachweisWahrheitTests(GitSyncTestBase):
    """#900: Kein Commit trägt einen READY-Nachweis, dessen Bytes er nicht hat.

    Am 30.10.2026 heilte der Pinterest-Watchdog drei zertifizierte Entwürfe
    und committete sie mit `git add -A`. Der Nachweis im selben Commit zeigte
    danach auf Bytes, die es nicht mehr gab – sichtbar wurde das erst im
    nächsten Gate. `git_sync.sh` zieht ihn jetzt zurück, bevor er das
    Repository erreicht.
    """

    SLUG = "content/posts/kandidat/index.md"
    CERT = "data/reserve-readiness.json"

    def _vorbereiten(self, mit_stub=True):
        import hashlib
        import json
        entwurf = ENTWURF.encode("utf-8")
        # Zertifikat belegt einen ÄLTEREN Stand desselben Entwurfs.
        falsche_sha = hashlib.sha256(entwurf + b"\nNachtrag.\n").hexdigest()
        zertifikat = {"target": 6, "ready": 1, "pool_size": 1,
                      "generated_at": "2026-10-30T10:36:34Z",
                      "candidates": [{"slug": "kandidat", "ready": True,
                                      "sha256": falsche_sha}]}
        self._commit(self.bot_b, self.CERT,
                     json.dumps(zertifikat, indent=2) + "\n", "cert")
        self._commit(self.bot_b, self.SLUG, ENTWURF, "kandidat")
        if mit_stub:
            stub = self.bot_b / "scripts" / "reserve_artifacts.py"
            stub.parent.mkdir(parents=True, exist_ok=True)
            stub.write_text(RESERVE_STUB, encoding="utf-8")
            self._commit(self.bot_b, "scripts/reserve_artifacts.py",
                         RESERVE_STUB, "stub")
        self.assertEqual(0, self.run_sync(["--push-only"], repo=self.bot_b).returncode)

    def _nachweis(self):
        import json
        return json.loads(self.origin_read(self.CERT))

    def test_vollmodus_committet_zurueckgezogenen_nachweis_mit(self):
        self._vorbereiten()
        (self.bot_b / self.SLUG).write_text(ENTWURF + "\nTransparenz-Zeile.\n",
                                            encoding="utf-8")
        res = self.run_sync(["chore: Heiler-Lauf", self.SLUG])
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertFalse(self._nachweis()["candidates"][0]["ready"])
        self.assertEqual(0, self._nachweis()["ready"])

    def test_push_only_haengt_die_korrektur_als_eigenen_commit_an(self):
        """Der reale Fall: der Workflow committet selbst (`git add -A`)."""
        self._vorbereiten()
        (self.bot_b / self.SLUG).write_text(ENTWURF + "\nTransparenz-Zeile.\n",
                                            encoding="utf-8")
        subprocess.run(["git", "-C", str(self.bot_b), "add", "-A"], check=True)
        subprocess.run(["git", "-C", str(self.bot_b), "commit", "-q", "-m",
                        "chore: Pinterest-Selbstheilung + Report"], check=True)
        res = self.run_sync(["--push-only"])
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertFalse(self._nachweis()["candidates"][0]["ready"])
        self.assertTrue(any("READY-Nachweise zurückgezogen" in zeile
                            for zeile in self.origin_log()), self.origin_log())

    def test_werkzeug_fehlt_aendert_nichts(self):
        """Exit 2 (PyYAML fehlt) ist ein Werkzeugausfall, kein Befund."""
        self._vorbereiten(mit_stub=False)
        stub = self.bot_b / "scripts" / "reserve_artifacts.py"
        stub.parent.mkdir(parents=True, exist_ok=True)
        stub.write_text(RESERVE_STUB, encoding="utf-8")
        self.assertEqual(0, self.run_sync(["--push-only"], repo=self.bot_b).returncode)
        vorher = self._nachweis()
        (self.bot_b / self.SLUG).write_text(ENTWURF + "\nNachtrag.\n",
                                            encoding="utf-8")
        subprocess.run(["git", "-C", str(self.bot_b), "add", "-A"], check=True)
        subprocess.run(["git", "-C", str(self.bot_b), "commit", "-q", "-m", "bot"], check=True)
        # Der Stub wird über die Umgebung auf Exit 2 geschaltet.
        (self.bot_b / "scripts" / "reserve_artifacts.py").write_text(
            RESERVE_STUB.replace('sys.argv:', '["--probe-fehlt"] + sys.argv:'),
            encoding="utf-8")
        subprocess.run(["git", "-C", str(self.bot_b), "commit", "-q", "-am", "stub2"],
                       check=True)
        res = self.run_sync(["--push-only"])
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("nicht prüfbar", res.stdout)
        self.assertEqual(vorher, self._nachweis(), "Nachweis wurde trotz Ausfall verändert")


class TestPushHaertung1244(GitSyncTestBase):
    """Härtung #1244–#1246: Schutz-Codes, HTTP/1.1-Fallback, Push-Rennen, Redaktion."""

    def _hook(self, text: str) -> None:
        hook = self.origin / "hooks" / "pre-receive"
        hook.write_text("#!/usr/bin/env bash\n" + text + "\nexit 1\n", encoding="utf-8")
        hook.chmod(0o755)

    def _commit_b(self) -> None:
        (self.bot_b / "probe.txt").write_text("neu\n", encoding="utf-8")
        subprocess.run(["git", "-C", str(self.bot_b), "add", "probe.txt"], check=True)
        subprocess.run(["git", "-C", str(self.bot_b), "commit", "-q", "-m", "probe"],
                       check=True)

    def test_push_protection_und_gh001_sind_schutz_ohne_retry(self):
        for code in ("GH001: Large files detected", "GH007: Your push would publish",
                     "Push cannot contain secrets (push protection)"):
            with self.subTest(code=code):
                self._hook(f'echo "remote: error: {code}" >&2')
                self._commit_b()
                res = self.run_sync(["--push-only"], repo=self.bot_b,
                                    env_extra={"GIT_SYNC_TRIES": "5"})
                self.assertEqual(res.returncode, 1)
                self.assertIn("Ursache: schutz", res.stdout + res.stderr)
                self.assertNotIn("Versuch 2/5", res.stdout + res.stderr)
                subprocess.run(["git", "-C", str(self.bot_b), "reset", "-q", "--hard", "HEAD~1"],
                               check=True)

    def test_push_transient_aktiviert_http11_und_schwaerzt_token(self):
        real_git = subprocess.run(
            ["which", "git"], capture_output=True, text=True, check=True
        ).stdout.strip()
        bin_dir = Path(self.tmp.name) / "fakebin"
        bin_dir.mkdir(exist_ok=True)
        shim = bin_dir / "git"
        shim.write_text(
            "#!/usr/bin/env bash\n"
            'if [ "${1:-}" = "push" ]; then\n'
            '  echo "fatal: unable to access \'https://x-access-token:ghs_GEHEIM123456@github.com/o/r.git/\': HTTP 502" >&2\n'
            "  exit 128\n"
            "fi\n"
            f'exec "{real_git}" "$@"\n',
            encoding="utf-8",
        )
        shim.chmod(0o755)
        self._commit_b()
        res = self.run_sync(
            ["--push-only"],
            repo=self.bot_b,
            env_extra={"GIT_SYNC_TRIES": "2", "PATH": f"{bin_dir}:{os.environ['PATH']}"},
        )
        out = res.stdout + res.stderr
        self.assertEqual(res.returncode, 1)
        self.assertIn("zuletzt: netzwerk", out)
        self.assertNotIn("ghs_GEHEIM123456", out)
        self.assertIn("[redacted]", out)
        self.assertIn("HTTP 502", out)
        http_ver = subprocess.run(
            ["git", "-C", str(self.bot_b), "config", "--get", "http.version"],
            capture_output=True, text=True, check=True,
        ).stdout.strip()
        self.assertEqual(http_ver, "HTTP/1.1")

    def test_push_rennen_wird_als_eigene_klasse_gemeldet(self):
        real_git = subprocess.run(
            ["which", "git"], capture_output=True, text=True, check=True
        ).stdout.strip()
        bin_dir = Path(self.tmp.name) / "fakebin_race"
        bin_dir.mkdir(exist_ok=True)
        shim = bin_dir / "git"
        shim.write_text(
            "#!/usr/bin/env bash\n"
            'if [ "${1:-}" = "push" ]; then\n'
            '  echo " ! [rejected] HEAD -> main (fetch first)" >&2\n'
            '  echo "error: failed to push some refs" >&2\n'
            "  exit 1\n"
            "fi\n"
            f'exec "{real_git}" "$@"\n',
            encoding="utf-8",
        )
        shim.chmod(0o755)
        self._commit_b()
        res = self.run_sync(
            ["--push-only"],
            repo=self.bot_b,
            env_extra={"GIT_SYNC_TRIES": "2", "PATH": f"{bin_dir}:{os.environ['PATH']}"},
        )
        out = res.stdout + res.stderr
        self.assertEqual(res.returncode, 1)
        self.assertIn("zuletzt: push_rennen", out)


class AutostashRestTests(GitSyncTestBase):
    """21.12.2026 (WF-AFEB / #1350): Ein Rest im Baum darf den Tagesertrag nicht kosten.

    BEFUND: Der Faktenfrische-Lauf 50798499224 hatte Recherche, Fachprüfung und
    F4-Autopilot vollständig erledigt und verlor am Ende alles an einem
    Autostash-Konflikt („Kein Push"). `main` alterte weiter, die
    Release-Scorecard maß am nächsten Tag dieselben 49 blockierten Artikel und
    blieb rot – obwohl die Ursache an diesem Tag bereits behoben war.

    Der Test hält beide Seiten des Vertrags fest: Der Commit (der Auftrag)
    landet, der Rest (kein Auftrag) bleibt BEWEISBAR im Stash, und der Baum ist
    danach sauber – keine Konfliktmarker, die Notbremsen oder Folgeschritte
    blockieren. Genau dieser Fall trat auch mit Git 2.39 (CI) auf, das den
    gescheiterten Autostash mit Exit 0 meldet.
    """

    def test_autostash_konflikt_kostet_den_push_nicht(self):
        # Ein paralleler Bot schreibt dieselbe Zeile auf origin …
        self._commit(self.bot_a, "README.md", "# Start\n\nparallel\n", "A: parallel")
        subprocess.run(["git", "-C", str(self.bot_a), "push", "-q", "origin", "main"],
                       check=True)
        # … Klon B hat dazu einen UNCOMMITTETEN Rest (kein Auftrag dieses Commits)
        (self.bot_b / "README.md").write_text("# Start\n\nlokal-rest\n", encoding="utf-8")
        # … und den eigentlichen Auftrag, den git_sync committen soll.
        (self.bot_b / "FOO-REPORT.md").write_text("# Report\n", encoding="utf-8")

        res = self.run_sync(["chore: Tagesertrag", "FOO-REPORT.md"])
        out = res.stdout + res.stderr
        self.assertEqual(res.returncode, 0, out)
        # Der Auftrag ist auf origin angekommen – vorher verlor genau das der Lauf.
        self.assertIn("FOO-REPORT.md", self.origin_files())
        self.assertIn("chore: Tagesertrag", self.origin_log())
        # Der Rest ist NICHT verloren: er liegt im Stash und wird benannt.
        stash = subprocess.run(["git", "-C", str(self.bot_b), "stash", "list"],
                               capture_output=True, text=True, check=True).stdout
        self.assertIn("stash@{0}", stash)
        self.assertIn("Reständer", out)
        # Der Baum ist sauber – kein Konfliktmarker, kein unmerged Pfad.
        self.assertNotIn("<<<<<<<", (self.bot_b / "README.md").read_text(encoding="utf-8"))
        status = subprocess.run(["git", "-C", str(self.bot_b), "status", "--porcelain"],
                                capture_output=True, text=True, check=True).stdout
        self.assertEqual(status.strip(), "", f"Baum nicht sauber: {status!r}")
        # Der parallele Stand gilt (die Reständer waren kein Auftrag).
        self.assertIn("parallel", (self.bot_b / "README.md").read_text(encoding="utf-8"))



if __name__ == "__main__":
    unittest.main()
