#!/usr/bin/env python3
"""
reserve_finisher.py – Reserve-Veredelung („täglicher Vorrat“ auf Profi-Niveau)

WARUM (Reparatur 08.09.2026, Fehler-Issue #224):
  Die Content-Reserve-Stufe (03:25 UTC täglich) erzeugte mit
  `engine_generate.py --reserve-only` nur ROH-Entwürfe (keine E-E-A-T-/
  Kurzantwort-/Cover-Felder, rohe Check24-CTA, keine SEO-/Affiliate-Heilung,
  keine Lesbarkeits-/Rechtschreib-Nacharbeit). Der Reife-Check
  `reserve_readiness.py` verlangt aber exakt dieselben harten Gates wie eine
  Live-Veröffentlichung (quality_score >= 0.85 + publish_gate im STRICT-Modus
  inkl. /go/-Integrität, Lesbarkeit, Länge, SEO). Roh-Entwürfe können diese
  Gates prinzipbedingt nie bestehen -> readiness = 0 -> der Workflow meldete
  an jedem Lauf „Stock shortage“, ohne dass irgendeine Stufe je nachgearbeitet
  hätte (Pool vertrocknete mit unbrauchbaren Entwürfen, Themen-Duplikate
  inklusive: 3x „50-30-20-Regel“ am 08.09.2026).

  Live-Artikel durchlaufen genau diese Transformation in den Phasen 2/3 der
  Content-Engine (content-engine-v2.yml). Dieses Skript führt die identische,
  bewährte Heiler-Kette für die RESERVE-Kandidaten aus – inhaltlich getrennt
  vom Live-Pfad:
    - Kandidaten: NUR `draft: true` + `reserve: true`
      (reserve_pool.reserve_drafts – SSOT), NUR ohne gültiges
      Readiness-Zertifikat (Hash-geprüft gegen data/reserve-readiness.json).
    - Lift: Kandidaten werden für die Heiler auf „heute“ gehoben
      (Ordner-Datumspräfix + `date:`-Feld), weil die meisten Heiler im
      --new-only-Modus nach dem Tagespräfix scopen. Reserve-Kandidaten sind
      Entwürfe ohne URL/Backlinks/Cover-Verweise -> Umbenennung des
      Ordnerpräfixes ist gefahrlos (im Gegensatz zu Live-Posts).
    - Kette: identisch zu Phase 2/3 der Live-Engine (dort SSOT; hier bewusst
      als Subprozess-Aufrufe nachgezogen, damit KEIN Heiler-Lauf den
      Live-Bestand anfasst, solange die Kandidatenliste leer ist).
    - Danach prüft reserve_readiness.py (separater Workflow-Schritt) mit
      hugo + publish_gate, ob die Kandidaten wirklich veröffentlichungsreif
      sind und schreibt die Zertifikate.

SICHERHEIT:
  * Snapshot VOR jeder Kandidaten-Behandlung (Dateiinhalt + Pfad). Bricht der
    Lauf KATASTROPHAL ab (Orchestrierungsfehler), wird der Ausgangszustand
    vollständig wiederhergestellt (Rückbenennung + Bytes).
  * Einzelne Heiler-Fehler sind NICHT katastrophal: Exit-Codes != 0 werden
    protokolliert; die Reife entscheidet allein die Zertifizierungsstufe.
  * Es wird NIE draft:false gesetzt, NIE veröffentlicht und kein
    cadence_*-Feld verändert. Fremde (Nicht-Pool-)Dateien bleiben unberührt:
    Die Heiler sind idempotent und heilen nur echte Funde – derselbe Kodex
    wie in Phase 2/3 der Live-Engine.
  * Bei leerer Kandidatenliste (Pool vollständig zertifiziert) läuft KEINE
    Heiler-Kette – der tägliche Lauf bleibt dann read-only und schnell.

MODI:
  python3 scripts/reserve_finisher.py --finish    # Veredelung (Workflow)
  python3 scripts/reserve_finisher.py --status    # Report, keine Änderungen
  python3 scripts/reserve_finisher.py --selftest  # Sabotage-Schutz

REPORT: RESERVE-FINISH-REPORT.md (Wurzel des Repos, wie FrankAutoOps-Reporte)
EXIT:   0 ok · 1 unerwarteter Fehler · 2 Selbsttest fehlgeschlagen
"""
import datetime
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import reserve_artifacts as artifacts  # noqa: E402
import reserve_operations as ops
BLOG_DIR = Path(__file__).resolve().parent.parent
POSTS_DIR = BLOG_DIR / "content" / "posts"
READINESS = BLOG_DIR / "data" / "reserve-readiness.json"
REPORT = BLOG_DIR / "RESERVE-FINISH-REPORT.md"
SNAPSHOTS = []  # [(original_path, original_bytes), ...] für Rollback


def now_utc_iso() -> str:
    return (datetime.datetime.now(datetime.timezone.utc)
            - datetime.timedelta(minutes=1)).strftime("%Y-%m-%dT%H:%M:%SZ")


def today_prefix() -> str:
    return datetime.date.today().isoformat()


def frontmatter_of(text: str) -> str:
    parts = text.split("---", 2)
    return parts[1] if len(parts) == 3 and parts[0] == "" else ""



def certified_slugs(*, require_fresh=False) -> dict:
    """slug -> sha256 für alle Kandidaten mit gültigem Reife-Zertifikat."""
    try:
        report = artifacts.read_certificate(READINESS)
        return {r["slug"]: r["sha256"] for r in artifacts.verified_rows(
            report, POSTS_DIR, require_fresh=require_fresh) if r["ready"]}
    except (OSError, ValueError, KeyError):
        return {}


def _is_certified(index: Path, certified: dict) -> bool:
    digest = hashlib.sha256(index.read_bytes()).hexdigest()
    return certified.get(index.parent.name) == digest


def _slug_tail(slug: str) -> str:
    """Entfernt einen führenden Datumspräfix (YYYY-MM-DD-) vom Slug."""
    m = re.match(r"^\d{4}-\d{2}-\d{2}-(.*)$", slug)
    return m.group(1) if m else slug


def sync_lastmod_to_date(text: str) -> str:
    """`lastmod` darf bei Reserve-Lift nie vor `date` liegen.

    Der Finisher hebt alte Entwürfe auf HEUTE. Einige Heiler hatten vorher
    bereits `lastmod` gesetzt; nach dem Lift war `date: 2026-09-26…`, aber
    `lastmod: 2026-09-25`. Die Triage meldete diese Kandidaten dann als
    BLOCKIERT, obwohl das Reife-Zertifikat grün war (Workflow #24). Wenn
    `lastmod` vorhanden und älter ist, wird es verlustfrei auf das
    Publikationsdatum angehoben; fehlt `lastmod`, bleibt es beim bisherigen
    Projekt-Fallback (Sitemap nutzt dann `date`).
    """
    date_m = re.search(r"(?m)^date:\s*(\d{4}-\d{2}-\d{2})", text)
    lm_m = re.search(r"(?m)^lastmod:\s*(\d{4}-\d{2}-\d{2})", text)
    if not (date_m and lm_m):
        return text
    if lm_m.group(1) < date_m.group(1):
        return re.sub(r"(?m)^lastmod:\s*.*$",
                      f"lastmod: {date_m.group(1)}", text, count=1)
    return text


# REPARATUR 09.09.2026 (Reserve #4) + 11.09.2026 (Reserve #5):
# Die kanonische CTA-Reparatur wohnt jetzt als gemeinsamer, selbsttestender
# Heiler in scripts/fix_cta_hygiene.py und wird MEHRFACH in der Kette
# gefahren (siehe HEALER_CHAIN): die KI-Schritte (v. a. profi_polish)
# erzeugen das Klebewort „Ddiebesten“ aus der kanonischen Partner-CTA
# immer wieder NEU – ein einmaliger Hygiene-Pass VOR der Kette konnte den
# Befund also nicht dauerhaft schließen (Workflow #247).
def _canonical_cta_hygiene(index: Path) -> int:
    """Delegiert an fix_cta_hygiene (SSOT für beide Produktionslinien)."""
    import fix_cta_hygiene as cta
    return cta.hygiene_file(index)


def mit_faktenfrische_alias(text: str, alter_slug: str) -> str:
    """Alten Ordner-Slug idempotent als interne Befund-Herkunft eintragen.

    Das Frontmatter gehört zum selben Datei-Snapshot wie der Artikel. Bei einem
    katastrophalen Finisher-Abbruch rollt `restore_snapshots()` daher auch den
    Alias zurück. Der Artikelkörper und alle übrigen Metadaten bleiben exakt
    unangetastet; insbesondere ist das keine öffentliche Weiterleitung.
    """
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", alter_slug):
        raise ValueError(f"Ungültiger Faktenfrische-Alias: {alter_slug!r}")
    zeilen = text.splitlines(keepends=True)
    if not zeilen or zeilen[0].strip() != "---":
        raise ValueError("Artikel ohne Frontmatter kann keinen Alias erhalten")
    try:
        ende = next(i for i in range(1, len(zeilen))
                    if zeilen[i].strip() == "---")
    except StopIteration as exc:
        raise ValueError("Unvollständiges Frontmatter") from exc
    eintrag = f'  - {json.dumps(alter_slug, ensure_ascii=False)}\n'
    for i in range(1, ende):
        if not zeilen[i].startswith("faktenfrische_aliases:"):
            continue
        wert = zeilen[i].split(":", 1)[1].strip()
        if wert not in ("", "[]"):
            raise ValueError("faktenfrische_aliases muss eine Blockliste sein")
        blockende = i + 1
        while blockende < ende and (not zeilen[blockende].strip() or
                                    zeilen[blockende][0].isspace()):
            zeile = zeilen[blockende].strip()
            if zeile.startswith("-"):
                roh = zeile[1:].strip()
                try:
                    vorhanden = json.loads(roh) if roh[:1] in ('"', "'") else roh
                except json.JSONDecodeError as exc:
                    raise ValueError("Ungültiger Faktenfrische-Alias") from exc
                if vorhanden == alter_slug:
                    return text
            elif zeile and not zeile.startswith("#"):
                raise ValueError("Ungültige Zeile in faktenfrische_aliases")
            blockende += 1
        if wert == "[]":
            zeilen[i] = "faktenfrische_aliases:\n"
        zeilen.insert(blockende, eintrag)
        return "".join(zeilen)
    zeilen.insert(ende, "faktenfrische_aliases:\n" + eintrag)
    return "".join(zeilen)


