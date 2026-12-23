#!/usr/bin/env python3
"""Final acceptance, before quota accounting.

Premium-Fix 11.09.2026 (#258): Wenn der Tag nach den finalen Gates noch unter
Minimum liegt, versucht die Endabnahme zuerst weitere Re-Queue-Artikel und dann
den Reserve-Pool jeweils einzeln durch die echten Publish-Gates zu bekommen.
Der frühere On-demand-Reserve-Finish (lange KI-/Heiler-Kette) ist in dieser
letzten Brandschutzlinie standardmäßig deaktiviert: Die Endkontrolle muss
schnell, deterministisch und persistierbar bleiben.

Premium-Fix 15.09.2026 (#287): Gate-Verwurf im Deploy darf das Tagesmindestziel
nicht ungefüllt lassen. `refill_to_min()` ist die gemeinsame Brandschutzlinie
für Engine-Endabnahme, Kadenz-Backstop UND Deploy – nach jedem Verlust (discard
oder Hold) füllt sie Re-Queue und Reserve bis zum LIVE-Mindestziel nach.
Ohne diesen Schritt blieb am 14.09. nach dem Verwurf des Tages-Artikels nur
noch 1 LIVE-Post stehen, bis der nächtliche Backstop griff – der öffentliche
Nachweis meldete das Defizit zu Recht.

Premium-Fix 02.10.2026 (WF-A535 #529): Die Endabnahme stirbt nicht mehr
stumm. `heal_shortcode_damage()` heilt die deterministische Shortcode-
Schadensklasse vor dem Build (alle Aufrufer), `build_site()` diagnostiziert
einen toten Hugo-Build strukturiert statt mit rohem Traceback, und die
Exit-Codes sind ein Vertrag: 0 = ok · 1 = Tagesdefizit (ehrlich rot) ·
3 = Release-Crash (fail-closed, diagnostiziert). Am 02.10.2026 ließ genau
ein Markdown-Link in einem rechner-Shortcode-Parameter die Engine-Läufe
19:15 und 21:26 am ERSTEN Build der Endabnahme sterben – im 21:26-Lauf
bei gefülltem, zertifiziertem Reserve-Pool (6/6), dessen Refill nie lief.
"""
import argparse
import datetime as dt
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# ================= WF-A535 (#529): Endabnahme bleibt diagnostizierbar =====
# 02.10.2026: Die Content-Engine-Läufe 19:15 und 21:26 (WF-A535 #529)
# endeten an derselben Stelle rot („Do not report a quota deficit as
# success“) – ohne dass ein Defizit die Ursache war. Der ERSTE Hugo-Build
# der Endabnahme starb an
# `typ="[notgroschen](../../posts/…)"` (Markdown-Link im rechner-Shortcode-
# Parameter, Commit c181d75): publication_release endete in einem rohen
# CalledProcessError-Traceback, der Reserve-Refill lief nie (im 21:26-Lauf
# trotz 6/6 zertifizierter Reserve-Kandidaten), und das Fehler-Ticket riet
# zu API-Keys/GitHub-Status statt zur echten Ursache.
# Der Schreiber ist seit WF-1F8C (#522) shortcode-blind. Diese Schicht
# macht die Endabnahme selbst immun und benennbar:
#   1. heal_shortcode_damage(): deterministische Heilung VOR dem Build –
#      eine Quelle, alle Aufrufer (Engine, Kadenz-Backstop, Deploy-Refill).
#   2. build_site(): Hugo-Build mit strukturierter Diagnose statt
#      Traceback – die Ursache steht namentlich im Schritt-Log.
#   3. Exit-Codes als Vertrag: 0 = ok · 1 = Tagesdefizit (ehrlich rot,
#      unverändert) · 3 = Release-Crash (fail-closed, diagnostiziert).

EXIT_DEFIZIT = 1
EXIT_CRASH = 3


class ReleaseBuildCrash(Exception):
    """Hugo-Build oder Gate-Werkzeug versagt – Endabnahme stoppt fail-closed."""


def run(*args):
    subprocess.run(args, cwd=ROOT, check=True, timeout=240)


def heal_shortcode_damage(runner=None) -> bool:
    """Heilt die deterministische Shortcode-Schadensklasse vor dem Build.

    Führt die Shortcode-Wache (WF-1F8C #522) best-effort aus: Ein Markdown-
    Link in einem Shortcode-Parameter tötet den Hugo-Build blog-weit –
    genau die Klasse, die am 02.10.2026 alle drei Engine-Läufe (WF-A535
    #529) rote laufen ließ, obwohl der Reserve-Pool 6/6 Kandidaten hatte.
    Die Wache ist idempotent; ihr Scheitern blockiert die Endabnahme nicht
    (nur Warnung) – der Build selbst bleibt die harte Instanz.
    """
    if runner is None:
        def runner(cmd):
            return subprocess.run(cmd, cwd=ROOT, timeout=120)
    try:
        proc = runner([sys.executable, str(ROOT / 'scripts' / 'shortcode_guard.py'), '--fix'])
    except Exception as exc:  # noqa: BLE001 – Heilung darf die Abnahme nie blockieren
        print(f"⚠ Shortcode-Wache vor der Endabnahme nicht ausführbar: {exc}")
        return False
    if getattr(proc, 'returncode', 1) != 0:
        print(f"⚠ Shortcode-Wache vor der Endabnahme: Exit {getattr(proc, 'returncode', '?')} – "
              "der Hugo-Build entscheidet (fail-closed).")
        return False
    return True


def diagnose_hugo_failure(log: str) -> list[str]:
    """Extrahiert die Fehler-Zeilen aus dem Hugo-Log (max. 10, gekürzt)."""
    funde = []
    for line in (log or '').splitlines():
        s = line.strip()
        if not s:
            continue
        if s.lower().startswith('error'):
            funde.append(s[:300])
        if len(funde) >= 10:
            break
    return funde


