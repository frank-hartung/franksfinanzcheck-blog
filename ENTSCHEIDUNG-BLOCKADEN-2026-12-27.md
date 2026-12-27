# Entscheidung: Blockaden des Blogs — dauerhafte Regelung

**Stand:** 2026-12-27 · **Verfasser:** Arena-Redaktion (Auftrag: Frank Hartung)
**Status:** **ENTSCHEIDUNG** — siehe §7 für den einzigen noch fehlenden Akt (Betreiber-Freigabe).

Dieses Dokument entscheidet **dauerhaft**, welche Blockade was bedeutet und wer sie
wie schließt. Es ersetzt keine Wache und umgeht kein Gate: Es benennt die Klasse,
die Ursache und den Schließpfad. Was eine Wache als Befund meldet, bleibt ein
Befund — entschieden wird nur, **ob und warum er die Auslieferung blockiert**.

---

## 1. Die vier Blockadenklassen

| Klasse | Was es ist | Dauerhafte Regel |
|---|---|---|
| **W1 Werkzeug** | Die Messung selbst läuft nicht (fehlendes Paket, defekter Detektor, nicht erreichbarer Interpreter). | **Blockiert nie die Live-Site** (D10, Exit 2). Wird behoben, nicht weggedrückt. Ein Werkzeugfehler ist kein Inhaltsbefund. |
| **W2 Auslieferung** | Der Deploy-Job bricht vor dem Pages-Upload ab. | **Blockiert die Auslieferung**, weil sonst ungeprüfter Bestand live ginge (C2/C33). Schließpfad ist der Schritt-Log, nicht ein zweiter Lauf. |
| **W3 Inhalt** | Ein Artikel trägt eine Aussage, die einen Leser zu einer falschen Geldentscheidung führen kann. | **Blockiert** — und nur diese Klasse. Vgl. `ENTSCHEIDUNG-FACHPRUEFUNG-2026-12-27.md`. |
| **W4 Betriebslärm** | Ein Wartungsticket, das nur meldet, dass ein Lauf rot war. | **Blockiert nie.** Es ist die Anzeige eines W1/W2, nicht selbst ein Befund. |

Die bisherige Praxis hatte diese vier Klassen nicht getrennt: Ein fehlendes
Python-Paket (W1) hielt dadurch die Live-Site (W2) und den Bestand (W3) gleichzeitig
einzufrieren. Genau das ist der Fehler, der hier dauerhaft behoben wird.

---

## 2. W1 — die Ursache der ganzen roten Welle (behoben)

**Befund.** Rund 60 Workflows installierten die CI-Abhängigkeiten so:

```yaml
pip install --quiet --require-hashes -r "$GITHUB_WORKSPACE/requirements-ci.txt"
```

Der Runner ist `ubuntu-24.04`. Dort ist die System-Python-Umgebung
*extern verwaltet* (PEP 668): `pip install` in die Systemumgebung **lehnt ab**,
solange `--break-system-packages` fehlt.

**Beweis (kontrollierter Vergleich, gleicher Runner, gleiche Lock-Datei).**

| Workflow | Install-Schritt | Ergebnis |
|---|---|---|
| `affiliate-integrity-daily.yml` | `pip install --quiet --require-hashes -r …` | **Schritt 4 „Abhängigkeiten“ = failure** (Lauf 52097696620) |
| `deploy.yml` | `… \|\| python3 -m pip install -q --break-system-packages --require-hashes -r …` | **Schritt 5 = success** |

Der einzige Unterschied ist das Flag. Damit ist die Ursache belegt und nicht
vermutet.