def lift_to_today(index: Path) -> Path:
    """Hebt einen Pool-Kandidaten auf das heutige Datum (Präfix + date).

    Externe Links bleiben durch die Reserve-Pool-Garantie unberührt. Interne
    Faktenbefunde sind dagegen historisch an den alten Slug gebunden: Seit
    #1073 wandert dieser als `faktenfrische_aliases` im selben Datei-Snapshot
    mit. Rückgabe: neuer Pfad.
    """
    slug = index.parent.name
    today = today_prefix()
    if not any(original == index for original, _raw in SNAPSHOTS):
        SNAPSHOTS.append((index, index.read_bytes()))
    if slug.startswith(today):
        # Idempotenz: Nur datieren, wenn der Kandidat noch nicht auf HEUTE
        # datiert ist – sonst änderte jeder Finish-Lauf das date-Feld und der
        # Hash bliebe bis zur Zertifizierung nie stabil (beobachtet 08.09.2026:
        # jeder Lauf erzeugte ein neues date → neuer sha256).
        text = index.read_text(encoding="utf-8")
        m = re.search(r"(?m)^date:\s*(\d{4}-\d{2}-\d{2})", text)
        if not m or m.group(1) != today:
            text = re.sub(r"(?m)^date:\s*.*$", f"date: {now_utc_iso()}",
                          text, count=1)
        text = sync_lastmod_to_date(text)
        index.write_text(text, encoding="utf-8")
        return index
    new_dir = POSTS_DIR / f"{today}-{_slug_tail(slug)}"
    if new_dir.exists():
        raise FileExistsError(f"Ziel-Ordner existiert bereits: {new_dir.name}")
    new_index = new_dir / "index.md"
    index.parent.rename(new_dir)
    text = new_index.read_text(encoding="utf-8")
    text = re.sub(r"(?m)^date:\s*.*$", f"date: {now_utc_iso()}",
                  text, count=1)
    text = sync_lastmod_to_date(text)
    # WF-8F6F / #1073: Der Befund-Slug ist historische Identität, kein URL-
    # Schmuck. Alias und Inhalt werden gemeinsam geschrieben; das vorhandene
    # Datei-Rollback entfernt beides bei einem katastrophalen Abbruch wieder.
    text = mit_faktenfrische_alias(text, slug)
    new_index.write_text(text, encoding="utf-8")
    return new_index


