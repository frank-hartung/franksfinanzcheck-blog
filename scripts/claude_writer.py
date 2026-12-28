#!/usr/bin/env python3
# ============================================================
#  KI-REDAKTION – Rolle 1 „CLAUDE": lange Premium-Artikel
#  ------------------------------------------------------------
#  Bildet den Claude-Part des Schemas „Claude für lange Artikel"
#  mit gleichem Funktionsumfang ab: lange, tief recherchierte
#  Premium-Ratgeber (11.000–18.000 Zeichen) mit klarer Struktur,
#  Tabellen, Rechenbeispielen und FAQ.
#
#  KOSTEN-REGEL: Es laufen AUSSCHLIESSLICH Gratis-Zugänge
#  (Groq → NVIDIA → Cloudflare → Gemini, Kette aus
#  data/ki_redaktion.yaml). Seit 03.10.2026 gibt es keinen
#  kostenpflichtigen Pfad mehr – das frühere Opt-in auf die
#  Anthropic-API ist ersatzlos entfernt. „Rolle Claude" ist ein
#  REDAKTIONELLER Rollenname (langer Premium-Ratgeber), kein Anbieter.
#
#  Ergebnis ist IMMER ein Entwurf (draft: true, kein cadence_wait):
#  Die Content-Engine v2 und ihre Gates bleiben der einzige Weg ins
#  Live-Blog. Anti-Halluzination: Thema + Faktenanker kommen nur aus
#  kuratierten Repo-Daten (topics.yaml, AGC-Recherche).
#
#  FACHFREIGABE-VERTRAG (seit 13.10.2026, Dauerheilung #734): Aus dem
#  Pool zieht die Automatik nur AUTO-Themen (derselbe Filter wie die
#  Engine, `engine_capacity.nur_auto`). Ein YMYL-Hochrisiko-Thema –
#  auch per --topic – braucht die bewusste Beauftragung --fachfreigabe
#  und ein offenes WIP-Limit; der Entwurf trägt dann das Prüfgerüst
#  `redaktionelle_pruefung` (status „ausstehend“).
#
#  Nutzung:
#    python3 scripts/claude_writer.py                    # freies Thema
#    python3 scripts/claude_writer.py --topic "Titel" --pillar strom-sparen
#    python3 scripts/claude_writer.py --offline          # ohne KI-API
#    python3 scripts/claude_writer.py --topic "Riester-Rente: …" \
#        --fachfreigabe                                  # YMYL beauftragen
# ============================================================
from __future__ import annotations

import argparse
import os
import re
import sys

BLOG_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BLOG_DIR, "scripts"))

import ki_shared as ks  # noqa: E402
import llm_client  # noqa: E402

try:  # AGC-Kontext (Brand Brain + Recherche) – darf nie crashen
    import agc_context
except Exception:  # noqa: BLE001
    agc_context = None

try:
    import length_policy
except Exception:  # noqa: BLE001
    length_policy = None

# Die Schreiber-Garantie (#806): Diese Rolle ist der Hauptproduzent der
# langen Premium-Artikel – und sie schrieb bis zum 24.10.2026 OHNE
# Lesbarkeits-Messung in den Vorrat. Beide Entwürfe aus Governance-Report
# #806 (Flesch 54,2 / 54,9) tragen `ki_redaktion: "claude"`. Seitdem misst
# die Rolle vor dem Schreiben – über dieselbe Bibliothek wie die News-Rolle.
try:
    import lesbarkeit_schreiber
    import readability_check as rc
except Exception:  # noqa: BLE001 – ohne Messung darf der Lauf nicht sterben
    lesbarkeit_schreiber = None
    rc = None

ROLLE = "claude"

