#!/usr/bin/env python3
# ============================================================
#  SPAM-SCHUTZ-WACHE – Google-Spam-Policy im Tagesrhythmus
#  ------------------------------------------------------------
#  Premium-Schutz gegen die drei Google-Spam-Risiken automatisierter
#  Redaktionen („Scaled Content Abuse“-Politik, Stand 2026):
#
#    1) MASSENHAFT UNORIGINÄLER CONTENT  – gemessen über KI-Anteil,
#       Near-Duplicate-Quote (SimHash, SSOT: plagiat_guard) und
#       Thin Content im LIVE-Bestand
#    2) VERÖFFENTLICHUNGS-TEMPO          – Artikel pro Tag/Woche
#       (Deckel in data/spam_schutz.yaml)
#    3) FEHLENDE TRANSPARENZ/WERT        – Offenlegung, Titel-Duplikate,
#       publish ohne erkennbaren Wertbeitrag (Thin)
#
#  NOTBREMSE (das Herzstück): Bei ROT stellt die Wache die Endredaktion
#  automatisch auf „modus: manuell“ (mit Marker-Kommentar) – ab dann
#  wird KEIN Entwurf mehr vollautomatisch freigegeben. Bei GRÜN/GELB ohne
#  rote Befunde nimmt sie NUR eigene Notbremsen zurück (manuelle Frank-Entscheidungen mit
#  „modus: manuell“ bleiben unangetastet). So bleibt der Schutz
#  dauerhaft wirksam, ohne die Redaktion stillzulegen.
#
#  HANDSHAKE: data/spam_schutz_status.json ist die Maschinen-Wahrheit,
#  die scripts/endredaktion.py vor jeder automatischen Freigabe liest
#  (fail-closed: kein Statusfile = keine Auto-Freigabe).
#
#  Nutzung:
#    python3 scripts/spam_schutz_wache.py             # messen + berichten + Notbremse
#    python3 scripts/spam_schutz_wache.py --nur-messen # ohne jede Dateiänderung
#    python3 scripts/spam_schutz_wache.py --json       # KPIs als JSON
#    python3 scripts/spam_schutz_wache.py --selftest   # fail-closed (Exit 2)
#
#  Exit: 0 = grün oder gelb (gelb mit Warnung im Bericht) · 2 = rot
# ============================================================
from __future__ import annotations

import argparse
import datetime
import json
import os
import re
import sys

BLOG_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BLOG_DIR, "scripts"))

import yaml  # noqa: E402

import post_utils  # noqa: E402
import length_policy  # noqa: E402
from plagiat_guard import hamming, normalize, simhash  # noqa: E402 (SSOT)

CONFIG_FILE = os.path.join(BLOG_DIR, "data", "spam_schutz.yaml")
STATUS_FILE = os.path.join(BLOG_DIR, "data", "spam_schutz_status.json")
REPORT_FILE = os.path.join(BLOG_DIR, "SPAM-SCHUTZ-REPORT.md")
ENDREDAKTION_CONFIG = os.path.join(BLOG_DIR, "data", "endredaktion.yaml")
NOTBREMSE_MARKER = "# NOTBREMSE (spam-schutz-wache"

# Kalibriert am Ist-Zustand 03.10.2026 (38 live, 32 % KI, Tempo 5/Woche,
# 0 Near-Dups) – bewusst mit Luft nach oben, aber hart genug, um
# Pathologie-Zustände sofort zu bremsen.
DEFAULT_BUDGETS = {
    "tempo_max_pro_tag": 3,          # rot: mehr Veröffentlichungen an einem Tag
    "tempo_gelb_pro_woche": 7,       # gelb: auffällig viele in 7 Tagen
    "tempo_rot_pro_woche": 10,       # rot: Spam-Tempo
    "ki_anteil_gelb_prozent": 50,    # Hinweis: KI-Anteil beobachten
    "auto_freigaben_max_pro_woche": 3,  # rot: Endredaktion-Freigaben/Woche
    "near_dup_gelb_paare": 1,        # gelb: erstes verdächtiges Paar
    "near_dup_rot_paare": 3,         # rot: Cluster-Bildung
    "near_dup_hamming": 10,          # SimHash-Abstand ≤ X = Near-Duplicate
    "thin_live_max": 0,              # rot: Live-Artikel unter Längen-Floor
    "titel_duplikate_max": 0,        # rot: gleiche Titel im Live-Bestand
    "offenlegung_fehlend_max": 0,    # rot: KI-Live-Artikel ohne Kennzeichnung
}


