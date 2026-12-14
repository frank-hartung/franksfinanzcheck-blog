#!/usr/bin/env python3
"""newsletter_versand.py – der Mail-Versand des Newsletters im Eigenbetrieb.

ERSETZT (24.09.2026): die Brevo-API-Ebene (Kampagnen, sendTest/sendNow,
Kontakt-Nachträge) in newsletter_digest.py. Brevo ist raus, weil jede
Änderung seiner API und Kontosemantik den Versand kaputt machte (drei
Reparatur-Reports in einer Woche: leere Testliste, „Testmails nur an
bestehende Kontakte“, Teilversand-Zustände).

ARCHITEKTUR (Details: docs/ANLEITUNG-NEWSLETTER-EIGENBETRIEB.md)
  Adressen    Cloudflare Worker (KV) – nie in diesem Repo (Repo ist ÖFFENTLICH:
              das Journal speichert nur Adress-HASHES, nie Roh-Adressen).
  Versand     dieser Aufruf, EIN Mailer für ALLES:
                – Liste (Di/Fr):   --send-file  (Empfänger-Datei aus dem Digest)
                – Test:            --send-file  (1 Empfänger, gleiche Regeln)
                – Bestätigung:     --bestaetigung TOKEN  (Worker holt Adresse)
                – Nachgang:        --nachgang  (offene Bestätigungen, ≤3×)
  Transport   resend (Default, API-Key) | smtp (jedes Postfach) | dryrun
              – pro EMPFÄNGER eine Mail (echte Envelope, eigener
                List-Unsubscribe-Link, kein BCC-Trick),
              – Rate-Limit (Standard 40/Minute, konfigurierbar),
              – transienter Fehler: genau ein Retry nach Pause,
              – harte Bounce (SMTP 5xx): Empfänger wird unterdrückt
                (Worker: /export/versuch ergebnis=bounce).

NUR Standardbibliothek – der Versand-Workflow installiert bewusst nichts.

Umgabe (vom Workflow als env gesetzt, nie als Skripttext-Interpolation):
  NEWSLETTER_TRANSPORT         resend | smtp | dryrun  (sonst Studio-Konfig)
  RESEND_API_KEY               für transport=resend
  NEWSLETTER_SMTP_HOST/PORT/USER/PASS/SECURE   für transport=smtp
  NEWSLETTER_WORKER_BASE       https://abos.franksfinanzcheck.de
  NEWSLETTER_WORKER_EXPORT_KEY Leseschlüssel (gleich Worker-Secret EXPORT_KEY)
  NEWSLETTER_WORKER_WRITE_KEY  Pflicht für Token-/Personen-Exporte; eigener,
                               vom Leseschlüssel verschiedener Schlüssel

Exit: 0 = alles zugestellt (oder dry-run) · 1 = Teilversand · 2 = Fehler.
"""
from __future__ import annotations

import argparse
import datetime
import html as _html
import json
import os
import re
import smtplib
import socket
import socketserver
import tempfile
import ssl
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from email.message import EmailMessage
from email.utils import formataddr, make_msgid

BLOG_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import newsletter_studio as studio      # noqa: E402  (Marke, Rechtliches, eine Quelle)

JOURNAL_REL = os.path.join("data", "newsletter_journal.jsonl")
GRUND_URL = getattr(studio, "GRUND_URL", "https://franksfinanzcheck.de")
RESEND_URL = "https://api.resend.com/emails"
HAERT_BOUNCE_MUSTER = re.compile(
    r"user unknown|no such user|undeliverable|invalid recipient|does not exist|"
    r"unknown user|mailbox unavailable|5\.1\.[12]|account is deactivated", re.I)

# ---------------------------------------------------- Kante vs. Anbieter
# Der User-Agent ist Teil der Zustellung, nicht Kosmetik: ohne ihn schickt
# urllib `Python-urllib/3.x`, und Cloudflares Signaturfilter (Error 1010)
# weist GENAU DAS ab, bevor die Anfrage den Anbieter erreicht. Vorfall
# 25.09.2026: der erste Testversand der Zone starb an der KANTE (HTTP 403 ·
# Error 1010 im Journal: data/newsletter_journal.jsonl), während die
# Zustellbarkeits-Wache – mit eigenem User-Agent – B0 grün meldete. Zwei
# Signaturen, zwei Wahrheiten im selben Lauf. Deshalb ist `api_headers`
# jetzt EINE Quelle für den Versandweg UND die Vorprüfung (B0 der Wache).
UA_KENNUNG = ("FranksFinanzcheck-Newsletter/1.0 "
              "(+https://franksfinanzcheck.de; mailto:kontakt@franksfinanzcheck.de)")
# Marker der Cloudflare-KANTE in der Antwort – nicht des Anbieters. Die
# 1010-Seite nennt „browser's signature“; „Just a moment“ ist die
# Bot-Falle derselben Kante. Ein 403 OHNE diese Marker ist eine echte
# Absage des Anbieters (Key, Domain, Rate-Limit) und ein anderer Befund.
KANTEN_MUSTER = re.compile(
    r"(1010|browser.?s signature|Access denied[^\"]*signature|Just a moment)", re.I)

DEFAULT_RAT_PRO_MINUTE = 40
MAX_RETRY_PAUSE_SEK = 20
NACHGANG_MIN_MINUTEN_DEFAULT = 15
NACHGANG_MAX_VERSUCHE = 3
# Mindestabstand zwischen zwei Nachgang-Mails an DIESELBE Adresse – UNABHÄNGIG
# vom Alter der Anmeldung (Befund P1, 13.12.2026). Vorher stand hier ein
# „und“: die Pause galt nur, solange die Anmeldung jünger als
# NACHGANG_MIN_MINUTEN war. 15 Minuten nach der Anmeldung fiel die Sperre weg –
# ein Lauf um :17 nach einem Lauf um :05 schickte dieselbe Mail erneut.
NACHGANG_SPERRE_MINUTEN = 60
SMTP_PORT_DEFAULT = 587
# Referenz auf das Standard-urlopen: ist es ersetzt (Selbsttest), gilt die
# Ersetzung als Netzgrenze (Muster aus net_safety).
_STDLIB_URLOPEN = urllib.request.urlopen
# Live-Transporte (resend/smtp) brauchen einen STABILEN Hash-Schlüssel: ohne
# ihn wäre hash16 ein ungesalzener SHA-256 und im öffentlichen Journal gegen
# geratene Adressen nachrechenbar (Befund P2, 13.12.2026). Die Altverfahren-
# Ausnahme gilt nur noch für dryrun/Selbsttest und ausdrücklich per
# FF_NEWSLETTER_TESTMODUS=1.
LIVE_TRANSPORTE = ("resend", "smtp")


# ------------------------------------------------------------------ Grundlagen
def jetzt_iso() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


def _hash_schluessel(env: dict | None = None) -> bytes:
    """Geheimer Schlüssel für hash16 (Sicherheitsaudit 14.10.2026, H-04).

    Reihenfolge:
      1. Secret NEWSLETTER_HASH_KEY (empfohlen, ≥ 32 Zeichen)
      2. abgeleitet aus RESEND_API_KEY (ist in jedem Resend-Versandlauf
         gesetzt) – stabil über Läufe, damit der Duplikatsschutz
         (letzte_ausgabe) weiter greift, aber für Außenstehende nicht
         nachrechenbar
      3. kein Schlüssel: NUR für den Selbsttest/Trockenlauf (dryrun).
         Für einen echten Versand verweigert `pruefe_hash_schluessel`
         den Start (Befund P2, 13.12.2026: hash16 fiel im Live-SMTP-Betrieb
         auf ungesalzenes SHA-256 zurück – im öffentlichen Journal gegen
         geratene Adressen prüfbar).
    """
    import hashlib
    import hmac
    env = env if env is not None else os.environ
    eigen = (env.get("NEWSLETTER_HASH_KEY") or "").strip()
    if eigen:
        return eigen.encode("utf-8")
    resend = (env.get("RESEND_API_KEY") or "").strip()
    if resend:
        # Ableitung per HMAC (Secret als Schlüssel, fester Kontext) – kein
        # nackter Hash über das Secret (CodeQL py/weak-sensitive-data-hashing).
        return hmac.new(resend.encode("utf-8"), b"ff-newsletter-hash16|v1",
                        hashlib.sha256).digest()
    return b""


def _testmodus(env: dict | None = None) -> bool:
    """True = isolierter Test-/Trockenlauf (darf ohne Hash-Schlüssel laufen)."""
    env = env if env is not None else os.environ
    return (env.get("FF_NEWSLETTER_TESTMODUS") or "").strip() == "1"


def pruefe_hash_schluessel(env: dict | None = None) -> None:
    """Fail-closed: Live-Versand ohne stabilen Hash-Schlüssel ist gesperrt.

    Warum (Befund P2, 13.12.2026): SMTP war ohne NEWSLETTER_HASH_KEY UND ohne
    RESEND_API_KEY erlaubt. Dann lieferte `hash16` die ersten 16 Zeichen eines
    ungesalzenen SHA-256 – und genau dieser Hash steht im öffentlichen Journal
    (data/newsletter_journal.jsonl). Wer eine Adresse vermutet, rechnet den
    Hash nach und weiß, ob diese Person den Newsletter bekommt (Audit H-04).

    Ein Trockenlauf oder ein isolierter Test (`FF_NEWSLETTER_TESTMODUS=1`)
    braucht keinen Schlüssel; ein echter Versand schon.
    """
    if _testmodus(env) or _hash_schluessel(env):
        return
    raise SystemExit(
        "❌ Newsletter-Versand ohne stabilen Hash-Schlüssel gesperrt: "
        "RESEND_API_KEY oder NEWSLETTER_HASH_KEY setzen (openssl rand -hex 32) – "
        "sonst stünden im öffentlichen Journal nachrechenbare Adress-Hashes "
        "(ungesalzener SHA-256). Nichts versendet.")


def hash16(adresse: str) -> str:
    """Adress-Pseudonym für Journal und Versandstatus – das Repo ist
    öffentlich, deshalb NIE die Roh-Adresse in Git.

    SICHERHEIT (Audit 14.10.2026, H-04): Ein ungesalzener SHA-256 einer
    E-Mail-Adresse ist KEIN Schutz – wer eine Adresse vermutet (oder eine
    geleakte Adressliste hat), rechnet den Hash nach und weiß, dass diese
    Person den Newsletter bekommt. Deshalb HMAC-SHA-256 mit geheimem
    Schlüssel (siehe _hash_schluessel). 16 Hex-Zeichen (64 Bit) genügen für
    Duplikate und Reihenfolgen. Ohne jeden Schlüssel (nur Selbsttest/
    Trockenlauf) gilt das Altverfahren."""
    import hashlib
    import hmac
    norm = adresse.lower().encode("utf-8")
    schluessel = _hash_schluessel()
    if schluessel:
        return hmac.new(schluessel, norm, hashlib.sha256).hexdigest()[:16]
    return hashlib.sha256(norm).hexdigest()[:16]


def lese_json_datei(pfad: str) -> dict:
    with open(pfad, encoding="utf-8") as fh:
        return json.load(fh)


def journal_zeile(root: str, zeile: dict) -> None:
    pfad = os.path.join(root, JOURNAL_REL)
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    with open(pfad, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(zeile, ensure_ascii=False) + "\n")


def api_headers(key: str = "", *, json_body: bool = False) -> dict:
    """DIE Kopfzeilen des Anbieter-Wegs – Versand UND Vorprüfung.

    Eine Quelle für beide Seiten: die Zustellbarkeits-Wache fragt die
    Resend-API mit exakt dieser Signatur ab (B0). Vorher baute jede Seite
    ihre eigenen Kopfzeilen – die Wache fragte mit `FranksFinanzcheck-
    Zustellbarkeitswaechter/1.0`, der Versand mit urllib-Default, und
    genau dazwischen lag der 403/1010-Block vom 25.09.2026.

    `key` = Bearer der Resend-API. Der Worker-Export nutzt stattdessen
    `x-ff-key` (siehe `worker_abfrage`).
    """
    kopf = {"Accept": "application/json", "User-Agent": UA_KENNUNG}
    if json_body:
        kopf["Content-Type"] = "application/json"
    if key:
        kopf["Authorization"] = f"Bearer {key}"
    return kopf


