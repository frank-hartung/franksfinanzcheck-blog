#!/usr/bin/env python3
"""publish_gate.py – Harte Vor-Publish-Kontrolle (13.08.2026)

Betriebsregel (Frank, 13.08.2026, erweitert 14.08.2026): Zukünftige Artikel
werden nur dann tatsächlich live geschaltet, wenn sie NEUN automatische
Prüfungen bestehen:

  1. check_length.py          – Zeichenlänge Premium (Floor 10.000, Optimum 12.000–18.000)
  2. seo_audit.py              – Title/Description-Länge, Wortzahl, Alt-Texte,
                                  Sitemap-Konsistenz
  3. affiliate_profi_check.py  – A1-A8: Offenlegung, E-E-A-T-Feld, interne
                                  Links, Schema.org, Affiliate-Dichte,
                                  Trust-Box, Autor, CTA-Vorhandensein
  4. affiliate_integrity_gate.py – AI1-AI4: strukturell vollständige CTA-
                                  Markdown-Links, nur registrierte /go/-
                                  Redirects (keine rohen Partner-URLs),
                                  Text-Plausibilität an der CTA, UND Render-
                                  Beweis (Link erscheint tatsächlich im
                                  gebauten HTML unter public/, nicht nur im
                                  Markdown-Quelltext). Grund: Vorfall
                                  14.08.2026, bei dem 8 Live-Artikel
                                  beschädigte CTA-Boxen hatten, die von den
                                  ersten drei Prüfungen NICHT erkannt wurden
                                  (siehe Kopfkommentar in
                                  affiliate_integrity_gate.py).
  5. affiliate_intent_guard.py  – IW0-IW9: liefert jeder Affiliate-Link das
                                  Angebot, das Anker, CTA-Satz und Artikel-
                                  thema versprechen? (Auftrag Frank
                                  19.09.2026: „Ein Besucher mit konkreter
                                  Kaufabsicht darf niemals auf einem anderen
                                  Produkt landen." Deterministische Heilung
                                  läuft mit; was bleibt, blockiert.)
  6. offenlegung_gate.py        – O1-O7: trägt die gebaute Seite ihre
                                  artikelgenaue Werbekennzeichnung VOR dem
                                  ersten Partnerlink, mit gezählter Zahl,
                                  richtigen Partnern, Pflichtangaben und Weg
                                  zur Offenlegung? (Auftrag Frank 28.09.2026
                                  aus dem ZEIT-Vergleich: „artikelgenau und
                                  noch sichtbarer – dauerhaft". Vorher konnte
                                  ein Artikel mit falscher oder fehlender
                                  Kennzeichnung live gehen, weil niemand die
                                  Kennzeichnung gegen das Ergebnis prüfte.)
  7. faktenfrische.py           – artikelgenaue Erst- und Folgeprüfung:
                                  Jeder Kandidat braucht einen nachweisbaren,
                                  noch gültigen `faktencheck` aus der Recherche-
                                  kette. Ein fehlender oder überfälliger
                                  Faktenstand darf nie bis zur Scorecard/
                                  Veröffentlichung durchgereicht werden.
  8. editorial_review_gate.py   – YMYL-Freigabe für Baufinanzierung,
                                  Altersvorsorge, Kredite und Versicherungen:
                                  Autor, Prüfer/Quellenbasis, Prüfdatum,
                                  geprüfte Zahlen, Änderungsgrund, nächster
                                  Review sowie ein fassungsgebundener Hash.
                                  Frühe Affiliate-CTAs und veraltete
                                  „Stand 2024"-Angaben blockieren ebenfalls.
  9. duplikat_guard.py          – D1–D6: kein Absatz-/Sektions-Duplikat
                                  im Kandidaten oder gegen den Live-Bestand.
                                  Dieselbe Collector-Funktion speist die
                                  Release-Scorecard; ein Fund kann damit nie
                                  erst NACH einem grünen Publish-Gate auftreten.
 10. check_uniqueness.py        – U1/U2: Einzigartigkeit auf Phrasenebene
                                  (Issue #714, 12.10.2026). D3/D4 misst ganze
                                  Absätze (Ratio ≥ 0,85); zwei Artikel, die
                                  denselben Gesetzes-Absatz mit getauschtem
                                  Produktwort tragen, liegen darunter – und
                                  wurden am 12.10. erst vom TAGESAUDIT (7-Gramm,
                                  ≥ 5 Phrasen) als „kritisch" gemeldet, sieben
                                  Stunden nach dem Deploy. Jetzt liest das Gate
                                  dieselbe Messung (kandidaten_befunde) wie
                                  das Audit: U1 = ≥ 5 gleiche 7-Wort-Phrasen
                                  mit einem auslieferbaren Artikel oder Mit-
                                  Kandidaten, U2 = Titel-Zwilling am selben
                                  Slug-Tag. Kein Heiler: Welche Passage bleibt,
                                  entscheidet die Redaktion.

Läuft NACH der bestehenden Qualitäts-/Selbstheilungs-Kette (Rechtschreibung,
Meta-Optimierung, interne Verlinkung, affiliate_profi_check --fix, …) und
NACH quality_score.py (das bereits Rechtschreibung/Struktur/Einzigartigkeit
etc. bewertet) – aber VOR dem Deploy-Trigger. Ein Artikel muss also sowohl
den aggregierten Qualitäts-Score als auch dieses harte Gate bestehen, um
wirklich live zu gehen.

WICHTIG: Damit seo_audit.py und affiliate_profi_check.py echte Ergebnisse
liefern (sie lesen z. T. aus public/), MUSS vor diesem Skript ein
`hugo --minify` gelaufen sein.

Wirkung bei Nicht-Bestehen (13.08.2026, "so wenig wie möglich zu tun"-
Betriebsregel): Der betroffene Artikel wird NICHT mehr auf `draft: true`
zurückgestuft (das hätte einen Entwurf hinterlassen, den jemand von Hand
fertigstellen müsste), sondern komplett VERWORFEN – Content-Datei und
generierte Cover-Bilder werden gelöscht. Es entsteht kein Artefakt, das
Aufmerksamkeit braucht. Der nächste Cron-Lauf (mehrere pro Publikationstag)
versucht automatisch ein neues Thema.

Geprüft werden nur Artikel, die HEUTE erzeugt wurden (Ordner-Datumspräfix)
und aktuell auf draft:false stehen – also genau die Kandidaten, die dieser
Lauf gerade live schalten würde.

Exit-Code: immer 0 (das Gate degradiert nie den ganzen Workflow – es
verwirft nur einzelne Artikel). Mit --strict: Exit 1, falls mindestens
1 Artikel verworfen wurde (nützlich für CI-Sichtbarkeit/Statistik).

Nutzung:
  python3 scripts/publish_gate.py             # anwenden (Default)
  python3 scripts/publish_gate.py --dry-run   # nur anzeigen, nichts ändern
  python3 scripts/publish_gate.py --strict    # Exit 1 bei Zurückstufung
"""
import datetime
import glob
import json
import os
import re
import subprocess
import sys
from pathlib import Path

BLOG_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
POSTS_DIR = os.path.join(BLOG_DIR, "content", "posts")

# Harte Textverständnis-Regeln (SSOT für Gate UND Vor-Schreib-Prüfung).
# Seit dem Vorfall WF-54C4/#607 steht die Liste auf Modulebene: Der
# Publikations-Vertrag (scripts/publikations_vertrag.py) prüft Textänderungen
# VOR dem Schreiben gegen genau diese Namen – würde er eine eigene Kopie
# führen, könnte eine Regel im Gate hart sein und in der Schreibwache fehlen
# (genau die Bauart, die am 05.10.2026 einen Live-Artikel mit „In diesem
# Beitrag…“ und Flesch 44,3 durch die KI-Redaktion gelassen hat).
HARTE_REGELN = {
    "R2-KEYWORD-DUMP", "R3-TERMINOLOGIE",
    "R5-ABSATZ-HART", "R7-INTRO-FORMEL",
    "R8-URL-LEERZEICHEN", "R8-NESTED-LINK",
    "R9-KLEBEWORT", "R10-DOPPELWORT",
    "R11-JAHRESZAHL-SPLIT", "R12-ZAHL-RUINE",
    "R13-DATUM-PUNKT", "R14-MARKER-RUINE",
    "R15-PHRASEN-DOPPEL",
    # R17 (05.10.2026, Nachtrag #585): maschinell verstümmelte
    # Keyword-Einsetzungen („die gasrechnung senken um bis zu 15 %
    # senken") sind nie veröffentlichungsfähig. Die Lesbarkeitsnote
    # sieht sie nicht – sie misst Satzlängen, keine Grammatik.
    "R17-KEYWORD-KASUS", "R17-KEYWORD-DOPPEL",
    # R16 (02.10.2026, Issue #521): Prompt-Echo im Artikeltext und
    # in den Meta-Feldern. Der Entwurf vom 02.10. trug „TITLE: …“
    # im Fließtext, in der description UND im Pinterest-Text –
    # gestoppt hat ihn nur zufällig die Zeichenlänge.
    "R16-PROMPT-ECHO", "R16-PROMPT-ECHO-META",
}

DRY_RUN = "--dry-run" in sys.argv
STRICT = "--strict" in sys.argv