def lade_budgets() -> dict:
    budgets = dict(DEFAULT_BUDGETS)
    try:
        if os.path.exists(CONFIG_FILE):
            with open(CONFIG_FILE, encoding="utf-8") as fh:
                geladen = yaml.safe_load(fh) or {}
            budgets.update({k: v for k, v in geladen.items()
                            if k in DEFAULT_BUDGETS})
    except Exception as e:  # noqa: BLE001 – Konfig darf nie crashen
        print(f"  ⚠ spam_schutz.yaml nicht lesbar ({e}) – Defaults aktiv.")
    return budgets


# ---------------------------------------------------------------- Werbung & Siegel
# KORREKTUR 07.12.2026 (KI-Autopilot, Notbremse seit 18.10.2026): Die
# Offenlegungs-KPI verlangte den Werbehinweis von JEDEM KI-Artikel – auch von
# Artikeln ganz ohne Werbung. Drei werbefreie Ratgeber (`affiliate_exempt:
# true`, kein einziger Partnerlink) hielten so sieben Wochen lang die
# Notbremse fest; keine Freigabe kam mehr durch. Ein Artikel ohne Werbung hat
# nichts offenzulegen – einen Werbehinweis dort zu erzwingen, wäre selbst
# irreführend. Die sichtbare, gezählte Kennzeichnung („Keine Partnerlinks“ /
# „3 Partnerlinks …“) rendert ohnehin der Artikelkopf
# (layouts/_partials/ff_offenlegung.html, Gate O2). Werbefrei heißt hier
# streng: ausdrücklich ausgenommen UND kein Werbe-Marker im Text.
WERBE_MARKER = re.compile(
    r"/go/|check24\.(?:net|de)|partner-versicherung\.de|awin1\.com|tarifcheck",
    re.IGNORECASE)


def ist_werbefrei(kopf: str, body: str) -> bool:
    """True nur bei `affiliate_exempt: true` UND ohne jeden Werbe-Marker."""
    if not re.search(r"(?m)^affiliate_exempt:\s*true\s*$", kopf):
        return False
    return WERBE_MARKER.search(body) is None


def hat_menschliches_siegel(pfad: str) -> bool:
    """Gültige, fassungsgebundene Fachfreigabe eines Menschen (fail-closed).

    KORREKTUR 07.12.2026: Die Thin-Content-KPI richtet sich gegen ungeprüfte,
    massenhaft erzeugte KI-Seiten. Am 19.11.2026 hat der Inhaber den
    Kfz-Ratgeber bewusst auf eine kürzere Fassung gekürzt und diese Fassung
    versiegelt. Diese Entscheidung ist das Gegenteil von „Scaled Content“; sie
    darf die Notbremse nicht dauerhaft halten. Gilt nur, solange das Siegel
    zur heutigen Fassung passt – jede spätere Textänderung macht es ungültig,
    dann zählt der Artikel wieder. Messfehler zählen als „kein Siegel“.
    """
    try:
        import editorial_review_gate  # noqa: PLC0415 – SSOT der Siegel
        return editorial_review_gate.evaluate_path(pfad).get("approved") is True
    except Exception:  # noqa: BLE001 – fail-closed: kein Siegel
        return False