def kanten_block(status: int, koerper: str) -> bool:
    """True = die Antwort kam von der Cloudflare-KANTE, nicht vom Anbieter.

    403 mit 1010-Marke heißt: die Anfrage hat den Anbieter nie erreicht.
    Das ist kein „Absender-Problem“ – wer das verwechselt, sucht tagelang
    in der Domain-Konfiguration (Lauf #21 vom 23.09.2026). Deshalb liegt
    die Erkennung hier an EINER Stelle; die Wache importiert sie.
    """
    if status != 403:
        return False
    return bool(KANTEN_MUSTER.search(koerper or ""))


def _oeffne(anfrage: urllib.request.Request, zeit_limited: float):
    """Öffnet eine Anfrage mit Schutz gegen Credential-Abfluss per Redirect.

    Befund P2 (13.12.2026): urllib kopiert bei einer 3xx-Weiterleitung ALLE
    Kopfzeilen mit – auch `Authorization`/`X-FF-Key` an einen fremden Host.
    Unser eigener Weiterleitungs-Handler aus `net_safety` prüft das Ziel UND
    entfernt Berechtigungen bei einem Origin-/Schemawechsel.
    """
    if urllib.request.urlopen is not _STDLIB_URLOPEN:
        # Testfall: `urlopen` ist kontrolliert ersetzt (Selbsttest). Dann ist
        # das die ehrliche Netzgrenze – kein echter Aufruf daneben.
        return urllib.request.urlopen(anfrage, timeout=zeit_limited)
    import sys as _sys
    skript_verzeichnis = os.path.dirname(os.path.abspath(__file__))
    if skript_verzeichnis not in _sys.path:
        _sys.path.insert(0, skript_verzeichnis)
    try:
        import net_safety as _net
    except ImportError:  # pragma: no cover – Mailer läuft auch ohne Nachbarmodul
        return urllib.request.urlopen(anfrage, timeout=zeit_limited)
    oeffner = urllib.request.build_opener(
        _net._SichererRedirectHandler(erlaube_loopback=False))
    return oeffner.open(anfrage, timeout=zeit_limited)


def _http_json(url: str, payload: dict | None = None, key: str | None = None,
               methode: str | None = None, zeit_limited: int = 30,
               headers: dict | None = None) -> tuple[int, dict | str]:
    """POST/GET als JSON. key = Bearer; `headers` ergänzt (z. B. `x-ff-key`).
    → (HTTP-Status, geparst-JSON-oder-Rohstring)."""
    # `key` ist der BEARER des Anbieters (Resend). Der Worker-Export schickt
    # den Schlüssel NUR als `x-ff-key` – ein Bearer an abos.… wäre ein zweites
    # Secret im Klartext, das dort niemand liest.
    kopf = api_headers("" if headers else (key or ""), json_body=payload is not None)
    kopf.update(headers or {})
    daten = None
    if payload is not None:
        daten = json.dumps(payload).encode("utf-8")
    anfrage = urllib.request.Request(url, data=daten, headers=kopf,
                                     method=methode or ("POST" if daten else "GET"))
    try:
        with _oeffne(anfrage, zeit_limited) as antwort:
            roh = antwort.read().decode("utf-8", "replace")
            try:
                return antwort.status, json.loads(roh)
            except json.JSONDecodeError:
                return antwort.status, roh
    except urllib.error.HTTPError as exc:
        roh = exc.read().decode("utf-8", "replace")
        try:
            return exc.code, json.loads(roh)
        except json.JSONDecodeError:
            return exc.code, roh
    except (urllib.error.URLError, socket.timeout, OSError) as exc:
        raise RuntimeError(f"Netzwerkfehler ({url}): {exc}") from exc


# ------------------------------------------------------------------ Transport
def transport_waehle(root: str, konf: dict, env: dict | None = None) -> tuple[str, dict]:
    """→ (Name, Einstellungen). Präzedenz: env > Studio-JSON > Default resend."""
    env = env if env is not None else os.environ
    versand = (konf.get("email") or {}).get("versand") or {}
    name = env.get("NEWSLETTER_TRANSPORT") or versand.get("transport") or "resend"
    if name not in ("resend", "smtp", "dryrun"):
        raise SystemExit(f"❌ Newsletter-Versand: unbekannter Transport „{name}“ "
                         "(erlaubt: resend, smtp, dryrun)")
    rat = int(versand.get("rat_pro_minute") or DEFAULT_RAT_PRO_MINUTE)
    return name, {
        "rat_pro_minute": max(1, rat),
        "resend_key": env.get("RESEND_API_KEY") or env.get("NEWSLETTER_RESEND_KEY") or "",
        "smtp_host": env.get("NEWSLETTER_SMTP_HOST") or "",
        "smtp_port": int(env.get("NEWSLETTER_SMTP_PORT") or SMTP_PORT_DEFAULT),
        "smtp_user": env.get("NEWSLETTER_SMTP_USER") or "",
        "smtp_pass": env.get("NEWSLETTER_SMTP_PASS") or "",
        "smtp_secure": (env.get("NEWSLETTER_SMTP_SECURE") or "starttls").lower(),
    }


def mailto_abmeldung(konf: dict | None = None) -> str:
    """Der formlose Widerruf per Mail – gilt ohne Token, ohne Worker, ohne JS.

    § 7 UWG / Art. 7 Abs. 3 DSGVO: der Widerruf darf kein Sonderwissen
    verlangen. `mailto:` mit Betreff ist der Weg, der in jedem Client
    funktioniert, auch wenn der One-Click-Header fehlt oder der Empfänger
    (Testversand) kein Abo-Token hat.
    """
    adresse = "kontakt@franksfinanzcheck.de"
    if konf:
        adresse = str((konf.get("email") or {}).get("antwort_an") or adresse).strip()
    if "<" in adresse and ">" in adresse:
        adresse = adresse[adresse.find("<") + 1:adresse.find(">")].strip()
    subj = urllib.parse.quote("Newsletter abmelden")
    body = urllib.parse.quote("Bitte diese Adresse vom Spar-Newsletter abmelden.")
    return f"mailto:{adresse}?subject={subj}&body={body}"


def one_klick_https(token: str, env: dict | None = None) -> str:
    """HTTPS-One-Click (RFC 8058) – NUR mit echtem Token UND Worker.

    Leerer Token erzeugt bewusst keinen `?token=`-Link: das wäre ein toter
    Anker, Gmail blendet den Abmelde-Knopf dafür aus, und die Infoseite
    kann den Klick nicht ausführen. Ohne Token bleibt der mailto-Weg.
    """
    token = (token or "").strip()
    if not token:
        return ""
    env = env if env is not None else os.environ
    base = (env.get("NEWSLETTER_WORKER_BASE") or "").rstrip("/")
    if not base:
        return ""
    return f"{base}/abmeldung?token={urllib.parse.quote(token, safe='')}"


def one_klick_abmeldung(token: str, env: dict | None = None) -> str:
    """Kompatible Fassade: HTTPS wenn möglich, sonst mailto – nie leerer Token."""
    return one_klick_https(token, env) or mailto_abmeldung()


def abmelde_koepfe(token: str, env: dict | None = None,
                   konf: dict | None = None) -> dict:
    """List-Unsubscribe immer, One-Click-POST nur wenn HTTPS wirklich geht.

    RFC 2369 erlaubt mehrere Ziele. RFC 8058 (`List-Unsubscribe-Post`)
    darf NUR stehen, wenn die HTTPS-URL einen headless POST/GET sofort
    abmeldet – sonst schickt Gmail einen POST an einen mailto-URI oder
    eine statische Seite, und der Knopf ist Schauspiel.
    """
    https = one_klick_https(token, env)
    teile = []
    if https:
        teile.append(f"<{https}>")
    teile.append(f"<{mailto_abmeldung(konf)}>")
    kopf = {"List-Unsubscribe": ", ".join(teile)}
    if https:
        kopf["List-Unsubscribe-Post"] = "List-Unsubscribe=One-Click"
    return kopf


def kopfzeilen_liste(token: str, env: dict | None = None, konf: dict | None = None,
                     *, transaktional: bool = False) -> dict:
    """Alle listenrelevanten Kopfzeilen an einer Stelle (Resend + SMTP)."""
    kopf = abmelde_koepfe(token, env, konf)
    kopf["List-Id"] = "FranksFinanzcheck Spar-Newsletter <news.franksfinanzcheck.de>"
    if not transaktional:
        kopf["Precedence"] = "bulk"
    return kopf


def resend_payload(empfaenger: dict, konf: dict, env: dict | None = None) -> dict:
    """Reines Payload-Modell (für Tests OHNE Netz). Der Abmeldelink ist
    pro Empfänger real (Token) – kein Platzhalter, kein Provider-Routing,
    und ohne Token trotzdem ein gültiger mailto-Widerruf."""
    e_mail = (konf.get("email") or {})
    absender = e_mail.get("absender") or {}
    token = empfaenger.get("token") or ""
    return {
        "from": formataddr((str(absender.get("name") or "FranksFinanzcheck"),
                            str(absender.get("email") or "news@franksfinanzcheck.de"))),
        "to": [empfaenger["email"]],
        "subject": empfaenger.get("betreff") or (e_mail.get("betreff_default") or "FranksFinanzcheck"),
        "html": empfaenger["html"],
        "text": empfaenger.get("text") or "",
        "reply_to": e_mail.get("antwort_an") or "",
        "headers": kopfzeilen_liste(token, env, konf,
                                    transaktional=bool(empfaenger.get("transaktional"))),
        # Tracking aus – EIGENES Versprechen (Studio: tracking_oeffnungen=false,
        # Datenschutz-§8), unabhängig vom Konto-Default von Resend: ohne diese
        # Felder würde der Resend-Konto-Default (open_tracking=true) gelten.
        "open_tracking": False,
        "click_tracking": False,
    }


def resend_senden(payload: dict, key: str) -> tuple[bool, str]:
    """→ (ok, meldung). 429 wird genau einmal nach 20 s wiederholt.

    Ein Kanten-Block (403 mit 1010-Marke) wird NICHT wiederholt: dieselbe
    Signatur trifft dieselbe Regel, und ein zweiter Versuch kostet nur
    Zeit. Er wird auch nicht als Anbieter-Absage gemeldet – die Meldung
    sagt, wo das Problem sitzt (Kante) und was hilft (User-Agent/Filter).
    """
    for versuch in (1, 2):
        try:
            status, antwort = _http_json(RESEND_URL, payload, key=key)
        except RuntimeError as exc:
            if versuch == 1:
                time.sleep(MAX_RETRY_PAUSE_SEK)
                continue
            return False, f"netzwerk: {exc}"
        if status in (200, 202):
            return True, "annimmt"
        roh = antwort if isinstance(antwort, str) else json.dumps(antwort, ensure_ascii=False)
        if kanten_block(status, roh):
            return False, (f"HTTP {status} · KANTE (Error 1010, Signaturfilter): "
                           "die Anfrage hat Resend nie erreicht – sie wurde am "
                           "Cloudflare-Rand abgewiesen. Kein Wiederholen "
                           "(dieselbe Signatur, dieselbe Regel); der User-Agent "
                           f"dieses Aufrufs ist „{UA_KENNUNG.split(' ')[0]}…“.")
        meldung = f"HTTP {status}"
        if isinstance(antwort, dict):
            meldung += f": {json.dumps(antwort, ensure_ascii=False)[:200]}"
        elif isinstance(antwort, str):
            meldung += f": {antwort[:200]}"
        if status == 429 and versuch == 1:
            time.sleep(MAX_RETRY_PAUSE_SEK)
            continue
        return False, meldung
    return False, "unklar nach Retry"