def todays_live_candidates():
    """Slugs, die dieser Lauf gerade live schalten würde:
      (1) NEUE Artikel: Ordner-Präfix = heute, aktuell draft:false
      (2) Re-Queue-Promotions (26.08.2026): Frontmatter-Datum = heute,
          Ordner-Präfix bleibt alt (stabile URLs/Covers) – die zählen
          ebenfalls als "heute live geschaltet" und müssen das Gate
          ebenso bestehen."""
    today = datetime.date.today().isoformat()
    candidates = []
    for path in glob.glob(os.path.join(POSTS_DIR, "*", "index.md")):
        slug = os.path.basename(os.path.dirname(path))
        content = open(path, encoding="utf-8").read()
        if re.search(r"^draft:\s*true", content, re.M):
            continue
        if slug.startswith(today):
            candidates.append(slug)
            continue
        m = re.search(r"(?m)^date:\s*[\"']?(\d{4}-\d{2}-\d{2})", content)
        if m and m.group(1) == today:
            candidates.append(slug)
    return candidates


def title_integrity_failures(candidates):
    """Cover-Text-Komplettheit (26.08.2026): Titel mit R5-Verstoß
    (vermutlich unvollständig/abgebrochen) dürfen nicht live gehen –
    der Cover-Text würde unvollständig abgebildet.

    Rückgabe: Set der Slugs mit R5-Verstoß. Die Haupt-Schleife entscheidet
    anhand des Ordner-Präfixes, was passiert:
      NEUE Artikel (Präfix = heute) → Verwurf (Betriebsregel 13.08.2026),
      Re-Queue-Posts (alter Ordner) → draft (Content bleibt erhalten)."""
    from check_titles import check_title
    failed = set()
    for slug in candidates:
        path = os.path.join(POSTS_DIR, slug, "index.md")
        if not os.path.exists(path):
            continue
        content = open(path, encoding="utf-8").read()
        m = re.search(r'^title:\s*["\']?(.+?)["\']?\s*$', content, re.M)
        if not m:
            continue
        issues = check_title(m.group(1))
        if any(rule == "R5" for rule, _ in issues):
            failed.add(slug)
    return failed


def _run_json(cmd):
    """Führt ein Prüfskript aus und extrahiert den JSON-Block aus stdout.

    Die Skripte drucken unterschiedlich viel Klartext vor dem JSON (manche
    gar keinen, manche mehrere Zeilen) und formatieren das JSON teils
    einzeilig, teils mit indent=2 über mehrere Zeilen (z. B. seo_audit.py,
    das dabei auch verschachtelte '{'-Zeilen enthält). Robuste Lösung: von
    vorne die erste Zeile suchen, ab der der REST von stdout komplett als
    JSON geparst werden kann.
    """
    proc = subprocess.run(
        [sys.executable] + cmd, cwd=BLOG_DIR,
        capture_output=True, text=True, check=False,
    )
    lines = proc.stdout.splitlines()
    for i, line in enumerate(lines):
        if not line.strip().startswith("{"):
            continue
        blob = "\n".join(lines[i:])
        try:
            return json.loads(blob)
        except json.JSONDecodeError:
            continue
    return None


def check_length_failures():
    """Slugs mit 'zu-kurz'/'zu-lang' (hartes Kriterium; 'unter/ueber-optimum'
    ist nur ein Hinweis, kein Ausschlussgrund)."""
    data = _run_json(["scripts/check_length.py", "--json"])
    if not data:
        return set(), "check_length.py: keine Auswertung möglich"
    failed = {
        item["slug"] for item in data.get("items", [])
        if item.get("status") in ("zu-kurz", "zu-lang")
    }
    return failed, None


def seo_audit_failures():
    """Slugs mit score_issues > 0 (harte SEO-Mängel; 'tips' sind nur
    Empfehlungen und blockieren nicht)."""
    data = _run_json(["scripts/seo_audit.py", "--json"])
    if not data:
        return set(), "seo_audit.py: keine Auswertung möglich (public/ gebaut?)"
    # Kandidaten werden überall im Publish-Gate als nackte Slugs geführt.
    # `seo_audit.py` lieferte historisch nur "<slug>.md"; dadurch griff die
    # Mitgliedschaftsprüfung in main() nie und das SEO-Gate war faktisch
    # wirkungslos. Neue Ausgaben tragen `slug`, Legacy-Ausgaben werden sauber
    # normalisiert (Page-Bundle und Einzeldatei-Post).
    failed = set()
    for detail in data.get("details", []):
        if detail.get("score_issues", 0) <= 0:
            continue
        slug = detail.get("slug") or str(detail.get("file") or "")
        if slug.endswith(".md"):
            slug = slug[:-3]
        if slug:
            failed.add(slug)
    sitemap_issues = [s for s in data.get("sitemap_issues", []) if s]
    return failed, ("; ".join(sitemap_issues) if sitemap_issues else None)


def _fachbefunde(candidates=None, queue_path=None, decisions_path=None):
    """Rohmaterial für F4/F4b: offene Fachbefunde, Register, Verfolgbarkeit."""
    import faktenfrische_befund_ledger as ledger
    wanted = set(candidates) if candidates is not None else None
    qp = Path(queue_path) if queue_path else Path(BLOG_DIR) / "data" / "faktenfrische_queue.json"
    dp = Path(decisions_path) if decisions_path else Path(BLOG_DIR) / "data" / "faktenfrische_entscheidungen.yaml"
    register = ledger.rueckfall_register_ids()
    for entry in ledger.offene_befunde(qp, dp):
        if wanted is not None and entry["slug"] not in wanted:
            continue
        grund = ledger.ohne_textanker(entry)
        # Register unbekannt (None) → verfolgbar: im Zweifel blockiert der
        # Befund weiter, statt still freigegeben zu werden (fail-closed).
        verfolgbar = (not grund) or register is None or str(entry.get("id")) in register
        yield entry, verfolgbar


def fakten_befund_failures(candidates=None, *, queue_path=None, decisions_path=None,
                           nur_verfolgbar: bool = False):
    """Offene Fachbefunde blockieren unabhängig vom Faktenalter (#912).

    ``nur_verfolgbar=True`` lässt Befunde ohne Textanker aus – sie kann kein
    Regelwerk zu Ende bringen (Entscheidung 27.12.2026). Sie sind damit NICHT
    erledigt: `fakten_befund_ohne_anker()` weist sie als eigene Warnung aus
    (Check `F4b-befund-ohne-anker`), und der Deploy-Pfad benutzt weiter die
    volle Liste (Default `False`), damit ein Kandidat mit ankerlosem Befund
    nicht ungeprüft live geht.
    """
    try:
        failed = {}
        for entry, verfolgbar in _fachbefunde(candidates, queue_path, decisions_path):
            if nur_verfolgbar and not verfolgbar:
                continue
            failed.setdefault(entry["slug"], []).append(
                f"{entry['id']} ({entry['typ']}): {entry['text']}")
        return failed, None, False
    except Exception as exc:
        return {}, f"Fachbefund-Ledger nicht beweisbar: {exc}", True


def fakten_befund_ohne_anker(candidates=None, *, queue_path=None, decisions_path=None):
    """Die nicht abarbeitbaren Befunde – als Material für die Warnung F4b.

    Rückgabe ``(befunde {slug: [texte]}, werkzeugfehler)``. Ein Fehler hier
    darf nie als „keine ankerlosen Befunde“ durchgehen.
    """
    try:
        ohne = {}
        for entry, verfolgbar in _fachbefunde(candidates, queue_path, decisions_path):
            if verfolgbar:
                continue
            ohne.setdefault(entry["slug"], []).append(
                f"{entry['id']} ({entry['typ']}): {entry['text']}")
        return ohne, None
    except Exception as exc:
        return {}, f"Fachbefunde ohne Textanker nicht beweisbar: {exc}"


def _versiegelter_review_takt(art, stichtag):
    """Prüfqueue #826: F1-Takt eines versiegelten YMYL-Artikels.

    Ein versiegelter Hochrisiko-Artikel bekommt von der Faktenfrische keinen
    neuen `faktencheck`-Stempel mehr („Faktenfrische schreibt nicht – Review-
    Termin gibt den Takt vor“, faktenfrische.py/#826). Das faktencheck-
    Intervall würde dadurch dauerrot bleiben, obwohl die Fachfreigabe durch
    die Wiedervorlage des Freigabeblocks gedeckt ist. Diese Funktion stellt
    den einen fehlenden Fall her: bei Versiegelung ist der Takt die
    `wiedervorlage` des `redaktionelle_pruefung`-Blocks.

    Rückgabe: ``None``  – kein Versiegelten-Fall (rohe Intervall-Regel gilt),
              ``"frisch"``  – Wiedervorlage noch nicht erreicht (F1 grün),
              ``"faellig"`` – Wiedervorlage erreicht/überschritten (F1 rot).

    Fail-closed: ohne lesbarer Datei, ohne echtes Siegel/status-Feld, ohne
    Hochrisiko-Einstufung, ohne Wiedervorlage oder bei jedem Fehler gilt
    weiterhin die rote faktencheck-Regel – im Zweifel blockiert, nie grün.
    """
    pfad = art.get("pfad") if isinstance(art, dict) else None
    if not pfad:
        return None
    try:
        skripte = os.path.join(BLOG_DIR, "scripts")
        if skripte not in sys.path:
            sys.path.insert(0, skripte)
        import editorial_review_gate as erg
        geschuetzt, grund = erg.automatic_write_protected_grund(pfad)
        if not geschuetzt:
            return None
        if not (grund == "siegel" or str(grund).startswith("status:")):
            return None  # datei_fehlt/unlesbar → rohe Regel (fail-closed)
        fm, _, _ = erg.load_article(pfad)
        if erg.inferred_risk(fm) != erg.RISK_HIGH:
            return None
        review = fm.get("redaktionelle_pruefung") or {}
        # Review-Termin: SSOT-Feld `naechste_pruefung` (Freigabe-Block);
        # `wiedervorlage` nur als Fallback für abweichende Schreibweisen.
        wv = str(review.get("naechste_pruefung")
                 or review.get("wiedervorlage") or "").strip()[:10]
        if not wv:
            return None  # ohne Review-Termin gilt fail-closed das Intervall
        return "frisch" if datetime.date.fromisoformat(wv) > stichtag else "faellig"
    except Exception:  # noqa: BLE001 – im Zweifel die rote Intervall-Regel
        return None


