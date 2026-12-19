#!/usr/bin/env python3
"""Schreibfreie, manuelle Live-Diagnose der Recherche- und Modelltransporte.

Nur synthetischer Testtext; keine Artikel, Queue, Ledger oder Reports schreiben.
Das Ergebnis ist kein inhaltlicher Faktencheck. Die Limits der Anbieter gelten.
"""
import contextlib
import io
import os
import re
import sys
from unittest.mock import patch

import faktenfrische as ff

URL = 'https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/start.html'

_PROBE_SAEATZE = (
    'Die Festpreisgarantie sichert den Arbeitspreis über die Vertragslaufzeit hinaus.',
    'Grundversorgungstarife wechseln zum Jahresbeginn, wenn die Preisgleitklausel greift.',
    'Ein Anbieterwechsel ist jederzeit möglich; die Kündigungsfrist beträgt zwei Wochen.',
    'Der Bonus wird in der ersten Rechnung gutgeschrieben und im Jahr darauf verrechnet.',
    'Netzentgelte, Steuern und Umlagen sind Bestandteil des Arbeitspreises.',
    'Ein Preisanpassungsvorbehalt muss im Vertrag klar ausgewiesen sein.',
    'Die Haushaltsrechnung zeigt Abschlag und Verbrauch getrennt ausweisen.',
    'Wer wechselt, sollte den Zählerstand zum Lieferbeginn fotografisch festhalten.',
)


def _probe_body(ziel: int = 17000) -> str:
    """Deterministischer Prüfkörper in Median-Größe eines Blog-Artikels.

    Der Körper wandert vollständig in den KI-Prompt („ARTIKELTEXT
    (vollständig)“); nur so testet die Diagnose TPM, Latenz und
    Antwortvollständigkeit so wie ein echter Recherche-Lauf.
    """
    teile, laenge, i = [], 0, 0
    while laenge < ziel:
        block = (f'Absatz {i + 1}. '
                 f'{_PROBE_SAEATZE[i % len(_PROBE_SAEATZE)]} '
                 f'{_PROBE_SAEATZE[(i + 3) % len(_PROBE_SAEATZE)]}\n\n')
        teile.append(block)
        laenge += len(block)
        i += 1
    return ''.join(teile)


def diagnose(cfg):
    """Gibt nur feste Statusklassen/HTTP-Codes aus, nie Antwort oder Secrets."""
    results = []
    # Leseweg: Crawl4AI (Apache-2.0) ist Stufe 1, Jina Reader die
    # Rückfallebene (PR #1609). Beide Zustände sind „ok“ – der Kettenabruf
    # unten liefert das eigentliche Ergebnis. Der aktive Weg geht als
    # reine Informationszeile in Log/Annotation, ohne die RC-Logik zu
    # berühren („ok“ bleibt „ok“, gleich welcher Weg installiert ist).
    try:
        import werkbank_adapters as _wa
        weg = 'crawl4ai' if _wa._modul_da('crawl4ai') else 'jina-rueckfall'
    except Exception:
        weg = 'jina-rueckfall'
    results.append(('leser', 'ok'))
    print(f'Leseweg: {weg}')
    if os.environ.get('GITHUB_ACTIONS') == 'true':
        print(f'::notice title=Faktenfrische-Leseweg::{weg}')
    try:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            hit, error = ff.sammle_web(URL, ['strom'], 1800)
        if hit and hit.get('auszug') and hit.get('url') == URL:
            results.append(('jina', 'ok'))
        else:
            code = re.search(r'HTTP Error (\d{3})\b', error or '')
            results.append(('jina', 'HTTP ' + code.group(1) if code else 'fehlgeschlagen'))
    except Exception:  # keine Fehlertexte oder URLs mit Zugangsdaten ausgeben
        results.append(('jina', 'fehlgeschlagen'))

    # Fiktiver Prüftext und ein klar als Test markierter Auszug, KEINE
    # Verwendung als Fundstelle oder Faktencheck im Bestand.
    art = {'titel': 'Diagnose', 'beschreibung': '', 'body': _probe_body(), 'fm': ''}
    dossier = {'treffer': [{'url': URL, 'titel': 'Technischer Test', 'datum': '',
                            'herausgeber': 'Test', 'auszug': 'Dies ist ein technischer Test.',
                            'belegfaehig': True}]}
    try:
        providers = ff.verfuegbare_anbieter()
    except Exception:
        return results + [('modell', 'konfiguration-fehler')], 1
    if not providers:
        results.append(('modell', 'kein-anbieter-konfiguriert'))
    roh = []
    for provider in providers:
        try:
            with patch.object(ff, 'verfuegbare_anbieter', return_value=[provider]), \
                 contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                _, _, status = ff.claude_fachpruefung(art, dossier, cfg)
            # Die Rückgabe ist vertraglich geheimnisfrei (faktenfrische.py
            # protokolliert nur Anbieter, Modell, HTTP-Code oder Fehlerklasse).
            roh.append(f'{provider}: {status}')
            if status.startswith('geprüft (') and 'verworfen' not in status:
                result = 'ok'
            else:
                match = re.search(r'\bHTTP (\d{3})\b', status)
                result = 'HTTP ' + match.group(1) if match else 'fehlgeschlagen'
        except Exception as exc:  # nur den Klassennamen nennen, nie str(exc)
            roh.append(f'{provider}: Ausnahme {type(exc).__name__}')
            result = 'fehlgeschlagen'
        results.append((provider, result))
    if roh:
        print('Rohstatus (Anbieter/Modell/HTTP- oder Fehlerklasse; ohne '
              'Schlüsselmaterial, Antworttexte oder URLs):')
        for zeile in roh:
            print(' - ' + zeile)
            if os.environ.get('GITHUB_ACTIONS') == 'true':
                sicher = re.sub(r'[^A-Za-z0-9:/ ._()=-]', '', zeile)[:140]
                print(f'::notice title=Faktenfrische-Rohstatus::{sicher}')
    # Fallback verfügbar und Reader erreichbar; einzelne Anbieterfehler
    # bleiben dennoch sichtbar und führen zum roten Diagnoseergebnis.
    return results, 0 if results and all(value == 'ok' for _, value in results) else 1


def main():
    try:
        results, rc = diagnose(ff.lade_config())
    except Exception:
        print('Diagnose: Konfiguration oder Test fehlgeschlagen', file=sys.stderr)
        return 1
    for name, result in results:
        print(f'{name}: {result}')
        # Über die GitHub-Annotations-API auch lesbar, wenn die getrennten
        # Blob-Hosts für Logs nicht erreichbar sind. Nur feste Statuswerte;
        # keine Antworttexte, Auszüge, URLs oder Schlüssel.
        if os.environ.get('GITHUB_ACTIONS') == 'true':
            safe_name = name if name in ('jina', 'leser', 'modell', 'gemini', 'groq', 'nvidia', 'cloudflare') else 'anbieter'
            safe_result = result if re.fullmatch(r'ok|fehlgeschlagen|kein-anbieter-konfiguriert|konfiguration-fehler|HTTP [1-5][0-9]{2}', result) else 'fehlgeschlagen'
            print(f'::notice title=Faktenfrische-Livediagnose::{safe_name}: {safe_result}')
    print('Nur Transportdiagnose; keine redaktionelle Prüfung und keine Veröffentlichung.')
    return rc


if __name__ == '__main__':
    raise SystemExit(main())
