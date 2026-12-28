#!/usr/bin/env python3
"""
Professionelle Keyword-Optimierung (automatisch, kostenlos) – PREMIUM v2 (09/2026)

Ebene 1 – AUDIT bestehender Artikel (On-Page-Keyword-Checks):
  Für jeden Artikel (Haupt-Keyword = erstes Keyword im Frontmatter):
    ✅ Keyword im Titel?
    ✅ Keyword in der Meta-Description?
    ✅ Keyword im ersten Absatz (erste 250 Zeichen)?
    ✅ Keyword in mind. einer H2/H3-Überschrift?
    ✅ Keyword im URL-Slug?
    ✅ Keyword-Dichte (0,3% - 3,0% = optimal)
  → Score 0-100 pro Artikel, Gesamt-Report, Exit-Code für CI

Ebene 2 – KI-Keyword-Vorschläge (optional, falls GEMINI_API_KEY/GROQ_API_KEY
  gesetzt ist): schlägt 3-5 verwandte Keywords (LSI) pro Artikel vor.

Ebene 3 – PREMIUM-HEALING (neu 09/2026, Issue #303):
  --fix heilt Artikel deterministisch auf 100/100:
    • Titel: Keyword an den Anfang, Doppelpunkt-Konvention, 50-60 Zeichen
    • Description: Keyword vorn, CTR-Vorliebe 120+ Zeichen, Satzende –
      und GARANTIERT im Snippet-Fenster der SSOT (scripts/serp_limits.py:
      100–155 Zeichen UND ≤ 985 px). Die alten Schreiber-Grenzen (160)
      sind seit WF-7B6B / #925 (29.10.2026) entfernt: Dieser Heiler hatte
      damit eine Description mit 1011 px geschrieben.
    • Erster Absatz: wird NUR gemeldet, nie umgeschrieben (24.12.2026) –
      der Einstieg gehört der Redaktion, siehe `hat_keyword` / `check_article`
    • H2/H3: erste H2 mit Keyword anreichern, falls keine H2 Keyword trägt
    • Dichte: nur gemeldet, nie Sätze eingesetzt (Entscheidung zu #1691,
      28.12.2026 – die früheren Schablonen „Darum geht es hier konkret: …“ /
      „Genau das ist der Hebel: …“ sind Redaktions-Rauschen, kein Text).
      `heal_density` entfernt vorhandene Schablonen und plaintextige
      „… im Check:“-Stempel, fügt aber nie einen Satz ein.
  Idempotent, self-tested, fail-closed – wie alle FrankAutoOps-Gates.

Nutzung:
    python3 scripts/keyword_optimizer.py            # Audit
    python3 scripts/keyword_optimizer.py --json     # JSON-Report
    python3 scripts/keyword_optimizer.py --ai       # + KI-Vorschläge
    python3 scripts/keyword_optimizer.py --fix      # Heilt kritische Artikel
    python3 scripts/keyword_optimizer.py --fix --ai --apply  # Full Premium

Exit-Code: 0 = ok, 1 = Artikel mit kritischen Keyword-Lücken
           2 = Selbsttest/Sabotage
"""
import json
import os
import re
import sys

BLOG_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
POSTS_DIR = os.path.join(BLOG_DIR, "content", "posts")
sys.path.insert(0, os.path.join(BLOG_DIR, "scripts"))
from post_utils import (list_post_paths, slug_of, safe_title_cut,  # noqa: E402
                        join_article, doppel_freies_feld)
import serp_limits  # noqa: E402  (SSOT: Snippet-Fenster – keine zweite Zahl)
import llm_client  # noqa: E402

DENSITY_MIN = 0.003
DENSITY_MAX = 0.03

# ---------------------------------------------------------------------------
#  Snippet-Fenster: EINE Quelle (WF-7B6B / #925, 29.10.2026)
# ---------------------------------------------------------------------------
#  Dieser SCHREIBER lief jahrelang mit eigenen Zahlen (70–160 Zeichen) und
#  produzierte am 27.10.2026 genau den Befund, den das Snippet-Gate am
#  28.10.2026 fing: eine Description mit 153 Zeichen und 1011 px – innerhalb
#  des eigenen Limits, außerhalb des Marktes (155 Zeichen / 985 px). Die
#  Wachen waren seit dem 27.10. an die SSOT gebunden, die Schreiber nicht.
#  Seitdem lesen sie hier: Grenzen, Breitenmaß und das Kürzen kommen aus
#  `serp_limits`; 120 bleibt die CTR-Präferenz, keine Grenze.
DESC_MIN = serp_limits.DESC_MIN_ZEICHEN          # 100 – Markt
DESC_MAX = serp_limits.DESC_MAX_ZEICHEN          # 155 – Markt
DESC_OPT_MIN = 120                               # Vorliebe (CTR), keine Grenze
DESC_OPT_MAX = DESC_MAX                          # Vorliebe endet an der Grenze

REPORT = os.path.join(BLOG_DIR, "KEYWORD-REPORT.md")

# ---------------------------------------------------------------------------
# Norm & Helpers
# ---------------------------------------------------------------------------

def norm(s):
    s = s.lower()
    s = re.sub(r"[äàáâ]", "ae", s)
    s = re.sub(r"[öòóô]", "oe", s)
    s = re.sub(r"[üùúû]", "ue", s)
    s = re.sub(r"ß", "ss", s)
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


# Ab dieser Länge zählt das Kernwort auch als ENDE eines Kompositums. Kürzere
# Kernwörter träfen zufällig („Reise“ steckt in „Kreise“).
KOMPOSITUM_MIN = 8


def hat_keyword(text: str, main_kw: str) -> bool:
    """Steht das Haupt-Keyword oder sein Kernwort im Text?

    EINE Definition für Prüfung und Heilung. Sie stand vorher als Kopie in
    `check_article`, `heal_article_file` und im Selbsttest.

    Kernwort ist das erste Wort ab drei Zeichen. Im Deutschen steht es auch am
    Ende eines Kompositums: „Gaspreisgarantie“ trägt „Preisgarantie“. Vorfall
    24.12.2026: Diese Form galt als fehlend, der Heiler schrieb deshalb
    „Preisgarantie Gas: Gaspreisgarantie: Prüfe …“ und kürzte das Satzende weg.
    """
    text = norm(text)
    nk = norm(main_kw)
    if not nk:
        return False
    if nk in text:
        return True
    core = next((t for t in nk.split() if len(t) >= 3), nk)
    for w in text.split():
        if w.startswith(core):
            return True
        if len(w) >= 4 and core.startswith(w):
            return True
        if len(core) >= KOMPOSITUM_MIN and w.endswith(core):
            return True
    return False


