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
#    geheilter Ausfall bis 13:05 UTC als offener Alarm stehen – ein
#    Alarm, dem man nicht mehr traut, ist teurer als kein Alarm (C4).
#
#    Option B ergänzt Option A um einen zweiten, früheren Auslöser
#    DERSelben Schließregel: Der Deploy-Workflow ruft diesen Schritt
#    als Job `watchdog-auto-close` NACH `release-seal` auf. Bewusst
#    als Job im selben Lauf und NICHT als `workflow_run`-Trigger:
#    workflow_run-Ereignisse gehen repo-weit nachweislich verloren
#    (alerting-heartbeat.yml, vorgangs-abschluss.yml); ein Job im
#    Deploy-Lauf selbst kann nicht verloren gehen.
#
#  OPTION A BLEIBT (Sicherheitsnetz):
#    Der stündliche Ausfall-Takt und der tägliche Voll-Lauf des
#    Bot-Watchdogs bleiben unverändert. Sie erkennen Ausfälle ohne
#    Deploy, messen die Voll-Checks und schließen das Ticket notfalls
#    selbst. Dieser Job schließt nur früher – er ersetzt keine Wache.
#
#  DIE HISTORIEN-KORREKTUR SITZT IN DER MESSUNG (#1503):
#    `bot_watchdog.deploy_blockade()` und `deploy_ausfall_spur()` lesen
#    die letzte ABGESCHLOSSENE deploy.yml-Run-Historie. Während dieses
#    Jobs läuft der heilende Deploy noch – die Historie zeigt also
#    weiterhin seinen blockierten Vorgänger. Statt Befunde nachträglich
#    pauschal wegzufiltern, übergibt dieser Schritt `seit_lauf_id` an
#    `bot_watchdog.run_all(triage=True, seit_lauf_id=…)`: Nur Läufe
#    JÜNGER als der aktuelle Heil-Deploy dürfen in die Auslieferungs-
#    Kette einfließen. Ein wirklich neuer, jüngerer Fehlschlag bleibt
#    damit sichtbar und hält das Ticket offen; `live-site` ist eine
#    frische HTTP-Messung und wird nie verworfen.
#
#  BEWEIS VOR SCHLIESSEN (fail-closed, Lehre aus #809 / WF-E813):
#    Fünf Belege DIESES Laufs: Release-Siegel `success`, Deploy-Job
#    `success`, Auslieferungs-Artefakt `true`, offizielles Pages-
#    Deployment `success` und eine gültige Lauf-ID. Fehlt einer (z. B.
#    verdrängter Lauf, Klasse #218), wird nicht geschlossen.
#
#  GRENZE (bewusst eng):
#    Dieser Job eröffnet, aktualisiert und kommentiert KEIN neues
#    Ticket – das Routing bleibt allein beim Bot-Watchdog (SSOT:
#    scripts/alert_router.py). Gemessen wird ausschließlich die Triage-
#    Klasse; der Schließkommentar sagt das ausdrücklich (C2: eine nicht
#    ausgeführte Messung ist kein Grün). Ein fehlgeschlagener API-
#    Aufruf bleibt als `::error::` sichtbar, macht aber den grünen
#    Deploy nicht nachträglich rot (kein Phantom-Vorfall über
#    alert-on-failure.yml) – der stündliche Watchdog schließt dann.
#
#  Nutzung:
#    python3 scripts/watchdog_deploy_close.py --close     # nach grünem Deploy
#    python3 scripts/watchdog_deploy_close.py --dry-run   # nur entscheiden
#    python3 scripts/watchdog_deploy_close.py --selftest  # Gegenproben
# ============================================================
"""Sofortiges Schließen des Bot-Watchdog-Tickets nach grünem Deploy (#1503)."""

from __future__ import annotations

import contextlib
import datetime
import io
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # noqa: E402

import alert_router as ar  # noqa: E402
import bot_watchdog as bw  # noqa: E402


