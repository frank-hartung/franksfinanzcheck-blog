#!/usr/bin/env python3
"""Headless live crawl for the local SEO Spider and scheduled reports.

Ausgang (wf: `seo-spider-weekly.yml` verlässt sich darauf):
    0  Crawl vollständig, keine HTTP-/Verbindungsfehler
    1  Befund: HTTP-/Verbindungsfehler gefunden (--fail-on-errors) oder
       Zeitlimit erreicht – die Website muss geprüft werden
    2  Bedienerfehler (Argumente, Lesefehler, unvollständige Berichtsvorlage)
    3  Messweg blockiert: Der Bot-Schutz der Website hat keinen Inhalt
       ausgeliefert. Kein SEO-Befund, sondern eine Störung der Messung –
       ein Neustart ändert nichts, eine Freigabe im CDN schon.
    4  Werkzeugfehler: der Spider selbst ist gebrochen (Ausnahme) – kein
       Urteil über die Website, aber auch kein grüner Lauf.

Getrennte Codes sind der Punkt (WF-6BCB / Issue #1399): Fünf Wochen rote
Live-Crawls meldeten „API-Key abgelaufen? Workflow neu starten“. Der wahre
Grund war ein CDN-Endpunkt, den der Spider als Seite behandelte, und die
Meldung konnte ihn nicht nennen, weil Rot für beides dasselbe Rot war.
"""
from __future__ import annotations
import argparse, json, sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "seo-spider"))
from crawler import crawl, csv_text, links_csv_text  # noqa: E402
from compare import compare_pages  # noqa: E402

BLOCKED_EXIT, FINDING_EXIT, USAGE_EXIT, WERKZEUG_EXIT = 3, 1, 2, 4


def _klartext_status(row):
    return str(row["status"])


def fehlquellen(result):
    """Fehlerhafte URLs samt der Seiten, die auf sie verweisen.

    Ein „404“ ohne die fragende Seite ist keine Arbeitsanweisung. Die
    Kantenliste des Crawls enthält beides – hier wird sie zusammengeführt.
    """
    zeilen = result.get("pages", [])
    fehler = {row["url"]: row for row in zeilen
              if row["status"] == "ERROR" or (isinstance(row["status"], int) and row["status"] >= 400)}
    herkunft = {url: [] for url in fehler}
    for edge in result.get("links", []):
        ziel = edge.get("target")
        if ziel in herkunft and edge.get("internal"):
            herkunft[ziel].append(edge.get("source", ""))
    return [{"status": _klartext_status(fehler[url]), "url": url,
             "befund": fehler[url].get("issues", ""),
             "quellen": sorted(set(quell for quell in herkunft[url] if quell))} for url in sorted(fehler)]


def bilanz(result):
    """Zählen, was der Lauf aussagt – nach Klasse, nicht nur nach Farbe."""
    zeilen = result.get("pages", [])
    fehler = [row for row in zeilen if row["status"] == "ERROR"]
    http = [row for row in zeilen if isinstance(row["status"], int) and row["status"] >= 400]
    return {
        "seiten": len(zeilen),
        "befundseiten": sum(bool(row["issues"]) for row in zeilen),
        "fehler": len(fehler) + len(http),
        "verbindungsfehler": len(fehler),
        "http_fehler": len(http),
        "bot_pruefungen": int(result.get("bot_challenges", 0) or 0),
        "blockiert": bool(result.get("blocked")),
        "blockgrund": result.get("block_reason", ""),
        "cdn_routen": int(result.get("infrastructure_links", 0) or 0),
        "cdn_endpunkte": len(result.get("infrastructure_urls", []) or []),
        "ausgeschlossen": len(result.get("excluded_urls", []) or []),
        "verschleierte_adressen": len(result.get("emails_obfuscated", []) or []),
        "zeiten": sum(1 for row in zeilen if row.get("elapsed_ms")),
    }