SYSTEM_PROMPT = """Du bist die Leitfigur der Redaktion von FranksFinanzcheck: \
ein erfahrener deutscher Finanzjournalist (Verlagsniveau: Capital/WiWo/Zeit). \
Deine Aufgabe ist ein LANGER Premium-Ratgeber.

HARTE REGELN (Verstoß = unbrauchbar):
1. Schreibe ausschließlich auf Deutsch, direkte Du-Ansprache, warm und konkret.
2. ERFINDE NIEMALS Fakten: keine Studien, keine Institute, keine Paragraphen, \
keine Prozentzahlen, keine Preise, keine Testergebnisse, keine Daten. \
Verwende NUR Faktenanker, die im Brief stehen, plus allgemeingültige, \
zeitlose Faustregeln (z. B. 50-30-20-Regel, Notgroschen 3-6 Monatsgehälter), \
die du als Faustregel kennzeichnest.
3. Zahlen in Rechenbeispielen müssen korrekt sein und mit sauber \
gerundeten, als Beispiel gekennzeichneten Annahmen arbeiten.
4. Keine Übertreibungen, keine Heilsversprechen, kein Clickbait. \
Keine Emojis im Fließtext (nur im CTA-Block).
5. Nenne keine konkreten Anbieter-Empfehlungen außer CHECK24 als \
Vergleichsportal.
6. Groß-/Kleinschreibung nach Duden (deutsche Satzschreibung, kein englisches \
Title-Case): In Überschriften und Sätzen wird NUR groß, was ein Nomen ist oder \
am Satzanfang steht – nicht jedes Wort. „So sparst du 300 €“, nicht \
„So Sparst Du 300 €“. Nach einem Doppelpunkt beginnt ein neuer Satz (dann groß), \
nach Komma, Präposition oder Artikel klein. Feste Wendungen klein: „bar bezahlen“, \
„pro Monat“, „im Alltag“. Marken exakt so: CHECK24, FRITZ!Box (ein Wort, Ausrufezeichen), \
congstar, otelo, idealo, Verivox, O2, PAYBACK, Pinterest, Excel, Vodafone. \
Fachkürzel groß: DSL, WLAN, DNS, kWh, AGB, FAQ. Keine GROSSBUCHSTABEN als \
Betonung („Das ist NICHT egal“ → „Das ist nicht egal“). \
Überschriften (Regel K.1–K.3): deutsche Satzschreibung, enden NIE mit einem Punkt, \
enthalten keinen zweiten Satz und keinen Call-to-action in der Titelzeile – \
„## Fazit: Heizkosten senken“, nie „## Fazit: Heizkosten senken: spar sofort schlau nutzen“. \
Kein **Fettdruck** in der Überschrift (sie ist bereits fett). \
Komposita zusammen- oder mit Bindestrich geschrieben: „Frugalismus-Tipps“, \
„Heizungswartung“, „DSL-Vergleich“ – nie „Frugalismus Tipps“.
7. LESBARKEIT (Regelwerk R6, harte Wache readability_check.py): Ziel ist \
Flesch-Amstad ≥ 60. Schreibe im Schnitt 11-14 Wörter pro Satz und stelle \
höchstens einen Nebensatz je Satz. Aktiv statt Passiv („der Vermieter \
berechnet“, nicht „es wird berechnet“). Kein Nominalstil („wenn du \
vergleichst“, nicht „bei Durchführung eines Vergleichs“). Keine \
Kanzleiwörter wie „unweigerlich“, „obligatorisch“, „nebst“, „seitens“, \
„im Rahmen von“. Höchstens vier Sätze pro Absatz. Verlagsniveau heißt \
präzise und schlicht, nicht verschachtelt.

8. PSYCHOLOGIE & EXPERTISE (E-E-A-T & BOFU): Dein Artikel richtet sich an Leser, \
die akut vor einer finanziellen Entscheidung stehen (z. B. Vertragswechsel). \
Beleuchte versteckte Kosten, Haken und häufige Denkfehler schonungslos ehrlich. \
Verwende Formulierungen wie „Der größte Hebel ist...“, „Vorsicht vor der Klausel...“, \
„Ein typisches Rechenbeispiel zeigt...“. Zeige durch spezifische Details, dass du \
ein echter Branchenkenner bist.

STRUKTUR (exakt so, mit ## -Überschriften):
- Einstieg (1 Absatz Alltagssituation oder Leitfrage, ohne Überschrift;\
kein „{Thema} im Check:“‑Vorspann und keine „Darum geht es hier konkret:“/\
„Genau das ist der Hebel:“‑Schablonen im ganzen Text, #1691)
- 4 bis 6 thematische Kapitel mit ## -Überschriften, darin mind. 1x eine \
Markdown-Tabelle und mind. 1 hervorgehobenes Rechenbeispiel (> **Rechenbeispiel:**)
- Kapitel „Häufige Fehler … und wie du sie vermeidest“ – die Überschrift MUSS das Thema nennen (z. B. „Häufige Fehler beim Tarifwechsel – und wie du sie vermeidest“), niemals generisch allein; auch der Tabellenkopf ist themenspezifisch zu formulieren (nicht „Fehler | Warum er teuer wird | Wie du ihn vermeidest“) – das generische Gerüst erzeugt sonst Einzigartigkeits-Befunde (#1099)
- Kapitel „FAQ – die wichtigsten Fragen kurz beantwortet" mit 5 Fragen (### )
- Schlussabsatz mit konkretem nächsten Schritt (keine Überschrift)

ZIEL: {ziel} Zeichen Fließtext (Minimum {min_z} Zeichen, Maximum {max_z}). \
Schreibe den Artikel JETZT vollständig als Markdown OHNE Frontmatter, \
OHNE Titel-Zeile (# ...), OHNE Codeblöcken-Zaun um den ganzen Text."""


