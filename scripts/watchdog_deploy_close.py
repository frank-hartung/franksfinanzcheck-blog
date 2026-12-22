#!/usr/bin/env python3
# ============================================================
#  WATCHDOG-SOFORTSCHLIESSEN NACH GRÜNEM DEPLOY (#1503, Option B)
#  ------------------------------------------------------------
#  WARUM ES DAS GIBT:
#    Das Bot-Watchdog-Ticket (Label `bot-watchdog`, z. B. #1503) schloss
#    sich bisher ausschließlich im stündlichen Ausfall-Takt (:05 UTC,
#    `bot-watchdog.yml --triage`): Erst die nächste volle Stunde maß
#    „kein maschinell behebbarer Befund mehr“ und schloss das Ticket.
#    Nach einem grünen Deploy um z. B. 10:42 UTC blieb ein längst
#    geheilter Ausfall damit bis 13:05 UTC als offener Alarm stehen –
#    der Mensch lernt, einem Alarm zu misstrauen, der schon geheilt ist.
#
#    Dieser Baustein aus Option B dreht die Reihenfolge um: Der Deploy-
#    Workflow stößt das Schließen direkt am Ende als eigenen Job
#    (`watchdog-auto-close` in deploy.yml, NACH `release-seal`) an,
#    statt auf die nächste volle Stunde zu warten. Bewusst als Job im
#    selben Lauf und NICHT als `workflow_run`-Trigger: workflow_run-
#    Ereignisse gehen nachweislich zu einem nennenswerten Teil verloren
#    (repo-weit belegt, u. a. alerting-heartbeat.yml und
#    vorgangs-abschluss.yml) – ein Job im Deploy-Lauf selbst kann nicht
#    verloren gehen, solange der Deploy läuft.
#
#  OPTION A BLEIBT (Sicherheitsnetz):
#    Der stündliche Ausfall-Takt und der tägliche Voll-Lauf des
#    Bot-Watchdogs bleiben unverändert bestehen. Sie erkennen Ausfälle,
#    wenn GAR kein Deploy läuft, messen die Voll-Checks (Reserve,
#    Affiliate, Pinterest …) und schließen das Ticket notfalls selbst –
#    dieser Job ist ein zweiter, früherer Auslöser für denselben
#    Schließpfad, kein Ersatz. Ein hier nicht geschlossenes Ticket ist
#    deshalb nie verloren, nur wie bisher zur nächsten Stunde offen.
#
#  DIE EINE HISTORIEN-KORREKTUR (sonst schlösse dieser Job nie):
#    Die Triage misst die Auslieferungs-Kette aus der Run-Historie
#    (`bot_watchdog.deploy_blockade`: letzter ABGESCHLOSSENER deploy.yml-
#    Lauf). Während dieses Jobs läuft der heilende Deploy noch – die
#    Historie zeigt also weiterhin seinen blockierten Vorgänger. Der
#    Befund `deploy-blockade` wird deshalb verworfen, WENN das Siegel
#    dieses Laufs grün ist (Beweis unten): Das grüne Siegel dieses
#    Laufs ersetzt die Historie, nicht umgekehrt. Alle übrigen
#    Triage-Befunde (live-site als frische HTTP-Messung, skript-syntax,
#    produktions-wache) bleiben unverändert stehen – ein weiterhin
#    404er Artikel (Auslieferungs-Verzögerung) schließt nichts.
#
#  BEWEIS VOR SCHLIESSEN (fail-closed, Lehre aus #809 / WF-E813):
#    Geschlossen wird nur, wenn der Job drei Belege aus DIESEM Lauf
#    übergibt: Release-Siegel `success`, Auslieferungs-Artefakt
#    bestätigt und offizielles Pages-Deployment `success`. Fehlt einer
#    (z. B. verdrängter Deploy-Lauf, Klasse #218), bleibt das Ticket
#    offen. Das Siegel selbst verlangt diese Belege bereits
#    (deploy.yml, Job `release-seal`) – hier werden sie noch einmal
#    unabhängig geprüft, statt dem Job-Status blind zu glauben.
#
#  GRENZE (bewusst eng):
#    Dieser Job schließt nur. Er eröffnet, aktualisiert und kommentiert
#    KEIN Ticket – Routing bleibt allein beim Bot-Watchdog. Werden bei
#    der Nachmessung noch maschinelle Befunde gefunden, passiert hier
#    nichts; der stündliche Lauf misst und meldet wie bisher.
#
#  Nutzung:
#    python3 scripts/watchdog_deploy_close.py --close     # nach grünem Deploy
#    python3 scripts/watchdog_deploy_close.py --selftest  # Gegenproben
# ============================================================
"""Sofortiges Schließen des Bot-Watchdog-Tickets nach grünem Deploy (#1503)."""

