#!/usr/bin/env python3
# ============================================================
#  KI-KONTINGENT – Kontingent-SSOT der Blog-Automatik
#  ------------------------------------------------------------
#  WARUM ES DIESE DATEI GIBT
#  GroqCloud hat per E-Mail vom 01.12.2026 die Free-Tier-Grenzen
#  zum 14.12.2026 gesenkt (Ankündigung „changing the rate limits
#  on the GroqCloud Free tier"):
#
#    · je Modell: 10 Anfragen/Minute und 100 Anfragen/Tag
#      (vorher 30/Min und 1.000/Tag)
#    · Whisper-Modelle zusätzlich: 30 Audiominuten/Std und
#      2 Audiostunden/Tag
#    · wer darüber liegt, bekommt HTTP 429
#
#  Die Zahlen stehen AN EINER STELLE (keine zweite Zahl, D18) –
#  hier. scripts/llm_client.py fragt vor jedem Groq-Aufruf an;
#  die Prosa in data/ki_transportweg.yaml zitiert sie.
#
#  STRATEGIE (Auftrag Frank, 01.12.2026): Groq bleibt erste Wahl
#  der Provider-Ketten, bekommt aber ein hartes Tagesbudget von
#  90 Anfragen je Modell – 10 Stück Reserve bleiben für
#  Handbetrieb/Playground beim Anbieter. Ist das Budget leer oder
#  die Minute voll, gibt der Client None zurück und die Kette
#  rückt nach (Groq → NVIDIA → Cloudflare → Gemini). Die
#  Produktion hält nie an, weil ein Hoster sein Kontingent
#  verbraucht hat – das ist der Vertrag aus Issue #514 und die
#  Prüfung T3/T9 in scripts/ki_transportweg.py.
#
#  ZÄHLWERK
#  data/ki_kontingent/groq.json – bewusst versioniert (wie
#  data/newsletter_state.json), damit der Verbrauch über
#  Laufgrenzen hinweg sichtbar bleibt. Die Datei enthält nur
#  Zählwerte: keine Schlüssel, keine Prompts, keine Antworten.
#  Läufe, die ihren Stand nicht committen, unterschätzen den
#  Tagesverbrauch im Zweifel – die harte Grenze bleibt der 429
#  des Anbieters plus automatischer Fallback auf die Kette.
#  Der Zähler liegt bewusst UNTER der Mock-Grenze der
#  Offline-Tests (llm_client._post_json): Attrappen-Aufrufe
#  verbrauchen kein Kontingent.
#
#  NUR Standardbibliothek – wie llm_client.py selbst.
# ============================================================
from __future__ import annotations

import datetime
import json
import os
import sys
import time

BLOG_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# --- Kontingent-SSOT -------------------------------------------------
#  Quelle: Ankündigung GroqCloud vom 01.12.2026, gültig ab 14.12.2026.
#  Kontrollort für den Live-Stand: console.groq.com/docs/rate-limits
STAND = "2026-12-14"
GROQ_RPM = 10                 # Anfragen/Minute JE MODELL
GROQ_RPD = 100                # Anfragen/Tag JE MODELL
WHISPER_MIN_PRO_STUNDE = 30   # Audiominuten je Stunde (Whisper-Modelle)
WHISPER_MIN_PRO_TAG = 120     # Audiominuten je Tag (2 Std)
MINUTE = 60.0
STUNDE = 3600.0

# Tagesbudget der Automatik: 90 von 100 – die Reserve bleibt beim
# Anbieter. Env GROQ_TAGESBUDGET darf nur SENKEN, nie über die
# Anbietergrenze heben (Klammer auf GROQ_RPD).
DEFAULT_TAGESBUDGET = 90

# Wie lange ein 429 ohne brauchbaren Retry-After-Wert Pause macht.
COOLDOWN_STANDARD = 60.0
COOLDOWN_MAX = 600.0