def faktenfrische_failures(candidates=None, stichtag=None):
    """Faktenstand der Veröffentlichungskandidaten fail-closed prüfen.

    Die Release-Scorecard hatte am 05.10.2026 zwei bereits `draft: false`
    gesetzte Artikel mit „Erstrecherche – noch nie faktengeprüft“ entdeckt
    (WF-54C4 / #583). Die Faktenfrische lief bis dahin nur als best-effort
    Schreibschritt in der Content-Engine; fiel die Recherche aus oder traf
    ihr Budget nicht den neuen Artikel, konnte der Publish-Pfad trotzdem
    weiterlaufen. Damit gab es zwei Wahrheiten: Publish-Gate grün, Scorecard
    rot.

    Diese Funktion ist der gemeinsame Collector für beide Stellen. Sie liest
    ausschließlich die SSOT-Intervalle und Frontmatter, schreibt nichts und
    liefert dieselbe Matrix wie ``faktenfrische.py``:

      ({slug: [Gründe]}, Warnung|None, Werkzeugfehler_bool)

    Ein nicht lesbarer Kandidat oder ein nicht ladbarer Recherche-Vertrag ist
    ein Werkzeugfehler – niemals ein grünes „keine Funde“. Kandidaten mit
    fehlendem oder überfälligem `faktencheck` bleiben als dokumentierter
    Review-Hold erhalten; der Inhalt wird nicht gelöscht.

    PRÜFQUEUE #826 (versiegelte YMYL-Freigaben): Für Artikel mit gültigem
    Siegel/status-Feld und Hochrisiko-Einstufung ist der `faktencheck`-Stempel
    per Design unbewegbar (die Faktenfrische schreibt sie nicht). Hier gibt
    deshalb der Review-Termin den Takt vor – die `wiedervorlage` des
    Freigabeblocks. Ohne Wiedervorlage oder bei jedem Lesefehler gilt weiter
    fail-closed die rohe Intervall-Regel (siehe ``_versiegelter_review_takt``).
    """
    try:
        sys.path.insert(0, os.path.join(BLOG_DIR, "scripts"))
        import faktenfrische
        cfg = faktenfrische.lade_config()
    except Exception as exc:  # noqa: BLE001 – Veröffentlichung fail-closed
        return {}, ("Faktenfrische nicht beweisbar: Recherche-Vertrag/Modul "
                    f"nicht ladbar ({exc})"), True

    wanted = set(candidates) if candidates is not None else None
    stichtag = stichtag or datetime.date.today()
    failed = {}
    gesehen = set()
    try:
        for art in faktenfrische.alle_artikel("posts"):
            slug = str(art.get("slug") or "").strip()
            if not slug or (wanted is not None and slug not in wanted):
                continue
            gesehen.add(slug)
            status = faktenfrische.faelligkeit(art, cfg, stichtag)
            if status.get("faellig"):
                takt = _versiegelter_review_takt(art, stichtag)
                if takt == "frisch":
                    continue
                if takt == "faellig":
                    failed[slug] = [
                        "Versiegelte YMYL-Freigabe: Wiedervorlage überschritten "
                        "– keine Veröffentlichung ohne aktuelle Fachprüfung"
                    ]
                    continue
                failed[slug] = [
                    f"{status.get('grund', 'Faktencheck fällig')} "
                    "– keine Veröffentlichung ohne aktuellen Beleg"
                ]
    except Exception as exc:  # noqa: BLE001 – auch Parserfehler sind Beweisfehler
        return {}, f"Faktenfrische nicht auswertbar: {exc}", True

    if wanted is not None:
        fehlende = sorted(wanted - gesehen)
        if fehlende:
            return {}, ("Faktenfrische konnte Kandidat(en) nicht laden: "
                        + ", ".join(fehlende)), True
    return failed, None, False


def affiliate_profi_failures():
    """Slugs mit verbleibenden A1-A8-Problemen nach der --fix-Kette."""
    data = _run_json(["scripts/affiliate_profi_check.py", "--json"])
    if not data:
        return {}, "affiliate_profi_check.py: keine Auswertung möglich (public/ gebaut?)"
    per_slug = {}
    for code, slug, msg in data.get("problems", []):
        per_slug.setdefault(slug, []).append(f"{code}: {msg}")
    return per_slug, None


def affiliate_integrity_failures(candidates=None):
    """Slugs mit strukturell defekten/nicht gerenderten CTA-Boxen (14.08.2026,
    4. hartes Kriterium – siehe scripts/affiliate_integrity_gate.py).

    Läuft im --dry-run-Modus, da hier NUR geprüft wird: Heilung für
    Bestandsdaten passiert separat in bestand_gate.py; ein druckfrischer
    Kandidat, der hier durchfällt, wird stattdessen verworfen (Ebene 2:
    neues Thema statt kaputte Links live zu schalten).

    PREMIUM-HÄRTUNG 02.09.2026 (zwei Fehlerbilder, die beide live
    sichtbar waren):

    1) FAIL-CLOSED bei Werkzeugfehlern. Das Gate liefert seit Version 2
       exit_code 2 + `errors`, wenn der RENDER-BEWEIS gar nicht geführt
       werden kann (kein public/, Hugo-Build kaputt, Detektor veraltet).
       Bisher galt: kein JSON = „keine Funde" = Kandidat geht ungeprüft
       live. Genau das verbietet der Dauerauftrag („Veröffentlichung NUR,
       wenn alle Links funktionieren und tatsächlich im Blog erscheinen").
       Jetzt: Beweis unmöglich → alle Kandidaten blockiert (fail-closed),
       mit Klartext-Grund im Log.

    2) KANDIDATEN-BEZUG. `render_problems`/`findings` betreffen den
       GESAMTEN Bestand; das Publish-Gate entscheidet aber pro Kandidat.
       Ohne Filter hätte ein Bestandsschaden (oder ein Phantom-Fund wie
       am 01.09.2026) jeden neuen Artikel mit in den Verwurf gerissen.
       Bestand heilt bestand_gate.py / die tägliche Wache – nie das
       Publish-Gate. Ohne candidates-Argument bleibt das alte Verhalten
       (alles zurückgeben) für bestand_gate.py erhalten.

    Zusätzlich: `--no-build`, damit dieser Prüfpfad nie in einen fremden
    Build-Zustand eingreift (deploy.yml baut bewusst selbst, direkt vorher).

    WICHTIG –Fail-closed heißt „nicht veröffentlichen", NICHT „vernichten":
    Ein Werkzeugfehler (3. Tuple-Wert True) ist KEIN Qualitätsmangel des
    Artikels. main() stoppt deshalb hart, OHNE discard_article()/draft –
    sonst würde ein kaputter Hugo-Build oder ein veralteter Detektor
    tadellose Artikel samt Cover löschen (unwiederbringlich: Rankings,
    Backlinks, Indexierung)."""
    data = _run_json(["scripts/affiliate_integrity_gate.py", "--dry-run", "--json",
                      "--no-build"])
    if not data:
        reason = ("Affiliate-Integrität NICHT beweisbar: "
                  "affiliate_integrity_gate.py lieferte kein Ergebnis "
                  "(fail-closed – kein Kandidat geht ungeprüft live)")
        return {}, reason, True

    if int(data.get("exit_code", 0)) == 2 or data.get("errors"):
        detail = "; ".join(data.get("errors") or ["Beweis nicht geführt (exit_code 2)"])
        reason = (f"Affiliate-Integrität NICHT beweisbar (Werkzeugfehler – "
                  f"fail-closed, kein Kandidat geht ungeprüft live): {detail}")
        return {}, reason, True

    per_slug = {}
    for slug, info in data.get("findings", {}).items():
        if info.get("problems"):
            per_slug[slug] = list(info["problems"])
    for slug, msg in data.get("render_problems", {}).items():
        per_slug.setdefault(slug, []).append(msg)
    if candidates is not None:
        per_slug = {slug: problems for slug, problems in per_slug.items()
                    if slug in set(candidates)}
    return per_slug, None, False


def offenlegung_failures(candidates=None):
    """Gate #6 (28.09.2026): Artikelgenaue Werbekennzeichnung im BUILD.

    Auftrag Frank (ZEIT-Wettbewerbsvergleich „Unabhängigkeit/Kommerz"):
    „Offenlegung artikelgenau und noch sichtbarer – dauerhaft."
    „Dauerhaft" heißt an dieser Stelle: Ein Artikel darf nicht live gehen,
    wenn seine Kennzeichnung fehlt, hinter dem ersten Werbelink steht oder
    etwas anderes behauptet, als gebaut wurde (falsche Zahl, falscher
    Partner). Geprüft wird das gebaute HTML – dieselbe Beweislogik wie
    beim Render-Beweis AI4, gleiche Fail-closed-Regel:

      Werkzeugfehler (kein public/, Detektor veraltet, Register unlesbar)
      → (leer, Grund, True). main() stoppt dann OHNE Verwurf: Ein nicht
      geführter Beweis ist kein Qualitätsmangel des Artikels.

    Rückgabe: ({slug: [befunde]}, warnung|None, werkzeugfehler_bool)
    """
    data = _run_json(["scripts/offenlegung_gate.py", "--json", "--no-report"])
    if not data:
        return {}, ("Offenlegung NICHT beweisbar: offenlegung_gate.py lieferte kein "
                    "Ergebnis (fail-closed – kein Kandidat geht ungeprüft live)"), True

    per_slug = {}
    for b in data.get("befunde", []):
        seite = (b.get("seite") or "").strip("/")
        if not seite.startswith("posts/"):
            continue  # Ratgeber-/Registerbefunde betreffen keinen Kandidaten
        slug = seite.split("/", 1)[1]
        per_slug.setdefault(slug, []).append(f"[{b.get('vertrag')}] {b.get('detail')}")
    if candidates is not None:
        per_slug = {slug: probleme for slug, probleme in per_slug.items()
                    if slug in set(candidates)}
    return per_slug, None, False