from __future__ import annotations

import datetime
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # noqa: E402

import alert_router as ar  # noqa: E402
import bot_watchdog as bw  # noqa: E402

# Der einzige Befund, dessen Prämisse die Run-Historie ist (siehe Kopf).
DEPLOY_BLOCKADE_ID = "deploy-blockade"


def siegel_aus_env(env=None) -> bool:
    """Drei Belege aus DIESEM Lauf – oder kein Schließen (fail-closed)."""
    env = os.environ if env is None else env
    return (
        env.get("RELEASE_SEAL_RESULT") == "success"
        and env.get("ARTEFAKT_OK") == "true"
        and env.get("PAGES_RESULT") == "success"
    )


def triage_bereinigen(findings, siegel_ok: bool):
    """Verwirft nur den Historien-Befund `deploy-blockade` bei grünem Siegel.

    Alle anderen Befunde – auch `live-site` – bleiben stehen: Die Live-
    Messung ist eine frische HTTP-Prüfung und kein Historien-Urteil.
    """
    if not siegel_ok:
        return list(findings)
    return [f for f in findings if f.id != DEPLOY_BLOCKADE_ID]


def entscheiden(findings, *, siegel_ok: bool, ticket_offen: bool) -> tuple[bool, str]:
    """Rein funktional: Schließen oder nicht – mit benanntem Grund."""
    if not siegel_ok:
        return False, (
            "kein grünes Release-Siegel dieses Laufs (Siegel/Artefakt/Pages) "
            "– kein Beweis, kein Schließen"
        )
    if not ticket_offen:
        return False, "kein offenes Bot-Watchdog-Ticket – nichts zu schließen"
    bereinigt = triage_bereinigen(findings, siegel_ok)
    maschine = [f for f in bereinigt if f.owner == "auto"]
    if maschine:
        ids = ", ".join(sorted({f.id for f in maschine}))
        return False, (
            f"Triage-Nachmessung weiter offen ({ids}) – Ticket bleibt, "
            "der stündliche Watchdog routet weiter"
        )
    return True, "Triage ohne maschinellen Befund – Ticket schließen"


def schliess_kommentar(lauf_url: str, jetzt: datetime.datetime) -> str:
    """Schließkommentar mit Lauf-Beleg – ehrlich im gemessenen Umfang."""
    lauf = f"Deploy-Lauf [{lauf_url}]({lauf_url})" if lauf_url else "der grüne Deploy-Lauf"
    lines = [
        f"✅ **{jetzt:%Y-%m-%d %H:%M} UTC** – grüner Deploy, kein maschinell "
        "behebbarer Befund mehr offen.",
        "",
        f"{lauf} endete mit grünem Release-Siegel (Auslieferungs-Artefakt "
        "und offizielles Pages-Deployment belegt). Die Triage-Nachmessung "
        "(Produktions-Wache, Skript-Syntax, Live-Site, Auslieferungs-Kette) "
        "zeigt keinen offenen Befund – dieses Ticket schließt sich deshalb "
        "sofort am Ende des Deploys, statt auf die nächste volle Stunde des "
        "Bot-Watchdogs zu warten (#1503, Option B).",
        "",
        "Der stündliche Watchdog bleibt als Sicherheitsnetz aktiv: Findet er "
        "einen neuen Befund, eröffnet er wie bisher ein neues Ticket.",
        "",
        ar.MARKER.format(channel=ar.GENERIC_CHANNEL),
    ]
    return "\n".join(lines)


def _summary(lines: list[str]) -> None:
    for line in lines:
        print(line)
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        try:
            with open(summary, "a", encoding="utf-8") as f:
                f.write("\n".join(lines) + "\n")
        except OSError:
            pass


