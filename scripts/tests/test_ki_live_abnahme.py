#!/usr/bin/env python3
"""Regressionstests: KI-Live-Abnahme (docs/KI-TRANSPARENZ-ABNAHME.md §4).

Gegenstand sind die HTTP-prüfbaren Ebenen der Live-Abnahme. Die Browser-
Ebenen (Screenreader, Themen, Pinterest) bleiben Handarbeit und werden von
demselben Prinzip geprüft: ungeprüft heißt „nicht_pruefbar", nie „erfuellt".

Alle Fälle laufen gegen einen lokalen HTTP-Server – kein Netz, keine
Voraussetzung an die Produktivseite.
"""
from __future__ import annotations

import http.server
import socketserver
import sys
import threading
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import ki_live_abnahme as la  # noqa: E402


SEITE = """<!doctype html><html lang="de"><head>
<meta name="ai-generated" content="true">
<meta name="ai-generated-scope" content="text">
<link rel="describedby" href="/impressum/#ki-hinweis">
<script type="application/ld+json">{"@type":"Article","creditText":"Mit KI erstellt oder bearbeitet."}</script>
</head><body><h1>Test</h1></body></html>"""

IMPRESSUM = """<html><body><h2 id="ki-hinweis">Hinweis</h2></body></html>"""

FEED_OK = """<?xml version="1.0" encoding="utf-8"?>
<rss version="2.0" xmlns:ffki="urn:ffki"><channel><title>T</title>
<link rel="describedby" href="/impressum/#ki-hinweis"/>
<ffki:ai-generated>true</ffki:ai-generated>
<ffki:ai-generated-scope>text</ffki:ai-generated-scope>
<item><title>A</title><link rel="describedby" href="/impressum/#ki-hinweis"/>
<ffki:ai-generated>true</ffki:ai-generated>
<ffki:ai-generated-scope>text</ffki:ai-generated-scope>
<description>*Werbung | Zielartikel: mit KI erstellt.</description></item>
</channel></rss>"""

FEED_UNVOLL = """<?xml version="1.0" encoding="utf-8"?>
<rss version="2.0" xmlns:ffki="urn:ffki"><channel><title>T</title>
<item><title>A</title><link>/posts/a/</link>
<description>Unkennzeichnet.</description></item>
</channel></rss>"""

LLMS = """# Inhalt
## Woher diese Inhalte kommen
maschinenlesbare Kennzeichnung · Erzeugungsart in Bild und Ton ·
Betreiber-Erklärung statt Anbieterpflicht · kein Herkunftsbeweis."""


class _Handler(http.server.BaseHTTPRequestHandler):
    wege: dict[str, str] = {}

    def do_GET(self):  # noqa: N802
        _antworte(self, self.path)

    def log_message(self, *args):  # noqa: D102
        pass


class _Server:
    """Kleiner lokaler Server mit einer Seite pro Testlauf."""

    def __init__(self, wege: dict[str, str]):
        self.wege = wege
        self.server = None
        self.port = None

    def __enter__(self) -> str:
        _Handler.wege = self.wege
        self.server = socketserver.TCPServer(("127.0.0.1", 0), _Handler)
        self.port = self.server.server_address[1]
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        return f"http://127.0.0.1:{self.port}/"

    def __exit__(self, *args) -> None:
        self.server.shutdown()
        self.server.server_close()


def _antworte(self, pfad):
    kopf = self.wege.get(pfad)
    if kopf is None:
        self.send_response(404)
        self.end_headers()
        return
    daten = kopf.encode("utf-8")
    self.send_response(200)
    self.send_header("Content-Type", "text/html; charset=utf-8")
    self.send_header("Content-Length", str(len(daten)))
    self.end_headers()
    self.wfile.write(daten)


def _voll() -> dict[str, str]:
    return {"/": SEITE, "/impressum/": IMPRESSUM, "/index.xml": FEED_OK,
            "/llms.txt": LLMS, "/posts/a/": SEITE}


class LiveAbnahmeTest(unittest.TestCase):
    def _status(self, wege: dict[str, str], artikel="posts/a/") -> dict[str, str]:
        with _Server(wege) as basis:
            return {b.code: b.status for b in la.pruefen(basis, artikel)}

    def test_vollstaendige_ki_seite_wird_erfuellt(self):
        status = self._status(_voll())
        for code in ("basis", "impressum", "meta", "jsonld", "feed-kanal",
                     "feed-item", "llms"):
            self.assertEqual(status.get(code), "erfuellt", code)

    def test_fehlende_kennzeichnung_ist_offen_kein_erfolg(self):
        status = self._status({"/": "<html><body>ohne Kennzeichnung</body></html>",
                               "/impressum/": IMPRESSUM,
                               "/posts/a/": "<html><body>ohne Kennzeichnung</body></html>",
                               "/index.xml": FEED_UNVOLL,
                               "/llms.txt": "<html><body>nur Titel</body></html>"})
        self.assertEqual(status.get("meta"), "offen")
        self.assertEqual(status.get("jsonld"), "offen")
        self.assertEqual(status.get("llms"), "offen")

    def test_feed_ohne_herkunftsangaben_ist_offen(self):
        wege = _voll()
        wege["/index.xml"] = FEED_UNVOLL
        status = self._status(wege)
        self.assertEqual(status.get("feed-kanal"), "offen")
        self.assertEqual(status.get("feed-item"), "offen")

    def test_fehlender_impressum_anchor_ist_offen(self):
        wege = _voll()
        wege["/impressum/"] = "<html><body>ohne Anker</body></html>"
        status = self._status(wege)
        self.assertEqual(status.get("impressum"), "offen")
        self.assertEqual(status.get("meta"), "erfuellt")  # Artikel selbst ok

    def test_nicht_erreichbare_basis_ist_werkzeugfehler(self):
        status = {b.code: b.status for b in la.pruefen("http://127.0.0.1:1/")}
        self.assertEqual(status.get("basis"), "fehler")

    def test_nicht_pruefbare_ebenen_werden_ausgewiesen(self):
        with _Server(_voll()) as basis:
            befunde = la.pruefen(basis, "posts/a/")
        schema = [b for b in befunde if b.code == "schema"]
        self.assertEqual(len(schema), 1)
        self.assertEqual(schema[0].status, "nicht_pruefbar")

    def test_markdown_enthaelt_status_und_legende(self):
        with _Server(_voll()) as basis:
            befunde = la.pruefen(basis, "posts/a/")
        text = la.markdown(befunde, zeitpunkt="2026-12-15T12:00:00Z",
                           basis=basis, artikel="posts/a/")
        self.assertIn("| erfuellt |", text)
        self.assertIn("nicht_pruefbar", text)
        self.assertIn("2026-12-15T12:00:00Z", text)

    def test_main_exitcodes(self):
        self.assertEqual(la.main(["--basis", "http://127.0.0.1:1/"]), 2)
        with _Server(_voll()) as basis:
            self.assertEqual(la.main(["--basis", basis, "--artikel", "posts/a/"]), 0)
        wege = {"/": "<html></html>", "/posts/a/": "<html></html>",
                "/impressum/": "<html></html>", "/index.xml": FEED_UNVOLL,
                "/llms.txt": "<html></html>"}
        with _Server(wege) as basis:
            self.assertEqual(la.main(["--basis", basis, "--artikel", "posts/a/"]), 1)


if __name__ == "__main__":
    unittest.main()