# ---------------------------------------------------------------------------
# Heiler-Kette (identisch mit Phase 2 + Phase 3 der Live-Engine v2; ohne
# Pillar-Length-Guard: betrifft nur Pillar-Seiten).
#
# Zum internal_linker (Stand 05.10.2026, WF-B594): Die alte Regel „gar kein
# Linker" war halb richtig – ein Reserve-ENTWURF darf keine Backlinks von
# Live-Artikeln einsammeln (tote Links, sobald er wieder zurückgestuft wird,
# Issue #85). Er MUSS aber selbst hinaus verlinken, sonst ist „interne links:
# < 2" ein Blocker ohne Heiler. Seit `internal_linker.py --file` sind beide
# Richtungen getrennt: Quelle = nur der Kandidat, Ziele = nur LIVE.
#
# SCOPE-VERTRAG (Stufe-2-Kommentar im Workflow): Die Kette veredelt NUR die
# Pool-Kandidaten, NIE den Live-Bestand.
#   • Scope „file"  = pro Kandidat mit `--file <pfad>` (fix_linebreaks,
#     spellcheck, grammar_check, meta_optimizer). `generate_kurzantworten.py`
#     bleibt bewusst außerhalb dieser Kette: Eine Kurzantwort ist redaktioneller
#     Inhalt, kein deterministisches Formatfeld (M4, #1110).
#     Pflicht für Heiler, die ganze Dateien umschreiben können:
#     fix_linebreaks baut ohne KI Zeilenumbrüche korpusweit zurück und hat am
#     08.09.2026 nachweislich Live-Listen/Blockquotes zusammengeklebt; und
#     meta_optimizer spielt im Korpuslauf seine .meta_cache.json-Einträge auf
#     Live-Artikel ein (08.09.2026: Live-Titel „Preisgarantie Gas…“ wurde aus
#     dem Cache umgeschrieben → Cover-Regeneration) – beides Revert + Scope.
#   • Scope „new-only" = korpusweit, wirkt aber nur auf heutige Kandidaten
#     (Frontmatter-Datum == heute; der Lift datiert Kandidaten auf heute um).
#   • KEIN pinterest_seo_healer --fix: er heilt den GESAMTEN Korpus und
#     zieht unvermeidbar seine korpusweite Cover-Pipeline
#     (regenerate_covers + check_covers --fix) nach; das churnt nachweislich
#     jeden Lauf ein Live-Cover + covers_manifest ts (08.09.2026, Bisect).
#     Pin-SEO ist kein Zertifizierungs-Kriterium (quality_score prüft keine
#     Pin-Felder) und läuft ohnehin am Live-Tag über die Engine-Phase 3.
# ---------------------------------------------------------------------------
HEALER_CHAIN = [
    # --- Phase 2 (Qualitäts-Kette) ---
    # Reserve-Kandidaten sind bewusst draft:true. File-Scoped-Heiler müssen
    # deshalb Entwürfe explizit zulassen, sonst läuft die Veredelung scheinbar
    # grün, bearbeitet aber 0 Dateien (Befund 09.09.2026: Pool 0 READY trotz
    # brauchbarer Kandidaten, weil Polish/Spellcheck/Grammar alle drafts
    # stumm übersprangen).
    ("profi_polish.py", ["--include-drafts"], "file"),
    # Der Polish kann die kanonische Partner-CTA verkleben ("Ddiebesten")
    # – deterministisch zurücksetzen, bevor die übrigen Heiler laufen.
    ("fix_cta_hygiene.py", [], "file"),
    # REPARATUR 15.09.2026 (#295, Run 34967470666): Der Polish schreibt die
    # Mid-CTA auch KOMPLETT UM und verliert dabei den Link – realer Befund:
    #   > 💶 **Spar‑Tipp zwischendurch:** Faire Konditionen findest du
    #     online in wenigen Minuten –
    # (Satz abgeschnitten, kein Link, Label mit U+2011). Das Affiliate-
    # Integritäts-Gate erkannte den Fund (AI1), durfte im STRICT-DRY-RUN der
    # Zertifizierung aber nichts schreiben, und die Wache selbst sah nur
    # Live-Artikel – der Kandidat blieb dauerhaft „nicht reif“, der Pool hing
    # bei 5/6, der harte End-Gate wurde rot. Die Wache heilt diese Klasse
    # jetzt datei-bezirkelt und entwurfsfähig (Markdown-Ebene, kein Build).
    ("affiliate_integrity_gate.py", ["--heal"], "file"),
    ("fix_linebreaks.py", [], "file"),
    ("fix_dash_und.py", ["--fix"]),
    ("fix_dash_eol.py", ["--fix"]),
    # REPARATUR 15.09.2026 (#295): Datei-bezirkelt + `--include-drafts`.
    # Vorher lief der Sammellauf korpusweit und übersprang Entwürfe komplett –
    # die Pool-Kandidaten (bewusst Entwürfe) wurden deshalb NIE verlängert
    # (1.134 bzw. 1.149 Wörter < 1.200 = Struktur-Score 0.70) und hingen
    # dauerhaft unter der Publish-Schwelle fest.
    ("check_length.py", ["--fix", "--include-drafts"], "file"),
    ("fix_spaces.py", []),
    ("spellcheck.py", ["--fix", "--include-drafts"], "file"),
    ("grammar_check.py", ["--fix", "--include-drafts"], "file"),
    ("casing_guard.py", ["--fix", "--new-only"]),
    ("dash_guard.py", ["--fix", "--ai", "--new-only"]),
    ("compound_guard.py", ["--fix", "--ai", "--new-only"]),
    ("unit_guard.py", ["--fix", "--new-only"]),
    ("emoji_guard.py", ["--fix"]),
    ("math_guard.py", ["--fix", "--new-only"]),
    ("lektor_guard.py", ["--fix", "--ai", "--new-only"]),
    # Lektorat-KI kann Textstellen neu verschmelzen – CTA erneut kanonisieren.
    ("fix_cta_hygiene.py", ["--include-drafts"], "corpus"),
    ("brand_guard.py", ["--fix"]),
    ("table_guard.py", ["--fix", "--new-only"]),
    ("affiliate_link_check.py", ["--fix"]),
    ("affiliate_shield.py", ["--fix", "--new-only"]),
    ("affiliate_marketer.py", ["--fix", "--new-only"]),
    # REPARATUR 22.09.2026 (#349, Run 35706157938): Der Intent-Wächter ist
    # publish_gate-Kriterium 5 (IW0–IW9) – er war in DIESER Kette der EINZIGE
    # Gate-Prüfer ohne Heiler, obwohl sein Aufruf `--heal --file <pfad>` genau
    # für die Reserve gebaut ist (Modul-Kopf: „Reserve-Pfade außerhalb
    # content/posts“). Reale Folge im Nachtlauf: Die Konvergenz erzeugte einen
    # Kandidaten (2026-09-22-stromfresser-…), der Wächter meldete IW8 „Anker
    # nennt kein Angebot“, die Zertifizierung läuft STRICT-DRY (schreibt nicht)
    # → 5/6, End-Gate „Stock shortage must not look successful“ rot. Sieben
    # Minuten später heilte der tägliche Affiliate-Lauf DENSELBEN Fund in
    # DERSELBEN Datei mit DEMSELBEN Skript – byte-identisch (Beweis:
    # scripts/tests/test_reserve_pipeline.py, IntentHeilerTests).
    # Ein Gate ohne Heiler macht den Zielbestand strukturell unerreichbar –
    # also heilt die Kette hier deterministisch, VOR der Zertifizierung.
    ("affiliate_intent_guard.py", ["--fix", "--heal"], "file"),
    ("link_guard.py", ["--fix", "--new-only"]),
    ("check_titles.py", ["--fix"]),
    # REPARATUR 22.09.2026 (#349): Das Keyword-Gate ist publish_gate-Regel
    # `keyword_failures` (Score < 60 = hart). Am Gate heilt es sich nur für
    # LIVE-Kandidaten selbst – `keyword_self_heal_candidates()` überspringt
    # Entwürfe (`if "draft: true" in fm: continue`), und die Zertifizierung
    # läuft im Dry-Run. Ein Pool-Kandidat mit Keyword-Fund war damit ebenso
    # unerreichbar wie vorher der Intent-Fund. Die Live-Engine fährt den
    # Heiler in Phase 2 UND 3 (`--fix --new-only`); für die Reserve gilt
    # dieselbe Kette mit `--include-drafts` (ohne die Flagge sieht der Heiler
    # die bewusst als Entwurf gehaltenen Kandidaten gar nicht).
    ("keyword_optimizer.py", ["--fix", "--include-drafts"]),
    # Cover NUR für die Pool-Kandidaten (Scope „slug“). Vorher lief
    # `generate_covers.py` (ohne Scope) plus `check_covers.py --fix` über
    # den ganzen Korpus und hat Live-Cover neu gerendert – Binärdateien, die
    # anschließend mitgepusht wurden und den Rebase gegen den parallelen
    # Deploy-Lauf kollidieren ließen (#295). Der Isolation-Wächter würde
    # solche Änderungen ohnehin zurückstellen; hier wird der Bedarf gar nicht
    # erst erzeugt (schneller, kein Cover-Churn, keine KI-/Render-Kosten).
    ("generate_covers.py", ["--slug", "{slug}"], "slug"),
    # --- Phase 3 (Sofort-Optimierung) ---
    # WF-54C4/#583 & #1230: Ein Reserve-Artikel darf nicht erst beim Deploy
    # auffallen, wenn seine Erstrecherche fehlt. Die Reserve-Kette selbst darf
    # den Entwurf vor der anschließenden Neuzertifizierung beschreiben
    # (`--erlaube-reserve`, nur im `--file`-Einzelpfad erlaubt); der reguläre
    # Korpus-Lauf von faktenfrische.py schützt Reserve-Entwürfe weiterhin (#900).
    ("faktenfrische.py", ["--apply", "--erlaube-reserve"], "file"),
    ("meta_optimizer.py", ["--fix", "--ai"], "file"),
    ("check_titles.py", ["--fix"]),
    # Cover-Referenzen prüfen/heilen. Läuft korpusweit (er hält sich an die
    # Live-Engine-Semantik), aber der Isolation-Wächter stellt jede Änderung
    # außerhalb der Pool-Kandidaten bytegenau zurück – Live-Cover und
    # Live-Frontmatter können so nicht mehr „nebenbei“ mitgepusht werden.
    ("check_covers.py", ["--fix"]),
    # Eine fehlende Kurzantwort ist ein redaktioneller Hold, kein
    # Formatfehler. Der Content-Engine-Schritt bleibt der konfigurierte Lauf
    # für diesen KI-Schreiber; die Reserve-Finisher-Kette erfindet die Antwort
    # nicht aus Titel und Description. `kurzantwort_failures` bleibt deshalb
    # eine explizite, begründete Ausnahme in reserve_healer_coverage.py
    # (#1110/#1121).
    # REPARATUR 11.09.2026 (Reserve #5, #247) & WF-D4E0 (#821): Der
    # deterministische R5-Absatz-Splitter läuft VOR redaktions_standard.py,
    # damit neu entstandene Teil-Absätze im darauffolgenden Schritt je Absatz
    # für RS5 (Modell-/Beispielwert-Kennzeichnung) geheilt werden und der
    # Schritt-Vertrag den Absatz-Split nicht wegen fehlender Modell-Markierung
    # in der zweiten Absatzhälfte zurückrollt.
    ("r5_absatz_splitter.py", ["--apply"], "file"),
    # WF-D4E0 (#710, #821): Redaktions-Standard datei-bezirkelt + entwurfsfähig
    # (deterministisch RS7 + RS2-Frage-H2 + RS3-Faustregel + RS4/RS5 sowie
    # KI-Heilung für RS1–RS6 unter Schutz des Publikations-Vertrags).
    ("redaktions_standard.py", ["--fix", "--ai", "--include-drafts"], "file"),
    ("affiliate_profi_check.py", ["--fix"]),
    # Zweiter Zeilenumbruch-Pass NACH allen KI-Umschreibungen: entfernt
    # verwaiste Hard-Break-Spuren in Listen/FAQ/Überschriften (Typografie-
    # Score), ohne dass KI-Quota gebraucht wird (reine Selbstheilung).
    ("fix_linebreaks.py", ["--heal-only"], "file"),
    # Letztes deterministisches Wort zur CTA-Kanonic vor der Zertifizierung.
    ("fix_cta_hygiene.py", [], "file"),
    # Und der letzte Beweis, dass jede CTA-Zeile einen gültigen /go/-Link
    # trägt (#295): Lektorat-/Meta-KI kann dieselbe Klasse neu erzeugen, die
    # Zertifizierung ist fail-closed – also wird hier erneut geheilt, nicht
    # nur geprüft. Ein Fund, den kein Heiler auflösen kann, macht den Step
    # rot (rc=1) und steht damit im Finish-Report statt still im Pool.
    ("affiliate_integrity_gate.py", ["--heal"], "file"),
    # Keyword-Diagnose am Ende der Kette (zweiter Lauf wie in der Live-Engine):
    # nach Meta-/Titel-Heilung kann sich die Keyword-Verteilung verschieben.
    ("keyword_optimizer.py", ["--fix", "--include-drafts"]),
    # REPARATUR 07.10.2026 (WACHE-609): Das harte Lesbarkeits-Gate
    # (Flesch ≥ 60, #585) hatte in dieser Kette nur den KI-Polish als
    # „Deckung“ – der Name stand da, die WIRKUNG nicht. Am 07.10.2026 stand
    # der Vorrat bei 2/6, sieben Kandidaten allein an der Lesbarkeit geparkt
    # (Flesch 53,1–59,9), ein achter am Textverständnis. Ein verpasster Slot
    # (#601) oder ein Synchronverlust (#590) konnte so nicht aus dem Vorrat
    # aufgefüllt werden – der Tag endete 1/2 und erzeugte die nächste
    # Produktions-Wache. Der Lesbarkeits-Heiler läuft deshalb als LETZTER
    # Textschritt (nach allen KI-Umschreibern) datei-bezirkelt; was nach ihm
    # kommt (Linker, URL-Hygiene, Intent), ändert nur noch Links. Er schreibt
    # NIE einen Text, der unter der Schwelle bleibt: Tor T1–T4, fail-closed,
    # byte-identisch bei Zweifel – genau deshalb darf er hier stehen, wo Gate
    # und Zertifizierung gleich danach messen.
    # REPARATUR 07.10.2026 (BOT-WATCHDOG-614): VOR dem Lesbarkeits-Heiler und
    # NACH allen KI-Umschreibern läuft der Politur-Heiler. Er entfernt genau
    # die Maschinen-Reste, für die es bis heute keinen Heiler gab und die
    # deshalb als „manuell reparieren" im Zertifikat standen (R14-Marker-Ruine
    # „SATZ:", R15-PHrasen-Doppel aus mehrfachen Keyword-Stempeln, R7-Intro-
    # Formel). Die Reihenfolge ist kein Geschmack: Das Tor des Lesbarkeits-
    # Heilers (T2) verwirft jede Schrift, die danach noch einen harten
    # Textverständnis-Fund trägt – ein bestehender Rest hätte die
    # Flesch-Heilung also blockiert. Deckung + Wirkung erzwingt
    # reserve_healer_coverage.py (PROBEN_PFLICHT), die Governance-Regel C25.
    ("politur_heiler.py", ["--fix"], "file"),
    # REPARATUR 07.10.2026 (BOT-WATCHDOG-614), zweite Lage: Der Satz-Heiler
    # heilt die Lesbarkeits-Klasse satzweise mit der KI. Er steht VOR dem
    # Lesbarkeits-Heiler, weil dessen Stufe A die Schwelle nachweislich nicht
    # erreicht (58,1–59,9 < 60) und seine Stufe B (Ganztext) an T4 scheitert:
    # Eine Modellantwort müsste 74 Zahlen, 7 Tabellenzeilen und 21
    # Überschriften byte-genau reproduzieren - deshalb stand der Vorrat seit
    # Tagen bei 2/6. Hier bekommt die KI nur Sätze ohne Zahlen und Markup,
    # das Ganztext-Tor entscheidet danach unverändert. Deckung + Wirkung:
    # reserve_healer_coverage.WIRKUNGS_PROBEN (C25).
    ("satz_heiler.py", ["--fix"], "file"),
    ("lesbarkeit_heiler.py", ["--fix"], "file"),
    # REPARATUR 07.10.2026 (WF-D4E0, #612): Der fehlende Heiler der
    # Politur-Ruinen-Familie (R11/R13/R14). Sie ist ein hartes
    # Publish-Gate-Kriterium (#482), stand in der Deckungstabelle aber nur
    # über R5-Splitter/URL-Hygiene – für die Marker-Ruine „SATZ: | Thread | …“
    # gab es KEINEN Schreiber. Der Kandidat `2026-10-07-wie-smart-home-…` war
    # fertig (Qualität 0,89, Lesbarkeit 0,95) und wurde allein an diesem Rest
    # nie veröffentlicht; nach zwei Läufen nahm die Quarantäne ihn aus dem
    # Pool, der Vorrat fiel unter das Ziel, der harte End-Gate wurde rot.
    # Der Heiler schneidet ausschließlich beweisbare Ruinen (Tor T1–T4,
    # fail-closed, byte-identisch bei Zweifel) und läuft datei-bezirkelt nach
    # dem Lesbarkeits-Heiler, also nach jedem KI-Schreiber.
    ("politur_ruine_heiler.py", ["--fix"], "file"),
    # REPARATUR 05.10.2026 (WF-B594, Issue #594): Der Internal-Linker fehlte
    # in dieser Kette – als EINZIGER Blocker der Triage ohne jeden Heiler.
    # Folge: Jeder frische Reserve-Entwurf trug „interne links: 0/1 (Soll
    # >= 2)" dauerhaft vor sich her, die Triage meldete ihn als BLOCKIERT,
    # und der Janitor löschte ihn in derselben Nacht (Commit c56382b, acht
    # Artikel). Der alte Kettenkopf nannte das sogar: „Phase 3 ohne
    # internal_linker" – weil der Linker korpusweit lief und Entwürfe als
    # Quelle übersprang, hätte er die Live-Korpus-Isolation verletzt.
    # Genau dafür hat er jetzt `--file`: EINE Quelle (auch draft:true),
    # ZIELE weiterhin nur LIVE-Artikel. Damit ist die Klasse „heilbarer
    # Blocker ohne Heiler" geschlossen – reserve_healer_coverage.py
    # erzwingt diese Zeile und stoppt den Lauf, falls sie je verschwindet.
    ("internal_linker.py", ["--apply"], "file"),
    # Die deterministische URL-Hygiene schreibt interne Links um (R8) – sie
    # läuft deshalb VOR dem letzten Wort (und direkt nach dem Linker, damit
    # frisch gesetzte Links dieselbe kanonische Form bekommen).
    ("fix_url_hygiene.py", ["--fix"]),
    # ALLERLETZTES WORT: das Intent-Gate (#349). Es ist ein hartes
    # Publish-Gate-Kriterium (IW0–IW9) und bewertet genau die Klasse, die
    # fast jeder Schritt davor umschreibt – Anker, Route, CTA-Satz. Deshalb
    # der zweite Lauf NACH allen KI- und URL-Schritten, spiegelbildlich zur
    # zweifachen CTA-Hygiene (die KI erzeugt die Klasse sonst in derselben
    # Nacht neu; #247 hat das für die CTA bewiesen). Nichts folgt danach:
    # zwischen diesem Schritt und der Zertifizierung wird der Kandidat nicht
    # mehr angefasst.
    ("affiliate_intent_guard.py", ["--fix", "--heal"], "file"),
]


