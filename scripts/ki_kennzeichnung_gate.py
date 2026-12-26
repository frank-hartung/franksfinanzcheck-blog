#!/usr/bin/env python3
# ============================================================
#  KI-KENNZEICHNUNGS-GATE – „Mit KI erstellt“ bleibt, wo es hingehört
#
#  Sicherheitsaudit 14.10.2026 (M-17): 17 von 59 live geschalteten
#  Bot-Artikeln trugen `ai_generated: false` – 9 davon durch einen einzigen
#  Commit, der das Feld still umstellte. Das Feld steuert das sichtbare
#  Label „Mit KI erstellt“ (layouts/_partials/ff_pruefzeile.html). Seit dem
#  02.08.2026 verlangt Art. 50 Abs. 4 KI-VO die Kennzeichnung KI-erzeugter
#  Texte zu Angelegenheiten von öffentlichem Interesse, sofern kein Mensch
#  die redaktionelle Verantwortung nach echter Prüfung übernommen hat.
#
#  Regeln (Register: data/ki_kennzeichnung.yaml):
#    K1  Artikel unter `maschinell` haben IMMER ai_generated: true.
#    K2  ai_generated: false nur mit Eintrag unter `menschlich` ODER mit
#        freigegebener `redaktionelle_pruefung` (status: freigegeben) ODER
#        mit `ai_disclosure.text_ai_assisted: true` (dann steht der
#        sichtbare Unterstützungshinweis im Artikel).
#    K3  Fehlt das Feld, gilt es als false (→ K2).
#    K4  `ai_disclosure.cover_ai: true` widerspricht nie
#        `cover.ai_generated: false` – eine Deklaration, zwei Wahrheiten.
#    K5  `ai_disclosure.editorial_review: true` nur mit freigegebener
#        `redaktionelle_pruefung`: Ein Bool belegt keine menschliche
#        Prüfung und ersetzt kein Prüfsiegel.
#    K6  `ai_disclosure.cover_label` wird nur mit deklariertem KI-Cover
#        gesetzt, und `cover_ai: true` braucht ein Cover-Bild.
#
#  Aufruf:
#    python3 scripts/ki_kennzeichnung_gate.py            # Report
#    python3 scripts/ki_kennzeichnung_gate.py --gate     # Exit 1 bei Fund
#    python3 scripts/ki_kennzeichnung_gate.py --fix      # nur belegtes K1 heilen
#    python3 scripts/ki_kennzeichnung_gate.py --selftest
#  Im Deploy läuft --fix; die Heilung committet der Gate-Heilungspfad.
#  Ungeklärte Herkunft ist keine KI-Tatsachenbehauptung: K2 bleibt rot und
#  wird von einem Menschen geklärt, nicht automatisch auf true gesetzt.
# ============================================================
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

try:
    from . import ki_provenienz as kp
except ImportError:  # direkter Aufruf als Skript
    import ki_provenienz as kp

ROOT = Path(__file__).resolve().parent.parent
POSTS = ROOT / "content" / "posts"
REGISTER = ROOT / "data" / "ki_kennzeichnung.yaml"


def register_lesen(pfad: Path = REGISTER) -> dict[str, set[str]]:
    """Derselbe strikte Leser wie die Provenienz-Wache (kein Leer-Fallback)."""
    return kp.register_datei(pfad)


def slug_von(pfad: Path) -> str:
    return pfad.parent.name if pfad.name == "index.md" else pfad.stem


def kopf_von(text: str) -> str:
    if not text.startswith("---"):
        return ""
    ende = text.find("\n---", 3)
    return text[3:ende] if ende > 0 else ""


def ki_wert(kopf: str) -> bool | None:
    m = re.search(r"(?m)^ai_generated:\s*(true|false)\s*$", kopf)
    return None if not m else m.group(1) == "true"


def _block(kopf: str, name: str) -> str:
    m = re.search(rf"(?ms)^{re.escape(name)}:\s*\n(.*?)(?=^\S|\Z)", kopf)
    return m.group(1) if m else ""