def lauf_id_aus_env(env=None) -> int | None:
    """Die Lauf-ID dieses Deploy-Laufs – fail-closed bei fehlender/ungerader ID."""
    env = os.environ if env is None else env
    try:
        lauf_id = int(str(env.get("LAUF_ID", "")).strip())
    except (TypeError, ValueError):
        return None
    return lauf_id if lauf_id > 0 else None


def siegel_belege(env=None) -> tuple[bool, str]:
    """Fünf Belege aus DIESEM Lauf – oder kein Schließen (fail-closed)."""
    env = os.environ if env is None else env
    for schluessel, erwartet in (
        ("RELEASE_SEAL_RESULT", "success"),
        ("DEPLOY_RESULT", "success"),
        ("ARTEFAKT_OK", "true"),
        ("PAGES_RESULT", "success"),
    ):
        if env.get(schluessel) != erwartet:
            return False, (
                f"Beweis `{schluessel}` != `{erwartet}` "
                f"(ist: `{env.get(schluessel, '')}`) – kein Schließen")
    if lauf_id_aus_env(env) is None:
        return False, "Beweis `LAUF_ID` fehlt oder ist ungültig – kein Schließen"
    return True, "Siegel-Beweis dieses Laufs vollständig"


def entscheiden(findings, *, siegel_ok: bool, ticket) -> tuple[bool, str]:
    """Rein funktional: Schließen oder nicht – mit benanntem Grund.

    Besitzregel und Kanal kommen aus `alert_router` (SSOT, #272): nur
    `owner == "auto"` hält das Automations-Ticket offen; menschliche
    Befunde bleiben in ihrem eigenen Kanal.
    """
    if not siegel_ok:
        return False, "kein vollständiger Siegel-Beweis dieses Laufs – kein Schließen"
    if ticket is None:
        return False, "kein offenes Bot-Watchdog-Ticket – nichts zu schließen"
    maschine = ar.machine_findings(findings)
    if maschine:
        ids = ", ".join(sorted({f.id for f in maschine}))
        return False, (
            f"Triage-Nachmessung weiter offen ({ids}) – Ticket bleibt, "
            "der stündliche Watchdog routet weiter")
    return True, "Triage ohne maschinellen Befund – Ticket schließen"


def schliess_kommentar(jetzt: datetime.datetime, lauf_url: str = "") -> str:
    """Schließkommentar mit Lauf-Beleg – ehrlich im gemessenen Umfang (C2)."""
    lauf = (f"Deploy-Lauf [{lauf_url}]({lauf_url})"
            if lauf_url else "der grüne Deploy-Lauf")
    return "\n".join([
        f"✅ **{jetzt:%Y-%m-%d %H:%M} UTC** – kein maschinell behebbarer "
        "Befund mehr offen.",
        "",
        f"{lauf} endete mit grünem Release-Siegel (Deploy-Job, "
        "Auslieferungs-Artefakt und offizielles Pages-Deployment belegt). "
        "Die frische Triage-Nachmessung (Produktions-Wache, Skript-Syntax, "
        "Live-Site, Auslieferungs-Kette) zeigt keinen offenen Befund – "
        "dieses Ticket schließt deshalb sofort am Ende des Deploys, statt "
        "auf die nächste volle Stunde des Bot-Watchdogs zu warten "
        "(#1503, Option B).",
        "",
        "Nicht gemessen wurden die Voll-Checks des täglichen Laufs "
        "(Reserve, Affiliate, Pinterest). Der stündliche Watchdog bleibt "
        "als Sicherheitsnetz aktiv: Findet er einen Befund, eröffnet er "
        "wie bisher ein neues Ticket.",
        "",
        ar.MARKER.format(channel=ar.GENERIC_CHANNEL),
    ])


def _summary(lines: list[str]) -> None:
    for line in lines:
        print(line)
    ziel = os.environ.get("GITHUB_STEP_SUMMARY")
    if ziel:
        try:
            with open(ziel, "a", encoding="utf-8") as f:
                f.write("\n".join(lines) + "\n")
        except OSError:
            pass