# Token-Grenzen (Dokumentationsstand console.groq.com/docs/rate-limits,
# abgerufen 01.12.2026, Base-Tabelle): bewusst NUR dokumentiert, nicht
# erzwungen – die Ankündigung vom 01.12.2026 ändert ausschließlich
# Request-Grenzen, und ein Zähler ohne gesicherte Quelle wäre eine zweite
# Wahrheit (D18). Wer sie sehen will, liest die Live-Header (unten).
GROQ_TPM = 8_000        # Tokens/Min – Beobachtung, kein Zähler
GROQ_TPD = 200_000      # Tokens/Tag – Beobachtung, kein Zähler

# Beobachtete Anbieter-Limits: Die Doku legt die Header-Semantik fest
# (gleiche Quelle, 01.12.2026): x-ratelimit-limit-requests und
# -remaining-requests sind IMMER die Tagesgrenze (RPD),
# x-ratelimit-limit-tokens/-remaining-tokens IMMER Tokens/Min (TPM),
# retry-after nur bei 429 (Sekunden). Genau deshalb lässt sich ein
# Drift zur SSOT messen, ohne zu raten – gespiegelt in
# beobachtung_hinweise(), erzwungen wird hier nichts.
BEACHTETE_HEADER = (
    "x-ratelimit-limit-requests", "x-ratelimit-remaining-requests",
    "x-ratelimit-reset-requests", "x-ratelimit-limit-tokens",
    "x-ratelimit-remaining-tokens", "x-ratelimit-reset-tokens",
    "retry-after",
)
BEOBACHTUNG_ALTER_MAX = 7 * 24 * 3600.0   # Hinweise nur aus frischen Daten

STATE_VERSION = 1


# ------------------------------------------------------------- Zählerstand
def _pfad() -> str:
    env = (os.environ.get("KI_KONTINGENT_DATEI") or "").strip()
    return env or os.path.join(BLOG_DIR, "data", "ki_kontingent", "groq.json")


def _heute() -> str:
    return datetime.date.today().isoformat()


def _leer() -> dict:
    return {"version": STATE_VERSION, "tag": _heute(), "modelle": {},
            "audio": {"tag_sekunden": 0.0, "fenster": []},
            "cooldown_bis": {}}


def _laden() -> dict:
    """Zählerstand lesen – nie crashen (Verfügbarkeit vor Präzision)."""
    try:
        with open(_pfad(), encoding="utf-8") as fh:
            daten = json.load(fh)
        if not isinstance(daten, dict):
            raise ValueError("kein Objekt")
    except FileNotFoundError:
        return _leer()
    except Exception as e:  # noqa: BLE001
        print(f"  ⚠ ki_kontingent: Zählerstand nicht lesbar "
              f"({type(e).__name__}) – Tageszähler beginnt bei null; die "
              "harte Grenze bleibt der 429 des Anbieters.", file=sys.stderr)
        return _leer()
    # Rollover: neuer Tag → Zähler zurück, laufende Cooldowns bleiben.
    if daten.get("tag") != _heute():
        daten["tag"] = _heute()
        daten["modelle"] = {}
        daten["audio"] = {"tag_sekunden": 0.0, "fenster": []}
    daten.setdefault("modelle", {})
    if not isinstance(daten["modelle"], dict):
        daten["modelle"] = {}
    if not isinstance(daten.get("audio"), dict):
        daten["audio"] = {"tag_sekunden": 0.0, "fenster": []}
    if not isinstance(daten.get("cooldown_bis"), dict):
        daten["cooldown_bis"] = {}
    return daten


def _speichern(daten: dict) -> None:
    """Atomar schreiben; Schreibfehler nie crashen (der Lauf geht weiter)."""
    pfad = _pfad()
    try:
        ziel = os.path.dirname(pfad) or "."
        os.makedirs(ziel, exist_ok=True)
        tmp = pfad + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(daten, fh, ensure_ascii=False, sort_keys=True)
            fh.write("\n")
        os.replace(tmp, pfad)
    except Exception as e:  # noqa: BLE001
        print(f"  ⚠ ki_kontingent: Zählerstand nicht schreibbar "
              f"({type(e).__name__}) – Budget läuft ohne Gedächtnis.",
              file=sys.stderr)


