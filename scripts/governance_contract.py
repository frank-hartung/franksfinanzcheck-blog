#!/usr/bin/env python3
"""
GOVERNANCE-KONTRAKT – die Checks, damit #206 nie wiederkehrt.

Ein Governance-Report, der jede Woche dasselbe „Problem" meldet, das keines ist,
ist kein Messinstrument, sondern Lärm. Und Lärm ist im Betrieb teurer als der
Fehler selbst: echte rote Befunde gehen in der Gewohnheit unter (Alarm-Müdigkeit).
Deshalb werden die Regeln, die den Dauer-Alarm erzeugt haben, jetzt als
**materieller Vertrag** im Repo gespeichert und vor jedem Merge geprüft.

Geprüft werden ausschließlich Im-Repo-Artefakte (Workflows, Reports, Manifeste) –
ohne Netzwerk, ohne API, determinisch. Läuft lokal, im Premium-Governance-Lauf
(Preflight) und im Qualitäts-Gate (bei jedem Push/PR auf main).

  C1  Reihenfolge       – Scorecard (Sicht) MUSS nach den Messschritten laufen
  C2  Bau-Grundlage     – Hugo-Build darf kein `|| true` schlucken; Scheingrün
                          ohne gemessenen Build ist verboten
  C3  Messkette komplett– jeder Gate-Schritt wird aus dem Workflow gefüttert
  C4  Issue-Policy       – kein Issue ohne Gate-Entscheidung, kein Duplikat
                          (update statt create), schließen bei Grün
  C5  Nachweis-Provenienz– `--record-success` nur mit `--proof-by`, nie im
                          Governance-Lauf selbst (kein Selbst-Waschen), nur für
                          registrierte Secrets
  C6  Selbsttests grün   – alle Governance-Wachen haben `--selftest` und bestehen
  C7  Datenkonsistenz    – Manifest ↔ Report ↔ Scorecard müssen dieselbe Ampel
                          zeigen (oder die Scorecard kennzeichnet STALE/nicht
                          gemessen ausdrücklich)
  C8  Commit-Hygiene     – `git add` im Workflow darf nur versionierbare Pfade
                          nennen (Sonst: harter Abbruch, vgl. #205)
  C9  Secret-Leak-Schutz – Report-Dateien dürfen kein Token-Material enthalten
  C10 Token-Broker      – jedes Pinterest-Skript holt seinen Token beim zentralen
                          Broker; kein Skript baut sich eine eigene Reihenfolge
                          (sonst prüft die Wache einen anderen Token als der Bot
                          benutzt – Kernbefund #206)
  C11 Token-Lebenszyklus– es gibt einen täglichen Erneuerungslauf, der den
                          rotierten Refresh-Token sichert und sich selbst heilt
                          (ein 30-Tage-Secret von Hand ist kein Betrieb)
  C13 Nachweis-Echtheit – ein Pinterest-Nachweis läuft immer mit Live-Probe
                          (`--verify`), nur die Token-Wache rotiert proaktiv
                          (PINTEREST_TOKEN_WACHE=1), und die Autorisierung
                          fordert die echten v5-Scopes (#219)
  C12 Label-Garantie    – jeder Workflow, der ein Issue mit Label erzeugt, legt
                          das Label vorher an; sonst scheitert der Melder am
                          Melden (Ursache des roten Laufs in #209)
  C14 Alarm-Routing     – jeder Befund hat einen Besitzer (Maschine/Mensch),
                          einen Kanal und einen Schließpfad. Menschliche Befunde
                          dürfen kein Automations-Ticket öffnen oder offen halten
                          (sonst Dauer-Alarm ohne Ausweg, #272)
  C15 Beweis-Trockenlauf – ein Prüf-Aufruf heilt nicht: Nacktheiler brauchen
                     einen trockenen `--selftest`, Kettenleiter dürfen `--fix`
                     im Selbsttest nicht weitergeben
  C16 Wache-Herzschlag  – ein Lebenszeichen ist kein Befund: die Affiliate-
                     Integritäts-Wache erneuert ihren Zeitstempel bei jedem Lauf
                     (Beweis im Gate-Selbsttest), ihre Frische wird per Herzschlag
                     ODER fehlerfreiem Lauf belegt, und der Lebenszeichen-Pfad ist
                     deploy-irrelevant (#281)
  C17 Pinterest-Duplikate – pin_title/pin_description sind über alle Artikel
                     einzigartig; der Duplicate-Guard läuft in Watchdog und
                     Content-Engine (#305)
  C19 Release-Scorecard – die SSOT der Produktionswahrheit: jede harte
                     Publish-Gate-Familie ist als blockierend deklariert,
                     die Engine misst über die Publish-Gate-Collectoren
                     (keine zweite Messregel) und siegelt die geprüfte
                     Version (Befund 10, 03.10.2026)
  C45 Frischhalte-Deckung – die Kadenz der Faktenfrische deckt den Bestand:
                     Bedarf (Σ 1/Intervall, gelesen aus der EINEN Regel
                     `faktenfrische.faelligkeit`) gegen Angebot (Budget ×
                     echter cron der Workflow-Datei). Am 29.10.2026 standen
                     2,58 Prüfungen/Tag gegen 0,86 (33 % Deckung): Die
                     Release-Scorecard war deshalb jeden Tag rot, und Ticket
                     #912 war nicht schließbar. Reicht die Kapazität nicht,
                     wird der BAU rot, bevor der Bestand rot wird (#912)
  C46 Fachbefund-Schließweg – jeder offene Fachbefund ist entscheidbar:
                     Befund und Entscheidung hängen am TEXT (ohne Quellen),
                     nicht an der Prüffassung – sonst macht die eigene
                     Quellenpflege oder die Heilung des Textes den Befund
                     unschließbar (21 von 57 am 03.11.2026). Zwischenraum
                     außerhalb von Zaun-Code ist ebenfalls keine Aussage:
                     Typografie-Heilung (fix_spaces/fix_linebreaks) öffnet
                     keine Entscheidung, eine geänderte Silbe/Ziffer schon
                     (Projektion `betrieb-v4`, 17.11.2026). Entscheidung per
                     Befehl mit Person und Begründung, Arbeitsliste
                     BEFUND-AKTE.md mit Frist, und ein Scorecard-Ticket, das
                     die Kadenz nur nennt, wenn F1 wirklich blockiert (#912)
  C18 Pflicht-Check     – der Anzeigename des PR-Gates (`Integritäts-Siegel`) ist
                     der Vertrag mit dem Branch-Schutz: Konstante = Workflow =
                     Ruleset. Kein `paths`-Filter, kein `if:` am Job, kein
                     `continue-on-error` am Gate-Schritt, nur Leserechte – und die
                     Live-Wache `pflichtcheck_guard.py` prüft im Gate selbst, ob
                     der Branch-Schutz den Check wirklich verlangt (19.09.2026).
                     Ist der Vertrag nachweislich NICHT erfüllbar (Regeländerung
                     bleibt Admin-Aufgabe), darf er weder verschwiegen noch zum
                     Dauer-Alarm werden: `PFLICHT_CHECK_DAUERZUSTAND` legt ihn als
                     festgestellten, befristeten Zustand ab – die Wache meldet ihn
                     als BEKANNT statt als Vorfall, jeder andere Befund bleibt rot
                     (20.09.2026)
  C34 Blustradius       – ein blockierender Befund an EINEM Kandidaten darf die
                     öffentliche Auslieferung nicht insgesamt einfrieren: vor dem
                     harten End-Gate isoliert eine Wache den Kandidaten (hold mit
                     Grund, nie park, nie Inhaltsumschrift), füllt die Quote und
                     misst über dieselbe Scorecard-Engine erneut. Werkzeugfehler
                     werden nicht isoliert (C33), der Exit-Code wird durchgereicht
                     (kein `|| true`), und die Redundanz-Messung erkennt
                     Haus-Templates aus ihrer SSOT statt aus einer Whitelist
                     (Bot-Watchdog #676, 09.10.2026)

Exit-Codes: 0 = Vertrag erfüllt · 1 = Verletzung(en) · 2 = Selbsttest/Fehler

Nutzung:
  python3 scripts/governance_contract.py            # prüfen
  python3 scripts/governance_contract.py --md docs/GOVERNANCE-KONTRAKT.md
  python3 scripts/governance_contract.py --quick    # ohne Selbsttest-Läufe (schnell)
  python3 scripts/governance_contract.py --python .venv/bin/python   # lokale Abweichung
  python3 scripts/governance_contract.py --selftest
"""
import datetime
import glob
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

BLOG_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BLOG_DIR, "scripts"))

from url_host import ruft_host_an  # noqa: E402  (Host-Wahrheit statt Teilstring)

GOV_WORKFLOW = os.path.join(BLOG_DIR, ".github", "workflows", "premium-governance.yml")
WORKFLOWS_DIR = os.path.join(BLOG_DIR, ".github", "workflows")
# Mindestmenge der Wachen, die der Vertrag prüft (C6: jede mit `--selftest`).
# schema_seo_gate.py + generate_pwa_icons.py sind der 11.09.2026 dazugekommen:
# das doppelte `| jsonify` in schema_article.html hatte die Article-Schema aller
# Live-Artikel unbrauchbar gemacht, und die Site registrierte einen Service
# Worker ohne Manifest. Beide Fehler waren im Build unsichtbar – jede Korrektur
# ohne Wache hier wäre eine Leihgabe.
GUARDS = [# ReDoS-Rückfallsperre (26.10.2026, Code-Scanning-Alert Nr. 87):
          # `py/redos` trägt security-severity 7.5. Der eigene Detektor hält
          # die historische Newline-Pumpe unabhängig vom SARIF-Upload fest.
          # Eine Wache, die niemand verlangt, führt irgendwann niemand aus –
          # deshalb steht ihr Selbsttest im vertraglichen Minimum (C6).
          "redos_guard.py",
          # Pillow-Härtung und ihre Wache (26.12.2026, Code-Scanning-Alert
          # Nr. 89): `ImageMath` teilt auf Modus-I-Bildern in C; `INT32_MIN
          # / -1` löst eine Hardware-Ausnahme aus, die den Prozess samt
          # Core-Dump tötet. Der Upstream-Fix liegt nur auf Pillows `main`,
          # 13.0.0 ist die neueste Freigabe – es gibt keinen Pin zum
          # Ausweichen. Die Härtung repariert die Semantik im Prozess, die
          # Wache prüft Härtung, Pin, Vertrag und Eichprobe. Wer sie
          # abschaltet, nimmt dem Bildpfad seinen einzigen Schutz; deshalb
          # gehören beide Selbsttests ins vertragliche Minimum (C6).
          "pillow_haertung.py",
          "pillow_wache.py",
          # Lauffähigkeit der Pillow-Fassung (27.12.2026, Deploy-Stillstand
          # seit 26.12. 18:09): Das Patchwerk-Wheel 13.0.1 war auf einem
          # Rechner mit `libraqm-dev` gebaut worden und band damit eine
          # Shared Library dynamisch, die kein Laufzeit-Job hat. Der Fehler
          # kam erst beim Import – im Deploy an Schritt 36, nach zwanzig
          # Minuten, als Traceback ohne `::error::`-Zeile, also als
          # „exit code 1", was hier die Signatur für „Inhaltsbefund" ist.
          # `pillow_wache.py` fragt „ist die Fassung sicher?", diese Wache
          # fragt „läuft die Fassung hier?" – zwei Fragen, zwei Antworten.
          # Ihr Selbsttest gehört ins vertragliche Minimum (C6), sonst
          # meldet sie irgendwann niemand mehr.
          "pillow_lauffaehigkeit.py",
          # GitHub-Environment-Gate (WF-E813/#815, 29.10.2026): Ein vorhandenes
          # `environment:` ist kein Schutz, wenn GitHub es ohne Reviewer und
          # Branch-Policy automatisch angelegt hat. Dieser read-only-Prüfer
          # sperrt Worker-Secrets, bis Reviewer, ausschließlich `main` und
          # deaktivierter Admin-Bypass live belegt sind; sein Selbsttest gehört
          # zum vertraglichen Minimum.
          "worker_environment_guard.py",
          # Themen-Portfolio der Fremd-Skills (01.11.2026, P1–P7): Es
          # entscheidet, welches Skill Dauerlast zahlen darf, und wird damit zu
          # einer Wache mit Folgen. Sein Selbsttest gehört deshalb ins
          # vertragliche Minimum (C6) – ein Vertrag ohne Lauf ist Prosa.
          "skills_portfolio.py",
          # Der Einrichtungsweg zur Produktionsfreigabe (WF-829B / #922,
          # 30.10.2026): Das Gate konnte die fehlende Freigabe nur MELDEN,
          # nichts im Repository konnte sie herstellen – und eine GitHub-API
          # nimmt nicht einmal alle drei Felder an. Dieses Werkzeug setzt,
          # was setzbar ist, und beziffert den Rest. Sein Selbsttest gehört
          # zum vertraglichen Minimum, sonst verkommt das Gate zur Dauer-
          # Meldung ohne Schließpfad.
          "worker_environment_einrichten.py",
          # Wartende Deploy-Freigaben (WF-829B / #922, 01.11.2026): Seit das
          # Environment einen Required Reviewer trägt, ist jeder Worker-Deploy
          # zweistufig — und ein Lauf, der auf Freigabe wartet, wird nicht rot,
          # meldet nichts und blockiert still den Concurrency-Slot. Diese Wache
          # macht genau diesen Zustand sichtbar; ihr Selbsttest gehört ins
          # vertragliche Minimum (C6), sonst meldet sie irgendwann niemand mehr.
          "worker_freigabe_wache.py",
          # Entity-/Marken-Wache (25.10.2026, SERP-Live-Pruefung Abschnitt 3):
          # Google ordnete die Markensuche dem Kreditvergleich FINANZCHECK.de
          # zu, waehrend der siteweite Person-Knoten nur Pinterest als sameAs
          # fuehrte und die Profile nirgends sichtbar verlinkt waren. Diese
          # Wache haelt den einen wortgleichen Identitaetssatz plus die
          # Abgrenzung (data/entity.yaml) auf Startseite, Schema, /ueber/,
          # /impressum/, /presse/ und llms.txt fest und sperrt erfundene
          # Profil-URLs (LinkedIn/Xing erst mit echtem Profil). Eine Wache,
          # die niemand verlangt, fuehrt irgendwann niemand aus (C6).
          "entity_marken_gate.py",
          # Deckungsrechnung der Faktenfrische (29.10.2026, #912): Sie ist
          # die einzige Stelle, die Bedarf (Σ 1/Intervall aus
          # `faktenfrische.faelligkeit`) und Angebot (Budget × echter cron)
          # gegeneinander rechnet. Der Bestand brauchte 2,58 Prüfungen je
          # Tag, der Takt lieferte 0,86 – darum war die Release-Scorecard
          # jeden Tag rot. Eine Wache, die niemand verlangt, führt
          # irgendwann niemand aus (C6).
          "faktenfrische_kapazitaet.py",
          "faktenfrische_befund_ledger.py",
          # Schließweg der offenen Fachbefunde (03.11.2026, #912): Die
          # Kadenz war geheilt, die Scorecard blieb rot – F4 blockierte
          # zehn Artikel, und die Befunde waren an eine Fassung gebunden,
          # die es nach der Heilung nicht mehr gab. Ohne diesen Schließweg
          # ist jeder Alarm ein Dauerläufer (C14). Beide Wachen gehören
          # ins vertragliche Minimum, sonst führt sie irgendwann niemand
          # aus (C6).
          "faktenfrische_befund_akte.py",
          "scorecard_ticket.py",
          # Deckungs-Ticket (06.11.2026, #1039): Seit die Wache den
          # Spitzentag mitmisst, kann sie am Bündeltag rot sein. Der
          # rote Job war bis hierher ein Dauer-Alarm ohne Auftrag und
          # ohne Schließpfad – jetzt führt genau EIN Ticket
          # (Label `faktenfrische-deckung`), aktualisiert statt
          # dupliziert, geschlossen sobald die Messung grün ist. Der
          # Selbsttest friert Urteil, Text und Schließpfad ein (C6/C14) –
          # eine Wache, die niemand verlangt, führt irgendwann niemand
          # aus.
          "faktenfrische_deckung_ticket.py",
          # Themennachschub-Wache (25.10.2026, WF-D4E0 / #821): Sie ist die
          # einzige Stelle, die den Vorlauf der AUTO-Bahn in Produktionstagen
          # meldet. Zwischen dem 19.10. und dem 25.10. fiel der Reserve-Vorrat
          # von 6 auf 1, weil die AUTO-Bahn kein freies Thema mehr hatte –
          # gemerkt hat es erst der rote End-Gate, jede Nacht, drei Wochen
          # lang. Eine Wache, die niemand verlangt, führt irgendwann niemand
          # aus; ihr Selbsttest friert Urteil, Bahn-Trennung und
          # Env-Klemmung ein (C6).
          "themen_nachschub_waechter.py",
          # Kostensperre (03.10.2026): Schreibschutz vor den zwei
          # Geldflaechen ausserhalb der Textkette. Gehoert ins
          # Regelwerk, weil eine Wache, die niemand verlangt,
          # irgendwann niemand mehr ausfuehrt.
          "kostensperre.py",
          # Hugo-Build-Vertrag (03.10.2026): Ohne diese Wache broeckelt die
          # gemeinsame Fehlerausgabe zurueck in `> /dev/null`, `|| true` und
          # `--quiet` – genau die Lage, die am 02.10.2026 Stunden kostete.
          "hugo_build_vertrag.py",
          "editorial_scorecard.py", "cwv_guard.py", "secrets_age_guard.py",
          "decay_radar.py", "governance_gate.py", "readability_check.py",
          # Bewegungs-Wache (01.11.2026, Audit nach Aufnahme des Skills
          # `emil-design-eng`): DESIGN.md §6 nannte zwei Uebergangsdauern,
          # ausgeliefert wurden zehn – geprueft wurde die Skala nur in
          # `assets/css/varianten/`, also an Dateien, die die Basis nie
          # beruehrt. Gemessen: 41 Dauern ausserhalb der Skala, 38 Lifts
          # ohne Druck-Feedback. Nach der Heilung (Skala in §6.1 + Regelwerk)
          # steht die Wache hier, damit die Skala nicht wieder unbemerkt
          # waechst: eine Wache, die niemand verlangt, fuehrt irgendwann
          # niemand aus (C6).
          "bewegungs_wache.py",
          # Lesbarkeits-Heiler (07.10.2026, WACHE-609): Er ist der Heiler
          # der zweiten Haelfte des Lesbarkeits-Tors (Flesch >= 60 als
          # Publish-Kriterium, #585) und beweist seine Wirkung als
          # Maschinenvertrag (`--wirkungsprobe`). Eine Wache, die niemand
          # verlangt, fuehrt irgendwann niemand aus - deshalb steht sein
          # Selbsttest hier im vertraglichen Minimum (C6).
          "lesbarkeit_heiler.py",
          # Schreiber-Garantie (24.10.2026, #806): Der Lesbarkeits-Heiler heilt
          # den Vorrat, aber die NEUEN Entwuerfe kamen ungemessen in die
          # Ablage (Rolle „Claude“: Flesch 54,2 / 54,9). Diese Wache ist die
          # Hausgarantie fuer ALLE Schreiberbahnen und steht deshalb im
          # vertraglichen Minimum (C6) – ein Selbsttest, den niemand laesst,
          # ist keine Wache.
          "lesbarkeit_schreiber.py",
          # Grammatik-Wache (30.10.2026, Frank-Auftrag „Rechtschreib- und
          # Grammatikprüfung dauerhaft auf Highend-Niveau einer Profi-Agentur
          # nachschärfen“): LT1–LT4 prüfen Wendungen, keine Morphologie. Der
          # Artikel 2026-10-24-etf-sparplan-... stand mit „Dein Schritt-für-
          # Schritt-Anleitung“ in Titel, H1, Cover und Pinterest – und alle
          # Wachen meldeten 0 Funde. LT5/LT6 prüfen Kongruenz und
          # Präpositions-Kasus gegen data/genus_lexikon.txt (Beweis statt
          # Raten: Auto-Fix nur bei genau einem zulässigen Ziel, Titel nur mit
          # --fix-titel wegen Cover-Marken-Lock). Weil grammar_check.py ueber
          # sechs Wege laeuft (Engine, Hemingway, Deploy, Endredaktion,
          # Health, Reserve), steht sein Selbsttest hier im vertraglichen
          # Minimum (C6) – ein Selbsttest, den niemand laesst, ist keine Wache.
          "grammar_check.py",
          # Politur-Heiler (07.10.2026, BOT-WATCHDOG #614): Er heilt die
          # Maschinen-Reste, fuer die es bis dahin KEINEN Heiler gab (R7-Intro-
          # Formel, R11/R13 Zahlen-Datums-Ruinen, R14-Marker, R15-PHrasen-Doppel,
          # R16-Prompt-Echo) - genau die Funde, die das Zertifikat als „manuell
          # reparieren" auswies und die das Tor T2 des Lesbarkeits-Heilers
          # deshalb JEDE KI-Heilung verwerfen liessen. Er laeuft in der Kette
          # VOR dem Lesbarkeits-Heiler und beweist seine Wirkung als
          # Maschinenvertrag (`--wirkungsprobe`, Governance C25). Eine Wache,
          # die niemand verlangt, fuehrt irgendwann niemand aus - deshalb steht
          # sein Selbsttest hier im vertraglichen Minimum (C6).
          "politur_heiler.py",
          # Politur-Ruinen-Heiler (07.10.2026, WF-D4E0/#612, aus main): das
          # schmale, deterministische Werkzeug fuer R11/R13/R14. Beide Heiler
          # sind Absicht: der schmale heilt seine drei Klassen ohne KI-Zutun,
          # der breite deckt die uebrige Familie (R7/R15/R16) und wirkt als
          # Auffangnetz. Beide mit Wirkungsprobe (C25) und Selbsttest (C6).
          "politur_ruine_heiler.py",
          # Search-Console-Artefakte (24.10.2026, Blockade von #853): Seit dem
          # 21.10. lag in `main` eine aus zwei Läufen zusammengesetzte
          # `data/gsc/meta.json` – gültig war sie nie mehr, und der
          # Artefakt-Wächter im Integritäts-Siegel stand für JEDEN Pull-Request
          # auf Rot. Diese Wache prüft Bedeutung statt nur Syntax (Schema,
          # Eindeutigkeit, Kopf gegen Tagesledger) und heilt ausschließlich mit
          # belegbarem Git-Stand. Sie steht hier, weil eine Wache, die niemand
          # verlangt, irgendwann niemand mehr ausführt (C6).
          "gsc_artefakte_guard.py",
          # Satz-Heiler (07.10.2026, BOT-WATCHDOG #614): Der Lesbarkeits-
          # Heiler kann die Schwelle (< 60) mit Stufe A nicht erreichen und
          # mit Stufe B (Ganztext) nicht schreiben - die Klasse war damit
          # unheilbar gebaut, und genau sie hielt den Reserve-Vorrat bei 2/6.
          # Der Satz-Heiler gibt der KI nur Sätze ohne Zahlen/Markup und
          # laesst das Ganztext-Tor T1-T4 unveraendert entscheiden; seine
          # Wirkung ist Maschinenvertrag (`--wirkungsprobe`, C25). Damit gilt
          # auch fuer ihn: eine Wache, die niemand verlangt, fuehrt irgendwann
          # niemand aus - Selbsttest ins vertragliche Minimum (C6).
          "satz_heiler.py",
          # Publikations-Vertrag (07.10.2026, WF-54C4/#607): Die KI-Heilung
          # pruefte nur Struktur und schrieb am 05.10.2026 einen Text mit
          # Flesch 44,3 + „In diesem Beitrag…“ in den Bestand; der Alarm kam
          # erst vom Deploy-Lauf. Diese Wache haelt den Vertrag selbst,
          # damit die Schreib-Seite nie ohne pruefbare Schwelle heilt.
          "publikations_vertrag.py",
          # Redaktions-Standard-Wache (16.10.2026, WF-6F7F / #783): Sie
          # entscheidet, welcher Artikel Entwurf bleibt und welcher live geht,
          # und heilt RS1-RS8. Bis heute stand sie NICHT im vertraglichen
          # Minimum – ihr Selbsttest lief nur über die Entdeckung des Runners.
          # Genau dieser Selbsttest hat den Vorfall #783 aufgedeckt; dass er
          # Pflicht ist, war nirgends zugesichert. Nachgetragen (C6).
          "redaktions_standard.py",
          "click_attribution.py",
          # Umsatz-Messkette (19.09.2026): Wochen-Trichter und Ketten-Guard
          # sind Wachen wie alle anderen –
          # ohne sie wäre „unbekannt“ wieder eine Fußnote statt ein Befund.
          "revenue_funnel.py",
          "click_chain_guard.py",
          "pinterest_perf_feedback.py", "pinterest_token.py", "pinterest_auth.py",
          "schema_seo_gate.py", "generate_pwa_icons.py", "report_hygiene.py",
          "live_policy_guard.py", "draft_triage.py", "check_uniqueness.py",
          "audio_coverage_check.py", "newsletter_digest.py",
          # Newsletter-Studio (22.09.2026, 0 €): das Design-System leitet jede
          # Mail-Farbe aus dem Build-CSS her, die Vor-Versand-Wache misst 20
          # Regeln nach. Beides sind Wachen wie die andren – ohne sie wäre
          # „Marke geprüft“ wieder eine Behauptung in einer Anleitung.
          "newsletter_studio.py", "newsletter_qa.py",
          # Social-Autopilot: der fail-closed Selbsttest der Kanallogik
          "social_studio.py",
          # Alarm-Routing (#272): Besitz, Kadenz, Schließpfad
          "alert_router.py",
          # Wache-Herzschlag (#281): der Selbsttest friert ein, dass ein
          # zweiter Lauf mit gleichem Befund den Zeitstempel ERNEUERT
          "affiliate_integrity_gate.py",
          # Intent-Wache (19.09.2026, Auftrag Frank: „Ein Besucher mit
          # konkreter Kaufabsicht darf niemals auf einem anderen Produkt
          # landen"): IW0–IW9 auf Anker↔Route, CTA↔Artikelthema und
          # Name↔wirkliches Angebot. Der Selbsttest friert die sieben
          # Live-Funde ein (Erkennung, Heilung, Idempotenz) UND den
          # Datenpfad der Templates – hugo.Data/site.Data im Layout lässt
          # Hugo den ganzen data/-Baum inklusive *.jsonl parsen und den
          # Build sterben. Der Kontrakt ist die Datendatei dahinter und
          # selbsttestet Angebotstreue, Nie-Paare und Themen-Muster.
          "affiliate_intent_guard.py", "affiliate_intent_contract.py",
          # Uhr-Zwang + Selbsttest-Runner (18.09.2026, Run 35312783057): der
          # draft_triage-Selbsttest war an einem Tag grün und sechs Tage später
          # rot, weil seine Fixtures von der echten Wanduhr, die Erwartung aber
          # von einem eingefrorenen Testdatum abhingen. Beide Wachen zusammen
          # machen „läuft an jedem Kalendertag" beweisbar statt gehofft.
          "selftest_clock.py", "selftest_runner.py",
          # Dauerheilung #740 (14.10.2026, Vertrag C38): Die drei Wachen, die
          # verhindern, dass ein WERKZEUG die oeffentliche Auslieferung
          # blockiert – das Blustradius-Register (welcher Deploy-Schritt darf
          # ueberhaupt anhalten?), der gemeinsame Meldeweg fuer
          # Werkzeugbefunde und die Messketten-Wache (kein Messlauf ohne sein
          # Werkzeug). Eine Wache, die niemand verlangt, fuehrt irgendwann
          # niemand aus – deshalb stehen ihre Selbsttests im vertraglichen
          # Minimum (C6).
          "blustradius_register.py", "werkzeugbefund.py",
          "measurement_chain.py",
          # Folge-Reparatur des Gate-Vorfalls (18.09.2026, Folge-Befund 2 des
          # Vorfall-Berichts): Beweis und Visite des Doktors sind jetzt
          # getrennt – sein --selftest ist ein reiner Logik-Beweis (kein
          # Bericht, kein data/*.jsonl, keine Kette) und gehört damit ins
          # vertragliche Minimum statt in die Runner-Ausnahme.
          "blog_doctor.py",
          # Folge-Reparatur des Gate-Vorfalls (18.09.2026, Folge-Befund 4 /
          # Befund E): Der Herzschlag zählt die workflow_run-Zustellung des
          # Fehler-Alertings täglich nach (~35 % der Ereignisse kamen
          # 08.–18.09. nie an). Eine Wache, die Zählung nur dokumentiert,
          # statt sie zu verlangen, ist keine Wache – also ins Minimum.
          "alerting_heartbeat.py",
          # Newsletter-Kadenz-Wache (23.09.2026): Der planmäßige
          # Newsletter-Daily-Cron blieb an einem Werktag STILL aus – kein Lauf,
          # kein Rotton, keine Meldung (GitHub verwirft schedule-Ereignisse
          # unter Last). Eine Wache, die den verpassten Lauf nicht einmal
          # verlangen kann, wäre Dekoration: ihr --selftest friert die
          # Entscheidungslogik ein (Ruhetag, Fenstergrenze, Vorfall-Erkennung,
          # kein Auto-Retry nach rotem Lauf) und gehört ins Minimum.
          "newsletter_cadence.py",
          # Zustandskanal der Tagesquote (07.10.2026, WF-1F8C #608): Die
          # Quote ist ein Zustand, kein Arbeitsauftrag. Am 05.10. endete der
          # Tag 1/2, das Fach-Issue #601 wurde per Reparatur-Merge
          # geschlossen, der Ruhetag am 06.10. wurde übersprungen – und der
          # nachgelieferte Montags-Slot meldete ehrlich rot, während das
          # zentrale Fehler-Alerting fail-open ein generisches Wartungs-Issue
          # mit API-Key-Runbook anlegte (#608). Der Selbsttest dieser Wache
          # stellt den Vorfall nach (Ruhetag gemessen, rot Geschlossenes
          # wieder geöffnet, ehrlich geschlossen) und gehört ins Minimum.
          "engine_issue.py",
          # H1-Wache (07.10.2026, WF-A11Y #623): „Genau eine H1 pro Seite“
          # ist die unsichtbarste Barrierefreiheits-Regel im Haus – sie
          # bricht nur, wenn jemand eine `# …`-Zeile in einen Fließtext
          # tippt, und sie trifft genau die Leser, die sich nicht
          # beschweren können (Screenreader, Inhaltsverzeichnis,
          # KI-Antworten). Ihr Selbsttest friert Quell-, Layout- und
          # Build-Regel mit Sabotageproben ein und läuft im Minimum (C6).
          "h1_wache.py",
          # Slot-Wache der Content-Linie (05.10.2026, #601): Dieselbe
          # Fehlerklasse wie oben, nur am Herzstück – GitHubs Scheduler
          # startete 4 von 7 planmäßigen Slots nie, der Tag endete 1/2 LIVE,
          # und kein einziger Lauf war rot. Die Wache parst den Soll-Plan aus
          # den Workflow-Dateien (keine zweite Handliste), holt verpasste
          # Slots per Dispatch nach und meldet das Defizit, wenn nichts mehr
          # nachholbar ist. Ihr --selftest stellt den Vorfall nach und
          # gehört ins vertragliche Minimum.
          # Backup-Selbstheilung (WF-9E5A / #923, 07.11.2026): Die Heilung
          # handelt im Betrieb – sie startet Läufe. Eine Wache mit Folgen
          # gehört ins vertragliche Minimum (C6), sonst könnte ihr Selbsttest
          # still verschwinden, während die Aktion bleibt. Ihr `--selftest`
          # friert beide Richtungen ein: Dispatch MIT neuem Lauf (bewiesen)
          # und Dispatch OHNE neuen Lauf (nicht bewiesen, also rot), dazu die
          # Grenze heilbarer Klassen (genau `scheduler`).
          "backup_selbstheilung.py",
          "slot_wache.py",
          # Zustellbarkeits-Wache (23.09.2026, Lauf #21): Der Versand war
          # dreifach verriegelt, die Kette davor ungeprüft. Ein Lauf meldete
          # „Absender-Problem“ für eine Cloudflare-Signaturblockage vor der API,
          # und die Freischalt-Checkliste schrieb eine SPF-Erweiterung vor, die
          # auf Brevos geteiltem Weg an der Zustellung nichts ändert (DKIM trägt,
          # SPF alignt nie). Die Wache misst Zone UND Konto und sagt zu jedem
          # Befund den exakten Klickweg – ihr --selftest friert die
          # Unterscheidung ein (Kante vs. Anbieter, Messlücke vs. Fund,
          # p=reject nur mit belegtem Domain-DKIM) und gehört ins Minimum.
          "newsletter_zustellbarkeit.py",
          # Werbe-Offenlegung (28.09.2026, Wettbewerbsvergleich ZEIT Online,
          # Dimension „Unabhängigkeit/Kommerz"): Die Kennzeichnung entsteht im
          # Template – also stirbt sie auch dort, lautlos, bei der nächsten
          # Layout-Änderung. Die Wache prüft O1–O7 am gebauten HTML (Existenz,
          # Position vor dem ersten Partnerlink, Zahl/Partner artikelgenau,
          # Pflichtangaben, Sichtbarkeit, Widerspruchsfreiheit, Partnerregister).
          # Ihr --selftest friert 13 Sabotage-Proben ein und gehört ins Minimum.
          "offenlegung_gate.py",
          # Bewertungsraster (03.10.2026, Audit-Befund 8 „Monetarisierung und
          # Vertrauen sauberer austarieren"): Die öffentliche Seite „So
          # entstehen unsere Vergleiche" beantwortet die sieben Audit-Fragen
          # aus drei Quellen (kuratierte Grundsätze, gebackenes Routen-
          # Register, versionierte Methodik). Die Wache prüft V1–V8 am
          # gebauten HTML – Register-Sync in beide Richtungen, Zieltyp-
          # Ehrlichkeit (Einzelangebot nie als „Marktvergleich"), die
          # wörtliche Provisions-Antwort „nein" und die Wegweiser-Kette.
          # Ihr --selftest friert 13 Sabotage-Proben ein und gehört ins
          # Minimum: Ein Raster ohne Wache veraltet in die Unwahrheit.
          "vergleichsgrundsaetze_gate.py",
          # YMYL-Freigabe (02.10.2026): Ein Score ist keine Fachprüfung.
          # Die Wache verlangt Prüfer, Belegkette, Zahlenprotokoll, Termine
          # und bindet jede Freigabe per Hash an exakt eine Textfassung.
          "editorial_review_gate.py",
          # Folge-Reparatur des Gate-Vorfalls (18.09.2026, Folge-Befund 5):
          # Die Frontmatter-Schlussgrenze war in 13 Dateien (9 live) an den
          # ersten Absatz geklebt (`---Text`). Hugo rendert das, aber
          # zeilenweise lesende Wachen werden blind (park_state.set_field
          # liefert still False, compound_guard zählt 0 statt 1) – und eine
          # Live-Seite trug das Prompt-Gerüst „TITEL:/ARTIKEL:". Der Selbsttest
          # der Wache hält Kleber-Erkennung, Naht-Treue, Gerüst-Entfernung und
          # Idempotenz fest; sie heilt über die Naht-SSOT in post_utils.
          "fm_boundary_guard.py",
          # Folge-Reparatur zu Issue #316 (19.09.2026): Der Integritäts-Lock
          # stand auf HARD STOP, weil PR #315 sechs gesperrte Dateien ohne
          # Neu-Signatur gemergt hatte – die Content-Engine starb im ersten
          # Schritt. Der Guard beweist jetzt in seinem `--selftest` an einem
          # echten Mini-Repo: Klassifikation (committet vs. Laufzeit-Mutation),
          # Signatur-Regel (nur FEST + versioniert + == HEAD) und Konvergenz
          # der Heilung. Als Wache im Minimum läuft dieser Beweis in jedem
          # Gate-Durchgang mit – inklusive Uhr-Proben und C15.
          "integrity_guard.py",
          # Pflicht-Check-Vertrag (19.09.2026, Nachtrag zu #316): Das PR-Gate
          # meldete sich als Check „lock" (Job-ID ohne Anzeigename) und wurde
          # unter diesem Namen in ein Ruleset eingetragen, das keinen
          # Ziel-Branch hatte – ein Häkchen, das nichts schützt. Die Wache
          # vergleicht im Gate selbst, ob der Branch-Schutz genau den Check
          # verlangt, der da gerade läuft; ihr Selbsttest beweist die Logik an
          # Kunst-Rulesets ohne Netz (C18).
          "pflichtcheck_guard.py",
          # Reserve-Linie (26.09.2026, #387 – „Content-Reserve rot, obwohl
          # der Content da war"): Drei stille Lecks leerten den Vorrat
          # gleichzeitig. Ein fremder Commit nahm zwei zertifizierten
          # Kandidaten die `reserve`-Fahne (Bestands-Wächter heilt das und
          # führt Buch), und der Nachschub griff sechsmal dasselbe Thema,
          # weil er immer das ERSTE freie nahm (Disposition rotiert jetzt
          # mit Gedächtnis und Cooldown). Beide sind Wachen mit
          # Entscheidungslogik – ohne Selbsttest im Minimum wäre die
          # Reparatur wieder nur eine Zusage.
          "reserve_custody.py", "reserve_topics.py",
          # Messlatte der Reserve (26.09.2026, #393 – „Bot-Watchdog:
          # Automatisierung braucht Eingriff\"): Zielbestand und Alarmschwelle
          # standen an drei Orten, und die entscheidende Kopie lag IM
          # geprüften Zertifikat. Ein magerer Lauf schrieb `target: 4`, der
          # harte End-Gate bestätigte „✅ 4/4" und die Konvergenz reichte die
          # abgesenkte Latte an ihre Kindprozesse weiter, die sie
          # zurückschrieben – eine Ratsche, die das Produktionsziel dauerhaft
          # aussperrte. Weil zugleich Alarmschwelle == Ziel war, öffnete sich
          # das Ticket nach jeder Veröffentlichung neu. Der SSOT rechnet die
          # Schwelle jetzt aus dem Ziel (Invariante 1 ≤ Alarm < Ziel); ohne
          # Selbsttest im Minimum wäre genau diese Invariante wieder nur eine
          # Behauptung.
          "reserve_economy.py", "reserve_operations.py",
          # Deploy-Drift-Wache (28.09.2026, #433 – „Deploy-Drift: #431 auf main,
          # aber nicht live“): Prüft Parität zwischen main und gh-pages.
          # Schützt vor Queue-Verdrängung und Skip-Deploy-Täuschung.
          "deploy_drift_guard.py",
          # Release-Scorecard (03.10.2026, Befund 10 „Der Produktionsprozess
          # ist sehr komplex“): EINE sichtbare Produktionswahrheit – acht
          # Dimensionen pro Artikel, gemessen über die Publish-Gate-
          # Collectoren (keine zweite Messregel), versiegelt gegen die
          # veröffentlichte Version. Ihr --selftest friert SSOT-Form,
          # Gate-Deckung, Ausnahmen-Protokoll und Siegel-Bindung ein.
          "release_scorecard.py",
          # Bestands-Selbstheilung (#1098): getrennter Schreiber vor der
          # Scorecard; nur deterministische Teilmenge, menschliche Befunde
          # bleiben unangetastet. Bestätigung erst nach vollständigem Neubau
          # und Nachmessung; neuer Blocker/Werkzeugfehler ⇒ Byte-Rollback.
          "release_bestand_heiler.py",
          # Urteil über einen roten Scorecard-Lauf (Vorgang WF-AFEB,
          # 27.12.2026): Vom 23.11. bis 26.12.2026 meldete die tägliche
          # Scorecard an JEDEM Tag einen Fehlalarm – mit dem Rat, den
          # GROQ/GEMINI-Schlüssel zu prüfen, obwohl die Messung nie kaputt
          # war (57 blockierte Artikel, `tool_fehler = {}`, Exit 1 nach
          # Vertrag). Dieses Werkzeug trennt „Bestand blockiert“ (Zustand,
          # Besitz KI-Autopilot, Kanal RELEASE-SCORECARD.md/BEFUND-AKTE.md)
          # von „Werkzeug defekt“ (Alarm). Ohne Selbsttest im vertraglichen
          # Minimum wäre die Trennschärfe selbst wieder eine unbewachte
          # Zeile – und im Zweifel müsste sie rot bleiben (C14/C6).
          "scorecard_lauf_urteil.py",
          # Auslieferungs-Isolation (09.10.2026, Bot-Watchdog #676): Der
          # neueste Artikel lag veröffentlichungsreif im Repo und lieferte
          # HTTP 404, weil der Deploy 13× in Folge am Scorecard-Schritt
          # starb – EIN blockierter Kandidat fror die komplette öffentliche
          # Auslieferung ein. Ihr --selftest friert ein: Auswahl (blockiert/
          # unbeweisbar, nie warnung), Grund mit Check-ID, hold statt park,
          # eine Messregel über release_scorecard, kein Still-Schalter im
          # Deploy. Ohne Selbsttest im Minimum wäre genau diese Kette wieder
          # eine unbewachte Zeile (C6).
          "release_isolation.py",
          # Duplikat-Wache (09.10.2026, #676): Sie ist die Quelle von RD1,
          # dem blockierenden Redundanz-Befund der Release-Scorecard. Ihr
          # --selftest friert die Haus-Template-Ausnahme ein (CTA aus der
          # Vertrags-SSOT, News-Dateline, Unicode-Bindestriche) UND die
          # Gegenprobe: ein Redaktionssatz neben der CTA hebt die Ausnahme
          # auf. Eine Wache, die ihre eigene Blindheit nicht beweist, ist
          # entweder zu scharf (Site-Freeze) oder zu blind (Scheingrün).
          "duplikat_guard.py",
          # Auslieferungs-Melder (07.10.2026, WF-54C4/#610): Am 05.10.2026
          # lieferte der Blog 1/2 Artikel öffentlich; der Kanal dazu hätte
          # JEDEN späteren grünen Beleg als Abschluss akzeptiert – der
          # Fehltag wäre still verschwunden. Seit der Reparatur schließt er
          # nur mit einem Beleg DESSELBEN Tages und verbucht einen
          # vergangenen Fehltag als Quittung („verbucht, nicht behoben“).
          # Ohne Selbsttest im vertraglichen Minimum wäre genau dieser
          # Schließpfad wieder eine unbewachte Zeile.
          "publication_incident.py",
          # Artefakt-Wächter (08.10.2026, WF-D4E0 #653): Sechs Nächte
          # hintereinander meldete der harte End-Gate „0/6 gate-fertig“,
          # obwohl der Vorrat voll war – `data/reserve-readiness.json` war
          # durch ein Merge-Artefakt strukturell kaputt und niemand las es.
          # Ein Maschinen-Artefakt, das niemand gegenliest, ist eine
          # Behauptung: Die Wache prüft alle ~390 JSON/JSONL/YAML/Front-
          # matter-Artefakte des Korpus auf Syntax, doppelte Schlüssel,
          # Zeilenform und Konfliktmarker. Ihr --selftest friert jede
          # Klasse mit Sabotage- und Negativproben ein, ihre
          # --wirkungsprobe die Selbstheilung samt Idempotenz – ohne
          # beides im Minimum wäre die Reparatur wieder nur eine Zusage.
          "artefakt_waechter.py",
          # Frontmatter-Gate der Reserve (30.10.2026, WF-D4E0 / #947): Der
          # Lauf vom 29.10. war rot, weil EINE Zeile Frontmatter (deutsches
          # Schlusszeichen als ASCII-`"`: `„heilbar"`) YAML zerlegt hat –
          # der Artefakt-Wächter konnte die Klasse erkennen, aber nicht
          # heilen, und im Ticket blieb „Stock shortage“ stehen. Dieses Gate
          # prüft und heilt über die SSOT `frontmatter_wache.py` (#942),
          # ausschließlich im Reserve-Eigentum (`reserve_stage_guard`), und
          # nur mit Beweis (Artikeltext bytegleich, kein neuer Blocker).
          # Ohne Eintrag hier liefe sein Selbsttest in keinem Gate (C6) –
          # und eine Heilung ohne Selbsttest ist wieder nur eine Zusage.
          "reserve_frontmatter_gate.py",
          # Manifest-Wache (WF-7B6B / #654, 08.10.2026): Ein Merge-Rest in
          # package.json (ungültiges JSON) hat den E2E-Lauf und danach zwei
          # Stunden lang jeden Produktions-Deploy rot gemacht – `npm ci` brach
          # in Sekunde 1 ab. Die Wache prüft Manifest und Lockfile vor dem
          # Install. Eine Wache, die niemand verlangt, führt niemand aus –
          # deshalb steht ihr Selbsttest im vertraglichen Minimum (C6).
          "manifest_guard.py",
          # Schreiber-Serialisierung (21.11.2026, #1244–#1246): Drei Läufe
          # scheiterten am Montag, 16.11., beim Committen/Pushen –
          # FrankAutoOps (04:45), ZEIT-Rechtschreib-Wache (04:35),
          # Hemingway-Check (04:50). Jeder hatte eine concurrency-Gruppe,
          # aber eine EIGENE: Eine eigene Gruppe serialisiert einen
          # Workflow gegen sich selbst und gegen nichts sonst.
          # Die Wache prüft die eine Regel, deren Verletzung den Fehler
          # erzeugte (wer schreibt, teilt die Sperre) und belegt die
          # Kollisionen mit den Cron-Zeiten. Ohne Eintrag hier liefe ihr
          # Selbsttest in keinem Gate (C6) – und eine Wache, die niemand
          # verlangt, führt irgendwann niemand aus.
          "schreiber_serialisierung.py",
          # Wachen-Vertrag (16.10.2026, WF-6F7F / #783): PR #776 hat beim
          # Rebase Kopf und Selbsttest der Redaktions-Wache aus der neueren
          # Fassung genommen und den Rumpf aus der älteren – eine Datei, die
          # syntaktisch gültig war und deren `main()` fünf nicht mehr
          # existierende Funktionen rief. Der Selbsttest schlug an (Exit 2),
          # der Heilpfad war trotzdem für jeden Lauf ein NameError: Diese
          # Klasse („zusammengesetzte Fassung“) hatte keine Wache. `wachen_
          # vertrag.py` liest den Quelltext ALLER Skripte und meldet jeden
          # aufgerufenen Namen und jede gelesene Konstante ohne Definition in
          # ihrer Datei – ohne den Prüfling auszuführen. Ohne Eintrag hier
          # liefe ihr Selbsttest in keinem Gate (C6).
          "wachen_vertrag.py",
          # SEARCH-CONSOLE-KETTE (12.10.2026, Auftrag „alle Seiten verifiziert
          # und indexiert auf Premium-Level"): drei Wachen, eine Zuständigkeit
          # je Wache – und alle drei im vertraglichen Minimum, weil eine
          # Indexierungs-Automatik, die niemand verlangt, nach dem ersten
          # grünen Monat still verrottet (dieselbe Lektion wie bei C6 selbst).
          #
          #   indexierbare_seiten.py     EINE Quelle dafür, welche Seiten
          #                              eingereicht werden: die Sitemap.
          #                              Ersetzt die Namensliste, durch die
          #                              20 von 74 indexierbaren Seiten nie
          #                              an eine Suchmaschine gemeldet wurden.
          #   gsc_verifikations_guard.py V1–V13: Besitznachweis, robots.txt,
          #                              Sitemap-Protokoll, Canonical,
          #                              noindex-Gründe – und mit --live die
          #                              AUSGELIEFERTE Wahrheit statt der
          #                              lokalen Build-Behauptung.
          #   gsc_indexierung.py         die aktive Indexierungs-Anfrage über
          #                              die URL Inspection API (200/Tag),
          #                              inkl. Berechtigungs-Vorcheck,
          #                              Kontingent-Haushalt und Wiedervorlage.
          #   submit_indexnow.py         derselbe Bestand für Bing/Yandex/
          #                              Naver/Seznam (Google nimmt an
          #                              IndexNow nicht teil).
          "indexierbare_seiten.py",
          "gsc_verifikations_guard.py",
          "gsc_indexierung.py",
          "submit_indexnow.py",
          # Die Hashtag-Regel für Pin-Texte (#729): H1–H6 leben in EINER
          # Quelle (max. 3, nur [a-z0-9], 3–24 Zeichen, Zahlenschilder sind
          # keine Tags, Block am Textende). Alle Pinterest-Schreiber und der
          # Watchdog hängen daran; `--selftest` friert die Regel ein.
          "pinterest_hashtags.py",
          # Zielwache (#822): „Ist dieses Ziel noch ein Artikel?“ – die Frage,
          # die P10 fünf Tage lang falsch beantwortete und die der Masterplan
          # für 7 von 46 Pins gar nicht stellte. Ihr Selbsttest friert Regel
          # und Heilung ein (Retarget nur auf erklärte Live-Nachfolger).
          "pinterest_ziele.py",
          # Zielseiten-Garantie (#822): L1/L2 prüfen jedes Pin-Ziel (Plan,
          # Queue, alle Permalinks) gegen den Bestand. Die Wache hat den
          # Befund unabhängig reproduziert – sie lief nur in keinem Workflow
          # („Wache ohne Fahrer“). Jetzt im Minimum: ihr Selbsttest läuft im
          # Qualitäts-Gate, ihr Lauf im Pinterest-Watchdog (C43).
          "pinterest_link_guard.py",
          # Fremdmessung-Sperre (19.10.2026, #806): Der am 11.10.2026 entfernte
          # Reichweiten-Dienst lebte als ANBINDUNG weiter (Skripte, Workflow-
          # Schritte, Secret, Datenstände) und täuschte eine Messung vor. Die
          # Wache liest den Quelltext und meldet jede Spur; ohne vertragliches
          # Minimum liefe ihr Selbsttest in keinem Gate (C40).
          "fremdmessung_sperre.py",
          # Skript-Syntax-Wache (25.10.2026, Bot-Watchdog #864): Am 25.10.
          # stand `redaktions_standard.py` mit einem IndentationError auf
          # main – aus einem Squash-Merge –, und vier weitere Commits gingen
          # unbemerkt darüber. Keine Stelle im Repo kompilierte den
          # LIEGENDEN Stand. Diese Wache ist die eine Quelle der Wahrheit für
          # „Python im Repo ist gültig" und steht deshalb im vertraglichen
          # Minimum (C6): Ihr Selbsttest beweist den DETEKTOR (erkennt
          # Fehler, Zeile, Quellzeile, schweigt bei gutem Code) und hängt
          # bewusst NICHT am Repo-Stand – sonst wäre sie während des
          # Ausfalls blind, für den sie gebaut ist.
          "skript_syntax_wache.py",
          # Skript-Syntax-Heiler (25.10.2026, Bot-Watchdog #864): Der Befund
          # `skript-syntax` trug Besitzer `auto`, hatte aber keinen Heilweg –
          # das Ticket konnte sich nur schließen, wenn ein Mensch fremden
          # Code reparierte. Der Heiler stellt die jüngste kompilierbare
          # Fassung derselben Datei her (Audit-Ledger, Wiederholungsbremse,
          # kein Erfinden ohne Vorgänger). Sein Selbsttest friert jede dieser
          # Sicherungen an einem echten Wegwerf-Repository ein (C6).
          "skript_syntax_heiler.py",
          # CWV-Feld-Wache (26.10.2026): Bis hierher maß das Haus Core Web
          # Vitals nur im Labor (statischer Baum, Varianten-Builds) – die
          # ausgelieferte Seite hatte keine Kennzahl. Die Wache liest CrUX
          # über PageSpeed Insights, übernimmt das Urteil der API statt einer
          # eigenen Schwelle und führt fehlende Felddaten als UNGEPRÜFT, nie
          # als GRÜN. Ihr Selbsttest ist die Bedingung dafür, dass C6 sie fährt.
          "cwv_feld_wache.py",
          # Belegketten-Wache (04.11.2026, #1024): Sie entscheidet, ob ein
          # Hochrisiko-Artikel seine Freigabe behalten darf – und fiel dabei
          # selbst um: ein 3-Tupel wurde als 2-Tupel entpackt, `except
          # Exception:` verkaufte den Programmierfehler als „Quelle unklar“.
          # Vier gültige Bundesrechts-Zitate standen dauerhaft als unprüfbar
          # in der YMYL-Queue, und der Fehler war unsichtbar, weil niemand
          # den Selbsttest dieser Wache fuhr. Ab jetzt steht er im
          # vertraglichen Minimum (C6) – ein Rat ohne Lauf ist Prosa.
          "belegketten_wache.py",
          # Pillar-Wiedervorlage (04.11.2026, Vorgang WF-0032): Ein
          # Selbsttest, der nicht läuft, ist eine Behauptung. Diese Wache
          # hält fest, dass ein LIVE-Artikel in seiner Pillar-Seite
          # verlinkt ist – und sie läuft täglich auf main, nicht nur bei
          # Pull Requests. Genau daran ist der Vorfall gescheitert: Die
          # Wiedervorlage existierte (test_versicherungs_cluster_verlinkung),
          # aber der Artikel kam über einen Automatik-Commit ohne PR.
          "pillar_wiedervorlage.py",
          # Rollenpaar-Neubewertung (14.12.2026, Vorgang WF-54C4 / #1542):
          # Die Wiedervorlage des Paares Kontrollpfad/Jahresplan lief am
          # 12.12.2026 ab, während der GSC-Import vom 14.11. bis 12.12. auslag.
          # Der Deploy wurde am 13.12. rot, ohne dass sich an den Seiten etwas
          # geändert hatte. Diese Stufe rechnet VOR der fail-closed-Wache nach
          # denselben Regeln nach und schreibt nur mit frischer Messung und nur
          # im KI-Autopilot eine datierte Entscheidung. Ihr Selbsttest beweist,
          # dass sie nicht verlängert, was sie nicht belegen kann – und er läuft
          # nur, wenn er hier im vertraglichen Minimum steht (C6).
          "rollenpaar_neubewertung.py",
          # Park-/Hold-Zustand (15.12.2026, Vorfall YMYL-Rückhalt): `hold`
          # ist ein bewusster Zustand (YMYL-Rückhalt, Faktenfrische-Sperre,
          # Redaktions-Standard), kein „versehentlicher Entwurf". Ohne diesen
          # Test hätte der Rückhalt drei kurierte Artikel als R3/W11 gemeldet
          # und damit die Governance-Selbsttests in jedem PR rot gemacht. Sein
          # `--selftest` beweist die Unterscheidung und gehört deshalb ins
          # vertragliche Minimum (C6).
          "park_state.py",
          # MCP-Wache: Projektstandard ohne Server; nur das Bedarfsprofil
          # ff-browserdiagnose startet den gepinnten Browser (M1–M7).
          "mcp_wache.py",
          # Skill-Vertrag (01.11.2026): Der Agenten-Leitfaden war 2.532 Zeilen
          # lang und wurde auf repo-eigene Skills umgelegt. Ohne diese Wache
          # wächst der Kern zurück, verwaist ein Detail in `references/`, steht
          # vendored Fremd-Code ohne Lizenz im Repo und überschreibt
          # `npx skills update` Regelwerk – vier Arten, auf die ein Regelwerk
          # lautlos abgeschafft wird. K5 prüft außerdem jeden Befehl in einem
          # Runbook-Zaun gegen `package.json`: ein Schritt ohne Erzeuger ist
          # genau der Fehler, den #806 als „Datenlage offen“ meldet.
          "skills_vertrag.py",
          # Konfliktmarker-Wache (06.11.2026, #1073): Am 05.11.2026 landete
          # ein unaufgelöst aufgelöster Merge nach `main` (PR #1088) – die
          # Syntax-Notbremse sieht nur .py, der Artefakt-Wächter nur
          # data/** und Frontmatter. Diese Wache hält den Block-Automaten
          # bereit (vollständig/diff3/verwaist/unbeendet, Haus-Docstrings
          # sauber) und hängt am Commit- und Push-Pfad (git_sync.sh,
          # pre-commit) sowie am Deploy (--all). Ohne Eintrag hier liefe ihr
          # Selbsttest in keinem Gate (C6) – ein Vertrag ohne Lauf ist Prosa.
          "konfliktmarker_wache.py",
          # Bestands-Einzigartigkeits-Diff-Tor (06.11.2026, #1027/#1060):
          # Der BNetzA-Absatz vom 02.11.2026 landete per Handänderung in
          # drei LIVE Gas-Artikeln – am Kandidaten-Gate (das nur ein
          # frisches Artefakt misst) vorbei. Das Tor misst den DIFF jeden
          # Tools und Menschen gegen die Git-Basis und meldet nur NEU
          # ERZEUGTE Überlappungen fail-closed (Exit 1), Altlasten nie.
          # Ohne Eintrag hier liefe sein Selbsttest in keinem Gate (C6).
          "bestand_einzigartigkeit_gate.py",
          # Pflichtfeld-Verlust-Wache (06.11.2026, #1110): Der Content-Bot-
          # Heilcommit (`0b55fca`) ließ die `kurzantwort` fallen und der Artikel
          # ging ohne sie live. Diese Wache holt verlorene M4-Pflichtfelder
          # bytegenau aus HEAD zurück, BEVOR der Bot committed. Ohne Eintrag
          # hier liefe ihr Selbsttest in keinem Gate (C6) – und eine Wache,
          # die niemand verlangt, führt irgendwann niemand aus.
            "pflichtfeld_verlust_wache.py",
            # Betreiber-Abzeichnung zur KI-Register-Einordnung (23.11.2026,
            # Abschnitt 8 der Entscheidungs-Akte, Option A). Die Wache bindet
            # die unterzeichnete Entscheidung maschinell an den Bestand:
            # Register (die 12 unter `maschinell`, nie unter `menschlich`),
            # Akte-Hash, Faktenfrische-Ledger (Prüfvermerke) und die zwei
            # Hochrisiko-Siegel. Sie meldet rot, wenn Abzeichnung und Bestand
            # auseinanderlaufen oder die KI-VO-Frist 2026-12-02 ohne recht-
            # zeitige Abzeichnung verstreicht. Ohne Eintrag hier liefe ihr
            # Selbsttest in keinem Gate (C6) – und eine Wache, die niemand
            # verlangt, führt irgendwann niemand aus.
            "ki_abzeichnung_wache.py"]

# Skripte, die mit der Pinterest-API sprechen, müssen ihren Token vom Broker
# holen. Ausnahmen: der Broker selbst und die Krypto-/OAuth-Schicht darunter.
TOKEN_BROKER = "pinterest_token"
# Host der Pinterest-API. C10 sucht ihn im QUELLTEXT der Skripte – über
# `ruft_host_an` als echte URL im AST, nicht als beliebigen Teilstring
# (Code-Scanning-Alert #83, 10.10.2026). Vorher genügte die bloße Erwähnung:
# Eine Wache, die den Host nur dokumentiert, galt als API-Verbraucher und
# forderte den Token-Broker an – Lärm, der echte C10-Befunde zudeckt.
PINTEREST_API_HOST = "api.pinterest.com"

# Kanal der maschinell behebbaren Befunde (Alarm-Routing, C14).
GENERIC_LABEL = "bot-watchdog"
TOKEN_BROKER_EXEMPT = {"pinterest_token.py", "pinterest_auth.py"}
TOKEN_WORKFLOW = "pinterest-token.yml"

# Reihenfolge-Vertrag: diese Schritte sind Messungen, die vor der Sicht liegen müssen
MEASURE_STEPS = ("decay", "cwv", "secrets", "lesbarkeit", "pinperf", "clicks",
                 "live-policy", "revenue-funnel",
                 "click-chain")
VIEW_STEP = "scorecard"


def _read(path):
    try:
        with open(path, encoding="utf-8") as f:
            return f.read()
    except OSError:
        return ""


# --------------------------------------------------------------- Schritt-Modell

def step_blocks(workflow_text):
    """YAML grob in `name:`-Schritte zerlegen (der Workflow ist bot-geschrieben,
    deshalb bewusst einfach gehalten – ein voller YAML-Parser wäre hier fragiler)."""
    blocks = []
    cur_name, cur = None, []
    for line in workflow_text.splitlines():
        m = re.match(r"^\s*-\s+name:\s*(.+?)\s*$", line)
        if m:
            if cur_name is not None:
                blocks.append((cur_name, "\n".join(cur)))
            cur_name, cur = m.group(1).strip().strip("'\""), []
            continue
        if cur_name is not None:
            cur.append(line)
    if cur_name is not None:
        blocks.append((cur_name, "\n".join(cur)))
    return blocks


STEP_SIGNATURES = {
    "decay":     (r"--emit\s+decay\b", r"decay_radar\.py"),
    "lesbarkeit": (r"--emit\s+lesbarkeit\b", r"readability_check\.py"),
    "cwv":       (r"--emit\s+cwv\b", r"cwv_guard\.py"),
    "secrets":   (r"--emit\s+secrets\b", r"secrets_age_guard\.py"),
    "pinperf":   (r"--emit\s+pinperf\b", r"pinterest_perf_feedback\.py"),
    "clicks":    (r"--emit\s+clicks\b", r"click_attribution\.py"),
    "live-policy": (r"--emit\s+live-policy\b", r"live_policy_guard\.py"),
    # Umsatz-Messkette: eigene Signaturen, damit die Reihenfolge (Messung vor
    # Sicht) auch für Trichter und Ketten-Guard gilt.
    "revenue-funnel": (r"--emit\s+revenue-funnel\b", r"revenue_funnel\.py"),
    "click-chain": (r"--emit\s+click-chain\b", r"click_chain_guard\.py"),
    "scorecard": (r"--emit\s+scorecard\b", r"editorial_scorecard\.py"),
    # Pflicht-Check-Frist (20.11.2026): eigener Emit-Schritt im Workflow;
    # Signatur, damit C1/C3-Platzierung und Deckungsgleichheit (test_regression)
    # auch diesen Schritt sehen. C42 ohne Erzeuger meldet ihn separat (offline).
    "pflichtcheck": (r"--emit\s+pflichtcheck\b", r"pflichtcheck_guard\.py"),
}


def step_index(workflow_text, only=None):
    """Position (Index) der Schritte, die eine Kennzahl messen bzw. bündeln."""
    pos = {}
    for i, (_name, body) in enumerate(step_blocks(workflow_text)):
        if "--selftest" in body:
            continue          # Preflight-Selbsttests sind keine Messläufe
        for step, pats in STEP_SIGNATURES.items():
            if only and step not in only:
                continue
            if any(re.search(pat, body) for pat in pats):
                pos.setdefault(step, i)
    return pos


def c1_ordering(workflow_text):
    """C1: Die Sicht (Scorecard) darf nie vor ihren Messungen laufen."""
    out = []
    idx = step_index(workflow_text)
    if VIEW_STEP not in idx:
        out.append(("C1", "Kein Scorecard-Schritt (scripts/editorial_scorecard.py) im "
                          "Governance-Workflow gefunden."))
        return out
    for step in MEASURE_STEPS:
        if step in idx and idx[step] > idx[VIEW_STEP]:
            out.append(("C1", f"`{step}` (Messung, Schritt {idx[step]}) läuft NACH der "
                              f"Scorecard (Schritt {idx[VIEW_STEP]}) – die Scorecard "
                              "zeigt damit Werte des Vorlaufs. Genau der #206-Fehler: "
                              "AMBER in der Sicht, GREEN im Wächter, -7 Punkte Grund "
                              "in einem Lauf, das nichts mit Performance zu tun hat."))
    return out


def c2_build_not_swallowed(workflow_text):
    out = []
    for name, body in step_blocks(workflow_text):
        if "hugo" not in (name + body).lower():
            continue
        if re.search(r"hugo[^\n]*\|\|\s*true", body):
            out.append(("C2", f"Bau-Schritt „{name}“ verschluckt Hugo-Fehler mit `|| true` "
                              "– ein fehlgeschlagener Build wäre unsichtbar und die "
                              "Performance-Messung würde auf einem leeren/alten Baum grün."))
        if "governance_gate.py --emit build" not in body and "--require-green" not in body:
            if "hugo --minify" in body:
                out.append(("C2", "Hugo-Build meldet sein Ergebnis nicht an das "
                                  "Governance-Gate (`--emit build --require-green`)."))
    return out


def c3_measure_chain_complete(workflow_text, gate_text):
    out = []
    steps = re.findall(r'^\s{4}"([a-z_]+)":\s*\{', gate_text, re.M)
    if not steps:
        steps = re.findall(r'^\s+"([a-z_]+)":\s*\{"', gate_text, re.M)
    for step in steps:
        if step in ("scorecard",):
            continue
        if not re.search(rf"--emit\s+{step}\b", workflow_text):
            out.append(("C3", f"Gate-Kennung `{step}` wird im Governance-Workflow nie "
                              "übermittelt – dieser Befund taucht in keiner Entscheidung auf."))
    return out


def c4_issue_policy(workflow_text):
    out = []
    low = workflow_text
    if "governance_gate.py --decide" not in low:
        out.append(("C4", "Der Workflow entscheidet nicht über `governance_gate.py --decide` "
                          "– damit hängt das Issue an rohen Exit-Codes (Ursache des "
                          "Wochen-Duplikat-Issues #206)."))
    if re.search(r"issues\.create\(", low) and "--decide" not in low:
        out.append(("C4", "Issue-Erzeugung ohne Gate-Entscheidung (creates Duplikate)."))
    if "issues.create(" in low.replace(" ", "") and "gh issue list" not in low \
            and "issues.listForRepo" not in low:
        out.append(("C4", "Issue-Erzeugung ohne Duplikat-Prüfung (listForRepo / gh issue list)."))
    if "governance" in low and "close" not in low.lower():
        out.append(("C4", "Kein Selbstheilungs-Pfad: ein Governance-Issue wird nie "
                          "geschlossen, wenn alles grün ist (action=close fehlt)."))
    return out


def c5_record_provenance(workflow_texts, wachen_quelltext):
    """Nachweis-Provenienz: workflow_texts = dict pfad -> Text.

    `wachen_quelltext` ist der QUELLTEXT von scripts/secrets_age_guard.py,
    daraus werden ausschließlich die registrierten Variablen-NAMEN gelesen –
    niemals Werte (Namensvertrag, Code-Scanning-Alert #78).
    """
    out = []
    known = set(re.findall(r'^\s{4}"([A-Z0-9_]+)":\s*\{', wachen_quelltext, re.M))
    for path, raw_text in workflow_texts.items():
        rel = os.path.basename(path)
        # Shell-Zeilenfortsetzung ( \ + Umbruch ) zusammenziehen, sonst übersieht
        # die Regel ein --proof-by in der Folgezeile.
        text = re.sub(r"\\\s*\n\s*", " ", raw_text)
        for m in re.finditer(r"--record-success\s+([A-Z0-9_]+)([^\n]*)", text):
            var, rest = m.group(1), m.group(2)
            if known and var not in known:
                out.append(("C5", f"{rel}: `--record-success {var}` – Secret nicht in "
                                  "`secrets_age_guard.SECRETS` registriert."))
            if "--proof-by" not in rest:
                out.append(("C5", f"{rel}: Nachweis für `{var}` ohne `--proof-by` – "
                                  "ohne Herkunft ist der Eintrag nicht beweisbar und "
                                  "kann nicht auf Plausibilität geprüft werden."))
        if rel == "premium-governance.yml" and "--record-success" in text:
            out.append(("C5", "premium-governance.yml vermerkt Secret-Erfolg, obwohl der "
                              "Lauf die Secrets nicht benutzt (Selbst-Waschen). "
                              "Stattdessen: `secrets_age_guard.py --verify`."))
        if rel == "premium-governance.yml" and "secrets_age_guard.py" in text \
                and "--verify" not in text:
            out.append(("C5", "premium-governance.yml prüft Secrets ohne Live-Probe "
                              "(`--verify`) – vorhanden ist nicht gleich funktioniert."))
    return out


def c6_selftests(python_bin="python3", quick=False):
    out = []
    if quick:
        for name in GUARDS:
            src = _read(os.path.join(BLOG_DIR, "scripts", name))
            if "--selftest" not in src:
                out.append(("C6", f"scripts/{name} hat keinen `--selftest`."))
        return out
    for name in GUARDS:
        path = os.path.join(BLOG_DIR, "scripts", name)
        if not os.path.exists(path):
            out.append(("C6", f"scripts/{name} fehlt."))
            continue
        try:
            r = subprocess.run([python_bin, path, "--selftest"], cwd=BLOG_DIR,
                               capture_output=True, text=True, timeout=600)
            if r.returncode != 0:
                tail = (r.stdout or r.stderr or "").strip().splitlines()
                last = tail[-1][:160] if tail else "kein Output"
                out.append(("C6", f"scripts/{name} --selftest Exit {r.returncode}: {last}"))
        except (OSError, subprocess.TimeoutExpired) as exc:
            out.append(("C6", f"scripts/{name} --selftest nicht ausführbar: {exc.__class__.__name__}"))
    return out


def c7_data_consistency(report_texts, manifest):
    out = []
    cwv_report = report_texts.get("CWV-REPORT.md", "")
    verdict_report = None
    m = re.search(r"Gesamt-Ampel:\s*\*\*(GREEN|AMBER|RED)\*\*", cwv_report)
    if m:
        verdict_report = m.group(1)
    verdict_manifest = manifest.get("verdict")
    if verdict_report and verdict_manifest and verdict_report != verdict_manifest:
        out.append(("C7", f"CWV-Report sagt {verdict_report}, Manifest {verdict_manifest} – "
                          "zwei Wahrheiten an einem Tag."))
    date_report = None
    m = re.search(r"\*\*Stand:\*\*\s*(\d{4}-\d{2}-\d{2})", cwv_report)
    if m:
        date_report = m.group(1)
    if date_report and manifest.get("generated") and date_report != manifest["generated"]:
        out.append(("C7", f"CWV-Report (Stand {date_report}) und Manifest "
                          f"({manifest.get('generated')}) sind nicht derselbe Lauf – "
                          "die Scorecard liest einen gemischten Stand."))
    scorecard = report_texts.get("EDITORIAL-SCORECARD.md", "")
    if scorecard and verdict_manifest:
        m = re.search(r"Core-Web-Vitals\s*\|\s*([^|]+?)\s*\|", scorecard)
        if m:
            cell = m.group(1)
            allowed = [verdict_manifest] if manifest.get("build_measured", True) else []
            allowed += ["STALE", "nicht gemessen", "nur static/", "UNKNOWN"]
            if not any(a.split(" (")[0] in cell for a in allowed if a):
                out.append(("C7", f"Scorecard-Zeile „Core-Web-Vitals = {cell}"
                                  f"“ passt nicht zum Manifest ({verdict_manifest}, "
                                  "build_measured="
                                  f"{manifest.get('build_measured')}) – die Sicht zeigt "
                                  "einen Stand, den niemand gemessen hat."))
    return out


def add_tokens(workflow_text):
    """Alle Pfade, die ein Workflow mit `git add` staged (für die Hygiene-Regel)."""
    toks = []
    for line in workflow_text.splitlines():
        m = re.match(r"^\s*git add\s+(?!--)(.+)$", line)
        if not m:
            continue
        for raw in re.split(r"[;|]{1,2}", m.group(1)):
            for tok in raw.split():
                tok = re.sub(r"(\s*2>?/?dev/null.*|\s*>\s*/dev/null.*)$", "", tok).strip("'\"")
                if not tok or tok.startswith("-") or "$" in tok or "*" in tok:
                    continue
                toks.append(tok)
    return sorted(set(toks))


def c8_commit_hygiene(workflow_text, ignored_untracked):
    """C8: `git add` auf eine ignorierte, unversionierte Datei bricht den Lauf unter
    `set -e` hart ab – genau die Ursache von #205. Versionierte Dateien (Reports)
    dürfen das, sie sind .gitignore-technisch frei."""
    out = []
    for tok in add_tokens(workflow_text):
        if tok in ignored_untracked:
            out.append(("C8", f"`git add {tok}` – Datei ist .gitignore-ignoriert UND nicht "
                              "versioniert: der Add bricht den Lauf hart ab (vgl. #205). "
                              "Als CI-Artefakt sichern statt committen."))
    return out


LEAK_CHECK_PATTERNS = [
    (r"\bpina_[A-Za-z0-9]{20,}", "Pinterest Access-Token im Klartext"),
    (r"\bpinr_[A-Za-z0-9]{20,}", "Pinterest Refresh-Token im Klartext"),
    (r"\bAIza[0-9A-Za-z_\-]{30,}", "Google/Gemini-API-Key im Klartext"),
    (r"\bgsk_[A-Za-z0-9]{20,}", "Groq-API-Key im Klartext"),
    (r"\bghp_[A-Za-z0-9]{30,}", "GitHub-PAT im Klartext"),
    (r"eyJ[A-Za-z0-9_\-]{20,}\.eyJ", "JWT (Mastodon/OAuth) im Klartext"),
]


def c10_token_broker(script_texts):
    """C10: EINE Token-Wahrheit für den ganzen Pinterest-Betrieb.

    Der teuerste Teil von #206 war nicht der abgelaufene Token, sondern dass
    sechs Skripte sechs verschiedene Reihenfolgen benutzten: Die Wache prüfte
    das Env-Secret, der Bot arbeitete mit dem Auto-Refresh-Speicher. Ein grüner
    Report konnte einen toten Kanal bedeuten – und ein roter einen gesunden.
    """
    out = []
    for name, text in sorted(script_texts.items()):
        if name in TOKEN_BROKER_EXEMPT:
            continue
        spricht_mit_api = ruft_host_an(text, PINTEREST_API_HOST)
        if not spricht_mit_api and "PINTEREST_ACCESS_TOKEN" not in text:
            continue
        uses_broker = TOKEN_BROKER in text
        # Direktzugriff auf das Env-Secret als TOKEN-QUELLE (nicht bloß erwähnt)
        direct = re.search(r"os\.environ(?:\.get\(\s*)?\[?[\"']PINTEREST_ACCESS_TOKEN", text)
        if not uses_broker and direct:
            out.append(("C10", f"scripts/{name}: holt den Pinterest-Token direkt aus dem "
                               "Env statt über `pinterest_token.get_token()` – damit prüft "
                               "die Wache einen anderen Token als der Bot benutzt (#206)."))
        # `spricht_mit_api` steht für eine echte URL auf den Pinterest-Host im
        # Quelltext (AST-Literal). Heilung von Code-Scanning-Alert #83
        # (10.10.2026): Vorher war das eine rohe Teilstring-Suche mit
        # Inline-Unterdrückung – sie hielt `fake-api.pinterest.com` und
        # `api.pinterest.com.angreifer.example` für denselben Host und machte
        # jede Doku-Erwähnung zum API-Verbraucher.
        if not uses_broker and spricht_mit_api and not direct:
            out.append(("C10", f"scripts/{name}: spricht mit der Pinterest-API, kennt aber "
                               "den Token-Broker `pinterest_token` nicht – Failover und "
                               "Auto-Erneuerung greifen dort nicht."))
    return out


def c11_token_lifecycle(workflow_texts, root=None):
    """C11: Der Zugang muss sich selbst erneuern – täglich, nachweisbar."""
    out = []
    path = next((p for p in workflow_texts if os.path.basename(p) == TOKEN_WORKFLOW), None)
    if not path:
        out.append(("C11", f"Kein Erneuerungslauf `.github/workflows/{TOKEN_WORKFLOW}` – "
                           "ein Pinterest-Token von Hand stirbt planmäßig nach 30 Tagen "
                           "(genau der Dauerbefund aus #206)."))
        return out
    text = workflow_texts[path]
    if "schedule:" not in text or "cron:" not in text:
        out.append(("C11", f"{TOKEN_WORKFLOW}: kein Zeitplan – eine Erneuerung, die nur "
                           "von Hand läuft, ist keine Erneuerung."))
    if "pinterest_token.py --refresh" not in text:
        out.append(("C11", f"{TOKEN_WORKFLOW}: erneuert den Zugang nicht über "
                           "`pinterest_token.py --refresh`."))
    if "data/pinterest_tokens.enc" not in text:
        out.append(("C11", f"{TOKEN_WORKFLOW}: sichert den rotierten Refresh-Token nicht "
                           "(`data/pinterest_tokens.enc`) – nach 60 Tagen ist der Kanal "
                           "trotz Automatik tot."))
    if "issue close" not in text:
        out.append(("C11", f"{TOKEN_WORKFLOW}: kein Selbstheilungs-Pfad – ein erledigter "
                           "Befund muss sein Issue selbst schließen."))
    if "--selftest" not in text:
        out.append(("C11", f"{TOKEN_WORKFLOW}: fasst Tokens ohne vorherigen Selbsttest an "
                           "(Sabotage-Schutz fehlt)."))
    return out


def c12_label_guarantee(workflow_texts):
    """C12: Ein Melder, der am Melden scheitert, ist schlimmer als kein Melder.

    `gh issue create --label X` schlägt mit HTTP 422 fehl, wenn X im Repository
    nicht existiert. Genau das hat den Pinterest-Watchdog am 07.09.2026 rot
    laufen lassen (#209) – und das Fehler-Alerting öffnete daraufhin ein Issue
    über das Issue, das nicht geschrieben werden konnte.
    """
    out = []
    for path, raw in sorted(workflow_texts.items()):
        rel = os.path.basename(path)
        # Kommentarzeilen raus: In den Kommentaren stehen Beispielbefehle (auch
        # dieser Regel), die sonst als echte Issue-Erzeugung gezählt würden.
        raw = "\n".join(l for l in raw.splitlines()
                         if not l.lstrip().startswith("#"))
        text = re.sub(r"\\\s*\n\s*", " ", raw)          # Zeilenfortsetzungen
        labels = set()
        for m in re.finditer(r"gh issue create[^\n]*", text):
            labels |= {l.strip("\"'`,;") for l in re.findall(r"--label\s+(\S+)", m.group(0))}
        for m in re.finditer(r"labels:\s*\[([^\]]*)\]", text):
            labels |= {l.strip().strip("\"'") for l in m.group(1).split(",") if l.strip()}
        for label in sorted(l for l in labels if l):
            # `--label "$GOV_LABEL"` und `--label governance` sollen beide
            # zum passenden `gh label create` finden – deshalb der nackte Kern.
            var = label.strip('${} "\'')
            pattern = r'gh label create\s+["\']?\$?\{?' + re.escape(var)
            created = (re.search(pattern, text)
                       or re.search(r"issues\.createLabel", text))
            if not created:
                out.append(("C12", f"{rel}: erzeugt Issues mit Label `{label}`, legt es aber "
                                   "nie an (`gh label create … --force`). Fehlt das Label im "
                                   "Repo, scheitert die Meldung mit HTTP 422 (#209)."))
    return out


def c13_proof_integrity(workflow_texts, auth_text=""):
    """C13: Ein Nachweis ohne Probe ist eine Behauptung (#219, 08.09.2026).

    Drei Workflows riefen `secrets_age_guard.py --verify-only PINTEREST_ACCESS_TOKEN`
    OHNE `--verify` auf – es lief nie eine Live-Probe, und das Lagebild stand
    monatelang auf `unverified`. Dazu: Nur die Token-Wache darf den Refresh-
    Token proaktiv rotieren (sonst Kollision), und die Autorisierungs-URL muss
    die echten v5-Scopes anfordern (`read_ads` gibt es nicht; ohne
    `user_accounts:read` antwortet die Broker-Probe /v5/user_account mit 403).
    """
    out = []
    for path, raw in sorted(workflow_texts.items()):
        rel = os.path.basename(path)
        text = "\n".join(l for l in raw.splitlines() if not l.lstrip().startswith("#"))
        text = re.sub(r"\\\s*\n\s*", " ", text)
        for m in re.finditer(r"secrets_age_guard\.py([^\n]*)--verify-only\s+PINTEREST_ACCESS_TOKEN", text):
            if not re.search(r"(^|\s)--verify(\s|$)", m.group(1) + " "):
                out.append(("C13", f"{rel}: prüft den Pinterest-Nachweis mit `--verify-only`, "
                                   "aber ohne `--verify` – es läuft keine Live-Probe, die Wache "
                                   "bleibt `unverified` (#219)."))
        if rel == TOKEN_WORKFLOW and "PINTEREST_TOKEN_WACHE" not in text:
            out.append(("C13", f"{rel}: setzt `PINTEREST_TOKEN_WACHE` nicht – der Broker rotiert "
                               "dann nie proaktiv, der Access-Token stirbt am 30. Tag."))
        if rel != TOKEN_WORKFLOW and re.search(r"PINTEREST_TOKEN_WACHE:\s*[\"']?(1|true|yes|ja)", text):
            out.append(("C13", f"{rel}: gibt sich als Token-Wache aus – zwei Rotierer entwerten "
                               "sich gegenseitig den Refresh-Token."))
    if auth_text:
        m = re.search(r"^DEFAULT_SCOPES\s*=\s*[\"']([^\"']+)[\"']", auth_text, re.M)
        scopes = set(m.group(1).replace(" ", ",").split(",")) if m else set()
        if not m:
            out.append(("C13", "scripts/pinterest_auth.py: keine `DEFAULT_SCOPES` – die "
                               "Autorisierungs-URL ist nicht prüfbar."))
        else:
            bad = [sc for sc in scopes if not re.fullmatch(r"[a-z_]+:(read|write)(_secret)?", sc)]
            if bad:
                out.append(("C13", "scripts/pinterest_auth.py: ungültige v5-Scopes "
                                   f"{sorted(bad)} – Pinterest bricht die Autorisierung ab."))
            for need in ("pins:write", "boards:read", "user_accounts:read"):
                if need not in scopes:
                    out.append(("C13", f"scripts/pinterest_auth.py: Scope `{need}` fehlt – "
                                       + ("die Broker-Probe /v5/user_account liefert 403."
                                          if need == "user_accounts:read"
                                          else "ohne ihn kann der Bot nicht pinnen.")))
    return out


def c9_leak_wache(texts):
    """C9: Findet Zugangs-Material im Klartext in Reports und data/*.json.

    Rückgabe sind ausschließlich BEFUNDE (Dateiname + Muster-Label) – nie der
    gefundene Wert selbst. Die Funktion hieß bis 05.10.2026 `c9_secret_leak`;
    allein dieser Name machte ihren Rückgabewert für CodeQL
    (`SensitiveFunctionCall`) zu „sensiblen Daten“ und damit jede Ausgabe des
    Vertragsberichts zum Klartext-Logging-Befund (Alert #78). Siehe
    CODE-SCANNING-ALERT-78-DAUERHEILUNG-PREMIUM-2026-10-05.md.
    """
    out = []
    for name, text in texts.items():
        for pattern, label in LEAK_CHECK_PATTERNS:
            if re.search(pattern, text):
                out.append(("C9", f"{name}: {label} – Report/Ausgabe dichtet etwas nicht ab."))
    return out


# ------------------------------------------------------------------ Ausführung

def c14_alarm_routing(wflows, script_texts, root=BLOG_DIR):
    """C14: Jeder Alarm hat einen Besitzer, eine Kadenz und einen Schließpfad.

    Auslöser (#272, 12.09.2026): Der Bot-Watchdog kannte nur EINEN Meldeweg.
    Ein Befund, den ausschließlich ein Mensch heilen kann (totes Pinterest-
    Token → OAuth im Browser), lief als „Problem mit der Content-
    Automatisierung" durchs Haus – und weil der automatische Schließpfad
    „grün melden" voraussetzte, das Grün aber am Menschen hing, konnte das
    Ticket NIE zugehen: #251 → #272 → täglich ein neues Gesicht. Ein Melder
    ohne Besitz und ohne Schließpfad ist ein Dauerläufer, kein Melder.

    Geprüft wird dreierlei: der Router existiert und verhält sich richtig,
    der Watchdog meldet ausschließlich über ihn, und menschliche Befunde
    kommen niemals in den Automations-Kanal.
    """
    out = []
    router = script_texts.get("alert_router.py", "")
    watchdog = script_texts.get("bot_watchdog.py", "")
    rel = "bot-watchdog.yml"
    raw = ""
    for path, text in wflows.items():
        if os.path.basename(path) == rel:
            raw = text
    text = "\n".join(l for l in raw.splitlines() if not l.lstrip().startswith("#"))

    # a) Der Router existiert und trägt die vier tragenden Teile.
    if not router.strip():
        out.append(("C14", "scripts/alert_router.py fehlt – ohne ihn gibt es keinen "
                           "Besitzer, keine Kadenz und keinen Schließpfad (#272)."))
    else:
        for needle in ("def plan_generic(", "def plan_channels(", "def tier_for_age(",
                       "class Finding"):
            if needle not in router:
                out.append(("C14", f"scripts/alert_router.py: `{needle}` fehlt – die "
                                   "Router-Logik ist nicht vollständig prüfbar."))

    # b) Der Watchdog meldet über den Router – nicht mit eigenem gh-Aufruf.
    if raw:
        if "--route" not in text:
            out.append(("C14", f"{rel}: kein `bot_watchdog.py --route` – die Meldung läuft "
                               "am Alarm-Router vorbei (Rückfall in den Dauer-Alarm)."))
        if re.search(r"gh issue create", text) and GENERIC_LABEL in text:
            out.append(("C14", f"{rel}: erzeugt Issues mit eigenem `gh issue create` im "
                               f"Kanal `{GENERIC_LABEL}` – Besitz und Kadenz liegen damit "
                               "wieder im YAML statt im Router (#272-Regression)."))

    # c) Verhalten: Besitzer-Trennung + kein Ticket für Mensch-Befunde.
    if watchdog.strip():
        try:
            sys.path.insert(0, os.path.join(root, "scripts"))
            import alert_router as ar
            import bot_watchdog as bw
            mensch = bw._f("pinterest-token", "Token tot", owner="human",
                           channel="pinterest-token")
            maschine = bw._f("cadence", "Kadenz", severity="P1", owner="auto")
            m, h = bw.split_findings([mensch, maschine])
            if len(m) != 1 or len(h) != 1:
                out.append(("C14", "scripts/bot_watchdog.py: split_findings trennt "
                                   "Maschinen- und Menschen-Befunde nicht sauber."))
            decision = ar.plan_generic([mensch], None,
                                       datetime.datetime.now(datetime.timezone.utc))
            if decision.action != "none":
                out.append(("C14", "scripts/bot_watchdog.py: ein menschlicher Befund öffnet "
                                   "das Automations-Ticket – genau die Sackgasse aus #272."))
            offen = ar.IssueRef(number=1,
                                created_at=datetime.datetime.now(datetime.timezone.utc)
                                - datetime.timedelta(days=3))
            if ar.plan_generic([mensch], offen,
                               datetime.datetime.now(datetime.timezone.utc)).action != "close":
                out.append(("C14", "scripts/bot_watchdog.py: ein offenes Automations-Ticket "
                                   "ohne maschinellen Befund wird nicht geschlossen – "
                                   "Schließpfad fehlt (#272)."))
        except Exception as exc:  # Import/Logikfehler sind ein Befund, kein Absturz
            out.append(("C14", f"Alarm-Routing nicht prüfbar: "
                               f"{exc.__class__.__name__}: {exc}"))
    return out



# Wer den Bestand bei JEDEM Aufruf umschreibt (kein Heil-Flag noetig), und wer als
# Laeufer --fix an Kinder weitergibt. Die Listen sind Ergebnis des Audits vom
# 15.09.2026 (alle 165 Skripte nackt und mit --selftest in einer Arbeitskopie,
# gezaehlt nur content/, layouts/, assets/, static/) – bei neuen Workflow-Heilern
# greift Klausel (b) automatisch, die Listen muessen nur bei Befund nachziehen.
HEILER_NACKT = ["fix_spaces.py"]
KETTEN_LEITER = ["blog_doctor.py"]
RE_C15_SCHREIBT = re.compile(r"""open\([^)\n]{0,90}["']w["']|\.write_text\(""")
RE_C15_BEWEIS = re.compile(r"""["']--selftest["']""")
RE_C15_TROCKEN = re.compile(r"""(?m)^\s*(?:dry|dry_run|DRY|DRY_RUN)\s*=[^\n]*"""
                            r"""(?:--selftest|--check|trocken\()|def\s+trocken\(""")
RE_C15_FIX_WEITER = re.compile(r"""kinder_args|child_args|append\(["']--fix["']\)""")


def c15_proof_not_healing(script_texts, wflows):
    """C15: Beweisen ist nicht Heilen.

    Ausloeser (15.09.2026, ohne Ticket – Selbstfund beim Haerten der Kette): Ein
    Prueflauf, der nebenbei heilt, veraendert die Messgroesse, die er pruefen will,
    und sein Ergebnis haengt von der Aufrufreihenfolge ab. Zwei Faelle im Haus:
      * `blog_doctor.py --selftest` leitete DRY nur aus `--dry-run` ab, `kinder_args()`
        zog `--fix` nur im Dry-Run ab – der Selbsttest heilte die ganze Kette und
        legte 13 Artikel um, die der Bericht als „unangetastet" ausgab.
      * `fix_spaces.py` kannte keinen Beweispfad: jedes unbekannte Flag (auch
        `--selftest`) las es als Heilauftrag – 4 Artikel, 8 Korrekturen.
    Der Satz „schreibt bei unbekanntem Flag" wurde empirisch erhoben, nicht statisch
    klassifiziert: eine statische Heil-Schalter-Zaehlung meldete 72 „riskante"
    Skripte, real war es eines (im Haus hetieren --fix, --apply, --live, args.fix und
    „--fix in argv" gleichermassen). Die drei Klauseln sind deshalb eng und beweisbar;
    die Laufzeit-Kopie bleibt der Grundwahrheits-Beweis.
    """
    out = []
    for name in HEILER_NACKT:
        src = script_texts.get(name, "")
        if not src:
            out.append(("C15", f"scripts/{name}: fehlt – die Nacktheiler-Liste muss nach "
                              f"dem nächsten Audit neu gelesen werden."))
            continue
        if not RE_C15_SCHREIBT.search(src):
            out.append(("C15", f"scripts/{name} steht als Nacktheiler, schreibt aber nichts "
                              f"mehr – Liste prüfen."))
            continue
        if not RE_C15_BEWEIS.search(src):
            out.append(("C15", f"scripts/{name} schreibt den Bestand bei jedem Aufruf und hat "
                              f"keinen `--selftest`: Prüfen und Heilen sind nicht zu "
                              f"unterscheiden."))
        elif not RE_C15_TROCKEN.search(src):
            out.append(("C15", f"scripts/{name}: `--selftest` ist nicht als Trockenlauf "
                              f"geführt – der Beweislauf heilt, was er prüfen soll."))
    for pfad, text in sorted(wflows.items()):
        for zeile in text.splitlines():
            code = zeile.strip()
            if code.startswith("#"):
                continue
            m = re.search(r"""scripts/(fix_[a-z0-9_]+\.py)\b""", code)
            if not m:
                continue
            nach = code[code.index(m.group(1)) + len(m.group(1)):].split("||")[0].split("&&")[0]
            if "--" in nach:
                continue                    # Aufruf mit Schalter – keine Nack-Heilung
            name = m.group(1)
            src = script_texts.get(name, "")
            if not src or not RE_C15_SCHREIBT.search(src):
                continue
            if not RE_C15_BEWEIS.search(src):
                out.append(("C15", f"{pfad}: ruft scripts/{name} ohne Schalter auf (heilt "
                                   f"dabei), und das Skript weist keinen `--selftest` aus – "
                                   f"ein Kontrollauftrag ist hier nicht möglich."))
    for name in KETTEN_LEITER:
        src = script_texts.get(name, "")
        if src and RE_C15_FIX_WEITER.search(src) and not RE_C15_TROCKEN.search(src):
            out.append(("C15", f"scripts/{name} gibt `--fix` an seine Kinder weiter, ohne "
                              f"`--selftest` als Trockenlauf zu führen – der Selbsttest "
                              f"heilt die Kette."))
    return out


# --- C16: Wache-Herzschlag (Lebenszeichen != Befund, Ursache #281) ----------
# Auslöser (15.09.2026, Ticket #281): Der Bot-Watchdog meldete „Integritäts-Wache
# schweigt: State 64 h alt" – obwohl die Wache jeden Tag fehlerfrei lief. Das
# Gate schrieb seinen Zustand „konvergent" (nur bei geändertem Befund), der
# Zeitstempel fror an ruhigen Tagen ein, und genau dieser Zeitstempel war die
# Frische-Prüfung. Ein Befund-Zeitstempel beweist keinen Lauf.
# Die Regel prüft beide teuren Fehlerrichtungen: ein Lebenszeichen darf keinen
# Deploy auslösen (Queue-Belastung, Audit F1), ein Site-Pfad darf nie als
# deploy-irrelevant durchrutschen (unveröffentlichter Artikel).
RE_C16_LAUFEVIDENZ = re.compile(r"""workflow_run_evidence\(""")
RE_C16_ESKALATION = re.compile(r"""AFFILIATE_STATE_ESCALATE_HOURS\s*=""")
RE_C16_STATE_ONLY = re.compile(r"""STATE_ONLY='([^']+)'""")
C16_LEBENSZEICHEN = (".affiliate_integrity_state.json", "AFFILIATE-INTEGRITY-REPORT.md")
C16_SITE_PFADE = ("content/posts/2026-09-15-beispiel/index.md",
                  "layouts/_default/baseof.html", "assets/css/extended/custom.css",
                  "static/images/cover.jpg", "hugo.toml")


def c16_heartbeat(deploy_text, script_texts):
    """C16: Ein Lebenszeichen ist kein Inhalt – ein Befund kein Lebenszeichen.

    Drei Klauseln, jede mit einer echten Fehlerrichtung aus #281:
      (a) Der Watchdog belegt die Frische AUCH über fehlerfreie Läufe
          (`workflow_run_evidence`) und kennt eine Eskalationsgrenze fuer den
          Fall, dass der Nachweis dauerhaft nicht im Repo landet.
      (b) Der Lebenszeichen-Pfad ist in der Deploy-Negativliste, und die
          Negativliste laesst keinen Site-Pfad durch (beide Richtungen).
      (c) Der Herzschlag-Beweis laeuft in der Governance mit: `affiliate_
          integrity_gate.py` steht in GUARDS, sein `--selftest` friert ein,
          dass ein zweiter Lauf mit gleichem Befund den Zeitstempel erneuert.
    """
    out = []
    watchdog = script_texts.get("bot_watchdog.py", "")
    if not watchdog:
        out.append(("C16", "scripts/bot_watchdog.py fehlt – die Frische der Affiliate-"
                           "Wache ist nicht prüfbar."))
    else:
        if not RE_C16_LAUFEVIDENZ.search(watchdog):
            out.append(("C16", "scripts/bot_watchdog.py: keine Lauf-Evidenz "
                               "(`workflow_run_evidence`) – die Frische der Wache hinge "
                               "wieder allein an einem Zeitstempel (#281)."))
        if not RE_C16_ESKALATION.search(watchdog):
            out.append(("C16", "scripts/bot_watchdog.py: keine Eskalationsgrenze fuer den "
                               "Herzschlag (`AFFILIATE_STATE_ESCALATE_HOURS`) – ein "
                               "dauerhaft fehlender Nachweis bliebe unsichtbar."))
    m = RE_C16_STATE_ONLY.search(deploy_text or "")
    if not m:
        out.append(("C16", "deploy.yml: STATE_ONLY-Negativliste fehlt – ein Lebenszeichen "
                           "würde einen vollen Deploy (inkl. Vertonung) auslösen."))
    else:
        try:
            rx = re.compile(m.group(1))
        except re.error as exc:
            out.append(("C16", f"deploy.yml: STATE_ONLY-Muster ist kein gültiger Ausdruck ({exc})."))
            rx = None
        if rx is not None:
            for pfad in C16_LEBENSZEICHEN:
                if not rx.match(pfad):
                    out.append(("C16", f"deploy.yml: `{pfad}` gilt als deploy-relevant – ein "
                                       f"Lebenszeichen darf keinen Livegang auslösen (#281)."))
            for pfad in C16_SITE_PFADE:
                if rx.match(pfad):
                    out.append(("C16", f"deploy.yml: `{pfad}` gilt als deploy-irrelevant – ein "
                                       f"Site-Pfad darf nie still übersprungen werden."))
    if "affiliate_integrity_gate.py" not in GUARDS:
        out.append(("C16", "scripts/affiliate_integrity_gate.py steht nicht in GUARDS – der "
                           "Herzschlag-Selbsttest (C6) läuft in keiner Governance-Prüfung."))
    return out


def c17_pinterest_duplicate_guard(script_texts, wflows, root=BLOG_DIR):
    """C17: Pinterest-Duplikate (P4) sind ein Spam-Signal – der Guard muss existieren
    und in den relevanten Workflows laufen (Watchdog + Content-Engine).

    Hintergrund #305: Zwei Artikel mit identischer pin_description führten zum
    Issue "Pinterest-Check: Probleme gefunden". Der Guard heilt Duplikate
    deterministisch und ist idempotent. Ohne ihn kehrt das Spam-Risiko zurück.
    """
    out = []
    guard_path = os.path.join(root, "scripts", "pinterest_duplicate_guard.py")
    if not os.path.exists(guard_path):
        out.append(("C17", "scripts/pinterest_duplicate_guard.py fehlt – kein Schutz gegen DUPLIKAT-Description (P4) (#305)."))
        return out
    guard_text = script_texts.get("pinterest_duplicate_guard.py", "")
    if "_unique_desc" not in guard_text or "_unique_title" not in guard_text:
        out.append(("C17", "pinterest_duplicate_guard.py: Unique-Generator fehlt – Duplikate würden nicht geheilt."))
    # Workflows prüfen
    watchdog = ""
    for p, txt in wflows.items():
        if "pinterest-watchdog" in p:
            watchdog = txt
            break
    if watchdog and "pinterest_duplicate_guard" not in watchdog:
        out.append(("C17", "pinterest-watchdog.yml: ruft pinterest_duplicate_guard nicht auf – Duplikate würden erst spät erkannt (#305)."))
    engine = ""
    for p, txt in wflows.items():
        if "content-engine-v2" in p:
            engine = txt
            break
    if engine and "pinterest_duplicate_guard" not in engine:
        out.append(("C17", "content-engine-v2.yml: ruft pinterest_duplicate_guard nicht auf – neue Artikel könnten mit Duplikat live gehen (#305)."))
    return out


# --- C19: Release-Scorecard – die SSOT der Produktionswahrheit -------------
RELEASE_SSOT = os.path.join("data", "release_scorecard.yaml")
RELEASE_ENGINE = "release_scorecard.py"


def c19_release_ssot(script_texts, root=BLOG_DIR):
    """C19: Die Produktionswahrheit ist deklariert, deckungsgleich und versiegelt.

    Auslöser (03.10.2026, Audit-Befund 10 „Der Produktionsprozess ist sehr
    komplex“): Das Repo hat viele Gates, Reports, Zustandsdateien und Wachen –
    aber niemand konnte auf einen Blick sagen, welche Checks veröffentlichen
    blockieren, welche nur warnen, wer bei fachlichen Konflikten entscheidet
    und ob die VERÖFFENTLICHTE Version wirklich die geprüfte ist. Die Antwort
    ist die Release-Scorecard (scripts/release_scorecard.py) mit ihrer
    deklarativen SSOT (data/release_scorecard.yaml).

    Dieser Vertrag verhindert die drei Arten, wie eine solche Wahrheit
    still verrotet:
      a) SSOT fehlt/unvollständig → die Sicht erfindet ihre eigene Wahrheit.
      b) Eine harte Publish-Gate-Familie ist nicht (mehr) als blockierend
         deklariert → die Scorecard verschweigt live blockierende Gates
         (Scheingrün in Reinform, vgl. die „Wache, die eine Blockade nur
         versprach“, 02.10.2026).
      c) Die Engine misst nicht (mehr) über die Publish-Gate-Collectoren →
         zwei Messregeln, zwei Ampeln (Lektion „Themen haben zwei Bahnen“).
    """
    out = []
    engine = script_texts.get(RELEASE_ENGINE, "")
    if not engine.strip():
        out.append((f"C19", f"scripts/{RELEASE_ENGINE} fehlt – die Produktions-"
                             "wahrheit (Befund 10) hat keine Engine."))
        return out
    ssot_pfad = os.path.join(root, RELEASE_SSOT)
    if not os.path.isfile(ssot_pfad):
        out.append((f"C19", f"{RELEASE_SSOT} fehlt – ohne deklarierte Wahrheit "
                             "(blockiert/warnt, Besitz, Eskalation) ist die "
                             "Scorecard eine Sicht, die lügt."))
        return out

    sys.path.insert(0, os.path.join(root, "scripts"))
    try:
        import release_scorecard as rs  # noqa: PLC0415
    except Exception as exc:  # noqa: BLE001 – Importfehler ist ein Befund
        out.append((f"C19", f"scripts/{RELEASE_ENGINE} nicht importierbar: {exc}"))
        return out

    try:
        ssot = rs.ssot_laden(Path(ssot_pfad))
    except Exception as exc:  # noqa: BLE001 – Konfigurationsfehler ist ein Befund
        out.append((f"C19", f"{RELEASE_SSOT} unzulässig: {exc}"))
        ssot = None
    if ssot is not None:
        # Das Prüfdatum der Mensch/Maschine-Matrix wird gegen HEUTE gemessen –
        # aber nur hier, im Produktionslauf. Der Selbsttest ruft
        # `ssot_pruefen` ohne Datum und prüft damit die Form (uhrfest, sonst
        # stirbt er an der vorgestellten Uhr der Uhr-Probe).
        fehler = rs.ssot_pruefen(ssot, datetime.date.today())
        for f in fehler:
            out.append((f"C19", f"{RELEASE_SSOT}: {f}"))
        # Frage 3–6 brauchen einen Ort mit Antworten, nicht nur Checks.
        for block in ("eskalation", "falschpositive", "freigabeprozess", "siegel"):
            if block not in ssot:
                out.append((f"C19", f"{RELEASE_SSOT}: Block `{block}` fehlt – die "
                                    "Antworten auf die sechs Fragen der "
                                    "Produktionswahrheit müssen deklariert sein."))
        # Ausnahmen: Pflichtfelder + nicht ausnehmbare Checks (Frage 4).
        heute = datetime.date.today()
        try:
            rs.ausnahmen_aufbereiten(ssot, heute)
        except rs.KonfigurationsFehler as exc:
            out.append((f"C19", f"{RELEASE_SSOT}: unzulässige Ausnahme – {exc}"))

    # c) Die Engine muss über die Publish-Gate-Collectoren messen (Quelltext-
    #    Vertrag, gespiegelt in scripts/tests/test_release_scorecard.py).
    #    Editorial-Familie: erlaubt ist auch der Direktaufruf der Messfunktion
    #    `editorial_review_gate.evaluate_path` – genau das ruft die Collector-
    #    Funktion des Publish-Gates intern auf (keine zweite Messregel).
    for collector in ("check_length_failures", "seo_audit_failures",
                      "affiliate_profi_failures", "affiliate_integrity_failures",
                      "affiliate_intent_failures", "offenlegung_failures",
                      "title_integrity_failures", "keyword_failures",
                      "readability_failures", "textverstaendnis_failures"):
        if f"publish_gate.{collector}" not in engine and f".{collector}(" not in engine:
            out.append((f"C19", f"scripts/{RELEASE_ENGINE}: misst nicht über "
                                f"`publish_gate.{collector}` – eine zweite "
                                "Messregel wäre eine zweite Ampel."))
            break
    editorial_ueber_collector = "publish_gate.editorial_review_failures" in engine
    editorial_ueber_messfunktion = ("editorial_review_gate" in engine
                                    and "evaluate_path(" in engine)
    if not (editorial_ueber_collector or editorial_ueber_messfunktion):
        out.append((f"C19", f"scripts/{RELEASE_ENGINE}: misst nicht über "
                            "`publish_gate.editorial_review_failures` oder "
                            "`editorial_review_gate.evaluate_path` – eine zweite "
                            "Messregel wäre eine zweite Ampel."))
    if "DRY_RUN = True" not in engine:
        out.append((f"C19", f"scripts/{RELEASE_ENGINE}: erzwingt keinen Beweislauf "
                            "(publish_gate.DRY_RUN = True fehlt) – die Scorecard "
                            "dürfte nebenbei heilen (C15-Verstoß)."))
    if RELEASE_ENGINE not in GUARDS:
        out.append((f"C19", f"scripts/{RELEASE_ENGINE} steht nicht in GUARDS – ihr "
                            "Selbsttest läuft nicht im vertraglichen Minimum (C6)."))
    return out


# --- C20: Lesbarkeits-Vertrag + Deploy-Hysterese (Governance-Report #585) ---
# Auslöser (05.10.2026, #585): Zwei Befunde, eine gemeinsame Bauart – eine Wache
# meldete etwas, das ein anderer Teil der Kette hätte verhindern bzw. gar nicht
# erst als Fehler werten dürfen.
#   · Lesbarkeit: 9 Live-Artikel lagen unter dem Bestands-Floor (55), der Ø unter
#     dem Ziel (62). Möglich war das, weil das Publish-Tor NUR den zusammen-
#     gesetzten Score (< 75) prüfte. Ein Flesch von 47 kostet dort 20 Punkte –
#     zu wenig, um zu blocken. Die Bestands-Wache durfte also hinterher melden,
#     was das Tor vorher durchgelassen hat. Eine Wache ohne Tor ist ein Protokoll.
#   · Live-Konsistenz: Die Live-Wache lief im selben Lauf, in dem veröffentlicht
#     wurde, und wertete die Laufzeit von Build + Pages-Deploy + CDN als Drift.
#     Dauer-Rot ohne Handlung ist Alarm-Müdigkeit.
# Beide Reparaturen sind strukturell und müssen strukturell verteidigt werden:
# das Tor darf die Flesch-Schwelle nicht wieder verlieren, die Schwelle muss die
# importierte SSOT bleiben (nie eine Kopie), das Deploy-Fenster muss endlich und
# konfigurierbar sein, und sein Hinweis-Code darf nie ein Issue erzeugen.
def c20_lesbarkeit_und_hysterese(script_texts, gate_text):
    out = []
    pg = script_texts.get("publish_gate.py", "")
    rc = script_texts.get("readability_check.py", "")
    lp = script_texts.get("live_policy_guard.py", "")
    if not pg or not rc or not lp:
        out.append(("C20", "publish_gate.py / readability_check.py / "
                           "live_policy_guard.py nicht lesbar – der Vertrag ist "
                           "nicht prüfbar."))
        return out

    # a) Das Publish-Tor prüft die Flesch-Schwelle, nicht nur den Score.
    start = pg.find("def readability_failures(")
    ende = pg.find("\ndef ", start + 1) if start >= 0 else -1
    block = pg[start:ende] if start >= 0 and ende > start else ""
    if not block:
        out.append(("C20", "scripts/publish_gate.py: `readability_failures` fehlt – "
                           "ohne Collector gibt es kein Lesbarkeits-Tor (#585)."))
    else:
        if "NEW_FLESCH_MIN" not in block:
            out.append(("C20", "scripts/publish_gate.py: `readability_failures` prüft "
                               "`NEW_FLESCH_MIN` nicht – ein Artikel mit Flesch 47 "
                               "käme wieder durch das Tor und zöge den Bestand unter "
                               "das Ziel (#585)."))
        if "from readability_check import" not in block:
            out.append(("C20", "scripts/publish_gate.py: `readability_failures` "
                               "importiert die Schwelle nicht aus `readability_check` – "
                               "eine kopierte Zahl ist eine zweite Wahrheit (#585)."))
        if re.search(r"NEW_FLESCH_MIN\s*=", block):
            out.append(("C20", "scripts/publish_gate.py: definiert `NEW_FLESCH_MIN` "
                               "selbst – die Schwelle gehört in readability_check (SSOT)."))

    # b) Die Schwellen der SSOT bleiben, wo sie sind (Absenken = Sabotage).
    for name, mindest in (("AVG_TARGET", 62.0), ("NEW_FLESCH_MIN", 60.0)):
        m = re.search(rf"(?m)^{name}\s*=\s*([0-9.]+)", rc)
        if not m:
            out.append(("C20", f"scripts/readability_check.py: `{name}` fehlt – die "
                               "Lesbarkeits-SSOT ist nicht mehr auffindbar."))
        elif float(m.group(1)) < mindest:
            out.append(("C20", f"scripts/readability_check.py: `{name}` = {m.group(1)} "
                               f"liegt unter dem vertraglichen Mindestwert {mindest:g} – "
                               "ein abgesenktes Ziel heilt nichts, es misst nur anders."))
    # Der Bestands-Boden darf nicht AUFGEWEICHT werden – und nicht über die
    # Publish-Schwelle klettern (dann wäre der Bestand strenger als neue
    # Artikel: zwei Wahrheiten, #585). Die frühere Prüfung verbot das ANHEBEN
    # (> 55 = Befund) und zementierte damit ein Leck: der Bestand durfte unter
    # der Publish-Schwelle liegen, die er selbst verspricht. Am 09.11.2026
    # stand der Boden deshalb auf 55, während 59,7 im Bestand als „OK“ galt;
    # jetzt gilt FLOOR_MIN == NEW_FLESCH_MIN (60), gemessen 80/80 Artikel.
    m = re.search(r"(?m)^FLOOR_MIN\s*=\s*(.+)$", rc)
    ziel = re.search(r"(?m)^NEW_FLESCH_MIN\s*=\s*([0-9.]+)", rc)
    if not m:
        out.append(("C20", "scripts/readability_check.py: `FLOOR_MIN` fehlt."))
    else:
        wert = m.group(1).split("#")[0].strip()
        try:
            boden = float(wert)
        except ValueError:                       # FLOOR_MIN = NEW_FLESCH_MIN
            boden = float(ziel.group(1)) if ziel else None
        if boden is None:
            out.append(("C20", "scripts/readability_check.py: `FLOOR_MIN` ist an "
                               "keine Zahl gebunden – der Boden ist nicht prüfbar."))
        elif boden < 55.0:
            out.append(("C20", f"scripts/readability_check.py: `FLOOR_MIN` = {boden:g} "
                               "liegt unter dem dokumentierten Bestands-Boden 55 – "
                               "ein aufgeweichter Boden heilt nichts, er misst anders."))
        elif ziel and boden > float(ziel.group(1)):
            out.append(("C20", f"scripts/readability_check.py: `FLOOR_MIN` = {boden:g} "
                               f"liegt über der Publish-Schwelle {ziel.group(1)} – der "
                               "Bestand wäre strenger als neue Artikel (zwei Wahrheiten)."))

    # c) Das Deploy-Fenster ist endlich, konfigurierbar und läuft ab.
    if "GRACE_MIN" not in lp:
        out.append(("C20", "scripts/live_policy_guard.py: kein Deploy-Fenster "
                           "(`GRACE_MIN`) – die Wache wertet die Auslieferungszeit "
                           "wieder als Drift (#585)."))
    else:
        if "LIVE_POLICY_GRACE_MIN" not in lp:
            out.append(("C20", "scripts/live_policy_guard.py: das Deploy-Fenster ist "
                               "nicht über `LIVE_POLICY_GRACE_MIN` einstellbar."))
        m = re.search(r'LIVE_POLICY_GRACE_MIN["\']?,\s*["\']([0-9.]+)["\']', lp)
        if m and float(m.group(1)) > 180:
            out.append(("C20", f"scripts/live_policy_guard.py: Deploy-Fenster "
                               f"{m.group(1)} min ist zu groß – ein Fenster, das länger "
                               "offen steht als ein Deploy dauert, verdeckt echte Drift."))
    if "HYSTERESE_CODE" not in lp:
        out.append(("C20", "scripts/live_policy_guard.py: Hysterese-Hinweise tragen "
                           "keinen eigenen Code – sie liefen unter dem Namen des "
                           "Fehlers, den sie gerade ausschließen."))
    if "deploy_hysterese" not in gate_text:
        out.append(("C20", "scripts/governance_gate.py: `deploy_hysterese` steht nicht "
                           "in der Ledger-Policy – ein Hinweis ohne Einstufung wird "
                           "entweder zum Issue oder zum blinden Fleck (#585)."))
    elif "INFO_AMBER" in gate_text:
        info = gate_text[gate_text.find("INFO_AMBER"):]
        info = info[:info.find("}") + 1]
        if "deploy_hysterese" not in info:
            out.append(("C20", "scripts/governance_gate.py: `deploy_hysterese` ist "
                               "nicht als INFO_AMBER eingestuft – die Deploy-Laufzeit "
                               "würde wieder ein Issue erzeugen."))
    return out

# --- C21: Maschinell eingefügte Sätze (Nachtrag zu #585, 05.10.2026) ---
# Auslöser: Die Keyword-Heilung schrieb „Mit dem richtigen Vorgehen lässt sich
# die gasrechnung senken um bis zu 15 % senken." in einen Live-Artikel – das
# Keyword gebeugt, kleingeschrieben und das Verb doppelt. Niemand hat es
# gesehen: Die Lesbarkeits-Wache misst Satz- und Wortlängen, keine Grammatik,
# und der Artikel stand mit Flesch 79 glänzend da. Eine Maschine, die Sätze in
# fremde Texte schreibt, kennt die Wortart des eingesetzten Keywords nicht –
# deshalb darf sie es NIE in eine Satzgrammatik einpassen (`.lower()`,
# Deklination, feste Schablonen mit Verb). Die Apposition nach Doppelpunkt
# (#585) war grammatisch sicher, erwies sich in elf und mehr Beiträgen aber
# als sichtbares Maschinenrauschen. Entscheidung zu #1691 (28.12.2026):
# Die Keyword-Heilung schreibt überhaupt keine Sätze mehr in den Fließtext.
# Sie entfernt nur noch Alt-Schablonen und plaintextige „im Check:"-Stempel
# (`entferne_schablonen` / `entferne_check_praefix`, idempotent), Dichte ist
# ein Audit-Befund wie der Einstieg seit #1688. Was trotzdem an Ruinen
# entsteht (etwa durch freie KI-Generierung), fängt R17 im Verständnis-Guard
# und im Publish-Gate ab.
def c21_maschinensaetze(script_texts):
    out = []
    ko = script_texts.get("keyword_optimizer.py", "")
    tg = script_texts.get("textverstaendnis_guard.py", "")
    pg = script_texts.get("publish_gate.py", "")
    if not ko or not tg or not pg:
        out.append(("C21", "keyword_optimizer.py / textverstaendnis_guard.py / "
                           "publish_gate.py nicht lesbar – der Vertrag ist nicht prüfbar."))
        return out
    start = ko.find("def heal_density(")
    ende = ko.find("\ndef ", start + 1) if start >= 0 else -1
    block = ko[start:ende] if start >= 0 and ende > start else ""
    if not block:
        out.append(("C21", "scripts/keyword_optimizer.py: `heal_density` fehlt."))
    else:
        if "entferne_schablonen" not in block and "SCHABLONEN_PRAEFIXE" not in ko:
            out.append(("C21", "scripts/keyword_optimizer.py: `heal_density` entfernt "
                               "keine Alt-Schablonen – die Reinigungs-SSOT "
                               "`entferne_schablonen` fehlt (#1691)."))
        if "insert" in block or "dichte_saetze" in block:
            out.append(("C21", "scripts/keyword_optimizer.py: `heal_density` setzt "
                               "wieder Sätze ein – seit #1691 gilt: nie einen Satz "
                               "in fremden Text schreiben, Dichte nur melden."))
    if "def entferne_check_praefix(" not in ko or "entferne_schablonen" not in ko:
        out.append(("C21", "scripts/keyword_optimizer.py: Die Stempel-Entfernung "
                           "(`entferne_check_praefix`/`entferne_schablonen`) fehlt – "
                           "„… im Check:“‑Vorspanne könnten erneut stehen bleiben."))
    for schablone in re.findall(r'"([^"]*\{kw\}[^"]*)"', ko):
        out.append(("C21", f"scripts/keyword_optimizer.py: Satzschablone „{schablone}“ "
                           "im Heiler – seit #1691 ist jede ({kw}-)Schablone "
                           "verboten, auch die Apposition."))
    if "R17-KEYWORD-KASUS" not in tg or "R17-KEYWORD-DOPPEL" not in tg:
        out.append(("C21", "scripts/textverstaendnis_guard.py: R17 (Keyword-Ruinen) "
                           "fehlt – kleingeschriebene Keyword-Substantive und doppelte "
                           "Verben blieben unsichtbar."))
    if "R17-KEYWORD-KASUS" not in pg or "R17-KEYWORD-DOPPEL" not in pg:
        out.append(("C21", "scripts/publish_gate.py: R17 steht nicht unter den harten "
                           "Regeln – eine Keyword-Ruine könnte erneut live gehen."))
    return out

# --- C22: Publikations-Vertrag auf der SCHREIB-Seite (WF-54C4/#607, 07.10.2026) ---
# Auslöser: Die KI-Heilung prüfte die STRUKTUR ihrer Änderung (Links, H2-Anzahl,
# Länge, Trennlinien) – aber nicht die Regeln, die über die Veröffentlichung
# entscheiden. Am 05.10.2026 um 22:20 UTC schrieb sie den Live-Artikel
# `2026-09-10-energie-update-…` von Flesch 68,7 auf 44,3 und fügte „In diesem
# Beitrag erfährst du …“ ein. Der nächste Deploy-Lauf (22:27 UTC) blockierte
# korrekt – Exit 1, roter Produktionsalarm WF-54C4, abgebrochener Deploy.
# Die Lehre aus #585 war „eine Wache ohne Tor ist ein Protokoll“; hier ist die
# Umkehrung: Ein Schreiber ohne Tor ist ein Blocker-Produzent. Der Vertrag V1–V3
# (scripts/publikations_vertrag.py) sitzt deshalb zwischen KI und Schreiben:
#   V1 Lesbarkeit  – importierte SSOT `readability_check.NEW_FLESCH_MIN`,
#                    keine zweite Zahl.
#   V2 Verständnis – nur NEUE harte Funde, Regelliste importiert aus
#                    `publish_gate.HARTE_REGELN` (dieselbe wie am Gate).
#   V3 Messbarkeit – nicht messbar heißt verworfen (fail-closed).
# Was hier bewacht wird, ist der Weg, nicht das Ergebnis: Wer den Aufruf
# entfernt, das Urteil weichzeichnet oder die Schwellen kopiert, verliert die
# Heilung, ohne dass ein Test rot würde – genau die Lücke, die #607 möglich
# machte.
def c22_publikations_vertrag(script_texts, root=BLOG_DIR):
    out = []
    vertrag = script_texts.get("publikations_vertrag.py", "")
    schreiber = script_texts.get("redaktions_standard.py", "")
    pg = script_texts.get("publish_gate.py", "")
    if not vertrag or not schreiber or not pg:
        out.append(("C22", "publikations_vertrag.py / redaktions_standard.py / "
                           "publish_gate.py nicht lesbar – der Vertrag ist nicht prüfbar."))
        return out

    # a) Der Selbsttest der Wache läuft im vertraglichen Minimum (C6).
    if "publikations_vertrag.py" not in GUARDS:
        out.append(("C22", "scripts/publikations_vertrag.py steht nicht in GUARDS – "
                           "sein Sabotage-Selbsttest liefe nicht in C6, und eine Wache, "
                           "die niemand verlangt, läuft irgendwann niemand mehr."))

    # b) Der Schreiber kennt den Vertrag und wendet ihn VOR dem Schreiben an.
    if "from publikations_vertrag import" not in schreiber:
        out.append(("C22", "scripts/redaktions_standard.py importiert den "
                           "Publikations-Vertrag nicht – die KI-Heilung schriebe wie am "
                           "05.10.2026 ungeprüft in Live-Artikel (#607)."))
    start = schreiber.find("def heal_article_ai(")
    ende = schreiber.find("\ndef ", start + 1) if start >= 0 else -1
    block = schreiber[start:ende] if start >= 0 and ende > start else ""
    if not block:
        out.append(("C22", "scripts/redaktions_standard.py: `heal_article_ai` fehlt – "
                           "ohne diese Funktion ist die KI-Strecke nicht prüfbar."))
    else:
        if "_vertrag_gruende(" not in block:
            out.append(("C22", "scripts/redaktions_standard.py: `heal_article_ai` ruft "
                               "`_vertrag_gruende` nicht auf – die KI-Änderung ginge ohne "
                               "Flesch-/R7-Prüfung in die Datei."))
        if "return None" not in block:
            out.append(("C22", "scripts/redaktions_standard.py: `heal_article_ai` verwirft "
                               "bei Verstoß nicht (kein `return None`) – der Vertrag wäre "
                               "eine Empfehlung statt einer Wache."))
    start = schreiber.find("def _vertrag_gruende(")
    ende = schreiber.find("\ndef ", start + 1) if start >= 0 else -1
    block = schreiber[start:ende] if start >= 0 and ende > start else ""
    if not block:
        out.append(("C22", "scripts/redaktions_standard.py: `_vertrag_gruende` fehlt – "
                           "die Vertragsprüfung ist nicht verdrahtet."))
    else:
        if "_vertrag_pruefe is None" not in block:
            out.append(("C22", "scripts/redaktions_standard.py: `_vertrag_gruende` kennt "
                               "den Fall „Vertrag nicht verfügbar“ nicht – ohne Import "
                               "wäre die Heilung stillschweigend freigegeben (fail-open)."))
        if "join_article(a[\"fm\"], neu_body)" not in block:
            out.append(("C22", "scripts/redaktions_standard.py: `_vertrag_gruende` misst "
                               "nicht den kanonischen Rohtext (`join_article(a[\"fm\"], "
                               "neu_body)`) – gemessen würde etwas anderes als das "
                               "Geschriebene."))

    # c) Der Vertrag selbst: Schwellen importiert, nicht kopiert; neue Funde nur
    #    als Differenz; Unmessbarkeit ein Verstoß.
    if "def pruefe(" not in vertrag:
        out.append(("C22", "scripts/publikations_vertrag.py: `pruefe(` fehlt."))
    if "readability_check.NEW_FLESCH_MIN" not in vertrag:
        out.append(("C22", "scripts/publikations_vertrag.py: benutzt nicht die importierte "
                           "Schwelle `readability_check.NEW_FLESCH_MIN` – eine zweite Zahl "
                           "wäre ein zweiter Maßstab (#585)."))
    if re.search(r"(?m)^NEW_FLESCH_MIN\s*=", vertrag):
        out.append(("C22", "scripts/publikations_vertrag.py: definiert `NEW_FLESCH_MIN` "
                           "selbst – die Schwelle gehört in readability_check (SSOT)."))
    if "parse_article" not in vertrag:
        out.append(("C22", "scripts/publikations_vertrag.py: nutzt nicht "
                           "`readability_check.parse_article` – eine Messung erst nach dem "
                           "Schreiben verhindert keinen Blocker."))
    if "publish_gate.HARTE_REGELN" not in vertrag:
        out.append(("C22", "scripts/publikations_vertrag.py: prüft das Textverständnis nicht "
                           "gegen die importierte Regelliste `publish_gate.HARTE_REGELN` – "
                           "Schreiber und Gate könnten verschiedene Regeln kennen (#607)."))
    if "check_article" not in vertrag:
        out.append(("C22", "scripts/publikations_vertrag.py: ruft den Verständnis-Detektor "
                           "`textverstaendnis_guard.check_article` nicht auf."))
    if "V3" not in vertrag:
        out.append(("C22", "scripts/publikations_vertrag.py: kein V3-Fall – „nicht "
                           "gemessen“ könnte als „freigegeben“ durchgehen (fail-open)."))

    # d) Die Gate-Seite bleibt die eine Quelle der harten Regeln.
    if not re.search(r"(?m)^HARTE_REGELN\s*=", pg):
        out.append(("C22", "scripts/publish_gate.py: `HARTE_REGELN` steht nicht auf "
                           "Modulebene – Schreiber und Gate hätten je eine eigene Liste."))
    start = pg.find("def textverstaendnis_failures(")
    ende = pg.find("\ndef ", start + 1) if start >= 0 else -1
    block = pg[start:ende] if start >= 0 and ende > start else ""
    if not block:
        out.append(("C22", "scripts/publish_gate.py: `textverstaendnis_failures` fehlt."))
    elif "HARTE_REGELN" not in block:
        out.append(("C22", "scripts/publish_gate.py: `textverstaendnis_failures` nutzt "
                           "nicht die SSOT `HARTE_REGELN` – die Blockade des Gates und die "
                           "Prüfung des Schreibers liefen auseinander."))

    # e) Der reale Vorfall bleibt als Beweismittel eingefroren (kein Nachbau).
    sim_dir = os.path.join(root, "scripts", "tests", "sim", "wf54c4")
    if "wf54c4" not in vertrag:
        out.append(("C22", "scripts/publikations_vertrag.py: die eingefrorene Vorfallprobe "
                           "WF-54C4 wird nicht mehr geladen."))
    for name in ("vorher.md", "nachher.md"):
        pfad = os.path.join(sim_dir, name)
        if not os.path.exists(pfad) or os.path.getsize(pfad) < 500:
            out.append(("C22", f"Vorfall-Material fehlt oder ist unbrauchbar: "
                               f"scripts/tests/sim/wf54c4/{name} – ohne den echten Text "
                               f"prüft der Vertrag nur gegen Nachbauten."))
    return out

# --- C18: Pflicht-Check-Vertrag (der Name im Branch-Schutz ist ein Vertrag) ---
# Auslöser (19.09.2026, Nachtrag zu #316 / PR #317): Das neue PR-Gate
# integrity-lock.yml meldete sich bei GitHub als Check „lock" – die Job-ID, weil
# der Job keinen Anzeigenamen trug. Unter genau diesem Namen wurde es als
# Pflicht-Check in ein Ruleset eingetragen … das keinen Ziel-Branch hatte
# (`include: []`): ein aktives Häkchen, das nichts schützte. Ein Pflicht-Check
# ist ein Vertrag zwischen Workflow-Datei und Repository-Einstellung, den keine
# Seite allein einhalten kann. Drei Fehlerrichtungen, alle still:
#   · Job umbenannt, Ruleset nicht: jeder PR wartet auf einen Check, der nie
#     berichtet („Expected") – main ist eingefroren.
#   · `paths`/`paths-ignore` am Trigger: für PRs ohne Treffer startet der
#     Workflow gar nicht – dasselbe Einfrieren, nur seltener und darum schwerer
#     zu finden (GitHub-Doku „Handling skipped but required checks").
#   · `if:` am Job oder `continue-on-error` am Gate-Schritt: ein übersprungener
#     bzw. verschluckter Pflicht-Check gilt GitHub als BESTANDEN – Scheingrün.
# Der Vertrag friert den Anzeigenamen deshalb als Konstante ein (eine Quelle für
# Workflow, Doku und die Live-Wache pflichtcheck_guard.py) und verlangt die Form,
# in der ein Pflicht-Check zuverlässig berichtet. Umbenennen bleibt möglich –
# aber nur bewusst: Konstante, Workflow und Ruleset im selben Atemzug
# (Runbook: docs/PFLICHT-CHECK-RUNBOOK.md).
PFLICHT_CHECK_WORKFLOW = "integrity-lock.yml"
PFLICHT_CHECK_NAME = "Integritäts-Siegel"
PFLICHT_CHECK_BRANCH = "main"
PFLICHT_CHECK_WACHE = "pflichtcheck_guard.py"
RE_PFLICHT_CHECK_SCHRITT = re.compile(r"integrity_guard\.py\s+--gate\b")

# --------------------------------------------------------------------------- #
#  DAUERZUSTAND – der dokumentierte Fall „Vertrag verletzt, aber nicht heilbar"
# --------------------------------------------------------------------------- #
# Was hier steht, ist kein Freispruch, sondern ein Protokoll. Der Pflicht-Check
# `Integritäts-Siegel` ist auf diesem Repo ohne Admin-Eingriff nicht erfüllbar:
# Rulesets darf nach C15 nur ein Mensch ändern, und kein Bot-Token dieses Hauses
# hat `administration:write`. Die Wache meldete deshalb seit 19.09. 23:09 UTC in
# JEDEM PR rot – und dieses Rot war nachweislich folgenlos: PR #327 wurde am
# 20.09.2026 um 15:43 UTC gemergt, obwohl der Check mit `FAILURE` endete
# (kein Pflicht-Check ⇒ keine Merge-Blockade). Ein Befund, der jede Woche
# dasselbe „Problem" meldet, das niemand im Repo heilen kann, ist kein
# Messinstrument, sondern Lärm (die Lehre aus #206/#272) – und Lärm ist teurer
# als der Fehler, weil echte rote Kreuze in der Gewohnheit untergehen.
#
# Option B statt Option A: Der Befund wird NICHT grün gewaschen. Die Wache läuft
# weiter, prüft weiter und zeigt das rote Kreuz im Log und in der Step-Summary –
# nur eingeordnet als BEKANNT (dokumentierter, befristeter Dauerzustand) statt
# als Vorfall. Die Erklärung gilt exakt für den festgestellten Befund auf dem
# festgestellten Zweig und nur bis `pruefung_bis`; danach – und bei jeder
# Abweichung davon – meldet die Wache wieder hart (Exit 1, ::error::). `--strict`
# stellt den alten Zähler für Admin-Sitzungen und Nachprüfungen wieder her.
#
# NACHTRAG 20.11.2026 (Highend-Nachzug): Die Belege sind auf den lebendigen
# Zustand nachgezogen (7 Regeln/3 Rulesets inkl. #24247857; Probing-Kontext
# meldet admin:true – die Aktivierung bleibt trotzdem separater Admin-Schritt
# nach C15 und wurde NICHT ausgeführt). Die Prüffrist bleibt Menschen-Entscheidung
# (2026-12-31); die Frist-Wache `pflichtcheck_guard.py --frist-report` mahnt im
# Wochen-Governance-Lauf, bevor sie abläuft.
PFLICHT_CHECK_DAUERZUSTAND = {
    "zweck": "Pflicht-Check `Integritäts-Siegel` wird von `main` nicht verlangt und "
             "kann im Repo nicht eingetragen werden: Rulesets ändern ist Admin-Aufgabe (C15).",
    "check": PFLICHT_CHECK_NAME,
    "branch": PFLICHT_CHECK_BRANCH,
    "urteil_erwartet": "UNGESCHUETZT",
    "festgestellt": "2026-09-19",          # erster roter Vertragsschritt (19.09. 23:09:30 UTC)
    "dokumentiert": "2026-09-20",          # Entscheidung Frank: Zustand ablegen statt Alarm drehen
    "pruefung_bis": "2026-12-31",          # danach meldet die Wache wieder als Vorfall
    "belege": {
        "branch-schutz": "GET /repos/frank-hartung/franksfinanzcheck-blog/rules/branches/main "
                         "(Nachprüfung 20.11.2026; Erstnachprüfung 20.09.2026) → 7 Einträge: "
                         "deletion + non_fast_forward aus Ruleset #23710849, deletion + "
                         "non_fast_forward + required_linear_history aus Ruleset #24247857 "
                         "(„Premium-Schutz für main“, aktiv seit 30.09.2026) sowie deletion + "
                         "non_fast_forward aus Ruleset #23705980; kein `required_status_checks`, "
                         "keine `pull_request`-Regel",
        "keine-admin-rechte": "Der PR-Gate läuft mit `github.token` (`permissions: contents: read`) – "
                              "kein administration:write, PUT auf ein Ruleset ist diesem Token "
                              "verwehrt. Nachprüfung 20.11.2026: der für Repository-Analysen "
                              "genutzte Probing-Kontext meldet `permissions: admin:true` – die "
                              "Aktivierung bleibt trotzdem ein ausdrücklich separater Admin-Schritt "
                              "(C15) und wurde nicht ausgeführt",
        "kein-merge-blocker": "PR #327 ist am 20.09.2026 15:43 UTC trotz Check-Konclusion "
                               "FAILURE gemergt (Merge-Commit 4b91938, Run 35520108131) – das "
                               "rote Kreuz hält nachweislich keinen Merge auf",
        "harter-stopp": "Schritte 4 und 5 desselben Laufs sind grün "
                        "(`integrity_guard.py --gate`: 55 Kerndateien == signierter Stand, "
                        "Nachprüfung 20.11.2026; am 20.09.2026 waren es 43) – "
                        "der Sabotage-Schutz läuft und meldet Drift, er blockiert nur nicht",
    },
    "runbook": "docs/PFLICHT-CHECK-RUNBOOK.md",
    "runbook_abschnitt": "Dauerzustand – dokumentiert statt Dauer-Alarm (20.09.2026, Option B)",
}
# Schlüssel, die die Erklärung vollständig machen (C18 prüft gegen diese Liste).
DAUERZUSTAND_SCHLUESSEL = ("zweck", "check", "branch", "urteil_erwartet", "festgestellt",
                           "dokumentiert", "pruefung_bis", "belege", "runbook",
                           "runbook_abschnitt")
# Urteile, die als Dauerzustand dokumentierbar sind. `NICHT_PRUEFBAR` fehlt
# bewusst: „kann nicht prüfen" ist kein Zustand, den man absegnen könnte.
DAUERZUSTAND_URTEILE = ("UNGESCHUETZT", "FEHLT", "FALSCHE_QUELLE", "PR_SCOPING_FEHLT")


def _yaml_bloecke(text, kopf_re, einzug):
    """[(Kopf-Match, Blocktext)] aller Blöcke, deren Kopfzeile mit genau `einzug`
    Leerzeichen eingerückt ist und auf `kopf_re` passt. Der Block reicht bis zur
    nächsten Nicht-Kommentar-Zeile mit Einrückung <= `einzug`.

    Bewusst kein YAML-Parser (Haus-Regel des Vertrags: stdlib, deterministisch,
    keine Abhängigkeit, die im Gate fehlen könnte). Die Workflows sind
    bot-geschrieben und einheitlich eingerückt – die Selbsttests halten die Form
    fest, die hier erkannt wird.
    """
    zeilen = text.splitlines()
    out, i = [], 0
    while i < len(zeilen):
        m = re.match(r"^( *)([^\s#].*)$", zeilen[i])
        if m and len(m.group(1)) == einzug:
            km = kopf_re.match(m.group(2).rstrip())
            if km:
                j = i + 1
                while j < len(zeilen):
                    m2 = re.match(r"^( *)(\S.*)$", zeilen[j])
                    if m2 and len(m2.group(1)) <= einzug and not m2.group(2).startswith("#"):
                        break
                    j += 1
                out.append((km, "\n".join(zeilen[i + 1:j])))
                i = j
                continue
        i += 1
    return out


def pflichtcheck_profil(text):
    """Was GitHub aus dieser Workflow-Datei macht – die Teile, die für einen
    Pflicht-Check zählen: PR-Trigger (Zweige, Pfadfilter), Schreibrechte,
    Jobs mit Anzeigename, `if:` und Schritten."""
    profil = {"pr_trigger": False, "pr_branches": [], "pr_pfadfilter": False,
              "schreibrechte": [], "jobs": []}
    for _m, on_body in _yaml_bloecke(text, re.compile(r"^[\"']?on[\"']?:\s*$"), 0):
        for _pm, pr_body in _yaml_bloecke(on_body, re.compile(r"^pull_request(_target)?:\s*$"), 2):
            profil["pr_trigger"] = True
            for bm, br_body in _yaml_bloecke(pr_body, re.compile(r"^branches:\s*(.*)$"), 4):
                inline = bm.group(1).strip()
                if inline.startswith("["):
                    profil["pr_branches"] += [b.strip().strip("'\"") for b in
                                              inline.strip("[]").split(",") if b.strip()]
                profil["pr_branches"] += [lm.group(1).strip("'\"") for lm in
                                          re.finditer(r"^\s*-\s*(.+?)\s*$", br_body, re.M)]
            if re.search(r"^ {4}paths(-ignore)?:", pr_body, re.M):
                profil["pr_pfadfilter"] = True
        # `on:\n  pull_request:` ohne Unterblock (Kurzform) zählt ebenfalls als Trigger
        if re.search(r"^ {2}pull_request(_target)?:\s*(\{\}|~|null)?\s*$", on_body, re.M):
            profil["pr_trigger"] = True
    for _m, perm_body in _yaml_bloecke(text, re.compile(r"^permissions:\s*$"), 0):
        profil["schreibrechte"] = re.findall(r"^ {2}([\w-]+):\s*write\s*$", perm_body, re.M)
    for _m, jobs_body in _yaml_bloecke(text, re.compile(r"^jobs:\s*$"), 0):
        for jm, job_body in _yaml_bloecke(jobs_body, re.compile(r"^([A-Za-z_][\w-]*):\s*$"), 2):
            nm = re.search(r"^ {4}name:\s*(.+?)\s*$", job_body, re.M)
            profil["jobs"].append({
                "id": jm.group(1),
                "name": nm.group(1).strip().strip("'\"") if nm else None,
                "if": bool(re.search(r"^ {4}if:", job_body, re.M)),
                "steps": step_blocks(job_body),
            })
    return profil


def pflichtcheck_name_aus_workflow(text):
    """Der Check-Name, den GitHub für den Gate-Job meldet (Anzeigename, sonst
    Job-ID) – gelesen aus der Workflow-Datei, nicht aus einer Kopie. Leer, wenn
    kein Job den Gate-Schritt trägt."""
    for job in pflichtcheck_profil(text)["jobs"]:
        if any(RE_PFLICHT_CHECK_SCHRITT.search(body) for _n, body in job["steps"]):
            return job["name"] or job["id"]
    return ""


# --- C23: Zustandskanal (WF-1F8C #608, 07.10.2026) --------------------------
# Auslöser: Der 05.10.2026 endete mit 1/2 LIVE. Das Fach-Issue #601 existierte
# korrekt, wurde aber um 21:21 durch den Reparatur-Merge #603 geschlossen
# („Closes #601“) – der gemessene Tag blieb rot. Am 06.10. (Dienstag) übersprang
# `engine_issue.py` den Tag vollständig („Kein Publikationstag“); der um 00:55
# UTC nachgelieferte Montags-Slot der Kadenz-Endkontrolle meldete ehrlich rot
# („TAGESDEFIZIT – Fachmeldung engine-deficit ist zuständig“) – und das zentrale
# Fehler-Alerting fand keinen offenen, frischen Fachkanal. Es musste fail-open
# das generische Wartungs-Issue #608 mit API-Key-Runbook anlegen.
# Der Fehler war keine Alarmregel, sondern eine Besitzfrage: Eine QUOTE ist ein
# Zustand, kein Arbeitsauftrag. Ein Arbeitsauftrag endet mit einem Merge – ein
# Zustand nur durch eine neue MESSUNG. Diese Regel friert den Kanal ein:
#   * Besitzer = die Messung selbst (engine_issue.py), tägliche Kadenz
#   * gemessen wird der jüngste Publikationstag (SSOT cadence_guard) – auch
#     an Ruhetagen, denn ein Ruhetag vergisst keinen offenen Zustand
#   * Schließpfad = nur die eigene Messung (Ziel erreicht, mit ehrlichem
#     Vermerk, dass ein Fehltag NICHT nachgeholt wird)
#   * Reopen = wer den Kanal rot schließt, findet ihn beim nächsten Lauf offen
def c23_zustandskanal(script_texts, wflows, root=BLOG_DIR):
    out = []

    def _wf(name: str) -> str:
        for path, text in (wflows or {}).items():
            if os.path.basename(path) == name:
                return text
        return ""

    ei = script_texts.get("engine_issue.py", "")
    cg = script_texts.get("cadence_guard.py", "")
    pc = script_texts.get("publication_check.py", "")
    if not ei or not cg or not pc:
        out.append(("C23", "engine_issue.py / cadence_guard.py / "
                           "publication_check.py nicht lesbar – der Zustandskanal "
                           "ist nicht prüfbar."))
        return out

    # a) Der Selbsttest der Wache läuft im vertraglichen Minimum (C6).
    if "engine_issue.py" not in GUARDS:
        out.append(("C23", "scripts/engine_issue.py steht nicht in GUARDS – sein "
                           "Selbsttest liefe nicht in C6, und eine Wache, die niemand "
                           "verlangt, führt irgendwann niemand mehr aus."))

    # b) EIN Kalender: der jüngste Publikationstag kommt aus der SSOT.
    if "def letzter_publikationstag(" not in cg:
        out.append(("C23", "scripts/cadence_guard.py: `letzter_publikationstag` fehlt – "
                           "ohne die eine Kalenderquelle baut sich jeder Melder seinen "
                           "eigenen Tag (#608)."))
    if "cg.letzter_publikationstag(" not in ei:
        out.append(("C23", "scripts/engine_issue.py misst nicht über "
                           "`cadence_guard.letzter_publikationstag` – ein zweiter "
                           "Kalender im Melder ist die Ursache #608."))
    if "cg.letzter_publikationstag(" not in pc:
        out.append(("C23", "scripts/publication_check.py hat wieder eine eigene "
                           "Kalenderlogik – drei Melder, drei Tage (#608)."))

    # c) Kein Ruhetag-Sprung: Ein Zustand gilt auch am Dienstag.
    if "Kein Publikationstag – Defizit-Wache übersprungen" in ei:
        out.append(("C23", "scripts/engine_issue.py überspringt Ruhetage wieder "
                           "(„Kein Publikationstag“) – genau dann fehlte der Fachkanal "
                           "am 06.10.2026 (#608)."))
    if re.search(r"if\s+\w+\.weekday\(\)\s+not\s+in\s+cg\.PUBLICATION_DAYS", ei):
        out.append(("C23", "scripts/engine_issue.py kehrt an Ruhetagen vorzeitig "
                           "zurück – der Zustandskanal bliebe unbesetzt."))

    # d) Besitz: Der Kanal wird belegt und, falls rot geschlossen, wieder geöffnet.
    if 'gh("issue", "reopen"' not in ei:
        out.append(("C23", "scripts/engine_issue.py kennt kein Wiederöffnen – ein "
                           "Zustand, den ein Merge schließt, bliebe geschlossen (#608)."))
    if "wieder_oeffnen" not in ei:
        out.append(("C23", "scripts/engine_issue.py: die Entscheidung "
                           "`wieder_oeffnen` fehlt – ohne sie entsteht am nächsten roten "
                           "Lauf wieder ein generisches Wartungs-Issue."))
    if ei.count('gh("issue", "close"') != 1:
        out.append(("C23", "scripts/engine_issue.py schließt an mehr als einer Stelle "
                           "(oder gar nicht) – der Schließpfad muss die eigene Messung "
                           "sein, sonst schließt ihn am Ende ein Merge."))
    if "def schluss_kommentar(" not in ei or "nachgeholt" not in ei:
        out.append(("C23", "scripts/engine_issue.py: der Schließvermerk spricht die "
                           "Nicht-Nachholbarkeit nicht aus – dann behauptet der "
                           "Abschluss Fortschritt, den es nicht gibt."))

    # e) Identität bleibt Marker + Label: daran hängt die Stummschaltung des
    #    zentralen Fehler-Alertings (Meldung #602). Wer den Marker ändert, macht
    #    die Dedupe blind – und erzeugt wieder generische Doppelmeldungen.
    if 'MARKER = "<!-- engine-deficit-id: tagesdefizit -->"' not in ei:
        out.append(("C23", "scripts/engine_issue.py: der Marker "
                           "`<!-- engine-deficit-id: tagesdefizit -->` fehlt oder ist "
                           "verändert – die Fachkanal-Dedupe des Fehler-Alertings "
                           "greift nicht mehr."))
    if 'LABEL = "engine-deficit"' not in ei:
        out.append(("C23", "scripts/engine_issue.py: das Label `engine-deficit` fehlt "
                           "oder ist verändert – das Alerting findet den Fachkanal nicht."))

    # f) Kadenz: JEDEN Tag ein Beleg – an Ruhetagen von der Produktions-Wache.
    pw = _wf("produktions-wache.yml")
    if "engine_issue.py --deficit" not in pw:
        out.append(("C23", "produktions-wache.yml belegt den Quoten-Fachkanal nicht – "
                           "an Ruhetagen (Di/Do/Sa/So) bliebe er unbesetzt, und genau "
                           "dort entstand #608."))
    if not re.search(r'cron:\s*"0 20 \* \* \*"', pw):
        out.append(("C23", "produktions-wache.yml hat keinen täglichen Takt mehr – "
                           "der Zustandskanal braucht einen Beleg an jedem Kalendertag."))
    # 24.10.2026 (#846): Die Stufe wird nicht mehr über GITHUB_ENV weitergereicht
    # (Text aus redaktionellen Inhalten gehört nicht in Environment-Zeilen),
    # sondern als Step-Output. Der Vertrag prüft deshalb die BEDEUTUNG – dass
    # der Melde-Schritt an einer WARTEND-Bedingung hängt – und nicht mehr die
    # eine historische Schreibweise. Beide Formen sind zulässig; die neuere
    # (`steps.check.outputs.level`) ist die sicherere.
    if not re.search(r"if:\s*(?:env\.LEVEL|steps\.check\.outputs\.level)\s*!=\s*'WARTEND'", pw):
        out.append(("C23", "produktions-wache.yml kennt die WARTEND-Frist nicht mehr – "
                           "in den Fallback-Slots (14:10/17:40) darf kein Defizit "
                           "gemeldet werden, die Slots laufen noch."))
    ke = _wf("kadenz-endkontrolle.yml")
    pos_beleg = ke.find("engine_issue.py --deficit")
    pos_messung = ke.find("publication_check.py")
    if pos_beleg < 0:
        out.append(("C23", "kadenz-endkontrolle.yml ruft die Defizit-Wache nicht mehr "
                           "auf – der rote TAGESDEFIZIT-Schritt hätte keinen Fachkanal."))
    elif 0 <= pos_messung < pos_beleg:
        out.append(("C23", "kadenz-endkontrolle.yml misst die Quote VOR dem Beleg des "
                           "Fachkanals – das Alerting liest nach dem Lauf und fände "
                           "einen veralteten Kanal (fail-open, #608)."))
    return out


def c18_pflicht_check(wflows):
    """C18: Der Pflicht-Check heißt, wie der Branch-Schutz ihn verlangt – und er
    berichtet in jeder Lage (kein Pfadfilter, kein `if:`, kein Verschlucken)."""
    out = []
    wf = PFLICHT_CHECK_WORKFLOW
    path = next((p for p in wflows if os.path.basename(p) == wf), None)
    if not path:
        out.append(("C18", f"`.github/workflows/{wf}` fehlt – der Pflicht-Check "
                           f"`{PFLICHT_CHECK_NAME}` würde nie berichten, jeder PR auf "
                           f"`{PFLICHT_CHECK_BRANCH}` bliebe auf „Expected“ stehen."))
        return out
    text = wflows[path]
    p = pflichtcheck_profil(text)
    if not p["pr_trigger"]:
        out.append(("C18", f"{wf}: kein `pull_request`-Trigger – ein Pflicht-Check, der "
                           f"bei Pull Requests nicht startet, friert den Merge ein."))
    elif p["pr_branches"] and PFLICHT_CHECK_BRANCH not in p["pr_branches"]:
        out.append(("C18", f"{wf}: `pull_request.branches` nennt `{PFLICHT_CHECK_BRANCH}` "
                           f"nicht ({', '.join(p['pr_branches'])}) – auf dem geschützten "
                           f"Zweig berichtet der Check nie."))
    if p["pr_pfadfilter"]:
        out.append(("C18", f"{wf}: `paths`/`paths-ignore` am PR-Trigger – ein Pflicht-Check "
                           f"darf nicht vom geänderten Pfad abhängen: für PRs ohne Treffer "
                           f"startet er nicht, und GitHub wartet ewig auf ihn („Expected“)."))
    if p["schreibrechte"]:
        out.append(("C18", f"{wf}: Schreibrechte ({', '.join(p['schreibrechte'])}: write) – "
                           f"das Gate ist read-only; ein Pflicht-Check mit Schreibrecht "
                           f"ist eine Angriffsfläche in jedem fremden PR."))
    traeger = [j for j in p["jobs"] if (j["name"] or j["id"]) == PFLICHT_CHECK_NAME]
    if not traeger:
        namen = ", ".join(f"`{j['name'] or j['id']}`" for j in p["jobs"]) or "keine Jobs"
        out.append(("C18", f"{wf}: kein Job meldet sich als `{PFLICHT_CHECK_NAME}` (gefunden: "
                           f"{namen}) – das Ruleset verlangt genau diesen Namen. Umbenennen "
                           f"heißt: PFLICHT_CHECK_NAME, Workflow und Ruleset im selben "
                           f"Atemzug (docs/PFLICHT-CHECK-RUNBOOK.md)."))
        return out
    for job in traeger:
        if job["if"]:
            out.append(("C18", f"{wf}: Job `{PFLICHT_CHECK_NAME}` trägt eine `if:`-Bedingung – "
                               f"ein übersprungener Pflicht-Check gilt GitHub als bestanden "
                               f"(Scheingrün)."))
        gate_steps = [(n, b) for n, b in job["steps"] if RE_PFLICHT_CHECK_SCHRITT.search(b)]
        if not gate_steps:
            out.append(("C18", f"{wf}: Job `{PFLICHT_CHECK_NAME}` ruft `integrity_guard.py "
                               f"--gate` nicht auf – ein Pflicht-Check ohne Prüfung ist ein "
                               f"grünes Häkchen ohne Inhalt."))
        for name, body in gate_steps:
            if re.search(r"continue-on-error:\s*true", body):
                out.append(("C18", f"{wf}: Schritt „{name}“ läuft mit `continue-on-error` – "
                                   f"ein rotes Gate würde grün gemeldet."))
        if not any(PFLICHT_CHECK_WACHE in b for _n, b in job["steps"]):
            out.append(("C18", f"{wf}: Job `{PFLICHT_CHECK_NAME}` ruft `{PFLICHT_CHECK_WACHE}` "
                               f"nicht auf – ob der Branch-Schutz diesen Check wirklich "
                               f"verlangt, prüft dann niemand (ein Ruleset ohne Ziel-Branch "
                               f"schützt nichts; Befund vom 19.09.2026)."))
    if PFLICHT_CHECK_WACHE not in GUARDS:
        out.append(("C18", f"scripts/{PFLICHT_CHECK_WACHE} steht nicht in GUARDS – ihr "
                           f"Selbsttest (C6) läuft in keiner Governance-Prüfung."))
    return out


def _iso_datum(wert):
    """Datum aus ISO-Zeichenkette oder None (bewusst kein Vergleich mit der Wanduhr)."""
    try:
        return datetime.date.fromisoformat(str(wert or "").strip())
    except ValueError:
        return None


def c18_dauerzustand(zustand, wache_text="", runbook_text=""):
    """C18-Zusatz: Eine dokumentierte Dauerzustand-Erklärung ist kohärent, verdrahtet
    und beweisbar – oder sie ist ein roter Befund.

    Eine Erklärung, die ihren Zweck verfehlt, ist schlimmer als keine: Sie verwandelt
    ein rotes Kreuz in ein grünes Gewissen. Also wird geprüft, was im Repo steht und
    was daraus folgt (alles deterministisch, ohne Netz, ohne Blick auf die Wanduhr):

      · vollständig   – alle Schlüssel sind gesetzt, die Belege sind welche (nicht
                        „war schon immer so")
      · eine Wahrheit – `check`/`branch`/`urteil_erwartet` stimmen mit den
                        Vertragskonstanten und den Urteilen der Wache überein
      · Datengrundlage – festgestellt ≤ dokumentiert ≤ Frist, alle drei als ISO-Datum
      · nicht tot     – die Wache liest die Erklärung (`PFLICHT_CHECK_DAUERZUSTAND`)
                        und kennt ihren harten Modus `--strict`
      · auffindbar    – das Runbook existiert und führt den benannten Abschnitt

    Die FRIST selbst ist hier ausdrücklich kein Befund: Der Vergleich mit der
    Wanduhr kippte sonst den Selbsttest unter der Uhr-Probe (C6, #310-Klasse) und
    ein Governance-Lauf würde drei Monate später anders entscheiden als heute.
    Abgelaufen wird im Live-Pfad gemeldet – dort, wo die echte Uhr steht.
    """
    out = []
    if not isinstance(zustand, dict) or not zustand:
        return out
    for feld in DAUERZUSTAND_SCHLUESSEL:
        wert = zustand.get(feld)
        if isinstance(wert, dict):
            if not wert:
                out.append(("C18", f"PFLICHT_CHECK_DAUERZUSTAND.{feld} ist leer – eine "
                                   f"Dauerzustand-Erklärung ohne Inhalt entschuldigt nichts."))
        elif not str(wert or "").strip():
            out.append(("C18", f"PFLICHT_CHECK_DAUERZUSTAND.{feld} fehlt – die Erklärung "
                               f"muss zweck, belege und Frist nennen."))
    if str(zustand.get("check") or "") != PFLICHT_CHECK_NAME:
        out.append(("C18", f"PFLICHT_CHECK_DAUERZUSTAND.check ist `{zustand.get('check')}`, "
                           f"Vertrag aber `{PFLICHT_CHECK_NAME}` – die Erklärung würde einen "
                           f"anderen Check freisprechen."))
    if str(zustand.get("branch") or "") != PFLICHT_CHECK_BRANCH:
        out.append(("C18", f"PFLICHT_CHECK_DAUERZUSTAND.branch ist `{zustand.get('branch')}`, "
                           f"geschützt werden soll `{PFLICHT_CHECK_BRANCH}`."))
    if str(zustand.get("urteil_erwartet") or "") not in DAUERZUSTAND_URTEILE:
        out.append(("C18", f"PFLICHT_CHECK_DAUERZUSTAND.urteil_erwartet "
                           f"`{zustand.get('urteil_erwartet')}` ist kein Urteil der Wache "
                           f"({', '.join(DAUERZUSTAND_URTEILE)}) – die Erklärung griffe ins Leere."))
    daten = {f: _iso_datum(zustand.get(f)) for f in ("festgestellt", "dokumentiert", "pruefung_bis")}
    for feld, wert in daten.items():
        if wert is None:
            out.append(("C18", f"PFLICHT_CHECK_DAUERZUSTAND.{feld} ist kein ISO-Datum "
                               f"(`{zustand.get(feld)}`) – Fristen müssen maschinenlesbar sein."))
    if all(daten.values()) and not (daten["festgestellt"] <= daten["dokumentiert"] <= daten["pruefung_bis"]):
        out.append(("C18", "PFLICHT_CHECK_DAUERZUSTAND: festgestellt ≤ dokumentiert ≤ "
                           "pruefung_bis ist verletzt – eine Erklärung, die vor ihrem eigenen "
                           "Befund datiert ist, ist keine."))
    belege = zustand.get("belege") if isinstance(zustand.get("belege"), dict) else {}
    for titel, text in belege.items():
        if len(str(text or "").strip()) < 20:
            out.append(("C18", f"PFLICHT_CHECK_DAUERZUSTAND.belege[„{titel}“] ist keine Evidenz "
                               f"(zu kurz) – ein Dauerzustand wird belegt, nicht behauptet."))
    if belege and not re.search(r"#\d+", " ".join(str(t) for t in belege.values())):
        out.append(("C18", "PFLICHT_CHECK_DAUERZUSTAND.belege nennen kein Issue und keine PR-Nummer "
                           "– woran soll man die Prüfung in sechs Monaten nachmessen können?"))
    if wache_text:
        if "PFLICHT_CHECK_DAUERZUSTAND" not in wache_text:
            out.append(("C18", f"scripts/{PFLICHT_CHECK_WACHE} liest `PFLICHT_CHECK_DAUERZUSTAND` "
                               f"nicht – die Erklärung ist totes Konfigurationsstück und der "
                               f"Befund bliebe ein Dauer-Vorfall."))
        if "--strict" not in wache_text:
            out.append(("C18", f"scripts/{PFLICHT_CHECK_WACHE} kennt keinen `--strict`-Modus – ohne "
                               f"harten Schalter für Admin-Sitzungen wäre das Weichzeichnen "
                               f"unwiderruflich (Scheingrün auf Dauer)."))
    runbook = str(zustand.get("runbook") or "")
    if runbook_text:
        if str(zustand.get("runbook_abschnitt") or "") not in runbook_text:
            out.append(("C18", f"{runbook}: Abschnitt „{zustand.get('runbook_abschnitt')}“ fehlt – "
                               f"die Wache verweist auf eine Anleitung, die es nicht gibt."))
    return out


def run_all(python_bin="python3", quick=False, root=BLOG_DIR):
    gov = _read(os.path.join(root, ".github", "workflows", "premium-governance.yml"))
    gate = _read(os.path.join(root, "scripts", "governance_gate.py"))
    # Quelltext der Secrets-Wache – Grundlage für C5 (registrierte NAMEN).
    wachen_quelltext = _read(os.path.join(root, "scripts", "secrets_age_guard.py"))
    wflows = {}
    for path in sorted(glob.glob(os.path.join(root, ".github", "workflows", "*.yml"))):
        wflows[path] = _read(path)
    manifest = {}
    mpath = os.path.join(root, "data", "cwv_manifest.json")
    try:
        with open(mpath, encoding="utf-8") as f:
            manifest = json.load(f)
    except (OSError, json.JSONDecodeError):
        manifest = {}
    report_texts = {}
    for name in ("CWV-REPORT.md", "EDITORIAL-SCORECARD.md", "SECRETS-REPORT.md"):
        report_texts[name] = _read(os.path.join(root, name))
    # Welche der gestagten Pfade sind ignoriert UND unversioniert? (die Kombination
    # ist das Problem – Versioniertes darf git add trotz Ignore-Muster.)
    candidates = sorted({t for text in wflows.values() for t in add_tokens(text)})
    ignored = set()
    if candidates:
        try:
            r = subprocess.run(["git", "check-ignore", "--stdin"], cwd=root,
                               input="\n".join(candidates), capture_output=True,
                               text=True, timeout=60)
            ignored = {l.strip() for l in r.stdout.splitlines() if l.strip()}
            if ignored:
                t = subprocess.run(["git", "ls-files", "--", *sorted(ignored)], cwd=root,
                                   capture_output=True, text=True, timeout=60)
                tracked = {l.strip() for l in t.stdout.splitlines() if l.strip()}
                ignored -= tracked
        except (OSError, subprocess.TimeoutExpired):
            ignored = set()
    checks = []
    checks += c1_ordering(gov)
    checks += c2_build_not_swallowed(gov)
    checks += c3_measure_chain_complete(gov, gate)
    checks += c4_issue_policy(gov)
    checks += c5_record_provenance(wflows, wachen_quelltext)
    checks += c6_selftests(python_bin=python_bin, quick=quick)
    checks += c7_data_consistency(report_texts, manifest)
    checks += c8_commit_hygiene(gov, ignored)
    leak_texts = dict(report_texts)
    for path in glob.glob(os.path.join(root, "data", "*.json")):
        if os.path.getsize(path) < 400_000:
            leak_texts[os.path.relpath(path, root)] = _read(path)
    checks += c9_leak_wache(leak_texts)
    script_texts = {}
    for path in sorted(glob.glob(os.path.join(root, "scripts", "*.py"))):
        script_texts[os.path.basename(path)] = _read(path)
    checks += c10_token_broker(script_texts)
    checks += c11_token_lifecycle(wflows, root=root)
    checks += c12_label_guarantee(wflows)
    checks += c13_proof_integrity(wflows, auth_text=script_texts.get("pinterest_auth.py", ""))
    checks += c14_alarm_routing(wflows, script_texts, root=root)
    checks += c15_proof_not_healing(script_texts, wflows)
    deploy_yml = _read(os.path.join(root, ".github", "workflows", "deploy.yml"))
    checks += c16_heartbeat(deploy_yml, script_texts)
    checks += c17_pinterest_duplicate_guard(script_texts, wflows, root=root)
    checks += c18_pflicht_check(wflows)
    dauerz = PFLICHT_CHECK_DAUERZUSTAND or {}
    runbook_pfad = str(dauerz.get("runbook") or "")
    checks += c18_dauerzustand(dauerz, script_texts.get(PFLICHT_CHECK_WACHE, ""),
                               _read(os.path.join(root, runbook_pfad)) if runbook_pfad else "")
    checks += c19_release_ssot(script_texts, root=root)
    checks += c20_lesbarkeit_und_hysterese(script_texts, gate)
    checks += c21_maschinensaetze(script_texts)
    checks += c22_publikations_vertrag(script_texts, root=root)
    checks += c23_zustandskanal(script_texts, wflows, root=root)
    checks += c25_deckung_wirkung(script_texts, root=root,
                                  python_bin=python_bin)
    checks += c26_beleg_je_tag(script_texts, wflows, root=root)
    checks += c27_ledger_isolation(script_texts, wflows, root=root)
    checks += c28_klassen_routing(script_texts, wflows, root=root)
    checks += c29_geburts_tor(script_texts, wflows, root=root,
                              python_bin=python_bin)
    checks += c30_eine_h1(script_texts, wflows, root=root,
                          python_bin=python_bin)
    checks += c32_doppelte_schluessel(
        script_texts, wflows, root=root, python_bin=python_bin)
    checks += c33_artefakt_waechter(script_texts, wflows, root=root,
                                    python_bin=python_bin)
    checks += c34_blustradius(script_texts, wflows, root=root)
    checks += c34_auslieferung_vor_siegel(script_texts, wflows, root=root)
    checks += c35_meldetakt_an_den_ausfall(script_texts, wflows, root=root)
    checks += c36_nachsorge_beweist_die_kennzahl(
        script_texts, root=root, python_bin=python_bin, quick=quick,
        wflows=wflows)
    checks += c37_befund_hat_einen_schliespfad(
        script_texts, wflows, root=root, python_bin=python_bin, quick=quick)
    checks += c38_werkzeug_blockiert_nie(script_texts, wflows, root=root,
                                         python_bin=python_bin)
    checks += c39_wache_ist_ganz_oder_gar_nicht(script_texts, wflows, root=root)
    checks += c40_keine_fremdmessung(script_texts, wflows, root=root)
    checks += c41_schreiber_misst_vor_dem_schreiben(
        script_texts, root=root, python_bin=python_bin, quick=quick)
    schritte, _fehler = _gate_schritte(root)
    checks += c42_gate_schritt_hat_erzeuger(schritte, STEP_SIGNATURES, root=root)
    checks += c43_geparktes_ziel_ist_kein_pin_ziel(script_texts, wflows, root=root)
    checks += c44_themen_nachschub(script_texts, wflows, root=root)
    checks += c45_frischhalte_deckung(script_texts, wflows, root=root)
    checks += c46_befund_hat_schliessweg(script_texts, wflows, root=root,
                                         python_bin=python_bin, quick=quick)
    checks += c47_grammatik_kongruenz(script_texts, wflows, root=root)
    checks += c48_diff_tor_bestands_einzigartigkeit(
        script_texts, wflows, root=root, python_bin=python_bin, quick=quick)
    checks += c49_pflichtfeld_verlust_wache(
        script_texts, wflows, root=root, python_bin=python_bin, quick=quick)
    return checks


# --- C35: Meldetakt an den Ausfall (Bot-Watchdog #676 Teil 2, 10.10.2026) ----
#
# Befund: C34 hat die Auslieferung vor das Siegel gestellt und den Befund
# `deploy-blockade` eingeführt – gesehen hat ihn trotzdem niemand. Der
# Watchdog lief EINMAL täglich um 08:30 UTC; zwischen dem Beginn eines
# Ausfalls und seiner Entdeckung lagen bis zu 23,5 Stunden. Der gesamte
# Ausfall vom 09.10.2026 (19 h 38 min ohne öffentliche Auslieferung) fand
# zwischen zwei Watchdog-Läufen statt. Und selbst als das Ticket offen war,
# rechnete die Eskalationsleiter in TAGEN (0/3/7/14) – der Meldetakt war an
# den Kalender gebunden, nicht an den Ausfall.
#
# Der Vertrag in sechs Sätzen:
#   a) Die Wache misst die Ausfall-Klasse STÜNDLICH (:05) – ein Ausfall ist
#      spätestens eine Stunde nach Beginn sichtbar.
#   b) Der Voll-Lauf bleibt: Der Ausfall-Takt ersetzt keine Messung, er
#      ergänzt sie. Nicht gemessene Checks stehen als ÜBERSPRUNGEN in der
#      Env, niemals als OK (C2).
#   c) Der Ausfall-Takt ist read-only: Kein teurer und kein schreibender
#      Schritt darf im stündlichen Takt laufen.
#   d) Der Meldetakt des Routers ist an den AUSFALL gebunden: akute Befunde
#      melden in Stunden, chronische behalten ihre 72-h-Kadenz (#272).
#   e) Die Ausfall-Befunde sind als akut markiert – sonst bleibt d) Prosa.
#   f) Regressionstest – ein Vertrag ohne Test ist Prosa.
C35_AUSFALL_CRON = '- cron: "5 * * * *"'
C35_VOLL_CRON = '- cron: "30 8 * * *"'
C35_TAKT_ID = "id: takt"
C35_TAKT_ANKER = "steps.takt.outputs.modus == 'voll'"
# Schritte, die im Ausfall-Takt per Konstruktion nicht laufen dürfen.
C35_NUR_VOLL_LAUF = (
    "Hugo installieren",
    "Reserve-Zertifikat nachziehen",
    "Pinterest-Report nachziehen",
    "Content-Reserve bei echtem Engpass selbst heilen",
    "Routing-Zustand sichern",
)
C35_TESTS = ("test_bot_watchdog_meldetakt.py",)


def c35_meldetakt_an_den_ausfall(script_texts, wflows, root=BLOG_DIR):
    """Der Meldetakt muss an den Ausfall gebunden sein, nicht an den Kalender."""
    out = []
    wf = ""
    for pfad, inhalt in (wflows or {}).items():
        if os.path.basename(pfad) == "bot-watchdog.yml":
            wf = inhalt or ""
    wache = (script_texts or {}).get("bot_watchdog.py", "")
    router = (script_texts or {}).get("alert_router.py", "")

    if not wf:
        out.append(("C35", ".github/workflows/bot-watchdog.yml fehlt – ohne die "
                           "Wache ist der Meldetakt nicht prüfbar."))
        return out

    # (a) Stündlicher Ausfall-Takt -------------------------------------------
    if C35_AUSFALL_CRON not in wf:
        out.append(("C35", "bot-watchdog.yml: der stündliche Ausfall-Takt "
                           "(`5 * * * *`) fehlt – ein Ausfall bleibt bis zu "
                           "23,5 h unbemerkt, genau wie am 09.10.2026 "
                           "(19 h 38 min ohne Auslieferung, #676)."))

    # (b) Der Voll-Lauf bleibt ----------------------------------------------
    if C35_VOLL_CRON not in wf:
        out.append(("C35", "bot-watchdog.yml: der tägliche Voll-Lauf "
                           "(`30 8 * * *`) fehlt – der Ausfall-Takt misst nur "
                           "die Ausfall-Klasse und darf die übrigen Checks "
                           "nicht ersetzen (#676)."))

    # (c) Takt-Umschalter + read-only Ausfall-Takt ---------------------------
    if C35_TAKT_ID not in wf:
        out.append(("C35", "bot-watchdog.yml: der Takt-Umschalter "
                           "(`id: takt`) fehlt – ohne ihn weiß kein Schritt, "
                           "ob er im Ausfall-Takt oder im Voll-Lauf läuft."))
    if "--triage" not in wf:
        out.append(("C35", "bot-watchdog.yml: `--triage` ist nicht verdrahtet – "
                           "der stündliche Lauf würde die volle Messkette "
                           "(Hugo, Reserve, Pinterest) 24× am Tag fahren."))
    for name in C35_NUR_VOLL_LAUF:
        marke = f"- name: {name}"
        if marke not in wf:
            continue
        block = wf[wf.index(marke):wf.index(marke) + 700]
        if C35_TAKT_ANKER not in block:
            out.append(("C35", f"bot-watchdog.yml: der Schritt „{name}“ läuft "
                               "auch im stündlichen Ausfall-Takt – ein "
                               "read-only-Takt, der Hugo baut, die "
                               "Produktionslinie anstößt oder nach main "
                               "committet, ist keiner (#676)."))

    # (b') Eine nicht ausgeführte Messung darf nicht als Grün lesbar sein ----
    if "TRIAGE_SKIP" not in wache:
        out.append(("C35", "bot_watchdog.py: übersprungene Prüfungen sind nicht "
                           "gekennzeichnet – im Ausfall-Takt sähe eine nicht "
                           "ausgeführte Messung wie ein Grün aus (C2)."))
    else:
        zeile = wache[wache.index("TRIAGE_SKIP ="):]
        zeile = zeile[:zeile.find("\n")]
        for token in ("OK", "WARN", "FAIL"):
            if token in zeile:
                out.append(("C35", f"bot_watchdog.py: TRIAGE_SKIP enthält "
                                   f"{token!r} – ein Workflow-Schritt läse eine "
                                   "übersprungene Messung als Befund oder als "
                                   "Grün (C2)."))
    if "--triage" not in wache:
        out.append(("C35", "bot_watchdog.py: der Ausfall-Takt (`--triage`) "
                           "existiert nicht – der Workflow läuft ins Leere."))

    # (d) Meldetakt an den Ausfall gebunden ----------------------------------
    if "AKUT_TAKT" not in router:
        out.append(("C35", "alert_router.py: der akute Meldetakt (`AKUT_TAKT`) "
                           "fehlt – ein Ausfall würde weiter im 72-h-Takt "
                           "gemeldet, also gar nicht (#676)."))
    else:
        if "def akut_tier_for_age(" not in router:
            out.append(("C35", "alert_router.py: die akute Leiter rechnet nicht "
                               "in Stunden – ohne `akut_tier_for_age` ist "
                               "`AKUT_TAKT` Dekoration."))
        if "akuter_takt(" not in router:
            out.append(("C35", "alert_router.py: der Router entscheidet nicht "
                               "nach der Ausfall-Klasse – der Meldetakt bliebe "
                               "an den Kalender gebunden (#676)."))
        if "MIN_COMMENT_INTERVAL_HOURS = 72" not in router:
            out.append(("C35", "alert_router.py: die 72-h-Kadenz für chronische "
                               "Befunde ist verschwunden – ein akuter Takt für "
                               "ALLES wäre Taktfeuer und würde #272 kippen."))
        plan = router[router.index("def plan_generic("):]
        plan = plan[:plan.index("\ndef plan_channels(")]
        if "akuter_takt(machine)" not in plan:
            out.append(("C35", "alert_router.py: `plan_generic` nutzt den "
                               "akuten Takt nicht – der Automations-Kanal "
                               "meldet einen laufenden Ausfall weiter nur alle "
                               "72 h (#676)."))

    # (e) Ausfall-Befunde sind akut markiert ---------------------------------
    if "def deploy_blockade_finding(" not in wache:
        out.append(("C35", "bot_watchdog.py: der Blockade-Befund hat keinen "
                           "eigenen Bauplan – eine Blockade ohne 404 bliebe "
                           "unsichtbar (#676)."))
    else:
        start = wache.index("def deploy_blockade_finding(")
        ende = wache.find("\ndef ", start + 1)
        bauplan = wache[start:] if ende < 0 else wache[start:ende]
        if "akut=True" not in bauplan:
            out.append(("C35", "bot_watchdog.py: `deploy_blockade_finding` ist "
                               "nicht als akut markiert – die Auslieferung steht, "
                               "aber der Meldetakt bleibt bei 72 h (#676)."))
        if "watchdog_recovery.py" not in bauplan:
            out.append(("C35", "bot_watchdog.py: der Blockade-Befund nennt keinen "
                               "maschinellen Heilungsweg – bei Besitzer `auto` "
                               "ist das eine Sackgasse (C34/#676)."))

    # (f) Regressionstest ----------------------------------------------------
    for name in C35_TESTS:
        if not os.path.isfile(os.path.join(root, "scripts", "tests", name)):
            out.append(("C35", f"scripts/tests/{name} fehlt – der Vertrag "
                               "‚Meldetakt an den Ausfall‘ wäre ungetestet "
                               "(#676)."))
    return out


# --- C36: Die Nachsorge beweist die Kennzahl (Issue #712, 12.10.2026) -------
#
# Befund: Der Governance-Report #712 meldete Woche für Woche dieselben neun
# Entwürfe unter der Publish-Schwelle (Flesch 38,2 bis 56,4). Die Nachsorge
# existierte – `endredaktion.py` prüft jeden Entwurf, kennt den Befund E6 und
# ruft eine KI-Politur –, sie konnte die Zahl aber nicht bewegen:
#
#   1. `politur_pruefen()` verifizierte Links, Überschriften, Länge und
#      Floskeln – NICHT die Lesbarkeit. Eine Antwort mit unverändert
#      schlechter Flesch-Zahl galt als „sauber“, wurde geschrieben, der
#      Entwurf blieb gelb und wurde nie freigegeben.
#   2. Ein E6-Befund in ROT (Flesch < 45, hier: „Energie-Update“ mit 38,2)
#      ergab „blockiert“; die Politur lief nur bei „optimieren“. Die rote
#      Lesbarkeits-Klasse war damit eine Sackgasse ohne Ausweg.
#   3. Für E6 gab es keinen deterministischen Fix – obwohl der Lesbarkeits-
#      Heiler (WACHE-609) eine geprüfte Wirkungsprobe besitzt.
#   4. Der Schreiber selbst (`news_writer.py`, Rolle „ChatGPT/News“) maß die
#      Lesbarkeit nie: Der Artikel entstand unter der Schwelle und belastete
#      drei Wachen später.
#
# Das ist dieselbe Bauart wie #609 und wird darum mit derselben Regel
# geschlossen wie C25 – **eine Heilung ohne Wirkungsnachweis ist Papier**:
#   a) Die Schwelle ist IMPORTIERT (`readability_check.NEW_FLESCH_MIN`),
#      keine zweite Zahl im Haus (#585).
#   b) `politur_pruefen()` misst die Lesbarkeit VORHER und NACHHER; eine
#      Fassung unter der Schwelle wird verworfen, die Datei bleibt
#      unangetastet (fail-closed, „nichts Halbfertiges“).
#   c) Die rote Lesbarkeits-Klasse ist heilbar: E6 rot bekommt die Politur,
#      weil die Klasse eine Wirkungsprobe trägt (C25).
#   d) Deterministisch zuerst: E6 läuft über die Stufe A des Lesbarkeits-
#      Heilers als BIBLIOTHEK – eine Satz-Zerlegung im Haus, nicht zwei.
#   e) Der Schreiber prüft vor dem Schreiben (`lesbarkeit_sichern`), ehrlich
#      einschließlich der Restlücke; der Heiler kennt die Nachsorge-Auswahl
#      `--entwuerfe` (genau die `read_draft`-Klasse des Reports).
#   f) Regressionstest: ein Vertrag ohne Test ist Prosa.
C36_TESTS = ("test_endredaktion.py",)
C36_SELFTEST_TAKT = "--selftest"
# Die Kette, die die Nachsorge FAHREN muss: eine Auswahl ohne Aufrufer ist die
# nächste „Deckung ohne Wirkung" (#609/#712) – sie sieht nur aus wie ein Weg.
C36_KETTE_WORKFLOW = "content-engine-v2.yml"
C36_KETTE_AUFRUF = "lesbarkeit_heiler.py --entwuerfe --fix"


def _c36_funktionstext(quelltext: str, name: str) -> str:
    """Quelltext EINER Funktion (bis zur nächsten Definition auf Spaltenebene)."""
    m = re.search(rf"(?ms)^def {re.escape(name)}\(.*?(?=^\S)", quelltext)
    return m.group(0) if m else ""


def c36_nachsorge_beweist_die_kennzahl(script_texts, root=BLOG_DIR,
                                       python_bin=None, quick=False,
                                       wflows=None):
    """Die Nachsorge muss die Kennzahl beweisen, für die sie gerufen wird."""
    out = []
    ed = script_texts.get("endredaktion.py", "")
    news = script_texts.get("news_writer.py", "")
    heiler = script_texts.get("lesbarkeit_heiler.py", "")
    if not ed or not news or not heiler:
        out.append(("C36", "endredaktion.py / news_writer.py / "
                           "lesbarkeit_heiler.py nicht lesbar – der "
                           "Wirkungsnachweis der Nachsorge ist nicht prüfbar."))
        return out
    # (a) Importierte Schwelle, keine eigene Zahl (Lehre #585).
    if "NEW_FLESCH_MIN" not in ed or "LESBARKEITS_SCHWELLE" not in ed:
        out.append(("C36", "scripts/endredaktion.py importiert die "
                           "Lesbarkeits-Schwelle nicht – die Nachsorge prüfte "
                           "gegen eine eigene Vorstellung (#712)."))
    if re.search(r"LESBARKEITS_SCHWELLE\s*=\s*[0-9]", ed):
        out.append(("C36", "scripts/endredaktion.py definiert die Flesch-"
                           "Schwelle selbst – die importierte SSOT ist die "
                           "eine Wahrheit (#585)."))
    # (b) Der Sicherheitsvertrag der Politur misst die Wirkung – in BEIDEN
    #     Richtungen (vorher/nachher) und fail-closed.
    vertrag = _c36_funktionstext(ed, "politur_pruefen")
    if "_flesch_body(alt)" not in vertrag or "_flesch_body(neu)" not in vertrag:
        out.append(("C36", "scripts/endredaktion.py: `politur_pruefen` misst "
                           "die Lesbarkeit nicht (vorher/nachher) – eine "
                           "Politur ohne Messung ist Papier (#712)."))
    if "LESBARKEITS_SCHWELLE" not in vertrag:
        out.append(("C36", "scripts/endredaktion.py: `politur_pruefen` "
                           "vergleicht nicht gegen die importierte Schwelle – "
                           "die Wirkung bleibt unbelegt (#712)."))
    # (c) Die rote Lesbarkeits-Klasse bekommt die Politur.
    lauf = _c36_funktionstext(ed, "lauf")
    # Der Vergleich ist SEMANTISCH, nicht nur ein Substring: die Zuweisung
    # muss aus den roten Codes UND der Klasse E6 berechnet werden. Ein
    # `heilbares_rot = False` (Sabotage) enthaelt den Substring "heilbares_rot"
    # - der alte Vergleich haette die Sackgasse nicht gesehen.
    m_heilbar = re.search(r"heilbares_rot\s*=\s*([^\n]+)", lauf)
    if (not m_heilbar or "rote_codes" not in m_heilbar.group(1)
            or '"E6"' not in m_heilbar.group(1)):
        out.append(("C36", "scripts/endredaktion.py: E6 rot (Flesch < 45) "
                           "läuft ohne Politur – die Lesbarkeits-Klasse wäre "
                           "wieder eine Sackgasse (#712)."))
    # (d) Deterministisch zuerst – über die BIBLIOTHEK des Heilers.
    fixe = _c36_funktionstext(ed, "deterministische_fixes")
    helfer_e6 = _c36_funktionstext(ed, "_lesbarkeit_deterministisch")
    if '"E6"' not in fixe or "_lesbarkeit_deterministisch(" not in fixe:
        out.append(("C36", "scripts/endredaktion.py: `deterministische_fixes` "
                           "behandelt E6 nicht – die Lesbarkeit hätte keinen "
                           "Fix ohne KI (#712)."))
    if ("lesbarkeit_heiler.stufe_a" not in helfer_e6
            or "verifiziere" not in helfer_e6):
        out.append(("C36", "scripts/endredaktion.py: der Heiler läuft nicht "
                           "als Bibliothek (Stufe A + Tor) – eine zweite "
                           "Satz-Zerlegung im Haus wäre eine zweite Wahrheit "
                           "(#585/#712)."))
    # (e) Der Schreiber prüft, was über ihn entscheidet (Lehre #612).
    if "def lesbarkeit_sichern(" not in news:
        out.append(("C36", "scripts/news_writer.py misst die Lesbarkeit nicht "
                           "vor dem Schreiben – Ausschuss entsteht im "
                           "Generator (#712)."))
    # Der Aufruf zaehlt, nicht die Definition: `def lesbarkeit_sichern(content...`
    # enthielt den gesuchten Substring und liess die Pruefung immer gruen.
    if not re.search(r"=\s*lesbarkeit_sichern\(", news):
        out.append(("C36", "scripts/news_writer.py: `lesbarkeit_sichern` ist "
                           "nicht verdrahtet – die Messung wäre toter Code "
                           "(#712)."))
    # (f) Der Heiler kennt die Nachsorge-Auswahl (die `read_draft`-Klasse).
    if "def hole_entwuerfe(" not in heiler or '"--entwuerfe"' not in heiler:
        out.append(("C36", "scripts/lesbarkeit_heiler.py: die Auswahl "
                           "`--entwuerfe` (alle Entwürfe unter der Schwelle) "
                           "fehlt – die gemeldete Klasse bliebe unbehandelt "
                           "(#712)."))
    # (f2) Die Kette ruft die Nachsorge wirklich – eine Auswahl, die niemand
    #      fährt, ist die nächste „Deckung ohne Wirkung" (#609): Der Befund
    #      aus #712 verschwände dann nur so lange, bis der Vorrat wächst.
    kette = ""
    for pfad, inhalt in (wflows or {}).items():
        if os.path.basename(pfad) == C36_KETTE_WORKFLOW:
            kette = inhalt or ""
    if not kette:
        kette = _read(os.path.join(root, ".github", "workflows",
                                   C36_KETTE_WORKFLOW))
    if C36_KETTE_AUFRUF not in kette:
        out.append(("C36", f".github/workflows/{C36_KETTE_WORKFLOW} ruft die "
                           "Nachsorge-Auswahl nicht "
                           f"(`{C36_KETTE_AUFRUF}`) – die read_draft-Klasse "
                           "hätte wieder keinen Aufrufer (#712)."))
    # (g) Regressionstest – ein Vertrag ohne Test ist Prosa.
    for name in C36_TESTS:
        pfad = os.path.join(root, "scripts", "tests", name)
        if not os.path.isfile(pfad):
            out.append(("C36", f"scripts/tests/{name} fehlt – der Vertrag "
                               "‚Die Nachsorge beweist die Kennzahl‘ wäre "
                               "ungetestet (#712)."))
            continue
        try:
            with open(pfad, encoding="utf-8") as fh:
                test_text = fh.read()
        except OSError:
            continue
        if "TestPoliturWirkung" not in test_text:
            out.append(("C36", f"scripts/tests/{name}: die Wirkungs-Tests "
                               "(`TestPoliturWirkung`) fehlen (#712)."))
    # (g2) Die Sicherung des Schreibers ist getestet – ein Versprechen ohne
    #      Test ist Prosa. Genau diese Lücke hat #712 offengelegt: Der
    #      Schreiber maß nichts, und keine Prüfung fragte danach.
    schreiber_test = os.path.join(root, "scripts", "tests",
                                  "test_news_writer_lesbarkeit.py")
    if not os.path.isfile(schreiber_test):
        out.append(("C36", "scripts/tests/test_news_writer_lesbarkeit.py "
                           "fehlt – die Lesbarkeits-Sicherung des Schreibers "
                           "wäre ungetestet (#712)."))
    else:
        try:
            with open(schreiber_test, encoding="utf-8") as fh:
                test_text = fh.read()
        except OSError:
            test_text = ""
        for pflicht in ("lesbarkeit_sichern", "NEW_FLESCH_MIN"):
            if pflicht not in test_text:
                out.append(("C36", f"test_news_writer_lesbarkeit.py prüft "
                                   f"`{pflicht}` nicht – der Wirkungsvertrag "
                                   "des Schreibers bleibt behauptet (#712)."))
    # (h) Der scharfe Teil: der Selbsttest der Nachsorge läuft JETZT (Exit 0).
    #     In `--quick` wird nur die Quelltext-Prüfung gefahren.
    if quick:
        return out
    bin_ = python_bin or sys.executable or "python3"
    try:
        lauf_ergebnis = subprocess.run(
            [bin_, os.path.join(root, "scripts", "endredaktion.py"),
             C36_SELFTEST_TAKT],
            cwd=root, capture_output=True, text=True, timeout=300)
    except (OSError, subprocess.TimeoutExpired) as exc:
        out.append(("C36", f"Endredaktions-Selbsttest nicht ausführbar "
                           f"({exc.__class__.__name__}) – fail-closed."))
        return out
    if lauf_ergebnis.returncode != 0:
        zeilen = ((lauf_ergebnis.stdout or "")
                  + (lauf_ergebnis.stderr or "")).strip().splitlines()
        out.append(("C36", "Endredaktions-Selbsttest ROT: "
                           + (zeilen[-1][:160] if zeilen
                              else f"Exit {lauf_ergebnis.returncode}")))
    return out


# --- C37: Der Befund hat einen Schließpfad (Pinterest P8, #729, 13.10.2026) --
#
# Befund: Der Pinterest-Watchdog meldete „Pinterest-Check: Probleme gefunden“
# mit genau EINEM offenen Posten – fünf Hashtags in einer `pin_description`
# (P8, „5 Hashtags (max. 3)“). Es war der einzige offene Posten des Reports,
# und P8 heilte nichts – der Watchdog schließt sein Issue aber nur bei Exit 0.
# Der Befund wurde also jeden Tag neu gemessen und jeden Tag neu gemeldet:
# dieselbe Bauart wie C29 (ein harter Blocker braucht einen Heiler).
#
# Beim Heilen kamen zwei blinde Flecken derselben Prüfung ans Licht:
#
#   1. Beide Prüfer zählten Hashtags mit einem Muster, das Umlaute
#      ausschließt (`#([a-z0-9]+)` bzw. `[A-Za-z0-9]+`). `#zählerstand` galt
#      damit als „#z“, `#ersteWohnung` als „#erste“ – die Umlaut-Regel
#      dahinter war toter Code, und beide Tags standen im Bestand.
#   2. `pinterest_seo_healer.py` (H6) sah die Klasse in seinem Audit, hielt
#      den Text aber weiter für gültig (nur Länge und `&`) und überschrieb
#      ihn nie: Prüfer und Heiler widersprachen sich.
#
# Der Vertrag in sieben Sätzen:
#   a) EINE Quelle: die Regel H1–H6 (max. 3, nur [a-z0-9], 3–24 Zeichen,
#      Zahlenschilder sind keine Tags, Block am Textende) lebt in
#      `scripts/pinterest_hashtags.py` – und die Datei ist eine Wache (C6).
#   b) Kein zweites Maximum: die Pinterest-Schreiber importieren die SSOT;
#      eine eigene Zahl im Schreiber ist ein Befund (#585).
#   c) Der Melder HEILT: P8 saniert die `pin_description` an der Quelle
#      (`--fix`, idempotent, fail-closed ohne Wirkung) – das ist der
#      Schließpfad, ohne den das Issue ein Dauerläufer bleibt.
#   d) Der SEO-Heiler widerspricht sich nicht mehr: seine Gültigkeitsprüfung
#      fragt dieselbe SSOT (`ph.ist_konform`).
#   e) Die Wirkung steht am Bestand: keine `pin_description` im Repo trägt
#      einen Hashtag-Fehler – ein neuer Artikel mit fünf Tags macht C37 rot,
#      bevor der Watchdog ein Issue eröffnet.
#   f) Der Quellfingerabdruck kennt die Regel (Report-Schema 4) – sonst wäre
#      der PINTEREST-REPORT „frisch“ ohne diese Prüfung.
#   g) Regressionstest + Selbsttest/Wirkungsprobe laufen JETZT (Exit 0).
C37_MODUL = "pinterest_hashtags.py"
#: Schreiber und Leser der Pin-Hashtags – eine Regel, keine Kopie.
C37_NUTZER = ("pinterest_check.py", "pinterest_seo_healer.py",
              "pinterest_duplicate_guard.py", "pinterest_pin_text_sync.py",
              "pinterest_engine.py", "generate_pins.py", "engine_generate.py",
              "spam_guard.py")
#: Der Schließpfad: Prüfen UND heilen in einem Lauf.
C37_SCHLIESSPFAD = "pinterest_check.py"
#: Marker der Regel selbst (Modul) – fehlt einer, ist die Regel unvollständig.
C37_REGEL_MARKER = ("HASHTAG_MAX = 3", "HASHTAG_MIN_LEN", "HASHTAG_MAX_LEN",
                    "BESCHREIBUNG_MAX = 500", "def falte(", "def normalisiere(",
                    "def ist_gueltig(", "def befunde(", "def heile(",
                    "def tags_bauen(", "--selftest", "--wirkungsprobe")
#: Marker des Schließpfads im Melder (Quelle prüfen, heilen, belegen).
C37_SCHLIESS_MARKER = (
    ("def _check_pin_descriptions(", "die Prüfung der Quelle fehlt"),
    ("ph.befunde(", "die Quelle wird nicht gegen die SSOT gemessen"),
    ("ph.heile(", "der Befund hat keinen Heiler – das Issue bliebe offen"),
    ("SOURCE_HEALED", "die Heilung dieses Laufs ist nirgends belegt"),
    ("def _report_zeilen(", "der Report ist nicht aus dem Lauf rekonstruierbar"),
    ("scripts/pinterest_hashtags.py",
     "der Quellfingerabdruck kennt die Hashtag-Regel nicht (Report-Schema)"),
)
#: Die Auslieferung, die den Heiler fahren muss (sonst gibt es kein Grün).
C37_WORKFLOW = "pinterest-watchdog.yml"
#: Testklassen, die den Vertrag tragen – ein Vertrag ohne Test ist Prosa.
C37_TESTS = {"test_pinterest_hashtags.py": ("HashtagRegelTests", "HeilungTests",
                                            "BestandsprobeTests", "ApiGrenzeTests",
                                            "WirkungsprobeTests"),
             "test_pinterest_check.py": ("PinterestHashtagHealingTests",
                                         "PinterestP4ErzeugerTests",
                                         "PinterestReportHonestyTests")}


def _c37_hashtag_bestand(root=BLOG_DIR):
    """Jede `pin_description` des Bestands gegen die SSOT-Regel (Wirkung)."""
    sys.path.insert(0, os.path.join(root, "scripts"))
    try:
        import pinterest_hashtags as ph  # noqa: PLC0415
    except Exception as exc:  # noqa: BLE001 – Importfehler ist ein Befund
        return [("C37", f"scripts/{C37_MODUL} nicht importierbar: {exc}")]
    out = []
    muster = re.compile(r'^pin_description:\s*"?(.*?)"?\s*$', re.M)
    for pfad in sorted(glob.glob(os.path.join(root, "content", "posts", "*",
                                              "index.md"))):
        try:
            with open(pfad, encoding="utf-8") as fh:
                text = fh.read()
        except OSError:
            continue
        treffer = muster.search(text)
        if not treffer:
            continue
        funde = ph.befunde(treffer.group(1))
        if funde:
            out.append(("C37", f"{os.path.basename(os.path.dirname(pfad))}: "
                               "pin_description nicht hashtag-konform – "
                               + "; ".join(funde)))
    return out


def c37_befund_hat_einen_schliespfad(script_texts, wflows, root=BLOG_DIR,
                                     python_bin=None, quick=False):
    """Der P8-Befund muss heilbar sein – sonst ist das Melden ein Dauerläufer."""
    out = []
    modul = script_texts.get(C37_MODUL, "")
    if not modul.strip():
        out.append(("C37", f"scripts/{C37_MODUL} fehlt – die Hashtag-Regel "
                           "hätte keine Quelle (#729)."))
        return out
    for marker in C37_REGEL_MARKER:
        if marker not in modul:
            out.append(("C37", f"scripts/{C37_MODUL}: `{marker}` fehlt – die "
                               "Hashtag-Regel ist unvollständig (#729)."))
    if C37_MODUL not in GUARDS:
        out.append(("C37", f"scripts/{C37_MODUL} steht nicht im vertraglichen "
                           "Minimum (GUARDS/C6) – sein Selbsttest liefe nie."))
    # (b) Eine Regel, keine Kopie: jeder Schreiber importiert die SSOT und
    #     führt kein eigenes Maximum.
    for name in C37_NUTZER:
        text = script_texts.get(name, "")
        if not text.strip():
            out.append(("C37", f"scripts/{name} nicht lesbar – die Bindung an "
                               "die Hashtag-SSOT ist nicht prüfbar (#729)."))
            continue
        if "import pinterest_hashtags" not in text:
            out.append(("C37", f"scripts/{name} importiert die Hashtag-SSOT "
                               "nicht – ein zweiter Schreiber mit eigener Regel "
                               "ist die Ursache, nicht die Heilung (#729)."))
        elif re.search(r"HASHTAG_MAX\s*=\s*\d+", text):
            out.append(("C37", f"scripts/{name} führt ein eigenes Hashtag-"
                               "Maximum – die Zahl kommt aus der SSOT (#585)."))
    # (c) Der Schließpfad im Melder.
    melder = script_texts.get(C37_SCHLIESSPFAD, "")
    for marker, befund in C37_SCHLIESS_MARKER:
        if marker not in melder:
            out.append(("C37", f"scripts/{C37_SCHLIESSPFAD}: `{marker}` fehlt – "
                               f"{befund} (#729)."))
    # (d) Der SEO-Heiler widerspricht sich nicht mehr.
    heiler = script_texts.get("pinterest_seo_healer.py", "")
    if "ph.ist_konform(" not in heiler:
        out.append(("C37", "scripts/pinterest_seo_healer.py prüft die Hashtag-"
                           "Konformität nicht über die SSOT – dann hält er einen "
                           "falschen Text weiter für gültig (#729)."))
    if "ph.HASHTAG_MAX" not in heiler:
        out.append(("C37", "scripts/pinterest_seo_healer.py bezieht sein "
                           "Hashtag-Maximum nicht aus der SSOT (#585)."))
    # (e) Die Wirkung am Bestand – nicht die Absicht im Quelltext.
    out.extend(_c37_hashtag_bestand(root))
    # (f) Die Auslieferung fährt den Heiler.
    wf = ""
    for pfad, inhalt in (wflows or {}).items():
        if os.path.basename(pfad) == C37_WORKFLOW:
            wf = inhalt or ""
    if not wf:
        wf = _read(os.path.join(root, ".github", "workflows", C37_WORKFLOW))
    if wf and f"{C37_SCHLIESSPFAD} --fix" not in wf:
        out.append(("C37", f".github/workflows/{C37_WORKFLOW} ruft "
                           f"`{C37_SCHLIESSPFAD} --fix` nicht – der Heiler "
                           "hätte keinen Fahrer, der Befund bliebe stehen "
                           "(#729)."))
    # (g) Regressionstest – ein Vertrag ohne Test ist Prosa.
    for name, klassen in C37_TESTS.items():
        pfad = os.path.join(root, "scripts", "tests", name)
        if not os.path.isfile(pfad):
            out.append(("C37", f"scripts/tests/{name} fehlt – der Vertrag "
                               "‚Der Befund hat einen Schließpfad‘ wäre "
                               "ungetestet (#729)."))
            continue
        try:
            with open(pfad, encoding="utf-8") as fh:
                test_text = fh.read()
        except OSError:
            continue
        for klasse in klassen:
            if klasse not in test_text:
                out.append(("C37", f"scripts/tests/{name}: die Testklasse "
                                   f"`{klasse}` fehlt (#729)."))
    # (h) Der scharfe Teil: Selbsttest und Wirkungsprobe laufen JETZT (Exit 0).
    #     In `--quick` wird nur die Quelltext-/Bestandsprüfung gefahren.
    if quick:
        return out
    bin_ = python_bin or sys.executable or "python3"
    for takt, was in (("--selftest", "Selbsttest"),
                      ("--wirkungsprobe", "Wirkungsprobe")):
        try:
            lauf = subprocess.run(
                [bin_, os.path.join(root, "scripts", C37_MODUL), takt],
                cwd=root, capture_output=True, text=True, timeout=180)
        except (OSError, subprocess.TimeoutExpired) as exc:
            out.append(("C37", f"Hashtag-{was} nicht ausführbar "
                               f"({exc.__class__.__name__}) – fail-closed."))
            continue
        if lauf.returncode != 0:
            zeilen = ((lauf.stdout or "")
                      + (lauf.stderr or "")).strip().splitlines()
            out.append(("C37", f"Hashtag-{was} ROT: "
                               + (zeilen[-1][:160] if zeilen
                                  else f"Exit {lauf.returncode}")))
    return out


# --- C38: Werkzeug blockiert nie die Auslieferung (#740, 14.10.2026) --------
#
# Befund: Zwischen 01:58 und 04:45 UTC am 14.10.2026 scheiterte der
# `deploy`-Job zehnmal in Folge am Schritt „Quote-Nachfüllung nach
# Gate-Verlust (Re-Queue + Reserve → Min)". Der Schritt steht VOR dem Upload
# des Pages-Artefakts: Die Live-Site fror ein, obwohl kein einziger Artikel
# beanstandet war. Die Ursache war ein fehlendes Wörterbuch – `hunspell` ist
# in sechs Workflows installiert, im `deploy`-Job nie. Der Mess-Schritt
# stürzte ab, der Exit-Code ging ungeprüft an GitHub, die Auslieferung starb
# an einem WERKZEUG.
#
# Das ist nicht derselbe Fehler wie #676, sondern seine Klasse: C34 hat EINEN
# Schritt (die Release-Scorecard) gelehrt, zwischen Inhalt und Werkzeug zu
# unterscheiden. Die anderen 60 Schritte des Jobs haben es nie gelernt. Eine
# Heilung, die nur den Schritt repariert, der gerade gebrannt hat, ist keine
# Dauerheilung – sie ist eine Warteschlange.
#
# Der Vertrag in sechs Sätzen:
#   a) REGISTER: Jeder Schritt des deploy-Jobs ist in
#      `data/blustradius-deploy.yml` mit seiner Klasse deklariert
#      (infra | inhalt | gate-selbsttest | werkzeug). Ein neuer Schritt ohne
#      Eintrag ist ein Befund, kein Zufall.
#   b) ZWEI AUSGÄNGE: Wer messen kann, wertet seinen Exit-Code aus. Exit 1 =
#      Inhaltsbefund, stoppt hart. Alles andere = Werkzeugbefund, meldet und
#      liefert weiter.
#   c) EIN MELDEWEG: Werkzeugbefunde laufen über `scripts/werkzeugbefund.py`
#      in EINEN Sammelkanal und EIN Output-Paar. Pro Schritt ein eigenes
#      `*_werkzeugfehler`-Output zu bauen, ist die Copy-Paste-Klasse, die
#      diesen Ausfall erzeugt hat.
#   d) MESSKETTE: Kein Job ruft ein messendes Skript auf, ohne das Werkzeug
#      vorher zu installieren (`measurement_chain.py --audit-workflows`), und
#      der Mess-Einstieg fragt VOR dem ersten Kandidaten (Vorflug).
#   e) URTEIL STATT FRAGE: Der Watchdog benennt bei einer Blockade die
#      KLASSE des Schritts und sagt, was zu tun ist – ein Ticket, das fragt
#      „darf das blockieren?", erzieht zum Wegsehen (Lektion WF-A535 #529).
#   f) Regressionstest – ein Vertrag ohne Test ist Prosa.
C38_REGISTER = os.path.join("data", "blustradius-deploy.yml")
C38_MELDER = "werkzeugbefund.py"
C38_WACHE = "blustradius_register.py"
C38_MESSKETTE = "measurement_chain.py"
C38_SAMMLER_ID = "id: werkzeugbefunde"
C38_TESTS = ("test_blustradius_register.py", "test_werkzeugbefund.py",
             "test_measurement_chain.py")


def c38_werkzeug_blockiert_nie(script_texts, wflows, root=BLOG_DIR,
                               python_bin=None):
    out = []
    bin_ = python_bin or "python3"
    melder = (script_texts or {}).get(C38_MELDER, "")
    wache = (script_texts or {}).get(C38_WACHE, "")
    kette = (script_texts or {}).get(C38_MESSKETTE, "")
    watchdog = (script_texts or {}).get("bot_watchdog.py", "")
    release = (script_texts or {}).get("publication_release.py", "")
    deploy = ""
    for pfad, inhalt in (wflows or {}).items():
        if os.path.basename(str(pfad)) == "deploy.yml":
            deploy = inhalt or ""

    # (a) Register ----------------------------------------------------------
    if not os.path.isfile(os.path.join(root, C38_REGISTER)):
        out.append(("C38", f"{C38_REGISTER} fehlt – ohne das Register weiß "
                           "niemand, welcher Deploy-Schritt die Auslieferung "
                           "anhalten DARF (#740)."))
    if not wache:
        out.append(("C38", f"scripts/{C38_WACHE} fehlt – das Register wäre "
                           "Prosa ohne Prüfer (#740)."))
    else:
        for baustein, sinn in (
                ("def pruefe(", "die Vollständigkeitsprüfung Register ↔ Workflow"),
                ("def klassifiziere(", "die Klassenauskunft für den Watchdog"),
                ("def urteil(", "das Urteil, das im Ticket steht"),
                ("--check", "der CI-Aufruf"),
                ("--selftest", "der Selbsttest (C6)")):
            if baustein not in wache:
                out.append(("C38", f"scripts/{C38_WACHE}: {baustein} fehlt – "
                                   f"ohne {sinn} ist die Wache keine (#740)."))

    # (b)+(c) Ein Meldeweg, ein Sammler, ein Output-Paar ---------------------
    if not melder:
        out.append(("C38", f"scripts/{C38_MELDER} fehlt – jeder Schritt baute "
                           "sich seinen eigenen Meldeweg, und genau diese "
                           "Copy-Paste-Klasse war der Ausfall (#740)."))
    else:
        if "--melden" not in melder or "--sammeln" not in melder:
            out.append(("C38", f"scripts/{C38_MELDER}: --melden/--sammeln "
                               "fehlen – der gemeinsame Kanal ist nicht "
                               "benutzbar (#740)."))
        if "return 0" not in melder and "SystemExit(0)" not in melder:
            out.append(("C38", f"scripts/{C38_MELDER} kann mit != 0 enden – "
                               "ein MELDER, der den Lauf abbricht, ist die "
                               "Wiederholung des Befunds (#227/#740)."))
    if deploy:
        if C38_SAMMLER_ID not in deploy:
            out.append(("C38", "deploy.yml: der Sammelschritt "
                               "(`id: werkzeugbefunde`) fehlt – gemeldete "
                               "Werkzeugbefunde erreichen das Siegel nicht "
                               "(#740)."))
        if "werkzeugbefunde_anzahl" not in deploy:
            out.append(("C38", "deploy.yml: das Output-Paar der "
                               "Werkzeugbefunde fehlt – `release-seal` kann "
                               "sie nicht lesen (#740)."))
        if "WERKZEUGBEFUNDE" not in deploy:
            out.append(("C38", "deploy.yml: `release-seal` liest die "
                               "Werkzeugbefunde nicht – ein Lauf mit totem "
                               "Werkzeug bliebe still grün (#740)."))
    else:
        out.append(("C38", ".github/workflows/deploy.yml fehlt – der Vertrag "
                           "ist nicht prüfbar."))

    # (d) Messkette ---------------------------------------------------------
    if not kette:
        out.append(("C38", f"scripts/{C38_MESSKETTE} fehlt – dann misst "
                           "wieder jeder Workflow nach Gedächtnis, ob er "
                           "hunspell braucht (#740)."))
    else:
        for baustein, sinn in (("def status(", "die Laufzeit-Auskunft"),
                               ("def require(", "der Vorflug vor dem ersten "
                                                "Kandidaten"),
                               ("def audit_workflows(", "die statische "
                                                        "Vollständigkeit")):
            if baustein not in kette:
                out.append(("C38", f"scripts/{C38_MESSKETTE}: {baustein} fehlt "
                                   f"– ohne {sinn} bleibt die Messkette eine "
                                   f"Absichtserklärung (#740)."))
        if "measurement_chain" not in release or "require(" not in release:
            out.append(("C38", "publication_release.py fragt die Messkette "
                               "nicht VOR der Nachfüllung – der Befund käme "
                               "wieder als Traceback nach dem Hugo-Build "
                               "(#740)."))
    # Der echte Lauf: misst irgendwo jemand ohne Werkzeug?
    pfad_kette = os.path.join(root, "scripts", C38_MESSKETTE)
    if os.path.isfile(pfad_kette):
        try:
            lauf = subprocess.run([bin_, pfad_kette, "--audit-workflows"],
                                  cwd=root, capture_output=True, text=True,
                                  timeout=180)
        except (OSError, subprocess.TimeoutExpired) as exc:
            out.append(("C38", f"Messketten-Audit nicht ausführbar "
                               f"({exc.__class__.__name__}) – fail-closed."))
        else:
            if lauf.returncode != 0:
                zeilen = [z.strip(" -") for z in (lauf.stdout or "").splitlines()
                          if z.strip().startswith("-")]
                out.append(("C38", "Messkette unvollständig: "
                                   + (zeilen[0][:220] if zeilen
                                      else f"Exit {lauf.returncode}")))

    # Der echte Lauf: kennt das Register jeden Schritt?
    pfad_wache = os.path.join(root, "scripts", C38_WACHE)
    if os.path.isfile(pfad_wache):
        try:
            lauf = subprocess.run([bin_, pfad_wache, "--check"], cwd=root,
                                  capture_output=True, text=True, timeout=180)
        except (OSError, subprocess.TimeoutExpired) as exc:
            out.append(("C38", f"Blustradius-Register nicht prüfbar "
                               f"({exc.__class__.__name__}) – fail-closed."))
        else:
            if lauf.returncode != 0:
                zeilen = [z.strip(" -") for z in (lauf.stdout or "").splitlines()
                          if z.strip().startswith("-")]
                out.append(("C38", "Blustradius-Vertrag verletzt: "
                                   + (zeilen[0][:220] if zeilen
                                      else f"Exit {lauf.returncode}")))

    # (e) Der Watchdog urteilt ----------------------------------------------
    if "def blockade_klasse(" not in watchdog:
        out.append(("C38", "bot_watchdog.py: `blockade_klasse()` fehlt – das "
                           "Ticket könnte die Klasse des blockierenden "
                           "Schritts nicht nennen und müsste wieder fragen "
                           "(#740)."))
    if "BLUSTRADIUS_KLASSE" not in watchdog:
        out.append(("C38", "bot_watchdog.py: der Befund trägt die Klasse nicht "
                           "als Beleg – ohne sie ist das Urteil nicht "
                           "nachprüfbar (#740)."))

    # (f) Regressionstests ---------------------------------------------------
    for name in C38_TESTS:
        if not os.path.isfile(os.path.join(root, "scripts", "tests", name)):
            out.append(("C38", f"scripts/tests/{name} fehlt – der Vertrag "
                               "„Werkzeug blockiert nie die Auslieferung“ "
                               "wäre ungetestet (#740)."))
    return out


# --- C39: Eine Wache ist ganz oder gar nicht (WF-6F7F / #783, 16.10.2026) --
#
# Befund: PR #776 hat beim Rebase in `scripts/redaktions_standard.py` Kopf und
# Selbsttest aus der neueren Fassung (#766, Faustregel-POOL) behalten und den
# RS3-Rumpf aus der älteren genommen („Faustregel-Konflikte zugunsten der
# themenspezifischen Varianten aufgelöst"). Ergebnis: eine syntaktisch gültige,
# in sich widersprüchliche Datei. `main()` rief fünf Funktionen auf, die es
# nicht mehr gab; der eingefrorene Selbsttest las drei Konstanten, die es nicht
# mehr gab. Folgen: `--selftest` Exit 2 (Lauf 38893209063 → Meldung #783),
# Qualitäts-Gate rot ab 15.10. 18:19 (Lauf 38784603892, Schritt
# „Governance-Selbsttests …"), Regression rot (38784546132), und der Heilpfad
# der Redaktions-Wache war für jeden echten Lauf ein `NameError`.
#
# Der Vertrag hat vier Teile:
#   a) Die Wache ist da, prüft die drei Klassen und hat einen Selbsttest.
#   b) Sie steht im vertraglichen Minimum (GUARDS/C6) – sonst liefe ihr
#      Selbsttest in keinem Gate.
#   c) Der LIVE-Lauf über den echten Quelltext ist still – gerufen über
#      DIESELBE Funktion, die auch die Wache benutzt (`befunde`); eine zweite
#      Messung wäre die nächste Doppel-Wahrheit.
#   d) Sie ist verdrahtet: Das Qualitäts-Gate ruft `governance_contract.py
#      --quick` (hier läuft C39), und der Regressionstest existiert.
C39_WACHE = "wachen_vertrag.py"
C39_KLASSEN = ("W1-KONFLIKT-MARKER", "W2-HALBER-AUFRUF", "W3-HALBE-KONSTANTE")
C39_TEST = "test_wachen_vertrag.py"
C39_GATE = "link-check.yml"
C39_GATE_AUFRUF = "governance_contract.py --quick"


def _c39_modul(root=BLOG_DIR):
    """Die Wache importieren (ein Fehler ist ein Befund, kein Absturz)."""
    sys.path.insert(0, os.path.join(root, "scripts"))
    try:
        import wachen_vertrag  # noqa: PLC0415
        return wachen_vertrag, ""
    except Exception as exc:  # noqa: BLE001
        return None, (f"scripts/{C39_WACHE} nicht importierbar: "
                      f"{exc.__class__.__name__}: {exc}")


def c39_wache_ist_ganz_oder_gar_nicht(script_texts, wflows, root=BLOG_DIR,
                                      live=True):
    out = []
    quelle = (script_texts or {}).get(C39_WACHE, "")
    if not quelle.strip():
        out.append(("C39", f"scripts/{C39_WACHE} fehlt – eine halbe Wache wäre "
                           "wieder unbewacht (#783)."))
        return out
    for klasse in C39_KLASSEN:
        if klasse not in quelle:
            out.append(("C39", f"scripts/{C39_WACHE}: Klasse {klasse} fehlt – "
                               "wer eine Klasse entfernt, entfernt den Vertrag "
                               "(#783)."))
    if '"--selftest"' not in quelle and "'--selftest'" not in quelle:
        out.append(("C39", f"scripts/{C39_WACHE} hat keinen `--selftest` (C6)."))
    if C39_WACHE not in GUARDS:
        out.append(("C39", f"scripts/{C39_WACHE} steht nicht im vertraglichen "
                           "Minimum (GUARDS/C6) – sein Selbsttest liefe nie."))
    if not os.path.isfile(os.path.join(root, "scripts", "tests", C39_TEST)):
        out.append(("C39", f"scripts/tests/{C39_TEST} fehlt – ein Vertrag ohne "
                           "Regressionstest ist Prosa (#783)."))
    gate = ""
    for pfad, inhalt in (wflows or {}).items():
        if os.path.basename(str(pfad)) == C39_GATE:
            gate = inhalt or ""
    if C39_GATE_AUFRUF not in gate:
        out.append(("C39", f"{C39_GATE} ruft `{C39_GATE_AUFRUF}` nicht – dann "
                           "läuft C39 in keinem Gate (#783)."))
    if live:
        from pathlib import Path  # noqa: PLC0415 – nur für diesen Aufruf
        modul, fehler = _c39_modul(root)
        if modul is None:
            out.append(("C39", fehler))
        else:
            try:
                funde = modul.befunde(Path(root))
            except Exception as exc:  # noqa: BLE001 – ein Absturz ist ein Befund
                out.append(("C39", f"scripts/{C39_WACHE}: Lauf nicht auswertbar: "
                                   f"{exc.__class__.__name__}: {exc}"))
                funde = []
            for f in funde[:12]:
                out.append(("C39", f"{f.klasse} {f.pfad}:{f.stelle} – {f.meldung}"))
            if len(funde) > 12:
                out.append(("C39", f"… und {len(funde) - 12} weitere Fund(e) – "
                                   f"Report: {modul.REPORT.name}"))
    return out


# --- C40: Keine Fremdmessung (Governance-Report #806, 19.10.2026) ----------
#
# Befund: Am 11.10.2026 wurde der Reichweiten-Dienst aus dem Frontend genommen
# (Skript, Einwilligungs-Banner). Seine ANBINDUNG lebte weiter: zwei Import-
# Skripte, je zwei Workflow-Schritte in zwei Workflows, ein Secret samt Live-
# Probe, vier Datenstände, ein Trichter, der eine Erfassung behauptete, die nicht
# stattfand – und zwei Info-Zeilen im Governance-Issue, jede Woche. Es gab keinen
# Ort, an dem „Anbindung ohne Dienst“ auffällt, und die Entfernung des Frontends
# hat die Anbindung nicht mitgenommen.
#
# Der Vertrag in vier Sätzen:
#   a) Die Wache ist da, kennt ihre fünf Klassen und hat einen Selbsttest.
#   b) Sie steht im vertraglichen Minimum (GUARDS/C6) – sonst liefe ihr
#      Selbsttest in keinem Gate.
#   c) Der LIVE-Lauf über den echten Quelltext ist still – gerufen über
#      DIESELBE Funktion, die auch die Wache benutzt (`befunde`); eine zweite
#      Messung wäre die nächste Doppel-Wahrheit.
#   d) Sie ist verdrahtet: Das Qualitäts-Gate ruft `governance_contract.py
#      --quick` (hier läuft C40) auf jeden Push und jede PR, und der
#      Regressionstest existiert. Kein Workflow musste dafür geändert werden.
C40_WACHE = "fremdmessung_sperre.py"
C40_KLASSEN = ("F1-DATEI", "F2-ANBINDUNG", "F3-ERWAEHNUNG", "F4-GEBAUT", "F5-AUSNAHME")
C40_TEST = "test_fremdmessung_sperre.py"
C40_GATE = "link-check.yml"
C40_GATE_AUFRUF = "governance_contract.py --quick"


def _c40_modul(root=BLOG_DIR):
    """Die Wache importieren (ein Fehler ist ein Befund, kein Absturz)."""
    sys.path.insert(0, os.path.join(root, "scripts"))
    try:
        import fremdmessung_sperre  # noqa: PLC0415
        return fremdmessung_sperre, ""
    except Exception as exc:  # noqa: BLE001
        return None, (f"scripts/{C40_WACHE} nicht importierbar: "
                      f"{exc.__class__.__name__}: {exc}")


def c40_keine_fremdmessung(script_texts, wflows, root=BLOG_DIR, live=True):
    out = []
    quelle = (script_texts or {}).get(C40_WACHE, "")
    if not quelle.strip():
        out.append(("C40", f"scripts/{C40_WACHE} fehlt – ohne die Sperre kehrt eine "
                           "Anbindung ohne Dienst unbemerkt zurück (#806)."))
        return out
    for klasse in C40_KLASSEN:
        if klasse not in quelle:
            out.append(("C40", f"scripts/{C40_WACHE}: Klasse {klasse} fehlt – "
                               "wer eine Klasse entfernt, entfernt die Sperre (#806)."))
    if '"--selftest"' not in quelle and "'--selftest'" not in quelle:
        out.append(("C40", f"scripts/{C40_WACHE} hat keinen `--selftest` (C6)."))
    if C40_WACHE not in GUARDS:
        out.append(("C40", f"scripts/{C40_WACHE} steht nicht im vertraglichen "
                           "Minimum (GUARDS/C6) – sein Selbsttest liefe nie."))
    if not os.path.isfile(os.path.join(root, "scripts", "tests", C40_TEST)):
        out.append(("C40", f"scripts/tests/{C40_TEST} fehlt – ein Vertrag ohne "
                           "Regressionstest ist Prosa (#806)."))
    gate = ""
    for pfad, inhalt in (wflows or {}).items():
        if os.path.basename(str(pfad)) == C40_GATE:
            gate = inhalt or ""
    if C40_GATE_AUFRUF not in gate:
        out.append(("C40", f"{C40_GATE} ruft `{C40_GATE_AUFRUF}` nicht – dann "
                           "läuft C40 in keinem Gate (#806)."))
    if live:
        from pathlib import Path  # noqa: PLC0415 – nur für diesen Aufruf
        modul, fehler = _c40_modul(root)
        if modul is None:
            out.append(("C40", fehler))
        else:
            try:
                funde = modul.befunde(Path(root))
            except Exception as exc:  # noqa: BLE001 – ein Absturz ist ein Befund
                out.append(("C40", f"scripts/{C40_WACHE}: Lauf nicht auswertbar: "
                                   f"{exc.__class__.__name__}: {exc}"))
                funde = []
            for f in funde[:12]:
                out.append(("C40", f"{f.klasse} {f.pfad}:{f.stelle} – {f.meldung}"))
            if len(funde) > 12:
                out.append(("C40", f"… und {len(funde) - 12} weitere Fund(e) – "
                                   f"`python3 scripts/{C40_WACHE}` zeigt sie alle."))
    return out


# --- C34: Auslieferung vor Siegel (Bot-Watchdog #676, 10.10.2026) ----------
#
# Befund: Vom 09.10.2026 02:12 bis 17:43 UTC scheiterte der `deploy`-Job 18×
# in Folge am Release-Scorecard-Schritt. Die Scorecard steht VOR der
# Auslieferung; ihr Fehlschlag ließ die Schritte 50–60 springen – inklusive
# „Artefakt für offizielles Pages-Deployment hochladen" – und der Job
# `pages-deployment` startete nie. Die Live-Site fror 15,5 Stunden ein, der
# um 14:02 UTC veröffentlichte Artikel lieferte HTTP 404 (Ticket #676).
#
# Der Vertrag in fünf Sätzen:
#   a) Ein MESS-Schritt wertet seinen Exit-Code aus: ein Inhaltsbefund stoppt
#      die Auslieferung, ein WERKZEUGFEHLER nicht.
#   b) Nach dem Auslieferungs-Beleg folgt im deploy-Job nichts mehr, was den
#      Job rot machen kann – Meldeschritte gehören hinter die Veröffentlichung.
#   c) Das Siegel wird NACH der Veröffentlichung gelegt (`release-seal`,
#      `if: always()`) und bleibt laut: kein stilles Scheingrün.
#   d) Der Watchdog benennt die URSACHE (blockierender Schritt), nicht nur den
#      HTTP-Status, und heilt selbst (`watchdog_recovery.py --live-site`).
#   e) Regressionstest – ein Vertrag ohne Test ist Prosa.
C34_SIEGEL_ID = "id: scorecard"
C34_ARTEFAKT_SCHRITT = "Artefakt für offizielles Pages-Deployment hochladen"
C34_ARTEFAKT_ID = "id: artefakt"
C34_SEAL_JOB = "  release-seal:"
C34_TESTS = ("test_deploy_publication_priority.py",
             "test_bot_watchdog_live_site.py")


def _c34_zweig(block, marker):
    """Schneidet einen `case`-Zweig aus einem Shell-Block."""
    if marker not in block:
        return ""
    start = block.index(marker)
    ende = block.find(";;", start)
    return block[start:] if ende < 0 else block[start:ende]


# --- C41: Der Schreiber misst vor dem Schreiben – auf JEDER Bahn (#806) ----
#
# DER BEFUND: Der Governance-Report #806 (19.10.2026) nannte als einzigen
# handlungsbedürftigen Befund zwei Entwuerfe unter der Publish-Schwelle 60
# (Flesch 54,2 / 54,9). Beide trugen `ki_redaktion: "claude"` – sie kamen aus
# der Rolle „Claude“ (`scripts/claude_writer.py`), dem Hauptproduzenten der
# langen Premium-Artikel.
#
# DIE URSACHE (dieselbe Bauart wie #612 und #712): Die Lehre „Wer schreibt,
# muss messen, was ueber ihn entscheidet“ war nur EINER Rolle gegeben worden.
# `news_writer.py` (Rolle „ChatGPT/News“) bekam `lesbarkeit_sichern()`;
# die Rolle „Claude“ und die Werkbank-Recycling-Bahn (`poppy_repurpose.py`)
# schrieben ungemessen in den Vorrat. Der Ausschuss entstand im Generator –
# und wurde Wochen spaeter von drei Wachen eingesammelt, bis der woechentliche
# Report die Klasse Woche fuer Woche namentlich meldete: #712 (12.10.) und
# #806 (19.10.) sind dieselbe Klasse in zwei Wochen. Ein Befund ohne
# Produzenten-Schutz ist ein Dauerlaeufer (C37).
#
# DER VERTRAG in fuenf Saetzen:
#   a) EINE Garantie fuer alle Schreiber: `scripts/lesbarkeit_schreiber.py`
#      (messen → Stufe A → Tor T1–T4 → ehrliche Restluecke).
#   b) Die Schwelle kommt aus der SSOT (`readability_check.NEW_FLESCH_MIN`) –
#      keine zweite Flesch-Zahl im Haus (Lehre #585).
#   c) Jeder Schreiber sichert VOR dem Schreiben: der Aufruf steht vor
#      `write_post` – sonst waere die Messung eine Nachricht.
#   d) Der Heiler laeuft als BIBLIOTHEK (keine zweite Satz-Zerlegung) und das
#      Tor entscheidet, was geschrieben wird.
#   e) Regressionstest + Selbsttest des Moduls laufen JETZT (Exit 0).
C41_MODUL = "lesbarkeit_schreiber.py"
#: Jede Bahn, die einen Artikel schreibt – ohne Ausnahme.
C41_SCHREIBER = ("news_writer.py", "claude_writer.py", "poppy_repurpose.py")
#: Regressionstest: ein Vertrag ohne Test ist Prosa.
C41_TESTS = ("test_lesbarkeit_schreiber.py",)
#: Der Aufruf der Garantie – Definitionen zaehlen nicht.
C41_AUFRUF = re.compile(r"(?:lesbarkeit_schreiber\.sichern|lesbarkeit_sichern)\s*\(")
#: Wo der Artikel gespeichert wird – danach ist „gemessen“ zu spaet.
C41_SCHREIBEN = re.compile(r"\bwrite_post\s*\(")


def _c41_aufrufe(text: str):
    """Alle Aufrufe der Garantie – ohne die Definition."""
    treffer = []
    for m in C41_AUFRUF.finditer(text):
        davor = text[:m.start()].rstrip()
        if davor.endswith("def") or davor.endswith("def "):
            continue
        treffer.append(m.start())
    return treffer


def c41_schreiber_misst_vor_dem_schreiben(script_texts, root=BLOG_DIR,
                                          python_bin=None, quick=False):
    """Jeder Weg, der einen Artikel schreibt, misst die Publish-Schwelle."""
    out = []
    modul = (script_texts or {}).get(C41_MODUL, "")
    if not modul.strip():
        out.append(("C41", f"scripts/{C41_MODUL} fehlt – ohne die Hausgarantie "
                           "schreibt jede Rolle ungemessen in den Vorrat (#806)."))
        return out
    # (a) Die Schwelle kommt aus der SSOT – keine zweite Zahl im Haus.
    if "readability_check" not in modul:
        out.append(("C41", f"scripts/{C41_MODUL} misst nicht über die SSOT "
                           "`readability_check` – eine eigene Messung wäre eine "
                           "zweite Wahrheit (#585/#806)."))
    if "NEW_FLESCH_MIN" not in modul:
        out.append(("C41", f"scripts/{C41_MODUL} liest die Schwelle nicht aus der "
                           "SSOT `readability_check.NEW_FLESCH_MIN` (#585)."))
    if re.search(r"NEW_FLESCH_MIN\s*=\s*[0-9]", modul):
        out.append(("C41", f"scripts/{C41_MODUL} definiert die Flesch-Schwelle "
                           "selbst – zweite Wahrheit (#585)."))
    # (b) Der Heiler laeuft als Bibliothek mit Tor – keine zweite Zerlegung.
    if "lesbarkeit_heiler" not in modul:
        out.append(("C41", f"scripts/{C41_MODUL} nutzt den Lesbarkeits-Heiler "
                           "nicht – der Schreiber baute eine eigene Satz-Zerlegung "
                           "(#612/#806)."))
    # Der Tor-AUFRUF zaehlt, nicht das Wort im Kommentar und nicht der
    # Selbsttest: geprueft wird die Funktion, die den Artikel schreibt.
    sichern_text = _c36_funktionstext(modul, "sichern")
    if not re.search(r"\.verifiziere\s*\(", sichern_text):
        out.append(("C41", f"scripts/{C41_MODUL} ruft das Tor "
                           "(`lesbarkeit_heiler.verifiziere`) nicht – eine Heilung "
                           "ohne Wirkungsnachweis ist Papier (C25/#806)."))
    # (c) Jeder Schreiber sichert VOR dem Schreiben.
    for name in C41_SCHREIBER:
        text = (script_texts or {}).get(name, "")
        if not text.strip():
            out.append(("C41", f"scripts/{name} nicht lesbar – die Bahn "
                               "„gemessen vor dem Schreiben“ ist nicht prüfbar "
                               "(#806)."))
            continue
        if "lesbarkeit_schreiber" not in text:
            out.append(("C41", f"scripts/{name} nutzt die Schreiber-Garantie "
                               "nicht – Ausschuss entsteht im Generator und "
                               "wird erst Wochen später gemeldet (#806)."))
            continue
        aufrufe = _c41_aufrufe(text)
        schreib = C41_SCHREIBEN.search(text)
        if not aufrufe:
            out.append(("C41", f"scripts/{name}: die Garantie ist nicht "
                               "verdrahtet – die Messung wäre toter Code (#806)."))
            continue
        if schreib and min(aufrufe) > schreib.start():
            out.append(("C41", f"scripts/{name} schreibt den Artikel, BEVOR er "
                               "misst – der Befund käme erst nach dem Schreiben "
                               "(#806)."))
    # (d) Regressionstest – ein Vertrag ohne Test ist Prosa.
    for name in C41_TESTS:
        pfad = os.path.join(root, "scripts", "tests", name)
        if not os.path.isfile(pfad):
            out.append(("C41", f"scripts/tests/{name} fehlt – die Zusage „jeder "
                               "Schreiber misst“ wäre ungetestet (#806)."))
            continue
        try:
            with open(pfad, encoding="utf-8") as fh:
                test_text = fh.read()
        except OSError:
            continue
        for pflicht in ("lesbarkeit_schreiber", "NEW_FLESCH_MIN"):
            if pflicht not in test_text:
                out.append(("C41", f"scripts/tests/{name} prüft `{pflicht}` nicht "
                                   "– der Wirkungsvertrag des Schreibers bliebe "
                                   "behauptet (#806)."))
    # (e) Der Selbsttest der Garantie laeuft JETZT (Exit 0). In `--quick` wird
    #     nur der Quelltext geprueft.
    if quick:
        return out
    bin_ = python_bin or sys.executable or "python3"
    try:
        lauf = subprocess.run(
            [bin_, os.path.join(root, "scripts", C41_MODUL), "--selftest"],
            cwd=root, capture_output=True, text=True, timeout=300)
    except (OSError, subprocess.TimeoutExpired) as exc:
        out.append(("C41", f"Selbsttest der Schreiber-Garantie nicht "
                           f"ausführbar ({exc.__class__.__name__}) – fail-closed."))
        return out
    if lauf.returncode != 0:
        zeilen = ((lauf.stdout or "")
                  + (lauf.stderr or "")).strip().splitlines()
        out.append(("C41", "Selbsttest der Schreiber-Garantie ROT: "
                   + (zeilen[-1][:160] if zeilen
                      else f"Exit {lauf.returncode}")))
    return out


# --- C42: Jeder Schritt des Governance-Gates hat einen lebenden Erzeuger ---
#
# DER BEFUND (Issue #806, 19.10.2026): Der Governance-Report #806 fuehrte
# zwei Info-Zeilen unter „Datenlagen & Status“ – beide zu einem Messweg, der
# es nicht (mehr) gab: ein Datenimport ohne Dienst und die Seitenaufrufe als
# Trichter-Nenner. Beide Zeilen kamen aus Schritten des Governance-Gates, deren
# Messquelle entfernt war. Ein Schritt ohne Erzeuger ist ein Schritt, der IMMER
# „Datenlage offen“ meldet: er sieht nie, wird nie gruen und beendet die
# Meldung nie – ein Dauerlaeufer im Report, eine Anbindung ohne Dienst.
#
# (Der Dienstname steht hier bewusst nicht: die Fremdmessung-Sperre C40
# verbietet ihn in lebenden technischen Dateien – auch in diesem Vertrag.
# Sie hat beim Bau dieser Regel den Autor selbst erwischt. Das ist die
# Wache, die man haben will.)
#
# DIE LEHRE (allgemeiner als der Dienstname): Ein Gate-Schritt darf nur
# existieren, solange sein Erzeuger lebt. Sonst produziert er eine Info-
# Zeile, die nichts misst und nichts beendet – und niemand merkt, dass die
# Quelle schon lange weg ist.
#
# DER VERTRAG in drei Saetzen:
#   a) Jeder Schritt mit Report benennt einen Erzeuger (Signatur + Skript).
#   b) Das Skript existiert noch – sonst „Datenlage offen“ ohne Ende.
#   c) Schritte ohne Report sind Ausnahmen und werden namentlich genannt
#      (C42_OHNE_ERZEUGER) – kein stiller Sammelplatz fuer Tote Schritte.
# `pflichtcheck` (Frist-Wache, 20.11.2026) hat wie `automation` keinen
# Befund-Report im Bestand: Der Befund kommt frisch aus dem Vertrag
# (`--frist-report` schreibt /tmp, der Gate liest es sofort) – ein Report-
# Datei-Scanner hätte hier nie etwas zu finden und würde "Datenlage offen"
# als Dauerzeile erzeugen. Beliebt ist der Pfad nicht, er ist dokumentiert.
C42_OHNE_ERZEUGER = ("automation", "build", "pflichtcheck")


def _gate_schritte(root=BLOG_DIR):
    """Die Schrittliste des Gates – ohne Nebenwirkung (nur der Import)."""
    sys.path.insert(0, os.path.join(root, "scripts"))
    try:
        import governance_gate  # noqa: PLC0415
    except Exception as exc:  # noqa: BLE001
        return None, f"scripts/governance_gate.py nicht importierbar: {exc}"
    return getattr(governance_gate, "STEPS", None) or {}, ""


def c42_gate_schritt_hat_erzeuger(steps, signaturen, root=BLOG_DIR):
    """Jeder Gate-Schritt braucht einen lebenden Erzeuger (rein, testbar)."""
    out = []
    if steps is None:
        return [("C42", "Die Schrittliste des Governance-Gates ist nicht lesbar "
                       "– ein toter Schritt wäre unsichtbar (#806).")]
    skripte = sorted(os.path.basename(p) for p in
                     glob.glob(os.path.join(root, "scripts", "*.py")))
    for name, meta in sorted(steps.items()):
        report = ""
        if isinstance(meta, dict):
            report = str(meta.get("report") or "")
        if not report:
            if name not in C42_OHNE_ERZEUGER:
                out.append(("C42", f"Gate-Schritt `{name}` hat keinen Report und "
                                   "keinen erklärten Erzeuger – er wäre eine "
                                   "Zeile ohne Messung (#806)."))
            continue
        sig = (signaturen or {}).get(name)
        if not sig:
            out.append(("C42", f"Gate-Schritt `{name}` (Report `{report}`) "
                               "benennt keinen Erzeuger – ohne Erzeuger meldet "
                               "er dauerhaft „Datenlage offen“ (#806)."))
            continue
        muster = sig[1] if len(sig) > 1 else ""
        if not any(re.search(muster, datei) for datei in skripte):
            out.append(("C42", f"Gate-Schritt `{name}` hat keinen lebenden "
                               f"Erzeuger mehr (Muster `{muster}` trifft keine "
                               "Datei in scripts/) – der Schritt würde dauerhaft "
                               "„Datenlage offen“ melden (#806)."))
    return out


# --- C43: Ein geparktes Ziel ist kein Pin-Ziel (#822, 24.10.2026) -----------
#
# Befund: Der Pinterest-Watchdog meldete vom 20. bis 24.10.2026 jeden Tag
# denselben Posten: „[P10] …dein-haus-sicher-schuetzen… Artikel-Seite ist ein
# Meta-Refresh-Alias – nicht direkt pinnen“. Der Artikel war am 19.10.2026
# nach dem Redaktions-Standard (RS1–RS3) geparkt (draft: true) und seine
# ehemalige URL in data/weiterleitungen.yaml als Regel C auf die
# Versicherungs-Pillar-Seite erklärt. Die Meta-Refresh-Seite war die GEWOLLTE
# Auslieferung. P10 maß die falsche Menge (alle Slugs statt der Live-Artikel)
# und hatte keinen Heiler – ein Befund ohne Schließpfad, exakt die Bauart C37.
#
# Beim Nachmessen kam die eigentliche Pinterest-Schwäche ans Licht: 7 von 46
# Pins im Masterplan zeigten auf Ziele, die keine Artikel-Seite mehr sind
# (4 geparkte Entwürfe, 3 URLs ohne Inhalt – davon 3 mit erklärter
# Weiterleitung, 4 ohne). Die Wache, die genau das prüft
# (pinterest_link_guard L1/L2), rief kein einziger Workflow auf: eine Wache
# ohne Fahrer. Und die Prüfung „ist das Ziel noch ein Artikel?“ existierte
# nirgends – deshalb stand dieselbe Frage in vier Skripten viermal anders.
#
# Der Vertrag in sieben Sätzen:
#   a) EINE QUELLE: scripts/pinterest_ziele.py beantwortet „ist dieses Ziel
#      noch ein Artikel?“ über weiterleitungen.live_urls() – dieselbe
#      Live-Definition wie url_wache und der Weiterleitungs-Vertrag im
#      deploy.yml-Gate. Eine zweite Draft-Erkennung ist ein Befund (Lehre #585).
#   b) RICHTIGE MENGE: P10 misst Live-Artikel. Eine geparkte URL mit
#      erklärter Weiterleitung ist Betriebszustand und steht ausdrücklich im
#      Report – „kein Befund“ heißt nicht „nicht gemessen“ (C2).
#   c) SCHLIESSFADEN: P10 heilt in beide Richtungen. Überdeckt eine
#      Weiterleitung einen LIVE-Artikel, gewinnt der Artikel (SSOT-Eintrag und
#      Alias-Seite weg, fail-closed bei mehrdeutiger Form). Eine verwaiste
#      Alias-Seite ohne SSOT-Eintrag wird entfernt; Handarbeit bleibt Befund.
#   d) KEIN ERFUNDENES ZIEL: P14 heilt nur über die SSOT. Regeln A/B
#      (gleichwertiger, geprüfter Live-Beitrag) werden umgeschrieben, alles
#      andere wird geparkt (kein Content-Verlust); Queue-Einträge werden
#      entfernt, nie geparkt.
#   e) WIRKUNG AM BESTAND: Kein Pin-Ziel in Masterplan oder Queue ist eine
#      Weiterleitung, ein Entwurf oder fehlend – der Vertrag misst die Daten,
#      nicht nur den Quelltext.
#   f) FAHRER: Der Pinterest-Watchdog fährt den Heiler (--fix) UND die
#      unabhängige Zielwache (pinterest_link_guard L1/L2). Eine Wache ohne
#      Fahrer war die Ursache, nicht die Heilung.
#   g) NACHWEIS: Quellfingerabdruck kennt SSOT und Zieldaten (Report-Schema 5);
#      Regressionstests + Selbsttest laufen im Vertrag.
C43_SSOT = "pinterest_ziele.py"
C43_SSOT_MARKER = ("def url_pfad(", "def ziel_status(", "def befunde(",
                   "def heile(", "RETARGET_REGELN", "ZULAESSIG",
                   "weiterleitungen", "--selftest")
C43_MELDER = "pinterest_check.py"
C43_MELDER_MARKER = (
    ("import pinterest_ziele as pz", "die Ziel-SSOT ist nicht angebunden"),
    ("def _p10_pruefen(", "P10 misst nicht über die Ziel-SSOT"),
    ("if geparkt and eintrag:",
     "die Betriebszustand-Ausnahme ist nicht an den Parkstand gebunden"),
    ("erklaert.append(", "der geparkte Betriebszustand wird nirgends belegt"),
    ("pz.entferne_weiterleitung(", "die Heilung des Live-Falls fehlt"),
    ("def _check_pin_ziele(", "es gibt keine Prüfung der Pin-Ziele (P14)"),
    ("pz.heile(", "P14 hat keinen Heiler – das Issue bliebe offen"),
    ("scripts/pinterest_ziele.py", "der Quellfingerabdruck kennt die Ziel-SSOT nicht"),
    ("data/weiterleitungen.yaml", "der Quellfingerabdruck kennt die SSOT nicht"),
)
C43_WORKFLOW = "pinterest-watchdog.yml"
C43_WORKFLOW_MARKER = (
    ("pinterest_check.py --fix", "der Heiler hätte keinen Fahrer"),
    ("pinterest_ziele.py --check", "die Zielwache wird nicht gefahren"),
    ("pinterest_link_guard.py", "die unabhängige Zielwache bleibt ohne Fahrer"),
)
C43_TESTS = {"test_pinterest_ziele.py": ("ZielStatusTests", "HeilungTests",
                                         "WeiterleitungsEintragTests"),
             "test_pinterest_check.py": ("PinterestP10ParkTests",
                                         "PinterestPinZielTests")}


def c43_geparktes_ziel_ist_kein_pin_ziel(script_texts, wflows,
                                         root=BLOG_DIR) -> list[tuple[str, str]]:
    """Ein geparktes, weitergeleitetes oder fehlendes Ziel ist kein Pin-Ziel."""
    out = []
    ssot = (script_texts or {}).get(C43_SSOT, "")
    if not ssot.strip():
        out.append(("C43", f"scripts/{C43_SSOT} fehlt – es gäbe keine Stelle, die "
                           "„ist dieses Ziel noch ein Artikel?“ beantwortet (#822)."))
        return out
    for marker in C43_SSOT_MARKER:
        if marker not in ssot:
            out.append(("C43", f"scripts/{C43_SSOT}: `{marker}` fehlt – die "
                               "Ziel-Regel ist unvollständig (#822)."))
    if "weiterleitungen.live_urls" not in ssot and "_weiterleitungs_modul" not in ssot:
        out.append(("C43", f"scripts/{C43_SSOT} benutzt nicht die Live-SSOT "
                           "(weiterleitungen.live_urls) – eine eigene Draft-Regel "
                           "wäre die zweite Wahrheit (#585)."))
    if C43_SSOT not in GUARDS:
        out.append(("C43", f"scripts/{C43_SSOT} steht nicht im vertraglichen Minimum "
                           "(GUARDS/C6) – sein Selbsttest liefe nie."))

    # (b)(c)(d) Der Melder misst die richtige Menge und hat einen Schließpfad.
    melder = (script_texts or {}).get(C43_MELDER, "")
    for marker, befund in C43_MELDER_MARKER:
        if marker not in melder:
            out.append(("C43", f"scripts/{C43_MELDER}: `{marker}` fehlt – "
                               f"{befund} (#822)."))
    if "def _check_no_redirect_on_article(" not in melder:
        out.append(("C43", "scripts/pinterest_check.py: P10 ist nicht mehr im "
                           "Lauf verdrahtet (#822)."))

    # (e) Wirkung am Bestand – nicht die Absicht im Quelltext.
    sys.path.insert(0, os.path.join(root, "scripts"))
    try:
        import pinterest_ziele as pz  # noqa: PLC0415
    except Exception as exc:  # noqa: BLE001 – Importfehler ist ein Befund
        out.append(("C43", f"scripts/{C43_SSOT} nicht importierbar: {exc}"))
        return out
    try:
        for b in pz.befunde(root):
            out.append(("C43", f"Pin Tag {b['tag']} ({b['titel'][:40]}) zeigt auf "
                               f"{b['pfad'] or 'kein Ziel'} – Status {b['status']}; "
                               "kein Pin auf eine Weiterleitung/einen Entwurf (#822)."))
    except pz.QuellenFehler as exc:
        out.append(("C43", f"Pin-Ziele nicht messbar ({exc}) – fail-closed (#822)."))

    # (f) Die Auslieferung fährt Heiler UND Zielwache.
    wf = ""
    for pfad, inhalt in (wflows or {}).items():
        if os.path.basename(str(pfad)) == C43_WORKFLOW:
            wf = inhalt or ""
    if not wf:
        wf = _read(os.path.join(root, ".github", "workflows", C43_WORKFLOW))
    if not wf:
        out.append(("C43", f".github/workflows/{C43_WORKFLOW} fehlt – ohne den Lauf "
                           "gäbe es weder Messung noch Heilung (#822)."))
    else:
        for marker, befund in C43_WORKFLOW_MARKER:
            if marker not in wf:
                out.append(("C43", f".github/workflows/{C43_WORKFLOW}: `{marker}` "
                                   f"fehlt – {befund} (#822)."))

    # (g) Regressionstest – ein Vertrag ohne Test ist Prosa.
    for name, klassen in C43_TESTS.items():
        pfad = os.path.join(root, "scripts", "tests", name)
        if not os.path.isfile(pfad):
            out.append(("C43", f"scripts/tests/{name} fehlt – der Vertrag wäre "
                               "ungetestet (#822)."))
            continue
        text = _read(pfad)
        for klasse in klassen:
            if klasse not in text:
                out.append(("C43", f"scripts/tests/{name}: die Testklasse `{klasse}` "
                                   "fehlt (#822)."))
    return out


# --- C44: Der Vorrat endet nicht, er läuft aus (#821, 25.10.2026) -----------
#
# Befund: Zwischen dem 19.10. und dem 25.10.2026 fiel der Reserve-Vorrat von
# sechs auf einen gate-fertigen Kandidaten, und JEDE Nacht wurde derselbe
# Schritt rot. Die Ursache stand nirgends im Ticket: In der AUTO-Bahn war kein
# Thema mehr frei. 154 von 202 Themen galten als „thematisch belegt" – zu
# einem guten Teil nur, weil die Dublettenprüfung „guenstig" kannte, aber nicht
# „guenstige(n)", und weil Jahreszeiten wie Sachbegriffe zählten. Die übrigen
# 21 Themen waren sämtlich YMYL-Hochrisiko, also per Vertrag nie automatisch
# veröffentlichbar. Der Melder sagte „alles belegt oder im Cooldown" – wahr
# war das Gegenteil: frei, aber in der falschen Bahn.
#
# Ein Vorrat, der still ausläuft, ist die teuerste Fehlerklasse dieses Repos:
# Der Lauf bleibt grün, solange niemand ihn misst, und wird erst rot, wenn
# nichts mehr da ist. C44 verlangt deshalb die MECHANIK, nicht eine Zahl
# (eine zustandsabhängige Regel würde bei leerem Pool jedes Merge blockieren –
# C34): eine Wache, die den Vorlauf in TAGEN misst, ihre Registrierung im
# vertraglichen Minimum (C6), den Aufruf im Reserve-Lauf, die Bahn-scharfe
# Diagnose im End-Gate und die Füllwort-Grenze, die Produkte nicht entwertet.
C44_WACHE = "themen_nachschub_waechter.py"
C44_WORKFLOW = "content-reserve.yml"
C44_TEST = "test_themen_nachschub.py"
C44_FUELLWOERTER = ("\"guenstige\"", "\"tarife\"", "\"anbieter\"", "\"welche\"")
C44_DIAGNOSE = ("THEMENMANGEL (AUTO-BAHN)", "nachschub_lage",
                "THEMENVORLAUF KNAPP")


def c44_themen_nachschub(script_texts, wflows, root=BLOG_DIR):
    """Der Themennachschub hat eine Wache, einen Fahrer und eine ehrliche Diagnose."""
    out = []
    wache = (script_texts or {}).get(C44_WACHE, "")
    if not wache:
        out.append(("C44", f"scripts/{C44_WACHE} fehlt – ohne sie meldet sich "
                           "ein leerer Vorrat erst, wenn er leer ist (#821)."))
    else:
        for marker, befund in (
                ("--selftest", "die Wache wäre nicht prüfbar (C6)"),
                ("engine_capacity", "die Messung wäre eine zweite Zählregel statt "
                                    "der des Disponenten (C22/#521)"),
                ("vorlauf_tage", "der Vorlauf in Tagen fehlt – die einzige Zahl, "
                                 "die eine Redaktion planen kann"),
                ("FACHFREIGABE", "die Bahn-Trennung fehlt im Befund")):
            if marker not in wache:
                out.append(("C44", f"scripts/{C44_WACHE}: `{marker}` fehlt – "
                                   f"{befund} (#821)."))
    if C44_WACHE not in GUARDS:
        out.append(("C44", f"scripts/{C44_WACHE} steht nicht im vertraglichen "
                           "Minimum (C6)."))

    # Füllwort-Grenze: Die Deklinations-Lücke ist geschlossen, Produkte bleiben
    # Leitbegriffe. Beides wird geprüft – eine bequeme Liste wäre die nächste
    # Lüge.
    themen = (script_texts or {}).get("reserve_topics.py", "")
    if not themen:
        out.append(("C44", "scripts/reserve_topics.py fehlt."))
    else:
        if "FUELLWOERTER |=" not in themen:
            out.append(("C44", "scripts/reserve_topics.py: die Ergänzung der "
                               "gebeugten Füllwörter (FUELLWOERTER |= …) fehlt – "
                               "ein einziges Artikel-Wort sperrt dann ganze "
                               "Themenfamilien (#821)."))
        for wort in C44_FUELLWOERTER:
            if wort not in themen:
                out.append(("C44", f"scripts/reserve_topics.py: `{wort}` fehlt in "
                                   "der Füllwort-Ergänzung (#821)."))

    # Die Diagnose des End-Gates muss die Bahn nennen – nicht „alles belegt".
    gate_text = (script_texts or {}).get("reserve_gate.py", "")
    if not gate_text:
        out.append(("C44", "scripts/reserve_gate.py fehlt."))
    else:
        for marker in C44_DIAGNOSE:
            if marker not in gate_text:
                out.append(("C44", f"scripts/reserve_gate.py: `{marker}` fehlt – "
                                   "der Engpass-Befund nennte die Ursache nicht "
                                   "(#821)."))

    # Der Fahrer: Ohne Workflow-Schritt läuft die Wache nie.
    wf = ""
    for pfad, inhalt in (wflows or {}).items():
        if os.path.basename(str(pfad)) == C44_WORKFLOW:
            wf = inhalt or ""
    if not wf:
        wf = _read(os.path.join(root, ".github", "workflows", C44_WORKFLOW))
    if not wf:
        out.append(("C44", f".github/workflows/{C44_WORKFLOW} fehlt."))
    elif C44_WACHE not in wf:
        out.append(("C44", f".github/workflows/{C44_WORKFLOW}: `{C44_WACHE}` "
                           "wird nicht aufgerufen – eine Wache ohne Fahrer "
                           "(#821)."))

    # Ein Vertrag ohne Test ist Prosa.
    if not os.path.isfile(os.path.join(root, "scripts", "tests", C44_TEST)):
        out.append(("C44", f"scripts/tests/{C44_TEST} fehlt – der Vertrag wäre "
                           "ungetestet (#821)."))
    return out


# --- C45: Die Frischhalte-Kadenz deckt den Bestand (#912, 29.10.2026) -------
#
# BEFUND. Die Release-Scorecard war ab dem 27.10.2026 jeden Tag rot
# („Produktionswahrheit rot, Bestand blockiert“), und Ticket #912 ließ sich
# nicht schließen. Die Ursache war keine Inhaltskrise, sondern eine
# Rechenaufgabe, die niemand gerechnet hatte: Der Bestand braucht nach den
# SSOT-Intervallen 2,58 Faktenprüfungen je Tag (Σ 1/Intervall über 106
# Seiten), der Bestands-Takt lieferte Di+Do je 3 = 0,86 je Tag. Deckung
# 33 %. Jede Woche wurden zwölf Seiten mehr überfällig als geprüft – die
# Scorecard konnte NIE grün werden. Ein Dauer-Alarm ohne Schließpfad, den
# C14 in derselben Datei verbietet.
#
# WAS C45 VERLANGT (Mechanik, keine Zustandszahl – ein zustandsabhängiger
# Gate würde bei bestehendem Rückstand jedes Merge blockieren, C34):
#   a) Eine Wache, die den Bedarf aus der EINEN Fälligkeitsregel liest
#      (`faktenfrische.faelligkeit`) und das Angebot aus dem ECHTEN Plan
#      (cron der Workflow-Datei) – keine abgetippte Zahl, kein zweiter
#      Maßstab (C19, #521).
#   b) Die SSOT nennt Vorlauf, Nachholfrist, Horizont und Auto-Skalierung.
#      Fehlt einer, ist die Kadenz wieder geraten.
#   c) Der Workflow ruft die Wache auf UND sein Takt deckt den Bedarf
#      statisch: hartes_limit_pro_lauf × Läufe/Tag ≥ Bedarf × Mindestdeckung.
#      Reicht die Kapazität nicht, wird der BAU rot, BEVOR der Bestand rot
#      wird – genau die Reihenfolge, die am 27.10. gefehlt hat.
#   c2) Die PROJEKTION rechnet den Weg des Bots (#1107, 07.11.2026). Ein
#      Stichtag in der Zukunft wird als Trajektorie ab heute gerechnet, nie
#      mit dem eingefrorenen Prüfstand. Die drei Marker unten sind Pflicht:
#      Ohne `bestand_trajektorie`, `projektions_ausgangspunkt` und
#      `kadenz_horizont` wäre die Heilung löschbar, ohne dass ein Gate
#      anschlägt – und der nächste Handlauf erzeugte wieder ein Ticket aus
#      einer Momentaufnahme.
#      Seit 10.11.2026 ist die Messart selbst ein Pflichtbegriff: Wer
#      `projektions_modus` entfernt, macht aus der eingefrorenen Gegenprobe
#      wieder einen scheinbaren Nachweis (`trajektorie: false` allein sagt
#      nicht, ob der Stichtag heute oder in der Zukunft liegt). `eingefroren`
#      und `--gegenprobe` sind deshalb ebenfalls Marker: Löschen macht den
#      Bau rot, nicht erst das Ticket.
#   d) Die Release-Scorecard nennt die Ursache, nicht nur das Symptom.
#   e) Ein Vertrag ohne Test ist Prosa.
C45_WACHE = "faktenfrische_kapazitaet.py"
C45_SSOT = os.path.join("data", "agent_reach", "faktenfrische.yaml")
C45_WORKFLOW = "faktenfrische.yml"
C45_TESTS = ("test_faktenfrische_kapazitaet.py", "test_faktenfrische_befund_ledger.py",
             # Der Schließpfad des roten Deckungs-Laufs (06.11.2026, #1039):
             # Seit der Spitzentag mitgemessen wird, kann die Wache am Bündeltag
             # rot sein – ohne ein Ticket ist das ein Dauer-Alarm ohne
             # Schließpfad (C14). Der Vertrag verlangt deshalb auch seinen
             # Test; ohne Test ist die Selbstheilung Prosa.
             "test_faktenfrische_deckung_ticket.py")
C45_MARKER = ("faelligkeit", "--selftest", "laeufe_aus_workflow",
              "empfohlenes_budget", "nachhol_frist_tage", "c45_urteil",
              # #1039: Die Bündeltag-Messung ist seit dem 04.11.2026 Teil des
              # vertraglichen Minimums. Ohne sie misst die Wache nur den
              # ruhigsten Tag des Jahres.
              "spitzenlast_stichtag", "spitze_geprueft",
              # #1107 (07.11.2026): Die Projektion in die Zukunft rechnet den
              # WEG des Bots, nicht den eingefrorenen Prüfstand. Ohne diese
              # drei Bausteine entsteht aus einer Momentaufnahme wieder ein
              # Ticket mit Frist („rot am 26.11./31.12.“), das niemand
              # nachrechnen kann.
              "bestand_trajektorie", "projektions_ausgangspunkt",
              "kadenz_horizont",
              # #1107 (10.11.2026): Drei Zustände statt zwei. Ohne
              # `projektions_modus` ist „eingefroren“ nicht mehr von
              # „heute“ zu unterscheiden – die Verwechslung, die das
              # Ticket erzeugt hat. `--gegenprobe` ist der einzige Weg,
              # das Fehlbild absichtlich zu reproduzieren; ein Gate darf
              # ihn nie still benutzen.
              "projektions_modus", "eingefroren", "--gegenprobe")


def _c45_deckung(root=BLOG_DIR):
    """(kapazität, bedarf, mindestdeckung, laeufe, limit) oder (None, Fehler)."""
    sys.path.insert(0, os.path.join(root, "scripts"))
    try:
        import faktenfrische as ff            # noqa: PLC0415
        import faktenfrische_kapazitaet as kap  # noqa: PLC0415
    except Exception as exc:  # noqa: BLE001 – Importfehler ist ein Befund
        return None, f"Deckungsrechnung nicht importierbar: {exc}"
    try:
        cfg = ff.lade_config()
    except Exception as exc:  # noqa: BLE001
        return None, f"Recherche-Vertrag nicht ladbar: {exc}"
    laeufe, hinweise = kap.laeufe_aus_workflow(
        os.path.join(root, ".github", "workflows", C45_WORKFLOW))
    if not laeufe:
        return None, ("Laufplan nicht lesbar (" + "; ".join(hinweise) + ") – "
                      "die Deckung wäre geraten.")
    artikel = ff.alle_artikel("alle")
    if not artikel:
        return None, "Bestand nicht lesbar – die Deckung wäre geraten."
    bedarf = kap.bedarf_je_tag(artikel, cfg)
    vorgaben = kap.budget_vorgaben(cfg)
    limit = int(vorgaben["hartes_limit_pro_lauf"])
    sockel = int(vorgaben["max_artikel_pro_lauf"])
    deckung = int(kap.planung(cfg)["min_deckung_prozent"])
    auto = bool(vorgaben.get("auto_skalierung"))
    stichtag = ff.heute()
    try:
        empfehlung = kap.empfohlenes_budget(artikel, cfg, laeufe, stichtag)
        # Der Plan, den der Lauf wirklich fährt: bei Auto-Skalierung das
        # empfohlene Budget (Sockel als Untergrenze), sonst der Sockel.
        budget = max(sockel, int(empfehlung["budget"])) if auto else sockel
        plan = kap.plan(artikel, cfg, budget, laeufe, stichtag)
        spitze = kap.spitze_zahlen(artikel, cfg, budget, laeufe, stichtag)
    except ValueError as exc:  # Laufkalender nicht beweisbar – fail-closed
        return None, f"Deckungsrechnung nicht beweisbar: {exc}"
    # Zwei Zahlen, weil eine lügen würde: Der Sockel ist die Untergrenze,
    # das harte Limit die Obergrenze. Bei Auto-Skalierung ist das
    # empfohlene Budget der Plan; es muss den Bedarf decken und unter dem
    # Limit bleiben (Reserve). Ohne Auto-Skalierung ist der Sockel der
    # Plan. Eine Kadenz, die nur mit dauerhaft ausgereiztem Limit
    # aufgeht, ist ein Dauer-Stau.
    #
    # ZWEITER STICHTAG (04.11.2026, #1039): „heute“ ist der ruhigste Tag,
    # nicht der härteste. Die Prüftermine sind Bündel – 115 Seiten auf 35
    # Fristtage (06.11.2026); 23 davon am 27.11.2026. Eine Wache, die nur
    # den Stichtag misst, sieht Reserve, wo eine Woche später keine ist
    # (am 04.11. grün, ab 20.11. rot). Deshalb wird zusätzlich der Tag mit
    # der größten offenen Last geprüft – mit DEMSELBEN Urteil, ohne neue
    # Schwelle. Wer den Befund schließen will, ändert den Vertrag
    # (`data/agent_reach/faktenfrische.yaml`), nicht die Wache.
    # Auch OHNE Befund wird die Messung belegt: „nicht gemessen“ darf nie
    # wie „grün“ aussehen (dieselbe Klasse wie C33) – `spitze_geprueft`
    # steht immer in den Zahlen.
    zahlen = {"kapazitaet": kap.kapazitaet_je_tag(budget, laeufe),
              "kapazitaet_spitze": kap.kapazitaet_je_tag(limit, laeufe),
              "budget": budget, "sockel": sockel, "limit": limit,
              "bedarf": bedarf, "mindest": deckung,
              "laeufe": laeufe, "seiten": len(artikel),
              "auto": auto,
              "empfehlung_erreicht": bool(empfehlung["erreicht"]),
              "plan_puenktlich": bool(plan["puenktlich"]),
              "plan_rueckstand_abgebaut": bool(plan["rueckstand_abgebaut"])}
    zahlen.update(spitze)
    zahlen["urteil"] = kap.c45_urteil(zahlen, ssot_pfad=C45_SSOT)
    return zahlen, None


def c45_frischhalte_deckung(script_texts, wflows, root=BLOG_DIR):
    """Die Kadenz der Faktenfrische deckt den Bestand – dauerhaft (#912)."""
    out = []
    wache = (script_texts or {}).get(C45_WACHE, "")
    if not wache.strip():
        out.append(("C45", f"scripts/{C45_WACHE} fehlt – ohne Deckungsrechnung "
                           "meldet sich eine zu kleine Kadenz erst als roter "
                           "Bestand (#912)."))
    else:
        for marker in C45_MARKER:
            if marker not in wache:
                out.append(("C45", f"scripts/{C45_WACHE}: `{marker}` fehlt – "
                                   "Bedarf, Plan oder Urteil wären nicht "
                                   "prüfbar (#912)."))
    if C45_WACHE not in GUARDS:
        out.append(("C45", f"scripts/{C45_WACHE} steht nicht im vertraglichen "
                           "Minimum (C6) – ihr Selbsttest liefe nie."))

    # b) Die SSOT nennt die Planungsgrößen (menschlich kuratiert).
    try:
        import yaml                          # noqa: PLC0415
        with open(os.path.join(root, C45_SSOT), encoding="utf-8") as fh:
            ssot = yaml.safe_load(fh) or {}
        planung = ssot.get("planung") or {}
        budget = ssot.get("budget") or {}
        for feld in ("vorlauf_tage", "nachhol_frist_tage", "horizont_tage",
                     "min_deckung_prozent"):
            if planung.get(feld) is None:
                out.append(("C45", f"{C45_SSOT}: `planung.{feld}` fehlt – die "
                                   "Kadenz wäre wieder geraten (#912)."))
        for feld in ("auto_skalierung", "hartes_limit_pro_lauf",
                     "max_artikel_pro_lauf"):
            if budget.get(feld) is None:
                out.append(("C45", f"{C45_SSOT}: `budget.{feld}` fehlt – ohne "
                                   "sie kann das Budget dem Bedarf nicht "
                                   "folgen (#912)."))
        if budget.get("auto_skalierung") is False:
            out.append(("C45", f"{C45_SSOT}: `budget.auto_skalierung: false` – "
                               "ein festes Budget unter einem wachsenden "
                               "Bestand ist die Ursache #912."))
    except Exception as exc:  # noqa: BLE001
        out.append(("C45", f"{C45_SSOT} nicht lesbar: {exc}"))

    # c) Der Fahrer: Workflow ruft die Wache auf – und sein Takt reicht.
    wf = ""
    for pfad, inhalt in (wflows or {}).items():
        if os.path.basename(str(pfad)) == C45_WORKFLOW:
            wf = inhalt or ""
    if not wf:
        wf = _read(os.path.join(root, ".github", "workflows", C45_WORKFLOW))
    if not wf:
        out.append(("C45", f".github/workflows/{C45_WORKFLOW} fehlt – ohne "
                           "Bestands-Takt altert jeder Artikel unbemerkt."))
    else:
        if C45_WACHE not in wf:
            out.append(("C45", f".github/workflows/{C45_WORKFLOW}: `{C45_WACHE}` "
                               "wird nicht aufgerufen – die Wache hätte keinen "
                               "Fahrer (#912)."))
        if "--wache" not in wf:
            out.append(("C45", f".github/workflows/{C45_WORKFLOW}: der "
                               "Deckungs-Nachweis läuft nicht mit `--wache` – "
                               "ein Befund ohne Exit-Code meldet nichts (#912)."))
        # Der Plan wird geparst, nicht abgetippt (slot_wache-Prinzip).
        if "faktenfrische_kapazitaet.py" in wache or wache:
            zahlen, fehler = _c45_deckung(root)
            if fehler:
                out.append(("C45", f"Deckung nicht beweisbar: {fehler}"))
            else:
                # Das Urteil fällt die EINE Urteilsstelle im Modul
                # (`faktenfrische_kapazitaet.c45_urteil`) – nicht der
                # Vertrag. Sonst gäbe es zwei Schwellen für dieselbe
                # Aussage (C19, Lektion #521).
                for fund in zahlen["urteil"]:
                    out.append(("C45", fund))
    # d) Die Scorecard nennt die Ursache, nicht nur das Symptom.
    scorecard = (script_texts or {}).get("release_scorecard.py", "")
    if scorecard and C45_WACHE.replace(".py", "") not in scorecard:
        out.append(("C45", "scripts/release_scorecard.py nutzt die "
                           "Deckungsrechnung nicht – das Ticket nennte wieder "
                           "nur das Symptom („Faktenalter blockiert“) und "
                           "ließe sich nicht schließen (#912)."))

    # e) Ein Vertrag ohne Test ist Prosa.
    for name in C45_TESTS:
        if not os.path.isfile(os.path.join(root, "scripts", "tests", name)):
            out.append(("C45", f"scripts/tests/{name} fehlt – die Deckungs-"
                               "Zusage wäre ungetestet (#912)."))
    return out


# --- C46: Jeder offene Fachbefund ist entscheidbar (#912, 03.11.2026) --------
#
# BEFUND. Nach der Kadenz-Heilung (C45) blieb die Release-Scorecard rot:
# „Bestand blockiert“, Dimension `faktenalter`. Am 02.11.2026 war F1 aber
# grün (0 überfällig, 146 % Deckung); rot war F4 – 57 offene Fachbefunde auf
# 13 Seiten, davon 42 auf zehn Live-Artikeln. Drei Fehler hielten das Ticket
# offen, und alle drei waren Bedienfehler des Meldesystems, keine Inhaltsfrage:
#
#   a) DIE BINDUNG WAR EINE SPERRE. Befund und Entscheidung hingen am
#      Prüf-Hash INKLUSIVE Quellen. Der Lauf schreibt die Quellen selbst und
#      jede Textheilung ändert den Text – danach passte keine Entscheidung
#      mehr zum Ledger. 21 der 57 Befunde standen am 03.11. an einem älteren
#      Text, 20 ohne Hash (`legacy-unbekannt`): unschließbar, per Konstruktion.
#   b) ES GAB KEINEN BEFEHL. Die Anleitung verlangte Handarbeit an einer
#      YAML-Datei samt SHA-256. Ein Schließweg, den niemand gehen kann, ist
#      kein Schließweg.
#   c) DAS TICKET LOG. Bei jedem `faktenalter`-Fund behauptete der
#      Workflow-Heredoc „Kadenz, kein Inhaltsbefund“ und „danach schließt
#      sich dieses Ticket selbst“. Beides war am 02.11. nachweislich falsch.
#
# WAS C46 VERLANGT (Mechanik, keine Zustandszahl – ein Gate, das rot bleibt,
# solange Menschen nicht entschieden haben, wäre der nächste Dauerläufer):
#   a) Zwei Hashes: `pruef_hash` (inkl. Quellen, für die KI-Antwort) und
#      `text_hash` (Aussageflächen, für die Entscheidung). Quellenpflege
#      öffnet keine Entscheidung, eine Textänderung schon. Seit dem
#      17.11.2026 gilt dasselbe für Zwischenraum (Projektion `betrieb-v4`):
#      `fix_spaces`/`fix_linebreaks` heilen Typografie, nicht Aussagen –
#      vorher riss der Wartungslauf vom 16.11.2026 (135 Dateien) 168
#      dokumentierte Entscheidungen auf und färbte jedes PR-Gate rot.
#   b) Eine Entscheidung nennt `befund_fassung` UND `geprueft_fassung` –
#      Zuordnung und tatsächlich gelesener Text. Auch Altbestand ohne Hash
#      ist damit am heutigen Text entscheidbar.
#   c) Ein Befehl statt Handarbeit: `--entscheiden` mit Person, Begründung
#      und atomarem Schreiben; die Akte (`BEFUND-AKTE.md`) ist die
#      Arbeitsliste, die Fristen stehen in der SSOT.
#   d) Das Scorecard-Ticket ist eine getestete Funktion des Siegels: Es
#      nennt je Check Besitz und Schließweg; die Kadenz-Behauptung erscheint
#      nur, wenn F1 wirklich blockiert.
#   e) Ein Vertrag ohne Test ist Prosa.
C46_LEDGER = "faktenfrische_befund_ledger.py"
C46_AKTE = "faktenfrische_befund_akte.py"
C46_TICKET = "scorecard_ticket.py"
C46_WORKFLOW = "faktenfrische.yml"
C46_SCORECARD_WORKFLOW = "release-scorecard.yml"
C46_SSOT = C45_SSOT
C46_LEDGER_MARKER = ("def text_hash(", "def befunde_mit_status(",
                     "def entscheidung_anfuegen(", "befund_fassung",
                     "geprueft_fassung", "def wache(", "--entscheiden",
                     # 07.11.2026 (#1072): Der Betrieb schreibt, der Mensch
                     # entscheidet. Ohne diese Marker wäre die Heilung
                     # unsichtbar – ein Refactoring könnte die
                     # Betriebsflächen-Erkennung stillschweigend entfernen,
                     # und der Defekt (jede CTA öffnet eine Entscheidung)
                     # käme beim nächsten Marketer-Lauf zurück.
                     "BETRIEBS_FLAECHEN", "def aussage_body(",
                     "def betriebsflaeche(",
                     "def bindung_auf_feine_projektion(",
                     # 17.11.2026 (Integritäts-Siegel): Typografie ist keine
                     # Aussage. Ohne diese Marker könnte ein Refactoring die
                     # Zwischenraum-Neutralisierung entfernen – und der
                     # nächste `fix_spaces`-Lauf öffnete wieder alle
                     # Entscheidungen, die an einen geheilten Text gebunden
                     # sind.
                     "def ohne_zwischenraum(", "betrieb-v4")
C46_AKTE_MARKER = ("def akte_bauen(", "BEFUND-AKTE.md", "frist_tage",
                   "eskalation_tage", "def wache(")
C46_TICKET_MARKER = ("def ticket_body(", "F4-fachbefund", "BEFUND-AKTE.md",
                     "wache-id: release-scorecard")
# Die Behauptung, die am 02.11.2026 nachweislich falsch war. Sie darf im
# Ticket-Generator nicht zurückkehren – auch nicht umformuliert im Workflow.
C46_FALSCHE_URSACHE = "ausschließlich die Faktenfrische"
C46_TESTS = ("test_faktenfrische_befund_akte.py", "test_scorecard_ticket.py")


def c46_befund_hat_schliessweg(script_texts, wflows, root=BLOG_DIR,
                               python_bin=None, quick=False):
    """Jeder offene Fachbefund ist entscheidbar – und das Ticket sagt es."""
    out = []
    # a) Ledger: zwei Hashes und ein Befehl.
    ledger_text = (script_texts or {}).get(C46_LEDGER, "")
    if not ledger_text.strip():
        out.append(("C46", f"scripts/{C46_LEDGER} fehlt – ohne entscheidbaren "
                           "Befund bleibt F4 für immer rot (#912)."))
    else:
        for marker in C46_LEDGER_MARKER:
            if marker not in ledger_text:
                out.append(("C46", f"scripts/{C46_LEDGER}: `{marker}` fehlt – "
                                   "Fassungsbindung oder Entscheidungsweg wäre "
                                   "unvollständig (#912)."))
    if C46_LEDGER not in GUARDS:
        out.append(("C46", f"scripts/{C46_LEDGER} steht nicht im vertraglichen "
                           "Minimum (C6) – sein Selbsttest liefe nie."))
    # b) Akte: die Arbeitsliste mit Frist.
    akte_text = (script_texts or {}).get(C46_AKTE, "")
    if not akte_text.strip():
        out.append(("C46", f"scripts/{C46_AKTE} fehlt – ohne Arbeitsliste ist "
                           "der Schließweg eine Zumutung statt einer Anleitung."))
    else:
        for marker in C46_AKTE_MARKER:
            if marker not in akte_text:
                out.append(("C46", f"scripts/{C46_AKTE}: `{marker}` fehlt – "
                                   "Arbeitsliste, Frist oder Wache wären "
                                   "unvollständig (#912)."))
    for name in (C46_LEDGER, C46_AKTE, C46_TICKET):
        if name not in GUARDS:
            out.append(("C46", f"scripts/{name} steht nicht im vertraglichen "
                               "Minimum (C6) – sein Selbsttest liefe nie."))

    # c) Die SSOT nennt die Fristen (menschlich kuratiert).
    try:
        import yaml                          # noqa: PLC0415
        with open(os.path.join(root, C46_SSOT), encoding="utf-8") as fh:
            ssot = yaml.safe_load(fh) or {}
        block = ssot.get("befunde") if isinstance(ssot, dict) else None
        block = block if isinstance(block, dict) else {}
        for feld in ("frist_tage", "eskalation_tage"):
            wert = block.get(feld)
            if not isinstance(wert, int) or wert <= 0:
                out.append(("C46", f"{C46_SSOT}: `befunde.{feld}` fehlt oder ist "
                                   "keine positive Zahl – ohne Frist ist "
                                   "„irgendwann“ der Plan (#912)."))
    except Exception as exc:  # noqa: BLE001
        out.append(("C46", f"{C46_SSOT} nicht lesbar: {exc}"))

    # d) Der Fahrer: Akte schreiben, Wache fahren, Akte committen.
    wf = ""
    for pfad, inhalt in (wflows or {}).items():
        if os.path.basename(str(pfad)) == C46_WORKFLOW:
            wf = inhalt or ""
    if not wf:
        wf = _read(os.path.join(root, ".github", "workflows", C46_WORKFLOW))
    if not wf:
        out.append(("C46", f".github/workflows/{C46_WORKFLOW} fehlt – ohne "
                           "Fahrer entsteht keine Akte."))
    else:
        if f"{C46_AKTE} --schreiben" not in wf:
            out.append(("C46", f".github/workflows/{C46_WORKFLOW} schreibt die "
                               "Befundakte nicht (`--schreiben`) – dann arbeitet "
                               "die Redaktion auf einem alten Stand (#912)."))
        if f"{C46_AKTE} --wache" not in wf:
            out.append(("C46", f".github/workflows/{C46_WORKFLOW} fährt die "
                               "Schließweg-Wache nicht (`--wache`) – ein "
                               "unentscheidbarer Befund bliebe unbemerkt (#912)."))
        if "BEFUND-AKTE.md" not in wf:
            out.append(("C46", f".github/workflows/{C46_WORKFLOW} committet "
                               "`BEFUND-AKTE.md` nicht – der Schließweg wäre "
                               "außerhalb des Repos unsichtbar (#912)."))
        if "gh issue close" not in wf:
            out.append(("C46", f".github/workflows/{C46_WORKFLOW} schließt das "
                               "Befund-Ticket nie – ein Alarm ohne Schließpfad "
                               "ist ein Dauerläufer (C14)."))

    # e) Das Ticket ist eine getestete Funktion – und nennt die echte Ursache.
    ticket_text = (script_texts or {}).get(C46_TICKET, "")
    if not ticket_text.strip():
        out.append(("C46", f"scripts/{C46_TICKET} fehlt – das Ticket würde "
                           "wieder im Workflow zusammengereimt."))
    else:
        for marker in C46_TICKET_MARKER:
            if marker not in ticket_text:
                out.append(("C46", f"scripts/{C46_TICKET}: `{marker}` fehlt – "
                                   "Ursache, Schließweg oder Ticket-Marker "
                                   "wären nicht garantiert (#912)."))
        if C46_FALSCHE_URSACHE in ticket_text:
            out.append(("C46", f"scripts/{C46_TICKET} behauptet „{C46_FALSCHE_URSACHE}“ "
                               "– am 02.11.2026 war F1 grün und F4 die Ursache "
                               "(#912)."))
    scorecard_wf = ""
    for pfad, inhalt in (wflows or {}).items():
        if os.path.basename(str(pfad)) == C46_SCORECARD_WORKFLOW:
            scorecard_wf = inhalt or ""
    if not scorecard_wf:
        out.append(("C46", f".github/workflows/{C46_SCORECARD_WORKFLOW} nicht "
                           "lesbar – das Ticket ist nicht prüfbar."))
    else:
        if C46_TICKET not in scorecard_wf:
            out.append(("C46", f".github/workflows/{C46_SCORECARD_WORKFLOW} nutzt "
                               f"`{C46_TICKET}` nicht – die Ticket-Ursache wäre "
                               "wieder handgeschrieben (#912)."))
        if C46_FALSCHE_URSACHE in scorecard_wf:
            out.append(("C46", f".github/workflows/{C46_SCORECARD_WORKFLOW} trägt "
                               f"noch „{C46_FALSCHE_URSACHE}“ – die falsche "
                               "Ursache aus dem Ticket (#912)."))

    # f) Die Scorecard rechnet die Ursache (Check + Befundlage), statt sie zu raten.
    scorecard = (script_texts or {}).get("release_scorecard.py", "")
    for marker in ("def ursachen_ermitteln(", "def befundlage_ermitteln(",
                   '"ursachen": ergebnis', '"befundlage": ergebnis'):
        if marker not in scorecard:
            out.append(("C46", f"scripts/release_scorecard.py: `{marker}` fehlt – "
                               "dann kennt das Siegel die Ursache nicht (#912)."))

    # g) Ein Vertrag ohne Test ist Prosa.
    for name in C46_TESTS:
        if not os.path.isfile(os.path.join(root, "scripts", "tests", name)):
            out.append(("C46", f"scripts/tests/{name} fehlt – der Schließweg "
                               "wäre ungetestet (#912)."))

    # h) Der scharfe Teil: Der Bestand hat wirklich keinen unentscheidbaren
    #    Befund. Prüft den Schließweg, nicht die Arbeitsgeschwindigkeit –
    #    offene Befunde bleiben offen (und blockieren weiter), das ist korrekt.
    if quick:
        return out
    bin_ = python_bin or sys.executable or "python3"
    try:
        lauf = subprocess.run(
            [bin_, os.path.join(root, "scripts", C46_AKTE), "--wache"],
            cwd=root, capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.TimeoutExpired) as exc:
        out.append(("C46", f"Befundakte-Wache nicht ausführbar "
                           f"({exc.__class__.__name__}) – fail-closed."))
        return out
    if lauf.returncode != 0:
        zeilen = ((lauf.stdout or "") + (lauf.stderr or "")).strip().splitlines()
        out.append(("C46", "Befundakte-Wache ROT: "
                           + (zeilen[-1][:200] if zeilen
                              else f"Exit {lauf.returncode}")))
    return out


# --- C47: Grammatik-Kongruenz ist bewiesen, nicht behauptet (30.10.2026) ------
# Befund: Der Live-Artikel `2026-10-24-etf-sparplan-…` stand mit „Dein
# Schritt-für-Schritt-Anleitung“ in Titel, H1, Cover und Pinterest – und keine
# der 250 Wachen meldete etwas, weil keine einzige die NACBARSCHAFT zweier
# Wörter prüfte. Genau das ist der Unterschied zwischen „Regel fehlt“ und
# „Fähigkeit fehlt“. Die Fähigkeit LT5 (Genus/Numerus) und LT6 (Kasus nach
# Präposition) darf darum nicht zur Prosa verkommen:
#   a) Die Wache muss die Kongruenz-Ebene wirklich enthalten (Beweis statt
#      Behauptung: `kongruenz_funde`, `GENUS_FILE`, Titel-Heilung).
#   b) Ohne Lexikon-Eintrag gibt es keine Heilung – nie ein geratenes Genus.
#   c) Der Titel bleibt gesperrt, solange der Lauf nicht `--fix-titel` ruft.
#   d) Die Titel-Heilung läuft VOR dem Cover-Rendern (das Bild trägt den Titel).
#   e) Der Selbsttest hält den Vorfall und die Falsch-Positiv-Sperren fest.
C47_WACHE = "grammar_check.py"
C47_LEXIKON = "genus_lexikon.txt"
C47_GENUS_TAGS = ("m", "f", "n", "pl", "m/pl", "n/pl", "f/pl", "m/n", "n/m", "m/f", "f/m")
C47_LEXIKON_MIN = 400


def _c47_lexikon(root):
    """Liest data/genus_lexikon.txt und liefert (eintraege, probleme)."""
    pfad = os.path.join(root, "data", C47_LEXIKON)
    probleme, eintraege = [], {}
    try:
        with open(pfad, encoding="utf-8") as fh:
            zeilen = fh.read().splitlines()
    except OSError:
        return {}, [f"data/{C47_LEXIKON} fehlt – ohne Lexikon heilt die "
                    "Kongruenz-Ebene nichts (und niemand merkt es)."]
    for nummer, roh in enumerate(zeilen, 1):
        zeile = roh.split("#", 1)[0].strip()
        if not zeile or zeile.startswith("["):
            continue
        teile = zeile.split()
        if len(teile) != 2:
            probleme.append(f"data/{C47_LEXIKON}:{nummer}: erwartet "
                            "`<Oberfläche><TAB><Tags>`")
            continue
        wort, tags = teile
        if any(t not in C47_GENUS_TAGS for t in tags.split("/")):
            probleme.append(f"data/{C47_LEXIKON}:{nummer}: unbekannte Tags "
                            f"„{tags}“ bei „{wort}“")
        if wort in eintraege:
            probleme.append(f"data/{C47_LEXIKON}:{nummer}: „{wort}“ steht "
                            "doppelt – die letzte Zeile gewinnt still")
        eintraege[wort] = tags
    if len(eintraege) < C47_LEXIKON_MIN:
        probleme.append(f"data/{C47_LEXIKON}: nur {len(eintraege)} Einträge "
                        f"(Minimum {C47_LEXIKON_MIN}) – ein zu kleines Lexikon "
                        "meldet Zufallstreffer statt Kongruenz")
    return eintraege, probleme


def c47_grammatik_kongruenz(script_texts, wflows, root=BLOG_DIR):
    """Kongruenz-Ebene, Lexikon, Titel-Sperre und Reihenfolge sind belegt."""
    out = []
    quelle = (script_texts or {}).get(C47_WACHE, "")
    if not quelle:
        return [("C47", f"scripts/{C47_WACHE} fehlt – Kongruenz (Genus, Kasus) "
                        "wäre wieder unsichtbar (30.10.2026).")]
    for marker, was in (
            ("GENUS_FILE", "das Lexikon ist in der Wache nicht angebunden"),
            ("def kongruenz_funde(", "die Prüfung selbst fehlt"),
            ("def lade_genus_lexikon(", "der Lexikon-Lader fehlt"),
            ("LESUNG", "die Lesungs-Tabelle (Artikelwort → Merkmale) fehlt"),
            ("--lexikon-pruefen", "die Selbstkontrolle des Lexikons fehlt"),
            ("--fix-titel", "der ausdrückliche Titel-Auftrag fehlt")):
        if marker not in quelle:
            out.append(("C47", f"scripts/{C47_WACHE}: `{marker}` fehlt – {was}."))
    if C47_WACHE not in GUARDS:
        out.append(("C47", f"scripts/{C47_WACHE} steht nicht im vertraglichen "
                           "Minimum (C6) – ein Selbsttest, den niemand lässt, "
                           "ist keine Wache."))
    # e) Der Selbsttest muss den Vorfall UND die Falsch-Positiv-Sperren halten.
    selftest = quelle[quelle.find("def run_selftest("):] if "def run_selftest(" in quelle else ""
    for marker, was in (("Schritt-für-Schritt-Anleitung", "der Vorfall vom 30.10.2026"),
                        ("Relativpronomen", "die Relativpronomen-Falle"),
                        ("Adjektivdeklination", "die Adjektivdeklination-Falle")):
        if selftest and marker not in selftest:
            out.append(("C47", f"scripts/{C47_WACHE}: im Selbsttest fehlt "
                               f"{was} (`{marker}`) – eine Grammatik-Wache ohne "
                               "Negativ-Probe „heilt“ korrektes Deutsch."))
    # a) + b) Lexikon: Format, Größe, Pflichtformen des Vorfalls.
    eintraege, probleme = _c47_lexikon(root)
    out.extend(("C47", p) for p in probleme)
    for pflicht in ("schritt-für-schritt-anleitung", "kraft", "grad", "anleitung"):
        if eintraege and pflicht not in eintraege:
            out.append(("C47", f"data/{C47_LEXIKON}: Pflichtform „{pflicht}“ "
                               "fehlt – genau sie hat den Vorfall sichtbar "
                               "gemacht."))
    # c) Der Titel ist Cover-Marken-Lock: ohne --fix-titel kein Schreiben.
    if '"zone": "title"' not in quelle:
        out.append(("C47", f"scripts/{C47_WACHE}: die Titel-Zone ist nicht "
                           "ausgezeichnet – dann ist nicht prüfbar, ob ein "
                           "Lauf Cover-Marken überschreibt."))
    # d) Reihenfolge im Tageslauf: Selbsttest → --fix → --fix-titel → Cover.
    health = ""
    for pfad, text in (wflows or {}).items():
        if os.path.basename(pfad) == "blog-health-daily.yml":
            health = text
    if not health:
        out.append(("C47", "blog-health-daily.yml fehlt – die tägliche "
                           "Kongruenz-Heilung ist nicht verdrahtet."))
    else:
        i_test = health.find("grammar_check.py --selftest")
        i_fix = health.find("grammar_check.py --fix ")
        i_titel = health.find("grammar_check.py --fix-titel")
        i_cover = health.find("check_covers.py --fix")
        if i_fix < 0:
            out.append(("C47", "blog-health-daily.yml: `grammar_check.py --fix` "
                               "fehlt – die Prüfung wäre ein Protokoll."))
        if i_titel < 0:
            out.append(("C47", "blog-health-daily.yml: `--fix-titel` fehlt – "
                               "der Titel-Fehler bliebe stehen."))
        if i_test < 0 or (i_fix >= 0 and i_test > i_fix):
            out.append(("C47", "blog-health-daily.yml: der Selbsttest läuft "
                               "nicht VOR der Heilung – ohne Beweis schreibt "
                               "niemand (Selbsttest-Pflicht)."))
        if i_cover >= 0 and i_titel >= 0 and i_titel > i_cover:
            out.append(("C47", "blog-health-daily.yml: `--fix-titel` läuft NACH "
                               "`check_covers.py --fix` – der Titel stünde dann "
                               "im Text, das Cover zeigte weiter den alten Satz."))
    return out


# --- C48: Bestands-Einzigartigkeits-Diff-Tor (06.11.2026, #1060/#1027) ---
#
# Auslöser: Derselbe Vorfall, die Ebene 4. Am 02.11.2026 landete der BNetzA-
# Absatz vom 02.11.2026 (#1017, 69f08c40) per Handänderung in drei LIVE
# Gas-Artikeln. Das Kandidaten-Gate misst nur, was frisch live gehen soll –
# die geänderte Alt-Fassung lief daran vorbei, und das Tagesaudit meldete
# zwei Tage später zwei kritische live↔live-Überlappungen (#1027).
#
# Der Vertrag in fünf Sätzen:
#   a) Es gibt ein Diff-Tor (scripts/bestand_einzigartigkeit_gate.py), das
#      geänderte Beiträge gegen die GIT-Basis misst – egal, welches Werkzeug
#      oder welcher Mensch schreibt.
#   b) Das Tor misst mit EINER Messung (`check_uniqueness`): `KRITISCH_AB`
#      ist importiert (kein zweites lokales Literal), die V4-Entscheidung
#      (`aenderung_befunde`) ist dieselbe wie im Publikations-Vertrag und
#      im Tagesaudit – Altlasten werden weder angelastet noch dienen sie
#      als Freispruch; nur NEU/VERSTÄRKT zählt.
#   c) Der Selbsttest des Tors läuft im vertraglichen Minimum (C6/GUARDS)
#      und grün – sonst ist alles darunter Prosa.
#   d) Der Fahrer ist verdrahtet: link-check.yml ruft das Tor VOR der
#      Linkprüfung, Basis = pull_request.base.sha || github.event.before
#      || HEAD~1 (nicht geraten, nicht „davor war eh alles grün“).
#   e) Der Publikations-Vertrag wertet V4 aus (fail-closed) – die
#      Schreiber-Wege hingen sonst wieder am selben offenen Tor.
#
# Was hier bewacht wird, ist der WEG: ein verlorener Schwert-Import, ein
# verschobener Workflow-Schritt oder ein gelöschter Vertrags-Aufruf fallen
# als PR-Fund auf, nicht am Tag danach im Audit (#1027-Lektion).
C48_GATE = "bestand_einzigartigkeit_gate.py"
C48_SCHRITT = "Bestands-Einzigartigkeit (Diff-Tor"
C48_BASIS_YML = ("pull_request.base.sha", "github.event.before", "HEAD~1")


def c48_diff_tor_bestands_einzigartigkeit(script_texts, wflows, root=BLOG_DIR,
                                          python_bin=None, quick=False):
    """Das Diff-Tor misst jeden geschriebenen Diff gegen die Git-Basis."""
    out = []
    gate = (script_texts or {}).get(C48_GATE, "")
    if not gate.strip():
        return [("C48", f"scripts/{C48_GATE} fehlt – ein Diff, den niemand "
                        "gegen den Bestand misst, ist die nächste 69f08c40-"
                        "Klasse (#1027/#1060).")]

    # a) Schwert-Import statt kopierter Schwelle / zweiter Wahrheit.
    if ("import check_uniqueness" not in gate
            and "from check_uniqueness import" not in gate):
        out.append(("C48", f"scripts/{C48_GATE}: importiert `check_uniqueness` "
                           "nicht – das Tor misst den Diff mit einer zweiten "
                           "Wahrheit statt der Audit-Messung."))
    if re.search(r"(?m)^\s*KRITISCH_AB\s*=\s*[0-9]+", gate):
        out.append(("C48", f"scripts/{C48_GATE}: eine eigene KRITISCH_AB-Zahl "
                           "kopiert – wer die SSOT hintergeht, verschiebt den "
                           "Maßstab des Tagesaudits heimlich."))
    if "KRITISCH_AB = cu.KRITISCH_AB" not in gate:
        out.append(("C48", f"scripts/{C48_GATE}: `KRITISCH_AB = cu.KRITISCH_AB` "
                           "fehlt – der erlaubte Re-Export pinnt die "
                           "Schwell-Datei einmalig, statt sie neu zu definieren."))

    # b) Beweisbarkeit: Selbsttest existiert UND läuft; GUARDS-Eintrag da.
    if "def selftest(" not in gate or "--selftest" not in gate:
        out.append(("C48", f"scripts/{C48_GATE}: keine `--selftest`-/"
                           "def selftest()`-Sägeprobe – das Tor ist nicht "
                           "beweispflichtig (C6)."))
    if C48_GATE not in GUARDS:
        out.append(("C48", f"scripts/{C48_GATE} steht nicht im vertraglichen "
                           "Minimum (C6) – der Selbsttest liefe nie."))
    if not quick:
        py = python_bin or "python3"
        try:
            res = subprocess.run(
                [py, os.path.join(root, "scripts", C48_GATE), "--selftest"],
                cwd=root, capture_output=True, text=True, timeout=180)
            if res.returncode != 0:
                zeilen = (res.stdout + res.stderr).strip().splitlines()
                out.append(("C48", f"scripts/{C48_GATE} --selftest rot (Exit "
                                   f"{res.returncode}): {zeilen[-1] if zeilen else ''}"))
        except Exception as exc:  # noqa: BLE001
            out.append(("C48", f"scripts/{C48_GATE} --selftest nicht "
                               f"ausführbar: {exc}"))

    # c) Der Fahrer: Schritt vorhanden, Basis vertraglich, VOR der Linkprüfung.
    linkcheck = ""
    for pfad, text in (wflows or {}).items():
        if os.path.basename(str(pfad)) == "link-check.yml":
            linkcheck = text or ""
    if not linkcheck:
        linkcheck = _read(os.path.join(root, ".github", "workflows", "link-check.yml"))
    if not linkcheck:
        out.append(("C48", ".github/workflows/link-check.yml fehlt – das Diff-Tor "
                           "hätte keinen Fahrer und verschwindet wieder."))
    else:
        blocks = step_blocks(linkcheck)
        i_diff = next((i for i, (name, _b) in enumerate(blocks)
                       if C48_SCHRITT in name), None)
        i_links = next((i for i, (name, _b) in enumerate(blocks)
                        if "Interne Links" in name), None)
        if i_diff is None:
            out.append(("C48", "link-check.yml: der Diff-Tor-Schritt fehlt – "
                               "egal welches Werkzeug schreibt, der BNetzA-Klasse "
                               "#1027 bleibt ungemessen."))
        else:
            body = blocks[i_diff][1]
            for marker in C48_BASIS_YML:
                if marker not in body:
                    out.append(("C48", f"link-check.yml: der Diff-Tor-Schritt "
                                       f"nennt `{marker}` nicht – die Basis wäre "
                                       "geraten statt vertraglich."))
            if C48_GATE not in body:
                out.append(("C48", "link-check.yml: der Schritt ruft das Diff-Tor "
                                   "nicht auf."))
        if i_diff is not None and i_links is not None and i_diff > i_links:
            out.append(("C48", "link-check.yml: das Diff-Tor läuft NACH der "
                               "Linkprüfung – ein doppelt erzeugter Artikel wäre "
                               "beim Build schon live-nah."))

    # d) Der Schreiber-Weg: Publikations-Vertrag wertet V4 fail-closed aus.
    vertrag = (script_texts or {}).get("publikations_vertrag.py", "")
    if "aenderung_befunde" not in vertrag:
        out.append(("C48", "scripts/publikations_vertrag.py wertet die "
                           "V4-Messung `aenderung_befunde` nicht aus – der "
                           "Schreiber-Weg bleibt ungemessen (#1027, Ebene 3)."))

    # e) Selbstheilung (06.11.2026, Auftrag „automatische Selbstheilung"):
    #    Sie ist die EINE Ausnahme vom Grundsatz „kein Auto-Heiler für
    #    Prosa“ und deshalb selbst vertraglich zu halten – vier Zusagen,
    #    jede einzeln prüfbar. Ohne diesen Block könnte jemand die
    #    Heilung entfernen (dann fehlt der Auftrag) oder sie so umbauen,
    #    dass sie Prosa anfasst (dann fehlt die Grenze).
    # Die Flagge muss REGISTRIERT sein, nicht bloß erwähnt. Ein Kommentar
    # („nur mit --auch-live“) ist keine Verdrahtung – dieselbe Lehre wie
    # bei `verdrahtet()` im Selftest-Runner: Am 06.11.2026 bestand eine
    # Prüfung, weil ein YAML-KOMMENTAR den Namen nannte. Wer die
    # `add_argument`-Zeile löscht und den Kommentar stehen lässt, hätte
    # sonst weiter Grün.
    if '"--heilen"' not in gate:
        out.append(("C48", f"scripts/{C48_GATE}: `--heilen` ist nicht als "
                           "Option registriert – die beweisbare Kopie bliebe "
                           "stehen, obwohl sie nachweislich kein eigener Text "
                           "ist (eine Erwähnung im Kommentar zählt nicht)."))
    else:
        if '"--auch-live"' not in gate:
            out.append(("C48", f"scripts/{C48_GATE}: `--auch-live` ist nicht "
                               "als Option registriert – ohne diese Sperre "
                               "würde die Heilung live geschaltete Artikel "
                               "ohne Auftrag ändern."))
        if "KOPIE_MIN_WOERTER" not in gate:
            out.append(("C48", f"scripts/{C48_GATE}: `KOPIE_MIN_WOERTER` "
                               "fehlt – ohne Mindestlänge wäre jede geteilte "
                               "Wendung löschbar."))
        # Die Grenze selbst: Heilung darf niemals PROSA umschreiben. Sie
        # entfernt nur Blöcke; ein Formulierungs-Aufruf wäre der Bruch.
        #
        # Geprüft wird CODE, nicht Text: „ein Richter, der Prosa umschreibt,
        # ist ein Autor“ steht als BEGRÜNDUNG im Modul, und die Meldung
        # „Passage eigenständig formulieren“ ist die Anweisung AN die
        # Redaktion. Eine Wache, die ihren eigenen Kommentar als Verstoß
        # liest, meldet rot, wo alles richtig ist – am 06.11.2026 genau so
        # passiert. Deshalb: Kommentare und String-Literale fliegen raus,
        # dann wird im Rest (also in echtem Code) gesucht.
        ohne_texte = re.sub(r"#[^\n]*", "", gate)
        ohne_texte = re.sub(r'""".*?"""', "", ohne_texte, flags=re.S)
        ohne_texte = re.sub(r'"[^"\n]*"|\'[^\'\n]*\'', "", ohne_texte)
        for verboten, was in (("formuliere", "Formulierung"),
                              ("umschreib", "Umschreiben"),
                              ("rewrite", "Rewrite")):
            if verboten in ohne_texte.lower():
                out.append(("C48", f"scripts/{C48_GATE}: enthält im CODE "
                                   f"`{verboten}` – {was} gehört nicht in "
                                   "eine Heilung, die nur beweisbare Kopien "
                                   "entfernt (ein Richter, der Prosa "
                                   "umschreibt, ist ein Autor)."))
                break

    return out


def c34_auslieferung_vor_siegel(script_texts, wflows, root=BLOG_DIR):
    """Kein Mess-Schritt darf die öffentliche Auslieferung blockieren."""
    out = []
    deploy = ""
    watchdog_wf = ""
    for pfad, inhalt in (wflows or {}).items():
        basis = os.path.basename(pfad)
        if basis == "deploy.yml":
            deploy = inhalt or ""
        elif basis == "bot-watchdog.yml":
            watchdog_wf = inhalt or ""
    wache = (script_texts or {}).get("bot_watchdog.py", "")
    broker = (script_texts or {}).get("watchdog_recovery.py", "")

    if not deploy:
        out.append(("C34", ".github/workflows/deploy.yml fehlt – ohne den "
                           "Auslieferungsweg ist der Vertrag nicht prüfbar."))
        return out

    # (a) Siegel-Schritt wertet den Exit-Code aus ----------------------------
    if C34_SIEGEL_ID not in deploy:
        out.append(("C34", "deploy.yml: dem Release-Scorecard-Schritt fehlt "
                           "`id: scorecard` – sein Ergebnis ist nicht mehr "
                           "auswertbar (#676)."))
    else:
        start = deploy.index(C34_SIEGEL_ID)
        block = deploy[start:start + 4000]
        if 'case "$code" in' not in block:
            out.append(("C34", "deploy.yml: die Release-Scorecard reicht ihren "
                               "Exit-Code durch, statt ihn auszuwerten – jeder "
                               "Werkzeugfehler stoppt die Auslieferung (#676)."))
        else:
            inhaltszweig = _c34_zweig(block, "1)")
            werkzeugzweig = _c34_zweig(block, "*)")
            if "exit 1" not in inhaltszweig:
                out.append(("C34", "deploy.yml: ein Inhaltsbefund der Scorecard "
                                   "(Exit 1) stoppt die Auslieferung nicht mehr "
                                   "– Scheingrün ginge live."))
            if "exit 1" in werkzeugzweig:
                out.append(("C34", "deploy.yml: ein WERKZEUGFEHLER der Scorecard "
                                   "bricht den deploy-Job wieder hart ab – genau "
                                   "die 19,6-Stunden-Blockade aus #676."))
            if "werkzeugfehler=true" not in werkzeugzweig:
                out.append(("C34", "deploy.yml: der Werkzeugfehler wird nicht als "
                                   "Job-Output gemeldet – das Siegel fehlt "
                                   "unbemerkt."))

    # (b) Nach dem Auslieferungs-Beleg darf nichts mehr röten ----------------
    if C34_ARTEFAKT_SCHRITT not in deploy:
        out.append(("C34", "deploy.yml: der Upload des Pages-Artefakts fehlt – "
                           "ohne ihn gibt es keine öffentliche Auslieferung "
                           "(Issue-#537-Klasse)."))
    elif C34_ARTEFAKT_ID not in deploy:
        out.append(("C34", "deploy.yml: der Auslieferungs-Beleg (`id: artefakt`) "
                           "fehlt – das Siegel kann die Veröffentlichung nicht "
                           "belegen (#676)."))
    else:
        if deploy.index(C34_ARTEFAKT_SCHRITT) > deploy.index(C34_ARTEFAKT_ID):
            out.append(("C34", "deploy.yml: der Auslieferungs-Beleg steht VOR dem "
                               "Artefakt-Upload – er belegt dann nichts."))
        danach = deploy[deploy.index(C34_ARTEFAKT_ID):]
        naechster_job = danach.find("\n  pages-deployment:")
        segment = danach if naechster_job < 0 else danach[:naechster_job]
        if "\n      - name:" in segment:
            out.append(("C34", "deploy.yml: nach dem Auslieferungs-Beleg folgt ein "
                               "weiterer Schritt im deploy-Job – jeder spätere "
                               "Meldeschritt kann die Veröffentlichung wieder "
                               "kippen (#676)."))

    # (c) Siegel NACH der Veröffentlichung -----------------------------------
    if C34_SEAL_JOB not in deploy:
        out.append(("C34", "deploy.yml: der Job `release-seal` fehlt – ein "
                           "Werkzeugfehler des Siegels bliebe stumm oder "
                           "blockierte die Auslieferung (#676)."))
    else:
        siegel = deploy[deploy.index(C34_SEAL_JOB):]
        if "always()" not in siegel[:1200]:
            out.append(("C34", "deploy.yml: `release-seal` läuft nicht mit "
                               "`if: always()` – das Siegel fällt genau dann aus, "
                               "wenn ein Vorläufer rot war (#676)."))
        if 'ARTEFAKT_OK" != "true"' not in siegel:
            out.append(("C34", "deploy.yml: `release-seal` prüft den "
                               "Auslieferungs-Beleg nicht – eine ausgebliebene "
                               "Veröffentlichung bliebe grün."))
        if 'SCORECARD_WERKZEUGFEHLER" = "true"' not in siegel:
            out.append(("C34", "deploy.yml: `release-seal` meldet den "
                               "Werkzeugfehler der Scorecard nicht – das Siegel "
                               "fehlte unbemerkt."))
        if "exit 1" not in siegel:
            out.append(("C34", "deploy.yml: `release-seal` beendet den Lauf nicht "
                               "rot – das zentrale Fehler-Alerting sähe nichts."))

    # (d) Watchdog nennt die Ursache und heilt selbst ------------------------
    if "def classify_deploy_jobs(" not in wache:
        out.append(("C34", "bot_watchdog.py: die Auslieferungs-Diagnose "
                           "(`classify_deploy_jobs`) fehlt – der Watchdog meldet "
                           "wieder nur den HTTP-Status (#676)."))
    if "ARTEFAKT_SCHRITT" not in wache:
        out.append(("C34", "bot_watchdog.py: der Watchdog kennt den "
                           "Auslieferungsschritt nicht und kann eine Blockade "
                           "nicht erkennen (#676)."))
    if "watchdog_recovery.py --live-site" not in wache:
        out.append(("C34", "bot_watchdog.py: der Live-Site-Befund nennt keinen "
                           "maschinellen Heilungsweg – bei Besitzer `auto` ist "
                           "das eine Sackgasse (#676)."))
    if "--live-site" not in broker:
        out.append(("C34", "watchdog_recovery.py: die Selbstheilung `--live-site` "
                           "fehlt – der Catchup würde nie ausgelöst (#676)."))
    elif "return 3" not in broker:
        out.append(("C34", "watchdog_recovery.py: `--live-site` dispatcht auch in "
                           "eine blockierte Auslieferung – der Lauf scheitert am "
                           "selben Schritt (#676)."))
    if "--live-site" not in watchdog_wf:
        out.append(("C34", "bot-watchdog.yml: die Live-Site-Selbstheilung ist "
                           "nicht verdrahtet – der Befund bleibt ein Ticket ohne "
                           "Heiler (#676)."))
    elif "CHECK3" not in watchdog_wf:
        out.append(("C34", "bot-watchdog.yml: die Nachmessung deckt CHECK3 nicht "
                           "ab – ein geheilter Befund erzeugt trotzdem ein "
                           "Ticket (#446-Klasse)."))

    # (e) Regressionstest ----------------------------------------------------
    for name in C34_TESTS:
        if not os.path.isfile(os.path.join(root, "scripts", "tests", name)):
            out.append(("C34", f"scripts/tests/{name} fehlt – der Vertrag "
                               "‚Auslieferung vor Siegel‘ wäre ungetestet "
                               "(#676)."))
    return out


# --- C33: Maschinen-Artefakte werden gegengelesen (WF-D4E0 #653) ------------
# ---------------------------------------------------------------------------
# Haus-Nummern: C24 ist die C24 Bank, C31 der Robustheits-Vertrag
# (robustheits_gate.py) – C33 ist darum die nächste freie Nummer.
# ---------------------------------------------------------------------------
# Auslöser: Sechs Nächte hintereinander meldete der harte End-Gate der
# Content-Reserve „🛑 RESERVE-ENGPAß: nur 0/6 Kandidaten gate-fertig“, und
# in keiner dieser Nächte war der Vorrat leer. `data/reserve-readiness.json`
# lag nach einem Merge als strukturell kaputtes JSON in main (zwei Stände
# desselben Artefakts verschmolzen) und `data/reserve-quarantine.json`
# gleich mit. Niemand las die Artefakte gegen – der End-Gate las daraus eine
# „0“, und eine fehlgeschlagene Messung sah aus wie ein leerer Lagerbestand.
# Die Folge war teurer als der Defekt: sechs Nächte Reparatur in die falsche
# Richtung (KI-Keys, Themenmangel, Produktion), während die Ursache ein
# halbes Artefakt war.
#
# Was der Vertrag verlangt:
#   a) Eine Wache, die den Artefakt-Korpus prüft (Klassen A1–A6),
#   b) fail-closed: sie rekonstruiert kein unlesbares Artefakt,
#   c) Verdrahtung am PR-Pfad (ein kaputtes Artefakt darf nicht nach main)
#      UND am Reserve-Lauf, letzteres NACH den heilenden Stufen,
#   d) Ursachenklassen am End-Gate: „nicht gemessen“ ≠ „zu wenig Vorrat“,
#   e) Siegel und Regressionstest – ein Vertrag ohne Test ist Prosa.
C33_KLASSEN = ("A1", "A2", "A3", "A4", "A5", "A6")
C33_PFLICHT_WF = ("integrity-lock.yml", "content-reserve.yml")


def c33_artefakt_waechter(script_texts, wflows, root=BLOG_DIR,
                          python_bin=None):
    out = []
    wache = script_texts.get("artefakt_waechter.py", "")
    gate = script_texts.get("reserve_gate.py", "")
    readiness = script_texts.get("reserve_readiness.py", "")
    kerndateien = _read(os.path.join(root, "scripts", "integrity_guard.py"))
    test = os.path.join(root, "scripts", "tests", "test_artefakt_waechter.py")

    dateien: dict[str, str] = {}
    for pfad, text in (wflows or {}).items():
        dateien[os.path.basename(str(pfad))] = text

    if not wache:
        out.append(("C33", "scripts/artefakt_waechter.py fehlt – ohne die "
                           "Wache ist „unsere Maschinen-Artefakte sind "
                           "heil“ eine Behauptung, kein Zustand (#653, "
                           "fail-closed)."))
        return out

    # a) Erkennung aller sechs Klassen. Eine Wache, die nur JSON prüft,
    #    übersieht genau die Hälfte: A6 (Frontmatter) ist die Klasse, an
    #    der Hugo beim Bauen stirbt, und A4 (Konfliktmarker) die, die ein
    #    Merge hinterlässt.
    for klasse in C33_KLASSEN:
        if klasse not in wache:
            out.append(("C33", f"scripts/artefakt_waechter.py: Klasse {klasse} "
                               "fehlt – eine Wache, die eine Klasse nicht "
                               "kennt, meldet für sie Grün (#653)."))

    # b) Selbsttest und Wirkungsprobe: eine Wache, deren Behauptungen
    #    niemand nachstellt, ist Dekoration (C25-Logik, sinngemäß).
    for flagge, feld, sinn in (("--selftest", "args.selftest",
                                "der Beweis der Erkennung"),
                               ("--wirkungsprobe", "args.wirkungsprobe",
                                "der Beweis der Heilung"),
                               ("--heal", "args.heal",
                                "die Selbstheilung")):
        if flagge not in wache:
            out.append(("C33", f"scripts/artefakt_waechter.py: {flagge} fehlt "
                               f"– ohne {sinn} bleibt die Wache eine Zusage."))
        elif feld not in wache:
            out.append(("C33", f"scripts/artefakt_waechter.py: {flagge} ist "
                               "nicht ausgewertet – eine Flagge, die niemand "
                               "liest, ist Papier (#653)."))

    # c) FAIL-CLOSED: Ein nicht mehr lesbares Artefakt zu rekonstruieren
    #    hieße, Inhalt zu erfinden. Die Wache darf nur A2 heilen (doppelte
    #    Schlüssel: der letzte Eintrag gewinnt, mit Gegenprobe).
    if "heile(" in wache and "A1" not in wache.split("def heile(")[-1][:900]:
        if "nicht mehr lesbar" not in wache and "rekonstru" not in wache.lower():
            out.append(("C33", "scripts/artefakt_waechter.py: die Heilung "
                               "begründet nicht, warum sie unlesbare "
                               "Artefakte auslässt – rekonstruierter Inhalt "
                               "wäre erfunden (#653, fail-closed)."))

    # d) C6: Ohne Selbsttest im vertraglichen Minimum führt die Wache
    #    irgendwann niemand aus (Befund C).
    if "artefakt_waechter.py" not in GUARDS:
        out.append(("C33", "scripts/artefakt_waechter.py steht nicht in "
                           "governance_contract.GUARDS – ohne den Zwang zum "
                           "Selbsttest im Minimum verstummt die Wache "
                           "(C6, #653)."))

    # e) Verdrahtung: der PR-Pfad UND der Reserve-Lauf.
    for name in C33_PFLICHT_WF:
        text = dateien.get(name, "")
        if not text:
            out.append(("C33", f".github/workflows/{name} fehlt – das "
                               "Artefakt-Siegel hat keinen Ort, an dem es "
                               "verlangt wird (#653)."))
        elif "scripts/artefakt_waechter.py" not in text:
            out.append(("C33", f".github/workflows/{name} ruft den "
                               "Artefakt-Wächter nicht – ein strukturell "
                               "kaputtes Maschinen-Artefakt bliebe "
                               "unbemerkt (#653)."))

    # f) REIHENFOLGE im Reserve-Lauf: ERST heilen (Stufe 3 schreibt das
    #    Zertifikat neu), DANN urteilen. Ein am Lauf-Anfang platzierter
    #    Wächter würde die Stufe abschalten, die seinen eigenen Fund heilt
    #    – genau das war der Fehler der übersprungenen Stufen 1–3.
    reserve = dateien.get("content-reserve.yml", "")
    if reserve and "scripts/artefakt_waechter.py" in reserve:
        i_wache = reserve.rindex("scripts/artefakt_waechter.py")
        i_stufe3 = reserve.find("scripts/reserve_readiness.py")
        if i_stufe3 < 0 or i_wache < i_stufe3:
            out.append(("C33", "content-reserve.yml: der Artefakt-Wächter "
                               "steht VOR der Zertifizierung – er würde die "
                               "Stufe überspringen, die seinen Fund heilt "
                               "(#653). Reihenfolge: heilen, dann urteilen."))
        if "artefakt_waechter.py --selftest" not in reserve:
            out.append(("C33", "content-reserve.yml: der Selbsttest des "
                               "Artefakt-Wächters läuft nicht mit – eine "
                               "Wache, die ihren eigenen Beweis nicht führt, "
                               "kann still erblinden (#653)."))
        if "if: ${{ !cancelled() }}" not in reserve:
            out.append(("C33", "content-reserve.yml: dem Artefakt-Schritt "
                               "fehlt `!cancelled()` – als harter Fehler "
                               "würde er den Lauf abbrechen, statt den "
                               "Befund zu sichern (#653)."))

    # g) Stufe 3 (Zertifizierung) muss IMMER laufen. Sie schreibt das
    #    Artefakt, aus dem der End-Gate urteilt – wird sie übersprungen,
    #    liest er den Stand der VORNACHT und gibt ihn als diese Nacht aus.
    if reserve:
        # Der Stufen-Block wird am Schritt-NAMEN gesucht, nicht am bloßen
        # Vorkommen von „Stufe 3“: Der Name steht im Kommentar einer ANDEREN
        # Stufe und hätte die Prüfung sonst auf den falschen Block gelenkt
        # (die Regel fände eine Bedingung, die sie gar nicht meint).
        treffer = re.search(
            r"^      - name:[^\n]*Stufe 3[^\n]*\n(.*?)(?=^      - name:|\Z)",
            reserve, re.S | re.M)
        if not treffer:
            out.append(("C33", "content-reserve.yml: Stufe 3 "
                               "(Zertifizierung) fehlt – ohne sie gibt es "
                               "keine Messung, nur ein altes Artefakt "
                               "(#653)."))
        else:
            block = treffer.group(1)
            condition = re.search(r"^\s*if:\s*(.*)$", block, re.M)
            if condition and re.search(r"steps\.wachen\.(?:conclusion|outcome)", condition.group(1)):
                out.append(("C33", "content-reserve.yml: Stufe 3 hängt am "
                                   "Wachen-Selbsttest – die Messung wird "
                                   "dann übersprungen und der End-Gate liest "
                                   "den Stand der VORNACHT als diese Nacht "
                                   "(#653)."))
            elif "!cancelled()" not in block:
                out.append(("C33", "content-reserve.yml: Stufe 3 hat keine "
                                   "eigene Lauf-Bedingung – eine übersprungene "
                                   "Messung darf nie als Vorrats-Urteil "
                                   "aussehen (#653)."))

    # h) Ursachenklassen am End-Gate: „nicht gemessen“ darf nicht als
    #    „zu wenig Vorrat“ gemeldet werden. Genau diese Verwechslung hat
    #    #653 sechs Nächte lang die Reparatur in die falsche Richtung
    #    geschickt.
    if not gate:
        out.append(("C33", "scripts/reserve_gate.py fehlt – ohne ihn gibt es "
                           "keinen Ort, an dem eine Messung von einem "
                           "Vorrats-Urteil zu unterscheiden wäre (#653)."))
    else:
        for marke, sinn in (("def zertifikat_lage(", "die Klasse des Zertifikats"),
                            ("KLASSE_ARTEFAKT", "die Klasse „nicht gemessen“"),
                            ("KLASSE_KETTE", "die Klasse „Kette übersprungen“"),
                            ("def ketten_lage(", "die Lage der Kette")):
            if marke not in gate:
                out.append(("C33", f"scripts/reserve_gate.py: {marke} fehlt – "
                                   f"ohne {sinn} sieht eine fehlgeschlagene "
                                   "Messung wieder wie ein leerer Vorrat aus "
                                   "(#653)."))
        if "RESERVE_STUFE3_STATUS" not in gate:
            out.append(("C33", "scripts/reserve_gate.py liest die Ketten-Lage "
                               "nicht aus der Umgebung – ohne sie kann der "
                               "Lauf nicht wissen, dass seine Messung "
                               "übersprungen wurde (#653)."))

    # i) Der Schreiber prüft, was er geschrieben hat: atomar und mit
    #    Gegenprobe. Ein Zertifikat ist danach entweder alt oder neu, nie
    #    halb – und ein halbes hätte niemand bemerkt (#653).
    #
    #    NACHTRAG 08.10.2026 (#661): Der Beweis für den unteilbaren Tausch
    #    ist NICHT mehr ein eigenes `os.replace(` in dieser Datei, sondern
    #    die Abgabe an `artifacts.write_object` – den EINEN versiegelten
    #    Schreiber für Schnappschüsse und Zertifikate (#634). Warum das die
    #    strengere Fassung ist: `os.replace(` im Quelltext sagt nur, dass
    #    irgendwo unteilbar getauscht wird – eine zweite Schreibroutine
    #    daneben (mit eigener, schwächerer Gegenprobe) erfüllte die alte
    #    Marke trotzdem, und genau so stand es nach #662 da: zwei Wege zum
    #    Zertifikat, einer mit fsync und doppelter-Schlüssel-Prüfung, einer
    #    ohne. Die Marke verlangt jetzt, dass dieser Schreiber den
    #    versiegelten Weg benutzt; Regel (j) verlangt zusätzlich, dass
    #    dieser Weg selbst unter Siegel steht. Beides zusammen ist mehr
    #    als die alte Probe, nicht weniger.
    if not readiness:
        out.append(("C33", "scripts/reserve_readiness.py fehlt – ohne den "
                           "Schreiber gibt es kein Zertifikat (#653)."))
    else:
        for marke, sinn in (("def schreibe_zertifikat(",
                             "das atomische Schreiben"),
                            ("artifacts.write_object(",
                             "der unteilbare Tausch im einen versiegelten "
                             "Schreiber"),
                            ("object_pairs_hook",
                             "die Gegenprobe auf doppelte Schlüssel")):
            if marke not in readiness:
                out.append(("C33", f"scripts/reserve_readiness.py: {marke} "
                                   f"fehlt – ohne {sinn} kann ein halbes "
                                   "Artefakt im Repo stehen (#653)."))

    # j2) Der Schreiber, an den oben abgegeben wird, muss selbst unter
    #     Siegel stehen. Delegation an eine Datei, die jeder ändern darf,
    #     wäre nur eine verschobene Behauptung (#661).
    if "reserve_artifacts.py" not in kerndateien:
        out.append(("C33", "scripts/reserve_artifacts.py steht nicht unter "
                           "dem Integritäts-Siegel – reserve_readiness.py "
                           "gibt den unteilbaren Tausch an ihn ab; als "
                           "ungesiegelte Datei könnte der Schreiber still "
                           "verändert werden (#661)."))

    # j) Siegel und Regressionstest: eine Wache, die man löschen darf,
    #    ohne dass irgendwo etwas rot wird, ist eine Empfehlung.
    if "artefakt_waechter.py" not in kerndateien:
        out.append(("C33", "scripts/artefakt_waechter.py steht nicht unter "
                           "dem Integritäts-Siegel – als ungesiegelte Datei "
                           "könnte die Wache still verändert werden (#653)."))
    if not os.path.exists(test):
        out.append(("C33", "scripts/tests/test_artefakt_waechter.py fehlt – "
                           "ohne Regressionstest ist dieser Vertrag Prosa "
                           "(#653)."))
    return out


# --- C34: Blustradius – ein Befund an einem Artikel friert nicht die Site ein
# ---------------------------------------------------------------------------
# Auslöser (Bot-Watchdog #676, 09.10.2026): „Neuester Artikel nicht live",
# HTTP 404 auf /posts/2026-10-07-campingurlaub-…/ – obwohl der Artikel
# veröffentlichungsreif im Repo lag (draft: false, redaktionell geprüft,
# Cover, Quellen, Faktencheck). Der Deploy war 13× in Folge am Schritt
# „Release-Scorecard (Produktionswahrheit versiegeln, fail-closed)"
# gestorben, weil RD1-duplikate den End-CTA eines Kandidaten als
# wortgleiches Duplikat maß, den affiliate_intent_contract wörtlich
# vorschreibt. Die Scorecard steht vor upload-pages-artifact: EIN roter
# Kandidat hielt damit nicht einen Artikel zurück, sondern das komplette
# Pages-Deployment – 42 Live-Artikel eingefroren, Vertonung, Suchindex und
# deploy-pages liefen nie. Der Deploy-Catchup hatte den Deploy sechsmal
# angestoßen; das Ticket riet zu einer Maßnahme, die den Ausfall verlängerte.
#
# Was der Vertrag verlangt:
#   a) ISOLATION VOR DEM END-GATE: blockierte Kandidaten einzeln auf hold
#      (nie park, nie Inhaltsumschrift), Quote nachfüllen, neu bauen,
#      erneut messen – begrenzte Konvergenz.
#   b) EINE MESSREGEL: gemessen wird über release_scorecard, nicht über
#      eine eigene Ampel (Lektion #521, C19).
#   c) FAIL-CLOSED bleibt: Werkzeugfehler (Exit 2) werden NICHT isoliert,
#      der Exit-Code wird durchgereicht, kein `|| true` /
#      continue-on-error am Schritt.
#   d) URSACHE STATT SYMPTOM: Der Watchdog-Befund „Neuester Artikel nicht
#      live" benennt Job und Schritt des Deploy-Fehlschlags (Lektion
#      WF-A535 #529: ein roter Schritt, der die Ursache nicht nennt,
#      erzieht zum Wegsehen).
#   e) HAUS-TEMPLATES AUS DER SSOT: Die Redundanz-Messung erkennt
#      vertraglich vorgeschriebene CTA-Blöcke und Haus-Formeln über die
#      erzeugenden Module, nicht über eine Whitelist, die mit jeder neuen
#      Variante verrottet – und die Ausnahme ist begründet (stille
#      Ausnahme = Scheingrün) und hat eine Gegenprobe (Redaktionssatz hebt
#      sie auf).
C34_WACHEN = ("release_isolation.py", "duplikat_guard.py")


def c34_blustradius(script_texts, wflows, root=BLOG_DIR):
    out = []
    isolation = script_texts.get("release_isolation.py", "")
    duplikat = script_texts.get("duplikat_guard.py", "")
    watchdog = script_texts.get("bot_watchdog.py", "")
    news = script_texts.get("news_writer.py", "")

    dateien: dict[str, str] = {}
    for pfad, text in (wflows or {}).items():
        dateien[os.path.basename(str(pfad))] = text
    deploy = dateien.get("deploy.yml", "")

    if not isolation:
        out.append(("C34", "scripts/release_isolation.py fehlt – ohne die "
                           "Isolation friert EIN blockierter Kandidat die "
                           "komplette öffentliche Auslieferung ein (#676)."))
        return out

    # a) Isolation: hold mit Grund, Quote, Rebuild, begrenzte Runden.
    for baustein, sinn in (
            ("def blockierte_kandidaten", "die Auswahl dessen, was isoliert wird"),
            ("park_state.hold(", "hold statt park – park() holte den Artikel "
                                 "automatisch zurück und machte die Blockade "
                                 "unsichtbar (#129)"),
            ("refill_until_min", "die Quote-Nachfüllung (#287/#610) – ohne sie "
                                 "endet der Tag unter dem Mindestziel"),
            ("def neu_bauen", "der Rebuild – ohne ihn prüft die zweite Messung "
                              "einen Build, in dem der Artikel noch steckt (C33)"),
            ("MAX_ISOLATIONEN_PRO_LAUF", "die Obergrenze – ein strukturelles "
                                         "Problem soll rot bleiben, nicht den "
                                         "Vorrat leerräumen"),
            ("--runden", "die begrenzte Konvergenz (keine Endlosschleife)"),
            ("--selftest", "der Selbsttest (C6)"),
            ("--trockenlauf", "der Trockenlauf (C15: Beweis heilt nicht)")):
        if baustein not in isolation:
            out.append(("C34", f"scripts/release_isolation.py: {baustein} fehlt "
                               f"– ohne {sinn} ist die Isolation keine (#676)."))

    if "park_state.park(" in isolation:
        out.append(("C34", "scripts/release_isolation.py ruft park_state.park() "
                           "– ein blockierter Kandidat käme am nächsten Slot "
                           "automatisch wieder, die Blockade wäre unsichtbar "
                           "(#676, Zustandsmaschine park_state)."))

    # b) Eine Messregel: über release_scorecard, nie eine eigene Ampel.
    if "release_scorecard" not in isolation:
        out.append(("C34", "scripts/release_isolation.py misst nicht über "
                           "release_scorecard – zwei Messregeln, zwei Ampeln "
                           "(Lektion #521, C19)."))

    # c) Fail-closed: Werkzeugfehler dürfen nicht isoliert werden.
    if "EXIT_WERKZEUGFEHLER" not in isolation:
        out.append(("C34", "scripts/release_isolation.py kennt keinen "
                           "Werkzeugfehler-Exit – eine ausgefallene Messung "
                           "würde als Inhalt behandelt und still isoliert "
                           "(C33, #676)."))

    # d) Verdrahtung im Deploy: VOR der finalen Scorecard, ohne Still-Schalter.
    if "release_isolation.py" not in deploy:
        out.append(("C34", ".github/workflows/deploy.yml ruft die "
                           "Auslieferungs-Isolation nicht – der Blustradius "
                           "eines Kandidaten bleibt die ganze Site (#676)."))
    else:
        i_iso = deploy.find("release_isolation.py --commit-sha")
        # ANKER-REPARATUR 10.10.2026: Gesucht wird der SCHRITT, nicht das Wort.
        # Der blanke String „Release-Scorecard (Produktionswahrheit versiegeln“
        # steht seit #686 auch in einem KOMMENTAR am Kopf von deploy.yml (Zeile
        # ~324) – `find` fand den Kommentar, hielt ihn für die Scorecard und
        # meldete die Isolation (Zeile ~704) als „steht NACH der Scorecard“.
        # Ein Vertrag, der den echten Baum beanstandet, ist schlimmer als kein
        # Vertrag: Er trainiert zum Wegsehen (C2).
        i_score = deploy.find(
            "- name: Release-Scorecard (Produktionswahrheit versiegeln")
        if i_iso < 0:
            out.append(("C34", "deploy.yml: die Isolation wird nicht mit "
                               "--commit-sha aufgerufen (Siegel-Bindung fehlt)."))
        elif i_score >= 0 and i_iso > i_score:
            out.append(("C34", "deploy.yml: die Isolation steht NACH der "
                               "finalen Release-Scorecard – der Deploy ist an "
                               "dieser Stelle schon gestorben, die Isolation "
                               "käme zu spät (#676)."))
        for zeile in deploy.splitlines():
            if "release_isolation.py" in zeile and ("|| true" in zeile
                                                    or "continue-on-error" in zeile):
                out.append(("C34", "deploy.yml: die Isolation ist mit `|| true`/"
                                   "continue-on-error verdrahtet – ein roter "
                                   "Kandidat ginge als Grün durch (Scheingrün, "
                                   "#676)."))
        if 'exit "$iso"' not in deploy:
            out.append(("C34", "deploy.yml: der Exit-Code der Isolation wird "
                               "nicht durchgereicht – ohne ihn stoppt ein "
                               "Dauerrot den Deploy nicht (#676)."))

    # e) Ursache statt Symptom im Watchdog.
    if "deploy_ausfall_spur" not in watchdog:
        out.append(("C34", "scripts/bot_watchdog.py benennt den Deploy-"
                           "Fehlschlag nicht (Job/Schritt) – das Ticket riet "
                           "am 09.10.2026 zu einem Catchup, der denselben "
                           "Fehlschlag sechsmal wiederholte (#676)."))
    elif "DEPLOY_SCHRITT" not in watchdog:
        out.append(("C34", "scripts/bot_watchdog.py: der fehlende Schritt steht "
                           "nicht im Nachweis – ohne ihn ist die Meldung ein "
                           "Symptom ohne Ursache (#676)."))

    # f) Haus-Templates aus der SSOT, nicht aus einer Whitelist.
    if not duplikat:
        out.append(("C34", "scripts/duplikat_guard.py fehlt – die Quelle von "
                           "RD1, dem blockierenden Redundanz-Befund (#676)."))
    else:
        if "affiliate_intent_contract" not in duplikat:
            out.append(("C34", "scripts/duplikat_guard.py leitet die Haus-CTA "
                               "nicht aus affiliate_intent_contract ab – der "
                               "Widerspruch zweier Wachen (Vertrag schreibt "
                               "Wortlaut vor, Messung meldet ihn als Plagiat) "
                               "ist die Ursache von #676."))
        if "def haus_template_grund" not in duplikat:
            out.append(("C34", "scripts/duplikat_guard.py begründet die "
                               "Ausnahme nicht – eine stille Ausnahme ist ein "
                               "Scheingrün (Lektion #521, C19)."))
        if "news_writer" not in duplikat:
            out.append(("C34", "scripts/duplikat_guard.py kennt die Haus-Formeln "
                               "des News-Desk nicht – dieselbe Klasse wie der "
                               "CTA (Format wird als Inhaltsklau gemessen, #676)."))
    if "STAND_INTRO" not in news:
        out.append(("C34", "scripts/news_writer.py: die News-Dateline steht "
                           "nicht als benannte Konstante STAND_INTRO – als "
                           "f-string in main() ist sie für keine andere Wache "
                           "greifbar und verrottet zur Whitelist-Lücke (#676)."))

    # g) Siegel und Test: eine Regel ohne Regressionstest ist Prosa.
    for wache in C34_WACHEN:
        if wache not in GUARDS:
            out.append(("C34", f"scripts/{wache} steht nicht in "
                               "governance_contract.GUARDS – ohne den Zwang zum "
                               "Selbsttest im vertraglichen Minimum verstummt "
                               "die Wache (C6, #676)."))
        if not os.path.exists(os.path.join(root, "scripts", "tests",
                                           f"test_{wache[:-3]}.py")):
            out.append(("C34", f"scripts/tests/test_{wache[:-3]}.py fehlt – "
                               "ohne Regressionstest ist dieser Vertrag Prosa "
                               "(#676)."))

    runbook = os.path.join(root, "docs", "ANLEITUNG-AUSLIEFERUNGS-ISOLATION.md")
    if not os.path.exists(runbook):
        out.append(("C34", "docs/ANLEITUNG-AUSLIEFERUNGS-ISOLATION.md fehlt – "
                           "ohne Runbook bleibt die Isolation eine Zeile im "
                           "Workflow, die niemand bedienen kann (#676)."))

    # h) Ein DATEN-Befund darf die CODE-Prüfung nicht stummschalten.
    # Am 09.10.2026 war `regression` rot, weil zwei SHA-256-Zertifikate des
    # Reserve-Snapshots alt waren – und weil dieser Schritt VOR der Suite
    # steht, wurde die einzige vollständige Unit-Test-Ausführung des Repos
    # `skipped`. Damit lief kein Test mehr, auch die neuen aus #674/#676
    # nicht: Ein Befund über einen Zustand fror die Prüfung des Codes ein.
    # Dieselbe Klasse wie #676, nur auf der Prüfebene. Der Job bleibt über
    # den Snapshot rot (fail-closed, #634), aber die Prüfung muss laufen.
    regress = dateien.get("publication-reliability-tests.yml", "")
    if regress and "unittest discover" in regress:
        zeilen = regress.splitlines()
        idx = next((i for i, z in enumerate(zeilen)
                    if "unittest discover" in z), None)
        if idx is not None:
            # Rückwärts zum Anfang dieses Schrittes (`- name:` / `- run:` /
            # `- uses:`) und prüfen, ob der Schritt bedingt weiterläuft.
            anfang = idx
            while anfang > 0 and not zeilen[anfang].lstrip().startswith("- "):
                anfang -= 1
            schritt = "\n".join(zeilen[anfang:idx + 1])
            if "!cancelled()" not in schritt and "always()" not in schritt:
                out.append(("C34", ".github/workflows/"
                                   "publication-reliability-tests.yml: die "
                                   "vollständige Unit-Test-Suite läuft nicht "
                                   "bei einem Fehlschlag davor – ein "
                                   "Daten-Befund (z. B. ein altes "
                                   "Reserve-Zertifikat) schaltet damit die "
                                   "einzige Code-Prüfung des Repos aus. Der "
                                   "Schritt braucht `if: ${{ !cancelled() }}` "
                                   "(#676)."))
    return out


# --- C25: Deckung heißt Wirkung (WACHE-609, 07.10.2026)
# Der Code ist bewusst NICHT C24: „C24“ bezeichnet im Haus die
# C24 Bank (Affiliate-Anker/Tooltips). Eine Governance-Regel „C24“
# wäre in Logs und Greps nicht mehr von der Marke zu unterscheiden.
# ---------------------------------------------------------------------------
# Auslöser: `readability_failures` galt als gedeckt, weil `profi_polish.py`
# in der Heiler-Kette der Reserve stand – und der Vorrat stand trotzdem bei
# 2/6, sieben Kandidaten allein an der Lesbarkeit geparkt (Flesch 53,1–59,9);
# der Publikationstag endete 1/2 (Produktions-Wache, P2, Issue #609).
# Ein Name in der Kette ist eine Behauptung – die Wache beweist sie:
#   * Regeln mit Zahlen-Versprechen (PROBEN_PFLICHT) brauchen mindestens
#     einen Heiler mit Wirkungsprobe,
#   * der Heiler muss in `reserve_finisher.HEALER_CHAIN` wirklich laufen,
#   * die Schwelle muss importiert sein (keine zweite Zahl, Lehre #585),
#   * und die Probe muss JETZT grün laufen (Exit 0) – auf diesem Baum.
def c25_deckung_wirkung(script_texts, root=BLOG_DIR, python_bin=None):
    out = []
    rhc = script_texts.get("reserve_healer_coverage.py", "")
    rf = script_texts.get("reserve_finisher.py", "")
    heiler = script_texts.get("lesbarkeit_heiler.py", "")
    if not rhc or not rf or not heiler:
        out.append(("C25", "reserve_healer_coverage.py / reserve_finisher.py / "
                           "lesbarkeit_heiler.py nicht lesbar – die Wirkungs-"
                           "Deckung ist nicht prüfbar."))
        return out
    if "WIRKUNGS_PROBEN" not in rhc or "def wirkungsdeckung(" not in rhc:
        out.append(("C25", "scripts/reserve_healer_coverage.py: Wirkungsproben "
                           "fehlen – eine Deckung ohne Wirkung ist Papier (#609)."))
    if "PROBEN_PFLICHT" not in rhc or "readability_failures" not in rhc:
        out.append(("C25", "scripts/reserve_healer_coverage.py: die Pflicht-Regeln "
                           "mit Zahlen-Versprechen fehlen (readability_failures)."))
    if "lesbarkeit_heiler.py" not in rhc:
        out.append(("C25", "scripts/reserve_healer_coverage.py nennt den "
                           "Lesbarkeits-Heiler nicht – das Tor gälte wieder als "
                           "gedeckt, ohne dass es jemand bewegt (#609)."))
    if '("lesbarkeit_heiler.py"' not in rf:
        out.append(("C25", "reserve_finisher.HEALER_CHAIN fährt den Lesbarkeits-"
                           "Heiler nicht – die Reserve bliebe bei Flesch < 60 "
                           "strukturell unerreichbar (#609)."))
    if "NEW_FLESCH_MIN" not in heiler:
        out.append(("C25", "scripts/lesbarkeit_heiler.py importiert die Schwelle "
                           "`readability_check.NEW_FLESCH_MIN` nicht – zweite "
                           "Wahrheit (#585)."))
    if re.search(r"NEW_FLESCH_MIN\s*=\s*[0-9]", heiler):
        out.append(("C25", "scripts/lesbarkeit_heiler.py definiert die Flesch-"
                           "Schwelle selbst – die importierte SSOT ist die eine "
                           "Wahrheit (#585)."))
    if "--wirkungsprobe" not in heiler or "def wirkungsprobe(" not in heiler:
        out.append(("C25", "scripts/lesbarkeit_heiler.py: `--wirkungsprobe` fehlt "
                           "– ein Heiler ohne Probe kann seine Wirkung nicht belegen."))
    # Der scharfe Teil: die Probe muss JETZT grün sein (Exit 0).
    bin_ = python_bin or sys.executable or "python3"
    try:
        lauf = subprocess.run(
            [bin_, os.path.join(root, "scripts", "lesbarkeit_heiler.py"),
             "--wirkungsprobe"],
            cwd=root, capture_output=True, text=True, timeout=180)
    except (OSError, subprocess.TimeoutExpired) as exc:
        out.append(("C25", f"Wirkungsprobe nicht ausführbar "
                           f"({exc.__class__.__name__}) – fail-closed."))
        return out
    if lauf.returncode != 0:
        zeilen = ((lauf.stdout or "") + (lauf.stderr or "")).strip().splitlines()
        out.append(("C25", "Wirkungsprobe ROT: "
                           + (zeilen[-1][:160] if zeilen
                              else f"Exit {lauf.returncode}")))
    return out


# --- C26: Ein Beleg gehört seinem Tag (WF-54C4 #610, 07.10.2026) -----------
# Auslöser: `publication_check.py` schrieb seinen Beleg bei JEDEM Lauf in
# dieselbe Datei `tmp/publication-receipt.json`, und `publication_incident.py`
# schloss das offene Issue bei JEDEM grünen Lauf. Die SLO misst aber immer den
# JÜNGSTEN Publikationstag: Das Ticket über den 05.10.2026 (Source und öffentlich
# je 1/2) wäre am 07.10. mit dem Beleg des 07.10. geschlossen worden – der
# Fehltag wäre nie verbucht worden, und der Beweis wäre mit der Datei
# überschrieben. Dazu die zweite Hälfte derselben Nacht: Ein Reserve-Artikel,
# vom späten Gate auf `draft: true` zurückgestuft, trug noch
# `reserve_published` – die Signatur, mit der Sichtung und Janitor ihn als
# „Rückläufer“ lasen (der Inhalt lebe live) und sofort löschten. Er war nie
# öffentlich: Der Tag verlor Auslieferung UND Material. Diese Regel hält
# fest, dass ein Beleg seinem Tag gehört und ein Löschgrund einen Beweis
# braucht.
def c26_beleg_je_tag(script_texts, wflows, root=BLOG_DIR):
    out = []

    def _wf(name: str) -> str:
        for path, text in (wflows or {}).items():
            if os.path.basename(path) == name:
                return text
        return ""

    pi = script_texts.get("publication_incident.py", "")
    pc = script_texts.get("publication_check.py", "")
    pr_ = script_texts.get("publication_release.py", "")
    rp = script_texts.get("reserve_pool.py", "")
    rc = script_texts.get("reserve_custody.py", "")
    rj = script_texts.get("reserve_janitor.py", "")
    fehlend = [name for name, text in (
        ("publication_incident.py", pi), ("publication_check.py", pc),
        ("publication_release.py", pr_), ("reserve_pool.py", rp),
        ("reserve_custody.py", rc), ("reserve_janitor.py", rj)) if not text]
    if fehlend:
        out.append(("C26", f"{', '.join(fehlend)} nicht lesbar – der "
                           "Tages-Beleg ist nicht prüfbar."))
        return out

    # a) Der Melder ist selbst eine Wache: sein Schließpfad läuft im Selbsttest.
    if "publication_incident.py" not in GUARDS:
        out.append(("C26", "scripts/publication_incident.py steht nicht in "
                           "GUARDS – sein Schließpfad liefe in keinem "
                           "Selbsttest mit."))

    # b) Schließen ausschließlich über die Tages-Entscheidung (fail-closed).
    m = re.search(r"if\s+urteil\s+in\s*\(([^)]*)\)\s*:", pi)
    if not m or "'schliessen'" not in m.group(1) or "'quittung'" not in m.group(1):
        out.append(("C26", "publication_incident.py schließt nicht "
                           "ausschließlich über die Tages-Entscheidung "
                           "(schliessen|quittung) – ein grüner Fremdtag würde "
                           "den Fehltag still schließen (#610)."))
    if "receipt_ok" not in pi:
        out.append(("C26", "publication_incident.py prüft `receipt_ok` nicht – "
                           "ein roter Beleg könnte abschließen."))
    if "Quittung" not in pi or "verbucht, nicht behoben" not in pi:
        out.append(("C26", "publication_incident.py verbucht einen vergangenen "
                           "Fehltag nicht ausdrücklich als Quittung – der "
                           "Abschluss wäre eine Beschönigung statt einer "
                           "Buchung (#610)."))
    if "Gemessener Tag" not in pi or "tag_aus_body" not in pi:
        out.append(("C26", "publication_incident.py führt den gemessenen Tag "
                           "nicht im Issue-Body – die Akte verliert ihren Tag "
                           "(#610)."))

    # c) publication_check: tagesgenauer Beleg UND versionierte Historie.
    if "publication-receipt-" not in pc or "def beleg_schreiben(" not in pc:
        out.append(("C26", "publication_check.py schreibt keinen tagesgenauen "
                           "Beleg (`publication-receipt-<tag>`) – der Beweis "
                           "wird bei jedem Lauf überschrieben (#610)."))
    if "publication-delivery-history" not in pc:
        out.append(("C26", "publication_check.py führt keine versionierte "
                           "Auslieferungs-Historie – ein Fehltag wäre nach "
                           "dem nächsten Lauf nicht mehr nachweisbar (#610)."))
    if "beleg_schreiben(" not in pc.replace("def beleg_schreiben(", ""):
        out.append(("C26", "publication_check.py benutzt `beleg_schreiben` "
                           "nicht – der Tagesbeleg wäre toter Code."))

    # d) Konvergenz der Nachfüllung: nicht aufhören, solange Material da ist.
    if "def refill_until_min(" not in pr_ or pr_.count("refill_until_min(") < 3:
        out.append(("C26", "publication_release.py füllt nicht konvergent nach "
                           "(`refill_until_min` an den Aufrufstellen) – ein "
                           "später Gate-Verwurf beendete den Tag wieder bei "
                           "1/2 (#610)."))
    if ("def sichere_verworfene_nachschuebe(" not in pr_ or
            "sichere_verworfene_nachschuebe(" not in
            pr_.replace("def sichere_verworfene_nachschuebe(", "")):
        out.append(("C26", "publication_release.py holt verworfenen Nachschub "
                           "nicht zurück (`sichere_verworfene_nachschuebe`) – "
                           "Material ginge mit der Zurückstufung verloren "
                           "(#610)."))

    # e) Nachweis-Pflicht beim Rückläufer (Löschen braucht einen Beweis).
    if "def live_zwilling(" not in rp or "def zurueck_in_den_pool(" not in rp:
        out.append(("C26", "reserve_pool.py hat keinen LIVE-Nachweis und "
                           "keinen Rückweg (`live_zwilling` / "
                           "`zurueck_in_den_pool`) – „Rückläufer“ bliebe eine "
                           "Behauptung (#610)."))
    if "ruecklaeufer_ohne_nachweis" not in rc:
        out.append(("C26", "reserve_custody.py meldet `reserve_published` + "
                           "draft ohne LIVE-Nachweis nicht als eigenen Zustand "
                           "– der Janitor würde nicht ausgelieferten Nachschub "
                           "als Rückläufer vernichten (#610)."))
    if "zurueck_in_den_pool(" not in rj:
        out.append(("C26", "reserve_janitor.py holt nachweis-losen Nachschub "
                           "nicht zurück (`zurueck_in_den_pool`) – Löschen "
                           "ohne Beweis (#610)."))

    # f) Der Auslieferungs-Workflow bewahrt den Tagesbeleg und meldet auf
    #    beiden Pfaden (rot = öffnen/aktualisieren, grün = abschließen).
    pd = _wf("publication-delivery.yml")
    if not pd:
        out.append(("C26", "publication-delivery.yml nicht lesbar – die "
                           "Auslieferungs-Beweiskette ist nicht prüfbar."))
    else:
        if "publication-receipt*.json" not in pd:
            out.append(("C26", "publication-delivery.yml lädt den tagesgenauen "
                               "Beleg nicht als Artefakt hoch – die "
                               "Beweiskette endet mit dem Lauf (#610)."))
        if pd.count("publication_incident.py") < 2:
            out.append(("C26", "publication-delivery.yml ruft den Melder nicht "
                               "auf beiden Pfaden (öffnen und abschließen) – "
                               "der Kanal wäre halb verdrahtet."))
    return out


RE_C27_LOGEVENT = re.compile(r"def\s+log_event\s*\(.*?(?=\ndef\s)", re.S)


def c27_ledger_isolation(script_texts, wflows, root=BLOG_DIR):
    """C27: Beweisen ist nicht Fabrizieren.

    Ausloeser (07.10.2026, Nebenbefund zu #610 – Selbstfund beim Siegeln der
    Auslieferungs-Heilung): Drei Unit-Tests schrieben echte Zeilen in
    `data/audit/*.jsonl`, ein versioniertes, von history_guard H6 als
    append-only bewachtes Beweis-Ledger. Die teuerste Zeile war ein
    gate-Entscheid fuer den Fixture-Artikel `2026-09-07-r5-live`, committet am
    03.10.2026: Das Buch behauptete einen am Gate verworfenen Live-Artikel,
    den es nie gab. Vier weitere Zeilen bescheinigten GROQ_API_KEY einen
    Erfolg `via content-engine-v2`, obwohl in CI ausschliesslich
    pinterest-ai.yml und pinterest-token.yml `--record-success` aufrufen – und
    zwar nur fuer PINTEREST_TOKEN_KEY.

    Die Regel ist die Schwester von C15: Dort darf ein Beweislauf nicht heilen,
    was er prueft; hier darf er nicht behaupten, was nie geschah. Geprueft wird
    der Engpass (audit_log), die Sandbox (repo_isolation), die Beobachtung
    (Regressionstest) und die empirische Leitplanke im Qualitaets-Gate.
    """
    out = []

    def _wf(name: str) -> str:
        for path, text in (wflows or {}).items():
            if os.path.basename(path) == name:
                return text
        return ""

    al = script_texts.get("audit_log.py", "")
    ri = script_texts.get("repo_isolation.py", "")
    if not al:
        out.append(("C27", "scripts/audit_log.py nicht lesbar – der Engpass des "
                           "Beweis-Ledgers ist nicht prüfbar."))
        return out

    # a) Der Engpass trägt den Vertrag – in der UMGEBUNG, nicht im Prozess.
    #    Leckstelle 1 entsteht in einem Kindprozess (publish_gate ruft
    #    affiliate_profi_check.py); ein Monkeypatch erreicht das Kind nicht.
    if "FFC_AUDIT_DIR" not in al:
        out.append(("C27", "audit_log.py kennt FFC_AUDIT_DIR nicht: Die Umlenkung "
                           "erreicht Kindprozesse nicht (publish_gate → "
                           "affiliate_profi_check.py) – ein Testlauf schreibt "
                           "weiter echte Zeilen ins Beweis-Ledger."))
    if "FFC_AUDIT_DISABLE" not in al:
        out.append(("C27", "audit_log.py kennt FFC_AUDIT_DISABLE nicht – es gibt "
                           "keinen harten No-Op für Läufe, die überhaupt nichts "
                           "protokollieren dürfen."))
    for funktion in ("audit_verzeichnis", "audit_abgeschaltet"):
        if not re.search(rf"def\s+{funktion}\s*\(", al):
            out.append(("C27", f"audit_log.py stellt `{funktion}()` nicht bereit – "
                               "Schreib- und Lesepfad könnten auseinanderlaufen "
                               "(ein umgelenkter Lauf läse das echte Buch)."))
    m = RE_C27_LOGEVENT.search(al)
    koerper = m.group(0) if m else ""
    if not koerper:
        out.append(("C27", "audit_log.py: `log_event()` nicht auffindbar – der "
                           "einzige Schreibpfad ins Ledger ist nicht prüfbar."))
    else:
        if "audit_abgeschaltet()" not in koerper:
            out.append(("C27", "log_event() prüft die Stummschaltung nicht – "
                               "FFC_AUDIT_DISABLE wäre wirkungslos."))
        if "audit_verzeichnis()" not in koerper:
            out.append(("C27", "log_event() schreibt nicht über audit_verzeichnis() "
                               "– FFC_AUDIT_DIR wäre wirkungslos."))
    # Gegenrichtung (Schein-Sicherheit): Ohne Schalter MUSS das Ledger scharf
    # bleiben. Ein Engpass, der im Betrieb stumm ist, vernichtet Beweise statt
    # sie zu fabrizieren – und wäre der teurere der beiden Fehler.
    if "return ziel or AUDIT_DIR" not in al.replace("  ", " "):
        out.append(("C27", "audit_verzeichnis() fällt nicht auf data/audit zurück – "
                           "im Betrieb würde das Beweis-Ledger still abgeschaltet."))

    # b) Die Sandbox für Testläufe.
    if not ri:
        out.append(("C27", "scripts/repo_isolation.py fehlt – ohne Sandbox müssen "
                           "Tests das Ledger von Hand schützen, und genau das ist "
                           "am 07.10.2026 dreimal nicht passiert."))
    else:
        for baustein in ("ledger_sandbox", "beweis_ledger_unangetastet",
                         "fingerabdruck", "ledger_abweichung"):
            if not re.search(rf"def\s+{baustein}\s*\(", ri):
                out.append(("C27", f"repo_isolation.py stellt `{baustein}()` nicht "
                                   f"bereit – die Sandbox ist unvollständig."))
        if "FFC_AUDIT_DIR" in ri and "AUDIT_DIR_ENV" not in ri:
            out.append(("C27", "repo_isolation.py schreibt den Variablennamen fest, "
                               "statt audit_log.AUDIT_DIR_ENV zu benutzen – eine "
                               "Umbenennung im Engpass bliebe unbemerkt."))

    # c) Beobachtung: Der Vertrag braucht einen Regressionstest.
    regress = _read(os.path.join(root, "scripts", "tests",
                                 "test_audit_ledger_isolation.py"))
    if not regress:
        out.append(("C27", "scripts/tests/test_audit_ledger_isolation.py fehlt – "
                           "der Ledger-Vertrag wäre unbeobachtet und könnte "
                           "stillschweigend verrotten."))
    elif "erbt_sich_in_den_subprozess" not in regress:
        out.append(("C27", "test_audit_ledger_isolation.py prüft die Vererbung in "
                           "den Kindprozess nicht – genau dort entstand die "
                           "erste Leckstelle."))

    # d) Empirische Leitplanke im Qualitäts-Gate: unberührtes Ledger nach dem
    #    Suite-Lauf. Statische Regeln allein genügen nicht (Vorbild C15: „wurde
    #    empirisch erhoben, nicht statisch klassifiziert").
    wf = _wf("publication-reliability-tests.yml")
    if not wf:
        out.append(("C27", "publication-reliability-tests.yml nicht lesbar – die "
                           "empirische Ledger-Leitplanke ist nicht prüfbar."))
    elif "git status --porcelain -- data/audit" not in wf:
        out.append(("C27", "publication-reliability-tests.yml prüft nicht, ob "
                           "data/audit/ nach dem Suite-Lauf unberührt ist – ein "
                           "künftiger Test könnte wieder Beweise fabrizieren, "
                           "ohne dass ein Lauf rot wird."))
    return out


# --- C28: Die Klasse geht dem Kanal vor (WF-7C1F #611, 07.10.2026) --------
# Auslöser: Der öffentliche Nachweis („Publication Delivery“) lief am
# 05./06.10.2026 zweimal rot, weil die QUELLE den gemessenen Montag (05.10.)
# nur mit 1/2 LIVE trug. Der Beleg sagte das selbst: `source: 1`,
# `delivered: 1`, `errors: []` – die Auslieferung war vollständig. Der
# Sammel-Schritt „Missing public delivery is a failed run“ nannte keine
# Ursache, also legte das zentrale Fehler-Alerting das generische
# Wartungs-Issue #611 mit API-Key-/Transient-Runbook an, obwohl der Fachkanal
# `engine-deficit` (#602/#608) für genau diesen Zustand existiert. Es ist
# dieselbe Klasse wie #602 – nur beim zweiten Melder derselben Sache.
#
# Die Regel hält fest: Die Auslieferungs-SLO trägt eine KLASSE (`ok`,
# `quelle_unter`, `quelle_ueber`, `auslieferung`, `unbekannt`), der Workflow
# antwortet der Klasse mit einem eigenen, ehrlichen roten Schritt, und nur das
# Bestandsdefizit ruft den Defizit-Fachkanal – mit Frischebeweis VOR dem roten
# Exit, weil das Alerting nur einen offenen UND frisch belegten Kanal als
# Zuständigkeit akzeptiert.
#
# NACHTRAG 21.12.2026 (WF-7C1F, Lauf 49705649609 vom 16.12.2026) – die zweite
# Hälfte derselben Regel. Die Klasse stand im Beleg, aber nicht im Schritt: Der
# Schritt „AUSLIEFERUNGS-DEFIZIT“ deckte auch `unbekannt` (kein lesbarer Beleg)
# ab. Das Alerting liest nur den Schrittnamen, konnte also keinen Besitzer
# ableiten und gab den allgemeinen Rat („API-Key abgelaufen?“) – obwohl der Lauf
# Deploy/CDN bzw. den Beleg selbst benannt hatte. Und weil ein stummgeschalteter
# Kanal nicht mehr schreibt, stand die Meldung vom 19.11. bis 21.12.2026 offen:
# Ohne Schließpfad ist ein Melder ein Dauerläufer.
# Seitdem gilt (und wird hier geprüft):
#   * getrennte rote Schritte je Klasse (`auslieferung` ≠ `unbekannt`),
#   * ein eigener Rat je Klasse im Fehler-Alerting
#     (`auslieferung-defizit`, `beleg-fehlt`, `kadenz-ueberschuss`,
#     `tagesdefizit`) – Wahl UND Rat, nicht nur eins von beiden,
#   * ein Schließpfad: Gehört der Zustand nachweisbar einem Fachkanal (offen
#     und für den Lauf frisch belegt), wird die generische Meldung übergeben
#     und geschlossen (`uebergabeAnFachkanal`).
def c28_klassen_routing(script_texts, wflows, root=BLOG_DIR):
    out = []

    def _wf(name: str) -> str:
        for path, text in (wflows or {}).items():
            if os.path.basename(path) == name:
                return text
        return ""

    def _schritte(text: str):
        """(Name, Block) je benanntem Workflow-Schritt – grob, aber stabil."""
        bloecke, name, block = [], None, []
        for zeile in text.splitlines():
            if zeile.lstrip().startswith("- name:"):
                if name:
                    bloecke.append((name, "\n".join(block)))
                name = zeile.split("- name:", 1)[1].strip()
                block = [zeile]
            elif name is not None:
                block.append(zeile)
        if name:
            bloecke.append((name, "\n".join(block)))
        return bloecke

    pc = script_texts.get("publication_check.py", "")
    pd = _wf("publication-delivery.yml")
    af = _wf("alert-on-failure.yml")
    if not pc or not pd:
        out.append(("C28", "publication_check.py / publication-delivery.yml nicht "
                           "lesbar – die Klasse des Auslieferungs-Nachweises ist "
                           "nicht prüfbar."))
        return out

    # a) Die Klasse selbst: vollständig, rein, `ok` zuerst, im Beleg und in der
    #    Historie – sonst endet der Lauf wieder in einem Sammel-Boolean.
    for konst in ("KLASSE_QUELLE_UNTER", "KLASSE_QUELLE_UEBER",
                  "KLASSE_AUSLIEFERUNG", "KLASSE_UNBEKANNT"):
        if konst not in pc:
            out.append(("C28", f"publication_check.py kennt `{konst}` nicht – "
                               "die Klasse des Belegs ist unvollständig (#611)."))
    if not re.search(r"def\s+klasse\s*\(\s*result\s*\)", pc):
        out.append(("C28", "publication_check.py hat keine reine `klasse(result)` "
                           "– ohne sie endet der Lauf wieder in einem "
                           "Sammel-Boolean (#611)."))
    if "result.get('ok')" not in pc:
        out.append(("C28", "publication_check.py prüft `ok` nicht ZUERST – ein "
                           "bestätigter Tag trüge dann eine Defizitklasse."))
    if "result['klasse'] = klasse(result)" not in pc:
        out.append(("C28", "publication_check.py schreibt die Klasse nicht in den "
                           "Beleg (`check()` → `result['klasse']`) – der Workflow "
                           "hätte nichts zu lesen (#611)."))
    if "klasse_aus_beleg" not in pc:
        out.append(("C28", "publication_check.py hat keinen Lesepfad "
                           "`klasse_aus_beleg` – ein fehlender Beleg bliebe "
                           "unbemerkt statt fail-closed laut."))
    if "'klasse':" not in pc:
        out.append(("C28", "publication_check.py schreibt die Klasse nicht in die "
                           "versionierte Historie – ein roter Tag wäre später "
                           "keinem Besitzer zuzuordnen."))

    # b) Der Workflow antwortet der Klasse – kein Sammel-Boolean, kein stiller
    #    unbekannter Beleg.
    if "Missing public delivery is a failed run" in pd:
        out.append(("C28", "publication-delivery.yml endet wieder im Sammel-"
                           "Schritt „Missing public delivery is a failed run“ – "
                           "genau so entstand #611 (Ursache unbenannt)."))
    if "publication_check.py --klasse" not in pd:
        out.append(("C28", "publication-delivery.yml liest die Klasse nicht "
                           "(`publication_check.py --klasse`) – der rote Schritt "
                           "kann den Besitzer nicht nennen (#611)."))
    if "unbekannt" not in pd:
        out.append(("C28", "publication-delivery.yml kennt den unbekannten Beleg "
                           "nicht – ein fehlender Nachweis bliebe still statt "
                           "fail-closed laut."))

    # c) Jede Klasse hat ihren eigenen, ehrlichen roten Schritt – und nur das
    #    Bestandsdefizit ruft den Defizit-Fachkanal (Schrittname = Zuordnung).
    bloecke = _schritte(pd)
    fach = [(n, b) for n, b in bloecke
            if "TAGESDEFIZIT" in n and "engine-deficit" in n]
    if not fach:
        out.append(("C28", "publication-delivery.yml hat keinen Schritt, den das "
                           "zentrale Fehler-Alerting dem Fachkanal zuordnet – die "
                           "Kennwörter „TAGESDEFIZIT“ + „engine-deficit“ im "
                           "Schrittnamen fehlen (#602-Regel)."))
    else:
        name, block = fach[0]
        if "engine_issue.py --deficit" not in block:
            out.append(("C28", f"der Schritt „{name}“ belegt den Fachkanal nicht "
                               "(`engine_issue.py --deficit`) – ohne Frischebeweis "
                               "meldet das Alerting fail-open generisch."))
        elif block.find("engine_issue.py --deficit") > block.find("exit 1"):
            out.append(("C28", f"der Schritt „{name}“ belegt den Fachkanal erst "
                               "NACH dem roten Exit – der Frischebeweis käme zu "
                               "spät (#602)."))
        if "exit 1" not in block:
            out.append(("C28", f"der Schritt „{name}“ endet nicht rot – ein "
                               "Bestandsdefizit darf nicht als grün durchgehen."))
        if "quelle_unter" not in block:
            out.append(("C28", f"der Fachkanal-Schritt „{name}“ gilt nicht "
                               "ausschließlich dem Bestandsdefizit "
                               "(`quelle_unter`)."))
    for klasse in ("quelle_unter", "quelle_ueber", "auslieferung"):
        if klasse not in pd:
            out.append(("C28", f"publication-delivery.yml antwortet der Klasse "
                               f"`{klasse}` nicht – der rote Lauf nennt die "
                               "Ursache nicht (#611)."))
    weitere = [n for n, b in bloecke if "TAGESDEFIZIT" in n
               and "engine-deficit" in n and "exit 1" in b
               and n != (fach[0][0] if fach else "")]
    if weitere:
        out.append(("C28", "weitere rote Schritte tragen die Fachkanal-Kennwörter "
                           f"({', '.join(weitere)}) – die Stummschaltung wäre "
                           "nicht mehr klasse-scharf."))

    # d) Die Zuordnung ist beidseitig eingefroren: Das Alerting sucht genau
    #    diese Kennwörter in den fehlgeschlagenen Schrittnamen.
    if af:
        if "'TAGESDEFIZIT'" not in af or "'engine-deficit'" not in af:
            out.append(("C28", "alert-on-failure.yml hat die Fachkanal-Regel "
                               "(„TAGESDEFIZIT“ + „engine-deficit“ in den "
                               "fehlgeschlagenen Schrittnamen) verloren – die "
                               "Stummschaltung des generischen Issues greift "
                               "nicht mehr."))
        if '"Publication Delivery (öffentlicher Nachweis)"' not in af:
            out.append(("C28", "alert-on-failure.yml beobachtet „Publication "
                               "Delivery (öffentlicher Nachweis)“ nicht mehr – "
                               "ein roter Nachweis bliebe unbemerkt."))

    # e) DER BELEG IST KEINE AUSLIEFERUNG (WF-7C1F, 21.12.2026)
    #    Am 16.12.2026 (Lauf 49705649609) deckte der Schritt
    #    „AUSLIEFERUNGS-DEFIZIT“ auch `unbekannt` (kein lesbarer Beleg) ab. Das
    #    zentrale Fehler-Alerting sah einen Sammelschritt und riet zu
    #    API-Schlüsseln, GitHub-Ausfall und Neustart – obwohl der Lauf
    #    Deploy/CDN bzw. den Beleg selbst als Ursache benannt hatte. Dieselbe
    #    Meldung (WF-7C1F) stand vom 19.11. bis 21.12.2026 offen, weil ein
    #    stummgeschalteter Kanal keinen Schließpfad besaß.
    #    Die Regel hält beide Hälften der Heilung fest: getrennte Schritte
    #    (Zuordnung) und ein Rat je Klasse samt Übergabe an den Fachkanal
    #    (Schließpfad).
    beleg_schritte = [(n, b) for n, b in bloecke if "BELEG FEHLT" in n]
    if not beleg_schritte:
        out.append(("C28", "publication-delivery.yml hat keinen eigenen Schritt "
                           "für den fehlenden Beleg (`unbekannt`) – der Befund "
                           "vom 16.12.2026 kehrt zurück: ein Sammelschritt, aus "
                           "dem das Alerting keinen Besitzer ableiten kann."))
    else:
        beleg_name, beleg_block = beleg_schritte[0]
        if "unbekannt" not in beleg_block:
            out.append(("C28", f"der Schritt „{beleg_name}“ gilt nicht der "
                               "Klasse `unbekannt` – ein fehlender Beleg bliebe "
                               "ohne eigenen Besitzer."))
        if "exit 1" not in beleg_block:
            out.append(("C28", f"der Schritt „{beleg_name}“ endet nicht rot – "
                               "ein fehlender Beleg ginge still durch."))
        if "TAGESDEFIZIT" in beleg_name or "engine-deficit" in beleg_name:
            out.append(("C28", f"der Beleg-Schritt „{beleg_name}“ trägt die "
                               "Fachkanal-Kennwörter – die Stummschaltung wäre "
                               "nicht mehr klasse-scharf (#602)."))
    for name, block in [(n, b) for n, b in bloecke
                        if "AUSLIEFERUNGS-DEFIZIT" in n]:
        if "unbekannt" in block:
            out.append(("C28", f"der Schritt „{name}“ vermischt Auslieferung "
                               "und fehlenden Beleg (`unbekannt`) – genau diese "
                               "Vermischung gab dem Alerting am 16.12.2026 "
                               "keinen Besitzer."))

    # f) JEDE KLASSE HAT EINEN RAT – UND EINEN SCHLIESSWEG (WF-7C1F)
    if af:
        for klasse in ("auslieferung-defizit", "beleg-fehlt",
                       "kadenz-ueberschuss", "tagesdefizit"):
            # Beides muss stehen: die WAHL der Klasse (Schrittname → Klasse)
            # und der RAT zu ihr. Nur einer von beiden wäre Papier – ein
            # gewählter Name ohne Rat antwortet generisch, ein Rat ohne Wahl
            # ist unerreichbar (Rückfall #611).
            gewaehlt = re.search(rf"\?\s*'{re.escape(klasse)}'", af)
            geraten = f"runbookKlasse === '{klasse}'" in af
            if not (gewaehlt and geraten):
                fehlt = "Wahl" if not gewaehlt else "Rat"
                out.append(("C28", f"alert-on-failure.yml hat für die Klasse "
                                   f"„{klasse}“ keine {fehlt} – der rote Lauf "
                                   "nennt seine Klasse, die Meldung antwortet "
                                   "generisch (Rückfall #611)."))
        for marker in ("AUSLIEFERUNGS-DEFIZIT", "BELEG FEHLT",
                       "KADENZ-ÜBERSCHUSS"):
            if f"'{marker}'" not in af:
                out.append(("C28", f"alert-on-failure.yml liest den Schritt "
                                   f"„{marker}“ nicht – die Klasse bliebe "
                                   "unroutbar."))
        if "uebergabeAnFachkanal" not in af:
            out.append(("C28", "alert-on-failure.yml übergibt eine stumm-"
                               "geschaltete Meldung nicht an ihren Fachkanal – "
                               "WF-7C1F stand deshalb vom 19.11. bis 21.12.2026 "
                               "offen (ein Melder ohne Schließpfad)."))
        if "publication-delivery-slo" not in af:
            out.append(("C28", "alert-on-failure.yml kennt den P1-Kanal "
                               "(`<!-- publication-delivery-slo -->`) nicht – das "
                               "Auslieferungsdefizit hätte keinen Besitzer."))
    return out


# --- C29: Der Schreiber prüft, was über ihn entscheidet (WF-D4E0 #612, 07.10.2026)
# Auslöser: Die Content-Reserve lief N acht für Nacht rot, weil der Vorrat
# unter dem Ziel stand (`ready 2/6`, #612). Die Wurzel lag nicht in der
# Zertifizierung – die hat korrekt abgelehnt – sondern in der GEBURT: Das
# „Profi-Gate“ (`generate_drafts.profi_quality_ok`) prüfte Länge, Module,
# Keywords und Struktur, aber NICHT die Lesbarkeit, obwohl Flesch ≥ 60 seit
# #585 ein hartes Publish-Kriterium ist. Kandidaten wurden mit Flesch 53–60
# geboren, fielen geschlossen durch die Zertifizierung und banden danach
# Heiler-/KI-Zeit; blieb die Heilung aus, nahm die Quarantäne den Kandidaten
# aus dem Pool (#513, #609, #612).
#
# Die zweite Hälfte desselben Befunds: Der Retry war blind. `try_generate`
# sammelte die Ablehnungsgründe, gab sie aber nie an den nächsten Versuch
# weiter – dreimal derselbe Fehler mit dreimal derselben Wahrscheinlichkeit.
#
# Die dritte: Der Trend-Beweis war strukturell blind. `reserve_gate` schrieb
# die Chronik-Zeile NACH dem einzigen Commit-Schritt des Laufs; jeder rote
# Lauf verlor sie wieder. Der letzte CI-Eintrag stammte vom 02.10., alle
# späteren Zeilen waren lokale Reparaturläufe – genau die Nächte fehlten, die
# man später erklären will.
#
# Diese Regel hält die drei Lektionen fest und prüft sie am echten Baum:
#   * `profi_quality_ok` misst die Lesbarkeit über die IMPORTIERTE SSOT
#     (`readability_check.NEW_FLESCH_MIN`) – keine zweite Zahl (#585),
#   * `generate_article_text` kennt Korrektur-Hinweise, und `try_generate`
#     gibt die Befunde des Vorversuchs weiter (Retry mit Gedächtnis),
#   * die Chronik wird VOR dem Sicherungs-Commit geschrieben und ist je Lauf
#     idempotent,
#   * der Politur-Ruinen-Heiler (#612) hält die harte R11/R13/R14-Familie in
#     der Reserve-Kette heilbar und beweist seine Wirkung JETZT (Exit 0).
RE_C29_QUALITY_FN = re.compile(r"def\s+profi_quality_ok\s*\(.*?(?=\ndef\s)", re.S)


def c29_geburts_tor(script_texts, wflows, root=BLOG_DIR, python_bin=None):
    out = []
    gd = script_texts.get("generate_drafts.py", "")
    eg = script_texts.get("engine_generate.py", "")
    rg = script_texts.get("reserve_gate.py", "")
    heiler = script_texts.get("politur_ruine_heiler.py", "")
    kette = script_texts.get("reserve_finisher.py", "")
    deckung = script_texts.get("reserve_healer_coverage.py", "")
    if not gd or not eg or not rg:
        out.append(("C29", "generate_drafts.py / engine_generate.py / "
                           "reserve_gate.py nicht lesbar – das Geburts-Tor ist "
                           "nicht prüfbar (fail-closed)."))
        return out

    # a) Die Geburt misst die Regel, die über die Veröffentlichung entscheidet.
    if "lesbarkeits_befund" not in gd:
        out.append(("C29", "generate_drafts.py misst die Lesbarkeit nicht am "
                           "Geburts-Gate – Kandidaten entstehen wieder unter der "
                           "Publish-Schwelle und die Zertifizierung lehnt sie "
                           "geschlossen ab (#612)."))
    else:
        koerper = RE_C29_QUALITY_FN.search(gd)
        if not koerper or "lesbarkeits_befund(body)" not in koerper.group(0):
            out.append(("C29", "`profi_quality_ok` ruft die Lesbarkeits-Messung "
                               "nicht auf – eine Funktion ohne Aufruf ist "
                               "Papier (#612)."))
    if "NEW_FLESCH_MIN" not in gd:
        out.append(("C29", "generate_drafts.py liest die Schwelle nicht aus der "
                           "SSOT `readability_check.NEW_FLESCH_MIN` (#585)."))
    if re.search(r"NEW_FLESCH_MIN\s*=\s*[0-9]", gd):
        out.append(("C29", "generate_drafts.py definiert die Flesch-Schwelle "
                           "selbst – zweite Wahrheit (#585)."))

    # b) Der Retry hat ein Gedächtnis.
    if "KORREKTUR-AUFTRAG" not in gd or "hinweise" not in gd:
        out.append(("C29", "`generate_article_text` kennt keinen "
                           "Korrektur-Auftrag – der nächste Versuch würfelt "
                           "denselben Fehler blind neu (#612)."))
    if "hinweise=" not in eg:
        out.append(("C29", "`engine_generate.try_generate` gibt die Befunde des "
                           "Vorversuchs nicht an den Schreiber weiter (#612)."))

    # c) Die Chronik gehört VOR den Sicherungs-Commit.
    if "--chronik" not in rg or "chronik_schreiben(" not in rg:
        out.append(("C29", "reserve_gate.py kennt den Chronik-Modus nicht – der "
                           "Trend-Beweis ginge wieder verloren (#612)."))
    yml = wflows.get(os.path.join(root, ".github", "workflows",
                                  "content-reserve.yml"), "")
    if not yml:
        out.append(("C29", "content-reserve.yml nicht lesbar – die "
                           "Chronik-Reihenfolge ist nicht prüfbar."))
    else:
        if "reserve_gate.py --chronik" not in yml:
            out.append(("C29", "content-reserve.yml schreibt die Reserve-Chronik "
                               "nicht VOR dem Commit – rote Läufe verlören ihre "
                               "Zeile (der letzte CI-Eintrag stammte vom "
                               "02.10., #612)."))
        else:
            pos_chronik = yml.find("reserve_gate.py --chronik")
            pos_commit = yml.find("Entwürfe, Zertifikate und Reporte sichern")
            if pos_commit != -1 and pos_chronik > pos_commit:
                out.append(("C29", "die Chronik steht in content-reserve.yml NACH "
                                   "dem Sicherungs-Commit – genau die Reihenfolge, "
                                   "die den Trend-Beweis rot machte (#612)."))

    # d) Der Ruinen-Heiler: in der Kette, in der Deckung, Wirkung JETZT.
    if not heiler:
        out.append(("C29", "scripts/politur_ruine_heiler.py fehlt – R11/R13/R14 "
                           "wären wieder ein harter Blocker ohne Heiler (#612)."))
    else:
        if '("politur_ruine_heiler.py"' not in kette:
            out.append(("C29", "reserve_finisher.HEALER_CHAIN fährt den "
                               "Politur-Ruinen-Heiler nicht – ein fertiger "
                               "Kandidat bliebe an einem „SATZ: “-Rest hängen "
                               "(#612)."))
        if "politur_ruine_heiler.py" not in deckung:
            out.append(("C29", "reserve_healer_coverage.py nennt den "
                               "Politur-Ruinen-Heiler nicht – die Familie gälte "
                               "wieder als gedeckt, ohne dass jemand sie heilt."))
        bin_ = python_bin or sys.executable or "python3"
        try:
            lauf = subprocess.run(
                [bin_, os.path.join(root, "scripts", "politur_ruine_heiler.py"),
                 "--wirkungsprobe"], cwd=root, capture_output=True, text=True,
                timeout=180)
        except (OSError, subprocess.TimeoutExpired) as exc:
            out.append(("C29", f"Wirkungsprobe des Ruinen-Heilers nicht "
                               f"ausführbar ({exc.__class__.__name__}) – "
                               f"fail-closed."))
            return out
        if lauf.returncode != 0:
            zeilen = ((lauf.stdout or "") + (lauf.stderr or "")).strip().splitlines()
            out.append(("C29", "Wirkungsprobe des Ruinen-Heilers ROT: "
                               + (zeilen[-1][:160] if zeilen
                                  else f"Exit {lauf.returncode}")))
    return out


# --- C30: Eine Seite hat genau eine H1 (WF-A11Y #623, 07.10.2026) -----------
#
# DER BEFUND: Am 07.10.2026 meldete das wöchentliche Audit auf /presse/ und
# /studien/ je ZWEI H1. Ursache: Beide Markdown-Dokumente trugen im
# FLIESSTEXT eine eigene `# …`-Zeile, obwohl jedes Layout die H1 bereits
# aus dem Titel setzt. Für Screenreader, Inhaltsverzeichnisse und
# KI-Antworten kippt damit die Gliederung (WCAG 1.3.1 / 2.4.6).
#
# DER EIGENTLICHE SCHADEN war größer als die Meldung und lag in zwei
# Blindstellen, die dieser Vertrag schließt:
#   1. STICHPROBE: Das Audit prüfte 20 von 107 gebauten Seiten. Die dritte
#      Doppel-H1 (/studien/fixkosten-index-2026-q4/) stand im selben Build
#      und blieb unsichtbar. Wer ein Fünftel misst, würfelt.
#   2. TOTER ZWEIG: Die Einzelansicht lag ZWEIMAL im Repo
#      (_default/single.html und single.html), gepflegt „deckungsgleich“,
#      mit dem Vermerk „layouts/single.html gewinnt die Template-Auflösung“.
#      Ein Baustein-Marker im gebauten HTML bewies das Gegenteil: Hugo
#      löst `_default/single.html` ZUERST auf. Die Kopie war der Zweig, der
#      ins Leere lief – jede künftige Heilung dort wäre versandet.
#
# Was der Vertrag verlangt: EIN Baustein trägt die H1 und ehrt `heading:`
# (eine eigene Schirmzeile, ohne dass der Fließtext eine zweite H1
# liefert). Die Wache prüft Quelle UND Build – und das Audit prüft ALLE
# Seiten, keine Stichprobe. Geheilt wird nie automatisch: Eine H1 zu
# löschen hieße, einen redaktionellen Satz zu vernichten.
#
# STUFE 2 (08.10.2026, „verifizieren & nachhärten“): Die Nachprüfung fand
# drei Ränder, die Stufe 1 nicht sah – und einen echten, LIVE Befund:
#   A) MARKDOWN-WAHRHEIT: Eine reine `#`-Suche übersah eingerückte ATX-H1
#      (bis drei Leerzeichen), Setext-H1 (`=====`) und rohes `<h1 …>`
#      (hugo.toml: `unsafe = true`). Alle drei rendert Goldmark als H1 –
#      die Quellprüfung wäre still geblieben, der Build hätte es getragen.
#   B) DIE AUSNAHME, DIE EINEN BEFUND VERDECKTE: `page/N/` war pauschal als
#      „Blätter-Redirect ohne Inhalt“ ausgenommen. Mit
#      `[pagination] disableAliases = true` (29.09.2026) gibt es diese
#      Redirects nicht mehr: /page/2/ … /page/5/ sind echte, verlinkte
#      Seiten – und trugen GAR KEINE H1. Der Befund war für die Wache
#      unsichtbar, weil die Ausnahme ihn deckte.
#   C) LAYOUT-INVENTAR: S2 kannte vier Dateien. Neun Dateien rendern H1.
#      Jetzt gilt ein fail-closed Inventar (H1_QUELLEN + SEITENARTEN) plus
#      Parität der eigenen Einzelansichten (pillar/, werkzeuge/).
# Der Vertrag prüft deshalb zusätzlich: Inventar und Seitenarten-Tabelle
# existieren und passen zusammen, der Startseiten-Blätterkopf hängt an
# seinem Marker, die Einzelansichten mit eigener Vorlage ehren `heading:`,
# und die Ausnahmen decken KEINE Blätterseite mehr (Wirkungsprobe – eine
# Textsuche wäre hier unzuverlässig, weil die Datei die alte Ausnahme
# dokumentiert).
RE_C30_H1 = re.compile(r"<h1(?=[\s>])")


def c30_eine_h1(script_texts, wflows, root=BLOG_DIR, python_bin=None):
    out = []
    wache = script_texts.get("h1_wache.py", "")
    audit = script_texts.get("a11y_audit.py", "")
    baustein = _read(os.path.join(root, "layouts", "_partials",
                                  "artikel_einzeln.html"))
    single_default = _read(os.path.join(root, "layouts", "_default", "single.html"))
    single_wurzel = _read(os.path.join(root, "layouts", "single.html"))
    liste = _read(os.path.join(root, "layouts", "_default", "list.html"))
    deploy = ""
    e2e = ""
    for pfad, text in (wflows or {}).items():
        name = os.path.basename(str(pfad))
        if name == "deploy.yml":
            deploy = text
        elif name == "e2e.yml":
            e2e = text
    paket = _read(os.path.join(root, "package.json"))
    tests = os.path.join(root, "scripts", "tests", "test_h1_wache.py")
    a11y_tests = os.path.join(root, "scripts", "tests", "test_a11y_audit.py")

    if not wache:
        out.append(("C30", "scripts/h1_wache.py fehlt – ohne Wache ist „genau "
                           "eine H1 pro Seite“ eine Behauptung, kein Zustand "
                           "(#623, fail-closed)."))
    else:
        # a) Quelle UND Build: nur eine Seite der Wahrheit zu prüfen, ist
        #    genau die Halbheit, die #623 teuer machte. Geprüft wird nicht
        #    die ERWÄHNUNG der Flagge (eine Doku-Zeile genügt sonst als
        #    Alibi), sondern Registrierung UND Auswertung – eine Flagge,
        #    die niemand liest, ist Papier.
        for flagge, feld, sinn in (("--source-only", "args.source_only",
                                    "Quellprüfung ohne Build"),
                                   ("--public", "args.public",
                                    "Prüfung der gebauten Seiten"),
                                   ("--selftest", "args.selftest",
                                    "Sabotageproben der Wache")):
            if f'"{flagge}"' not in wache or feld not in wache:
                out.append(("C30", f"scripts/h1_wache.py registriert `{flagge}` "
                                   f"nicht oder wertet sie nicht aus ({sinn}) – "
                                   f"eine Wache ohne diesen Pfad lässt die "
                                   f"Hälfte des Befunds wieder durch (#623)."))
        if "archetypes" not in wache:
            out.append(("C30", "scripts/h1_wache.py prüft die Archetypen nicht – "
                               "eine H1 in einer Vorlage vererbt sich an jeden "
                               "neuen Artikel (#623)."))
        if "class _H1TextParser(HTMLParser)" not in wache:
            out.append(("C30", "scripts/h1_wache.py verwendet keinen HTML-aware Parser – "
                               "Skriptstrings, Kommentare oder Entities könnten den "
                               "H1-Befund verfälschen."))
        if "--fix" in wache:
            out.append(("C30", "scripts/h1_wache.py bietet ein `--fix` an: Eine H1 "
                               "automatisch zu löschen vernichtet einen "
                               "redaktionellen Satz. Die Wache meldet den "
                               "Handgriff, sie führt ihn nicht aus (#623)."))
        # a2) Die Ausnahmen-Registry selbst: Sie darf keine Blätterseite
        #     decken. Geprüft wird der Registry-Block (b2 misst zusätzlich das
        #     Verhalten) – die Prosa daneben ist ausdrücklich erlaubt, denn
        #     sie erklärt die alte, falsche Ausnahme.
        block = re.search(r"AUSNAHMEN_H1[^\n=]*=\s*\((?P<body>.*?)\n\)", wache, re.S)
        if block is None:
            out.append(("C30", "scripts/h1_wache.py: AUSNAHMEN_H1 ist nicht als "
                               "begründete Registry erkennbar (fail-closed)."))
        elif re.search(r"page/", block.group("body")):
            out.append(("C30", "Die Ausnahmen der H1-Wache decken wieder "
                               "Blätterseiten (page/N/) – genau diese "
                               "Pauschalausnahme verdeckte, dass /page/2/ … "
                               "gar keine H1 trugen (#623, Stufe 2)."))
        # a3) Stufe 2: die Markdown-Wahrheit, das Inventar und der
        #     Startseiten-Blätterkopf sind Eigenschaften der Wache selbst.
        for marke, sinn in (
                ("SETEXT_UNTERSTRICH", "Setext-H1 (`Text` + `=====`)"),
                ("markdown_roh_html_h1", "rohes `<h1 …>` im Markdown (`unsafe = true`)"),
                ("H1_QUELLEN", "Inventar aller H1-Quellen im Layout-Baum"),
                ("SEITENARTEN", "Seitenarten-Tabelle (keine Seite ohne H1-Quelle)"),
                ("H1_BLAETTERKOPF", "Startseiten-Blätterkopf (/page/N/ braucht eine H1)"),
        ):
            if marke not in wache:
                out.append(("C30", f"Der H1-Wache fehlt {sinn} ({marke}) – Stufe 1 "
                                   f"war an genau diesem Rand blind; ohne die "
                                   f"Prüfung entsteht der Befund wieder unsichtbar "
                                   f"(#623, 08.10.2026)."))
        # b) Wirkungsprobe: der Selbsttest der Wache muss JETZT grün sein.
        bin_ = python_bin or sys.executable or "python3"
        try:
            lauf = subprocess.run(
                [bin_, os.path.join(root, "scripts", "h1_wache.py"), "--selftest"],
                cwd=root, capture_output=True, text=True, timeout=180)
        except (OSError, subprocess.TimeoutExpired) as exc:
            out.append(("C30", f"Wirkungsprobe der H1-Wache nicht ausführbar "
                               f"({exc.__class__.__name__}) – fail-closed."))
        else:
            if lauf.returncode != 0:
                zeilen = ((lauf.stdout or "") + (lauf.stderr or "")).strip().splitlines()
                out.append(("C30", "Wirkungsprobe der H1-Wache ROT: "
                            + (zeilen[-1][:160] if zeilen
                               else f"Exit {lauf.returncode}")))
        # b2) Wirkungsprobe der Ausnahmen (Stufe 2): Eine Blätterseite darf
        #     NICHT ausgenommen sein – genau diese Pauschalausnahme verdeckte,
        #     dass /page/2/ … gar keine H1 trugen. Textsuche wäre hier
        #     unzuverlässig, weil die Wache die alte Ausnahme dokumentiert;
        #     gemessen wird deshalb das Verhalten.
        probe = (
            "import sys;sys.path.insert(0,'scripts');import h1_wache as w;"
            "print('|'.join([w.ausnahme_grund('page/2/index.html'),"
            "w.ausnahme_grund('posts/page/3/index.html'),"
            "w.ausnahme_grund('google123.html'),"
            "w.ausnahme_grund('pinterest-oauth/index.html')]))")
        try:
            mess = subprocess.run([bin_, "-c", probe], cwd=root,
                                  capture_output=True, text=True, timeout=60)
        except (OSError, subprocess.TimeoutExpired) as exc:
            out.append(("C30", f"Ausnahmen der H1-Wache nicht messbar "
                               f"({exc.__class__.__name__}) – fail-closed."))
        else:
            felder = (mess.stdout or "").strip().split("|")
            if len(felder) < 4 or mess.returncode != 0:
                out.append(("C30", "Ausnahmen der H1-Wache nicht messbar "
                                   "(Probe ohne Ergebnis) – fail-closed."))
            else:
                if felder[0] or felder[1]:
                    out.append(("C30", "Die H1-Wache nimmt Blätterseiten "
                                       "(page/N/) wieder pauschal aus – diese "
                                       "Ausnahme verdeckte bis 08.10.2026, dass "
                                       "/page/2/ … gar keine H1 trugen (#623)."))
                if not felder[2] or not felder[3]:
                    out.append(("C30", "Die begründeten Ausnahmen "
                                       "(Verifikationsdateien, Pinterest-Redirect) "
                                       "fehlen – das Gate würde Dateien prüfen, "
                                       "die nie ein Layout sehen."))

    # c) EIN Baustein, EINE H1 – und beide Zweige zeigen auf ihn.
    if not baustein.strip():
        out.append(("C30", "layouts/_partials/artikel_einzeln.html fehlt – damit "
                           "liegt die Einzelansicht wieder in zwei Kopien, von "
                           "denen eine nie rendert (toter Zweig, #623)."))
    else:
        if len(RE_C30_H1.findall(baustein)) != 1:
            out.append(("C30", "layouts/_partials/artikel_einzeln.html rendert nicht "
                               "genau eine H1 – jede weitere ist eine Doppel-H1 "
                               "(#623)."))
        if ".Params.heading" not in baustein:
            out.append(("C30", "layouts/_partials/artikel_einzeln.html ehrt "
                               "`.Params.heading` nicht – eine eigene Schirmzeile "
                               "ließe sich nur über eine `# …`-Zeile im Fließtext "
                               "setzen, also über die zweite H1 aus #623."))
    for name, text in (("_default/single.html", single_default),
                       ("single.html", single_wurzel)):
        if not text.strip():
            out.append(("C30", f"layouts/{name} ist leer – die Einzelansicht würde "
                               "nicht rendern."))
        elif 'partial "artikel_einzeln.html"' not in text:
            out.append(("C30", f"layouts/{name} bindet den gemeinsamen Baustein "
                               "nicht ein – eine zweite Kopie der Einzelansicht "
                               "wäre wieder ein Zweig, der ins Leere läuft "
                               "(#623)."))
    if ".Params.heading" not in liste:
        out.append(("C30", "layouts/_default/list.html ehrt `.Params.heading` nicht "
                           "– Abschnittsseiten bräuchten für eine Schirmzeile "
                           "wieder eine H1 im Fließtext (#623)."))
    # c2) Parität der Einzelansichten mit eigener Vorlage (Stufe 2): Auch
    #     Themenwelt- und Werkzeug-Seiten rendern ihre H1 selbst. Ohne
    #     `heading:`-Ehrung wäre die dokumentierte Heilung dort wirkungslos.
    for rel in ("pillar/single.html", "werkzeuge/single.html"):
        text = _read(os.path.join(root, "layouts", rel))
        if not text.strip():
            out.append(("C30", f"layouts/{rel} ist leer – die Einzelansicht "
                               "würde nicht rendern."))
        elif ".Params.heading" not in text:
            out.append(("C30", f"layouts/{rel} ehrt `.Params.heading` nicht – "
                               "die dokumentierte Schirmzeile wäre auf dieser "
                               "Seite wirkungslos, und die nächste eigene "
                               "Überschrift landete wieder als zweite H1 im "
                               "Fließtext (#623)."))
    # c3) Startseiten-Blätterkopf: /page/N/ ab Seite 2 ist eine echte Seite
    #     und braucht eine H1. Der Marker bindet die Prüfung an den Zweig.
    if "H1-BLÄTTERKOPF" not in liste:
        out.append(("C30", "layouts/_default/list.html trägt den Marker "
                           "„H1-BLÄTTERKOPF“ nicht – die Startseiten-Blätter "
                           "/page/2/ … stehen dann wieder ohne jede H1 da "
                           "(Befund vom 08.10.2026, #623)."))

    # d) Das Audit darf keine Stichprobe mehr sein: 20 von 107 Seiten sahen
    #    die dritte Doppel-H1 nicht.
    if not audit:
        out.append(("C30", "scripts/a11y_audit.py nicht lesbar – ohne das Audit ist "
                           "die H1-Regel nur zur Hälfte belegt (#623)."))
    else:
        if re.search(r"\[\s*20\s*\]|STICHPROBE\s*=|files\[:\s*\d+\s*\]", audit):
            out.append(("C30", "scripts/a11y_audit.py prüft wieder nur eine "
                               "STICHPROBE – genau die Blindstelle, die die dritte "
                               "Doppel-H1 am 07.10.2026 verdeckt hat (#623)."))
        if ("from h1_wache import AUSNAHMEN_SEITE" not in audit
                or "h1_der_seite" not in audit or "h1_ist_gefuellt" not in audit):
            out.append(("C30", "scripts/a11y_audit.py bezieht Ausnahme-Registry und "
                               "HTML-aware H1-Erkennung nicht direkt aus der H1-Wache – "
                               "zwei Wahrheiten könnten auseinanderlaufen."))
        if ("AUSNAHMEN = (" in audit or "SKIP_PATTERNS" in audit
                or 'if "assets" in root' in audit):
            out.append(("C30", "scripts/a11y_audit.py enthält wieder eine lokale "
                               "Ersatz-Ausnahmeliste oder einen undokumentierten "
                               "Datei-/Verzeichnisfilter; das Audit muss fail-closed "
                               "und vollständig bleiben."))
        if ("_require_h1_contract" not in audit or "public/ fehlt" not in audit
                or "return 2" not in audit):
            out.append(("C30", "scripts/a11y_audit.py meldet eine fehlende H1-Wache "
                               "oder einen fehlenden Build nicht fail-closed."))

    # e) Verdrahtung: geprüft wird erst, wenn der Deploy es verlangt.
    if deploy:
        if "scripts/h1_wache.py --source-only" not in deploy:
            out.append(("C30", "deploy.yml ruft die H1-Wache nicht VOR dem Build – "
                               "die Quelle käme ungeprüft in den Build (#623)."))
        if "scripts/h1_wache.py --public public" not in deploy:
            out.append(("C30", "deploy.yml prüft die gebauten Seiten nicht – die "
                               "Doppel-H1 stünde wieder live, bevor jemand sie "
                               "sieht (#623)."))
        if "scripts.tests.test_a11y_audit" not in deploy:
            out.append(("C30", "deploy.yml führt die Fail-closed-/Vollständigkeits-Regressionen "
                               "des A11y-Audits nicht vor dem Build aus."))
    else:
        out.append(("C30", "deploy.yml nicht lesbar – die Verdrahtung der H1-Wache "
                           "ist nicht prüfbar."))
    e2e_pfade = (
        "scripts/h1_wache.py",
        "scripts/a11y_audit.py",
        "scripts/tests/test_h1_wache.py",
        "scripts/tests/test_a11y_audit.py",
    )
    if not e2e:
        out.append(("C30", "e2e.yml nicht lesbar – Änderungen an H1-Wache/Audit "
                           "lösen keine Browser-Regression aus."))
    else:
        for pfad in e2e_pfade:
            if f'"{pfad}"' not in e2e:
                out.append(("C30", f"e2e.yml-Pfadfilter fehlt `{pfad}` – Änderungen "
                                   "an der H1-Wache könnten ohne Browser-Regression "
                                   "durchrutschen."))
        # Im Pull Request wird gebaut: dort muss die gebaute Wahrheit auch
        # gemessen werden (Stufe 2) – sonst fällt ein Blätter-Befund wie der
        # vom 08.10.2026 erst nach dem Merge auf.
        if "scripts/h1_wache.py --public public" not in e2e:
            out.append(("C30", "e2e.yml prüft die GEBAUTEN Seiten nicht – im "
                               "Pull Request bliebe die gebaute Wahrheit "
                               "ungemessen (#623, Stufe 2)."))
    if paket and '"h1:check"' not in paket:
        out.append(("C30", "package.json kennt `h1:check` nicht – eine Wache, die "
                           "man lokal nicht rufen kann, wartet auf den nächsten "
                           "Montag (#623)."))
    if paket and ('"test:h1"' not in paket or "scripts.tests.test_a11y_audit" not in paket):
        out.append(("C30", "package.json bündelt die H1-Wache nicht mit den "
                           "Regressionstests des A11y-Audits."))
    if not os.path.isfile(tests):
        out.append(("C30", "scripts/tests/test_h1_wache.py fehlt – ohne "
                           "Regressionstest fällt die nächste Doppel-H1 erst im "
                           "wöchentlichen Audit auf (#623)."))
    if not os.path.isfile(a11y_tests):
        out.append(("C30", "scripts/tests/test_a11y_audit.py fehlt – Vollständigkeit, "
                           "eine einzige Ausnahmenquelle und fail-closed sind nicht "
                           "dauerhaft belegt."))
    return out


# --- C32: Doppelte Mapping-Schluessel sind eine Bau-Ursache (WF-54C4 #643) ---
# Am 08.10.2026 starb der Produktions-Build an fuenf Reserve-Artikeln, die aus
# einem Merge je zwei `tags:`-Zeilen trugen. go-yaml bricht dort HART ab
# (`mapping key "tags" already defined`), PyYAML liest dieselbe Datei still
# (letzter Wert gewinnt) – ALLE bisherigen Gates waren gruen. Die Wache heilt
# jetzt VOR dem Build (ohne die Klasse nachtraeglich zu entschaerfen), und
# jeder FM-Schreiber endet mit genau einem Feld. Diese Regel prueft nicht die
# Absicht, sondern die Verdrahtung UND die lebende Wirkung.
# Haus-Nummern: C31 ist der Robustheits-Vertrag (robustheits_gate.py), C24 die
# C24 Bank – beide sind keine Regeln dieses Vertrags. C32 ist darum frei.
def c32_doppelte_schluessel(script_texts, wflows, root=BLOG_DIR, python_bin=None):
    out = []
    wache = script_texts.get("fm_boundary_guard.py", "")
    schreiber = script_texts.get("post_utils.py", "")
    tag = script_texts.get("tag_governance.py", "")
    kw = script_texts.get("keyword_optimizer.py", "")
    pin = script_texts.get("pinterest_pin_text_sync.py", "")
    deploy = ""
    rel = ""
    for pfad, text in (wflows or {}).items():
        name = os.path.basename(str(pfad))
        if name == "deploy.yml":
            deploy = text
        elif name == "publication-reliability-tests.yml":
            rel = text

    # a) Die Wache: Klasse vorhanden, VOR dem Parser-Kurzschluss geprueft,
    #    in beiden Modus-Pfaden verdrahtet, mit Index-Blob-Pfad (--staged).
    if not wache:
        out.append(("C32", "scripts/fm_boundary_guard.py fehlt – ohne die Wache "
                           "ist „kein doppelter Mapping-Schluessel“ eine "
                           "Behauptung, keine Pruefung (#643, fail-closed)."))
    else:
        for marke, sinn in (
                ("def doppelte_schluessel(", "Erkennung der Klasse F7"),
                ("def heile_doppelte(", "verlustfreie Heilung (Listen vereinigt, "
                                        "sonst gilt der letzte Wert)"),
                ("doppel_funde", "Meldung der Funde im Prueflauf"),
                ("doppel_heilungen", "Beleg jeder Heilung (Report-Pflicht)"),
                ("def staged_content(", "Pruefung der GESTAGETEN Blobs (--staged)"),
                ("--wirkungsprobe", "Fixture-Beweis der Wirkung")):
            if marke not in wache:
                out.append(("C32", f"scripts/fm_boundary_guard.py kennt {sinn} "
                                   f"nicht (`{marke}`) – genau diese Haelfte von "
                                   f"#643 koennte unbemerkt zurueckkehren."))
        idx_f7 = wache.find("doppel = doppelte_schluessel(fm_lines)")
        idx_ok = wache.find("if not doppel and _yaml is not None and parse_ok(")
        if idx_f7 == -1:
            out.append(("C32", "scripts/fm_boundary_guard.py ruft die F7-Erkennung "
                               "nicht mit den Frontmatter-Zeilen auf – PyYAML "
                               "akzeptiert doppelte Schluessel, nur der Zeilenscan "
                               "sieht sie (#643)."))
        elif idx_ok == -1 or idx_f7 > idx_ok:
            out.append(("C32", "scripts/fm_boundary_guard.py laesst den "
                               "Parser-Kurzschluss VOR der F7-Erkennung greifen – "
                               "dann bleibt genau der Fall unsichtbar, der den "
                               "Build am 08.10.2026 getoetet hat (#643)."))
        if "python3 scripts/fm_boundary_guard.py" not in wache:
            out.append(("C32", "scripts/fm_boundary_guard.py nennt seinen Aufruf "
                               "nicht – Charta und Kommando sollen nicht "
                               "auseinanderlaufen."))

    # b) Die Verdrahtung: heilen VOR dem Build, pruefen im PR (fail-closed).
    if not deploy:
        out.append(("C32", "deploy.yml nicht lesbar – die Reihenfolge "
                           "(Heilen vor dem Build) ist nicht pruefbar."))
    else:
        if "scripts/fm_boundary_guard.py --fix" not in deploy:
            out.append(("C32", "deploy.yml ruft `fm_boundary_guard.py --fix` nicht "
                               "– ein doppelter Schluessel stuerzt den Build ab, "
                               "statt vorher geheilt zu werden (#643)."))
        if "scripts/fm_boundary_guard.py --selftest" not in deploy:
            out.append(("C32", "deploy.yml prueft die Wache nicht selbst – eine "
                               "tote Wache vor dem Build faellt niemandem auf "
                               "(#643)."))
        idx_fix = deploy.find("scripts/fm_boundary_guard.py --fix")
        idx_bau = deploy.find("./.github/actions/hugo-build")
        if idx_fix != -1 and idx_bau != -1 and idx_fix > idx_bau:
            out.append(("C32", "deploy.yml heilt die FM-Grenzen erst NACH dem "
                               "Build-Schritt – genau die Reihenfolge, an der "
                               "der Deploy am 08.10.2026 gestorben ist (#643)."))
    if not rel:
        out.append(("C32", "publication-reliability-tests.yml nicht lesbar – der "
                           "PR-Pfad (fail-closed ohne --fix) ist nicht pruefbar."))
    elif "scripts/fm_boundary_guard.py --check" not in rel:
        out.append(("C32", "publication-reliability-tests.yml ruft "
                           "`fm_boundary_guard.py --check` nicht – ein PR koennte "
                           "doppelte Schluessel unbemerkt nach main tragen (#643)."))

    # c) Die Schreiber-Schlussregel: EINE Regel, kein zweiter Schluessel.
    if "def doppel_freies_feld(" not in schreiber:
        out.append(("C32", "scripts/post_utils.py kennt die gemeinsame "
                           "Schreiber-Schlussregel `doppel_freies_feld` nicht – "
                           "ein Heiler mit `count=1` liesse die zweite Zeile "
                           "stehen und wuerde die Falle nur unsichtbar machen "
                           "(#643)."))
    for name, text in (("keyword_optimizer.py", kw),
                       ("tag_governance.py", tag),
                       ("pinterest_pin_text_sync.py", pin)):
        if text and "doppel_freies_feld" not in text:
            out.append(("C32", f"scripts/{name} schreibt Top-Level-Felder ohne "
                               f"`doppel_freies_feld` – der naechste Schreibvorgang "
                               f"koennte einen zweiten Schluessel hinterlassen "
                               f"(#643)."))

    # d) Lebende Wirkung: Selbsttest UND Fixture-Beweis muessen JETZT gruen sein.
    bin_ = python_bin or sys.executable or "python3"
    for flagge, sinn in (("--selftest", "Sabotageproben der Wache"),
                         ("--wirkungsprobe", "Fixture-Beweis der F7-Wirkung")):
        if not wache:
            break
        try:
            lauf = subprocess.run(
                [bin_, os.path.join(root, "scripts", "fm_boundary_guard.py"), flagge],
                cwd=root, capture_output=True, text=True, timeout=180)
        except (OSError, subprocess.TimeoutExpired) as exc:
            out.append(("C32", f"{sinn} nicht ausfuehrbar "
                               f"({exc.__class__.__name__}) – fail-closed."))
        else:
            if lauf.returncode != 0:
                zeilen = ((lauf.stdout or "") + (lauf.stderr or "")).strip().splitlines()
                out.append(("C32", f"{sinn} ROT: "
                                   + (zeilen[-1][:160] if zeilen
                                      else f"Exit {lauf.returncode}")))
    return out


# --- C49: Pflichtfeld-Verlust-Wache (06.11.2026, #1110) ---------------------
#
# Auslöser: Der Gate-Heilungs-Commit des Deploy-Laufs (Content-Bot, `0b55fca`)
# schrieb den Frontmatter-Block des Ökostrom-Artikels neu und ließ die
# `kurzantwort` fallen – der Artikel ging ohne Kurzantwort live (M4). Die
# Nachlauf-Wache meldet die Klasse erst NACH der Veröffentlichung und steht
# nicht im Deploy-Pfad; zwischen Schreibverlust und Meldung liegt die
# Auslieferung. C32 bewacht den DOPPELTEN Schlüssel, nicht den VERLORENEN.
#
# Der Vertrag in vier Sätzen:
#   a) Eine Wahrheit: die Wache importiert die Metadaten-Wache (M4) und
#      post_utils (Naht) – die Pflichtliste ist keine zweite Wahrheit, und
#      geheilt wird aus `git show HEAD:` (zitieren, nicht erfinden).
#   b) Beweisbarkeit: `--selftest` existiert und steht im Minimum (C6/GUARDS).
#   c) Der Fahrer ist verdrahtet: deploy.yml ruft `--fix` VOR dem Diff-Tor
#      („Gate-Heilungsdiff merken“) und VOR dem Content-Bot-Commit („Gate-
#      Heilungen committen“) – sonst schreibt der Bot den Verlust fest (#1110).
#   d) Lebende Wirkung: der Selbsttest der Wache ist JETZT grün.
C49_WACHE = "pflichtfeld_verlust_wache.py"
C49_FIX = "scripts/pflichtfeld_verlust_wache.py --fix"
C49_SELFTEST = "scripts/pflichtfeld_verlust_wache.py --selftest"
C49_DIFF_SCHRITT = "Gate-Heilungsdiff merken"
C49_COMMIT_SCHRITT = "Gate-Heilungen committen"


def c49_pflichtfeld_verlust_wache(script_texts, wflows, root=BLOG_DIR,
                                  python_bin=None, quick=False):
    """Kein Automatik-Commit verliert ein M4-Pflichtfeld (#1110)."""
    out = []
    wache = (script_texts or {}).get(C49_WACHE, "")
    if not wache.strip():
        return [("C49", f"scripts/{C49_WACHE} fehlt – ohne die Wache schreibt der "
                        "Content-Bot-Heilcommit einen verlorenen Pflichtfeld-Block "
                        "fest, statt ihn aus HEAD zurückzuholen (#1110).")]
    deploy = ""
    for pfad, text in (wflows or {}).items():
        if os.path.basename(str(pfad)) == "deploy.yml":
            deploy = text or ""

    # a) Eine Wahrheit: M4 entscheidet, was Pflicht ist; HEAD ist die Quelle.
    if "import metadaten_wache" not in wache:
        out.append(("C49", f"scripts/{C49_WACHE}: importiert die Metadaten-Wache "
                           "(M4) nicht – die Pflichtliste wäre eine zweite Wahrheit."))
    if "import post_utils" not in wache:
        out.append(("C49", f"scripts/{C49_WACHE}: importiert post_utils nicht – "
                           "die Naht würde nachgebaut statt zitiert."))
    if "HEAD:" not in wache or "git" not in wache:
        out.append(("C49", f"scripts/{C49_WACHE}: holt nicht aus `git show HEAD:` "
                           "zurück – Heilung ohne Quelle wäre Erfinden."))
    if "def _run_selftest(" not in wache or "--selftest" not in wache:
        out.append(("C49", f"scripts/{C49_WACHE}: kein `--selftest` – die Wache "
                           "ist nicht beweisbar (C6)."))
    if "def _grundlage(" not in wache:
        out.append(("C49", f"scripts/{C49_WACHE}: keine Grundlagenprobe – ohne "
                           "PyYAML oder Git-HEAD sähe jede Datei verlustfrei aus "
                           "und die Wache wäre grün aus Unwissen (C2/C33)."))
    if C49_WACHE not in GUARDS:
        out.append(("C49", f"scripts/{C49_WACHE} steht nicht im vertraglichen "
                           "Minimum (C6) – der Selbsttest liefe nie."))

    # b) Verdrahtung: heilen VOR dem Diff-Tor und VOR dem Content-Bot-Commit.
    if not deploy:
        out.append(("C49", "deploy.yml nicht lesbar – die Reihenfolge (Heilen vor "
                           "dem Commit) ist nicht prüfbar (#1110)."))
    else:
        if C49_FIX not in deploy:
            out.append(("C49", "deploy.yml ruft `pflichtfeld_verlust_wache.py "
                               "--fix` nicht – der Content-Bot schreibt den "
                               "Verlust fest (#1110)."))
        if C49_SELFTEST not in deploy:
            out.append(("C49", "deploy.yml prüft die Wache nicht selbst – eine "
                               "tote Wache vor dem Commit fällt niemandem auf (#1110)."))
        # Anker ist die SCHRITT-ERKLÄRUNG, nicht das Wort im Fließtext: ein
        # Kommentar darf die Reihenfolge nennen, ohne sie zu verschieben.
        def _schritt_pos(name):
            treffer = re.search(r"(?m)^\s*-\s+name:\s*[\"']?" + re.escape(name),
                                deploy)
            return treffer.start() if treffer else -1

        idx_fix = deploy.find(C49_FIX)
        idx_diff = _schritt_pos(C49_DIFF_SCHRITT)
        idx_commit = _schritt_pos(C49_COMMIT_SCHRITT)
        if idx_fix != -1 and idx_diff != -1 and idx_fix > idx_diff:
            out.append(("C49", "deploy.yml heilt Pflichtfeld-Verlust erst NACH dem "
                               "Diff-Tor – der Verlust wäre schon im Commit (#1110)."))
        if idx_fix != -1 and idx_commit != -1 and idx_fix > idx_commit:
            out.append(("C49", "deploy.yml heilt Pflichtfeld-Verlust erst NACH dem "
                               "Content-Bot-Commit – genau die Reihenfolge von "
                               "0b55fca (#1110)."))

    # c) Lebende Wirkung: der Selbsttest muss JETZT grün sein.
    if not quick:
        py = python_bin or sys.executable or "python3"
        try:
            res = subprocess.run(
                [py, os.path.join(root, "scripts", C49_WACHE), "--selftest"],
                cwd=root, capture_output=True, text=True, timeout=180)
            if res.returncode != 0:
                zeilen = ((res.stdout or "") + (res.stderr or "")).strip().splitlines()
                out.append(("C49", f"scripts/{C49_WACHE} --selftest rot (Exit "
                                   f"{res.returncode}): "
                                   f"{zeilen[-1][:160] if zeilen else ''}"))
        except (OSError, subprocess.TimeoutExpired) as exc:
            out.append(("C49", f"scripts/{C49_WACHE} --selftest nicht "
                               f"ausführbar: {exc.__class__.__name__}"))
    return out


RULE_TEXT = {
    "C32": "Doppelte Mapping-Schluessel sind eine Bau-Ursache: go-yaml bricht "
           "bei einem wiederholten Schluessel HART ab (`mapping key \"…\" "
           "already defined`), PyYAML liest dieselbe Datei still weiter (letzter "
           "Wert gewinnt). Genau daran starben am 08.10.2026 fuenf Reserve-"
           "Artikel aus einem Merge (WF-54C4 #643): FM-Grenze, Taxonomie und "
           "alle PyYAML-Gates waren gruen, der Deploy starb im Bauschritt. Die "
           "Wache (scripts/fm_boundary_guard.py, F7) erkennt die Klasse im "
           "Zeilenscan VOR dem Parser-Kurzschluss, heilt verlustfrei VOR dem "
           "Build (Listen werden vereinigt, sonst gilt die YAML-Leseregel: der "
           "letzte Wert bleibt, das fruehere Vorkommen faellt mit Beleg weg) und "
           "prueft die gestageten Blobs im PR. Jeder FM-Schreiber endet ueber "
           "`post_utils.doppel_freies_feld` mit GENAU EINEM Top-Level-Feld – "
           "ein Heiler mit `count=1` wuerde die Falle sonst nur unsichtbar "
           "machen.",
    "C30": "Eine Seite hat genau eine H1: Die Schirmzeile gehoert dem Layout, "
           "nie dem Markdown-Fliesstext – wer eine eigene braucht, setzt sie "
           "als `heading:` ins Frontmatter. Eine Wache (scripts/h1_wache.py) "
           "prueft Quelle (content/ + archetypes/, inklusive "
           "Template-Verdrahtung) UND Build (jede gebaute Seite), und das "
           "Barrierefreiheits-Audit prueft ALLE Seiten statt einer "
           "Stichprobe. Er nutzt denselben HTML-aware Parser und dasselbe "
           "Ausnahmenregister; ohne Wache oder Build ist das Ergebnis "
           "fail-closed statt eines falschen Gruens. Geheilt wird nie automatisch: Eine H1 zu loeschen "
           "hiesze, einen redaktionellen Satz zu vernichten. Am 07.10.2026 "
           "trugen /presse/ und /studien/ je zwei H1 – und weil das Audit "
           "nur 20 von 107 Seiten sah, blieb die dritte "
           "(/studien/fixkosten-index-2026-q4/) im selben Build unsichtbar. "
           "Dahinter lag der eigentliche Schaden: Die Einzelansicht lag "
           "zweimal im Repo (_default/single.html und single.html) mit dem "
           "Vermerk, layouts/single.html gewinne die Template-Aufloesung. "
           "Ein Baustein-Marker im gebauten HTML bewies das Gegenteil – die "
           "Kopie war der tote Zweig, in dem jede kuenftige Heilung "
           "versandet waere (#623). "
           "STUFE 2 (08.10.2026, verifizieren & nachhaerten) schliesst drei "
           "Raender, die Stufe 1 nicht sah: (1) Die Quellpruefung kennt jetzt "
           "die ECHTE Markdown-Wahrheit – eingerueckte ATX-H1 (bis drei "
           "Leerzeichen), Setext-H1 (`Text` + `=====`) und rohes `<h1 …>` "
           "(`unsafe = true` in hugo.toml). (2) Die Ausnahmen der Wache decken "
           "KEINE Blaetterseiten mehr: `page/N/` galt pauschal als "
           "Blätter-Redirect ohne Inhalt, obwohl es seit "
           "`[pagination] disableAliases = true` keine solchen Redirects mehr "
           "gibt – die Startseiten-Blaetter /page/2/ … trugen real GAR KEINE "
           "H1, und die Ausnahme machte sie unsichtbar. Eine Ausnahme, die "
           "einen Befund deckt, ist ein Versteck. (3) S2 prueft nicht mehr "
           "vier Dateien, sondern ein fail-closed Inventar aller H1-Quellen "
           "(H1_QUELLEN) samt Seitenarten-Tabelle (SEITENARTEN), bindet den "
           "Startseiten-Blaetterkopf an seinen Marker und verlangt Paritaet "
           "der Einzelansichten mit eigener Vorlage (pillar/, werkzeuge/) bei "
           "`heading:`. Der Pull Request misst die gebaute Wahrheit jetzt "
           "ebenfalls (e2e.yml, direkt nach dem Hugo-Build).",
    "C1": "Die Sicht (Chefredakteur-Scorecard) läuft nach allen Messungen – sonst "
          "zeigt sie Werte des Vorlaufs als aktuellen Befund (#206).",
    "C2": "Der Hugo-Build darf keinen Fehler mit `|| true` verschlucken und meldet sein "
          "Ergebnis an das Gate – eine nicht ausgeführte Messung ist kein Grün.",
    "C3": "Jede Gate-Kennung wird aus einem Workflow befüllt – ein Schritt, den "
          "niemals jemand meldet, kann auch niemand reparieren.",
    "C4": "Issues entstehen aus der Gate-Entscheidung (`--decide`), Duplikate sind "
          "verboten (aktualisieren statt neu öffnen), und eine meldungsfreie Lage "
          "schließt das Issue.",
    "C5": "Secret-Nachweise tragen ihre Herkunft (`--proof-by`) und kommen aus dem "
          "Workflow, der das Secret benutzt; die Governance prüft live (`--verify`) "
          "statt sich selbst zu beglaubigen.",
    "C6": "Jede Wache hat einen `--selftest`, und alle bestehen – eine kaputte Wache "
          "liefert falsche Sicherheit.",
    "C7": "Manifest, Report und Scorecard zeigen dieselbe Ampel (oder die Scorecard "
          "kennzeichnet STALE/nicht gemessen ausdrücklich).",
    "C8": "`git add` im Workflow nennt nur versionierbare Pfade – ignorierte, "
          "unversionierte Dateien brechen den Lauf hart ab (#205).",
    "C9": "Reports und `data/*.json` enthalten kein Secret-Material (Pinterest/Groq/"
          "Gemini/GitHub/JWT-Muster).",
    "C10": "Alle Pinterest-Skripte holen ihren Token über den Broker "
           "`scripts/pinterest_token.py` – eine Reihenfolge, ein Failover, und die "
           "Wache prüft denselben Token, mit dem der Bot arbeitet (#206).",
    "C11": "Es gibt einen täglichen Erneuerungslauf (`pinterest-token.yml`), der den "
           "rotierten Refresh-Token sichert, sich selbst testet und sein Issue bei "
           "Heilung schließt – ein Handbetriebs-Secret stirbt sonst alle 30 Tage.",
    "C12": "Jeder Workflow, der Issues mit Label erzeugt, legt das Label vorher an – "
           "sonst scheitert die Meldung mit HTTP 422 und der Melder wird selbst zum "
           "Zwischenfall (#209).",
    "C13": "Ein Pinterest-Nachweis läuft immer mit Live-Probe (`--verify`), nur die "
           "Token-Wache rotiert den Refresh-Token proaktiv, und die Autorisierung "
           "fordert die echten v5-Scopes – sonst steht `unverified` im Cockpit, während "
           "niemand gemessen hat (#219).",
    "C14": "Jeder Alarm hat einen Besitzer (Maschine oder Mensch), einen Kanal und "
           "einen Schließpfad: menschliche Befunde öffnen kein Automations-Ticket und "
           "halten keins offen – sonst wird der Melder zum Dauerläufer (#272).",
    "C16": "Ein Lebenszeichen ist kein Befund: die Affiliate-Integritäts-Wache erneuert "
           "ihren Zeitstempel bei jedem Lauf (Beweis im Gate-Selbsttest), ihre Frische wird "
           "per Herzschlag ODER fehlerfreiem Lauf belegt, und der Lebenszeichen-Pfad ist "
           "deploy-irrelevant – ein ruhiger Tag darf weder einen Fehlalarm noch eine "
           "Veröffentlichung auslösen (#281).",
    "C15": "Beweisen ist nicht Heilen: wer den Site-Bestand bei jedem Aufruf umschreibt, "
           "muss einen trockenen Beweispfad haben, und ein Kettenleiter darf `--fix` im "
           "eigenen Selbsttest nicht weitergeben – ein Prüflauf, der nebenbei heilt, "
           "verändert die Messgröße, die er prüfen will (15.09.2026).",
    "C17": "Pinterest-Duplikate (P4) sind Spam: pin_title und pin_description müssen "
           "über alle Artikel hinweg einzigartig sein – der Duplicate-Guard heilt "
           "deterministisch, läuft in Watchdog und Content-Engine und verhindert "
           "Repeat-Pin-Spam (#305).",
    "C18": "Der Pflicht-Check heißt, wie der Branch-Schutz ihn verlangt: Der Anzeigename "
           "des PR-Gates (`Integritäts-Siegel`) ist als Konstante eingefroren und muss "
           "Workflow und Ruleset gleichermaßen entsprechen; das Gate läuft bei jedem PR "
           "auf `main` ohne Pfadfilter, ohne `if:` am Job, ohne `continue-on-error` und "
           "nur mit Leserechten, und die Live-Wache `pflichtcheck_guard.py` prüft im "
           "Gate selbst, ob der Branch-Schutz den Check wirklich verlangt – ein "
           "umbenannter Job friert `main` ein, ein Ruleset ohne Ziel-Branch schützt "
           "nichts (19.09.2026). Ist der Vertrag nachweislich nicht erfüllbar, legt "
           "`PFLICHT_CHECK_DAUERZUSTAND` ihn als befristeten Dauerzustand ab: Die Wache "
           "meldet genau diesen Befund als BEKANNT statt als Vorfall, jeder andere bleibt "
           "rot, und `--strict` zieht auch den bekannten Befund wieder auf Exit 1 "
           "(20.09.2026).",
    "C20": "Lesbarkeit ist ein Tor, kein Protokoll, und Auslieferungszeit ist keine "
           "Drift: Das Publish-Gate blockiert jeden neuen Artikel unter der "
           "importierten SSOT-Schwelle `readability_check.NEW_FLESCH_MIN`, die "
           "Schwellen AVG_TARGET/NEW_FLESCH_MIN/FLOOR_MIN dürfen nicht aufgeweicht "
           "werden, und die Live-Wache trennt über ein endliches, konfigurierbares "
           "Deploy-Fenster (`LIVE_POLICY_GRACE_MIN`) den frisch deployten Artikel "
           "(`deploy_hysterese`, INFO, nie ein Issue) von echter Drift (ROT) – sonst "
           "meldet eine Wache hinterher, was ein offenes Tor durchgelassen hat, und "
           "eine andere meldet wöchentlich die Physik (#585).",
    "C21": "Eine Maschine, die Sätze in fremde Texte schreibt, kennt weder "
           "Wortart noch Ton des Artikels: Die Keyword-Heilung schreibt deshalb "
           "seit #1691 überhaupt keine Sätze mehr in den Fließtext – auch die "
           "früher erlaubte Apposition nach Doppelpunkt ("
           "`Darum geht es hier konkret: …`) ist als wiederkehrende Schablone "
           "verboten. `heal_density` entfernt nur Alt-Schablonen und "
           "plaintextige „… im Check:“‑Stempel (`entferne_schablonen`/"
           "`entferne_check_praefix`, idempotent, fail-closed bei Links) und "
           "meldet die Dichte wie den Einstieg nur im Audit. Was an Ruinen "
           "trotzdem entsteht (freie Generierung), fangen R17-KEYWORD-KASUS/"
           "-DOPPEL im Verständnis-Guard und im Publish-Gate ab. Die "
           "Lesbarkeitsnote sieht solche Ruinen nicht, sie misst Satzlängen, "
           "keine Grammatik (Nachtrag #585).",
    "C22": "Ein Schreiber ohne Tor ist ein Blocker-Produzent: Bevor die KI-Heilung "
           "einen Artikel ändert, prüft der Publikations-Vertrag die GEPLANTE Fassung "
           "gegen die Regeln, die über die Veröffentlichung entscheiden – V1 Flesch "
           "nicht unter die importierte SSOT-Schwelle `readability_check.NEW_FLESCH_MIN` "
           "bei gleichzeitiger Verschlechterung, V2 keine NEUEN harten "
           "Verständnis-Funde gegen die importierte Regelliste `publish_gate."
           "HARTE_REGELN` (Altlasten bleiben unangetastet), V3 nicht messbar = "
           "verworfen (fail-closed). Am 05.10.2026 hatte die KI-Heilung den Live-"
           "Artikel `2026-09-10-energie-update-…` auf Flesch 44,3 mit „In diesem "
           "Beitrag …“ umgeschrieben; ihre Struktur-Prüfung sah nichts, blockiert hat "
           "erst der nächste Deploy-Lauf – Exit 1, Produktionsalarm WF-54C4, "
           "abgebrochene Auslieferung (#607).",
    "C25": "Eine Deckung ohne Wirkung ist Papier: Fuer Regeln mit Zahlen-"
           "Versprechen (die Lesbarkeit ist das erste: Flesch >= "
           "`readability_check.NEW_FLESCH_MIN` als Publish-Kriterium, #585) "
           "verlangt die Deckungs-Wache der Reserve nicht nur einen Namen in "
           "`reserve_finisher.HEALER_CHAIN`, sondern eine GRUENE "
           "Wirkungsprobe des genannten Heilers – `--wirkungsprobe`, Exit 0, "
           "ohne Netz und ohne Kontingent. Am 07.10.2026 stand der Vorrat bei "
           "2/6, sieben Kandidaten allein an Flesch 53,1–59,9 geparkt, "
           "waehrend `profi_polish.py` die Regel formal deckte; der Tag "
           "endete 1/2 (Produktions-Wache P2, #609).",
    "C23": "Eine Quote ist ein Zustand, kein Arbeitsauftrag: Das Fach-Issue "
           "`engine-deficit` gehört seiner Messung (`scripts/engine_issue.py`) – "
           "Besitzer, tägliche Kadenz, Schließpfad. Gemessen wird der jüngste "
           "Publikationstag (`cadence_guard.letzter_publikationstag`, EINE "
           "Kalenderquelle für Defizit-Wache, Produktions-Wache und "
           "Auslieferungs-SLO) – auch an Ruhetagen, denn ein Ruhetag vergisst "
           "keinen offenen Zustand. Geschlossen wird nur durch die eigene "
           "Messung (Ziel erreicht), und der Vermerk sagt ausdrücklich, dass ein "
           "Fehltag NICHT nachgeholt wird (kein Nachtragen von Inhalten). Wer "
           "den Kanal rot schließt – Merge, Hand, Missverständnis –, findet ihn "
           "beim nächsten Lauf wieder offen. Am 05./06.10.2026 war #601 nach "
           "einem Reparatur-Merge zu, der Ruhetag wurde übersprungen, und das "
           "zentrale Fehler-Alerting musste fail-open das generische "
           "Wartungs-Issue #608 mit API-Key-Runbook anlegen (#608).",
    "C26": "Ein Beleg gehört seinem Tag: Die Auslieferungs-SLO schreibt einen "
           "tagesgenauen Beleg und eine versionierte Historie, und der Melder "
           "schließt nur mit einem Nachweis DESSELBEN Tages – ein vergangener "
           "Fehltag wird als Quittung verbucht („verbucht, nicht behoben“), nie "
           "beschönigt. Dazu die zweite Lehre derselben Nacht: Ein Rückläufer "
           "braucht einen LIVE-Beweis. Ein zurückgestufter Reserve-Artikel ohne "
           "Zwilling ist nicht ausgelieferter Nachschub – er kehrt in den Vorrat "
           "zurück, statt als „Kopie“ vernichtet zu werden, und die Endabnahme "
           "füllt konvergent nach, bis das Mindestziel steht oder das Material "
           "ehrlich erschöpft ist (#610).",
    "C29": "Ein Schreiber prüft, was über ihn entscheidet: Das Geburts-Gate "
           "der Content-Engine (`generate_drafts.profi_quality_ok`) misst die "
           "Lesbarkeit gegen die importierte SSOT "
           "`readability_check.NEW_FLESCH_MIN` – ein Text, den die "
           "Zertifizierung nachweislich ablehnt, darf gar nicht erst als "
           "Rohtext entstehen (Flesch >= 60 ist hartes Publish-Kriterium, "
           "#585). Der Retry hat ein Gedächtnis: `try_generate` gibt die "
           "Befunde des Vorversuchs als Korrektur-Auftrag an den Schreiber. "
           "Der Trend-Beweis gehört vor den Commit: Die Reserve-Chronik wird "
           "VOR dem Sicherungs-Commit geschrieben (`reserve_gate.py --chronik`, "
           "idempotent je Lauf) – bis zum 07.10.2026 verlor jeder rote Lauf "
           "genau die Zeile, die seine Nacht erklärt hätte. Und ein harter "
           "Blocker hat einen Heiler: R11/R13/R14 (Politur-Ruinen, #482) "
           "heilt `politur_ruine_heiler.py` beweisbar (Tor T1-T4) in Reserve- "
           "und Live-Kette; sonst blieb ein fertiger Kandidat an einem "
           "„SATZ: “-Rest hängen und der Vorrat fiel unter das Ziel "
           "(WF-D4E0, #612).",
    "C27": "Beweisen ist nicht Fabrizieren: `data/audit/*.jsonl` ist ein "
           "versioniertes, append-only bewachtes Beweis-Ledger (history_guard "
           "H6) – jede Zeile behauptet einen echten Betriebsvorgang. Ein "
           "Testlauf schreibt deshalb in einen Sandkasten: `audit_log` lenkt "
           "über FFC_AUDIT_DIR um und schaltet über FFC_AUDIT_DISABLE stumm, "
           "beides in der UMGEBUNG, weil die Wachen einander als Subprozesse "
           "aufrufen (publish_gate → affiliate_profi_check.py) und ein "
           "Monkeypatch im Testprozess das Kind nicht erreicht. Schwester von "
           "C15: Dort darf ein Beweislauf nicht heilen, was er prüft – hier "
           "darf er nicht behaupten, was nie geschah. Am 03.10.2026 stand ein "
           "gate-Entscheid für den Fixture-Artikel `2026-09-07-r5-live` im "
           "Buch: ein verworfener Live-Artikel, den es nie gab (Nebenbefund zu "
           "#610, 07.10.2026).",
    "C19": "Die Produktionswahrheit ist eine deklarierte, deckungsgleiche Sicht: "
           "data/release_scorecard.yaml erklärt jede harte Publish-Gate-Familie "
           "als blockierend (und jeden reinen Hinweis als Warnung), dokumentiert "
           "Eskalation, Falsch-Positiv-Protokoll, Freigabeprozess und Siegel – "
           "und scripts/release_scorecard.py misst ausschließlich über die "
           "Publish-Gate-Collectoren, als Beweislauf ohne Heilung, mit "
           "versiegeltem Versionsnachweis. Wer eine blockierende Prüfung zur "
           "Warnung herabstuft oder eine zweite Messregel einzieht, macht die "
           "Scorecard zur Lüge (Befund 10, 03.10.2026).",
    "C28": "Die Klasse geht dem Kanal vor: Der öffentliche Nachweis trägt eine "
           "Klasse (`ok` · `quelle_unter` · `quelle_ueber` · `auslieferung` · "
           "`unbekannt`) – der Bestand wird gegen das Tagesband geprüft, und "
           "`ok` steht zuerst, damit ein bestätigter Tag nie eine "
           "Defizitklasse trägt. Der Workflow antwortet der Klasse mit einem "
           "eigenen, ehrlichen roten Schritt; nur das Bestandsdefizit belegt "
           "den Fachkanal `engine-deficit` – mit Frischebeweis VOR dem roten "
           "Exit und mit beiden Kennwörtern im Schrittnamen, an denen das "
           "zentrale Fehler-Alerting seine Stummschaltung festmacht. "
           "Überschuss und Auslieferungsdefizit bleiben laut (Kadenz-Gate "
           "bzw. P1-Kanal), ein fehlender Beleg ist fail-closed laut. Am "
           "05./06.10.2026 fiel der Nachweis rot, weil die Quelle den "
           "gemessenen Montag nur mit 1/2 trug – der unbenannte Sammel-Schritt "
           "erzeugte das generische Wartungs-Issue #611 mit API-Key-Runbook, "
           "obwohl der Fachkanal existierte.",
    "C33": "Maschinen-Artefakte werden gegengelesen, bevor sie bewertet werden: "
           "data/**/*.json, *.jsonl, *.yaml und das Frontmatter aller Inhalte "
           "müssen parsebar, schlüsseleindeutig und frei von Konfliktmarkern "
           "sein – `artefakt_waechter.py` prüft das als Wache im vertraglichen "
           "Minimum, am PR-Pfad hart und im Reserve-Lauf NACH der Stufe, die "
           "das Zertifikat neu schreibt (erst heilen, dann urteilen). Wer das "
           "Zertifikat schreibt, schreibt es atomar und liest es gegen. Wer es "
           "liest, unterscheidet eine fehlgeschlagene Messung von einem leeren "
           "Vorrat: Am 08.10.2026 meldete der harte End-Gate sechs Nächte lang "
           "\u201e0/6 gate-fertig\u201c, weil ein Merge zwei Zertifikatsstände "
           "verschmolzen hatte – die Reparatur lief sechs Nächte in die falsche "
           "Richtung (WF-D4E0, #653).",
    "C34": "Die Auslieferung kommt vor dem Siegel: Kein Mess-, Report- oder "
           "Siegel-Schritt darf die öffentliche Auslieferung blockieren. Ein "
           "Beweislauf wertet seinen Exit-Code aus – ein Inhaltsbefund stoppt den "
           "Deploy, ein Werkzeugfehler nicht. Nach dem Auslieferungs-Beleg folgt im "
           "deploy-Job nichts mehr, was ihn rot machen kann; das Siegel wird danach "
           "im eigenen Job (`release-seal`, `if: always()`) gelegt und bleibt laut. "
           "Der Watchdog benennt die Ursache (blockierender Schritt) statt nur des "
           "HTTP-Status und heilt den Befund selbst (`watchdog_recovery.py "
           "--live-site`). Am 09.10.2026 nahm die Release-Scorecard die Live-Site 19 "
           "h 38 min als Geisel: 20 rote Deploy-Läufe in Folge, kein Artikel live, "
           "der neueste Artikel 4 h 11 min 404 (Bot-Watchdog, #676). Der Blustradius "
           "eines Befunds ist der Artikel, nicht die Site: Ein blockierender Fund an "
           "EINEM heutigen Kandidaten darf die öffentliche Auslieferung nicht "
           "insgesamt einfrieren. `release_isolation.py` misst den Deploy-Scope über "
           "dieselbe Scorecard-Engine (keine zweite Messregel), stellt blockierte "
           "Kandidaten einzeln auf `hold` mit Check-ID und Befund im Frontmatter "
           "(nie `park`, nie Inhaltsumschrift), füllt die Quote (#287/#610), baut "
           "neu und misst erneut – begrenzte Konvergenz, Obergrenze gegen das "
           "Leeräumen des Vorrats. Werkzeugfehler werden NICHT isoliert, der "
           "Exit-Code wird durchgereicht, kein `|| true` und kein "
           "`continue-on-error` am Schritt. Die Redundanz-Messung erkennt "
           "Haus-Templates aus ihren SSOTs (`affiliate_intent_contract`, "
           "`ki_shared.DISCLAIMER`, `cta_builder.END_DISCLOSURE`, "
           "`news_writer.STAND_INTRO`) statt aus einer Whitelist, die mit jeder "
           "neuen CTA-Variante verrottet; jede Ausnahme ist begründet und hat eine "
           "Gegenprobe (ein Redaktionssatz hebt sie auf). Und der Watchdog-Befund "
           "„Neuester Artikel nicht live“ nennt Job und Schritt des "
           "Deploy-Fehlschlags: Am 09.10.2026 riet das Ticket zu einem Catchup, der "
           "denselben Fehlschlag sechsmal wiederholte, während 13 Deploys in Folge "
           "am selben Gate starben und die gesamte öffentliche Auslieferung "
           "eingefroren blieb (Bot-Watchdog, #676). Derselbe Blustradius gilt auf "
           "der Prüfebene: Ein DATEN-Befund (etwa ein altes SHA-256-Zertifikat im "
           "Reserve-Snapshot) darf die CODE-Prüfung nicht überspringen. "
           "`publication-reliability-tests.yml` ist der einzige Ort mit "
           "vollständiger Unit-Test-Suite; lief sie wegen eines vorgelagerten "
           "Daten-Schritts nicht, prüfte kein Lauf mehr, ob der Code hält, was die "
           "Regeln versprechen. Der Job bleibt über den Daten-Befund rot "
           "(fail-closed, #634) – aber die Prüfung läuft (`if: ${{ !cancelled() "
           "}}`).",
    "C36": "Die Nachsorge beweist die Kennzahl, für die sie gerufen wird: "
           "Der Governance-Report #712 meldete Woche für Woche dieselben "
           "Entwuerfe unter der Publish-Schwelle (Flesch 38,2 bis 56,4). Die "
           "Politur der Endredaktion verifizierte Links, Ueberschriften, "
           "Laenge und Floskeln – aber nicht die Lesbarkeit; ein E6-Befund in "
           "ROT (< 45) bekam gar keine Politur, weil nur ‚optimieren‘ sie "
           "ausloeste, und ein deterministischer Fix fuer E6 existierte nicht. "
           "Jetzt: importierte Schwelle (readability_check.NEW_FLESCH_MIN, eine "
           "Zahl im Haus), Wirkungsnachweis im Sicherheitsvertrag (vorher/"
           "nachher messen, unter der Schwelle verwerfen, Datei bleibt "
           "byte-identisch), E6 rot ist heilbar (die Klasse traegt eine "
           "Wirkungsprobe, C25), deterministisch zuerst ueber die Stufe A des "
           "Lesbarkeits-Heilers als BIBLIOTHEK (keine zweite Satz-Zerlegung), "
           "und der Schreiber selbst misst vor dem Schreiben "
           "(`news_writer.lesbarkeit_sichern`). Dazu die Nachsorge-Auswahl "
           "`lesbarkeit_heiler.py --entwuerfe` – genau die read_draft-Klasse, "
           "die der Report nennt. Dieselbe Lehre wie #609: eine Heilung ohne "
           "Wirkungsnachweis ist Papier.",
    "C35": "Der Meldetakt ist an den Ausfall gebunden, nicht an den Kalender: "
           "Die Wache misst die Ausfall-Klasse STUENDLICH (:05 UTC) und der "
           "taegliche Voll-Lauf (08:30 UTC) bleibt. Der Ausfall-Takt ist "
           "read-only – kein teurer und kein schreibender Schritt laeuft im "
           "stuendlichen Takt. Was er nicht misst, steht als UEBERSPRUNGEN in "
           "der Env, niemals als OK (C2: eine nicht ausgefuehrte Messung ist "
           "kein Gruen). Der Alarm-Router meldet einen laufenden Ausfall nach "
           "0/1/6/24 h und danach alle 24 h; chronische Befunde behalten ihre "
           "72-h-Kadenz (#272). C34 hat die Auslieferung vor das Siegel "
           "gestellt, gesehen hat den Ausfall trotzdem niemand: Der ganze "
           "Vorfall vom 09.10.2026 (19 h 38 min ohne oeffentliche "
           "Auslieferung) lag zwischen zwei taeglichen Watchdog-Laeufen "
           "(Bot-Watchdog, #676 Teil 2).",
    "C37": "Ein Befund ohne Schließpfad ist ein Dauerläufer: Der Pinterest-"
           "Watchdog meldete P8 (fünf Hashtags) jeden Tag neu, weil P8 "
           "keinen Heiler hatte und das Issue nur bei Exit 0 schließt. Jetzt: EINE Quelle für die Hashtag-Regel H1–H6 "
           "(max. 3, nur [a-z0-9], 3–24 Zeichen, Zahlenschilder sind keine "
           "Tags, Block am Textende) in scripts/pinterest_hashtags.py – als "
           "Wache im vertraglichen Minimum (C6). Alle Pinterest-Schreiber "
           "importieren die SSOT statt eigener Zahlen (#585); P8 heilt die "
           "pin_description an der QUELLE (idempotent, fail-closed ohne "
           "Wirkung) und belegt den geheilten Stand (SOURCE_HEALED); der "
           "SEO-Heiler prüft die Gültigkeit über dieselbe SSOT statt über "
           "Länge und '&'; der Bestand ist hashtag-konform, ein neuer "
           "Artikel mit fünf Tags macht C37 rot, bevor ein Issue entsteht; "
           "der Quellfingerabdruck kennt die Regel (Report-Schema 4). Neben-"
           "befunde derselben Klasse: `#([a-z0-9]+)` war umlaut-blind "
           "(#zählerstand galt als '#z', #ersteWohnung als '#erste' – die "
           "Umlaut-Regel war toter Code), und der SEO-Heiler hielt den "
           "falschen Text für gültig (Prüfer und Heiler widersprachen sich). "
           "Regressionstest + Selbsttest/Wirkungsprobe laufen im Vertrag "
           "(Pinterest P8, #729, 13.10.2026).",
    "C39": "Eine Wache ist ganz oder gar nicht: Am 15.10.2026 hat PR #776 beim "
           "Rebase in scripts/redaktions_standard.py Kopf und eingefrorene "
           "Selbsttest-Faelle aus der neueren Fassung (#766, Faustregel-POOL) "
           "behalten und den RS3-Rumpf aus der aelteren genommen "
           "(Konflikt-Aufloesung 'zugunsten der themenspezifischen Varianten'). "
           "Die Datei war syntaktisch gueltig und in sich widerspruechlich: "
           "main() rief fuenf nicht mehr existierende Funktionen, der "
           "Selbsttest las drei nicht mehr existierende Konstanten. Der "
           "Selbsttest schlug an (Exit 2, Meldung #783), das Qualitaets-Gate "
           "war ab 15.10. 18:19 rot, der Regressionstest ebenfalls - und der "
           "Heilpfad der Redaktions-Wache war fuer jeden echten Lauf ein "
           "NameError. Diese Klasse ('zusammengesetzte Fassung') hatte keine "
           "Wache: alle bisherigen Pruefungen setzen voraus, dass eine Datei "
           "funktioniert. Jetzt liest scripts/wachen_vertrag.py den Quelltext "
           "aller Skripte (ohne sie auszufuehren) und meldet W1 "
           "Konfliktmarker, W2 halbe Aufrufe und W3 halbe Konstanten - hart, "
           "mit Paar-Regel fuer die Marker, mit begruendeten, datierten und "
           "alternden Ausnahmen in data/wachen_vertrag_ausnahmen.yaml und mit "
           "dem Vorfall als eingefrorenem Selbsttest-Fall. Die signierten "
           "Kerndateien koennen textuell gar nicht mehr zusammengesetzt werden "
           "(.gitattributes: merge=binary). Der Vertrag laeuft als C39 im "
           "Qualitaets-Gate und woechtlich in der Governance (WF-6F7F, 16.10.2026).",
    "C40": "Keine Fremdmessung: Am 11.10.2026 wurde der Reichweiten-Dienst aus "
           "dem Frontend genommen – seine ANBINDUNG lebte weiter: zwei Import-"
           "Skripte, je zwei Workflow-Schritte in zwei Workflows, ein Secret "
           "samt Live-Probe, vier Datenstände und ein Trichter, der eine "
           "Erfassung behauptete, die nicht stattfand. Zwei Info-Zeilen im "
           "Governance-Issue (#806) hielten es jede Woche sichtbar, ohne dass "
           "irgendetwas gemessen wurde. Es gab keinen Ort, an dem 'Anbindung "
           "ohne Dienst' auffällt. Jetzt liest scripts/fremdmessung_sperre.py "
           "den Quelltext (und mit --public den gebauten Baum), ohne etwas "
           "auszuführen, und meldet F1 Dateiname, F2 Anbindungs-Merkmal "
           "(Skript-Host, Ereignis-Attribut, Website-ID, Secret, Konfig-"
           "Schlüssel), F3 Erwähnung in lebenden technischen Dateien, F4 Spur "
           "im gebauten Baum und F5 unbegründete oder veraltete Ausnahmen - "
           "hart, mit begründeten und alternden Ausnahmen, ohne die Historie "
           "umzuschreiben und ohne die Geschmacksrichtung in Artikeln zu "
           "verbieten. Der Vertrag läuft als C40 im Qualitäts-Gate (jeder "
           "Push, jede PR, ohne Workflow-Änderung) und wöchentlich in der "
           "Governance (#806, 19.10.2026).",
    "C38": "Ein Werkzeugfehler blockiert nie die Auslieferung – und kein "
           "Messlauf startet ohne sein Werkzeug. Am 14.10.2026 starb der "
           "deploy-Job zehnmal in Folge an der Quote-Nachfuellung, weil im "
           "Job `hunspell` fehlte (sechs Schwester-Workflows hatten es): ein "
           "Mess-Schritt vor dem Pages-Upload fror die komplette Live-Site "
           "ein, obwohl kein Artikel beanstandet war. C34 hatte diese Lehre "
           "EINEM Schritt beigebracht, nicht dem Job. Jetzt: "
           "data/blustradius-deploy.yml deklariert jeden Schritt des "
           "deploy-Jobs mit Klasse (infra | inhalt | gate-selbsttest | "
           "werkzeug) und Begruendung, scripts/blustradius_register.py "
           "--check prueft Register gegen Workflow (ein neuer Schritt ohne "
           "Eintrag ist ein Befund). Mess-Schritte werten ihren Exit-Code "
           "aus: 1 = Inhaltsbefund (harter Stopp, fail-closed bleibt), alles "
           "andere = Werkzeugbefund ueber den EINEN Meldeweg "
           "scripts/werkzeugbefund.py in EIN Output-Paar, das `release-seal` "
           "NACH der Veroeffentlichung rot macht. scripts/measurement_chain.py "
           "ist die SSOT der Messkette und meldet per --audit-workflows jeden "
           "Job, der ein Mess-Skript ohne vorherige Installation aufruft "
           "(Fund dabei: frankautoops-report.yml mass den gesamten Bestand "
           "taeglich ohne hunspell); publication_release.py fragt die Kette "
           "im Vorflug, bevor der erste Kandidat gemessen wird. Der Watchdog "
           "nennt die Klasse des blockierenden Schritts und urteilt, statt zu "
           "fragen (Bot-Watchdog #740 Teil 2, 14.10.2026).",
    "C41": "Der Schreiber misst vor dem Schreiben: Der Governance-Report #806 "
           "meldete zwei Entwuerfe unter der Publish-Schwelle 60 (Flesch 54,2 "
           "und 54,9) – beide aus der Rolle „Claude“, dem Hauptproduzenten "
           "der langen Premium-Artikel. Die Lehre aus #612 und #712 („Wer "
           "schreibt, muss messen, was ueber ihn entscheidet“) war nur EINER "
           "Rolle gegeben worden: news_writer.py bekam eine Sicherung, die "
           "Rolle „Claude“ und die Werkbank-Recycling-Bahn nicht. Der "
           "Ausschuss entstand also im Generator und wurde Wochen spaeter von "
           "drei Wachen eingesammelt – #712 (12.10.) und #806 (19.10.) sind "
           "dieselbe Klasse in zwei Wochen. Jetzt: EINE Hausgarantie "
           "(scripts/lesbarkeit_schreiber.py) fuer alle drei Schreiberbahnen "
           "(messen ueber die SSOT, Stufe A als Bibliothek, Tor T1–T4, "
           "ehrliche Restluecke), der Aufruf VOR write_post, die Schwelle "
           "importiert statt eigenstaendig (Lehre #585), Regressionstest und "
           "Selbsttest im vertraglichen Minimum (C6).",
    "C43": "Ein geparktes Ziel ist kein Pin-Ziel: Vom 20. bis 24.10.2026 meldete "
           "der Pinterest-Watchdog jeden Tag denselben Posten – [P10] der "
           "geparkte Artikel „Dein Haus sicher schützen“ sei ein "
           "Meta-Refresh-Alias. Er WAR einer, und zwar der gewollte: Der "
           "Artikel ist seit 19.10.2026 Entwurf (RS1–RS3), seine URL in "
           "data/weiterleitungen.yaml als Regel C erklärt. P10 maß die falsche "
           "Menge (alle Slugs statt der Live-Artikel) und hatte keinen Heiler – "
           "dieselbe Bauart wie C37. Beim Nachmessen: 7 von 46 Pins im "
           "Masterplan zeigten auf Ziele ohne Artikel-Seite (4 Entwürfe, 3 "
           "fehlend), und die Wache, die das prüft (pinterest_link_guard L1/L2), "
           "rief kein Workflow auf. Jetzt: EINE Quelle "
           "(scripts/pinterest_ziele.py) über weiterleitungen.live_urls(); P10 "
           "misst Live-Artikel und nennt geparkte URLS mit erklärter "
           "Weiterleitung ausdrücklich als Betriebszustand; P10 heilt in beide "
           "Richtungen (Live-Artikel gewinnt gegen eine überdeckende "
           "Weiterleitung, verwaiste Alias-Seiten werden entfernt, Handarbeit "
           "bleibt Befund); P14 heilt Pin-Ziele nur über die SSOT (Retarget bei "
           "Regeln A/B, sonst parken – kein erfundenes Ziel, kein "
           "Content-Verlust); der Watchdog fährt Heiler und Zielwache; "
           "Report-Schema 5 kennt SSOT und Zieldaten; Tests und Selbsttest "
           "laufen im Vertrag (Pinterest P10/P14, #822, 24.10.2026).",
    "C47": "Grammatik ist Morphologie, nicht Meinung: Der Artikel "
           "2026-10-24-etf-sparplan-… stand mit „Dein Schritt-für-Schritt-"
           "Anleitung“ in Titel, H1, Cover und Pinterest – vier sichtbare "
           "Flächen, vier Flächen zu viel, und alle Wachen meldeten 0 Funde, "
           "weil LT1–LT4 Wendungen prüfen und weder das Wörterbuch noch die "
           "Groß-/Kleinschreibung Kongruenz messen kann. LT5 (Genus/Numerus) "
           "und LT6 (Kasus nach Präposition) lesen die Wahrheit deshalb aus "
           "data/genus_lexikon.txt: Passt KEINE Lesung eines Artikelworts zum "
           "Genus des Nomens, ist der Satz falsch – unabhängig davon, welchen "
           "Kasus der Autor wollte. Geschrieben wird nur, wenn genau EIN Ziel "
           "übrig bleibt (mehrdeutige Nomen, Plural-Dativ und Wechsel-"
           "präpositionen bleiben Report), der Titel nur mit --fix-titel "
           "(Cover-Marken-Lock), und der Lauf, der Titel heilt, rendert die "
           "Cover danach neu. Der Selbsttest friert den Vorfall und fünf "
           "Falsch-Positiv-Fallen ein: Relativpronomen, Demonstrativpronomen, "
           "schwache Adjektivdeklination, Kompositum mit Leerzeichen und "
           "„um … willen“ – eine Grammatik-Wache, die korrektes Deutsch "
           "„heilt“, ist schlimmer als keine (30.10.2026).",
    "C44": "Der Vorrat endet nicht, er läuft aus: Zwischen dem 19.10. und "
           "dem 25.10.2026 fiel der Reserve-Vorrat von 6 auf 1, und jede "
           "Nacht wurde derselbe Schritt rot – in der AUTO-Bahn war kein "
           "Thema mehr frei. 154 von 202 Themen galten als belegt, zu "
           "einem guten Teil nur, weil die Dublettenprüfung „guenstig“ "
           "kannte, aber nicht „guenstige(n)“; die übrigen 21 waren "
           "sämtlich YMYL-Hochrisiko (Fachfreigabe). Der Befund sagte "
           "„alles belegt oder im Cooldown“ – wahr war: frei, aber in der "
           "falschen Bahn. Jetzt misst themennachschub_waechter.py den "
           "Vorlauf in PRODUKTIONSTAGEN über engine_capacity.lage() (eine "
           "Messregel, wie im Pre-Flight), der Reserve-Lauf ruft die Wache "
           "VOR der Kette auf, reserve_gate.py unterscheidet „AUTO-Bahn "
           "leer“, „beide Bahnen leer“ und „Vorlauf knapp“, und die "
           "Füllwort-Grenze ist geschlossen (0 → 19 freie AUTO-Themen), "
           "ohne Produkte zu entwerten: „Stromfresser“, „Kreditkarte“ und "
           "„Reiseversicherung“ kollidieren weiterhin (WF-D4E0, #821, "
           "25.10.2026).",
    "C42": "Jeder Gate-Schritt hat einen lebenden Erzeuger: Der "
           "Governance-Report #806 fuehrte zwei Info-Zeilen unter „Datenlagen & "
           "Status“ – einen Datenimport ohne Dienst und die Seitenaufrufe als "
           "Trichter-Nenner, beide „Datenlage offen“. Sie kamen aus "
           "Gate-Schritten, deren Messquelle es nicht (mehr) gab: Ein Schritt "
           "ohne Erzeuger sieht nie, wird nie gruen und beendet die Meldung "
           "nie – eine Anbindung ohne Dienst im Report. Der Vertrag verlangt "
           "darum fuer jeden Schritt mit Report einen benannten Erzeuger, dessen "
           "Skript noch existiert; Schritte ohne Report sind namentlich "
           "genannte Ausnahmen (kein stiller Sammelplatz fuer Tote Schritte).",
    "C45": "Frischhalte-Deckung: Der Bestand braucht nach den SSOT-Intervallen "
           "eine feste Zahl Faktenprüfungen je Tag (Σ 1/Intervall, gelesen aus "
           "faktenfrische.faelligkeit); der Takt liefert Budget × echte "
           "Läufe/Tag (geparst aus dem cron, nicht abgetippt). Am 29.10.2026 "
           "standen 2,58 gegen 0,86 – 33 %. Darum war die Release-Scorecard "
           "jeden Tag rot, und Ticket #912 war nicht schließbar. Ist der Bau "
           "unterdeckt, wird er rot, BEVOR der Bestand rot wird.",
    "C46": "Jeder offene Fachbefund ist entscheidbar: Befund und Entscheidung "
           "hängen am TEXT-Hash (ohne Quellen), die KI-Prüfung weiterhin an "
            "der vollständigen Prüffassung. Eine Entscheidung nennt "
            "befund_fassung UND geprueft_fassung – damit bleibt ein Befund "
            "auch nach einer Textheilung schließbar (21 von 57 waren es am "
            "03.11.2026 nicht). `--entscheiden` schreibt die Entscheidung, "
            "BEFUND-AKTE.md ist die Arbeitsliste mit Frist und Fassungsstand, "
            "und das Scorecard-Ticket ist eine getestete Funktion des Siegels: "
            "Es nennt die Kadenz nur, wenn F1 wirklich blockiert – nicht bei "
            "F4. Sonst ist der Alarm ein Dauerläufer (C14).",
    "C48": "Der Diff wird gegen die Git-Basis gemessen, nicht der Mensch dagegen "
           "angenommen (#1060/#1027): Am 02.11.2026 landete derselbe BNetzA-Absatz "
           "vom 02.11.2026 (#1017) per Handänderung in drei LIVE Gas-Artikeln – "
           "das Kandidaten-Publish-Gate (das nur frische Kandidaten misst) sah es "
           "nie, und das Tagesaudit meldete am 03.11.2026 zwei kritische "
           "live↔live-Überlappungen (16 bzw. 5 geteilte 7-Wort-Phrasen). "
           "Das Diff-Tor (scripts/bestand_einzigartigkeit_gate.py) vergleicht "
           "Arbeitsbaum mit Basis (pull_request.base.sha || github.event.before "
           "|| HEAD~1) und meldet NUR NEU ERZEUGTE oder VERSTÄRKTE kritische "
           "Überlappungen – Altlasten werden weder angelastet noch als Freispruch "
           "gewertet. Eine Messung, keine zweite Wahrheit: clean_body, ngrams, "
           "KRITISCH_AB (5) und aenderung_befunde kommen aus check_uniqueness "
           "(C48 fahndet nach einem lokal kopierten Literal), der Publikations-"
           "Vertrag wertet V4 fail-closed aus, und link-check.yml ruft das Tor "
           "VOR der Linkprüfung auf. Paare sind kanonisch, der eigene Slug ist "
           "nie Gegner, der leere Bestand ist ein Werkzeugfehler (fail-closed), "
           "und es gibt bewusst keinen Auto-Heiler: gemeldet, nie geschrieben.",
    "C49": "Kein Automatik-Commit verliert ein M4-Pflichtfeld (#1110): Am "
           "06.11.2026 schrieb der Gate-Heilungs-Commit des Deploy-Laufs "
           "(Content-Bot, 0b55fca) den Frontmatter-Block des Ökostrom-Artikels "
           "neu und ließ die kurzantwort fallen – der Artikel ging ohne "
           "Kurzantwort live (M4). Die Nachlauf-Wache meldet die Klasse erst "
           "NACH der Veröffentlichung und steht nicht im Deploy-Pfad. Die "
           "Pflichtfeld-Verlust-Wache (scripts/pflichtfeld_verlust_wache.py) "
           "schließt sie an der Quelle: Sie importiert die Metadaten-Wache (M4, "
           "keine zweite Pflichtliste) und post_utils (eine Naht), vergleicht "
           "Arbeitsbaum mit git show HEAD: und holt jedes verlorene Pflichtfeld "
           "BYTEGENAU aus HEAD zurück (zitieren, nicht erfinden; Body bleibt "
           "gleich). deploy.yml ruft sie als letzten Schreiber VOR dem Diff-Tor "
           "und VOR dem Content-Bot-Commit; was auch HEAD nicht trug, bleibt "
           "Redaktion/Texter und wird über werkzeugbefund ans Siegel gemeldet "
           "(C34: kein Befund friert die Live-Site ein).",
}

LABEL = {"C1": "Reihenfolge", "C2": "Bau-Grundlage", "C3": "Messkette",
         "C4": "Issue-Policy", "C5": "Nachweis-Provenienz", "C6": "Selbsttests",
         "C7": "Datenkonsistenz", "C8": "Commit-Hygiene", "C9": "Secret-Leak-Schutz",
         "C10": "Token-Broker", "C11": "Token-Lebenszyklus", "C12": "Label-Garantie",
         "C13": "Nachweis-Echtheit", "C14": "Alarm-Routing",
         "C15": "Beweis-Trockenlauf", "C16": "Wache-Herzschlag",
         "C17": "Pinterest-Duplikate", "C18": "Pflicht-Check",
         "C19": "Release-Scorecard",
         "C20": "Lesbarkeits-Tor & Deploy-Hysterese",
         "C21": "Maschinensätze",
         "C22": "Publikations-Vertrag der Schreib-Seite",
         "C23": "Zustandskanal (Besitz, Kadenz, Schließpfad)",
         "C25": "Deckung heißt Wirkung (Wirkungsprobe der Zahlen-Heiler)",
         "C26": "Ein Beleg gehört seinem Tag (Tages-Nachweis & Nachweis-Pflicht)",
         "C27": "Beweis-Ledger-Isolation (ein Testlauf fabriziert keine Beweise)",
         "C28": "Die Klasse geht dem Kanal vor (Melder-Routing der "
                "Auslieferungs-SLO)",
         "C29": "Der Schreiber prüft, was über ihn entscheidet (Geburts-Tor, "
                "Retry-Gedächtnis, Chronik-Reihenfolge, Ruinen-Heiler)",
         "C32": "Doppelte Mapping-Schluessel (Hugo-Abbruch, verdeckt fuer "
                "PyYAML) – erkennen vor dem Kurzschluss, heilen vor dem Build",
         "C30": "Eine Seite hat genau eine H1 (Quelle + Build, kein toter "
                "Zweig, Audit ohne Stichprobe)",
         # C31 ist der Robustheits-Vertrag (robustheits_gate.py) – die
         # nächste freie Nummer nach C32 ist deshalb C33.
         "C33": "Maschinen-Artefakte werden gegengelesen (kein Artefakt-"
                "Defekt sieht mehr aus wie ein leerer Vorrat)",
         # REPARATUR 10.10.2026: PR #684 hatte diesen Dict-Literal mit einer
         # Klammer ZU früh geschlossen und zwei weitere Einträge dahinter-
         # geschrieben – `governance_contract.py` war damit nicht mehr
         # importierbar (IndentationError) und das Qualitäts-Gate
         # (link-check.yml) auf main rot. Außerdem trug der neue Vertrag
         # dieselbe Haus-Nummer wie C34; zwei Einträge mit demselben
         # Schlüssel bedeuten in einem Dict-Literal, dass einer unsichtbar
         # wird. Beide Verträge stehen jetzt in EINEM Eintrag.
         "C34": "Auslieferung vor Siegel UND Blustradius eines Befunds: kein "
                "Mess-Schritt blockiert die Live-Site (Ursache benannt, Befund "
                "selbst geheilt), und ein blockierter Kandidat friert nicht die "
                "ganze Auslieferung ein (Haus-Templates aus der SSOT statt aus "
                "einer Whitelist)",
         "C36": "Die Nachsorge beweist die Kennzahl (Wirkungsnachweis der "
                "Politur, E6 rot ist heilbar, Schreiber misst vor dem "
                "Schreiben, Nachsorge-Auswahl --entwuerfe)",
         "C37": "Der Befund hat einen Schließpfad (Hashtag-Regel als eine "
                "Quelle, P8 heilt an der Quelle, Wirkung am Bestand)",
         "C35": "Meldetakt an den Ausfall (stündliche Ausfall-Erkennung, "
                "read-only-Takt, Stunden-Leiter statt 72-h-Schweigen)",
         "C38": "Werkzeug blockiert nie die Auslieferung (Blustradius-Register "
                "je Schritt, EIN Meldeweg für Werkzeugbefunde, Messkette vor "
                "jedem Messlauf, Watchdog urteilt statt zu fragen)",
         "C39": "Eine Wache ist ganz oder gar nicht (halbe Fassungen nach einer "
                "Konflikt-Auflösung: Aufrufe und Konstanten ohne Definition, "
                "Konfliktmarker, begründete und alternde Ausnahmen, "
                "merge=binary für die signierten Kerndateien)",
         "C40": "Keine Fremdmessung (die entfernte Reichweiten-Anbindung kehrt "
                "weder als Datei, Skript, Workflow-Schritt, Secret noch im "
                "gebauten Baum zurück; Ausnahmen begründet und alternd)",
         "C41": "Der Schreiber misst vor dem Schreiben (eine Garantie für alle "
                "Schreiberbahnen, SSOT-Schwelle, Tor T1–T4, ehrliche Restlücke)",
         "C42": "Jeder Gate-Schritt hat einen lebenden Erzeuger (kein Schritt ohne "
                "Quelle, keine dauerhafte „Datenlage offen“-Zeile)",
         "C43": "Ein geparktes Ziel ist kein Pin-Ziel (P10 misst die richtige "
                "Menge, P14 heilt über die SSOT, die Zielwache hat einen Fahrer)",
         "C44": "Der Vorrat endet nicht, er läuft aus (Vorlauf in Tagen, "
                "Bahn-scharfe Diagnose, Füllwort-Grenze)",
         "C45": "Frischhalte-Deckung (Bedarf aus der einen Fälligkeitsregel, "
                "Angebot aus dem echten cron, Bau rot vor Bestand)",
         "C46": "Jeder offene Fachbefund ist entscheidbar (zwei Hashes, ein "
                "Befehl, eine Akte, ein Ticket mit echter Ursache)",
          "C47": "Grammatik ist Morphologie, nicht Meinung (LT5/LT6 gegen das "
                 "Genus-Lexikon, Titel nur mit Beweis, Cover rendert danach)",
          "C48": "Diff-Tor Bestands-Einzigartigkeit (jedes Werkzeug, jeder Mensch: "
                 "geänderte Posts gegen die Git-Basis, nur NEU/VERSTÄRKT zählt, "
                 "Altlasten nie; link-check.yml, V4 im Publikations-Vertrag)",
          "C49": "Pflichtfeld-Verlust (kein Automatik-Commit verliert ein M4-"
                 "Pflichtfeld: bytegenau aus HEAD zurück, letzter Schreiber vor "
                 "Diff-Tor und Content-Bot-Commit; #1110)"}


def render_md(checks, ok_notes=()):
    lines = [
        "# 🔒 Governance-Vertrag (automatisch geprüft)",
        "",
        f"**Stand:** {datetime.date.today().isoformat()} · erzeugt von "
        "`scripts/governance_contract.py` · geprüft in `link-check.yml` (Qualitäts-Gate) "
        "und als Preflight in `premium-governance.yml`.",
        "",
        "Dieser Vertrag hält die Regeln fest, die den Dauer-Alarm aus "
        "Governance-Report #206 ermöglicht haben. Jede Verletzung ist ein Build-Fehler.",
        "",
        "## Regeln",
        "",
    ]
    # Natürliche Reihenfolge: C2 vor C10 (lexikografisch wäre C1, C10, C11, C2 …)
    for code, label in sorted(LABEL.items(), key=lambda kv: int(kv[0][1:])):
        lines.append(f"- **{code} {label}** – {RULE_TEXT.get(code, '')}")
    lines += ["", "## Befund", ""]
    if not checks:
        lines.append("🟢 Alle Verträge erfüllt.")
    else:
        lines += ["| Regel | Befund |", "|---|---|"]
        for code, msg in checks:
            lines.append(f"| {code} {LABEL.get(code, '')} | {msg} |")
    if ok_notes:
        lines += ["", "## Geprüfte Nachweise", ""]
        lines += [f"- {n}" for n in ok_notes]
    return "\n".join(lines) + "\n"


def _selftest():
    """Die Prüf-Regeln selbst mit Kunst-Workflows – sonst prüft man Ins Blaue."""
    failures = []
    good = """
      - name: Core-Web-Vitals-Wächter
        run: |
          hugo --minify > /tmp/build.log 2>&1
          python3 scripts/governance_gate.py --emit build --require-green
      - name: CWV
        run: python3 scripts/cwv_guard.py --public public/ --strict-build
      - name: emit
        run: python3 scripts/governance_gate.py --emit cwv --report CWV-REPORT.md
      - name: emit decay
        run: python3 scripts/governance_gate.py --emit decay --report DECAY-REPORT.md
      - name: emit secrets
        run: python3 scripts/secrets_age_guard.py --verify && python3 scripts/governance_gate.py --emit secrets
      - name: emit pinperf
        run: python3 scripts/governance_gate.py --emit pinperf --report PINTEREST-PERF-REPORT.md
      - name: emit clicks
        run: python3 scripts/governance_gate.py --emit clicks --report CLICK-REPORT.md
      - name: Chefredakteur-Scorecard
        run: python3 scripts/editorial_scorecard.py
      - name: decide
        run: python3 scripts/governance_gate.py --decide
      - name: issue
        run: |
          gh issue list --state open --label governance
          gh issue create --label governance
      - name: close
        run: gh issue close 1
      - name: commit
        run: |
          git add data/governance_status.json
          git add CWV-REPORT.md
"""
    if c1_ordering(good):
        failures.append(f"guter Workflow wird von C1 verworfen: {c1_ordering(good)}")
    if c2_build_not_swallowed(good):
        failures.append(f"guter Workflow wird von C2 verworfen: {c2_build_not_swallowed(good)}")
    if c4_issue_policy(good):
        failures.append(f"guter Workflow wird von C4 verworfen: {c4_issue_policy(good)}")
    if c8_commit_hygiene(good, {"ops-report.json"}):
        failures.append("guter Workflow wird von C8 verworfen")
    # --- C1: #206-Fall (Scorecard zuerst) muss gefunden werden
    bad_order = """
      - name: Chefredakteur-Scorecard
        run: python3 scripts/editorial_scorecard.py
      - name: emit cwv
        run: python3 scripts/governance_gate.py --emit cwv
"""
    if not c1_ordering(bad_order):
        failures.append("C1: Scorecard vor den Messungen wird nicht erkannt (#206-Fall)")
    # --- C2: `|| true` muss gefunden werden
    bad_build = '- name: Hugo-Build\n        run: hugo --minify > /dev/null 2>&1 || true\n'
    if not c2_build_not_swallowed(bad_build):
        failures.append("C2: verschluckter Build-Fehler bleibt unentdeckt")
    # --- C4: Issue ohne decide/close
    bad_issue = "- name: issue\n        run: github.rest.issues.create({ title: 'x' })\n"
    if len(c4_issue_policy(bad_issue)) < 2:
        failures.append("C4: Issue-Erzeugung ohne Gate/Dedupe/Close bleibt unentdeckt")
    # --- C5: Selbst-Waschen + fehlende Provenienz
    bad_rec = {"premium-governance.yml":
               "python3 scripts/secrets_age_guard.py --record-success GROQ_API_KEY || true\n"}
    res = c5_record_provenance(bad_rec, 'SECRETS = {\n    "GROQ_API_KEY": {"days": 60},\n}')
    if not any("Selbst-Waschen" in m for _, m in res):
        failures.append("C5: Selbst-Waschen im Governance-Lauf wird nicht gemeldet")
    if not any("--proof-by" in m for _, m in res):
        failures.append("C5: Nachweis ohne --proof-by wird nicht gemeldet")
    res_unknown = c5_record_provenance({"social-ai.yml":
                                        "--record-success NOPE_TOKEN --proof-by social-ai\n"},
                                        'SECRETS = {\n    "GROQ_API_KEY": {"days": 60},\n}')
    if not any("nicht in" in m for _, m in res_unknown):
        failures.append("C5: unregistriertes Secret wird nicht gemeldet")
    # --- C7: zwei Wahrheiten
    man = {"verdict": "GREEN", "generated": "2026-09-07", "build_measured": True}
    if c7_data_consistency({"CWV-REPORT.md": "## 🤖 Gesamt-Ampel: **GREEN**\n**Stand:** 2026-09-07"},
                           man):
        failures.append("C7: konsistenter Stand wird beanstandet")
    res = c7_data_consistency({"CWV-REPORT.md": "## 🤖 Gesamt-Ampel: **AMBER**\n**Stand:** 2026-09-07"},
                             man)
    if not res:
        failures.append("C7: Report ≠ Manifest bleibt unentdeckt")
    res = c7_data_consistency({"CWV-REPORT.md": "## 🤖 Gesamt-Ampel: **GREEN**\n**Stand:** 2026-09-07",
                               "EDITORIAL-SCORECARD.md": "| Core-Web-Vitals | AMBER | 🟡 |"}, man)
    if not res:
        failures.append("C7: Scorecard mit erfundener CWV-Ampel (#206) bleibt unentdeckt")
    res = c7_data_consistency({"CWV-REPORT.md": "## 🤖 Gesamt-Ampel: **GREEN**\n**Stand:** 2026-09-07",
                               "EDITORIAL-SCORECARD.md": "| Core-Web-Vitals | STALE (12d) | ⚪ |"},
                              {"verdict": "GREEN", "generated": "2026-09-07",
                               "build_measured": False})
    if res:
        failures.append(f"C7: ehrliche STALE-Kennzeichnung wird bestraft: {res}")
    # --- C8: git add auf ignorierte Datei
    res = c8_commit_hygiene("          git add ops-report.json\n", {"ops-report.json"})
    if not res:
        failures.append("C8: git add auf ignorierte Datei (#205) bleibt unentdeckt")
    if c8_commit_hygiene("          git add CWV-REPORT.md\n", set()):
        failures.append("C8: versionierter Report wird beanstandet (Ignore gilt für "
                        "getrackte Dateien nicht)")
    if c8_commit_hygiene("          git add data/x.json 2>/dev/null || true\n", set()):
        failures.append("C8: Shell-Reste werden als Pfad fehlinterpretiert")
    # --- C9: Leak-Erkennung
    res = c9_leak_wache({"X.md": "token: gsk_" + "A" * 32})
    if not res:
        failures.append("C9: Klartext-Secret im Report wird nicht erkannt")
    if c9_leak_wache({"X.md": "Pinterest-Status: ok, keine Daten"}):
        failures.append("C9: Fehlalarm bei normalem Text")
    # --- C3: fehlender Emit-Zweig
    res = c3_measure_chain_complete("- name: x\n        run: echo",
                                   'STEPS = {\n    "decay":   {"report": "x"},\n    "cwv":     {"report": "y"},\n}')
    if len(res) != 2:
        failures.append(f"C3: fehlende Emit-Zweige nur {len(res)}x gemeldet (erwartet 2)")
    # --- C10: eigene Token-Reihenfolge im Skript (der #206-Kern)
    bad_scripts = {"pinterest_dings.py":
                   'tok = os.environ.get("PINTEREST_ACCESS_TOKEN", "")\n'
                   'urllib.request.urlopen("https://api.pinterest.com/v5/boards")\n'}
    if not any(code == "C10" for code, _ in c10_token_broker(bad_scripts)):
        failures.append("C10: eigenmächtige Token-Quelle im Skript bleibt unentdeckt")
    good_scripts = {"pinterest_dings.py":
                    "import pinterest_token\n"
                    "tok = pinterest_token.get_token()\n"
                    'urllib.request.urlopen("https://api.pinterest.com/v5/boards")\n'}
    if c10_token_broker(good_scripts):
        failures.append("C10: sauberes Skript über den Broker wird beanstandet")
    if c10_token_broker({"pinterest_token.py": 'os.environ["PINTEREST_ACCESS_TOKEN"]'}):
        failures.append("C10: der Broker selbst darf nicht gegen seine eigene Regel laufen")
    # --- C11: fehlender/halber Erneuerungslauf
    if not c11_token_lifecycle({}):
        failures.append("C11: fehlender Token-Erneuerungslauf bleibt unentdeckt")
    halb = {".github/workflows/pinterest-token.yml":
            "on:\n  workflow_dispatch: {}\nsteps:\n  - run: python3 scripts/pinterest_token.py --status\n"}
    res = c11_token_lifecycle(halb)
    if len(res) < 4:
        failures.append(f"C11: unvollständiger Erneuerungslauf nur {len(res)}x gemeldet")
    voll = {".github/workflows/pinterest-token.yml":
            "on:\n  schedule:\n    - cron: \"40 2 * * *\"\n"
            "steps:\n  - run: python3 scripts/pinterest_token.py --selftest\n"
            "  - run: python3 scripts/pinterest_token.py --refresh\n"
            "  - run: git add data/pinterest_tokens.enc\n"
            "  - run: gh issue close 1\n"}
    if c11_token_lifecycle(voll):
        failures.append(f"C11: vollständiger Erneuerungslauf wird beanstandet: {c11_token_lifecycle(voll)}")
    # --- C12: Issue-Label ohne Anlegen (Ursache #209)
    bad_label = {"x.yml": 'run: gh issue create --title "T" --label pinterest --body "b"\n'}
    if not any(code == "C12" for code, _ in c12_label_guarantee(bad_label)):
        failures.append("C12: Issue-Label ohne `gh label create` bleibt unentdeckt (#209)")
    good_label = {"x.yml": 'run: |\n  gh label create pinterest --force\n'
                           '  gh issue create --title "T" --label pinterest --body "b"\n'}
    if c12_label_guarantee(good_label):
        failures.append("C12: abgesicherter Melder wird beanstandet")
    var_label = {"x.yml": 'env:\n  L: gov\nrun: |\n  gh label create "$L" --force\n'
                          '  gh issue create --label "$L" --body b\n'}
    if c12_label_guarantee(var_label):
        failures.append("C12: Label über Variable wird fälschlich beanstandet")
    js_label = {"x.yml": "issues.createLabel({name:'auto-report'})\n"
                         "issues.create({labels: ['auto-report']})\n"}
    if c12_label_guarantee(js_label):
        failures.append("C12: github-script mit createLabel wird beanstandet")
    kommentar = {"x.yml": "# Beispiel: gh issue create --label demo\njobs: {}\n"}
    if c12_label_guarantee(kommentar):
        failures.append("C12: Beispiel im Kommentar wird als echter Melder gezählt")
    # --- C13: Nachweis ohne Live-Probe (Ursache #219)
    no_probe = {".github/workflows/x.yml":
                "run: |\n  python3 scripts/secrets_age_guard.py --verify-only PINTEREST_ACCESS_TOKEN --quiet\n"}
    if not any(code == "C13" for code, _ in c13_proof_integrity(no_probe)):
        failures.append("C13: `--verify-only` ohne `--verify` bleibt unentdeckt (#219)")
    with_probe = {".github/workflows/x.yml":
                  "run: |\n  python3 scripts/secrets_age_guard.py --verify --verify-only PINTEREST_ACCESS_TOKEN \\\n    --quiet\n"}
    if c13_proof_integrity(with_probe):
        failures.append(f"C13: echter Nachweis wird beanstandet: {c13_proof_integrity(with_probe)}")
    fake_wache = {".github/workflows/pinterest-ai.yml": "env:\n  PINTEREST_TOKEN_WACHE: \"1\"\n"}
    if not c13_proof_integrity(fake_wache):
        failures.append("C13: zweiter Rotierer bleibt unentdeckt")
    no_flag = {f".github/workflows/{TOKEN_WORKFLOW}": "env:\n  X: y\n"}
    if not c13_proof_integrity(no_flag):
        failures.append("C13: Token-Wache ohne Wache-Flag bleibt unentdeckt")
    good_flag = {f".github/workflows/{TOKEN_WORKFLOW}": "env:\n  PINTEREST_TOKEN_WACHE: \"1\"\n"}
    if c13_proof_integrity(good_flag):
        failures.append("C13: korrekt markierte Token-Wache wird beanstandet")
    bad_scope = 'DEFAULT_SCOPES = "boards:read,pins:write,read_ads"\n'
    if not any("read_ads" in msg or "user_accounts" in msg
               for _, msg in c13_proof_integrity({}, auth_text=bad_scope)):
        failures.append("C13: ungültiger Scope `read_ads` / fehlender Profil-Scope bleibt unentdeckt")
    good_scope = 'DEFAULT_SCOPES = "boards:read,boards:write,pins:read,pins:write,user_accounts:read"\n'
    if c13_proof_integrity({}, auth_text=good_scope):
        failures.append("C13: korrekte v5-Scopes werden beanstandet")
    # --- C14: Alarm ohne Besitzer/Schließpfad (Ursache #272)
    bad_wf = {".github/workflows/bot-watchdog.yml":
              "run: |\n  gh issue create --label bot-watchdog --title \"Alarm\" --body \"x\"\n"}
    if not any(code == "C14" for code, _ in c14_alarm_routing(bad_wf, {})):
        failures.append("C14: Melde-Logik im YAML statt im Router bleibt unentdeckt (#272)")
    good_wf = {".github/workflows/bot-watchdog.yml":
               "run: |\n  python3 scripts/bot_watchdog.py --route\n"}
    router_src = _read(os.path.join(BLOG_DIR, "scripts", "alert_router.py"))
    watchdog_src = _read(os.path.join(BLOG_DIR, "scripts", "bot_watchdog.py"))
    if not router_src or not watchdog_src:
        failures.append("C14: Router oder Watchdog nicht lesbar – Vertrag nicht prüfbar")
    else:
        res = c14_alarm_routing(good_wf, {"alert_router.py": router_src,
                                          "bot_watchdog.py": watchdog_src})
        if res:
            failures.append(f"C14: sauberes Routing wird beanstandet: {res}")
    if not c14_alarm_routing({}, {}):
        failures.append("C14: fehlender Router (kein Besitz, kein Schließpfad) bleibt unentdeckt (#272)")

    # --- LABEL/Regeltext-Deckung: jede Regel ist erklärt (Doku gehört zum Vertrag)
    for code in LABEL:
        if code not in RULE_TEXT or len(RULE_TEXT[code]) < 40:
            failures.append(f"{code} ohne richtigen Regeltext")
    if "C1" not in LABEL or "C13" not in LABEL or "C18" not in LABEL:
        failures.append("Regel-Codes nicht vollständig gelabelt")
    if set(RULE_TEXT) != set(LABEL):
        failures.append(f"Regeltext und Label decken sich nicht: {sorted(set(RULE_TEXT) ^ set(LABEL))}")
    # C15: Beweisen ist nicht Heilen (Kunst-Skripte, der reale Bestand bleibt unbeteiligt)
    nacktt = 'import sys\nfor a in sys.argv:\n    pass\nopen("x", "w").write("1")\n'
    fund = c15_proof_not_healing({"fix_spaces.py": nacktt},
                                 {"a.yml": "run: python3 scripts/fix_spaces.py\n"})
    if not [f for f in fund if "keinen `--selftest`" in f[1]]:
        failures.append("C15 findet einen Nacktheiler ohne Beweispfad nicht.")
    fund = c15_proof_not_healing({"fix_spaces.py": nacktt},
                                 {"a.yml": "run: python3 scripts/fix_spaces.py --fix\n"})
    if [f for f in fund if "Kontrollauftrag" in f[1]]:
        failures.append("C15 meldet einen Heilauftrag als Kontrollauftrag.")
    sicher = (nacktt + 'if "--selftest" in sys.argv:\n    raise SystemExit\n'
              'def trocken(argv):\n    return True\n')
    if c15_proof_not_healing({"fix_spaces.py": sicher},
                             {"a.yml": "run: python3 scripts/fix_spaces.py\n"}):
        failures.append("C15 meldet einen ausgewiesenen Trockenlauf als Fehler.")
    leiter = 'import sys\nDO_FIX = "--fix" in sys.argv\nkinder_args("x")\n'
    if not [f for f in c15_proof_not_healing({"blog_doctor.py": leiter}, {}) if "weiter" in f[1]]:
        failures.append("C15 laesst einen Kettenleiter durch, der --fix im Selbsttest weitergibt.")
    # --- C16: Wache-Herzschlag (Lebenszeichen ≠ Befund, Ursache #281)
    guter_watchdog = ('def workflow_run_evidence(wf, hours=30):\n'
                      '    return 0, 0, 0, ""\n'
                      'AFFILIATE_STATE_ESCALATE_HOURS = 54\n')
    gute_liste = ("STATE_ONLY='^(docs/.*|\\.affiliate_integrity_state\\.json|"
                  "[A-Za-z0-9._-]+\\.md)$'\n")
    if c16_heartbeat(gute_liste, {"bot_watchdog.py": guter_watchdog}):
        failures.append("C16: sauberer Herzschlag-Aufbau wird beanstandet: "
                        f"{c16_heartbeat(gute_liste, {'bot_watchdog.py': guter_watchdog})}")
    # (a) Frische ohne Lauf-Evidenz / ohne Eskalationsgrenze
    ohne_evidenz = "AFFILIATE_STATE_ESCALATE_HOURS = 54\n"
    if not [f for f in c16_heartbeat(gute_liste, {"bot_watchdog.py": ohne_evidenz})
            if "Lauf-Evidenz" in f[1]]:
        failures.append("C16: fehlende Lauf-Evidenz im Watchdog bleibt unentdeckt (#281).")
    ohne_grenze = "def workflow_run_evidence(wf, hours=30):\n    return 0\n"
    if not [f for f in c16_heartbeat(gute_liste, {"bot_watchdog.py": ohne_grenze})
            if "Eskalationsgrenze" in f[1]]:
        failures.append("C16: fehlende Eskalationsgrenze bleibt unentdeckt.")
    # (b) Lebenszeichen würde deployen / Site-Pfad würde übersprungen
    if not [f for f in c16_heartbeat("STATE_ONLY='^(docs/.*)$'\n",
                                     {"bot_watchdog.py": guter_watchdog})
            if "Lebenszeichen" in f[1]]:
        failures.append("C16: Lebenszeichen-Pfad außerhalb der Negativliste bleibt unentdeckt.")
    site_uebersprungen = ("STATE_ONLY='^(content/.*|docs/.*|\\.affiliate_integrity_state"
                          "\\.json)$'\n")
    if not [f for f in c16_heartbeat(site_uebersprungen, {"bot_watchdog.py": guter_watchdog})
            if "Site-Pfad" in f[1]]:
        failures.append("C16: Site-Pfad in der Negativliste bleibt unentdeckt.")
    if not [f for f in c16_heartbeat("jobs: {}\n", {"bot_watchdog.py": guter_watchdog})
            if "Negativliste" in f[1]]:
        failures.append("C16: fehlende Negativliste bleibt unentdeckt.")
    if not c16_heartbeat(gute_liste, {}):
        failures.append("C16: fehlender Watchdog bleibt unentdeckt.")
    if "affiliate_integrity_gate.py" not in GUARDS:
        failures.append("C16: Gate-Selbsttest läuft nicht in der Governance (GUARDS).")
    # --- C18: Pflicht-Check-Vertrag (Kunst-Workflows; der echte steht in den Unittests)
    wf_pfad = f".github/workflows/{PFLICHT_CHECK_WORKFLOW}"
    gutes_gate = (
        "name: Integritäts-Lock (PR-Gate)\n\non:\n  pull_request:\n    branches: [main]\n"
        "  workflow_dispatch: {}\n\npermissions:\n  contents: read\n\njobs:\n  lock:\n"
        f"    name: {PFLICHT_CHECK_NAME}\n    runs-on: ubuntu-latest\n    steps:\n"
        "      - uses: actions/checkout@v4\n"
        "      - name: Siegel prüfen\n        run: python3 scripts/integrity_guard.py --gate\n"
        "      - name: Branch-Schutz prüfen\n"
        f"        run: python3 scripts/{PFLICHT_CHECK_WACHE}\n")
    if c18_pflicht_check({wf_pfad: gutes_gate}):
        failures.append(f"C18: sauberes Gate wird beanstandet: {c18_pflicht_check({wf_pfad: gutes_gate})}")
    if pflichtcheck_name_aus_workflow(gutes_gate) != PFLICHT_CHECK_NAME:
        failures.append("C18: Anzeigename wird nicht aus der Workflow-Datei gelesen.")
    if not c18_pflicht_check({}):
        failures.append("C18: fehlender Gate-Workflow bleibt unentdeckt.")
    # (a) der Ausgangsbefund: Job ohne Anzeigename meldet sich als Job-ID „lock"
    ohne_namen = gutes_gate.replace(f"    name: {PFLICHT_CHECK_NAME}\n", "")
    fund = c18_pflicht_check({wf_pfad: ohne_namen})
    if not [f for f in fund if "`lock`" in f[1] and PFLICHT_CHECK_NAME in f[1]]:
        failures.append("C18: Job ohne Anzeigename (meldet sich als `lock`) bleibt unentdeckt.")
    if pflichtcheck_name_aus_workflow(ohne_namen) != "lock":
        failures.append("C18: ohne Anzeigename muss die Job-ID als Check-Name gelten.")
    # (b) Umbenennung ohne Vertrag
    umbenannt = gutes_gate.replace(PFLICHT_CHECK_NAME, "Siegel-Check")
    if not [f for f in c18_pflicht_check({wf_pfad: umbenannt}) if "Siegel-Check" in f[1]]:
        failures.append("C18: umbenannter Pflicht-Check bleibt unentdeckt (main würde einfrieren).")
    # (c) Pfadfilter – der Workflow startet nicht, GitHub wartet ewig
    mit_pfaden = gutes_gate.replace("    branches: [main]\n",
                                    "    branches: [main]\n    paths:\n      - 'scripts/**'\n")
    if not [f for f in c18_pflicht_check({wf_pfad: mit_pfaden}) if "paths" in f[1]]:
        failures.append("C18: paths-Filter am Pflicht-Check bleibt unentdeckt.")
    # (d) falscher Zweig / kein PR-Trigger
    anderer_zweig = gutes_gate.replace("branches: [main]", "branches: [release]")
    if not [f for f in c18_pflicht_check({wf_pfad: anderer_zweig}) if "`main`" in f[1]]:
        failures.append("C18: PR-Trigger ohne main bleibt unentdeckt.")
    nur_push = gutes_gate.replace("  pull_request:\n    branches: [main]\n",
                                  "  push:\n    branches: [main]\n")
    if not [f for f in c18_pflicht_check({wf_pfad: nur_push}) if "pull_request" in f[1]]:
        failures.append("C18: fehlender pull_request-Trigger bleibt unentdeckt.")
    # (e) Scheingrün: if am Job, continue-on-error am Gate-Schritt, Gate-Schritt fehlt
    mit_if = gutes_gate.replace("    runs-on: ubuntu-latest\n",
                                "    if: github.actor != 'dependabot[bot]'\n    runs-on: ubuntu-latest\n")
    if not [f for f in c18_pflicht_check({wf_pfad: mit_if}) if "`if:`" in f[1]]:
        failures.append("C18: if-Bedingung am Pflicht-Check bleibt unentdeckt (Scheingrün).")
    verschluckt = gutes_gate.replace("      - name: Siegel prüfen\n",
                                     "      - name: Siegel prüfen\n        continue-on-error: true\n")
    if not [f for f in c18_pflicht_check({wf_pfad: verschluckt}) if "continue-on-error" in f[1]]:
        failures.append("C18: continue-on-error am Gate-Schritt bleibt unentdeckt.")
    ohne_gate = gutes_gate.replace("python3 scripts/integrity_guard.py --gate",
                                   "python3 scripts/integrity_guard.py --selftest")
    if not [f for f in c18_pflicht_check({wf_pfad: ohne_gate}) if "--gate" in f[1]]:
        failures.append("C18: Pflicht-Check ohne Gate-Aufruf bleibt unentdeckt.")
    # (f) Schreibrechte, fehlende Live-Wache
    schreibend = gutes_gate.replace("  contents: read\n", "  contents: write\n")
    if not [f for f in c18_pflicht_check({wf_pfad: schreibend}) if "Schreibrechte" in f[1]]:
        failures.append("C18: Schreibrechte am Gate bleiben unentdeckt.")
    ohne_wache = gutes_gate.replace(f"      - name: Branch-Schutz prüfen\n"
                                    f"        run: python3 scripts/{PFLICHT_CHECK_WACHE}\n", "")
    if not [f for f in c18_pflicht_check({wf_pfad: ohne_wache}) if PFLICHT_CHECK_WACHE in f[1]]:
        failures.append("C18: Gate ohne Live-Wache des Branch-Schutzes bleibt unentdeckt.")
    # Kommentare mit niedrigerer Einrückung dürfen einen Job-Block nicht beenden
    kommentiert = gutes_gate.replace("    runs-on: ubuntu-latest\n",
                                     "# Kommentar am linken Rand\n    runs-on: ubuntu-latest\n")
    if c18_pflicht_check({wf_pfad: kommentiert}):
        failures.append("C18: Kommentar am linken Rand zerreißt den Job-Block.")
    if PFLICHT_CHECK_WACHE not in GUARDS:
        failures.append("C18: Live-Wache steht nicht im vertraglichen Minimum (GUARDS).")
    # --- C18-Zusatz: dokumentierter Dauerzustand (20.09.2026, Option B) -----------
    def _dauer(**anderungen):
        z = dict(PFLICHT_CHECK_DAUERZUSTAND)
        z.update(anderungen)
        return z
    wache_ok = ('if "PFLICHT_CHECK_DAUERZUSTAND" not in zustand: pass\n'
                'ap.add_argument("--strict", action="store_true")\n')
    runbook_ok = "## " + str(PFLICHT_CHECK_DAUERZUSTAND.get("runbook_abschnitt")) + "\nText\n"
    if c18_dauerzustand(None, wache_ok, runbook_ok):
        failures.append("C18: fehlende Dauerzustand-Erklärung wird beanstandet "
                        "(ohne Erklärung muss die Wache hart rot melden – das ist kein Befund).")
    if c18_dauerzustand(_dauer(), wache_ok, runbook_ok):
        failures.append(f"C18: die hinterlegte Dauerzustand-Erklärung ist unvollständig oder "
                        f"unerklärt: {c18_dauerzustand(_dauer(), wache_ok, runbook_ok)}")
    for feld, erwartung in (("check", "Siegel-Anders"), ("branch", "develop"),
                            ("urteil_erwartet", "NICHT_PRUEFBAR"),
                            ("pruefung_bis", "31.12.2026"),
                            ("festgestellt", "2026-13-45")):
        fund = c18_dauerzustand(_dauer(**{feld: erwartung}), wache_ok, runbook_ok)
        if not fund:
            failures.append(f"C18: Dauerzustand mit `{feld}: {erwartung!r}` bleibt unbeanstandet "
                            f"(Erklärung würde ins Leere greifen).")
    if not [f for f in c18_dauerzustand(_dauer(pruefung_bis="2026-06-30"), wache_ok, runbook_ok)
            if "≤" in f[1]]:
        failures.append("C18: Frist vor dem Feststellungsdatum bleibt unbeanstandet.")
    if c18_dauerzustand(_dauer(pruefung_bis="2026-09-21"), wache_ok, runbook_ok):
        failures.append("C18: eine abgelaufene Frist ist im Vertrag KEIN Befund – die Uhr-Probe "
                        "(C6) würde den Selbsttest sonst je nach Kalendertag kippen.")
    if c18_dauerzustand(_dauer(), "", ""):
        failures.append("C18: unbrauchbare Wachen-/Runbook-Texte erfinden Befunde "
                        "(fehlende Einsicht ist keine Verletzung – C15-Maß).")
    if not c18_dauerzustand(_dauer(belege={"x": "war schon immer so"}), wache_ok, runbook_ok):
        failures.append("C18: Dauerzustand ohne brauchbare Belege bleibt unbeanstandet.")
    if not c18_dauerzustand(_dauer(belege={"x": "Regeln vor Ort geprüft, alle Rulesets lesen"
                                                  " nichts verlangt"}), wache_ok, runbook_ok):
        failures.append("C18: Belege ohne Issue-/PR-Nummer bleiben unbeanstandet "
                        "(Nachprüfbarkeit in sechs Monaten wäre erfunden).")
    if not c18_dauerzustand(_dauer(), 'ap.add_argument("--strict", action="store_true")\n',
                            runbook_ok):
        failures.append("C18: Dauerzustand-Erklärung ohne Verdrahtung in der Wache bleibt "
                        "unbeanstandet (totes Konfigurationsstück).")
    if not c18_dauerzustand(_dauer(), 'PFLICHT_CHECK_DAUERZUSTAND\n', runbook_ok):
        failures.append("C18: Dauerzustand ohne `--strict`-Ausweg bleibt unbeanstandet "
                        "(das wäre Scheingrün auf Dauer).")
    if not c18_dauerzustand(_dauer(), wache_ok, "anderer Text"):
        failures.append("C18: Runbook-Abschnitt der Dauerzustand-Erklärung fehlt, meldet nicht.")
    # --- C19: Release-Scorecard – die SSOT der Produktionswahrheit ---------------
    echtes_script = {RELEASE_ENGINE: _read(os.path.join(BLOG_DIR, "scripts", RELEASE_ENGINE))}
    if c19_release_ssot(echtes_script):
        failures.append(f"C19: der echte Zustand wird beanstandet: "
                        f"{c19_release_ssot(echtes_script)}")
    if not c19_release_ssot({}):
        failures.append("C19: fehlende Engine bleibt unentdeckt.")
    # --- C22: Publikations-Vertrag der Schreib-Seite (WF-54C4/#607, 07.10.2026)
    echte = {name: _read(os.path.join(BLOG_DIR, "scripts", name))
             for name in ("publikations_vertrag.py", "redaktions_standard.py",
                          "publish_gate.py")}
    if c22_publikations_vertrag(echte):
        failures.append(f"C22: der echte Zustand wird beanstandet: "
                        f"{c22_publikations_vertrag(echte)}")
    # (a) Schreiber ohne Vertrag: genau die Lücke, die #607 möglich machte.
    ohne_import = dict(echte, **{"redaktions_standard.py":
                                 echte["redaktions_standard.py"].replace(
                                     "from publikations_vertrag import", "import xyz")})
    if not [f for f in c22_publikations_vertrag(ohne_import) if "importiert" in f[1]]:
        failures.append("C22: loser Schreiber ohne Vertrags-Import bleibt unentdeckt (#607).")
    # (b) Aufruf entfernt / Bypass: `_vertrag_gruende` wird nicht mehr aufgerufen.
    ohne_aufruf = dict(echte, **{"redaktions_standard.py":
                                 echte["redaktions_standard.py"].replace(
                                     "vertrag = _vertrag_gruende(a, neu)",
                                     "vertrag = []  # Vertrag umgangen")})
    if not [f for f in c22_publikations_vertrag(ohne_aufruf) if "_vertrag_gruende" in f[1]]:
        failures.append("C22: umgangener Vertragsaufruf bleibt unentdeckt.")
    # (c) Schwelle kopiert statt importiert (zweiter Maßstab, Lehre #585).
    kopiert = dict(echte, **{"publikations_vertrag.py":
                             "NEW_FLESCH_MIN = 60.0\n" + echte["publikations_vertrag.py"]})
    if not [f for f in c22_publikations_vertrag(kopiert) if "SSOT" in f[1]]:
        failures.append("C22: kopierte Flesch-Schwelle bleibt unentdeckt (zweite Wahrheit).")
    # (d) Schreiber und Gate kennen verschiedene harte Regeln.
    eigene_regeln = dict(echte, **{"publikations_vertrag.py":
                                   echte["publikations_vertrag.py"].replace(
                                       "publish_gate.HARTE_REGELN", "EIGENE_REGELN")})
    if not [f for f in c22_publikations_vertrag(eigene_regeln) if "HARTE_REGELN" in f[1]]:
        failures.append("C22: eigene Regelliste statt Gate-SSOT bleibt unentdeckt (#607).")
    # (e) Vorfall-Material fehlt: Ohne den echten Text prüft der Vertrag gegen
    #     Nachbauten – dann verschwindet der Beweis mit dem nächsten Refactoring.
    if not [f for f in c22_publikations_vertrag(echte, root=os.path.join(BLOG_DIR, "nix"))
            if "wf54c4" in f[1]]:
        failures.append("C22: fehlende Vorfall-Fixtures bleiben unentdeckt.")
    blind = {RELEASE_ENGINE: "print('hallo')"}
    if not [f for f in c19_release_ssot(blind) if "Collector" in f[1] or "DRY_RUN" in f[1]]:
        failures.append("C19: eine Engine ohne Publish-Gate-Collectoren und ohne "
                        "Beweislauf-Erzwingung bleibt unentdeckt (zweite Messregel).")
    # --- C23: Zustandskanal (WF-1F8C #608, 07.10.2026) --------------------------
    # Der Kanal gehört seiner Messung: tägliche Kadenz, eine Kalenderquelle,
    # Schließpfad nur durch Messung, Wiederöffnen nach rotem Schließen.
    echte_waechter = {name: _read(os.path.join(BLOG_DIR, "scripts", name))
                      for name in ("engine_issue.py", "cadence_guard.py",
                                   "publication_check.py")}
    wflows_echt = {}
    for pfad in sorted(glob.glob(os.path.join(BLOG_DIR, ".github", "workflows", "*.yml"))):
        wflows_echt[pfad] = _read(pfad)
    if c23_zustandskanal(echte_waechter, wflows_echt):
        failures.append(f"C23: der echte Zustand wird beanstandet: "
                        f"{c23_zustandskanal(echte_waechter, wflows_echt)}")
    # (a) Ruhetag-Sprung zurückgebaut: genau die Lücke, die #608 möglich machte.
    mit_sprung = dict(echte_waechter, **{
        "engine_issue.py": echte_waechter["engine_issue.py"].replace(
            "    heute = dt.datetime.now(dt.timezone.utc).date()",
            "    heute = dt.datetime.now(dt.timezone.utc).date()\n"
            "    if heute.weekday() not in cg.PUBLICATION_DAYS:\n"
            "        print(\"Kein Publikationstag – Defizit-Wache übersprungen.\")\n"
            "        return 0")})
    if not [f for f in c23_zustandskanal(mit_sprung, wflows_echt)
            if "Ruhetage" in f[1]]:
        failures.append("C23: ein wieder eingebauter Ruhetag-Sprung bleibt unentdeckt (#608).")
    # (b) Zweiter Kalender: der Melder bestimmt seinen Tag selbst.
    eigene_uhr = dict(echte_waechter, **{
        "engine_issue.py": echte_waechter["engine_issue.py"].replace(
            "cg.letzter_publikationstag(heute)", "heute")})
    if not [f for f in c23_zustandskanal(eigene_uhr, wflows_echt)
            if "Kalender" in f[1] or "letzter_publikationstag" in f[1]]:
        failures.append("C23: ein zweiter Kalender im Melder bleibt unentdeckt (#608).")
    # (c) Wiederöffnen entfernt: ein Merge könnte den Zustand dann endgültig schließen.
    ohne_reopen = dict(echte_waechter, **{
        "engine_issue.py": echte_waechter["engine_issue.py"].replace(
            "wieder_oeffnen", "ignorieren")})
    if not [f for f in c23_zustandskanal(ohne_reopen, wflows_echt)
            if "wieder" in f[1].lower() or "Wieder" in f[1]]:
        failures.append("C23: ein fehlender Wiederöffnen-Pfad bleibt unentdeckt (#608).")
    # (d) Der tägliche Beleg verschwindet aus der Produktions-Wache.
    ohne_beleg = dict(wflows_echt, **{
        os.path.join(BLOG_DIR, ".github", "workflows", "produktions-wache.yml"):
            wflows_echt[os.path.join(BLOG_DIR, ".github", "workflows",
                                     "produktions-wache.yml")].replace(
                "engine_issue.py --deficit", "# Beleg entfernt")})
    if not [f for f in c23_zustandskanal(echte_waechter, ohne_beleg)
            if "Ruhetagen" in f[1]]:
        failures.append("C23: ein fehlender Tagesbeleg bleibt unentdeckt – an "
                        "Ruhetagen entstünde wieder #608.")
    # (e) Identität (Marker/Label) verändert: die Dedupe des Alertings erblindet.
    fremder_marker = dict(echte_waechter, **{
        "engine_issue.py": echte_waechter["engine_issue.py"].replace(
            "<!-- engine-deficit-id: tagesdefizit -->", "<!-- irgendwas -->")})
    if not [f for f in c23_zustandskanal(fremder_marker, wflows_echt)
            if "Marker" in f[1]]:
        failures.append("C23: ein veränderter Fachkanal-Marker bleibt unentdeckt "
                        "(die Stummschaltung aus #602 würde blind).")
    # (f) Kalender-SSOT in cadence_guard entfernt: alle Melder müssten raten.
    ohne_ssot = dict(echte_waechter, **{
        "cadence_guard.py": echte_waechter["cadence_guard.py"].replace(
            "def letzter_publikationstag(", "def _entfernt(")})
    if not [f for f in c23_zustandskanal(ohne_ssot, wflows_echt)
            if "letzter_publikationstag" in f[1]]:
        failures.append("C23: eine entfernte Kalender-SSOT bleibt unentdeckt.")
    # --- C25: Deckung heißt Wirkung (WACHE-609, 07.10.2026) ---------------
    # Von hier an prüft der SELFTEST die Regel mit Kunstbefunden: erst der
    # echte Baum (muss still bleiben), dann drei Sabotagen, die je genau
    # einen Zweig von c25_deckung_wirkung treffen müssen.
    echte_wirkung = {name: _read(os.path.join(BLOG_DIR, "scripts", name))
                     for name in ("reserve_healer_coverage.py",
                                  "reserve_finisher.py", "lesbarkeit_heiler.py")}
    if c25_deckung_wirkung(echte_wirkung):
        failures.append(f"C25: der echte Zustand wird beanstandet: "
                        f"{c25_deckung_wirkung(echte_wirkung)}")
    # (a) Wirkungsproben aus der Deckungs-Wache entfernt: die Deckung wäre
    #     wieder ein Name ohne Nachweis – genau der Zustand vor #609.
    ohne_proben = dict(echte_wirkung, **{
        "reserve_healer_coverage.py":
            echte_wirkung["reserve_healer_coverage.py"].replace(
                "WIRKUNGS_PROBEN", "WIRKUNGSTABELLE").replace(
                "def wirkungsdeckung(", "def _wirkungsdeckung_entfernt(")})
    if not [f for f in c25_deckung_wirkung(ohne_proben)
            if "Wirkungsproben" in f[1] or "Wirkungs" in f[1]]:
        failures.append("C25: entfernte Wirkungsproben bleiben unentdeckt (#609).")
    # (b) Schwelle kopiert statt importiert: zweite Wahrheit im Heiler (#585).
    kopiert = dict(echte_wirkung, **{
        "lesbarkeit_heiler.py": "NEW_FLESCH_MIN = 60.0\n"
                                + echte_wirkung["lesbarkeit_heiler.py"]})
    if not [f for f in c25_deckung_wirkung(kopiert) if "Wahrheit" in f[1]]:
        failures.append("C25: kopierte Flesch-Schwelle im Heiler bleibt "
                        "unentdeckt (#585).")
    # (c) Heiler aus der Reserve-Kette entfernt: das Tor wäre unerreichbar.
    ohne_kette = dict(echte_wirkung, **{
        "reserve_finisher.py": echte_wirkung["reserve_finisher.py"].replace(
            '("lesbarkeit_heiler.py"', '("x_lesbarkeit_heiler.py"')})
    if not [f for f in c25_deckung_wirkung(ohne_kette) if "HEALER_CHAIN" in f[1]]:
        failures.append("C25: ein aus der Kette entfernter Wirkungs-Heiler "
                        "bleibt unentdeckt (#609).")
    # --- C26: Ein Beleg gehört seinem Tag (WF-54C4 #610, 07.10.2026) ------
    echte_tagesakte = {name: _read(os.path.join(BLOG_DIR, "scripts", name))
                       for name in ("publication_incident.py",
                                    "publication_check.py",
                                    "publication_release.py", "reserve_pool.py",
                                    "reserve_custody.py", "reserve_janitor.py")}
    if c26_beleg_je_tag(echte_tagesakte, wflows_echt):
        failures.append(f"C26: der echte Zustand wird beanstandet: "
                        f"{c26_beleg_je_tag(echte_tagesakte, wflows_echt)}")
    # (a) Der Schließpfad wird wieder tagesblind (genau der Zustand vor #610).
    tagesblind = dict(echte_tagesakte, **{
        "publication_incident.py": echte_tagesakte["publication_incident.py"]
        .replace("if urteil in ('schliessen', 'quittung'):",
                 "if True:  # Tagesbindung umgangen")})
    if not [f for f in c26_beleg_je_tag(tagesblind, wflows_echt)
            if "Tages-Entscheidung" in f[1]]:
        failures.append("C26: ein tagesblinder Schließpfad bleibt unentdeckt "
                        "(#610).")
    # (b) Der tagesgenaue Beleg verschwindet – der generische überschreibt.
    ohne_tag = dict(echte_tagesakte, **{
        "publication_check.py": echte_tagesakte["publication_check.py"]
        .replace("publication-receipt-", "receipt-").replace(
            "def beleg_schreiben(", "def _beleg_entfernt(")})
    if not [f for f in c26_beleg_je_tag(ohne_tag, wflows_echt)
            if "tagesgenauen Beleg" in f[1]]:
        failures.append("C26: ein fehlender Tagesbeleg bleibt unentdeckt "
                        "(#610).")
    # (c) Die Nachweis-Pflicht in der Sichtung wird entfernt.
    ohne_nachweis = dict(echte_tagesakte, **{
        "reserve_custody.py": echte_tagesakte["reserve_custody.py"]
        .replace("ruecklaeufer_ohne_nachweis", "ruecklaeufer_wie_immer")})
    if not [f for f in c26_beleg_je_tag(ohne_nachweis, wflows_echt)
            if "eigenen Zustand" in f[1]]:
        failures.append("C26: eine entfernte Nachweis-Pflicht bleibt unentdeckt "
                        "(#610).")
    # (d) Der Rückweg aus dem Janitor wird entfernt (Löschen ohne Beweis).
    ohne_rueckweg = dict(echte_tagesakte, **{
        "reserve_janitor.py": echte_tagesakte["reserve_janitor.py"]
        .replace("zurueck_in_den_pool(", "_zurueck_entfernt(")})
    if not [f for f in c26_beleg_je_tag(ohne_rueckweg, wflows_echt)
            if "Löschen ohne Beweis" in f[1] or "nicht zurück" in f[1]]:
        failures.append("C26: ein entfernter Rückweg im Janitor bleibt "
                        "unentdeckt (#610).")
    # (e) Das Artefakt des Tagesbelegs fällt aus dem Workflow.
    wflows_ohne_beleg = dict(wflows_echt)
    for pfad in list(wflows_ohne_beleg):
        if os.path.basename(pfad) == "publication-delivery.yml":
            wflows_ohne_beleg[pfad] = wflows_ohne_beleg[pfad].replace(
                "publication-receipt*.json", "publication-receipt.json")
    if not [f for f in c26_beleg_je_tag(echte_tagesakte, wflows_ohne_beleg)
            if "Artefakt" in f[1]]:
        failures.append("C26: ein fehlendes Tages-Artefakt bleibt unentdeckt "
                        "(#610).")
    # --- C27: Beweisen ist nicht Fabrizieren (Nebenbefund #610, 07.10.2026) --
    echte_ledgerakte = {name: _read(os.path.join(BLOG_DIR, "scripts", name))
                        for name in ("audit_log.py", "repo_isolation.py")}
    if c27_ledger_isolation(echte_ledgerakte, wflows_echt):
        failures.append(f"C27: der echte Zustand wird beanstandet: "
                        f"{c27_ledger_isolation(echte_ledgerakte, wflows_echt)}")
    # (a) Der Engpass verliert die Umlenkung – der Zustand vor dem 07.10.2026.
    ohne_umlenkung = dict(echte_ledgerakte, **{
        "audit_log.py": echte_ledgerakte["audit_log.py"]
        .replace("FFC_AUDIT_DIR", "FFC_AUDIT_XXX")})
    if not [f for f in c27_ledger_isolation(ohne_umlenkung, wflows_echt)
            if "FFC_AUDIT_DIR" in f[1]]:
        failures.append("C27: ein Engpass ohne FFC_AUDIT_DIR bleibt unentdeckt "
                        "(Nebenbefund #610).")
    # (b) log_event() schreibt wieder fest ins Repo – Umlenkung wirkungslos.
    fest_verdrahtet = dict(echte_ledgerakte, **{
        "audit_log.py": echte_ledgerakte["audit_log.py"]
        .replace("audit_verzeichnis()", "AUDIT_DIR")})
    if not [f for f in c27_ledger_isolation(fest_verdrahtet, wflows_echt)
            if "wirkungslos" in f[1]]:
        failures.append("C27: ein fest verdrahteter Schreibpfad bleibt "
                        "unentdeckt (Nebenbefund #610).")
    # (c) SCHEIN-SICHERHEIT: Der Rückfall auf data/audit verschwindet. Diese
    #     „Isolation" wäre eine Abschaltung des Betriebs-Ledgers – sie würde
    #     Beweise vernichten statt zu fabrizieren, und ist der teurere Fehler.
    stumm = dict(echte_ledgerakte, **{
        "audit_log.py": echte_ledgerakte["audit_log.py"]
        .replace("return ziel or AUDIT_DIR", "return ziel or ''")})
    if not [f for f in c27_ledger_isolation(stumm, wflows_echt)
            if "still abgeschaltet" in f[1]]:
        failures.append("C27: eine als Isolation getarnte Abschaltung des "
                        "Betriebs-Ledgers bleibt unentdeckt (Nebenbefund #610).")
    # (d) Die Sandbox fehlt – jeder Test müsste das Ledger von Hand schützen.
    ohne_sandbox = dict(echte_ledgerakte, **{"repo_isolation.py": ""})
    if not [f for f in c27_ledger_isolation(ohne_sandbox, wflows_echt)
            if "repo_isolation.py fehlt" in f[1]]:
        failures.append("C27: eine fehlende Sandbox bleibt unentdeckt "
                        "(Nebenbefund #610).")
    # (e) Die empirische Leitplanke fällt aus dem Qualitäts-Gate.
    wflows_ohne_leitplanke = dict(wflows_echt)
    for pfad in list(wflows_ohne_leitplanke):
        if os.path.basename(pfad) == "publication-reliability-tests.yml":
            wflows_ohne_leitplanke[pfad] = wflows_ohne_leitplanke[pfad].replace(
                "git status --porcelain -- data/audit", "true")
    if not [f for f in c27_ledger_isolation(echte_ledgerakte, wflows_ohne_leitplanke)
            if "unberührt" in f[1]]:
        failures.append("C27: eine fehlende Ledger-Leitplanke im Qualitäts-Gate "
                        "bleibt unentdeckt (Nebenbefund #610).")
    # --- C28: Die Klasse geht dem Kanal vor (WF-7C1F #611, 07.10.2026) --------
    echte_klassenakte = {
        "publication_check.py": _read(os.path.join(BLOG_DIR, "scripts",
                                                   "publication_check.py"))}

    def _wf_variante(ersetzung, was):
        """Kopie der Workflows mit einer Sabotage im Auslieferungs-Nachweis."""
        kopie = dict(wflows_echt)
        for pfad, text_ in list(kopie.items()):
            if os.path.basename(pfad) == "publication-delivery.yml":
                kopie[pfad] = text_.replace(*ersetzung)
        return kopie

    if c28_klassen_routing(echte_klassenakte, wflows_echt):
        failures.append(f"C28: der echte Zustand wird beanstandet: "
                        f"{c28_klassen_routing(echte_klassenakte, wflows_echt)}")
    # (a) Der Beleg verliert seine Klasse – der Workflow hätte nichts zu lesen.
    ohne_klasse = dict(echte_klassenakte, **{
        "publication_check.py": echte_klassenakte["publication_check.py"].replace(
            "result['klasse'] = klasse(result)", "pass")})
    if not [f for f in c28_klassen_routing(ohne_klasse, wflows_echt)
            if "Beleg" in f[1]]:
        failures.append("C28: ein Beleg ohne Klasse bleibt unentdeckt (#611).")
    # (b) Die Historie verliert den Besitzer – ein roter Tag wäre später blind.
    ohne_historie = dict(echte_klassenakte, **{
        "publication_check.py": echte_klassenakte["publication_check.py"].replace(
            "'klasse':", "'keine_klasse':")})
    if not [f for f in c28_klassen_routing(ohne_historie, wflows_echt)
            if "Historie" in f[1]]:
        failures.append("C28: eine Historie ohne Klasse bleibt unentdeckt (#611).")
    # (c) Der Sammel-Boolean kehrt zurück – genau der Befund #611.
    sp = ("      - name: AUSLIEFERUNGS-DEFIZIT",
          "      - name: Missing public delivery is a failed run\n"
          "        run: exit 0\n"
          "      - name: AUSLIEFERUNGS-DEFIZIT")
    if not [f for f in c28_klassen_routing(echte_klassenakte, _wf_variante(sp, ""))
            if "Sammel" in f[1]]:
        failures.append("C28: der Sammel-Boolean ohne Ursache bleibt unentdeckt "
                        "(#611).")
    # (d) SCHEIN-SICHERHEIT: Der Frischebeweis wandert HINTER den roten Exit –
    #     der Kanal wäre belegt, aber zu spät für dieses Alerting (#602).
    spaet = ("          # Der Bestand trägt den gemessenen Tag nicht",
             "          exit 1\n"
             "          # Der Bestand trägt den gemessenen Tag nicht")
    if not [f for f in c28_klassen_routing(echte_klassenakte, _wf_variante(spaet, ""))
            if "NACH dem roten Exit" in f[1]]:
        failures.append("C28: ein Frischebeweis nach dem roten Exit bleibt "
                        "unentdeckt (#602).")
    # (e) Der Schrittname verliert die Kennwörter – die Stummschaltung des
    #     zentralen Fehler-Alertings greift nicht mehr.
    namen = ("- name: TAGESDEFIZIT – Fachmeldung engine-deficit ist zuständig "
             "(Auslieferungs-SLO)",
             "- name: Bestandsdefizit (Auslieferungs-SLO)")
    if not [f for f in c28_klassen_routing(echte_klassenakte, _wf_variante(namen, ""))
            if "Kennwörter" in f[1]]:
        failures.append("C28: ein Schrittname ohne die Alerting-Kennwörter bleibt "
                        "unentdeckt (#602).")
    # (f) Fail-open: Ein unbekannter Beleg wird still zu „ok“ erklärt.
    if not [f for f in c28_klassen_routing(echte_klassenakte,
                                           _wf_variante(("unbekannt", "ok"), ""))
            if "unbekannten Beleg" in f[1]]:
        failures.append("C28: ein stiller unbekannter Beleg bleibt unentdeckt "
                        "(#611).")
    # (g) WF-7C1F (21.12.2026): Der fehlende Beleg wandert wieder in den
    #     Auslieferungs-Schritt – genau die Vermischung, die dem Alerting am
    #     16.12.2026 keinen Besitzer ließ.
    vermischt = (
        "        if: ${{ !cancelled() && steps.klasse.outputs.klasse == "
        "'auslieferung' }}",
        "        if: ${{ !cancelled() && (steps.klasse.outputs.klasse == "
        "'auslieferung' || steps.klasse.outputs.klasse == 'unbekannt') }}")
    if not [f for f in c28_klassen_routing(echte_klassenakte,
                                           _wf_variante(vermischt, ""))
            if "vermischt" in f[1]]:
        failures.append("C28: eine erneute Vermischung von Auslieferung und "
                        "fehlendem Beleg bleibt unentdeckt (WF-7C1F, 16.12.2026).")
    # (h) Der Beleg-Schritt verschwindet – der Nachweis fiele in den
    #     Auslieferungs-Schritt zurück.
    ohne_beleg = ("      - name: BELEG FEHLT – kein lesbarer öffentlicher "
                  "Nachweis (fail-closed)",
                  "      - name: Belegprüfung (entfernt)")
    if not [f for f in c28_klassen_routing(echte_klassenakte,
                                           _wf_variante(ohne_beleg, ""))
            if "keinen eigenen Schritt" in f[1]]:
        failures.append("C28: ein fehlender Beleg-Schritt bleibt unentdeckt "
                        "(WF-7C1F).")
    # (i) Das Alerting verliert einen Rat – der rote Lauf nennt seine Klasse,
    #     die Meldung antwortet generisch (Rückfall #611).
    ohne_rat = dict(wflows_echt)
    for pfad in list(ohne_rat):
        if os.path.basename(pfad) == "alert-on-failure.yml":
            ohne_rat[pfad] = ohne_rat[pfad].replace(
                ": auslieferungDefizitFailed ? 'auslieferung-defizit'",
                ": auslieferungDefizitFailed ? 'allgemein'")
    if not [f for f in c28_klassen_routing(echte_klassenakte, ohne_rat)
            if "auslieferung-defizit" in f[1]]:
        failures.append("C28: ein fehlender Klassen-Rat im Fehler-Alerting "
                        "bleibt unentdeckt (WF-7C1F).")
    # (j) Die Übergabe an den Fachkanal fällt weg – der stummgeschaltete Kanal
    #     wäre wieder ein Dauerläufer (19.11.–21.12.2026).
    ohne_uebergabe = dict(wflows_echt)
    for pfad in list(ohne_uebergabe):
        if os.path.basename(pfad) == "alert-on-failure.yml":
            ohne_uebergabe[pfad] = ohne_uebergabe[pfad].replace(
                "uebergabeAnFachkanal", "keineUebergabe")
    if not [f for f in c28_klassen_routing(echte_klassenakte, ohne_uebergabe)
            if "Schließpfad" in f[1] or "Fachkanal" in f[1]]:
        failures.append("C28: ein fehlender Schließpfad (Übergabe an den "
                        "Fachkanal) bleibt unentdeckt (WF-7C1F).")
    # --- C29: Der Schreiber prüft, was über ihn entscheidet (#612) ----------
    # Von hier an prüft der SELFTEST die neue Regel mit Kunstbefunden. Der
    # echte Baum muss still bleiben; jede Sabotage muss GENAU ihren Zweig
    # treffen. Der Ruinen-Heiler läuft dabei EINMAL echt (Wirkungsprobe).
    echte_schreiber = {name: _read(os.path.join(BLOG_DIR, "scripts", name))
                       for name in ("generate_drafts.py", "engine_generate.py",
                                    "reserve_gate.py", "politur_ruine_heiler.py",
                                    "reserve_finisher.py",
                                    "reserve_healer_coverage.py")}
    echt_befunde = c29_geburts_tor(echte_schreiber, wflows_echt,
                                   python_bin=sys.executable or "python3")
    if echt_befunde:
        failures.append(f"C29: der echte Zustand wird beanstandet: {echt_befunde}")
    # (a) Das Geburts-Gate misst die Lesbarkeit nicht mehr: #612 kehrt zurück.
    ohne_messung = dict(echte_schreiber, **{
        "generate_drafts.py": echte_schreiber["generate_drafts.py"].replace(
            "lesbarkeits_befund(body)", "None")})
    if not [f for f in c29_geburts_tor(ohne_messung, wflows_echt,
                                       python_bin=sys.executable or "python3")
            if "Papier" in f[1] or "Lesbarkeit" in f[1]]:
        failures.append("C29: eine abgeschaltete Lesbarkeits-Messung im "
                        "Geburts-Gate bleibt unentdeckt (#612).")
    # (b) Der Retry verliert sein Gedächtnis – genau der Zustand vor #612.
    ohne_gedaechtnis = dict(echte_schreiber, **{
        "engine_generate.py": echte_schreiber["engine_generate.py"].replace(
            "hinweise=letzte_hinweise or None", "")})
    if not [f for f in c29_geburts_tor(ohne_gedaechtnis, wflows_echt,
                                       python_bin=sys.executable or "python3")
            if "Vorversuchs" in f[1]]:
        failures.append("C29: ein Retry ohne Gedächtnis bleibt unentdeckt (#612).")
    # (c) Die Chronik steht wieder NACH dem Commit: der Trend-Beweis wäre bei
    #     jedem roten Lauf verloren, obwohl der Heiler ihn liefern kann.
    yml_chronik = dict(wflows_echt)
    for pfad in list(yml_chronik):
        if os.path.basename(pfad) == "content-reserve.yml":
            yml_chronik[pfad] = yml_chronik[pfad].replace(
                "reserve_gate.py --chronik", "# Chronik entfernt")
    if not [f for f in c29_geburts_tor(echte_schreiber, yml_chronik,
                                       python_bin=sys.executable or "python3")
            if "VOR dem Commit" in f[1] or "Chronik" in f[1]]:
        failures.append("C29: eine fehlende Chronik-Vorverlagerung bleibt "
                        "unentdeckt (WF-D4E0 #612).")
    # (d) Der Ruinen-Heiler fällt aus der Kette: der Kandidat hängt wieder an
    #     einem „SATZ: “-Rest und der Vorrat fällt unter das Ziel (#612).
    ohne_heiler = dict(echte_schreiber, **{
        "reserve_finisher.py": echte_schreiber["reserve_finisher.py"].replace(
            '("politur_ruine_heiler.py"', '("x_politur_ruine_heiler.py"')})
    if not [f for f in c29_geburts_tor(ohne_heiler, wflows_echt,
                                       python_bin=sys.executable or "python3")
            if "HEALER_CHAIN" in f[1] or "Politur" in f[1]]:
        failures.append("C29: ein aus der Reserve-Kette entfernter "
                        "Politur-Ruinen-Heiler bleibt unentdeckt (#612).")
    # --- C30: Eine Seite hat genau eine H1 (#623) -------------------------
    # Der echte Baum muss still bleiben; jede Sabotage muss GENAU ihren
    # Zweig treffen. Die Wirkungsprobe der Wache läuft dabei einmal echt.
    h1_dateien = ("h1_wache.py", "a11y_audit.py")
    echte_h1 = {name: _read(os.path.join(BLOG_DIR, "scripts", name))
                for name in h1_dateien}
    echte_h1_befunde = c30_eine_h1(echte_h1, wflows_echt,
                                   python_bin=sys.executable or "python3")
    if echte_h1_befunde:
        failures.append(f"C30: der echte Zustand wird beanstandet: "
                        f"{echte_h1_befunde}")
    # (a) Die Wache prüft nur die Quelle: die gebaute Wahrheit fiele wieder
    #     durch – genau die Hälfte, die #623 sichtbar machte.
    ohne_build = dict(echte_h1, **{
        "h1_wache.py": echte_h1["h1_wache.py"].replace(
            '"--public"', '"--oeffentlich"')})
    if not [f for f in c30_eine_h1(ohne_build, wflows_echt,
                                   python_bin=sys.executable or "python3")
            if "gebauten Seiten" in f[1] or "--public" in f[1]]:
        failures.append("C30: eine Wache ohne Build-Prüfung bleibt unentdeckt "
                        "(#623).")
    # (b) Die Stichprobe kehrt zurück: 20 von 107 Seiten sahen die dritte
    #     Doppel-H1 nicht.
    stichprobe = dict(echte_h1, **{
        "a11y_audit.py": echte_h1["a11y_audit.py"].replace(
            "    return files", "    return files[:20]  # STICHPROBE")})
    if not [f for f in c30_eine_h1(stichprobe, wflows_echt,
                                   python_bin=sys.executable or "python3")
            if "STICHPROBE" in f[1]]:
        failures.append("C30: eine wieder eingeführte Stichprobe im Audit "
                        "bleibt unentdeckt (#623).")
    # (c) Eine lokale Ersatz-Ausnahmeliste oder ein blinder Asset-Filter
    #     darf das zentrale, begründete Register nicht umgehen.
    a11y_fallback = dict(echte_h1, **{
        "a11y_audit.py": echte_h1["a11y_audit.py"].replace(
            "from h1_wache import AUSNAHMEN_SEITE as AUSNAHMEN, h1_der_seite",
            "from h1_wache import h1_der_seite\nAUSNAHMEN = ((r'^go/', 'fallback'),)"
        ) + "\nSKIP_PATTERNS = ('BingSiteAuth',)\n"
    })
    if not [f for f in c30_eine_h1(a11y_fallback, wflows_echt,
                                   python_bin=sys.executable or "python3")
            if "Ersatz-Ausnahmeliste" in f[1]]:
        failures.append("C30: eine lokale Ersatzliste/Skip-Ausnahme im A11y-Audit "
                        "bleibt unentdeckt.")
    # (c) Die Wache fällt aus dem Deploy: geprüft wäre nur, was jemand von
    #     Hand ruft – und die Doppel-H1 stünde wieder live.
    def _deploy_variante(ersetzung):
        """Kopie der Workflows mit einer Sabotage in deploy.yml."""
        kopie = dict(wflows_echt)
        for pfad, text_ in list(kopie.items()):
            if os.path.basename(pfad) == "deploy.yml":
                kopie[pfad] = text_.replace(*ersetzung)
        return kopie

    if not [f for f in c30_eine_h1(echte_h1,
                                   _deploy_variante(("scripts/h1_wache.py --source-only",
                                                     "# Wache entfernt")),
                                   python_bin=sys.executable or "python3")
            if "source-only" in f[1] or "deploy.yml" in f[1]]:
        failures.append("C30: eine aus deploy.yml entfernte Quell-Prüfung der "
                        "H1-Wache bleibt unentdeckt (#623).")
    if not [f for f in c30_eine_h1(echte_h1,
                                   _deploy_variante(("scripts/h1_wache.py --public public",
                                                     "# Build-Prüfung entfernt")),
                                   python_bin=sys.executable or "python3")
            if "gebauten Seiten" in f[1] or "deploy.yml" in f[1]]:
        failures.append("C30: eine aus deploy.yml entfernte Build-Prüfung der "
                        "H1-Wache bleibt unentdeckt (#623).")

    # Änderungen an Wache/Audit und deren Tests müssen den E2E-Vertrag auslösen.
    def _e2e_variante(ersetzung):
        kopie = dict(wflows_echt)
        for pfad, text_ in list(kopie.items()):
            if os.path.basename(pfad) == "e2e.yml":
                kopie[pfad] = text_.replace(*ersetzung)
        return kopie

    if not [f for f in c30_eine_h1(
            echte_h1,
            _e2e_variante(('"scripts/a11y_audit.py"', '"# Audit-Pfad entfernt"')),
            python_bin=sys.executable or "python3")
            if "e2e.yml-Pfadfilter" in f[1]]:
        failures.append("C30: ein aus dem e2e.yml-Pfadfilter entfernter A11y-Audit "
                        "bleibt unentdeckt.")
    # (d) Eine Wache, die selbst heilt, vernichtet Sätze.
    mit_fix = dict(echte_h1, **{
        "h1_wache.py": echte_h1["h1_wache.py"].replace(
            'parser.add_argument("--json"',
            'parser.add_argument("--fix", action="store_true")\n'
            '    parser.add_argument("--json"')})
    if not [f for f in c30_eine_h1(mit_fix, wflows_echt,
                                   python_bin=sys.executable or "python3")
            if "--fix" in f[1]]:
        failures.append("C30: eine selbst heilende H1-Wache bleibt unentdeckt "
                        "(Content-Verlust, #623).")
    # (e) STUFE 2 (08.10.2026): Markdown-Wahrheit, Inventar und
    #     Startseiten-Blätterkopf sind eigene Zusagen der Wache – jede muss
    #     auffallen, wenn sie verschwindet.
    def _wache_variante(alt, neu):
        return dict(echte_h1, **{
            "h1_wache.py": echte_h1["h1_wache.py"].replace(alt, neu)})

    for alt, neu, marke, grund in (
            ("SETEXT_UNTERSTRICH", "X_UNTERSTRICH", "SETEXT_UNTERSTRICH",
             "die Setext-H1 (`Text` + `=====`) fiele aus der Quellprüfung"),
            ("markdown_roh_html_h1", "x_roh_html", "roh",
             "rohes `<h1 …>` (unsafe = true) fiele aus der Quellprüfung"),
            ("H1_QUELLEN", "X_QUELLEN", "H1_QUELLEN",
             "das H1-Inventar fehlte – eine neue H1-Quelle bliebe unbemerkt"),
            ("H1_BLAETTERKOPF", "X_BLAETTERKOPF", "H1_BLAETTERKOPF",
             "der Startseiten-Blätterkopf wäre nicht mehr gebunden")):
        if not [f for f in c30_eine_h1(_wache_variante(alt, neu), wflows_echt,
                                       python_bin=sys.executable or "python3")
                if marke in f[1]]:
            failures.append(f"C30: {grund} bleibt unentdeckt (#623, Stufe 2).")
    # Die pauschale Blätter-Ausnahme kehrt zurück: /page/2/ wäre wieder
    # unsichtbar – genau der Zustand, den Stufe 2 geheilt hat.
    pauschal = _wache_variante(
        "AUSNAHMEN_H1: tuple[tuple[str, str], ...] = (\n",
        "AUSNAHMEN_H1: tuple[tuple[str, str], ...] = (\n"
        "    (r\"^(?:[^/]+/)?page/[0-9]+/index\\.html$\", \"Sabotage\"),\n")
    if not [f for f in c30_eine_h1(pauschal, wflows_echt,
                                   python_bin=sys.executable or "python3")
            if "Blätterseiten" in f[1]]:
        failures.append("C30: eine wieder eingeführte pauschale "
                        "Blätter-Ausnahme bleibt unentdeckt (#623, Stufe 2).")
    # Und im Pull Request muss die gebaute Wahrheit gemessen werden.
    if not [f for f in c30_eine_h1(
            echte_h1,
            _e2e_variante(("scripts/h1_wache.py --public public",
                           "# Build-Wache entfernt")),
            python_bin=sys.executable or "python3")
            if "GEBAUTEN" in f[1]]:
        failures.append("C30: eine aus e2e.yml entfernte Build-Prüfung der "
                        "H1-Wache bleibt unentdeckt (#623, Stufe 2).")
    # --- C32: Doppelte Mapping-Schluessel (#643) ---------------------------
    # Der echte Baum muss still bleiben; jede Sabotage muss GENAU ihren Zweig
    # treffen. Selbsttest und Fixture-Beweis der Wache laufen dabei einmal echt.
    c32_dateien = ("fm_boundary_guard.py", "post_utils.py", "tag_governance.py",
                   "keyword_optimizer.py", "pinterest_pin_text_sync.py")
    echte_c32 = {name: _read(os.path.join(BLOG_DIR, "scripts", name))
                 for name in c32_dateien}
    echte_c32_befunde = c32_doppelte_schluessel(
        echte_c32, wflows_echt, python_bin=sys.executable or "python3")
    if echte_c32_befunde:
        failures.append(f"C32: der echte Zustand wird beanstandet: "
                        f"{echte_c32_befunde}")
    # (a) Die F7-Erkennung faellt aus dem Pruefpfad: der Build stuerbe wieder
    #     an einer Zeile, die PyYAML fuer gueltig haelt (#643).
    ohne_f7 = dict(echte_c32, **{
        "fm_boundary_guard.py": echte_c32["fm_boundary_guard.py"].replace(
            "doppel = doppelte_schluessel(fm_lines)", "doppel = []")})
    if not [f for f in c32_doppelte_schluessel(
            ohne_f7, wflows_echt, python_bin=sys.executable or "python3")
            if "F7-Erkennung" in f[1] or "doppelte" in f[1]]:
        failures.append("C32: eine abgeschaltete F7-Erkennung bleibt unentdeckt "
                        "(#643).")
    # (b) Der Parser-Kurzschluss steht wieder VOR der Erkennung: genau der
    #     Zustand, in dem alle PyYAML-Gates gruen waren und Hugo starb.
    alte_reihenfolge = dict(echte_c32, **{
        "fm_boundary_guard.py": echte_c32["fm_boundary_guard.py"].replace(
            "if not doppel and _yaml is not None and parse_ok(",
            "if _yaml is not None and parse_ok(")})
    if not [f for f in c32_doppelte_schluessel(
            alte_reihenfolge, wflows_echt, python_bin=sys.executable or "python3")
            if "Parser-Kurzschluss" in f[1] or "unsichtbar" in f[1]]:
        failures.append("C32: ein Parser-Kurzschluss vor der F7-Erkennung "
                        "bleibt unentdeckt (#643).")
    # (c) Der Deploy heilt nicht mehr VOR dem Build: die Bau-Falle kehrt zurueck.
    ohne_heilung = dict(wflows_echt)
    for pfad in list(ohne_heilung):
        if os.path.basename(pfad) == "deploy.yml":
            ohne_heilung[pfad] = ohne_heilung[pfad].replace(
                "scripts/fm_boundary_guard.py --fix", "# Heilung entfernt")
    if not [f for f in c32_doppelte_schluessel(
            echte_c32, ohne_heilung, python_bin=sys.executable or "python3")
            if "vorher geheilt" in f[1] or "Heilung" in f[1]]:
        failures.append("C32: ein Deploy ohne FM-Selbstheilung bleibt unentdeckt "
                        "(#643).")
    # (d) Ein Schreiber laesst die Schlussregel fallen: count=1 liesse die
    #     zweite Zeile stehen und machte die Falle nur unsichtbar (#643).
    ohne_regel = dict(echte_c32, **{
        "tag_governance.py": echte_c32["tag_governance.py"].replace(
            "return post_utils.doppel_freies_feld(ergebnis[:grenze], feld) + "
            "ergebnis[grenze:]", "return ergebnis")})
    if not [f for f in c32_doppelte_schluessel(
            ohne_regel, wflows_echt, python_bin=sys.executable or "python3")
            if "doppel_freies_feld" in f[1]]:
        failures.append("C32: ein FM-Schreiber ohne die Schlussregel bleibt "
                        "unentdeckt (#643).")
    # (e) Der PR-Pfad verliert die fail-closed Pruefung: doppelte Schluessel
    #     koennten unbemerkt nach main wandern.
    ohne_pr = dict(wflows_echt)
    for pfad in list(ohne_pr):
        if os.path.basename(pfad) == "publication-reliability-tests.yml":
            ohne_pr[pfad] = ohne_pr[pfad].replace(
                "python3 scripts/fm_boundary_guard.py --check",
                "# Pruefung entfernt")
    if not [f for f in c32_doppelte_schluessel(
            echte_c32, ohne_pr, python_bin=sys.executable or "python3")
            if "nach main tragen" in f[1] or "--check" in f[1]]:
        failures.append("C32: ein PR-Pfad ohne fail-closed FM-Pruefung bleibt "
                        "unentdeckt (#643).")
    # --- C33: Maschinen-Artefakte werden gegengelesen (#653) ---------------
    # Der echte Baum muss still bleiben; jede Sabotage muss GENAU ihren Zweig
    # treffen. Sechs Nächte „0/6 gate-fertig“ bei vollem Vorrat waren der
    # Preis dafür, dass niemand die Artefakte gegenlas.
    c33_dateien = ("artefakt_waechter.py", "reserve_gate.py",
                   "reserve_readiness.py")
    echte_c33 = {name: _read(os.path.join(BLOG_DIR, "scripts", name))
                 for name in c33_dateien}
    if c33_artefakt_waechter(echte_c33, wflows_echt,
                             python_bin=sys.executable or "python3"):
        failures.append(f"C33: der echte Zustand wird beanstandet: "
                        f"{c33_artefakt_waechter(echte_c33, wflows_echt, python_bin=sys.executable or 'python3')}")
    # (a) Eine Klasse fällt aus dem Prüfpfad: JSONL-Fehler blieben wieder
    #     unsichtbar – genau die Hälfte der Wahrheit, die #653 verschwieg.
    ohne_a3 = dict(echte_c33, **{
        "artefakt_waechter.py": echte_c33["artefakt_waechter.py"].replace(
            "A3", "A9")})
    if not [f for f in c33_artefakt_waechter(
            ohne_a3, wflows_echt, python_bin=sys.executable or "python3")
            if "A3" in f[1]]:
        failures.append("C33: eine fehlende Artefakt-Klasse bleibt unentdeckt "
                        "(#653).")
    # (b) Der PR-Pfad verliert den Wächter: ein strukturell kaputtes
    #     Artefakt könnte wieder unbemerkt nach main wandern.
    ohne_pr33 = dict(wflows_echt)
    for pfad in list(ohne_pr33):
        if os.path.basename(pfad) == "integrity-lock.yml":
            ohne_pr33[pfad] = ohne_pr33[pfad].replace(
                "python3 scripts/artefakt_waechter.py",
                "# Wächter entfernt")
    if not [f for f in c33_artefakt_waechter(
            echte_c33, ohne_pr33, python_bin=sys.executable or "python3")
            if "integrity-lock.yml" in f[1]]:
        failures.append("C33: ein PR-Pfad ohne Artefakt-Wächter bleibt "
                        "unentdeckt (#653).")
    # (c) Die Zertifizierung hängt wieder am Wachen-Selbsttest: die Messung
    #     wird übersprungen und der End-Gate liest die VORNACHT als heute.
    stufe3_gegängt = dict(wflows_echt)
    for pfad in list(stufe3_gegängt):
        if os.path.basename(pfad) == "content-reserve.yml":
            stufe3_gegängt[pfad] = re.sub(
                r"^      - name:[^\n]*Stufe 3[^\n]*\n.*?(?=^      - name:|\Z)",
                lambda match: re.sub(
                    r"^        if:.*$",
                    "        if: ${{ !cancelled() && steps.wachen.outcome == 'success' }}",
                    match.group(0), flags=re.M),
                stufe3_gegängt[pfad], flags=re.M | re.S)
    if not [f for f in c33_artefakt_waechter(
            echte_c33, stufe3_gegängt,
            python_bin=sys.executable or "python3")
            if "Stufe 3" in f[1]]:
        failures.append("C33: eine am Wachen-Selbsttest hängende "
                        "Zertifizierung bleibt unentdeckt (#653).")
    # (d) Der End-Gate verliert die Ursachenklassen: eine fehlgeschlagene
    #     Messung sieht wieder aus wie ein leerer Vorrat.
    ohne_klassen = dict(echte_c33, **{
        "reserve_gate.py": echte_c33["reserve_gate.py"].replace(
            "def zertifikat_lage(", "def _entfernt_zertifikat_lage(")})
    if not [f for f in c33_artefakt_waechter(
            ohne_klassen, wflows_echt,
            python_bin=sys.executable or "python3")
            if "zertifikat_lage" in f[1]]:
        failures.append("C33: ein End-Gate ohne Ursachenklassen bleibt "
                        "unentdeckt (#653).")
    # (e) Der Schreiber schreibt wieder unteilbar-falsch: ein halbes
    #     Zertifikat stünde wieder im Repo.
    # NACHTRAG 08.10.2026 (#661): der Kunstbefund zielt auf die neue Marke.
    # Nicht mehr „os.replace( durch os.rename( ersetzt“, sondern „die
    # Abgabe an den versiegelten Schreiber durch ein nacktes write_text
    # ersetzt“ – das ist der Rückfall, den die Regel heute wirklich
    # verhindern muss (siehe Kommentar bei (i)).
    ohne_atomar = dict(echte_c33, **{
        "reserve_readiness.py": echte_c33["reserve_readiness.py"].replace(
            "artifacts.write_object(", "pfad.write_text(")})
    if not [f for f in c33_artefakt_waechter(
            ohne_atomar, wflows_echt, python_bin=sys.executable or "python3")
            if "artifacts.write_object" in f[1]]:
        failures.append("C33: ein nicht atomar schreibender Zertifikats-"
                        "Schreiber bleibt unentdeckt (#653).")

    # --- C34: Blustradius eines Befunds (Bot-Watchdog #676) ----------------
    # Der echte Baum muss still bleiben. Jede Sabotage stellt genau den
    # Zustand vom 09.10.2026 wieder her: 13 Deploy-Fehlschläge in Folge,
    # 42 Live-Artikel eingefroren, der neueste Artikel HTTP 404 – und ein
    # Ticket, das zu einem Catchup riet, der denselben Fehlschlag wiederholte.
    c34_dateien = ("release_isolation.py", "duplikat_guard.py",
                   "bot_watchdog.py", "news_writer.py")
    echte_c34 = {name: _read(os.path.join(BLOG_DIR, "scripts", name))
                 for name in c34_dateien}
    echte_c34_befunde = c34_blustradius(echte_c34, wflows_echt, root=BLOG_DIR)
    if echte_c34_befunde:
        failures.append(f"C34: der echte Zustand wird beanstandet: "
                        f"{echte_c34_befunde}")
    # (a) hold wird zu park: der blockierte Artikel käme am nächsten Slot
    #     automatisch wieder – die Blockade wäre unsichtbar (#129).
    mit_park = dict(echte_c34, **{
        "release_isolation.py": echte_c34["release_isolation.py"].replace(
            "park_state.hold(", "park_state.park(")})
    if not [f for f in c34_blustradius(mit_park, wflows_echt, root=BLOG_DIR)
            if "park()" in f[1]]:
        failures.append("C34: park() statt hold() bleibt unentdeckt (#676).")
    # (b) Die Isolation rutscht hinter die finale Scorecard: der Deploy ist
    #     an dieser Stelle schon gestorben, sie käme zu spät.
    nachgeschoben = dict(wflows_echt)
    for pfad in list(nachgeschoben):
        if os.path.basename(pfad) == "deploy.yml":
            text = nachgeschoben[pfad]
            i_iso = text.find("      - name: Auslieferungs-Isolation")
            i_score = text.find("      - name: Release-Scorecard (Produktionswahrheit")
            if i_iso >= 0 and i_score > i_iso:
                block = text[i_iso:i_score]
                nachgeschoben[pfad] = (text[:i_iso] + text[i_score:]
                                       + block + text[i_score + len(text[i_score:]):])
    if not [f for f in c34_blustradius(echte_c34, nachgeschoben, root=BLOG_DIR)
            if "NACH der finalen Release-Scorecard" in f[1]]:
        failures.append("C34: eine Isolation hinter dem End-Gate bleibt "
                        "unentdeckt (#676).")
    # (c) Still-Schalter am Schritt: ein roter Kandidat ginge als Grün durch.
    mit_still = dict(wflows_echt)
    for pfad in list(mit_still):
        if os.path.basename(pfad) == "deploy.yml":
            mit_still[pfad] = mit_still[pfad].replace(
                'python3 scripts/release_isolation.py --commit-sha "$GITHUB_SHA" --runden 3',
                'python3 scripts/release_isolation.py --commit-sha "$GITHUB_SHA" --runden 3 || true')
    if not [f for f in c34_blustradius(echte_c34, mit_still, root=BLOG_DIR)
            if "|| true" in f[1] or "Scheingrün" in f[1]]:
        failures.append("C34: ein `|| true` an der Isolation bleibt "
                        "unentdeckt – Scheingrün (#676).")
    # (d) Die Redundanz-Messung verliert die SSOT-Ableitung: der Widerspruch
    #     zweier Wachen kehrt zurück (Vertrag schreibt Wortlaut vor, Messung
    #     meldet ihn als Plagiat) – die Ursache von #676.
    ohne_ssot = dict(echte_c34, **{
        "duplikat_guard.py": echte_c34["duplikat_guard.py"].replace(
            "affiliate_intent_contract", "eine_whitelist_von_hand")})
    if not [f for f in c34_blustradius(ohne_ssot, wflows_echt, root=BLOG_DIR)
            if "affiliate_intent_contract" in f[1]]:
        failures.append("C34: eine Haus-CTA-Erkennung ohne Vertrags-SSOT "
                        "bleibt unentdeckt (#676).")
    # (e) Der Watchdog benennt den Deploy-Schritt nicht: das Ticket bliebe
    #     ein Symptom ohne Ursache (Lektion WF-A535 #529).
    ohne_spur = dict(echte_c34, **{
        "bot_watchdog.py": echte_c34["bot_watchdog.py"].replace(
            "deploy_ausfall_spur", "deploy_unbekannt")})
    if not [f for f in c34_blustradius(ohne_spur, wflows_echt, root=BLOG_DIR)
            if "bot_watchdog" in f[1]]:
        failures.append("C34: ein Watchdog ohne Deploy-Ursache bleibt "
                        "unentdeckt (#676).")
    # (f) Die Suite läuft nur, wenn nichts davor scheitert: Genau so wurde am
    #     09.10.2026 die einzige vollständige Code-Prüfung des Repos
    #     `skipped`, weil zwei alte Reserve-Zertifikate den Job vorher rot
    #     machten. Kein Lauf prüfte mehr den Code – ein Daten-Befund fror die
    #     Verifikation ein (#676 auf der Prüfebene).
    ohne_suite = dict(wflows_echt)
    for pfad in list(ohne_suite):
        if os.path.basename(pfad) == "publication-reliability-tests.yml":
            zeilen = ohne_suite[pfad].splitlines(True)
            try:
                i_name = next(i for i, z in enumerate(zeilen)
                              if "Code-Regression" in z)
                i_suite = next(i for i, z in enumerate(zeilen)
                               if "unittest discover" in z)
            except StopIteration:
                continue
            ohne_suite[pfad] = "".join(
                z for i, z in enumerate(zeilen)
                if not (i_name < i < i_suite and "!cancelled()" in z))
    if not [f for f in c34_blustradius(echte_c34, ohne_suite, root=BLOG_DIR)
            if "!cancelled()" in f[1]]:
        failures.append("C34: eine übersprungene Unit-Test-Suite bleibt "
                        "unentdeckt – ein Daten-Befund schaltet die "
                        "Code-Prüfung aus (#676).")
    # KEIN Zwischenurteil (Dauerheilung #806, 24.10.2026):
    # Bis hierher endete der Selbsttest nach dem C34-Blustradius-Abschnitt mit
    # einem FRÜHEN `return 2`. Alles, was danach folgt – die Sabotage-Proben
    # von C34 (Auslieferung vor Siegel), C35, C36, C37, C38, C39 und C40 –
    # wurde ausgeführt, aber sein Ergebnis NIE ausgewertet: `failures` wurde
    # nicht mehr geprüft, der Lauf meldete am Ende „bestanden“. Das war
    # Schein-Sicherheit: eine Wache, die tot ist, meldet sich als wach
    # (Grundsatz „Eine Wache ist ganz oder gar nicht“, C39).
    # Der Selbsttest entscheidet jetzt EINMAL am Ende über alle Kunstbefunde.
    # --- C34: Auslieferung vor Siegel (Bot-Watchdog #676) -------------------
    # Der echte Baum muss still bleiben; jede Sabotage muss genau ihren Zweig
    # treffen. 15,5 Stunden eingefrorene Live-Site waren der Preis dafür, dass
    # ein Mess-Schritt vor der Auslieferung stehen durfte.
    echte_c34 = {name: _read(os.path.join(BLOG_DIR, "scripts", name))
                 for name in ("bot_watchdog.py", "watchdog_recovery.py")}
    if c34_auslieferung_vor_siegel(echte_c34, wflows_echt, root=BLOG_DIR):
        failures.append("C34: der echte Zustand wird beanstandet: "
                        f"{c34_auslieferung_vor_siegel(echte_c34, wflows_echt, root=BLOG_DIR)}")

    def _wf34(datei, alt, neu, was):
        variante = dict(wflows_echt)
        getroffen = False
        for pfad in list(variante):
            if os.path.basename(pfad) == datei and alt in variante[pfad]:
                variante[pfad] = variante[pfad].replace(alt, neu)
                getroffen = True
        if not getroffen:
            failures.append(f"C34: Sabotage ‚{was}‘ konnte nicht eingespielt "
                            f"werden (Anker fehlt in {datei}).")
        return variante

    # (a) Exit-Code wird wieder durchgereicht: jeder Werkzeugfehler stoppt die
    #     Auslieferung – exakt der Befund vom 09.10.2026.
    ohne_auswertung = _wf34(
        "deploy.yml", 'case "$code" in', '# case entfernt',
        "Exit-Auswertung entfernt")
    if not [f for f in c34_auslieferung_vor_siegel(echte_c34, ohne_auswertung,
                                                  root=BLOG_DIR)
            if "auszuwerten" in f[1]]:
        failures.append("C34: eine Scorecard ohne Exit-Auswertung bleibt "
                        "unentdeckt (#676).")
    # (b) Werkzeugfehler bricht wieder hart ab.
    harter_abbruch = _wf34(
        "deploy.yml", 'echo "werkzeugfehler=true" >> "$GITHUB_OUTPUT"',
        'echo "werkzeugfehler=true" >> "$GITHUB_OUTPUT"\n              exit 1',
        "harter Abbruch bei Werkzeugfehler")
    if not [f for f in c34_auslieferung_vor_siegel(echte_c34, harter_abbruch,
                                                  root=BLOG_DIR)
            if "19,6-Stunden-Blockade" in f[1]]:
        failures.append("C34: ein harter Abbruch bei Werkzeugfehler bleibt "
                        "unentdeckt (#676).")
    # (c) Siegel-Job fällt weg: der Werkzeugfehler bliebe stumm.
    ohne_siegel = _wf34("deploy.yml", "  release-seal:", "  # release-seal entfernt:",
                        "release-seal entfernt")
    if not [f for f in c34_auslieferung_vor_siegel(echte_c34, ohne_siegel,
                                                  root=BLOG_DIR)
            if "release-seal` fehlt" in f[1]]:
        failures.append("C34: ein fehlender release-seal-Job bleibt unentdeckt "
                        "(#676).")
    # (d) Ein Schritt hinter dem Auslieferungs-Beleg: neue Blockade-Kandidaten.
    mit_nachtritt = _wf34(
        "deploy.yml",
        '          echo "✅ Auslieferungs-Artefakt bestätigt – Veröffentlichung ist unterwegs."',
        '          echo "✅ Auslieferungs-Artefakt bestätigt – Veröffentlichung ist unterwegs."\n'
        '      - name: Meldung nach der Auslieferung\n'
        '        run: python3 scripts/release_scorecard.py --kandidaten',
        "Schritt nach dem Auslieferungs-Beleg")
    if not [f for f in c34_auslieferung_vor_siegel(echte_c34, mit_nachtritt,
                                                  root=BLOG_DIR)
            if "weiterer Schritt im deploy-Job" in f[1]]:
        failures.append("C34: ein Schritt hinter dem Auslieferungs-Beleg bleibt "
                        "unentdeckt (#676).")
    # (e) Watchdog verliert die Ursachen-Diagnose: nur noch HTTP-Status.
    blinde_wache = dict(echte_c34, **{
        "bot_watchdog.py": echte_c34["bot_watchdog.py"].replace(
            "def classify_deploy_jobs(", "def _entfernt_classify_deploy_jobs(")})
    if not [f for f in c34_auslieferung_vor_siegel(blinde_wache, wflows_echt,
                                                  root=BLOG_DIR)
            if "classify_deploy_jobs" in f[1]]:
        failures.append("C34: ein Watchdog ohne Auslieferungs-Diagnose bleibt "
                        "unentdeckt (#676).")
    # (f) Selbstheilung dispatcht in eine blockierte Kette.
    blinder_broker = dict(echte_c34, **{
        "watchdog_recovery.py": echte_c34["watchdog_recovery.py"].replace(
            "        return 3", "        return 0")})
    if not [f for f in c34_auslieferung_vor_siegel(blinder_broker, wflows_echt,
                                                  root=BLOG_DIR)
            if "blockierte Auslieferung" in f[1]]:
        failures.append("C34: ein Dispatch in eine blockierte Auslieferung bleibt "
                        "unentdeckt (#676).")
    # (g) Die Heilung ist nicht mehr verdrahtet: Ticket ohne Heiler.
    ohne_heilung = _wf34("bot-watchdog.yml",
                         "python3 scripts/watchdog_recovery.py --live-site",
                         "# Selbstheilung entfernt",
                         "Live-Site-Selbstheilung entfernt")
    if not [f for f in c34_auslieferung_vor_siegel(echte_c34, ohne_heilung,
                                                  root=BLOG_DIR)
            if "nicht verdrahtet" in f[1]]:
        failures.append("C34: eine unverdrahtete Live-Site-Selbstheilung bleibt "
                        "unentdeckt (#676).")

    # --- C35: Meldetakt an den Ausfall (Bot-Watchdog #676 Teil 2) -----------
    # Der Preis für einen kalendergebundenen Meldetakt waren 19 h 38 min
    # ohne öffentliche Auslieferung – der ganze Ausfall lag zwischen zwei
    # täglichen Watchdog-Läufen.
    echte_c35 = {name: _read(os.path.join(BLOG_DIR, "scripts", name))
                 for name in ("bot_watchdog.py", "alert_router.py")}
    if c35_meldetakt_an_den_ausfall(echte_c35, wflows_echt, root=BLOG_DIR):
        failures.append("C35: der echte Zustand wird beanstandet: "
                        f"{c35_meldetakt_an_den_ausfall(echte_c35, wflows_echt, root=BLOG_DIR)}")

    def _wf35(datei, alt, neu, was):
        variante = dict(wflows_echt)
        getroffen = False
        for pfad in list(variante):
            if os.path.basename(pfad) == datei and alt in variante[pfad]:
                variante[pfad] = variante[pfad].replace(alt, neu, 1)
                getroffen = True
        if not getroffen:
            failures.append(f"C35: Sabotage ‚{was}‘ konnte nicht eingespielt "
                            f"werden (Anker fehlt in {datei}).")
        return variante

    # (a) Stündlicher Ausfall-Takt weg: zurück zur 23,5-h-Latenz.
    ohne_takt = _wf35("bot-watchdog.yml", C35_AUSFALL_CRON, "# Ausfall-Takt entfernt",
                      "stündlicher Cron entfernt")
    if not [f for f in c35_meldetakt_an_den_ausfall(echte_c35, ohne_takt, root=BLOG_DIR)
            if "23,5 h unbemerkt" in f[1]]:
        failures.append("C35: ein fehlender Ausfall-Takt bleibt unentdeckt (#676).")
    # (b) Voll-Lauf weg: der Ausfall-Takt ersetzt die Messkette.
    ohne_voll = _wf35("bot-watchdog.yml", C35_VOLL_CRON, "# Voll-Lauf entfernt",
                      "täglicher Cron entfernt")
    if not [f for f in c35_meldetakt_an_den_ausfall(echte_c35, ohne_voll, root=BLOG_DIR)
            if "Voll-Lauf" in f[1] and "fehlt" in f[1]]:
        failures.append("C35: ein fehlender Voll-Lauf bleibt unentdeckt (#676).")
    # (c) Takt-Umschalter weg.
    ohne_umschalter = _wf35("bot-watchdog.yml", C35_TAKT_ID, "# takt entfernt",
                            "Takt-Umschalter entfernt")
    if not [f for f in c35_meldetakt_an_den_ausfall(echte_c35, ohne_umschalter,
                                                    root=BLOG_DIR)
            if "Takt-Umschalter" in f[1]]:
        failures.append("C35: ein fehlender Takt-Umschalter bleibt unentdeckt (#676).")
    # (c') Ein schreibender Schritt verliert seine Takt-Sperre: der
    #      stündliche Lauf committet wieder 24× am Tag nach main.
    ohne_sperre = _wf35(
        "bot-watchdog.yml",
        "if: ${{ always() && steps.takt.outputs.modus == 'voll' }}",
        "if: always()",
        "Takt-Sperre des Routing-Zustands entfernt")
    if not [f for f in c35_meldetakt_an_den_ausfall(echte_c35, ohne_sperre,
                                                    root=BLOG_DIR)
            if "Routing-Zustand sichern" in f[1]]:
        failures.append("C35: ein schreibender Schritt im Ausfall-Takt bleibt "
                        "unentdeckt (#676).")
    # (d) Router verliert den akuten Takt: Ausfall wieder im 72-h-Rhythmus.
    blinder_router = dict(echte_c35, **{
        "alert_router.py": echte_c35["alert_router.py"].replace(
            "if akuter_takt(machine):", "if False:")})
    if not [f for f in c35_meldetakt_an_den_ausfall(blinder_router, wflows_echt,
                                                    root=BLOG_DIR)
            if "nutzt den akuten Takt nicht" in f[1]]:
        failures.append("C35: ein Router ohne akuten Takt bleibt unentdeckt (#676).")
    # (d') Akuter Takt für ALLES: die 72-h-Kadenz für chronische Befunde fällt.
    taktfeuer = dict(echte_c35, **{
        "alert_router.py": echte_c35["alert_router.py"].replace(
            "MIN_COMMENT_INTERVAL_HOURS = 72", "MIN_COMMENT_INTERVAL_HOURS = 1")})
    if not [f for f in c35_meldetakt_an_den_ausfall(taktfeuer, wflows_echt,
                                                    root=BLOG_DIR)
            if "Taktfeuer" in f[1]]:
        failures.append("C35: ein Taktfeuer für chronische Befunde bleibt "
                        "unentdeckt (#272/#676).")
    # (e) Ausfall-Befund verliert die Ausfall-Klasse.
    stumme_blockade = dict(echte_c35, **{
        "bot_watchdog.py": echte_c35["bot_watchdog.py"].replace(
            '        evidence=[e for e in belege if e],\n        akut=True)',
            '        evidence=[e for e in belege if e])')})
    if stumme_blockade["bot_watchdog.py"] == echte_c35["bot_watchdog.py"]:
        failures.append("C35: Sabotage ‚akut=True entfernt‘ konnte nicht "
                        "eingespielt werden (Anker fehlt in bot_watchdog.py).")
    elif not [f for f in c35_meldetakt_an_den_ausfall(stumme_blockade, wflows_echt,
                                                      root=BLOG_DIR)
              if "nicht als akut markiert" in f[1]]:
        failures.append("C35: eine Blockade ohne Ausfall-Klasse bleibt "
                        "unentdeckt (#676).")
    # (b') Übersprungene Messung tarnt sich als Grün.
    scheingruen = dict(echte_c35, **{
        "bot_watchdog.py": echte_c35["bot_watchdog.py"].replace(
            'TRIAGE_SKIP = "ÜBERSPRUNGEN (Ausfall-Takt – Voll-Lauf 08:30 UTC)"',
            'TRIAGE_SKIP = "OK (im Ausfall-Takt nicht gemessen)"')})
    if not [f for f in c35_meldetakt_an_den_ausfall(scheingruen, wflows_echt,
                                                    root=BLOG_DIR)
            if "TRIAGE_SKIP enthält" in f[1]]:
        failures.append("C35: eine als Grün getarnte Nicht-Messung bleibt "
                        "unentdeckt (C2/#676).")

    # --- C36: Die Nachsorge beweist die Kennzahl (Issue #712) --------------
    # Die Lehre ist dieselbe wie bei C25 (#609): Eine Heilung, deren Wirkung
    # niemand messen kann, ist Papier. Vier Sabotagen, ein Ergebnis:
    echte_c36 = {name: _read(os.path.join(BLOG_DIR, "scripts", name))
                 for name in ("endredaktion.py", "news_writer.py",
                              "lesbarkeit_heiler.py")}
    if c36_nachsorge_beweist_die_kennzahl(echte_c36, root=BLOG_DIR,
                                          quick=True):
        failures.append("C36: der echte Zustand wird beanstandet: "
                        f"{c36_nachsorge_beweist_die_kennzahl(echte_c36, root=BLOG_DIR, quick=True)}")

    # (a) Der Sicherheitsvertrag verliert den Wirkungsnachweis: Die Politur
    #     darf wieder schreiben, was die Schwelle nicht erreicht (#712).
    blinde_politur = dict(echte_c36, **{
        "endredaktion.py": echte_c36["endredaktion.py"].replace(
            "    alt_f, neu_f = _flesch_body(alt), _flesch_body(neu)\n",
            "", 1)})
    if blinde_politur["endredaktion.py"] == echte_c36["endredaktion.py"]:
        failures.append("C36: Sabotage ‚Wirkungsmessung entfernt‘ konnte nicht "
                        "eingespielt werden (Anker fehlt in endredaktion.py).")
    elif not [f for f in c36_nachsorge_beweist_die_kennzahl(
            blinde_politur, root=BLOG_DIR, quick=True)
            if "misst die Lesbarkeit nicht" in f[1]]:
        failures.append("C36: eine Politur ohne Wirkungsmessung bleibt "
                        "unentdeckt (#712).")

    # (b) Die Nachsorge führt eine eigene Schwelle (zweite Wahrheit, #585).
    eigene_zahl = dict(echte_c36, **{
        "endredaktion.py": echte_c36["endredaktion.py"].replace(
            "LESBARKEITS_SCHWELLE = readability_check.NEW_FLESCH_MIN",
            "LESBARKEITS_SCHWELLE = 60.0", 1)})
    if eigene_zahl["endredaktion.py"] == echte_c36["endredaktion.py"]:
        failures.append("C36: Sabotage ‚eigene Schwelle‘ konnte nicht "
                        "eingespielt werden (Anker fehlt in endredaktion.py).")
    elif not [f for f in c36_nachsorge_beweist_die_kennzahl(
            eigene_zahl, root=BLOG_DIR, quick=True)
            if "definiert die Flesch-" in f[1]]:
        failures.append("C36: eine zweite Lesbarkeits-Zahl bleibt unentdeckt "
                        "(#585).")

    # (c) E6 rot fällt aus der Politur: die Sackgasse wäre zurück.
    ohne_heilbar = dict(echte_c36, **{
        "endredaktion.py": echte_c36["endredaktion.py"].replace(
            'heilbares_rot = bool(rote_codes) and rote_codes <= {"E6"}',
            "heilbares_rot = False", 1)})
    if ohne_heilbar["endredaktion.py"] == echte_c36["endredaktion.py"]:
        failures.append("C36: Sabotage ‚E6 rot ohne Politur‘ konnte nicht "
                        "eingespielt werden (Anker fehlt in endredaktion.py).")
    elif not [f for f in c36_nachsorge_beweist_die_kennzahl(
            ohne_heilbar, root=BLOG_DIR, quick=True)
            if "läuft ohne Politur" in f[1]]:
        failures.append("C36: die rote Lesbarkeits-Sackgasse bleibt "
                        "unentdeckt (#712).")

    # (d) Der Schreiber misst nicht mehr vor dem Schreiben (#612-Lehre).
    blinder_schreiber = dict(echte_c36, **{
        "news_writer.py": echte_c36["news_writer.py"].replace(
            "        rumpf, flesch, lesbarkeit_status = lesbarkeit_sichern"
            "(rumpf, slug)",
            "        flesch, lesbarkeit_status = None, 'ungeprüft'", 1)})
    if blinder_schreiber["news_writer.py"] == echte_c36["news_writer.py"]:
        failures.append("C36: Sabotage ‚Schreiber misst nicht‘ konnte nicht "
                        "eingespielt werden (Anker fehlt in news_writer.py).")
    elif not [f for f in c36_nachsorge_beweist_die_kennzahl(
            blinder_schreiber, root=BLOG_DIR, quick=True)
            if "nicht verdrahtet" in f[1]]:
        failures.append("C36: ein Schreiber ohne Lesbarkeits-Messung bleibt "
                        "unentdeckt (#712).")

    # (e) Die Nachsorge-Auswahl des Heilers verschwindet: die gemeldete
    #     read_draft-Klasse hätte wieder keinen Adressaten.
    ohne_auswahl = dict(echte_c36, **{
        "lesbarkeit_heiler.py": echte_c36["lesbarkeit_heiler.py"].replace(
            "def hole_entwuerfe(", "def hole_entwuerfe_aus(", 1)})
    if ohne_auswahl["lesbarkeit_heiler.py"] == echte_c36["lesbarkeit_heiler.py"]:
        failures.append("C36: Sabotage ‚--entwuerfe entfernt‘ konnte nicht "
                        "eingespielt werden (Anker fehlt in lesbarkeit_heiler.py).")
    elif not [f for f in c36_nachsorge_beweist_die_kennzahl(
            ohne_auswahl, root=BLOG_DIR, quick=True)
            if "--entwuerfe" in f[1]]:
        failures.append("C36: eine fehlende Nachsorge-Auswahl bleibt "
                        "unentdeckt (#712).")

    # (f) Der Test der Schreibersicherung verschwindet: das Versprechen wäre
    #     wieder Prosa (kein anderer Vertrag prüft diese Datei).
    leerer_wurzel = tempfile.mkdtemp(prefix="c36-ohne-test-")
    if not [f for f in c36_nachsorge_beweist_die_kennzahl(
            echte_c36, root=leerer_wurzel, quick=True)
            if "test_news_writer_lesbarkeit.py fehlt" in f[1]]:
        failures.append("C36: eine fehlende Schreibersicherungs-Testdatei "
                        "bleibt unentdeckt (#712).")

    # (f) Die Kette verliert den Aufruf der Nachsorge: dann fährt niemand die
    #     read_draft-Klasse, und der Report meldet sie Woche für Woche erneut.
    kette_wurzel = tempfile.mkdtemp(prefix="c36-ohne-kette-")
    os.makedirs(os.path.join(kette_wurzel, "scripts", "tests"))
    for name in ("test_endredaktion.py", "test_news_writer_lesbarkeit.py"):
        with open(os.path.join(kette_wurzel, "scripts", "tests", name), "w",
                  encoding="utf-8") as fh:
            fh.write(_read(os.path.join(BLOG_DIR, "scripts", "tests", name)))
    os.makedirs(os.path.join(kette_wurzel, ".github", "workflows"))
    with open(os.path.join(kette_wurzel, ".github", "workflows",
                           C36_KETTE_WORKFLOW), "w", encoding="utf-8") as fh:
        fh.write("# Sabotage: die Kette fährt die Nachsorge nicht.\n")
    if not [f for f in c36_nachsorge_beweist_die_kennzahl(
            echte_c36, root=kette_wurzel, quick=True)
            if "ruft die Nachsorge-Auswahl nicht" in f[1]]:
        failures.append("C36: eine Kette ohne Nachsorge-Aufruf bleibt "
                        "unentdeckt (#712).")

    # --- C37: Der Befund hat einen Schließpfad (Pinterest P8, #729) --------
    # Ein Befund ohne Heiler ist ein Dauerläufer: P8 zählte fünf Hashtags,
    # heilte sie aber nie – der Watchdog schließt nur bei Exit 0, das Issue
    # konnte also nie zugehen. Vier Sabotagen, ein Ergebnis.
    echte_c37 = {name: _read(os.path.join(BLOG_DIR, "scripts", name))
                 for name in (C37_MODUL, C37_SCHLIESSPFAD,
                              "pinterest_seo_healer.py") + C37_NUTZER}
    echte_wflows_c37 = {C37_WORKFLOW: _read(os.path.join(
        BLOG_DIR, ".github", "workflows", C37_WORKFLOW))}
    if c37_befund_hat_einen_schliespfad(echte_c37, echte_wflows_c37,
                                        root=BLOG_DIR, quick=True):
        failures.append("C37: der echte Zustand wird beanstandet: "
                        f"{c37_befund_hat_einen_schliespfad(echte_c37, echte_wflows_c37, root=BLOG_DIR, quick=True)}")

    # (a) Der Heiler verschwindet aus dem Melder: der Befund wäre wieder ein
    #     Dauerläufer, das Issue könnte nie zugehen (#729).
    ohne_heiler = dict(echte_c37, **{
        # ALLE Heiler-Aufrufe des Melders entfernen: der Melder hat zwei
        # Stellen (Pruefung und Selbsttest) - wer nur eine sabotiert, laesst
        # die andere stehen und die Regel schweigt zu Unrecht.
        C37_SCHLIESSPFAD: echte_c37[C37_SCHLIESSPFAD].replace(
            "ph.heile(", "kein_heiler(")})
    if ohne_heiler[C37_SCHLIESSPFAD] == echte_c37[C37_SCHLIESSPFAD]:
        failures.append("C37: Sabotage ‚Heiler entfernt‘ konnte nicht "
                        "eingespielt werden (Anker fehlt).")
    elif not [f for f in c37_befund_hat_einen_schliespfad(
            ohne_heiler, echte_wflows_c37, root=BLOG_DIR, quick=True)
            if "ph.heile(" in f[1]]:
        failures.append("C37: ein Melder ohne Heiler bleibt unentdeckt (#729).")

    # (b) Ein Schreiber führt wieder ein eigenes Hashtag-Maximum: zwei Zahlen
    #     im Haus, die auseinanderlaufen können (#585).
    zweites_max = dict(echte_c37, **{
        "pinterest_seo_healer.py": echte_c37["pinterest_seo_healer.py"].replace(
            "HASHTAG_MAX = ph.HASHTAG_MAX", "HASHTAG_MAX = 3", 1)})
    if zweites_max["pinterest_seo_healer.py"] == echte_c37["pinterest_seo_healer.py"]:
        failures.append("C37: Sabotage ‚eigenes Maximum‘ konnte nicht "
                        "eingespielt werden (Anker fehlt).")
    elif not [f for f in c37_befund_hat_einen_schliespfad(
            zweites_max, echte_wflows_c37, root=BLOG_DIR, quick=True)
            if "eigenes Hashtag-" in f[1]]:
        failures.append("C37: ein zweites Hashtag-Maximum bleibt unentdeckt "
                        "(#585).")

    # (c) Der Heiler hält einen regelwidrigen Text wieder für gültig (der
    #     Widerspruch Prüfer/Heiler aus #729).
    blind_heiler = dict(echte_c37, **{
        "pinterest_seo_healer.py": echte_c37["pinterest_seo_healer.py"].replace(
            "ph.ist_konform(", "bool(")})
    if blind_heiler["pinterest_seo_healer.py"] == echte_c37["pinterest_seo_healer.py"]:
        failures.append("C37: Sabotage ‚Heiler prüft Tags nicht‘ konnte nicht "
                        "eingespielt werden (Anker fehlt).")
    elif not [f for f in c37_befund_hat_einen_schliespfad(
            blind_heiler, echte_wflows_c37, root=BLOG_DIR, quick=True)
            if "Konformität nicht über die SSOT" in f[1]]:
        failures.append("C37: ein Heiler, der die Hashtag-Regel nicht mehr "
                        "fragt, bleibt unentdeckt (#729).")

    # (d) Ein Artikel wird mit fünf Hashtags geboren: die Wirkung am Bestand
    #     muss C37 rot machen, BEVOR der Watchdog ein Issue eröffnet.
    bestand_wurzel = tempfile.mkdtemp(prefix="c37-bestand-")
    os.makedirs(os.path.join(bestand_wurzel, "content", "posts", "fixture"))
    with open(os.path.join(bestand_wurzel, "content", "posts", "fixture",
                           "index.md"), "w", encoding="utf-8") as fh:
        fh.write('---\npin_description: "*Werbung | Text. #a1b #b2c #c3d #d4e #e5f"\n---\n\nText.\n')
    if not [f for f in c37_befund_hat_einen_schliespfad(
            echte_c37, echte_wflows_c37, root=bestand_wurzel, quick=True)
            if "5 Hashtags" in f[1] and "pin_description" in f[1]]:
        failures.append("C37: eine fehlerhafte pin_description im Bestand "
                        "bleibt unentdeckt – der Vertrag wirkt nur auf Papier.")

    # (e) Die Auslieferung fährt den Heiler nicht mehr: der beste Befund
    #     bliebe stehen, weil ihn niemand saniert.
    # Der Kommentar im Workflow zaehlt nicht: der Aufruf muss ALLE im
    # Workflow verschwinden, sonst bleibt ein Fahrer stehen.
    wf_ohne_fix = {C37_WORKFLOW: echte_wflows_c37[C37_WORKFLOW].replace(
        "pinterest_check.py --fix", "pinterest_check.py")}
    if wf_ohne_fix[C37_WORKFLOW] == echte_wflows_c37[C37_WORKFLOW]:
        failures.append("C37: Sabotage ‚Watchdog ohne --fix‘ konnte nicht "
                        "eingespielt werden (Anker fehlt).")
    elif not [f for f in c37_befund_hat_einen_schliespfad(
            echte_c37, wf_ohne_fix, root=BLOG_DIR, quick=True)
            if "--fix" in f[1] and "ruft" in f[1]]:
        failures.append("C37: ein Watchdog ohne Heiler-Aufruf bleibt "
                        "unentdeckt (#729).")

    # (f) Der Regressionstest verschwindet: das Versprechen wäre wieder Prosa.
    leerer_wurzel_c37 = tempfile.mkdtemp(prefix="c37-ohne-test-")
    if not [f for f in c37_befund_hat_einen_schliespfad(
            echte_c37, echte_wflows_c37, root=leerer_wurzel_c37, quick=True)
            if "ungetestet" in f[1] or "fehlt" in f[1]]:
        failures.append("C37: eine fehlende Testdatei bleibt unentdeckt.")

    # --- C38: Werkzeug blockiert nie die Auslieferung (#740) ---------------
    # Der echte Baum muss still bleiben. Jede Sabotage stellt den Zustand vom
    # 14.10.2026 wieder her: zehn rote Deploys hintereinander, Live-Stand
    # eingefroren – wegen eines fehlenden Wörterbuchs.
    c38_dateien = ("werkzeugbefund.py", "blustradius_register.py",
                   "measurement_chain.py", "bot_watchdog.py",
                   "publication_release.py")
    echte_c38 = {name: _read(os.path.join(BLOG_DIR, "scripts", name))
                 for name in c38_dateien}
    echte_c38_befunde = c38_werkzeug_blockiert_nie(
        echte_c38, wflows_echt, root=BLOG_DIR, python_bin=sys.executable)
    if echte_c38_befunde:
        failures.append(f"C38: der echte Zustand wird beanstandet: "
                        f"{echte_c38_befunde}")
    # (a) Der gemeinsame Meldeweg verschwindet – jeder Schritt bastelte sich
    #     wieder seinen eigenen, und genau das war die Fehlerklasse.
    ohne_melder = dict(echte_c38, **{"werkzeugbefund.py": ""})
    if not [f for f in c38_werkzeug_blockiert_nie(
            ohne_melder, wflows_echt, root=BLOG_DIR, python_bin=sys.executable)
            if "werkzeugbefund.py" in f[1]]:
        failures.append("C38: ein fehlender gemeinsamer Meldeweg bleibt "
                        "unentdeckt (#740).")
    # (b) Der Sammler fällt aus dem Deploy: gemeldete Werkzeugbefunde kämen
    #     nie beim Siegel an – der Lauf wäre still grün.
    ohne_sammler = dict(wflows_echt)
    for pfad in list(ohne_sammler):
        if os.path.basename(pfad) == "deploy.yml":
            ohne_sammler[pfad] = ohne_sammler[pfad].replace(
                C38_SAMMLER_ID, "id: irgendwas_anderes")
    if not [f for f in c38_werkzeug_blockiert_nie(
            echte_c38, ohne_sammler, root=BLOG_DIR, python_bin=sys.executable)
            if "Sammelschritt" in f[1]]:
        failures.append("C38: ein Deploy ohne Sammelschritt bleibt unentdeckt "
                        "(#740).")
    # (c) Der Release fragt die Messkette nicht mehr vorher: der Befund käme
    #     wieder als Traceback nach dem Hugo-Build.
    ohne_vorflug = dict(echte_c38, **{
        "publication_release.py": echte_c38["publication_release.py"].replace(
            "measurement_chain", "kein_vorflug")})
    if not [f for f in c38_werkzeug_blockiert_nie(
            ohne_vorflug, wflows_echt, root=BLOG_DIR, python_bin=sys.executable)
            if "VOR der Nachfüllung" in f[1]]:
        failures.append("C38: ein Release ohne Messketten-Vorflug bleibt "
                        "unentdeckt (#740).")
    # (d) Der Watchdog verliert die Klassenauskunft: sein Ticket müsste
    #     wieder fragen, statt zu urteilen (Lektion WF-A535 #529).
    ohne_klasse = dict(echte_c38, **{
        "bot_watchdog.py": echte_c38["bot_watchdog.py"].replace(
            "def blockade_klasse(", "def _stillgelegt(")})
    if not [f for f in c38_werkzeug_blockiert_nie(
            ohne_klasse, wflows_echt, root=BLOG_DIR, python_bin=sys.executable)
            if "blockade_klasse" in f[1]]:
        failures.append("C38: ein Watchdog ohne Klassenauskunft bleibt "
                        "unentdeckt (#740).")
    # (e) Der Regressionstest verschwindet: der Vertrag wäre wieder Prosa.
    leerer_wurzel_c38 = tempfile.mkdtemp(prefix="c38-ohne-test-")
    if not [f for f in c38_werkzeug_blockiert_nie(
            echte_c38, wflows_echt, root=leerer_wurzel_c38,
            python_bin=sys.executable)
            if "ungetestet" in f[1]]:
        failures.append("C38: eine fehlende Testdatei bleibt unentdeckt.")

    # --- C39: Eine Wache ist ganz oder gar nicht (#783) --------------------
    # Vier Proben: halbe Wache, ganze Wache, fehlende Wache, fehlende
    # Verdrahtung. Die ersten beiden laufen über einen echten Mini-Baum – die
    # Wache wird dabei NICHT ausgeführt, nur gelesen.
    echte_c39 = {name: _read(os.path.join(BLOG_DIR, "scripts", name))
                 for name in (C39_WACHE,) + tuple(
                     os.path.basename(p) for p in sorted(
                         glob.glob(os.path.join(BLOG_DIR, "scripts", "*.py"))))}
    if c39_wache_ist_ganz_oder_gar_nicht(echte_c39, wflows_echt, root=BLOG_DIR):
        failures.append("C39: der echte Zustand wird beanstandet: "
                        f"{c39_wache_ist_ganz_oder_gar_nicht(echte_c39, wflows_echt, root=BLOG_DIR)}")
    # (a) Die Wache fehlt: der Vertrag muss laut werden, nicht still.
    ohne_wache = dict(echte_c39, **{C39_WACHE: ""})
    if not [f for f in c39_wache_ist_ganz_oder_gar_nicht(
            ohne_wache, wflows_echt, root=BLOG_DIR, live=False)
            if "fehlt" in f[1]]:
        failures.append("C39: eine fehlende Wachen-Vertrag-Wache bleibt unentdeckt (#783).")
    # (b) Eine Klasse verschwindet aus der Wache.
    ohne_klasse = dict(echte_c39, **{
        C39_WACHE: echte_c39[C39_WACHE].replace("W2-HALBER-AUFRUF",
                                                "W2-STILLGELEGT")})
    if not [f for f in c39_wache_ist_ganz_oder_gar_nicht(
            ohne_klasse, wflows_echt, root=BLOG_DIR, live=False)
            if "W2-HALBER-AUFRUF" in f[1]]:
        failures.append("C39: eine entfernte Wachen-Klasse bleibt unentdeckt (#783).")
    # (c) Die Verdrahtung fällt: das Gate ruft den Vertrag nicht mehr.
    ohne_gate = {k: (v.replace(C39_GATE_AUFRUF, "governance_contract.py")
                     if os.path.basename(str(k)) == C39_GATE else v)
                 for k, v in wflows_echt.items()}
    if not [f for f in c39_wache_ist_ganz_oder_gar_nicht(
            echte_c39, ohne_gate, root=BLOG_DIR, live=False)
            if "läuft C39 in keinem Gate" in f[1]]:
        failures.append("C39: ein Gate ohne Vertrags-Aufruf bleibt unentdeckt (#783).")
    # (d) LIVE-Probe auf einem Mini-Baum: halbe Wache wird gemeldet, ganze
    #     Wache bleibt still – sonst wäre der Vertrag ein Fehlalarm-Generator.
    mini = tempfile.mkdtemp(prefix="c39-mini-")
    os.makedirs(os.path.join(mini, "scripts", "tests"), exist_ok=True)
    with open(os.path.join(mini, "scripts", "tests", C39_TEST), "w",
              encoding="utf-8") as fh:
        fh.write("# Platzhalter: nur die Existenz wird geprüft.\n")
    with open(os.path.join(mini, "scripts", "halbe.py"), "w", encoding="utf-8") as fh:
        fh.write("def main():\n    return faustregel_kontext(_bestand_texte())\n\n"
                 "main()\n")
    if not [f for f in c39_wache_ist_ganz_oder_gar_nicht(
            echte_c39, wflows_echt, root=mini)
            if "W2-HALBER-AUFRUF" in f[1]]:
        failures.append("C39: eine halbe Wache im Mini-Baum bleibt unentdeckt (#783).")
    with open(os.path.join(mini, "scripts", "halbe.py"), "w", encoding="utf-8") as fh:
        fh.write("def _bestand_texte():\n    return {}\n\n\n"
                 "def faustregel_kontext(texte):\n    return texte\n\n\n"
                 "def main():\n    return faustregel_kontext(_bestand_texte())\n\n\n"
                 "main()\n")
    if [f for f in c39_wache_ist_ganz_oder_gar_nicht(
            echte_c39, wflows_echt, root=mini)
            if "W2-HALBER-AUFRUF" in f[1] or "W3-HALBE-KONSTANTE" in f[1]]:
        failures.append("C39: eine VOLLSTÄNDIGE Wache im Mini-Baum wird "
                        "beanstandet – der Vertrag wäre ein Fehlalarm (#783).")

    # --- C40: Keine Fremdmessung (#806) -------------------------------------
    # Sechs Proben: der echte Aufbau ist heil, und jede Sabotage wird laut – Wache
    # fehlt, Klasse entfernt, Gate ruft den Vertrag nicht, nicht im vertraglichen
    # Minimum, Regressionstest fehlt, Live-Lauf über einen Mini-Baum (Spur wird
    # gemeldet, sauberer Baum bleibt still – sonst wäre der Vertrag ein
    # Fehlalarm-Generator).
    echte_c40 = {name: _read(os.path.join(BLOG_DIR, "scripts", name))
                 for name in (C40_WACHE,) + tuple(
                     os.path.basename(p) for p in sorted(
                         glob.glob(os.path.join(BLOG_DIR, "scripts", "*.py"))))}
    heil_c40 = c40_keine_fremdmessung(echte_c40, wflows_echt, root=BLOG_DIR, live=False)
    if heil_c40:
        failures.append(f"C40: der echte Aufbau wird beanstandet: {heil_c40}")
    # (a) Die Wache fehlt: der Vertrag muss laut werden, nicht still.
    if not [f for f in c40_keine_fremdmessung(
            dict(echte_c40, **{C40_WACHE: ""}), wflows_echt, root=BLOG_DIR, live=False)
            if "fehlt" in f[1]]:
        failures.append("C40: eine fehlende Fremdmessung-Sperre bleibt unentdeckt (#806).")
    # (b) Eine Klasse verschwindet aus der Wache.
    ohne_klasse_c40 = dict(echte_c40, **{
        C40_WACHE: echte_c40[C40_WACHE].replace("F4-GEBAUT", "F4-STILLGELEGT")})
    if not [f for f in c40_keine_fremdmessung(
            ohne_klasse_c40, wflows_echt, root=BLOG_DIR, live=False)
            if "F4-GEBAUT" in f[1]]:
        failures.append("C40: eine entfernte Klasse der Sperre bleibt unentdeckt (#806).")
    # (c) Die Verdrahtung fällt: das Gate ruft den Vertrag nicht mehr.
    ohne_gate_c40 = {k: (v.replace(C40_GATE_AUFRUF, "governance_contract.py")
                         if os.path.basename(str(k)) == C40_GATE else v)
                     for k, v in wflows_echt.items()}
    if not [f for f in c40_keine_fremdmessung(
            echte_c40, ohne_gate_c40, root=BLOG_DIR, live=False)
            if "läuft C40 in keinem Gate" in f[1]]:
        failures.append("C40: ein Gate ohne Vertrags-Aufruf bleibt unentdeckt (#806).")
    # (d) Die Sperre fällt aus dem vertraglichen Minimum: ihr Selbsttest liefe nie.
    _guards_vorher = list(GUARDS)
    try:
        GUARDS.remove(C40_WACHE)
        if not [f for f in c40_keine_fremdmessung(
                echte_c40, wflows_echt, root=BLOG_DIR, live=False)
                if "vertraglichen Minimum" in f[1]]:
            failures.append("C40: eine Sperre außerhalb des vertraglichen Minimums bleibt "
                            "unentdeckt (#806).")
    finally:
        GUARDS[:] = _guards_vorher
    # (e) Der Regressionstest verschwindet: der Vertrag wäre wieder Prosa.
    leere_wurzel_c40 = tempfile.mkdtemp(prefix="c40-ohne-test-")
    if not [f for f in c40_keine_fremdmessung(
            echte_c40, wflows_echt, root=leere_wurzel_c40, live=False)
            if "Regressionstest" in f[1]]:
        failures.append("C40: eine fehlende Testdatei bleibt unentdeckt (#806).")
    # (f) LIVE-Probe auf einem Mini-Baum: Spur wird gemeldet, sauberer Baum bleibt still.
    mini_c40 = tempfile.mkdtemp(prefix="c40-mini-")
    os.makedirs(os.path.join(mini_c40, "scripts", "tests"), exist_ok=True)
    with open(os.path.join(mini_c40, "scripts", "tests", C40_TEST), "w",
              encoding="utf-8") as fh:
        fh.write("# Platzhalter: nur die Existenz wird geprüft.\n")
    with open(os.path.join(mini_c40, "scripts", "ok.py"), "w", encoding="utf-8") as fh:
        fh.write("print('sauber')\n")
    laut_c40 = [f for f in c40_keine_fremdmessung(
        echte_c40, wflows_echt, root=mini_c40)
        if f[1].startswith(("F1-", "F2-", "F3-", "F4-"))]
    if laut_c40:
        failures.append("C40: ein SAUBERER Mini-Baum wird beanstandet – der Vertrag "
                        f"wäre ein Fehlalarm: {laut_c40}")
    _c40_mod, _c40_fehler = _c40_modul(BLOG_DIR)
    if _c40_mod is None:
        failures.append(f"C40: {_c40_fehler}")
        _c40_beispiel = "x"
    else:
        _c40_beispiel = _c40_mod.BEISPIEL_ANBINDUNG
    with open(os.path.join(mini_c40, "scripts", "leck.py"), "w", encoding="utf-8") as fh:
        fh.write("# " + _c40_beispiel + "\n")
    if not [f for f in c40_keine_fremdmessung(echte_c40, wflows_echt, root=mini_c40)
            if f[1].startswith("F2-ANBINDUNG")]:
        failures.append("C40: eine Anbindung im Mini-Baum bleibt unentdeckt (#806).")

    # --- C41: Der Schreiber misst vor dem Schreiben (Issue #806) -----------
    # Der Report #806 nannte zwei Entwuerfe unter der Publish-Schwelle – beide
    # aus der Rolle „Claude“, die ohne Messung in den Vorrat schrieb. Fuenf
    # Sabotagen, ein Ergebnis: kein Schreiber darf ohne Garantie schreiben,
    # und die Messung muss VOR dem Schreiben sitzen.
    echte_c41 = {name: _read(os.path.join(BLOG_DIR, "scripts", name))
                 for name in (C41_MODUL,) + C41_SCHREIBER}
    if c41_schreiber_misst_vor_dem_schreiben(echte_c41, root=BLOG_DIR,
                                              quick=True):
        failures.append("C41: der echte Zustand wird beanstandet: "
                        f"{c41_schreiber_misst_vor_dem_schreiben(echte_c41, root=BLOG_DIR, quick=True)}")

    # (a) Die Garantie verschwindet aus einer Bahn: der Ausschuss entsteht
    #     wieder im Generator und wird erst Wochen später gemeldet.
    ohne_garantie = dict(echte_c41, **{
        "claude_writer.py": echte_c41["claude_writer.py"].replace(
            "    if provider != \"offline\" and lesbarkeit_schreiber is not None:\n"
            "        rumpf, flesch, lesbarkeit_status = lesbarkeit_schreiber.sichern(rumpf, slug)\n",
            "    if provider != \"offline\":\n"
            "        pass\n", 1)})
    if ohne_garantie["claude_writer.py"] == echte_c41["claude_writer.py"]:
        failures.append("C41: Sabotage ‚Garantie entfernt‘ konnte nicht "
                        "eingespielt werden (Anker fehlt in claude_writer.py).")
    elif not [f for f in c41_schreiber_misst_vor_dem_schreiben(
            ohne_garantie, root=BLOG_DIR, quick=True)
            if "nutzt die Schreiber-Garantie nicht" in f[1]
            or "nicht verdrahtet" in f[1]]:
        failures.append("C41: ein Schreiber ohne Garantie bleibt unentdeckt (#806).")

    # (b) Die Messung kommt NACH dem Schreiben: der Befund käme zu spät.
    spaeter_gemessen = dict(echte_c41, **{
        "claude_writer.py": echte_c41["claude_writer.py"].replace(
            "        rumpf, flesch, lesbarkeit_status = lesbarkeit_schreiber.sichern(rumpf, slug)\n",
            "        rumpf = rumpf\n", 1).replace(
            "    path = post_utils.write_post(slug, content)\n",
            "    path = post_utils.write_post(slug, content)\n"
            "    rumpf, flesch, lesbarkeit_status = lesbarkeit_schreiber.sichern(rumpf, slug)\n", 1)})
    if spaeter_gemessen["claude_writer.py"] == echte_c41["claude_writer.py"]:
        failures.append("C41: Sabotage ‚Messung nach dem Schreiben‘ konnte "
                        "nicht eingespielt werden (Anker fehlt in claude_writer.py).")
    elif not [f for f in c41_schreiber_misst_vor_dem_schreiben(
            spaeter_gemessen, root=BLOG_DIR, quick=True)
            if "BEVOR er misst" in f[1]]:
        failures.append("C41: ein Schreiber, der erst nach dem Schreiben misst, "
                        "bleibt unentdeckt (#806).")

    # (c) Die Garantie fuehrt eine eigene Schwelle: zweite Wahrheit im Haus.
    eigene_zahl_c41 = dict(echte_c41, **{
        C41_MODUL: echte_c41[C41_MODUL].replace(
            "r = rc if rc_mod is _STD else rc_mod",
            "NEW_FLESCH_MIN = 60.0\n    r = rc if rc_mod is _STD else rc_mod", 1)})
    if eigene_zahl_c41[C41_MODUL] == echte_c41[C41_MODUL]:
        failures.append("C41: Sabotage ‚eigene Schwelle‘ konnte nicht "
                        "eingespielt werden (Anker fehlt in lesbarkeit_schreiber.py).")
    elif not [f for f in c41_schreiber_misst_vor_dem_schreiben(
            eigene_zahl_c41, root=BLOG_DIR, quick=True)
            if "definiert die Flesch-Schwelle selbst" in f[1]]:
        failures.append("C41: eine zweite Flesch-Zahl bleibt unentdeckt (#585).")

    # (d) Das Tor verschwindet: eine Heilung ohne Wirkungsnachweis ist Papier.
    ohne_tor = dict(echte_c41, **{
        C41_MODUL: echte_c41[C41_MODUL].replace(
            "        gruende = h.verifiziere(slug, content, neu)\n",
            "        gruende = []\n", 1)})
    if ohne_tor[C41_MODUL] == echte_c41[C41_MODUL]:
        failures.append("C41: Sabotage ‚Tor entfernt‘ konnte nicht eingespielt "
                        "werden (Anker fehlt in lesbarkeit_schreiber.py).")
    elif not [f for f in c41_schreiber_misst_vor_dem_schreiben(
            ohne_tor, root=BLOG_DIR, quick=True)
            if "ruft das Tor" in f[1]]:
        failures.append("C41: eine Garantie ohne Tor bleibt unentdeckt (C25/#806).")

    # (e) Der Regressionstest verschwindet: das Versprechen waere wieder Prosa.
    leere_wurzel_c41 = tempfile.mkdtemp(prefix="c41-ohne-test-")
    if not [f for f in c41_schreiber_misst_vor_dem_schreiben(
            echte_c41, root=leere_wurzel_c41, quick=True)
            if "fehlt" in f[1] and "ungetestet" in f[1]]:
        failures.append("C41: eine fehlende Testdatei bleibt unentdeckt (#806).")

    # --- C42: Jeder Gate-Schritt hat einen lebenden Erzeuger (Issue #806) ----
    # Der Report #806 fuehrte zwei „Datenlage offen“-Zeilen, die aus Schritten
    # kamen, deren Messquelle es nicht (mehr) gab. Drei Sabotagen, ein Ergebnis.
    echte_schritte_c42, _fehler_c42 = _gate_schritte(BLOG_DIR)
    if c42_gate_schritt_hat_erzeuger(echte_schritte_c42, STEP_SIGNATURES,
                                     root=BLOG_DIR):
        failures.append("C42: der echte Zustand wird beanstandet: "
                        f"{c42_gate_schritt_hat_erzeuger(echte_schritte_c42, STEP_SIGNATURES, root=BLOG_DIR)}")

    # (a) Ein Schritt ohne Erzeuger: die Zeile „Datenlage offen“ käme zurück.
    toter_schritt = dict(echte_schritte_c42 or {}, **{
        "datenimport-alt": {"report": "DATENIMPORT-ALT-REPORT.md",
                            "label": "Datenimport (entfernter Dienst)"}})
    if not [f for f in c42_gate_schritt_hat_erzeuger(
            toter_schritt, STEP_SIGNATURES, root=BLOG_DIR)
            if "benennt keinen Erzeuger" in f[1]]:
        failures.append("C42: ein Gate-Schritt ohne Erzeuger bleibt unentdeckt "
                        "(#806).")

    # (b) Der Erzeuger existiert nicht mehr: die Quelle ist weg, der Schritt
    #     meldet trotzdem weiter.
    with_signature = dict(STEP_SIGNATURES, **{
        "datenimport-alt": (r"--emit\s+datenimport-alt\b",
                            r"entfernter_import\.py")})
    if not [f for f in c42_gate_schritt_hat_erzeuger(
            toter_schritt, with_signature, root=BLOG_DIR)
            if "keinen lebenden Erzeuger mehr" in f[1]]:
        failures.append("C42: ein Schritt ohne lebenden Erzeuger bleibt "
                        "unentdeckt (#806).")

    # (c) Ein Schritt ohne Report und ohne erklärte Ausnahme: ein stiller
    #     Sammelplatz für Schritte, die nichts messen.
    stiller_schritt = dict(echte_schritte_c42 or {}, **{
        "ohne-erzeuger": {"report": "", "label": "Nirgends"}})
    if not [f for f in c42_gate_schritt_hat_erzeuger(
            stiller_schritt, STEP_SIGNATURES, root=BLOG_DIR)
            if "keinen erklärten Erzeuger" in f[1]]:
        failures.append("C42: ein Schritt ohne Report und ohne Ausnahme bleibt "
                        "unentdeckt (#806).")

    # --- C43: Ein geparktes Ziel ist kein Pin-Ziel (Issue #822) --------------
    # Vier Sabotagen, ein Ergebnis: Ohne Quelle, ohne richtige Menge, ohne
    # Heiler und ohne Fahrer muss der Vertrag rot werden.
    c43_namen = ("pinterest_check.py", "pinterest_ziele.py", "pinterest_link_guard.py")
    echte_c43 = {name: _read(os.path.join(BLOG_DIR, "scripts", name))
                 for name in c43_namen}
    echte_wflows_c43 = {"pinterest-watchdog.yml":
                        _read(os.path.join(BLOG_DIR, ".github", "workflows",
                                           "pinterest-watchdog.yml"))}
    if c43_geparktes_ziel_ist_kein_pin_ziel(echte_c43, echte_wflows_c43, root=BLOG_DIR):
        failures.append("C43: der echte Zustand wird beanstandet: "
                        f"{c43_geparktes_ziel_ist_kein_pin_ziel(echte_c43, echte_wflows_c43, root=BLOG_DIR)}")

    # (a) Ohne Ziel-SSOT gibt es keine Antwort auf „ist das noch ein Artikel?“
    ohne_ssot = {n: t for n, t in echte_c43.items() if n != "pinterest_ziele.py"}
    if not [f for f in c43_geparktes_ziel_ist_kein_pin_ziel(
            ohne_ssot, echte_wflows_c43, root=BLOG_DIR)
            if "keine Stelle" in f[1]]:
        failures.append("C43: eine fehlende Ziel-SSOT bleibt unentdeckt (#822).")

    # (b) Ein Melder ohne Heiler: der Befund wäre wieder ein Dauerläufer.
    ohne_heiler = dict(echte_c43, **{
        "pinterest_check.py": echte_c43["pinterest_check.py"].replace(
            "pz.heile(", "pz_heile_nicht(")})
    if not [f for f in c43_geparktes_ziel_ist_kein_pin_ziel(
            ohne_heiler, echte_wflows_c43, root=BLOG_DIR)
            if "pz.heile(" in f[1]]:
        failures.append("C43: ein P14 ohne Heiler bleibt unentdeckt (#822).")

    # (c) Eine Wache ohne Fahrer: genau der Zustand, in dem der Befund
    #     entstanden ist (pinterest_link_guard lief in keinem Workflow).
    ohne_fahrer = {"pinterest-watchdog.yml": echte_wflows_c43["pinterest-watchdog.yml"]
                   .replace("pinterest_link_guard.py", "pinterest_link_guard_aus.py")}
    if not [f for f in c43_geparktes_ziel_ist_kein_pin_ziel(
            echte_c43, ohne_fahrer, root=BLOG_DIR)
            if "ohne Fahrer" in f[1]]:
        failures.append("C43: eine Zielwache ohne Fahrer bleibt unentdeckt (#822).")

    # (d) Eine geparkte URL mit erklärter Weiterleitung ist Betriebszustand –
    #     wer sie als Defekt meldet, baut #822 nach. Das prüft der Selbsttest
    #     des Melders selbst.
    if not [f for f in c43_geparktes_ziel_ist_kein_pin_ziel(
            dict(echte_c43, **{"pinterest_check.py": echte_c43["pinterest_check.py"]
                               .replace("if geparkt and eintrag:", "if False:")}),
            echte_wflows_c43, root=BLOG_DIR)
            if "nicht an den Parkstand gebunden" in f[1]]:
        failures.append("C43: die Betriebszustand-Ausnahme ist nicht belegt (#822).")

    # --- C47: Grammatik ist Morphologie, nicht Meinung (30.10.2026) ---------
    # Fünf Sabotagen – ohne Kongruenz-Ebene, ohne Lexikon, ohne Negativ-Probe,
    # mit vertauschter Reihenfolge (Cover vor Titel) und mit fehlendem
    # Selbsttest-Aufruf – müssen den Vertrag rot machen. Der echte Zustand
    # bleibt still (erster Block). Eine Regel, die nur den Ist-Zustand kennt,
    # ist eine Momentaufnahme, kein Vertrag.
    c47_wache = _read(os.path.join(BLOG_DIR, "scripts", "grammar_check.py"))
    c47_workflows = {"blog-health-daily.yml":
                     _read(os.path.join(BLOG_DIR, ".github", "workflows",
                                        "blog-health-daily.yml"))}
    c47_scripts = {"grammar_check.py": c47_wache}
    if c47_grammatik_kongruenz(c47_scripts, c47_workflows, root=BLOG_DIR):
        failures.append("C47: der echte Zustand wird beanstandet: "
                        f"{c47_grammatik_kongruenz(c47_scripts, c47_workflows, root=BLOG_DIR)}")
    # (a) Die Kongruenz-Ebene fällt aus der Wache heraus.
    if not [f for f in c47_grammatik_kongruenz(
            {"grammar_check.py": c47_wache.replace("def kongruenz_funde(", "def weg(")},
            c47_workflows, root=BLOG_DIR) if "kongruenz_funde" in f[1]]:
        failures.append("C47: eine Wache ohne Kongruenz-Prüfung bleibt unentdeckt.")
    # (b) Der Selbsttest verliert seine Falsch-Positiv-Sperren.
    if not [f for f in c47_grammatik_kongruenz(
            {"grammar_check.py": c47_wache.replace("Relativpronomen", "X")},
            c47_workflows, root=BLOG_DIR) if "Relativpronomen" in f[1]]:
        failures.append("C47: ein Selbsttest ohne Falsch-Positiv-Probe bleibt unentdeckt.")
    # (c) Das Lexikon fehlt oder ist zu klein.
    leer = os.path.join(BLOG_DIR, "scripts", "_c47_leerer_baum")
    try:
        os.makedirs(leer, exist_ok=True)
        if not [f for f in c47_grammatik_kongruenz(
                c47_scripts, c47_workflows, root=leer) if "fehlt" in f[1]]:
            failures.append("C47: ein fehlendes Genus-Lexikon bleibt unentdeckt.")
    finally:
        try:
            os.rmdir(leer)
        except OSError:
            pass
    # (d) Die Titel-Heilung läuft NACH der Cover-Heilung.
    zeilen = c47_workflows["blog-health-daily.yml"].splitlines(keepends=True)
    titel_zeilen = [z for z in zeilen if "grammar_check.py --fix-titel" in z]
    if not titel_zeilen:
        failures.append("C47: der Selbsttest findet die Titel-Heilung im "
                        "Workflow nicht (Verdrahtung geändert?).")
    else:
        ohne_titel = [z for z in zeilen if "grammar_check.py --fix-titel" not in z]
        ziel = [i for i, z in enumerate(ohne_titel) if "check_covers.py --fix" in z]
        if not ziel:
            failures.append("C47: der Selbsttest findet die Cover-Heilung im "
                            "Workflow nicht (Verdrahtung geändert?).")
        else:
            verdreht = "".join(ohne_titel[:ziel[0] + 1] + titel_zeilen
                               + ohne_titel[ziel[0] + 1:])
            if not [f for f in c47_grammatik_kongruenz(
                    {"grammar_check.py": c47_wache},
                    {"blog-health-daily.yml": verdreht}, root=BLOG_DIR)
                    if "NACH" in f[1]]:
                failures.append("C47: eine vertauschte Reihenfolge (Cover vor "
                                "Titel) bleibt unentdeckt.")
    # (e) Der Tageslauf verliert seinen Selbsttest-Aufruf.
    if not [f for f in c47_grammatik_kongruenz(
            c47_scripts, {"blog-health-daily.yml": c47_workflows["blog-health-daily.yml"]
                          .replace("grammar_check.py --selftest", "grammar_check.py --start")},
            root=BLOG_DIR) if "Selbsttest" in f[1]]:
        failures.append("C47: ein Tageslauf ohne Selbsttest bleibt unentdeckt.")

    # --- C48: Das Diff-Tor UND seine Selbstheilung (06.11.2026, #1060) ----
    # Fünf Sabotagen am echten Modul. Ohne diese Proben ist C48 eine
    # Momentaufnahme: Am 06.11.2026 stand die Regel im Vertrag, aber nichts
    # bewies, dass sie bei einer kaputten Heilung überhaupt rot werden KANN.
    c48_gate_text = _read(os.path.join(BLOG_DIR, "scripts",
                                       "bestand_einzigartigkeit_gate.py"))
    c48_wflow = {"link-check.yml": _read(os.path.join(
        BLOG_DIR, ".github", "workflows", "link-check.yml"))}
    if not c48_gate_text:
        failures.append("C48: der Selbsttest kann das Tor nicht lesen.")
    else:
        # C48 prüft AUCH den Publikations-Vertrag (V4-Weg) – die echte
        # Menge muss mit, sonst meldet die Probe „V4 fehlt" und belegt
        # nichts über die Sabotage, die sie prüfen will.
        c48_gut = {"bestand_einzigartigkeit_gate.py": c48_gate_text,
                   "publikations_vertrag.py": _read(os.path.join(
                       BLOG_DIR, "scripts", "publikations_vertrag.py"))}

        def _c48_grund(texts=None, flows=None):
            return [f for f in c48_diff_tor_bestands_einzigartigkeit(
                texts or c48_gut, flows or c48_wflow, root=BLOG_DIR)]

        if _c48_grund():
            failures.append("C48: der echte Zustand wird beanstandet: "
                            f"{_c48_grund()[0][1][:90]}")
        # (a) Die Schwelle wird kopiert statt importiert.
        if not [f for f in _c48_grund({"bestand_einzigartigkeit_gate.py":
                c48_gate_text.replace("KRITISCH_AB = cu.KRITISCH_AB",
                                      "KRITISCH_AB = 5")})
                if "KRITISCH_AB" in f[1]]:
            failures.append("C48: eine kopierte Schwelle bleibt unentdeckt.")
        # (b) Der Workflow ruft das Tor nicht mehr auf.
        if not [f for f in _c48_grund(flows={"link-check.yml":
                c48_wflow["link-check.yml"].replace(
                    "bestand_einzigartigkeit_gate.py", "irgendwas.py")})
                if "Diff-Tor" in f[1] or "Schritt" in f[1]]:
            failures.append("C48: ein Workflow ohne Tor-Aufruf bleibt "
                            "unentdeckt.")
        # (c) Die Selbstheilung verliert ihre Live-Sperre – dann würde sie
        #     Publikumsartikel ohne Auftrag ändern.
        if not [f for f in _c48_grund({"bestand_einzigartigkeit_gate.py":
                c48_gate_text.replace('parser.add_argument("--auch-live"',
                                      'parser.add_argument("--still"')})
                if "auch-live" in f[1]]:
            failures.append("C48: eine Heilung ohne --auch-live-Sperre bleibt "
                            "unentdeckt (Live-Artikel wären ohne Auftrag "
                            "änderbar).")
        # (d) Die Heilung fängt an, Prosa umzuschreiben – der Bruch der
        #     einen Grenze, die sie nie überschreiten darf.
        if not [f for f in _c48_grund({"bestand_einzigartigkeit_gate.py":
                c48_gate_text.replace(
                    "def _entferne_bloecke(text: str, bloecke) -> str:",
                    "def _entferne_bloecke(text: str, bloecke) -> str:\n"
                    "    text = umschreibe_prosa(text)")})
                if "umschreib" in f[1].lower()]:
            failures.append("C48: eine Heilung, die Prosa umschreibt, bleibt "
                            "unentdeckt – genau die Grenze, die sie zieht.")
        # (e) Die Mindestlänge fällt – dann wäre jede geteilte Wendung
        #     löschbar und die Heilung ein Freibrief.
        if not [f for f in _c48_grund({"bestand_einzigartigkeit_gate.py":
                c48_gate_text.replace("KOPIE_MIN_WOERTER", "MIN_W")})
                if "KOPIE_MIN" in f[1]]:
            failures.append("C48: eine Heilung ohne Mindestlänge bleibt "
                            "unentdeckt.")

    # --- C49: Die Pflichtfeld-Verlust-Wache UND ihre Verdrahtung (#1110) ----
    # Ohne diese Proben ist C49 eine Momentaufnahme: Die Regel behauptet, ein
    # verlorener Pflichtfeld-Block werde VOR dem Content-Bot-Commit geheilt –
    # nichts bewiese, dass sie bei entfernter Verdrahtung rot werden KANN.
    c49_text = _read(os.path.join(BLOG_DIR, "scripts", C49_WACHE))
    c49_deploy = _read(os.path.join(BLOG_DIR, ".github", "workflows", "deploy.yml"))
    if not c49_text or not c49_deploy:
        failures.append("C49: der Selbsttest kann Wache oder deploy.yml nicht lesen.")
    else:
        c49_gut = {C49_WACHE: c49_text}
        c49_flow = {"deploy.yml": c49_deploy}

        def _c49_grund(texts=None, flows=None):
            return [f for f in c49_pflichtfeld_verlust_wache(
                texts if texts is not None else c49_gut,
                flows if flows is not None else c49_flow,
                root=BLOG_DIR, quick=True)]

        if _c49_grund():
            failures.append("C49: der echte Zustand wird beanstandet: "
                            f"{_c49_grund()[0][1][:90]}")
        # (a) Die Wache fehlt ganz.
        if not [f for f in _c49_grund(texts={}) if "fehlt" in f[1]]:
            failures.append("C49: eine fehlende Wache bleibt unentdeckt.")
        # (b) Die Pflichtliste wird zur zweiten Wahrheit (M4-Import fällt).
        if not [f for f in _c49_grund(texts={C49_WACHE: c49_text.replace(
                "import metadaten_wache", "import eigene_liste")})
                if "zweite Wahrheit" in f[1]]:
            failures.append("C49: eine kopierte Pflichtliste bleibt unentdeckt.")
        # (c) Die Quelle der Heilung fällt weg – dann würde erfunden.
        if not [f for f in _c49_grund(texts={C49_WACHE: c49_text.replace(
                "HEAD:", "IRGENDWO:")}) if "Erfinden" in f[1]]:
            failures.append("C49: eine Heilung ohne HEAD-Quelle bleibt unentdeckt.")
        # (d) Der Deploy ruft die Heilung nicht mehr auf.
        if not [f for f in _c49_grund(flows={"deploy.yml": c49_deploy.replace(
                C49_FIX, "scripts/irgendwas.py --fix")})
                if "--fix` nicht" in f[1]]:
            failures.append("C49: ein Deploy ohne Heilaufruf bleibt unentdeckt.")
        # (e) Die Heilung wandert HINTER den Content-Bot-Commit – genau die
        #     Reihenfolge, die 0b55fca erzeugt hat.
        umgestellt = (c49_deploy.replace(C49_FIX, "scripts/irgendwas.py --fix")
                    + f"\n      - name: Spaet\n        run: python3 {C49_FIX}\n")
        if not [f for f in _c49_grund(flows={"deploy.yml": umgestellt})
                if "NACH dem" in f[1]]:
            failures.append("C49: eine Heilung nach dem Bot-Commit bleibt "
                            "unentdeckt (Reihenfolge von 0b55fca).")
        # (f) Die Wache verliert ihren Selbsttest – nicht mehr beweisbar (C6).
        if not [f for f in _c49_grund(texts={C49_WACHE: c49_text.replace(
                "def _run_selftest(", "def ohne_beweis(")})
                if "nicht beweisbar" in f[1]]:
            failures.append("C49: eine Wache ohne Selbsttest bleibt unentdeckt.")
        # (g) Die Grundlagenprobe fällt – dann wäre ein Messausfall grün.
        if not [f for f in _c49_grund(texts={C49_WACHE: c49_text.replace(
                "def _grundlage(", "def ohne_grundlage(")})
                if "Unwissen" in f[1]]:
            failures.append("C49: eine Wache ohne Grundlagenprobe bleibt "
                            "unentdeckt (Messausfall sähe wie Grün aus).")

    # Die EINZIGE Urteilsstelle des Selbsttests (Dauerheilung #806): erst
    # hier wird über alle Kunstbefunde entschieden – die Abschnitte sammeln,
    # dieser Abschluss urteilt.
    if failures:
        print("❌ KONTRAKT-SELBSTEST FEHLGESCHLAGEN:")
        for f in failures:
            print("   -", f)
        return 2
    print("✅ KONTRAKT-SELFTEST bestanden (C1–C49 mit Kunstbefunden: Fehler "
          "erkannt, gutes Setup bleibt still; Haus-Nummern C24/C31 gehören "
          "anderen Verträgen).")
    return 0


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if "--selftest" in argv:
        return _selftest()
    quick = "--quick" in argv
    pybin = argv[argv.index("--python") + 1] if "--python" in argv else sys.executable or "python3"
    checks = run_all(python_bin=pybin, quick=quick)
    if checks:
        print("🔒 GOVERNANCE-VERTRAG: verletzt\n")
        annotate = bool(os.environ.get("GITHUB_ACTIONS"))
        # C9-Meldungen nennen Datei und Muster-Label eines Befunds –
        # niemals den Inhalt oder Wert dahinter.
        for code, msg in checks:
            line = f"{code} {LABEL.get(code, '')}: {msg}"
            # LABEL/msg sind feste Regel-Bezeichner und Muster-Namen (z. B.
            # "API-Key im Klartext") aus LEAK_CHECK_PATTERNS – nie der gefundene
            # Geheimwert selbst (c9_leak_wache übernimmt nur `label`, nie den
            # Match-Text). Bis 05.10.2026 stand hier eine `# codeql[...]`-
            # Unterdrückung; sie ist entfallen, weil die Ursache geheilt wurde:
            # Die Wache heißt nicht mehr `c9_secret_leak`, und keine Quelle
            # dieses Datenflusses trägt noch einen Namen, der Zugangsdaten
            # behauptet. Dauerhaft bewacht durch test_clear_text_logging_security.py
            # und test_zugangs_namensvertrag.py.
            print(f"  ❌ {line}")
            if annotate:
                # ::error:: trägt denselben geprüften Befund-Text – kein Geheimwert.
                print(f"::error::{line}")
    else:
        count = len(RULE_TEXT)
        print(f"🔒 GOVERNANCE-VERTRAG erfüllt – alle {count} Regeln prüfen in beide "
              f"Richtungen (Fehler UND Schein-Sicherheit).")
    if "--md" in argv:
        target = argv[argv.index("--md") + 1]
        try:
            os.makedirs(os.path.dirname(os.path.join(BLOG_DIR, target)) or BLOG_DIR, exist_ok=True)
            # Markdown-Report der Vertragsprüfung: Befund-Texte ohne Werte.
            with open(os.path.join(BLOG_DIR, target), "w", encoding="utf-8") as f:
                # render_md() setzt nur LABEL/RULE_TEXT (feste Regel-Beschreibungen)
                # und dieselben wertfreien `msg`-Texte wie oben zusammen – niemals
                # einen gefundenen Geheimwert. Die frühere `# codeql[...]`-
                # Unterdrückung ist entfallen: Der Fund kam von der lokalen
                # Variablen `secrets` (jetzt `wachen_quelltext`), nicht vom
                # Inhalt. Siehe CODE-SCANNING-ALERT-78-DAUERHEILUNG-PREMIUM-2026-10-05.md.
                f.write(render_md(checks))
            print(f"→ geschrieben: {target}")
        except OSError as exc:
            print(f"⚠️  Markdown konnte nicht geschrieben werden: {exc}")
    return 1 if checks else 0


if __name__ == "__main__":
    sys.exit(main())