# ---------------------------------------------------------------------------
# LIVE-KORPUS-ISOLATION (Premium-Fix 15.09.2026, Issue #295)
#
# Kernbefund aus Run 34949097389: Die Veredelungs-Kette enthält bewusst die
# BEWÄHRTEN Heiler der Live-Engine – darunter korpusweite Läufe
# (`--fix` ohne Scope) sowie `generate_covers.py`/`check_covers.py`. Diese
# dürfen laut Workflow-Vertrag („Stufe 2: nur Pool“) NUR die Pool-Kandidaten
# verbessern. Real schreiben sie aber den ganzen Korpus: sie heilen Live-Posts
# (die ebenfalls auf „heute“ datiert sind), regenerieren Live-Cover und
# schreiben Manifeste. Zwei Folgen:
#   1. Der Reserve-Lauf committete LIVE-Änderungen (Content + Cover-Bilder)
#      mit. Genau die kollidierten beim Rebase mit dem parallel laufenden
#      Deploy-/Auslieferungslauf -> „Rebase-Konflikt … Kein Push“ -> roter Lauf.
#   2. Ein nächtlicher Pool-Lauf konnte so Live-Bestand verändern – inhaltlich
#      falsch (Besitzverhältnis: Live-Content gehört der Engine/Deploy-Kette).
#
# Lösung: Ein deterministischer Isolations-Wächter um die Kette. Vor dem Lauf
# wird der Arbeitsbaum-Zustand aller geschützten Wurzeln (content/ static/
# data/ layouts/ assets/ archetypes/ hugo.toml) eingefroren; nach dem Lauf
# wird JEDE Änderung außerhalb der erlaubten Kandidaten-Pfade bytegenau
# zurückgestellt (getrackte Dateien) bzw. in Quarantäne verschoben (neue
# Dateien). Der Wächter ist die Instanz, die den Vertrag durchsetzt – auch
# wenn in Zukunft ein Heiler dazukommt.
# ---------------------------------------------------------------------------
PROTECTED_ROOTS = ("content", "static", "data", "layouts", "assets",
                   "archetypes", "hugo.toml")
# Maschinengenerierte Artefakte, die die Kette absichtlich neu schreibt
# (werden von jedem Lauf komplett neu erzeugt; letzter Schreiber gewinnt,
# siehe scripts/git_sync.sh).
ALLOWED_ARTIFACTS = (
    "data/reserve-readiness.json",
    "data/covers_manifest.json",
    # Faktenfrische schreibt beim datei-bezirkelt ausgeführten Recherchelauf
    # den maschinenlesbaren Queue-Zustand. Die eigentlichen Dossiers werden
    # unten nur für den jeweiligen Pool-Slug freigegeben.
    "data/faktenfrische_queue.json",
)
QUARANTINE = Path(tempfile.gettempdir()) / "reserve-isolation-quarantine"


def _git_out(*args: str) -> str:
    """Git-Aufruf im Repo-Wurzelverzeichnis (read-only)."""
    proc = subprocess.run(["git", *args], cwd=str(BLOG_DIR), timeout=120,
                          capture_output=True, text=True)
    return proc.stdout


def _porcelain_paths() -> set:
    """Alle aktuell geänderten/neuen Pfade im Arbeitsbaum (relativ, POSIX)."""
    out = _git_out("status", "--porcelain=v1", "-uall", "--", *PROTECTED_ROOTS)
    paths = set()
    for line in out.splitlines():
        if len(line) < 4:
            continue
        raw = line[3:]
        if " -> " in raw:                      # Rename: beide Seiten schützen
            old, new = raw.split(" -> ", 1)
            paths.update({old.strip().strip('"'), new.strip().strip('"')})
        else:
            paths.add(raw.strip().strip('"'))
    return {p for p in paths if p}


def _tracked(paths: set) -> set:
    if not paths:
        return set()
    out = _git_out("ls-files", "-z", "--", *sorted(paths))
    return {p for p in out.split("\0") if p}


def allowed_paths_for(targets: list) -> set:
    """Erlaubte Schreibziele der Kette: ausschließlich die Kandidaten selbst
    (Beitragsordner) sowie deren Cover-Dateien."""
    allowed = set()
    for index in targets:
        slug = index.parent.name
        allowed.add(f"content/posts/{slug}")
        allowed.add(f"static/images/covers/{slug}")
        # Faktenfrische läuft mit --file genau auf diesem Kandidaten. Ohne
        # diese beiden Pfade würde der Isolation-Wächter den gerade erzeugten
        # Belegnachweis in Quarantäne verschieben und den Faktencheck von
        # seiner Beweisbasis trennen.
        allowed.add(f"data/research/artikel/{slug}.md")
        allowed.add(f"data/research/artikel/{slug}.json")
    return allowed