def split_fm(content: str):
    if not content.startswith("---"):
        return "", content, content
    parts = content.split("---", 2)
    if len(parts) < 3:
        return "", content, content
    return parts[1], parts[2], content


def fm_get(fm: str, key: str) -> str:
    m = re.search(rf"^{re.escape(key)}:\s*[\"']?(.*?)[\"']?\s*$", fm, re.M)
    return (m.group(1).strip() if m else "")


def fm_set(content: str, key: str, value: str) -> str:
    fm, body, _ = split_fm(content)
    if not fm and not content.startswith("---"):
        return content
    v = value.replace("\\", "\\\\").replace('"', '\\"')
    line = f'{key}: "{v}"'
    if re.search(rf"^{re.escape(key)}:", fm, re.M):
        fm2 = re.sub(rf"^{re.escape(key)}:.*$", line, fm, count=1, flags=re.M)
    else:
        fm2 = fm.rstrip("\n") + "\n" + line + "\n"
    # F7 (WF-54C4 #643): Der Schreiber darf NIE einen zweiten Schlüssel
    # hinterlassen – Hugo bricht daran den ganzen Build ab, PyYAML liest still.
    fm2 = doppel_freies_feld(fm2, key)
    return join_article(fm2, body)


def fm_set_list(content: str, key: str, items: list[str]) -> str:
    items = [i for i in items if i][:8]
    rendered = "[" + ", ".join(f'"{i}"' for i in items) + "]"
    fm, body, _ = split_fm(content)
    line = f"{key}: {rendered}"
    if re.search(rf"^{re.escape(key)}:", fm, re.M):
        fm2 = re.sub(rf"^{re.escape(key)}:.*$", line, fm, count=1, flags=re.M)
    else:
        fm2 = fm.rstrip("\n") + "\n" + line + "\n"
    fm2 = doppel_freies_feld(fm2, key)      # F7-Schlussregel (WF-54C4 #643)
    return join_article(fm2, body)


# ---------------------------------------------------------------------------
# Self-test (Premium-Gate-Pattern)
# ---------------------------------------------------------------------------

