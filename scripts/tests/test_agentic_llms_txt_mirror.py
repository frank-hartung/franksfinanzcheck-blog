#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Vertragstest für den ``llms-txt``-Spiegel im SEO-Skill (Lighthouse 13.7.0).

WARUM DIESE TESTS EXISTIEREN (15.12.2026, zum Bump 13.6.0 → 13.7.0)
-------------------------------------------------------------------
``.claude/skills/seo/scripts/agentic_check.py`` bildet den Lighthouse-Audit
``llms-txt`` lokal nach, weil der Skill auch ohne Browser urteilen muss. Ein
Spiegel darf aber nicht still von der geprüften Version abweichen: Dann
meldet der Skill „sauber“, während Lighthouse denselben Fall als Fehler
zählt. Genau das war bei drei Stellen der Fall – und alle drei sind Grenzfälle,
die nur mit einem gezielten Fall auffallen:

  1. HTTP 429 (Rate Limit) wird von Lighthouse mit Score 0 bestraft, nicht als
     „not applicable“ behandelt. Der Spiegel löste bisher *jedes* 4xx in
     „not-applicable“ auf.
  2. Das H1-Muster nutzt in JavaScript ``[^\\S\\r\\n]``, nicht ``\\s``. ``\\s``
     schluckt auch ``\\r`` und ``\\n`` – ein Umbruch vor der Raute darf kein
     Überschriftzeichen erzeugen.
  3. Die Längenprüfung zählt UTF-16-Codepunkte (``content.length``). Ein
     Emoji wiegt dort zwei; Python ``len()`` zählt Codepoints. Bei genau 50
     Zeichen kippt das Urteil.

Die Tests halten die Spiegelung fest, nicht die Lighthouse-Version selbst –
sie laufen ohne Netz und ohne ``node_modules``.
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

WURZEL = Path(__file__).resolve().parents[2]
SKILL_SCRIPT = WURZEL / ".claude" / "skills" / "seo" / "scripts" / "agentic_check.py"
sys.path.insert(0, str(SKILL_SCRIPT.parent))

try:
    import agentic_check  # noqa: E402
    _IMPORTFEHLER = None
except (ImportError, RuntimeError) as fehler:  # requests fehlt oder url_safety-Guard
    agentic_check = None
    _IMPORTFEHLER = fehler


class SpiegelGrundlage(unittest.TestCase):
    """Gemeinsame Sperre: ohne den Skill-Modul gibt es nichts zu prüfen."""

    def setUp(self) -> None:
        if agentic_check is None:
            self.skipTest(f"agentic_check nicht importierbar: {_IMPORTFEHLER}")


def utf16_laenge(text: str) -> int:
    """So zählt JavaScript ``content.length``."""
    return len(text.encode("utf-16-le")) // 2


KOERPER = "# T\n\n[a](b)"  # 11 Zeichen: H1, Leerzeile, ein Markdown-Link


def mit_koerper(n_praefix: int = 0) -> str:
    """Gültiger llms.txt-Körper mit beliebigem Vorrang und Zuwachs."""
    return KOERPER + "x" * n_praefix


def enthaelt(ergebnis: dict, text: str) -> bool:
    """``errors`` ist eine Liste von Sätzen – geprüft wird Teilstring."""
    return any(text in fehler for fehler in ergebnis.get("errors", []))


class HttpGrenzenTest(SpiegelGrundlage):
    def test_429_ist_kein_ausnahmefall(self) -> None:
        """Lighthouse 13.7.0: ``status === 429`` → score 0, kein notApplicable."""
        ergebnis = agentic_check.evaluate_llms_txt(429, mit_koerper(20))
        self.assertEqual(ergebnis["lighthouse"], "fail")
        self.assertIn("HTTP 429", ergebnis["errors"])

    def test_andere_4xx_bleiben_not_applicable(self) -> None:
        for status in (400, 401, 403, 404, 410):
            with self.subTest(status=status):
                ergebnis = agentic_check.evaluate_llms_txt(status, None)
                self.assertEqual(ergebnis["lighthouse"], "not-applicable")
                self.assertEqual(ergebnis["errors"], [])

    def test_5xx_und_fehlerbleiben_fehler(self) -> None:
        for status in (500, 502, 503):
            with self.subTest(status=status):
                ergebnis = agentic_check.evaluate_llms_txt(status, None)
                self.assertEqual(ergebnis["lighthouse"], "fail")

    def test_fehlender_abruf_bleibt_fehler(self) -> None:
        ergebnis = agentic_check.evaluate_llms_txt(None, None)
        self.assertEqual(ergebnis["lighthouse"], "fail")
        self.assertEqual(ergebnis["errors"], ["fetch failed"])


class StrukturTest(SpiegelGrundlage):
    def test_umbruch_vor_der_raute_ist_keine_h1(self) -> None:
        """``\\s`` schluckt ``\\r``; ``[^\\S\\r\\n]`` nicht."""
        inhalt = "\r# T\n\n[a](b)" + "x" * 40
        ergebnis = agentic_check.evaluate_llms_txt(200, inhalt)
        self.assertTrue(enthaelt(ergebnis, 'missing an H1 header'))

    def test_tab_vor_der_raute_ist_h1(self) -> None:
        inhalt = "\t# T\n\n[a](b)" + "x" * 40
        ergebnis = agentic_check.evaluate_llms_txt(200, inhalt)
        self.assertFalse(enthaelt(ergebnis, 'missing an H1 header'))

    def test_doppelte_klammer_ist_kein_markdown_link(self) -> None:
        """``[^[\\]\\r\\n]+``: ``[[a]](b)`` ist kein Link."""
        inhalt = "# T\n\n[[a]](b)" + "x" * 40
        ergebnis = agentic_check.evaluate_llms_txt(200, inhalt)
        self.assertTrue(enthaelt(ergebnis, "contains no Markdown links"))

    def test_einfacher_link_wird_erkannt(self) -> None:
        ergebnis = agentic_check.evaluate_llms_txt(200, mit_koerper(40))
        self.assertFalse(enthaelt(ergebnis, "contains no Markdown links"))

    def test_50_zeichen_grenze_zaehlt_utf16(self) -> None:
        """Genau 50 UTF-16-Einheiten sind für Lighthouse nicht „zu kurz“."""
        inhalt = mit_koerper(37) + "😀"
        self.assertEqual(len(inhalt), 49)
        self.assertEqual(utf16_laenge(inhalt), 50)
        ergebnis = agentic_check.evaluate_llms_txt(200, inhalt)
        self.assertFalse(enthaelt(ergebnis, "shorter than 50 characters"))

    def test_49_zeichen_sind_zu_kurz(self) -> None:
        inhalt = mit_koerper(36) + "😀"
        self.assertEqual(utf16_laenge(inhalt), 49)
        ergebnis = agentic_check.evaluate_llms_txt(200, inhalt)
        self.assertTrue(enthaelt(ergebnis, "shorter than 50 characters"))

    def test_bom_wird_nicht_gezaehlt(self) -> None:
        inhalt = "\ufeff" + mit_koerper(40)
        ergebnis = agentic_check.evaluate_llms_txt(200, inhalt)
        self.assertFalse(enthaelt(ergebnis, 'missing an H1 header'))


if __name__ == "__main__":
    unittest.main()