def _report_build_crash(errors: list[str], log_tail: list[str]) -> None:
    print()
    print("🛑 PUBLICATION-RELEASE: Hugo-Build GESCHEITERT – Endabnahme stoppt fail-closed.")
    print("    Keine Veröffentlichung aus einem kaputten Build; nichts wurde verworfen;")
    print(f"    Exit {EXIT_CRASH} = Release-Crash, ausdrücklich KEIN Tagesdefizit.")
    if errors:
        print("    Hugo-Fehler (Auszug):")
        for e in errors:
            print(f"      {e}")
    if log_tail:
        print("    Log-Ende:")
        for line in log_tail:
            print(f"      {line}")
    print("    Bekannte Ursache dieser Klasse (WF-A535, 02.10.2026): Markdown-Link im")
    print("    Shortcode-Parameter → „rechner: unbekannter typ …“. Diagnose + Heilung:")
    print("      python3 scripts/shortcode_guard.py            # Funde zeigen")
    print("      python3 scripts/shortcode_guard.py --fix      # deterministisch entlinken")
    print("    (Die Wache lief bereits VOR dem Build – bleibt er rot, liegt eine andere")
    print("    Build-Ursache vor: Layout, Frontmatter, Theme, Shortcode-Werte.)")
    try:
        from audit_log import log_event
        log_event(module="publication_release", action="build_error",
                  input={"cmd": "hugo --minify"},
                  output={"errors": errors}, status="fail_closed")
    except Exception:  # noqa: BLE001 – Diagnose darf nie am Audit scheitern
        pass


def build_site(runner=None) -> None:
    """Hugo-Produktionsbuild – bei Versagen Diagnose statt rohem Traceback."""
    if runner is None:
        def runner(cmd):
            return subprocess.run(cmd, cwd=ROOT, capture_output=True,
                                  text=True, timeout=240)
    try:
        proc = runner(['hugo', '--minify', '--cleanDestinationDir'])
    except (OSError, subprocess.TimeoutExpired) as exc:
        _report_build_crash([f"hugo nicht ausführbar: {exc}"], [])
        raise ReleaseBuildCrash("hugo nicht ausführbar") from exc
    if proc.returncode != 0:
        stderr = getattr(proc, 'stderr', '') or ''
        stdout = getattr(proc, 'stdout', '') or ''
        log = stderr + '\n' + stdout
        _report_build_crash(diagnose_hugo_failure(log), log.splitlines()[-25:])
        raise ReleaseBuildCrash(f"hugo --minify: Exit {proc.returncode}")
    if getattr(proc, 'stdout', ''):
        print(proc.stdout.rstrip())


def _report_tool_crash(exc: subprocess.CalledProcessError) -> None:
    cmd = ' '.join(map(str, exc.cmd)) if exc.cmd else '<unbekannt>'
    print()
    print("🛑 PUBLICATION-RELEASE: Werkzeugaufruf gescheitert – Endabnahme stoppt fail-closed.")
    print(f"    Befehl: {cmd}  ·  Exit-Code: {exc.returncode}")
    print(f"    Das ist KEIN Tagesdefizit (Exit {EXIT_DEFIZIT}): Die Veröffentlichungskette")
    print("    selbst ist blockiert; der Reserve-Refill lief nicht.")
    if exc.cmd and 'hugo' in exc.cmd:
        print("    Bekannte Build-Killer-Klasse (WF-A535 #529): python3 scripts/shortcode_guard.py --fix")
    print("    Details stehen in der Ausgabe des Werkzeugs oben im Schritt-Log.")
    try:
        from audit_log import log_event
        log_event(module="publication_release", action="tool_error",
                  input={"cmd": exc.cmd or []},
                  output={"returncode": exc.returncode}, status="fail_closed")
    except Exception:  # noqa: BLE001 – Diagnose darf nie am Audit scheitern
        pass


def finish_reserve_if_needed() -> bool:
    """Optionaler, bewusst deaktivierter Reserve-Finish-Pass.

    Premium-Fix 11.09.2026 (#258): Die finale Kadenz-Endkontrolle ist die
    letzte, deterministische Brandschutzlinie des Tages. Dort darf kein
    langer KI-/Heiler-Marathon mehr starten: genau dieser On-demand-Finish
    konnte die Endabnahme so lange blockieren, dass trotz vorhandener
    Kandidaten kein zweiter LIVE-Post persistiert wurde.

    Die Reserve wird weiterhin in `content-reserve.yml` veredelt und
    zertifiziert. In der Endkontrolle veröffentlichen wir nur noch bereits
    vorhandene Kandidaten, die die echten Publish-Gates sofort bestehen.
    Wer den alten Notfall-Finish gezielt testen will, kann ihn explizit mit
    `ENABLE_ON_DEMAND_RESERVE_FINISH=1` aktivieren. Default: aus.
    Die Kadenz-Endkontrolle aktiviert ihn per Env (#1279) – dann gezielt
    nur für die Defizit-Anzahl Kandidaten, danach gelten unverändert die
    harten Gates (kein Marathon, kein Gate-Verzicht).
    """
    if os.environ.get("ENABLE_ON_DEMAND_RESERVE_FINISH") != "1":
        print("Reserve-Finish on demand: übersprungen (deterministische Endkontrolle; "
              "Reserve-Veredelung läuft separat in content-reserve.yml).")
        return False

    import cadence_guard as cg
    import reserve_pool

    today = dt.datetime.now(dt.timezone.utc).date()
    if today.weekday() not in cg.PUBLICATION_DAYS:
        return False
    minimum, _ = cg.effective_limits()
    live = len(cg.published_on(cg.load_posts(), today))
    pool = reserve_pool.reserve_drafts()
    if live >= minimum or not pool:
        return False
    try:
        import reserve_finisher
        # #1279: Gezielt statt Marathon – nur so viele Kandidaten veredeln,
        # wie das Tagesdefizit braucht (die Endkontrolle bleibt zeitlich
        # begrenzt; der volle Ziel-Finish läuft separat in content-reserve).
        ziel_offen = max(1, minimum - live)
        print(f"Reserve-Finish on demand: LIVE {live}/{minimum}, "
              f"Pool {len(pool)} – explizit aktiviert, gezielt auf "
              f"{ziel_offen} Kandidat(en).")
        rc = reserve_finisher.finish(max_candidates=ziel_offen)
        if rc != 0:
            print(f"⚠ Reserve-Finish on demand unvollständig (rc={rc}) – "
                  "trotzdem weiter mit harter Reserve-Prüfung.")
        return True
    except Exception as exc:  # noqa: BLE001 – finale Gates bleiben robust
        print(f"⚠ Reserve-Finish on demand fehlgeschlagen: {exc}")
        return False


