#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fail-closed regression gate for the two lxml-html-clean XSS advisories.

The Poppy workflow installs this optional dependency set and runs this gate
before processing external HTML. Keep the payloads intentionally inert: the
tests inspect serialized markup and never execute JavaScript.
"""
from __future__ import annotations

from importlib.metadata import version

from lxml import html
from lxml_html_clean import Cleaner

from abhaengigkeits_wache import vergleiche_versionen

MINDESTVERSION = "0.4.7"


def _bereinigen(markup: str, cleaner: Cleaner) -> str:
    baum = html.fromstring(markup)
    cleaner(baum)
    return html.tostring(baum, encoding="unicode")


def _pruefe_keine_payloads(name: str, ausgabe: str, verbotene: tuple[str, ...]) -> None:
    enthalten = [wert for wert in verbotene if wert.casefold() in ausgabe.casefold()]
    if enthalten:
        raise SystemExit(
            f"❌ lxml-html-clean XSS-Gegenprobe `{name}` fehlgeschlagen; "
            f"gefährliche Fragmente bleiben: {', '.join(enthalten)}"
        )


def main() -> int:
    installierte_version = version("lxml-html-clean")
    vergleich = vergleiche_versionen(installierte_version, MINDESTVERSION)
    if vergleich is None or vergleich < 0:
        raise SystemExit(
            f"❌ lxml-html-clean {installierte_version} unterschreitet die "
            f"Sicherheits-Untergrenze {MINDESTVERSION}."
        )

    iframe_und_svg = (
        '<iframe srcdoc="<script>alert(1)</script>" '
        'src="https://example.org/x"></iframe>'
        '<svg><a href="https://example.org/x">Open'
        '<set attributeName="href" to="javascript:alert(2)"></set>'
        '</a></svg>'
    )
    ausgabe = _bereinigen(
        iframe_und_svg,
        Cleaner(safe_attrs_only=False, host_whitelist=["example.org"]),
    )
    _pruefe_keine_payloads("srcdoc/SVG-Animation", ausgabe, ("srcdoc", "javascript:"))

    kommentar_breakout = (
        "<noscript><!--</noscript>"
        "<img src=x onerror=alert(1)>--></noscript>"
    )
    ausgabe = _bereinigen(kommentar_breakout, Cleaner(comments=False))
    _pruefe_keine_payloads(
        "noscript-Kommentar", ausgabe, ("onerror", "alert(1)")
    )

    print(
        f"✅ lxml-html-clean {installierte_version}: XSS-Gegenproben für "
        "srcdoc/SVG-Animation und noscript-Kommentar bestanden."
    )
    return 0


if __name__ == "__main__":  # pragma: no cover - CLI
    raise SystemExit(main())
