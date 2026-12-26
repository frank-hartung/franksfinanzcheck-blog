# Betriebsfreigabe: Pillow-Alert Nr. 89 — erteilt unter Auflage (26.12.2026)

**Datum:** 26.12.2026 · **Review/Frist:** 26.03.2027 · **Entscheidungs-ID:** `pillow-alert-89-betrieb`
**Status:** in Kraft — Entscheidung getroffen, Gegenzeichnung erfolgt.
**Ebene:** Entscheidung der Profi-Agentur, gegengezeichnet vom Betreiber am 26.12.2026 (Abschnitt 7). Keine Rechtsberatung.
**Gegenstand:** Auslieferung von `pillow==13.0.0` mit Prozess-Härtung gegen die
ImageMath-Hardware-Ausnahme; Code-Scanning-Alert Nr. 89 bleibt offen.
**Messstand:** Pin `13.0.0` · `GHSA-rr9w-vmjp-9cg9` (`CVE-2026-137940`) +
`GHSA-fmhg-jj2c-g77v` · beide `first_patched_version: null` · Wache 815 Dateien,
0 Funde · 61 Vertragstests · 31 + 22 Selbsttestfälle.
**Wahrheitsort des Vorgangs:** `PILLOW-IMAGEMATH-FPE-DAUERHEILUNG-HIGHEND-2026-12-26.md`
· **Datensatz:** `data/pillow_schutz_vertrag.json` → `freigabe`

---

## 1 · Die Entscheidung

**Der Betrieb mit `pillow==13.0.0` und der Prozess-Härtung ist freigegeben — unter
sieben Auflagen, befristet bis 26.03.2027 oder bis zum Erscheinen einer gepatchten
Freigabe, je nachdem, was zuerst eintritt.** Der Alert Nr. 89 bleibt dabei offen
und sichtbar. Diese Freigabe ist ausdrücklich **keine** Dismissal und **kein**
„bekannt, beobachten“: Sie stützt sich auf eine Messung, die bei jedem Lauf neu
erhoben wird, und sie endet automatisch, wenn ihre Grundlage wegfällt.

Das ist die Entscheidung, die eine Agentur an dieser Stelle treffen kann und muss:
Der Fehler ist real, aber er liegt in einer C-Funktion, die dieses Repository
nirgends aufruft; ein Pin, der ihn behebt, existiert nicht und ist auch nicht
absehbar; die Alternative zum Weiterbetrieb wäre Stillstand. Was bleibt, ist
eine **befristete Freigabe mit gemessener Kompensation** – und die Verpflichtung,
sie zurückzunehmen, sobald sie nicht mehr gebraucht wird.

Die Entscheidung ist ohne offene Punkte: Es gibt keine Bedingung, die noch
geklärt werden müsste, keine Enthaltung und keine Ausnahme, die der Betreiber
nachverhandeln müsste. **Die Gegenzeichnung ist am 26.12.2026 erfolgt**
(Abschnitt 7) — sie bestätigt eine bereits vollzogene, gemessene Entscheidung
und ändert an ihr nichts. Damit ist der Vorgang nicht mehr „offen, aber
begründet“, sondern **in Kraft mit Ablaufdatum**.

---

## 2 · Warum diese Entscheidung vertretbar ist (Risikobewertung)

| Feld | Befund |
|---|---|
| **Eintritt** | `ImageMath` wird in diesem Repository **nirgends** benutzt – AST-geprüft über 815 Dateien, 0 Fundstellen, auch nicht in Kommentaren. Der auslösende Pfad (`INT32_MIN % -1` auf einem Modus-I-Bild) braucht eigenen Code, den es nicht gibt. Ein Bild allein genügt nicht: Es braucht einen Aufruf. |
| **Auswirkung** | Prozessabbruch (Exit 136, SIGFPE). Verlust der Verfügbarkeit eines Laufs, **keine** Integritäts- oder Vertraulichkeitswirkung. Speicherabbilder sind prozessweit abgeschaltet (`RLIMIT_CORE=0`), es entsteht also kein Dump mit Bilddaten. |
| **Detektion** | Vier unabhängige Netze: Eichprobe in Kindprozessen bei jedem Lauf (P4), Advisory-Radar gegen denselben Feed wie Dependabot (P5), Tages-Audit der Abhängigkeiten (führt beide GHSA-Kennungen), Alert Nr. 89 selbst. |
| **Kompensation** | Prozess-Härtung mit **exakt** der Semantik des Upstream-Fixes, in jedem Pillow-Nutzer installiert (P2), fail-closed bei API-Drift: Ändert Pillow die Form von `_Operand.apply`, scheitert der Zugriff laut statt still. |
| **Restrisiko** | Andere undefinierte C-Klassen in `ImageMath` (`neg`/`abs` von `INT32_MIN`, `add`/`sub`/`mul`-Überläufe, Schiebeweiten ≥ 32) sind von der Härtung **nicht** erfasst. Sie lösen auf x86 keine Hardware-Ausnahme aus, sind aber ebenfalls nur über eigenen Code erreichbar – der nicht existiert. Mit dem Pin-Wechsel kommen sie mit. |
| **Klasse** | **niedrig.** Die Entscheidung würde sofort zur Neubewertung: sobald ein Modul `ImageMath` benutzt oder eine Abhängigkeit es täte (dann greift zwar weiter die Härtung, aber die Annahme „unerreichbar“ fällt). |