def preheal_candidate(index: Path) -> list[str]:
    """Deterministische Source-Heilung, bevor ein Kandidat im Dry-Run-Gate steht.

    `accept_candidate()` prüft Re-Queue/Reserve-Posts absichtlich mit
    `publish_gate` im STRICT+DRY-RUN-Modus. Dry-Run darf aber nicht schreiben;
    deshalb bekämen verlustfrei heilbare R5-Absatz-Hartfälle nie die Chance auf
    Annahme und blieben als Hold liegen (Issue #286). Der Aufrufer hält bereits
    einen bytegenauen Snapshot und stellt bei Ablehnung zurück – daher ist diese
    Vorheilung sicher: angenommen = verbesserter Text bleibt, abgelehnt =
    Originalbytes kommen zurück.
    """
    changes: list[str] = []
    original_bytes = index.read_bytes() if index.is_file() else b""
    try:
        import r5_absatz_splitter as r5
        text = original_bytes.decode('utf-8')
        if r5.hard_r5_findings(text, f"content/posts/{index.parent.name}/index.md"):
            new_text, splits, warnings = r5.heal_text(text)
            if splits and new_text != text:
                index.write_text(new_text, encoding='utf-8')
                # SCHREIBER-TOR (29.10.2026, WF-D4E0/#884): Die Vorheilung
                # ist der EINZIGE Schreiber der Zertifizierung, der bisher
                # ohne Vertrag schrieb. Realer Schaden am 28.10.2026: Der
                # R5-Split führte „23. Dezember“ → „23 Dezember“ (R13, hartes
                # Publish-Kriterium). Das Gate lehnte den Kandidaten deshalb
                # korrekt ab, `certify_one` stellte die Originalbytes zurück –
                # der Fund war damit UNSICHTBAR und die Nacht darauf exakt
                # derselbe. Ein Schreiber ohne Tor ist ein Blocker-Produzent
                # (Kopf von `publikations_vertrag`), also bekommt er hier
                # dasselbe Tor wie die Heiler-Kette: Führt die Vorheilung
                # einen neuen harten Fund ein, wird sie bytegenau verworfen
                # und das Gate misst das Original.
                verstoesse: list[str] = []
                try:
                    import publikations_vertrag as pv
                    verstoesse = pv.pruefe(index.parent.name, text, new_text)
                    kurz = pv.verstoesse_kurz(verstoesse) if verstoesse else ""
                except Exception as exc:  # noqa: BLE001 – fail-closed (V3)
                    verstoesse = [f"Publikations-Vertrag nicht prüfbar: {exc}"]
                    kurz = verstoesse[0]
                if verstoesse:
                    index.write_bytes(original_bytes)
                    changes.append(
                        f"R5-Vorheilung verworfen ({splits} Split(s)): {kurz}")
                    print(f"  🛡 {index.parent.name}: R5-Vorheilung "
                          f"verworfen – {kurz}")
                else:
                    changes.append(f"R5-ABSATZ-HART: {splits} Absatz-Split(s)")
            for warning in warnings[:3]:
                print(f"  ⚠ {index.parent.name}: R5-Vorheilung: {warning}")
    except Exception as exc:  # noqa: BLE001 – echte Gate-Prüfung entscheidet danach
        print(f"  ⚠ {index.parent.name}: R5-Vorheilung nicht verfügbar: {exc}")
        if original_bytes:
            index.write_bytes(original_bytes)
    return changes


def accept_candidate(index):
    """Candidate is temporarily live. Caller MUST restore draft on rejection/error.

    Uses exactly the production publish gate including rendered affiliate proof.
    Quality scores must meet the documented publish threshold, not merely avoid review.
    """
    prehealed = preheal_candidate(index)
    if prehealed:
        print(f"Reserve/Re-Queue vorgeheilt: {index.parent.name}: "
              + "; ".join(prehealed))
    import publish_gate as gate
    import quality_score as qs
    result = qs.score_article(str(index))
    if result.get("measurement_errors"):
        raise ReleaseBuildCrash(f"Qualitätsmessung ausgefallen: {result['measurement_errors']}")
    if result['score'] < qs.THRESHOLD_PUBLISH:
        print(f"Reserve nicht bereit: {index.parent.name}: {result}")
        return False
    run('hugo', '--minify', '--cleanDestinationDir')
    old_candidates, old_dry, old_strict = gate.todays_live_candidates, gate.DRY_RUN, gate.STRICT
    try:
        gate.todays_live_candidates = lambda: [index.parent.name]
        gate.DRY_RUN, gate.STRICT = True, True
        return gate.main() == 0
    finally:
        gate.todays_live_candidates = old_candidates
        gate.DRY_RUN, gate.STRICT = old_dry, old_strict



