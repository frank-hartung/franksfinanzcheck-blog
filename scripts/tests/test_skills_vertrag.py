#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Skill-Vertrag – Regressionssperre für Kernbudget, Herkunft und Runbook-Befehle.

WARUM DIESE TESTS EXISTIEREN (01.11.2026)
-----------------------------------------
Am 01.11.2026 las jeder Agent beim Start 2.532 Zeilen / 158 KB `CLAUDE.md`:
Backup-Fristen neben Snippet-Pixeln neben Reserve-Löschrechten. Das Detailwissen
ist jetzt in repo-eigenen Skills unter `.claude/skills/ff-*` abgelegt, der Kern
hält ein Budget. Verschieben allein wäre jedoch eine Heilung auf Zeit – dieselbe
Klasse, die dieser Repo woanders schon zweimal gefangen hat:

  · Ein **Schritt ohne Erzeuger** meldet für immer „Datenlage offen“ (#806, C42).
    Ohne K1/K3 wächst der Kern zurück und verwaiste `references/`-Dateien liest
    niemand – eine Regel, die niemand adressiert, ist abgeschafft.
  · Ein **Befund ohne Schließpfad** wird zum Dauerläufer (#729, C37). Ohne K4/K6
    steht vendored Fremd-Code ohne Lizenz und ohne Herkunft im Repo, und ein
    `ff-*`-Skill im `skills-lock.json` würde beim nächsten `npx skills update`
    von Dritt-Text überschrieben.
  · Ein **Runbook-Befehl, der nicht läuft**, ist ärger als kein Runbook: Er
    verweist auf einen Schritt, den es nicht mehr gibt (#853, #654). K5 prüft
    jeden `npm run`-Namen, jeden Pfad und jede Flagge in einem Code-Zaun gegen
    `package.json` und den Quelltext; K7 löst jeden Verweis ins Regelwerk auf.

Diese Tests halten die Dauerheilung fest:

  1. Der **echte Stand ist befundfrei** – including that the real `CLAUDE.md`
     and all six `ff-*` skills pass every check. Eine Wache, die im eigenen Repo
     rot ist, wird ausgenommen statt geheilt; das wäre der Anfang vom Ende.
  2. Jede Prüfung ist **am Sabotage-Fall** bewiesen (K1 bis K7) und hat eine
     **Gegenprobe**: derselbe Detektor schweigt bei einem sauberen Stand.
  3. Die **Verdrahtung** bleibt: `GUARDS` (C6), `npm run skills:check`,
     `npm run test:skills`, Runbook existiert. Ein Vertrag ohne Lauf ist Prosa.
  4. Der **Uhr-Zwang**: dasselbe Fixture-Urteil hängt an einem gesetzten
     Stichtag, nie an der Wanduhr (`selftest_clock`-Lehre, 18.09.2026).

Ausführung:
    python3 -m unittest scripts.tests.test_skills_vertrag
    npm run test:skills
"""

import ast
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import date

WURZEL = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WACHE = os.path.join(WURZEL, "scripts", "skills_vertrag.py")
sys.path.insert(0, os.path.join(WURZEL, "scripts"))

import skills_vertrag as sv  # noqa: E402
import governance_contract as gc  # noqa: E402

STICHTAG = date(2027, 1, 15)   # eingefroren: ein Test, der „heute“ liest, ist eine Zeitbombe


def _befunde(wurzel):
    funde, warnungen, _ = sv.befunde(wurzel, stichtag=STICHTAG)
    return funde, warnungen


def _befunde_uhr(wurzel, tag):
    """Dasselbe Urteil an einem beliebigen Stichtag – der Beweis der Uhr-Freiheit."""
    funde, warnungen, _ = sv.befunde(wurzel, stichtag=tag)
    return funde, warnungen


class EchterStandTests(unittest.TestCase):
    """Der Repo-Stand muss grün sein – sonst wird die Wache ausgenommen, nicht geheilt."""

    def test_kern_und_skills_befundfrei(self):
        funde, warnungen = _befunde(sv.Path(WURZEL))
        self.assertEqual([], [f.kurz() for f in funde],
                         "Skill-Vertrag ist auf dem eigenen Stand rot")

    def test_kern_im_budget(self):
        zeilen = sv._zeilen(sv.Path(WURZEL), sv.KERN)
        self.assertLessEqual(len(zeilen), sv.ZEILEN_MAX)
        kilo = len("\n".join(zeilen).encode("utf-8")) / 1024
        self.assertLess(kilo, sv.KB_MAX, f"Kern wiegt {kilo:.1f} KB")

    def test_sechs_eigene_skills_mit_details(self):
        wurzel = sv.Path(WURZEL)
        eigene = sorted(p.name for p in (wurzel / sv.SKILL_ORDNER).iterdir()
                        if p.is_dir() and p.name.startswith(sv.EIGEN_PRÄFIX))
        # ff-lektorat kam am 01.11.2026 dazu: die deutsche Lektorats-Ausgabe lag
        # bis dahin in fremdem Haus (copy-editing) und wäre bei jedem
        # `npx skills update` gelöscht worden. Eigenes Regelwerk gehört in ff-*.
        self.assertEqual(["ff-ausliefern", "ff-ki-automation", "ff-lektorat", "ff-marke-text",
                          "ff-oberflaeche", "ff-produzieren", "ff-pruefen"], eigene)
        for name in eigene:
            refs = list((wurzel / sv.SKILL_ORDNER / name / "references").glob("*.md"))
            self.assertGreaterEqual(len(refs), 1, f"{name} hat keine references-Datei")

    def test_herkunft_jeder_referenzDatei_markiert(self):
        """Jede Referenz-Datei sagt, woher ihr Text stammt: „Wörtlich aus
        `CLAUDE.md` übernommen“ oder „Hausgemacht, nicht übernommen“.

        Die zweite Marke ist seit 2026-11-01 nötig: `ff-oberflaeche/references/
        web-richtlinien.md` ersetzt die entfernte Fremd-Liste und ist bewusst
        eigene Arbeit – ein Text, der wie eine Übernahme aussieht, aber keine ist,
        wäre die schlechtere Lüge. Wer „wörtlich“ schreibt, muss sich am
        früheren Kern messen lassen: jeder Abschnittstitel muss dort gestanden
        haben (sonst wurde zusammengefasst und als Treue verkauft).
        """
        wurzel = sv.Path(WURZEL)
        alt = os.path.join(WURZEL, ".cache", "CLAUDE.md.orig")
        if not os.path.exists(alt):
            self.skipTest("Umzugs-Auszug .cache/CLAUDE.md.orig liegt nur während des Umbaus vor")
        with open(alt, encoding="utf-8") as fh:
            friher = fh.read()
        for pfad in (wurzel / sv.SKILL_ORDNER).glob(f"{sv.EIGEN_PRÄFIX}*/references/*.md"):
            text = pfad.read_text(encoding="utf-8")
            uebernommen = "Wörtlich aus `CLAUDE.md` übernommen" in text
            selbst = "Hausgemacht, nicht übernommen" in text
            self.assertTrue(uebernommen or selbst,
                            f"{pfad} nennt keine Herkunft – weder Übernahme noch eigenes Werk")
            self.assertFalse(uebernommen and selbst,
                             f"{pfad} beansprucht beide Herkünfte gleichzeitig")
            if selbst:
                continue
            for ueberschrift in [ln[4:].strip() for ln in text.split("\n") if ln.startswith("### ")]:
                self.assertIn(ueberschrift, friher,
                              f"„{ueberschrift}“ in {pfad.name} stammt nicht aus dem Kern")

    def test_siegelzusage_bleibt_stehen(self):
        """Wache und Lizenz-Register stehen unter Schloss – die *Zusage*, nicht
        die aktuelle Zeichnung.

        Die Zeichnung ändert sich mit jeder Heilung, die Klassenliste ist der
        Vertrag: wer `scripts/skills_vertrag.py` oder `data/skill_lizenzen.json`
        austauscht, muss das begründen. Geprüft wird deshalb die Zugehörigkeit
        zu KRITISCH/FEST und die Aufnahme in `data/integrity_lock.json` – nicht
        der Hash. Ein Dauerfall, der bei jedem legitimen Skill-Update rot wird,
        wird nicht geheilt, er wird abgeschafft; das hier bleibt auch nach jeder
        `--heal` grün.
        """
        import ast

        wurzel = sv.Path(WURZEL)
        quelltext = (wurzel / sv.SIEGEL_GUARD).read_text(encoding="utf-8")
        mengen: dict[str, set] = {}
        for knoten in ast.parse(quelltext).body:
            if not isinstance(knoten, ast.Assign) or not isinstance(
                    knoten.value, (ast.Set, ast.List, ast.Tuple)):
                continue
            for ziel in knoten.targets:
                if isinstance(ziel, ast.Name) and ziel.id in ("KRITISCH", "FEST"):
                    mengen.setdefault(ziel.id, set()).update(
                        e.value for e in knoten.value.elts
                        if isinstance(e, ast.Constant) and isinstance(e.value, str))
        gedeckt = mengen.get("KRITISCH", set()) | mengen.get("FEST", set())
        with open(os.path.join(WURZEL, "data", "integrity_lock.json"), encoding="utf-8") as fh:
            gezeichnet = set((json.load(fh).get("files") or {}))
        self.assertTrue(gedeckt, "KRITISCH/FEST nicht lesbar – der Test wäre sonst eine leere Messung")
        for rel in sv.SIEGEL_PFLICHT:
            self.assertIn(rel, gedeckt,
                          f"{rel} ist aus KRITISCH/FEST gefallen – die Zusage aus "
                          "docs/SICHERHEIT-BETRIEB-RUNBOOK.md § G1 wäre zurückgenommen")
            self.assertIn(rel, gezeichnet,
                          f"{rel} fehlt im Siegel – `python3 scripts/integrity_guard.py "
                          f"--add={rel}` (Zeichnung im selben Zug, sonst steht das PR-Gate rot)")
        for rel in sv.SIEGEL_PFLICHT:
            with open(os.path.join(WURZEL, ".gitattributes"), encoding="utf-8") as fh:
                if rel.endswith(".py"):
                    self.assertIn(f"{rel} merge=binary", fh.read(),
                                  f"{rel} ist versiegelt, aber .gitattributes nennt es nicht – "
                                  "der Block ist die Signaturliste, eine abweichende Liste ist ein Befund")

    def test_lizenzregister_vollständig(self):
        wurzel = sv.Path(WURZEL)
        register = json.loads((wurzel / sv.LIZENZ_DATEI).read_text(encoding="utf-8"))
        installiert = {p.name for p in (wurzel / sv.SKILL_ORDNER).iterdir() if p.is_dir()}
        fremde = installiert - {n for n in installiert if n.startswith(sv.EIGEN_PRÄFIX)}
        self.assertEqual(set(), fremde - set(register["skills"]),
                         "vendored Skills ohne Lizenz-Eintrag")
        for name in fremde:
            eintrag = register["skills"][name]
            lizenz = str(eintrag["lizenz"]).strip().casefold().replace("_", "-")
            if lizenz not in sv.FREIE_LIZENZEN:
                self.assertIn("ausnahme", eintrag,
                              f"{name}: Lizenz „{eintrag['lizenz']}“ ist keine nachprüfbare "
                              "Freigabe und hat keine Ausnahme – Grund, Entscheidung und Frist "
                              "sind Pflicht")
            else:
                self.assertIn(eintrag["lizenz"], ("MIT", "Apache-2.0"), name)
            if eintrag["lizenz"] != "unbekannt":
                da = [p.name for p in (wurzel / sv.SKILL_ORDNER / name).iterdir()
                      if p.name.upper().startswith("LICENSE")]
                self.assertTrue(da, f"{name} ohne Lizenztext")


class KernbudgetTests(unittest.TestCase):
    def test_k1_schlägt_bei_überlänge_an(self):
        with tempfile.TemporaryDirectory() as tmp:
            wurzel = sv._fixture(sv.Path(tmp) / "k1",
                                 kern=sv._sauberer_kern() + "\n" + "Zeile.\n" * (sv.ZEILEN_MAX + 5))
            funde, _ = _befunde(wurzel)
            self.assertTrue([f for f in funde if f.klasse == "K1"], "K1 meldet ein volles Fass nicht")

    def test_k1_grenze_ist_ein_budget_keine_dekoration(self):
        # 40 Zeilen im Zaum: Der Kern darf wachsen, aber nicht zurückfallen.
        self.assertLessEqual(sv.ZEILEN_MAX, 420)
        self.assertLess(sv.KB_MAX, 40.0)


class FormTests(unittest.TestCase):
    def test_name_muss_zum_ordner_passen(self):
        with tempfile.TemporaryDirectory() as tmp:
            wurzel = sv._fixture(sv.Path(tmp) / "k2", skill_md=sv.GRUND_SKILL.format(
                name="ff-anders", titel="Prüfen", ref="eins.md", desc="x" * (sv.DESC_MIN + 1)))
            funde, _ = _befunde(wurzel)
            self.assertTrue([f for f in funde if f.klasse == "K2"])

    def test_harte_1024_zeichen_für_die_beschreibung(self):
        with tempfile.TemporaryDirectory() as tmp:
            wurzel = sv._fixture(sv.Path(tmp) / "k2b", skill_md=sv.GRUND_SKILL.format(
                name="ff-eins", titel="Prüfen", ref="eins.md", desc="y" * (sv.DESC_MAX + 5)))
            funde, _ = _befunde(wurzel)
            self.assertTrue([f for f in funde if "1024" in f.meldung])

    def test_frontmatter_zeilenweise_gelesen(self):
        fm = sv.frontmatter(["---", "name: ff-x", "description: >",
                             "  erste Zeile", "  zweite Zeile", "---", "", "# T"])
        self.assertEqual("ff-x", fm["name"])
        self.assertEqual("erste Zeile zweite Zeile", fm["description"])


class ErreichbarkeitTests(unittest.TestCase):
    def test_verwaiste_referenz_wird_befund(self):
        with tempfile.TemporaryDirectory() as tmp:
            wurzel = sv._fixture(sv.Path(tmp) / "k3",
                                 refs={"eins.md": "# Eins\n", "zwei.md": "# Zwei\n"})
            funde, _ = _befunde(wurzel)
            self.assertTrue([f for f in funde if f.klasse == "K3"])

    def test_skill_ohne_router_im_kern_wird_befund(self):
        with tempfile.TemporaryDirectory() as tmp:
            kern = sv._sauberer_kern().replace("`ff-eins` ist der Router-Skill.", "kein Skill hier")
            wurzel = sv._fixture(sv.Path(tmp) / "k3b", kern=kern)
            funde, _ = _befunde(wurzel)
            self.assertIn("Router", "; ".join(f.meldung for f in funde if f.klasse == "K3"))


class HerkunftTests(unittest.TestCase):
    def test_eigener_skill_im_lock_ist_verboten(self):
        with tempfile.TemporaryDirectory() as tmp:
            wurzel = sv._fixture(sv.Path(tmp) / "k4", lock={"version": 1, "skills": {
                "ff-eins": {"source": "wer/auch", "skillPath": "skills/x/SKILL.md"}}})
            funde, _ = _befunde(wurzel)
            self.assertTrue([f for f in funde if f.klasse == "K4"])

    def test_fremder_skill_ohne_lock_eintrag_ist_befund(self):
        with tempfile.TemporaryDirectory() as tmp:
            wurzel = sv._fixture(sv.Path(tmp) / "k4b",
                                  fremd={"fremd": "---\nname: fremd\ndescription: „d“\n---\n\n# F\n"},
                                  lock={"version": 1, "skills": {}})
            funde, _ = _befunde(wurzel)
            self.assertTrue([f for f in funde if f.klasse == "K4"])


class BefehlsTests(unittest.TestCase):
    def test_unbekannter_npm_lauf_fehlt_auf(self):
        with tempfile.TemporaryDirectory() as tmp:
            kern = sv._sauberer_kern() + "\n```bash\nnpm run gibt-es-nicht\n```\n"
            wurzel = sv._fixture(sv.Path(tmp) / "k5", kern=kern)
            funde, _ = _befunde(wurzel)
            self.assertTrue([f for f in funde if f.klasse == "K5" and "gibt-es-nicht" in f.meldung])

    def test_vorlagen_pfad_bleibt_still(self):
        with tempfile.TemporaryDirectory() as tmp:
            # Gegenprobe: eine Vorlage (`<…>`) ist kein Befehl, also kein Befund.
            kern = sv._sauberer_kern() + "\n```bash\npython3 scripts/<wache>.py --selftest\n```\n"
            wurzel = sv._fixture(sv.Path(tmp) / "gut", kern=kern)
            funde, _ = _befunde(wurzel)
            self.assertEqual([], [f.kurz() for f in funde if f.klasse == "K5"])

    def test_falsche_flagge_an_realer_datei_wird_befund(self):
        with tempfile.TemporaryDirectory() as tmp:
            wurzel = sv._fixture(sv.Path(tmp) / "k5c")
            sv._schreibe(wurzel, "scripts/echt.py", "p.add_argument('--wache')\n")
            kern = sv._sauberer_kern() + "\n```bash\npython3 scripts/echt.py --erfunden\n```\n"
            (wurzel / sv.KERN).write_text(kern, encoding="utf-8")
            funde, _ = _befunde(wurzel)
            self.assertTrue([f for f in funde if f.klasse == "K5" and "--erfunden" in f.meldung])


def _lizenz_fixture(tmp, lizenz, ordnername="k6"):
    """Ein installierter Fremd-Skill mit Lock-Eintrag, ohne Lizenztext-Datei."""
    return sv._fixture(sv.Path(tmp) / ordnername,
                       fremd={"fremd": "---\nname: fremd\ndescription: „d“\n---\n\n# F\n"},
                       lock={"version": 1, "skills": {"fremd": {"source": "a/b",
                                                                "skillPath": "s/SKILL.md"}}},
                       lizenz=lizenz)


class LizenzTests(unittest.TestCase):
    _wurzel = staticmethod(_lizenz_fixture)

    def test_apache_ohne_notice_ist_befund(self):
        with tempfile.TemporaryDirectory() as tmp:
            wurzel = self._wurzel(tmp, {"schema": 1, "eigene": {"skills": ["ff-eins"]}, "skills": {
                "fremd": {"quelle": "a/b", "lizenz": "Apache-2.0", "notiz": True}}})
            sv._schreibe(wurzel, f"{sv.SKILL_ORDNER}/fremd/LICENSE.txt", "Apache License\n")
            funde, _ = _befunde(wurzel)
            self.assertTrue([f for f in funde if f.klasse == "K6" and "NOTICE" in f.meldung])

    def test_unbekannt_ohne_ausnahme_ist_befund(self):
        with tempfile.TemporaryDirectory() as tmp:
            wurzel = self._wurzel(tmp, {"schema": 1, "eigene": {"skills": ["ff-eins"]}, "skills": {
                "fremd": {"quelle": "a/b", "lizenz": "unbekannt"}}})
            funde, _ = _befunde(wurzel)
            self.assertTrue([f for f in funde if f.klasse == "K6" and "Ausnahme" in f.meldung])

    def test_sonderlizenz_ohne_ausnahme_ist_befund(self):
        """Der Fall `xlsx`/`pdf`/`docx` aus anthropics/skills: diese Ordner tragen
        eine vorbehaltene Lizenz mit Verbot, die Materialien außerhalb des Dienstes
        zu behalten. Das ist kein Freifahrtschein, weil drei andere Ordner desselben
        Hauses Apache-2.0 zeigen – also derselbe Ausnahmekern wie bei „unbekannt“,
        sonst nichts."""
        with tempfile.TemporaryDirectory() as tmp:
            wurzel = self._wurzel(tmp, {"schema": 1, "eigene": {"skills": ["ff-eins"]}, "skills": {
                "fremd": {"quelle": "a/b", "lizenz": "vorbehalten"}}})
            funde, _ = _befunde(wurzel)
            self.assertTrue([f for f in funde if f.klasse == "K6" and "vorbehalten" in f.meldung
                             and "Ausnahme" in f.meldung])

    def test_sonderlizenz_mit_ausnahme_verlangt_dennoch_text(self):
        """Eine Entscheidung ersetzt den Lizenztext nicht: wer eine Sonderlizenz in
        Kauf nimmt, muss sie trotzdem im Ordner liegen haben."""
        with tempfile.TemporaryDirectory() as tmp:
            wurzel = self._wurzel(tmp, {"schema": 1, "eigene": {"skills": ["ff-eins"]}, "skills": {
                "fremd": {"quelle": "a/b", "lizenz": "vorbehalten", "ausnahme": {
                    "grund": "Tabellenimport, solange kein eigener Reader trägt",
                    "entscheidung": "Betrieb bis zum eigenen Import, dann entfernen",
                    "faellig": "2099-12-31"}}}})
            funde, _ = _befunde(wurzel)
            self.assertTrue([f for f in funde if f.klasse == "K6" and "Lizenztext" in f.meldung])

    def test_abgelaufene_frist_warnt_nur(self):
        with tempfile.TemporaryDirectory() as tmp:
            wurzel = self._wurzel(tmp, {"schema": 1, "eigene": {"skills": ["ff-eins"]}, "skills": {
                "fremd": {"quelle": "a/b", "lizenz": "unbekannt", "ausnahme": {
                    "grund": "g", "entscheidung": "e", "faellig": "2026-12-31"}}}})
            funde, warnungen = _befunde(wurzel)
            self.assertEqual([], [f for f in funde if f.klasse == "K6"])
            self.assertTrue([w for w in warnungen if w.klasse == "K6"])
            # …und der Exit-Code bleibt erreichbar: 0 Befunde = 0
            self.assertEqual(0, 1 if funde else 0)

    def test_doppelter_schluessel_ist_hausfehler(self):
        with tempfile.TemporaryDirectory() as tmp:
            wurzel = self._wurzel(tmp, {})
            (wurzel / sv.LIZENZ_DATEI).write_text(
                '{\n "schema": 1,\n "schema": 2\n}\n', encoding="utf-8")
            funde, _ = _befunde(wurzel)
            self.assertTrue([f for f in funde if "doppelter Schlüssel" in f.meldung])


class BibliotheksTests(unittest.TestCase):
    """K9/K10 – die zwei Fragen, die beim Nachladen von 53 Fremd-Skills entstanden
    (01.11.2026): Was kostet die Bibliothek in jeder Session, und welche Datei
    löscht der nächste `npx skills update`?"

    Beide sind aus einem echten Vorgang abgeleitet, nicht aus einer Möglichkeit:
    die Bibliothek wuchs auf 75 Skills (~14.000 Tokens Beschreibung), und das
    Update hat die deutsche `copy-editing`-Ausgabe entfernt, während der Vertrag
    grün meldete.
    """

    def test_k9_summe_der_beschreibungen_ist_budgetiert(self):
        with tempfile.TemporaryDirectory() as tmp:
            viele = {f"fremd-{i}": "---\nname: fremd-%d\ndescription: „%s“\n---\n\n# F\n"
                                  % (i, "z" * 400) for i in range(150)}
            wurzel = sv._fixture(sv.Path(tmp) / "k9", fremd=viele,
                                 lock={"version": 1, "skills": {n: {"source": "a/b",
                                                                     "skillPath": "s/SKILL.md"}
                                                               for n in viele}},
                                 lizenz={"schema": 1, "eigene": {"skills": ["ff-eins"]},
                                         "skills": {n: {"quelle": "a/b", "lizenz": "MIT"} for n in viele}})
            funde, _ = _befunde(wurzel)
            self.assertTrue([f for f in funde if f.klasse == "K9"],
                            "150 Beschreibungen zu 400 Zeichen (≈ 58 KB) sind mehr Vorladelast als "
                            "das Budget erlaubt – der Detektor muss anschlagen")

    def test_k10_eigene_datei_im_fremd_ordner_warnt_nur(self):
        with tempfile.TemporaryDirectory() as tmp:
            wurzel = _lizenz_fixture(tmp, {"schema": 1, "eigene": {"skills": ["ff-eins"]},
                                           "skills": {"fremd": {"quelle": "a/b", "lizenz": "MIT"}}})
            sv._schreibe(wurzel, f"{sv.SKILL_ORDNER}/fremd/LICENSE.txt", "MIT License\n")
            sv._schreibe(wurzel, f"{sv.SKILL_ORDNER}/fremd/SKILL_DE.md", "---\nname: fremd-de\n---\n")
            funde, warnungen = _befunde(wurzel)
            self.assertEqual([], [f for f in funde if f.klasse == "K10"],
                             "eine Zusatzdatei darf das Gate nicht rot machen – sie ist eine "
                             "Löschankündigung, kein Rechtsfehler")
            self.assertTrue([w for w in warnungen if w.klasse == "K10" and "SKILL_DE.md" in w.meldung])

    def test_k10_schweigt_im_sauberen_fremd_ordner(self):
        with tempfile.TemporaryDirectory() as tmp:
            wurzel = _lizenz_fixture(tmp, {"schema": 1, "eigene": {"skills": ["ff-eins"]},
                                           "skills": {"fremd": {"quelle": "a/b", "lizenz": "MIT"}}})
            sv._schreibe(wurzel, f"{sv.SKILL_ORDNER}/fremd/LICENSE.txt", "MIT License\n")
            sv._schreibe(wurzel, f"{sv.SKILL_ORDNER}/fremd/references/taktik.md", "# Taktik\n")
            _, warnungen = _befunde(wurzel)
            self.assertEqual([], [w for w in warnungen if w.klasse == "K10"],
                             "upstream-eigene Dateien sind keine Löschankündigung")

    def test_echter_stand_haelt_das_beschreibungs_budget(self):
        wurzel = sv.Path(WURZEL)
        funde, _, _ = sv.befunde(wurzel, stichtag=STICHTAG)
        self.assertEqual([], [f for f in funde if f.klasse == "K9"],
                         "die Beschreibungen im echten Bestand zahlen jede Session – "
                         "wer sie wachsen lässt, hebt BESCHREIBUNG_KB_MAX bewusst an")


class VerweisTests(unittest.TestCase):
    def test_gebot_nummer_muss_existieren(self):
        with tempfile.TemporaryDirectory() as tmp:
            wurzel = sv._fixture(sv.Path(tmp) / "k7")
            marke = "".join(["CLAUDE", ".", "md"])
            sv._schreibe(wurzel, "scripts/beispiel.py", f"# siehe {marke}, Regel 42\n")
            funde, _ = _befunde(wurzel)
            self.assertTrue([f for f in funde if f.klasse == "K7"])

    def test_existierendes_gebot_bleibt_still(self):
        with tempfile.TemporaryDirectory() as tmp:
            wurzel = sv._fixture(sv.Path(tmp) / "k7b")
            marke = "".join(["CLAUDE", ".", "md"])
            sv._schreibe(wurzel, "scripts/beispiel.py", f"# siehe {marke}, Regel 6\n")
            funde, _ = _befunde(wurzel)
            self.assertEqual([], [f.kurz() for f in funde if f.klasse == "K7"])

    def test_echter_stand_alle_verweise_geloest(self):
        funde, _ = _befunde(sv.Path(WURZEL))
        self.assertEqual([], [f.kurz() for f in funde if f.klasse == "K7"],
                         "ein Verweis aus scripts/ oder .github/ ins Regelwerk läuft ins Leere")


class UhrZwangTests(unittest.TestCase):
    def test_urteil_hängt_nicht_an_der_wanduhr(self):
        with tempfile.TemporaryDirectory() as tmp:
            wurzel = _lizenz_fixture(tmp, {"schema": 1, "eigene": {"skills": ["ff-eins"]}, "skills": {
                "fremd": {"quelle": "a/b", "lizenz": "unbekannt", "ausnahme": {
                    "grund": "g", "entscheidung": "e", "faellig": "2026-12-31"}}}}, ordnername="uhr")
            vor, _ = _befunde(wurzel) if False else _befunde_uhr(wurzel, date(2026, 12, 1))
            nach, _ = _befunde_uhr(wurzel, date(2031, 1, 1))
            self.assertEqual([f.kurz() for f in vor], [f.kurz() for f in nach],
                             "der Exit-Pfad hängt am Kalender – Fristen dürfen warnen, nie sperren")

    def test_selbsttest_liest_keine_uhr(self):
        with open(WACHE, encoding="utf-8") as fh:
            quell = fh.read()
        bereich = quell.split("def selftest()")[1].split("def main(")[0]
        for verraeter in ("date.today()", "datetime.now", "time.time"):
            self.assertNotIn(verraeter, bereich, f"Selbsttest liest {verraeter}")


class VerdrahtungTests(unittest.TestCase):
    def test_wache_steht_im_vertraglichen_minimum(self):
        self.assertIn("skills_vertrag.py", gc.GUARDS,
                      "ohne GUARDS (C6) läuft die Wache nie – ein Vertrag ohne Lauf ist Prosa")

    def test_selftest_ist_im_quelltext_verankert(self):
        with open(WACHE, encoding="utf-8") as fh:
            self.assertIn("--selftest", fh.read())

    def test_npm_laeufe_existieren(self):
        with open(os.path.join(WURZEL, "package.json"), encoding="utf-8") as fh:
            laufe = set((json.load(fh).get("scripts") or {}).keys())
        for lauf in ("skills:check", "test:skills"):
            self.assertIn(lauf, laufe)

    def test_runbook_existiert(self):
        self.assertTrue(os.path.exists(os.path.join(WURZEL, "docs", "ANLEITUNG-SKILLS.md")))

    def test_der_selbsttest_läuft_und_bleibt_offline(self):
        r = subprocess.run([sys.executable, WACHE, "--selftest"], cwd=WURZEL,
                           capture_output=True, text=True, timeout=300)
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertIn("selftest OK", r.stdout)


class HumanizerDeSecurityTests(unittest.TestCase):
    """Der vendorte CommonMark-Parser darf nicht still zum Regex-Filter werden."""

    SKILL_SCRIPTS = os.path.join(
        WURZEL, ".claude", "skills", "humanizer-de", "scripts"
    )
    ZWEI_PASS = os.path.join(SKILL_SCRIPTS, "humanizer_two_pass.py")

    def _lade_modul(self):
        """Import ohne Schreibzugriff auf den Skill oder seine Eingabedateien."""
        sys.path.insert(0, self.SKILL_SCRIPTS)
        try:
            spec = importlib.util.spec_from_file_location(
                "humanizer_de_two_pass_security_test", self.ZWEI_PASS
            )
            self.assertIsNotNone(spec)
            modul = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(modul)
            return modul
        finally:
            sys.path.pop(0)

    def test_feste_delimiter_sind_kein_regex_html_filter(self):
        with open(self.ZWEI_PASS, encoding="utf-8") as fh:
            quelltext = fh.read()
        baum = ast.parse(quelltext, filename=self.ZWEI_PASS)
        funktion = next(
            knoten for knoten in baum.body
            if isinstance(knoten, ast.FunctionDef)
            and knoten.name == "commonmark_html_block_ranges"
        )
        for knoten in ast.walk(funktion):
            if not (isinstance(knoten, ast.Call)
                    and isinstance(knoten.func, ast.Attribute)
                    and knoten.func.attr == "compile"):
                continue
            for argument in knoten.args:
                if (isinstance(argument, ast.Constant)
                        and argument.value in {"-->", "?>", "]]>", ">"}):
                    self.fail(
                        "Fester CommonMark-Delimiter zurück als Regex-HTML-Filter: "
                        f"{argument.value!r}"
                    )
        self.assertIn('terminator = "-->"', quelltext)
        self.assertIn("text.find(terminator, start)", quelltext)

    def test_commonmark_kommentarende_und_feste_delimiter(self):
        modul = self._lade_modul()
        for oeffner, schliesser in (
            ("<!--", "-->"), ("<?xml", "?>"),
            ("<![CDATA[", "]]>"), ("<!DOCTYPE html", ">"),
        ):
            with self.subTest(schliesser=schliesser):
                text = f"{oeffner}\n# hidden\n{schliesser}\n# visible\n"
                self.assertEqual(
                    [(0, text.index(schliesser) + len(schliesser))],
                    modul.commonmark_html_block_ranges(text),
                )

        # --!> beendet einen HTML5-Kommentar, aber keinen CommonMark-
        # HTML-Block. Diese Grenze darf nicht still zu Gunsten eines
        # generischen CodeQL-Filters geändert werden.
        text = "<!-- hidden\n# hidden\n--!>\n# still raw\n-->\n# visible\n"
        self.assertEqual(
            [(0, text.index("-->") + len("-->"))],
            modul.commonmark_html_block_ranges(text),
        )


class SiegelTests(unittest.TestCase):
    """K8 (#1001) – alle vier Schutzdateien des Skill-Regelkerns bleiben im Siegel."""

    def test_k8_warnt_ohne_zu_blockieren_wenn_siegel_fehlt(self):
        with tempfile.TemporaryDirectory() as tmp:
            wurzel = sv._fixture(
                sv.Path(tmp) / "k8",
                guard_fest=["assets/css/extended/custom.css"],
                siegel={"schema": 1, "files": {}},
            )
            funde, warnungen = _befunde(wurzel)
            self.assertEqual([], [f for f in funde if f.klasse == "K8"])
            self.assertEqual(len(sv.SIEGEL_PFLICHT),
                             sum(1 for w in warnungen if w.klasse == "K8"))

    def test_siegelzusage_bleibt_stehen(self):
        wurzel = sv.Path(WURZEL)
        self.assertEqual(
            (
                "scripts/skills_vertrag.py",
                "data/skill_lizenzen.json",
                "scripts/skills_portfolio.py",
                "data/skill_portfolio.yaml",
            ),
            sv.SIEGEL_PFLICHT,
        )
        baum = ast.parse((wurzel / sv.SIEGEL_GUARD).read_text(encoding="utf-8"))
        fest: set[str] = set()
        for knoten in baum.body:
            if (isinstance(knoten, ast.Assign)
                    and isinstance(knoten.targets[0], ast.Name)
                    and knoten.targets[0].id == "FEST"):
                fest = {ast.literal_eval(e) for e in knoten.value.elts}
        lock = json.loads((wurzel / sv.SIEGEL_LOCK).read_text(encoding="utf-8"))
        files = lock.get("files") or {}
        gitattributes = {
            ln.strip()
            for ln in (wurzel / ".gitattributes").read_text(encoding="utf-8").splitlines()
            if ln.strip() and not ln.strip().startswith("#")
        }
        for pfad in sv.SIEGEL_PFLICHT:
            self.assertIn(pfad, fest, f"{pfad} muss dauerhaft in integrity_guard.FEST stehen")
            self.assertIn(pfad, files, f"{pfad} muss in data/integrity_lock.json gezeichnet sein")
            erwartet = hashlib.sha256((wurzel / pfad).read_bytes()).hexdigest()
            eintrag = files[pfad]
            gezeichnet = eintrag.get("sha256") if isinstance(eintrag, dict) else eintrag
            self.assertEqual(erwartet, gezeichnet, f"{pfad}: Siegel-Hash weicht vom Arbeitsbaum ab")
            self.assertIn(f"{pfad} merge=binary", gitattributes,
                          f"{pfad} muss in .gitattributes mit merge=binary geschützt sein")
        self.assertEqual([], [w.kurz() for w in sv.k8_siegel(wurzel)],
                         "K8 muss im gezeichneten Bestand vollständig verstummen")


if __name__ == "__main__":
    unittest.main(verbosity=2)