def affiliate_intent_failures(candidates=None):
    """Gate #5 (19.09.2026): Intent-Wache IW0–IW9 – liefert der Link das
    versprochene Angebot?

    Auftrag Frank 19.09.2026: „Ein Besucher mit konkreter Kaufabsicht darf
    niemals auf einem anderen Produkt landen als der CTA versprochen hat."
    Fund des Tages: Kfz-Vergleich → /go/haftpflicht/, Girokonto-Artikel →
    /go/kredit/, Kreditkartenvergleich → /go/reisekrankenversicherung/,
    Mietwagen-Ratgeber → /go/kfz-versicherung/, Wohngebäude → /go/hausrat/,
    Flugticket-Ratgeber → /go/mietwagen/, Tagesgeld → C24 ohne Nennung.

    Die Wache heilt deterministisch (kein KI-Rewriting), deshalb läuft sie
    hier MIT Heilung: Ein druckfrischer Kandidat soll nicht wegen eines
    automatisch korrigierbaren Ankers verworfen werden. Was nach der Heilung
    bleibt, ist redaktionell (z. B. ein Vergleichs-Versprechen in Prosa zu
    einem Einzelanbieter-Angebot) und blockiert die Veröffentlichung.

    Rückgabe: (je-Slug-Gründe, Warnung, Werkzeugfehler). Bei Werkzeugfehler
    gilt fail-closed: nichts veröffentlichen, nichts vernichten.
    """
    try:
        sys.path.insert(0, os.path.join(BLOG_DIR, "scripts"))
        import affiliate_intent_guard as aig
    except Exception as exc:  # noqa: BLE001 – Gate darf nie am Wächter scheitern
        return {}, f"Intent-Wache nicht ladbar: {exc}", True

    alt = getattr(aig, "DRY_RUN", False)
    try:
        # Trockenlauf ist ein Beweislauf: Er schreibt weder Report noch Zustand
        # (Betriebsregel „Beweisläufe schreiben nichts"). Der tägliche CI-Lauf
        # ruft die Wache direkt auf und setzt dort den Herzschlag.
        aig.DRY_RUN = bool(DRY_RUN)
        res = aig.run(do_heal=not DRY_RUN)
    except Exception as exc:  # noqa: BLE001
        return {}, f"Intent-Wache lief nicht durch: {exc}", True
    finally:
        aig.DRY_RUN = alt

    if res.get("errors"):
        return {}, "Intent-Wache: " + "; ".join(res["errors"]), True

    per_slug = {}
    for f in res.get("findings", []):
        if not f.get("blocking"):
            continue                     # Hinweise (ehrliches Cross-Selling)
        slug = f.get("slug", "")
        per_slug.setdefault(slug, []).append(
            f"{f.get('code')} Zeile {f.get('line_datei')}: {f.get('problem')}")
    if candidates is not None:
        wanted = set(candidates)
        per_slug = {slug: probs for slug, probs in per_slug.items()
                    if slug in wanted}
    geheilt = res.get("healed_count", 0)
    warn = None
    if geheilt:
        warn = (f"Intent-Wache: {geheilt} Fundstelle(n) deterministisch "
                f"geheilt (Anker/Route/Satz aus dem Intent-Kontrakt)")
        print(f"⚠ {warn}")
    return per_slug, warn, False


def editorial_review_failures(candidates):
    """Gate #7: dokumentierte YMYL-Freigabe statt bloßem Qualitäts-Score.

    Für Hochrisiko-Themen ist ein fehlender/gebrochener Review-Nachweis ein
    fachlicher Blocker. Ein Werkzeugfehler ist davon strikt getrennt: Dann
    stoppt das Publish-Gate fail-closed, vernichtet aber keinen Artikel.

    Rückgabe: ({slug: [befunde]}, warnung, werkzeugfehler,
               {Slugs mit Hochrisiko oder expliziter Reserve-Sperre})
    """
    try:
        sys.path.insert(0, os.path.join(BLOG_DIR, "scripts"))
        import editorial_review_gate as erg
    except Exception as exc:  # noqa: BLE001
        return {}, f"Redaktionelle YMYL-Prüfung nicht ladbar: {exc}", True, set()

    failed = {}
    human_holds = set()
    try:
        for slug in candidates:
            path = os.path.join(POSTS_DIR, slug, "index.md")
            result = erg.evaluate_path(path)
            if result.get("risk") == erg.RISK_HIGH or result.get("reserve_hold"):
                human_holds.add(slug)
            if result.get("blocking"):
                failed[slug] = [
                    f"{finding.get('code')}: {finding.get('detail')}"
                    for finding in result.get("findings", [])
                ] or ["redaktionelle Freigabe nicht nachgewiesen"]
    except Exception as exc:  # noqa: BLE001 - Beweisweg muss fail-closed sein
        return {}, f"Redaktionelle Prüfung lief nicht durch: {exc}", True, human_holds
    return failed, None, False, human_holds


def readability_failures(candidates):
    """Live-Kandidaten mit Lesbarkeits-Score < 75 ODER Flesch unter Floor finden.

    Der Publish-Pfad bewertet bewusst pro Kandidat. Fällt der Prüfer selbst
    aus, gilt fail-closed: kein neuer Artikel darf ungeprüft live gehen.

    WARUM DIE ZWEITE BEDINGUNG (Governance-Report #585, 05.10.2026):
    Das Tor prüfte nur den zusammengesetzten Score. Der ist aber ein Mittel
    aus sechs Teilnoten – ein Flesch-Wert von 47 kostet dort lediglich 20
    Punkte. Ein Artikel konnte also mit 80/100 durch das Tor gehen und
    trotzdem weit unter dem Bestands-Floor (55) liegen. Genau so sind die
    neun Artikel aus #585 live gegangen und haben den Ø des Bestands unter
    das Ziel gezogen: Das Tor war offen, die Bestands-Wache konnte hinterher
    nur noch melden, was sie nicht mehr verhindern durfte.

    Deshalb gilt ab sofort zusätzlich die SSOT-Schwelle aus
    `readability_check`: `NEW_FLESCH_MIN` (60.0). Seit 09.11.2026 ist der
    Bestands-Boden `FLOOR_MIN` DIESELBE Zahl – die frühere Lücke (Boden 55,
    Tor 60) ließ einen Live-Artikel bei Flesch 59,7 als „OK“ durchgehen
    (Schließakte §8). Damit gibt es keine zwei Wahrheiten mehr; ein neuer
    Artikel muss den Durchschnitt über das Ziel (62) heben, nicht über den
    Boden. Die Schwelle wird importiert, nicht kopiert; der `--selftest` des
    Prüfers verteidigt sie gegen stilles Absenken.
    """
    try:
        from readability_check import load_article, analyze, NEW_FLESCH_MIN
    except Exception as exc:
        reason = f"Lesbarkeitsprüfung nicht verfügbar: {exc}"
        return {slug: [reason] for slug in candidates}, None

    failed = {}
    for slug in candidates:
        path = os.path.join(POSTS_DIR, slug, "index.md")
        error = "Lesbarkeitsprüfung lieferte kein Ergebnis"
        try:
            article = load_article(path)
            result = analyze(article) if article else None
        except Exception as exc:
            result = None
            error = f"Lesbarkeitsprüfung nicht auswertbar: {exc}"
        if not result:
            failed[slug] = [error]
            continue
        gruende = []
        if result.get("score", 0) < 75:
            detail = "; ".join(result.get("issues", [])) or "Score unter 75"
            gruende.append(
                f"Lesbarkeits-Score {result.get('score', 0)}/100 (Mindestwert 75): {detail}"
            )
        flesch = result.get("flesch")
        if flesch is None or flesch < NEW_FLESCH_MIN:
            gruende.append(
                f"Flesch {flesch if flesch is not None else 'nicht messbar'} "
                f"(Mindestwert {NEW_FLESCH_MIN:g}) – ein Artikel unter dieser Schwelle "
                "zieht den Bestands-Durchschnitt nach unten (#585)"
            )
        if gruende:
            failed[slug] = gruende
    return failed, None


def textverstaendnis_failures(candidates):
    """Harte R2/R3/R5/R7/R8-URL/R9/R10/R11–R15-Verstöße pro Kandidat finden.

    R4 und R8-Anker bleiben bewusst Review-Hinweise; die deterministisch
    harten Regeln blockieren dagegen jede neue Veröffentlichung. Seit
    #482 blockiert auch die Politur-Ruinen-Familie (R9–R15): Klebe-Wörter,
    Wortdopplungen, zerrissene Jahreszahlen, Zahl-/Datums-Ruinen, Marker-
    Reste und Doppel-Intros sind niemals veröffentlichungsfähig – genau
    diese Defekte sind in der Vergangenheit live gegangen.
    """
    try:
        from textverstaendnis_guard import (
            split_body, load_terminologie, check_article, frontmatter_keywords,
        )
        hard_rules = HARTE_REGELN
        term = load_terminologie()
        failed = {}
        for slug in candidates:
            path = os.path.join(POSTS_DIR, slug, "index.md")
            with open(path, encoding="utf-8") as fh:
                raw = fh.read()
            body = split_body(raw)
            # Frontmatter-Keywords sind Beweislage für R17 (Kleinschreibung
            # eines Keyword-Substantivs reicht dann als einzelner Fund).
            finds = [f for f in check_article(
                os.path.join("content", "posts", slug, "index.md"),
                body, term, frontmatter_keywords(raw)
            ) if f[1] in hard_rules]
            if finds:
                failed[slug] = [f"{rule}: {detail}" for _, rule, detail, _ in finds[:5]]
        return failed, None
    except Exception as exc:
        reason = f"Textverständnisprüfung nicht verfügbar: {exc}"
        return {slug: [reason] for slug in candidates}, None

