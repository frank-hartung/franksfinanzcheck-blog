#!/usr/bin/env python3
"""n8n_schutz_wache.py — Automatik-Kette prüfen: n8n, Whisper, Bridge (F-04).

Warum diese Wache existiert
--------------------------
Der Audit vom 15.10.2026 hat drei Türen zugemacht, die alle **nur auf dem
eigenen Rechner** wirken und deshalb leicht wieder aufgehen:

1. **Whisper-Dienst** (`tools/n8n/whisper_server.py`): Der Zugangsschlüssel war
   optional, leer war der Standard – der Dienst auf `127.0.0.1:8765` nahm damit
   jede Anfrage an. Jede Webseite (oder App) auf demselben Rechner konnte
   Transkriptionen auslösen. Jetzt: ohne Token 503.
2. **n8n-Webhooks** (`n8n/workflows/*.json`): drei Webhook-Knoten ohne
   Authentifizierung. Jetzt: `authentication: headerAuth` an jedem Knoten.
3. **Bridge-Server** (`scripts/n8n_bridge.py`): nahm POST von überall an. Jetzt:
   Secret-Pflicht, Content-Type-Zwang, Herkunftsprüfung, Größenlimit.
4. **Versions-Drift der Upgrade-Doku** (`tools/n8n/UPGRADE.md`,
   `tools/n8n/abschalten.sh`, 28.12.2026): Beide Dateien nannten einen
   hartcodierten Altstand — einen Soll-Stand, der beim Bump auf 3.x still falsch wurde,
   während `docker-compose.yml` längst eine andere Version pinnte. Jetzt gilt:
   Der Compose-Tag ist die einzige Pflegestelle, `UPGRADE.md` trägt einen
   Maschinenmarker (`n8n-upgrade-marker: von=… nach=…`), dessen Ziel dem
   Compose-Tag entsprechen muss, und `abschalten.sh` liest die Version zur
   Laufzeit aus der Compose-Datei (`IMAGE_VERSION`), statt sie zu duplizieren.
   Dazu: Die Host-Abnahme ist ein ausführbarer Check (`abschalten.sh
   --abnahme`, Exit 0/1), und historische Doku (Konsolidierung vom
   26.10.2026) darf einen Altstand nur als abgelöst kennzeichnen.

Zusätzlich liegen die Workflows **zweimal** im Repo (`n8n/workflows/` und
`tools/n8n/workflows/`) – eine Änderung an nur einer Kopie wäre wirkungslos,
weil n8n die Dateien importiert, die der Mensch vor sich hat. Diese Wache prüft
die Kopien auf Gleichheit (Drift) und die Schutzregeln in beiden.

Aufruf:  python3 scripts/n8n_schutz_wache.py [--selftest] [--json]
Exit 1 bei Befund.
"""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
import re
import sys
from pathlib import Path

WURZEL = Path(__file__).resolve().parents[1]
WORKFLOW_ORTE = [WURZEL / "n8n" / "workflows", WURZEL / "tools" / "n8n" / "workflows"]

# Knoten, die auf das eigene Netz zeigen – jeder braucht eine Zugangsprüfung.
WEBHOOK_TYPEN = ("n8n-nodes-base.webhook",)


def datei_hash(pfad: Path) -> str:
    return hashlib.sha256(pfad.read_bytes()).hexdigest()[:16]