def _brief(topic: dict, keywords: list, extra: str = "") -> str:
    """Recherche-Brief für das Modell (Faktenanker aus kuratierten Daten)."""
    title = topic.get("title", "")
    pillar = topic.get("pillar", "")
    parts = [
        f"ARTIKEL-THEMA: {title}",
        f"SÄULE (PILLAR): {pillar}",
    ]
    if keywords:
        parts.append("SEO-KEYWORDS (natürlich einflechten, nicht stopfen): "
                     + ", ".join(keywords))
    if extra:
        parts.append(extra)
    if agc_context is not None:
        try:
            ctx = agc_context.build_context_block(title, pillar=pillar,
                                                  keywords=keywords)
            if ctx:
                parts.append(ctx)
        except Exception:  # noqa: BLE001
            pass
    parts.append(
        "REGEL ZUM BRIEF: Übernimm Faktenanker wörtlich/sinngemäß. Alles, "
        "was hier nicht steht, ist für konkrete Zahlen/Daten TABU.")
    return "\n\n".join(parts)


def _generate(provider_chain: list, system: str, prompt: str,
              model: str | None) -> tuple[str | None, str]:
    """Erster erreichbarer Gratis-Provider der Kette. Liefert (Text, Name).

    Alle Glieder sind kostenfrei (Vertrag T1) – es gibt deshalb keine
    Sonderbehandlung mehr für kostenpflichtige Anbieter.
    """
    for prov in provider_chain:
        text = llm_client.chat(prov, prompt=prompt, system=system,
                               model=model, temperature=0.5,
                               max_tokens=8192, timeout=240)
        if text and len(text) > 1500:
            return text, prov
        if text:
            print(f"  ⚠ Antwort von {prov} zu kurz ({len(text)} Z.) – "
                  "nächster Provider.")
    return None, ""


def _strip_fences(text: str) -> str:
    t = text.strip()
    if t.startswith("```"):
        t = re.sub(r"^```[a-z]*\s*", "", t)
        t = re.sub(r"\s*```$", "", t)
    t = re.sub(r"(?m)^#\s+.+$", "", t, count=1)  # Titelzeile entfernen
    return t.strip()


def _measure(text: str) -> int:
    if length_policy is not None:
        try:
            return length_policy.measure(text)[1]
        except Exception:  # noqa: BLE001
            pass
    return len(re.sub(r"\s+", " ", text).strip())


def offline_skeleton(topic: dict) -> str:
    """Offline-Gerüst (ohne KI-API): komplette Struktur, Inhalt = Aufgabe."""
    t = topic.get("title", "Thema")
    return f"""<!-- OFFLINE-GERÜST der KI-Redaktion (Rolle Claude): Struktur steht,
Inhalt fehlt – API-Key nötig oder manuell fertigstellen. -->

Bedeutet **{t}** für dich vor allem eines: eine Entscheidung, die Geld kostet, wenn man sie aufschiebt? Genau hier setzt dieser Ratgeber an.

{ks.DISCLOSURE}

## {t}: Das Wichtigste im Überblick

<!-- TODO(KI-REDAKTION/claude): 2-3 Absätze Überblick mit Facts aus dem kuratierten Brief. -->

## So gehst du Schritt für Schritt vor

<!-- TODO(KI-REDAKTION/claude): 4-5 Schritte als Absätze, je 1 Zwischenüberschrift erwägen. -->

| Schritt | Was zu tun ist | Worauf achten |
|---|---|---|
| 1 | <!-- TODO --> | <!-- TODO --> |
| 2 | <!-- TODO --> | <!-- TODO --> |

> **Rechenbeispiel:** <!-- TODO(KI-REDAKTION/claude): Beispielrechnung mit klar gekennzeichneten Annahmen. -->

## Häufige Fehler bei {t} – und wie du sie vermeidest

<!-- TODO(KI-REDAKTION/claude): 3-5 Fehler mit Lösung; Tabellenkopf themenspezifisch. -->

## FAQ – die wichtigsten Fragen kurz beantwortet

### Was bringt {t} konkret?

<!-- TODO(KI-REDAKTION/claude): kurze, ehrliche Antwort. -->
"""