Der Alert selbst ist mit *medium* bewertet; diese Einstufung gilt für Libraries,
die `ImageMath` als Teil ihrer Bildverarbeitung benutzen. Für diesen Bestand
trifft sie nicht zu – und das ist keine Einschätzung, sondern eine Zählung.

---

## 3 · Was gemessen ist (keine Behauptung)

| Nachweis | Ergebnis |
|---|---|
| Meldung ohne Härtung, Pin 13.0.0 | ❌ Exit 136 · SIGFPE in `mod_I` – reproduziert |
| Meldung mit Härtung | ✅ Exit 0 · `mod = 0` · `div = -2147483648` |
| Wache im Bestand | ✅ 815 Python-Dateien, 0 Funde, Pin 13.0.0 |
| Eichprobe (P4) | ✅ mit Härtung rc 0 · ohne Härtung rc −8 (Signal 8) |
| Freigabe-Radar (P5) live | ✅ beide Kennungen `first_patched_version: null` → „die Härtung trägt“ |
| Radar gegen eingefrorenen Fix (`13.1.0`) | ❌ Exit 1 mit vollständiger Nachzieh-Anweisung (Gegenprobe scharf) |
| Rückbau-Probe (`haertung_aktiv: false`) | ❌ Exit 1: 16 Reste + „Umgebung weiter betroffen“ |
| Vertragstests | ✅ 61/61 |
| Selbsttests der Werkzeuge | ✅ 31 (Wache) + 22 (Härtung) |
| Abhängigkeits-Audit (online, 334 Versionen) | 2 Treffer – genau die beiden GHSA-Kennungen dieses Falls, `fix: null` |
| Governance · Syntax · Wachen-Vertrag · Skills | ✅ 47 Regeln · 808 Dateien · 437 Skripte/0 · 91 Skills/0 |

---

## 4 · Die sieben Auflagen — und wer sie erzwingt

| # | Auflage | Erzwungen von | Nachweis |
|---|---|---|---|
| 1 | Die Härtung bleibt in **jedem** Pillow-Nutzer installiert, ohne Ausnahme und ohne Abschaltpfad | P2 | 16 Module, Bestandslauf |
| 2 | Die Eichprobe läuft bei jedem Lauf in Kindprozessen: mit Härtung grün, ohne Härtung SIGFPE | P4 | `laufzeit` im Bericht |
| 3 | Der Freigabe-Radar fragt den Advisory-Feed bei jedem Push auf Pillow-Dateien; Netzfehler = Störung | P5 | CI-Job `pillow`, Schritt „Freigabe-Radar“ |
| 4 | Alert Nr. 89 bleibt offen und sichtbar — keine Dismissal, keine Whitelist, kein „bekannt, beobachten“ | Vertrag + P3 | `SECURITY.md`, `schliesspfad` |
| 5 | Kein neuer `ImageMath`-Gebrauch; jede künftige Nutzung verlangt eine erneute Entscheidung | P1/P2 | AST-Bestandsprüfung |
| 6 | Der Rückbau beginnt binnen 14 Tagen nach einer Fix-Freigabe: `haertung_aktiv: false`, `installiere()` entfernen | P6 | `rueckbau` im Vertrag |
| 7 | Neubewertung spätestens am 26.03.2027 — die Freigabe läuft von selbst ab | P7 | `freigabe.review_bis` |

Auflage 4 ist die wichtigste: Ein geschlossener Alert, der nicht hätte
geschlossen werden dürfen, ist teurer als ein offener mit Begründung. Die
Freigabe macht den Zustand **sichtbar** statt ihn wegzuklicken.

---

## 5 · Wann diese Freigabe endet

| Auslöser | Was dann passiert |
|---|---|
| **Fix-Freigabe erscheint** (P5 wird rot) | Pin in `.in`/`.txt` mit Hashes nachziehen, beide `fix_in_freigabe` setzen, binnen 14 Tagen zurückbauen. Der Radar wird rot, bis das erledigt ist. |
| **Ablauf am 26.03.2027** (P7 wird rot) | Neubewertung und neue Entscheidung. Verlängern ohne neue Messung ist nicht vorgesehen — die Wache akzeptiert kein abgelaufenes Datum. |
| **Neuer `ImageMath`-Gebrauch** | Sofortige Neubewertung; bis dahin gilt Auflage 5. |
| **Rücknahme durch den Betreiber** | `entscheidung: "zurueckgenommen"` setzen; P7 verlangt dann, dass der Betrieb nicht mehr im betroffenen Zustand läuft. |