def isolation_baseline(allowed_paths: set) -> dict:
    """Zustand VOR der Kette: (dirty_paths, bytes_snapshots, allowed)."""
    dirty = _porcelain_paths()
    snapshots = {}
    # Bereits vor dem Lauf geänderte Dateien gehören dem Lauf (z. B. die
    # Lift-Umbenennungen). Sie werden NICHT zurückgestellt, aber bytegenau
    # gesichert, damit der Wächter sie nicht mit den Ketten-Änderungen
    # verwechselt (Pfad-Menge statt Byte-Vergleich).
    for path in dirty:
        full = BLOG_DIR / path
        if full.is_file():
            try:
                snapshots[path] = full.read_bytes()
            except OSError:
                pass
    return {"dirty": dirty, "snapshots": snapshots,
            "allowed": {p for p in allowed_paths}}


def _is_allowed(path: str, allowed: set) -> bool:
    if path in ALLOWED_ARTIFACTS:
        return True
    # Append-only-Historien (data/**/*.jsonl) sind das Audit-Gedächtnis des
    # Blogs. Sie werden von den Heilern fortgeschrieben und beim Rebase
    # dedupliziert zusammengeführt (git_sync.sh) – sie dürfen bleiben.
    if path.startswith("data/") and path.endswith(".jsonl"):
        return True
    for a in allowed:
        if path == a or path.startswith(a.rstrip("/") + "/"):
            return True
        if (
            a.startswith("static/images/covers/")
            and path.startswith("static/images/covers/")
            and Path(path).stem == a.rsplit("/", 1)[-1]
        ):
            return True
    return False


def isolation_enforce(baseline: dict) -> list:
    """Setzt den Vertrag NACH der Kette durch. Rückgabe: Liste der Eingriffe."""
    eingriffe = []
    allowed = baseline["allowed"]
    dirty_before = baseline["dirty"]
    dirty_after = _porcelain_paths()
    neu = sorted(p for p in dirty_after - dirty_before
                 if not _is_allowed(p, allowed))
    if not neu:
        return eingriffe
    tracked = _tracked(set(neu))
    for path in neu:
        full = BLOG_DIR / path
        if path in tracked or not full.exists():
            # getrackte Datei: bytegenau aus dem Index (= HEAD-Kandidat) zurück
            proc = subprocess.run(["git", "checkout", "--", path],
                                  cwd=str(BLOG_DIR), timeout=120,
                                  capture_output=True, text=True)
            ok = proc.returncode == 0
            eingriffe.append({"pfad": path, "aktion": "zurückgestellt",
                              "ok": ok})
            wort = "zurückgestellt" if ok else "NICHT zurückstellbar"
            print(f"  🛡 Isolation: {wort}: {path}")
        else:
            # neue, nicht angeforderte Datei -> Quarantäne (nichts wird gelöscht)
            try:
                goal = QUARANTINE / path
                goal.parent.mkdir(parents=True, exist_ok=True)
                if goal.exists():
                    goal = goal.with_suffix(goal.suffix + ".dup")
                full.replace(goal)
                eingriffe.append({"pfad": path, "aktion": "quarantäne",
                                  "ok": True, "ziel": str(goal)})
                print(f"  🛡 Isolation: neue Fremd-Datei in Quarantäne: {path}")
            except OSError as exc:
                eingriffe.append({"pfad": path, "aktion": "quarantäne",
                                  "ok": False, "fehler": str(exc)})
                print(f"  ⚠ Isolation: Quarantäne fehlgeschlagen: {path}: {exc}")
    return eingriffe


def _kandidat_regressionen(slug: str, alt_bytes: bytes,
                           neu_bytes: bytes) -> list[str]:
    """Prüft, ob ein Heiler-Schritt am Kandidaten neue harte Gate-Defekte einführt.

    WF-D4E0 (#710): Heiler wie profi_polish.py oder korpusweite Wächter dürfen
    niemals einen bereits gültigen Titel (R1–R5), ein RS1–RS8-Modul oder die
    Flesch-Schwelle (Publikations-Vertrag V1/V2) verschlechtern. Führt ein
    Schritt einen neuen harten Befund ein, rollt `run_chain` den Kandidaten
    sofort auf den Zustand vor diesem Schritt zurück.
    """
    if alt_bytes == neu_bytes:
        return []
    try:
        alt_text = alt_bytes.decode("utf-8")
        neu_text = neu_bytes.decode("utf-8")
    except UnicodeDecodeError:
        return ["UTF-8-Dekodierung beschädigt"]

    alt_parts = alt_text.split("---", 2)
    neu_parts = neu_text.split("---", 2)
    if len(neu_parts) < 3 or neu_parts[0] != "":
        return ["Frontmatter-Grenzen beschädigt"]
    alt_fm = alt_parts[1] if len(alt_parts) >= 3 else ""
    alt_body = alt_parts[2] if len(alt_parts) >= 3 else alt_text
    neu_fm = neu_parts[1]
    neu_body = neu_parts[2]

    gruende: list[str] = []
    sys.path.insert(0, str(BLOG_DIR / "scripts"))

    # 1) Publikations-Vertrag (V1 Flesch-Absturz, V2 neue harte Textverständnis-Funde)
    try:
        import publikations_vertrag as pv
        verstoesse = pv.pruefe(slug, alt_text, neu_text)
        if verstoesse:
            gruende.append(pv.verstoesse_kurz(verstoesse))
    except Exception:  # noqa: BLE001
        pass

    # 2) Redaktions-Standard (RS1–RS8 + RS5-Zahlenbehauptungen)
    try:
        import redaktions_standard as rs
        vorher_rs = {f.split(":", 1)[0].strip()
                     for f in rs.reserve_quality_findings(alt_body)}
        nachher_rs = {f.split(":", 1)[0].strip()
                      for f in rs.reserve_quality_findings(neu_body)}
        neue_rs = sorted(nachher_rs - vorher_rs)
        if neue_rs:
            gruende.append("neue RS-Defekte: " + ", ".join(neue_rs))
        vorher_rs5 = len(rs._reserve_numeric_claim_findings(alt_body))
        nachher_rs5 = len(rs._reserve_numeric_claim_findings(neu_body))
        if nachher_rs5 > vorher_rs5:
            gruende.append(f"RS5-Zahlenbehauptungen erhöht ({vorher_rs5}→{nachher_rs5})")
    except Exception:  # noqa: BLE001
        pass

    # 3) Titel-Regeln (R1–R5, inkl. R4 Doppelpunkt-Interpunktion)
    try:
        import check_titles as ct
        alt_tm = re.search(r'(?m)^title:\s*["\']?(.+?)["\']?\s*$', alt_fm)
        neu_tm = re.search(r'(?m)^title:\s*["\']?(.+?)["\']?\s*$', neu_fm)
        alt_title = alt_tm.group(1).strip() if alt_tm else ""
        neu_title = neu_tm.group(1).strip() if neu_tm else ""
        if alt_title and neu_title and alt_title != neu_title:
            vorher_t = {r for r, _ in ct.check_title(alt_title)}
            nachher_t = {r for r, _ in ct.check_title(neu_title)}
            neue_t = sorted(nachher_t - vorher_t)
            if neue_t:
                gruende.append("neue Titel-Defekte: " + ", ".join(neue_t))
    except Exception:  # noqa: BLE001
        pass

    return gruende


def _step_guard_enforce(vorher_map: dict, label: str) -> list[str]:
    """Rollt Kandidaten zurück, bei denen `label` neue harte Defekte einführte."""
    rollbacks: list[str] = []
    for index, alt_bytes in vorher_map.items():
        if not index.is_file():
            continue
        neu_bytes = index.read_bytes()
        if neu_bytes == alt_bytes:
            continue
        reg = _kandidat_regressionen(index.parent.name, alt_bytes, neu_bytes)
        if reg:
            index.write_bytes(alt_bytes)
            msg = f"{index.parent.name}: {'; '.join(reg)}"
            rollbacks.append(msg)
            print(f"  🛡 Schritt-Vertrag Rollback ({label}): {msg}")
    return rollbacks