def _fehler(text: str) -> None:
    print(f"::error::{text}")


def close_after_deploy(*, env=None, client=None, triage=None,
                       now=None, dry_run: bool = False) -> int:
    """Ein Lauf: Beweis prüfen, Triage nachmessen, ggf. schließen.

    Rückgabe ist 0: Ein Pfad ohne Beweis oder ein vorübergehender
    GitHub-Fehler schließt nichts, meldet sich aber per `::error::` und
    überlässt den Abschluss dem stündlichen Watchdog. So wird ein
    bereits grün ausgelieferter Deploy nicht durch einen Meldefehler
    nachträglich rot (kein Phantom-Vorfall über alert-on-failure.yml).
    """
    env = os.environ if env is None else env
    kopf = ["## 🚀 Bot-Watchdog-Sofortschließen nach grünem Deploy (#1503)", ""]
    siegel_ok, beweis_grund = siegel_belege(env)
    if not siegel_ok:
        _summary(kopf + [f"⏭️ {beweis_grund}."])
        return 0

    lauf_id = lauf_id_aus_env(env)
    client = client if client is not None else ar.GhClient()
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

    messen = triage or (lambda ref: bw.run_all(triage=True, seit_lauf_id=ref))
    try:
        _env, findings, _slug = messen(lauf_id)
    except Exception as exc:  # kein Schließen auf Basis einer gescheiterten Messung
        text = (f"Triage-Nachmessung für Ticket #{ticket.number} fehlgeschlagen "
                f"({exc.__class__.__name__}: {exc}) – Ticket bleibt für den "
                "stündlichen Watchdog offen.")
        _fehler(text)
        _summary(kopf + [f"❌ {text}"])
        return 0

    schliessen, grund = entscheiden(findings, siegel_ok=siegel_ok, ticket=ticket)
    if not schliessen:
        _summary(kopf + [f"⏭️ Ticket #{ticket.number} bleibt offen: {grund}."])
        return 0
    if dry_run:
        _summary(kopf + [f"🔍 Trockenlauf: Ticket #{ticket.number} würde "
                         f"geschlossen werden ({grund})."])
        return 0

    jetzt = now or datetime.datetime.now(datetime.timezone.utc)
    kommentar = schliess_kommentar(jetzt, env.get("DEPLOY_RUN_URL", ""))
    # Erst der Kommentar, dann das Schließen: Ein verschluckter
    # Kommentar darf kein stilles Schließen werden (GhClient.close
    # ignoriert den Kommentar-Rückgabewert).
    if not client.comment(ticket.number, kommentar):
        text = (f"Schließkommentar für Ticket #{ticket.number} fehlgeschlagen "
                f"({'; '.join(client.errors) or 'unbekannt'}) – Ticket bleibt "
                "offen, der stündliche Watchdog übernimmt.")
        _fehler(text)
        _summary(kopf + [f"❌ {text}"])
        return 0
    if not client.close(ticket.number, None):
        text = (f"Sofortschließen von Ticket #{ticket.number} fehlgeschlagen "
                f"({'; '.join(client.errors) or 'unbekannt'}) – der stündliche "
                "Watchdog übernimmt.")
        _fehler(text)
        _summary(kopf + [f"❌ {text}"])
        return 0

    _summary(kopf + [f"✅ Ticket #{ticket.number} geschlossen: {grund}."])
    return 0


def _finding(fid: str, owner: str = "auto"):
    return ar.Finding(id=fid, title=fid, owner=owner, akut=True)


class _FakeTicket:
    def __init__(self, number: int = 1503):
        self.number = number