def duplicate_failures(candidates):
    """Liefert D1–D6-Funde für genau die angefragten Kandidaten.

    Die Duplikat-Wache bleibt Eigentümerin der Erkennung. Dieser schmale,
    schreibfreie Adapter macht ihren Collector zum Teil des harten
    Publish-Gates und der Release-Scorecard. Entscheidend ist die Behandlung
    von D3/D4: Ein Cross-Artikel-Fund wird *beiden* beteiligten Artikeln
    zugeordnet. Der alte Scorecard-Pfad merkte nur den lexikografisch ersten
    Pfad – dadurch konnte ein Kandidat als zweiter Pfad eine andere Ampel
    bekommen als die Wache selbst.

    Rückgabe: ({slug: [detail]}, werkzeugfehler|None). Ein defekter Detektor
    ist kein Qualitätsurteil und wird vom Aufrufer fail-closed behandelt.
    """
    wanted = {str(slug).strip() for slug in candidates if str(slug).strip()}
    if not wanted:
        return {}, None

    try:
        import duplikat_guard

        posts = Path(POSTS_DIR).resolve()
        root = posts.parent.parent
        paths = sorted(posts.glob("*/index.md"))
        paths = [path for path in paths if path.name != "_index.md"]
        findings: dict[str, list[str]] = {}

        def record(rel: str, rule: str, detail: str) -> None:
            slug = Path(rel).parent.name
            if slug not in wanted:
                return
            text = f"{rule}: {detail[:180]}"
            bucket = findings.setdefault(slug, [])
            if text not in bucket:
                bucket.append(text)

        # D1/D2/D5/D6 sind artikelintern: nur Kandidaten brauchen hier
        # einen Befund, der Bestand bleibt Aufgabe der täglichen Scorecard.
        for path in paths:
            if path.parent.name not in wanted:
                continue
            for rel, rule, detail, _pos in duplikat_guard.check_article(
                    path, paths, root=root):
                record(rel, rule, detail)

        # D3/D4 müssen dagegen den gesamten Bestand sehen. Beide Seiten des
        # Paares werden zugeordnet, damit die Reihenfolge der Dateinamen nie
        # darüber entscheidet, welcher Artikel blockiert wird.
        for rel_a, rule, detail, _pos, rel_b in duplikat_guard.check_cross(
                paths, root=root):
            record(rel_a, rule, detail)
            record(rel_b, rule, detail)
        return findings, None
    except Exception as exc:  # noqa: BLE001 – Beweisweg ist fail-closed
        return {}, f"Duplikat-Wache nicht auswertbar: {exc}"


def uniqueness_failures(candidates):
    """Liefert U1/U2-Funde (Einzigartigkeit auf Phrasenebene) je Kandidat.

    Issue #714 (12.10.2026): Zwei Reserve-Artikel passierten dieses Gate und
    wurden sieben Stunden später vom Tagesaudit (`check_uniqueness.py`) als
    kritisch gemeldet – 14 gleiche Sieben-Wort-Phrasen aus einem geteilten
    § 56-TKG-Absatz. Das Gate kannte die Messung nicht: D3/D4 vergleicht
    ganze Absätze, der Qualitäts-Score gewichtet eine kritische Überlappung
    mit −0,01. Dieser schmale, schreibfreie Adapter macht den Collector des
    Audits (`check_uniqueness.kandidaten_befunde`) zum Teil des harten
    Publish-Gates und der Release-Scorecard (RD2-einzigartigkeit) – EINE
    Messregel, kein Fund mehr erst nach dem Deploy.

    Rückgabe: ({slug: [detail]}, werkzeugfehler|None). Der Selbsttest der
    Wache läuft mit: Eine Messung, die sich nicht selbst beweist, ist kein
    Freispruch – der Aufrufer behandelt den Werkzeugfehler fail-closed.
    """
    wanted = [str(slug).strip() for slug in candidates if str(slug).strip()]
    if not wanted:
        return {}, None
    try:
        sys.path.insert(0, os.path.join(BLOG_DIR, "scripts"))
        import check_uniqueness as cu

        fehler = cu.run_selftest()
        if fehler:
            return {}, ("Einzigartigkeits-Wache: Selbsttest rot – "
                        + "; ".join(f.strip() for f in fehler[:2]))
        posts = Path(POSTS_DIR).resolve()
        paths = sorted(str(p) for p in posts.glob("*/index.md"))
        bestand = cu.lade_bestand(paths=paths)
        return cu.kandidaten_befunde(wanted, bestand), None
    except Exception as exc:  # noqa: BLE001 – Beweisweg ist fail-closed
        return {}, f"Einzigartigkeits-Wache nicht auswertbar: {exc}"


def kurzantwort_failures(candidates):
    """Gate-Kontrolle: jeder veröffentlichte Beitrag braucht eine Kurzantwort.

    Hintergrund #1110 (06.11.2026): Der automatische Kadenz-/Titel-/Cover-
    Lauf (Commit `0b55fca`) entfernte die artikelbezogene `kurzantwort` aus
    einem bereits freigegebenen Post, und das Publish-Gate bemerkte es nicht
    – es gab schlicht keine Prüfung für das Frontmatter-Feld. Die
    Metadaten-Wache erkennt den Mangel als M4 („Kurzantwort fehlt“), blockt
    aber nicht; das harte Pre-Publish-Gate ist die letzte Stelle vor dem
    Deploy und darf eine still entfernte Kurzantwort nicht durchwinken.

    Regel: Jeder Kandidat aus `content/posts/` mit `draft: false` braucht ein
    nicht-leeres `kurzantwort` im Frontmatter. Fehlt es, wird der Kandidat
    zurückgestellt – konsistent mit den anderen inhaltlichen Gate-Fällen
    (heutige Neu-Artikel werden wie üblich verworfen, ältere Re-Queue-Posts
    auf `draft` gehalten; der Content bleibt erhalten, die Redaktion ergänzt
    die Kurzantwort und gibt frei).

    Rückgabe: ({slug: [grund]}, None). Ein Werkzeugfehler ist hier nicht
    vorgesehen: das Frontmatter liegt vor und wird zeilenweise gelesen.
    """
    fehlend = {}
    for slug in candidates:
        path = os.path.join(POSTS_DIR, slug, "index.md")
        if not os.path.exists(path):
            continue
        try:
            with open(path, encoding="utf-8") as fh:
                content = fh.read()
        except OSError:
            continue
        match = re.search(r"(?m)^kurzantwort:\s*(.+?)\s*$", content)
        wert = (match.group(1) or "").strip().strip('"').strip("'") if match else ""
        if not wert:
            fehlend[slug] = [
                "Kurzantwort fehlt – veröffentlichte Ratgeber brauchen ein "
                "nicht-leeres `kurzantwort` im Frontmatter (M4, #1110)"
            ]
    return fehlend, None


def quellenbasis_vorhanden(content):
    """Trägt das Frontmatter einen nicht-leeren `quellen:`-Block?

    Die EINE Regel des Quellen-Gates (M4, #1146–#1204) – auch für Vorprüfer
    wie die Endredaktion, damit niemand eine zweite Fassung nachbaut.
    `quellen:` mit Listeninhalt (auch eingerückt) zählt; `quellen: []` und
    ein nacktes `quellen:` ohne Folgetext nicht.
    """
    # REPARATUR 14.12.2026 (Arena #1536): Das Tor erkannte nur EINGERÜCKTE
    # Listenzeilen. YAML erlaubt eine Sequenz aber auch auf derselben Ebene wie
    # der Schlüssel (`quellen:` / `- id: Q1`), und genau so schreibt Hugo sie
    # zulässig. Der Live-Artikel `2026-08-26-kfz-versicherung-…` trug drei
    # Quellen in dieser Form – das Tor sagte „Quellenbasis fehlt“, obwohl die
    # Belegkette im Frontmatter stand. Ein falsch-negatives Tor ist genauso
    # gefährlich wie ein falsch-positives: Es blockiert einen korrekt belegten
    # Artikel. Jetzt zählt die Sequenz in beiden Formen; `quellen: []`,
    # `quellen:` ohne Folgetext und `quellen: null` bleiben erfunden-frei.
    treffer = re.search(
        r"(?m)^quellen:[ \t]*(?P<inline>[^\n#]*)\n"
        r"(?P<block>(?:(?:[ \t]+|-[ \t]+)[^\n]*\n?|\n)*)",
        content,
    )
    wert = (treffer.group("inline").strip() if treffer else "")
    block = (treffer.group("block").strip() if treffer else "")
    hat_liste = bool(block) or wert.startswith("-")
    return hat_liste or wert not in ("", "[]", "null", "~")