def run_chain(results: list, targets: list, env: dict | None = None, *,
              max_seconds: float = 1200, now=time.monotonic, runner=None) -> None:
    """One bounded work window for the WHOLE chain, not 900s per article.

    Individual editorial healer failures remain diagnostic. A timeout stops
    the process group before returning to the isolation guard. Every child
    receives only the remaining local AND workflow-wide budget.
    """
    runner = ops.run_healer if runner is None else runner
    started = now()
    for entry in HEALER_CHAIN:
        script, raw_args = entry[0], list(entry[1])
        scope = entry[2] if len(entry) > 2 else "corpus"
        jobs = []
        if scope == "slug":
            for index in targets:
                args = [index.parent.name if a == "{slug}" else a for a in raw_args]
                jobs.append((args, f"{script} {' '.join(args)}".strip(), [index]))
        elif scope == "file":
            for index in targets:
                jobs.append((raw_args + ["--file", str(index)],
                             f"{script} {' '.join(raw_args)} --file {index.parent.name}".strip(), [index]))
        else:
            jobs.append((raw_args, f"{script} {' '.join(raw_args)}".strip(), targets))
        for args, label, affected in jobs:
            local_left = max(0.0, max_seconds - (now() - started))
            remaining = ops.work_seconds(min(900, local_left))
            if remaining <= 0:
                results.append({"heiler": label, "ok": False, "rc": 124,
                                "letzte_zeile": "ZEIT-BUDGET erschöpft; keine weiteren Heiler"})
                print("  ⏱ Reserve-Finish: gemeinsames Zeitbudget erschöpft; "
                      "Isolation, Sicherung und End-Gate folgen.")
                return
            previous = {index: index.read_bytes() for index in affected if index.is_file()}
            try:
                proc = runner([sys.executable, str(BLOG_DIR / "scripts" / script), *args],
                              cwd=str(BLOG_DIR), env=env, timeout=remaining)
                tail = (proc.stdout or "").strip().splitlines()
                errors = (proc.stderr or "").strip().splitlines()
                results.append({"heiler": label, "ok": proc.returncode == 0,
                                "letzte_zeile": (tail[-1] if tail else "")[:160],
                                "fehler": (errors[-1] if errors else "")[:160],
                                "rc": proc.returncode})
                if proc.returncode != 0:
                    print(f"  ⚠ Heiler meldete rc={proc.returncode}: {label}")
            except subprocess.TimeoutExpired:
                results.append({"heiler": label, "ok": False, "rc": 124,
                                "letzte_zeile": f"TIMEOUT nach {remaining:.1f}s; Prozessgruppe beendet"})
                print(f"  ⏱ Heiler-TIMEOUT: {label} – keine weiteren Schreiber.")
                return
            except Exception as exc:
                results.append({"heiler": label, "ok": False, "rc": None,
                                "letzte_zeile": f"Fehler: {exc}"})
                print(f"  ⚠ Heiler nicht ausführbar: {label} ({exc})")
            finally:
                # Preserve the main branch's per-writer editorial regression
                # guard after the whole child group has stopped, including
                # timeout/interruption paths. This is additional to isolation.
                rollbacks = _step_guard_enforce(previous, label)
                if rollbacks and results:
                    results[-1]["rollback"] = rollbacks


def quality_snapshot(index: Path) -> dict | None:
    """Quality-Score-Diagnose pro Kandidat (unverändert, nur lesend)."""
    try:
        sys.path.insert(0, str(BLOG_DIR / "scripts"))
        import quality_score as qs
        return qs.score_article(str(index))
    except Exception as exc:  # noqa: BLE001
        return {"score": None, "fehler": str(exc)}


def heiler_deckung() -> dict | None:
    """Deckungs-Bericht: ablehnende Publish-Gate-Regeln ↔ Heiler der Kette.

    REPARATUR 22.09.2026 (#349): Der Intent-Wächter ist ein hartes Publish-Gate-
    Kriterium, hatte aber keinen Heiler in dieser Kette – ein Kandidat mit
    „IW8 – Anker nennt kein Angebot“ konnte darum NIE reif werden, der
    Zielbestand war strukturell unerreichbar (End-Gate rot, Nacht für Nacht).
    Die Deckung wird jetzt aus `publish_gate.py` gelesen und gegen diese Kette
    geprüft; eine Lücke stoppt die Veredelung laut und früh statt leise im
    Zertifikat. Werkzeugfehler (Modul nicht ladbar) sind kein Struktur-Befund
    – sie werden gewarnt und blockieren den Lauf nicht.

    Seit 07.10.2026 (WACHE-609) ist die Deckung nicht mehr Papier:
    `volldeckung()` verlangt für Regeln mit Zahlen-Versprechen (Lesbarkeit,
    Flesch ≥ 60) zusätzlich eine GRÜNE Wirkungsprobe des genannten Heilers
    („Deckung heißt Wirkung") – der Vorrat stand bei 2/6, obwohl die Tabelle
    formal vollständig war.
    """
    try:
        sys.path.insert(0, str(BLOG_DIR / "scripts"))
        import reserve_healer_coverage as rhc
        return rhc.volldeckung(chain=HEALER_CHAIN)
    except Exception as exc:  # noqa: BLE001 – Heiler-Deckung darf nie werfen
        print(f"  ⚠ Heiler-Deckungs-Wache nicht auswertbar: {exc}")
        return None


def loesch_deckung() -> dict | None:
    """Zweite Deckung (WF-B594, #594): Triage-Blocker ↔ Heiler ↔ Löschrecht.

    Die erste Wache sichert den Weg nach OBEN (Gate-Regel ohne Heiler =
    unerreichbarer Zielbestand). Diese sichert den Weg nach UNTEN: Ein
    Triage-Blocker, den die Klassen-Tabelle „heilbar" nennt, dessen Heiler
    aber in DIESER Kette fehlt, macht den betroffenen Entwurf unsterblich
    blockiert – und der Janitor löschte genau solche Entwürfe (8 Artikel,
    Commit c56382b). Lücke = rc=1, noch vor dem ersten Schreibzugriff.
    """
    try:
        sys.path.insert(0, str(BLOG_DIR / "scripts"))
        import reserve_healer_coverage as rhc
        return rhc.loeschdeckung(chain=HEALER_CHAIN)
    except Exception as exc:  # noqa: BLE001
        print(f"  ⚠ Lösch-Deckungs-Wache nicht auswertbar: {exc}")
        return None


def write_report(results: list, targets: list, started_iso: str,
                 isolation: list | None = None,
                 deckung: dict | None = None) -> None:
    today = today_prefix()
    lines = [
        "# 🛟 Reserve-Finish-Report (Veredelung des täglichen Vorrats)",
        "",
        f"> **Automatisch** – Lauf {started_iso} UTC · Ziel-Präfix: {today}",
        "",
        "## Kandidaten dieses Laufs (nicht zertifiziert, hash-geprüft)",
        "",
    ]
    if targets:
        for index in targets:
            lines.append(f"- `{index.parent.name}`")
    else:
        lines.append("- *(keine – der Pool ist vollständig zertifiziert, "
                     "keine Heiler-Kette nötig)*")
    if deckung is not None:
        lines += ["", "## Heiler-Deckung (jede Gate-Regel ↔ ihr Heiler)",
                  "",
                  f"- Ablehnende Publish-Gate-Regeln: "
                  f"{len(deckung['regeln'])} · gedeckt: "
                  f"{len(deckung['gedeckt'])} · Ausnahmen: "
                  f"{len(deckung['ausnahmen'])} · Lücken: "
                  f"{len(deckung['luecken'])}"]
        for e in deckung["gedeckt"]:
            lines.append(f"- ✅ `{e['regel']}` → "
                         + ", ".join(f"`{h}`" for h in e["heiler"]))
        for e in deckung["ausnahmen"]:
            lines.append(f"- 🟠 `{e['regel']}` → Ausnahme: {e['grund']}")
        for e in deckung["luecken"]:
            lines.append(f"- 🛑 `{e['regel']}` → {e['art']}"
                         + (f" ({', '.join(e.get('heiler', []))})"
                            if e.get("heiler") else "")
                         + (f" – {e['befund']}" if e.get("befund") else ""))
        for e in (deckung.get("wirkung") or {}).get("nachgewiesen", []):
            lines.append(f"- 🧪 `{e['heiler']}` → {e['befund']}")
        for e in deckung["tote_ausnahmen"]:
            lines.append(f"- 🛑 `{e['regel']}` → {e['art']} "
                         "(deckt nichts mehr, altert sonst still)")
    lines += ["", "## Heiler-Kette (Phase-2/3-Äquivalent, Live-Kodex)", ""]
    if results:
        for r in results:
            mark = "✅" if r["ok"] else "⚠️"
            lines.append(f"- {mark} `{r['heiler']}` – "
                         f"{r['letzte_zeile'] or 'rc ' + str(r['rc'])}")
        if any(not r["ok"] for r in results):
            lines += ["", "> ⚠️ Einzelne Heiler-Funde sind Hinweise: Die "
                          "Zertifizierungsstufe (reserve_readiness.py) "
                          "entscheidet über die Pool-Reife."]
    else:
        lines.append("- *(Kette nicht ausgeführt – keine offenen Kandidaten)*")
    lines += ["", "## Qualitäts-Diagnose nach der Kette", ""]
    for index in targets:
        snap = quality_snapshot(index)
        if snap:
            score = snap.get("score")
            parts = snap.get("parts") or {}
            schwach = ", ".join(
                f"{k}={v:.2f}" for k, v in sorted(
                    parts.items(), key=lambda kv: kv[1])[:3]) if parts else ""
            lines.append(f"- {index.parent.name}: Score {score}"
                         f"{' (schwach: ' + schwach + ')' if schwach else ''}")
    if isolation:
        lines += ["", "## Live-Korpus-Isolation (Vertrag: nur Pool anfassen)",
                  "",
                  "| Pfad | Aktion | Ergebnis |",
                  "|---|---|---|"]
        for e in isolation:
            lines.append(f"| `{e['pfad']}` | {e['aktion']} | "
                         f"{'✅' if e.get('ok') else '⚠️'} |")
        lines += ["", "> Diese Dateien wurden von korpusweiten Heilern "
                      "angefasst und deterministisch zurückgestellt – der "
                      "Reserve-Lauf ändert ausschließlich seine Kandidaten "
                      "(und damit auch nie den Live-Bestand)."]
    else:
        lines += ["", "## Live-Korpus-Isolation (Vertrag: nur Pool anfassen)",
                  "", "- ✅ keine Fremd-Änderung – der Lauf blieb im Pool."]
    lines += ["", "_Nächster Schritt im Workflow: reserve_readiness.py "
                  "(hugo + publish_gate, STRICT) schreibt die Zertifikate._", ""]
    REPORT.write_text("\n".join(lines), encoding="utf-8")