def letzter_fehler(root: str, ausgabe: str = "") -> str:
    """Der jüngste Fehler-Eintrag des Journals – für die ❌-Zeile des Digests
    (und damit für die Annotation im Lauf).

    Das Journal trägt nur Adress-Hashes und die Anbieter-Meldung, also
    nichts, was nicht zitiert werden dürfte. Genau diese Meldung fehlte am
    25.09.2026 im Lauf-Protokoll: die Annotation sagte „nichts versendet“,
    die Ursache (Kante/1010) stand nur im Journal.
    """
    pfad = os.path.join(root, JOURNAL_REL)
    try:
        with open(pfad, encoding="utf-8") as fh:
            zeilen = fh.readlines()
    except OSError:
        return ""
    for zeile in reversed(zeilen):
        try:
            eintrag = json.loads(zeile)
        except (json.JSONDecodeError, TypeError):
            continue
        if str(eintrag.get("status")) not in ("fehler", "bounce", "weich"):
            continue
        # Ausgabe-Filter nur, wenn sie greift: ein Testversand schreibt
        # `test-<datum>` – ohne Filter bliebe die Meldung sonst an einem
        # Nachgang-Lauf hängen, der später im selben Journal landete.
        if ausgabe and eintrag.get("ausgabe") != ausgabe:
            continue
        return f"{eintrag.get('status')}: {str(eintrag.get('detail') or '').strip()}"[:220]
    return ""


def smtp_mime_bauen(empfaenger: dict, konf: dict, env: dict | None = None) -> EmailMessage:
    """Pro Empfänger eine echte Mail (Envelop 1:1) – kein BCC-Envelop,
    damit Bounce und Abmeldung sauber auf EINE Adresse referenzieren."""
    e_mail = (konf.get("email") or {})
    absender = e_mail.get("absender") or {}
    msg = EmailMessage()
    msg["From"] = formataddr((str(absender.get("name") or "FranksFinanzcheck"),
                              str(absender.get("email") or "news@franksfinanzcheck.de")))
    msg["To"] = empfaenger["email"]
    msg["Subject"] = empfaenger.get("betreff") or (e_mail.get("betreff_default") or "FranksFinanzcheck")
    reply = e_mail.get("antwort_an") or ""
    if reply:
        msg["Reply-To"] = reply
    token = empfaenger.get("token") or ""
    for name, wert in kopfzeilen_liste(
            token, env, konf, transaktional=bool(empfaenger.get("transaktional"))).items():
        msg[name] = wert
    if empfaenger.get("preheader"):
        msg["X-Preheader"] = str(empfaenger["preheader"])[:300]
    msg["Message-ID"] = make_msgid(domain="franksfinanzcheck.de")
    text = empfaenger.get("text") or ""
    if text:
        msg.set_content(text)
    msg.add_alternative(empfaenger["html"], subtype="html")
    return msg


def smtp_senden(empfaenger: dict, konf: dict, einstellungen: dict,
                env: dict | None = None) -> tuple[str, str]:
    """→ (status, meldung): zugestellt | weich | hart | netzwerk."""
    msg = smtp_mime_bauen(empfaenger, konf, env)
    host = einstellungen["smtp_host"]
    if not host:
        return "fehler", "SMTP-Host nicht konfiguriert (NEWSLETTER_SMTP_HOST)"
    for versuch in (1, 2):
        try:
            if einstellungen["smtp_secure"] == "ssl":
                ctx = ssl.create_default_context()
                conn = smtplib.SMTP_SSL(host, einstellungen["smtp_port"], timeout=45, context=ctx)
            else:
                conn = smtplib.SMTP(host, einstellungen["smtp_port"], timeout=45)
            with conn:
                if einstellungen["smtp_secure"] == "starttls":
                    conn.starttls(context=ssl.create_default_context())
                # "keine" = plain (lokaler Relay, Selftest-Sink) – sonst starttls.
                if einstellungen["smtp_user"]:
                    conn.login(einstellungen["smtp_user"], einstellungen["smtp_pass"])
                fehler_dict = conn.send_message(msg)
            if not fehler_dict:
                return "zugestellt", "annahmen"
            code, antwort = next(iter(fehler_dict.values()))
            meldung = antwort.decode("utf-8", "replace")[:200] if antwort else ""
            return ("hart" if code >= 500 else "weich", f"SMTP {code} {meldung}")
        except smtplib.SMTPRecipientsRefused as exc:
            if exc.recipients:
                code, antwort = next(iter(exc.recipients.values()))
                meldung = antwort.decode("utf-8", "replace")[:200] if antwort else ""
                return ("hart" if code >= 500 else "weich", f"SMTP {code} {meldung}")
            return "weich", f"SMTP-Abweisung: {str(exc)[:200]}"
        except (smtplib.SMTPException, socket.timeout, OSError) as exc:
            if versuch == 1:
                time.sleep(MAX_RETRY_PAUSE_SEK)
                continue
            return "netzwerk", str(exc)[:200]
    return "netzwerk", "unklar nach Retry"


# ------------------------------------------------------------------ Worker-Export
def worker_konfig(env: dict | None = None) -> tuple[str, str]:
    env = env if env is not None else os.environ
    base = (env.get("NEWSLETTER_WORKER_BASE") or "").rstrip("/")
    key = env.get("NEWSLETTER_WORKER_EXPORT_KEY") or ""
    return base, key


def worker_schreibschluessel(env: dict | None = None) -> str:
    """Separater Schlüssel für jeden token-tragenden Worker-Endpunkt (F-08).

    Der Schreibschlüssel muss explizit gesetzt und vom Leseschlüssel
    verschieden sein. Fehlt er oder ist er identisch, gibt es keinen
    Rückfall: Token-Exporte und Statusänderungen bleiben gesperrt.
    """
    env = env if env is not None else os.environ
    lesen = (env.get("NEWSLETTER_WORKER_EXPORT_KEY") or "").strip()
    schreiben = (env.get("NEWSLETTER_WORKER_WRITE_KEY") or "").strip()
    if not lesen or not schreiben or lesen == schreiben:
        return ""
    return schreiben


def worker_abfrage(pfad: str, param: dict | None = None, *, base: str, key: str,
                   methode: str = "GET") -> dict:
    """Geschützte Export-Abfrage am Worker – Schlüssel nur im Header.

    GET-Filter (z. B. `mit_token=1`) bleiben unkritische Query-Parameter.
    Personenbezogene Werte wie Token/E-Mail gehen bei POST im JSON-Body,
    damit sie nicht in URL-, Proxy- oder Worker-Access-Logs geraten.
    """
    methode = methode.upper()
    url = base + pfad
    payload = None
    if param:
        if methode == "GET":
            url += "?" + urllib.parse.urlencode(param)
        else:
            payload = param
    status, antwort = _http_json(url, payload, methode=methode,
                                 headers={"x-ff-key": key} if key else None)
    if status == 200 and isinstance(antwort, dict):
        return antwort
    if status == 404 and isinstance(antwort, dict):
        return antwort  # z. B. {"status": "unbekannt"}
    meldung = antwort if isinstance(antwort, str) else json.dumps(antwort, ensure_ascii=False)
    raise RuntimeError(f"Worker-Antwort {status} ({pfad}): {str(meldung)[:200]}")


def worker_melden(base: str, key: str, token: str, ergebnis: str) -> bool:
    """Versuch/Bounce ans Worker-Backend melden. Fail-laut, nicht fail-hard:
    die Mail ist raus; der Status-Nachtrag darf den Lauf nicht roten.

    Rückgabe True = der Worker hat die Meldung bestätigt (HTTP 200/204).
    Vorher gab es keine Rückmeldung – ein 500er des Workers galt als Erfolg
    (Befund P1, 13.12.2026).
    """
    try:
        anfrage = urllib.request.Request(
            base + "/export/versuch",
            data=urllib.parse.urlencode({"token": token, "ergebnis": ergebnis}).encode("utf-8"),
            method="POST",
            headers={"Content-Type": "application/x-www-form-urlencoded",
                     "X-FF-Key": key, "User-Agent": UA_KENNUNG})
        with urllib.request.urlopen(anfrage, timeout=20) as antwort:
            if int(getattr(antwort, "status", 0)) not in (200, 204):
                print(f"   ⚠ Worker-Statusnachtrag unbeantwortet (HTTP {antwort.status}) – "
                      "Empfänger-Zustand im Worker prüfen.")
                return False
            return True
    except (urllib.error.URLError, socket.timeout, OSError) as exc:
        print(f"   ⚠ Worker-Statusnachtrag fehlgeschlagen ({exc}) – "
              "Empfänger-Zustand im Worker prüfen.")
        return False


# ------------------------------------------------------------------ Sendefile
def sende_datei(datei: str, root: str = BLOG_DIR, env: dict | None = None,
                konf: dict | None = None, schlafen=None) -> int:
    """Die eigentliche Versand-Verbindungsstrecke: Datei lesen → pro
    Empfänger senden (Rate-Limit) → Journal → Exit-Code.

    schlafen = Zeitverschiebung (Tests: kein echtes Warten)."""
    env = env if env is not None else os.environ
    schlafen = schlafen or time.sleep
    konf = konf or studio.konfiguration(root, streng=False)
    daten = lese_json_datei(datei)
    empfaenger = daten.get("empfaenger") or []
    if not empfaenger:
        print("📭 Versand: keine Empfänger in der Datei – nichts zu senden.")
        return 0
    transport, einstellungen = transport_waehle(root, konf, env)
    if transport == "resend" and not einstellungen["resend_key"]:
        raise SystemExit("❌ Versand transport=resend, aber RESEND_API_KEY fehlt – "
                         "nichts versendet. Secret setzen oder NEWSLETTER_TRANSPORT=smtp.")
    if transport == "smtp" and not einstellungen["smtp_host"]:
        raise SystemExit("❌ Versand transport=smtp, aber NEWSLETTER_SMTP_HOST fehlt – "
                         "nichts versendet.")
    if transport in LIVE_TRANSPORTE:
        # Ein echter Versand schreibt Adress-Hashes ins ÖFFENTLICHE Journal.
        # Ohne stabilen Schlüssel wäre das ein ungesalzener SHA-256 und damit
        # gegen geratene Adressen nachrechenbar (Befund P2, 13.12.2026).
        pruefe_hash_schluessel(env)
    ausgabe = daten.get("ausgabe") or "ohne-nummer"
    betreff = daten.get("betreff") or ""
    preheader = daten.get("preheader") or ""
    base, _ = worker_konfig(env)
    schreibschluessel = worker_schreibschluessel(env)
    rat = einstellungen["rat_pro_minute"]
    interval = 60.0 / rat

    print(f"📬 Versand ({transport}): {len(empfaenger)} Empfänger · Ausgabe {ausgabe} · "
          f"Rate-Limit {rat}/Minute")
    zugestellt = 0
    fehler = 0
    bounces = 0
    for index, person in enumerate(empfaenger):
        if index and transport != "dryrun":
            schlafen(interval)
        mail = {
            "email": person["email"],
            "token": person.get("token") or "",
            "html": person["html"],
            "text": person.get("text") or "",
            "betreff": person.get("betreff") or betreff,
            "preheader": person.get("preheader") or preheader,
            "transaktional": bool(person.get("transaktional")),
        }
        if transport == "dryrun":
            status, meldung = "dryrun", "nicht gesendet (dry-run)"
        elif transport == "resend":
            ok, meldung = resend_senden(resend_payload(mail, konf, env),
                                        einstellungen["resend_key"])
            status = "zugestellt" if ok else "fehler"
        else:
            status, meldung = smtp_senden(mail, konf, einstellungen, env)
        if status in ("zugestellt", "dryrun"):
            zugestellt += 1
        elif status == "hart" or (status == "fehler" and HAERT_BOUNCE_MUSTER.search(meldung or "")):
            bounces += 1
            status = "bounce"
            if base and schreibschluessel and mail["token"]:
                worker_melden(base, schreibschluessel, mail["token"], "bounce")
        else:
            fehler += 1
        journal_zeile(root, {
            "ts": jetzt_iso(), "modus": "sendefile", "ausgabe": ausgabe,
            "empfaenger": hash16(mail["email"]), "bytes": len(mail["html"].encode("utf-8")),
            "transport": transport, "status": status, "detail": (meldung or "")[:160],
        })
        marke = {"zugestellt": "✅", "dryrun": "⚪", "bounce": "🚫", "weich": "⏳"}.get(status, "❌")
        print(f"  {marke} {hash16(mail['email'])} · {status} {('· ' + meldung) if meldung else ''}")
    if transport == "dryrun":
        print(f"⚪ Dry-Run: {zugestellt}/{len(empfaenger)} durchgespielt, nichts versendet.")
        return 0
    print(f"📬 Versand-Fazit: {zugestellt} zugestellt · {fehler} Fehler · {bounces} Bounce "
          f"· {len(empfaenger)} Empfänger")
    if fehler == 0 and bounces == 0:
        return 0
    if zugestellt > 0:
        print("⚠ TEILVERSAND – Rest am nächsten Versandtag oder manuell nachsenden "
              "(Journal: data/newsletter_journal.jsonl).")
        return 1
    return 2