def _selftest() -> list[str]:
    err = []
    # --- Dichte & Schablonen (#585-Nachtrag, Entscheidung zu #1691) --------
    # Realfall auf main: ein gebeugtes Keyword mit doppeltem Verb in einem
    # Satz. Die Apposition („Darum geht es hier konkret: …“) war
    # grammatisch sicher, aber als wiederkehrende Schablone in 11+ Beiträgen
    # sichtbares Maschinenrauschen. Seit #1691 gilt deshalb dieselbe Regel
    # wie für den Einstieg (#1688): Dichte wird gemeldet, nie durch
    # eingesetzte Sätze „geheilt“.
    body_dicht = "## Überschrift\n\nEin kurzer Text ohne Keyword.\n\n## Fazit\n\nEnde.\n"
    if heal_density(body_dicht, "Gasrechnung senken") != body_dicht:
        err.append("heal_density: setzt bei zu geringer Dichte einen Satz ein")
    mit_schablonen = (
        "Einleitung mit Substanz und einem klaren ersten Satz.\n\n"
        "## Bedarf\n\n"
        "Darum geht es hier konkret: Handytarif 2026 vergleichen.\n\n"
        "Öffne deine letzten Rechnungen für volle Monate.\n\n"
        "**Faustregel:** Wer die Frist verpasst, zahlt weiter.\n\n"
        "Genau das ist der Hebel: Handytarif 2026 vergleichen.\n\n"
        "## Häufige Fragen\n"
    )
    bereinigt = heal_density(mit_schablonen, "Handytarif 2026 vergleichen")
    if "Darum geht es hier konkret:" in bereinigt or "Genau das ist der Hebel:" in bereinigt:
        err.append("heal_density: entfernt die Dichte-Schablonen nicht")
    if "Öffne deine letzten Rechnungen" not in bereinigt or "**Faustregel:**" not in bereinigt:
        err.append("heal_density: hat redaktionellen Text mit entfernt")
    if heal_density(bereinigt, "Handytarif 2026 vergleichen") != bereinigt:
        err.append("heal_density: nicht idempotent")
    # „… im Check:“ – plaintextiger Stempel am Absatzanfang fällt; ein
    # verlinkter Vorspann bleibt fail-closed stehen (Linkverlust = Eingriff).
    gestempelt = (
        "Sparen im Herbst im Check: Wenn die Heizperiode beginnt, ändern sich Ausgaben.\n\n"
        "Zweiter Absatz bleibt unverändert stehen.\n"
    )
    entstempelt = entferne_check_praefix(gestempelt)
    if not entstempelt.startswith("Wenn die Heizperiode beginnt") or "im Check:" in entstempelt:
        err.append("entferne_check_praefix: plaintextiger Stempel nicht entfernt")
    verlinkt = ("Weihnachten [Budget planen](../../posts/x/) im Check: "
                "Jedes Jahr läuft es gleich.\n")
    if entferne_check_praefix(verlinkt) != verlinkt:
        err.append("entferne_check_praefix: verlinkter Vorspann wurde angefasst (fail-closed verletzt)")
    if entferne_check_praefix(entstempelt) != entstempelt:
        err.append("entferne_check_praefix: nicht idempotent")
    if norm("Frugalismus-Tipps") != "frugalismus tipps":
        err.append("norm Frugalismus-Tipps")
    if norm("Gasrechnung senken") != "gasrechnung senken":
        err.append("norm Gasrechnung")

    if not hat_keyword("Frugalismus-Tipps: Sparen ohne Frust", "Frugalismus-Tipps"):
        err.append("hat_keyword Titel")
    if not hat_keyword("Gasrechnung senken im Spätsommer", "Gasrechnung senken"):
        err.append("hat_keyword Gas")
    if not hat_keyword("Gaspreisgarantie: Prüfe deinen Vertrag.", "Preisgarantie Gas"):
        err.append("hat_keyword erkennt das Kernwort im Kompositum nicht")
    if hat_keyword("Weite Kreise im Garten.", "Reise buchen"):
        err.append("hat_keyword: kurzes Kernwort trifft zufällig („Reise“ in „Kreise“)")

    t = safe_title_cut("Frugalismus-Tipps: Sparen ohne Frust – Vier Tricks gegen teure Alltagsfehler im Haushalt", 60)
    if "frugalismus" not in norm(t):
        err.append(f"safe_title_cut verliert Keyword: {t}")
    if len(t) > 60:
        err.append(f"safe_title_cut zu lang: {len(t)}")

    healed = heal_title("Sparen ohne Frust: Vier Tricks gegen teure Alltagsfehler", "Frugalismus-Tipps")
    if "frugalismus" not in norm(healed):
        err.append(f"heal_title verliert Keyword: {healed}")
    if len(healed) > 60 or len(healed) < 30:
        err.append(f"heal_title Länge: {len(healed)} – {healed}")

    hd = heal_description("Vier Tricks gegen teure Fehler.", "Frugalismus-Tipps", "Frugalismus-Tipps helfen dir, teure Fehler zu vermeiden und bares Geld zu sparen. Mit 4 Tricks sparst du bis zu 3700 Euro.")
    if "frugalismus" not in norm(hd):
        err.append(f"heal_description verliert Keyword: {hd}")
    # Grenzen kommen aus der SSOT, nicht aus diesem Schreiber (WF-7B6B #925).
    if serp_limits.befunde(hd):
        err.append(f"heal_description verstößt gegen die SSOT: {serp_limits.befunde(hd)} – {hd}")

    # ------------------------------------------------------------------
    #  WF-7B6B / #925 (29.10.2026): Der Vorfall als Probe.
    #  „DSL Hacks: " vor eine passende Description ergab 153 Zeichen und
    #  1011 px – innerhalb der alten Schreiber-Grenze (160), außerhalb des
    #  Marktes (155/985). Seitdem darf heal_description das nicht mehr.
    # ------------------------------------------------------------------
    vorfall = ("WLAN-Verstärker oder Mesh-WLAN? So findest du 2026 heraus, "
               "was dein Zuhause wirklich braucht – mit klaren Kosten und "
               "einer Entscheidungshilfe.")
    geheilt = heal_description(vorfall, "DSL Hacks")
    if "dsl hacks" not in norm(geheilt):
        err.append(f"#925: heal_description verliert das Keyword: {geheilt}")
    if serp_limits.befunde(geheilt):
        err.append(f"#925: geheiltes Ergebnis verstößt gegen die SSOT: "
                   f"{serp_limits.befunde(geheilt)} – {geheilt}")
    if heal_description(geheilt, "DSL Hacks") != geheilt:
        err.append("#925: Heilung ist nicht idempotent")
    # Gegenprobe: passt die Description schon UND ist das Keyword drin,
    # bleibt sie Byte-gleich (nur Satzende).
    if heal_description(vorfall, "Mesh-WLAN") != vorfall:
        err.append("#925: eine passende Description mit Keyword wurde verändert")
    # Ein Präfix, der nicht ins Fenster passt, wird gekürzt – nie geschrieben.
    breit = ("Wohngebäude und Wärmewende: Warum Wärmeverlust, Wärmepumpe und "
             "Wartung zusammengehören. Wer Wohnraum warm hält, spart mit "
             "Wärmedämmung.")
    hb = heal_description(breit, "Wärmewende")
    if serp_limits.befunde(hb):
        err.append(f"#925: breite Description wurde nicht geheilt: {serp_limits.befunde(hb)} – {hb}")
    # Was nicht zu heilen ist (ein einziges riesiges Wort), bleibt liegen –
    # der Schreiber erfindet keine Verletzung und keine halbe Zeile.
    if heal_description("W" * 300, "Strom") != "W" * 300:
        err.append("#925: unheilbarer Text wurde verändert")

    body2 = "Intro.\n\n## Warum dein Mindset wichtig ist\n\nText."
    nb2 = heal_h2(body2, "Frugalismus-Tipps")
    if "frugalismus" not in norm(nb2.lower()):
        err.append("heal_h2 verliert Keyword")
    return err


# ---------------------------------------------------------------------------
# Healing primitives (deterministisch, idempotent)
# ---------------------------------------------------------------------------

def heal_title(old_title: str, main_kw: str) -> str:
    old_title = (old_title or "").strip()
    main_kw = (main_kw or "").strip()
    if not main_kw:
        return old_title
    if norm(main_kw) in norm(old_title):
        if len(old_title) > 60:
            return safe_title_cut(old_title, 60)
        return old_title
    if ":" in old_title:
        head, tail = old_title.split(":", 1)
        head = head.strip()
        tail = tail.strip()
        if len(tail) >= 12:
            candidate = f"{main_kw}: {tail}"
        else:
            candidate = f"{main_kw}: {old_title}"
    else:
        candidate = f"{main_kw}: {old_title}"
    if len(candidate) > 60:
        candidate = safe_title_cut(candidate, 60)
        if norm(main_kw) not in norm(candidate):
            budget = 60 - len(main_kw) - 2
            if budget > 12:
                tail_part = old_title
                if ":" in old_title:
                    tail_part = old_title.split(":", 1)[1].strip() or old_title
                cut_tail = safe_title_cut(tail_part, budget) if len(tail_part) > budget else tail_part
                candidate = f"{main_kw}: {cut_tail}"
            else:
                candidate = safe_title_cut(main_kw, 60)
    if len(candidate) < 30:
        candidate = f"{main_kw}: {old_title}"[:60]
    return candidate.strip()


def _satzende(text: str) -> str:
    """Satzende sicherstellen, ohne die SSOT zu verletzen.

    Ein angehängtes „." ist ein Zeichen (14 px): Passt es nicht mehr ins
    Fenster, weicht das letzte Zeichen – oder der Punkt bleibt weg und die
    Metadaten-Wache meldet den Befund (ehrlicher als eine Verletzung).
    """
    if not text or text[-1] in ".!?…":
        return text
    if not serp_limits.befunde(text + "."):
        return text + "."
    if len(text) > 1 and not serp_limits.befunde(text[:-1].rstrip() + "."):
        return text[:-1].rstrip() + "."
    return text