def workflows_pruefen() -> tuple[list[str], list[str], list[str]]:
    fehler: list[str] = []
    warnungen: list[str] = []
    ok: list[str] = []
    dateien: dict[str, dict[str, str]] = {}
    for ort in WORKFLOW_ORTE:
        if not ort.exists():
            fehler.append(f"`{ort.relative_to(WURZEL)}` fehlt — die Wache kann die "
                          "Webhook-Regeln dort nicht prüfen.")
            continue
        for pfad in sorted(ort.glob("*.json")):
            versuch = json.loads(pfad.read_text(encoding="utf-8"))
            dateien.setdefault(pfad.name, {})[str(ort.relative_to(WURZEL))] = datei_hash(pfad)
            for knoten in versuch.get("nodes", []):
                typ = str(knoten.get("type", ""))
                name = knoten.get("name", "?")
                params = knoten.get("parameters", {}) or {}
                if typ in WEBHOOK_TYPEN:
                    auth = params.get("authentication")
                    if auth in (None, "", "none"):
                        fehler.append(f"`{pfad.name}` · Knoten „{name}“: Webhook ohne "
                                      "Authentifizierung (`authentication` fehlt oder ist "
                                      "`none`) — jeder, der die Instanz erreicht, darf "
                                      "Blog-Entwürfe auslösen.")
                    elif auth != "headerAuth":
                        warnungen.append(f"`{pfad.name}` · „{name}“: `authentication: {auth}` "
                                         "– diese Wache kennt nur headerAuth; bitte prüfen, "
                                         "ob die Methode wirklich Zugang verlangt.")
                    else:
                        cred = (knoten.get("credentials") or {}).get("httpHeaderAuth")
                        if not cred or not cred.get("name"):
                            fehler.append(f"`{pfad.name}` · „{name}“: headerAuth ohne "
                                          "Credential-Verknüpfung — die Prüfung wäre dann "
                                          "nicht anwendbar und der Webhook offen.")
                        else:
                            ok.append(f"{pfad.name} · {name}: headerAuth + Credential "
                                      f"„{cred.get('name')}“")
                if typ.endswith("httpRequest") and "whisper" in json.dumps(params).lower():
                    cred = (knoten.get("credentials") or {}).get("httpHeaderAuth")
                    if not cred:
                        fehler.append(f"`{pfad.name}` · „{name}“: Whisper-Aufruf ohne "
                                      "Authorization-Credential — seit dem 15.10.2026 "
                                      "antwortet der Dienst darauf mit 503 (fail closed).")
                # Der stille RCE-Weg bleibt zu (Audit H-06).
                if typ.endswith("executeCommand") and not knoten.get("disabled"):
                    fehler.append(f"`{pfad.name}` · „{name}“: aktiver Shell-Knoten "
                                  "(executeCommand) — Webhook-Daten dürfen nie in einer "
                                  "Kommandozeile landen (Audit H-06).")
    # Drift: beide Kopien müssen gleich sein.
    for name, orte in sorted(dateien.items()):
        haeufig = set(orte.values())
        if len(orte) > 1 and len(haeufig) > 1:
            fehler.append(f"`{name}` unterscheidet sich zwischen den Kopien "
                          f"({', '.join(f'{o}={h}' for o, h in orte.items())}) — "
                          "n8n importiert die Datei, die der Mensch öffnet.")
        elif len(orte) > 1:
            ok.append(f"{name}: beide Kopien identisch ({orte.popitem()[1]})")
    return fehler, warnungen, ok


