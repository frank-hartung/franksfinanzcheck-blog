#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Vertragstests der Abhängigkeits-Wache.

WARUM DIESE TESTS EXISTIEREN (24.10.2026)
-----------------------------------------
Die Wache entstand aus einem Widerspruch: GitHub meldete 58 offene
Schwachstellen, der ausgelieferte Bestand war nach vollständiger Prüfung
sauber. Ein Werkzeug, das diesen Widerspruch auflösen soll, darf nicht
nur „grün" können. Diese Tests halten deshalb drei Zusagen fest:

1. JEDE REGEL FEUERT. Für A1–A6 gibt es einen vergifteten Baum, in dem
   genau die zuständige Regel anschlägt.
2. KEINE REGEL FEUERT OHNE ANLASS. Ein sauberer Baum bleibt grün, eine
   leere Advisory-Quelle erzeugt keinen Treffer.
3. DER BESTAND BLEIBT SAUBER. Der echte Repo-Baum wird bei jedem Lauf
   geprüft. Fällt jemand auf einen Versions-Range zurück, wird dieser
   Test rot – nicht erst der Alert in der Security-Tab.
"""

from __future__ import annotations

import io
import json
import tempfile
import datetime
import unittest
import urllib.parse
from pathlib import Path
from unittest.mock import patch

from scripts import abhaengigkeits_wache as wache

ROOT = Path(__file__).resolve().parents[2]


class ParserRequirementsTest(unittest.TestCase):
    def test_pin_mit_hash_und_fortsetzung(self) -> None:
        text = (
            "Pillow==13.0.0 \\\n"
            "    --hash=sha256:aaaa \\\n"
            "    --hash=sha256:bbbb\n"
        )
        (anforderung,) = wache.parse_requirements(text)
        self.assertEqual(anforderung.name, "Pillow")
        self.assertEqual(anforderung.version, "13.0.0")
        self.assertEqual(anforderung.herkunft, "pin")
        self.assertEqual(anforderung.zeile, 1)

    def test_bereich_und_ungepinnt(self) -> None:
        anforderungen = {a.name: a for a in wache.parse_requirements("a>=1.2\nb\n")}
        self.assertEqual(anforderungen["a"].herkunft, "range")
        self.assertEqual(anforderungen["a"].version, "1.2")
        self.assertEqual(anforderungen["b"].herkunft, "range")
        self.assertEqual(anforderungen["b"].version, "")

    def test_extras_marker_und_kommentar(self) -> None:
        (anforderung,) = wache.parse_requirements(
            'requests[security,socks]==2.34.2 ; python_version >= "3.10"  # fest\n'
        )
        self.assertEqual(anforderung.name, "requests")
        self.assertEqual(anforderung.version, "2.34.2")

    def test_url_und_include_werden_ignoriert(self) -> None:
        text = "-r other.txt\nhttps://example.org/x-1.0.tar.gz\ngit+https://example.org/x.git\n"
        self.assertEqual(wache.parse_requirements(text), [])

    def test_named_direct_url_wheel_is_exact_pin(self) -> None:
        (anforderung,) = wache.parse_requirements(
            "pillow @ https://example.org/pillow-13.0.1-cp312-cp312-linux_x86_64.whl\n"
        )
        self.assertEqual(anforderung.name, "pillow")
        self.assertEqual(anforderung.version, "13.0.1")
        self.assertEqual(anforderung.herkunft, "pin")

    def test_named_direct_url_without_version_is_not_a_pin(self) -> None:
        (anforderung,) = wache.parse_requirements(
            "demo @ https://example.org/demo.whl\n"
        )
        self.assertEqual(anforderung.version, "")
        self.assertEqual(anforderung.herkunft, "range")

    def test_mixed_version_and_direct_url_is_not_a_pin(self) -> None:
        (anforderung,) = wache.parse_requirements(
            "pillow==13.0.1 @ https://example.org/pillow-13.0.1-cp312-cp312-linux_x86_64.whl\n"
        )
        self.assertEqual(anforderung.version, "")
        self.assertEqual(anforderung.herkunft, "range")

    def test_wildcard_pin_ist_ein_bereich(self) -> None:
        (anforderung,) = wache.parse_requirements("pyyaml==6.0.*\n")
        self.assertEqual(anforderung.herkunft, "range")


class ParserLockfileTest(unittest.TestCase):
    def test_pakete_und_scopes(self) -> None:
        lock = {
            "lockfileVersion": 3,
            "packages": {
                "": {"name": "x", "version": "1.0.0"},
                "node_modules/a": {"version": "2.0.0"},
                "node_modules/@scope/b": {"name": "@scope/b", "version": "3.1.4"},
                "node_modules/link": {"link": True},
                "node_modules/ohne-version": {"resolved": "file:x"},
            },
        }
        gefunden = {a.name: a.version for a in wache.parse_lockfile(json.dumps(lock))}
        self.assertEqual(gefunden, {"a": "2.0.0", "@scope/b": "3.1.4"})

    def test_kaputtes_json_ist_stoerung(self) -> None:
        with self.assertRaises(wache.Stoerung):
            wache.parse_lockfile("{", "package-lock.json")


class ParserWorkflowTest(unittest.TestCase):
    def test_sha_mit_versionskommentar(self) -> None:
        text = "      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1\n"
        (anforderung,) = wache.parse_workflow(text)
        self.assertEqual(anforderung.oekosystem, "actions")
        self.assertEqual(anforderung.name, "actions/checkout")
        self.assertEqual(anforderung.version, "7.0.1")
        self.assertEqual(anforderung.herkunft, "action")

    def test_lokale_action_und_docker_werden_ignoriert(self) -> None:
        text = "      - uses: ./.github/actions/hugo-build\n      - uses: docker://alpine:3.20\n"
        self.assertEqual(wache.parse_workflow(text), [])

    def test_tag_referenz_ist_kein_pin(self) -> None:
        (anforderung,) = wache.parse_workflow("      - uses: owner/action@v3 # v3.1.0\n")
        self.assertEqual(anforderung.herkunft, "range")


class StrukturRegelnTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def schreibe(self, pfad: str, inhalt: str) -> None:
        ziel = self.root / pfad
        ziel.parent.mkdir(parents=True, exist_ok=True)
        ziel.write_text(inhalt, encoding="utf-8")

    def regeln(self) -> list[str]:
        return [b.regel for b in wache.pruefe_struktur(self.root)]

    def test_sauberer_baum_ist_gruen(self) -> None:
        self.schreibe("requirements-ci.in", "pillow==13.0.0\n")
        self.schreibe("requirements-ci.txt", "pillow==13.0.0 \\\n    --hash=sha256:aa\n")
        self.schreibe("requirements-werkbank.txt", "crawl4ai==0.9.5\n")
        self.schreibe("package.json", json.dumps({"devDependencies": {"x": "1.0.0"}}))
        self.schreibe(
            "package-lock.json",
            json.dumps({"lockfileVersion": 3, "packages": {"": {}, "node_modules/x": {"version": "1.0.0"}}}),
        )
        self.schreibe(
            ".github/workflows/w.yml",
            "      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1\n",
        )
        self.schreibe("tools/n8n/docker-compose.yml", "    image: n8nio/n8n:2.43.5\n")
        self.assertEqual(wache.pruefe_struktur(self.root), [])

    def test_a1_ungepinnte_anforderung(self) -> None:
        self.schreibe("requirements-werkbank.txt", "crawl4ai>=0.9.4\ncomposio\n")
        befunde = wache.pruefe_struktur(self.root)
        self.assertEqual([b.regel for b in befunde], [wache.REGEL_PIN, wache.REGEL_PIN])
        self.assertTrue(all(b.schwere == wache.SCHWERE_FEHLER for b in befunde))

    def test_a2_ssot_drift(self) -> None:
        self.schreibe("requirements-ci.in", "pillow==13.0.0\n")
        self.schreibe("requirements-ci.txt", "pillow==12.3.0 \\\n    --hash=sha256:aa\n")
        befunde = wache.pruefe_struktur(self.root)
        self.assertEqual([b.regel for b in befunde], [wache.REGEL_SSOT])

    def test_a2_fehlende_zeile_im_lock(self) -> None:
        self.schreibe("requirements-ci.in", "pillow==13.0.0\n")
        self.schreibe("requirements-ci.txt", "pypdf==6.21.2 \\\n    --hash=sha256:aa\n")
        befunde = wache.pruefe_struktur(self.root)
        self.assertIn(wache.REGEL_SSOT, [b.regel for b in befunde])

    def test_a2_direkt_url_lock_bleibt_mit_quelle_synchron(self) -> None:
        self.schreibe("requirements-ci.in", "pillow==13.0.1\n")
        self.schreibe(
            "requirements-ci.txt",
            "pillow @ https://example.org/pillow-13.0.1-cp312-cp312-linux_x86_64.whl\n",
        )
        self.assertEqual(wache.pruefe_struktur(self.root), [])

    def test_a3_manifest_ohne_lock(self) -> None:
        self.schreibe("cloudflare/x/package.json", json.dumps({"devDependencies": {"wrangler": "4.0.0"}}))
        befunde = wache.pruefe_struktur(self.root)
        self.assertEqual([b.regel for b in befunde], [wache.REGEL_LOCK])
        self.assertEqual(befunde[0].schwere, wache.SCHWERE_WARNUNG)

    def test_a4_action_ohne_sha_und_ohne_kommentar(self) -> None:
        self.schreibe(".github/workflows/w.yml", "      - uses: owner/action@v3\n")
        befunde = wache.pruefe_struktur(self.root)
        self.assertEqual({b.regel for b in befunde}, {wache.REGEL_AKTION})
        # beides: bewegliche Referenz (Fehler) und fehlender Kommentar (Warnung)
        self.assertEqual({b.schwere for b in befunde}, {wache.SCHWERE_FEHLER, wache.SCHWERE_WARNUNG})

    def test_a5_bewegliches_image(self) -> None:
        self.schreibe("tools/n8n/docker-compose.yml", "    image: n8nio/n8n\n")
        befunde = wache.pruefe_struktur(self.root)
        self.assertEqual([b.regel for b in befunde], [wache.REGEL_DOCKER])

    def test_a6_doppelte_version(self) -> None:
        self.schreibe("requirements-hugo.txt", "hugo==0.164.0\nhugo==0.168.0\n")
        befunde = wache.pruefe_struktur(self.root)
        self.assertEqual([b.regel for b in befunde], [wache.REGEL_MEHRFACH])

    def test_a6_pypi_aliases_zaehlen_als_dasselbe_paket(self) -> None:
        self.schreibe(
            "requirements-poppy.txt",
            "lxml_html_clean==0.4.6\nlxml-html-clean==0.4.7\n",
        )
        befunde = wache.pruefe_doppelte(self.root)
        self.assertEqual([b.regel for b in befunde], [wache.REGEL_MEHRFACH])

    def test_a9_pypi_alias_unterschreitet_kanonische_sicherheitsgrenze(self) -> None:
        self.schreibe("requirements-poppy.txt", "lxml_html_clean==0.4.6\n")
        self.schreibe(
            wache.SCHUTZ_VERTRAG_PFAD,
            json.dumps(
                {
                    "mindestversionen": {
                        "pip:lxml-html-clean": {
                            "ab": "0.4.7",
                            "ghsa": ["GHSA-5gvf-7wqf-r4cv", "GHSA-vfhw-gfwp-vxfj"],
                        }
                    }
                }
            ),
        )
        befunde = wache.pruefe_untergrenzen(self.root)
        self.assertEqual([b.regel for b in befunde], [wache.REGEL_UNTERGRENZE])
        self.assertIn("lxml_html_clean@0.4.6", befunde[0].text)

    def test_a9_untergrenze_aus_vertrag_und_overrides(self) -> None:
        self.schreibe(
            wache.SCHUTZ_VERTRAG_PFAD,
            json.dumps(
                {
                    "schema": 1,
                    "mindestversionen": {
                        "npm:minimatch": {"ab": "11.0.1", "ghsa": ["GHSA-g3hv-75wg-m249"]},
                    },
                }
            ),
        )
        self.schreibe(
            "package.json",
            json.dumps({"devDependencies": {"x": "1.0.0"}, "overrides": {"glob": ">=14.0.4"}}),
        )
        self.schreibe(
            "package-lock.json",
            json.dumps(
                {
                    "lockfileVersion": 3,
                    "packages": {
                        "": {},
                        "node_modules/x": {"version": "1.0.0"},
                        "node_modules/minimatch": {"version": "10.2.6"},
                        "node_modules/glob": {"version": "13.0.6"},
                    },
                }
            ),
        )
        befunde = wache.pruefe_struktur(self.root)
        self.assertEqual([b.regel for b in befunde], [wache.REGEL_UNTERGRENZE, wache.REGEL_UNTERGRENZE])

    def test_a9_kaputter_vertrag_ist_fehler_statt_freibrief(self) -> None:
        self.schreibe(wache.SCHUTZ_VERTRAG_PFAD, "{ungueltig")
        befunde = wache.pruefe_struktur(self.root)
        self.assertEqual([b.regel for b in befunde], [wache.REGEL_UNTERGRENZE])


class JsonVerfassungTest(unittest.TestCase):
    """Dauerheilung #1545/#1546 (14.12.2026): Ein Merge darf weder ein
    fehlendes Komma noch doppelte Schlüssel in Manifeste schreiben.

    Der Vorfall: Der Squash-Merge von #1545 (lighthouse 13.7.0) traf auf
    #1546 (jsdom 31.0.1) und hinterließ beide Schlüssel zweimal in
    `package.json` und `package-lock.json`. `json.loads` hätte die
    Duplicate-Variante still den letzten Wert genommen – die ältere
    Version wäre weiter ausgeliefert, ohne dass ein Reader es merkt.
    Diese Tests halten den strikten Loader und den
    „Befund statt Absturz"-Vertrag fest.
    """

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def schreibe(self, pfad: str, inhalt: str) -> None:
        ziel = self.root / pfad
        ziel.parent.mkdir(parents=True, exist_ok=True)
        ziel.write_text(inhalt, encoding="utf-8")

    def test_doppelter_schluessel_im_lock_ist_stoerung(self) -> None:
        lock = '{"packages": {"node_modules/x": {"version": "1.0.0", "version": "2.0.0"}}}'
        with self.assertRaises(wache.Stoerung):
            wache.parse_lockfile(lock, "package-lock.json")

    def test_doppelter_schluessel_im_manifest_ist_stoerung(self) -> None:
        with self.assertRaises(wache.Stoerung):
            wache.json_strict('{"dependencies": {"x": "1", "x": "2"}}', "package.json")

    def test_kaputtes_lock_ist_befund_kein_absturz(self) -> None:
        self.schreibe("package.json", json.dumps({"devDependencies": {"a": "1.0.0"}}))
        self.schreibe("package-lock.json", "{")
        befunde = wache.pruefe_struktur(self.root)
        fehler = [b for b in befunde if b.schwere == wache.SCHWERE_FEHLER]
        self.assertEqual([b.regel for b in fehler], [wache.REGEL_LOCK])
        self.assertIn("kein gültiges JSON", fehler[0].text)

    def test_doppelter_schluessel_im_lock_ist_befund(self) -> None:
        self.schreibe("package.json", json.dumps({"devDependencies": {"a": "1.0.0"}}))
        self.schreibe(
            "package-lock.json",
            '{"packages": {"node_modules/a": {"version": "1.0.0", "version": "2.0.0"}}}',
        )
        befunde = wache.pruefe_struktur(self.root)
        fehler = [b for b in befunde if b.schwere == wache.SCHWERE_FEHLER]
        self.assertEqual([b.regel for b in fehler], [wache.REGEL_LOCK])
        self.assertIn("zweimal", fehler[0].text)

    def test_doppelter_schluessel_im_manifest_ist_befund(self) -> None:
        self.schreibe("package.json", '{"devDependencies": {"a": "1.0.0", "a": "2.0.0"}}')
        self.schreibe("package-lock.json", json.dumps({"packages": {}}))
        befunde = wache.pruefe_struktur(self.root)
        fehler = [b for b in befunde if b.schwere == wache.SCHWERE_FEHLER]
        self.assertEqual([b.regel for b in fehler], [wache.REGEL_LOCK])
        self.assertIn("zweimal", fehler[0].text)

    def test_repo_manifeste_sind_strict_lesbar(self) -> None:
        """DAUERVERTRAG: Kein Merge darf Duplikate in die Manifeste schreiben."""
        for name in ("package.json", "package-lock.json"):
            wache.json_strict((ROOT / name).read_text(encoding="utf-8"), name)


class AdHocInstallationTest(unittest.TestCase):
    """Regeln A7/A8 (WF-E813 / #972, 01.11.2026).

    Der Vorfall: `poppy-werkbank.yml`, `deploy.yml` und `social-video.yml`
    installierten neun Pakete AD HOC. Sie standen in keinem Manifest, wurden
    vom Advisory-Audit nie geprüft und von Dependabot nie aktualisiert –
    und `pypdf==6.21.2` (7× HIGH) lebte genau in so einer Installation
    weiter, während der Struktur-Lauf „0 Fehler“ meldete.
    """

    def regeln(self, text: str, regel: str) -> list[str]:
        return [b.regel for b in wache.pruefe_pip_ad_hoc(text, "w.yml", regel)]

    def test_ungepinntes_install_ist_a7(self) -> None:
        self.assertEqual(self.regeln("      - run: pip install pyyaml pypdf\n", wache.REGEL_LAUFZEIT),
                         [wache.REGEL_LAUFZEIT, wache.REGEL_LAUFZEIT])

    def test_exakter_pin_ist_zufrieden(self) -> None:
        self.assertEqual(self.regeln("      - run: pip install pyyaml==6.0.3 pypdf==6.21.4\n",
                                     wache.REGEL_LAUFZEIT), [])

    def test_bereich_und_wildcard_sind_offen(self) -> None:
        self.assertEqual(len(self.regeln("pip install 'pyyaml>=6' pillow==13.*\n", wache.REGEL_LAUFZEIT)), 2)

    def test_requirements_datei_ist_zufrieden(self) -> None:
        # A1/A2 prüfen die Pins DORT – hier darf nichts doppelt feuern.
        self.assertEqual(self.regeln("python3 -m pip install --require-hashes -r requirements-ci.txt\n",
                                     wache.REGEL_LAUFZEIT), [])

    def test_schalter_und_werkzeug_sind_keine_pakete(self) -> None:
        self.assertEqual(self.regeln(
            "pip install --upgrade pip\n"
            "pip install --index-url https://x.invalid/simple --break-system-packages pyyaml==6.0.3\n",
            wache.REGEL_LAUFZEIT), [])

    def test_prosa_und_kommentar_loesen_nicht_aus(self) -> None:
        # Ein Rat, der den Befehl ZITIERT, ist kein Aufruf. Ohne diese
        # Gegenprobe wäre die eigene Meldung des Kanals ein Struktur-Fehler.
        self.assertEqual(self.regeln(
            "  # nach pip install wieder entfernt\n"
            "                        '4. Jedes `pip install X` ohne `-r` ist ungepinnt.',\n",
            wache.REGEL_LAUFZEIT), [])

    def test_kette_mit_shell_trenner_ist_sichtbar(self) -> None:
        # Whisper-Image: `apt-get … && pip install …`. Der erste Parser
        # schnitt VOR dem Befehl ab und sah die Installation nie.
        treffer = wache.pruefe_pip_ad_hoc(
            "RUN apt-get update && pip install --no-cache-dir fastapi==1 uvicorn\n",
            "Dockerfile.x", wache.REGEL_IMAGE_PIP)
        self.assertEqual([b.regel for b in treffer], [wache.REGEL_IMAGE_PIP])
        self.assertIn("uvicorn", treffer[0].text)

    def test_mehrzeiliger_befehl_wird_zusammengefuehrt(self) -> None:
        treffer = wache.pruefe_pip_ad_hoc(
            "RUN pip install \\\n    fastapi==1 \\\n    uvicorn\n", "Dockerfile.x", wache.REGEL_IMAGE_PIP)
        self.assertEqual(len(treffer), 1)

    def test_repo_bestand_ist_gepinnt(self) -> None:
        """DAUERVERTRAG: Kein Workflow und kein Image installiert ad hoc."""
        befunde = [b for b in wache.pruefe_laufzeit_installationen(ROOT)
                   if b.schwere == wache.SCHWERE_FEHLER]
        self.assertEqual(befunde, [], f"Ad-hoc-Installationen: {[b.als_dict() for b in befunde]}")

    def test_dependabot_pflegt_die_neuen_manifeste(self) -> None:
        """Die schnelle Offline-Wache benötigt keine zusätzlichen Python-Pakete.

        Die vollständige YAML-Vertragsprüfung liegt in
        test_dependabot_actions_policy und läuft im Regressionsworkflow.
        """
        text = (ROOT / ".github/dependabot.yml").read_text(encoding="utf-8")
        self.assertEqual(text.count('package-ecosystem: "pip"'), 1)
        self.assertIn('python-optionale-werkbank:', text)
        for paket in ("pypdf", "edge-tts", "piper-tts", "trafilatura"):
            self.assertIn(f'"{paket}"', text)
        for datei in ("requirements-poppy.txt", "requirements-tts.txt"):
            self.assertTrue((ROOT / datei).is_file(), f"{datei} fehlt")


class AuditTest(unittest.TestCase):
    def quelle(self, daten: dict) -> wache.DateiAdvisoryQuelle:
        return wache.DateiAdvisoryQuelle(daten)

    def test_treffer_mit_fix(self) -> None:
        dep = wache.Anforderung("npm", "lodash", "4.17.15", "package-lock.json", 0, "lock")
        daten = {"npm:lodash@4.17.15": [{"ghsa": "GHSA-x", "severity": "high", "summary": "Test", "fixed": "4.17.21"}]}
        bilanz = wache.auditiere([dep], self.quelle(daten))
        self.assertEqual(len(bilanz.treffer), 1)
        treffer = bilanz.treffer[0]
        self.assertEqual((treffer.name, treffer.version, treffer.ghsa, treffer.fix), ("lodash", "4.17.15", "GHSA-x", "4.17.21"))
        self.assertEqual(treffer.quellen, ("package-lock.json",))

    def test_leere_quelle_ist_sauber(self) -> None:
        dep = wache.Anforderung("npm", "lodash", "4.17.15", "package-lock.json", 0, "lock")
        bilanz = wache.auditiere([dep], self.quelle({}))
        self.assertEqual((bilanz.geprueft, bilanz.treffer), (1, []))

    def test_bereich_wird_nicht_auditiert(self) -> None:
        dep = wache.Anforderung("pip", "crawl4ai", "0.9.4", "requirements.txt", 1, "range")
        bilanz = wache.auditiere([dep], self.quelle({}))
        self.assertEqual(bilanz.geprueft, 0)

    def test_dedupe_mehrerer_quellen(self) -> None:
        a = wache.Anforderung("npm", "ws", "7.5.13", "package-lock.json", 0, "lock")
        b = wache.Anforderung("npm", "ws", "7.5.13", "tools/x/package-lock.json", 0, "lock")
        daten = {"npm:ws@7.5.13": [{"ghsa": "GHSA-y", "severity": "high", "summary": "Test"}]}
        bilanz = wache.auditiere([a, b], self.quelle(daten))
        self.assertEqual(bilanz.geprueft, 1)
        self.assertEqual(set(bilanz.treffer[0].quellen), {"package-lock.json", "tools/x/package-lock.json"})

    def test_budget_ist_stoerung(self) -> None:
        a = wache.Anforderung("npm", "a", "1.0.0", "x", 0, "lock")
        b = wache.Anforderung("npm", "b", "1.0.0", "x", 0, "lock")
        with self.assertRaises(wache.Stoerung):
            wache.auditiere([a, b], self.quelle({}), max_abfragen=1)

    def test_api_dialekt_wird_normalisiert(self) -> None:
        roh = {
            "ghsa_id": "GHSA-z",
            "severity": "critical",
            "summary": "Test",
            "vulnerabilities": [
                {"package": {"name": "x"}, "first_patched_version": {"identifier": "2.0.0"}}
            ],
        }
        normal = wache._normalisiere(roh)
        self.assertEqual(normal, {"ghsa": "GHSA-z", "severity": "critical", "summary": "Test", "fixed": "2.0.0"})

    def test_pypi_alias_wird_vor_advisory_abfrage_kanonisiert(self) -> None:
        dep = wache.Anforderung(
            "pip", "lxml_html_clean", "0.4.6", "requirements-poppy.txt", 25, "pin"
        )
        alias = wache.Anforderung(
            "pip", "lxml-html-clean", "0.4.6", "requirements-alias.txt", 1, "pin"
        )
        self.assertEqual(dep.schluessel, alias.schluessel)
        advisories = [
            {
                "ghsa_id": ghsa,
                "severity": "medium",
                "summary": summary,
                "vulnerabilities": [
                    {
                        "package": {"ecosystem": "pip", "name": "lxml-html-clean"},
                        "vulnerable_version_range": "<= 0.4.6",
                        "first_patched_version": "0.4.7",
                    }
                ],
            }
            for ghsa, summary in (
                ("GHSA-5gvf-7wqf-r4cv", "srcdoc and SVG animation XSS"),
                ("GHSA-vfhw-gfwp-vxfj", "noscript comment-breakout XSS"),
            )
        ]
        antwort = io.BytesIO(json.dumps(advisories).encode("utf-8"))
        with patch(
            "scripts.abhaengigkeits_wache.urllib.request.urlopen", return_value=antwort
        ) as urlopen:
            bilanz = wache.auditiere(
                [dep, alias], wache.HttpAdvisoryQuelle(), max_abfragen=1
            )

        urlopen.assert_called_once()
        anfrage = urlopen.call_args.args[0]
        parameter = urllib.parse.parse_qs(urllib.parse.urlsplit(anfrage.full_url).query)
        self.assertEqual(parameter["ecosystem"], ["pip"])
        self.assertEqual(parameter["affects"], ["lxml-html-clean@0.4.6"])
        self.assertEqual(bilanz.geprueft, 1)
        self.assertEqual({t.ghsa for t in bilanz.treffer}, {
            "GHSA-5gvf-7wqf-r4cv", "GHSA-vfhw-gfwp-vxfj"
        })
        self.assertTrue(all(t.fix == "0.4.7" for t in bilanz.treffer))
        self.assertEqual(set(bilanz.treffer[0].quellen), {
            "requirements-poppy.txt", "requirements-alias.txt"
        })

    def test_ohne_fix_bleibt_der_befund_stehen(self) -> None:
        roh = {"ghsa_id": "GHSA-n", "severity": "medium", "summary": "kein fix", "vulnerabilities": []}
        self.assertEqual(wache._normalisiere(roh)["fixed"], "")

    def test_mehrzweig_advisory_waehlt_aufsteigenden_fix_statt_downgrade(self) -> None:
        roh = {
            "ghsa_id": "GHSA-7r86-cg39-jmmj",
            "severity": "high",
            "summary": "Mehrzweig",
            "vulnerabilities": [
                {
                    "package": {"ecosystem": "npm", "name": "minimatch"},
                    "vulnerable_version_range": "< 3.1.3",
                    "first_patched_version": {"identifier": "3.1.3"},
                },
                {
                    "package": {"ecosystem": "npm", "name": "minimatch"},
                    "vulnerable_version_range": ">= 10.0.0, < 10.2.3",
                    "first_patched_version": {"identifier": "10.2.3"},
                },
            ],
        }
        anf = wache.Anforderung("npm", "minimatch", "10.2.1", "package-lock.json", 0, "lock")
        self.assertEqual(wache._normalisiere(roh, anf)["fixed"], "10.2.3")


class HauptprogrammTest(unittest.TestCase):
    def test_selftest_gruen(self) -> None:
        self.assertEqual(wache.main(["--selftest"]), 0)

    def test_check_auf_repo_ist_gruen(self) -> None:
        """DAUERVERTRAG: Der ausgelieferte Bestand hat keine Struktur-Fehler."""
        befunde = wache.pruefe_struktur(ROOT)
        fehler = [b for b in befunde if b.schwere == wache.SCHWERE_FEHLER]
        self.assertEqual(fehler, [], f"Struktur-Fehler: {[b.als_dict() for b in fehler]}")

    def test_check_auf_vergiftetem_baum_exit_1(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "requirements-x.txt").write_text("pyyaml>=6.0\n", encoding="utf-8")
            self.assertEqual(wache.main(["--check", "--root", tmp]), 1)

    def test_audit_mit_dateiquelle_exit_1(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "package-lock.json").write_text(
                json.dumps({"lockfileVersion": 3, "packages": {"node_modules/x": {"version": "1.0.0"}}}),
                encoding="utf-8",
            )
            quelle = root / "advisories.json"
            quelle.write_text(
                json.dumps({"npm:x@1.0.0": [{"ghsa": "GHSA-q", "severity": "high", "summary": "Test"}]}),
                encoding="utf-8",
            )
            self.assertEqual(
                wache.main(["--audit", "--root", tmp, "--advisory-datei", str(quelle)]), 1
            )

    def test_audit_ohne_treffer_exit_0(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "package-lock.json").write_text(
                json.dumps({"lockfileVersion": 3, "packages": {"node_modules/x": {"version": "1.0.1"}}}),
                encoding="utf-8",
            )
            quelle = root / "advisories.json"
            quelle.write_text(json.dumps({}), encoding="utf-8")
            self.assertEqual(
                wache.main(["--audit", "--root", tmp, "--advisory-datei", str(quelle)]), 0
            )

    def test_audit_ohne_quelle_exit_2(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "package-lock.json").write_text(
                json.dumps({"lockfileVersion": 3, "packages": {"node_modules/x": {"version": "1.0.0"}}}),
                encoding="utf-8",
            )
            import os

            alte = {k: os.environ.pop(k, None) for k in ("GITHUB_TOKEN", "GH_TOKEN")}
            try:
                self.assertEqual(wache.main(["--audit", "--root", tmp]), 2)
            finally:
                for k, v in alte.items():
                    if v is not None:
                        os.environ[k] = v


class AuditAusnahmeTest(unittest.TestCase):
    """Dokumentierte, befristete, maschinell bewiesene Nicht-Erreichbarkeits-
    Ausnahmen im Advisory-Audit (SECURITY.md „Kein Dismiss ohne Messung“).

    Diese Tests halten fest, dass die Ausnahme
      - NUR bei exakter Nennung + gültiger Begründung + laufender Frist +
        live erbrachtem Nachweis greift,
      - und in JEDEM anderen Fall fail-closed bleibt (Treffer blockiert).
    """

    def _treffer(self, ghsa: str = "GHSA-rr9w-vmjp-9cg9") -> "wache.Treffer":
        return wache.Treffer(
            oekosystem="pip",
            name="pillow",
            version="13.0.0",
            ghsa=ghsa,
            schwere="medium",
            zusammenfassung="SIGFPE in ImageMath",
            fix=None,
            quellen=("requirements-ci.txt",),
            herkunft="pin",
        )

    def _schreibe_ausnahme(self, wurzel: Path, **felder) -> None:
        daten = {
            "schema": 1,
            "ausnahmen": [
                {
                    "id": "pillow-test",
                    "oekosystem": "pip",
                    "paket": "pillow",
                    "ghsa": ["GHSA-rr9w-vmjp-9cg9"],
                    "seit": "2026-12-25",
                    "frist": "2999-12-31",
                    "begruendung": "Diese Begründung ist absichtlich lang genug und trägt den Fall.",
                    "nachweis": "python3 -c 'import sys; sys.exit(0)'",
                }
            ],
        }
        daten["ausnahmen"][0].update(felder)
        ziel = wurzel / "data"
        ziel.mkdir(parents=True, exist_ok=True)
        (ziel / "abhaengigkeits_audit_ausnahmen.json").write_text(
            json.dumps(daten), encoding="utf-8"
        )

    def test_nachweis_erbracht_macht_ausgenommen(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            wurzel = Path(tmp)
            self._schreibe_ausnahme(wurzel)  # Nachweis Exit 0
            blockierend, ausgenommen, fehler = wache.wende_audit_ausnahmen_an(
                wurzel, [self._treffer()]
            )
            self.assertEqual(len(blockierend), 0)
            self.assertEqual(len(ausgenommen), 1)
            self.assertEqual(fehler, [])

    def test_nachweis_gescheitert_bleibt_blockierend(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            wurzel = Path(tmp)
            self._schreibe_ausnahme(wurzel, nachweis="python3 -c 'import sys; sys.exit(1)'")
            blockierend, ausgenommen, fehler = wache.wende_audit_ausnahmen_an(
                wurzel, [self._treffer()]
            )
            self.assertEqual(len(blockierend), 1)  # fail-closed
            self.assertEqual(len(ausgenommen), 0)
            self.assertTrue(any("greift NICHT" in f for f in fehler))

    def test_abgelaufene_frist_ist_fehler_und_greift_nicht(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            wurzel = Path(tmp)
            self._schreibe_ausnahme(wurzel, frist="2000-01-01")
            ausnahmen, fehler = wache._lade_audit_ausnahmen(wurzel)
            self.assertEqual(ausnahmen, [])
            self.assertTrue(any("ABGELAUFEN" in f for f in fehler))
            blockierend, ausgenommen, _ = wache.wende_audit_ausnahmen_an(
                wurzel, [self._treffer()]
            )
            self.assertEqual(len(blockierend), 1)
            self.assertEqual(len(ausgenommen), 0)

    def test_ohne_begruendung_ist_fehler(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            wurzel = Path(tmp)
            self._schreibe_ausnahme(wurzel, begruendung="zu kurz")
            ausnahmen, fehler = wache._lade_audit_ausnahmen(wurzel)
            self.assertEqual(ausnahmen, [])
            self.assertTrue(any("Begründung" in f for f in fehler))

    def test_ohne_frist_ist_fehler(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            wurzel = Path(tmp)
            self._schreibe_ausnahme(wurzel, frist="")
            ausnahmen, fehler = wache._lade_audit_ausnahmen(wurzel)
            self.assertEqual(ausnahmen, [])
            self.assertTrue(any("ohne Frist" in f for f in fehler))

    def test_ohne_nachweis_ist_fehler(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            wurzel = Path(tmp)
            self._schreibe_ausnahme(wurzel, nachweis="")
            ausnahmen, fehler = wache._lade_audit_ausnahmen(wurzel)
            self.assertEqual(ausnahmen, [])
            self.assertTrue(any("ohne Nachweis" in f for f in fehler))

    def test_falsche_ghsa_greift_nicht(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            wurzel = Path(tmp)
            self._schreibe_ausnahme(wurzel)  # deckt nur GHSA-rr9w-vmjp-9cg9
            blockierend, ausgenommen, _ = wache.wende_audit_ausnahmen_an(
                wurzel, [self._treffer(ghsa="GHSA-xxxx-yyyy-zzzz")]
            )
            self.assertEqual(len(blockierend), 1)
            self.assertEqual(len(ausgenommen), 0)

    def test_ohne_ausnahmedatei_bleibt_treffer_blockierend(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            wurzel = Path(tmp)  # keine data/…json
            blockierend, ausgenommen, fehler = wache.wende_audit_ausnahmen_an(
                wurzel, [self._treffer()]
            )
            self.assertEqual(len(blockierend), 1)
            self.assertEqual(ausgenommen, [])
            self.assertEqual(fehler, [])

    def test_repo_ausnahmedatei_ist_gueltig_und_nicht_abgelaufen(self) -> None:
        # Der echte Bestand: jede registrierte Ausnahme muss valide und befristet
        # sein – und der Rückbau muss belegt sein.
        #
        # UHR-PROBE (26.12.2026): Die CI fährt diese Tests zusätzlich mit
        # verschobener Uhr (+97 / +1461 Tage, `selftest_clock.py`). Eine Ausnahme
        # mit Frist in der Zukunft MUSS dann abgelaufen sein – genau das ist ihre
        # Aufgabe. Der Test prüft deshalb die Struktur immer und die Frist nur
        # gegen die echte Uhr: Unter der Uhr-Probe darf der EINZIGE Befund
        # „ABGELAUFEN" sein; jeder andere Strukturfehler bleibt rot.
        #
        # KEINE AUSNAHME IST EIN GÜLTIGER ZUSTAND (27.12.2026): Alarm Nr. 89 ist
        # durch #1726 (Pin auf die Patchwerk-Freigabe 13.0.1) echt geschlossen,
        # die Brücken-Ausnahme wurde zurückgebaut. Der Test verlangt deshalb
        # nicht mehr die Existenz eines bestimmten Eintrags – das hätte eine
        # tote Ausnahme institutionalisiert. Er verlangt: Struktur sauber,
        # keine abgelaufene Ausnahme unter echter Uhr, und jeder Rückbau
        # nachvollziehbar in `chronik` belegt.
        ausnahmen, fehler = wache._lade_audit_ausnahmen(ROOT)
        nur_abgelaufen = all("ABGELAUFEN" in f for f in fehler)
        if ausnahmen:
            self.assertEqual(fehler, [], f"Ausnahmedatei hat Strukturfehler: {fehler}")
        else:
            self.assertTrue(
                nur_abgelaufen,
                f"Ausnahmedatei ist weder gültig noch (unter der Uhr-Probe) "
                f"lediglich abgelaufen: {fehler}")
        daten = json.loads((ROOT / wache.AUDIT_AUSNAHMEN_PFAD).read_text(encoding="utf-8"))
        self.assertIsInstance(daten.get("ausnahmen"), list)
        chronik = daten.get("chronik") or []
        self.assertIsInstance(chronik, list)
        for eintrag in chronik:
            for feld in ("id", "von", "bis", "abgeschlossen_durch", "rueckbau"):
                self.assertTrue(str(eintrag.get(feld) or "").strip(),
                                f"Chronik-Eintrag ohne {feld}: {eintrag}")
        # Wer eine Ausnahme zurückbaut, muss ihn hier eintragen – sonst
        # verschwindet ein Befund spurlos (genau das verbietet SECURITY.md).
        if not ausnahmen:
            self.assertTrue(chronik, "Keine Ausnahme und keine Chronik – Rückbau unbelegt.")

    def test_ausnahme_ist_kurz_befristet(self) -> None:
        """Eine Ausnahme ohne Ende ist ein Dismiss. Höchstens 12 Monate."""
        daten = json.loads((ROOT / wache.AUDIT_AUSNAHMEN_PFAD).read_text(encoding="utf-8"))
        for e in daten["ausnahmen"]:
            seit = datetime.date.fromisoformat(e["seit"])
            frist = datetime.date.fromisoformat(e["frist"])
            self.assertGreater(frist, seit, f"{e['id']}: Frist liegt nicht in der Zukunft")
            self.assertLessEqual((frist - seit).days, 366,
                                 f"{e['id']}: Ausnahme läuft länger als zwölf Monate")


class WorkflowVertragTest(unittest.TestCase):
    """Die Wache ist nur eine Wache, wenn sie läuft."""

    def test_sicherheits_wache_ruft_die_wache_auf(self) -> None:
        text = (ROOT / ".github/workflows/sicherheits-wache.yml").read_text(encoding="utf-8")
        self.assertIn("scripts/abhaengigkeits_wache.py --selftest", text)
        self.assertIn("scripts/abhaengigkeits_wache.py --check", text)
        self.assertIn("scripts/abhaengigkeits_wache.py --audit", text)

    def test_nachweis_bedarf_ist_gemessen_nicht_pauschal(self) -> None:
        """Das Messwerkzeug wird nur installiert, wenn es etwas zu beweisen gibt.

        WARUM (27.12.2026): Der Nachweis einer Ausnahme läuft zur Audit-Zeit
        LIVE und braucht Werkzeug im Job (Pillow, PyYAML …). Pauschal zu
        installieren hieße: jeder PR-Lauf zieht den ganzen Lock, auch wenn
        keine Ausnahme offen ist – und der Job wird von Netz/Registry abhängig,
        ohne dass er etwas beweist. `--nachweis-bedarf` macht daraus eine
        gemessene Bedingung.
        """
        import contextlib
        import io
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            wurzel = Path(tmp)
            (wurzel / "data").mkdir()
            ziel = wurzel / wache.AUDIT_AUSNAHMEN_PFAD

            def bedarf() -> str:
                puffer = io.StringIO()
                with contextlib.redirect_stdout(puffer):
                    self.assertEqual(wache.main(["--nachweis-bedarf", "--root", str(wurzel)]), 0)
                return puffer.getvalue().strip()

            # Fristen RELATIV zur Wanduhr: die CI fährt diese Suite auch mit
            # vorgestellter Uhr (+97 / +1461 Tage, selftest_clock.py). Ein
            # absolutes Datum wäre dort abgelaufen und der Nachweis-Bedarf
            # verschwände – der Test würde an der Uhr scheitern, nicht am Code.
            heute = datetime.date.today()
            seit = heute.isoformat()
            frist = (heute + datetime.timedelta(days=60)).isoformat()

            self.assertEqual(bedarf(), "nein", "Ohne Datei darf kein Werkzeug nötig sein")
            ziel.write_text(json.dumps({"schema": 1, "ausnahmen": []}), encoding="utf-8")
            self.assertEqual(bedarf(), "nein", "Leere Ausnahmeliste = kein Werkzeug")
            ziel.write_text(json.dumps({"schema": 1, "ausnahmen": [{
                "id": "muster", "oekosystem": "pip", "paket": "pillow",
                "ghsa": ["GHSA-aaaa-bbbb-cccc"], "seit": seit,
                "frist": frist, "begruendung": "Musterbegründung über 20 Zeichen.",
            }]}), encoding="utf-8")
            self.assertEqual(bedarf(), "nein", "Ausnahme ohne Nachweis braucht kein Werkzeug")
            ziel.write_text(json.dumps({"schema": 1, "ausnahmen": [{
                "id": "muster", "oekosystem": "pip", "paket": "pillow",
                "ghsa": ["GHSA-aaaa-bbbb-cccc"], "seit": seit,
                "frist": frist, "begruendung": "Musterbegründung über 20 Zeichen.",
                "nachweis": "python3 -c 'print(1)'",
            }]}), encoding="utf-8")
            self.assertEqual(bedarf(), "ja", "Nachweis-Kommando = Werkzeug nötig")

    def test_install_schritt_haengt_am_gemessenen_bedarf(self) -> None:
        text = (ROOT / ".github/workflows/sicherheits-wache.yml").read_text(encoding="utf-8")
        self.assertIn("--nachweis-bedarf", text)
        # Der Installationsschritt darf nicht am Audit-Bedarf allein hängen.
        self.assertIn("steps.audit_bedarf.outputs.nachweise == 'ja'", text)

    def test_jede_anforderung_ist_gueltig(self) -> None:
        """`requirements-ci.txt` muss von pip ANGENOMMEN werden – Zeile für Zeile.

        ANLASS (27.12.2026): #1726 schrieb den Patchwerk-Pin als
        `pillow==13.0.1 @ https://…/pillow-13.0.1-…whl`. Das ist KEINE gültige
        PEP-508-Anforderung: pip bricht die ganze Datei mit „Invalid
        requirement" ab, bevor es eine einzige Datei lädt. Ergebnis: zwölf
        Workflows rot, alle am selben Schritt, auf `main` wie in jedem PR –
        und weil der Schritt „Abhängigkeiten installieren" heißt, sah es nach
        Netzproblem aus. Die gültige Form ist `pillow @ https://…`.

        Der Test prüft beides: die Fehlerklasse strukturell (kein
        `name==version @ url`) und – wenn `packaging` da ist – jede Zeile
        gegen den echten Parser. Er läuft offline und ohne pip.
        """
        import re as _re

        text = (ROOT / "requirements-ci.txt").read_text(encoding="utf-8")
        # Fortsetzungen zusammenführen, --hash-Blöcke und Kommentare entfernen.
        zeilen = []
        for roh in text.replace("\\\n", " ").splitlines():
            zeile = _re.sub(r"--hash=\S+", " ", roh).split(" #", 1)[0].strip()
            if zeile and not zeile.startswith("#") and not zeile.startswith("-"):
                zeilen.append(zeile)
        self.assertTrue(zeilen, "requirements-ci.txt ist leer")
        for zeile in zeilen:
            self.assertNotRegex(
                zeile,
                r"^[A-Za-z0-9][A-Za-z0-9._-]*\s*==\s*[^\s;]+\s*@\s*\S",
                "Ungültige Anforderung (pip bricht die Datei ab): " + zeile)
        try:  # echte Gegenprobe, wenn der Parser verfügbar ist
            from packaging.requirements import Requirement
        except Exception:  # pragma: no cover – CI hat packaging über pip
            try:
                from pip._vendor.packaging.requirements import Requirement
            except Exception:
                Requirement = None
        if Requirement is not None:
            for zeile in zeilen:
                with self.subTest(zeile=zeile):
                    try:
                        Requirement(zeile)
                    except Exception as fehler:  # InvalidRequirement
                        self.fail(f"pip würde ablehnen: {zeile} ({fehler})")

    def test_paket_skripte_existieren(self) -> None:
        paket = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
        for name in ("deps:check", "deps:audit", "test:deps"):
            self.assertIn(name, paket["scripts"])

    def test_poppy_workflow_fuehrt_xss_gegenproben_aus(self) -> None:
        workflow = (ROOT / ".github/workflows/poppy-werkbank.yml").read_text(encoding="utf-8")
        sicherheits_wache = (ROOT / ".github/workflows/sicherheits-wache.yml").read_text(
            encoding="utf-8"
        )
        self.assertIn("scripts/poppy_html_clean_security_gate.py", workflow)
        self.assertTrue((ROOT / "scripts/poppy_html_clean_security_gate.py").is_file())
        self.assertEqual(
            sicherheits_wache.count('"scripts/poppy_html_clean_security_gate.py"'), 2
        )
        self.assertEqual(
            sicherheits_wache.count('".github/workflows/poppy-werkbank.yml"'), 2
        )


if __name__ == "__main__":  # pragma: no cover
    unittest.main(verbosity=2)