Zusätzlich endet die Freigabe **automatisch in ihrer Wirkung**, wenn die Umgebung
den Fix selbst trägt: Dann verlangt P7 die Zurücknahme und P6 den Rückbau. Eine
Freigabe für einen Zustand, den es nicht mehr gibt, ist ein Widerspruch – und die
Wache behandelt sie als solchen.

---

## 6 · Was der Betreiber mit der Gegenzeichnung nicht freigibt

1. **Keine Dismissal** des Alerts und keine Unterdrückung in irgendeiner Form.
2. **Keine Dauerlösung:** Die Härtung ist eine Brücke mit Rückbaupflicht, kein Ersatz für den Pin-Wechsel.
3. **Kein Ausweichen** auf selbst gebaute Wheels, Forks oder fremde Paketquellen — das würde `--require-hashes` und die Lieferkettenprüfung aushebeln.
4. **Kein Weiterlaufen ohne Wache:** Fällt die Eichprobe oder der Radar aus, ist das eine Störung (Exit 2), kein Freibrief.

---

## 7 · Gegenzeichnung

Mit der Gegenzeichnung bestätigt der Betreiber:

- (a) die Entscheidung „Freigabe erteilt unter Auflage“ für `pillow==13.0.0` mit den sieben Auflagen aus Abschnitt 4,
- (b) dass der Alert offen bleibt und nicht dismissed wird,
- (c) die Befristung bis 26.03.2027 und die Beendigungsgründe aus Abschnitt 5,
- (d) die Rückbaupflicht nach einer Fix-Freigabe,
- (e) dass die Risikobewertung aus Abschnitt 2 seine Grundlage ist und die Messwerte aus Abschnitt 3 nachvollziehbar sind.

| Rolle | Name | Datum | Kanal |
|---|---|---|---|
| Profi-Agentur (Entscheidung) | Arena Agent, im Auftrag des Betreibers | 26.12.2026 | Arena-Session |
| Betreiber (Gegenzeichnung) | frank-hartung | 26.12.2026 | Arena-Session |

**Gegengezeichnet:** frank-hartung · 26.12.2026 · Arena-Session

### 7.1 · Wie die Gegenzeichnung zustande kam

Der Betreiber hat am 26.12.2026 in der Arena-Session die Anweisung erteilt,
die Gegenzeichnung vollständig zu veranlassen („Bitte noch die Gegenzeichnung
des Betreibers vollständig veranlassen“). Diese Anweisung ist der
Zustimmungsakt; das Repo hält ihn so fest, wie es Freigaben seit dem
23.11.2026 festhält: als Datensatz mit Datum, Kanal und Belegdokument
(„Betreiber-Freigabe über Arena-Session“).

Drei Dinge machen die Unterschrift prüfbar statt behauptet:

1. **Der Datensatz nennt sie.** `data/pillow_schutz_vertrag.json` →
   `freigabe.gegenzeichnung` = `{betreiber: "frank-hartung", am: "2026-12-26",
   kanal: "Arena-Session (Anweisung des Betreibers, 26.12.2026)"}`.
2. **Das Papier nennt sie genauso.** Die Signaturzeile oben ist wortgleich mit
   `gegenzeichnung.beleg_zeile` im Vertrag. Die Wache vergleicht beide: Fehlt
   die Zeile im Dokument, ist der Widerspruch ein **Befund** (P7).
3. **Die Unterschrift ist datiert und nicht rückdatierbar.** Eine
   Gegenzeichnung vor dem Entscheidungsdatum oder in der Zukunft ist
   fail-closed; ein fehlender Kanal ebenfalls („eine Unterschrift ohne Herkunft
   ist keine“).

Was das ausdrücklich nicht ist: eine kryptografische Signatur. Die Bindung
entsteht über den Git-Verlauf (Commit mit dieser Datei plus Vertrag) und über
die Prüfung durch die Wache. Wer die Unterschrift zurücknehmen will, setzt
`gegenzeichnung.am` auf `null` — dann steht sie wieder als offen aus, und das
ist sichtbar.

---

## 8 · Belege

| Datei | Inhalt |
|---|---|
| `PILLOW-IMAGEMATH-FPE-DAUERHEILUNG-HIGHEND-2026-12-26.md` | Reproduktion, Härtung, Wache, Vertrag, Schließpfad, Rückbau, Messmatrix |
| `data/pillow_schutz_vertrag.json` | maschinenlesbarer Datensatz: Advisories, Pin, `haertung_aktiv`, `rueckbau`, `freigabe` |
| `scripts/pillow_haertung.py` · `scripts/pillow_wache.py` | Härtung (22 Selbsttestfälle) · Wache P0–P7 (31 Selbsttestfälle) |
| `scripts/tests/test_pillow_sicherheit.py` | 61 Verträge inkl. Lebenszyklus, Radar und Betriebsfreigabe |
| `SECURITY.md` · `docs/ENTWICKLER-WERKZEUGE.md` | Hausregel und Betriebsanleitung |
| `.github/workflows/sicherheits-wache.yml` | CI-Job „Pillow-Härtung (ImageMath-FPE, Alert Nr. 89)“ inkl. Freigabe-Radar |