def promote_requeue_to_min(posts_dir=None, validator=None) -> list[str]:
    """Validiert wartende Re-Queue-Artikel einzeln und füllt nur bis Minimum.

    Warum zusätzlich zu `cadence_guard --fix`? Das Kadenz-Gate kann vor der
    finalen Endabnahme mehrere wartende Artikel live setzen. Fällt einer davon
    später am harten Publish-Gate wieder heraus, blieb der Tag bisher unter
    Minimum, obwohl weitere wartende, potenziell bessere Artikel vorhanden
    waren. Diese Funktion ist der deterministische zweite Griff: Kandidat
    temporär freigeben, echte Gates ausführen, bei Ablehnung bytegenau
    zurückstellen und den nächsten Kandidaten versuchen.

    F4-Skip (WF-3CAD, 21.12.2026 – Nachlauf zu #1279): Kandidaten mit
    offenen Fachbefunden überspringt auch dieser zweite Griff namentlich,
    statt jeden einzeln mit Vorheilung, Qualitätsmessung, Hugo-Build und
    STRICT-Gate zu verbrennen. Am 21.12.2026 traf das alle 12 wartenden
    Re-Queue-Posts (594 offene Befunde blogweit) – die blinde Kadenz-
    Förderung (`cadence_guard.requeue_to_capacity`) übersprang sie seit
    #1279 bereits, die Endabnahme versuchte sie trotzdem. Überspringen
    heißt nicht freigeben: Das Publish-Gate bleibt die harte Instanz für
    jeden Kandidaten, der hier nicht übersprungen wird; ein übersprungener
    Post bleibt bytegenau wartend, bis Recherche UND Befundbearbeitung
    ihn reif machen. Ledger nicht ladbar → None = kein Skip (wie in
    `cadence_guard.offene_befund_slugs`).
    """
    import cadence_guard as cg
    import park_state
    from publikations_weiterleitung import weiterleitungsquellen

    posts_dir = posts_dir or ROOT / 'content' / 'posts'
    redirect_sources = weiterleitungsquellen(posts_dir)
    today = dt.datetime.now(dt.timezone.utc).date()
    if today.weekday() not in cg.PUBLICATION_DAYS:
        print("Re-Queue-Fallback: kein Publikationstag – übersprungen.")
        return []
    minimum, _ = cg.effective_limits()
    validator = validator or accept_candidate
    # F4-SSOT einmal je Griff lesen (None = unbekannt → kein Skip, s. o.).
    offene_befunde = cg.offene_befund_slugs()
    published: list[str] = []

    def _load():
        return cg.load_posts(str(posts_dir))

    while len(cg.published_on(_load(), today)) < minimum:
        all_waiting = [p for p in _load() if p['draft'] and p['wait']]
        blocked = sorted({p['slug'] for p in all_waiting
                          if p['slug'] in redirect_sources})
        if blocked:
            print("  ⛔ Re-Queue-Fallback zurückgestellt "
                  "(Weiterleitungsquelle): " + ", ".join(blocked))
        held = sorted({p['slug'] for p in all_waiting if p.get('reserve_hold')})
        if held:
            print("  ⛔ Re-Queue-Fallback zurückgestellt "
                  "(Reserve-Sperre): " + ", ".join(held))
        befund_blocked = sorted(
            {p['slug'] for p in all_waiting
             if offene_befunde is not None and p['slug'] in offene_befunde})
        if befund_blocked:
            print("  ⛔ Re-Queue-Fallback zurückgestellt "
                  "(offene Fachbefunde): " + ", ".join(befund_blocked))
        waiting = [p for p in all_waiting
                   if p['slug'] not in redirect_sources
                   and not p.get('reserve_hold')
                   and (offene_befunde is None
                        or p['slug'] not in offene_befunde)]
        waiting.sort(key=lambda p: (p['date_raw'], p['slug']))
        if not waiting:
            break
        progressed = False
        for post in waiting:
            if len(cg.published_on(_load(), today)) >= minimum:
                break
            index = Path(post['path'])
            original = index.read_text(encoding='utf-8')
            if park_state.reserve_hold(original):
                print(f"  ⛔ Re-Queue-Fallback zurückgestellt (Reserve-Sperre): {post['slug']}")
                continue
            accepted = False
            try:
                iso = cg.now_utc_iso()
                if iso[:10] != today.isoformat():
                    print("Re-Queue-Fallback: Mitternachtsgrenze erreicht – Abbruch ohne Backdate.")
                    return published
                text = re.sub(r"(?m)^date:\s*.*$", f"date: {iso}", original, count=1)
                index.write_text(text, encoding='utf-8')
                released = park_state.release(str(index), do_fix=True)
                accepted = released and bool(validator(index))
            finally:
                if not accepted:
                    index.write_text(original, encoding='utf-8')
            if accepted:
                published.append(index.parent.name)
                progressed = True
                print(f"  ♻️  Re-Queue-Fallback live geschaltet: {index.parent.name}")
            else:
                print(f"  Re-Queue-Fallback abgelehnt, bleibt wartend: {index.parent.name}")
        if not progressed:
            break
    if published:
        print(f"Re-Queue-Fallback: {len(published)} Artikel veröffentlicht – "
              f"jetzt {len(cg.published_on(_load(), today))}/{minimum} live.")
    return published


def live_count_today(posts_dir=None) -> tuple[int, int, dt.date]:
    """(live, minimum, today_utc) – Single Source für Defizit-Erkennung."""
    import cadence_guard as cg
    posts_dir = posts_dir or ROOT / 'content' / 'posts'
    today = dt.datetime.now(dt.timezone.utc).date()
    minimum, _ = cg.effective_limits()
    live = len(cg.published_on(cg.load_posts(str(posts_dir)), today))
    return live, minimum, today


def refill_to_min(posts_dir=None, validator=None, *, finalize: bool = True) -> list[str]:
    """Deterministische Quote-Nachfüllung nach Gate-Verlust (#287).

    Reihenfolge (bewusst, ohne KI):
      1. Re-Queue-Fallback (bereits redaktionell akzeptierte Wartende)
      2. optionaler On-demand-Finish (Default: aus)
      3. Reserve-Pool bis LIVE-Mindestziel

    Wenn `finalize` und Artikel nachgefüllt wurden: Draft-Links heilen und
    Hugo + Publish-Gate erneut laufen lassen, damit der nachgefüllte Stand
    denselben Vertrag erfüllt wie ein normaler Publish.
    """
    import cadence_guard as cg
    import reserve_pool

    # Doppelmodul-Schutz (Dauerheilung #740): Der Validator kommt IMMER aus
    # diesem Prozess. Früher wurde `validator=None` durchgereicht, und
    # `reserve_pool.publish_to_min` importierte dann `publication_release`
    # by name – in `__main__`-Ausführung (Deploy, Engine) eine ZWEITE
    # Modulinstanz mit eigener ReleaseBuildCrash-Klasse, deren Crash dem
    # except-Haken in main() entkam (roher Traceback, Exit 1 statt Exit 3).
    # Merken, BEVOR der Default aufgelöst wird: Nur dieser Standardpfad
    # misst mit der Messkette (Vorflug unten). Wird die Reihenfolge
    # getauscht, ist der Vorflug toter Code – genau das ist beim
    # Schreiben dieser Heilung passiert und nur aufgefallen, weil der
    # Test zusätzlich prüft, dass VOR dem Abbruch nichts gemessen wurde.
    eigener_messpfad = validator is None
    validator = validator or accept_candidate

    posts_dir = posts_dir or ROOT / 'content' / 'posts'
    live, minimum, today = live_count_today(posts_dir)
    if today.weekday() not in cg.PUBLICATION_DAYS:
        print(f"Quote-Nachfüllung: kein Publikationstag ({cg.DAYS_DE[today.weekday()]})"
              " – übersprungen.")
        return []
    if live >= minimum:
        print(f"Quote-Nachfüllung: LIVE {live}/{minimum} bereits erfüllt – nichts zu tun.")
        return []

    # VORFLUG DER MESSKETTE (Dauerheilung #740 Teil 2, Vertrag C38):
    # Ab hier wird JEDER Kandidat gemessen (accept_candidate → quality_score
    # → spellcheck → hunspell). Am 14.10.2026 fehlte hunspell im deploy-Job;
    # der Befund kam erst beim ersten Kandidaten – nach Vorheilung und
    # Hugo-Build, als roher Traceback, ohne zu sagen, was zu tun ist.
    # Jetzt fragt der Refill VORHER und benennt Werkzeug und Heilungsweg in
    # einem Satz. Die Regel bleibt C33: Keine Annahme ohne messbare
    # Qualität – deshalb ein Release-Crash (Exit 3), kein stilles Weiter.
    # Nur auf dem ECHTEN Messpfad: Wer einen eigenen Validator mitbringt
    # (Tests, Selbsttests, Trockenläufe), misst nicht mit der Messkette und
    # braucht sie folglich auch nicht.
    if eigener_messpfad:
        try:
            import measurement_chain
            measurement_chain.require("Quote-Nachfüllung (Re-Queue + Reserve)")
        except ImportError:
            pass  # Die Messung selbst meldet den Ausfall weiterhin (C33).
        except Exception as exc:  # noqa: BLE001 – MesskettenFehler & Co.
            raise ReleaseBuildCrash(str(exc)) from exc

    print(f"🛟 Quote-Nachfüllung (#287): LIVE {live}/{minimum} – "
          "Re-Queue, dann Reserve.")
    published = list(promote_requeue_to_min(posts_dir=posts_dir, validator=validator))
    finish_reserve_if_needed()
    published.extend(reserve_pool.publish_to_min(posts_dir=posts_dir, validator=validator))

    live_after, _, _ = live_count_today(posts_dir)
    print(f"Quote-Nachfüllung: {len(published)} Artikel nachgeschoben – "
          f"jetzt {live_after}/{minimum} live.")

    if finalize and published:
        # Nachgefüllte Artikel sind bereits einzeln durch accept_candidate
        # (STRICT dry-run) gelaufen. Draft-Links + erneuter Hugo/Gate-Lauf
        # sichern den Gesamtstand ab, den Deploy und Engine committen.
        try:
            run(sys.executable, 'scripts/draft_link_healer.py', '--fix')
        except Exception as exc:  # noqa: BLE001 – Nachfüllung bleibt trotzdem stehen
            print(f"⚠ Draft-Link-Heiler nach Nachfüllung: {exc}")
        try:
            run(sys.executable, 'scripts/abgeleitete_register.py', '--fix')
        except Exception as exc:  # noqa: BLE001 – Ableitung blockiert Live-Gang nicht (C34)
            print(f"⚠ Abgeleitete Register nach Nachfüllung: {exc}")
        try:
            run('hugo', '--minify', '--cleanDestinationDir')
            run(sys.executable, 'scripts/publish_gate.py')
        except Exception as exc:  # noqa: BLE001
            print(f"⚠ Finalize nach Nachfüllung: {exc}")
    return published