def finish(*, only_if_needed=False, max_candidates=None) -> int:
    """Veredelt alle uncertified Pool-Kandidaten (oder nur die ersten
    `max_candidates` davon – gezielter On-demand-Finish der Endkontrolle,
    #1279: nur so viele, wie das Tagesdefizit braucht, statt des vollen
    Ziel-Marathons aus #258)."""
    if ops.work_seconds(1200) <= 0:
        print("::warning::Reserve-Finish: Arbeitsbudget erschöpft – keine Mutation.")
        return 124
    SNAPSHOTS.clear()
    sys.path.insert(0, str(BLOG_DIR / "scripts"))
    import reserve_pool as rp
    started = now_utc_iso()
    # REPARATUR 22.09.2026 (#349): Struktur VOR Arbeit – noch vor dem ersten
    # Schreibzugriff. Fehlt einer ablehnenden Gate-Regel der Heiler, ist der
    # Zielbestand unerreichbar; dann ist ein stiller 5/6-Lauf die teuerste
    # Variante. Die Wache nennt die Lücke im Klartext und stoppt mit rc=1
    # (Step ist continue-on-error, der Lauf endet ohnehin am harten End-Gate –
    # jetzt aber mit dem ECHTEN Grund).
    deckung = heiler_deckung()
    if deckung and (deckung["luecken"] or deckung["tote_ausnahmen"]):
        print("🛑 RESERVE-HEILER-DECKUNG UNVOLLSTÄNDIG – eine ablehnende "
              "Publish-Gate-Regel hat keinen Heiler in dieser Kette:")
        for e in deckung["luecken"]:
            print(f"   - {e['regel']}: {e['art']}"
                  + (f" ({', '.join(e.get('heiler', []))})"
                     if e.get("heiler") else "")
                  + (f" – {e['befund']}" if e.get("befund") else ""))
        for e in deckung["tote_ausnahmen"]:
            print(f"   - {e['regel']}: {e['art']} (deckt nichts mehr)")
        print("   Diagnose: python3 scripts/reserve_healer_coverage.py")
        print("::error::Reserve-Heiler-Deckung lückenhaft – der Zielbestand "
              "ist strukturell unerreichbar (Details in "
              "RESERVE-FINISH-REPORT.md).")
        write_report([], [], started, None, deckung)
        return 1
    # WF-B594: dieselbe Prüfung für das Löschrecht – ebenfalls VOR jeder Arbeit.
    loeschen = loesch_deckung()
    if loeschen and (loeschen["luecken"] or loeschen["tote_eintraege"]):
        print("🛑 LÖSCH-DECKUNG UNVOLLSTÄNDIG – ein Triage-Blocker hat "
              "keinen Heiler in dieser Kette oder keine Klasse:")
        for e in loeschen["luecken"]:
            print(f"   - {e['blocker']}: {e['art']}"
                  + (f" ({', '.join(e.get('heiler', []))})"
                     if e.get("heiler") else ""))
        for e in loeschen["tote_eintraege"]:
            print(f"   - {e['blocker']}: {e['art']} (deckt nichts mehr)")
        print("   Diagnose: python3 scripts/reserve_healer_coverage.py")
        print("::error::Lösch-Deckung lückenhaft – blockierte Entwürfe "
              "könnten gelöscht werden, bevor ein Heiler sie anfasst "
              "(Issue #594).")
        write_report([], [], started, None, deckung)
        return 1
    certified = certified_slugs(require_fresh=only_if_needed)
    if only_if_needed:
        import reserve_economy
        if len(certified) >= reserve_economy.ziel():
            print("✅ Vorratsziel bereits frisch nachgewiesen – keine zusätzliche KI-Veredelung.")
            write_report([], [], started, None, deckung)
            return 0
    pool = [p for p in rp.reserve_drafts()
            if not _is_certified(p, certified)]
    if max_candidates is not None:
        pool = pool[:max(0, int(max_candidates))]
    targets = []
    for index in pool:
        try:
            lifted = lift_to_today(index)
            # Deterministische CTA-Hygiene VOR den Heilern (Reserve #4): eine
            # von der KI korrumpierte kanonische CTA-Zeile („Ddiebesten“)
            # kostete sonst dauerhaft den Rechtschreib-Score – jetzt wird sie
            # API-unabhängig geheilt, bevor polish/spellcheck/grammar laufen.
            n_hyg = _canonical_cta_hygiene(lifted)
            if n_hyg:
                print(f"  🧹 {n_hyg} kanonische(r) CTA-Tippfehler repariert: "
                      f"{lifted.parent.name}")
            targets.append(lifted)
            print(f"  🛠 Kandidat wird veredelt: {lifted.parent.name}")
        except Exception as exc:  # noqa: BLE001 – niemals den ganzen Lauf opfern
            print(f"  🛑 Kandidat übersprungen (Lift fehlgeschlagen): "
                  f"{index.parent.name}: {exc}")
    if not targets:
        print("Reserve-Finish: alle Pool-Kandidaten sind bereits zertifiziert "
              "– keine Heiler-Kette nötig.")
        write_report([], [], started, None, deckung)
        return 0
    results = []
    isolation = []
    # Isolation-Baseline NACH dem Lift: ab hier ist JEDE Änderung außerhalb der
    # Kandidaten-Pfade eine Vertragsverletzung und wird zurückgestellt.
    allowed = allowed_paths_for(targets)
    baseline = isolation_baseline(allowed)
    try:
        with ops.restore_on_termination():
            run_chain(results, targets)
    except (Exception, ops.WorkInterrupted):  # Rollback before persistence
        print("🛑 Reserve-Finish KATASTROPHAL abgebrochen – Rollback der "
              "Snapshots.")
        for original, raw in reversed(SNAPSHOTS):
            try:
                # Ordner ggf. zurückbenennen (aktueller Pfad == Lift-Ziel)
                current = (POSTS_DIR /
                           f"{today_prefix()}-{_slug_tail(original.parent.name)}"
                           / "index.md")
                if current.exists():
                    current.parent.rename(original.parent)
                original.write_bytes(raw)
            except OSError as exc:
                print(f"  ⚠ Rollback unvollständig: {original}: {exc}")
        try:
            isolation = isolation_enforce(baseline)
        except Exception as exc:  # noqa: BLE001 – Wächter darf nie werfen
            print(f"  ⚠ Isolation-Wächter nicht ausführbar: {exc}")
        write_report(results, targets, started, isolation, deckung)
        return 1
    try:
        isolation = isolation_enforce(baseline)
    except Exception as exc:  # noqa: BLE001 – Wächter darf nie werfen
        print(f"  ⚠ Isolation-Wächter nicht ausführbar: {exc}")
    write_report(results, targets, started, isolation, deckung)
    print(f"Reserve-Finish: {len(targets)} Kandidat(en) veredelt – "
          f"{len(results)} Heiler-Läufe, {sum(1 for r in results if not r['ok'])} "
          f"mit Hinweisen. Reife prüft reserve_readiness.py.")
    if isolation:
        print(f"  🛡 Live-Korpus-Isolation: {len(isolation)} Fremd-Änderung(en) "
              f"außerhalb der Pool-Kandidaten zurückgestellt "
              f"(Details: RESERVE-FINISH-REPORT.md).")
    return 124 if any(r.get("rc") == 124 for r in results) else 0


def status() -> int:
    sys.path.insert(0, str(BLOG_DIR / "scripts"))
    import reserve_pool as rp
    certified = certified_slugs()
    pool = rp.reserve_drafts()
    print(f"Reserve-Pool: {len(pool)} Kandidaten "
          f"({len(certified)} zertifiziert-ready)")
    for p in pool:
        mark = "✅ READY" if _is_certified(p, certified) else "⏳ offen"
        print(f"  - {mark}  {p.parent.name}")
    return 0