def ai_disclosure_werte(kopf: str) -> dict:
    """Autorenseitige Zusatz-Deklaration lesen (fehlend = None)."""
    block = _block(kopf, "ai_disclosure")
    werte: dict = {"cover_ai": None, "cover_label": None,
                   "text_ai_assisted": None, "editorial_review": None}
    for feld in ("cover_ai", "text_ai_assisted", "editorial_review"):
        m = re.search(rf"(?m)^\s+{feld}:\s*(true|false)\s*(?:#.*)?$", block)
        if m:
            werte[feld] = m.group(1) == "true"
    m = re.search(r'(?m)^\s+cover_label:\s*("([^"]*)"|\'([^\']*)\'|(\S+))\s*;?\s*(?:#.*)?$', block)
    return werte if not m else {**werte, "cover_label":
                                 next(g for g in m.groups()[1:] if g is not None)}


def cover_ai_generated_wert(kopf: str) -> bool | None:
    m = re.search(r"(?m)^\s+ai_generated:\s*(true|false)\s*(?:#.*)?$", _block(kopf, "cover"))
    return None if not m else m.group(1) == "true"


def freigegeben(kopf: str) -> bool:
    m = re.search(r"(?ms)^redaktionelle_pruefung:\s*\n(.*?)(?=^\S|\Z)", kopf)
    if not m:
        return False
    st = re.search(r"(?m)^\s+status:\s*[\"']?([A-Za-z]+)", m.group(1))
    return bool(st and st.group(1).lower() in ("freigegeben", "approved"))


def pruefen(posts: Path = POSTS, register: dict | None = None) -> list[tuple[Path, str]]:
    reg = register if register is not None else register_lesen()
    funde = []
    for p in sorted(posts.rglob("*.md")):
        if p.name == "_index.md":
            continue
        text = p.read_text(encoding="utf-8", errors="ignore")
        kopf = kopf_von(text)
        if not kopf:
            continue
        slug = slug_von(p)
        wert = ki_wert(kopf)
        disclosure = ai_disclosure_werte(kopf)
        text_assistiert = disclosure["text_ai_assisted"] is True
        cover_ai = disclosure["cover_ai"] is True
        cover_label = disclosure["cover_label"]
        cover_flag = cover_ai_generated_wert(kopf)
        if slug in reg["maschinell"] and wert is not True:
            funde.append((p, "K1 maschinell erstellt, aber nicht als KI gekennzeichnet"))
        elif wert is not True and not text_assistiert and slug not in reg["menschlich"] \
                and not freigegeben(kopf):
            funde.append((p, "K2 ai_generated: false ohne Register-Eintrag „menschlich“, ohne freigegebene redaktionelle Prüfung und ohne ai_disclosure.text_ai_assisted"))
        if cover_ai and cover_flag is False:
            funde.append((p, "K4 ai_disclosure.cover_ai: true widerspricht cover.ai_generated: false"))
        if disclosure["editorial_review"] is True and not freigegeben(kopf):
            funde.append((p, "K5 ai_disclosure.editorial_review: true ohne freigegebene redaktionelle_pruefung (Bool belegt keine Prüfung)"))
        if cover_label and not cover_ai and cover_flag is not True:
            funde.append((p, "K6 ai_disclosure.cover_label ohne deklariertes KI-Cover (cover_ai/cover.ai_generated)"))
        if cover_ai and not re.search(r"(?m)^\s+image:\s*\S+", _block(kopf, "cover")):
            funde.append((p, "K6 ai_disclosure.cover_ai: true ohne Cover-Bild (cover.image)"))
    return funde


def heilen(pfad: Path) -> bool:
    text = pfad.read_text(encoding="utf-8")
    kopf = kopf_von(text)
    if not kopf:
        return False
    if re.search(r"(?m)^ai_generated:", kopf):
        neu_kopf = re.sub(r"(?m)^ai_generated:.*$", "ai_generated: true", kopf, count=1)
    else:
        neu_kopf = kopf.rstrip("\n") + "\nai_generated: true\n"
    neu = "---" + neu_kopf + text[3 + len(kopf):]
    if neu != text:
        pfad.write_text(neu, encoding="utf-8")
        return True
    return False