def heal_description(old_desc: str, main_kw: str, body: str = "") -> str:
    """Description mit Keyword vorn – und GARANTIERT im Snippet-Fenster.

    WF-7B6B / #925 (29.10.2026): Diese Funktion schrieb am 27.10.2026
    „DSL Hacks: " vor eine passende Description. Das Ergebnis hatte 153
    Zeichen (eigenes Limit: 160) und 1011 px Breite (Markt: 985). Der
    Präfix allein war schuld – und eigene Grenzen im Schreiber. Seitdem
    gilt: Der Kandidat wird gegen die SSOT (`serp_limits`) geprüft, BEVOR
    er geschrieben wird; was nicht passt, wird an der Wortgrenze gekürzt
    (`auf_snippet_kuerzen`). Ist auch das nicht möglich, bleibt die ALTE
    Description stehen: Ein Heiler, der nicht heilen kann, lässt liegen
    und meldet – er erfindet keine neue Verletzung.
    """
    old_desc = (old_desc or "").strip()
    main_kw = (main_kw or "").strip()
    if not main_kw:
        return old_desc
    alt_ok = not serp_limits.befunde(old_desc)

    # 1) Keyword schon drin und Description im Fenster: nichts umbauen,
    #    höchstens das Satzende heilen (M-Klasse der Metadaten-Wache).
    if norm(main_kw) in norm(old_desc) and alt_ok:
        return _satzende(old_desc)

    # 2) Neue Basis: alte Description, body-Auszug oder Notnagel.
    base = old_desc
    if not base or len(base) < 40:
        paras = [p.strip() for p in body.split("\n\n") if p.strip() and not p.strip().startswith("#")]
        for p in paras:
            plain = re.sub(r"[#*_>`|~\[\\]()-]+", " ", p)
            plain = re.sub(r"\s+", " ", plain).strip()
            if len(plain) > 60:
                base = plain[:200]
                break
        if not base:
            base = f"Praxis-Tipps zum {main_kw} – klar erklärt und sofort umsetzbar."

    # 3) Keyword vorn (die eigentliche Aufgabe des Heilings) – aber nur,
    #    wenn das Ergebnis anschließend im Fenster untergebracht werden
    #    kann. Ein Präfix, der nicht hineinpasst, wird gekürzt, nicht
    #    geschrieben.
    if norm(main_kw) not in norm(base):
        basis = f"{main_kw}: {base}"
    else:
        basis = base
    basis = basis.strip()

    # 4) CTR-Vorliebe: auf 120+ bringen – additive Bausteine nur, solange
    #    sie die OBERGrenzen der SSOT einhalten (Länge UND Breite). Die
    #    Untergrenze darf hier nicht sperren: Genau diese Bausteine sollen
    #    sie ja erreichen (`min_zeichen=0` prüft nur die Obergrenzen).
    if len(basis) < DESC_OPT_MIN:
        for add in (" So sparst du jeden Monat bares Geld.",
                    " Schritt für Schritt erklärt – ohne Fachchinesisch.",
                    " Mit praktischen Tipps für den Alltag.",
                    " Vergleiche jetzt und profitiere von fairen Konditionen."):
            if len(basis) >= DESC_OPT_MIN:
                break
            if not serp_limits.befunde(basis + add, min_zeichen=0):
                basis += add

    # 5) SSOT-Nachprüfung VOR dem Schreiben. Zwei Wege, keiner darf die
    #    Grenzen verletzen: neuer Text kürzen, sonst alter Text kürzen,
    #    sonst unverändert lassen (die Metadaten-Wache heilt/meldet dann).
    #    „Unverändert" heißt auch: ein Text, den Kürzen nicht repariert
    #    (zu kurz, unmessbar, ein einziges Riesewort), wird nicht geschrieben.
    if serp_limits.befunde(basis):
        gekuerzt = serp_limits.auf_snippet_kuerzen(basis, min_zeichen=DESC_MIN)
        if gekuerzt is None or gekuerzt == serp_limits.normalisiere(basis):
            if alt_ok:
                return _satzende(old_desc)
            gekuerzt = serp_limits.auf_snippet_kuerzen(old_desc, min_zeichen=DESC_MIN)
            if gekuerzt is None or gekuerzt == serp_limits.normalisiere(old_desc):
                return old_desc
        basis = gekuerzt
    return _satzende(basis)


def erster_para_index(paras: list) -> int:
    """Index des ersten FLIESSABSATZES – für die Keyword-Prüfung des Einstiegs.

    BOT-WATCHDOG #614 (07.10.2026): Bei Reserve-Entwürfen liegt der erste
    Fließabsatz hinter Transparenzhinweis, Kasten und „Das Wichtigste in
    Kürze", also außerhalb der ersten 350 Zeichen. Die Prüfung sieht deshalb
    beides: das Zeichenfenster und diesen Absatz.
    """
    for i, p in enumerate(paras):
        t = p.strip()
        if not t:
            continue
        # Skip markdown constructs, but NOT numeric values like "1.072 €"
        if (t.startswith("#") or t.startswith("|") or t.startswith(">")
                or t.startswith("```") or t.startswith("---")
                or t.startswith("💡") or t.startswith("👉")):
            continue
        if re.match(r"^[-*]\s", t):
            continue
        if re.match(r"^\d+\.\s", t):  # ordered list "1. "
            continue
        if len(t) < 20:
            continue
        return i
    return -1