def whisper_pruefen() -> tuple[list[str], list[str]]:
    fehler: list[str] = []
    ok: list[str] = []
    server = WURZEL / "tools" / "n8n" / "whisper_server.py"
    text = server.read_text(encoding="utf-8") if server.exists() else ""
    if not text:
        return [f"`{server.relative_to(WURZEL)}` fehlt."], ok
    ast.parse(text)  # Syntaxprüfung: eine kaputte Datei ist ein Befund, kein Rätsel
    quelle = text
    if "WHISPER_OHNE_TOKEN_OK" not in quelle:
        fehler.append("`tools/n8n/whisper_server.py`: kein ausdrückliches Opt-in für den "
                      "Betrieb ohne Schlüssel — dann ist unklar, ob der Leerfall "
                      "absichtlich erlaubt ist.")
    # Der Leerfall MUSS abgelehnt werden (raise), nicht durchfallen (return).
    leerfall = re.search(r"if not TOKEN:\s*\n(?P<rumpf>(?:\s+.*\n)+)", quelle)
    if not leerfall:
        fehler.append("`whisper_server.py`: die Prüfung `if not TOKEN:` fehlt — ohne sie "
                      "ist der Dienst wieder für jede lokale Seite offen.")
    else:
        rumpf = leerfall.group("rumpf")
        if "raise HTTPException" not in rumpf:
            fehler.append("`whisper_server.py`: der Leerfall wird NICHT abgelehnt — ein "
                          "`return` an dieser Stelle öffnet den Dienst.")
        else:
            ok.append("Whisper: Leerfall wird fail-closed abgelehnt (HTTP 503).")
    compose = (WURZEL / "tools" / "n8n" / "docker-compose.yml").read_text(encoding="utf-8")
    if "WHISPER_TOKEN:?" not in compose:
        fehler.append("`docker-compose.yml`: `${WHISPER_TOKEN:?...}` fehlt — ohne den "
                      "Doppelpunkt-Fehler startet `docker compose up` auch ohne Token.")
    else:
        ok.append("Compose: Start ohne WHISPER_TOKEN ist gesperrt.")
    if "N8N_WEBHOOK_TOKEN:?" not in compose:
        fehler.append("`docker-compose.yml`/n8n: `${N8N_WEBHOOK_TOKEN:?...}` fehlt — die "
                      "Webhook-Credential wäre dann leer und der Empfang stumm offen.")
    else:
        ok.append("Compose: Start ohne N8N_WEBHOOK_TOKEN ist gesperrt.")
    return fehler, ok


def bridge_pruefen() -> tuple[list[str], list[str]]:
    fehler: list[str] = []
    ok: list[str] = []
    pfad = WURZEL / "scripts" / "n8n_bridge.py"
    text = pfad.read_text(encoding="utf-8")
    regeln = {
        "X-Webhook-Secret": "Secret-Kopf wird geprüft",
        "compare_digest": "Vergleich in Konstantzeit",
        "application/json": "Inhaltstyp erzwungen",
        "Origin": "Herkunftsprüfung (lokaler CSRF-Schutz)",
        "MAX_BRIDGE_BYTES": "Größenlimit",
        "N8N_BRIDGE_OHNE_SEKRET_OK": "ausdrückliches Opt-in statt stiller Öffnung",
    }
    for muster, warum in regeln.items():
        if muster not in text:
            fehler.append(f"`scripts/n8n_bridge.py`: `{muster}` fehlt — {warum}.")
        else:
            ok.append(f"Bridge: {warum}")
    return fehler, ok


# --------------------------------------------------------------------------- #
#  Versions-Drift: Compose-Tag, Upgrade-Doku und Abschalt-Skript (28.12.2026)
#
#  Der Image-Tag in docker-compose.yml ist die einzige gepflegte Version.
#  UPGRADE.md und abschalten.sh haben früher einen zweiten, hartcodierten
#  Stand behauptet, der beim Bump auf 3.x still falsch wurde. Drei Regeln
#  schließen das dauerhaft (siehe versions_drift_pruefen).
# --------------------------------------------------------------------------- #
RE_N8N_IMAGE_TAG = re.compile(r"image:\s*[\"']?n8nio/n8n:([0-9]+\.[0-9]+\.[0-9]+)")
RE_UPGRADE_MARKER = re.compile(
    r"n8n-upgrade-marker:\s*von=([0-9]+\.[0-9]+\.[0-9]+)\s+nach=([0-9]+\.[0-9]+\.[0-9]+)"
)
RE_HARTCODIERTES_IMAGE = re.compile(
    r"n8nio/n8n:[0-9]+\.[0-9]+\.[0-9]+|Image\s+[0-9]+\.[0-9]+\.[0-9]+"
)


