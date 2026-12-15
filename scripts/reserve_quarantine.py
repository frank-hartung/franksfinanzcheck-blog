#!/usr/bin/env python3
"""
reserve_quarantine.py – Dauer-Blocker aus dem Reserve-Pool ausmustern.

WARUM DIESE DATEI EXISTIERT (Reparatur 15.09.2026, Issue #295,
Run 34967470666):
  Der harte End-Gate der Content-Reserve verlangt RESERVE_TARGET gate-fertige
  Kandidaten („Stock shortage must not look successful“). Damit ist der Lauf
  strukturell erpressbar: EIN Kandidat, den kein Heiler reparieren kann,
  macht das Ziel dauerhaft unerreichbar, sobald die Themen-Dedup keinen
  Ersatz mehr hergibt. Genau so stand es am 15.09.:

      Pool 6 Entwürfe · 5 gate-fertig · 1 mit verstümmelter Mid-CTA
      („Spar‑Tipp zwischendurch … –“, ohne Link, Label mit U+2011)

  Der Fund war deterministisch, aber unbehandelbar (kein Heiler kannte die
  Klasse, die Wache selbst durfte im STRICT-DRY-RUN nicht schreiben). Der
  Konvergenz-Nachschub fand kein freies Thema mehr, also blieb der Stand
  Nacht für Nacht 5/6 – roter Lauf ohne Handlungsoption.

  Reserve ist ein VORRAT, keine Geiselnahme. Diese Wache zieht die Reißleine
  deterministisch, spät und nachvollziehbar:

    * NUR deterministische Content-Funde. Werkzeug-/API-Ausnahmen
      („Gate-Ausnahme: …“) zählen nicht – ein Hugo-Timeout ist kein Urteil
      über den Artikel.
    * Erst nach RESERVE_QUARANTINE_HITS (Default 2) LÄUFEN mit DEMSELBEN Fund
      (Reparatur 22.09.2026, #349: vorher zählte jede ZERTIFIZIERUNG – und ein
      einziger Nachtlauf zertifiziert mehrfach: Stufe 3, dann jede Runde der
      Konvergenz. Ein Kandidat konnte damit nach EINER Nacht ausgemustert
      werden, obwohl der Vertrag „zwei Läufe“ lautet und jeder Lauf von einem
      vollen Durchgang der Heiler-Kette gedeckt sein soll. Der Zähler trägt
      jetzt die Lauf-Kennung (`GITHUB_RUN_ID`), die Zertifizierungen desselben
      Laufs zählen zusammen genau einmal. Jede Zertifizierung ist von einem
      vollen Durchlauf der Heiler-Kette gedeckt – zwei gleiche Funde in zwei
      Läufen heißen also: reparatur-resistent, nicht Pech.
    * Nichts wird gelöscht. Der Entwurf bleibt im content/-Baum, verliert die
      `reserve: true`-Fahne und bekommt `reserve_blocked` + `reserve_blocked_at`.
      Damit zählt er nicht mehr in den Pool (reserve_pool.reserve_drafts),
      draft_triage zeigt ihn weiterhin mit seinen Blockern, und die Redaktion
      kann ihn durch Entfernen der Fahne jederzeit wieder aufnehmen.

  Der Zustand liegt in data/reserve-quarantine.json (mitlaufend im Repo, also
  über Läufe hinweg gültig). Jeder Eingriff wird zusätzlich nach
  data/audit/<datum>.jsonl geschrieben, falls audit_log verfügbar ist.

REPARATUR 07.10.2026 (BOT-WATCHDOG #614, Run 37645894042) – DIE FAHNE FÄLLT
NUR NOCH FÜR UNHEILBARES:
  Die Regel „zwei Läufe, dann ausmustern“ zählte bis hierher NUR die Zahl der
  Läufe – sie fragte nie, WELCHER Fund da stand. Am 07.10.2026 standen zehn
  Kandidaten (der halbe Vorrat) auf demselben Befund „Lesbarkeits-Gate nicht
  bestanden / quality-score / Zeichenlänge“ – allesamt Klassen, die
  `reserve_blocker_klassen` als HEILBAR führt und für die die Kette Heiler
  fährt. Ein einziger Lauf nahm damit zehn Fahnen und ließ den Pool von 12 auf
  2 fallen; das Zertifikat stand bei 2/6, die Watchdog-Meldung blieb offen,
  und der Nachschub konnte die Lücke nicht schließen (Themen-Ledger endlich).
  Genau das ist die Klasse, gegen die #614 existiert: Die Automatik bestraffte
  den Vorrat für eine Reparatur, die sie selbst noch vor sich hatte.

  Deshalb entscheidet jetzt die SSOT (`reserve_blocker_klassen.GATE_BEFUNDE`),
  wer ausgemustert werden darf:

      AUSGEMUSTERT wird nur, was als UNHEILBAR gilt (Torso, Dublette,
      Quelltext-Defekt) – dort ist die Fahne eine Last ohne Nutzen.
      GESCHONT (Fahne bleibt) wird alles, was heilbar, Menschensache,
      Werkzeugfehler oder UNBEKANNT ist. Unbekannt heißt fail-closed:
      Wer nicht beweisen kann, dass niemand den Befund heilen kann, nimmt
      keine Fahne – er meldet die Lücke (Deckungswache, C25).

MODI:
    python3 scripts/reserve_quarantine.py                 # Zustand melden
    python3 scripts/reserve_quarantine.py --status --json # maschinenlesbar
    python3 scripts/reserve_quarantine.py --selftest      # Sabotage-Schutz

EXIT: 0 = ok · 2 = Selbsttest fehlgeschlagen
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import reserve_artifacts as artifacts  # noqa: E402
from post_utils import join_article  # noqa: E402  – Naht-SSOT (FM-Grenze)
import reserve_blocker_klassen as bk  # noqa: E402  – SSOT: heilbar oder nicht?

STATE = ROOT / "data" / "reserve-quarantine.json"
POSTS_DIR = ROOT / "content" / "posts"
HITS_DEFAULT = 2

# Werkzeug-/Infrastruktur-Fehler sind KEIN Urteil über den Artikel. Solche
# Kandidaten bleiben im Pool und zählen nicht auf die Quarantäne ein.
TRANSIENT = ("Gate-Ausnahme", "timeout", "Traceback", "Connection",
             "temporär", "temporaer")


def hits_limit() -> int:
    try:
        return max(1, int(os.environ.get("RESERVE_QUARANTINE_HITS")
                          or HITS_DEFAULT))
    except ValueError:
        return HITS_DEFAULT


def now_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


RE_DATUM_PRAEFIX = re.compile(r"^\d{4}-\d{2}-\d{2}-")


def _stamm(slug: str) -> str:
    """Datumsloser Stamm eines Kandidaten-Slugs (überlebt lift_to_today)."""
    return RE_DATUM_PRAEFIX.sub("", (slug or "").strip())


def signatur(grund: str) -> str:
    """Stabile Fund-Signatur: gleiche Ursache = gleiche Signatur.

    Zahlen, Slugs und Zeitstempel werden entfernt – sonst gilt „1.134 Wörter
    zu kurz“ und „1.141 Wörter zu kurz“ als zwei verschiedene Funde und die
    Quarantäne greift nie.
    """
    text = (grund or "").strip().lower()
    text = re.sub(r"\d{4}-\d{2}-\d{2}[-\w]*", "<slug>", text)
    text = re.sub(r"0\.\d+", "<score>", text)
    text = re.sub(r"\d+", "<n>", text)
    text = re.sub(r"\s+", " ", text)
    return text[:200]


def is_transient(grund: str) -> bool:
    return any(z.lower() in (grund or "").lower() for z in TRANSIENT)


_LIFT_FM_SCHLUESSEL = ("date:", "lastmod:", "faktenfrische_aliases:")


def _inhalt_normalisiert(text: str) -> bytes:
    """Inhaltsrelevante Bytes ohne reine Tages-Lift-Stempel (`lift_to_today`).

    WF-D4E0 (#1121): `reserve_finisher.lift_to_today()` hebt jeden Morgen
    `date:`, `lastmod:` und `faktenfrische_aliases:` auf heute. Hashte
    `datei_hash()` die rohen Dateibytes, galt derselbe unveränderte Entwurf
    jeden Tag als „neue Fassung“ (`fassung_gewechselt: True`) und der Zähler
    sprang dauerhaft auf `1/2` zurück – die Quarantäne konnte nie auslösen.
    Alle echten Inhalts- und Metadatenfelder (`title:`, `description:`,
    `kurzantwort:`, `keywords:`, `quellen:`, Body) fließen weiterhin bytegenau
    in den Hash ein: jede echte Reparatur setzt den Zähler auf 1 zurück.
    """
    parts = text.split("---", 2)
    if len(parts) != 3 or parts[0] != "":
        return text.encode("utf-8")
    fm_zeilen: list[str] = []
    in_alias_block = False
    for zeile in parts[1].splitlines():
        if in_alias_block:
            if not zeile.strip() or zeile[0].isspace():
                continue
            in_alias_block = False
        if zeile.startswith("faktenfrische_aliases:"):
            in_alias_block = True
            continue
        if zeile.startswith(("date:", "lastmod:")):
            continue
        fm_zeilen.append(zeile)
    return ("---\n" + "\n".join(fm_zeilen) + "\n---" + parts[2]).encode("utf-8")


def datei_hash(slug: str, posts_dir: Path | None = None) -> str:
    """SHA-256 des inhaltsrelevanten Kandidaten-Textes (ohne Tages-Lift-Stempel).

    Befund 26.10.2026 (Inhaltsqualität, Reserve-Engpass): Ein Kandidat wurde
    wegen einer Politur-Ruine („23 Dezember“) zweimal bemängelt. Die Redaktion
    reparierte den Text – der Zähler wusste davon nichts, weil er nur die
    Fund-Signatur kennt. Die Signatur ist aber absichtlich zahlenblind
    (`signatur()`), also blieb ein geheilter Text auf dem Weg in die
    Ausmusterung. Ein Zähler ohne Fassungsbezug bestraft die Reparatur.
    """
    pfad = (Path(posts_dir) if posts_dir else POSTS_DIR) / slug / "index.md"
    try:
        return hashlib.sha256(_inhalt_normalisiert(pfad.read_text(encoding="utf-8"))).hexdigest()
    except OSError:
        return ""


def lauf_kennung() -> str:
    """Identität des laufenden Reserve-Laufs (eine Nacht = eine Kennung).

    GitHub Actions setzt `GITHUB_RUN_ID` in jedem Step – auch die Zertifizierung
    der Stufe 3 und jede Konvergenz-Runde gehören zu DEMSELBEN Lauf. Außerhalb
    von Actions (Handlauf, Selbsttest) zählt der Kalendertag; ein Handlauf
    erzeugt damit höchstens einen Zähler pro Tag.
    """
    run_id = (os.environ.get("GITHUB_RUN_ID") or "").strip()
    if run_id:
        return f"run:{run_id}"
    return "lokal:" + dt.datetime.now(dt.timezone.utc).date().isoformat()



def load_state(path: Path = STATE) -> dict:
    try:
        return artifacts.read_object(path)
    except FileNotFoundError:
        return {}


def save_state(state: dict, path: Path = STATE) -> None:
    artifacts.write_object(path, state, sort_keys=True)


def reklassifiziere(state: dict | None = None,
                    path: Path | str | None = None) -> list[str]:
    """Leitet gespeicherte Klassen bei jeder Verwendung erneut aus der SSOT ab.

    Das Quarantäne-Gedächtnis ist ein Cache, keine zweite Regelquelle:
    `grund` wird mit `reserve_blocker_klassen.gate_befund_klasse()` neu
    klassifiziert, bevor `record()` entscheidet oder `status()` berichtet.
    Damit kann eine frühere Code-Fassung einen Fund nicht dauerhaft als
    `unheilbar` festschreiben. Ein expliziter Aufruf ohne `state` schreibt die
    Migration atomar; ein injizierter Zustand wird nur im Speicher geändert,
    sodass Dry-Runs keine Datei anfassen.

    Rückgabe: Slugs mit geänderter Klasse bzw. veraltetem Heiler-Cache.
    """
    state_path = Path(path) if path is not None else STATE
    persistent = state is None
    if state is None:
        state = load_state(state_path)
    if not isinstance(state, dict):
        raise ValueError("Quarantäne-Zustand muss ein Objekt sein")

    aenderungen: list[str] = []
    for slug, eintrag in state.items():
        if not isinstance(eintrag, dict):
            raise ValueError(f"Quarantäne-Eintrag {slug!r} ist kein Objekt")
        grund = eintrag.get("grund")
        bewertung = bk.gate_befund_klasse(grund if isinstance(grund, str) else "")
        klasse_neu = bewertung["klasse"]
        heiler_neu = list(bewertung["heiler"])
        klasse_alt = eintrag.get("klasse")
        eintrag_geaendert = False
        if klasse_alt != klasse_neu:
            eintrag["klasse"] = klasse_neu
            eintrag["klassen_korrigiert"] = {
                "war": klasse_alt,
                "ist": klasse_neu,
                "seit": now_iso(),
                "grund": ("Fund-Klasse und Heiler wurden aus "
                          "reserve_blocker_klassen neu abgeleitet."),
            }
            eintrag_geaendert = True
        # Die Heilerliste gehört ebenfalls zur abgeleiteten Klassifikation.
        # Alte Einträge ohne dieses Feld sind veraltet, nicht still „aktuell“.
        if eintrag.get("heiler") != heiler_neu:
            eintrag["heiler"] = heiler_neu
            eintrag_geaendert = True
        if eintrag_geaendert:
            aenderungen.append(slug)

    if persistent and aenderungen:
        save_state(state, state_path)
    return sorted(aenderungen)


def audit(slug: str, grund: str, hits: int) -> None:
    """Eingriff ins Audit-Log – Quarantäne darf nie unsichtbar sein."""
    try:
        import audit_log
        audit_log.log("reserve_quarantine", "block",
                      {"slug": slug, "hits": hits, "grund": grund},
                      status="ok")
    except Exception:  # noqa: BLE001 – Audit ist Beigabe, nie Blockade
        pass


def block_candidate(slug: str, grund: str, posts_dir: Path = POSTS_DIR) -> str | None:
    """Nimmt den Kandidaten aus dem Pool: reserve-Fahne raus, Grund rein.

    Rückgabe: gesetzter Grund (str) oder None, wenn nichts zu tun war.
    Der Entwurf selbst bleibt unangetastet – nur die Pool-Zugehörigkeit
    ändert sich. JSON-Quoting liefert gültiges YAML (Doppelquote).
    """
    index = posts_dir / slug / "index.md"
    if not index.is_file():
        return None
    text = index.read_text(encoding="utf-8")
    parts = text.split("---", 2)
    if len(parts) != 3 or parts[0] != "":
        return None
    fm = parts[1]
    if re.search(r"(?m)^reserve_blocked:", fm):
        return None                      # bereits ausgemustert
    eintrag = (f'reserve_blocked: {json.dumps(grund[:180], ensure_ascii=False)}\n'
               f'reserve_blocked_at: {now_iso()}')
    # Die Fahne wird ZEILENGENAU durch den Grund ersetzt (lesbarer Diff, kein
    # Anhängen ans Frontmatter-Ende). Lambda statt String-Ersetzung: JSON-
    # Quoting enthält Backslashes, die re.sub sonst als Gruppe liest.
    fm_neu, n = re.subn(r"(?m)^reserve:\s*(?:true|yes|1)\s*$",
                        lambda _m: eintrag, fm, count=1)
    if not n:
        return None                      # kein Pool-Kandidat -> nichts tun
    index.write_text(join_article(fm_neu, parts[2]), encoding="utf-8")
    return grund


def record(rows: list[dict], state_path: Path | None = None,
           posts_dir: Path | None = None, *, apply: bool = True,
           run_key: str | None = None,
           geschont_out: list[dict] | None = None) -> list[dict]:
    """Zählt Funde je Kandidat und mustert Reparatur-resistenten aus.

    `rows` ist die Kandidatenliste der Zertifizierung (data/reserve-readiness
    .json-Format). Rückgabe: Liste der in DIESEM Aufruf blockierten Kandidaten
    [{"slug", "grund", "hits"}].

    `run_key` ist die Identität des LAUFS (Default: `lauf_kennung()`, also
    `GITHUB_RUN_ID`). Mehrere Zertifizierungen derselben Nacht (Stufe 3 +
    Konvergenz-Runden) zählen zusammen genau EINEN Zähler – vorher zählte jede
    Zertifizierung, weshalb ein Kandidat nach einer einzigen Nacht ausgemustert
    wurde, obwohl der Vertrag zwei Läufe verlangt (#349).

    Pfade werden BEIM AUFRUF aufgelöst, nicht als Default-Wert gebunden: Ein
    Default-Argument friert den Wert beim Import ein – Aufrufer (und Tests)
    können STATE/POSTS_DIR dann nicht mehr umlenken, und die Wache schreibt
    still in den echten Bestand. Befund aus dem Integrationstest 15.09.2026.
    """
    key = run_key if run_key is not None else lauf_kennung()
    state_path = Path(state_path) if state_path else STATE
    posts_dir = Path(posts_dir) if posts_dir else POSTS_DIR
    limit = hits_limit()
    state = load_state(state_path)
    # Das Gedächtnis ist nur ein Cache: Klassen aus alten Code-Fassungen
    # werden gegen die aktuelle Fund-Klassen-SSOT neu abgeleitet. Persistiert
    # wird erst am bestehenden apply-Punkt weiter unten (Dry-Run bleibt read-only).
    reklassifiziere(state, state_path)
    blocked: list[dict] = []
    geschont: list[dict] = []
    seen = set()
    active_slugs = {r.get("slug") for r in rows if r.get("slug")}

    for row in rows:
        slug = row.get("slug")
        if not slug:
            continue
        seen.add(slug)
        if row.get("ready") is True:
            state.pop(slug, None)        # geheilt -> Zähler zurück
            continue
        grund = row.get("reason") or "unbekannter Gate-Fund"
        if is_transient(grund):
            continue                     # Infrastruktur, kein Content-Urteil
        sig = signatur(grund)
        eintrag = state.get(slug)
        if eintrag is None:
            # WF-D4E0 (#710): reserve_finisher.lift_to_today() benennt
            # <alt-datum>-<stamm> vor der Zertifizierung auf <heute>-<stamm>
            # um. Ohne Stamm-Migration fiel hits jeden Tag auf 1 zurück.
            stamm = _stamm(slug)
            if stamm:
                kandidaten_alt = [
                    k for k in state
                    if k not in active_slugs and _stamm(k) == stamm
                ]
                if len(kandidaten_alt) == 1:
                    eintrag = state.pop(kandidaten_alt[0], None)
        fassung = datei_hash(slug, posts_dir)
        if not eintrag or eintrag.get("signatur") != sig:
            eintrag = {"signatur": sig, "hits": 0, "first": now_iso(),
                       "grund": grund}
        elif fassung and eintrag.get("datei_sha256") not in (None, "", fassung):
            # Gleiche Signatur, ANDERE Fassung: Der Fund wurde an anderen
            # Bytes gemessen. Die Reparatur beginnt bei null – sonst wandert
            # ein geheilter Text nach zwei Alt-Zählern in die Ausmusterung.
            eintrag = {"signatur": sig, "hits": 0, "first": now_iso(),
                       "grund": grund, "fassung_gewechselt": True}
        if fassung:
            eintrag["datei_sha256"] = fassung
        # Ein Lauf zählt genau einmal – auch wenn die Zertifizierung in
        # derselben Nacht mehrfach läuft (#349). Ein neuer Fund (andere
        # Signatur) beginnt wieder bei null und zählt in diesem Lauf.
        if eintrag.get("lauf") != key:
            eintrag["hits"] = int(eintrag.get("hits", 0)) + 1
            eintrag["lauf"] = key
            laeufe = [l for l in (eintrag.get("laeufe") or []) if l != key]
            laeufe.append(key)
            eintrag["laeufe"] = laeufe[-5:]      # Nachweis, gedeckelt
        eintrag["last"] = now_iso()
        eintrag["grund"] = grund
        state[slug] = eintrag
        bewertung_vorab = bk.gate_befund_klasse(grund)
        eintrag["klasse"] = bewertung_vorab["klasse"]
        state[slug] = eintrag
        if eintrag["hits"] < limit:
            continue
        # ---- Klassen-Tor (Reparatur 07.10.2026 #614, erweitert #1121) -----
        # Nicht die Zahl der Läufe allein entscheidet, sondern die Klasse des
        # Befunds:
        #   * HEILBAR / TRANSIENT / unbekannt: bleiben im Pool (Heiler-Material
        #     bzw. fail-closed).
        #   * UNHEILBAR (Dublette, Frontmatter-Torso): verliert die Fahne.
        #   * MENSCHLICH (offener Fachbefund #912, Kurzantwort #1110, U1/U2 #714,
        #     D1–D6 #676, YMYL-Freigabe): KEIN Auto-Heiler darf eingreifen
        #     (`AUSNAHMEN`). Nach `limit` Läufen räumt der Kandidat den
        #     automatischen Pool-Slot als aufbewahrter Redaktions-Hold
        #     (`reserve_blocked`), damit Nachschub entstehen kann; der Janitor
        #     löscht `MENSCHLICH` ausdrücklich NIE.
        ausmusterbar, bewertung = bk.gate_befund_ausmusterbar(grund)
        eintrag["klasse"] = bewertung["klasse"]
        if not ausmusterbar:
            eintrag["geschont"] = True
            eintrag["heiler"] = list(bewertung["heiler"])
            state[slug] = eintrag
            geschont.append({"slug": slug, "grund": grund,
                             "hits": eintrag["hits"],
                             "klasse": bewertung["klasse"],
                             "heiler": list(bewertung["heiler"]),
                             "warum": bewertung["grund"]})
            print(f"🌱 Quarantäne geschont: {slug} – Klasse "
                  f"„{bewertung['klasse']}“ ({eintrag['hits']}/{limit} Läufe), "
                  f"Fahne bleibt. Heiler: "
                  f"{', '.join(bewertung['heiler']) or '–'}")
            continue
        if apply:
            gesetzt = block_candidate(slug, grund, posts_dir)
            if gesetzt is None:
                continue                 # z. B. schon blockiert / kein Entwurf
            audit(slug, grund, eintrag["hits"])
        blocked.append({"slug": slug, "grund": grund, "hits": eintrag["hits"]})

    # Kandidaten, die gar nicht mehr im Pool sind, brauchen keinen Zähler.
    for slug in [s for s in state if s not in seen]:
        state.pop(slug, None)

    if apply:
        save_state(state, state_path)
    if geschont_out is not None:
        geschont_out.extend(geschont)
    return blocked


def geschonte(state_path: Path | None = None) -> list[dict]:
    """Geschonte Kandidaten (Fahne blieb, Klasse ist heilbar) – für Berichte.

    Der Zertifikat-Bericht muss erklären können, WER im Pool gehalten wurde
    und warum. Ohne diese Liste wäre ein voller Pool nur eine Zahl.
    """
    state = load_state(Path(state_path) if state_path else STATE)
    reklassifiziere(state)
    return [{"slug": slug, **eintrag} for slug, eintrag in sorted(state.items())
            if eintrag.get("geschont")]


def status(state_path: Path | None = None, as_json: bool = False) -> int:
    state = load_state(Path(state_path) if state_path else STATE)
    reklassifiziere(state)
    if as_json:
        print(json.dumps(state, ensure_ascii=False, indent=1, sort_keys=True))
        return 0
    if not state:
        print("🟢 Reserve-Quarantäne: keine offenen Zähler "
              f"(Grenze {hits_limit()} Läufe mit demselben Fund).")
        return 0
    print(f"🧱 Reserve-Quarantäne: {len(state)} Kandidat(en) mit offenen "
          f"Zählern (Grenze {hits_limit()} Läufe mit demselben Fund):")
    for slug, e in sorted(state.items()):
        marke = "🌱 geschont" if e.get("geschont") else "🧱 ausgemustert"
        print(f"   - {slug}: {marke} · {e.get('hits')}/{hits_limit()} · "
              f"[{e.get('klasse') or '?'}] {(e.get('grund') or '')[:100]}")
    return 0


def run_selftest() -> int:
    fehler: list[str] = []

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        posts = root / "content" / "posts"
        (posts / "2026-09-15-block").mkdir(parents=True)
        (posts / "2026-09-15-block" / "index.md").write_text(
            "---\ntitle: \"Block\"\ndraft: true\nreserve: true\n"
            "pillar: \"frugalismus\"\n---\n\nText.\n", encoding="utf-8")
        (posts / "2026-09-15-gut").mkdir(parents=True)
        (posts / "2026-09-15-gut" / "index.md").write_text(
            "---\ntitle: \"Gut\"\ndraft: true\nreserve: true\n---\n\nText.\n",
            encoding="utf-8")
        state_path = root / "reserve-quarantine.json"

        rows = [{"slug": "2026-09-15-block", "ready": False,
                 "reason": "quality-score 0.83 < 0.85 (schwach: spelling 0.50, "
                           "typography 0.78)"},
                {"slug": "2026-09-15-gut", "ready": True}]

        # 1) Erster Fund: Zähler steht, aber es wird NICHT eingegriffen.
        blocked = record(rows, state_path, posts, apply=True,
                         run_key="run:1")
        if blocked:
            fehler.append(f"erster Fund darf nicht blockieren: {blocked}")
        text = (posts / "2026-09-15-block" / "index.md").read_text("utf-8")
        if "reserve_blocked" in text or "reserve: true" not in text:
            fehler.append("nach dem ersten Fund muss der Kandidat im Pool bleiben")
        # 1b) REPARATUR 22.09.2026 (#349): Die Zertifizierung läuft in EINER
        #     Nacht mehrfach (Stufe 3 + jede Konvergenz-Runde). Derselbe Fund
        #     in DEMSELBEN Lauf ist EIN Zähler – vorher reichte eine Nacht,
        #     um einen heilbaren Kandidaten auszumustern.
        blocked = record(rows, state_path, posts, apply=True,
                         run_key="run:1")
        if blocked:
            fehler.append(f"zweite Zertifizierung desselben Laufs darf nicht "
                          f"blockieren: {blocked}")
        if int(load_state(state_path)["2026-09-15-block"]["hits"]) != 1:
            fehler.append("mehrere Zertifizierungen eines Laufs zählen mehrfach")

        # 2) Zweiter LAUF mit demselben UNHEILBAREN Fund (andere Messwerte ->
        #    gleiche Signatur) -> Quarantäne greift. Der Fund ist bewusst ein
        #    Torso (Dublette): Seit der Reparatur vom 07.10.2026 (#614) darf
        #    NUR Unheilbares die Fahne verlieren – vorher entschied allein die
        #    Zahl der Läufe, und zehn heilbare Kandidaten verloren an einem
        #    Tag ihre Fahne (Pool 12 -> 2).
        rows[0]["reason"] = ("Dublette: identischer Inhalt zu "
                             "2026-09-01-energie-update-tarife (0.97)")
        # 2a) Ein NEUER Fund (andere Signatur) beginnt bei null – der erste
        #     Lauf mit dem Torso blockiert noch nicht.
        sofort = record(rows, state_path, posts, apply=True, run_key="run:2")
        if sofort:
            fehler.append(f"neue Signatur darf nicht sofort blockieren: {sofort}")
        # 2b) Derselbe Torso im nächsten Lauf -> die Fahne fällt (hier ist die
        #     Ausmusterung richtig: niemand kann eine Dublette heilen).
        blocked = record(rows, state_path, posts, apply=True,
                         run_key="run:3")
        if len(blocked) != 1 or blocked[0]["slug"] != "2026-09-15-block":
            fehler.append(f"zweiter gleicher Fund muss blockieren: {blocked}")
        text = (posts / "2026-09-15-block" / "index.md").read_text("utf-8")
        if "reserve_blocked:" not in text:
            fehler.append("blockierter Kandidat braucht reserve_blocked-Feld")
        if re.search(r"(?m)^reserve:\s*true", text):
            fehler.append("blockierter Kandidat darf nicht mehr reserve:true sein")
        if "pillar: \"frugalismus\"" not in text or "Text." not in text:
            fehler.append("Quarantäne darf den Entwurf nicht beschädigen")
        if text.startswith("---\n") is False or "\n---\n" not in text:
            fehler.append("Frontmatter-Grenzen müssen intakt bleiben")

        # 2b) DER VORFALL ALS VERTRAG: Die zehn Original-Befunde aus dem Lauf
        #     37645894042 dürfen nie wieder eine Fahne kosten. Jeder Befund
        #     zählt in zwei Läufen auf die Schwelle – der Kandidat bleibt im
        #     Pool, und die Schonung ist begründet (Klasse + Heiler).
        import reserve_blocker_klassen as bk
        (posts / "2026-09-15-heilbar").mkdir(parents=True, exist_ok=True)
        heilbar = posts / "2026-09-15-heilbar" / "index.md"
        heilbar.write_text(
            '---\ntitle: "Heilbar"\ndate: 2026-09-15\ndraft: true\n'
            'reserve: true\npillar: "frugalismus"\n---\n\nText.\n',
            encoding="utf-8")
        vorfall = [
            ("Lesbarkeits-Gate nicht bestanden: Flesch 58.0 (Mindestwert 60) – "
             "ein Artikel unter dieser Schwelle zieht den Bestands-Durchschnitt "
             "nach unten (#585)"),
            ("Lesbarkeits-Gate nicht bestanden: Lesbarkeits-Score 70/100 "
             "(Mindestwert 75): Flesch 52 (Ziel ≥ 60); 2 Absätze > 4 Sätze; "
             "9 Passiv-Formulierungen; Flesch 52.3 (Mindestwert 60)"),
            "Zeichenlänge (check_length.py) nicht bestanden",
            ("quality-score 0.839 < 0.85 (schwach: structure 0.70, readability "
             "0.75, typography 0.84)"),
            ("Textverständnis-Gate nicht bestanden: R14-MARKER-RUINE: "
             "Politur-Ruine „SATZ:“ – Überrest eines automatisierten "
             "Politur-Laufs, manuell reparieren"),
        ]
        for i, grund in enumerate(vorfall):
            p_state = root / f"zustand-{i}.json"
            geschont_je_fall = []
            for lauf in ("run:1", "run:2"):
                gemeldet = record([{"slug": "2026-09-15-heilbar",
                                    "ready": False, "reason": grund}],
                                  p_state, posts, apply=True, run_key=lauf,
                                  geschont_out=geschont_je_fall)
                if gemeldet:
                    fehler.append(f"heilbarer Fund wurde ausgemustert: "
                                  f"{grund[:60]} -> {gemeldet}")
            text_h = heilbar.read_text(encoding="utf-8")
            if "reserve: true" not in text_h or "reserve_blocked" in text_h:
                fehler.append(f"Fahne ging bei heilbarem Fund verloren: "
                              f"{grund[:60]}")
            if not geschont_je_fall:
                fehler.append(f"Schonung nicht begründet gemeldet: "
                              f"{grund[:60]}")
            else:
                bewertet = bk.gate_befund_klasse(grund)
                if bewertet["klasse"] != bk.HEILBAR:
                    fehler.append(f"Vorfall-Befund nicht als heilbar erkannt: "
                                  f"{grund[:60]} -> {bewertet['klasse']}")
            if int(load_state(p_state)["2026-09-15-heilbar"]["hits"]) != 2:
                fehler.append("geschonter Kandidat muss weiter zählen "
                              "(Sichtbarkeit), nicht verstummen")

        # 3) Idempotenz: Derselbe Fund in einem dritten Lauf – der Kandidat ist
        #    bereits ausgemustert, also kein zweiter Eingriff, kein Churn.
        before = text
        blocked2 = record([{"slug": "2026-09-15-block", "ready": False,
                            "reason": rows[0]["reason"]}], state_path, posts,
                          apply=True, run_key="run:4")
        if blocked2:
            fehler.append(f"bereits blockiert darf nicht erneut melden: {blocked2}")
        if (posts / "2026-09-15-block" / "index.md").read_text("utf-8") != before:
            fehler.append("Quarantäne ist nicht idempotent (churnt)")

        # 4) Geheilter Kandidat: Zähler verschwindet.
        state = load_state(state_path)
        state["2026-09-15-gut"] = {"signatur": "x", "hits": 1, "grund": "alt"}
        save_state(state, state_path)
        record([{"slug": "2026-09-15-gut", "ready": True}], state_path, posts)
        if "2026-09-15-gut" in load_state(state_path):
            fehler.append("geheilter Kandidat muss den Zähler verlieren")

        # 4b) WF-D4E0 (#1121): Tages-Lift (`date:` / `lastmod:` /
        #     `faktenfrische_aliases:`) darf den Zähler NICHT auf 1 zurücksetzen;
        #     ein Redaktions-Hold (`MENSCHLICH`) räumt nach 2 Läufen den Pool-Slot
        #     als `reserve_blocked`, ohne je vom Janitor löschbar zu werden.
        (posts / "2026-11-12-hold").mkdir(parents=True, exist_ok=True)
        (posts / "2026-11-12-hold" / "index.md").write_text(
            '---\ntitle: "Hold"\ndate: 2026-11-12T03:00:00Z\nlastmod: 2026-11-12\n'
            'draft: true\nreserve: true\n---\n\nText.\n', encoding="utf-8")
        hold_state = root / "hold-q.json"
        hold_grund = ("Faktenfrische nicht bestanden: 1c6e4d2f12da24ec4081 "
                      "(luecke): Wechseldauer ohne Quelle")
        record([{"slug": "2026-11-12-hold", "ready": False,
                 "reason": hold_grund}], hold_state, posts, apply=True,
               run_key="run:tag1")
        # Nächster Morgen: lift_to_today benennt um und hebt date/lastmod/aliases
        (posts / "2026-11-12-hold").rename(posts / "2026-11-13-hold")
        (posts / "2026-11-13-hold" / "index.md").write_text(
            '---\ntitle: "Hold"\ndate: 2026-11-13T03:00:00Z\nlastmod: 2026-11-13\n'
            'draft: true\nreserve: true\nfaktenfrische_aliases:\n'
            '  - "2026-11-12-hold"\n---\n\nText.\n', encoding="utf-8")
        ausgemustert_hold = record(
            [{"slug": "2026-11-13-hold", "ready": False, "reason": hold_grund}],
            hold_state, posts, apply=True, run_key="run:tag2")
        if len(ausgemustert_hold) != 1:
            fehler.append("Tages-Lift hat den Quarantäne-Zähler zurückgesetzt "
                          f"(#1121): {load_state(hold_state)}")
        hold_text = (posts / "2026-11-13-hold" / "index.md").read_text("utf-8")
        if "reserve_blocked:" not in hold_text or "reserve: true" in hold_text:
            fehler.append("Redaktions-Hold räumte den Pool-Slot nicht (#1121)")
        if bk.gate_befund_loeschbar(hold_grund)[0]:
            fehler.append("Redaktions-Hold darf nie löschbar sein (#1121)")

        # 5) Werkzeugfehler zählen nicht (kein Content-Urteil) – auch nicht
        #    über mehrere Läufe hinweg.
        record([{"slug": "2026-09-15-gut", "ready": False,
                 "reason": "Gate-Ausnahme: hugo timeout"}], state_path, posts,
               run_key="run:1")
        record([{"slug": "2026-09-15-gut", "ready": False,
                 "reason": "Gate-Ausnahme: hugo timeout"}], state_path, posts,
               run_key="run:2")
        if "2026-09-15-gut" in load_state(state_path):
            fehler.append("Werkzeug-/API-Ausnahmen dürfen nicht aufzählen")
        text_gut = (posts / "2026-09-15-gut" / "index.md").read_text("utf-8")
        if "reserve_blocked" in text_gut:
            fehler.append("wegen Werkzeugfehler darf niemand ausgemustert werden")

        # 5b) WF-D4E0 (#710): Stamm-Kontinuität über lift_to_today-Umbenennung.
        #     Wird 2026-09-15-wanderer am Folgetag zu 2026-09-16-wanderer
        #     umdatiert, darf der Zähler NICHT wieder bei 1 beginnen.
        p_wander = root / "wander.json"
        (posts / "2026-09-16-wanderer").mkdir(parents=True, exist_ok=True)
        (posts / "2026-09-16-wanderer" / "index.md").write_text(
            "---\ntitle: \"Wanderer\"\ndraft: true\nreserve: true\n---\n\nText.\n",
            encoding="utf-8")
        record([{"slug": "2026-09-15-wanderer", "ready": False,
                 "reason": rows[0]["reason"]}], p_wander, posts,
               apply=True, run_key="run:tag1")
        blocked_w = record([{"slug": "2026-09-16-wanderer", "ready": False,
                             "reason": rows[0]["reason"]}], p_wander, posts,
                           apply=True, run_key="run:tag2")
        if len(blocked_w) != 1 or blocked_w[0]["slug"] != "2026-09-16-wanderer":
            fehler.append(f"Stamm-Migration nach lift_to_today griff nicht: {blocked_w}")

    # 6) Lauf-Kennung: GitHub-Actions-Läufe sind über GITHUB_RUN_ID getrennt,
    #    außerhalb von Actions zählt der Kalendertag (Handlauf).
    alt = os.environ.get("GITHUB_RUN_ID")
    try:
        os.environ["GITHUB_RUN_ID"] = "987654"
        if lauf_kennung() != "run:987654":
            fehler.append(f"GITHUB_RUN_ID nicht übernommen: {lauf_kennung()}")
        os.environ.pop("GITHUB_RUN_ID", None)
        if not lauf_kennung().startswith("lokal:"):
            fehler.append(f"Ohne Actions muss der Kalendertag zählen: "
                          f"{lauf_kennung()}")
    finally:
        if alt is None:
            os.environ.pop("GITHUB_RUN_ID", None)
        else:
            os.environ["GITHUB_RUN_ID"] = alt

    # 7) Signatur: Zahlen/Slugs dürfen die Ursache nicht verschleiern.
    a = signatur("Länge 1.134 Wörter < 1.200 (Struktur 0.70)")
    b = signatur("Länge 1.141 Wörter < 1.200 (Struktur 0.70)")
    if a != b:
        fehler.append(f"gleiche Ursache muss gleiche Signatur haben: {a} != {b}")
    if signatur("Titel fehlt") == signatur("Cover fehlt"):
        fehler.append("verschiedene Ursachen brauchen verschiedene Signaturen")

    if fehler:
        for f in fehler:
            print(f"   ✗ {f}")
        return 2
    print("✅ Selbsttest reserve_quarantine: Zähler je LAUF (#349), Schwelle, "
          "Idempotenz, Heilung, Werkzeugfehler-Ausnahme, Lauf-Kennung, "
          "Signatur-Bildung – und seit #614 das Klassen-Tor: Die zehn "
          "Original-Befunde des Vorfalls dürfen keine Fahne kosten, während "
          "unheilbare Torsi weiterhin ausgemustert werden.")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="Reserve-Kandidaten nach wiederholtem Fund ausmustern")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--status", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--state", default=str(STATE))
    ap.add_argument("--reklassifiziere", action="store_true",
                    help="gespeicherte Fund-Klassen aus der aktuellen SSOT "
                         "neu ableiten und nötige Änderungen schreiben")
    args = ap.parse_args(argv)
    if args.selftest:
        return run_selftest()
    if args.reklassifiziere:
        try:
            geaendert = reklassifiziere(path=Path(args.state))
        except Exception as exc:  # noqa: BLE001 – kaputtes Gedächtnis bleibt rot
            print(f"🛑 Reklassifizierung nicht beweisbar: {exc}", file=sys.stderr)
            return 2
        if args.json:
            print(json.dumps({"geaendert": geaendert,
                              "anzahl": len(geaendert)}, ensure_ascii=False))
        elif geaendert:
            print(f"🧭 {len(geaendert)} Quarantäne-Eintrag/Einträge "
                  "(Klasse/Heiler) gegen die SSOT korrigiert:")
            for slug in geaendert:
                print(f"   - {slug}")
        else:
            print("✅ Alle Klassen-Felder entsprechen der SSOT – nichts zu heilen.")
        return 0
    return status(Path(args.state), args.json)


if __name__ == "__main__":
    raise SystemExit(main())