# =========================================================================
# WF-54C4 #610 (07.10.2026): Nachschub ist Material, kein Rückläufer.
# =========================================================================
# Befund aus dem Vorfall vom 05.10.2026 (Issue #610): Der Tag stand nach dem
# letzten Gate auf 1/2. Der nachgeschobene Reserve-Artikel war um 22:41 von
# `publish_gate` zurückgestuft worden – und wurde in derselben Nacht vom
# Reserve-Janitor als „Rückläufer“ (reserve_published + draft: true)
# vernichtet, obwohl er nie öffentlich war. Der Tag verlor damit nicht nur
# eine Auslieferung, sondern auch den Text, der den nächsten Tag hätte
# tragen können.
#
# Zwei Hebel machen das dauerhaft unmöglich:
#   1. `sichere_verworfene_nachschuebe()`: Ein zurückgestufter Nachschub
#      kehrt sofort als Material in den Vorrat zurück (ohne LIVE-Nachweis;
#      mit Zwilling bleibt er Rückläufer – Sichtung, nicht Vorrat).
#   2. `refill_until_min()`: begrenzte Konvergenz. Fällt ein Nachschub am
#      eigenen Abschluss-Gate erneut durch, greift die nächste Runde den
#      nächsten Kandidaten – die Endabnahme endet nie unter dem Mindestziel,
#      solange Material da ist (statt wie am 05.10. einfach aufzuhören).


def sichere_verworfene_nachschuebe(posts_dir=None,
                                   history_path=None) -> list[str]:
    """Zurückgestuften Nachschub in den Vorrat zurückholen (#610).

    Nur `reserve_published`-Entwürfe ohne LIVE-Zwilling: Wer öffentlich lebt,
    bleibt Rückläufer und geht in die Sichtung. Jede Rettung wird laut
    gemeldet – Stilles Retten wäre von stillem Verlust nicht unterscheidbar.
    """
    import cadence_guard as cg
    import reserve_pool as rp
    posts_dir = Path(posts_dir or ROOT / 'content' / 'posts')
    gerettet: list[str] = []
    for post in cg.load_posts(str(posts_dir)):
        if not post.get('draft'):
            continue
        index = Path(post['path'])
        try:
            text = index.read_text(encoding='utf-8')
        except OSError:
            continue
        if not rp.RE_RESERVE_PUBLISHED.search(text):
            continue
        grund = str(post.get('grund') or 'spätes Gate nach Nachschub')
        ok, meldung = rp.zurueck_in_den_pool(index, grund, posts_dir=posts_dir,
                                             history_path=history_path)
        if ok:
            gerettet.append(index.parent.name)
            print(f"  ♻️  {meldung} – Material erhalten statt Rückläufer-Verlust")
        else:
            print(f"  ℹ {index.parent.name}: {meldung}")
    return gerettet


def refill_until_min(posts_dir=None, validator=None, *, runden: int = 3,
                     finalize: bool = True,
                     history_path=None) -> list[str]:
    """Quote bis zum Mindestziel – konvergent, begrenzt, ohne Endlosschleife.

    Warum nicht wie bisher genau ein (doppelter) Durchgang? Der eigene
    Abschluss-Lauf (`publish_gate` im finalize) ist die letzte Instanz und
    darf einen frisch nachgeschobenen Artikel erneut zurückstufen. Am
    05.10.2026 blieb der Tag danach bei 1/2 stehen, obwohl der Vorrat noch
    Material hatte – die Endabnahme hatte schlicht keinen zweiten Griff mehr.
    Diese Funktion hat ihn: jede Runde räumt den verworfenen Nachschub zurück
    in den Vorrat und greift dann den nächsten Kandidaten.

    Abbruchbedingungen: Mindestziel erreicht, keine Runde mit Fortschritt
    (kein Nachschub und keine Rettung) oder `runden` erschöpft.
    """
    import cadence_guard as cg
    published: list[str] = []
    _live, _minimum, heute = live_count_today(posts_dir)
    if heute.weekday() not in cg.PUBLICATION_DAYS:
        return published          # Off-Day: keine Runde, die nichts tun darf
    for runde in range(1, max(1, runden) + 1):
        neu = list(refill_to_min(posts_dir=posts_dir, validator=validator,
                                 finalize=finalize))
        published.extend(neu)
        gerettet = sichere_verworfene_nachschuebe(posts_dir,
                                                  history_path=history_path)
        live, minimum, today = live_count_today(posts_dir)
        if today.weekday() not in cg.PUBLICATION_DAYS or live >= minimum:
            break
        if not neu and not gerettet:
            print(f"  ⚠ Nachfüll-Runde {runde}: kein Fortschritt – "
                  f"LIVE {live}/{minimum}, Material erschöpft (ehrliches Defizit).")
            break
        print(f"  ↻ Nachfüll-Runde {runde}: LIVE {live}/{minimum} – "
              "der nächste Kandidat bekommt seine Chance (#610).")
    return published