# ------------------------------------------------------------------ Bestätigung
def bestaetigung_html(token: str, konf: dict, env: dict | None = None) -> tuple[str, str, str]:
    """Bestätigungs-Mail (Double-Opt-In): eigene Domain, eigener Takt,
    eigener Token – die Adresse verlässt den Worker nie einen zweiten
    Weg. → (html, text, betreff)."""
    env = env if env is not None else os.environ
    e_mail = (konf.get("email") or {})
    design = ((konf.get("design") or {}).get("hell")) or {}
    text_primary = design.get("text", "#2E2E33")
    marke = design.get("headline", "#0E5A43")
    karte = design.get("karte", "#FFFFFF")
    grenze = design.get("grenze", "#DCE6E1")
    seite = design.get("seite", "#FAFCFB")
    recht = e_mail.get("rechtliches") or {}
    absender_name = (e_mail.get("absender") or {}).get("name") or "FranksFinanzcheck"
    basis = (env.get("NEWSLETTER_WORKER_BASE") or "").rstrip("/")
    token_q = _html.escape(token, quote=True)
    if basis:
        # Der Worker rendert pro Anfrage: das Token darf ins HTML, und ohne
        # JavaScript funktioniert der Klick über das normale Formular.
        link = f"{basis}/bestaetigung?token={token_q}"
        ablink = f"{basis}/abmeldung?token={token_q}"
    else:
        link = f"{GRUND_URL}/newsletter/bestaetigung/"
        ablink = f"{GRUND_URL}/newsletter/abmelden/"
    impressum = recht.get("impressum_url") or f"{GRUND_URL}/impressum/"
    datenschutz = recht.get("datenschutz_url") or f"{GRUND_URL}/datenschutz/"
    betreff = "FranksFinanzcheck: Bestätigung deines Newsletters"
    html_seite = (
        '<!doctype html><html lang="de"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width">'
        f'<title>{_html.escape(betreff)}</title></head>'
        f'<body style="margin:0;background:{seite};padding:24px 12px;">'
        '<table role="presentation" width="100%" cellpadding="0" cellspacing="0">'
        '<tr><td align="center">'
        f'<table role="presentation" width="600" cellpadding="0" cellspacing="0" '
        f'style="max-width:600px;width:100%;background:{karte};border:1px solid {grenze};'
        'border-radius:10px;padding:32px 28px;">'
        '<tr><td style="padding:0 4px;">'
        f'<p style="color:{marke};font-size:15px;font-weight:700;margin:0 0 16px;">'
        f'{_html.escape(absender_name)}</p>'
        '<h1 style="margin:0 0 12px;font-size:22px;line-height:1.3;color:' + marke + ';">'
        'Noch ein Klick: Newsletter bestätigen</h1>'
        '<p style="margin:0 0 16px;font-size:15px;line-height:1.6;color:' + text_primary + ';">'
        'Du hast dich für den Spar-Newsletter von FranksFinanzcheck angemeldet – '
        'dienstags die Zahlen der Woche, freitags die Fristen davor, nie mehr als '
        'zwei Mails pro Woche. Klicke jetzt, damit deine Adresse auf die Liste kommt '
        '(Double-Opt-In):</p>'
        f'<table role="presentation" cellpadding="0" cellspacing="0" style="margin:8px 0 16px;">'
        '<tr><td style="background:' + marke + ';border-radius:8px;">'
        f'<a href="{link}" style="display:inline-block;padding:13px 26px;'
        'font-size:15px;font-weight:700;color:#ffffff;text-decoration:none;">'
        'Ja, ich möchte den Newsletter</a></td></tr></table>'
        '<p style="margin:0 0 16px;font-size:13px;line-height:1.5;color:' + text_primary + ';">'
        'Der Link ist 14 Tage gültig. Wenn du dich nicht angemeldet hast: keine Aktion '
        'nötig – diese Mail bleibt ohne Wirkung.</p>'
        '<p style="margin:0;font-size:12px;line-height:1.5;color:#6C6C6C;">'
        f'<a href="{ablink}" style="color:{marke};">Jetzt abmelden</a> · '
        f'<a href="{impressum}" style="color:{marke};">Impressum</a> · '
        f'<a href="{datenschutz}" style="color:{marke};">Datenschutz</a></p>'
        '</td></tr></table>'
        '</td></tr></table></body></html>')
    text_alt = (
        "Noch ein Klick: Newsletter bestätigen\n"
        "\n"
        "Du hast dich für den Spar-Newsletter von FranksFinanzcheck angemeldet – "
        "dienstags die Zahlen der Woche, freitags die Fristen davor, nie mehr als "
        "zwei Mails pro Woche.\n"
        "\n"
        "Bestätigen (14 Tage gültig):\n"
        f"{link}\n"
        "\n"
        "Wenn du dich nicht angemeldet hast: keine Aktion nötig – diese Mail "
        "bleibt ohne Wirkung.\n"
        f"Abmelden: {ablink}\n"
        f"Impressum: {impressum}\n"
        f"Datenschutz: {datenschutz}\n"
    )
    return html_seite, text_alt, betreff


def sende_bestaetigung(token: str, root: str = BLOG_DIR, env: dict | None = None,
                       schlafen=None) -> int:
    """Bestätigungs-Mail für EINEN Token: Worker-Abfrage → Versand → Versuch
    melden. Exit 0 = raus, 1 = Teilzustand (Adresse offen), 2 = Fehler."""
    env = env if env is not None else os.environ
    konf = studio.konfiguration(root, streng=False)
    base, _ = worker_konfig(env)
    schreibschluessel = worker_schreibschluessel(env)
    if not base or not schreibschluessel:
        raise SystemExit("❌ Bestätigung: NEWSLETTER_WORKER_BASE und ein von "
                         "NEWSLETTER_WORKER_EXPORT_KEY verschiedener "
                         "NEWSLETTER_WORKER_WRITE_KEY sind erforderlich. "
                         "Ohne getrennte Schreibrolle wird kein Token geladen.")
    antwort = worker_abfrage("/export/token", {"token": token}, base=base,
                             key=schreibschluessel, methode="POST")
    status = antwort.get("status")
    email = antwort.get("email") or ""
    if status == "unbekannt":
        print("📭 Bestätigung: Token unbekannt – nichts versendet (Seite zeigt den Weg).")
        return 0
    if status in ("unsubscribed", "abgelaufen"):
        print(f"📭 Bestätigung: Adresse im Zustand „{status}“ – nichts versendet.")
        return 0
    if status != "pending" or not email:
        print(f"⚠ Bestätigung: unerwarteter Zustand „{status}“ – nichts versendet, "
              "Worker-Zustand prüfen.")
        return 2
    ergebnis = bestaetigung_zustellen(
        {"email": email, "token": token, "versuche": int(antwort.get("versuche") or 0)},
        base=base, schreibschluessel=schreibschluessel, konf=konf, env=env,
        root=root, schlafen=schlafen)
    if ergebnis == "zugestellt":
        print(f"✅ Bestätigungsmail versendet an {hash16(email)} (Ref {hash16(token)[:8]}).")
        return 0
    if ergebnis == "fehler":
        print(f"❌ Bestätigung an {hash16(email)} NICHT angenommen "
              "(Transport-/Anbieterfehler) – der Versuch bleibt offen und wird "
              "nicht als gesendet gebucht. Ursache im Journal prüfen.")
        return 2
    print(f"⚠ Bestätigung an {hash16(email)}: Zustand „{ergebnis}“ – nichts gesendet.")
    return 0 if ergebnis in ("abgelaufen", "bereits-bestellt") else 1


def bestaetigung_zustellen(person: dict, *, base: str, schreibschluessel: str,
                           konf: dict, env: dict, root: str = BLOG_DIR,
                           schlafen=None) -> str:
    """EINE Bestätigungs-Zustellung – für Erstversand UND Nachgang.

    Reihenfolge ist der Vertrag (Befunde P1, 13.12.2026):

      1. **Anspruch zuerst, Versand danach.** `POST /export/versuch` mit
         `ergebnis=anspruch` zählt den Versuch hoch und setzt die Sperre,
         BEVOR eine Mail entsteht. Scheitert der erste Lauf nach dem
         Anspruch, verfällt der Versuch (max. 3) – eine Adresse bekommt
         aber nie mehr als drei Mails, und zwei gleichzeitige Läufe (:05 und
         :17) können nicht beide senden.
      2. **Erst nach bestätigter Annahme `gesendet` melden.** Liefert der
         Transport einen Fehler (Exit 2 / kein Erfolg), wird NICHTS gebucht –
         der Versuch bleibt offen und der nächste Lauf darf es erneut
         versuchen. Vorher wurde auch ein Fehlschlag als „gesendet“ gebucht
         und die Adresse nach drei Fehlversuchen ohne eine einzige Mail
         gesperrt.
      3. **Der „abgelaufen“-Zustand entsteht nie hier.** Der Worker hält eine
         Adresse mit drei Versuchen OFFEN, bis die Bestätigungsfrist
         abläuft – sonst wäre der Link in der dritten Mail schon ungültig.
         Eine Adresse, die drei Mails bekam und nicht klickt, wird durch die
         Frist (GET /bestaetigung → 410) bzw. die Datenschutz-Pflege
         geschlossen.

    Rückgabe: "zugestellt" · "fehler" · "abgelaufen" (Worker sagt: nicht mehr
    offen) · "bereits-bestellt" (Anspruch abgelehnt) · "kein-anspruch"
    (Anspruch nicht bestätigt, deshalb kein Versand).
    """
    schlafen = schlafen or time.sleep
    token = person.get("token") or ""
    if not token:
        return "abgelaufen"
    try:
        anspruch = worker_abfrage("/export/versuch", {"token": token,
                                                     "ergebnis": "anspruch"},
                                  base=base, key=schreibschluessel, methode="POST")
    except RuntimeError as exc:
        # Kein Anspruch = kein Versand. Sonst entstünde eine Mail, die der
        # Worker nie gezählt hat – und der 3er-Deckel wäre umgangen.
        print(f"⚠ Bestätigung: Versuchs-Anspruch nicht möglich ({exc}) – "
              "es wird NICHTS versendet (nächster Lauf versucht es erneut).")
        return "kein-anspruch"
    zustand = str(anspruch.get("status") or "")
    if zustand != "ok":
        print(f"⚠ Bestätigung: Versuchs-Anspruch unbeantwortet ({zustand or 'leer'}) – "
              "nichts versendet, nächster Lauf versucht es erneut.")
        return "kein-anspruch"
    abo_status = str(anspruch.get("abo_status") or "")
    if abo_status and abo_status != "pending":
        print(f"ℹ️ Bestätigung: Adresse steht im Zustand „{abo_status}“ – nichts versendet.")
        return "abgelaufen"
    if anspruch.get("anspruch") is False:
        print(f"🚫 Bestätigung: nach {anspruch.get('versuche', '?')} Zustellungen "
              "keine weitere Mail (3er-Deckel) – der zuletzt gesendete Link bleibt "
              "bis zum Ablauf gültig. Nichts versendet.")
        return "bereits-bestellt"

    html_seite, text_alt, betreff = bestaetigung_html(token, konf, env)
    datei = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8",
                                         prefix="ff-bestaetigung-", suffix=".json",
                                         delete=False) as fh:
            datei = fh.name
            json.dump({
                "ausgabe": f"bestaetigung-{token[:8]}",
                "betreff": betreff,
                "empfaenger": [{"email": person.get("email", ""), "token": token,
                                "html": html_seite, "text": text_alt,
                                "transaktional": True}],
            }, fh, ensure_ascii=False)
        rc = sende_datei(datei, root=root, env=env, konf=konf, schlafen=schlafen)
    finally:
        if datei:
            try:
                os.remove(datei)
            except OSError:
                pass
    if rc != 0:
        # KEIN „gesendet“: der Worker hat den Versuch schon gezählt, aber die
        # Mail wurde nicht angenommen. Der nächste Lauf darf es erneut
        # versuchen (der 3er-Deckel gilt für die Ansprüche, nicht für
        # behauptete Zustellungen).
        return "fehler"
    gemeldet = worker_melden(base, schreibschluessel, token, "gesendet")
    if not gemeldet:
        print("⚠ Bestätigung ist raus, der Status-Nachtrag aber nicht angekommen – "
              "der nächste Lauf bucht ihn nach (idempotent über den Versuchsdeckel).")
    return "zugestellt"