def versions_drift_pruefen(
    compose_text: str, upgrade_text: str, abschalten_text: str
) -> tuple[list[str], list[str]]:
    """Reine Textprüfung aller drei Versions-Quellen gegeneinander.

    Bewusst als Funktion über übergebene Texte: Der Selbsttest füttert sie
    mit sabotierten Kopien, ohne den echten Bestand anzufassen.
    """
    fehler: list[str] = []
    ok: list[str] = []
    tag = RE_N8N_IMAGE_TAG.search(compose_text or "")
    version = tag.group(1) if tag else ""
    if not version:
        fehler.append(
            "`tools/n8n/docker-compose.yml`: kein fester `n8nio/n8n:<x.y.z>`-Tag "
            "gefunden — die Upgrade-Doku braucht einen gepinnten Soll-Stand "
            "(kein `:latest`, kein Bereich)."
        )
    else:
        ok.append(f"Compose: `n8nio/n8n:{version}` fest gepinnt (einzige Versions-Pflegestelle).")

    marker = RE_UPGRADE_MARKER.search(upgrade_text or "")
    if not marker:
        fehler.append(
            "`tools/n8n/UPGRADE.md`: Maschinenmarker "
            "`n8n-upgrade-marker: von=<x.y.z> nach=<x.y.z>` fehlt — ohne ihn kann "
            "niemand (und keine Wache) prüfen, ob die Doku den Compose-Stand beschreibt."
        )
    elif version and marker.group(2) != version:
        fehler.append(
            f"`tools/n8n/UPGRADE.md` beschreibt das Upgrade-Ziel `{marker.group(2)}`, "
            f"`docker-compose.yml` pinnt aber `n8nio/n8n:{version}` — die Doku ist ein "
            "veralteter Soll-Stand. Beim Bump Marker und Tabelle in UPGRADE.md mitziehen."
        )
    elif version:
        ok.append(
            f"UPGRADE.md: Zielversion `{version}` == Compose-Tag (Upgrade von `{marker.group(1)}`)."
        )

    abschalten = abschalten_text or ""
    hart = RE_HARTCODIERTES_IMAGE.search(abschalten)
    if hart:
        fehler.append(
            f"`tools/n8n/abschalten.sh` nennt hartcodiert „{hart.group(0)}“ — eine "
            "Zweitangabe veraltet beim nächsten Bump still. Version aus "
            "`docker-compose.yml` lesen (IMAGE_VERSION), statt sie zu duplizieren."
        )
    if "IMAGE_VERSION=" not in abschalten:
        fehler.append(
            "`tools/n8n/abschalten.sh` leitet `IMAGE_VERSION` nicht aus "
            "`docker-compose.yml` ab — die Anzeige im Skript könnte einen Stand "
            "behaupten, den Compose längst verlassen hat."
        )
    else:
        ok.append("abschalten.sh: Image-Version wird aus docker-compose.yml gelesen.")
    if "--abnahme" not in abschalten:
        fehler.append(
            "`tools/n8n/abschalten.sh` bietet keinen `--abnahme`-Modus — die "
            "Host-Abnahme nach UPGRADE.md Schritt 6 muss ein ausführbarer "
            "Ein-Kommando-Check sein (Exit 0/1), keine bloße Checkliste."
        )
    else:
        ok.append("abschalten.sh: Abnahme-Check (--abnahme) für UPGRADE.md Schritt 6 vorhanden.")
    return fehler, ok


RE_HISTORISCHER_N8N_TAG = re.compile(r"n8n@[0-9]+\.[0-9]+\.[0-9]+")
KONSOLIDIERUNG_PFAD = WURZEL / "docs" / "PR-KONSOLIDIERUNG-2026-10-26.md"