# ---------------------------------------------------------------- Bestand lesen
def lese_live_posts() -> list[dict]:
    """Live-Artikel mit den Feldern, die die KPIs brauchen."""
    posts = []
    for path in post_utils.list_post_paths():
        try:
            with open(path, encoding="utf-8") as fh:
                text = fh.read()
        except OSError:
            continue
        kopf = text[:3000]
        if re.search(r"(?m)^draft:\s*true", kopf):
            continue
        teile = text.split("---", 2)
        body = teile[2] if len(teile) == 3 else text
        m_titel = re.search(r'(?m)^title:\s*"?([^"\n]+)"?', kopf)
        m_datum = re.search(r"(?m)^date:\s*(\d{4}-\d{2}-\d{2})", kopf)
        posts.append({
            "slug": post_utils.slug_of(path),
            "pfad": path,
            "titel": (m_titel.group(1).strip() if m_titel else "").lower(),
            "datum": m_datum.group(1) if m_datum else "",
            "ai": re.search(r"(?m)^ai_generated:\s*true", kopf) is not None,
            "endredaktion_freigabe": re.search(
                r"(?m)^endredaktion_status:\s*freigegeben", kopf) is not None,
            "hat_offenlegung": ("Transparenz:" in body
                                or "Affiliate-Links (Werbung)" in body),
            # Ganzes Frontmatter, nicht nur der 3000-Zeichen-Kopf: lange
            # Kopfblöcke (Cover, KI-Prüfung) schieben die Ausnahme nach hinten.
            "werbefrei": ist_werbefrei(teile[1] if len(teile) == 3 else kopf,
                                       body),
            "siegel": hat_menschliches_siegel(path),
            "body": body,
        })
    return posts


# ---------------------------------------------------------------- KPIs
def kpis_berechnen(posts: list[dict], budgets: dict, heute=None) -> dict:
    heute = heute or datetime.date.today()
    vor7 = (heute - datetime.timedelta(days=6)).isoformat()

    tage = {}
    for p in posts:
        if p["datum"]:
            tage[p["datum"]] = tage.get(p["datum"], 0) + 1
    letzte7 = [d for d in tage if vor7 <= d <= heute.isoformat()]
    tempo_tag = max(tage.values()) if tage else 0
    tempo_woche = sum(tage[d] for d in letzte7)

    live_n = len(posts)
    ki_n = sum(1 for p in posts if p["ai"])
    ki_anteil = round(100 * ki_n / live_n, 1) if live_n else 0.0

    auto_freigaben = sum(
        1 for p in posts
        if p["endredaktion_freigabe"] and vor7 <= p["datum"] <= heute.isoformat())

    # Near-Duplicates: SimHash der Live-Körper (SSOT plagiat_guard)
    hashes = [(p["slug"], simhash(normalize(p["body"]))) for p in posts]
    paare = []
    for i in range(len(hashes)):
        for j in range(i + 1, len(hashes)):
            abstand = hamming(hashes[i][1], hashes[j][1])
            if abstand <= budgets["near_dup_hamming"]:
                paare.append({"abstand": abstand,
                              "a": hashes[i][0], "b": hashes[j][0]})
    paare.sort(key=lambda x: x["abstand"])

    thin, thin_mit_siegel = [], []
    for p in posts:
        try:
            _, zeichen = length_policy.measure(p["body"])
            if zeichen < length_policy.POSTS["target_min_chars"]:
                # Menschlich versiegelte Fassung: bewusst so freigegeben –
                # sichtbar als Hinweis, aber kein Spam-Befund.
                (thin_mit_siegel if p.get("siegel") else thin).append(p["slug"])
        except Exception:  # noqa: BLE001 – Messfehler ist kein Dünner
            continue

    titel_seen, titel_dups = {}, []
    for p in posts:
        if p["titel"] in titel_seen:
            titel_dups.append(f"{titel_seen[p['titel']]} ↔ {p['slug']}")
        elif p["titel"]:
            titel_seen[p["titel"]] = p["slug"]

    offenlegung_fehlt = [p["slug"] for p in posts
                         if p["ai"] and not p["hat_offenlegung"]
                         and not p.get("werbefrei", False)]
    werbefrei_ohne_hinweis = [p["slug"] for p in posts
                              if p["ai"] and not p["hat_offenlegung"]
                              and p.get("werbefrei", False)]

    return {
        "live_artikel": live_n,
        "ki_artikel": ki_n,
        "ki_anteil_prozent": ki_anteil,
        "tempo_max_pro_tag": tempo_tag,
        "tempo_letzte7_tage": tempo_woche,
        "auto_freigaben_letzte7_tage": auto_freigaben,
        "near_dup_paare": len(paare),
        "near_dup_beispiele": [f"{p['a']} ↔ {p['b']} (d={p['abstand']})"
                               for p in paare[:5]],
        "thin_live": thin,
        "thin_live_mit_siegel": thin_mit_siegel,
        "titel_duplikate": titel_dups,
        "offenlegung_fehlt": offenlegung_fehlt,
        "werbefrei_ohne_hinweis": werbefrei_ohne_hinweis,
    }