def zusammenfassung(result, herkunft, titel="Wöchentlicher Live-SEO-Crawl"):
    """Markdown für die Job-Zusammenfassung: Ursache zuerst, dann Beleg."""
    k = bilanz(result)
    zeilen = [f"## {titel}", ""]
    zeilen.append(f"- **{k['seiten']}** URLs geprüft · **{k['befundseiten']}** mit Befunden · **{k['fehler']}** HTTP-/Verbindungsfehler")
    if k["bot_pruefungen"]:
        zeilen.append(f"- **Bot-Prüfungen: {k['bot_pruefungen']}**"
                      + (" – der Crawl hat **keinen Inhalt** gemessen (Messweg gestört, kein SEO-Befund)." if k["blockiert"] else "."))
    if k["cdn_routen"]:
        zeilen.append(f"- CDN-Routen nicht gecrawlt: {k['cdn_routen']} Verweise auf {k['cdn_endpunkte']} Endpunkte "
                      f"(davon {k['verschleierte_adressen']} verschleierte E-Mail-Adressen) – kein Befund, siehe README Abschnitt #1399.")
    if k["ausgeschlossen"]:
        zeilen.append(f"- Ausgeschlossene URLs: {k['ausgeschlossen']}")
    if herkunft:
        zeilen += ["", "### Fehlerhafte URLs", "", "| Status | URL | verlinkt von |", "| --- | --- | --- |"]
        for eintrag in herkunft[:40]:
            quellen = eintrag["quellen"]
            notiz = ", ".join(quellen[:3]) + (f" (+{len(quellen) - 3} weitere)" if len(quellen) > 3 else "")
            zeilen.append(f"| {eintrag['status']} | `{eintrag['url']}` | {notiz or 'keine Fundstelle im Crawl'} |")
        if len(herkunft) > 40:
            zeilen.append(f"| … | {len(herkunft) - 40} weitere Fehler-URLs im JSON-Bericht | |")
    findings = Counter(token for row in result.get("pages", []) for token in (row.get("issues") or "").split("; ") if token)
    if findings:
        zeilen += ["", "### Befunde nach Art", ""]
        zeilen += [f"- {name}: {anzahl}" for name, anzahl in findings.most_common(12)]
    if result.get("comparison"):
        delta = result["comparison"]["summary"]
        zeilen += ["", f"**Vergleich zur Vorwoche:** +{delta['added']} neu · -{delta['removed']} entfernt · "
                       f"{delta['changed']} geändert · {delta['unchanged']} unverändert"]
    zeilen += ["", f"_Bericht: Artefakt `seo-spider-report` (JSON, Seiten-CSV, Linkgraph-CSV, Log)._"]
    return "\n".join(zeilen) + "\n"


def entscheidung(result, fail_on_errors):
    """Exit-Code aus der Bilanztabelle – nicht aus der Zahl der roten Zeilen."""
    k = bilanz(result)
    if k["blockiert"]:
        return BLOCKED_EXIT
    if fail_on_errors and (k["fehler"] or result.get("timed_out")):
        return FINDING_EXIT
    return 0


def _ci_meldungen(herkunft, k):
    """::error::-Annotationen: sie landen im Run-Log und damit in der Alert-Meldung."""
    for eintrag in herkunft[:10]:
        print(f"::error::Live-Crawl {eintrag['status']}: {eintrag['url']} "
              f"(verlinkt von {len(eintrag['quellen'])} Seiten im Crawl)")
    if len(herkunft) > 10:
        print(f"::error::und {len(herkunft) - 10} weitere fehlerhafte URLs – siehe Artefakt-Bericht")
    if k["bot_pruefungen"]:
        grund = k["blockgrund"] or "Bot-Schutz"
        print(f"::error::Bot-Prüfung erkannt ({grund}) auf {k['bot_pruefungen']} Antworten – "
              "kein Inhalt gemessen; Freigabe des Spider-User-Agents im CDN prüfen")
    elif k["blockiert"]:
        # Blockiert ohne Bot-Prüfung: Start-URL nicht erreichbar, robots.txt
        # ließ nichts zu, oder der Lauf endete ohne einzige Seite.
        print(f"::error::Crawl blockiert ({k['blockgrund'] or 'kein Messergebnis'}): "
              "keine einzige Antwort unter HTTP 400 – dieser Lauf hat nichts gemessen")
    if k["cdn_routen"]:
        print(f"::notice::{k['cdn_routen']} CDN-Routen-Verweise (z. B. Cloudflare /cdn-cgi/) bewusst nicht gecrawlt – kein Befund")


