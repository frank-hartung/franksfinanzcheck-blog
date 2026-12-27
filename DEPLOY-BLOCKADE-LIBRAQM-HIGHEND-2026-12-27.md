# Deploy-Blockade: das Pillow-Wheel braucht `libraqm` (27.12.2026)

**Auftrag:** „Mache wie vorgeschlagen weiter" – den roten Deploy als eigenes
Ticket aufnehmen, die Ursache messen und den Schließpfad liefern, ohne die
Live-Site anzufassen.

**Ergebnis in einem Satz:** Nicht die Cover sind falsch und nicht die Wache ist
kaputt – das **selbst gebaute Pillow-Wheel 13.0.1 bindet `libraqm.so.0`
dynamisch**, und diese Bibliothek fehlt in den Laufzeit-Jobs. Deshalb stirbt
jeder Lauf beim ersten Pillow-Import, also an der Stufe
„Cover-Herkunft – Selbsttest", und seit dem 26.12.2026 geht kein Artikel mehr
live.

---

## 1. Der Befund, im Lauf belegt

Aus den Check-Run-Annotationen des Qualitäts-Gates zu `f72a6d8`
(Lauf [52135394445](https://github.com/frank-hartung/franksfinanzcheck-blog/actions/runs/52135394445)):

```
scripts/ki_cover_herkunft.py --selftest Exit 1: ImportError: libraqm.so.0: cannot open shared object file: No such file or directory
scripts/cover_render_check.py --selftest Exit 1: ImportError: libraqm.so.0: cannot open shared object file: No such file or directory
scripts/pillow_wache.py --selftest Exit 2: ✗ G6 der echte Bestand ist grün: P6-RUECKBAU data/pillow_schutz_vertrag.json:0 – Rückbau überfällig: Pin 13.0.1 trägt den Fix ab 13.0.1, die Härtung ist damit überflüssig
```

**Herkunft der Fundstelle:** Diese Annotationen stammen aus dem Gate-Job
desselben Commits (`f72a6d8`) – derselbe Pin, dieselben Skripte, dieselbe
Stufe, die im Deploy-Job rot ist. Der Deploy-Job selbst trug bisher nur
„Process completed with exit code 1" ohne Text; mit der Härtung aus §3 trägt
der nächste Lauf seine eigene Annotation nach (§6).

Die Ursache steht im Bau des Wheels:
`.github/workflows/pillow-patchwerk-freigabe.yml`, Zeile 72 installiert auf dem
**Bau**-Rechner `libfreetype6-dev libraqm-dev …`. Pillow linkt dann gegen die
vorhandene `libraqm` – das fertige Wheel trägt also eine **Laufzeit-Abhängigkeit
auf `libraqm.so.0`**, die kein Job deklariert. Die PyPI-Wheels bringen RaQM
gebündelt mit; das Patchwerk-Wheel nicht.

## 2. Die Zeitachse (gemessen, nicht erinnert)

| Zeit (UTC) | Stand | Rot an der Stufe |
|---|---|---|
| 26.12. 18:09 | `5b56e73` – **letzter grüner Deploy** | – |
| 26.12. 18:16 | `fa6c765` PR #1725 „patchwerk-freigabe 13.0.1" | – |
| 26.12. 18:48 | `2fa8e20` PR #1726 „pin+vertrag" | – |
| 26.12. 20:05 – 27.12. 11:52 | jede Auslieferung | **„Py-Abhängigkeiten für Gate-Chain"** (Pip löst die PEP-508-Form `pillow==13.0.1 @ …` nicht auf) |
| 27.12. 11:12 | `f9850f5` PR #1743 „repariere Pillow-Direkt-URL-Pin" | – |
| ab 27.12. 12:02 | `cff562a`, `2c08bd4`, `a2c228a`, `d50d291`, `f72a6d8` | **„Cover-Herkunft – Selbsttest (Wache muss lauffähig sein)"** |

Die Verschiebung der roten Stufe ist der Beweis: Sobald Pip den Pin auflöste,
rückte der Fehler eine Stufe weiter – an den ersten Verbraucher von Pillow. Das
ist kein Cover-Befund, sondern ein kaputter Import.

**Warum es wie ein Inhaltsbefund aussah:** `ki_cover_herkunft.py` fing nur
`WerkzeugFehler` ab. Eine ImportError-Ausnahme lief als Traceback durch und
endete mit **Exit 1** – und 1 heißt in diesem Werkzeug „Inhaltsbefund". Eine
Ausnahme erzeugt zusätzlich keine `::error::`-Zeile, im Check-Run stand deshalb
nur „Process completed with exit code 1" ohne Text. Der einzige Ort mit der
Ursache war das Job-Log – und der Log-Host (`*.blob.core.windows.net`) ist aus
der Agenten-Sandbox nicht erreichbar (dieselbe Wand bei `gh run view --log`).
Ein Befund ohne Fundstelle, zwei Tage lang.

## 3. Was im Code geschlossen ist (belegt)

`scripts/ki_cover_herkunft.py` benennt seinen Ausfall jetzt selbst:

* `_werkzeugabbruch()` gibt **Exit 2** (Werkzeugfehler, C33/C38 – nie
  Inhaltsbefund), setzt eine **`::error::`-Annotation** (damit steht der Grund
  im Check-Run, ohne Log) und druckt Klasse, Text, eine Umgebungszeile
  (**Pillow-Fassung, Python, Interpreterpfad**) und den Traceback.
* Zwei neue `except`-Zweige fangen die beiden real aufgetretenen Fälle:
  eine Ausnahme (ImportError) und ein `sys.exit("FEHLER: …")` aus einem
  importierten Modul (`generate_covers.py` ohne Pillow).

Belegt in drei Läufen (lokal, reproduzierbar):

| Fall | Vorher | Nachher |
|---|---|---|
| Pillow vorhanden, alles gesund | Exit 0 | **Exit 0** (unverändert grün) |
| Ausnahme im Selbsttest (simuliert) | Traceback, Exit 1, keine Annotation | **Exit 2**, `::error::`, „Umgebung: Pillow 13.0.0 · Python 3.11.2 · …/python", Traceback |
| kein Pillow (`sys.exit` aus `generate_covers`) | Exit 1 (sah wie Inhaltsbefund aus) | **Exit 2**, `::error:: "Selbsttest abgebrochen: SystemExit: FEHLER: pillow nicht installiert"`, Umgebungszeile |

Mitgeführt: 45 Cover-Regressionstests grün, Syntaxwache 809 Dateien,
Governance-Vertrag 47 Regeln, Integritäts-Siegel unberührt (die Datei steht
nicht unter `FEST`).

## 4. Der Schließpfad für die Auslieferung (zwei Wege, beide klein)

**Weg A – Laufzeit liefert die Bibliothek (schnell, hält den Sicherheitsfix).**
Eine Zeile je Laufzeit-Job, direkt neben den bereits vorhandenen
Systempaketen (`hunspell`):

```bash
sudo apt-get install -y -qq libraqm0
```

Betroffen sind die Jobs, die `requirements-ci.txt` installieren und danach
Pillow benutzen:

* `.github/workflows/deploy.yml` – Schritt „Py-Abhängigkeiten für Gate-Chain"
  (dort steht schon `sudo apt-get install … hunspell hunspell-de-de`)
* `.github/workflows/link-check.yml` – Zeile 71, wo `requirements-ci.txt`
  installiert wird (dort mit `|| true`, deshalb meldet das Gate die Wachen
  statt an Pip zu stoppen – genau dieser Umstand hat den Befund sichtbar
  gemacht)

**Weg B – das Artefakt reparieren (dauerhaft, unabhängig von jedem Job).**
Das Wheel ohne dynamische RaQM-Bindung bauen: `libraqm-dev` aus der
Bauumgebung entfernen (Pillow linkt dann ohne RaQM) **oder** statisch linken,
Release neu erzeugen, Hash in `requirements-ci.txt` neu setzen – über
`scripts/pillow_patchwerk.py --pin-version`, nie von Hand. Das ist ein
Betreiberakt (Release + `workflow_dispatch`), und es ist der Weg, der die
Klasse „Wheel braucht eine Bibliothek, die keiner deklariert" für immer
schließt.

**Nicht empfohlen:** Pin zurück auf PyPI 13.0.0. Das öffnet den SIGFPE wieder
(der Alert bleibt offen) und widerspricht der Schließung aus #1726 – die
Härtung wäre dann wieder die einzige Ebene.

**Reihenfolge:** A macht den Deploy heute grün, B macht ihn robust. Danach gilt
#1749 (Rückbau der Härtung, `haertung_aktiv: false`), denn ab einem Pin, der
den Fix trägt, ist die Brücke ein Denkmal – P6 meldet das bereits
(`pillow_wache.py --selftest` rot, siehe Annotation oben).

## 5. Was ich bewusst nicht getan habe

* **Keine Workflow-Datei angefasst.** `.github/workflows/**` ist geschützt und
  braucht den ausdrücklichen Auftrag; der Patch für Weg A steht oben wörtlich,
  er ist eine Zeile je Datei.
* **Keinen Pin und keinen Hash geändert.** #1749 sagt ausdrücklich: „keine
  stillschweigende Änderung an gepinnten Hashes" – ein Direkt-URL-Pin gehört
  über `pillow_patchwerk.py`, nicht über eine Handänderung.
* **Kein Release gebaut oder neu veröffentlicht** (Betreiberakt).
* **Die Live-Site nicht berührt.** Der Deploy bleibt rot; es geht weiterhin
  nichts Kaputtes live – es geht nur nichts raus (Pages-Artefakt wurde nie
  hochgeladen).

## 6. Was der nächste Lauf auf `main` zeigt

Der Deploy scheitert weiter, aber ab jetzt **lesbar**: Die Annotation nennt
`ImportError: libraqm.so.0 …` samt Umgebungszeile. Damit ist die Frage „Pin
oder Wache", die zwei Tage offen war, in einem Lauf entschieden – ohne
Log-Host, ohne Rateweg.

---

**Abschlussvermerk:** Ursache gemessen (dynamische `libraqm`-Bindung des
Patchwerk-Wheels, belegt über die Check-Run-Annotationen von `f72a6d8`), die
Wache so gehärtet, dass sie ihren Ausfall selbst benennt (Exit 2 + Annotation +
Umgebung, drei Läufe belegt), und zwei Schließwege dokumentiert – Weg A als
Ein-Zeilen-Patch, Weg B als Artefakt-Reparatur. Die Anwendung von Weg A
verlangt den ausdrücklichen Auftrag für `.github/workflows/**`.