def heal_h2(body: str, main_kw: str) -> str:
    main_kw = (main_kw or "").strip()
    if not main_kw:
        return body
    for h in re.findall(r"^#{2,3}\s+(.+)$", body, re.M):
        if norm(main_kw) in norm(h):
            return body
    lines = body.split("\n")
    for i, line in enumerate(lines):
        m = re.match(r"^(#{2,3})\s+(.+)$", line)
        if not m:
            continue
        hashes, text = m.group(1), m.group(2).strip()
        if re.search(r"Häufige Fragen|FAQ", text, re.I):
            continue
        if len(text) + len(main_kw) + 3 <= 80:
            new_text = f"{text} – {main_kw}"
        else:
            new_text = f"{main_kw}: {text}"
        if len(new_text) > 90:
            new_text = safe_title_cut(new_text, 80)
        lines[i] = f"{hashes} {new_text}"
        break
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Dichte-Sätze (Governance-Report #585, Nachtrag 05.10.2026)
#
# WARUM DIESE FUNKTION EXISTIERT: Die alte Heilung hat das Keyword mit
# `main_kw.lower()` in fertige Satzschablonen gestanzt. Zwei Defekte, beide
# live gegangen:
#   · „Mit dem richtigen Vorgehen lässt sich die gasrechnung senken um bis zu
#     15 % senken." – das Keyword IST ein Verbalausdruck („Gasrechnung
#     senken"), die Schablone liefert das Verb ein zweites Mal.
#   · „Gerade für weihnachten budget planen gilt: …" – `.lower()` macht aus
#     deutschen Substantiven Kleinschreibung. Falsches Deutsch, und für die
#     Suche ist die Exact-Match-Schreibweise des Keywords sowieso besser.
# Dazu kam eine Themen-Sonderlocke („vor der Heizperiode"), die in jedem
# Nicht-Heiz-Artikel schlicht falsch war.
#
# DIE REGEL, DIE DARAUS FOLGTE (#585): nur Apposition nach Doppelpunkt.
# DIE ENTSCHEIDUNG (#1691, 28.12.2026): Auch die Apposition ist als
# wiederkehrende Schablone Redaktions-Rauschen. Eine Maschine, die Sätze
# in fremde Texte schreibt, kennt weder Wortart noch Ton des Artikels -
# deshalb schreibt sie überhaupt keine Sätze mehr in den Fließtext.
# Dichte ist ein Audit-Befund (wie der Einstieg seit #1688): gemeldet,
# nie durch Einfügung "geheilt". `heal_density` entfernt umgekehrt die
# Alt-Schablonen und plaintextige "im Check:"-Stempel am Absatzanfang.
# Es fügt niemals einen Satz ein und ist idempotent.
SCHABLONEN_PRAEFIXE = (
    "Darum geht es hier konkret:",
    "Genau das ist der Hebel:",
)

# "… im Check:"-Stempel am Absatzanfang: bis zu 120 Zeichen Vorspann ohne
# Satzende und ohne Markdown-Link, dann "im Check:" und der eigentliche
# Satz. Der Vorspann selbst darf einen Doppelpunkt enthalten
# ("Google-Regeln ...: Was ... zählt im Check: **Stand ...**"). Enthält
# der Vorspann einen Link, bleibt er fail-closed stehen - ein Heiler darf
# keinen Link lautlos verlieren; den verlinkten Fall entscheidet die
# Redaktion (fünf Fälle im Bestand, #1691-Folgelauf).
_CHECK_PRAEFIX = re.compile(
    r"^[^.!?\n#>*|\[\]`][^.!?\n]{0,119}?\bim Check:\s+", re.I)
_CHECK_NUR = re.compile(r"^Im Check:\s+")


def entferne_schablonen(body: str) -> str:
    """Entfernt stehende Dichte-Schablonen als eigene Absätze.

    Nur eine Zeile, die allein einen Absatz bildet (Vor- und Nachzeile
    leer/Anfang/Ende) und mit einem SCHABLONEN_PRAEFIX beginnt, fällt.
    Derselbe Satz als Teil eines redaktionellen Absatzes bleibt stehen –
    die Nähe zum Absatzanfang ist das Maschinenmerkmal, nicht der Wortlaut.
    """
    lines = body.split("\n")
    keep = []
    entfernt = 0
    for i, line in enumerate(lines):
        s = line.strip()
        if s.startswith(SCHABLONEN_PRAEFIXE) and s.endswith("."):
            prev_blank = i == 0 or not lines[i - 1].strip()
            next_blank = i == len(lines) - 1 or not lines[i + 1].strip()
            if prev_blank and next_blank:
                entfernt += 1
                continue
        keep.append(line)
    if not entfernt:
        return body
    out = "\n".join(keep)
    # Die eingefügten Schablonen hatten Leerzeilen um sich; was übrig
    # bleibt, sind höchstens zwei Leerzeilen Abstand, nie drei. Ohne
    # entfernte Schablone bleibt der Text byte-gleich (kein Flächenbrand).
    out = re.sub(r"\n{3,}", "\n\n", out)
    return out


def entferne_check_praefix(body: str) -> str:
    """Entfernt plaintextige "... im Check:"-Vorspänne am Absatzanfang.

    Fail-closed: Vorspänne mit Markdown-Link, Satzenden vor dem Stempel
    oder Stempel mitten im Absatz-Text bleiben unverändert stehen.
    """
    lines = body.split("\n")
    for i, line in enumerate(lines):
        if not line.strip() or line.lstrip().startswith(("#", "-", "*", "|", ">")):
            continue
        m = _CHECK_NUR.match(line) or _CHECK_PRAEFIX.match(line)
        if not m:
            continue
        praefix = m.group(0)
        if "[" in praefix or "](" in praefix:
            continue
        rest = line[m.end():]
        if rest and rest[0].islower():
            rest = rest[0].upper() + rest[1:]
        lines[i] = rest
    return "\n".join(lines)


def heal_density(body: str, main_kw: str = "") -> str:
    """Reinigt den Body von Maschinen-Schablonen - fügt nie etwas ein.

    Der Parameter `main_kw` bleibt für die Aufruf-Kompatibilität
    bestehen (keyword_gate, Governance-Vertrag C21); die Reinigung hängt
    bewusst nicht am Keyword, weil eine Schablone auch nach einem
    Keyword-Wechsel Schablone bleibt. Dichte selbst wird in
    `check_article` gemeldet.
    """
    if not body:
        return body
    cleaned = entferne_check_praefix(entferne_schablonen(body))
    return cleaned


def heal_article_file(path: str, include_drafts: bool = False) -> tuple[bool, list[str]]:
    with open(path, encoding="utf-8") as fh:
        content = fh.read()
    fm, body, full = split_fm(content)
    if not include_drafts and "draft: true" in fm:
        return False, []
    def get(key):
        m = re.search(rf"^{key}:\s*[\"']?(.+?)[\"']?\s*$", fm, re.M)
        return m.group(1).strip() if m else ""
    kw_m = re.search(r"^keywords:\s*\[(.*?)\]", fm, re.M)
    if kw_m:
        kws = [k.strip().strip("\"'") for k in kw_m.group(1).split(",") if k.strip()]
    else:
        kws = [k.strip().strip("\"'") for k in get("keywords").split(",") if k.strip()]
    if not kws:
        return False, ["kein Keyword"]
    main_kw = kws[0]
    title = get("title")
    desc = get("description")
    nk = norm(main_kw)
    nb = norm(body)
    core = next((t for t in nk.split() if len(t) >= 3), nk)

    # Der erste Absatz wird hier nicht umgeschrieben: Fehlt das Keyword
    # dort, meldet es `check_article` im Report. Einzige Ausnahme unten:
    # ein plaintextiger Maschinen-Stempel („… im Check: “) am Absatzanfang
    # wird entfernt – das ist Stempel-Entfernung, kein Umschreiben (#1691).
    # Vorfall 24.12.2026: Der Heiler setzte „{Keyword} im Check: “ vor vier frisch
    # redigierte Einstiege („Mietwagen buchen im Check: Der Flug ist gelandet …“).
    checks = {}
    checks["Titel"] = hat_keyword(title, main_kw)
    checks["Description"] = hat_keyword(desc, main_kw)
    checks["Überschrift"] = any(hat_keyword(h, main_kw)
                                for h in re.findall(r"^#{2,3}\s+(.+)$", body, re.M))
    words = re.findall(r"\w+", body)
    total = len(words)
    count = nb.count(nk) + nb.count(core)
    density = count / total if total else 0
    checks["Dichte"] = DENSITY_MIN <= density <= DENSITY_MAX

    actions = []
    new_content = content
    new_body = body
    changed = False

    if not checks["Titel"]:
        new_title = heal_title(title, main_kw)
        if new_title != title:
            new_content = fm_set(new_content, "title", new_title)
            actions.append(f"Titel: '{title[:30]}...' -> '{new_title}'")
            changed = True
            title = new_title

    if not checks["Description"]:
        new_desc = heal_description(desc, main_kw, body)
        if new_desc != desc:
            new_content = fm_set(new_content, "description", new_desc)
            actions.append(f"Description: Keyword '{main_kw}' ergänzt ({len(new_desc)} Z.)")
            changed = True
            desc = new_desc

    if not checks["Überschrift"]:
        healed_body = heal_h2(new_body, main_kw)
        if healed_body != new_body:
            new_body = healed_body
            actions.append(f"H2/H3: Keyword '{main_kw}' in Überschrift ergänzt")
            changed = True

    # Dichte-Schablonen und plaintextige „im Check:“‑Stempel werden immer
    # entfernt – unabhängig von der Dichte, denn die Schablonen selbst
    # treiben die Dichte künstlich. Eingesetzt wird kein Satz (#1691);
    # eine zu niedrige Dichte bleibt ein Befund in `check_article`.
    healed_body = heal_density(new_body, main_kw)
    if healed_body != new_body:
        new_body = healed_body
        actions.append("Schablonen/Check-Präfix entfernt (keine Einfügung)")
        changed = True

    if changed and new_body != body:
        fm_part, _, _ = split_fm(new_content)
        new_content = join_article(fm_part, new_body)

    if changed:
        try:
            import casing_guard as cg
            hits = cg.Sink()
            new_title_cased = cg.apply_rules(title, cg.SEO_RULES, hits, 0, heading=True, continuation=False)
            # SICHERUNG (13.10.2026, Live-Befund „Der stille posten“):
            # Der Titel darf nie kleingeschrieben werden, was der Artikel
            # selbst grossschreibt. Anlass: C12 senkte „Posten“ zum „posten“,
            # weil der Wortschatz von einem mehrdeutigen Wort nur die
            # Verbform kennt – der Artikel ist die verlaesslichere Quelle.
            # Geprueft wird genau das Wort, das C12 senken wollte.
            veto = []
            for h in hits:
                if h.get("regel") != "C12":
                    continue
                wort = h.get("vorher", "")
                if wort and re.search(rf"(?<![A-Za-zÀ-ÿ]){re.escape(wort)}(?![A-Za-zÀ-ÿ])", new_body):
                    veto.append(wort)
            if veto:
                new_title_cased = title
                actions.append("Casing: Titel bleibt – "
                               + ", ".join(veto) + " steht im Artikel gross (Nomen-Veto)")
            if new_title_cased != title:
                new_content = fm_set(new_content, "title", new_title_cased)
                actions.append(f"Casing: Titel -> {new_title_cased[:40]}")
        except Exception:
            pass
        import editorial_review_gate
        blocked = editorial_review_gate.automatic_change_findings(content, new_content)
        if blocked:
            return False, blocked
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(new_content)
    return changed, actions


# ---------------------------------------------------------------------------
# Audit
# ---------------------------------------------------------------------------

def load_articles(include_drafts: bool = False):
    arts = []
    for path in list_post_paths():
        content = open(path, encoding="utf-8").read()
        parts = content.split("---", 2)
        fm = parts[1] if len(parts) > 1 else ""
        body = parts[2] if len(parts) == 3 else content
        if not include_drafts and "draft: true" in fm:
            continue

        def get(key, _fm=fm):
            m = re.search(rf"^{key}:\s*[\"']?(.+?)[\"']?\s*$", _fm, re.M)
            return m.group(1).strip() if m else ""

        title = get("title")
        desc = get("description")
        kw_m = re.search(r"^keywords:\s*\[(.*?)\]", fm, re.M)
        if kw_m:
            kws = [k.strip().strip("\"'") for k in kw_m.group(1).split(",") if k.strip()]
        else:
            kws = [k.strip().strip("\"'") for k in get("keywords").split(",") if k.strip()]
        slug = slug_of(path)
        arts.append({
            "file": slug + ".md",
            "path": path,
            "slug": slug,
            "title": title,
            "description": desc,
            "keywords": kws,
            "body": body,
        })
    return arts


def check_article(a):
    checks = {}
    main_kw = a["keywords"][0] if a["keywords"] else None
    words = re.findall(r"\w+", a["body"])
    total = len(words)

    if not main_kw:
        return {"file": a["file"], "path": a.get("path"), "title": a["title"][:45], "score": 0,
                "issues": ["Kein Keyword im Frontmatter"], "density": 0, "main_kw": None}

    nk = norm(main_kw)
    nb = norm(a["body"])
    # BOT-WATCHDOG #614: Zeichenfenster UND erster Fließabsatz zählen.
    _paras = a["body"].lstrip("\n").split("\n\n")
    _i_abs = erster_para_index(_paras)
    erster_absatz = _paras[_i_abs] if _i_abs >= 0 else ""

    core = next((t for t in nk.split() if len(t) >= 3), nk)

    checks["Titel"] = hat_keyword(a["title"], main_kw)
    checks["Description"] = hat_keyword(a["description"], main_kw)
    checks["Erster Absatz"] = (hat_keyword(a["body"][:350], main_kw)
                               or hat_keyword(erster_absatz, main_kw))
    checks["Überschrift (H2/H3)"] = any(
        hat_keyword(h, main_kw)
        for h in re.findall(r"^#{2,3}\s+(.+)$", a["body"], re.M))
    checks["URL-Slug"] = hat_keyword(a["slug"], main_kw)

    count = nb.count(nk) + nb.count(core)
    density = count / total if total else 0
    checks["Dichte"] = DENSITY_MIN <= density <= DENSITY_MAX

    score = sum(1 for v in checks.values() if v) / len(checks) * 100
    issues = [f"Keyword nicht in: {k}" for k, v in checks.items() if not v]
    if density > DENSITY_MAX:
        issues.append(f"Keyword-Dichte zu hoch ({density*100:.2f}%)")
    elif density < DENSITY_MIN:
        issues.append(f"Keyword-Dichte sehr niedrig ({density*100:.2f}%)")

    return {"file": a["file"], "path": a.get("path"), "title": a["title"][:45], "score": round(score),
            "issues": issues, "density": round(density * 100, 2),
            "main_kw": main_kw, "keywords": a["keywords"]}


CACHE_FILE = os.path.join(BLOG_DIR, ".keyword_suggestions.json")


def load_cache():
    if os.path.exists(CACHE_FILE):
        try:
            with open(CACHE_FILE, encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}


def save_cache(cache):
    with open(CACHE_FILE, "w", encoding="utf-8") as f:
        json.dump(cache, f, ensure_ascii=False, indent=1)


def _call_ai(prompt):
    if llm_client.available("gemini"):
        try:
            return llm_client.chat(
                "gemini", prompt=prompt, model="gemini-3-flash-preview",
                max_tokens=200, timeout=60, attempts=1,
            )
        except Exception:
            pass
    if llm_client.available("groq"):
        try:
            return llm_client.chat(
                "groq", prompt=prompt, max_tokens=200, timeout=60,
                attempts=3,
            )
        except Exception:
            pass
    return None


def ai_suggest(main_kw):
    cache = load_cache()
    if main_kw in cache:
        return cache[main_kw]
    if not (llm_client.available("gemini") or llm_client.available("groq")):
        return None
    prompt = (f"Für das Haupt-Keyword '{main_kw}' eines deutschen Finanz-/Spar-Blogs: "
              f"nenne genau 5 verwandte Suchbegriffe (LSI-Keywords), die Nutzer zusätzlich "
              f"googeln. Antwort: NUR die 5 Begriffe, durch Komma getrennt, "
              f"ohne Nummerierung und ohne Einleitung.")
    raw = _call_ai(prompt)
    if not raw:
        return None
    parts = [p.strip().strip("\"'„“”‚‘") for p in re.split(r"[,\n;]", raw) if p.strip()]
    parts = [re.sub(r"^[\d\-\*\.\s\)]+", "", p).strip() for p in parts]
    parts = [p for p in parts if p and len(p) > 2]
    result = parts[:5]
    if result:
        cache[main_kw] = result
        save_cache(cache)
    return result


def apply_suggestions(articles, suggestions):
    applied = 0
    for a in articles:
        kw = a.get("main_kw")
        if not kw or kw not in suggestions:
            continue
        existing = [norm(k) for k in a["keywords"]]
        new_kws = [k for k in suggestions[kw] if norm(k) not in existing and norm(k) != norm(kw)]
        to_add = new_kws[:2]
        if not to_add:
            continue
        fn = a.get("path") or os.path.join(POSTS_DIR, a["file"])
        content = open(fn, encoding="utf-8").read()
        m = re.search(r"^keywords:\s*\[(.+?)\]", content, re.M)
        if m:
            old_list = m.group(1)
            new_items = ", ".join(f'"{k}"' for k in to_add)
            content = content[:m.start()] + f"keywords: [{old_list}, {new_items}]" + content[m.end():]
            open(fn, "w", encoding="utf-8").write(content)
            applied += 1
            print(f"  ✓ {a['file'][:40]}: +{', '.join(to_add)}")
    return applied


def write_report(results, fixed=0):
    import datetime
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M UTC")
    avg = sum(r["score"] for r in results) / len(results) if results else 0
    critical = [r for r in results if r["score"] < 60]
    warn = [r for r in results if 60 <= r["score"] < 80]
    ok = [r for r in results if r["score"] >= 80]
    lines = [
        "# 🔑 KEYWORD-REPORT (Premium v2)",
        "",
        f"**Stand:** {now} · **Ø-Score:** {avg:.0f}/100 · **Kritisch:** {len(critical)} · **Warnung:** {len(warn)} · **OK:** {len(ok)} · **Geheilt:** {fixed}",
        "",
        "## Kriterien (Google Best Practices 2026)",
        "- Titel (50-60 Zeichen, Keyword vorn, Doppelpunkt-Konvention)",
        "- Description (Keyword vorn, CTR-Vorliebe 120+; Snippet-Fenster 100–155 Zeichen / 985 px aus serp_limits.py)",
        "- Erster Absatz (Keyword im Einstieg – nur gemeldet, nie automatisch ergänzt)",
        "- H2/H3 (mind. eine Überschrift mit Keyword)",
        "- URL-Slug (Keyword im Slug)",
        "- Dichte (0,3-3,0% – nur gemeldet, keine Sätze einfügen)",
        "",
        "| Score | Artikel | Keyword | Issues |",
        "|---|---|---|---|",
    ]
    for r in sorted(results, key=lambda x: x["score"]):
        flag = "✅" if r["score"] >= 80 else ("⚠️" if r["score"] >= 60 else "❌")
        issues = "; ".join(r["issues"][:3]) if r["issues"] else "—"
        lines.append(f"| {flag} {r['score']} | `{r['file']}` | {r.get('main_kw','')} | {issues} |")
    lines += ["", "---", "*Erzeugt von `scripts/keyword_optimizer.py --fix` – Teil der FrankAutoOps-Selbstheilung (Issue #303).*", ""]
    open(REPORT, "w", encoding="utf-8").write("\n".join(lines))


def main():
    as_json = "--json" in sys.argv
    with_ai = "--ai" in sys.argv
    apply = "--apply" in sys.argv
    do_fix = "--fix" in sys.argv
    selftest = "--selftest" in sys.argv
    include_drafts = "--include-drafts" in sys.argv
    # AUFRUF-VERTRAG (14.11.2026, scripts/workflow_aufruf_vertrag.py):
    # content-engine-v2.yml ruft `--fix --new-only`. Das Werkzeug kannte den
    # Schalter nicht; da es `sys.argv` liest statt argparse, wurde er STILL
    # verworfen – der Engine-Lauf heilte damit den GESAMTEN Bestand statt nur
    # die heute erzeugten Artikel. Ein No-Op an genau dieser Stelle schreibt
    # also in fremde, längst veröffentlichte Seiten. `--new-only` grenzt die
    # Heilung jetzt auf Artikel mit dem heutigen Datum im Slug ein (Hausform
    # `JJJJ-MM-TT-…`); der Bericht bleibt vollständig.
    new_only = "--new-only" in sys.argv
    heute = __import__("datetime").date.today().isoformat()

    if selftest:
        errs = _selftest()
        if errs:
            print("🛑 KEYWORD-SELFTEST FEHLGESCHLAGEN:")
            for e in errs:
                print(f"  - {e}")
            return 2
        print("✅ KEYWORD-SELFTEST bestanden (Norm, Stamm-Matching, Titel-Healing, Description, H2, Schablonen-Entfernung).")
        return 0

    if do_fix:
        errs = _selftest()
        if errs:
            print("🛑 SELBSTTEST FEHLGESCHLAGEN – keine Änderung (Sabotage-Schutz).")
            for e in errs:
                print(f"  - {e}")
            return 2

    articles = load_articles(include_drafts=include_drafts)
    results = [check_article(a) for a in articles]
    avg = sum(r["score"] for r in results) / len(results) if results else 0
    critical = [r for r in results if r["score"] < 60]

    suggestions = {}
    if with_ai:
        print("⏳ KI-Keyword-Vorschläge werden generiert (einmalig pro Keyword, gecacht)…")
        for r in results:
            kw = r.get("main_kw")
            if kw:
                suggestions[kw] = ai_suggest(kw)
        generated = sum(1 for v in suggestions.values() if v)
        print(f"   → {generated} Keyword-Vorschläge generiert/geladen")
        if apply:
            print("\n📝 Wende LSI-Keywords auf Artikel an:")
            n = apply_suggestions(results, suggestions)
            print(f"   → {n} Artikel um LSI-Keywords erweitert\n")
            articles = load_articles(include_drafts=include_drafts)
            results = [check_article(a) for a in articles]
            critical = [r for r in results if r["score"] < 60]

    fixed = 0
    if do_fix:
        print(f"\n🔧 KEYWORD-HEALING: {len(articles)} Artikel prüfen, {len(critical)} kritisch, {len([r for r in results if r['score']<80])} unter 80…")
        to_heal = [r for r in results if r["score"] < 100]
        if new_only:
            vorher = len(to_heal)
            to_heal = [r for r in to_heal if str(r.get("file", "")).startswith(heute)]
            print(f"🔒 --new-only: Heilung auf Artikel vom {heute} begrenzt "
                  f"({len(to_heal)} von {vorher} Kandidaten).")
        to_heal_sorted = sorted(to_heal, key=lambda x: x["score"])
        for r in to_heal_sorted:
            path = r.get("path")
            if not path or not os.path.exists(path):
                slug = r["file"][:-3] if r["file"].endswith(".md") else r["file"]
                cand = os.path.join(POSTS_DIR, slug, "index.md")
                if os.path.exists(cand):
                    path = cand
                else:
                    continue
            changed, actions = heal_article_file(path, include_drafts=include_drafts)
            if changed:
                fixed += 1
                print(f"  ✓ {r['file'][:50]} -> {'; '.join(actions[:2])}")
        articles = load_articles(include_drafts=include_drafts)
        results = [check_article(a) for a in articles]
        avg = sum(r["score"] for r in results) / len(results) if results else 0
        critical = [r for r in results if r["score"] < 60]

    write_report(results, fixed)

    if as_json:
        out = {"articles": len(results), "avg_score": round(avg, 1),
               "critical": len(critical), "details": results,
               "suggestions": suggestions, "fixed": fixed}
        print(json.dumps(out, ensure_ascii=False, indent=2))
        sys.exit(1 if critical else 0)

    print(f"\nKeyword-Optimierung: {len(results)} Artikel (Ø-Score: {avg:.0f}/100) · Geheilt: {fixed}\n")
    for r in sorted(results, key=lambda x: x["score"]):
        flag = "✅" if r["score"] >= 80 else ("⚠️" if r["score"] >= 60 else "❌")
        print(f"{flag} {r['score']:>3}/100  {r['title']}  (Dichte: {r['density']}%)")
        for i in r["issues"][:3]:
            print(f"      • {i}")
        kw = r.get("main_kw")
        if kw and suggestions.get(kw):
            print(f"      💡 LSI: {', '.join(suggestions[kw])}")

    print(f"\nErgebnis: {len(critical)} Artikel unter 60 Punkten (kritisch)")
    if fixed:
        print(f"→ {fixed} Artikel geheilt (Report: {REPORT})")
    if critical:
        sys.exit(1)
    print("✅ Alle Artikel keyword-optimiert auf Profi-Niveau")


if __name__ == "__main__":
    sys.exit(main())
