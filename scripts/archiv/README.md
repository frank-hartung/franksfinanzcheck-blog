# scripts/archiv/ – stillgelegte Skripte (mit Herkunft)

**Regel: Hier liegt nichts, was noch laufen soll.** Jede Datei hier ist
nachweislich ohne Aufrufer im Betrieb (kein Workflow, kein npm-Skript, kein
anderes Skript, kein Test). Sie bleibt lesbar, weil sie Zeitgeist und
Entscheidungsgrund enthält – nicht, weil sie gebraucht wird.

Wer ein Skript zurückholt: Datei nach `scripts/` zurückschieben, Aufrufer
einhängen, Test schreiben. Ein stillgelegtes Skript ohne Aufrufer ist
**kein** Backup – es ist ein Blindgänger, der bei einer Suche falsche
Sicherheit gibt.

---

## Inhalt

### `llm_proxy_server.py` (328 Zeilen, 02.12.2026 stillgelegt)

Ein HTTP-Proxy, der LLM-Aufrufe des Cloudflare-Workers
(`cloudflare/ki-assistent`) bündeln, validieren und auditieren sollte.

**Warum stillgelegt:** Kein Aufrufer im gesamten Repo – nicht in Workflows,
nicht in npm-Skripten, nicht in `cloudflare/`, nicht in Tests, nicht in
Doku. `data/llm-proxy/` (das eigene Log-Verzeichnis) existiert nicht, wurde
also nie geschrieben. In `cloudflare/ki-assistent/wrangler.toml` stehen die
Variablen `LLM_PROXY_BASE_URL = ""` und `LLM_PROXY_HOSTS = ""` – der Worker
ist bewusst **nicht** an einen Proxy gebunden. Die Produktionsregel T6
(`data/ki_transportweg.yaml`: „Jede Automatik, die ein Modell ruft, muss den
gemeinsamen `scripts/llm_client.py` nutzen – kein zweiter Transportweg")
spricht zusätzlich dagegen, den Proxy zu aktivieren: Er wäre ein **zweiter**
Transportweg neben `llm_client.py`.

**Was er enthält, falls er je gebraucht wird:** asyncio-HTTP-Server,
HMAC-Signatur (`LLM_PROXY_SECRET`), Weiterleitung auf `llm_client`,
Audit-Log. Die Bauart ist dokumentiert im Dateikopf.

### ~~`publish_day_check.py`~~ – **zurückgeholt am 02.12.2026**

Dieses Skript stand hier für wenige Stunden. Der Grund: Es hat keinen
Aufrufer in Workflow oder npm-Skript – aber es ist **Testcode-Bestand**:
`scripts/tests/test_publication_reliability.py` importiert es
(`import publish_day_check as watchdog`) und prüft damit, dass der Watchdog
am Folgetag mit nur einem Live-Artikel korrekt mit Exit 1 scheitert
(`test_watchdog_following_day_one_live_is_failure`). Das Archivieren hat
diesen Test mit einem `ImportError` zerlegt.

**Die Lehre, die bleibt:** „kein Aufrufer im Betrieb" ist **nicht** dasselbe
wie „tot". Ein Modul, das importiert wird, ist ein Aufrufer – auch wenn der
Import in einem Test steht. Wer ein Skript stilllegt, muss **vorher** nach
`import <modul>` im ganzen Repo suchen, nicht nur nach `scripts/<datei>.py`.

Das zugehörige Suchkommando (die Prüfung, die hier gefehlt hat):

```bash
grep -rn "^import $(basename "$datei" .py)$\|^from $(basename "$datei" .py) import" \
  scripts/ tests/ --include='*.py'
```

---

## Nicht hier, sondern in `docs/archiv/`

Vorgangsberichte, Reparatur-Logs und abgeschlossene Kampagnen (`*.md`) liegen
in [`docs/archiv/`](../../docs/archiv/) – dort gilt das Regelwerk aus
[`docs/archiv/README.md`](../../docs/archiv/README.md).