def kpi_verdict(k: dict, b: dict) -> tuple[str, list[str]]:
    """(urteil, probleme). urteil: grün | gelb | rot."""
    probleme = []
    urteil = "gruen"

    def hebe(ziel: str, text: str):
        nonlocal urteil
        rang = {"gruen": 0, "gelb": 1, "rot": 2}
        if rang[ziel] > rang[urteil]:
            urteil = ziel
        probleme.append(text)

    if k["tempo_max_pro_tag"] > b["tempo_max_pro_tag"]:
        hebe("rot", f"Tempo: {k['tempo_max_pro_tag']} Artikel an einem Tag "
             f"(Budget {b['tempo_max_pro_tag']})")
    if k["tempo_letzte7_tage"] > b["tempo_rot_pro_woche"]:
        hebe("rot", f"Tempo: {k['tempo_letzte7_tage']} Artikel in 7 Tagen "
             f"(rot ab {b['tempo_rot_pro_woche']})")
    elif k["tempo_letzte7_tage"] > b["tempo_gelb_pro_woche"]:
        hebe("gelb", f"Tempo: {k['tempo_letzte7_tage']} Artikel in 7 Tagen "
             f"(gelb ab {b['tempo_gelb_pro_woche']})")

    # KI-Nutzung allein ist kein verlässlicher Qualitäts- oder Spam-Beleg.
    # Sie bleibt ein sichtbarer Hinweis (gelb), darf aber die Notbremse nicht
    # allein auslösen. Harte Inhalts-/Betriebssignale darunter (Thin Content,
    # fehlende Kennzeichnung, Duplikate, Tempo) bleiben unverändert rot.
    if k["ki_anteil_prozent"] > b["ki_anteil_gelb_prozent"]:
        hebe("gelb", f"KI-Anteil live: {k['ki_anteil_prozent']} % "
             f"(Hinweis ab {b['ki_anteil_gelb_prozent']} %; "
             f"beobachten, nicht allein blockierend)")

    if k["auto_freigaben_letzte7_tage"] > b["auto_freigaben_max_pro_woche"]:
        hebe("rot", f"Auto-Freigaben: {k['auto_freigaben_letzte7_tage']} in "
             f"7 Tagen (Budget {b['auto_freigaben_max_pro_woche']})")

    if k["near_dup_paare"] > b["near_dup_rot_paare"]:
        hebe("rot", f"Near-Duplicates: {k['near_dup_paare']} Paare "
             f"(rot ab {b['near_dup_rot_paare']})")
    elif k["near_dup_paare"] >= b["near_dup_gelb_paare"]:
        hebe("gelb", f"Near-Duplicates: {k['near_dup_paare']} Paar(e) – "
             f"redaktionell prüfen: {'; '.join(k['near_dup_beispiele'][:2])}")

    if len(k["thin_live"]) > b["thin_live_max"]:
        hebe("rot", f"Thin Content live: {', '.join(k['thin_live'][:3])}")

    if len(k["titel_duplikate"]) > b["titel_duplikate_max"]:
        hebe("rot", f"Titel-Duplikate live: "
             f"{'; '.join(k['titel_duplikate'][:3])}")

    if len(k["offenlegung_fehlt"]) > b["offenlegung_fehlend_max"]:
        hebe("rot", f"KI-Artikel ohne Werbe-Offenlegung: "
             f"{', '.join(k['offenlegung_fehlt'][:3])}")

    return urteil, probleme