def close_after_deploy() -> int:
    """Ein Lauf: Beweis prüfen, Triage nachmessen, ggf. schließen.

    Rückgabe 0 = nichts zu schließen oder geschlossen (der stündliche
    Watchdog bleibt Sicherheitsnetz). 1 nur bei einem echten Fehler beim
    Schließen eines als geheilt nachgewiesenen Tickets – sichtbar statt
    still, wie die Werkzeugfehler-Doktrin des Release-Siegels (C38).
    """
    kopf = ["## 🚀 Bot-Watchdog-Sofortschließen nach grünem Deploy (#1503)", ""]
    siegel_ok = siegel_aus_env()
    if not siegel_ok:
        _summary(kopf + [
            "⏭️ Kein vollständiger Siegel-Beweis dieses Laufs "
            "(Release-Siegel/Artefakt/Pages-Deployment) – kein Schließen."])
        return 0

    client = ar.GhClient()
    if not client.repo:
        _summary(kopf + [
            "⏭️ Kein `GITHUB_REPOSITORY`-Kontext – nichts geschlossen; "
            "der stündliche Watchdog bleibt zuständig."])
        return 0

    ticket = client.find_ticket(ar.GENERIC_CHANNEL)
    if ticket is None:
        zeilen = kopf + ["⏭️ Kein offenes Bot-Watchdog-Ticket – nichts zu schließen."]
        if client.errors:
            zeilen.append(f"⚠️ Ticket-Suche mit Fehlern: {'; '.join(client.errors)}")
        _summary(zeilen)
        return 0

    # Frische Triage-Nachmessung – dieselbe SSOT-Messung wie der
    # stündliche Ausfall-Takt, nur eben jetzt statt zur nächsten Stunde.
    _env, findings, _slug = bw.run_all(triage=True)
    schliessen, grund = entscheiden(
        findings, siegel_ok=True, ticket_offen=True)
    if not schliessen:
        _summary(kopf + [f"⏭️ Ticket #{ticket.number} bleibt offen: {grund}."])
        return 0

    jetzt = datetime.datetime.now(datetime.timezone.utc)
    kommentar = schliess_kommentar(os.environ.get("DEPLOY_RUN_URL", ""), jetzt)
    if client.close(ticket.number, kommentar):
        _summary(kopf + [
            f"✅ Ticket #{ticket.number} geschlossen: {grund}."])
        return 0
    fehler = "; ".join(client.errors) or "unbekannt"
    print(f"::error::Sofortschließen von Ticket #{ticket.number} fehlgeschlagen: {fehler}")
    _summary(kopf + [f"❌ Ticket schließen fehlgeschlagen: {fehler}"])
    return 1


def _finding(fid: str, owner: str = "auto") -> ar.Finding:
    return ar.Finding(id=fid, title=fid, owner=owner, akut=True)


def _selftest() -> int:
    fehler: list[str] = []

    def check(name: str, bedingung: bool) -> None:
        print(f"{'✅' if bedingung else '❌'} {name}")
        if not bedingung:
            fehler.append(name)

    voll = {"RELEASE_SEAL_RESULT": "success", "ARTEFAKT_OK": "true",
            "PAGES_RESULT": "success"}
    check("Siegel-Beweis vollständig → ok", siegel_aus_env(voll))
    for name, env in (
        ("Siegel rot → kein Beweis", {**voll, "RELEASE_SEAL_RESULT": "failure"}),
        ("Artefakt fehlt → kein Beweis", {**voll, "ARTEFAKT_OK": "false"}),
        ("Pages skipped (verdrängt, #218) → kein Beweis",
         {**voll, "PAGES_RESULT": "skipped"}),
        ("Beweis fehlt ganz → kein Beweis", {}),
    ):
        check(name, not siegel_aus_env(env))

    blockade = _finding("deploy-blockade")
    live = _finding("live-site")
    syntax = _finding("skript-syntax")
    check("nur Historien-Befund + grünes Siegel → schließen",
          entscheiden([blockade], siegel_ok=True, ticket_offen=True)[0])
    check("Historien-Befund ohne Siegel → offen lassen",
          not entscheiden([blockade], siegel_ok=False, ticket_offen=True)[0])
    check("live-site bleibt trotz Siegel stehen (frische HTTP-Messung)",
          not entscheiden([blockade, live], siegel_ok=True, ticket_offen=True)[0])
    check("skript-syntax bleibt trotz Siegel stehen",
          not entscheiden([syntax], siegel_ok=True, ticket_offen=True)[0])
    check("kein Ticket → nichts schließen",
          not entscheiden([], siegel_ok=True, ticket_offen=False)[0])
    check("leere Triage + Siegel + Ticket → schließen",
          entscheiden([], siegel_ok=True, ticket_offen=True)[0])
    check("nur menschlicher Befund hält das Ticket nicht offen (#272)",
          entscheiden([_finding("pinterest-token", owner="human")],
                      siegel_ok=True, ticket_offen=True)[0])
    check("Bereinigung verwirft nur deploy-blockade, nie live-site",
          [f.id for f in triage_bereinigen([blockade, live], True)] == ["live-site"]
          and [f.id for f in triage_bereinigen([blockade, live], False)]
          == ["deploy-blockade", "live-site"])

    if fehler:
        print(f"❌ WATCHDOG-DEPLOY-CLOSE SELFTEST fehlgeschlagen ({len(fehler)}): "
              + ", ".join(fehler))
        return 1
    print("✅ WATCHDOG-DEPLOY-CLOSE SELFTEST bestanden "
          "(Siegel-Beweis, Historien-Korrektur, Schließ-Grenzen).")
    return 0


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if "--selftest" in argv:
        return _selftest()
    if "--close" in argv:
        return close_after_deploy()
    print(__doc__)
    return 0


if __name__ == "__main__":
    sys.exit(main())