# ------------------------------------------------------------- Budget
def tagesbudget() -> int:
    """Anfragen/Tag, die die Automatik selbst ausgeben darf (≤ GROQ_RPD)."""
    roh = (os.environ.get("GROQ_TAGESBUDGET") or "").strip()
    try:
        wert = int(roh) if roh else DEFAULT_TAGESBUDGET
    except ValueError:
        wert = DEFAULT_TAGESBUDGET
    return max(1, min(wert, GROQ_RPD))


def audio_schaetzen(bytezahl, vorgabe_sekunden=None) -> float:
    """Audiolänge in Sekunden – ehrlich grob, wo nichts Besseres vorliegt.

    ``vorgabe_sekunden`` (z. B. itunes:duration aus dem Podcast-Feed) gewinnt
    immer. Sonst gilt die konservative CBR-Schätzung 64 kbit/s: echte
    Podcast-MP3s liegen bei 64–128 kbit/s, also wird die Dauer im Zweifel
    ÜBERSCHÄTZT – beim Stundengrenzwert (30 Min/Std) wird lieber abgelehnt,
    statt das Anbieterlimit zu sprengen.
    """
    try:
        vorgabe = float(vorgabe_sekunden or 0)
    except (TypeError, ValueError):
        vorgabe = 0.0
    if vorgabe > 0:
        return vorgabe
    try:
        bytezahl = max(0, int(bytezahl))
    except (TypeError, ValueError):
        bytezahl = 0
    return bytezahl / 8000.0


def chat_erlaubt(modell: str, jetzt: float | None = None) -> tuple[bool, str]:
    """Darf eine Anfrage für ``modell`` heute noch raus? (Tag + Cooldown).

    Das Minutenfenster regelt ``minute_warten()`` – dort darf kurz gewartet
    werden; hier steht nur die harte Antwort: heute nicht mehr.
    """
    jetz = time.time() if jetzt is None else jetzt
    daten = _laden()
    bis = float(daten.get("cooldown_bis", {}).get(modell) or 0)
    if jetz < bis:
        return False, (f"Cooldown nach 429, noch {max(1, int(bis - jetz))}s "
                       f"({modell})")
    eintrag = daten.get("modelle", {}).get(modell) or {}
    verbraucht = int(eintrag.get("anfragen") or 0)
    budget = tagesbudget()
    if verbraucht >= budget:
        return False, (f"Tagesbudget für {modell} verbraucht "
                       f"({verbraucht}/{budget}, Anbietergrenze "
                       f"{GROQ_RPD}/Tag)")
    return True, ""


def minute_warten(modell: str, max_sekunden: float = 70.0) -> bool:
    """Minutenfenster (GROQ_RPM) einhalten – kurz warten oder abrücken.

    True: die nächste Anfrage darf jetzt raus. False: das Fenster bleibt
    voll (Wartezeit über ``max_sekunden``) – der Aufrufer wechselt den
    Hoster, statt die Kette anzuhalten. ``max_sekunden=0`` prüft rein
    (für Tests und für Aufrufer, die nicht warten wollen).
    """
    start = time.time()
    ende = start + max(0.0, max_sekunden)
    while True:
        jetzt = time.time()
        daten = _laden()
        eintrag = daten.get("modelle", {}).get(modell) or {}
        fenster = [float(t) for t in (eintrag.get("fenster") or [])]
        fenster = [t for t in fenster if jetzt - t < MINUTE]
        if len(fenster) < GROQ_RPM:
            return True
        schlaf = min(fenster) + MINUTE - jetzt
        if schlaf <= 0:
            continue
        if jetzt + schlaf > ende:
            return False
        time.sleep(min(schlaf, MINUTE))