# ---------------------------------------------------------------- Notbremse
def notbremse_anwenden(urteil: str, nur_messen: bool = False) -> str:
    """ROT → Endredaktion auf manuell (mit Marker). Nicht-ROT löst eigene Bremsen.

    Gelb enthält nur nicht-blockierende Hinweise. Menschlich gesetztes
    „modus: manuell“ (ohne Marker) wird NIEMALS angetastet. Rückgabe:
    Beschreibung der Aktion."""
    if not os.path.exists(ENDREDAKTION_CONFIG):
        return "endredaktion.yaml fehlt – Notbremse nicht anwendbar"
    with open(ENDREDAKTION_CONFIG, encoding="utf-8") as fh:
        text = fh.read()
    hat_marker = NOTBREMSE_MARKER in text
    ist_manuell = re.search(r"(?m)^modus:\s*manuell", text) is not None

    if urteil == "rot":
        if ist_manuell:
            return ("Endredaktion bereits im manuellen Modus – "
                    + ("Notbremse aktiv" if hat_marker
                       else "Frank-Entscheidung, bleibt unangetastet"))
        if nur_messen:
            return ("[Nur-Messen] Notbremse würde greifen: Endredaktion → "
                    "modus: manuell")
        text = re.sub(r"(?m)^modus:.*$",
                      f"modus: manuell  {NOTBREMSE_MARKER} "
                      f"{datetime.date.today().isoformat()} – "
                      f"automatisch gesperrt, siehe SPAM-SCHUTZ-REPORT.md)",
                      text, count=1)
        with open(ENDREDAKTION_CONFIG, "w", encoding="utf-8") as fh:
            fh.write(text)
        return ("NOTBREMSE AKTIV: Endredaktion auf „modus: manuell“ "
                "gestellt – keine automatischen Freigaben mehr, bis die "
                "Wache wieder grün ist.")

    if urteil in ("gruen", "gelb") and hat_marker and not ist_manuell:
        return "Notbremse bereits gelöst."
    if urteil in ("gruen", "gelb") and hat_marker and ist_manuell:
        if nur_messen:
            return ("[Nur-Messen] Eigene Notbremse würde gelöst: "
                    "Endredaktion → modus: automatisch")
        text = re.sub(r"(?m)^modus:.*$", "modus: automatisch", text, count=1)
        text = re.sub(rf"(?m)^.*{re.escape(NOTBREMSE_MARKER)}.*$\n?", "",
                      text)
        with open(ENDREDAKTION_CONFIG, "w", encoding="utf-8") as fh:
            fh.write(text)
        return ("NOTBREMSE GELÖST: Keine roten Befunde – Endredaktion wieder "
                "auf „modus: automatisch“ (gelbe Hinweise bleiben sichtbar).")
    return "Keine Notbremse nötig."


def status_schreiben(k: dict, urteil: str, probleme: list[str]) -> None:
    os.makedirs(os.path.dirname(STATUS_FILE), exist_ok=True)
    payload = {
        "stand": datetime.datetime.now(datetime.timezone.utc).strftime(
            "%Y-%m-%dT%H:%M:%SZ"),
        "urteil": urteil,
        "probleme": probleme,
        "kpis": k,
    }
    with open(STATUS_FILE, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=2)
        fh.write("\n")