# ------------------------------------------------------------------ Nachgang
def sende_nachgang(root: str = BLOG_DIR, env: dict | None = None, schlafen=None) -> int:
    """Stündlicher Catch-up für offene Bestätigungen (Double-Opt-In).

    Regeln (13.12.2026 geschärft):
      * Erst nach NACHGANG_MIN_MINUTEN (frische Anmeldungen macht der
        Dispatch sofort).
      * Zwischen zwei Mails an DIESELBE Adresse liegen mindestens
        NACHGANG_SPERRE_MINUTEN – unabhängig vom Alter der Anmeldung.
      * Höchstens NACHGANG_MAX_VERSUCHE Zustellungen; danach keine Mail
        mehr, der zuletzt gesendete Link bleibt bis zur Frist gültig.
      * Ein Fehlschlag wird NICHT als Zustellung gebucht.

    Exit 0 = jede offene Adresse ist erledigt oder darf (noch) warten,
    1 = mindestens eine Adresse blieb unversorgt (Rest offen).
    """
    env = env if env is not None else os.environ
    schlafen = schlafen or time.sleep
    konf = studio.konfiguration(root, streng=False)
    base, _ = worker_konfig(env)
    schreibschluessel = worker_schreibschluessel(env)
    if not base:
        # Ohne Worker gibt es keine Tokens und keine Adressliste – ein
        # stiller Exit 0 würde eine unkonfigurierte Installation als „alles
        # erledigt" melden. Ein Freundlicher-Hinweis + Exit 1 macht es in
        # der Actions-Zusammenfassung sichtbar, ohne zu scheitern.
        print("⚠ Nachgang: NEWSLETTER_WORKER_BASE fehlt – es gibt keine offenen "
              "Bestätigungen zu holen. Bitte die Variable setzen "
              "(docs/ANLEITUNG-NEWSLETTER-EIGENBETRIEB.md, Schritt 4).")
        return 1
    if not schreibschluessel:
        print("❌ Nachgang: Getrennter NEWSLETTER_WORKER_WRITE_KEY fehlt oder "
              "ist identisch mit dem Leseschlüssel. Token bleiben gesperrt.")
        return 2
    # Token-Träger (F-08): Ein eigener, vom Leseschlüssel verschiedener
    # Schreibschlüssel ist Pflicht. Ohne ihn wird kein Token angefordert.
    antwort = worker_abfrage("/export/pending", {"mit_token": "1"},
                             base=base, key=schreibschluessel)
    offen = antwort.get("offen") or []
    min_minuten = int(env.get("NEWSLETTER_NACHGANG_MIN_MINUTEN") or NACHGANG_MIN_MINUTEN_DEFAULT)
    sperre_minuten = int(env.get("NEWSLETTER_NACHGANG_SPERRE_MINUTEN")
                         or NACHGANG_SPERRE_MINUTEN)
    nun = datetime.datetime.now(datetime.timezone.utc)
    zugestellt = 0
    fehlgeschlagen = 0
    gewartet = 0
    for person in offen:
        token = person.get("token") or ""
        seit = person.get("seit") or ""
        letzter_versuch = person.get("bestaetigung_gesendet") or ""
        versuche = int(person.get("versuche") or 0)
        if versuche >= NACHGANG_MAX_VERSUCHE:
            # NICHT „abgelaufen“ melden: die letzte Mail ist gerade erst raus,
            # ihr Link muss bis zum Ablauf der Bestätigungsfrist gültig
            # bleiben (Befund P1, 13.12.2026). Der Worker hält die Adresse
            # offen; die Frist bzw. die Datenschutz-Pflege schließt sie.
            print(f"🚫 Nachgang: {hash16(person.get('email', ''))} hat bereits "
                  f"{versuche} Bestätigungsmail(s) – keine weitere. Der zuletzt "
                  "gesendete Link bleibt bis zum Ablauf gültig.")
            continue
        try:
            seit_dt = datetime.datetime.fromisoformat(seit.replace("Z", "+00:00"))
            min_erfuellt = (nun - seit_dt) >= datetime.timedelta(minutes=min_minuten)
        except ValueError:
            min_erfuellt = True
        if not min_erfuellt:
            gewartet += 1
            continue
        # Sperre UNABHÄNGIG vom Anmeldealter prüfen (Befund P1): vorher galt
        # `nicht min_erfuellt UND nicht pause_abgelaufen` – 15 Minuten nach der
        # Anmeldung war die Pause wirkungslos.
        if letzter_versuch:
            try:
                letzter = datetime.datetime.fromisoformat(letzter_versuch.replace("Z", "+00:00"))
                if (nun - letzter) < datetime.timedelta(minutes=sperre_minuten):
                    gewartet += 1
                    continue
            except ValueError:
                pass
        ergebnis = bestaetigung_zustellen(person, base=base,
                                          schreibschluessel=schreibschluessel,
                                          konf=konf, env=env, root=root,
                                          schlafen=schlafen)
        if ergebnis == "zugestellt":
            zugestellt += 1
            print(f"✅ Nachgang: Bestätigung an {hash16(person['email'])} "
                  f"(Zustellung {versuche + 1}).")
        elif ergebnis == "fehler":
            fehlgeschlagen += 1
            print(f"❌ Nachgang: Bestätigung an {hash16(person['email'])} wurde NICHT "
                  "angenommen – nicht als gesendet gebucht, nächster Durchgang "
                  "wiederholt (Ursache im Journal).")
        else:
            gewartet += 1
        schlafen(5)
    print(f"📬 Nachgang: {zugestellt} Bestätigung(en) zugestellt · "
          f"{fehlgeschlagen} fehlgeschlagen · {gewartet} warten · "
          f"{len(offen)} offen geprüft.")
    if fehlgeschlagen:
        print("⚠ Nachgang unvollständig: mindestens eine Adresse hat keine Mail "
              "bekommen. Der nächste stündliche Lauf versucht es erneut.")
        return 1
    return 0


# ------------------------------------------------------------------ Selftest
class _SmtpHandler(socketserver.BaseRequestHandler):
    """Minimaler SMTP-Server (nur für den Selftest): beantwortet
    EHLO/MAIL/RCPT/DATA/QUIT, speichert jede Mail, kann pro Empfänger
    550 antworten (Bounce-Prüfung). Reines Socket-Protokoll – keine
    smtpd-Abhängigkeit (in Python 3.12 entfernt, in 3.14 weg)."""

    abgewiesene: set = set()
    empfangene: list = []

    def handle(self):  # noqa: N802 (socketserver-Vertrag)
        rfile = self.request.makefile("rb")
        wfile = self.request.makefile("wb")

        def send(text: str) -> None:
            wfile.write((text + "\r\n").encode("utf-8"))
            wfile.flush()

        send("220 ff-newsletter-selftest.de OK")
        im_datum = False
        buffer = []
        rcpt = ""
        try:
            while True:
                zeile = rfile.readline()
                if not zeile:
                    break
                if im_datum:
                    if zeile.strip() == b".":
                        _SmtpHandler.empfangene.append({
                            "to": rcpt,
                            "datum": "".join(b.decode("utf-8", "replace") for b in buffer),
                        })
                        send("250 OK gespeichert")
                        im_datum = False
                        buffer = []
                    else:
                        buffer.append(zeile)
                    continue
                text = zeile.decode("utf-8", "replace").strip()
                gebot = text.split(" ", 1)[0].upper()
                if gebot in ("EHLO", "HELO"):
                    send("250-ff-newsletter-selftest.de")
                    send("250 OK")
                elif gebot == "MAIL":
                    send("250 OK")
                elif gebot == "RCPT":
                    rcpt = text.split(":", 1)[-1].strip().strip("<>")
                    send("550 5.1.1 user unknown" if rcpt in _SmtpHandler.abgewiesene else "250 OK")
                elif gebot == "DATA":
                    send("354 Go ahead")
                    im_datum = True
                elif gebot == "QUIT":
                    send("221 Tschüss")
                    break
                else:
                    send("250 OK")
        finally:
            try:
                wfile.flush()
                self.request.close()
            except OSError:
                pass