class _FakeClient:
    """Deterministische GhClient-Attrappe für die Gegenproben."""

    def __init__(self, ticket=None, *, kommentar_ok=True, close_ok=True):
        self.repo = "frank-hartung/franksfinanzcheck-blog" if ticket else ""
        self.ticket = ticket
        self.kommentar_ok = kommentar_ok
        self.close_ok = close_ok
        self.errors: list[str] = []
        self.kommentare: list[tuple[int, str]] = []
        self.schluesse: list[int] = []

    def find_ticket(self, channel):
        assert channel == ar.GENERIC_CHANNEL
        return self.ticket

    def comment(self, number, body):
        if not self.kommentar_ok:
            self.errors.append("comment: rc=1")
            return False
        self.kommentare.append((number, body))
        return True

    def close(self, number, comment=None):
        assert comment is None, "Kommentar wurde bereits separat geprüft"
        if not self.close_ok:
            self.errors.append("close: rc=1")
            return False
        self.schluesse.append(number)
        return True


def _selftest(quiet: bool = False) -> int:
    fehler: list[str] = []

    def check(name: str, bedingung: bool) -> None:
        if not quiet:
            print(f"{'✅' if bedingung else '❌'} {name}")
        if not bedingung:
            fehler.append(name)

    voll = {
        "RELEASE_SEAL_RESULT": "success",
        "DEPLOY_RESULT": "success",
        "ARTEFAKT_OK": "true",
        "PAGES_RESULT": "success",
        "LAUF_ID": "51586696921",
    }
    check("Siegel-Beweis vollständig → ok", siegel_belege(voll)[0])
    for name, env in (
        ("Siegel rot → kein Beweis", {**voll, "RELEASE_SEAL_RESULT": "failure"}),
        ("Deploy-Job rot → kein Beweis", {**voll, "DEPLOY_RESULT": "failure"}),
        ("Artefakt fehlt → kein Beweis", {**voll, "ARTEFAKT_OK": "false"}),
        ("Pages skipped (verdrängt, #218) → kein Beweis",
         {**voll, "PAGES_RESULT": "skipped"}),
        ("Lauf-ID fehlt → kein Beweis", {k: v for k, v in voll.items() if k != "LAUF_ID"}),
        ("Lauf-ID unlesbar → kein Beweis", {**voll, "LAUF_ID": "abc"}),
        ("Lauf-ID <= 0 → kein Beweis", {**voll, "LAUF_ID": "0"}),
        ("Beweis fehlt ganz → kein Beweis", {}),
    ):
        check(name, not siegel_belege(env)[0])

    ticket = _FakeTicket()
    blockade = _finding("deploy-blockade")
    live = _finding("live-site")
    check("leere Triage + Beweis + Ticket → schließen",
          entscheiden([], siegel_ok=True, ticket=ticket)[0])
    check("ohne Beweis schließt nichts",
          not entscheiden([], siegel_ok=False, ticket=ticket)[0])
    check("kein Ticket → nichts schließen",
          not entscheiden([], siegel_ok=True, ticket=None)[0])
    check("live-site bleibt trotz Siegel stehen (frische HTTP-Messung)",
          not entscheiden([blockade, live], siegel_ok=True, ticket=ticket)[0])
    check("übrige Triage-Befunde bleiben stehen",
          not entscheiden([_finding("skript-syntax")], siegel_ok=True,
                          ticket=ticket)[0])
    check("menschlicher Befund hält das Automations-Ticket nicht offen (#272)",
          entscheiden([_finding("pinterest-token", owner="human")],
                      siegel_ok=True, ticket=ticket)[0])

    kommentar = schliess_kommentar(
        datetime.datetime(2026, 12, 24, 12, 0, tzinfo=datetime.timezone.utc),
        "https://github.com/frank-hartung/franksfinanzcheck-blog/actions/runs/51586696921")
    check("Kommentar nennt Triage-Umfang, Lauf-Beleg und Router-Marker",
          "Triage-Nachmessung" in kommentar
          and "Voll-Checks" in kommentar
          and "51586696921" in kommentar
          and ar.MARKER.format(channel=ar.GENERIC_CHANNEL) in kommentar)
    check("Kommentar behauptet kein volles Grün (C2)",
          "alle Kanäle im grünen Bereich" not in kommentar)

    # Ablauf-Gegenproben: rein funktional, kein Netz, keine echten Issues.
    gesehene_ids: list[int] = []

    def triage_clean(ref):
        gesehene_ids.append(ref)
        return {}, [], "slug"

    client = _FakeClient(ticket)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = close_after_deploy(env=voll, client=client, triage=triage_clean,
                                now=datetime.datetime(2026, 12, 24, 12, 0,
                                                      tzinfo=datetime.timezone.utc))
    check("grüner Deploy + leere Triage → Kommentar + Schließen",
          rc == 0 and client.schluesse == [1503]
          and len(client.kommentare) == 1
          and gesehene_ids == [51586696921])

    client = _FakeClient(ticket)
    with contextlib.redirect_stdout(io.StringIO()):
        rc = close_after_deploy(env=voll, client=client,
                                triage=lambda ref: ({}, [live], "slug"))
    check("frischer live-site-Befund → kein Schließen",
          rc == 0 and not client.schluesse and not client.kommentare)

    vorher = len(gesehene_ids)
    client = _FakeClient(ticket)
    with contextlib.redirect_stdout(io.StringIO()):
        rc = close_after_deploy(env={}, client=client, triage=triage_clean)
    check("ohne Siegel-Beweis → kein Schließen, keine Messung",
          rc == 0 and not client.schluesse and len(gesehene_ids) == vorher)

    client = _FakeClient(None)
    with contextlib.redirect_stdout(io.StringIO()):
        rc = close_after_deploy(env=voll, client=client, triage=triage_clean)
    check("kein offenes Ticket → kein Schließen",
          rc == 0 and not client.schluesse)

    client = _FakeClient(ticket, kommentar_ok=False)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = close_after_deploy(env=voll, client=client, triage=triage_clean)
    check("Kommentarfehler → kein stilles Schließen, ::error:: sichtbar",
          rc == 0 and not client.schluesse and "::error::" in buf.getvalue())

    client = _FakeClient(ticket, close_ok=False)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = close_after_deploy(env=voll, client=client, triage=triage_clean)
    check("Close-Fehler → ::error:: sichtbar, kein Phantom-Exit",
          rc == 0 and not client.schluesse and "::error::" in buf.getvalue())

    def triage_crash(ref):
        raise RuntimeError("gh nicht erreichbar")

    client = _FakeClient(ticket)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = close_after_deploy(env=voll, client=client, triage=triage_crash)
    check("Messfehler → kein Schließen, ::error:: sichtbar",
          rc == 0 and not client.schluesse and "::error::" in buf.getvalue())

    client = _FakeClient(ticket)
    with contextlib.redirect_stdout(io.StringIO()):
        rc = close_after_deploy(env=voll, client=client, triage=triage_clean,
                                dry_run=True)
    check("Trockenlauf → keine Schreibzugriffe",
          rc == 0 and not client.schluesse and not client.kommentare)

    if fehler:
        _fehler(f"WATCHDOG-DEPLOY-CLOSE SELFTEST fehlgeschlagen ({len(fehler)}): "
                + ", ".join(fehler))
        return 1
    if not quiet:
        print("✅ WATCHDOG-DEPLOY-CLOSE SELFTEST bestanden "
              "(Beweis, Historien-Korrektur, Schließgrenzen, Fehlerpfade).")
    return 0


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if "--selftest" in argv:
        return _selftest()
    if "--close" in argv or "--dry-run" in argv:
        # Kein Schließen mit blindem Werkzeug – die Gegenproben laufen
        # zusätzlich zum Workflow-Selftest auch direkt im Aufruf.
        guard = _selftest(quiet=True)
        if guard != 0:
            _fehler("Selbsttest rot – Sofortschließen ausgesetzt, der "
                    "stündliche Watchdog bleibt zuständig.")
            return 2
        return close_after_deploy(dry_run="--dry-run" in argv)
    print(__doc__)
    return 0


if __name__ == "__main__":
    sys.exit(main())
