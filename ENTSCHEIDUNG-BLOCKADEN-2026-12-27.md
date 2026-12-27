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

**Damit geschlossen:** #1730 (Qualitätsprüfung rot), #1740 (Affiliate-Wachen:
Werkzeugfehler), #1741 (Affiliate-Integritäts-Wache), #1744
(Sprach-Qualitäts-Pipeline), #1737 (Produktions-Wache Content-Engine) —
alle fünf tragen im Issue-Runbook `alert-runbook: installation`, also genau
diese Klasse.

---

## 3. W2 — die eingefrorene Auslieferung (#1733)

**Befund.** Der `deploy`-Job bricht beim Schritt
„Cover-Herkunft – Selbsttest (Wache muss lauffähig sein)“ ab (Lauf 52132983078,
Schritt 36 = failure). Seitdem ist der Live-Stand eingefroren.

**Was belegt ist.** Der Installations-Schritt im selben Job war **grün**
(Schritt 5). Die Ursache aus §2 greift hier also *nicht*. Der Selbsttest scheitert
aus einem anderen Grund.

**Was nicht belegt ist — und warum.** Der Grund steht im Schritt-Log dieses
Laufs. Die Log-Ablage von GitHub Actions ist aus dieser Arbeitsumgebung nicht
erreichbar; der Lauf wurde deshalb **nicht** blind „geheilt“. Eine Vermutung
(angefangen bei der Pillow-Härtung aus #1749) wäre genau die Art von
Flickenteppich, die dieses Repo ausdrücklich verbietet.

**Lokal geprüft.** `scripts/ki_cover_herkunft.py --selftest` läuft auf dem
liegenden Stand **grün** (mit Pillow 13.0.0, Python 3.11, mit und ohne
`CI=true`/`GITHUB_ACTIONS=true`). Der Fehler ist also umgebungsabhängig.

**Dauerhafte Entscheidung.** Der Schritt darf die Auslieferung anhalten —
das ist gewollt (C38). Der Schließpfad ist **ein** Schritt: das Log lesen und den
genannten Grund beheben. Ein zweiter Deploy-Lauf trifft dasselbe Urteil und ist
verschwendet. Bis der Grund vorliegt, bleibt #1733 offen; er ist der *eine*
echte Auslieferungsblocker.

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
| #1729 | Deploy auf GitHub Pages | `selbsttest` | **offen** — W2, §3 (dieselbe Kette wie #1733) |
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