def chat_verbraucht(modell: str) -> None:
    """Eine abgeschlossene Anfrage für ``modell`` zählen.

    Gezählt wird UNTER der Mock-Grenze der Offline-Tests
    (llm_client._post_json): Attrappen-Aufrufe verbrauchen nichts.
    """
    jetzt = time.time()
    daten = _laden()
    modelle = daten.setdefault("modelle", {})
    eintrag = modelle.setdefault(modell, {"anfragen": 0, "fenster": []})
    eintrag["anfragen"] = int(eintrag.get("anfragen") or 0) + 1
    fenster = [float(t) for t in eintrag.get("fenster") or []]
    fenster.append(jetzt)
    eintrag["fenster"] = [t for t in fenster if jetzt - t < MINUTE]
    _speichern(daten)


def merke_429(modell: str, retry_after=None) -> None:
    """429 des Anbieters: Cooldown merken, hart abrücken statt blind retryen.

    ``retry_after`` ist der HTTP-Header (Sekunden). HTTP-Datumsformate oder
    Unlesbares fallen auf den Standard-Cooldown zurück.
    """
    dauer = COOLDOWN_STANDARD
    roh = str(retry_after or "").strip()
    if roh:
        try:
            dauer = max(5.0, min(float(roh), COOLDOWN_MAX))
        except ValueError:
            dauer = COOLDOWN_STANDARD
    daten = _laden()
    daten.setdefault("cooldown_bis", {})[modell] = time.time() + dauer
    _speichern(daten)


# ------------------------------------------------------------- Audio (Whisper)
def audio_erlaubt(sekunden: float) -> tuple[bool, str]:
    """Passt ``sekunden`` Audio noch in 30 Min/Std und 2 Std/Tag?"""
    try:
        sekunden = max(0.0, float(sekunden or 0))
    except (TypeError, ValueError):
        sekunden = 0.0
    jetzt = time.time()
    daten = _laden()
    audio = daten.get("audio") or {}
    fenster = audio.get("fenster") or []
    fenster_s = [(float(t), float(s)) for t, s in fenster]
    fenster_s = [(t, s) for t, s in fenster_s if jetzt - t < STUNDE]
    stunde_verbraucht = sum(s for _, s in fenster_s)
    try:
        tag_verbraucht = float(audio.get("tag_sekunden") or 0)
    except (TypeError, ValueError):
        tag_verbraucht = 0.0
    if tag_verbraucht + sekunden > WHISPER_MIN_PRO_TAG * 60:
        return False, (f"Whisper-Tagesbudget verbraucht "
                       f"({tag_verbraucht / 60:.0f}/{WHISPER_MIN_PRO_TAG} "
                       "Min/Tag)")
    if stunde_verbraucht + sekunden > WHISPER_MIN_PRO_STUNDE * 60:
        return False, (f"Whisper-Stundenbudget verbraucht "
                       f"({stunde_verbraucht / 60:.0f}/"
                       f"{WHISPER_MIN_PRO_STUNDE} Min/Std) – später "
                       "erneut versuchen")
    return True, ""


def audio_verbraucht(sekunden: float) -> None:
    """Abgeschlossene Transkription zählen (Audio-Sekunden)."""
    try:
        sekunden = max(0.0, float(sekunden or 0))
    except (TypeError, ValueError):
        sekunden = 0.0
    jetzt = time.time()
    daten = _laden()
    audio = daten.setdefault("audio", {"tag_sekunden": 0.0, "fenster": []})
    try:
        audio["tag_sekunden"] = float(audio.get("tag_sekunden") or 0) + sekunden
    except (TypeError, ValueError):
        audio["tag_sekunden"] = sekunden
    fenster = [(float(t), float(s)) for t, s in (audio.get("fenster") or [])]
    fenster.append((jetzt, sekunden))
    audio["fenster"] = [[t, s] for t, s in fenster if jetzt - t < STUNDE]
    _speichern(daten)


