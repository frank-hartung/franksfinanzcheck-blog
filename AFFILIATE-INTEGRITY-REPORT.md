# 🔗 AFFILIATE-INTEGRITY-REPORT (affiliate_integrity_gate.py)

**Stand:** 2026-12-27 19:11:54 UTC · **Status:** 🟠 Beweis nicht möglich – WERKZEUGFEHLER (fail-closed, nichts veröffentlicht)

**Geprüfte Live-Artikel:** 96 · **Automatisch geheilt:** 0 (–) · **Struktur-Funde:** 0 · **Render-Funde:** 0 · **Registry-Routen:** 20 · **Begründete Ausnahmen:** 5

**Build:** kein Hugo-Binary gefunden (hugo im PATH?)

## 🟠 Werkzeugfehler (Beweis nicht geführt – fail-closed)

- Render-Beweis nicht möglich: kein Hugo-Binary gefunden (hugo im PATH?)

## Begründete Ausnahmen (kein Affiliate-CTA – redaktionelle Entscheidung)

Für diese Artikel besteht keine Affiliate-CTA-Pflicht. Die Ausnahme unterdrückt ausschließlich den Befund „kein Affiliate-Link“ – Route, Deep-Link, Partner-ID, `rel=sponsored` und der Gateway-Beweis werden für jeden vorhandenen Link weiterhin geprüft. Eine halbe Angabe (Flag ohne Begründung, Begründung ohne Flag) ist fail-closed ein Fund.

- `2026-09-04-digitaler-turbo-warum-der-dns-hack-dein-netz-beschleunigt` – Reiner DNS-Messtest ohne passendes Tarifangebot – ein Tarif-CTA wäre sachfremd.
- `2026-10-12-energieausweis-was-das-dokument-fuer-deine-fixkosten` – Zum Lesen eines Energieausweises ist weder ein Stromvertrag noch eine Gebäudeversicherung erforderlich.
- `2026-11-05-waschmaschine-beladen-weniger-kosten-bei-jedem-waschgang` – Die passende Waschmaschinenbeladung hängt vom Programm ab, nicht vom Stromtarif.
- `2026-11-10-fenster-abdichten-so-stoppst-du-zugluft-an-alten-rahmen` – Eine Fensterdichtung wird nach Zustand und Passform ausgewählt, nicht nach Stromanbieter.
- `2026-11-10-kaffeemaschine-stromverbrauch-was-kostet-die-tasse-kaffee` – Die Kosten pro Tasse werden mit den vorhandenen Geräten und dem eigenen Preis berechnet.

---
_Defekte CTA-Boxen werden NIE per Text-Patch geflickt, sondern komplett neu aus den geprüften Vorlagen (affiliate_marketer.py) generiert; nicht registrierte Linkziele werden auf die thematisch korrekte Route umgeroutet. Bestandsartikel werden nie gelöscht. Detektor-Selbsttest: `python3 scripts/affiliate_integrity_gate.py --selftest`._