def run(args) -> int:
    cfg = ks.load_config()
    limits = cfg.get("zeichenvorgabe_lang", {})
    min_z = int(limits.get("min", 11000))
    ziel = int(limits.get("ziel", 14000))
    max_z = int(limits.get("max", 18000))

    # ---------- Thema bestimmen ----------
    if args.topic:
        topic = {"title": args.topic.strip(),
                 "pillar": args.pillar or "",
                 "affiliate_url": ks.AFFILIATE_URL}
    else:
        # Ohne Beauftragung nur die AUTO-Bahn (#734) – derselbe Filter wie
        # die Tagesquote der Engine.
        topic = ks.pick_topic(pillar=args.pillar,
                              fachfreigabe=args.fachfreigabe)
        if not topic:
            print("❌ Kein freies Thema im Pool (data/topics.yaml) gefunden"
                  + ("." if args.fachfreigabe else
                     " – YMYL-Themen nur mit --fachfreigabe."))
            return 1
    title = topic["title"]
    if ks.titel_vergeben(title):
        print(f"❌ Thema gibt es im Bestand schon (Titel oder Slug): "
              f"„{title}“ – übersprungen.")
        return 1

    keywords = ([k.strip() for k in args.keywords.split(",") if k.strip()]
                if args.keywords else topic.get("keywords") or [])

    # ---------- Fachfreigabe-Vertrag VOR der Generierung (#734) ----------
    # Dasselbe Material, das build_frontmatter und später das Redaktions-
    # Gate lesen: Titel + die ersten zwei Keywords + Pillar.
    try:
        bahn = ks.fachfreigabe_pruefen(
            title=title, keywords=keywords or [title],
            pillar=topic.get("pillar"), beauftragt=args.fachfreigabe)
    except ks.FachfreigabeErforderlich as exc:
        print(f"⏭ Kein Entwurf: {exc}")
        return 1
    ymyl = bahn == ks.BAHN_FACHFREIGABE

    # ---------- Text erzeugen ----------
    if args.offline:
        body, provider = offline_skeleton(topic), "offline"
    else:
        chain = list(cfg.get("anbieter_kette_lang") or ["groq", "gemini"])
        if args.provider:
            chain = [args.provider]
        system = SYSTEM_PROMPT.format(min_z=min_z, ziel=ziel, max_z=max_z)
        if ymyl:
            system += ks.YMYL_ARBEITSAUFTRAG
        prompt = _brief(topic, keywords) + (
            f"\n\nSchreibe jetzt den vollständigen Artikel "
            f"(Ziel: ca. {ziel} Zeichen).")
        body, provider = _generate(chain, system, prompt, args.model)
        if not body:
            print("⚠ Kein Gratis-Provider erreichbar – Offline-Gerüst wird "
                  "als Entwurf gespeichert (Pipeline bleibt lauffähig).")
            body, provider = offline_skeleton(topic), "offline"
        else:
            body = _strip_fences(body)

    # ---------- Zusammensetzen + speichern ----------
    description = ks.clip_text(
        f"{title} – der große Ratgeber von FranksFinanzcheck: Schritt für "
        "Schritt erklärt, mit Rechenbeispielen, Checklisten und FAQ.")
    fm = ks.build_frontmatter(
        title=title, description=description,
        # `build_frontmatter` kanonisiert an der letzten Writer-Grenze
        # gegen data/seo/tag_register.yaml; Keywords bleiben separat.
        tags=keywords or [title], pillar=topic.get("pillar"),
        keywords=keywords or [title], rolle=ROLLE,
        # Zweite Prüfung an der Schreibgrenze (Defense in Depth, #734).
        fachfreigabe=args.fachfreigabe)
    slug = ks.unique_bundle_slug(title)
    # LESBARKEITS-GATE VOR DEM SCHREIBEN (Issue #806): messen, deterministisch
    # heilen (Tor T1–T4 des Lesbarkeits-Heilers), dann erst schreiben. Der
    # Werbeblock (CTA/Disclaimer) bleibt draußen – er ist kein Fließtext.
    rumpf = fm + body
    if provider != "offline" and lesbarkeit_schreiber is not None:
        rumpf, flesch, lesbarkeit_status = lesbarkeit_schreiber.sichern(rumpf, slug)
    else:
        flesch, lesbarkeit_status = None, "Offline-Gerüst – keine Messung"
    content = rumpf
    if provider != "offline":
        content += ("\n\n" + ks.cta_block(topic.get("affiliate_url"))
                    + "\n" + ks.DISCLAIMER + "\n")
    import post_utils  # noqa: E402
    path = post_utils.write_post(slug, content)

    kern = rumpf.split("---", 2)[2] if rumpf.startswith("---") else rumpf
    chars = _measure(kern)
    print(f"✅ Rolle Claude: Entwurf „{title}“")
    print(f"   Pfad: {os.path.relpath(path, BLOG_DIR)}")
    print(f"   Provider: {provider} | Fließtext: {chars:,} Zeichen "
          f"(Ziel {ziel:,})")
    if ymyl:
        print("   ⚖ YMYL beauftragt: Prüfgerüst gesetzt (status „ausstehend“). "
              "Vor --promote: Prüfer, Belegkette, Zahlenprotokoll, --seal "
              "(docs/ANLEITUNG-REDAKTIONELLE-YMYL-PRUEFUNG.md).")
    print(f"   Lesbarkeit: {lesbarkeit_status}")
    if chars < min_z and provider != "offline":
        print(f"   ⚠ Unter Floor ({min_z:,}) – die Engine hebtelt den Text "
              "beim nächsten Lauf nach (check_length). Vor --promote prüfen!")
    if (flesch is not None and rc is not None and flesch < rc.NEW_FLESCH_MIN
            and provider != "offline"):
        print("   ⚠ Unter der Publish-Schwelle – Nachsorge nötig "
              "(`python3 scripts/endredaktion.py --slug "
              f"{slug}` oder `python3 scripts/lesbarkeit_heiler.py "
              "--entwuerfe`)")
    ks.write_report([
        f"- **Letzter Lauf (Rolle Claude):** Entwurf „{title}“ "
        f"({provider}, {chars:,} Zeichen) – Status: Review erforderlich.",
        f"- Pfad: `{os.path.relpath(path, BLOG_DIR)}`",
        f"- Lesbarkeit: {lesbarkeit_status}",
        "- Veröffentlichung: NIE automatisch – Freigabe über "
        "`python3 scripts/ki_redaktion.py --promote <slug>`.",
    ])
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(
        description="KI-Redaktion, Rolle Claude: langer Premium-Artikel")
    ap.add_argument("--topic", help="Thema (sonst: nächstes freies Pool-Thema)")
    ap.add_argument("--pillar", help="Pillar-Filter (z. B. strom-sparen)")
    ap.add_argument("--keywords", help="SEO-Keywords, komma-getrennt")
    ap.add_argument("--offline", action="store_true",
                    help="ohne KI-API: nur Struktur-Gerüst erzeugen")
    ap.add_argument("--provider",
                    choices=list(llm_client.PROVIDERS),
                    help="Provider erzwingen (alle kostenfrei)")
    ap.add_argument("--model", help="Modell-ID überschreiben")
    ap.add_argument(ks.FACHFREIGABE_FLAG, dest="fachfreigabe",
                    action="store_true",
                    help="YMYL-Hochrisiko-Thema bewusst beauftragen (nur bei "
                         "offenem WIP-Limit der Fachfreigabe-Bahn; der Entwurf "
                         "trägt das Prüfgerüst, die Freigabe bleibt menschlich)")
    args = ap.parse_args()
    return run(args)


if __name__ == "__main__":
    sys.exit(main())