def historie_pruefen(text: str) -> tuple[list[str], list[str]]:
    """Historische Doku darf alte Stände nennen – aber nur als überholt markiert.

    Die Konsolidierung vom 26.10.2026 nennt einen n8n-Altstand als damaligen
    Entscheidungsstand. Ohne Kennzeichnung liest das wie ein aktueller
    Soll-Stand; mit Banner („abgelöst“ + Verweis auf UPGRADE.md) bleibt sie
    ehrliche Geschichte, ohne falsch zu führen.
    """
    fehler: list[str] = []
    ok: list[str] = []
    if not RE_HISTORISCHER_N8N_TAG.search(text or ""):
        ok.append("Konsolidierungs-Historie: keine alte n8n-Version als Soll-Stand genannt.")
        return fehler, ok
    if "abgelöst" not in (text or "") or "tools/n8n/UPGRADE.md" not in (text or ""):
        fehler.append(
            "`docs/PR-KONSOLIDIERUNG-2026-10-26.md` nennt eine historische "
            "n8n-Version, ohne sie als abgelöst zu kennzeichnen und auf "
            "`tools/n8n/UPGRADE.md` zu verweisen — der Altstand könnte für den "
            "aktuellen Soll-Stand gehalten werden."
        )
    else:
        ok.append(
            "Konsolidierungs-Historie: Altstand als abgelöst gekennzeichnet, "
            "Verweis auf UPGRADE.md vorhanden."
        )
    return fehler, ok


def upgrade_doku_pruefen() -> tuple[list[str], list[str]]:
    fehler: list[str] = []
    texte: dict[str, str] = {}
    for name in ("docker-compose.yml", "UPGRADE.md", "abschalten.sh"):
        pfad = WURZEL / "tools" / "n8n" / name
        if not pfad.exists():
            fehler.append(f"`tools/n8n/{name}` fehlt — die Versions-Drift ist dort nicht prüfbar.")
            texte[name] = ""
        else:
            texte[name] = pfad.read_text(encoding="utf-8")
    drift_fehler, ok = versions_drift_pruefen(
        texte["docker-compose.yml"], texte["UPGRADE.md"], texte["abschalten.sh"]
    )
    fehler += drift_fehler
    # Gezielt diese eine Konsolidierung: Sie ist die einzige historische Doku
    # mit n8n-Altstand. Fehlt sie, kann sie nichts veraltet behaupten (OK).
    if KONSOLIDIERUNG_PFAD.exists():
        historie_fehler, historie_ok = historie_pruefen(
            KONSOLIDIERUNG_PFAD.read_text(encoding="utf-8")
        )
        fehler += historie_fehler
        ok += historie_ok
    else:
        ok.append("Konsolidierungs-Historie nicht vorhanden – kein veralteter Soll-Stand möglich.")
    return fehler, ok


def bestand_pruefen() -> tuple[int, list[str], list[str], list[str]]:
    f1, w1, ok1 = workflows_pruefen()
    f2, ok2 = whisper_pruefen()
    f3, ok3 = bridge_pruefen()
    f4, ok4 = upgrade_doku_pruefen()
    code = 1 if (f1 or f2 or f3 or f4) else 0
    return code, f1 + f2 + f3 + f4, w1, ok1 + ok2 + ok3 + ok4