def _selftest() -> int:
    pruefungen = 0

    def pruefe(bedingung: bool, meldung: str) -> None:
        nonlocal pruefungen
        pruefungen += 1
        if not bedingung:
            raise AssertionError(f"❌ Selftest #{pruefungen}: {meldung}")

    konf = {
        "email": {
            "absender": {"name": "Frank von FranksFinanzcheck",
                         "email": "news@franksfinanzcheck.de"},
            "antwort_an": "kontakt@franksfinanzcheck.de",
            "versand": {"transport": "resend", "rat_pro_minute": 600},
            "rechtliches": {"impressum_url": "https://franksfinanzcheck.de/impressum/",
                            "datenschutz_url": "https://franksfinanzcheck.de/datenschutz/"},
        },
        "design": {"hell": {"seite": "#FAFCFB", "karte": "#FFFFFF", "grenze": "#DCE6E1",
                            "text": "#2E2E33", "headline": "#0E5A43"}},
    }

    # 1) Resend-Payload: pro Empfänger, echter Abmeldelink, One-Click-Header.
    #    Der One-Click muss auf den WORKER zeigen: der Mail-Client feuert einen
    #    headless GET/POST ab, der direkt abmeldet. Die Hugo-Seite ist das
    #    Formular für den Browser – im headless GET würde sie nichts
    #    abmelden. Ohne Token darf deshalb KEIN `?token=`-HTTPS stehen
    #    (Gmail blendet den Knopf sonst aus) – der mailto-Widerruf bleibt.
    worker_env = {"NEWSLETTER_WORKER_BASE": "https://abos.beispiel.de"}
    payload = resend_payload({"email": "A@Beispiel.de", "token": "t-123",
                              "html": "<p>hi</p>", "text": "hi",
                              "betreff": "Betreff der Woche", "preheader": "x"},
                             konf, env=worker_env)
    pruefe(payload["to"] == ["A@Beispiel.de"], "Resend: Empfänger fehlt")
    pruefe(payload["from"].endswith("news@franksfinanzcheck.de>"), "Resend: Absender falsch")
    lu = payload["headers"]["List-Unsubscribe"]
    pruefe("<https://abos.beispiel.de/abmeldung?token=t-123>" in lu,
           f"Resend: One-Click zeigt nicht auf den Worker: {lu}")
    pruefe("mailto:kontakt@franksfinanzcheck.de" in lu,
           f"Resend: formloser mailto-Widerruf fehlt im Header: {lu}")
    pruefe(payload["headers"]["List-Unsubscribe-Post"] == "List-Unsubscribe=One-Click",
           "Resend: One-Click-Header fehlt")
    pruefe(payload["headers"].get("List-Id", "").startswith("FranksFinanzcheck"),
           "Resend: List-Id fehlt")
    pruefe(payload["headers"].get("Precedence") == "bulk", "Resend: Precedence bulk fehlt")
    pruefe(payload["subject"] == "Betreff der Woche", "Resend: Betreff fehlt")
    pruefe(payload.get("open_tracking") is False and payload.get("click_tracking") is False,
           "Resend: Tracking nicht explizit aus (Konto-Default würde sonst greifen)")
    # Ohne Worker-Basis: mailto, KEIN toter `?token=`-HTTPS auf die
    # statische Seite (die den Token nicht lesen kann).
    payload_fallback = resend_payload({"email": "A@Beispiel.de", "token": "t-123",
                                       "html": "<p>hi</p>", "text": "hi"}, konf,
                                      env={})
    lu_fb = payload_fallback["headers"]["List-Unsubscribe"]
    pruefe("mailto:kontakt@franksfinanzcheck.de" in lu_fb,
           f"Resend: Fallback ohne Worker ist kein mailto: {lu_fb}")
    pruefe("?token=" not in lu_fb,
           f"Resend: Fallback setzt leeren/wirkungslosen Token-HTTPS: {lu_fb}")
    pruefe("List-Unsubscribe-Post" not in payload_fallback["headers"],
           "Resend: One-Click-POST ohne HTTPS-Ziel wäre Schauspiel")
    # Testversand ohne Token: Header trotzdem da, mailto only.
    payload_test = resend_payload({"email": "A@Beispiel.de", "token": "",
                                   "html": "<p>hi</p>", "text": "hi"}, konf,
                                  env=worker_env)
    lu_t = payload_test["headers"]["List-Unsubscribe"]
    pruefe("mailto:kontakt@franksfinanzcheck.de" in lu_t,
           f"Resend/Test: ohne Token kein mailto: {lu_t}")
    pruefe("?token=" not in lu_t, f"Resend/Test: leerer Token im Header: {lu_t}")
    pruefe("List-Unsubscribe-Post" not in payload_test["headers"],
           "Resend/Test: One-Click-POST ohne Token")
    # Bestätigung ist transaktional – kein Precedence: bulk.
    payload_doi = resend_payload({"email": "A@Beispiel.de", "token": "t-123",
                                  "html": "<p>hi</p>", "transaktional": True},
                                 konf, env=worker_env)
    pruefe(payload_doi["headers"].get("Precedence") != "bulk",
           "Resend: Bestätigung darf nicht als Bulk markiert sein")

    # 2) SMTP-MIME: Envelop 1:1, alternative Teils, List-Unsubscribe (Worker).
    msg = smtp_mime_bauen({"email": "b@beispiel.de", "token": "t-456",
                           "html": "<html><body>hi</body></html>", "text": "hi"},
                          konf, env=worker_env)
    pruefe(msg["To"] == "b@beispiel.de", "SMTP: To fehlt")
    pruefe("<https://abos.beispiel.de/abmeldung?token=t-456>" in str(msg["List-Unsubscribe"]),
           f"SMTP: One-Click zeigt nicht auf den Worker: {msg['List-Unsubscribe']}")
    pruefe("mailto:kontakt@franksfinanzcheck.de" in str(msg["List-Unsubscribe"]),
           f"SMTP: formloser mailto fehlt: {msg['List-Unsubscribe']}")
    pruefe(msg["List-Unsubscribe-Post"] == "List-Unsubscribe=One-Click",
           "SMTP: One-Click-Header fehlt")
    msg_ohne = smtp_mime_bauen({"email": "c@beispiel.de", "token": "",
                                "html": "<p>hi</p>", "text": "hi"},
                               konf, env=worker_env)
    pruefe(msg_ohne["List-Unsubscribe"] is not None,
           "SMTP/Test: List-Unsubscribe ohne Token darf nicht entfallen")
    pruefe("?token=" not in str(msg_ohne["List-Unsubscribe"]),
           f"SMTP/Test: leerer Token im Header: {msg_ohne['List-Unsubscribe']}")
    pruefe(msg_ohne["List-Unsubscribe-Post"] is None,
           "SMTP/Test: One-Click-POST ohne HTTPS-Ziel")
    teile = [t.get_content_type() for t in msg.get_payload()]
    pruefe("text/plain" in teile and "text/html" in teile, "SMTP: Alternative fehlt")

    # 3) Rate-Limit + Journal + Bounce gegen den SMTP-Sink.
    _SmtpHandler.empfangene.clear()
    _SmtpHandler.abgewiesene = {"hart@beispiel.de"}
    server = socketserver.ThreadingTCPServer(("127.0.0.1", 0), _SmtpHandler)
    server.daemon_threads = True
    with server:
        port = server.server_address[1]
        th = threading.Thread(target=server.serve_forever, daemon=True)
        th.start()
        # Unser Minimal-Sink kennt kein STARTTLS → plain-Modus ("keine").
        einstellungen = {"smtp_host": "127.0.0.1", "smtp_port": port, "smtp_user": "",
                         "smtp_pass": "", "smtp_secure": "keine"}
        try:
            resultate = []
            for adresse in ("gut@beispiel.de", "hart@beispiel.de"):
                mail = {"email": adresse, "token": "t-x", "html": "<p>hi</p>", "text": "hi"}
                status, meldung = smtp_senden(mail, konf, einstellungen)
                resultate.append(status)
            pruefe(resultate[0] == "zugestellt", f"Sink: gute Adresse nicht zugestellt ({resultate[0]})")
            pruefe(resultate[1] == "hart", f"Sink: harte Bounce nicht erkannt ({resultate[1]})")
            pruefe(len(_SmtpHandler.empfangene) == 1, "Sink: Mail nicht empfangen")
            pruefe(_SmtpHandler.empfangene[0]["to"] == "gut@beispiel.de", "Sink: falscher Empfänger")
        finally:
            server.shutdown()
            server.server_close()

    # 4) Bestätigungs-Mail: Link, Token, 14-Tage-Hinweis, Rechtszeile.
    #    Mit Worker-Basis zeigt der Link auf den Worker (er rendert pro
    #    Anfrage – der Klick funktioniert auch ohne JavaScript); ohne
    #    Basis bleibt die ehrliche Info-Seite der Site.
    lc_env = {"NEWSLETTER_WORKER_BASE": "https://abos.beispiel.de"}
    html_seite, text_alt, betreff = bestaetigung_html("tok-XYZ", konf, lc_env)
    pruefe("https://abos.beispiel.de/bestaetigung?token=tok-XYZ" in html_seite,
           "Bestätigung: Link zeigt nicht auf den Worker")
    pruefe("https://abos.beispiel.de/abmeldung?token=tok-XYZ" in html_seite,
           "Bestätigung: Abmelde-Link zeigt nicht auf den Worker")
    pruefe("14 Tage" in html_seite, "Bestätigung: Ablauf-Frist fehlt")
    pruefe("/impressum/" in html_seite and "/datenschutz/" in html_seite,
           "Bestätigung: Rechtszeile unvollständig")
    pruefe("https://abos.beispiel.de/bestaetigung?token=tok-XYZ" in text_alt,
           "Bestätigung: Textalternative ohne Link")
    html_fb, text_fb, _ = bestaetigung_html("tok-XYZ", konf, {})
    pruefe("/newsletter/bestaetigung/" in html_fb and "?token=" not in html_fb,
           "Bestätigung: Fallback ohne Worker-Basis falsch")
    pruefe(betreff, "Bestätigung: Betreff fehlt")

    # 5) Transport-Auswahl: env schlägt Studio-Konfig.
    name, _ = transport_waehle(BLOG_DIR, konf, {"NEWSLETTER_TRANSPORT": "smtp"})
    pruefe(name == "smtp", "Transport: env-Überschreibung ignoriert")
    name, _ = transport_waehle(BLOG_DIR, konf, {})
    pruefe(name == "resend", "Transport: Studio-Default ignoriert")

    # 6) sende_datei: dry-run ohne Netz, Journal-Hash statt Adresse.
    #    Temp-Root statt BLOG_DIR: C15-Vertrag – ein Prüf-Aufruf schreibt
    #    niemals in den Arbeitsbaum; das Repo-Journal gehört echten Läufen.
    import shutil as _shutil
    tmp_root = tempfile.mkdtemp(prefix="ff-versand-selftest-")
    tmp = os.path.join(tempfile.gettempdir(), "ff-vertest.json")
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump({
            "ausgabe": "selftest", "betreff": "Selbsttest",
            "empfaenger": [{"email": "dry@beispiel.de", "token": "t-d",
                            "html": "<p>hi</p>", "text": "hi"}],
        }, fh)
    journal_pfad = os.path.join(tmp_root, JOURNAL_REL)
    vorher = 0
    if os.path.exists(journal_pfad):
        vorher = sum(1 for _ in open(journal_pfad, encoding="utf-8"))
    rc = sende_datei(tmp, root=tmp_root, env={"NEWSLETTER_TRANSPORT": "dryrun"}, konf=konf)
    pruefe(rc == 0, f"dry-run: Exit {rc} statt 0")
    with open(journal_pfad, encoding="utf-8") as fh:
        zeilen = fh.readlines()
    neu = zeilen[vorher:]
    pruefe(len(neu) == 1, "dry-run: keine Journal-Zeile")
    eintrag = json.loads(neu[-1])
    pruefe(eintrag["empfaenger"] == hash16("dry@beispiel.de"), "Journal: Hash statt Adresse fehlt")
    pruefe("dry@beispiel.de" not in neu[-1], "Journal: Roh-Adresse gelakt!")
    os.remove(tmp)

    # 7) Resend-Key-Pflicht: ohne Key kein Netzwerkversuch (fail-closed).
    try:
        tmp2 = os.path.join(tempfile.gettempdir(), "ff-vertest2.json")
        with open(tmp2, "w", encoding="utf-8") as fh:
            json.dump({"empfaenger": [{"email": "x@y.de", "html": "<p>hi</p>"}]}, fh)
        try:
            sende_datei(tmp2, root=tmp_root, env={"NEWSLETTER_TRANSPORT": "resend"}, konf=konf)
            pruefe(False, "Resend: fehlender Key nicht abgefangen")
        except SystemExit as exc:
            pruefe("RESEND_API_KEY" in str(exc), "Resend: Abbruchmeldung ohne Klickweg")
        finally:
            os.remove(tmp2)
            _shutil.rmtree(tmp_root, ignore_errors=True)
    except AssertionError:
        raise

    # 8) Kopfzeilen des Anbieter-Wegs: der User-Agent ist Teil der
    #    Zustellung. Cloudflare (Error 1010) weist `Python-urllib/3.x` ab –
    #    Vorfall 25.09.2026: der Testversand starb mit HTTP 403 an der
    #    Kante, während die Wache (eigener UA) B0 grün meldete.
    kopf = api_headers("re_test", json_body=True)
    pruefe(kopf["User-Agent"] == UA_KENNUNG and "urllib" not in kopf["User-Agent"],
           f"User-Agent: urllib-Default statt Repo-Kennung ({kopf['User-Agent']})")
    pruefe(kopf["Authorization"] == "Bearer re_test" and kopf["Content-Type"] == "application/json"
           and kopf["Accept"] == "application/json",
           "Kopfzeilen: Auth/JSON/Accept fehlen")
    pruefe(kanten_block(403, '{"type":"…/error-1010/","title":"Error 1010: Access denied"}'),
           "Kante: 1010-Antwort nicht als Kante erkannt")
    pruefe(not kanten_block(403, '{"message":"The domain is not verified"}'),
           "Kante: echte Anbieter-Absage als Kanten-Block gelesen")
    pruefe(not kanten_block(401, "Error 1010"), "Kante: anderer Status als 403 gilt als Kante")

    # 9) Kanten-Block: EINE Anfrage, klare Meldung – kein Retry (dieselbe
    #    Signatur trifft dieselbe Regel; ein zweiter Versuch wäre Theater).
    #    Gemessen wird über `urlopen` (das echte `_http_json`), damit auch
    #    die KOPFZEILEN geprüft sind, die wirklich rausgehen.
    import io as _io
    import urllib.error as _uerr
    echt_open = urllib.request.urlopen

    class _Antwort:
        status = 200
        def __init__(self, koerper: bytes = b"{}"):
            self._koerper = koerper
        def read(self):
            return self._koerper
        def __enter__(self):
            return self
        def __exit__(self, *args):
            return False

    gesehen: dict = {}
    aufrufe: list = []

    def open_kante(anfrage, timeout=None):
        aufrufe.append(anfrage.full_url)
        gesehen.update({"url": anfrage.full_url, "methode": anfrage.get_method(),
                        "headers": {k.lower(): v for k, v in anfrage.headers.items()}})
        raise _uerr.HTTPError(anfrage.full_url, 403, "Forbidden", {},
                              _io.BytesIO(b'{"title":"Error 1010: Access denied"}'))
    urllib.request.urlopen = open_kante
    try:
        ok, meldung = resend_senden({"to": ["a@b.de"], "subject": "x", "html": "y"}, "re_test")
    finally:
        urllib.request.urlopen = echt_open
    pruefe(not ok and "KANTE" in meldung,
           f"Kanten-Block nicht als Kante gemeldet: {meldung}")
    pruefe("1010" in meldung, f"Kanten-Meldung ohne 1010-Marke: {meldung}")
    pruefe(len(aufrufe) == 1, f"Kanten-Block wurde wiederholt ({len(aufrufe)} Anfragen)")
    pruefe(gesehen["methode"] == "POST" and gesehen["url"] == RESEND_URL,
           f"Versandweg: {gesehen['methode']} {gesehen['url']}")
    pruefe(gesehen["headers"].get("user-agent") == UA_KENNUNG,
           f"Versandweg: User-Agent fehlt/falsch ({gesehen['headers'].get('user-agent')})")
    pruefe(gesehen["headers"].get("authorization") == "Bearer re_test",
           "Versandweg: Bearer fehlt")

    # 10) Worker-Export: der Schlüssel geht MIT (`x-ff-key`). Vorfall
    #     25.09.2026: `key` wurde entgegengenommen und nie gesendet – jede
    #     Bestätigung und jeder Nachgang endete in „Worker-Antwort 403“
    #     (Lauf: „Nachgang unvollständig (Exit 1)“).
    def open_export(anfrage, timeout=None):
        gesehen.clear()
        gesehen.update({"url": anfrage.full_url, "methode": anfrage.get_method(),
                        "headers": {k.lower(): v for k, v in anfrage.headers.items()}})
        return _Antwort(b'{"ts":"2026-09-25T10:00:00Z","anzahl":0,"abonnenten":[]}')
    urllib.request.urlopen = open_export
    try:
        antwort = worker_abfrage("/export/abonnenten", None,
                                 base="https://abos.beispiel.de", key="geheim")
    finally:
        urllib.request.urlopen = echt_open
    pruefe(antwort.get("anzahl") == 0, "Worker-Export: Antwort nicht durchgereicht")
    pruefe(gesehen["headers"].get("x-ff-key") == "geheim",
           "Worker-Export: x-ff-key fehlt – der Export antwortet darauf 403")
    pruefe(gesehen["headers"].get("user-agent") == UA_KENNUNG,
           "Worker-Export: User-Agent fehlt (Cloudflare-Kante)")
    pruefe(gesehen["url"] == "https://abos.beispiel.de/export/abonnenten"
           and gesehen["methode"] == "GET",
           f"Worker-Export: falscher Aufruf {gesehen['methode']} {gesehen['url']}")

    # 10b) Token-Retrieval: POST-Body statt URL (keine Tokens in Access-Logs)
    #      und ein vom Leseschluessel verschiedener Schreibschluessel.
    def open_token(anfrage, timeout=None):
        gesehen.clear()
        gesehen.update({"url": anfrage.full_url, "methode": anfrage.get_method(),
                        "headers": {k.lower(): v for k, v in anfrage.headers.items()},
                        "body": anfrage.data})
        return _Antwort(b'{"status":"pending","email":"a@beispiel.de","token":"secret-token"}')
    urllib.request.urlopen = open_token
    try:
        antwort_token = worker_abfrage("/export/token", {"token": "secret-token"},
                                       base="https://abos.beispiel.de", key="schreib-key",
                                       methode="POST")
    finally:
        urllib.request.urlopen = echt_open
    pruefe(gesehen["url"] == "https://abos.beispiel.de/export/token"
           and gesehen["methode"] == "POST",
           "Token-Export: personenbezogener Token darf nicht in der URL stehen")
    pruefe(json.loads(gesehen["body"]) == {"token": "secret-token"},
           "Token-Export: POST-Body enthält den Token nicht")
    pruefe(gesehen["headers"].get("x-ff-key") == "schreib-key",
           "Token-Export: Schreibschlüssel fehlt im Header")
    pruefe(antwort_token.get("token") == "secret-token", "Token-Export: Antwort nicht durchgereicht")

    # 10c) Rollen-Trennung beim Nachgang: Der Aufruf muss den
    #      Schreibschluessel UND `mit_token=1` tragen.
    def open_nachgang(anfrage, timeout=None):
        gesehen.clear()
        gesehen.update({"url": anfrage.full_url, "methode": anfrage.get_method(),
                        "headers": {k.lower(): v for k, v in anfrage.headers.items()}})
        return _Antwort(b'{"ts":"2026-09-25T10:00:00Z","anzahl":0,"mit_token":true,"offen":[]}')
    umgebung_nachgang = {
        "NEWSLETTER_WORKER_BASE": "https://abos.beispiel.de",
        "NEWSLETTER_WORKER_EXPORT_KEY": "lese-schluessel",
        "NEWSLETTER_WORKER_WRITE_KEY": "schreib-schluessel",
    }
    urllib.request.urlopen = open_nachgang
    try:
        base_n, key_n = worker_konfig(umgebung_nachgang)
        antwort_n = worker_abfrage("/export/pending", {"mit_token": "1"},
                                   base=base_n, key=worker_schreibschluessel(umgebung_nachgang))
    finally:
        urllib.request.urlopen = echt_open
    pruefe(gesehen["headers"].get("x-ff-key") == "schreib-schluessel",
           f"Nachgang-Export: falscher Schlüssel ({gesehen['headers'].get('x-ff-key')})")
    pruefe("mit_token=1" in gesehen["url"],
           f"Nachgang-Export: mit_token fehlt ({gesehen['url']})")
    pruefe(antwort_n.get("mit_token") is True, "Nachgang-Export: Token-Zusage fehlt")
    # Ohne separaten Schreibschluessel gibt es keinen Rueckfall. Auch ein
    # versehentlich identischer Schreib-/Leseschluessel bleibt ungueltig.
    pruefe(worker_schreibschluessel({"NEWSLETTER_WORKER_EXPORT_KEY": "nur-einer"}) == "",
           "Leseschluessel darf nicht als Schreibschluessel zurueckfallen")
    pruefe(worker_schreibschluessel({"NEWSLETTER_WORKER_EXPORT_KEY": "gleich",
                                     "NEWSLETTER_WORKER_WRITE_KEY": "gleich"}) == "",
           "identische Rollen muessen fail-closed bleiben")
    pruefe(worker_schreibschluessel({"NEWSLETTER_WORKER_EXPORT_KEY": "lesen",
                                     "NEWSLETTER_WORKER_WRITE_KEY": "schreiben"}) == "schreiben",
           "getrennte Rollen werden nicht erkannt")

    # 11) letzter_fehler: die Ursache für die ❌-Zeile des Digests – aus dem
    #     Journal, in dem nur Hashes und die Anbieter-Meldung stehen.
    tmp_j = tempfile.mkdtemp(prefix="ff-versand-fehler-")
    journal_zeile(tmp_j, {"ts": "2026-09-25T10:16:56+00:00", "modus": "sendefile",
                          "ausgabe": "test-2026-09-25", "empfaenger": "5ebc8f38444904a8",
                          "transport": "resend", "status": "fehler",
                          "detail": "HTTP 403 · KANTE (Error 1010, Signaturfilter)"})
    pruefe("KANTE" in letzter_fehler(tmp_j, ausgabe="test-2026-09-25"),
           "letzter_fehler: Ursache der falschen Ausgabe gefunden")
    pruefe(letzter_fehler(tmp_j, ausgabe="liste-2026-09-25") == "",
           "letzter_fehler: Ausgabe-Filter greift nicht")
    pruefe(letzter_fehler(os.path.join(tmp_j, "gibts-nicht")) == "",
           "letzter_fehler: fehlendes Journal muss leer melden, nicht werfen")
    _shutil.rmtree(tmp_j, ignore_errors=True)

    # 12) Hash-Schlüssel (Befund P2, 13.12.2026): Ein ECHTER Versand ohne
    #     stabilen Schlüssel ist gesperrt – sonst stünden ungesalzene,
    #     nachrechenbare Adress-Hashes im öffentlichen Journal. Ein
    #     Trockenlauf/Testlauf bleibt erlaubt.
    pruefe(_hash_schluessel() == b"", "Hash-Schlüssel: Testumgebung liefert unerwartet einen Schlüssel")
    pruefe_hash_schluessel({"FF_NEWSLETTER_TESTMODUS": "1"})  # darf nicht werfen
    try:
        pruefe_hash_schluessel({})
        pruefe(False, "Hash-Schlüssel: Live-Versand ohne Schlüssel NICHT gesperrt")
    except SystemExit as exc:
        pruefe("NEWSLETTER_HASH_KEY" in str(exc), "Hash-Schlüssel: Sperrmeldung nennt den Schlüssel nicht")
    pruefe_hash_schluessel({"NEWSLETTER_HASH_KEY": "x" * 32})
    pruefe_hash_schluessel({"RESEND_API_KEY": "re_test"})
    # Ein Live-Versand über sende_datei bricht VOR jedem Netzversuch ab.
    tmp_h = tempfile.mkdtemp(prefix="ff-versand-hash-")
    tmp_hd = os.path.join(tempfile.gettempdir(), "ff-hashtest.json")
    with open(tmp_hd, "w", encoding="utf-8") as fh:
        json.dump({"empfaenger": [{"email": "h@beispiel.de", "html": "<p>hi</p>"}]}, fh)
    try:
        try:
            sende_datei(tmp_hd, root=tmp_h, env={"NEWSLETTER_TRANSPORT": "smtp",
                                                 "NEWSLETTER_SMTP_HOST": "127.0.0.1"},
                        konf=konf)
            pruefe(False, "Hash-Schlüssel: SMTP-Versand ohne Schlüssel lief los")
        except SystemExit as exc:
            pruefe("Hash-Schlüssel" in str(exc), "Hash-Schlüssel: SMTP-Sperre ohne klare Meldung")
    finally:
        os.remove(tmp_hd)
        _shutil.rmtree(tmp_h, ignore_errors=True)

    # 13) Bestätigungs-Zustellung (Befunde P1, 13.12.2026): Anspruch VOR dem
    #     Versand, Fehlschlag wird NICHT als „gesendet“ gebucht, Deckel nach
    #     drei Zustellungen ohne „abgelaufen“.
    gesehen.clear()
    meldungen: list = []
    anspruch_antwort = {"status": "ok", "abo_status": "pending", "versuche": 1,
                        "anspruch": True, "naechster_versuch": True}

    def open_versuch(anfrage, timeout=None):
        # worker_abfrage sendet JSON, worker_melden Formular – beides lesen.
        roh = anfrage.data or b""
        roh = roh.decode("utf-8") if isinstance(roh, bytes) else str(roh)
        if roh.strip().startswith("{"):
            felder = dict(json.loads(roh))
        else:
            felder = dict(urllib.parse.parse_qsl(roh))
        meldungen.append(felder)
        gesehen.clear()
        gesehen.update({"url": anfrage.full_url,
                        "headers": {k.lower(): v for k, v in anfrage.headers.items()}})
        return _Antwort(json.dumps(anspruch_antwort).encode("utf-8"))

    klass = globals()["bestaetigung_zustellen"]
    tmp_z = tempfile.mkdtemp(prefix="ff-versand-zustellung-")
    env_z = {"NEWSLETTER_TRANSPORT": "dryrun", "NEWSLETTER_WORKER_BASE": "https://abos.beispiel.de"}
    urllib.request.urlopen = open_versuch
    try:
        # a) Trockenlauf: erst Anspruch, dann (dryrun-)Versand, dann „gesendet“.
        ergebnis = klass({"email": "z@beispiel.de", "token": "tok-z1", "versuche": 1},
                         base="https://abos.beispiel.de", schreibschluessel="schreib",
                         konf=konf, env=env_z, root=tmp_z, schlafen=lambda _s: None)
    finally:
        urllib.request.urlopen = echt_open
    pruefe(ergebnis == "zugestellt", f"Zustellung: Trockenlauf lieferte {ergebnis}")
    pruefe([m.get("ergebnis") for m in meldungen] == ["anspruch", "gesendet"],
           f"Zustellung: Reihenfolge Anspruch/gesendet falsch ({meldungen})")
    pruefe(gesehen["headers"].get("x-ff-key") == "schreib",
           "Zustellung: Schreibschlüssel fehlt am Versuchs-Endpunkt")
    pruefe(meldungen[0].get("token") == "tok-z1", "Zustellung: Token fehlt im Anspruch")

    # b) Der 3er-Deckel: Anspruch abgelehnt -> KEINE Mail, KEIN „gesendet“.
    meldungen.clear()
    anspruch_antwort = {"status": "ok", "abo_status": "pending", "versuche": 3,
                        "anspruch": False, "naechster_versuch": False}
    urllib.request.urlopen = open_versuch
    try:
        ergebnis = klass({"email": "z@beispiel.de", "token": "tok-z2", "versuche": 3},
                         base="https://abos.beispiel.de", schreibschluessel="schreib",
                         konf=konf, env=env_z, root=tmp_z, schlafen=lambda _s: None)
    finally:
        urllib.request.urlopen = echt_open
    pruefe(ergebnis == "bereits-bestellt",
           f"Zustellung: Deckel nach 3 Zustellungen greift nicht ({ergebnis})")
    pruefe([m.get("ergebnis") for m in meldungen] == ["anspruch"],
           f"Zustellung: trotz Deckel gesendet/gemeldet ({meldungen})")

    # c) Nicht mehr offen (abgelaufen/abgemeldet): nichts senden.
    meldungen.clear()
    anspruch_antwort = {"status": "ok", "abo_status": "abgelaufen", "versuche": 1,
                        "anspruch": False, "naechster_versuch": False}
    urllib.request.urlopen = open_versuch
    try:
        ergebnis = klass({"email": "z@beispiel.de", "token": "tok-z3"},
                         base="https://abos.beispiel.de", schreibschluessel="schreib",
                         konf=konf, env=env_z, root=tmp_z, schlafen=lambda _s: None)
    finally:
        urllib.request.urlopen = echt_open
    pruefe(ergebnis == "abgelaufen", f"Zustellung: fremder Abo-Zustand ignoriert ({ergebnis})")
    pruefe([m.get("ergebnis") for m in meldungen] == ["anspruch"],
           "Zustellung: fremder Abo-Zustand wurde trotzdem gesendet")

    # d) Transportfehler -> “fehler”, KEIN „gesendet“ (der Kernbefund P1).
    meldungen.clear()
    anspruch_antwort = {"status": "ok", "abo_status": "pending", "versuche": 1,
                        "anspruch": True, "naechster_versuch": True}
    urllib.request.urlopen = open_versuch
    echter_sende = globals()["sende_datei"]
    try:
        globals()["sende_datei"] = lambda *a, **k: 2  # Anbieter lehnt ab
        ergebnis = klass({"email": "z@beispiel.de", "token": "tok-z4"},
                         base="https://abos.beispiel.de", schreibschluessel="schreib",
                         konf=konf, env=env_z, root=tmp_z, schlafen=lambda _s: None)
    finally:
        globals()["sende_datei"] = echter_sende
        urllib.request.urlopen = echt_open
    pruefe(ergebnis == "fehler", f"Zustellung: Fehlschlag nicht gemeldet ({ergebnis})")
    pruefe([m.get("ergebnis") for m in meldungen] == ["anspruch"],
           f"Zustellung: Fehlschlag wurde als „gesendet“ gebucht ({meldungen})")

    # e) Anspruch nicht möglich (Worker 500) -> kein Versand, kein Raten.
    meldungen.clear()
    def open_kaputt(anfrage, timeout=None):
        raise _uerr.HTTPError(anfrage.full_url, 500, "kaputt", {}, _io.BytesIO(b"{}"))
    urllib.request.urlopen = open_kaputt
    try:
        ergebnis = klass({"email": "z@beispiel.de", "token": "tok-z5"},
                         base="https://abos.beispiel.de", schreibschluessel="schreib",
                         konf=konf, env=env_z, root=tmp_z, schlafen=lambda _s: None)
    finally:
        urllib.request.urlopen = echt_open
    pruefe(ergebnis == "kein-anspruch",
           f"Zustellung: ohne Anspruch wurde trotzdem gesendet ({ergebnis})")

    _shutil.rmtree(tmp_z, ignore_errors=True)

    # 14) Nachgang: Sperre gilt UNABHÄNGIG vom Anmeldealter (Befund P1).
    #     Eine 40 Minuten alte Anmeldung, deren Mail vor 5 Minuten rausging,
    #     darf NICHT erneut senden; ein Lauf zwei Minuten später ebenso wenig.
    nun = datetime.datetime.now(datetime.timezone.utc)
    alt_iso = (nun - datetime.timedelta(minutes=40)).isoformat(timespec="seconds")
    frisch_iso = (nun - datetime.timedelta(minutes=5)).isoformat(timespec="seconds")

    def open_pending(anfrage, timeout=None):
        gesehen.clear()
        gesehen.update({"url": anfrage.full_url})
        return _Antwort(json.dumps({
            "ts": nun.isoformat(), "anzahl": 1, "mit_token": True,
            "offen": [{"email": "n@beispiel.de", "seit": alt_iso,
                       "bestaetigung_gesendet": frisch_iso, "versuche": 1,
                       "token": "tok-n1"}],
        }).encode("utf-8"))

    urllib.request.urlopen = open_pending
    gesendet_n = []
    echter_sende = globals()["sende_datei"]
    globals()["sende_datei"] = lambda *a, **k: gesendet_n.append(a) or 0
    try:
        rc = sende_nachgang(root=tmp_z, env={
            "NEWSLETTER_WORKER_BASE": "https://abos.beispiel.de",
            "NEWSLETTER_WORKER_EXPORT_KEY": "lesen",
            "NEWSLETTER_WORKER_WRITE_KEY": "schreiben",
            "NEWSLETTER_TRANSPORT": "dryrun",
        }, schlafen=lambda _s: None)
    finally:
        globals()["sende_datei"] = echter_sende
        urllib.request.urlopen = echt_open
    pruefe(rc == 0, f"Nachgang: Sperrlauf meldet Exit {rc}")
    pruefe(not gesendet_n, "Nachgang: Mail trotz laufender 60-Minuten-Sperre gesendet")

    # Und die Gegenprobe: nach Ablauf der Sperre wird gesendet.
    alt_letzter = (nun - datetime.timedelta(minutes=61)).isoformat(timespec="seconds")

    def open_pending_frei(anfrage, timeout=None):
        return _Antwort(json.dumps({
            "ts": nun.isoformat(), "anzahl": 1, "mit_token": True,
            "offen": [{"email": "n@beispiel.de", "seit": alt_iso,
                       "bestaetigung_gesendet": alt_letzter, "versuche": 1,
                       "token": "tok-n1"}],
        }).encode("utf-8"))

    meldungen.clear()
    anspruch_antwort = {"status": "ok", "abo_status": "pending", "versuche": 2,
                        "anspruch": True, "naechster_versuch": True}

    def open_beides(anfrage, timeout=None):
        if "/export/pending" in anfrage.full_url:
            return open_pending_frei(anfrage, timeout)
        return open_versuch(anfrage, timeout)

    urllib.request.urlopen = open_beides
    gesendet_n.clear()
    globals()["sende_datei"] = lambda *a, **k: gesendet_n.append(a) or 0
    try:
        rc = sende_nachgang(root=tmp_z, env={
            "NEWSLETTER_WORKER_BASE": "https://abos.beispiel.de",
            "NEWSLETTER_WORKER_EXPORT_KEY": "lesen",
            "NEWSLETTER_WORKER_WRITE_KEY": "schreiben",
            "NEWSLETTER_TRANSPORT": "dryrun",
        }, schlafen=lambda _s: None)
    finally:
        globals()["sende_datei"] = echter_sende
        urllib.request.urlopen = echt_open
    pruefe(rc == 0 and len(gesendet_n) == 1,
           f"Nachgang: fällige Mail nach der Sperre nicht gesendet ({len(gesendet_n)})")
    pruefe([m.get("ergebnis") for m in meldungen] == ["anspruch", "gesendet"],
           f"Nachgang: Anspruch/gesendet-Reihenfolge falsch ({meldungen})")

    # 15) Nachgang mit Transportfehler: Exit 1 (Rest offen), KEIN „gesendet“.
    meldungen.clear()
    urllib.request.urlopen = open_beides
    globals()["sende_datei"] = lambda *a, **k: 2
    try:
        rc = sende_nachgang(root=tmp_z, env={
            "NEWSLETTER_WORKER_BASE": "https://abos.beispiel.de",
            "NEWSLETTER_WORKER_EXPORT_KEY": "lesen",
            "NEWSLETTER_WORKER_WRITE_KEY": "schreiben",
            "NEWSLETTER_TRANSPORT": "dryrun",
        }, schlafen=lambda _s: None)
    finally:
        globals()["sende_datei"] = echter_sende
        urllib.request.urlopen = echt_open
    pruefe(rc == 1, f"Nachgang: Fehlschlag meldet Exit {rc} statt 1")
    pruefe([m.get("ergebnis") for m in meldungen] == ["anspruch"],
           f"Nachgang: Fehlschlag wurde als Zustellung gebucht ({meldungen})")
    _shutil.rmtree(tmp_z, ignore_errors=True)

    print(f"✅ newsletter_versand Selftest: {pruefungen} Fälle grün "
          "(Resend-Payload, MIME, SMTP-Sink mit Bounce, Bestätigung, Transports, "
          "Journal, Kopfzeilen/Kante, Worker-Schlüssel, Hash-Schlüssel-Pflicht, "
          "Versuchs-Anspruch/Fehlerbuchung/60-Minuten-Sperre).")
    return 0


# ------------------------------------------------------------------ CLI
def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Newsletter-Mail-Versand (Eigenbetrieb: Resend/SMTP/dry-run)")
    ap.add_argument("--root", default=BLOG_DIR)
    ap.add_argument("--send-file", default="", help="Empfänger-Datei (JSON: ausgabe, betreff, empfaenger[])")
    ap.add_argument("--bestaetigung", default="", help="Token: Bestätigungs-Mail senden")
    ap.add_argument("--nachgang", action="store_true", help="offene Bestätigungen nachsenden (Catch-up)")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args(argv)
    if args.selftest:
        return _selftest()
    if args.send_file:
        return sende_datei(os.path.abspath(args.send_file), root=os.path.abspath(args.root))
    if args.bestaetigung:
        return sende_bestaetigung(args.bestaetigung.strip(), root=os.path.abspath(args.root))
    if args.nachgang:
        return sende_nachgang(root=os.path.abspath(args.root))
    ap.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