def hold_under_score_candidates() -> list[str]:
    """Parkt LIVE-Kandidaten unter dem Publish-Score, bevor das harte Gate läuft."""
    import publish_gate
    import quality_score as qs
    import park_state
    held = []
    for slug in publish_gate.todays_live_candidates():
        index = ROOT / 'content' / 'posts' / slug / 'index.md'
        if not index.exists():
            continue
        score = qs.score_article(str(index))
        if score['score'] < qs.THRESHOLD_PUBLISH:
            park_state.hold(
                str(index),
                f"quality-score: {score['score']} < {qs.THRESHOLD_PUBLISH}; "
                f"finale Freigabe fehlt",
            )
            held.append(slug)
            print(f"  ⏸ {slug}: Score {score['score']} < {qs.THRESHOLD_PUBLISH} → hold")
    return held


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        '--refill-only',
        action='store_true',
        help='Nur Quote nachfüllen (nach publish_gate im Deploy). Kein Vorab-Gate.',
    )
    ap.add_argument(
        '--selftest',
        action='store_true',
        help='Sabotage-Schutz: Refill-Vertrag ohne Netz/Hugo.',
    )
    args = ap.parse_args(argv)

    if args.selftest:
        return run_selftest()

    # WF-A535 (#529): Die deterministische Shortcode-Schadensklasse wird
    # VOR jedem Build der Endabnahme geheilt – eine Quelle, alle Aufrufer
    # (Engine, Kadenz-Backstop, Deploy-Refill). Best-Effort: Der Build
    # selbst bleibt die harte, fail-closed Instanz.
    heal_shortcode_damage()

    try:
        return _dispatch(args)
    except ReleaseBuildCrash as exc:
        # build_site() hat bereits strukturiert diagnostiziert; jeder andere
        # Crash-Pfad (Qualitätsmessung, Gate-Werkzeug) muss die Ursache hier
        # benennen – ein roter Schritt, der sie nicht nennt, erzieht zum
        # Wegsehen (WF-A535 #529, Bau-Unfall 02.10.2026).
        print()
        print(f"🛑 PUBLICATION-RELEASE: Release-Crash – Endabnahme stoppt "
              f"fail-closed (Exit {EXIT_CRASH}).")
        print(f"    Ursache: {exc}")
        print("    Das ist KEIN Tagesdefizit (Exit 1): Die Veröffentlichungskette")
        print("    selbst ist blockiert; der Reserve-Refill lief nicht.")
        return EXIT_CRASH
    except subprocess.CalledProcessError as exc:
        _report_tool_crash(exc)
        return EXIT_CRASH


def _dispatch(args) -> int:
    """Endabnahme ohne Crash-Behandlung – main() fängt strukturiert ab."""
    if args.refill_only:
        # Deploy-Pfad (#287): publish_gate hat gerade verworfen/gehalten.
        # Hier nur nachfüllen – Commit/Rebuild macht der Aufrufer.
        # WF-54C4 #610: begrenzte Konvergenz statt fester zwei Durchgänge –
        # ein Nachschub, den das eigene Abschluss-Gate erneut zurückstuft,
        # kehrt als Material zurück und die nächste Runde greift den
        # nächsten Kandidaten.
        published = list(refill_until_min(finalize=True))
        live, minimum, today = live_count_today()
        import cadence_guard as cg
        if today.weekday() not in cg.PUBLICATION_DAYS:
            return 0
        ok = live >= minimum
        print({
            'mode': 'refill-only',
            'day': str(today),
            'live': live,
            'minimum': minimum,
            'published': published,
            'ok': ok,
        })
        # Deploy soll Heilungen trotzdem committen dürfen – Defizit bleibt
        # über publication_check/Endkontrolle rot, blockiert den Build nicht
        # hart (sonst ginge auch der eine gute Artikel nicht live). Exit 0.
        return 0

    # Vollständige Endabnahme (Engine + Kadenz-Backstop).
    hold_under_score_candidates()
    build_site()
    run(sys.executable, 'scripts/publish_gate.py')
    # Nach Gate-Verlust sofort nachfüllen – nicht erst auf den nächsten Slot warten.
    refill_to_min(finalize=False)
    run(sys.executable, 'scripts/draft_link_healer.py', '--fix')
    build_site()
    run(sys.executable, 'scripts/publish_gate.py')
    # WF-54C4 #610: Das zweite Gate kann einen frischen Nachschub erneut
    # zurückstufen. Statt danach einfach zu enden (05.10.2026: 1/2), räumt
    # die Konvergenz den Nachschub zurück in den Vorrat und greift den
    # nächsten Kandidaten – begrenzt, nie endlos.
    refill_until_min(finalize=True)
    # #1236 / #1229: Abgeleitete Register (static/llms.txt,
    # data/fachpruefung_register.yaml) nach jeder Live-Freischaltung im selben
    # Lauf nachziehen, damit weder Deploy (Regel M9) noch Nachlauf-Wache auf
    # einen veralteten Spiegel laufen.
    try:
        run(sys.executable, 'scripts/abgeleitete_register.py', '--fix')
    except Exception as exc:  # noqa: BLE001 – C34: kein Geiselnehmen der Auslieferung
        print(f"⚠ Abgeleitete Register in Endabnahme: {exc}")

    import publication_check as receipt
    day = dt.datetime.now(dt.timezone.utc).date()
    if day.weekday() not in receipt.cg.PUBLICATION_DAYS:
        return 0
    result = receipt.check(day)
    print(result)
    # EXIT_DEFIZIT (1) = ehrliches Tagesdefizit – unveränderter Vertrag;
    # ein Release-Crash (Build/Gate) wird oben als EXIT_CRASH (3) gemeldet.
    return 0 if result['ok'] else EXIT_DEFIZIT


