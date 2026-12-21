#!/usr/bin/env python3
# TEMPORÄRE Diagnose für WF-6BCB (wird nach der Ursachenermittlung entfernt).
# Fängt alles, was im Actions-Log unsichtbar bleibt: HTTP-Proben, Crawl-Ausgang,
# JSON-Analyse des Berichts. Ergebnis als Markdown-Datei.
from __future__ import annotations

import collections
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://franksfinanzcheck.de"
UA = "FF-SEO-Spider/2.0 (+https://franksfinanzcheck.de/; local SEO audit)"
BROWSER_UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
              "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")


def run(cmd: list[str], timeout: int = 60) -> str:
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        out = (proc.stdout or "") + (proc.stderr or "")
        return f"$ {' '.join(cmd)}\n[exit {proc.returncode}]\n{out}".strip()
    except Exception as exc:  # noqa: BLE001
        return f"$ {' '.join(cmd)}\n[AUSNAHME] {type(exc).__name__}: {exc}"


def section(title: str) -> str:
    return f"\n\n## {title}\n"


def main() -> int:
    report_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/tmp/diagnose.md")
    max_pages = int(os.environ.get("MAX_PAGES", "500"))
    chunks: list[str] = ["# Diagnose Wöchentlicher Live-SEO-Crawl (WF-6BCB)"]

    chunks.append(section("Umgebung"))
    chunks.append(run(["uname", "-a"]))
    chunks.append(run([sys.executable, "--version"]))
    chunks.append(f"UTC: {time.strftime('%Y-%m-%d %H:%M:%S', time.gmtime())}")

    chunks.append(section("HTTP-Proben mit Spider-User-Agent"))
    for path in ("/", "/robots.txt", "/sitemap.xml", "/sitemap_index.xml", "/sitemap-articles.xml"):
        chunks.append(f"### {BASE}{path}\n```")
        chunks.append(run(["curl", "-sS", "-o", "/dev/null", "-m", "20", "-D", "-", "-A", UA,
                           "-w", "code=%{http_code} time=%{time_total}s size=%{size_download} "
                                "ip=%{remote_ip} http=%{http_version} redirects=%{num_redirects}",
                           BASE + path]))
        chunks.append("```")

    chunks.append(section("HTTP-Probe mit Browser-User-Agent (Vergleich)"))
    for path in ("/", "/robots.txt"):
        chunks.append(f"### {BASE}{path}\n```")
        chunks.append(run(["curl", "-sS", "-o", "/dev/null", "-m", "20", "-D", "-", "-A", BROWSER_UA,
                           "-w", "code=%{http_code} time=%{time_total}s size=%{size_download}",
                           BASE + path]))
        chunks.append("```")

    chunks.append(section("Startseiten-Body: erste Zeilen (Challenge/Blockseite erkennen)"))
    chunks.append("```")
    chunks.append(run(["curl", "-sS", "-m", "20", "-A", UA, BASE + "/"]))
    chunks[-1] = chunks[-1][:4000]
    chunks.append("```")

    chunks.append(section("Crawl-Lauf (Parameter identisch zum fehlenden Schritt)"))
    tmp = Path(os.environ.get("RUNNER_TEMP", "/tmp"))
    log_path = tmp / "seo-spider.log"
    json_path = tmp / "seo-spider.json"
    cmd = [sys.executable, "-u", "scripts/seo_spider.py", "--url", BASE + "/",
           "--max-pages", str(max_pages), "--delay", "0.5", "--timeout", "10",
           "--time-limit", "900", "--json", str(json_path),
           "--csv", str(tmp / "seo-spider.csv"), "--links-csv", str(tmp / "seo-spider-links.csv"),
           "--fail-on-errors"]
    start = time.monotonic()
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=1100, cwd=str(ROOT))
        stdout, stderr, code = proc.stdout or "", proc.stderr or "", proc.returncode
    except Exception as exc:  # noqa: BLE001
        stdout, stderr, code = "", f"{type(exc).__name__}: {exc}", -1
    elapsed = time.monotonic() - start
    log_path.write_text(stdout + "\n--STDERR--\n" + stderr, encoding="utf-8")
    chunks.append(f"exit_code={code} · dauer={elapsed:.1f}s")
    chunks.append("```text\nSTDOUT (Kopf)\n" + stdout[:3000])
    chunks.append("\nSTDOUT (Ende)\n" + stdout[-5000:])
    chunks.append("\nSTDERR (voll)\n" + (stderr[:6000] or "(leer)"))
    chunks.append("```")

    chunks.append(section("JSON-Analyse"))
    if not json_path.exists():
        chunks.append("KEIN JSON erzeugt — Crawl ist vor der Berichtsschreibung abgebrochen.")
    else:
        data = json.loads(json_path.read_text(encoding="utf-8"))
        pages = data.get("pages", [])
        scalar_keys = ("limit_reached", "timed_out", "stopped", "robots_checked", "sitemaps_found",
                       "sitemap_unseen_urls", "external_checked", "external_unchecked", "max_pages",
                       "max_depth", "max_seconds", "delay", "timeout", "start_url", "generated_at")
        chunks.append("```json\n" + json.dumps({k: data[k] for k in scalar_keys if k in data},
                                               ensure_ascii=False, indent=2) + "\n```")
        chunks.append(f"seiten={len(pages)}")
        chunks.append("status=" + json.dumps(
            collections.Counter(str(p.get("status")) for p in pages).most_common(20)))
        errs = [p for p in pages if p.get("status") == "ERROR"
                or (isinstance(p.get("status"), int) and p["status"] >= 400)]
        chunks.append(f"fehlerzeilen={len(errs)}")
        chunks.append("```text")
        for row in errs[:40]:
            chunks.append(f"ERR status={row.get('status')} origin={row.get('depth_origin')} "
                          f"depth={row.get('depth')} err={row.get('error')} url={row.get('url')}")
        chunks.append("```")
        issue_counts: collections.Counter = collections.Counter()
        for p in pages:
            for issue in p.get("issues") or []:
                issue_counts[str(issue)] += 1
        chunks.append("befunde=" + json.dumps(issue_counts.most_common(30), ensure_ascii=False))
        chunks.append("seite-keys=" + json.dumps(sorted(pages[0].keys()) if pages else []))

    report_path.write_text("\n".join(chunks), encoding="utf-8")
    print(f"Diagnose geschrieben: {report_path} ({report_path.stat().st_size} Bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