def quellen_failures(candidates):
    """Gate-Kontrolle: jeder Kandidat braucht eine belegte Quellenbasis.

    Hintergrund (Nachlauf-Wache #1146 … #1204, 09.–13.11.2026): Nach jedem
    Automatik-Commit meldete die Nachlauf-Wache als Klasse
    „M4: Keine Quelle im Frontmatter (quellen)“ an bereits LIVE gegangenen
    Artikeln – elf Tickets in fünf Tagen, immer derselbe Satz. Der Befund war
    jedes Mal echt: die Metadaten-Wache erkennt ihn, blockt aber nicht (C34),
    und das Publish-Gate hatte für dieses Frontmatter-Feld keine Regel. Ein
    Artikel ohne Quellenbasis konnte also live gehen und fiel der Wache erst
    danach auf.

    Die Schreiber liegen außerhalb dieses Gates und sind belegt:
    `faktenfrische.py` schreibt den kanonischen `quellen:`-Block aus dem
    Recherche-Dossier (`fm_setze_quellen`). Fehlt er, ist die Belegkette
    unvollständig – und ein Ratgeber ohne Belegkette ist auf einem
    Finanzblog keine Frage der Darstellung, sondern der Haftung.

    Regel: Jeder Kandidat mit `draft: false` braucht ein nicht-leeres
    `quellen:` im Frontmatter (Liste mit Inhalt, nicht `quellen: []`).
    Verhalten wie bei der Kurzantwort (#1110): der Kandidat wird
    zurückgestellt, der Text bleibt erhalten, die Redaktion ergänzt die
    Belege und gibt frei. Kein Heiler erfindet Quellen (C15).

    Rückgabe: ({slug: [grund]}, None).
    """
    fehlend = {}
    for slug in candidates:
        path = os.path.join(POSTS_DIR, slug, "index.md")
        if not os.path.exists(path):
            continue
        try:
            with open(path, encoding="utf-8") as fh:
                content = fh.read()
        except OSError:
            continue
        if not re.search(r"(?m)^draft:\s*false\b", content):
            continue
        if not quellenbasis_vorhanden(content):
            fehlend[slug] = [
                "Quellenbasis fehlt – veröffentlichte Ratgeber brauchen einen "
                "nicht-leeren `quellen:`-Block im Frontmatter (M4, #1146–#1204)"
            ]
    return fehlend, None


def r5_self_heal_candidates(candidates):
    """Letzte deterministische Heilung für R5-ABSATZ-HART.

    Hintergrund Issue #286: Re-Queue-Kandidaten wurden vom echten Publish-Gate
    korrekt blockiert, blieben danach aber als `hold` liegen, obwohl die
    Ursache (ein zu langer Fließtext-Absatz) durch den vorhandenen Splitter
    verlustfrei heilbar ist. Das Gate darf solche Artikel nicht veröffentlichen
    *und* nicht dauerhaft parken, wenn die Reparatur beweisbar ist.

    Im Dry-Run wird nichts geschrieben; die eigentliche Ablehnung/Annahme
    entscheidet danach weiterhin `textverstaendnis_failures()`.
    """
    try:
        sys.path.insert(0, os.path.join(BLOG_DIR, "scripts"))
        import r5_absatz_splitter as r5
    except Exception as exc:  # noqa: BLE001 – spätere Textprüfung bleibt fail-closed
        print(f"  ⚠ R5-Absatz-Splitter am Gate nicht verfügbar: {exc}")
        return 0

    healed = 0
    for slug in list(candidates):
        path = os.path.join(POSTS_DIR, slug, "index.md")
        if not os.path.exists(path):
            continue
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        if not r5.hard_r5_findings(text, os.path.join("content", "posts", slug, "index.md")):
            continue
        new_text, splits, warnings = r5.heal_text(text)
        import editorial_review_gate
        blocked = editorial_review_gate.automatic_change_findings(text, new_text)
        if blocked:
            print(f"  ⚠ {slug}: {blocked[0]}")
            continue
        if splits and not DRY_RUN:
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(new_text)
        if splits:
            healed += 1
            suffix = "geheilt" if not DRY_RUN else "würde geheilt"
            print(f"  🧩 {slug}: R5-ABSATZ-HART {suffix} "
                  f"({splits} Absatz-Split(s))")
        for warning in warnings[:3]:
            print(f"  ⚠ {slug}: R5-Split-Warnung: {warning}")
    return healed



def keyword_self_heal_candidates(candidates):
    """PREMIUM-FIX #303: Keyword-Healing als letzte Linie."""
    try:
        import sys, os
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
        # Actually BLOG_DIR already defined in publish_gate, use that
        from pathlib import Path
        import importlib.util, sys
        # Use BLOG_DIR from caller scope – we will inject via closure? Simpler: import via sys.path
        sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
    except Exception:
        pass
    try:
        import keyword_optimizer as ko
        errs = ko._selftest()
        if errs:
            print(f"  ⚠ Keyword-Gate Selftest fehlgeschlagen – keine Heilung: {errs[:2]}")
            return 0
    except Exception as exc:
        print(f"  ⚠ Keyword-Healer am Gate nicht verfügbar: {exc}")
        return 0
    healed = 0
    # BLOG_DIR and POSTS_DIR and DRY_RUN are expected to be in globals of publish_gate
    # We access via globals()
    g = globals()
    BLOG_DIR = g.get("BLOG_DIR")
    POSTS_DIR = g.get("POSTS_DIR")
    DRY_RUN = g.get("DRY_RUN", False)
    import os, re
    for slug in list(candidates):
        path = os.path.join(POSTS_DIR, slug, "index.md")
        if not os.path.exists(path):
            continue
        try:
            with open(path, encoding="utf-8") as fh:
                before = fh.read()
            fm = before.split("---", 2)[1] if before.startswith("---") and before.count("---") >= 2 else ""
            if "draft: true" in fm:
                continue
            if not DRY_RUN:
                changed, actions = ko.heal_article_file(path)
                if changed:
                    healed += 1
                    print(f"  🔑 {slug}: Keyword-Healing {'; '.join(actions[:2])}")
            else:
                # dry-run check
                def get_fm(key, _fm=fm):
                    m = re.search(rf"^{key}:\s*[\"']?(.+?)[\"']?\s*$", _fm, re.M)
                    return m.group(1).strip() if m else ""
                kw_m = re.search(r"^keywords:\s*\[(.*?)\]", fm, re.M)
                if kw_m:
                    kws = [k.strip().strip("\"'") for k in kw_m.group(1).split(",") if k.strip()]
                else:
                    kws = [k.strip().strip("\"'") for k in get_fm("keywords").split(",") if k.strip()]
                if not kws:
                    continue
                body = before.split("---", 2)[2] if len(before.split("---", 2)) == 3 else before
                a = {"file": slug+".md", "path": path, "slug": slug, "title": get_fm("title"), "description": get_fm("description"), "keywords": kws, "body": body}
                res = ko.check_article(a)
                if res["score"] < 100:
                    healed += 1
                    print(f"  🔑 {slug}: würde geheilt (Score {res['score']}) – {res['issues'][:2]}")
        except Exception as exc:
            print(f"  ⚠ {slug}: Keyword-Healing fehlgeschlagen – {exc}")
    return healed


def keyword_failures(candidates):
    """Prüft Kandidaten auf Keyword-Score <60 (kritisch)."""
    try:
        import keyword_optimizer as ko
        errs = ko._selftest()
        if errs:
            reason = f"Keyword-Gate Selftest fehlgeschlagen (fail-closed): {errs[0]}"
            return {slug: [reason] for slug in candidates}, None
    except Exception as exc:
        reason = f"Keyword-Prüfung nicht verfügbar: {exc}"
        return {slug: [reason] for slug in candidates}, None

    failed = {}
    import os, re
    g = globals()
    POSTS_DIR = g.get("POSTS_DIR")
    for slug in candidates:
        path = os.path.join(POSTS_DIR, slug, "index.md")
        if not os.path.exists(path):
            continue
        try:
            content = open(path, encoding="utf-8").read()
            fm = content.split("---", 2)[1] if content.startswith("---") and content.count("---") >= 2 else ""
            body = content.split("---", 2)[2] if len(content.split("---", 2)) == 3 else content

            def get(key, _fm=fm):
                m = re.search(rf"^{key}:\s*[\"']?(.+?)[\"']?\s*$", _fm, re.M)
                return m.group(1).strip() if m else ""

            kw_m = re.search(r"^keywords:\s*\[(.*?)\]", fm, re.M)
            if kw_m:
                kws = [k.strip().strip("\"'") for k in kw_m.group(1).split(",") if k.strip()]
            else:
                kws = [k.strip().strip("\"'") for k in get("keywords").split(",") if k.strip()]

            from post_utils import slug_of
            a = {"file": slug+".md", "path": path, "slug": slug_of(path), "title": get("title"), "description": get("description"), "keywords": kws, "body": body}
            import keyword_optimizer as ko
            res = ko.check_article(a)
            if res["score"] < 60:
                failed[slug] = [f"Keyword-Score {res['score']}/100 (<60 kritisch): {'; '.join(res['issues'][:3])}"]
        except Exception as exc:
            failed[slug] = [f"Keyword-Prüfung nicht auswertbar: {exc}"]
    return failed, None


def discard_article(slug):
    """Löscht einen durchgefallenen Artikel vollständig: Content-Bundle +
    generierte Cover-Bilder (alle Größen/Formate). Kein Artefakt bleibt
    zurück, das jemand von Hand anfassen müsste."""
    import shutil
    import glob as _glob
    bundle_dir = os.path.join(POSTS_DIR, slug)
    if os.path.isdir(bundle_dir):
        shutil.rmtree(bundle_dir)
    # Cover-Varianten: static/images/covers/<slug>.*, .../620/<slug>.*,
    # .../720/<slug>.*, .../webp/<slug>.*, .../avif/<slug>.*
    cover_root = os.path.join(BLOG_DIR, "static", "images", "covers")
    for path in _glob.glob(os.path.join(cover_root, "**", f"{slug}.*"), recursive=True):
        try:
            os.remove(path)
        except OSError:
            pass


