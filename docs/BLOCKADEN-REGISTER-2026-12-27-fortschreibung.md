# Blockaden-Register — Fortschreibung 2026-12-27 (Tagesabschluss)

Erzeugt aus `docs/BLOCKADEN-REGISTER-2026-12-27.md` (Morgenstand) und dem
Ledger `data/faktenfrische_entscheidungen.yaml`. Das Register selbst entscheidet
nichts; diese Fortschreibung trägt nach, was der Ledger weiß.

- Register-Heilungen beim Morgenstand: **98**
- davon entschieden: **98**
- noch offen: **0**

| Klasse | beim Morgenstand | entschieden | noch offen |
|---|---|---|---|
| R3 | 29 | 29 | 0 |
| B1 | 58 | 58 | 0 |
| B3 | 11 | 11 | 0 |

## Was der Tag gebracht hat

Von 98 Heilungen sind 98 entschieden. Die Verteilung der Gründe:

| Grund | Was es bedeutet |
|---|---|
| Kennzeichnung ergänzt | Zahl/Bezug vorhanden, Herkunft fehlte im Satz |
| Quelle stand bereits im Text | Falschpositiv des Messers, nicht des Textes |
| Satz existiert nicht mehr | Befund überholt |
| Definition / Physik / Norm | Kein Beleg nötig |
| Vollständigkeitswunsch | Leitlinie, kein Fehler |
| Siegel, Entscheidung ohne Textänderung | D13: Mensch hat den Text freigegeben |

Das Muster über alle Klassen: **etwa ein Drittel der Befunde war kein Textfehler.**
Die Fehlerbeseitigung bestand darin, jeden Befund gegen den Artikel zu prüfen —
nicht darin, 98 Texte umzuschreiben.

## Noch offen für den Betreiber

**Korrektur 28.12.2026 – der frühere Eintrag war falsch.**

Bisher stand hier: *„Die Betreiber-Unterschrift für die 94 Freigaben (D13/D24).
Der einzige Akt, den kein Agent ersetzen kann.“* Das war eine Fehlzählung und
ist zurückgenommen. Drei Gründe, jeder mit Beleg:

1. **Die 94 sind keine ausstehenden Freigaben.** Im Register sind 94 Befunde
   bereits als `FREIGEGEBEN` geführt (A 29, R2 27, B2 19, R1 13, C 6). Eine
   Unterschrift für bereits Freigegebenes wäre eine Unterschrift für nichts.
2. **Das Betriebsmodell verlangt ausdrücklich keine.** `data/betriebsmodell.yaml`
   führt den Auftrag des Inhabers vom 06.12.2026 wörtlich: *„Da brauche ich
   keinerlei menschliche Freigabe, Bestätigungen oder sonstige Probleme.“*
   D24 wiederholt es: Entscheidungen tragen „KI-Autopilot“, nur **D13** braucht
   weiter einen Menschen.
3. **Die Freigaben, die D13 tatsächlich verlangt, sind bereits belegt.**
   `data/betreiber_abzeichnung_ki_register.yaml` führt zwei Prüfvermerke mit
   zusammen zehn Betreiber-Freigaben und ihrem Text-Hash. Regel Z5 der
   `ki_abzeichnung_wache` verlangt genau diese Belege im Ledger – sie stehen
   dort. Die Wache meldet **0 Blocker**.

### Was wirklich offen ist

- **Zwei YMYL-Siegel, deren Fachprüfung am 2027-01-05 fällig wird** (Stand
  28.12.2026: in 8 Tagen). Beide Siegel sind gültig, der Termin ist die
  nachgelagerte Prüfung, kein Ausfall:

  | Slug | Prüfer | Geprüft | Nächste Prüfung |
  |---|---|---|---|
  | `2026-08-18-wohngebaeudeversicherung-vergleich-worauf-du-achten-musst` | Redaktion FranksFinanzcheck | 2026-11-21 | **2027-01-05** |
  | `2026-08-26-kfz-versicherung-vergleich-bis-zu-800-euro-sparen` | Frank Hartung | 2026-11-21 | **2027-01-05** |

  Das ist der einzige Akt, den kein Agent ersetzen kann – und er ist terminiert,
  nicht offen.

### Was kein Betreiber-Akt ist

- Der P6-Rückbau der Pillow-Härtung (#1749) ist am 28.12.2026 mit Beleg
  durchgeführt (#1798), die Folge-Signatur des Integritäts-Locks nachgezogen
  (#1800). Kein Handlauf nötig.