def main():
    parser = argparse.ArgumentParser(description="Respectful same-domain technical SEO crawl (no third-party dependencies).")
    parser.add_argument("--url", default="https://franksfinanzcheck.de/", help="Public start URL (default: blog live site)")
    parser.add_argument("--max-pages", type=int, default=500, help="Page limit (1–5000; default 500)")
    parser.add_argument("--delay", type=float, default=0.5, help="Minimum seconds between page requests (default 0.5)")
    parser.add_argument("--timeout", type=int, default=12, help="Per-request timeout in seconds")
    parser.add_argument("--time-limit", type=int, default=900, help="Maximum total crawl time in seconds (default 900)")
    parser.add_argument("--depth", type=int, default=10, help="Maximum internal-link depth (default 10)")
    parser.add_argument("--sitemap", help="Optional sitemap URL; robots.txt sitemaps are detected automatically")
    parser.add_argument("--seed-file", type=Path, help="Optional newline-separated URL list to crawl")
    parser.add_argument("--follow-nofollow", action="store_true", help="Also crawl URLs linked with rel=nofollow")
    parser.add_argument("--check-external", action="store_true", help="Check up to 100 unique external links with HEAD requests (opt-in)")
    parser.add_argument("--exclude", action="append", default=[], metavar="REGEX",
                        help="URL-Teilmuster, das nicht als Seite gecrawlt wird (mehrfach möglich)")
    parser.add_argument("--exclude-file", type=Path, metavar="DATEI",
                        help="Datei mit Ausschluss-Mustern, eines pro Zeile (# = Kommentar)")
    parser.add_argument("--retries", type=int, default=1, help="Wiederholungen bei flüchtiger Netzstörung (0–2, Standard 1)")
    parser.add_argument("--json", dest="json_path", type=Path, help="Write the complete report to a JSON file")
    parser.add_argument("--csv", dest="csv_path", type=Path, help="Write page inventory to a CSV file")
    parser.add_argument("--links-csv", type=Path, help="Write internal and external link graph to a CSV file")
    parser.add_argument("--compare", type=Path, help="Compare this run with a previous SEO Spider JSON export")
    parser.add_argument("--diff-json", type=Path, help="Write a machine-readable comparison report")
    parser.add_argument("--github-summary", type=Path, metavar="DATEI",
                        help="Markdown-Zusammenfassung schreiben (Actions $GITHUB_STEP_SUMMARY) und ::error::-Annotationen ausgeben")
    parser.add_argument("--fail-on-errors", action="store_true", help="Exit 1 if an HTTP-/Verbindungsfehler gefunden wird")
    parser.add_argument("--selftest", action="store_true", help="Logik-Beweis ohne Netz und ohne Schreibgriff")
    args = parser.parse_args()
    if args.selftest:
        return selbsttest()
    try:
        return abarbeiten(args)
    except Exception as exc:  # noqa: BLE001 – ein Crash darf nicht als Befund der Website gelesen werden
        print(f"::error::Spider-Werkzeugfehler ({type(exc).__name__}): {str(exc)[:300]}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        return WERKZEUG_EXIT


def abarbeiten(args):
    try:
        if args.diff_json and not args.compare:
            raise ValueError("--diff-json benötigt zusätzlich --compare.")
        if args.timeout < 1 or args.time_limit < 1:
            raise ValueError("Timeouts müssen mindestens eine Sekunde betragen.")
        if not 0 <= args.retries <= 2:
            raise ValueError("--retries akzeptiert 0, 1 oder 2.")
        seeds = args.seed_file.read_text(encoding="utf-8").splitlines() if args.seed_file else []
        seeds = [line.strip() for line in seeds if line.strip() and not line.lstrip().startswith("#")]
        if len(seeds) > 5000:
            raise ValueError("Seed-Liste ist auf 5.000 URLs begrenzt.")
        muster = list(args.exclude)
        if args.exclude_file:
            muster += [line.strip() for line in args.exclude_file.read_text(encoding="utf-8").splitlines()
                       if line.strip() and not line.lstrip().startswith("#")]
        result = crawl(args.url, args.max_pages, args.delay, args.timeout, max_seconds=args.time_limit,
                       max_depth=args.depth, seed_urls=seeds, sitemap_url=args.sitemap, follow_nofollow=args.follow_nofollow,
                       check_external=args.check_external, exclude_patterns=muster, retries=args.retries)
        if args.compare:
            baseline = json.loads(args.compare.read_text(encoding="utf-8"))
            if not isinstance(baseline, dict) or not isinstance(baseline.get("pages"), list):
                raise ValueError("Vergleichsdatei enthält kein gültiges pages-Array.")
            result["comparison"] = compare_pages(result["pages"], baseline["pages"])
    except (ValueError, OSError, json.JSONDecodeError) as exc:
        print(f"SEO Spider: {exc}", file=sys.stderr)
        return USAGE_EXIT
    result["generated_at"] = datetime.now(timezone.utc).isoformat()
    pages = result["pages"]
    herkunft = fehlquellen(result)
    k = bilanz(result)
    print(f"SEO Spider: {k['seiten']} URLs geprüft · {k['befundseiten']} URLs mit Befunden · {k['fehler']} HTTP-/Verbindungsfehler")
    print(f"robots.txt: {'gelesen' if result['robots_checked'] else 'nicht verfügbar'} · Sitemaps: {result['sitemaps_found']} · Sitemap-URLs nicht gecrawlt: {result['sitemap_unseen_urls']}")
    print(f"Interne Links: {sum(page['outlinks'] for page in pages)} · externe Links: {sum(page['external_links'] for page in pages)} (geprüft: {result['external_checked']}, offen: {result['external_unchecked']})")
    if k["cdn_routen"]:
        print(f"CDN-Routen nicht gecrawlt: {k['cdn_routen']} Verweise auf {k['cdn_endpunkte']} Endpunkte "
              f"({k['verschleierte_adressen']} verschleierte E-Mail-Adressen entschlüsselt)")
    if k["ausgeschlossen"]:
        print(f"Ausschluss-Regeln: {len(result['exclude_patterns'])} Muster · {k['ausgeschlossen']} URLs nicht gecrawlt")
    if k["bot_pruefungen"]:
        grund = f" – {k['blockgrund']}" if k["blockgrund"] else ""
        zusatz = " · CRAWL BLOCKIERT, kein Inhalt gemessen" if k["blockiert"] else ""
        print(f"Bot-Prüfungen: {k['bot_pruefungen']} Antworten{grund}{zusatz}")
    if result.get("comparison"):
        delta = result["comparison"]["summary"]
        print(f"Vergleich: +{delta['added']} neu · -{delta['removed']} entfernt · {delta['changed']} geändert · {delta['unchanged']} unverändert")
    if result["limit_reached"]: print(f"URL-Limit ({result['max_pages']}) erreicht; weitere URLs stehen ggf. noch in der Warteschlange.")
    if result["depth_skipped"]: print(f"Klicktiefe begrenzt: {result['depth_skipped']} URLs jenseits Tiefe {result['max_depth']} ausgelassen.")
    if result["timed_out"]: print("Zeitlimit erreicht; der Crawl-Bericht ist unvollständig.")
    if result["stopped"]: print("Crawl wurde manuell gestoppt; der Bericht ist unvollständig.")
    if herkunft:
        print("Fehlerhafte URLs (Status · URL · verlinkt von):")
        for eintrag in herkunft:
            quellen = ", ".join(eintrag["quellen"][:3]) + (f" +{len(eintrag['quellen']) - 3}" if len(eintrag["quellen"]) > 3 else "")
            print(f"  {eintrag['status']}  {eintrag['url']}  ← {quellen or 'keine Fundstelle im Crawl'}")
    for row in pages:
        if row["issues"]:
            print(f"{row['status']}  {row['url']}  — {row['issues']}")
    if args.json_path:
        args.json_path.parent.mkdir(parents=True, exist_ok=True)
        args.json_path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"JSON: {args.json_path}")
    if args.csv_path:
        args.csv_path.parent.mkdir(parents=True, exist_ok=True)
        args.csv_path.write_text(csv_text(pages), encoding="utf-8-sig", newline="")
        print(f"CSV: {args.csv_path}")
    if args.links_csv:
        args.links_csv.parent.mkdir(parents=True, exist_ok=True)
        args.links_csv.write_text(links_csv_text(result["links"]), encoding="utf-8-sig", newline="")
        print(f"Link-CSV: {args.links_csv}")
    if args.diff_json:
        if not result.get("comparison"):
            print("--diff-json benötigt zusätzlich --compare.", file=sys.stderr)
            return USAGE_EXIT
        args.diff_json.parent.mkdir(parents=True, exist_ok=True)
        args.diff_json.write_text(json.dumps(result["comparison"], ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"Differenzbericht: {args.diff_json}")
    code = entscheidung(result, args.fail_on_errors)
    if args.github_summary:
        try:
            args.github_summary.parent.mkdir(parents=True, exist_ok=True)
            args.github_summary.write_text(zusammenfassung(result, herkunft), encoding="utf-8")
        except OSError as exc:
            print(f"SEO Spider: Zusammenfassung nicht geschrieben ({exc})", file=sys.stderr)
        _ci_meldungen(herkunft, k)
    if code == BLOCKED_EXIT:
        print("CRAWL BLOCKIERT (Bot-Schutz): kein Inhalt gemessen. Das ist keine "
              "Inhaltsaussage über die Website – bitte den Spider im CDN freigeben.", file=sys.stderr)
    elif code == FINDING_EXIT:
        print(f"LIVE-BEFUND: {k['fehler']} fehlerhafte URL(s) im Crawl"
              + (" · Zeitlimit erreicht" if result["timed_out"] else ""), file=sys.stderr)
    return code


def selbsttest():
    """Logik-Beweis ohne Netz und ohne Schreibgriff (Selbsttest-Lauf, C15-fest)."""
    probe = {
        "pages": [
            {"url": "https://example.com/", "status": 200, "issues": "", "outlinks": 1,
             "external_links": 0, "infrastructure_links": 1, "excluded_links": 0,
             "obfuscated_emails": ["redaktion@example.com"], "elapsed_ms": 20},
            {"url": "https://example.com/weg/", "status": 404, "issues": "HTTP error",
             "outlinks": 0, "external_links": 0, "elapsed_ms": 12},
            {"url": "https://example.com/ziel/", "status": "ERROR", "issues": "Verbindung fehlgeschlagen",
             "outlinks": 0, "external_links": 0, "elapsed_ms": 3},
        ],
        "links": [
            {"target": "https://example.com/cdn-cgi/l/email-protection", "internal": True, "status": "INFRASTRUCTURE"},
            {"target": "https://example.com/weg/", "internal": True, "source": "https://example.com/"},
        ],
        "bot_challenges": 0, "blocked": False, "block_reason": "",
        "infrastructure_urls": ["/cdn-cgi/l/email-protection"], "excluded_urls": [],
        "exclude_patterns": [], "emails_obfuscated": ["redaktion@example.com"],
        "infrastructure_links": 1, "robots_checked": True, "sitemaps_found": 1,
        "sitemap_unseen_urls": 0, "external_checked": 0, "external_unchecked": 0,
        "limit_reached": False, "depth_skipped": 0, "timed_out": False, "stopped": False, "max_pages": 500, "max_depth": 10,
    }
    korrekt = {
        "fehler": 2, "verbindungsfehler": 1, "http_fehler": 1, "seiten": 3,
        "cdn_routen": 1, "verschleierte_adressen": 1, "blockiert": False, "bot_pruefungen": 0,
    }
    k = bilanz(probe)
    for feld, wert in korrekt.items():
        assert k[feld] == wert, f"{feld}: erwartet {wert}, gemessen {k[feld]}"
    quellen = fehlquellen(probe)
    assert [eintrag["url"] for eintrag in quellen] == ["https://example.com/weg/", "https://example.com/ziel/"], quellen
    assert quellen[0]["quellen"] == ["https://example.com/"], quellen[0]["quellen"]
    assert quellen[1]["quellen"] == [], "ohne Fundstelle im Linkgraph darf nichts behauptet werden"
    bericht = zusammenfassung(probe, quellen)
    assert "Fehlerhafte URLs" in bericht and "CDN-Routen nicht gecrawlt" in bericht
    assert bericht.count("| 404 |") == 1 and "| ERROR |" in bericht
    assert entscheidung(probe, True) == FINDING_EXIT
    assert entscheidung(probe, False) == 0
    gesperrt = dict(probe, blocked=True, block_reason="cloudflare-challenge", bot_challenges=3)
    assert entscheidung(gesperrt, False) == BLOCKED_EXIT, "blockierter Lauf darf nicht grün aussehen"
    assert "keinen Inhalt" in zusammenfassung(gesperrt, [])
    assert cloudflare_email_probe() is True
    print("SEO Spider CLI: Selbsttest OK (Bilanz, Fehlerherkunft, Exit-Entscheidung, Zusammenfassung)")
    return 0


def cloudflare_email_probe():
    """Der Crawler-Decoder muss die Adresse liefern – der CLI verlässt sich darauf."""
    sys.path.insert(0, str(ROOT / "tools" / "seo-spider"))
    from crawler import cloudflare_email, infrastructure_path
    key = 0x3a
    adresse = "kontakt@example.com"
    payload = f"{key:02x}" + "".join(f"{ord(zeichen) ^ key:02x}" for zeichen in adresse)
    return cloudflare_email(payload) == adresse and infrastructure_path("https://example.com/cdn-cgi/l/email-protection")


if __name__ == "__main__":
    raise SystemExit(main())