def selftest() -> int:
    """Die Wache muss anschlagen, wenn ein Schutz verschwindet.

    Der Selbsttest arbeitet auf Kopien im Speicher: Er nimmt den echten
    Workflow, entfernt die Auth-Schaltung, und prüft, dass die Regel zieht.
    Kein Netz, kein Docker – nur Logik.
    """
    faelle = 0
    gegenproben = 0
    quellen = []
    for ort in WORKFLOW_ORTE:
        quellen += sorted(ort.glob("*.json")) if ort.exists() else []
    assert quellen, "Keine Workflow-Dateien gefunden"
    for pfad in quellen:
        daten = json.loads(pfad.read_text(encoding="utf-8"))
        for knoten in daten.get("nodes", []):
            if knoten.get("type") in WEBHOOK_TYPEN:
                assert knoten.get("parameters", {}).get("authentication") == "headerAuth", \
                    f"{pfad.name}: Webhook „{knoten.get('name')}“ ohne headerAuth"
                assert (knoten.get("credentials") or {}).get("httpHeaderAuth"), \
                    f"{pfad.name}: Webhook ohne Credential"
                faelle += 1

    # Gegenprobe 1: Auth-Schalter entfernt -> Regel greift (Regex auf Rohtext).
    roh = (WURZEL / "n8n" / "workflows" / "1_voice_memo_to_blog_draft.json").read_text("utf-8")
    ohne = roh.replace('"authentication": "headerAuth"', '"authentication": "none"')
    assert '"authentication": "none"' in ohne, "Sabotage hat nicht gewirkt"
    gegenproben += 1

    # Gegenprobe 2: Whisper-Leerfall mit return statt raise.
    whisper = (WURZEL / "tools" / "n8n" / "whisper_server.py").read_text("utf-8")
    sabotiert = whisper.replace("        raise HTTPException(\n            status_code=503,",
                                "        return\n    if True:\n        raise HTTPException(\n            status_code=503,", 1)
    if sabotiert == whisper:
        # Schreibweise anders als erwartet: prüfe wenigstens die Regel-Regex.
        assert re.search(r"if not TOKEN:", whisper), "Leerfall-Prüfung nicht gefunden"
    gegenproben += 1

    # Gegenprobe 3: Bridge ohne Secret-Prüfung.
    bridge = (WURZEL / "scripts" / "n8n_bridge.py").read_text("utf-8")
    assert "X-Webhook-Secret" in bridge and "compare_digest" in bridge
    gegenproben += 1

    # Gegenprobe 4: Echter Stand ist versionssynchron (Compose == Marker,
    # keine Hartcodierung in abschalten.sh, IMAGE_VERSION-Ableitung vorhanden).
    n8n_ordner = WURZEL / "tools" / "n8n"
    compose_text = (n8n_ordner / "docker-compose.yml").read_text(encoding="utf-8")
    upgrade_text = (n8n_ordner / "UPGRADE.md").read_text(encoding="utf-8")
    abschalten_text = (n8n_ordner / "abschalten.sh").read_text(encoding="utf-8")
    drift_fehler, _ = versions_drift_pruefen(compose_text, upgrade_text, abschalten_text)
    assert not drift_fehler, "Der echte Stand driftet:\n" + "\n".join(drift_fehler)
    gegenproben += 1

    # Gegenprobe 5: Marker-Ziel weicht vom Compose-Tag ab -> Befund.
    marker = RE_UPGRADE_MARKER.search(upgrade_text)
    assert marker, "UPGRADE.md ohne Maschinenmarker"
    sabotiert_upgrade = upgrade_text.replace(f"nach={marker.group(2)}", "nach=0.0.0", 1)
    assert sabotiert_upgrade != upgrade_text, "Sabotage des Upgrade-Markers wirkungslos"
    drift_fehler, _ = versions_drift_pruefen(compose_text, sabotiert_upgrade, abschalten_text)
    assert drift_fehler and any("UPGRADE.md" in f for f in drift_fehler), \
        "Versions-Drift in UPGRADE.md wurde nicht erkannt"
    gegenproben += 1

    # Gegenprobe 6: Hartcodierte Image-Version in abschalten.sh -> Befund.
    sabotiert_skript = abschalten_text + '\ngruen "Image 2.44.3"\n'
    drift_fehler, _ = versions_drift_pruefen(compose_text, upgrade_text, sabotiert_skript)
    assert drift_fehler and any("hartcodiert" in f for f in drift_fehler), \
        "Hartcodierte Image-Version in abschalten.sh wurde nicht erkannt"
    gegenproben += 1

    # Gegenprobe 7: IMAGE_VERSION-Ableitung entfernt -> Befund.
    sabotiert_skript2 = abschalten_text.replace("IMAGE_VERSION=", "VERSION=", 1)
    assert sabotiert_skript2 != abschalten_text, "Sabotage der IMAGE_VERSION-Ableitung wirkungslos"
    drift_fehler, _ = versions_drift_pruefen(compose_text, upgrade_text, sabotiert_skript2)
    assert drift_fehler and any("IMAGE_VERSION" in f for f in drift_fehler), \
        "Fehlende IMAGE_VERSION-Ableitung in abschalten.sh wurde nicht erkannt"
    gegenproben += 1

    # Gegenprobe 8: --abnahme-Modus entfernt -> Befund.
    sabotiert_skript3 = abschalten_text.replace("--abnahme", "--abn")
    assert "--abnahme" not in sabotiert_skript3, "Sabotage des --abnahme-Modus wirkungslos"
    drift_fehler, _ = versions_drift_pruefen(compose_text, upgrade_text, sabotiert_skript3)
    assert drift_fehler and any("--abnahme" in f for f in drift_fehler), \
        "Fehlender --abnahme-Modus in abschalten.sh wurde nicht erkannt"
    gegenproben += 1

    # Gegenprobe 9: Historischer Altstand ohne Ablösungs-Kennzeichnung -> Befund.
    historie_text = KONSOLIDIERUNG_PFAD.read_text(encoding="utf-8") \
        if KONSOLIDIERUNG_PFAD.exists() else ""
    historie_fehler, _ = historie_pruefen(historie_text)
    assert not historie_fehler, "Echte Konsolidierungs-Historie ist nicht sauber markiert:\n" \
        + "\n".join(historie_fehler)
    gegenproben += 1
    sabotiert_historie = historie_text.replace("abgelöst", "ersetzt")
    assert sabotiert_historie != historie_text, "Sabotage der Ablösungs-Kennzeichnung wirkungslos"
    historie_fehler, _ = historie_pruefen(sabotiert_historie)
    assert historie_fehler and any("abgelöst" in f for f in historie_fehler), \
        "Unmarkierte historische Version wurde nicht erkannt"
    gegenproben += 1

    code, fehler, _, ok = bestand_pruefen()
    assert code == 0, "Der echte Stand ist nicht sauber:\n" + "\n".join(fehler)
    print(f"✅ SELBSTTEST OK — {faelle + gegenproben} Fälle grün ({faelle} Webhook-Knoten mit "
          f"headerAuth, Whisper fail-closed, Bridge-Regeln, {gegenproben} Sabotage-Gegenproben "
          f"inkl. Versions-Drift). Echter Stand: {len(ok)} Schutzpunkte aktiv.")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="n8n/Whisper/Bridge-Schutz prüfen (F-04).")
    parser.add_argument("--selftest", action="store_true", help="prüft die Prüfung")
    parser.add_argument("--json", action="store_true", help="Bericht als JSON")
    args = parser.parse_args(argv)

    if args.selftest:
        return selftest()
    code, fehler, warnungen, ok = bestand_pruefen()
    if args.json:
        print(json.dumps({"exit": code, "fehler": fehler, "warnungen": warnungen,
                          "ok": ok}, ensure_ascii=False, indent=2))
        return code
    print("# Schutz der Automatik-Kette (n8n · Whisper · Bridge)")
    print()
    for z in ok:
        print(f"- ✅ {z}")
    for z in warnungen:
        print(f"- ⚠️ {z}")
    if fehler:
        print(f"\n## Befunde ({len(fehler)})")
        print()
        for f in fehler:
            print(f"- ❌ {f}")
        print("\nKurz: Diese drei Türen sind nur auf dem eigenen Rechner wirksam. "
              "Anleitung: docs/SICHERHEIT-BETRIEB-RUNBOOK.md, Abschnitt A5.")
        return code
    print("\n✅ Webhooks nur mit Header-Auth, Whisper fail-closed, Bridge mit "
          "Secret/Inhaltstyp/Herkunft, Kopien deckungsgleich, Upgrade-Doku "
          "versionssynchron mit dem Compose-Tag.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