def main():
    candidates = todays_live_candidates()
    if not candidates:
        print("Publish-Gate: keine heutigen Live-Kandidaten – nichts zu prüfen.")
        return 0

    print(f"Publish-Gate: {len(candidates)} Kandidat(en) für heute → {candidates}")

    # ============ URL-HYGIENE ALS LETZTE LINIE (PREMIUM-FIX 03.09.2026) ====
    # Kernbefund Mi 02.09.2026: Ein fertiger Artikel scheiterte am harten
    # R8-URL-LEERZEICHEN („…-zu Hause/“ statt „…-zuhause/“) und wurde als
    # „hold“ zurückgestuft → der Tag blieb mit 1 statt 2–3 LIVE-Artikeln.
    # Falls ein Schreibpfad die Heiler in den Workflows umgangen hat, heilt
    # das Gate hier deterministisch NACH (nur eindeutig auflösbare URLs,
    # kein KI-Rewriting) – ein Kandidat wird also nie wegen einer bloßen
    # Leerzeichen-URL verworfen/gehalten.
    try:
        sys.path.insert(0, os.path.join(BLOG_DIR, "scripts"))
        import fix_url_hygiene
        slugs = fix_url_hygiene.collect_slugs()
        healed_any = False
        for slug in list(candidates):
            path = os.path.join(POSTS_DIR, slug, "index.md")
            if not os.path.exists(path):
                continue
            with open(path, encoding="utf-8") as fh:
                text = fh.read()
            new_text, n, _ = fix_url_hygiene.heal_text(text, slugs)
            if n and not DRY_RUN:
                with open(path, "w", encoding="utf-8") as fh:
                    fh.write(new_text)
                healed_any = True
                print(f"  🧹 {slug}: {n} Leerzeichen-URL(s) direkt am Gate geheilt")
        if healed_any:
            candidates = todays_live_candidates()
            print(f"Publish-Gate: Kandidaten nach URL-Heilung → {candidates}")
    except Exception as exc:  # noqa: BLE001 – Gate darf nie am Heiler scheitern
        print(f"  ⚠ URL-Hygiene am Gate nicht verfügbar: {exc}")

    # ============ R5-ABSATZ-HART ALS LETZTE LINIE (#286) =====================
    # Lange Absätze sind kein Grund für dauerhaften Content-Verlust, wenn sie
    # deterministisch an Satzgrenzen teilbar sind. Deshalb heilt das Gate hier
    # direkt VOR der harten Textverständnisprüfung. Bleibt danach noch ein
    # R5-Hart-Fund, blockiert `textverstaendnis_failures()` wie bisher.
    r5_self_heal_candidates(candidates)
    # ============ KEYWORD-GATE ALS LETZTE LINIE (PREMIUM #303) ===========
    # Deterministische Heilung für Keyword-Lücken (Titel/Description/H2/Dichte)
    # vor der harten Prüfung – idempotent, fail-closed, wie alle Gates.
    keyword_self_heal_candidates(candidates)

    today = datetime.date.today().isoformat()
    len_fail, len_warn = check_length_failures()
    seo_fail, seo_warn = seo_audit_failures()
    facts_fail, facts_warn, facts_tool_error = faktenfrische_failures(candidates)
    befund_fail, befund_warn, befund_tool_error = fakten_befund_failures(candidates)
    for slug, gruende in befund_fail.items():
        facts_fail.setdefault(slug, []).extend(gruende)
    facts_tool_error = facts_tool_error or befund_tool_error
    facts_warn = facts_warn or befund_warn
    aff_fail, aff_warn = affiliate_profi_failures()
    integ_fail, integ_warn, integ_tool_error = affiliate_integrity_failures(candidates)
    intent_fail, intent_warn, intent_tool_error = affiliate_intent_failures(candidates)
    offen_fail, offen_warn, offen_tool_error = offenlegung_failures(candidates)
    review_fail, review_warn, review_tool_error, review_human_holds = \
        editorial_review_failures(candidates)
    r5_fail = title_integrity_failures(candidates)
    keyword_fail, keyword_warn = keyword_failures(candidates)
    readability_fail, readability_warn = readability_failures(candidates)
    understanding_fail, understanding_warn = textverstaendnis_failures(candidates)
    duplicate_fail, duplicate_tool_error = duplicate_failures(candidates)
    uniq_fail, uniq_tool_error = uniqueness_failures(candidates)
    kurz_fail, kurz_tool_error = kurzantwort_failures(candidates)
    quellen_fail, quellen_tool_error = quellen_failures(candidates)
    for w in (len_warn, seo_warn, facts_warn):
        if w:
            print(f"⚠ {w}")
    if aff_warn:
        print(f"⚠ {aff_warn}")
    if integ_warn:
        print(f"⚠ {integ_warn}")
    if offen_warn:
        print(f"⚠ {offen_warn}")
    if review_warn:
        print(f"⚠ {review_warn}")
    if keyword_warn:
        print(f"⚠ {keyword_warn}")
    if readability_warn:
        print(f"⚠ {readability_warn}")
    if understanding_warn:
        print(f"⚠ {understanding_warn}")

    # ============ HARTSTOPP BEI WERKZEUGFEHLER (02.09.2026) ============
    # Der Render-Beweis konnte nicht geführt werden (kein public/, Hugo-Build
    # kaputt, Detektor veraltet). Auftrag Frank 14.08.: "Veröffentlichung NUR,
    # wenn alle Links funktionieren und tatsächlich im Blog erscheinen."
    # Also: nichts veröffentlichen – aber auch NICHTS vernichten. Exit 1 bricht
    # den Deploy-Schritt sichtbar ab (alert-on-failure meldet es), die Artikel
    # bleiben unangetastet und gehen beim nächsten Lauf erneut ins Gate.
    if duplicate_tool_error:
        print("\n🛑 DUPLIKAT-WACHE NICHT BEWEISBAR → Publish-Gate stoppt "
              "(fail-closed, kein Artikel wird verworfen oder zurückgestuft):")
        print(f"   {duplicate_tool_error}")
        print("   Diagnose: python3 scripts/duplikat_guard.py --selftest")
        try:
            sys.path.insert(0, os.path.join(BLOG_DIR, "scripts"))
            from audit_log import log_event
            log_event(module="publish_gate", action="duplikat_tool_error",
                      input={"candidates": candidates},
                      output={"reason": duplicate_tool_error}, status="fail_closed")
        except Exception:
            pass
        return 1

    if uniq_tool_error:
        print("\n🛑 EINZIGARTIGKEIT NICHT BEWEISBAR → Publish-Gate stoppt "
              "(fail-closed, kein Artikel wird verworfen oder zurückgestuft):")
        print(f"   {uniq_tool_error}")
        print("   Diagnose: python3 scripts/check_uniqueness.py --selftest")
        try:
            sys.path.insert(0, os.path.join(BLOG_DIR, "scripts"))
            from audit_log import log_event
            log_event(module="publish_gate", action="uniqueness_tool_error",
                      input={"candidates": candidates},
                      output={"reason": uniq_tool_error}, status="fail_closed")
        except Exception:
            pass
        return 1

    if facts_tool_error:
        print("\n🛑 FAKTENFRISCHE NICHT BEWEISBAR → Publish-Gate stoppt "
              "(fail-closed, kein Artikel wird verworfen):")
        print(f"   {facts_warn}")
        print("   Diagnose: python3 scripts/faktenfrische.py --selftest")
        try:
            sys.path.insert(0, os.path.join(BLOG_DIR, "scripts"))
            from audit_log import log_event
            log_event(module="publish_gate", action="faktenfrische_tool_error",
                      input={"candidates": candidates},
                      output={"reason": facts_warn}, status="fail_closed")
        except Exception:
            pass
        return 1

    if review_tool_error:
        print("\n🛑 REDAKTIONELLE YMYL-PRÜFUNG NICHT BEWEISBAR → Publish-Gate "
              "stoppt (fail-closed, kein Artikel wird verworfen):")
        print(f"   {review_warn}")
        print("   Diagnose: python3 scripts/editorial_review_gate.py --selftest")
        try:
            sys.path.insert(0, os.path.join(BLOG_DIR, "scripts"))
            from audit_log import log_event
            log_event(module="publish_gate", action="editorial_review_tool_error",
                      input={"candidates": candidates},
                      output={"reason": review_warn}, status="fail_closed")
        except Exception:
            pass
        return 1

    if intent_tool_error:
        print("\n🛑 AFFILIATE-INTENT NICHT BEWEISBAR → Publish-Gate stoppt "
              "(fail-closed, kein Artikel wird verworfen oder zurückgestuft):")
        print(f"   {intent_warn}")
        print("   Diagnose: python3 scripts/affiliate_intent_guard.py --selftest")
        try:
            sys.path.insert(0, os.path.join(BLOG_DIR, "scripts"))
            from audit_log import log_event
            log_event(module="publish_gate", action="intent_tool_error",
                      input={"candidates": candidates},
                      output={"reason": intent_warn}, status="fail_closed")
        except Exception:
            pass
        return 1

    if offen_tool_error:
        print("\n🛑 OFFENLEGUNG NICHT BEWEISBAR → Publish-Gate stoppt "
              "(fail-closed, kein Artikel wird verworfen oder zurückgestuft):")
        print(f"   {offen_warn}")
        print("   Diagnose: python3 scripts/offenlegung_gate.py --selftest")
        print("             hugo --minify  (die Kennzeichnung wird im Build bewiesen)")
        try:
            sys.path.insert(0, os.path.join(BLOG_DIR, "scripts"))
            from audit_log import log_event
            log_event(module="publish_gate", action="offenlegung_tool_error",
                      input={"candidates": candidates},
                      output={"reason": offen_warn}, status="fail_closed")
        except Exception:
            pass
        return 1

    if integ_tool_error:
        print("\n🛑 AFFILIATE-INTEGRITÄT NICHT BEWEISBAR → Publish-Gate stoppt "
              "(fail-closed, kein Artikel wird verworfen oder zurückgestuft):")
        print(f"   {integ_warn}")
        print("   Diagnose: python3 scripts/affiliate_integrity_gate.py --selftest")
        print("             hugo --minify  (Render-Beweis braucht public/)")
        try:
            sys.path.insert(0, os.path.join(BLOG_DIR, "scripts"))
            from audit_log import log_event
            log_event(module="publish_gate", action="tool_error",
                      input={"candidates": candidates},
                      output={"reason": integ_warn}, status="fail_closed")
        except Exception:
            pass
        return 1

    gated = []
    demoted = []
    editorial_holds = []
    for slug in candidates:
        reasons = []
        if slug in len_fail:
            reasons.append("Zeichenlänge (check_length.py) nicht bestanden")
        if slug in seo_fail:
            reasons.append("SEO-Audit (seo_audit.py) nicht bestanden")
        if slug in facts_fail:
            reasons.append("Faktenfrische nicht bestanden: "
                           + "; ".join(facts_fail[slug]))
        if slug in aff_fail:
            reasons.append("Profi-Affiliate-Check nicht bestanden: " + "; ".join(aff_fail[slug]))
        if slug in integ_fail:
            reasons.append("Affiliate-Link-Integrität nicht bestanden (defekte/nicht gerenderte CTA): "
                            + "; ".join(integ_fail[slug]))
        if slug in offen_fail:
            reasons.append("Werbekennzeichnung nicht bestanden (fehlt, steht hinter dem "
                           "ersten Partnerlink oder nennt falsche Zahl/Partner): "
                           + "; ".join(offen_fail[slug]))
        if slug in intent_fail:
            reasons.append("Affiliate-Intent nicht bestanden (Link liefert ein anderes "
                           "Produkt als Anker/Satz versprechen): "
                            + "; ".join(intent_fail[slug]))
        if slug in review_fail:
            reasons.append("Redaktionelle Freigabe/Sperre nicht bestanden: "
                           + "; ".join(review_fail[slug]))
        if slug in r5_fail:
            reasons.append("Cover-Text-Komplettheit (check_titles R5) nicht bestanden – "
                           "Titel vermutlich unvollständig")
        if slug in keyword_fail:
            reasons.append("Keyword-Gate nicht bestanden: " + "; ".join(keyword_fail[slug]))
        if slug in readability_fail:
            reasons.append("Lesbarkeits-Gate nicht bestanden: " + "; ".join(readability_fail[slug]))
        if slug in understanding_fail:
            reasons.append("Textverständnis-Gate nicht bestanden: " + "; ".join(understanding_fail[slug]))
        if slug in duplicate_fail:
            reasons.append("Redundanz-Gate D1–D6 nicht bestanden: "
                           + "; ".join(duplicate_fail[slug]))
        if slug in uniq_fail:
            reasons.append("Einzigartigkeits-Gate U1–U2 nicht bestanden (gleiche "
                           "Passage/Titel-Zwilling gegen den Bestand, #714): "
                           + "; ".join(uniq_fail[slug]))
        if slug in kurz_fail:
            reasons.append("Kurzantwort-Gate nicht bestanden: "
                           + "; ".join(kurz_fail[slug]))
        if slug in quellen_fail:
            reasons.append("Quellen-Gate nicht bestanden: "
                           + "; ".join(quellen_fail[slug]))

        if reasons:
            if slug in review_human_holds and slug in review_fail:
                # Hochrisiko-Funde UND explizite Reserve-Sperren gehören der
                # Redaktion, auch bei neuen Slugs: Niemals den Text verwerfen.
                # hold bedeutet Entwurf erhalten, keine automatische Re-Queue.
                gated.append((slug, reasons))
                demoted.append(slug)
                editorial_holds.append(slug)
                print(f"  🛑 {slug}: FACHLICHER REVIEW-HOLD → Entwurf bleibt erhalten, "
                      "keine automatische Veröffentlichung")
                for r in reasons:
                    print(f"     - {r}")
                if not DRY_RUN:
                    path = os.path.join(POSTS_DIR, slug, "index.md")
                    try:
                        sys.path.insert(0, os.path.join(BLOG_DIR, "scripts"))
                        import park_state
                        label = ("redaktioneller-hold: "
                                 if any(r.startswith("E20:") for r in review_fail[slug])
                                 else "ymyl-review: ")
                        grund = label + "; ".join(review_fail[slug])
                        if len(grund) > 180:
                            grund = grund[:177] + "…"
                        park_state.hold(path, grund)
                    except Exception as exc:
                        print(f"  ⚠ {slug}: Review-Hold nicht sauber schreibbar ({exc})")
                        content = open(path, encoding="utf-8").read()
                        content = re.sub(r"(?m)^draft:\s*false\s*$",
                                         "draft: true", content, count=1)
                        open(path, "w", encoding="utf-8").write(content)
            elif slug in facts_fail:
                # Faktenrecherche ist kein Grund, einen Artikel zu vernichten:
                # Der Text bleibt als transparenter Hold erhalten und wird erst
                # nach einem erfolgreichen Recherche-/Beleglauf wieder in die
                # Re-Queue gelegt. So kann ein transienter Feed-/API-Ausfall
                # weder live gehen noch Content-Verlust erzeugen.
                gated.append((slug, reasons))
                demoted.append(slug)
                print(f"  🛑 {slug}: FAKTENFRISCHE-HOLD → Entwurf bleibt erhalten, "
                      "keine Veröffentlichung")
                for r in reasons:
                    print(f"     - {r}")
                if not DRY_RUN:
                    path = os.path.join(POSTS_DIR, slug, "index.md")
                    try:
                        sys.path.insert(0, os.path.join(BLOG_DIR, "scripts"))
                        import park_state
                        grund = "faktenfrische: " + "; ".join(facts_fail[slug])
                        if len(grund) > 180:
                            grund = grund[:177] + "…"
                        park_state.hold(path, grund)
                    except Exception as exc:
                        print(f"  ⚠ {slug}: Faktenfrische-Hold nicht sauber schreibbar ({exc})")
                        content = open(path, encoding="utf-8").read()
                        content = re.sub(r"(?m)^draft:\s*false\s*$",
                                         "draft: true", content, count=1)
                        open(path, "w", encoding="utf-8").write(content)
            elif slug.startswith(today):
                # NEUER Artikel: Verwurf (Betriebsregel 13.08.2026:
                # kein Artefakt – der nächste Slot erzeugt frischen Content)
                gated.append((slug, reasons))
                print(f"  🛑 {slug}: WIRD VERWORFEN (kein Artefakt, nächster Lauf versucht neues Thema)")
                for r in reasons:
                    print(f"     - {r}")
                if not DRY_RUN:
                    discard_article(slug)
            else:
                # Re-Dated/Re-Queue-Post (alter Ordner): Content war
                # bereits akzeptiert – NIE löschen. Auf draft zurück-
                # stufen + Re-Queue-Flag entfernen (sonst würde der
                # nächste Slot denselben Post erneut promoten).
                # Frank korrigiert (z. B. den Titel) und gibt frei.
                gated.append((slug, reasons))
                demoted.append(slug)
                print(f"  🛑 {slug}: PRÜFUNG NICHT BESTANDEN (Re-Queue-Post) → draft, Content erhalten")
                for r in reasons:
                    print(f"     - {r}")
                if not DRY_RUN:
                    # park_state.hold() statt Hand-Regex: draft: true,
                    # cadence_wait bewusst WEG – und der Grund bleibt
                    # dokumentiert stehen. Genau das fehlte bisher: ohne
                    # Grund-Feld war "draft ohne cadence_wait" mehrdeutig
                    # (manueller Entwurf? Gate-Hemmung? verlorenes Flag?)
                    # und die Kadenz-Wache konnte die Hemmung nicht von einem
                    # Bug unterscheiden. Jetzt: cadence_guard queue_integrity()
                    # hält diesen Post korrekt zurück und meldet ihn im Report.
                    path = os.path.join(POSTS_DIR, slug, "index.md")
                    try:
                        sys.path.insert(0, os.path.join(BLOG_DIR, "scripts"))
                        import park_state
                        grund = "publish-gate: " + "; ".join(reasons)
                        if len(grund) > 180:      # Grund bleibt lesbar
                            grund = grund[:177] + "…"
                        park_state.hold(path, grund)
                    except Exception as exc:      # nie am Gate scheitern
                        print(f"  ⚠ {slug}: park_state nicht nutzbar "
                              f"({exc}) – nur draft gesetzt")
                        content = open(path, encoding="utf-8").read()
                        content = re.sub(r"(?m)^draft:\s*false\s*$",
                                         "draft: true", content, count=1)
                        open(path, "w", encoding="utf-8").write(content)

    if gated:
        try:
            sys.path.insert(0, os.path.join(BLOG_DIR, "scripts"))
            from audit_log import log_event
            log_event(module="publish_gate", action="gate",
                      input={"candidates": candidates},
                      output={"gated": [g[0] for g in gated],
                              "demoted": demoted,
                              "editorial_holds": editorial_holds},
                      status="gated")
        except Exception:
            pass

    print(f"\nErgebnis: {len(gated)}/{len(candidates)} Artikel am Gate scheitern "
          f"({len(gated) - len(demoted)} verworfen, {len(demoted)} → draft).")
    if STRICT and gated:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
