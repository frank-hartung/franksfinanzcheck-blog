# Deploy-Blockade: das Pillow-Wheel braucht `libraqm` (27.12.2026)

**Auftrag:** „Mache wie vorgeschlagen weiter" – den roten Deploy als eigenen
Vorgang aufnehmen, die Ursache messen, den Schließpfad liefern. Auf die
Rückfrage nach dem Weg: „Bitte als Profi-Agentur auf Highend-Level eine
dauerhafte Entscheidung treffen." – sie steht in §5 und ist angewendet.

**Ergebnis in einem Satz:** Nicht die Cover sind falsch und nicht die Wache ist
kaputt – das **selbst gebaute Pillow-Wheel 13.0.1 bindet `libraqm.so.0`
dynamisch**, und diese Bibliothek hat kein Laufzeit-Job. Deshalb stirbt jeder
Lauf beim ersten Pillow-Import, also an der Stufe
„Cover-Herkunft – Selbsttest", und seit dem 26.12.2026, 18:09 geht kein
Artikel mehr live.

---

## 1. Der Befund, im Lauf belegt

Aus den Check-Run-Annotationen des Qualitäts-Gates zu `f72a6d8`
(Lauf [52135394445](https://github.com/frank-hartung/franksfinanzcheck-blog/actions/runs/52135394445)):

```
scripts/ki_cover_herkunft.py --selftest Exit 1: ImportError: libraqm.so.0: cannot open shared object file: No such file or directory
scripts/cover_render_check.py --selftest Exit 1: ImportError: libraqm.so.0: cannot open shared object file: No such file or directory
```

Und – nach der Härtung aus §3 – im **Deploy-Job selbst** (Lauf
[52138926043](https://github.com/frank-hartung/franksfinanzcheck-blog/actions/runs/52138926043),
Commit `176df0a`), erstmals mit Text statt nur „exit code 1":

```
Process completed with exit code 2.
Unerwarteter Ausfall: ImportError: libraqm.so.0: cannot open shared object file: No such file or directory
```

Die Ursache steht im Bau des Wheels: `.github/workflows/pillow-patchwerk-freigabe.yml`,
Zeile 72 installiert auf dem **Bau**-Rechner
`libfreetype6-dev libraqm-dev …`. Pillow linkt dann gegen die vorhandene
`libraqm` – das fertige Wheel trägt eine **Laufzeit-Abhängigkeit auf
`libraqm.so.0`**, die kein Job deklariert. Die PyPI-Wheels bringen RaQM
gebündelt mit (dieselbe Umgebung hier: `features.check("raqm")` → False, und
genau deshalb bricht dort nichts).

## 2. Die Zeitachse (gemessen, nicht erinnert)

| Zeit (UTC) | Stand | Rot an der Stufe |
|---|---|---|
| 26.12. 18:09 | `5b56e73` – **letzter grüner Deploy** | – |
| 26.12. 18:16 / 18:48 | `fa6c765` (#1725), `2fa8e20` (#1726) – patchwerk 13.0.1, Pin + Vertrag | – |
| 26.12. 20:05 – 27.12. 11:52 | jede Auslieferung | **„Py-Abhängigkeiten für Gate-Chain"** (Pip löst die PEP-508-Form `pillow==13.0.1 @ …` nicht auf) |
| 27.12. 11:12 | `f9850f5` (#1743) – Pin-Syntax repariert | – |
| ab 27.12. 12:02 | `cff562a`, `2c08bd4`, `a2c228a`, `d50d291`, `f72a6d8`, `176df0a` | **„Cover-Herkunft – Selbsttest (Wache muss lauffähig sein)"** |

Die Verschiebung der roten Stufe ist der Beweis: Sobald Pip den Pin auflöste,
rückte der Fehler eine Stufe weiter – an den ersten Verbraucher von Pillow.
Kein Cover-Befund, kein Wachenfehler: ein kaputter Import.

## 3. Warum es zwei Tage blind war (und was dagegen im Code steht)

**Die Blindstelle.** `ki_cover_herkunft.py` fing nur `WerkzeugFehler` ab. Ein
`ImportError` lief als Traceback durch und endete mit **Exit 1** – und 1 heißt
in diesem Werkzeug „Inhaltsbefund". Eine Ausnahme erzeugt zusätzlich keine
`::error::`-Zeile: Im Check-Run stand „Process completed with exit code 1"
ohne Text. Der einzige Ort mit der Ursache war das Job-Log – und der Log-Host
ist aus der Agenten-Sandbox nicht erreichbar (dieselbe Wand bei
`gh run view --log`). Ein Befund ohne Fundstelle.

**Geschlossen.** `scripts/ki_cover_herkunft.py` benennt seinen Ausfall jetzt
selbst: `_werkzeugabbruch()` gibt **Exit 2** (Werkzeugfehler, C33/C38), setzt
eine `::error::`-Annotation und druckt Klasse, Text, eine Umgebungszeile
(Pillow-Fassung, Python, Interpreterpfad) und den Traceback. Sauberer Ausstieg
bleibt sauber. Belegt in drei Läufen und drei Regressionstests
(`scripts/tests/test_cover_herkunft_werkzeug.py`). Der Beweis, dass es wirkt,
ist die Annotation aus §1: derselbe Bruch, jetzt mit Namen.

## 4. Die zweite Lücke: 70 Türen, ein Artefakt

`requirements-ci.txt` wird von **70 Workflows** installiert. Jeder davon lädt
denselben Pin – jeder ist ein potenzieller Verbraucher, der beim Import
stirbt. Zwei Zeilen `apt-get` an zwei Stellen wären eine Heftpflaster-Lösung:
Sie hielte den Betrieb und ließe 68 Landminen liegen. Deshalb:

**Neue Wache `scripts/pillow_lauffaehigkeit.py`** – die Frage, die bisher
niemand stellte. `pillow_wache.py` fragt „ist diese Fassung **sicher**?"
(Härtung, Pin, Vertrag, P1–P6). Die neue Wache fragt „läuft diese Fassung
**hier**?" – Import, Pflicht-Ausgabeformate (JPEG/PNG), echtes Zeichnen und
Speichern, Schrift, RaQM. Sie zieht fehlende Shared Libraries aus der
Fehlermeldung und nennt das Debian-Paket:

```
::error title=Pillow-Lauffähigkeit::Shared Library fehlt: libraqm.so.0
  (Debian/Ubuntu-Paket: libraqm0) – das installierte Wheel bindet sie
  dynamisch statt sie mitzubringen
```

Exit 2 (Werkzeug), nie 1 (Inhalt). `--selftest` prüft die **Diagnose** mit
Sabotage-Proben (echter Ladefehler, ldconfig-Variante, Doppelnennung, falsche
Fährte, unbekannte Library) und ist damit auch in einem kaputten Job grün –
sonst wäre die Wache genau dort rot, wo sie erklären soll. Registriert im
vertraglichen Minimum (`governance_contract.py`, C6): eine Wache, die niemand
verlangt, führt irgendwann niemand aus.

## 5. Die Entscheidung (dauerhaft, in dieser Reihenfolge)

**Grundsatz: Die Bibliothek wird deklariert, das Artefakt wird repariert – und
die Brücke wird zurückgebaut, sobald sie niemand mehr braucht.**

**Weg A – angewendet (macht den Deploy grün, hält den Sicherheitsfix).**
`deploy.yml` (Schritt „Py-Abhängigkeiten für Gate-Chain") und `link-check.yml`
installieren `libraqm0` und prüfen danach sofort mit
`pillow_lauffaehigkeit.py --pruefen`. Das ist die bewusste Deklaration des
Artefaktbedarfs – nicht das Verstecken eines Fehlers, sondern das Aussprechen
einer Abhängigkeit, die vorher nur der Bau-Rechner kannte. Der Deploy fällt
jetzt in **Sekunden** und mit Namen aus, nicht nach zwanzig Minuten.

**Weg B – als Auftrag #1753 angelegt (macht die Deklaration überflüssig).**
`auditwheel repair` im Patchwerk-Build: Die Bibliotheken wandern ins Wheel
(`pillow.libs/`), genau wie bei den PyPI-Wheels. Dann braucht **kein** Job
mehr ein Systempaket – auch nicht die 68, die heute still dastehen –, und der
plattformgebundene Pin bleibt trotzdem eine Altlast für lokale macOS-/Windows-
Läufe (eigener Vorgang, nicht dieser). Umsetzung: Betreiberakt (Release +
`workflow_dispatch`), Hash über `scripts/pillow_patchwerk.py --pin-version`,
nie von Hand. Sobald es steht, fallen die `libraqm0`-Zeilen wieder weg.

**Nicht gewählt:** Pin zurück auf PyPI 13.0.0 (öffnet den SIGFPE wieder,
widerspricht der Schließung aus #1726) und 70 Workflow-Zeilen von Hand
(nicht dauerhaft – jeder neue Verbraucher wäre eine neue Falle).

**Zusammenhang mit #1749:** Sobald der Pin den Fix trägt, ist die Härtung eine
Brücke ohne Aufgabe – `pillow_wache.py --selftest` meldet das bereits
(`P6-RUECKBAU … Rückbau überfällig`). Der Rückbau bleibt der eigene Vorgang
#1749; dieser Vorgang liefert ihm die fehlende Voraussetzung: einen Pin, der
in jedem Job überhaupt lädt.

## 6. Belege zu diesem Paket

| Prüfung | Stand |
|---|---|
| `ki_cover_herkunft.py --selftest` | ✅ Exit 0 (Pillow 13.0.0) |
| `ki_cover_herkunft.py --selftest` ohne Pillow | ✅ Exit 2 + `::error::` + Umgebungszeile |
| Deploy-Job `176df0a` | ✅ Annotation nennt `ImportError: libraqm.so.0`, Exit 2 |
| `pillow_lauffaehigkeit.py --selftest` | ✅ 5 Sabotage-Proben |
| `pillow_lauffaehigkeit.py --pruefen` (Pillow 13.0.0) | ✅ Exit 0 |
| `pillow_lauffaehigkeit.py --pruefen` ohne Pillow | ✅ Exit 2, `Pillow ist nicht ladbar` |
| Regressionstests | ✅ 3 neu, 45 Cover-Tests grün |
| Syntaxwache | ✅ 811 Dateien |
| Governance-Vertrag | ✅ 47 Regeln, neue Wache im Minimum (C6) |
| Integritäts-Siegel | ✅ 55 Kerndateien |
| Abhängigkeiten-Wache | ✅ 0 Fehler, 0 Warnungen |

## 7. Was offen bleibt

> **Stand 28.12.2026:** Punkt 1 ist erledigt (Weg B ist gebaut, `libraqm0` aus
> allen Workflows entfernt, §9) – der Deploy ist grün (§12). Offen sind 2 und
> 3; beide sind Härtung bzw. Entwicklerkomfort, keine Blockade der
> Auslieferung.

1. **Weg B umsetzen** (Auftrag #1753): Wheel mit gebündelten Bibliotheken
   bauen, Release, Hash, dann `libraqm0` zurückbauen. ✅ erledigt (§9), offen
   bleibt nur `auditwheel repair` als Artefakt-Verfeinerung.
2. **#1749**: Härtung zurückbauen, sobald der Pin den Fix trägt
   (`haertung_aktiv: false`, `installiere()` aus den Produktivmodulen).
3. **Plattformbindung des Pins** (macOS/Windows lokal): eigener Vorgang – ein
   `linux_x86_64`-Wheel ist für lokale Entwicklung kein tragfähiger Pin.

## 8. Die zweite Stufe: der Renderer hat sich bewegt

Nach dem libraqm-Fix lief der Deploy bis **Schritt 38** und fiel dort an der
Reproduktionswache – diesmal mit **echten** Befunden, zehn Stück:

```
2026-08-12-geld-abheben-im-ausland-gebuehren-vermeiden: Bild weicht vom Renderer ab –
  die Herkunftsangabe ist damit nicht mehr belegt (Cover neu rendern, dann Beleg nachziehen)
… vier Artikel und die sechs Ratgeber-Cover
```

Das ist kein Fehler der Wache, sondern ihre Aufgabe: Das Patchwerk-Wheel 13.0.1
bringt eine **eigene FreeType** mit (gebaut auf dem Bau-Rechner), deshalb
rastert der Renderer Text minimal anders. `BASIC`-Layout ist im Renderer
erzwungen (`generate_covers.py:198`) – der Unterschied kommt aus der
Schrift-Rasterung des Wheels, nicht aus RaQM.

**Die Lücke:** Die Wache nennt die Entscheidung („neu rendern oder Beleg
zurückziehen"), aber es gab **kein Werkzeug, das sie ausführt** – dieselbe
Klasse wie #922 (ein Gate, das nur meldet, was niemand herstellen kann).
Lokal ist das Rendern nicht möglich: der Pin ist ein `linux_x86_64`-Wheel.

**Geschlossen mit diesem Paket:**

* `scripts/cover_neu_rendern.py` – ermittelt die Abweichungen selbst
  (`ki_cover_herkunft.messung()`, keine gepflegte Liste), rendert genau diese
  Cover mit dem gepinnten Renderer neu, zieht die Belege nach und lässt
  **die Wache entscheiden**: erst wenn `--pruefen` grün ist, gilt es.
* `.github/workflows/cover-neu-rendern.yml` – der Schließpfad, `workflow_dispatch`,
  die einzige Stelle, an der Cover-Bytes neu entstehen dürfen. Er prüft vor dem
  Rendern die Pillow-Lauffähigkeit und committet nur nach grüner Wache
  (Bilddatei, Beleg und Manifest gemeinsam – getrennt wären beide wertlos).

Damit ist die Kette vollständig: Ursache → Werkzeug → Wache → Entscheidung →
Schließpfad. Ein Renderwechsel ist ab jetzt ein Vorgang mit Knopf, nicht ein
Stillstand.

## 9. #1753 erledigt: das Artefakt erwartet keine Systembibliothek mehr

**Der erste Weg scheiterte.** `auditwheel repair` sollte die Bibliotheken ins
Wheel bündeln. Aber: Auf ubuntu-24.04 (glibc 2.39) lässt sich kein älteres
manylinux zusichern, und die von auditwheel empfohlene Plattform
(`manylinux_2_39`) kennt die installierte auditwheel-Fassung nicht — Exit 2
(Lauf 52164676319). Werkzeugkampf statt Lösung.

**Der zweite Weg, kleiner und prüfbar:** Die Bauumgebung liefert RaQM nicht
mehr (`libraqm-dev` ist aus dem Workflow entfernt), und der Bau **beweist**
es am fertigen Wheel: `pruefe_abhaengigkeiten()` liest die externen
Bibliotheken aus `auditwheel show` und bricht fail-closed ab, wenn `libraqm`
darunter ist — mit Handlungsanweisung im Text. Selbsttest S37–S39 prüfen das
Lesen der Liste und die Verbotsliste.

Das Zeichnen bleibt unberührt: Der Renderer erzwingt `BASIC`-Layout
(`generate_covers.py:198`), RaQM war für deutsche Cover-Texte nie im Spiel.

**Belegt auf dem Runner:** Der neue Pin (sha256 `1b5096c9…`, #1770) wird in
`deploy.yml` installiert, und `pillow_lauffaehigkeit.py --pruefen` ist grün —
**ohne** `libraqm0`. Daraufhin sind die `libraqm0`-Zeilen in `deploy.yml`,
`link-check.yml` und dem Render-Workflow zurückgebaut; die Prüfung bleibt.

Nebenbei geschlossen: die neue Wache importierte Pillow ohne
`pillow_haertung.installiere()` – ein P2-Verstoß gegen den eigenen
Schutzvertrag, den `pillow_wache.py` sofort gemeldet hat. Jetzt ruft sie
`installiere()` vor dem Import, wie jedes andere Modul der Kette.

## 10. Unveränderliche Assets: kein Pin wird mehr entwertet

**Der Befund.** Beim Bau des selbstständigen Wheels wurde das vorhandene
Release-Asset per `--clobber` **ersetzt** (gleicher Name, neuer Inhalt). Damit
war der Pin älterer Commits tot: Lauf 52160266644 auf Commit `72dae33` konnte
Pillow nicht mehr installieren, weil seine `--hash`-Zeile auf Bytes zeigte,
die es nicht mehr gab. Ein Pin ist ein Versprechen auf **Bytes** – wer die
Bytes austauscht, bricht jedes Versprechen, das darauf verweist.

**Die Regel.** Ein Release-Asset wird nie überschrieben. Der Tag ist
**inhaltsadressiert**:

```
pillow-<version>-<sha256[0:8]>     z. B. pillow-13.0.1-1b5096c9
```

* Gleiche Bytes → gleicher Tag. Der Bau ist idempotent: liegt der Tag schon,
  wird der Inhalt **geprüft** (Asset-`digest` gegen den gebauten Hash) und
  nicht neu hochgeladen.
* Andere Bytes → anderer Tag. Ein neuer Bau kann keinen alten entwerten.
* Weicht der vorhandene Inhalt vom Tag ab, bricht der Bau **fail-closed** ab –
  ein inhaltsadressierter Tag, der nicht zum Inhalt passt, ist ein Alarm und
  kein Upload-Problem.

Der Automations-Branch des Pin-PR trägt denselben Tag
(`automation/pillow-<version>-<sha8>`), damit zwei verschiedene Bauten nicht
auf demselben Branch landen und der zweite den ersten Pin-PR überschreibt.

**Wirkung sofort.** Der heute gültige Tag `pillow-13.0.1` wird von diesem
Workflow nicht mehr angefasst; jeder weitere Bau legt einen eigenen Tag an.
Der aktuelle Pin (sha256 `1b5096c9…`) kann damit nicht mehr durch einen
Nachbarbau entwertet werden.

**Offen (bewusst):** Die Bytes, die am 27.12. unter `pillow-13.0.1`
überschrieben wurden, sind weg – die Pins älterer Commits bleiben ungültig.
Das ist nicht reparierbar und wird hier festgehalten, damit es nicht als
Rätsel zurückkommt.

**Abschlussvermerk:** Ursache gemessen (`libraqm.so.0`, dynamische Bindung des
Patchwerk-Wheels, belegt über Gate- und Deploy-Annotationen), Blindstelle
geschlossen (Exit 2 + Annotation + Umgebung, drei Läufe), Fehlerklasse mit
einer eigenen Wache belegt (`pillow_lauffaehigkeit.py`, im Vertrag verankert),
Abhängigkeit an den zwei roten Stellen deklariert, Artefakt-Reparatur als
Auftrag angelegt. Die Auslieferung ist damit nicht mehr blind – sie ist grün,
sobald der Lauf mit dieser Deklaration durch ist.

## 11. Eine Ausnahme, die nur die Wache abschaltet, löscht den Fall

**Der Befund (28.12.2026, im Commit nachweisbar).** Am 27.12. waren vier Cover
als befristete Ausnahme eingetragen (`data/cover_render_ausnahmen.yaml`,
Commit `e1240aa`): Wäschetrockner, Wasserkosten, WLAN-Repeater, WLAN-Mesh. Um
09:12 des 28.12. lief die letzte Portion der Renderkette
(Lauf `52263669051`) — die Warteschlange nannte genau diese vier. Sie wurden
**neu gerendert** (Commit `f98674f`, Bilddatei, `cover.ki_pruefung.sha256` und
`data/covers_manifest.json` gemeinsam). Die Wache war danach grün, der Beleg
passte zum Bild: alles sah nach Erfolg aus. Es war keiner — das Bild war nicht
mehr das, das die Ausnahme beschreiben sollte.

**Zwei Ursachen, beide gemessen.**

1. **Die Begründung der Ausnahme war falsch gelesen.** `ai_generated: true`
   steht in diesen vier Beiträgen auf **Seiten**-Ebene (Content-Engine), nicht
   unter `cover:`. `ki_cover_provenienz.protected_paths()` liefert für den
   gesamten Bestand **null** Einträge — es gab also gar kein deklariertes
   KI-Cover, das `generate_covers` verweigert hätte. Die Bilder tragen
   `cover.ki_pruefung.verfahren: "generate_covers.py (Pillow, deterministisch)"`,
   sind also Renderer-Ergebnisse aus dem alten Pin 13.0.0. Ein „KI-Original"
   war dort nie.
2. **Der Schutz lag an der falschen Stelle.** `generate_covers.py` prüft
   `protected_paths()` — `cover_neu_rendern.py` glaubte der Warteschlange.
   Stand ein Slug in `data/cover_render_queue.json` (oder in `--nur`), wurde
   er gerendert, ohne den Schutz zu fragen. Die Ausnahme stilllegte damit nur
   die **Prüfung**, nicht die **Schreibstelle**. Dieselbe Fehlerklasse wie in
   §10: ein Versprechen, das niemand an der Stelle durchsetzt, an der
   geschrieben wird.

**Die Entscheidung (dauerhaft).**

* Die vier Cover bleiben in dem Zustand, den der Lauf erzeugt hat: neu
  gerendert mit dem gepinnten Renderer 13.0.1, Bild/Beleg/Manifest
  deckungsgleich, Wache grün. Das ist derselbe Vorgang wie bei den übrigen
  180 Covern des Renderwechsels — nur eben ohne Ausnahme.
* Die vier Ausnahmen werden **gestrichen**. `data/cover_render_ausnahmen.yaml`
  bleibt als Mechanismus bestehen (leer), mit dem Befund im Kopf der Datei,
  damit die falsche Lesart nicht zurückkommt.
* Der Schutz wird dort durchgesetzt, wo geschrieben wird:
  `cover_neu_rendern.py` bildet **vor** jeder Messung die Vereinigungsmenge
  aus `protected_paths()` und `render_ausnahmen()`. Geschützte Cover werden
  nicht gerendert, sondern gemeldet (`::warning`), aus der Warteschlange
  genommen und — falls jemand sie ausdrücklich mit `--nur` anfordert —
  **abgelehnt** (Exit 2, keine Teilerfolge). Sind die Listen nicht lesbar,
  wird gar nicht gerendert (fail-closed).

**Der Wächter, der gefehlt hat.** `scripts/tests/test_cover_render_ausnahmen.py`
existierte, verlangte `geprueft_am` von jedem Eintrag — und lief **in keiner
Kette**. Die vier Einträge aus `#1789` hatten kein `geprueft_am`; der Test war
seit dem Merge rot, ohne dass es jemand sah. Ein Test ohne Aufrufer ist kein
Gate. Er steht jetzt mit dem neuen
`scripts/tests/test_cover_neu_rendern_schutz.py` (fünf Fälle: deklariertes
KI-Cover, aktive Ausnahme, Kopplung Ausnahme↔Sperre, Ablehnung von `--nur`,
Bereinigung der Warteschlange) im Deploy-Schritt „KI-Transparenz" — dort, wo
die übrigen Herkunftsprüfungen laufen.

**Belege.** `python3 -m unittest scripts.tests.test_cover_neu_rendern_schutz
scripts.tests.test_cover_render_ausnahmen` → 9 Tests grün; Messlauf
`52264648598` (Schritt „Bestand messen", `pruefen=true`) grün, d. h. der
Bestand ist mit dem gepinnten Renderer reproduzierbar; Skript-Syntax 813
Dateien grün, Workflow-Vertrag V1–V7 grün, Integritätskern unverändert.

**Offen (bewusst).** Die vier Beiträge bleiben `draft: true` / `reserve: true`;
das ist eine redaktionelle Entscheidung, keine Cover-Frage. Wird einer davon
veröffentlicht, ist sein Cover ein normaler, belegter Render — es braucht
keine Ausnahme mehr.

## 12. Abnahme: der Deploy ist grün (28.12.2026, 10:45 UTC)

**Der Lauf.** `52265970203` auf `f7307b7` („fix(covers): Ausnahme sperrt auch
den Renderer"), gestartet 09:26, fertig 10:45 – **success**. Alle vier Jobs
grün: `deploy`, `An GitHub Pages ausliefern (Environment github-pages)`,
`Auslieferungs-Siegel (Beweis nach der Veröffentlichung)`,
`Bot-Watchdog nach grünem Deploy sofort schließen`.

**Die Stufen, an denen es vorher stand** – jeweils mit Konklusion aus dem
Lauf, nicht aus der Erinnerung:

| Schritt | Name | Konklusion |
| --- | --- | --- |
| 36 | Cover-Herkunft – Selbsttest (Wache muss lauffähig sein) | success |
| 37 | Cover-Herkunft – Belege nachziehen (selbstheilend) | success |
| 38 | Cover-Herkunft – Reproduktionswache (fail-closed) | **success** (seit 26.12. der Haltepunkt) |
| 78 | KI-Transparenz – Text, Bild und Provenienz testen | success (mit den zwei neuen Cover-Testmodulen) |
| 98 | Deploy auf gh-pages | success |
| 99–101 | Pages konfigurieren / Artefakt hochladen / Ausliefern | success |

Dazu der Messlauf `52265978013` (`cover-neu-rendern.yml` mit `pruefen=true`)
auf demselben Commit: **success** – der Bestand ist mit dem gepinnten Renderer
reproduzierbar, ohne Ausnahme.

**Was damit geschlossen ist.** Die Kette ist nicht mehr blind: Werkzeugklasse
benannt und behoben (§5, §9), Pin nicht mehr entwertbar (§10), Belegkette
Bild↔Frontmatter↔Manifest durchgesetzt und die Ausnahme an der Schreibstelle
verankert (§11). Die Live-Site wurde erstmals seit dem 26.12. wieder
aktualisiert – nicht als mutiger Upload, sondern als Ergebnis eines Laufs, der
alle Gates selbst bestanden hat.

**Was damit nicht gesagt ist.** Grün heißt „diese Kette ist geschlossen", nicht
„alles ist gut". Offen und benannt: die Härtung aus #1749 (Rückbau erst, wenn
der Pin den Fix trägt), die Plattformbindung des Pins für lokale Entwicklung
(macOS/Windows) und `auditwheel repair` als Artefakt-Verfeinerung in #1753.
Keine davon hält die Auslieferung an – und keine wird stillschweigend
mitgezogen.

## 13. Ein roter Selbsttest, der seinen Fall nicht nennt, ist eine Meldung ohne Adresse

**Der Befund (28.12.2026).** Der Job „Pillow-Härtung" in
`sicherheits-wache.yml` war auf `main` rot – mit **Exit 2** und der einzigen
Annotation „Process completed with exit code 2." Welcher der 34 Fälle des
Selbsttests rot war, stand nur im flüchtigen Log. Damit war nicht
unterscheidbar, ob der Pin den Fix trägt (Rückbau fällig, #1749), ob die
Härtung nicht mehr hält (Alarm) oder ob die Messung selbst gestört ist. Der
Verdacht aus #1749 („P6-RUECKBAU ist rot") war damit eine Vermutung, keine
Messung.

**Die Heilung.** `pillow_wache.py --selftest` und `pillow_haertung.py
--selftest` geben jeden roten Fall zusätzlich als `::error::`-Annotation aus
(Name + Detail). Dieselbe Regel wie in `ci_tests.py` („Exit 1 ohne Namen darf
nicht mehr vorkommen"), nur für die beiden Pillow-Werkzeuge.

**Was die Annotation sofort belegt.** Lauf `52279288529` auf `6981692`
(gepinntes Wheel 13.0.1, Zielrunner `ubuntu-24.04`, Python 3.12):

```
Pillow-Wache (Selbsttest)
G6 der echte Bestand ist grün: P6-RUECKBAU data/pillow_schutz_vertrag.json:0 –
Rückbau überfällig: Pin 13.0.1 trägt den Fix ab 13.0.1, die Härtung ist damit
überflüssig – `haertung_aktiv: false` setzen und `installiere()` aus allen
Modulen entfernen
```

Damit ist die erste Vorbedingung aus #1749 **gemessen statt vermutet**: Die
Eichprobe läuft auf dem pinnenden Runner **ohne** Härtung sauber, der Pin
trägt den Upstream-Fix. Lokal ist das Gegenteil der Fall (Pillow 13.0.0, P4
stirbt mit SIG8) – und genau das ist der Beleg, dass die Wache die Umgebung
misst und nicht die Vertragsbehauptung wiederholt.

**Der nächste Schritt ist damit kein Entschluss mehr, sondern eine Liste:**
`haertung_aktiv: false` setzen, `installiere()` aus den Modulen entfernen
(`pillow_haertung.py` bleibt als P4-Messwerkzeug), `pillow_wache.py
--selftest` und der Job „Pillow-Härtung" müssen danach grün sein. Kein
Dismissal, keine stille Hash-Änderung.

## 14. Der Pin war eine Werkbank – und Werkbänke werden deklariert (#1794, 28.12.2026)

**Der offene Rest aus #1749.** Der Rückbau hat `installiere()` entfernt und
`haertung_aktiv: false` gesetzt. Damit war die ImageMath-Falle auf dem
gepinnten Wheel geschlossen – und auf jeder anderen Maschine offen, ohne dass
es irgendwo stand. Die Reproduktionswache wurde auf einem Entwicklerrechner
weiterhin rot, obwohl der Bestand in Ordnung war. Der Pin ist ein
`linux_x86_64`-Wheel: **eine Werkbank, nicht eine Version.**

**Warum kein zweiter Pin.** Nachgemessen am 28.12.2026 über die PyPI-API:
`pillow` steht bei **13.0.0**; ein `13.0.1` gibt es dort nicht, weil der Fix
dieses Repos in einem eigenen Release-Asset steckt
(`pillow-13.0.1-cp312-cp312-linux_x86_64.whl`, SHA-256 `1b5096c9…`). Ein
macOS-/Windows-Bau daraus wäre eine **zweite** Werkbank: anderer FreeType,
anderer Encoder, andere Bytes. Eine Attestierung von dort wäre eine
Falschaussage mit gutem Gewissen – genau die Fehlspur aus §8/§11.

**Die Entscheidung.** Genau eine Referenz, deklariert statt angenommen:

```json
"werkbank": {"referenz": {"sys_platform": "linux", "machine": "x86_64",
                          "python": "3.12", "pillow": "13.0.1",
                          "wheel_sha256": "1b5096c9…"}}
```

`scripts/pillow_werkbank.py` misst, vergleicht und **benennt jede Abweichung
mit Ist und Soll** (`--pruefen`, `--json`, `--selftest`: 7 Fälle). Fehlt die
Deklaration, ist kein Rechner Referenz – fail-closed, nicht fail-open.

**Der Riegel steht an den Schreibstellen, nicht an der Wache.** `--heilen`,
`--attestieren`, `--markieren` und `cover_neu_rendern.py` enden außerhalb der
Referenz mit Exit 2; die interne Belegpflege in `generate_covers.py` wird
übersprungen; der P6-Befund der Wache nennt die Werkbank. Ein bewusster
Einzelfall bleibt möglich (`FF_WERKBANK_ABWEICHEND=1`) – als Warnung, nie
still. `--trocken` ist überall erlaubt: Messen schreibt nichts.

**Was nicht heilbar ist, wird benannt.** Es gibt für macOS/Windows derzeit
keine installierbare Pillow-Fassung mit dem Fix. Deshalb gibt es **kein**
lokales Pin-Manifest: `data/abhaengigkeits_schutz_vertrag.json` erzwingt
`pillow >= 13.0.1` in jedem Manifest, und die Abhängigkeits-Wache (A9) hat ein
entsprechendes Entwickler-Manifest am 28.12. sofort abgelehnt – der Riegel
existierte also schon, bevor er gebraucht wurde. Lokale Bildarbeit bleibt
ermöglicht (Test, Vorschau) und ist ausdrücklich **keine** Attestierung.

**Beweisführung.** `scripts/tests/test_pillow_werkbank.py` (11 Fälle) fährt in
der Wache mit: Referenz-Deklaration, gemessene Abweichung, fremde Plattform,
fehlende Deklaration, Riegel an beiden CLI-Pfaden, Übersteuerung, Trockenlauf,
Werkbank im Befundtext, grüner Selbsttest. Der Arbeitsplatz selbst bleibt
ehrlich: lokal meldet `--pruefen` weiter Exit 2 („Python: hier 3.11, Referenz
3.12; Pillow: hier 13.0.0, Referenz 13.0.1") – das ist der Beweis, dass hier
gemessen und nicht geglaubt wird.