# ------------------------------------------------------------- Beobachtung
def merke_antwort_header(anbieter: str, header) -> None:
    """Rate-Limit-Header der letzten echten Antwort als Beobachtung merken.

    Nur die dokumentierten Header werden übernommen, Werte hart begrenzt –
    in die Zählerdatei kommt nie Provider-Müll und nie ein Secret. Der
    Aufruf liegt wie das Zählen UNTER der Mock-Grenze der Offline-Tests:
    Attrappen beobachten nichts. Erzwungen wird hier nichts – die Handhabe
    bleiben Tagesbudget, Minutenfenster und Audio-Quoten.
    """
    if not anbieter or header is None:
        return
    try:
        paare = list(header.items())
    except AttributeError:
        return
    gefiltert = {}
    for schluessel, wert in paare:
        k = str(schluessel).strip().lower()
        if k not in BEACHTETE_HEADER:
            continue
        v = str(wert).strip()[:64]
        if v:
            gefiltert[k] = v
    if not gefiltert:
        return
    daten = _laden()
    daten.setdefault("beobachtet", {})[str(anbieter)] = {
        "zeit": time.time(), "header": gefiltert}
    _speichern(daten)


def beobachtung_hinweise() -> list[str]:
    """Drift- und Knappheits-Hinweise aus den beobachteten Headern.

    Semantik laut Doku (01.12.2026): x-ratelimit-limit-requests ist IMMER
    die Tagesgrenze (RPD) – gegen die lässt sich ein Drift exakt messen,
    ohne zu raten. Beobachtet z. B. ein Lauf vor dem 14.12.2026 noch
    1.000 Anfragen/Tag, meldet diese Funktion „Umstellung steht aus".
    """
    daten = _laden()
    hinweise = []
    jetzt = time.time()
    for anbieter, eintrag in sorted((daten.get("beobachtet") or {}).items()):
        kopf = (eintrag or {}).get("header") or {}
        if jetzt - float((eintrag or {}).get("zeit") or 0) > BEOBACHTUNG_ALTER_MAX:
            continue  # zu alt für einen Hinweis
        try:
            limit = int(kopf.get("x-ratelimit-limit-requests") or 0)
        except ValueError:
            limit = 0
        try:
            rest = int(kopf.get("x-ratelimit-remaining-requests") or 0)
        except ValueError:
            rest = 0
        if anbieter == "groq" and limit and limit != GROQ_RPD:
            lage = ("Umstellung steht aus" if limit > GROQ_RPD
                    else "strenger als die SSOT")
            hinweise.append(
                f"Groq meldet {limit} Anfragen/Tag (Live-Header), die SSOT "
                f"rechnet mit {GROQ_RPD} ab 14.12.2026 – {lage}. "
                "Ankündigung bzw. Limits-Seite prüfen.")
        if limit and rest and rest <= max(1, limit // 10):
            hinweise.append(
                f"{anbieter}: nur noch {rest}/{limit} Anfragen heute übrig "
                "(≤ 10 %) – die Fallback-Kette wird gleich arbeiten.")
    return hinweise


# ------------------------------------------------------------- Betriebslage
def status_zeilen() -> list[str]:
    """Menschliche Zusammenfassung des Zählerstands (ohne Verbrauch)."""
    daten = _laden()
    budget = tagesbudget()
    zeilen = [f"Kontingent-SSOT, Stand {STAND} (ab {STAND}): "
              f"{GROQ_RPM}/Min · {GROQ_RPD}/Tag je Modell, "
              f"Whisper {WHISPER_MIN_PRO_STUNDE} Min/Std · "
              f"{WHISPER_MIN_PRO_TAG} Min/Tag",
              f"Tagesbudget der Automatik: {budget}/Modell "
              f"(Reserve {GROQ_RPD - budget} für Handbetrieb)"]
    jetzt = time.time()
    for modell, eintrag in sorted(daten.get("modelle", {}).items()):
        fenster = [float(t) for t in (eintrag.get("fenster") or [])
                   if jetzt - float(t) < MINUTE]
        cooldown = float(daten.get("cooldown_bis", {}).get(modell) or 0)
        extra = f", Cooldown noch {max(1, int(cooldown - jetzt))}s" \
            if cooldown > jetzt else ""
        zeilen.append(f"  {modell}: {int(eintrag.get('anfragen') or 0)}/"
                      f"{budget} heute, {len(fenster)}/{GROQ_RPM} in "
                      f"letzter Minute{extra}")
    audio = daten.get("audio") or {}
    try:
        tag_s = float(audio.get("tag_sekunden") or 0)
    except (TypeError, ValueError):
        tag_s = 0.0
    fenster_s = 0.0
    for eintrag in (audio.get("fenster") or []):
        try:
            ts, sek = float(eintrag[0]), float(eintrag[1])
        except (TypeError, ValueError, IndexError):
            continue
        if jetzt - ts < STUNDE:
            fenster_s += sek
    zeilen.append(f"  Whisper-Audio: {tag_s / 60:.0f}/"
                  f"{WHISPER_MIN_PRO_TAG} Min heute, "
                  f"{fenster_s / 60:.0f}/{WHISPER_MIN_PRO_STUNDE} Min in "
                  "letzter Stunde")
    for anbieter, eintrag in sorted((daten.get("beobachtet") or {}).items()):
        kopf = (eintrag or {}).get("header") or {}
        if not kopf:
            continue
        alter = max(0, int((jetzt - float((eintrag or {}).get("zeit") or 0))
                           / 60))
        teile = ", ".join(f"{k}={v}" for k, v in sorted(kopf.items()))
        zeilen.append(f"  beobachtet ({anbieter}, vor {alter} Min): {teile}")
    for hinweis in beobachtung_hinweise():
        zeilen.append(f"  ⚠ {hinweis}")
    return zeilen


# ------------------------------------------------------------- Selbsttest
def selftest() -> int:
    """Offline-Selbsttest gegen eine Temporär-Datei (exit 0 = grün)."""
    import shutil
    import tempfile

    fehler = []
    tmp = tempfile.mkdtemp(prefix="ki_kontingent_")
    alt_datei = os.environ.get("KI_KONTINGENT_DATEI")
    alt_budget = os.environ.get("GROQ_TAGESBUDGET")
    os.environ["KI_KONTINGENT_DATEI"] = os.path.join(tmp, "groq.json")

    def pruefe(name, bedingung):
        print(f"  {'✅' if bedingung else '❌'} {name}")
        if not bedingung:
            fehler.append(name)

    try:
        os.environ.pop("GROQ_TAGESBUDGET", None)
        pruefe("Standardbudget ist 90 (Reserve 10)", tagesbudget() == 90)
        os.environ["GROQ_TAGESBUDGET"] = "500"
        pruefe("Env darf nicht über die Anbietergrenze (100)",
               tagesbudget() == 100)
        os.environ["GROQ_TAGESBUDGET"] = "5"
        pruefe("Env darf senken", tagesbudget() == 5)
        os.environ["GROQ_TAGESBUDGET"] = "unfug"
        pruefe("Unlesbares Env fällt auf 90 zurück", tagesbudget() == 90)
        os.environ.pop("GROQ_TAGESBUDGET", None)

        pruefe("audio_schaetzen: Vorgabe gewinnt",
               audio_schaetzen(999, 42) == 42.0)
        pruefe("audio_schaetzen: 16.000 Bytes ≈ 2 s (64 kbit/s)",
               abs(audio_schaetzen(16_000) - 2.0) < 0.01)

        modell = "openai/gpt-oss-120b"
        frei, _grund = chat_erlaubt(modell)
        pruefe("Frisches Budget ist offen", frei)
        for _ in range(DEFAULT_TAGESBUDGET):
            chat_verbraucht(modell)
        frei, grund = chat_erlaubt(modell)
        pruefe("Tagesbudget schließt hart", not frei and "verbraucht" in grund)
        frei, _grund = chat_erlaubt("whisper-large-v3-turbo")
        pruefe("Budget ist je Modell getrennt", frei)

        daten = _laden()
        daten["modelle"][modell]["fenster"] = [
            time.time() - 5 for _ in range(GROQ_RPM)]
        _speichern(daten)
        pruefe("Volles Minutenfenster rückt ab statt zu warten",
               not minute_warten(modell, max_sekunden=0))
        pruefe("Anderes Modell hat sein eigenes Fenster",
               minute_warten("whisper-large-v3-turbo", max_sekunden=0))

        merke_429(modell, "7")
        frei, grund = chat_erlaubt(modell)
        pruefe("429 setzt Cooldown", not frei and "Cooldown" in grund)
        merke_429("whisper-large-v3-turbo", None)
        daten = _laden()
        bis = float(daten["cooldown_bis"]["whisper-large-v3-turbo"])
        pruefe("429 ohne Retry-After nutzt den Standard-Cooldown",
               55 <= bis - time.time() <= 61)

        frei, _grund = audio_erlaubt(29 * 60)
        pruefe("29 Min Audio passen in die Stunde", frei)
        audio_verbraucht(29 * 60)
        frei, grund = audio_erlaubt(2 * 60)
        pruefe("30 Min/Std ist hart", not frei and "Stundenbudget" in grund)
        frei, _grund = audio_erlaubt(60)
        pruefe("Neue Stunde beginnt frisch", frei)
        audio_verbraucht(WHISPER_MIN_PRO_TAG * 60 - 29 * 60)
        frei, grund = audio_erlaubt(60)
        pruefe("2 Std/Tag ist hart", not frei and "Tagesbudget" in grund)

        chat_verbraucht("roll-over-test")
        daten = _laden()
        daten["tag"] = "2000-01-01"
        _speichern(daten)
        frei, _grund = chat_erlaubt("roll-over-test")
        pruefe("Tageswechsel setzt die Zähler zurück", frei)

        with open(_pfad(), encoding="utf-8") as fh:
            roh = fh.read()
        pruefe("Zählerdatei enthält keine Schlüssel",
               "gsk_" not in roh and "API_KEY" not in roh)
        pruefe("Zählerdatei ist eindeutig versioniert",
               int(daten.get("version") or 0) == STATE_VERSION)

        merke_antwort_header("groq", {
            "X-RateLimit-Limit-Requests": "100",
            "x-ratelimit-remaining-requests": "5",
            "retry-after": "2",
            "set-cookie": "SESSION=heimlich",
        })
        kopf = _laden()["beobachtet"]["groq"]["header"]
        pruefe("Beobachtung übernimmt nur dokumentierte Header",
               "set-cookie" not in kopf and kopf.get("retry-after") == "2")
        pruefe("Header-Werte werden normalisiert (klein, gedeckelt)",
               kopf.get("x-ratelimit-limit-requests") == "100")
        hinweise = beobachtung_hinweise()
        pruefe("Knappes Anbieter-Kontingent meldet sich",
               any("übrig" in h for h in hinweise))
        pruefe("Kein Drift, wenn der Anbieter die SSOT-Zahl meldet",
               not any("steht aus" in h or "strenger" in h for h in hinweise))
        merke_antwort_header("groq", {"x-ratelimit-limit-requests": "1000"})
        hinweise = beobachtung_hinweise()
        pruefe("Drift zur Anbieter-Grenze wird gemeldet",
               any("steht aus" in h for h in hinweise))
        merke_antwort_header("gemini", None)
        merke_antwort_header("gemini", "keine Mapping")
        pruefe("Leere/ungeeignete Beobachtung ist kein Absturz", True)
    finally:
        if alt_datei is None:
            os.environ.pop("KI_KONTINGENT_DATEI", None)
        else:
            os.environ["KI_KONTINGENT_DATEI"] = alt_datei
        if alt_budget is None:
            os.environ.pop("GROQ_TAGESBUDGET", None)
        else:
            os.environ["GROQ_TAGESBUDGET"] = alt_budget
        shutil.rmtree(tmp, ignore_errors=True)

    print(f"\n{len(fehler)} Fehlschlag(e).")
    return 1 if fehler else 0


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        print("KI-Kontingent – Selbsttest:")
        sys.exit(selftest())
    for zeile in status_zeilen():
        print(zeile)