def selbsttest() -> int:
    import tempfile
    fehler = []
    with tempfile.TemporaryDirectory() as tmp:
        posts = Path(tmp) / "posts"
        for slug, kopf in {
            "bot-falsch": "ai_generated: false",
            "bot-gut": "ai_generated: true",
            "mensch": "ai_generated: false",
            "ohne-feld": "title: x",
            "geprueft": "ai_generated: false\nredaktionelle_pruefung:\n  status: freigegeben\n  pruefer:\n    name: X",
            "maschine-als-mensch": "ai_generated: false",
            "disclosure-assistiert": "ai_generated: false\nai_disclosure:\n  text_ai_assisted: true",
            "disclosure-korrekt": "ai_generated: true\nredaktionelle_pruefung:\n  status: freigegeben\n  pruefer:\n    name: X\ncover:\n  image: images/covers/x.jpg\n  ai_generated: true\nai_disclosure:\n  cover_ai: true\n  cover_label: \"Symbolbild (KI-generiert)\"\n  text_ai_assisted: false\n  editorial_review: true",
            "disclosure-widerspruch": "ai_generated: true\ncover:\n  image: images/covers/x.jpg\n  ai_generated: false\nai_disclosure:\n  cover_ai: true",
            "disclosure-review": "ai_generated: true\nai_disclosure:\n  editorial_review: true",
            "disclosure-label": "ai_generated: true\ncover:\n  image: images/covers/x.jpg\nai_disclosure:\n  cover_label: \"Symbolbild (KI-generiert)\"",
        }.items():
            (posts / slug).mkdir(parents=True)
            (posts / slug / "index.md").write_text(f"---\ntitle: T\n{kopf}\n---\nText\n", encoding="utf-8")
        reg = {"maschinell": {"bot-falsch", "bot-gut", "maschine-als-mensch"}, "menschlich": {"mensch", "maschine-als-mensch"}}
        funde = {slug_von(p): g for p, g in pruefen(posts, reg)}
        erwartet = {"bot-falsch", "ohne-feld", "maschine-als-mensch",
                    "disclosure-widerspruch", "disclosure-review", "disclosure-label"}
        if set(funde) != erwartet:
            fehler.append(f"Funde {sorted(funde)} statt {sorted(erwartet)}")
        for p, grund in pruefen(posts, reg):
            if grund.startswith("K1 "):
                heilen(p)
        verbleibend = {slug_von(p) for p, _ in pruefen(posts, reg)}
        if verbleibend != {"ohne-feld", "disclosure-widerspruch",
                           "disclosure-review", "disclosure-label"}:
            fehler.append(f"Heilung oder offene Herkunft falsch: {verbleibend}")
        if "ai_generated:" in (posts / "ohne-feld" / "index.md").read_text(encoding="utf-8"):
            fehler.append("ungeklärte Herkunft wurde zur KI-Behauptung")
        if "ai_generated: false" not in (posts / "mensch" / "index.md").read_text(encoding="utf-8"):
            fehler.append("menschlicher Artikel wurde verändert")
    try:
        reg_echt = register_lesen()
        if not reg_echt["maschinell"]:
            fehler.append("Register data/ki_kennzeichnung.yaml ohne maschinelle Einträge")
    except kp.WerkzeugFehler as exc:
        fehler.append(str(exc))
    for f in fehler:
        print(f"❌ {f}")
    if fehler:
        return 2
    print("✅ KI-Kennzeichnungs-Gate-Selbsttest: K1–K6 (inkl. ai_disclosure), Heilung und Register korrekt.")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="KI-Kennzeichnungs-Gate (Audit M-17)")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--gate", action="store_true")
    g.add_argument("--fix", action="store_true")
    g.add_argument("--selftest", action="store_true")
    a = ap.parse_args(argv)
    if a.selftest:
        return selbsttest()
    try:
        reg = register_lesen(REGISTER)
        funde = pruefen(POSTS, reg)
        for p, grund in funde:
            rel = p.relative_to(ROOT)
            # K1 beruht auf einer positiven Register-Angabe. K2 dagegen ist
            # nur ungeklärt: Daraus darf kein Skript eine KI-Herkunft erfinden.
            if a.fix and grund.startswith("K1 ") and heilen(p):
                print(f"::notice title=KI-Kennzeichnung geheilt::{rel}: {grund} → ai_generated: true")
            else:
                print(f"::error title=KI-Kennzeichnung::{rel}: {grund}")
        if not funde:
            print("✅ KI-Kennzeichnung: Registerangaben und Artikel stimmen überein; Herkunft ungeklärter Einträge separat prüfen.")
        if a.gate and funde:
            return 1
        if a.fix:
            return 1 if pruefen(POSTS, reg) else 0
        return 0
    except (kp.WerkzeugFehler, OSError, UnicodeError) as exc:
        print(f"::error title=KI-Kennzeichnung nicht messbar::{exc}")
        kp.werkzeugbefund_melden("ki_kennzeichnung", str(exc))
        return 2


if __name__ == "__main__":
    sys.exit(main())
