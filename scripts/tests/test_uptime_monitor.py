"""#1442: echte Workflow-Shell offline gegen Transport-/GitHub-Fehler prüfen."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

import yaml

ROOT = Path(__file__).resolve().parents[2]


class UptimeMonitorTests(unittest.TestCase):
    def setUp(self):
        self.workflow = yaml.safe_load(
            (ROOT / ".github/workflows/uptime-monitor.yml").read_text())
        self.steps = self.workflow["jobs"]["check"]["steps"]
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.home = Path(self.tmp.name)
        self.env = dict(os.environ, PATH=str(self.home) + os.pathsep + os.environ["PATH"],
                        GITHUB_ENV=str(self.home / "github-env"),
                        CALLS=str(self.home / "calls"), GH_REPO="owner/repo",
                        FAILED=" https://example.invalid/(HTTP 503)")

    def mock(self, name, body):
        path = self.home / name
        path.write_text("#!/bin/bash\n" + body)
        path.chmod(0o755)

    def run_step(self, index):
        return subprocess.run(["bash", "-e", "-o", "pipefail", "-c",
                               self.steps[index]["run"]], env=self.env,
                              cwd=self.home, capture_output=True, text=True, timeout=10)

    def test_repo_ohne_checkout_explizit(self):
        self.assertEqual(self.workflow["env"]["GH_REPO"], "${{ github.repository }}")

    def test_transportfehler_werden_alle_gemeldet(self):
        self.mock("curl", 'echo 000; exit 6\n')
        result = self.run_step(0)
        self.assertEqual(result.returncode, 0, result.stderr)
        report = (self.home / "github-env").read_text()
        self.assertEqual(report.count("Transportfehler"), 3)

    def test_http_fehler_werden_gemeldet(self):
        self.mock("curl", 'printf 503\n')
        self.assertEqual(self.run_step(0).returncode, 0)
        self.assertEqual((self.home / "github-env").read_text().count("HTTP 503"), 3)

    def test_gesunde_site_setzt_keinen_alarm(self):
        self.mock("curl", '''while [ "$#" -gt 0 ]; do
  if [ "$1" = "-o" ]; then shift; echo FranksFinanzcheck > "$1"; fi
  shift
done
printf 200
''')
        self.assertEqual(self.run_step(0).returncode, 0)
        self.assertFalse((self.home / "github-env").exists())

    def test_inhalt_fehlt_trotz_http_200(self):
        self.mock("curl", '''while [ "$#" -gt 0 ]; do
  if [ "$1" = "-o" ]; then shift; echo Wartungsseite > "$1"; fi
  shift
done
printf 200
''')
        self.assertEqual(self.run_step(0).returncode, 0)
        self.assertEqual((self.home / "github-env").read_text().count("Inhalt fehlt"), 3)

    def test_issue_erstellung_fehler_bleibt_rot(self):
        self.mock("gh", '''if [ "$2" = create ]; then exit 1; fi
''')
        self.assertNotEqual(self.run_step(2).returncode, 0)

    def test_label_idempotent_und_fehler_sichtbar(self):
        self.mock("gh", 'printf "%s\\n" "$*" >> "$CALLS"; exit 1\n')
        self.assertNotEqual(self.run_step(1).returncode, 0)
        self.assertIn("--force", (self.home / "calls").read_text())

    def test_issue_liste_fehler_erzeugt_keine_duplikate(self):
        self.mock("gh", '''echo "$*" >> "$CALLS"
if [ "$2" = list ]; then exit 1; fi
''')
        for index in (2, 3):
            with self.subTest(index=index):
                (self.home / "calls").unlink(missing_ok=True)
                self.assertNotEqual(self.run_step(index).returncode, 0)
                calls = (self.home / "calls").read_text()
                self.assertNotIn("issue create", calls)
                self.assertNotIn("issue close", calls)

    def test_ausfall_erstellt_issue(self):
        self.mock("gh", 'echo "$*" >> "$CALLS"\n')
        self.assertEqual(self.run_step(2).returncode, 0)
        self.assertIn("issue create", (self.home / "calls").read_text())

    def test_wiederholter_ausfall_kommentiert_statt_duplikat(self):
        self.mock("gh", '''echo "$*" >> "$CALLS"
if [ "$2" = list ]; then echo 42; fi
''')
        self.assertEqual(self.run_step(2).returncode, 0)
        calls = (self.home / "calls").read_text()
        self.assertIn("issue comment 42", calls)
        self.assertNotIn("issue create", calls)

    def test_erholung_nur_nach_erfolgreicher_pruefung(self):
        self.assertEqual(self.steps[3]["if"], "success() && env.FAILED == ''")
        self.mock("gh", '''echo "$*" >> "$CALLS"
if [ "$2" = list ]; then echo 42; fi
''')
        self.assertEqual(self.run_step(3).returncode, 0)
        self.assertIn("issue close 42", (self.home / "calls").read_text())

    # KI-Autopilot (06.12.2026): Cloudflare-Bot-Abfrage ist kein Ausfall,
    # und derselbe Befund wird nicht alle 30 Minuten kommentiert.
    def _curl_mit_kopf(self, code, kopfzeile):
        self.mock("curl", f'''while [ "$#" -gt 0 ]; do
  if [ "$1" = "-D" ]; then shift; printf '%s\\r\\n' "HTTP/2 {code}" "{kopfzeile}" > "$1"; fi
  if [ "$1" = "-o" ]; then shift; echo "Just a moment" > "$1"; fi
  shift
done
printf {code}
''')

    def test_cloudflare_bot_abfrage_ist_kein_ausfall(self):
        self._curl_mit_kopf(403, "cf-mitigated: challenge")
        result = self.run_step(0)
        self.assertEqual(result.returncode, 0, result.stderr)
        env = (self.home / "github-env").read_text()
        self.assertNotIn("FAILED=", env)
        self.assertEqual(env.count("https://franksfinanzcheck.de/"), 3)
        self.assertIn("BOTSCHUTZ=", env)

    def test_harte_sperre_bleibt_alarm(self):
        self._curl_mit_kopf(403, "server: cloudflare")
        self.assertEqual(self.run_step(0).returncode, 0)
        self.assertEqual((self.home / "github-env").read_text().count("HTTP 403"), 3)

    def test_gleicher_befund_kein_kommentar_unter_24h(self):
        self.mock("gh", '''echo "$*" >> "$CALLS"
if [ "$2" = list ]; then echo 42; fi
if [ "$2" = view ]; then
  case "$*" in
    *createdAt*) date -u -d "-2 hours" +%Y-%m-%dT%H:%M:%SZ ;;
    *) echo "weiterhin gestoert: https://example.invalid/(HTTP 503)" ;;
  esac
fi
''')
        self.assertEqual(self.run_step(2).returncode, 0)
        self.assertNotIn("issue comment", (self.home / "calls").read_text())

    def test_gleicher_befund_nach_24h_wird_kommentiert(self):
        self.mock("gh", '''echo "$*" >> "$CALLS"
if [ "$2" = list ]; then echo 42; fi
if [ "$2" = view ]; then
  case "$*" in
    *createdAt*) date -u -d "-30 hours" +%Y-%m-%dT%H:%M:%SZ ;;
    *) echo "weiterhin gestoert: https://example.invalid/(HTTP 503)" ;;
  esac
fi
''')
        self.assertEqual(self.run_step(2).returncode, 0)
        self.assertIn("issue comment 42", (self.home / "calls").read_text())

    def test_erholung_bei_botschutz_erklaert_den_grund(self):
        self.env["FAILED"] = ""
        self.env["BOTSCHUTZ"] = " https://franksfinanzcheck.de/"
        self.mock("gh", '''echo "$*" >> "$CALLS"
if [ "$2" = list ]; then echo 42; fi
''')
        self.assertEqual(self.run_step(3).returncode, 0)
        calls = (self.home / "calls").read_text()
        self.assertIn("issue close 42", calls)
        self.assertIn("cf-mitigated", calls)


if __name__ == "__main__":
    unittest.main()