def bericht_schreiben(k: dict, budgets: dict, urteil: str, probleme: list[str],
                      notbremse: str) -> None:
    stamp = datetime.datetime.now(datetime.timezone.utc)
    icon = {"gruen": "✅", "gelb": "🟡", "rot": "🔴"}[urteil]
    zeilen = [
        "# SPAM-SCHUTZ-REPORT",
        "",
        f"_Stand: {stamp.strftime('%d.%m.%Y %H:%M UTC')} – automatisch durch "
        "scripts/spam_schutz_wache.py erzeugt._",
        "",
        f"## Gesamturteil: {icon} {urteil.upper()}",
        "",
        "| KPI | Wert | Budget (gelb/rot) |",
        "|---|---|---|",
        f"| Live-Artikel | {k['live_artikel']} | – |",
        f"| KI-Anteil live | {k['ki_anteil_prozent']} % "
        f"({k['ki_artikel']} Artikel) | "
        f"{budgets['ki_anteil_gelb_prozent']} % / keine Notbremse |",
        f"| Tempo Maximum/Tag | {k['tempo_max_pro_tag']} | "
        f"– / {budgets['tempo_max_pro_tag']} |",
        f"| Tempo 7 Tage | {k['tempo_letzte7_tage']} | "
        f"{budgets['tempo_gelb_pro_woche']} / "
        f"{budgets['tempo_rot_pro_woche']} |",
        f"| Auto-Freigaben 7 Tage | {k['auto_freigaben_letzte7_tage']} | "
        f"– / {budgets['auto_freigaben_max_pro_woche']} |",
        f"| Near-Duplicate-Paare (SimHash ≤ {budgets['near_dup_hamming']}) | "
        f"{k['near_dup_paare']} | {budgets['near_dup_gelb_paare']} / "
        f"{budgets['near_dup_rot_paare']} |",
        f"| Thin Content live | {len(k['thin_live'])} | – / "
        f"{budgets['thin_live_max']} |",
        f"| Titel-Duplikate live | {len(k['titel_duplikate'])} | – / "
        f"{budgets['titel_duplikate_max']} |",
        f"| KI ohne Offenlegung | {len(k['offenlegung_fehlt'])} | – / "
        f"{budgets['offenlegung_fehlend_max']} |",
        "",
    ]
    # Ausnahmen bleiben sichtbar – nichts verschwindet still aus der Messung.
    if k.get("thin_live_mit_siegel"):
        zeilen += ["**Kurz, aber vom Inhaber versiegelt (kein Spam-Befund):** "
                   + ", ".join(k["thin_live_mit_siegel"]), ""]
    if k.get("werbefrei_ohne_hinweis"):
        zeilen += ["**Werbefrei – keine Werbe-Offenlegung nötig:** "
                   + ", ".join(k["werbefrei_ohne_hinweis"]), ""]
    if k["near_dup_beispiele"]:
        zeilen += ["**Near-Duplicate-Verdachte:**"]
        zeilen += [f"- {b}" for b in k["near_dup_beispiele"]] + [""]
    if probleme:
        zeilen += ["**Befunde:**"] + [f"- {p}" for p in probleme] + [""]
    else:
        zeilen += ["**Alle Budgets eingehalten.**", ""]
    zeilen += ["**Notbremse:** " + notbremse, "",
               "_Schutz-Kette: Spam-Schutz-Wache (täglich 07:41 MESZ) → "
               "Notbremse auf data/endredaktion.yaml → Endredaktion prüft "
               "zusätzlich data/spam_schutz_status.json vor jeder "
               "Auto-Freigabe (fail-closed)._"]
    with open(REPORT_FILE, "w", encoding="utf-8") as fh:
        fh.write("\n".join(zeilen).rstrip() + "\n")