def run_selftest() -> int:
    """Leichte Vertrags-Tests ohne Hugo/Netz – schützt die Refill-API."""
    import tempfile
    import unittest.mock as mock

    errors: list[str] = []
    # ATTRAPPEN STATT MESSKETTE (Vertrag C38, #740 Teil 2):
    # Selbsttests laufen im Haus ohne äußere Abhängigkeiten – dieselbe
    # Regel, die die KI-Probe (#138) für Modell und Netz durchsetzt. Die
    # Fixtures unten arbeiten mit Attrappen-Validatoren; der Vorflug der
    # Messkette gilt dem PRODUKTIONSPFAD, nicht dieser Werkbank. Sonst
    # wäre der Selbsttest auf jedem Rechner ohne hunspell rot – und ein
    # Selbsttest, der an der Umgebung scheitert, erzieht zum Wegsehen.
    _vorflug_alt = os.environ.get("MESSKETTE_VORFLUG")
    os.environ["MESSKETTE_VORFLUG"] = "aus"
    try:
        return _run_selftest_inner(errors, tempfile, mock)
    finally:
        os.environ.pop("MESSKETTE_VORFLUG", None)
        if _vorflug_alt is not None:
            os.environ["MESSKETTE_VORFLUG"] = _vorflug_alt


def _run_selftest_inner(errors, tempfile, mock) -> int:
    with tempfile.TemporaryDirectory() as tmp:
        posts = Path(tmp) / 'content' / 'posts'
        posts.mkdir(parents=True)

        def _write(slug, *, draft=True, wait=False, reserve=False, day='2026-09-14'):
            p = posts / slug / 'index.md'
            p.parent.mkdir(parents=True, exist_ok=True)
            extra = ''
            if wait:
                extra += 'cadence_wait: true\ncadence_demoted: 2026-09-13T12:00:00Z\n'
            if reserve:
                extra += 'reserve: true\n'
            p.write_text(
                f"---\ntitle: T\ndate: {day}T12:00:00Z\n"
                f"draft: {str(draft).lower()}\n{extra}---\nBody\n",
                encoding='utf-8',
            )
            return p

        # 1) An einem Publikationstag mit 1 LIVE und Reserve → füllt auf 2.
        _write('live-a', draft=False)
        _write('reserve-b', draft=True, reserve=True)
        _write('reserve-c', draft=True, reserve=True)

        class FixedDate(dt.date):
            @classmethod
            def today(cls):
                return cls(2026, 9, 14)  # Montag

        class FixedDateTime(dt.datetime):
            @classmethod
            def now(cls, tz=None):
                return cls(2026, 9, 14, 15, 0, tzinfo=dt.timezone.utc)

        with mock.patch.object(dt, 'date', FixedDate), \
             mock.patch.object(dt, 'datetime', FixedDateTime), \
             mock.patch('cadence_guard.now_utc_iso',
                        lambda: '2026-09-14T15:00:00Z'), \
             mock.patch('reserve_pool.now_utc_iso',
                        lambda: '2026-09-14T15:00:00Z'), \
             mock.patch('reserve_pool.datetime.date', FixedDate):
            published = refill_to_min(
                posts_dir=posts,
                validator=lambda p: True,
                finalize=False,
            )
        if published != ['reserve-b']:
            # nur bis Minimum=2 → genau einer aus der Reserve
            if len(published) != 1 or not published[0].startswith('reserve-'):
                errors.append(f"Refill sollte 1 Reserve heben, war: {published}")
        live_text = (posts / 'reserve-b' / 'index.md').read_text(encoding='utf-8')
        if 'draft: false' not in live_text and published:
            # publish_one schreibt draft:false – wenn published leer, anderer Fehler
            other = (posts / published[0] / 'index.md').read_text(encoding='utf-8') \
                if published else ''
            if 'draft: false' not in other:
                errors.append("nachgefüllter Reserve-Artikel nicht live")

        # 2) Off-Day: keine Nachfüllung.
        _write('off-reserve', draft=True, reserve=True, day='2026-09-15')

        class Tuesday(dt.date):
            @classmethod
            def today(cls):
                return cls(2026, 9, 15)

        class TuesdayDT(dt.datetime):
            @classmethod
            def now(cls, tz=None):
                return cls(2026, 9, 15, 12, 0, tzinfo=dt.timezone.utc)

        before = (posts / 'off-reserve' / 'index.md').read_bytes()
        with mock.patch.object(dt, 'date', Tuesday), \
             mock.patch.object(dt, 'datetime', TuesdayDT), \
             mock.patch('reserve_pool.datetime.date', Tuesday):
            off = refill_to_min(posts_dir=posts, validator=lambda p: True, finalize=False)
        if off:
            errors.append(f"Off-Day darf nicht nachfüllen, tat: {off}")
        if (posts / 'off-reserve' / 'index.md').read_bytes() != before:
            errors.append("Off-Day hat Reserve-Datei verändert")

    # 3) WF-A535 (#529): Diagnose- und Heilungsvertrag der Endabnahme –
    #    offline, ohne Hugo, ohne Netz, ohne Repo-Schreibzugriff.
    real_hugo_log = (
        "Start building sites … \n"
        "hugo v0.164.0-… linux/amd64 \n"
        'ERROR rechner: unbekannter typ "[notgroschen](../../posts/2026-09-09-'
        'notgroschen-die-wahrheit-ueber-das-finanzielle-polster/)" '
        "(erlaubt: notgroschen, budget-503020, strom-abschlag, gas-abschlag, dsl-effektiv)\n"
        "Total in 1321 ms\n"
        "ERROR error building site: logged 1 error(s)\n"
    )
    funde = diagnose_hugo_failure(real_hugo_log)
    if not funde or 'unbekannter typ' not in funde[0]:
        errors.append(f"Diagnose findet den realen WF-A535-Hugo-Fehler nicht: {funde}")
    if diagnose_hugo_failure("Total in 42 ms\n"):
        errors.append("Diagnose meldet Fehler auf sauberem Build-Log")

    class _Rc0:
        returncode = 0

    class _Rc2:
        returncode = 2

    if not heal_shortcode_damage(runner=lambda cmd: _Rc0()):
        errors.append("Shortcode-Heilung meldet Erfolg falsch")
    if heal_shortcode_damage(runner=lambda cmd: _Rc2()):
        errors.append("Shortcode-Heilung meldet Wachen-Fehler als Erfolg")

    def _wirft(cmd):
        raise OSError("Wache nicht startbar")

    if heal_shortcode_damage(runner=_wirft):
        errors.append("Shortcode-Heilung wirft, statt nur zu warnen")

    class _ToterBuild:
        returncode = 1
        stdout = ""
        stderr = real_hugo_log

    import audit_log as _al
    with mock.patch.object(_al, 'log_event', lambda **kw: '/dev/null'):
        try:
            build_site(runner=lambda cmd: _ToterBuild())
            errors.append("build_site schluckt einen toten Hugo-Build")
        except ReleaseBuildCrash:
            pass  # Vertrag: Crash wird diagnostiziert UND weitergereicht

    # 4) Doppelmodul-Identität (Dauerheilung #740): Wenn die Refill-Kette
    #    `publication_release` by name importiert (so macht es
    #    `reserve_pool.publish_to_min` mit validator=None), muss im selben
    #    Prozess DIESELBE Crash-Klasse sichtbar sein. Sonst entkommt ein
    #    ReleaseBuildCrash aus dem Import-Pfad dem except-Haken in main()
    #    und tötet den Deploy-Schritt mit rohem Traceback (Exit 1 statt
    #    Exit 3) – genau der Befund #740 (eingefrorene Auslieferung).
    me = sys.modules[__name__]
    imported = sys.modules.get('publication_release')
    if imported is None or imported.ReleaseBuildCrash is not ReleaseBuildCrash:
        errors.append(
            "Doppelmodul: Der by-name-Import liefert nicht die "
            "ReleaseBuildCrash-Klasse dieses Prozesses (Befund #740)")

    # 5) Crash-Vertrag über den Import-Pfad (Dauerheilung #740): Ein
    #    ReleaseBuildCrash, der aus dem by-name-Import geworfen wird, muss
    #    denselben Vertrag erfüllen wie einer aus diesem Modul – main()
    #    liefert Exit 3 mit benannter Ursache, nie roher Traceback.
    if imported is not None:
        def _crash_import_pfad(args):
            raise imported.ReleaseBuildCrash(
                "Qualitätsmessung ausgefallen: {'spelling': "
                "\"[Errno 2] No such file or directory: 'hunspell'\"}")
        with mock.patch.object(me, 'heal_shortcode_damage', lambda: True), \
             mock.patch.object(me, '_dispatch', _crash_import_pfad):
            try:
                rc = main(['--refill-only'])
            except Exception as exc:  # noqa: BLE001 – Vertrag: kein Durchrutschen
                rc = f'unbehandelt: {type(exc).__qualname__}'
        if rc != EXIT_CRASH:
            errors.append(
                f"Import-Pfad-Crash entkommt dem except-Haken "
                f"(Befund #740): {rc}")

    # 6) Validator-Wiring (Dauerheilung #740): `refill_to_min` muss einen
    #    fehlenden Validator aus DIESEM Prozess auflösen – nicht aus einem
    #    by-name-Import von `reserve_pool` (der in `__main__`-Ausführung
    #    eine zweite Modulinstanz baut). Der Sentinel beweist, dass der
    #    lokale Validator die Kandidaten prüft. Eigene Temp-Daten: Die
    #    Fixtures oben liegen in einem bereits gelöschten Verzeichnis.
    class FixedDate6(dt.date):
        @classmethod
        def today(cls):
            return cls(2026, 9, 21)  # Montag

    class FixedDateTime6(dt.datetime):
        @classmethod
        def now(cls, tz=None):
            return cls(2026, 9, 21, 12, 0, tzinfo=dt.timezone.utc)

    _wire_calls = []

    def _sentinel_validator(index):
        _wire_calls.append(index.parent.name)
        return True

    with tempfile.TemporaryDirectory() as tmp6:
        posts6 = Path(tmp6) / 'content' / 'posts'
        posts6.mkdir(parents=True)

        def _write6(slug, titel):
            p = posts6 / slug / 'index.md'
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(
                f"---\ntitle: {titel}\ndate: 2026-09-21T12:00:00Z\n"
                "draft: true\nreserve: true\n---\nBody\n",
                encoding='utf-8',
            )
            return p

        # Unterschiedliche Themen: Die Themen-Sperre (DUBLETTEN-Sperre)
        # darf keinen Kandidaten vor dem Validator zurückstellen.
        _write6('w6-reserve-b', 'Klimaanlage leasen 2026')
        _write6('w6-reserve-c', 'Steuererklärung digital erledigen')

        try:
            with mock.patch.object(dt, 'date', FixedDate6), \
                 mock.patch.object(dt, 'datetime', FixedDateTime6), \
                 mock.patch('cadence_guard.now_utc_iso',
                            lambda: '2026-09-21T12:00:00Z'), \
                 mock.patch('reserve_pool.now_utc_iso',
                            lambda: '2026-09-21T12:00:00Z'), \
                 mock.patch('reserve_pool.datetime.date', FixedDate6), \
                 mock.patch.object(me, 'accept_candidate', _sentinel_validator):
                refill_to_min(posts_dir=posts6, validator=None, finalize=False)
        except Exception as exc:  # noqa: BLE001 – Vertrag: crashfrei bis zum Min.
            errors.append(
                f"Validator-Wiring (#740): Refill-Pfad crascht statt dem "
                f"lokalen Validator zu vertrauen ({type(exc).__name__})")
    if not _wire_calls:
        errors.append(
            "refill_to_min nutzt nicht den Validator dieses Prozesses "
            "(Doppelmodul-Risiko #740)")

    if errors:
        print("🛑 PUBLICATION-RELEASE-SELFTEST FEHLGESCHLAGEN:")
        for e in errors:
            print(f"   - {e}")
        return 2
    print("✅ publication_release-Selbsttest grün "
          "(Refill bis Minimum, Off-Day-Schutz, WF-A535-Diagnose, "
          "#740-Modul-Identität).")
    return 0


if __name__ == '__main__':
    # Doppelmodul-Schutz (Dauerheilung #740): Im Deploy läuft dieses Skript als
    # `python3 scripts/publication_release.py` → Modul `__main__`. Ruft die
    # Refill-Kette dann ein Gate-Tool `publication_release` by name (so macht
    # es `reserve_pool.publish_to_min` mit validator=None), würde Python ohne
    # diese Alias-Zeile eine ZWEITE Modulinstanz mit eigener
    # ReleaseBuildCrash-Klasse bauen – ein dort geworfener Crash entkommt dem
    # `except ReleaseBuildCrash` in main() und tötet den Schritt mit rohem
    # Traceback (Exit 1) statt des Diagnose-Vertrags (Exit 3). Mit dem Alias
    # zeigt der Import-Name auf dieselbe Instanz: Ein Crash ist ein Crash,
    # egal über welchen Pfad er kommt.
    sys.modules['publication_release'] = sys.modules[__name__]
    raise SystemExit(main())