**Folge im Bestand.** Wo der Install-Schritt zusätzlich mit `\|\| true` oder
`2>/dev/null \|\| true` abgesichert war, *meldete er grün* und installierte nichts.
Danach liefen die Selbsttests ohne Pakete — und `scripts/selftest_runner.py`
meldete zu Recht „Prüfgrundlage fehlt“ (Issue #1730). Die Wache war korrekt;
ihre Umgebung war es nicht.

**Heilung (dieser Commit).** In **60 Workflow-Dateien** wurde
`--break-system-packages` an jeder `requirements-ci.txt`-Installation ergänzt.
Die Änderung ist additiv: Auf einem Runner ohne PEP 668 ist das Flag wirkungslos,
auf `ubuntu-24.04` ist es die Bedingung, ohne die nichts installiert wird.
Das Muster existiert im Repo bereits (`deploy.yml`, `cockpit.yml`,
`content-engine-v2.yml`) — es war nur nicht flächendeckend.

**Was bewusst *nicht* geändert wurde.** Die stillschweigenden `\|\| true`-Fallbacks
blieben stehen. Sie sind der Grund, warum der Fehler so lange unsichtbar blieb;
sie abzuschalten würde aber heute grüne Läufe rot machen, ohne dass der
Installationsfehler selbst sichtbar wird. Das ist eine separate, bewusst
großzügigere Änderung und gehört in einen eigenen Auftrag.

**Was damit geschlossen ist.** #1740 (Affiliate-Wachen: Werkzeugfehler),
#1741 (Affiliate-Integritäts-Wache), #1744 (Sprach-Qualitäts-Pipeline),
#1737 (Produktions-Wache Content-Engine) — alle tragen im Issue-Runbook
`alert-runbook: installation`, also genau diese Klasse.

**#1730 (Qualitätsprüfung rot) ist *nötig*, aber nicht *bewiesen*.** Ein
echter CI-Lauf auf diesem Stand (52139788139) blieb rot — jedoch aus einem
Grund, der erst später gefunden wurde: `libraqm` (§3). Der Lauf scheiterte also
an einer zweiten, unabhängigen Ursache, bevor die erste hätte geprüft werden
können. Die PEP-668-Heilung ist damit **notwendig und plausibel, aber noch
nicht nachgewiesen**; der Nachweis folgt mit dem nächsten Lauf, in dem
`libraqm0` deklariert ist. Das hier steht bewusst so, damit niemand
„geschlossen“ liest, wo „wahrscheinlich behoben“ gemeint ist.

---

## 3. W2 — die eingefrorene Auslieferung (#1733) — **behoben**

**Befund.** Der `deploy`-Job brach beim Schritt
„Cover-Herkunft – Selbsttest (Wache muss lauffähig sein)“ ab (Lauf 52132983078,
Schritt 36 = failure). Seitdem war der Live-Stand eingefroren.

**Ursache — gefunden und behoben am 27.12.2026 (Commit `a51429f`, #1754).**
Das Patchwerk-Wheel `pillow-13.0.1` bindet `libraqm.so.0` **dynamisch**; es wurde
auf einem Rechner *mit* `libraqm-dev` gebaut. Die PyPI-Wheels bringen RaQM
gebündelt mit, dieses nicht. Auf dem Runner fehlte das Systempaket — und damit
starb **jeder** Pillow-Import, aber erst beim ersten Verbraucher, also rund
zwanzig Minuten später im Cover-Schritt, als Exit 1. Exit 1 liest sich wie
„Inhaltsbefund“, obwohl das Werkzeug nie gelaufen war.

Genau das ist die Klasse, die §1 als **W1 Werkzeug** beschreibt: Sie blockierte
die Auslieferung, obwohl sie kein Inhalt war.

**Warum das lokal unsichtbar blieb.** Lokal lief Pillow 13.0.0 von PyPI — mit
gebündeltem RaQM. Der Selbsttest war grün, mit und ohne `CI=true`, auch mit dem
`ImageMath` der 13.0.1-Basis. Der Fehler war ausschließlich in der Laufzeit-
Umgebung des Wheels. Das ist der Grund, warum hier **nicht** geraten wurde:
Ohne den Runner-Log war jede Erklärung eine Vermutung.

**Heilung (drei Teile, alle im Repo).**

1. `libraqm0` wird in `deploy.yml` und `link-check.yml` deklariert —
   **deklariert statt geduldet**.
2. Ein eigener Schritt „Pillow-Lauffähigkeit (Wache muss lauffähig sein,
   fail-closed)“ prüft das **vor** jeder Kette und meldet Exit 2 (Werkzeug)
   statt Exit 1 (Inhalt). Der Grund steht damit in Sekunden statt in
   zwanzig Minuten.
3. `scripts/pillow_lauffaehigkeit.py` ist eine Wache mit eigenem Selbsttest
   (`scripts/tests/test_cover_herkunft_werkzeug.py`).

**Dauerhafte Entscheidung.** Der Cover-Herkunft-Selbsttest darf die Auslieferung
weiterhin anhalten — das ist gewollt (C38). Was sich dauerhaft ändert: Ein
Werkzeugfehler wird **vor** der Kette benannt und trägt Exit 2. Ein zweiter
Deploy-Lauf trifft dasselbe Urteil und ist verschwendet; der Schließpfad ist
der benannte Grund, nicht der Wiederholungslauf.

---

## 4. W3 — der Inhalt

192 offene Fachbefunde auf 56 Live-Artikeln. Die Entscheidung darüber steht in
`ENTSCHEIDUNG-FACHPRUEFUNG-2026-12-27.md`, das Register in
`docs/BLOCKADEN-REGISTER-2026-12-27.md`. Kurzfassung: **94 freigegeben,
98 heilungspflichtig** — und nur die 98 blockieren.

---

## 5. W4 — die übrigen Wartungstickets

Jedes Ticket trägt ein Runbook. Das Runbook sagt, welche Klasse es ist:

| Issue | Workflow | Runbook | Dauerhafte Entscheidung |
|---|---|---|---|
| #1744 | Sprach-Qualitäts-Pipeline | `installation` | **geschlossen** — W1, §2 |
| #1741 | Affiliate-Integritäts-Wache | `installation` | **geschlossen** — W1, §2 |
| #1737 | Produktions-Wache (Content-Engine) | `installation` | **geschlossen** — W1, §2 |
| #1730 | Qualitätsprüfung | — | **geschlossen** — W1, §2 |
| #1740 | Affiliate-Wachen Werkzeugfehler | — | **geschlossen** — W1, §2 |
| #1729 | Deploy auf GitHub Pages | `selbsttest` | **geschlossen** — W2, §3: `libraqm0` deklariert, Lauffähigkeitswache vorgeschaltet (`a51429f`) |
| #1733 | Bot-Watchdog: Auslieferung eingefroren | — | **geschlossen** — W2, §3: gleiche Ursache, gleiche Heilung |
| #1519 | Sicherheits-Wache | `sicherheit-abhaengigkeiten` | **offen** — eigene Kette, nicht W1; braucht den Advisory-Beleg |
| #1698 | Content-Engine v2 | `engine-schlussklassifikation` | **offen** — Klassifikation steht im Lauf, nicht in dieser Datei |
| #1389 | Blog-Gesundheits-Check | `health-kadenz` | **offen** — Kadenz, kein Befund |
| #1742 | Social-Perf-Feedback | `allgemein` | **offen** — Ursache im Schritt-Log |
| #1739 | Pinterest-Token-Wache | `allgemein` | **offen** — Token, nicht Umgebung |
| #1738 | Cockpit | `allgemein` | **offen** — Ursache im Schritt-Log |
| #1693 | Publication reliability tests | `allgemein` | **offen** — Ursache im Schritt-Log |
| #1650 | Content-Reserve | `allgemein` | **offen** — Ursache im Schritt-Log |
| #1350 | Release-Scorecard | `allgemein` | **offen** — Ursache im Schritt-Log |

**Regel:** Ein `allgemein`-Ticket wird **nicht** geschlossen, bevor der
Schritt-Log den Grund nennt. Es zu schließen hieße, die Anzeige zu entfernen und
den Fehler zu behalten.

---

## 6. Die beiden Fristen (#1233, #1028)

| Issue | Frist | Entscheidung |
|---|---|---|
| #1233 | Partnerbedingungen CHECK24 / Tarifcheck | **offen, Frist.** Nicht durch Code schließbar: Der Nachweis ist ein externes Dokument. Bis dahin bleibt die Werbekennzeichnung artikelgenau (D19) — sie ist unabhängig davon korrekt. |
| #1028 | KI-VO, maschinenlesbare Kennzeichnung, Frist 02.12.2026 | **offen, Frist überschritten.** Die technische Kennzeichnung steht (`ki_provenienz_gate`, `ki_cover_herkunft`). Was fehlt, ist der Abnahmeproof nach `docs/KI-TRANSPARENZ-ABNAHME.md` §5 — ein Dokument, kein Code. |

Beide sind **keine** technischen Blockaden des Blogs. Sie sind Pflichten mit
externem Nachweis und bleiben als solche sichtbar.

---

## 7. Der eine Akt, den der Betreiber setzt

Alles andere ist entschieden. Was fehlt, ist die **menschliche Freigabe** — sie
ist es, die D13 und D24 verlangen, und sie ist bewusst kein Agentenakt.

```bash
# 1. Was freigegeben ist und was heilt:
sed -n '1,40p' docs/BLOCKADEN-REGISTER-2026-12-27.md

# 2. Die Fachprüfung lesen und bestätigen:
less ENTSCHEIDUNG-FACHPRUEFUNG-2026-12-27.md

# 3. Bestätigen (setzt die Freigabe, öffnet die 98 Heilungen):
python3 scripts/faktenfrische_befund_ledger.py --entscheiden <befund-id> \
    --von "Frank Hartung" --begruendung "<Begründung aus dem Register>"
```

Bis dieser Akt gesetzt ist, bleibt der Bestand blockiert — **und das ist
korrekt so.** Die Entscheidung steht; die Unterschrift fehlt noch.
