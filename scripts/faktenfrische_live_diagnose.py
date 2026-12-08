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


def diagnose(cfg):
    """Gibt nur feste Statusklassen/HTTP-Codes aus, nie Antwort oder Secrets."""
    results = []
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
    art = {'titel': 'Diagnose', 'beschreibung': '', 'body': 'Dies ist ein technischer Test.', 'fm': ''}
    dossier = {'treffer': [{'url': URL, 'titel': 'Technischer Test', 'datum': '',
                            'herausgeber': 'Test', 'auszug': 'Dies ist ein technischer Test.',
                            'belegfaehig': True}]}
    try:
        providers = ff.verfuegbare_anbieter()
    except Exception:
        return results + [('modell', 'konfiguration-fehler')], 1
    if not providers:
        results.append(('modell', 'kein-anbieter-konfiguriert'))
    for provider in providers:
        try:
            with patch.object(ff, 'verfuegbare_anbieter', return_value=[provider]), \
                 contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                _, _, status = ff.claude_fachpruefung(art, dossier, cfg)
            if status.startswith('geprüft (') and 'verworfen' not in status:
                result = 'ok'
            else:
                match = re.search(r'\bHTTP (\d{3})\b', status)
                result = 'HTTP ' + match.group(1) if match else 'fehlgeschlagen'
        except Exception:
            result = 'fehlgeschlagen'
        results.append((provider, result))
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
            safe_name = name if name in ('jina', 'modell', 'gemini', 'groq', 'nvidia', 'cloudflare') else 'anbieter'
            safe_result = result if re.fullmatch(r'ok|fehlgeschlagen|kein-anbieter-konfiguriert|konfiguration-fehler|HTTP [1-5][0-9]{2}', result) else 'fehlgeschlagen'
            print(f'::notice title=Faktenfrische-Livediagnose::{safe_name}: {safe_result}')
    print('Nur Transportdiagnose; keine redaktionelle Prüfung und keine Veröffentlichung.')
    return rc


if __name__ == '__main__':
    raise SystemExit(main())