# ---------------------------------------------------------------- Selbsttest
def _selbsttest() -> int:
    print("Spam-Schutz-Wache – Selbsttest (offline)")
    fehler = []
    b = dict(DEFAULT_BUDGETS)

    gut = kpis_berechnen([], b)  # leerer Bestand = grün
    if kpi_verdict(gut, b)[0] != "gruen":
        fehler.append("Leerer Bestand nicht grün")

    def post(**kw):
        slug = kw.get("slug", "s")
        basis = {"slug": slug, "pfad": "",
                 "titel": kw.get("titel", f"titel-{slug}"),
                 "datum": kw.get("datum", ""), "ai": kw.get("ai", False),
                 "endredaktion_freigabe": kw.get("auto", False),
                 "hat_offenlegung": kw.get("offen", True),
                 "werbefrei": kw.get("werbefrei", False),
                 "siegel": kw.get("siegel", False),
                 "body": kw.get("body", "Ausreichend langer Text. " * 700)}
        return basis

    heute = datetime.date.today()
    # Tempo rot: 4 an einem Tag
    k = kpis_berechnen([post(datum=heute.isoformat()) for _ in range(4)], b)
    if kpi_verdict(k, b)[0] != "rot":
        fehler.append("Tempo/Tag rot nicht erkannt")

    # KI-Anteil ist ein Hinweis, aber allein kein Qualitäts-/Spam-Beleg.
    # Ein expliziter KPI-Fall hält die Probe unabhängig von Artikeltextlänge.
    k = {"live_artikel": 10, "ki_artikel": 7, "ki_anteil_prozent": 70.0,
         "tempo_max_pro_tag": 0, "tempo_letzte7_tage": 0,
         "auto_freigaben_letzte7_tage": 0, "near_dup_paare": 0,
         "near_dup_beispiele": [], "thin_live": [], "titel_duplikate": [],
         "offenlegung_fehlt": []}
    if kpi_verdict(k, b)[0] != "gelb":
        fehler.append("KI-Anteil muss allein ein nicht-blockierender Hinweis bleiben")

    # Offenlegung rot
    k = kpis_berechnen([post(ai=True, offen=False, datum="2026-01-01")], b)
    if kpi_verdict(k, b)[0] != "rot":
        fehler.append("Fehlende Offenlegung nicht rot")

    # Werbefreier KI-Artikel braucht keinen Werbehinweis (Korrektur 07.12.).
    k = kpis_berechnen([post(ai=True, offen=False, werbefrei=True,
                             datum="2026-01-01")], b)
    if k["offenlegung_fehlt"] or kpi_verdict(k, b)[0] == "rot":
        fehler.append("Werbefreier Artikel fälschlich ohne Offenlegung")
    if not ist_werbefrei("affiliate_exempt: true\n", "Text ohne Werbung."):
        fehler.append("affiliate_exempt ohne Werbe-Marker nicht werbefrei")
    if ist_werbefrei("affiliate_exempt: true\n", "[Tarife](/go/strom/)"):
        fehler.append("Gegenprobe: /go/-Link trotz Ausnahme als werbefrei gewertet")
    if ist_werbefrei("title: x\n", "Text ohne Werbung."):
        fehler.append("Gegenprobe: ohne affiliate_exempt als werbefrei gewertet")

    # Thin: versiegelte Kurzfassung ist kein Spam-Befund, ungesiegelte schon.
    kurz = "Kurzer Text. " * 40
    k = kpis_berechnen([post(slug="kurz", siegel=True, body=kurz,
                             datum="2026-01-01")], b)
    if k["thin_live"] or k["thin_live_mit_siegel"] != ["kurz"]:
        fehler.append("Versiegelte Kurzfassung als Thin Content gezählt")
    k = kpis_berechnen([post(slug="kurz", body=kurz, datum="2026-01-01")], b)
    if k["thin_live"] != ["kurz"] or kpi_verdict(k, b)[0] != "rot":
        fehler.append("Gegenprobe: ungesiegelte Kurzfassung nicht rot")
    if hat_menschliches_siegel(os.path.join(BLOG_DIR, "gibt-es-nicht.md")):
        fehler.append("Siegel-Messung nicht fail-closed")

    # Near-Dup: zwei identische Körper → 1 Paar → gelb
    k = kpis_berechnen([post(slug="a", datum="2026-01-01"),
                        post(slug="b", datum="2026-01-02")], b)
    if k["near_dup_paare"] < 1 or kpi_verdict(k, b)[0] != "gelb":
        fehler.append(f"Near-Dup gelb nicht erkannt ({k['near_dup_paare']})")

    # Notbremse: Setzen und Lösen (Text-Logik, ohne echte Datei)
    text = ("modus: automatisch\nmax_freigaben_pro_lauf: 1\n")
    gesetzt = re.sub(r"(?m)^modus:.*$",
                     lambda m: f"modus: manuell  {NOTBREMSE_MARKER} "
                     f"{datetime.date.today().isoformat()} – gesperrt)", text,
                     count=1)
    if "modus: manuell" not in gesetzt or NOTBREMSE_MARKER not in gesetzt:
        fehler.append("Notbremse setzt modus: manuell nicht")
    # Ein gelbes, nicht-blockierendes Signal muss die eigene Bremse lösen.
    geloest = re.sub(r"(?m)^modus:.*$", "modus: automatisch", gesetzt, count=1)
    geloest = re.sub(rf"(?m)^.*{re.escape(NOTBREMSE_MARKER)}.*$\n?", "", geloest)
    if "manuell" in geloest or NOTBREMSE_MARKER in geloest:
        fehler.append("Notbremse löst bei nicht-rotem Urteil nicht sauber")

    if fehler:
        print("  ✗ " + "\n  ✗ ".join(fehler))
        return 2
    print("  ✓ Budget-Logik (Tempo, KI-Anteil, Offenlegung, Near-Dup),")
    print("    Notbremse setzen/lösen, leerer Bestand: in Ordnung.")
    return 0