def selftest() -> int:
    fehler = []
    with tempfile.TemporaryDirectory() as tmp:
        fx = Path(tmp) / "content" / "posts"
        fx.mkdir(parents=True)
        (fx / "2026-09-01-reserve-a" / "index.md").parent.mkdir()
        idx = fx / "2026-09-01-reserve-a" / "index.md"
        idx.write_text("---\ntitle: Reserve A\ndate: 2026-09-01T06:00:00Z\n"
                       "draft: true\nreserve: true\n---\nBody.", encoding="utf-8")
        # Manueller Entwurf (ohne reserve) darf nie angefasst werden
        (fx / "2026-09-01-manuell").mkdir()
        (fx / "2026-09-01-manuell" / "index.md").write_text(
            "---\ntitle: Manuell\ndate: 2026-09-01T06:00:00Z\ndraft: true\n"
            "---\nBody.", encoding="utf-8")
        # certified_slugs-Ersatz: leer -> beide aus reserve_drafts-Filter-Test
        # Lift-Logik prüfen (Monkeypatch auf POSTS_DIR über Modul-Name geht
        # hier nicht global – deshalb Logik-Kern als Funktions-Test):
        tail = _slug_tail("2026-09-01-reserve-a")
        if tail != "reserve-a":
            fehler.append(f"_slug_tail falsch: {tail}")
        # Zertifikats-Prüfung (kein Zertifikat -> uncertified)
        if _is_certified(idx, {}):
            fehler.append("Kandidat ohne Zertifikat gilt als ready")
        digest = hashlib.sha256(idx.read_bytes()).hexdigest()
        if not _is_certified(idx, {"2026-09-01-reserve-a": digest}):
            fehler.append("Kandidat mit passendem Hash gilt nicht als ready")
        lm_probe = ("---\ndate: 2026-09-26T08:45:06Z\nlastmod: 2026-09-25\n"
                    "draft: true\nreserve: true\n---\nBody.")
        if "lastmod: 2026-09-26" not in sync_lastmod_to_date(lm_probe):
            fehler.append("lastmod wird beim Reserve-Lift nicht auf date angehoben")
        lm_ok = lm_probe.replace("lastmod: 2026-09-25", "lastmod: 2026-09-27")
        if sync_lastmod_to_date(lm_ok) != lm_ok:
            fehler.append("neueres lastmod darf nicht zurückdatiert werden")
        # WF-8F6F / #1073: Re-Dating darf offene Fachbefunde nicht verwaisten.
        alias_probe = mit_faktenfrische_alias(lm_probe, "2026-09-01-reserve-a")
        if 'faktenfrische_aliases:\n  - "2026-09-01-reserve-a"' not in alias_probe:
            fehler.append("Reserve-Lift trägt den alten Befund-Slug nicht mit")
        if mit_faktenfrische_alias(alias_probe, "2026-09-01-reserve-a") != alias_probe:
            fehler.append("Faktenfrische-Alias ist nicht idempotent")
        alias_kette = mit_faktenfrische_alias(alias_probe, "2026-09-26-reserve-a")
        if alias_kette.count("faktenfrische_aliases:") != 1 or \
                '  - "2026-09-26-reserve-a"' not in alias_kette:
            fehler.append("Faktenfrische-Aliaskette verwirft frühere Herkunft")
        # CTA-Hygiene (Reserve #4): „Ddiebesten“-Korruption muss deterministisch
        # zurück auf die kanonische Form, sonst kostet sie den Spelling-Score.
        bad = idx.parent / "bad.md"
        bad.write_text("💡 **Schnell-Tipp von FranksFinanzcheck:** Ddiebesten "
                       "Tarife findest du über unseren Partner-Vergleich: x\n"
                       "Body.", encoding="utf-8")
        if _canonical_cta_hygiene(bad) != 1 or \
                "Ddiebesten" in bad.read_text(encoding="utf-8") or \
                "Die besten Tarife findest du über unseren Partner-Vergleich" \
                not in bad.read_text(encoding="utf-8"):
            fehler.append("CTA-Hygiene repariert die Ddiebesten-Korruption nicht")
        # Idempotenz: erneuter Lauf ändert nichts (0 Funde).
        if _canonical_cta_hygiene(bad) != 0:
            fehler.append("CTA-Hygiene ist nicht idempotent (churnt)")
    # REPARATUR 22.09.2026 (#349): Der Vertrag „jede ablehnende Publish-Gate-
    # Regel hat einen Heiler in DIESER Kette“ wird im Selbsttest nachgerechnet –
    # inklusive des realen Falls: Der Intent-Wächter (publish_gate-Kriterium 5)
    # MUSS als datei-bezirkelter Heiler verdrahtet sein.
    deckung = heiler_deckung()
    if deckung is None:
        fehler.append("Heiler-Deckung nicht auswertbar (reserve_healer_coverage)")
    else:
        if deckung["luecken"] or deckung["tote_ausnahmen"]:
            fehler.append(f"Gate-Regel ohne Heiler: {deckung['luecken']} "
                          f"{deckung['tote_ausnahmen']}")
        if "affiliate_intent_failures" not in {d["regel"]
                                               for d in deckung["gedeckt"]}:
            fehler.append("Intent-Gate (publish_gate-Kriterium 5) ist in der "
                          "Reserve-Kette nicht gedeckt (#349)")
        # WACHE-609: Die Lesbarkeit ist ein Zahlen-Tor – gedeckt ist sie
        # nur mit dem echten Heiler und einer grünen Wirkungsprobe.
        if "lesbarkeit_heiler.py" not in {
                h for d in deckung["gedeckt"] if d["regel"] == "readability_failures"
                for h in d["heiler"]}:
            fehler.append("Lesbarkeits-Gate ist ohne `lesbarkeit_heiler.py` "
                          "als gedeckt gemeldet – ein Name ist keine Wirkung (#609)")
        if not (deckung.get("wirkung") or {}).get("nachgewiesen"):
            fehler.append("keine grüne Wirkungsprobe für die Zahlen-Heiler (#609)")
        # M4 / WF-D4E0 #1121: Fehlende Kurzantworten bleiben ein
        # redaktioneller Hold. Der KI-Texter arbeitet im Content-Engine-Lauf,
        # aber darf in der Reserve-Finisher-Kette nicht aus Titel/Description
        # eine unbelegte Finanz-Aussage erfinden.
        ausnahmen = {d["regel"] for d in deckung.get("ausnahmen", [])}
        if "kurzantwort_failures" not in ausnahmen:
            fehler.append("Kurzantwort-Gate muss als begründeter "
                          "Redaktions-Hold klassifiziert bleiben (#1110)")
        if any(e[0] == "generate_kurzantworten.py" for e in HEALER_CHAIN):
            fehler.append("generate_kurzantworten darf keine Reserve-Heilung "
                          "auslösen (redaktioneller Inhalt, #1110)")
    intent_schritte = [e for e in HEALER_CHAIN
                       if e[0] == "affiliate_intent_guard.py"]
    if not intent_schritte or not all("--fix" in e[1] and e[2] == "file"
                                      for e in intent_schritte):
        fehler.append("Intent-Heilung muss datei-bezirkelt laufen "
                      "(--fix --heal --file), nie korpusweit")
    rs_schritte = [e for e in HEALER_CHAIN if e[0] == "redaktions_standard.py"]
    if not rs_schritte or not all("--include-drafts" in e[1] and e[2] == "file"
                                  for e in rs_schritte):
        fehler.append("Redaktions-Standard muss datei-bezirkelt mit "
                      "--include-drafts in HEALER_CHAIN laufen (#710)")
    # WF-D4E0 (#710): Schritt-Vertrag (_kandidat_regressionen) muss
    # RS-Regressionen und unbelegte Zahlen erkennen.
    sauber_alt = (
        '---\ntitle: "Stromkosten senken: Clevere Tipps für dich"\n---\n\n'
        '**Das Wichtigste in Kürze**\n\n- Tipp eins.\n- Tipp zwei.\n- Tipp drei.\n\n'
        '## Warum hilft der Vergleich?\n\nKurzer Satz hier. Noch ein kurzer Satz.\n\n'
        '## Wie wechselst du richtig?\n\n1. Eins.\n2. Zwei.\n3. Drei.\n\n'
        '**Faustregel:** Prüfe deinen Vertrag jedes Jahr.\n'
    ).encode("utf-8")
    kaputt_neu = (
        '---\ntitle: "Stromkosten senken: Clevere Tipps für dich"\n---\n\n'
        '**Das Wichtigste in Kürze**\n\n- Tipp eins.\n- Tipp zwei.\n- Tipp drei.\n\n'
        '## Warum hilft der Vergleich?\n\nDas spart dir ca. 250 € im Jahr.\n\n'
        '## Wie wechselst du richtig?\n\n1. Eins.\n2. Zwei.\n3. Drei.\n'
    ).encode("utf-8")
    reg_befunde = _kandidat_regressionen("2026-10-12-test", sauber_alt, kaputt_neu)
    if not reg_befunde:
        fehler.append("Schritt-Vertrag erkennt RS3/RS5-Regression nicht (#710)")
    if fehler:
        print("🛑 RESERVE-FINISHER-SELFTEST FEHLGESCHLAGEN:")
        for e in fehler:
            print(f"   - {e}")
        return 2
    print("✅ Reserve-Finisher-Selbsttest grün (Pool-Filter, Hash-Zertifikat, "
          "Slug-Tail, lastmod/date-Sync, CTA-Hygiene, Heiler-Deckung "
          "Gate↔Kette inkl. #349, Kurzantwort als Redaktions-Hold #1110/#1121).")
    return 0


def main() -> int:
    args = sys.argv[1:]
    if "--selftest" in args:
        return selftest()
    if "--status" in args:
        return status()
    if "--finish" in args:
        if os.environ.get("RESERVE_WRITERS_ALLOWED") == "0":
            print("🛑 Reserve-Finish: Schreiber gesperrt – keine Mutation.")
            return 3
        # Bestands-Wächter VOR der Kette: Ein Kandidat, dem eine fremde
        # Umschreibung die `reserve`-Fahne genommen hat, wäre für die
        # Veredelung unsichtbar (#387). Der Wächter läuft vor dem
        # Isolations-Schnappschuss, damit der geheilte Entwurf als
        # Pool-Eigentum in die Kette geht.
        try:
            import reserve_custody
            reserve_custody.heal_quiet()
        except Exception as exc:  # noqa: BLE001 – Absicherung, kein Gate
            print(f"⚠ Bestands-Wächter übersprungen: {exc}")
        return finish(only_if_needed="--bedarf" in args)
    print(__doc__)
    return 1


if __name__ == "__main__":
    sys.exit(main())