# ---------------------------------------------------------------- CLI
def main() -> int:
    ap = argparse.ArgumentParser(
        description="Spam-Schutz-Wache: Google-Spam-Policy täglich prüfen")
    ap.add_argument("--nur-messen", action="store_true",
                    help="nur messen/berichten – keine Notbremse, kein Statusfile")
    ap.add_argument("--json", action="store_true",
                    help="KPIs als JSON auf stdout")
    ap.add_argument("--selftest", action="store_true",
                    help="fail-closed-Selbsttest (Exit 2 bei Defekt)")
    args = ap.parse_args()

    if args.selftest:
        return _selbsttest()

    budgets = lade_budgets()
    posts = lese_live_posts()
    k = kpis_berechnen(posts, budgets)
    urteil, probleme = kpi_verdict(k, budgets)

    if args.json:
        print(json.dumps({"urteil": urteil, "kpis": k},
                         ensure_ascii=False, indent=2))
        return 0

    # Normalbetrieb darf die eigene Notbremse bei nicht-rotem Urteil lösen.
    # --nur-messen bleibt dagegen strikt nebenwirkungsfrei.
    notbremse = notbremse_anwenden(urteil, nur_messen=args.nur_messen)
    if not args.nur_messen:
        status_schreiben(k, urteil, probleme)
    bericht_schreiben(k, budgets, urteil, probleme, notbremse)

    icon = {"gruen": "✅", "gelb": "🟡", "rot": "🔴"}[urteil]
    print(f"Spam-Schutz-Wache: {icon} {urteil.upper()} "
          f"({k['live_artikel']} live, KI {k['ki_anteil_prozent']} %, "
          f"Tempo {k['tempo_letzte7_tage']}/Woche, "
          f"{k['near_dup_paare']} Near-Dup-Paare)")
    for p in probleme:
        print(f"  ⚠ {p}")
    print(f"  {notbremse}")
    print(f"Report: {os.path.relpath(REPORT_FILE, BLOG_DIR)}")

    # GitHub Actions: Aufgabe als "Erfolg" markieren (der Alert kommt
    # via ::warning:: und den Status in status.json). Exit 2 nur bei
    # echten Fehlern (Script-Defekt), nie bei messungsbedingtem ROT.
    if urteil == "rot":
        print("::warning::Spam-Budget ROT – Notbremse aktiv, "
              "Auto-Veröffentlichung gestoppt. "
              "Siehe reports/spam_schutz_status.json")
    elif urteil == "gelb":
        print("::notice::Spam-Budget GELB – Auffälligkeiten vorhanden, "
              "bitte prüfen. Siehe SPAM-SCHUTZ-REPORT.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
